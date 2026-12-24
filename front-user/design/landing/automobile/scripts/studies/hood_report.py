"""Métricas y láminas de E.2.1-A. Python del sistema, sin ejecutar Blender.

    hood_report.py <toma> [<diagnóstico>]           metrics.json y sheets/
    hood_report.py <toma> <diagnóstico> gallery     previews/hood-refinement en Git

Curvatura: segundas derivadas de z sobre la rejilla de 5 mm de la piel evaluada, tras una
media de 5 × 5 muestras (25 mm). Sirve para comparar versiones medidas igual; no es un
análisis de superficies paramétricas ni acredita continuidad G2.
Hueco: en cada columna de la imagen, cuánto cae la luma entre dos brazos claros dentro de la
zona de S1. Un gancho deja un interior oscuro rodeado de luz; un reflejo abierto, no.
"""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
import lighting_report as base
import refinement_report as past

NAMES = {'v020': 'v020', 'h1': 'H1 · Conservative Refinement', 'h2': 'H2 · Sculpted Precision'}
COLORS = {'v020': (213, 81, 129), 'h1': (0, 131, 0), 'h2': (57, 135, 229)}
# Junta del capó en planta, de body.HOOD_LINE.
SEAM = np.array([(0, -1.945), (.30, -1.930), (.50, -1.872), (.640, -1.760), (.722, -1.58), (.768, -1.32), (.786, -1.05), (.784, -.86)])
STEP = .005


# ---------------------------------------------------------------- Geometría

def smooth(z, k=2):
    """Media de (2k+1)² sin mezclar huecos: el borde sin datos queda como NaN."""
    out = np.full_like(z, np.nan)
    n = 2*k+1
    view = np.lib.stride_tricks.sliding_window_view(z, (n, n))
    out[k:-k, k:-k] = view.mean(axis=(2, 3))
    return out


def shape(folder, subject):
    data = np.load(folder/f'grid-{subject}.npz')
    x, y, z = data['x'], data['y'], data['z']
    # Simetría: se añade el lado derecho para no perder el eje al suavizar.
    full = np.concatenate([z[:, :0:-1], z], axis=1)
    s = smooth(full)
    zy, zx = np.gradient(s, STEP)
    zxy, zxx = np.gradient(zx, STEP)
    zyy, _ = np.gradient(zy, STEP)
    keep = slice(len(x)-1, None)
    w = np.sqrt(1+zx**2+zy**2)
    mean = ((1+zy**2)*zxx-2*zx*zy*zxy+(1+zx**2)*zyy)/(2*w**3)
    gauss = (zxx*zyy-zxy**2)/w**4
    root = np.sqrt(np.maximum(mean**2-gauss, 0))
    bend = np.maximum(np.abs(mean+root), np.abs(mean-root))
    return dict(x=x, y=y, z=z, **{k: v[:, keep] for k, v in dict(zx=zx, zy=zy, zxx=zxx, zyy=zyy, zxy=zxy, bend=bend, mean=mean).items()})


def inside(x, y, margin=0):
    """Panel del capó en planta por delante del cristal."""
    gx, gy = np.meshgrid(x, y)
    edge = np.interp(gy, SEAM[:, 1], SEAM[:, 0])
    front = np.interp(gx, SEAM[:5, 0], SEAM[:5, 1])
    return (gx < edge-margin) & (gy > front+margin) & (gy < -.90)


def crest(s):
    """Por estación: posición y fuerza de la cresta convexa entre x 0,20 y 0,55."""
    band = (s['x'] >= .20) & (s['x'] <= .55)
    rows = []
    for i, y in enumerate(s['y']):
        if -1.88 <= y <= -.98:
            k = int(np.nanargmin(np.where(band, s['zxx'][i], np.nan)))
            rows.append((y, s['x'][k], -s['zxx'][i, k]))
    return np.array(rows)


def geometry(folder, subject, reference):
    s = shape(folder, subject)
    panel = inside(s['x'], s['y'], .03) & np.isfinite(s['bend']) & (np.meshgrid(s['x'], s['y'])[1] > -1.88)
    line = crest(s)
    y, power = line[:, 0], line[:, 2]
    rear = (y > -1.30) & (y < -1.0)
    drop = np.abs(np.gradient(power, y))
    gx, gy = np.meshgrid(s['x'], s['y'])
    # Banda cóncava previa al cristal: longitud con curvatura longitudinal > 1 1/m.
    def fillet(x):
        j = int(round(x/STEP))
        m = (s['y'] > -1.20) & (s['y'] < -.86)
        return round(1000*STEP*float((s['zyy'][m, j] > 1).sum()))
    def sag(at):
        """Altura del eje respecto a la recta entre ambas crestas: negativa es hondonada."""
        i = int(np.argmin(np.abs(s['y']-at)))
        c = line[int(np.argmin(np.abs(line[:, 0]-at)))]
        return round(1000*float(s['z'][i, 0]-s['z'][i, int(round(c[1]/STEP))]), 1)
    rate = np.hypot(*np.gradient(s['mean'], STEP))
    body = panel & (gy < -1.02)
    result = dict(
        normalTurnDegPerM=dict(median=round(float(np.degrees(np.median(s['bend'][body]))), 1), p95=round(float(np.degrees(np.percentile(s['bend'][body], 95))), 1)),
        curvatureRate=dict(unit='1/m²', median=round(float(np.median(rate[body])), 2), p95=round(float(np.percentile(rate[body], 95)), 2)),
        crest=dict(peak=round(float(power.max()), 2), at=dict((f'{a:.2f}', round(float(np.interp(a, y, power)), 2)) for a in (-1.7, -1.5, -1.3, -1.1, -1.0)),
                   steepestRearFade=round(float(drop[rear].max()), 1), straightnessMm=round(1000*float(np.abs(line[:, 1]-np.polyval(np.polyfit(y[y < -1.3], line[y < -1.3, 1], 2), y))[(y > -1.8) & (y < -1.3)].max()), 1)),
        cowlConcaveBandMm={f'x{a:.2f}': fillet(a) for a in (0, .3, .5, .6)},
        centreVersusCrestMm={f'{a:.1f}': sag(a) for a in (-1.7, -1.5, -1.3, -1.1)},
        concaveAcrossPct=round(100*float((s['zxx'][body] > .2).mean()), 1))
    if reference is not None:
        d = 1000*(s['z']-reference['z'])
        ok = np.isfinite(d)
        hood = inside(s['x'], s['y'])
        top = (np.nan_to_num(reference['z']) > .78) & ok
        area = lambda m: round(2*float(m.sum())*STEP**2, 3)
        out = top & ~hood & (gy < -.90)
        rear_ = top & (gy >= -.90)
        stats = lambda m: dict(min=round(float(d[m].min()), 1), max=round(float(d[m].max()), 1), rms=round(float(np.sqrt((d[m]**2).mean())), 1),
                               areaOver1mmM2=area(m & (np.abs(d) > 1)), areaOver5mmM2=area(m & (np.abs(d) > 5)), areaM2=area(m))
        result['deviationMm'] = dict(hood=stats(hood & ok), fenderTop=stats(out), cowlCornerAndPillar=stats(rear_))
    return result, s, line


# ---------------------------------------------------------------- Imagen

def pocket(rgb, position, zone):
    """Profundidad media del hueco oscuro entre dos brazos claros, por columna."""
    y = past.luma(rgb)
    x, depth = np.abs(position[..., 0]), position[..., 1]
    area = zone & (position[..., 0] > .25) & (x < .80) & (depth > -1.38) & (depth < -.88)
    depths = []
    for c in np.nonzero(area.sum(axis=0) >= 6)[0]:
        v = y[area[:, c], c]
        v = np.convolve(np.pad(v, 1, 'edge'), np.ones(3)/3, 'valid')
        depths.append(float(np.max(np.minimum(np.maximum.accumulate(v), np.maximum.accumulate(v[::-1])[::-1])-v)))
    if len(depths) < 5:
        return None
    a = np.array(depths)
    return dict(meanDepth=round(float(a.mean()), 1), maxDepth=round(float(a.max()), 1), columnsOver12Pct=round(100*float((a > 12).mean()), 1), columns=len(a))


def paint_zone(data):
    p, n = data['position'], data['normal'].astype(np.float32)
    return data['shell'] & (p[..., 1] > -1.97) & (p[..., 1] < -.86) & (p[..., 2] > .78) & (n[..., 2] > .55)


def ablation(folder, cases, shots):
    result = {}
    for case in cases:
        result[case] = {}
        for shot in shots:
            data = np.load(folder/f'region-{case}-{shot}.npz')
            rgb, zone = np.asarray(Image.open(folder/f'{case}-{shot}.png').convert('RGB')), paint_zone(data)
            row = past.measure(rgb, zone)
            v = past.luma(rgb)[zone]
            result[case][shot] = dict(hole=pocket(rgb, data['position'], zone), p50=row['p50'], p95=row['p95'], mean=round(float(v.mean()), 1),
                                      over120Pct=round(100*float((v >= 120).mean()), 1))
    return result


def picture(folder, name):
    return Image.open(folder/f'{name}.png').convert('RGB')


def views(folder, subject, shots):
    job, result, zones = json.loads((folder/f'job-regions-{subject}.json').read_text()), {}, {}
    for shot in shots:
        # refinement_report.regions espera region-<toma>.npz: aquí el sujeto forma parte del nombre.
        zones[shot] = past.regions(folder, f'{subject}-{shot}', job)
        for mode in ('frozen', 'recalculated'):
            if not (folder/f'{mode}-{subject}-{shot}.png').is_file():
                continue
            rgb = np.asarray(picture(folder, f'{mode}-{subject}-{shot}'))
            z = zones[shot]
            v = past.luma(rgb)
            row = past.measure(rgb, z['hood'])
            if row:
                row['over120Pct'] = round(100*float((v[z['hood']] >= 120).mean()), 1)
                row['mean'] = round(float(v[z['hood']].mean()), 1)
            result.setdefault(mode, {})[shot] = dict(hood=row, hole=pocket(rgb, z['position'], z['hood']), carMean=round(float(v[z['car']].mean()), 1),
                                                     signatureP95=(past.measure(rgb, z['signature']) or {}).get('p95'))
    return result, zones


def outside(folder, subject, shots, zones):
    """Diferencia frente a v020 fuera del capó, con luz congelada. Señala regresiones."""
    result = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.float32) for s in ('v020', subject))
        d = np.abs(a-b).mean(axis=2)
        za, zb = zones['v020'][shot], zones[subject][shot]
        near = np.asarray(Image.fromarray(((za['hood'] | zb['hood'])*255).astype(np.uint8)).resize(a.shape[1::-1])) > 0
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('windshield', 'optics', 'signature', 'frontFender', 'front', 'doors', 'rims', 'roof'):
            m = za[key] & zb[key] & ~near
            row[key] = round(float(d[m].mean()), 2) if m.sum() >= 30 else None
        result[shot] = row
    return result


# ---------------------------------------------------------------- Láminas

def crop(im, box):
    return im.crop(tuple(round(v*s) for v, s in zip(box, (im.width, im.height)*2)))


def around(zones, shot, keys, pad=.02, ratio=None):
    """Recorte común a las versiones, en fracción del cuadro."""
    m = np.any([zones[s][shot][k] for s in zones for k in keys], axis=0)
    h, w = m.shape
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = np.percentile(xs, .3), np.percentile(xs, 99.7), np.percentile(ys, .3), np.percentile(ys, 99.7)
    x0, x1, y0, y1 = x0-pad*w, x1+pad*w, y0-pad*w, y1+pad*w
    if ratio:
        cw, ch, cx, cy = x1-x0, y1-y0, (x0+x1)/2, (y0+y1)/2
        cw, ch = max(cw, ch*ratio), max(ch, cw/ratio)
        cw = min(cw, w)
        ch = min(ch, h, cw/ratio)
        x0, x1, y0, y1 = cx-cw/2, cx+cw/2, cy-ch/2, cy+ch/2
        dx, dy = max(0, -x0)-max(0, x1-w), max(0, -y0)-max(0, y1-h)
        x0, x1, y0, y1 = x0+dx, x1+dx, y0+dy, y1+dy
    return max(0, x0/w), max(0, y0/h), min(1, x1/w), min(1, y1/h)


def diverging(value, limit):
    """Azul negativo, gris neutro en cero, rojo positivo, sobre fondo oscuro."""
    t = np.clip(np.nan_to_num(value)/limit, -1, 1)[..., None]
    mid, low, high = (np.array(c, np.float32) for c in ((56, 56, 56), (90, 160, 245), (240, 95, 85)))
    out = np.where(t < 0, mid+(low-mid)*-t, mid+(high-mid)*t)
    out[~np.isfinite(value)] = base.PAPER
    return Image.fromarray(out.astype(np.uint8))


def plan(field, s, limit, width=430):
    """Mapa en planta del lado izquierdo, morro arriba, con la junta del capó."""
    cut = s['y'] <= -.80
    im = diverging(field[cut], limit)
    scale = width/im.width
    im = im.resize((width, round(im.height*scale)), Image.BICUBIC)
    pen = ImageDraw.Draw(im)
    pen.line([((x/STEP+.5)*scale, ((y+2)/STEP+.5)*scale) for x, y in SEAM if y <= -.80], fill=base.INK, width=1)
    return im


def chart(series, size, xr, yr, xt, yt, title, unit, marks=()):
    """Líneas con rótulo directo en el extremo. series: (nombre, color, xs, ys)."""
    w, h = size
    im = Image.new('RGB', (w, h), base.PAPER)
    pen, small = ImageDraw.Draw(im), base.font(16)
    left, right, top, bottom = 64, w-20, 64, h-62
    px = lambda v: left+(v-xr[0])/(xr[1]-xr[0])*(right-left)
    py = lambda v: bottom-(v-yr[0])/(yr[1]-yr[0])*(bottom-top)
    pen.text((left, 8), title, fill=base.INK, font=base.font(20, 'Medium'))
    for v, t in yt:
        pen.line([(left, py(v)), (right, py(v))], fill=(38, 44, 56), width=1)
        pen.text((left-8, py(v)), t, fill=base.MUTED, font=small, anchor='rm')
    for v, t in xt:
        pen.text((px(v), bottom+8), t, fill=base.MUTED, font=small, anchor='ma')
    pen.text((right, h-18), unit, fill=base.MUTED, font=small, anchor='rm')
    for v, t in marks:
        pen.line([(px(v), top), (px(v), bottom)], fill=(84, 94, 112), width=1)
        pen.text((px(v)-5, top+2), t, fill=base.MUTED, font=small, anchor='ra')
    big = Image.new('RGB', (w*2, h*2), base.PAPER)
    big.paste(im.resize(big.size, Image.LANCZOS))
    pen2 = ImageDraw.Draw(big)
    for _, color, xs, ys in series:
        pts = [(2*px(a), 2*py(min(max(b, yr[0]), yr[1]))) for a, b in zip(xs, ys) if np.isfinite(b)]
        pen2.line(pts, fill=color, width=4, joint='curve')
    im = big.resize((w, h), Image.LANCZOS)
    pen, x = ImageDraw.Draw(im), left
    for name, color, *_ in series:
        pen.line([(x, 48), (x+22, 48)], fill=color, width=3)
        pen.text((x+28, 48), name, fill=base.INK, font=small, anchor='lm')
        x += 50+pen.textlength(name, font=small)
    return im


def curvature_sheet(out, forms, lines):
    page = Image.new('RGB', (1500, 1930), base.PAPER)
    pen = ImageDraw.Draw(page)
    pen.text((24, 20), 'Curvatura y perfiles del capó', fill=base.INK, font=base.font(30, 'SemiBold'))
    pen.text((24, 62), 'Rejilla de 5 mm sobre la piel evaluada, media de 25 mm. Mapas: medio capó izquierdo en planta, morro arriba. Azul convexo, gris plano, rojo cóncavo.',
             fill=base.MUTED, font=base.font(17))
    for i, (s, f) in enumerate(forms.items()):
        x = 24+i*486
        pen.text((x, 96), NAMES[s], fill=base.INK, font=base.font(20, 'Medium'))
        for j, (key, limit, label) in enumerate((('zxx', 3, 'Curvatura transversal · ±3 1/m'), ('zyy', 2, 'Curvatura longitudinal · ±2 1/m'))):
            im = plan(f[key], f, limit, 280)
            y = 154+j*400
            pen.text((x, y-26), label, fill=base.MUTED, font=base.font(16))
            page.paste(im, (x, y))
    size, top = (714, 470), 960
    xt = [(v, f'{v:.1f}'.replace('.', ',')) for v in (-1.8, -1.6, -1.4, -1.2, -1.0)]
    page.paste(chart([(NAMES[s].split(' ·')[0], COLORS[s], l[:, 0], l[:, 2]) for s, l in lines.items()], size, (-1.88, -.96), (0, 11), xt,
                     [(v, str(v)) for v in (0, 2, 4, 6, 8, 10)], 'Fuerza de la cresta a lo largo del capó (1/m)', 'y en metros · morro a la izquierda'), (24, top))
    axis = []
    for s, f in forms.items():
        m = (f['y'] >= -1.88) & (f['y'] <= -.86)
        axis.append((NAMES[s].split(' ·')[0], COLORS[s], f['y'][m], f['zyy'][m, int(round(.6/STEP))]))
    page.paste(chart(axis, size, (-1.88, -.86), (-3, 8), xt, [(v, str(v)) for v in (-2, 0, 2, 4, 6, 8)], 'Curvatura longitudinal en x = 0,60 m (1/m)',
                     'y en metros · parabrisas a la derecha'), (762, top))
    for i, at in enumerate((-1.5, -1.1)):
        rows = []
        for s, f in forms.items():
            k = int(np.argmin(np.abs(f['y']-at)))
            m = f['x'] <= .80
            rows.append((NAMES[s].split(' ·')[0], COLORS[s], f['x'][m], 1000*f['z'][k, m]))
        low, high = (880, 960) if i == 0 else (900, 1020)
        page.paste(chart(rows, size, (0, .8), (low, high), [(v, f'{v:.1f}'.replace('.', ',')) for v in (0, .2, .4, .6, .8)], [(v, str(v)) for v in range(low, high+1, 20)],
                         f'Sección transversal en y = {str(at).replace(".", ",")} m · altura en mm', 'x en metros · eje a la izquierda'), (24+i*738, top+486))
    page.save(out)
    return out.name


def sheets(folder, zones, forms, lines, subjects):
    out = folder/'sheets'
    out.mkdir(exist_ok=True)
    made, names = [], [NAMES[s] for s in subjects]
    get = lambda pattern: [picture(folder, pattern.format(s)) for s in subjects]
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')
    note = 'Luz B3 congelada, mismas cámaras, materiales y exposición. Solo cambia la geometría.'

    def put(name, title, text, columns, rows, width):
        made.append(base.sheet(out/f'{name}.png', title, text, columns, [r for r in rows], width))

    def row(shot, keys=('car',), pad=.02, ratio=16/9, mode='frozen', subset=subjects):
        box = around(zones, shot, keys, pad, ratio)
        return [crop(picture(folder, f'{mode}-{s}-{shot}'), box) for s in subset]
    view = reference.crop((90, 20, 1470, 660))
    made.append(past.grid(out/'hood-comparison-reference.png', 'Referencia, v020 y candidatos', 'La referencia usa otra cámara, otro entorno, otra pintura y la firma encendida. '+note,
                          [('Referencia aprobada', view)]+list(zip(names, row('concept', ratio=view.width/view.height))), 2, 1060))
    wide = lambda shots, keys=('car',), pad=.02, ratio=16/9: [(t, row(s, keys, pad, ratio)) for t, s in shots]
    put('hood-comparison-desktop', 'B3 en escritorio', note, names, wide([('01 escritorio', '01-desktop'), ('02 escritorio', '02-desktop'), ('07 escritorio', '07-desktop')]), 880)
    put('hood-comparison-mobile', 'B3 en móvil', note, names, wide([('01 móvil', '01-mobile'), ('02 móvil', '02-mobile'), ('07 móvil', '07-mobile')], ratio=1.5), 880)
    close = ('hood',)
    put('hood-s1-before-after', 'Gancho S1 junto al parabrisas', note, names, wide([('Concepto', 'concept'), ('Detalle frontal', 'front-detail'), ('01 móvil', '01-mobile')], close, .01, 2.1), 880)
    put('hood-comparison-ribs', 'Nervaduras', note, names, wide([('Vista elevada', 'hood-high'), ('02 escritorio', '02-desktop')], close, .015, 1.9), 880)
    put('hood-comparison-cowl', 'Base del parabrisas', note, names, [('Detalle', get('frozen-{}-cowl'))]+wide([('Concepto', 'concept')], close, .01, 2.1), 880)
    put('hood-zebra', 'Cebra horizontal y vertical', 'Superficie cromada y entorno de 18 franjas. Franjas suaves y paralelas: reflejo limpio.', names,
        [(f'{t} · {k}', get(f'zebra-{o}-{{}}-{c}')) for t, o in (('Horizontal', 'horizontal'), ('Vertical', 'vertical')) for k, c in (('vista elevada', 'e21_hood_high'), ('detalle', 'e21_cowl'))], 880)
    put('hood-raking-light', 'Luz rasante, neutra y especular', 'Sin B3. Superficie gris mate en las tres primeras filas y especular de rugosidad 0,08 en las dos últimas.', names,
        [('Rasante lateral · vista elevada', get('grazing-{}-e21_hood_high')), ('Rasante lateral · detalle', get('grazing-{}-e21_cowl')), ('Difusa · vista elevada', get('neutral-{}-e21_hood_high')),
         ('Tira longitudinal · vista elevada', get('gloss-{}-e21_hood_high')), ('Tira longitudinal · detalle frontal', get('gloss-{}-e1_front_detail'))], 880)
    made.append(curvature_sheet(out/'hood-curvature-profiles.png', forms, lines))
    both = subjects[1:]
    rows = []
    for title, shot, ratio in (('Concepto', 'concept', 16/9), ('01 escritorio', '01-desktop', 16/9), ('01 móvil', '01-mobile', 1.5), ('Detalle frontal', 'front-detail', 16/9)):
        rows.append((title, [im for s in both for im in (row(shot, ratio=ratio, subset=[s])+row(shot, ratio=ratio, mode='recalculated', subset=[s]))]))
    put('hood-frozen-vs-recalculated', 'Luz congelada y recalculada', 'Recalculada: el sistema original de B3 vuelve a trazar los seis rayos sobre cada candidato.',
        [f'{s.upper()} · {k}' for s in both for k in ('congelada', 'recalculada')], rows, 700)
    frames = lambda track, picks: [(f'{NAMES[s].split(" ·")[0]}', [picture(folder, f'motion-{track}-{s}-{i:02d}') for i in picks]) for s in subjects]
    picks = {'across': (1, 3, 5, 7, 9), 'along': (3, 4, 5, 6, 7)}
    for track, title in (('across', 'Tira longitudinal que cruza el capó'), ('along', 'Tira transversal que avanza hacia el parabrisas')):
        put(f'hood-motion-{track}', title, 'Mismo recorrido y misma cámara. Superficie negra de rugosidad 0,08. Diagnóstico local.', [f'Fotograma {i+1} de 12' for i in picks[track]], frames(track, picks[track]), 560)
    put('hood-regression-check', 'Comprobación de regresiones', note+' Debajo, diferencia con v020 amplificada 4×.', names,
        [('Concepto', get('frozen-{}-concept')), ('Diferencia', [difference(folder, s, 'concept') for s in subjects]), ('01 escritorio', get('frozen-{}-01-desktop')), ('Diferencia', [difference(folder, s, '01-desktop') for s in subjects])], 880)
    return made


def difference(folder, subject, shot):
    a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.int16) for s in ('v020', subject))
    return Image.fromarray(np.clip(np.abs(a-b)*4, 0, 255).astype(np.uint8))


def build(folder, diagnosis=None):
    folder = Path(folder)
    take = json.loads((folder/'take.json').read_text())
    subjects, shots = take['subjects'], json.loads((folder/'config/common.json').read_text())['shots']
    lock = json.loads((folder/'frozen.json').read_text())
    result, forms, lines, zones, reference = dict(schemaVersion=1, phase=take['phase'], take=take['take'], subjects={}), {}, {}, {}, None
    for s in subjects:
        mesh = json.loads((folder/f'job-mesh-{s}.json').read_text())
        geo, forms[s], lines[s] = geometry(folder, s, reference)
        reference = reference or forms[s]
        seen, zones[s] = views(folder, s, shots)
        result['subjects'][s] = dict(geometry=geo, images=seen, triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles'], hood=mesh['hoodTriangles']),
                                     bounds=mesh['bounds'], anchor=mesh['anchor'], state=mesh['state'])
        job = json.loads((folder/f'job-frozen-{s}.json').read_text())
        result['subjects'][s]['frozen'] = dict(snapshotSha256=job['snapshotSha256'], equalToLock=job['equalToLock'])
    first = np.load(folder/'cloud-v020.npz')
    for s in subjects[1:]:
        other = np.load(folder/f'cloud-{s}.npz')
        moved = {}
        for k in first:
            if k.startswith('cut_') or k in ('body_shell', 'skin_reference'):
                continue
            moved[k] = None if first[k].shape != other[k].shape else round(1000*float(np.linalg.norm(first[k]-other[k], axis=1).max()), 2)
        result['subjects'][s]['otherPiecesMovedMm'] = {k: v for k, v in moved.items() if v is None or v >= .01}
        result['subjects'][s]['outsideHood'] = outside(folder, s, shots, zones)
        lights = {r['name']: r for r in json.loads((folder/f'job-recalculated-{s}.json').read_text())['lights']}
        shift = {}
        for r in lock['lights']:
            if r.get('ray'):
                n = lights[r['name']]
                shift[r['name']] = dict(movedMm=round(1000*float(np.linalg.norm(np.subtract(r['position'], n['position']))), 1),
                                        turnedDeg=round(float(np.abs(np.subtract(r['rotationDeg'], n['rotationDeg'])).max()), 2), hits=n['ray']['object'])
        result['subjects'][s]['recalculatedLights'] = shift
    # Control: v020 con la luz reconstruida frente al PNG histórico de la toma final de E.1.1.
    old = folder.parents[2]/'lighting-refinement/v020/take-16'
    if take['quality'] == 'review':
        result['historicalControl'] = {}
        for shot in shots:
            if (old/f'b3-{shot}.png').is_file():
                a, b = (np.asarray(Image.open(p).convert('RGB'), np.int16) for p in (old/f'b3-{shot}.png', folder/f'frozen-v020-{shot}.png'))
                d = np.abs(a-b)
                result['historicalControl'][shot] = dict(meanAbsolute=round(float(d.mean()), 4), max=int(d.max()), identical=bool(not d.any()))
    if diagnosis:
        result['diagnosis'] = json.loads((Path(diagnosis)/'diagnosis.json').read_text())['metrics']
    result['sheets'] = sheets(folder, zones, forms, lines, subjects)
    result['reportSha256'] = past.sha(Path(__file__))
    (folder/'metrics.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return result


def gallery(folder):
    from previews import encode as webp
    folder = Path(folder)
    take, metrics = (json.loads((folder/k).read_text()) for k in ('take.json', 'metrics.json'))
    if take['status'] != 'complete':
        raise ValueError('Solo una toma completa alimenta la galería')
    out = ASSET/'previews/hood-refinement'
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
                         quality=quality, rmsError=round(error, 3), source=source.name, sourceSha256=past.sha(source)))
    for name in metrics['sheets']:
        put(folder/'sheets'/name, name.replace('.png', '.webp'), 'sheet', 1900 if 'zebra' in name else 2700)
    for s in take['subjects']:
        for shot in ('concept', '01-mobile'):
            put(folder/f'frozen-{s}-{shot}.png', f'{s}-{shot}.webp', 'render', 1920)
    manifest = dict(schemaVersion=1, phase=take['phase'], take=take['take'], set=take['set'], masters=take['masters'], commit=take['commit'], scripts=take['scripts'],
                    reportSha256=past.sha(Path(__file__)), status='Pendiente de decisión del propietario', images=rows, totalBytes=sum(r['bytes'] for r in rows))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


if __name__ == '__main__':
    if sys.argv[-1] == 'gallery':
        done = gallery(sys.argv[1])
        print(len(done['images']), 'imágenes', done['totalBytes'], 'bytes')
    else:
        done = build(*sys.argv[1:3])
        print(json.dumps({k: v for k, v in done.items() if k != 'subjects'}, ensure_ascii=False)[:1500])
