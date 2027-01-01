"""Aleta delantera (E.2.1-C.2). Superficie resuelta dentro de una zona cerrada de la piel.

En D.2 la aleta era un anillo plano pegado al costado: la chapa bajaba vertical desde el
hombro, se abría de golpe y volvía a quedar vertical. Aquí la zona entre faro, capó, puerta y
parachoques se resuelve entera: la superficie de menor flexión que pasa por el borde del paso,
se acerca a las secciones del diseño y llega con su altura y su pendiente a los bordes, que no
se mueven. La anchura máxima la fija el paso trasero: si la aleta la supera, body.settle escala
el coche entero.

Todo se describe en alzado lateral: y (largo) y z (alto), en metros. x es el avance hacia
fuera. Solo se desplazan en x los puntos densos de la zona; no se añade geometría.
"""
import os

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

# ends, bottom, top: límites de la zona; top sigue el canto del hombro, que no se toca. lamp: holgura
# alrededor del faro, que tampoco se mueve. edge: avance del borde del paso por ángulo, de delante (0°)
# a atrás (180°), y fuerza con que se impone. full y level: avance pleno de cada sección y altura a la
# que se alcanza. power: 1 da un plano recto con quiebro; más alto, una caída progresiva. pull: cuánto
# manda la sección frente a la tersura. core: fundido de esa atracción. lean y foot: inclinación del
# plano bajo el quiebro y su arranque; el corte del labio necesita esa salida.
STATIONS = (-1.64, -1.50, -1.35, -1.23, -1.05, -.92, -.835)
RISE = (-1.60, -1.40, -1.23, -1.00, -.84)
ANGLES = (0, 30, 60, 90, 120, 150, 180)
COMMON = dict(ends=(-1.585, -.840), lamp=.034, bottom=.42, core=(-1.57, .16, -.84, .30),
              top=((-1.64, -1.50, -1.35, -1.10, -.80), (.828, .848, .860, .867, .869)),
              full=(STATIONS, (.884, .8970, .8985, .8985, .8970, .8925, .8872)))
FENDERS = {
    'v023': None,
    # Precision Continuity: borde casi original y, entre él y el hombro, la chapa más tersa posible.
    'f1': dict(COMMON, edge=(ANGLES, (.8992, .8992, .8990, .8985, .8980, .8985, .8992), .5), level=.56, power=1.6, pull=0),
    # Sculpted Flow: el plano superior mira algo hacia arriba y lleva la luz hacia la puerta.
    'f2': dict(COMMON, edge=(ANGLES, (.8992, .8990, .8982, .8975, .8968, .8978, .8992), .5),
               level=(RISE, (.56, .64, .69, .67, .60)), power=1.7, pull=.10),
    # Architectural Tension: dos planos y un quiebro que nace en el faro.
    'f3': dict(COMMON, edge=(ANGLES, (.8992, .8988, .8976, .8965, .8955, .8970, .8992), .5),
               level=(RISE, (.66, .735, .768, .780, .785)), power=1.0, pull=.35,
               lean=(RISE, (.010, .035, .035, .015, 0)), foot=.62),
}

# «v024» es el aprobado y consolidado en v024, y el valor por defecto: F2 sin cambios. «v023»
# conserva la aleta anterior. REPU_FENDER_DESIGN elige otro solo en los estudios. Salvo v023,
# queda anotado en body_shell['fenderDesign'].
FENDERS['v024'] = FENDERS['f2']
FENDER_DESIGN = os.environ.get('REPU_FENDER_DESIGN', 'v024')

# Zona de cálculo y paso de la rejilla.
Y, Z, STEP = (-1.68, -.76), (.36, .93), .01
# Correcciones sucesivas de los puntos de control.
PASSES = 4
# Contorno del faro en alzado frontal (x, z), igual que en body.nose, y holgura intacta.
LAMP = ((.408, .690), (.475, .676), (.70, .704), (.822, .766), (.846, .846), (.56, .800), (.408, .7815))


def seat(axle, height):
    """Hundimiento del labio bajo la chapa. 0,6 mm es también el alcance con que body.py copia las
    normales de la piel: con la chapa casi vertical de estos diseños, unos vértices del labio la
    copiaban y otros no, y el reflejo del borde salía mordido."""
    if FENDERS[FENDER_DESIGN] is None or axle != 'front':
        return .0006
    return .0006-.00005*float(smooth((height-.42)/.08))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t**3*(10+t*(6*t-15))


def outline(x, z, line):
    """Distancia con signo a un polígono; negativa dentro."""
    q, inside, best = np.array(line), np.zeros(x.shape, bool), np.full(x.shape, np.inf)
    for a, b in zip(q, np.roll(q, -1, 0)):
        t = np.clip(((x-a[0])*(b[0]-a[0])+(z-a[1])*(b[1]-a[1]))/((b-a)**2).sum(), 0, 1)
        best = np.minimum(best, np.hypot(x-a[0]-t*(b[0]-a[0]), z-a[1]-t*(b[1]-a[1])))
        with np.errstate(divide='ignore', invalid='ignore'):
            inside ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])
    return np.where(inside, -best, best)


def relax(x, free, pull, goal, stretch=1.0):
    """Mínimo de la flexión de placa con puntos fijos y atracción hacia goal en pull."""
    n = np.full(x.shape, -1)
    n[free] = np.arange(free.sum())
    size = free.sum()
    matrix, side = np.zeros((size, size)), np.zeros(size)
    rows, cols = x.shape
    # Operadores de segunda diferencia: zz, yy y cruzada, como en una placa delgada.
    stencils = [(1, [(-1, 0, 1), (0, 0, -2), (1, 0, 1)]), (stretch, [(0, -1, 1), (0, 0, -2), (0, 1, 1)]),
                (2**.5, [(0, 0, 1), (1, 1, 1), (1, 0, -1), (0, 1, -1)])]
    for weight, terms in stencils:
        i, j = np.meshgrid(np.arange(1, rows-1), np.arange(1, cols-1), indexing='ij')
        ids = np.stack([n[i+a, j+b].ravel() for a, b, _ in terms])
        known = np.stack([x[i+a, j+b].ravel() for a, b, _ in terms])
        use = (ids >= 0).any(0)
        ids, known = ids[:, use], known[:, use]
        c = np.array([k for *_, k in terms])[:, None]*weight
        rest = (np.where(ids < 0, known, 0)*c).sum(0)
        for a in range(len(terms)):
            m = ids[a] >= 0
            np.add.at(side, ids[a][m], -(c[a]*rest)[m])
            for b in range(len(terms)):
                k = m & (ids[b] >= 0)
                np.add.at(matrix, (ids[a][k], ids[b][k]), float(c[a, 0]*c[b, 0]))
    w = pull[free]
    matrix[np.arange(size), np.arange(size)] += w+1e-9
    side += w*goal[free]
    out = x.copy()
    out[free] = np.linalg.solve(matrix, side)
    return out


def sample(field, y, z, corner=(Y[0], Z[0])):
    """Lectura bicúbica de Catmull-Rom de una rejilla (z, y) con origen en corner."""
    v, u = (z-corner[1])/STEP, (y-corner[0])/STEP
    i, j = np.clip(np.floor(v).astype(int), 1, field.shape[0]-3), np.clip(np.floor(u).astype(int), 1, field.shape[1]-3)
    t, s = np.clip(v-i, 0, 1), np.clip(u-j, 0, 1)
    w = lambda q: ((-q+2*q*q-q**3)/2, (2-5*q*q+3*q**3)/2, (q+4*q*q-3*q**3)/2, (q**3-q*q)/2)
    a, b = w(t), w(s)
    return sum(a[m]*b[k]*field[i+m-1, j+k-1] for m in range(4) for k in range(4))


def grid():
    return np.arange(Y[0], Y[1]+STEP/2, STEP), np.arange(Z[0], Z[1]+STEP/2, STEP)


def target(spec, x, y, z, axle, wheel, opening, curve):
    """Superficie resuelta de un diseño sobre la rejilla. x es la piel vigente."""
    yy, zz = np.meshgrid(y, z)
    along = lambda key: curve(*spec[key], y) if isinstance(spec[key], (tuple, list)) else np.full(len(y), float(spec[key]))
    top, bottom = along('top'), along('bottom')
    fixed = (yy < spec['ends'][0]) | (yy > spec['ends'][1]) | (zz > top) | (zz < bottom)
    fixed |= outline(x, zz, LAMP) < spec['lamp']
    fixed |= ~np.isfinite(x)
    fixed[:2], fixed[-2:], fixed[:, :2], fixed[:, -2:] = True, True, True, True
    # Sección de cada estación: del hombro (x y pendiente) al ancho pleno, siempre convexa.
    start = np.array([np.interp(t, z, x[:, j]) for j, t in enumerate(top)])
    full, level, power = along('full'), along('level'), spec.get('power', 2.0)
    t = np.clip((zz-level)/np.maximum(top-level, .02), 0, 1)
    goal = full-(full-start)*t**power
    if 'lean' in spec:
        # El plano bajo el quiebro también se inclina: el labio del paso necesita esa salida.
        goal = goal-along('lean')*np.clip(np.minimum(zz, level)-spec['foot'], 0, None)*(1-t)
    pull = spec.get('pull', .02)*smooth((yy-spec['core'][0])/spec['core'][1])*smooth((spec['core'][2]-yy)/spec['core'][3])
    # Bajo el nivel de ancho pleno la sección también manda; cede al llegar al borde inferior.
    pull = pull*smooth((zz-bottom)/.14)
    # El borde del paso es una línea de diseño: avance por ángulo, de delante (0°) a atrás (180°).
    far, angle = np.hypot(yy-axle, np.maximum(0, zz-wheel)), np.degrees(np.arctan2(np.maximum(0, zz-wheel), axle-yy))
    ring = smooth((far-opening+.010)/.008)*smooth((opening+.022-far)/.010)
    force = spec['edge'][2]*ring
    line = curve(*spec['edge'][:2], angle)
    goal = np.where(pull+force > 0, (pull*goal+force*line)/np.maximum(pull+force, 1e-9), goal)
    pull = pull+force
    return relax(np.where(np.isfinite(x), x, 0), ~fixed, pull, goal, spec.get('stretch', 1.0)), fixed


def reader(ob):
    """Lectura del avance de la piel evaluada. Sigue la superficie curva, no la faceta."""
    mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    mesh.calc_loop_triangles()
    spots, normals = [v.co.copy() for v in mesh.vertices], [v.normal.copy() for v in mesh.vertices]
    faces = [tuple(t.vertices) for t in mesh.loop_triangles]
    tree = BVHTree.FromPolygons(spots, faces)

    def probe(y, z):
        hit, _, k, _ = tree.ray_cast((1.2, y, z), (-1, 0, 0), .8)
        if hit is None:
            return np.nan
        # Media de los planos tangentes de los tres vértices, a mitad de camino desde la faceta.
        weights = poly_3d_calc([spots[i] for i in faces[k]], hit)
        lift = sum(w*(spots[i]-hit).dot(normals[i])/max(.3, normals[i].x) for w, i in zip(weights, faces[k]))
        return hit.x+.5*lift
    return probe


def shape(points, fill, read, axle, wheel, opening, curve):
    """Aplica el diseño a los puntos de control. fill rehace la piel y read la vuelve a leer."""
    spec = FENDERS[FENDER_DESIGN]
    if spec is None:
        return points
    y, z = grid()
    survey = lambda: np.array([[probe(a, b) for a in y] for probe in [read()] for b in z])
    x = survey()
    made, fixed = target(spec, x, y, z, axle, wheel, opening, curve)
    side = np.where(points[:, 0] < 0, -1, 1)
    zone = (np.abs(points[:, 0]) > .60) & (points[:, 1] > Y[0]) & (points[:, 1] < Y[1]) & (points[:, 2] > Z[0]) & (points[:, 2] < Z[1])
    # La subdivisión suaviza lo que se pide a los puntos de control: repetir hasta llegar a la superficie.
    for turn in range(PASSES):
        points = points.copy()
        points[zone, 0] += side[zone]*sample(np.where(fixed, 0, made-x), points[zone, 1], points[zone, 2])
        fill(points)
        x = survey()
        left = 1000*np.abs(made-x)[~fixed]
        print('Aleta, pasada', turn+1, 'resto medio y p99 (mm)', left.mean().round(3), np.percentile(left, 99).round(3), flush=True)
    return points
