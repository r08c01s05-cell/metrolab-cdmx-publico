#!/usr/bin/env python3
"""FE-07 (CAF, Línea A): coches con cabina e intermedio para el patio y el taller (revisión 345).

Parte de la cadena del NC-82 (scripts/build-nc82-taller343.py, que carga la del NM-73, la del NE-92 y la del NM-83A) sobre los GLB del
NM-79, y sustituye lo que cambia: frente, colores, techo, costados y tren de rodaje. No lee ni modifica los demás modelos: escribe
archivos nuevos.

Referencia: UNA sola fotografía, la figura 30 del compendio técnico del usuario (COMPENDIO_INFORME_TÉCNICO_LÍNEAS_METRO_7EV1.pdf, p. 354),
"FE-07" con la unidad 73 al frente. Cifras del mismo compendio (tabla 50, manual de 2009): CAF, 9 coches, 6 pantógrafos, 24 motores,
ancho 2.500 m, techo a 3.550 m del riel, pantógrafo plegado a 3.980 m, trocha 1.435 m, 100 km/h. No se buscaron planos ni fichas técnicas.

Lo que se ve en la foto y se modeló:
  - Carrocería naranja con una franja verde limón bajo las ventanas, pilares de ventana del color de la carrocería y techo naranja.
  - Frente casi plano: parabrisas negro grande con el número "73" en blanco abajo a la derecha, brillo del cielo arriba y limpiaparabrisas,
    dos detalles verde limón en las esquinas altas, dos faros en las esquinas bajas (caja negra con luz roja arriba y blanca abajo),
    dos rejillas negras bajo los faros y la tapa negra del enganche al centro. Caja de ventilación con rejillas sobre el techo del frente.
  - Pantógrafo plegado sobre el techo de los coches intermedios (en la foto se ven sobre el segundo y el tercer coche; el de cabina no lo lleva).
No se dibujó el emblema dorado del frente.
Lo que NO está respaldado por fotos y queda igual que en el modelo del NM-73 / NM-79: interior, puertas, ventanas partidas por pilares,
cabina por dentro, testero y equipo bajo caja. El tren de rodaje es de ruedas de acero con un dibujo sencillo (rueda, eje, caja de grasa):
es una aproximación, no una copia del bogie real. Las cotas del frente salen de la foto y del modelo del NM-79, no de un plano de fabricante.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-fe07-taller345.py
    python3 scripts/build-ventiladores-338.py FE07

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/FE07_cabina.glb.gz y FE07_intermedio.glb.gz
Requiere numpy, Pillow y scipy. No necesita Blender.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_spec = importlib.util.spec_from_file_location('build_nc82_343', Path(__file__).with_name('build-nc82-taller343.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
T, N, B = C.T, C.N, C.B
_BODY_DETAILS, _FINISH = C._BODY_DETAILS, C._FINISH       # las del NM-73, antes de que el NC-82 las sustituya

UNIDAD = '73'                                    # número que se ve en el parabrisas de la foto
ORANGE = [0.98, 0.30, 0.02, 1]                   # naranja de la foto (el taller oscurece los tonos)
LIME = [0.78, 0.96, 0.10, 1]                     # franja verde limón (en el taller se ve más apagada que en la foto, por la suciedad baja del NM-73)
ROOF_ORANGE = [0.70, 0.26, 0.05, 1]              # techo naranja algo más apagado que la carrocería
STRIPE_Z = (1.22, 1.66)                          # alto de la franja lateral, como la del NM-79
BLACK = [0.035, 0.037, 0.04, 1]
ROOF_TOP = 3.72                                  # cara alta del techo en el modelo del NM-79
PANTO_RISE = 0.43                                # 3.980 - 3.550 m: lo que el pantógrafo plegado sobresale del techo (tabla 50)
WHEEL_R, WHEEL_Y = 0.46, 0.7175                  # radio de rueda aproximado; media trocha de 1.435 m
BOGIE_X = (-6.55, -4.85, 4.85, 6.55)             # ejes, los mismos que tenía el bogie de neumáticos del NM-79
LAMP_Y, LAMP_Z, VENT_Z = 0.69, 1.83, 1.46


# ---------------------------------------------------------------------------------------------------------------
# Geometría auxiliar en el marco de Blender (X largo, Y ancho, Z arriba)
# ---------------------------------------------------------------------------------------------------------------
def orient(P, Nn, I):
    I = np.array(I).copy()
    for k, (a, b, c) in enumerate(I):
        if np.dot(np.cross(P[b] - P[a], P[c] - P[a]), Nn[a] + Nn[b] + Nn[c]) < 0:
            I[k] = (a, c, b)
    return P, Nn, I


def cyl(axis, c1, c2, r, a0, a1, segments=36, r1=None):
    """Cilindro (o tronco de cono si r1) con eje 'y' o 'z'. c1, c2: coordenadas del centro en los otros dos ejes; a0..a1: tramo sobre el eje."""
    r1 = r if r1 is None else r1
    ang = np.linspace(0, 2 * math.pi, segments, endpoint=False)
    P, Nn, I = [], [], []

    def pt(rad, t, a):
        u, v = rad * math.cos(t), rad * math.sin(t)
        if axis == 'x':
            return (a, c1 + u, c2 + v)
        return (c1 + u, a, c2 + v) if axis == 'y' else (c1 + u, c2 + v, a)

    def nrm(t):
        if axis == 'x':
            return (0.0, math.cos(t), math.sin(t))
        return (math.cos(t), 0.0, math.sin(t)) if axis == 'y' else (math.cos(t), math.sin(t), 0.0)

    for s in range(segments):
        ta, tb = ang[s], ang[(s + 1) % segments]
        base = len(P)
        P += [pt(r, ta, a0), pt(r1, ta, a1), pt(r1, tb, a1), pt(r, tb, a0)]
        Nn += [nrm(ta), nrm(ta), nrm(tb), nrm(tb)]
        I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    for a, rad, sign in ((a0, r, -1), (a1, r1, 1)):
        centre = len(P)
        P.append((a, c1, c2) if axis == 'x' else ((c1, a, c2) if axis == 'y' else (c1, c2, a)))
        cap_n = (sign, 0, 0) if axis == 'x' else ((0, sign, 0) if axis == 'y' else (0, 0, sign))
        Nn.append(cap_n)
        ring = len(P)
        for t in ang:
            P.append(pt(rad, t, a))
            Nn.append(cap_n)
        I += [(centre, ring + s, ring + (s + 1) % segments) for s in range(segments)]
    return orient(np.array(P), np.array(Nn, dtype=float), I)


def beam(p0, p1, width, height, up=(0.0, 1.0, 0.0)):
    """Prisma rectangular de p0 a p1; 'width' según el eje `up` (por omisión Y) y 'height' perpendicular a ambos."""
    p0, p1, up = np.array(p0, float), np.array(p1, float), np.array(up, float)
    d = p1 - p0
    d /= np.linalg.norm(d)
    h = np.cross(d, up)
    h /= np.linalg.norm(h)
    corners = []
    for end in (p0, p1):
        for sw, sh in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corners.append(end + up * sw * width / 2 + h * sh * height / 2)
    corners = np.array(corners)
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    P, Nn, I = [], [], []
    centre = corners.mean(axis=0)
    for f in faces:
        base = len(P)
        pts = corners[list(f)]
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        n /= np.linalg.norm(n)
        if np.dot(n, pts.mean(axis=0) - centre) < 0:
            n = -n
        P += [tuple(q) for q in pts]
        Nn += [tuple(n)] * 4
        I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    return orient(np.array(P), np.array(Nn, dtype=float), I)


def to_part(material, geometry, uv=True):
    P, Nn, I = geometry
    PG, NG = B.to_gl(P), B.to_gl(Nn)
    return (material, PG, NG, B.const_uv(PG) if uv else None, I)


# ---------------------------------------------------------------------------------------------------------------
# Imágenes del frente
# ---------------------------------------------------------------------------------------------------------------
def _aa(image_size, draw_fn, scale=2):
    """Dibuja con el doble de resolución y reduce, para que los bordes redondeados no salgan dentados."""
    w, h = image_size
    big = Image.new('RGBA', (w * scale, h * scale), (0, 0, 0, 0))
    draw_fn(big, scale)
    return big.resize((w, h), Image.LANCZOS)


def windscreen_png():
    """Parabrisas de esquinas redondeadas: burlete negro, vidrio con degradado, reflejo del cielo en la parte alta, la silueta oscura del
    pupitre y del asiento dentro de la cabina, vetas en diagonal y un viñeteado en los bordes."""
    W, H = 1280, 816

    def paint(big, s):
        d = ImageDraw.Draw(big)
        bw, bh = W * s, H * s
        d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=92 * s, fill=(11, 12, 13, 255))                # burlete
        ins = 30 * s
        glass = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        g = ImageDraw.Draw(glass)
        for row in range(bh):
            t = row / bh
            c = (int(30 - 22 * t), int(39 - 29 * t), int(46 - 34 * t))
            g.line([(0, row), (bw, row)], fill=c + (255,))
        sky = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sky)
        for row in range(int(bh * 0.62)):
            a = int(120 * (1 - row / (bh * 0.62)) ** 1.6)
            sd.line([(0, row), (bw, row)], fill=(170, 188, 198, a))
        glass = Image.alpha_composite(glass, sky)
        g = ImageDraw.Draw(glass)
        g.polygon([(0, int(bh * 0.80)), (bw, int(bh * 0.76)), (bw, bh), (0, bh)], fill=(22, 24, 27, 255))      # pupitre
        g.line([(0, int(bh * 0.80)), (bw, int(bh * 0.76))], fill=(58, 62, 68, 255), width=3 * s)
        g.rounded_rectangle((int(bw * 0.72), int(bh * 0.46), int(bw * 0.90), int(bh * 0.82)), radius=30 * s, fill=(16, 18, 21, 255))   # respaldo del asiento
        streaks = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        st = ImageDraw.Draw(streaks)
        for x0, wdt, a in ((0.10, 0.06, 34), (0.33, 0.025, 26), (0.52, 0.09, 22), (0.80, 0.03, 28)):
            x = int(bw * x0)
            st.polygon([(x + int(bw * 0.18), 0), (x + int(bw * 0.18) + int(bw * wdt), 0), (x - int(bw * 0.10) + int(bw * wdt), bh), (x - int(bw * 0.10), bh)], fill=(200, 218, 228, a))
        glass = Image.alpha_composite(glass, streaks)
        vign = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        vd = ImageDraw.Draw(vign)
        for k in range(60 * s):
            a = int(110 * (1 - k / (60 * s)) ** 2)
            vd.rounded_rectangle((k, k, bw - 1 - k, bh - 1 - k), radius=max(4, 62 * s - k // 2), outline=(0, 0, 0, a), width=1)
        glass = Image.alpha_composite(glass, vign)
        mask = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((ins, ins, bw - 1 - ins, bh - 1 - ins), radius=64 * s, fill=255)
        big.paste(glass, (0, 0), mask)
        d.rounded_rectangle((ins - 2 * s, ins - 2 * s, bw - 1 - ins + 2 * s, bh - 1 - ins + 2 * s), radius=66 * s, outline=(38, 40, 43, 255), width=2 * s)
    return N.png_bytes(_aa((W, H), paint))


def glare_png():
    """Capa transparente de reflejos suaves por encima del vidrio."""
    image = Image.new('RGBA', (512, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for row in range(256):
        a = int(46 * max(0.0, 1.0 - abs(row - 50) / 120.0))
        draw.line([(0, row), (511, row)], fill=(170, 190, 204, a))
    return N.png_bytes(image)


def lamp_png():
    """Faro de las esquinas bajas: goma negra, aro cromado, lente roja con estrías arriba y lente blanca con reflector abajo."""
    S = 256

    def paint(big, s):
        d = ImageDraw.Draw(big)
        c = S * s // 2

        def disc(cx, cy, r, fill, outline=None, width=1):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline, width=width)
        disc(c, c, 112 * s, (9, 10, 11, 255))
        disc(c, c, 106 * s, (18, 19, 21, 255), (34, 36, 39, 255), 2 * s)
        for cy_off, r, inner, rim in ((-40, 37, 'red', (136, 139, 144, 255)), (40, 42, 'white', (136, 139, 144, 255))):
            cy = c + cy_off * s
            disc(c, cy, (r + 7) * s, rim)
            disc(c, cy, (r + 3) * s, (30, 31, 34, 255))
            for k in range(r * s, 0, -1):
                t = k / (r * s)
                if inner == 'red':
                    col = (int(120 + 100 * (1 - t)), int(8 + 22 * (1 - t)), int(8 + 14 * (1 - t)), 255)
                else:
                    col = (int(150 + 90 * (1 - t)), int(156 + 90 * (1 - t)), int(160 + 88 * (1 - t)), 255)
                disc(c, cy, k, col)
            for k in range(1, 5):
                disc(c, cy, int(r * s * k / 5), None, (0, 0, 0, 46), max(1, s // 2))
            d.ellipse((c - r * s * 0.55, cy - r * s * 0.62, c - r * s * 0.05, cy - r * s * 0.20), fill=(255, 255, 255, 120))
    return N.png_bytes(_aa((S, S), paint))


def lime_png():
    """Detalle verde limón con degradado y esquinas redondeadas."""
    W, H = 128, 256

    def paint(big, s):
        d = ImageDraw.Draw(big)
        for row in range(H * s):
            t = row / (H * s)
            d.line([(0, row), (W * s, row)], fill=(int(176 - 30 * t * t), int(226 - 40 * t * t), int(26 - 8 * t), 255))
        mask = Image.new('L', big.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * s - 1, H * s - 1), radius=14 * s, fill=255)
        big.putalpha(mask)
    return N.png_bytes(_aa((W, H), paint))


def shade_png():
    """Sombreado de la parte baja del frente: oscurece hacia el faldón, como la suciedad y la sombra del parachoques."""
    image = Image.new('RGBA', (8, 256), (0, 0, 0, 0))
    for row in range(256):
        t = row / 255.0
        a = int(150 * t ** 2.2)
        for col in range(8):
            image.putpixel((col, row), (18, 14, 10, a))
    return N.png_bytes(image)


def streak_png():
    """Vetas de suciedad que bajan desde las esquinas del parabrisas."""
    rng = np.random.default_rng(345)
    image = Image.new('RGBA', (128, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for x in rng.integers(6, 122, 16):
        length = int(rng.integers(90, 250))
        a = int(rng.integers(26, 62))
        for row in range(length):
            draw.point((int(x) + int(rng.integers(-1, 2)), row), fill=(38, 28, 18, int(a * (1 - row / length))))
            draw.point((int(x) + 1, row), fill=(38, 28, 18, int(a * 0.6 * (1 - row / length))))
    return N.png_bytes(image)


# ---------------------------------------------------------------------------------------------------------------
# Frente
# ---------------------------------------------------------------------------------------------------------------
def build_front(glb, z_bottom):
    """Frente del FE-07: contorno del NC-82 (esquinas vivas), todo naranja, parabrisas grande con el 73 y los detalles de la foto."""
    nose = C.Nose82(z_bottom)
    paint = glb.material('Pintura naranja exterior')
    WS_Y, WS_Z0, WS_Z1 = T.WS_Y, T.WS_Z0, T.WS_Z1

    def solid(name, color, metal, rough, emissive=None, alpha=None, double=True):
        definition = {'name': name, 'doubleSided': double, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveFactor'] = emissive
        if alpha:
            definition['alphaMode'] = 'BLEND'
        return glb.new_material(definition)

    def textured(png, name, emissive=False, strength=1.0, rough=0.5, metal=0.0, blend=True):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False,
                      'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if blend:
            definition['alphaMode'] = 'BLEND'
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, B.to_gl(PP), B.to_gl(NN), UV, II)

    def lift(y, z, off):
        return np.array(nose.point(y, z, off), float)

    # Piel del frente toda naranja, con sombreado y vetas de suciedad abajo, y hueco oscuro bajo el faldón.
    PP, NN, II = nose.skin()
    glb.add_mesh_node('exterior__Frente naranja FE07', 'exterior', [(paint, B.to_gl(PP), B.to_gl(NN), None, II)])
    shade = textured(shade_png(), 'Sombreado bajo del frente FE07', rough=0.9)
    streak = textured(streak_png(), 'Vetas de suciedad del frente FE07', rough=0.95)
    glb.add_mesh_node('exterior__Sombreado del frente FE07', 'exterior', [
        patch_part(shade, -1.12, 1.12, z_bottom + 0.02, 2.05, 0.006, 10, 5),
        patch_part(streak, 0.55, 1.02, 1.60, WS_Z0 - 0.02, 0.007, 4, 4), patch_part(streak, -1.02, -0.55, 1.60, WS_Z0 - 0.02, 0.007, 4, 4)])
    dark = solid('Hueco oscuro bajo el frente FE07', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    p, n, i = B.box(-8.26, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    glb.add_mesh_node('exterior__Hueco bajo el frente FE07', 'exterior', [(dark, B.to_gl(p), B.to_gl(n), None, i)])

    # Detalles verde limón de las esquinas altas, a los lados del parabrisas.
    limem = textured(lime_png(), 'Franja verde limon del frente FE07', emissive=True, strength=0.22, rough=0.45, metal=0.1)
    glb.add_mesh_node('exterior__Detalles verdes del frente FE07', 'exterior', [
        patch_part(limem, WS_Y + 0.045, 1.20, 3.04, 3.40, 0.007, 4, 3), patch_part(limem, -1.20, -WS_Y - 0.045, 3.04, 3.40, 0.007, 4, 3)])

    # Parabrisas: una sola textura con burlete, vidrio, pupitre y reflejos, más una capa transparente de brillos.
    glass = textured(windscreen_png(), 'Parabrisas oscuro FE07', rough=0.18, metal=0.1, blend=True)
    m = 0.035
    glb.add_mesh_node('exterior__Parabrisas oscuro FE07', 'exterior', [patch_part(glass, -WS_Y - m, WS_Y + m, WS_Z0 - m, WS_Z1 + m, 0.010, 20, 10)])
    refl = textured(glare_png(), 'Reflejo del parabrisas FE07', rough=0.05, metal=0.2)
    glb.add_mesh_node('exterior__Vidrio del parabrisas FE07', 'exterior', [patch_part(refl, -WS_Y + 0.02, WS_Y - 0.02, WS_Z0 + 0.02, WS_Z1 - 0.02, 0.016, 16, 8)])
    glb.add_mesh_node('exterior__Reflejo del parabrisas FE07', 'exterior', [patch_part(refl, -WS_Y + 0.02, 0.0, WS_Z0 + 0.5, WS_Z1 - 0.02, 0.018, 8, 6)])

    # Limpiaparabrisas en 3D: brazo, soporte de la escobilla y escobilla de goma, en reposo sobre el vidrio.
    wiper_metal = B.satin(glb, 'Brazo del limpiaparabrisas FE07', [0.09, 0.095, 0.10, 1], 0.6, 0.4)
    wiper_rubber = solid('Escobilla del limpiaparabrisas FE07', [0.018, 0.018, 0.02, 1], 0.0, 0.85)
    arm0, arm1 = lift(0.14, WS_Z0 + 0.05, 0.034), lift(0.40, WS_Z0 + 0.52, 0.034)
    blade0, blade1 = lift(0.40, WS_Z0 + 0.20, 0.030), lift(0.66, WS_Z1 - 0.52, 0.030)
    glb.add_mesh_node('exterior__Limpiaparabrisas FE07', 'exterior', [
        to_part(wiper_metal, beam(arm0, arm1, 0.022, 0.014)), to_part(wiper_metal, beam(arm1, blade1, 0.016, 0.012)),
        to_part(wiper_rubber, beam(blade0, blade1, 0.012, 0.016)), to_part(wiper_metal, beam(blade0, blade1, 0.016, 0.008)),
        to_part(wiper_metal, cyl('x', *(lambda q: (q[1], q[2]))(lift(0.14, WS_Z0 + 0.05, 0.0)), 0.026, lift(0.14, WS_Z0 + 0.05, 0.0)[0] - 0.04, lift(0.14, WS_Z0 + 0.05, 0.0)[0] + 0.002, 16))])

    # Número de la unidad, en blanco dentro del vidrio, abajo a la derecha vista de frente (-y).
    number = textured(B.text_png(UNIDAD, (226, 229, 228, 255), 512, 256, 200, letter_spacing=0.04), 'Rotulo numero frente FE07', emissive=True, strength=0.18)
    glb.add_mesh_node('exterior__Numero del frente FE07', 'exterior', [patch_part(number, -0.92, -0.42, 2.14, 2.40, 0.020, 8, 3)])

    # Faros de las esquinas bajas: goma negra, aro cromado, lente roja estriada y lente blanca con reflector.
    lamp = textured(lamp_png(), 'Faro del frente FE07', emissive=True, strength=0.16, rough=0.3, metal=0.1)
    rim = B.satin(glb, 'Marco del faro FE07', [0.05, 0.052, 0.056, 1], 0.4, 0.5)
    lamps = []
    for sgn in (1, -1):
        y = sgn * LAMP_Y
        lamps.append(patch_part(lamp, y - 0.215, y + 0.215, LAMP_Z - 0.215, LAMP_Z + 0.215, 0.013, 8, 8))
    glb.add_mesh_node('exterior__Faros FE07', 'exterior', lamps)

    # Rejillas negras bajo los faros y tapa del enganche con la cabeza del acoplador que sobresale.
    black = solid('Caja negra de faro FE07', BLACK, 0.2, 0.5)
    slat = solid('Rejilla gris oscura FE07', [0.10, 0.105, 0.115, 1], 0.3, 0.5)
    grilles = []
    for sgn in (1, -1):
        y0, y1 = sgn * LAMP_Y - 0.15, sgn * LAMP_Y + 0.15
        grilles.append(patch_part(black, min(y0, y1), max(y0, y1), VENT_Z - 0.09, VENT_Z + 0.09, 0.008, 6, 3))
        for k in range(4):
            z = VENT_Z - 0.065 + k * 0.045
            grilles.append(patch_part(slat, min(y0, y1) + 0.02, max(y0, y1) - 0.02, z, z + 0.014, 0.011, 6, 2))
    glb.add_mesh_node('exterior__Rejillas del frente FE07', 'exterior', grilles)
    gray = B.satin(glb, 'Acero del enganche FE07', [0.46, 0.47, 0.49, 1], 0.7, 0.35)
    x_face = lift(0.0, 1.28, 0.0)[0]
    hitch = [patch_part(black, -0.36, 0.36, 1.00, 1.52, 0.008, 10, 4),
             to_part(gray, cyl('x', 0.0, 1.28, 0.085, x_face - 0.27, x_face + 0.02, 24)),
             to_part(gray, B.box(x_face - 0.30, x_face - 0.26, -0.13, 0.13, 1.17, 1.39)),
             to_part(rim, B.box(x_face - 0.05, x_face + 0.01, -0.22, 0.22, 1.10, 1.46))]
    glb.add_mesh_node('exterior__Tapa del enganche FE07', 'exterior', hitch)

    # Caja de ventilación sobre el techo del frente, en dos escalones, con rejillas oscuras en la cara delantera.
    x_front = nose.xf(3.55) + 0.06
    roof = B.satin(glb, 'Naranja del techo FE07', ROOF_ORANGE, 0.1, 0.5)
    slit = solid('Ranuras de ventilacion FE07', [0.05, 0.05, 0.055, 1], 0.2, 0.6)
    boxes = [to_part(roof, B.box(x_front, x_front + 0.95, -0.80, 0.80, ROOF_TOP - 0.02, ROOF_TOP + 0.11)),
             to_part(roof, B.box(x_front + 0.04, x_front + 0.91, -0.74, 0.74, ROOF_TOP + 0.11, ROOF_TOP + 0.20))]
    slits = [to_part(slit, B.box(x_front - 0.008, x_front + 0.004, -0.70, 0.70, ROOF_TOP + 0.02 + 0.026 * k, ROOF_TOP + 0.034 + 0.026 * k)) for k in range(4)]
    glb.add_mesh_node('roof__Caja de ventilacion del frente FE07', 'roof', boxes + slits)
    return nose


# ---------------------------------------------------------------------------------------------------------------
# Costados, techo, tren de rodaje y pantógrafo
# ---------------------------------------------------------------------------------------------------------------
def body_details(glb, centers, cab):
    """Pilares de ventana del NM-73 sin las cintas grises, y la franja verde limón bajo las ventanas entre puertas."""
    _BODY_DETAILS(glb, centers, cab)
    for family in ('wallPos', 'wallNeg'):
        glb.remove_node(glb.node_named(f'{family}__Cintas grises NM73'))
    x_lo, x_hi = T.side_x_range(glb)
    if cab:
        x_lo = max(x_lo, -7.06)
    lime = B.satin(glb, 'Franja verde limon lateral FE07', LIME, 0.1, 0.45)
    glb.js['materials'][lime]['emissiveFactor'] = [0.10, 0.13, 0.0]
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        for a, b in N.door_gaps(x_lo, x_hi - 0.02):
            P, Nn, I, n = B.decal(side * 1.2645, a, b, STRIPE_Z[0], STRIPE_Z[1], 'y', side)
            parts.append((lime, B.to_gl(P), B.to_gl(Nn), B.const_uv(P), B.face_normals_outward(P, I, n)))
        glb.add_mesh_node(f'{family}__Franja verde limon FE07', family, parts)


def remove_rubber_running_gear(glb):
    """Quita neumáticos de carga, aros, ruedas guía y zapatas captadoras del NM-79: el FE-07 es de ruedas de acero con catenaria."""
    prefixes = ('Aro_llanta', 'Tapa_cubo', 'Tornillo_llanta', 'Guia_', 'Captador_')
    for i, node in enumerate(list(glb.nodes)):
        name = node.get('name', '')
        if 'mesh' in node and name.startswith(prefixes):
            glb.remove_node(i)
    for i, node in enumerate(list(glb.nodes)):
        name = node.get('name', '')
        if 'mesh' in node and name.startswith('exterior__') and len(glb.js['meshes'][node['mesh']]['primitives']) == 1:
            def tire(c, xs=BOGIE_X):
                r = np.min([np.hypot(c[:, 0] - x, c[:, 1] - 0.5) for x in xs], axis=0)
                return (r < 0.52) & (c[:, 1] < 0.93) & (np.abs(c[:, 2]) > 0.9)
            glb.filter_triangles(i, tire)


def steel_running_gear(glb):
    """Cuatro ejes con ruedas de acero (rueda, brida, cubo, eje y caja de grasa) en el lugar de los neumáticos."""
    steel = B.satin(glb, 'Acero de rueda FE07', [0.30, 0.31, 0.33, 1], 0.85, 0.42)
    tread = B.satin(glb, 'Banda de rodadura FE07', [0.52, 0.53, 0.55, 1], 0.9, 0.32)
    axle_mat = B.satin(glb, 'Eje y cajas de grasa FE07', [0.09, 0.095, 0.10, 1], 0.6, 0.45)
    wheel_parts, axle_parts = [], []
    for x in BOGIE_X:
        for s in (1, -1):
            y_in, y_out = s * WHEEL_Y, s * (WHEEL_Y + 0.13)
            lo, hi = min(y_in, y_out), max(y_in, y_out)
            wheel_parts.append(to_part(tread, cyl('y', x, WHEEL_R, WHEEL_R, lo, hi, 44)))
            flange = (lo - 0.03, lo) if s > 0 else (hi, hi + 0.03)
            wheel_parts.append(to_part(steel, cyl('y', x, WHEEL_R, WHEEL_R + 0.035, flange[0], flange[1], 44)))
            web = (lo + 0.045, hi - 0.01) if s > 0 else (lo + 0.01, hi - 0.045)
            wheel_parts.append(to_part(steel, cyl('y', x, WHEEL_R, 0.39, web[0], web[1], 44)))
            hub = (lo - 0.01, hi + 0.09) if s > 0 else (lo - 0.09, hi + 0.01)
            wheel_parts.append(to_part(steel, cyl('y', x, WHEEL_R, 0.14, hub[0], hub[1], 28)))
            box_y0, box_y1 = (hi + 0.09, hi + 0.30) if s > 0 else (lo - 0.30, lo - 0.09)
            axle_parts.append(to_part(axle_mat, B.box(x - 0.15, x + 0.15, box_y0, box_y1, WHEEL_R - 0.12, WHEEL_R + 0.12)))
        axle_parts.append(to_part(axle_mat, cyl('y', x, WHEEL_R, 0.07, -WHEEL_Y - 0.2, WHEEL_Y + 0.2, 20)))
    glb.add_mesh_node('mecanica__Ruedas de acero FE07', 'mecanica', wheel_parts)
    glb.add_mesh_node('mecanica__Ejes y cajas de grasa FE07', 'mecanica', axle_parts)


def pantograph(glb, x0=2.2):
    """Pantógrafo plegado sobre el techo: base con cuatro aisladores, brazos en zeta y cabezal con la pletina de carbón.
    Sobresale del techo lo que dice la tabla 50 (3.980 m menos 3.550 m)."""
    frame = B.satin(glb, 'Brazos del pantografo FE07', [0.55, 0.56, 0.58, 1], 0.7, 0.38)
    dark = B.satin(glb, 'Base del pantografo FE07', [0.08, 0.085, 0.09, 1], 0.5, 0.5)
    insulator = glb.new_material({'name': 'Aisladores del pantografo FE07', 'doubleSided': True,
                                  'pbrMetallicRoughness': {'baseColorFactor': [0.60, 0.36, 0.14, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.35}})
    carbon = B.satin(glb, 'Pletina de carbon FE07', [0.03, 0.03, 0.035, 1], 0.2, 0.7)
    z0 = ROOF_TOP
    top = z0 + PANTO_RISE
    parts = []
    for sy in (-1, 1):
        parts.append(to_part(dark, B.box(x0 - 0.62, x0 + 0.62, sy * 0.50 - 0.04, sy * 0.50 + 0.04, z0 - 0.01, z0 + 0.05)))
        for sx in (-1, 1):
            parts.append(to_part(insulator, cyl('z', x0 + sx * 0.50, sy * 0.50, 0.05, z0 + 0.05, z0 + 0.20, 20)))
    parts.append(to_part(dark, B.box(x0 - 0.58, x0 + 0.58, -0.60, 0.60, z0 + 0.20, z0 + 0.25)))
    joint_z = z0 + 0.25
    for sy in (-1, 1):
        y = sy * 0.42
        parts.append(to_part(frame, beam((x0 + 0.52, y, joint_z + 0.03), (x0 - 0.42, y, joint_z + 0.20), 0.045, 0.045)))
        parts.append(to_part(frame, beam((x0 - 0.42, y, joint_z + 0.20), (x0 + 0.40, y, top - 0.05), 0.040, 0.040)))
    parts.append(to_part(frame, beam((x0 - 0.42, -0.42, joint_z + 0.20), (x0 - 0.42, 0.42, joint_z + 0.20), 0.04, 0.04, up=(0, 0, 1))))
    parts.append(to_part(frame, beam((x0 + 0.40, -0.85, top - 0.04), (x0 + 0.40, 0.85, top - 0.04), 0.05, 0.05, up=(0, 0, 1))))
    parts.append(to_part(carbon, B.box(x0 + 0.30, x0 + 0.50, -0.85, 0.85, top - 0.02, top)))
    glb.add_mesh_node('roof__Pantografo plegado FE07', 'roof', parts)


def finish(glb):
    _FINISH(glb)
    cab = any(n.get('name') == 'exterior__Frente naranja FE07' for n in glb.nodes)
    remove_rubber_running_gear(glb)
    steel_running_gear(glb)
    if not cab:
        pantograph(glb)
    swaps = (('NM73', 'FE07'), ('gris claro del techo', 'naranja del techo'), ('Laca bermellon', 'Laca naranja'), ('bermellon', 'naranja'))
    for collection in (glb.nodes, glb.js.get('meshes', []), glb.js.get('materials', []), glb.js.get('textures', []), glb.js.get('images', [])):
        for item in collection:
            if 'name' in item:
                for old, new in swaps:
                    item['name'] = item['name'].replace(old, new)
    for material in glb.js.get('materials', []):
        if material.get('name', '').startswith(('Moldura oscura de ventana', 'Hule negro de ventana')):
            material['pbrMetallicRoughness'].update({'baseColorFactor': [0.16, 0.17, 0.18, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.4})


def install():
    T.LACA = ORANGE
    T.ROOF_GRAY = ROOF_ORANGE
    T.build_front = build_front
    T.body_details = body_details
    T.finish = finish


def main():
    install()
    T.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(T.MODELS / 'NM79_cabina.glb.gz', T.MODELS / 'FE07_cabina.glb.gz')
    b = T.build_intermediate(T.MODELS / 'NM79_intermedio.glb.gz', T.MODELS / 'FE07_intermedio.glb.gz')
    for name in ('FE07_cabina', 'FE07_intermedio'):
        print(name, round((T.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
