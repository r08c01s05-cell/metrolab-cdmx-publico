#!/usr/bin/env python3
"""Revisión 338: ventiladores del cielo de los ocho trenes con el aspecto de la fotografía de referencia del usuario.

La foto (un tren de la Línea 2) muestra un recuadro con dos tornillos y una junta oscura dentro de un marco del color del cielo, un
plato circular con cuatro aros escalonados, rejilla de malla romboidal al fondo, varillas radiales, una tapa central en forma de copa
y hollín en la parte baja de los aros. El usuario aclaró que el ventilador es el mismo en todos los trenes y solo cambia el color:
negro en general y amarillo en la Línea 2 (NM-02).

Este script parchea los GLB ya generados (cabina e intermedio de NM22, NM79, MP82, NM02, NM83A, NE92, NM73 y MP68): en cada bahía
quita lo que había (caja gris, difusor de la Línea 8, imagen plana gris, registro marfil del NM-22, panel naranja del NM-02) y pone
el ventilador modelado en 3D. Se corre después de los constructores de cada tren y es idempotente sobre sus propios nodos.

Cada ventilador es un nodo vacío con la misma marca que tenía el difusor de la Línea 8 (`detail140 = ceiling_diffuser`, familia
`roof`) y un hijo por material. El marco toma el color y el emisivo del cielo de cada tren.

Las cotas salen de la foto tomando como escala los tubos de aluminio (unos 35 mm de diámetro); son aproximadas, no un plano de
fabricante: recuadro de 0.46 m, aro exterior de 0.32 m de diámetro, cuatro aros más la tapa central.
"""
import importlib.util
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

_spec = importlib.util.spec_from_file_location('build_nm83a', Path(__file__).with_name('build-nm83a-taller315.py'))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
MODELS = B.MODELS

# Niveles verticales (se fijan con set_levels según el cielo de cada tren)
Z_CEIL = Z_FRAME = Z_PLATE = Z_MESH = Z_GAP = 0.0
PLATE_HALF, PLATE_R = 0.23, 0.020
OPEN_HALF, OPEN_R = 0.238, 0.020
FRAME_HALF, FRAME_R = 0.275, 0.065
APERTURE = 0.168                    # radio del plato circular
RINGS = (0.159, 0.132, 0.102, 0.072)
RING_DEPTH = (0.010, 0.022, 0.034, 0.046)     # cuánto sobresale cada aro por debajo del frente del recuadro
CUP_R, CUP_DEPTH = 0.041, 0.058
SEG = 48
SPOKES = 12
NODE = 'Ventilador del cielo'
OLD_YELLOW_NM73 = 'Ventilador amarillo del cielo NM73'      # nodos de la revisión 337, que se reemplazan

# Colores: la foto es amarilla (Línea 2); en el resto de los trenes el ventilador es negro.
THEMES = {
    'amarillo': {
        'plate': (248, 168, 12), 'ring': (248, 168, 12), 'soot': (24, 20, 10), 'soot_scale': 1.0,
        'mesh_bg': (12, 12, 11), 'mesh_line': (150, 126, 60), 'spokes': [0.58, 0.44, 0.10, 1], 'spokes_em': [0.18, 0.14, 0.03],
        'plate_em': 0.78, 'ring_em': 0.58, 'mesh_em': 0.60, 'plate_rough': 0.42, 'ring_rough': 0.62, 'colors': 48,
    },
    'negro': {
        'plate': (46, 46, 48), 'ring': (60, 60, 62), 'soot': (112, 110, 102), 'soot_scale': 0.45,
        'mesh_bg': (8, 8, 8), 'mesh_line': (104, 102, 94), 'spokes': [0.20, 0.20, 0.21, 1], 'spokes_em': [0.10, 0.10, 0.10],
        'plate_em': 1.0, 'ring_em': 1.0, 'mesh_em': 0.75, 'plate_rough': 0.38, 'ring_rough': 0.5, 'colors': 48,
    },
}

# Nodos que se quitan en cada familia de modelos (por nombre exacto o por prefijo)
FAMILY_REMOVE = ('Ventilacion techo39', 'Difusor_L8_referencia140', 'interior__Rejillas circulares de ventilacion')
TRAINS = {
    'NM22': {'theme': 'negro', 'z_ceil': 3.339, 'frame': ([0.72, 0.74, 0.67, 1], None), 'scene_level': False,
             'centers': {'cabina': (-4.9, -0.9, 3.1), 'intermedio': (-4.9, -0.9, 3.1)},
             'remove': ('Registro ventilacion53', 'Cavidad circular ventilacion53', 'Anillos ventilacion circular53', 'Radios difusor53')},
    'NM79': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'MP82': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.785, -0.06, 3.68), 'intermedio': (-3.785, -0.06, 3.68)}},
    'NM02': {'theme': 'amarillo', 'z_ceil': 3.31, 'frame': ([0.82, 0.80, 0.72, 1], None), 'scene_level': False,
             'centers': {'cabina': (-5.91, -1.26, 3.38), 'intermedio': (-5.49, 0.0, 5.49)},
             'remove': ('Cielo interior \u00b7 Panel de ventilaci\u00f3n naranja', 'Cielo interior \u00b7 Rejilla naranja'),
             'inherit': 'Cielo interior \u00b7 Panel de ventilaci\u00f3n naranja'},   # hereda pieza, despiece y familia
    'NM83A': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
              'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'NE92': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'NM73': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'MP68': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'NC82': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'FE07': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'NM16': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'FM86': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
             'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'FM95A': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
              'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
    'FE10': {'theme': 'negro', 'z_ceil': 3.257, 'scene_level': True, 'remove': FAMILY_REMOVE,
              'centers': {'cabina': (-3.8, 0.2, 4.2), 'intermedio': (-3.8, 0.2, 4.2)}},
}


def set_levels(z_ceil):
    """Fija los niveles del ventilador a partir de la cara baja del cielo."""
    global Z_CEIL, Z_FRAME, Z_PLATE, Z_MESH, Z_GAP
    Z_CEIL = z_ceil
    Z_FRAME = z_ceil - 0.0175           # frente del marco (1.75 cm bajo el cielo)
    Z_PLATE = Z_FRAME + 0.0025          # frente del recuadro (hundido 2.5 mm)
    Z_MESH = Z_PLATE + 0.012            # plano de la malla, dentro del plato
    Z_GAP = Z_MESH + 0.002              # fondo oscuro de la junta: detrás de la malla y bajo el cielo


# ---------------------------------------------------------------------------------------------------------------
# Texturas
# ---------------------------------------------------------------------------------------------------------------
def png(image, colors=None):
    """PNG; con `colors` se reduce a una paleta (sin tramado) para no engordar el GLB."""
    if colors:
        image = image.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE)
    buffer = io.BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


def smooth_noise(rng, size, cells, amplitude):
    small = rng.normal(0.0, 1.0, (cells, cells)).astype(np.float32)
    image = Image.fromarray(small).resize((size, size), Image.BICUBIC)
    return np.asarray(image, dtype=np.float32) * amplitude


def plate_texture(theme):
    """Recuadro visto desde abajo: color del tema, desigualdad suave, suciedad en bordes y alrededor del plato."""
    size = 384
    rng = np.random.default_rng(337)
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    x, y = (xs - size / 2) / size * 2 * PLATE_HALF, (ys - size / 2) / size * 2 * PLATE_HALF
    base = np.array(theme['plate'], dtype=np.float32)
    shade = 1.0 + smooth_noise(rng, size, 9, 0.035) + smooth_noise(rng, size, 40, 0.012)
    rgb = base[None, None, :] * shade[:, :, None]
    edge = np.minimum(PLATE_HALF - np.abs(x), PLATE_HALF - np.abs(y))                 # distancia al borde del recuadro
    soot = 0.55 * np.exp(-edge / 0.006) * (0.45 + 0.55 * (y > 0))                       # junta sucia, más en la parte baja
    r = np.hypot(x, y)
    ring = np.exp(-np.maximum(r - APERTURE, 0.0) / 0.020) * (r > APERTURE - 0.004)
    lower = np.clip(0.5 + 1.2 * y / np.maximum(r, 1e-4), 0.0, 1.0) ** 2                 # suciedad del plato en su lado bajo
    soot = np.clip(soot + 0.34 * ring * lower * (0.8 + smooth_noise(rng, size, 10, 0.18)), 0.0, 0.75) * theme['soot_scale']
    dirt = np.array(theme['soot'], dtype=np.float32)
    rgb = rgb * (1.0 - soot[:, :, None]) + dirt[None, None, :] * soot[:, :, None]
    return png(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB'), theme['colors'])


def ring_texture(theme):
    """Pared de un aro: u = ángulo, v = 0 abajo (borde) a 1 arriba, con suciedad hacia el borde bajo."""
    w, h = 256, 64
    rng = np.random.default_rng(338)
    u = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    base = np.array(theme['ring'], dtype=np.float32)
    angular = np.clip(0.5 + 0.6 * np.sin(u * 2 * math.pi + 0.7), 0, 1)
    soot = np.clip((1.0 - v) * 0.9 * (0.30 + 0.70 * angular) + rng.normal(0.0, 0.05, (h, w)), 0.0, 0.88) * theme['soot_scale']
    dirt = np.array(theme['soot'], dtype=np.float32)
    rgb = base[None, None, :] * (1.0 - soot[:, :, None]) + dirt[None, None, :] * soot[:, :, None]
    return png(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB'), 32)


def mesh_texture(theme):
    """Malla expandida de rombos (de unos 6 mm): fondo oscuro con alambres del tono del tema."""
    size = 384
    image = Image.new('RGB', (size, size), theme['mesh_bg'])
    draw = ImageDraw.Draw(image)
    pitch = 10
    for k in range(-size, 2 * size, pitch):
        draw.line((k, 0, k + size, size), fill=theme['mesh_line'], width=1)
        draw.line((k, size, k + size, 0), fill=theme['mesh_line'], width=1)
    return png(image, 8)


# ---------------------------------------------------------------------------------------------------------------
# Geometría (marco Blender: X largo, Y lateral, Z arriba; se pasa a GLB al final). Todo en coordenadas locales del ventilador.
# ---------------------------------------------------------------------------------------------------------------
def rounded_square(half, radius, n=6):
    points = []
    for cx, cy, a0 in ((half - radius, half - radius, 0), (-(half - radius), half - radius, 90),
                       (-(half - radius), -(half - radius), 180), (half - radius, -(half - radius), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            points.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return np.array(points, dtype=float)


def rounded_square_ray(half, radius, count):
    """`count` puntos del borde del cuadrado redondeado, uno por cada ángulo equiespaciado desde el centro."""
    points = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s = math.cos(a), math.sin(a)
        t = half / max(abs(c), abs(s))
        x, y = t * c, t * s
        if abs(x) > half - radius + 1e-9 and abs(y) > half - radius + 1e-9:
            cx, cy = (half - radius) * math.copysign(1, x), (half - radius) * math.copysign(1, y)
            b = c * cx + s * cy
            t = b + math.sqrt(max(b * b - (cx * cx + cy * cy - radius * radius), 0.0))
            x, y = t * c, t * s
        points.append((x, y))
    return np.array(points, dtype=float)


def circle_like(poly, radius):
    """Círculo con un vértice por cada vértice de `poly`, en el mismo ángulo (para unir tiras sin torcerlas)."""
    angles = np.arctan2(poly[:, 1], poly[:, 0])
    return np.stack([radius * np.cos(angles), radius * np.sin(angles)], axis=1)


def circle(radius, seg=SEG):
    t = np.arange(seg) * 2 * math.pi / seg
    return np.stack([radius * np.cos(t), radius * np.sin(t)], axis=1)


class Part:
    """Una malla con un solo material: posiciones, normales, UV e índices."""

    def __init__(self, material):
        self.material = material
        self.P, self.N, self.UV, self.I = [], [], [], []

    def add(self, P, N, UV, I):
        base = sum(len(p) for p in self.P)
        self.P.append(np.asarray(P, dtype=float))
        self.N.append(np.asarray(N, dtype=float))
        self.UV.append(np.asarray(UV, dtype=float))
        self.I.append(np.asarray(I, dtype=np.int64) + base)

    def done(self, dx):
        P, N, UV, I = np.vstack(self.P), np.vstack(self.N), np.vstack(self.UV), np.vstack(self.I)
        P = P + np.array([dx, 0.0, 0.0])
        Pg, Ng = B.to_gl(P), B.to_gl(N)
        a, b, c = Pg[I[:, 0]], Pg[I[:, 1]], Pg[I[:, 2]]
        geometric = np.cross(b - a, c - a)
        wanted = Ng[I[:, 0]] + Ng[I[:, 1]] + Ng[I[:, 2]]
        flip = np.einsum('ij,ij->i', geometric, wanted) < 0
        I = I.copy()
        I[flip] = I[flip][:, [0, 2, 1]]
        return self.material, Pg, Ng, UV, I


def planar_uv(P, size):
    return np.stack([P[:, 0] / size + 0.5, 0.5 - P[:, 1] / size], axis=1)


def add_strip(part, outer, inner, z_outer, z_inner, normal, uv_size):
    K = len(outer)
    P = np.vstack([np.column_stack([outer, np.full(K, z_outer)]), np.column_stack([inner, np.full(K, z_inner)])])
    N = np.tile(np.asarray(normal, dtype=float), (2 * K, 1))
    I = []
    for k in range(K):
        k2 = (k + 1) % K
        I += [(k, k2, K + k2), (k, K + k2, K + k)]
    part.add(P, N, planar_uv(P, uv_size), I)


def add_fan(part, poly, z, normal, uv_size):
    K = len(poly)
    P = np.vstack([[0.0, 0.0, z], np.column_stack([poly, np.full(K, z)])])
    N = np.tile(np.asarray(normal, dtype=float), (K + 1, 1))
    I = [(0, 1 + k, 1 + (k + 1) % K) for k in range(K)]
    part.add(P, N, planar_uv(P, uv_size), I)


def add_wall(part, poly_a, z_a, poly_b, z_b, inward=False, v_a=0.0, v_b=1.0):
    """Pared entre dos polígonos del mismo número de vértices; normales hacia afuera (o hacia adentro)."""
    K = len(poly_a)
    P = np.vstack([np.column_stack([poly_a, np.full(K, z_a)]), np.column_stack([poly_b, np.full(K, z_b)])])
    radial = np.vstack([poly_a, poly_b])
    length = np.maximum(np.linalg.norm(radial, axis=1), 1e-9)
    N = np.column_stack([radial / length[:, None], np.zeros(2 * K)]) * (-1.0 if inward else 1.0)
    u = np.arange(K) / K
    UV = np.vstack([np.column_stack([u, np.full(K, v_a)]), np.column_stack([u, np.full(K, v_b)])])
    I = []
    for k in range(K):
        k2 = (k + 1) % K
        I += [(k, k2, K + k2), (k, K + k2, K + k)]
    part.add(P, N, UV, I)


def add_cylinder_wall(part, radius, z_bottom, z_top, seg=SEG):
    """Pared cilíndrica con costura: u = ángulo, v = 0 abajo (borde) a 1 arriba."""
    t = np.linspace(0, 2 * math.pi, seg + 1)
    P, N, UV = [], [], []
    for k, a in enumerate(t):
        for z, v in ((z_bottom, 0.0), (z_top, 1.0)):
            P.append((radius * math.cos(a), radius * math.sin(a), z))
            N.append((math.cos(a), math.sin(a), 0.0))
            UV.append((k / seg, v))
    I = []
    for k in range(seg):
        a, b, c, d = 2 * k, 2 * k + 1, 2 * k + 2, 2 * k + 3
        I += [(a, c, b), (b, c, d)]
    part.add(P, N, UV, I)


def add_box(part, center, size):
    """Caja sin la cara de arriba (queda contra el cielo)."""
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    corners = {(sx, sy, sz): (cx + sx * hx, cy + sy * hy, cz + sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)}
    faces = (((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (0, 0, -1)),
             ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (0, -1, 0)),
             ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1), (1, 0, 0)),
             ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1), (0, 1, 0)),
             ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 0, 0)))
    for *quad, normal in faces:
        P = np.array([corners[q] for q in quad])
        part.add(P, np.tile(np.array(normal, dtype=float), (4, 1)), np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float), [(0, 1, 2), (0, 2, 3)])


def build_fan(materials):
    """Devuelve las partes (una por material) de un ventilador centrado en el origen local."""
    m = materials
    down = (0.0, 0.0, -1.0)
    frame, gap, plate, mesh, rings, metal, screws = (Part(m[k]) for k in ('frame', 'gap', 'plate', 'mesh', 'rings', 'spokes', 'screws'))
    outer, opening = rounded_square(FRAME_HALF, FRAME_R), rounded_square(OPEN_HALF, OPEN_R)
    big = rounded_square(FRAME_HALF + 0.012, FRAME_R + 0.008)
    add_strip(frame, outer, opening, Z_FRAME, Z_FRAME, down, 0.6)                      # frente del marco
    add_wall(frame, big, Z_CEIL, outer, Z_FRAME)                                         # costado que sube al cielo
    add_wall(frame, opening, Z_FRAME, opening, Z_GAP, inward=True)                       # borde interior del hueco
    add_fan(gap, opening, Z_GAP, down, 0.6)                                              # fondo negro de la junta
    face = rounded_square_ray(PLATE_HALF, PLATE_R, 2 * SEG)
    add_strip(plate, face, circle(APERTURE + 0.004, 2 * SEG), Z_PLATE, Z_PLATE, down, 2 * PLATE_HALF)
    add_wall(plate, circle(APERTURE + 0.004, 2 * SEG), Z_PLATE, circle(APERTURE, 2 * SEG), Z_MESH, inward=True)   # plato hundido
    add_fan(mesh, circle(APERTURE, 2 * SEG), Z_MESH, down, 2 * APERTURE)                          # rejilla de malla al fondo
    for radius, depth in zip(RINGS, RING_DEPTH):
        z_bottom = Z_PLATE - depth
        add_cylinder_wall(rings, radius, z_bottom, Z_MESH)
        add_strip(rings, circle(radius), circle(radius - 0.004), z_bottom, z_bottom, down, 0.4)   # labio del borde
    add_cylinder_wall(rings, CUP_R, Z_PLATE - CUP_DEPTH, Z_MESH)                         # tapa central en forma de copa
    add_fan(rings, circle(CUP_R), Z_PLATE - CUP_DEPTH, down, 2 * CUP_R)
    add_strip(rings, circle(CUP_R), circle(CUP_R - 0.006), Z_PLATE - CUP_DEPTH, Z_PLATE - CUP_DEPTH - 0.002, down, 0.1)
    for k in range(SPOKES):                                                              # varillas radiales sobre la malla
        a = k * 2 * math.pi / SPOKES + math.pi / 12
        r0, r1 = CUP_R, RINGS[0] - 0.004
        add_box_rotated(metal, a, r0, r1, Z_MESH - 0.003)
    for sx in (-1, 1):                                                                   # dos tornillos en las esquinas
        cx, cy = sx * 0.184, 0.186
        disc = np.array([(cx + 0.011 * math.cos(t), cy + 0.011 * math.sin(t)) for t in np.arange(24) * 2 * math.pi / 24])
        add_fan_at(screws, disc, (cx, cy), Z_PLATE - 0.0006)
    return [frame, gap, plate, mesh, rings, metal, screws]


def add_box_rotated(part, angle, r0, r1, z):
    """Varilla radial de 4 mm de ancho y 4 mm de grosor, de r0 a r1 en la dirección `angle`."""
    c, s = math.cos(angle), math.sin(angle)
    mid, length = (r0 + r1) / 2, r1 - r0
    hx, hy, hz = length / 2, 0.002, 0.002
    local = {(sx, sy, sz): np.array([sx * hx, sy * hy, sz * hz]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)}

    def place(v):
        return np.array([mid * c + v[0] * c - v[1] * s, mid * s + v[0] * s + v[1] * c, z + v[2]])

    faces = (((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (0, 0, -1)),
             ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), (0, -1, 0)),
             ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1), (0, 1, 0)))
    for *quad, normal in faces:
        P = np.array([place(local[q]) for q in quad])
        n = np.array([normal[0] * c - normal[1] * s, normal[0] * s + normal[1] * c, normal[2]], dtype=float)
        part.add(P, np.tile(n, (4, 1)), np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float), [(0, 1, 2), (0, 2, 3)])


def add_fan_at(part, poly, center, z):
    K = len(poly)
    P = np.vstack([[center[0], center[1], z], np.column_stack([poly, np.full(K, z)])])
    N = np.tile(np.array([0.0, 0.0, -1.0]), (K + 1, 1))
    I = [(0, 1 + k, 1 + (k + 1) % K) for k in range(K)]
    part.add(P, N, np.zeros((K + 1, 2)), I)


# ---------------------------------------------------------------------------------------------------------------
# Parche de los GLB
# ---------------------------------------------------------------------------------------------------------------
def make_materials(glb, train, theme_name, frame_color, frame_emissive):
    theme = THEMES[theme_name]
    plate_tex = glb.add_texture(plate_texture(theme), f'Recuadro {theme_name} del ventilador {train}')
    ring_tex = glb.add_texture(ring_texture(theme), f'Aros {theme_name}s del ventilador {train}')
    mesh_tex = glb.add_texture(mesh_texture(theme), f'Malla del ventilador {train}')

    def pbr(**kw):
        return {'metallicFactor': kw.pop('metal', 0.0), 'roughnessFactor': kw.pop('rough', 0.5), **kw}

    def emit(texture, factor):
        return {'emissiveTexture': {'index': texture}, 'emissiveFactor': [factor, factor, factor]}

    frame = {'name': f'Marco del ventilador {train}', 'doubleSided': False,
             'pbrMetallicRoughness': pbr(baseColorFactor=frame_color, rough=0.55)}
    if frame_emissive:
        frame['emissiveFactor'] = frame_emissive
    return {
        'frame': glb.new_material(frame),
        'gap': glb.new_material({'name': f'Junta oscura del ventilador {train}', 'doubleSided': False,
                                 'pbrMetallicRoughness': pbr(baseColorFactor=[0.018, 0.016, 0.012, 1], rough=0.9)}),
        'plate': glb.new_material({'name': f'Recuadro {theme_name} del ventilador {train}', 'doubleSided': False,
                                   'pbrMetallicRoughness': pbr(baseColorTexture={'index': plate_tex}, rough=theme['plate_rough']),
                                   **emit(plate_tex, theme['plate_em'])}),
        'mesh': glb.new_material({'name': f'Malla del ventilador {train}', 'doubleSided': False,
                                  'pbrMetallicRoughness': pbr(baseColorTexture={'index': mesh_tex}, metal=0.4, rough=0.55),
                                  **emit(mesh_tex, theme['mesh_em'])}),
        'rings': glb.new_material({'name': f'Aros {theme_name}s del ventilador {train}', 'doubleSided': True,
                                   'pbrMetallicRoughness': pbr(baseColorTexture={'index': ring_tex}, rough=theme['ring_rough']),
                                   **emit(ring_tex, theme['ring_em'])}),
        'spokes': glb.new_material({'name': f'Varillas del ventilador {train}', 'doubleSided': False,
                                    'pbrMetallicRoughness': pbr(baseColorFactor=theme['spokes'], metal=0.3, rough=0.5),
                                    'emissiveFactor': theme['spokes_em']}),
        'screws': glb.new_material({'name': f'Tornillos del ventilador {train}', 'doubleSided': False,
                                    'pbrMetallicRoughness': pbr(baseColorFactor=[0.05, 0.05, 0.05, 1], metal=0.5, rough=0.5)}),
    }


class Car(B.GLB):
    """GLB de un coche; admite modelos sin nodo raíz 'Coche' (MP-82), cuyos nodos cuelgan directamente de la escena."""

    def __init__(self, path):
        try:
            super().__init__(path)
        except StopIteration:
            self.root = None


def ceiling_look(glb, config):
    """Color y emisivo del cielo del tren, para el marco del ventilador."""
    if 'frame' in config:
        return config['frame']
    for i, node in enumerate(glb.nodes):
        if node.get('name') == 'Cielo interior claro39' and 'mesh' in node:
            prim = glb.js['meshes'][node['mesh']]['primitives'][0]
            material = glb.js['materials'][prim['material']]
            return material['pbrMetallicRoughness'].get('baseColorFactor', [0.8, 0.8, 0.75, 1]), material.get('emissiveFactor')
    raise KeyError('Cielo interior claro39')


def add_fan_node(glb, train, theme_name, parts, scene_level, inherited=None):
    """Un nodo vacío por ventilador (marca `ceiling_diffuser`, familia `roof`) con un hijo por material.

    `inherited` son los extras de la pieza que reemplaza (el NM-02 los usa para su vista de despiece: pieza172, despiece172)."""
    extras = {'detail140': 'ceiling_diffuser', 'source140': 'foto del usuario, rev 338', 'ventilador338': theme_name,
              'familia_visual': 'roof'}
    if inherited:
        extras.update(inherited)
    glb.nodes.append({'name': f'{NODE} {train}', 'children': [], 'extras': dict(extras)})
    index = len(glb.nodes) - 1
    if scene_level or glb.root is None:
        glb.js['scenes'][0]['nodes'].append(index)
    else:
        glb.nodes[glb.root].setdefault('children', []).append(index)
    for part in parts:
        child = glb.add_mesh_node(f'{NODE} {train} \u00b7 {glb.js["materials"][part[0]]["name"]}', extras['familia_visual'], [part], parent=index)
        glb.nodes[child]['extras'] = dict(extras)
    return index


def patch(train, unit):
    config = TRAINS[train]
    path = MODELS / f'{train}_{unit}.glb.gz'
    glb = Car(path)
    old = tuple(config['remove']) + (NODE, OLD_YELLOW_NM73)
    removable = [i for i, n in enumerate(glb.nodes)
                 if i != glb.root and n.get('name', '') != 'removido' and any(n.get('name', '').startswith(o) for o in old)]
    inherited = None
    if config.get('inherit'):
        source = next(i for i in removable if glb.nodes[i].get('name') == config['inherit'])
        inherited = {k: v for k, v in glb.nodes[source].get('extras', {}).items() if k not in ('detail140',)}
    for index in sorted(removable, reverse=True):
        glb.remove_node(index)
    frame_color, frame_emissive = ceiling_look(glb, config)
    set_levels(config['z_ceil'])
    materials = make_materials(glb, train, config['theme'], frame_color, frame_emissive)
    for cx in config['centers'][unit]:
        parts = [part.done(cx) for part in build_fan(materials)]
        add_fan_node(glb, train, config['theme'], parts, config['scene_level'], inherited)
    size = glb.save(path)
    return len(removable), size


def main(argv):
    names = [a.upper() for a in argv] or list(TRAINS)
    for train in names:
        for unit in ('cabina', 'intermedio'):
            removed, size = patch(train, unit)
            print(train, unit, 'nodos retirados:', removed, '| tema:', TRAINS[train]['theme'], '| GLB sin comprimir:', size,
                  '| comprimido:', round((MODELS / f'{train}_{unit}.glb.gz').stat().st_size / 1e6, 2), 'MB')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
