"""Primitivas de autoría. Todas las coordenadas locales están en metros."""
from math import cos, sin, tau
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


def mesh(name, parent, vertices, faces, tone, bevel=0, sub=0, group='automobile'):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    ob = link(name, data, parent, group=group)
    ob['provisional'] = True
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
    data.materials.append(material)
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
                return loft(name+'_'+part, wheel, [
                    [(sign*x, r*sin(i*tau/96), r*cos(i*tau/96)) for x, r in profile]
                    for i in range(96)], tone, cycle=True)

            shoulder = [(0, radius), (.053, radius), (.078, radius-.003),
                        (.09, radius-.01), (.1, radius-.024), (half, radius-.05),
                        (half-.002, rim+.018), (half-.009, rim+.002), (.09, rim-.003)]
            turn('tire', shoulder + [(-x, r) for x, r in shoulder[:0:-1]], .072)
            turn('rim', [(-.085, rim), (.096, rim), (.101, rim-.003),
                         (.101, rim-.01), (.096, rim-.015), (-.085, rim-.015)], .39)
            turn('barrel', [(-.08, rim-.015), (.03, rim-.015), (.035, .025), (-.08, .025)], .056)
            turn('hub', [(.024, .055), (.086, .055), (.096, .048), (.096, .002),
                         (.025, .002)], .31)
            for blade in range(5):
                rings = []
                for t in steps(10):
                    r = mix(.045, rim-.011, t)
                    a = tau*blade/5 + .83*t - .48*t*t
                    width = .38 - .112*sin(t*3.14)
                    rings.append([(sign*(.086+.012*t-.013*s*t-d), r*sin(a+s*width),
                                   r*cos(a+s*width)) for s, d in
                                  [(-1, 0), (.42, -.006), (1, 0), (1, .019), (-1, .019)]])
                loft(name+'_blade_'+str(blade+1), wheel, rings, .44, bevel=.001)
