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
import contextlib
import json
import math
import os
import sys

import bpy  # debe ir primero: añade bmesh y mathutils a sys.path
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402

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
Z_V0, Z_V1 = 2.05, 2.90        # borde inferior y superior de las ventanas fijas (medido de las fotos: alféizar a la altura donde acaba la parte plata)
Z_TOPE = 3.34                  # remate de la pared recta antes del arco; el prisma del techo se cierra con una cuerda a esta altura
Z_RIEL = 3.00                  # pasamanos horizontal
X_BOGIE = 5.70                 # distancia del centro del coche al centro de cada bogie
R_LLANTA = 0.44                # radio de la llanta neumática
SUPUESTOS = [
    "Largo de coche = 150.9 m / 9 (promedio); la cabina es 0.15 m más larga por el lado del frente.",
    "Separación entre cajas 0.30 m cubierta por fuelle de goma.",
    "Piso a 1.20 m del plano de rodadura (CAF y Bombardier); techo interior plano a 3.34 m (altura interior publicada de 2.14 m); techo exterior máximo 3.60 m.",
    "Ancho de caja 2.52 m (CAF y Bombardier, por Vía Libre); la ficha en inglés de Wikipedia da 2.5 m.",
    "Puertas: 4 por lado en coches M, R y PR y 3 por lado en el Mc (más la puerta de cabina de una hoja); paso libre de 1.30 m y 1.9 m de alto (publicados), dos hojas deslizantes que son nodos propios (Puerta_S±1_n_Hoja_±1, origen en el centro de la hoja). La cantidad por coche y su reparto son supuestos.",
    "Ventanas: una fija de 1.20 m de ancho por tramo entre puertas, con marco gris claro de 4.5 cm de esquinas redondeadas por fuera y por dentro, un travesaño a un 42 % de la altura contado desde arriba, junta de goma oscura por fuera, moldura oscura por dentro y cristal tintado semitransparente hundido 1.8 cm (las fotos las muestran así), rejillas de ventilación altas pintadas de naranja (dos en el tramo trasero largo del Mc), con alféizar a 2.05 m y borde alto a 2.90 m; ventana de las hojas de puerta de 1.80 a 3.02 m, con esquinas redondeadas y junta de goma. Reparto medido a ojo sobre las fotos que aportó la persona usuaria (alternan puerta, ventana, puerta), sin cotas.",
    "Pintura por defecto (--librea referencia), tomada de las fotos y capturas aportadas: cabina blanca, mentón naranja que sube en diagonal por el costado hasta la banda de ventanas, parte baja gris plata hasta el alféizar (z = 2.0 m), banda naranja desde ahí hasta el techo, puertas gris oscuro, faldón gris oscuro. Los tonos y proporciones se midieron a ojo; la ficha en español de Wikipedia describe otra pintura (blanca con franja naranja), que queda como --librea blanca. Con --librea naranja sale todo naranja. Los colores base del naranja (251, 122, 5 en la foto mejor iluminada), el gris plata (186, 191, 196) y el blanco se ajustaron midiendo las fotos aportadas; la iluminación de estudio de los renders no es la de las fotos, así que los tonos no coinciden píxel a píxel.",
    "Cuatro tipos de coche: Mc, M, R y PR. Las fuentes dan la posición del PR (coche 5) y que pesa algo más que el R, pero no su equipo; el equipo bajo caja del PR es ilustrativo.",
    "Bogies: dos por coche a ±5.70 m, base de ejes 2.0 m, llanta de 0.88 m de diámetro y 0.215 m de ancho. Neumático con flancos nervados, ranuras y tacos en las dos bandas exteriores (esquinas duras sin bisel); rin con labio, disco hundido, plato, cubo con tapa abombada, diez tuercas hexagonales con arandela y válvula; rueda de acero de emergencia sobre el riel con pestaña interior y nervios; discos de freno con cubo y tornillos, pinzas de dos cachetes con pistones y manguera; eje con cajas de rodamiento y trenza a tierra; reductor con carcasa nervada, caja de engranes con tapa, respiradero y tapón de drenaje; larguero en doble T con nervios; cuatro suspensiones neumáticas con fuelle de dos pliegues, anillo central y conexión de aire; amortiguadores inclinados; barra estabilizadora; motor central de tracción con aletas, tapas de extremo con tornillos, caja de bornes con prensaestopas y cables, pies atornillados, caja de sensor y un cardán corto con bridas hacia cada reductor; ruedas guía con neumático; zapatas colectoras con aislador de faldones y placa de desgaste. Todo ilustrativo: no hay planos públicos del bogie, y el reparto del motor, los reductores y los cardanes es una decisión de modelado, no el arreglo real.",
    "Interiores (undécima pasada): sobre cada puerta, por dentro, una pantalla de aviso (matriz de puntos ámbar sin texto) con dos lámparas rojas de cierre, una línea amarilla de seguridad en el piso a lo largo del hueco y dos altavoces redondos en el techo. Son decisiones de modelado ilustrativas: no salen de las fotos del interior ni de planos.",
    "Paredes (décima pasada): juntas verticales de chapa cada 1.33 m (la separación de las columnas de tono de la pintura), por fuera una tira oscura y por dentro un tapajuntas de metal con dos tornillos; dos nervios horizontales y un borde de acero en el faldón; una tapa de inspección con cuatro tornillos y cierre de cuarto de vuelta bajo cada rejilla baja; canaleta blanca con su junta oscura bajo el borde del techo; zócalo de metal en el panel interior. Todo queda dentro de los 7 mm que las jambas y los marcos ya sobresalen de la pared (ancho total 2.52 m). Posiciones, tamaños y cantidad inventados a ojo sobre las fotos aportadas (que no muestran ese detalle de cerca): son ilustrativos.",
    "Equipo bajo caja (cajas con lamas, tanques con cinchas, tuberías, cables, placas de precaución) ilustrativo y distinto por tipo de coche; no es el reparto real.",
    "Frente de cabina: máscara negra con parabrisas amplio inclinado unos 9 grados, junta de goma y marco gris saliente, pantalla de destino roja en marco saliente, dos limpiaparabrisas en 3D (pivote, brazo de acero y escobilla de goma) en reposo, un labio gris plata saliente (dos óvalos unidos por la franja baja, con ranura oscura alrededor, como en las fotos) con dos faros por óvalo (aro oscuro, bisel de acero, lente abombada gris apagada, reflector y en los grandes ocho puntos LED), sin placa de número, mentón naranja, defensa oscura con rejillas laterales, tornillería, orejas de remolque y delantal, enganche con funda acanalada y brida atornillada, topes de goma, triángulo amarillo con borde negro, mangueras de aire con cabeza y cable eléctrico, borde negro serigrafiado en la luna, juntas bajo los óvalos y boquillas del lavaparabrisas. Cabina de unos 2.7 m. Radios, inclinación, posiciones y todo el detalle fino medidos o inventados a ojo sobre las fotos, no es un calco.",
    "Acabados: pintura con barniz fuerte (capa de 0.5 a 0.65 de brillo con rugosidad baja), acero y pasamanos más pulidos, cristales casi lisos, caja de guía de acero sobre cada puerta, manija en la hoja de la puerta de cabina, dos nervaduras de canaleta a lo largo del techo. La pintura naranja, blanca y plata lleva además texturas procedurales (ondulación suave de la chapa, moteado de tono, vetas de lluvia y ensuciado hacia abajo, rugosidad variable, tono distinto por tramo de chapa de 1.33 m, ondulación con más amplitud que en la versión anterior). La pantalla de destino es una matriz de puntos LED encendidos, sin texto. Son detalles ilustrativos, no tomados de planos. El brillo que se ve en los renders depende de las cajas de luz de estudio y del cielo que usa el script de render; en el simulador dependerá de su iluminación y de su mapa de entorno, que no se probó.",
    "Puerta de cabina de una hoja (0.745 m de hoja) a unos 1.8 m del frente, vista en las fotos de referencia; su posición exacta es supuesto. Dos rejillas de ventilación bajo cada ventana y dos sobre ella, también tomadas de las fotos.",
    "Cabina vista por la luna (la luna es semitransparente y el frente tiene hueco): paredes y techo claros, tablero con consola, dos pantallas con marco, botoneras de puertas e interruptores, controlador de marcha con seta de emergencia, butaca con pedestal y reposabrazos, gabinete de interruptores, extintor y botiquín en las paredes, mampara con marco de puerta, gabinete con persiana y cartelera sin texto, cortinilla enrollada y rejilla del desempañador (undécima pasada); todo ilustrativo y sin cotas, no sale de planos ni de fotos de la cabina. Interior de pasajeros, tomado de las fotos del interior renovado que aportó la persona usuaria (solo forma y color): bancas de acero pulido con una tina y un respaldo naranjas por plaza (36 plazas por coche M, R y PR, según Vía Libre; menos en la cabina), tubos curvos de acero en los extremos de cada banca, pasamanos con soportes, un poste central y dos laterales junto a cada puerta, topes naranjas al pie de las jambas, asideros empotrados, piso claro con una calcomanía circular por puerta (dibujo propio, no copia ningún diseño real), paneles de ventilación naranjas con difusor de anillos en el techo, dos lámparas largas a los lados y paredes blanco crema. Posiciones y medidas a ojo. Sin el tren con imagen de Quetzalcóatl.",
    "Método de modelado como los trenes del simulador (NM-22, NM-79, MP-82): geometría por material en nodos con los mismos nombres de grupo (exterior__, wallPos__, wallNeg__, roof__, interior__, mecanica__), bisel por ángulo y normales ponderadas en piezas duras, sombreado suave, barniz tenue en la pintura y mapas de normales para acero cepillado y piso antideslizante, y mapas de color, metal-rugosidad y normal para las pinturas. Los mapas se generan con numpy en este script, no vienen de fotos ni de modelos de terceros. Los grupos nuevos para el despiece (ventanasPos/Neg, rejillasPos/Neg, marcosPuertaPos/Neg, umbrales, techoInterior, asientos, pasamanos, cabinaInterior, bastidor, equipoBajoCaja, bogieTrasero/Delantero, fuelleTrasero/Delantero, frenteCabina) también se exportan en los GLB normales.",
    "Despiece (NM02_Mc_despiece.glb y NM02_M_despiece.glb): copias de las piezas del coche agrupadas en nodos Pieza_<id>, cada uno con su desplazamiento de explosión (techo y cielo hacia arriba, paredes, rejillas, marcos, ventanas y hojas de puerta hacia los lados, bastidor, equipo y bogies hacia abajo, nariz y fuelles a lo largo). Los desplazamientos son una decisión de presentación, no una cota; con los nodos en cero el coche queda armado. La lista de piezas (nombre, grupos, triángulos, materiales, desplazamiento) está en NM02_modelo.json.",
    "Efectos de render (duodécima pasada): solo en los renders y el .blend, no en los GLB, salvo los tres mapas de normales horneados (grano de goma, tejido de butaca, piel de naranja de paneles y techo). Ruido procedural, bump fino, rugosidad variable, oclusión ambiental, subsurface, borde de Fresnel, niebla en una caja de aire, bloom en el compositor, sombras solares de 4.5 grados y tono ACES 2.0. Se omiten a propósito el reflejo plano y las cáusticas de agua. Los valores se ajustaron a ojo.",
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
    "Pintura naranja exterior": ((0.95, 0.18, 0.0, 1.0), 0.10, 0.28, None, 0.55, 0.04),
    "Pintura blanca exterior": ((0.88, 0.88, 0.86, 1.0), 0.10, 0.30, None, 0.45, 0.05),
    "Pintura plata exterior": ((0.50, 0.51, 0.52, 1.0), 0.35, 0.26, None, 0.45, 0.05),
    "Puerta gris": ((0.26, 0.27, 0.29, 1.0), 0.45, 0.32, None, 0.40, 0.08),
    "Parabrisas oscuro": ((0.012, 0.016, 0.022, 0.50), 0.0, 0.03, None, 0.30, 0.02),
    "Consola cabina": ((0.30, 0.33, 0.38, 1.0), 0.15, 0.45, None),
    "Cristal de ventana": ((0.035, 0.06, 0.08, 0.66), 0.0, 0.02, None),
    "Marco de ventana": ((0.46, 0.48, 0.52, 1.0), 0.55, 0.30, None, 0.20, 0.10),
    "Rejilla naranja": ((0.34, 0.05, 0.0, 1.0), 0.0, 0.55, None),
    "Butaca cabina": ((0.14, 0.19, 0.30, 1.0), 0.0, 0.7, None),
    "Pantalla de cabina": ((0.02, 0.05, 0.07, 1.0), 0.0, 0.2, ((0.15, 0.75, 0.95), 4.0)),
    "Luz verde / pulsador": ((0.02, 0.45, 0.10, 1.0), 0.0, 0.4, ((0.10, 1.0, 0.20), 4.0)),
    "Luz ámbar / pulsador": ((0.75, 0.40, 0.0, 1.0), 0.0, 0.4, ((1.0, 0.55, 0.04), 4.0)),
    "Pintura roja de equipo": ((0.55, 0.02, 0.02, 1.0), 0.0, 0.35, None),
    "Pintura verde de equipo": ((0.02, 0.38, 0.14, 1.0), 0.0, 0.40, None),
    "Pantalla de destino": ((0.10, 0.01, 0.01, 1.0), 0.0, 0.4, ((1.0, 0.08, 0.04), 5.0)),
    "Faldón gris oscuro": ((0.10, 0.10, 0.11, 1.0), 0.10, 0.42, None, 0.25, 0.12),
    "Techo gris claro": ((0.66, 0.67, 0.69, 1.0), 0.10, 0.55, None),
    "Faro apagado": ((0.80, 0.84, 0.86, 1.0), 0.10, 0.06, None, 0.30, 0.02),
    "Señal amarilla": ((0.90, 0.68, 0.0, 1.0), 0.0, 0.5, None),
    "Cristal azul gris transparente": ((0.012, 0.022, 0.03, 0.90), 0.0, 0.02, None),
    "Bastidor y equipos gris carbón": ((0.05, 0.05, 0.055, 1.0), 0.2, 0.60, None),
    "Goma y juntas": ((0.015, 0.015, 0.015, 1.0), 0.0, 0.80, None),
    "Acero inoxidable cepillado": ((0.62, 0.63, 0.64, 1.0), 0.95, 0.24, None),
    "Luz blanca cálida": ((1.0, 0.90, 0.70, 1.0), 0.0, 0.3, ((1.0, 0.88, 0.60), 8.0)),
    "Luz roja / pulsador": ((0.7, 0.02, 0.02, 1.0), 0.0, 0.4, ((1.0, 0.05, 0.05), 4.0)),
    "Luz interior": ((1.0, 0.97, 0.90, 1.0), 0.0, 0.5, ((1.0, 0.95, 0.85), 4.0)),
    "Piso gris antideslizante": ((0.12, 0.12, 0.13, 1.0), 0.0, 0.85, None),
    "Panel interior marfil": ((0.82, 0.80, 0.72, 1.0), 0.0, 0.55, None),
    "Piso interior claro": ((0.60, 0.58, 0.53, 1.0), 0.0, 0.40, None, 0.15, 0.20),
    "Calcomanía de piso": ((0.80, 0.50, 0.30, 1.0), 0.0, 0.35, None, 0.20, 0.15),
    "Asiento naranja": ((0.88, 0.30, 0.015, 1.0), 0.0, 0.34, None, 0.50, 0.08),
    "Panel de ventilación naranja": ((0.78, 0.28, 0.03, 1.0), 0.0, 0.48, None),
    "Cabina oscura": ((0.03, 0.03, 0.035, 1.0), 0.0, 0.70, None),
    "Pasamanos acero pulido": ((0.60, 0.68, 0.72, 1.0), 0.92, 0.14, None),
    "Acero mecanico": ((0.24, 0.28, 0.30, 1.0), 0.88, 0.28, None),
    "Fundicion oscura": ((0.07, 0.09, 0.10, 1.0), 0.55, 0.68, None),
    "Caucho mangueras": ((0.01, 0.02, 0.02, 1.0), 0.0, 0.85, None),
    "Cable gris": ((0.19, 0.21, 0.20, 1.0), 0.1, 0.76, None),
    "Conexiones laton": ((0.37, 0.26, 0.10, 1.0), 0.65, 0.43, None),
    "Etiquetas precaucion": ((0.80, 0.55, 0.04, 1.0), 0.0, 0.70, None),
    "Neumático": ((0.022, 0.022, 0.024, 1.0), 0.0, 0.72, None),
    "Aislador cerámico": ((0.62, 0.57, 0.44, 1.0), 0.0, 0.34, None, 0.2, 0.2),
    "Tornillería": ((0.58, 0.60, 0.62, 1.0), 0.9, 0.30, None),
    "Fundicion lisa": ((0.07, 0.09, 0.10, 1.0), 0.55, 0.68, None),
    "Junta de panel": ((0.025, 0.025, 0.03, 1.0), 0.0, 0.60, None),
    "Zócalo interior": ((0.20, 0.21, 0.22, 1.0), 0.45, 0.42, None),
}


# ---------------------------------------------------------------- texturas procedurales (mapas de normales)
# Mismo recurso que los trenes del simulador (acero cepillado, piso antideslizante), pero generado aquí con numpy:
# no hay fotografías ni mapas de terceros.
TEX_ACERO = "acero_cepillado_normal.png"
TEX_PISO = "piso_antideslizante_normal.png"
TEX_GRANO = "grano_goma_normal.png"
TEX_TEJIDO = "tejido_butaca_normal.png"
TEX_PIEL = "piel_naranja_normal.png"
TEX_POR_MATERIAL = {
    "Acero inoxidable cepillado": (TEX_ACERO, 0.4, 0.22),
    "Acero mecanico": (TEX_ACERO, 0.4, 0.22),
    "Puerta gris": (TEX_ACERO, 0.4, 0.15),
    "Piso gris antideslizante": (TEX_PISO, 0.5, 1.0),
    # mapas de normales de la pasada de efectos: grano de goma, tejido de butaca y piel de naranja de los paneles
    "Goma y juntas": (TEX_GRANO, 0.20, 0.45),
    "Neumático": (TEX_GRANO, 0.20, 0.40),
    "Caucho mangueras": (TEX_GRANO, 0.20, 0.35),
    "Asiento naranja": (TEX_TEJIDO, 0.12, 0.9),
    "Butaca cabina": (TEX_TEJIDO, 0.12, 0.9),
    "Panel interior marfil": (TEX_PIEL, 0.30, 0.6),
    "Techo gris claro": (TEX_PIEL, 0.30, 0.5),
}  # material: (archivo, lado en metros de un mosaico, intensidad del mapa)
# Pinturas con acabado propio: color base con ensuciado y vetas de lluvia, rugosidad variable y ondulación suave de la chapa.
# Un mosaico cubre 4 x 4 m: la dirección vertical (z de 0 a 4 m) no se repite sobre la caja, así que el ensuciado de abajo es único.
TEX_PINTURA = {
    "Pintura naranja exterior": (4.0, "naranja"),
    "Pintura blanca exterior": (4.0, "blanca"),
    "Pintura plata exterior": (4.0, "plata"),
}
TEX_ONDA = "pintura_ondulacion_normal.png"
TEX_DECAL = {"Calcomanía de piso": 1.0}  # mosaico de 1 m; cada calcomanía circular enseña una parte del dibujo
TEX_PANTALLA = {"Pantalla de destino": 0.096}  # matriz de puntos LED: 8 x 8 puntos por mosaico de 9.6 cm (pitch de 12 mm)
TEX_DIR = None


def _normal_png(ruta, altura, fuerza):
    import numpy as np
    from PIL import Image
    gy, gx = np.gradient(altura.astype(np.float32))
    nx, ny, nz = -gx * fuerza, -gy * fuerza, np.ones_like(altura, dtype=np.float32)
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([nx / n, ny / n, nz / n], axis=-1) * 0.5 + 0.5
    Image.fromarray((rgb * 255).astype(np.uint8)).save(ruta)


def generar_texturas(carpeta):
    import numpy as np
    os.makedirs(carpeta, exist_ok=True)
    n = 256
    rng = np.random.default_rng(2002)
    h = rng.random((n, n)).astype(np.float32)
    h = sum(np.roll(h, i, axis=1) for i in range(-18, 19)) / 37.0           # estrías largas en la dirección u
    h += 0.15 * sum(np.roll(rng.random((n, n)).astype(np.float32), i, axis=1) for i in range(-2, 3)) / 5.0
    _normal_png(os.path.join(carpeta, TEX_ACERO), h, 14.0)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    celda = n / 8.0
    dx = (xx % celda) - celda / 2
    dy = (yy % celda) - celda / 2
    r = np.sqrt(dx * dx + dy * dy)
    disco = np.clip(1.0 - (r / (celda * 0.34)) ** 2, 0.0, 1.0) ** 0.5        # botones redondos del piso
    disco += 0.04 * rng.random((n, n)).astype(np.float32)
    _normal_png(os.path.join(carpeta, TEX_PISO), disco, 7.0)


def _normal_periodico(ruta, altura, fuerza):
    """Mapa de normales de un mosaico sin costuras: el gradiente usa diferencias centrales con envoltura."""
    import numpy as np
    from PIL import Image
    h = altura.astype(np.float32)
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -gx * fuerza, -gy * fuerza, np.ones_like(h)
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([nx / n, ny / n, nz / n], axis=-1) * 0.5 + 0.5
    Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)).save(ruta)


def generar_texturas_efectos(carpeta):
    """Tres mapas de normales de mosaico para la pasada de efectos (todos procedurales, sin fotos ni mapas de terceros)."""
    import numpy as np
    rng = np.random.default_rng(7117)
    n = 256
    # grano de goma: granos finos de dos tamaños, sin dirección
    h = 1.0 * _ruido_suave(rng, n, 1.3) + 0.6 * _ruido_suave(rng, n, 3.5)
    _normal_periodico(os.path.join(carpeta, TEX_GRANO), h, 0.55)
    # tejido de butaca: trama y urdimbre de 8 hilos por lado con un poco de irregularidad
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    paso = n / 32.0
    trama = np.sin(2 * np.pi * xx / paso) * np.sin(2 * np.pi * yy / paso)
    hilo = 0.5 * np.sin(2 * np.pi * xx / (paso * 2)) + 0.5 * np.sin(2 * np.pi * yy / (paso * 2))
    h = 0.8 * trama + 0.35 * hilo + 0.25 * _ruido_suave(rng, n, 1.5)
    _normal_periodico(os.path.join(carpeta, TEX_TEJIDO), h, 0.45)
    # piel de naranja de paneles laminados y techo: ondulación muy suave y corta
    h = 1.0 * _ruido_suave(rng, n, 2.4) + 0.5 * _ruido_suave(rng, n, 6.0)
    _normal_periodico(os.path.join(carpeta, TEX_PIEL), h, 0.30)


def _ruido_suave(rng, n, sx, sy=None):
    """Ruido gaussiano periódico (mosaico sin costuras) suavizado con sigma sx en columnas y sy en filas; desviación 1."""
    import numpy as np
    sy = sx if sy is None else sy
    r = rng.standard_normal((n, n)).astype(np.float32)
    fx = np.fft.fftfreq(n)[None, :]
    fy = np.fft.fftfreq(n)[:, None]
    g = np.exp(-2.0 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    o = np.real(np.fft.ifft2(np.fft.fft2(r) * g)).astype(np.float32)
    return o / (o.std() + 1e-9)


def _a_srgb(lin):
    import numpy as np
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


def generar_texturas_pintura(carpeta):
    """Mapas procedurales para las pinturas: nada viene de fotos ni de modelos de terceros."""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(4242)
    n = 512
    # ondulación suave de la chapa: inclinaciones de ~1 grado que deforman los reflejos como en una caja real
    h = 0.8 * _ruido_suave(rng, n, 16) + 0.12 * _ruido_suave(rng, n, 5) + 1.6 * _ruido_suave(rng, n, 40)
    gy, gx = np.gradient(h)
    k = 0.020 / (np.sqrt(np.mean(gx ** 2 + gy ** 2)) + 1e-9)
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([nx / ln, ny / ln, nz / ln], axis=-1) * 0.5 + 0.5
    Image.fromarray((rgb * 255).astype(np.uint8)).save(os.path.join(carpeta, TEX_ONDA))
    # matriz de puntos LED de la pantalla de destino: todos encendidos (no lleva texto)
    m8 = 64
    yy, xx = np.mgrid[0:m8, 0:m8].astype(np.float32)
    cel = m8 / 8.0
    r = np.sqrt(((xx % cel) - cel / 2 + 0.5) ** 2 + ((yy % cel) - cel / 2 + 0.5) ** 2) / (cel / 2)
    punto = np.clip(1.0 - (r / 0.82) ** 3, 0.0, 1.0)
    led = np.stack([0.04 + 0.96 * punto, 0.0 + 0.10 * punto, 0.0 + 0.05 * punto], axis=-1)
    Image.fromarray((_a_srgb(led) * 255 + 0.5).astype(np.uint8)).save(os.path.join(carpeta, "pantalla_led.png"))
    # ensuciado: más oscuro y áspero hacia abajo (salpicadura de la vía) y vetas verticales de lluvia
    z = 4.0 * (1.0 - (np.arange(n, dtype=np.float32) + 0.5) / n)[:, None]
    abajo = np.clip((1.9 - z) / 1.0, 0.0, 1.0) ** 1.3
    veta = np.clip(_ruido_suave(rng, n, 2.0, 70.0) - 0.8, 0.0, None) * (0.5 + 0.5 * np.clip((2.6 - z) / 1.6, 0.0, 1.0))
    moteado = 0.012 * _ruido_suave(rng, n, 24) + 0.006 * _ruido_suave(rng, n, 6)
    # tramos de chapa: tres columnas por mosaico (1.33 m) con un tono apenas distinto, como paneles repintados por separado
    tono_col = 1.0 + 0.014 * rng.standard_normal(3).astype(np.float32)
    columnas = tono_col[(np.arange(n) * 3 // n)][None, :]
    factor = np.clip((1.0 - 0.11 * abajo) * (1.0 - 0.05 * veta) * (1.0 + moteado) * columnas, 0.78, 1.03)
    suciedad = np.clip(1.0 - factor, 0.0, 0.3)
    n2 = 256
    for nombre, (_lado, clave) in TEX_PINTURA.items():
        col, met, rug = MATERIALES[nombre][:3]
        lin = np.array(col[:3], dtype=np.float32)[None, None, :]
        pardo = np.array((0.45, 0.40, 0.35), dtype=np.float32)[None, None, :]
        img = lin * factor[..., None] + 0.15 * suciedad[..., None] * pardo
        Image.fromarray((_a_srgb(img) * 255 + 0.5).astype(np.uint8)).save(
            os.path.join(carpeta, f"pintura_{clave}_color.jpg"), quality=92, subsampling=0)
        s2 = suciedad.reshape(n2, 2, n2, 2).mean(axis=(1, 3))
        rough = np.clip(rug * (1.0 + 0.10 * _ruido_suave(rng, n2, 8)) + 0.35 * s2, 0.05, 0.9)
        mr = np.zeros((n2, n2, 3), dtype=np.float32)
        mr[..., 0] = 1.0
        mr[..., 1] = rough
        mr[..., 2] = np.clip(met * (1.0 + 0.08 * _ruido_suave(rng, n2, 10)), 0.0, 1.0)
        Image.fromarray((mr * 255 + 0.5).astype(np.uint8)).save(os.path.join(carpeta, f"pintura_{clave}_mr.png"))


def generar_calcomania(carpeta):
    """Mosaico de 1 m para las calcomanías circulares del piso: celdas de colores de diseño propio (periódicas, sin costuras)."""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(2026)
    n, k = 256, 11
    pts = rng.random((k, 2)).astype(np.float32)
    paleta = np.array([(0.80, 0.12, 0.45), (0.95, 0.52, 0.08), (0.45, 0.20, 0.62), (0.10, 0.60, 0.55),
                       (0.96, 0.93, 0.85), (0.98, 0.78, 0.10), (0.25, 0.45, 0.80)], dtype=np.float32)
    idx = rng.integers(0, len(paleta), k)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    d = np.zeros((k, n, n), dtype=np.float32)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px)
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(yy - py)
        dy = np.minimum(dy, 1.0 - dy)
        d[i] = np.sqrt(dx * dx + dy * dy)
    orden = np.sort(d, axis=0)
    cerca = np.argmin(d, axis=0)
    borde = np.clip((orden[1] - orden[0]) / 0.014, 0.0, 1.0)[..., None]
    onda = 0.5 + 0.5 * np.sin(2 * np.pi * (orden[0] * 7.0))[..., None]   # anillos suaves dentro de cada celda
    img = paleta[idx[cerca]] * (0.86 + 0.14 * onda)
    img = img * borde + np.array((0.97, 0.95, 0.90), dtype=np.float32) * (1.0 - borde)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(carpeta, "piso_calcomania.png"))


def aplicar_calcomania(m, nombre):
    nt = m.node_tree
    img = bpy.data.images.load(os.path.join(TEX_DIR, "piso_calcomania.png"), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.pack()
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])


def aplicar_pintura(m, nombre):
    """Color, rugosidad/metal y normal desde imágenes; así se exportan a glTF como texturas de color base, metal-rugosidad y normal."""
    _lado, clave = TEX_PINTURA[nombre]
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]

    def imagen(archivo, no_color):
        img = bpy.data.images.load(os.path.join(TEX_DIR, archivo), check_existing=True)
        img.colorspace_settings.name = "Non-Color" if no_color else "sRGB"
        img.pack()
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        t.interpolation = "Linear"
        return t

    tc = imagen(f"pintura_{clave}_color.jpg", False)
    nt.links.new(tc.outputs["Color"], b.inputs["Base Color"])
    tm = imagen(f"pintura_{clave}_mr.png", True)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    tn = imagen(TEX_ONDA, True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])


def aplicar_pantalla(m, nombre):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    img = bpy.data.images.load(os.path.join(TEX_DIR, "pantalla_led.png"), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.pack()
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])


def aplicar_textura(m, nombre):
    archivo, _lado, fuerza = TEX_POR_MATERIAL[nombre]
    ruta = os.path.join(TEX_DIR, archivo)
    img = bpy.data.images.load(ruta, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    img.pack()
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = fuerza
    nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


def crear_materiales():
    out = {}
    for nombre, datos in MATERIALES.items():
        col, met, rug, emi = datos[:4]
        coat = datos[4] if len(datos) > 4 else 0.0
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
        if coat:
            for k_ in ("Coat Weight", "Clearcoat"):
                if k_ in b.inputs:
                    b.inputs[k_].default_value = coat
                    break
            for k_ in ("Coat Roughness", "Clearcoat Roughness"):
                if k_ in b.inputs:
                    b.inputs[k_].default_value = datos[5] if len(datos) > 5 else 0.06
                    break
        if emi:
            b.inputs["Emission Color"].default_value = (*emi[0], 1.0)
            b.inputs["Emission Strength"].default_value = emi[1]
        if TEX_DIR and nombre in TEX_POR_MATERIAL:
            aplicar_textura(m, nombre)
        elif TEX_DIR and nombre in TEX_PINTURA:
            aplicar_pintura(m, nombre)
        elif TEX_DIR and nombre in TEX_PANTALLA:
            aplicar_pantalla(m, nombre)
        elif TEX_DIR and nombre in TEX_DECAL:
            aplicar_calcomania(m, nombre)
        out[nombre] = m
    return out


# ---------------------------------------------------------------- acumulador de geometría
ANG_AGUDO = 40.0  # grados: las aristas más cerradas que esto quedan vivas al suavizar; el resto se redondea
# ancho y segmentos del bisel (radio de fabricación) por material, como en los trenes del simulador (bisel + normales ponderadas)
BISEL = {
    "Marco de ventana": (0.0025, 2),
    "Asiento naranja": (0.004, 2),
    "Puerta gris": (0.005, 2),
    "Bastidor y equipos gris carbón": (0.006, 2),
    "Faldón gris oscuro": (0.008, 2),
    "Acero inoxidable cepillado": (0.003, 2),
    "Techo gris claro": (0.004, 2),
    "Pasamanos acero pulido": (0.002, 1),
    "Acero mecanico": (0.003, 1),
    "Fundicion oscura": (0.004, 1),
    "Conexiones laton": (0.0015, 1),
    "Pintura plata exterior": (0.004, 2),
    "Butaca cabina": (0.016, 3),
}
VENT = {1: "ventanasPos", -1: "ventanasNeg"}
REJ = {1: "rejillasPos", -1: "rejillasNeg"}
MARCOP = {1: "marcosPuertaPos", -1: "marcosPuertaNeg"}
LADO = {1: "wallPos", -1: "wallNeg"}  # Y de Blender positivo = Z negativo en glTF: mismo reparto de nombres que los GLB del simulador


class Malla:
    """Acumula caras por (grupo, material, modo) y las vuelca en un objeto por clave.
    Grupos con los nombres de los GLB del simulador: exterior, wallPos, wallNeg, roof, interior, mecanica.
    Modos: "" caras planas tal como se dibujan; "b" soldado, suavizado por ángulo y con bisel."""

    def __init__(self):
        self.bm = {}
        self.g = "exterior"
        self.k = ""

    @contextlib.contextmanager
    def ctx(self, g=None, k=None):
        g0, k0 = self.g, self.k
        if g is not None:
            self.g = g
        if k is not None:
            self.k = k
        try:
            yield self
        finally:
            self.g, self.k = g0, k0

    def _b(self, mat):
        clave = (self.g, mat, self.k)
        if clave not in self.bm:
            self.bm[clave] = bmesh.new()
        return self.bm[clave]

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

    def cil(self, mat, centro, radio, largo, eje="y", segs=24, tapas=True, radio2=None, suave=True):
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
                f.smooth = suave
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

    def revolver(self, mat, centro, eje, perfil, segs=32):
        """Sólido de revolución: `perfil` es un lazo convexo de pares (radio, posición a lo largo del eje)."""
        cx, cy, cz = centro
        b = self._b(mat)

        def p(a, r, t):
            u, v = math.cos(a) * r, math.sin(a) * r
            if eje == "y":
                return (cx + u, cy + t, cz + v)
            if eje == "x":
                return (cx + t, cy + u, cz + v)
            return (cx + u, cy + v, cz + t)

        n = len(perfil)
        rc = sum(q[0] for q in perfil) / n
        tc = sum(q[1] for q in perfil) / n
        ang = [2 * math.pi * i / segs for i in range(segs)]
        anillos = [[b.verts.new(p(a, r, t)) for a in ang] for (r, t) in perfil]
        for i in range(n):
            j = (i + 1) % n
            for k in range(segs):
                k2 = (k + 1) % segs
                try:
                    f = b.faces.new((anillos[i][k], anillos[i][k2], anillos[j][k2], anillos[j][k]))
                except ValueError:
                    continue
                f.smooth = True
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - Vector(p((ang[k] + ang[k2]) / 2, rc, tc))) < 0:
                    f.normal_flip()

    def revolver_perfil(self, mat, centro, eje, perfil, segs=32, umbral=35.0):
        """Sólido de revolución con un perfil cerrado cualquiera, también cóncavo (ranuras, pliegues): pares (radio, posición a lo largo
        del eje). El sentido del lazo da igual: las caras salen hacia afuera. Una esquina más cerrada que `umbral` grados lleva vértices
        propios para quedar dura sin bisel; el resto se suaviza. Un radio cero toca el eje sin caras degeneradas."""
        cx, cy, cz = centro
        b = self._b(mat)
        n = len(perfil)
        area = sum(perfil[i][0] * perfil[(i + 1) % n][1] - perfil[(i + 1) % n][0] * perfil[i][1] for i in range(n))
        if area < 0:
            perfil = list(perfil)[::-1]

        def p(a, r, t):
            u, v = math.cos(a) * r, math.sin(a) * r
            if eje == "y":
                return (cx + u, cy + t, cz + v)
            if eje == "x":
                return (cx + t, cy + u, cz + v)
            return (cx + u, cy + v, cz + t)

        def vec(a, nr, nt):
            u, v = math.cos(a) * nr, math.sin(a) * nr
            if eje == "y":
                return Vector((u, nt, v))
            if eje == "x":
                return Vector((nt, u, v))
            return Vector((u, v, nt))

        def dir_(i, j):
            dr, dt = perfil[j][0] - perfil[i][0], perfil[j][1] - perfil[i][1]
            ln = math.hypot(dr, dt)
            return (dr / ln, dt / ln) if ln > 1e-12 else (0.0, 0.0)

        duro = []
        for i in range(n):
            a_, b_ = dir_((i - 1) % n, i), dir_(i, (i + 1) % n)
            cs = max(-1.0, min(1.0, a_[0] * b_[0] + a_[1] * b_[1]))
            duro.append(math.degrees(math.acos(cs)) > umbral)
        ang = [2 * math.pi * k / segs for k in range(segs)]
        anillos = {}

        def anillo(i, lado):
            clave = (i, lado) if duro[i] else (i, "m")
            if clave not in anillos:
                r, t = perfil[i]
                if r < 1e-6:  # punto sobre el eje: un solo vértice para todo el anillo
                    v = b.verts.new(p(0.0, 0.0, t))
                    anillos[clave] = [v] * segs
                else:
                    anillos[clave] = [b.verts.new(p(a, r, t)) for a in ang]
            return anillos[clave]

        for i in range(n):
            j = (i + 1) % n
            dr, dt = dir_(i, j)
            if abs(dr) + abs(dt) < 1e-12 or (perfil[i][0] < 1e-6 and perfil[j][0] < 1e-6):
                continue
            r0, r1 = anillo(i, "out"), anillo(j, "in")
            for k in range(segs):
                k2 = (k + 1) % segs
                vs = []
                for v in (r0[k], r0[k2], r1[k2], r1[k]):
                    if v not in vs:
                        vs.append(v)
                if len(vs) < 3:
                    continue
                try:
                    f = b.faces.new(vs)
                except ValueError:
                    continue
                f.smooth = True
                f.normal_update()
                am = (ang[k] + ang[k2]) / 2 if k2 else ang[k] + math.pi / segs
                if f.normal.dot(vec(am, dt, -dr)) < 0:
                    f.normal_flip()

    def tubo(self, mat, pts, radio, segs=8, sub=6):
        """Manguera o cable: tubo de sección circular que sigue una curva Catmull-Rom por `pts`."""
        P_ = [Vector(q) for q in pts]
        if len(P_) > 2:
            ext = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
            ruta = []
            for i in range(1, len(ext) - 2):
                p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
                for k in range(sub):
                    t = k / sub
                    ruta.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                       + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
            ruta.append(P_[-1])
        else:
            ruta = P_
        b = self._b(mat)
        anillos = []
        for i, pt in enumerate(ruta):
            tan = (ruta[min(i + 1, len(ruta) - 1)] - ruta[max(i - 1, 0)]).normalized()
            ref = Vector((0.0, 0.0, 1.0)) if abs(tan.z) < 0.9 else Vector((1.0, 0.0, 0.0))
            u = tan.cross(ref).normalized()
            v = tan.cross(u).normalized()
            anillos.append([b.verts.new(pt + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * radio)
                            for k in range(segs)])
        for i in range(len(anillos) - 1):
            ctr = (ruta[i] + ruta[i + 1]) / 2
            for k in range(segs):
                k2 = (k + 1) % segs
                try:
                    f = b.faces.new((anillos[i][k], anillos[i][k2], anillos[i + 1][k2], anillos[i + 1][k]))
                except ValueError:
                    continue
                f.smooth = True
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - ctr) < 0:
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

    def volcar(self, prefijo, materiales, coleccion, padre=None, con_grupo=True):
        """Un objeto por (grupo, material, modo). Con padre, los objetos cuelgan de él (sin transformación propia)."""
        objs = []
        for (g, mat, k), b in self.bm.items():
            if not b.faces:
                b.free()
                continue
            nombre = f"{prefijo}__{g}__{mat}" if con_grupo else f"{prefijo}__{mat}"
            if k:
                bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-5)
                for f in b.faces:
                    f.smooth = True
                lim = math.radians(ANG_AGUDO)
                for e in b.edges:
                    if len(e.link_faces) == 2 and e.calc_face_angle() > lim:
                        e.smooth = False
            if mat in TEX_POR_MATERIAL or mat in TEX_PINTURA or mat in TEX_PANTALLA or mat in TEX_DECAL:  # UV planares sobre el eje dominante de cada cara
                b.normal_update()
                capa_uv = b.loops.layers.uv.new("UVMap")
                esc = 1.0 / (TEX_POR_MATERIAL[mat][1] if mat in TEX_POR_MATERIAL else
                             TEX_PINTURA[mat][0] if mat in TEX_PINTURA else
                             TEX_PANTALLA[mat] if mat in TEX_PANTALLA else TEX_DECAL[mat])  # 1 mosaico = lado
                for f in b.faces:
                    nx, ny, nz = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
                    for lp in f.loops:
                        c = lp.vert.co
                        if nx >= ny and nx >= nz:
                            lp[capa_uv].uv = (c.y * esc, c.z * esc)
                        elif ny >= nz:
                            lp[capa_uv].uv = (c.x * esc, c.z * esc)
                        else:
                            lp[capa_uv].uv = (c.x * esc, c.y * esc)
            me = bpy.data.meshes.new(nombre)
            b.to_mesh(me)
            b.free()
            me.materials.append(materiales[mat])
            ob = bpy.data.objects.new(nombre, me)
            coleccion.objects.link(ob)
            if padre is not None:
                ob.parent = padre
            if k == "b":
                ancho, seg = BISEL.get(mat, (0.004, 2))
                bv = ob.modifiers.new("Radio de fabricacion", "BEVEL")
                bv.width = ancho
                bv.segments = seg
                bv.limit_method = "ANGLE"
                bv.angle_limit = math.radians(ANG_AGUDO)
                wn = ob.modifiers.new("Normales ponderadas", "WEIGHTED_NORMAL")
                wn.keep_sharp = True
            objs.append(ob)
        self.bm = {}
        return objs


def aplicar_modificadores(objs):
    """Hornea bisel y normales en la malla para que las copias del tren compartan geometría ya evaluada."""
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        if ob.type == "MESH" and ob.modifiers:
            nueva = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
            vieja = ob.data
            nueva.name = vieja.name
            ob.modifiers.clear()
            ob.data = nueva
            bpy.data.meshes.remove(vieja)


# ---------------------------------------------------------------- piezas del coche
NARANJA = "Pintura naranja exterior"
BLANCA = "Pintura blanca exterior"
PLATA = "Pintura plata exterior"
FALDON = "Faldón gris oscuro"
PUERTA = "Puerta gris"
PARABRISAS = "Parabrisas oscuro"
PANTALLA = "Pantalla de destino"
FARO = "Faro apagado"
AMARILLA = "Señal amarilla"
Z_DV0, Z_DV1 = 1.80, 3.02  # ventana de las hojas de puerta: alta y angosta, como en las fotos
Z_S = 2.00                 # borde entre la parte plata y la naranja: llega al alféizar de las ventanas (fotos)
# bandas de la pintura (z inferior, z superior, material); se rebasa hacia arriba con la última banda
BANDAS = [(0.78, 0.98, "FALDON"), (0.98, Z_S, "PLATA"), (Z_S, 9.0, "NARANJA")]
FRENTE = BLANCA  # pintura del frente y del costado de la cabina
BARRIDO = True   # franja naranja que sube desde el mentón por el costado de la cabina
MARFIL = "Panel interior marfil"
ACERO = "Acero inoxidable cepillado"
GOMA = "Goma y juntas"
BASTIDOR = "Bastidor y equipos gris carbón"
CRISTAL = "Cristal azul gris transparente"
TECHO = "Techo gris claro"
PISO = "Piso gris antideslizante"
OSCURA = "Cabina oscura"
LUZ_B = "Luz blanca cálida"
LUZ_R = "Luz roja / pulsador"
LUZ_I = "Luz interior"
PASAMANOS = "Pasamanos acero pulido"
ACERO_MEC = "Acero mecanico"
FUNDICION = "Fundicion oscura"
CAUCHO = "Caucho mangueras"
CABLE = "Cable gris"
LATON = "Conexiones laton"
ETIQUETA = "Etiquetas precaucion"
JUNTA = "Junta de panel"
ZOCALO = "Zócalo interior"
PASO_PANEL = 4.0 / 3.0  # separación de las chapas: la misma de las columnas de tono de la pintura (1.33 m)
VENTANA_ANCHO = 1.20  # cristal fijo entre puertas (en las fotos hay uno por tramo, del ancho aproximado de una puerta)


def capa(m, x0, x1, y0, y1, z0, z1):
    """Caja de pintura exterior partida según las bandas de la librea."""
    for (b0, b1, nom) in BANDAS:
        a, b = max(z0, b0), min(z1, b1)
        if b - a > 1e-6:
            m.box(globals()[nom], x0, x1, y0, y1, a, b)


def muro(m, x0, x1, z0, z1):
    """Pared de dos capas (pintura por fuera, panel marfil por dentro), un objeto por lado, con las juntas de chapa, los nervios
    del faldón, la canaleta del borde del techo y el zócalo interior."""
    for s in (1, -1):
        with m.ctx(LADO[s]):
            capa(m, x0, x1, *sorted((s * (HC - 0.03), s * HC)), z0, z1)
            m.box(MARFIL, x0, x1, *sorted((s * 1.19, s * (HC - 0.03))), z0, z1)
    juntas_panel(m, x0, x1, z0, z1)
    detalles_muro(m, x0, x1, z0, z1)


def juntas_panel(m, x0, x1, z0, z1):
    """Juntas verticales entre chapas, por fuera (tira oscura de 2.8 mm, 0.8 mm saliente) y por dentro (tapajuntas de metal de 3 cm con dos
    tornillos sobre el panel marfil). Caen cada 1.33 m, donde la textura de la pintura cambia de tono de chapa."""
    k0 = int(math.ceil((x0 + 0.03) / PASO_PANEL))
    k1 = int(math.floor((x1 - 0.03) / PASO_PANEL))
    for k in range(k0, k1 + 1):
        x = k * PASO_PANEL
        for s in (1, -1):
            with m.ctx(LADO[s]):
                za, zb = max(z0, 0.99), min(z1, Z_TOPE - 0.06)
                if zb - za > 0.05:
                    m.box(JUNTA, x - 0.0014, x + 0.0014, *sorted((s * HC, s * (HC + 0.0008))), za, zb)
                zi, zj = max(z0, Z_PISO + 0.24), min(z1, Z_TECHO_INT - 0.12)
                if zj - zi > 0.05:  # por dentro, tapajuntas de metal con tornillos arriba y abajo
                    m.box(ZOCALO, x - 0.015, x + 0.015, *sorted((s * 1.19, s * (1.19 - 0.004))), zi, zj)
                    if zj - zi > 0.4:
                        for zz in (zi + 0.07, zj - 0.07):
                            perno(m, (x, s * (1.19 - 0.006), zz), 0.006, 0.004, "y")


def detalles_muro(m, x0, x1, z0, z1):
    """Dos nervios horizontales y un borde de acero en el faldón, canaleta blanca con su junta oscura bajo el borde del techo y zócalo
    de metal en el panel interior."""
    for s in (1, -1):
        with m.ctx(LADO[s]):
            if z0 <= 0.80:
                for zb in (0.855, 0.925):
                    m.box(FALDON, x0, x1, *sorted((s * HC, s * (HC + 0.004))), zb, zb + 0.014)
                with m.ctx(k="b"):
                    m.box(ACERO, x0, x1, *sorted((s * HC, s * (HC + 0.005))), 0.78, 0.795)
            if z1 >= Z_TOPE - 1e-6:
                m.box(BLANCA, x0, x1, *sorted((s * HC, s * (HC + 0.006))), Z_TOPE - 0.045, Z_TOPE)
                m.box(JUNTA, x0, x1, *sorted((s * HC, s * (HC + 0.0008))), Z_TOPE - 0.05, Z_TOPE - 0.045)
            za, zb = max(z0, Z_PISO), min(z1, Z_PISO + 0.22)
            if zb - za > 0.01:
                m.box(ZOCALO, x0, x1, *sorted((s * 1.19, s * (1.19 - 0.012))), za, zb)


def tapa_servicio(m, c):
    """Tapa de inspección en el faldón: placa con cuatro tornillos y un cierre de cuarto de vuelta, centrada en x = c."""
    for s in (1, -1):
        with m.ctx(LADO[s], "b"):
            m.box(PUERTA, c - 0.20, c + 0.20, *sorted((s * HC, s * (HC + 0.004))), 0.815, 0.945)
            m.box(ACERO, c - 0.022, c + 0.022, *sorted((s * (HC + 0.004), s * (HC + 0.007))), 0.865, 0.895)
        with m.ctx(LADO[s]):
            for dx in (-0.165, 0.165):
                for z in (0.835, 0.925):
                    perno(m, (c + dx, s * (HC + 0.0055), z), 0.0065, 0.003, "y")


def vidrio(m, x0, x1, z0, z1, y, mat=CRISTAL, grupo=None):
    s = 1 if y > 0 else -1
    with m.ctx(grupo or LADO[s]):
        if s > 0:
            m.quad(mat, (x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0))
        else:
            m.quad(mat, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))


def anillo_xz(m, mat, ext, inte, y, s):
    """Anillo plano entre dos contornos (x, z) con el mismo número de puntos, a la altura y, con la normal hacia el lado s."""
    n = len(ext)
    for i in range(n):
        j = (i + 1) % n
        poly_hacia(m, mat, [(ext[i][0], y, ext[i][1]), (ext[j][0], y, ext[j][1]), (inte[j][0], y, inte[j][1]), (inte[i][0], y, inte[i][1])],
                   (0.0, s, 0.0))


def pared_xz(m, mat, cont, ya, yb, hacia_afuera=True):
    """Pared recta entre las alturas ya e yb siguiendo un contorno (x, z) cerrado; mira hacia afuera del contorno (o hacia adentro)."""
    n = len(cont)
    cx = sum(q[0] for q in cont) / n
    cz = sum(q[1] for q in cont) / n
    for i in range(n):
        j = (i + 1) % n
        quad = [(cont[i][0], ya, cont[i][1]), (cont[j][0], ya, cont[j][1]), (cont[j][0], yb, cont[j][1]), (cont[i][0], yb, cont[i][1])]
        mx, mz = (cont[i][0] + cont[j][0]) / 2 - cx, (cont[i][1] + cont[j][1]) / 2 - cz
        poly_hacia(m, mat, quad, (mx, 0.0, mz) if hacia_afuera else (-mx, 0.0, -mz))


def ventana(m, a, b):
    """Ventana de la banda naranja como en las fotos: cristal hundido, travesaño a un 42 % de la altura contado desde arriba,
    marco gris claro de esquinas redondeadas (también las interiores), junta de goma oscura por fuera y moldura oscura por dentro."""
    zr = Z_V1 - 0.42 * (Z_V1 - Z_V0)
    gf, gj, rr = 0.045, 0.014, 0.055
    c_in = rect_redondeado(a, b, Z_V0, Z_V1, rr, 5)
    c_fr = rect_redondeado(a - gf, b + gf, Z_V0 - gf, Z_V1 + gf, rr + gf, 5)
    c_ju = rect_redondeado(a - gf - gj, b + gf + gj, Z_V0 - gf - gj, Z_V1 + gf + gj, rr + gf + gj, 5)
    c_mo = rect_redondeado(a - 0.035, b + 0.035, Z_V0 - 0.035, Z_V1 + 0.035, rr + 0.035, 5)
    for s in (1, -1):
        g = VENT[s]
        yv, yp, yh = s * 1.235, s * ANCHO / 2, s * HC
        vidrio(m, a, b, Z_V0, Z_V1, yv, "Cristal de ventana", g)
        with m.ctx(g, "b"):
            anillo_xz(m, "Marco de ventana", c_fr, c_in, yp, s)
            pared_xz(m, "Marco de ventana", c_fr, yh, yp, True)
            pared_xz(m, "Marco de ventana", c_in, yv, yp, False)  # retorno interior del marco, junto al cristal
            m.box("Marco de ventana", a, b, *sorted((yv, yp)), zr - 0.018, zr + 0.018)  # travesaño
            anillo_xz(m, GOMA, c_ju, c_fr, s * (HC + 0.004), s)
            pared_xz(m, GOMA, c_ju, yh, s * (HC + 0.004), True)
            anillo_xz(m, PUERTA, c_mo, c_in, s * 1.186, -s)  # moldura oscura en la cara interior de la pared
            y0, y1 = sorted((s * (HC + 0.003), s * (HC + 0.007)))
            m.box(ACERO, a - 0.05, b + 0.05, y0, y1, Z_V0 - 0.075, Z_V0 - 0.06)  # alféizar


def rejillas(m, a, b):
    """Dos rejillas de ventilación bajo el cristal y dos sobre él, con fondo oscuro y lamas plata (fotos de referencia)."""
    c = (a + b) / 2
    for s in (1, -1):
        y_fondo = sorted((s * HC, s * (HC + 0.003)))
        y_lama = sorted((s * HC, s * (HC + 0.007)))
        with m.ctx(REJ[s]):
            for dx in (-0.27, 0.27):
                m.box(GOMA, c + dx - 0.21, c + dx + 0.21, *y_fondo, 1.44, 1.77)
                for k in range(6):
                    z = 1.455 + 0.052 * k
                    m.box(PLATA, c + dx - 0.20, c + dx + 0.20, *y_lama, z, z + 0.024)
                m.box("Rejilla naranja", c + dx - 0.21, c + dx + 0.21, *y_fondo, 3.00, 3.30)
                for k in range(4):
                    z = 3.015 + 0.068 * k
                    m.box(NARANJA, c + dx - 0.20, c + dx + 0.20, *y_lama, z, z + 0.028)


def bahia(m, x0, x1):
    """Pared entre dos puertas (o entre puerta y extremo): una ventana por tramo, dos si el tramo es muy largo."""
    L = x1 - x0
    if L < 0.3:
        return
    if L < 1.8:  # tramo corto junto a la mampara o la cabina: pared llena
        muro(m, x0, x1, 0.78, Z_TOPE)
        return
    n = 2 if L > 3.6 else 1
    centros = [(x0 + x1) / 2] if n == 1 else [(x0 + x1) / 2 - L / 4, (x0 + x1) / 2 + L / 4]
    huecos = [(c - VENTANA_ANCHO / 2, c + VENTANA_ANCHO / 2) for c in centros]
    cursor = x0
    for (a, b) in huecos:
        muro(m, cursor, a, 0.78, Z_TOPE)
        muro(m, a, b, 0.78, Z_V0)
        muro(m, a, b, Z_V1, Z_TOPE)
        ventana(m, a, b)
        rejillas(m, a, b)
        for dx in (-0.27, 0.27):
            tapa_servicio(m, (a + b) / 2 + dx)
        cursor = b
    muro(m, cursor, x1, 0.78, Z_TOPE)


def marco_puerta(m, xc, semi=0.65, con_muro=True):
    """Parte fija del hueco de puerta: umbral, jambas y dintel de acero, juntas de goma. Las hojas son nodos aparte."""
    z_um, z_top = Z_PISO + 0.01, Z_PISO + 1.91  # umbral y borde superior (puerta de 1.9 m)
    if con_muro:
        muro(m, xc - semi, xc + semi, 0.78, z_um - 0.04)
        muro(m, xc - semi, xc + semi, z_top + 0.01, Z_TOPE)
    with m.ctx("umbrales", "b"):
        for s in (1, -1):  # solo el borde de cada puerta; el piso del pasillo queda libre para el piso y las calcomanías
            m.box(ACERO, xc - semi, xc + semi, *sorted((s * 0.99, s * HC)), z_um - 0.04, z_um)  # umbral
    for s in (1, -1):
        yy0, yy1 = sorted((s * HC, s * ANCHO / 2))
        with m.ctx(MARCOP[s]):
            m.box(GOMA, xc - semi - 0.03, xc - semi, yy0, yy1, z_um - 0.02, z_top + 0.03)
            m.box(GOMA, xc + semi, xc + semi + 0.03, yy0, yy1, z_um - 0.02, z_top + 0.03)
            m.box(GOMA, xc - semi - 0.03, xc + semi + 0.03, yy0, yy1, z_top, z_top + 0.03)
        with m.ctx(MARCOP[s], "b"):
            ya, yb = sorted((s * (HC + 0.001), s * (HC + 0.007)))
            m.box(ACERO, xc - semi - 0.075, xc - semi - 0.03, ya, yb, z_um - 0.02, z_top + 0.075)
            m.box(ACERO, xc + semi + 0.03, xc + semi + 0.075, ya, yb, z_um - 0.02, z_top + 0.075)
            m.box(ACERO, xc - semi - 0.075, xc + semi + 0.075, ya, yb, z_top + 0.03, z_top + 0.075)
            m.box(ACERO, xc - semi - 0.075, xc + semi + 0.075, ya, yb, z_top + 0.095, z_top + 0.125)  # caja de la guía
            m.box(ACERO, xc - semi - 0.075, xc + semi + 0.075, ya, yb, z_top + 0.135, z_top + 0.160)


def hoja_puerta(s, ancho, borde_sello, tiene_sello=True):
    """Hoja deslizante con coordenadas locales (x = 0 en el centro de la hoja). Se vuelca como nodo propio,
    igual que las hojas `Puerta_S±1_n_Hoja_±1` de los trenes del simulador, para poder animarla."""
    ml = Malla()
    w2 = ancho / 2
    z_um, z_top = Z_PISO + 0.01, Z_PISO + 1.91
    y0, y1 = sorted((s * (HC - 0.045), s * (HC - 0.003)))
    jamba = 0.07 if ancho > 0.5 else 0.06
    with ml.ctx("hoja", "b"):
        ml.box(PUERTA, -w2, w2, y0, y1, z_um, Z_DV0)
        ml.box(PUERTA, -w2, w2, y0, y1, Z_DV1, z_top)
        ml.box(PUERTA, -w2, -w2 + jamba, y0, y1, Z_DV0, Z_DV1)
        ml.box(PUERTA, w2 - jamba, w2, y0, y1, Z_DV0, Z_DV1)
        ya, yb = sorted((s * (HC - 0.003), s * (HC + 0.004)))
        ml.box(PUERTA, -w2 + 0.05, w2 - 0.05, ya, yb, z_um + 0.30, z_um + 0.33)   # nervio de refuerzo
        ml.box(PUERTA, -w2 + 0.05, w2 - 0.05, ya, yb, z_um + 0.62, z_um + 0.65)
        ml.box(ACERO, -w2 + 0.03, w2 - 0.03, ya, yb, z_um, z_um + 0.05)           # zócalo
    with ml.ctx("hoja", ""):
        ymid = s * 1.225
        a, b = -w2 + jamba, w2 - jamba
        rd = 0.045
        c_v = rect_redondeado(a, b, Z_DV0, Z_DV1, rd, 4)
        c_g = rect_redondeado(a - 0.022, b + 0.022, Z_DV0 - 0.022, Z_DV1 + 0.022, rd + 0.022, 4)
        poly_hacia(ml, "Cristal de ventana", [(x_, ymid, z_) for (x_, z_) in c_v], (0.0, s, 0.0))
        anillo_xz(ml, GOMA, c_g, c_v, s * (HC + 0.003), s)   # junta de goma redondeada alrededor del cristal
        pared_xz(ml, GOMA, c_g, s * (HC - 0.003), s * (HC + 0.003), True)
        if not tiene_sello:  # puerta de cabina: manija vertical embutida
            ml.cil(PASAMANOS, (w2 - 0.10, s * (HC - 0.006), Z_PISO + 0.95), 0.011, 0.24, "z", 10)
        if tiene_sello:
            xs = borde_sello * w2
            yy0, yy1 = sorted((s * 1.20, s * HC))
            ml.box(GOMA, xs - 0.012 if borde_sello < 0 else xs - 0.012, xs + 0.012, yy0, yy1, z_um, z_top)
    return ml


def flanco_cabina(m, x0, x1, xp0, xp1, x_dd):
    """Costado de la cabina entre la mampara (x0) y la nariz (x1). Con BARRIDO sigue la pintura de las fotos de referencia:
    cabina blanca; mentón naranja bajo el frente; una franja naranja entre la puerta de cabina y la primera puerta de
    pasajeros (x_dd = borde delantero de esa puerta) que sube hasta la banda de ventanas y se afina hacia el mentón;
    gris plata bajo el borde de ventanas. La base se arma por columnas con bordes rectos; los bordes inclinados y curvos
    de la franja naranja son láminas de pintura de 1.5 mm encima, para que salgan lisos y no escalonados.
    El hueco de la puerta (xp0..xp1) se deja libre."""
    z_um, z_top = Z_PISO + 0.01, Z_PISO + 1.91
    x_up = xp0 - 0.35  # borde delantero de la franja naranja, un poco detrás de la puerta de cabina
    x_fr = x_dd + 0.25  # donde empieza el naranja del mentón (antes es plata)
    Z_B0, Z_B1 = 0.90, 1.14  # 1.14 es el borde alto del naranja de la nariz (mat_arista_nariz): así no queda escalón

    def mat_base(xm, z):
        if z < Z_B0:
            return FALDON
        if z < Z_B1:
            return NARANJA if xm >= x_fr else PLATA
        if z >= Z_S:
            return NARANJA if xm <= x_up else FRENTE
        return PLATA if xm <= x_up else FRENTE

    cortes = sorted({x0, xp0, xp1, x1} | {c for c in (x_fr, x_up) if x0 < c < x1})
    cols = []
    for (sa, sb) in zip(cortes, cortes[1:]):
        n = max(1, int(math.ceil((sb - sa) / 0.25)))
        cols += [(sa + (sb - sa) * k / n, sa + (sb - sa) * (k + 1) / n) for k in range(n)]
    for (xa, xb) in cols:
        xm = (xa + xb) / 2
        en_hueco = xa >= xp0 - 1e-9 and xb <= xp1 + 1e-9
        tramos = [(0.78, z_um - 0.04), (z_top + 0.01, Z_TOPE)] if en_hueco else [(0.78, Z_TOPE)]
        for (za, zb) in tramos:
            if BARRIDO:
                zc = sorted({za, zb} | {c for c in (Z_B0, Z_B1, Z_S) if za < c < zb})
                runs = [[a_, b_, mat_base(xm, (a_ + b_) / 2)] for (a_, b_) in zip(zc, zc[1:])]
            else:
                runs = []
                for (b0, b1, nom) in BANDAS:
                    a_, b_ = max(za, b0), min(zb, b1)
                    if b_ - a_ > 1e-6:
                        runs.append([a_, b_, globals()[nom]])
            for s in (1, -1):
                with m.ctx(LADO[s]):
                    for (a_, b_, mat) in runs:
                        m.box(mat, xa, xb, *sorted((s * (HC - 0.03), s * HC)), a_, b_)
                    m.box(MARFIL, xa, xb, *sorted((s * 1.19, s * (HC - 0.03))), za, zb)
    if BARRIDO:  # láminas naranjas con borde liso: curva trasera entre el plata y el naranja, y la inclinación del borde delantero
        pts_curva = []
        for k in range(49):
            z = Z_B1 + (Z_S - Z_B1) * k / 48
            f = (Z_S - z) / (Z_S - Z_B1)
            x_ = x_dd + 0.65 * f ** 1.5
            if x_ < x_up:
                if not pts_curva:  # la curva entra por el borde delantero de la franja: se recorta ahí
                    pts_curva.append((x_up, z))
                pts_curva.append((x_, z))
        lamina1 = pts_curva + [(x_up, Z_S)]
        lamina2 = [(x_up, Z_S), (x_up + 0.10, Z_TOPE), (x_up, Z_TOPE)]
        for s in (1, -1):
            with m.ctx(LADO[s]):
                for lam in (lamina1, lamina2):
                    poly_hacia(m, NARANJA, [(x_, s * (HC + 0.0015), z_) for (x_, z_) in lam], (0.0, s, 0.0))


# ---------------------------------------------------------------- mecánica bajo caja (con bisel y sombreado suave)
NEUMATICO = "Neumático"
TORNILLO = "Tornillería"
FUND_LISA = "Fundicion lisa"
AISLADOR = "Aislador cerámico"
# Perfil del neumático (radio, posición a lo largo del eje; + = hacia afuera del tren). Flanco con dos nervios, hombros, dos bandas
# exteriores bajas para los tacos, nervio central con una ranura fina. Radio máximo 0.44 m (R_LLANTA).
_MITAD_NEU = [(0.250, 0.1035), (0.268, 0.1075), (0.290, 0.1090), (0.312, 0.1090), (0.318, 0.1115), (0.334, 0.1115), (0.340, 0.1090),
              (0.370, 0.1085), (0.405, 0.1040), (0.422, 0.0960), (0.4320, 0.0880),
              (0.4320, 0.0560), (0.4400, 0.0560), (0.4400, 0.0040), (0.4330, 0.0040)]
PERFIL_NEUMATICO = _MITAD_NEU + [(r, -t) for (r, t) in reversed(_MITAD_NEU)]


def perno(m, centro, radio, largo, eje):
    """Cabeza hexagonal de tornillo o tuerca: caras planas y sin bisel (cuesta 20 triángulos)."""
    with m.ctx(k=""):
        m.cil(TORNILLO, centro, radio, largo, eje, 6, suave=False)


def tubo_(m, mat, pts, radio, segs=8, sub=6):
    """Manguera o cable en modo plano: el sombreado suave sale de los vértices compartidos y el bisel por ángulo triplicaría los triángulos."""
    with m.ctx(k=""):
        m.tubo(mat, pts, radio, segs, sub)


def chico(m, mat, centro, radio, largo, eje, segs=12):
    """Cilindro pequeño sin bisel (arandelas, bridas, tapones, pistones): crestas duras por las normales de las tapas."""
    with m.ctx(k=""):
        m.cil(mat, centro, radio, largo, eje, segs)


def caja_rot(m, mat, c, a, u0, u1, v0, v1, y0, y1, fondo=True):
    """Caja girada un ángulo `a` alrededor de un eje paralelo a Y que pasa por c = (x, z): u va a lo largo del radio (ángulo a medido
    en el plano x-z desde +X hacia +Z), v es tangencial."""
    ca, sa = math.cos(a), math.sin(a)
    if y0 > y1:
        y0, y1 = y1, y0

    def P(u, v, y):
        return (c[0] + u * ca - v * sa, y, c[1] + u * sa + v * ca)

    eu, ev = (ca, 0.0, sa), (-sa, 0.0, ca)
    caras = [((u1, v0, y0), (u1, v1, y0), (u1, v1, y1), (u1, v0, y1), eu),
             ((u0, v0, y0), (u0, v1, y0), (u0, v1, y1), (u0, v0, y1), (-eu[0], 0.0, -eu[2])),
             ((u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1), ev),
             ((u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1), (-ev[0], 0.0, -ev[2])),
             ((u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1), (0.0, 1.0, 0.0)),
             ((u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0), (0.0, -1.0, 0.0))]
    for (p0, p1, p2, p3, d) in (caras if fondo else caras[:1] + caras[2:]):
        poly_hacia(m, mat, [P(*p0), P(*p1), P(*p2), P(*p3)], d)


def llanta(m, xa, s):
    """Rueda de rodadura del lado s: neumático con tacos y ranuras, rin con labio, plato y cubo con tapa, diez tuercas con arandela y
    válvula con tapón."""
    yc, zc = s * 1.02, R_LLANTA

    def Y(t):
        return yc + s * t

    with m.ctx(k=""):  # esquinas duras por vértices propios, sin bisel
        m.revolver_perfil(NEUMATICO, (xa, yc, zc), "y", [(r, s * t) for (r, t) in PERFIL_NEUMATICO], 44)
        n_t = 40
        for banda in (1, -1):  # tacos en las dos bandas bajas, escalonados entre sí
            t0, t1 = sorted((banda * 0.0600, banda * 0.0860))
            for k in range(n_t):
                a = 2 * math.pi * (k + (0.5 if banda > 0 else 0.0)) / n_t
                caja_rot(m, NEUMATICO, (xa, zc), a, 0.4305, 0.4400, -0.0235, 0.0235, Y(t0), Y(t1), fondo=False)
    m.cil(ACERO_MEC, (xa, Y(-0.005), zc), 0.2555, 0.19, "y", 24)                                            # barril del rin
    m.revolver_perfil(ACERO_MEC, (xa, yc, zc), "y", [(0.250, s * 0.1005), (0.272, s * 0.1005), (0.278, s * 0.1065),
                                                     (0.272, s * 0.1125), (0.250, s * 0.1125)], 32)           # labio
    chico(m, FALDON, (xa, Y(0.094), zc), 0.250, 0.012, "y", 28)                                           # disco hundido
    m.cil(ACERO, (xa, Y(0.1045), zc), 0.205, 0.009, "y", 28)                                              # plato
    m.cil(ACERO_MEC, (xa, Y(0.1155), zc), 0.088, 0.013, "y", 24)                                          # cubo
    m.revolver_perfil(ACERO, (xa, yc, zc), "y", [(0.0, s * 0.122), (0.060, s * 0.122), (0.054, s * 0.130), (0.034, s * 0.1355),
                                                 (0.0, s * 0.1375)], 20)                                   # tapa abombada del cubo
    for k in range(10):
        a = 2 * math.pi * k / 10
        xx, zz = xa + 0.145 * math.cos(a), zc + 0.145 * math.sin(a)
        chico(m, TORNILLO, (xx, Y(0.1105), zz), 0.0225, 0.003, "y", 12)                                     # arandela
        perno(m, (xx, Y(0.1185), zz), 0.0175, 0.013, "y")                                          # tuerca hexagonal
    av = math.radians(-40)
    chico(m, LATON, (xa + 0.232 * math.cos(av), Y(0.116), zc + 0.232 * math.sin(av)), 0.006, 0.032, "y", 8)   # vástago de la válvula
    chico(m, LATON, (xa + 0.232 * math.cos(av), Y(0.1335), zc + 0.232 * math.sin(av)), 0.009, 0.010, "y", 8)  # tapón


def rueda_seguridad(m, xa, s):
    """Rueda guía de acero (de emergencia) sobre el riel: banda de rodadura, pestaña por el lado interior, alma con ocho nervios y cubo."""
    with m.ctx(k=""):
        yc, zc = s * 0.7175, R_LLANTA
        m.revolver_perfil(FUND_LISA, (xa, yc, zc), "y", [(0.330, -0.060), (0.395, -0.060), (0.405, -0.050), (0.405, 0.050),
                                                         (0.395, 0.060), (0.330, 0.060)], 32)
        m.revolver_perfil(FUND_LISA, (xa, yc, zc), "y", [(0.400, s * -0.085), (0.428, s * -0.085), (0.440, s * -0.073), (0.440, s * -0.062),
                                                         (0.400, s * -0.062)], 32)                             # pestaña
        m.cil(FUND_LISA, (xa, yc, zc), 0.335, 0.028, "y", 28)                                                 # alma
        m.cil(TORNILLO, (xa, yc, zc), 0.125, 0.15, "y", 24)                                                  # cubo
        for k in range(8):
            caja_rot(m, FUND_LISA, (xa, zc), 2 * math.pi * k / 8, 0.12, 0.335, -0.012, 0.012,
                     yc + s * -0.046, yc + s * -0.012)                                                          # nervios del alma


def freno(m, xa, s):
    """Disco con cubo y tornillos, pinza con dos cachetes, pistones, purgador y manguera."""
    yd, zc = s * 0.895, R_LLANTA
    m.revolver_perfil(ACERO_MEC, (xa, yd, zc), "y", [(0.118, -0.012), (0.190, -0.012), (0.190, 0.012), (0.118, 0.012)], 30)
    chico(m, TORNILLO, (xa, yd, zc), 0.122, 0.010, "y", 28)
    chico(m, TORNILLO, (xa, yd, zc), 0.070, 0.055, "y", 20)
    for k in range(10):
        a = 2 * math.pi * k / 10
        perno(m, (xa + 0.092 * math.cos(a), yd + s * 0.008, zc + 0.092 * math.sin(a)), 0.009, 0.010, "y")
    a = 0.9
    ca, sa = math.cos(a), math.sin(a)
    for (y0, y1) in ((yd - 0.032, yd - 0.012), (yd + 0.012, yd + 0.032)):
        caja_rot(m, FUNDICION, (xa, zc), a, 0.110, 0.205, -0.055, 0.055, y0, y1)                         # cachetes
    caja_rot(m, FUNDICION, (xa, zc), a, 0.195, 0.222, -0.055, 0.055, yd - 0.032, yd + 0.032)             # puente
    for yy in (yd - 0.040, yd + 0.040):
        chico(m, TORNILLO, (xa + 0.15 * ca, yy, zc + 0.15 * sa), 0.021, 0.012, "y", 14)                    # tapas de los pistones
    chico(m, LATON, (xa + 0.226 * ca, yd, zc + 0.226 * sa + 0.004), 0.007, 0.022, "z", 8)                   # purgador
    tubo_(m, CAUCHO, [(xa + 0.20 * ca, yd, zc + 0.20 * sa + 0.01), (xa + 0.12, s * 0.80, 0.84), (xa + 0.02, s * 0.67, 0.93)], 0.012, 6, 3)


def eje_y_reductor(m, xa, ax):
    """Eje, cajas de rodamiento con ménsula a los largueros, carcasa del diferencial con nervios, caja de engranes con tapa, tornillos,
    respiradero y tapón de drenaje."""
    zc = R_LLANTA
    m.cil(ACERO_MEC, (xa, 0.0, zc), 0.07, 2.04, "y", 14)
    for s in (1, -1):
        m.cil(FUNDICION, (xa, s * 0.83, zc), 0.105, 0.10, "y", 20)                                       # caja de rodamiento
        m.box(FUNDICION, xa - 0.09, xa + 0.09, *sorted((s * 0.62, s * 0.80)), 0.40, 0.60)                # ménsula al larguero
        tubo_(m, CABLE, [(xa + 0.06, s * 0.84, 0.55), (xa + 0.20, s * 0.72, 0.62), (xa + 0.16, s * 0.62, 0.79)], 0.009, 6, 3)  # trenza a tierra
    m.revolver_perfil(FUNDICION, (xa, 0.0, zc), "y", [(0.06, -0.26), (0.13, -0.26), (0.19, -0.20), (0.225, -0.10), (0.225, 0.10),
                                                      (0.19, 0.20), (0.13, 0.26), (0.06, 0.26)], 28)     # carcasa
    for t in (-0.15, -0.075, 0.075, 0.15):
        chico(m, FUND_LISA, (xa, t, zc), 0.234, 0.010, "y", 24)                                            # nervios de enfriamiento
    m.box(FUNDICION, xa - 0.17, xa + 0.17, -0.14, 0.14, zc + 0.06, 0.94)                                 # caja de engranes
    m.box(FUNDICION, xa - 0.19, xa + 0.19, -0.15, 0.15, 0.94, 0.98)                                      # brida superior
    chico(m, TORNILLO, (xa, -0.1525, 0.74), 0.075, 0.013, "y", 20)                                         # tapa de inspección
    for k in range(6):
        a = 2 * math.pi * k / 6
        perno(m, (xa + 0.058 * math.cos(a), -0.163, 0.74 + 0.058 * math.sin(a)), 0.0085, 0.008, "y")
    chico(m, LATON, (xa, 0.0, 1.0), 0.014, 0.03, "z", 10)                                                   # respiradero
    chico(m, LATON, (xa, 0.0, zc - 0.232), 0.018, 0.02, "z", 6)                                             # tapón de drenaje
    chico(m, TORNILLO, (xa, 0.1525, 0.68), 0.020, 0.013, "y", 14)                                          # mirilla de aceite


def motor(m, xc):
    """Motor de tracción central: carcasa con aletas y juntas, tapas de extremo con tornillos y tapa de rodamiento, caja de bornes con
    prensaestopas y cables, pies atornillados, caja de sensor y un cardán corto con bridas hacia cada reductor."""
    zm = 0.86
    m.cil(FUNDICION, (xc, 0.0, zm), 0.20, 0.74, "x", 24)
    for k in range(14):
        chico(m, FUND_LISA, (xc - 0.30 + 0.0462 * k, 0.0, zm), 0.218, 0.012, "x", 20)
    for sx in (-1, 1):
        m.revolver_perfil(FUNDICION, (xc, 0.0, zm), "x", [(0.0, sx * 0.37), (0.195, sx * 0.37), (0.190, sx * 0.395), (0.165, sx * 0.425),
                                                          (0.14, sx * 0.44), (0.0, sx * 0.44)], 28)       # tapa de extremo
        chico(m, TORNILLO, (xc + sx * 0.45, 0.0, zm), 0.095, 0.020, "x", 20)                              # tapa del rodamiento
        for k in range(6):
            a = 2 * math.pi * k / 6
            perno(m, (xc + sx * 0.462, 0.118 * math.cos(a), zm + 0.118 * math.sin(a)), 0.011, 0.012, "x")
        chico(m, TORNILLO, (xc + sx * 0.47, 0.0, zm), 0.05, 0.06, "x", 16)                                # punta del eje
        chico(m, TORNILLO, (xc + sx * 0.51, 0.0, zm), 0.066, 0.020, "x", 20)                              # brida del motor
        chico(m, TORNILLO, (xc + sx * 0.53, 0.0, zm), 0.066, 0.020, "x", 20)                              # brida del cardán
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.26
            perno(m, (xc + sx * 0.52, 0.048 * math.cos(a), zm + 0.048 * math.sin(a)), 0.008, 0.050, "x")
        chico(m, TORNILLO, (xc + sx * 0.66, 0.0, zm), 0.028, 0.24, "x", 14)                               # eje del cardán
        chico(m, TORNILLO, (xc + sx * 0.79, 0.0, zm), 0.066, 0.020, "x", 20)                              # brida del reductor
        chico(m, TORNILLO, (xc + sx * 0.81, 0.0, zm), 0.066, 0.020, "x", 20)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.26
            perno(m, (xc + sx * 0.80, 0.048 * math.cos(a), zm + 0.048 * math.sin(a)), 0.008, 0.050, "x")
        m.box(FUNDICION, xc + sx * 0.20, xc + sx * 0.36, -0.33, 0.33, 0.64, 0.70)                       # pie del motor
        for yy in (-0.27, 0.27):
            perno(m, (xc + sx * 0.28, yy, 0.708), 0.014, 0.016, "z")
    m.box(FUNDICION, xc - 0.13, xc + 0.13, -0.345, -0.18, 0.80, 0.98)                                    # caja de bornes
    m.box(TORNILLO, xc - 0.115, xc + 0.115, -0.352, -0.345, 0.81, 0.97)                                  # tapa
    for (dx, dz) in ((-0.098, 0.83), (0.098, 0.83), (-0.098, 0.95), (0.098, 0.95)):
        perno(m, (xc + dx, -0.357, dz), 0.009, 0.008, "y")
    chico(m, LATON, (xc + 0.145, -0.265, 0.89), 0.022, 0.030, "x", 12)                                      # prensaestopas
    chico(m, LATON, (xc - 0.145, -0.265, 0.89), 0.022, 0.030, "x", 12)
    for off in (-0.025, 0.025):
        tubo_(m, CABLE, [(xc + 0.16, -0.265 + off, 0.89), (xc + 0.30, -0.27 + off, 0.96), (xc + 0.45, -0.32 + off, 1.03),
                       (xc + 0.62, -0.42 + off, 1.07)], 0.018, 8, 3)
    m.box(FUNDICION, xc - 0.05, xc + 0.05, 0.18, 0.26, 0.80, 0.88)                                       # caja del sensor de velocidad
    tubo_(m, CABLE, [(xc, 0.26, 0.84), (xc - 0.08, 0.32, 0.92), (xc - 0.20, 0.38, 1.04)], 0.010, 6, 3)


def bogie(m, xc):
    """Bogie de rodadura neumática, ilustrativo: ruedas con neumático, rin y tuercas; ruedas de acero de emergencia; discos y pinzas de freno;
    ejes con reductor; larguero en doble T con nervios; suspensión neumática con fuelle de dos pliegues; amortiguadores inclinados;
    barra estabilizadora; motor central con cardanes; ruedas guía y zapatas colectoras con aislador. Sin planos públicos."""
    zc = R_LLANTA
    for ax in (-1.0, 1.0):
        xa = xc + ax
        for s in (1, -1):
            llanta(m, xa, s)
            rueda_seguridad(m, xa, s)
            freno(m, xa, s)
        eje_y_reductor(m, xa, ax)
        m.box(FUNDICION, xa - 0.09, xa + 0.09, -0.62, 0.62, 0.60, 0.72)                                  # travesaño del eje
        for s in (1, -1):  # amortiguador inclinado entre la ménsula del resorte y la caja de rodamiento
            U = Vector((xc + ax * 0.70, s * 0.80, 0.84))
            L = Vector((xc + ax * 0.92, s * 0.83, 0.55))
            M_ = U.lerp(L, 0.45)
            tubo_(m, TORNILLO, [L, M_], 0.034, 12)
            tubo_(m, TORNILLO, [M_, U], 0.016, 10)
            for p_ in (U, L):
                chico(m, TORNILLO, (p_.x, p_.y, p_.z), 0.026, 0.045, "y", 12)
    for s in (1, -1):
        m.box(FUNDICION, xc - 1.70, xc + 1.70, *sorted((s * 0.54, s * 0.60)), 0.55, 0.74)                # alma del larguero
        m.box(FUNDICION, xc - 1.70, xc + 1.70, *sorted((s * 0.50, s * 0.64)), 0.74, 0.77)                # ala superior
        m.box(FUNDICION, xc - 1.70, xc + 1.70, *sorted((s * 0.50, s * 0.64)), 0.52, 0.55)                # ala inferior
        for k in range(-3, 4):
            xx = xc + 0.46 * k
            m.box(FUNDICION, xx - 0.010, xx + 0.010, *sorted((s * 0.50, s * 0.64)), 0.55, 0.74)          # nervios
        for dx in (-1.0, 1.0):  # suspensión neumática: ménsula, platos, fuelle de dos pliegues y anillo central
            sx_, sy_ = xc + dx * 0.55, s * 0.78
            m.box(FUNDICION, sx_ - 0.20, sx_ + 0.20, *sorted((s * 0.60, s * 0.96)), 0.74, 0.79)
            for (ex, ey) in ((-0.15, 0.06), (0.15, 0.06), (-0.15, 0.30), (0.15, 0.30)):
                perno(m, (sx_ + ex, s * (0.60 + ey), 0.796), 0.012, 0.012, "z")
            chico(m, TORNILLO, (sx_, sy_, 0.806), 0.19, 0.012, "z", 24)
            chico(m, TORNILLO, (sx_, sy_, 1.084), 0.19, 0.012, "z", 24)
            fuelle_ = [(0.14 + 0.03 * math.sin(2 * math.pi * k / 12) ** 2, 0.812 + 0.265 * k / 12) for k in range(13)]
            m.revolver_perfil(GOMA, (sx_, sy_, 0.0), "z", fuelle_ + [(0.09, 1.077), (0.09, 0.812)], 20)
            chico(m, TORNILLO, (sx_, sy_, 0.9445), 0.148, 0.012, "z", 20)                                  # anillo central
            chico(m, LATON, (sx_, s * 0.625, 1.04), 0.012, 0.02, "y", 8)                                    # conexión de aire
            tubo_(m, CAUCHO, [(sx_, s * 0.62, 1.04), (sx_ - dx * 0.15, s * 0.50, 1.03), (sx_ - dx * 0.32, s * 0.40, 0.97)], 0.013, 6, 3)
        for ex in (-1.62, 1.62):  # ruedas guía horizontales: brazo, pivote, rin y neumático
            gx, gy = xc + ex, s * 1.115
            m.box(FUNDICION, gx - 0.06, gx + 0.06, *sorted((s * 0.60, s * 1.13)), 0.50, 0.55)
            chico(m, TORNILLO, (gx, gy, 0.46), 0.022, 0.18, "z", 10)
            chico(m, TORNILLO, (gx, gy, 0.43), 0.07, 0.13, "z", 16)
            perno(m, (gx, gy, 0.50), 0.02, 0.02, "z")
            with m.ctx(k=""):
                m.revolver_perfil(NEUMATICO, (gx, gy, 0.43), "z", [(0.070, -0.060), (0.118, -0.062), (0.130, -0.048), (0.130, 0.048),
                                                                  (0.118, 0.062), (0.070, 0.060)], 24)
        for e in (-1.81, 1.81):  # zapata colectora: brazo, aislador con faldones, patín con placa de desgaste y cable
            zx = xc + e
            m.box(FUNDICION, zx - 0.10, zx + 0.10, *sorted((s * 0.62, s * 1.18)), 0.53, 0.575)
            m.cil(AISLADOR, (zx, s * 1.15, 0.43), 0.030, 0.20, "z", 12)
            for z in (0.38, 0.43, 0.48):
                m.cil(AISLADOR, (zx, s * 1.15, z), 0.045, 0.012, "z", 14)
            m.box(FUNDICION, zx - 0.07, zx + 0.07, *sorted((s * 1.08, s * 1.22)), 0.28, 0.34)
            m.box(ACERO_MEC, zx - 0.07, zx + 0.07, *sorted((s * 1.22, s * 1.226)), 0.285, 0.335)
            tubo_(m, CABLE, [(zx, s * 1.15, 0.53), (xc + e * 0.93, s * 1.00, 0.70), (xc + e * 0.80, s * 0.66, 0.80)], 0.016, 6, 3)
    # barra estabilizadora bajo el travesaño del motor, con brazos hacia las cajas de rodamiento
    tubo_(m, TORNILLO, [(xc - 0.85, -0.80, 0.53), (xc - 0.45, -0.62, 0.49), (xc - 0.45, 0.62, 0.49), (xc - 0.85, 0.80, 0.53)], 0.024, 10, 3)
    for s in (1, -1):
        m.box(FUNDICION, xc - 0.49, xc - 0.41, *sorted((s * 0.54, s * 0.64)), 0.465, 0.515)
    m.box(FUNDICION, xc - 0.55, xc + 0.55, -0.50, 0.50, 0.58, 0.64)                                      # placa del motor
    for sx in (-1, 1):
        for yy in (-0.43, 0.43):
            perno(m, (xc + sx * 0.46, yy, 0.646), 0.015, 0.012, "z")
    motor(m, xc)
    m.box(ETIQUETA, xc + 0.40, xc + 0.52, 0.48, 0.505, 0.80, 0.88)


def fuelle(m, x_extremo, d):
    """Mitad de fuelle (0.15 m) hacia el lado d (+1/-1) a partir del extremo de la caja."""
    xa, xb = (x_extremo, x_extremo + d * G / 2)
    with m.ctx("fuelleTrasero" if d < 0 else "fuelleDelantero"):
        m.box(GOMA, xa, xb, -1.19, 1.19, Z_TOPE - 0.03, Z_TOPE + 0.01)
        m.box(GOMA, xa, xb, -1.19, 1.19, Z_PISO - 0.03, Z_PISO + 0.01)
        for s in (1, -1):
            m.box(GOMA, xa, xb, *sorted((s * 1.15, s * 1.19)), Z_PISO + 0.01, Z_TOPE - 0.03)
        for k in range(1, 4):  # pliegues
            xx = xa + d * G / 2 * k / 4
            for s in (1, -1):
                m.box(CAUCHO, xx - 0.004, xx + 0.004, *sorted((s * 1.145, s * 1.20)), Z_PISO + 0.01, Z_TOPE - 0.03)


def caja_equipo(m, x0, x1, y0, y1, z0, z1, lamas=True):
    """Caja de equipo bajo caja: carcasa, brida, lamas de ventilación en las dos caras laterales, tornillos y placa de precaución."""
    m.box(BASTIDOR, x0, x1, y0, y1, z0, z1)
    m.box(BASTIDOR, x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z1 - 0.04, z1)
    if lamas and x1 - x0 > 0.6 and z1 - z0 > 0.2:
        n = int((x1 - x0 - 0.3) / 0.07)
        for yy in (y0, y1):
            sg = -1 if yy == y0 else 1
            for k in range(n):
                x = x0 + 0.15 + 0.07 * k
                m.box(FUNDICION, x, x + 0.04, *sorted((yy, yy + sg * 0.012)), z0 + 0.06, z1 - 0.10)
    for xx in (x0 + 0.06, x1 - 0.06):
        for yy in (y0, y1):
            m.cil(ACERO_MEC, (xx, yy, z1 + 0.003), 0.012, 0.008, "z", 8)
    m.box(ETIQUETA, x1 - 0.30, x1 - 0.12, y1, y1 + 0.004, z0 + 0.04, z0 + 0.12)


def deposito(m, x, y, z, largo, r):
    m.cil(ACERO_MEC, (x, y, z), r, largo, "x", 20)
    for dx in (-0.35 * largo, 0.35 * largo):
        m.cil(ACERO_MEC, (x + dx, y, z), r * 1.04, 0.02, "x", 20)  # cincha
    m.cil(LATON, (x + largo / 2 + 0.03, y, z), 0.03, 0.06, "x", 10)


def equipo_bajo_caja(m, tipo):
    zt = Z_PISO - 0.11  # cara inferior del bastidor
    if tipo == "M":
        caja_equipo(m, -3.9, -1.1, -0.60, 0.60, 0.50, zt)
        caja_equipo(m, 1.1, 3.9, -0.60, 0.60, 0.50, zt)
        deposito(m, 0.0, 0.85, 0.82, 1.7, 0.15)
        deposito(m, 0.0, -0.85, 0.82, 1.7, 0.15)
    elif tipo == "R":
        caja_equipo(m, -3.2, -0.6, 0.05, 0.95, 0.52, zt)
        caja_equipo(m, 0.6, 3.2, -0.95, -0.05, 0.52, zt)
        caja_equipo(m, -0.4, 0.4, -0.45, 0.45, 0.55, zt, lamas=False)
        deposito(m, 0.0, 0.85, 0.82, 1.9, 0.14)
    elif tipo == "PR":  # ilustrativo: las fuentes no dicen qué equipo lleva
        caja_equipo(m, -3.6, -1.4, -0.70, 0.70, 0.50, zt)
        caja_equipo(m, 1.2, 3.4, -0.95, -0.05, 0.52, zt)
        caja_equipo(m, 1.2, 3.4, 0.05, 0.95, 0.60, zt)
        m.cil(ACERO_MEC, (-0.2, 0.0, 0.80), 0.22, 1.4, "y", 20)
    else:  # Mc
        caja_equipo(m, -3.9, -1.3, -0.60, 0.60, 0.50, zt)
        caja_equipo(m, 1.3, 3.5, 0.05, 0.95, 0.52, zt)
        deposito(m, 0.0, -0.85, 0.82, 1.7, 0.15)
    # tuberías y cables a lo largo del bastidor
    for s in (1, -1):
        m.cil(ACERO_MEC, (0.0, s * 0.42, zt - 0.05), 0.028, 9.6, "x", 10)
        tubo_(m, CABLE, [(-4.8, s * 0.30, zt - 0.03), (-2.4, s * 0.34, zt - 0.06), (0.0, s * 0.30, zt - 0.03), (2.4, s * 0.34, zt - 0.06),
                       (4.8, s * 0.30, zt - 0.03)], 0.016, 8, 4)
        for x in (-4.0, -2.0, 0.0, 2.0, 4.0):
            m.box(ACERO_MEC, x - 0.012, x + 0.012, *sorted((s * 0.38, s * 0.46)), zt - 0.09, zt - 0.01)  # abrazadera


def placa_xz(m, mat, perfil, y0, y1):
    """Sólido convexo: perfil (x, z) extruido entre y0 e y1."""
    cx_ = sum(q[0] for q in perfil) / len(perfil)
    cz_ = sum(q[1] for q in perfil) / len(perfil)
    ctr_ = Vector((cx_, (y0 + y1) / 2, cz_))
    for yy_ in (y0, y1):
        poly_hacia(m, mat, [(q[0], yy_, q[1]) for q in perfil], Vector((0.0, yy_ - (y0 + y1) / 2, 0.0)))
    for i in range(len(perfil)):
        a, b = perfil[i], perfil[(i + 1) % len(perfil)]
        quad = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        mid = sum((Vector(q) for q in quad), Vector((0.0, 0.0, 0.0))) / 4.0
        poly_hacia(m, mat, quad, mid - ctr_)


def arco_xz(xc, ancho, z0, z1, seg=10):
    """Perfil (x, z) de un respaldo: base recta, lados verticales y remate semicircular."""
    r = ancho / 2
    zc = z1 - r
    pts = [(xc + r, z0)]
    for k in range(seg + 1):
        t = math.pi * k / seg
        pts.append((xc + r * math.cos(t), zc + r * math.sin(t)))
    pts.append((xc - r, z0))
    return pts


def interior_bahia(m, x0, x1):
    """Bancas colgadas de la pared (fotos del interior renovado): tina de acero pulido con una tina naranja y un respaldo
    con remate redondo por plaza, patas de acero en los extremos y tubo curvo de acero en cada extremo de la banca.
    36 plazas por coche (Vía Libre)."""
    if x1 - x0 < 0.7:
        return
    plazas = min(4, int((x1 - x0 - 0.16) / 0.45))
    largo = plazas * 0.45
    xa = (x0 + x1) / 2 - largo / 2
    with m.ctx("asientos", "b"):
        for s in (1, -1):
            m.box(PASAMANOS, xa, xa + largo, *sorted((s * 0.84, s * 1.19)), Z_PISO + 0.22, Z_PISO + 0.34)   # tina de acero
            for xe in (xa, xa + largo - 0.02):
                m.box(PASAMANOS, xe, xe + 0.02, *sorted((s * 0.86, s * 1.19)), Z_PISO, Z_PISO + 0.34)        # patas laterales
            m.box(PASAMANOS, xa, xa + largo, *sorted((s * 1.176, s * 1.19)), Z_PISO + 0.34, Z_PISO + 1.02)   # respaldo de acero
            for i in range(plazas):
                xc = xa + 0.45 * (i + 0.5)
                m.cil("Asiento naranja", (xc, s * 1.01, Z_PISO + 0.350), 0.17, 0.024, "z", 28)                # tina del asiento
                placa_xz(m, "Asiento naranja", arco_xz(xc, 0.36, Z_PISO + 0.48, Z_PISO + 0.98), *sorted((s * 1.164, s * 1.176)))
    with m.ctx("pasamanos", "b"):
        for s in (1, -1):
            for xe in (xa - 0.02, xa + largo + 0.02):
                m.tubo(PASAMANOS, [(xe, s * 0.88, Z_PISO + 0.34), (xe, s * 0.84, Z_PISO + 0.62), (xe, s * 0.84, Z_PISO + 1.05),
                                   (xe, s * 0.93, Z_PISO + 1.30), (xe, s * 1.16, Z_PISO + 1.34)], 0.016, 10, 4)


NOMBRE_RAIZ = {"Mc": "NM02_Coche_con_cabina_Mc", "M": "NM02_Coche_motriz_M", "R": "NM02_Coche_remolque_R",
               "PR": "NM02_Coche_remolque_PR"}


# Nariz de la cabina: anillos con la sección de la caja, cada vez más angostos y con el plano del frente ladeado
# (parabrisas inclinado). Valores medidos a ojo sobre las fotos de referencia: no son cotas.
TAN_RAKE = 0.16  # tangente de la inclinación del frente respecto de la vertical (unos 9 grados)
# (t a lo largo de la nariz, semiancho relativo, altura del techo, peso del ladeo)
ANILLOS_NARIZ = [(0.00, 1.000, 3.590, 0.00), (0.45, 0.990, 3.575, 0.15), (0.75, 0.965, 3.545, 0.55),
                 (0.92, 0.925, 3.470, 0.85), (1.00, 0.865, 3.320, 1.00)]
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
        return FALDON
    if zm < 0.90:
        return FALDON
    if zm < 1.14:
        return NARANJA
    return FRENTE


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




def mascara(z_base, y_med, z_top, r, seg=5):
    """Contorno de la máscara negra: base recta y esquinas superiores redondeadas."""
    pts = [(y_med, z_base)]
    for (cy, cz, a0) in ((y_med - r, z_top - r, 0), (-y_med + r, z_top - r, 90)):
        for k in range(seg + 1):
            ang = math.radians(a0 + 90 * k / seg)
            pts.append((cy + r * math.cos(ang), cz + r * math.sin(ang)))
    pts.append((-y_med, z_base))
    return pts

def contorno_desplazado(pts, e):
    """Contorno (y, z) desplazado e metros hacia afuera siguiendo las normales de sus vértices (sirve para formas no convexas)."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2.0
    sg = 1.0 if area > 0 else -1.0

    def normal(a, b):
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz) or 1.0
        return (dz / ln * sg, -dx / ln * sg)

    out = []
    for i in range(n):
        n1, n2 = normal(pts[i - 1], pts[i]), normal(pts[i], pts[(i + 1) % n])
        nx, nz = n1[0] + n2[0], n1[1] + n2[1]
        ln = math.hypot(nx, nz) or 1.0
        nx, nz = nx / ln, nz / ln
        c = max(n1[0] * nx + n1[1] * nz, 0.5)
        out.append((pts[i][0] + nx * e / c, pts[i][1] + nz * e / c))
    return out


def contorno_escalado(pts, e):
    """Contorno (y, z) desplazado e metros hacia adentro (e < 0 hacia afuera), por escala respecto al centroide."""
    cy = sum(q[0] for q in pts) / len(pts)
    cz = sum(q[1] for q in pts) / len(pts)
    rm = sum(math.hypot(q[0] - cy, q[1] - cz) for q in pts) / len(pts)
    f = 1.0 - e / rm
    return [(cy + (q[0] - cy) * f, cz + (q[1] - cz) * f) for q in pts]


def extrusion_cara(m, mat, cont, cara, n_f, d0, d1, chaflan=0.006):
    """Pieza saliente sobre la cara del frente: pared desde d0, chaflán y tapa elevada a d1."""
    c0 = [cara(y, z, d0) for (y, z) in cont]
    cm = [cara(y, z, d1 - chaflan) for (y, z) in cont]
    c1 = [cara(y, z, d1) for (y, z) in contorno_escalado(cont, chaflan)]
    ctr = Vector((sum(q[0] for q in c0) / len(c0), sum(q[1] for q in c0) / len(c0), sum(q[2] for q in c0) / len(c0)))
    n = len(cont)
    for i in range(n):
        j = (i + 1) % n
        for (a, b, c, d) in ((c0[i], c0[j], cm[j], cm[i]), (cm[i], cm[j], c1[j], c1[i])):
            mid = (Vector(a) + Vector(b) + Vector(c) + Vector(d)) / 4.0
            poly_hacia(m, mat, [a, b, c, d], mid - ctr)
    poly_hacia(m, mat, c1, n_f)


def anillo_cara(m, mat, ext, inte, cara, n_f, d0, d1):
    """Marco entre dos contornos con el mismo número de puntos: tapa elevada a d1 y pared exterior desde d0."""
    n = len(ext)
    for i in range(n):
        j = (i + 1) % n
        poly_hacia(m, mat, [cara(*ext[i], d1), cara(*ext[j], d1), cara(*inte[j], d1), cara(*inte[i], d1)], n_f)
        ctr = Vector(cara(*ext[i], d0))
        a, b = cara(*ext[i], d0), cara(*ext[j], d0)
        c, d = cara(*ext[j], d1), cara(*ext[i], d1)
        mid = (Vector(a) + Vector(b) + Vector(c) + Vector(d)) / 4.0
        cy = sum(q[0] for q in ext) / n
        cz = sum(q[1] for q in ext) / n
        mid_y, mid_z = (ext[i][0] + ext[j][0]) / 2, (ext[i][1] + ext[j][1]) / 2
        out = Vector((0.0, mid_y - cy, mid_z - cz))
        poly_hacia(m, mat, [a, b, c, d], out)


def barra_cara(m, mat, cara, n_f, a, b, ancho, d0, d1):
    """Barra prismática sobre la cara del frente entre dos puntos (y, z), con ancho y espesor (d0 a d1)."""
    (y0, z0), (y1, z1) = a, b
    ln = math.hypot(y1 - y0, z1 - z0)
    ny, nz = -(z1 - z0) / ln * ancho / 2, (y1 - y0) / ln * ancho / 2
    esq = [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]
    base = [cara(y, z, d0) for (y, z) in esq]
    tope = [cara(y, z, d1) for (y, z) in esq]
    ctr = sum((Vector(q) for q in base + tope), Vector((0.0, 0.0, 0.0))) / 8.0
    for i in range(4):
        j = (i + 1) % 4
        quad = [base[i], base[j], tope[j], tope[i]]
        mid = sum((Vector(q) for q in quad), Vector((0.0, 0.0, 0.0))) / 4.0
        poly_hacia(m, mat, quad, mid - ctr)
    poly_hacia(m, mat, tope, n_f)


def faro_redondo(m, xc_fn, s_, yy, zz, rr, grande):
    """Faro con bisel de acero, aro oscuro, lente abombada, reflector interior y (en los grandes) corona de ocho puntos LED.
    Se arma con el eje en X sobre el óvalo y luego se inclina con la cara del frente (TAN_RAKE) para que apoye parejo."""
    mats = (FUNDICION, ACERO, FARO, GOMA)
    marca = {mt: len(m._b(mt).verts) for mt in mats}
    x0 = xc_fn(zz) + 0.026  # apoyo: 4 mm dentro del óvalo, que sobresale 3 cm de la cara
    c = (x0, s_ * yy, zz)
    m.revolver(FUNDICION, c, "x", [(0.0, 0.0), (rr + 0.034, 0.0), (rr + 0.034, 0.010), (rr + 0.024, 0.014), (0.0, 0.014)], 28)
    m.revolver(ACERO, c, "x", [(0.0, 0.004), (rr + 0.016, 0.004), (rr + 0.016, 0.014), (rr + 0.010, 0.018), (0.0, 0.018)], 28)
    m.revolver(FARO, c, "x", [(0.0, 0.012), (rr, 0.012), (rr * 0.92, 0.021), (rr * 0.60, 0.029), (0.0, 0.032)], 28)
    m.revolver(ACERO, c, "x", [(0.0, 0.028), (rr * 0.44, 0.026), (rr * 0.40, 0.034), (0.0, 0.036)], 18)
    if grande:
        for k in range(8):
            a = 2 * math.pi * k / 8
            m.cil(GOMA, (x0 + 0.027, s_ * yy + rr * 0.72 * math.cos(a), zz + rr * 0.72 * math.sin(a)), 0.0065, 0.006, "x", 10)
    ang = math.atan(TAN_RAKE)
    ca, sa = math.cos(ang), math.sin(ang)
    for mt in mats:
        b = m._b(mt)
        b.verts.ensure_lookup_table()
        for v in b.verts[marca[mt]:]:
            dx, dz = v.co.x - c[0], v.co.z - c[2]
            v.co.x = c[0] + dx * ca - dz * sa
            v.co.z = c[2] + dx * sa + dz * ca


LUZ_V = "Luz verde / pulsador"
LUZ_A = "Luz ámbar / pulsador"
ROJO_EQ = "Pintura roja de equipo"
VERDE_EQ = "Pintura verde de equipo"


def cabina_detalle(m, x_f, x_mamp, xg, z_tc):
    """Interior de la cabina del conductor: tablero con pantallas, botoneras y controlador, butaca, gabinetes, extintor, mampara y techo.
    La distribución es ilustrativa: no sale de planos ni de fotos de la cabina. Todo va en modo plano (sin bisel)."""
    xb = x_mamp + 0.05
    x0, z0 = x_f - 0.98, 1.86                        # arista trasera del tablero inclinado
    a = math.atan2(0.19, 0.36)
    ca, sa = math.cos(a), math.sin(a)
    largo = math.hypot(0.36, 0.19)                   # largo de la pendiente del tablero

    def tab(mat, s0, s1, y0, y1, v0, v1):
        """Caja sobre el tablero: s a lo largo de la pendiente desde la arista trasera, v perpendicular hacia arriba."""
        caja_rot(m, mat, (x0, z0), a, s0, s1, v0, v1, y0, y1)

    def sobre(sp, v):
        return x0 + sp * ca - v * sa, z0 + sp * sa + v * ca

    # --- tablero: dos pantallas con marco, botonera de puertas a la derecha del conductor, interruptores y controlador a la izquierda
    for yc in (-0.30, 0.04):
        tab(GOMA, 0.045, 0.36, yc - 0.155, yc + 0.155, 0.0, 0.010)
        tab("Pantalla de cabina", 0.075, 0.33, yc - 0.125, yc + 0.125, 0.010, 0.0115)
        for i, mat in enumerate((LUZ_B, LUZ_V, LUZ_R, LUZ_A, LUZ_B, LUZ_V)):
            yy = yc - 0.10 + 0.04 * i
            tab(mat, 0.012, 0.034, yy - 0.011, yy + 0.011, 0.0, 0.008)
    tab(GOMA, 0.05, 0.36, -0.82, -0.48, 0.0, 0.006)
    for r, sc in enumerate((0.12, 0.25)):
        for c, yc in enumerate((-0.74, -0.65, -0.56)):
            tab((LUZ_V, LUZ_V, LUZ_R, LUZ_B, LUZ_A, LUZ_B)[r * 3 + c], sc - 0.025, sc + 0.025, yc - 0.03, yc + 0.03, 0.006, 0.020)
    tab(GOMA, 0.05, 0.36, 0.56, 0.82, 0.0, 0.006)
    for r, sc in enumerate((0.12, 0.22)):
        for k in range(5):
            yy = 0.60 + 0.045 * k
            tab(ACERO, sc - 0.006, sc + 0.006, yy - 0.006, yy + 0.006, 0.006, 0.026 if (k + r) % 2 else 0.018)
    for k, mat in enumerate((LUZ_V, LUZ_V, LUZ_A, LUZ_R, LUZ_B)):
        yy = 0.60 + 0.045 * k
        tab(mat, 0.29, 0.31, yy - 0.010, yy + 0.010, 0.006, 0.012)
    tab(ACERO_MEC, 0.09, 0.15, 0.235, 0.295, 0.0, 0.010)                       # seta de emergencia
    xs, zs = sobre(0.12, 0.010)
    m.cil(ROJO_EQ, (xs, 0.265, zs + 0.014), 0.024, 0.028, "z", 16)
    tab(GOMA, 0.10, 0.25, 0.34, 0.50, 0.0, 0.05)                               # controlador de marcha
    tab(ACERO, 0.11, 0.24, 0.35, 0.49, 0.05, 0.055)
    xs, zs = sobre(0.17, 0.055)
    m.cil(ACERO_MEC, (xs, 0.42, zs + 0.06), 0.010, 0.12, "z", 10)
    m.cil(GOMA, (xs, 0.42, zs + 0.125), 0.016, 0.085, "y", 12)
    m.cil(FUNDICION, (xs, 0.42, zs + 0.125), 0.021, 0.02, "y", 12)
    tab(ACERO, largo - 0.012, largo, -0.82, 0.82, 0.0, 0.012)                  # moldura del borde delantero
    # cara del tablero que mira al conductor: paneles de servicio con tornillos y zócalo
    for (ya, yb) in ((-0.62, -0.12), (0.10, 0.62)):
        m.box(GOMA, x0 - 0.012, x0, ya, yb, 1.36, 1.72)
        for yy in (ya + 0.03, yb - 0.03):
            for zz in (1.39, 1.69):
                perno(m, (x0 - 0.015, yy, zz), 0.008, 0.006, "x")
    m.box(ACERO_MEC, x0 - 0.010, x0, -0.82, 0.82, Z_PISO, Z_PISO + 0.07)
    # repisa bajo la luna: rejilla del desempañador y cortinilla enrollada
    xr = x_f - 0.58
    m.box(GOMA, xr, xr + 0.20, -0.70, 0.70, 1.84, 1.846)
    for k in range(41):
        yy = -0.70 + 0.035 * k
        m.box(ACERO_MEC, xr + 0.01, xr + 0.19, yy - 0.003, yy + 0.003, 1.846, 1.856)
    m.cil(GOMA, (xg(2.74) - 0.05, 0.0, 2.74), 0.022, 1.70, "y", 14)
    for sy in (-0.82, 0.82):
        m.box(ACERO_MEC, xg(2.74) - 0.07, xg(2.74) - 0.03, sy - 0.015, sy + 0.015, 2.70, 2.78)

    # --- butaca del conductor con pedestal, cojín, alas, apoyacabezas y reposabrazos
    xa_, xz_ = x_f - 1.62, x_f - 1.20
    m.cil(ACERO_MEC, (x_f - 1.43, -0.20, Z_PISO + 0.015), 0.16, 0.03, "z", 20)
    m.cil(FUNDICION, (x_f - 1.43, -0.20, Z_PISO + 0.20), 0.045, 0.34, "z", 14)
    m.box("Consola cabina", x_f - 1.58, x_f - 1.28, -0.34, -0.06, Z_PISO + 0.35, Z_PISO + 0.40)
    with m.ctx(k="b"):  # tapizado con bisel grande: cojín, alas, respaldo y apoyacabezas redondeados
        m.box("Butaca cabina", xa_, xz_, -0.41, 0.01, Z_PISO + 0.40, Z_PISO + 0.48)
        for (ya, yb) in ((-0.41, -0.37), (-0.03, 0.01)):
            m.box("Butaca cabina", xa_ + 0.03, xz_ - 0.02, ya, yb, Z_PISO + 0.48, Z_PISO + 0.51)
        m.box("Butaca cabina", x_f - 1.66, x_f - 1.58, -0.40, 0.00, Z_PISO + 0.48, Z_PISO + 1.08)
        for (ya, yb) in ((-0.40, -0.36), (-0.04, 0.00)):
            m.box("Butaca cabina", x_f - 1.66, x_f - 1.50, ya, yb, Z_PISO + 0.60, Z_PISO + 1.00)
        m.box("Butaca cabina", x_f - 1.67, x_f - 1.60, -0.34, -0.06, Z_PISO + 1.10, Z_PISO + 1.30)
    m.box(ACERO_MEC, x_f - 1.645, x_f - 1.625, -0.21, -0.19, Z_PISO + 1.08, Z_PISO + 1.12)
    for (ya, yb) in ((-0.44, -0.40), (0.00, 0.04)):
        m.box(GOMA, x_f - 1.58, x_f - 1.28, ya, yb, Z_PISO + 0.60, Z_PISO + 0.64)
        m.box(ACERO_MEC, x_f - 1.56, x_f - 1.54, (ya + yb) / 2 - 0.006, (ya + yb) / 2 + 0.006, Z_PISO + 0.48, Z_PISO + 0.60)
    m.box(GOMA, x_f - 1.16, x_f - 1.02, -0.34, -0.06, Z_PISO, Z_PISO + 0.045)   # pedal de hombre muerto
    m.box(ACERO_MEC, x_f - 1.15, x_f - 1.03, -0.33, -0.07, Z_PISO + 0.045, Z_PISO + 0.050)

    # --- paredes laterales: la pared se abre de y = 0.89 (luna) a 1.15 (mampara), así que cada pieza sigue esa inclinación
    x_ref = xg(1.84)

    def y_p(x):
        return 0.89 + 0.26 * (x_ref - x) / (x_ref - xb)

    def losa(mat, s_, xa, xz, za, zz, prof):
        """Caja pegada a la pared lateral del lado s_, con la cara interior a `prof` de la pared y siguiendo su inclinación."""
        pts_i = [(xa, s_ * (y_p(xa) - prof)), (xz, s_ * (y_p(xz) - prof))]
        pts_a = [(xa, s_ * (y_p(xa) + 0.03)), (xz, s_ * (y_p(xz) + 0.03))]
        (xi0, yi0), (xi1, yi1) = pts_i
        (xa0, ya0), (xa1, ya1) = pts_a
        poly_hacia(m, mat, [(xi0, yi0, za), (xi1, yi1, za), (xi1, yi1, zz), (xi0, yi0, zz)], (0.0, -s_, 0.0))
        poly_hacia(m, mat, [(xi0, yi0, zz), (xi1, yi1, zz), (xa1, ya1, zz), (xa0, ya0, zz)], (0.0, 0.0, 1.0))
        poly_hacia(m, mat, [(xi0, yi0, za), (xi1, yi1, za), (xa1, ya1, za), (xa0, ya0, za)], (0.0, 0.0, -1.0))
        poly_hacia(m, mat, [(xi0, yi0, za), (xa0, ya0, za), (xa0, ya0, zz), (xi0, yi0, zz)], (-1.0, 0.0, 0.0))
        poly_hacia(m, mat, [(xi1, yi1, za), (xa1, ya1, za), (xa1, ya1, zz), (xi1, yi1, zz)], (1.0, 0.0, 0.0))

    def ap(mat, s_, xc, wx, za, zz, prof, dep):
        """Pieza pequeña apoyada sobre una losa (`prof` es la profundidad de la cara de la losa)."""
        yy0, yy1 = sorted((s_ * (y_p(xc) - prof), s_ * (y_p(xc) - prof - dep)))
        m.box(mat, xc - wx / 2, xc + wx / 2, yy0, yy1, za, zz)

    for s_ in (1, -1):  # la pared baja de y = 0.89 a 1.15 y su borde inferior va del tablero al piso: se rellena el triángulo de abajo
        poly_hacia(m, MARFIL, [(x_ref, s_ * 0.89, 1.84), (xb, s_ * 1.15, Z_PISO), (x_ref, s_ * 0.89, Z_PISO)], (0.0, -s_, 0.0))
        losa(ZOCALO, s_, xb + 0.02, x_ref - 0.30, Z_PISO, Z_PISO + 0.14, 0.012)
    # gabinete de interruptores en la pared derecha del conductor
    xg0, xg1 = xb + 0.35, xb + 0.95
    losa("Puerta gris", -1, xg0, xg1, 1.55, 2.65, 0.06)
    xm = (xg0 + xg1) / 2
    ap(GOMA, -1, xm, 0.004, 1.56, 2.64, 0.06, 0.004)                           # juntas de las hojas
    for r in range(5):
        zc = 1.66 + 0.19 * r
        for k in range(9):  # franja de etiquetas por tramos, para que siga la inclinación de la pared
            ap("Consola cabina", -1, xg0 + 0.04 + 0.065 * k, 0.066, zc - 0.075, zc + 0.075, 0.06, 0.004)
        for k in range(8):
            xx = xg0 + 0.07 + 0.065 * k
            ap(LUZ_V if (3 * k + 2 * r) % 11 == 0 else GOMA, -1, xx, 0.028, zc - 0.03, zc + 0.03, 0.06, 0.014)
    ap(ACERO, -1, xg1 - 0.04, 0.018, 2.05, 2.25, 0.06, 0.018)                  # tirador
    # extintor y botiquín en la pared izquierda
    xe = xb + 0.55
    losa(ACERO_MEC, 1, xe - 0.10, xe + 0.10, 1.58, 2.08, 0.012)
    ye = y_p(xe) - 0.012 - 0.07
    m.cil(ROJO_EQ, (xe, ye, 1.80), 0.065, 0.38, "z", 18)
    for zz in (1.72, 1.90):
        m.cil(ACERO_MEC, (xe, ye, zz), 0.069, 0.028, "z", 18)
    m.cil(ACERO_MEC, (xe, ye, 2.02), 0.030, 0.07, "z", 12)
    m.box(ACERO_MEC, xe - 0.045, xe + 0.045, ye - 0.015, ye + 0.015, 2.04, 2.07)
    m.cil(ACERO_MEC, (xe + 0.035, ye - 0.02, 2.00), 0.017, 0.02, "y", 12)
    tubo_(m, GOMA, [(xe - 0.025, ye - 0.02, 2.02), (xe - 0.10, ye - 0.06, 1.98), (xe - 0.11, ye - 0.07, 1.84)], 0.008, 8, 3)
    m.cil(GOMA, (xe - 0.11, ye - 0.07, 1.82), 0.014, 0.05, "z", 10)
    xk = xb + 1.08
    losa("Pintura blanca exterior", 1, xk - 0.12, xk + 0.12, 1.85, 2.10, 0.09)
    ap(VERDE_EQ, 1, xk, 0.022, 1.925, 2.025, 0.09, 0.006)
    ap(VERDE_EQ, 1, xk, 0.090, 1.962, 1.988, 0.09, 0.006)

    # --- mampara: marco de la puerta de paso, gabinete con persiana, cartelera y poste
    for (ya, yb) in ((-0.45, -0.425), (0.175, 0.20)):
        m.box(ACERO_MEC, x_mamp - 0.004, xb + 0.012, ya, yb, Z_PISO, Z_V1)
    m.box(ACERO_MEC, x_mamp - 0.004, xb + 0.012, -0.45, 0.20, Z_V1 - 0.025, Z_V1)
    m.box("Puerta gris", xb, xb + 0.03, 0.38, 1.10, 1.45, 2.65)
    for k in range(9):
        zz = 1.58 + 0.055 * k
        m.box(GOMA, xb + 0.03, xb + 0.036, 0.46, 1.02, zz, zz + 0.014)
    m.box(ACERO, xb + 0.03, xb + 0.05, 1.04, 1.06, 2.00, 2.20)
    m.box("Pintura blanca exterior", xb, xb + 0.008, -1.05, -0.62, 1.95, 2.40)
    m.cil(ACERO, (xb + 0.06, -0.55, (Z_PISO + 2.50) / 2), 0.014, 2.50 - Z_PISO, "z", 10)

    # --- techo: altavoz y rejilla de ventilación
    m.cil(ACERO_MEC, (x_f - 1.50, 0.55, z_tc - 0.010), 0.07, 0.02, "z", 16)
    m.cil(GOMA, (x_f - 1.50, 0.55, z_tc - 0.021), 0.055, 0.004, "z", 16)
    m.box(GOMA, x_f - 2.30, x_f - 2.00, -0.30, 0.30, z_tc - 0.012, z_tc)
    for k in range(6):
        yy = -0.25 + 0.10 * k
        m.box(ACERO_MEC, x_f - 2.28, x_f - 2.02, yy - 0.012, yy + 0.012, z_tc - 0.020, z_tc - 0.012)



def interior_puerta(m, d):
    """Hueco de puerta por dentro: pantalla de aviso con lámparas de cierre sobre el dintel (matriz de puntos ámbar, sin texto), línea
    amarilla de seguridad en el piso y altavoces en el techo. Distribución ilustrativa."""
    for s in (1, -1):
        with m.ctx(LADO[s]):
            ya, yb = sorted((s * 1.19, s * 1.165))
            m.box(OSCURA, d - 0.56, d + 0.56, ya, yb, 3.165, 3.285)
            yl0, yl1 = sorted((s * 1.165, s * 1.1625))
            for k in range(24):
                xx = d - 0.345 + 0.03 * k
                m.box(LUZ_A, xx - 0.0105, xx + 0.0105, yl0, yl1, 3.205, 3.245)
            for sx in (-1, 1):
                m.cil(LUZ_R, (d + sx * 0.47, s * 1.1635, 3.225), 0.02, 0.006, "y", 14)
        with m.ctx("interior"):
            m.box("Señal amarilla", d - 0.65, d + 0.65, *sorted((s * 0.93, s * 0.985)), Z_PISO, Z_PISO + 0.003)
        with m.ctx("techoInterior"):
            m.cil(ACERO_MEC, (d, s * 0.60, Z_TECHO_INT - 0.037), 0.05, 0.014, "z", 18)
            m.cil(GOMA, (d, s * 0.60, Z_TECHO_INT - 0.0445), 0.038, 0.004, "z", 18)


def construir_coche(tipo, materiales):
    """Devuelve (malla del coche, lista de hojas de puerta [(nombre, x del centro, malla local)])."""
    cab = tipo == "Mc"
    m = Malla()
    x_r = -(P / 2 - G / 2)
    x_f = P / 2 if cab else (P / 2 - G / 2)
    x_nariz = x_f - 1.2
    x_mamp = x_f - 2.68  # mampara de la cabina: la cabina mide unos 2.7 m en las fotos
    puertas = [x_f - 11.78, x_f - 7.78, x_f - 3.78] if cab else [-6.0, -2.0, 2.0, 6.0]  # de atrás hacia adelante
    x_fin_pas = x_mamp if cab else x_f
    x_caja_f = x_nariz if cab else x_f
    x_fin_muro = puertas[-1] + 0.65 if cab else x_f  # en la cabina el flanco pintado empieza en el borde de la última puerta

    # límites de bahías
    lim = [x_r]
    for d in puertas:
        lim += [d - 0.65, d + 0.65]
    lim.append(x_fin_muro)
    bahias = [(lim[i], lim[i + 1]) for i in range(0, len(lim), 2)]
    for (a, b) in bahias:
        bahia(m, a, b)
        interior_bahia(m, a, b)

    hojas = []
    for n, d in enumerate(puertas, 1):
        marco_puerta(m, d)
        with m.ctx("pasamanos", "b"):
            for s in (1, -1):
                m.cil(PASAMANOS, (d, s * 0.55, (Z_PISO + Z_RIEL) / 2), 0.02, Z_RIEL - Z_PISO, "z", 12)
            m.cil(PASAMANOS, (d, 0.0, (Z_PISO + Z_TECHO_INT) / 2), 0.022, Z_TECHO_INT - Z_PISO, "z", 12)   # poste central
        with m.ctx("interior", "b"):
            for s in (1, -1):
                for sx in (-1, 1):  # topes naranjas al pie de las jambas, como en las fotos del interior
                    xj = d + sx * 0.67
                    placa_xz(m, "Asiento naranja", [(xj, Z_PISO), (xj + sx * 0.09, Z_PISO), (xj + sx * 0.05, Z_PISO + 0.34), (xj, Z_PISO + 0.34)],
                             *sorted((s * 1.04, s * 1.19)))
                    m.box(ACERO, xj + sx * 0.12, xj + sx * 0.152, *sorted((s * 1.172, s * 1.19)), Z_PISO + 0.62, Z_PISO + 1.55)  # asidero empotrado
        with m.ctx("interior"):
            m.cil("Calcomanía de piso", (d, 0.0, Z_PISO + 0.0025), 0.50, 0.005, "z", 48)   # calcomanía circular en el piso
        interior_puerta(m, d)
        for s in (1, -1):
            for h in (-1, 1):
                hojas.append((f"Puerta_S{s}_{n}_Hoja_{h}", d + h * 0.3375, hoja_puerta(s, 0.6275, -h)))
    with m.ctx("pasamanos", "b"):
        for s in (1, -1):
            m.cil(PASAMANOS, ((x_r + x_fin_pas) / 2, s * 0.55, Z_RIEL), 0.02, (x_fin_pas - x_r) - 0.6, "x", 12)
            for k in range(int((x_fin_pas - x_r - 1.2) / 0.9) + 1):  # soportes del pasamanos al techo
                x = x_r + 0.6 + 0.9 * k
                if x < x_fin_pas - 0.5:
                    m.cil(PASAMANOS, (x, s * 0.55, (Z_RIEL + Z_TECHO_INT) / 2), 0.009, Z_TECHO_INT - Z_RIEL, "z", 8)

    # zona de cabina
    if cab:
        x_pc = x_f - 1.83  # puerta de la cabina, de una hoja; a unos 1.8 m del frente en las fotos (posición aproximada)
        flanco_cabina(m, x_fin_muro, x_nariz, x_pc - 0.38, x_pc + 0.38, x_fin_muro)
        marco_puerta(m, x_pc, 0.38, con_muro=False)
        for s in (1, -1):
            hojas.append((f"Puerta_cabina_S{s}", x_pc, hoja_puerta(s, 0.745, 0, tiene_sello=False)))
        with m.ctx("cabinaInterior"):
            # mampara con puerta de paso
            m.box(MARFIL, x_mamp, x_mamp + 0.05, -1.19, -0.45, Z_PISO, Z_TECHO_INT)
            m.box(MARFIL, x_mamp, x_mamp + 0.05, 0.20, 1.19, Z_PISO, Z_TECHO_INT)
            m.box(MARFIL, x_mamp, x_mamp + 0.05, -0.45, 0.20, Z_V1, Z_TECHO_INT)
            m.box(PISO, x_mamp, x_f - 0.35, -1.19, 1.19, Z_PISO - 0.08, Z_PISO)

    # piso claro, cielo interior con lámparas laterales y paneles de ventilación naranjas (fotos del interior renovado)
    with m.ctx("interior"):
        m.box("Piso interior claro", x_r, x_fin_pas, -1.19, 1.19, Z_PISO - 0.08, Z_PISO)
    with m.ctx("techoInterior"):
        m.box(MARFIL, x_r, x_fin_pas, -1.19, 1.19, Z_TECHO_INT - 0.03, Z_TECHO_INT)
        for s in (1, -1):  # lámparas fluorescentes a lo largo de los dos bordes
            m.box(LUZ_I, x_r + 0.5, x_fin_pas - 0.5, *sorted((s * 0.80, s * 0.98)), Z_TECHO_INT - 0.045, Z_TECHO_INT - 0.03)
        for k in range(3):
            xv = x_r + (x_fin_pas - x_r) * (k + 0.5) / 3
            m.box("Panel de ventilación naranja", xv - 0.55, xv + 0.55, -0.40, 0.40, Z_TECHO_INT - 0.045, Z_TECHO_INT - 0.03)
            for j, r_ in enumerate((0.33, 0.27, 0.21, 0.15, 0.09)):  # difusor redondo de anillos concéntricos
                m.cil("Panel de ventilación naranja" if j % 2 == 0 else "Rejilla naranja", (xv, 0.0, Z_TECHO_INT - 0.045 - 0.008 * (j + 0.5)),
                      r_, 0.008, "z", 36)
    with m.ctx("bastidor", "b"):
        m.box(BASTIDOR, x_r, x_caja_f, -1.10, 1.10, Z_PISO - 0.11, Z_PISO - 0.08)
    with m.ctx("equipoBajoCaja", "b"):
        equipo_bajo_caja(m, tipo)
    for xb, gb in ((-X_BOGIE, "bogieTrasero"), (X_BOGIE, "bogieDelantero")):
        with m.ctx(gb, "b"):
            bogie(m, xb)

    # techo (prisma entre el techo interior y el arco), nervaduras longitudinales como en las fotos
    with m.ctx("roof", "b"):
        arco = PERFIL[2:13]
        m.prisma_x(TECHO, [(y, z) for (y, z) in arco], x_r, x_caja_f)
        m.box(TECHO, x_r + 1.0, x_caja_f - 1.0, -0.5, 0.5, PERFIL[7][1], ALTO)
        sup = [(y, z) for (y, z) in _MITAD[2:]]  # de la pared al centro, y decreciente

        def z_arco(y):
            y = abs(y)
            for (y0, z0), (y1, z1) in zip(sup, sup[1:]):
                if y1 <= y <= y0:
                    return z0 + (z1 - z0) * (y0 - y) / (y0 - y1)
            return sup[-1][1]

        for yy in (-1.14, -0.95, -0.62, -0.30, 0.0, 0.30, 0.62, 0.95, 1.14):
            m.box(TECHO, x_r + 0.6, x_caja_f - 0.6, yy - 0.018, yy + 0.018, z_arco(yy) - 0.004, z_arco(yy) + 0.009)

    # fuelles en los extremos con pasillo
    fuelle(m, x_r, -1)
    if not cab:
        fuelle(m, x_f, +1)

    if cab:
        m.g = "frenteCabina"  # nariz, cara, luces y defensa: una pieza propia del despiece (se restablece al final)
        x_cara = x_f - 0.10  # la cara del frente queda 10 cm atrás: defensa y rejillas sobresalen sin pasar de x_f
        anillos = [anillo_nariz(x_nariz + t * (x_cara - x_nariz), sy, zt, w) for (t, sy, zt, w) in ANILLOS_NARIZ]
        nv = len(PERFIL_N)
        cache = {}

        def vert(mat, ri, i):
            k = (mat, ri, i)
            if k not in cache:
                cache[k] = m._b(mat).verts.new(anillos[ri][i])
            return cache[k]

        # nariz con vértices compartidos y caras suaves (el sombreado se redondea entre anillos)
        for ri in range(len(anillos) - 1):
            for i in range(nv):
                j = (i + 1) % nv
                mat = mat_arista_nariz(i)
                try:
                    f = m._b(mat).faces.new((vert(mat, ri, i), vert(mat, ri, j), vert(mat, ri + 1, j), vert(mat, ri + 1, i)))
                    f.smooth = True
                except ValueError:
                    pass
        # cara del frente: abanico desde el centro del último anillo
        r = anillos[-1]
        cx = sum(p[0] for p in r) / len(r)
        cy = sum(p[1] for p in r) / len(r)
        cz = sum(p[2] for p in r) / len(r)
        cn = 1.0 / math.sqrt(1.0 + TAN_RAKE ** 2)  # normal del plano del frente: (cn, 0, cn * TAN_RAKE)

        def sobre(p, d):
            """Punto p desplazado d metros sobre la cara del frente, hacia afuera."""
            return (p[0] + d * cn, p[1], p[2] + d * cn * TAN_RAKE)

        def cara(y, z, d):
            return sobre((x_cara - (z - 0.78) * TAN_RAKE, y, z), d)

        n_f = (1.0, 0.0, TAN_RAKE)
        vent = rect_redondeado(-0.89, 0.89, 1.84, 2.80, 0.10, 3)  # hueco de la luna del parabrisas

        def plano_con_hueco(mat, ext3, hueco3):
            """Polígono plano con un hueco (triangulado), orientado hacia afuera del frente."""
            pts = [Vector(q) for q in ext3] + [Vector(q) for q in hueco3]
            for tri in tessellate_polygon([[Vector(q) for q in ext3], [Vector(q) for q in hueco3]]):
                poly_hacia(m, mat, [pts[i] for i in tri], n_f)

        plano_con_hueco(FRENTE, [tuple(q) for q in r], [cara(y, z, 0.0) for (y, z) in vent])
        # mentón naranja y faldón oscuro en la parte baja de la cara
        poly_hacia(m, NARANJA, [sobre(r[k], 0.003) for k in (1, 2, 14, 15)], n_f)
        poly_hacia(m, FALDON, [sobre(r[k], 0.003) for k in (0, 1, 15, 16)], n_f)
        z_ch = r[2][2]  # borde alto del mentón sobre la cara
        # máscara negra (luna, pantalla de destino, franja baja), con pilares blancos a los lados
        plano_con_hueco(OSCURA, [cara(y, z, 0.004) for (y, z) in mascara(1.46, 0.94, 3.18, 0.20)], [cara(y, z, 0.004) for (y, z) in vent])
        # junta de goma, marco de acero y luna del parabrisas
        anillo_cara(m, GOMA, rect_redondeado(-0.915, 0.915, 1.825, 2.825, 0.11, 3), vent, cara, n_f, 0.003, 0.006)
        anillo_cara(m, PUERTA, rect_redondeado(-0.945, 0.945, 1.795, 2.855, 0.14, 3),
                    rect_redondeado(-0.915, 0.915, 1.825, 2.825, 0.11, 3), cara, n_f, 0.003, 0.013)
        poly_hacia(m, PARABRISAS, [cara(y, z, 0.008) for (y, z) in vent], n_f)
        # borde negro serigrafiado de la luna (banda de 3.5 cm)
        anillo_cara(m, OSCURA, rect_redondeado(-0.89, 0.89, 1.84, 2.80, 0.10, 3), rect_redondeado(-0.855, 0.855, 1.875, 2.765, 0.085, 3),
                    cara, n_f, 0.007, 0.0095)
        # pantalla de destino: marco gris saliente y franja roja
        poly_hacia(m, OSCURA, [cara(y, z, 0.008) for (y, z) in rect_redondeado(-0.80, 0.80, 2.90, 3.10, 0.025, 2)], n_f)
        anillo_cara(m, PUERTA, rect_redondeado(-0.84, 0.84, 2.88, 3.12, 0.03, 2),
                    rect_redondeado(-0.80, 0.80, 2.90, 3.10, 0.025, 2), cara, n_f, 0.004, 0.020)
        poly_hacia(m, PANTALLA, [cara(y, z, 0.011) for (y, z) in rect_redondeado(-0.78, 0.78, 2.93, 3.07, 0.02, 2)], n_f)
        # cabina vista a través de la luna: revestimiento, techo, tablero, consola con pantallas y butaca (formas ilustrativas)
        def xg(z):
            return x_cara - (z - 0.78) * TAN_RAKE - 0.012

        def solido_xz(mat, perfil, y0, y1):
            """Sólido convexo: perfil (x, z) extruido entre y0 e y1."""
            cx_ = sum(q[0] for q in perfil) / len(perfil)
            cz_ = sum(q[1] for q in perfil) / len(perfil)
            ctr_ = Vector((cx_, (y0 + y1) / 2, cz_))
            for yy_ in (y0, y1):
                poly_hacia(m, mat, [(q[0], yy_, q[1]) for q in perfil], Vector((0.0, yy_ - (y0 + y1) / 2, 0.0)))
            for i in range(len(perfil)):
                a, b = perfil[i], perfil[(i + 1) % len(perfil)]
                quad = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
                mid = sum((Vector(q) for q in quad), Vector((0.0, 0.0, 0.0))) / 4.0
                poly_hacia(m, mat, quad, mid - ctr_)

        xb = x_mamp + 0.05
        z_tc = Z_TECHO_INT - 0.03
        with m.ctx("cabinaInterior"):
            for s_ in (1, -1):  # paredes laterales oscuras desde el borde de la luna hasta la mampara
                A_, B_ = (xg(1.84), s_ * 0.89, 1.84), (xg(2.80), s_ * 0.89, 2.80)
                C_, D_ = (xb, s_ * 1.15, z_tc), (xb, s_ * 1.15, Z_PISO)
                poly_hacia(m, MARFIL, [A_, B_, C_], (0.0, -s_, 0.0))
                poly_hacia(m, MARFIL, [A_, C_, D_], (0.0, -s_, 0.0))
            poly_hacia(m, MARFIL, [(xg(2.80), -0.89, 2.80), (xg(2.80), 0.89, 2.80), (xb, 1.15, z_tc), (xb, -1.15, z_tc)], (0.0, 0.0, -1.0))
            m.box(LUZ_I, x_f - 1.9, x_f - 1.3, -0.10, 0.10, z_tc - 0.012, z_tc)
            poly_hacia(m, "Consola cabina", [(xg(1.84), -0.89, 1.84), (xg(1.84), 0.89, 1.84), (x_f - 0.62, 0.89, 1.84), (x_f - 0.62, -0.89, 1.84)], (0.0, 0.0, 1.0))
            solido_xz("Consola cabina", [(x_f - 0.62, 1.84), (x_f - 0.62, 2.05), (x_f - 0.98, 1.86), (x_f - 0.98, Z_PISO)], -0.82, 0.82)
        with m.ctx("cabinaInterior"):
            cabina_detalle(m, x_f, x_mamp, xg, z_tc)
        for s_ in (1, -1):  # boquillas del lavaparabrisas bajo la luna
            m.cil(ACERO, (x_cara - (1.80 - 0.78) * TAN_RAKE + 0.012, s_ * 0.45, 1.80), 0.008, 0.016, "x", 10)
        # óvalos blancos de los faros, ahora salientes; se unen con la franja blanca baja y dejan una "V" negra al centro
        molde = [(0.93, 1.22), (0.93, 1.70), (0.86, 1.78), (0.70, 1.80), (0.52, 1.72), (0.40, 1.55), (0.33, 1.46), (0.33, 1.22)]

        def x_cara_en(zz):
            return x_cara - (zz - 0.78) * TAN_RAKE

        # un solo labio gris plata (óvalos unidos por la franja baja) con ranura oscura alrededor, como en las fotos
        der = [(0.82, 1.215), (0.90, 1.25), (0.93, 1.32)] + molde[1:-1]  # del borde inferior, con la esquina redondeada, hasta la esquina interior alta (0.33, 1.46)
        labio = der + [(0.16, 1.445), (0.0, 1.435), (-0.16, 1.445)] + [(-y, z) for (y, z) in der[::-1]]
        anillo_cara(m, GOMA, contorno_desplazado(labio, 0.011), labio, cara, n_f, 0.0, 0.004)  # ranura entre labio y cara
        extrusion_cara(m, PLATA, labio, cara, n_f, 0.004, 0.030, 0.010)
        for s_ in (1, -1):
            faro_redondo(m, x_cara_en, s_, 0.79, 1.58, 0.055, False)
            faro_redondo(m, x_cara_en, s_, 0.58, 1.37, 0.082, True)
        # limpiaparabrisas: pivote en la base, brazo de acero y escobilla de goma, en reposo y diagonales sobre la luna
        for (y0_, y1_) in ((0.33, -0.28), (-0.12, -0.73)):
            barra_cara(m, ACERO_MEC, cara, n_f, (y0_, 1.90), (y1_ + 0.02, 2.63), 0.011, 0.012, 0.020)
            barra_cara(m, GOMA, cara, n_f, (y0_ + 0.04, 1.93), (y1_ + 0.05, 2.70), 0.016, 0.010, 0.020)
            m.cil(FUNDICION, (x_cara_en(1.90) + 0.019, y0_, 1.90), 0.020, 0.016, "x", 14)
            m.cil(ACERO, (x_cara_en(1.90) + 0.028, y0_, 1.90), 0.010, 0.006, "x", 10)
        # defensa oscura con rejillas laterales, delantal y enganche central; todo dentro de x_f para no pasar el largo publicado
        with m.ctx("frenteCabina", "b"):
            m.box(FALDON, x_cara - 0.04, x_f - 0.003, -0.95, 0.95, 0.45, 0.80)
            m.box(FALDON, x_cara + 0.02, x_f - 0.03, -0.80, 0.80, 0.30, 0.46)
            for s_ in (1, -1):
                ya, yb = sorted((s_ * 0.60, s_ * 0.93))
                m.box(FUNDICION, x_f - 0.045, x_f - 0.012, ya, yb, 0.47, 0.79)
                for k in range(7):
                    z = 0.48 + 0.045 * k
                    m.box(ACERO_MEC, x_f - 0.016, x_f - 0.001, ya + 0.012, yb - 0.012, z, z + 0.024)
            m.box(GOMA, x_f - 0.16, x_f - 0.002, -0.17, 0.17, 0.52, 0.76)
            m.cil(ACERO, (x_f - 0.07, 0.0, 0.62), 0.065, 0.14, "x", 18)
            for zc_ in (0.535, 0.745):  # costillas de la funda del enganche
                m.box(ACERO_MEC, x_f - 0.006, x_f - 0.002, -0.15, 0.15, zc_ - 0.006, zc_ + 0.006)
            for yb_ in (-0.88, -0.66, 0.66, 0.88):  # tornillería de la defensa
                for zb_ in (0.475, 0.775):
                    m.cil(ACERO_MEC, (x_f - 0.008, yb_, zb_), 0.0085, 0.010, "x", 8)
            m.box(ACERO, x_f - 0.008, x_f - 0.002, -0.95, 0.95, 0.790, 0.806)  # tira de acero sobre la defensa
            for yb_, zb_ in ((-0.155, 0.535), (0.155, 0.535), (-0.155, 0.745), (0.155, 0.745)):  # brida de la funda del enganche
                m.cil(ACERO_MEC, (x_f - 0.008, yb_, zb_), 0.009, 0.010, "x", 8)
            for s_ in (1, -1):  # topes de goma con aro de acero a los lados del enganche
                m.cil(GOMA, (x_f - 0.040, s_ * 0.34, 0.64), 0.045, 0.070, "x", 14)
                m.cil(ACERO_MEC, (x_f - 0.0065, s_ * 0.34, 0.64), 0.050, 0.012, "x", 14)
            for s_ in (1, -1):  # orejas de remolque en el delantal
                m.box(FUNDICION, x_f - 0.06, x_f - 0.03, s_ * 0.74 - 0.03, s_ * 0.74 + 0.03, 0.33, 0.40)
                m.cil(ACERO_MEC, (x_f - 0.045, s_ * 0.74, 0.355), 0.018, 0.034, "x", 12)
        poly_hacia(m, OSCURA, [(x_f - 0.0017, -0.125, 0.685), (x_f - 0.0017, 0.125, 0.685), (x_f - 0.0017, 0.0, 0.915)], (1.0, 0.0, 0.0))
        poly_hacia(m, AMARILLA, [(x_f - 0.0015, -0.10, 0.70), (x_f - 0.0015, 0.10, 0.70), (x_f - 0.0015, 0.0, 0.88)], (1.0, 0.0, 0.0))
        with m.ctx("frenteCabina", "b"):
            for s_ in (1, -1):
                m.tubo(CAUCHO, [(x_f - 0.12, s_ * 0.13, 0.52), (x_f - 0.16, s_ * 0.22, 0.40), (x_f - 0.20, s_ * 0.30, 0.31)], 0.016, 8)
                m.cil(LATON, (x_f - 0.20, s_ * 0.30, 0.295), 0.026, 0.045, "z", 12)         # cabeza de la manguera
                m.cil(ACERO_MEC, (x_f - 0.20, s_ * 0.30, 0.268), 0.019, 0.012, "z", 12)
                m.tubo(CABLE, [(x_f - 0.10, s_ * 0.06, 0.50), (x_f - 0.14, s_ * 0.10, 0.38), (x_f - 0.17, s_ * 0.14, 0.34)], 0.011, 8)  # cable eléctrico

        m.g = "exterior"
    return m, hojas


# ---------------------------------------------------------------- escena
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def colecciones():
    escena = bpy.context.scene.collection
    res = {}
    for n in ("NM02_Mc", "NM02_M", "NM02_R", "NM02_PR", "NM02_tren_9_coches", "NM02_Mc_despiece", "NM02_M_despiece", "Entorno_render"):
        c = bpy.data.collections.new(n)
        escena.children.link(c)
        res[n] = c
    return res


def armar_tren(cols, raices):
    col = cols["NM02_tren_9_coches"]
    padre_total = bpy.data.objects.new("NM02_tren", None)
    col.objects.link(padre_total)
    for i, tipo in enumerate(COMPOSICION):
        xc = (4 - i) * P
        e = bpy.data.objects.new(f"Coche_{i + 1}_{tipo}", None)
        e["nm02_tipo_coche"] = tipo
        e["nm02_numero_en_tren"] = i + 1
        col.objects.link(e)
        e.parent = padre_total
        e.location = (xc, 0.0, 0.0)
        if i == N_COCHES - 1:
            e.rotation_euler = (0.0, 0.0, math.pi)  # cabina trasera mira hacia atrás

        def copiar(ob, padre):
            c = ob.copy()  # las copias comparten la malla ya evaluada
            c.name = f"{e.name}__{ob.name.split('__', 1)[1] if '__' in ob.name else ob.name}"
            col.objects.link(c)
            c.parent = padre
            for h in ob.children:
                copiar(h, c)

        for h in raices[tipo].children:
            copiar(h, e)
    return padre_total


# Despiece (vista explotada): cada pieza funcional agrupa los objetos de uno o más grupos del coche y se desplaza como un todo.
# (clave, nombre, descripción, grupos, desplazamiento (x, y, z) en metros). Y positivo = lado wallPos.
DESPIECE = [
    ("01_techo", "Techo", "Prisma del techo con las dos nervaduras de canaleta", ("roof",), (0.0, 0.0, 2.7)),
    ("02_cielo_interior", "Cielo interior", "Panel del techo interior, lámparas a los lados, paneles naranjas de ventilación y altavoces junto a cada puerta", ("techoInterior",), (0.0, 0.0, 1.5)),
    ("03_pasamanos", "Pasamanos y postes", "Pasamanos longitudinales, soportes, postes de puerta y tubos curvos de las bancas", ("pasamanos",), (0.0, 0.0, 0.8)),
    ("04_asientos", "Asientos", "Bancas de acero pulido con tina y respaldo naranjas por plaza", ("asientos",), (0.0, 0.0, 0.35)),
    ("05_piso_interior", "Piso interior", "Piso claro, calcomanías circulares, línea amarilla en cada puerta, topes naranjas y asideros de las puertas", ("interior",), (0.0, 0.0, 0.0)),
    ("06_cabina_interior", "Cabina del conductor", "Revestimiento y zócalo, mampara con marco, gabinete y cartelera, tablero con pantallas, botoneras y controlador, butaca, extintor, botiquín, cortinilla, rejilla del desempañador y altavoz", ("cabinaInterior",), (0.0, 0.0, 1.0)),
    ("07_pared_pos", "Pared lateral (+Y)", "Pared de dos capas con la pintura de la librea, el panel marfil interior y la pantalla de aviso con lámparas sobre cada puerta", ("wallPos",), (0.0, 2.2, 0.0)),
    ("08_pared_neg", "Pared lateral (-Y)", "Pared de dos capas con la pintura de la librea, el panel marfil interior y la pantalla de aviso con lámparas sobre cada puerta", ("wallNeg",), (0.0, -2.2, 0.0)),
    ("09_rejillas_pos", "Rejillas de ventilación (+Y)", "Rejillas bajas y altas con lamas", ("rejillasPos",), (0.0, 2.8, 0.0)),
    ("10_rejillas_neg", "Rejillas de ventilación (-Y)", "Rejillas bajas y altas con lamas", ("rejillasNeg",), (0.0, -2.8, 0.0)),
    ("11_marcos_puerta_pos", "Marcos de puerta (+Y)", "Jambas, dintel, juntas y caja de la guía", ("marcosPuertaPos",), (0.0, 3.4, 0.0)),
    ("12_marcos_puerta_neg", "Marcos de puerta (-Y)", "Jambas, dintel, juntas y caja de la guía", ("marcosPuertaNeg",), (0.0, -3.4, 0.0)),
    ("13_ventanas_pos", "Ventanas (+Y)", "Cristal, marco con travesaño, junta, moldura interior y alféizar", ("ventanasPos",), (0.0, 4.0, 0.0)),
    ("14_ventanas_neg", "Ventanas (-Y)", "Cristal, marco con travesaño, junta, moldura interior y alféizar", ("ventanasNeg",), (0.0, -4.0, 0.0)),
    ("15_hojas_puerta_pos", "Hojas de puerta (+Y)", "Hojas deslizantes con su ventana; cada hoja es un nodo propio", ("hojasPos",), (0.0, 4.7, 0.0)),
    ("16_hojas_puerta_neg", "Hojas de puerta (-Y)", "Hojas deslizantes con su ventana; cada hoja es un nodo propio", ("hojasNeg",), (0.0, -4.7, 0.0)),
    ("17_umbrales", "Umbrales", "Umbrales de acero de las puertas", ("umbrales",), (0.0, 0.0, -0.35)),
    ("18_bastidor", "Bastidor", "Plataforma bajo el piso", ("bastidor",), (0.0, 0.0, -0.7)),
    ("19_equipo_bajo_caja", "Equipo bajo caja", "Cajas con lamas, tanques, tuberías y cables (ilustrativo)", ("equipoBajoCaja",), (0.0, 0.0, -1.3)),
    ("20_bogie_trasero", "Bogie trasero", "Bogie de rodadura neumática del lado opuesto al frente", ("bogieTrasero",), (-2.2, 0.0, -2.1)),
    ("21_bogie_delantero", "Bogie delantero", "Bogie de rodadura neumática del lado del frente", ("bogieDelantero",), (2.2, 0.0, -2.1)),
    ("22_fuelle_trasero", "Fuelle trasero", "Media sección de fuelle del extremo trasero", ("fuelleTrasero",), (-2.0, 0.0, 0.0)),
    ("23_fuelle_delantero", "Fuelle delantero", "Media sección de fuelle del extremo delantero (coches sin cabina)", ("fuelleDelantero",), (2.0, 0.0, 0.0)),
    ("24_frente_cabina", "Nariz y frente de cabina", "Nariz, cara del frente con parabrisas y pantalla de destino, faros, defensa y enganche", ("frenteCabina",), (2.6, 0.0, 0.0)),
    ("25_otros", "Otras piezas", "Lo que no entra en ninguna de las anteriores", ("exterior",), (0.0, 0.0, 0.0)),
]
ELEVACION_DESPIECE = 2.4   # el modelo explotado flota para que los bogies bajados no atraviesen el piso del render
X_DESPIECE = 118.0         # el despiece se coloca delante del frente del tren, fuera de las vistas normales
XB_DESP = X_DESPIECE + X_BOGIE + 2.2           # centro del bogie delantero en el despiece
Z_B_DESP = ELEVACION_DESPIECE - 2.1           # plano de rodadura del bogie bajado


def armar_despiece(col, tipo, raiz):
    """Copia los objetos del coche `tipo` en una jerarquía por piezas funcionales, cada una con su desplazamiento de explosión.
    Las copias comparten la geometría ya evaluada de las originales. Devuelve (raíz, lista de piezas con sus datos)."""
    padre = bpy.data.objects.new(f"NM02_{tipo}_despiece", None)
    col.objects.link(padre)
    por_grupo = {"hojasPos": [], "hojasNeg": []}
    for ob in raiz.children:
        partes = ob.name.split("__")
        if ob.type == "EMPTY" and len(partes) > 1 and partes[1].startswith("Puerta_"):
            por_grupo["hojasNeg" if "_S-1" in partes[1] else "hojasPos"].append(ob)
        elif ob.type == "MESH" and len(partes) > 2:
            por_grupo.setdefault(partes[1], []).append(ob)
    sin_clasificar = [g for g in por_grupo if not any(g in p[3] for p in DESPIECE)]
    assert not sin_clasificar, f"grupos sin pieza de despiece: {sin_clasificar}"
    piezas = []
    for (clave, nombre, desc, grupos, desp) in DESPIECE:
        originales = [ob for g in grupos for ob in por_grupo.get(g, [])]
        if not originales:
            continue
        e = bpy.data.objects.new(f"Pieza_{clave}", None)
        col.objects.link(e)
        e.parent = padre
        e.location = Vector(desp)
        e["nm02_pieza"] = nombre
        e["nm02_descripcion"] = desc
        datos = {"objetos": 0, "triangulos": 0, "materiales": set()}

        def copiar(ob, p):
            c = ob.copy()
            c.name = ob.name[len(tipo) + 2:] if ob.name.startswith(tipo + "__") else ob.name
            col.objects.link(c)
            c.parent = p
            if ob.type == "MESH":
                datos["objetos"] += 1
                datos["triangulos"] += sum(max(len(q.vertices) - 2, 0) for q in ob.data.polygons)
                datos["materiales"].update(mt.name for mt in ob.data.materials if mt)
            for h in ob.children:
                copiar(h, c)

        for ob in originales:
            copiar(ob, e)
        piezas.append({"id": clave, "nombre": nombre, "descripcion": desc, "grupos": list(grupos), "desplazamiento_m": list(desp),
                       "objetos_de_malla": datos["objetos"], "triangulos": datos["triangulos"], "materiales": sorted(datos["materiales"])})
    return padre, piezas


def mostrar_arbol(raiz, visible):
    for ob in [raiz] + list(raiz.children_recursive):
        ob.hide_render = not visible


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


def renombrar_glb(ruta, tipo=None):
    """Deja los nodos con los nombres de los GLB del simulador (sin el prefijo de tipo ni sufijos .001)."""
    import re
    import struct
    datos = open(ruta, "rb").read()
    ln = struct.unpack("<I", datos[12:16])[0]
    js = json.loads(datos[20:20 + ln].decode("utf-8"))

    def limpio(n):
        if tipo and n.startswith(tipo + "__"):
            n = n[len(tipo) + 2:]
        return re.sub(r"\.\d{3}$", "", n)

    for k in ("nodes", "meshes"):
        for e in js.get(k, []):
            if "name" in e:
                e["name"] = limpio(e["name"])
    nuevo = json.dumps(js, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    nuevo += b" " * ((4 - len(nuevo) % 4) % 4)
    cola = datos[20 + ln:]
    with open(ruta, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 20 + len(nuevo) + len(cola)))
        f.write(struct.pack("<II", len(nuevo), 0x4E4F534A))
        f.write(nuevo)
        f.write(cola)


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


def entorno_despiece(cols, materiales):
    """Suelo amplio y cajas de luz para las vistas del despiece; ocultos en el resto de los renders."""
    m = Malla()
    m.box("Techo gris claro", X_DESPIECE - 40.0, X_DESPIECE + 40.0, -40.0, 40.0, -0.40, -0.12)
    objs = m.volcar("Entorno_despiece", materiales, cols["Entorno_render"])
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
    # AgX apaga el naranja; Khronos PBR Neutral conserva los colores base (útil para comparar contra fotos de referencia)
    elegido = None
    for vt in ("Khronos PBR Neutral", "AgX"):
        try:
            sc.view_settings.view_transform = vt
            elegido = vt
            break
        except (TypeError, ValueError):
            continue
    print("transformación de vista:", elegido)
    try:
        sc.view_settings.exposure = -1.15 if elegido == "Khronos PBR Neutral" else -0.35
        if elegido == "AgX":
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
        # los rayos de reflejo ven un cielo más oscuro que los de iluminación: la pintura brillante conserva el color
        # (con el cielo completo, el barniz vela el naranja) y los reflejos fuertes los dan las cajas de luz
        ray = nt.nodes.new("ShaderNodeLightPath")
        neutro = nt.nodes.new("ShaderNodeHueSaturation")  # la luz del cielo azul teñía de azul el blanco y la plata
        neutro.inputs["Saturation"].default_value = 0.45
        nt.links.new(sky.outputs["Color"], neutro.inputs["Color"])
        osc = nt.nodes.new("ShaderNodeMixRGB")
        osc.blend_type = "MULTIPLY"
        osc.inputs["Fac"].default_value = 1.0
        osc.inputs["Color2"].default_value = (0.35, 0.35, 0.35, 1.0)
        gris_ref = nt.nodes.new("ShaderNodeHueSaturation")  # el reflejo en la pintura es casi gris para no teñir el naranja de azul
        gris_ref.inputs["Saturation"].default_value = 0.15
        nt.links.new(sky.outputs["Color"], gris_ref.inputs["Color"])
        nt.links.new(gris_ref.outputs["Color"], osc.inputs["Color1"])
        mez = nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(ray.outputs["Is Glossy Ray"], mez.inputs["Fac"])
        nt.links.new(neutro.outputs["Color"], mez.inputs["Color1"])
        nt.links.new(osc.outputs["Color"], mez.inputs["Color2"])
        vis = nt.nodes.new("ShaderNodeMixRGB")  # lo que ve la cámara directamente sigue siendo el cielo azul
        nt.links.new(ray.outputs["Is Camera Ray"], vis.inputs["Fac"])
        nt.links.new(mez.outputs["Color"], vis.inputs["Color1"])
        nt.links.new(sky.outputs["Color"], vis.inputs["Color2"])
        nt.links.new(vis.outputs["Color"], fondo.inputs["Color"])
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
    luces_estudio()
    return sc


def luces_estudio():
    """Cajas de luz suaves, invisibles a la cámara, que se reflejan en la pintura barnizada, el acero y el cristal:
    sin ellas el entorno es un cielo liso y el brillo no se nota. Solo afectan a los renders, no a los GLB."""
    def caja(nombre, loc, rot, energia, tx, ty):
        l = bpy.data.lights.new(nombre, "AREA")
        l.shape = "RECTANGLE"
        l.size, l.size_y = tx, ty
        l.energy = energia
        o = bpy.data.objects.new(nombre, l)
        bpy.context.scene.collection.objects.link(o)
        o.location = Vector(loc)
        o.rotation_euler = rot
        for atr in ("visible_camera",):
            try:
                setattr(o, atr, False)
            except Exception:
                pass
        return o

    caja("Caja_techo", (0.0, 0.0, 12.0), (0, 0, 0), 800, 170.0, 3.0)
    for k in range(-5, 6):  # cajas verticales frente a la cara de las cámaras: reflejos rectangulares en los costados
        caja(f"Caja_lado_{k}", (k * 14.0, -16.0, 2.6), (math.pi / 2, 0, 0), 150, 5.0, 3.2)
    caja("Caja_frente", (95.0, -4.0, 3.2), (0, math.radians(-90), 0), 450, 3.0, 6.0)
    for o in (caja("Caja_techo_despiece", (X_DESPIECE, 0.0, 15.0), (0, 0, 0), 900, 44.0, 12.0),
              caja("Caja_lado_despiece_neg", (X_DESPIECE, -20.0, 7.0), (math.pi / 2, 0, 0), 500, 18.0, 8.0),
              caja("Caja_lado_despiece_pos", (X_DESPIECE, 20.0, 7.0), (-math.pi / 2, 0, 0), 500, 18.0, 8.0)):
        o.hide_render = True  # solo se encienden en las vistas del despiece


# ---------------------------------------------------------------- efectos de render
# Se aplican después de exportar los GLB y solo a los renders y al .blend: los GLB conservan los materiales limpios
# (color, metal-rugosidad y normal) y los efectos viven en nodos de Blender. Los mapas de normales de acero, piso, goma,
# butacas y paneles sí van horneados en imágenes (también salen en los GLB); lo demás es procedural y no sale.
EFECTOS_BASE = dict(color=0.06, rug=0.12, bump=0.08, ao=0.50, rim=0.0, sss=None)
_PINTURA_E = dict(color=0.02, rug=0.07, bump=0.05, ao=0.40, rim=0.09)
_GOMA_E = dict(color=0.12, rug=0.12, bump=0.12, ao=0.70, rim=0.015, sss=(0.06, 0.004, (0.3, 0.3, 0.3)))
EFECTOS_MAT = {
    "Pintura naranja exterior": _PINTURA_E,
    "Pintura blanca exterior": _PINTURA_E,
    "Pintura plata exterior": _PINTURA_E,
    "Pintura roja de equipo": dict(_PINTURA_E, rim=0.04),
    "Pintura verde de equipo": dict(_PINTURA_E, rim=0.04),
    "Puerta gris": dict(color=0.05, rug=0.10, bump=0.05, ao=0.50, rim=0.05),
    "Faldón gris oscuro": dict(color=0.06, rug=0.12, bump=0.04, ao=0.55, rim=0.03),
    "Consola cabina": dict(color=0.05, rug=0.12, bump=0.08, ao=0.60, rim=0.03),
    "Marco de ventana": dict(color=0.04, rug=0.15, bump=0.08, ao=0.55),
    "Rejilla naranja": dict(color=0.08, rug=0.10, bump=0.10, ao=0.60, rim=0.04, sss=(0.12, 0.010, (1.0, 0.4, 0.2))),
    "Butaca cabina": dict(color=0.05, rug=0.08, bump=0.25, ao=0.60, rim=0.03, sss=(0.20, 0.012, (0.5, 0.7, 1.0))),
    "Asiento naranja": dict(color=0.05, rug=0.08, bump=0.25, ao=0.60, rim=0.06, sss=(0.22, 0.012, (1.0, 0.4, 0.15))),
    "Techo gris claro": dict(color=0.04, rug=0.10, bump=0.06, ao=0.50, rim=0.04),
    "Faro apagado": dict(color=0.02, rug=0.10, bump=0.0, ao=0.20, sss=(0.25, 0.010, (1.0, 1.0, 1.0))),
    "Señal amarilla": dict(color=0.08, rug=0.12, bump=0.10, ao=0.50, rim=0.05),
    "Bastidor y equipos gris carbón": dict(color=0.08, rug=0.18, bump=0.08, ao=0.65, rim=0.02),
    "Goma y juntas": _GOMA_E,
    "Neumático": dict(_GOMA_E, bump=0.15, rim=0.01),
    "Caucho mangueras": _GOMA_E,
    "Acero inoxidable cepillado": dict(color=0.04, rug=0.22, bump=0.08, ao=0.35),
    "Acero mecanico": dict(color=0.07, rug=0.25, bump=0.12, ao=0.50),
    "Pasamanos acero pulido": dict(color=0.02, rug=0.20, bump=0.0, ao=0.30),
    "Fundicion oscura": dict(color=0.12, rug=0.20, bump=0.15, ao=0.65),
    "Fundicion lisa": dict(color=0.15, rug=0.20, bump=0.20, ao=0.65),
    "Cable gris": dict(color=0.10, rug=0.15, bump=0.20, ao=0.60),
    "Conexiones laton": dict(color=0.10, rug=0.25, bump=0.10, ao=0.50),
    "Aislador cerámico": dict(color=0.06, rug=0.08, bump=0.05, ao=0.50, rim=0.05),
    "Tornillería": dict(color=0.05, rug=0.20, bump=0.0, ao=0.40),
    "Junta de panel": dict(color=0.10, rug=0.15, bump=0.20, ao=0.70),
    "Piso gris antideslizante": dict(color=0.12, rug=0.12, bump=0.05, ao=0.70),
    "Piso interior claro": dict(color=0.08, rug=0.15, bump=0.06, ao=0.70),
    "Panel interior marfil": dict(color=0.05, rug=0.10, bump=0.05, ao=0.65, rim=0.03, sss=(0.12, 0.008, (1.0, 0.85, 0.6))),
}
FOG_DENSIDAD = 0.0014     # 1/m; a 100 m el aire deja pasar un 87 % de la luz directa: perspectiva aérea tenue, no neblina cerrada
FOG_CAJA = ((-140.0, 200.0), (-60.0, 60.0), (-1.0, 24.0))  # x, y, z en metros: contiene el tren, el despiece y todas las cámaras
SOL_ANGULO_SUAVE = 4.5    # grados del disco solar: penumbras de unos 30 cm bajo un coche de 3.6 m
TONO_ACES = "ACES 2.0"       # ACES 1.3 también sirve, pero vuelve el naranja amarillo pálido; con 2.0 queda a 3 niveles del tono anterior
EXPOSICION_ACES = -0.7
SATURACION_PREVIA = 1.10
VISTAS_INTERIOR = {6, 21, 29, 30, 31, 32, 33}   # con el tono ACES los interiores claros quedan quemados: medio paso menos
EXPOSICION_INTERIOR = -0.45                      # se suma a la exposición base en esas vistas
VISTAS_NIEBLA = {1, 2, 3, 4, 5, 8, 9, 11, 13, 14, 15}  # solo las vistas de exterior lejanas ven la niebla; en el resto cuesta tiempo y no se nota
EFECTOS_EXPOSICION = None                        # lo fija efectos_escena; None significa sin efectos


def _es_socket(v):
    return isinstance(v, bpy.types.NodeSocket)


def _origen(sock):
    return sock.links[0].from_socket if sock.is_linked else None


def _ruido_nodo(nt, pos, escala, detalle, rug=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "3D"
    n.inputs["Scale"].default_value = escala
    n.inputs["Detail"].default_value = detalle
    n.inputs["Roughness"].default_value = rug
    nt.links.new(pos, n.inputs["Vector"])
    return n.outputs["Factor"]


def _mapa(nt, entrada, a0, a1, b0, b1):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.clamp = True
    for i, v in enumerate((a0, a1, b0, b1), start=1):
        n.inputs[i].default_value = v
    nt.links.new(entrada, n.inputs[0])
    return n.outputs[0]


def _mate(nt, op, a, b, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if _es_socket(v):
            nt.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def efectos_materiales(materiales):
    """Ruido procedural, bump fino, rugosidad variable, oclusión ambiental, subsurface y borde de Fresnel por material."""
    hechos = []
    for nombre, m in materiales.items():
        datos = MATERIALES[nombre]
        if datos[3]:
            continue  # los emisivos (pantallas, pilotos, luces) no se tocan: los realza el bloom
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        p = dict(EFECTOS_BASE)
        p.update(EFECTOS_MAT.get(nombre, {}))
        pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]  # posición de mundo: cada coche tiene su propio ruido
        rug_sock = b.inputs["Roughness"]
        rug_src, rug_def = _origen(rug_sock), rug_sock.default_value
        if datos[0][3] < 1.0:
            # cristales: manchas de rugosidad (huellas, polvo seco) que abren y cierran el reflejo
            mancha = _mapa(nt, _ruido_nodo(nt, pos, 38.0, 4.0), 0.45, 0.72, 0.0, 0.10)
            nt.links.new(_mate(nt, "ADD", rug_src if rug_src else rug_def, mancha, True), rug_sock)
            hechos.append(nombre)
            continue
        cam = nt.nodes.new("ShaderNodeCameraData")
        lejos = _mapa(nt, cam.outputs["View Distance"], 7.0, 26.0, 1.0, 0.0)  # el grano fino se apaga con la distancia: no chispea
        grande = _ruido_nodo(nt, pos, 7.0, 5.0)
        medio = _ruido_nodo(nt, pos, 45.0, 4.0)
        fino = _ruido_nodo(nt, pos, 220.0, 2.0)
        col_sock = b.inputs["Base Color"]
        col_src = col_ini = _origen(col_sock)
        col_def = tuple(col_sock.default_value)

        def multiplicar(fac, segundo):
            nonlocal col_src
            n = nt.nodes.new("ShaderNodeMixRGB")
            n.blend_type = "MULTIPLY"
            n.inputs["Fac"].default_value = fac
            if col_src is not None:
                nt.links.new(col_src, n.inputs["Color1"])
            else:
                n.inputs["Color1"].default_value = col_def
            nt.links.new(segundo, n.inputs["Color2"])
            col_src = n.outputs["Color"]

        # 1. ruido procedural: variación de tono por zonas
        if p["color"] > 0:
            multiplicar(1.0, _mapa(nt, grande, 0.25, 0.75, 1.0 - p["color"], 1.0 + p["color"]))
        # 4. oclusión ambiental: oscurece rincones y juntas sin tocar las superficies abiertas
        if p["ao"] > 0:
            ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 2
            ao.inside = False
            ao.only_local = False
            ao.inputs["Distance"].default_value = 0.12
            multiplicar(p["ao"], ao.outputs["Color"])
        if col_src is not col_ini:  # hubo al menos una mezcla: el resultado sustituye al color base
            nt.links.new(col_src, col_sock)
        # 3. mapa de rugosidad: variación sobre el valor base o sobre el mapa metal-rugosidad ya existente
        if p["rug"] > 0:
            var = _mapa(nt, medio, 0.25, 0.75, 1.0 - p["rug"], 1.0 + p["rug"])
            nt.links.new(_mate(nt, "MULTIPLY", rug_src if rug_src else rug_def, var, True), rug_sock)
        # 2. normal mapping: el mapa horneado (si el material lo lleva) se conserva y recibe un bump procedural encima
        if p["bump"] > 0:
            nor_sock = b.inputs["Normal"]
            nor_src = _origen(nor_sock)
            bu = nt.nodes.new("ShaderNodeBump")
            bu.inputs["Distance"].default_value = 0.002
            nt.links.new(_mate(nt, "MULTIPLY", lejos, p["bump"], True), bu.inputs["Strength"])
            nt.links.new(fino, bu.inputs["Height"])
            if nor_src is not None:
                nt.links.new(nor_src, bu.inputs["Normal"])
            nt.links.new(bu.outputs["Normal"], nor_sock)
        # 6. subsurface scattering en butacas, goma, laminados y lentes translúcidos
        if p["sss"]:
            peso, escala, radio = p["sss"]
            b.inputs["Subsurface Weight"].default_value = peso
            b.inputs["Subsurface Scale"].default_value = escala
            b.inputs["Subsurface Radius"].default_value = radio
            try:
                b.subsurface_method = "RANDOM_WALK"
            except (TypeError, ValueError):
                pass
        # 9. borde de Fresnel: emisión tenue solo en los ángulos rasantes, con el tono del propio material
        if p["rim"] > 0:
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.35
            borde = _mapa(nt, lw.outputs["Fresnel"], 0.45, 1.0, 0.0, 1.0)
            nt.links.new(_mate(nt, "MULTIPLY", borde, p["rim"], True), b.inputs["Emission Strength"])
            tono = tuple(0.5 * c + 0.5 for c in col_def[:3])
            b.inputs["Emission Color"].default_value = (*tono, 1.0)
        hechos.append(nombre)
    print("efectos de material aplicados a", len(hechos), "materiales", flush=True)
    return hechos


def efectos_escena(sc, tono=TONO_ACES, exposicion=EXPOSICION_ACES):
    """Sombras solares suaves, tono ACES, niebla volumétrica de mundo y bloom en el compositor."""
    # 5. sombras direccionales suaves: disco solar de unos 4.5 grados
    for o in sc.collection.all_objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.angle = math.radians(SOL_ANGULO_SUAVE)
    # 12. ACES: la transformación de vista cambia, así que se reajusta la exposición
    elegido = None
    for vt in (tono, "ACES 1.3", "Filmic"):
        try:
            sc.view_settings.view_transform = vt
            elegido = vt
            break
        except (TypeError, ValueError):
            continue
    try:
        sc.view_settings.look = "None"
    except (TypeError, ValueError):
        pass
    sc.view_settings.exposure = exposicion
    global EFECTOS_EXPOSICION
    EFECTOS_EXPOSICION = exposicion
    print("transformación de vista (efectos):", elegido, "exposición", exposicion, flush=True)
    # 10. niebla volumétrica: una caja de aire con Principled Volume que encierra el tren y las cámaras. Un volumen de mundo
    # (infinito) tapaba por completo el fondo, porque el rayo que escapa al cielo recorre una distancia infinita.
    mat = bpy.data.materials.new("Niebla de aire")
    mat.use_nodes = True
    ntv = mat.node_tree
    for n in list(ntv.nodes):
        if n.type != "OUTPUT_MATERIAL":
            ntv.nodes.remove(n)
    pv = ntv.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.86, 0.89, 0.94, 1.0)
    pv.inputs["Density"].default_value = FOG_DENSIDAD
    pv.inputs["Anisotropy"].default_value = 0.30
    ntv.links.new(pv.outputs["Volume"], ntv.nodes["Material Output"].inputs["Volume"])
    (x0, x1), (y0, y1), (z0, z1) = FOG_CAJA
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    for v in bm.verts:
        v.co = (x1 if v.co.x > 0 else x0, y1 if v.co.y > 0 else y0, z1 if v.co.z > 0 else z0)
    me = bpy.data.meshes.new("Niebla")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    caja = bpy.data.objects.new("Niebla", me)
    sc.collection.objects.link(caja)
    caja.display_type = "WIRE"
    sc.cycles.volume_bounces = 0
    # las cajas de luz de estudio no iluminan la niebla: solo la ve el sol y el cielo, y la neblina no vela el naranja
    for o in sc.collection.all_objects:
        if o.type == "LIGHT" and o.data.type == "AREA":
            try:
                o.visible_volume_scatter = False
            except AttributeError:
                pass
    # 11. bloom emisivo: Glare en el compositor; solo lo que pasa de 1.0 en luz lineal (pantallas, pilotos, lámparas)
    cg = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
    sc.compositing_node_group = cg
    cg.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = cg.nodes.new("CompositorNodeRLayers")
    gl = cg.nodes.new("CompositorNodeGlare")
    go = cg.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = 1.0
    gl.inputs["Strength"].default_value = 0.6
    gl.inputs["Size"].default_value = 0.55
    cg.links.new(rl.outputs["Image"], gl.inputs["Image"])
    # ACES desatura los naranjas intensos hacia el amarillo pálido: se compensa en parte con saturación previa a la vista
    hs = cg.nodes.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = SATURACION_PREVIA
    cg.links.new(gl.outputs["Image"], hs.inputs["Image"])
    cg.links.new(hs.outputs["Image"], go.inputs[0])
    sc.render.use_compositing = True
    # ACES blanquea el cielo brillante: el cielo que ve la cámara (no el que ilumina) se satura y se baja un poco
    nw = sc.world.node_tree
    for n in list(nw.nodes):
        if n.bl_idname == "ShaderNodeMixRGB" and n.inputs["Fac"].is_linked and \
                n.inputs["Fac"].links[0].from_socket.name == "Is Camera Ray" and n.inputs["Color2"].is_linked:
            src = n.inputs["Color2"].links[0].from_socket
            hs = nw.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Saturation"].default_value = 1.6
            hs.inputs["Value"].default_value = 0.85
            nw.links.new(src, hs.inputs["Color"])
            nw.links.new(hs.outputs["Color"], n.inputs["Color2"])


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
    10: ("10_frente_detalle", dict(loc=(P * 4 + 8.38 + 4.8, -3.6, 1.5), obj=(P * 4 + 6.4, 0.1, 1.95), lente=35, res=(1100, 1000))),
    11: ("11_techo_aereo", dict(loc=(P * 4 + 3.0, -10.0, 9.5), obj=(P * 4 + 2.0, 0.0, 3.3), lente=30, res=(1400, 800))),
    12: ("12_puerta_cabina", dict(loc=(P * 4 + 10.4, -4.6, 2.0), obj=(P * 4 + 6.5, 0.0, 2.0), lente=40, res=(1400, 800))),
    13: ("13_union_entre_coches", dict(loc=(P * 3.5 + 3.4, -5.2, 2.0), obj=(P * 3.5, 0.0, 2.0), lente=40, res=(1400, 800))),
    14: ("14_trasera_tren", dict(loc=(-P * 4 - 8.38 - 4.8, 3.6, 1.5), obj=(-P * 4 - 6.4, -0.1, 1.95), lente=35, res=(1100, 1000))),
    15: ("15_frente_bajo", dict(loc=(P * 4 + 8.38 + 3.2, -1.6, 0.55), obj=(P * 4 + 8.0, 0.0, 0.8), lente=35, res=(1400, 800))),
    16: ("16_cabina_por_la_luna", dict(loc=(P * 4 + 8.38 + 2.6, -0.9, 2.45), obj=(P * 4 + 8.0, 0.0, 2.3), lente=40, res=(1400, 800))),
    17: ("17_despiece_Mc_tres_cuartos", dict(loc=(X_DESPIECE + 17.0, -19.0, 10.5), obj=(X_DESPIECE + 1.0, 0.0, 3.6), lente=34, res=(1700, 960), despiece="Mc")),
    18: ("18_despiece_Mc_lado_opuesto", dict(loc=(X_DESPIECE - 17.0, 19.0, 10.0), obj=(X_DESPIECE - 0.5, 0.0, 3.4), lente=34, res=(1700, 960), despiece="Mc")),
    19: ("19_despiece_Mc_frente", dict(loc=(X_DESPIECE + 17.0, -10.0, 6.5), obj=(X_DESPIECE + 8.0, 0.0, 3.1), lente=32, res=(1400, 800), despiece="Mc")),
    20: ("20_despiece_M_tres_cuartos", dict(loc=(X_DESPIECE + 16.0, -18.0, 9.5), obj=(X_DESPIECE, 0.0, 3.4), lente=34, res=(1700, 960), despiece="M")),
    22: ("22_ventana_y_puerta_detalle", dict(loc=(P * 4 + 2.6 + 2.6, -4.6, 2.35), obj=(P * 4 + 2.6, 0.0, 2.35), lente=40, res=(1400, 800))),
    23: ("23_piso_calcomania", dict(loc=(P * 4 - 3.4 - 1.6, -0.5, 2.9), obj=(P * 4 - 3.4, 0.0, 1.2), lente=32, res=(1200, 700))),
    21: ("21_interior_coche_Mc", dict(loc=(P * 4 - 7.6, 0.0, 2.75), obj=(P * 4 + 5.0, 0.0, 2.45), lente=22, res=(1400, 800))),
    # bogie delantero del Mc en el despiece, solo (el coche flota a 2.4 m y el bogie baja 2.1 m: su plano de rodadura queda en z = 0.3)
    24: ("24_bogie_costado", dict(loc=(XB_DESP + 0.9, -4.6, Z_B_DESP + 1.0), obj=(XB_DESP, 0.0, Z_B_DESP + 0.62), lente=40, res=(1600, 900),
                                  despiece="Mc", solo=("21_bogie_delantero",))),
    25: ("25_bogie_desde_arriba", dict(loc=(XB_DESP + 2.9, -3.6, Z_B_DESP + 3.2), obj=(XB_DESP, 0.0, Z_B_DESP + 0.7), lente=38, res=(1600, 900),
                                       despiece="Mc", solo=("21_bogie_delantero",))),
    26: ("26_llanta_y_rin_detalle", dict(loc=(XB_DESP + 1.0 + 0.9, -1.9, Z_B_DESP + 1.15), obj=(XB_DESP + 1.0, -1.1, Z_B_DESP + 0.44), lente=45,
                                         res=(1400, 1000), despiece="Mc", solo=("21_bogie_delantero",))),
    27: ("27_motor_y_cardan", dict(loc=(XB_DESP + 0.2, -1.7, Z_B_DESP + 1.55), obj=(XB_DESP, 0.0, Z_B_DESP + 0.80), lente=40, res=(1600, 900),
                                   despiece="Mc", solo=("21_bogie_delantero",))),
    28: ("28_pared_baja_y_faldon", dict(loc=(P * 4 + 2.6 + 2.6, -3.8, 1.0), obj=(P * 4 + 2.6, 0.0, 1.25), lente=36, res=(1500, 850))),
    29: ("29_pared_interior_detalle", dict(loc=(P * 4 + 1.5, 0.62, 1.85), obj=(P * 4 + 2.7, -1.19, 2.15), lente=20, res=(1500, 850),
                                           relleno=(P * 4 + 2.6, 0.0, 3.25, 220))),
    30: ("30_cabina_desde_dentro", dict(loc=(P * 4 + P / 2 - 2.40, 0.65, 2.35), obj=(P * 4 + P / 2 - 0.8, -0.10, 1.95), lente=22, res=(1500, 850),
                                        relleno=(P * 4 + P / 2 - 1.5, 0.0, 3.2, 160))),
    31: ("31_cabina_extintor_y_botiquin", dict(loc=(P * 4 + P / 2 - 2.05, -0.50, 2.20), obj=(P * 4 + P / 2 - 1.95, 1.05, 1.95), lente=24, res=(1500, 850),
                                              relleno=(P * 4 + P / 2 - 1.5, 0.0, 3.2, 160))),
    32: ("32_cabina_gabinete_electrico", dict(loc=(P * 4 + P / 2 - 2.05, 0.50, 2.20), obj=(P * 4 + P / 2 - 1.70, -1.05, 2.10), lente=24, res=(1500, 850),
                                             relleno=(P * 4 + P / 2 - 1.5, 0.0, 3.2, 160))),
    33: ("33_puerta_por_dentro", dict(loc=(P * 4 + 2.2, 0.85, 2.0), obj=(P * 4 + 0.6, -1.19, 2.55), lente=20, res=(1500, 850),
                                    relleno=(P * 4 + 0.6, 0.0, 3.25, 220))),
}


DESPIECES = {}


def modo_despiece(activo):
    """Vistas del despiece: sin tren ni vía de fondo, con el suelo amplio y las cajas de luz propias."""
    for ob in bpy.data.objects:
        if ob.name.startswith("Entorno__"):
            ob.hide_render = activo
        elif ob.name.startswith(("Entorno_despiece", "Caja_techo_despiece", "Caja_lado_despiece")):
            ob.hide_render = not activo
    for ob in bpy.data.collections["NM02_tren_9_coches"].all_objects:
        ob.hide_render = activo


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
        if EFECTOS_EXPOSICION is not None:
            niebla = bpy.data.objects.get("Niebla")
            if niebla is not None:
                niebla.hide_render = k not in VISTAS_NIEBLA
            sc.view_settings.exposure = EFECTOS_EXPOSICION + (EXPOSICION_INTERIOR if k in VISTAS_INTERIOR else 0.0)
        extra = None
        if k == 6:
            extra = luz_area("Relleno_interior", (P * 2, 0.0, 3.25), 600, 2.0)
        if k == 21:
            extra = luz_area("Relleno_interior", (P * 4, 0.0, 3.25), 600, 2.0)
        if cfg.get("relleno"):
            extra = luz_area("Relleno_interior", cfg["relleno"][:3], cfg["relleno"][3], 2.0)
        desp = cfg.get("despiece")
        if desp:
            mostrar_arbol(DESPIECES[desp], True)
            modo_despiece(True)
            if cfg.get("solo"):  # solo las piezas pedidas: el resto del coche explotado no estorba en los primeros planos
                for hijo in DESPIECES[desp].children:
                    if hijo.name.replace("Pieza_", "") not in cfg["solo"]:
                        for ob in [hijo] + list(hijo.children_recursive):
                            ob.hide_render = True
        sc.render.filepath = os.path.abspath(os.path.join(salida, "renders", nombre + ".png"))
        bpy.ops.render.render(write_still=True)
        print("render", nombre, flush=True)
        if extra:
            bpy.data.objects.remove(extra)
        if desp:
            mostrar_arbol(DESPIECES[desp], False)
            modo_despiece(False)


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="assets-source/nm02_linea2")
    ap.add_argument("--vistas", default="1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31,32,33")
    ap.add_argument("--muestras", type=int, default=48)
    ap.add_argument("--librea", choices=("referencia", "blanca", "naranja"), default="referencia",
                    help="referencia: pintura vista en las fotos que aportó la persona usuaria (cabina blanca, banda naranja, "
                         "parte baja plata); blanca: carrocería blanca con franja naranja (ficha de Wikipedia en español); "
                         "naranja: todo naranja")
    ap.add_argument("--sin-render", action="store_true")
    ap.add_argument("--sin-blend", action="store_true")
    ap.add_argument("--sin-efectos", action="store_true",
                    help="renders sin la pasada de efectos (ruido, bump, AO, subsurface, borde Fresnel, niebla, bloom, ACES, sombras suaves)")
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
    global TEX_DIR
    TEX_DIR = os.path.abspath(os.path.join(a.salida, "texturas"))
    generar_texturas(TEX_DIR)
    generar_texturas_pintura(TEX_DIR)
    generar_texturas_efectos(TEX_DIR)
    generar_calcomania(TEX_DIR)
    materiales = crear_materiales()
    cols = colecciones()

    objs_por_tipo = {}
    raices = {}
    for tipo in ("Mc", "M", "R", "PR"):
        col = cols[f"NM02_{tipo}"]
        raiz = bpy.data.objects.new(NOMBRE_RAIZ[tipo], None)
        col.objects.link(raiz)
        raiz["nm02_tipo_coche"] = tipo
        m, hojas = construir_coche(tipo, materiales)
        objs = m.volcar(tipo, materiales, col, padre=raiz)
        for (nombre, xl, ml) in hojas:  # cada hoja de puerta es un nodo con su origen en el centro de la hoja
            e = bpy.data.objects.new(f"{tipo}__{nombre}", None)
            col.objects.link(e)
            e.parent = raiz
            e.location = (xl, 0.0, 0.0)
            objs += [e] + ml.volcar(f"{tipo}__{nombre}", materiales, col, padre=e, con_grupo=False)
        bpy.context.view_layer.update()
        aplicar_modificadores(objs)
        for ob in objs:
            ob["nm02_tipo_coche"] = tipo
        objs_por_tipo[tipo] = [raiz] + objs
        raices[tipo] = raiz
    padre = armar_tren(cols, raices)
    despieces, piezas_despiece = {}, {}
    for tipo in ("Mc", "M"):
        despieces[tipo], piezas_despiece[tipo] = armar_despiece(cols[f"NM02_{tipo}_despiece"], tipo, raices[tipo])
    DESPIECES.update(despieces)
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
        ruta_glb = os.path.abspath(os.path.join(a.salida, f"NM02_{tipo}.glb"))
        exportar(ruta_glb, objs_por_tipo[tipo])
        renombrar_glb(ruta_glb, tipo)
    ruta_tren = os.path.abspath(os.path.join(a.salida, "NM02_tren_9_coches.glb"))
    exportar(ruta_tren, todos_tren)
    renombrar_glb(ruta_tren)
    for tipo in ("Mc", "M"):  # despiece: cada pieza funcional es un nodo con su desplazamiento de explosión
        ruta_d = os.path.abspath(os.path.join(a.salida, f"NM02_{tipo}_despiece.glb"))
        exportar(ruta_d, list(cols[f"NM02_{tipo}_despiece"].all_objects))
        renombrar_glb(ruta_d, tipo)
    for nm in ("NM02_Mc", "NM02_M", "NM02_R", "NM02_PR", "NM02_tren_9_coches", "NM02_Mc_despiece", "NM02_M_despiece"):
        resumen.setdefault("archivos", []).append(nm + ".glb")
    resumen["despiece"] = {
        "nota": "Vista explotada: cada pieza es un nodo Pieza_<id> con su desplazamiento en metros (sistema de Blender: X largo, Y ancho, Z arriba); "
                "en el GLB el eje vertical es Y. Con los desplazamientos en cero el coche queda armado.",
        "coches": piezas_despiece,
    }
    with open(os.path.join(a.salida, "NM02_modelo.json"), "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # biblioteca de tipos de coche: fila aparte (y = +12, +16, +20 m) para que no se solape con el tren armado
    for k, tipo in enumerate(("Mc", "M", "R", "PR")):
        raices[tipo].location.y = 12.0 + 4.0 * k
        for ob in objs_por_tipo[tipo]:
            ob.hide_render = True
    for tipo in ("Mc", "M"):  # el despiece se coloca delante del tren y se enciende solo en sus vistas
        despieces[tipo].location = (X_DESPIECE, 0.0, ELEVACION_DESPIECE)
        mostrar_arbol(despieces[tipo], False)
    if not a.sin_render:
        for ob in entorno_despiece(cols, materiales):
            ob.hide_render = True
        entorno(cols, materiales)
        preparar_render(muestras=a.muestras)
        if not a.sin_efectos:
            efectos_materiales(materiales)
            efectos_escena(bpy.context.scene)
        renderizar(a.salida, [int(x) for x in a.vistas.split(",") if x], a.muestras)
    if not a.sin_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(a.salida, "NM02_linea2.blend")))


if __name__ == "__main__":
    main()
