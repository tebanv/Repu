"""Prueba controlada de rueda: 225/45 R19 del contrato v3 frente a la 215/45 R18 anterior.

Uso: python3 -B wheel_study.py v014. No cambia los planos ni guarda maestros.
Ambas maquetas comparten piel, cámaras, luz y holgura radial de 35 mm.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'validation')]
from build_automobile import BLENDER, allocate, digest, git, require, write

SIZES = {'r18': dict(radius=.325, rim=.4572, width=.215), 'r19': None}
VIEWS = {'01-desktop': 'cam_01_desktop', '01-mobile': 'cam_01_mobile', 'left': 'study_left'}


def render(folder, size, backend):
    import bpy
    import bmesh
    from mathutils.bvhtree import BVHTree
    import arch_checks
    import body
    import geometry
    import studio
    import validate_geometry as geo

    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    require(sum(dev.use for dev in pref.devices) == 1, f'GPU no disponible en {backend}')
    d, h, c = (geo.read(k) for k in ('dimensions', 'hardpoints', 'cameras'))
    w, v, e, p = geo.geometry(d, h)
    change = SIZES[size]
    if change:
        radius = change['radius']
        v.update(wheelRadius=radius, rimDiameter=change['rim'], wheelArchRadius=radius+w['archRadialGap'])
        w.update(tireWidth=change['width'],
                 fenderCrownRadius=w['fenderCrownRadius']+radius-w['wheelDiameter']/2)
        for key in p:
            if key.endswith('WheelCenter'):
                p[key] = (*p[key][:2], radius)
    require(d['drawingVariant'] == 'extendedWheelbase', 'La prueba usa la batalla extendida')
    car = geometry.link('automobile_b')
    groups = {k: geometry.link(k, parent=car) for k in ('body', 'glass', 'wheels', 'lighting', 'interior', 'anchors')}
    shell = body.build(groups, h, w, v, e, p)
    geometry.wheels(groups, p, w, v)
    scene = bpy.context.scene
    studio.setup(scene, c)
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    graph = bpy.context.evaluated_depsgraph_get()

    def tree(ob):
        bm = bmesh.new()
        bm.from_mesh(ob.evaluated_get(graph).data)
        bm.transform(ob.matrix_world)
        return bm, BVHTree.FromBMesh(bm)

    bm, surface = tree(shell)
    arch_checks.topology(bm)
    arches = {}
    for axle in ('front', 'rear'):
        for side in ('left', 'right'):
            key = axle+'_'+side
            arches[key] = arch_checks.survey(surface, key, p[axle+side.title()+'WheelCenter'],
                                             v['wheelArchRadius'], w['fenderCrownRadius'], w['bodyWidth']/2)
            _, tire = tree(scene.objects['wheel_'+key+'_tire'])
            require(not tire.overlap(surface), 'Neumático en contacto '+key)
    write(folder/f'{size}.json', dict(wheelDiameter=2*v['wheelRadius'], rimDiameter=v['rimDiameter'],
          tireWidth=w['tireWidth'], archRadius=v['wheelArchRadius'], reliefRadius=w['fenderCrownRadius'],
          diameterToLength=2*v['wheelRadius']/w['overallLength'], arches=arches))
    for name, camera in VIEWS.items():
        studio.activate(scene, scene.objects[camera])
        scene.render.filepath = str(folder/f'{size}-{name}.png')
        bpy.ops.render.render(write_still=True)


def study(version):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    root, _ = allocate(version, read_only=True)
    folder = root/'validation/wheel-size'/version
    require(folder.parent.parent.resolve() == folder.parent.parent and not folder.exists(), 'Destino ocupado')
    folder.mkdir(parents=True)
    for backend in ('OPTIX', 'CUDA'):
        jobs = []
        for size in SIZES:
            log = folder/f'{size}-{backend.lower()}.log'
            stream = log.open('x')
            cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', '--python-exit-code', '1',
                   '--python', Path(__file__).resolve(), '--', folder, size, backend]
            jobs.append((size, log, stream, subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                                              env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))))
        codes = []
        for _, _, stream, process in jobs:
            codes.append(process.wait())
            stream.close()
        if any(codes):
            print('\n'.join(log.read_text(errors='replace')[-900:] for _, log, _, _ in jobs))
            for path in folder.glob('r1?.json'):
                path.unlink()
            continue
        result = dict(version=version, backend=backend, scriptHash=digest(Path(__file__)), sizes={}, images={})
        for size, log, _, _ in jobs:
            traces = [x for x in log.read_text(errors='replace').splitlines() if 'Path tracing on:' in x]
            require(len(traces) == len(VIEWS) and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                                      and 'CPU' not in x for x in traces), 'GPU sin verificar')
            result['sizes'][size] = json.loads((folder/f'{size}.json').read_text())
            for name in VIEWS:
                result['images'][f'{size}-{name}'] = digest(folder/f'{size}-{name}.png')
        write(folder/'study.json', result)
        print(version, backend, len(result['images']), 'imágenes', folder)
        return
    raise RuntimeError('Fallaron OptiX y CUDA')


if __name__ == '__main__':
    if '--' in sys.argv:
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
        render(Path(sys.argv[-3]), sys.argv[-2], sys.argv[-1])
    else:
        require(len(sys.argv) == 2 and re.fullmatch(r'v\d{3,}', sys.argv[1]), 'Indicar versión')
        study(sys.argv[1])
