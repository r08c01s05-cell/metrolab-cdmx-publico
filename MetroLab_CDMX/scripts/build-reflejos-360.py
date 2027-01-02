#!/usr/bin/env python3
"""Reflejos de ventana más marcados (revisión 360): sube la opacidad de 'Reflejo suave de ventana 357' de 0.18 a 0.28 en los 20 coches.

Sólo cambia el número del material; la geometría no se toca. Se puede repetir sin efectos.
Uso (desde MetroLab_CDMX): python3 scripts/build-reflejos-360.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

ALPHA = 0.28
TRENES = ['NM83A', 'NE92', 'NM73', 'MP68', 'NM16', 'NC82', 'FE07', 'FM86', 'FM95A', 'FE10']


def main():
    for tren in TRENES:
        for coche in ('cabina', 'intermedio'):
            path = ROOT / 'dist' / 'models' / f'{tren}_{coche}.glb.gz'
            glb = B.GLB(path)
            n = 0
            for m in glb.js['materials']:
                if m.get('name') == 'Reflejo suave de ventana 357':
                    m['pbrMetallicRoughness']['baseColorFactor'][3] = ALPHA
                    n += 1
            print(tren, coche, n, glb.save(path), flush=True)


if __name__ == '__main__':
    main()
