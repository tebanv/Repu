"""Simulación de cámaras y áreas HTML. No estima oclusión ni mide tipografía."""
import argparse
from copy import deepcopy
from itertools import product
import json
import math
import sys

sys.dont_write_bytecode = True
import validate_geometry as geo

from validate_geometry import check, convert, cross, dot, near, vector


def unit(v):
    length = math.hypot(*v)
    check(length > 1e-9, 'Dirección de cámara degenerada')
    return tuple(x/length for x in v)


def subtract(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def box(points):
    x, y = zip(*points)
    return min(x), min(y), max(x), max(y)


def contains(outer, inner):
    return all(outer[i]-1e-7 <= inner[i] <= inner[i+2] <= outer[i+2]+1e-7 for i in (0, 1))


def overlaps(a, b):
    return all(a[i] < b[i+2] and a[i+2] > b[i] for i in (0, 1))


def samples(inputs, model):
    w, v, e, p = inputs
    # Envolventes prudentes por volumen. El morro se estrecha hacia el eje central.
    half = w['bodyWidth']/2
    body = [pt for key, pt in p.items() if not key.endswith('WheelCenter')]
    body.extend(product((-half, half), (-1.82, 1.98),
                        (w['groundClearance'], e['cowlHeight'])))
    body.extend(product((-.61, .61), (-v['halfLength'], v['halfLength']),
                        (w['groundClearance'], e['hoodLeadingEdgeHeight'])))
    body.extend(product((-.73, .73), (p['hoodEnd'][1], 1.86),
                        (e['cowlHeight'], w['overallHeight'])))
    body.extend(product((-e['mirrorSpan']/2, e['mirrorSpan']/2), (-.84, -.59), (1, 1.14)))
    groups = {'body': body}
    # Polígono circunscrito a cada cara del cilindro. Incluye contacto al suelo.
    n = 64
    radius = v['wheelRadius']/math.cos(math.pi/n)
    for key, (x, y, z) in p.items():
        if key.endswith('WheelCenter'):
            if key.startswith('rear'):
                y = model['rearAxleY']
            angles = [(2*i+1)*math.pi/n for i in range(n)]
            groups[key] = [(x+sign*w['tireWidth']/2, y+radius*math.sin(a), z+radius*math.cos(a))
                           for sign in (-1, 1) for a in angles]
    return groups


def optics(family, master):
    horizontal = family['sensorFit'] == 'HORIZONTAL'
    axis = 0 if horizontal else 1
    core = family['coreAspect']
    image = family['masterPixels'] if master else core
    sensor = family['coreSensorMm']
    scale = sensor/core[axis]*core[1-axis]/image[1-axis]
    width, height = [scale*x for x in image]
    shift = [x*sensor/(width, height)[axis] for x in family['coreShift']]
    focal = family['focalLengthMm']
    check(min(focal, width, height) > 0, 'Óptica inválida')
    fitted = (width, height)[axis]
    center = [.5-shift[0]*fitted/width, .5+shift[1]*fitted/height]
    fov = [math.degrees(2*math.atan(size/(2*focal))) for size in (width, height)]
    span = [math.degrees(math.atan(c*size/focal)+math.atan((1-c)*size/focal))
            for c, size in zip(center, (width, height))]
    check(all(0 < angle < 180 for angle in fov+span), 'Campo visual inválido')
    return dict(sensorMm=[width, height], shift=shift, principalUV=center,
                nominalFovDeg=fov, shiftedSpanDeg=span)


def projection(cam, family, data, mat, anchor):
    pos, target = cam['position'], cam['target']
    direction = subtract(target, pos)
    forward = unit(direction)
    right = unit(cross(forward, (0, 0, 1)))
    up = cross(right, forward)
    pitch = math.asin(forward[2])
    focal = family['focalLengthMm']
    check(pos[0] > 0 > pos[1] and pos[2] > target[2] and 0 < data['clipMeters'][0],
          'Pose de tres cuartos o plano cercano inválido')

    def project(point, frame):
        v = subtract(point, pos)
        depth = dot(v, forward)
        check(data['clipMeters'][0] < depth < data['clipMeters'][1], 'Punto fuera de profundidad')
        a, b = frame['principalUV']
        width, height = frame['sensorMm']
        return a+focal*dot(v, right)/(depth*width), b-focal*dot(v, up)/(depth*height)

    core, master = [optics(family, flag) for flag in (False, True)]
    for frame in (core, master):
        frame['anchorUV'] = project(anchor, frame)
        frame['horizonV'] = frame['principalUV'][1]+focal*math.tan(pitch)/frame['sensorMm'][1]
    for i in (0, 1):
        ratio = master['sensorMm'][i]/core['sensorMm'][i]
        check(ratio >= 1-1e-9, 'El maestro pierde parte del núcleo')
        near((master['anchorUV'][i]-.5)*ratio+.5, core['anchorUV'][i], 'Registro del núcleo')
    world = convert(mat, pos)
    aim = unit(subtract(convert(mat, target), world))
    side = unit(cross(aim, (0, 1, 0)))
    local = subtract(convert(mat, anchor), world)
    ray = subtract(anchor, pos)
    for a, b in zip((aim, side, cross(side, aim)), (forward, right, up)):
        near(dot(local, a), dot(ray, b), 'Cámara en glTF')
    metadata = dict(distanceMeters=math.hypot(*direction),
                    azimuthDeg=math.degrees(math.atan2(-forward[0], forward[1])),
                    pitchDeg=math.degrees(pitch), depthMeters=dot(ray, forward),
                    core=core, master=master)
    return metadata, lambda point: project(point, master)


def place(frame, family, groups, viewport, scene, layout):
    w, h = viewport
    iw, ih = family['masterPixels']
    scale = max(w/iw, h/ih)
    sw, sh = iw*scale, ih*scale
    stacked = family['pose'] == 'mobile'
    margin = max(layout['minMarginPx'], w*layout['marginRatio'])
    gap = max(layout['minGapPx'], min(layout['maxGapPx'], w*layout['gapRatio']))
    safe = (margin, layout['topPx'], w-margin, h-layout['bottomPx'])
    bounds = box(pt for group in groups.values() for pt in group)

    def position(delta, desired):
        return max(0, min(1, desired/delta)) if delta < -1e-7 else .5

    desired_x = (w-(bounds[0]+bounds[2])*sw)/2 if stacked else w*.94-bounds[2]*sw
    px = position(w-sw, desired_x)
    py = position(h-sh, min(h*.77, safe[3]-layout['reflectionPx'])-bounds[3]*sh) if stacked else .5

    def pixel(uv):
        return (w-sw)*px+sw*uv[0], (h-sh)*py+sh*uv[1]

    def rect(b):
        return (*pixel(b[:2]), *pixel(b[2:]))

    car = rect(bounds)
    wheels = {k: rect(box(pts)) for k, pts in groups.items() if k != 'body'}
    anchor = pixel(frame['master']['anchorUV'])
    initial = tuple(v*dim for v, dim in zip(family['initialArea'], (w, h, w, h)))
    available = (margin, safe[1], safe[2] if stacked else car[0]-gap,
                 car[1]-gap if stacked else safe[3])
    em, lines = layout['headlineEm'][scene]
    preferred = min(84, w*(.11 if stacked else .05))
    size = min(preferred, (available[2]-margin)/em,
               (available[3]-available[1])/(lines*layout['lineHeight']))
    width, height = size*em, size*lines*layout['lineHeight']
    x = margin if stacked else available[2]-width
    y = available[3]-height if stacked else (safe[1]+safe[3]-height)/2
    proposed = (initial[0], initial[1], initial[0]+preferred*em,
                initial[1]+preferred*lines*layout['lineHeight'])
    corrected = (x, y, x+width, y+height)
    alternative = (size < (22 if scene == '02' else 24) or not contains(safe, car)
                   or car[3]+layout['reflectionPx'] > safe[3]+1e-7 or not contains(safe, corrected)
                   or overlaps(corrected, car))
    return dict(viewport=viewport, objectPosition=[px, py], safePx=safe, silhouettePx=car,
                wheelBoundsPx=wheels, anchorPx=anchor, anchorUV=[anchor[0]/w, anchor[1]/h],
                horizonPx=pixel((0, frame['master']['horizonV']))[1],
                initialAreaPx=initial, initialOverlap=overlaps(initial, car), availablePx=available,
                proposedPx=proposed, proposedOverlap=overlaps(proposed, car), correctedPx=corrected,
                fontPx=size, gapPx=gap, effectiveOverlap=overlaps(corrected, car),
                alternativeRequired=alternative,
                status='pendingClayAndHtml')


def validate_row(row, layout):
    car, text = row['silhouettePx'], row['correctedPx']
    safe = row['safePx']
    check(contains(safe, car) and car[3]+layout['reflectionPx'] <= safe[3]+1e-7,
          f'Silueta o reflejo fuera de reserva {car} frente a {safe}')
    check(all(contains(car, wheel) for wheel in row['wheelBoundsPx'].values()), 'Recorte de rueda')
    check(all(0 <= value <= 1 for value in row['objectPosition']), 'Posición fuera de rango')
    check(contains(car, row['anchorPx']*2), 'Anclaje fuera del carro')
    check(contains(row['availablePx'], text), 'Texto fuera del área disponible')
    check(len(row['wheelBoundsPx']) == 4, 'Falta una rueda')
    for area, field in [('initialAreaPx', 'initialOverlap'), ('proposedPx', 'proposedOverlap'),
                        ('correctedPx', 'effectiveOverlap')]:
        check(row[field] == overlaps(row[area], car), 'Resultado contradictorio en '+field)
    check(not row['alternativeRequired'] and not row['effectiveOverlap'], 'Requiere flujo alternativo')
    check(contains(safe, text) and max(car[0]-text[2], car[1]-text[3]) >= row['gapPx']-1e-7,
          'Titular fuera de reserva o sin separación')


def run(data, inputs, mat, variants, stress=False):
    vector((data['pixelAspect'], data['rollDeg']), (1, 0), 'Convención de cámara')
    check(data['objectFit'] == 'cover' and data['anchorPoint'] == 'opticalAnchor', 'Contrato de proyección')
    check(set(data['families']) == {'desktop', 'mobilePortrait', 'tabletPortrait', 'compactLandscape'},
          'Familias incompletas')
    check(len({c['cameraId'] for c in data['cameras']}) == len(data['cameras']) == 6, 'Cámaras duplicadas')
    results = []
    continuity = {}
    viewports = set()
    check(data['layout']['topPx'] >= 56 and data['layout']['bottomPx'] >= 50, 'Reserva de controles')
    check(data['layout']['minGapPx'] > 0 and data['layout']['lineHeight'] >= 1, 'Interlineado o margen')
    for name, family in data['families'].items():
        check(family['sensorFit'] in ('VERTICAL', 'HORIZONTAL'), name)
        for dims in family['viewports']:
            w, h = dims
            if w < h:
                expected = 'mobilePortrait' if w/h < .64 else 'tabletPortrait'
            else:
                expected = 'compactLandscape' if h < 500 or w/h < 1.55 else 'desktop'
            check(name == expected, f'Familia incorrecta en {dims}')
            check(tuple(dims) not in viewports, 'Viewport repetido')
            viewports.add(tuple(dims))
        cameras = [c for c in data['cameras'] if c['pose'] == family['pose']]
        check({c['scene'] for c in cameras} == {'01', '02', '07'}, 'Escenas incompletas')
        for cam in cameras:
            frame, project = projection(cam, family, data, mat, inputs[3][data['anchorPoint']])
            reference = family['reference'][cam['scene']]
            check(set(reference) == {'anchorUV', 'nominalFovDeg'}, f'Testigos incompletos {name}')
            for key, values in reference.items():
                vector(frame['master'][key], values, f'{name} {key}', 1e-6)
            for variant, model in variants.items():
                groups = {k: list(map(project, points)) for k, points in samples(inputs, model).items()}
                for viewport in family['viewports']:
                    row = place(frame, family, groups, viewport, cam['scene'], data['layout'])
                    row.update(cameraId=cam['cameraId'], family=name, variant=variant, projection=frame)
                    results.append(row)
                    try:
                        validate_row(row, data['layout'])
                    except ValueError as error:
                        raise ValueError(f"{cam['cameraId']} {viewport} {variant} → {error}") from error
                    if stress:
                        # Escenario adicional con márgenes de pantalla hipotéticos.
                        larger = dict(data['layout'], topPx=91, bottomPx=94)
                        trial = place(frame, family, groups, viewport, cam['scene'], larger)
                        if trial['alternativeRequired']:
                            print(f"Flujo normal requerido · {viewport} · {cam['cameraId']} · {variant}")
                        else:
                            validate_row(trial, larger)
                    continuity.setdefault((variant, *viewport), {})[cam['scene']] = row
    check(len(viewports) == 18 and len(results) == 108, 'Matriz de 18 tamaños incompleta')
    for scenes in continuity.values():
        delta = math.dist(scenes['01']['anchorUV'], scenes['07']['anchorUV'])
        check(delta < data['maxAnchorShift'] <= .05, f'Deriva del anclaje {delta}')
        scenes['07']['anchorShiftFrom01'] = delta
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--report', action='store_true')
    output.add_argument('--stress', action='store_true')
    output.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    try:
        dimensions = geo.read('dimensions')
        points = geo.read('hardpoints')
        matrix = points['coordinateSystem']['gltfExport']['matrixRows']
        config = geo.read('cameras')
        inputs = geo.geometry(dimensions, points)
        rows = run(config, inputs, matrix, dimensions['variants'], args.stress)
        if args.report:
            print(json.dumps(rows, ensure_ascii=False))
        else:
            print(f'Matriz base válida · {geo.COUNT} comprobaciones · {len(rows)} composiciones')
        if args.self_test:
            for key, value in [('focalLengthMm', 130), ('coreShift', [.7, 0])]:
                broken = deepcopy(config)
                broken['families']['desktop'][key] = value
                geo.reject(lambda: run(broken, inputs, matrix, dimensions['variants']), key)
            broken = deepcopy(config)
            broken['layout']['topPx'] = 180
            geo.reject(lambda: run(broken, inputs, matrix, dimensions['variants']), 'controles')
            broken = dict(rows[0], effectiveOverlap=True)
            geo.reject(lambda: validate_row(broken, config['layout']), 'solapamiento')
    except (ValueError, TypeError, KeyError, IndexError, OSError, ArithmeticError) as error:
        sys.exit(f'Error de cámara → {error}')
