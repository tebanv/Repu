"""Cámaras de la lámina y estudio neutro de diagnóstico."""
import bpy
from math import pi
from mathutils import Vector
from geometry import link, box
from validate_cameras import optics


def activate(scene, cam):
    scene.camera = cam
    scene.objects['curb_provisional'].hide_render = cam.data.type == 'ORTHO'
    scene.render.resolution_x, scene.render.resolution_y = cam['pixels']
    scene.render.resolution_percentage = 100
    bpy.context.view_layer.update()


def setup(scene, data):
    def camera(name, position, target, pixels):
        cam = link(name, bpy.data.cameras.new(name), pos=position, group='cameras')
        cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_start, cam.data.clip_end = data['clipMeters']
        cam['pixels'] = pixels
        return cam

    for key, family in data['families'].items():
        optical = optics(family, True)
        for pose in data['cameras']:
            if pose['pose'] != family['pose']:
                continue
            suffix = {'tabletPortrait': '_tablet', 'compactLandscape': '_compact'}.get(key, '')
            cam = camera(pose['cameraId']+suffix, pose['position'], pose['target'], family['masterPixels'])
            cam['family'], cam['scene'] = key, pose['scene']
            cam.data.sensor_fit = family['sensorFit']
            cam.data.sensor_width, cam.data.sensor_height = optical['sensorMm']
            cam.data.shift_x, cam.data.shift_y = optical['shift']
            cam.data.lens = family['focalLengthMm']
    for name, loc, width in [('left', (8, 0, .73), 1960), ('front', (0, -8, .73), 1100),
                             ('rear', (0, 8, .73), 1100), ('top', (0, 0, 8), 1960)]:
        cam = camera('study_'+name, loc, (0, 0, .73), [width, 1000])
        cam.data.type, cam.data.ortho_scale = 'ORTHO', width/400
        if name == 'top':
            cam.rotation_euler = (0, 0, pi/2)
    camera('study_rear_quarter', (5.4, 6.7, 2.35), (0, .16, .74), [1920, 1080]).data.lens = 63
    box('floor', None, (0, 0, -.001), (180, 180, .002), .32, group='environment')
    box('curb_provisional', None, (-2, 0, .055), (.27, 95, .11), .44, bevel=.02, group='environment')
    key = link('area_key', bpy.data.lights.new('area_key', 'AREA'), pos=(2.35, -2.5, 5.7), group='environment')
    key.data.shape, key.data.size, key.data.size_y, key.data.energy = 'RECTANGLE', 5, 1.7, 585
    key.rotation_euler = (-key.location).to_track_quat('-Z', 'Y').to_euler()
    scene.world = bpy.data.worlds.new('studio')
    if not scene.world.node_tree:
        scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (.52, .52, .52, 1)
    bg.inputs['Strength'].default_value = .65
    print("Motor", flush=True)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 40
    scene.cycles.seed = 17
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    print("Cámaras", flush=True)
    activate(scene, bpy.data.objects['cam_01_desktop'])
