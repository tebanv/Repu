"""Pruebas estructurales sobre la malla final y sobre las secciones del recorte."""
from math import cos, pi, sin
import bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def connected(bm):
    """Una segunda isla puede ser estanca y tener todas sus normales correctas."""
    bm.verts.ensure_lookup_table()
    pending = [bm.verts[0]]
    seen = set(pending)
    while pending:
        vertex = pending.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor not in seen:
                seen.add(neighbor)
                pending.append(neighbor)
    ensure(len(seen) == len(bm.verts), 'Volumen desconectado de body_shell')


def negative_mesh_tests(source):
    """Regresiones en copias. El sólido añadido es válido y cerrado por sí solo."""
    trials = []
    copy = source.copy()
    try:
        bmesh.ops.create_cube(copy, size=.035, matrix=Matrix.Translation((.89, 1.83, .217)))
        ensure(all(e.is_manifold for e in copy.edges), 'El testigo debe ser estanco')
        try:
            connected(copy)
        except ValueError:
            trials.append('detachedSolid')
    finally:
        copy.free()
    copy = source.copy()
    try:
        copy.faces.ensure_lookup_table()
        bmesh.ops.duplicate(copy, geom=[copy.faces[0]])
        try:
            unique_surfaces(copy)
        except ValueError:
            trials.append('duplicateSkin')
    finally:
        copy.free()
    ensure(len(trials) == 2, 'Fallo de controles negativos de malla')
    return trials


def topology(bm):
    connected(bm)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    for a, b in tree.overlap(tree):
        if a < b:
            f, g = bm.faces[a], bm.faces[b]
            ensure(not set(f.verts).isdisjoint(g.verts), f'Cruce de caras no vecinas {a}, {b}')
    unique_surfaces(bm)


def unique_surfaces(bm):
    # Dos caras con índices distintos también pueden ser la misma superficie.
    keys = {tuple(sorted(tuple(round(x, 6) for x in v.co) for v in f.verts)) for f in bm.faces}
    ensure(len(keys) == len(bm.faces), 'Superficies duplicadas en coordenadas')


def attached(gap_mm, coincident):
    ensure(gap_mm <= .2, f'Terminación separada {gap_mm:.3f} mm')
    ensure(not coincident, 'Doble piel en el retorno')


def regression(baseline):
    """Controles negativos con observaciones de v010, sin modificar el maestro."""
    detected = []
    for key, row in baseline.items():
        nearest = [section['nearestEdgeMm'] for section in row['sections']]
        trials = [('overlap', 0, len(row['coincidentCenters']))]
        if key.startswith('rear'):
            trials.append(('suspended', max(nearest), 0))
        for label, gap, count in trials:
            try:
                attached(gap, count)
            except ValueError:
                detected.append(key+'_'+label)
            else:
                raise ValueError('No se detectó '+key+' '+label)
    ensure(len(detected) == 6, 'Faltan testigos de v010')
    return detected


def valance(shell, trim):
    """Barrido trasero. Excluir el bisel y exigir apoyo por la cara oculta."""
    projection = []
    for side in (-1, 1):
        for i in range(26):
            for j in range(24):
                x, z = side*(.635+.005*j), .222+.005*i
                # Interiores del remate, al menos 10 mm hacia dentro del canto.
                if trim.ray_cast((x+side*.010, 2.2, z), (0, -1, 0))[0] is None:
                    continue
                front = trim.ray_cast((x, 2.2, z), (0, -1, 0))[0]
                back = trim.ray_cast((x, 1.8, z), (0, 1, 0))[0]
                body = shell.ray_cast((x, 2.2, z), (0, -1, 0))[0]
                ensure(all(v is not None for v in (front, back, body)), 'Remate sin apoyo')
                ensure(back.y+.002 < body.y < front.y-.002, f'Cruce o separación del remate {x}, {z}')
                projection.append(1000*(front.y-body.y))
    ensure(len(projection) > 700, 'Cobertura insuficiente del remate posterior')
    return dict(samples=len(projection), minProjectionMm=min(projection), maxProjectionMm=max(projection))


def survey(tree, key, center, opening, relief, width):
    x, y, z = center
    sign = 1 if x > 0 else -1
    radial, projection, depths, edges = [], [], [], []
    crown = None
    # Desfase angular respecto a los 96 segmentos del negativo. Se comprueban
    # también las ramas bajas con cortes horizontales y los giros inferiores.
    sections = [(-cos(pi*i/128), sin(pi*i/128), z) for i in range(129)]
    for direction in (-1, 1):
        sections += [(direction, 0, .205+.005*i) for i in range(24)]
    for i, (dy, dz, height) in enumerate(sections):
        def flank(radius):
            origin = (sign*1.1, y+radius*dy, height+radius*dz)
            point = tree.ray_cast(origin, (-sign, 0, 0), .50)[0]
            ensure(point is not None, f'Falta flanco {key} {i} {radius}')
            return sign*point.x

        edge = flank(opening+.009)
        shoulder = flank(relief)
        ensure(.69 < edge <= width+.0002, f'Borde fuera de sección {key} {i} {edge}')
        edges.append(edge)
        # En las cuatro entradas bajas se comprueba el empalme con la
        # superficie exterior hasta 80 mm desde el labio, a pasos de 4 mm.
        if height >= .23 and dz == 0:
            profile = [flank(opening+.009+.004*j) for j in range(19)]
            projection.extend(abs(a-b) for a, b in zip(profile, profile[1:]))
        # Desde dentro del hueco hasta la pared en tres profundidades.
        # El tramo exterior se adapta al estrechamiento del paragolpes.
        for depth in (.635, (edge+.635)/2, edge-.029):
            hit = tree.ray_cast((sign*depth, y, height), (0, dy, dz), opening+.03)
            ensure(hit[0] is not None, f'Retorno abierto {key} {i} {depth}')
            radial.append(abs(hit[3]-opening))
        back = flank(opening-.012)
        ensure(abs(back-.605) < .0002, f'Fondo sin cierre {key} {i}, X={back}')
        depths.append(edge-back)
        if i == 64:
            crown = edge-shoulder
            ensure(.002 < crown < .023, f'Relieve ausente o excesivo en {key}: {crown}')
        if i < 129:
            ensure(shoulder > .79, f'Relieve interrumpido {key} {i}')
    ensure(max(radial) < .0001, f'Desviación radial en {key}: {max(radial)}')
    ensure(min(depths) > .125, f'Profundidad insuficiente en {key}')
    jump = max(abs(a-b) for a, b in zip(edges[:128], edges[1:129]))
    ensure(jump < .009, f'Salto de perfil sobre arco en {key}: {jump}')
    ensure(max(projection) < .010, f'Salto de empalme en {key}: {max(projection)}')
    return dict(sectionCount=len(sections), radialSamples=len(radial),
                maxRadialErrorMm=max(radial)*1000, minimumReturnMm=min(depths)*1000,
                maxArcStepMm=jump*1000, maxJunctionStepMm=max(projection)*1000,
                crownRiseMm=crown*1000, bottomXmm=[edges[129]*1000, edges[153]*1000])
