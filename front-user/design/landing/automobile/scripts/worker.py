"""Proceso interno de Blender, invocado desde build_automobile.py."""
import sys
from pathlib import Path
import json
import bpy

sys.dont_write_bytecode = True
folder = Path(__file__).resolve().parent
sys.path[:0] = [str(folder), str(folder.parent/'validation')]
import body
import geometry
import studio
import validate_geometry as geo
import checks
import arch_checks

action, version, root, variant, *extra = sys.argv[sys.argv.index('--')+1:]
root = Path(root)
master = root/'blender'/version/f'automobile-b-clay-{version}.blend'
reports = root/'validation'/version
d, h, c = (geo.read(key) for key in ('dimensions', 'hardpoints', 'cameras'))
if any(item['schemaVersion'] != 3 for item in (d, h, c)):
    raise ValueError('Fuentes incompatibles')


def build(selected):
    print('Construcción', selected, flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene['wheelbaseVariant'], scene['sourceVersion'] = selected, version
    w, v, e, p = geo.geometry(d, h)
    for side in ('Left', 'Right'):
        key = 'rear'+side+'WheelCenter'
        x, y, z = p[key]
        p[key] = x, d['variants'][selected]['rearAxleY'], z
    car = geometry.link('automobile_b')
    groups = {key: geometry.link(key, parent=car)
              for key in ('body', 'glass', 'wheels', 'lighting', 'interior', 'anchors')}
    geometry.link('optical_anchor', None, groups['anchors'], p['opticalAnchor'])
    body.build(groups, h, w, v, e, p)
    geometry.wheels(groups, p, w, v)
    print('Evaluación', flush=True)
    studio.setup(scene, c)
    return scene


def save(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)


if action == 'build':
    scene = build(variant)
    print('Guardado', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True, check_existing=True)
    save(reports/'build.json', dict(blenderVersion=bpy.app.version_string, variant=variant))
elif action == 'validate':
    result = {}
    for selected in [variant]+[k for k in d['variants'] if k != variant]:
        scene = bpy.context.scene if selected == variant else build(selected)
        if scene['wheelbaseVariant'] != selected or scene['sourceVersion'] != version:
            raise ValueError('Versión de maestro incorrecta')
        result[selected] = checks.inspect(scene, d, h, c)
    study = root/'validation/wheel-arches/v010/study.json'
    if study.is_file():
        reference = json.loads(study.read_text())
        path = root.parents[1]/reference['log']
        if path.resolve() != path or path.parent.parent != study.parent:
            raise ValueError('Ruta de diagnóstico inválida')
        baseline = json.loads(path.with_name('baseline.json').read_text())
        result[variant]['baselineTests'] = arch_checks.regression(baseline)
    save(reports/extra[0], result)
elif action == 'render':
    backend, name, camera, output = extra
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = backend
    pref.refresh_devices()
    for device in pref.devices:
        device.use = device.type == backend and 'RTX 5050 Laptop GPU' in device.name
    enabled = [item.name for item in pref.devices if item.use]
    if len(enabled) != 1:
        raise RuntimeError(f'{backend} sin dispositivo exclusivo válido: {enabled}')
    scene = bpy.context.scene
    scene.cycles.device = 'GPU'
    scene.cycles.denoiser = 'OPTIX' if backend == 'OPTIX' else 'OPENIMAGEDENOISE'
    cam = bpy.data.objects[camera]
    studio.activate(scene, cam)
    scene.render.filepath = output
    bpy.ops.render.render(write_still=True)
    print('REPU_META', json.dumps(dict(cameraId=camera, scene=cam.get('scene'), family=cam.get('family'),
          pixels=list(cam['pixels']), samples=scene.cycles.samples, seed=scene.cycles.seed,
          color=scene.view_settings.view_transform, display=scene.display_settings.display_device,
          exposure=scene.view_settings.exposure, bounces=scene.cycles.max_bounces,
          denoiser=scene.cycles.denoiser, device=enabled[0], backend=backend)))
