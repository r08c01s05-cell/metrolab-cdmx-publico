#!/usr/bin/env python3
"""Verifica la revisión 330 (curvas): techos y frente de los trenes de conducción con normales suavizadas, sin mover geometría.

Para cada GLB de NM22, NM79 y MP82 (cabina e intermedio):
- la malla del techo existe, sus normales son unitarias, finitas y apuntan hacia afuera respecto de sus caras;
- una parte clara de los vértices ya no lleva la normal plana de su cara (es lo que quita las bandas);
- las posiciones de cada esquina de cada cara son exactamente las de git (HEAD) y los UV también, así que la forma es la misma
  (la malla nueva va desindexada: una esquina por vértice).
"""
import gzip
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


def load_head(rel):
    try:
        blob = subprocess.check_output(['git', 'show', f'HEAD:MetroLab_CDMX/{rel}'], cwd=ROOT.parent)
    except subprocess.CalledProcessError:
        return None
    tmp = Path('/tmp') / ('head_' + Path(rel).name)
    tmp.write_bytes(blob)
    return C.File(tmp)


def meshes(glb, wanted):
    out = {}
    for node in glb.js['nodes']:
        if 'mesh' in node and node.get('name') in wanted:
            prim = glb.js['meshes'][node['mesh']]['primitives'][0]
            attrs = {k: glb.read(a) for k, a in prim['attributes'].items()}
            out[node['name']] = (attrs, glb.read(prim['indices']).ravel().reshape(-1, 3))
    return out


for model, targets in C.TARGETS.items():
    names = {prefix + material for prefix, material in targets}
    for part in ('cabina', 'intermedio'):
        rel = f'dist/models/{model}_{part}.glb.gz'
        new = C.File(ROOT / rel)
        old = load_head(rel)
        got = meshes(new, names)
        before = meshes(old, names) if old else {}
        roof = [n for n in got if n.startswith('roof__')]
        if not roof:
            fail(f'{model}_{part}: no hay malla de techo')
            continue
        for name, (attrs, I) in got.items():
            P, N = attrs['POSITION'], attrs['NORMAL']
            if not np.isfinite(N).all():
                fail(f'{model}_{part} {name}: normales no finitas')
                continue
            if not np.allclose(np.linalg.norm(N, axis=1), 1, atol=1e-3):
                fail(f'{model}_{part} {name}: normales no unitarias')
            tri = P[I]
            fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
            if name in before:
                a0, I0 = before[name]
                flat = I0.ravel()
                for key, data in a0.items():
                    if key == 'NORMAL':
                        continue
                    if key not in attrs or not np.array_equal(attrs[key], data[flat]):
                        fail(f'{model}_{part} {name}: cambió {key}')
                ref = a0['NORMAL'][I0].mean(axis=1)
            else:
                ref = N[I].mean(axis=1)
            fn = fn * np.where((fn * ref).sum(axis=1) < 0, -1.0, 1.0)[:, None]
            agree = (N[I] * fn[:, None, :]).sum(axis=2)
            if (agree < -0.05).mean() > 0.001:
                fail(f'{model}_{part} {name}: normales invertidas ({(agree < -0.05).mean():.1%})')
            smooth = (np.linalg.norm(N[I] - fn[:, None, :], axis=2) > 0.05).mean()
            if name in roof and smooth < 0.15:
                fail(f'{model}_{part} {name}: el techo sigue con normales planas ({smooth:.0%} suavizado)')
            print(f'{model}_{part} {name}: {len(I)} caras, {smooth:.0%} de esquinas suavizadas')

print('OK' if ok else 'HUBO FALLAS')
sys.exit(0 if ok else 1)
