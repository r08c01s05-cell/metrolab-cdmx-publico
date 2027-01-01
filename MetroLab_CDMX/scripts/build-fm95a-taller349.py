#!/usr/bin/env python3
"""FM-95A (Alstom, Línea A): coches con cabina e intermedio para el patio y el taller (revisión 349).

Parte de la cadena del FM-86 (scripts/build-fm86-taller347.py: caja crema con franjas naranjas, ruedas de acero y pantógrafo, sobre la del
FE-07, el NC-82, el NM-73, el NE-92 y el NM-83A) sobre los GLB del NM-79 y cambia el frente. No lee ni modifica los demás modelos:
escribe archivos nuevos.

Referencia: la figura 29 del compendio técnico del usuario (COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf, p. 353: frente del FM95 con la
unidad 58, tomado desde abajo) y seis capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FM-95A (unidades
41, 44, 45, 51 y 54: frentes, costados y la caja vista de cerca). Cifras del compendio (tabla 49): Alstom, 6 coches (4 motrices y 2 remolques),
99.380 m de largo, 2.50 m de ancho, caja de 3.90 m en la tabla de 2013, suspensión primaria de campana, motor asíncrono con control VVVF,
puertas eléctricas; dos trenes convertidos a 9 coches al cierre de 2024. No se buscaron planos ni fichas técnicas.

Lo que se ve en las fotos y se modeló:
  - Caja azul brillante con puertas gris plata, una franja naranja delgada a la altura del umbral entre puertas con una línea oscura encima, y
    otra franja naranja que corre arriba de las ventanas y se adelgaza hacia atrás. El tramo de pared junto a la puerta de cabina es naranja.
  - Frente: parte alta azul con el parabrisas grande y oscuro, dos cajas oscuras de faros bajo el vidrio (cada una con un faro blanco y uno rojo
    pequeño), faldón naranja liso con la bandera tricolor al centro y el número a la derecha (vista de frente), y una caja azul con ranuras
    sobre el techo del frente. Pilotos ámbar pequeños en las esquinas altas, como en la foto del compendio.
  - Pantógrafo sobre el coche de cabina, detrás de la cabina.
No se dibujó el logotipo del Metro que va a la izquierda del faldón ni el escudo de la bandera.
Lo que NO está respaldado por fotos y queda aproximado: las cotas del frente y de las franjas (salen de las fotos y del modelo del NM-79, no de
un plano), el rótulo "FM.058" del costado (repite el número del frente, como se ve en las fotos del FM-41), el techo de los coches
intermedios, los bogies (ruedas de acero con un dibujo sencillo) y el acoplador: en algunas unidades se ve a la vista y en otras no, y aquí no
se dibuja. Interior, puertas, ventanas, cabina por dentro y equipo bajo caja son los del NM-73 y el NM-79. La altura de caja de 3.90 m no se
aplicó: el modelo conserva la del NM-79. El naranja que envuelve la cabina se aproxima con franjas rectas, no con la curva real.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-fm95a-taller349.py
    python3 scripts/build-ventiladores-338.py FM95A

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/FM95A_cabina.glb.gz y FM95A_intermedio.glb.gz
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

_spec = importlib.util.spec_from_file_location('build_fm86_347', Path(__file__).with_name('build-fm86-taller347.py'))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
F, T, N, B = M.F, M.T, M.N, M.B

NUMERO = '58'                                    # número que se ve en el frente de la foto del compendio
UNIDAD = 'FM.058'                                # rótulo del costado: se repite el número del frente (supuesto)
BLUE = [0.015, 0.055, 0.48, 1]                   # azul brillante de la caja (valores lineales de glTF)
BLUE_ROOF = [0.02, 0.07, 0.40, 1]
DOOR_SILVER = [0.50, 0.52, 0.54, 1]              # hojas de puerta gris plata
ORANGE = [0.95, 0.20, 0.01, 1]                   # naranja más amarillo que el del FM-86
DARK = M.DARK
SKIRT_TOP = 1.78                                 # el faldón naranja llega hasta las cajas de faros
FLAG_Z = (1.50, 1.66)
NUMBER_Z = (1.50, 1.68)
HOUSING_Z = (1.80, 1.99)                         # cajas de faros bajo el parabrisas
HOUSING_Y = (0.52, 0.98)
LAMP_Z = 1.895
LOWER_STRIPE = (1.12, 1.21)                      # franja delgada del umbral
LOWER_LINE = (1.23, 1.25)                        # línea oscura fina encima
UPPER_STRIPE_TOP = 3.40                          # franja de arriba: borde alto fijo
UPPER_STRIPE_BOTTOM = (3.12, 3.34)               # alto de la franja junto a la cabina y al fondo del coche


def _red_lamp_png():
    """El faro blanco de la cadena del FM-86, teñido de rojo."""
    white = Image.open(__import__('io').BytesIO(M._lamp86_png())).convert('RGBA')
    tint = Image.new('RGBA', white.size, (255, 52, 44, 255))
    out = ImageChops.multiply(white, tint)
    out.putalpha(white.getchannel('A'))
    return N.png_bytes(out)


def build_front(glb, z_bottom):
    """Frente del FM-95A según la foto: contorno y parabrisas de la cadena del FE-07, franja azul, franja naranja con bandera y número,
    faldón liso, cajas de faros en las esquinas y pilotos ámbar."""
    nose = F.build_front(glb, z_bottom)
    for name in ('Detalles verdes del frente FE07', 'Numero del frente FE07', 'Faros FE07', 'Rejillas del frente FE07', 'Tapa del enganche FE07',
                 'Sombreado del frente FE07'):
        glb.remove_node(glb.node_named('exterior__' + name))
    for material in glb.js['materials']:                       # la caja del techo del frente (de la cadena del FE-07) pasa a azul
        if material.get('name') == 'Naranja del techo FE07':
            material['name'] = 'Azul del techo FE07'
            material['pbrMetallicRoughness']['baseColorFactor'] = BLUE_ROOF
    WS_Y, WS_Z0, WS_Z1 = T.WS_Y, T.WS_Z0, T.WS_Z1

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

    shade = textured(M._shade86_png(), 'Sombreado bajo del frente FM86', rough=0.9)
    glb.add_mesh_node('exterior__Sombreado del frente FM86', 'exterior', [part(shade, -1.12, 1.12, z_bottom + 0.02, 2.05, 0.0075, 10, 5)])

    orange = B.satin(glb, 'Faldon naranja del frente FM86', ORANGE, 0.1, 0.45)
    glb.add_mesh_node('exterior__Faldon del frente FM86', 'exterior', [part(orange, -1.12, 1.12, z_bottom + 0.02, SKIRT_TOP, 0.0045, 10, 4)])

    # Bandera al centro y número a la derecha vista de frente (-y).
    flag = textured(M._flag_png(), 'Bandera del frente FM86', rough=0.6)
    glb.add_mesh_node('exterior__Bandera del frente FM86', 'exterior', [part(flag, -0.14, 0.30, FLAG_Z[0], FLAG_Z[1], 0.0095, 4, 2)])
    number = textured(B.text_png(NUMERO, (244, 244, 240, 255), 512, 256, 210, letter_spacing=0.04), 'Rotulo numero frente FM86', rough=0.55)
    glb.add_mesh_node('exterior__Numero del frente FM86', 'exterior', [part(number, -0.95, -0.50, NUMBER_Z[0], NUMBER_Z[1], 0.0095, 8, 3)])

    # Cajas de faros con un faro blanco (hacia el centro) y uno rojo pequeño (hacia la esquina).
    housing = B.satin(glb, 'Caja de faros del frente FM86', [0.03, 0.032, 0.036, 1], 0.2, 0.5)
    white_lamp = textured(M._lamp86_png(), 'Faro blanco del frente FM86', rough=0.3, metal=0.1, emissive=0.14)
    red_lamp = textured(_red_lamp_png(), 'Faro rojo del frente FM86', rough=0.3, metal=0.1, emissive=0.3)
    boxes, lamps = [], []
    for sgn in (1, -1):
        y0, y1 = sorted((sgn * HOUSING_Y[0], sgn * HOUSING_Y[1]))
        boxes.append(part(housing, y0, y1, HOUSING_Z[0], HOUSING_Z[1], 0.0085, 6, 2))
        yw, yr = sgn * 0.66, sgn * 0.88
        lamps.append(part(white_lamp, yw - 0.065, yw + 0.065, LAMP_Z - 0.065, LAMP_Z + 0.065, 0.012, 6, 6))
        lamps.append(part(red_lamp, yr - 0.045, yr + 0.045, LAMP_Z - 0.045, LAMP_Z + 0.045, 0.012, 6, 6))
    glb.add_mesh_node('exterior__Cajas de faros FM86', 'exterior', boxes)
    glb.add_mesh_node('exterior__Faros FM86', 'exterior', lamps)

    # Pilotos ámbar pequeños en las esquinas altas del parabrisas y placa clara pequeña abajo al centro.
    amber = glb.new_material({'name': 'Piloto ambar del frente FM86', 'doubleSided': False,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.95, 0.55, 0.08, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.3},
                              'emissiveFactor': [1.0, 0.5, 0.06], 'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': 0.7}}})
    plate = B.satin(glb, 'Placa clara del frente FM86', [0.80, 0.80, 0.78, 1], 0.2, 0.5)
    glb.add_mesh_node('exterior__Pilotos y placa FM86', 'exterior', [
        part(amber, 0.85, 0.95, WS_Z1 + 0.02, WS_Z1 + 0.09, 0.009, 3, 2), part(amber, -0.95, -0.85, WS_Z1 + 0.02, WS_Z1 + 0.09, 0.009, 3, 2),
        part(plate, -0.06, 0.06, z_bottom + 0.04, z_bottom + 0.13, 0.008, 3, 2)])
    return nose


def body_details(glb, centers, cab):
    """Pilares de ventana del NM-73 sin las cintas grises; franja naranja delgada con línea oscura entre puertas, franja de arriba que se
    adelgaza hacia atrás, tramo naranja junto a la puerta de cabina y rótulo FM.058 en blanco."""
    M._BODY_DETAILS(glb, centers, cab)
    for family in ('wallPos', 'wallNeg'):
        glb.remove_node(glb.node_named(f'{family}__Cintas grises NM73'))
    x_lo, x_hi = T.side_x_range(glb)
    x_band = x_lo + 0.02
    if cab:
        x_lo = max(x_lo, -7.06)
    orange = B.satin(glb, 'Franjas naranjas laterales FM86', ORANGE, 0.1, 0.45)
    dark = B.satin(glb, 'Linea oscura lateral FM86', DARK, 0.2, 0.5)
    gaps = N.door_gaps(x_lo, x_hi - 0.02)
    label = None
    if cab:
        tex = glb.add_texture(B.text_png(UNIDAD, (244, 244, 240, 255), 512, 128, 92, letter_spacing=0.06), 'Rotulo ' + UNIDAD.replace('.', ''))
        label = glb.new_material({'name': 'Rotulo ' + UNIDAD.replace('.', ''), 'doubleSided': False, 'alphaMode': 'BLEND',
                                  'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.6}})

    def stripe_z(x):
        t = min(1.0, max(0.0, (x - (-6.5)) / 6.0))
        return UPPER_STRIPE_BOTTOM[0] + (UPPER_STRIPE_BOTTOM[1] - UPPER_STRIPE_BOTTOM[0]) * t

    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []

        def add(material, P, Nn, I, n):
            parts.append((material, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), B.face_normals_outward(P, I, n)))
        for k, (a, b) in enumerate(gaps):
            for mat, (z0, z1) in ((orange, LOWER_STRIPE), (dark, LOWER_LINE)):
                P, Nn, I, n = B.decal(side * 1.2646, a, b, z0, z1, 'y', side)
                add(mat, P, Nn, I, n)
            poly = [(a, stripe_z(a)), (b, stripe_z(b)), (b, UPPER_STRIPE_TOP), (a, UPPER_STRIPE_TOP)]
            P, Nn, I = B.flat_polys([poly], side * 1.2646, side)
            parts.append((orange, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), I))
            if cab and k == 0:                                     # tramo de pared junto a la puerta de cabina, todo naranja
                P, Nn, I, n = B.decal(side * 1.2647, a, b, 1.12, UPPER_STRIPE_TOP, 'y', side)
                add(orange, P, Nn, I, n)
        if cab:                                                    # franja baja bajo la puerta de cabina, hasta la esquina
            P, Nn, I, n = B.decal(side * 1.2647, x_band, x_lo, 0.92, 1.50, 'y', side)
            add(orange, P, Nn, I, n)
        if label is not None and len(gaps) > 1:
            a, b = gaps[1]
            w = min(1.0, (b - a) - 0.1)
            x0, x1 = (a + b) / 2 - w / 2, (a + b) / 2 + w / 2
            P, Nn, I, n = B.decal(side * 1.2648, x0, x1, 1.30, 1.30 + w * 0.25, 'y', side)
            u = (x1 - P[:, 0]) / (x1 - x0) if side > 0 else (P[:, 0] - x0) / (x1 - x0)
            v = (P[:, 2].max() - P[:, 2]) / (P[:, 2].max() - P[:, 2].min())
            parts.append((label, B.to_gl(P), B.to_gl(Nn), np.stack([u, v], axis=1), B.face_normals_outward(P, I, n)))
        glb.add_mesh_node(f'{family}__Franjas naranjas FM86', family, parts)


def finish(glb):
    M.finish(glb)
    cab = any(n.get('name') == 'exterior__Faldon del frente FM95A' for n in glb.nodes)
    swaps = (('FM86', 'FM95A'), ('Laca crema', 'Laca azul'), ('Frente crema', 'Frente azul'))
    if cab:
        swaps += (('Pintura gris claro del techo', 'Laca azul del techo'),)
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)
    for material in glb.js.get('materials', []):
        if material.get('name', '').startswith('Laca azul'):
            material['emissiveFactor'] = [0.0, 0.004, 0.03]          # la laca heredada trae un emisivo naranja que no va con el azul
        if material.get('name', '').startswith('Pintura gris de puerta'):
            material['pbrMetallicRoughness'].update({'baseColorFactor': DOOR_SILVER, 'metallicFactor': 0.35, 'roughnessFactor': 0.4})


def install(cab=True):
    M.install()
    M.UNIDAD = UNIDAD
    T.LACA = BLUE
    T.ROOF_GRAY = BLUE_ROOF if cab else M.ROOF_LIGHT
    T.build_front = build_front
    T.body_details = body_details
    T.finish = finish


def main():
    install(cab=True)
    T.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(T.MODELS / 'NM79_cabina.glb.gz', T.MODELS / 'FM95A_cabina.glb.gz')
    install(cab=False)
    b = T.build_intermediate(T.MODELS / 'NM79_intermedio.glb.gz', T.MODELS / 'FM95A_intermedio.glb.gz')
    for name in ('FM95A_cabina', 'FM95A_intermedio'):
        print(name, round((T.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
