"""Diagnóstico de la aleta trasera por ablación, E.2.1-C.3: un factor cada vez.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/rear_arch_ablation.py <toma> [take-NN para reanudar]

Construye el carro en memoria y usa la B3 congelada de la toma indicada: entre casos solo cambia
el factor declarado. No guarda ningún maestro. Crea validation/rear-fender-refinement/diagnosis/take-NN.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ASSET = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ASSET/'validation'), str(HERE)]
from build_automobile import BLENDER, allocate, digest, require, write
import hood
import lighting

LIGHTS = ('b3_corner_wrap', 'b3_door_field', 'b3_shoulder_line', 'b3_sill_line', 'b3_roof_edge', 'b3_floor_bounce')
OPTICS = {
    'control': 'Sin cambios',
    'geometric-normals': 'Sin la transferencia de normales personalizadas',
    'smooth-paint': 'Rugosidad 0,15 en la pintura', 'rough-paint': 'Rugosidad 0,60 en la pintura',
    **{'only-'+k[3:]: f'Solo la fuente {k}' for k in LIGHTS},
    **{'no-'+k[3:]: f'Sin la fuente {k}' for k in LIGHTS[:3]},
}
CONTROL = {k: OPTICS[k] for k in ('control', 'smooth-paint')}
CASES = {
    'v024': ('v024', OPTICS),
    'v024-no-relief': ('v024 sin el anillo del paso trasero: la piel de origen', CONTROL),
    'v024-soft-relief': ('v024 con el anillo a la mitad de altura', CONTROL),
    'r1': ('R1 completo', CONTROL), 'r2': ('R2 completo', CONTROL), 'r3': ('R3 completo', CONTROL),
}
# rear_end_ablation.py (E.2.1-C.4) cambia estos valores, los de arriba y prepare.
BASE, STUDY = 'v024', 'rear_arch'
PERCENT = 60
SHOTS = {'concept': 'e1_concept', 'rear-quarter': 'e21d_rear_quarter', 'haunch': 'e21e_haunch', 'arch': 'e21e_arch'}


def relief(share):
    """Deja el anillo del paso trasero en esa fracción de su altura."""
    import numpy as np
    import surface
    sculpt = surface.sculpt

    def partial(point, *args, **options):
        made = sculpt(point, *args, **options)
        return type(point)(np.asarray(point)+share*(np.asarray(made)-np.asarray(point))) if point[1] > 0 else made
    surface.sculpt = partial


def prepare(key, change):
    import rear_fender
    rear_fender.REAR_FENDER_DESIGN = key
    if change:
        relief(0 if change == 'no-relief' else .5)


def run(folder, case):
    import bpy
    import numpy as np
    key, _, change = case.partition('-')
    prepare(key, change)
    import body
    import flank
    import geometry
    import refinement
    import studio
    import validate_geometry as geo
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    d, h, c = (geo.read(k) for k in ('dimensions', 'hardpoints', 'cameras'))
    w, v, e, p = geo.geometry(d, h)
    for side in ('Left', 'Right'):
        key = 'rear'+side+'WheelCenter'
        x, _, z = p[key]
        p[key] = x, d['variants'][hood.WHEELBASE]['rearAxleY'], z
    car = geometry.link('automobile_b')
    groups = {k: geometry.link(k, parent=car) for k in ('body', 'glass', 'wheels', 'lighting', 'interior', 'anchors')}
    geometry.link('optical_anchor', None, groups['anchors'], p['opticalAnchor'])
    body.build(groups, h, w, v, e, p)
    geometry.wheels(groups, p, w, v)
    studio.setup(scene, c)
    lock = json.loads((folder/'frozen-b3.json').read_text())
    flank.stage(scene, json.loads((HERE/STUDY/'common.json').read_text()), 'OPTIX', 'calibration', 'b3', lock['strikes'])
    shell = scene.objects['body_shell']
    normals = shell.modifiers['skin_normals']
    rough = bpy.data.materials['mat_e1_body_paint'].node_tree.nodes['Principled BSDF'].inputs['Roughness']
    rough_was = rough.default_value
    lamps, rows = {o: o.hide_render for o in scene.objects if o.type == 'LIGHT' and o.name.startswith('b3_')}, []
    for optic in CASES[case][1]:
        normals.show_render = normals.show_viewport = optic != 'geometric-normals'
        rough.default_value = {'smooth-paint': .15, 'rough-paint': .60}.get(optic, rough_was)
        for lamp, hidden in lamps.items():
            lamp.hide_render = hidden or optic.startswith('only-') and lamp.name != 'b3_'+optic[5:] or lamp.name == 'b3_'+optic[3:] and optic.startswith('no-')
        bpy.context.view_layer.update()
        rows += [lighting.shoot(scene, folder, f'{case}--{optic}', k, cam, PERCENT) for k, cam in SHOTS.items()]
    # Máscaras con el mismo formato que hood.run_regions.
    names = sorted(o.name for o in scene.objects if o.type == 'MESH')
    for i, name in enumerate(names):
        scene.objects[name].pass_index = i+1
    paint = [m.name for m in bpy.data.materials]
    for i, name in enumerate(paint):
        bpy.data.materials[name].pass_index = i+1
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = 1, False, False
    layer = bpy.context.view_layer
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = layer.use_pass_material_index = True
    for k, cam in SHOTS.items():
        extra = lighting.shoot(scene, folder, 'mask-'+case, k, cam, PERCENT)
        (folder/extra['file']).unlink()
        data = refinement.layered(scene, folder, f'{case}-{k}', dict(position=['Position.X', 'Position.Y', 'Position.Z'], normal=['Normal.X', 'Normal.Y', 'Normal.Z'],
                                                                     part=['Object Index.X'], material=['Material Index.X']))
        np.savez_compressed(folder/f'region-{case}-{k}.npz', position=data['position'].astype(np.float32), normal=data['normal'].astype(np.float16),
                            part=np.rint(data['part'][..., 0]).astype(np.uint16), material=np.rint(data['material'][..., 0]).astype(np.uint16))
    write(folder/f'job-regions-{case}.json', dict(objects=names, materials=paint))
    write(folder/f'case-{case}.json', dict(case=case, note=CASES[case][0], optics=CASES[case][1], shots=rows))


def main(take, resume=None):
    from importlib import import_module
    study, report = import_module(STUDY), import_module(STUDY+'_report')
    setup, own = getattr(study, 'study', study), STUDY+'_ablation'
    root, _ = allocate(BASE, read_only=True)
    base = root/'validation'/setup.FAMILY/'diagnosis'
    folder = base/resume if resume else hood.fresh(base, 'take')
    light = root/'validation'/setup.FAMILY/'takes'/take/'frozen-b3.json'
    if not resume:
        (folder/'frozen-b3.json').write_bytes(light.read_bytes())
    # Al reanudar solo se calculan los casos que no terminaron.
    pending = [k for k in CASES if not (folder/f'case-{k}.json').is_file()]

    def launch(case):
        log = folder/f'case-{case}.log'
        with log.open('w') as stream:
            code = subprocess.run([BLENDER, '--background', '--factory-startup', '--debug-cycles', '--python-exit-code', '1', '--python', HERE/f'{own}.py',
                                   '--', folder, case], stdout=stream, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        text = log.read_text(errors='replace')
        require(code == 0, f'{case}: {text[-900:]}')
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(traces and all('RTX 5050 Laptop GPU' in x and '(OPTIX)' in x.upper() for x in traces), f'GPU sin verificar en {case}')
        print(case, flush=True)
    with ThreadPoolExecutor(hood.WORKERS) as pool:
        list(pool.map(launch, pending))
    write(folder/'diagnosis.json', dict(schemaVersion=1, phase=setup.PHASE, light=dict(take=take, sha256=digest(folder/'frozen-b3.json')),
                                        cases={k: v[0] for k, v in CASES.items()}, optics=OPTICS, shots=SHOTS, metrics=report.ablation(folder, CASES, SHOTS),
                                        scripts=dict(setup.sources(), **{f'scripts/studies/{k}.py': digest(HERE/f'{k}.py') for k in ('rear_arch_ablation', own, STUDY+'_report')})))
    print(folder)


if __name__ == '__main__':
    if '--' in sys.argv:
        run(Path(sys.argv[-2]), sys.argv[-1])
    else:
        main(*sys.argv[1:3])
