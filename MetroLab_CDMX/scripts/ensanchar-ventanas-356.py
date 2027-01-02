#!/usr/bin/env python3
"""Ensancha las ventanas laterales de los 10 trenes con la carrocería del NM-83A (revisión 356).

Las ventanas medían 1.02 m en un hueco de 2.4 m entre puertas (por dentro el hueco es de 2.0 m): se veían cortas y con mucha pared naranja alrededor.
Este script lee, en cada coche y cada lado, el nodo 'wall{Pos,Neg}__Ventanas <tren>' (relleno de pintura, marco, rebaje y vidrio), saca de él los centros
de las ventanas y el semiancho del hueco viejo, y lo vuelve a armar con la misma geometría de la revisión 315 pero con WIN_W = 1.84 m y 1.09 m de alto
(de z 2.08 a 3.17; el hueco de la pintura va de 2.05 a 3.22). Usa los mismos materiales del nodo viejo, así que cada tren conserva su color.
Los pilares centrales de los trenes que los tienen ('Pilares de ventana') no se tocan: pasan a dividir la ventana ancha en dos vidrios.
Trenes: NM-83A, NE-92, NM-73, MP-68, NM-16, NC-82, FE-07, FM-86, FM-95A y FE-10 (el NM-22, el NM-79, el NM-02 y el MP-82 ya traen ventanas anchas).
Uso (desde MetroLab_CDMX): python3 scripts/ensanchar-ventanas-356.py
"""
import importlib.util
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

TRAINS = ('NM83A', 'NE92', 'NM73', 'MP68', 'NM16', 'NC82', 'FE07', 'FM86', 'FM95A', 'FE10')
WIN_W, WIN_H, WIN_Z0, WIN_R, WIN_T = 1.84, 1.09, 2.08, 0.085, 0.034
HOLE_Z0, HOLE_Z1 = 2.05, 3.22


def prim_positions(glb, node, k):
    prim = glb.js['meshes'][node['mesh']]['primitives'][k]
    return glb.read(prim['attributes']['POSITION']), prim['material']


def centers_and_half(glb, node):
    """Centros (x) de las ventanas a partir del vidrio, y semiancho del hueco de la pintura."""
    glass, _ = prim_positions(glb, node, 3)
    xs = np.sort(glass[:, 0])
    groups, cur = [], [xs[0]]
    for x in xs[1:]:
        if x - cur[-1] > 1.5:
            groups.append(cur)
            cur = [x]
        else:
            cur.append(x)
    groups.append(cur)
    centers = [(g[0] + g[-1]) / 2 for g in groups]
    fill, _ = prim_positions(glb, node, 0)
    half = max(abs(x - min(centers, key=lambda c: abs(x - c))) for x in fill[:, 0])
    return centers, half


def rebuild(glb, node_name, side, family):
    gnode = glb.node_named(node_name)
    node = glb.nodes[gnode]
    centers, half = centers_and_half(glb, node)
    mats = [glb.js['meshes'][node['mesh']]['primitives'][k]['material'] for k in range(4)]
    extras = dict(node.get('extras', {}))
    glb.remove_node(gnode)
    y_fill, y_ring, y_glass = side * 1.2575, side * 1.2635, side * 1.232
    fill, glass_p, ring_parts, reveal_parts = [], [], [], []
    z0, z1 = WIN_Z0, WIN_Z0 + WIN_H
    for c in centers:
        x0, x1 = c - WIN_W / 2, c + WIN_W / 2
        polys = [[(c - half, HOLE_Z0), (x0, HOLE_Z0), (x0, HOLE_Z1), (c - half, HOLE_Z1)], [(x1, HOLE_Z0), (c + half, HOLE_Z0), (c + half, HOLE_Z1), (x1, HOLE_Z1)],
                 [(x0, z1), (x1, z1), (x1, HOLE_Z1), (x0, HOLE_Z1)], [(x0, HOLE_Z0), (x1, HOLE_Z0), (x1, z0), (x0, z0)]]
        for bx, bz, ax, az, a0 in ((x1, z1, x1 - WIN_R, z1 - WIN_R, 0), (x0, z1, x0 + WIN_R, z1 - WIN_R, 90),
                                   (x0, z0, x0 + WIN_R, z0 + WIN_R, 180), (x1, z0, x1 - WIN_R, z0 + WIN_R, 270)):
            arc = [(ax + WIN_R * math.cos(math.radians(a0 + 90 * k / 7)), az + WIN_R * math.sin(math.radians(a0 + 90 * k / 7))) for k in range(8)]
            polys.append([(bx, bz)] + arc)
        fill += polys
        zc = (z0 + z1) / 2
        inner = B.rounded_loop(c, zc, WIN_W, WIN_H, WIN_R)
        outer = B.rounded_loop(c, zc, WIN_W + 2 * WIN_T, WIN_H + 2 * WIN_T, WIN_R + WIN_T)
        glass_p.append(inner)
        ring_parts.append(B.strip(inner, y_ring, outer, y_ring, lambda q, s=side: np.array([0, s, 0.0])))
        reveal_parts.append(B.strip(inner, y_ring, inner, y_glass, lambda q, cx=c, cz=zc, s=side: np.array([cx - q[0], 0.15 * s, cz - q[2]])))
    parts = []
    P, N, I = B.flat_polys(fill, y_fill, side)
    parts.append((mats[0], B.to_gl(P), B.to_gl(N), None, I))
    for group, mat in zip((ring_parts, reveal_parts), (mats[1], mats[2])):
        P, N, I = B.merge(group)
        parts.append((mat, B.to_gl(P), B.to_gl(N), B.const_uv(P), I))
    P, N, I = B.flat_polys(glass_p, y_glass, side)
    parts.append((mats[3], B.to_gl(P), B.to_gl(N), None, I))
    idx = glb.add_mesh_node(node_name, family, parts)
    glb.nodes[idx]['extras'].update(extras)
    return len(centers), half


def main():
    for train in TRAINS:
        for car in ('cabina', 'intermedio'):
            path = ROOT / 'dist' / 'models' / f'{train}_{car}.glb.gz'
            glb = B.GLB(path)
            info = []
            for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
                name = next(n['name'] for n in glb.nodes if re.match(rf'{family}__Ventanas ', n.get('name', '')) and 'mesh' in n)
                info.append(rebuild(glb, name, side, family))
            print(train, car, info, glb.save(path))


if __name__ == '__main__':
    main()
