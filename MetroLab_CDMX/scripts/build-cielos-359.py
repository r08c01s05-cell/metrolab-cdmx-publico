#!/usr/bin/env python3
"""Cielo interior de NM-22, NM-02 y MP-82 (revisión 359): el techo interior salía negro en el render del interior.

Los tres usan para el cielo el mismo material que las paredes (o uno sin brillo propio) y su cara inferior queda sin luz.
Se crea una copia del material con brillo propio (0.30, 0.31, 0.29, igual que NM-83A y NM-79 en la revisión 357) y se asigna sólo a los nodos del cielo.
Las paredes conservan su material. Se puede repetir sin efectos: reutiliza el material si ya existe.
Uso (desde MetroLab_CDMX): python3 scripts/build-cielos-359.py
"""
import copy
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

EMISSIVE = [0.30, 0.31, 0.29]
# tren -> (nodo del cielo, nombre del material nuevo)
CIELOS = {
    'NM22': ('roof__Panel interior marfil', 'Panel interior marfil cielo NM22 359'),
    'NM02': ('Cielo interior · Panel interior marfil', 'Panel interior marfil cielo NM02 359'),
    'MP82': ('Cielo interior claro39', 'Panel cielo marfil cielo MP82 359'),
}


class Plano(B.GLB):
    """GLB sin nodo 'Coche' (MP82): no crea raíz nueva, sólo deja de exigirla."""
    def __init__(self, path):
        try:
            super().__init__(path)
        except StopIteration:
            pass


def apply(path, nodo, nombre):
    glb = Plano(path)
    idx = next(i for i, n in enumerate(glb.nodes) if n.get('name') == nodo)
    prims = glb.js['meshes'][glb.nodes[idx]['mesh']]['primitives']
    nuevo = next((i for i, m in enumerate(glb.js['materials']) if m.get('name') == nombre), None)
    if nuevo is None:
        base = copy.deepcopy(glb.js['materials'][prims[0]['material']])
        base['name'] = nombre
        base['emissiveFactor'] = EMISSIVE
        glb.js['materials'].append(base)
        nuevo = len(glb.js['materials']) - 1
    for p in prims:
        p['material'] = nuevo
    return glb.save(path)


def main():
    for tren, (nodo, nombre) in CIELOS.items():
        for coche in ('cabina', 'intermedio'):
            print(tren, coche, apply(ROOT / 'dist' / 'models' / f'{tren}_{coche}.glb.gz', nodo, nombre), flush=True)


if __name__ == '__main__':
    main()
