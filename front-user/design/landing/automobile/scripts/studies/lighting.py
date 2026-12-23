"""Estudio E.1 de iluminación cinematográfica y superficies del automóvil B.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/lighting.py v020 --quality calibration
    python3 -B design/landing/automobile/scripts/studies/lighting.py v020 --quality review

Cada ejecución crea validation/lighting/<versión>/take-NN en la raíz externa. Cada
propuesta, las máscaras y el diagnóstico se renderizan en procesos de Blender
separados que abren el maestro limpio sin guardarlo. Las configuraciones están en
lighting/*.json. El informe y las láminas los genera lighting_report.py.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
CONFIG = HERE/'lighting'
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
from build_automobile import BLENDER, allocate, digest, git, require, write

PROPOSALS = {'A': 'proposal-a-silent-graphite.json', 'B': 'proposal-b-magnetic-pulse.json',
             'C': 'proposal-c-midnight-sculpture.json'}
ORIGINAL = 'e1_original_objects'


def config(name):
    return json.loads((CONFIG/name).read_text())


# ---------------------------------------------------------------- Blender

def gpu(scene, backend):
    import bpy
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    enabled = [d.name for d in pref.devices if d.use]
    require(len(enabled) == 1, f'{backend} sin GPU exclusiva: {enabled}')
    scene.cycles.device = 'GPU'
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    return enabled[0]


def mesh_state(scene, names):
    """Huella de vértices, transformaciones, normales de corner y modificadores."""
    import numpy as np
    vertices, normals = hashlib.sha256(), hashlib.sha256()
    modifiers = {}
    for name in names:
        ob = scene.objects[name]
        if ob.type != 'MESH':
            continue
        co = np.empty(len(ob.data.vertices)*3, np.float32)
        ob.data.vertices.foreach_get('co', co)
        vertices.update(name.encode()+co.tobytes()+np.array(ob.matrix_world, np.float32).tobytes())
        if name.startswith('glass_'):
            corner = np.empty(len(ob.data.corner_normals)*3, np.float32)
            ob.data.corner_normals.foreach_get('vector', corner)
            normals.update(name.encode()+corner.tobytes())
        modifiers[name] = [[m.name, m.type, m.show_render] for m in ob.modifiers]
    return dict(vertexHash=vertices.hexdigest(), glassNormalHash=normals.hexdigest(),
                modifierHash=hashlib.sha256(json.dumps(modifiers, sort_keys=True).encode()).hexdigest(),
                rootMatrix=[round(x, 6) for row in scene.objects['automobile_b'].matrix_world for x in row])


def principled(material, spec):
    shader = material.node_tree.nodes['Principled BSDF']
    values = [('Base Color', (*spec['baseColor'], 1)), ('Metallic', spec.get('metallic', 0)),
              ('Roughness', spec['roughness']), ('Coat Weight', spec.get('coat', 0)),
              ('Coat Roughness', spec.get('coatRoughness', 0)), ('Emission Strength', 0.0)]
    for key, value in values:
        shader.inputs[key].default_value = value
    return shader


def new_material(name):
    import bpy
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    return material


def pavement(material, spec, horizon):
    """Asfalto húmedo de D.3 parametrizado: charcos lisos entre zonas ásperas."""
    tree = material.node_tree
    shader = principled(material, dict(baseColor=spec['baseColor'], roughness=.4))
    place = tree.nodes.new('ShaderNodeTexCoord')
    patches, grain = (tree.nodes.new('ShaderNodeTexNoise') for _ in range(2))
    patches.inputs['Scale'].default_value, patches.inputs['Detail'].default_value = spec['patchScale'], 4
    grain.inputs['Scale'].default_value, grain.inputs['Detail'].default_value = spec['grainScale'], 3
    wet = tree.nodes.new('ShaderNodeMapRange')
    for key, value in [('From Min', .40), ('From Max', .62), ('To Min', spec['wetRoughness'][0]),
                       ('To Max', spec['wetRoughness'][1])]:
        wet.inputs[key].default_value = value
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = spec['bump']
    for noise in (patches, grain):
        tree.links.new(place.outputs['Object'], noise.inputs['Vector'])
    tree.links.new(patches.outputs[0], wet.inputs['Value'])
    reach, near = tree.nodes.new('ShaderNodeVectorMath'), tree.nodes.new('ShaderNodeMapRange')
    reach.operation = 'LENGTH'
    for key, value in [('From Min', spec['farRange'][0]), ('From Max', spec['farRange'][1]), ('To Min', 0), ('To Max', 1)]:
        near.inputs[key].default_value = value
    blend = tree.nodes.new('ShaderNodeMix')
    blend.inputs['B'].default_value = spec['farRoughness']
    tree.links.new(place.outputs['Object'], reach.inputs[0])
    tree.links.new(reach.outputs['Value'], near.inputs['Value'])
    tree.links.new(near.outputs['Result'], blend.inputs['Factor'])
    tree.links.new(wet.outputs['Result'], blend.inputs['A'])
    tree.links.new(blend.outputs['Result'], shader.inputs['Roughness'])
    haze, fade = tree.nodes.new('ShaderNodeEmission'), tree.nodes.new('ShaderNodeMapRange')
    haze.inputs['Color'].default_value = (*horizon, 1)
    fade.interpolation_type = 'SMOOTHSTEP'
    for key, value in [('From Min', spec['hazeRange'][0]), ('From Max', spec['hazeRange'][1]), ('To Min', 0), ('To Max', 1)]:
        fade.inputs[key].default_value = value
    mixer = tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(reach.outputs['Value'], fade.inputs['Value'])
    tree.links.new(fade.outputs['Result'], mixer.inputs[0])
    tree.links.new(shader.outputs[0], mixer.inputs[1])
    tree.links.new(haze.outputs[0], mixer.inputs[2])
    tree.links.new(mixer.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
    tree.links.new(grain.outputs[0], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])


def materials(scene, common):
    """Conjunto provisional común. Sustituye ranuras por tono de arcilla y por objeto."""
    spec = common['materials']
    made, report = {}, {}

    def get(entry, fallback=None):
        row = entry if 'baseColor' in entry else fallback
        name = entry['name']
        if name not in made:
            made[name] = new_material(name)
            principled(made[name], row)
            report[name] = row
        return made[name]

    owners = {v['name']: v for v in spec['byTone'].values() if 'baseColor' in v}
    owners.update({v['name']: v for v in spec['byObject'].values() if 'baseColor' in v})
    floor = new_material(spec['pavement']['name'])
    pavement(floor, spec['pavement'], common['environment']['world']['horizon'])
    report[floor.name] = spec['pavement']
    for ob in scene.objects:
        if ob.type != 'MESH':
            continue
        for slot in ob.material_slots:
            if not slot.material:
                continue
            if ob.name == 'floor':
                slot.material = floor
            elif ob.name in spec['byObject']:
                entry = spec['byObject'][ob.name]
                slot.material = get(entry, owners[entry['name']])
            elif slot.material.name.startswith('clay_'):
                tone = slot.material.name[5:]
                if tone in spec['byTone']:
                    entry = spec['byTone'][tone]
                    slot.material = get(entry, owners[entry['name']])
    left = sorted({s.material.name for ob in scene.objects if ob.type == 'MESH' and not ob.hide_render
                   for s in ob.material_slots if s.material and s.material.name.startswith('clay_')})
    require(not left or left == ['clay_0.44'], f'Materiales de arcilla sin sustituir: {left}')
    return report


def world(scene, spec):
    import bpy
    scene.world = bpy.data.worlds.new('e1_world')
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    place, split = tree.nodes.new('ShaderNodeTexCoord'), tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0, (*spec['horizon'], 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = spec['split'], (*spec['zenith'], 1)
    background = tree.nodes['Background']
    background.inputs['Strength'].default_value = spec['strength']
    tree.links.new(place.outputs['Generated'], split.inputs[0])
    tree.links.new(split.outputs['Z'], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], background.inputs['Color'])


def collection(name):
    import bpy
    group = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if group.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(group)
    return group


def aim(ob, target, roll=0.0):
    from mathutils import Matrix, Vector
    way = Vector(target)-ob.location
    quat = way.to_track_quat('-Z', 'Y')
    ob.rotation_euler = (quat.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')).to_euler()


def reflect(scene, graph, spec):
    """Coloca una fuente donde la superficie elegida la refleja hacia la cámara."""
    from mathutils import Vector
    cam = scene.objects[spec['camera']].matrix_world.translation
    way = (Vector(spec['point'])-cam).normalized()
    hit, point, normal, _, part, _ = scene.ray_cast(graph, cam, way)
    require(hit, f'El rayo no alcanza el carro en {spec["point"]}')
    if normal.dot(way) > 0:
        normal = -normal
    bounce = way-2*way.dot(normal)*normal
    return point+bounce*spec['distance'], point, part.name


def inspection(scene, common):
    import bpy
    group = collection('e1_inspection_cameras')
    for name, spec in common['inspectionCameras'].items():
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        group.objects.link(cam)
        cam.location = spec['position']
        aim(cam, spec['target'])
        cam.data.lens, cam.data.sensor_width = spec['lens'], 36
        cam.data.clip_start, cam.data.clip_end = .1, 100
        cam['pixels'] = spec['pixels']


def link(lamp, receive, exclude=()):
    """Enlace de luz: equivale a faldas, banderas y cortadores de estudio.

    'noPavement' evita que las fuentes de carrocería derramen sobre el suelo húmedo.
    'pavementOnly' ilumina solo el suelo y deja que el carro proyecte su sombra de
    contacto. 'exclude' corta la fuente sobre piezas concretas, por ejemplo el difusor
    de la firma apagada, para que una luz externa no la haga leer como encendida.
    """
    import bpy
    require(receive in ('all', 'noPavement', 'pavementOnly'), f'Recepción no válida: {receive}')
    names = list(exclude)+(['floor'] if receive != 'all' else [])
    if not names:
        return
    group = bpy.data.collections.new('e1_link_'+lamp.name)
    lamp.light_linking.receiver_collection = group
    for name in names:
        group.objects.link(bpy.context.scene.objects[name])
        # CollectionObject no expone su objeto: el recién enlazado es el último.
        state = 'INCLUDE' if receive == 'pavementOnly' and name == 'floor' else 'EXCLUDE'
        group.collection_objects[len(group.collection_objects)-1].light_linking.link_state = state


def rig(scene, proposal):
    """Luces, banderas y paneles de una propuesta, en colecciones propias."""
    import bpy
    group = collection('e1_lighting_'+proposal['id'].lower())
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    placed, record = {}, []
    for spec in proposal['lights']:
        lamp = bpy.data.objects.new(spec['name'], bpy.data.lights.new(spec['name'], 'AREA'))
        group.objects.link(lamp)
        extra = {}
        if 'reflect' in spec:
            where, hit, part = reflect(scene, graph, spec['reflect'])
            lamp.location = where
            aim(lamp, hit, spec.get('roll', 0))
            extra = dict(reflectHit=[round(x, 4) for x in hit], reflectPart=part)
        else:
            lamp.location = spec['position']
            aim(lamp, spec['target'], spec.get('roll', 0))
        lamp.data.shape = 'RECTANGLE'
        lamp.data.size, lamp.data.size_y = spec['size']
        lamp.data.energy, lamp.data.color = spec['power'], spec['color']
        lamp.data.spread = math.radians(spec.get('spread', 180))
        lamp.visible_camera = False
        receive = spec.get('receive', 'noPavement')
        link(lamp, receive, spec.get('exclude', []))
        placed[spec['name']] = lamp
        record.append(dict(name=spec['name'], role=spec['role'], type='AREA', shape='RECTANGLE',
                           position=[round(x, 4) for x in lamp.location],
                           rotationDeg=[round(math.degrees(x), 3) for x in lamp.rotation_euler],
                           size=spec['size'], power=spec['power'], color=spec['color'],
                           spreadDeg=spec.get('spread', 180), rollDeg=spec.get('roll', 0), receive=receive,
                           exclude=spec.get('exclude', []),
                           visibility=dict(camera=False, diffuse=True, glossy=True, shadow=True), **extra))
    black = new_material('mat_e1_flag_black')
    principled(black, dict(baseColor=[.002, .002, .002], roughness=1))
    for spec in proposal['flags']:
        mesh = bpy.data.meshes.new(spec['name'])
        w, h = spec['size']
        mesh.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
        mesh.materials.append(black)
        flag = bpy.data.objects.new(spec['name'], mesh)
        group.objects.link(flag)
        if 'attach' in spec:
            # Entre la fuente y el punto que ilumina, desplazada en los ejes locales de la fuente.
            from mathutils import Vector
            lamp = placed[spec['attach']['light']]
            bpy.context.view_layer.update()
            frame = lamp.matrix_world
            source = next(r for r in record if r['name'] == lamp.name)
            goal = Vector(source['reflectHit'] if 'reflectHit' in source else spec['attach']['target'])
            dx, dy = spec['attach']['offset']
            axes = frame.to_3x3()
            flag.location = frame.translation.lerp(goal, spec['attach']['fraction'])+axes.col[0]*dx+axes.col[1]*dy
            flag.rotation_euler = lamp.rotation_euler
        else:
            flag.location = spec['position']
            aim(flag, spec['target'])
        # Bloquea la luz por sombra; invisible a rayos de cámara y especulares para no
        # aparecer como rectángulo negro en el reflejo del pavimento.
        flag.visible_camera, flag.visible_glossy = False, False
        record.append(dict(name=spec['name'], role=spec['role'], type='FLAG', size=spec['size'],
                           position=[round(x, 4) for x in flag.location],
                           rotationDeg=[round(math.degrees(x), 3) for x in flag.rotation_euler],
                           color=[.002, .002, .002], visibility=dict(camera=False, diffuse=True, glossy=False, shadow=True)))
    for spec in proposal['panels']:
        mesh = bpy.data.meshes.new(spec['name'])
        w, h = spec['size']
        mesh.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
        mesh.uv_layers.new()
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            mesh.uv_layers[0].data[i].uv = uv
        material = new_material('mat_'+spec['name'])
        tree = material.node_tree
        tree.nodes.remove(tree.nodes['Principled BSDF'])
        coord, ramp, light = (tree.nodes.new(k) for k in ('ShaderNodeTexCoord', 'ShaderNodeValToRGB', 'ShaderNodeEmission'))
        kind = spec['gradient']['type']
        if kind == 'LINEAR_Y':
            split = tree.nodes.new('ShaderNodeSeparateXYZ')
            tree.links.new(coord.outputs['UV'], split.inputs[0])
            tree.links.new(split.outputs['Y'], ramp.inputs[0])
        else:
            mapping, gradient = tree.nodes.new('ShaderNodeMapping'), tree.nodes.new('ShaderNodeTexGradient')
            gradient.gradient_type = 'QUADRATIC_SPHERE'
            mapping.inputs['Location'].default_value = (-1, -1, 0)
            mapping.inputs['Scale'].default_value = (2, 2, 1)
            tree.links.new(coord.outputs['UV'], mapping.inputs[0])
            tree.links.new(mapping.outputs[0], gradient.inputs[0])
            tree.links.new(gradient.outputs['Fac'], ramp.inputs[0])
        stops = spec['gradient']['colors']
        elements = ramp.color_ramp.elements
        while len(elements) < len(stops):
            elements.new(.5)
        for element, (pos, color) in zip(elements, stops):
            element.position, element.color = pos, (*color, 1)
        light.inputs['Strength'].default_value = spec['strength']
        tree.links.new(ramp.outputs[0], light.inputs['Color'])
        # Panel aditivo: transparente más emisión. Sin bordes duros contra el mundo.
        clear, add = tree.nodes.new('ShaderNodeBsdfTransparent'), tree.nodes.new('ShaderNodeAddShader')
        tree.links.new(clear.outputs[0], add.inputs[0])
        tree.links.new(light.outputs[0], add.inputs[1])
        tree.links.new(add.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
        mesh.materials.append(material)
        panel = bpy.data.objects.new(spec['name'], mesh)
        group.objects.link(panel)
        panel.location = spec['position']
        aim(panel, spec['target'])
        record.append(dict(name=spec['name'], role=spec['role'], type='PANEL', size=spec['size'],
                           position=spec['position'], target=spec['target'], strength=spec['strength'],
                           gradient=spec['gradient'], blend='additive',
                           visibility=dict(camera=True, diffuse=True, glossy=True, shadow=False)))
        panel.visible_shadow = False
    return record


def prepare(scene, common, backend, quality):
    """Estado común: GPU, color, muestreo, mundo, materiales y cámaras de inspección."""
    import bpy
    device = gpu(scene, backend)
    original = sorted(o.name for o in scene.objects)
    before = mesh_state(scene, original)
    render = common['render']
    q = render['qualities'][quality]
    scene.render.engine = 'CYCLES'
    scene.cycles.seed = render['seed']
    scene.cycles.samples = q['samples']
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = q['adaptiveThreshold']
    scene.cycles.use_denoising = q['denoise']
    scene.cycles.max_bounces = render['maxBounces']
    cm = render['colorManagement']
    scene.display_settings.display_device = cm['display']
    scene.view_settings.view_transform = cm['view']
    scene.view_settings.look = cm['look']
    scene.view_settings.exposure, scene.view_settings.gamma = cm['exposure'], cm['gamma']
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    for name in common['environment']['hide']:
        scene.objects[name].hide_render = True
    world(scene, common['environment']['world'])
    report = materials(scene, common)
    inspection(scene, common)
    return device, original, before, report


def shoot(scene, folder, prefix, shot, camera, percent):
    import bpy
    import studio
    cam = scene.objects[camera]
    studio.activate(scene, cam)
    scene.objects['curb_provisional'].hide_render = True
    scene.render.resolution_percentage = percent
    path = folder/f'{prefix}-{shot}.png'
    scene.render.filepath = str(path)
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    seconds = round(time.monotonic()-start, 3)
    row = dict(shot=shot, camera=camera, file=path.name, seconds=seconds,
               pixels=[scene.render.resolution_x*percent//100, scene.render.resolution_y*percent//100])
    print('REPU_SHOT', json.dumps(row), flush=True)
    return row


def fingerprint(scene, shots):
    def digits(values):
        return [round(float(x), 5) for x in values]
    cameras = {}
    for name in sorted({s['camera'] for s in shots.values()}):
        ob = scene.objects[name]
        cameras[name] = digits([x for row in ob.matrix_world for x in row]+[ob.data.lens, ob.data.shift_x,
                                ob.data.shift_y, ob.data.sensor_width, ob.data.sensor_height]) + list(ob['pixels'])
    render = [scene.cycles.samples, scene.cycles.seed, scene.cycles.max_bounces, scene.cycles.adaptive_threshold,
              scene.cycles.use_denoising, scene.view_settings.view_transform, scene.view_settings.look,
              scene.view_settings.exposure, scene.display_settings.display_device]
    return dict(cameras=cameras, render=render)


def run_proposal(folder, job, backend, quality, wanted):
    import bpy
    scene = bpy.context.scene
    common = config('common.json')
    proposal = config(PROPOSALS[job])
    device, original, before, mats = prepare(scene, common, backend, quality)
    lights = rig(scene, proposal)
    shots = {k: v for k, v in common['shots'].items() if not wanted or k in wanted}
    percent = common['render']['qualities'][quality]['percent']
    rows = [shoot(scene, folder, f'proposal-{job.lower()}', name, spec['camera'], percent) for name, spec in shots.items()]
    after = mesh_state(scene, original)
    require(after == before, 'La puesta en escena alteró la geometría, las normales o los modificadores')
    write(folder/f'job-proposal-{job.lower()}.json', dict(
        job=job, proposal=proposal['title'], device=device, backend=backend, quality=quality, mesh=before,
        materials=mats, lights=lights, shots=rows, **fingerprint(scene, shots)))


def run_masks(folder, backend, quality, wanted):
    """Silueta, ruedas y pieza emisiva del anclaje por cámara. Comunes a las tres propuestas."""
    import bpy
    scene = bpy.context.scene
    common = config('common.json')
    device, original, before, _ = prepare(scene, common, backend, quality)
    scene.cycles.samples, scene.cycles.use_denoising = common['render']['maskSamples'], False
    scene.cycles.use_adaptive_sampling = False
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = 'RGBA'
    scene.objects['floor'].hide_render = True
    shots = {k: v for k, v in common['shots'].items() if not wanted or k in wanted}
    percent = common['render']['qualities'][quality]['percent']
    meshes = [o for o in scene.objects if o.type == 'MESH']
    rows = []
    for kind, keep, only in [('car', None, None), ('wheels', 'wheel_', None), ('piece', 'light_running_left', None),
                             ('glass', 'glass_', ('concept', 'rear-quarter', 'profile'))]:
        for ob in meshes:
            ob.is_holdout = keep is not None and not ob.name.startswith(keep)
        rows += [shoot(scene, folder, f'mask-{kind}', name, spec['camera'], percent) for name, spec in shots.items()
                 if not only or name in only]
    after = mesh_state(scene, original)
    require(after == before, 'Las máscaras alteraron la geometría')
    write(folder/'job-masks.json', dict(job='masks', device=device, backend=backend, mesh=before, shots=rows,
                                        **fingerprint(scene, shots)))


def stripes(scene, bands, orientation):
    """Entorno de franjas para cebra: bandas por elevación o por azimut."""
    import bpy
    scene.world = bpy.data.worlds.new('e1_zebra')
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    coord, split = tree.nodes.new('ShaderNodeTexCoord'), tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(coord.outputs['Generated'], split.inputs[0])
    if orientation == 'horizontal':
        source = split.outputs['Z']
    else:
        angle = tree.nodes.new('ShaderNodeMath')
        angle.operation = 'ARCTAN2'
        tree.links.new(split.outputs['Y'], angle.inputs[0])
        tree.links.new(split.outputs['X'], angle.inputs[1])
        source = angle.outputs[0]
    scale, wave, step = (tree.nodes.new('ShaderNodeMath') for _ in range(3))
    # Horizontal: bandas por altura de la dirección. Vertical: 6 × bandas por vuelta de azimut,
    # para que el campo de visión de una cámara de 50-70 mm cruce varias franjas.
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = bands*math.pi if orientation == 'horizontal' else bands*6
    wave.operation, step.operation = 'SINE', 'GREATER_THAN'
    step.inputs[1].default_value = 0
    tree.links.new(source, scale.inputs[0])
    tree.links.new(scale.outputs[0], wave.inputs[0])
    tree.links.new(wave.outputs[0], step.inputs[0])
    background = tree.nodes['Background']
    tree.links.new(step.outputs[0], background.inputs['Strength'])
    background.inputs['Color'].default_value = (1, 1, 1, 1)


def run_diagnostics(folder, backend, quality, wanted):
    import bpy
    scene = bpy.context.scene
    common, diag = config('common.json'), config('diagnostics.json')
    device, original, before, _ = prepare(scene, common, backend, quality)
    rows = []
    zebra = diag['zebra']
    saved = {}
    for name in zebra['targets']:
        material = bpy.data.materials[name]
        saved[name] = dict(baseColor=list(material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3])
        principled(material, zebra['chrome'])
    scene.objects['floor'].hide_render = True
    scene.cycles.samples = zebra['samples']
    for orientation in zebra['orientations']:
        stripes(scene, zebra['bands'], orientation)
        for camera in zebra['cameras']:
            rows.append(shoot(scene, folder, f'zebra-{orientation}', camera, camera, zebra['percent']))
    # Vuelve a los materiales provisionales para la luz rasante y el barrido.
    for ob in scene.objects:
        if ob.type == 'MESH':
            ob.is_holdout = False
    common_mats = config('common.json')['materials']['byTone']
    for name in zebra['targets']:
        spec = next(v for v in common_mats.values() if v.get('name') == name and 'baseColor' in v)
        principled(bpy.data.materials[name], spec)
    scene.objects['floor'].hide_render = False
    world(scene, dict(common['environment']['world'], strength=.25))
    graze = diag['grazing']
    lamp = bpy.data.objects.new('e1_diag_grazing', bpy.data.lights.new('e1_diag_grazing', 'AREA'))
    collection('e1_diagnostics').objects.link(lamp)
    lamp.location = graze['light']['position']
    aim(lamp, graze['light']['target'])
    lamp.data.size, lamp.data.size_y = graze['light']['size']
    lamp.data.shape, lamp.data.energy, lamp.data.color = 'RECTANGLE', graze['light']['power'], graze['light']['color']
    lamp.visible_camera = False
    scene.cycles.samples = graze['samples']
    for camera in graze['cameras']:
        rows.append(shoot(scene, folder, 'grazing', camera, camera, graze['percent']))
    lamp.hide_render = True
    sweep = diag['sweep']
    scene.cycles.samples = sweep['samples']
    strip = bpy.data.objects.new('e1_diag_strip', bpy.data.lights.new('e1_diag_strip', 'AREA'))
    collection('e1_diagnostics').objects.link(strip)
    strip.data.shape, strip.data.color = 'RECTANGLE', sweep['color']
    strip.visible_camera = False
    from mathutils import Vector
    for track, spec in sweep['tracks'].items():
        strip.data.size, strip.data.size_y = spec['size']
        strip.data.energy = spec['power']
        for i in range(sweep['positions']):
            t = i/(sweep['positions']-1)
            strip.location = Vector(spec['from']).lerp(Vector(spec['to']), t)
            aim(strip, (0, strip.location.y*.4, .9))
            for camera in sweep['cameras']:
                rows.append(shoot(scene, folder, f'sweep-{track}-{i}', camera, camera, sweep['percent']))
    after = mesh_state(scene, original)
    require(after == before, 'El diagnóstico alteró la geometría')
    write(folder/'job-diagnostics.json', dict(job='diagnostics', device=device, backend=backend, mesh=before,
                                              shots=rows, config=diag))


# ---------------------------------------------------------------- Controlador

def memory_probe(stop, peaks):
    """Memoria de GPU usada por todo el sistema, cada 0,5 s. Pico y base."""
    while not stop.is_set():
        try:
            out = subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'],
                                          text=True, timeout=5)
            peaks.append(int(out.split()[0]))
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            peaks.append(-1)
        stop.wait(.5)


def launch(folder, master, job, quality, shots):
    for backend in ('OPTIX', 'CUDA'):
        log = folder/f'job-{job.lower()}-{backend.lower()}.log'
        require(not log.exists(), f'Ya existe {log.name}')
        cmd = [BLENDER, '--background', '--factory-startup', '--debug-cycles', master, '--python-exit-code', '1',
               '--python', Path(__file__).resolve(), '--', folder, job, backend, quality, ','.join(shots)]
        stop, samples = threading.Event(), []
        probe = threading.Thread(target=memory_probe, args=(stop, samples))
        probe.start()
        start = time.monotonic()
        with log.open('x') as stream:
            code = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT,
                                  env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        stop.set()
        probe.join()
        seconds = round(time.monotonic()-start, 2)
        text = log.read_text(errors='replace')
        if code:
            print(text[-1500:], flush=True)
            if 'Traceback' in text:
                # Error del script, no del dispositivo: CUDA no lo resolvería.
                raise RuntimeError(f'Error del script en {job}: {text.split("Traceback")[-1].strip().splitlines()[-1]}')
            if backend == 'CUDA':
                raise RuntimeError(f'Fallaron OptiX y CUDA en {job}')
            continue
        rows = [json.loads(x.split(' ', 1)[1]) for x in text.splitlines() if x.startswith('REPU_SHOT ')]
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(len(traces) == len(rows) and all('RTX 5050 Laptop GPU' in x and f'({backend})' in x.upper()
                                                  and 'CPU' not in x for x in traces), f'GPU sin verificar en {job}')
        valid = [x for x in samples if x >= 0]
        print(f'{job} {backend} {len(rows)} imágenes {seconds} s', flush=True)
        return dict(job=job, backend=backend, seconds=seconds, images=len(rows), log=log.name, logSha256=digest(log),
                    traces=sorted(set(re.sub(r'^.*Path tracing on: ', '', x) for x in traces)),
                    gpuMemoryMiB=dict(baseline=valid[0] if valid else None, peak=max(valid) if valid else None,
                                      method='nvidia-smi memory.used del sistema cada 0,5 s'))
    raise RuntimeError('Sin backend')


def study(version, quality, proposals, shots, diagnostics, note):
    require(git('branch', '--show-current') == 'echava', 'Rama incorrecta')
    common = config('common.json')
    root, _ = allocate(version, read_only=True)
    info = json.loads((root/'validation'/version/'production.json').read_text())
    master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
    expected = common['master']
    require(version == expected['version'], 'E.1 parte del maestro aprobado '+expected['version'])
    before = digest(master)
    require(before == info['master']['sha256'] == expected['sha256'], f'Huella del maestro distinta: {before}')
    base = root/'validation/lighting'/version
    base.mkdir(parents=True, exist_ok=True)
    require(base.resolve() == base, 'Destino no válido')
    folder = base/f'take-{len(list(base.glob("take-*")))+1:02d}'
    folder.mkdir()
    files = sorted([HERE/'lighting.py', HERE/'lighting_report.py', *CONFIG.glob('*.json'),
                    *(HERE.parent/k for k in ('studio.py', 'build_automobile.py'))])
    take = dict(schemaVersion=1, phase='0.5.6-E.1', version=version, take=folder.name, status='running',
                quality=quality, proposals=proposals, shots=shots or list(common['shots']),
                diagnostics=diagnostics, note=note, started=datetime.now(timezone.utc).isoformat(),
                commit=git('rev-parse', 'HEAD'), dirty=bool(git('status', '--porcelain', '--', str(ASSET))),
                master=dict(info['master'], shaBefore=before),
                scripts={str(p.relative_to(ASSET)): digest(p) for p in files}, jobs=[])
    write(folder/'take.json', take)
    try:
        for job in ['masks', *proposals] + (['diagnostics'] if diagnostics else []):
            take['jobs'].append(launch(folder, master, job, quality, shots))
            write(folder/'take.json', take)
        import lighting_report
        take['report'] = lighting_report.build(folder, quality)
        after = digest(master)
        require(after == before, 'El estudio alteró el maestro')
        take['master']['shaAfter'] = after
        take['images'] = {p.name: digest(p) for p in sorted(folder.glob('*.png'))}
        take['status'] = 'calibration' if quality == 'calibration' else 'complete'
        take['finished'] = datetime.now(timezone.utc).isoformat()
        write(folder/'take.json', take)
        print(take['status'], folder, flush=True)
    except BaseException as error:
        take['status'], take['error'] = 'incomplete', f'{type(error).__name__}: {error}'
        take['master']['shaAfter'] = digest(master)
        write(folder/'take.json', take)
        raise


if __name__ == '__main__':
    if '--' in sys.argv:
        folder, job, backend, quality, wanted = sys.argv[sys.argv.index('--')+1:]
        wanted = [x for x in wanted.split(',') if x]
        folder = Path(folder)
        if job == 'masks':
            run_masks(folder, backend, quality, wanted)
        elif job == 'diagnostics':
            run_diagnostics(folder, backend, quality, wanted)
        else:
            run_proposal(folder, job, backend, quality, wanted)
    else:
        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument('version')
        cli.add_argument('--quality', choices=['calibration', 'review'], required=True)
        cli.add_argument('--proposals', nargs='+', choices=list(PROPOSALS), default=list(PROPOSALS))
        cli.add_argument('--shots', nargs='+', choices=list(config('common.json')['shots']))
        cli.add_argument('--diagnostics', action='store_true', help='Cebra, luz rasante y barrido de cristales')
        cli.add_argument('--note', default='')
        args = cli.parse_args()
        require(re.fullmatch(r'v\d{3,}', args.version), 'Versión no válida')
        study(args.version, args.quality, args.proposals, args.shots or [], args.diagnostics, args.note)
