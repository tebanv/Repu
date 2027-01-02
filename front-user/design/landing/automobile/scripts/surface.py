"""Piel D.2. Una sola jaula cuyas aristas siguen las líneas de carácter.

Las secciones horizontales de D.1 cruzaban capó, hombro y faros. Aquí cada
fila es una línea del diseño que rodea el carro y la tapa superior reúne
capó, parabrisas, techo y luneta en una rejilla regular. Catmull-Clark
sobre una rejilla sin polos interiores da curvatura continua entre líneas.
"""
import os

import bpy
import numpy as np
import fender
import front
import rear_bumper
import rear_fender
from geometry import link, mix
from wheel_arch import sculpt

# Fracción lateral de las columnas frontales y posteriores, centro → esquina.
LATERAL = (0, .24, .45, .60, .72, .82, .90, .96, 1)
# Retroceso en planta medido sobre la firma óptica (fracción de esquina).
NOSE = ((0, .25, .525, .625, .669, .8125, .9625, 1),
        (0, .012, .058, .136, .191, .449, .846, 1))
TAIL = ((0, .25, .5, .65, .70, .9625, 1), (0, .012, .055, .155, .222, .833, 1))

# y de cada estación lateral sobre el hombro, de esquina a esquina.
SIDE_Y = (-1.66, -1.52, -1.36, -1.16, -1.0, -.88, -.80, -.55, -.25, .02,
          .33, .72, 1.06, 1.31, 1.48, 1.60, 1.70, 1.785)
KEYS = (-1.66, -1.36, -.8, 0, .9, 1.4, 1.64, 1.785)

# Por línea: centro delantero (y, z), centro trasero (y, z), y de esquina
# delantera y trasera, x y z laterales en KEYS y dureza lateral.
LINES = {
    'shoulder': ((-1.972, .796), (1.930, 1.024), -1.66, 1.785,
                 (.800, .872, .887, .891, .891, .883, .856, .798),
                 (.862, .892, .912, .928, .948, .970, .990, 1.008), .62),
    'shoulder_low': ((-1.998, .772), (1.957, .990), -1.665, 1.79,
                     (.806, .879, .893, .897, .897, .889, .862, .805),
                     (.832, .860, .878, .893, .913, .935, .955, .974), 0),
    'lamp_low': ((-2.014, .678), (1.955, .880), -1.67, 1.80,
                 (.822, .880, .884, .884, .886, .887, .867, .817),
                 (.728, .755, .775, .785, .795, .820, .850, .885), 0),
    'ledge': ((-2.066, .640), (1.970, .722), -1.69, 1.825,
              (.843, .882, .872, .864, .874, .887, .876, .832),
              (.645, .645, .640, .640, .665, .700, .725, .755), 0),
    'face': ((-2.086, .545), (2.082, .684), -1.715, 1.85,
             (.852, .883, .862, .842, .857, .886, .880, .842),
             (.545, .525, .490, .510, .575, .610, .622, .635), 0),
    'crease': ((-2.090, .420), (2.0887, .530), -1.74, 1.865,
               (.850, .883, .884, .886, .889, .888, .882, .845),
               (.415, .395, .345, .412, .492, .510, .515, .522), .55),
    'lower': ((-2.082, .295), (2.078, .385), -1.75, 1.86,
              (.834, .874, .870, .864, .866, .873, .868, .832),
              (.318, .312, .310, .318, .335, .345, .355, .378), 0),
    'sill': ((-2.078, .226), (2.035, .238), -1.755, 1.84,
             (.800, .858, .866, .866, .864, .858, .846, .806),
             (.234, .246, .262, .266, .264, .250, .240, .236), .5),
    'under': ((-2.040, .180), (1.985, .186), -1.74, 1.81,
              (.765, .828, .840, .840, .838, .830, .818, .780),
              (.181, .187, .190, .190, .188, .184, .182, .184), 0),
}

# Tapa superior. Columnas de centro a costado, (x, y, z) sin la última, que
# es el propio hombro. Las estaciones extremas también salen de la fila.
HOOD = {
    1: (-1.930, .836), 2: (-1.780, .883), 3: (-1.510, .941),
    4: (-1.220, .992), 5: (-1.030, 1.022),
}
HOOD_WIDTH = {1: (.14, .27, .42, .54, .64, .722, .774),
              2: (.16, .315, .475, .595, .69, .768, .822),
              3: (.185, .37, .53, .65, .74, .805, .850),
              4: (.21, .43, .58, .685, .765, .820, .858),
              5: (.225, .475, .605, .70, .77, .818, .858)}
# Diseños del capó (E.2.1-A). «h2» es el aprobado y consolidado en v021, y el valor por
# defecto. «v020» reproduce el maestro anterior. REPU_HOOD_DESIGN elige otro solo en los
# estudios. Salvo v020, queda anotado en body_shell['hoodDesign']. Ninguno añade filas
# ni columnas a la jaula.
# drop: relieve por columna sobre la corona (m); grow: su fuerza por fila; crease:
# dureza del nervio en los tramos 1-2, 2-3, 3-4 y 4-5; rib: nervio esculpido.
HOODS = {
    'v020': dict(width=HOOD_WIDTH, drop=(-.013, -.010, .019, -.019, -.024, -.014, -.007, -.002),
                 grow=(.5, 1, 1.2, 1.1, .6), crease=(1, 1, 1, 1)),
    # Conservador: mismo nervio en la jaula, sin hondonada central, con salida
    # progresiva y llegada tensa al parabrisas.
    'h1': dict(width={1: (.14, .27, .42, .54, .64, .722, .774),
                      2: (.16, .315, .475, .595, .69, .768, .822),
                      3: (.185, .365, .53, .65, .74, .805, .850),
                      4: (.21, .41, .575, .685, .765, .820, .858)},
               drop=(0, .003, .015, -.012, -.018, -.012, -.006, -.002),
               grow=(.5, 1, 1.05, .6), crease=(1, .95, .7, .25),
               reach=dict(at=.5, bulge=.003, columns=(.22, .432, .58, .69, .77, .818, .858)), cowl=1),
    # Esculpido: base sin nervio, columnas cerradas en torno a la cresta y flanco
    # repartido hacia la esquina del parabrisas.
    'h2': dict(width={1: (.21, .30, .39, .52, .64, .722, .774),
                      2: (.25, .345, .435, .57, .69, .768, .822),
                      3: (.30, .395, .49, .63, .74, .805, .850),
                      4: (.31, .430, .54, .67, .765, .820, .858)},
               drop=(0, 0, 0, -.003, -.008, -.008, -.005, -.002),
               grow=(.5, 1, 1.2, 1.1), crease=(0, 0, 0, 0),
               lift={3: (0, 0, 0, .001, .004, .006, .005, .001),
                     4: (0, 0, 0, .004, .012, .017, .013, .006)},
               reach=dict(at=.45, bulge=.002, columns=(.27, .442, .57, .69, .77, .818, .858)), cowl=1,
               rib=dict(line=((-1.93, -1.78, -1.51, -1.22, -1.03, -.94), (.285, .335, .395, .432, .446, .448)),
                        inner=(.035, .30), outer=(.31, .17), radius=(.008, .060),
                        front=(-1.94, -1.70), back=(-1.46, -.93))),
}
HOOD_DESIGN = os.environ.get('REPU_HOOD_DESIGN', 'h2')

# Diseños del costado (E.2.1-B). «d2» es el aprobado y consolidado en v022, y el valor por
# defecto. «v021» reproduce el costado anterior. REPU_FLANK_DESIGN elige otro solo en los
# estudios. Salvo v021, queda anotado en body_shell['flankDesign']. Cada línea puede declarar sus propias estaciones (y), x, z,
# dureza y desvanecimiento; lo que no declara sale de LINES. bulge: resalte del estribo.
DOOR = (-1.66, -1.36, -.95, -.75, -.55, -.30, 0, .45, .9, 1.15, 1.4, 1.64, 1.785)


def door(name, x, z, **options):
    """Línea de LINES con estaciones propias entre los pasos. Los extremos no cambian."""
    _, _, _, _, xs, zs, _ = LINES[name]
    return dict(y=DOOR, x=(*xs[:2], *x, *xs[5:]), z=(*zs[:2], *z, *zs[5:]), **options)


FLANKS = {
    'v021': dict(bulge=.022),
    # Continuous Flow: mismo pliegue, valle menos hondo y estribo sin resalte.
    'd1': dict(
        bulge=0,
        face=door('face', (.871, .868, .865, .863, .862, .864, .869, .877),
                  (.503, .490, .494, .500, .510, .542, .575, .595)),
        lower=door('lower', (.872, .882, .882, .880, .878, .876, .874, .873),
                   (.311, .310, .312, .315, .318, .326, .335, .340)),
        sill=door('sill', (.866, .878, .880, .877, .874, .869, .866, .866),
                  (.260, .260, .262, .264, .265, .265, .264, .258))),
    # Sculpted Tension: el pliegue nace bajo, tras la rueda, y sube hacia atrás. La fila
    # «lower» lo acompaña de cerca para que quede tenso sin añadir geometría.
    'd2': dict(
        bulge=0,
        ledge=door('ledge', (.876, .876, .876, .876, .876, .877, .880, .883),
                   (.640, .640, .650, .670, .690, .706, .712, .706)),
        face=door('face', (.868, .869, .869, .868, .867, .868, .872, .879),
                  (.490, .462, .490, .535, .572, .610, .630, .622)),
        crease=door('crease', (.880, .886, .891, .894, .895, .894, .892, .890),
                    (.335, .312, .360, .412, .448, .487, .514, .518), hard=1,
                    fade=((-1.7, -.95, -.6, .80, 1.25, 1.8), (0, 0, 1, 1, 0, 0))),
        lower=door('lower', (.872, .881, .885, .885, .884, .882, .879, .877),
                   (.302, .281, .312, .357, .392, .430, .452, .430)),
        sill=door('sill', (.866, .878, .878, .872, .867, .863, .863, .866),
                  (.260, .258, .260, .264, .264, .264, .264, .258))),
    # Minimal Sculpture: un solo volumen con una inflexión ancha y sin arista.
    'd3': dict(
        bulge=0,
        ledge=door('ledge', (.876, .876, .876, .876, .877, .878, .880, .883),
                   (.640, .640, .645, .655, .665, .680, .694, .698)),
        face=door('face', (.870, .870, .870, .870, .870, .871, .875, .880),
                  (.500, .495, .508, .530, .555, .582, .605, .610)),
        crease=door('crease', (.878, .883, .886, .887, .887, .886, .885, .886),
                    (.345, .345, .372, .405, .432, .462, .490, .502), hard=.15,
                    fade=((-1.7, -.95, -.5, .8, 1.25, 1.8), (0, 0, 1, 1, 0, 0))),
        lower=door('lower', (.872, .881, .882, .881, .879, .877, .874, .873),
                   (.306, .304, .314, .328, .340, .352, .362, .355)),
        sill=door('sill', (.866, .878, .879, .876, .872, .868, .864, .864),
                  (.260, .260, .262, .264, .264, .264, .264, .258))),
}
FLANK_DESIGN = os.environ.get('REPU_FLANK_DESIGN', 'd2')

CABIN = {
    6: ((0, -.965, 1.037), (.23, -.958, 1.037), (.44, -.938, 1.036), (.58, -.905, 1.034),
        (.68, -.868, 1.030), (.742, -.830, 1.020), (.790, -.800, .996), (.846, -.795, .955)),
    7: ((0, -.600, 1.232), (.22, -.594, 1.231), (.42, -.572, 1.227), (.57, -.530, 1.219),
        (.672, -.462, 1.200), (.728, -.455, 1.130), (.772, -.480, 1.050), (.846, -.520, .972)),
    8: ((0, -.225, 1.408), (.20, -.220, 1.407), (.37, -.203, 1.402), (.50, -.170, 1.392),
        (.594, -.110, 1.366), (.682, -.140, 1.265), (.773, -.200, 1.052), (.848, -.230, .984)),
    9: ((0, -.090, 1.440), (.20, -.086, 1.439), (.36, -.072, 1.432), (.49, -.045, 1.418),
        (.592, .000, 1.388), (.683, .010, 1.268), (.774, .020, 1.056), (.850, .020, .989)),
    10: ((0, .340, 1.462), (.20, .340, 1.460), (.36, .340, 1.452), (.49, .340, 1.436),
         (.592, .335, 1.402), (.684, .330, 1.270), (.776, .330, 1.063), (.851, .330, .994)),
    11: ((0, .740, 1.453), (.20, .740, 1.451), (.36, .740, 1.443), (.485, .738, 1.427),
         (.585, .732, 1.394), (.678, .725, 1.266), (.774, .720, 1.074), (.850, .720, 1.002)),
    12: ((0, 1.110, 1.431), (.20, 1.110, 1.429), (.36, 1.108, 1.422), (.48, 1.104, 1.406),
         (.575, 1.095, 1.372), (.664, 1.080, 1.255), (.764, 1.065, 1.084), (.847, 1.060, 1.012)),
    13: ((0, 1.380, 1.405), (.20, 1.379, 1.403), (.355, 1.376, 1.396), (.47, 1.368, 1.380),
         (.562, 1.350, 1.345), (.645, 1.330, 1.238), (.750, 1.315, 1.092), (.840, 1.310, 1.021)),
    14: ((0, 1.545, 1.365), (.20, 1.543, 1.363), (.35, 1.538, 1.356), (.462, 1.525, 1.340),
         (.548, 1.495, 1.306), (.628, 1.478, 1.215), (.733, 1.480, 1.096), (.830, 1.482, 1.026)),
    15: ((0, 1.712, 1.212), (.22, 1.708, 1.211), (.40, 1.694, 1.208), (.525, 1.670, 1.200),
         (.610, 1.632, 1.180), (.670, 1.605, 1.136), (.738, 1.600, 1.080), (.818, 1.602, 1.026)),
    16: ((0, 1.872, 1.056), (.22, 1.868, 1.056), (.41, 1.853, 1.053), (.55, 1.828, 1.048),
         (.640, 1.798, 1.041), (.700, 1.768, 1.033), (.748, 1.742, 1.024), (.803, 1.718, 1.010)),
}


def curve(xs, ys, at):
    """Interpolación cúbica monótona. No añade ondas entre estaciones."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(xs), np.diff(ys)/np.diff(xs)
    m = np.zeros(len(xs))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs)-1):
        if d[i-1]*d[i] > 0:
            a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]
            m[i] = (a+b)/(a/d[i-1]+b/d[i])
    at = np.clip(np.asarray(at, float), xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, at, 'right')-1, 0, len(h)-1)
    t = (at-xs[i])/h[i]
    return ((1+2*t)*(1-t)**2*ys[i] + t*(1-t)**2*h[i]*m[i]
            + t*t*(3-2*t)*ys[i+1] + t*t*(t-1)*h[i]*m[i+1])


def perimeter_row(line, own=None):
    """Media vuelta: centro delantero → esquina → costado → centro trasero."""
    own = own or {}
    front, rear, yf, yr, xs, zs, _ = line
    out = []
    zf = curve((0, .5, 1), (front[1], mix(front[1], zs[0], .30), zs[0]), LATERAL)
    for s, g, z in zip(LATERAL, curve(*NOSE, LATERAL), zf):
        out.append((xs[0]*s, mix(front[0], yf, g), z))
    at = own.get('y', KEYS)
    x, z = curve(at, own.get('x', xs), SIDE_Y), curve(at, own.get('z', zs), SIDE_Y)
    for j in range(1, len(SIDE_Y)-1):
        y = SIDE_Y[j]
        # Las líneas bajas nacen más adelante y mueren más atrás.
        y += (yf-SIDE_Y[0])*max(0, 1-j/5)**1.5 + (yr-SIDE_Y[-1])*max(0, 1-(len(SIDE_Y)-1-j)/5)**1.5
        out.append((x[j], y, z[j]))
    zr = curve((0, .5, 1), (rear[1], mix(rear[1], zs[-1], .30), zs[-1]), LATERAL)
    for s, g, zz in reversed(list(zip(LATERAL, curve(*TAIL, LATERAL), zr))):
        out.append((xs[-1]*s, mix(rear[0], yr, g), zz))
    return out


def quintic(t):
    """Paso suave con primera y segunda derivada nulas en ambos extremos."""
    t = np.clip(t, 0, 1)
    return t**3*(10+t*(6*t-15))


def ridge(points, spec):
    """Nervio sobre los puntos densos del capó: cresta tensa, panel y flanco.

    La altura entra y sale con un paso quíntico y el radio de la cresta crece hacia
    el parabrisas. Así la línea se disuelve y ningún reflejo tiene que rodearla.
    """
    x, y, z = points.T
    s = np.abs(x)-curve(*spec['line'], y)
    (a, inner), (b, outer) = spec['inner'], spec['outer']
    (y0, y1), (y2, y3), (r0, r1) = spec['front'], spec['back'], spec['radius']
    height = quintic((y-y0)/(y1-y0))*(1-quintic((y-y2)/(y3-y2)))
    radius = r0+(r1-r0)*quintic((y-y2)/(y3-y2))
    # Distancia suavizada a cada lado: el redondeo de la cresta es una hipérbola.
    soft = np.sqrt(s*s+radius**2)
    left, right = (soft-s)/2, (soft+s)/2
    fall = lambda d, slope, length: slope*length/3*(1-np.clip(1-d/length, 0, 1)**3)
    top = b*outer/3
    relief = top-fall(left, a, inner)-fall(right, b, outer)
    out = points.copy()
    out[:, 2] += np.where((z > .78) & (y < y3), height*relief, 0)
    return out


def hood_row(j, edge):
    """Dos nervios que convergen hacia el morro y aletas altas."""
    y0, z0 = HOOD[j]
    design = HOODS[HOOD_DESIGN]
    drop = np.array(design['drop'])*design['grow'][j-1]+np.array(design.get('lift', {}).get(j, 0))
    xs = (0, *design['width'][j])
    out = []
    for k, x in enumerate(xs):
        t = x/edge[0]
        y = mix(y0, edge[1], curve(*NOSE, [min(1, t*.985)])[0])
        # Cae al hombro con una corona llena.
        z = mix(z0, edge[2], curve((0, .5, .8, 1), (0, .10, .46, 1), [t])[0])
        out.append((x, y, z+drop[k]))
    return out


def reach(top, spec):
    """Fila 5 sobre la recta que une la 4 con la base del parabrisas.

    El capó llega tenso al cristal y el quiebro queda en la propia fila 6, no en
    una hondonada ancha por delante de ella. bulge añade la corona longitudinal.
    """
    out = []
    for k, (a, b) in enumerate(zip(top[4], top[6])):
        t = spec['at']
        x, y, z = (mix(m, n, t) for m, n in zip(a, b))
        out.append((spec['columns'][k-1] if k else 0, y, z+spec['bulge']))
    return out


def cage():
    """Vértices, caras y aristas vivas de la jaula completa y simétrica."""
    names = list(LINES)
    flank = FLANKS[FLANK_DESIGN]
    rows = [perimeter_row(LINES[k], flank.get(k)) for k in names]
    wide, long = len(LATERAL)-1, len(SIDE_Y)-1
    vertices, index, places = [], {}, []

    def vid(key, point):
        if key not in index:
            index[key] = len(vertices)
            # Fila y columna de la línea. Las tapas quedan fuera de las filas 0 a 8.
            places.append(key[1:3] if key[0] == 'r' else (len(rows) if key[1] else -1, 0))
            vertices.append(tuple(map(float, point)))
        return index[key]

    def ring(i, n, s):
        """n recorre media vuelta. En los centros ambos lados comparten vértice."""
        x, y, z = rows[i][n]
        last = len(rows[i])-1
        return vid(('r', i, n, 1 if n in (0, last) else s), (s*x if n not in (0, last) else 0, y, z))

    def border(i, j, k, s):
        if j == 0:
            return ring(i, k, s)
        if j == long:
            return ring(i, wide+long+wide-k, s)
        return ring(i, wide+j, s)

    caps = {}
    top = {j: hood_row(j, rows[0][wide+j]) for j in HOODS[HOOD_DESIGN]['width']} | CABIN
    design = HOODS[HOOD_DESIGN]
    if 'reach' in design:
        top[5] = reach(top, design['reach'])
    floor = len(rows)-1

    def cap(level, j, k, s):
        if j in (0, long) or k == wide:
            return border(level, j, k, s)
        if level == 0:
            x, y, z = top[j][k]
        else:
            ex, ey, ez = rows[floor][wide+j]
            t = LATERAL[k]
            a, b = rows[floor][k], rows[floor][-1-k]
            x, y, z = ex*t, mix(mix(a[1], b[1], j/long), ey, .9), ez
        return vid(('c', level, j, k, 1 if k == 0 else s), (s*x if k else 0, y, z))

    faces, creases, dark = [], {}, []
    band = names.index('sill')

    def crease(a, b, value):
        if value > 0:
            creases[tuple(sorted((a, b)))] = value

    for s in (1, -1):
        turn = (lambda f: f) if s == 1 else (lambda f: f[::-1])
        for i in range(floor):
            for n in range(len(rows[0])-1):
                faces.append(turn((ring(i, n, s), ring(i+1, n, s), ring(i+1, n+1, s), ring(i, n+1, s))))
                dark.append(i >= band)
        for level in (0, floor):
            for j in range(long):
                for k in range(wide):
                    quad = (cap(level, j, k, s), cap(level, j, k+1, s),
                            cap(level, j+1, k+1, s), cap(level, j+1, k, s))
                    faces.append(turn(quad if level == 0 else quad[::-1]))
                    dark.append(level == floor)
        for i, name in enumerate(names):
            hard = flank.get(name, {}).get('hard', LINES[name][-1])
            for j in range(1, long-1):
                y = SIDE_Y[j]
                # El hombro nace suave en la aleta y se tensa hacia la puerta.
                fade = float(curve((-1.7, -1.25, -.7, 1.5, 1.8), (.1, .35, 1, 1, .6), [y])[0])
                if name == 'crease':
                    fade = float(curve(*flank.get(name, {}).get('fade', ((-1.7, -.9, -.4, .8, 1.3, 1.8), (0, 0, 1, 1, 0, 0))), [y])[0])
                crease(ring(i, wide+j, s), ring(i, wide+j+1, s), hard*fade)
        # Repisa bajo los faros. Se disuelve al entrar en la aleta.
        ledge, low = names.index('ledge'), names.index('sill')
        for n in range(wide+2):
            crease(ring(ledge, n, s), ring(ledge, n+1, s), .6*(1-n/(wide+2))**.5)
            crease(ring(low, n, s), ring(low, n+1, s), .5)
        # Repisa del parachoques trasero. Se disuelve antes de la aleta.
        face, last = names.index('face'), len(rows[0])-1
        for n in range(wide+1):
            crease(ring(face, last-n, s), ring(face, last-n-1, s), 1-(n/(wide+1))**2)
        for k in range(wide):
            crease(ring(0, k, s), ring(0, k+1, s), .55)
            crease(ring(0, last-k, s), ring(0, last-k-1, s), .55)
            if k < 6:
                crease(cap(0, 6, k, s), cap(0, 6, k+1, s), design.get('cowl', .75))
                crease(cap(0, 14, k, s), cap(0, 14, k+1, s), .8)
        for j, value in enumerate(design['crease'], 1):
            crease(cap(0, j, 2, s), cap(0, j+1, 2, s), value)
    return vertices, faces, creases, dark, places


def dense(levels=2):
    """Evaluar la jaula y devolver una rejilla con resolución para los arcos."""
    vertices, faces, creases, dark, places = cage()
    data = bpy.data.meshes.new('cage')
    data.from_pydata(vertices, [], faces)
    data.update(calc_edges=True)
    # El faldón oscuro termina en una arista de la jaula, no en un corte de color.
    for face, lower in zip(data.polygons, dark):
        face.material_index = int(lower)
    attr = data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    for edge in data.edges:
        attr.data[edge.index].value = creases.get(tuple(sorted(edge.vertices)), 0)
    for name, k in (('row', 0), ('column', 1)):
        data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [float(p[k]) for p in places])
    ob = link('cage', data, group='render_helpers')
    mod = ob.modifiers.new('surface', 'SUBSURF')
    mod.levels = mod.render_levels = levels
    graph = bpy.context.evaluated_depsgraph_get()
    result = ob.evaluated_get(graph).data
    points = np.array([v.co[:] for v in result.vertices])
    polygons = [tuple(p.vertices) for p in result.polygons]
    tones = [p.material_index for p in result.polygons]
    grid = []
    for name in ('row', 'column'):
        grid.append(np.empty(len(points), np.float32))
        result.attributes[name].data.foreach_get('value', grid[-1])
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(data)
    return points, polygons, tones, grid


def skin(parent, w, v, axles, materials):
    """Piel densa con aletas esculpidas y caja exterior exacta."""
    points, polygons, tones, grid = dense()
    if 'rib' in HOODS[HOOD_DESIGN]:
        points = ridge(points, HOODS[HOOD_DESIGN]['rib'])
    r, opening, relief = v['wheelRadius'], v['wheelArchRadius'], w['fenderCrownRadius']
    width, half = w['bodyWidth']/2, v['halfLength']
    # El labio redondeado del paso rebaja esta cresta hasta la media anchura.
    crest = width+.00124
    points = np.array([sculpt(tuple(p), axles, r, opening, relief, width, FLANKS[FLANK_DESIGN]['bulge']) for p in points])
    data = bpy.data.meshes.new('body_shell')
    for material in materials:
        data.materials.append(material)
    ob = link('body_shell', data, parent)
    scale = np.ones(4)

    def fitted():
        pts = points.copy()
        pts[:, 0] *= scale[0]
        pts[:, 1] = np.where(pts[:, 1] < 0, pts[:, 1]*scale[1], pts[:, 1]*scale[2])
        up = np.clip((pts[:, 2]-1.0)/.4, 0, 1)
        pts[:, 2] *= 1+(scale[3]-1)*up
        return pts

    def fill(pts):
        data.clear_geometry()
        data.from_pydata([tuple(p) for p in pts], [], polygons)
        data.polygons.foreach_set('material_index', tones)
        data.update()
        if not ob.modifiers:
            mod = ob.modifiers.new('surface', 'SUBSURF')
            mod.levels = mod.render_levels = 1
        bpy.context.view_layer.update()

    for _ in range(4):
        last = fitted()
        fill(last)
        shape = np.array([p.co[:] for p in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
        # Ajuste de escala inferior a milímetros por el suavizado final.
        scale *= (crest/shape[:, 0].max(), half/-shape[:, 1].min(), half/shape[:, 1].max(),
                  w['overallHeight']/shape[:, 2].max())
    print('Ajuste de caja', scale.round(5), flush=True)
    if front.FRONTS[front.FRONT_DESIGN]:
        # Con la caja ya resuelta: el frontal no reescala ópticas, capó ni costado.
        last = front.shape(last, *grid, curve)
        fill(last)
    if fender.FENDERS[fender.FENDER_DESIGN]:
        # También después del ajuste: la aleta lee la piel terminada y solo mueve su zona.
        last = fender.shape(last, fill, lambda: fender.reader(ob), axles[0], r, opening, curve)
    if rear_fender.REAR_FENDERS[rear_fender.REAR_FENDER_DESIGN]:
        last = rear_fender.shape(last, fill, lambda: fender.reader(ob), axles[1], r, opening, curve)
    if rear_bumper.REAR_BUMPERS[rear_bumper.REAR_BUMPER_DESIGN]:
        # El último: parte de la aleta trasera ya resuelta y no la mueve.
        last = rear_bumper.shape(last, *grid, fill, rear_bumper.reader(ob), axles[1], r, opening, curve)
    for face in data.polygons:
        face.use_smooth = True
    if HOOD_DESIGN != 'v020':
        ob['hoodDesign'] = HOOD_DESIGN
    if FLANK_DESIGN != 'v021':
        ob['flankDesign'] = FLANK_DESIGN
    if front.FRONT_DESIGN != 'v022':
        ob['frontDesign'] = front.FRONT_DESIGN
    if fender.FENDER_DESIGN != 'v023':
        ob['fenderDesign'] = fender.FENDER_DESIGN
    if rear_fender.REAR_FENDER_DESIGN != 'v024':
        ob['rearFenderDesign'] = rear_fender.REAR_FENDER_DESIGN
    if rear_bumper.REAR_BUMPER_DESIGN != 'v025':
        ob['rearBumperDesign'] = rear_bumper.REAR_BUMPER_DESIGN
    return ob
