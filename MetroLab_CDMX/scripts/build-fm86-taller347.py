#!/usr/bin/env python3
"""FM-86 (CNCF/Concarril, Línea A): coches con cabina e intermedio para el patio y el taller (revisión 347).

Parte de la cadena del FE-07 (scripts/build-fe07-taller345.py: ruedas de acero, pantógrafo, frente de esquinas vivas) sobre los GLB del
NM-79 y sustituye los colores y las franjas. No lee ni modifica los demás modelos: escribe archivos nuevos.

Referencia: la figura 28 del compendio técnico del usuario (COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf, p. 352: costado del FM-86 con la
unidad "FM.016") y siete capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FM-86 (unidades 33, 14 y 31 de
frente, el costado, una vista desde arriba con el pantógrafo y un modelo 3D de referencia). Cifras del compendio (tabla 49): 6 coches
(4 motrices y 2 remolques), 99.080 m de largo, 2.50 m de ancho, caja de 3.60 m, motor de corriente continua con chopper de tiristores,
puertas neumáticas. No se buscaron planos ni fichas técnicas.

Lo que se ve en las fotos y se modeló:
  - Caja blanca crema con una franja ancha naranja abajo y, encima, una franja naranja más delgada con una línea oscura fina.
  - Frente casi plano: parabrisas grande con pilares crema a los lados, limpiaparabrisas, línea oscura y franja delgada naranja bajo el vidrio,
    faldón naranja con el número de la unidad en blanco abajo a la derecha (vista de frente), una bandera tricolor pequeña sobre él, cuatro
    faros redondos bajos en dos parejas y el acoplador a la vista en el centro.
  - Marcos de ventana negros, puertas de hojas oscuras y el rótulo "FM.031" en negro junto a una puerta del coche de cabina.
  - Ruedas de acero y catenaria; pantógrafo sobre el techo del coche de cabina (en las fotos no se ve en los demás coches), dibujado con
    aisladores acanalados, brazos, cabezal con pletinas de carbón y cuernos, trenzas de cobre y cable a una caja del techo.
No se dibujó el logotipo del Metro que va a la izquierda de la franja del frente ni el escudo de la bandera.
Lo que NO está respaldado por fotos y queda aproximado: las cotas exactas del frente (salen de las fotos y del modelo del NM-79, no de un
plano), el color de las lentes de los faros, el gris claro del techo, la posición exacta del pantógrafo y sus proporciones.
Interior, puertas, ventanas, cabina por dentro y equipo bajo caja son los del NM-73 y el NM-79.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-fm86-taller347.py
    python3 scripts/build-ventiladores-338.py FM86

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/FM86_cabina.glb.gz y FM86_intermedio.glb.gz
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_fe07_345', Path(__file__).with_name('build-fe07-taller345.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
C, T, N, B = F.C, F.T, F.N, F.B
_BODY_DETAILS = F._BODY_DETAILS                  # los pilares de ventana del NM-73, antes de que el FE-07 los sustituya
_FINISH = F._FINISH                              # el acabado del NM-73

UNIDAD = 'FM.031'                                # rótulo lateral que se ve en una de las fotos (la unidad 31)
NUMERO = '31'                                    # número del frente, de la misma unidad
CREAM = [0.90, 0.88, 0.80, 1]                    # blanco crema de la caja
ORANGE = [0.80, 0.085, 0.012, 1]                # rojo anaranjado de las franjas (valores lineales de glTF; en las fotos es un naranja rojizo, no ámbar)
DARK = [0.07, 0.07, 0.075, 1]
ROOF_LIGHT = [0.74, 0.74, 0.72, 1]
BAND_Z = (0.92, 1.26)                            # franja ancha baja
STRIPE_Z = (1.40, 1.50)                          # franja delgada
LINE_Z = (1.53, 1.555)                           # línea oscura fina encima de la franja
LABEL_Z = (1.62 - 0.36, 1.62 - 0.20)             # rótulo lateral: justo sobre la franja delgada
# Frente (alturas sobre el riel; el vidrio empieza en 2.10 y la cara baja a 1.20)
SKIRT_TOP = 1.86                                 # el faldón naranja llega hasta aquí
FRONT_STRIPE = (1.93, 1.99)                      # franja delgada bajo el vidrio
FRONT_LINE = (2.00, 2.02)                        # línea oscura fina
NUMBER_Z = (1.46, 1.66)
FLAG_Z = (1.70, 1.82)
LAMP86_Z = 1.34
PANTO_X = -3.0                                   # pantógrafo del coche de cabina, entre las primeras puertas


def _lamp86_png():
    """Faro redondo pequeño: goma negra, aro cromado y lente blanca con reflector y estrías tenues."""
    S = 192

    def paint(big, s):
        d = ImageDraw.Draw(big)
        c = S * s // 2

        def disc(r, fill, outline=None, width=1):
            d.ellipse((c - r, c - r, c + r, c + r), fill=fill, outline=outline, width=width)
        disc(92 * s, (10, 10, 11, 255))
        disc(84 * s, (30, 31, 34, 255), (60, 62, 66, 255), 2 * s)
        disc(70 * s, (140, 143, 148, 255))
        disc(64 * s, (38, 39, 42, 255))
        for k in range(58 * s, 0, -1):
            t = k / (58 * s)
            disc(k, (int(168 + 80 * (1 - t)), int(172 + 78 * (1 - t)), int(176 + 74 * (1 - t)), 255))
        for k in range(1, 5):
            disc(int(58 * s * k / 5), None, (60, 64, 70, 40), max(1, s // 2))
        d.ellipse((c - 36 * s, c - 40 * s, c - 6 * s, c - 12 * s), fill=(255, 255, 255, 140))
    return N.png_bytes(F._aa((S, S), paint))


def _shade86_png():
    """Sombra muy ligera bajo el faldón del frente: solo asienta la parte baja, sin ensuciar el color."""
    image = Image.new('RGBA', (8, 256), (0, 0, 0, 0))
    for row in range(256):
        a = int(52 * (row / 255.0) ** 2.4)
        for col in range(8):
            image.putpixel((col, row), (30, 22, 16, a))
    return N.png_bytes(image)


def _flag_png():
    """Bandera tricolor pequeña (verde, blanco y rojo en franjas verticales) con una mancha pardo en el centro en vez del escudo y un borde fino."""
    W, H = 192, 112
    image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    third = W // 3
    d.rectangle((0, 0, third, H), fill=(18, 112, 64, 255))
    d.rectangle((third, 0, 2 * third, H), fill=(226, 226, 220, 255))
    d.rectangle((2 * third, 0, W, H), fill=(190, 32, 40, 255))
    d.ellipse((W // 2 - 17, H // 2 - 15, W // 2 + 17, H // 2 + 15), fill=(120, 92, 48, 255))   # mancha del escudo: no se dibuja el escudo
    d.rectangle((0, 0, W - 1, H - 1), outline=(30, 30, 30, 200), width=2)
    return N.png_bytes(image)


def build_front(glb, z_bottom):
    """Frente del FM-86 según las fotos: el contorno y el parabrisas del FE-07, pero crema, con pilares anchos, faldón naranja con número
    y bandera, franjas bajo el vidrio, cuatro faros redondos y el acoplador a la vista."""
    nose = F.build_front(glb, z_bottom)
    for name in ('Detalles verdes del frente FE07', 'Numero del frente FE07', 'Faros FE07', 'Rejillas del frente FE07', 'Tapa del enganche FE07',
                 'Parabrisas oscuro FE07', 'Vidrio del parabrisas FE07', 'Reflejo del parabrisas FE07', 'Sombreado del frente FE07'):
        glb.remove_node(glb.node_named('exterior__' + name))
    glb.remove_node(glb.node_named('roof__Caja de ventilacion del frente FE07'))
    WS_Y, WS_Z0, WS_Z1 = T.WS_Y, T.WS_Z0, T.WS_Z1
    GY = 0.90                                                # media anchura del vidrio: los pilares crema quedan a los lados

    def part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, B.to_gl(PP), B.to_gl(NN), UV, II)

    def textured(png, name, rough=0.5, metal=0.0, emissive=None):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False, 'alphaMode': 'BLEND',
                      'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': emissive}}
        return glb.new_material(definition)

    def lift(y, z, off):
        return np.array(nose.point(y, z, off), float)

    # Sombreado bajo el frente y vetas de suciedad, como en el FE-07 pero sin tocar la franja de abajo.
    shade = textured(_shade86_png(), 'Sombreado bajo del frente FM86', rough=0.9)
    glb.add_mesh_node('exterior__Sombreado del frente FM86', 'exterior', [part(shade, -1.12, 1.12, z_bottom + 0.02, 2.05, 0.0075, 10, 5)])

    # Faldón naranja (con la franja ancha), franja delgada y línea oscura fina bajo el vidrio.
    orange = B.satin(glb, 'Faldon naranja del frente FM86', ORANGE, 0.1, 0.45)
    dark = B.satin(glb, 'Linea oscura del frente FM86', DARK, 0.2, 0.5)
    glb.add_mesh_node('exterior__Faldon del frente FM86', 'exterior', [
        part(orange, -1.12, 1.12, z_bottom + 0.02, SKIRT_TOP, 0.0045, 10, 4),
        part(orange, -1.12, 1.12, FRONT_STRIPE[0], FRONT_STRIPE[1], 0.0046, 10, 2),
        part(dark, -1.12, 1.12, FRONT_LINE[0], FRONT_LINE[1], 0.0047, 10, 2)])

    # Parabrisas: la textura del FE-07 en un tramo más estrecho, con reflejos encima.
    glass = textured(F.windscreen_png(), 'Parabrisas oscuro FM86', rough=0.18, metal=0.1)
    m = 0.035
    glb.add_mesh_node('exterior__Parabrisas oscuro FM86', 'exterior', [part(glass, -GY - m, GY + m, WS_Z0 - m, WS_Z1 + m, 0.010, 18, 10)])
    refl = textured(F.glare_png(), 'Reflejo del parabrisas FM86', rough=0.05, metal=0.2)
    glb.add_mesh_node('exterior__Vidrio del parabrisas FM86', 'exterior', [part(refl, -GY + 0.02, GY - 0.02, WS_Z0 + 0.02, WS_Z1 - 0.02, 0.016, 14, 8)])
    glb.add_mesh_node('exterior__Reflejo del parabrisas FM86', 'exterior', [part(refl, -GY + 0.02, 0.0, WS_Z0 + 0.5, WS_Z1 - 0.02, 0.018, 7, 6)])

    # Número de la unidad (blanco sobre el faldón, a la derecha vista de frente = -y) y bandera encima.
    number = textured(B.text_png(NUMERO, (238, 238, 232, 255), 512, 256, 210, letter_spacing=0.04), 'Rotulo numero frente FM86', rough=0.55)
    ny = -0.60
    glb.add_mesh_node('exterior__Numero del frente FM86', 'exterior', [part(number, ny - 0.22, ny + 0.22, NUMBER_Z[0], NUMBER_Z[1], 0.0095, 8, 3)])
    flag = textured(_flag_png(), 'Bandera del frente FM86', rough=0.6)
    glb.add_mesh_node('exterior__Bandera del frente FM86', 'exterior', [part(flag, ny - 0.13, ny + 0.13, FLAG_Z[0], FLAG_Z[1], 0.0095, 4, 2)])

    # Cuatro faros redondos bajos, en dos parejas.
    lamp = textured(_lamp86_png(), 'Faro del frente FM86', rough=0.3, metal=0.1, emissive=0.14)
    lamps = []
    for sgn in (1, -1):
        for y in (0.44, 0.66):
            yc = sgn * y
            lamps.append(part(lamp, yc - 0.09, yc + 0.09, LAMP86_Z - 0.09, LAMP86_Z + 0.09, 0.013, 6, 6))
    glb.add_mesh_node('exterior__Faros FM86', 'exterior', lamps)

    # Acoplador a la vista: cabeza de acero que sobresale, placa y caja negra detrás.
    steel = B.satin(glb, 'Acero del acoplador FM86', [0.46, 0.47, 0.49, 1], 0.7, 0.35)
    black = B.satin(glb, 'Caja del acoplador FM86', [0.035, 0.037, 0.04, 1], 0.2, 0.5)
    x_face = lift(0.0, 1.22, 0.0)[0]
    glb.add_mesh_node('exterior__Acoplador FM86', 'exterior', [
        F.to_part(black, B.box(x_face - 0.06, x_face + 0.01, -0.27, 0.27, 1.00, 1.24)),
        F.to_part(steel, F.cyl('x', 0.0, 1.11, 0.085, x_face - 0.36, x_face + 0.02, 24)),
        F.to_part(steel, B.box(x_face - 0.40, x_face - 0.35, -0.14, 0.14, 1.00, 1.22)),
        F.to_part(steel, B.box(x_face - 0.30, x_face - 0.06, -0.05, 0.05, 1.06, 1.16))])
    return nose


def body_details(glb, centers, cab):
    """Pilares de ventana del NM-73 sin las cintas grises; franja ancha naranja, franja delgada y línea oscura en los costados."""
    _BODY_DETAILS(glb, centers, cab)
    for family in ('wallPos', 'wallNeg'):
        glb.remove_node(glb.node_named(f'{family}__Cintas grises NM73'))
    x_lo, x_hi = T.side_x_range(glb)
    x_band = x_lo + 0.02                         # la franja ancha sigue bajo la puerta de cabina hasta la esquina, como en las fotos
    if cab:
        x_lo = max(x_lo, -7.06)
        print('inicio de la franja ancha', round(x_band, 3), 'gaps desde', round(x_lo, 3))
    orange = B.satin(glb, 'Franjas naranjas laterales FM86', ORANGE, 0.1, 0.45)
    dark = B.satin(glb, 'Linea oscura lateral FM86', DARK, 0.2, 0.5)
    gaps = N.door_gaps(x_lo, x_hi - 0.02)
    label = None
    if cab:
        tex = glb.add_texture(B.text_png(UNIDAD, (18, 18, 20, 255), 512, 128, 92, letter_spacing=0.06), 'Rotulo ' + UNIDAD.replace('.', ''))
        label = glb.new_material({'name': 'Rotulo ' + UNIDAD.replace('.', ''), 'doubleSided': False, 'alphaMode': 'BLEND',
                                  'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.6}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        P, Nn, I, n = B.decal(side * 1.2645, min(x_band, x_lo), x_hi - 0.02, BAND_Z[0], BAND_Z[1], 'y', side)
        parts.append((orange, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), B.face_normals_outward(P, I, n)))
        for a, b in gaps:
            for mat, (z0, z1) in ((orange, STRIPE_Z), (dark, LINE_Z)):
                P, Nn, I, n = B.decal(side * 1.2646, a, b, z0, z1, 'y', side)
                parts.append((mat, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), B.face_normals_outward(P, I, n)))
        if label is not None and gaps:
            a, b = max((g for g in gaps if g[0] < -2.5), key=lambda g: g[1] - g[0], default=max(gaps, key=lambda g: g[1] - g[0]))
            w = min(1.2, (b - a) - 0.1)
            x0, x1 = (a + b) / 2 - w / 2, (a + b) / 2 + w / 2
            P, Nn, I, n = B.decal(side * 1.2647, x0, x1, LABEL_Z[0] + 0.02, LABEL_Z[0] + 0.02 + w * 0.25, 'y', side)
            u = (x1 - P[:, 0]) / (x1 - x0) if side > 0 else (P[:, 0] - x0) / (x1 - x0)
            v = (P[:, 2].max() - P[:, 2]) / (P[:, 2].max() - P[:, 2].min())
            parts.append((label, B.to_gl(P), B.to_gl(Nn), np.stack([u, v], axis=1), B.face_normals_outward(P, I, n)))
        glb.add_mesh_node(f'{family}__Franjas naranjas FM86', family, parts)


def _wire(points, size, material):
    """Cable o trenza flexible: tramos rectos cortos entre los puntos dados (marco de Blender)."""
    return [F.to_part(material, F.beam(a, b, size, size)) for a, b in zip(points[:-1], points[1:])]


def _curve(a, b, sag, n=7):
    """Puntos de un arco que cuelga `sag` metros por debajo de la recta a-b."""
    a, b = np.array(a, float), np.array(b, float)
    return [tuple(a + (b - a) * t + np.array([0.0, 0.0, -sag * 4 * t * (1 - t)])) for t in np.linspace(0, 1, n)]


def pantograph86(glb, x0=PANTO_X):
    """Pantógrafo plegado de un brazo en zeta: bastidor de canales sobre cuatro aisladores acanalados, subbastidor con eje de torsión,
    brazos inferiores y superiores de sección rectangular, varillas de guía, resortes de descenso, cabezal de aluminio con dos
    pletinas de carbón y cuernos, trenzas de cobre y cable de alta tensión hasta una caja sobre el techo. Sobresale del techo como el del
    FE-07 (0.43 m). Forma y proporciones son aproximadas: en las fotos se ve plegado y de lejos."""
    def mat(name, color, metal, rough):
        return B.satin(glb, name, color, metal, rough)
    steel = mat('Brazos del pantografo FM86', [0.50, 0.51, 0.53, 1], 0.75, 0.38)
    alu = mat('Cabezal de aluminio del pantografo FM86', [0.72, 0.73, 0.75, 1], 0.8, 0.33)
    dark = mat('Base del pantografo FM86', [0.07, 0.075, 0.08, 1], 0.5, 0.5)
    carbon = mat('Pletina de carbon FM86', [0.025, 0.025, 0.03, 1], 0.2, 0.75)
    copper = mat('Trenza de cobre del pantografo FM86', [0.56, 0.30, 0.13, 1], 0.55, 0.45)
    cable = mat('Cable de alta tension del pantografo FM86', [0.015, 0.015, 0.018, 1], 0.0, 0.7)
    spring = mat('Resortes del pantografo FM86', [0.30, 0.31, 0.33, 1], 0.7, 0.4)
    glaze = glb.new_material({'name': 'Aisladores del pantografo FM86', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.58, 0.34, 0.14, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.3}})
    tp, box, cyl, beam = F.to_part, B.box, F.cyl, F.beam
    z0 = F.ROOF_TOP
    top = z0 + F.PANTO_RISE
    parts = []
    # Bastidor de canales y travesaños sobre el techo.
    for sy in (-1, 1):
        y = sy * 0.50
        parts += [tp(dark, box(x0 - 0.80, x0 + 0.80, y - 0.05, y + 0.05, z0 - 0.01, z0 + 0.045)),
                  tp(dark, box(x0 - 0.80, x0 + 0.80, y - 0.075, y + 0.075, z0 - 0.01, z0 + 0.012))]
    for sx in (-1, 1):
        parts.append(tp(dark, box(x0 + sx * 0.72 - 0.04, x0 + sx * 0.72 + 0.04, -0.52, 0.52, z0 - 0.01, z0 + 0.04)))
    # Aisladores acanalados: base metálica, núcleo y cinco campanas alternas.
    for sy in (-1, 1):
        for sx in (-1, 1):
            cx, cy = x0 + sx * 0.56, sy * 0.50
            parts += [tp(dark, cyl('z', cx, cy, 0.085, z0 + 0.045, z0 + 0.07, 20)),
                      tp(glaze, cyl('z', cx, cy, 0.048, z0 + 0.07, z0 + 0.235, 18))]
            for k in range(5):
                zk = z0 + 0.08 + k * 0.032
                parts.append(tp(glaze, cyl('z', cx, cy, 0.082 if k % 2 == 0 else 0.066, zk, zk + 0.018, 20)))
            parts.append(tp(dark, cyl('z', cx, cy, 0.07, z0 + 0.235, z0 + 0.262, 20)))
    # Subbastidor sobre los aisladores.
    jz = z0 + 0.31
    for sy in (-1, 1):
        parts.append(tp(steel, box(x0 - 0.66, x0 + 0.66, sy * 0.50 - 0.04, sy * 0.50 + 0.04, z0 + 0.262, jz)))
    for sx in (-1, 1):
        parts.append(tp(steel, box(x0 + sx * 0.62 - 0.035, x0 + sx * 0.62 + 0.035, -0.50, 0.50, z0 + 0.262, jz - 0.012)))
    # Brazos inferiores con eje de torsión y cojinetes; brazos superiores y travesaño de la rodilla.
    pivot = (x0 + 0.52, jz + 0.03)
    knee = (x0 - 0.46, jz + 0.17)
    head_pivot = (x0 + 0.36, top - 0.09)
    for sy in (-1, 1):
        y = sy * 0.40
        parts += [tp(steel, beam((pivot[0], y, pivot[1]), (knee[0], y, knee[1]), 0.05, 0.065)),
                  tp(dark, cyl('y', pivot[0], pivot[1], 0.04, y - 0.05, y + 0.05, 20)),
                  tp(dark, cyl('y', knee[0], knee[1], 0.038, y - 0.05, y + 0.05, 20))]
        y2 = sy * 0.34
        parts += [tp(steel, beam((knee[0], y2, knee[1]), (head_pivot[0], y2, head_pivot[1]), 0.04, 0.055)),
                  tp(dark, cyl('y', head_pivot[0], head_pivot[1], 0.032, y2 - 0.04, y2 + 0.04, 18))]
        # Varilla de guía (paralelogramo) y resorte de descenso.
        parts.append(tp(steel, beam((x0 - 0.55, sy * 0.18, jz + 0.04), (x0 + 0.30, sy * 0.18, top - 0.11), 0.02, 0.02)))
        parts.append(tp(spring, beam((x0 + 0.40, sy * 0.27, jz + 0.02), (x0 + 0.02, sy * 0.27, jz + 0.125), 0.028, 0.028)))
    parts += [tp(steel, cyl('y', pivot[0], pivot[1], 0.024, -0.42, 0.42, 16)),
              tp(steel, cyl('y', knee[0], knee[1], 0.021, -0.36, 0.36, 16))]
    # Cabezal: dos canales de aluminio, pletinas de carbón, cuernos, travesaños y resortes de suspensión.
    hx = head_pivot[0]
    for dx in (-0.12, 0.12):
        x = hx + dx
        parts += [tp(alu, box(x - 0.035, x + 0.035, -0.82, 0.82, top - 0.085, top - 0.035)),
                  tp(carbon, box(x - 0.03, x + 0.03, -0.80, 0.80, top - 0.035, top))]
        for sy in (-1, 1):
            parts.append(tp(alu, beam((x, sy * 0.82, top - 0.06), (x, sy * 1.00, top - 0.15), 0.035, 0.035)))
    for y in (-0.60, 0.0, 0.60):
        parts.append(tp(alu, box(hx - 0.13, hx + 0.13, y - 0.02, y + 0.02, top - 0.082, top - 0.05)))
    for sy in (-1, 1):
        for dx in (-0.12, 0.12):
            parts.append(tp(spring, cyl('z', hx + dx, sy * 0.34, 0.016, top - 0.11, top - 0.085, 12)))
    # Trenzas de cobre (subbastidor a brazo inferior, brazo superior a cabezal) y cable de alta tensión a la caja del techo.
    for sy in (-1, 1):
        parts += _wire(_curve((x0 + 0.45, sy * 0.10, jz + 0.02), (knee[0] + 0.08, sy * 0.10, knee[1] - 0.02), 0.07), 0.018, copper)
        parts += _wire(_curve((x0 - 0.30, sy * 0.22, knee[1] + 0.06), (hx - 0.04, sy * 0.22, top - 0.10), 0.05), 0.018, copper)
    run = [(x0 + 0.66, -0.50, jz + 0.01), (x0 + 0.92, -0.50, z0 + 0.20), (x0 + 1.10, -0.44, z0 + 0.07), (x0 + 1.32, -0.25, z0 + 0.055)]
    parts += _wire(run, 0.04, cable)
    parts += [tp(dark, box(x0 + 1.30, x0 + 1.85, -0.36, 0.02, z0, z0 + 0.15)), tp(dark, box(x0 + 1.33, x0 + 1.82, -0.33, -0.01, z0 + 0.15, z0 + 0.17))]
    glb.add_mesh_node('roof__Pantografo plegado FM86', 'roof', parts)


def finish(glb):
    _FINISH(glb)                                 # lo del NM-73
    cab = any(n.get('name') == 'exterior__Faldon del frente FM86' for n in glb.nodes)
    F.remove_rubber_running_gear(glb)
    F.steel_running_gear(glb)
    if cab:
        pantograph86(glb, PANTO_X)
    swaps = (('NM73', 'FM86'), ('FE07', 'FM86'), ('Frente naranja', 'Frente crema'), ('gris claro del techo', 'gris claro del techo'), ('Laca bermellon', 'Laca crema'), ('bermellon', 'crema'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)
    for material in glb.js.get('materials', []):
        if material.get('name', '').startswith(('Moldura oscura de ventana', 'Hule negro de ventana')):
            material['pbrMetallicRoughness'].update({'baseColorFactor': [0.12, 0.125, 0.13, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.4})


def install():
    T.LACA = CREAM
    T.ROOF_GRAY = ROOF_LIGHT
    T.build_front = build_front
    T.body_details = body_details
    T.finish = finish


def main():
    install()
    T.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(T.MODELS / 'NM79_cabina.glb.gz', T.MODELS / 'FM86_cabina.glb.gz')
    b = T.build_intermediate(T.MODELS / 'NM79_intermedio.glb.gz', T.MODELS / 'FM86_intermedio.glb.gz')
    for name in ('FM86_cabina', 'FM86_intermedio'):
        print(name, round((T.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
