"""Secciones artísticas D.1. La batalla mueve los recortes locales, nunca la cabina."""
from math import cos, sin, pi, hypot
from geometry import steps, mix, ramp, loft, oval, box, link, mesh


def mirrored(half):
    return [(-x, y, z) for x, y, z in half[:0:-1]] + half


def perimeter(front, side, rear):
    return (mirrored(front) + side[1:-1] + mirrored(rear)[::-1]
            + [(-x, y, z) for x, y, z in side[-2:0:-1]])


def shell_grid(parent, rows):
    """Tapas en cuadriláteros para evitar vértices polares de valencia alta."""
    width, total = 48, len(rows[0])
    depth = total//2-width
    vertices = [point for row in rows for point in row]
    faces = []
    for offset in range(0, len(vertices)-total, total):
        for i in range(total):
            j = (i+1) % total
            faces.append((offset+i, offset+j, offset+j+total, offset+i+total))
    for offset in (0, len(vertices)-total):
        front = list(range(offset, offset+width+1))
        rear = [offset+total-depth-i for i in range(width+1)]
        prev = front
        for i in range(1, depth):
            row = [offset+total-i]
            a, b = vertices[row[0]], vertices[offset+width+i]
            for j in range(1, width):
                f, r = vertices[front[j]], vertices[rear[j]]
                t = i/depth
                u = (1+f[0]/vertices[front[-1]][0])/2
                row.append(len(vertices))
                vertices.append((mix(a[0], b[0], u), mix(f[1], r[1], t), mix(f[2], r[2], t)))
            row.append(offset+width+i)
            for j in range(width):
                faces.append((prev[j], prev[j+1], row[j+1], row[j]))
            prev = row
        for j in range(width):
            faces.append((prev[j], prev[j+1], rear[j+1], rear[j]))
    return mesh('body_shell', parent, vertices, faces, .5, sub=1)


def shell(groups, w, v, e, points):
    body = groups['body']
    trim = link('body_trim', parent=body)
    detail = link('body_details', parent=body)
    axles = [points[key+'LeftWheelCenter'][1] for key in ('front', 'rear')]
    r, arch, relief = v['wheelRadius'], v['wheelArchRadius'], w['fenderCrownRadius']
    width = w['bodyWidth']/2
    # Secciones horizontales: z, avance central, semiancho, retroceso trasero.
    # Sobrecarrera de 4 mm en la jaula para compensar el suavizado del extremo trasero.
    sections = [
        (.19, .07, .765, .19), (.205, .034, .807, .138), (.24, .036, .834, .092),
        (.26, .034, .842, .083), (.27, .033, .84, .079), (.31, .031, .842, .069),
        (.373, .025, .849, .043), (.4, .024, .851, .024), (.49, .002, .861, .002), (.53, .018, .866, -.004),
        (.59, .035, .87, .015), (.635, .055, .873, .03),
        (.658, .064, .875, .046), (.67, .091, .876, .059),
        (.695, .109, .878, .076), (.742, .117, .88, .111),
        (.78, .119, .882, .13)]
    rows = []
    for z, front, x, rear in sections:
        rows.append((z, z, z, -v['halfLength']+front, v['halfLength']-rear, x))
    # Capó con dos nervaduras, hombro tenso y transición al vierteaguas.
    rows.extend([
        (.79, .80, .81, points['hoodStart'][1], 1.948, .883),
        (.81, .823, .84, -1.946, 1.942, .883),
        (.86, .864, .89, -1.86, 1.937, .886),
        (.91, .904, .928, -1.75, 1.929, .89),
        (.946, .92, .96, -1.63, 1.925, .891),
        (.953, .927, .971, -1.59, 1.925, .892),
        (.965, .935, .98, -1.54, 1.923, .868),
        (.99, .958, 1., -1.388, 1.914, .855),
        (1.015, .99, 1.026, -1.20, 1.895, .817),
        (1.033, 1.018, 1.047, -1.04, 1.875, .786),
        (e['cowlHeight'], 1.032, 1.056, points['hoodEnd'][1], 1.85, .766)])
    rings = []
    for z, zs, zb, yf, yb, x in rows:
        upper = ramp(z, .79, 1.04)
        nose = mix(.315, .127, upper) + .245*ramp(z, .55, .72)*(1-upper)
        lamp = ramp(z, .625, .69)*ramp(z, .904, .805)
        tail = .235 - .055*ramp(zb, .75, .95)
        # Las esquinas giran hasta quedar tangentes a los flancos.
        def end(back):
            out = []
            for t in steps(24):
                a = t*pi/2
                u = sin(a)
                offset = (1-cos(a)) * (.82+.18*u*u)
                crown = (.052*ramp(u, .42, .65) - .052*ramp(u, .75, 1))
                if back:
                    out.append((x*u, yb-tail*offset-.072*ramp(zb, .82, .917)*ramp(zb, 1.056, .98)*ramp(u, .49, .84), zb-.012*u*u*upper))
                else:
                    out.append((x*u, yf+nose*offset+.089*lamp*ramp(u, .53, .84)*ramp(u, 1, .92),
                                mix(z, zs, u*u)+crown*ramp(z, .69, .85)*(1-upper)))
            return out

        front, rear = end(False), end(True)
        side = []
        for t in steps(81):
            y = mix(front[-1][1], rear[-1][1], t)
            height = mix(front[-1][2], rear[-1][2], t)
            strength = ramp(t, 0, .08)*ramp(t, 1, .9)
            door = ramp(y, -.87, -.38)*ramp(y, 1.17, .82)
            # El pliegue bajo asciende hacia la rueda posterior.
            ridge = .429+.058*y
            waist = ramp(z, .75, .94)*ramp(z, 1.03, .94)
            scallop = (.055*ramp(z, .24, ridge)*ramp(z, .81, ridge)
                       - .012*ramp(z, ridge-.02, ridge+.015)*ramp(z, .63, ridge))
            arc = hypot(min(abs(y-a) for a in axles), max(0, height-r))
            flare = ramp(arc, relief+.12, arch)
            sx = mix(x, width-.005, flare) - door*scallop*strength*(1-flare)
            side.append((sx, y, height+.031*waist*strength))
        rings.append(perimeter(front, side, rear))
    panel = shell_grid(body, rings)
    box('underbody', trim, (0, 0, w['groundClearance']+.05), (1.4, 1.59, .1), .16, bevel=.035)
    for index, axle in enumerate(axles):
        prefix = ('front', 'rear')[index]
        for sign, suffix in [(1, 'left'), (-1, 'right')]:
            # Un sólido por recorte, prolongado verticalmente bajo el eje.
            curve = [(-1, .115)] + [(-cos(pi*t), r+arch*sin(pi*t)) for t in steps(64)] + [(1, .115)]
            if sign > 0:
                cut = loft('cut_'+prefix+'_'+suffix, None, [
                    [(sign*x, axle+u*arch, z) for u, z in curve] for x in (.605, 1.05)],
                    .1, group='render_helpers')
                cut.hide_render = True
                cut.display_type = 'WIRE'
                cut.hide_set(True)
                mod = panel.modifiers.new(cut.name, 'BOOLEAN')
                mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'MANIFOLD', cut
            lip = []
            for u, z in [(-1, e['sillHeight']+.008)]+curve[1:-1]+[(1, e['sillHeight']+.008)]:
                lip.append([(sign*(width-depth), axle+u*rad, min(z, r)+max(z-r, 0)*rad/arch)
                            for rad, depth in [(arch, .029), (arch, .005), (arch+.005, 0),
                                               (relief-.003, .009), (relief, .014), (relief, .057)]])
            loft('fender_'+prefix+'_'+suffix, trim, lip, .35)
    # Replicar el recorte evaluado evita diagonales diferentes en los pasos.
    symmetry = panel.modifiers.new('shell_symmetry', 'MIRROR')
    symmetry.use_bisect_axis[0] = True
    symmetry.merge_threshold = .00001
    for sign, suffix in [(1, 'left'), (-1, 'right')]:
        start, stop = axles[0]+arch, axles[1]-arch
        loft('sill_'+suffix, trim, [[(sign*x, mix(start, stop, t), z+bump)
            for x, z in [(.78, .195), (.848, .19), (.857, .194), (.874, .214), (.875, .25), (.869, .255), (.79, .265)]]
            for t in steps(15) for bump in [.026*sin(t*pi)]], .26)
        pos = points[suffix+'Mirror']
        x, y, z = pos
        half = e['mirrorSpan']/2-x*sign
        loft('body_mirror_'+suffix, body, [[(x+sign*half*k*cos(t*2*pi), y+dy, z+dz+.057*k*sin(t*2*pi))
             for t in steps(32)[:-1]] for dy, k, dz in
             [(-.116, .14, -.014), (-.092, .6, -.006), (-.051, .89, 0),
              (.015, 1, .003), (.06, .96, .005), (.066, .84, .005)]], .4)
        loft('mirror_stem_'+suffix, detail, [[(sign*(x+.026*cos(t*2*pi)), -.73+.044*sin(t*2*pi), z)
             for t in steps(16)[:-1]] for x, z in [(.79, .954), (.852, 1.055)]], .17)
        for n, y in enumerate((.045, 1.02)):
            oval('handle_'+suffix+str(n), detail, (sign*.882, y, .879+.022*y), (.017, .103, .018), .31)
    _, tip, z = points['spoilerTip']
    loft('spoiler_provisional', detail, [[(x, tip-.09*u*u+dy, z-.014*u*u+dz)
         for dy, dz in [(-.29, .007), (-.26, .027), (-.015, .017), (0, 0), (-.02, -.021), (-.22, -.033)]]
         for t in steps(32) for u in [2*t-1] for x in [.605*u]], .42, bevel=.004)


def canopy(groups, d, points):
    guides = d['glassGuides']
    # z, límite delantero, trasero, ancho, esquina delantera, A, C y esquina trasera.
    stations = [
        (1.005, -1.01, 1.918, .787, .128, -.796, 1.32, .16),
        (1.032, -.975, 1.888, .776, .128, -.793, 1.319, .16),
        (1.05, -.947, 1.865, .768, .125, guides['frontSide']['minY'], guides['rearSide']['maxY'], .16),
        (1.075, -.91, 1.834, .76, .125, -.75, 1.301, .16),
        (1.14, -.806, 1.757, .735, .118, -.64, 1.26, .151),
        (1.24, -.635, 1.626, .696, .11, -.447, 1.187, .142),
        (1.322, -.47, 1.511, .658, .099, -.26, 1.113, .132),
        (1.365, -.365, 1.455, .635, .096, -.133, 1.066, .13),
        (1.387, -.302, 1.412, .62, .095, -.032, .984, .13),
        (1.4, -.248, 1.362, .609, .092, .057, .774, .125),
        (1.405, -.227, 1.322, .602, .09, .131, .54, .119),
        (1.42, points['windshieldTop'][1], 1.205, .58, .086, .136, .52, .118),
        (1.442, -.043, .946, .525, .073, .158, .496, .105),
        (1.455, .14, .657, .39, .053, .215, .457, .071),
        (points['roofPeak'][2], .313, .367, .073, .01, .325, .355, .01)]
    rings, windows = [], {'windshield': [], 'rear': [], 'front_side': [], 'rear_side': [], 'side_pillar_b': []}
    for i, (z, yf, yb, x, df, a, c, db) in enumerate(stations):
        def end(back):
            y, delta = (yb, -db) if back else (yf, df)
            return [(x*sin(t*pi/2), y+delta*(1-cos(t*pi/2)), z) for t in steps(24)]

        def flank(y, dz=0):
            return (x+.009*sin(pi*(y-yf-df)/(yb-db-yf-df)), y, z+dz)

        side = [flank(mix(yf+df, yb-db, t)) for t in steps(32)]
        rings.append(perimeter(end(False), side, end(True)))
        if i in range(2, 12):
            for back, name, key in [(False, 'windshield', 'windshield'), (True, 'rear', 'rearWindow')]:
                if back and z > 1.365:
                    continue
                guide = guides[key]
                span = mix(guide['bottomWidth'], guide['topWidth'], (z-1.05)/(.315 if back else .37))
                row = []
                for t in steps(32):
                    u = (2*t-1)*span/(2*x)
                    offset = 1-(1-u*u)**.5
                    y = yb-db*offset+.006 if back else yf+df*offset-.006
                    row.append((x*u, y, z))
                windows[name].append(row)
        if i in range(2, 11):
            b = guides['frontSide']['maxY']-.043*(1.405-z)/.355
            for name, lo, hi in [('front_side', a, b), ('rear_side', b+.08, c),
                                 ('side_pillar_b', b-.002, b+.082)]:
                row = []
                for t in steps(20):
                    y = mix(lo, hi, t)
                    xx, _, zz = flank(y)
                    dz = .02*(y+.79)*ramp(z, 1.19, 1.05)
                    row.append((xx+(.008 if name=='side_pillar_b' else .006)-dz*.35, y, zz+dz))
                windows[name].append(row)
    loft('cabin_pillars', groups['body'], rings)
    for name, grid in windows.items():
        lateral = 'side' in name
        for s in ([1, -1] if lateral else [1]):
            rows = []
            for line in grid:
                front = [(s*x, y, z) for x, y, z in line]
                rows.append(front + [(x-s*.019*lateral, y+(.02 if name=='windshield' else -.02)
                                      * (not lateral), z) for x, y, z in reversed(front)])
            suffix = ('_left' if s == 1 else '_right') if lateral else ''
            if name == 'side_pillar_b':
                loft(name+suffix, groups['body'], rows, .09)
            else:
                loft('glass_'+name+suffix, groups['glass'], rows, .112)
    oval('interior_dashboard', groups['interior'], points['dashboardCenter'], (.65, .22, .06), .17)


def fascia(groups, h, points):
    trim = groups['body']
    lights = groups['lighting']
    for s, suffix in [(1, 'left'), (-1, 'right')]:
        for rear in (False, True):
            path = (h['rearLight']['leftPath'] if rear else
                    [points[h['runningLight']['startPoint']], *h['runningLight']['leftPathAfterTip']])
            direction = -1 if rear else 1
            # La directriz v2 es la línea media de la cara expuesta.
            strip, lens = [], []
            for i, (x, y, z) in enumerate(path):
                strip.append([(s*x, y+direction*d, z+dz) for d, dz in
                              [(0, -.009), (0, 0), (0, .009), (.018, .008), (.018, -.008)]])
                low = (.897 if rear else .677) + ((.027 if rear else .045) if i == 3 else 0)
                high = (.995 if rear else .787) + ((.002 if rear else .049) if i == 3 else 0)
                lens.append([(s*(x+dx), y+direction*dy, zz) for dx, dy, zz in
                             [(0, .013, low), (.013 if i == 3 else 0, (.02 if rear else .034) if i == 3 else .013, high),
                              (-.045 if i == 3 else 0, .131, high-.023), (-.045 if i == 3 else 0, .131, low+.03)]])
            loft(('light_tail_' if rear else 'light_running_')+suffix, lights, strip, .76)
            loft(('tail_housing_' if rear else 'light_head_')+suffix, lights, lens, .045, bevel=.002)
        loft('air_channel_'+suffix, trim, [[(s*x, y+d, z+dz) for x, d, dz in
             [(lo, 0, 0), (hi, .034, 0), (hi, .117, .002), (lo, .117, .002)]]
             for z, lo, hi, y in [(.268, .749, .782, -1.908), (.299, .72, .78, -1.932),
                                  (.463, .642, .70, -1.987), (.49, .653, .682, -1.968)]],
             .106, bevel=.001)
    loft('nose_bridge', trim, [[(x, -1.989+.146*x*x+d, z) for d, z in
        [(0, .677), (.003, .788), (.124, .788), (.12, .677)]]
        for t in steps(20) for x in [(points['opticalAnchor'][0]-.001)*(2*t-1)]], .072, bevel=.002)
    for i in range(3):
        z, half = .278+.054*i, .565-.055*i
        loft('intake_vane_'+str(i), trim, [[(x, -2.089+.153*x*x+dy, z+dz)
            for dy, dz in [(0, 0), (0, .007), (.046, .007), (.046, 0)]]
            for t in steps(20) for x in [(2*t-1)*half]], .205, bevel=.001)
    for name, tone, levels in [
        ('lower_intake', .051, [(.246, .641, -2.076), (.268, .613, -2.082),
                               (.414, .445, -2.09), (.43, .406, -2.089)]),
        ('front_splitter', .16, [(.18, .68, -2.023), (.213, .784, -2.08), (.249, .79, -2.079)]),
        ('rear_valance', .22, [(.215, .688, 2.018), (.254, .756, 2.036), (.313, .765, 2.052), (.36, .677, 2.06)])]:
        rings = []
        for z, half, y in levels:
            sign = 1 if y > 0 else -1
            face = []
            for t in steps(28):
                u = 2*t-1
                x = u*half
                setback = {'lower_intake': .15*x*x, 'front_splitter': .135*u*u,
                           'rear_valance': .115*x*x+.24*x**4}
                face.append((x, y-sign*setback[name], z))
            rings.append(face+[(x, yy-sign*.12, z) for x, yy, z in face[::-1]])
        loft(name, trim, rings, tone, bevel=.006)


def parting_lines(groups, d):
    """Testigos de apertura sobre la piel evaluada. Aún no son paneles separados."""
    import bpy
    from mathutils import Vector

    data = d['glassGuides']
    shell = bpy.data.objects['body_shell']
    cabin = bpy.data.objects['cabin_pillars']
    graph = bpy.context.evaluated_depsgraph_get()
    curves = {
        'front': [(data['frontSide']['minY'], 1.05), (-.845, .91), (-.83, .55), (-.765, .265)],
        'middle': [(data['frontSide']['maxY'], 1.07), (.251, .89), (.212, .61), (.222, .28)],
        'rear': [(data['rearSide']['maxY'], 1.09), (1.417, .86), (.895, .544), (.949, .43)],
    }
    for name, control in curves.items():
        line = []
        for t in steps(88):
            basis = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
            y, z = [sum(b*f for b, f in zip(basis, coords)) for coords in zip(*control)]
            if name == 'rear':
                # El retorno se cierra antes del relieve de ambas batallas.
                z -= .155*t**5
                y -= .118*t**6
            hits = [ob.ray_cast(Vector((1.2, y, z)), Vector((-1, 0, 0)), depsgraph=graph)
                    for ob in (shell, cabin)]
            x = max(point.x for hit, point, _, _ in hits if hit)
            line.append((x, y, z))
        for s, suffix in [(1, 'left'), (-1, 'right')]:
            loft('seam_'+name+'_'+suffix, groups['body'], [
                [(s*(x+.0012+dx), y+dy, z) for dx, dy in
                 [(-.005, -.0023), (.001, -.0023), (.001, .0023), (-.005, .0023)]]
                for x, y, z in line], .118)
