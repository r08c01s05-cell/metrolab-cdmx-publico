#!/usr/bin/env python3
"""NE-92, NM-73, MP-68, NM-22, NM-79, NM-16, FM-86, FM-95A y FE-10: detalles finos de costado (revisión 355).

Mismo conjunto que el NM-83A y que la revisión 354: viseras de puerta, umbrales, cantos de goma al cierre y canaleta del techo.
Se midieron las cajas de las puertas de cada GLB: los nueve trenes comparten cotas (puertas en x = -5.8, -1.8, 2.2 y 6.2, abertura de 1.56 m,
hojas de z 1.21 a 3.29, costado a |y| entre 1.22 y 1.31). El MP-82 no entra aquí: su GLB tiene otra estructura y se revisa aparte.
Son formas genéricas, aproximadas; no hay plano de fabricante.
Uso (desde MetroLab_CDMX): python3 scripts/build-detalles-costados-355.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('E', ROOT / 'scripts' / 'build-detalles-nm02-nc82-fe07-354.py')
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

TRAINS = ('NE92', 'NM73', 'MP68', 'NM22', 'NM79', 'NM16', 'FM86', 'FM95A', 'FE10')


def main():
    for train in TRAINS:
        for car in ('cabina', 'intermedio'):
            p = ROOT / 'dist' / 'models' / f'{train}_{car}.glb.gz'
            print(train, car, E.apply(p, dict(E.BIG), car))


if __name__ == '__main__':
    main()
