"""Estudio E.1.1 de refinamiento de la luz B · Magnetic Pulse del automóvil B.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/refinement.py v020 --quality calibration
    python3 -B design/landing/automobile/scripts/studies/refinement.py v020 --quality review
    python3 -B design/landing/automobile/scripts/studies/refinement.py v020 --quality calibration --contributions B

Cada ejecución crea validation/lighting-refinement/<versión>/take-NN en la raíz externa,
con copia de las configuraciones usadas. Los materiales, el mundo, las cámaras y el
muestreo son los de E.1: se importan de lighting.py y lighting/common.json sin
modificarlos. Solo cambian luces, banderas y paneles. El informe y las láminas los
genera refinement_report.py.
"""
import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
CONFIG = HERE/'refinement'
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
from build_automobile import BLENDER, allocate, digest, git, require, write
import lighting

VARIANTS = {'B1': 'b1-refined.json', 'B2': 'b2-deep-graphite.json', 'B3': 'b3-magnetic-graphite.json'}
CONTROL = 'B'
# Biblioteca de ensayo del paso 1: solo admite --contributions.
LIBRARY = {'CANDIDATES': 'candidates.json'}


def config(name, folder=None):
    return json.loads(((folder/'config' if folder else CONFIG)/name).read_text())


# ---------------------------------------------------------------- Blender

def strike(scene, graph, spec):
    """Rayo de cámara a un punto de una pieza concreta. Rechaza cualquier otro impacto."""
    from mathutils import Vector
    cam = scene.objects[spec['camera']].matrix_world.translation
    goal = Vector(spec['point'])
    way = (goal-cam).normalized()
    hit, point, normal, face, part, _ = scene.ray_cast(graph, cam, way)
    require(hit, f'El rayo no alcanza el carro en {spec["point"]}')
    miss = (point-goal).length
    require(part.name in spec['expect'], f'El rayo hacia {spec["point"]} alcanza {part.name}, no {spec["expect"]}')
    require(miss <= spec.get('tolerance', .06), f'Impacto a {miss:.3f} m del punto pedido {spec["point"]} en {part.name}')
    if normal.dot(way) > 0:
        normal = -normal
    bounce = way-2*way.dot(normal)*normal
    slots = part.evaluated_get(graph).data.materials
    index = part.evaluated_get(graph).data.polygons[face].material_index
    row = dict(camera=spec['camera'], requested=spec['point'], object=part.name, expected=spec['expect'],
               material=slots[index].name if len(slots) else None, missMeters=round(miss, 4),
               hit=[round(x, 4) for x in point], normal=[round(x, 4) for x in normal],
               incoming=[round(x, 4) for x in way], reflected=[round(x, 4) for x in bounce],
               distance=spec['distance'])
    return point, bounce, row


def beam(scene, graph, origin, target, expect, tolerance=.25):
    """Rayo de la fuente a su objetivo: la primera pieza alcanzada debe ser la prevista."""
    from mathutils import Vector
    goal = Vector(target)
    way = (goal-origin).normalized()
    hit, point, normal, _, part, _ = scene.ray_cast(graph, origin, way)
    require(hit, f'La fuente en {[round(x, 2) for x in origin]} no alcanza nada hacia {target}')
    miss = (point-goal).length
    require(part.name in expect, f'La fuente hacia {target} alcanza {part.name}, no {expect}')
    require(miss <= tolerance, f'La fuente hacia {target} impacta a {miss:.3f} m en {part.name}')
    if normal.dot(way) > 0:
        normal = -normal
    bounce = way-2*way.dot(normal)*normal
    return dict(object=part.name, expected=expect, missMeters=round(miss, 4), hit=[round(x, 4) for x in point],
                normal=[round(x, 4) for x in normal], incoming=[round(x, 4) for x in way], reflected=[round(x, 4) for x in bounce])


def soften(lamp, spec):
    """Difusor con bordes degradados y rampa longitudinal, como una caja de luz con tela.

    feather: fracción del semilado que se desvanece en cada eje. ramp: intensidad
    relativa en los dos extremos del lado largo. Evita que una superficie casi plana
    dibuje el rectángulo de la fuente.
    """
    lamp.data.use_nodes = True
    tree = lamp.data.node_tree
    emission = next(n for n in tree.nodes if n.type == 'EMISSION')
    place, split = tree.nodes.new('ShaderNodeNewGeometry'), tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(place.outputs['Parametric'], split.inputs[0])
    result = None
    for axis, feather in zip('XY', spec.get('feather', [0, 0])):
        if not feather:
            continue
        # |2t − 1| va de 0 en el centro a 1 en el borde.
        double, size, fade = (tree.nodes.new(k) for k in ('ShaderNodeMath', 'ShaderNodeMath', 'ShaderNodeMapRange'))
        double.operation, size.operation = 'MULTIPLY_ADD', 'ABSOLUTE'
        double.inputs[1].default_value, double.inputs[2].default_value = 2, -1
        fade.interpolation_type = 'SMOOTHERSTEP'
        for key, value in (('From Min', 1-feather), ('From Max', 1), ('To Min', 1), ('To Max', 0)):
            fade.inputs[key].default_value = value
        tree.links.new(split.outputs[axis], double.inputs[0])
        tree.links.new(double.outputs[0], size.inputs[0])
        tree.links.new(size.outputs[0], fade.inputs['Value'])
        result = join(tree, result, fade.outputs['Result'])
    if 'ramp' in spec:
        slope = tree.nodes.new('ShaderNodeMapRange')
        for key, value in (('From Min', 0), ('From Max', 1), ('To Min', spec['ramp'][0]), ('To Max', spec['ramp'][1])):
            slope.inputs[key].default_value = value
        tree.links.new(split.outputs['X'], slope.inputs['Value'])
        result = join(tree, result, slope.outputs['Result'])
    if result:
        tree.links.new(result, emission.inputs['Strength'])


def join(tree, left, right):
    if left is None:
        return right
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = 'MULTIPLY'
    tree.links.new(left, node.inputs[0])
    tree.links.new(right, node.inputs[1])
    return node.outputs[0]


def resolve(scene, patterns):
    """Nombres exactos o patrones con *."""
    from fnmatch import fnmatchcase
    names = []
    for pattern in patterns:
        found = [o.name for o in scene.objects if o.type == 'MESH' and fnmatchcase(o.name, pattern)]
        require(found, f'Ninguna pieza coincide con {pattern}')
        names += found
    return sorted(set(names))


def link(scene, lamp, only, exclude):
    """Enlace de luz por piezas: only incluye, exclude corta. Nunca ambos."""
    import bpy
    require(not (only and exclude), f'{lamp.name}: only y exclude son excluyentes')
    names = only or exclude
    if not names:
        return
    group = bpy.data.collections.new('e11_link_'+lamp.name)
    lamp.light_linking.receiver_collection = group
    for name in names:
        group.objects.link(scene.objects[name])
        group.collection_objects[len(group.collection_objects)-1].light_linking.link_state = 'INCLUDE' if only else 'EXCLUDE'


def shade(scene, lamp, flag):
    """Excluye una bandera de los objetos que proyectan sombra para esta fuente."""
    import bpy
    group = lamp.light_linking.blocker_collection
    if group is None:
        group = lamp.light_linking.blocker_collection = bpy.data.collections.new('e11_block_'+lamp.name)
    group.objects.link(scene.objects[flag])
    group.collection_objects[len(group.collection_objects)-1].light_linking.link_state = 'EXCLUDE'


def rig(scene, variant):
    """Fuentes, banderas y paneles de una variante, con cada rayo verificado."""
    import bpy
    group = lighting.collection('e11_lighting_'+variant['id'].lower())
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    record = []
    for spec in variant['lights']:
        lamp = bpy.data.objects.new(spec['name'], bpy.data.lights.new(spec['name'], 'AREA'))
        ray = None
        if 'reflect' in spec:
            point, bounce, ray = strike(scene, graph, spec['reflect'])
            lamp.location = point+bounce*spec['reflect']['distance']
            lighting.aim(lamp, point, spec.get('roll', 0))
        else:
            lamp.location = spec['position']
            lighting.aim(lamp, spec['target'], spec.get('roll', 0))
        require(lamp.location.z > 0, f'{spec["name"]} queda bajo el pavimento')
        reach = beam(scene, graph, lamp.location, point if ray else spec['target'], spec['expect'] if 'expect' in spec else spec['reflect']['expect'],
                     spec.get('tolerance', .25)) if 'expect' in spec or ray else None
        group.objects.link(lamp)
        lamp.data.shape = 'RECTANGLE'
        lamp.data.size, lamp.data.size_y = spec['size']
        lamp.data.energy, lamp.data.color = spec['power'], spec['color']
        lamp.data.spread = math.radians(spec.get('spread', 180))
        lamp.visible_camera = False
        if 'feather' in spec or 'ramp' in spec:
            soften(lamp, spec)
        only = resolve(scene, spec.get('only', []))
        exclude = [] if only else resolve(scene, spec.get('exclude', [])+([] if spec.get('pavement') else ['floor']))
        link(scene, lamp, only, exclude)
        record.append(dict(name=spec['name'], role=spec['role'], group=spec.get('group', 'base'), type='AREA', shape='RECTANGLE',
                           position=[round(x, 4) for x in lamp.location],
                           rotationDeg=[round(math.degrees(x), 3) for x in lamp.rotation_euler],
                           size=spec['size'], power=spec['power'], color=spec['color'], spreadDeg=spec.get('spread', 180),
                           rollDeg=spec.get('roll', 0), feather=spec.get('feather'), ramp=spec.get('ramp'),
                           only=spec.get('only', []), exclude=spec.get('exclude', []),
                           receivesPavement=bool(spec.get('pavement')) or 'floor' in only, ray=ray, beam=reach,
                           origin=spec.get('origin'), change=spec.get('change')))
    # Banderas y paneles con la misma implementación de E.1.
    extra = lighting.rig(scene, dict(id=variant['id'], lights=[], flags=variant.get('flags', []), panels=variant.get('panels', [])))
    for spec in variant.get('flags', []):
        # Negative fill: la bandera solo corta las fuentes declaradas; las demás no la ven.
        names = [x['name'] for x in variant['lights']]
        require(set(spec['affects']) <= set(names), f'{spec["name"]} corta fuentes inexistentes')
        for name in names:
            if name not in spec['affects']:
                shade(scene, scene.objects[name], spec['name'])
        next(r for r in extra if r['name'] == spec['name'])['affects'] = spec['affects']
    return record+extra


def layered(scene, folder, name, wanted):
    """Lee el último render como matrices lineales. EXR temporal: el PNG es el artístico."""
    import bpy
    import numpy as np
    import OpenImageIO as oiio
    image = scene.render.image_settings
    keep = (image.media_type, image.file_format, image.color_mode, image.color_depth)
    path = folder/f'.{name}.exr'
    image.media_type, image.file_format = 'MULTI_LAYER_IMAGE', 'OPEN_EXR_MULTILAYER'
    image.color_depth = '32'
    bpy.data.images['Render Result'].save_render(str(path), scene=scene)
    image.media_type, image.file_format = keep[:2]
    image.color_mode, image.color_depth = keep[2:]
    source = oiio.ImageInput.open(str(path))
    result, part = {}, 0
    while source.seek_subimage(part, 0):
        spec = source.spec()
        pixels = source.read_image(part, 0, 0, spec.nchannels, 'float')
        for i, channel in enumerate(spec.channelnames):
            result[channel] = pixels[..., i]
        part += 1
    source.close()
    path.unlink()
    out = {}
    for key, channels in wanted.items():
        planes = []
        for channel in channels:
            match = [k for k in result if k.endswith(channel)]
            require(len(match) == 1, f'Canal {channel} ambiguo o ausente: {sorted(result)}')
            planes.append(result[match[0]])
        out[key] = np.stack(planes, -1)
    return out


RGB = {'rgb': ['Combined.R', 'Combined.G', 'Combined.B']}


def shots_of(common, wanted):
    return {k: v for k, v in common['shots'].items() if not wanted or k in wanted}


def run_variant(folder, job, backend, quality, wanted):
    """Render completo y render sin las fuentes cian, con la misma semilla."""
    import bpy
    import numpy as np
    scene = bpy.context.scene
    common = lighting.config('common.json')
    job, _, look = job.partition('-')
    variant = config(VARIANTS[job], folder)
    own = config('common.json', folder)
    device, original, before, mats = lighting.prepare(scene, common, backend, quality)
    lights = rig(scene, variant)
    shots = shots_of(common, wanted)
    percent = common['render']['qualities'][quality]['percent']
    slug, rows = job.lower(), []
    for name, spec in shots.items():
        rows.append(lighting.shoot(scene, folder, slug, name, spec['camera'], percent))
        if name in own['cyanShots'] and not look:
            np.savez_compressed(folder/f'linear-{slug}-{name}.npz', **{k: v.astype(np.float16) for k, v in layered(scene, folder, name, RGB).items()})
    cyan = [r['name'] for r in lights if r.get('group') == 'cyan']
    for name in cyan:
        scene.objects[name].hide_render = True
    for name, spec in shots.items():
        if cyan and name in own['cyanShots'] and not look:
            rows.append(lighting.shoot(scene, folder, f'{slug}-nocyan', name, spec['camera'], percent))
            np.savez_compressed(folder/f'linear-{slug}-nocyan-{name}.npz', **{k: v.astype(np.float16) for k, v in layered(scene, folder, name, RGB).items()})
    after = lighting.mesh_state(scene, original)
    require(after == before, 'La puesta en escena alteró la geometría, las normales o los modificadores')
    write(folder/f'job-{slug}.json', dict(job=job, proposal=variant['title'], device=device, backend=backend, quality=quality,
                                          mesh=before, materials=mats, lights=lights, cyanLights=cyan, shots=rows,
                                          **lighting.fingerprint(scene, shots)))


def run_control(folder, backend, quality, wanted):
    """B original de E.1 con su propio montaje. Sirve de control en calibración y para aislar su cian."""
    import bpy
    import numpy as np
    scene = bpy.context.scene
    common, own = lighting.config('common.json'), config('common.json', folder)
    device, original, before, mats = lighting.prepare(scene, common, backend, quality)
    lights = lighting.rig(scene, lighting.config(lighting.PROPOSALS[CONTROL]))
    shots = shots_of(common, wanted)
    percent = common['render']['qualities'][quality]['percent']
    rows = []
    for name, spec in shots.items():
        if quality == 'calibration' or name in own['cyanShots']:
            rows.append(lighting.shoot(scene, folder, 'control', name, spec['camera'], percent))
        if name in own['cyanShots']:
            np.savez_compressed(folder/f'linear-control-{name}.npz', **{k: v.astype(np.float16) for k, v in layered(scene, folder, name, RGB).items()})
    for name in own['controlCyan']:
        scene.objects[name].hide_render = True
    for name, spec in shots.items():
        if name in own['cyanShots']:
            rows.append(lighting.shoot(scene, folder, 'control-nocyan', name, spec['camera'], percent))
            np.savez_compressed(folder/f'linear-control-nocyan-{name}.npz', **{k: v.astype(np.float16) for k, v in layered(scene, folder, name, RGB).items()})
    after = lighting.mesh_state(scene, original)
    require(after == before, 'El control alteró la geometría')
    write(folder/'job-control.json', dict(job='control', device=device, backend=backend, quality=quality, mesh=before,
                                          materials=mats, lights=lights, cyanLights=own['controlCyan'], shots=rows,
                                          **lighting.fingerprint(scene, shots)))


def run_regions(folder, backend, quality, wanted):
    """Posición, normal y pieza por píxel. Permite medir por región y proyectar puntos."""
    import bpy
    import numpy as np
    scene = bpy.context.scene
    common = lighting.config('common.json')
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = 1, False, False
    layer = bpy.context.view_layer
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = layer.use_pass_material_index = True
    names = sorted(o.name for o in scene.objects if o.type == 'MESH')
    for i, name in enumerate(names):
        scene.objects[name].pass_index = i+1
    mats = sorted(m.name for m in bpy.data.materials)
    for i, name in enumerate(mats):
        bpy.data.materials[name].pass_index = i+1
    shots = shots_of(common, wanted)
    percent = common['render']['qualities'][quality]['percent']
    rows = []
    for name, spec in shots.items():
        rows.append(lighting.shoot(scene, folder, 'region-preview', name, spec['camera'], percent))
        (folder/rows[-1]['file']).unlink()
        data = layered(scene, folder, name, dict(position=['Position.X', 'Position.Y', 'Position.Z'],
                                                 normal=['Normal.X', 'Normal.Y', 'Normal.Z'],
                                                 part=['Object Index.X'], material=['Material Index.X']))
        np.savez_compressed(folder/f'region-{name}.npz', position=data['position'].astype(np.float32),
                            normal=data['normal'].astype(np.float16), part=np.rint(data['part'][..., 0]).astype(np.uint16),
                            material=np.rint(data['material'][..., 0]).astype(np.uint16))
    # Proyección del anclaje y de los extremos del carro por cámara.
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    own = config('common.json', folder)
    projected = {}
    for name, spec in shots.items():
        import studio
        cam = scene.objects[spec['camera']]
        studio.activate(scene, cam)
        projected[name] = {}
        for key, point in own['landmarks'].items():
            u, v, depth = world_to_camera_view(scene, cam, Vector(point))
            projected[name][key] = [round(u, 6), round(1-v, 6), round(depth, 4)]
    after = lighting.mesh_state(scene, original)
    require(after == before, 'Las regiones alteraron la geometría')
    write(folder/'job-regions.json', dict(job='regions', device=device, backend=backend, mesh=before, objects=names, materials=mats,
                                          projected=projected, shots=rows, **lighting.fingerprint(scene, shots)))


def run_contributions(folder, job, backend, quality, wanted):
    """Un grupo de luz por fuente. La suma lineal de los grupos es la imagen completa."""
    import bpy
    import numpy as np
    scene = bpy.context.scene
    common = lighting.config('common.json')
    subject = job.split('-', 1)[1]
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    if subject in lighting.PROPOSALS:
        lights = lighting.rig(scene, lighting.config(lighting.PROPOSALS[subject]))
    else:
        lights = rig(scene, config({**VARIANTS, **LIBRARY}[subject], folder))
    layer = bpy.context.view_layer
    groups = [r['name'] for r in lights if r['type'] in ('AREA', 'PANEL')]
    for name in groups+['world']:
        layer.lightgroups.add(name=name)
        if name != 'world':
            scene.objects[name].lightgroup = name
    # La bruma del pavimento es emisión del suelo: cuenta como entorno.
    scene.world.lightgroup = scene.objects['floor'].lightgroup = 'world'
    shots = shots_of(common, wanted)
    percent = common['render']['qualities'][quality]['percent']
    channels = {n: [f'Combined_{n}.{c}' for c in 'RGB'] for n in groups+['world']}
    rows = []
    for name, spec in shots.items():
        rows.append(lighting.shoot(scene, folder, f'groups-{subject.lower()}', name, spec['camera'], percent))
        data = layered(scene, folder, name, dict(channels, **RGB))
        np.savez_compressed(folder/f'groups-{subject.lower()}-{name}.npz', **{k: v.astype(np.float16) for k, v in data.items()})
    require(lighting.mesh_state(scene, original) == before, 'Las contribuciones alteraron la geometría')
    write(folder/f'job-{job.lower()}.json', dict(job=job, subject=subject, device=device, backend=backend, mesh=before, groups=groups+['world'],
                                                 lights=lights, shots=rows, **lighting.fingerprint(scene, shots)))


# ---------------------------------------------------------------- Controlador

def launch(folder, master, job, quality, shots):
    """Un proceso limpio por trabajo. OptiX y, solo si falla el dispositivo, CUDA."""
    for backend in ('OPTIX', 'CUDA'):
        log = folder/f'job-{job.lower()}-{backend.lower()}.log'
        require(not log.exists(), f'Ya existe {log.name}')
        cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', master, '--python-exit-code', '1',
               '--python', Path(__file__).resolve(), '--', folder, job, backend, quality, ','.join(shots)]
        stop, samples = threading.Event(), []
        probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
        probe.start()
        start = time.monotonic()
        with log.open('x') as stream:
            code = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                  env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        stop.set()
        probe.join()
        seconds = round(time.monotonic()-start, 2)
        text = log.read_text(errors='replace')
        if code:
            if 'Traceback' in text:
                raise RuntimeError(f'Error del script en {job}: {text.split("Traceback")[-1].strip()[-900:]}')
            print(text[-1500:], flush=True)
            if backend == 'CUDA':
                raise RuntimeError(f'Fallaron OptiX y CUDA en {job}')
            continue
        rows = [x for x in text.splitlines() if x.startswith('REPU_SHOT ')]
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(len(traces) == len(rows) and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                                  and 'CPU' not in x for x in traces), f'GPU sin verificar en {job}')
        valid = [x for x in samples if x >= 0]
        print(f'{job} {backend} {len(rows)} imágenes {seconds} s', flush=True)
        return dict(job=job, backend=backend, seconds=seconds, images=len(rows), log=log.name, logSha256=digest(log),
                    traces=sorted(set(re.sub(r'^.*Path tracing on: ', '', x) for x in traces)),
                    gpuMemoryMiB=dict(baseline=valid[0] if valid else None, peak=max(valid) if valid else None,
                                      method='nvidia-smi memory.used del sistema cada 0,5 s'))
    raise RuntimeError('Sin backend')


def study(version, quality, jobs, shots, note, report=True):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    own, common = config('common.json'), lighting.config('common.json')
    require(digest(lighting.CONFIG/'common.json') == own['baseline']['commonSha256'], 'Los materiales y ajustes comunes de E.1 cambiaron')
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
    expected = common['master']
    require(version == expected['version'], 'E.1.1 parte del maestro aprobado '+expected['version'])
    before = digest(master)
    require(before == info['master']['sha256'] == expected['sha256'], f'Huella del maestro distinta: {before}')
    base = root/'validation/lighting-refinement'/version
    base.mkdir(parents=True, exist_ok=True)
    require(base.resolve() == base, 'Destino no válido')
    folder = base/f'take-{len(list(base.glob("take-*")))+1:02d}'
    folder.mkdir()
    (folder/'config').mkdir()
    for path in CONFIG.glob('*.json'):
        shutil.copy2(path, folder/'config'/path.name)
    files = sorted([HERE/'refinement.py', HERE/'refinement_report.py', HERE/'lighting.py', HERE/'lighting_report.py',
                    *CONFIG.glob('*.json'), lighting.CONFIG/'common.json', lighting.CONFIG/lighting.PROPOSALS[CONTROL],
                    *(HERE.parent/k for k in ('studio.py', 'build_automobile.py'))])
    take = dict(schemaVersion=1, phase='0.5.6-E.1.1', version=version, take=folder.name, status='running', quality=quality,
                jobsRequested=jobs, shots=shots or list(common['shots']), note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'),
                dirty=bool(git('status', '--porcelain', '--', str(ASSET))), master=dict(info['master'], shaBefore=before),
                scripts={str(p.relative_to(ASSET)): digest(p) for p in files if p.is_file()}, jobs=[])
    write(folder/'take.json', take)
    try:
        for job in jobs:
            take['jobs'].append(launch(folder, master, job, quality, shots))
            write(folder/'take.json', take)
        after = digest(master)
        require(after == before, 'El estudio alteró el maestro')
        take['master']['shaAfter'] = after
        take['images'] = {p.name: digest(p) for p in sorted(folder.glob('*.png'))}
        take['status'] = 'calibration' if quality == 'calibration' else 'complete'
        take['finished'] = datetime.now(timezone.utc).isoformat()
        write(folder/'take.json', take)
        if report:
            import refinement_report
            take['report'] = refinement_report.build(folder)
            write(folder/'take.json', take)
        print(take['status'], folder, flush=True)
    except BaseException as error:
        take['status'], take['error'] = 'incomplete', f'{type(error).__name__}: {error}'
        take['master']['shaAfter'] = digest(master)
        write(folder/'take.json', take)
        raise


if __name__ == '__main__':
    if '--' in sys.argv:
        folder, job, backend, quality, wanted = sys.argv[sys.argv.index('--')+1:]
        wanted, folder = [x for x in wanted.split(',') if x], Path(folder)
        if job == 'control':
            run_control(folder, backend, quality, wanted)
        elif job == 'regions':
            run_regions(folder, backend, quality, wanted)
        elif job.startswith('groups-'):
            run_contributions(folder, job, backend, quality, wanted)
        else:
            run_variant(folder, job, backend, quality, wanted)
    else:
        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument('version')
        cli.add_argument('--quality', choices=['calibration', 'review'], required=True)
        cli.add_argument('--variants', nargs='*', choices=list(VARIANTS), default=list(VARIANTS))
        cli.add_argument('--contributions', nargs='+', choices=[*lighting.PROPOSALS, *VARIANTS, *LIBRARY], default=[],
                         help='Solo aislar las fuentes de estas propuestas, con un grupo de luz por fuente')
        cli.add_argument('--shots', nargs='+', choices=list(lighting.config('common.json')['shots']))
        cli.add_argument('--no-control', action='store_true', help='No repetir B original')
        cli.add_argument('--look', action='store_true', help='Solo variantes: sin control, regiones, metricas ni laminas')
        cli.add_argument('--note', default='')
        args = cli.parse_args()
        require(re.fullmatch(r'v\d{3,}', args.version), 'Versión no válida')
        if args.contributions:
            jobs = ['groups-'+x for x in args.contributions]
        else:
            jobs = ([v+'-look' for v in args.variants] if args.look else
                    ['regions']+([] if args.no_control else ['control'])+args.variants)
        study(args.version, args.quality, jobs, args.shots or [], args.note, report=not (args.look or args.contributions))
