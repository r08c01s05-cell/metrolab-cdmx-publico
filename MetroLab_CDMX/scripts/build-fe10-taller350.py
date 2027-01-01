#!/usr/bin/env python3
"""FE-10 (CAF, Línea 12): coches con cabina e intermedio para el patio y el taller (revisión 350).

Parte de la cadena del FE-07 (scripts/build-fe07-taller345.py, que carga la del NC-82, la del NM-73, la del NE-92 y la del NM-83A) sobre los
GLB del NM-79. El FE-10 y el FE-07 son de CAF y comparten el frente casi plano con el parabrisas negro grande, así que se conserva esa base
y se cambia lo que se ve distinto en las fotos. No lee ni modifica los demás modelos: escribe archivos nuevos.

Referencia: ocho capturas de pantalla que el usuario mandó el 1 de enero de 2027 con fotos públicas del FE-10 de la Línea 12 (unidades 01, 03,
12, 17 y 43: frentes, costados en nave y en estación, y el interior con asientos amarillos). No se buscaron planos, fichas técnicas ni cifras.

Lo que se ve en las fotos y se modeló:
  - Carrocería naranja rojizo, con una banda verde limón a la altura del umbral que entre puertas llena la parte baja del costado, y una tira
    verde limón curva junto a la puerta de cabina que sube hacia el techo. Pilares de ventana del color de la carrocería.
  - Frente: parabrisas negro grande con el número abajo a la derecha (se usa el 17 de una de las fotos), dos detalles verde limón en las esquinas
    altas, faros redondos (aro negro y lente blanca) bajo las esquinas del parabrisas, una caja negra con rejilla en cada esquina baja y la
    cabeza del acoplador a la vista en el centro. Caja de ventilación naranja sobre el techo del frente.
  - Pantógrafo plegado sobre el techo de los coches intermedios, copiado del FE-07 (en las fotos del FE-10 no se ve uno con claridad).
No se dibujó el águila dorada del frente ni el logotipo del Metro que va en el costado.
Lo que NO está respaldado por fotos y queda igual que en el modelo del NM-73 / NM-79: interior (las fotos muestran asientos amarillos y aquí
no se cambiaron), puertas, ventanas, cabina por dentro, testero y equipo bajo caja. El tren de rodaje es el dibujo sencillo de ruedas de acero
del FE-07. Las cotas salen de las fotos y del modelo del NM-79, no de un plano. El rótulo del destino del frente repite "MIXCOAC", como se lee
en una de las fotos.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-fe10-taller350.py
    python3 scripts/build-ventiladores-338.py FE10

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/FE10_cabina.glb.gz y FE10_intermedio.glb.gz
Requiere numpy, Pillow y scipy. No necesita Blender.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_fe07_345', Path(__file__).with_name('build-fe07-taller345.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
T, N, B = F.T, F.N, F.B

UNIDAD = '17'                                    # número que se ve en el frente de una de las fotos
ORANGE = [1.0, 0.19, 0.006, 1]                  # naranja rojizo de las fotos (valores lineales de glTF)
ROOF_ORANGE = [0.80, 0.14, 0.01, 1]
LIME = [0.50, 0.66, 0.03, 1]                     # verde limón más amarillo que el del FE-07
STRIPE_Z = (1.02, 1.55)                          # banda lateral: más ancha que la del FE-07
SWOOSH_X = (-6.66, -6.50)                        # tira curva entre la puerta de cabina y la primera puerta de pasajeros
SWOOSH_BOW = 0.30                                # cuánto se adelanta la tira al llegar al techo
SWOOSH_Z = (1.40, 3.42)
LAMP_Y, LAMP_Z = 0.70, 1.86
GRILLE_Y, GRILLE_Z = 0.94, 1.40


def lamp_png():
    """Faro redondo: aro negro de goma, aro cromado fino y una lente blanca cálida con reflector estriado."""
    S = 256

    def paint(big, s):
        d = ImageDraw.Draw(big)
        c = S * s // 2

        def disc(r, fill, outline=None, width=1):
            d.ellipse((c - r, c - r, c + r, c + r), fill=fill, outline=outline, width=width)
        disc(112 * s, (8, 9, 10, 255))
        disc(104 * s, (18, 19, 21, 255), (36, 38, 41, 255), 2 * s)
        disc(74 * s, (128, 131, 136, 255))
        disc(69 * s, (26, 27, 30, 255))
        r = 62 * s
        for k in range(r, 0, -1):
            t = k / r
            disc(k, (int(150 + 95 * (1 - t)), int(150 + 90 * (1 - t)), int(138 + 80 * (1 - t)), 255))
        for k in range(1, 6):
            disc(int(r * k / 6), None, (60, 58, 50, 50), max(1, s // 2))
        d.ellipse((c - r * 0.62, c - r * 0.68, c - r * 0.05, c - r * 0.18), fill=(255, 255, 255, 130))
    return N.png_bytes(F._aa((S, S), paint))


def destination_png():
    """Rótulo de destino: fondo negro y texto ámbar."""
    W, H = 640, 96
    image = Image.new('RGBA', (W, H), (8, 9, 10, 255))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, W - 1, H - 1), outline=(30, 32, 35, 255), width=3)
    label = Image.open(__import__('io').BytesIO(B.text_png('06 MIXCOAC', (245, 170, 40, 255), W - 40, H - 22, 64, letter_spacing=0.08))).convert('RGBA')
    image.alpha_composite(label, (20, 11))
    return N.png_bytes(image)


def build_front(glb, z_bottom):
    """Frente del FE-07 con los faros y las rejillas de las fotos del FE-10 y un rótulo de destino arriba del parabrisas."""
    nose = F.build_front(glb, z_bottom)
    for name in ('Faros FE07', 'Rejillas del frente FE07'):
        glb.remove_node(glb.node_named('exterior__' + name))
    WS_Y, WS_Z0, WS_Z1 = T.WS_Y, T.WS_Z0, T.WS_Z1

    def solid(name, color, metal, rough):
        return glb.new_material({'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}})

    def textured(png, name, emissive=False, strength=1.0, rough=0.5):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False, 'alphaMode': 'BLEND',
                      'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, B.to_gl(PP), B.to_gl(NN), UV, II)

    lamp = textured(lamp_png(), 'Faro del frente FE07', emissive=True, strength=0.14, rough=0.3)
    glb.add_mesh_node('exterior__Faros FE07', 'exterior', [
        patch_part(lamp, s * LAMP_Y - 0.17, s * LAMP_Y + 0.17, LAMP_Z - 0.17, LAMP_Z + 0.17, 0.013, 8, 8) for s in (1, -1)])

    black = solid('Caja negra de rejilla FE07', F.BLACK, 0.2, 0.5)
    slat = solid('Rejilla gris oscura FE07', [0.10, 0.105, 0.115, 1], 0.3, 0.5)
    grilles = []
    for s in (1, -1):
        y0, y1 = sorted((s * GRILLE_Y - 0.15, s * GRILLE_Y + 0.15))
        grilles.append(patch_part(black, y0, y1, GRILLE_Z - 0.13, GRILLE_Z + 0.13, 0.008, 6, 3))
        for k in range(5):
            z = GRILLE_Z - 0.10 + k * 0.045
            grilles.append(patch_part(slat, y0 + 0.02, y1 - 0.02, z, z + 0.014, 0.011, 6, 2))
    glb.add_mesh_node('exterior__Rejillas del frente FE07', 'exterior', grilles)

    dest = textured(destination_png(), 'Rotulo de destino FE07', emissive=True, strength=0.5, rough=0.4)
    glb.add_mesh_node('exterior__Rotulo de destino FE07', 'exterior', [patch_part(dest, -0.62, 0.62, WS_Z1 - 0.20, WS_Z1 - 0.05, 0.022, 10, 2)])
    return nose


def body_details(glb, centers, cab):
    """Banda verde limón entre puertas (más ancha que la del FE-07) y, en el coche de cabina, la tira curva junto a la puerta de cabina."""
    F.STRIPE_Z = STRIPE_Z
    F.LIME = LIME
    F.body_details(glb, centers, cab)
    if not cab:
        return
    lime = glb.material('Franja verde limon lateral FE07')
    z = np.linspace(SWOOSH_Z[0], SWOOSH_Z[1], 16)
    t = np.clip((z - 2.0) / (SWOOSH_Z[1] - 2.0), 0.0, 1.0)
    shift = -SWOOSH_BOW * (t * t * (3 - 2 * t))                      # la tira se adelanta (x más negativa) al subir
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        polys = []
        for k in range(len(z) - 1):
            polys.append([(SWOOSH_X[0] + shift[k], z[k]), (SWOOSH_X[1] + shift[k], z[k]), (SWOOSH_X[1] + shift[k + 1], z[k + 1]), (SWOOSH_X[0] + shift[k + 1], z[k + 1])])
        P, Nn, I = B.flat_polys(polys, side * 1.2646, side)
        glb.add_mesh_node(f'{family}__Tira verde curva FE07', family, [(lime, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), I)])


def finish(glb):
    F.finish(glb)
    swaps = (('FE07', 'FE10'), ('Frente naranja', 'Frente naranja'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)
    for material in glb.js.get('materials', []):
        if material.get('name', '').startswith('Naranja del techo'):
            material['pbrMetallicRoughness']['baseColorFactor'] = ROOF_ORANGE


def install():
    F.install()
    F.UNIDAD = UNIDAD
    F.ORANGE, F.ROOF_ORANGE, F.LIME = ORANGE, ROOF_ORANGE, LIME
    T.LACA = ORANGE
    T.ROOF_GRAY = ROOF_ORANGE
    T.build_front = build_front
    T.body_details = body_details
    T.finish = finish


def main():
    install()
    T.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(T.MODELS / 'NM79_cabina.glb.gz', T.MODELS / 'FE10_cabina.glb.gz')
    b = T.build_intermediate(T.MODELS / 'NM79_intermedio.glb.gz', T.MODELS / 'FE10_intermedio.glb.gz')
    for name in ('FE10_cabina', 'FE10_intermedio'):
        print(name, round((T.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
