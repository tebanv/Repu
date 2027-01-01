"""Volumen y herramienta de retorno de la aleta, integrados en la piel común."""
from math import cos, hypot, pi, sin
import bpy
import fender
import rear_fender
from geometry import loft, mix, steps


# Altura media del faldón oscuro al llegar a los pasos.
BAND = .247


def ease(value, start, end):
    """Quíntica con pendiente y segunda derivada nulas en las dos uniones."""
    t = min(1, max(0, (value-start)/(end-start)))
    return t**3*(10+t*(-15+6*t))


def sculpt(point, axles, radius, opening, shoulder, width, bulge=.022):
    x, y, z = point
    side = 1 if x > 0 else -1
    x = abs(x)
    rear = y > sum(axles)/2
    offset = (y-axles[int(rear)])*(1 if rear else -1)
    distance = hypot(offset, max(0, z-radius))
    # El estribo nace de las mismas secciones. Al llegar al paso pierde
    # progresivamente su resalte en lugar de terminar en una tapa.
    sill = ease(-offset, opening, shoulder+.08)*ease(z, .308, .248)
    x += bulge*sill*ease(z, .191, .243)
    # Transición larga. Con 12 cm quedaba un valle visible en los reflejos.
    reach = .230 if rear else .215
    if distance < shoulder+reach:
        outside = ease(offset, 0, opening)
        # El paragolpes trasero gira antes en planta. Recoger el borde al
        # descender para que el recorte gire con él, también bajo el eje.
        low = ease(z, .408 if rear else .37, .185)
        corner = .073 if rear else .034
        # Compensación de jaula por la subdivisión y el giro hacia el hueco.
        limit = width+.00163-low*(.028+corner*outside)
        limit -= .044*ease(z, .227, .184)
        # Banda de relieve de 55 mm. La sección se ensancha desde la puerta,
        # se tensa en el hombro y llega casi horizontal al retorno.
        crown = ease(distance, shoulder+.024, opening-.012)
        shoulder_x = mix(x, limit-.012, ease(distance, shoulder+reach, shoulder-.02))
        flare = mix(shoulder_x, limit, crown)
        # La cara inferior conserva su reparto para no plegarse sobre sí misma.
        influence = ease(x, .48, .756)*ease(z, .826, .745)*ease(z, .184, .222)
        x = mix(x, flare, influence)
    return (side*x, y, z)


def recesses(panel, axles, radius, opening):
    """Negativo continuo por eje. Pared, redondeo y piel comparten aristas."""
    graph = bpy.context.evaluated_depsgraph_get()
    surface = panel.evaluated_get(graph)
    cutters = []
    for label, axle in zip(('front', 'rear'), axles):
        profile = []
        angles = [(-cos(pi*t), sin(pi*t), radius) for t in steps(96)]
        lower = [(1, 0, z) for z in (.30, .27, .245, .225, .212, .204, .198, .115)]
        for dy, dz, base in [(-1, 0, z) for _, _, z in reversed(lower)] + angles + lower:
            y, z = axle+opening*dy, base+opening*dz
            # Prolongar la herramienta fuera de la chapa en la cara inferior.
            hit, point, _, _ = surface.ray_cast((1.2, y, max(.202, z)), (-1, 0, 0))
            if not hit or point.x < .65:
                raise ValueError(f'Sección sin apoyo en {label} {y}, {z}')
            fillet = .003+.003*ease(base, .204, .27)
            end = opening+fillet
            # Adaptar el punto de tangencia a la piel en el radio de salida,
            # distinto del de la garganta en los cuartos que se estrechan.
            _, tip, _, _ = surface.ray_cast((1.2, axle+end*dy, max(.20, base+end*dz)), (-1, 0, 0))
            _, guide, _, _ = surface.ray_cast((1.2, axle+(end+.009)*dy,
                                             max(.20, base+(end+.009)*dz)), (-1, 0, 0))
            if min(tip.x, guide.x) < .65:
                raise ValueError('Falta guía exterior '+label)
            profile.append((tip.x, dy, dz, base, fillet, guide.x))
        rows = []
        for fraction in steps(6):
            a = fraction*pi/2
            ring = []
            for x, dy, dz, base, fillet, _ in profile:
                seat = (rear_fender if label == 'rear' else fender).seat(label, base+opening*dz)
                # Cuarto de círculo de 6 mm. Menor vuelo junto al bajo.
                r = opening+fillet*(1-cos(a))
                ring.append((x-seat-fillet*(1-sin(a)), axle+r*dy, base+r*dz))
            rows.append(ring)
        rows.insert(0, [(.605, y, z) for _, y, z in rows[0]])
        # Salida casi tangente. Evitar que el cierre lateral del negativo
        # vuelva a cortar la piel con un ángulo grande.
        rows.append([(guide+.00125, axle+(opening+fillet+.009)*dy,
                      base+(opening+fillet+.009)*dz)
                     for _, dy, dz, base, fillet, guide in profile])
        rows.append([(1.04, axle+(opening+.042)*dy, base+(opening+.042)*dz)
                     for _, dy, dz, base, _, _ in profile])
        cutters.append((label, rows))
    for label, rows in cutters:
        cut = loft('cut_'+label+'_left', None, rows, .1, group='render_helpers')
        # El labio conserva el tono del panel que corta. El hueco es oscuro.
        cut.data.materials.append(cut.data.materials[0])
        for face in cut.data.polygons:
            depth = min(cut.data.vertices[i].co.x for i in face.vertices)
            face.material_index = int(depth < .61 or face.center.z < BAND)
        cut.hide_render = True
        cut.display_type = 'WIRE'
        cut.hide_set(True)
        mod = panel.modifiers.new(cut.name, 'BOOLEAN')
        mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'MANIFOLD', cut


def finish(panel):
    """Cierre común tras todos los negativos."""
    # Unir microaristas producidas al intersectar dos teselaciones (20 µm).
    weld = panel.modifiers.new('intersection_weld', 'WELD')
    weld.merge_threshold = .00002
    symmetry = panel.modifiers.new('shell_symmetry', 'MIRROR')
    symmetry.use_bisect_axis[0] = True
    symmetry.merge_threshold = .00001
