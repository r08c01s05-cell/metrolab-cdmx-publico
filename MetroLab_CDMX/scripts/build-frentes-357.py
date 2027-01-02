#!/usr/bin/env python3
"""Detalles de frente de cabina en 12 trenes (revisión 357): NM-83A, NE-92, NM-73, MP-68, NM-22, NM-79, NM-16, NC-82, FE-07, FM-86, FM-95A y FE-10.

Para cada cabina se busca la caja del parabrisas y, con rayos contra la geometría exterior, la superficie real del frente en cada punto.
Sobre esa superficie se agregan:
  - una junta de goma negra alrededor del parabrisas (banda con borde levantado, sigue la curvatura del frente),
  - una visera de lluvia de acero sobre el parabrisas (cuña que sigue la curvatura),
  - dos juegos de manguera de freno y de aire con su conexión de acero, junto al enganche.
No se dibujan en el NM-02 ni en el MP-82: su frente ya trae mangueras y juntas propias y su cabina está en el extremo contrario.
Formas genéricas de material rodante; no hay plano de fabricante.
Uso (desde MetroLab_CDMX): python3 scripts/build-frentes-357.py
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

FAMILY = 'frente357'
TRAINS = ('NM83A', 'NE92', 'NM73', 'MP68', 'NM22', 'NM79', 'NM16', 'NC82', 'FE07', 'FM86', 'FM95A', 'FE10')
GLASS = re.compile(r'^exterior__(Parabrisas oscuro|Vidrio del parabrisas|Cristal azul gris transparente)')
SKIP = re.compile(r'^(interior|wall|Guia|Bisel|Aguja|Chapa|Faldon pupitre|Instrumento|Mando|Marca|Marco indicador|Panel instrumentos|Panel superior cabina|Rotulo|Tornillo|Panel testero)')


def node_tris(glb, i):
    n = glb.nodes[i]
    M = glb.world_matrix(i)
    out = []
    for p in glb.js['meshes'][n['mesh']]['primitives']:
        pos = glb.read(p['attributes']['POSITION'])
        w = pos @ M[:3, :3].T + M[:3, 3]
        if 'indices' in p:
            idx = glb.read(p['indices']).ravel().reshape(-1, 3)
            out.append(w[idx])
        else:
            out.append(w[:len(w) // 3 * 3].reshape(-1, 3, 3))
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def collect(glb):
    """Triángulos del frente (x < -6.0, marco GLB) de la geometría exterior, y caja del parabrisas en marco Blender."""
    tris, gmin, gmax = [], np.array([1e9] * 3), -np.array([1e9] * 3)
    for i, n in enumerate(glb.nodes):
        nm = n.get('name', '')
        if 'mesh' not in n or SKIP.match(nm) or n.get('extras', {}).get('familia_visual') == FAMILY:
            continue
        t = node_tris(glb, i)
        if not len(t):
            continue
        if GLASS.match(nm):
            tf = t[t[:, :, 0].max(axis=1) < -8.25]   # sólo el cristal del frente (el NM-22 y el NM-79 incluyen los laterales en el mismo nodo)
            if len(tf):
                gmin = np.minimum(gmin, tf.reshape(-1, 3).min(0))
                gmax = np.maximum(gmax, tf.reshape(-1, 3).max(0))
        t = t[t[:, :, 0].min(axis=1) < -6.0]
        if len(t) and (nm.startswith('exterior__') or nm.startswith('roof__') or GLASS.match(nm)):
            tris.append(t)
    T = np.concatenate(tris)
    # marco GLB: (x, z_blender, -y_blender); rayo a lo largo de +x en (y,z) Blender
    return T, gmin, gmax


def front_x(T, y, z):
    """Menor x de la superficie en el punto (y, z) Blender, o None. Los triángulos vienen en marco GLB (x, z, -y)."""
    a = T[:, :, [2, 1]] * np.array([-1, 1])   # (y_blender, z_blender)
    ymin, ymax = a[:, :, 0].min(1), a[:, :, 0].max(1)
    zmin, zmax = a[:, :, 1].min(1), a[:, :, 1].max(1)
    sel = (ymin <= y) & (ymax >= y) & (zmin <= z) & (zmax >= z)
    if not sel.any():
        return None
    A, Bv, C = a[sel][:, 0], a[sel][:, 1], a[sel][:, 2]
    X = T[sel][:, :, 0]
    d = (Bv[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - Bv[:, 0]) * (A[:, 1] - C[:, 1])
    ok = np.abs(d) > 1e-12
    d = np.where(ok, d, 1.0)
    l1 = ((Bv[:, 1] - C[:, 1]) * (y - C[:, 0]) + (C[:, 0] - Bv[:, 0]) * (z - C[:, 1])) / d
    l2 = ((C[:, 1] - A[:, 1]) * (y - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 1])) / d
    l3 = 1 - l1 - l2
    hit = ok & (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
    if not hit.any():
        return None
    xs = l1 * X[:, 0] + l2 * X[:, 1] + l3 * X[:, 2]
    return float(xs[hit].min())


def rrect(cy, cz, hy, hz, r, n=5):
    pts = []
    for ay, az, a0 in ((cy + hy - r, cz + hz - r, 0), (cy - hy + r, cz + hz - r, 90), (cy - hy + r, cz - hz + r, 180), (cy + hy - r, cz - hz + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((ay + r * math.cos(a), az + r * math.sin(a)))
    return pts


def quad(P, N, I, q, hint):
    q = np.array(q, dtype=float)
    n = np.cross(q[1] - q[0], q[3] - q[0])
    if np.linalg.norm(n) < 1e-12:
        n = np.cross(q[2] - q[0], q[3] - q[0])
        if np.linalg.norm(n) < 1e-12:
            return
    n /= np.linalg.norm(n)
    if np.dot(n, hint) < 0:
        n = -n
    base = len(P)
    P.extend(q)
    N.extend([n] * 4)
    for a, b, c in ((0, 1, 2), (0, 2, 3)):
        tri = (base + a, base + b, base + c)
        if np.dot(np.cross(q[b] - q[a], q[c] - q[a]), n) < 0:
            tri = (tri[0], tri[2], tri[1])
        I.append(tri)


def gasket(T, gmin, gmax):
    """Junta de goma alrededor del parabrisas. Caja en marco GLB: y_b = -z_gl."""
    y0, y1 = -gmax[2], -gmin[2]
    z0, z1 = gmin[1], gmax[1]
    cy, cz, hy, hz = (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    inner = rrect(cy, cz, hy + 0.012, hz + 0.012, 0.10)
    outer = rrect(cy, cz, hy + 0.05, hz + 0.05, 0.13)
    P, N, I = [], [], []

    def surf(y, z):
        x = front_x(T, y, z)
        if x is None:
            raise RuntimeError(f'sin superficie en y={y:.2f} z={z:.2f}')
        return x

    xi = [surf(y, z) for y, z in inner]
    xo = [surf(y, z) for y, z in outer]
    lift = 0.014
    for k in range(len(inner)):
        k2 = (k + 1) % len(inner)
        fi = [(xi[j] - lift, inner[j][0], inner[j][1]) for j in (k, k2)]
        fo = [(xo[j] - lift, outer[j][0], outer[j][1]) for j in (k, k2)]
        bo = [(xo[j] + 0.004, outer[j][0], outer[j][1]) for j in (k, k2)]
        bi = [(xi[j] + 0.004, inner[j][0], inner[j][1]) for j in (k, k2)]
        quad(P, N, I, [fi[0], fi[1], fo[1], fo[0]], np.array([-1.0, 0, 0]))
        mid = np.array([(inner[k][0] + inner[k2][0]) / 2 - cy, (inner[k][1] + inner[k2][1]) / 2 - cz])
        mid = mid / (np.linalg.norm(mid) + 1e-9)
        quad(P, N, I, [fo[0], fo[1], bo[1], bo[0]], np.array([0, mid[0], mid[1]]))
        quad(P, N, I, [bi[0], bi[1], fi[1], fi[0]], np.array([0, -mid[0], -mid[1]]))
    return np.array(P), np.array(N), np.array(I)


def visor(T, gmin, gmax):
    """Visera de lluvia sobre el parabrisas: cuña de 0.06 m de vuelo que sigue la curvatura del frente."""
    y0, y1 = -gmax[2], -gmin[2]
    zt = gmax[1] + 0.075
    ys = np.linspace(y0 - 0.03, y1 + 0.03, 26)
    xs = []
    for y in ys:
        x = front_x(T, y, zt)
        if x is None:
            x = front_x(T, y, zt - 0.05)
        if x is None:
            raise RuntimeError('sin superficie para la visera')
        xs.append(x)
    P, N, I = [], [], []
    prof = [(0.004, 0.0), (-0.065, 0.0), (-0.065, 0.022), (0.004, 0.05)]   # (desplazamiento x, altura z); x negativo = hacia afuera
    for k in range(len(ys) - 1):
        a = [(xs[k] + dx, ys[k], zt + dz) for dx, dz in prof]
        b = [(xs[k + 1] + dx, ys[k + 1], zt + dz) for dx, dz in prof]
        hints = [np.array([0, 0, -1.0]), np.array([-1.0, 0, 0]), np.array([-0.5, 0, 1.0]), np.array([0, 0, 1.0])]
        for j in range(3):
            quad(P, N, I, [a[j], b[j], b[j + 1], a[j + 1]], hints[j])
    # tapas de los extremos
    for idx, s in ((0, -1), (len(ys) - 1, 1)):
        pts = [(xs[idx] + dx, ys[idx], zt + dz) for dx, dz in prof]
        quad(P, N, I, pts, np.array([0, s, 0.0]))
    return np.array(P), np.array(N), np.array(I)


def hoses(T):
    """Dos juegos de manguera de freno (negra) y de aire (gris) con conexión de acero, junto al enganche."""
    hose, steel = [], []
    for s in (-1, 1):
        for k, y in enumerate((0.46, 0.62)):
            yy = s * y
            x = None
            for z in (1.0, 1.2, 1.4):
                x = front_x(T, yy, z)
                if x is not None:
                    break
            if x is None:
                x = front_x(T, 0.0, 1.2)
            if x is None:
                raise RuntimeError('sin superficie para mangueras')
            xf = x - 0.015
            steel.append((xf - 0.07, xf, yy - 0.032, yy + 0.032, 0.80, 0.86))       # cabezal
            hose.append((xf - 0.05, xf - 0.01, yy - 0.02, yy + 0.02, 0.62, 0.80))   # manguera hacia abajo
            hose.append((xf - 0.05, xf, yy - 0.02, yy + 0.02, 0.60, 0.66))          # lazo inferior
            steel.append((xf - 0.06, xf - 0.0, yy - 0.026, yy + 0.026, 0.86, 0.90))  # válvula
    return hose, steel


def boxes_merge(specs):
    parts = []
    for s in specs:
        P, N, I = B.box(*s)
        parts.append((B.to_gl(P), B.to_gl(N), I))
    return B.merge(parts)


def first_material(glb, names):
    for nm in names:
        try:
            return glb.material(nm)
        except Exception:
            pass
    for i, m in enumerate(glb.js['materials']):
        if any(m.get('name', '').startswith(n.split(' ')[0]) for n in names):
            return i
    raise KeyError(names)


def apply(path):
    glb = B.GLB(path)
    for i, n in enumerate(list(glb.nodes)):
        if n.get('extras', {}).get('familia_visual') == FAMILY:
            glb.remove_node(i)
    T, gmin, gmax = collect(glb)
    rubber = first_material(glb, ['Goma y juntas', 'Goma negra'])
    steel = first_material(glb, ['Acero inoxidable cepillado', 'Acero puertas cepillado'])
    P, N, I = gasket(T, gmin, gmax)
    glb.add_mesh_node('exterior__Junta del parabrisas 357', FAMILY, [(rubber, B.to_gl(P), B.to_gl(N), B.const_uv(P), I)])
    P, N, I = visor(T, gmin, gmax)
    glb.add_mesh_node('exterior__Visera de lluvia del parabrisas 357', FAMILY, [(steel, B.to_gl(P), B.to_gl(N), B.const_uv(P), I)])
    hose, stl = hoses(T)
    P, N, I = boxes_merge(hose)
    glb.add_mesh_node('exterior__Mangueras de enganche 357', FAMILY, [(rubber, P, N, B.const_uv(P), I)])
    P, N, I = boxes_merge(stl)
    glb.add_mesh_node('exterior__Conexiones de enganche 357', FAMILY, [(steel, P, N, B.const_uv(P), I)])
    return glb.save(path)


def main():
    for train in TRAINS:
        p = ROOT / 'dist' / 'models' / f'{train}_cabina.glb.gz'
        print(train, apply(p), flush=True)


if __name__ == '__main__':
    main()
