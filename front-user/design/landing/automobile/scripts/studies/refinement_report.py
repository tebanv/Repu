"""Métricas por región, aislamiento del cian, láminas y galería de E.1.1. Python del sistema.

    refinement_report.py <toma>           métricas y láminas de la toma
    refinement_report.py <toma> contributions <toma de regiones>
                                          reparto lineal de cada región entre las fuentes
    refinement_report.py <toma> gallery   previews/lighting-refinement en Git

No ejecuta Blender. El control es la imagen B de E.1 (take-12) cuando la toma es de
revisión y se demuestra que cámaras, materiales, malla y render coinciden.

Espacios de color, sin mezclarlos: «pantalla» es el PNG de 8 bits tras AgX, con luma
Rec. 709 sobre valores sRGB codificados; «lineal» es la escena en Rec. 709 lineal, sin AgX.
"""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
import lighting_report as base

NAMES = {'B': 'B original · E.1', 'B1': 'B1 · Refined', 'B2': 'B2 · Deep Graphite', 'B3': 'B3 · Magnetic Graphite'}
WEIGHTS = np.array([.2126, .7152, .0722], np.float32)
NARRATIVE = base.NARRATIVE
# Zonas de la referencia aprobada, en píxeles de references/automobile-B-concept.png.
REFERENCE = {'full': (0, 0, 1536, 668), 'windshield': (430, 45, 900, 225), 'hood': (190, 195, 760, 335), 'front': (150, 190, 660, 590),
             'wheels': (580, 310, 830, 600), 'pavement': (0, 440, 1536, 668), 'anchor': (0, 672, 768, 1024)}
CONDITIONS = 'Misma cámara, geometría, materiales, exposición (0 EV), AgX Medium High Contrast y semilla 17. Solo cambia la luz.'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def luma(rgb):
    return np.asarray(rgb, np.float32)[..., :3] @ WEIGHTS


# ---------------------------------------------------------------- Regiones

def regions(folder, shot, job):
    """Máscaras por posición, normal y pieza. body_shell es una sola malla: se divide por coordenadas."""
    data = np.load(folder/f'region-{shot}.npz')
    part, pos = data['part'], data['position']
    normal = data['normal'].astype(np.float32)
    names = [None]+job['objects']
    paint = data['material'] == job['materials'].index('mat_e1_body_paint')+1
    x, y, z, up = pos[..., 0], pos[..., 1], pos[..., 2], normal[..., 2]

    def named(test):
        ids = [i for i, n in enumerate(names) if n and test(n)]
        return np.isin(part, ids)
    floor = named(lambda n: n == 'floor')
    car = (part > 0) & ~floor
    shell = named(lambda n: n == 'body_shell') & paint
    hood = shell & (y > -1.97) & (y < -.86) & (z > .78) & (up > .55)
    roof = shell & (z > 1.30) & (y > -.45) & (up > .45)
    front = shell & (y < -1.70) & ~hood
    fender = shell & (np.abs(x) > .55) & (y >= -1.70) & (y < -.77) & ~hood & (z < 1.05)
    doors = shell & (np.abs(x) > .65) & (y >= -.77) & (y < 1.2) & (z < 1.05)
    near = floor & (x > -1.6) & (x < 4.5) & (y > -5.5) & (y < 3.2)
    result = dict(
        hood=hood, windshield=named(lambda n: n == 'glass_windshield'), roof=roof, doors=doors, front=front, frontFender=fender,
        rims=named(lambda n: n.startswith('wheel_') and any(k in n for k in ('_rim', '_blade'))),
        tires=named(lambda n: n.startswith('wheel_') and n.endswith('_tire')),
        optics=named(lambda n: n.startswith(('light_head', 'light_module'))), signature=named(lambda n: n == 'light_running_left'),
        bridge=named(lambda n: n == 'nose_bridge'), pavement=near)
    contact = np.zeros_like(floor)
    for cx, cy in ((.77, -1.23), (.77, 1.45)):
        contact |= floor & (np.abs(y-cy) < .75) & (x > cx) & (x < cx+.8)
    return dict(result, car=car, floor=floor, paint=shell, contact=contact, position=pos)


def measure(rgb, mask):
    """Pantalla: percentiles y extremos de una región."""
    if mask.sum() < 30:
        return None
    y, pixels = luma(rgb)[mask], rgb[mask]
    return dict(pixels=int(mask.sum()), p05=round(float(np.percentile(y, 5)), 1), p50=round(float(np.percentile(y, 50)), 1),
                p95=round(float(np.percentile(y, 95)), 1), nearBlackPct=round(100*float((y <= 5).mean()), 1),
                highlightPct=round(100*float((y >= 200).mean()), 2),
                nearSaturationPct=round(100*float((pixels.max(axis=1) >= 250).mean()), 2))


def graphite(rgb, paint):
    """Pintura con lectura (luma ≥ 20): qué parte sigue siendo azul y cuál parece plata."""
    y = luma(rgb)
    m = paint & (y >= 20)
    if m.sum() < 30:
        return None
    p = rgb[m].astype(np.float32)
    chroma = (p[:, 2]-p[:, 0])/np.maximum(p.max(axis=1), 1)
    silver = (y[m] >= 120) & (chroma < .15)
    return dict(readablePct=round(100*float(m.sum()/max(1, paint.sum())), 1), bluePct=round(100*float((chroma >= .15).mean()), 1),
                medianChroma=round(float(np.median(chroma)), 3), silverPct=round(100*float(silver.mean()), 1))


def evaluate(rgb, zones):
    y = luma(rgb)
    row = dict(regions={k: measure(rgb, m) for k, m in zones.items() if k not in ('car', 'floor', 'paint', 'contact', 'position')},
               graphite=graphite(rgb, zones['paint']))
    car = zones['car']
    empty = np.zeros_like(car)
    row['car'] = base.metrics(Image.fromarray(rgb), car, zones['rims'] | zones['tires'], zones['signature'] if zones['signature'].any() else empty)
    # Dónde viven las altas luces: relativo (5 % más brillante) y absoluto (≥ 200).
    upper = zones['hood'] | zones['windshield'] | zones['roof']
    top = car & (y >= np.percentile(y[car], 95))
    bright = car & (y >= 200)
    row['highlights'] = dict(brightPixels=int(bright.sum()), upperShareOfBrightPct=round(100*float((bright & upper).sum()/max(1, bright.sum())), 1) if bright.sum() >= 30 else None,
                             upperShareOfTop5Pct=round(100*float((top & upper).sum()/max(1, top.sum())), 1),
                             hoodWindshieldEnergyPct=round(100*float(y[zones['hood'] | zones['windshield']].sum()/y[car].sum()), 1))

    def middle(mask, q=50):
        return float(np.percentile(y[mask], q)) if mask.sum() >= 30 else None
    rim, tire, ground = middle(zones['rims'], 75), middle(zones['tires']), middle(zones['contact'])
    row['wheels'] = dict(rimP75=rim and round(rim, 1), tireP50=tire and round(tire, 1), pavementP50=ground is not None and round(ground, 1),
                         rimTire=round(rim-tire, 1) if None not in (rim, tire) else None,
                         tirePavement=round(tire-ground, 1) if None not in (tire, ground) else None)
    return row


# ---------------------------------------------------------------- Cian

def cyan(folder, slug, shot, zones, anchor):
    """Aporte cian = render completo − render sin fuentes cian, en lineal y con la misma semilla."""
    a, b = (np.load(folder/f'linear-{slug}{k}-{shot}.npz')['rgb'].astype(np.float32) for k in ('', '-nocyan'))
    diff = np.maximum(a-b, 0) @ WEIGHTS
    # El eliminador de ruido cambia un poco toda la imagen: se descarta lo inferior al 5 % del pico.
    floor_level = max(.05*float(np.percentile(diff, 99.95)), 1e-5)
    diff = np.where(diff >= floor_level, diff, 0)
    total = float(diff.sum())
    if not total:
        return dict(total=0), diff
    h, w = diff.shape
    cols = np.nonzero(zones['car'].any(axis=0))[0]
    width = int(cols.max()-cols.min())
    ys, xs = np.mgrid[0:h, 0:w]
    cx, cy = float((diff*xs).sum()/total), float((diff*ys).sum()/total)
    order = np.cumsum(diff.sum(axis=0))
    median = int(np.searchsorted(order, order[-1]/2))
    ax, ay = anchor[0]*w, anchor[1]*h
    away = np.hypot(xs-ax, ys-ay)
    car = zones['car']
    on_car = diff*car
    ccx, ccy = float((on_car*xs).sum()/max(on_car.sum(), 1e-9)), float((on_car*ys).sum()/max(on_car.sum(), 1e-9))

    def share(mask):
        return round(100*float(diff[mask].sum()/total), 1)
    known = zones['bridge'] | zones['front'] | zones['hood'] | zones['frontFender'] | zones['optics'] | zones['signature'] | zones['floor']
    return dict(anchorPx=[round(ax, 1), round(ay, 1)], centroidPx=[round(cx, 1), round(cy, 1)], medianX=median,
                carCentroidPx=[round(ccx, 1), round(ccy, 1)], carWidthPx=width,
                distancePx=round(float(np.hypot(cx-ax, cy-ay)), 1), distanceCarWidths=round(float(np.hypot(cx-ax, cy-ay))/width, 3),
                carDistancePx=round(float(np.hypot(ccx-ax, ccy-ay)), 1), carDistanceCarWidths=round(float(np.hypot(ccx-ax, ccy-ay))/width, 3),
                within10PctCarWidthPct=share(away <= .10*width),
                sharePct=dict(bridge=share(zones['bridge']), front=share(zones['front']), hood=share(zones['hood']), frontFender=share(zones['frontFender']),
                              opticsOff=share(zones['optics']), signature=share(zones['signature']), pavement=share(zones['floor']), rest=share(~known)),
                meanLinear=round(total/diff.size, 6), threshold=round(floor_level, 6),
                signatureLinearRise=round(float(diff[zones['signature']].mean()), 6) if zones['signature'].any() else None), diff


def cyan_hue(rgb):
    """Método por tono sobre el PNG de pantalla: replica la medición del encargo con criterio explícito."""
    p = np.asarray(rgb, np.float32)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    m = (b > 60) & (g > 45) & (g-r > 35) & (g/np.maximum(b, 1) > .6) & (b/np.maximum(g, 1) < 1.75)
    xs = np.nonzero(m)[1]
    return dict(pixels=int(m.sum()), medianX=float(np.median(xs)) if len(xs) else None)


def linear_regions(folder, slug, shot, zones):
    a = np.load(folder/f'linear-{slug}-{shot}.npz')['rgb'].astype(np.float32) @ WEIGHTS
    return {k: [round(float(v), 5) for v in np.percentile(a[zones[k]], [5, 50, 95])] for k in
            ('hood', 'windshield', 'roof', 'doors', 'front', 'frontFender', 'rims', 'tires', 'pavement') if zones[k].sum() >= 30}


# ---------------------------------------------------------------- Baja legibilidad

def decode(v):
    v = v/255
    return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)


def encode(v):
    v = np.clip(v, 0, 1)
    return (np.where(v <= .0031308, v*12.92, 1.055*v**(1/2.4)-.055)*255+.5).astype(np.uint8)


def dim(image, factor=.35):
    """Brillo bajo: escala la luz emitida por la pantalla ideal sRGB."""
    return Image.fromarray(encode(decode(np.asarray(image, np.float32))*factor))


def veil(image, ambient=.03):
    """Luz ambiental: suma un reflejo uniforme del 3 % del blanco y normaliza al nuevo blanco."""
    return Image.fromarray(encode((decode(np.asarray(image, np.float32))+ambient)/(1+ambient)))


def weber(rgb, inside, outside):
    y = decode(rgb.astype(np.float32)) @ WEIGHTS
    a, b = float(y[inside].mean()), float(y[outside].mean())
    return round((max(a, b)+.0005)/(min(a, b)+.0005), 2)


def legibility(image, zones):
    """Cociente de luminancia entre zonas vecinas, con 0,05 % de negro de pantalla. 1 = indistinguible."""
    result = {}
    car = zones['car']
    rows = np.nonzero(car.any(axis=1))[0]
    upper = np.zeros_like(car)
    upper[:rows.min()+int((rows.max()-rows.min())*.6)] = True
    pairs = dict(silhouette=(car & ~base.shrink(car, 4) & upper, base.grow(car, 4) & ~car & upper), hoodWindshield=(zones['hood'], zones['windshield']),
                 frontIntake=(zones['front'], zones['bridge']), headlight=(zones['front'] | zones['frontFender'], zones['optics']),
                 rimTire=(zones['rims'], zones['tires']), tirePavement=(zones['tires'], zones['contact']))
    for name, view in (('original', image), ('dim', dim(image)), ('ambient', veil(image))):
        rgb = np.asarray(view)
        result[name] = {k: weber(rgb, a, b) for k, (a, b) in pairs.items() if a.sum() >= 30 and b.sum() >= 30}
    return result


def energy(lit, unlit, car, anchor):
    """Zona de nacimiento de la energía: luminancia con y sin cian a menos del 5 % del ancho del carro del anclaje."""
    h, w = car.shape
    cols = np.nonzero(car.any(axis=0))[0]
    ys, xs = np.mgrid[0:h, 0:w]
    near = car & (np.hypot(xs-anchor[0]*w, ys-anchor[1]*h) <= .05*(cols.max()-cols.min()))
    result = {}
    for name, view in (('original', lambda i: i), ('dim', dim), ('ambient', veil)):
        a, b = (float((decode(np.asarray(view(i), np.float32)) @ WEIGHTS)[near].mean()) for i in (lit, unlit))
        result[name] = round((a+.0005)/(b+.0005), 2)
    return result


# ---------------------------------------------------------------- Láminas

def grid(out, title, note, tiles, columns, width, gap=16):
    """Rejilla con rótulo sobre cada imagen. tiles: (rótulo, imagen)."""
    tiles = [(n, base.tile(im.convert('RGB'), width) if im.width != width else im.convert('RGB')) for n, im in tiles if im is not None]
    rows = [tiles[i:i+columns] for i in range(0, len(tiles), columns)]
    left, band = 24, 34
    heights = [max(im.height for _, im in r) for r in rows]
    page = Image.new('RGB', (left*2+columns*width+(columns-1)*gap, 104+sum(h+band+gap for h in heights)), base.PAPER)
    draw = ImageDraw.Draw(page)
    draw.text((left, 20), title, fill=base.INK, font=base.font(30, 'SemiBold'))
    draw.text((left, 62), note, fill=base.MUTED, font=base.font(17))
    y = 98
    for row, h in zip(rows, heights):
        for i, (name, im) in enumerate(row):
            draw.text((left+i*(width+gap), y+4), name, fill=base.INK, font=base.font(20, 'Medium'))
            page.paste(im, (left+i*(width+gap), y+band))
        y += h+band+gap
    out.parent.mkdir(exist_ok=True)
    page.save(out)
    return out.name


def box_of(mask, pad, limit):
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = np.percentile(xs, .2), np.percentile(xs, 99.8), np.percentile(ys, .2), np.percentile(ys, 99.8)
    return (max(0, int(x0-pad)), max(0, int(y0-pad)), min(limit[0], int(x1+pad)), min(limit[1], int(y1+pad)))


def heat(image, diff, info):
    """Versión técnica: mapa del cian, anclaje y centroide. Solo diagnóstico."""
    grey = np.repeat((luma(np.asarray(image))*.55)[..., None], 3, axis=2)
    level = np.clip(diff/max(float(np.percentile(diff[diff > 0], 97)), 1e-6), 0, 1)[..., None] if (diff > 0).any() else np.zeros(diff.shape+(1,))
    page = Image.fromarray(np.clip(grey*(1-level)+np.array([20, 230, 255])*level, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(page)
    (ax, ay), (cx, cy) = info['anchorPx'], info['carCentroidPx']
    k = max(2, info['carWidthPx']//400)
    draw.line([(ax, ay), (cx, cy)], fill=(255, 214, 90), width=k)
    r = 6*k
    draw.ellipse([ax-r, ay-r, ax+r, ay+r], outline=(255, 90, 90), width=k)
    draw.line([(ax-2*r, ay), (ax+2*r, ay)], fill=(255, 90, 90), width=1)
    draw.line([(ax, ay-2*r), (ax, ay+2*r)], fill=(255, 90, 90), width=1)
    draw.rectangle([cx-r, cy-r, cx+r, cy+r], outline=(255, 214, 90), width=k)
    return page


def outline(image, mask, color=(255, 255, 255)):
    page = np.asarray(image).copy()
    page[base.grow(mask, 1) & ~mask] = color
    return Image.fromarray(page)


# ---------------------------------------------------------------- Construcción

def control(folder, take, jobs):
    """Rutas de B original. En revisión reutiliza E.1 si todo lo demás es idéntico."""
    root = folder.parents[3]
    if take['quality'] == 'calibration':
        return {s['shot']: folder/s['file'] for s in json.loads((folder/'job-control.json').read_text())['shots'] if s['file'].startswith('control-') and 'nocyan' not in s['file']}, dict(source=take['take'])
    own = json.loads((folder/'config/common.json').read_text())['baseline']
    old = root/own['take']
    record = json.loads((old/'take.json').read_text())
    job = json.loads((old/f'job-proposal-{own["proposal"].lower()}.json').read_text())
    checks = {}
    for name, other in jobs.items():
        for key in ('mesh', 'materials', 'render', 'cameras'):
            same = job[key] == other[key]
            checks[f'{name}.{key}'] = same
            if not same:
                raise ValueError(f'{name} difiere de E.1 en {key}: el control no es comparable')
    files = {}
    for row in job['shots']:
        path = old/row['file']
        if sha(path) != record['images'][row['file']]:
            raise ValueError(f'{row["file"]} no coincide con la huella registrada en E.1')
        files[row['shot']] = path
    # Contraprueba: el control vuelto a renderizar en esta toma frente al original.
    drift = {}
    for shot in ('concept', '01-desktop', '01-mobile', 'front-detail'):
        again = folder/f'control-{shot}.png'
        if again.is_file():
            drift[shot] = int(np.abs(np.asarray(Image.open(again).convert('RGB')).astype(int)-np.asarray(Image.open(files[shot]).convert('RGB')).astype(int)).max())
    return files, dict(source=own['take'], proposal=own['proposal'], checks=checks, shaVerified=len(files), rerenderMaxLevelDifference=drift)


def build(folder):
    folder = Path(folder)
    take = json.loads((folder/'take.json').read_text())
    common = json.loads((HERE/'lighting/common.json').read_text())
    regional = json.loads((folder/'job-regions.json').read_text())
    variants = [v for v in ('B1', 'B2', 'B3') if (folder/f'job-{v.lower()}.json').is_file()]
    jobs = {v: json.loads((folder/f'job-{v.lower()}.json').read_text()) for v in variants}
    first = jobs[variants[0]]
    for name, job in jobs.items():
        for key in ('mesh', 'materials', 'render', 'cameras'):
            if job[key] != first[key]:
                raise ValueError(f'{name} difiere en {key}')
    original, evidence = control(folder, take, jobs)
    shots = [s['shot'] for s in regional['shots']]
    subjects = ['B']+variants
    pictures = {('B', s): Image.open(original[s]).convert('RGB') for s in shots if s in original}
    pictures.update({(v, s): Image.open(folder/f'{v.lower()}-{s}.png').convert('RGB') for v in variants for s in shots})
    zones = {s: regions(folder, s, regional) for s in shots}
    result = dict(take=take['take'], quality=take['quality'], control=evidence, perShot={}, linear={}, cyan={}, cyanByHue={}, legibility={}, stability={}, seconds={})
    for s in shots:
        result['perShot'][s] = {v: evaluate(np.asarray(pictures[v, s]), zones[s]) for v in subjects if (v, s) in pictures}
    for v in subjects:
        rows = [result['perShot'][s][v] for s in NARRATIVE if s in shots and v in result['perShot'][s]]
        if rows:
            med = np.array([r['car']['carLuma']['p50'] for r in rows])
            result['stability'][v] = dict(p50=[float(med.min()), float(med.max())], p50Cv=round(float(med.std()/max(med.mean(), 1e-6)), 3))
    maps = {}
    for s in ('concept', '01-desktop', '01-mobile', 'front-detail'):
        if s not in shots:
            continue
        anchor = regional['projected'][s]['opticalAnchor']
        result['cyan'][s], result['linear'][s] = {}, {}
        for v in subjects:
            slug = 'control' if v == 'B' else v.lower()
            if (folder/f'linear-{slug}-nocyan-{s}.npz').is_file():
                info, diff = cyan(folder, slug, s, zones[s], anchor)
                result['cyan'][s][v], maps[v, s] = info, diff
                result['linear'][s][v] = linear_regions(folder, slug, s, zones[s])
        result['cyanByHue'][s] = {v: dict(cyan_hue(pictures[v, s]), anchorX=round(anchor[0]*pictures[v, s].width, 1)) for v in subjects}
    for s in ('concept', '01-mobile'):
        if s in shots:
            result['legibility'][s] = {v: legibility(pictures[v, s], zones[s]) for v in subjects}
            for v in subjects:
                slug = 'control' if v == 'B' else v.lower()
                pair = [folder/f'{slug}{k}-{s}.png' for k in ('', '-nocyan')]
                if all(p.is_file() for p in pair):
                    found = energy(*(Image.open(p).convert('RGB') for p in pair), zones[s]['car'], regional['projected'][s]['opticalAnchor'])
                    for name, value in found.items():
                        result['legibility'][s][v][name]['energyZone'] = value
    for v in variants:
        result['seconds'][v] = {s['file']: s['seconds'] for s in jobs[v]['shots']}
    result['sheets'] = sheets(folder, pictures, zones, maps, result, regional, common, subjects, shots)
    (folder/'metrics.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return dict(metrics='metrics.json', sheets=result['sheets'])


def sheets(folder, pictures, zones, maps, result, regional, common, subjects, shots):
    out, made = folder/'sheets', []
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')

    def ref(key):
        return ('Referencia conceptual aprobada', reference.crop(REFERENCE[key]))

    def tiles(shot, box=None):
        return [(NAMES[v], pictures[v, shot].crop(box) if box else pictures[v, shot]) for v in subjects]
    size = {s: pictures['B', s].size for s in shots}
    full = min(1, size[shots[0]][0]/1920) if shots else 1
    pad = round(36*full)
    if 'concept' in shots:
        made.append(grid(out/'refinement-comparison-concept.png', 'Tres cuartos delantero · e1_concept', CONDITIONS+' La referencia usa otra cámara, entorno y firma encendida.', [ref('full')]+tiles('concept'), 2, 1160))
    if '01-desktop' in shots:
        z = zones['01-desktop']['car']
        car = box_of(z, pad*5, size['01-desktop'])
        made.append(grid(out/'refinement-comparison-desktop.png', 'Escritorio · cam_01_desktop', CONDITIONS, tiles('01-desktop')+[(n+' · recorte', im) for n, im in tiles('01-desktop', car)], 2, 1160))
    if '01-mobile' in shots:
        w, h = size['01-mobile']
        made.append(grid(out/'refinement-comparison-mobile.png', 'Móvil · cam_01_mobile', CONDITIONS, tiles('01-mobile')+[(n+' · recorte', im) for n, im in tiles('01-mobile', (0, int(h*.46), w, int(h*.80)))], 4, 580))
    if 'front-detail' in shots:
        made.append(grid(out/'refinement-comparison-front-detail.png', 'Detalle frontal · e1_front_detail', CONDITIONS, [ref('front')]+tiles('front-detail'), 2, 1160))
    # Recortes al 100 % del concepto y del detalle frontal.
    for name, title, shot, key, reference_key in (('windshield', 'Parabrisas', 'concept', 'windshield', 'windshield'), ('hood', 'Capó', 'front-detail', 'hood', 'hood')):
        if shot in shots:
            box = box_of(zones[shot][key], pad, size[shot])
            crops = tiles(shot, box)
            made.append(grid(out/f'refinement-comparison-{name}.png', f'{title} · recorte al 100 % de {shot}', CONDITIONS, [ref(reference_key)]+crops, 2, crops[0][1].width))
    if 'concept' in shots:
        z = zones['concept']
        left = z['tires'] & (z['position'][..., 0] > 0)
        rows = []
        for half, label in ((z['position'][..., 1] < 0, 'delantera'), (z['position'][..., 1] >= 0, 'trasera')):
            box = box_of(left & half, pad, size['concept'])
            rows += [(f'{n} · {label}', im) for n, im in ([('Referencia', reference.crop(REFERENCE['wheels']))] if label == 'delantera' else [('Referencia', reference.crop((1195, 320, 1400, 565)))])+tiles('concept', box)]
        made.append(grid(out/'refinement-comparison-wheels.png', 'Rines y neumáticos · concepto', CONDITIONS, rows, 5, 440))
        w, h = size['concept']
        made.append(grid(out/'refinement-comparison-pavement.png', 'Pavimento húmedo y contacto · concepto', CONDITIONS, [ref('pavement')]+tiles('concept', (0, int(h*.66), w, h)), 2, 1160))
    technical = []
    clean = []
    for s in ('front-detail', '01-desktop', '01-mobile'):
        if s in shots:
            u, v = regional['projected'][s]['opticalAnchor'][:2]
            w, h = size[s]
            span = result['cyan'][s]['B']['carWidthPx'] if 'B' in result['cyan'].get(s, {}) else w//2
            rx, ry = (.30*w, .22*h) if s == 'front-detail' else (.34*span, .20*span)
            box = tuple(round(k) for k in (u*w-rx, v*h-ry, u*w+rx, v*h+ry))
            clean += [(f'{n} · {s}', im) for n, im in tiles(s, box)]
            for name in subjects:
                if (name, s) in maps:
                    info = result['cyan'][s][name]
                    page = outline(heat(pictures[name, s], maps[name, s], info), zones[s]['signature'])
                    technical.append((f'{name} · {s} · {info["carDistancePx"]} px · {100*info["carDistanceCarWidths"]:.1f} % del ancho', page.crop(box)))
    if clean:
        made.append(grid(out/'refinement-comparison-optical-anchor.png', 'Anclaje óptico · firma apagada', 'Recorte centrado en la proyección de optical_anchor. Sin anotaciones.', clean, 4, 580))
    if technical:
        made.append(grid(out/'refinement-comparison-optical-anchor-technical.png', 'Anclaje óptico · diagnóstico del cian',
                         'Círculo rojo: optical_anchor. Cuadrado amarillo: centro del aporte cian sobre el carro. Contorno blanco: firma óptica. Cian: distribución del aporte.', technical, 4, 580))
    rows = []
    for s in ('concept', '01-mobile'):
        if s in shots:
            box = box_of(zones[s]['car'], pad*2, size[s])
            for v in subjects:
                slug = 'control' if v == 'B' else v.lower()
                off = folder/f'{slug}-nocyan-{s}.png'
                if off.is_file():
                    without = Image.open(off).convert('RGB')
                    gain = np.clip(np.abs(np.asarray(pictures[v, s]).astype(int)-np.asarray(without).astype(int))*3, 0, 255).astype(np.uint8)
                    rows += [(f'{v} · {s} · con cian', pictures[v, s].crop(box)), ('Sin fuentes cian', without.crop(box)), ('Diferencia × 3', Image.fromarray(gain).crop(box))]
    if rows:
        made.append(grid(out/'refinement-comparison-cyan-contribution.png', 'Aporte de las fuentes cian', 'Dos renders con la misma semilla. La diferencia es de pantalla y está amplificada; las mediciones usan la diferencia lineal.', rows, 3, 780))
    if '01-mobile' in shots:
        row = next(r for r in base.contract_rows() if tuple(r['viewport']) == (390, 844) and r['cameraId'] == 'cam_01_mobile')
        rows = []
        for label, change in (('original', lambda i: i), ('brillo al 35 %', dim), ('luz ambiental 3 %', veil)):
            rows += [(f'{v} · {label}', change(base.cover(pictures[v, '01-mobile'], (390, 844), row['objectPosition']))) for v in subjects]
        made.append(grid(out/'refinement-comparison-low-light.png', 'Legibilidad en oscuridad · 390 × 844', 'Simulaciones aproximadas sobre sRGB ideal. No miden una pantalla real ni sustituyen pruebas en dispositivos.', rows, 4, 390))
    contract = base.contract_rows()
    camera = {k: v['camera'] for k, v in common['shots'].items()}
    folder_crops = folder/'crops'
    folder_crops.mkdir(exist_ok=True)
    rows = []
    for viewport in ((320, 568), (360, 800), (390, 844), (430, 932)):
        if '01-mobile' in shots:
            r = next(r for r in contract if tuple(r['viewport']) == viewport and r['cameraId'] == 'cam_01_mobile')
            for v in subjects:
                im = base.cover(pictures[v, '01-mobile'], viewport, r['objectPosition'])
                im.save(folder_crops/f'{v.lower()}-{viewport[0]}x{viewport[1]}.png')
                rows.append((f'{v} · {viewport[0]} × {viewport[1]}', im))
    if rows:
        made.append(grid(out/'refinement-comparison-responsive.png', 'Recortes móviles con object-position del contrato', 'cam_01_mobile. Tamaños CSS reales escalados a la columna.', rows, 4, 430))
    extra = [s for s in ('02-desktop', '07-desktop', '01-compact') if s in shots]
    if extra:
        made.append(grid(out/'refinement-validation-desktop.png', 'Validación · 02, 07 y horizontal compacto', CONDITIONS, [(f'{v} · {camera[s]}', pictures[v, s]) for s in extra for v in subjects], 4, 640))
    extra = [s for s in ('02-mobile', '07-mobile', '01-tablet') if s in shots]
    if extra:
        made.append(grid(out/'refinement-validation-mobile.png', 'Validación · 02 y 07 móvil, y tableta', CONDITIONS, [(f'{v} · {camera[s]}', pictures[v, s]) for s in extra for v in subjects], 4, 440))
    extra = [s for s in ('profile', 'rear-quarter', 'rear-arch') if s in shots]
    if extra:
        made.append(grid(out/'refinement-surface-check.png', 'Superficies heredadas S1–S10 bajo la nueva luz', CONDITIONS, [(f'{v} · {camera[s]}', pictures[v, s]) for s in extra for v in subjects], 2, 1160))
    return made


def contributions(folder, regional_folder):
    """Porcentaje de la luminancia lineal de cada región que aporta cada fuente."""
    folder, regional_folder = Path(folder), Path(regional_folder)
    regional = json.loads((regional_folder/'job-regions.json').read_text())
    result = {}
    for path in sorted(folder.glob('job-groups-*.json')):
        job = json.loads(path.read_text())
        rows = result[job['subject']] = {}
        for shot in (s['shot'] for s in job['shots']):
            zones = regions(regional_folder, shot, regional)
            with np.load(folder/f'groups-{job["subject"].lower()}-{shot}.npz') as data:
                light = {n: data[n].astype(np.float32) @ WEIGHTS for n in job['groups']}
            rows[shot] = {}
            for key in ('windshield', 'hood', 'roof', 'front', 'frontFender', 'doors', 'rims', 'tires', 'pavement'):
                total = sum(float(v[zones[key]].sum()) for v in light.values())
                if zones[key].sum() >= 30 and total:
                    parts = {n: round(100*float(v[zones[key]].sum())/total, 1) for n, v in light.items()}
                    rows[shot][key] = {n: x for n, x in sorted(parts.items(), key=lambda t: -t[1]) if x >= 1}
    (folder/'contributions.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return result


GALLERY_RENDERS = ['concept', '01-desktop', '01-mobile', 'front-detail']


def gallery(folder):
    from previews import encode as webp
    folder = Path(folder)
    take = json.loads((folder/'take.json').read_text())
    if take['status'] != 'complete':
        raise ValueError('Solo una toma completa alimenta la galería')
    out = ASSET/'previews/lighting-refinement'
    out.mkdir(exist_ok=True)
    rows = []

    def put(source, name, kind, limit):
        image = Image.open(source).convert('RGB')
        scale = min(1, limit/max(image.size))
        if scale < 1:
            image = image.resize((round(image.width*scale), round(image.height*scale)), Image.LANCZOS)
        content, quality, error = webp(image, name)
        (out/name).write_bytes(content)
        rows.append(dict(file=name, kind=kind, width=image.width, height=image.height, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                         quality=quality, rmsError=round(error, 3), source=source.name, sourceSha256=sha(source)))
    for name in json.loads((folder/'metrics.json').read_text())['sheets']:
        put(folder/'sheets'/name, name.replace('.png', '.webp'), 'sheet', 2800)
    for v in ('b1', 'b2', 'b3'):
        for shot in GALLERY_RENDERS:
            put(folder/f'{v}-{shot}.png', f'{v}-{shot}.webp', 'render', 1920)
    manifest = dict(schemaVersion=1, phase=take['phase'], version=take['version'], take=take['take'], master=dict(sha256=take['master']['sha256']),
                    commit=take['commit'], scripts=take['scripts'], status='Pendiente de elección del propietario', images=rows, totalBytes=sum(r['bytes'] for r in rows))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


if __name__ == '__main__':
    target = Path(sys.argv[1])
    if len(sys.argv) > 2 and sys.argv[2] == 'gallery':
        done = gallery(target)
        print(len(done['images']), 'imágenes', done['totalBytes'], 'bytes')
    elif len(sys.argv) > 3 and sys.argv[2] == 'contributions':
        print(json.dumps(contributions(target, sys.argv[3]), indent=1, ensure_ascii=False))
    else:
        print(json.dumps(build(target), indent=1, ensure_ascii=False))
