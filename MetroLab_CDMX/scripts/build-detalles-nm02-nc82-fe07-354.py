#!/usr/bin/env python3
"""NM-02, NC-82 y FE-07: detalles finos de costado (revisión 354).

Mismo conjunto que el NM-83A (scripts/build-detalles-nm83a-353.py): viseras de puerta, umbrales, cantos de goma al cierre y canaleta del techo.
Las cotas de puertas y costado salen de las cajas reales de cada GLB:
  - NC-82 y FE-07: puertas en x = -5.8, -1.8, 2.2, 6.2 (abertura de 1.56 m), hojas de z 1.21 a 3.29, costado a |y| = 1.26.
  - NM-02: cabina con puertas en x = -3.395, 0.605 y 4.605, intermedio en -6, -2, 2 y 6 (abertura de 1.31 m), hojas de z 1.21 a 3.11.
Son formas genéricas, aproximadas; no hay plano de fabricante.
Uso (desde MetroLab_CDMX): python3 scripts/build-detalles-nm02-nc82-fe07-354.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('D', ROOT / 'scripts' / 'build-detalles-nm83a-353.py')
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
B = D.B
FAMILY = D.FAMILY

BIG = {'doors': {'cabina': (-5.8, -1.8, 2.2, 6.2), 'intermedio': (-5.8, -1.8, 2.2, 6.2)}, 'half': 0.78, 'top': 3.29, 'gutter': (3.385, 3.425)}
CONFIG = {
    'NC82': dict(BIG),
    'FE07': dict(BIG),
    'NM02': {'doors': {'cabina': (-3.395, 0.605, 4.605), 'intermedio': (-6.0, -2.0, 2.0, 6.0)}, 'half': 0.655, 'top': 3.11, 'gutter': None, 'wall_pieces': True},
}
ROOF_X0 = {'cabina': -6.4, 'intermedio': -8.0}


def specs(cfg, car):
    hood, sill, edge, gutter = [], [], [], []
    side, half, top = D.SIDE_Y, cfg['half'], cfg['top']
    for c in cfg['doors'][car]:
        hood.append((c - half - 0.08, c + half + 0.08, side - 0.01, side + 0.07, top + 0.04, top + 0.12))
        sill.append((c - half - 0.02, c + half + 0.02, side - 0.08, side + 0.06, 1.17, 1.23))
        for s in (-1, 1):
            edge.append((c + s * 0.012 - 0.008, c + s * 0.012 + 0.008, side + 0.025, side + 0.055, 1.30, top - 0.07))
    if cfg['gutter']:
        gutter.append((ROOF_X0[car], 8.0, side - 0.03, side + 0.035, cfg['gutter'][0], cfg['gutter'][1]))
    return hood, sill, edge, gutter


def apply(path, cfg, car):
    glb = B.GLB(path)
    for i, n in enumerate(list(glb.nodes)):
        if n.get('extras', {}).get('familia_visual') == FAMILY:
            glb.remove_node(i)
    steel = glb.material('Acero inoxidable cepillado')
    rubber = glb.material('Goma y juntas')
    dark = glb.material('Bastidor y equipos gris carbón')
    hood, sill, edge, gutter = specs(cfg, car)
    groups = [('Viseras de puerta 353', steel, hood), ('Umbrales de puerta 353', steel, sill),
              ('Cantos de goma de puerta 353', rubber, edge), ('Canaleta del techo 353', dark, gutter)]
    for name, mat, sp in groups:
        if not sp:
            continue
        if cfg.get('wall_pieces'):
            # NM-02: cada pieza del despiece es un costado; los detalles de cada lado se adjuntan a la pieza de su pared para moverse con ella.
            for side, tag in ((1, '(+Y)'), (-1, '(-Y)')):
                wall = next(n for n in glb.nodes if n.get('name', '').startswith(f'Pared lateral {tag}') and 'mesh' in n)
                one = [b for b in D.mirrored(sp) if (b[2] + b[3]) * side > 0]
                P, N, I = D.boxes(one)
                idx = glb.add_mesh_node(f'exterior__{name} {tag}', FAMILY, [(mat, P, N, B.const_uv(P), I)])
                glb.nodes[idx]['extras'].update({k: v for k, v in wall['extras'].items() if k != 'familia_visual'})
            continue
        P, N, I = D.boxes(D.mirrored(sp))
        glb.add_mesh_node(f'exterior__{name}', FAMILY, [(mat, P, N, B.const_uv(P), I)])
    return glb.save(path)


def main():
    for train, cfg in CONFIG.items():
        for car in ('cabina', 'intermedio'):
            p = ROOT / 'dist' / 'models' / f'{train}_{car}.glb.gz'
            print(train, car, apply(p, cfg, car))


if __name__ == '__main__':
    main()
