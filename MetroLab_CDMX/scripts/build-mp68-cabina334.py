#!/usr/bin/env python3
"""MP-68 (Línea 5), revisión 334: cabina visible por el parabrisas, enganche delantero y luces de posición con lente.

Parte del constructor de la revisión 333 (scripts/build-mp68-detalles333.py) y le agrega:

- Parabrisas: la piel naranja del frente ya no tapa el hueco del vidrio (antes el vidrio era una capa sobre la piel y un fondo oscuro la
  escondía) y el vidrio teñido se aclara, de modo que desde fuera se ve el interior de la cabina, como en las fotos de las unidades 069 y 098.
- Cabina: tabique de pared azul grisácea detrás del pupitre, con ventanilla y puerta hacia el salón, forro claro de techo y una lámpara
  de cabina encendida.
- Enganche delantero: cabeza de acero con ojal, soporte y dos mangueras de aire. Cubre el bloque negro que traía el modelo base.
- Luces de posición del frente con lente claro dentro del marco oscuro (fotos de la unidad 098).

Todo es aproximado: sale de fotografías, no de un plano del fabricante. Uso (desde MetroLab_CDMX):
    python3 scripts/build-mp68-cabina334.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location('build_mp68_333', Path(__file__).with_name('build-mp68-detalles333.py'))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
M, T, N, B = D.M, D.T, D.N, D.B

# --- cotas de la cabina (marco de Blender: X largo con el frente en -X, +Y a un costado, Z arriba) -----------------------------------
PART_X0, PART_X1 = -6.575, -6.535      # tabique entre la cabina y el salón (el pupitre termina en -6.60, la primera puerta empieza en -6.49)
WALL_HALF = 1.19                       # semiancho entre las paredes del salón
FLOOR_Z = 1.25
CEIL_Z = 3.12                          # parte alta del tabique
LINER_Z = 3.215                        # forro de techo de la cabina, bajo el borde superior del vidrio (3.27)
WIN_Y, WIN_Z0, WIN_Z1 = 0.30, 2.05, 2.85
DOOR_Y0, DOOR_Y1, DOOR_Z1 = 0.42, 1.10, 2.95


def part(material, geometry):
    P, Nn, I = geometry
    return (material, B.to_gl(P), B.to_gl(Nn), None, I)


def new_material(glb, name, color, metal=0.0, rough=0.6, emissive=None, strength=None, alpha=False, double=True):
    definition = {'name': name, 'doubleSided': double,
                  'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
    if emissive:
        definition['emissiveFactor'] = emissive
        if strength:
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
    if alpha:
        definition['alphaMode'] = 'BLEND'
    return glb.new_material(definition)


# ---------------------------------------------------------------------------------------------------------------
# Cabina
# ---------------------------------------------------------------------------------------------------------------
def cab_interior(glb):
    """Tabique con ventanilla y puerta, forro de techo y lámpara. Solo el coche con cabina (el intermedio no tiene pupitre)."""
    if not any(n.get('name') == 'Panel instrumentos147' for n in glb.nodes):
        return 0
    wall = glb.material('Panel interior gris claro referencia39 NE92')
    frame = B.satin(glb, 'Marco de ventanilla de tabique MP68', [0.78, 0.80, 0.82, 1], 0.85, 0.3)
    door = B.satin(glb, 'Hoja de puerta de tabique MP68', [0.62, 0.66, 0.68, 1], 0.35, 0.5)
    liner = B.satin(glb, 'Forro de techo de cabina MP68', [0.80, 0.84, 0.86, 1], 0.05, 0.7)
    handle = B.satin(glb, 'Manija de tabique MP68', [0.84, 0.86, 0.88, 1], 0.9, 0.25)
    pane = new_material(glb, 'Tinte de ventanilla de tabique MP68', [0.16, 0.24, 0.30, 0.38], 0.2, 0.08, alpha=True, double=True)
    lamp = new_material(glb, 'Lampara de cabina MP68', [0.95, 0.94, 0.88, 1], 0.0, 0.4, emissive=[1.0, 0.96, 0.86], strength=1.5)

    wall_parts = []
    x0, x1 = PART_X0, PART_X1
    for (y0, y1, z0, z1) in ((-WALL_HALF, WALL_HALF, FLOOR_Z, WIN_Z0), (-WALL_HALF, WALL_HALF, WIN_Z1, CEIL_Z),
                             (-WALL_HALF, -WIN_Y, WIN_Z0, WIN_Z1), (WIN_Y, WALL_HALF, WIN_Z0, WIN_Z1)):
        wall_parts.append(part(wall, B.box(x0, x1, y0, y1, z0, z1)))
    glb.add_mesh_node('interior__Tabique de cabina MP68', 'interior', wall_parts)

    # Marco cromado y vidrio de la ventanilla central.
    t = 0.022
    fparts = [part(frame, B.box(x0 - 0.006, x1 + 0.004, -WIN_Y - t, WIN_Y + t, WIN_Z0 - t, WIN_Z0)),
              part(frame, B.box(x0 - 0.006, x1 + 0.004, -WIN_Y - t, WIN_Y + t, WIN_Z1, WIN_Z1 + t)),
              part(frame, B.box(x0 - 0.006, x1 + 0.004, -WIN_Y - t, -WIN_Y, WIN_Z0, WIN_Z1)),
              part(frame, B.box(x0 - 0.006, x1 + 0.004, WIN_Y, WIN_Y + t, WIN_Z0, WIN_Z1))]
    glb.add_mesh_node('interior__Marco de ventanilla de tabique MP68', 'interior', fparts)
    glb.add_mesh_node('interior__Vidrio de ventanilla de tabique MP68', 'interior',
                      [part(pane, B.box(x0 + 0.012, x0 + 0.018, -WIN_Y, WIN_Y, WIN_Z0, WIN_Z1))])

    # Hoja de la puerta hacia el salón (cara hacia el pasillo), con ventana angosta y manija.
    leaf = [part(door, B.box(x1, x1 + 0.016, DOOR_Y0, DOOR_Y1, FLOOR_Z, DOOR_Z1))]
    leaf.append(part(frame, B.box(x1 + 0.012, x1 + 0.02, DOOR_Y0 - 0.012, DOOR_Y0, FLOOR_Z, DOOR_Z1 + 0.012)))
    leaf.append(part(frame, B.box(x1 + 0.012, x1 + 0.02, DOOR_Y1, DOOR_Y1 + 0.012, FLOOR_Z, DOOR_Z1 + 0.012)))
    leaf.append(part(frame, B.box(x1 + 0.012, x1 + 0.02, DOOR_Y0 - 0.012, DOOR_Y1 + 0.012, DOOR_Z1, DOOR_Z1 + 0.012)))
    leaf.append(part(pane, B.box(x1 + 0.016, x1 + 0.021, DOOR_Y0 + 0.14, DOOR_Y1 - 0.14, 2.15, 2.80)))
    leaf.append(part(handle, B.box(x1 + 0.016, x1 + 0.034, DOOR_Y0 + 0.05, DOOR_Y0 + 0.075, 1.90, 2.12)))
    glb.add_mesh_node('interior__Puerta del tabique de cabina MP68', 'interior', leaf)

    # Forro del techo de la cabina (más angosto hacia la nariz) y lámpara encendida.
    lparts = [part(liner, B.box(-8.40, -7.76, -0.70, 0.70, LINER_Z, LINER_Z + 0.014)),
              part(liner, B.box(-7.76, PART_X0, -1.12, 1.12, LINER_Z, LINER_Z + 0.014))]
    glb.add_mesh_node('interior__Forro de techo de cabina MP68', 'interior', lparts)
    glb.add_mesh_node('interior__Lampara de cabina MP68', 'interior', [part(lamp, B.box(-7.42, -6.92, -0.09, 0.09, LINER_Z - 0.006, LINER_Z))])
    return 1


# ---------------------------------------------------------------------------------------------------------------
# Frente: enganche y lentes de las luces de posición
# ---------------------------------------------------------------------------------------------------------------
def coupler_and_lenses(glb, z_bottom):
    # El modelo base trae el enganche como un bloque negro: parte en la malla del bastidor y parte en la de acero. Se quita el bloque
    # (triángulos al frente y al centro) y se pone uno propio.
    for name, x_max, z_max, y_lo, y_hi in (('exterior__Bastidor y equipos gris carbón', -8.66, 0.30, 0.0, 1.15),
                                           ('exterior__Acero inoxidable cepillado', -8.55, 0.22, 0.60, 1.05)):
        node = glb.node_named(name)
        glb.filter_triangles(node, lambda c, x_max=x_max, z_max=z_max, y_lo=y_lo, y_hi=y_hi:
                             (c[:, 0] < x_max) & (np.abs(c[:, 2]) < z_max) & (c[:, 1] > y_lo) & (c[:, 1] < y_hi))
    XT = -8.95                                   # punta del enganche
    steel = B.satin(glb, 'Cabeza de enganche MP68', [0.40, 0.42, 0.44, 1], 0.6, 0.45)
    dark = B.satin(glb, 'Ojal del enganche MP68', [0.035, 0.035, 0.04, 1], 0.2, 0.6)
    bracket = B.satin(glb, 'Soporte del enganche MP68', [0.20, 0.21, 0.22, 1], 0.5, 0.55)
    hose = B.satin(glb, 'Manguera de aire MP68', [0.02, 0.02, 0.022, 1], 0.0, 0.7)
    parts = [part(steel, B.box(XT, XT + 0.30, -0.175, 0.175, 0.64, 1.02)),
             part(bracket, B.box(XT + 0.30, -8.30, -0.11, 0.11, 0.70, 0.96)),
             part(steel, B.cylinder_x(0.0, 0.0, 0.83, 0.105, XT - 0.010, XT + 0.003, 28)),
             part(dark, B.cylinder_x(0.0, 0.0, 0.83, 0.068, XT - 0.015, XT - 0.005, 24)),
             part(steel, B.box(XT + 0.03, XT + 0.19, -0.175, -0.150, 0.60, 0.64)),
             part(steel, B.box(XT + 0.03, XT + 0.19, 0.150, 0.175, 0.60, 0.64))]
    for sgn in (-1, 1):
        P, Nn, I = N.tube([(XT + 0.03, sgn * 0.115, 0.66), (XT - 0.045, sgn * 0.115, 0.58), (XT - 0.01, sgn * 0.115, 0.48), (XT + 0.11, sgn * 0.115, 0.46)], 0.018, 10)
        parts.append(part(hose, (P, Nn, I)))
    glb.add_mesh_node('exterior__Enganche delantero MP68', 'exterior', parts)

    nose = D.Front(T.CafNose(z_bottom))
    lens = glb.new_material({'name': 'Lente de luz de posicion MP68', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.88, 0.90, 0.86, 1], 'metallicFactor': 0.1, 'roughnessFactor': 0.2},
                             'emissiveFactor': [0.5, 0.5, 0.42],
                             'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': 1.2}}})
    lparts = []
    for sgn in (-1, 1):
        lparts += nose.slab(lens, D.rrect(sgn * 0.62 - 0.058, sgn * 0.62 + 0.058, 1.656, 1.704, 0.012, 3), 0.021)
    glb.add_mesh_node('exterior__Lentes de luces de posicion MP68', 'exterior', lparts)


def skin_with_window(self):
    """Igual que Front.skin, pero con filas en las alturas del vidrio y columnas en sus costados para abrir el hueco con el borde exacto."""
    zs = sorted(set(np.round(self.zs, 4)) | {round(D.WS_Z0, 4), round(D.WS_Z1, 4)})
    zs = [z for z in zs if z >= self.n.z_bottom - 1e-9]
    rows = []
    for z in zs:
        base = list(self.plan_curve(min(z, 3.7195)))
        # plan_curve: 3 puntos del chaflán izquierdo, 11 de la cara (de +y a -y) y 3 del derecho. Se agregan dos columnas, una tras el
        # primer punto de la cara (+WS_Y) y otra tras el penúltimo (-WS_Y), siempre en la misma posición para que las filas casen.
        # Donde la cara es más angosta que el vidrio (cerca del techo) el punto repite el extremo de la cara.
        def cut(a, b, y_cut):
            if a[1] >= y_cut >= b[1] and a[1] > b[1]:
                t = (a[1] - y_cut) / (a[1] - b[1])
                return (a[0] + t * (b[0] - a[0]), y_cut)
            return a if abs(a[1] - y_cut) < abs(b[1] - y_cut) else b
        plus = cut(base[3], base[4], D.WS_Y)
        minus = cut(base[12], base[13], -D.WS_Y)
        rows.append(base[:4] + [plus] + base[4:13] + [minus] + base[13:])
    n = len(rows[0])
    assert all(len(r) == n for r in rows)
    j0, j1 = 4, 14       # columnas de +WS_Y y -WS_Y
    i0, i1 = zs.index(round(D.WS_Z0, 4)), zs.index(round(D.WS_Z1, 4))
    P = np.array([[(x, y, z) for x, y in row] for z, row in zip(zs, rows)], dtype=float).reshape(-1, 3)
    I = []
    for i in range(len(zs) - 1):
        for j in range(n - 1):
            if i0 <= i < i1 and j0 <= j < j1:
                continue
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            I += [(a, b, c), (a, c, d)]
    tri = P[np.array(I).ravel()]
    idx = np.arange(len(tri)).reshape(-1, 3)
    for k, (a, b, c) in enumerate(idx):
        nrm = np.cross(tri[b] - tri[a], tri[c] - tri[a])
        if np.linalg.norm(nrm) < 1e-14:
            continue
        ref = np.array([-7.0, 0.0, float(np.clip(tri[[a, b, c]][:, 2].mean(), 1.0, 3.3))])
        if np.dot(nrm, tri[[a, b, c]].mean(axis=0) - ref) < 0:
            idx[k] = (a, c, b)
    keep = [k for k, (a, b, c) in enumerate(idx) if np.linalg.norm(np.cross(tri[b] - tri[a], tri[c] - tri[a])) > 1e-12]
    idx = idx[keep]
    return tri, B.smooth_normals(tri, idx, 22.0), idx


def build_front(glb, z_bottom):
    D.build_front(glb, z_bottom)
    coupler_and_lenses(glb, z_bottom)


def interior_more(glb):
    D.interior_more(glb)
    cab_interior(glb)


def finish(glb):
    # El hueco del parabrisas ya está abierto: el fondo oscuro sobra y el vidrio teñido se aclara para ver la cabina.
    if any(n.get('name') == 'exterior__Parabrisas oscuro MP68' for n in glb.nodes):
        glb.remove_node(glb.node_named('exterior__Parabrisas oscuro MP68'))
    for material in glb.js['materials']:
        if material['name'] == 'Tinte oscuro de parabrisas MP68':
            material['pbrMetallicRoughness']['baseColorFactor'][3] = 0.26
    M.finish(glb)


def install():
    D.install()
    D.Front.skin = skin_with_window
    T.build_front = build_front
    T.interior_look = interior_more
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
