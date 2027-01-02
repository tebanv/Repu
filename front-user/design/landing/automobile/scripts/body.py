"""Carrocería D.2. Piel única, huecos que la siguen y piezas enrasadas."""
from math import cos, sin, pi
import bpy
import front
import rear_bumper
import rear_fender
from geometry import box, clay, link, loft, mix, oval, ramp, steps
from mathutils import Vector
from panels import (Layer, Skin, balance, carve, contour, cutter, drape, fair, frame_ring, groove, inlay,
                    panes, path, pocket, refine, ribbon, rounded, subtract)
from surface import skin as build_skin
from wheel_arch import recesses, finish

GLASS, BLACK, DARK, PAINT = .115, .045, .07, .5
# Ancho de la tira de luz y hundimiento de su cara respecto a la lente.
LED, RECESS = .013, .0015
# Profundidad de la tira posterior bajo la piel.
REAR_DEPTH = .01193


def reference(shell):
    """Copia sin huecos, fuente de normales. No se renderiza."""
    copy = link('skin_reference', shell.data.copy(), group='render_helpers')
    mod = copy.modifiers.new('surface', 'SUBSURF')
    mod.levels = mod.render_levels = shell.modifiers['surface'].levels
    return cutter(copy)


def settle(shell, width, smooth):
    """El labio del paso rebaja la cresta según la batalla. Corregir décimas.

    El negativo del paso acompaña a la chapa. Si quedara fijo, el labio
    cambiaría de forma y el ajuste no convergería. Su pared no se mueve.
    """
    arches = [bpy.data.objects[f'cut_{k}_left'].data for k in ('front', 'rear')]
    for _ in range(4):
        bpy.context.view_layer.update()
        data = shell.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        factor = width/max(v.co.x for v in data.vertices)
        if abs(factor-1) < .00002:
            return
        if abs(factor-1) > .001:
            raise ValueError(f'Anchura fuera de ajuste {factor}')
        for data in (shell.data, smooth.data):
            for vertex in data.vertices:
                vertex.co.x *= factor
        smooth.data.update()
        for cut in arches:
            for vertex in cut.vertices:
                if vertex.co.x > .65:
                    vertex.co.x *= factor
            cut.update()
        shell.data.update()
    raise ValueError('La anchura no converge')


def both(half):
    """Contorno simétrico a partir de la mitad +X, de abajo a arriba."""
    return half+[(-x, z, r) for x, z, r in half[::-1]]


# Contornos en metros. rounded usa (u, v, radio); contour, tramos curvos.
SIDE_GLASS = contour(([(-.742, 1.052), (.30, 1.077), (1.318, 1.108)], .035),
                     ([(1.318, 1.108), (1.118, 1.338)], .060),
                     ([(1.118, 1.338), (.70, 1.371), (.24, 1.378), (-.10, 1.340), (-.40, 1.228), (-.742, 1.052)], .012))
WINDSHIELD = contour(([(-.680, -.795), (-.37, -.901), (0, -.930), (.37, -.901), (.680, -.795)], .030),
                     ([(.680, -.795), (.612, -.470), (.522, -.180)], .050),
                     ([(.522, -.180), (.28, -.228), (0, -.240), (-.28, -.228), (-.522, -.180)], .050),
                     ([(-.522, -.180), (-.612, -.470), (-.680, -.795)], .030), mirror=True)
REAR_GLASS = contour(([(-.664, 1.760), (-.34, 1.835), (0, 1.854), (.34, 1.835), (.664, 1.760)], .055),
                     ([(.664, 1.760), (.612, 1.640), (.548, 1.532)], .030),
                     ([(.548, 1.532), (.28, 1.578), (0, 1.588), (-.28, 1.578), (-.548, 1.532)], .030),
                     ([(-.548, 1.532), (-.612, 1.640), (-.664, 1.760)], .055), mirror=True)
NOSE = both([(.40, .690, .02), (.475, .676, .03), (.70, .704, .08), (.822, .766, .02),
             (.846, .846, .012), (.56, .800, .3), (.40, .781, .3)])
INTAKE = both([(.625, .250, .020), (.640, .266, .02), (.455, .418, .035), (.400, .430, .04)])
CHANNEL = [(.752, .268, .010), (.812, .290, .012), (.786, .530, .014), (.706, .505, .016)]
# El piloto abraza la esquina y muere en punta bajo el hombro.
TAIL = [(.388, .904, .010), (.62, .900, .2), (.800, .916, .03), (.858, .981, .004),
        (.60, .989, .4), (.336, .976, .006)]
PLATE = [(.505, .408, .018), (.350, .562, .035)]
# La junta trasera pertenece a la batalla extendida, la elegida. Al construir la
# estándar se adapta 60 mm con el eje; no es una comparación con puerta fija.
SHUT_AXLE = 1.45
SHUT = {
    'front': [(-.742, 1.030), (-.800, .955), (-.812, .80), (-.800, .62), (-.765, .44), (-.725, .262)],
    'middle': [(.275, 1.050), (.272, .90), (.262, .66), (.262, .46), (.272, .268)],
    'rear': [(1.395, 1.088), (1.402, .955), (1.345, .835), (1.205, .725), (1.065, .590), (.985, .440), (.962, .268)],
}
# Aleta y parachoques traseros: y, z y parte del cambio de batalla que acompaña a cada punto.
BUMPER_SEAM = [(1.812, .925, 0), (1.800, .840, .2), (1.768, .730, .6), (1.722, .622, 1)]
HATCH = [(0, .728), (.30, .729), (.56, .734), (.690, .756), (.752, .806), (.772, .870), (.776, .920)]
HOOD_LINE = [(0, -1.945), (.30, -1.930), (.50, -1.872), (.640, -1.760), (.722, -1.58), (.768, -1.32),
             (.786, -1.05), (.784, -.86)]


def cavity():
    """Habitáculo hueco. Los vidrios se abrirán a él al hacerse translúcidos."""
    rings = []
    for z, yf, yb, x, r in [(.33, -.70, 1.00, .74, .1), (.76, -.72, 1.00, .76, .1), (.84, -.72, 1.60, .74, .12),
                            (.98, -.70, 1.62, .71, .14), (1.06, -.66, 1.60, .69, .14), (1.20, -.36, 1.50, .585, .14),
                            (1.33, -.06, 1.34, .485, .12), (1.38, .06, 1.22, .42, .12)]:
        ring = []
        for cx, cy, start in [(x-r, yb-r, 0), (-x+r, yb-r, 1), (-x+r, yf+r, 2), (x-r, yf+r, 3)]:
            ring += [(cx+r*cos((start+t)*pi/2), cy+r*sin((start+t)*pi/2), z) for t in steps(6)]
        rings.append(ring)
    return cutter(loft('cut_cabin', None, rings, .1, group='render_helpers'))


def pair(function, *args, **options):
    """Pieza izquierda y su reflejo por vértices, sin escalas negativas."""
    return reflect(function(*args, **options))


def reflect(left):
    left.name = left.data.name = left.name.replace('_left', '')+'_left'
    data = left.data.copy()
    data.name = left.name[:-5]+'_right'
    for vertex in data.vertices:
        vertex.co.x *= -1
    data.flip_normals()
    right = link(data.name, data, left.parent)
    right['provisional'] = True
    if 'face_balance' in left.modifiers:
        right.modifiers.new('face_balance', 'WEIGHTED_NORMAL').keep_sharp = True
    return left


def build(groups, h, w, v, e, p):
    axles = [p['frontLeftWheelCenter'][1], p['rearLeftWheelCenter'][1]]
    shell = build_skin(groups['body'], w, v, axles, [clay(PAINT), clay(DARK)])
    shell['provisional'] = True
    skin = Skin(shell)
    smooth = reference(shell)
    cuts = [cavity()]
    recesses(shell, axles, v['wheelRadius'], v['wheelArchRadius'])
    glazing(skin, groups, cuts)
    nose(skin, groups, cuts, h, p)
    tail(skin, groups, cuts, h, p)
    details(skin, groups, cuts, w, e, p)
    subtract(shell, cuts)
    finish(shell)
    settle(shell, w['bodyWidth']/2, smooth)
    rear_fender.diagonals(shell, axles[1], v['wheelRadius'], v['wheelArchRadius'])
    normals = shell.modifiers.new('face_balance', 'WEIGHTED_NORMAL')
    normals.keep_sharp = True
    # Los cortes dejan triángulos finos que ensucian el reflejo. La cara vista
    # recupera la normal de la piel entera; las paredes conservan la suya.
    clean = shell.modifiers.new('skin_normals', 'DATA_TRANSFER')
    clean.object, clean.use_loop_data = smooth, True
    clean.data_types_loops = {'CUSTOM_NORMAL'}
    clean.loop_mapping = 'POLYINTERP_LNORPROJ'
    clean.use_max_distance, clean.max_distance = True, .0006
    return shell


def glazing(skin, groups, cuts):
    """Aperturas reales con marco negro y vidrio algo hundido."""
    body, glass = groups['body'], groups['glass']
    cuts.append(pocket(skin, 'side_glass', 'left', SIDE_GLASS, .115, flat=True, fillet=.003))
    cuts.append(pocket(skin, 'windshield', 'top', WINDSHIELD, .055, fillet=.003, step=.04))
    cuts.append(pocket(skin, 'rear_glass', 'top', REAR_GLASS, .055, fillet=.003))
    for name, line, width in [('windshield', WINDSHIELD, .022), ('rear', REAR_GLASS, .030)]:
        frame_ring(skin, 'frame_'+name, body, 'top', line, width, -.016, -.0025, BLACK)
        inlay(skin, 'glass_'+name, glass, 'top', line, -.012, -.0045, GLASS, gap=width-.006, step=.045)
    pair(frame_ring, skin, 'frame_side', body, 'left', SIDE_GLASS, .015, -.022, -.0018, BLACK)
    # Un hueco continuo por costado. Los montantes montan sobre el canto del vidrio.
    cut = lambda y: ((y, 1.05), (y-.036-.124*max(0, y-.4), 1.40))
    for name, lo, hi, group, low, high, tone in [
            ('side_sail', None, cut(-.565), body, -.018, -.0022, BLACK),
            ('glass_front_side', cut(-.575), cut(.245), glass, -.0155, -.0080, GLASS),
            ('side_pillar_b', cut(.234), cut(.316), body, -.018, -.0022, BLACK),
            ('glass_rear_side', cut(.305), cut(1.098), glass, -.0155, -.0080, GLASS),
            ('side_pillar_quarter', cut(1.088), cut(1.116), body, -.018, -.0022, BLACK),
            ('glass_quarter', cut(1.106), None, glass, -.0155, -.0080, GLASS)]:
        pair(inlay, skin, name, group, 'left', divide(SIDE_GLASS, lo, hi), low, high, tone,
             gap=.008 if 'glass' in name else .001, step=.03)
    for parts in panes(bpy.data.objects).values():
        fair(parts)


def divide(line, low, high):
    """Recortar el contorno lateral con dos rectas inclinadas."""
    for cut, keep in ((low, 1), (high, -1)):
        if not cut:
            continue
        a, b = Vector(cut[0]), Vector(cut[1])

        def side(q):
            return keep*((b-a).y*(q.x-a.x)-(b-a).x*(q.y-a.y))

        out = []
        for q, r in zip(line, line[1:]+line[:1]):
            s, t = side(q), side(r)
            if s >= 0:
                out.append(q)
            if (s > 0) != (t > 0) and s != t:
                out.append(q.lerp(r, s/(s-t)))
        line = [q for q, r in zip(out, out[1:]+out[:1]) if (q-r).length > .0008]
        # Densificar el corte recto para seguir la curvatura.
        dense = []
        for q, r in zip(line, line[1:]+line[:1]):
            n = int((r-q).length/.016)
            dense += [q.lerp(r, k/(n+1)) for k in range(n+1)]
        line = dense
    return line


def nose(skin, groups, cuts, h, p):
    trim, lights = groups['body'], groups['lighting']
    cuts.append(pocket(skin, 'nose', 'front', refine(skin, 'front', rounded(NOSE)), .075, fillet=.004, step=.025))
    inlay(skin, 'nose_bridge', trim, 'front', rounded(both([(.402, .690, .004), (.402, .781, .004)])),
          -.05, -.016, BLACK, gap=.003)
    lamp = [(.408, .690, .006), (.475, .676, .03), (.70, .704, .08), (.822, .766, .02),
            (.846, .846, .012), (.56, .800, .3), (.408, .7815, .006)]
    signature(skin, lights, refine(skin, 'front', rounded(lamp)), h, p)
    lower_front(skin, trim, cuts)


def lower_front(skin, trim, cuts):
    """Toma inferior con láminas y conductos laterales. Las medidas salen de cada diseño."""
    spec = front.FRONTS[front.FRONT_DESIGN] or {}
    intake, duct = spec.get('intake', {}), spec.get('channel', {})
    line = both(intake['line']) if intake else INTAKE
    floor, step = intake.get('floor', -.055), intake.get('step', .025)
    cuts.append(pocket(skin, 'intake', 'front', rounded(line), intake.get('depth', .08), fillet=intake.get('fillet', .007), step=step))
    inlay(skin, 'lower_intake', trim, 'front', rounded(line), .001-intake.get('depth', .08), floor, BLACK, gap=.002, step=intake.get('back', .06))
    for i, z in enumerate(intake.get('vanes', [.296+.040*i for i in range(3)])):
        half = (reach(intake['line'], z) if intake else mix(.640, .455, (z-.266)/.152))-.012
        inlay(skin, f'intake_vane_{i}', trim, 'front', rounded(both([(half+.006, z-.004, 0), (half-.002, z+.004, 0)])),
              floor-.001, intake.get('vaneFace', -.014), .13, edge=.001)
    line = duct.get('line', CHANNEL)
    depth = duct.get('depth', .05)
    cuts.append(pocket(skin, 'channel', 'front', rounded(line), depth, fillet=duct.get('fillet', .005), step=.02))
    pair(inlay, skin, 'air_channel', trim, 'front', rounded(line), .001-depth, duct.get('floor', -.030), BLACK, gap=.002)


def reach(half, z):
    """Media anchura de un contorno a la altura z."""
    spans = [(a, b) for a, b in zip(half, half[1:]) if min(a[1], b[1]) <= z <= max(a[1], b[1]) and a[1] != b[1]]
    return min(mix(a[0], b[0], (z-a[1])/(b[1]-a[1])) for a, b in spans)


def signature(skin, lights, outline, h, p):
    """Faro con la firma empotrada. Lente, canal y tira comparten superficie.

    La cara de la tira define la capa. Su profundidad se resuelve para que pase
    por el anclaje óptico. La lente queda RECESS por encima, constante.
    """
    anchor = Vector(p[h['runningLight']['startPoint']])
    depth = .020
    for _ in range(8):
        layer = Layer(skin, depth, (.30, -2.2, .60), (.95, -1.3, .95))
        hit, normal = layer.at('front', anchor.x, anchor.z)
        if abs(hit.y-anchor.y) < 2e-6:
            break
        depth += (anchor.y-hit.y)*-normal.y
    else:
        raise ValueError('La lente no alcanza el anclaje óptico')
    lens = inlay(skin, 'light_head', lights, 'front', outline, -.073, RECESS-depth, .05, gap=.002, step=.015)
    line = [(x, z) for x, _, z in [anchor, *h['runningLight']['leftPathAfterTip']]]
    cutters = [channel(layer, 'front', line)]
    # Reservas de los proyectores, hundidas bajo la firma.
    for i, (x, z) in enumerate([(.575, .7255), (.655, .738)]):
        blade = [(x, z-.016, .004), (x+.062, z-.009, .004), (x+.070, z+.021, .004), (x+.008, z+.014, .004)]
        cutters.append(pocket(layer, f'projector_{i}', 'front', rounded(blade), .034, fillet=.001, step=.02))
        pair(inlay, layer, f'light_projector_{i}', lights, 'front', rounded(blade), -.0335, -.026, .10,
             gap=.0006, edge=.0008)
        # Dos módulos por reserva, separados del fondo y de las paredes.
        for j in range(2):
            u, v = x+.0065+.0305*j, z-.0095+.0038*j
            cell = [(u, v, .004), (u+.025, v+.003, .004), (u+.0295, v+.0205, .004), (u+.0045, v+.0175, .004)]
            pair(inlay, layer, f'light_module_{i}_{j}', lights, 'front', rounded(cell, .004), -.0265, -.007, .24,
                 edge=.0022, step=.01)
    embed(layer, lights, 'front', lens, cutters, line, 'light_running')


def channel(layer, frame, line):
    """Negativo del canal que aloja la tira, con 0,8 mm de junta."""
    return ribbon(layer, 'cut_signature', None, frame, line, LED+.0016,
                  [(1, -.009), (1, .006), (0, .006), (-1, .006), (-1, -.009), (0, -.009)], .1,
                  extend=.0008, group='render_helpers')


def embed(layer, lights, frame, lens, cutters, line, name):
    """Vaciar la lente, reflejarla y alojar la lámina de luz en el canal."""
    reflect(carve(lens, cutters))
    drape(lens, layer)
    drape(bpy.data.objects[lens.name[:-5]+'_right'], layer, -1)
    # Lámina plana con un canto de 0,7 mm. El punto central de la sección
    # recorre la directriz del contrato.
    reflect(ribbon(layer, name, lights, frame, line, LED,
                   [(1, -.0085), (1, -.0007), (.89, 0), (0, 0), (-.89, 0), (-1, -.0007), (-1, -.0085)], .76))


def tail(skin, groups, cuts, h, p):
    trim, lights = groups['body'], groups['lighting']
    # Misma construcción que el faro. REAR_DEPTH fija la capa de la tira.
    outline = refine(skin, 'rear', rounded(TAIL))
    cuts.append(pocket(skin, 'tail', 'rear', outline, .040, fillet=.003, step=.02))
    lens = inlay(skin, 'tail_housing', lights, 'rear', outline, -.038, RECESS-REAR_DEPTH, .05, gap=.002, step=.015)
    layer = Layer(skin, REAR_DEPTH, (.28, 1.3, .80), (.95, 2.2, 1.10))
    line = [(x, z) for x, _, z in h['rearLight']['leftPath']]
    cutters = [channel(layer, 'rear', line)]
    # Banda inferior con fondo y láminas verticales, bajo la tira.
    for i, (a, b, low, high) in enumerate([(.440, .545, (.9085, .9090), (.9205, .9210)),
                                           (.562, .768, (.9095, .9220), (.9290, .9405))]):
        cell = [(a+.004, low[0], .003), (b, low[1], .003), (b+.006, high[1], .003), (a+.008, high[0], .003)]
        cutters.append(pocket(layer, f'tail_cell_{i}', 'rear', rounded(cell), .019, fillet=.001, step=.02))
        pair(inlay, layer, f'light_tail_cell_{i}', lights, 'rear', rounded(cell), -.0185, -.0145, .10,
             gap=.0006, edge=.0008)
        count = round((b-a)/.0135)
        for j in range(1, count):
            t = j/count
            x, z0, z1 = mix(a+.006, b+.002, t), mix(low[0], low[1], t)+.0012, mix(high[0], high[1], t)-.0012
            fin = [(x-.0016, z0, .0005), (x+.0016, z0, .0005), (x+.0036, z1, .0005), (x+.0004, z1, .0005)]
            pair(inlay, layer, f'light_tail_fin_{i}_{j}', lights, 'rear', rounded(fin, .004), -.0150, -.0035, .20,
                 edge=.0004, step=.02)
    embed(layer, lights, 'rear', lens, cutters, line, 'light_tail')
    cuts.append(pocket(skin, 'plate', 'rear', rounded(both(rear_bumper.piece('plate', PLATE))), .024, fillet=.010, step=.025))
    inlay(skin, 'plate_blank', trim, 'rear', rounded(both([(.268, .424, .006), (.268, .540, .006)])),
          -.027, -.017, .2)
    valance = both(rear_bumper.piece('valance', [(.692, .240, .012), (.782, .280, .012), (.668, .386, .05)]))
    rise = rear_bumper.piece('rise', .0085)
    inlay(skin, 'rear_valance', trim, 'rear', rounded(valance), -.014, rise, DARK, edge=.003, step=.022)
    # Segundo plano del difusor, más estrecho, que parte la banda oscura.
    lower = both(rear_bumper.piece('diffuser', [(.560, .246, .010), (.640, .322, .012)]))
    inlay(skin, 'rear_diffuser', trim, 'rear', rounded(lower), rise-.0045, rise+.0045, BLACK, edge=.003, step=.022)
    # Portón: baja junto a la esquina, gira y corre bajo la repisa.
    cuts.append(groove(skin, 'hatch', 'rear', [(-x, z) for x, z in HATCH[:0:-1]]+HATCH, count=10))
    # Aleta y parachoques. El extremo inferior acompaña al paso de rueda.
    shift = p['rearLeftWheelCenter'][1]-SHUT_AXLE
    cuts.append(groove(skin, 'bumper', 'left', [(y+shift*k, z) for y, z, k in BUMPER_SEAM], depth=.006, count=30))


def details(skin, groups, cuts, w, e, p):
    body = groups['body']
    detail = link('body_details', parent=body)
    trim = link('body_trim', parent=body)
    box('underbody', trim, (0, 0, w['groundClearance']+.05), (1.30, 1.59, .1), .07, bevel=.035)
    for name, points in SHUT.items():
        shift = p['rearLeftWheelCenter'][1]-SHUT_AXLE if name == 'rear' else 0
        cuts.append(groove(skin, 'shut_'+name, 'left', [(y+shift, z) for y, z in points]))
        # checks.py lo descuenta para medir también con la puerta fija.
        cuts[-1]['axleShift'] = shift
    cuts.append(groove(skin, 'hood', 'top', [(-x, y) for x, y in HOOD_LINE[:0:-1]]+HOOD_LINE))
    for i, (y, z) in enumerate([(.088, .868), (1.150, .886)]):
        bar = rounded([(y-.098, z-.015, .012), (y+.098, z-.011, .012), (y+.098, z+.015, .012), (y-.098, z+.011, .012)], .01)
        pair(inlay, skin, f'handle_{i}', detail, 'left', bar, -.004, .0078, .42, edge=.004, step=.012)
    for sign, suffix in [(1, 'left'), (-1, 'right')]:
        mirror(body, detail, sign, suffix, p[suffix+'Mirror'], e['mirrorSpan']/2)
    spoiler(skin, detail, p['spoilerTip'])
    wiper(skin, trim)
    oval('interior_dashboard', groups['interior'], p['dashboardCenter'], (.60, .16, .05), .17)


def spoiler(skin, parent, target):
    """Prolongación del techo. Repite su sección hacia atrás con igual caída.

    El techo cae más deprisa que la pieza, de modo que el vuelo aparece solo.
    Dos derivas negras cierran el espacio lateral hasta la luneta.
    """
    _, tip_y, tip_z = target
    start, half = 1.405, .592
    fall = (skin.at('top', 0, start)[0].z-tip_z)/(tip_y+.052-start)

    def top(x, y):
        """Cara superior a la distancia x del eje, algo más estrecha atrás."""
        z = skin.at('top', x, start)[0].z
        return Vector((x*(1-.22*(y-start)), y, z-fall*(y-start)))

    def edge(x):
        u = abs(x)/half
        return tip_y+.052-.050*u*u-.075*u**10

    rows = []
    for t in steps(64):
        x = half*sin((t-.5)*pi)
        end = edge(x)
        up = Vector((0, 0, 1))
        # El extremo se sumerge en el pilar en los últimos centímetros.
        sink = up*.016*ramp(abs(x)/half, .90, 1)
        y1, y2, y3 = mix(start, end, .45), mix(start, end, .72), min(1.49, end-.050)
        base = skin.at('top', x, start)[0]
        under = skin.at('top', top(x, y3).x, y3)[0]
        ring = [base-up*.006, base+up*.0012, top(x, start+.004)+up*.0024, top(x, y1)+up*.0024,
                     top(x, y2)+up*.0028, top(x, end-.018)+up*.004, top(x, end-.004)+up*.0065,
                     top(x, end)+up*.0030, top(x, end-.002)-up*.0070, top(x, end-.012)-up*.0105,
                     top(x, end-.040)-up*.016, under-up*.030, base-up*.030]
        rows.append([q-sink for q in ring])
    ob = loft('spoiler_provisional', parent, rows, PAINT)
    balance(ob)
    # Deriva: base en el canto de la luneta, borde alto bajo el alerón.
    side = [(.540, 1.522), (.609, 1.635), (.640, 1.704)]
    line = path(side, 10)
    x0 = .520
    lip = top(x0, edge(x0)-.020)-Vector((0, 0, .012))
    rings = []
    for q in line:
        foot, _ = skin.at('top', q.x-.004, q.y)
        k = 0
        if q.y < lip.y:
            high = top(x0, q.y)-Vector((0, 0, .010))
        else:
            k = (q.y-lip.y)/(line[-1].y-lip.y)
            high = lip.lerp(foot, k)
        # La punta se hunde en el marco en lugar de acabar en un escalón.
        high.z = max(high.z, foot.z+.004)-.010*max(0, k*4-3)
        low = foot-Vector((0, 0, .014))
        rings.append([low+Vector((.005, 0, 0)), high+Vector((.004, 0, 0)), high-Vector((.004, 0, 0)),
                      low-Vector((.007, 0, 0))])
    fin = loft('spoiler_fin', parent, rings, BLACK)
    balance(fin)
    reflect(fin)


def wiper(skin, parent):
    """Limpialuneta apoyado en el vidrio. Única pieza asimétrica del exterior."""
    x, y = .030, 1.789
    round_cap = [Vector((x+.019*cos(2*pi*i/28), y+.019*sin(2*pi*i/28))) for i in range(28)]
    inlay(skin, 'rear_wiper_pivot', parent, 'top', round_cap, -.007, .0185, BLACK, edge=.004, step=.01)
    arm = [(x+.004, y-.0125, .004), (x+.004, y+.0125, .004), (x-.205, y-.004, .003), (x-.205, y-.0125, .003)]
    inlay(skin, 'rear_wiper_arm', parent, 'top', rounded(arm), .0045, .0145, BLACK, edge=.002, step=.012)
    ribbon(skin, 'rear_wiper_blade', parent, 'top', [(x-.045, y-.009), (x-.200, y-.011), (x-.370, y-.030)], .009,
           [(.3, -.0046), (.3, 0), (1, .0015), (1, .0045), (.45, .0085), (-.45, .0085), (-1, .0045), (-1, .0015),
            (-.3, 0), (-.3, -.0046)], DARK, step=.012)


def mirror(body, detail, sign, suffix, center, reach):
    """Carcasa ancha y baja, más alta fuera, sobre un brazo corto."""
    x, y, z = abs(center[0]), center[1], center[2]
    inner, outer = x-.080, reach
    rings = []
    for t in steps(20):
        # Extremos redondos en X y perfil que crece hacia el exterior.
        s = max(.05, 1-abs(2*t-1)**3.2)**.5
        px = mix(inner, outer, t)
        height, depth, sweep = mix(.044, .060, t)*s, mix(.082, .098, t)*s, .050*t
        ring = []
        for i in range(36):
            a = 2*pi*i/36
            c, q = cos(a), sin(a)
            # Frente redondeado y cara del cristal casi plana.
            fore = -depth*abs(c)**.9 if c < 0 else .026*s*min(1, c*2.4)
            ring.append((sign*px, y+.030+fore+sweep, z+.012+height*abs(q)**.80*(1 if q > 0 else -1)))
        rings.append(ring)
    loft('body_mirror_'+suffix, body, rings, PAINT)
    loft('mirror_stem_'+suffix, detail, [[(sign*px, y+dy+.036*cos(a), pz+.012*sin(a))
         for a in (2*pi*i/20 for i in range(20))] for px, dy, pz in
         [(.755, .055, 1.030), (.800, .045, 1.030), (.838, .035, 1.046)]], BLACK)
