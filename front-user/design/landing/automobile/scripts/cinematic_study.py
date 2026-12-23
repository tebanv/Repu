"""Comparación cinematográfica de D.3 con luz, cámaras, materiales y ruedas fijos.

Uso: python3 -B cinematic_study.py v019. Abre el maestro aprobado sin guardarlo y
construye la batalla estándar en memoria. Cada ejecución crea una toma nueva.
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

COMMON = {'01-desktop': 'cam_01_desktop', 'left': 'study_left', 'rear-quarter': 'study_rear_quarter'}
VIEWS = {
    'extendedWheelbase': {
        **COMMON, 'concept': 'study_concept', 'rear-arch': 'study_rear_arch', '02-desktop': 'cam_02_start', '07-desktop': 'cam_07_desktop',
        '01-mobile': 'cam_01_mobile', '02-mobile': 'cam_02_start_mobile_variant', '07-mobile': 'cam_07_mobile',
        '01-tablet': 'cam_01_mobile_tablet', '01-compact': 'cam_01_desktop_compact'},
    'standardWheelbase': COMMON,
}


def construct(variant):
    import bpy
    import body
    import geometry
    import studio
    import validate_geometry as geo

    d, h, c = (geo.read(k) for k in ('dimensions', 'hardpoints', 'cameras'))
    w, v, e, p = geo.geometry(d, h)
    for side in ('Left', 'Right'):
        x, _, z = p['rear'+side+'WheelCenter']
        p['rear'+side+'WheelCenter'] = x, d['variants'][variant]['rearAxleY'], z
    car = geometry.link('automobile_b')
    groups = {k: geometry.link(k, parent=car) for k in ('body', 'glass', 'wheels', 'lighting', 'interior', 'anchors')}
    geometry.link('optical_anchor', None, groups['anchors'], p['opticalAnchor'])
    body.build(groups, h, w, v, e, p)
    geometry.wheels(groups, p, w, v)
    studio.setup(bpy.context.scene, c)


def render(folder, variant, backend):
    import bpy
    import cinematic
    import studio

    scene = bpy.context.scene
    if variant == 'extendedWheelbase':
        require(scene['wheelbaseVariant'] == variant, 'Maestro de otra batalla')
    else:
        construct(variant)
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    require(sum(dev.use for dev in pref.devices) == 1, f'GPU no disponible en {backend}')
    before = cinematic.vertices(scene)
    cinematic.dress(scene)
    require(cinematic.vertices(scene) == before, 'La puesta en escena movió la malla')
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    anchor = scene.objects['optical_anchor'].matrix_world.translation
    visible = {}
    for name, camera in VIEWS[variant].items():
        cam = scene.objects[camera]
        if 'scene' in cam:
            ray = anchor-cam.location
            hit, point, _, _, part, _ = scene.ray_cast(graph, cam.location, ray.normalized(), distance=ray.length+.0002)
            visible[name] = not hit or (part.name == 'light_running_left' and (point-anchor).length < .0002)
            require(visible[name], 'Anclaje tapado en '+name)
    write(folder/f'{variant}.json', dict(fingerprint=cinematic.fingerprint(scene), anchorVisible=visible,
          vertexHash=before, glass=json.loads(scene['glassReport'])))
    for name, camera in VIEWS[variant].items():
        studio.activate(scene, scene.objects[camera])
        scene.render.filepath = str(folder/f'{variant}-{name}.png')
        bpy.ops.render.render(write_still=True)


def sheets(folder, clay):
    """Láminas de lectura: concepto frente a toma, arcilla frente a noche y batallas."""
    from PIL import Image

    def stack(name, paths, width, columns=1):
        tiles = [Image.open(p).convert('RGB') for p in paths]
        tiles = [t.resize((width, round(t.height*width/t.width)), Image.LANCZOS) for t in tiles]
        tall = max(t.height for t in tiles)
        page = Image.new('RGB', (columns*(width+8)-8, (len(tiles)+columns-1)//columns*(tall+8)-8))
        for i, tile in enumerate(tiles):
            page.paste(tile, (i % columns*(width+8), i//columns*(tall+8)))
        page.save(folder/f'sheet-{name}.png')

    own, other = (lambda n: folder/f'extendedWheelbase-{n}.png'), (lambda n: folder/f'standardWheelbase-{n}.png')
    stack('concept', [HERE.parent/'references/automobile-B-concept.png', own('concept')], 1536)
    stack('desktop', [own(n) for n in ('01-desktop', '02-desktop', '07-desktop')], 1600)
    stack('mobile', [own(n) for n in ('01-mobile', '02-mobile', '07-mobile')], 620, 3)
    stack('wheelbase', [f(n) for n in ('left', 'rear-quarter', '01-desktop') for f in (own, other)], 960, 2)
    stack('clay', [clay/f'automobile-b-clay-01-desktop-{clay.name}.png', own('01-desktop')], 1600)


def study(version):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
    require(digest(master) == info['master']['sha256'], 'Maestro modificado')
    base = root/'validation/cinematic'/version
    require(base.parent.parent.resolve() == base.parent.parent, 'Destino no válido')
    folder = base/f'take-{len(list(base.glob("take-*")))+1:02d}'
    folder.mkdir(parents=True)
    for backend in ('OPTIX', 'CUDA'):
        jobs = []
        for variant in VIEWS:
            log = folder/f'{variant}-{backend.lower()}.log'
            stream = log.open('x')
            source = [master] if variant == 'extendedWheelbase' else []
            cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', *source, '--python-exit-code', '1',
                   '--python', Path(__file__).resolve(), '--', folder, variant, backend]
            jobs.append((variant, log, stream, subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                                                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))))
        codes = []
        for _, _, stream, process in jobs:
            codes.append(process.wait())
            stream.close()
        if any(codes):
            print('\n'.join(log.read_text(errors='replace')[-900:] for _, log, _, _ in jobs))
            for path in folder.glob('*Wheelbase.json'):
                path.unlink()
            continue
        states = {v: json.loads((folder/f'{v}.json').read_text()) for v in VIEWS}
        first, second = (s['fingerprint'] for s in states.values())
        for key in first:
            require(first[key] == second[key], 'Cambió entre batallas: '+key)
        result = dict(version=version, backend=backend, master=info['master'], images={},
                      scripts={k: digest(HERE/k) for k in ('cinematic.py', 'cinematic_study.py')},
                      **{key: {k: s[key] for k, s in states.items()} for key in ('anchorVisible', 'vertexHash', 'glass')})
        for variant, log, _, _ in jobs:
            text = log.read_text(errors='replace')
            traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
            require(len(traces) == len(VIEWS[variant]) and all(
                'RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper() and 'CPU' not in x for x in traces),
                'GPU sin verificar')
            times = re.findall(r'Total render time: ([0-9.]+)', text)
            for name, seconds in zip(VIEWS[variant], times):
                path = folder/f'{variant}-{name}.png'
                result['images'][path.name] = dict(sha256=digest(path), renderSeconds=float(seconds))
        require(digest(master) == info['master']['sha256'], 'El estudio alteró el maestro')
        sheets(folder, root/'renders'/version)
        write(folder/'study.json', result)
        print(version, backend, len(result['images']), 'imágenes', folder)
        return
    raise RuntimeError('Fallaron OptiX y CUDA')


if __name__ == '__main__':
    if '--' in sys.argv:
        import bpy
        if sys.argv[-2] != 'extendedWheelbase':
            bpy.ops.wm.read_factory_settings(use_empty=True)
        render(Path(sys.argv[-3]), sys.argv[-2], sys.argv[-1])
    else:
        require(len(sys.argv) == 2 and re.fullmatch(r'v\d{3,}', sys.argv[1]), 'Indicar versión')
        study(sys.argv[1])
