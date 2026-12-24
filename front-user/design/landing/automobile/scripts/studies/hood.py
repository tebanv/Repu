"""Estudio E.2.1-A del capó del automóvil B: candidatos, luz congelada y diagnóstico.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/hood.py masters
    python3 -B design/landing/automobile/scripts/studies/hood.py render set-01 --quality calibration
    python3 -B design/landing/automobile/scripts/studies/hood.py render set-01 --quality review

«masters» construye y valida cada diseño de surface.HOODS con worker.py en
validation/hood-refinement/masters/set-NN: no reserva versiones del maestro. «render»
crea validation/hood-refinement/takes/take-NN. v020 siempre es el maestro oficial.

Luz congelada: el sistema de B3 coloca seis fuentes con un rayo contra la carrocería.
Ese rayo se resuelve una vez sobre v020 y se reutiliza con toda su precisión en cada
candidato. El trabajo compara la instantánea completa de luces, materiales, mundo,
cámaras y render con la de v020 y se detiene si algo difiere. Luz recalculada: el mismo
sistema traza los rayos sobre el candidato. Métricas y láminas: hood_report.py.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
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
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
from build_automobile import BLENDER, allocate, digest, git, require, write
import lighting
import refinement

CONFIG = HERE/'hood/common.json'
WHEELBASE = 'extendedWheelbase'
# Tres procesos caben con holgura en los 8 GiB de la GPU: la escena ocupa menos de 1 GiB.
WORKERS = 3


# ---------------------------------------------------------------- Blender

def cameras(spec):
    import bpy
    group = lighting.collection('e21_cameras')
    for name, item in spec['cameras'].items():
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        group.objects.link(cam)
        cam.location = item['position']
        lighting.aim(cam, item['target'])
        cam.data.lens, cam.data.sensor_width = item['lens'], 36
        cam.data.clip_start, cam.data.clip_end = .1, 100
        cam['pixels'] = item['pixels']


def plain(value):
    """Valor de Blender sin redondear, apto para JSON."""
    if isinstance(value, (bool, int, float, str)) or value is None:
        return value
    if hasattr(value, 'name'):
        return value.name
    return [plain(x) for x in value]


def nodes(tree):
    rows = {}
    for node in tree.nodes:
        row = {s.identifier: plain(s.default_value) for s in node.inputs if hasattr(s, 'default_value')}
        for key in ('operation', 'interpolation_type', 'gradient_type', 'blend_type'):
            if hasattr(node, key):
                row[key] = getattr(node, key)
        if hasattr(node, 'color_ramp'):
            row['ramp'] = [[e.position, plain(e.color)] for e in node.color_ramp.elements]
        rows[node.name] = row
    return dict(nodes=rows, links=sorted(f'{a.from_node.name}.{a.from_socket.identifier}>{a.to_node.name}.{a.to_socket.identifier}'
                                         for a in tree.links))


def linking(group):
    if group is None:
        return None
    return sorted([o.name, c.light_linking.link_state] for o, c in zip(group.objects, group.collection_objects))


def snapshot(scene, original):
    """Todo lo que debe quedar congelado, sin redondear. La geometría del carro no entra."""
    import bpy
    bpy.context.view_layer.update()
    result = dict(lights={}, stage={}, cameras={}, materials={}, world=nodes(scene.world.node_tree))
    for ob in scene.objects:
        matrix = plain([x for row in ob.matrix_world for x in row])
        seen = [ob.visible_camera, ob.visible_diffuse, ob.visible_glossy, ob.visible_shadow, ob.hide_render]
        if ob.type == 'LIGHT' and ob.name not in original:
            lamp = ob.data
            result['lights'][ob.name] = dict(matrix=matrix, visibility=seen, energy=lamp.energy, color=plain(lamp.color), size=lamp.size,
                                             sizeY=lamp.size_y, shape=lamp.shape, spread=lamp.spread, tree=nodes(lamp.node_tree) if lamp.use_nodes else None,
                                             receivers=linking(ob.light_linking.receiver_collection), blockers=linking(ob.light_linking.blocker_collection))
        elif ob.type == 'MESH' and ob.name not in original:
            result['stage'][ob.name] = dict(matrix=matrix, visibility=seen, vertices=[plain(v.co) for v in ob.data.vertices])
        elif ob.type == 'CAMERA':
            cam = ob.data
            result['cameras'][ob.name] = dict(matrix=matrix, lens=cam.lens, shift=[cam.shift_x, cam.shift_y], sensor=[cam.sensor_width, cam.sensor_height],
                                              clip=[cam.clip_start, cam.clip_end], pixels=plain(ob['pixels']))
    result['materials'] = {m.name: nodes(m.node_tree) for m in bpy.data.materials if m.use_nodes}
    result['assignment'] = {o.name: [s.material.name if s.material else None for s in o.material_slots] for o in scene.objects if o.type == 'MESH'}
    cycles, view = scene.cycles, scene.view_settings
    result['render'] = dict(samples=cycles.samples, seed=cycles.seed, bounces=cycles.max_bounces, adaptive=cycles.adaptive_threshold,
                            denoise=[cycles.use_denoising, cycles.denoiser], view=[view.view_transform, view.look, view.exposure, view.gamma],
                            display=scene.display_settings.display_device)
    return result


def seal(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def stage(scene, spec, backend, quality, strikes=None):
    """Escena de B3. Con strikes, los seis rayos son los de v020 y no se trazan."""
    device, original, before, _ = lighting.prepare(scene, lighting.config('common.json'), backend, quality)
    cameras(spec)
    trace, found = refinement.strike, {}

    def strike(scene, graph, item):
        key = json.dumps(item, sort_keys=True)
        if strikes is None:
            point, bounce, row = trace(scene, graph, item)
        else:
            from mathutils import Vector
            point, bounce, row = Vector(strikes[key]['point']), Vector(strikes[key]['bounce']), strikes[key]['row']
        found[key] = dict(point=plain(point), bounce=plain(bounce), row=row)
        return point, bounce, row
    refinement.strike = strike
    try:
        lights = refinement.rig(scene, refinement.config('b3-magnetic-graphite.json'))
    finally:
        refinement.strike = trace
    return device, original, before, lights, found


def run_lock(folder, spec, backend, quality):
    """Resuelve B3 sobre v020 y lo compara con el registro de la toma final de E.1.1."""
    import bpy
    scene = bpy.context.scene
    _, original, before, lights, found = stage(scene, spec, backend, quality)
    history = json.loads((folder/'config'/'baseline-b3.json').read_text())
    require(before == history['mesh'], 'La malla de v020 no es la de la toma histórica')
    strip = lambda rows: [{k: v for k, v in r.items()} for r in rows]
    require(json.loads(json.dumps(strip(lights))) == history['lights'], 'La reconstrucción de B3 no coincide con el registro histórico')
    state = snapshot(scene, original)
    write(folder/'frozen.json', dict(source='v020', strikes=found, snapshot=state, sha256=seal(state), lights=lights,
                                     historical=dict(job=spec['baseline'], lightsEqual=True, meshEqual=True)))
    print('REPU_LOCK', len(lights), 'elementos iguales al registro', flush=True)


def run_beauty(folder, mode, subject, spec, backend, quality, wanted):
    import bpy
    scene = bpy.context.scene
    lock = json.loads((folder/'frozen.json').read_text())
    device, original, before, lights, found = stage(scene, spec, backend, quality, lock['strikes'] if mode == 'frozen' else None)
    state = snapshot(scene, original)
    changed = sorted(k for k in state['lights'] if state['lights'][k] != lock['snapshot']['lights'][k])
    if mode == 'frozen':
        diff = [k for k in state if state[k] != lock['snapshot'][k]]
        require(not diff and seal(state) == lock['sha256'], f'Luz congelada distinta de v020: {diff} {changed}')
    else:
        rest = [k for k in state if k != 'lights' and state[k] != lock['snapshot'][k]]
        require(not rest, f'La luz recalculada cambió algo más que las fuentes: {rest}')
    shots = {k: v for k, v in spec['shots'].items() if k in (wanted or (spec['shots'] if mode == 'frozen' else spec['recalculatedShots']))}
    percent = lighting.config('common.json')['render']['qualities'][quality]['percent']
    rows = [lighting.shoot(scene, folder, f'{mode}-{subject}', name, camera, percent) for name, camera in shots.items()]
    require(lighting.mesh_state(scene, original) == before, 'La puesta en escena alteró la geometría')
    write(folder/f'job-{mode}-{subject}.json', dict(mode=mode, subject=subject, device=device, backend=backend, quality=quality, mesh=before, shots=rows,
                                                    snapshotSha256=seal(state), equalToLock=seal(state) == lock['sha256'], changedLights=changed, lights=lights))


def lamp(scene, name, item, color=(1, 1, 1)):
    import bpy
    ob = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA'))
    lighting.collection('e21_diagnostics').objects.link(ob)
    ob.data.shape, ob.data.energy, ob.data.color = 'RECTANGLE', item['power'], color
    ob.data.size, ob.data.size_y = item['size']
    ob.visible_camera = False
    if 'position' in item:
        ob.location = item['position']
        lighting.aim(ob, item['target'])
    return ob


def run_diagnostics(folder, subject, spec, backend, quality):
    """Cebra, rasante, neutro, especular y movimiento. Iguales para todas las versiones."""
    import bpy
    from mathutils import Vector
    scene = bpy.context.scene
    common, diag = lighting.config('common.json'), spec['diagnostics']
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    cameras(spec)
    paint = bpy.data.materials['mat_e1_body_paint']
    rows, percent = [], diag['percent']
    lighting.principled(paint, diag['zebra']['surface'])
    scene.objects['floor'].hide_render = True
    scene.cycles.samples = diag['zebra']['samples']
    for orientation in ('horizontal', 'vertical'):
        lighting.stripes(scene, diag['zebra']['bands'], orientation)
        rows += [lighting.shoot(scene, folder, f'zebra-{orientation}-{subject}', c, c, percent) for c in diag['zebra']['cameras']]
    scene.objects['floor'].hide_render = False
    lighting.world(scene, dict(common['environment']['world'], strength=.25))
    for kind in ('grazing', 'neutral', 'gloss'):
        item = diag[kind]
        lighting.principled(paint, item['surface'])
        scene.cycles.samples = item['samples']
        light = lamp(scene, 'e21_'+kind, item['light'])
        rows += [lighting.shoot(scene, folder, f'{kind}-{subject}', c, c, percent) for c in item['cameras']]
        light.hide_render = True
    move = diag['motion']
    lighting.principled(paint, move['surface'])
    scene.cycles.samples = move['samples']
    for track, item in move['tracks'].items():
        light = lamp(scene, 'e21_motion_'+track, item)
        for i in range(move['frames']):
            light.location = Vector(item['from']).lerp(Vector(item['to']), i/(move['frames']-1))
            # Mira siempre hacia abajo: solo se desplaza.
            light.rotation_euler = (0, 0, 0)
            rows.append(lighting.shoot(scene, folder, f'motion-{track}-{subject}', f'{i:02d}', move['camera'], move['percent']))
        light.hide_render = True
    require(lighting.mesh_state(scene, original) == before, 'El diagnóstico alteró la geometría')
    write(folder/f'job-diagnostics-{subject}.json', dict(subject=subject, device=device, backend=backend, quality=quality, mesh=before, shots=rows))


def run_regions(folder, subject, spec, backend, quality, wanted):
    """Posición, normal y pieza por píxel, con el mismo encuadre que cada render."""
    import bpy
    import numpy as np
    scene = bpy.context.scene
    device, original, before, _ = lighting.prepare(scene, lighting.config('common.json'), backend, quality)
    cameras(spec)
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = 1, False, False
    layer = bpy.context.view_layer
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = layer.use_pass_material_index = True
    names = sorted(o.name for o in scene.objects if o.type == 'MESH')
    mats = sorted(m.name for m in bpy.data.materials)
    for i, name in enumerate(names):
        scene.objects[name].pass_index = i+1
    for i, name in enumerate(mats):
        bpy.data.materials[name].pass_index = i+1
    percent = lighting.config('common.json')['render']['qualities'][quality]['percent']
    rows = []
    for name, camera in spec['shots'].items():
        if wanted and name not in wanted:
            continue
        rows.append(lighting.shoot(scene, folder, f'preview-{subject}', name, camera, percent))
        (folder/rows[-1]['file']).unlink()
        # refinement.layered usa un EXR temporal con este nombre: propio de cada sujeto.
        data = refinement.layered(scene, folder, f'{subject}-{name}', dict(
            position=['Position.X', 'Position.Y', 'Position.Z'], normal=['Normal.X', 'Normal.Y', 'Normal.Z'],
            part=['Object Index.X'], material=['Material Index.X']))
        np.savez(folder/f'region-{subject}-{name}.npz', position=data['position'].astype(np.float32), normal=data['normal'].astype(np.float16),
                 part=np.rint(data['part'][..., 0]).astype(np.uint16), material=np.rint(data['material'][..., 0]).astype(np.uint16))
    require(lighting.mesh_state(scene, original) == before, 'Las regiones alteraron la geometría')
    write(folder/f'job-regions-{subject}.json', dict(subject=subject, device=device, backend=backend, mesh=before, objects=names, materials=mats, shots=rows))


def run_mesh(folder, subject):
    """Malla evaluada: consumo por pieza, caja, anclaje y rejilla de 5 mm del capó."""
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    pieces, clouds = {}, {}
    helpers = {'skin_reference'}
    for ob in scene.objects:
        if ob.type != 'MESH':
            continue
        mesh = ob.evaluated_get(graph).to_mesh()
        mesh.calc_loop_triangles()
        co = np.empty(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get('co', co)
        world = np.array(ob.matrix_world)
        co = co.reshape(-1, 3) @ world[:3, :3].T+world[:3, 3]
        node, chain = ob, []
        while node.parent:
            node = node.parent
            chain.append(node.name)
        pieces[ob.name] = dict(triangles=len(mesh.loop_triangles), vertices=len(mesh.vertices), car='automobile_b' in chain and ob.name not in helpers and not ob.hide_render)
        clouds[ob.name] = co.astype(np.float32)
        if ob.name == 'body_shell':
            tri = np.empty(len(mesh.loop_triangles)*3, np.int32)
            mesh.loop_triangles.foreach_get('vertices', tri)
            p = co[tri.reshape(-1, 3)]
            n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
            up = n[:, 2]/np.maximum(np.linalg.norm(n, axis=1), 1e-12)
            c = p.mean(axis=1)
            hood = int(((c[:, 1] > -1.97) & (c[:, 1] < -.86) & (c[:, 2] > .78) & (up > .55)).sum())
        ob.evaluated_get(graph).to_mesh_clear()
    skin = scene.objects['skin_reference'].evaluated_get(graph).data
    points = [v.co.copy() for v in skin.vertices]
    tree = BVHTree.FromPolygons(points, [tuple(p.vertices) for p in skin.polygons])
    xs, ys = np.arange(0, .9001, .005), np.arange(-2.0, -.6999, .005)
    z, normal = np.full((len(ys), len(xs)), np.nan), np.full((len(ys), len(xs), 3), np.nan)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            hit, _, face, _ = tree.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))
            if hit is None:
                continue
            ring = skin.polygons[face].vertices
            weights = poly_3d_calc([points[k] for k in ring], hit)
            z[i, j] = hit.z
            normal[i, j] = sum((skin.vertices[k].normal*w for k, w in zip(ring, weights)), Vector()).normalized()
    np.savez(folder/f'grid-{subject}.npz', x=xs, y=ys, z=z, normal=normal)
    np.savez(folder/f'cloud-{subject}.npz', **clouds)
    car = np.concatenate([clouds[k] for k, v in pieces.items() if v['car']])
    anchor = scene.objects['optical_anchor'].matrix_world.translation
    write(folder/f'job-mesh-{subject}.json', dict(
        subject=subject, design=scene.objects['body_shell'].get('hoodDesign', 'v020'), pieces=pieces, hoodTriangles=hood,
        carTriangles=sum(v['triangles'] for v in pieces.values() if v['car']), bounds=[co.tolist() for co in (car.min(axis=0), car.max(axis=0))],
        anchor=plain(anchor), state=lighting.mesh_state(scene, sorted(o.name for o in scene.objects))))


# ---------------------------------------------------------------- Controlador

def launch(folder, master, job, quality, shots):
    """Un proceso limpio por trabajo. OptiX y, solo si falla el dispositivo, CUDA."""
    for backend in ('OPTIX', 'CUDA'):
        log = folder/f'job-{job}-{backend.lower()}.log'
        cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', master, '--python-exit-code', '1',
               '--python', Path(__file__).resolve(), '--', folder, job, backend, quality, ','.join(shots)]
        start = time.monotonic()
        with log.open('x') as stream:
            code = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        seconds, text = round(time.monotonic()-start, 2), log.read_text(errors='replace')
        if code:
            if 'Traceback' in text:
                raise RuntimeError(f'Error en {job}: {text.split("Traceback")[-1].strip()[-900:]}')
            print(job, backend, text[-1200:], flush=True)
            continue
        rows = [x for x in text.splitlines() if x.startswith('REPU_SHOT ')]
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(len(traces) == len(rows) and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper() and 'CPU' not in x for x in traces),
                f'GPU sin verificar en {job}')
        print(f'{job} {backend} {len(rows)} imágenes {seconds} s', flush=True)
        return dict(job=job, backend=backend if rows else None, seconds=seconds, images=len(rows), log=log.name,
                    traces=sorted(set(re.sub(r'^.*Path tracing on: ', '', x) for x in traces)))
    raise RuntimeError(f'Fallaron OptiX y CUDA en {job}')


def sources():
    files = [HERE/'hood.py', HERE/'hood_report.py', CONFIG, HERE/'lighting.py', HERE/'refinement.py', lighting.CONFIG/'common.json',
             refinement.CONFIG/'b3-magnetic-graphite.json', *sorted(HERE.parent.glob('*.py'))]
    return {str(p.relative_to(ASSET)): digest(p) for p in files if p.is_file()}


def fresh(base, prefix):
    base.mkdir(parents=True, exist_ok=True)
    require(base.resolve() == base, 'Destino no válido')
    folder = base/f'{prefix}-{len(list(base.glob(prefix+"-*")))+1:02d}'
    folder.mkdir()
    return folder


def masters(designs):
    """Construye con worker.py en una raíz propia. No toca blender/ ni reserva v021."""
    root, _ = allocate('v020', read_only=True)
    folder = fresh(root/'validation/hood-refinement/masters', 'set')

    def one(design):
        for part in ('blender', 'validation'):
            (folder/part/design).mkdir(parents=True)
        path = folder/'blender'/design/f'automobile-b-clay-{design}.blend'
        start = time.monotonic()
        for action, before, extra in (('build', [], []), ('validate', [path], ['validation.json'])):
            log = folder/'validation'/design/f'{action}.log'
            with log.open('x') as stream:
                code = subprocess.run([BLENDER, '--background', '--factory-startup', *before, '--python-exit-code', '1', '--python', HERE.parent/'worker.py',
                                       '--', action, design, folder, WHEELBASE, *extra], stdout=stream, stderr=subprocess.STDOUT,
                                      env=dict(os.environ, REPU_HOOD_DESIGN=design, PYTHONDONTWRITEBYTECODE='1')).returncode
            require(code == 0, f'{design} {action}: {log.read_text(errors="replace")[-900:]}')
        return design, dict(file=str(path.relative_to(folder)), sha256=digest(path), bytes=path.stat().st_size, seconds=round(time.monotonic()-start, 2))
    with ThreadPoolExecutor(WORKERS) as pool:
        made = dict(pool.map(one, designs))
    write(folder/'set.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-A', wheelbase=WHEELBASE, created=datetime.now(timezone.utc).isoformat(),
                                  commit=git('rev-parse', 'HEAD'), masters=made, scripts=sources()))
    print(folder, json.dumps(made, indent=1), flush=True)


def render(name, quality, subjects, kinds, shots, note):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    spec, root = json.loads(CONFIG.read_text()), allocate('v020', read_only=True)[0]
    base = root/'validation/hood-refinement'
    group = json.loads((base/'masters'/name/'set.json').read_text())
    official = lighting.config('common.json')['master']
    paths = {s: base/'masters'/name/group['masters'][s]['file'] for s in subjects if s != 'v020'}
    paths['v020'] = root/'blender/v020/automobile-b-clay-v020.blend'
    expected = {s: official['sha256'] if s == 'v020' else group['masters'][s]['sha256'] for s in paths}
    check = lambda: {s: digest(p) for s, p in paths.items()}
    require(check() == expected, 'Huella de maestro distinta de la registrada')
    folder = fresh(base/'takes', 'take')
    (folder/'config').mkdir()
    shutil.copy2(CONFIG, folder/'config/common.json')
    shutil.copy2(refinement.CONFIG/'b3-magnetic-graphite.json', folder/'config')
    past = root/'validation/lighting-refinement/v020'/spec['baseline']['lightingTake']/spec['baseline']['lightingJob']
    shutil.copy2(past, folder/'config/baseline-b3.json')
    take = dict(schemaVersion=1, phase='0.5.6-E.2.1-A', take=folder.name, set=name, status='running', quality=quality, subjects=subjects, kinds=kinds, note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'), masters=expected, baselineJobSha256=digest(past),
                scripts=sources(), jobs=[])
    write(folder/'take.json', take)
    jobs = [f'{kind}-{s}' for kind in kinds for s in subjects if not (kind == 'recalculated' and s == 'v020')]
    stop, samples = threading.Event(), []
    probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
    probe.start()
    start = time.monotonic()
    try:
        take['jobs'].append(launch(folder, paths['v020'], 'lock', quality, []))
        with ThreadPoolExecutor(WORKERS) as pool:
            take['jobs'] += list(pool.map(lambda j: launch(folder, paths[j.split('-', 1)[1]], j, quality, shots), jobs))
        require(check() == expected, 'El estudio alteró un maestro')
        take['status'] = 'calibration' if quality == 'calibration' else 'complete'
        take['images'] = {p.name: digest(p) for p in sorted(folder.glob('*.png'))}
    except BaseException as error:
        take['status'], take['error'] = 'incomplete', f'{type(error).__name__}: {error}'
        raise
    finally:
        stop.set()
        probe.join()
        valid = [x for x in samples if x >= 0]
        take.update(seconds=round(time.monotonic()-start, 1), workers=WORKERS, finished=datetime.now(timezone.utc).isoformat(),
                    gpuMemoryMiB=dict(baseline=valid[0], peak=max(valid), method='nvidia-smi memory.used del sistema cada 0,5 s') if valid else None)
        write(folder/'take.json', take)
    print(take['status'], folder, take['seconds'], 's', flush=True)


if __name__ == '__main__':
    if '--' in sys.argv:
        folder, job, backend, quality, wanted = sys.argv[sys.argv.index('--')+1:]
        folder, wanted = Path(folder), [x for x in wanted.split(',') if x]
        spec = json.loads((folder/'config/common.json').read_text())
        kind, _, subject = job.partition('-')
        if kind == 'lock':
            run_lock(folder, spec, backend, quality)
        elif kind == 'mesh':
            run_mesh(folder, subject)
        elif kind == 'regions':
            run_regions(folder, subject, spec, backend, quality, wanted)
        elif kind == 'diagnostics':
            run_diagnostics(folder, subject, spec, backend, quality)
        else:
            run_beauty(folder, kind, subject, spec, backend, quality, wanted)
    else:
        cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        action = cli.add_subparsers(dest='action', required=True)
        one = action.add_parser('masters')
        one.add_argument('--designs', nargs='+', default=['v020', 'h1', 'h2'])
        two = action.add_parser('render')
        two.add_argument('set')
        two.add_argument('--quality', choices=['calibration', 'review'], required=True)
        two.add_argument('--subjects', nargs='+', default=['v020', 'h1', 'h2'])
        two.add_argument('--kinds', nargs='+', choices=['mesh', 'frozen', 'recalculated', 'regions', 'diagnostics'],
                         default=['mesh', 'frozen', 'recalculated', 'regions', 'diagnostics'])
        two.add_argument('--shots', nargs='+', default=[])
        two.add_argument('--note', default='')
        args = cli.parse_args()
        if args.action == 'masters':
            masters(args.designs)
        else:
            require('v020' in args.subjects, 'v020 es el control y no se omite')
            render(args.set, args.quality, args.subjects, args.kinds, args.shots, args.note)
