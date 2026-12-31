#!/usr/bin/env python3
"""MP-68 (Línea 5), revisión 335: frente continuo con el cuerpo del coche.

El frente de la revisión 334 se veía como una pieza puesta encima del coche. Había tres causas:

- La parte alta de la piel naranja seguía un arco mucho más angosto que el techo (hasta 40 cm menos en la curva de la corona), así que el techo
  gris sobresalía como una tapa y la cuña de los chaflanes se cortaba en la altura de la cornisa.
- Los paneles interiores de pared de la cabina llegaban hasta x = -8.2 y asomaban por fuera de la cuña como un pilar gris con líneas.
- Dos tubos cromados del modelo base quedaban flotando junto al frente.

Esta revisión hace que la piel del frente siga la misma corona que el techo, prolonga la cuña hasta arriba (el techo empieza donde termina
el costado plano, en x = -7.77, y el naranja lo envuelve hacia delante), recorta los paneles interiores que asomaban y quita los tubos.
Todo es aproximado: sale de fotografías, no de un plano del fabricante. Uso (desde MetroLab_CDMX):
    python3 scripts/build-mp68-frente335.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

_spec = importlib.util.spec_from_file_location('build_mp68_334', Path(__file__).with_name('build-mp68-cabina334.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
D, M, T, N, B = C.D, C.M, C.T, C.N, C.B

X_SIDE = -7.77                                   # donde termina el costado plano y empieza la cuña
# Corona del techo en su borde delantero: (altura, semiancho). Sale de los vértices del techo del modelo base.
CROWN = [(3.412, 1.2625), (3.52, 1.255), (3.569, 1.239), (3.62, 1.15), (3.663, 1.013), (3.69, 0.85), (3.705, 0.654), (3.7195, 0.02)]
_CROWN = PchipInterpolator([c[0] for c in CROWN], [c[1] for c in CROWN])
EXTRA_ROWS = [3.44, 3.47, 3.50, 3.53, 3.55, 3.569, 3.59, 3.61, 3.63, 3.65, 3.665, 3.68, 3.692, 3.703, 3.7075, 3.7115, 3.7145, 3.7175, 3.7195]
PANELS = ('wallPos__Panel interior marfil', 'wallNeg__Panel interior marfil')
PANEL_X_MAX = -7.79                              # los paneles interiores no pasan de aquí hacia el frente
ROD = 'exterior__Pasamanos acero pulido'


def crown_width(self, z):
    if z <= CROWN[0][0]:
        return self.W_BODY
    return float(_CROWN(min(z, CROWN[-1][0])))


def side_join(self, z):
    return self.X_JOIN


def skin335(self):
    """La piel del frente con filas extra en la corona para que la curva del techo salga redonda."""
    self.zs = np.array(sorted(set(np.round(self.zs, 4)) | set(EXTRA_ROWS)))
    return C.skin_with_window(self)


def filter_prims(glb, node_index, drop):
    """Quita triángulos de una malla de varios primitivos. drop(centros Nx3 en el marco GLB del padre) -> máscara."""
    node = glb.nodes[node_index]
    matrix = B.local_matrix(node)
    removed = 0
    for prim in glb.js['meshes'][node['mesh']]['primitives']:
        pos = glb.read(prim['attributes']['POSITION'])
        tri = (glb.read(prim['indices']).ravel() if 'indices' in prim else np.arange(len(pos))).reshape(-1, 3)
        centers = (pos[tri].mean(axis=1) @ matrix[:3, :3].T) + matrix[:3, 3]
        keep = ~drop(centers)
        if keep.all():
            continue
        tri = tri[keep]
        used = np.unique(tri)
        remap = np.full(len(pos), -1, dtype=np.int64)
        remap[used] = np.arange(len(used))
        for name, acc in list(prim['attributes'].items()):
            data = glb.read(acc)
            prim['attributes'][name] = glb.add_accessor(data[used].astype(data.dtype), glb.js['accessors'][acc]['type'], 34962)
        prim['indices'] = glb.add_accessor(remap[tri].astype(np.uint32).ravel(), 'SCALAR', 34963)
        removed += int((~keep).sum())
    return removed


def fix_cab_car(glb):
    """Panel interior que asomaba, tubos flotantes y techo que arranca donde termina el costado plano."""
    if not any(n.get('name', '').startswith('exterior__Piel del frente') for n in glb.nodes):
        return          # coche intermedio: no tiene frente
    for name in PANELS:
        node = glb.node_named(name)
        assert 'rotation' not in glb.nodes[node] and 'scale' not in glb.nodes[node]
        filter_prims(glb, node, lambda c: np.stack([c[:, 0], -c[:, 2], c[:, 1]], axis=1)[:, 0] < PANEL_X_MAX)
    if any(n.get('name') == ROD for n in glb.nodes):
        glb.remove_node(glb.node_named(ROD))
    roofs = [i for i, n in enumerate(glb.nodes) if n.get('name', '').startswith('roof__Pintura') and 'del techo' in n['name'] and i != glb.root]
    assert len(roofs) == 1, roofs
    roof = roofs[0]
    assert 'translation' not in glb.nodes[roof] and 'rotation' not in glb.nodes[roof]
    prim = glb.js['meshes'][glb.nodes[roof]['mesh']]['primitives'][0]
    P = glb.read(prim['attributes']['POSITION'])
    front = P[:, 0] < -8.0
    assert 150 < front.sum() < 300, front.sum()
    shift = X_SIDE - float(P[front, 0].min())
    P[front, 0] += shift
    prim['attributes']['POSITION'] = glb.add_accessor(P.astype(np.float32), 'VEC3', 34962)


def finish(glb):
    C.finish(glb)
    fix_cab_car(glb)


def install():
    C.install()
    T.CafNose.width = crown_width
    T.CafNose.x_join = side_join
    D.Front.skin = skin335
    T.finish = finish


def main():
    install()
    M.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(M.MODELS / 'NM79_cabina.glb.gz', M.MODELS / 'MP68_cabina.glb.gz')
    b = T.build_intermediate(M.MODELS / 'NM79_intermedio.glb.gz', M.MODELS / 'MP68_intermedio.glb.gz')
    for name in ('MP68_cabina', 'MP68_intermedio'):
        print(name, round((M.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
