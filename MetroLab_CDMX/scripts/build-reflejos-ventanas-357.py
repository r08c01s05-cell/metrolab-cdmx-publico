#!/usr/bin/env python3
"""Reflejos suaves en el vidrio de las ventanas de costado (revisión 357) de los 10 trenes con carrocería NM-83A.

Sobre el vidrio tintado de cada ventana entre puertas se agregan dos bandas diagonales translúcidas (una ancha y una delgada), recortadas al
interior del marco redondeado. Son geometría plana de 0.002 m por delante del vidrio, con material propio de alfa baja; no usan texturas.
Lee el nodo 'wall{Pos,Neg}__Ventanas <tren>' para sacar los centros y el ancho de cada ventana. Uso (desde MetroLab_CDMX): python3 scripts/build-reflejos-ventanas-357.py
"""
import importlib.util
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('B', ROOT / 'scripts' / 'build-nm83a-taller315.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

FAMILY_TAG = 'reflejo357'
TRAINS = ('NM83A', 'NE92', 'NM73', 'MP68', 'NM16', 'NC82', 'FE07', 'FM86', 'FM95A', 'FE10')
Y_REF = 1.2345            # entre el vidrio (1.232) y el marco (1.2635)


def clip_rect(poly, u0, u1, v0, v1):
    """Sutherland-Hodgman contra un rectángulo alineado a los ejes."""
    def clip(pts, inside, inter):
        out = []
        for k in range(len(pts)):
            a, b = pts[k], pts[(k + 1) % len(pts)]
            ia, ib = inside(a), inside(b)
            if ia and ib:
                out.append(b)
            elif ia and not ib:
                out.append(inter(a, b))
            elif not ia and ib:
                out.append(inter(a, b))
                out.append(b)
        return out
    def at_u(c):
        return lambda a, b: (c, a[1] + (b[1] - a[1]) * (c - a[0]) / (b[0] - a[0]))
    def at_v(c):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (c - a[1]) / (b[1] - a[1]), c)
    pts = poly
    for inside, inter in ((lambda p: p[0] >= u0, at_u(u0)), (lambda p: p[0] <= u1, at_u(u1)), (lambda p: p[1] >= v0, at_v(v0)), (lambda p: p[1] <= v1, at_v(v1))):
        if not pts:
            return []
        pts = clip(pts, inside, inter)
    return pts


def streaks(c, zc, w, h):
    """Dos bandas diagonales en coordenadas (x, z) de la ventana centrada en (c, zc)."""
    slant = 0.55 * h
    out = []
    for u_mid, width in ((-0.22 * w, 0.17 * w), (-0.06 * w, 0.05 * w)):
        u = c + u_mid
        poly = [(u - width / 2 - slant / 2, zc - h / 2), (u + width / 2 - slant / 2, zc - h / 2), (u + width / 2 + slant / 2, zc + h / 2), (u - width / 2 + slant / 2, zc + h / 2)]
        out.append(clip_rect(poly, c - w / 2 + 0.07, c + w / 2 - 0.07, zc - h / 2 + 0.05, zc + h / 2 - 0.05))
    return out


def apply(path):
    glb = B.GLB(path)
    for i, n in enumerate(list(glb.nodes)):
        if n.get('extras', {}).get('familia_visual_extra') == FAMILY_TAG:
            glb.remove_node(i)
    mat = glb.new_material({'name': 'Reflejo suave de ventana 357', 'alphaMode': 'BLEND', 'doubleSided': False,
                            'pbrMetallicRoughness': {'baseColorFactor': [0.92, 0.95, 1.0, 0.18], 'metallicFactor': 0.0, 'roughnessFactor': 0.05}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        node = next(n for n in glb.nodes if re.match(rf'{family}__Ventanas ', n.get('name', '')) and 'mesh' in n)
        glass = glb.read(glb.js['meshes'][node['mesh']]['primitives'][3]['attributes']['POSITION'])
        xs = np.sort(glass[:, 0])
        groups, cur = [], [xs[0]]
        for x in xs[1:]:
            if x - cur[-1] > 1.9:
                groups.append(cur)
                cur = [x]
            else:
                cur.append(x)
        groups.append(cur)
        zs = glass[:, 1]       # y GLB = z Blender
        zc, h = float((zs.max() + zs.min()) / 2), float(zs.max() - zs.min())
        polys = []
        for g in groups:
            c, w = (g[0] + g[-1]) / 2, g[-1] - g[0]
            polys += [p for p in streaks(float(c), zc, float(w), h) if len(p) >= 3]
        P, N, I = B.flat_polys(polys, side * Y_REF, side)
        idx = glb.add_mesh_node(f'{family}__Reflejos de ventana 357', family, [(mat, B.to_gl(P), B.to_gl(N), None, I)])
        glb.nodes[idx]['extras']['familia_visual_extra'] = FAMILY_TAG
    return glb.save(path)


def main():
    for train in TRAINS:
        for car in ('cabina', 'intermedio'):
            print(train, car, apply(ROOT / 'dist' / 'models' / f'{train}_{car}.glb.gz'), flush=True)


if __name__ == '__main__':
    main()
