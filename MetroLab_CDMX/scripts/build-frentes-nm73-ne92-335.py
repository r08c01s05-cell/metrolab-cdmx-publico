#!/usr/bin/env python3
"""NM-73 (Línea 4) y NE-92 (Línea 3), revisión 335: frente continuo con el cuerpo del coche.

Mismo defecto y misma corrección que el MP-68 (ver scripts/build-mp68-frente335.py): la parte alta de la piel del frente seguía un arco más
angosto que el techo y este sobresalía como una tapa; los paneles interiores de la cabina y dos tubos cromados del modelo base asomaban
por fuera de la cuña. Aquí se aplican los mismos cambios a los dos constructores anteriores. Aproximado, de fotografías, sin planos.
Uso (desde MetroLab_CDMX), un modelo por ejecución (el coche intermedio no cambia):
    python3 scripts/build-frentes-nm73-ne92-335.py NM73
    python3 scripts/build-frentes-nm73-ne92-335.py NE92
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location('build_mp68_frente335', Path(__file__).with_name('build-mp68-frente335.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
M, T, N, B = F.M, F.T, F.N, F.B


def patch_nose(cls):
    """Corona del techo como ancho, costado plano hasta x = -7.77 y filas extra en la curva."""
    cls.width = F.crown_width
    cls.x_join = F.side_join
    original = N.Nose.__init__

    def init(self, z_bottom):
        original(self, z_bottom)
        zs = np.array(sorted(set(np.round(self.zs, 4)) | set(F.EXTRA_ROWS)))
        self.xs = np.interp(zs, self.zs, self.xs)
        self.zs = zs
    cls.__init__ = init


def sink_panel_edges(glb):
    """El panel frontal gris del NE-92 seguía la piel con 2 cm de sobresalto y terminaba en un borde recto que se veía como una lengüeta
    en la esquina redondeada. Sus extremos laterales se hunden hasta un centímetro bajo la piel."""
    node = glb.node_named('exterior__Panel frontal gris NE92')
    assert 'translation' not in glb.nodes[node] and 'rotation' not in glb.nodes[node] and 'scale' not in glb.nodes[node]
    for prim in glb.js['meshes'][glb.nodes[node]['mesh']]['primitives']:
        P = glb.read(prim['attributes']['POSITION'])
        t = np.clip((np.abs(P[:, 2]) - 0.95) / (1.16 - 0.95), 0.0, 1.0)
        P[:, 0] += 0.03 * t * t
        prim['attributes']['POSITION'] = glb.add_accessor(P.astype(np.float32), 'VEC3', 34962)


def wrap(module, extra=None):
    original = module.finish

    def finish(glb):
        original(glb)
        F.fix_cab_car(glb)
        if extra:
            extra(glb)
    module.finish = finish


def main(argv):
    name = (argv[0] if argv else '').upper()
    if name not in ('NM73', 'NE92'):
        sys.exit('Uso: build-frentes-nm73-ne92-335.py NM73|NE92')
    module = T if name == 'NM73' else N
    M.MODELS.mkdir(exist_ok=True)
    patch_nose(T.CafNose if name == 'NM73' else N.Nose)
    wrap(module, sink_panel_edges if name == 'NE92' else None)
    size = module.build_cab(M.MODELS / 'NM79_cabina.glb.gz', M.MODELS / f'{name}_cabina.glb.gz')
    print(name, round((M.MODELS / f'{name}_cabina.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido; GLB sin comprimir:', size)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
