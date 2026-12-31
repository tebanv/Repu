"""Métricas y láminas de E.2.1-C.2. Python del sistema, sin ejecutar Blender.

    fender_report.py <toma> [<diagnóstico>]           metrics.json, sheets/ y videos/
    fender_report.py <toma> <diagnóstico> gallery     previews/fender-refinement en Git
    fender_report.py <toma> <maestro> consolidated    añade a esa galería el maestro aprobado

Todo se mide sobre la aleta izquierda, entre el parachoques y la junta de la puerta, en (y, z) de la
carrocería. «Pliegues»: cuántas veces cambia de sentido la inclinación de una sección vertical; una
chapa convexa tiene cero. «Ramas»: trazos de luz separados que cruza una columna de imagen con la
tira estrecha; un reflejo que se dobla sobre sí mismo tiene dos o tres. «Regiones»: manchas de luz
seguidas de un fotograma al siguiente en coordenadas de superficie, sin el movimiento de cámara.
Curvatura: rejilla de 5 mm y media de 25 mm. No acredita G2 ni Clase A.
"""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
import bumper_report as bumper
import flank_report as flank
import hood_report as hood
import lighting_report as base
import refinement_report as past

BASE = 'v023'
NAMES = {'v023': 'v023', 'f1': 'F1 · Precision Continuity', 'f2': 'F2 · Sculpted Flow', 'f3': 'F3 · Architectural Tension'}
COLORS = {'v023': (213, 81, 129), 'f1': (0, 131, 0), 'f2': (57, 135, 229), 'f3': (201, 133, 0)}
AXLE, WHEEL, OPENING, STEP = -1.23, .3425, .3775, .005
STATIONS = (-1.50, -1.40, -1.30, -1.23, -1.15, -1.05, -.95, -.88)
CELL, YS, ZS = .015, (-1.66, -.79), (.42, .90)
TRACKS = {'sweep-horizontal': 'Barrido horizontal', 'sweep-vertical': 'Barrido vertical', 'travel-arc-landscape': 'Arco horizontal', 'travel-arc-portrait': 'Arco vertical',
          'travel-approach': 'Aproximación al anclaje', 'travel-near': 'Recorrido próximo a la aleta'}
SINGLES = ('concept', 'quarter', 'fender', '01-desktop', '01-mobile')
picture, smooth = bumper.picture, bumper.smooth


# ---------------------------------------------------------------- Geometría

def form(folder, s):
    """Rejilla lateral recortada a la aleta, con pendientes y curvaturas."""
    d = np.load(folder/f'flank-{s}.npz')
    keep = d['y'] < -.60
    y, z, x = d['y'][keep], d['z'], d['x'][:, keep]
    f = smooth(x)
    dy, dz = np.gradient(f, STEP, axis=1), np.gradient(f, STEP, axis=0)
    gy, gz = np.meshgrid(y, z)
    far = np.hypot(gy-AXLE, np.maximum(0, gz-WHEEL))
    # Bajo el eje el hueco sigue vertical.
    skin = np.where(gz > WHEEL, far, np.abs(gy-AXLE)) > OPENING
    return dict(y=y, z=z, x=x, normal=d['normal'][:, keep], gy=gy, gz=gz, skin=skin & np.isfinite(x), slope=-np.degrees(np.arctan(dz)), along=np.degrees(np.arctan(dy)),
                rise=np.gradient(dz, STEP, axis=0)/(1+dz**2)**1.5, run=np.gradient(dy, STEP, axis=1)/(1+dy**2)**1.5, seam=d['seam_front'])


def folds(f, y):
    """Cambios de sentido de la inclinación entre el hombro y el paso, de más de 1°."""
    j = int(np.argmin(np.abs(f['y']-y)))
    m = f['skin'][:, j] & (f['z'] > .50) & (f['z'] < (.835 if y < -1.35 else .855))
    line, turns, last, way = f['slope'][m, j][::-1], 0, None, 0
    for v in line:
        if last is None:
            last = v
        elif abs(v-last) > 1:
            new = np.sign(v-last)
            turns += way != 0 and new != way
            way, last = new, v
        elif way and np.sign(v-last) == way:
            last = v
    return int(turns), line


def geometry(f, ref, spec=None):
    y, z = f['gy'], f['gz']
    zone = f['skin'] & (y > -1.58) & (y < -.84) & (z > .50) & (z < .84)
    rows = {}
    for q in STATIONS:
        n, line = folds(f, q)
        rows[f'y{round(1000*q)}'] = dict(folds=n, slopeDeg=[round(float(np.min(line)), 1), round(float(np.max(line)), 1)])
    jump = np.hypot(np.gradient(f['rise'], STEP, axis=0), np.gradient(f['run'], STEP, axis=1))
    back = f['skin'] & (y > -1.08) & (y < -.82) & (z > .62) & (z < .84)
    out = dict(sections=rows, foldsTotal=sum(r['folds'] for r in rows.values()), curvatureP99PerM=dict(vertical=round(float(np.percentile(np.abs(f['rise'][zone]), 99)), 2),
               longitudinal=round(float(np.percentile(np.abs(f['run'][zone]), 99)), 2)), curvatureJumpP99=round(float(np.percentile(jump[zone], 99))),
               towardsDoor=dict(maxAngleDeg=round(float(np.abs(f['along'][back]).max()), 1), curvatureP99PerM=round(float(np.percentile(np.abs(f['run'][back]), 99)), 2)),
               concavePct=round(100*float((f['rise'][zone] > .15).mean()), 1))
    # Borde del paso: avance de la chapa a 8 mm del corte, por ángulo, y vuelo sobre el flanco del neumático.
    turn = np.radians(np.arange(5, 176, 5))
    ey, ez = AXLE-(OPENING+.008)*np.cos(turn), WHEEL+(OPENING+.008)*np.sin(turn)
    i, j = np.round((ez-f['z'][0])/STEP).astype(int), np.round((ey-f['y'][0])/STEP).astype(int)
    edge = 1000*f['x'][i, j]
    out['arch'] = dict(radialGapMm=round(1000*(OPENING-WHEEL), 1), overTireMm=[round(float(edge.min()-887.5), 1), round(float(edge.max()-887.5), 1)],
                       edgeStepMaxMm=round(float(np.abs(np.diff(edge)).max()), 2), edgeCrownMm=round(float(edge[len(edge)//2]), 1))
    if ref is not None:
        d = 1000*(f['x']-ref['x'])
        turned = np.degrees(np.arccos(np.clip((f['normal']*ref['normal']).sum(-1), -1, 1)))
        m = f['skin'] & (y < -.79) & (z > .40) & (z < .90)
        out['change'] = dict(minMm=round(float(d[m].min()), 2), maxMm=round(float(d[m].max()), 2), meanAbsMm=round(float(np.abs(d[m]).mean()), 2), p95AbsMm=round(float(np.percentile(np.abs(d[m]), 95)), 2),
                             normalMaxDeg=round(float(np.nanmax(turned[m])), 1), normalP95Deg=round(float(np.nanpercentile(turned[m], 95)), 1), areaOver1mmCm2=round(float((np.abs(d[m]) > 1).sum())*.25))
    return out


def guards(folder, s):
    """Lo que no debe moverse. Piel sin huecos: misma topología, vértice a vértice. Piezas: evaluadas."""
    a, b = np.load(folder/f'cloud-{BASE}.npz'), np.load(folder/f'cloud-{s}.npz')
    p, q = a['skin_reference'].astype(float), b['skin_reference'].astype(float)
    d = 1000*np.linalg.norm(p-q, axis=1)
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    where = dict(capoH2=(x < .70) & (z > .78) & (y < -.86), hombro=(z > .875) & (y < -.80), puertaD2=y > -.80, talonera=(z < .36) & (y > -1.64), parachoquesP2=y < -1.64, trasera=y > 1.0)
    moved = np.nonzero(d > .05)[0]
    zones = {k: dict(maxMm=round(float(d[m].max()), 4), p99Mm=round(float(np.percentile(d[m], 99)), 4)) for k, m in where.items()}
    pieces, equal = {}, 0
    for k in sorted(set(a.files) & set(b.files)):
        if k in ('body_shell', 'skin_reference'):
            continue
        u, v = a[k].astype(float), b[k].astype(float)
        if u.shape == v.shape and not np.any(u != v):
            equal += 1
            continue
        # El recorte puede numerar los vértices en otro orden: distancia al más cercano.
        gap = dict(maxMm=round(1000*max(float(np.linalg.norm(v-q, axis=1).min()) for q in u), 4), vertices=[len(u), len(v)])
        if gap['maxMm'] > 0:
            pieces[k] = gap
        else:
            equal += 1
    u, v = (np.load(folder/f'grid-{k}.npz') for k in (BASE, s))
    panel = hood.inside(u['x'], u['y']) & np.isfinite(u['z']-v['z'])
    tilt = np.degrees(np.arccos(np.clip((u['normal']*v['normal']).sum(-1), -1, 1)))
    return dict(skin=zones, movedBox=dict(y=[round(float(y[moved].min()), 3), round(float(y[moved].max()), 3)], z=[round(float(z[moved].min()), 3), round(float(z[moved].max()), 3)], x=round(float(x[moved].min()), 3)),
                pieces=dict(equal=equal, changed=pieces, missing=sorted(set(a.files) ^ set(b.files))), hoodNormalMaxDeg=round(float(np.nanmax(tilt[panel])), 4))


# ---------------------------------------------------------------- Imagen

def masks(folder, slug, job):
    z = past.regions(folder, slug, job)
    p, part = z['position'], np.load(folder/f'region-{slug}.npz')['part']
    z['fender'] = z['paint'] & (p[..., 0] > .60) & (p[..., 1] > -1.62) & (p[..., 1] < -.815) & (p[..., 2] > .42) & (p[..., 2] < .885)
    shell = part == job['objects'].index('body_shell')+1
    z['gap'] = shell & ~z['paint'] & (p[..., 0] > .55) & (np.hypot(p[..., 1]-AXLE, p[..., 2]-WHEEL) < OPENING+.02)
    return z


def light(rgb, z):
    """Reflejo en la aleta: nivel, manchas brillantes separadas y anillos oscuros."""
    m = z['fender']
    if m.sum() < 60:
        return None
    v = past.luma(rgb)
    top, low = np.percentile(v[m], (98, 10))
    bright = [c for c in flank.components(np.where(m, v, 0) >= max(low+.5*(top-low), low+6)) if len(c) > .004*m.sum()]
    out = dict(mean=round(float(v[m].mean()), 1), p10=round(float(low), 1), p98=round(float(top), 1), brightRegions=len(bright), nearBlackPct=round(100*float((v[m] <= 5).mean()), 1))
    ring = flank.rings(rgb, z['position'], m)
    if ring:
        out['rings'] = ring['count']
    return out


def branches(folder, s, cam, z):
    """Trazos de la tira estrecha por columna de imagen dentro de la aleta."""
    rgb = np.asarray(picture(folder, f'gloss-narrow-{s}-{cam}'))
    m = np.asarray(Image.fromarray((z['fender']*255).astype(np.uint8)).resize(rgb.shape[1::-1], Image.NEAREST)) > 0
    v = np.where(m, past.luma(rgb), 0)
    lit = v > 70
    starts = (lit[1:] & ~lit[:-1]).sum(axis=0)
    used = starts[starts > 0]
    return dict(columnsLit=int(len(used)), mean=round(float(used.mean()), 2) if len(used) else 0, foldedPct=round(100*float((used > 1).mean())) if len(used) else 0, worst=int(used.max()) if len(used) else 0,
                pieces=sum(len(c) > 25 for c in flank.components(lit)))


def mobile(folder, s, zones):
    """Simulación de pantalla a 360, 390 y 430 px: cocientes de luminancia entre zonas vecinas."""
    out = {}
    for shot in ('01-mobile', '02-mobile', '07-mobile'):
        im, z = picture(folder, f'frozen-{s}-{shot}'), zones[shot]
        for width in (360, 390, 430):
            size = width, round(im.height*width/im.width)
            own = {k: np.asarray(Image.fromarray((z[k]*255).astype(np.uint8)).resize(size, Image.BOX)) > 127 for k in ('car', 'fender', 'tires', 'hood', 'doors', 'front')}
            rows, upper = np.nonzero(own['car'].any(axis=1))[0], np.zeros_like(own['car'])
            upper[:rows.min()+int(np.ptp(rows)*.6)] = True
            pairs = dict(silhouette=(own['car'] & ~base.shrink(own['car'], 2) & upper, base.grow(own['car'], 2) & ~own['car'] & upper), fenderTire=(own['fender'], own['tires']),
                         hoodFender=(own['hood'], own['fender']), fenderDoor=(own['fender'], own['doors']))
            small, row = im.resize(size, Image.LANCZOS), dict(fenderPixels=int(own['fender'].sum()))
            for name, view in (('original', small), ('dim', past.dim(small)), ('ambient', past.veil(small))):
                rgb = np.asarray(view)
                row[name] = {k: past.weber(rgb, a, b) for k, (a, b) in pairs.items() if a.sum() >= 4 and b.sum() >= 4}
                f = past.luma(rgb)[own['fender']]
                row[name]['fenderRange'] = round(float(np.ptp(np.percentile(f, (5, 95)))), 1) if len(f) > 20 else None
            out.setdefault(shot, {})[str(width)] = row
    return out


def outside(folder, s, shots, zones):
    """Diferencia media de luma con v023 por región, con luz congelada. Fuera de la aleta solo cabe rebote."""
    out = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d, za, zb = np.abs(a-b).mean(axis=2), zones[BASE][shot], zones[s][shot]
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('fender', 'hood', 'doors', 'optics', 'signature', 'bridge', 'front', 'roof', 'floor'):
            m = za[key] & zb[key]
            row[key] = round(float(d[m].mean()), 2) if m.sum() >= 30 else None
        out[shot] = row
    return out


# ---------------------------------------------------------------- Movimiento

def frame(args):
    path, mask, own = args
    image, data = Image.open(path).convert('RGB'), np.load(mask)
    shell = data['shell'] if 'shell' in data else (data['part'] == own['shell']) & (data['material'] == own['paint'])
    p = data['position'].astype(np.float32)
    if shell.shape != (image.height, image.width):
        pick = lambda a: np.asarray(Image.fromarray(a).resize(image.size, Image.NEAREST))
        p, shell = np.stack([pick(p[..., i]) for i in range(3)], -1), pick(shell.astype(np.uint8)) > 0
    zone = shell & (p[..., 0] > .60) & (p[..., 1] > YS[0]) & (p[..., 1] < YS[1]) & (p[..., 2] > ZS[0]) & (p[..., 2] < ZS[1])
    if zone.sum() < 300:
        return None
    v = past.luma(np.asarray(image))[zone]
    n, m = round((ZS[1]-ZS[0])/CELL), round((YS[1]-YS[0])/CELL)
    i, j = np.clip(((p[..., 1][zone]-YS[0])/CELL).astype(int), 0, m-1), np.clip(((p[..., 2][zone]-ZS[0])/CELL).astype(int), 0, n-1)
    total, count = np.zeros((n, m)), np.zeros((n, m))
    np.add.at(total, (j, i), v)
    np.add.at(count, (j, i), 1)
    f = np.where(count > 0, total/np.maximum(count, 1), np.nan)
    top, blobs = float(np.nanpercentile(f, 99)), []
    for cells in flank.components(np.nan_to_num(f) >= max(18, .5*top)):
        if len(cells) >= 5:
            a, b = cells.T
            w = f[a, b]
            blobs.append(dict(s=float((w*(b*CELL+YS[0])).sum()/w.sum()), z=float((w*(a*CELL+ZS[0])).sum()/w.sum()), cm2=float(len(cells)*2.25), luma=float(w.mean())))
    blobs.sort(key=lambda r: -r['cm2']*r['luma'])
    return dict(p99=top, p05=float(np.nanpercentile(f, 5)), cells=int(np.isfinite(f).sum()), blobs=blobs[:12])


def sequences(folder, subjects, spec):
    jobs = []
    for s in subjects:
        job = json.loads((folder/f'job-regions-{s}.json').read_text())
        own = dict(shell=job['objects'].index('body_shell')+1, paint=job['materials'].index('mat_e1_body_paint')+1)
        for t in spec['sweeps']['tracks']:
            jobs += [((s, 'sweep-'+t), (folder/f'sweep-{t}-{s}-{i:02d}.png', folder/f'region-{s}-fender.npz', own)) for i in range(spec['sweeps']['frames'])]
        for t, item in spec['travel']['paths'].items():
            jobs += [((s, 'travel-'+t), (folder/f'travel-{t}-{s}-{i:02d}.png', folder/f'mask-{t}-{s}-{i:02d}.npz', own)) for i in range(item['frames'])]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(frame, [j[1] for j in jobs], chunksize=4))
    raw, out = {}, {}
    for (key, _), r in zip(jobs, rows):
        raw.setdefault(key, []).append(r)
    for (s, track), frames in raw.items():
        frames = [f for f in frames if f]
        out.setdefault(s, {})[track] = bumper.follow(frames, .12) if frames else None
    return out


def ablation(folder, cases, shots):
    folder, out = Path(folder), {}
    for case, (_, optics) in cases.items():
        job = json.loads((folder/f'job-regions-{case}.json').read_text())
        zones = {k: masks(folder, f'{case}-{k}', job) for k in shots}
        for optic in optics:
            out.setdefault(case, {})[optic] = {k: light(np.asarray(picture(folder, f'{case}--{optic}-{k}')), zones[k]) for k in shots}
    return out


# ---------------------------------------------------------------- Láminas

def sheets(folder, zones, forms, seq, subjects, spec, diagnosis, result):
    out = folder/'sheets'
    out.mkdir(exist_ok=True)
    made, names = [], [NAMES[s] for s in subjects]
    note = 'B3 congelada, mismas cámaras, materiales y exposición. Solo cambia la aleta.'
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')

    def put(name, title, text, rows, width=600, columns=names):
        base.sheet(out/f'{name}.png', title, text, columns, rows, width)
        made.append(f'{name}.png')

    def row(pattern, box=None, lift=1.0, subset=subjects):
        # La luz congelada se resolvió sobre v023: para él, recalcular da lo mismo.
        rows = [picture(folder, (pattern.replace('recalculated', 'frozen') if s == BASE else pattern).format(s)) for s in subset]
        rows = [hood.crop(im, box) if box else im for im in rows]
        return [im.point(lambda p: min(255, int(p*lift))) for im in rows] if lift != 1 else rows

    def frame_of(shot, keys=('car',), pad=.02, ratio=16/9):
        return hood.around(zones, shot, keys, pad, ratio)
    def tag(im, text):
        im = im.copy()
        pen, face = ImageDraw.Draw(im), base.font(max(16, round(im.width/26)), 'Medium')
        box = pen.textbbox((0, 0), text, font=face)
        pen.rectangle((0, 0, box[2]+24, box[3]+16), fill=base.PAPER)
        pen.text((12, 6), text, fill=base.INK, font=face)
        return im
    near = frame_of('fender', ('fender', 'tires'), .01)
    put('comparison-reference', 'Aleta delantera frente a la referencia', note+' La referencia usa otra cámara y otra luz: se compara la forma, no el encuadre.',
        [('Referencia aprobada, no es ninguna de las cuatro versiones', [tag(reference.crop(b), t) for b, t in (((90, 20, 1470, 660), 'Referencia · conjunto'), ((560, 230, 1016, 487), 'Referencia · aleta'))]),
         ('3/4 delantero', row('frozen-{}-quarter')), ('Cámara conceptual', row('frozen-{}-concept', frame_of('concept'))), ('Aleta', row('frozen-{}-fender', near)),
         ('Aleta con luz recalculada (v023: la congelada)', row('recalculated-{}-fender', near)), ('Aleta con luz alternativa B1', row('secondary-{}-fender', near))])
    put('comparison-clay', 'Arcilla neutra', 'Misma pintura mate y misma lámpara en las cuatro.', [('3/4 delantero', row('neutral-{}-e21c_quarter')), ('Aleta', row('neutral-{}-e21d_fender')),
        ('Lateral de la rueda', row('neutral-{}-e21d_arch')), ('Perfil completo', row('neutral-{}-e21b_profile'))])
    put('comparison-desktop', 'Cámaras oficiales de escritorio', note, [(f'Cámara {k}', row('frozen-{}-'+f'{k}-desktop')) for k in ('01', '02', '07')])
    put('comparison-views', 'Vistas de contexto', note, [(t, row('frozen-{}-'+k)) for k, t in (('front', 'Frontal'), ('low', 'Baja'), ('hood-high', 'Elevada'), ('profile', 'Perfil izquierdo'), ('profile-right', 'Perfil derecho'),
        ('fender-right', 'Aleta derecha'), ('rear-quarter', '3/4 trasero'), ('rear', 'Trasera'), ('doors', 'Puertas'))], 480)
    put('comparison-mobile', 'Cámaras oficiales de móvil', note, [(f'Cámara {k}', row('frozen-{}-'+f'{k}-mobile')) for k in ('01', '02', '07')], 400)
    rows = []
    for shot in ('01-mobile', '07-mobile'):
        for width in (360, 390, 430):
            ims = [im.resize((width, round(im.height*width/im.width)), Image.LANCZOS) for im in row('frozen-{}-'+shot)]
            cut = frame_of(shot, ('car',), .02, None)
            for t, f in (('original', lambda i: i), ('brillo 35 %', past.dim), ('reflejo ambiental 3 %', past.veil)):
                if width == 390 or t == 'original':
                    rows.append((f'{shot} · {width} px · {t}', [hood.crop(f(im), cut) for im in ims]))
    put('comparison-mobile-reduced', 'Tamaño real de móvil', 'Simulación de pantalla sRGB ideal, no medición en dispositivo. Cada imagen se reduce a su ancho y se amplía aquí por igual.', rows, 430)
    put('detail-comparison', 'Detalles', note+' Las filas ×1,8 están aclaradas para ver la forma.', [('Aleta', row('frozen-{}-fender', near)), ('Aleta ×1,8', row('frozen-{}-fender', near, 1.8)), ('Lateral ×1,8', row('frozen-{}-arch', None, 1.8)),
        ('Labio del paso ×1,8', row('frozen-{}-lip', None, 1.8)), ('Junta con la puerta ×1,8', row('frozen-{}-seam', None, 1.8))])
    put('reflection-analysis', 'Reflejos de diagnóstico', 'Pintura negra brillante o espejo. La tira debería cruzar la aleta en un solo trazo.', [('Tira estrecha · lateral', row('gloss-narrow-{}-e21d_arch')), ('Tira estrecha · 3/4', row('gloss-narrow-{}-e21d_fender')),
        ('Rectángulo amplio · lateral', row('gloss-{}-e21d_arch')), ('Rectángulo amplio · 3/4', row('gloss-{}-e21d_fender')), ('Cebra vertical', row('zebra-vertical-{}-e21d_fender')), ('Cebra horizontal', row('zebra-horizontal-{}-e21d_fender')),
        ('Rasante longitudinal', row('grazing-side-{}-e21d_arch')), ('Rasante transversal', row('grazing-top-{}-e21d_arch')), ('Rasante diagonal', row('grazing-diagonal-{}-e21d_arch'))])

    # Mapas de superficie.
    cut = lambda f, k: np.where(f['skin'] & (f['gz'] > .40) & (f['gz'] < .92) & (f['gy'] < -.74), f[k], np.nan)[::-1]

    def tile(value, limit):
        rows, cols = np.nonzero(np.isfinite(value).any(axis=1))[0], np.nonzero(np.isfinite(value).any(axis=0))[0]
        im = hood.diverging(value[rows[0]:rows[-1]+1, cols[0]:cols[-1]+1], limit)
        return im.resize((600, round(im.height*600/im.width)), Image.BICUBIC)
    put('surface-diagnostics', 'Superficie de la aleta · alzado lateral, frente a la izquierda', 'Rejilla de 5 mm, media de 25 mm. Azul negativo, rojo positivo. No acredita G2 ni Clase A.',
        [('Inclinación vertical, ±20°: rojo mira al cielo', [tile(cut(forms[s], 'slope'), 20) for s in subjects]), ('Curvatura vertical, ±4 1/m: rojo es cóncavo', [tile(cut(forms[s], 'rise'), 4) for s in subjects]),
         ('Curvatura longitudinal, ±4 1/m: rojo es cóncavo', [tile(cut(forms[s], 'run'), 4) for s in subjects]), ('Giro longitudinal, ±12°', [tile(cut(forms[s], 'along'), 12) for s in subjects])])
    ref = forms[BASE]
    change = [tile(np.where(np.isfinite(cut(ref, 'x')), 1000*(cut(forms[s], 'x')-cut(ref, 'x')), np.nan), 10) for s in subjects[1:]]
    turned = []
    for s in subjects[1:]:
        a = np.degrees(np.arccos(np.clip((forms[s]['normal']*ref['normal']).sum(-1), -1, 1)))
        turned.append(tile(np.where(np.isfinite(cut(ref, 'x')), a[::-1], np.nan), 15))
    width, charts = 600, []
    for q, limits in ((-1.45, (820, 910)), (-1.23, (860, 910)), (-1.0, (870, 910))):
        series = []
        for s in subjects:
            f = forms[s]
            j = int(np.argmin(np.abs(f['y']-q)))
            m = f['skin'][:, j] & (f['z'] > .50) & (f['z'] < .87)
            series.append((s if s == BASE else s.upper(), COLORS[s], 1000*f['z'][m], 1000*f['x'][m, j]))
        lo, hi = 1000*float(min(k[2].min() for k in series))/1000, 870
        ticks = [v for v in range(500, 880, 50) if lo <= v <= hi]
        charts.append(hood.chart(series, (width, 420), (lo, hi+25), limits, [(v, str(v)) for v in ticks], [(v, str(v)) for v in range(limits[0], limits[1]+1, 10)], f'Sección y {round(1000*q)}: avance (mm) por altura', 'altura z, mm'))
    lines = []
    for shot in ('arch', 'quarter', 'front'):
        canvas = Image.new('RGB', zones[BASE][shot]['car'].shape[::-1], base.PAPER)
        px = np.asarray(canvas).copy()
        for s in subjects:
            m = zones[s][shot]['car']
            px[m & ~base.shrink(m, 2)] = COLORS[s]
        lines.append(Image.fromarray(px))
    put('geometry-differences', 'Diferencias con v023', 'Desplazamiento lateral y giro de normales medidos en la piel evaluada. Contornos superpuestos: si solo se ve un color, coinciden.',
        [('Desplazamiento, ±10 mm: rojo sale', change), ('Giro de la normal, hasta 15°', turned), ('Secciones verticales', charts), ('Siluetas superpuestas: lateral, 3/4 y frontal', lines)], 600, [NAMES[s] for s in subjects[1:]])

    def heat(s, shot):
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d = np.clip(np.abs(a-b).mean(axis=2)*8, 0, 255)
        g = np.asarray(picture(folder, f'frozen-{BASE}-{shot}').convert('L'), np.float32)*.6
        return Image.fromarray(np.stack([np.maximum(g, d), g, g], -1).astype(np.uint8))
    put('protected-regions', 'Regiones protegidas', 'En rojo, diferencia de imagen con v023 multiplicada por 8, con la misma luz. Fuera de la aleta solo debería haber rebote y ruido.',
        [(t, [heat(s, k) for s in subjects[1:]]) for k, t in (('quarter', '3/4 delantero'), ('fender', 'Aleta'), ('doors', 'Puertas'), ('hood-high', 'Capó'), ('rear-quarter', '3/4 trasero'))], 600, [NAMES[s] for s in subjects[1:]])

    rows = []
    for t, picks in (('sweep-horizontal', (14, 18, 22, 26)), ('sweep-vertical', (12, 18, 24, 29)), ('travel-near', (6, 14, 22, 30)), ('travel-arc-landscape', (2, 10, 18, 26))):
        rows += [(f'{TRACKS[t]} · fotograma {i:02d}', row(t+'-{}-'+f'{i:02d}', None, 1 if t.startswith('sweep') else 1.4)) for i in picks]
    put('temporal-stability', 'Estabilidad en movimiento', 'Fotogramas equivalentes. Los recorridos están aclarados ×1,4. Los vídeos completos están en el almacenamiento externo.', rows, 440)

    # Trayectorias auxiliares: planta y alzado.
    plots = []
    paths = json.loads((folder/f'job-paths-{BASE}.json').read_text())['lines']
    skin = np.load(folder/f'front-{BASE}.npz')
    for title, (h, v), (h0, h1), (v0, v1) in (('Alzado lateral: avance y altura', (1, 2), (-3.05, -1.85), (-.02, 1.0)), ('Alzado frontal: ancho y altura', (0, 2), (-.2, 1.0), (-.02, 1.0))):
        im = Image.new('RGB', (900, 780), base.PAPER)
        pen = ImageDraw.Draw(im)
        at = lambda a, b: (30+(a-h0)/(h1-h0)*840, 740-(b-v0)/(v1-v0)*680)
        if h == 1:
            for col in range(0, len(skin['x']), 14):
                m = np.isfinite(skin['y'][:, col])
                pen.line([at(a, b) for a, b in zip(skin['y'][m, col], skin['z'][m])], fill=(60, 68, 84), width=1)
        pen.line([at(h0, 0), at(h1, 0)], fill=(90, 98, 114), width=2)
        for name, line in paths.items():
            hit, tone = {c['segment'] for c in line['crossed']}, (235, 180, 70) if name == 'descent' else (90, 200, 215)
            for i, (a, b) in enumerate(zip(line['points'], line['points'][1:])):
                pen.line([at(a[h], a[v]), at(b[h], b[v])], fill=(240, 80, 70) if i in hit else tone, width=7 if i in hit else 3)
        pen.text((30, 12), title, fill=base.INK, font=base.font(22, 'Medium'))
        plots.append(im)
    put('magnetic-paths', 'Trayectorias auxiliares del origen magnético', 'Solo diagnóstico, no es el efecto final. Azul: líneas radiales de C.1. Ámbar: bajada técnica al suelo. Rojo: tramo que atraviesa la carrocería.', [('v023; las tres propuestas dan lo mismo', plots)], 900, ['', ''])
    if diagnosis:
        d, spec2 = Path(diagnosis), [('control', 'Control'), ('geometric-normals', 'Sin normales personalizadas'), ('smooth-paint', 'Pintura lisa 0,15'), ('rough-paint', 'Pintura mate 0,60')]
        def shot(case, optic, text, lift=1.8):
            return tag(hood.crop(picture(d, f'{case}--{optic}-fender'), near).point(lambda p: min(255, int(p*lift))), text)
        lamps = [k for k in json.loads((d/'diagnosis.json').read_text())['optics'] if k.startswith('only-')]
        put('diagnosis-isolation', 'Origen del gancho de luz en v023', 'Un solo factor cambia cada vez. Imágenes aclaradas ×1,8.',
            [('Material y normales', [shot('v023', k, t) for k, t in spec2]), ('Relieve del paso', [shot('v023', 'control', 'v023'), shot('v023-soft-relief', 'control', 'Relieve suavizado'), shot('v023-no-relief', 'control', 'Sin relieve'), shot('f1', 'control', 'F1')]),
             ('Una sola fuente', [shot('v023', k, k.replace('only-', 'Solo b3_'), 2.4) for k in lamps[:4]])], 600, ['', '', '', ''])
    return made


def videos(folder, subjects, spec):
    target = folder/'videos'
    target.mkdir(exist_ok=True)

    def one(track):
        inputs = [x for s in subjects for x in ('-framerate', '12', '-i', str(folder/f'{track}-{s}-%02d.png'))]
        crop = 'crop=iw:ih*0.30:0:ih*0.35,' if track.endswith('portrait') else ''
        chain = ''.join(f'[{i}:v]{crop}scale=960:-2[v{i}];' for i in range(4))+'[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0'
        path = target/f'{track}.webm'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', chain, '-an', '-c:v', 'libvpx-vp9', '-crf', '32', '-b:v', '0', '-row-mt', '1', str(path)], check=True)
        return track, dict(file=f'videos/{path.name}', bytes=path.stat().st_size, order=subjects)
    with ThreadPoolExecutor(3) as pool:
        return dict(pool.map(one, TRACKS))


# ---------------------------------------------------------------- Entrega

def subject_metrics(args):
    folder, s, shots, spec = args
    load = lambda k: json.loads((folder/f'job-{k}-{s}.json').read_text())
    job, mesh, anchor, paths, frozen = (load(k) for k in ('regions', 'mesh', 'anchor', 'paths', 'frozen'))
    zones = {k: masks(folder, f'{s}-{k}', job) for k in shots}
    images = {}
    for mode in ('frozen', 'recalculated', 'secondary'):
        for shot in shots:
            if (folder/f'{mode}-{s}-{shot}.png').is_file():
                images.setdefault(mode, {})[shot] = light(np.asarray(picture(folder, f'{mode}-{s}-{shot}')), zones[shot])
    anchor.pop('draw')
    for line in paths['lines'].values():
        line.pop('points')
    travel = [r for r in load('travel')['shots'] if r['path'] in ('approach', 'near')]
    row = dict(images=images, mobile=mobile(folder, s, zones), branches={c: branches(folder, s, 'e21d_'+c, zones[c]) for c in ('fender', 'arch')}, symmetry=flank.symmetry(folder, s),
               triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles']), bounds=mesh['bounds'], anchor=anchor, paths=paths,
               clearanceM={p: min(r['clearanceM'] for r in travel if r['path'] == p) for p in ('approach', 'near')}, anchorHiddenFrames=sum(r['anchorBlocker'] is not None for r in travel if r['path'] == 'approach'),
               frozen=dict(snapshotSha256=frozen['snapshotSha256'], equalToLock=frozen['equalToLock'], absentPieces=frozen['absentPieces']))
    return s, row, zones


def build(folder, diagnosis=None):
    folder = Path(folder)
    take, spec = (json.loads((folder/k).read_text()) for k in ('take.json', 'config/common.json'))
    subjects, shots = take['subjects'], list(spec['shots'])
    result, zones = dict(schemaVersion=1, phase=take['phase'], take=take['take'], subjects={}), {}
    forms = {s: form(folder, s) for s in subjects}
    with ProcessPoolExecutor(4) as pool:
        for s, row, own in pool.map(subject_metrics, [(folder, s, shots, spec) for s in subjects]):
            row['geometry'] = geometry(forms[s], None if s == BASE else forms[BASE])
            result['subjects'][s], zones[s] = row, own
    for s in subjects[1:]:
        result['subjects'][s].update(guards=guards(folder, s), outside=outside(folder, s, shots, zones))
    result['sequences'] = sequences(folder, subjects, spec)
    if diagnosis:
        result['diagnosis'] = json.loads((Path(diagnosis)/'diagnosis.json').read_text())['metrics']
    result['sheets'] = sheets(folder, zones, forms, result['sequences'], subjects, spec, diagnosis, result)
    result['videos'] = videos(folder, subjects, spec)
    result['reportSha256'] = past.sha(Path(__file__))
    (folder/'metrics.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return result


def gallery(folder, diagnosis):
    from previews import encode as webp
    folder = Path(folder)
    take, metrics = (json.loads((folder/k).read_text()) for k in ('take.json', 'metrics.json'))
    if take['status'] != 'complete':
        raise ValueError('Solo una toma completa alimenta la galería')
    out, rows = ASSET/'previews/fender-refinement', []
    out.mkdir(exist_ok=True)

    def put(source, name, kind, limit):
        image = Image.open(source).convert('RGB')
        image.thumbnail((limit, limit), Image.LANCZOS)
        content, quality, error = webp(image, name)
        (out/name).write_bytes(content)
        rows.append(dict(file=name, kind=kind, width=image.width, height=image.height, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(), quality=quality, rmsError=round(error, 3),
                         source=source.name, sourceSha256=past.sha(source)))
    for name in metrics['sheets']:
        put(folder/'sheets'/name, name.replace('.png', '.webp'), 'sheet', 2400)
    for s in take['subjects']:
        for shot in SINGLES:
            put(folder/f'frozen-{s}-{shot}.png', f'{s}-{shot}.webp', 'render', 1600)
    manifest = dict(schemaVersion=1, phase=take['phase'], take=take['take'], diagnosis=Path(diagnosis).name, set=take['set'], masters=take['masters'], commit=take['commit'], scripts=take['scripts'],
                    reportSha256=past.sha(Path(__file__)), status='Pendiente de decisión del propietario', images=rows, totalBytes=sum(r['bytes'] for r in rows))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


def consolidated(folder, master, design='f2'):
    """Compara el candidato aprobado con el maestro numerado y publica las vistas de este.

    Las vistas del maestro están en validation/<maestro>/frozen-b3, con la luz congelada de la toma.
    """
    from previews import encode as webp
    folder = Path(folder)
    root, out = folder.parents[3], ASSET/'previews/fender-refinement'
    own = root/'validation'/master/'frozen-b3'
    job, take, manifest = (json.loads(p.read_text()) for p in (own/f'job-frozen-{master}.json', folder/'take.json', out/'manifest.json'))
    if not job['equalToLock'] or past.sha(own/'frozen-b3.json') != past.sha(folder/'frozen-b3.json'):
        raise ValueError('El maestro no se ha renderizado con la luz congelada de la toma')
    rows, difference, images = [], {}, []
    titles = {'concept': 'Cámara conceptual', 'quarter': '3/4 delantero', 'fender': 'Aleta', '01-desktop': 'Cámara 01 escritorio', '01-mobile': 'Cámara 01 móvil'}
    for shot in SINGLES:
        old, approved, final = picture(folder, f'frozen-{BASE}-{shot}'), picture(folder, f'frozen-{design}-{shot}'), picture(own, f'frozen-{master}-{shot}')
        gap = np.abs(np.asarray(approved, np.int16)-np.asarray(final, np.int16))
        difference[shot] = dict(max=int(gap.max()), mean=round(float(gap.mean()), 5), pixels=int((gap.max(axis=2) > 0).sum()), of=gap.shape[0]*gap.shape[1])
        rows.append((titles[shot], [old, approved, final, Image.fromarray(np.minimum(gap*8, 255).astype(np.uint8))]))
    sheet = own/f'consolidation-{master}.png'
    base.sheet(sheet, f'{NAMES[design]} y el maestro {master}', 'B3 congelada, mismas cámaras, materiales y exposición. Última columna: diferencia entre el candidato aprobado y el maestro, multiplicada por 8.',
               [f'{BASE}, maestro anterior', f'{design.upper()}, candidato aprobado', f'{master}, maestro', 'Diferencia ×8'], rows, 600)
    for source, name, kind, limit in [(sheet, f'consolidation-{master}.webp', 'sheet', 2400)]+[(own/f'frozen-{master}-{k}.png', f'{master}-{k}.webp', 'render', 1600) for k in SINGLES]:
        image = Image.open(source).convert('RGB')
        image.thumbnail((limit, limit), Image.LANCZOS)
        content, quality, error = webp(image, name)
        (out/name).write_bytes(content)
        images.append(dict(file=name, kind=kind, width=image.width, height=image.height, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(), quality=quality, rmsError=round(error, 3),
                           source=source.name, sourceSha256=past.sha(source)))
    names = {r['file'] for r in images}
    manifest['images'] = [r for r in manifest['images'] if r['file'] not in names]+images
    manifest.update(status=f'{design.upper()} aprobado y consolidado en {master}', totalBytes=sum(r['bytes'] for r in manifest['images']),
                    consolidation=dict(master=master, sha256=past.sha(root/f'blender/{master}/automobile-b-clay-{master}.blend'), approved=design, approvedSha256=take['masters'][design],
                                       lockSha256=past.sha(own/'frozen-b3.json'), imageDifference=difference, reportSha256=past.sha(Path(__file__))))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


if __name__ == '__main__':
    if sys.argv[-1] == 'consolidated':
        print(json.dumps(consolidated(*sys.argv[1:3])['consolidation'], indent=1))
    elif sys.argv[-1] == 'gallery':
        done = gallery(*sys.argv[1:3])
        print(len(done['images']), 'imágenes', done['totalBytes'], 'bytes')
    else:
        done = build(*sys.argv[1:3])
        print(json.dumps(done['sheets']), json.dumps(done['videos']))
