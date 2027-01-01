#!/usr/bin/env python3
"""NM-16 (CAF, Línea 1): coches con cabina e intermedio para el patio y el taller (revisión 341).

Parte de los GLB del NM-79 (mismo ancho de 2.50 m y alto de 3.60 m) y de la cadena de constructores del MP-68
(scripts/build-mp68-frente335.py, que carga la 334, la 333, la 332 y el constructor del NM-73), de la que reutiliza ventanas, puertas,
techo liso, laca, interior con asientos de carcasa única, postes, jambas y la cabina visible por el parabrisas. Sustituye lo que cambia:
colores, frente redondeado con el naranja envolvente, franja naranja del costado, rejillas y luces. No lee ni modifica el NM-79, el
MP-68 ni los demás modelos: escribe archivos nuevos.

Referencias: diez capturas de pantalla que mandó el usuario (no están en el repositorio): exteriores de las unidades 674, 676, 679, 686 y 690,
tres del interior del salón (asientos naranja, paredes blancas, pasamanos de acero, difusor redondo en el cielo, pantallas de información) y
dos de la cabina de conducción (pupitre gris oscuro con pantalla central, velocímetro, palancas y botones). No se buscaron planos ni
fichas técnicas: las medidas salen del modelo del NM-79 y de lo que se ve en las fotos.

Lo que se ve en las fotos y se modeló:
  - Carrocería plateada con franja naranja bajo las ventanas; techo gris muy claro; ventanas con marco oscuro.
  - Frente redondeado en planta, con cara de "toro": banda naranja gruesa en U que sube por los lados como cuernos y envuelve el mentón;
    dentro, máscara negra con el parabrisas (borde inferior en sonrisa), cara blanca en V con la placa del número y dos bolsas negras
    en las esquinas de abajo con un faro rojo, un piloto pequeño y un arco de luces LED blancas; pantalla de destino ámbar y número de
    la unidad en blanco sobre el vidrio; rejillas negras de lamas en las esquinas del mentón y cubierta del enganche con dos círculos negros.
  - Interior: paredes y cielo blancos, asientos naranja con el respaldo blanco por detrás, piso gris oscuro, postes y arcos de acero.
Lo que NO cambia (no hay fotografías que lo contradigan): bogies, motores, equipo bajo caja, estructura del techo equipado, puerta de
cabina y testero, que siguen siendo los del NM-79. El pupitre de la cabina es el del NM-79: las capturas de la cabina del NM-16 no se
tradujeron todavía a geometría propia. Las cotas son aproximadas, no un plano de fabricante.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-nm16-taller341.py
    python3 scripts/build-ventiladores-338.py NM16        # el mismo ventilador del cielo que los demás trenes

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/NM16_cabina.glb.gz y NM16_intermedio.glb.gz
Requiere numpy, Pillow y scipy. No necesita Blender.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
En el GLB el eje vertical es Y y el ancho es -Z (conversión x, z, -y).
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_mp68_335', Path(__file__).with_name('build-mp68-frente335.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
D, M, T, N, B = C.D, C.M, C.T, C.N, C.B

UNIDAD = '674'                                  # número de la unidad (foto oficial de Metro CDMX)
DESTINO, TERMINAL = '01', 'PANTITLAN'           # pantalla de destino, como en la foto de la unidad 676

# Colores (el taller oscurece los tonos, por eso los claros van un poco más altos que en las fotos).
SILVER = [0.84, 0.86, 0.87, 1]                  # carrocería plateada
ROOF = [0.86, 0.88, 0.89, 1]
WINDOW_FRAME = [0.065, 0.07, 0.075, 1]
DOOR_GRAY = [0.62, 0.64, 0.66, 1]
WALL_WHITE = [0.90, 0.91, 0.90, 1]
CEILING_LINE = [0.58, 0.60, 0.62, 1]
FLOOR_GRAY = [0.40, 0.41, 0.43, 1]
SEAT_ORANGE = [0.93, 0.24, 0.03, 1]
SEAT_BACK = [0.88, 0.88, 0.86, 1]
STRIPE_ORANGE = [0.97, 0.31, 0.04, 1]
ORANGE_SRGB, SILVER_SRGB, BUMPER_SRGB = (240, 92, 20), (216, 220, 223), (46, 48, 52)

# Franja del costado (marco de Blender) y cotas del frente
STRIPE_Z = (1.02, 1.46)
WS_Y, WS_Z0, WS_Z1 = 0.99, 2.22, 3.30           # hueco del parabrisas: semiancho y alturas
SEAL = 0.028                                     # burlete negro alrededor del vidrio
P_EXP = 2.7                                      # exponente de la planta del frente (1 = elipse, grande = cuadrado de esquinas redondas)
TEX_Y, TEX_Z0, TEX_Z1 = 1.30, 0.0, 3.76          # rango (y, z) que cubre la textura de la piel
Z_BUMPER = 1.30                                  # bajo esta altura el frente es parachoques gris oscuro
K_ARC, M_CENTER = 14, 15                         # columnas de la piel: arco de cada esquina y centro


class Nose16(T.CafNose):
    """Perfil del frente (z, x): mentón que sobresale, parabrisas con unos 9° de inclinación y visera que se curva hasta el techo."""
    LOW = [(0.0, -8.30), (0.04, -8.41), (0.10, -8.50), (0.17, -8.56)]
    CONTROL = [(1.40, -8.60), (1.60, -8.61), (1.95, -8.60), (2.10, -8.58), (2.30, -8.53), (3.30, -8.36), (3.47, -8.31),
               (3.55, -8.275), (3.63, -8.235), (3.69, -8.20), (3.72, -8.18)]


class Front16(D.Front):
    """Piel del frente con planta de superelipse: cara casi plana y esquinas redondas que enlazan tangentes con el costado."""

    def x_at(self, y, z):
        w, xf, xj = max(self.n.width(min(z, 3.7195)), 1e-6), self.n.xf(z), self.n.x_join(z)
        a = min(abs(y) / w, 1.0)
        return xj - (xj - xf) * (1.0 - a ** P_EXP) ** (1.0 / P_EXP)

    def ycols(self, z):
        w = max(self.n.width(min(z, 3.7195)), 0.02)
        yp = min(WS_Y, w)
        s = np.linspace(0.0, 1.0, K_ARC)
        arc = w - (w - yp) * (1.0 - np.cos(math.pi * s / 2.0))        # de w a yp, con pasos cortos donde la curva es más cerrada
        center = np.linspace(yp, -yp, M_CENTER)[1:-1]
        return list(arc) + list(center) + [-v for v in arc[::-1]]

    def plan_curve(self, z):
        return [(self.x_at(y, z), y) for y in self.ycols(z)]

    def skin(self):
        extra = [3.44, 3.47, 3.50, 3.53, 3.55, 3.569, 3.59, 3.61, 3.63, 3.65, 3.665, 3.68, 3.692, 3.703, 3.7075, 3.7115, 3.7145, 3.7175, 3.7195]
        zs = sorted(set(np.round(self.zs, 4)) | set(extra) | {round(WS_Z0, 4), round(WS_Z1, 4)})
        zs = [z for z in zs if self.n.z_bottom - 1e-9 <= z <= 3.7195 + 1e-9]
        rows = [self.plan_curve(z) for z in zs]
        n = len(rows[0])
        P = np.array([[(x, y, z) for x, y in row] for z, row in zip(zs, rows)], dtype=float).reshape(-1, 3)
        i0, i1 = zs.index(round(WS_Z0, 4)), zs.index(round(WS_Z1, 4))
        j0, j1 = K_ARC - 1, K_ARC - 1 + (M_CENTER - 1)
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
        return tri, B.smooth_normals(tri, idx, 60.0), idx

    def patch(self, y0, y1, z0, z1, off, ny=14, nz=6, flip_u=True):
        ys = np.unique(np.round(np.linspace(y0, y1, max(ny, int(math.ceil(abs(y1 - y0) / 0.05)) + 1)), 6))
        if y1 < y0:
            ys = ys[::-1]
        lo, hi = min(z0, z1), max(z0, z1)
        extra = self.zs[(self.zs > lo + 1e-6) & (self.zs < hi - 1e-6)]
        zs = np.unique(np.round(np.concatenate([np.linspace(z0, z1, nz), extra]), 6))
        if z1 < z0:
            zs = zs[::-1]
        nz, ny = len(zs), len(ys)
        P = np.array([self.point(y, z, off) for z in zs for y in ys])
        UV = np.array([(1 - (y - y0) / (y1 - y0) if flip_u else (y - y0) / (y1 - y0), 1 - (z - z0) / (z1 - z0)) for z in zs for y in ys])
        I = []
        for i in range(nz - 1):
            for j in range(ny - 1):
                a, b, c, d = i * ny + j, i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j
                I += [(a, b, c), (a, c, d)]
        I = np.array(I)
        P2, UV2 = P[I.ravel()], UV[I.ravel()]
        idx = D.orient(P2, np.arange(len(I) * 3).reshape(-1, 3), ('dir', (-1.0, 0.0, 0.0)))
        return P2, D.vertex_normals(P2, idx), idx, UV2

    def smile_patch(self, y0, y1, z_low, z_high, off, ny=40, nz=8, paint_uv=False):
        """Parche entre dos curvas z_low(y) y z_high(y) (funciones de la distancia al eje): sigue la piel como `patch`, pero con el borde
        inferior o superior curvo. Con paint_uv usa la proyección de la pintura del frente (mismos colores que la piel)."""
        ys = np.linspace(y0, y1, ny)
        rows = []
        for y in ys:
            lo, hi = float(z_low(y)), float(z_high(y))
            rows.append([(y, lo + (hi - lo) * k / (nz - 1)) for k in range(nz)])
        P = np.array([[self.point(y, z, off) for (y, z) in col] for col in rows]).reshape(-1, 3)
        UVg = np.array([[((TEX_Y - y) / (2 * TEX_Y), (TEX_Z1 - z) / (TEX_Z1 - TEX_Z0)) for (y, z) in col] for col in rows]).reshape(-1, 2)
        I = []
        for j in range(ny - 1):
            for k in range(nz - 1):
                a, b, c, d = j * nz + k, (j + 1) * nz + k, (j + 1) * nz + k + 1, j * nz + k + 1
                I += [(a, b, c), (a, c, d)]
        I = np.array(I)
        P2 = P[I.ravel()]
        idx = D.orient(P2, np.arange(len(I) * 3).reshape(-1, 3), ('dir', (-1.0, 0.0, 0.0)))
        return P2, D.vertex_normals(P2, idx), idx, (UVg[I.ravel()] if paint_uv else None)


# ---------------------------------------------------------------------------------------------------------------
# Texturas
# ---------------------------------------------------------------------------------------------------------------
def crown_half_width(z):
    return float(C._CROWN(min(max(z, C.CROWN[0][0]), C.CROWN[-1][0]))) if z > C.CROWN[0][0] else 1.2625


# Cara "toro" (se ve en todas las fotos del NM-16): banda naranja gruesa en U que sube por los lados como cuernos y envuelve el mentón; dentro,
# máscara negra con el parabrisas, cara blanca en V con la placa y dos bolsas negras con las luces abajo en las esquinas. Todo en (|y|, z).
WHITE_SRGB, BLACK_SRGB = (232, 235, 236), (17, 18, 21)
ZK, ZBC, BOWL_P = 2.40, 1.666, 2.6              # donde la banda deja de subir recta, fondo del blanco en el centro y forma de la U
SMILE_Z0, SMILE_RISE, SMILE_P = WS_Z0, 0.34, 2.2  # borde inferior del parabrisas: más bajo al centro y sube hacia los lados
POD_TIP, POD_TOP_Z, POD_TOP_Y = (0.24, ZBC), 2.30, 0.80   # bolsa de luces: punta abajo (cerca de la placa) y esquina superior interna
POD_GAP = 0.155                                  # franja blanca entre el parabrisas y las bolsas
TOP_BLACK = 3.58                                 # hasta aquí llega la máscara negra sobre el parabrisas


def band_width(z):
    return np.clip(0.20 - 0.10 * (np.asarray(z, dtype=float) - ZK) / 1.3, 0.10, 0.20)


def smile_z(y):
    """Borde inferior del parabrisas (y lo alto de los cuernos blancos) a la distancia |y| del eje."""
    return SMILE_Z0 + SMILE_RISE * (np.minimum(np.abs(np.asarray(y, dtype=float)), 1.2) / 1.0) ** SMILE_P


def face_half_width(z):
    """Semiancho del interior de la U (lo que queda dentro de la banda naranja)."""
    z = np.asarray(z, dtype=float)
    half = np.array([crown_half_width(v) for v in np.atleast_1d(z)]).reshape(z.shape)
    upper = half - band_width(z)
    k = float(crown_half_width(ZK) - band_width(ZK))
    t = np.clip((ZK - z) / (ZK - ZBC), 0.0, 1.0)
    bowl = k * np.clip(1.0 - t ** BOWL_P, 0.0, 1.0) ** (1.0 / BOWL_P)
    return np.where(z >= ZK, upper, bowl)


def pod_inner_y(z):
    """Borde interno de la bolsa de luces: recta desde la punta hasta la esquina superior interna."""
    slope = (POD_TOP_Y - POD_TIP[0]) / (POD_TOP_Z - POD_TIP[1])
    return POD_TIP[0] + slope * (np.asarray(z, dtype=float) - POD_TIP[1])


def front_paint_png(size=2048):
    """Pintura del frente en coordenadas (y, z) vistas de frente. Se calcula al doble y se reduce para que los bordes salgan suaves."""
    big = size * 2
    u = (np.arange(big) + 0.5) / big
    v = (np.arange(big) + 0.5) / big
    y = TEX_Y - u * 2 * TEX_Y                      # u crece hacia -y (como se lee de frente)
    z = TEX_Z1 - v * (TEX_Z1 - TEX_Z0)
    Y, Z = np.meshgrid(np.abs(y), z)
    inside = (Y < face_half_width(z)[:, None]) & (Z >= ZBC)
    orange = ~inside
    # las bandas laterales se cierran hacia arriba con el arco del techo
    half = np.array([crown_half_width(v) for v in z])[:, None]
    roof = Z >= TOP_BLACK
    mask = inside & ~roof & (Z > smile_z(Y))
    pods = inside & ~roof & (Z < smile_z(Y) - POD_GAP) & (Y > pod_inner_y(Z)) & (Z > POD_TIP[1])
    bumper = Z < Z_BUMPER
    image = np.empty((big, big, 3), dtype=np.float32)
    image[:] = WHITE_SRGB
    image[roof & inside] = SILVER_SRGB
    image[orange] = ORANGE_SRGB
    image[(Z > 3.62) & (Y > half - 0.10)] = ORANGE_SRGB
    image[mask | pods] = BLACK_SRGB
    image[bumper] = BUMPER_SRGB
    # leve degradado vertical: la cara blanca es un poco más clara arriba
    shade = 1.0 + 0.02 * np.clip((Z - 2.0) / 1.2, -1, 1)
    image = np.clip(image * shade[..., None], 0, 255).astype(np.uint8)
    return N.png_bytes(Image.fromarray(image, 'RGB').resize((size, size), Image.LANCZOS))


def sign_png():
    """Pantalla de destino ámbar con el número de línea y la terminal (foto de la unidad 676)."""
    image = Image.new('RGBA', (1280, 160), (16, 10, 4, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1279, 159), outline=(60, 48, 30, 255), width=6)
    draw.rounded_rectangle((24, 20, 176, 140), radius=14, fill=(240, 172, 42, 255))
    draw.text((44, 22), DESTINO, fill=(30, 18, 6, 255), font=B.font(108))
    draw.text((214, 22), TERMINAL, fill=(255, 198, 72, 255), font=B.font(108))
    return N.png_bytes(image)


def glass_number_png():
    return B.text_png(UNIDAD, (236, 238, 238, 255), 640, 192, 176, background=None, letter_spacing=0.05)


def slats_png():
    """Rejilla de lamas horizontales negras con ranuras un poco más claras."""
    image = Image.new('RGBA', (128, 128), (10, 10, 12, 255))
    draw = ImageDraw.Draw(image)
    for k in range(0, 128, 16):
        draw.rectangle((0, k + 10, 127, k + 14), fill=(52, 54, 58, 255))
        draw.rectangle((0, k, 127, k + 2), fill=(2, 2, 3, 255))
    return N.png_bytes(image)


def glare_png():
    image = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for x0, w, a in ((40, 46, 30), (120, 18, 22)):
        draw.polygon([(x0 + 110, 0), (x0 + 110 + w, 0), (x0 - 30 + w, 255), (x0 - 30, 255)], fill=(190, 215, 235, a))
    return N.png_bytes(image)


# ---------------------------------------------------------------------------------------------------------------
# Costados
# ---------------------------------------------------------------------------------------------------------------
def body_details(glb, centers, cab):
    """Franja naranja bajo las ventanas, a todo lo largo del coche (en la cabina desde detrás de la puerta), y canal de lluvia."""
    x_lo, x_hi = T.side_x_range(glb)
    if cab:
        x_lo = max(x_lo, -7.06)
    orange = glb.new_material({
        'name': 'Franja naranja lateral NM16', 'doubleSided': False,
        'pbrMetallicRoughness': {'baseColorFactor': STRIPE_ORANGE, 'metallicFactor': 0.1, 'roughnessFactor': 0.32},
        'emissiveFactor': [0.11, 0.035, 0.004],
        'extensions': {'KHR_materials_clearcoat': {'clearcoatFactor': 0.6, 'clearcoatRoughnessFactor': 0.12}}})
    gutter = glb.new_material({'name': 'Canal de lluvia NM16', 'doubleSided': False,
                               'pbrMetallicRoughness': {'baseColorFactor': [0.05, 0.05, 0.055, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.8}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        P, Nn, I, normal = B.decal(side * 1.2650, x_lo, x_hi - 0.02, STRIPE_Z[0], STRIPE_Z[1], 'y', side)
        parts.append((orange, B.to_gl(P), B.to_gl(Nn), None, B.face_normals_outward(P, I, normal)))
        P, Nn, I, normal = B.decal(side * 1.2650, T.side_x_range(glb)[0] + 0.05, x_hi - 0.05, 3.395, 3.412, 'y', side)
        parts.append((gutter, B.to_gl(P), B.to_gl(Nn), None, B.face_normals_outward(P, I, normal)))
        glb.add_mesh_node(f'{family}__Franja naranja NM16', family, parts)
        if cab:
            joint = glb.new_material({'name': 'Junta oscura de puerta de cabina NM16', 'doubleSided': True,
                                      'pbrMetallicRoughness': {'baseColorFactor': M.DOOR_JOINT, 'metallicFactor': 0.0, 'roughnessFactor': 0.7}})
            lo, hi = sorted((side * 1.2560, side * 1.2700))
            jparts = []
            for x0, x1, z0, z1 in ((-7.795, -7.775, 1.20, 3.17), (-7.105, -7.085, 1.20, 3.17), (-7.795, -7.085, 3.155, 3.175)):
                p, n, i = B.box(x0, x1, lo, hi, z0, z1)
                jparts.append((joint, B.to_gl(p), B.to_gl(n), None, i))
            glb.add_mesh_node(f'{family}__Juntas de cabina NM16', family, jparts)


# ---------------------------------------------------------------------------------------------------------------
# Frente
# ---------------------------------------------------------------------------------------------------------------
def build_front(glb, z_bottom):
    nose = Front16(Nose16(z_bottom))

    def solid(name, color, metal, rough, emissive=None, alpha=None, double=True, strength=None):
        definition = {'name': name, 'doubleSided': double, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveFactor'] = emissive
            if strength:
                definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        if alpha:
            definition['alphaMode'] = 'BLEND'
        return glb.new_material(definition)

    def textured(png, name, emissive=False, strength=1.0, opaque=False, rough=0.5):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': rough}}
        if not opaque:
            definition['alphaMode'] = 'BLEND'
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, PP, NN, UV, II)

    def node(name, parts):
        glb.add_mesh_node('exterior__' + name, 'exterior', [D.to_gl_part(p) for p in parts])

    # Piel con la pintura en la textura (plateado, naranja, parachoques): la UV es la proyección de frente (y, z).
    tex = glb.add_texture(front_paint_png(), 'Pintura del frente NM16')
    glb.js['samplers'][glb.js['textures'][tex]['sampler']].update({'wrapS': 33071, 'wrapT': 33071})
    skin_mat = glb.new_material({
        'name': 'Laca del frente NM16', 'doubleSided': False,
        'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.12, 'roughnessFactor': 0.3},
        'emissiveTexture': {'index': tex}, 'emissiveFactor': [0.17, 0.17, 0.17],
        'extensions': {'KHR_materials_clearcoat': {'clearcoatFactor': 0.7, 'clearcoatRoughnessFactor': 0.12}}})
    PP, NN, II = nose.skin()
    tri = PP[II.ravel()]
    UV = np.stack([(TEX_Y - tri[:, 1]) / (2 * TEX_Y), (TEX_Z1 - tri[:, 2]) / (TEX_Z1 - TEX_Z0)], axis=1)
    node('Piel del frente NM16', [(skin_mat, PP, NN, UV, II)])

    # Bajos del frente: tapa oscura que sigue el contorno de la piel y caja detrás del parachoques.
    hole = solid('Hueco oscuro bajo el frente NM16', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    outline = np.array([(x, y, z_bottom + 0.03) for x, y in nose.plan_curve(z_bottom)])
    Pc = np.vstack([outline, [outline.mean(axis=0)]])
    Ic = [(len(outline), j, (j + 1) % len(outline)) for j in range(len(outline))]
    box = B.box(-7.95, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    node('Hueco bajo el frente NM16', [D.make_part(hole, Pc, Ic, ('dir', (0.0, 0.0, -1.0))), (hole, box[0], box[1], None, box[2])])

    # Parabrisas: vidrio tintado, con el borde inferior en sonrisa (más bajo al centro), y burlete negro. Bajo la sonrisa, dos cuernos blancos
    # cierran el hueco rectangular de la piel con la misma pintura. El hueco de la piel deja ver la cabina.
    def smile_part(material, lo, hi, off, y0=-WS_Y, y1=WS_Y, ny=44, nz=8, paint_uv=False):
        PP_, NN_, II_, UV_ = nose.smile_patch(y0, y1, lo, hi, off, ny, nz, paint_uv)
        return (material, PP_, NN_, UV_, II_)

    tinted = solid('Tinte oscuro de parabrisas NM16', [0.030, 0.042, 0.052, 0.30], 0.30, 0.04, alpha=True, double=False)
    node('Vidrio del parabrisas NM16', [smile_part(tinted, smile_z, lambda y: WS_Z1, 0.012, nz=10)])
    node('Cuernos blancos del frente NM16', [smile_part(skin_mat, lambda y: WS_Z0, smile_z, 0.010, nz=6, paint_uv=True)])
    glare = textured(glare_png(), 'Reflejo del parabrisas NM16', rough=0.1)
    node('Reflejo del parabrisas NM16', [patch_part(glare, -WS_Y, WS_Y, 2.62, WS_Z1 - 0.02, 0.014, 6, 3)])
    seal = solid('Burlete de parabrisas NM16', [0.012, 0.013, 0.015, 1], 0.0, 0.8)
    y_out = WS_Y + SEAL
    z_side = float(smile_z(WS_Y))
    node('Burlete del parabrisas NM16', [
        patch_part(seal, -y_out, y_out, WS_Z1, WS_Z1 + SEAL, 0.011, 20, 2),
        smile_part(seal, lambda y: smile_z(y) - 0.02, smile_z, 0.0125, nz=2),
        patch_part(seal, WS_Y, y_out, z_side, WS_Z1, 0.011, 2, 5), patch_part(seal, -y_out, -WS_Y, z_side, WS_Z1, 0.011, 2, 5)])

    # Pantalla de destino (arriba a la izquierda del vidrio) y número de la unidad en blanco (arriba a la derecha).
    sign = textured(sign_png(), 'Pantalla de destino NM16', emissive=True, strength=0.6)
    node('Pantalla de destino NM16', [patch_part(sign, -0.02, 0.84, 3.13, 3.255, 0.018, 16, 3)])
    number = textured(glass_number_png(), 'Numero en el parabrisas NM16', rough=0.3)
    node('Numero del parabrisas NM16', [patch_part(number, -0.78, -0.20, 3.10, 3.26, 0.017, 8, 3)])

    # Limpiaparabrisas en reposo (brazo y escobilla) sobre el vidrio.
    wiper = solid('Limpiaparabrisas negro NM16', [0.02, 0.02, 0.022, 1], 0.2, 0.5)
    p0, p1 = np.array([0.50, float(smile_z(0.50)) + 0.03]), np.array([-0.05, float(smile_z(0.05)) + 0.60])
    arm = [nose.point(*(p0 + (p1 - p0) * t), 0.034) for t in np.linspace(0, 1, 6)]
    Pa, Na, Ia = N.tube(arm, 0.006, 8)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    q0, q1 = p0 + (p1 - p0) * 0.28 + np.array([-d[1], d[0]]) * 0.02, p1 + np.array([-d[1], d[0]]) * 0.02
    blade = [nose.point(*(q0 + (q1 - q0) * t), 0.030) for t in np.linspace(0, 1, 8)]
    Pb, Nb, Ib = N.tube(blade, 0.011, 8)
    Pp, Np, Ip = N.tube([nose.point(*p0, 0.026), nose.point(*p0, 0.046)], 0.018, 12)
    node('Limpiaparabrisas NM16', [(wiper, Pa, Na, None, Ia), (wiper, Pb, Nb, None, Ib), (wiper, Pp, Np, None, Ip)])

    # Placa blanca con el número en el centro de la cara plateada, con marco negro.
    plate = textured(T.plate_png(UNIDAD, (22, 22, 24, 255), (240, 240, 236, 255)), 'Placa numero frente NM16', opaque=True)
    black = solid('Marco negro de placa NM16', [0.012, 0.012, 0.014, 1], 0.0, 0.6)
    node('Marco de la placa NM16', nose.slab(black, D.rrect(-0.21, 0.21, 1.855, 2.075, 0.015, 2), 0.011))
    node('Placa del numero NM16', [patch_part(plate, -0.195, 0.195, 1.87, 2.06, 0.0125, 8, 3)])

    # Faros: dos aros oscuros con luz roja y un arco de luces LED blancas en cada esquina.
    ring = B.satin(glb, 'Aro oscuro de faro NM16', [0.10, 0.105, 0.11, 1], 0.6, 0.35)
    cavity = solid('Fondo oscuro de faro NM16', [0.02, 0.02, 0.024, 1], 0.1, 0.5)
    red_lamp = solid('Luz roja de cola NM16', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.55, 0.0, 0.0], strength=1.2)
    led = solid('Luz LED blanca NM16', [0.95, 0.97, 1.0, 1], 0.0, 0.15, emissive=[1.0, 1.0, 1.0], strength=2.0)
    lamps, dots = [], []
    for sgn in (1, -1):
        lamps += nose.bezel(sgn * 0.74, 2.00, 0.088, 0.066, 0.026, 0.013, (ring, cavity, red_lamp), 0.050, 0.016)
        lamps += nose.bezel(sgn * 0.91, 2.18, 0.036, 0.026, 0.020, 0.010, (ring, cavity, cavity), 0.022, 0.012)
        for zz in np.linspace(2.38, 1.80, 10):          # arco de luces LED pegado al borde externo de la bolsa
            yy = float(face_half_width(zz)) - 0.05
            dots += nose.slab(led, D.circle(sgn * yy, float(zz), 0.0125, 10), 0.014)
    node('Faros NM16', lamps)
    node('Luces LED NM16', dots)

    # Rejillas negras de lamas en las esquinas del mentón.
    slats = textured(slats_png(), 'Rejilla de lamas del frente NM16', opaque=True, rough=0.6)
    frame = solid('Marco de rejilla del frente NM16', [0.012, 0.012, 0.014, 1], 0.0, 0.7)
    gparts, fparts = [], []
    for sgn in (1, -1):
        y0, y1 = sorted((sgn * 0.62, sgn * 1.02))
        fparts += nose.slab(frame, D.rrect(y0 - 0.012, y1 + 0.012, 1.375, 1.665, 0.02, 3), 0.009)
        gparts.append(patch_part(slats, y1, y0, 1.39, 1.65, 0.0135, 10, 5))
    node('Marcos de rejilla del frente NM16', fparts)
    node('Rejillas del frente NM16', gparts)
    return nose


def coupler(glb):
    """Cubierta del enganche (blanca, con dos círculos negros) sustituyendo el bloque negro del modelo base."""
    for name, x_max, z_max, y_lo, y_hi in (('exterior__Bastidor y equipos gris carbón', -8.66, 0.30, 0.0, 1.15),
                                           ('exterior__Acero inoxidable cepillado', -8.55, 0.22, 0.60, 1.05)):
        node = glb.node_named(name)
        glb.filter_triangles(node, lambda c, x_max=x_max, z_max=z_max, y_lo=y_lo, y_hi=y_hi:
                             (c[:, 0] < x_max) & (np.abs(c[:, 2]) < z_max) & (c[:, 1] > y_lo) & (c[:, 1] < y_hi))
    XT = -8.86
    cover = B.satin(glb, 'Cubierta blanca del enganche NM16', [0.82, 0.84, 0.85, 1], 0.2, 0.4)
    dark = B.satin(glb, 'Boca negra del enganche NM16', [0.02, 0.02, 0.022, 1], 0.1, 0.5)
    bracket = B.satin(glb, 'Soporte del enganche NM16', [0.20, 0.21, 0.22, 1], 0.5, 0.55)
    parts = [(cover, *C.C.part(cover, B.box(XT, XT + 0.34, -0.20, 0.20, 0.60, 1.02))[1:]),
             (bracket, *C.C.part(bracket, B.box(XT + 0.34, -8.30, -0.11, 0.11, 0.66, 0.96))[1:])]
    for sgn in (-1, 1):
        parts.append((dark, *C.C.part(dark, B.cylinder_x(0.0, sgn * 0.085, 0.81, 0.058, XT - 0.012, XT + 0.002, 24))[1:]))
    glb.add_mesh_node('exterior__Cubierta del enganche NM16', 'exterior', parts)


# ---------------------------------------------------------------------------------------------------------------
# Colores del interior y nombres
# ---------------------------------------------------------------------------------------------------------------
def recolor_by_name(glb, fragment, color, **pbr):
    hit = 0
    for material in glb.js['materials']:
        if fragment in material.get('name', ''):
            material['pbrMetallicRoughness']['baseColorFactor'] = list(color)
            material['pbrMetallicRoughness'].update(pbr)
            hit += 1
    return hit


def finish(glb):
    C.finish(glb)
    for material in glb.js['materials']:
        if 'Laca' in material.get('name', '') and 'carroceria' in material.get('name', ''):
            material['emissiveFactor'] = [0.05, 0.052, 0.054]
    recolor_by_name(glb, 'Panel acolchado de asiento', SEAT_ORANGE)
    recolor_by_name(glb, 'Panel crema de respaldo', SEAT_BACK)
    recolor_by_name(glb, 'Zocalo crema de pared', WALL_WHITE)
    recolor_by_name(glb, 'Marco metalico de respaldo', [0.80, 0.82, 0.83, 1])
    for material in glb.js['materials']:
        name = material.get('name', '')
        if 'Panel cielo' in name:
            material['emissiveFactor'] = [0.36, 0.37, 0.38]
        elif 'Friso' in name and 'interior' in name:
            material['emissiveFactor'] = [0.17, 0.18, 0.19]
        elif 'Difusor opalino' in name:
            material['pbrMetallicRoughness']['baseColorFactor'] = [0.93, 0.94, 0.94, 1]
            material['emissiveFactor'] = [0.88, 0.9, 0.92]
    swaps = (('MP68', 'NM16'), ('bermellon', 'plateada'), ('azul verdoso', 'naranja'), ('azul grisaceo', 'blanco'), ('gris azulado', 'gris claro'), ('antideslizante azul', 'antideslizante gris'),
             ('Piso azul antideslizante', 'Piso gris antideslizante'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)


def install():
    M.LACA, M.ROOF_GRAY = SILVER, ROOF
    M.WALL_BLUE, M.FRISO_SLATE = WALL_WHITE, CEILING_LINE
    M.FLOOR_BLUE, M.SEAT_TEAL, M.SEAT_BACK = FLOOR_GRAY, SEAT_ORANGE, SEAT_BACK
    M.DOOR_SILVER, M.FRAME_SILVER = DOOR_GRAY, WINDOW_FRAME
    C.install()
    T.body_details = body_details
    T.build_front = build_front_all
    T.finish = finish


def build_front_all(glb, z_bottom):
    nose = build_front(glb, z_bottom)
    coupler(glb)
    return nose


def main():
    install()
    M.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(M.MODELS / 'NM79_cabina.glb.gz', M.MODELS / 'NM16_cabina.glb.gz')
    b = T.build_intermediate(M.MODELS / 'NM79_intermedio.glb.gz', M.MODELS / 'NM16_intermedio.glb.gz')
    for name in ('NM16_cabina', 'NM16_intermedio'):
        print(name, round((M.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
