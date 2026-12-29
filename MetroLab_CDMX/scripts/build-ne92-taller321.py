#!/usr/bin/env python3
"""NE-92 (Línea 3): coches con cabina e intermedio para el patio y el taller.

Parte de los GLB del NM-79 (mismo ancho de 2.50 m y alto de 3.60 m; la ficha del STC da 17.18 m el coche M y 16.18 m los R y N,
que son las cotas del NM-79) y los ajusta con cuatro fotografías de referencia del NE-92 (unidades 520, 542 y otras en la Línea 3,
Línea 1 y andén) más lo que dicen las fuentes públicas. No lee ni modifica el NM-79 ni el NM-83A: escribe archivos nuevos.
Reutiliza las funciones de scripts/build-nm83a-taller315.py (ventanas, puertas y techo liso salen del mismo trabajo, porque en
las fotos son parecidas: ventanas casi cuadradas, puertas grises con ventana angosta).

Lo que cambia respecto al NM-79 (visible en las fotos):
  - Carrocería naranja lisa, sin franja lateral; techo gris oscuro (gris oxford) y motoventiladores en el mismo gris.
  - Frente: parabrisas oscuro casi de lado a lado, panel gris debajo con el número de coche y dos faros a cada lado (uno blanco y
    uno rojo), faldón naranja con una rejilla y la bandera de México, destino UNIVERSIDAD arriba del parabrisas. Sin travesaño ni
    enganche saliente.
  - Ventanas laterales casi cuadradas con marco oscuro y rejilla de ventilación debajo; hojas de puerta grises con ventana angosta;
    puerta de cabina cerrada, gris y con ventana angosta.
  - Interior: asientos azules, piso verde, paredes y cielo gris claro y friso gris oscuro (foto interior).
Lo que NO cambia (no hay fotografías): bogies, motores, equipo bajo caja, estructura de las paredes y el techo equipado.
No hay fotografía de las uniones entre coches ni del lado trasero de la cabina: el testero de atrás es el del NM-79.
Las cotas del frente salen de las fotos y del modelo del NM-79; son aproximadas, no un plano de fabricante.
(Fuentes escritas dicen piso azul; las fotos muestran verde, y se siguió la foto.)

Uso (desde MetroLab_CDMX):
    python3 scripts/build-ne92-taller321.py

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/NE92_cabina.glb.gz y NE92_intermedio.glb.gz
Requiere numpy y Pillow. No necesita Blender.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
En el GLB el eje vertical es Y y el ancho es -Z (conversión x, z, -y).
"""
import importlib.util
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_nm83a', Path(__file__).with_name('build-nm83a-taller315.py'))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

MODELS = B.MODELS
UNIDAD = '542'                                # número de coche rotulado en el frente (foto de la unidad 542)
BODY = B.BODY
OXFORD = [0.20, 0.21, 0.23, 1]                # techo gris oscuro; el taller lo oscurece, por eso no va más bajo
OXFORD_INTERIOR = [0.13, 0.14, 0.16, 1]
WALL = [0.66, 0.68, 0.69, 1]                  # paredes y cielo gris claro
SEAT_BLUE = [0.02, 0.09, 0.42, 1]
FLOOR_TINT = [0.45, 0.95, 0.66, 1]            # el piso trae una textura gris de grano fino; esto la vuelve verde
FRAME_DARK = [0.045, 0.05, 0.055, 1]          # marco oscuro de ventanas
PANEL_GRAY = [0.27, 0.28, 0.27, 1]            # panel frontal gris oscuro, mate


def rename_material(glb, old, new, color=None, **extra):
    material = glb.js['materials'][glb.material(old)]
    material['name'] = new
    pbr = material['pbrMetallicRoughness']
    if color is not None:
        pbr['baseColorFactor'] = color
    pbr.update(extra)


def recolor(glb):
    """Pintura, interior y friso del NE-92. Se llama después de B.retint (que deja listas las hojas de puerta grises)."""
    m = glb.js['materials']
    # La franja lateral del NM-79 queda del color de la carrocería: en las fotos el costado es naranja liso.
    stripe = m[glb.material('Franja verde limón')]
    stripe['name'] = 'Franja del color de la carrocería NE92'
    stripe['pbrMetallicRoughness']['baseColorFactor'] = BODY
    stripe['emissiveFactor'] = [0.10, 0.014, 0.003]
    rename_material(glb, 'Verde interior lima NM83A', 'Friso gris oscuro interior NE92', OXFORD_INTERIOR, metallicFactor=0.1, roughnessFactor=0.5)
    rename_material(glb, 'Asiento polimero verde moldeado157', 'Asiento polimero azul moldeado NE92', SEAT_BLUE)
    rename_material(glb, 'Piso gris grano fino L8 referencia141', 'Piso verde antideslizante NE92', FLOOR_TINT)
    for old, new in (('Panel interior marfil', 'Panel interior gris claro NE92'),
                     ('Panel interior marfil referencia39 PBR41', 'Panel interior gris claro referencia39 NE92'),
                     ('Panel testero marfil42', 'Panel testero gris claro NE92'),
                     ('Panel cielo marfil fotografias141', 'Panel cielo gris claro NE92'),
                     ('Chapa marfil luminaria141', 'Chapa gris claro luminaria NE92')):
        rename_material(glb, old, new, WALL)


def polish_roof(glb):
    """Mismo techo suavizado que el NM-83A, pero en gris oscuro (las fotos y las fuentes lo dan gris; el NM-83A lo lleva naranja)."""
    node = glb.node_named('roof__Pintura naranja exterior')
    matrix = B.local_matrix(glb.nodes[node])
    prim = glb.js['meshes'][glb.nodes[node]['mesh']]['primitives'][0]
    pos = glb.read(prim['attributes']['POSITION'])
    P = pos @ matrix[:3, :3].T + matrix[:3, 3]
    I = glb.read(prim['indices']).ravel().reshape(-1, 3).astype(np.int64)
    glb.remove_node(node)
    P, I = P[I.ravel()], np.arange(len(I) * 3).reshape(-1, 3)
    centers = P[I].mean(axis=1)
    for k, (a, b, c) in enumerate(I):
        n = np.cross(P[b] - P[a], P[c] - P[a])
        if np.dot(n, centers[k] - np.array([0.0, 2.4, 0.0])) < 0:
            I[k] = (a, c, b)
    N = B.smooth_normals(P, I)
    roof = glb.new_material({'name': 'Pintura gris oxford del techo NE92', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': OXFORD, 'metallicFactor': 0.1, 'roughnessFactor': 0.45}})
    glb.add_mesh_node('roof__Pintura gris oxford del techo NE92', 'roof', [(roof, P, N, None, I)])


def window_centers(glb):
    """Centros en X de las ventanas del NM-79 (se leen antes de que B.rebuild_windows reemplace el vidrio)."""
    centers = []
    gnode = glb.node_named('wallPos__Cristal azul gris transparente')
    node = glb.nodes[gnode]
    matrix = glb.world_matrix(gnode)
    prim = glb.js['meshes'][node['mesh']]['primitives'][0]
    pos = glb.read(prim['attributes']['POSITION'])
    idx = glb.read(prim['indices']).ravel().reshape(-1, 3)
    xs = (pos @ matrix[:3, :3].T + matrix[:3, 3])[:, 0][idx]
    lo, hi = xs.min(axis=1), xs.max(axis=1)
    cur = None
    for k in np.argsort(lo):
        if cur and lo[k] <= cur[1] + 0.05:
            cur[1] = max(cur[1], hi[k])
        else:
            if cur:
                centers.append((cur[0] + cur[1]) / 2)
            cur = [float(lo[k]), float(hi[k])]
    centers.append((cur[0] + cur[1]) / 2)
    return centers


def darken_window_frames(glb):
    """Marco oscuro de ventana (en las fotos es negro, no aluminio claro como en el NM-83A)."""
    for material in glb.js['materials']:
        if material.get('name') == 'Moldura lustrosa de ventana NM83A':
            material['name'] = 'Moldura oscura de ventana NM83A'
            material['pbrMetallicRoughness'].update({'baseColorFactor': FRAME_DARK, 'metallicFactor': 0.15, 'roughnessFactor': 0.42})


def png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    return buffer.getvalue()


def grille_png():
    image = Image.new('RGBA', (256, 64), (34, 34, 36, 255))
    draw = ImageDraw.Draw(image)
    for y in range(6, 60, 9):
        draw.rectangle((4, y, 251, y + 4), fill=(86, 86, 90, 255))
    draw.rectangle((0, 0, 255, 63), outline=(18, 18, 20, 255), width=3)
    return png_bytes(image)


def flag_png():
    image = Image.new('RGBA', (300, 170), (30, 30, 30, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((5, 5, 294, 164), fill=(245, 245, 240, 255))
    draw.rectangle((5, 5, 101, 164), fill=(0, 104, 71, 255))
    draw.rectangle((199, 5, 294, 164), fill=(206, 17, 38, 255))
    draw.ellipse((127, 58, 173, 112), fill=(139, 98, 52, 255))
    return png_bytes(image)


def add_side_grilles(glb, centers):
    """Rejilla de ventilación bajo cada ventana (se ve en las fotos, bajo la línea de ventanas)."""
    tex = glb.add_texture(grille_png(), 'Rejilla lateral NE92')
    material = glb.new_material({'name': 'Rejilla de ventilacion lateral NE92', 'doubleSided': False,
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.2, 'roughnessFactor': 0.55}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        for c in centers:
            P, N, I, normal = B.decal(side * 1.2645, c - 0.40, c + 0.40, 1.70, 1.97, 'y', side)
            UV = np.stack([np.array([0, 1, 1, 0], dtype=float), np.array([1, 1, 0, 0], dtype=float)], axis=1)
            parts.append((material, B.to_gl(P), B.to_gl(N), UV, B.face_normals_outward(P, I, normal)))
        glb.add_mesh_node(f'{family}__Rejillas laterales NM83A', family, parts)


def build_intermediate(src, dst):
    glb = B.GLB(src)
    B.clean_l8(glb)
    B.retint(glb)
    recolor(glb)
    polish_roof(glb)
    centers = window_centers(glb)
    B.rebuild_windows(glb)
    darken_window_frames(glb)
    add_side_grilles(glb, centers)
    B.narrow_door_windows(glb)
    B.recolor_door_frames(glb)
    finish(glb)
    return glb.save(dst)


def finish(glb):
    """Los nombres que heredan 'NM83A' de las funciones compartidas pasan a 'NE92' (nodos, mallas, materiales y texturas)."""
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                item['name'] = item['name'].replace('NM83A', 'NE92')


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

    # Ventanilla de la puerta de cabina del NM-79: la reemplaza la puerta cerrada de abajo.
    def ventanilla_vieja(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] > -7.80) & (blender[:, 0] < -7.05) & (np.abs(blender[:, 1]) > 1.15) & (blender[:, 2] > 2.30) & (blender[:, 2] < 3.20))
    for name in ('exterior__Goma y juntas', 'exterior__Cristal azul gris transparente'):
        glb.filter_triangles(glb.node_named(name), ventanilla_vieja)
    for side in ('wallPos', 'wallNeg'):  # la franja (ya del color del cuerpo) no debe asomar sobre la puerta de cabina
        glb.filter_triangles(glb.node_named(f'{side}__Franja verde limón'), lambda c: c[:, 0] < -7.095)

    B.retint(glb)
    recolor(glb)
    polish_roof(glb)
    centers = window_centers(glb)
    B.rebuild_windows(glb)
    darken_window_frames(glb)
    add_side_grilles(glb, centers)
    B.narrow_door_windows(glb)
    B.recolor_door_frames(glb)
    paint = glb.material('Pintura naranja exterior')
    door_gray = glb.material('Pintura gris de puerta NM83A')

    def solid(name, color, metal, rough, emissive=None, alpha=None):
        definition = {'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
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

    def decal_part(material, level, a0, a1, z0, z1, flip_u=True):
        P, N, I, n = B.decal(level, a0, a1, z0, z1, 'x', -1)
        u = np.array([0, 1, 1, 0], dtype=float)
        UV = np.stack([1 - u if flip_u else u, np.array([1, 1, 0, 0], dtype=float)], axis=1)
        return (material, B.to_gl(P), B.to_gl(N), UV, B.face_normals_outward(P, I, n))

    # --- Frente -----------------------------------------------------------------------------------------------
    # El NM-79 saca un travesaño y la cabeza del enganche 0.4 m delante de la fascia; en las fotos del NE-92 no sobresale nada.
    for name in ('exterior__Bastidor y equipos gris carbón', 'exterior__Acero inoxidable cepillado'):
        glb.filter_triangles(glb.node_named(name), lambda c: c[:, 0] < -8.43)
    # Marco de acero del parabrisas del NM-79 (queda tapado por el nuevo; se quita para que no asome).
    def marco(centers):
        bl = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        dentro = (bl[:, 1] > -0.97) & (bl[:, 1] < 0.51) & (bl[:, 2] > 2.08) & (bl[:, 2] < 3.33)
        return (bl[:, 0] < -8.38) & (bl[:, 2] > 1.93) & (bl[:, 2] < 3.5) & (np.abs(bl[:, 1]) < 1.2) & ~dentro
    glb.take_triangles(glb.node_named('exterior__Acero inoxidable cepillado'), marco)

    # Lo que dejó la caja de bandera: panel naranja liso.
    p, n, i = B.box(-8.51, -8.46, 0.58, 1.10, 1.96, 3.40)
    glb.add_mesh_node('exterior__Fascia lateral NE92', 'exterior', [(paint, B.to_gl(p), B.to_gl(n), None, i)])

    # Faldón naranja bajo el panel, con rejilla y bandera de México; debajo, un hueco oscuro.
    p, n, i = B.box(-8.53, -8.455, -1.14, 1.14, 0.80, 1.40)
    glb.add_mesh_node('exterior__Faldon naranja NE92', 'exterior', [(paint, B.to_gl(p), B.to_gl(n), None, i)])
    dark = solid('Hueco oscuro bajo el frente NE92', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.47, -8.42, -1.0, 1.0, 0.62, 0.80)
    glb.add_mesh_node('exterior__Hueco bajo el frente NE92', 'exterior', [(dark, B.to_gl(p), B.to_gl(n), None, i)])
    grille = textured(grille_png(), 'Rejilla del faldon NE92', opaque=True)
    flag = textured(flag_png(), 'Bandera de Mexico NE92', opaque=True)
    glb.add_mesh_node('exterior__Rejilla y bandera del frente NE92', 'exterior', [
        decal_part(grille, -8.5315, 0.30, 0.80, 0.98, 1.28), decal_part(flag, -8.5315, -0.56, -0.14, 1.03, 1.25)])

    # Panel gris debajo del parabrisas, con faros y número.
    gray = solid('Panel frontal gris NE92', PANEL_GRAY, 0.15, 0.55)
    p, n, i = B.box(-8.535, -8.50, -1.12, 1.12, 1.40, 2.06)
    glb.add_mesh_node('exterior__Panel frontal gris NE92', 'exterior', [(gray, B.to_gl(p), B.to_gl(n), None, i)])
    white_lamp = solid('Faro blanco NE92', [0.9, 0.93, 0.96, 1], 0.0, 0.15, emissive=[0.85, 0.87, 0.9])
    red_lamp = solid('Luz roja de cola NE92', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.45, 0.0, 0.0])
    ring = B.satin(glb, 'Aro lustroso de faro NE92', [0.55, 0.57, 0.6, 1], 0.5, 0.3)
    wp, wn, wi = B.merge([B.cylinder_x(-8.535, y, 1.66, 0.062, -8.556, -8.535) for y in (-0.93, 0.93)])
    rp, rn, ri = B.merge([B.cylinder_x(-8.535, y, 1.66, 0.046, -8.552, -8.535) for y in (-0.75, 0.75)])
    gp, gn, gi = B.merge([B.cylinder_x(-8.535, y, 1.66, 0.082, -8.545, -8.535) for y in (-0.93, 0.93, -0.75, 0.75)])
    glb.add_mesh_node('exterior__Faros NE92', 'exterior', [(white_lamp, B.to_gl(wp), B.to_gl(wn), None, wi), (red_lamp, B.to_gl(rp), B.to_gl(rn), None, ri),
                                                        (ring, B.to_gl(gp), B.to_gl(gn), B.const_uv(gp), gi)])
    white = (250, 250, 246, 255)
    number = textured(B.text_png(UNIDAD, white, 768, 410, 300, letter_spacing=0.04), 'Rotulo numero frente NE92', emissive=True, strength=0.45)
    glb.add_mesh_node('exterior__Numero del frente NE92', 'exterior', [decal_part(number, -8.5365, -0.66, -0.12, 1.50, 1.82)])

    # Parabrisas oscuro, de lado a lado (opaco por delante; no tapa la vista desde dentro de la cabina porque se ve solo por fuera).
    glass = solid('Parabrisas oscuro NE92', [0.010, 0.014, 0.018, 1], 0.35, 0.07)
    p, n, i = B.box(-8.522, -8.50, -1.06, 1.06, 2.08, 3.26)
    glb.add_mesh_node('exterior__Parabrisas oscuro NE92', 'exterior', [(glass, B.to_gl(p), B.to_gl(n), None, i)])
    # Destino de la Línea 3 en una placa verde amarillenta arriba del parabrisas.
    sign = textured(B.text_png('UNIVERSIDAD', (22, 42, 12, 255), 1280, 200, 128, background=(196, 224, 108, 255), letter_spacing=0.06),
                    'Destino Universidad NE92', emissive=True, strength=0.55)
    glb.add_mesh_node('exterior__Destino Universidad NE92', 'exterior', [decal_part(sign, -8.5255, -0.50, 0.50, 3.05, 3.22)])

    # --- Costados: puerta de cabina cerrada y gris, con ventana angosta (ambos lados) --------------------------
    door_x0, door_x1, door_z0, door_z1 = -7.77, -7.10, 1.20, 3.14
    win_x0, win_x1, win_z0, win_z1 = -7.58, -7.29, 1.98, 3.04
    frame_mat = B.satin(glb, 'Moldura lustrosa de cabina NM83A', [0.74, 0.76, 0.78, 1], 0.28, 0.24)
    tint = solid('Tinte oscuro de cabina NM83A', [0.030, 0.038, 0.044, 0.66], 0.25, 0.09, alpha=True)
    tint_def = glb.js['materials'][tint]
    tint_def['doubleSided'] = False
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
        nose = B.box(-8.50, door_x0, lo, hi, 1.20, 1.66)
        npp, npn, npi = B.merge([nose, B.box(-8.50, -8.20, lo, hi, 1.66, 3.30)])
        parts = [(door_gray, B.to_gl(pp), B.to_gl(pn), None, pi), (paint, B.to_gl(npp), B.to_gl(npn), None, npi),
                 (frame_mat, B.to_gl(fp), B.to_gl(fn), B.const_uv(fp), fi),
                 (tint, B.to_gl(gp), B.to_gl(gn), None, B.face_normals_outward(gp, gi, g_normal))]
        glb.add_mesh_node(f'{family}__Puerta de cabina NE92', family, parts)
    finish(glb)
    return glb.save(dst)


def main():
    MODELS.mkdir(exist_ok=True)
    a = build_cab(MODELS / 'NM79_cabina.glb.gz', MODELS / 'NE92_cabina.glb.gz')
    b = build_intermediate(MODELS / 'NM79_intermedio.glb.gz', MODELS / 'NE92_intermedio.glb.gz')
    for name in ('NE92_cabina', 'NE92_intermedio'):
        print(name, round((MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
