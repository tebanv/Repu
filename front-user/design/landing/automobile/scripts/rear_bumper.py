"""Parachoques trasero (E.2.1-C.4). Planos como los del delantero y un flanco resuelto como las aletas.

Las filas de la jaula rodean todo el carro, así que aquí solo se recolocan los puntos densos de la zaga.
La zona va de la junta del portón al bajo, y del centro a la junta de la aleta y al borde del paso. El
portón, el piloto, la aleta R2 y el bajo no se mueven: la superficie llega a ellos con su altura y su
pendiente.

Se trabaja sobre el contorno en planta desarrollado: s es la distancia desde el centro, siguiendo la
esquina; z, la altura; h, el avance hacia fuera de ese contorno. Todo en metros.
"""
import os

import numpy as np

from fender import STEP, outline, relax, sample, smooth
from front import along

# Giro de la planta a lo largo del contorno, en grados: recta en el centro, oblicua y esquina.
HEADING = ((0, .20, .35, .45, .55, .65, .75, .82, .88, .94, 1.0, 1.06, 1.25),
           (0, 1.5, 3.8, 7.5, 14, 17.5, 20.5, 27, 45, 68, 82, 88, 90))
# Límite superior: bajo la junta del portón, a dos filas de la jaula para no alterarlo, y bajo el piloto.
TOP = ((0, .30, .56, .70, .80, .90, 1.0, 1.25), (.712, .713, .716, .724, .736, .743, .752, .770))
# Las medidas pueden ser un número o estaciones (s, valores).
#   edge / jaw: altura del quiebro superior y del inferior; radius: redondeo de cada uno. Crece hacia
#   la esquina hasta disolver la línea antes de la aleta.
#   plan: avance del punto más saliente de la cara sobre el contorno; lean: lo que recoge por metro al bajar;
#   crown: convexidad vertical.
#   chamfer, sink, tuck: bisel bajo jaw, hundimiento del plano inferior y su inclinación.
#   lip: borde del paso por altura. inset: corrección de ese borde, para que la anchura máxima sea la de v025
#   y body.settle no escale el resto del carro. hold: dónde deja de mandar el diseño y empieza la chapa resuelta.
#   tight: separación de las filas que sujetan los quiebros; slide: dónde dejan de deslizarse.
#   plate, valance, diffuser: contornos, mitad +X. Los relieves de las molduras van en rise.
LIP = ((.20, .24, .28, .32, .36, .40, .44, .60), (.795, .822, .850, .875, .892, .899, .9002, .8985))
COMMON = dict(hold=(.58, .28), tight=.010, slide=(.74, .98), lip=LIP)
REAR_BUMPERS = {
    'v025': None,
    # Refined Minimalism: el mismo volumen, con la línea superior y el punto más saliente a altura constante.
    'rb1': dict(COMMON, inset=.000153, edge=((0, .65, .80, .92, 1.1), (.686, .687, .692, .698, .702)), jaw=((0, .6, 1.1), (.400, .405, .420)),
                radius=(((0, .25, .45, .60, .75, .90, 1.05), (.010, .012, .019, .032, .052, .080, .11)), ((0, .7, 1.1), (.05, .06, .09))),
                plan=((0, .45, .68, .84, .96, 1.1), (.0016, .0006, -.008, -.006, -.001, .001)), lean=((0, .7, 1.0), (.045, .045, .010)), crown=.007,
                chamfer=.30, sink=.020, tuck=.16,
                valance=[(.692, .240, .012), (.786, .280, .012), (.700, .372, .05)], rise=.0060),
    # Sculpted Balance: la línea superior sube hacia la esquina; la inferior nace bajo la placa y abre la zaga.
    'rb2': dict(COMMON, inset=.000225, edge=((0, .50, .70, .82, .93, 1.1), (.686, .686, .688, .696, .716, .740)),
                jaw=((0, .46, .58, .72, .86, 1.0, 1.1), (.392, .394, .412, .456, .490, .498, .498)),
                radius=(((0, .30, .50, .65, .80, .92, 1.05), (.009, .011, .018, .030, .054, .080, .11)), ((0, .50, .64, .76, .88, 1.0), (.010, .010, .013, .025, .055, .10))),
                plan=((0, .45, .70, .84, .95, 1.1), (0, .000, -.008, -.003, .002, .001)), lean=((0, .7, 1.0), (.050, .050, .010)), crown=.006,
                chamfer=.55, sink=((0, .48, .62, .74, .86, 1.0), (.012, .012, .029, .026, .010, .003)), tuck=.06,
                valance=[(.692, .240, .012), (.792, .284, .012), (.806, .398, .008), (.742, .394, .020), (.630, .356, .040)], rise=.0060,
                diffuser=[(.560, .246, .010), (.600, .318, .012)]),
    # Architectural Rear: una cara casi plana que vuela sobre el volumen inferior, retranqueado de lado a lado.
    'rb3': dict(COMMON, inset=.000255, edge=((0, .50, .70, .84, .94, 1.1), (.690, .689, .687, .691, .698, .704)), jaw=((0, .6, .85, 1.1), (.392, .394, .410, .420)),
                radius=(((0, .35, .55, .70, .82, .94, 1.05), (.006, .008, .014, .026, .048, .077, .11)), ((0, .7, .82, .94, 1.05), (.007, .007, .016, .05, .10))),
                plan=((0, .45, .70, .84, .95, 1.1), (-.0017, -.0007, -.006, .000, .003, .001)), lean=((0, .7, 1.0), (.075, .075, .015)), crown=0,
                chamfer=.9, sink=((0, .75, .90, 1.0), (.024, .024, .014, .003)), tuck=.03,
                plate=[(.545, .410, .010), (.455, .560, .018)],
                valance=[(.700, .240, .008), (.800, .266, .010), (.822, .370, .008)], rise=.0050,
                diffuser=[(.600, .246, .006), (.630, .318, .006)]),
}

# «v025» conserva el parachoques anterior y es el valor por defecto mientras no se apruebe otro.
# REPU_REAR_BUMPER_DESIGN elige otro solo en los estudios; queda anotado en body_shell['rearBumperDesign'].
REAR_BUMPER_DESIGN = os.environ.get('REPU_REAR_BUMPER_DESIGN', 'v025')

# Rejilla de cálculo, pasadas de corrección y margen intacto tras la junta de la aleta.
LENGTH, Z, PASSES, MARGIN = 1.16, (.19, .90), 5, .010
# Media anchura máxima del flanco y altura a la que lo alcanza.
WIDEST, FULL = .8996, .52


def least(a, b, k):
    """Mínimo con acuerdo cúbico, continuo hasta la segunda derivada. Fuera de |a-b| < k no toca nada."""
    return np.minimum(a, b)-np.clip(1-np.abs(a-b)/k, 0, None)**3*k/6


class Plan:
    """Contorno de referencia en planta y cambio entre (s, h) y (x, y)."""

    def __init__(self, curve, back, half):
        self.s = np.arange(0, 1.2501, .001)
        turn = np.radians(curve(*HEADING, self.s))
        x, y = np.cumsum(np.cos(turn))*.001, -np.cumsum(np.sin(turn))*.001
        x, y = x-x[0], y-y[0]
        # Cierra en la media anchura del flanco sin cambiar el giro.
        self.s = self.s*half/x[-1]
        self.spot = np.stack([x, y], 1)*half/x[-1]+[0, back]
        self.normal = np.stack([np.sin(turn), np.cos(turn)], 1)

    def at(self, s, h):
        get = lambda v: np.stack([np.interp(s, self.s, v[:, k]) for k in (0, 1)], -1)
        return get(self.spot)+get(self.normal)*np.asarray(h)[..., None]

    def read(self, points):
        """s y h de puntos (x, y) del lado +X: pie de la perpendicular al contorno."""
        out = np.empty((len(points), 2))
        for k, p in enumerate(points):
            d = p-self.spot
            # Solo cortes de la normal: con el contorno convexo, el más cercano a la chapa.
            i = np.argmin(np.abs(d[:, 0]*self.normal[:, 1]-d[:, 1]*self.normal[:, 0])+(d*self.normal).sum(1).clip(None, -.25)*-.5)
            tangent = np.array([self.normal[i, 1], -self.normal[i, 0]])
            out[k] = self.s[i]+d[i]@tangent, d[i]@self.normal[i]
        return out.T


def section(curve, spec, s, z, top, start, slope):
    """Avance h del diseño en (s, z). start y slope: altura y pendiente de la chapa en el límite superior."""
    get = lambda key: along(curve, spec[key], s)
    edge, jaw = get('edge'), get('jaw')
    plan, lean, sink, crown = (get(k) for k in ('plan', 'lean', 'sink', 'crown'))
    upper, lower = (along(curve, r, s) for r in spec['radius'])
    middle, half = (edge+jaw)/2, (edge-jaw)/2
    # El punto más saliente de la cara queda en plan: la convexidad no alarga el carro. Debe caer
    # sobre el hueco de la placa, que empieza en z 0,562: si no, el carro se acorta.
    peak = np.minimum(lean*half/np.maximum(2*crown, 1e-9), 1)
    plan = plan+lean*half*(1-peak)-crown*(1-peak**2)
    level = lambda q: plan-lean*(edge-q)-crown*(((q-middle)/half)**2-1)
    face = level(z)
    # Repisa: sale del portón con su pendiente, gira en el primer 60 %, o casi todo en la esquina, y llega recta al quiebro.
    drop = np.maximum(top-edge, .012)
    turn, down = drop*(.6+.35*smooth((s-.60)/.20)), top-z
    bend = (level(edge)-start+slope*drop)/(turn*(2*drop-turn))
    inner = np.clip(down, 0, turn)
    shelf = start-slope*down+bend*(inner**2+2*turn*np.clip(down-turn, 0, None))
    root = level(jaw)
    under = -least(get('chamfer')*(jaw-z)-root, sink+get('tuck')*(jaw-z)-root, 2*lower)
    # El acuerdo cabe siempre entre el quiebro y el portón: no altera la llegada a este.
    room = level(top)-start
    body = least(face, shelf, np.clip(2*upper, .004, .9*np.maximum(room, .006)))
    # En el flanco no hay quiebro: una sola curva en S, del límite al ancho pleno.
    reach = top-FULL
    u = np.clip((top-z)/reach, 0, 1)
    flank = start*(2*u**3-3*u**2+1)-slope*reach*(u**3-2*u**2+u)+plan*(3*u**2-2*u**3)
    return least(body+(flank-body)*smooth((s-.78)/.20), under, 2*lower)


def target(spec, x, s, z, plan, axle, wheel, opening, curve):
    """Diseño evaluable en cualquier punto y corrección suave sobre la rejilla (z, s). x es el avance vigente.

    La corrección une el diseño con la aleta, el portón, el bajo y el borde del paso. Al separarla, los
    quiebros no se muestrean nunca sobre la rejilla.
    """
    import body
    from rear_fender import seams
    ss, zz = np.meshgrid(s, z)
    top, hold = curve(*TOP, s), np.nan_to_num(x)
    start = np.array([np.interp(t, z, hold[:, j]) for j, t in enumerate(top)])
    slope = np.array([(np.interp(t+.006, z, hold[:, j])-np.interp(t-.006, z, hold[:, j]))/.012 for j, t in enumerate(top)])
    # Sin el ruido de la lectura a lo largo del límite, que se vería como un brillo ondulado.
    for _ in range(3):
        start[1:-1], slope[1:-1] = ((v[:-2]+2*v[1:-1]+v[2:])/4 for v in (start, slope))

    def design(a, b):
        return section(curve, spec, a, b, curve(*TOP, a), np.interp(a, s, start), np.interp(a, s, slope))
    goal = design(ss.ravel(), zz.ravel()).reshape(ss.shape)
    spot = plan.at(ss, hold)
    far = np.hypot(spot[..., 1]-axle, np.maximum(0, zz-wheel))
    fixed = (zz > top) | (zz < .200)
    fixed |= (spot[..., 1] < seams(axle, zz)[1]+MARGIN) & (zz > body.BUMPER_SEAM[-1][1]-.012)
    fixed |= far < opening-.030
    # El bajo conserva su forma y el diseño entra por encima en 55 mm, tras la moldura.
    sill = (hold-goal)*(1-smooth((zz-.200)/.055))
    gap = np.where(fixed, hold-goal, sill)
    free = ~fixed & (ss > .45)
    free[:2], free[-2:], free[:, -2:] = False, False, False
    at, width = spec['hold']
    # Junto al portón el diseño cede: la chapa sale de él con su pendiente, más despacio en la esquina.
    ease = .02+.06*smooth((ss-.60)/.25)
    force = .03*(1-smooth((ss-at)/width))*smooth((top-zz)/ease)
    # Borde del paso: línea de diseño por altura. Dentro del hueco no se ve y sigue a ese borde.
    ring = smooth((far-opening+.010)/.008)*smooth((opening+.022-far)/.010)
    ring = np.maximum(ring, .04*smooth((opening-far)/.010))*(ss > .9)
    line = (curve(*spec['lip'], zz)-spec['inset']-np.interp(ss, plan.s, plan.spot[:, 0]))/np.interp(ss, plan.s, plan.normal[:, 0]).clip(.5)-goal
    want = (force*sill+ring*line)/np.maximum(force+ring, 1e-9)
    made = relax(gap, free, force+ring, want)
    # La anchura máxima del carro es la del borde del paso: el flanco no puede rebasarla.
    lean = np.interp(ss, plan.s, plan.normal[:, 0])
    wide = np.interp(ss, plan.s, plan.spot[:, 0])+lean*(goal+made)
    over = (wide-least(wide, WIDEST, .004))*smooth((far-opening-.014)/.020)
    return design, np.where(free & (lean > .5), made-over/lean.clip(.5), made)


def shape(points, rows, columns, fill, read, axle, wheel, opening, curve):
    """Aplica el diseño a los puntos de control. fill rehace la piel y read devuelve sus puntos evaluados."""
    spec = REAR_BUMPERS[REAR_BUMPER_DESIGN]
    if spec is None:
        return points
    import body
    from rear_fender import seams
    limit = read(True)
    plan = Plan(curve, float(limit[:, 1].max()), .8965)
    s, z = np.arange(0, LENGTH, STEP), np.arange(Z[0], Z[1]+STEP/2, STEP)
    x = survey(read, plan, s, z)
    design, gap = target(spec, x, s, z, plan, axle, wheel, opening, curve)
    side = np.where(points[:, 0] < 0, -1, 1)
    flat = np.abs(limit)*[1, 0, 0]+limit*[0, 1, 1]
    near = np.nonzero((limit[:, 1] > axle+.16) & (limit[:, 2] > Z[0]+.02) & (limit[:, 2] < Z[1]-.02) & (rows > 1.5) & (rows < 8.2))[0]
    place = plan.read(flat[near][:, :2])[0]
    # Filas apretadas junto a los quiebros, en las columnas donde la línea existe.
    level, column = np.rint(rows[near]*4)/4, np.rint(columns[near]*4)/4
    edge, jaw = (along(curve, spec[k], place) for k in ('edge', 'jaw'))
    goal = flat[near][:, 2].copy()
    for c in np.unique(column):
        m = column == c
        keep = {r: goal[m & (level == r)].mean() for r in (3.25, 7) if (m & (level == r)).any()}
        if len(keep) < 2:
            continue
        for k in np.nonzero(m & (level > 3.25) & (level < 7))[0]:
            t, e, j = spec['tight'], edge[k], jaw[k]
            first = min(t, .45*(keep[3.25]-e))
            line = np.interp(level[k], [3.25, 3.75, 4, 4.25, 5, 5.75, 6, 6.25, 7],
                             [keep[3.25], e+first, e, e-t, (e+j)/2, j+t, j, j-t, keep[7]])
            goal[k] += (line-goal[k])*(1-smooth((place[k]-spec['slide'][0])/(spec['slide'][1]-spec['slide'][0])))
    # Solo se mueven los puntos del parachoques; los de portón, piloto, aleta y bajo conservan su sitio.
    low = flat[near][:, 2]
    # Fila 3,25: la última que influye en el portón.
    moving = (level > 3.3) | (outline(flat[near][:, 0], low, [*body.HATCH, (0, .92)]) > .045)
    moving &= (low < curve(*TOP, place)) & (low > .205) & (place < s[-3])
    moving &= (flat[near][:, 1] > seams(axle, low)[1]+MARGIN) | (low < .610)
    ids, place, goal = near[moving], place[moving], goal[moving]
    wish = np.column_stack([plan.at(place, design(place, goal)+sample(gap, place, goal, (s[0], z[0]))), goal])
    wish[flat[ids, 0] < 1e-6, 0] = 0
    wish[:, 0] *= side[ids]
    for turn in range(PASSES):
        points = points.copy()
        points[ids] += wish-read(True)[ids]
        fill(points)
        left = 1000*np.linalg.norm(wish-read(True)[ids], axis=1)
        print('Parachoques trasero, pasada', turn+1, 'resto medio y p99 (mm)', left.mean().round(3), np.percentile(left, 99).round(3), flush=True)
    return points


def survey(read, plan, s, z):
    """Avance de la piel vigente sobre la rejilla, leído a lo largo de las normales del contorno."""
    probe, grid = read(False), np.full((len(z), len(s)), np.nan)
    for j, a in enumerate(s):
        out = np.array([np.interp(a, plan.s, plan.normal[:, k]) for k in (0, 1)])
        foot = plan.at(a, .30)
        for i, b in enumerate(z):
            grid[i, j] = .30-probe(foot, out, b)
    return grid


def reader(ob):
    """read(True): puntos de control sobre la piel evaluada. read(False): distancia a ella por rayos."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc

    def read(vertices):
        mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        if vertices:
            # La subdivisión conserva primero los vértices originales.
            out = np.empty(3*len(mesh.vertices))
            mesh.vertices.foreach_get('co', out)
            return out.reshape(-1, 3)[:len(ob.data.vertices)]
        mesh.calc_loop_triangles()
        spots, normals = [v.co.copy() for v in mesh.vertices], [v.normal.copy() for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        tree = BVHTree.FromPolygons(spots, faces)

        def probe(foot, out, height):
            way = Vector((-out[0], -out[1], 0))
            hit, _, k, far = tree.ray_cast(Vector((foot[0], foot[1], height)), way, .75)
            if hit is None:
                return np.nan
            # A mitad de camino entre la faceta y los planos tangentes, como en fender.reader.
            weights = poly_3d_calc([spots[i] for i in faces[k]], hit)
            lift = sum(w*(spots[i]-hit).dot(normals[i])/max(.3, -normals[i].dot(way)) for w, i in zip(weights, faces[k]))
            return far-.5*lift
        return probe
    return read


def piece(key, default):
    """Mitad +X de un contorno del diseño, o el vigente."""
    return (REAR_BUMPERS[REAR_BUMPER_DESIGN] or {}).get(key, default)
