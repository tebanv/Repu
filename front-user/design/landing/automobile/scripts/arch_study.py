"""Inspección independiente sobre maestros guardados. Nunca guarda la escena."""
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

# Posiciones mundiales idénticas en los dos pases. Las dos vistas generales
# reutilizan las cámaras de estudio de D.1. El primer plano bajo mira hacia arriba.
SHOTS = {
    'left': 'study_left',
    'rear-quarter': 'study_rear_quarter',
    'elevated': ((5.8, 1.7, 4.15), (0, .1, .63), 47),
    'rear-axle': ((.78, 6.6, .325), (0, 1.5, .58), 48),
    'rear-arch': ((2.26, 2.39, .615), (.795, 1.45, .434), 48),
    'rear-bumper': ((1.31, 2.72, .284), (.825, 1.837, .335), 51),
    'rear-lower': ((1.18, 2.32, .045), (.81, 1.84, .263), 36),
    'front-arch': ((2.23, -2.16, .56), (.785, -1.23, .43), 48),
    'side-sill': ((1.458, .344, .293), (.847, 1.047, .31), 47),
    'front-quarter': ((5.15, -6.45, 1.32), (0, -.19, .695), 57),
    'right-rear': ((-1.52, 2.78, .33), (-.82, 1.69, .39), 39),
    'grazing': ((3.68, 2.86, 1.08), (.76, 1.225, .63), 61),
}


def baseline(scene):
    """Secciones de la moldura evaluada de v010, medidas sin ocultar la piel."""
    import bpy
    import bmesh
    from mathutils.bvhtree import BVHTree

    graph = bpy.context.evaluated_depsgraph_get()

    def geometry(name):
        ob = scene.objects[name].evaluated_get(graph)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        bm.normal_update()
        return bm, BVHTree.FromBMesh(bm)

    shell, surface = geometry('body_shell')
    result = {}
    for axle in ('front', 'rear'):
        for side, sign in [('left', 1), ('right', -1)]:
            key = axle+'_'+side
            bm, tree = geometry('fender_'+key)
            bm.verts.ensure_lookup_table()
            bm.faces.ensure_lookup_table()
            shell.faces.ensure_lookup_table()
            rows = []
            # Seis vértices por sección de la pieza antigua. Muestrear 1 mm
            # fuera de la pared común da la X del lateral, sin rozar el corte.
            for j in range(0, len(bm.verts), 6):
                edge = bm.verts[j].co
                outer = bm.verts[j+5].co
                p = edge.lerp(outer, .001/.055)
                hit = surface.ray_cast((sign*1.2, p.y, p.z), (-sign, 0, 0), .7)[0]
                rows.append(dict(y=p.y, z=p.z, shellX=hit.x if hit else None,
                                 edgeDeltaMm=(sign*(edge.x-hit.x)*1000 if hit else None),
                                 nearestEdgeMm=surface.find_nearest(edge)[3]*1000,
                                 nearestBackMm=surface.find_nearest(outer)[3]*1000))
            pairs = tree.overlap(surface)
            parallel = sum(abs(bm.faces[i].normal.dot(shell.faces[k].normal)) > .999999
                           for i, k in pairs)
            # Comparar caras en el interior, lejos de las aristas.
            shared = []
            for face in bm.faces:
                center = face.calc_center_median()
                hit, normal, _, distance = surface.find_nearest(center)
                if distance < .00001 and abs(normal.dot(face.normal)) > .99999:
                    shared.append(face.index)
            result[key] = dict(sections=rows, overlapPairs=len(pairs), parallelPairs=parallel,
                               coincidentCenters=shared,
                               invalidEdges=sum(not e.is_contiguous for e in bm.edges),
                               signedVolume=bm.calc_volume(signed=True))
            bm.free()
    shell.free()
    return result


def render(folder, backend):
    import bpy
    from mathutils import Vector
    from studio import activate

    scene = bpy.context.scene
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    enabled = [dev.name for dev in pref.devices if dev.use]
    require(len(enabled) == 1, f'GPU no disponible en {backend}')
    scene.cycles.device = 'GPU'
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    if scene['sourceVersion'] == 'v010':
        write(folder/'baseline.json', baseline(scene))
    camera = bpy.data.objects.new('arch_study', bpy.data.cameras.new('arch_study'))
    scene.collection.objects.link(camera)
    camera['pixels'] = [1440, 960]
    key = scene.objects['area_key']
    settings = {}
    for name, pose in SHOTS.items():
        if isinstance(pose, str):
            cam = scene.objects[pose]
        else:
            cam = camera
            position, target, cam.data.lens = pose
            cam.location = position
            cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
        if name == 'grazing':
            key.location = (1.43, -2.16, 1.31)
            key.rotation_euler = (Vector((.837, 1.32, .55))-key.location).to_track_quat('-Z', 'Y').to_euler()
            key.data.size, key.data.size_y = 2.35, .21
        activate(scene, cam)
        settings[name] = dict(position=list(cam.location), angles=list(cam.rotation_euler),
                              lens=cam.data.lens, scale=cam.data.ortho_scale, pixels=list(cam['pixels']),
                              light=list(key.location), orientation=list(key.rotation_euler),
                              size=[key.data.size, key.data.size_y], power=key.data.energy,
                              color=scene.view_settings.view_transform, exposure=scene.view_settings.exposure,
                              samples=scene.cycles.samples, seed=scene.cycles.seed)
        print('ARCH_VIEW '+name, flush=True)
        scene.render.filepath = str(folder/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    write(folder/'settings.json', settings)


def study(version):
    from previews import verify
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    root, _ = allocate(version, read_only=True)
    master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
    info = json.loads((root/'validation'/version/'production.json').read_text())
    require(info['wheelbaseVariant'] == 'extendedWheelbase' and 'validation' in info
            and digest(master) == info['master']['sha256'], 'Maestro no validado')
    folder = root/'validation/wheel-arches'/version
    require(folder.resolve() == folder and not (folder/'study.json').exists(), 'Destino ocupado o inseguro')
    folder.mkdir(parents=True, exist_ok=True)
    for backend in ('OPTIX', 'CUDA'):
        run = folder/backend.lower()
        attempt = 1
        while run.exists() or run.is_symlink():
            attempt += 1
            run = folder/f'{backend.lower()}-{attempt}'
        run.mkdir()
        cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', master,
               '--python-exit-code', '1', '--python', Path(__file__).resolve(), '--', run, backend]
        log = run/'cycles.log'
        with log.open('x') as stream:
            proc = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                  env=dict(os.environ, TMPDIR=str(run), XDG_CACHE_HOME=str(run/'cache')))
        text = log.read_text(errors='replace')
        if proc.returncode:
            print(text[-1400:])
            if backend == 'OPTIX':
                continue
            raise RuntimeError('Fallaron OptiX y CUDA')
        settings = json.loads((run/'settings.json').read_text())
        shots = {}
        for segment in text.split('ARCH_VIEW ')[1:]:
            name = segment.splitlines()[0]
            traces = [line.strip() for line in segment.splitlines() if 'Path tracing on:' in line]
            require(traces and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                   and 'CPU' not in x for x in traces), f'GPU sin verificar {name}')
            path = run/(name+'.png')
            verify(path, settings[name]['pixels'])
            shots[name] = dict(file=str(path.relative_to(root.parents[1])), sha256=digest(path),
                               bytes=path.stat().st_size, traces=traces)
        require(shots.keys() == SHOTS.keys(), 'Faltan vistas')
        result = dict(version=version, master=info['master'], scriptHash=digest(Path(__file__)),
                      settings=settings, shots=shots, log=str(log.relative_to(root.parents[1])),
                      logSha256=digest(log), backend=backend)
        if version != 'v010':
            old = json.loads((folder.parent/'v010/study.json').read_text())
            require(old['settings'] == settings and old['scriptHash'] == result['scriptHash'],
                    'La comparación requiere idéntico estudio')
        write(folder/'study.json', result)
        print(version, backend, len(shots), 'vistas verificadas')
        return


if __name__ == '__main__':
    if '--' in sys.argv:
        render(Path(sys.argv[-2]), sys.argv[-1])
    else:
        require(len(sys.argv) == 2 and re.fullmatch(r'v\d{3,}', sys.argv[1]), 'Indicar versión')
        study(sys.argv[1])
