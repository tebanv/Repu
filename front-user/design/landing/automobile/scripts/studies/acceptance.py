"""Validación D.4 sobre píxeles. Contrasta el maestro con las referencias y los encuadres.

Uso: python3 -B scripts/studies/acceptance.py v020 [--cinematic-take take-NN].
Pruebas negativas sin Blender: acceptance.py v020 --self-test [--take take-NN].
Vive en una subcarpeta para no alterar la huella del generador. Abre el maestro
sin guardarlo.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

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
# Tomas nocturnas de D.3 que deben mostrar el anclaje, con la cámara de cada una.
CINEMATIC = {'01-desktop': 'cam_01_desktop', '02-desktop': 'cam_02_start', '07-desktop': 'cam_07_desktop',
             '01-mobile': 'cam_01_mobile', '02-mobile': 'cam_02_start_mobile_variant', '07-mobile': 'cam_07_mobile',
             '01-tablet': 'cam_01_mobile_tablet', '01-compact': 'cam_01_desktop_compact'}
# Pieza emisiva que contiene el anclaje. La máscara se renderiza con oclusión real.
PIECE = 'light_running_left'
# Contrato del anclaje por estado narrativo. E.4 implementará los estados; aquí solo se
# evalúa ON (tomas de D.3) y la parte geométrica común. Umbrales en luminancia 8 bits.
ANCHOR_STATES = {
    'OFF': dict(status='contractOnly', checks=['rayClear', 'pieceVisible', 'anchorOnPiece'],
                note='Sin requisito de luminancia. E.1 lo usa con las ópticas apagadas.'),
    'FAILED_START': dict(status='pendingE4', checks=['rayClear', 'pieceVisible', 'anchorOnPiece'],
                         note='Intento débil y breve. Umbrales temporales y de luminancia por definir en E.4.'),
    'ON': dict(status='evaluated', checks=['rayClear', 'pieceVisible', 'anchorOnPiece', 'peakOnPiece',
                                           'pieceLit', 'brightPixelsOnPiece'],
               peakMin=200, pieceMeanMin=180, brightOnPieceMin=.5, window=7, context=15,
               anchorToPieceMaxPx=2.5, piecePixelsMin=4),
}
# Recorte de cada vista en la lámina, en píxeles, y si su frente mira a la izquierda.
SHEET = {'profile': (40, 25, 1090, 440), 'top': (40, 460, 1080, 965),
         'front': (40, 985, 545, 1375), 'rear': (580, 985, 1080, 1375)}


def cameras_fingerprint(scene, names):
    """Mismo formato que cinematic.fingerprint para comparar con la toma de D.3."""
    def digits(values):
        return [round(float(x), 5) for x in values]

    result = {}
    for name in names:
        ob = scene.objects[name]
        place = [x for row in ob.matrix_world for x in row]
        result[name] = digits(place+[ob.data.lens, ob.data.shift_x, ob.data.shift_y])
    return result


def render(folder, kind, backend):
    """clay: arcilla del estudio en las doce cámaras. mask: solo la silueta, con alfa.
    piece: solo la tira del anclaje, con el resto como holdout, en las cámaras de D.3."""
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
    if kind == 'piece':
        names = sorted(set(CINEMATIC.values()))
        scene.cycles.samples, scene.cycles.use_denoising = 16, False
        scene.render.film_transparent = True
        scene.render.image_settings.color_mode = 'RGBA'
        for ob in scene.objects:
            if ob.type == 'MESH':
                ob.is_holdout = ob.name != PIECE
        write(folder/'piece-cameras.json', cameras_fingerprint(scene, names))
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
            gap = headline_clearance(seen, row['correctedPx'], row['gapPx'], f'{name} {crop["viewport"]}')
            error = max(abs(a-b) for a, b in zip(seen, crop['silhouettePx']))
            require(error < 2*scale+.5, f'Medición y píxeles no coinciden {name}: {error:.2f}')
            safe, text = row['safePx'], row['correctedPx']
            result[f'{name} {w}x{tall}'] = dict(
                edgePx=round(min(seen[0]-safe[0], seen[1]-safe[1], safe[2]-seen[2], safe[3]-seen[3]), 1),
                headlineGapPx=round(gap, 1), requiredGapPx=round(row['gapPx'], 2),
                gapSlackPx=round(gap-row['gapPx'], 2), errorPx=round(error, 2))
    require(len(result) == 54, 'Faltan encuadres')
    return result


def headline_clearance(car, text, gap, label=''):
    """Separación efectiva entre la silueta medida y la caja corregida del titular.

    Igual que el contrato (validate_cameras.validate_row): la mayor de las distancias
    horizontal y vertical entre cajas, que es positiva cuando las separa un eje. Se
    compara sin redondear y sin tolerancia: la caja de píxeles usa alfa > 8, así que
    incluye el borde suavizado y ya es conservadora frente a la rasterización.
    """
    distance = max(car[0]-text[2], car[1]-text[3])
    require(not vc_overlaps(car, text), 'Titular sobre el carro '+label)
    require(distance >= gap, f'Separación insuficiente {label}: {distance:.3f} < {gap:.3f} px')
    return distance


def vc_overlaps(a, b):
    return all(a[i] < b[i+2] and a[i+2] > b[i] for i in (0, 1))


def verify_take(folder, version, master, cameras=None):
    """Identidad e integridad de una toma de D.3 antes de usar sus imágenes."""
    folder = Path(folder)
    require(re.fullmatch(r'take-\d{2,}', folder.name) and folder.parent.name == version
            and folder.parent.parent.name == 'cinematic', f'Ruta de toma no válida {folder}')
    path = folder/'study.json'
    require(path.is_file(), f'Toma sin manifiesto {folder.name}')
    data = json.loads(path.read_text())
    require(data.get('version') == version, f'Toma de otra versión: {data.get("version")}')
    require(data.get('master') == master, f'Toma de otro maestro: {data.get("master", {}).get("sha256")}')
    for view in CINEMATIC:
        name = f'extendedWheelbase-{view}.png'
        row = data.get('images', {}).get(name)
        require(row and (folder/name).is_file(), f'Falta {name} en {folder.name}')
        require(digest(folder/name) == row['sha256'], f'Imagen alterada {name}')
        require(data.get('anchorVisible', {}).get('extendedWheelbase', {}).get(view), f'Anclaje no visible en {view}')
    state = json.loads((folder/'extendedWheelbase.json').read_text())
    if cameras is not None:
        for camera, values in cameras.items():
            require(state['fingerprint']['cameras'].get(camera) == values, f'Cámara incompatible {camera}')
    return data


def select_take(root, version, master, cameras, explicit=None):
    """Toma explícita o la más reciente que supera la verificación. Registra las descartadas."""
    base = root/'validation/cinematic'/version
    if explicit:
        folder = base/explicit
        verify_take(folder, version, master, cameras)
        return folder, {}
    rejected = {}
    for folder in sorted(base.glob('take-*'), reverse=True):
        try:
            verify_take(folder, version, master, cameras)
            return folder, rejected
        except (ValueError, KeyError, OSError) as error:
            rejected[folder.name] = str(error)
    raise ValueError(f'Ninguna toma válida de {version}: {rejected}')


def dilate(mask, steps=1):
    import numpy as np
    out = mask.copy()
    for _ in range(steps):
        grown = out.copy()
        grown[1:] |= out[:-1]
        grown[:-1] |= out[1:]
        grown[:, 1:] |= out[:, :-1]
        grown[:, :-1] |= out[:, 1:]
        out = grown
    return out


def anchor_metrics(lum, piece, uv, state='ON'):
    """Lectura espacial del anclaje. lum: luminancia 8 bits; piece: máscara de la tira.

    El máximo de 7 × 7 de D.4 se conserva, pero ahora debe caer sobre la pieza emisiva
    (dilatada 1 px por el filtrado), la tira debe estar encendida en su conjunto y la
    mayoría de los píxeles brillantes del entorno deben pertenecer a ella. Un brillo
    especular aislado en la pintura o en la lente no cumple esas tres condiciones.
    """
    import numpy as np
    rule = ANCHOR_STATES[state]
    h, w = lum.shape
    x, y = round(uv[0]*w), round(uv[1]*h)
    near = dilate(piece, 1)
    r = ANCHOR_STATES['ON']['window']//2
    c = ANCHOR_STATES['ON']['context']//2
    win = (slice(max(0, y-r), y+r+1), slice(max(0, x-r), x+r+1))
    ctx = (slice(max(0, y-c), y+c+1), slice(max(0, x-c), x+c+1))
    ys, xs = np.nonzero(piece)
    distance = float(np.min(np.hypot(xs-x, ys-y))) if len(xs) else float('inf')
    result = dict(x=x, y=y, piecePixels=int(piece[ctx].sum()), anchorToPiecePx=round(distance, 2))
    require(result['piecePixels'] >= ANCHOR_STATES['ON']['piecePixelsMin'], 'Pieza del anclaje no visible')
    require(distance <= ANCHOR_STATES['ON']['anchorToPieceMaxPx'], f'Anclaje fuera de la pieza: {distance:.2f} px')
    if state != 'ON':
        return result
    sub = lum[win]
    py, px = np.unravel_index(np.argmax(sub), sub.shape)
    bright = lum[ctx] > rule['peakMin']
    result.update(peak=int(sub.max()), peakOnPiece=bool(near[win][py, px]),
                  pieceMean=round(float(lum[ctx][piece[ctx]].mean()), 1),
                  brightOnPiece=round(float((bright & near[ctx]).sum()/max(1, bright.sum())), 3))
    require(result['peak'] > rule['peakMin'], 'Punta del faro apagada o tapada')
    require(result['peakOnPiece'], 'El máximo no está sobre la pieza emisiva')
    require(result['pieceMean'] >= rule['pieceMeanMin'], 'La pieza emisiva no está encendida')
    require(result['brightOnPiece'] >= rule['brightOnPieceMin'], 'El brillo procede de otra superficie')
    return result


def anchor(folder, take):
    """La punta del faro se lee como luz en las tomas nocturnas, sobre la pieza emisiva."""
    import numpy as np
    from PIL import Image
    geometry = json.loads((folder/'geometry-cameras.json').read_text())
    result = {}
    for view, camera in CINEMATIC.items():
        lum = np.asarray(Image.open(take/f'extendedWheelbase-{view}.png').convert('L'), dtype=np.int16)
        piece = np.asarray(Image.open(folder/f'piece-{camera}.png').getchannel('A')) > 127
        require(piece.shape == lum.shape, 'Máscara y toma con distinto tamaño en '+view)
        try:
            result[view] = anchor_metrics(lum, piece, geometry[camera])
        except ValueError as error:
            raise ValueError(f'{view}: {error}') from error
    return result


def study(version, explicit=None):
    from PIL import Image
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    master = root.parents[1]/info['master']['file']
    chain = [info[k] for k in ('master', 'buildLog', 'validation', 'validationLog')]
    for item in chain:
        require(digest(root.parents[1]/item['file']) == item['sha256'], 'Huella distinta en '+item['file'])
    if explicit:
        # Antes de renderizar: identidad, maestro e integridad. Las cámaras se comparan después.
        verify_take(root/'validation/cinematic'/version/explicit, version, info['master'])
    base = root/'validation/acceptance'/version
    folder = base/f'take-{len(list(base.glob("take-*")))+1:02d}'
    folder.mkdir(parents=True)
    for backend in ('OPTIX', 'CUDA'):
        jobs = []
        for kind in ('clay', 'mask', 'piece'):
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
    for (log, _, _), count in zip(jobs, (12, 16, len(set(CINEMATIC.values())))):
        traces = [x for x in log.read_text(errors='replace').splitlines() if 'Path tracing on:' in x]
        require(len(traces) == count and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                             and 'CPU' not in x for x in traces), 'GPU sin verificar')
    geometry = json.loads((root.parents[1]/info['validation']['file']).read_text())['extendedWheelbase']
    write(folder/'geometry-cameras.json', {c: geometry['cameras'][c]['anchorUV'] for c in set(CINEMATIC.values())})
    cameras = json.loads((folder/'piece-cameras.json').read_text())
    take, rejected = select_take(root, version, info['master'], cameras, explicit)
    contact = {k: round(1000*v['error'], 4) for k, v in geometry['measurements'].items() if k.endswith('Contact')}
    require(len(contact) == 4 and max(map(abs, contact.values())) < .1, 'Ruedas sin apoyo')
    result = dict(version=version, backend=backend, commit=git('rev-parse', 'HEAD'), script=digest(Path(__file__)),
                  master=info['master'], wheelContactErrorMm=contact, silhouettes=silhouettes(folder),
                  frames=frames(folder, geometry),
                  anchorLight=dict(take=take.name, explicit=bool(explicit), rejectedTakes=rejected,
                                   takeStudySha256=digest(take/'study.json'), state='ON',
                                   views=anchor(folder, take)),
                  anchorContract=ANCHOR_STATES,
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
    for key in ('edgePx', 'headlineGapPx', 'gapSlackPx', 'errorPx'):
        pick = (max if key == 'errorPx' else min)(result['frames'].items(), key=lambda kv: kv[1][key])
        print(key, pick)


def self_test(version, take_name=None):
    """Pruebas negativas sin Blender sobre una toma de aceptación ya generada."""
    import numpy as np
    from PIL import Image
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    base = root/'validation/acceptance'/version
    folder = base/take_name if take_name else sorted(p for p in base.glob('take-*') if (p/'piece-cameras.json').is_file())[-1]
    cameras = json.loads((folder/'piece-cameras.json').read_text())
    done = []

    def reject(label, action):
        try:
            action()
        except ValueError as error:
            done.append((label, str(error)))
            return
        raise RuntimeError('No se rechazó: '+label)

    # 1. Separación: sin solapamiento pero por debajo del gapPx del contrato.
    text = (10, 100, 200, 160)
    headline_clearance((212.5, 90, 500, 300), text, 12.0, 'control')
    reject('separación insuficiente sin solapamiento', lambda: headline_clearance((211.9, 90, 500, 300), text, 12.0))
    reject('solapamiento', lambda: headline_clearance((190, 90, 500, 300), text, 12.0))
    # 2. Trazabilidad de la toma de D.3.
    take, _ = select_take(root, version, info['master'], cameras)
    other = sorted((root/'validation/cinematic').glob('v*/take-*'))
    foreign = [p for p in other if p.parent.name != version]
    require(foreign, 'Sin toma de otro maestro para la prueba')
    reject('toma de otro maestro', lambda: verify_take(foreign[-1], version, info['master'], cameras))
    reject('toma de otro maestro con la versión copiada', lambda: verify_take(
        foreign[-1], foreign[-1].parent.name, info['master'], cameras))
    with tempfile.TemporaryDirectory(prefix='repu-acceptance-') as tmp:
        copy = Path(tmp)/'cinematic'/version/take.name
        copy.mkdir(parents=True)
        for item in ['study.json', 'extendedWheelbase.json']+[f'extendedWheelbase-{v}.png' for v in CINEMATIC]:
            shutil.copy2(take/item, copy/item)
        verify_take(copy, version, info['master'], cameras)
        image = Image.open(copy/'extendedWheelbase-01-desktop.png').convert('RGB')
        image.putpixel((5, 5), (255, 0, 255))
        image.save(copy/'extendedWheelbase-01-desktop.png')
        reject('imagen alterada', lambda: verify_take(copy, version, info['master'], cameras))
        shutil.copy2(take/'extendedWheelbase-01-desktop.png', copy/'extendedWheelbase-01-desktop.png')
        moved = dict(cameras, cam_01_desktop=[v+.01 if i == 3 else v for i, v in enumerate(cameras['cam_01_desktop'])])
        reject('cámara incompatible', lambda: verify_take(copy, version, info['master'], moved))
        reject('toma explícita inexistente', lambda: select_take(root, version, info['master'], cameras, 'take-99'))
    # 3. Anclaje: un reflejo especular aislado junto a una tira apagada.
    uv = json.loads((folder/'geometry-cameras.json').read_text())
    for view, camera in CINEMATIC.items():
        lum = np.asarray(Image.open(take/f'extendedWheelbase-{view}.png').convert('L'), dtype=np.int16)
        piece = np.asarray(Image.open(folder/f'piece-{camera}.png').getchannel('A')) > 127
        anchor_metrics(lum, piece, uv[camera])
        fake, near = lum.copy(), dilate(piece, 1)
        fake[dilate(piece, 3)] = 30
        x, y = round(uv[camera][0]*lum.shape[1]), round(uv[camera][1]*lum.shape[0])
        spots = [(y+dy, x+dx) for dy in range(-3, 4) for dx in range(-3, 4) if not near[y+dy, x+dx]]
        require(spots, 'Sin píxel libre para el reflejo de prueba en '+view)
        fake[spots[0]] = 255
        require(fake[y-3:y+4, x-3:x+4].max() > 200, 'La prueba no reproduce el falso positivo')
        reject(f'reflejo especular en {view}', lambda: anchor_metrics(fake, piece, uv[camera]))
        shifted = np.roll(piece, 12, axis=1)
        reject(f'pieza desplazada en {view}', lambda: anchor_metrics(lum, shifted, uv[camera]))
    for label, message in done:
        print('Rechazado ·', label, '→', message)
    print(f'{len(done)} pruebas negativas superadas · toma de aceptación {folder.name} · toma D.3 {take.name}')


if __name__ == '__main__':
    if '--' in sys.argv:
        render(Path(sys.argv[-3]), sys.argv[-2], sys.argv[-1])
    else:
        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument('version')
        cli.add_argument('--cinematic-take', help='Toma de D.3 explícita, por ejemplo take-01')
        cli.add_argument('--self-test', action='store_true')
        cli.add_argument('--take', help='Toma de aceptación para --self-test')
        args = cli.parse_args()
        require(re.fullmatch(r'v\d{3,}', args.version), 'Versión no válida')
        if args.self_test:
            self_test(args.version, args.take)
        else:
            study(args.version, args.cinematic_take)
