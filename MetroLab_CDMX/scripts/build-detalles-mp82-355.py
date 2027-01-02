#!/usr/bin/env python3
"""MP-82: detalles finos de costado (revisión 355).

El GLB del MP-82 no tiene un nodo raíz 'Coche' como los demás: sus piezas cuelgan de la escena. Este script le agrega un nodo raíz vacío para colgar
los detalles. Las cotas salen de las cajas de sus puertas: cuatro puertas por lado, centros en x = -5.65, -1.92, 1.81 y 5.54, abertura de 1.44 m,
hojas de z 1.22 a 3.19, costado a |y| = 1.27 (hojas hasta 1.32). Lleva visera, umbral y cantos de goma; no lleva canaleta del techo porque
no se conoce bien la altura de su caja. El MP-82 tiene la cabina del lado +X. Formas genéricas, aproximadas; no hay plano de fabricante.
Uso (desde MetroLab_CDMX): python3 scripts/build-detalles-mp82-355.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('E', ROOT / 'scripts' / 'build-detalles-nm02-nc82-fe07-354.py')
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
B, D = E.B, E.D

CFG = {'doors': {'cabina': (-5.65, -1.92, 1.81, 5.54), 'intermedio': (-5.65, -1.92, 1.81, 5.54)}, 'half': 0.72, 'top': 3.19, 'gutter': None}
MATERIALS = ('Acero puertas cepillado', 'Goma negra', 'Bastidor gris')


class Flat(B.GLB):
    """GLB sin nodo 'Coche': crea una raíz vacía en la escena."""
    def __init__(self, path):
        try:
            super().__init__(path)
        except StopIteration:
            pass
        self.nodes.append({'name': 'Detalles coche 353'})
        self.root = len(self.nodes) - 1
        self.js['scenes'][0]['nodes'].append(self.root)


def apply(path, car):
    glb = Flat(path)
    for i, n in enumerate(list(glb.nodes)):
        if n.get('extras', {}).get('familia_visual') == D.FAMILY:
            glb.remove_node(i)
    steel, rubber, _ = (glb.material(m) for m in MATERIALS)
    old = D.SIDE_Y
    D.SIDE_Y = 1.27
    try:
        hood, sill, edge, _ = E.specs(CFG, car)
    finally:
        D.SIDE_Y = old
    for name, mat, sp in (('Viseras de puerta 353', steel, hood), ('Umbrales de puerta 353', steel, sill), ('Cantos de goma de puerta 353', rubber, edge)):
        P, N, I = D.boxes(D.mirrored(sp))
        glb.add_mesh_node(f'exterior__{name}', D.FAMILY, [(mat, P, N, B.const_uv(P), I)])
    return glb.save(path)


def main():
    for car in ('cabina', 'intermedio'):
        p = ROOT / 'dist' / 'models' / f'MP82_{car}.glb.gz'
        print('MP82', car, apply(p, car))


if __name__ == '__main__':
    main()
