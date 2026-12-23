"""Métricas, recortes por contrato y láminas comparativas de E.1. Python del sistema.

Lee una toma de validation/lighting/<versión>/take-NN y escribe metrics.json,
crops/*.png y sheets/*.png en la misma toma. No ejecuta Blender.
"""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation')]
FONTS = Path('/usr/share/fonts/rsms-inter-fonts')
COLUMNS = {'A': 'A · Silent Graphite', 'B': 'B · Magnetic Pulse', 'C': 'C · Midnight Sculpture'}
NARRATIVE = ['01-desktop', '01-mobile', '01-tablet', '01-compact', '02-desktop', '02-mobile', '07-desktop', '07-mobile']
INK, PAPER, MUTED = (226, 232, 240), (11, 14, 20), (148, 163, 184)
# Recortes de §13 del encargo: viewport → toma de origen.
CROPS = {(320, 568): '01-mobile', (360, 800): '01-mobile', (390, 844): '01-mobile', (430, 932): '01-mobile',
         (768, 1024): '01-tablet', (1366, 768): '01-desktop', (1440, 900): '01-desktop', (1920, 1080): '01-desktop'}


def font(size, weight='Regular'):
    path = FONTS/f'Inter-{weight}.ttf'
    return ImageFont.truetype(str(path), size) if path.is_file() else ImageFont.load_default(size)


def luma(rgb):
    a = np.asarray(rgb, dtype=np.float32)
    return a[..., 0]*.2126+a[..., 1]*.7152+a[..., 2]*.0722


def grow(mask, steps):
    out = mask.copy()
    for _ in range(steps):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g
    return out


def shrink(mask, steps):
    return ~grow(~mask, steps)


def alpha(path):
    return np.asarray(Image.open(path).getchannel('A')) > 127


def metrics(image, car, wheels, piece):
    """Mediciones de diagnóstico. No son umbrales de preferencia estética."""
    rgb = np.asarray(image.convert('RGB'))
    y = luma(rgb)
    h, w = y.shape
    car_y = y[car]
    clipped = (rgb.max(axis=2) >= 250) & car
    blur = luma(np.asarray(image.convert('RGB').filter(ImageFilter.GaussianBlur(max(2, w//400)))))
    local = np.sqrt(np.mean((y-blur)[car]**2))
    rows, cols = np.nonzero(car)
    top, bottom = rows.min(), rows.max()
    upper = np.zeros_like(car)
    upper[:top+int((bottom-top)*.7)] = True
    band_in = car & ~shrink(car, 4) & upper
    band_out = grow(car, 4) & ~car & upper
    background = ~grow(car, 12)
    background[int(h*.62):] = False
    # Contorno superior: por columna, 3 px dentro frente a 3 px fuera.
    first = np.argmax(car, axis=0)
    present = car.any(axis=0)
    diffs = []
    for x in np.nonzero(present)[0]:
        t = first[x]
        if t >= 4 and t+4 < h:
            diffs.append(y[t+1:t+4, x].mean()-y[t-4:t-1, x].mean())
    diffs = np.array(diffs) if diffs else np.zeros(1)
    med = np.asarray(Image.fromarray(y.astype(np.uint8)).filter(ImageFilter.MedianFilter(3)), dtype=np.float32)
    noise = float(np.std((y-med)[background])) if background.any() else None
    ring = grow(piece, 5) & ~grow(piece, 1)
    result = dict(
        carLuma=dict(p05=round(float(np.percentile(car_y, 5)), 1), p50=round(float(np.percentile(car_y, 50)), 1),
                     p95=round(float(np.percentile(car_y, 95)), 1), mean=round(float(car_y.mean()), 2)),
        carClippedPct=round(100*float(clipped.sum())/car.sum(), 3),
        carCrushedPct=dict(le2=round(100*float((car_y <= 2).mean()), 2), le5=round(100*float((car_y <= 5).mean()), 2)),
        carLocalContrast=round(float(local), 2),
        backgroundLuma=round(float(y[background].mean()), 2) if background.any() else None,
        edgeContrast=round(float(y[band_in].mean()-y[band_out].mean()), 2) if band_in.any() and band_out.any() else None,
        topContour=dict(medianDelta=round(float(np.median(diffs)), 2),
                        readablePct=round(100*float((np.abs(diffs) >= 6).mean()), 1)),
        backgroundNoise=round(noise, 3) if noise is not None else None,
        wheels=dict(spread=round(float(np.percentile(y[wheels], 95)-np.percentile(y[wheels], 5)), 1),
                    mean=round(float(y[wheels].mean()), 1)) if wheels.any() else None,
        anchor=dict(piecePixels=int(piece.sum()),
                    contrast=round(float(y[piece].mean()-y[ring].mean()), 2) if piece.any() and ring.any() else None),
    )
    return result


def tile(image, width):
    return image.resize((width, round(image.height*width/image.width)), Image.LANCZOS)


def sheet(out, title, note, columns, rows, width, gap=14):
    """Lámina con rótulos en bandas propias, fuera del área de cada imagen."""
    rows = [r for r in rows if any(im is not None for im in r[1])]
    if not rows:
        return None
    head, label, rowlab = font(30, 'SemiBold'), font(21, 'Medium'), font(20)
    small = font(17)
    tiles = [[tile(im, width) if im is not None else None for im in images] for _, images in rows]
    heights = [max((t.height for t in r if t), default=0) for r in tiles]
    left = 24
    top = 96 + (28 if note else 0)
    col_band, row_band = 34, 30
    total_w = left*2+len(columns)*width+(len(columns)-1)*gap
    total_h = top+col_band+sum(h+row_band+gap for h in heights)+16
    page = Image.new('RGB', (total_w, total_h), PAPER)
    draw = ImageDraw.Draw(page)
    draw.text((left, 22), title, fill=INK, font=head)
    if note:
        draw.text((left, 64), note, fill=MUTED, font=small)
    for i, name in enumerate(columns):
        draw.text((left+i*(width+gap), top), name, fill=INK, font=label)
    y = top+col_band
    for (name, _), row, h in zip(rows, tiles, heights):
        draw.text((left, y+2), name, fill=MUTED, font=rowlab)
        y += row_band
        for i, t in enumerate(row):
            if t is not None:
                page.paste(t, (left+i*(width+gap), y))
        y += h+gap
    out.parent.mkdir(exist_ok=True)
    page.save(out)
    return out.name


def cover(image, viewport, position):
    vw, vh = viewport
    scale = max(vw/image.width, vh/image.height)
    sw, sh = round(image.width*scale), round(image.height*scale)
    big = image.resize((sw, sh), Image.LANCZOS)
    x, y = round((sw-vw)*position[0]), round((sh-vh)*position[1])
    return big.crop((x, y, x+vw, y+vh))


def contract_rows():
    import validate_cameras as vc
    d, h, data = (vc.geo.read(k) for k in ('dimensions', 'hardpoints', 'cameras'))
    rows = vc.run(data, vc.geo.geometry(d, h), h['coordinateSystem']['gltfExport']['matrixRows'], d['variants'])
    return [r for r in rows if r['variant'] == 'extendedWheelbase']


def build(folder, quality):
    folder = Path(folder)
    take = json.loads((folder/'take.json').read_text())
    common = json.loads((HERE/'lighting/common.json').read_text())
    proposals = [p for p in COLUMNS if (folder/f'job-proposal-{p.lower()}.json').is_file()]
    jobs = {p: json.loads((folder/f'job-proposal-{p.lower()}.json').read_text()) for p in proposals}
    masks = json.loads((folder/'job-masks.json').read_text())
    shots = [s['shot'] for s in masks['shots'] if s['file'].startswith('mask-car-')]
    # Equidad: cámaras, render, materiales y malla idénticos entre propuestas.
    if jobs:
        first = next(iter(jobs.values()))
        for p, job in jobs.items():
            for key in ('cameras', 'render', 'materials', 'mesh'):
                if job[key] != first[key]:
                    raise ValueError(f'La propuesta {p} difiere en {key}')
        if masks['mesh'] != first['mesh'] or any(masks['cameras'][k] != first['cameras'][k] for k in first['cameras']):
            raise ValueError('Máscaras y propuestas sobre geometría o cámaras distintas')
    result = dict(quality=quality, proposals=proposals, perShot={}, stability={}, renderSeconds={})
    pictures = {}
    for shot in shots:
        car, wheels, piece = (alpha(folder/f'mask-{k}-{shot}.png') for k in ('car', 'wheels', 'piece'))
        result['perShot'][shot] = {}
        for p in proposals:
            image = Image.open(folder/f'proposal-{p.lower()}-{shot}.png').convert('RGB')
            pictures[p, shot] = image
            result['perShot'][shot][p] = metrics(image, car, wheels, piece)
    for p in proposals:
        values = [result['perShot'][s][p] for s in NARRATIVE if s in result['perShot']]
        if values:
            med = np.array([v['carLuma']['p50'] for v in values])
            top = np.array([v['topContour']['medianDelta'] for v in values])
            result['stability'][p] = dict(carMedianMin=float(med.min()), carMedianMax=float(med.max()),
                                          carMedianCv=round(float(med.std()/max(med.mean(), 1e-6)), 3),
                                          topContourMin=float(top.min()), topContourMax=float(top.max()))
        result['renderSeconds'][p] = {s['shot']: s['seconds'] for s in jobs[p]['shots']}
    # Recortes de viewport con el object-position del contrato.
    rows = contract_rows()
    crop_dir = folder/'crops'
    crop_dir.mkdir(exist_ok=True)
    crops = {}
    camera_of = {k: v['camera'] for k, v in common['shots'].items()}
    for viewport, shot in CROPS.items():
        if shot not in shots:
            continue
        row = next(r for r in rows if tuple(r['viewport']) == viewport and camera_of[shot].startswith(r['cameraId']))
        for p in proposals:
            image = cover(pictures[p, shot], viewport, row['objectPosition'])
            name = f'crop-{p.lower()}-{shot}-{viewport[0]}x{viewport[1]}.png'
            image.save(crop_dir/name)
            crops[p, viewport] = image
        result.setdefault('crops', {})[f'{viewport[0]}x{viewport[1]}'] = dict(
            source=shot, objectPosition=[round(x, 4) for x in row['objectPosition']],
            headlinePx=[round(x, 1) for x in row['correctedPx']], family=row['family'], contract=True)
    out = folder/'sheets'
    made = []
    cols = [COLUMNS[p] for p in proposals]

    def pick(shot):
        return [pictures.get((p, shot)) for p in proposals]

    def available(*names):
        return all(n in shots for n in names)

    note = 'Misma cámara, resolución, exposición (0 EV), AgX Medium High Contrast, semilla 17 y materiales provisionales. Ópticas apagadas.'
    if available('01-desktop', '02-desktop', '07-desktop'):
        made.append(sheet(out/'lighting-comparison-desktop.png', 'Escritorio · escenas 01, 02 y 07', note, cols,
                          [(f'Escena {s[:2]} · {camera_of[s]}', pick(s)) for s in ('01-desktop', '02-desktop', '07-desktop')], 860))
    if available('01-mobile', '02-mobile', '07-mobile'):
        made.append(sheet(out/'lighting-comparison-mobile.png', 'Móvil · escenas 01, 02 y 07', note, cols,
                          [(f'Escena {s[:2]} · {camera_of[s]}', pick(s)) for s in ('01-mobile', '02-mobile', '07-mobile')], 420))
    if available('01-tablet', '01-compact'):
        made.append(sheet(out/'lighting-comparison-tablet.png', 'Tableta vertical y horizontal compacto · escena 01', note, cols,
                          [(f'{s} · {camera_of[s]}', pick(s)) for s in ('01-tablet', '01-compact')], 640))
    for shot, title in [('profile', 'Perfil izquierdo'), ('rear-quarter', 'Tres cuartos trasero'),
                        ('front-detail', 'Detalle frontal'), ('rear-arch', 'Detalle del guardabarros trasero')]:
        if available(shot):
            made.append(sheet(out/f'lighting-comparison-{ {"rear-arch": "rear-arch", "front-detail": "front-detail"}.get(shot, shot)}.png',
                              title+' · cámara de inspección '+camera_of[shot], note, cols, [(title, pick(shot))], 860))
    # Anclaje: recorte ampliado alrededor de la UV del contrato.
    anchor_rows = []
    geometry = anchor_uv(folder)
    for shot in ('01-desktop', '07-desktop', '01-mobile', '07-mobile'):
        if shot in shots and camera_of[shot] in geometry:
            u, v = geometry[camera_of[shot]]
            row = []
            for p in proposals:
                im = pictures[p, shot]
                r = round(.075*min(im.size))
                x, y = round(u*im.width), round(v*im.height)
                row.append(im.crop((x-2*r, y-r, x+2*r, y+r)).resize((640, 320), Image.LANCZOS))
            anchor_rows.append((f'{shot} · optical_anchor en el centro del recorte', row))
    if anchor_rows:
        made.append(sheet(out/'lighting-comparison-optical-anchor.png', 'Anclaje óptico con la firma apagada',
                          'Recorte centrado en la UV del contrato. La firma no se enciende en E.1.', cols, anchor_rows, 640))
    glass_rows = []
    for shot in ('concept', 'rear-quarter', 'profile'):
        if available(shot) and (folder/f'mask-glass-{shot}.png').is_file():
            box = Image.open(folder/f'mask-glass-{shot}.png').getchannel('A').point(lambda a: 255 if a > 127 else 0).getbbox()
            if box:
                pad = 24
                box = (box[0]-pad, box[1]-pad, box[2]+pad, box[3]+pad)
                glass_rows.append((f'Cristales · {shot}', [pictures[p, shot].crop(box) for p in proposals]))
    if glass_rows:
        made.append(sheet(out/'lighting-comparison-glass.png', 'Cristales · parabrisas, laterales y luneta', note, cols, glass_rows, 860))
    squint = []
    for shot in ('01-desktop', '01-mobile', 'profile'):
        if available(shot):
            squint.append((f'{shot} · reducido y desenfocado (prueba de entrecerrar los ojos)',
                           [pictures[p, shot].resize((pictures[p, shot].width//8, pictures[p, shot].height//8), Image.LANCZOS)
                            .filter(ImageFilter.GaussianBlur(1.2)) for p in proposals]))
    if squint:
        made.append(sheet(out/'lighting-comparison-silhouette.png', 'Legibilidad de la silueta',
                          'Imagen reducida a 1/8 y desenfocada. Mide forma y separación, no detalle.', cols, squint,
                          420 if squint and squint[0][1][0].height > squint[0][1][0].width else 640))
    if available('concept'):
        reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')
        made.append(sheet(out/'lighting-comparison-concept.png', 'Referencia conceptual frente a las tres propuestas',
                          'Referencia completa a la izquierda, sin recortar. Diferencias: cámara aproximada (58 mm), entorno de estudio, '
                          'firma apagada en E.1, pintura provisional y rueda 16,4 % del largo frente a 18,8 %.',
                          ['Referencia aprobada']+cols, [('Tres cuartos delantero', [reference]+pick('concept'))], 640))
    if crops:
        mobile = [v for v in CROPS if v[0] < v[1]]
        wide = [v for v in CROPS if v[0] > v[1]]
        made.append(sheet(out/'lighting-crops-mobile.png', 'Recortes de viewport vertical con object-position del contrato',
                          'Tamaños CSS reales. 768 × 1024 usa la familia tableta del contrato.', cols,
                          [(f'{v[0]} × {v[1]} · {CROPS[v]}', [crops.get((p, v)) for p in proposals]) for v in mobile if (proposals[0], v) in crops], 300))
        made.append(sheet(out/'lighting-crops-desktop.png', 'Recortes de viewport horizontal con object-position del contrato',
                          'Tamaños CSS reales de la familia escritorio.', cols,
                          [(f'{v[0]} × {v[1]} · {CROPS[v]}', [crops.get((p, v)) for p in proposals]) for v in wide if (proposals[0], v) in crops], 640))
    diag = diagnostics(folder, out)
    made += diag
    result['sheets'] = made = [m for m in made if m]
    (folder/'metrics.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return dict(metrics='metrics.json', sheets=made, crops=len(crops))


def anchor_uv(folder):
    take = json.loads((folder/'take.json').read_text())
    root = folder.parents[3]
    production = json.loads((root/'validation'/take['version']/'production.json').read_text())
    geometry = json.loads((root.parents[1]/production['validation']['file']).read_text())['extendedWheelbase']
    return {k: v['anchorUV'] for k, v in geometry['cameras'].items() if 'anchorUV' in v}


def diagnostics(folder, out):
    path = folder/'job-diagnostics.json'
    if not path.is_file():
        return []
    job = json.loads(path.read_text())
    files = {s['file'] for s in job['shots']}
    diag = job['config']
    made = []
    rows = []
    for orientation in diag['zebra']['orientations']:
        rows.append((f'Cebra {orientation}', [Image.open(folder/f'zebra-{orientation}-{c}.png') for c in diag['zebra']['cameras']]))
    graze = [Image.open(folder/f'grazing-{c}.png') for c in diag['grazing']['cameras']]
    rows.append(('Luz rasante', graze+[None]*(len(diag['zebra']['cameras'])-len(graze))))
    made.append(sheet(out/'surface-diagnostics.png', 'Diagnóstico de superficies · independiente de A, B y C',
                      'Cebra: pintura y cristal sustituidos por espejo bajo franjas. Rasante: una fuente baja a lo largo del costado.',
                      diag['zebra']['cameras'], rows, 520))
    rows = []
    n = diag['sweep']['positions']
    for camera in diag['sweep']['cameras']:
        for track in diag['sweep']['tracks']:
            names = [f'sweep-{track}-{i}-{camera}.png' for i in range(n)]
            if all(x in files for x in names):
                frames = [Image.open(folder/x) for x in names]
                shot = {'e1_concept': 'concept', 'study_rear_quarter': 'rear-quarter'}.get(camera)
                mask = folder/f'mask-glass-{shot}.png'
                if mask.is_file():
                    # Recorte a los cristales: la máscara puede tener otra escala que el barrido.
                    m = Image.open(mask).getchannel('A').point(lambda a: 255 if a > 127 else 0)
                    box, k = m.getbbox(), frames[0].width/m.width
                    pad = 0.04*frames[0].width
                    box = (max(0, box[0]*k-pad), max(0, box[1]*k-pad), min(frames[0].width, box[2]*k+pad),
                           min(frames[0].height, box[3]*k+pad))
                    frames = [f.crop(tuple(round(v) for v in box)) for f in frames]
                rows.append((f'{camera} · tira {track} · recorte a los cristales', frames))
    made.append(sheet(out/'reflection-sweep.png', 'Barrido de una tira de luz sobre los cristales',
                      'Seis posiciones por recorrido. Busca saltos, dientes u ondas en el reflejo que un fotograma fijo oculta.',
                      [f'Posición {i+1}' for i in range(n)], rows, 380))
    return made




# Renders limpios que entran en la galería de Git: los tres planos que más pesan en la decisión.
GALLERY_RENDERS = ['01-desktop', '01-mobile', '07-desktop', 'concept']


def gallery(folder):
    """Escribe previews/lighting con WebP de las láminas y renders limpios, y su manifiesto."""
    import hashlib
    from previews import encode
    folder = Path(folder)
    take = json.loads((folder/'take.json').read_text())
    if take['status'] != 'complete':
        raise ValueError('Solo una toma completa alimenta la galería')
    out = ASSET/'previews/lighting'
    out.mkdir(exist_ok=True)
    rows = []

    def put(source, name, kind, limit):
        image = Image.open(source).convert('RGB')
        scale = min(1, limit/max(image.size))
        if scale < 1:
            image = image.resize((round(image.width*scale), round(image.height*scale)), Image.LANCZOS)
        content, quality, error = encode(image, name)
        (out/name).write_bytes(content)
        rows.append(dict(file=name, kind=kind, width=image.width, height=image.height, bytes=len(content),
                         sha256=hashlib.sha256(content).hexdigest(), quality=quality, rmsError=round(error, 3),
                         source=source.name, sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    for sheet_name in json.loads((folder/'metrics.json').read_text())['sheets']:
        put(folder/'sheets'/sheet_name, sheet_name.replace('.png', '.webp'), 'sheet', 2400)
    for p in 'abc':
        for shot in GALLERY_RENDERS:
            put(folder/f'proposal-{p}-{shot}.png', f'proposal-{p}-{shot}.webp', 'render', 1600)
    manifest = dict(schemaVersion=1, phase='0.5.6-E.1', version=take['version'], take=take['take'],
                    master=dict(sha256=take['master']['sha256']), commit=take['commit'],
                    scripts=take['scripts'], status='Pendiente de elección del propietario', images=rows,
                    totalBytes=sum(r['bytes'] for r in rows))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


if __name__ == '__main__':
    # lighting_report.py <toma> calibration|review  → métricas y láminas
    # lighting_report.py <toma> gallery             → previews/lighting en Git
    target, action = Path(sys.argv[1]), sys.argv[2]
    result = gallery(target) if action == 'gallery' else build(target, action)
    print(json.dumps(result if action != 'gallery' else {'images': len(result['images']), 'totalBytes': result['totalBytes']},
                     indent=1, ensure_ascii=False))
