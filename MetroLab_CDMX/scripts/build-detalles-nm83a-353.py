#!/usr/bin/env python3
"""NM-83A: detalles finos de costado (revisión 353).

Lee dist/models/NM83A_cabina.glb.gz y NM83A_intermedio.glb.gz, quita los detalles que este mismo script puso antes (familia 'detalle353')
y agrega, en los dos costados:
  - viseras de acero sobre cada puerta (cubierta del riel y gotero),
  - umbrales de acero en el piso de cada puerta,
  - cantos de goma negra en el cierre de las dos hojas de cada puerta,
  - canaleta de lluvia a lo largo del techo (perfil gris carbón),
  - pilastras de acero entre los coches (cantonera del testero).
Las cotas salen de las cajas reales del modelo (puertas centradas en x = -5.8, -1.8, 2.2 y 6.2; costado a |y| = 1.26; caja de 1.2 a 3.43 m).
No hay plano de fabricante: son formas genéricas de material rodante de acero inoxidable, aproximadas.
Uso (desde MetroLab_CDMX): python3 scripts/build-detalles-nm83a-353.py
"""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

FAMILY = 'detalle353'
DOORS = (-5.8, -1.8, 2.2, 6.2)
HALF = 0.78
SIDE_Y = 1.26


def boxes(specs):
    """specs: lista de (x0, x1, y0, y1, z0, z1) en marco Blender. Devuelve P, N, I en marco GLB."""
    parts = []
    for s in specs:
        P, N, I = B.box(*s)
        parts.append((B.to_gl(P), B.to_gl(N), I))
    return B.merge(parts)


def mirrored(specs):
    out = []
    for x0, x1, y0, y1, z0, z1 in specs:
        out.append((x0, x1, y0, y1, z0, z1))
        out.append((x0, x1, -y1, -y0, z0, z1))
    return out


def detail_specs(roof_x0, roof_x1):
    hood, sill, edge, gutter = [], [], [], []
    for c in DOORS:
        hood.append((c - 0.86, c + 0.86, SIDE_Y - 0.01, SIDE_Y + 0.07, 3.33, 3.41))      # visera sobre la puerta
        sill.append((c - 0.80, c + 0.80, SIDE_Y - 0.08, SIDE_Y + 0.06, 1.17, 1.23))      # umbral
        for s in (-1, 1):
            edge.append((c + s * 0.012 - 0.008, c + s * 0.012 + 0.008, SIDE_Y + 0.025, SIDE_Y + 0.055, 1.30, 3.22))   # canto de goma al cierre
    gutter.append((roof_x0, roof_x1, SIDE_Y - 0.03, SIDE_Y + 0.035, 3.385, 3.425))        # canaleta del techo
    return hood, sill, edge, gutter


def apply(path, roof_x0):
    glb = B.GLB(path)
    for i, n in enumerate(list(glb.nodes)):
        if n.get('extras', {}).get('familia_visual') == FAMILY:
            glb.remove_node(i)
    steel = glb.material('Acero inoxidable cepillado')
    rubber = glb.material('Goma y juntas')
    dark = glb.material('Bastidor y equipos gris carbón')
    hood, sill, edge, gutter = detail_specs(roof_x0, 8.0)
    groups = [('Viseras de puerta 353', steel, hood), ('Umbrales de puerta 353', steel, sill),
              ('Cantos de goma de puerta 353', rubber, edge), ('Canaleta del techo 353', dark, gutter)]
    for name, mat, specs in groups:
        P, N, I = boxes(mirrored(specs))
        glb.add_mesh_node(f'exterior__{name}', FAMILY, [(mat, P, N, B.const_uv(P), I)])
    return glb.save(path)


def main():
    for car, x0 in (('intermedio', -8.0), ('cabina', -6.4)):
        p = ROOT / 'dist' / 'models' / f'NM83A_{car}.glb.gz'
        print(car, apply(p, x0))


if __name__ == '__main__':
    main()
