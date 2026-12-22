"""Mediciones sobre la escena evaluada, incluidos recortes y línea de visión."""
from collections import Counter
from math import dist
import bpy
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import validate_cameras as vc
from studio import activate


def check(condition, message):
    if not condition:
        raise ValueError(message)


def stats(mesh):
    return Counter(vertices=len(mesh.vertices), faces=len(mesh.polygons),
                   triangles=len(mesh.loops)-2*len(mesh.polygons))


def inspect(scene, d, h, data):
    variant = scene['wheelbaseVariant']
    config = d['variants'][variant]
    inputs = vc.geo.geometry(d, h)
    w, v, e, p = inputs
    objects = scene.objects
    car = objects['automobile_b']
    check({o.name for o in car.children} == set('body glass wheels lighting anchors interior'.split()),
          'Jerarquía del vehículo')
    check(not bpy.data.libraries and not any(i.filepath for i in bpy.data.images if not i.packed_file),
          'Dependencia externa')
    check(len(objects['anchors'].children) == 1, 'Anclaje ambiguo')
    anchor = objects['optical_anchor'].matrix_world.translation
    check(dist(anchor, p['opticalAnchor']) < 1e-6, 'Anclaje desplazado')
    graph = bpy.context.evaluated_depsgraph_get()
    base, evaluated, modifiers = Counter(), Counter(), Counter()
    geometry, trees, issues = {}, {}, {}
    for ob in car.children_recursive:
        check(tuple(ob.scale) == (1, 1, 1) and not ob.rotation_euler.to_matrix().is_negative, ob.name)
        if ob.type != 'MESH':
            continue
        mesh = ob.evaluated_get(graph).data
        base.update(stats(ob.data))
        evaluated.update(stats(mesh))
        modifiers.update(m.type for m in ob.modifiers)
        check(len(mesh.vertices) > 3, 'Malla vacía '+ob.name)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.transform(ob.matrix_world)
        bm.normal_update()
        keys = {tuple(sorted(v.index for v in f.verts)) for f in bm.faces}
        errors = dict(openEdges=sum(not e.is_manifold for e in bm.edges),
                      winding=sum(not e.is_contiguous for e in bm.edges),
                      zeroArea=sum(f.calc_area() < 1e-11 for f in bm.faces),
                      duplicateFaces=len(bm.faces)-len(keys), inverted=bm.calc_volume(signed=True) <= 0)
        if any(errors.values()):
            issues[ob.name] = errors
        geometry[ob.name] = np.array([tuple(v.co) for v in bm.verts])
        if ob.name.endswith('_tire') or ob.name in ('body_shell', 'underbody') or ob.name.startswith(('sill_', 'fender_')):
            trees[ob.name] = BVHTree.FromBMesh(bm)
        bm.free()
    print('Mediciones iniciadas', flush=True)
    print('Topología', issues, flush=True)
    check(not issues, 'Revisar topología')
    check(modifiers['BOOLEAN'] == 2 and modifiers['MIRROR'] == 1 and modifiers['SUBSURF'] > 0, 'Pérdida de modificadores')
    collisions = [(k, other) for k, tree in trees.items() if k.endswith('_tire')
                  for other, b in trees.items() if not other.endswith('_tire') and tree.overlap(b)]
    check(not collisions, f'Interferencia: {collisions}')
    all_points = np.vstack(list(geometry.values()))
    shell = np.vstack([points for name, points in geometry.items()
                       if not name.startswith(('wheel_', 'body_mirror_', 'mirror_stem_'))])
    lo, hi = shell.min(0), shell.max(0)
    measurements = {}

    def measure(name, actual, target, tolerance=.0001):
        measurements[name] = dict(actual=float(actual), expected=target, error=float(actual-target),
                                  tolerance=tolerance)
        check(abs(actual-target) <= tolerance, f'{name}: {actual} frente a {target}')

    for name, actual, expected in [('length', hi[1]-lo[1], w['overallLength']),
                                   ('bodyWidth', hi[0]-lo[0], w['bodyWidth']),
                                   ('height', hi[2], w['overallHeight']),
                                   ('clearance', lo[2], w['groundClearance']),
                                   ('mirrorSpan', np.ptp(all_points[:, 0]), e['mirrorSpan'])]:
        measure(name, actual, expected, .002)
    measure('originOffset', max(abs(hi[0]+lo[0]), abs(hi[1]+lo[1]))/2, 0, .001)
    # La teselación de los booleanos puede insertar vértices asimétricos.
    # Medir distancia a la superficie contraria en lugar de comparar índices.
    surface = trees['body_shell']
    deviations = [surface.find_nearest((-x, y, z))[3] for x, y, z in geometry['body_shell']]
    measure('shellSymmetry', max(deviations), 0, .0002)
    trim = np.vstack([pts for k, pts in geometry.items() if k != 'body_shell'])
    index = KDTree(len(trim))
    for i, co in enumerate(trim):
        index.insert(co, i)
    index.balance()
    measure('partsSymmetry', max(index.find((-x, y, z))[2] for x, y, z in trim), 0, .0002)
    centers = {}
    for axle in ('front', 'rear'):
        for side in ('left', 'right'):
            part = axle+'_'+side
            key = 'wheel_'+part
            tire = geometry[key+'_tire']
            center = (tire.max(0)+tire.min(0))/2
            centers[part] = center.tolist()
            pivot = objects[key+'_pivot'].matrix_world.translation
            measure(part+'Pivot', dist(pivot, center), 0)
            target = list(p[axle+side.title()+'WheelCenter'])
            if axle == 'rear':
                target[1] = config['rearAxleY']
            measure(part+'Center', dist(target, center), 0)
            measure(part+'Diameter', np.ptp(tire[:, 2]), w['wheelDiameter'])
            measure(part+'Width', np.ptp(tire[:, 0]), w['tireWidth'])
            measure(part+'Rim', np.ptp(geometry[key+'_rim'][:, 2]), v['rimDiameter'])
            measure(part+'Contact', tire[:, 2].min(), 0)
            arc = geometry['fender_'+part]
            crown = arc[abs(arc[:, 1]-center[1]) < .0001, 2]
            measure(part+'Relief', crown.max()-center[2], w['fenderCrownRadius'])
            measure(part+'Gap', crown.min()-tire[:, 2].max(), w['archRadialGap'])
            hit = trees['body_shell'].ray_cast(Vector(center), Vector((0, 0, 1)), .5)
            check(hit[0] is not None, 'Falta corona del recorte')
            measure(part+'CutRadius', hit[3], v['wheelArchRadius'])
        measure(axle+'Track', centers[axle+'_left'][0]-centers[axle+'_right'][0], w[axle+'TrackWidth'])
    measure('wheelbase', centers['rear_left'][1]-centers['front_left'][1], config['wheelbase'])
    measure('frontOverhang', centers['front_left'][1]-lo[1], w['frontOverhang'], .002)
    measure('rearOverhang', hi[1]-centers['rear_left'][1], config['rearOverhang'], .002)
    seam = geometry['seam_rear_left']
    rear_axis = np.array(centers['rear_left'])[1:]
    seam_clearance = np.linalg.norm(seam[:, 1:]-rear_axis, axis=1).min()-w['fenderCrownRadius']
    check(seam_clearance > 0, 'Junta trasera dentro del relieve')
    for i, pt in enumerate([p['leftRunningLightInnerTip'], *h['runningLight']['leftPathAfterTip']]):
        measure('signature'+str(i), np.linalg.norm(geometry['light_running_left']-pt, axis=1).min(), 0)
    rows = vc.run(data, inputs, h['coordinateSystem']['gltfExport']['matrixRows'], d['variants'])
    cameras = {}
    for cam in (ob for ob in objects if ob.type == 'CAMERA'):
        activate(scene, cam)
        x, y = cam['pixels']
        matrix = cam.calc_matrix_camera(graph, x=x, y=y) @ cam.matrix_world.inverted()
        clip = np.c_[all_points, np.ones(len(all_points))] @ np.asarray(matrix).T
        ndc = clip[:, :3]/clip[:, 3:]
        check(np.max(abs(ndc)) < 1 and clip[:, 3].min() > 0, 'Recorte en '+cam.name)
        uv = .5+ndc[:, :2]*[.5, -.5]
        bounds = np.r_[uv.min(0), uv.max(0)]
        result = cameras[cam.name] = dict(bounds=bounds.tolist(), pixels=list(cam['pixels']))
        if 'scene' not in cam:
            continue
        key, shot = cam['family'], cam['scene']
        u, bottom, depth = world_to_camera_view(scene, cam, anchor)
        anchor_uv = [u, 1-bottom]
        error = dist(anchor_uv, data['families'][key]['reference'][shot]['anchorUV'])
        check(error < 2e-6, f'Proyección {cam.name}: {error}')
        ray = anchor-cam.location
        hit, point, _, _, blocker, _ = scene.ray_cast(graph, cam.location, ray.normalized(),
                                                      distance=ray.length+.0002)
        gap = dist(point, anchor) if hit else 0
        result.update(anchorUV=anchor_uv, uvError=error, depth=depth, firstHit=blocker.name if hit else None,
                      hitOffset=gap, crops=[])
        print(cam.name, result['firstHit'], gap, flush=True)
        check(not hit or (gap < .0001 and blocker.name == 'light_running_left'),
              f'Obstrucción de la punta en {cam.name}')
        # El extremo exacto puede caer en una arista abierta al rayo.
        near_tip = anchor.lerp(Vector(h['runningLight']['leftPathAfterTip'][0]), .01)
        ray = near_tip-cam.location
        hit, point, _, _, ob, _ = scene.ray_cast(graph, cam.location, ray.normalized(),
                                                 distance=ray.length+.0001)
        check(hit and ob.name == 'light_running_left' and dist(point, near_tip) < .0001,
              'Firma oculta '+cam.name)
        result['innerSurfaceHit'] = ob.name
        # Muestreo de la directriz completa para descubrir invasión de la lente.
        path = [anchor, *map(Vector, h['runningLight']['leftPathAfterTip'])]
        hidden = []
        for segment, (a, b) in enumerate(zip(path, path[1:])):
            for t in (.05, .25, .5, .75, .95):
                sample = a.lerp(b, t)
                ray = sample-cam.location
                hit, point, _, _, part, _ = scene.ray_cast(graph, cam.location, ray.normalized(),
                                                           distance=ray.length+.0001)
                if not hit or part.name != 'light_running_left' or dist(point, sample) > .0001:
                    hidden.append(dict(segment=segment, fraction=t, object=part.name if hit else None,
                                       distance=dist(point, sample) if hit else None))
        result['hiddenSamples'] = hidden
        check(not hidden, 'Directriz tapada en '+cam.name)
        pose_id = next(pose['cameraId'] for pose in data['cameras'] if pose['scene'] == shot
                       and pose['pose'] == data['families'][key]['pose'])
        for row in rows:
            if (row['variant'], row['family'], row['cameraId']) != (variant, key, pose_id):
                continue
            viewport = np.array(row['viewport'])
            size = np.array([x, y])*max(viewport/[x, y])
            offset = (viewport-size)*row['objectPosition']
            rect = bounds*np.tile(size, 2)+np.tile(offset, 2)
            check(vc.contains(row['safePx'], rect), f'Recorte {row["viewport"]}')
            result['crops'].append(dict(viewport=row['viewport'], silhouettePx=rect.tolist(),
                objectPosition=row['objectPosition'], anchorPx=(offset+size*anchor_uv).tolist(),
                headlineOverlap=bool(vc.overlaps(rect, row['correctedPx']))))
    check(len(cameras) == 17 and sum(len(c.get('crops', [])) for c in cameras.values()) == 54,
          'Faltan encuadres')
    return dict(objects=len(car.children_recursive)+1, meshes=len(geometry), base=base, evaluated=evaluated,
                modifiers=modifiers, topology=issues, tireCollisions=collisions, centers=centers,
                measurements=measurements, cameras=cameras, anchor=list(anchor),
                rearSeamMargin=float(seam_clearance))
