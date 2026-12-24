"""Diagnóstico de S1 y de la mancha móvil por ablación, E.2.1-A.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/hood_ablation.py

Construye el carro en memoria y cambia un factor cada vez, sobre v020 y sobre H2. Rayos, luces,
materiales y render son los de B3 a calidad de calibración. No guarda ningún maestro. Crea
validation/hood-refinement/diagnosis/take-NN con las imágenes, las máscaras y diagnosis.json.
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

CASES = {
    'control': 'v020 sin cambios',
    'no-rib': 'Sin nervio: relieve de las columnas interiores y pliegue a cero',
    'no-crease': 'Con nervio, sin su pliegue',
    'tight-cowl': 'Con el nervio de v020 y llegada tensa al parabrisas',
    'no-rib-tight-cowl': 'Sin nervio y con llegada tensa',
    'geometric-normals': 'v020 sin la transferencia de normales personalizadas',
    'smooth-paint': 'v020 con rugosidad 0,15 en la pintura',
    'only-streak': 'v020 solo con la fuente b3_hood_streak',
    'no-streak': 'v020 sin la fuente b3_hood_streak',
    'no-field': 'v020 sin la fuente b3_hood_field',
    'h2': 'Diseño H2 completo',
    'h2-wide-cowl': 'H2 con la fila 5 y el pliegue de base de v020',
    'h2-low-flank': 'H2 con el flanco hundido de v020',
}
SHOTS = {'concept': 'e1_concept', 'front-detail': 'e1_front_detail', '01-mobile': 'cam_01_mobile'}


def design(surface, case):
    if case.startswith('h2'):
        row = dict(surface.HOODS['h2'])
        if case == 'h2-wide-cowl':
            columns = row.pop('reach')['columns']
            row.update(width=row['width'] | {5: columns}, grow=(*row['grow'], .6), cowl=.75)
        if case == 'h2-low-flank':
            row.update(drop=(0, 0, 0, -.008, -.018, -.014, -.007, -.002), lift={})
        return row
    row = dict(surface.HOODS['v020'])
    if case.startswith('no-rib'):
        row.update(drop=(0, 0, 0, -.008, -.018, -.014, -.007, -.002), crease=(0, 0, 0, 0))
    if case == 'no-crease':
        row.update(crease=(0, 0, 0, 0))
    if case.endswith('tight-cowl'):
        columns = surface.HOOD_WIDTH[5]
        row.update(width={k: v for k, v in surface.HOOD_WIDTH.items() if k < 5}, reach=dict(at=.55, bulge=.004, columns=columns), cowl=1)
    return row


def run(folder, case):
    import bpy
    import numpy as np
    import surface
    surface.HOODS['ablation'], surface.HOOD_DESIGN = design(surface, case), 'ablation'
    import body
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
    common = lighting.config('common.json')
    lighting.prepare(scene, common, 'OPTIX', 'calibration')
    refinement.rig(scene, refinement.config('b3-magnetic-graphite.json'))
    if case == 'geometric-normals':
        shell = scene.objects['body_shell']
        shell.modifiers.remove(shell.modifiers['skin_normals'])
    if case == 'smooth-paint':
        bpy.data.materials['mat_e1_body_paint'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .15
    lamps = [o for o in scene.objects if o.type == 'LIGHT' and o.name.startswith('b3_')]
    for lamp in lamps:
        if case == 'only-streak':
            lamp.hide_render = lamp.name != 'b3_hood_streak'
        elif case in ('no-streak', 'no-field'):
            lamp.hide_render = lamp.name == 'b3_hood_'+case[3:]
    rows = [lighting.shoot(scene, folder, case, k, cam, 40) for k, cam in SHOTS.items()]
    # Máscara del capó con la misma malla y el mismo encuadre.
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.use_adaptive_sampling = 1, False, False
    layer = bpy.context.view_layer
    layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = True
    scene.objects['body_shell'].pass_index = 1
    for k, cam in SHOTS.items():
        extra = lighting.shoot(scene, folder, 'mask-'+case, k, cam, 40)
        (folder/extra['file']).unlink()
        data = refinement.layered(scene, folder, f'{case}-{k}', dict(position=['Position.X', 'Position.Y', 'Position.Z'],
                                                                     normal=['Normal.X', 'Normal.Y', 'Normal.Z'], part=['Object Index.X']))
        np.savez(folder/f'region-{case}-{k}.npz', position=data['position'].astype(np.float32), normal=data['normal'].astype(np.float16),
                 shell=data['part'][..., 0] > .5)
    write(folder/f'case-{case}.json', dict(case=case, note=CASES[case], shots=rows))


def main():
    root, _ = allocate('v020', read_only=True)
    folder = hood.fresh(root/'validation/hood-refinement/diagnosis', 'take')

    def launch(case):
        log = folder/f'case-{case}.log'
        with log.open('x') as stream:
            code = subprocess.run([BLENDER, '--background', '--factory-startup', '--debug-cycles', '--python-exit-code', '1', '--python', Path(__file__).resolve(),
                                   '--', folder, case], stdout=stream, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
        text = log.read_text(errors='replace')
        require(code == 0, f'{case}: {text[-900:]}')
        traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
        require(traces and all('RTX 5050 Laptop GPU' in x and '(OPTIX)' in x.upper() for x in traces), f'GPU sin verificar en {case}')
        print(case, flush=True)
    with ThreadPoolExecutor(hood.WORKERS) as pool:
        list(pool.map(launch, CASES))
    import hood_report
    write(folder/'diagnosis.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-A', cases=CASES, shots=SHOTS, metrics=hood_report.ablation(folder, CASES, SHOTS),
                                        scripts=dict(hood.sources(), **{'scripts/studies/hood_ablation.py': digest(Path(__file__))})))
    print(folder)


if __name__ == '__main__':
    if '--' in sys.argv:
        run(Path(sys.argv[-2]), sys.argv[-1])
    else:
        main()
