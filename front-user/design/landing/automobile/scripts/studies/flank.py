"""Estudio E.2.1-B de puertas y estribo: candidatos, luz congelada, diagnóstico y movimiento.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/flank.py masters
    python3 -B design/landing/automobile/scripts/studies/flank.py render set-01 --quality calibration --kinds mesh frozen
    python3 -B design/landing/automobile/scripts/studies/flank.py render set-01 --quality review

Mismo procedimiento que hood.py (E.2.1-A), del que reutiliza la instantánea de la escena y el
lanzador. v021 siempre es el maestro oficial. Los rayos de B3 se resuelven una vez sobre v021
y se reutilizan sin redondear; el trabajo se detiene si algo aparte de la geometría difiere.
«recalculated» vuelve a trazarlos; «secondary» usa B1 con el mismo control. «sweeps» mueve una
fuente con la cámara fija y «travel» mueve la cámara con B3 congelada. Láminas: flank_report.py.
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
import hood
import lighting
import refinement

# hood.launch abre Blender con el archivo del estudio que lo llama.
hood.__file__ = __file__
CONFIG = HERE/'flank/common.json'
RIGS = {'b3': 'b3-magnetic-graphite.json', 'b1': 'b1-refined.json'}
DESIGNS = ['v021', 'd1', 'd2', 'd3']
KINDS = ['mesh', 'frozen', 'recalculated', 'secondary', 'regions', 'diagnostics', 'sweeps', 'travel']
WORKERS = 3


# ---------------------------------------------------------------- Blender

def cameras(spec):
    import bpy
    # La malla no cambia entre imágenes de un trabajo: sin esto, cada una la exporta de nuevo.
    bpy.context.scene.render.use_persistent_data = True
    hood_spec = {k: dict(v, lens=v.get('lens', 50)) for k, v in spec['cameras'].items()}
    hood.cameras(dict(cameras=hood_spec))
    for name, item in spec['cameras'].items():
        if 'ortho' in item:
            data = bpy.data.objects[name].data
            data.type, data.ortho_scale = 'ORTHO', item['ortho']


def stage(scene, spec, backend, quality, key, strikes=None):
    """Escena con la luz pedida. Con strikes, los rayos son los de v021 y no se trazan."""
    device, original, before, _ = lighting.prepare(scene, lighting.config('common.json'), backend, quality)
    cameras(spec)
    trace, found = refinement.strike, {}

    def strike(scene, graph, item):
        from mathutils import Vector
        name = json.dumps(item, sort_keys=True)
        if strikes is None:
            point, bounce, row = trace(scene, graph, item)
        else:
            point, bounce, row = Vector(strikes[name]['point']), Vector(strikes[name]['bounce']), strikes[name]['row']
        found[name] = dict(point=hood.plain(point), bounce=hood.plain(bounce), row=row)
        return point, bounce, row
    refinement.strike = strike
    try:
        lights = refinement.rig(scene, refinement.config(RIGS[key]))
    finally:
        refinement.strike = trace
    return device, original, before, lights, found


def snapshot(scene, original):
    state = hood.snapshot(scene, original)
    state['projection'] = {o.name: [o.data.type, o.data.ortho_scale] for o in scene.objects if o.type == 'CAMERA'}
    return state


def run_lock(folder, key, spec, backend, quality):
    """Resuelve la luz sobre v021. B3 debe coincidir con la que E.2.1-A trazó sobre la misma malla."""
    import bpy
    scene = bpy.context.scene
    _, original, before, lights, found = stage(scene, spec, backend, quality, key)
    history = None
    if key == 'b3':
        past = json.loads((folder/'config/baseline-b3.json').read_text())
        require(json.loads(json.dumps(lights)) == past['lights'], 'B3 no coincide con la registrada en E.2.1-A sobre H2')
        history = dict(job=spec['baseline'], lightsEqual=True)
    state = snapshot(scene, original)
    write(folder/f'frozen-{key}.json', dict(source='v021', strikes=found, snapshot=state, sha256=hood.seal(state), lights=lights, historical=history))
    print('REPU_LOCK', key, len(lights), flush=True)


def locked(scene, folder, spec, backend, quality, key='b3', trace=False):
    """Escena congelada y comprobada. Con trace, solo pueden cambiar las fuentes."""
    lock = json.loads((folder/f'frozen-{key}.json').read_text())
    device, original, before, lights, _ = stage(scene, spec, backend, quality, key, None if trace else lock['strikes'])
    state = snapshot(scene, original)
    changed = sorted(k for k in state['lights'] if state['lights'][k] != lock['snapshot']['lights'][k])
    diff = [k for k in state if state[k] != lock['snapshot'][k] and not (trace and k == 'lights')]
    require(not diff, f'Condiciones distintas de v021: {diff} {changed}')
    if not trace:
        require(hood.seal(state) == lock['sha256'], 'Huella de luz distinta')
    return original, before, dict(device=device, backend=backend, quality=quality, mesh=before, snapshotSha256=hood.seal(state),
                                  equalToLock=hood.seal(state) == lock['sha256'], changedLights=changed, lights=lights)


def run_beauty(folder, kind, subject, spec, backend, quality, wanted):
    import bpy
    scene = bpy.context.scene
    key = 'b1' if kind == 'secondary' else 'b3'
    original, before, record = locked(scene, folder, spec, backend, quality, key, kind == 'recalculated')
    names = {'frozen': list(spec['shots']), 'recalculated': spec['recalculatedShots'], 'secondary': spec['secondaryShots']}[kind]
    percent = lighting.config('common.json')['render']['qualities'][quality]['percent']
    rows = [lighting.shoot(scene, folder, f'{kind}-{subject}', k, spec['shots'][k], percent) for k in names if not wanted or k in wanted]
    require(lighting.mesh_state(scene, original) == before, 'La puesta en escena alteró la geometría')
    write(folder/f'job-{kind}-{subject}.json', dict(mode=kind, subject=subject, shots=rows, **record))


def run_diagnostics(folder, subject, spec, backend, quality):
    """Cebra, rasantes, neutro y especular. Iguales para todas las versiones."""
    import bpy
    scene = bpy.context.scene
    common, diag = lighting.config('common.json'), spec['diagnostics']
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    cameras(spec)
    paint = bpy.data.materials['mat_e1_body_paint']
    rows, percent, zebra = [], diag['percent'], diag['zebra']
    lighting.principled(paint, zebra['surface'])
    scene.objects['floor'].hide_render = True
    scene.cycles.samples = zebra['samples']
    for orientation in ('horizontal', 'vertical'):
        lighting.stripes(scene, zebra['bands'], orientation)
        rows += [lighting.shoot(scene, folder, f'zebra-{orientation}-{subject}', c, c, percent) for c in zebra['cameras']]
    scene.objects['floor'].hide_render = False
    lighting.world(scene, dict(common['environment']['world'], strength=.25))
    for kind, item in diag['kinds'].items():
        lighting.principled(paint, item['surface'])
        scene.cycles.samples = item['samples']
        light = hood.lamp(scene, 'e21b_'+kind, item['light'])
        rows += [lighting.shoot(scene, folder, f'{kind}-{subject}', c, c, percent) for c in item['cameras']]
        light.hide_render = True
    require(lighting.mesh_state(scene, original) == before, 'El diagnóstico alteró la geometría')
    write(folder/f'job-diagnostics-{subject}.json', dict(subject=subject, device=device, backend=backend, mesh=before, shots=rows))


def run_sweeps(folder, subject, spec, backend, quality):
    """Una tira se desplaza sin girar y siempre mira al costado. Cámara fija."""
    import bpy
    from mathutils import Vector
    scene, item = bpy.context.scene, spec['sweeps']
    common = lighting.config('common.json')
    device, original, before, _ = lighting.prepare(scene, common, backend, quality)
    cameras(spec)
    lighting.world(scene, dict(common['environment']['world'], strength=.25))
    lighting.principled(bpy.data.materials['mat_e1_body_paint'], item['surface'])
    scene.cycles.samples = item['samples']
    rows = []
    for track, move in item['tracks'].items():
        light = hood.lamp(scene, 'e21b_sweep_'+track, move)
        light.rotation_euler = Vector((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
        for i in range(item['frames']):
            light.location = Vector(move['from']).lerp(Vector(move['to']), i/(item['frames']-1))
            rows.append(lighting.shoot(scene, folder, f'sweep-{track}-{subject}', f'{i:02d}', item['camera'], item['percent']))
        light.hide_render = True
    require(lighting.mesh_state(scene, original) == before, 'El barrido alteró la geometría')
    write(folder/f'job-sweeps-{subject}.json', dict(subject=subject, device=device, backend=backend, mesh=before, shots=rows))


def run_travel(folder, subject, spec, backend, quality):
    """Arco continuo de cámara con B3 congelada. Cada fotograma guarda además su máscara."""
    import bpy
    import numpy as np
    scene, item = bpy.context.scene, spec['travel']
    original, before, record = locked(scene, folder, spec, backend, quality)
    cam = bpy.data.objects.new('e21b_travel', bpy.data.cameras.new('e21b_travel'))
    scene.collection.objects.link(cam)
    cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = 36, .1, 100
    scene.objects['body_shell'].pass_index = 1
    layer, cycles, rows = bpy.context.view_layer, scene.cycles, []
    tx, ty, tz = item['target']

    def place(path, i):
        own, t = item['paths'][path], i/(item['frames']-1)
        t = t*t*(3-2*t)
        mix = lambda pair: pair[0]+(pair[1]-pair[0])*t
        angle, radius = math.radians(mix(item['azimuthDeg'])), mix(own['radius'])
        cam.data.lens, cam['pixels'] = own['lens'], own['pixels']
        cam.location = tx+radius*math.cos(angle), ty+radius*math.sin(angle), mix(item['height'])
        lighting.aim(cam, item['target'])
    steps = [(path, i) for path in item['paths'] for i in range(item['frames'])]
    cycles.samples = item['samples']
    for path, i in steps:
        place(path, i)
        row = lighting.shoot(scene, folder, f'travel-{path}-{subject}', f'{i:02d}', cam.name, item['percent'])
        rows.append(dict(row, position=hood.plain(cam.location), rotation=hood.plain(cam.rotation_euler)))
    # Las máscaras van aparte: cambiar de pases invalida los datos persistentes.
    cycles.samples, cycles.use_denoising, cycles.use_adaptive_sampling = 1, False, False
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = True
    for path, i in steps:
        place(path, i)
        extra = lighting.shoot(scene, folder, f'mask-{path}-{subject}', f'{i:02d}', cam.name, item['maskPercent'])
        (folder/extra['file']).unlink()
        data = refinement.layered(scene, folder, f'mask-{path}-{subject}-{i:02d}', dict(
            position=['Position.X', 'Position.Y', 'Position.Z'], part=['Object Index.X']))
        np.savez_compressed(folder/f'mask-{path}-{subject}-{i:02d}.npz', position=data['position'].astype(np.float32), shell=data['part'][..., 0] > .5)
    require(lighting.mesh_state(scene, original) == before, 'El recorrido alteró la geometría')
    write(folder/f'job-travel-{subject}.json', dict(subject=subject, shots=rows, **record))


def run_mesh(folder, subject):
    """Lo mismo que hood.py más rejilla del costado, juntas visibles y manijas."""
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    hood.run_mesh(folder, subject)
    scene, graph = bpy.context.scene, bpy.context.evaluated_depsgraph_get()

    def tree_of(name):
        data = scene.objects[name].evaluated_get(graph).data
        points, faces = [v.co.copy() for v in data.vertices], [tuple(p.vertices) for p in data.polygons]
        return data, points, faces, BVHTree.FromPolygons(points, faces)
    skin, points, faces, tree = tree_of('skin_reference')
    ys, zs = np.arange(-1.70, 1.9001, .005), np.arange(.185, 1.0201, .005)
    x, normal = np.full((len(zs), len(ys)), np.nan), np.full((len(zs), len(ys), 3), np.nan)
    for i, z in enumerate(zs):
        for j, y in enumerate(ys):
            hit, _, face, _ = tree.ray_cast(Vector((2, y, z)), Vector((-1, 0, 0)), 1.6)
            if hit is None:
                continue
            weights = poly_3d_calc([points[k] for k in faces[face]], hit)
            x[i, j] = hit.x
            normal[i, j] = sum((skin.vertices[k].normal*w for k, w in zip(faces[face], weights)), Vector()).normalized()
    # Junta: el eje sale del negativo; anchura y profundidad, de la chapa ya cortada.
    _, _, _, shell = tree_of('body_shell')
    seams, offsets = {}, np.arange(-.006, .00601, .0001)
    for name in ('front', 'middle', 'rear'):
        raw = np.array([v.co[:] for v in scene.objects['cut_shut_'+name].data.vertices]).reshape(-1, 8, 3)
        rows = []
        for ring in raw:
            center, across = ring.mean(0), Vector(ring[0]-ring[7]).normalized()
            hit, _, face, _ = tree.find_nearest(Vector(center))
            weights = poly_3d_calc([points[k] for k in faces[face]], hit)
            up = sum((skin.vertices[k].normal*w for k, w in zip(faces[face], weights)), Vector()).normalized()
            depth = []
            for s in offsets:
                spot = shell.ray_cast(hit+across*float(s)+up*.02, -up, .06)
                depth.append(np.nan if spot[0] is None else (spot[3]-.02)*1000)
            depth = np.array(depth)
            valid = np.isfinite(depth).all()
            rows.append([*hit, float((depth > 1).sum()*.1) if valid else np.nan, float(depth.max()) if valid else np.nan,
                         float(abs(depth[0]-depth[-1])) if valid else np.nan])
        seams[name] = np.array(rows)
    handles = {}
    for i in range(2):
        data = scene.objects[f'handle_{i}_left'].evaluated_get(graph).data
        gap = []
        for v in data.vertices:
            hit, _, face, _ = tree.find_nearest(v.co)
            gap.append((v.co-hit).dot(skin.polygons[face].normal)*1000)
        c = np.mean([v.co[:] for v in data.vertices], axis=0)
        handles[f'handle_{i}'] = dict(center=c.tolist(), proudMm=max(gap), buriedMm=min(gap),
                                      facePlaneSpreadMm=float(np.ptp([g for g in gap if g > max(gap)-.8])))
    np.savez(folder/f'flank-{subject}.npz', y=ys, z=zs, x=x, normal=normal, **{'seam_'+k: v for k, v in seams.items()})
    write(folder/f'job-flank-{subject}.json', dict(subject=subject, design=scene.objects['body_shell'].get('flankDesign', 'v021'), handles=handles))


# ---------------------------------------------------------------- Controlador

def sources():
    # flank_report.py y flank_ablation.py anotan su propia huella en lo que producen.
    files = [HERE/'flank.py', CONFIG, HERE/'hood.py', HERE/'lighting.py', HERE/'refinement.py',
             lighting.CONFIG/'common.json', *(refinement.CONFIG/k for k in RIGS.values()), *sorted(HERE.parent.glob('*.py'))]
    return {str(p.relative_to(ASSET)): digest(p) for p in files if p.is_file()}


def masters(designs):
    """Construye y valida con worker.py en una raíz propia. No reserva v022."""
    root, _ = allocate('v021', read_only=True)
    folder = hood.fresh(root/'validation/flank-refinement/masters', 'set')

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
                                      env=dict(os.environ, REPU_FLANK_DESIGN=design, PYTHONDONTWRITEBYTECODE='1')).returncode
            require(code == 0, f'{design} {action}: {log.read_text(errors="replace")[-900:]}')
        return design, dict(file=str(path.relative_to(folder)), sha256=digest(path), bytes=path.stat().st_size, seconds=round(time.monotonic()-start, 2))
    with ThreadPoolExecutor(WORKERS) as pool:
        made = dict(pool.map(one, designs))
    write(folder/'set.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-B', wheelbase=hood.WHEELBASE, created=datetime.now(timezone.utc).isoformat(),
                                  commit=git('rev-parse', 'HEAD'), masters=made, scripts=sources()))
    print(folder, json.dumps(made, indent=1), flush=True)


def render(name, quality, subjects, kinds, shots, note):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    spec, root = json.loads(CONFIG.read_text()), allocate('v021', read_only=True)[0]
    base = root/'validation/flank-refinement'
    group = json.loads((base/'masters'/name/'set.json').read_text())
    paths = {s: base/'masters'/name/group['masters'][s]['file'] for s in subjects if s != 'v021'}
    paths['v021'] = root/'blender/v021/automobile-b-clay-v021.blend'
    expected = {s: spec['baseline']['sha256'] if s == 'v021' else group['masters'][s]['sha256'] for s in paths}
    check = lambda: {s: digest(p) for s, p in paths.items()}
    require(check() == expected, 'Huella de maestro distinta de la registrada')
    folder = hood.fresh(base/'takes', 'take')
    (folder/'config').mkdir()
    shutil.copy2(CONFIG, folder/'config/common.json')
    for rig in RIGS.values():
        shutil.copy2(refinement.CONFIG/rig, folder/'config')
    past = root/'validation/hood-refinement/takes'/spec['baseline']['historicalTake']/spec['baseline']['historicalJob']
    shutil.copy2(past, folder/'config/baseline-b3.json')
    take = dict(schemaVersion=1, phase='0.5.6-E.2.1-B', take=folder.name, set=name, status='running', quality=quality, subjects=subjects, kinds=kinds, note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'), masters=expected, baselineJobSha256=digest(past), scripts=sources(), jobs=[])
    write(folder/'take.json', take)
    # Los trabajos largos primero, para que el último proceso no se quede solo.
    order = ['frozen', 'travel', 'diagnostics', 'secondary', 'sweeps', 'recalculated', 'regions', 'mesh']
    jobs = [f'{kind}-{s}' for kind in order if kind in kinds for s in subjects if not (kind == 'recalculated' and s == 'v021')]
    stop, samples = threading.Event(), []
    probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
    probe.start()
    start = time.monotonic()
    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            take['jobs'] += list(pool.map(lambda key: hood.launch(folder, paths['v021'], f'lock-{key}', quality, []), RIGS))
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
        elif kind == 'regions':
            hood.cameras, keep = (lambda s: (setattr(hood, 'cameras', keep), cameras(s))), hood.cameras
            hood.run_regions(folder, subject, spec, backend, quality, wanted)
        elif kind in ('diagnostics', 'sweeps', 'travel'):
            {'diagnostics': run_diagnostics, 'sweeps': run_sweeps, 'travel': run_travel}[kind](folder, subject, spec, backend, quality)
        else:
            run_beauty(folder, kind, subject, spec, backend, quality, wanted)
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
            require('v021' in args.subjects, 'v021 es el control y no se omite')
            render(args.set, args.quality, args.subjects, args.kinds, args.shots, args.note)
