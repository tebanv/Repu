"""Diagnóstico del parachoques trasero por ablación, E.2.1-C.4: un factor cada vez.

Uso desde front-user/, con REPU_ASSETS_ROOT configurada:

    python3 -B design/landing/automobile/scripts/studies/rear_end_ablation.py <toma> [take-NN para reanudar]

Mismo procedimiento que rear_arch_ablation.py (E.2.1-C.3), con los casos y las vistas de la zaga.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]/'validation'), str(HERE)]
import rear_arch_ablation as study

study.BASE, study.STUDY = 'v025', 'rear_end'
study.CASES = {
    'v025': ('v025', study.OPTICS),
    'v025-no-relief': ('v025 sin el anillo del paso trasero', study.CONTROL),
    'rb1': ('RB1 completo', study.CONTROL), 'rb2': ('RB2 completo', study.CONTROL), 'rb3': ('RB3 completo', study.CONTROL),
}
study.SHOTS = {'rear-quarter': 'e21d_rear_quarter', 'tail': 'e21f_tail', 'corner': 'e21f_corner', 'rear': 'e21d_rear'}


def prepare(key, change):
    import rear_bumper
    rear_bumper.REAR_BUMPER_DESIGN = key
    if change:
        study.relief(0)


study.prepare = prepare

if __name__ == '__main__':
    if '--' in sys.argv:
        study.run(Path(sys.argv[-2]), sys.argv[-1])
    else:
        study.main(*sys.argv[1:3])
