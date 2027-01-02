"""Estudio E.2.1-C.3 de la aleta trasera: candidatos, luz congelada, diagnóstico y movimiento.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/rear_arch.py masters
    python3 -B design/landing/automobile/scripts/studies/rear_arch.py render set-01 --quality calibration --kinds mesh frozen
    python3 -B design/landing/automobile/scripts/studies/rear_arch.py render set-01 --quality review

Mismo procedimiento que fender.py (E.2.1-C.2), del que reutiliza las trayectorias auxiliares.
v024 siempre es el maestro oficial. Los recorridos rodean la rueda trasera. Láminas:
rear_arch_report.py. Con --reference se enlazan las imágenes de otra toma completa para las versiones
ya calculadas, si la luz congelada es la misma byte a byte:

    python3 -B design/landing/automobile/scripts/studies/rear_arch.py render set-10 --quality review --subjects v024 r2 r2c --reference take-08
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import importlib.util
import json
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
import bumper
import flank
import hood
import lighting
import refinement

# hood.launch abre Blender con el archivo del estudio que lo llama.
hood.__file__ = __file__
# rear_end.py (E.2.1-C.4) cambia estos valores y reutiliza el resto.
PHASE = '0.5.6-E.2.1-C.3'
CONFIG = HERE/'rear_arch/common.json'
RIGS = flank.RIGS
DESIGNS = ['v024', 'r1', 'r2', 'r3']
BASE = 'v024'
# Carpeta del estudio, variable que elige el diseño, estudio anterior del que se hereda B3 y archivos propios.
FAMILY, SWITCH, PREVIOUS = 'rear-fender-refinement', 'REPU_REAR_FENDER_DESIGN', 'fender-refinement'
OWN = ('rear_arch',)
KINDS = ['mesh', 'anchor', 'frozen', 'recalculated', 'secondary', 'regions', 'diagnostics', 'sweeps', 'travel']
WORKERS = 3


# ---------------------------------------------------------------- Blender

def run_lock(folder, key, spec, backend, quality):
    """Resuelve la luz sobre el maestro anterior. B3 debe coincidir con la que trazó sobre él la subfase previa."""
    import bpy
    scene = bpy.context.scene
    _, original, _, lights, found = flank.stage(scene, spec, backend, quality, key)
    history = None
    if key == 'b3':
        past = json.loads((folder/'config/baseline-b3.json').read_text())
        require(json.loads(json.dumps(lights)) == past['lights'], 'B3 no coincide con la registrada en la subfase anterior')
        history = dict(job=spec['baseline'], lightsEqual=True)
    state = flank.snapshot(scene, original)
    write(folder/f'frozen-{key}.json', dict(source=BASE, strikes=found, snapshot=state, sha256=hood.seal(state), lights=lights, historical=history))
    print('REPU_LOCK', key, len(lights), flush=True)


# ---------------------------------------------------------------- Controlador

def sources():
    # El informe anota su propia huella en lo que produce.
    files = [HERE/f'{k}.py' for k in (*OWN, 'fender', 'bumper', 'flank', 'hood', 'lighting', 'refinement')]
    files += [CONFIG, lighting.CONFIG/'common.json', *(refinement.CONFIG/k for k in RIGS.values()), *sorted(HERE.parent.glob('*.py'))]
    return {str(p.relative_to(ASSET)): digest(p) for p in files}


def masters(designs):
    """Construye y valida con worker.py en una raíz propia. No reserva ninguna versión."""
    root, _ = allocate(BASE, read_only=True)
    folder = hood.fresh(root/'validation'/FAMILY/'masters', 'set')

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
                                      env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', **{SWITCH: design})).returncode
            require(code == 0, f'{design} {action}: {log.read_text(errors="replace")[-900:]}')
        return design, dict(file=str(path.relative_to(folder)), sha256=digest(path), bytes=path.stat().st_size, seconds=round(time.monotonic()-start, 2))
    with ThreadPoolExecutor(WORKERS) as pool:
        made = dict(pool.map(one, designs))
    write(folder/'set.json', dict(schemaVersion=1, phase=PHASE, wheelbase=hood.WHEELBASE, created=datetime.now(timezone.utc).isoformat(),
                                  commit=git('rev-parse', 'HEAD'), masters=made, scripts=sources()))
    print(folder, json.dumps(made, indent=1), flush=True)


def adopt(past, folder, subjects):
    """Enlaza en folder los archivos de una toma anterior para esas versiones. No los copia ni los cambia."""
    for path in sorted(past.iterdir()):
        if path.is_file() and any(re.search(rf'(^|-){s}[-.]', path.name) for s in subjects):
            os.link(path, folder/path.name)


def render(name, quality, subjects, kinds, shots, note, reference=None):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    spec, root = json.loads(CONFIG.read_text()), allocate(BASE, read_only=True)[0]
    base = root/'validation'/FAMILY
    group = json.loads((base/'masters'/name/'set.json').read_text())
    paths = {s: base/'masters'/name/group['masters'][s]['file'] for s in subjects if s != BASE}
    paths[BASE] = root/f'blender/{BASE}/automobile-b-clay-{BASE}.blend'
    expected = {s: spec['baseline']['sha256'] if s == BASE else group['masters'][s]['sha256'] for s in paths}
    done, previous = [], base/'takes'/reference if reference else None
    if reference:
        old = json.loads((previous/'take.json').read_text())
        require(old['status'] == 'complete' and quality == 'review' and set(kinds) == set(KINDS) and not shots, 'Solo se reutiliza una toma completa en otra completa')
        done = [s for s in subjects if s in old['subjects']]
        for s in done:
            expected[s] = old['masters'][s]
            if s != BASE:
                paths[s] = base/'masters'/old['set']/'blender'/s/f'automobile-b-clay-{s}.blend'
    check = lambda: {s: digest(p) for s, p in paths.items()}
    require(check() == expected, 'Huella de maestro distinta de la registrada')
    folder = hood.fresh(base/'takes', 'take')
    (folder/'config').mkdir()
    shutil.copy2(CONFIG, folder/'config/common.json')
    for rig in RIGS.values():
        shutil.copy2(refinement.CONFIG/rig, folder/'config')
    past = root/'validation'/PREVIOUS/'takes'/spec['baseline']['historicalTake']/spec['baseline']['historicalJob']
    shutil.copy2(past, folder/'config/baseline-b3.json')
    take = dict(schemaVersion=1, phase=PHASE, take=folder.name, set=name, status='running', quality=quality, subjects=subjects, kinds=kinds, note=note,
                started=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'), masters=expected, baselineJobSha256=digest(past), scripts=sources(), jobs=[])
    write(folder/'take.json', take)
    # Los trabajos largos primero, para que el último proceso no se quede solo.
    order = ['travel', 'frozen', 'diagnostics', 'secondary', 'sweeps', 'recalculated', 'regions', 'mesh', 'anchor']
    jobs = [f'{kind}-{s}' for kind in order if kind in kinds for s in subjects if s not in done and not (kind == 'recalculated' and s == BASE)]
    stop, samples = threading.Event(), []
    probe = threading.Thread(target=lighting.memory_probe, args=(stop, samples))
    probe.start()
    start = time.monotonic()
    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            take['jobs'] += list(pool.map(lambda key: hood.launch(folder, paths[BASE], f'lock-{key}', quality, []), RIGS))
            if reference:
                locks = {k: digest(folder/f'frozen-{k}.json') for k in RIGS}
                require(locks == {k: digest(previous/f'frozen-{k}.json') for k in RIGS}, 'La luz congelada no es la de la toma de referencia')
                adopt(previous, folder, done)
                take['reference'] = dict(take=reference, subjects=done, locks=locks, takeSha256=digest(previous/'take.json'))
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


def measure(folder, subject):
    bumper.run_mesh(folder, subject)


def main(text=__doc__):
    if '--' in sys.argv:
        folder, job, backend, quality, wanted = sys.argv[sys.argv.index('--')+1:]
        folder, wanted = Path(folder), [x for x in wanted.split(',') if x]
        spec = json.loads((folder/'config/common.json').read_text())
        kind, _, subject = job.partition('-')
        if kind == 'lock':
            run_lock(folder, subject, spec, backend, quality)
        elif kind == 'mesh':
            measure(folder, subject)
        elif kind == 'anchor':
            # El estudio de la aleta comparte nombre con su generador: se carga por su ruta.
            place = importlib.util.spec_from_file_location('fender_study', HERE/'fender.py')
            study = importlib.util.module_from_spec(place)
            place.loader.exec_module(study)
            study.run_anchor(folder, subject, spec)
        elif kind == 'regions':
            # flank.cameras llama a hood.cameras: restaurarla antes de usarla.
            hood.cameras, keep = (lambda s: (setattr(hood, 'cameras', keep), flank.cameras(s))), hood.cameras
            hood.run_regions(folder, subject, spec, backend, quality, wanted)
        elif kind in ('diagnostics', 'sweeps', 'travel'):
            {'diagnostics': flank.run_diagnostics, 'sweeps': bumper.run_sweeps, 'travel': bumper.run_travel}[kind](folder, subject, spec, backend, quality)
        else:
            flank.run_beauty(folder, kind, subject, spec, backend, quality, wanted)
    else:
        cli = argparse.ArgumentParser(description=text, formatter_class=argparse.RawDescriptionHelpFormatter)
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
        two.add_argument('--reference')
        args = cli.parse_args()
        if args.action == 'masters':
            masters(args.designs)
        else:
            require(BASE in args.subjects, f'{BASE} es el control y no se omite')
            render(args.set, args.quality, args.subjects, args.kinds, args.shots, args.note, args.reference)


if __name__ == '__main__':
    main()
