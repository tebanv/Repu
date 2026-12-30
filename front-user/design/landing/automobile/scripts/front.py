"""Parachoques delantero (E.2.1-C.1). Planos sobre la rejilla densa de la piel.

Las filas de la jaula rodean todo el carro: moverlas arrastraría ópticas, capó y costado.
Aquí solo se recolocan los puntos densos del frontal, ya ajustada la caja. Cada punto conoce
su fila y su columna, así que las filas se deslizan hasta caer sobre cada quiebro y la línea
queda tensa sin añadir geometría. Fuera de la zona nada cambia.

h es la distancia hacia fuera, en metros, medida en planta desde la fila «crease» del propio
carro. x es la de esa fila: la misma coordenada con la que se dibujan los huecos.
"""
import os

import numpy as np

# Filas de surface.LINES: 2 lamp_low, 3 ledge, 4 face, 5 crease, 6 lower, 7 sill, 8 under.
# «v023» es el aprobado y consolidado en v023, y el valor por defecto: P2 con el fondo de la
# toma muestreado a 15 mm. «p2» es el candidato tal como se revisó y «v022» reproduce el
# frontal anterior. REPU_FRONT_DESIGN elige otro solo en los estudios. Salvo v022, queda
# anotado en body_shell['frontDesign'].
# Las medidas pueden ser un número o estaciones (x, valores), en metros:
#   edge / jaw: altura de los quiebros superior e inferior de la cara.
#   lean: caída de la cara hacia atrás por metro de altura; crown: convexidad vertical.
#   plan: avance en planta de la cara sobre la fila «crease».
#   chamfer: pendiente del bisel bajo jaw, hasta hundirse sink; tuck: caída del plano hundido.
#   radius: redondeo de los dos quiebros; tight: separación de las filas que los sujetan.
#   lip / blade: altura y avance del labio inferior; undercut: su retranqueo hacia abajo.
#   funnel: hundimiento de la piel hacia el borde interior del conducto (line = x según z).
#   fade: columna donde empieza a disolverse la cara, arriba y abajo. La 8 es la aleta.
#   intake, channel: contorno, fondo y láminas de los huecos; back: paso de muestreo del fondo
#   de la toma. Ver body.lower_front.
FRONTS = {
    'v022': None,
    'p1': dict(
        fade=(3, 5.5), edge=((0, .45, .70, .82), (.630, .638, .668, .712)), jaw=((0, .50, .80), (.450, .454, .470)),
        lean=((0, .55, .80), (.055, .055, .15)), crown=.003,
        plan=((0, .1, .2, .3, .4, .45, .5, .55, .6, .65, .7, .75, .8),
              (.0042, .0037, .0024, -.0003, -.0038, -.0051, -.0055, -.0043, -.0023, -.0004, .0009, .003, .0042)), chamfer=.30, sink=.010, tuck=.02, tight=.012, radius=(.016, .016),
        lip=((0, .62, .80), (.252, .252, .238)), blade=-.006, undercut=.02,
        funnel=dict(line=((.27, .53), (.752, .708)), z=((.26, .31), (.49, .56)), width=.06, depth=.012, gap=(.03, .03)),
        intake=dict(line=[(.622, .260, .016), (.638, .276, .018), (.468, .414, .030), (.400, .424, .04)]),
        channel=dict(line=[(.754, .276, .010), (.806, .294, .012), (.786, .528, .014), (.712, .508, .016)], depth=.065, floor=-.048)),
    'p2': dict(
        fade=(3, 5.5), edge=((0, .45, .70, .82), (.628, .636, .668, .712)), jaw=((0, .42, .56, .70, .80), (.440, .443, .480, .530, .532)),
        lean=((0, .55, .80), (.06, .06, .17)), crown=.003,
        plan=((0, .1, .2, .3, .4, .45, .5, .55, .6, .65, .7, .75, .8),
              (.0019, .0014, -.0003, -.0035, -.0065, -.0064, -.0038, .0019, .0084, .0121, .0076, .0041, .0019)), chamfer=.55, sink=((0, .69, .765), (.024, .024, 0)),
        tuck=.03, tight=.010, radius=(.008, .010), lip=((0, .62, .80), (.256, .256, .240)), blade=((0, .6, .8), (0, 0, .002)), undercut=.02,
        funnel=dict(line=((.27, .53), (.752, .722)), z=((.26, .31), (.50, .54)), width=.05, depth=.014, gap=(.03, .03)),
        intake=dict(line=[(.640, .264, .012), (.654, .280, .014), (.480, .412, .020), (.420, .420, .03)]),
        channel=dict(line=[(.752, .276, .010), (.806, .296, .010), (.792, .520, .010), (.727, .504, .014)], depth=.065, floor=-.048)),
    'p3': dict(
        fade=(3, 5.5), edge=((0, .45, .70, .82), (.646, .650, .672, .708)), jaw=((0, .66, .80), (.348, .348, .356)),
        lean=((0, .55, .80), (.075, .075, .13)), crown=.007,
        plan=((0, .1, .2, .3, .4, .45, .5, .55, .6, .65, .7, .75, .8),
              (.0009, .0003, -.0013, -.0043, -.0063, -.0053, -.0017, .0051, .0123, .0143, .0074, .0036, .0009)), chamfer=.8, sink=((0, .70, .80), (.034, .032, .020)),
        tuck=.0, tight=.008, radius=(.006, .008), lip=.240, blade=((0, .6, .8), (-.004, -.004, -.006)), undercut=.02,
        funnel=dict(line=((.36, .60), (.756, .764)), z=((.36, .42), (.42, .70)), width=.045, depth=.012, gap=(.012, .02)),
        intake=dict(line=[(.654, .252, .010), (.670, .264, .010), (.670, .318, .012), (.646, .328, .012)], vanes=[.290]),
        channel=dict(line=[(.757, .384, .008), (.786, .388, .008), (.794, .590, .008), (.766, .586, .008)], depth=.065, floor=-.048)),
}
FRONTS['v023'] = dict(FRONTS['p2'], intake=dict(FRONTS['p2']['intake'], back=.015))
FRONT_DESIGN = os.environ.get('REPU_FRONT_DESIGN', 'v023')


def smooth(t):
    t = np.clip(t, 0, 1)
    return t**3*(10+t*(6*t-15))


def least(a, b, r):
    """Mínimo con acuerdo hiperbólico: arista convexa de radio aproximado r."""
    return (a+b-np.sqrt((a-b)**2+r*r))/2


def most(a, b, r):
    return (a+b+np.sqrt((a-b)**2+r*r))/2


def along(curve, spec, x):
    """Valor constante o por estaciones (xs, valores), con cúbica monótona."""
    return curve(*spec, x) if isinstance(spec, (tuple, list)) else np.full_like(x, float(spec))


def section(curve, spec, x, z, anchor_h, anchor_z):
    """Avance h de la piel pintada en (x, z). anchor es el arranque bajo la óptica."""
    get = lambda key, default=0: along(curve, spec.get(key, default), x)
    edge, jaw, lean, crown = get('edge'), get('jaw'), get('lean'), get('crown')
    plan, slope, sink, r = get('plan'), get('chamfer'), get('sink'), spec['radius']
    middle, half = (edge+jaw)/2, (edge-jaw)/2
    level = lambda q: plan-lean*(q-jaw)-crown*(((q-middle)/half)**2-1)
    face = level(z)
    top = level(edge)
    shelf = top+(anchor_h-top)*(z-edge)/np.maximum(anchor_z-edge, .004)
    # Bajo la mandíbula: bisel corto y plano hundido, que rodea la toma y llega a los conductos.
    under = most(plan-slope*(jaw-z), plan-sink-get('tuck')*(jaw-z), r[1])
    h = least(least(face, shelf, r[0]), under, r[1])
    if 'funnel' in spec:
        # Embudo del conducto: la piel se hunde hacia su borde interior y el exterior queda como hoja.
        f = spec['funnel']
        low, high = f['z']
        inner = curve(*f['line'], z)
        ramp = np.clip((x-(inner-f['width']))/f['width'], 0, 1)
        window = smooth((z-low[0])/(low[1]-low[0]))*smooth((high[1]-z)/(high[1]-high[0]))
        h = h-f['depth']*ramp**1.5*window*(1-smooth((x-inner-f['gap'][0])/f['gap'][1]))
    return h


def shape(points, rows, columns, curve):
    """Puntos densos con el frontal del diseño. Los demás se devuelven intactos."""
    spec = FRONTS[FRONT_DESIGN]
    if spec is None:
        return points
    out, side = points.copy(), np.where(points[:, 0] < 0, -1, 1)
    level = np.rint(rows*4)/4
    column = np.rint(columns*4)/4
    zone = (np.abs(rows-level) < .02) & (np.abs(columns-column) < .02) & (level > 1.9) & (level < 8.1) & (column < 8.1)
    at = lambda row: {float(c): points[i]*[side[i], 1, 1] for i, c in zip(np.nonzero(zone & (level == row))[0], column[zone & (level == row)])}
    guide = at(5)
    keys = np.array(sorted(guide))
    line = np.array([guide[k] for k in keys])
    way = np.gradient(line[:, :2], keys, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    normal = np.stack([way[:, 1], -way[:, 0]], 1)
    normal[0] = 0, -1
    stations = {k: j for j, k in enumerate(keys)}
    ids = np.nonzero(zone)[0]
    j = np.array([stations[c] for c in column[ids]])
    x, n = line[j, 0], normal[j]
    flat = points[ids]*np.stack([side[ids], np.ones(len(ids)), np.ones(len(ids))], 1)
    before = ((flat[:, :2]-line[j, :2])*n).sum(1)
    # Arranque: medio paso bajo la fila de la óptica, para no tocar la lente.
    start = 2+.5*smooth((line[:, 0]-.15)/.2)
    start = np.rint(start*4)/4
    z_of = {r: at(r) for r in np.arange(2, 8.01, .25)}
    begin_z = np.array([z_of[float(start[i])][k][2] for i, k in enumerate(keys)])
    begin_h = np.array([((z_of[float(start[i])][k][:2]-line[i, :2])*normal[i]).sum() for i, k in enumerate(keys)])
    end_z = np.array([z_of[8.0][k][2] for k in keys])
    X = line[:, 0]
    edge, jaw, lip = (along(curve, spec[k], X) for k in ('edge', 'jaw', 'lip'))
    tight = spec['tight']
    # Alturas de cada fila por columna: apretadas junto a los quiebros, repartidas en los planos.
    knots = lambda i: ([start[i], 2.75, 3, 3.25, 4, 4.75, 5, 5.25, 6.75, 7, 8],
                       [begin_z[i], edge[i]+min(tight, .45*(begin_z[i]-edge[i])), edge[i], edge[i]-tight, (edge[i]+jaw[i])/2,
                        jaw[i]+tight, jaw[i], jaw[i]-tight, lip[i]+.005, lip[i], end_z[i]])
    table = {float(k): knots(i) for i, k in enumerate(keys)}
    z = np.array([np.interp(r, *table[c]) for r, c in zip(level[ids], column[ids])])
    h = section(curve, spec, x, z, begin_h[j], begin_z[j])
    blade = along(curve, spec['blade'], x)
    # El labio es otra pieza: escalón franco y cara casi vertical.
    h = np.where(level[ids] >= 7, blade-np.maximum(0, level[ids]-7)*spec['undercut'], h)
    mask = (level[ids] > start[j]) & (level[ids] < 8)
    # Arriba la cara se disuelve antes en la aleta: el quiebro muere bajo la punta del faro.
    first = np.interp(level[ids], (3.5, 5), spec.get('fade', (5, 7)))
    fade = np.where(mask, 1-smooth((column[ids]-first)/(8-first)), 0)
    move = (h-before)*fade
    flat[:, :2] += n*move[:, None]
    flat[:, 2] += (z-flat[:, 2])*fade
    flat[:, 0] *= side[ids]
    out[ids] = flat
    return out
