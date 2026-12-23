"""Puesta en escena nocturna provisional de D.3. Materiales y luz fijos para todas las tomas.

No sustituye los materiales ni los estados de luz de E. Trabaja sobre la escena
abierta en memoria: los tonos de arcilla de D.2 identifican cada acabado.
"""
import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from geometry import link
from panels import fair, panes

# Tono de arcilla → color lineal, metal, rugosidad, barniz, rugosidad del barniz.
FINISH = {
    '0.5': ((.026, .041, .079), .75, .43, .55, .13),     # pintura azul grafito satinada
    '0.42': ((.026, .041, .079), .75, .43, .55, .13),    # manijas
    '0.115': ((.004, .005, .007), 0, .035, 0, 0),      # cristal ahumado, opaco en D.3
    '0.05': ((.004, .005, .007), 0, .06, 0, 0),        # lente
    '0.045': ((.007, .008, .010), 0, .22, 0, 0),       # negro brillante
    '0.07': ((.013, .014, .017), 0, .42, 0, 0),        # plástico técnico
    '0.072': ((.012, .012, .013), 0, .72, 0, 0),       # caucho
    '0.056': ((.008, .008, .009), 0, .60, 0, 0),
    '0.1': ((.012, .013, .016), .5, .40, 0, 0),
    '0.11': ((.016, .017, .020), .3, .35, 0, 0),
    '0.13': ((.014, .015, .018), .3, .30, 0, 0),
    '0.17': ((.010, .010, .012), 0, .60, 0, 0),
    '0.2': ((.10, .10, .11), 1, .35, 0, 0),            # tornillos y láminas
    '0.24': ((.32, .34, .38), 1, .16, 0, 0),           # módulos del faro
    '0.39': ((.52, .54, .58), 1, .24, 0, 0),           # borde del rin
    '0.44': ((.52, .54, .58), 1, .24, 0, 0),           # palas
}
# Nombre, posición, destino, tamaño, vatios, color. Vistas solo en reflejos.
LIGHTS = [
    ('night_roof_strip', (.35, .5, 4.2), (.35, .5, 0), (.35, 6.5), 90, (.80, .90, 1)),
    ('night_side_box', (7.0, 8.0, 2.4), (.6, .2, .8), (6.0, 1.7), 300, (.68, .82, 1)),
    ('night_rear_side_box', (8.6, -8.2, 2.2), (.8, .8, .7), (3.6, 1.2), 110, (.68, .82, 1)),
    ('night_front_box', (-5.0, -8.5, 2.6), (0, -1.9, .7), (7.5, .9), 190, (.68, .82, 1)),
    ('night_rim', (-5.0, 5.0, 3.4), (0, .8, .9), (5.0, .3), 36, (.60, .78, 1)),
    ('night_shoulder', (5.0, 1.6, 4.6), (.8, .6, .8), (.5, 5.0), 60, (.78, .88, 1)),
    # Frente al costado: solo se refleja en el perfil.
    ('night_profile_box', (14.0, 0, 2.6), (.8, 0, .8), (11.0, 1.8), 230, (.68, .82, 1)),
    # Tiras que dibujan la inclinación de parabrisas y ventanillas.
    ('night_windshield_strip', (-2.5, 1.4, 4.2), (0, -.6, 1.2), (.16, 5.0), 5, (.80, .90, 1)),
    ('night_window_strip', (2.3, 5.4, 4.2), (.7, .3, 1.2), (.16, 5.0), 5, (.80, .90, 1)),
]
# Color del horizonte. El suelo se funde con él para no dibujar una línea dura.
HORIZON = (.011, .021, .046, 1)


def principled(material, color, metallic, roughness, coat=0, coat_roughness=0):
    shader = material.node_tree.nodes['Principled BSDF']
    for key, value in [('Base Color', (*color, 1)), ('Metallic', metallic), ('Roughness', roughness),
                       ('Coat Weight', coat), ('Coat Roughness', coat_roughness)]:
        shader.inputs[key].default_value = value
    return shader


def separate(scene, names, title):
    """Material propio para piezas que en arcilla compartían tono."""
    chosen = [ob for ob in scene.objects if ob.type == 'MESH' and ob.name.startswith(names)]
    material = chosen[0].data.materials[0].copy()
    material.name = title
    for ob in chosen:
        ob.data.materials[0] = material
    return material


def pavement(material):
    """Asfalto húmedo: charcos lisos entre zonas ásperas."""
    tree = material.node_tree
    shader = principled(material, (.012, .014, .018), 0, .4)
    place = tree.nodes.new('ShaderNodeTexCoord')
    patches, grain = (tree.nodes.new('ShaderNodeTexNoise') for _ in range(2))
    patches.inputs['Scale'].default_value, patches.inputs['Detail'].default_value = .55, 4
    grain.inputs['Scale'].default_value, grain.inputs['Detail'].default_value = 85, 3
    wet = tree.nodes.new('ShaderNodeMapRange')
    for key, value in [('From Min', .40), ('From Max', .62), ('To Min', .10), ('To Max', .42)]:
        wet.inputs[key].default_value = value
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .16, .004
    for noise in (patches, grain):
        tree.links.new(place.outputs['Object'], noise.inputs['Vector'])
    tree.links.new(patches.outputs[0], wet.inputs['Value'])
    # A lo lejos el asfalto se vuelve uniforme; los charcos en rasante parecían olas.
    reach, near = tree.nodes.new('ShaderNodeVectorMath'), tree.nodes.new('ShaderNodeMapRange')
    reach.operation = 'LENGTH'
    for key, value in [('From Min', 5), ('From Max', 14), ('To Min', 0), ('To Max', 1)]:
        near.inputs[key].default_value = value
    blend = tree.nodes.new('ShaderNodeMix')
    blend.inputs['B'].default_value = .46
    tree.links.new(place.outputs['Object'], reach.inputs[0])
    tree.links.new(reach.outputs['Value'], near.inputs['Value'])
    tree.links.new(near.outputs['Result'], blend.inputs['Factor'])
    tree.links.new(wet.outputs['Result'], blend.inputs['A'])
    tree.links.new(blend.outputs['Result'], shader.inputs['Roughness'])
    haze, fade = tree.nodes.new('ShaderNodeEmission'), tree.nodes.new('ShaderNodeMapRange')
    haze.inputs['Color'].default_value = HORIZON
    fade.interpolation_type = 'SMOOTHSTEP'
    for key, value in [('From Min', 4), ('From Max', 17), ('To Min', 0), ('To Max', 1)]:
        fade.inputs[key].default_value = value
    mixer = tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(reach.outputs['Value'], fade.inputs['Value'])
    tree.links.new(fade.outputs['Result'], mixer.inputs[0])
    tree.links.new(shader.outputs[0], mixer.inputs[1])
    tree.links.new(haze.outputs[0], mixer.inputs[2])
    tree.links.new(mixer.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
    tree.links.new(grain.outputs[0], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])


def sky(world):
    """Fondo azul noche, algo más claro en el horizonte."""
    tree = world.node_tree
    place, split = tree.nodes.new('ShaderNodeTexCoord'), tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0, HORIZON
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = .42, (.0018, .0034, .0085, 1)
    background = tree.nodes['Background']
    background.inputs['Strength'].default_value = 1
    tree.links.new(place.outputs['Generated'], split.inputs[0])
    tree.links.new(split.outputs['Z'], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], background.inputs['Color'])


def glaze(scene):
    """Vidrios de un maestro anterior a v020. Los nuevos ya salen sombreados del generador."""
    return {key: json.loads(parts[0]['glassFit']) if 'glassFit' in parts[0] else fair(parts)
            for key, parts in panes(scene.objects).items()}


def hero(scene):
    """Tres cuartos de la lámina conceptual y detalle del paso trasero. Solo de estudio."""
    for name, position, target, lens in [('study_concept', (4.55, -6.1, 1.05), (.05, -.12, .66), 58),
                                         ('study_rear_arch', (4.6, 5.6, 1.5), (.82, 1.62, .52), 125)]:
        cam = link(name, bpy.data.cameras.new(name), pos=position, group='cameras')
        cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens, cam['pixels'] = lens, [1920, 1080]


def fingerprint(scene):
    """Todo lo que debe permanecer fijo entre tomas y batallas."""
    def digits(values):
        return [round(float(x), 5) for x in values]

    state = dict(lights={}, cameras={}, materials={}, wheels={})
    for ob in scene.objects:
        place = [x for row in ob.matrix_world for x in row]
        if ob.type == 'LIGHT' and not ob.hide_render:
            state['lights'][ob.name] = digits(place+[ob.data.energy, ob.data.size, ob.data.size_y, *ob.data.color])
        elif ob.type == 'CAMERA':
            state['cameras'][ob.name] = digits(place+[ob.data.lens, ob.data.shift_x, ob.data.shift_y])
        elif ob.type == 'MESH' and ob.name.startswith('wheel_'):
            state['wheels'][ob.name] = [len(ob.data.vertices), *digits(ob.dimensions), ob.data.materials[0].name]
    for material in bpy.data.materials:
        if material.node_tree and 'Principled BSDF' in material.node_tree.nodes:
            shader = material.node_tree.nodes['Principled BSDF']
            values = []
            for socket in shader.inputs:
                value = getattr(socket, 'default_value', 0)
                values += list(value) if hasattr(value, '__len__') else [value]
            state['materials'][material.name] = digits(values)
    state['render'] = [scene.cycles.samples, scene.cycles.seed, scene.cycles.max_bounces,
                       scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure]
    return state


def vertices(scene):
    """Huella de toda la malla guardada, para demostrar que vestir no la cambia."""
    total = hashlib.sha256()
    for ob in sorted((o for o in scene.objects if o.type == 'MESH'), key=lambda o: o.name):
        co = np.empty(len(ob.data.vertices)*3, np.float32)
        ob.data.vertices.foreach_get('co', co)
        total.update(ob.name.encode()+co.tobytes()+np.array(ob.matrix_world, np.float32).tobytes())
    return total.hexdigest()


def dress(scene):
    curb = separate(scene, ('curb_provisional',), 'night_curb')
    tail = separate(scene, ('light_tail_left', 'light_tail_right'), 'night_tail')
    for tone, values in FINISH.items():
        principled(bpy.data.materials['clay_'+tone], *values)
    principled(curb, (.022, .024, .028), 0, .62)
    pavement(bpy.data.materials['clay_0.32'])
    for material, color, power in [(bpy.data.materials['clay_0.76'], (.72, .88, 1), 9), (tail, (1, .006, .004), 1.7)]:
        shader = principled(material, (.02, .02, .02), 0, .3)
        shader.inputs['Emission Color'].default_value = (*color, 1)
        shader.inputs['Emission Strength'].default_value = power
    scene.objects['area_key'].hide_render = True
    for name, position, target, size, watts, color in LIGHTS:
        lamp = link(name, bpy.data.lights.new(name, 'AREA'), pos=position, group='environment')
        lamp.data.shape, (lamp.data.size, lamp.data.size_y) = 'RECTANGLE', size
        lamp.data.energy, lamp.data.color = watts, color
        way = Vector(target)-lamp.location
        lamp.rotation_euler = way.to_track_quat('-Z', 'Y').to_euler()
        lamp.visible_camera = False
    sky(scene.world)
    hero(scene)
    scene['glassReport'] = json.dumps(glaze(scene))
    scene.cycles.samples, scene.cycles.max_bounces = 512, 8
    scene.view_settings.look = 'AgX - Medium High Contrast'
