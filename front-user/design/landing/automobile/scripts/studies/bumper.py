"""Estudio E.2.1-C.1 del parachoques delantero: candidatos, luz congelada, diagnóstico y movimiento.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/bumper.py masters
    python3 -B design/landing/automobile/scripts/studies/bumper.py render set-01 --quality calibration --kinds mesh frozen
    python3 -B design/landing/automobile/scripts/studies/bumper.py render set-01 --quality review

Mismo procedimiento que flank.py (E.2.1-B), del que reutiliza la puesta en escena, los renders
fijos y las mediciones del costado. v022 siempre es el maestro oficial. Los rayos de B3 se
resuelven una vez sobre v022 y se reutilizan sin redondear; el trabajo se detiene si algo aparte
de la geometría difiere. «travel» recorre dos arcos frontales y una aproximación al anclaje;
«anchor» comprueba optical_anchor con rayos. Láminas y métricas: bumper_report.py.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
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
import flank
import hood
import lighting
import refinement

# hood.launch abre Blender con el archivo del estudio que lo llama.
hood.__file__ = __file__
PHASE = '0.5.6-E.2.1-C.1'
CONFIG = HERE/'bumper/common.json'
RIGS = flank.RIGS
DESIGNS = ['v022', 'p1', 'p2', 'p3']
KINDS = ['mesh', 'anchor', 'frozen', 'recalculated', 'secondary', 'regions', 'diagnostics', 'sweeps', 'travel']
WORKERS = 3


# ---------------------------------------------------------------- Blender

def run_lock(folder, key, spec, backend, quality):
    """Resuelve la luz sobre v022. B3 debe coincidir con la que E.2.1-B trazó sobre la misma malla."""
    import bpy
    scene = bpy.context.scene
    _, original, _, lights, found = flank.stage(scene, spec, backend, quality, key)
    history = None
    if key == 'b3':
        past = json.loads((folder/'config/baseline-b3.json').read_text())
        require(json.loads(json.dumps(lights)) == past['lights'], 'B3 no coincide con la registrada en E.2.1-B sobre D2')
        history = dict(job=spec['baseline'], lightsEqual=True)
    state = flank.snapshot(scene, original)
    write(folder/f'frozen-{key}.json', dict(source='v022', strikes=found, snapshot=state, sha256=hood.seal(state), lights=lights, historical=history))
    print('REPU_LOCK', key, len(lights), flush=True)


def locked(scene, folder, spec, backend, quality, key='b3', trace=False):
    """Escena congelada y comprobada. Con trace, solo pueden cambiar las fuentes.

    Un diseño puede tener menos láminas de toma que v022. Es la única diferencia admitida en la
    lista de piezas: queda anotada y su asignación de material se completa antes de la huella.
    """
    lock = json.loads((folder/f'frozen-{key}.json').read_text())
    device, original, before, lights, _ = flank.stage(scene, spec, backend, quality, key, None if trace else lock['strikes'])
    state, past = flank.snapshot(scene, original), lock['snapshot']
    absent = sorted(set(past['assignment'])-set(state['assignment']))
    require(all(k.startswith('intake_vane_') for k in absent), f'Faltan piezas: {absent}')
    state['assignment'].update({k: past['assignment'][k] for k in absent})
    changed = sorted(k for k in state['lights'] if state['lights'][k] != past['lights'][k])
    diff = [k for k in state if state[k] != past[k] and not (trace and k == 'lights')]
    require(not diff, f'Condiciones distintas de v022: {diff} {changed}')
    if not trace:
        require(hood.seal(state) == lock['sha256'], 'Huella de luz distinta')
    return original, before, dict(device=device, backend=backend, quality=quality, mesh=before, snapshotSha256=hood.seal(state), absentPieces=absent,
                                  equalToLock=hood.seal(state) == lock['sha256'], changedLights=changed, lights=lights)


# flank.run_beauty toma la escena congelada de aquí.
flank.locked = locked


def run_sweeps(folder, subject, spec, backend, quality):
    """Una tira se desplaza sin girar y siempre mira al frontal. Cámara fija."""
    import bpy
    from mathutils import Vector
    scene, item = bpy.context.scene, spec['sweeps']
    common = lighting.config('common.json')
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    flank.cameras(spec)
    lighting.world(scene, dict(common['environment']['world'], strength=.25))
    lighting.principled(bpy.data.materials['mat_e1_body_paint'], item['surface'])
    scene.cycles.samples = item['samples']
    rows = []
    for track, move in item['tracks'].items():
        light = hood.lamp(scene, 'e21c_sweep_'+track, move)
        light.rotation_euler = Vector(item['facing']).to_track_quat('-Z', 'Y').to_euler()
        for i in range(item['frames']):
            light.location = Vector(move['from']).lerp(Vector(move['to']), i/(item['frames']-1))
            rows.append(lighting.shoot(scene, folder, f'sweep-{track}-{subject}', f'{i:02d}', item['camera'], item['percent']))
        light.hide_render = True
    require(lighting.mesh_state(scene, original) == before, 'El barrido alteró la geometría')
    write(folder/f'job-sweeps-{subject}.json', dict(subject=subject, device=device, backend=backend, mesh=before, shots=rows))


def obstacles(scene, graph):
    """Árbol de todo lo visible del carro, para distancias de cámara."""
    from mathutils.bvhtree import BVHTree
    points, faces = [], []
    for ob in scene.objects['automobile_b'].children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        data, base, world = ob.evaluated_get(graph).data, len(points), ob.matrix_world
        points += [world @ v.co for v in data.vertices]
        faces += [tuple(base+i for i in p.vertices) for p in data.polygons]
    return BVHTree.FromPolygons(points, faces)


def sight(scene, graph, eye, goal, slack=.0002):
    """Primera pieza entre dos puntos. None si el camino está libre."""
    ray = goal-eye
    hit, point, _, _, part, _ = scene.ray_cast(graph, eye, ray.normalized(), distance=ray.length+slack)
    return None if not hit or (point-goal).length < .0002 else part.name


def run_travel(folder, subject, spec, backend, quality):
    """Arcos y aproximación con B3 congelada. Cada fotograma guarda máscara, distancia y visión del anclaje."""
    import bpy
    import numpy as np
    from mathutils import Vector
    scene, item = bpy.context.scene, spec['travel']
    original, before, record = locked(scene, folder, spec, backend, quality)
    cam = bpy.data.objects.new('e21c_travel', bpy.data.cameras.new('e21c_travel'))
    scene.collection.objects.link(cam)
    cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = 36, .05, 100
    scene.objects['body_shell'].pass_index = 1
    graph = bpy.context.evaluated_depsgraph_get()
    anchor, near = scene.objects['optical_anchor'].matrix_world.translation.copy(), obstacles(scene, graph)

    def place(own, i):
        t = i/(own['frames']-1)
        t = t*t*(3-2*t)
        cam['pixels'] = own['pixels']
        if 'from' not in own:
            mix = lambda pair: pair[0]+(pair[1]-pair[0])*t
            angle, radius = math.radians(mix(own['azimuthDeg'])), mix(own['radius'])
            tx, ty, _ = own['target']
            cam.data.lens = own['lens']
            cam.location = tx+radius*math.cos(angle), ty+radius*math.sin(angle), mix(own['height'])
            lighting.aim(cam, own['target'])
            return
        # Sale de la cámara oficial, con su giro y su desplazamiento, y termina mirando al anclaje.
        first = scene.objects[own['from']]
        start, turn = first.matrix_world.translation, first.matrix_world.to_quaternion()
        last = (Vector(own['target'])-Vector(own['position'])).to_track_quat('-Z', 'Y')
        cam.location = start.lerp(Vector(own['position']), t)
        cam.rotation_euler = turn.slerp(last, t).to_euler()
        cam.data.lens = first.data.lens+(own['lens']-first.data.lens)*t
        cam.data.shift_x, cam.data.shift_y = first.data.shift_x*(1-t), first.data.shift_y*(1-t)
        cam.data.sensor_width = first.data.sensor_width+(36-first.data.sensor_width)*t
    steps, cycles, rows = [(path, i) for path, own in item['paths'].items() for i in range(own['frames'])], scene.cycles, []
    cycles.samples = item['samples']
    for path, i in steps:
        cam.data.shift_x = cam.data.shift_y = 0
        cam.data.sensor_width = 36
        place(item['paths'][path], i)
        row = lighting.shoot(scene, folder, f'travel-{path}-{subject}', f'{i:02d}', cam.name, item['percent'])
        eye = cam.matrix_world.translation
        rows.append(dict(row, path=path, position=hood.plain(cam.location), rotation=hood.plain(cam.rotation_euler), clearanceM=round(near.find_nearest(eye)[3], 4),
                         anchorBlocker=sight(scene, graph, eye, anchor)))
    # Las máscaras van aparte: cambiar de pases invalida los datos persistentes.
    layer = bpy.context.view_layer
    cycles.samples, cycles.use_denoising, cycles.use_adaptive_sampling = 1, False, False
    layer.use_pass_position = layer.use_pass_object_index = True
    for path, i in steps:
        cam.data.shift_x = cam.data.shift_y = 0
        cam.data.sensor_width = 36
        place(item['paths'][path], i)
        extra = lighting.shoot(scene, folder, f'mask-{path}-{subject}', f'{i:02d}', cam.name, item['maskPercent'])
        (folder/extra['file']).unlink()
        data = refinement.layered(scene, folder, f'mask-{path}-{subject}-{i:02d}', dict(position=['Position.X', 'Position.Y', 'Position.Z'], part=['Object Index.X']))
        np.savez_compressed(folder/f'mask-{path}-{subject}-{i:02d}.npz', position=data['position'].astype(np.float16), shell=data['part'][..., 0] > .5)
    require(lighting.mesh_state(scene, original) == before, 'El recorrido alteró la geometría')
    write(folder/f'job-travel-{subject}.json', dict(subject=subject, shots=rows, **record))


def run_mesh(folder, subject):
    """Mediciones de capó y costado de las fases anteriores más dos rejillas del frontal."""
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    flank.run_mesh(folder, subject)
    scene, graph = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    skin = scene.objects['skin_reference'].evaluated_get(graph).data
    points, faces = [v.co.copy() for v in skin.vertices], [tuple(p.vertices) for p in skin.polygons]
    tree = BVHTree.FromPolygons(points, faces)
    xs, zs = np.arange(0, .8801, .005), np.arange(.185, .8501, .005)
    y, normal = np.full((len(zs), len(xs)), np.nan), np.full((len(zs), len(xs), 3), np.nan)
    seen, part = np.full((len(zs), len(xs)), np.nan), np.zeros((len(zs), len(xs)), np.int16)
    names, tones = sorted(o.name for o in scene.objects['automobile_b'].children_recursive if o.type == 'MESH'), {}
    paint = np.zeros((len(zs), len(xs)), bool)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            origin, way = Vector((x+1e-5, -3.5, z)), Vector((0, 1, 0))
            hit, _, face, _ = tree.ray_cast(origin, way, 2.6)
            if hit is not None:
                weights = poly_3d_calc([points[k] for k in faces[face]], hit)
                y[i, j] = hit.y
                normal[i, j] = sum((skin.vertices[k].normal*w for k, w in zip(faces[face], weights)), Vector()).normalized()
            ok, spot, _, index, ob, _ = scene.ray_cast(graph, origin, way, distance=2.6)
            if ok and ob.name in names:
                seen[i, j], part[i, j] = spot.y, names.index(ob.name)+1
                paint[i, j] = ob.name == 'body_shell' and ob.evaluated_get(graph).data.polygons[index].material_index == 0
    np.savez(folder/f'front-{subject}.npz', x=xs, z=zs, y=y, normal=normal, seen=seen, part=part, paint=paint, names=np.array(names))
    write(folder/f'job-front-{subject}.json', dict(subject=subject, design=scene.objects['body_shell'].get('frontDesign', 'v022')))


def run_anchor(folder, subject, spec):
    """optical_anchor: posición, visión desde cada cámara, espacio libre y líneas auxiliares."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import studio
    scene = bpy.context.scene
    lighting.inspection(scene, lighting.config('common.json'))
    flank.cameras(spec)
    scene.objects['curb_provisional'].hide_set(True)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    ob = scene.objects['optical_anchor']
    anchor = ob.matrix_world.translation.copy()
    strip = scene.objects['light_running_left'].evaluated_get(graph).data
    faces = sorted((p for p in strip.polygons if p.normal.y < -.3 and p.area > 1e-7), key=lambda p: p.center.x)
    spots = [p.center.copy() for p in faces[::max(1, len(faces)//60)]]
    rows = {}
    for cam in sorted((o for o in scene.objects if o.type == 'CAMERA'), key=lambda o: o.name):
        studio.activate(scene, cam)
        eye, ahead = cam.matrix_world.translation, cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        if cam.data.type == 'ORTHO' or (anchor-eye).dot(ahead) <= 0:
            continue
        u, v, _ = world_to_camera_view(scene, cam, anchor)
        found = [sight(scene, graph, eye, q-(q-eye).normalized()*.0004) for q in spots]
        rows[cam.name] = dict(uv=[u, 1-v], blocker=sight(scene, graph, eye, anchor), stripFree=sum(k is None for k in found), stripOf=len(found),
                              stripBlockers=sorted({k for k in found if k}))
    # Semiesfera delante de la tira: 600 direcciones casi uniformes hasta 1,5 m.
    outward = Vector((0, -1, 0))
    free, blockers, total = 0, {}, 0
    for i in range(1200):
        c, a = 1-2*(i+.5)/1200, math.pi*(1+5**.5)*i
        s = math.sqrt(1-c*c)
        way = Vector((s*math.cos(a), c, s*math.sin(a)))
        if way.dot(outward) < .05:
            continue
        total += 1
        hit, _, _, _, part, _ = scene.ray_cast(graph, anchor+outward*.003, way, distance=1.5)
        if hit:
            blockers[part.name] = blockers.get(part.name, 0)+1
        else:
            free += 1
    # Líneas de campo de la lámina, solo para el diagrama técnico.
    lines = []
    for k in range(9):
        lift = math.radians(-60+15*k)
        line = []
        for j in range(1, 41):
            r = .55*j/40
            angle = lift*(1-.55*j/40)
            line.append(anchor+Vector((-r*math.cos(angle)*.80, -.02-r*math.cos(angle)*.60, r*math.sin(angle))))
        lines.append([dict(point=hood.plain(q), clear=sight(scene, graph, anchor+outward*.003, q) is None) for q in line])
    draw = {}
    for name in ('e21c_anchor', 'e21c_quarter', 'cam_01_desktop', 'cam_01_mobile'):
        cam = scene.objects[name]
        studio.activate(scene, cam)
        eye = cam.matrix_world.translation
        draw[name] = [[dict(uv=[q[0], 1-q[1]], seen=sight(scene, graph, eye, Vector(p['point'])) is None, clear=p['clear'])
                       for p in line for q in [world_to_camera_view(scene, cam, Vector(p['point']))]] for line in lines]
    skin = scene.objects['skin_reference'].evaluated_get(graph).data
    tree = BVHTree.FromPolygons([v.co for v in skin.vertices], [tuple(p.vertices) for p in skin.polygons])
    spot, face, _, gap = tree.find_nearest(anchor)
    ahead = [tree.ray_cast(Vector((anchor.x, -3.5, z/200)), Vector((0, 1, 0)))[0].y for z in range(40, 140)]
    write(folder/f'job-anchor-{subject}.json', dict(
        subject=subject, world=hood.plain(anchor), local=hood.plain(ob.location), rotation=hood.plain(ob.matrix_world.to_euler()), parent=ob.parent.name,
        skinDepthMm=1000*(spot-anchor).dot(face), nearestSkinMm=1000*gap, bumperAheadMm=1000*(anchor.y-min(ahead)), cameras=rows,
        hemisphere=dict(free=free, of=total, blockers=blockers), draw=draw))


# ---------------------------------------------------------------- Controlador

def sources():
    # bumper_report.py y bumper_ablation.py anotan su propia huella en lo que producen.
    files = [HERE/f'{k}.py' for k in ('bumper', 'flank', 'hood', 'lighting', 'refinement')]
    files += [CONFIG, lighting.CONFIG/'common.json', *(refinement.CONFIG/k for k in RIGS.values()), *sorted(HERE.parent.glob('*.py'))]
    return {str(p.relative_to(ASSET)): digest(p) for p in files}


def masters(designs):
    """Construye y valida con worker.py en una raíz propia. No reserva v023."""
    root, _ = allocate('v022', read_only=True)
    folder = hood.fresh(root/'validation/bumper-refinement/masters', 'set')

    def one(design):
        for part in ('blender', 'validation'):
            (folder/part/design).mkdir(parents=True)
        path = folder/'blender'/design/f'automobile-b-clay-{design}.blend'
        start = time.monotonic()
        for action, before, extra in (('build', [], []), ('validate', [path], ['validation.json'])):
            log = folder/'validation'/design/f'{action}.log'
            with log.open('x') as stream:
                code = subprocess.run([BLENDER, '--background', '--factory-startup', *before, '--python-exit-code', '1', '--python', HERE.parent/'worker.py',
                                       '--', action, design, folder, hood.WHEELBASE, *extra], stdout=stream, stderr=subprocess.STDOUT,
                                      env=dict(os.environ, REPU_FRONT_DESIGN=design, PYTHONDONTWRITEBYTECODE='1')).returncode
            require(code == 0, f'{design} {action}: {log.read_text(errors="replace")[-900:]}')
        return design, dict(file=str(path.relative_to(folder)), sha256=digest(path), bytes=path.stat().st_size, seconds=round(time.monotonic()-start, 2))
    with ThreadPoolExecutor(WORKERS) as pool:
        made = dict(pool.map(one, designs))
    write(folder/'set.json', dict(schemaVersion=1, phase=PHASE, wheelbase=hood.WHEELBASE, created=datetime.now(timezone.utc).isoformat(),
                                  commit=git('rev-parse', 'HEAD'), masters=made, scripts=sources()))
    print(folder, json.dumps(made, indent=1), flush=True)


def render(name, quality, subjects, kinds, shots, note):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    spec, root = json.loads(CONFIG.read_text()), allocate('v022', read_only=True)[0]
    base = root/'validation/bumper-refinement'
    group = json.loads((base/'masters'/name/'set.json').read_text())
    paths = {s: base/'masters'/name/group['masters'][s]['file'] for s in subjects if s != 'v022'}
    paths['v022'] = root/'blender/v022/automobile-b-clay-v022.blend'
    expected = {s: spec['baseline']['sha256'] if s == 'v022' else group['masters'][s]['sha256'] for s in paths}
    check = lambda: {s: digest(p) for s, p in paths.items()}
    require(check() == expected, 'Huella de maestro distinta de la registrada')
    folder = hood.fresh(base/'takes', 'take')
    (folder/'config').mkdir()
    shutil.copy2(CONFIG, folder/'config/common.json')
    for rig in RIGS.values():
        shutil.copy2(refinement.CONFIG/rig, folder/'config')
    past = root/'validation/flank-refinement/takes'/spec['baseline']['historicalTake']/spec['baseline']['historicalJob']
    shutil.copy2(past, folder/'config/baseline-b3.json')
    take = dict(schemaVersion=1, phase=PHASE, take=folder.name, set=name, status='running', quality=quality, subjects=subjects, kinds=kinds, note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'), masters=expected, baselineJobSha256=digest(past), scripts=sources(), jobs=[])
    write(folder/'take.json', take)
    # Los trabajos largos primero, para que el último proceso no se quede solo.
    order = ['travel', 'frozen', 'diagnostics', 'secondary', 'sweeps', 'recalculated', 'regions', 'mesh', 'anchor']
    jobs = [f'{kind}-{s}' for kind in order if kind in kinds for s in subjects if not (kind == 'recalculated' and s == 'v022')]
    stop, samples = threading.Event(), []
    probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
    probe.start()
    start = time.monotonic()
    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            take['jobs'] += list(pool.map(lambda key: hood.launch(folder, paths['v022'], f'lock-{key}', quality, []), RIGS))
            take['jobs'] += list(pool.map(lambda j: hood.launch(folder, paths[j.rsplit('-', 1)[1]], j, quality, shots), jobs))
        require(check() == expected, 'El estudio alteró un maestro')
        take['status'] = 'calibration' if quality == 'calibration' or shots or set(kinds) != set(KINDS) else 'complete'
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
            run_lock(folder, subject, spec, backend, quality)
        elif kind == 'mesh':
            run_mesh(folder, subject)
        elif kind == 'anchor':
            run_anchor(folder, subject, spec)
        elif kind == 'regions':
            # flank.cameras llama a hood.cameras: restaurarla antes de usarla.
            hood.cameras, keep = (lambda s: (setattr(hood, 'cameras', keep), flank.cameras(s))), hood.cameras
            hood.run_regions(folder, subject, spec, backend, quality, wanted)
        elif kind in ('diagnostics', 'sweeps', 'travel'):
            {'diagnostics': flank.run_diagnostics, 'sweeps': run_sweeps, 'travel': run_travel}[kind](folder, subject, spec, backend, quality)
        else:
            flank.run_beauty(folder, kind, subject, spec, backend, quality, wanted)
    else:
        cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        action = cli.add_subparsers(dest='action', required=True)
        one = action.add_parser('masters')
        one.add_argument('--designs', nargs='+', default=DESIGNS)
        two = action.add_parser('render')
        two.add_argument('set')
        two.add_argument('--quality', choices=['calibration', 'review'], required=True)
        two.add_argument('--subjects', nargs='+', default=DESIGNS)
        two.add_argument('--kinds', nargs='+', choices=KINDS, default=KINDS)
        two.add_argument('--shots', nargs='+', default=[])
        two.add_argument('--note', default='')
        args = cli.parse_args()
        if args.action == 'masters':
            masters(args.designs)
        else:
            require('v022' in args.subjects, 'v022 es el control y no se omite')
            render(args.set, args.quality, args.subjects, args.kinds, args.shots, args.note)
