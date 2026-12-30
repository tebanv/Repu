"""Métricas y láminas de E.2.1-C.1. Python del sistema, sin ejecutar Blender.

    bumper_report.py <toma> [<diagnóstico>]           metrics.json, sheets/ y videos/
    bumper_report.py <toma> <diagnóstico> gallery     previews/bumper-refinement en Git

Banda: la luma de la pintura del frontal se lleva a una rejilla de 10 × 8 mm en (x, z) de la
carrocería. Así se mide en milímetros de superficie y no depende del encuadre. «edge» es el mayor
cambio de luma por centímetro: alto significa que la luz termina en un quiebro; bajo, que se
difumina. No existe un valor correcto; sirve para comparar versiones medidas igual.
Estabilidad: en cada fotograma se buscan las regiones brillantes sobre la superficie desarrollada
(arco en planta, altura). Se siguen de un fotograma al siguiente en esas coordenadas, con lo que el
movimiento de cámara queda descontado.
Curvatura: rejilla de 5 mm de la piel sin huecos y media de 25 mm. No resuelve radios menores de
unos 10 mm ni acredita Class-A o G2.
"""
from concurrent.futures import ProcessPoolExecutor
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
import lighting_report as base
import flank_report as flank
import hood_report as hood
import refinement_report as past

NAMES = {'v022': 'v022', 'p1': 'P1 · Precision Refinement', 'p2': 'P2 · Sculpted Precision', 'p3': 'P3 · Magnetic Monolith'}
COLORS = {'v022': (213, 81, 129), 'p1': (0, 131, 0), 'p2': (57, 135, 229), 'p3': (201, 133, 0)}
STEP = .005
SINGLES = ('concept', 'front', 'quarter', '01-desktop', '01-mobile')
TRACKS = {'sweep-horizontal': 'Barrido horizontal', 'sweep-vertical': 'Barrido vertical', 'travel-arc-landscape': 'Arco frontal · horizontal',
          'travel-arc-portrait': 'Arco frontal · vertical', 'travel-approach': 'Aproximación al anclaje'}
INTAKE, DUCT = ('lower_intake', 'intake_vane'), ('air_channel',)


def picture(folder, name):
    return Image.open(folder/f'{name}.png').convert('RGB')


def smooth(f, k=2):
    """Media de (2k+1)² que conserva los planos inclinados en los bordes, porque prolonga el campo por simetría."""
    n = 2*k+1
    pad = np.pad(f, k, mode='reflect', reflect_type='odd')
    return np.lib.stride_tricks.sliding_window_view(pad, (n, n)).mean(axis=(2, 3))


# ---------------------------------------------------------------- Imagen

def zone_map(folder, slug, job):
    """Regiones de refinement_report más toma, conductos y material pintado del frontal."""
    zones = past.regions(folder, slug, job)
    part = np.load(folder/f'region-{slug}.npz')['part']
    for key, starts in (('intake', INTAKE), ('duct', DUCT)):
        zones[key] = np.isin(part, [i+1 for i, n in enumerate(job['objects']) if n.startswith(starts)])
    p = zones['position']
    zones['fascia'] = zones['paint'] & (p[..., 1] < -1.70) & (p[..., 2] < .75) & (p[..., 2] > .19)
    zones['glassBand'] = zones['optics'] | zones['bridge']
    return zones


def unroll(rgb, zones):
    """Luma media de la pintura del frontal por celda de superficie (x, z)."""
    m, p, v = zones['fascia'], zones['position'], past.luma(rgb)
    i, j = np.floor((p[..., 0][m]+.9)/.010).astype(int), np.floor((p[..., 2][m]-.20)/.008).astype(int)
    ok = (i >= 0) & (i < 180) & (j >= 0) & (j < 70)
    total, count = np.zeros((70, 180)), np.zeros((70, 180))
    np.add.at(total, (j[ok], i[ok]), v[m][ok])
    np.add.at(count, (j[ok], i[ok]), 1)
    return np.where(count > 0, total/np.maximum(count, 1), np.nan)


def band(rgb, zones):
    """Reflejo de la cara central: nivel, altura, nitidez de sus bordes y caída hacia la esquina."""
    f = unroll(rgb, zones)
    z, x = .204+.008*np.arange(70), -.895+.010*np.arange(180)
    core = f[:, np.abs(x) < .30]
    enough = np.isfinite(core).mean(axis=1) > .5
    if enough.sum() < 12:
        return None
    with np.errstate(all='ignore'):
        line = np.where(enough, np.nanmean(np.where(enough[:, None], core, 0), axis=1), np.nan)
    line = np.where(z < .70, line, np.nan)
    k = int(np.nanargmax(line))
    peak, low = float(line[k]), float(np.nanmin(line))
    lit = np.nonzero(line > (peak+low)/2)[0]
    slope = np.gradient(line, .8)
    rows = np.abs(np.arange(70)-k) <= 3
    with np.errstate(all='ignore'):
        side = np.array([np.nanmean(f[rows][:, i]) if np.isfinite(f[rows][:, i]).any() else np.nan for i in range(180)])
    left, sx = side[x > 0], x[x > 0]
    top = np.nanmax(left[sx < .45])
    out = sx[(left < .10*top+.90*np.nanmin(left)) & (sx > .3)]
    begin = sx[(left > .85*top) & (sx < .66)]
    corner = f[(z > .30) & (z < .66)][:, (x > .68) & (x < .88)]
    region = (z > z[lit[0]]) & (z < z[lit[-1]])
    patch = f[region][:, np.abs(x) < .45]
    gy, gx = np.mgrid[-1:1:patch.shape[0]*1j, -1:1:patch.shape[1]*1j]
    good = np.isfinite(patch)
    basis = np.stack([np.ones_like(gx), gx, gy, gx*gx, gy*gy, gx*gy], -1)[good]
    rest = patch[good]-basis @ np.linalg.lstsq(basis, patch[good], rcond=None)[0] if good.sum() > 30 else np.array([np.nan])
    return dict(peak=round(peak, 1), mean=round(float(np.nanmean(core[(z > .36) & (z < .66)])), 1), floor=round(low, 1), peakZmm=round(1000*float(z[k])),
                heightMm=round(8*(lit[-1]-lit[0]+1)), upperEdgePerCm=round(float(np.nanmax(-slope[k:])), 1), lowerEdgePerCm=round(float(np.nanmax(slope[:k+1])), 1),
                fallStartMm=round(1000*float(begin.max())) if len(begin) else None, fallEndMm=round(1000*float(out.min())) if len(out) else None,
                fallPerCm=round(float(np.nanmax(-np.gradient(left[(sx > .3) & (sx < .72)]))), 1),
                unevennessPct=round(100*float(np.nanstd(rest)/max(1, np.nanmean(patch))), 1), cornerP99=round(float(np.nanpercentile(corner, 99)), 1) if np.isfinite(corner).any() else None)


def openings(rgb, zones):
    """Contraste de cada hueco con la pintura que lo rodea, en cociente de luminancia."""
    row = {}
    for key in ('intake', 'duct', 'glassBand'):
        m = zones[key]
        if m.sum() < 30:
            continue
        ring = base.grow(m, max(4, m.shape[1]//160)) & zones['fascia']
        if ring.sum() >= 30:
            row[key] = dict(contrast=past.weber(rgb, ring, m), pixels=int(m.sum()))
    return row


def views(folder, subject, shots):
    job, result, zones = json.loads((folder/f'job-regions-{subject}.json').read_text()), {}, {}
    for shot in shots:
        zones[shot] = zone_map(folder, f'{subject}-{shot}', job)
        for mode in ('frozen', 'recalculated', 'secondary'):
            if not (folder/f'{mode}-{subject}-{shot}.png').is_file():
                continue
            rgb, z = np.asarray(picture(folder, f'{mode}-{subject}-{shot}')), zones[shot]
            v = past.luma(rgb)
            row = dict(band=band(rgb, z) if shot in ('concept', 'front', 'front-ortho', 'quarter', 'center', '01-desktop', '01-mobile') else None, openings=openings(rgb, z),
                       fascia=round(float(v[z['fascia']].mean()), 1) if z['fascia'].sum() >= 30 else None)
            result.setdefault(mode, {})[shot] = row
    return result, zones


def mobile(folder, subject, zones):
    """Lectura a 360 y 390 px de ancho: original, brillo reducido y reflejo ambiental. Simulación."""
    result = {}
    for shot in ('01-mobile', '02-mobile', '07-mobile'):
        im, z = picture(folder, f'frozen-{subject}-{shot}'), zones[shot]
        for width in (360, 390):
            size = width, round(im.height*width/im.width)
            own = {k: np.asarray(Image.fromarray((z[k]*255).astype(np.uint8)).resize(size, Image.BOX)) > 127 for k in ('car', 'fascia', 'intake', 'duct', 'glassBand', 'contact', 'tires', 'signature', 'floor')}
            small = im.resize(size, Image.LANCZOS)
            rows = np.nonzero(own['car'].any(axis=1))[0]
            upper = np.zeros_like(own['car'])
            upper[:rows.min()+int(np.ptp(rows)*.6)] = True
            under = base.grow(own['fascia'] | own['intake'], 6) & own['floor']
            row = {}
            for name, view in (('original', small), ('dim', past.dim(small)), ('ambient', past.veil(small))):
                rgb, near = np.asarray(view), lambda k: base.grow(own[k], 3) & own['fascia']
                pairs = dict(silhouette=(own['car'] & ~base.shrink(own['car'], 2) & upper, base.grow(own['car'], 2) & ~own['car'] & upper),
                             glassBand=(near('glassBand'), own['glassBand']), intake=(near('intake'), own['intake']), duct=(near('duct'), own['duct']), ground=(own['fascia'], under))
                row[name] = {k: past.weber(rgb, a, b) for k, (a, b) in pairs.items() if a.sum() >= 4 and b.sum() >= 4}
            result.setdefault(shot, {})[str(width)] = dict(row, pixels={k: int(own[k].sum()) for k in ('fascia', 'intake', 'duct', 'signature')})
    return result


# ---------------------------------------------------------------- Geometría

def form(folder, subject):
    data = np.load(folder/f'front-{subject}.npz')
    s = {k: data[k] for k in data.files}
    y = smooth(s['y'])
    dx, dz = np.gradient(y, STEP, axis=1), np.gradient(y, STEP, axis=0)
    s['plan'] = np.gradient(dx, STEP, axis=1)/(1+dx**2)**1.5
    s['rise'] = np.gradient(dz, STEP, axis=0)/(1+dz**2)**1.5
    s['tilt'] = np.degrees(np.arcsin(np.clip(s['normal'][..., 2], -1, 1)))
    s['turn'] = np.degrees(np.arctan2(s['normal'][..., 0], -s['normal'][..., 1]))
    return s


def geometry(s, reference):
    x, z, y = s['x'], s['z'], s['y']
    row = lambda h: int(np.argmin(np.abs(z-h)))
    col = lambda a: int(np.argmin(np.abs(x-a)))
    face = (z > .47) & (z < .60)
    names = list(s['names'])
    plan, result = {}, {}
    for h in (.40, .52, .58):
        k, line = row(h), y[row(h)]
        m = x < .80
        kappa = s['plan'][k]
        at = int(np.nanargmax(np.where(m, kappa, np.nan)))
        plan[f'z{round(1000*h)}'] = dict(sagAt300Mm=round(1000*float(line[col(.3)]-line[0]), 1), sagAt600Mm=round(1000*float(line[col(.6)]-line[0]), 1),
                                         centralCurvature=round(float(np.nanmean(kappa[x < .35])), 2), centralRadiusM=round(1/max(1e-3, float(np.nanmean(kappa[x < .35]))), 1),
                                         tightestRadiusMm=round(1000/float(kappa[at])), tightestAtXmm=round(1000*float(x[at])))
    result['plan'] = plan
    sections = {}
    for a in (0, .30, .55, .70):
        j = col(a)
        rise = s['rise'][:, j]
        high, low = (z > .60) & (z < .72), (z > .32) & (z < .58)
        sections[f'x{round(1000*a)}'] = dict(faceTiltDeg=[round(float(q), 1) for q in np.nanpercentile(s['tilt'][face, j], (0, 50, 100))],
                                            upperBreakRadiusMm=round(1000/max(.5, float(np.nanmax(rise[high])))), upperBreakZmm=round(1000*float(z[high][np.nanargmax(rise[high])])),
                                            lowerBreakRadiusMm=round(1000/max(.5, float(np.nanmax(rise[low])))), lowerBreakZmm=round(1000*float(z[low][np.nanargmax(rise[low])])),
                                            recessMm=round(1000*float(np.nanmax(y[(z > .26) & (z < .60), j])-np.nanmin(y[(z > .26) & (z < .60), j])), 1))
    result['sections'] = sections
    holes, (gx, gz) = {}, np.meshgrid(x, z)
    hollow = (s['seen']-y > .004) & (gz > .245) & (gz < .62)
    for key, starts in (('intake', INTAKE), ('duct', DUCT)):
        ids = [i+1 for i, n in enumerate(names) if n.startswith(starts)]
        # Hueco: lo que se ve de frente queda a más de 4 mm bajo la piel, sea fondo, lámina o pared.
        m = hollow & ((gx < .69) & (gz < .45) if key == 'intake' else (gx > .69) & (gx < .83))
        deep = np.isin(s['part'], [i for i in ids if not names[i-1].startswith('intake_vane')])
        rows, cols = np.nonzero(m.any(axis=1))[0], np.nonzero(m.any(axis=0))[0]
        depth = 1000*(s['seen']-y)
        holes[key] = dict(widthMm=round(1000*float((2 if key == 'intake' else 1)*(x[cols[-1]]-x[cols[0]]))+5), heightMm=round(1000*float(z[rows[-1]]-z[rows[0]])+5),
                          floorVisibleFromFront=bool(deep.any()), depthMm=round(float(np.nanmedian(depth[deep]))) if deep.any() else None, projectedCm2=round(float(2*m.sum())*STEP**2*1e4))
    result['openings'] = holes
    view = (z > .19) & (z < .76)
    seen = (s['part'] > 0)[view]
    negative = (s['part'] > 0) & (~s['paint'] | hollow)
    dark = negative[view]
    below = (z > .19) & (z < .64)
    result['projection'] = dict(negativePctWithOptics=round(100*float(dark.sum()/seen.sum()), 1),
                                negativePctBelowOptics=round(100*float(negative[below].sum()/(s['part'] > 0)[below].sum()), 1))
    if reference is not None:
        d = 1000*(reference['y']-y)
        normal = d*-reference['normal'][..., 1]
        ok, gx, gz = np.isfinite(d), *np.meshgrid(x, z)

        def stats(m):
            m = m & ok
            return dict(min=round(float(normal[m].min()), 2), max=round(float(normal[m].max()), 2), meanAbs=round(float(np.abs(normal[m]).mean()), 2))
        result['deviationMm'] = dict(face=stats((gz > .46) & (gz < .62) & (gx < .60)), below=stats((gz > .26) & (gz < .43) & (gx < .60)), corner=stats((gx > .64) & (gx < .84) & (gz > .26) & (gz < .70)),
                                     aboveLampLine=stats(gz > .74), areaOver1mmM2=round(float(2*(np.abs(normal[ok]) > 1).sum())*STEP**2, 3))
    return result


def surface_change(folder, subject):
    """Vértices de la piel evaluada frente a v022, por zona. Misma topología en todas las versiones."""
    a, b = (np.load(folder/f'cloud-{s}.npz')['skin_reference'].astype(np.float64) for s in ('v022', subject))
    if a.shape != b.shape:
        return dict(vertices=[len(a), len(b)])
    d = 1000*np.linalg.norm(a-b, axis=1)
    x, y, z = np.abs(a[:, 0]), a[:, 1], a[:, 2]
    where = dict(hood=(z > .78) & (y < -.86) & (x < .70), fenderAboveLamp=(z > .74) & (y < -.80), wheelArch=(y > -1.72) & (y < -.80) & (z < .74), doorsAndBack=y > -.80,
                 fascia=(y < -1.72) & (z < .74))
    moved = a[d > .05]
    return dict(vertices=len(a), moved=int((d > .05).sum()), maxMm={k: round(float(d[m].max()), 3) for k, m in where.items()},
                overOneMm={k: int((d[m] > 1).sum()) for k, m in where.items()}, rearmostMovedY=round(float(moved[:, 1].max()), 3), highestMovedZ=round(float(moved[:, 2].max()), 3))


def pieces(folder, subject):
    a, b = np.load(folder/'cloud-v022.npz'), np.load(folder/f'cloud-{subject}.npz')
    moved, equal = {}, 0
    for k in sorted(set(a.files) & set(b.files)):
        if a[k].shape != b[k].shape:
            moved[k] = dict(vertices=[len(a[k]), len(b[k])])
            continue
        d = 1000*float(np.linalg.norm(a[k]-b[k], axis=1).max()) if len(a[k]) else 0
        if d >= .01:
            moved[k] = dict(maxMm=round(d, 2))
        else:
            equal += 1
    return dict(unchanged=equal, moved=moved, missing=sorted(set(a.files) ^ set(b.files)))


def optics(folder, subject):
    """Cara visible de faros y puente frente a v022, en la rejilla frontal, y piezas internas intactas."""
    a, b = (np.load(folder/f'front-{s}.npz') for s in ('v022', subject))
    result = {}
    for key in ('light_head', 'nose_bridge', 'light_running'):
        m, n = (np.isin(q['part'], [i+1 for i, name in enumerate(q['names']) if name.startswith(key)]) for q in (a, b))
        d = 1000*np.abs(a['seen']-b['seen'])[m & n]
        rows = np.nonzero((np.abs(a['seen']-b['seen']) > 1e-4) & m & n)[0]
        result[key] = dict(cells=int((m & n).sum()), changedOutline=int((m ^ n).sum()), maxMm=round(float(d.max()), 2), meanMm=round(float(d.mean()), 3),
                           movedBelowZmm=round(1000*float(a['z'][rows].max())) if len(rows) else None)
    c, e = (np.load(folder/f'cloud-{s}.npz') for s in ('v022', subject))
    inner = [k for k in c.files if k.startswith(('light_running', 'light_projector', 'light_module', 'light_tail'))]
    result['innerPieces'] = dict(count=len(inner), maxMm=max(round(1000*float(np.abs(c[k]-e[k]).max()), 4) for k in inner))
    return result


def guards(folder, subject):
    """Capó H2 y costado D2 con las mismas rejillas de las fases anteriores."""
    a, b = (np.load(folder/f'grid-{s}.npz') for s in ('v022', subject))
    d = 1000*np.abs(a['z']-b['z'])
    panel = hood.inside(a['x'], a['y']) & np.isfinite(d)
    tilt = np.degrees(np.arccos(np.clip((a['normal']*b['normal']).sum(axis=-1), -1, 1)))
    c, e = (np.load(folder/f'flank-{s}.npz') for s in ('v022', subject))
    gy, gz = np.meshgrid(c['y'], c['z'])
    side, seams = 1000*np.abs(c['x']-e['x']), {}
    door = (gy > -.80) & np.isfinite(side)
    for k in ('front', 'middle', 'rear'):
        p, q = c['seam_'+k], e['seam_'+k]
        both = np.isfinite(p) & np.isfinite(q)
        seams[k] = round(1000*float(np.abs(np.where(both, p-q, 0))[:, :3].max()), 3)
    return dict(hoodMaxMm=round(float(d[panel].max()), 4), hoodNormalMaxDeg=round(float(np.nanmax(tilt[panel])), 3), doorsAndRearMaxMm=round(float(side[door].max()), 4), seamAxisMaxMm=seams)


def outside(folder, subject, shots, zones):
    """Diferencia media de luma frente a v022 por región, con luz congelada."""
    result = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.float32) for s in ('v022', subject))
        d, za, zb = np.abs(a-b).mean(axis=2), zones['v022'][shot], zones[subject][shot]
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('hood', 'windshield', 'roof', 'doors', 'frontFender', 'glassBand', 'signature', 'fascia'):
            m = za[key] & zb[key]
            row[key] = round(float(d[m].mean()), 2) if m.sum() >= 30 else None
        result[shot] = row
    return result


# ---------------------------------------------------------------- Secuencias

def unfold(position, table):
    """Desarrollo del frontal: longitud de arco en planta, con signo, y altura."""
    x, y = position[..., 0].astype(np.float32), position[..., 1].astype(np.float32)
    s = np.where(np.abs(x) < .62, np.interp(np.abs(x), table['x'], table['s']), np.interp(y, table['y'], table['sy']))
    return np.sign(x)*s


def frame(args):
    path, mask, table = args
    image = Image.open(path).convert('RGB')
    data = np.load(mask)
    position, shell = data['position'].astype(np.float32), data['shell'] if 'shell' in data else None
    if shell is None:
        shell = (data['part'] == table['shell']) & (data['material'] == table['paint'])
    if shell.shape != (image.height, image.width):
        pick = lambda a: np.asarray(Image.fromarray(a).resize(image.size, Image.NEAREST))
        position, shell = np.stack([pick(position[..., i]) for i in range(3)], -1), pick(shell.astype(np.uint8)) > 0
    zone = shell & (position[..., 1] < -1.55) & (position[..., 2] > .22) & (position[..., 2] < .74)
    if zone.sum() < 400:
        return None
    v = past.luma(np.asarray(image))[zone]
    s, z = unfold(position, table)[zone], position[..., 2][zone]
    # Celdas de 15 mm. Las que tienen menos de un píxel no cuentan como oscuras.
    i, j = np.floor((s+1.35)/.015).astype(int), np.floor((z-.20)/.015).astype(int)
    total, count = np.zeros((38, 182)), np.zeros((38, 182))
    ok = (i >= 0) & (i < 182) & (j >= 0) & (j < 38)
    np.add.at(total, (j[ok], i[ok]), v[ok])
    np.add.at(count, (j[ok], i[ok]), 1)
    f = np.where(count > 0, total/np.maximum(count, 1), np.nan)
    top = float(np.nanpercentile(f, 99))
    limit = max(18, .5*top)
    blobs = []
    for cells in flank.components(np.nan_to_num(f) >= limit):
        if len(cells) < 6:
            continue
        a, b = cells.T
        w = f[a, b]
        blobs.append(dict(s=float((w*(b*.015-1.35)).sum()/w.sum()), z=float((w*(a*.015+.20)).sum()/w.sum()), cm2=float(len(cells)*2.25), luma=float(w.mean())))
    blobs.sort(key=lambda r: -r['cm2']*r['luma'])
    return dict(p99=top, p05=float(np.nanpercentile(f, 5)), cells=int(np.isfinite(f).sum()), blobs=blobs[:12])


def follow(frames, near=.14):
    """Une las regiones entre fotogramas por cercanía sobre la superficie."""
    steps, births, deaths, births_big, tracks = [], 0, 0, 0, []
    alive = []
    for f in frames:
        spots = f['blobs'] if f else []
        pairs = sorted((np.hypot(t[-1]['s']-b['s'], t[-1]['z']-b['z']), i, j) for i, t in enumerate(alive) for j, b in enumerate(spots))
        used, taken = set(), set()
        for d, i, j in pairs:
            if d <= near and i not in used and j not in taken:
                used.add(i)
                taken.add(j)
                alive[i].append(spots[j])
                steps.append(1000*float(d))
        deaths += len(alive)-len(used)
        new = [[b] for j, b in enumerate(spots) if j not in taken]
        births += len(new)
        births_big += sum(t[0]['cm2'] > 60 for t in new)
        gone = [t for i, t in enumerate(alive) if i not in used]
        tracks += gone
        alive = [t for i, t in enumerate(alive) if i in used]+new
    tracks += alive
    main = max(tracks, key=lambda t: sum(b['cm2']*b['luma'] for b in t)) if tracks else []
    path = np.array([[b['s'], b['z']] for b in main])
    jolt = 1000*np.linalg.norm(np.diff(path, 2, axis=0), axis=1) if len(path) > 3 else np.array([0.])
    count = [len(f['blobs']) if f else 0 for f in frames]
    return dict(frames=len(frames), regionsPerFrame=round(float(np.mean(count)), 2), maxRegions=max(count), appear=births, vanish=deaths, abruptAppear=births_big,
                stepMedianMm=round(float(np.median(steps)), 1) if steps else None, stepP95Mm=round(float(np.percentile(steps, 95)), 1) if steps else None,
                main=dict(frames=len(main), travelMm=round(1000*float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())) if len(path) > 1 else 0,
                          joltP95Mm=round(float(np.percentile(jolt, 95)), 1), areaCm2=[round(min(b['cm2'] for b in main)), round(max(b['cm2'] for b in main))] if main else None),
                contrast=[round(float(v), 1) for v in np.percentile([f['p99']-f['p05'] for f in frames if f], (5, 50, 95))],
                perFrame=[[(round(b['s'], 3), round(b['z'], 3), round(b['cm2']), round(b['luma'])) for b in f['blobs']] if f else [] for f in frames])


def sequences(folder, subjects, spec, forms):
    s0 = forms['v022']
    k = int(np.argmin(np.abs(s0['z']-.50)))
    x, y = s0['x'], s0['y'][k]
    x, y = np.append(x, x[-1]+.004), np.append(y, -1.0)
    arc = np.append(0, np.cumsum(np.hypot(np.diff(x), np.diff(y))))
    order = np.argsort(y)
    table = dict(x=x, s=arc, y=y[order], sy=arc[order])
    jobs = []
    for s in subjects:
        job = json.loads((folder/f'job-regions-{s}.json').read_text())
        own = dict(table, shell=job['objects'].index('body_shell')+1, paint=job['materials'].index('mat_e1_body_paint')+1)
        for track in spec['sweeps']['tracks']:
            jobs += [((s, 'sweep-'+track), (folder/f'sweep-{track}-{s}-{i:02d}.png', folder/f'region-{s}-quarter.npz', own)) for i in range(spec['sweeps']['frames'])]
        for path, item in spec['travel']['paths'].items():
            jobs += [((s, 'travel-'+path), (folder/f'travel-{path}-{s}-{i:02d}.png', folder/f'mask-{path}-{s}-{i:02d}.npz', own)) for i in range(item['frames'])]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(frame, [j[1] for j in jobs], chunksize=4))
    raw = {}
    for (key, _), r in zip(jobs, rows):
        raw.setdefault(key, []).append(r)
    out = {}
    for (s, track), frames in raw.items():
        out.setdefault(s, {})[track] = follow(frames)
    return out


# ---------------------------------------------------------------- Diagnóstico

def cyan(folder, case, shot, zones):
    """Aporte cian en pantalla: con las tres fuentes menos sin ellas, en luminancia decodificada."""
    a, b = (past.decode(np.asarray(picture(folder, f'{case}--{k}-{shot}'), np.float32)) @ past.WEIGHTS for k in ('control', 'no-cyan'))
    d, p = np.clip(a-b, 0, None), zones['position']
    d = np.where(d > 2e-4, d, 0)*zones['car']
    total = float(d.sum())
    if total <= 0:
        return None
    anchor = np.array((.42, -1.97, .72))
    far = np.linalg.norm(p-anchor, axis=-1)
    bright = np.unravel_index(int(np.argmax(d)), d.shape)
    share = lambda m: round(100*float(d[m].sum()/total), 1)
    return dict(total=round(total, 3), within150mmPct=share(far < .15), within300mmPct=share(far < .30), fenderPct=share(zones['paint'] & (p[..., 1] > -1.75) & (np.abs(p[..., 0]) > .6)),
                fasciaPct=share(zones['fascia']), bridgeAndOpticsPct=share(zones['glassBand']), hoodPct=share(zones['hood']),
                centroidMmFromAnchor=round(1000*float((far*d).sum()/total)), peakMmFromAnchor=round(1000*float(far[bright])))


def ablation(folder, cases, shots):
    folder, result = Path(folder), {}
    for case, (_, optics) in cases.items():
        job = json.loads((folder/f'job-regions-{case}.json').read_text())
        zones = {k: zone_map(folder, f'{case}-{k}', job) for k in shots}
        p = zones['quarter']['position']
        areas = dict(face=zones['quarter']['fascia'] & (np.abs(p[..., 0]) < .55) & (p[..., 2] > .45) & (p[..., 2] < .62),
                     corner=zones['quarter']['fascia'] & (p[..., 0] > .62), below=zones['quarter']['fascia'] & (p[..., 2] < .44) & (p[..., 0] < .74),
                     fender=zones['quarter']['frontFender'] | (zones['quarter']['fascia'] & (p[..., 0] > .84)))
        for optic in optics:
            rgb = np.asarray(picture(folder, f'{case}--{optic}-quarter'))
            light = past.decode(rgb.astype(np.float32)) @ past.WEIGHTS
            result.setdefault(case, {})[optic] = dict(quarter=band(rgb, zones['quarter']), concept=band(np.asarray(picture(folder, f'{case}--{optic}-concept')), zones['concept']),
                                                      openings=openings(rgb, zones['quarter']), mobileOpenings=openings(np.asarray(picture(folder, f'{case}--{optic}-01-mobile')), zones['01-mobile']), luminance={k: round(1000*float(light[m].mean()), 2) for k, m in areas.items()})
        result[case]['cyan'] = {k: cyan(folder, case, k, zones[k]) for k in ('concept', 'quarter', 'anchor')}
    return result


# ---------------------------------------------------------------- Láminas

def box(zones, shot, keys=('car',), ratio=16/9, pad=.02):
    return hood.around(zones, shot, keys, pad, ratio)


def profiles_sheet(out, forms, subjects):
    page = Image.new('RGB', (1500, 2100), base.PAPER)
    pen = ImageDraw.Draw(page)
    pen.text((24, 20), 'Perfiles y curvatura del frontal', fill=base.INK, font=base.font(30, 'SemiBold'))
    pen.text((24, 62), 'Rejilla de 5 mm sobre la piel evaluada sin huecos, media de 25 mm. Mapas: lado izquierdo, eje a la izquierda. Azul convexo, gris plano, rojo cóncavo.', fill=base.MUTED, font=base.font(17))
    keep = (forms['v022']['z'] >= .22) & (forms['v022']['z'] <= .74)
    for i, s in enumerate(subjects):
        for k, (field, limit) in enumerate((('rise', 14), ('plan', 7))):
            im = hood.diverging(-forms[s][field][keep][::-1], limit).resize((349, 206), Image.BICUBIC)
            at = 24+(i % 2)*738+k*365, 104+(i//2)*250
            pen.text(at, f'{NAMES[s].split(" ·")[0]} · {"vertical" if not k else "en planta"} ±{limit} 1/m', fill=base.INK, font=base.font(18, 'Medium'))
            page.paste(im, (at[0], at[1]+28))
    size, top = (714, 380), 620
    short = lambda s: NAMES[s].split(' ·')[0]
    comma = lambda v: f'{v:.1f}'.replace('.', ',')
    zt, xt = [(v, comma(v)) for v in (.3, .4, .5, .6, .7)], [(v, comma(v)) for v in (0, .2, .4, .6, .8)]

    def put(k, *args):
        page.paste(hood.chart(*args), (24+(k % 2)*738, top+(k//2)*(size[1]+16)))
    for k, a in enumerate((0, .55)):
        rows = []
        for s in subjects:
            f = forms[s]
            j, m = int(np.argmin(np.abs(f['x']-a))), (f['z'] >= .23) & (f['z'] <= .74)
            rows.append((short(s), COLORS[s], f['z'][m], -1000*f['y'][m, j]))
        low = 1990 if not a else 1935
        put(k, rows, size, (.23, .74), (low, low+110), zt, [(v, str(v)) for v in range(2000 if not a else 1940, low+110, 20)], f'Sección vertical en x = {str(a).replace(".", ",")} m · avance en mm', 'altura en metros · labio a la izquierda')
    for k, (h, name) in enumerate(((.55, 'Planta de la cara'), (.55, 'Curvatura en planta de la cara (1/m)'))):
        rows = []
        for s in subjects:
            f = forms[s]
            i, m = int(np.argmin(np.abs(f['z']-h))), f['x'] <= .82
            rows.append((short(s), COLORS[s], f['x'][m], (-1000*f['y'] if not k else f['plan'])[i][m]))
        put(2+k, rows, size, (0, .82), (1780, 2110) if not k else (-3, 5), xt, [(v, str(v)) for v in ((1800, 1900, 2000, 2100) if not k else (-2, 0, 2, 4))],
            name+(' en z = 0,55 m · avance en mm' if not k else ' en z = 0,55 m'), 'x en metros · eje a la izquierda')
    rows = []
    for s in subjects:
        f = forms[s]
        j, m = int(np.argmin(np.abs(f['x']-.2))), (f['z'] >= .23) & (f['z'] <= .74)
        rows.append((short(s), COLORS[s], f['z'][m], f['tilt'][m, j]))
    put(4, rows, size, (.23, .74), (-50, 60), zt, [(v, str(v)) for v in (-40, -20, 0, 20, 40, 60)], 'Inclinación de la normal en x = 0,2 m · grados', 'altura en metros · positivo mira hacia arriba')
    rows = []
    for s in subjects[1:]:
        f, r = forms[s], forms['v022']
        i, m = int(np.argmin(np.abs(f['z']-.35))), f['x'] <= .82
        rows.append((short(s), COLORS[s], f['x'][m], 1000*(r['y']-f['y'])[i][m]))
    put(5, rows, size, (0, .82), (-45, 20), xt, [(v, str(v)) for v in (-40, -20, 0, 20)], 'Avance frente a v022 en z = 0,35 m · mm', 'x en metros · negativo: más hundido')
    page = page.crop((0, 0, 1500, top+3*(size[1]+16)+8))
    page.save(out)
    return out.name


def paths_sheet(out, seq, subjects):
    """Trayectoria de cada región brillante sobre el frontal desarrollado, fotograma a fotograma."""
    left, wide, high, gap = 24, 440, 172, 14
    page = Image.new('RGB', (left*2+3*wide+2*gap+60, 130+len(subjects)*(high+gap+26)), base.PAPER)
    pen = ImageDraw.Draw(page)
    pen.text((left, 20), 'Estabilidad temporal sobre la superficie', fill=base.INK, font=base.font(30, 'SemiBold'))
    pen.text((left, 62), 'Cada punto es el centro de una región brillante en un fotograma: de azul (inicio) a amarillo (final). El tamaño crece con el área. Coordenadas del frontal desarrollado.', fill=base.MUTED, font=base.font(17))
    tracks = ('travel-arc-landscape', 'travel-approach', 'sweep-horizontal')
    for k, t in enumerate(tracks):
        pen.text((left+60+k*(wide+gap), 96), TRACKS[t], fill=base.INK, font=base.font(18, 'Medium'))
    for i, s in enumerate(subjects):
        top = 130+i*(high+gap+26)
        pen.text((left, top+high//2), NAMES[s].split(' ·')[0], fill=base.INK, font=base.font(20, 'Medium'))
        for k, t in enumerate(tracks):
            x0, r = left+60+k*(wide+gap), seq[s][t]
            pen.rectangle([x0, top, x0+wide, top+high], fill=(20, 24, 33))
            for g in (-.9, 0, .9):
                gx = x0+(g+1.35)/2.7*wide
                pen.line([gx, top, gx, top+high], fill=(46, 54, 68))
            n = max(1, len(r['perFrame'])-1)
            for f, blobs in enumerate(r['perFrame']):
                q = f/n
                color = tuple(round(a+(b-a)*q) for a, b in zip((57, 135, 229), (245, 205, 70)))
                for u, z, area, _ in blobs:
                    a, b, c = x0+(u+1.35)/2.7*wide, top+high-(z-.20)/.57*high, 1.5+min(6, area**.5/6)
                    pen.ellipse([a-c, b-c, a+c, b+c], outline=color, width=2)
            pen.text((x0, top+high+4), f'{r["regionsPerFrame"]:.1f} regiones por fotograma · {r["appear"]} apariciones'.replace('.', ','), fill=base.MUTED, font=base.font(15))
    page.save(out)
    return out.name


def silhouettes(zones, shot, subject, view):
    a, b = zones['v022'][shot]['car'], zones[subject][shot]['car']
    im = np.full(a.shape+(3,), (20, 24, 33), np.uint8)
    im[a & b] = (120, 130, 150)
    im[base.grow(b & ~a, 2)] = (57, 135, 229)
    im[base.grow(a & ~b, 2)] = (240, 90, 80)
    for k in ('intake', 'duct', 'glassBand'):
        im[zones[subject][shot][k]] = (52, 60, 76)
    return hood.crop(Image.fromarray(im), view)


def field(folder, subject, shot, cam, view):
    """Líneas auxiliares desde el anclaje. Dibujo técnico: no existen en ningún maestro."""
    im = picture(folder, f'frozen-{subject}-{shot}')
    pen, job = ImageDraw.Draw(im), json.loads((folder/f'job-anchor-{subject}.json').read_text())
    w, h = im.size
    k = max(2, w//640)
    for line in job['draw'][cam]:
        for a, b in zip(line, line[1:]):
            if a['clear'] and b['clear'] and a['seen'] and b['seen']:
                pen.line([a['uv'][0]*w, a['uv'][1]*h, b['uv'][0]*w, b['uv'][1]*h], fill=(255, 214, 90), width=k)
            elif not (a['clear'] and b['clear']):
                pen.line([a['uv'][0]*w, a['uv'][1]*h, b['uv'][0]*w, b['uv'][1]*h], fill=(240, 90, 80), width=k)
    u, v = job['cameras'][cam]['uv']
    r = 5*k
    pen.ellipse([u*w-r, v*h-r, u*w+r, v*h+r], outline=(255, 255, 255), width=k)
    return hood.crop(im, view) if view else im


def difference(folder, subject, shot):
    a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.int16) for s in ('v022', subject))
    return Image.fromarray(np.clip(np.abs(a-b)*4, 0, 255).astype(np.uint8))


def sheets(folder, zones, forms, seq, subjects, spec, diagnosis):
    out = folder/'sheets'
    out.mkdir(exist_ok=True)
    made, names, short = [], [NAMES[s] for s in subjects], lambda s: NAMES[s].split(' ·')[0]
    note = 'Luz B3 congelada desde v022, mismas cámaras, materiales y exposición. Solo cambia la geometría.'
    get = lambda pattern: [picture(folder, pattern.format(s)) for s in subjects]

    def put(name, title, text, rows, width=660, columns=names):
        made.append(base.sheet(out/f'bumper-{name}.png', title, text, columns, rows, width))

    def full(shot, ratio=16/9, mode='frozen', subset=subjects, keys=('car',), pad=.02):
        view = box(zones, shot, keys, ratio, pad)
        return [hood.crop(picture(folder, f'{mode}-{s}-{shot}'), view) for s in subset]
    nose = ('fascia', 'glassBand', 'intake', 'duct')
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB').crop((90, 20, 1470, 660))
    tiles = [('Referencia aprobada', reference)]+list(zip(names, full('concept', reference.width/reference.height)))
    made.append(past.grid(out/'bumper-comparison-reference.png', 'Referencia, v022 y candidatos', 'La referencia usa otra cámara, otro entorno, otra pintura y la firma encendida. '+note, tiles, 2, 1060))
    put('comparison-front', 'Vista frontal', note, [('Perspectiva', full('front')), ('Ortográfica', full('front-ortho', 1.5)), ('3/4 delantero', get('frozen-{}-quarter')), ('3/4 bajo', get('frozen-{}-low'))])
    put('comparison-desktop', 'B3 en escritorio', note, [(t, full(s)) for t, s in (('01 escritorio', '01-desktop'), ('02 escritorio', '02-desktop'), ('07 escritorio', '07-desktop'))])
    put('comparison-mobile', 'B3 en móvil', note, [(t, full(s, 1.5)) for t, s in (('01 móvil', '01-mobile'), ('02 móvil', '02-mobile'), ('07 móvil', '07-mobile'))])
    small = lambda s: hood.crop(picture(folder, f'frozen-{s}-01-mobile').resize((390, round(390*picture(folder, f'frozen-{s}-01-mobile').height/picture(folder, f'frozen-{s}-01-mobile').width)), Image.LANCZOS),
                                box(zones, '01-mobile', ratio=1.4))
    big = lambda im: im.resize((im.width*2, im.height*2), Image.LANCZOS)
    put('mobile-reduced', 'Lectura a 390 px de ancho', 'Encuadre 01 móvil reducido a 390 px y ampliado ×2. Brillo al 35 % y reflejo ambiental del 3 % son simulaciones; no sustituyen un teléfono físico.',
        [('Original', [big(small(s)) for s in subjects]), ('Brillo al 35 %', [big(past.dim(small(s))) for s in subjects]), ('Reflejo del 3 %', [big(past.veil(small(s))) for s in subjects])], 560)
    put('center-corners', 'Plano central y esquinas', note, [('Plano central', get('frozen-{}-center')), ('Esquina izquierda', get('frozen-{}-corner-left')), ('Esquina derecha', get('frozen-{}-corner-right'))])
    put('openings-lip', 'Conductos, toma inferior y labio', note, [('Conducto lateral', get('frozen-{}-duct')), ('Toma y labio', get('frozen-{}-lip')), ('Toma y labio, luz neutra', get('neutral-{}-e21c_low'))])
    put('optics-anchor', 'Unión con las ópticas y optical_anchor', 'Líneas amarillas: trayectorias auxiliares libres; rojo: tramo interceptado por la carrocería. Son un dibujo técnico, no partículas ni un efecto propuesto.',
        [('Óptica y parachoques', get('frozen-{}-joint')), ('optical_anchor', get('frozen-{}-anchor')), ('Trayectorias', [field(folder, s, 'anchor', 'e21c_anchor', None) for s in subjects]),
         ('Desde 01 escritorio', [field(folder, s, '01-desktop', 'cam_01_desktop', box(zones, '01-desktop')) for s in subjects])])
    both = subjects[1:]
    rows = []
    for title, shot in (('Frontal ortográfico', 'front-ortho'), ('3/4 delantero', 'quarter'), ('01 escritorio', '01-desktop')):
        view = box(zones, shot, ratio=1.6)
        rows.append((title, [silhouettes(zones, shot, s, view) for s in subjects]))
    put('silhouettes', 'Siluetas y negativos', 'Gris claro: carrocería común con v022. Azul: silueta que se añade. Rojo: silueta que se pierde. Gris oscuro: huecos y ópticas.', rows)
    put('zebra', 'Cebra horizontal y vertical', 'Superficie cromada y entorno de 18 franjas. Franjas continuas y sin islas: reflejo limpio.',
        [(f'{t} · {k}', get(f'zebra-{o}-{{}}-{c}')) for t, o in (('Horizontal', 'horizontal'), ('Vertical', 'vertical')) for k, c in (('3/4', 'e21c_quarter'), ('frontal', 'e21c_front'), ('esquina', 'e21c_corner_left'))])
    put('neutral-gloss', 'Luz neutra y especular', 'Sin B3. Gris mate con luz amplia y negro de rugosidad 0,08 con una tira.',
        [('Neutra · 3/4', get('neutral-{}-e21c_quarter')), ('Neutra · frontal', get('neutral-{}-e21c_front')), ('Especular · 3/4', get('gloss-{}-e21c_quarter')), ('Especular · frontal', get('gloss-{}-e21c_front'))])
    put('raking-light', 'Luz rasante horizontal, vertical y diagonal', 'Sin B3. Gris mate de rugosidad 0,55.',
        [('Horizontal', get('grazing-side-{}-e21c_front')), ('Vertical', get('grazing-top-{}-e21c_quarter')), ('Diagonal', get('grazing-diagonal-{}-e21c_quarter')), ('Diagonal · esquina', get('grazing-diagonal-{}-e21c_corner_left'))])
    made.append(profiles_sheet(out/'bumper-profiles-curvature.png', forms, subjects))
    rows = []
    for title, shot in (('Concepto', 'concept'), ('3/4 delantero', 'quarter'), ('01 móvil', '01-mobile'), ('optical_anchor', 'anchor')):
        rows.append((title, [im for s in both for m in ('frozen', 'recalculated') for im in (full(shot, mode=m, subset=[s]) if shot in ('concept', '01-mobile') else [picture(folder, f'{m}-{s}-{shot}')])]))
    put('frozen-vs-recalculated', 'Luz congelada y recalculada', 'Recalculada: B3 vuelve a trazar sus seis rayos sobre cada candidato.', rows, 440, [f'{s.upper()} · {k}' for s in both for k in ('congelada', 'recalculada')])
    put('secondary-b1', 'Control secundario con B1', 'Luz B1 congelada desde v022. Comprueba que el resultado no depende de B3.',
        [('Concepto', full('concept', mode='secondary')), ('Frontal', full('front', mode='secondary')), ('3/4 delantero', get('secondary-{}-quarter')), ('01 móvil', full('01-mobile', 1.5, 'secondary'))])
    for track, title, picks in (('horizontal', 'Barrido horizontal de una tira vertical', (5, 9, 13, 18, 23, 28)), ('vertical', 'Barrido vertical de una tira horizontal', (6, 12, 17, 22, 27, 32))):
        put('sweep-'+track, title, 'Cámara fija y superficie negra de rugosidad 0,08. Muestra de la secuencia de 36 fotogramas.',
            [(short(s), [picture(folder, f'sweep-{track}-{s}-{i:02d}') for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    picks = (0, 12, 24, 33, 45, 59)
    tall = lambda im: im.crop((0, round(im.height*.37), im.width, round(im.height*.63)))
    put('camera-travel', 'Recorrido frontal con B3 congelada', 'De tres cuartos a tres cuartos opuesto. El lado derecho queda en sombra porque B3 está orientada al izquierdo. Muestra de 60 fotogramas.',
        [(short(s), [picture(folder, f'travel-arc-landscape-{s}-{i:02d}') for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    put('camera-travel-portrait', 'Recorrido frontal en encuadre vertical', 'Mismo arco a 1080 × 1920; se muestra la franja central del cuadro.',
        [(short(s), [tall(picture(folder, f'travel-arc-portrait-{s}-{i:02d}')) for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    picks = (0, 18, 30, 38, 46, 59)
    put('approach', 'Aproximación al anclaje', 'Desde la cámara oficial 01 escritorio hasta optical_anchor. Muestra de 60 fotogramas.',
        [(short(s), [picture(folder, f'travel-approach-{s}-{i:02d}') for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    made.append(paths_sheet(out/'bumper-temporal-stability.png', seq, subjects))
    put('regression-check', 'Comprobación de capó H2, costado D2 y guardabarros', note+' Diferencia con v022 amplificada 4×.',
        [('Capó H2', get('frozen-{}-hood-high')), ('Diferencia', [difference(folder, s, 'hood-high') for s in subjects]), ('Puertas D2', get('frozen-{}-doors')), ('Diferencia', [difference(folder, s, 'doors') for s in subjects]),
         ('Perfil', get('frozen-{}-profile')), ('Diferencia', [difference(folder, s, 'profile') for s in subjects])])
    if diagnosis:
        d = Path(diagnosis)
        shot = lambda case, optic: picture(d, f'{case}--{optic}-quarter')
        # Detalle de la toma con el doble de valor de píxel: solo para leer su interior.
        intake = lambda case: shot(case, 'control').crop((240, 330, 800, 645)).point(lambda v: min(255, v*2))
        tiles = [('v022', shot('v022', 'control')), ('v022 sin toma ni conductos', shot('v022-solid', 'control')), ('v022 con los huecos de P2', shot('v022-openings', 'control')), ('v022 · normales geométricas', shot('v022', 'geometric-normals')),
                 ('v022 · solo front_wrap', shot('v022', 'only-front_wrap')), ('v022 · solo front_turn', shot('v022', 'only-front_turn')), ('v022 · solo corner_wrap', shot('v022', 'only-corner_wrap')), ('v022 · solo front_low', shot('v022', 'only-front_low')),
                 ('v022 · rugosidad 0,15', shot('v022', 'smooth-paint')), ('v022 · rugosidad 0,60', shot('v022', 'rough-paint')), ('P2 · rugosidad 0,15', shot('p2', 'smooth-paint')), ('P2 · solo front_wrap', shot('p2', 'only-front_wrap')),
                 ('P2 completo', shot('p2', 'control')), ('P2 con la planta de v022', shot('p2-plan', 'control')), ('P2 con quiebros de 50 mm', shot('p2-soft', 'control')), ('P2 sin plano hundido', shot('p2-flush', 'control')),
                 *((k, intake(v)) for k, v in (('Toma ×2 · v022', 'v022'), ('Toma ×2 · P2', 'p2'), ('Toma ×2 · P2, fondo a 15 mm', 'p2-backing-fine'), ('Toma ×2 · P2, fondo vertical', 'p2-backing-upright')))]
        made.append(past.grid(out/'bumper-diagnosis.png', 'Diagnóstico por ablación', 'Un factor cada vez, con B3 congelada y cámara 3/4. Filas: huecos y normales, fuentes, pintura, factores de P2 y fondo de la toma (aclarado).', tiles, 4, 660))
    return made


def videos(folder, subjects):
    """Vídeo mudo de diagnóstico, las cuatro versiones juntas. Solo en almacenamiento externo."""
    target = folder/'videos'
    target.mkdir(exist_ok=True)

    def one(track):
        inputs = []
        for s in subjects:
            inputs += ['-framerate', '12', '-i', str(folder/f'{track}-{s}-%02d.png')]
        crop = 'crop=iw:ih*0.30:0:ih*0.35,' if track.endswith('portrait') else ''
        chain = ''.join(f'[{i}:v]{crop}scale=960:-2[v{i}];' for i in range(4))+'[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0'
        path = target/f'{track}.webm'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', chain, '-an', '-c:v', 'libvpx-vp9', '-crf', '32', '-b:v', '0', '-row-mt', '1', str(path)], check=True)
        return track, dict(file=f'videos/{path.name}', bytes=path.stat().st_size, order=subjects)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool:
        return dict(pool.map(one, TRACKS))


def subject_metrics(args):
    folder, s, shots, forms = args
    mesh, anchor = (json.loads((folder/f'job-{k}-{s}.json').read_text()) for k in ('mesh', 'anchor'))
    seen, zones = views(folder, s, shots)
    frozen = json.loads((folder/f'job-frozen-{s}.json').read_text())
    approach = [r for r in json.loads((folder/f'job-travel-{s}.json').read_text())['shots'] if r['path'] == 'approach']
    doors = flank.rings(np.asarray(picture(folder, f'frozen-{s}-doors')), zones['doors']['position'], zones['doors']['paint'])
    anchor.pop('draw')
    row = dict(
        geometry=geometry(forms[s], None if s == 'v022' else forms['v022']), images=seen, mobile=mobile(folder, s, zones), symmetry=flank.symmetry(folder, s),
        triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles']), bounds=mesh['bounds'], state=mesh['state'], anchor=anchor,
        approach=dict(minimumClearanceM=min(r['clearanceM'] for r in approach), anchorHiddenFrames=sum(r['anchorBlocker'] is not None for r in approach)),
        doorRings=dict(count=doors['count'], maxDepth=doors['maxDepth']), frozen=dict(snapshotSha256=frozen['snapshotSha256'], equalToLock=frozen['equalToLock'], absentPieces=frozen['absentPieces']))
    return s, row, zones


def build(folder, diagnosis=None):
    folder = Path(folder)
    take, spec = json.loads((folder/'take.json').read_text()), json.loads((folder/'config/common.json').read_text())
    subjects, shots = take['subjects'], spec['shots']
    result, zones = dict(schemaVersion=1, phase=take['phase'], take=take['take'], subjects={}), {}
    forms = {s: form(folder, s) for s in subjects}
    with ProcessPoolExecutor(4) as pool:
        for s, row, own in pool.map(subject_metrics, [(folder, s, shots, forms) for s in subjects]):
            result['subjects'][s], zones[s] = row, own
    lock = json.loads((folder/'frozen-b3.json').read_text())
    for s in subjects[1:]:
        lights, shift = {r['name']: r for r in json.loads((folder/f'job-recalculated-{s}.json').read_text())['lights']}, {}
        for r in lock['lights']:
            if r.get('ray'):
                n = lights[r['name']]
                shift[r['name']] = dict(movedMm=round(1000*float(np.linalg.norm(np.subtract(r['position'], n['position']))), 1), turnedDeg=round(float(np.abs(np.subtract(r['rotationDeg'], n['rotationDeg'])).max()), 2),
                                        hitMovedMm=round(1000*float(np.linalg.norm(np.subtract(r['ray']['hit'], n['ray']['hit']))), 1), receiver=n['ray']['object'], sameReceiver=n['ray']['object'] == r['ray']['object'])
        result['subjects'][s].update(surface=surface_change(folder, s), pieces=pieces(folder, s), guards=guards(folder, s), optics=optics(folder, s), outside=outside(folder, s, shots, zones), recalculatedLights=shift)
    result['sequences'] = sequences(folder, subjects, spec, forms)
    if diagnosis:
        result['diagnosis'] = json.loads((Path(diagnosis)/'diagnosis.json').read_text())['metrics']
    result['sheets'] = sheets(folder, zones, forms, result['sequences'], subjects, spec, diagnosis)
    result['videos'] = videos(folder, subjects)
    result['reportSha256'] = past.sha(Path(__file__))
    (folder/'metrics.json').write_text(json.dumps(result, indent=1, ensure_ascii=False)+'\n')
    return result


def gallery(folder, diagnosis):
    from previews import encode as webp
    folder = Path(folder)
    take, metrics = (json.loads((folder/k).read_text()) for k in ('take.json', 'metrics.json'))
    if take['status'] != 'complete':
        raise ValueError('Solo una toma completa alimenta la galería')
    out = ASSET/'previews/bumper-refinement'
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
        put(folder/'sheets'/name, name.replace('.png', '.webp'), 'sheet', 1700 if 'zebra' in name else 2400)
    for s in take['subjects']:
        for shot in SINGLES:
            put(folder/f'frozen-{s}-{shot}.png', f'{s}-{shot}.webp', 'render', 1600)
    manifest = dict(schemaVersion=1, phase=take['phase'], take=take['take'], diagnosis=Path(diagnosis).name, set=take['set'], masters=take['masters'], commit=take['commit'], scripts=take['scripts'],
                    reportSha256=past.sha(Path(__file__)), status='Pendiente de decisión del propietario', images=rows, totalBytes=sum(r['bytes'] for r in rows))
    (out/'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False)+'\n')
    return manifest


if __name__ == '__main__':
    if sys.argv[-1] == 'gallery':
        done = gallery(*sys.argv[1:3])
        print(len(done['images']), 'imágenes', done['totalBytes'], 'bytes')
    else:
        done = build(*sys.argv[1:3])
        print(json.dumps(done['sheets']), json.dumps(done['videos']))
