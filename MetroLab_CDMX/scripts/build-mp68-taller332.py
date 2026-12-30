#!/usr/bin/env python3
"""MP-68 (Línea 5): coches con cabina e intermedio para el patio y el taller.

Parte de los GLB del NM-79 (mismo ancho de 2.50 m y alto de 3.60 m) y los ajusta con cinco fotografías de referencia del MP-68
(unidades 120, 069, 098, una rosa de la serie y un interior de la Línea 6). No lee ni modifica el NM-79, el NM-73 ni los demás
modelos: escribe archivos nuevos. Reutiliza el constructor del NM-73 (scripts/build-nm73-taller327.py), que a su vez usa los del
NE-92 y del NM-83A: ventanas, puertas, techo liso, laca, suciedad baja, arcos cromados y luminarias. El constructor del NM-73 busca sus
ayudantes en su propio módulo; aquí se sustituyen los que cambian (costados, frente, interior, nombres) y se le cambian las constantes.

Lo que cambia respecto al NM-73 (visible en las fotos):
  - Carrocería naranja sin franjas grises y sin pilares en las ventanas; techo gris claro.
  - Ventanas altas de esquinas redondeadas con marco plateado, rejilla de lamas debajo de cada una y otra más angosta arriba.
  - Hojas de puerta gris plateado con ventana alta y angosta.
  - Frente casi vertical, naranja, con el parabrisas grande dentro de un marco plateado ancho; los cuatro faros redondos van en la
    franja baja del marco (rojos en los extremos, blancos hacia el centro), la pantalla de destino arriba dentro del vidrio, la placa
    blanca con el número abajo a la izquierda, dos luces de posición oscuras en las esquinas bajas y un faldón oscuro azul grisáceo. No
    se dibuja ningún logotipo.
  - Interior: paredes y cielo azul grisáceo claro, difusores blanco azulado, asientos azul verdoso oscuro con el respaldo crema por la
    cara de atrás, arco cromado sobre cada respaldo, postes de acero claro y piso azul grisáceo.
Lo que NO cambia (no hay fotografías): bogies, motores, equipo bajo caja, estructura del techo equipado, cabina del conductor por
dentro, puerta de cabina (cerrada, gris, con ventana angosta, como en el NM-73) y el testero de atrás, que siguen siendo los del NM-79.
Las cotas salen de las fotos y del modelo del NM-79; son aproximadas, no un plano de fabricante. La unidad 120 se toma de la foto.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-mp68-taller332.py

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/MP68_cabina.glb.gz y MP68_intermedio.glb.gz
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

_spec = importlib.util.spec_from_file_location('build_nm73', Path(__file__).with_name('build-nm73-taller327.py'))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
N = T.N
B = T.B
MODELS = B.MODELS

UNIDAD = '120'                                  # placa blanca del frente (foto de la unidad 120)
DESTINO = '05'                                  # número de línea en la pantalla de destino
LACA = [0.98, 0.12, 0.022, 1]                   # naranja rojizo, como el NM-73
ROOF_GRAY = [0.76, 0.78, 0.79, 1]               # techo gris claro (el taller oscurece los colores)
FRAME_SILVER = [0.70, 0.72, 0.74, 1]            # marco del parabrisas y de las ventanas, plateado
DOOR_SILVER = [0.52, 0.54, 0.56, 1]             # hojas de puerta gris plateado
DOOR_JOINT = [0.09, 0.095, 0.10, 1]
SKIRT_DARK = [0.075, 0.09, 0.115, 1]            # faldón y parachoques, azul grisáceo muy oscuro
WALL_BLUE = [0.60, 0.70, 0.76, 1]               # paredes y cielo del interior
FRISO_SLATE = [0.30, 0.34, 0.39, 1]             # franja central del cielo
FLOOR_BLUE = [0.55, 0.70, 0.86, 1]              # el piso trae una textura gris; esto la vuelve azul grisácea
SEAT_TEAL = [0.035, 0.12, 0.20, 1]              # asiento azul verdoso oscuro
SEAT_BACK = [0.80, 0.77, 0.66, 1]               # respaldo crema (cara de atrás)
WIN_SIZE = (0.98, 1.04)

WS_Y, WS_Z0, WS_Z1 = 0.98, 2.24, 3.30           # hueco del vidrio del parabrisas: semiancho y alturas
FRAME_W, FRAME_Z0 = 0.075, 2.05                 # ancho del marco y altura de la franja baja (donde van los faros)
Z_DARK = 1.57                                   # bajo esta altura el frente es faldón oscuro; queda entre dos filas de la piel (1.56 y 1.62) para que el corte sea recto
LAMP_Z = (FRAME_Z0 + WS_Z0) / 2


def apply_constants():
    """El constructor del NM-73 lee sus constantes en su propio módulo en cada llamada."""
    T.LACA, T.ROOF_GRAY = LACA, ROOF_GRAY
    T.CREAM, T.CEILING_GRAY = WALL_BLUE, FRISO_SLATE
    T.SEAT_BLUE_GRAY, T.FLOOR_TINT = SEAT_TEAL, FLOOR_BLUE
    T.DOOR_DARK, T.DOOR_JOINT_DARK = DOOR_SILVER, DOOR_JOINT
    T.WIN_SIZE = WIN_SIZE
    N.FRAME_DARK = FRAME_SILVER                 # N.darken_window_frames lo toma de aquí: en las fotos el marco es plateado


# ---------------------------------------------------------------------------------------------------------------
# Costados: rejilla angosta sobre cada ventana (las de abajo las pone N.add_side_grilles)
# ---------------------------------------------------------------------------------------------------------------
def body_details(glb, centers, cab):
    tex = glb.add_texture(N.grille_png(), 'Rejilla superior MP68')
    material = glb.new_material({'name': 'Rejilla de ventilacion superior MP68', 'doubleSided': False,
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.2, 'roughnessFactor': 0.55}})
    x_lo, x_hi = T.side_x_range(glb)
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        for c in centers:
            if cab and c < -7.0:                   # no sobre la puerta de cabina
                continue
            P, Nn, I, normal = B.decal(side * 1.2645, c - 0.40, c + 0.40, 3.20, 3.33, 'y', side)
            UV = np.stack([np.array([0, 1, 1, 0], dtype=float), np.array([1, 1, 0, 0], dtype=float)], axis=1)
            parts.append((material, B.to_gl(P), B.to_gl(Nn), UV, B.face_normals_outward(P, I, normal)))
        if parts:
            glb.add_mesh_node(f'{family}__Rejillas superiores MP68', family, parts)


# ---------------------------------------------------------------------------------------------------------------
# Interior
# ---------------------------------------------------------------------------------------------------------------
def split_seat_backs(glb, cream):
    """Los 28 asientos comparten una sola malla. Se parten sus triángulos: la cara de atrás del respaldo y sus cantos pasan a un
    segundo primitivo con el material crema; la cara del cojín y el asiento se quedan azul verdoso."""
    js = glb.js
    done = set()
    for node in glb.nodes:
        if node.get('name') != 'Carcasa inyectada continua157' or 'mesh' not in node or node['mesh'] in done:
            continue
        done.add(node['mesh'])
        prim = js['meshes'][node['mesh']]['primitives'][0]
        raw = {name: glb.read(acc) for name, acc in prim['attributes'].items()}
        kinds = {name: js['accessors'][acc]['type'] for name, acc in prim['attributes'].items()}
        pos, nrm = raw['POSITION'].astype(float), raw['NORMAL'].astype(float)
        tri = glb.read(prim['indices']).ravel().reshape(-1, 3)
        center, normal = pos[tri].mean(axis=1), nrm[tri].mean(axis=1)
        back = (center[:, 1] > 0.18) & (normal[:, 2] < 0.3)        # sobre el asiento (hay un hueco sin triángulos entre y = 0.15 y 0.21) y no mirando hacia el cojín
        if not back.any() or back.all():
            raise SystemExit('No se pudo separar el respaldo del asiento')

        def make(select):
            chosen = tri[select]
            used = np.unique(chosen)
            remap = np.full(len(pos), -1, dtype=np.int64)
            remap[used] = np.arange(len(used))
            attrs = {name: glb.add_accessor(raw[name][used].astype(raw[name].dtype), kinds[name], 34962) for name in raw}
            return attrs, glb.add_accessor(remap[chosen].astype(np.uint32).ravel(), 'SCALAR', 34963)
        keep_attrs, keep_idx = make(~back)
        back_attrs, back_idx = make(back)
        prim['attributes'], prim['indices'] = keep_attrs, keep_idx
        js['meshes'][node['mesh']]['primitives'].append({'attributes': back_attrs, 'indices': back_idx, 'material': cream, 'mode': 4})
    return len(done)


def interior_look(glb):
    N.interior_touches(glb)
    N.interior_detail(glb)
    glb.remove_node(glb.node_named('interior__Marcas del piso NE92'))     # las rayas del piso son del NE-92
    js = glb.js['materials']
    js[glb.material('Panel cielo gris claro NE92')]['emissiveFactor'] = [0.27, 0.31, 0.34]    # sin luminarias en el taller, el cielo se vería negro
    js[glb.material('Friso gris oscuro interior NE92')]['emissiveFactor'] = [0.10, 0.115, 0.13]
    diffuser = js[glb.material('Difusor opalino estriado141')]
    diffuser['pbrMetallicRoughness']['baseColorFactor'] = [0.93, 0.96, 0.98, 1]
    diffuser['emissiveFactor'] = [0.92, 0.97, 1.0]
    cream = glb.new_material({'name': 'Respaldo crema de asiento MP68', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': SEAT_BACK, 'metallicFactor': 0.0, 'roughnessFactor': 0.55}})
    split_seat_backs(glb, cream)


# ---------------------------------------------------------------------------------------------------------------
# Frente de la cabina
# ---------------------------------------------------------------------------------------------------------------
def sign_png(text):
    """Pantalla de destino: fondo verde grisáceo oscuro y número verde menta (en las fotos se ve una pantalla verdosa sobre el parabrisas)."""
    image = Image.new('RGBA', (1280, 160), (22, 34, 30, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1279, 159), outline=(60, 72, 68, 255), width=6)
    draw.text((64, 14), text, fill=(176, 232, 196, 255), font=B.font(124))
    return N.png_bytes(image)


def build_front(glb, z_bottom):
    nose = T.CafNose(z_bottom)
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

    # Piel del frente: naranja arriba; abajo, faldón azul grisáceo muy oscuro.
    PP, NN, II = nose.skin()
    centroid_z = PP[II].mean(axis=1)[:, 2]
    dark = solid('Faldon oscuro del frente MP68', SKIRT_DARK, 0.15, 0.55)
    lower = T.subset(PP, NN, II, centroid_z < Z_DARK)
    upper = T.subset(PP, NN, II, centroid_z >= Z_DARK)
    glb.add_mesh_node('exterior__Faldon del frente MP68', 'exterior', [(dark, B.to_gl(lower[0]), B.to_gl(lower[1]), None, lower[2])])
    glb.add_mesh_node('exterior__Piel del frente MP68', 'exterior', [(paint, B.to_gl(upper[0]), B.to_gl(upper[1]), None, upper[2])])
    # Bajos del frente: pieza oscura detrás del faldón para que no se vea el hueco desde abajo.
    hole = solid('Hueco oscuro bajo el frente MP68', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.26, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    glb.add_mesh_node('exterior__Hueco bajo el frente MP68', 'exterior', [(hole, B.to_gl(p), B.to_gl(n), None, i)])

    # Parabrisas: fondo oscuro opaco (no se ve la cabina del NM-79), vidrio tintado por delante y marco plateado ancho.
    backing = solid('Fondo oscuro del parabrisas MP68', [0.008, 0.011, 0.015, 1], 0.2, 0.4, double=False)
    glb.add_mesh_node('exterior__Parabrisas oscuro MP68', 'exterior', [patch_part(backing, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.004, 18, 8)])
    tinted = solid('Tinte oscuro de parabrisas MP68', [0.030, 0.042, 0.052, 0.60], 0.30, 0.04, alpha=True, double=False)
    glb.add_mesh_node('exterior__Vidrio del parabrisas MP68', 'exterior', [patch_part(tinted, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.012, 18, 8)])
    silver = B.satin(glb, 'Marco plateado del parabrisas MP68', FRAME_SILVER, 0.55, 0.28)
    seal = solid('Burlete de parabrisas MP68', [0.014, 0.015, 0.017, 1], 0.0, 0.85)
    y_out = WS_Y + FRAME_W
    glb.add_mesh_node('exterior__Marco del parabrisas MP68', 'exterior', [
        patch_part(silver, -y_out, y_out, WS_Z1, WS_Z1 + FRAME_W, 0.010, 20, 2),
        patch_part(silver, -y_out, y_out, FRAME_Z0, WS_Z0, 0.010, 20, 2),
        patch_part(silver, WS_Y, y_out, WS_Z0, WS_Z1, 0.010, 2, 6),
        patch_part(silver, -y_out, -WS_Y, WS_Z0, WS_Z1, 0.010, 2, 6)])
    glb.add_mesh_node('exterior__Burlete del parabrisas MP68', 'exterior', [
        patch_part(seal, -WS_Y, WS_Y, WS_Z1 - 0.012, WS_Z1, 0.014, 18, 2), patch_part(seal, -WS_Y, WS_Y, WS_Z0, WS_Z0 + 0.012, 0.014, 18, 2),
        patch_part(seal, WS_Y - 0.012, WS_Y, WS_Z0, WS_Z1, 0.014, 2, 8), patch_part(seal, -WS_Y, -WS_Y + 0.012, WS_Z0, WS_Z1, 0.014, 2, 8)])

    # Cuatro faros redondos en la franja baja del marco: rojos en los extremos, blancos hacia el centro.
    white_lamp = solid('Faro blanco MP68', [0.9, 0.93, 0.96, 1], 0.0, 0.15, emissive=[0.85, 0.87, 0.9])
    red_lamp = solid('Luz roja de cola MP68', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.45, 0.0, 0.0])
    ring = B.satin(glb, 'Aro lustroso de faro MP68', [0.42, 0.44, 0.47, 1], 0.5, 0.3)
    lamps = []
    for sgn in (1, -1):
        lamps += [disc_part(ring, sgn * 0.88, LAMP_Z, 0.072, 0.013), disc_part(red_lamp, sgn * 0.88, LAMP_Z, 0.057, 0.018),
                  disc_part(ring, sgn * 0.30, LAMP_Z, 0.072, 0.013), disc_part(white_lamp, sgn * 0.30, LAMP_Z, 0.057, 0.018)]
    glb.add_mesh_node('exterior__Faros MP68', 'exterior', lamps)

    # Pantalla de destino dentro de la parte alta del vidrio.
    sign = textured(sign_png(DESTINO), 'Pantalla de destino MP68', emissive=True, strength=0.55)
    glb.add_mesh_node('exterior__Pantalla de destino MP68', 'exterior', [patch_part(sign, -0.86, 0.86, 3.145, 3.285, 0.018, 16, 3)])

    # Placa blanca con el número, abajo a la izquierda del marco (a la izquierda viendo el frente de frente: +Y).
    plate = textured(T.plate_png(UNIDAD, (22, 22, 24, 255), (240, 240, 236, 255)), 'Placa numero frente MP68', opaque=True)
    glb.add_mesh_node('exterior__Placa del numero MP68', 'exterior', [patch_part(plate, 0.30, 0.76, 1.76, 1.97, 0.009, 8, 3)])

    # Dos luces de posición oscuras en las esquinas bajas del panel naranja.
    marker = solid('Luz de posicion oscura MP68', [0.03, 0.03, 0.035, 1], 0.1, 0.25)
    rim = solid('Marco de luz de posicion MP68', [0.012, 0.012, 0.014, 1], 0.0, 0.7)
    glb.add_mesh_node('exterior__Luces de posicion MP68', 'exterior', [
        patch_part(rim, sgn * 0.88 - 0.10, sgn * 0.88 + 0.10, 1.655, 1.755, 0.007, 4, 2) for sgn in (1, -1)] + [
        patch_part(marker, sgn * 0.88 - 0.085, sgn * 0.88 + 0.085, 1.665, 1.745, 0.011, 4, 2) for sgn in (1, -1)])
    return nose


# ---------------------------------------------------------------------------------------------------------------
# Nombres: lo que hereda 'NM83A', 'NE92' o 'NM73' de las funciones compartidas pasa a 'MP68'
# ---------------------------------------------------------------------------------------------------------------
def finish(glb):
    # La cara interior de la puerta de cabina es azul en el NM-73 (foto de la unidad 581); aquí no hay foto: se deja del color de la pared.
    try:
        glb.js['materials'][glb.material('Forro azul de puerta de cabina NM73')]['pbrMetallicRoughness']['baseColorFactor'] = WALL_BLUE
    except KeyError:      # el coche intermedio no tiene puerta de cabina
        pass
    swaps = (('NM83A', 'MP68'), ('NE92', 'MP68'), ('NM73', 'MP68'), ('gris claro', 'azul grisaceo'), ('gris oscuro interior', 'gris azulado interior'),
             ('Friso gris oscuro', 'Friso gris azulado'), ('Panel gris oscuro de difusor', 'Panel gris azulado de difusor'),
             ('gris oxford del techo', 'gris claro del techo'), ('Asiento polimero azul', 'Asiento polimero azul verdoso'),
             ('Piso verde antideslizante', 'Piso azul antideslizante'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)


def install():
    apply_constants()
    T.body_details = body_details
    T.build_front = build_front
    T.interior_look = interior_look
    T.finish = finish


def main():
    install()
    MODELS.mkdir(exist_ok=True)
    a = T.build_cab(MODELS / 'NM79_cabina.glb.gz', MODELS / 'MP68_cabina.glb.gz')
    b = T.build_intermediate(MODELS / 'NM79_intermedio.glb.gz', MODELS / 'MP68_intermedio.glb.gz')
    for name in ('MP68_cabina', 'MP68_intermedio'):
        print(name, round((MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
