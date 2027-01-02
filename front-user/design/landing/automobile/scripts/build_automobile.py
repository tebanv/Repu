"""Control de versiones externas, procesos aislados y verificación de Cycles."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ASSET = HERE.parent
BLENDER = Path.home()/'Applications/blender-5.3.0-linux-x64/blender'
VIEWS = {'left': 'study_left', 'front': 'study_front', 'rear': 'study_rear', 'top': 'study_top',
         '01-desktop': 'cam_01_desktop', '01-mobile': 'cam_01_mobile',
         '07-mobile': 'cam_07_mobile', 'rear-quarter': 'study_rear_quarter'}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ASSET, text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write(path, data):
    temp = path.with_suffix('.tmp')
    with temp.open('x') as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write('\n')
    temp.replace(path)


def allocate(version, read_only=False):
    repo = Path(git('rev-parse', '--show-toplevel')).resolve()
    raw = os.environ.get('REPU_ASSETS_ROOT')
    require(raw and Path(raw).expanduser().is_absolute(), 'Configura REPU_ASSETS_ROOT absoluta')
    base = Path(raw).expanduser().resolve()
    require(not base.is_relative_to(repo) and not repo.is_relative_to(base), 'Raíz insegura')
    root = base/'landing/automobile'
    parents = [root/k for k in ('blender', 'renders', 'validation')]
    for folder in parents:
        require(folder.resolve() == folder, f'Enlace indirecto en {folder}')
    if not version:
        numbers = [int(p.name[1:]) for folder in parents for p in folder.glob('v[0-9]*')
                   if p.name[1:].isdigit()]
        version = f'v{max(numbers, default=0)+1:03d}'
        for folder in parents:
            (folder/version).mkdir(parents=True)
    require(re.fullmatch(r'v\d{3,}', version), 'Versión no válida')
    for folder in parents:
        target = folder/version
        require(target.is_dir() and (read_only or os.access(target, os.W_OK)) and target.resolve() == target
                and not any(p.is_symlink() for p in target.rglob('*')), f'Destino inseguro {target}')
    return root, version


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=['build', 'validate', 'render', 'previews', 'all'])
    cli.add_argument('--version')
    cli.add_argument('--variant', choices=['standardWheelbase', 'extendedWheelbase'])
    cli.add_argument('--views', nargs='+', choices=VIEWS)
    cli.add_argument('--inspect-only', action='store_true',
                     help='En all calcula los hashes WebP y conserva la galería de Git hasta la revisión')
    args = cli.parse_args()
    require(not args.inspect_only or args.action == 'all', '--inspect-only requiere all')
    building = args.action in ('build', 'all')
    for name in ('REPU_HOOD_DESIGN', 'REPU_FLANK_DESIGN', 'REPU_FRONT_DESIGN', 'REPU_FENDER_DESIGN', 'REPU_REAR_FENDER_DESIGN',
                 'REPU_REAR_BUMPER_DESIGN'):
        require(name not in os.environ, f'{name} es solo para estudios. Un maestro numerado usa el diseño aprobado')
    require(building == (args.version is None), 'Indica --version solo para entregas existentes')
    require(building or not args.variant, 'La variante pertenece al maestro')
    require(not args.views or args.action == 'render', '--views solo para render')
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    root, version = allocate(args.version, args.action == 'previews')
    print(version, flush=True)
    reports, renders = root/'validation'/version, root/'renders'/version
    master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
    manifest = reports/'production.json'
    inputs = {str(p.relative_to(ASSET)): digest(p) for k, mask in
              [('scripts', '*.py'), ('validation', '*.py'), ('blueprints', '*.json')]
              for p in sorted((ASSET/k).glob(mask))}
    generator = sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    if building:
        info = dict(schemaVersion=1, asset='automobile-B', phase='0.5.6-E.2.1-C.3', sourceVersion=version,
                    generationDate=datetime.now(timezone.utc).isoformat(), sourceCommit=git('rev-parse', 'HEAD'),
                    generatorHash=generator, sources=inputs, wheelbaseVariant=args.variant or 'extendedWheelbase',
                    renderEngine='CYCLES', images={})
    else:
        info = json.loads(manifest.read_text())
        require(info['generatorHash'] == generator, 'Cambió el generador o la geometría. Crea otra versión')
        require(digest(master) == info['master']['sha256'], 'Maestro modificado')

    def record(path):
        return dict(file=str(path.relative_to(root.parents[1])), bytes=path.stat().st_size, sha256=digest(path))

    def run(action, label, *extra):
        require(BLENDER.is_file(), 'Falta Blender oficial')
        log = reports/(label+'.log')
        number = 1
        while log.exists():
            number += 1
            log = reports/f'{label}-{number}.log'
        cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles']
        if action != 'build':
            cmd.append(master)
        cmd += ['--python-exit-code', '1', '--python', HERE/'worker.py', '--', action, version,
                root, info['wheelbaseVariant'], *extra]
        start = time.monotonic()
        with log.open('x') as stream:
            result = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                    env=dict(os.environ, TMPDIR=str(reports), XDG_CACHE_HOME=str(reports/"cache"),
                                             PYTHONDONTWRITEBYTECODE='1'))
        text = log.read_text(errors='replace')
        seconds = round(time.monotonic()-start, 3)
        print(log.name, seconds, flush=True)
        require(result.returncode == 0, text[-1300:])
        return text, record(log), seconds

    if building:
        _, log, seconds = run('build', 'build')
        info.update(master=record(master), buildLog=log, buildSeconds=seconds,
                    blenderVersion=json.loads((reports/'build.json').read_text())['blenderVersion'])
        write(manifest, info)
    if args.action in ('all', 'validate'):
        path = reports/'geometry.json'
        attempt = 1
        while path.exists():
            attempt += 1
            path = reports/f'geometry-{attempt}.json'
        _, log, seconds = run('validate', 'validate', path.name)
        info.update(validation=record(path), validationLog=log, validationSeconds=seconds)
        write(manifest, info)
    if args.action in ('render', 'all', 'previews'):
        validation = info.get('validation')
        require(validation, 'Ejecuta validate antes de renderizar')
        report = root.parents[1]/validation['file']
        require(report.parent == reports and report.resolve() == report, 'Ruta de informe no válida')
        require(digest(report) == validation['sha256'], 'Validación alterada')
        measured = json.loads(report.read_text())[info['wheelbaseVariant']]
    if args.action in ('render', 'all'):
        from previews import verify
        for name in args.views or VIEWS:
            path = renders/f'automobile-b-clay-{name}-{version}.png'
            require(not path.exists() and name not in info['images'], f'Ya existe {name}')
            for backend in ('OPTIX', 'CUDA'):
                target = reports/f'{name}-{backend}.png'
                require(not target.exists(), f'Intento previo en {target}')
                try:
                    text, log, seconds = run('render', name+'-'+backend, backend, name, VIEWS[name], target)
                    traces = [line for line in text.splitlines() if 'Path tracing on:' in line]
                    meta = json.loads(re.search(r'^REPU_META (.+)$', text, re.M)[1])
                    require(traces and all(meta['device'] in s and '('+backend+')' in s.upper() and 'CPU' not in s for s in traces),
                            f'Dispositivo sin verificar: {traces}')
                    verify(target, meta['pixels'])
                except ValueError as error:
                    if backend == 'CUDA':
                        raise
                    print(error, flush=True)
                    continue
                target.rename(path)
                meta.update(record(path), seconds=seconds, log=log, traces=traces,
                            renderSeconds=float(re.search(r'Total render time: ([0-9.]+)', text)[1]),
                            opticalAnchorUV=measured['cameras'][VIEWS[name]]['anchorUV'] if meta['scene'] else None)
                info['images'][name] = meta
                write(manifest, info)
                break
    if args.action in ('previews', 'all'):
        import previews
        require(set(info['images']) == set(VIEWS), 'Faltan PNG')
        if info['wheelbaseVariant'] == 'extendedWheelbase':
            archive = root/'validation/wheel-arches'
            current = archive/version/'study.json'
            if not current.exists() and args.action == 'all':
                subprocess.run([sys.executable, '-B', HERE/'arch_study.py', version], check=True)
            require(current.is_file(), 'Ejecuta arch_study.py para la versión de entrega')
            studies = [record(archive/k/'study.json') for k in ('v010', version)]
            require(info.get('studies', studies) == studies, 'Se modificaron los diagnósticos')
            info['studies'] = studies
        if 'derivatives' not in info:
            require(os.access(reports, os.W_OK), 'El primer registro de derivados requiere escritura externa')
        info['derivatives'] = previews.publish(ASSET, root.parents[1], info, git, inspect_only=args.inspect_only)
        if json.loads(manifest.read_text()) != info:
            write(manifest, info)


if __name__ == '__main__':
    main()
