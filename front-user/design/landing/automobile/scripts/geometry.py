"""Primitivas de autoría. Todas las coordenadas locales están en metros."""
from math import cos, pi, sin, tau
import bpy
import bmesh


def steps(n):
    return [i / n for i in range(n + 1)]


def mix(a, b, t):
    return a + (b - a) * t


def ramp(x, a, b):
    t = max(0, min(1, (x - a) / (b - a)))
    return t*t*(3-2*t)


def link(name, data=None, parent=None, pos=(0, 0, 0), group='automobile'):
    collection = bpy.data.collections.get(group)
    if not collection:
        collection = bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(collection)
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.parent = parent
    ob.location = pos
    if data is None:
        ob.empty_display_size = .05
    return ob


def clay(tone):
    """Material neutro compartido por tono."""
    material = bpy.data.materials.get('clay_' + str(tone))
    if not material:
        material = bpy.data.materials.new('clay_' + str(tone))
        material.diffuse_color = (tone, tone, tone, 1)
        material.roughness = .56
        if not material.node_tree:
            material.use_nodes = True
        surface = material.node_tree.nodes.get('Principled BSDF')
        surface.inputs['Base Color'].default_value = (tone, tone, tone, 1)
        surface.inputs['Roughness'].default_value = .52
    return material


def mesh(name, parent, vertices, faces, tone, bevel=0, sub=0, group='automobile'):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    # En piezas finas y curvas el cálculo anterior puede elegir la cara interior.
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    ob = link(name, data, parent, group=group)
    ob['provisional'] = True
    data.materials.append(clay(tone))
    for face in data.polygons:
        face.use_smooth = len(face.vertices) == 4 and not bevel
    if sub:
        ob.modifiers.new('surface', 'SUBSURF').levels = sub
        ob.modifiers[-1].render_levels = sub
    if bevel:
        mod = ob.modifiers.new('edge_radius', 'BEVEL')
        mod.width, mod.segments, mod.harden_normals = bevel, 3, True
        ob.modifiers.new('face_balance', 'WEIGHTED_NORMAL')
    return ob


def loft(name, parent, rows, tone=.5, *, cycle=False, **options):
    """Anillos cerrados consecutivos. cycle conecta el último con el primero."""
    n, m = len(rows[0]), len(rows)
    faces = []
    for j in range(m if cycle else m-1):
        a, b = j*n, ((j+1) % m)*n
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not cycle:
        faces.extend([tuple(reversed(range(n))), tuple(range((m-1)*n, m*n))])
    return mesh(name, parent, [v for row in rows for v in row], faces, tone, **options)


def oval(name, parent, center, radii, tone=.5, **options):
    x, y, z = center
    a, b, c = radii
    rows = []
    for t in steps(14):
        p = (t-.5)*3.06
        rows.append([(x+a*cos(p)*cos(i*tau/32), y+b*cos(p)*sin(i*tau/32),
                      z+c*sin(p)) for i in range(32)])
    return loft(name, parent, rows, tone, **options)


def box(name, parent, center, size, tone, **options):
    rows = [[tuple(x+s*d/2 for x, s, d in zip(center, (i, j, k), size))
             for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for k in (-1, 1)]
    return loft(name, parent, rows, tone, **options)


def section(radius, half, rim):
    """Media sección del neumático y su espejo. (x, radio, profundidad de taco)."""
    crown = lambda x: radius-(0 if x < .053 else .003*((x-.053)/.025)**2)
    deep = .0065
    line = [(0, radius, 0), (.0215, radius, 0), (.0225, radius-deep, 0), (.0295, radius-deep, 0), (.0305, radius, 0),
            (.0415, radius, 0), (.0425, radius, .0035), (.0585, crown(.0585), .0035), (.0595, crown(.0595), 0),
            (.0605, radius-deep, 0), (.0675, radius-deep-.001, 0), (.0685, crown(.0685), 0),
            (.0700, crown(.0700), 0), (.0710, crown(.0710), .0055), (.078, radius-.003, .0055),
            (.0845, radius-.0062, .0055), (.0900, radius-.0105, .0050), (.0955, radius-.0170, .0035),
            (.1000, radius-.0245, .0010), (.1020, radius-.0285, 0),
            (.1085, radius-.0400, 0), (half, radius-.0540, 0), (half-.0004, rim+.0330, 0), (half-.0028, rim+.0200, 0),
            (half-.0020, rim+.0165, 0), (half-.0022, rim+.0115, 0), (half-.0065, rim+.0060, 0),
            (half-.0110, rim+.0015, 0), (.090, rim-.003, 0)]
    return line+[(-x, r, n) for x, r, n in line[:0:-1]]


def tread(profile, pitches=64):
    """Anillos con tacos. La fila inicial de cada paso conserva el radio."""
    rows = []
    for i in range(pitches*4):
        k, step = i % 4, tau/pitches
        base = (i//4+(0, .80, .84, .96)[k])*step
        # Ranuras oblicuas en el hombro.
        rows.append([(x, r-(n if k > 1 else 0), base+.050*ramp(abs(x), .030, .100)) for x, r, n in profile])
    return rows


def bolt(name, parent, sign, angle, reach):
    """Tornillo hexagonal con arandela, asentado en el plato."""
    rings = []
    for x, r, hexagon in [(.056, .0125, 0), (.0625, .0125, 0), (.0640, .0110, 0), (.0640, .0083, 1),
                          (.0755, .0083, 1), (.0775, .0068, .6), (.0778, .0040, 0)]:
        ring = []
        for i in range(24):
            a = tau*i/24
            size = r*mix(1, 1/cos((a+pi/6) % (pi/3)-pi/6), hexagon)
            ring.append((sign*x, reach*sin(angle)+size*sin(a), reach*cos(angle)+size*cos(a)))
        rings.append(ring)
    loft(name, parent, rings, .20).data.set_sharp_from_angle(angle=.5)


def wheels(groups, points, w, v):
    radius, half, rim = v['wheelRadius'], w['tireWidth']/2, v['rimDiameter']/2
    for axle in ('front', 'rear'):
        for side, sign in [('Left', 1), ('Right', -1)]:
            key = axle + side + 'WheelCenter'
            name = 'wheel_' + axle + '_' + side.lower()
            pivot = link(name+'_pivot', None, groups['wheels'], points[key])
            wheel = link(name, None, pivot)
            wheel['hardpoint'] = key

            def turn(part, profile, tone):
                source = bpy.data.objects.get(name.replace('rear', 'front')+'_'+part)
                if source:
                    return link(name+'_'+part, source.data, wheel)
                rows = tread(profile) if part == 'tire' else [
                    [(x, r, i*tau/96) for x, r in profile] for i in range(96)]
                ob = loft(name+'_'+part, wheel, [[(sign*x, r*sin(a), r*cos(a)) for x, r, a in row]
                                                 for row in rows], tone, cycle=True)
                ob.data.set_sharp_from_angle(angle=.6)
                return ob

            turn('tire', section(radius, half, rim), .072)
            turn('rim', [(-.085, rim), (.096, rim), (.101, rim-.003),
                         (.101, rim-.01), (.096, rim-.015), (-.085, rim-.015)], .39)
            turn('barrel', [(-.08, rim-.015), (.03, rim-.015), (.035, .025), (-.08, .025)], .056)
            # Plato oscuro donde asientan los tornillos y tapa central.
            turn('hub', [(.024, .074), (.056, .074), (.060, .070), (.060, .002), (.024, .002)], .07)
            turn('cap', [(.050, .040), (.088, .040), (.0905, .0375), (.0905, .0345), (.0890, .0335),
                         (.0890, .0325), (.0925, .0305), (.0945, .020), (.0950, .0004), (.050, .0004)], .11)
            for i in range(5):
                bolt(f'{name}_bolt_{i+1}', wheel, sign, tau*(i+.5)/5+.035, .0565)
            for blade in range(5):
                # Pala direccional en dos planos: filo claro y panel hundido.
                for part, tone in (('blade', .44), ('insert', .07)):
                    rings = []
                    for t in steps(12):
                        r = mix(.045, rim-.0125, t)
                        a = tau*blade/5+.62*t-.30*t*t
                        reach = mix(.42, .315, t)
                        split = mix(.95, -.15, t**.8)
                        lo, hi = (-1, split) if part == 'blade' else (split-.04, 1)
                        drop = 0 if part == 'blade' else .0045
                        face = .080+.016*t-.012*sin(pi*t)-drop
                        ring = [(face-.004*max(0, s)**2, a+s*reach) for s in (mix(lo, hi, q) for q in steps(6))]
                        ring += [(face-.022, a+s*reach) for s in (hi, lo)]
                        rings.append([(sign*x, r*sin(b), r*cos(b)) for x, b in ring])
                    loft(f'{name}_{part}_{blade+1}', wheel, rings, tone).data.set_sharp_from_angle(angle=.6)
