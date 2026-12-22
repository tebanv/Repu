"""Contrato geométrico y subconjunto SVG de los planos de automobile-B."""
import argparse
from copy import deepcopy
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'blueprints'
EPS = 1e-9
MM = 1e-5
COUNT = 0


def check(condition, message):
    global COUNT
    COUNT += 1
    if not condition:
        raise ValueError(message)


def near(actual, expected, label, tolerance=EPS):
    check(type(actual) in (float, int) and abs(actual - expected) <= tolerance,
          f'{label} = {actual}, se esperaba {expected} ± {tolerance}')


def vector(actual, expected, label, tolerance=EPS):
    for a, b in zip(actual, expected, strict=True):
        near(a, b, label, tolerance)


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f'Clave JSON duplicada {key}')
        result[key] = value
    return result


def finite(value):
    number = float(value)
    check(math.isfinite(number), f'Número no finito {value}')
    return number


def read(name):
    path = ROOT / f'automobile-B-{name}.json'
    data = json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique,
                      parse_constant=finite, parse_float=finite)
    check((data['schemaVersion'], data['asset'], data['unit']) == (3, 'automobile-B', 'meter'),
          f'Cabecera incorrecta en {path.name}')
    if name != 'hardpoints':
        check(data['coordinateSystem'] == 'automobile-B-hardpoints.json#/coordinateSystem',
              f'Sistema de ejes sin referencia en {path.name}')
    return data


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def convert(matrix, point):
    return tuple(dot(row, point) for row in matrix)


def coordinates(h, points, anchor):
    system = h['coordinateSystem']
    export = system['gltfExport']
    mat = export['matrixRows']
    axes = {'+X': (1, 0, 0), '-X': (-1, 0, 0), '+Z': (0, 0, 1),
            '-Y': (0, -1, 0), '+Y': (0, 1, 0), '-Z': (0, 0, -1)}
    check(system['handedness'] == 'right' and system['unit'] == 'meter', 'Orientación Blender')
    check((system['up'], system['forward'], system['left'], system['right'])
          == ('+Z', '-Y', '+X', '-X'), 'Ejes del vehículo')
    for key in ('up', 'forward', 'left', 'right'):
        vector(convert(mat, axes[system[key]]), axes[export['gltfAxes'][key]], key)
    vector(cross(axes[system['up']], axes[system['forward']]), (1, 0, 0), 'Izquierda')
    near(dot(mat[0], cross(mat[1], mat[2])), 1, 'Determinante')
    for i, row in enumerate(mat):
        for j, col in enumerate(mat):
            near(dot(row, col), int(i == j), 'Ortogonalidad')
    for a, b in combinations(points.values(), 2):
        near(math.dist(convert(mat, a), convert(mat, b)), math.dist(a, b), 'Distancia')
    vector(convert(mat, anchor), (.42, .72, 1.97), 'Anclaje glTF')


def geometry(d, h):
    w = {k: v['value'] for k, v in d['workingSet'].items()}
    v = {k: item['value'] for k, item in d['derived'].items()}
    e = {k: item['value'] for k, item in d['estimatedFromReference'].items()}
    p = {k: tuple(item[a] for a in 'xyz') for k, item in h['points'].items()}
    length, width, height = w['overallLength'], w['bodyWidth'], w['overallHeight']
    vector((length, width, height, w['frontOverhang'], w['wheelDiameter'],
            w['rimDiameterInches'], w['groundClearance'], w['frontTrackWidth'], w['rearTrackWidth']),
           (4.18, 1.8, 1.46, .86, .685, 19, .15, 1.55, 1.54), 'Contrato v3')
    radius = w['wheelDiameter']/2
    rim = w['rimDiameterInches']*.0254
    front = w['frontOverhang'] - length/2
    arch = radius + w['archRadialGap']
    check(radius < arch < w['fenderCrownRadius'] < w['frontOverhang'], 'Hueco o relieve inválido')
    for key, expected in [('halfLength', length/2), ('frontAxleY', front), ('wheelRadius', radius),
                          ('rimDiameter', rim), ('tireSidewallHeight', radius-rim/2),
                          ('wheelArchRadius', arch), ('wheelArchTopHeight', radius+arch)]:
        near(v[key], expected, key)
    ref = d['tireReference']
    tire = w['tireWidth']
    vector((tire, ref['aspectRatio']), (.225, .45), 'Contrato del neumático')
    check(ref['size'] == f"{tire*1000:g}/{ref['aspectRatio']*100:g} R{w['rimDiameterInches']}"
          and ref['useForGeometry'] is False, 'Medida comercial y geometría mezcladas')
    near(ref['theoreticalSidewallHeight'], tire*ref['aspectRatio'], 'Flanco comercial')
    near(ref['theoreticalDiameter'], rim+2*ref['theoreticalSidewallHeight'], 'Diámetro comercial')
    variants = d['variants']
    check(set(variants) == {'standardWheelbase', 'extendedWheelbase'}, 'Faltan variantes o sobran claves')
    check(d['selectedVariant'] == d['drawingVariant'] == 'extendedWheelbase', 'Batalla elegida')
    for name, variant in variants.items():
        wb = variant['wheelbase']
        near(wb, 2.62 if name == 'standardWheelbase' else 2.68, name)
        near(w['frontOverhang']+wb+variant['rearOverhang'], length, name)
        near(variant['rearAxleY'], front+wb, name)
        near(variant['wheelbaseCenterY'], front+wb/2, name)
        check(variant['rearOverhang'] > w['fenderCrownRadius'], f'Interferencia posterior {name}')
    for axle, y in [('front', front), ('rear', variants[d['drawingVariant']]['rearAxleY'])]:
        track = w[axle+'TrackWidth']
        outer = (track+tire)/2
        near(v[axle+'TireOuterHalfWidth'], outer, axle)
        check(outer < width/2 and track > tire > 0, f'Margen lateral {axle}')
        for side, sign in [('Left', 1), ('Right', -1)]:
            key = axle+side+'WheelCenter'
            vector(p[key], (sign*track/2, y, radius), key)
            if axle == 'rear':
                check(h['points'][key]['ySource'] == 'variants[id].rearAxleY', key)
    for name, (x, y, z) in p.items():
        check(abs(x) <= e['mirrorSpan']/2 and abs(y) <= length/2 and 0 <= z <= height, name)
        if 'left' in name.lower():
            right = name.replace('left', 'right').replace('Left', 'Right')
            check(x > 0, name)
            vector(p[right], (-x, y, z), right)
    check(len(p) == 22 and {'dashboardCenter', 'frontLeftHeadlight', 'rearLeftTaillight',
                            'leftMirror', 'spoilerTip'} <= p.keys(), 'Inventario de puntos incompleto')
    check(p['hoodEnd'][1] < p['dashboardCenter'][1] < p['windshieldTop'][1]
          and p['dashboardCenter'][2] < p['hoodEnd'][2], 'Tablero fuera del habitáculo')
    for group, center in [('runningLight', 'frontLeftHeadlight'), ('rearLight', 'rearLeftTaillight')]:
        curve = ([p['leftRunningLightInnerTip'], *h[group]['leftPathAfterTip']]
                 if group == 'runningLight' else h[group]['leftPath'])
        check(all(a[0] < b[0] for a, b in zip(curve, curve[1:])), 'Orden de firma '+group)
        for axis, values in enumerate(zip(*curve)):
            check(min(values) <= p[center][axis] <= max(values), 'Centro fuera de óptica '+center)
    check(all(x == 0 for name, (x, y, z) in p.items()
              if name != 'opticalAnchor' and 'left' not in name.lower() and 'right' not in name.lower()),
          'Punto central fuera del plano de simetría')
    vector(p['origin'], (0, 0, 0), 'Origen')
    vector(p['roofPeak'], (0, e['roofTopY'], height), 'Techo')
    for name, key in [('hoodStart', 'hoodLeadingEdgeHeight'), ('hoodEnd', 'cowlHeight')]:
        near(p[name][2], e[key], name)
    near(p['frontBumperCenter'][1], -length/2, 'Frente')
    near(p['rearBumperCenter'][1], length/2, 'Cola')
    anchor = p['opticalAnchor']
    tip = h['runningLight']['startPoint']
    check([k for k, item in h['points'].items() if item.get('functional')] == ['opticalAnchor']
          and tip == h['points']['opticalAnchor']['coincidesWith'] == 'leftRunningLightInnerTip'
          and h['points']['opticalAnchor']['side'] == 'left', 'Anclaje funcional único')
    vector(anchor, p[tip], 'Punta interior')
    near(2*anchor[0], e['headlightInnerTipSpacing'], 'Separación óptica')
    coordinates(h, p, anchor)
    return w, v, e, p


def commands(element):
    # El contrato del plano usa comandos absolutos explícitos y semicírculos.
    data = element.attrib['d']
    tokens = re.findall(r'[MLCAZ]|-?\d+(?:\.\d+)?', data)
    check(''.join(tokens) == re.sub(r'[ ,\n]', '', data) and tokens[0] == 'M',
          f"Trazado no admitido {element.get('id')}")
    i = 0
    while i < len(tokens):
        op = tokens[i]
        size = {'M': 2, 'L': 2, 'C': 6, 'A': 7, 'Z': 0}[op]
        values = tuple(map(float, tokens[i+1:i+1+size]))
        check(len(values) == size, f'Comando SVG incompleto {op}')
        yield op, values
        i += 1+size


def bounds(element):
    # Incluye extremos interiores, también si una tangente cruza la cota.
    points = []
    extrema = [[], []]
    for op, values in commands(element):
        if op == 'Z':
            continue
        end = values[-2:]
        if op == 'C':
            for axis in range(2):
                a, b, c, d = points[-1][axis], *values[axis::2]
                u, v, w = -a+3*b-3*c+d, 2*(a-2*b+c), b-a
                disc = v*v-4*u*w
                roots = []
                if abs(u) > EPS and disc >= 0:
                    roots = [(-v+s*math.sqrt(disc))/(2*u) for s in (-1, 1)]
                elif abs(u) <= EPS and abs(v) > EPS:
                    roots = [-w/v]
                for t in roots:
                    if 0 < t < 1:
                        value = ((u*t+1.5*v)*t+3*w)*t+a
                        extrema[axis].append(value)
        elif op == 'A':
            x, y = points[-1]
            r = values[0]
            direction = 1 if end[0] > x else -1
            vector(values, (r, r, 0, 0, (1+direction)/2, x+direction*2*r, y), 'Arco', MM)
            extrema[1].append(y-r)
        points.append(end)
        for axis in range(2):
            extrema[axis].append(end[axis])
    return tuple(fn(values) for fn in (min, max) for values in extrema)


def svg(root, d, h, inputs):
    w, v, e, p = inputs
    check(root.tag == '{http://www.w3.org/2000/svg}svg' and root.get('data-variant') == d['drawingVariant'],
          'Raíz SVG o variante de dibujo')
    ids = {}
    refs = []
    for item in root.iter():
        key = item.get('id')
        if key:
            check(key not in ids, f'Identificador duplicado {key}')
            ids[key] = item
        check(not item.tag.endswith('image'), 'El plano debe seguir siendo vectorial')
        if item.get('transform'):
            check(item.tag.endswith('text') or item.get('{http://www.w3.org/1999/xlink}href') == '#blade',
                  f'Transformación sin evaluar en {key}')
        if item.tag.endswith('path'):
            list(commands(item))
            if item.get('class') in ('body', 'underbody', 'bumper'):
                check(item.get('d', '').endswith('Z'), f'Contorno abierto {key}')
        for attr, value in item.attrib.items():
            if attr.endswith('href'):
                check(value.startswith('#'), 'Referencia externa')
                refs.append(value[1:])
            if attr == 'aria-labelledby':
                refs.extend(value.split())
        refs.extend(re.findall(r'url\(#([^)]+)\)', ' '.join(item.attrib.values())+' '+(item.text or '')))
    check(len([el for el in root.iter() if el.get('data-hardpoint') == 'opticalAnchor']) == 3,
          'Deben existir tres proyecciones del único anclaje')
    for key in refs:
        check(key in ids, f'Referencia interna rota #{key}')

    def attrs(key, fields):
        return tuple(float(ids[key].attrib[k]) for k in fields.split())

    def project(view, point):
        x, y, z = (a*1000 for a in point)
        return {'side': (5490+y, 2900-z), 'top': (5490+y, 5150+x),
                'front': (1500+x, 2900-z), 'rear': (9480-x, 2900-z)}[view]

    def ends(key):
        return [val[-2:] for op, val in commands(ids[key]) if op != 'Z']

    length, half, height = 1000*v['halfLength'], 500*w['bodyWidth'], 1000*w['overallHeight']
    ground = 2900
    for view, center in [('front', 1500), ('rear', 9480), ('side', 5490)]:
        extent = length if view == 'side' else half
        vector(attrs(view+'_ground', 'y1 y2'), (ground, ground), view, MM)
        low = ground-1000*(e['frontLipHeight'] if view == 'side' else .45)
        vector(bounds(ids[view+'_body_outline']), (center-extent, ground-height, center+extent, low), view, MM)
        near(bounds(ids[view+'_underbody'])[3], ground-w['groundClearance']*1000, 'Bajos '+view, MM)
        for axle in (['front', 'rear'] if view == 'side' else [view]):
            key = 'side_'+axle+'_bumper' if view == 'side' else view+'_bumper'
            near(bounds(ids[key])[3], ground-1000*e[axle+'LipHeight'], key, MM)
    vector(bounds(ids['top_body_outline']), (5490-length, 5150-half, 5490+length, 5150+half), 'Planta', MM)
    for key in ('frontBumperCenter', 'hoodStart', 'hoodEnd', 'windshieldTop', 'roofPeak',
                'spoilerTip', 'rearBumperCenter'):
        check(any(math.dist(project('side', p[key]), pt) <= MM for pt in ends('side_body_outline')),
              f'Estación de perfil {key}')
    glass = d['glassGuides']
    for view, center, key in [('front', 1500, 'windshield'), ('rear', 9480, 'rearWindow')]:
        window = glass[key]
        half_bottom = window['bottomWidth']*500
        bottom = e['cowlHeight'] if view == 'front' else window['bottomZ']
        top = p['windshieldTop'][2] if view == 'front' else window['topZ']
        vector(bounds(ids[view+'_glass']), (center-half_bottom, ground-top*1000,
                                            center+half_bottom, ground-bottom*1000), key, MM)
        for sign in (-1, 1):
            check(center+sign*window['topWidth']*500 in [x for x, y in ends(view+'_glass')],
                  'Ancho superior '+key)
        near(bounds(ids[view+'_mirror_a'])[2]-bounds(ids[view+'_mirror_b'])[0],
             e['mirrorSpan']*1000, 'Espejos '+view, MM)
    near(bounds(ids['top_mirror_a'])[3]-bounds(ids['top_mirror_b'])[1],
         e['mirrorSpan']*1000, 'Espejos en planta', MM)
    for axle in ('front', 'rear'):
        window = glass[axle+'Side']
        vector(bounds(ids['side_'+axle+'_window']),
               (5490+1000*window['minY'], 2900-1000*window['maxZ'],
                5490+1000*window['maxY'], 2900-1000*window['minZ']), 'Ventana '+axle, MM)
        for side in ('left', 'right'):
            center = p[axle+side.title()+'WheelCenter']
            x, y = project('side', center)
            for kind, radius in [('tire', v['wheelRadius']), ('rim', v['rimDiameter']/2)]:
                vector(attrs('side_'+axle+'_'+kind, 'cx cy r'), (x, y, radius*1000), kind, MM)
            near(y+1000*v['wheelRadius'], ground, 'Contacto de perfil', MM)
            for view in ('top', axle):
                key = ('top_' if view == 'top' else '')+axle+'_'+side+'_tire'
                a, b, width, depth = attrs(key, 'x y width height')
                vector((a+width/2, b+depth/2), project(view, center), key, MM)
                pair = (w['tireWidth']*1000, w['wheelDiameter']*1000)
                vector((width, depth), pair[::-1] if view == 'top' else pair, key, MM)
                if view != 'top':
                    near(b+depth, ground, 'Contacto', MM)
        for view in ['top', 'side']:
            vector(attrs(view+'_'+axle+'_axis', 'x1 x2'), (x, x), axle, MM)
        r = 1000*v['wheelArchRadius']
        arches = [val for op, val in commands(ids['side_body_outline']) if op == 'A']
        check(len(arches) == 2, 'Deben existir dos pasos')
        vector(arches[0 if axle == 'rear' else 1], (r, r, 0, 0, 0, x-r, y), 'Paso '+axle, MM)
        r = 1000*w['fenderCrownRadius']
        vector(bounds(ids['side_'+axle+'_fender']), (x-r, y-r, x+r, y), 'Relieve '+axle, MM)
    for view in ('side', 'front', 'top', 'rear'):
        if view != 'rear':
            key = view+'_optical_anchor'
            vector(attrs(key, 'cx cy'), project(view, p['opticalAnchor']), key, MM)
        for kind, curve in [('drl', [p[h['runningLight']['startPoint']], *h['runningLight']['leftPathAfterTip']]),
                            ('tail', h['rearLight']['leftPath'])]:
            if (view, kind) in [('front', 'tail'), ('rear', 'drl')]:
                continue
            for side, sign in [('left', 1), ('right', -1)]:
                if view == 'side' and sign == -1:
                    continue
                key = f'{view}_{side}_{kind}'
                for pt, (x, y, z) in zip(ends(key), curve, strict=True):
                    vector(pt, project(view, (sign*x, y, z)), key, MM)
    variant = d['variants'][d['drawingVariant']]
    dims = {'length': w['overallLength'], 'height': w['overallHeight'], 'width': w['bodyWidth'],
            'front_width': w['bodyWidth'], 'rear_width': w['bodyWidth'], 'wheelbase': variant['wheelbase'],
            'front_overhang': w['frontOverhang'], 'rear_overhang': variant['rearOverhang'],
            'front_track': w['frontTrackWidth'], 'rear_track': w['rearTrackWidth'],
            'span': e['mirrorSpan'], 'clearance': w['groundClearance']}
    for name, model in d['variants'].items():
        dims[name] = model['rearOverhang']
        near(bounds(ids[name+'_arch'])[0]+v['wheelArchRadius']*1000,
             attrs(name+'_axis', 'x1')[0], name, MM)
    for view in ('front', 'rear'):
        center = 1500 if view == 'front' else 9480
        half_track = w[view+'TrackWidth']*500
        vector(attrs('dim_'+view+'_track', 'x1 x2'), (center-half_track, center+half_track), view, MM)
    vector(attrs('dim_wheelbase', 'x1 x2'),
           (5490+1000*v['frontAxleY'], 5490+1000*variant['rearAxleY']), 'Estaciones de cotas', MM)
    elements = list(root.iter())
    for key, measure in dims.items():
        a, b, c, f = attrs('dim_'+key, 'x1 y1 x2 y2')
        label = elements[elements.index(ids['dim_'+key])+1]
        near(float(label.text.split()[-1]), measure*1000, 'Texto de cota '+key, MM)
        near(math.hypot(c-a, f-b), 1000*measure, 'Cota '+key, MM)


def reject(test, name):
    try:
        test()
    except ValueError as error:
        print(f'Fallo detectado ({name}) → {error}')
    else:
        raise ValueError(f'Mutación inadvertida en {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    d, h = read('dimensions'), read('hardpoints')
    root = ET.parse(ROOT / 'automobile-B-orthographic.svg').getroot()
    inputs = geometry(d, h)
    svg(root, d, h, inputs)
    print(f'Geometría válida · {COUNT} comprobaciones · {len(h["points"])} puntos · 2 variantes')
    if args.self_test:
        for key, attr, value in [('frontLeftWheelCenter', 'x', .78), ('opticalAnchor', 'z', .73)]:
            broken = deepcopy(h)
            broken['points'][key][attr] = value
            reject(lambda: geometry(d, broken), key)
        broken = deepcopy(d)
        broken['variants']['standardWheelbase']['rearOverhang'] = .64
        reject(lambda: geometry(broken, h), 'voladizo')
        for key, attr, value in [('side_left_drl', 'd', 'M3529.6 2197.7 L3700 2110'),
                                 ('front_underbody', 'd', 'M870 2650 C900 3150 1900 3150 2130 2650 Z'),
                                 ('tick', 'id', 'missing'), ('blade', 'id', 'tick')]:
            copy = deepcopy(root)
            copy.find(f".//*[@id='{key}']").set(attr, value)
            reject(lambda: svg(copy, d, h, inputs), key)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, OSError, ET.ParseError) as error:
        sys.exit(f'Error de geometría → {error}')
