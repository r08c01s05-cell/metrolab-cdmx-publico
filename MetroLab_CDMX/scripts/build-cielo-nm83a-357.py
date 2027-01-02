#!/usr/bin/env python3
"""Cielo interior del NM-83A y del NM-79 (revisión 357): les da el mismo brillo propio que ya tienen los cielos de los demás trenes.

En el render el cielo de estos dos trenes salía casi negro entre las luminarias porque el panel mira hacia abajo y no recibe luz del entorno; los otros
12 trenes traen 'emissiveFactor' de 0.27 a 0.37 en su material de cielo. Aquí se pone 0.30, 0.31, 0.29 (marfil) en 'Panel cielo marfil fotografias141'.
Uso (desde MetroLab_CDMX): python3 scripts/build-cielo-nm83a-357.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

EMISSIVE = [0.30, 0.31, 0.29]


def apply(path):
    glb = B.GLB(path)
    done = 0
    for m in glb.js['materials']:
        if m.get('name') == 'Panel cielo marfil fotografias141':
            m['emissiveFactor'] = EMISSIVE
            done += 1
    assert done == 1, (path, done)
    return glb.save(path)


def main():
    for train in ('NM83A', 'NM79'):
        for car in ('cabina', 'intermedio'):
            print(train, car, apply(ROOT / 'dist' / 'models' / f'{train}_{car}.glb.gz'), flush=True)


if __name__ == '__main__':
    main()
