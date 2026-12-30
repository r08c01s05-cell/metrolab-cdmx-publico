#!/usr/bin/env python3
"""MP-68 (Línea 5), revisión 333: más detalle en el frente, en el interior y sobre todo en los asientos.

Parte del constructor de la revisión 332 (scripts/build-mp68-taller332.py), que a su vez usa los del NM-73, NE-92 y NM-83A, y le
sustituye el frente, los costados de la cabina y el interior. Escribe los mismos archivos de salida (MP68_cabina y MP68_intermedio).

Frente (fotos de las unidades 120 y 069): en cuña, con cara plana y dos chaflanes de unos 45° hacia los costados; parabrisas grande y
oscuro con un filete plateado delgado; pantalla de destino iluminada en lo alto del vidrio; placa de metal cepillado bajo el vidrio con
cuatro faros redondos en aros hundidos (rojos afuera, blancos adentro); placa blanca con el número a la izquierda y el número pintado
en blanco a su derecha; limpiaparabrisas; luces de posición; defensa de hule. Costados de la cabina: marco oscuro de la puerta, pasamanos
verticales cromados y rejillas.

Asientos (foto del interior de la Línea 6): respaldo por detrás con marco metálico claro y panel crema; por delante, borde brillante
alrededor de un panel acolchado hundido; lo mismo en el cojín. Postes con abrazaderas y un travesaño al respaldo. Piso brillante y
zócalo crema bajo las ventanas.

Todo es aproximado: sale de fotografías, no de un plano del fabricante. Uso (desde MetroLab_CDMX):
    python3 scripts/build-mp68-detalles333.py
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

_spec = importlib.util.spec_from_file_location('build_mp68_332', Path(__file__).with_name('build-mp68-taller332.py'))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
T, N, B = M.T, M.N, M.B

# --- cotas del frente (marco de Blender; +Y a la izquierda mirando el frente de frente) ---------------------------------------------
FACE_HALF = 0.80                    # semiancho de la cara plana
CHAMFER_Y, CHAMFER_X = 1.2625 - FACE_HALF, 0.46      # chaflán de unos 45° hasta el costado
WS_Y, WS_Z0, WS_Z1 = 0.74, 2.31, 3.27               # hueco del vidrio
TRIM = 0.030                        # filete plateado
PLATE_Y, PLATE_Z0, PLATE_Z1 = 0.84, 2.02, 2.29      # placa de metal cepillado con los faros
LAMP_Z = (PLATE_Z0 + PLATE_Z1) / 2
Z_DARK = M.Z_DARK
BRUSHED = [0.50, 0.52, 0.54, 1]


# ---------------------------------------------------------------------------------------------------------------
# Utilidades de malla
# ---------------------------------------------------------------------------------------------------------------
def vertex_normals(P, I):
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    acc = np.zeros_like(P)
    for k in range(3):
        np.add.at(acc, I[:, k], fn)
    return acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)


def orient(P, I, mode):
    """Voltea los triángulos para que la normal mire hacia `mode`: ('dir', v), ('away', c) o ('toward', c)."""
    I = np.array(I)
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    c = tri.mean(axis=1)
    kind, ref = mode
    want = np.tile(np.asarray(ref, float), (len(I), 1)) if kind == 'dir' else (c - np.asarray(ref, float) if kind == 'away' else np.asarray(ref, float) - c)
    bad = np.einsum('ij,ij->i', fn, want) < 0
    I[bad] = I[bad][:, [0, 2, 1]]
    return I


def make_part(material, P, I, mode, uv=None, flat=False):
    """(material, P, N, UV, I) en el marco de Blender; las normales salen de la malla ya orientada."""
    P = np.asarray(P, float)
    I = orient(P, I, mode)
    if flat:                        # caras planas: un vértice por esquina
        P, I = P[I.ravel()], np.arange(len(I) * 3).reshape(-1, 3)
    Nn = vertex_normals(P, I)
    return material, P, Nn, uv, I


def to_gl_part(part):
    material, P, Nn, uv, I = part
    return material, B.to_gl(P), B.to_gl(Nn), uv, I


def rrect(y0, y1, z0, z1, r, seg=4):
    """Rectángulo de esquinas redondas como polilínea (y, z)."""
    pts = []
    for cy, cz, a0 in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)):
        for a in np.linspace(a0, a0 + 90, seg + 1):
            pts.append((cy + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))))
    return np.array(pts)


def circle(yc, zc, r, segs=32):
    t = np.linspace(0, 2 * math.pi, segs, endpoint=False)
    return np.stack([yc + r * np.cos(t), zc + r * np.sin(t)], axis=1)


class Front:
    """Piel del frente en cuña: cara plana, chaflanes y costado. Misma interfaz que N.Nose (point, patch, skin)."""

    def __init__(self, nose):
        self.n = nose
        self.zs = nose.zs

    # Plano del frente a la altura z: semiancho total, semiancho de la cara y avance del chaflán
    def dims(self, z):
        w = self.n.width(z)
        fl = max(w - CHAMFER_Y, 0.02)
        xf = self.n.xf(z)
        dx = min(CHAMFER_X * (w - fl) / CHAMFER_Y, self.n.x_join(z) - xf - 0.004)
        return w, fl, xf, max(dx, 0.0)

    def x_at(self, y, z):
        w, fl, xf, dx = self.dims(z)
        ay = abs(y)
        if ay <= fl:
            return xf
        if ay >= w:
            return xf + dx
        return xf + dx * (ay - fl) / (w - fl)

    def point(self, y, z, off=0.0):
        base = np.array([self.x_at(y, z), y, z])
        if off == 0.0:
            return base
        d = 1e-3
        dy = np.array([self.x_at(y + d, z) - self.x_at(y - d, z), 2 * d, 0.0])
        dz = np.array([self.x_at(y, z + d) - self.x_at(y, z - d), 0.0, 2 * d])
        nrm = np.cross(dy, dz)
        nrm /= max(np.linalg.norm(nrm), 1e-12)
        if nrm[0] > 0:
            nrm = -nrm
        return base + nrm * off

    def plan_curve(self, z):
        w, fl, xf, dx = self.dims(z)
        xj = self.n.x_join(z)
        left = [(xj + (xf + dx - xj) * k / 2, w) for k in range(3)]
        face = [(xf, y) for y in np.linspace(fl, -fl, 11)]
        right = [(x, -w) for x, _ in reversed(left)]
        return left + face + right

    def skin(self):
        zs = sorted(set(np.round(self.zs, 4)))
        zs = [z for z in zs if z >= self.n.z_bottom - 1e-9]
        rows = [self.plan_curve(min(z, 3.7195)) for z in zs]
        n = len(rows[0])
        P = np.array([[(x, y, z) for x, y in row] for z, row in zip(zs, rows)], dtype=float).reshape(-1, 3)
        I = []
        for i in range(len(zs) - 1):
            for j in range(n - 1):
                a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
                I += [(a, b, c), (a, c, d)]
        tri = P[np.array(I).ravel()]
        idx = np.arange(len(tri)).reshape(-1, 3)
        for k, (a, b, c) in enumerate(idx):
            nrm = np.cross(tri[b] - tri[a], tri[c] - tri[a])
            if np.linalg.norm(nrm) < 1e-14:
                continue
            ref = np.array([-7.0, 0.0, float(np.clip(tri[[a, b, c]][:, 2].mean(), 1.0, 3.3))])
            if np.dot(nrm, tri[[a, b, c]].mean(axis=0) - ref) < 0:
                idx[k] = (a, c, b)
        keep = [k for k, (a, b, c) in enumerate(idx) if np.linalg.norm(np.cross(tri[b] - tri[a], tri[c] - tri[a])) > 1e-12]
        idx = idx[keep]
        return tri, B.smooth_normals(tri, idx, 22.0), idx          # 22°: los chaflanes (45°) quedan con canto vivo

    def patch(self, y0, y1, z0, z1, off, ny=14, nz=6, flip_u=True):
        zmid = (z0 + z1) / 2
        fl = self.dims(zmid)[1]
        ys = list(np.linspace(y0, y1, max(ny, int(math.ceil(abs(y1 - y0) / 0.05)) + 1)))
        ys += [v for v in (fl, -fl) if min(y0, y1) + 1e-4 < v < max(y0, y1) - 1e-4]
        ys = np.unique(np.round(ys, 6))
        if y1 < y0:
            ys = ys[::-1]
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
        P2, UV2 = P[I.ravel()], UV[I.ravel()]
        idx = orient(P2, np.arange(len(I) * 3).reshape(-1, 3), ('dir', (-1.0, 0.0, 0.0)))
        return P2, vertex_normals(P2, idx), idx, UV2

    # --- formas sobre la piel ------------------------------------------------------------------------------------------
    def fan(self, poly, off, rings=3):
        """Relleno de un polígono convexo (y, z) que sigue el frente. Devuelve (P, I)."""
        poly = np.asarray(poly)
        c = poly.mean(axis=0)
        pts = [c] + [c + (p - c) * k / rings for k in range(1, rings + 1) for p in poly]
        P = np.array([self.point(y, z, off) for y, z in pts])
        m = len(poly)
        I = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]
        for k in range(1, rings):
            a0, b0 = 1 + (k - 1) * m, 1 + k * m
            for j in range(m):
                j2 = (j + 1) % m
                I += [(a0 + j, b0 + j, b0 + j2), (a0 + j, b0 + j2, a0 + j2)]
        return P, np.array(I)

    def wall(self, poly, off_top, off_bot):
        poly = np.asarray(poly)
        top = np.array([self.point(y, z, off_top) for y, z in poly])
        bot = np.array([self.point(y, z, off_bot) for y, z in poly])
        m = len(poly)
        I = []
        for j in range(m):
            j2 = (j + 1) % m
            I += [(j, j2, m + j2), (j, m + j2, m + j)]
        return np.vstack([top, bot]), np.array(I)

    def slab(self, material, poly, off_top, off_bot=0.002, rings=4):
        """Pieza con cara superior y pared lateral: placa que sobresale de la piel."""
        P, I = self.fan(poly, off_top, rings)
        top = make_part(material, P, I, ('dir', (-1.0, 0.0, 0.0)))
        Pw, Iw = self.wall(poly, off_top, off_bot)
        c3 = self.point(float(np.mean(np.asarray(poly)[:, 0])), float(np.mean(np.asarray(poly)[:, 1])), off_top / 2)
        return [top, make_part(material, Pw, Iw, ('away', c3), flat=True)]

    def bezel(self, yc, zc, r_out, r_in, off_top, off_floor, materials, lens_r, lens_off):
        """Faro hundido: aro (cara superior + pared interior), fondo oscuro y lente."""
        ring_m, dark_m, lens_m = materials
        parts = []
        outer, inner = circle(yc, zc, r_out), circle(yc, zc, r_in)
        m = len(outer)
        P = np.array([self.point(y, z, off_top) for y, z in np.vstack([outer, inner])])
        I = []
        for j in range(m):
            j2 = (j + 1) % m
            I += [(j, j2, m + j2), (j, m + j2, m + j)]
        parts.append(make_part(ring_m, P, np.array(I), ('dir', (-1.0, 0.0, 0.0))))
        Pw, Iw = self.wall(inner, off_top, off_floor)
        parts.append(make_part(dark_m, Pw, Iw, ('toward', self.point(yc, zc, (off_top + off_floor) / 2)), flat=True))
        Pf, If = self.fan(inner, off_floor, 2)
        parts.append(make_part(dark_m, Pf, If, ('dir', (-1.0, 0.0, 0.0))))
        Pl, Il = self.fan(circle(yc, zc, lens_r), lens_off, 3)
        parts.append(make_part(lens_m, Pl, Il, ('dir', (-1.0, 0.0, 0.0))))
        return parts


# ---------------------------------------------------------------------------------------------------------------
# Texturas
# ---------------------------------------------------------------------------------------------------------------
def sign_png(text):
    """Pantalla de destino ámbar: recuadro con el número de línea y el nombre de la terminal (se lee en la foto de la unidad 120)."""
    image = Image.new('RGBA', (1280, 160), (20, 13, 6, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1279, 159), outline=(72, 56, 34, 255), width=6)
    draw.rounded_rectangle((24, 20, 176, 140), radius=14, fill=(240, 172, 42, 255))
    draw.text((44, 22), text, fill=(30, 18, 6, 255), font=B.font(108))
    draw.text((214, 22), 'POLITECNICO', fill=(255, 198, 72, 255), font=B.font(108))
    return N.png_bytes(image)


def glare_png():
    """Reflejo del cielo sobre el parabrisas: dos franjas diagonales muy tenues."""
    image = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for x0, w, a in ((40, 46, 34), (120, 18, 26)):
        draw.polygon([(x0 + 110, 0), (x0 + 110 + w, 0), (x0 - 30 + w, 255), (x0 - 30, 255)], fill=(190, 215, 235, a))
    return N.png_bytes(image)


def number_png(text):
    return B.text_png(text, (244, 244, 238, 255), 640, 192, 176, background=None, letter_spacing=0.03)


# ---------------------------------------------------------------------------------------------------------------
# Frente de la cabina
# ---------------------------------------------------------------------------------------------------------------
def build_front(glb, z_bottom):
    nose = Front(T.CafNose(z_bottom))
    paint = glb.material('Pintura naranja exterior')
    OUT = ('dir', (-1.0, 0.0, 0.0))

    def solid(name, color, metal, rough, emissive=None, alpha=None, double=True):
        definition = {'name': name, 'doubleSided': double, 'pbrMetallicRoughness': {'baseColorFactor': color, 'metallicFactor': metal, 'roughnessFactor': rough}}
        if emissive:
            definition['emissiveFactor'] = emissive
        if alpha:
            definition['alphaMode'] = 'BLEND'
        return glb.new_material(definition)

    def textured(png, name, emissive=False, strength=1.0, opaque=False, rough=0.5):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': rough}}
        if not opaque:
            definition['alphaMode'] = 'BLEND'
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def patch_part(material, y0, y1, z0, z1, off, ny=8, nz=3, flip_u=True):
        PP, NN, II, UV = nose.patch(y0, y1, z0, z1, off, ny, nz, flip_u)
        return (material, PP, NN, UV, II)

    def node(name, parts):
        glb.add_mesh_node('exterior__' + name, 'exterior', [to_gl_part(p) for p in parts])

    # Piel: naranja arriba y faldón azul grisáceo muy oscuro abajo. Los chaflanes tienen canto vivo.
    PP, NN, II = nose.skin()
    centroid_z = PP[II].mean(axis=1)[:, 2]
    dark = solid('Faldon oscuro del frente MP68', M.SKIRT_DARK, 0.15, 0.55)
    lower = T.subset(PP, NN, II, centroid_z < Z_DARK)
    upper = T.subset(PP, NN, II, centroid_z >= Z_DARK)
    node('Faldon del frente MP68', [(dark, lower[0], lower[1], None, lower[2])])
    node('Piel del frente MP68', [(paint, upper[0], upper[1], None, upper[2])])
    # Tapa oscura bajo el frente: sigue el contorno de la piel en la altura inferior.
    hole = solid('Hueco oscuro bajo el frente MP68', [0.045, 0.047, 0.052, 1], 0.1, 0.6)
    outline = np.array([(x, y, z_bottom + 0.03) for x, y in nose.plan_curve(z_bottom)])
    Pc = np.vstack([outline, [outline.mean(axis=0)]])
    Ic = [(len(outline), j, (j + 1) % len(outline)) for j in range(len(outline))]
    box = B.box(-7.95, -7.80, -1.05, 1.05, z_bottom - 0.20, z_bottom + 0.03)
    node('Hueco bajo el frente MP68', [make_part(hole, Pc, Ic, ('dir', (0.0, 0.0, -1.0))), (hole, box[0], box[1], None, box[2])])

    # Parabrisas: fondo oscuro, vidrio tintado con un reflejo tenue, filete plateado delgado y burlete.
    backing = solid('Fondo oscuro del parabrisas MP68', [0.008, 0.011, 0.015, 1], 0.2, 0.4, double=False)
    node('Parabrisas oscuro MP68', [patch_part(backing, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.004, 18, 8)])
    tinted = solid('Tinte oscuro de parabrisas MP68', [0.030, 0.042, 0.052, 0.62], 0.30, 0.04, alpha=True, double=False)
    node('Vidrio del parabrisas MP68', [patch_part(tinted, -WS_Y, WS_Y, WS_Z0, WS_Z1, 0.012, 18, 8)])
    glare = textured(glare_png(), 'Reflejo del parabrisas MP68', rough=0.1)
    node('Reflejo del parabrisas MP68', [patch_part(glare, -WS_Y, WS_Y, WS_Z0 + 0.02, WS_Z1 - 0.02, 0.014, 6, 4)])
    silver = B.satin(glb, 'Filete plateado del parabrisas MP68', M.FRAME_SILVER, 0.65, 0.25)
    seal = solid('Burlete de parabrisas MP68', [0.014, 0.015, 0.017, 1], 0.0, 0.85)
    y_out = WS_Y + TRIM
    node('Marco del parabrisas MP68', [
        patch_part(silver, -y_out, y_out, WS_Z1, WS_Z1 + TRIM, 0.011, 20, 2),
        patch_part(silver, WS_Y, y_out, WS_Z0, WS_Z1, 0.011, 2, 6), patch_part(silver, -y_out, -WS_Y, WS_Z0, WS_Z1, 0.011, 2, 6)])
    node('Burlete del parabrisas MP68', [
        patch_part(seal, -WS_Y, WS_Y, WS_Z1 - 0.012, WS_Z1, 0.015, 18, 2), patch_part(seal, -WS_Y, WS_Y, WS_Z0, WS_Z0 + 0.012, 0.015, 18, 2),
        patch_part(seal, WS_Y - 0.012, WS_Y, WS_Z0, WS_Z1, 0.015, 2, 8), patch_part(seal, -WS_Y, -WS_Y + 0.012, WS_Z0, WS_Z1, 0.015, 2, 8),
        patch_part(seal, -y_out, y_out, PLATE_Z1, WS_Z0, 0.011, 20, 2)])

    # Placa de metal cepillado bajo el vidrio, un poco más ancha que él, y cuatro faros en aros hundidos.
    brushed = B.satin(glb, 'Placa de metal cepillado del frente MP68', BRUSHED, 0.8, 0.36)
    plate_poly = rrect(-PLATE_Y, PLATE_Y, PLATE_Z0, PLATE_Z1, 0.05, 4)
    node('Placa de faros MP68', nose.slab(brushed, plate_poly, 0.016))
    ring = B.satin(glb, 'Aro lustroso de faro MP68', [0.62, 0.64, 0.67, 1], 0.9, 0.2)
    cavity = solid('Fondo oscuro de faro MP68', [0.02, 0.02, 0.024, 1], 0.1, 0.5)
    white_lamp = solid('Faro blanco MP68', [0.9, 0.93, 0.96, 1], 0.0, 0.15, emissive=[0.85, 0.87, 0.9])
    red_lamp = solid('Luz roja de cola MP68', [0.75, 0.03, 0.02, 1], 0.0, 0.3, emissive=[0.45, 0.0, 0.0])
    lamps = []
    for sgn in (1, -1):
        lamps += nose.bezel(sgn * 0.66, LAMP_Z, 0.098, 0.074, 0.030, 0.019, (ring, cavity, red_lamp), 0.066, 0.0215)
        lamps += nose.bezel(sgn * 0.26, LAMP_Z, 0.098, 0.074, 0.030, 0.019, (ring, cavity, white_lamp), 0.066, 0.0215)
    node('Faros MP68', lamps)

    # Pantalla de destino dentro de la parte alta del vidrio.
    sign = textured(sign_png(M.DESTINO), 'Pantalla de destino MP68', emissive=True, strength=0.55)
    node('Pantalla de destino MP68', [patch_part(sign, -0.62, 0.62, 3.135, 3.25, 0.018, 16, 3)])

    # Limpiaparabrisas: brazo delgado y escobilla, en reposo en diagonal sobre el vidrio.
    wiper = solid('Limpiaparabrisas negro MP68', [0.02, 0.02, 0.022, 1], 0.2, 0.5)
    p0, p1 = np.array([0.46, WS_Z0 + 0.03]), np.array([0.02, WS_Z0 + 0.50])
    arm = [nose.point(*(p0 + (p1 - p0) * t), 0.034) for t in np.linspace(0, 1, 6)]
    Pa, Na, Ia = N.tube(arm, 0.006, 8)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    q0, q1 = p0 + (p1 - p0) * 0.28 + np.array([-d[1], d[0]]) * 0.02, p1 + np.array([-d[1], d[0]]) * 0.02
    blade = [nose.point(*(q0 + (q1 - q0) * t), 0.030) for t in np.linspace(0, 1, 8)]
    Pb, Nb, Ib = N.tube(blade, 0.011, 8)
    Pp, Np, Ip = N.tube([nose.point(*p0, 0.026), nose.point(*p0, 0.046)], 0.018, 12)
    node('Limpiaparabrisas MP68', [(wiper, Pa, Na, None, Ia), (wiper, Pb, Nb, None, Ib), (wiper, Pp, Np, None, Ip)])

    # Panel naranja de abajo: placa blanca con el número a la izquierda (+Y) y el número pintado a su derecha.
    plate = textured(T.plate_png(M.UNIDAD, (22, 22, 24, 255), (240, 240, 236, 255)), 'Placa numero frente MP68', opaque=True)
    black = solid('Marco negro de placa MP68', [0.012, 0.012, 0.014, 1], 0.0, 0.6)
    pl = rrect(0.43, 0.77, 1.77, 1.96, 0.012, 2)
    node('Marco de la placa MP68', nose.slab(black, pl, 0.011))
    node('Placa del numero MP68', [patch_part(plate, 0.44, 0.76, 1.78, 1.95, 0.0125, 8, 3)])
    big = textured(number_png(M.UNIDAD), 'Numero pintado del frente MP68', rough=0.45)
    node('Numero pintado MP68', [patch_part(big, -0.40, 0.30, 1.69, 1.99, 0.004, 10, 3)])

    # Luces de posición bajas y defensa de hule negra sobre el faldón.
    marker = solid('Luz de posicion oscura MP68', [0.03, 0.03, 0.035, 1], 0.1, 0.25)
    rim = solid('Marco de luz de posicion MP68', [0.012, 0.012, 0.014, 1], 0.0, 0.7)
    parts = []
    for sgn in (1, -1):
        parts += nose.slab(rim, rrect(sgn * 0.62 - 0.10, sgn * 0.62 + 0.10, 1.63, 1.73, 0.02, 3), 0.010)
        parts += nose.slab(marker, rrect(sgn * 0.62 - 0.085, sgn * 0.62 + 0.085, 1.64, 1.72, 0.015, 3), 0.014)
    node('Luces de posicion MP68', parts)
    rubber = solid('Defensa de hule MP68', [0.015, 0.016, 0.018, 1], 0.0, 0.75)
    node('Defensa del frente MP68', nose.slab(rubber, rrect(-0.98, 0.98, 1.30, 1.43, 0.04, 3), 0.045))
    return nose


# ---------------------------------------------------------------------------------------------------------------
# Costados de la cabina
# ---------------------------------------------------------------------------------------------------------------
def side_details(glb, cab):
    chrome = B.satin(glb, 'Pasamanos cromado de cabina MP68', [0.80, 0.82, 0.84, 1], 0.9, 0.2)
    joint = glb.new_material({'name': 'Junta oscura de puerta de cabina MP68', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': M.DOOR_JOINT, 'metallicFactor': 0.0, 'roughnessFactor': 0.7}})
    tex = glb.add_texture(N.grille_png(), 'Rejilla de cabina MP68')
    louver = glb.new_material({'name': 'Rejilla de puerta de cabina MP68', 'doubleSided': False,
                               'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.2, 'roughnessFactor': 0.55}})
    gutter = glb.new_material({'name': 'Canal de lluvia MP68', 'doubleSided': False,
                               'pbrMetallicRoughness': {'baseColorFactor': [0.05, 0.05, 0.055, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.8}})
    x_lo, x_hi = T.side_x_range(glb)
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        parts = []
        P, Nn, I, normal = B.decal(side * 1.2650, x_lo + 0.05, x_hi - 0.05, 3.395, 3.412, 'y', side)
        parts.append((gutter, B.to_gl(P), B.to_gl(Nn), None, B.face_normals_outward(P, I, normal)))
        if cab:
            lo, hi = sorted((side * 1.2560, side * 1.2700))
            for x0, x1, z0, z1 in ((-7.795, -7.775, 1.20, 3.17), (-7.105, -7.085, 1.20, 3.17), (-7.795, -7.085, 3.155, 3.175)):
                p, n, i = B.box(x0, x1, lo, hi, z0, z1)
                parts.append((joint, B.to_gl(p), B.to_gl(n), None, i))
            for xr in (-7.82, -7.07):
                P, Nn, I = N.tube([(xr, side * 1.292, 1.50), (xr, side * 1.292, 3.05)], 0.0135, 10)
                parts.append((chrome, B.to_gl(P), B.to_gl(Nn), None, I))
                for z in (1.50, 3.05):          # soportes cortos hacia la pared
                    P, Nn, I = N.tube([(xr, side * 1.292, z), (xr, side * 1.265, z)], 0.009, 8)
                    parts.append((chrome, B.to_gl(P), B.to_gl(Nn), None, I))
            for x0, x1, z0, z1 in ((-7.64, -7.24, 3.20, 3.33), (-7.70, -7.56, 1.42, 1.86), (-7.30, -7.16, 1.42, 1.86)):
                P, Nn, I, normal = B.decal(side * 1.2625, x0, x1, z0, z1, 'y', side)
                UV = np.stack([np.array([0, 1, 1, 0], dtype=float), np.array([1, 1, 0, 0], dtype=float)], axis=1)
                parts.append((louver, B.to_gl(P), B.to_gl(Nn), UV, B.face_normals_outward(P, I, normal)))
        glb.add_mesh_node(f'{family}__Detalles de cabina MP68', family, parts)


# ---------------------------------------------------------------------------------------------------------------
# Asientos y interior
# ---------------------------------------------------------------------------------------------------------------
class Surf:
    """Superficie h(u, v) interpolada de los vértices de la carcasa; pt() da el punto a `off` metros por fuera."""

    def __init__(self, uv, h, axis, sign):
        self.lin = LinearNDInterpolator(uv, h)
        self.near = NearestNDInterpolator(uv, h)
        self.axis, self.sign = axis, sign          # axis: 'z' (h = z, u = x, v = y) o 'y' (h = y, u = x, v = z)

    def h(self, u, v):
        value = float(self.lin(u, v))
        return value if np.isfinite(value) else float(self.near(u, v))

    def point(self, u, v, off):
        d = 0.004
        h = self.h(u, v)
        du, dv = (self.h(u + d, v) - self.h(u - d, v)) / (2 * d), (self.h(u, v + d) - self.h(u, v - d)) / (2 * d)
        if self.axis == 'z':
            n = np.array([-du, -dv, 1.0]) * self.sign
            p = np.array([u, v, h])
        else:
            n = np.array([-du, 1.0, -dv]) * self.sign
            p = np.array([u, h, v])
        return p + n / np.linalg.norm(n) * off

    def out(self):
        return (0, 0, self.sign) if self.axis == 'z' else (0, self.sign, 0)


def path_rect(u0, u1, v0, v1, cut, nu=6, nv=5):
    """Contorno cerrado de un rectángulo con las esquinas cortadas, con el mismo número de puntos sea cual sea su tamaño."""
    def edge(p, q, n):
        return [(p[0] + (q[0] - p[0]) * t / n, p[1] + (q[1] - p[1]) * t / n) for t in range(n + 1)]
    pts = (edge((u1 - cut, v1), (u0 + cut, v1), nu) + edge((u0, v1 - cut), (u0, v0 + cut), nv)
           + edge((u0 + cut, v0), (u1 - cut, v0), nu) + edge((u1, v0 + cut), (u1, v1 - cut), nv))
    return np.array(pts)


def surface_band(surf, outer, inner, off_top, off_floor, material, floor_material):
    """Borde elevado entre dos contornos: cara superior y paredes; devuelve piezas (material, P, N, UV, I)."""
    m = len(outer)
    ring = lambda path, off: np.array([surf.point(u, v, off) for u, v in path])
    ot, it, ob, ib = ring(outer, off_top), ring(inner, off_top), ring(outer, off_floor), ring(inner, off_floor)

    def strip(A, Bb):
        I = []
        for j in range(m):
            j2 = (j + 1) % m
            I += [(j, j2, m + j2), (j, m + j2, m + j)]
        return np.vstack([A, Bb]), np.array(I)
    parts = []
    P, I = strip(ot, it)
    parts.append(make_part(material, P, I, ('dir', surf.out())))
    centre = np.mean(np.vstack([ot, it]), axis=0)
    P, I = strip(ot, ob)
    parts.append(make_part(material, P, I, ('away', centre), flat=True))
    P, I = strip(it, ib)
    parts.append(make_part(material, P, I, ('toward', centre), flat=True))
    return parts


def surface_fan(surf, path, off, material, rings=5):
    c = path.mean(axis=0)
    pts = [c] + [c + (p - c) * k / rings for k in range(1, rings + 1) for p in path]
    P = np.array([surf.point(u, v, off) for u, v in pts])
    m = len(path)
    I = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]
    for k in range(1, rings):
        a0, b0 = 1 + (k - 1) * m, 1 + k * m
        for j in range(m):
            j2 = (j + 1) % m
            I += [(a0 + j, b0 + j, b0 + j2), (a0 + j, b0 + j2, a0 + j2)]
    return make_part(material, P, np.array(I), ('dir', surf.out()))


def seat_details(glb):
    """Una malla de detalle (en el marco local de la carcasa) que se cuelga de cada uno de los 28 asientos."""
    nodes = [i for i, n in enumerate(glb.nodes) if n.get('name') == 'Carcasa inyectada continua157' and 'mesh' in n]
    if not nodes:
        raise SystemExit('No hay asientos que detallar')
    mesh = glb.js['meshes'][glb.nodes[nodes[0]]['mesh']]
    teal, cream = mesh['primitives'][0], mesh['primitives'][1]
    pos, nrm = glb.read(teal['attributes']['POSITION']).astype(float), glb.read(teal['attributes']['NORMAL']).astype(float)
    cpos, cnrm = glb.read(cream['attributes']['POSITION']).astype(float), glb.read(cream['attributes']['NORMAL']).astype(float)
    # Coordenadas locales: x ancho (±0.209), y arriba (0 a 0.626), z hacia el frente (el respaldo está en z ≈ -0.25).
    sel = (nrm[:, 2] > 0.6) & (pos[:, 1] > 0.22) & (pos[:, 2] < 0.0)
    back_front = Surf(pos[sel][:, [0, 1]], pos[sel][:, 2], 'z', 1.0)
    sel = (nrm[:, 1] > 0.6) & (pos[:, 1] < 0.30) & (pos[:, 2] > -0.15)
    cushion = Surf(pos[sel][:, [0, 2]], pos[sel][:, 1], 'y', 1.0)
    sel = (cnrm[:, 2] < -0.6) & (cpos[:, 1] > 0.2)
    rear = Surf(cpos[sel][:, [0, 1]], cpos[sel][:, 2], 'z', -1.0)
    teal_mat = teal['material']
    # clearcoat y menos rugosidad: plástico moldeado brillante
    mat = glb.js['materials'][teal_mat]
    mat['pbrMetallicRoughness']['roughnessFactor'] = 0.24
    mat.setdefault('extensions', {})['KHR_materials_clearcoat'] = {'clearcoatFactor': 0.85, 'clearcoatRoughnessFactor': 0.08}
    panel = glb.new_material({'name': 'Panel acolchado de asiento MP68', 'doubleSided': False,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.055, 0.19, 0.30, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.34}})
    frame = B.satin(glb, 'Marco metalico de respaldo MP68', [0.86, 0.87, 0.88, 1], 0.55, 0.40)
    back_panel = glb.new_material({'name': 'Panel crema de respaldo MP68', 'doubleSided': False,
                                   'pbrMetallicRoughness': {'baseColorFactor': [0.68, 0.64, 0.52, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.62}})
    parts = []
    # Respaldo por delante: borde brillante y panel acolchado hundido.
    outer = path_rect(-0.166, 0.166, 0.300, 0.590, 0.03)
    inner = path_rect(-0.148, 0.148, 0.318, 0.572, 0.022)
    parts += surface_band(back_front, outer, inner, 0.009, 0.001, teal_mat, teal_mat)
    parts.append(surface_fan(back_front, inner, 0.0025, panel))
    # Cojín: lo mismo.
    outer = path_rect(-0.166, 0.166, -0.155, 0.185, 0.03)
    inner = path_rect(-0.148, 0.148, -0.137, 0.167, 0.022)
    parts += surface_band(cushion, outer, inner, 0.009, 0.001, teal_mat, teal_mat)
    parts.append(surface_fan(cushion, inner, 0.0025, panel))
    # Respaldo por detrás: marco metálico claro y panel crema.
    outer = path_rect(-0.190, 0.190, 0.245, 0.605, 0.035)
    inner = path_rect(-0.171, 0.171, 0.264, 0.586, 0.028)
    parts += surface_band(rear, outer, inner, 0.009, 0.001, frame, frame)
    parts.append(surface_fan(rear, inner, 0.0025, back_panel))
    attrs_parts = []
    for material, P, Nn, uv, I in parts:
        attrs = {'POSITION': glb.add_accessor(P.astype(np.float32), 'VEC3', 34962), 'NORMAL': glb.add_accessor(Nn.astype(np.float32), 'VEC3', 34962)}
        attrs_parts.append({'attributes': attrs, 'indices': glb.add_accessor(np.asarray(I).astype(np.uint32).ravel(), 'SCALAR', 34963), 'material': material, 'mode': 4})
    glb.js['meshes'].append({'name': 'Detalle de asiento MP68', 'primitives': attrs_parts})
    mesh_index = len(glb.js['meshes']) - 1
    for i in nodes:
        glb.nodes.append({'name': 'Detalle de asiento MP68', 'mesh': mesh_index, 'extras': {'familia_visual': 'interior'}})
        glb.nodes[i].setdefault('children', []).append(len(glb.nodes) - 1)
    return len(nodes)


def pole_rails(glb):
    """Abrazaderas en cada poste y un travesaño corto hasta el respaldo más cercano."""
    chrome = B.satin(glb, 'Abrazadera cromada MP68', [0.84, 0.86, 0.88, 1], 0.9, 0.2)
    backs = N.seat_backs(glb)
    parts = []
    for i, node in enumerate(glb.nodes):
        if node.get('name') != 'Poste pasillo39' or 'mesh' not in node:
            continue
        W = glb.world_matrix(i)
        prim = glb.js['meshes'][node['mesh']]['primitives'][0]
        pos = glb.read(prim['attributes']['POSITION']).astype(float) @ W[:3, :3].T + W[:3, 3]
        b = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], axis=1)
        cx, cy = (b[:, 0].min() + b[:, 0].max()) / 2, (b[:, 1].min() + b[:, 1].max()) / 2
        near = [q for q in backs if q['axis'] == 'x' and (q['cross'] > 0) == (cy > 0)]
        if not near:
            continue
        q = min(near, key=lambda r: abs(r['back'] - cx))
        z, end = q['ztop'] + 0.02, q['back']
        P, Nn, I = N.tube([(cx, cy, z), (end, cy, z)], 0.0125, 10)
        parts.append((chrome, B.to_gl(P), B.to_gl(Nn), None, I))
        for zz in (z, z - 0.55):        # abrazaderas: anillo corto alrededor del poste
            P, Nn, I = N.tube([(cx, cy, zz - 0.022), (cx, cy, zz + 0.022)], 0.024, 12)
            parts.append((chrome, B.to_gl(P), B.to_gl(Nn), None, I))
    if parts:
        glb.add_mesh_node('interior__Travesanos y abrazaderas MP68', 'interior', parts)
    return len(parts)


def cream_skirting(glb):
    """La parte baja de la pared interior (bajo las ventanas) es crema en las fotos: se separan sus triángulos en un primitivo propio."""
    cream = glb.new_material({'name': 'Zocalo crema de pared MP68', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.90, 0.85, 0.70, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.6}})
    js = glb.js
    count = 0
    for side, name in ((1, 'wallPos__Panel interior marfil'), (-1, 'wallNeg__Panel interior marfil')):
        i = glb.node_named(name)
        W = glb.world_matrix(i)
        prim = js['meshes'][glb.nodes[i]['mesh']]['primitives'][0]
        raw = {k: glb.read(a) for k, a in prim['attributes'].items()}
        kinds = {k: js['accessors'][a]['type'] for k, a in prim['attributes'].items()}
        pos = raw['POSITION'].astype(float) @ W[:3, :3].T + W[:3, 3]
        nrm = raw['NORMAL'].astype(float) @ W[:3, :3].T
        blender, nb = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], axis=1), np.stack([nrm[:, 0], -nrm[:, 2], nrm[:, 1]], axis=1)
        tri = glb.read(prim['indices']).ravel().reshape(-1, 3)
        centre, normal = blender[tri].mean(axis=1), nb[tri].mean(axis=1)
        pick = (centre[:, 2] < 1.655) & (side * normal[:, 1] < -0.9) & (np.abs(centre[:, 0]) < 8.0)
        if not pick.any() or pick.all():
            raise SystemExit('No se pudo separar el zócalo de ' + name)

        def make(select):
            chosen = tri[select]
            used = np.unique(chosen)
            remap = np.full(len(pos), -1, dtype=np.int64)
            remap[used] = np.arange(len(used))
            attrs = {k: glb.add_accessor(raw[k][used].astype(raw[k].dtype), kinds[k], 34962) for k in raw}
            return attrs, glb.add_accessor(remap[chosen].astype(np.uint32).ravel(), 'SCALAR', 34963)
        keep_attrs, keep_idx = make(~pick)
        skirt_attrs, skirt_idx = make(pick)
        prim['attributes'], prim['indices'] = keep_attrs, keep_idx
        js['meshes'][glb.nodes[i]['mesh']]['primitives'].append({'attributes': skirt_attrs, 'indices': skirt_idx, 'material': cream, 'mode': 4})
        count += int(pick.sum())
    return count


def door_frames(glb):
    """Jambas cromadas a los lados de cada puerta de pasajeros (las fotos muestran marcos y pasamanos cromados)."""
    chrome = B.satin(glb, 'Jamba cromada de puerta MP68', [0.84, 0.86, 0.88, 1], 0.85, 0.25)
    spans = {}
    for i, node in enumerate(glb.nodes):
        name = node.get('name', '')
        if not name.startswith('Puerta_S') or 'Cierre inter' not in name or 'mesh' not in node:
            continue
        parts = name.split('_')
        side = -1 if parts[1] == 'S-1' else 1
        W = glb.world_matrix(i)
        prim = glb.js['meshes'][node['mesh']]['primitives'][0]
        pos = glb.read(prim['attributes']['POSITION']).astype(float) @ W[:3, :3].T + W[:3, 3]
        spans.setdefault((side, parts[2]), []).append((pos[:, 0].min(), pos[:, 0].max()))
    nodes = {1: [], -1: []}
    for (side, _), ranges in spans.items():
        x0, x1 = min(r[0] for r in ranges), max(r[1] for r in ranges)
        lo, hi = sorted((side * 1.096, side * 1.116))
        for a, b in ((x0 - 0.04, x0), (x1, x1 + 0.04)):
            p, n, ii = B.box(a, b, lo, hi, 1.25, 3.18)
            nodes[side].append((chrome, B.to_gl(p), B.to_gl(n), B.const_uv(p), ii))
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        if nodes[side]:
            glb.add_mesh_node(f'{family}__Jambas cromadas de puerta MP68', family, nodes[side])
    return len(spans)


def interior_more(glb):
    M.interior_look(glb)
    seat_details(glb)
    pole_rails(glb)
    # Piso brillante con reflejos suaves.
    floor = next(m for m in glb.js['materials'] if m['name'].startswith('Piso') and 'antideslizante' in m['name'])
    floor['pbrMetallicRoughness']['roughnessFactor'] = 0.55
    floor.setdefault('extensions', {})['KHR_materials_clearcoat'] = {'clearcoatFactor': 0.55, 'clearcoatRoughnessFactor': 0.2}
    # Zócalo crema bajo las ventanas: la pared entera y los paneles sueltos de debajo de cada ventana.
    cream_skirting(glb)
    door_frames(glb)
    skirting = glb.material('Zocalo crema de pared MP68')
    for node in glb.nodes:
        if node.get('name') == 'Panel inferior ventanas39' and 'mesh' in node:
            for prim in glb.js['meshes'][node['mesh']]['primitives']:
                prim['material'] = skirting


def install():
    M.install()
    T.build_front = build_front
    old_body = M.body_details

    def body_details(glb, centers, cab):
        old_body(glb, centers, cab)
        side_details(glb, cab)
    T.body_details = body_details
    T.interior_look = interior_more


def main():
    install()
    M.MODELS.mkdir(exist_ok=True)
    a = T.build_cab(M.MODELS / 'NM79_cabina.glb.gz', M.MODELS / 'MP68_cabina.glb.gz')
    b = T.build_intermediate(M.MODELS / 'NM79_intermedio.glb.gz', M.MODELS / 'MP68_intermedio.glb.gz')
    for name in ('MP68_cabina', 'MP68_intermedio'):
        print(name, round((M.MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
