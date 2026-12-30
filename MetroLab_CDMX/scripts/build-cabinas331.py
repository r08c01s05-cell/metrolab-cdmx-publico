#!/usr/bin/env python3
"""Cierre lateral de la cabina del MP-82 (revisión 331).

En MP82_cabina.glb.gz el frente está inclinado hacia atrás (de x = 8.30 abajo a x = 8.03 arriba) y las paredes laterales terminan
en la puerta de cabina (x = 7.895 hasta y = 3.31 y x = 7.70 arriba). Entre las dos queda un hueco triangular a cada lado por el que
se ve el interior de la cabina, y el filo del frente asoma como una astilla. Aquí se cierra cada lado con un panel de esmalte naranja
(el mismo material de las paredes) que va del borde de la pared al borde del frente. La última franja del panel (4.4 cm) se
curva en un cuarto de círculo de la pared (z = ±1.264) al borde del frente (z = ±1.220), así la esquina vertical queda redondeada con
normales suavizadas en lugar de un escalón.

No se mueve ni se borra ninguna pieza existente: solo se agregan dos nodos nuevos en la raíz de la escena.

Uso: python3 scripts/build-cabinas331.py
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('curvas330', ROOT / 'scripts' / 'build-curvas330.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

MODEL = ROOT / 'dist' / 'models' / 'MP82_cabina.glb.gz'
NAME = 'Cierre lateral de cabina MP82 '
Z_WALL = 1.264     # plano exterior de las paredes de esmalte
Z_FRONT = 1.220    # medio ancho de las placas del frente
R_ARC = Z_WALL - Z_FRONT   # radio del redondeo de la esquina vertical (4.4 cm)
ARC_STEPS = 5
# Contorno en el plano (x, y): (x, y, lado) con lado 'L' = borde de la pared, 'R' = borde del frente.
OUTLINE = [
    (7.895, 1.27, 'L'), (8.290, 1.27, 'R'), (8.221, 1.90, 'R'), (8.052, 3.43, 'R'),
    (8.030, 3.675, 'R'), (7.700, 3.675, 'L'), (7.700, 3.31, 'L'), (7.895, 3.31, 'L'),
]


def triangulate(points):
    """Recorte de orejas para un polígono simple en sentido antihorario."""
    idx = list(range(len(points)))
    tris = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0

    guard = 0
    while len(idx) > 3 and guard < 100:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = points[i0], points[i1], points[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(inside(points[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.remove(i1)
            break
    tris.append(tuple(idx))
    return tris


def area(points):
    return 0.5 * sum(points[i][0] * points[(i + 1) % len(points)][1] - points[(i + 1) % len(points)][0] * points[i][1] for i in range(len(points)))


def add_accessor(glb, array, ctype, kind, target, bounds=False):
    while len(glb.bin) % 4:
        glb.bin.append(0)
    array = np.ascontiguousarray(array.astype(C.CT[ctype]))
    glb.js['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': array.nbytes, 'target': target})
    glb.bin += array.tobytes()
    acc = {'bufferView': len(glb.js['bufferViews']) - 1, 'componentType': ctype, 'count': int(array.shape[0]), 'type': kind}
    if bounds:
        acc['min'] = [float(v) for v in array.min(axis=0)]
        acc['max'] = [float(v) for v in array.max(axis=0)]
    glb.js['accessors'].append(acc)
    return len(glb.js['accessors']) - 1


def main():
    glb = C.File(MODEL)
    js = glb.js
    if any(str(n.get('name', '')).startswith(NAME) for n in js['nodes']):
        print('MP82_cabina ya tiene el cierre lateral; no se repite.')
        return 0
    material = next(i for i, m in enumerate(js['materials']) if m['name'] == 'Naranja esmalte')
    assert abs(area(OUTLINE) if False else area([(x, y) for x, y, _ in OUTLINE])) > 0.05
    tris2d = triangulate([(x, y) for x, y, _ in OUTLINE])
    poly_area = abs(area([(x, y) for x, y, _ in OUTLINE]))
    tri_area = sum(abs(area([(OUTLINE[a][0], OUTLINE[a][1]), (OUTLINE[b][0], OUTLINE[b][1]), (OUTLINE[c][0], OUTLINE[c][1])])) for a, b, c in tris2d)
    assert math.isclose(poly_area, tri_area, rel_tol=1e-6), (poly_area, tri_area)
    # Franja plana: el borde del frente se retrocede R_ARC para dejar sitio al redondeo.
    flat_outline = [(x - R_ARC if side == 'R' else x, y, side) for x, y, side in OUTLINE]
    flat2d = [(x, y) for x, y, _ in flat_outline]
    flat_tris = triangulate(flat2d)
    assert math.isclose(abs(area(flat2d)), sum(abs(area([flat2d[a], flat2d[b], flat2d[c]])) for a, b, c in flat_tris), rel_tol=1e-6)
    rows = [(x, y) for x, y, side in OUTLINE if side == 'R']   # filo del frente, de abajo hacia arriba
    for sign, label in ((-1, '-1'), (1, '+1')):
        P, N, I = [], [], []
        # Parte plana (normal exacta de la pared).
        base = len(P)
        for x, y, _ in flat_outline:
            P.append([x, y, sign * Z_WALL])
            N.append([0.0, 0.0, float(sign)])
        I += [[base + a, base + b, base + c] for a, b, c in flat_tris]
        # Redondeo: cuarto de círculo de la pared al borde del frente a lo largo de los puntos 'R'.
        ring_index = []
        for x, y in rows:
            ids = []
            for k in range(ARC_STEPS):
                theta = math.radians(90.0 * k / (ARC_STEPS - 1))
                P.append([x - R_ARC + R_ARC * math.sin(theta), y, sign * (Z_WALL - R_ARC * (1 - math.cos(theta)))])
                N.append([math.sin(theta), 0.0, sign * math.cos(theta)])
                ids.append(len(P) - 1)
            ring_index.append(ids)
        for r in range(len(rows) - 1):
            for k in range(ARC_STEPS - 1):
                a, b, c, d = ring_index[r][k], ring_index[r][k + 1], ring_index[r + 1][k + 1], ring_index[r + 1][k]
                I += [[a, b, c], [a, c, d]]
        P, N, I = np.array(P, dtype=float), np.array(N, dtype=float), np.array(I, dtype=np.int64)
        # Orientación: la normal de cada cara apunta hacia afuera (según la normal de sus vértices).
        for t in range(len(I)):
            a, b, c = P[I[t]]
            if np.dot(np.cross(b - a, c - a), N[I[t]].mean(axis=0)) < 0:
                I[t] = I[t][::-1]
        UV = np.c_[P[:, 0] * 0.25, P[:, 1] * 0.25]
        prim = {
            'attributes': {
                'POSITION': add_accessor(glb, P, 5126, 'VEC3', 34962, bounds=True),
                'NORMAL': add_accessor(glb, N, 5126, 'VEC3', 34962),
                'TEXCOORD_0': add_accessor(glb, UV, 5126, 'VEC2', 34962),
            },
            'indices': add_accessor(glb, I.reshape(-1, 1), 5123, 'SCALAR', 34963),
            'material': material,
        }
        js['meshes'].append({'name': NAME + label, 'primitives': [prim]})
        js['nodes'].append({'name': NAME + label, 'mesh': len(js['meshes']) - 1})
        js['scenes'][0]['nodes'].append(len(js['nodes']) - 1)
        tris_total = len(I)
    size = glb.save(MODEL)
    print(f'MP82_cabina: 2 paneles de cierre lateral agregados ({tris_total} triángulos cada uno, {size} bytes)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
