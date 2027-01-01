"""Métricas y láminas de E.2.1-C.3. Python del sistema, sin ejecutar Blender.

    rear_arch_report.py <toma> [<diagnóstico>]           metrics.json, sheets/ y videos/
    rear_arch_report.py <toma> <diagnóstico> gallery     previews/rear-fender-refinement en Git
    rear_arch_report.py <toma> <maestro> consolidated    añade a esa galería el maestro aprobado

Todo se mide sobre la aleta izquierda, entre la junta de la puerta trasera y la del parachoques, en
(y, z) de la carrocería. «Pliegues» y «ramas» tienen el mismo sentido que en fender_report.py.
«Lóbulos»: anillos cerrados de la cebra calculada desde la cámara de la aleta, es decir, puntos donde
el reflejo deja de avanzar y vuelve. Curvatura: rejilla de 5 mm y media de 25 mm. No acredita G2 ni
Clase A.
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
import fender_report as front
import flank_report as flank
import hood_report as hood
import lighting_report as base
import refinement_report as past

BASE = 'v024'
NAMES = {'v024': 'v024', 'r1': 'R1 · Integrated Precision', 'r2': 'R2 · Sculpted Stability', 'r3': 'R3 · Monolithic Shoulder'}
COLORS = {'v024': (213, 81, 129), 'r1': (0, 131, 0), 'r2': (57, 135, 229), 'r3': (201, 133, 0)}
AXLE, WHEEL, OPENING, STEP = 1.45, .3425, .3775, .005
# Juntas de body.py en la batalla extendida: SHUT['rear'] y BUMPER_SEAM. band: unión tras la del parachoques.
DOOR = np.array([(1.395, 1.088), (1.402, .955), (1.345, .835), (1.205, .725), (1.065, .590), (.985, .440), (.962, .268)])[::-1]
SEAM = np.array([(1.812, .925), (1.800, .840), (1.768, .730), (1.722, .622)])[::-1]
BAND = .055
STATIONS = (1.25, 1.32, 1.38, 1.45, 1.52, 1.60, 1.68, 1.75)
CELL, YS, ZS = .015, (.95, 1.85), (.42, .96)
TRACKS = {'sweep-horizontal': 'Barrido horizontal', 'sweep-vertical': 'Barrido vertical', 'travel-arc-landscape': 'Arco horizontal', 'travel-arc-portrait': 'Arco vertical',
          'travel-retreat': 'Alejamiento', 'travel-near': 'Recorrido próximo a la aleta'}
SINGLES = ('concept', 'rear-quarter', 'haunch', '01-desktop', '01-mobile')
picture, smooth, branches = bumper.picture, bumper.smooth, front.branches


def door(z):
    return np.interp(z, DOOR[:, 1], DOOR[:, 0])


def seam(z):
    # Bajo el extremo de la junta, el flanco del paso es del parachoques.
    return np.where(z < SEAM[0, 1], AXLE+.27, np.interp(z, SEAM[:, 1], SEAM[:, 0]))


def panel(y, z, margin=0):
    """Aleta trasera en alzado, entre sus dos juntas."""
    return (y > door(z)+margin) & (y < seam(z)-margin)


# ---------------------------------------------------------------- Geometría

def form(folder, s):
    """Rejilla lateral recortada a la parte trasera, con pendientes y curvaturas."""
    d = np.load(folder/f'flank-{s}.npz')
    keep = d['y'] > .80
    y, z, x = d['y'][keep], d['z'], d['x'][:, keep]
    f = smooth(x)
    dy, dz = np.gradient(f, STEP, axis=1), np.gradient(f, STEP, axis=0)
    gy, gz = np.meshgrid(y, z)
    far = np.hypot(gy-AXLE, np.maximum(0, gz-WHEEL))
    # Bajo el eje el hueco sigue vertical.
    skin = np.where(gz > WHEEL, far, np.abs(gy-AXLE)) > OPENING
    return dict(y=y, z=z, x=x, normal=d['normal'][:, keep], gy=gy, gz=gz, skin=skin & np.isfinite(x), slope=-np.degrees(np.arctan(dz)), along=np.degrees(np.arctan(dy)),
                rise=np.gradient(dz, STEP, axis=0)/(1+dz**2)**1.5, run=np.gradient(dy, STEP, axis=1)/(1+dy**2)**1.5)


def folds(f, y):
    """Cambios de sentido de la inclinación entre el hombro y el paso, de más de 1°, dentro de la aleta."""
    j = int(np.argmin(np.abs(f['y']-y)))
    m = f['skin'][:, j] & (f['z'] > .50) & (f['z'] < .93) & panel(f['y'][j], f['z'], .012)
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


def lobes(f, eye=(3.4, 5.07, 1.05)):
    """Centros de los anillos cerrados de la cebra dentro de la aleta, y cuánto gira allí el reflejo."""
    p, n = np.stack([f['x'], f['gy'], f['gz']], -1), f['normal']
    way = p-np.array(eye)
    way /= np.linalg.norm(way, axis=-1, keepdims=True)
    back = way-2*(way*n).sum(-1, keepdims=True)*n
    out, r = {}, 6
    turn, lift = np.arctan2(back[..., 1], back[..., 0]), np.arcsin(np.clip(back[..., 2], -1, 1))
    for name, field in (('vertical', np.degrees(turn)), ('horizontal', np.degrees(lift))):
        spots = []
        for i, j in zip(*np.nonzero(f['skin'] & panel(f['gy'], f['gz'], .012) & (f['gz'] > .50) & (f['gz'] < .93))):
            own = field[i-r:i+r+1, j-r:j+r+1]
            if own.shape == (2*r+1, 2*r+1) and f['skin'][i-r:i+r+1, j-r:j+r+1].all() and np.isfinite(own).all() and field[i, j] in (own.min(), own.max()):
                spots.append(dict(y=round(float(f['y'][j]), 3), z=round(float(f['z'][i]), 3), turnDeg=round(float(np.ptp(own)), 1)))
        out[name] = spots
    return out


def geometry(f, ref, spec=None):
    y, z = f['gy'], f['gz']
    zone = f['skin'] & panel(y, z, .012) & (z > .50) & (z < .93)
    rows = {}
    for q in STATIONS:
        n, line = folds(f, q)
        rows[f'y{round(1000*q)}'] = dict(folds=n, slopeDeg=[round(float(np.min(line)), 1), round(float(np.max(line)), 1)])
    jump = np.hypot(np.gradient(f['rise'], STEP, axis=0), np.gradient(f['run'], STEP, axis=1))
    back = f['skin'] & panel(y, z, .012) & (y > 1.55) & (z > .62) & (z < .93)
    # Hundimiento a lo largo, entre la corona del paso y el parachoques: parte el reflejo en dos.
    dip = f['skin'] & panel(y, z, .012) & (y > 1.50) & (z > .66) & (z < .86)
    out = dict(sections=rows, foldsTotal=sum(r['folds'] for r in rows.values()), curvatureP99PerM=dict(vertical=round(float(np.percentile(np.abs(f['rise'][zone]), 99)), 2),
               longitudinal=round(float(np.percentile(np.abs(f['run'][zone]), 99)), 2)), curvatureJumpP99=round(float(np.percentile(jump[zone], 99))),
               behindCrownConcavePerM=round(float(f['run'][dip].max()), 2), towardsBumper=dict(maxAngleDeg=round(float(np.abs(f['along'][back]).max()), 1), curvatureP99PerM=round(float(np.percentile(np.abs(f['run'][back]), 99)), 2)),
               concavePct=round(100*float((f['rise'][zone] > .15).mean()), 1), lobes=lobes(f))
    # Borde del paso: avance de la chapa a 8 mm del corte, por ángulo, y vuelo sobre el flanco del neumático.
    turn = np.radians(np.arange(5, 176, 5))
    ey, ez = AXLE-(OPENING+.008)*np.cos(turn), WHEEL+(OPENING+.008)*np.sin(turn)
    i, j = np.round((ez-f['z'][0])/STEP).astype(int), np.round((ey-f['y'][0])/STEP).astype(int)
    edge = 1000*f['x'][i, j]
    out['arch'] = dict(radialGapMm=round(1000*(OPENING-WHEEL), 1), overTireMm=[round(float(edge.min()-887.5), 1), round(float(edge.max()-887.5), 1)],
                       edgeStepMaxMm=round(float(np.abs(np.diff(edge)).max()), 2), edgeCrownMm=round(float(edge[len(edge)//2]), 1), edgeSagMm=round(float(max(min(edge[:k+1].max(), edge[k:].max())-edge[k] for k in range(len(edge)))), 2))
    if ref is not None:
        d = 1000*(f['x']-ref['x'])
        turned = np.degrees(np.arccos(np.clip((f['normal']*ref['normal']).sum(-1), -1, 1)))
        m = f['skin'] & panel(y, z) & (z > .40) & (z < .97)
        out['change'] = dict(minMm=round(float(d[m].min()), 2), maxMm=round(float(d[m].max()), 2), meanAbsMm=round(float(np.abs(d[m]).mean()), 2), p95AbsMm=round(float(np.percentile(np.abs(d[m]), 95)), 2),
                             normalMaxDeg=round(float(np.nanmax(turned[m])), 1), normalP95Deg=round(float(np.nanpercentile(turned[m], 95)), 1), areaOver1mmCm2=round(float((np.abs(d[m]) > 1).sum())*.25))
    return out


def guards(folder, s):
    """Lo que no debe moverse. Piel sin huecos: misma topología, vértice a vértice. Piezas: evaluadas."""
    a, b = np.load(folder/f'cloud-{BASE}.npz'), np.load(folder/f'cloud-{s}.npz')
    p, q = a['skin_reference'].astype(float), b['skin_reference'].astype(float)
    d = 1000*np.linalg.norm(p-q, axis=1)
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    side, along, down = (x > .60) & (z < 1.02), y-seam(z), y-door(z)
    where = dict(puertaD2=side & (y > -.80) & (down < 0) & (z > .36), unionParachoques=side & (along > 0) & (along <= BAND) & (z > .42), parachoquesTrasero=(along > BAND) & (y > 1.60) & (z < 1.02),
                 porton=(y > 1.80) & (x < .60), hombro=side & (y > .90) & (z > .94), aletaF2=(y < -.80) & (y > -1.70) & (x > .60), parachoquesP2=y < -1.64, capoH2=(x < .70) & (z > .78) & (y < -.86), talonera=(z < .36) & (np.abs(y) < 1.0))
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
    top = hood.inside(u['x'], u['y']) & np.isfinite(u['z']-v['z'])
    tilt = np.degrees(np.arccos(np.clip((u['normal']*v['normal']).sum(-1), -1, 1)))
    return dict(skin=zones, movedBox=dict(y=[round(float(y[moved].min()), 3), round(float(y[moved].max()), 3)], z=[round(float(z[moved].min()), 3), round(float(z[moved].max()), 3)], x=round(float(x[moved].min()), 3)),
                pieces=dict(equal=equal, changed=pieces, missing=sorted(set(a.files) ^ set(b.files))), hoodNormalMaxDeg=round(float(np.nanmax(tilt[top])), 4))


# ---------------------------------------------------------------- Imagen

def masks(folder, slug, job):
    z = past.regions(folder, slug, job)
    p, part = z['position'], np.load(folder/f'region-{slug}.npz')['part']
    x, y, h = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    side = z['paint'] & (x > .55) & (h < 1.02)
    names = [None]+job['objects']
    named = lambda key: np.isin(part, [i for i, n in enumerate(names) if n and key(n)])
    z['fender'] = side & (p[..., 0] > .60) & panel(y, h) & (h > .42) & (h < .96)
    z['doors'] = side & (y > -.77) & (y < door(h))
    z['back'] = z['paint'] & (y > seam(h)+BAND) & (y > 1.55) & (h < 1.02)
    z['union'] = side & (y > seam(h)) & (y <= seam(h)+BAND)
    z['tail'] = named(lambda n: n.startswith(('light_tail', 'tail_housing')))
    shell = part == job['objects'].index('body_shell')+1
    z['gap'] = shell & ~z['paint'] & (p[..., 0] > .55) & (np.hypot(p[..., 1]-AXLE, p[..., 2]-WHEEL) < OPENING+.02)
    return z


def light(rgb, z):
    """Reflejo en la aleta: nivel y manchas brillantes separadas."""
    m = z['fender']
    if m.sum() < 60:
        return None
    v = past.luma(rgb)
    top, low = np.percentile(v[m], (98, 10))
    bright = [c for c in flank.components(np.where(m, v, 0) >= max(low+.5*(top-low), low+6)) if len(c) > .004*m.sum()]
    return dict(mean=round(float(v[m].mean()), 1), p10=round(float(low), 1), p98=round(float(top), 1), brightRegions=len(bright), nearBlackPct=round(100*float((v[m] <= 5).mean()), 1))


def mobile(folder, s, zones):
    """Simulación de pantalla a 360, 390 y 430 px: cocientes de luminancia entre zonas vecinas."""
    out = {}
    for shot in ('01-mobile', '02-mobile', '07-mobile'):
        im, z = picture(folder, f'frozen-{s}-{shot}'), zones[shot]
        for width in (360, 390, 430):
            size = width, round(im.height*width/im.width)
            own = {k: np.asarray(Image.fromarray((z[k]*255).astype(np.uint8)).resize(size, Image.BOX)) > 127 for k in ('car', 'fender', 'tires', 'doors', 'back')}
            rows, upper = np.nonzero(own['car'].any(axis=1))[0], np.zeros_like(own['car'])
            upper[:rows.min()+int(np.ptp(rows)*.6)] = True
            pairs = dict(silhouette=(own['car'] & ~base.shrink(own['car'], 2) & upper, base.grow(own['car'], 2) & ~own['car'] & upper), fenderTire=(own['fender'], own['tires']),
                         doorFender=(own['doors'], own['fender']), fenderBumper=(own['fender'], own['back']))
            small, row = im.resize(size, Image.LANCZOS), dict(fenderPixels=int(own['fender'].sum()))
            for name, view in (('original', small), ('dim', past.dim(small)), ('ambient', past.veil(small))):
                rgb = np.asarray(view)
                row[name] = {k: past.weber(rgb, a, b) for k, (a, b) in pairs.items() if a.sum() >= 4 and b.sum() >= 4}
                f = past.luma(rgb)[own['fender']]
                row[name]['fenderRange'] = round(float(np.ptp(np.percentile(f, (5, 95)))), 1) if len(f) > 20 else None
            out.setdefault(shot, {})[str(width)] = row
    return out


def outside(folder, s, shots, zones):
    """Diferencia media de luma con v024 por región, con luz congelada. Fuera de la aleta solo cabe rebote."""
    out = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d, za, zb = np.abs(a-b).mean(axis=2), zones[BASE][shot], zones[s][shot]
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('fender', 'union', 'back', 'tail', 'doors', 'frontFender', 'hood', 'front', 'roof', 'floor'):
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
    zone = shell & (p[..., 0] > .60) & panel(p[..., 1], p[..., 2]) & (p[..., 2] > ZS[0]) & (p[..., 2] < ZS[1])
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
            jobs += [((s, 'sweep-'+t), (folder/f'sweep-{t}-{s}-{i:02d}.png', folder/f'region-{s}-haunch.npz', own)) for i in range(spec['sweeps']['frames'])]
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
    note = 'B3 congelada, mismas cámaras, materiales y exposición. Solo cambia la aleta trasera.'
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')

    def put(name, title, text, rows, width=600, columns=names):
        base.sheet(out/f'{name}.png', title, text, columns, rows, width)
        made.append(f'{name}.png')

    def row(pattern, box=None, lift=1.0, subset=subjects):
        # La luz congelada se resolvió sobre v024: para él, recalcular da lo mismo.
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
    near = frame_of('haunch', ('fender',), .05)
    # La referencia aprobada solo muestra el carro por delante.
    put('comparison-reference', 'Aleta trasera frente a la referencia', note+' La referencia usa otra cámara y otra luz, y solo muestra el carro por delante: orienta el carácter, no la forma trasera.',
        [('Referencia aprobada, no es ninguna de las cuatro versiones', [tag(reference.crop((90, 20, 1470, 660)), 'Referencia · conjunto')]),
         ('Cámara conceptual', row('frozen-{}-concept', frame_of('concept'))), ('3/4 trasero', row('frozen-{}-rear-quarter')), ('Aleta trasera', row('frozen-{}-haunch', near)),
         ('Aleta con luz recalculada (v024: la congelada)', row('recalculated-{}-haunch', near)), ('Aleta con luz alternativa B1', row('secondary-{}-haunch', near)),
         ('Aleta delantera F2, sin cambios, para comparar ejes', row('frozen-{}-fender'))])
    put('comparison-clay', 'Arcilla neutra', 'Misma pintura mate y misma lámpara en las cuatro.', [('3/4 trasero', row('neutral-{}-e21d_rear_quarter')), ('Aleta', row('neutral-{}-e21e_haunch')),
        ('Lateral de la rueda', row('neutral-{}-e21e_arch')), ('Perfil completo', row('neutral-{}-e21b_profile'))])
    put('comparison-desktop', 'Cámaras oficiales de escritorio', note, [(f'Cámara {k}', row('frozen-{}-'+f'{k}-desktop')) for k in ('01', '02', '07')])
    put('comparison-views', 'Vistas de contexto', note, [(t, row('frozen-{}-'+k)) for k, t in (('quarter', '3/4 delantero'), ('rear', 'Trasera'), ('rear-low', 'Trasera baja'), ('rear-high', 'Trasera elevada'), ('profile', 'Perfil izquierdo'),
        ('profile-right', 'Perfil derecho'), ('haunch-right', 'Aleta derecha'), ('doors', 'Puertas'))], 480)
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
    put('detail-comparison', 'Detalles', note+' Las filas ×1,8 están aclaradas para ver la forma.', [('Aleta', row('frozen-{}-haunch', near)), ('Aleta ×1,8', row('frozen-{}-haunch', near, 1.8)), ('Lateral ×1,8', row('frozen-{}-arch', None, 1.8)),
        ('Labio del paso ×1,8', row('frozen-{}-lip', None, 1.8)), ('Junta con la puerta ×1,8', row('frozen-{}-door-joint', None, 1.8)), ('Junta con el parachoques ×1,8', row('frozen-{}-joint', None, 1.8))])
    put('reflection-analysis', 'Reflejos de diagnóstico', 'Pintura negra brillante o espejo. La tira debería cruzar la aleta en un solo trazo.', [('Tira estrecha · lateral', row('gloss-narrow-{}-e21e_arch')), ('Tira estrecha · 3/4', row('gloss-narrow-{}-e21e_haunch')),
        ('Rectángulo amplio · lateral', row('gloss-{}-e21e_arch')), ('Rectángulo amplio · 3/4', row('gloss-{}-e21e_haunch')), ('Cebra vertical', row('zebra-vertical-{}-e21e_haunch')), ('Cebra horizontal', row('zebra-horizontal-{}-e21e_haunch')),
        ('Rasante longitudinal', row('grazing-side-{}-e21e_arch')), ('Rasante transversal', row('grazing-top-{}-e21e_arch')), ('Rasante diagonal', row('grazing-diagonal-{}-e21e_arch'))])

    # Mapas de superficie.
    cut = lambda f, k: np.where(f['skin'] & (f['gz'] > .40) & (f['gz'] < 1.0) & (f['gy'] > .92) & (f['gy'] < 1.88), f[k], np.nan)[::-1]

    def tile(value, limit):
        rows, cols = np.nonzero(np.isfinite(value).any(axis=1))[0], np.nonzero(np.isfinite(value).any(axis=0))[0]
        im = hood.diverging(value[rows[0]:rows[-1]+1, cols[0]:cols[-1]+1], limit)
        return im.resize((600, round(im.height*600/im.width)), Image.BICUBIC)
    put('surface-diagnostics', 'Superficie de la aleta y sus vecinas · alzado lateral, frente a la izquierda', 'Rejilla de 5 mm, media de 25 mm. Azul negativo, rojo positivo. No acredita G2 ni Clase A.',
        [('Inclinación vertical, ±20°: rojo mira al cielo', [tile(cut(forms[s], 'slope'), 20) for s in subjects]), ('Curvatura vertical, ±4 1/m: rojo es cóncavo', [tile(cut(forms[s], 'rise'), 4) for s in subjects]),
         ('Curvatura longitudinal, ±4 1/m: rojo es cóncavo', [tile(cut(forms[s], 'run'), 4) for s in subjects]), ('Giro longitudinal, ±12°', [tile(cut(forms[s], 'along'), 12) for s in subjects])])
    ref = forms[BASE]
    change = [tile(np.where(np.isfinite(cut(ref, 'x')), 1000*(cut(forms[s], 'x')-cut(ref, 'x')), np.nan), 10) for s in subjects[1:]]
    turned = []
    for s in subjects[1:]:
        a = np.degrees(np.arccos(np.clip((forms[s]['normal']*ref['normal']).sum(-1), -1, 1)))
        turned.append(tile(np.where(np.isfinite(cut(ref, 'x')), a[::-1], np.nan), 15))
    width, charts = 600, []
    for q, limits in ((1.38, (860, 910)), (1.52, (850, 910)), (1.68, (800, 910))):
        series = []
        for s in subjects:
            f = forms[s]
            j = int(np.argmin(np.abs(f['y']-q)))
            m = f['skin'][:, j] & (f['z'] > .50) & (f['z'] < .98)
            series.append((s if s == BASE else s.upper(), COLORS[s], 1000*f['z'][m], 1000*f['x'][m, j]))
        lo, hi = float(min(k[2].min() for k in series)), 980
        ticks = [v for v in range(500, 1000, 50) if lo <= v <= hi]
        charts.append(hood.chart(series, (width, 420), (lo, hi+25), limits, [(v, str(v)) for v in ticks], [(v, str(v)) for v in range(limits[0], limits[1]+1, 10)], f'Sección y {round(1000*q)}: avance (mm) por altura', 'altura z, mm'))
    lines = []
    for shot in ('arch', 'rear-quarter', 'rear'):
        canvas = Image.new('RGB', zones[BASE][shot]['car'].shape[::-1], base.PAPER)
        px = np.asarray(canvas).copy()
        for s in subjects:
            m = zones[s][shot]['car']
            px[m & ~base.shrink(m, 2)] = COLORS[s]
        lines.append(Image.fromarray(px))
    put('geometry-differences', 'Diferencias con v024', 'Desplazamiento lateral y giro de normales medidos en la piel evaluada. Contornos superpuestos: si solo se ve un color, coinciden.',
        [('Desplazamiento, ±10 mm: rojo sale', change), ('Giro de la normal, hasta 15°', turned), ('Secciones verticales', charts), ('Siluetas superpuestas: lateral, 3/4 trasero y trasera', lines)], 600, [NAMES[s] for s in subjects[1:]])

    def heat(s, shot):
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d = np.clip(np.abs(a-b).mean(axis=2)*8, 0, 255)
        g = np.asarray(picture(folder, f'frozen-{BASE}-{shot}').convert('L'), np.float32)*.6
        return Image.fromarray(np.stack([np.maximum(g, d), g, g], -1).astype(np.uint8))
    put('protected-regions', 'Regiones protegidas', 'En rojo, diferencia de imagen con v024 multiplicada por 8, con la misma luz. Fuera de la aleta solo debería haber rebote y ruido.',
        [(t, [heat(s, k) for s in subjects[1:]]) for k, t in (('rear-quarter', '3/4 trasero'), ('haunch', 'Aleta trasera'), ('rear', 'Trasera'), ('doors', 'Puertas'), ('quarter', '3/4 delantero'))], 600, [NAMES[s] for s in subjects[1:]])

    rows = []
    for t, picks in (('sweep-horizontal', (14, 18, 22, 26)), ('sweep-vertical', (12, 18, 24, 29)), ('travel-near', (4, 12, 20, 28)), ('travel-arc-landscape', (4, 18, 32, 46)), ('travel-retreat', (0, 20, 40))):
        rows += [(f'{TRACKS[t]} · fotograma {i:02d}', row(t+'-{}-'+f'{i:02d}', None, 1 if t.startswith('sweep') else 1.4)) for i in picks]
    put('temporal-stability', 'Estabilidad en movimiento', 'Fotogramas equivalentes. Los recorridos están aclarados ×1,4. Los vídeos completos están en el almacenamiento externo.', rows, 440)

    if diagnosis:
        d, spec2 = Path(diagnosis), [('control', 'Control'), ('geometric-normals', 'Sin normales personalizadas'), ('smooth-paint', 'Pintura lisa 0,15'), ('rough-paint', 'Pintura mate 0,60')]
        def shot(case, optic, text, lift=1.8):
            return tag(hood.crop(picture(d, f'{case}--{optic}-haunch'), near).point(lambda p: min(255, int(p*lift))), text)
        lamps = [k for k in json.loads((d/'diagnosis.json').read_text())['optics'] if k.startswith('only-')]
        put('diagnosis-isolation', 'Origen de las dos manchas de luz en v024', 'Un solo factor cambia cada vez. Imágenes aclaradas ×1,8.',
            [('Material y normales', [shot('v024', k, t) for k, t in spec2]), ('Relieve del paso', [shot('v024', 'control', 'v024'), shot('v024-soft-relief', 'control', 'Relieve suavizado'), shot('v024-no-relief', 'control', 'Sin relieve'), shot('r2', 'control', 'R2')]),
             ('Una sola fuente', [shot('v024', k, k.replace('only-', 'Solo b3_'), 2.4) for k in lamps[:4]])], 600, ['', '', '', ''])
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
    travel = [r for r in load('travel')['shots'] if r['path'] in ('retreat', 'near')]
    row = dict(images=images, mobile=mobile(folder, s, zones), branches={c: branches(folder, s, 'e21e_'+c, zones[c]) for c in ('haunch', 'arch')}, symmetry=flank.symmetry(folder, s),
               triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles']), bounds=mesh['bounds'], anchor=anchor, paths=paths,
               clearanceM={p: min(r['clearanceM'] for r in travel if r['path'] == p) for p in ('retreat', 'near')},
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
    out, rows = ASSET/'previews/rear-fender-refinement', []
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


def consolidated(folder, master, design='r2'):
    """Compara el candidato aprobado con el maestro numerado y publica las vistas de este.

    Las vistas del maestro están en validation/<maestro>/frozen-b3, con la luz congelada de la toma.
    """
    from previews import encode as webp
    folder = Path(folder)
    root, out = folder.parents[3], ASSET/'previews/rear-fender-refinement'
    own = root/'validation'/master/'frozen-b3'
    job, take, manifest = (json.loads(p.read_text()) for p in (own/f'job-frozen-{master}.json', folder/'take.json', out/'manifest.json'))
    if not job['equalToLock'] or past.sha(own/'frozen-b3.json') != past.sha(folder/'frozen-b3.json'):
        raise ValueError('El maestro no se ha renderizado con la luz congelada de la toma')
    rows, difference, images = [], {}, []
    titles = {'concept': 'Cámara conceptual', 'rear-quarter': '3/4 trasero', 'haunch': 'Aleta trasera', '01-desktop': 'Cámara 01 escritorio', '01-mobile': 'Cámara 01 móvil'}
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
