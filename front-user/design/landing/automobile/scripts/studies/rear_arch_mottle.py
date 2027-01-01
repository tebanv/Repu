"""Origen del moteado de la aleta trasera R2, E.2.1-C.3: un factor cada vez.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/rear_arch_mottle.py <set con r2 y r2c> <toma>

Abre los maestros experimentales sin guardarlos y usa la B3 congelada de la toma. Mide además, cara a
cara, cuánto se aparta la normal interpolada en cada diagonal de la normal de la superficie límite.
Crea validation/rear-fender-refinement/diagnosis/take-NN.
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
    'control': ('r2', 'R2'),
    'no-transfer': ('r2', 'Sin normales transferidas'),
    'fine-normals': ('r2', 'Solo normales de piel más densa'),
    'fine-mesh': ('r2', 'Solo malla visible más densa'),
    'fine-both': ('r2', 'Malla y normales más densas'),
    'same-diagonal': ('r2', 'Triangulada, misma diagonal'),
    'other-diagonal': ('r2', 'Triangulada, otra diagonal'),
    'corrected': ('r2c', 'R2 corregida, solo junto a la puerta'),
}
# Un proceso por grupo, para repartir el coste.
GROUPS = [('control', 'no-transfer', 'same-diagonal'), ('fine-normals', 'other-diagonal', 'corrected'), ('fine-mesh', 'fine-both')]
# Solo se calcula la aleta: fracción del cuadro de la cámara del labio.
BORDER = (.05, .72, .35, 1.0)


def dump(folder):
    """Piel evaluada con una subdivisión y con tres, para medir las normales fuera de Blender."""
    import bpy
    import numpy as np
    skin = bpy.data.objects['skin_reference']
    mod, was = skin.modifiers['surface'], skin.modifiers['surface'].levels
    out = {}
    for level in (1, 3):
        mod.levels = level
        bpy.context.view_layer.update()
        data = skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        v, n = np.empty(3*len(data.vertices)), np.empty(3*len(data.vertices))
        data.vertices.foreach_get('co', v)
        data.vertex_normals.foreach_get('vector', n)
        out.update({f'points{level}': v.reshape(-1, 3), f'normals{level}': n.reshape(-1, 3)})
        if level == 1:
            out['faces'] = np.array([p.vertices[:] for p in data.polygons])
    mod.levels = was
    np.savez_compressed(folder/'skin.npz', **out)


def normals(folder):
    """Error de la normal en el centro de cada cara, en grados, con cada diagonal."""
    import numpy as np
    import rear_arch_report as report
    d = np.load(folder/'skin.npz')
    v, n, f, fine, real = (d[k] for k in ('points1', 'normals1', 'faces', 'points3', 'normals3'))
    c = v[f].mean(1)
    near = (fine[:, 0] > .6) & (fine[:, 1] > .9) & (fine[:, 1] < 1.9)
    fine, real, out = fine[near], real[near], {}
    unit = lambda a: a/np.linalg.norm(a, axis=1, keepdims=True)
    d = c[:, 1]-report.door(c[:, 2])
    seam = report.seam(c[:, 2])-c[:, 1]
    skinned = (c[:, 0] > .6) & (c[:, 2] > .56) & (c[:, 2] < .86) & (np.hypot(c[:, 1]-report.AXLE, c[:, 2]-report.WHEEL) > .40)
    for name, zone in (('nextToDoor', skinned & (d > .02) & (d < .13)), ('nextToBumper', skinned & (seam > .02) & (seam < .13))):
        ids = np.nonzero(zone)[0]
        true = real[[np.argmin(((fine-q)**2).sum(1)) for q in c[ids]]]
        for key, (a, b) in (('currentDeg', (0, 2)), ('otherDeg', (1, 3))):
            gap = np.degrees(np.arccos(np.clip((unit(n[f[ids, a]]+n[f[ids, b]])*true).sum(1), -1, 1)))
            out.setdefault(name, dict(faces=len(ids)))[key] = dict(mean=round(float(gap.mean()), 3), p95=round(float(np.percentile(gap, 95)), 3))
    return out


def run(folder, cases):
    import bpy
    import flank
    scene, spec = bpy.context.scene, json.loads((HERE/'rear_arch/common.json').read_text())
    lock = json.loads((folder/'frozen-b3.json').read_text())
    flank.stage(scene, spec, 'OPTIX', 'review', 'b3', lock['strikes'])
    shell, skin = scene.objects['body_shell'], scene.objects['skin_reference']
    if 'control' in cases:
        dump(folder)
    draw = scene.render
    draw.use_border, draw.use_crop_to_border = True, False
    draw.border_min_x, draw.border_max_x, draw.border_min_y, draw.border_max_y = BORDER
    for case in cases:
        if case == 'corrected':
            continue
        clean = shell.modifiers['skin_normals']
        clean.show_render = clean.show_viewport = case != 'no-transfer'
        for ob, level in ((shell, 2 if case in ('fine-mesh', 'fine-both') else 1), (skin, 3 if case in ('fine-normals', 'fine-both') else 1)):
            ob.modifiers['surface'].levels = ob.modifiers['surface'].render_levels = level
        split = None
        if case.endswith('diagonal'):
            split = shell.modifiers.new('split', 'TRIANGULATE')
            split.quad_method = 'FIXED' if case == 'same-diagonal' else 'FIXED_ALTERNATE'
            shell.modifiers.move(len(shell.modifiers)-1, shell.modifiers.find('face_balance'))
        bpy.context.view_layer.update()
        lighting.shoot(scene, folder, case, 'lip', 'e21e_lip', 100)
        if split:
            shell.modifiers.remove(split)
    if cases == ['corrected']:
        lighting.shoot(scene, folder, 'corrected', 'lip', 'e21e_lip', 100)


def main(group, take):
    root, _ = allocate('v024', read_only=True)
    base = root/'validation/rear-fender-refinement'
    folder = hood.fresh(base/'diagnosis', 'take')
    (folder/'frozen-b3.json').write_bytes((base/'takes'/take/'frozen-b3.json').read_bytes())
    made = json.loads((base/'masters'/group/'set.json').read_text())['masters']

    def launch(cases):
        # La versión corregida es otro maestro y necesita su propio proceso.
        for own in (cases[:-1], cases[-1:]) if 'corrected' in cases else (cases,):
            design, log = CASES[own[0]][0], folder/f'case-{own[0]}.log'
            with log.open('x') as stream:
                code = subprocess.run([BLENDER, '--background', '--factory-startup', '--debug-cycles', base/'masters'/group/made[design]['file'], '--python-exit-code', '1',
                                       '--python', Path(__file__).resolve(), '--', folder, ','.join(own)], stdout=stream, stderr=subprocess.STDOUT,
                                      env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')).returncode
            text = log.read_text(errors='replace')
            require(code == 0, f'{own}: {text[-900:]}')
            traces = [x for x in text.splitlines() if 'Path tracing on:' in x]
            require(len(traces) == len(own) and all('RTX 5050 Laptop GPU' in x and '(OPTIX)' in x.upper() for x in traces), f'GPU sin verificar en {own}')
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(launch, GROUPS))
    import numpy as np
    import rear_arch
    import rear_arch_report as report
    region = np.load(base/'takes'/take/'region-r2-lip.npz')
    result = {k: dict(note=note, mottle=report.mottle(report.picture(folder, f'{k}-lip'), region)) for k, (_, note) in CASES.items()}
    write(folder/'diagnosis.json', dict(schemaVersion=1, phase='0.5.6-E.2.1-C.3', set=group, masters={k: made[k]['sha256'] for k in ('r2', 'r2c')}, light=dict(take=take, sha256=digest(folder/'frozen-b3.json')),
                                        cases=result, normals=normals(folder), images={p.name: digest(p) for p in sorted(folder.glob('*.png'))},
                                        scripts=dict(rear_arch.sources(), **{f'scripts/studies/{k}.py': digest(HERE/f'{k}.py') for k in ('rear_arch_mottle', 'rear_arch_report')})))
    print(folder, json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    if '--' in sys.argv:
        run(Path(sys.argv[-2]), sys.argv[-1].split(','))
    else:
        main(*sys.argv[1:3])
