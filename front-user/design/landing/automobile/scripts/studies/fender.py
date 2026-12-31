"""Estudio E.2.1-C.2 de la aleta delantera: candidatos, luz congelada, diagnóstico y movimiento.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/fender.py masters
    python3 -B design/landing/automobile/scripts/studies/fender.py render set-01 --quality calibration --kinds mesh frozen
    python3 -B design/landing/automobile/scripts/studies/fender.py render set-01 --quality review

Mismo procedimiento que bumper.py (E.2.1-C.1), del que reutiliza candado de luz, barridos,
recorridos y rejilla frontal. v023 siempre es el maestro oficial. «anchor» añade a la prueba
radial la de tramos consecutivos y la distancia a la carrocería. Láminas: fender_report.py.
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
import bumper
import flank
import hood
import lighting
import refinement

# hood.launch abre Blender con el archivo del estudio que lo llama.
hood.__file__ = __file__
PHASE = '0.5.6-E.2.1-C.2'
CONFIG = HERE/'fender/common.json'
RIGS = flank.RIGS
DESIGNS = ['v023', 'f1', 'f2', 'f3']
BASE = 'v023'
KINDS = ['mesh', 'anchor', 'frozen', 'recalculated', 'secondary', 'regions', 'diagnostics', 'sweeps', 'travel']
WORKERS = 3


# ---------------------------------------------------------------- Blender

def run_lock(folder, key, spec, backend, quality):
    """Resuelve la luz sobre v023. B3 debe coincidir con la que E.2.1-C.1 trazó sobre P2."""
    import bpy
    scene = bpy.context.scene
    _, original, _, lights, found = flank.stage(scene, spec, backend, quality, key)
    history = None
    if key == 'b3':
        past = json.loads((folder/'config/baseline-b3.json').read_text())
        require(json.loads(json.dumps(lights)) == past['lights'], 'B3 no coincide con la registrada en E.2.1-C.1 sobre P2')
        history = dict(job=spec['baseline'], lightsEqual=True)
    state = flank.snapshot(scene, original)
    write(folder/f'frozen-{key}.json', dict(source=BASE, strikes=found, snapshot=state, sha256=hood.seal(state), lights=lights, historical=history))
    print('REPU_LOCK', key, len(lights), flush=True)


def paths(anchor, spec):
    """Curvas auxiliares del origen: las nueve radiales de C.1 y la bajada técnica al suelo.

    Solo diagnóstico. La bajada sale por delante, libra el parachoques, cae y se abre en el suelo.
    """
    from mathutils import Vector
    lines = {}
    for k in range(9):
        lift = math.radians(-60+15*k)
        lines[f'radial{-60+15*k:+03d}'] = [anchor+Vector((0, -.003, 0))]+[
            anchor+Vector((-r*math.cos(a)*.80, -.02-r*math.cos(a)*.60, r*math.sin(a)))
            for j in range(1, 41) for r in [.55*j/40] for a in [lift*(1-.55*j/40)]]
    for name, knots in spec['descent'].items():
        knots = [anchor+Vector((0, -.003, 0))]+[Vector(q) for q in knots]
        ext, line = [2*knots[0]-knots[1], *knots, 2*knots[-1]-knots[-2]], []
        for a, b, c, d in zip(ext, ext[1:], ext[2:], ext[3:]):
            line += [.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (i/24 for i in range(24))]
        lines[name] = line+[knots[-1]]
    return lines


def run_anchor(folder, subject, spec):
    """Prueba de C.1 sin cambios y, aparte, tramos consecutivos sobre la geometría evaluada."""
    import bpy
    from mathutils import Vector
    bumper.run_anchor(folder, subject, spec)
    scene, graph, item = bpy.context.scene, bpy.context.evaluated_depsgraph_get(), spec['particles']
    anchor = scene.objects['optical_anchor'].matrix_world.translation.copy()
    names, trees = [], []
    from mathutils.bvhtree import BVHTree
    for ob in scene.objects['automobile_b'].children_recursive:
        if ob.type == 'MESH' and not ob.hide_render:
            data = ob.evaluated_get(graph).data
            names.append(ob.name)
            trees.append(BVHTree.FromPolygons([ob.matrix_world @ v.co for v in data.vertices], [tuple(p.vertices) for p in data.polygons]))
    eyes = {k: scene.objects[k].matrix_world.translation.copy() for k in item['cameras']}
    rows = {}
    for name, line in paths(anchor, item).items():
        crossed, gaps, run = [], [], 0
        for i, (a, b) in enumerate(zip(line, line[1:])):
            way = b-a
            hits = sorted({n for n, tree in zip(names, trees) if tree.ray_cast(a, way.normalized(), way.length)[0] is not None})
            run += way.length
            if hits:
                crossed.append(dict(segment=i, atM=round(run, 4), parts=hits, point=hood.plain(a)))
        for q in line:
            # La salida está dentro del faro: la distancia solo cuenta fuera de su entorno.
            if (q-anchor).length > item['exitM']:
                gaps.append(min((tree.find_nearest(q)[3], n, hood.plain(q)) for n, tree in zip(names, trees)))
        gap, part, where = min(gaps)
        rows[name] = dict(points=[hood.plain(q) for q in line], lengthM=round(run, 4), crossed=crossed, minGapMm=round(1000*gap, 2), nearest=part, at=where,
                          radialBlocked=sum(bumper.sight(scene, graph, anchor+Vector((0, -.003, 0)), q) is not None for q in line[1:]),
                          fits={str(r): not crossed and 1000*gap > r for r in item['radiiMm']},
                          seen={k: sum(bumper.sight(scene, graph, eye, q) is None for q in line) for k, eye in eyes.items()}, of=len(line))
    write(folder/f'job-paths-{subject}.json', dict(subject=subject, design=scene.objects['body_shell'].get('fenderDesign', BASE), exitM=item['exitM'], radiiMm=item['radiiMm'], lines=rows))


# ---------------------------------------------------------------- Controlador

def sources():
    # fender_report.py anota su propia huella en lo que produce.
    files = [HERE/f'{k}.py' for k in ('fender', 'bumper', 'flank', 'hood', 'lighting', 'refinement')]
    files += [CONFIG, lighting.CONFIG/'common.json', *(refinement.CONFIG/k for k in RIGS.values()), *sorted(HERE.parent.glob('*.py'))]
    return {str(p.relative_to(ASSET)): digest(p) for p in files}


def masters(designs):
    """Construye y valida con worker.py en una raíz propia. No reserva v024."""
    root, _ = allocate('v023', read_only=True)
    folder = hood.fresh(root/'validation/fender-refinement/masters', 'set')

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
                                      env=dict(os.environ, REPU_FENDER_DESIGN=design, PYTHONDONTWRITEBYTECODE='1')).returncode
            require(code == 0, f'{design} {action}: {log.read_text(errors="replace")[-900:]}')
        return design, dict(file=str(path.relative_to(folder)), sha256=digest(path), bytes=path.stat().st_size, seconds=round(time.monotonic()-start, 2))
    with ThreadPoolExecutor(WORKERS) as pool:
        made = dict(pool.map(one, designs))
    write(folder/'set.json', dict(schemaVersion=1, phase=PHASE, wheelbase=hood.WHEELBASE, created=datetime.now(timezone.utc).isoformat(),
                                  commit=git('rev-parse', 'HEAD'), masters=made, scripts=sources()))
    print(folder, json.dumps(made, indent=1), flush=True)


def render(name, quality, subjects, kinds, shots, note):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    spec, root = json.loads(CONFIG.read_text()), allocate('v023', read_only=True)[0]
    base = root/'validation/fender-refinement'
    group = json.loads((base/'masters'/name/'set.json').read_text())
    paths = {s: base/'masters'/name/group['masters'][s]['file'] for s in subjects if s != 'v023'}
    paths['v023'] = root/'blender/v023/automobile-b-clay-v023.blend'
    expected = {s: spec['baseline']['sha256'] if s == 'v023' else group['masters'][s]['sha256'] for s in paths}
    check = lambda: {s: digest(p) for s, p in paths.items()}
    require(check() == expected, 'Huella de maestro distinta de la registrada')
    folder = hood.fresh(base/'takes', 'take')
    (folder/'config').mkdir()
    shutil.copy2(CONFIG, folder/'config/common.json')
    for rig in RIGS.values():
        shutil.copy2(refinement.CONFIG/rig, folder/'config')
    past = root/'validation/bumper-refinement/takes'/spec['baseline']['historicalTake']/spec['baseline']['historicalJob']
    shutil.copy2(past, folder/'config/baseline-b3.json')
    take = dict(schemaVersion=1, phase=PHASE, take=folder.name, set=name, status='running', quality=quality, subjects=subjects, kinds=kinds, note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'), masters=expected, baselineJobSha256=digest(past), scripts=sources(), jobs=[])
    write(folder/'take.json', take)
    # Los trabajos largos primero, para que el último proceso no se quede solo.
    order = ['travel', 'frozen', 'diagnostics', 'secondary', 'sweeps', 'recalculated', 'regions', 'mesh', 'anchor']
    jobs = [f'{kind}-{s}' for kind in order if kind in kinds for s in subjects if not (kind == 'recalculated' and s == 'v023')]
    stop, samples = threading.Event(), []
    probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
    probe.start()
    start = time.monotonic()
    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            take['jobs'] += list(pool.map(lambda key: hood.launch(folder, paths['v023'], f'lock-{key}', quality, []), RIGS))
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
            bumper.run_mesh(folder, subject)
        elif kind == 'anchor':
            run_anchor(folder, subject, spec)
        elif kind == 'regions':
            # flank.cameras llama a hood.cameras: restaurarla antes de usarla.
            hood.cameras, keep = (lambda s: (setattr(hood, 'cameras', keep), flank.cameras(s))), hood.cameras
            hood.run_regions(folder, subject, spec, backend, quality, wanted)
        elif kind in ('diagnostics', 'sweeps', 'travel'):
            {'diagnostics': flank.run_diagnostics, 'sweeps': bumper.run_sweeps, 'travel': bumper.run_travel}[kind](folder, subject, spec, backend, quality)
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
            require('v023' in args.subjects, 'v023 es el control y no se omite')
            render(args.set, args.quality, args.subjects, args.kinds, args.shots, args.note)
