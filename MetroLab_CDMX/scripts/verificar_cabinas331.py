#!/usr/bin/env python3
"""Verifica la revisión 331: cierre lateral de la cabina del MP-82.

MP82_cabina.glb.gz debe tener los dos paneles 'Cierre lateral de cabina MP82 -1' y '+1' con el material 'Naranja esmalte', normales
unitarias que apuntan hacia afuera, vértices dentro de la caja del hueco (x 7.69 a 8.30, y 1.26 a 3.68, |z| entre 1.21 y 1.27) y,
juntos, cubren el borde de la pared (x = 7.895) y el borde del frente (z = ±1.22). Las piezas del frente y las paredes no cambian
respecto de git (HEAD): solo se agregan nodos.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('curvas330', ROOT / 'scripts' / 'build-curvas330.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

ok = True


def fail(msg):
    global ok
    ok = False
    print('FALLA', msg)


rel = 'dist/models/MP82_cabina.glb.gz'
new = C.File(ROOT / rel)
nodes = new.js['nodes']
panels = {n['name']: n for n in nodes if n.get('name', '').startswith('Cierre lateral de cabina MP82 ')}
if sorted(panels) != ['Cierre lateral de cabina MP82 +1', 'Cierre lateral de cabina MP82 -1']:
    fail(f'paneles esperados no encontrados: {sorted(panels)}')
for name, node in panels.items():
    side = 1.0 if name.endswith('+1') else -1.0
    prim = new.js['meshes'][node['mesh']]['primitives'][0]
    if new.js['materials'][prim['material']]['name'] != 'Naranja esmalte':
        fail(f'{name}: material distinto de Naranja esmalte')
    P = new.read(prim['attributes']['POSITION']).astype(float)
    N = new.read(prim['attributes']['NORMAL']).astype(float)
    I = new.read(prim['indices']).ravel().reshape(-1, 3).astype(int)
    if not np.allclose(np.linalg.norm(N, axis=1), 1, atol=1e-3):
        fail(f'{name}: normales no unitarias')
    if (P[:, 0].min() < 7.69 or P[:, 0].max() > 8.30 or P[:, 1].min() < 1.26 or P[:, 1].max() > 3.68):
        fail(f'{name}: vértices fuera del hueco {P.min(axis=0)} {P.max(axis=0)}')
    az = np.abs(P[:, 2])
    if az.min() < 1.21 or az.max() > 1.27 or np.any(np.sign(P[:, 2]) != side):
        fail(f'{name}: z fuera de rango o del lado equivocado ({P[:, 2].min():.3f}..{P[:, 2].max():.3f})')
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if (fn[:, 2] * side < -1e-9).any() and ((fn * N[I].mean(axis=1)).sum(axis=1) < 0).any():
        fail(f'{name}: caras con orientación invertida')
    if abs(P[:, 0].min() - 7.70) > 0.01:
        fail(f'{name}: no llega al borde trasero de la pared')
    if abs(az.max() - 1.264) > 0.002 or abs(az.min() - 1.220) > 0.002:
        fail(f'{name}: no empalma con la pared (1.264) y el frente (1.220)')
    area = np.linalg.norm(fn, axis=1).sum() / 2
    if not 0.5 < area < 1.0:
        fail(f'{name}: área inesperada {area:.3f} m2')
    print(f'{name}: {len(I)} caras, área {area:.3f} m2')

# Nada más cambió: las piezas que ya estaban conservan geometría idéntica a HEAD.
blob = subprocess.check_output(['git', 'show', f'HEAD:MetroLab_CDMX/{rel}'], cwd=ROOT.parent)
tmp = Path('/tmp/head_MP82_cabina.glb.gz')
tmp.write_bytes(blob)
old = C.File(tmp)
old_nodes = {i: n for i, n in enumerate(old.js['nodes'])}
for i, n in old_nodes.items():
    if 'mesh' not in n or i >= len(nodes) or nodes[i].get('name') != n.get('name'):
        if i < len(nodes) and nodes[i].get('name') != n.get('name'):
            fail(f'nodo {i} cambió de nombre')
        continue
    a = new.js['meshes'][nodes[i]['mesh']]['primitives'][0]
    b = old.js['meshes'][n['mesh']]['primitives'][0]
    if not np.array_equal(new.read(a['attributes']['POSITION']), old.read(b['attributes']['POSITION'])):
        fail(f'{n.get("name")}: cambió la geometría')
        break
print('OK' if ok else 'HUBO FALLAS')
sys.exit(0 if ok else 1)
