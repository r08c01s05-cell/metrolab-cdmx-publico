#!/usr/bin/env python3
"""Asientos amarillos del FE-10 (revisión 358).

Las fotos que mandó el usuario muestran asientos amarillos en el FE-10; el modelo los traía azul grisáceo como los del NM-73 (nota en docs/fe10-taller350.md).
Aquí se cambia el color del material de los asientos y se renombra a 'Asiento polimero amarillo moldeado FE10'. La estructura (bastidor de acero satinado)
se deja igual: es un material compartido con otras piezas del coche. Uso (desde MetroLab_CDMX): python3 scripts/build-asientos-fe10-358.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

OLD = ('Asiento polimero azul moldeado FE10', 'Asiento polimero amarillo moldeado FE10')
YELLOW = [0.80, 0.50, 0.03, 1.0]     # amarillo de asiento (lineal); sRGB aproximado 232, 188, 48


def apply(path):
    glb = B.GLB(path)
    found = [m for m in glb.js['materials'] if m.get('name') in OLD]
    assert len(found) == 1, (path, len(found))
    m = found[0]
    m['name'] = OLD[1]
    m['pbrMetallicRoughness']['baseColorFactor'] = YELLOW
    return glb.save(path)


def main():
    for car in ('cabina', 'intermedio'):
        print(car, apply(ROOT / 'dist' / 'models' / f'FE10_{car}.glb.gz'), flush=True)


if __name__ == '__main__':
    main()
