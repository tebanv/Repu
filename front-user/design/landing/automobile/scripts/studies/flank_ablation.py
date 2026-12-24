"""Diagnóstico de S4 por ablación, E.2.1-B: un factor cada vez, sobre v021 y sobre D2.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/flank_ablation.py [take-NN para reanudar]

Construye el carro en memoria. Rayos, luces, materiales y render son los de B3 a calidad de
calibración. No guarda ningún maestro. Los casos de luz, pintura y exposición de un mismo diseño
comparten proceso, porque no cambian la malla. Crea validation/flank-refinement/diagnosis/take-NN.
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

SIDE = ('b3_door_field', 'b3_shoulder_line', 'b3_sill_line', 'b3_side_sheen')
OPTICS = {
    'control': 'Sin cambios',
    'geometric-normals': 'Sin la transferencia de normales personalizadas',
    'smooth-paint': 'Rugosidad 0,15 en la pintura',
    **{'only-'+k[3:]: f'Solo la fuente {k}' for k in SIDE},
    **{'no-'+k[3:]: f'Sin la fuente {k}' for k in SIDE},
    'ev-minus': 'Exposición −1 EV', 'ev-plus': 'Exposición +1 EV',
}
CASES = {
    'v021': ('v021', OPTICS),
    'v021-no-lip': ('v021 sin el resalte del estribo', {'control': ''}),
    'v021-no-crease': ('v021 sin dureza en el pliegue', {'control': ''}),
    'v021-shallow': ('v021 con el valle de las puertas 26 mm menos hondo', {'control': ''}),
    'v021-shallow-no-lip': ('v021 con el valle menos hondo y sin resalte', {'control': ''}),
    'd2': ('D2 completo', {k: v for k, v in OPTICS.items() if k in ('control', 'smooth-paint', 'ev-minus', 'ev-plus') or k.startswith('only')}),
    'd2-lip': ('D2 con el resalte de v021', {'control': ''}),
    'd2-valley': ('D2 con el valle de v021', {'control': ''}),
}
# El hueco del estribo mide pocos píxeles: a 40 % no se resuelve.
PERCENT = 80
SHOTS = {'concept': 'e1_concept', '01-mobile': 'cam_01_mobile', 'front-quarter': 'e21b_front_quarter'}


def design(surface, case):
    row = dict(surface.FLANKS[case.split('-')[0]])
    lines = surface.LINES
    if 'no-lip' in case:
        row['bulge'] = 0
    if case == 'v021-no-crease':
        old = lines['crease']
        row['crease'] = dict(y=surface.KEYS, x=old[4], z=old[5], hard=0)
    if 'shallow' in case:
        # Las cuatro estaciones centrales de la fila «face»: el valle queda a unos 18 mm del pliegue.
        x = tuple(max(a, .868) for a in lines['face'][4])
        row['face'] = dict(y=surface.KEYS, x=(*lines['face'][4][:2], *x[2:5], *lines['face'][4][5:]), z=lines['face'][5])
    if case == 'd2-lip':
        row['bulge'] = .022
    if case == 'd2-valley':
        del row['face'], row['ledge']
    return row


def run(folder, case):
    import bpy
    import numpy as np
    import surface
    surface.FLANKS['ablation'], surface.FLANK_DESIGN = design(surface, case), 'ablation'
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
    lighting.prepare(scene, lighting.config('common.json'), 'OPTIX', 'calibration')
    flank.cameras(json.loads(flank.CONFIG.read_text()))
    refinement.rig(scene, refinement.config('b3-magnetic-graphite.json'))
    shell = scene.objects['body_shell']
    normals = shell.modifiers['skin_normals']
    rough = bpy.data.materials['mat_e1_body_paint'].node_tree.nodes['Principled BSDF'].inputs['Roughness']
    rough_was, view = rough.default_value, scene.view_settings
    lamps = {o: o.hide_render for o in scene.objects if o.type == 'LIGHT' and o.name.startswith('b3_')}
    rows = []
    for optic in CASES[case][1]:
        normals.show_render = normals.show_viewport = optic != 'geometric-normals'
        rough.default_value = .15 if optic == 'smooth-paint' else rough_was
        view.exposure = {'ev-minus': -1, 'ev-plus': 1}.get(optic, 0)
        for lamp, hidden in lamps.items():
            lamp.hide_render = (hidden or optic.startswith('only-') and lamp.name != 'b3_'+optic[5:]
                                or optic.startswith('no-') and lamp.name == 'b3_'+optic[3:])
        bpy.context.view_layer.update()
        rows += [lighting.shoot(scene, folder, f'{case}--{optic}', k, cam, PERCENT) for k, cam in SHOTS.items()]
    for lamp, hidden in lamps.items():
        lamp.hide_render = hidden
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = 1, False, False
    layer = bpy.context.view_layer
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = True
    shell.pass_index = 1
    for k, cam in SHOTS.items():
        extra = lighting.shoot(scene, folder, 'mask-'+case, k, cam, PERCENT)
        (folder/extra['file']).unlink()
        data = refinement.layered(scene, folder, f'{case}-{k}', dict(position=['Position.X', 'Position.Y', 'Position.Z'],
                                                                     normal=['Normal.X', 'Normal.Y', 'Normal.Z'], part=['Object Index.X']))
        np.savez(folder/f'region-{case}-{k}.npz', position=data['position'].astype(np.float32), normal=data['normal'].astype(np.float16),
                 shell=data['part'][..., 0] > .5)
    write(folder/f'case-{case}.json', dict(case=case, note=CASES[case][0], optics=CASES[case][1], shots=rows))


def main(resume=None):
    root, _ = allocate('v021', read_only=True)
    base = root/'validation/flank-refinement/diagnosis'
    folder = base/resume if resume else hood.fresh(base, 'take')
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
    import flank
    import flank_report
    write(folder/'diagnosis.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-B', cases={k: v[0] for k, v in CASES.items()}, optics=OPTICS, shots=SHOTS,
                                        metrics=flank_report.ablation(folder, CASES, SHOTS), scripts=dict(flank.sources(), **{f'scripts/studies/{k}.py': digest(HERE/f'{k}.py') for k in ('flank_ablation', 'flank_report')})))
    print(folder)


if __name__ == '__main__':
    if '--' in sys.argv:
        run(Path(sys.argv[-2]), sys.argv[-1])
    else:
        main(*sys.argv[1:2])
