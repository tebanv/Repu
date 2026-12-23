"""Huecos, piezas enrasadas y juntas generados sobre la propia piel.

Cada pieza parte de un contorno plano. Se proyecta sobre la carrocería y se
desplaza según su normal, de modo que vidrio, faro o toma heredan la
curvatura en lugar de apoyarse como una caja.
"""
import json
from math import cos, degrees, pi, sin
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.interpolate import poly_3d_calc
from geometry import link, loft, mesh, steps

# Dirección hacia fuera y ejes del contorno.
FRAMES = {
    'left': (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
    'front': (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))),
    'rear': (Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))),
    'top': (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))),
}


class Skin:
    """Consulta de la piel completa, antes de abrir ningún hueco."""

    def __init__(self, ob):
        graph = bpy.context.evaluated_depsgraph_get()
        data = ob.evaluated_get(graph).data
        self.points = [v.co.copy() for v in data.vertices]
        self.normals = [v.normal.copy() for v in data.vertices]
        self.faces = [tuple(p.vertices) for p in data.polygons]
        self.tree = BVHTree.FromPolygons(self.points, self.faces)

    def smooth(self, hit, index):
        ids = self.faces[index]
        weights = poly_3d_calc([self.points[i] for i in ids], hit)
        return sum((self.normals[i]*k for i, k in zip(ids, weights)), Vector()).normalized()

    def at(self, frame, u, v):
        if u < 0 and frame != 'left':
            # Una sola mitad como fuente. Evita diferencias por la triangulación.
            hit, normal = self.at(frame, -u, v)
            return tuple(Vector((-q.x, q.y, q.z)) for q in (hit, normal))
        out, a, b = FRAMES[frame]
        hit, _, index, _ = self.tree.ray_cast(a*u+b*v+out*3, -out)
        if hit is None:
            raise ValueError(f'Contorno fuera de la piel {frame} {u:.3f}, {v:.3f}')
        return hit, self.smooth(hit, index)


class Layer(Skin):
    """Superficie paralela a la piel, a una profundidad dada, dentro de una caja."""

    def __init__(self, skin, depth, low, high):
        self.points = [p-n*depth for p, n in zip(skin.points, skin.normals)]
        self.normals = skin.normals
        self.faces = [f for f in skin.faces
                      if any(all(a < c < b for a, c, b in zip(low, self.points[i], high)) for i in f)]
        self.tree = BVHTree.FromPolygons(self.points, self.faces)


def rounded(corners, step=.014):
    """Polígono (u, v, radio) con esquinas en arco y lados subdivididos."""
    pts = [Vector(c[:2]) for c in corners]
    out = []
    for i, p in enumerate(pts):
        a, b = (pts[i-1]-p), (pts[(i+1) % len(pts)]-p)
        la, lb = a.length, b.length
        a, b = a/la, b/lb
        half = a.angle(b)/2
        r = corners[i][2]
        cut = min(r/np.tan(half), la*.48, lb*.48) if half < pi/2-.01 else 0
        if cut < 1e-5:
            out.append([p])
            continue
        r = cut*np.tan(half)
        center = p+(a+b).normalized()*(r/sin(half))
        start, end = p+a*cut-center, p+b*cut-center
        sweep = start.angle_signed(end)
        n = max(3, int(abs(sweep)/.16))
        arc = []
        for t in steps(n):
            c, s = cos(-sweep*t), sin(-sweep*t)
            arc.append(center+Vector((c*start.x-s*start.y, s*start.x+c*start.y)))
        out.append(arc)
    line = []
    for i, arc in enumerate(out):
        line.extend(arc)
        a, b = arc[-1], out[(i+1) % len(out)][0]
        n = int((b-a).length/step)
        line.extend(a.lerp(b, k/(n+1)) for k in range(1, n+1))
    area = sum(p.x*q.y-q.x*p.y for p, q in zip(line, line[1:]+line[:1]))
    return line if area > 0 else line[::-1]


def contour(*runs, step=.022, mirror=False):
    """Contorno cerrado de curvas. Cada tramo es (puntos, acuerdo final)."""
    lines = [path(points, 24) if len(points) > 2 else [Vector(p) for p in points] for points, _ in runs]

    def walk(line, cut):
        """Punto a una distancia del inicio y resto del tramo."""
        for i, (a, b) in enumerate(zip(line, line[1:])):
            d = (b-a).length
            if d > cut:
                return [a.lerp(b, cut/d), *line[i+1:]]
            cut -= d
        raise ValueError('Acuerdo mayor que el tramo')

    corners = []
    for i, (_, cut) in enumerate(runs):
        j = (i+1) % len(runs)
        tip = lines[j][0].copy()
        if cut:
            lines[i] = walk(lines[i][::-1], cut)[::-1]
            lines[j] = walk(lines[j], cut)
        corners.append((lines[i][-1], tip, cut))
    out = []
    for i, line in enumerate(lines):
        out += line
        a, tip, cut = corners[i]
        b = lines[(i+1) % len(lines)][0]
        out += [a*(1-t)**2+tip*2*t*(1-t)+b*t*t for t in steps(8)[1:-1]] if cut else []
    # Paso uniforme en los tramos largos. Conservar los acuerdos.
    line = [out[0]]
    for p in out[1:]:
        if (p-line[-1]).length > .0025:
            line.append(p)
    if (line[0]-line[-1]).length < .0025:
        line.pop()
    dense = []
    for a, b in zip(line, line[1:]+line[:1]):
        n = int((b-a).length/step)
        dense += [a.lerp(b, k/(n+1)) for k in range(n+1)]
    area = sum(p.x*q.y-q.x*p.y for p, q in zip(dense, dense[1:]+dense[:1]))
    dense = dense if area > 0 else dense[::-1]
    if not mirror:
        return dense
    # Media vuelta +X y su reflejo exacto, compartiendo los puntos del eje.
    half = []
    for p, q in zip(dense, dense[1:]+dense[:1]):
        if p.x > .003:
            half.append(p)
        if (p.x > .003) != (q.x > .003) and p.x != q.x:
            half.append(p.lerp(q, p.x/(p.x-q.x)) if p.x*q.x <= 0 else (p if abs(p.x) < abs(q.x) else q))
    start = min(range(len(half)), key=lambda i: (abs(half[i].x) > .003, half[i].y))
    half = half[start:]+half[:start]
    axis = [Vector((0, half[0].y)), Vector((0, half[-1].y))]
    half = half[1:-1]
    return [axis[0], *half, axis[1], *[Vector((-p.x, p.y)) for p in half[::-1]]]


def refine(skin, frame, line, step=.016):
    """Dividir los lados que la piel alarga al girar hacia el costado."""
    out = []
    for p, q in zip(line, line[1:]+line[:1]):
        n = max(1, round((skin.at(frame, *q)[0]-skin.at(frame, *p)[0]).length/step))
        out += [p.lerp(q, k/n) for k in range(n)]
    return out


def grow(line, distance):
    """Desplazar un contorno antihorario hacia fuera."""
    if not distance:
        return line
    out = []
    for i, p in enumerate(line):
        a = (p-line[i-1]).normalized()
        b = (line[(i+1) % len(line)]-p).normalized()
        n = Vector((a.y+b.y, -a.x-b.x))
        out.append(p+n*(2*distance/max(n.length_squared, 1.2)))
    return out


def fill(line, step):
    """Triangulación con puntos interiores en rejilla."""
    n = len(line)
    pts = np.array([p[:] for p in line])
    lo, hi = pts.min(0), pts.max(0)
    inner = []
    nxt = np.roll(pts, -1, 0)
    # Rejilla centrada para que las piezas del eje resulten simétricas.
    grid = [(a+b)/2+step*(np.arange(k)-(k-1)/2) for a, b in zip(lo, hi) for k in [max(1, int((b-a)/step))]]
    for u in grid[0]:
        for v in grid[1]:
            cross = ((pts[:, 1] > v) != (nxt[:, 1] > v))
            with np.errstate(divide='ignore', invalid='ignore'):
                x = (nxt[:, 0]-pts[:, 0])*(v-pts[:, 1])/(nxt[:, 1]-pts[:, 1])+pts[:, 0]
            if not (np.sum(cross & (u < x)) % 2):
                continue
            d = nxt-pts
            t = np.clip(((u-pts[:, 0])*d[:, 0]+(v-pts[:, 1])*d[:, 1])/(d**2).sum(1), 0, 1)
            if np.hypot(pts[:, 0]+t*d[:, 0]-u, pts[:, 1]+t*d[:, 1]-v).min() > step*.45:
                inner.append(Vector((u, v)))
    verts = list(line)+inner
    result = delaunay_2d_cdt(verts, [], [list(range(n))], 1, 1e-7)
    if len(result[0]) != len(verts):
        raise ValueError('Contorno cruzado')
    faces = []
    for f in result[2]:
        a, b, c = (result[0][i] for i in f)
        faces.append(tuple(f) if (b-a).cross(c-a) > 0 else tuple(f[::-1]))
    return inner, faces


def balance(ob):
    """El canto de 1,5 mm no debe arrastrar el sombreado de la cara."""
    for face in ob.data.polygons:
        face.use_smooth = True
    ob.data.set_sharp_from_angle(angle=.6)
    mod = ob.modifiers.new('face_balance', 'WEIGHTED_NORMAL')
    mod.keep_sharp = True


def solid(skin, name, parent, frame, line, rings, tone, *, step=.03, group='automobile', flat=None, back=None):
    """Sólido cerrado entre desplazamientos. rings = (contorno, altura) de dentro a fuera.

    back es el paso de la cara oculta. Sin él, ambas caras comparten malla.

    flat fija la dirección de profundidad para huecos hondos.
    """
    inner, faces = fill(line, step)
    hidden, reverse = fill(line, back) if back else (inner, faces)
    n = len(line)
    out, _, _ = FRAMES[frame]
    handed = FRAMES[frame][1].cross(FRAMES[frame][2]).dot(out) > 0

    def lift(points, height):
        rows, normals = [], []
        for p in points:
            hit, normal = skin.at(frame, *p)
            rows.append(hit+(out if flat and height < 0 else normal)*height)
            normals.append(normal)
        return rows, normals

    vertices, normals = [], []
    for s, height in rings:
        a, b = lift(grow(line, s), height)
        vertices += a
        normals += b
    base = len(vertices)
    low, nl = lift(hidden, rings[0][1])
    high, nh = lift(inner, rings[-1][1])
    vertices += low+high
    normals += nl+nh
    result = []
    last = (len(rings)-1)*n
    for f in faces:
        result.append(tuple(last+i if i < n else base+len(hidden)+i-n for i in f))
    for f in reverse:
        result.append(tuple(i if i < n else base+i-n for i in f[::-1]))
    for j in range(len(rings)-1):
        for i in range(n):
            k = (i+1) % n
            result.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    if not handed:
        result = [f[::-1] for f in result]
    ob = mesh(name, parent, vertices, result, tone, group=group)
    balance(ob)
    return ob


def pocket(skin, name, frame, line, depth, *, fillet=.004, step=.03, flat=False):
    """Negativo con entrada redondeada."""
    rings = [(0, -depth), (0, -fillet*1.6)]
    # La boca cruza la chapa con ángulo franco. Un cruce tangente deja motas.
    for t in steps(4):
        a = t*pi/3
        rings.append((fillet*(1-cos(a))*1.2, .0004-(fillet+.0004)*(1-sin(a)/sin(pi/3))))
    rings.append((fillet*.6+.005, .009))
    if flat:
        rings = [r for r in rings if r[1] != -fillet*1.6]
    return cutter(solid(skin, 'cut_'+name, None, frame, line, rings, .1, step=step,
                        group='render_helpers', flat=flat))


def cutter(ob):
    ob.hide_render = True
    ob.display_type = 'WIRE'
    ob.hide_set(True)
    return ob


def panes(objects):
    """Paños de vidrio. Cada costado forma una sola superficie bajo los montantes."""
    groups = {'windshield': ('glass_windshield',), 'rear': ('glass_rear',)}
    for side in ('left', 'right'):
        groups['side_'+side] = tuple(f'glass_{k}_{side}' for k in ('front_side', 'rear_side', 'quarter'))
    return {key: [objects[name] for name in names] for key, names in groups.items()}


def outward(name):
    """Eje y sentido exterior de un vidrio."""
    side = name.endswith(('_left', '_right'))
    return (0, (1, 2), -1 if name.endswith('_right') else 1) if side else (2, (0, 1), 1)


def fair(parts):
    """Sombrear un paño con una superficie cúbica ajustada. No mueve vértices.

    El vidrio copia la piel y hereda la curva de los montantes. Con esas normales
    el reflejo sale ondulado y dentado. Devuelve cuánto se aparta la malla.
    """
    bpy.context.view_layer.update()
    powers = [(i, j) for i in range(4) for j in range(4-i)]
    depth, across, sign = outward(parts[0].name)
    points = np.array([ob.matrix_world @ ob.data.vertices[i].co for ob in parts
                       for i in sorted({i for f in ob.data.polygons if f.normal[depth]*sign > .3 for i in f.vertices})])
    middle, scale = points.mean(0), np.ptp(points, 0).max()/2
    flat = (points-middle)/scale
    base = np.stack([flat[:, across[0]]**i*flat[:, across[1]]**j for i, j in powers], 1)
    fit = np.linalg.lstsq(base, flat[:, depth], rcond=None)[0]
    gap = np.abs(base @ fit-flat[:, depth])*scale*1000

    def normal(point):
        u, v = ((point[k]-middle[k])/scale for k in across)
        value = Vector((0, 0, 0))
        value[depth] = 1
        value[across[0]] = -sum(c*i*u**(i-1)*v**j for c, (i, j) in zip(fit, powers) if i)
        value[across[1]] = -sum(c*j*u**i*v**(j-1) for c, (i, j) in zip(fit, powers) if j)
        return value.normalized()*sign

    turns = []
    for ob in parts:
        data = ob.data
        for mod in [m for m in ob.modifiers if m.type == 'WEIGHTED_NORMAL']:
            ob.modifiers.remove(mod)
        data.set_sharp_from_angle(angle=.6)
        normals = [n.vector.copy() for n in data.corner_normals]
        for face in data.polygons:
            target = normal(ob.matrix_world @ face.center)
            if face.normal.dot(target) < .85:
                continue
            turns.append((degrees(face.normal.angle(target)), face.area))
            for i in face.loop_indices:
                normals[i] = normal(ob.matrix_world @ data.vertices[data.loops[i].vertex_index].co)
        data.normals_split_custom_set(normals)
    turns.sort()
    area = np.cumsum([a for _, a in turns])
    report = dict(meshGapMm=dict(max=round(float(gap.max()), 2), p95=round(float(np.percentile(gap, 95)), 2)),
                  facetTurnDegP95=round(turns[int(np.searchsorted(area, area[-1]*.95))][0], 2))
    for ob in parts:
        ob['glassFit'] = json.dumps(report)
    return report


def inlay(skin, name, parent, frame, line, low, high, tone, *, gap=0, edge=.0015, step=.03):
    """Pieza que sigue la piel entre dos alturas, con canto matado."""
    rings = [(-gap-edge, low), (-gap, low+edge), (-gap, high-edge),
             (-gap-edge*.3, high-edge*.3), (-gap-edge, high)]
    return solid(skin, name, parent, frame, line, rings, tone, step=step, back=max(.10, 3*step))


def frame_ring(skin, name, parent, frame, line, width, low, high, tone):
    """Marco cerrado y enrasado. Deja libre el interior del vidrio."""
    out = FRAMES[frame][0]
    handed = FRAMES[frame][1].cross(FRAMES[frame][2]).dot(out) > 0
    rows = []
    for s, height in [(-.0008, low), (-.0008, high-.001), (-.0018, high), (-width+.001, high),
                      (-width, high-.001), (-width, low)]:
        rows.append([hit+normal*height for hit, normal in (skin.at(frame, *q) for q in grow(line, s))])
    n, m = len(line), len(rows)
    faces = []
    for j in range(m):
        k = (j+1) % m
        for i in range(n):
            q = (i+1) % n
            faces.append((j*n+i, j*n+q, k*n+q, k*n+i))
    ob = mesh(name, parent, [p for r in rows for p in r], faces if handed else [f[::-1] for f in faces], tone)
    balance(ob)
    return ob


def path(points, count):
    """Curva de Catmull-Rom centrípeta sencilla por puntos dados."""
    pts = [Vector(p) for p in points]
    pts = [pts[0]*2-pts[1], *pts, pts[-1]*2-pts[-2]]
    out = []
    for i in range(1, len(pts)-2):
        a, b, c, d = pts[i-1:i+3]
        for t in steps(count)[:-1]:
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out+[pts[-2]]


def groove(skin, name, frame, points, *, width=.0042, depth=.011, count=14):
    """Junta de apertura abierta en la chapa."""
    rows = []
    hits = [skin.at(frame, *p) for p in path(points, count)]
    for i, (hit, normal) in enumerate(hits):
        a, b = hits[max(0, i-1)][0], hits[min(len(hits)-1, i+1)][0]
        side = (b-a).cross(normal).normalized()*width/2
        rows.append([hit+side*k+normal*z for k, z in
                     [(1, -depth), (1, -.0012), (1.9, .0006), (2.6, .008),
                      (-2.6, .008), (-1.9, .0006), (-1, -.0012), (-1, -depth)]])
    n = len(rows[0])
    faces = [tuple(range(n)), tuple(range((len(rows)-1)*n, len(rows)*n))[::-1]]
    for j in range(len(rows)-1):
        faces += [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for i in range(n)]
    return cutter(mesh('cut_'+name, None, [p for r in rows for p in r], faces, .1, group='render_helpers'))


def ribbon(skin, name, parent, frame, points, width, profile, tone, *, extend=0, step=.008, group='automobile'):
    """Banda de esquinas vivas apoyada en la piel en todo su ancho.

    points es la directriz (u, v) del plano de la vista. profile es la sección
    cerrada (fracción del semiancho, altura); cada punto consulta la piel por
    separado, así que la cara copia curvatura e inclinación.
    """
    pts = [Vector(q) for q in points]
    ways = [(b-a).normalized() for a, b in zip(pts, pts[1:])]
    pts[0], pts[-1] = pts[0]-ways[0]*extend, pts[-1]+ways[-1]*extend
    stations = []
    for i, p in enumerate(pts):
        a, b = ways[max(0, i-1)], ways[min(len(ways)-1, i)]
        middle = (a+b).normalized()
        across = Vector((-middle.y, middle.x))/middle.dot(a)
        stations.append((p, across))
    rows = []
    for (p, a), (q, b) in zip(stations, stations[1:]):
        n = max(1, round((skin.at(frame, *q)[0]-skin.at(frame, *p)[0]).length/step))
        rows += [(p.lerp(q, k/n), a.lerp(b, k/n)) for k in range(n)]
    rows.append(stations[-1])
    rings = []
    for p, across in rows:
        ring = []
        for k, height in profile:
            hit, normal = skin.at(frame, *(p+across*k*width/2))
            ring.append(hit+normal*height)
        rings.append(ring)
    ob = loft(name, parent, rings, tone, group=group)
    balance(ob)
    return ob


def carve(ob, cutters):
    """Vaciado incorporado a la malla, para poder reflejarla después."""
    # El reparto de normales se vuelve a crear sobre la malla ya vaciada.
    ob.modifiers.clear()
    subtract(ob, cutters)
    bpy.context.view_layer.update()
    data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    # Motas sin área que deja la intersección (10 µm).
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=.00001)
    bm.to_mesh(data)
    bm.free()
    old, ob.data = ob.data, data
    ob.modifiers.clear()
    data.name = old.name
    bpy.data.meshes.remove(old)
    for cut in cutters:
        bpy.data.meshes.remove(cut.data)
    return ob


def drape(ob, skin, sign=1):
    """Sombrear la cara vista con la normal de la piel, no con los triángulos.

    El vaciado deja triángulos finos junto al canal. Los cantos conservan la
    normal propia. sign = -1 para la pieza reflejada.
    """
    data = ob.data
    for face in data.polygons:
        face.use_smooth = True
    data.set_sharp_from_angle(angle=.6)
    normals = [q.vector.copy() for q in data.corner_normals]
    for face in data.polygons:
        for i in face.loop_indices:
            co = data.vertices[data.loops[i].vertex_index].co
            hit, _, index, _ = skin.tree.find_nearest((sign*co.x, co.y, co.z))
            normal = skin.smooth(hit, index)
            normal.x *= sign
            if normal.dot(face.normal) > .95:
                normals[i] = normal
    data.normals_split_custom_set(normals)


def subtract(panel, cutters):
    for cut in cutters:
        mod = panel.modifiers.new(cut.name, 'BOOLEAN')
        mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'MANIFOLD', cut
