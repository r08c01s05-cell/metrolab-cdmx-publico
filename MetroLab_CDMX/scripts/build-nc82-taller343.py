#!/usr/bin/env python3
"""NC-82 (Bombardier, Líneas 6 y 9): coches con cabina e intermedio para el patio y el taller (revisión 343).

Parte de la cadena de constructores del NM-73 (scripts/build-nm73-taller327.py, que a su vez carga la del NE-92 y la del NM-83A) sobre los
GLB del NM-79, y sustituye lo que cambia: carrocería roja sin las cintas grises, frente plano con el marco rojo, banda gris de cuatro luces
redondas bajo el parabrisas, número de la unidad en el panel rojo y pantalla de destino. No lee ni modifica el NM-73 ni los demás modelos:
escribe archivos nuevos.

Referencia: UNA sola fotografía, la figura 27 del compendio técnico del usuario (COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf, p. 99),
"NC-82 fotografiado en Martín Carrera"; es un cuadro de video pequeño y borroso de la unidad 348 con la pantalla "05 PANTITLAN". No hay
fotos del costado de cerca, del interior ni de la cabina. No se buscaron planos ni fichas técnicas.

Lo que se ve en la foto y se modeló:
  - Carrocería roja lisa (sin franjas), puertas grises y ventanas altas entre pilares del color de la carrocería.
  - Frente casi plano y recto: marco rojo alrededor de un parabrisas oscuro con reflejos casi de lado a lado con la pantalla de destino arriba a la izquierda
    ("05" verde amarillento y "PANTITLAN" tenue), banda gris bajo el vidrio con cuatro luces redondas repartidas a todo lo ancho y el
    número "348" en blanco sobre el panel rojo de abajo, a la derecha vista de frente.
Lo que NO está respaldado por fotos y queda igual que en el modelo del NM-73: interior (paredes crema, asientos azul grisáceo, piso verdoso),
techo gris claro, ventanas partidas por pilares (los marcos sí se pusieron claros, como en la foto), bogies, equipo bajo caja, cabina por dentro y testero.
Las cotas del frente salen de la foto y del modelo del NM-79; son aproximadas, no un plano de fabricante.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-nc82-taller343.py
    python3 scripts/build-ventiladores-338.py NC82

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/NC82_cabina.glb.gz y NC82_intermedio.glb.gz
Requiere numpy, Pillow y scipy. No necesita Blender.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_nm73_327', Path(__file__).with_name('build-nm73-taller327.py'))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
N, B = T.N, T.B
_BODY_DETAILS, _FINISH = T.body_details, T.finish     # las originales del NM-73, antes de sustituirlas

UNIDAD = '348'                                   # número de la unidad de la foto
DESTINO, TERMINAL = '05', 'PANTITLAN'
RED = [0.80, 0.05, 0.022, 1]                    # rojo bermellón (el taller oscurece los tonos)
BAND_GRAY = [0.34, 0.35, 0.37, 1]                # banda gris de las luces
RING_GRAY = [0.50, 0.52, 0.54, 1]
LENS_DARK = [0.055, 0.06, 0.066, 1]
LAMP_Y = (0.92, 0.30)                            # cuatro luces: ±0.92 y ±0.30
LAMP_Z, LAMP_R = 1.88, 0.062
BAND_Z0, BAND_Z1, BAND_Y = 1.66, 2.10, 1.12


class Nose82(T.CafNose):
    """Mismo perfil del NM-73, pero con las esquinas de la cara más vivas: en la foto el frente se ve facetado, con una arista vertical."""

    def radius(self, z):
        w = self.width(z)
        return max(0.02, min(0.065, 0.85 * w, self.x_join(z) - self.xf(z)))


def sign_png():
    """Pantalla de destino de la foto: número de línea en verde amarillento a la izquierda y la terminal tenue."""
    image = Image.new('RGBA', (1280, 160), (6, 9, 8, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1279, 159), outline=(28, 34, 32, 255), width=6)
    font = B.font(112)
    draw.text((40, 20), DESTINO, fill=(212, 236, 92, 255), font=font)
    draw.text((250, 20), TERMINAL, fill=(92, 104, 84, 255), font=font)
    draw.rectangle((44, 128, 112, 146), fill=(150, 196, 96, 255))
    return N.png_bytes(image)


def glare_png():
    """Reflejos tenues en diagonal sobre el vidrio oscuro y un degradado más claro arriba (en la foto el vidrio refleja las luces del andén)."""
    image = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for row in range(256):
        alpha = int(34 * max(0.0, 1.0 - row / 150.0))
        draw.line([(0, row), (255, row)], fill=(150, 176, 196, alpha))
    for x0, w, a in ((30, 40, 26), (110, 16, 20), (170, 26, 16)):
        draw.polygon([(x0 + 110, 0), (x0 + 110 + w, 0), (x0 - 30 + w, 255), (x0 - 30, 255)], fill=(190, 215, 235, a))
    return N.png_bytes(image)


def build_front(glb, z_bottom):
    """Frente del NC-82: mismo contorno y parabrisas del NM-73 (frente casi plano), todo rojo, con la banda gris de cuatro luces."""
    nose = Nose82(z_bottom)
    paint = glb.material('Pintura naranja exterior')
    WS_Y, WS_Z0, WS_Z1 = T.WS_Y, T.WS_Z0, T.WS_Z1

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

    # Piel del frente toda de laca roja (en la foto no hay marco de otro color ni junta a la altura del faldón).
    PP, NN, II = nose.skin()
    glb.add_mesh_node('exterior__Frente rojo NC82', 'exterior', [(paint, B.to_gl(PP), B.to_gl(NN), None, II)])
    dark = solid('Hueco oscuro bajo el frente NC82', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.26, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    glb.add_mesh_node('exterior__Hueco bajo el frente NC82', 'exterior', [(dark, B.to_gl(p), B.to_gl(n), None, i)])

    # Banda gris bajo el parabrisas con biseles (filo claro arriba, sombra abajo) y cuatro faros: bisel oscuro, aro claro, lente y un brillo.
    band = solid('Banda gris de luces NC82', BAND_GRAY, 0.2, 0.5)
    glb.add_mesh_node('exterior__Banda gris de luces NC82', 'exterior', [patch_part(band, -BAND_Y, BAND_Y, BAND_Z0, BAND_Z1, 0.005, 24, 4)])
    edge = B.satin(glb, 'Filo claro de la banda NC82', [0.62, 0.63, 0.65, 1], 0.4, 0.3)
    shade = solid('Sombra baja de la banda NC82', [0.07, 0.072, 0.078, 1], 0.1, 0.7)
    glb.add_mesh_node('exterior__Biseles de la banda NC82', 'exterior', [
        patch_part(edge, -BAND_Y, BAND_Y, BAND_Z1 - 0.022, BAND_Z1, 0.008, 24, 2), patch_part(shade, -BAND_Y, BAND_Y, BAND_Z0, BAND_Z0 + 0.026, 0.008, 24, 2),
        patch_part(shade, BAND_Y - 0.02, BAND_Y, BAND_Z0, BAND_Z1, 0.008, 2, 4), patch_part(shade, -BAND_Y, -BAND_Y + 0.02, BAND_Z0, BAND_Z1, 0.008, 2, 4)])
    ring = B.satin(glb, 'Aro lustroso de faro NC82', RING_GRAY, 0.6, 0.25)
    bezel = solid('Bisel oscuro de faro NC82', [0.035, 0.037, 0.04, 1], 0.2, 0.5)
    lens = solid('Lente oscuro de faro NC82', LENS_DARK, 0.1, 0.2)
    glint = solid('Brillo del lente NC82', [0.55, 0.6, 0.66, 1], 0.0, 0.2, emissive=[0.22, 0.25, 0.3])
    lamps = []
    for sgn in (1, -1):
        for y in LAMP_Y:
            lamps += [disc_part(bezel, sgn * y, LAMP_Z, LAMP_R * 1.22, 0.008), disc_part(ring, sgn * y, LAMP_Z, LAMP_R, 0.011),
                      disc_part(lens, sgn * y, LAMP_Z, LAMP_R * 0.74, 0.015), disc_part(glint, sgn * y + 0.016, LAMP_Z + 0.018, LAMP_R * 0.2, 0.017, 16, 2)]
    glb.add_mesh_node('exterior__Faros NC82', 'exterior', lamps)

    # Número de la unidad en blanco sobre el panel rojo, a la derecha vista de frente.
    number = textured(B.text_png(UNIDAD, (250, 250, 246, 255), 512, 256, 190, letter_spacing=0.04), 'Rotulo numero frente NC82', emissive=True, strength=0.35)
    glb.add_mesh_node('exterior__Numero del frente NC82', 'exterior', [patch_part(number, -0.98, -0.52, 1.30, 1.52, 0.009, 8, 3)])

    # Parabrisas: fondo oscuro opaco, vidrio tintado, burlete y pantalla de destino arriba a la izquierda (+y vista de frente).
    backing = solid('Fondo oscuro del parabrisas NC82', [0.008, 0.011, 0.015, 1], 0.2, 0.4, double=False)
    glb.add_mesh_node('exterior__Parabrisas oscuro NC82', 'exterior', [patch_part(backing, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.004, 18, 8)])
    tinted = solid('Tinte oscuro de parabrisas NC82', [0.030, 0.042, 0.052, 0.55], 0.30, 0.04, alpha=True, double=False)
    glb.add_mesh_node('exterior__Vidrio del parabrisas NC82', 'exterior', [patch_part(tinted, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.012, 18, 8)])
    glare = textured(glare_png(), 'Reflejo del parabrisas NC82')
    glb.add_mesh_node('exterior__Reflejo del parabrisas NC82', 'exterior', [patch_part(glare, -WS_Y + 0.02, WS_Y - 0.02, WS_Z0 + 0.02, WS_Z1 - 0.02, 0.014, 14, 6)])
    seal = solid('Burlete de parabrisas NC82', [0.014, 0.015, 0.017, 1], 0.0, 0.85)
    glb.add_mesh_node('exterior__Burlete del parabrisas NC82', 'exterior', [
        patch_part(seal, -WS_Y - 0.03, WS_Y + 0.03, WS_Z1, WS_Z1 + 0.03, 0.014, 18, 2), patch_part(seal, -WS_Y - 0.03, WS_Y + 0.03, WS_Z0 - 0.03, WS_Z0, 0.014, 18, 2),
        patch_part(seal, WS_Y, WS_Y + 0.03, WS_Z0 - 0.03, WS_Z1 + 0.03, 0.014, 2, 8), patch_part(seal, -WS_Y - 0.03, -WS_Y, WS_Z0 - 0.03, WS_Z1 + 0.03, 0.014, 2, 8)])
    sign = textured(sign_png(), 'Pantalla de destino NC82', emissive=True, strength=0.55)
    glb.add_mesh_node('exterior__Pantalla de destino NC82', 'exterior', [patch_part(sign, -0.40, 0.95, 3.16, 3.34, 0.018, 16, 3)])
    return nose


def body_details(glb, centers, cab):
    """Pilares de ventana del NM-73 sin las cintas grises: en la foto el costado es rojo liso."""
    _BODY_DETAILS(glb, centers, cab)
    for family in ('wallPos', 'wallNeg'):
        glb.remove_node(glb.node_named(f'{family}__Cintas grises NM73'))


def finish(glb):
    _FINISH(glb)
    swaps = (('NM73', 'NC82'), ('Pintura naranja exterior', 'Pintura bermellon exterior'), ('naranja rojizo', 'bermellon'), ('Franja naranja', 'Franja roja'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)
    for material in glb.js.get('materials', []):
        if material.get('name', '').startswith(('Moldura oscura de ventana', 'Hule negro de ventana')):      # en la foto los marcos de las ventanas son claros
            material['pbrMetallicRoughness'].update({'baseColorFactor': [0.70, 0.72, 0.73, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.35})
        if material.get('name', '').startswith('Pintura bermellon exterior'):
            material['emissiveFactor'] = [0.10, 0.012, 0.006]      # la laca heredada trae un brillo naranja: aquí se vería salmón


def install():
    T.LACA = RED
    T.build_front = build_front
    T.body_details = body_details
    T.finish = finish


def main():
    install()
    T.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(T.MODELS / 'NM79_cabina.glb.gz', T.MODELS / 'NC82_cabina.glb.gz')
    b = T.build_intermediate(T.MODELS / 'NM79_intermedio.glb.gz', T.MODELS / 'NC82_intermedio.glb.gz')
    for name in ('NC82_cabina', 'NC82_intermedio'):
        print(name, round((T.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
