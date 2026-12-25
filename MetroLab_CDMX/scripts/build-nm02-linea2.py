#!/usr/bin/env python3
"""Modelo 3D educativo del tren NM-02 (Línea 2 del Metro CDMX) en Blender.

Uso (desde la raíz del proyecto):
    python3 scripts/build-nm02-linea2.py --salida assets-source/nm02_linea2 [--vistas 1,2,3] [--sin-render]
Requiere el módulo bpy (pip install bpy). Probado con bpy 5.3.

Cotas públicas usadas (Wikipedia en inglés, ficha NM-02; nota de Vía Libre sobre la entrega de CAF y Bombardier;
notas de prensa 2002; Wikipedia en español para la pintura):
  tren de 9 coches, composición Mc-R-M-M-PR-M-M-R-Mc (Wikipedia en español: M-R-N-N-PR-N-N-R-M),
  largo 150.9 m (Vía Libre: 150 m), alto 3.6 m, ancho de caja 2.52 m (Vía Libre; Wikipedia en inglés redondea a 2.5 m),
  piso a 1.20 m del carril, altura interior 2.14 m, puertas de 1.9 m de alto y 1.3 m de paso libre,
  810 bogies de rodadura neumática para 405 coches (dos bogies por coche).
Todo lo demás es SUPUESTO DE MODELADO y está listado en SUPUESTOS (también se escribe en NM02_modelo.json):
no hay cota pública por coche, de cantidad de puertas, de bogie ni de equipo bajo caja.
Unidades en metros. Eje X = largo del tren (frente de la cabina en +X), Y = ancho, Z = arriba, Z=0 en el plano de rodadura.
"""
import argparse
import json
import math
import os
import sys

import bpy  # debe ir primero: añade bmesh y mathutils a sys.path
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

# ---------------------------------------------------------------- cotas públicas
LARGO_TREN = 150.9
N_COCHES = 9
ANCHO = 2.52
ALTO = 3.60
COMPOSICION = ["Mc", "R", "M", "M", "PR", "M", "M", "R", "Mc"]
HC = ANCHO / 2 - 0.007       # semiancho de la pared; las juntas de goma llegan al semiancho total

# ---------------------------------------------------------------- supuestos de modelado
P = LARGO_TREN / N_COCHES      # paso de coche: promedio, sin cota por coche
G = 0.30                       # separación entre cajas cubierta por el fuelle
Z_PISO = 1.20                  # altura del piso sobre el plano de rodadura (Vía Libre, nota de CAF y Bombardier)
Z_TECHO_INT = 3.34             # techo interior plano: 3.34 - 1.20 = 2.14 m, la altura interior publicada
Z_V0, Z_V1 = 1.75, 2.65        # borde inferior y superior de ventanas
Z_TOPE = 3.34                  # remate de la pared recta antes del arco; el prisma del techo se cierra con una cuerda a esta altura
Z_RIEL = 3.00                  # pasamanos horizontal
X_BOGIE = 5.70                 # distancia del centro del coche al centro de cada bogie
R_LLANTA = 0.44                # radio de la llanta neumática
SUPUESTOS = [
    "Largo de coche = 150.9 m / 9 (promedio); la cabina es 0.15 m más larga por el lado del frente.",
    "Separación entre cajas 0.30 m cubierta por fuelle de goma.",
    "Piso a 1.20 m del plano de rodadura (CAF y Bombardier); techo interior plano a 3.34 m (altura interior publicada de 2.14 m); techo exterior máximo 3.60 m.",
    "Ancho de caja 2.52 m (CAF y Bombardier, por Vía Libre); la ficha en inglés de Wikipedia da 2.5 m.",
    "Puertas: 4 por lado en coches M, R y PR, 3 por lado en la cabina motriz; paso libre de 1.30 m y 1.9 m de alto (publicados), dos hojas. La cantidad por coche es supuesto.",
    "Pintura por defecto (--librea referencia), tomada de fotos y capturas que aportó la persona usuaria: cabina blanca, mentón naranja que sube en diagonal por el costado hasta la zona de ventanas, banda naranja desde la cintura hasta el techo, parte baja gris plata con rejillas, puertas grises, faldón gris oscuro. Las proporciones se midieron a ojo sobre esas imágenes, no con cotas. La ficha en español de Wikipedia describe otra pintura (blanca con franja naranja); queda como --librea blanca. Con --librea naranja sale todo naranja.",
    "Cuatro tipos de coche: Mc, M, R y PR. Las fuentes dan la posición del PR (coche 5) y que pesa algo más que el R, pero no su equipo; el equipo bajo caja del PR es ilustrativo.",
    "Bogies: dos por coche a ±5.70 m, base de ejes 2.0 m, llanta de 0.88 m de diámetro y 0.215 m de ancho, ruedas guía y zapatas colectoras ilustrativas.",
    "Equipo bajo caja (cajas, tanques, compresor) ilustrativo y distinto por tipo de coche; no es el reparto real.",
    "Frente de cabina: parabrisas amplio inclinado unos 16 grados, marco negro, pantalla de destino roja arriba, dos faros circulares grandes, mentón naranja y defensa oscura con enganche (fotos de referencia y descripción de Vía Libre). Plano del frente algo redondeado; radios, inclinación y posiciones medidos a ojo, no es un calco. Sin numeración.",
    "Puerta de cabina de una hoja (0.76 m de paso) detrás del frente, vista en las fotos de referencia; su posición exacta es supuesto. Rejillas de ventilación bajas y altas en cada tramo entre puertas, también tomadas de las fotos.",
    "Interior: bancas corridas de acero inoxidable sin respaldo (36 plazas por coche M, R y PR, según Vía Libre; menos en la cabina), pasamanos, piso gris, paneles blanco crema. Sin la remodelación de 2026 ni el tren con imagen de Quetzalcóatl.",
    "Sin textos, logotipos ni numeración.",
]
FUENTES = [
    "https://vialibre-ffe.com/noticias.asp?not=574",
    "https://es.wikipedia.org/wiki/NM-02",
    "https://en.wikipedia.org/wiki/NM-02_(Mexico_City_Metro)",
    "https://www.metro-magazine.com/news/bombardier-selected-by-mexico-city-for-319-million-order",
    "https://progressiverailroading.com/passenger_rail/news/Mexico-City-orders-subway-trains-from-Bombardier-CAF--10328",
    "https://www.elimparcial.com/mexico/2026/05/30/durante-mas-de-20-anos-millones-de-usuarios-se-resbalaron-en-estas-bancas-del-metro-de-cdmx-ahora-por-fin-comenzaron-a-cambiarlas/",
    "https://www.xataka.com.mx/automovil/despues-casi-20-anos-metro-cdmx-finalmente-respondio-sus-mayores-quejas-poner-asientos-respaldos-a-trenes",
]

# perfil exterior de la caja (mitad derecha de abajo hacia arriba, luego espejo): (y, z)
_MITAD = [(1.15, 0.78), (HC, 0.90), (HC, Z_TOPE), (1.21, 3.40), (1.06, 3.49), (0.76, 3.555), (0.36, 3.585), (0.0, 3.59)]
PERFIL = _MITAD + [(-y, z) for (y, z) in reversed(_MITAD[:-1])]
N_PERF = len(PERFIL)  # 15

# ---------------------------------------------------------------- materiales
MATERIALES = {
    "Pintura naranja exterior": ((0.96, 0.20, 0.0, 1.0), 0.10, 0.38, None),
    "Pintura blanca exterior": ((0.80, 0.80, 0.78, 1.0), 0.10, 0.38, None),
    "Pintura plata exterior": ((0.70, 0.71, 0.72, 1.0), 0.15, 0.40, None),
    "Puerta gris": ((0.52, 0.53, 0.55, 1.0), 0.15, 0.45, None),
    "Parabrisas oscuro": ((0.012, 0.016, 0.022, 1.0), 0.0, 0.06, None),
    "Pantalla de destino": ((0.10, 0.01, 0.01, 1.0), 0.0, 0.4, ((1.0, 0.08, 0.04), 3.0)),
    "Faldón gris oscuro": ((0.10, 0.10, 0.11, 1.0), 0.10, 0.55, None),
    "Techo gris claro": ((0.50, 0.51, 0.53, 1.0), 0.10, 0.55, None),
    "Cristal azul gris transparente": ((0.04, 0.07, 0.09, 0.62), 0.0, 0.05, None),
    "Bastidor y equipos gris carbón": ((0.05, 0.05, 0.055, 1.0), 0.2, 0.60, None),
    "Goma y juntas": ((0.015, 0.015, 0.015, 1.0), 0.0, 0.80, None),
    "Acero inoxidable cepillado": ((0.62, 0.63, 0.64, 1.0), 0.95, 0.32, None),
    "Luz blanca cálida": ((1.0, 0.90, 0.70, 1.0), 0.0, 0.3, ((1.0, 0.88, 0.60), 8.0)),
    "Luz roja": ((0.7, 0.02, 0.02, 1.0), 0.0, 0.4, ((1.0, 0.05, 0.05), 4.0)),
    "Luz interior": ((1.0, 0.97, 0.90, 1.0), 0.0, 0.5, ((1.0, 0.95, 0.85), 4.0)),
    "Piso gris antideslizante": ((0.12, 0.12, 0.13, 1.0), 0.0, 0.85, None),
    "Panel interior marfil": ((0.62, 0.58, 0.48, 1.0), 0.0, 0.60, None),
    "Cabina oscura": ((0.03, 0.03, 0.035, 1.0), 0.0, 0.70, None),
}


def crear_materiales():
    out = {}
    for nombre, (col, met, rug, emi) in MATERIALES.items():
        m = bpy.data.materials.new(nombre)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rug
        if col[3] < 1.0:
            b.inputs["Alpha"].default_value = col[3]
            for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
                try:
                    setattr(m, attr, val)
                except (AttributeError, TypeError):
                    pass
            m.use_backface_culling = False
        if emi:
            b.inputs["Emission Color"].default_value = (*emi[0], 1.0)
            b.inputs["Emission Strength"].default_value = emi[1]
        out[nombre] = m
    return out


# ---------------------------------------------------------------- acumulador de geometría
class Malla:
    """Acumula caras por material y las vuelca en un objeto por material."""

    def __init__(self):
        self.bm = {}

    def _b(self, mat):
        if mat not in self.bm:
            self.bm[mat] = bmesh.new()
        return self.bm[mat]

    def poly(self, mat, pts, suave=False):
        b = self._b(mat)
        vs = [b.verts.new(p) for p in pts]
        try:
            f = b.faces.new(vs)
            f.smooth = suave
            return f
        except ValueError:
            return None

    def quad(self, mat, p0, p1, p2, p3):
        return self.poly(mat, (p0, p1, p2, p3))

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        q = self.quad
        q(mat, (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))
        q(mat, (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
        q(mat, (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0))
        q(mat, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
        q(mat, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        q(mat, (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))

    def cil(self, mat, centro, radio, largo, eje="y", segs=24, tapas=True, radio2=None):
        """Cilindro con eje x, y o z, centrado en `centro`."""
        cx, cy, cz = centro
        r2 = radio if radio2 is None else radio2
        h = largo / 2.0
        b = self._b(mat)

        def punto(a, r, t):
            u, v = math.cos(a) * r, math.sin(a) * r
            if eje == "y":
                return (cx + u, cy + t, cz + v)
            if eje == "x":
                return (cx + t, cy + u, cz + v)
            return (cx + u, cy + v, cz + t)

        ang = [2 * math.pi * i / segs for i in range(segs)]
        v0 = [b.verts.new(punto(a, radio, -h)) for a in ang]
        v1 = [b.verts.new(punto(a, r2, h)) for a in ang]
        creadas = []
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = b.faces.new((v0[i], v0[j], v1[j], v1[i]))
                f.smooth = True
                creadas.append(f)
            except ValueError:
                pass
        if tapas:
            for vs, rev in ((v0, True), (v1, False)):
                pts = [v.co.copy() for v in vs]
                if rev:
                    pts = pts[::-1]
                f = self.poly(mat, pts)
                if f is not None:
                    creadas.append(f)
        c = Vector(centro)
        for f in creadas:  # cada cara debe mirar hacia afuera del cilindro
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - c) < 0:
                f.normal_flip()

    def prisma_x(self, mat, perfil, x0, x1, tapas=True, mats_borde=None):
        """Extruye un polígono (y, z) antihorario a lo largo de x. mats_borde: {i: material} por arista."""
        area = sum(perfil[i][0] * perfil[(i + 1) % len(perfil)][1] - perfil[(i + 1) % len(perfil)][0] * perfil[i][1]
                   for i in range(len(perfil)))
        if area < 0:
            perfil = perfil[::-1]
        n = len(perfil)
        for i in range(n):
            j = (i + 1) % n
            (ya, za), (yb, zb) = perfil[i], perfil[j]
            m = (mats_borde or {}).get(i, mat)
            self.quad(m, (x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za))
        if tapas:
            cx = sum(p[0] for p in perfil) / n
            cz = sum(p[1] for p in perfil) / n
            for i in range(n):
                j = (i + 1) % n
                self.poly(mat, ((x1, cx, cz), (x1, perfil[i][0], perfil[i][1]), (x1, perfil[j][0], perfil[j][1])))
                self.poly(mat, ((x0, cx, cz), (x0, perfil[j][0], perfil[j][1]), (x0, perfil[i][0], perfil[i][1])))

    def anillo_a_anillo(self, anillo_a, anillo_b, mat_de_arista):
        """Une dos anillos de puntos 3D con el mismo número de vértices (a más atrás, b más adelante)."""
        n = len(anillo_a)
        for i in range(n):
            j = (i + 1) % n
            self.quad(mat_de_arista(i), anillo_a[i], anillo_a[j], anillo_b[j], anillo_b[i])

    def volcar(self, prefijo, materiales, coleccion):
        objs = []
        for mat, b in self.bm.items():
            if not b.faces:
                b.free()
                continue
            me = bpy.data.meshes.new(f"{prefijo}__{mat}")
            b.to_mesh(me)
            b.free()
            me.materials.append(materiales[mat])
            ob = bpy.data.objects.new(f"{prefijo}__{mat}", me)
            coleccion.objects.link(ob)
            objs.append(ob)
        self.bm = {}
        return objs


# ---------------------------------------------------------------- piezas del coche
NARANJA = "Pintura naranja exterior"
BLANCA = "Pintura blanca exterior"
PLATA = "Pintura plata exterior"
FALDON = "Faldón gris oscuro"
PUERTA = "Puerta gris"
PARABRISAS = "Parabrisas oscuro"
PANTALLA = "Pantalla de destino"
# bandas de la pintura (z inferior, z superior, material); se rebasa hacia arriba con la última banda
BANDAS = [(0.78, 0.98, "FALDON"), (0.98, 1.62, "PLATA"), (1.62, 9.0, "NARANJA")]
FRENTE = BLANCA  # pintura del frente y del costado de la cabina
BARRIDO = True   # franja naranja que sube en diagonal desde el mentón por el costado de la cabina
MARFIL = "Panel interior marfil"
ACERO = "Acero inoxidable cepillado"
GOMA = "Goma y juntas"
BASTIDOR = "Bastidor y equipos gris carbón"
CRISTAL = "Cristal azul gris transparente"
TECHO = "Techo gris claro"
PISO = "Piso gris antideslizante"
OSCURA = "Cabina oscura"
LUZ_B = "Luz blanca cálida"
LUZ_R = "Luz roja"
LUZ_I = "Luz interior"


def capa(m, x0, x1, y0, y1, z0, z1):
    """Caja de pintura exterior partida según las bandas de la librea."""
    for (b0, b1, nom) in BANDAS:
        a, b = max(z0, b0), min(z1, b1)
        if b - a > 1e-6:
            m.box(globals()[nom], x0, x1, y0, y1, a, b)


def muro(m, x0, x1, z0, z1):
    for s in (1, -1):
        capa(m, x0, x1, *sorted((s * (HC - 0.03), s * HC)), z0, z1)
        m.box(MARFIL, x0, x1, *sorted((s * 1.19, s * (HC - 0.03))), z0, z1)


def vidrio(m, x0, x1, z0, z1, y):
    s = 1 if y > 0 else -1
    if s > 0:
        m.quad(CRISTAL, (x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0))
    else:
        m.quad(CRISTAL, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))


def ventanas_bahia(m, x0, x1):
    """Pared con ventanas entre dos puertas (o entre puerta y extremo)."""
    largo = x1 - x0
    if largo < 0.3:
        return
    muro(m, x0, x1, 0.78, Z_V0)
    muro(m, x0, x1, Z_V1, Z_TOPE)
    rejillas(m, x0, x1)
    huecos = [(x0, x1)]
    if largo > 2.0:
        c = (x0 + x1) / 2
        muro(m, c - 0.06, c + 0.06, Z_V0, Z_V1)
        huecos = [(x0, c - 0.06), (c + 0.06, x1)]
    for (a, b) in huecos:
        for s in (1, -1):
            vidrio(m, a + 0.02, b - 0.02, Z_V0, Z_V1, s * 1.235)
            marco_hueco(m, a + 0.02, b - 0.02, Z_V0, Z_V1, s)


def marco_hueco(m, x0, x1, z0, z1, s, g=0.03):
    """Junta de goma alrededor de un hueco, apenas saliente de la pared."""
    y0, y1 = sorted((s * HC, s * ANCHO / 2))
    m.box(GOMA, x0 - g, x1 + g, y0, y1, z0 - g, z0)
    m.box(GOMA, x0 - g, x1 + g, y0, y1, z1, z1 + g)
    m.box(GOMA, x0 - g, x0, y0, y1, z0, z1)
    m.box(GOMA, x1, x1 + g, y0, y1, z0, z1)


def puerta(m, xc, semi=0.65, doble=True, con_muro=True):
    """Puerta de pasajeros (dos hojas, 1.3 m de paso) o de cabina (una hoja). Las hojas van en gris como en las fotos."""
    z_um, z_top = Z_PISO + 0.01, Z_PISO + 1.91  # umbral y borde superior (puerta de 1.9 m)
    if con_muro:
        muro(m, xc - semi, xc + semi, 0.78, z_um - 0.04)
        muro(m, xc - semi, xc + semi, z_top + 0.01, Z_TOPE)
    m.box(ACERO, xc - semi, xc + semi, -HC, HC, z_um - 0.04, z_um)  # umbral
    if doble:
        hojas = ((xc - semi + 0.015, xc - 0.01), (xc + 0.01, xc + semi - 0.015))
    else:
        hojas = ((xc - semi + 0.015, xc + semi - 0.015),)
    for s in (1, -1):
        y0, y1 = sorted((s * (HC - 0.043), s * (HC - 0.003)))
        for (a, b) in hojas:
            m.box(PUERTA, a, b, y0, y1, z_um, Z_V0)
            m.box(PUERTA, a, b, y0, y1, Z_V1, z_top)
            m.box(PUERTA, a, a + 0.07, y0, y1, Z_V0, Z_V1)
            m.box(PUERTA, b - 0.07, b, y0, y1, Z_V0, Z_V1)
            vidrio(m, a + 0.07, b - 0.07, Z_V0, Z_V1, s * 1.225)
            marco_hueco(m, a + 0.07, b - 0.07, Z_V0, Z_V1, s, g=0.02)
        if doble:
            m.box(GOMA, xc - 0.01, xc + 0.01, *sorted((s * 1.2, s * HC)), z_um, z_top)
        yy0, yy1 = sorted((s * HC, s * ANCHO / 2))
        m.box(GOMA, xc - semi - 0.03, xc - semi, yy0, yy1, z_um - 0.02, z_top + 0.03)
        m.box(GOMA, xc + semi, xc + semi + 0.03, yy0, yy1, z_um - 0.02, z_top + 0.03)
        m.box(GOMA, xc - semi - 0.03, xc + semi + 0.03, yy0, yy1, z_top, z_top + 0.03)


def rejillas(m, x0, x1):
    """Rejillas de ventilación bajas (bajo las ventanas) y altas (sobre ellas), como en las fotos de referencia."""
    if x1 - x0 < 1.0:
        return
    c = (x0 + x1) / 2
    for s in (1, -1):
        y0, y1 = sorted((s * HC, s * (HC + 0.004)))
        for k in range(5):
            z = 1.14 + 0.06 * k
            m.box(BASTIDOR, c - 0.35, c + 0.35, y0, y1, z, z + 0.028)
        for k in range(4):
            z = 3.02 + 0.06 * k
            m.box(BASTIDOR, c - 0.45, c + 0.45, y0, y1, z, z + 0.03)


def flanco_cabina(m, x0, x1, xp0, xp1):
    """Costado de la cabina entre la mampara (x0) y la nariz (x1). Con BARRIDO, blanco con la franja naranja que sube
    en diagonal desde el mentón del frente hacia la zona de ventanas y gris plata debajo de ella (fotos de referencia).
    Se arma por columnas de unos 12 cm para curvar el borde. El hueco de la puerta (xp0..xp1) se deja libre."""
    z_um, z_top = Z_PISO + 0.01, Z_PISO + 1.91
    cortes = sorted({x0, xp0, xp1, x1})
    cols = []
    for (sa, sb) in zip(cortes, cortes[1:]):
        n = max(1, int(math.ceil((sb - sa) / 0.025)))
        cols += [(sa + (sb - sa) * k / n, sa + (sb - sa) * (k + 1) / n) for k in range(n)]
    for (xa, xb) in cols:
        u = ((xa + xb) / 2 - x0) / (x1 - x0)  # 0 junto a la mampara, 1 junto a la nariz
        if BARRIDO:
            z_lo = 0.98 + 0.64 * (1 - u) ** 1.4
            z_hi = z_lo + 0.16 + 1.56 * (1 - u) ** 2.2
            bandas = [(0.78, 0.98, FALDON), (0.98, z_lo, PLATA), (z_lo, z_hi, NARANJA), (z_hi, 9.0, FRENTE)]
        else:
            bandas = [(b0, b1, globals()[nom]) for (b0, b1, nom) in BANDAS]
        en_hueco = xa >= xp0 - 1e-9 and xb <= xp1 + 1e-9
        tramos = [(0.78, z_um - 0.04), (z_top + 0.01, Z_TOPE)] if en_hueco else [(0.78, Z_TOPE)]
        for (za, zb) in tramos:
            for (b0, b1, mat) in bandas:
                a, b = max(za, b0), min(zb, b1)
                if b - a > 1e-6:
                    for s in (1, -1):
                        m.box(mat, xa, xb, *sorted((s * (HC - 0.03), s * HC)), a, b)
            for s in (1, -1):
                m.box(MARFIL, xa, xb, *sorted((s * 1.19, s * (HC - 0.03))), za, zb)


def bogie(m, xc):
    # llantas neumáticas, cubos, ruedas de acero interiores, ejes, bastidor, guías y zapatas
    for ax in (-1.0, 1.0):
        for s in (1, -1):
            m.cil(GOMA, (xc + ax, s * 1.02, R_LLANTA), R_LLANTA, 0.215, "y", 28)
            m.cil(ACERO, (xc + ax, s * 1.02, R_LLANTA), 0.23, 0.235, "y", 16)
            m.cil(BASTIDOR, (xc + ax, s * 0.7175, 0.36), 0.33, 0.12, "y", 20)
            m.cil(BASTIDOR, (xc + ax, s * 0.66, 0.36), 0.36, 0.02, "y", 20)
        m.cil(BASTIDOR, (xc + ax, 0.0, R_LLANTA), 0.07, 2.04, "y", 12)
    for s in (1, -1):
        m.box(BASTIDOR, xc - 1.70, xc + 1.70, *sorted((s * 0.50, s * 0.64)), 0.52, 0.74)
        m.cil(GOMA, (xc, s * 0.78, 0.95), 0.16, 0.30, "z", 18)
        for ex in (-1.62, 1.62):
            m.box(BASTIDOR, xc + ex - 0.06, xc + ex + 0.06, *sorted((s * 0.60, s * 1.12)), 0.40, 0.46)
            m.cil(BASTIDOR, (xc + ex, s * 1.115, 0.43), 0.13, 0.12, "z", 14)
        m.box(BASTIDOR, xc + 1.74, xc + 1.88, *sorted((s * 1.08, s * 1.22)), 0.28, 0.34)
        m.box(BASTIDOR, xc - 1.88, xc - 1.74, *sorted((s * 1.08, s * 1.22)), 0.28, 0.34)
    for ax in (-1.0, 1.0):
        m.box(BASTIDOR, xc + ax - 0.09, xc + ax + 0.09, -0.62, 0.62, 0.60, 0.72)
    m.box(BASTIDOR, xc - 0.55, xc + 0.55, -0.50, 0.50, 0.66, 1.00)


def fuelle(m, x_extremo, d):
    """Mitad de fuelle (0.15 m) hacia el lado d (+1/-1) a partir del extremo de la caja."""
    xa, xb = (x_extremo, x_extremo + d * G / 2)
    m.box(GOMA, xa, xb, -1.19, 1.19, Z_TOPE - 0.03, Z_TOPE + 0.01)
    m.box(GOMA, xa, xb, -1.19, 1.19, Z_PISO - 0.03, Z_PISO + 0.01)
    for s in (1, -1):
        m.box(GOMA, xa, xb, *sorted((s * 1.15, s * 1.19)), Z_PISO + 0.01, Z_TOPE - 0.03)


def equipo_bajo_caja(m, tipo):
    zt = Z_PISO - 0.11  # cara inferior del bastidor
    if tipo == "M":
        m.box(BASTIDOR, -3.9, -1.1, -0.60, 0.60, 0.50, zt)
        m.box(BASTIDOR, 1.1, 3.9, -0.60, 0.60, 0.50, zt)
        m.cil(BASTIDOR, (0.0, 0.85, 0.82), 0.15, 1.7, "x", 14)
        m.cil(BASTIDOR, (0.0, -0.85, 0.82), 0.15, 1.7, "x", 14)
    elif tipo == "R":
        m.box(BASTIDOR, -3.2, -0.6, 0.05, 0.95, 0.52, zt)
        m.box(BASTIDOR, 0.6, 3.2, -0.95, -0.05, 0.52, zt)
        m.box(BASTIDOR, -0.4, 0.4, -0.45, 0.45, 0.55, zt)
        m.cil(BASTIDOR, (0.0, 0.85, 0.82), 0.14, 1.9, "x", 14)
    elif tipo == "PR":  # ilustrativo: las fuentes no dicen qué equipo lleva
        m.box(BASTIDOR, -3.6, -1.4, -0.70, 0.70, 0.50, zt)
        m.box(BASTIDOR, 1.2, 3.4, -0.95, -0.05, 0.52, zt)
        m.box(BASTIDOR, 1.2, 3.4, 0.05, 0.95, 0.60, zt)
        m.cil(BASTIDOR, (-0.2, 0.0, 0.80), 0.22, 1.4, "y", 16)
    else:  # Mc
        m.box(BASTIDOR, -3.9, -1.3, -0.60, 0.60, 0.50, zt)
        m.box(BASTIDOR, 1.3, 3.5, 0.05, 0.95, 0.52, zt)
        m.cil(BASTIDOR, (0.0, -0.85, 0.82), 0.15, 1.7, "x", 14)


def interior_bahia(m, x0, x1):
    if x1 - x0 < 0.7:
        return
    # 36 asientos por coche (Vía Libre): unos 18 por lado, a 0.45 m por plaza, 4 como máximo por bahía
    plazas = min(4, int((x1 - x0 - 0.16) / 0.45))
    largo = plazas * 0.45
    xa = (x0 + x1) / 2 - largo / 2
    xb = xa + largo
    for s in (1, -1):
        m.box(BASTIDOR, xa, xb, *sorted((s * 0.80, s * 1.19)), Z_PISO, Z_PISO + 0.38)
        m.box(ACERO, xa, xb, *sorted((s * 0.74, s * 1.19)), Z_PISO + 0.38, Z_PISO + 0.42)


# Nariz de la cabina: anillos con la sección de la caja, cada vez más angostos y con el plano del frente ladeado
# (parabrisas inclinado). Valores medidos a ojo sobre las fotos de referencia: no son cotas.
TAN_RAKE = 0.28  # tangente de la inclinación del frente respecto de la vertical (unos 16 grados)
# (t a lo largo de la nariz, semiancho relativo, altura del techo, peso del ladeo)
ANILLOS_NARIZ = [(0.00, 1.000, 3.590, 0.00), (0.25, 0.995, 3.585, 0.10), (0.50, 0.980, 3.570, 0.35),
                 (0.70, 0.955, 3.545, 0.60), (0.85, 0.920, 3.500, 0.80), (0.95, 0.885, 3.430, 0.95),
                 (1.00, 0.840, 3.300, 1.00)]
_MITAD_N = [(1.15, 0.78), (HC, 0.90), (HC, 1.14), (HC, Z_TOPE), (1.21, 3.40), (1.06, 3.49), (0.76, 3.555),
            (0.36, 3.585), (0.0, 3.59)]
PERFIL_N = _MITAD_N + [(-y, z) for (y, z) in reversed(_MITAD_N[:-1])]  # 17 puntos; el 1 y el 2 limitan el mentón naranja


def anillo_nariz(x_base, sy, ztop, w):
    zb = 0.78
    k = (ztop - zb) / (3.59 - zb)
    pts = []
    for (y, z) in PERFIL_N:
        zz = zb + (z - zb) * k
        pts.append((x_base - w * (zz - zb) * TAN_RAKE, y * sy, zz))
    return pts


def mat_arista_nariz(i):
    j = (i + 1) % len(PERFIL_N)
    z0, z1 = PERFIL_N[i][1], PERFIL_N[j][1]
    zm = (z0 + z1) / 2
    if z0 == z1:
        return FALDON if z0 < 1.0 else TECHO
    if zm < 0.90:
        return FALDON
    if zm < 1.14:
        return NARANJA
    return TECHO if zm >= Z_TOPE else FRENTE


def poly_hacia(m, mat, pts, d):
    """Polígono cuya normal apunta hacia el vector d (fórmula de Newell)."""
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(pts)):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    if n.dot(Vector(d)) < 0:
        pts = list(pts)[::-1]
    return m.poly(mat, pts)


def rect_redondeado(y0, y1, z0, z1, r, seg=4):
    pts = []
    for (cy, cz, a0) in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)):
        for k in range(seg + 1):
            ang = math.radians(a0 + 90 * k / seg)
            pts.append((cy + r * math.cos(ang), cz + r * math.sin(ang)))
    return pts


def construir_coche(tipo, materiales, col):
    cab = tipo == "Mc"
    m = Malla()
    x_r = -(P / 2 - G / 2)
    x_f = P / 2 if cab else (P / 2 - G / 2)
    x_nariz = x_f - 1.8
    x_mamp = 3.75  # mampara de la cabina
    puertas = [-6.0, -2.0, 2.0] if cab else [-6.0, -2.0, 2.0, 6.0]
    x_fin_pas = x_mamp if cab else x_f
    x_caja_f = x_nariz if cab else x_f

    # límites de bahías
    lim = [x_r]
    for d in puertas:
        lim += [d - 0.65, d + 0.65]
    lim.append(x_fin_pas)
    bahias = [(lim[i], lim[i + 1]) for i in range(0, len(lim), 2)]
    for (a, b) in bahias:
        ventanas_bahia(m, a, b)
        interior_bahia(m, a, b)
    for d in puertas:
        puerta(m, d)
        for s in (1, -1):
            m.cil(ACERO, (d, s * 0.55, (Z_PISO + Z_RIEL) / 2), 0.02, Z_RIEL - Z_PISO, "z", 10)
    for s in (1, -1):
        m.cil(ACERO, ((x_r + x_fin_pas) / 2, s * 0.55, Z_RIEL), 0.02, (x_fin_pas - x_r) - 0.6, "x", 10)

    # zona de cabina
    if cab:
        x_pc = 4.45  # puerta de la cabina, de una hoja (posición supuesta)
        flanco_cabina(m, x_mamp, x_nariz, x_pc - 0.38, x_pc + 0.38)
        puerta(m, x_pc, semi=0.38, doble=False, con_muro=False)
        # mampara con puerta de paso
        m.box(MARFIL, x_mamp, x_mamp + 0.05, -1.19, -0.45, Z_PISO, Z_TECHO_INT)
        m.box(MARFIL, x_mamp, x_mamp + 0.05, 0.20, 1.19, Z_PISO, Z_TECHO_INT)
        m.box(MARFIL, x_mamp, x_mamp + 0.05, -0.45, 0.20, Z_V1, Z_TECHO_INT)
        m.box(PISO, x_mamp, x_f - 0.35, -1.19, 1.19, Z_PISO - 0.08, Z_PISO)
        m.box(OSCURA, x_f - 1.45, x_f - 1.05, -0.85, 0.85, Z_PISO, Z_PISO + 0.40)
        m.box(OSCURA, x_f - 2.7, x_f - 2.2, -0.45, 0.05, Z_PISO, Z_PISO + 0.55)

    for sg in (1, -1):
        m.box(BASTIDOR, x_r, x_caja_f, *sorted((sg * (HC - 0.008), sg * HC)), 0.78, 0.86)
    # piso, bastidor, techo interior
    m.box(PISO, x_r, x_fin_pas, -1.19, 1.19, Z_PISO - 0.08, Z_PISO)
    m.box(BASTIDOR, x_r, x_caja_f, -1.10, 1.10, Z_PISO - 0.11, Z_PISO - 0.08)
    m.box(MARFIL, x_r, x_fin_pas, -1.19, 1.19, Z_TECHO_INT - 0.03, Z_TECHO_INT)
    m.box(LUZ_I, x_r + 0.6, x_fin_pas - 0.6, -0.12, 0.12, Z_TECHO_INT - 0.04, Z_TECHO_INT - 0.03)

    # techo (prisma entre el techo interior y el arco)
    arco = PERFIL[2:13]
    techo_perfil = [(y, z) for (y, z) in arco]
    m.prisma_x(TECHO, techo_perfil, x_r, x_caja_f)
    m.box(TECHO, x_r + 1.0, x_caja_f - 1.0, -0.5, 0.5, PERFIL[7][1], ALTO)

    equipo_bajo_caja(m, tipo)
    for xb in (-X_BOGIE, X_BOGIE):
        bogie(m, xb)

    # fuelles en los extremos con pasillo
    fuelle(m, x_r, -1)
    if not cab:
        fuelle(m, x_f, +1)

    if cab:
        x_cara = x_f - 0.12  # la cara del frente queda 12 cm atrás: defensa y faros sobresalen sin pasar de x_f
        anillos = [anillo_nariz(x_nariz + t * (x_cara - x_nariz), sy, zt, w) for (t, sy, zt, w) in ANILLOS_NARIZ]
        for (ra, rb) in zip(anillos, anillos[1:]):
            m.anillo_a_anillo(ra, rb, mat_arista_nariz)
        # cara del frente: abanico desde el centro del último anillo
        r = anillos[-1]
        cx = sum(p[0] for p in r) / len(r)
        cy = sum(p[1] for p in r) / len(r)
        cz = sum(p[2] for p in r) / len(r)
        for i in range(len(r)):
            poly_hacia(m, FRENTE, ((cx, cy, cz), r[i], r[(i + 1) % len(r)]), (1.0, 0.0, 0.0))

        cn = 1.0 / math.sqrt(1.0 + TAN_RAKE ** 2)  # normal del plano del frente: (cn, 0, cn * TAN_RAKE)

        def sobre(p, d):
            """Punto p desplazado d metros sobre la cara del frente, hacia afuera."""
            return (p[0] + d * cn, p[1], p[2] + d * cn * TAN_RAKE)

        def cara(y, z, d):
            return sobre((x_cara - (z - 0.78) * TAN_RAKE, y, z), d)

        n_f = (1.0, 0.0, TAN_RAKE)
        # mentón naranja y faldón oscuro en la parte baja de la cara
        poly_hacia(m, NARANJA, [sobre(r[k], 0.003) for k in (1, 2, 14, 15)], n_f)
        poly_hacia(m, FALDON, [sobre(r[k], 0.003) for k in (0, 1, 15, 16)], n_f)
        # parabrisas: marco negro, luna oscura y pantalla de destino roja arriba
        for (mat, (y0, y1, z0, z1, rr), d) in ((OSCURA, (-0.96, 0.96, 1.62, 3.04, 0.26), 0.004),
                                                (PARABRISAS, (-0.91, 0.91, 1.68, 2.99, 0.22), 0.008),
                                                (PANTALLA, (-0.52, 0.52, 2.80, 2.92, 0.02), 0.012)):
            pts = [cara(y, z, d) for (y, z) in rect_redondeado(y0, y1, z0, z1, rr, 4 if rr > 0.05 else 2)]
            poly_hacia(m, mat, pts, n_f)
        # faros circulares grandes con aro de acero (en las fotos son lo más visible de la cara)
        zf = 1.30
        xf = x_cara - (zf - 0.78) * TAN_RAKE
        for s in (1, -1):
            m.cil(ACERO, (xf + 0.010, s * 0.66, zf), 0.14, 0.09, "x", 28)
            m.cil(LUZ_B, (xf + 0.025, s * 0.66, zf), 0.095, 0.09, "x", 24)
        # defensa oscura y enganche bajo la cara; todo dentro de x_f para no pasar el largo publicado
        m.box(FALDON, x_cara - 0.05, x_f, -0.92, 0.92, 0.52, 0.80)
        m.cil(GOMA, (x_f - 0.08, 0.0, 0.66), 0.14, 0.16, "x", 20)

    return m


# ---------------------------------------------------------------- escena
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def colecciones():
    escena = bpy.context.scene.collection
    res = {}
    for n in ("NM02_Mc", "NM02_M", "NM02_R", "NM02_PR", "NM02_tren_9_coches", "Entorno_render"):
        c = bpy.data.collections.new(n)
        escena.children.link(c)
        res[n] = c
    return res


def armar_tren(cols, objs_por_tipo):
    padre_total = bpy.data.objects.new("NM02_tren", None)
    cols["NM02_tren_9_coches"].objects.link(padre_total)
    huecos = []
    for i, tipo in enumerate(COMPOSICION):
        xc = (4 - i) * P
        e = bpy.data.objects.new(f"Coche_{i + 1}_{tipo}", None)
        e["nm02_tipo_coche"] = tipo
        e["nm02_numero_en_tren"] = i + 1
        cols["NM02_tren_9_coches"].objects.link(e)
        e.parent = padre_total
        e.location = (xc, 0.0, 0.0)
        if i == N_COCHES - 1:
            e.rotation_euler = (0.0, 0.0, math.pi)  # cabina trasera mira hacia atrás
        for ob in objs_por_tipo[tipo]:
            c = ob.copy()  # comparte la malla
            c.name = f"{e.name}__{ob.name.split('__', 1)[1]}"
            cols["NM02_tren_9_coches"].objects.link(c)
            c.parent = e
        huecos.append(e)
    return padre_total


def caja_mundo(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        if ob.type != "MESH":
            continue
        for v in ob.bound_box:
            w = ob.matrix_world @ Vector(v)
            mn = Vector((min(mn[k], w[k]) for k in range(3)))
            mx = Vector((max(mx[k], w[k]) for k in range(3)))
    return mn, mx


def triangulos(objs):
    t = 0
    for ob in objs:
        if ob.type == "MESH":
            t += sum(max(len(p.vertices) - 2, 0) for p in ob.data.polygons)
    return t


def exportar(ruta, objs):
    import addon_utils
    try:
        addon_utils.enable("io_scene_gltf2")
    except Exception:
        pass
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=ruta, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=True, export_materials="EXPORT", export_cameras=False, export_lights=False,
        export_extras=True,
    )


# ---------------------------------------------------------------- entorno y renders
def entorno(cols, materiales):
    m = Malla()
    # suelo, rieles, caminos de rodadura y barras guía en la longitud del tren
    L = 200.0
    m.box("Piso gris antideslizante", -L, L, -6.0, 6.0, -0.40, -0.12)
    for s in (1, -1):
        m.box("Acero inoxidable cepillado", -L, L, *sorted((s * 0.70, s * 0.745)), -0.12, -0.0)
        m.box("Techo gris claro", -L, L, *sorted((s * 0.86, s * 1.18)), -0.12, 0.0)
        if s > 0:  # solo del lado lejano a las cámaras: contexto de render, no va en los GLB
            m.box("Bastidor y equipos gris carbón", -L, L, *sorted((s * 1.26, s * 1.30)), 0.15, 0.50)
    objs = m.volcar("Entorno", materiales, cols["Entorno_render"])
    return objs


def preparar_render(res=(1280, 720), muestras=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = muestras
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.exposure = -0.35
        # AgX apaga el naranja; las fotos de referencia lo muestran saturado, así que se prueba un aspecto con más contraste
        for look in ("AgX - Punchy", "Punchy", "AgX - High Contrast"):
            try:
                sc.view_settings.look = look
                print("aspecto de color:", look)
                break
            except (TypeError, ValueError):
                continue
    except Exception:
        pass
    w = bpy.data.worlds.new("Cielo")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    fondo = nt.nodes["Background"]
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for tipo in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
            try:
                sky.sky_type = tipo
                break
            except TypeError:
                continue
        sky.sun_elevation = math.radians(38)
        sky.sun_rotation = math.radians(130)
        nt.links.new(sky.outputs["Color"], fondo.inputs["Color"])
        try:
            sky.sun_disc = False
        except Exception:
            pass
        fondo.inputs["Strength"].default_value = 0.45
    except Exception:
        fondo.inputs["Color"].default_value = (0.55, 0.65, 0.8, 1)
        fondo.inputs["Strength"].default_value = 1.2
    sol = bpy.data.lights.new("Sol", "SUN")
    sol.energy = 3.0
    sol.angle = math.radians(2.0)
    so = bpy.data.objects.new("Sol", sol)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(20))
    return sc


def camara(nombre, loc, objetivo, lente=35.0, ortho=None):
    cam = bpy.data.cameras.new(nombre)
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    else:
        cam.lens = lente
    cam.clip_end = 500.0
    co = bpy.data.objects.new(nombre, cam)
    bpy.context.scene.collection.objects.link(co)
    co.location = Vector(loc)
    d = Vector(objetivo) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return co


def luz_area(nombre, loc, energia, tam):
    l = bpy.data.lights.new(nombre, "AREA")
    l.energy = energia
    l.size = tam
    o = bpy.data.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(loc)
    o.rotation_euler = (0, 0, 0)
    return o


VISTAS = {
    1: ("01_frente_cabina_motriz", dict(loc=(P * 4 + 8.4 + 7.5, -7.0, 2.1), obj=(P * 4 + 2.0, 0.0, 2.0), lente=32, res=(1400, 800))),
    2: ("02_tren_completo_costado", dict(loc=(0.0, -90.0, 1.8), obj=(0.0, 0.0, 1.8), ortho=158.0, res=(3600, 260))),
    3: ("03_coche_Mc_costado", dict(loc=(P * 4, -40.0, 1.8), obj=(P * 4, 0.0, 1.8), ortho=19.0, res=(1900, 420))),
    4: ("04_coche_M_costado", dict(loc=(P * 2, -40.0, 1.8), obj=(P * 2, 0.0, 1.8), ortho=19.0, res=(1900, 420))),
    5: ("05_coche_R_costado", dict(loc=(P * 3, -40.0, 1.8), obj=(P * 3, 0.0, 1.8), ortho=19.0, res=(1900, 420))),
    9: ("09_coche_PR_costado", dict(loc=(0.0, -40.0, 1.8), obj=(0.0, 0.0, 1.8), ortho=19.0, res=(1900, 420))),
    6: ("06_interior_coche_M", dict(loc=(P * 2 - 7.6, 0.0, 2.75), obj=(P * 2 + 6.0, 0.0, 2.50), lente=22, res=(1400, 800))),
    7: ("07_bogie", dict(loc=(P * 2 - X_BOGIE + 3.2, -3.6, 1.4), obj=(P * 2 - X_BOGIE, -0.9, 0.7), lente=45, res=(1400, 800))),
    8: ("08_tres_cuartos_trasero", dict(loc=(P * 2 - 14.0, -9.5, 2.8), obj=(P * 2 + 2.0, 0.0, 1.9), lente=30, res=(1400, 800))),
}


def renderizar(salida, vistas, muestras):
    os.makedirs(os.path.join(salida, "renders"), exist_ok=True)
    sc = bpy.context.scene
    for k in vistas:
        nombre, cfg = VISTAS[k]
        # las vistas de costado exigen quitar el sol rasante: luz de relleno suave
        co = camara(nombre, cfg["loc"], cfg["obj"], cfg.get("lente", 35.0), cfg.get("ortho"))
        sc.camera = co
        sc.render.resolution_x, sc.render.resolution_y = cfg["res"]
        sc.cycles.samples = muestras
        extra = None
        if k == 6:
            extra = luz_area("Relleno_interior", (P * 2, 0.0, 3.25), 600, 2.0)
        sc.render.filepath = os.path.abspath(os.path.join(salida, "renders", nombre + ".png"))
        bpy.ops.render.render(write_still=True)
        print("render", nombre, flush=True)
        if extra:
            bpy.data.objects.remove(extra)


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="assets-source/nm02_linea2")
    ap.add_argument("--vistas", default="1,2,3,4,5,6,7,8,9")
    ap.add_argument("--muestras", type=int, default=48)
    ap.add_argument("--librea", choices=("referencia", "blanca", "naranja"), default="referencia",
                    help="referencia: pintura vista en las fotos que aportó la persona usuaria (cabina blanca, banda naranja, "
                         "parte baja plata); blanca: carrocería blanca con franja naranja (ficha de Wikipedia en español); "
                         "naranja: todo naranja")
    ap.add_argument("--sin-render", action="store_true")
    ap.add_argument("--sin-blend", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    global BLANCA, FALDON, BANDAS, FRENTE, PUERTA, BARRIDO
    if a.librea in ("naranja", "blanca"):
        BARRIDO = False
        BANDAS = [(0.78, 1.10, "FALDON"), (1.10, 1.42, "BLANCA"), (1.42, 1.68, "NARANJA"), (1.68, 9.0, "BLANCA")]
        if a.librea == "naranja":
            BLANCA = FALDON = FRENTE = PUERTA = NARANJA
        else:
            PUERTA = BLANCA

    limpiar()
    materiales = crear_materiales()
    cols = colecciones()

    objs_por_tipo = {}
    for tipo in ("Mc", "M", "R", "PR"):
        m = construir_coche(tipo, materiales, cols[f"NM02_{tipo}"])
        objs_por_tipo[tipo] = m.volcar(f"NM02_{tipo}", materiales, cols[f"NM02_{tipo}"])
        for ob in objs_por_tipo[tipo]:
            ob["nm02_tipo_coche"] = tipo
    padre = armar_tren(cols, objs_por_tipo)
    bpy.context.view_layer.update()

    resumen = {
        "modelo": "NM-02 (Línea 2, Metro CDMX), modelo educativo",
        "generador": "scripts/build-nm02-linea2.py con bpy " + bpy.app.version_string,
        "unidades": "metros; X = largo (frente de cabina en +X), Y = ancho, Z = arriba; GLB con Y arriba",
        "cotas_publicas": {"largo_tren_m": LARGO_TREN, "ancho_m": ANCHO, "alto_m": ALTO, "coches": N_COCHES,
                           "composicion": "+".join(COMPOSICION), "bogies_por_coche": 2,
                           "altura_piso_m": Z_PISO, "altura_interior_m": 2.14, "puerta_alto_m": 1.9, "puerta_paso_libre_m": 1.3,
                           "librea_modelo": a.librea},
        "supuestos_de_modelado": SUPUESTOS,
        "fuentes": FUENTES,
        "coches": {},
    }
    # medidas
    todos_tren = [o for o in cols["NM02_tren_9_coches"].all_objects]
    mn, mx = caja_mundo(todos_tren)
    resumen["medidas_modelo_tren_m"] = {
        "largo": round(mx.x - mn.x, 3), "ancho": round(mx.y - mn.y, 3), "alto": round(mx.z - mn.z, 3),
        "z_minimo": round(mn.z, 3), "triangulos": triangulos(todos_tren),
    }
    for tipo in ("Mc", "M", "R", "PR"):
        mn1, mx1 = caja_mundo(objs_por_tipo[tipo])
        resumen["coches"][tipo] = {
            "largo_m": round(mx1.x - mn1.x, 3), "ancho_m": round(mx1.y - mn1.y, 3), "alto_m": round(mx1.z - mn1.z, 3),
            "triangulos": triangulos(objs_por_tipo[tipo]), "objetos": len(objs_por_tipo[tipo]),
        }
    print(json.dumps(resumen["medidas_modelo_tren_m"], indent=1), flush=True)

    # exportaciones: un GLB por tipo de coche y uno del tren completo
    for tipo in ("Mc", "M", "R", "PR"):
        exportar(os.path.abspath(os.path.join(a.salida, f"NM02_{tipo}.glb")), objs_por_tipo[tipo])
    exportar(os.path.abspath(os.path.join(a.salida, "NM02_tren_9_coches.glb")), todos_tren)
    for nm in ("NM02_Mc", "NM02_M", "NM02_R", "NM02_PR", "NM02_tren_9_coches"):
        resumen.setdefault("archivos", []).append(nm + ".glb")
    with open(os.path.join(a.salida, "NM02_modelo.json"), "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # biblioteca de tipos de coche: fila aparte (y = +12, +16, +20 m) para que no se solape con el tren armado
    for k, tipo in enumerate(("Mc", "M", "R", "PR")):
        for ob in objs_por_tipo[tipo]:
            ob.location.y = 12.0 + 4.0 * k
            ob.hide_render = True
    if not a.sin_render:
        entorno(cols, materiales)
        preparar_render(muestras=a.muestras)
        renderizar(a.salida, [int(x) for x in a.vistas.split(",") if x], a.muestras)
    if not a.sin_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(a.salida, "NM02_linea2.blend")))


if __name__ == "__main__":
    main()
