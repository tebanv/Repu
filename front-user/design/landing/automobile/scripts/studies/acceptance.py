"""Validación D.4 sobre píxeles. Contrasta el maestro con las referencias y los encuadres.

Uso: python3 -B scripts/studies/acceptance.py v020. Vive en una subcarpeta para no
alterar la huella del generador. Abre el maestro sin guardarlo.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation')]
from build_automobile import BLENDER, allocate, digest, git, require, write

SCENES = {'desktop': ['cam_01_desktop', 'cam_02_start', 'cam_07_desktop'],
          'mobile': ['cam_01_mobile', 'cam_02_start_mobile_variant', 'cam_07_mobile']}
SHOTS = {f'{cam}{suffix}' for pose, suffixes in [('desktop', ('', '_compact')), ('mobile', ('', '_tablet'))]
         for cam in SCENES[pose] for suffix in suffixes}
FLAT = {'profile': 'study_left', 'front': 'study_front', 'rear': 'study_rear', 'top': 'study_top'}
# Recorte de cada vista en la lámina, en píxeles, y si su frente mira a la izquierda.
SHEET = {'profile': (40, 25, 1090, 440), 'top': (40, 460, 1080, 965),
         'front': (40, 985, 545, 1375), 'rear': (580, 985, 1080, 1375)}


def render(folder, kind, backend):
    """clay: arcilla del estudio en las doce cámaras. mask: solo la silueta, con alfa."""
    import bpy
    import studio

    scene = bpy.context.scene
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    require(sum(dev.use for dev in pref.devices) == 1, f'GPU no disponible en {backend}')
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    names = sorted(SHOTS)
    if kind == 'mask':
        names += FLAT.values()
        scene.cycles.samples, scene.cycles.use_denoising = 16, False
        scene.render.film_transparent = True
        scene.render.image_settings.color_mode = 'RGBA'
    for name in names:
        studio.activate(scene, scene.objects[name])
        if kind == 'mask':
            for ob in ('floor', 'curb_provisional'):
                scene.objects[ob].hide_render = True
        scene.render.filepath = str(folder/f'{kind}-{name}.png')
        bpy.ops.render.render(write_still=True)


def solid(image):
    """Caja y contorno superior de una máscara: primera fila ocupada por columna."""
    box = image.getbbox()
    crop = image.crop(box)
    data, (w, h) = crop.tobytes(), crop.size
    rows = [[data[y*w+x] > 127 for x in range(w)] for y in range(h)]
    top = [next((y for y in range(h) if rows[y][x]), h)/h for x in range(w)]
    return box, crop, top


def reference(sheet, box):
    """Silueta de la lámina: todo lo que se aparta del fondo claro."""
    from PIL import Image, ImageChops, ImageFilter
    crop = sheet.crop(box).convert('RGB')
    back = Image.new('RGB', crop.size, crop.getpixel((2, 2)))
    gray = ImageChops.difference(crop, back).convert('L')
    return gray.point(lambda v: 255 if v > 38 else 0).filter(ImageFilter.MedianFilter(5))


def silhouettes(folder):
    """Contorno propio sobre la referencia, cada uno normalizado a su caja."""
    from PIL import Image, ImageChops
    sheet = Image.open(ASSET/'references/automobile-B-views.png')
    report, tiles = {}, []
    for view, camera in FLAT.items():
        own = Image.open(folder/f'mask-{camera}.png').getchannel('A').point(lambda v: 255 if v > 127 else 0)
        (ob, a, ta), (rb, b, tb) = solid(own), solid(reference(sheet, SHEET[view]))
        size = (900, round(900*b.height/b.width))
        one, two = a.resize(size), b.resize(size)
        both = ImageChops.multiply(one, two).histogram()[255]
        either = ImageChops.lighter(one, two).histogram()[255]
        gaps = [100*(ta[int(i*len(ta)/400)]-tb[int(i*len(tb)/400)]) for i in range(8, 392)]
        report[view] = dict(aspect=round(a.width/a.height, 3), referenceAspect=round(b.width/b.height, 3),
                            overlap=round(both/either, 4), topGapMeanPct=round(sum(map(abs, gaps))/len(gaps), 2),
                            topGapMaxPct=round(max(map(abs, gaps)), 2))
        tiles.append(Image.merge('RGB', (two, ImageChops.multiply(one, two), one)))
    page = Image.new('RGB', (1808, max(tiles[0].height, tiles[3].height)+tiles[1].height+8), 'black')
    page.paste(tiles[0], (0, 0))
    page.paste(tiles[3], (908, 0))
    y = max(tiles[0].height, tiles[3].height)+8
    page.paste(tiles[1], (0, y))
    page.paste(tiles[2], (908, y))
    page.save(folder/'sheet-silhouettes.png')
    return report


def frames(folder, geometry):
    """Silueta de cada máscara dentro de las ventanas reales, con object-fit: cover."""
    import validate_cameras as vc
    from PIL import Image
    d, h, data = (vc.geo.read(k) for k in ('dimensions', 'hardpoints', 'cameras'))
    rows = vc.run(data, vc.geo.geometry(d, h), h['coordinateSystem']['gltfExport']['matrixRows'], d['variants'])
    result = {}
    for name in sorted(SHOTS):
        mask = Image.open(folder/f'mask-{name}.png').getchannel('A')
        x, y = mask.size
        box = mask.point(lambda v: 255 if v > 8 else 0).getbbox()
        camera = geometry['cameras'][name]
        for crop in camera['crops']:
            row = next(r for r in rows if r['variant'] == 'extendedWheelbase' and r['viewport'] == crop['viewport']
                       and r['objectPosition'] == crop['objectPosition'] and name.startswith(r['cameraId'])
                       and r['family'] == {'_tablet': 'tabletPortrait', '_compact': 'compactLandscape'}.get(
                           name[-7:] if name.endswith('_tablet') else name[-8:],
                           'mobilePortrait' if 'mobile' in name else 'desktop'))
            w, tall = crop['viewport']
            scale = max(w/x, tall/y)
            off = [(w-x*scale)*crop['objectPosition'][0], (tall-y*scale)*crop['objectPosition'][1]]
            seen = [box[i]*scale+off[i % 2] for i in range(4)]
            require(vc.contains(row['safePx'], seen), f'Silueta fuera de reserva {name} {crop["viewport"]}')
            require(not vc.overlaps(seen, row['correctedPx']), f'Titular sobre el carro {name} {crop["viewport"]}')
            error = max(abs(a-b) for a, b in zip(seen, crop['silhouettePx']))
            require(error < 2*scale+.5, f'Medición y píxeles no coinciden {name}: {error:.2f}')
            safe, text = row['safePx'], row['correctedPx']
            result[f'{name} {w}x{tall}'] = dict(
                edgePx=round(min(seen[0]-safe[0], seen[1]-safe[1], safe[2]-seen[2], safe[3]-seen[3]), 1),
                headlineGapPx=round(max(seen[0]-text[2], seen[1]-text[3]), 1), errorPx=round(error, 2))
    require(len(result) == 54, 'Faltan encuadres')
    return result


def anchor(root, version, geometry):
    """La punta del faro se lee como luz en las tomas nocturnas."""
    from PIL import Image
    take = sorted((root/'validation/cinematic'/version).glob('take-*'))[-1]
    names = {'01-desktop': 'cam_01_desktop', '02-desktop': 'cam_02_start', '07-desktop': 'cam_07_desktop',
             '01-mobile': 'cam_01_mobile', '02-mobile': 'cam_02_start_mobile_variant', '07-mobile': 'cam_07_mobile',
             '01-tablet': 'cam_01_mobile_tablet', '01-compact': 'cam_01_desktop_compact'}
    result = {}
    for view, camera in names.items():
        image = Image.open(take/f'extendedWheelbase-{view}.png').convert('L')
        u, v = geometry['cameras'][camera]['anchorUV']
        x, y = round(u*image.width), round(v*image.height)
        result[view] = image.crop((x-3, y-3, x+4, y+4)).getextrema()[1]
        require(result[view] > 200, 'Punta del faro apagada o tapada en '+view)
    return dict(take=take.name, peak=result)


def study(version):
    from PIL import Image
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    master = root.parents[1]/info['master']['file']
    chain = [info[k] for k in ('master', 'buildLog', 'validation', 'validationLog')]
    for item in chain:
        require(digest(root.parents[1]/item['file']) == item['sha256'], 'Huella distinta en '+item['file'])
    base = root/'validation/acceptance'/version
    folder = base/f'take-{len(list(base.glob("take-*")))+1:02d}'
    folder.mkdir(parents=True)
    for backend in ('OPTIX', 'CUDA'):
        jobs = []
        for kind in ('clay', 'mask'):
            log = folder/f'{kind}-{backend.lower()}.log'
            stream = log.open('x')
            cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', master, '--python-exit-code', '1',
                   '--python', Path(__file__).resolve(), '--', folder, kind, backend]
            jobs.append((log, stream, subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))))
        codes = [process.wait() for _, _, process in jobs]
        for _, stream, _ in jobs:
            stream.close()
        if not any(codes):
            break
        print('\n'.join(log.read_text(errors='replace')[-900:] for log, _, _ in jobs))
    else:
        raise RuntimeError('Fallaron OptiX y CUDA')
    for (log, _, _), count in zip(jobs, (12, 16)):
        traces = [x for x in log.read_text(errors='replace').splitlines() if 'Path tracing on:' in x]
        require(len(traces) == count and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                             and 'CPU' not in x for x in traces), 'GPU sin verificar')
    geometry = json.loads((root.parents[1]/info['validation']['file']).read_text())['extendedWheelbase']
    contact = {k: round(1000*v['error'], 4) for k, v in geometry['measurements'].items() if k.endswith('Contact')}
    require(len(contact) == 4 and max(map(abs, contact.values())) < .1, 'Ruedas sin apoyo')
    result = dict(version=version, backend=backend, commit=git('rev-parse', 'HEAD'), script=digest(Path(__file__)),
                  master=info['master'], wheelContactErrorMm=contact, silhouettes=silhouettes(folder),
                  frames=frames(folder, geometry), anchorLight=anchor(root, version, geometry),
                  images={p.name: digest(p) for p in sorted(folder.glob('*.png'))})
    require(digest(master) == info['master']['sha256'], 'El estudio alteró el maestro')
    wide, tall = [sorted(n for n in SHOTS if ('mobile' in n) == flag) for flag in (False, True)]
    page = Image.new('RGB', (2600, 1450), 'black')
    for i, name in enumerate(wide):
        tile = Image.open(folder/f'clay-{name}.png').convert('RGB')
        page.paste(tile.resize((800, round(800*tile.height/tile.width))), (i % 3*808, i//3*368))
    x = 0
    for name in tall:
        tile = Image.open(folder/f'clay-{name}.png').convert('RGB')
        tile = tile.resize((round(700*tile.width/tile.height), 700))
        page.paste(tile, (x, 750))
        x += tile.width+8
    page.crop(page.getbbox()).save(folder/'sheet-clay.png')
    write(folder/'study.json', result)
    print(version, backend, folder)
    print(json.dumps({k: result[k] for k in ('wheelContactErrorMm', 'silhouettes', 'anchorLight')}, indent=1))
    for key in ('edgePx', 'headlineGapPx', 'errorPx'):
        pick = (max if key == 'errorPx' else min)(result['frames'].items(), key=lambda kv: kv[1][key])
        print(key, pick)


if __name__ == '__main__':
    if '--' in sys.argv:
        render(Path(sys.argv[-3]), sys.argv[-2], sys.argv[-1])
    else:
        require(len(sys.argv) == 2, 'Indicar versión')
        study(sys.argv[1])
