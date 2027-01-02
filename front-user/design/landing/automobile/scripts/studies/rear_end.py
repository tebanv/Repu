"""Estudio E.2.1-C.4 del parachoques trasero: candidatos, luz congelada, diagnóstico y movimiento.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/rear_end.py masters
    python3 -B design/landing/automobile/scripts/studies/rear_end.py render set-01 --quality calibration --kinds mesh frozen
    python3 -B design/landing/automobile/scripts/studies/rear_end.py render set-01 --quality review

Es el procedimiento de rear_arch.py (E.2.1-C.3) con otra zona, otras cámaras y v025 como control. Añade una
rejilla de la zaga desarrollada por la planta. El nombre difiere del generador, rear_bumper.py, para no taparlo.
Láminas: rear_end_report.py.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]/'validation'), str(HERE)]
import rear_arch as study

study.hood.__file__ = __file__
study.PHASE = '0.5.6-E.2.1-C.4'
study.CONFIG = HERE/'rear_end/common.json'
study.DESIGNS, study.BASE = ['v025', 'rb1', 'rb2', 'rb3'], 'v025'
study.FAMILY, study.SWITCH, study.PREVIOUS = 'rear-bumper-refinement', 'REPU_REAR_BUMPER_DESIGN', 'rear-fender-refinement'
study.OWN = ('rear_end', 'rear_arch')


def measure(folder, subject):
    """Las mediciones anteriores y el avance de la piel a lo largo del contorno en planta, a pasos de 5 mm."""
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    import rear_bumper
    from surface import curve
    study.bumper.run_mesh(folder, subject)
    data = bpy.context.scene.objects['skin_reference'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    points, normals, faces = [v.co.copy() for v in data.vertices], [v.normal.copy() for v in data.vertices], [tuple(p.vertices) for p in data.polygons]
    tree = BVHTree.FromPolygons(points, faces)
    # El mismo contorno para todas las versiones: los avances son comparables.
    plan, s, z = rear_bumper.Plan(curve, 2.09, .8965), np.arange(0, 1.1001, .005), np.arange(.19, 1.0001, .005)
    h, normal = np.full((len(z), len(s)), np.nan), np.full((len(z), len(s), 3), np.nan)
    foot, out = plan.at(s, np.full(len(s), .30)), np.stack([np.interp(s, plan.s, plan.normal[:, k]) for k in (0, 1)], 1)
    for i, b in enumerate(z):
        for j in range(len(s)):
            hit, _, face, far = tree.ray_cast(Vector((foot[j, 0]+1e-5, foot[j, 1], b)), Vector((-out[j, 0], -out[j, 1], 0)), .75)
            if hit is not None:
                weights = poly_3d_calc([points[k] for k in faces[face]], hit)
                h[i, j] = .30-far
                normal[i, j] = sum((normals[k]*w for k, w in zip(faces[face], weights)), Vector()).normalized()
    np.savez(folder/f'rear-{subject}.npz', s=s, z=z, h=h, normal=normal, spot=plan.at(s, np.zeros(len(s))), out=out)


study.measure = measure

if __name__ == '__main__':
    study.main(__doc__)
