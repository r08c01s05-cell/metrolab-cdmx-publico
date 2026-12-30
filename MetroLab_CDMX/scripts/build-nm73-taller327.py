#!/usr/bin/env python3
"""NM-73 (Línea 4): coches con cabina e intermedio para el patio y el taller.

Parte de los GLB del NM-79 (mismo ancho de 2.50 m y alto de 3.60 m) y los ajusta con las fotografías de referencia del NM-73
(unidades 143, 149, 200, 580 y 581, más dos fotos del interior). No lee ni modifica el NM-79, el NM-83A ni el NE-92: escribe
archivos nuevos. Reutiliza las funciones de scripts/build-ne92-taller321.py (que a su vez usa las de build-nm83a-taller315.py):
ventanas, puertas, techo liso, laca, suciedad baja, arcos cromados y luminarias.

Lo que cambia respecto al NM-79 (visible en las fotos):
  - Carrocería naranja rojizo con dos franjas grises horizontales por debajo de las ventanas (una ancha y otra angosta), que se
    interrumpen en las puertas; sin la banda verde limón. Techo gris claro.
  - Ventanas con marco negro de hule, divididas en dos por un pilar del color de la carrocería (en las fotos son ventanas altas y
    angostas entre los pilares), con la rejilla de ventilación del NE-92 debajo de cada una.
  - Hojas de puerta grises oscuras con ventana angosta y puerta de cabina cerrada, gris y con ventana angosta.
  - Frente de la cabina con el aspecto de las unidades modernizadas (580 y 581, 2026): marco gris claro que envuelve el frente,
    parabrisas oscuro casi de lado a lado con la pantalla de destino arriba y una cinta azul clara, panel oscuro debajo con la placa
    blanca del número y el rótulo "3-58x", tira de luces redondas (rojas en los extremos, blancas hacia el centro) y faldón naranja
    rojizo con un hueco oscuro para el enganche. No se dibuja ningún logotipo.
  - Interior: paredes y cielo crema, friso del cielo gris metálico, difusores amarillentos, asientos azul grisáceo con arcos
    cromados, piso gris verdoso y postes de acero claro.
Lo que NO cambia (no hay fotografías): bogies, motores, equipo bajo caja, estructura del techo equipado, cabina del conductor por
dentro y el testero de atrás, que siguen siendo los del NM-79. El frente clásico (facetado, gris plateado, con cuatro faros
redondos) que traen las unidades 143, 149 y 200 no está modelado: solo el de las unidades modernizadas.
Las cotas del frente salen de las fotos y del modelo del NM-79; son aproximadas, no un plano de fabricante.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-nm73-taller327.py

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/NM73_cabina.glb.gz y NM73_intermedio.glb.gz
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

_spec = importlib.util.spec_from_file_location('build_ne92', Path(__file__).with_name('build-ne92-taller321.py'))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)
B = N.B
MODELS = B.MODELS

UNIDAD = '581'                                  # placa blanca del frente (foto de la unidad 581)
UNIDAD_FULL = '3-581'                           # rótulo blanco del lado derecho del panel
DESTINO = '01'                                  # lo que muestra la pantalla en las fotos de las unidades 580 y 581
LACA = [0.98, 0.12, 0.022, 1]                   # naranja rojizo; la textura de la laca lo oscurece un 3 %
ROOF_GRAY = [0.66, 0.68, 0.69, 1]               # techo gris claro (el taller oscurece los colores)
FRAME_GRAY = [0.72, 0.73, 0.74, 1]              # marco del frente, gris muy claro en las fotos
STRIPE_GRAY = [0.70, 0.72, 0.72, 1]
STRIPE_WIDE = (1.78, 1.99)                      # z de la franja ancha y de la angosta
STRIPE_NARROW = (1.56, 1.64)
PANEL_DARK = [0.045, 0.05, 0.058, 1]
WIN_PILLAR = (2.056, 3.184)                     # z del pilar que parte cada ventana (cubre el marco de la ventana)
PILLAR_W = 0.22                                 # ancho del pilar central; cada mitad queda de unos 0.44 m
WIN_SIZE = (1.10, 1.04)                         # ancho y alto de la ventana antes de partirla con el pilar
FLOOR_TINT = [0.60, 0.76, 0.68, 1]
SEAT_BLUE_GRAY = [0.27, 0.37, 0.50, 1]
CREAM = [0.82, 0.78, 0.66, 1]
CEILING_GRAY = [0.56, 0.58, 0.60, 1]
DOOR_DARK = [0.19, 0.20, 0.22, 1]               # hojas de puerta gris oscuro (fotos de las unidades 580 y 581)
DOOR_JOINT_DARK = [0.09, 0.095, 0.10, 1]


# ---------------------------------------------------------------------------------------------------------------
# Color y pintura
# ---------------------------------------------------------------------------------------------------------------
def retune_colors(glb):
    """Parte de la paleta del NE-92 (que deja los materiales con los nombres que esperan sus funciones) y la lleva a la del NM-73."""
    N.recolor(glb)
    js = glb.js['materials']

    def tint(name, color, **extra):
        material = js[glb.material(name)]
        material['pbrMetallicRoughness']['baseColorFactor'] = color
        material['pbrMetallicRoughness'].update(extra)
        return material

    for name in ('Panel interior gris claro NE92', 'Panel interior gris claro referencia39 NE92', 'Panel testero gris claro NE92',
                 'Panel cielo gris claro NE92', 'Chapa gris claro luminaria NE92'):
        tint(name, CREAM)
    tint('Friso gris oscuro interior NE92', CEILING_GRAY, metallicFactor=0.45, roughnessFactor=0.38)
    tint('Asiento polimero azul moldeado NE92', SEAT_BLUE_GRAY)
    tint('Piso verde antideslizante NE92', FLOOR_TINT)
    tint('Pintura gris de puerta NM83A', DOOR_DARK)
    tint('Junta de puerta gris NM83A', DOOR_JOINT_DARK)


def apply_paint(glb):
    """Laca naranja rojiza con la misma textura y capa transparente del NE-92 (sin la banda verde limón ni franja de otro color)."""
    N.LACA = LACA
    return N.apply_lacquer(glb)


# ---------------------------------------------------------------------------------------------------------------
# Costados: franjas grises y pilares de ventana
# ---------------------------------------------------------------------------------------------------------------
def side_x_range(glb):
    node = glb.node_named('wallPos__Pintura naranja exterior')
    matrix = glb.world_matrix(node)
    prim = glb.js['meshes'][glb.nodes[node]['mesh']]['primitives'][0]
    W = glb.read(prim['attributes']['POSITION']) @ matrix[:3, :3].T + matrix[:3, 3]
    return float(W[:, 0].min()), float(W[:, 0].max())


def set_window_size():
    """B.rebuild_windows lee estas constantes del módulo en cada llamada."""
    B.WIN_W, B.WIN_H = WIN_SIZE


def body_details(glb, centers, cab):
    """Franjas grises entre puertas y un pilar del color de la carrocería en el centro de cada ventana."""
    x_lo, x_hi = side_x_range(glb)
    if cab:
        x_lo = max(x_lo, -7.06)                    # detrás de la puerta de cabina
    gray = B.satin(glb, 'Cinta gris lateral NM73', STRIPE_GRAY, 0.12, 0.45)
    glb.js['materials'][gray]['emissiveFactor'] = [0.045, 0.047, 0.047]
    paint = glb.material('Pintura naranja exterior')
    cream = glb.material('Panel interior gris claro NE92')      # se renombra a 'crema' al final
    rubber = B.satin(glb, 'Hule negro de ventana NM73', [0.03, 0.03, 0.035, 1], 0.0, 0.8)
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        for a, b in N.door_gaps(x_lo, x_hi - 0.02):
            for z0, z1 in (STRIPE_WIDE, STRIPE_NARROW):
                P, Nn, I, n = B.decal(side * 1.2640, a, b, z0, z1, 'y', side)
                parts.append((gray, B.to_gl(P), B.to_gl(Nn), None, B.face_normals_outward(P, I, n)))
        glb.add_mesh_node(f'{family}__Cintas grises NM73', family, parts)
        pillars, backs, edges = [], [], []
        h = PILLAR_W / 2
        for c in centers:
            lo, hi = sorted((side * 1.255, side * 1.318))
            pillars.append(B.box(c - h, c + h, lo, hi, WIN_PILLAR[0], WIN_PILLAR[1]))
            blo, bhi = sorted((side * 1.2335, side * 1.2545))      # cara interior del pilar: crema, no naranja
            backs.append(B.box(c - h - 0.03, c + h + 0.03, blo, bhi, WIN_PILLAR[0], WIN_PILLAR[1]))
            elo, ehi = sorted((side * 1.2575, side * 1.322))
            edges += [B.box(c - h - 0.024, c - h, elo, ehi, WIN_PILLAR[0], WIN_PILLAR[1]), B.box(c + h, c + h + 0.024, elo, ehi, WIN_PILLAR[0], WIN_PILLAR[1])]
        if pillars:
            pp, pn, pi = B.merge(pillars)
            bp, bn, bi = B.merge(backs)
            ep, en, ei = B.merge(edges)
            glb.add_mesh_node(f'{family}__Pilares de ventana NM73', family, [(paint, B.to_gl(pp), B.to_gl(pn), None, pi), (cream, B.to_gl(bp), B.to_gl(bn), None, bi),
                                                                               (rubber, B.to_gl(ep), B.to_gl(en), None, ei)])


# ---------------------------------------------------------------------------------------------------------------
# Interior
# ---------------------------------------------------------------------------------------------------------------
def interior_look(glb):
    N.interior_touches(glb)
    N.interior_detail(glb)
    glb.remove_node(glb.node_named('interior__Marcas del piso NE92'))     # las rayas amarillas del piso son del NE-92: en el NM-73 no hay foto
    js = glb.js['materials']
    js[glb.material('Panel cielo gris claro NE92')]['emissiveFactor'] = [0.30, 0.28, 0.22]    # sin luminarias en el taller, el cielo se vería negro
    js[glb.material('Friso gris oscuro interior NE92')]['emissiveFactor'] = [0.17, 0.175, 0.18]
    diffuser = js[glb.material('Difusor opalino estriado141')]
    diffuser['pbrMetallicRoughness']['baseColorFactor'] = [0.92, 0.88, 0.62, 1]
    diffuser['emissiveFactor'] = [0.85, 0.78, 0.42]


# ---------------------------------------------------------------------------------------------------------------
# Frente de la cabina (unidades modernizadas)
# ---------------------------------------------------------------------------------------------------------------
class CafNose(N.Nose):
    """Frente casi plano y de esquinas poco redondeadas. Perfil (z, x): faldón que sobresale 3 cm, panel recto, parabrisas con unos
    6° de inclinación y visera que se curva hasta el techo."""
    LOW = [(0.0, -8.30), (0.04, -8.40), (0.10, -8.47), (0.17, -8.52)]
    CONTROL = [(1.40, -8.545), (1.56, -8.545), (1.62, -8.535), (1.66, -8.518), (2.06, -8.515), (2.10, -8.512),
               (3.40, -8.375), (3.47, -8.36), (3.55, -8.315), (3.63, -8.255), (3.69, -8.205), (3.72, -8.18)]

    def radius(self, z):
        w = self.width(z)
        return max(0.02, min(0.17, 0.85 * w, self.x_join(z) - self.xf(z)))

    def bow(self, z):
        return 0.012 * min(1.0, self.width(z) / self.W_BODY)


Z_SKIRT = 1.62      # sobre esta altura el frente es gris claro; debajo, naranja
WS_Y, WS_Z0, WS_Z1 = 1.04, 2.10, 3.40      # parabrisas: semiancho y alturas
PANEL_Z0 = 1.66


def subset(P, Nn, I, keep):
    """Triángulos `keep` de una malla de triángulos sueltos, sin vértices sobrantes."""
    tri = I[keep]
    flat = tri.ravel()
    return P[flat], Nn[flat], np.arange(len(flat)).reshape(-1, 3)


def plate_png(text, fg, bg, width_px=512, height_px=256, size_px=190):
    return B.text_png(text, fg, width_px, height_px, size_px, background=bg, letter_spacing=0.04)


def sign_png(text):
    image = Image.new('RGBA', (1280, 160), (6, 8, 8, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1279, 159), outline=(26, 30, 30, 255), width=6)
    font = B.font(120)
    draw.text((470, 12), text, fill=(214, 236, 96, 255), font=font)
    return N.png_bytes(image)


def shade_png():
    """Cinta azul clara de la parte alta del parabrisas: más opaca arriba y translúcida hacia abajo."""
    image = Image.new('RGBA', (8, 64))
    for row in range(64):
        alpha = int(205 - 125 * row / 63)
        for col in range(8):
            image.putpixel((col, row), (150, 200, 238, alpha))
    return N.png_bytes(image)


def build_front(glb, z_bottom):
    nose = CafNose(z_bottom)
    paint = glb.material('Pintura naranja exterior')

    def solid(name, color, metal, rough, emissive=None, alpha=None, double=True):
        definition = {'name': name, 'doubleSided': double, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveFactor'] = emissive
        if alpha:
            definition['alphaMode'] = 'BLEND'
        return glb.new_material(definition)

    def textured(png, name, emissive=False, strength=1.0, opaque=False):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.5}}
        if not opaque:
            definition['alphaMode'] = 'BLEND'
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, B.to_gl(PP), B.to_gl(NN), UV, II)

    def disc_part(material, yc, zc, r, off, segs=28, rings=3):
        pts = [(yc, zc)] + [(yc + r * k / rings * math.cos(t), zc + r * k / rings * math.sin(t))
                             for k in range(1, rings + 1) for t in np.linspace(0, 2 * math.pi, segs, endpoint=False)]
        PP = np.array([nose.point(y, z, off) for y, z in pts])
        II = [(0, 1 + j, 1 + (j + 1) % segs) for j in range(segs)]
        for k in range(1, rings):
            a0, b0 = 1 + (k - 1) * segs, 1 + k * segs
            for j in range(segs):
                j2 = (j + 1) % segs
                II += [(a0 + j, b0 + j, b0 + j2), (a0 + j, b0 + j2, a0 + j2)]
        II = np.array(II)
        for k, (a_, b_, c_) in enumerate(II):
            if np.cross(PP[b_] - PP[a_], PP[c_] - PP[a_])[0] > 0:
                II[k] = (a_, c_, b_)
        NN = np.tile(nose.point(yc, zc, 1.0) - nose.point(yc, zc, 0.0), (len(PP), 1))
        return (material, B.to_gl(PP), B.to_gl(NN), B.const_uv(PP), II)

    # Piel del frente: abajo naranja (faldón), arriba marco gris claro.
    PP, NN, II = nose.skin()
    centroid_z = PP[II].mean(axis=1)[:, 2]
    frame = solid('Marco frontal blanquecino NM73', FRAME_GRAY, 0.15, 0.45, emissive=[0.045, 0.046, 0.048])
    lower = subset(PP, NN, II, centroid_z < Z_SKIRT)
    upper = subset(PP, NN, II, centroid_z >= Z_SKIRT)
    glb.add_mesh_node('exterior__Faldon del frente NM73', 'exterior', [(paint, B.to_gl(lower[0]), B.to_gl(lower[1]), None, lower[2])])
    glb.add_mesh_node('exterior__Marco del frente NM73', 'exterior', [(frame, B.to_gl(upper[0]), B.to_gl(upper[1]), None, upper[2])])
    # Bajos del frente: pieza oscura detrás del faldón para que no se vea el hueco desde abajo.
    dark = solid('Hueco oscuro bajo el frente NM73', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.26, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    glb.add_mesh_node('exterior__Hueco bajo el frente NM73', 'exterior', [(dark, B.to_gl(p), B.to_gl(n), None, i)])
    seam = solid('Junta del faldon NM73', [0.02, 0.022, 0.025, 1], 0.0, 0.8)
    glb.add_mesh_node('exterior__Junta del faldon NM73', 'exterior', [patch_part(seam, -1.2625, 1.2625, Z_SKIRT - 0.006, Z_SKIRT + 0.006, 0.005, 30, 2)])
    # Hueco oscuro del enganche en el faldón (el enganche del NM-79 se queda delante).
    recess = solid('Hueco de enganche oscuro NM73', [0.025, 0.027, 0.03, 1], 0.1, 0.7)
    glb.add_mesh_node('exterior__Hueco de enganche NM73', 'exterior', [patch_part(recess, -0.62, 0.62, 1.27, 1.50, 0.004, 14, 3)])

    # Panel oscuro bajo el parabrisas, con placa, rótulo y luces.
    panel = solid('Panel frontal oscuro NM73', PANEL_DARK, 0.15, 0.5)
    glb.add_mesh_node('exterior__Panel frontal oscuro NM73', 'exterior', [patch_part(panel, -WS_Y, WS_Y, PANEL_Z0, WS_Z0, 0.005, 20, 4)])
    plate = textured(plate_png(UNIDAD, (22, 22, 24, 255), (240, 240, 236, 255)), 'Placa numero frente NM73', opaque=True)
    number = textured(B.text_png(UNIDAD_FULL, (250, 250, 246, 255), 768, 256, 190, letter_spacing=0.04), 'Rotulo numero frente NM73', emissive=True, strength=0.45)
    glb.add_mesh_node('exterior__Numero del frente NM73', 'exterior', [
        patch_part(plate, 0.56, 0.92, 1.84, 2.03, 0.009, 6, 3),
        patch_part(number, -0.80, -0.18, 1.82, 2.04, 0.009, 10, 3)])
    white_lamp = solid('Faro blanco NM73', [0.9, 0.93, 0.96, 1], 0.0, 0.15, emissive=[0.85, 0.87, 0.9])
    red_lamp = solid('Luz roja de cola NM73', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.45, 0.0, 0.0])
    ring = B.satin(glb, 'Aro lustroso de faro NM73', [0.50, 0.52, 0.55, 1], 0.5, 0.3)
    lamps = []
    for sgn in (1, -1):
        lamps += [disc_part(ring, sgn * 0.93, 1.735, 0.058, 0.010), disc_part(red_lamp, sgn * 0.93, 1.735, 0.047, 0.015),
                  disc_part(ring, sgn * 0.78, 1.735, 0.042, 0.010), disc_part(white_lamp, sgn * 0.78, 1.735, 0.033, 0.015),
                  patch_part(white_lamp, sgn * 0.20 - 0.03, sgn * 0.20 + 0.03, 1.71, 1.76, 0.012, 3, 2)]
    glb.add_mesh_node('exterior__Faros NM73', 'exterior', lamps)

    # Parabrisas: fondo oscuro opaco (no se ve la cabina del NM-79), vidrio tintado por delante, burlete negro y pantalla de destino.
    backing = solid('Fondo oscuro del parabrisas NM73', [0.008, 0.011, 0.015, 1], 0.2, 0.4, double=False)
    glb.add_mesh_node('exterior__Parabrisas oscuro NM73', 'exterior', [patch_part(backing, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.004, 18, 8)])
    tinted = solid('Tinte oscuro de parabrisas NM73', [0.030, 0.042, 0.052, 0.60], 0.30, 0.04, alpha=True, double=False)
    glb.add_mesh_node('exterior__Vidrio del parabrisas NM73', 'exterior', [patch_part(tinted, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.012, 18, 8)])
    seal = solid('Burlete de parabrisas NM73', [0.014, 0.015, 0.017, 1], 0.0, 0.85)
    glb.add_mesh_node('exterior__Burlete del parabrisas NM73', 'exterior', [
        patch_part(seal, -WS_Y - 0.03, WS_Y + 0.03, WS_Z1, WS_Z1 + 0.03, 0.014, 18, 2), patch_part(seal, -WS_Y - 0.03, WS_Y + 0.03, WS_Z0 - 0.03, WS_Z0, 0.014, 18, 2),
        patch_part(seal, WS_Y, WS_Y + 0.03, WS_Z0 - 0.03, WS_Z1 + 0.03, 0.014, 2, 8), patch_part(seal, -WS_Y - 0.03, -WS_Y, WS_Z0 - 0.03, WS_Z1 + 0.03, 0.014, 2, 8)])
    sign = textured(sign_png(DESTINO), 'Pantalla de destino NM73', emissive=True, strength=0.55)
    glb.add_mesh_node('exterior__Pantalla de destino NM73', 'exterior', [patch_part(sign, -0.92, 0.92, 3.19, 3.36, 0.018, 16, 3)])
    shade = textured(shade_png(), 'Cinta azul clara del parabrisas NM73', emissive=True, strength=0.30)
    glb.add_mesh_node('exterior__Cinta azul del parabrisas NM73', 'exterior', [patch_part(shade, -0.98, 0.98, 3.03, 3.19, 0.016, 16, 3)])
    return nose


def build_cab(src, dst):
    glb = B.GLB(src)
    B.clean_l8(glb)
    for name in ('exterior__Luz roja / pulsador', 'exterior__Luz blanca cálida', 'exterior__Franja verde limón'):
        glb.remove_node(glb.node_named(name))

    # Bandera del NM-79: caja en el frente, a la izquierda del parabrisas (marco Blender: y 0.56..1.04, z 2.80..3.08).
    def bandera(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] < -8.40) & (blender[:, 1] > 0.52) & (blender[:, 1] < 1.08) & (blender[:, 2] > 2.76) & (blender[:, 2] < 3.12))
    for node in list(glb.nodes[glb.root]['children']):
        name = glb.nodes[node].get('name', '')
        if name.startswith('exterior__') and 'mesh' in glb.nodes[node]:
            glb.filter_triangles(node, bandera)

    _stripe = glb.node_named('wallPos__Franja verde limón')
    _prim = glb.js['meshes'][glb.nodes[_stripe]['mesh']]['primitives'][0]
    _W = glb.world_matrix(_stripe)
    _P = glb.read(_prim['attributes']['POSITION']) @ _W[:3, :3].T + _W[:3, 3]
    z_bottom = float(_P[:, 1].min())

    # Ventanilla de la puerta de cabina del NM-79: la reemplaza la puerta cerrada de abajo.
    def ventanilla_vieja(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] > -7.80) & (blender[:, 0] < -7.05) & (np.abs(blender[:, 1]) > 1.15) & (blender[:, 2] > 2.30) & (blender[:, 2] < 3.20))
    for name in ('exterior__Goma y juntas', 'exterior__Cristal azul gris transparente'):
        glb.filter_triangles(glb.node_named(name), ventanilla_vieja)
    for side in ('wallPos', 'wallNeg'):
        glb.filter_triangles(glb.node_named(f'{side}__Franja verde limón'), lambda c: c[:, 0] < -7.095)
        glb.filter_triangles(glb.node_named(f'{side}__Pintura naranja exterior'), lambda c: c[:, 0] < -7.76)

    B.retint(glb)
    retune_colors(glb)
    N.OXFORD = ROOF_GRAY
    N.polish_roof(glb)
    centers = N.window_centers(glb)
    set_window_size()
    B.rebuild_windows(glb)
    N.darken_window_frames(glb)
    N.add_side_grilles(glb, centers)
    B.narrow_door_windows(glb)
    B.recolor_door_frames(glb)
    paint = glb.material('Pintura naranja exterior')
    door_gray = glb.material('Pintura gris de puerta NM83A')

    # Marco del parabrisas, vidrio y juntas del frente plano del NM-79: el frente nuevo los reemplaza.
    def marco(c):
        bl = np.stack([c[:, 0], -c[:, 2], c[:, 1]], axis=1)
        dentro = (bl[:, 1] > -0.97) & (bl[:, 1] < 0.51) & (bl[:, 2] > 2.08) & (bl[:, 2] < 3.33)
        return (bl[:, 0] < -8.38) & (bl[:, 2] > 1.93) & (bl[:, 2] < 3.5) & (np.abs(bl[:, 1]) < 1.2) & ~dentro
    glb.take_triangles(glb.node_named('exterior__Acero inoxidable cepillado'), marco)
    glb.remove_node(glb.node_named('exterior__Pintura naranja exterior'))
    for name in ('exterior__Cristal azul gris transparente', 'exterior__Goma y juntas', 'exterior__Acero inoxidable cepillado', 'exterior__Bastidor y equipos gris carbón'):
        node = glb.node_named(name)
        try:       # lo que queda por debajo de z = 1.45 (parachoques y enganche) se conserva
            glb.filter_triangles(node, lambda c: (c[:, 0] < -8.2) & (c[:, 1] > 1.45) & (np.abs(c[:, 2]) < 1.3))
        except ValueError:
            glb.remove_node(node)

    build_front(glb, z_bottom)

    # --- Costados: puerta de cabina cerrada y gris, con ventana angosta (ambos lados) ----------------------------
    def solid(name, color, metal, rough, alpha=None):
        definition = {'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if alpha:
            definition['alphaMode'] = 'BLEND'
        return glb.new_material(definition)

    door_x0, door_x1, door_z0, door_z1 = -7.77, -7.10, 1.20, 3.14
    win_x0, win_x1, win_z0, win_z1 = -7.58, -7.29, 1.98, 3.04
    frame_mat = B.satin(glb, 'Moldura lustrosa de cabina NM83A', [0.74, 0.76, 0.78, 1], 0.28, 0.24)
    tint = solid('Tinte oscuro de cabina NM83A', [0.030, 0.038, 0.044, 0.66], 0.25, 0.09, alpha=True)
    glb.js['materials'][tint]['doubleSided'] = False
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        y_in, y_out, y_trim, y_glass = side * 1.205, side * 1.258, side * 1.266, side * 1.235
        lo, hi = sorted((y_in, y_out))
        door_parts = [B.box(door_x0, win_x0, lo, hi, door_z0, door_z1), B.box(win_x1, door_x1, lo, hi, door_z0, door_z1),
                      B.box(win_x0, win_x1, lo, hi, door_z0, win_z0), B.box(win_x0, win_x1, lo, hi, win_z1, door_z1)]
        pp, pn, pi = B.merge(door_parts)
        tlo, thi = sorted((y_out, y_trim))
        frame_parts = [B.box(win_x0 - 0.022, win_x0, tlo, thi, win_z0 - 0.022, win_z1 + 0.022), B.box(win_x1, win_x1 + 0.022, tlo, thi, win_z0 - 0.022, win_z1 + 0.022),
                       B.box(win_x0, win_x1, tlo, thi, win_z0 - 0.022, win_z0), B.box(win_x0, win_x1, tlo, thi, win_z1, win_z1 + 0.022)]
        fp, fn, fi = B.merge(frame_parts)
        gp, gn, gi, g_normal = B.decal(y_glass, win_x0, win_x1, win_z0, win_z1, 'y', side)
        npp, npn, npi = B.merge([B.box(door_x0, door_x1 - 0.005, lo, hi, z_bottom, door_z0)])      # zócalo bajo la puerta de cabina
        hlo, hhi = sorted((y_out, side * 1.2755))
        hp_, hn_, hi_ = B.merge([B.box(-7.185, -7.160, hlo, hhi, 1.92, 2.46), B.box(-7.185, -7.160, hlo, hhi, 1.92, 1.95), B.box(-7.185, -7.160, hlo, hhi, 2.43, 2.46)])
        parts = [(door_gray, B.to_gl(pp), B.to_gl(pn), None, pi), (paint, B.to_gl(npp), B.to_gl(npn), None, npi),
                 (frame_mat, B.to_gl(fp), B.to_gl(fn), B.const_uv(fp), fi), (frame_mat, B.to_gl(hp_), B.to_gl(hn_), B.const_uv(hp_), hi_),
                 (tint, B.to_gl(gp), B.to_gl(gn), None, B.face_normals_outward(gp, gi, g_normal))]
        glb.add_mesh_node(f'{family}__Puerta de cabina NM73', family, parts)
    # Forro azul del interior de la puerta de cabina, con ventana de esquinas redondeadas (en la foto de la unidad 581 el interior de la
    # puerta se ve azul). Es lo único de la cabina que cambia: no hay fotos del tablero ni del pupitre.
    lining = B.satin(glb, 'Forro azul de puerta de cabina NM73', [0.06, 0.16, 0.44, 1], 0.08, 0.42)
    rim_mat = B.satin(glb, 'Marco de ventana de cabina NM73', [0.58, 0.63, 0.70, 1], 0.35, 0.30)
    glb.js['materials'][rim_mat]['emissiveFactor'] = [0.10, 0.11, 0.13]
    polys, ring = N.door_skin_polys(-7.70, -7.12, N.FLOOR_TOP + 0.005, 3.10, -7.435, 2.51, 0.145, 0.53, 0.075, 0.020)
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        y = side * 1.1985
        bp, bn, bi = B.flat_polys(polys, y, -side)
        rp, rn, ri = B.flat_polys(ring, y - side * 0.0005, -side)
        glb.add_mesh_node(f'{family}__Forro azul de puerta de cabina NM73', family,
                          [(lining, B.to_gl(bp), B.to_gl(bn), B.const_uv(bp), bi), (rim_mat, B.to_gl(rp), B.to_gl(rn), B.const_uv(rp), ri)])
    body_details(glb, centers, cab=True)
    apply_paint(glb)
    N.add_lower_dirt(glb)
    N.roof_seams(glb)
    interior_look(glb)
    finish(glb)
    return glb.save(dst)


def build_intermediate(src, dst):
    glb = B.GLB(src)
    B.clean_l8(glb)
    B.retint(glb)
    retune_colors(glb)
    N.OXFORD = ROOF_GRAY
    N.polish_roof(glb)
    centers = N.window_centers(glb)
    set_window_size()
    B.rebuild_windows(glb)
    N.darken_window_frames(glb)
    N.add_side_grilles(glb, centers)
    B.narrow_door_windows(glb)
    B.recolor_door_frames(glb)
    body_details(glb, centers, cab=False)
    apply_paint(glb)
    N.add_lower_dirt(glb)
    N.roof_seams(glb)
    interior_look(glb)
    finish(glb)
    return glb.save(dst)


def finish(glb):
    """Los nombres que heredan 'NM83A' o 'NE92' de las funciones compartidas pasan a 'NM73' (nodos, mallas, materiales, texturas)."""
    swaps = (('NM83A', 'NM73'), ('NE92', 'NM73'), ('gris claro', 'crema'), ('gris oxford del techo', 'gris claro del techo'),
             ('Friso gris oscuro', 'Friso gris metalico'), ('Panel gris oscuro de difusor', 'Panel gris de difusor'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)


def main():
    MODELS.mkdir(exist_ok=True)
    a = build_cab(MODELS / 'NM79_cabina.glb.gz', MODELS / 'NM73_cabina.glb.gz')
    b = build_intermediate(MODELS / 'NM79_intermedio.glb.gz', MODELS / 'NM73_intermedio.glb.gz')
    for name in ('NM73_cabina', 'NM73_intermedio'):
        print(name, round((MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
