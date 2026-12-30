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
Revisión 322: laca única con textura y capa transparente, banda baja con suciedad, juntas del techo, frente con forma (piel
paramétrica con esquinas redondeadas y parabrisas inclinado), vidrio con limpiaparabrisas, faros con alojamiento, rejilla redonda
y bandera sobre el faldón, y rejillas de ventilador en el cielo. Requiere scipy (interpolación PCHIP del perfil del frente).
Revisión 323 (interiores): un arco cromado por pareja de respaldos en lugar de las barras del NM-79, azul de asiento más intenso,
piso verde más claro con rayas amarillas gastadas junto al pasillo, difusores de luz amarillentos, postes y barras de acero
inoxidable claro, rejillas circulares con lamas y emisión propia bajo el friso, y cajas del difusor en gris oscuro mate.
Revisión 324: piso con moteado fino claro y oscuro, suciedad junto a las paredes y bajo los asientos (calcomanía de 2368 x 380 px
en paleta de 64 colores para no engordar el GLB) y rejillas rectangulares de lamas entre las redondas del cielo.
Revisión 325 (cabina del conductor): se quita el pupitre recto del NM-79 y se construye uno curvo gris azulado con teclado, pantalla,
llave, interruptores y dos palancas; tablero azul con relojes, luces testigo y pantalla; paredes del frente y panel superior azules;
asiento del operador gris; el fondo del parabrisas ya no se ve desde la cabina (se mira a través del vidrio tintado).
Revisión 326 (detalles de la cabina): forro azul del interior de la puerta de cabina y de la pared hasta el coche de pasajeros, con
ventana de esquinas redondeadas y aro claro; hule negro acanalado en el piso de la cabina; tapizado perforado en el cojín y el respaldo
del asiento del operador. El nodo del hule no lleva "interior__Piso" en el nombre porque interior-clearance174.js usa ese nombre para
medir el piso al validar el ajuste de asientos.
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
import copy
import importlib.util
import io
import math
import re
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
OXFORD_INTERIOR = [0.19, 0.20, 0.22, 1]
WALL = [0.66, 0.68, 0.69, 1]                  # paredes y cielo gris claro
SEAT_BLUE = [0.03, 0.12, 0.52, 1]
FLOOR_TINT = [0.62, 1.00, 0.80, 1]            # el piso trae una textura gris de grano fino; esto la vuelve verde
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


# ---------------------------------------------------------------------------------------------------------------
# Revisión 322: pintura (laca brillante continua) y accesorios
# ---------------------------------------------------------------------------------------------------------------
LACA = [1.0, 0.21, 0.035, 1]                  # naranja bermellón; la textura de la laca lo oscurece un 3 %
DOOR_CENTERS = (-5.8, -1.8, 2.2, 6.2)         # centros de las puertas (hojas en centro ± 0.35 m, ver nodos Puerta_S*)
DOOR_HALF = 0.78                              # medio ancho del hueco de puerta con su marco


def tileable_noise(n, seed, sigma):
    """Ruido continuo que se repite sin costuras (filtro gaussiano en frecuencia)."""
    rng = np.random.default_rng(seed)
    spectrum = np.fft.fft2(rng.standard_normal((n, n)))
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    field = np.real(np.fft.ifft2(spectrum * np.exp(-(fx ** 2 + fy ** 2) * 2 * math.pi ** 2 * sigma ** 2)))
    return (field - field.mean()) / field.std()


def lacquer_png():
    """Textura casi blanca con moteado suave y granito fino: rompe la planitud de la laca sin dibujar paneles."""
    n = 256
    value = 0.965 + 0.016 * tileable_noise(n, 11, 22) + 0.007 * tileable_noise(n, 12, 1.1)
    gray = (np.clip(value, 0.0, 1.0) * 255).astype(np.uint8)
    return png_bytes(Image.fromarray(gray, 'L'))


def planar_uv(P, N, scale=0.6):
    """UV planares en metros (como hace el visor con las mallas sin UV): la pared de origen trae UV de caja, no sirven."""
    ax, ay, az = np.abs(N[:, 0]), np.abs(N[:, 1]), np.abs(N[:, 2])
    uv = np.where((ay >= ax) & (ay >= az))[0], np.where((ax > ay) & (ax >= az))[0], np.where((az > ax) & (az > ay))[0]
    out = np.zeros((len(P), 2))
    out[uv[0]] = P[uv[0]][:, [0, 2]]
    out[uv[1]] = P[uv[1]][:, [2, 1]]
    out[uv[2]] = P[uv[2]][:, [0, 1]]
    return (out * scale).astype(np.float32)


def flatten_primitive(glb, prim):
    """Pasa una malla a triángulos sueltos con normal de cara. La pared del NM-79 trae normales de bisel en los vértices de cada
    panel grande y el visor las interpola: cada panel sale con un tono distinto. Con normal de cara, todo el costado queda parejo."""
    P = glb.read(prim['attributes']['POSITION'])
    I = glb.read(prim['indices']).ravel().reshape(-1, 3) if 'indices' in prim else np.arange(len(P)).reshape(-1, 3)
    tri = P[I.ravel()].astype(float).reshape(-1, 3, 3)
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    prim['attributes'] = {'POSITION': glb.add_accessor(tri.reshape(-1, 3).astype(np.float32), 'VEC3', 34962),
                          'NORMAL': glb.add_accessor(np.repeat(fn, 3, axis=0).astype(np.float32), 'VEC3', 34962)}
    prim['indices'] = glb.add_accessor(np.arange(len(tri) * 3, dtype=np.uint32), 'SCALAR', 34963)


def apply_lacquer(glb):
    """Una sola laca brillante para toda la pintura naranja (paredes, franja baja, faldón, puerta de cabina).

    Antes eran dos materiales distintos (la franja llevaba emisivo) y el visor los clasificaba como 'pintura' por el nombre,
    lo que da un acabado mate y de tonos desiguales entre paneles. Este lleva una textura (por eso el visor respeta lo definido
    aquí) y se nombra sin palabras que el visor reconozca como pintura, para que conserve el barniz y la rugosidad bajos.
    Los nombres de los nodos que contenían 'Pintura naranja exterior' o 'Franja' se cambian por la misma razón: el visor también
    clasifica por el nombre de la malla."""
    js = glb.js
    old = {glb.material('Pintura naranja exterior'), glb.material('Franja del color de la carrocería NE92')}
    tex = glb.add_texture(lacquer_png(), 'Laca de carroceria NE92')
    js['samplers'][js['textures'][tex]['sampler']].update({'wrapS': 10497, 'wrapT': 10497})
    material = glb.new_material({
        'name': 'Laca bermellon de carroceria NE92', 'doubleSided': False,
        'pbrMetallicRoughness': {'baseColorFactor': LACA, 'baseColorTexture': {'index': tex}, 'metallicFactor': 0.14, 'roughnessFactor': 0.27},
        'emissiveFactor': [0.085, 0.016, 0.003],      # el taller oscurece los colores: un poco de emisivo mantiene el naranja vivo de las fotos
        'extensions': {'KHR_materials_clearcoat': {'clearcoatFactor': 0.9, 'clearcoatRoughnessFactor': 0.09}}})
    renames = (('Pintura naranja exterior', 'Laca bermellon carroceria NE92'), ('Franja verde limón', 'Banda baja de carroceria NE92'))
    for node in glb.nodes:
        if 'mesh' not in node:
            continue
        mesh = js['meshes'][node['mesh']]
        hit = False
        for prim in mesh['primitives']:
            if prim.get('material') in old:
                prim['material'] = material
                hit = True
                if re.match(r'wall(Pos|Neg)__(Pintura naranja exterior|Franja verde)', node.get('name', '')):
                    flatten_primitive(glb, prim)      # paneles lisos: sin normales de bisel que ensucien el tono
                P = glb.read(prim['attributes']['POSITION'])
                N = glb.read(prim['attributes']['NORMAL'])
                prim['attributes']['TEXCOORD_0'] = glb.add_accessor(planar_uv(P, N), 'VEC2', 34962)
        if hit:
            for old_name, new_name in renames:
                node['name'] = node.get('name', '').replace(old_name, new_name)
                mesh['name'] = mesh.get('name', '').replace(old_name, new_name)
    return material


def convex_prism(poly_yz, x0, x1):
    """Prisma de caras planas: polígono convexo en el plano (y, z) extruido entre x0 y x1 (marco de Blender)."""
    poly = np.array(poly_yz, dtype=float)
    center = np.array([(x0 + x1) / 2, poly[:, 0].mean(), poly[:, 1].mean()])
    faces = [[(x0, y, z) for y, z in poly], [(x1, y, z) for y, z in poly[::-1]]]
    for k in range(len(poly)):
        k2 = (k + 1) % len(poly)
        faces.append([(x0, *poly[k]), (x1, *poly[k]), (x1, *poly[k2]), (x0, *poly[k2])])
    P, N, I = [], [], []
    for quad in faces:
        q = np.array(quad, dtype=float)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= max(np.linalg.norm(n), 1e-12)
        if np.dot(n, q.mean(axis=0) - center) < 0:
            n = -n
        base = len(P)
        P += list(q)
        N += [n] * len(q)
        I += [(base, base + k, base + k + 1) for k in range(1, len(q) - 1)]
    P, N, I = np.array(P), np.array(N), np.array(I)
    for k, (a, b, c) in enumerate(I):
        if np.dot(np.cross(P[b] - P[a], P[c] - P[a]), N[a]) < 0:
            I[k] = (a, c, b)
    return P, N, I


def bar_yz(p0, p1, half_w, x0, x1):
    """Barra de ancho 2*half_w entre dos puntos (y, z) del plano frontal, con espesor entre x0 y x1."""
    d = np.array(p1, dtype=float) - np.array(p0, dtype=float)
    d /= np.linalg.norm(d)
    perp = np.array([-d[1], d[0]]) * half_w
    a, b = np.array(p0, dtype=float), np.array(p1, dtype=float)
    return convex_prism([a - perp, b - perp, b + perp, a + perp], x0, x1)


def door_gaps(x_lo, x_hi):
    """Tramos de pared (x) entre los huecos de puerta, recortados a [x_lo, x_hi]."""
    edges = [x_lo]
    spans = []
    for c in DOOR_CENTERS:
        lo, hi = c - DOOR_HALF, c + DOOR_HALF
        if hi < x_lo or lo > x_hi:
            continue
        spans.append((max(edges[-1], x_lo), min(lo, x_hi)))
        edges.append(hi)
    spans.append((max(edges[-1], x_lo), x_hi))
    return [(a, b) for a, b in spans if b - a > 0.12]


def dirt_png():
    """Suciedad baja: oscura abajo y transparente hacia arriba, con rayas verticales suaves."""
    h, w = 128, 128
    streak = tileable_noise(w, 21, 2.5)[0]
    v = np.linspace(1.0, 0.0, h)[:, None]                      # fila 0 = arriba del decal
    alpha = np.clip((1.0 - v) ** 2.2 * (0.80 + 0.35 * streak[None, :]), 0, 1) * 0.42
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 42, 30, 22
    rgba[..., 3] = (alpha * 255).astype(np.uint8)
    return png_bytes(Image.fromarray(rgba, 'RGBA'))


def label_png(text, color):
    return B.text_png(text, color, 512, 64, 48)


def add_lower_dirt(glb, label_text=None):
    """Suciedad leve al pie de las paredes (entre puertas) y el rótulo M.0xxx que se ve en las fotos del costado."""
    stripe = glb.node_named('wallPos__Banda baja de carroceria NE92')
    matrix = glb.world_matrix(stripe)
    prim = glb.js['meshes'][glb.nodes[stripe]['mesh']]['primitives'][0]
    W = glb.read(prim['attributes']['POSITION']) @ matrix[:3, :3].T + matrix[:3, 3]
    z_bottom, x_lo, x_hi = float(W[:, 1].min()), float(W[:, 0].min()), float(W[:, 0].max())
    tex = glb.add_texture(dirt_png(), 'Suciedad baja de carroceria NE92')
    dirt = glb.new_material({'name': 'Suciedad leve de carroceria NE92', 'doubleSided': False, 'alphaMode': 'BLEND',
                             'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.9}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        for a, b in door_gaps(max(x_lo, -7.05), x_hi - 0.02):
            P, N, I, n = B.decal(side * 1.2648, a, b, z_bottom, z_bottom + 0.36, 'y', side)
            UV = np.stack([np.array([0, 1, 1, 0], dtype=float), np.array([1, 1, 0, 0], dtype=float)], axis=1)
            parts.append((dirt, B.to_gl(P), B.to_gl(N), UV, B.face_normals_outward(P, I, n)))
        glb.add_mesh_node(f'{family}__Suciedad leve NE92', family, parts)
    if label_text:    # solo el coche con cabina: va entre la puerta de cabina y la primera puerta de pasajeros
        text_tex = glb.add_texture(label_png(label_text, (96, 34, 18, 255)), 'Rotulo lateral NE92')
        label = glb.new_material({'name': 'Rotulo lateral de unidad NE92', 'doubleSided': False, 'alphaMode': 'BLEND',
                                  'pbrMetallicRoughness': {'baseColorTexture': {'index': text_tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.6}})
        for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
            P, N, I, n = B.decal(side * 1.2652, -6.98, -6.60, 1.27, 1.34, 'y', side)
            u = np.array([1, 0, 0, 1], dtype=float) if side > 0 else np.array([0, 1, 1, 0], dtype=float)   # el texto se lee de izquierda a derecha visto desde fuera
            UV = np.stack([u, np.array([1, 1, 0, 0], dtype=float)], axis=1)
            glb.add_mesh_node(f'{family}__Rotulo lateral NE92', family, [(label, B.to_gl(P), B.to_gl(N), UV, B.face_normals_outward(P, I, n))])


def fan_grille_png():
    size = 256
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    c = size // 2
    draw.ellipse((6, 6, size - 6, size - 6), fill=(62, 64, 68, 255), outline=(176, 178, 182, 255), width=7)
    for r in range(106, 10, -11):
        draw.ellipse((c - r, c - r, c + r, c + r), outline=(132, 134, 139, 255), width=4)
    draw.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(210, 212, 216, 255))
    return png_bytes(image)


def louver_vent_png():
    """Rejilla rectangular de lamas horizontales en un recuadro gris oscuro: las rejillas chicas que se ven en el cielo de la foto."""
    w, h = 256, 144
    image = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((3, 3, w - 4, h - 4), radius=8, fill=(58, 60, 64, 255), outline=(170, 172, 177, 255), width=6)
    for y in range(20, h - 14, 12):
        draw.rectangle((16, y, w - 17, y + 6), fill=(122, 124, 130, 255))
        draw.rectangle((16, y + 6, w - 17, y + 8), fill=(30, 31, 34, 255))
    return png_bytes(image)


def interior_touches(glb):
    """Cielo más claro y rejillas circulares de ventilación, como en la foto del interior del NE-92."""
    ceiling = glb.js['materials'][glb.material('Panel cielo gris claro NE92')]
    glb.js['materials'][glb.material('Friso gris oscuro interior NE92')]['emissiveFactor'] = [0.11, 0.115, 0.125]    # el friso del cielo, si no, queda negro
    ceiling['emissiveFactor'] = [0.30, 0.31, 0.32]    # en el taller no hay luminarias que lo alumbren: en las fotos se ve gris claro
    tex = glb.add_texture(fan_grille_png(), 'Rejilla circular de ventilacion NE92')
    material = glb.new_material({'name': 'Rejilla circular de ventilacion NE92', 'doubleSided': False, 'alphaMode': 'BLEND',
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.2, 'roughnessFactor': 0.5},
                                 'emissiveTexture': {'index': tex}, 'emissiveFactor': [0.55, 0.55, 0.55]})   # el cielo no recibe luz en el taller: sin emisivo se ve negro
    parts = []
    for cx in (-3.8, 0.2, 4.2):   # centro de cada difusor del cielo; el friso oscuro baja hasta z = 3.19 y las rejillas van justo debajo
        r, z = 0.29, 3.185
        P = np.array([(cx - r, -r, z), (cx + r, -r, z), (cx + r, r, z), (cx - r, r, z)], dtype=float)
        UV = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)
        n = np.array([0, 0, -1.0])
        parts.append((material, B.to_gl(P), B.to_gl(np.tile(n, (4, 1))), UV, B.face_normals_outward(P, np.array([(0, 1, 2), (0, 2, 3)]), n)))
    glb.add_mesh_node('interior__Rejillas circulares de ventilacion NE92', 'interior', parts)
    # Rejillas rectangulares de lamas entre las redondas (la foto muestra varias a lo largo del cielo).
    vtex = glb.add_texture(louver_vent_png(), 'Rejilla rectangular de ventilacion NE92')
    vent = glb.new_material({'name': 'Rejilla rectangular de ventilacion NE92', 'doubleSided': False, 'alphaMode': 'BLEND',
                             'pbrMetallicRoughness': {'baseColorTexture': {'index': vtex}, 'metallicFactor': 0.2, 'roughnessFactor': 0.5},
                             'emissiveTexture': {'index': vtex}, 'emissiveFactor': [0.45, 0.45, 0.45]})
    vparts = []
    for cx in (-1.8, 2.2):
        hx, hy, z = 0.32, 0.18, 3.255
        P = np.array([(cx - hx, -hy, z), (cx + hx, -hy, z), (cx + hx, hy, z), (cx - hx, hy, z)], dtype=float)
        UV = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)
        n = np.array([0, 0, -1.0])
        vparts.append((vent, B.to_gl(P), B.to_gl(np.tile(n, (4, 1))), UV, B.face_normals_outward(P, np.array([(0, 1, 2), (0, 2, 3)]), n)))
    glb.add_mesh_node('interior__Rejillas rectangulares de ventilacion NE92', 'interior', vparts)


# ---------------------------------------------------------------------------------------------------------------
# Revisión 323: interiores (arcos cromados en los respaldos, marcas del piso, luces cálidas, rejillas redondas, pasamanos claros)
# ---------------------------------------------------------------------------------------------------------------
FLOOR_TOP = 1.2535      # el piso llega a z = 1.25; las marcas van 3.5 mm arriba


def tube(points, radius, segments=10):
    """Tubo de sección circular a lo largo de una polilínea (marco de Blender). Devuelve (P, N, I) con normales suaves hacia afuera."""
    pts = np.asarray(points, dtype=float)
    tang = np.gradient(pts, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-12)
    ref = np.array([1.0, 0.0, 0.0]) if abs(tang[0][0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(tang[0], ref)
    u /= np.linalg.norm(u)
    P, N = [], []
    for c, t in zip(pts, tang):
        u = u - np.dot(u, t) * t
        u /= np.linalg.norm(u)
        v = np.cross(t, u)
        for a in np.linspace(0, 2 * math.pi, segments, endpoint=False):
            d = math.cos(a) * u + math.sin(a) * v
            P.append(c + radius * d)
            N.append(d)
    I = []
    for k in range(len(pts) - 1):
        for j in range(segments):
            a, b = k * segments + j, k * segments + (j + 1) % segments
            c, d = (k + 1) * segments + (j + 1) % segments, (k + 1) * segments + j
            I += [(a, b, c), (a, c, d)]
    P, N, I = np.array(P), np.array(N), np.array(I)
    for k, (a, b, c) in enumerate(I):                      # orientación hacia afuera del tubo
        if np.dot(np.cross(P[b] - P[a], P[c] - P[a]), N[a] + N[b] + N[c]) < 0:
            I[k] = (a, c, b)
    return P, N, I


def seat_backs(glb):
    """Respaldos de los asientos: una entrada por carcasa, con la posición del borde alto del respaldo (marco de Blender)."""
    found = []
    for i, node in enumerate(glb.nodes):
        if node.get('name') != 'Carcasa inyectada continua157' or 'mesh' not in node:
            continue
        W = glb.world_matrix(i)
        prim = glb.js['meshes'][node['mesh']]['primitives'][0]
        pos = glb.read(prim['attributes']['POSITION']).astype(float)
        w = pos @ W[:3, :3].T + W[:3, 3]
        b = np.stack([w[:, 0], -w[:, 2], w[:, 1]], axis=1)
        top = b[:, 2] >= b[:, 2].max() - 0.03
        centre = (b.min(axis=0) + b.max(axis=0)) / 2
        offset = b[top].mean(axis=0) - centre
        along_x = abs(offset[0]) >= abs(offset[1])      # respaldo en un extremo en X (asientos transversales) o en Y (a lo largo de la pared)
        a_back, a_span = (0, 1) if along_x else (1, 0)
        found.append({'axis': 'x' if along_x else 'y', 'ztop': float(b[:, 2].max()), 'back': float(b[top][:, a_back].mean()),
                      'lo': float(b[:, a_span].min()), 'hi': float(b[:, a_span].max()), 'cross': float(centre[a_span])})
    return found


def seat_arches(glb):
    """Arco cromado sobre cada respaldo (o par de respaldos), como en la foto del interior: tubo en U invertida de unos 12 cm."""
    groups = {}
    for seat in seat_backs(glb):
        key = (seat['axis'], round(seat['back'], 1), seat['cross'] > 0 if seat['axis'] == 'x' else round(seat['cross'], 1))
        g = groups.setdefault(key, dict(seat))
        g['lo'], g['hi'] = min(g['lo'], seat['lo']), max(g['hi'], seat['hi'])
    chrome = B.satin(glb, 'Arco cromado de respaldo NE92', [0.86, 0.88, 0.90, 1], 0.45, 0.22)
    parts = []
    for g in groups.values():
        span = g['hi'] - g['lo']
        half, mid = min(0.30, span * 0.34), (g['lo'] + g['hi']) / 2
        z0 = g['ztop'] - 0.045
        curve = []
        for t in np.linspace(math.pi, 0.0, 26):
            along, z = mid + half * math.cos(t), z0 + 0.125 * math.sin(t)
            curve.append((g['back'], along, z) if g['axis'] == 'x' else (along, g['back'], z))
        P, N, I = tube(curve, 0.0125)
        parts.append((chrome, B.to_gl(P), B.to_gl(N), None, I))
    if parts:
        glb.add_mesh_node('interior__Arcos cromados de respaldo NE92', 'interior', parts)
    return len(parts)


FLOOR_HALF = 1.19      # semiancho cubierto por la calcomanía del piso (m)


def floor_marks_png():
    """Piso del NE-92 según la foto interior: moteado fino claro y oscuro, suciedad junto a las paredes y bajo los asientos,
    desgaste claro al centro y dos marcas amarillas gastadas a los lados del pasillo.
    El eje horizontal cubre x de -7.4 a 7.4 y el vertical y de -FLOOR_HALF a FLOOR_HALF (160 px por metro)."""
    w, h = 2368, 380
    rng = np.random.default_rng(92)
    ys = np.linspace(-FLOOR_HALF, FLOOR_HALF, h)[:, None]
    along = np.interp(np.linspace(0, 511, w), np.arange(512), tileable_noise(512, 31, 18)[0])[None, :]       # desgaste a lo largo del coche
    grain = np.interp(np.linspace(0, 511, w), np.arange(512), tileable_noise(512, 33, 1.0)[3])[None, :]
    layers = []                                                                                              # (color RGB, alfa) de abajo hacia arriba

    # Suciedad: más oscura hacia las paredes y bajo los asientos, con manchas irregulares.
    edge = np.clip((np.abs(ys) - 0.50) / 0.65, 0.0, 1.0) ** 1.2
    patch = np.clip(0.55 + 0.45 * along + 0.30 * rng.standard_normal((h, 1)) * 0.0, 0.0, 1.0)
    blotch = np.array(Image.fromarray((rng.random((h // 8, w // 8)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.0
    layers.append((np.array([24, 32, 28], dtype=float), np.clip(edge * (0.16 + 0.22 * patch) * (0.6 + 0.8 * blotch), 0.0, 0.5)))

    # Moteado: puntos de 1 a 2 px, claros y oscuros, en todo el piso.
    for colour, density, strength in (((178, 214, 176), 0.050, 0.34), ((20, 54, 40), 0.060, 0.36), ((206, 198, 96), 0.008, 0.40)):
        dots = (rng.random((h, w)) < density).astype(float)
        dots = np.maximum(dots, np.roll(dots, 1, axis=1) * (rng.random((h, w)) < 0.5))
        layers.append((np.array(colour, dtype=float), dots * strength * (0.6 + 0.4 * rng.random((h, w)))))

    # Desgaste claro al centro del pasillo.
    centre = np.clip(1.0 - np.abs(ys) / 0.20, 0.0, 1.0) ** 1.5 * np.clip(0.35 + 0.25 * along, 0.0, 1.0) * 0.20
    layers.append((np.array([196, 214, 168], dtype=float), centre + 0.0 * along))

    # Marcas amarillas gastadas, de 5 cm, a ambos lados del pasillo.
    stripes = np.zeros((h, w))
    for side in (-1, 1):
        band = np.clip(1.0 - (np.abs(ys - side * 0.30) - 0.026) / 0.008, 0.0, 1.0)
        stripes = stripes + band * np.clip(0.55 + 0.45 * along + 0.25 * grain, 0.0, 1.0) * 0.78
    layers.append((np.array([214, 196, 74], dtype=float), np.clip(stripes, 0.0, 1.0)))

    rgb = np.zeros((h, w, 3))
    alpha = np.zeros((h, w))
    for colour, a in layers:
        a = np.broadcast_to(a, (h, w))
        rgb = rgb + colour[None, None, :] * (a * (1.0 - alpha))[..., None]
        alpha = alpha + a * (1.0 - alpha)
    straight = np.where(alpha[..., None] > 1e-4, rgb / np.maximum(alpha[..., None], 1e-4), 0.0)
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(straight, 0, 255).astype(np.uint8)
    rgba[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    # Paleta de 64 colores con transparencia: el moteado en RGBA pleno pesaba 1.1 MB por GLB y así pesa unos 170 KB.
    indexed = Image.fromarray(rgba, 'RGBA').quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    buffer = io.BytesIO()
    indexed.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


def interior_detail(glb):
    """Interior del NE-92 más cercano a la foto: arcos en los respaldos, marcas del piso, luces cálidas y pasamanos de acero inoxidable claro (en el visor el acero de origen se ve casi negro)."""
    js = glb.js
    # 1. Las barras horizontales sobre los respaldos (NM-79) se sustituyen por los arcos cromados.
    for i, node in enumerate(list(glb.nodes)):
        if node.get('name', '').startswith('Barra respaldo'):
            glb.remove_node(i)
    seat_arches(glb)
    # 2. Pasamanos y barras: acero inoxidable satinado, más claro.
    rails = B.satin(glb, 'Tubo lustroso de pasillo NE92', [0.80, 0.82, 0.84, 1], 0.26, 0.30)
    old = glb.material('Pasamanos acero referencia39 PBR41')
    for node in glb.nodes:
        if 'mesh' in node:
            for prim in js['meshes'][node['mesh']]['primitives']:
                if prim.get('material') == old:
                    prim['material'] = rails
    # 3. Luces: tubos fluorescentes amarillentos.
    diffuser = js['materials'][glb.material('Difusor opalino estriado141')]
    diffuser['pbrMetallicRoughness']['baseColorFactor'] = [0.86, 0.82, 0.58, 1]
    diffuser['emissiveFactor'] = [0.80, 0.72, 0.40]
    # 3b. Panel del difusor del cielo: de marrón casi negro a gris oscuro (en la foto es un recuadro gris oscuro alrededor de la rejilla).
    rename_material(glb, 'Pintura marron difusor140', 'Panel gris oscuro de difusor NE92', [0.30, 0.31, 0.33, 1], metallicFactor=0.10, roughnessFactor=0.50)
    js['materials'][glb.material('Panel gris oscuro de difusor NE92')]['emissiveFactor'] = [0.12, 0.125, 0.135]
    # 3c. Las cajas negras del difusor (caucho y rejilla de ventilación de origen) pasan a gris oscuro mate, como el recuadro de la foto.
    box = B.satin(glb, 'Caja gris de difusor NE92', [0.24, 0.25, 0.27, 1], 0.10, 0.60)
    js['materials'][box]['emissiveFactor'] = [0.10, 0.105, 0.115]
    dark = {glb.material('Ventilacion interior referencia39')}
    for node in glb.nodes:
        if 'mesh' not in node:
            continue
        for prim in js['meshes'][node['mesh']]['primitives']:
            if prim.get('material') in dark or (node.get('name', '').startswith('Difusor_L8_referencia140') and prim.get('material') == glb.material('Caucho junta y cajeados140')):
                prim['material'] = box
    # 4. Marcas del piso.
    mark_tex = glb.add_texture(floor_marks_png(), 'Marcas del piso NE92')
    mark = glb.new_material({'name': 'Marcas amarillas de piso NE92', 'doubleSided': False, 'alphaMode': 'BLEND',
                             'pbrMetallicRoughness': {'baseColorTexture': {'index': mark_tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.85}})
    x0, x1, hw = -7.4, 7.4, FLOOR_HALF
    P = np.array([(x0, -hw, FLOOR_TOP), (x1, -hw, FLOOR_TOP), (x1, hw, FLOOR_TOP), (x0, hw, FLOOR_TOP)], dtype=float)
    UV = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)
    n = np.array([0.0, 0.0, 1.0])
    glb.add_mesh_node('interior__Marcas del piso NE92', 'interior',
                      [(mark, B.to_gl(P), B.to_gl(np.tile(n, (4, 1))), UV, B.face_normals_outward(P, np.array([(0, 1, 2), (0, 2, 3)]), n))])


def roof_seams(glb):
    """Juntas transversales finas en el techo (las fotos muestran el techo en tramos), siguiendo la curvatura."""
    node = glb.node_named('roof__Pintura gris oxford del techo NE92')
    prim = glb.js['meshes'][glb.nodes[node]['mesh']]['primitives'][0]
    P = glb.read(prim['attributes']['POSITION']).astype(float)
    N = glb.read(prim['attributes']['NORMAL']).astype(float)
    I = glb.read(prim['indices']).ravel().reshape(-1, 3) if 'indices' in prim else np.arange(len(P)).reshape(-1, 3)
    mat = glb.new_material({'name': 'Junta de techo NE92', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [0.06, 0.065, 0.07, 1], 'metallicFactor': 0.1, 'roughnessFactor': 0.6}})
    out_p, out_n, out_i = [], [], []
    for x0 in (-6.4, -4.2, -2.1, 0.0, 2.1, 4.2, 6.4):
        pts = []
        for tri in I:
            a, b, c = P[tri]
            xs = np.array([a[0], b[0], c[0]])
            if xs.min() > x0 or xs.max() < x0 or (a[1] + b[1] + c[1]) / 3 < 3.0:
                continue
            nrm = np.cross(b - a, c - a)
            if nrm[1] <= 0:
                continue
            for p, q in ((a, b), (b, c), (c, a)):
                if (p[0] - x0) * (q[0] - x0) < 0:
                    t = (x0 - p[0]) / (q[0] - p[0])
                    pts.append(p + t * (q - p))
        if len(pts) < 8:
            continue
        pts = np.array(pts)
        pts = pts[np.argsort(pts[:, 2])]
        keep = [pts[0]]
        for p in pts[1:]:
            if abs(p[2] - keep[-1][2]) > 0.02:
                keep.append(p)
        line = np.array(keep)
        tangent = np.gradient(line[:, [1, 2]], axis=0)
        tangent /= np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
        normal = np.stack([np.zeros(len(line)), tangent[:, 1] * -1.0, tangent[:, 0]], axis=1)
        normal[normal[:, 1] < 0] *= -1
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
        base = len(out_p)
        for k, (p, n) in enumerate(zip(line, normal)):
            for dx in (-0.007, 0.007):
                out_p.append(p + n * 0.004 + np.array([dx, 0, 0]))
                out_n.append(n)
        for k in range(len(line) - 1):
            i0 = base + 2 * k
            out_i += [(i0, i0 + 1, i0 + 3), (i0, i0 + 3, i0 + 2)]
    if out_p:
        P2, N2, I2 = np.array(out_p), np.array(out_n), np.array(out_i)
        for k, (a, b, c) in enumerate(I2):
            if np.dot(np.cross(P2[b] - P2[a], P2[c] - P2[a]), N2[a]) < 0:
                I2[k] = (a, c, b)
        glb.add_mesh_node('roof__Juntas del techo NE92', 'roof', [(mat, P2, N2, None, I2)])


# ---------------------------------------------------------------------------------------------------------------
# Revisión 322: frente con forma (esquinas redondeadas, parabrisas inclinado, faldón que se esconde, visera)
# ---------------------------------------------------------------------------------------------------------------
class Nose:
    """Piel del frente como superficie paramétrica en el marco de Blender (X largo, frente en -X; Y ancho; Z arriba).

    Perfil lateral (x del centro del frente según la altura): faldón que se recoge hacia abajo, panel casi vertical, parabrisas
    inclinado unos 7° hacia atrás y visera que se curva hasta el techo. En planta el frente es una 'D': cara ligeramente abombada y
    esquinas con radio de 0.40 m que enlazan con los costados. Las cotas se tomaron de las fotos (frente 3/4 de las unidades 520 y
    542) y son aproximadas."""
    W_BODY = 1.2625
    X_JOIN = -7.77            # borde delantero de la puerta de cabina: ahí empieza la pared plana
    X_ROOF = -8.19            # el techo empieza en x = -8.18
    # (z - z_bottom, x) en el tramo bajo; (z, x) absolutos de 1.40 hacia arriba
    LOW = [(0.0, -8.28), (0.04, -8.39), (0.10, -8.47), (0.17, -8.52)]
    CONTROL = [(1.40, -8.535), (2.06, -8.525), (2.08, -8.523),
               (3.26, -8.37), (3.41, -8.355), (3.47, -8.34), (3.55, -8.28), (3.63, -8.22), (3.69, -8.19), (3.72, -8.18)]

    def __init__(self, z_bottom):
        from scipy.interpolate import PchipInterpolator
        control = [(z_bottom + dz, x) for dz, x in self.LOW if z_bottom + dz < 1.36] + [(z, x) for z, x in self.CONTROL]
        control.sort()
        cz = np.array([c[0] for c in control])
        cx = np.array([c[1] for c in control])
        # PCHIP: monótona entre puntos y sin los rizos que da Catmull-Rom cuando los puntos están muy desiguales (2.06/2.08)
        spline = PchipInterpolator(cz, cx)
        rows = []
        for z0, z1 in zip(cz[:-1], cz[1:]):
            steps = max(1, int(math.ceil((z1 - z0) / 0.06)))
            rows += list(np.linspace(z0, z1, steps, endpoint=False))
        rows.append(cz[-1])
        self.zs = np.array(rows)
        self.xs = spline(self.zs)
        self.z_bottom = z_bottom

    def xf(self, z):
        return float(np.interp(z, self.zs, self.xs))

    def width(self, z):
        arch = 1.24 * math.sqrt(max((3.72 - z) / 0.25, 0.0))
        return max(min(self.W_BODY, arch), 0.01)

    def x_join(self, z):
        return self.X_JOIN if z <= 3.412 else self.X_ROOF

    def radius(self, z):
        w = self.width(z)
        return max(0.02, min(0.40, 0.85 * w, self.x_join(z) - self.xf(z)))

    def bow(self, z):
        return 0.06 * min(1.0, self.width(z) / self.W_BODY)

    def x_at(self, y, z):
        """x de la superficie en el punto (y, z) del frente (válido en la cara y en las esquinas)."""
        w, rc, xf = self.width(z), self.radius(z), self.xf(z)
        flat = max(w - rc, 1e-6)
        ay = abs(y)
        if ay <= flat:
            return xf - self.bow(z) * (1 - (ay / flat) ** 2)
        phi = math.asin(min((ay - flat) / rc, 1.0))
        return xf + rc * (1 - math.cos(phi))

    def point(self, y, z, off=0.0):
        """Punto de la superficie, desplazado `off` hacia afuera según la normal."""
        base = np.array([self.x_at(y, z), y, z])
        if off == 0.0:
            return base
        d = 1e-3
        dy = np.array([self.x_at(y + d, z) - self.x_at(y - d, z), 2 * d, 0.0])
        dz = np.array([self.x_at(y, z + d) - self.x_at(y, z - d), 0.0, 2 * d])
        n = np.cross(dy, dz)
        n /= max(np.linalg.norm(n), 1e-12)
        if n[0] > 0:
            n = -n
        return base + n * off

    def plan_curve(self, z):
        w, rc, xf = self.width(z), self.radius(z), self.xf(z)
        flat, cx, xj = max(w - rc, 1e-6), xf + rc, self.x_join(z)
        left = [(xj + (cx - xj) * k / 2, w) for k in range(3)]
        arc = [(cx - rc * math.cos(math.radians(a)), flat + rc * math.sin(math.radians(a))) for a in np.linspace(90, 0, 10)[1:]]
        ys = np.linspace(flat, -flat, 11)[1:-1]
        face = [(xf - self.bow(z) * (1 - (y / flat) ** 2), y) for y in ys]
        arc_r = [(x, -y) for x, y in reversed(arc)]
        right = [(x, -w) for x, _ in reversed(left)]
        return left + arc + face + arc_r + right

    def skin(self):
        """Malla de la piel completa (P, N, I) en el marco de Blender, con normales suaves y orientadas hacia afuera."""
        zs = sorted(set(np.round(self.zs, 4)))
        zs = [z for z in zs if z >= self.z_bottom - 1e-9]
        rows = [self.plan_curve(min(z, 3.7195)) for z in zs]
        n = len(rows[0])
        P = np.array([[(x, y, z) for x, y in row] for z, row in zip(zs, rows)], dtype=float).reshape(-1, 3)
        I = []
        for i in range(len(zs) - 1):
            for j in range(n - 1):
                a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
                I += [(a, b, c), (a, c, d)]
        I = np.array(I)
        tri = P[I.ravel()]
        idx = np.arange(len(tri)).reshape(-1, 3)
        # orientación: hacia afuera respecto del eje interior del coche
        for k, (a, b, c) in enumerate(idx):
            nrm = np.cross(tri[b] - tri[a], tri[c] - tri[a])
            if np.linalg.norm(nrm) < 1e-14:
                continue
            ref = np.array([-7.0, 0.0, float(np.clip(tri[[a, b, c]][:, 2].mean(), 1.0, 3.3))])
            if np.dot(nrm, tri[[a, b, c]].mean(axis=0) - ref) < 0:
                idx[k] = (a, c, b)
        keep = [k for k, (a, b, c) in enumerate(idx) if np.linalg.norm(np.cross(tri[b] - tri[a], tri[c] - tri[a])) > 1e-12]
        idx = idx[keep]
        N = B.smooth_normals(tri, idx, 50.0)
        return tri, N, idx

    def patch(self, y0, y1, z0, z1, off, ny=14, nz=6, flip_u=True):
        """Parche sobre la piel: rectángulo (y0..y1, z0..z1) que sigue la curvatura, `off` m por fuera. UV con u hacia -Y (como se lee desde fuera).
        Las filas incluyen las alturas de la piel, para que el parche siga sus mismos tramos rectos y no se hunda en las curvas."""
        ys = np.linspace(y0, y1, max(ny, int(math.ceil(abs(y1 - y0) / 0.06)) + 1))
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
        tri_n = np.array([np.cross(P[b] - P[a], P[c] - P[a]) for a, b, c in I])
        for k, (a, b, c) in enumerate(I):
            if tri_n[k][0] > 0:
                I[k] = (a, c, b)
        N = B.smooth_normals(P[I.ravel()], np.arange(len(I) * 3).reshape(-1, 3), 60.0)
        P2, UV2 = P[I.ravel()], UV[I.ravel()]
        return P2, N, np.arange(len(I) * 3).reshape(-1, 3), UV2

    def ribbon(self, pts_yz, half_w, off):
        """Cinta de ancho 2*half_w sobre la piel a lo largo de una polilínea (y, z). Devuelve (P, N, I)."""
        pts = np.array(pts_yz, dtype=float)
        dense = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            steps = max(1, int(math.ceil(np.linalg.norm(b - a) / 0.05)))
            dense += [a + (b - a) * k / steps for k in range(1, steps + 1)]
        pts = np.array(dense)
        tang = np.gradient(pts, axis=0)
        tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-9)
        perp = np.stack([-tang[:, 1], tang[:, 0]], axis=1) * half_w
        P, I = [], []
        for k, (p, q) in enumerate(zip(pts, perp)):
            P += [self.point(*(p + q), off), self.point(*(p - q), off)]
            if k:
                i0 = 2 * (k - 1)
                I += [(i0, i0 + 1, i0 + 3), (i0, i0 + 3, i0 + 2)]
        P, I = np.array(P), np.array(I)
        for k, (a, b, c) in enumerate(I):
            if np.cross(P[b] - P[a], P[c] - P[a])[0] > 0:
                I[k] = (a, c, b)
        N = B.smooth_normals(P[I.ravel()], np.arange(len(I) * 3).reshape(-1, 3), 60.0)
        return P[I.ravel()], N, np.arange(len(I) * 3).reshape(-1, 3)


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
    apply_lacquer(glb)
    add_lower_dirt(glb)
    roof_seams(glb)
    interior_touches(glb)
    interior_detail(glb)
    finish(glb)
    return glb.save(dst)


def finish(glb):
    """Los nombres que heredan 'NM83A' de las funciones compartidas pasan a 'NE92' (nodos, mallas, materiales y texturas)."""
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                item['name'] = item['name'].replace('NM83A', 'NE92')


# ---------------------------------------------------------------------------------------------------------------
# Revisión 325: cabina del conductor según la foto de la cabina del NE-92 (pupitre curvo gris azulado con palancas,
# tablero azul con relojes y luces testigo, paredes azules y asiento gris). Reemplaza el pupitre recto del NM-79.
# ---------------------------------------------------------------------------------------------------------------
DESK_X0 = -7.50          # borde delantero del pupitre, pegado al tablero
DESK_Y = 1.12            # semiancho del pupitre
DASH_Y = 1.17            # semiancho del tablero (de pared a pared)
DASH_Z0, DASH_Z1 = 2.20, 2.72
NM79_PUPITRE = ('Chapa inclinada pupitre', 'Faldon pupitre', 'Panel instrumentos', 'Instrumento cabina', 'Marco indicador', 'Marca escala',
                'Aguja indicador', 'Rotulo INDICADOR', 'Tornillo bisel', 'Pulsador', 'Bisel pulsador', 'Placa manipulador', 'Palanca de mando',
                'Empunadura', 'Radio e interfonia', 'Cable radio', 'Tapa registro pupitre', 'Fijacion tapa')


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def desk_back(y):
    """Borde trasero del pupitre: recto frente al conductor y con alas que lo abrazan."""
    return -6.62 + 0.32 * _smooth((np.abs(y) - 0.40) / 0.55)


def desk_top_z(x):
    """Cubierta inclinada hacia el conductor: 2.30 m al frente y 2.10 m en la punta de las alas."""
    return 2.30 - 0.20 * np.clip((x - DESK_X0) / 1.2, 0.0, None) ** 1.5


def desk_top_nz(x):
    t = np.clip((x - DESK_X0) / 1.2, 1e-6, None)
    return -0.25 * np.sqrt(t)          # dz/dx


def grid_mesh(P, N, UV=None):
    """Malla de cuadrícula (R x C) con los triángulos orientados según las normales de los vértices."""
    R, C = P.shape[:2]
    idx = np.arange(R * C).reshape(R, C)
    flat_p, flat_n = P.reshape(-1, 3), N.reshape(-1, 3)
    tris = []
    for i in range(R - 1):
        for j in range(C - 1):
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            for tri in ((a, b, c), (a, c, d)):
                face = np.cross(flat_p[tri[1]] - flat_p[tri[0]], flat_p[tri[2]] - flat_p[tri[0]])
                if np.dot(face, flat_n[list(tri)].sum(axis=0)) < 0:
                    tri = (tri[0], tri[2], tri[1])
                tris.append(tri)
    return flat_p, flat_n, (None if UV is None else UV.reshape(-1, 2)), np.array(tris)


def gauge(draw, cx, cy, r, needle_deg):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(16, 17, 20, 255), outline=(120, 122, 128, 255), width=2)
    f = r * 0.86
    draw.ellipse((cx - f, cy - f, cx + f, cy + f), fill=(238, 238, 234, 255))
    for k in range(21):
        a = math.radians(210 - 240 * k / 20)
        r0 = f * (0.64 if k % 5 == 0 else 0.76)
        draw.line((cx + f * 0.92 * math.cos(a), cy - f * 0.92 * math.sin(a), cx + r0 * math.cos(a), cy - r0 * math.sin(a)),
                  fill=(20, 20, 24, 255), width=2 if k % 5 == 0 else 1)
    a = math.radians(needle_deg)
    draw.line((cx, cy, cx + f * 0.80 * math.cos(a), cy - f * 0.80 * math.sin(a)), fill=(196, 32, 30, 255), width=3)
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(30, 30, 34, 255))


def desk_top_png():
    """Cubierta del pupitre vista desde arriba (400 px por metro; y de -1.12 a 1.12 en horizontal, x de -7.50 a -6.30 hacia abajo)."""
    S, W, H = 400.0, 896, 480
    rng = np.random.default_rng(325)
    base = np.zeros((H, W, 3))
    base[:] = (46, 55, 74)
    base += np.array(Image.fromarray((rng.random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC))[..., None] / 255.0 * 6.0 - 3.0
    base += np.linspace(5.0, -5.0, H)[:, None, None]          # un poco más claro al frente
    image = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    d = ImageDraw.Draw(image)

    def px(y): return (y + DESK_Y) * S
    def py(x): return (x - DESK_X0) * S
    def rect(y0, y1, x0, x1, **kw): d.rectangle((px(y0), py(x0), px(y1), py(x1)), **kw)
    def dot(y, x, r, fill): d.ellipse((px(y) - r * S, py(x) - r * S, px(y) + r * S, py(x) + r * S), fill=fill, outline=(14, 14, 18, 255), width=2)

    # Teclado y luces testigo (ala izquierda)
    rect(-1.05, -0.62, -7.46, -7.14, fill=(128, 131, 138, 255), outline=(22, 24, 30, 255), width=3)
    for k, colour in enumerate(((220, 40, 36), (238, 170, 30), (60, 190, 80), (232, 232, 236))):
        dot(-1.00 + k * 0.07, -7.415, 0.016, colour + (255,))
    for r in range(3):
        for c in range(5):
            y0, x0 = -1.02 + c * 0.075, -7.35 + r * 0.065
            rect(y0, y0 + 0.058, x0, x0 + 0.045, fill=(34, 36, 42, 255), outline=(192, 194, 200, 255), width=1)
    rect(-1.05, -0.62, -7.05, -6.95, fill=(150, 152, 158, 255), outline=(22, 24, 30, 255), width=2)
    for k in range(5):
        rect(-1.02 + k * 0.08, -1.02 + k * 0.08 + 0.05, -7.03, -7.02, fill=(40, 42, 48, 255))
    # Pantalla central y llave
    rect(-0.24, 0.24, -7.46, -7.27, fill=(14, 16, 20, 255), outline=(152, 154, 160, 255), width=4)
    for k, ln in enumerate((0.36, 0.28, 0.40, 0.22)):
        rect(-0.20, -0.20 + ln, -7.43 + k * 0.04, -7.416 + k * 0.04, fill=(96, 232, 124, 255))
    dot(0.0, -7.17, 0.040, (58, 60, 66, 255))
    dot(0.0, -7.17, 0.022, (196, 198, 204, 255))
    d.line((px(0.0), py(-7.17) - 7, px(0.0), py(-7.17) + 7), fill=(30, 30, 34, 255), width=3)
    # Interruptores, botones y soporte del micrófono (ala derecha)
    for k in range(6):
        y0 = 0.50 + k * 0.08
        rect(y0, y0 + 0.035, -7.43, -7.36, fill=(212, 214, 218, 255), outline=(20, 20, 24, 255), width=2)
    for y, colour in ((0.62, (214, 36, 34)), (0.74, (58, 186, 78)), (0.86, (232, 232, 236))):
        dot(y, -7.27, 0.028, colour + (255,))
    rect(0.55, 0.93, -7.14, -7.02, fill=(28, 30, 36, 255), outline=(112, 114, 120, 255), width=3)
    return png_bytes(image)


def dash_png():
    """Tablero azul visto de frente (500 px por metro; y de -1.17 a 1.17, z de 2.72 arriba a 2.20 abajo)."""
    S, W, H = 500.0, 1170, 260
    gradient = np.linspace(0.0, 1.0, H)[:, None, None]
    pixels = (np.array((36, 70, 150)) * (1 - gradient) + np.array((24, 50, 118)) * gradient) * np.ones((H, W, 1))
    image = Image.fromarray(pixels.astype(np.uint8), 'RGB').convert('RGBA')
    d = ImageDraw.Draw(image)

    def px(y): return (y + DASH_Y) * S
    def pz(z): return (DASH_Z1 - z) * S
    def rect(y0, y1, z0, z1, **kw): d.rectangle((px(y0), pz(z1), px(y1), pz(z0)), **kw)
    def lamp(y, z, r, fill): d.ellipse((px(y) - r * S, pz(z) - r * S, px(y) + r * S, pz(z) + r * S), fill=fill, outline=(14, 14, 18, 255), width=1)

    # Rótulo blanco y matriz de luces testigo (izquierda)
    rect(-1.05, -0.62, 2.55, 2.68, fill=(234, 234, 238, 255), outline=(20, 22, 28, 255), width=2)
    for k, ln in enumerate((0.30, 0.22, 0.34)):
        rect(-1.02, -1.02 + ln, 2.64 - k * 0.035, 2.652 - k * 0.035, fill=(40, 44, 56, 255))
    colours = ((70, 200, 90), (238, 176, 30), (216, 40, 36), (236, 236, 240))
    for row in range(2):
        for col in range(9):
            lamp(-0.52 + col * 0.045, 2.655 - row * 0.05, 0.012, colours[(col + row) % 4] + (255,))
    # Dos relojes grandes al frente del conductor y uno chico a la izquierda
    gauge(d, px(-0.22), pz(2.44), 0.088 * S, 120)
    gauge(d, px(0.22), pz(2.44), 0.088 * S, 80)
    gauge(d, px(-0.72), pz(2.44), 0.058 * S, 100)
    # Pantalla de la derecha y tira de luces
    rect(0.46, 0.98, 2.34, 2.60, fill=(238, 240, 242, 255), outline=(20, 22, 28, 255), width=3)
    for k, ln in enumerate((0.40, 0.30, 0.44, 0.24, 0.36)):
        rect(0.50, 0.50 + ln, 2.56 - k * 0.045, 2.572 - k * 0.045, fill=(40, 44, 56, 255))
    for k in range(10):
        lamp(0.48 + k * 0.05, 2.675, 0.011, ((238, 176, 30), (70, 200, 90))[k % 2] + (255,))
    # Placas de rótulo
    for y0 in (-1.05, 0.12):
        rect(y0, y0 + 0.18, 2.24, 2.27, fill=(214, 216, 220, 255))
    return png_bytes(image)


def own_mesh(glb, index):
    """Da al nodo su propia copia de la malla, para recolorear sin tocar otros nodos que la compartan."""
    node = glb.nodes[index]
    glb.js['meshes'].append(copy.deepcopy(glb.js['meshes'][node['mesh']]))
    node['mesh'] = len(glb.js['meshes']) - 1
    return glb.js['meshes'][node['mesh']]


def node_blender_x(glb, index):
    node = glb.nodes[index]
    prim = glb.js['meshes'][node['mesh']]['primitives'][0]
    acc = glb.js['accessors'][prim['attributes']['POSITION']]
    lo, hi = np.array(acc['min']), np.array(acc['max'])
    corners = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    world = (glb.world_matrix(index) @ corners.T).T[:, :3]
    return float(world[:, 0].min()), float(world[:, 0].max())


def cab_rebuild(glb):
    js = glb.js
    removed = 0
    for index, node in enumerate(glb.nodes):
        if node.get('name', '').startswith(NM79_PUPITRE) and (node.get('extras') or {}).get('familia_visual') == 'cab':
            glb.remove_node(index)
            removed += 1
    assert removed >= 90, f'pupitre del NM-79: se esperaban más piezas ({removed})'

    wall = B.satin(glb, 'Pared azul de cabina NE92', [0.06, 0.16, 0.44, 1], 0.08, 0.42)
    js['materials'][wall]['emissiveFactor'] = [0.02, 0.05, 0.14]
    seat = B.satin(glb, 'Asiento operador gris NE92', [0.36, 0.37, 0.40, 1], 0.05, 0.78)
    js['materials'][seat]['emissiveFactor'] = [0.05, 0.05, 0.055]
    for index, node in enumerate(glb.nodes):
        name = node.get('name', '')
        if 'mesh' not in node:
            continue
        target = None
        if name.startswith('Panel testero claro39') and node_blender_x(glb, index)[1] < 0:
            target = wall
        elif name.startswith('Panel superior cabina147'):
            target = wall
        elif name.startswith(('Cojin butaca operador', 'Respaldo butaca operador')):
            target = seat
        if target is not None:
            for prim in own_mesh(glb, index)['primitives']:
                prim['material'] = target

    # Materiales propios
    skirt = B.satin(glb, 'Pupitre gris azulado NE92', [0.13, 0.16, 0.24, 1], 0.10, 0.50)
    js['materials'][skirt]['emissiveFactor'] = [0.05, 0.06, 0.09]
    trim = B.satin(glb, 'Moldura negra de pupitre NE92', [0.03, 0.03, 0.035, 1], 0.20, 0.40)
    base = B.satin(glb, 'Base gris de palanca NE92', [0.62, 0.63, 0.66, 1], 0.55, 0.35)
    black = B.satin(glb, 'Palanca negra NE92', [0.025, 0.025, 0.03, 1], 0.25, 0.35)
    desk_tex = glb.add_texture(desk_top_png(), 'Mesa del pupitre NE92')
    desk_mat = glb.new_material({'name': 'Mesa del pupitre NE92', 'doubleSided': False,
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': desk_tex}, 'metallicFactor': 0.05, 'roughnessFactor': 0.38},
                                 'emissiveTexture': {'index': desk_tex}, 'emissiveFactor': [0.30, 0.30, 0.30]})
    dash_tex = glb.add_texture(dash_png(), 'Tablero de instrumentos NE92')
    dash_mat = glb.new_material({'name': 'Tablero de instrumentos NE92', 'doubleSided': False,
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': dash_tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.45},
                                 'emissiveTexture': {'index': dash_tex}, 'emissiveFactor': [0.45, 0.45, 0.45]})

    parts = []

    def gl_part(material, P, N, I, UV=None):
        parts.append((material, B.to_gl(P), B.to_gl(N), B.const_uv(P) if UV is None else UV, I))

    # Cubierta del pupitre
    ys = np.linspace(-DESK_Y, DESK_Y, 81)
    rows = 9
    P = np.zeros((rows, len(ys), 3))
    N = np.zeros_like(P)
    UV = np.zeros((rows, len(ys), 2))
    for j, y in enumerate(ys):
        xs = np.linspace(DESK_X0, desk_back(y), rows)
        for i, x in enumerate(xs):
            P[i, j] = (x, y, desk_top_z(x))
            n = np.array([-desk_top_nz(x), 0.0, 1.0])
            N[i, j] = n / np.linalg.norm(n)
            UV[i, j] = ((y + DESK_Y) / (2 * DESK_Y), (x - DESK_X0) / 1.2)
    p, n, uv, tri = grid_mesh(P, N, UV)
    parts.append((desk_mat, B.to_gl(p), B.to_gl(n), uv, tri))

    # Faldón curvo, tapas laterales y moldura del borde trasero
    xb = desk_back(ys)
    dxb = np.gradient(xb, ys)
    outward = np.stack([np.ones_like(ys), -dxb, np.zeros_like(ys)], axis=1)
    outward /= np.linalg.norm(outward, axis=1, keepdims=True)
    P = np.zeros((2, len(ys), 3))
    N = np.zeros_like(P)
    for j, y in enumerate(ys):
        P[0, j] = (xb[j], y, FLOOR_TOP)
        P[1, j] = (xb[j], y, desk_top_z(xb[j]))
        N[0, j] = N[1, j] = outward[j]
    p, n, _, tri = grid_mesh(P, N)
    gl_part(skirt, p, n, tri)
    for side in (-1, 1):
        y = side * DESK_Y
        xs = np.linspace(DESK_X0, desk_back(y), 9)
        P = np.array([[(x, y, FLOOR_TOP), (x, y, desk_top_z(x))] for x in xs])
        N = np.tile(np.array([0.0, float(side), 0.0]), (P.shape[0], 2, 1))
        p, n, _, tri = grid_mesh(P, N)
        gl_part(skirt, p, n, tri)
    edge = [(xb[j], ys[j], desk_top_z(xb[j]) + 0.002) for j in range(len(ys))]
    tp, tn, ti = tube(edge, 0.011, 8)
    gl_part(trim, tp, tn, ti)

    # Tablero azul (caja contra la pared delantera y cara con los instrumentos)
    bp, bn, bi = B.box(-7.60, -7.505, -DASH_Y, DASH_Y, DASH_Z0, DASH_Z1)
    gl_part(wall, bp, bn, bi)
    face = np.array([(-7.503, -DASH_Y, DASH_Z0), (-7.503, DASH_Y, DASH_Z0), (-7.503, DASH_Y, DASH_Z1), (-7.503, -DASH_Y, DASH_Z1)], dtype=float)
    uv = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)
    normal = np.array([1.0, 0.0, 0.0])
    parts.append((dash_mat, B.to_gl(face), B.to_gl(np.tile(normal, (4, 1))), uv, B.face_normals_outward(face, np.array([(0, 1, 2), (0, 2, 3)]), normal)))

    # Palancas: la de tracción a la izquierda (asa en T) y la de freno a la derecha (perilla)
    lx = -6.97
    zt = float(desk_top_z(lx))
    for side in (-1, 1):
        y = side * 0.55
        bp, bn, bi = B.box(lx - 0.085, lx + 0.085, y - 0.055, y + 0.055, zt - 0.002, zt + 0.012)
        gl_part(base, bp, bn, bi)
        sp, sn, si = tube([(lx, y, zt + 0.012), (lx + 0.045, y, zt + 0.20)], 0.011, 10)
        gl_part(black, sp, sn, si)
        if side < 0:
            hp, hn, hi = B.box(lx + 0.03, lx + 0.06, y - 0.06, y + 0.06, zt + 0.195, zt + 0.225)
        else:
            hp, hn, hi = B.cylinder_x(lx + 0.055, y, zt + 0.205, 0.022, lx + 0.035, lx + 0.08, 20)
        gl_part(black, hp, hn, hi)
    glb.add_mesh_node('cab__Pupitre curvo y tablero NE92', 'cab', parts)


# --- Revisión 326: detalles de la cabina -----------------------------------------------------------------------
def rounded_rect(cx, cz, hw, hh, r, per_corner=6):
    """Contorno (x, z) de un rectángulo con esquinas redondeadas, en sentido antihorario, con `per_corner` puntos por esquina."""
    pts = []
    for (sx, sz, a0) in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        ox, oz = cx + sx * (hw - r), cz + sz * (hh - r)
        for k in range(per_corner + 1):
            a = np.radians(a0 + 90.0 * k / per_corner)
            pts.append((ox + r * np.cos(a), oz + r * np.sin(a)))
    return pts


def door_skin_polys(x0, x1, z0, z1, cx, cz, hw, hh, r, rim):
    """Polígonos planos (x, z) del forro de una puerta: marco general con un hueco de esquinas redondeadas más un aro claro."""
    wx0, wx1, wz0, wz1 = cx - hw - rim, cx + hw + rim, cz - hh - rim, cz + hh + rim
    polys = [[(x0, z0), (wx0, z0), (wx0, z1), (x0, z1)], [(wx1, z0), (x1, z0), (x1, z1), (wx1, z1)],
             [(wx0, z0), (wx1, z0), (wx1, wz0), (wx0, wz0)], [(wx0, wz1), (wx1, wz1), (wx1, z1), (wx0, z1)]]
    outer = rounded_rect(cx, cz, hw + rim, hh + rim, r + rim)
    n = len(outer) // 4
    for corner, (px, pz) in enumerate(((wx1, wz1), (wx0, wz1), (wx0, wz0), (wx1, wz0))):
        polys.append([(px, pz)] + outer[corner * (n) : corner * n + n])   # abanico entre la esquina del hueco y el arco
    inner = rounded_rect(cx, cz, hw, hh, r)
    ring = [[inner[k], outer[k], outer[(k + 1) % len(outer)], inner[(k + 1) % len(inner)]] for k in range(len(inner))]
    return polys, ring


def perforated_png():
    """Tapizado gris con perforaciones finas en cuadrícula y un filete oscuro en el borde (asiento del operador)."""
    n = 256
    img = np.zeros((n, n, 3), dtype=np.uint8)
    img[:, :] = (98, 101, 108)
    yy, xx = np.mgrid[0:n, 0:n]
    holes = ((xx % 10 - 5) ** 2 + (yy % 10 - 5) ** 2) < 2.3 ** 2
    img[holes] = (58, 60, 66)
    edge = np.minimum.reduce([xx, yy, n - 1 - xx, n - 1 - yy])
    img[edge < 5] = (56, 58, 63)
    img[(edge >= 5) & (edge < 7)] = (124, 127, 134)
    return png_bytes(Image.fromarray(img, 'RGB'))


def ribbed_png():
    """Hule negro acanalado: crestas gris oscuro y canales casi negros (se repite cada 10 cm)."""
    n = 32
    img = np.zeros((n, n, 3), dtype=np.uint8)
    for row in range(n):
        phase = row % 8
        img[row, :] = (92, 93, 99) if phase < 5 else (26, 26, 30)
        if phase == 0:
            img[row, :] = (112, 113, 120)
    return png_bytes(Image.fromarray(img, 'RGB'))


def cab_details(glb):
    js = glb.js
    wall = B.satin(glb, 'Pared azul de cabina NE92', [0.06, 0.16, 0.44, 1], 0.08, 0.42)
    rim_mat = B.satin(glb, 'Marco de ventana de cabina NE92', [0.58, 0.63, 0.70, 1], 0.35, 0.30)
    js['materials'][rim_mat]['emissiveFactor'] = [0.10, 0.11, 0.13]

    # Forro azul del interior de la puerta de cabina y de la pared hasta el coche de pasajeros, con ventana de esquinas redondeadas
    cx, cz, hw, hh, r, rim = -7.435, 2.51, 0.145, 0.53, 0.075, 0.020
    polys, ring = door_skin_polys(-7.62, -6.55, FLOOR_TOP + 0.005, 3.10, cx, cz, hw, hh, r, rim)
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        y = side * 1.1985
        bp, bn, bi = B.flat_polys(polys, y, -side)
        rp, rn, ri = B.flat_polys(ring, y - side * 0.0005, -side)
        glb.add_mesh_node(f'{family}__Forro azul de puerta de cabina NE92', family,
                          [(wall, B.to_gl(bp), B.to_gl(bn), B.const_uv(bp), bi), (rim_mat, B.to_gl(rp), B.to_gl(rn), B.const_uv(rp), ri)])

    # Piso acanalado oscuro de la cabina (hule): en la cabina completa y alrededor del pupitre y la butaca
    rib_tex = glb.add_texture(ribbed_png(), 'Hule acanalado de cabina NE92')
    js['samplers'][js['textures'][rib_tex]['sampler']].update({'wrapS': 10497, 'wrapT': 10497})    # se repite cada 10 cm
    rib_mat = glb.new_material({'name': 'Hule acanalado de cabina NE92', 'doubleSided': False,
                                'pbrMetallicRoughness': {'baseColorTexture': {'index': rib_tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.7},
                                'emissiveTexture': {'index': rib_tex}, 'emissiveFactor': [0.40, 0.40, 0.40]})
    z0, z1 = FLOOR_TOP + 0.001, FLOOR_TOP + 0.007
    mats = []
    for (x0, x1, y0, y1) in ((-7.62, -6.50, -1.19, 1.19), (-6.50, -5.40, -0.62, 0.62)):
        bp, bn, bi = B.box(x0, x1, y0, y1, z0, z1)
        uv = np.stack([bp[:, 0] * 10.0, bp[:, 1] * 10.0], axis=1)
        mats.append((rib_mat, B.to_gl(bp), B.to_gl(bn), uv, bi))
    glb.add_mesh_node('interior__Alfombra acanalada de cabina NE92', 'interior', mats)

    # Tapizado perforado del asiento del operador (cojín y frente del respaldo)
    perf_tex = glb.add_texture(perforated_png(), 'Tapizado perforado NE92')
    perf_mat = glb.new_material({'name': 'Tapizado perforado NE92', 'doubleSided': False,
                                 'pbrMetallicRoughness': {'baseColorTexture': {'index': perf_tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.8},
                                 'emissiveTexture': {'index': perf_tex}, 'emissiveFactor': [0.22, 0.22, 0.22]})
    uv = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], dtype=float)
    top = np.array([(-5.935, -0.21, 1.832), (-5.935, 0.21, 1.832), (-5.53, 0.21, 1.832), (-5.53, -0.21, 1.832)], dtype=float)
    back = np.array([(-5.527, -0.20, 1.84), (-5.527, 0.20, 1.84), (-5.527, 0.20, 2.34), (-5.527, -0.20, 2.34)], dtype=float)
    seat_parts = []
    for quad, normal in ((top, (0.0, 0.0, 1.0)), (back, (-1.0, 0.0, 0.0))):
        nrm = np.array(normal)
        seat_parts.append((perf_mat, B.to_gl(quad), B.to_gl(np.tile(nrm, (4, 1))), uv, B.face_normals_outward(quad, np.array([(0, 1, 2), (0, 2, 3)]), nrm)))
    glb.add_mesh_node('cab__Tapizado perforado del operador NE92', 'cab', seat_parts)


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

    # Altura del borde bajo de la carrocería (la piel del frente arranca ahí).
    _stripe = glb.node_named('wallPos__Franja verde limón')
    _prim = glb.js['meshes'][glb.nodes[_stripe]['mesh']]['primitives'][0]
    _W = glb.world_matrix(_stripe)
    _P = glb.read(_prim['attributes']['POSITION']) @ _W[:3, :3].T + _W[:3, 3]
    z_bottom = float(_P[:, 1].min())
    nose = Nose(z_bottom)

    # Ventanilla de la puerta de cabina del NM-79: la reemplaza la puerta cerrada de abajo.
    def ventanilla_vieja(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] > -7.80) & (blender[:, 0] < -7.05) & (np.abs(blender[:, 1]) > 1.15) & (blender[:, 2] > 2.30) & (blender[:, 2] < 3.20))
    for name in ('exterior__Goma y juntas', 'exterior__Cristal azul gris transparente'):
        glb.filter_triangles(glb.node_named(name), ventanilla_vieja)
    for side in ('wallPos', 'wallNeg'):  # la franja (ya del color del cuerpo) no debe asomar sobre la puerta de cabina
        glb.filter_triangles(glb.node_named(f'{side}__Franja verde limón'), lambda c: c[:, 0] < -7.095)
        # el tramo de pared delante de la puerta de cabina lo reemplaza la piel redondeada del frente
        glb.filter_triangles(glb.node_named(f'{side}__Pintura naranja exterior'), lambda c: c[:, 0] < -7.76)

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
        glb.filter_triangles(glb.node_named(name), lambda c: c[:, 0] < -8.20)
    # Marco de acero del parabrisas del NM-79 (queda tapado por el nuevo; se quita para que no asome).
    def marco(centers):
        bl = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        dentro = (bl[:, 1] > -0.97) & (bl[:, 1] < 0.51) & (bl[:, 2] > 2.08) & (bl[:, 2] < 3.33)
        return (bl[:, 0] < -8.38) & (bl[:, 2] > 1.93) & (bl[:, 2] < 3.5) & (np.abs(bl[:, 1]) < 1.2) & ~dentro
    glb.take_triangles(glb.node_named('exterior__Acero inoxidable cepillado'), marco)

    # Vidrio, juntas y marcos del frente plano del NM-79 (el parabrisas nuevo va inclinado y los reemplaza).
    glb.remove_node(glb.node_named('exterior__Pintura naranja exterior'))
    for name in ('exterior__Cristal azul gris transparente', 'exterior__Goma y juntas', 'exterior__Acero inoxidable cepillado'):
        node = glb.node_named(name)
        try:
            glb.filter_triangles(node, lambda c: (c[:, 0] < -8.2) & (c[:, 1] > 1.45) & (np.abs(c[:, 2]) < 1.3))
        except ValueError:      # la pieza era solo del frente: no queda nada
            glb.remove_node(node)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz)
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

    def ribbon_part(material, pts, half_w, off):
        PP, NN, II = nose.ribbon(pts, half_w, off)
        return (material, B.to_gl(PP), B.to_gl(NN), None, II)

    # Piel del frente: faldón que se recoge, panel, parabrisas inclinado, esquinas redondeadas y visera hasta el techo.
    PP, NN, II = nose.skin()
    glb.add_mesh_node('exterior__Piel del frente NE92', 'exterior', [(paint, B.to_gl(PP), B.to_gl(NN), None, II)])
    # Bajos del frente: pieza oscura detrás del faldón para que no se vea el hueco desde abajo.
    dark = solid('Hueco oscuro bajo el frente NE92', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.26, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    glb.add_mesh_node('exterior__Hueco bajo el frente NE92', 'exterior', [(dark, B.to_gl(p), B.to_gl(n), None, i)])

    # Panel gris debajo del parabrisas, con faros y número.
    gray = solid('Panel frontal gris NE92', PANEL_GRAY, 0.15, 0.55)
    glb.add_mesh_node('exterior__Panel frontal gris NE92', 'exterior', [patch_part(gray, -1.16, 1.16, 1.50, 2.06, 0.006, 20, 5)])
    white_lamp = solid('Faro blanco NE92', [0.9, 0.93, 0.96, 1], 0.0, 0.15, emissive=[0.85, 0.87, 0.9])
    red_lamp = solid('Luz roja de cola NE92', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.45, 0.0, 0.0])
    ring = B.satin(glb, 'Aro lustroso de faro NE92', [0.55, 0.57, 0.6, 1], 0.5, 0.3)
    housing = solid('Alojamiento oscuro de faros NE92', [0.02, 0.022, 0.025, 1], 0.2, 0.5)
    lamp_parts = [patch_part(housing, 0.64, 1.04, 1.64, 1.82, 0.009, 6, 2), patch_part(housing, -1.04, -0.64, 1.64, 1.82, 0.009, 6, 2)]
    for sgn in (1, -1):
        lamp_parts += [disc_part(ring, sgn * 0.93, 1.73, 0.082, 0.012), disc_part(ring, sgn * 0.75, 1.73, 0.062, 0.012),
                       disc_part(white_lamp, sgn * 0.93, 1.73, 0.062, 0.018), disc_part(red_lamp, sgn * 0.75, 1.73, 0.046, 0.018)]
    glb.add_mesh_node('exterior__Faros NE92', 'exterior', lamp_parts)
    white = (250, 250, 246, 255)
    number = textured(B.text_png(UNIDAD, white, 768, 410, 300, letter_spacing=0.04), 'Rotulo numero frente NE92', emissive=True, strength=0.45)
    glb.add_mesh_node('exterior__Numero del frente NE92', 'exterior', [patch_part(number, -0.66, -0.12, 1.60, 1.92, 0.010, 8, 3)])

    # Faldón: bandera de México al centro y rejilla redonda a la izquierda (vista desde fuera), como en las fotos.
    flag = textured(flag_png(), 'Bandera de Mexico NE92', opaque=True)
    vent_dark = solid('Fondo de rejilla redonda NE92', [0.03, 0.032, 0.035, 1], 0.1, 0.6)
    vent_metal = B.satin(glb, 'Aro y lamas de rejilla NE92', [0.50, 0.52, 0.55, 1], 0.45, 0.35)
    vy, vz = 0.62, 1.36
    glb.add_mesh_node('exterior__Rejilla y bandera del frente NE92', 'exterior', [
        patch_part(flag, -0.17, 0.17, 1.275, 1.445, 0.004, 8, 3),
        disc_part(vent_metal, vy, vz, 0.100, 0.005), disc_part(vent_dark, vy, vz, 0.084, 0.008)] +
        [ribbon_part(vent_metal, [(vy - 0.072, vz + k), (vy + 0.072, vz + k)], 0.0045, 0.011) for k in (-0.050, -0.025, 0.0, 0.025, 0.050)])

    # Parabrisas: fondo oscuro opaco (no se ve la cabina equipada del NM-79), vidrio tintado con reflejo por delante, burlete negro
    # alrededor y un limpiaparabrisas de brazo único (fotos de la unidad 520). Todo sigue el parabrisas inclinado y curvo.
    backing = solid('Fondo oscuro del parabrisas NE92', [0.008, 0.011, 0.015, 1], 0.2, 0.4)
    glb.js['materials'][backing]['doubleSided'] = False    # opaco desde afuera; desde la cabina no se ve y se mira a través del vidrio tintado
    glb.add_mesh_node('exterior__Parabrisas oscuro NE92', 'exterior', [patch_part(backing, -1.06, 1.06, 2.08, 3.26, 0.004, 18, 8)])
    tinted = solid('Tinte oscuro de parabrisas NE92', [0.030, 0.042, 0.052, 0.62], 0.30, 0.04, alpha=True)
    glb.js['materials'][tinted]['doubleSided'] = False
    glb.add_mesh_node('exterior__Vidrio del parabrisas NE92', 'exterior', [patch_part(tinted, -1.06, 1.06, 2.08, 3.26, 0.012, 18, 8)])
    seal = solid('Burlete de parabrisas NE92', [0.014, 0.015, 0.017, 1], 0.0, 0.85)
    glb.add_mesh_node('exterior__Burlete del parabrisas NE92', 'exterior', [
        patch_part(seal, -1.09, 1.09, 3.26, 3.29, 0.014, 18, 2), patch_part(seal, -1.09, 1.09, 2.05, 2.08, 0.014, 18, 2),
        patch_part(seal, 1.06, 1.09, 2.05, 3.29, 0.014, 2, 8), patch_part(seal, -1.09, -1.06, 2.05, 3.29, 0.014, 2, 8)])
    wiper_metal = B.satin(glb, 'Brazo de limpiaparabrisas NE92', [0.20, 0.21, 0.23, 1], 0.6, 0.4)
    blade = solid('Escobilla de goma NE92', [0.012, 0.012, 0.014, 1], 0.0, 0.8)
    pivot = np.array([0.46, 2.13])
    direction = np.array([-0.54, 0.53]) / np.linalg.norm([-0.54, 0.53])
    glb.add_mesh_node('exterior__Limpiaparabrisas NE92', 'exterior', [
        ribbon_part(wiper_metal, [pivot, pivot + direction * 0.62], 0.0085, 0.020), disc_part(wiper_metal, pivot[0], pivot[1], 0.026, 0.024),
        ribbon_part(blade, [pivot + direction * 0.26, pivot + direction * 1.05], 0.0135, 0.019)])
    # Destino de la Línea 3 en una placa verde amarillenta arriba del parabrisas.
    sign = textured(B.text_png('UNIVERSIDAD', (22, 42, 12, 255), 1280, 200, 128, background=(196, 224, 108, 255), letter_spacing=0.06),
                    'Destino Universidad NE92', emissive=True, strength=0.55)
    glb.add_mesh_node('exterior__Destino Universidad NE92', 'exterior', [patch_part(sign, -0.50, 0.50, 3.05, 3.22, 0.018, 12, 3)])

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
        # zócalo bajo la puerta de cabina (la franja baja se cortó ahí)
        npp, npn, npi = B.merge([B.box(door_x0, door_x1 - 0.005, lo, hi, z_bottom, door_z0)])
        hlo, hhi = sorted((y_out, side * 1.2755))
        hp_, hn_, hi_ = B.merge([B.box(-7.185, -7.160, hlo, hhi, 1.92, 2.46), B.box(-7.185, -7.160, hlo, hhi, 1.92, 1.95), B.box(-7.185, -7.160, hlo, hhi, 2.43, 2.46)])
        parts = [(door_gray, B.to_gl(pp), B.to_gl(pn), None, pi), (paint, B.to_gl(npp), B.to_gl(npn), None, npi),
                 (frame_mat, B.to_gl(fp), B.to_gl(fn), B.const_uv(fp), fi), (frame_mat, B.to_gl(hp_), B.to_gl(hn_), B.const_uv(hp_), hi_),
                 (tint, B.to_gl(gp), B.to_gl(gn), None, B.face_normals_outward(gp, gi, g_normal))]
        glb.add_mesh_node(f'{family}__Puerta de cabina NE92', family, parts)
    apply_lacquer(glb)
    add_lower_dirt(glb, 'M. ' + '0' + UNIDAD)
    roof_seams(glb)
    interior_touches(glb)
    interior_detail(glb)
    cab_rebuild(glb)
    cab_details(glb)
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
