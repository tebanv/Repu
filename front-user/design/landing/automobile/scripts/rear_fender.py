"""Aleta trasera (E.2.1-C.3). El mismo método que la delantera, entre dos juntas.

La zona va de la junta de la puerta trasera a la del parachoques, y del hombro al borde del
paso. La puerta (D2), el piloto, el parachoques y el hombro no se mueven: la superficie resuelta
llega a ellos con su altura y su pendiente. La parte baja trasera del paso pertenece al
parachoques y conserva su relieve; de él sale también la anchura máxima del carro.

Se describe en alzado lateral: y (largo) y z (alto), en metros. x es el avance hacia fuera.
"""
import os

import numpy as np

import fender
from fender import STEP, outline, relax, sample, smooth

# gap: distancia intacta a la junta de la puerta, por altura. band: banda de unión tras la del
# parachoques. top, bottom: límites de la zona. lamp: holgura del piloto. Lo demás, como en fender.py:
# edge es el avance del borde del paso por ángulo, de delante (0°) a atrás (180°), y su fuerza; loose,
# a qué ángulo se suelta ese borde y en cuántos grados: antes, el borde se hunde junto al parachoques;
# después, marca un bulto.
# full, level y power dan la sección; pull, cuánto manda frente a la tersura; ease, en qué altura entra
# bajo el hombro; core, en qué largo entra desde la puerta, dónde acaba tras el eje y en qué largo cede.
# turn: ancho de la franja tras la junta de la puerta donde se gira la diagonal de las caras, y altura
# hasta la que llega. Ver diagonals.
# Las estaciones se miden desde el eje.
ANGLES = (0, 15, 30, 45, 60, 90, 120, 150, 180)
REACH, CROWN = (-.45, -.25, -.10, .05, .20, .36), (-.45, -.05, .10, .36)
COMMON = dict(gap=((.50, .62, .80), (.045, .034, .026)), band=.055, bottom=.42, lamp=.030)
REAR_FENDERS = {
    'v024': None,
    # Integrated Precision: bajo el hombro, la chapa más tersa posible con el borde casi original.
    'r1': dict(COMMON, top=(CROWN, (.862, .862, .858, .850)), pull=0, loose=(135, 25),
               edge=(ANGLES, (.8970, .8976, .8982, .8978, .8978, .8984, .8990, .8997, .9000), .5)),
    # Sculpted Stability: la inclinación crece poco a poco del hombro al paso, donde apoya la rueda.
    'r2': dict(COMMON, top=(CROWN, (.925, .925, .910, .875)), loose=(150, 40),
               edge=(ANGLES, (.8970, .8976, .8980, .8974, .8970, .8968, .8965, .8985, .9000), .5),
               full=(REACH, (.8955, .8970, .8980, .8985, .8990, .8990)), level=(REACH, (.60, .60, .62, .62, .58, .55)),
               power=1.0, pull=.05, ease=.14, core=(.20, .16, .30)),
    # Monolithic Shoulder: del hombro al paso, un plano casi recto que recoge antes el arco.
    'r3': dict(COMMON, top=(CROWN, (.940, .940, .925, .885)), loose=(150, 40),
               edge=(ANGLES, (.8970, .8976, .8976, .8964, .8956, .8958, .8964, .8985, .9000), .5),
               full=(REACH, (.8945, .8955, .8968, .8975, .8986, .8990)), level=(REACH, (.62, .66, .69, .69, .62, .55)),
               power=1.05, pull=.20, ease=.07, core=(.24, .12, .30)),
}
# R2 con la misma superficie, vértice a vértice, y la diagonal girada junto a la puerta.
REAR_FENDERS['r2c'] = dict(REAR_FENDERS['r2'], turn=(.21, .93))

# «v025» es el aprobado y consolidado en v025, y el valor por defecto: R2 corregida, sin cambios.
# «v024» conserva la aleta anterior. REPU_REAR_FENDER_DESIGN elige otro solo en los estudios. Salvo
# v024, queda anotado en body_shell['rearFenderDesign'].
REAR_FENDERS['v025'] = REAR_FENDERS['r2c']
REAR_FENDER_DESIGN = os.environ.get('REPU_REAR_FENDER_DESIGN', 'v025')

# Zona de cálculo, desde el eje, y correcciones sucesivas de los puntos de control.
Y, Z, PASSES = (-.56, .46), (.36, 1.04), 4


def seat(axle, height):
    """Hundimiento del labio bajo la chapa. Ver fender.seat."""
    if REAR_FENDERS[REAR_FENDER_DESIGN] is None:
        return .0006
    return .0006-.00005*float(smooth((height-.42)/.08))


def seams(axle, z):
    """Juntas de la puerta y del parachoques en cada altura, con la batalla de la variante."""
    import body
    shift = axle-body.SHUT_AXLE
    door, bumper = np.array(body.SHUT['rear'])[::-1], np.array(body.BUMPER_SEAM)[::-1]
    return np.interp(z, door[:, 1], door[:, 0]+shift), np.interp(z, bumper[:, 1], bumper[:, 0]+shift*bumper[:, 2])


def target(spec, x, y, z, axle, wheel, opening, curve):
    """Superficie resuelta de un diseño sobre la rejilla. x es la piel vigente."""
    import body
    yy, zz = np.meshgrid(y, z)
    along = lambda key: curve(*spec[key], y-axle) if isinstance(spec[key], (tuple, list)) else np.full(len(y), float(spec[key]))
    top, bottom = along('top'), along('bottom')
    door, bumper = seams(axle, zz)
    # Bajo el extremo de la junta, el paso ya es del parachoques.
    bumper = np.where(zz < body.BUMPER_SEAM[-1][1], np.minimum(bumper, axle+.27), bumper)
    fixed = (yy < door+curve(*spec['gap'], zz)) | (yy > bumper+spec['band']) | (zz > top) | (zz < bottom) | ~np.isfinite(x)
    lamp = [(a, b) for a, b, _ in body.TAIL]
    fixed |= (yy > axle+.08) & (outline(np.nan_to_num(x), zz, lamp) < spec['lamp'])
    fixed[:2], fixed[-2:], fixed[:, :2], fixed[:, -2:] = True, True, True, True
    start = np.array([np.interp(t, z, x[:, j]) for j, t in enumerate(top)])
    goal, pull = np.where(np.isfinite(x), x, 0), np.zeros(x.shape)
    if spec.get('pull'):
        full, level = along('full'), along('level')
        t = np.clip((zz-level)/np.maximum(top-level, .02), 0, 1)
        goal = full-(full-start)*t**spec['power']
        # Cede cerca de las dos juntas, donde mandan los paneles vecinos.
        near, end, fade = spec['core']
        pull = spec['pull']*smooth((yy-door)/near)*smooth((axle+end-yy)/fade)*smooth((zz-bottom)/.14)*smooth((top-zz)/spec['ease'])
    far, angle = np.hypot(yy-axle, np.maximum(0, zz-wheel)), np.degrees(np.arctan2(np.maximum(0, zz-wheel), axle-yy))
    ring = smooth((far-opening+.010)/.008)*smooth((opening+.022-far)/.010)
    force = spec['edge'][2]*ring*smooth((spec['loose'][0]-angle)/spec['loose'][1])
    line = curve(*spec['edge'][:2], angle)
    # Dentro del hueco no se ve: seguir el borde evita que la superficie rebase la anchura máxima.
    force = np.maximum(force, .02*smooth((opening-far)/.03))
    goal = np.where(pull+force > 0, (pull*goal+force*line)/np.maximum(pull+force, 1e-9), goal)
    made = relax(np.where(np.isfinite(x), x, 0), ~fixed, pull+force, goal, spec.get('stretch', 1.0))
    return np.where(np.isfinite(x), made, np.nan), fixed


def shape(points, fill, read, axle, wheel, opening, curve):
    """Aplica el diseño a los puntos de control. fill rehace la piel y read la vuelve a leer."""
    spec = REAR_FENDERS[REAR_FENDER_DESIGN]
    if spec is None:
        return points
    y, z = np.arange(axle+Y[0], axle+Y[1]+STEP/2, STEP), np.arange(Z[0], Z[1]+STEP/2, STEP)
    survey = lambda: np.array([[probe(a, b) for a in y] for probe in [read()] for b in z])
    x = survey()
    made, fixed = target(spec, x, y, z, axle, wheel, opening, curve)
    side = np.where(points[:, 0] < 0, -1, 1)
    zone = (np.abs(points[:, 0]) > .60) & (points[:, 1] > y[0]) & (points[:, 1] < y[-1]) & (points[:, 2] > z[0]) & (points[:, 2] < z[-1])
    # También se corrige lo fijo: la subdivisión arrastra algo de los puntos vecinos.
    for turn in range(PASSES):
        points = points.copy()
        points[zone, 0] += side[zone]*sample(np.nan_to_num(made-x), points[zone, 1], points[zone, 2], (y[0], z[0]))
        fill(points)
        x = survey()
        left = 1000*np.abs(made-x)[~fixed]
        print('Aleta trasera, pasada', turn+1, 'resto medio y p99 (mm)', left.mean().round(3), np.percentile(left, 99).round(3), flush=True)
    return points


def diagonals(shell, axle, wheel, opening):
    """Gira la diagonal de las caras de cuatro lados en una franja junto a la puerta trasera.

    El motor parte cada cara en dos triángulos e interpola la normal en cada uno. Junto a esta junta el
    brillo cambia en diagonal y la partición por defecto lo cruza: se veía una cuadrícula de facetas. La
    contraria sigue el cambio. No mueve ni añade vértices, y el modificador actúa antes de la simetría.
    """
    spec = REAR_FENDERS[REAR_FENDER_DESIGN] or {}
    if 'turn' not in spec:
        return
    import bpy
    data = shell.data
    points = np.array([v.co[:] for v in data.vertices])
    corners = points[np.array([p.vertices[:] for p in data.polygons])]
    x, y, z = np.abs(corners[..., 0]), corners[..., 1], corners[..., 2]
    behind = y-seams(axle, z)[0]
    # Solo caras enteras de la aleta: las que corta la junta o el paso conservan su partición.
    inside = (x > .60) & (behind > .004) & (behind < spec['turn'][0]) & (z > spec['bottom']) & (z < spec['turn'][1])
    inside &= np.hypot(y-axle, np.maximum(0, z-wheel)) > opening+.006
    mark = data.attributes.new('turned_diagonal', 'BOOLEAN', 'FACE')
    mark.data.foreach_set('value', inside.all(1))
    tree = bpy.data.node_groups.new('turned_diagonal', 'GeometryNodeTree')
    tree.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    enter, leave, named, split = (tree.nodes.new(k) for k in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeInputNamedAttribute', 'GeometryNodeTriangulate'))
    named.data_type = 'BOOLEAN'
    named.inputs['Name'].default_value = mark.name
    split.inputs['Quad Method'].default_value = 'Fixed Alternate'
    tree.links.new(enter.outputs[0], split.inputs['Mesh'])
    tree.links.new(next(s for s in named.outputs if s.name == 'Attribute' and s.enabled), split.inputs['Selection'])
    tree.links.new(split.outputs[0], leave.inputs[0])
    shell.modifiers.new('turned_diagonal', 'NODES').node_group = tree
    shell.modifiers.move(len(shell.modifiers)-1, shell.modifiers.find('shell_symmetry'))
    print('Diagonal girada en', int(inside.all(1).sum()), 'caras de la jaula densa', flush=True)
