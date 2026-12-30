"""Diagnóstico del frontal por ablación, E.2.1-C.1: un factor cada vez.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/bumper_ablation.py <toma> [take-NN para reanudar]

Construye el carro en memoria y usa la B3 congelada de la toma indicada: entre casos solo cambia
el factor declarado. No guarda ningún maestro. Los casos de luz, pintura y exposición de un mismo
diseño comparten proceso, porque no cambian la malla. Crea validation/bumper-refinement/diagnosis/take-NN.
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

FRONT = ('b3_front_wrap', 'b3_front_turn', 'b3_front_low', 'b3_corner_wrap', 'b3_lens_edge', 'b3_signature_off')
CYAN = ('b3_cyan_bridge', 'b3_cyan_lip', 'b3_cyan_fender')
OPTICS = {
    'control': 'Sin cambios',
    'no-cyan': 'Sin las tres fuentes cian',
    'geometric-normals': 'Sin la transferencia de normales personalizadas',
    'smooth-paint': 'Rugosidad 0,15 en la pintura', 'rough-paint': 'Rugosidad 0,60 en la pintura',
    **{'only-'+k[3:]: f'Solo la fuente {k}' for k in FRONT+CYAN},
    **{'no-'+k[3:]: f'Sin la fuente {k}' for k in FRONT},
    'ev-minus': 'Exposición −1 EV', 'ev-plus': 'Exposición +1 EV',
}
BASIC = {k: OPTICS[k] for k in ('control', 'no-cyan')}
CASES = {
    'v022': ('v022', OPTICS),
    'v022-openings': ('v022 con los huecos de P2, sin tocar la piel', BASIC),
    'v022-solid': ('v022 sin toma ni conductos', BASIC),
    'p1': ('P1 completo', BASIC),
    'p2': ('P2 completo', {k: v for k, v in OPTICS.items() if not k.startswith('no-') or k == 'no-cyan'}),
    'p2-plan': ('P2 con la planta de v022', BASIC),
    'p2-soft': ('P2 con quiebros blandos de 50 mm', BASIC),
    'p2-flush': ('P2 sin plano hundido', BASIC),
    'p2-no-funnel': ('P2 sin embudo en los conductos', BASIC),
    'p2-backing-fine': ('P2 con el fondo de la toma a 15 mm de paso en lugar de 60', BASIC),
    'p2-backing-upright': ('P2 con el fondo de la toma vertical', BASIC),
    'p3': ('P3 completo', BASIC),
    'p3-flat': ('P3 sin convexidad vertical ni avance en planta', BASIC),
}
PERCENT = 60
SHOTS = {'concept': 'e1_concept', '01-mobile': 'cam_01_mobile', 'quarter': 'e21c_quarter', 'anchor': 'e21c_anchor'}


def design(front, case):
    """Diseño del caso y si la piel conserva la forma de v022."""
    key, _, change = case.partition('-')
    if key == 'v022' and not change:
        return None, True
    row = dict(front.FRONTS['p2' if key == 'v022' else key])
    if change in ('openings', 'solid'):
        return {k: row[k] for k in ('intake', 'channel')}, True
    row.update({'plan': dict(plan=0), 'soft': dict(radius=(.05, .05), tight=.03), 'flush': dict(sink=0, tuck=.02),
                'flat': dict(crown=0, plan=0)}.get(change, {}))
    if change == 'no-funnel':
        del row['funnel']
    return row, False


def upright(mesh, height=.345):
    """Quita la inclinación del fondo: cada punto de su cara toma el avance que tiene a media altura."""
    import numpy as np
    face = [v for v in mesh.vertices if v.normal.y < -.5]
    level = sorted((v.co.x, v.co.y) for v in face if abs(v.co.z-height) < .025)
    require(len(level) > 8, 'Fondo de la toma sin muestras a media altura')
    for v in face:
        v.co.y = float(np.interp(v.co.x, *zip(*level)))
    mesh.update()


def run(folder, case):
    import bpy
    import numpy as np
    import front
    row, keep = design(front, case)
    front.FRONTS['ablation'], front.FRONT_DESIGN = row, 'ablation'
    if keep:
        front.shape = lambda points, *_: points
    import body
    import flank
    import geometry
    import refinement
    import studio
    import validate_geometry as geo
    if case == 'v022-solid':
        body.lower_front = lambda *_: None
    if case == 'p2-backing-fine':
        inlay = body.inlay
        body.inlay = lambda skin, name, *a, **k: inlay(skin, name, *a, **(dict(k, step=.015) if name == 'lower_intake' else k))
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
    if case == 'p2-backing-upright':
        upright(bpy.data.objects['lower_intake'].data)
    geometry.wheels(groups, p, w, v)
    studio.setup(scene, c)
    lock = json.loads((folder/'frozen-b3.json').read_text())
    flank.stage(scene, json.loads((HERE/'bumper/common.json').read_text()), 'OPTIX', 'calibration', 'b3', lock['strikes'])
    shell = scene.objects['body_shell']
    normals = shell.modifiers['skin_normals']
    rough = bpy.data.materials['mat_e1_body_paint'].node_tree.nodes['Principled BSDF'].inputs['Roughness']
    rough_was, view = rough.default_value, scene.view_settings
    lamps, rows = {o: o.hide_render for o in scene.objects if o.type == 'LIGHT' and o.name.startswith('b3_')}, []
    for optic in CASES[case][1]:
        normals.show_render = normals.show_viewport = optic != 'geometric-normals'
        rough.default_value = {'smooth-paint': .15, 'rough-paint': .60}.get(optic, rough_was)
        view.exposure = {'ev-minus': -1, 'ev-plus': 1}.get(optic, 0)
        for lamp, hidden in lamps.items():
            lamp.hide_render = (hidden or optic.startswith('only-') and lamp.name != 'b3_'+optic[5:] or optic.startswith('no-') and lamp.name == 'b3_'+optic[3:]
                                or optic == 'no-cyan' and lamp.name in CYAN)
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
    root, _ = allocate('v022', read_only=True)
    base = root/'validation/bumper-refinement/diagnosis'
    folder = base/resume if resume else hood.fresh(base, 'take')
    light = root/'validation/bumper-refinement/takes'/take/'frozen-b3.json'
    if not resume:
        (folder/'frozen-b3.json').write_bytes(light.read_bytes())
    # Al reanudar solo se calculan los casos que no terminaron.
    pending = [k for k in CASES if not (folder/f'case-{k}.json').is_file()]

    def launch(case):
        log = folder/f'case-{case}.log'
        with log.open('w') as stream:
            code = subprocess.run([BLENDER, '--background', '--factory-startup', '--debug-cycles', '--python-exit-code', '1', '--python', Path(__file__).resolve(),
                                   '--', folder, case], stdout=stream, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        text = log.read_text(errors='replace')
        require(code == 0, f'{case}: {text[-900:]}')
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(traces and all('RTX 5050 Laptop GPU' in x and '(OPTIX)' in x.upper() for x in traces), f'GPU sin verificar en {case}')
        print(case, flush=True)
    with ThreadPoolExecutor(hood.WORKERS) as pool:
        list(pool.map(launch, pending))
    import bumper
    import bumper_report
    write(folder/'diagnosis.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-C.1', light=dict(take=take, sha256=digest(folder/'frozen-b3.json')),
                                        cases={k: v[0] for k, v in CASES.items()}, optics=OPTICS, shots=SHOTS, metrics=bumper_report.ablation(folder, CASES, SHOTS),
                                        scripts=dict(bumper.sources(), **{f'scripts/studies/{k}.py': digest(HERE/f'{k}.py') for k in ('bumper_ablation', 'bumper_report')})))
    print(folder)


if __name__ == '__main__':
    if '--' in sys.argv:
        run(Path(sys.argv[-2]), sys.argv[-1])
    else:
        main(*sys.argv[1:3])
