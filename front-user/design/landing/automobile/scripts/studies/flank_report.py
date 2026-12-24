"""Métricas y láminas de E.2.1-B. Python del sistema, sin ejecutar Blender.

    flank_report.py <toma> [<diagnóstico>]           metrics.json y sheets/
    flank_report.py <toma> <diagnóstico> gallery     previews/flank-refinement en Git

Anillo: en la zona de puertas y estribo se inunda la luma desde el borde. Lo que la inundación
no alcanza es una región oscura rodeada de luz por completo; su profundidad es la diferencia
entre el punto más bajo del cerco y el fondo. Una banda clara rellena no tiene hueco y da cero.
Las tres juntas se borran antes por su posición en la carrocería, porque abrirían el cerco. Cada
región lleva su grosor medio en milímetros: S4 es un contorno estrecho y alargado, mientras que
una puerta oscura entre dos planos iluminados también queda cercada y no es un defecto.
Curvatura: segundas derivadas de x(y, z) sobre la rejilla de 5 mm de la piel evaluada, tras una
media de 5 × 5 muestras (25 mm). Compara versiones medidas igual; no acredita Class-A ni G2.
"""
import ast
import hashlib
import heapq
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
import lighting_report as base
import hood_report as hood
import refinement_report as past

NAMES = {'v021': 'v021', 'd1': 'D1 · Continuous Flow', 'd2': 'D2 · Sculpted Tension', 'd3': 'D3 · Minimal Sculpture'}
COLORS = {'v021': (213, 81, 129), 'd1': (0, 131, 0), 'd2': (57, 135, 229), 'd3': (201, 133, 0)}
STATIONS = dict(behindFrontWheel=-.72, frontDoorStart=-.60, frontDoorCentre=-.25, doorMeeting=.26, rearDoorCentre=.65, rearDoorEnd=.95, rearWheelTransition=1.12)
LEVELS = (.27, .35, .45, .55, .65, .75)
SINGLES = ('concept', 'profile', '01-desktop', '01-mobile')
STEP = .005
# Curvatura mínima, en 1/m, para contar la línea inferior como presente.
LINE = 1.5
# Zona de S4: puertas y estribo, por debajo del hombro y entre los pasos de rueda.
ZONE = dict(y=(-.80, 1.20), z=(.215, .74))
SPLIT = .345
# Anillo: hueco alargado y estrecho. Las regiones mayores se registran aparte, como panel oscuro.
RING = dict(thicknessMm=60, elongation=4)
SEAM_MARGIN = .014


def shuts():
    """Recorrido (y, z) de las tres juntas, leído de body.py sin importar bpy."""
    for node in ast.parse((HERE.parent/'body.py').read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'SHUT':
            return ast.literal_eval(node.value)


SHUTS = {k: np.array(v)[::-1] for k, v in shuts().items()}


# ---------------------------------------------------------------- Imagen

def side_zone(position, shell):
    x, y, z = (position[..., i] for i in range(3))
    return shell & (x > .60) & (y > ZONE['y'][0]) & (y < ZONE['y'][1]) & (z > ZONE['z'][0]) & (z < ZONE['z'][1])


def flood(v, zone):
    """Relleno de huecos en grises: nivel mínimo para salir de cada punto hasta el borde de la zona."""
    h, w = v.shape
    level, done, heap = np.full(v.shape, np.inf), ~zone, []
    inner = zone.copy()
    inner[1:-1, 1:-1] &= zone[:-2, 1:-1] & zone[2:, 1:-1] & zone[1:-1, :-2] & zone[1:-1, 2:]
    inner[[0, -1]] = inner[:, [0, -1]] = False
    for i, j in np.argwhere(zone & ~inner):
        level[i, j] = v[i, j]
        done[i, j] = True
        heapq.heappush(heap, (float(v[i, j]), int(i), int(j)))
    while heap:
        t, i, j = heapq.heappop(heap)
        for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
            if 0 <= a < h and 0 <= b < w and not done[a, b]:
                done[a, b] = True
                level[a, b] = max(t, v[a, b])
                heapq.heappush(heap, (float(level[a, b]), a, b))
    return np.where(zone, level-v, 0)


def components(mask):
    seen, out = np.zeros(mask.shape, bool), []
    h, w = mask.shape
    for i, j in np.argwhere(mask):
        if seen[i, j]:
            continue
        seen[i, j], stack, cells = True, [(int(i), int(j))], []
        while stack:
            a, b = stack.pop()
            cells.append((a, b))
            for c, d in ((a-1, b), (a+1, b), (a, b-1), (a, b+1)):
                if 0 <= c < h and 0 <= d < w and mask[c, d] and not seen[c, d]:
                    seen[c, d] = True
                    stack.append((c, d))
        out.append(np.array(cells))
    return out


def without_seams(v, y, z):
    """Sustituye cada junta por la interpolación de sus dos lados, fila a fila."""
    seam = np.any([np.abs(y-np.interp(z, k[:, 1], k[:, 0])) < SEAM_MARGIN for k in SHUTS.values()], axis=0)
    out, x = v.copy(), np.arange(v.shape[1])
    for i in np.nonzero(seam.any(axis=1))[0]:
        good = ~seam[i]
        if good.any():
            out[i, seam[i]] = np.interp(x[seam[i]], x[good], v[i, good])
    return out


def rings(rgb, position, shell, width=900, least=(4, .10), blur=.8):
    """Regiones oscuras cercadas por luz. least: profundidad mínima en luma y como parte del cerco."""
    zone = side_zone(position, shell)
    h, w = zone.shape
    if zone.sum() < 200:
        return None
    im = Image.fromarray(rgb)
    ys, xs = np.nonzero(zone)
    # El recorte incluye un margen para que el suavizado no use píxeles inventados.
    box = max(0, xs.min()-4), max(0, ys.min()-4), min(w, xs.max()+5), min(h, ys.max()+5)
    fit = im.width/w
    full = tuple(round(k*fit) for k in box)
    scale = min(1, width/(full[2]-full[0]))
    size = max(8, round((full[2]-full[0])*scale)), max(8, round((full[3]-full[1])*scale))
    v = past.luma(np.asarray(im.crop(full).resize(size, Image.LANCZOS)))
    pick = lambda a, how: np.asarray(Image.fromarray(np.nan_to_num(a.astype(np.float32))).crop(box).resize(size, how))
    y, z = pick(position[..., 1], Image.BILINEAR), pick(position[..., 2], Image.BILINEAR)
    v = without_seams(v, y, z)
    v = smooth(v, blur)
    small = pick(zone, Image.NEAREST) > .5
    small = np.asarray(Image.fromarray((small*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0
    if small.sum() < 100:
        return None
    # Área real de cada píxel en el plano lateral, para dar grosores en milímetros.
    dy, dz = np.gradient(y), np.gradient(z)
    cell = np.abs(dy[1]*dz[0]-dy[0]*dz[1])*1e6
    depth = flood(v, small)
    rim, found = v+depth, []
    for cells in components((depth >= least[0]) & (depth >= least[1]*rim)):
        i, j = cells.T
        area = float(cell[i, j].sum())
        if len(cells) < 12 or area < 400:
            continue
        k = int(np.argmax(depth[i, j]))
        plane = np.stack([y[i, j], z[i, j]], 1)*1000
        axis = np.linalg.eigh(np.cov(plane.T))[1][:, 1]
        length = float(np.ptp(plane @ axis))
        row = dict(part='estribo' if z[i[k], j[k]] < SPLIT else 'puertas', y=round(float(y[i[k], j[k]]), 2), z=round(float(z[i[k], j[k]]), 2),
                   depth=round(float(depth[i[k], j[k]]), 1), relativePct=round(100*float((depth/np.maximum(rim, 1))[i, j].max()), 1),
                   rimLuma=round(float(rim[i[k], j[k]]), 1), lengthMm=round(length), thicknessMm=round(area/max(length, 1), 1),
                   elongation=round(length**2/max(area, 1), 1), slopeDeg=round(float(np.degrees(np.arctan(axis[1]/axis[0]))), 1) if axis[0] else 90.0)
        row['ring'] = bool(row['thicknessMm'] <= RING['thicknessMm'] and row['elongation'] >= RING['elongation'])
        found.append(row)
    found.sort(key=lambda r: -r['depth']*r['lengthMm'])
    values, only = v[small], [r for r in found if r['ring']]
    door, rocker = v[small & (z >= SPLIT)], v[small & (z < SPLIT)]
    return dict(rings=only, darkPanels=[r for r in found if not r['ring']], count=len(only), maxDepth=max((r['depth'] for r in only), default=0.0),
                totalLengthMm=sum(r['lengthMm'] for r in only),
                p50=round(float(np.percentile(values, 50)), 1), p95=round(float(np.percentile(values, 95)), 1), max=round(float(values.max()), 1),
                doorsMean=round(float(door.mean()), 1), rockerMean=round(float(rocker.mean()), 1) if len(rocker) else None,
                doorsToRocker=round(float(door.mean()/max(rocker.mean(), .5)), 2) if len(rocker) else None)


def smooth(v, sigma):
    """Gauss separable. Pillow no filtra imágenes de coma flotante."""
    r = max(1, int(np.ceil(3*sigma)))
    k = np.exp(-.5*(np.arange(-r, r+1)/sigma)**2)
    k /= k.sum()
    for axis in (0, 1):
        pad = [(r, r) if a == axis else (0, 0) for a in (0, 1)]
        v = np.apply_along_axis(np.convolve, axis, np.pad(v, pad, 'edge'), k, 'valid')
    return v


def ablation(folder, cases, shots):
    """Un proceso por caso; el resultado conserva el orden de CASES."""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as pool:
        return dict(zip(cases, pool.map(ablation_case, [folder]*len(cases), cases, [v[1] for v in cases.values()], [shots]*len(cases))))


def ablation_case(folder, case, optics, shots):
    result = {}
    for shot in shots:
        data = np.load(folder/f'region-{case}-{shot}.npz')
        for optic in optics:
            rgb = np.asarray(Image.open(folder/f'{case}--{optic}-{shot}.png').convert('RGB'))
            result.setdefault(optic, {})[shot] = rings(rgb, data['position'], data['shell'])
    return result


# ---------------------------------------------------------------- Geometría

def shape(folder, subject):
    data = np.load(folder/f'flank-{subject}.npz')
    s = hood.smooth(data['x'])
    xz, xy = np.gradient(s, STEP)
    xzz, xzy = np.gradient(xz, STEP)
    _, xyy = np.gradient(xy, STEP)
    lean = np.degrees(np.arcsin(np.clip(data['normal'][..., 2], -1, 1)))
    turn = np.degrees(np.arcsin(np.clip(data['normal'][..., 1], -1, 1)))
    return dict(y=data['y'], z=data['z'], x=data['x'], xz=xz, xy=xy, xzz=xzz, xyy=xyy, xzy=xzy, lean=lean, turn=turn)


def hollows(t, x, least=.0005):
    """Tramos por debajo de la envolvente convexa del perfil: concavidades y su profundidad."""
    ok = np.isfinite(x)
    t, x = t[ok], x[ok]
    hull = []
    for p in zip(t, x):
        while len(hull) > 1 and (hull[-1][0]-hull[-2][0])*(p[1]-hull[-2][1])-(hull[-1][1]-hull[-2][1])*(p[0]-hull[-2][0]) >= 0:
            hull.pop()
        hull.append(p)
    gap = np.interp(t, *zip(*hull))-x
    out, k = [], 0
    while k < len(gap):
        if gap[k] > least:
            e = k
            while e+1 < len(gap) and gap[e+1] > 1e-9:
                e += 1
            m = k+int(np.argmax(gap[k:e+1]))
            out.append(dict(at=round(float(t[m]), 3), depthMm=round(1000*float(gap[m]), 1), **{'from': round(float(t[k]), 3), 'to': round(float(t[e]), 3)}))
            k = e+1
        else:
            k += 1
    return out


def changes(k, dead=.25):
    """Cambios de signo de la curvatura, sin contar valores por debajo de dead (1/m)."""
    k = k[np.isfinite(k) & (np.abs(k) > dead)]
    return int((np.diff(np.sign(k)) != 0).sum())


def geometry(folder, subject, reference):
    s, sections = shape(folder, subject), {}
    y, z = s['y'], s['z']
    tall = (z >= .235) & (z <= .86)
    for name, at in STATIONS.items():
        j = int(np.argmin(np.abs(y-at)))
        band = (z >= .25) & (z <= .66)
        sections[name] = dict(y=at, hollows=hollows(z[tall], s['x'][tall, j]), signChanges=changes(s['xzz'][tall, j]),
                              maxLeanDeg=round(float(np.nanmax(s['lean'][band, j])), 1), minLeanDeg=round(float(np.nanmin(s['lean'][band, j])), 1),
                              maxConvex=round(float(-np.nanmin(s['xzz'][band, j])), 1), maxConcave=round(float(np.nanmax(s['xzz'][band, j])), 1))
    along = (y >= -.70) & (y <= 1.10)
    length = {f'z{at:.2f}': dict(hollows=hollows(y[along], s['x'][int(np.argmin(np.abs(z-at))), along]),
                                 signChanges=changes(s['xyy'][int(np.argmin(np.abs(z-at))), along])) for at in LEVELS}
    # Línea inferior: camino de mayor convexidad entre estribo y valle. Un salto vertical entre
    # estaciones penaliza, para no confundir la línea con el canto del estribo.
    # Acaba en y = 0,94 m: detrás manda la curvatura del guardabarros, que no es la línea.
    columns, band = np.nonzero((y >= -.72) & (y <= .94))[0], np.nonzero((z >= .305) & (z <= .60))[0]
    power = -s['xzz'][np.ix_(band, columns)]
    jump = 6*np.abs(band[:, None]-band[None, :])
    score, back = power[:, 0], []
    for k in range(1, len(columns)):
        total = score[None, :]-jump
        back.append(total.argmax(axis=1))
        score = total.max(axis=1)+power[:, k]
    way = [int(score.argmax())]
    for step in reversed(back):
        way.append(int(step[way[-1]]))
    way = way[::-1]
    rows = np.array([(y[j], z[band[k]], power[k, i]) for i, (j, k) in enumerate(zip(columns, way))])
    strong = rows[:, 2] > LINE
    fit = np.polyfit(rows[strong, 0], rows[strong, 1], 3) if strong.sum() > 12 else None
    line = dict(medianStrength=round(float(np.median(rows[:, 2])), 1), peakStrength=round(float(rows[:, 2].max()), 1),
                visibleLengthMm=round(1000*STEP*int(strong.sum())),
                heightFrontMid=[round(float(np.interp(a, rows[:, 0], rows[:, 1])), 3) for a in (-.5, .26, .9)],
                deviationFromCubicMm=round(1000*float(np.abs(rows[strong, 1]-np.polyval(fit, rows[strong, 0])).max()), 1) if fit is not None else None,
                largestStepMm=round(1000*float(np.abs(np.diff(rows[strong, 1])).max()), 1) if strong.sum() > 2 else None)
    gy, gz = np.meshgrid(y, z)
    door = (gy > -.72) & (gy < 1.10) & (gz > .23) & (gz < .80)
    rate = np.hypot(*np.gradient(s['xzz'], STEP))
    result = dict(sections=sections, longitudinal=length, line=line,
                  concaveAcrossPct=round(100*float((s['xzz'][door] > .5).mean()), 1),
                  curvatureRateP95=round(float(np.nanpercentile(rate[door], 95)), 1))
    if reference is not None:
        d = 1000*(s['x']-reference['x'])
        ok = np.isfinite(d)

        def stats(m):
            m = m & ok
            return dict(min=round(float(d[m].min()), 2), max=round(float(d[m].max()), 2), meanAbs=round(float(np.abs(d[m]).mean()), 2),
                        areaOver1mmM2=round(float((np.abs(d[m]) > 1).sum())*STEP**2, 3), areaM2=round(float(m.sum())*STEP**2, 3))
        result['deviationMm'] = dict(doorsAndRocker=stats(door), shoulder=stats((gz >= .80) & (gy > -.80) & (gy < 1.30)),
                                     frontFender=stats((gy <= -.80) & (gz > .30)), betweenWheelAndShut=stats((gy > -.86) & (gy <= -.72) & (gz < .80)),
                                     rearFender=stats((gy >= 1.10) & (gz > .25)))
    return result, s, rows


def pieces(folder, subject):
    """Todo lo que no es el costado: malla por malla, frente a v021."""
    a, b = np.load(folder/'cloud-v021.npz'), np.load(folder/f'cloud-{subject}.npz')
    moved, equal = {}, 0
    for k in a:
        if a[k].shape != b[k].shape:
            moved[k] = dict(vertices=[len(a[k]), len(b[k])])
            continue
        d = 1000*float(np.linalg.norm(a[k]-b[k], axis=1).max()) if len(a[k]) else 0
        if d >= .01:
            moved[k] = dict(maxMm=round(d, 2))
        else:
            equal += 1
    return dict(unchanged=equal, moved=moved, missing=sorted(set(a.files) ^ set(b.files)))


def hood_guard(folder, subject):
    """Capó H2: diferencia de altura en la rejilla de 5 mm de E.2.1-A."""
    a, b = (np.load(folder/f'grid-{s}.npz') for s in ('v021', subject))
    d = 1000*np.abs(a['z']-b['z'])
    panel = hood.inside(a['x'], a['y']) & np.isfinite(d)
    top = np.isfinite(d) & (np.nan_to_num(a['z']) > .78)
    tilt = np.degrees(np.arccos(np.clip((a['normal']*b['normal']).sum(axis=-1), -1, 1)))
    return dict(hoodMaxMm=round(float(d[panel].max()), 3), topMaxMm=round(float(d[top].max()), 3), hoodNormalMaxDeg=round(float(np.nanmax(tilt[panel])), 3))


def symmetry(folder, subject, cell=.001):
    """Distancia de cada vértice de la piel izquierda al reflejo del lado derecho."""
    p = np.load(folder/f'cloud-{subject}.npz')['skin_reference'].astype(np.float64)
    left, right = p[p[:, 0] > 1e-4], p[p[:, 0] < -1e-4]*(-1, 1, 1)
    table = {}
    for v in right:
        table.setdefault(tuple(np.floor(v/cell).astype(int)), []).append(v)
    around = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]
    worst = 0
    for v in left:
        i, j, k = np.floor(v/cell).astype(int)
        near = [w for a, b, c in around for w in table.get((i+a, j+b, k+c), ())]
        worst = max(worst, float(np.min(np.linalg.norm(np.array(near)-v, axis=1))) if near else 9)
    return dict(left=len(left), right=len(right), maxMm=round(1000*worst, 4))


def joints(folder, subject):
    a, b = np.load(folder/f'flank-{subject}.npz'), np.load(folder/'flank-v021.npz')
    out = {}
    for k in ('front', 'middle', 'rear'):
        p, q = a['seam_'+k], b['seam_'+k]
        d = 1000*(p[:, :3]-q[:, :3])
        fine = np.isfinite(p[:, 3])
        out[k] = dict(measured=int(fine.sum()), of=len(p), axisShiftMaxMm=round(float(np.linalg.norm(d, axis=1).max()), 2),
                      sideViewShiftMaxMm=round(float(np.linalg.norm(d[:, 1:], axis=1).max()), 2),
                      widthMm=[round(float(v), 2) for v in np.percentile(p[fine, 3], (0, 50, 100))],
                      depthMm=[round(float(v), 2) for v in np.percentile(p[fine, 4], (0, 50, 100))],
                      flushStepMaxMm=round(float(p[fine, 5].max()), 2))
    return out


# ---------------------------------------------------------------- Secuencias

def sequence_rings(args):
    folder, name, mask, subject = args
    if mask:
        data = np.load(folder/mask)
        position, shell = data['position'], data['shell']
    else:
        zone = past.regions(folder, f'{subject}-doors', json.loads((folder/f'job-regions-{subject}.json').read_text()))
        position, shell = zone['position'], zone['paint']
    r = rings(np.asarray(Image.open(folder/name).convert('RGB')), position, shell, width=700)
    if r is None:
        return None
    return dict(count=r['count'], depth=r['maxDepth'], length=r['totalLengthMm'], p95=r['p95'], parts=sorted({k['part'] for k in r['rings']}), panels=len(r['darkPanels']))


def sequences(folder, subjects, spec):
    from concurrent.futures import ProcessPoolExecutor
    jobs = []
    for s in subjects:
        for track in spec['sweeps']['tracks']:
            jobs += [((s, 'sweep-'+track, i), (folder, f'sweep-{track}-{s}-{i:02d}.png', None, s)) for i in range(spec['sweeps']['frames'])]
        for path in spec['travel']['paths']:
            jobs += [((s, 'travel-'+path, i), (folder, f'travel-{path}-{s}-{i:02d}.png', f'mask-{path}-{s}-{i:02d}.npz', s)) for i in range(spec['travel']['frames'])]
    with ProcessPoolExecutor(10) as pool:
        rows = list(pool.map(sequence_rings, [j[1] for j in jobs], chunksize=4))
    out = {}
    for ((s, track, i), _), r in zip(jobs, rows):
        out.setdefault(s, {}).setdefault(track, []).append(r)
    for s in out:
        for track, frames in out[s].items():
            valid = [r for r in frames if r]
            out[s][track] = dict(frames=len(frames), measured=len(valid), withRing=sum(r['count'] > 0 for r in valid), withStrongRing=sum(r['depth'] >= 12 for r in valid),
                                 deepest=max((r['depth'] for r in valid), default=0), longestMm=max((r['length'] for r in valid), default=0),
                                 largestStepP95=round(max((abs(a['p95']-b['p95']) for a, b in zip(valid, valid[1:])), default=0), 1),
                                 perFrameDepth=[r['depth'] if r else None for r in frames])
    return out


# ---------------------------------------------------------------- Imágenes fijas

def picture(folder, name):
    return Image.open(folder/f'{name}.png').convert('RGB')


def views(folder, subject, shots):
    job, result, zones = json.loads((folder/f'job-regions-{subject}.json').read_text()), {}, {}
    for shot in shots:
        zones[shot] = past.regions(folder, f'{subject}-{shot}', job)
        z = zones[shot]
        shell = z['paint'] & (z['position'][..., 0] > 0)
        for mode in ('frozen', 'recalculated', 'secondary'):
            if not (folder/f'{mode}-{subject}-{shot}.png').is_file():
                continue
            rgb = np.asarray(picture(folder, f'{mode}-{subject}-{shot}'))
            row = dict(flank=rings(rgb, z['position'], shell))
            if mode == 'frozen':
                v = past.luma(rgb)
                row.update({k: round(float(v[z[k]].mean()), 1) for k in ('car', 'hood', 'doors') if z[k].sum() >= 30})
            result.setdefault(mode, {})[shot] = row
    return result, zones


def sensitivity(folder, subject, zones):
    """La misma toma medida a otras resoluciones, suavizados y umbrales."""
    z, rgb = zones[subject]['concept'], np.asarray(picture(folder, f'frozen-{subject}-concept'))
    shell = z['paint'] & (z['position'][..., 0] > 0)
    cases = dict(width450=dict(width=450), width900=dict(), width1200=dict(width=1200), blur2=dict(blur=2), least2=dict(least=(2, .05)), least8=dict(least=(8, .2)))
    out = {}
    for name, options in cases.items():
        r = rings(rgb, z['position'], shell, **options)
        out[name] = dict(count=r['count'], maxDepth=r['maxDepth'], lengthMm=r['totalLengthMm'], darkPanels=len(r['darkPanels']))
    return out


def outside(folder, subject, shots, zones):
    """Diferencia media de luma frente a v021 fuera del costado, con luz congelada."""
    result = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.float32) for s in ('v021', subject))
        d = np.abs(a-b).mean(axis=2)
        za, zb = zones['v021'][shot], zones[subject][shot]
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('hood', 'windshield', 'roof', 'front', 'frontFender', 'optics', 'signature', 'rims', 'doors'):
            m = za[key] & zb[key]
            row[key] = round(float(d[m].mean()), 2) if m.sum() >= 30 else None
        result[shot] = row
    return result


# ---------------------------------------------------------------- Láminas

def view_box(zones, shot, pad=.02, ratio=16/9, keys=('car',)):
    return hood.around(zones, shot, keys, pad, ratio)


def flank_box(zones, shot, ratio, pad=.02):
    """Recorte común a todas las versiones, ceñido a puertas y estribo."""
    m = np.any([side_zone(z[shot]['position'], z[shot]['paint'] & (z[shot]['position'][..., 0] > 0)) for z in zones.values()], axis=0)
    fake = {'all': {shot: dict(zone=m)}}
    return hood.around(fake, shot, ('zone',), pad, ratio)


def profiles_sheet(out, forms, lines, subjects):
    page = Image.new('RGB', (1500, 2050), base.PAPER)
    pen = ImageDraw.Draw(page)
    pen.text((24, 20), 'Perfiles y curvatura de puertas y estribo', fill=base.INK, font=base.font(30, 'SemiBold'))
    pen.text((24, 62), 'Rejilla de 5 mm sobre la piel evaluada, media de 25 mm. Mapas: costado izquierdo, morro a la izquierda. Azul convexo, gris plano, rojo cóncavo.', fill=base.MUTED, font=base.font(17))
    first = forms[subjects[0]]
    keep_y, keep_z = (first['y'] >= -.80) & (first['y'] <= 1.25), (first['z'] >= .20) & (first['z'] <= .95)
    for i, s in enumerate(subjects):
        im = hood.diverging(forms[s]['xzz'][np.ix_(keep_z, keep_y)][::-1], 8)
        im = im.resize((714, round(im.height*714/im.width)), Image.BICUBIC)
        x, y = 24+(i % 2)*738, 104+(i//2)*(im.height+38)
        pen.text((x, y), NAMES[s]+' · curvatura vertical ±8 1/m', fill=base.INK, font=base.font(18, 'Medium'))
        page.paste(im, (x, y+28))
    top, size = 104+2*(im.height+38)+8, (714, 380)
    zt = [(v, f'{v:.1f}'.replace('.', ',')) for v in (.3, .4, .5, .6, .7, .8)]
    for i, (name, at) in enumerate((('Centro de la puerta delantera', STATIONS['frontDoorCentre']), ('Encuentro entre puertas', STATIONS['doorMeeting']), ('Centro de la puerta trasera', STATIONS['rearDoorCentre']))):
        rows = []
        for s in subjects:
            f = forms[s]
            j, m = int(np.argmin(np.abs(f['y']-at))), (f['z'] >= .22) & (f['z'] <= .86)
            rows.append((NAMES[s].split(' ·')[0], COLORS[s], f['z'][m], 1000*f['x'][m, j]))
        page.paste(hood.chart(rows, size, (.22, .86), (835, 905), zt, [(v, str(v)) for v in range(840, 901, 20)], f'{name} · y = {str(at).replace(".", ",")} m · saliente en mm',
                              'altura en metros · estribo a la izquierda'), (24+(i % 2)*738, top+(i//2)*(size[1]+16)))
    yt = [(v, f'{v:.1f}'.replace('.', ',')) for v in (-.5, 0, .5, 1.0)]
    rows = []
    for s in subjects:
        f = forms[s]
        band, m = (f['z'] >= .25) & (f['z'] <= .66), (f['y'] >= -.72) & (f['y'] <= 1.12)
        rows.append((NAMES[s].split(' ·')[0], COLORS[s], f['y'][m], np.nanmax(f['lean'][np.ix_(band, m)], axis=0)))
    page.paste(hood.chart(rows, size, (-.72, 1.12), (0, 32), yt, [(v, str(v)) for v in (0, 10, 20, 30)], 'Inclinación máxima hacia arriba de la normal (grados)', 'y en metros · morro a la izquierda'), (762, top+size[1]+16))
    rows = [(NAMES[s].split(' ·')[0], COLORS[s], lines[s][:, 0], np.where(lines[s][:, 2] > LINE, 1000*lines[s][:, 1], np.nan)) for s in subjects]
    page.paste(hood.chart(rows, size, (-.72, 1.12), (280, 620), yt, [(v, str(v)) for v in (300, 400, 500, 600)], 'Recorrido de la línea inferior donde supera 1,5 1/m · altura en mm', 'y en metros · morro a la izquierda'), (24, top+2*(size[1]+16)))
    rows = [(NAMES[s].split(' ·')[0], COLORS[s], lines[s][:, 0], lines[s][:, 2]) for s in subjects]
    page.paste(hood.chart(rows, size, (-.72, 1.12), (0, 25), yt, [(v, str(v)) for v in (0, 5, 10, 15, 20)], 'Fuerza de la línea inferior (1/m)', 'y en metros · morro a la izquierda'), (762, top+2*(size[1]+16)))
    page = page.crop((0, 0, 1500, top+3*(size[1]+16)+8))
    page.save(out)
    return out.name


def persistence_sheet(out, seq, subjects):
    page = Image.new('RGB', (1500, 900), base.PAPER)
    pen = ImageDraw.Draw(page)
    pen.text((24, 20), 'Persistencia del anillo en las secuencias', fill=base.INK, font=base.font(30, 'SemiBold'))
    pen.text((24, 62), 'Profundidad del hueco oscuro cercado por luz, en luma de pantalla. Cero: ningún reflejo cerrado y estrecho en puertas o estribo.', fill=base.MUTED, font=base.font(17))
    titles = {'sweep-longitudinal': 'Barrido longitudinal', 'sweep-vertical': 'Barrido vertical', 'travel-landscape': 'Cámara con B3 · horizontal', 'travel-portrait': 'Cámara con B3 · vertical'}
    for i, (track, title) in enumerate(titles.items()):
        rows, n = [], 0
        for s in subjects:
            v = [np.nan if k is None else k for k in seq[s][track]['perFrameDepth']]
            n = len(v)
            rows.append((NAMES[s].split(' ·')[0], COLORS[s], np.arange(n)+1, v))
        high = max(10, max(np.nanmax(r[3]) for r in rows)*1.08)
        step = 50 if high > 120 else 20 if high > 45 else 10 if high > 22 else 5
        page.paste(hood.chart(rows, (714, 380), (1, n), (0, high), [(k, str(k)) for k in range(6, n+1, 6)], [(k, str(k)) for k in range(0, int(high)+1, step)], title, 'fotograma'),
                   (24+(i % 2)*738, 100+(i//2)*396))
    page.save(out)
    return out.name


def sheets(folder, zones, forms, lines, seq, subjects, spec):
    out = folder/'sheets'
    out.mkdir(exist_ok=True)
    made, names = [], [NAMES[s] for s in subjects]
    get = lambda pattern: [picture(folder, pattern.format(s)) for s in subjects]
    reference = Image.open(ASSET/'references/automobile-B-concept.png').convert('RGB')
    note = 'Luz B3 congelada, mismas cámaras, materiales y exposición. Solo cambia la geometría.'

    def put(name, title, text, rows, width=660, columns=names):
        made.append(base.sheet(out/f'flank-{name}.png', title, text, columns, rows, width))

    def full(shot, ratio=16/9, mode='frozen', subset=subjects):
        box = view_box(zones, shot, ratio=ratio)
        return [hood.crop(picture(folder, f'{mode}-{s}-{shot}'), box) for s in subset]

    def near(shot, ratio=2.0, mode='frozen', subset=subjects, pad=.02):
        box = flank_box(zones, shot, ratio, pad)
        return [hood.crop(picture(folder, f'{mode}-{s}-{shot}'), box) for s in subset]
    view = reference.crop((90, 20, 1470, 660))
    ratio = view.width/view.height
    tiles = [('Referencia aprobada', view)]+list(zip(names, full('concept', ratio)))
    made.append(past.grid(out/'flank-comparison-reference.png', 'Referencia, v021 y candidatos', 'La referencia usa otra cámara, otro entorno, otra pintura y la firma encendida. '+note, tiles, 2, 1060))
    put('comparison-profile', 'Perfil lateral ortográfico', 'Primera fila con B3 congelada; las otras dos, en gris mate sin B3.',
        [('B3', get('frozen-{}-profile')), ('Difusa neutra', get('neutral-{}-e21b_profile')), ('Rasante vertical', get('grazing-vert-{}-e21b_profile'))])
    put('comparison-desktop', 'B3 en escritorio', note, [(t, full(s)) for t, s in (('01 escritorio', '01-desktop'), ('02 escritorio', '02-desktop'), ('07 escritorio', '07-desktop'))])
    put('comparison-mobile', 'B3 en móvil', note, [(t, full(s, 1.5)) for t, s in (('01 móvil', '01-mobile'), ('02 móvil', '02-mobile'), ('07 móvil', '07-mobile'))])
    put('s4-before-after', 'Reflejos S4 en puertas y estribo', note, [('Concepto', near('concept')), ('01 móvil', near('01-mobile')), ('3/4 delantero', near('front-quarter')), ('02 escritorio', near('02-desktop'))])
    put('surface-line-rocker', 'Superficie central, línea inferior y estribo', note,
        [('Ambas puertas', get('frozen-{}-doors')), ('Lateral a baja altura', full('low')), ('Estribo', get('frozen-{}-rocker')), ('3/4 trasero', full('rear-quarter'))])
    put('transitions', 'Juntas y transiciones con los guardabarros', note,
        [('Aleta, junta y puerta delanteras', get('frozen-{}-shut-front')), ('Encuentro entre puertas', get('frozen-{}-shut-middle')), ('Puerta y guardabarros traseros', get('frozen-{}-rear-fender'))])
    put('zebra', 'Cebra horizontal y vertical', 'Superficie cromada y entorno de 18 franjas. Franjas suaves y sin islas: reflejo limpio.',
        [(f'{t} · {k}', get(f'zebra-{o}-{{}}-{c}')) for t, o in (('Horizontal', 'horizontal'), ('Vertical', 'vertical')) for k, c in (('puertas', 'e21b_doors'), ('perfil', 'e21b_profile'))])
    put('raking-light', 'Luz rasante', 'Sin B3. Gris mate de rugosidad 0,55.',
        [('Longitudinal · puertas', get('grazing-long-{}-e21b_doors')), ('Longitudinal · perfil', get('grazing-long-{}-e21b_profile')), ('Vertical · puertas', get('grazing-vert-{}-e21b_doors'))])
    put('neutral-gloss', 'Luz neutra y especular', 'Sin B3. Gris mate con luz amplia y negro de rugosidad 0,08 con una tira.',
        [('Difusa · 3/4 delantero', get('neutral-{}-e21b_front_quarter')), ('Especular · 3/4 delantero', get('gloss-{}-e21b_front_quarter')), ('Especular · puertas', get('gloss-{}-e21b_doors'))])
    made.append(profiles_sheet(out/'flank-profiles-curvature.png', forms, lines, subjects))
    both, rows = subjects[1:], []
    for title, shot in (('Concepto', 'concept'), ('01 escritorio', '01-desktop'), ('01 móvil', '01-mobile')):
        rows.append((title, [im for s in both for m in ('frozen', 'recalculated') for im in full(shot, mode=m, subset=[s])]))
    put('frozen-vs-recalculated', 'Luz congelada y recalculada', 'Recalculada: el sistema original de B3 vuelve a trazar sus rayos sobre cada candidato.', rows, 440,
        [f'{s.upper()} · {k}' for s in both for k in ('congelada', 'recalculada')])
    put('secondary-b1', 'Control secundario con B1', 'Luz B1 congelada desde v021. Comprueba que el resultado no depende de B3.',
        [('Concepto', full('concept', mode='secondary')), ('01 móvil', full('01-mobile', 1.5, 'secondary')), ('Ambas puertas', get('secondary-{}-doors'))])
    short = lambda s: NAMES[s].split(' ·')[0]
    for track, title, picks in (('longitudinal', 'Barrido longitudinal de una tira', (4, 9, 13, 17, 21, 26)), ('vertical', 'Barrido vertical de una tira', (2, 7, 11, 15, 20, 27))):
        put('sweep-'+track, title, 'Cámara fija y superficie negra de rugosidad 0,08. Muestra de la secuencia de 36 fotogramas.',
            [(short(s), [picture(folder, f'sweep-{track}-{s}-{i:02d}') for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    picks = (0, 9, 18, 25, 32, 47)
    put('camera-travel', 'Movimiento de cámara con B3 congelada', 'De tres cuartos a perfil en arco continuo. Muestra de la secuencia de 48 fotogramas.',
        [(short(s), [picture(folder, f'travel-landscape-{s}-{i:02d}') for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    tall = lambda im: im.crop((0, round(im.height*.36), im.width, round(im.height*.64)))
    put('camera-travel-portrait', 'Movimiento de cámara en encuadre vertical', 'Mismo arco a 1080 × 1920; se muestra la franja central del cuadro.',
        [(short(s), [tall(picture(folder, f'travel-portrait-{s}-{i:02d}')) for i in picks]) for s in subjects], 440, [f'Fotograma {i+1}' for i in picks])
    made.append(persistence_sheet(out/'flank-ring-persistence.png', seq, subjects))
    change = lambda shot: [hood_difference(folder, s, shot) for s in subjects]
    put('regression-check', 'Comprobación de regresiones y capó H2', note+' Diferencia con v021 amplificada 4×.',
        [('Capó H2', get('frozen-{}-hood-high')), ('Diferencia', change('hood-high')), ('Concepto', get('frozen-{}-concept')), ('Diferencia', change('concept')),
         ('3/4 trasero', get('frozen-{}-rear-quarter')), ('Diferencia', change('rear-quarter'))])
    return made


def hood_difference(folder, subject, shot):
    a, b = (np.asarray(picture(folder, f'frozen-{s}-{shot}'), np.int16) for s in ('v021', subject))
    return Image.fromarray(np.clip(np.abs(a-b)*4, 0, 255).astype(np.uint8))


def videos(folder, subjects):
    """Vídeo mudo de diagnóstico, una fila por versión y secuencia. Solo en almacenamiento externo."""
    target = folder/'videos'
    target.mkdir(exist_ok=True)
    rows = {}
    for track in ('sweep-longitudinal', 'sweep-vertical', 'travel-landscape', 'travel-portrait'):
        inputs, labels = [], ''
        for s in subjects:
            inputs += ['-framerate', '12', '-i', str(folder/f'{track}-{s}-%02d.png')]
        crop = 'crop=iw:ih*0.34:0:ih*0.33,' if track.endswith('portrait') else ''
        chain = ''.join(f'[{i}:v]{crop}scale=960:-2[v{i}];' for i in range(len(subjects)))
        tags = ''.join(f'[v{i}]' for i in range(len(subjects)))
        layout = 'hstack=2' if len(subjects) == 2 else 'xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0'
        path = target/f'{track}.webm'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', chain+tags+layout, '-an', '-c:v', 'libvpx-vp9', '-crf', '32', '-b:v', '0', '-row-mt', '1', str(path)], check=True)
        rows[track] = dict(file=f'videos/{path.name}', bytes=path.stat().st_size, order=subjects)
    return rows


def build(folder, diagnosis=None):
    folder = Path(folder)
    take, spec = json.loads((folder/'take.json').read_text()), json.loads((folder/'config/common.json').read_text())
    subjects, shots = take['subjects'], spec['shots']
    result, forms, lines, zones, reference = dict(schemaVersion=1, phase=take['phase'], take=take['take'], subjects={}), {}, {}, {}, None
    for s in subjects:
        mesh, own = (json.loads((folder/f'job-{k}-{s}.json').read_text()) for k in ('mesh', 'flank'))
        geo, forms[s], lines[s] = geometry(folder, s, reference)
        reference = reference or forms[s]
        seen, zones[s] = views(folder, s, shots)
        frozen = json.loads((folder/f'job-frozen-{s}.json').read_text())
        result['subjects'][s] = dict(geometry=geo, images=seen, sensitivity=sensitivity(folder, s, zones), handles=own['handles'], joints=joints(folder, s), symmetry=symmetry(folder, s),
                                     triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles']), bounds=mesh['bounds'], anchor=mesh['anchor'], state=mesh['state'],
                                     frozen=dict(snapshotSha256=frozen['snapshotSha256'], equalToLock=frozen['equalToLock']))
    lock = json.loads((folder/'frozen-b3.json').read_text())
    for s in subjects[1:]:
        lights, shift = {r['name']: r for r in json.loads((folder/f'job-recalculated-{s}.json').read_text())['lights']}, {}
        for r in lock['lights']:
            if r.get('ray'):
                n = lights[r['name']]
                shift[r['name']] = dict(movedMm=round(1000*float(np.linalg.norm(np.subtract(r['position'], n['position']))), 1),
                                        turnedDeg=round(float(np.abs(np.subtract(r['rotationDeg'], n['rotationDeg'])).max()), 2))
        result['subjects'][s].update(pieces=pieces(folder, s), hoodGuard=hood_guard(folder, s), outside=outside(folder, s, shots, zones), recalculatedLights=shift)
    result['sequences'] = sequences(folder, subjects, spec)
    # Control: v021 con esta puesta en escena frente a H2 en la toma final de E.2.1-A.
    old = folder.parents[2]/'hood-refinement/takes'/spec['baseline']['historicalTake']
    if take['quality'] == 'review':
        result['historicalControl'] = {}
        for shot in shots:
            if (old/f'recalculated-h2-{shot}.png').is_file():
                d = np.abs(np.subtract(*(np.asarray(Image.open(p).convert('RGB'), np.int16) for p in (old/f'recalculated-h2-{shot}.png', folder/f'frozen-v021-{shot}.png'))))
                result['historicalControl'][shot] = dict(meanAbsolute=round(float(d.mean()), 4), max=int(d.max()))
    if diagnosis:
        result['diagnosis'] = json.loads((Path(diagnosis)/'diagnosis.json').read_text())['metrics']
    result['sheets'] = sheets(folder, zones, forms, lines, result['sequences'], subjects, spec)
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
    out = ASSET/'previews/flank-refinement'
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
