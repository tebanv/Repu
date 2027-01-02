"""Métricas y láminas de E.2.1-C.4. Python del sistema, sin ejecutar Blender.

    rear_end_report.py <toma> [<diagnóstico>]        metrics.json, sheets/ y videos/
    rear_end_report.py <toma> <diagnóstico> gallery  previews/rear-bumper-refinement en Git

Mismo procedimiento que rear_arch_report.py, medido en el parachoques trasero desarrollado: s es la
distancia desde el centro siguiendo la planta; z, la altura; h, el avance sobre un contorno común a todas
las versiones. Rejilla de 5 mm y media de 25 mm. «Lóbulos»: anillos cerrados de la cebra calculada desde
la cámara de la zaga. «Grano»: detalle de 2 a 8 píxeles, en niveles de luma. No acredita G2 ni Clase A.
"""
import ast
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]/'validation'), str(HERE)]
import rear_arch_report as arch
from rear_arch_report import base, bumper, flank, hood, past, picture, seam, smooth

BASE, STEP, AXLE, WHEEL, OPENING = 'v025', arch.STEP, arch.AXLE, arch.WHEEL, arch.OPENING
NAMES = {'v025': 'v025', 'rb1': 'RB1 · Refined Minimalism', 'rb2': 'RB2 · Sculpted Balance', 'rb3': 'RB3 · Architectural Rear'}
COLORS = {'v025': (213, 81, 129), 'rb1': (0, 131, 0), 'rb2': (57, 135, 229), 'rb3': (201, 133, 0)}
# Contorno del portón, de body.HATCH, y esquina de la planta: de la oblicua al flanco.
HATCH = np.array([(0, .728), (.30, .729), (.56, .734), (.690, .756), (.752, .806), (.772, .870), (.776, .920)])
STATIONS = (0, .20, .40, .55, .65, .72, .80, .88, .96)
TRACKS = dict(arch.TRACKS, **{'travel-near': 'Recorrido próximo a la zaga'})


def hatch(x):
    return np.where(np.abs(x) < HATCH[-1, 0], np.interp(np.abs(x), HATCH[:, 0], HATCH[:, 1]), 9)


def panel(x, y, z, margin=0):
    """Parachoques trasero pintado o en moldura: bajo el portón y tras la aleta."""
    return (y > seam(z)+margin) & (z < hatch(x)-margin) & (z < .925-margin)


# ---------------------------------------------------------------- Geometría

def form(folder, s):
    d = np.load(folder/f'rear-{s}.npz')
    a, z, h = d['s'], d['z'], d['h']
    f, n = smooth(h), d['normal']
    dz = np.gradient(f, STEP, axis=0)
    ss, zz = np.meshgrid(a, z)
    x, y = d['spot'][None, :, 0]+h*d['out'][None, :, 0], d['spot'][None, :, 1]+h*d['out'][None, :, 1]
    # Giro de la normal en planta y su variación por metro de chapa: curvatura horizontal.
    turn = smooth(np.degrees(np.arctan2(n[..., 0], n[..., 1])))
    along = np.hypot(np.gradient(smooth(x), STEP, axis=1), np.gradient(smooth(y), STEP, axis=1))*STEP
    skin = np.isfinite(h) & (np.hypot(y-AXLE, np.maximum(0, zz-WHEEL)) > OPENING+.010) & (y > AXLE)
    return dict(s=a, z=z, h=h, f=f, ss=ss, zz=zz, x=x, y=y, normal=n, skin=skin, slope=-np.degrees(np.arctan(dz)), turn=turn,
                rise=np.gradient(dz, STEP, axis=0)/(1+dz**2)**1.5, run=np.radians(np.gradient(turn, axis=1))/np.maximum(along, 1e-4))


def lobes(f, zone, eye=(3.4, 5.6, 1.05)):
    """Anillos cerrados de la cebra: puntos donde el reflejo deja de avanzar y vuelve."""
    p = np.stack([f['x'], f['y'], f['zz']], -1)
    way = p-np.array(eye)
    way /= np.linalg.norm(way, axis=-1, keepdims=True)
    back = way-2*(way*f['normal']).sum(-1, keepdims=True)*f['normal']
    out, r = {}, 6
    for name, field in (('vertical', np.degrees(np.arctan2(back[..., 0], -back[..., 1]))), ('horizontal', np.degrees(np.arcsin(np.clip(back[..., 2], -1, 1))))):
        spots = []
        for i, j in zip(*np.nonzero(zone)):
            own = field[i-r:i+r+1, j-r:j+r+1]
            if own.shape == (2*r+1, 2*r+1) and np.isfinite(own).all() and np.ptp(own) < 180 and field[i, j] in (own.min(), own.max()):
                spots.append(dict(s=round(float(f['s'][j]), 3), z=round(float(f['z'][i]), 3), turnDeg=round(float(np.ptp(own)), 1)))
        out[name] = spots
    return out


def geometry(f, ref, spec=None):
    z, rows = f['z'], {}
    face = (z > .40) & (z < .70)
    for q in STATIONS:
        j = int(np.argmin(np.abs(f['s']-q)))
        line, bend, tilt = f['f'][:, j], f['rise'][:, j], f['slope'][:, j]
        ok = f['skin'][:, j]
        top, low = ok & (z > .58) & (z < .76), ok & (z > .24) & (z < .40)
        out = np.where(ok & face, line, -9)
        rows[f's{round(1000*q)}'] = dict(peakZ=round(float(z[np.argmax(out)]), 3) if (ok & face).any() else None, lineZ=round(float(z[top][np.argmin(bend[top])]), 3) if top.any() else None,
                                         linePerM=round(float(-bend[top].min()), 1) if top.any() else None, undercutDeg=round(float(-tilt[low].min()), 1) if low.any() else None,
                                         faceLeanDeg=round(float(np.median(tilt[ok & (z > .46) & (z < .62)])), 1) if (ok & (z > .46) & (z < .62)).any() else None)
    # Sin el borde superior ni el bajo, que no son del diseño.
    zone = f['skin'] & panel(f['x'], f['y'], f['zz'], .010) & (f['zz'] > .42)
    corner = zone & (f['ss'] > .62)
    wing = zone & (f['ss'] > .80) & (f['zz'] > .44)
    jump = np.hypot(np.gradient(f['rise'], STEP, axis=0), np.gradient(f['run'], STEP, axis=1))
    span = [r for k, r in rows.items() if int(k[1:]) <= 800]
    drift = lambda key: round(1000*(max(r[key] for r in span)-min(r[key] for r in span)))
    out = dict(sections=rows, peakDriftMm=drift('peakZ'), lineDriftMm=drift('lineZ'), cornerCurvatureP99PerM=dict(vertical=round(float(np.percentile(np.abs(f['rise'][corner]), 99)), 2), horizontal=round(float(np.percentile(np.abs(f['run'][corner]), 99)), 2)),
               cornerJumpP99=round(float(np.percentile(jump[corner], 99))), flankConcavePct=round(100*float((f['run'][wing] < -.15).mean()), 1),
               flankConcaveMaxPerM=round(float(max(0, -f['run'][wing].min())), 2), maxHalfWidthMm=round(1000*float(np.nanmax(np.where(f['skin'], f['x'], np.nan))), 1), lobes=lobes(f, zone))
    # Sobre z 0,66 los anillos son del quiebro superior y de la repisa; debajo, ondulaciones de la cara.
    out['faceLobes'] = {k: sum(p['z'] < .66 for p in v) for k, v in out['lobes'].items()}
    # Esquina: avance en la diagonal de la planta, a la altura de la cara y del volumen inferior.
    for key, q in (('face', .55), ('lower', .32)):
        i = int(np.argmin(np.abs(z-q)))
        out[key+'DiagonalMm'] = round(1000*float(np.nanmax((f['x'][i]+f['y'][i]-AXLE)/np.sqrt(2))), 1)
    if ref is not None:
        d = 1000*(f['h']-ref['h'])
        turned = np.degrees(np.arccos(np.clip((f['normal']*ref['normal']).sum(-1), -1, 1)))
        m = f['skin'] & ref['skin'] & panel(ref['x'], ref['y'], f['zz'])
        out['change'] = dict(minMm=round(float(d[m].min()), 1), maxMm=round(float(d[m].max()), 1), meanAbsMm=round(float(np.abs(d[m]).mean()), 1), p95AbsMm=round(float(np.percentile(np.abs(d[m]), 95)), 1),
                             normalP95Deg=round(float(np.nanpercentile(turned[m], 95)), 1), areaOver1mmCm2=round(float((np.abs(d[m]) > 1).sum())*.25))
    return out


def guards(folder, s):
    """Lo que no debe moverse. Piel sin huecos: misma topología, vértice a vértice. Piezas: evaluadas."""
    a, b = np.load(folder/f'cloud-{BASE}.npz'), np.load(folder/f'cloud-{s}.npz')
    p, q = a['skin_reference'].astype(float), b['skin_reference'].astype(float)
    d = 1000*np.linalg.norm(p-q, axis=1)
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    own = panel(p[:, 0], y, z)
    where = dict(porton=(y > 1.70) & (z > hatch(x)+.003) & (z < 1.02), aletaR2=(x > .60) & (y > .98) & (y < seam(z)) & (z > .42) & (z < 1.02), pasoTrasero=(x > .60) & (y > .98) & (z < .622) & (z > .30) & (y < AXLE+.27),
                 bajo=(y > 1.6) & (z < .195), puertaD2=(x > .60) & (y > -.80) & (y < .98) & (z > .36), aletaF2=(y < -.80) & (y > -1.70) & (x > .60), parachoquesP2=y < -1.64, capoH2=(x < .70) & (z > .78) & (y < -.86))
    moved, pieces, equal = np.nonzero(d > .05)[0], {}, 0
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
    f, g = (np.load(folder/f'rear-{k}.npz') for k in (BASE, s))
    tilt = np.degrees(np.arccos(np.clip((f['normal']*g['normal']).sum(-1), -1, 1)))
    fx, fy = f['spot'][None, :, 0]+f['h']*f['out'][None, :, 0], f['spot'][None, :, 1]+f['h']*f['out'][None, :, 1]
    fz = np.repeat(f['z'][:, None], len(f['s']), 1)
    zones = dict(porton=(fz > hatch(fx)+.004) & (fz < .99), aletaR2=(fy < seam(fz)-.004) & (fz > .63) & (fz < .99))
    lean = {k: dict(p99Deg=round(float(np.nanpercentile(tilt[m], 99)), 2), maxDeg=round(float(np.nanmax(tilt[m])), 2)) for k, m in zones.items()}
    return dict(skin={k: dict(maxMm=round(float(d[m].max()), 4), p99Mm=round(float(np.percentile(d[m], 99)), 4)) for k, m in where.items()}, normals=lean, movedInsideBumperPct=round(100*float(own[moved].mean()), 2),
                movedBox=dict(y=[round(float(y[moved].min()), 3), round(float(y[moved].max()), 3)], z=[round(float(z[moved].min()), 3), round(float(z[moved].max()), 3)]),
                pieces=dict(equal=equal, changed=pieces, missing=sorted(set(a.files) ^ set(b.files))))


# ---------------------------------------------------------------- Imagen

def masks(folder, slug, job):
    z = past.regions(folder, slug, job)
    p, part = z['position'], np.load(folder/f'region-{slug}.npz')['part']
    x, y, h = p[..., 0], p[..., 1], p[..., 2]
    names = [None]+job['objects']
    named = lambda key: np.isin(part, [i for i, n in enumerate(names) if n and key(n)])
    z['bumper'] = z['paint'] & panel(x, y, h) & (h > .20)
    z['hatch'] = z['paint'] & (y > 1.60) & (h > hatch(x)) & (h < 1.10)
    z['haunch'] = z['paint'] & (np.abs(x) > .55) & arch.panel(y, h) & (h > .42) & (h < .96)
    z['trim'] = named(lambda n: n in ('rear_valance', 'rear_diffuser', 'plate_blank'))
    z['tail'] = named(lambda n: n.startswith(('light_tail', 'tail_housing')))
    # branches y light leen «fender»: aquí es la zona estudiada.
    z['fender'] = z['bumper']
    return z


def mobile(folder, s, zones):
    """Simulación de pantalla a 360, 390 y 430 px: cocientes de luminancia entre zonas vecinas."""
    out = {}
    for shot in ('01-mobile', '02-mobile', '07-mobile'):
        im, z = picture(folder, f'frozen-{s}-{shot}'), zones[shot]
        for width in (360, 390, 430):
            size = width, round(im.height*width/im.width)
            own = {k: np.asarray(Image.fromarray((z[k]*255).astype(np.uint8)).resize(size, Image.BOX)) > 127 for k in ('bumper', 'hatch', 'haunch', 'trim', 'tires', 'floor')}
            pairs = dict(hatchBumper=(own['hatch'], own['bumper']), bumperTrim=(own['bumper'], own['trim']), haunchBumper=(own['haunch'], own['bumper']), trimFloor=(own['trim'], own['floor']))
            small, row = im.resize(size, Image.LANCZOS), dict(bumperPixels=int(own['bumper'].sum()), trimPixels=int(own['trim'].sum()))
            for name, view in (('original', small), ('dim', past.dim(small)), ('ambient', past.veil(small))):
                rgb = np.asarray(view)
                row[name] = {k: past.weber(rgb, a, b) for k, (a, b) in pairs.items() if a.sum() >= 4 and b.sum() >= 4}
                f = past.luma(rgb)[own['bumper']]
                row[name]['bumperRange'] = round(float(np.ptp(np.percentile(f, (5, 95)))), 1) if len(f) > 20 else None
            out.setdefault(shot, {})[str(width)] = row
    return out


def outside(folder, s, shots, zones):
    """Diferencia media de luma con el maestro por región, con luz congelada. Fuera del parachoques solo cabe rebote."""
    out = {}
    for shot in shots:
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d, za, zb = np.abs(a-b).mean(axis=2), zones[BASE][shot], zones[s][shot]
        row = dict(silhouettePixels=int((za['car'] ^ zb['car']).sum()), carPixels=int(za['car'].sum()))
        for key in ('bumper', 'trim', 'hatch', 'haunch', 'tail', 'doors', 'frontFender', 'hood', 'front', 'roof', 'floor'):
            m = za[key] & zb[key]
            row[key] = round(float(d[m].mean()), 2) if m.sum() >= 30 else None
        out[shot] = row
    return out


def grain(image, mask):
    """Detalle entre 2 y 8 píxeles dentro de la zona, en niveles de luma."""
    v = past.luma(np.asarray(image)).astype(float)

    def blur(a, q):
        k = np.exp(-np.arange(-3*q, 3*q+1)**2/(2*q*q))
        k /= k.sum()
        for _ in range(2):
            a = np.stack([np.convolve(np.pad(c, 3*q, 'edge'), k, 'valid') for c in a]).T
        return a
    m = base.shrink(mask, 24)
    return round(float(np.sqrt(((blur(v, 1)-blur(v, 4))[m]**2).mean())), 3) if m.sum() > 2000 else None


# ---------------------------------------------------------------- Movimiento

ROUND = None


def unroll(p):
    """Zona seguida y distancia desde el centro, con signo, siguiendo la planta."""
    global ROUND
    if ROUND is None:
        # El giro de la planta sale del generador, que necesita Blender para importarse.
        tree = ast.parse((HERE.parent/'rear_bumper.py').read_text())
        at, turn = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == 'HEADING')
        s = np.arange(0, 1.25, .002)
        turn = np.radians(np.interp(s, at, turn))
        x, y = np.cumsum(np.cos(turn))*.002, 2.09-np.cumsum(np.sin(turn))*.002
        ROUND = np.arctan2(x, y-1.0), s
    x, y = p[..., 0], p[..., 1]
    return panel(x, y, p[..., 2]), np.sign(x)*np.interp(np.arctan2(np.abs(x), y-1.0), *ROUND)


def sheets(folder, zones, forms, seq, subjects, spec, diagnosis, result):
    out = folder/'sheets'
    out.mkdir(exist_ok=True)
    made, names = [], [NAMES[s] for s in subjects]
    note = 'B3 congelada, mismas cámaras, materiales y exposición. Solo cambia el parachoques trasero.'
    reference = Image.open(arch.ASSET/'references/automobile-B-concept.png').convert('RGB')

    def put(name, title, text, rows, width=600, columns=names):
        base.sheet(out/f'{name}.png', title, text, columns, rows, width)
        made.append(f'{name}.png')

    def row(pattern, box=None, lift=1.0, subset=subjects):
        # La luz congelada se resolvió sobre v025: para él, recalcular da lo mismo.
        rows = [picture(folder, (pattern.replace('recalculated', 'frozen') if s == BASE else pattern).format(s)) for s in subset]
        rows = [hood.crop(im, box) if box else im for im in rows]
        return [im.point(lambda p: min(255, int(p*lift))) for im in rows] if lift != 1 else rows

    def tag(im, text):
        im = im.copy()
        pen, face = ImageDraw.Draw(im), base.font(max(16, round(im.width/26)), 'Medium')
        box = pen.textbbox((0, 0), text, font=face)
        pen.rectangle((0, 0, box[2]+24, box[3]+16), fill=base.PAPER)
        pen.text((12, 6), text, fill=base.INK, font=face)
        return im
    frame_of = lambda shot, keys=('car',), pad=.02, ratio=16/9: hood.around(zones, shot, keys, pad, ratio)
    # La referencia aprobada solo muestra el carro por delante.
    put('comparison-reference', 'Parachoques trasero frente a la referencia', note+' La referencia solo muestra el carro por delante, con otra cámara y otra luz: orienta el carácter, no la forma trasera.',
        [('Referencia aprobada, no es ninguna de las cuatro versiones', [tag(reference.crop((90, 20, 1470, 660)), 'Referencia · conjunto')]), ('Parachoques delantero P2, sin cambios, para comparar carácter', row('frozen-{}-concept', frame_of('concept'))),
         ('3/4 trasero', row('frozen-{}-rear-quarter')), ('Zaga', row('frozen-{}-tail')), ('Zaga con luz recalculada (v025: la congelada)', row('recalculated-{}-tail')), ('Zaga con luz alternativa B1', row('secondary-{}-tail')),
         ('Trasera con luz alternativa B1', row('secondary-{}-rear'))])
    put('comparison-clay', 'Arcilla neutra', 'Misma pintura mate y misma lámpara en las cuatro.', [('Zaga', row('neutral-{}-e21f_tail')), ('Trasera', row('neutral-{}-e21f_face')), ('Lateral de la zaga', row('neutral-{}-e21f_side')), ('Perfil completo', row('neutral-{}-e21b_profile'))])
    put('comparison-desktop', 'Cámaras oficiales de escritorio', note, [(f'Cámara {k}', row('frozen-{}-'+f'{k}-desktop')) for k in ('01', '02', '07')])
    put('comparison-views', 'Vistas de contexto', note, [(t, row('frozen-{}-'+k)) for k, t in (('quarter', '3/4 delantero'), ('rear', 'Trasera'), ('rear-low', 'Trasera baja'), ('rear-high', 'Trasera elevada'), ('profile', 'Perfil izquierdo'),
        ('profile-right', 'Perfil derecho'), ('tail-right', 'Zaga, lado derecho'), ('doors', 'Puertas'))], 480)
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
    put('detail-comparison', 'Detalles', note+' Las filas ×1,8 están aclaradas para ver la forma.', [('Esquina', row('frozen-{}-corner')), ('Esquina ×1,8', row('frozen-{}-corner', None, 1.8)), ('Junta con la aleta R2 ×1,8', row('frozen-{}-joint', None, 1.8)),
        ('Portón, línea superior y placa ×1,8', row('frozen-{}-face', None, 1.8)), ('Moldura inferior ×1,8', row('frozen-{}-valance', None, 1.8)), ('Lateral de la zaga ×1,8', row('frozen-{}-side', None, 1.8))])
    put('reflection-analysis', 'Reflejos de diagnóstico', 'Pintura negra brillante o espejo. La tira debería rodear la esquina en un solo trazo.', [('Tira estrecha · zaga', row('gloss-narrow-{}-e21f_tail')), ('Tira estrecha · esquina', row('gloss-narrow-{}-e21f_corner')),
        ('Rectángulo amplio · zaga', row('gloss-{}-e21f_tail')), ('Rectángulo amplio · esquina', row('gloss-{}-e21f_corner')), ('Cebra vertical · zaga', row('zebra-vertical-{}-e21f_tail')), ('Cebra horizontal · zaga', row('zebra-horizontal-{}-e21f_tail')),
        ('Cebra vertical · esquina', row('zebra-vertical-{}-e21f_corner')), ('Cebra horizontal · esquina', row('zebra-horizontal-{}-e21f_corner')),
        ('Rasante longitudinal', row('grazing-side-{}-e21f_tail')), ('Rasante transversal', row('grazing-top-{}-e21f_tail')), ('Rasante diagonal', row('grazing-diagonal-{}-e21f_tail'))])

    # Mapas desarrollados, vistos desde atrás: la esquina izquierda del carro queda a la izquierda.
    cut = lambda f, k: np.where(f['skin'] & (f['zz'] > .21) & (f['zz'] < .95), f[k], np.nan)[::-1, ::-1]
    tile = lambda value, limit: (lambda im: im.resize((600, round(im.height*600/im.width)), Image.BICUBIC))(hood.diverging(value, limit))
    put('surface-diagnostics', 'Zaga desarrollada · esquina a la izquierda, centro a la derecha', 'Piel sin huecos, rejilla de 5 mm, media de 25 mm. Azul negativo, rojo positivo. No acredita G2 ni Clase A.',
        [('Inclinación vertical, ±30°: rojo mira al cielo', [tile(cut(forms[s], 'slope'), 30) for s in subjects]), ('Curvatura vertical, ±15 1/m: rojo es cóncavo', [tile(cut(forms[s], 'rise'), 15) for s in subjects]),
         ('Curvatura horizontal, ±6 1/m: rojo es convexo', [tile(cut(forms[s], 'run'), 6) for s in subjects])])
    ref = forms[BASE]
    change = [tile(1000*(cut(forms[s], 'h')-cut(ref, 'h')), 40) for s in subjects[1:]]
    turned = [tile(np.where(np.isfinite(cut(ref, 'h')), np.degrees(np.arccos(np.clip((forms[s]['normal']*ref['normal']).sum(-1), -1, 1)))[::-1, ::-1], np.nan), 40) for s in subjects[1:]]
    charts = []
    for q, title in ((0, 'Centro'), (.60, 'Oblicua'), (.80, 'Esquina')):
        series = []
        for s in subjects:
            f = forms[s]
            j = int(np.argmin(np.abs(f['s']-q)))
            m = f['skin'][:, j] & (f['z'] > .21) & (f['z'] < .90)
            series.append((s if s == BASE else s.upper(), COLORS[s], 1000*f['z'][m], 1000*f['h'][m, j]))
        lo, hi = (float(v) for v in (min(k[3].min() for k in series)-5, max(k[3].max() for k in series)+5))
        ticks = range(int(np.ceil(lo/20))*20, int(hi)+1, 20)
        charts.append(hood.chart(series, (600, 420), (200, 925), (lo, hi), [(v, str(v)) for v in range(200, 901, 100)], [(v, str(v)) for v in ticks], f'{title}, s {round(1000*q)}: avance (mm) por altura', 'altura z, mm'))
    lines = []
    for shot in ('side', 'rear-quarter', 'rear'):
        px = np.asarray(Image.new('RGB', zones[BASE][shot]['car'].shape[::-1], base.PAPER)).copy()
        for s in subjects:
            m = zones[s][shot]['car']
            px[m & ~base.shrink(m, 2)] = COLORS[s]
        lines.append(Image.fromarray(px))
    put('geometry-differences', 'Diferencias con v025', 'Medidas en la piel evaluada sin huecos, desarrollada: esquina a la izquierda. Contornos superpuestos: si solo se ve un color, coinciden.',
        [('Avance, ±40 mm: rojo sale', change), ('Giro de la normal, hasta 40°', turned), ('Secciones verticales', charts), ('Siluetas superpuestas: lateral, 3/4 trasero y trasera', lines)], 600, [NAMES[s] for s in subjects[1:]])

    def heat(s, shot):
        a, b = (np.asarray(picture(folder, f'frozen-{k}-{shot}'), np.float32) for k in (BASE, s))
        d = np.clip(np.abs(a-b).mean(axis=2)*8, 0, 255)
        g = np.asarray(picture(folder, f'frozen-{BASE}-{shot}').convert('L'), np.float32)*.6
        return Image.fromarray(np.stack([np.maximum(g, d), g, g], -1).astype(np.uint8))
    put('protected-regions', 'Regiones protegidas', 'En rojo, diferencia de imagen con v025 multiplicada por 8, con la misma luz. Fuera del parachoques solo debería haber rebote y ruido.',
        [(t, [heat(s, k) for s in subjects[1:]]) for k, t in (('rear-quarter', '3/4 trasero'), ('tail', 'Zaga'), ('joint', 'Junta con la aleta'), ('rear', 'Trasera'), ('doors', 'Puertas'), ('quarter', '3/4 delantero'))], 600, [NAMES[s] for s in subjects[1:]])
    rows = []
    for t, picks in (('sweep-horizontal', (8, 14, 20, 26)), ('sweep-vertical', (8, 16, 24, 30)), ('travel-near', (4, 12, 20, 28)), ('travel-arc-landscape', (4, 18, 32, 46)), ('travel-retreat', (0, 20, 40))):
        rows += [(f'{TRACKS[t]} · fotograma {i:02d}', row(t+'-{}-'+f'{i:02d}', None, 1 if t.startswith('sweep') else 1.4)) for i in picks]
    put('temporal-stability', 'Estabilidad en movimiento', 'Fotogramas equivalentes. Los recorridos están aclarados ×1,4. Los vídeos completos están en el almacenamiento externo.', rows, 440)

    if diagnosis:
        d = Path(diagnosis)
        shot = lambda case, optic, text, view='tail', lift=1.8: tag(picture(d, f'{case}--{optic}-{view}').point(lambda p: min(255, int(p*lift))), text)
        lamps = [k for k in json.loads((d/'diagnosis.json').read_text())['optics'] if k.startswith('only-')]
        optics = [('control', 'Control'), ('geometric-normals', 'Sin normales personalizadas'), ('smooth-paint', 'Pintura lisa 0,15'), ('rough-paint', 'Pintura mate 0,60')]
        put('diagnosis-isolation', 'Origen de los reflejos partidos de v025', 'Un solo factor cambia cada vez. Imágenes aclaradas ×1,8.',
            [('Material y normales', [shot('v025', k, t) for k, t in optics]), ('Forma', [shot('v025', 'control', 'v025', 'corner'), shot('v025-no-relief', 'control', 'Sin el anillo del paso', 'corner'), shot('rb1', 'control', 'RB1', 'corner'), shot('rb2', 'control', 'RB2', 'corner')])]
            + [('Una sola fuente' if i == 0 else '', [shot('v025', k, k.replace('only-', 'Solo '), 'tail', 2.4) for k in lamps[i:i+4]]) for i in range(0, len(lamps), 4)], 600, ['', '', '', ''])
    return made


def subject_metrics(args):
    folder, s, shots, spec = args
    load = lambda k: json.loads((folder/f'job-{k}-{s}.json').read_text())
    job, mesh, anchor, paths, frozen = (load(k) for k in ('regions', 'mesh', 'anchor', 'paths', 'frozen'))
    zones, images = {k: masks(folder, f'{s}-{k}', job) for k in shots}, {}
    for mode in ('frozen', 'recalculated', 'secondary'):
        for shot in shots:
            if (folder/f'{mode}-{s}-{shot}.png').is_file():
                images.setdefault(mode, {})[shot] = arch.light(np.asarray(picture(folder, f'{mode}-{s}-{shot}')), zones[shot])
    anchor.pop('draw')
    for line in paths['lines'].values():
        line.pop('points')
    travel = [r for r in load('travel')['shots'] if r['path'] in ('retreat', 'near')]
    fine = {k: {part: grain(picture(folder, f'frozen-{s}-{k}'), zones[k][part]) for part in ('bumper', 'hatch')} for k in ('corner', 'joint', 'tail', 'face')}
    row = dict(images=images, grain=fine, mobile=mobile(folder, s, zones), branches={c: arch.branches(folder, s, 'e21f_'+c, zones[c]) for c in ('tail', 'corner')}, symmetry=flank.symmetry(folder, s),
               triangles=dict(car=mesh['carTriangles'], bodyShell=mesh['pieces']['body_shell']['triangles']), bounds=mesh['bounds'], anchor=anchor, paths=paths,
               clearanceM={p: min(r['clearanceM'] for r in travel if r['path'] == p) for p in ('retreat', 'near')},
               frozen=dict(snapshotSha256=frozen['snapshotSha256'], equalToLock=frozen['equalToLock'], absentPieces=frozen['absentPieces']))
    return s, row, zones


# build, gallery y los procesos auxiliares de rear_arch_report leen estos nombres.
arch.BASE, arch.FAMILY, arch.REPORT, arch.NAMES, arch.COLORS, arch.TRACKS, arch.SWEPT = BASE, 'rear-bumper-refinement', Path(__file__), NAMES, COLORS, TRACKS, 'tail'
arch.SINGLES = ('concept', 'rear-quarter', 'tail', 'rear', '01-mobile', '07-mobile')
arch.YS, arch.ZS = (-1.10, 1.10), (.22, .76)
arch.form, arch.geometry, arch.guards, arch.masks, arch.outside, arch.sheets, arch.subject_metrics, arch.unroll = form, geometry, guards, masks, outside, sheets, subject_metrics, unroll
ablation = arch.ablation

if __name__ == '__main__':
    if sys.argv[-1] == 'gallery':
        done = arch.gallery(*sys.argv[1:3])
        print(len(done['images']), 'imágenes', done['totalBytes'], 'bytes')
    else:
        done = arch.build(*sys.argv[1:3])
        print(json.dumps(done['sheets']), json.dumps(done['videos']))
