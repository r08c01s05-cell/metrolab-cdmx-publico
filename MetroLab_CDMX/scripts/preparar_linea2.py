#!/usr/bin/env python3
"""Prepara el paquete publico de la Linea 2 en el esquema de dist/datos.json.

No toca datos.json ni el simulador: escribe dist/lineas/L2/datos_L2.json.
Uso (desde la raiz del proyecto):  python3 -I scripts/preparar_linea2.py
Entradas: dist/datos.json (solo para vincular estaciones de L1 y L8) y
dist/documentacion/afluencia-diaria.csv.gz (CSV-DIARIA entregado por el usuario).
"""
import collections
import csv
import datetime
import gzip
import json
import re
import statistics
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIST = RAIZ / "dist"
SALIDA = DIST / "lineas" / "L2" / "datos_L2.json"
MES_REF = "2026-07"        # mismo mes que usa afluencia_referencia de L1 y L8
MES_PREVIO = "2025-07"     # mismo mes un anio antes, para ver si 2026 es comparable
INICIO_OBRAS = "2026-02-09"  # inicio de la rehabilitacion segun prensa

# Tabla de Wikipedia (en) "Mexico City Metro Line 2", copia consultada el 2026-12-21.
# nombre, apertura, nivel, km desde la anterior, km acumulados, transbordos Metro, alcaldia o municipio
TABLA = [
    ("Cuatro Caminos", "1984-08-22", "subterranea", None, 0.0, [], "Naucalpan (Estado de México)"),
    ("Panteones", "1984-08-22", "subterranea", 1.8, 1.8, [], "Miguel Hidalgo"),
    ("Tacuba", "1970-09-14", "subterranea", 1.6, 3.4, ["7"], "Miguel Hidalgo"),
    ("Cuitláhuac", "1970-09-14", "subterranea", 0.7, 4.1, [], "Miguel Hidalgo"),
    ("Popotla", "1970-09-14", "subterranea", 0.8, 4.9, [], "Miguel Hidalgo"),
    ("Colegio Militar", "1970-09-14", "subterranea", 0.6, 5.5, [], "Miguel Hidalgo"),
    ("Normal", "1970-09-14", "subterranea", 0.7, 6.2, [], "Miguel Hidalgo"),
    ("San Cosme", "1970-09-14", "subterranea", 0.8, 7.0, [], "Cuauhtémoc"),
    ("Revolución", "1970-09-14", "subterranea", 0.8, 7.8, [], "Cuauhtémoc"),
    ("Hidalgo", "1970-09-14", "subterranea", 0.7, 8.5, ["3"], "Cuauhtémoc"),
    ("Bellas Artes", "1970-09-14", "subterranea", 0.6, 9.1, ["8"], "Cuauhtémoc"),
    ("Allende", "1970-09-14", "subterranea", 0.5, 9.6, [], "Cuauhtémoc"),
    ("Zócalo/Tenochtitlan", "1970-09-14", "subterranea", 0.8, 10.4, [], "Cuauhtémoc"),
    ("Pino Suárez", "1970-08-01", "subterranea", 0.9, 11.3, ["1"], "Cuauhtémoc"),
    ("San Antonio Abad", "1970-08-01", "superficial", 1.0, 12.3, [], "Cuauhtémoc"),
    ("Chabacano", "1970-08-01", "superficial", 0.8, 13.1, ["8", "9"], "Cuauhtémoc"),
    ("Viaducto", "1970-08-01", "superficial", 0.9, 14.0, [], "Benito Juárez"),
    ("Xola", "1970-08-01", "superficial", 0.6, 14.6, [], "Benito Juárez"),
    ("Villa de Cortés", "1970-08-01", "superficial", 0.8, 15.4, [], "Benito Juárez"),
    ("Nativitas", "1970-08-01", "superficial", 0.9, 16.3, [], "Benito Juárez"),
    ("Portales", "1970-08-01", "superficial", 1.1, 17.4, [], "Benito Juárez"),
    ("Ermita", "1970-08-01", "superficial", 0.9, 18.3, ["12"], "Benito Juárez"),
    ("General Anaya", "1970-08-01", "superficial", 1.0, 19.3, [], "Coyoacán"),
    ("Tasqueña", "1970-08-01", "superficial", 1.5, 20.8, [], "Coyoacán"),
]
# Reinauguradas el 22 de junio de 2026 segun Cronica, Publimetro y Chilango.
REINAUGURADAS_22_JUN_2026 = {"Tasqueña", "General Anaya", "Ermita", "Portales"}
VINCULOS = {  # estaciones de L1 y L8 ya modeladas que comparten transbordo con L2
    "Pino Suárez": "L1-10",
    "Bellas Artes": "L8-02",
    "Chabacano": "L8-07",
}

# Datos por estación hallados en la red el 2026-12-24 (fichas de Wikipedia, copias y resultados de búsqueda).
# lat, lon, tipo de andén, cantidad de andenes, vías, alcance del conteo ("L2" o "estacion" si es la estación
# completa con otra línea), accesibilidad, detalle de accesibilidad, accesos, confianza, nota.
# Confianza "media": ficha pública sin fuente oficial. "baja": la fuente se contradice o no desglosa L2.
# Lo que no aparece aquí no se encontró y queda en null.
EST = {
    "Cuatro Caminos": (19.459592, -99.215899, "isla", 2, 3, "estacion", "sí", None, None, "media",
                       "Terminal con tres vías. Wikipedia lista salidas con letras a ambos lados, pero la lista repite letras y no se copió."),
    "Panteones": (19.458763, -99.203153, "lateral", 2, None, "estacion", None, None, None, "media", None),
    "Tacuba": (19.459349, -99.189205, "lateral", 4, 4, "estacion", "sí", None, None, "baja",
               "Cuatro andenes laterales y cuatro vías cuentan la estación completa con L7; Wikipedia no desglosa L2."),
    "Cuitláhuac": (19.457448, -99.182038, "lateral", 2, None, "estacion", None, None,
                   {"cantidad": 2, "detalle": "Dos accesos, uno al norte y otro al sur."}, "media", None),
    "Popotla": (19.452147, -99.1747, "lateral", 2, None, "estacion", None, None, None, "media", None),
    "Colegio Militar": (19.449354, -99.172254, "lateral", 2, None, "estacion", None, None, None, "media", None),
    "Normal": (19.4444, -99.1674, "lateral", 2, None, "estacion", None, None, None, "media", None),
    "San Cosme": (19.441706, -99.161096, "lateral", 2, None, "estacion", None, None,
                  {"cantidad": 2, "detalle": "Dos salidas."}, "media", None),
    "Revolución": (19.439561, -99.155431, "lateral", 2, None, "estacion", "sí", None, None, "baja",
                   "La ficha en español da 19.4392, -99.154347, más de 100 m de diferencia; hay que contrastar con SEMOVI."),
    "Hidalgo": (19.437295, -99.147105, "lateral", 4, 4, "estacion", "parcial", None, None, "baja",
                "Cuatro andenes laterales y cuatro vías cuentan la estación completa con L3; Wikipedia no desglosa L2."),
    "Bellas Artes": (19.436243, -99.141955, "lateral", 2, 4, "L2", "parcial",
                     "La ficha en inglés dice accesible y la ficha en español dice accesibilidad parcial.",
                     {"cantidad": 8, "detalle": "Ocho direcciones de acceso en la ficha en español: dos en Av. Hidalgo junto a la Alameda, una en Cerrada 2 de Abril, "
                                                "una en Av. Hidalgo junto al Palacio y cuatro sobre el Eje Central. No se sabe si incluyen las de L8."},
                     "media", "Las cuatro vías son de la estación completa (L2 y L8)."),
    "Allende": (19.435514, -99.137406, "lateral", 2, None, "estacion", None, None, None, "media", None),
    "Zócalo/Tenochtitlan": (19.433248, -99.1329, "lateral", 2, None, "estacion", "parcial",
                            "Un elevador, según la ficha.",
                            {"cantidad": 6, "detalle": "Seis salidas."}, "media", None),
    "Pino Suárez": (19.425336, -99.132943, "lateral", 4, 4, "estacion", "sí", None, None, "baja",
                    "Cuatro andenes laterales y cuatro vías cuentan la estación completa con L1; Wikipedia no desglosa L2."),
    "San Antonio Abad": (19.418597, -99.134145, "isla", 1, 2, "estacion", "sí", None, None, "media",
                         "En el camellón de la Calzada San Antonio Abad. La ficha dice reconstruida en 2026."),
    "Chabacano": (19.40917, -99.13556, None, None, None, "estacion", "sí",
                  "La ficha cuenta dos o cuatro elevadores según el apartado.",
                  {"cantidad": 2, "detalle": "L2 tiene dos accesos, uno al este (Vista Alegre) y otro al oeste (Obrera). "
                                             "El pasillo elevado de transbordo L2 a L9 mide unos 200 m."}, "baja",
                  "Wikipedia describe dos andenes laterales y uno central por línea (solución española) y no desglosa el andén de L2."),
    "Viaducto": (19.400808, -99.136891, "isla", 1, 2, "estacion", "no",
                 "Wikipedia la marca no accesible; no se encontró si cambió con la remodelación de 2026.",
                 {"cantidad": 2, "detalle": "Dos salidas, una al este y otra al oeste."}, "media", None),
    "Xola": (19.3952, -99.1377, "isla", 1, None, "estacion", "sí", None, None, "media", None),
    "Villa de Cortés": (19.38753, -99.138994, "isla", 1, None, "estacion", "sí", None, None, "media", None),
    "Nativitas": (19.379474, -99.140217, "isla", 1, None, "estacion", "sí", None,
                  {"cantidad": None, "detalle": "Accesos a los lados este y oeste."}, "media", None),
    "Portales": (19.3698, -99.1416, "isla", 1, None, "estacion", "sí", None, None, "media", None),
    "Ermita": (19.361883, -99.142942, None, None, 4, "estacion", None, None, None, "baja",
               "La ficha dice una isla y dos laterales con cuatro vías, mezclando L2 y L12 sin decir cuál es de cada una."),
    "General Anaya": (19.353259, -99.145002, "isla", 1, 2, "estacion", "sí", None, None, "media", None),
    "Tasqueña": (19.344168, -99.142685, "lateral", 2, 2, "estacion", "sí",
                 "Elevadores, guía podotáctil y braille, según la ficha.", None, "media",
                 "Patio y taller de trenes junto a la estación."),
}

# Distancias entre estaciones con metros exactos en las fichas de Wikipedia (por nombre de origen y destino).
DETALLE_INTERESTACION = {
    ("Allende", "Zócalo/Tenochtitlan"): 602,
    ("Zócalo/Tenochtitlan", "Pino Suárez"): 745,
    ("San Antonio Abad", "Chabacano"): 642,
    ("Chabacano", "Viaducto"): 774,
    ("General Anaya", "Tasqueña"): 1330,
}

# Las 16 estaciones que el gobierno dice haber intervenido (Tasqueña a Revolución).
INTERVENIDAS_2026 = {
    "Tasqueña", "General Anaya", "Ermita", "Portales", "Nativitas", "Villa de Cortés", "Xola", "Viaducto",
    "Chabacano", "San Antonio Abad", "Pino Suárez", "Zócalo/Tenochtitlan", "Allende", "Bellas Artes", "Hidalgo", "Revolución",
}

# Cambios visibles que la prensa atribuye a cada estación.
CAMBIOS_PRENSA = {
    "Tasqueña": "Puertas automáticas nuevas en los accesos y pasillos de acceso continuo en lugar de torniquetes.",
    "General Anaya": "Muros verdes con macetas de plantas y flores.",
    "Portales": "Murales nuevos en el vestíbulo.",
    "Bellas Artes": ("Pisos y muros con materiales que imitan el Palacio de Bellas Artes, luminarias parecidas a las del Palacio y letreros de estilo Art Decó. "
                     "Entregada el 7 de julio de 2026; una nota anterior decía que aún faltaban letreros con el nombre."),
    "Hidalgo": "Entregada el 7 de julio de 2026 con candelabros y una imagen que busca recordar el Palacio de Bellas Artes.",
    "Allende": "Entregada el 7 de julio de 2026 con pisos, muros, señalética, luces LED, cámaras, taquillas, escaleras eléctricas y accesos renovados.",
    "San Antonio Abad": "Cristalería de las cubiertas sustituida por completo, según Publimetro (20 de mayo de 2026).",
}

# Cierres que la prensa confirma para 2026. La afluencia diaria en cero es la comprobación numérica.
CIERRES_PRENSA = {
    "San Antonio Abad": "Cerrada desde el 17 de marzo de 2026.",
    "Chabacano": "Cierre total o parcial durante las obras; una nota de Chilango anuncia su apertura después del 22 de junio.",
    "Viaducto": "Cierre parcial durante las obras.",
    "Portales": "Cerrada entre mayo y junio de 2026; reabierta el 22 de junio.",
    "Nativitas": "Cerrada entre mayo y junio de 2026.",
    "Zócalo/Tenochtitlan": "Cerrada desde principios de junio de 2026; una nota de Chilango la daba aún cerrada.",
}


def metros_entre(a, b):
    """Distancia en línea recta entre dos puntos (lat, lon) en metros, fórmula de haversine."""
    import math
    r = 6371008.8
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def arreglar(s):
    try:
        return s.encode("latin-1").decode("utf-8")
    except Exception:
        return s


def norm_linea(s):
    s = unicodedata.normalize("NFD", arreglar(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.upper().replace("LINEA", "").strip())


def leer_afluencia():
    por_est = collections.defaultdict(dict)
    with gzip.open(DIST / "documentacion" / "afluencia-diaria.csv.gz", "rt", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if norm_linea(fila["linea"]) != "2":
                continue
            por_est[arreglar(fila["estacion"]).strip()][fila["fecha"]] = float(fila["afluencia"] or 0)
    return por_est


def resumen_afluencia(serie):
    mes = {f: v for f, v in serie.items() if f.startswith(MES_REF)}
    previo = {f: v for f, v in serie.items() if f.startswith(MES_PREVIO)}
    perfil = collections.defaultdict(list)
    for f, v in mes.items():
        perfil[str(datetime.date.fromisoformat(f).weekday())].append(v)
    obras = [v for f, v in serie.items() if INICIO_OBRAS <= f <= "2026-07-31"]
    return {
        "fuente": "CSV-DIARIA",
        "mes": MES_REF,
        "total_mes": int(sum(mes.values())),
        "promedio_diario": round(statistics.mean(mes.values()), 2),
        "perfil_dia_semana": {k: round(statistics.mean(v), 2) for k, v in sorted(perfil.items())},
        "nota": "0=lunes a 6=domingo; promedio de afluencia registrada, no ocupación ni flujo horario.",
        "llegadas_por_hora": None,
        "matriz_origen_destino": None,
        "comparacion_mismo_mes_anio_previo": {
            "mes": MES_PREVIO,
            "promedio_diario": round(statistics.mean(previo.values()), 2),
        },
        "dias_en_cero_desde_inicio_obras": sum(1 for v in obras if v == 0),
        "dias_en_cero_en_mes_referencia": sum(1 for v in mes.values() if v == 0),
    }


def main():
    datos = json.load(open(DIST / "datos.json", encoding="utf-8"))
    ids_ref = {e["id"]: e["nombre"] for e in datos["estaciones"]}
    for nombre, ident in VINCULOS.items():
        assert ids_ref[ident].replace("á", "a").lower()[:5] == nombre.replace("á", "a").lower()[:5], (nombre, ident)

    afl = leer_afluencia()
    faltan = [t[0] for t in TABLA if t[0] not in afl]
    assert not faltan, f"Sin afluencia para {faltan}"

    estaciones, interestaciones = [], []
    for i, (nombre, apertura, nivel, d_km, acum, transb, alc) in enumerate(TABLA, start=1):
        ident = f"L2-{i:02d}"
        res = resumen_afluencia(afl[nombre])
        notas = ["Datos de orden, nivel, transbordos y alcaldía tomados de Wikipedia (en); falta contrastar con capa de SEMOVI."]
        cambios = None
        if nombre in REINAUGURADAS_22_JUN_2026:
            cambios = "Reinaugurada el 22 de junio de 2026 tras remodelación; su aspecto actual difiere del anterior."
        elif res["dias_en_cero_desde_inicio_obras"] >= 3:
            cierre = CIERRES_PRENSA.get(nombre)
            cambios = (f"Afluencia en cero {res['dias_en_cero_desde_inicio_obras']} días desde el 9 de febrero de 2026: "
                       + ("la prensa confirma cierre por obras. " if cierre else "cierre por obras probable, no confirmado en documento. ")
                       + "Su aspecto pudo cambiar.")
        if nombre in CAMBIOS_PRENSA:
            cambios = (cambios + " " if cambios else "") + "Según prensa: " + CAMBIOS_PRENSA[nombre]
        if nombre == "Tasqueña":
            notas.append("Terminal con correspondencia al Tren Ligero a Xochimilco (no Metro). Taller Tasqueña de trenes NM-02.")
        if nombre == "Cuatro Caminos":
            notas.append("Está en el municipio de Naucalpan (Estado de México), no en una alcaldía de la CDMX.")
        lat, lon, t_and, n_and, vias, alcance, acc, acc_det, accesos, conf, nota_est = EST[nombre]
        if nota_est:
            notas.append(nota_est)
        estaciones.append({
            "id": ident,
            "linea": 2,
            "orden": i,
            "nombre": nombre,
            "alcaldia": alc,
            "terminal": i in (1, len(TABLA)),
            "correspondencias_metro": transb,
            "fuente": "WIKI-L2",
            "estado": "borrador_publico",
            "complejo_compartido": None,
            "estaciones_vinculadas": [VINCULOS[nombre]] if nombre in VINCULOS else [],
            "coordenadas": {"lat": lat, "lon": lon, "fuente": "WIKI-EST", "confianza": conf,
                            "nota": "Punto aproximado de la ficha pública; no es la posición del andén."},
            "cota_anden_m": None,
            "ancho_anden_m": None,
            "tipo_anden": ({"tipo": t_and, "cantidad": n_and, "vias": vias, "alcance_del_conteo": alcance,
                            "fuente": "WIKI-EST", "confianza": conf} if (t_and or n_and or vias) else None),
            "lado_apertura_por_sentido": None,
            "tipo_construccion_actual": (
                "Cajón subterráneo (según Wikipedia en español)" if nivel == "subterranea"
                else "En superficie; muros de concreto reforzado sobre zapatas corridas (según Wikipedia en español)"),
            "accesos": ({**accesos, "fuente": "WIKI-EST", "confianza": "media"} if accesos else None),
            "accesibilidad": ({"estado": acc, "detalle": acc_det, "fuente": "WIKI-EST", "confianza": conf}
                              if acc else None),
            "intervenida_2026_segun_prensa": nombre in INTERVENIDAS_2026,
            "cierres_prensa_2026": ({"texto": CIERRES_PRENSA[nombre], "fuente": "PRENSA-OBRAS-2026", "confianza": "media"}
                                    if nombre in CIERRES_PRENSA else None),
            "geometria_3d": None,
            "notas": " ".join(notas),
            "cambios_2026": cambios,
            "afluencia_referencia": res,
            "senaletica_referencia": {
                "fuente": "MANUAL-MI",
                "pagina_iconografia": None,
                "icono_individual_validado": False,
                "letreros_instalados": None,
            },
            "entorno_visual": {
                "tipo": nivel,
                "categoria": None,
                "perfil": None,
                "fuente": "WIKI-L2",
                "vigencia": "Nivel publicado; geometría actual por verificar.",
                "geometria": "Sin geometría: falta video o fotos de la estación.",
                "modelo_video": None,
            },
            "apertura": apertura,
        })
        if i > 1:
            previa = TABLA[i - 2][0]
            ant = EST[previa]
            recta = round(metros_entre((ant[0], ant[1]), (lat, lon)))
            exacta = DETALLE_INTERESTACION.get((previa, nombre))
            publicada = int(round(d_km * 1000))
            nota_t = "Distancia con un decimal en km tomada de Wikipedia; no usar como kilometraje topográfico."
            if exacta:
                nota_t += (f" La ficha de la estación da {exacta} m, {abs(exacta - publicada)} m "
                           f"{'menos' if exacta < publicada else 'más'} que la tabla de la línea; no se resolvió cuál es mejor.")
            ref = exacta or publicada
            razon = recta / ref
            if razon > 1.05:
                coherencia = "recta_mayor_que_la_distancia"   # no puede pasar si coordenadas y distancia fueran exactas
            elif razon < 0.75:
                coherencia = "recta_mucho_menor"              # posible por curvas, o por coordenadas imprecisas
            else:
                coherencia = "ok"
            interestaciones.append({
                "id": f"L2-T{i - 1:02d}",
                "linea": 2,
                "origen": f"L2-{i - 1:02d}",
                "destino": ident,
                "coherencia_coordenadas_distancia": {"estado": coherencia, "razon_recta_sobre_distancia": round(razon, 2),
                                                     "distancia_usada_m": ref},
                "longitud_interestacion_publicada_m": publicada,
                "longitud_interestacion_detallada_m": ({"valor": exacta, "fuente": "WIKI-EST", "confianza": "media"}
                                                       if exacta else None),
                "distancia_en_linea_recta_m": {"valor": recta, "origen": "calculada con las coordenadas de las fichas",
                                               "confianza": "baja"},
                "resolucion_m": 100,
                "fuente": "WIKI-L2",
                "estado": "borrador_publico_por_validar",
                "distancia_entre_puntos_de_parada_m": None,
                "perfil_longitudinal": None,
                "curvas": None,
                "velocidad_limite": None,
                "subestaciones_asociadas": None,
                "nota": nota_t,
            })

    suma = sum(t[3] for t in TABLA if t[3])
    linea = {
        "linea": 2,
        "nombre": "Cuatro Caminos - Tasqueña",
        "longitud_total_publicada_m": 23431,
        "longitud_servicio_publicada_m": 20713,
        "fuente": "WIKI-L2",
        "nota_longitudes": (f"Total = longitud de vía publicada (incluye maniobras); servicio = longitud de línea. "
                            f"La suma de distancias entre estaciones da {suma:.1f} km, 87 m más que la longitud de servicio, por redondeo."),
        "flota_actual_confirmada": None,
        "numero_SR_actual_confirmado": None,
        "modelos_flota_publicos": [{
            "modelo": "NM-02", "nombre": "Neumático Mexicano 2002", "rodadura": "neumática",
            "cantidad": 45, "composicion": "9 coches comunicados entre sí",
            "composicion_coches": "Mc+T+M+M+T+M+M+T+Mc",
            "coches_totales": 405,
            "fabricantes": "Bombardier y CAF (17 trenes de CAF, el resto de Bombardier)",
            "longitud_tren_m": 150.9,
            "ancho_m": 2.5,
            "alto_m": 3.6,
            "capacidad_pasajeros": [
                {"valor": 1460, "nota": "con 6 pasajeros por m², Wikipedia en inglés", "fuente": "WIKI-NM02"},
                {"valor": 1530, "nota": "ficha de la categoría NM-02 en Wikimedia Commons", "fuente": "COMMONS-NM02"},
                {"valor": 2000, "nota": "cifra redonda dicha por el director del Metro (Crónica, 22 de junio de 2026)", "fuente": "PRENSA-FLOTA-2026"},
            ],
            "velocidad_maxima_kmh": {"valor": 70, "fuente": "COMMONS-NM02", "confianza": "baja",
                                     "nota": "Dato del tren, no límite de la línea."},
            "en_servicio_desde": 2005,
            "zapatas_de_freno_por_tren": 140,
            "fuente": "WIKI-NM02",
            "confianza": "media",
            "discrepancias": [
                "El Universal (2005) habla de 31 trenes al estrenarse y Wikipedia de 45 en total.",
                "La copia de Wikipedia dice que el NM-02 sirve también en la L7; no se confirmó.",
            ],
        }],
        "flota_indicaciones_prensa_2026": {
            "adquiridos_2003": 45,
            "trenes_en_revision_en_taller_tasqueña": 37,
            "trenes_en_revision_general_anunciada": 28,
            "meta_trenes_en_operacion": 32,
            "trenes_recuperados_reincorporados": 7,
            "trenes_en_operacion_antes_de_obras": 28,
            "trenes_en_operacion_julio_2026": 34,
            "fuente_operacion_julio_2026": "PRENSA-FLOTA-2026",
            "estado": ("Cifras de prensa de 2025 y 2026 que no coinciden entre sí; no sustituyen un inventario. "
                       "En julio de 2026 la jefa de Gobierno dijo 34 trenes en operación contra 28 antes (Publimetro, La Razón, Crónica); "
                       "Expansión y Chilango dicen 27 contra 34, y las notas hablan de seis o siete trenes recuperados."),
        },
        "taller": "Tasqueña",
        "traccion": {"tension_V_cc": 750, "captacion": "barra guía", "fuente": "WIKI-L2",
                     "trabajos_2026": [
                         "Mantenimiento mayor de transformadores, rectificadores y cableado (Récord, 3 de febrero de 2026).",
                         "Sustitución de cableado de tracción en un tramo que la nota no completa (Crónica, 22 de junio de 2026).",
                         "Rehabilitación de 25 subestaciones de alumbrado y fuerza por 188 millones de pesos (TV Azteca).",
                     ],
                     "nota": "No se encontró cuántas subestaciones de rectificación tiene la línea ni dónde están."},
        "operacion": {
            "velocidad_de_operacion_kmh": {"valor": 36, "fuente": "WIKI-L2", "confianza": "baja",
                                           "nota": "Cifra de la ficha de la línea en inglés; sin otra fuente."},
            "tiempo_recorrido_programado_min": {"valor": 38, "fuente": "TRANSIT-APP", "confianza": "baja",
                                                "nota": "Un resultado de Transit para la salida de las 4:00 de Tasqueña a Cuatro Caminos."},
            "intervalos_en_prensa": [
                {"texto": "Entre 4 y 5 minutos con 16 trenes en circulación, en pilotaje automático.", "fecha": None,
                 "fuente": "PRENSA-OPERACION", "confianza": "baja",
                 "nota": "Nota sobre un reinicio de servicio; la fecha no aparece en el resultado de búsqueda."},
            ],
            "pendiente": "Intervalos oficiales por hora y sentido, y tiempos de recorrido por interestación.",
        },
        "senalizacion_y_control": {
            "pilotaje_automatico": {"frecuencia_khz": 135, "instalado": "1975 a 1985", "fuente": "WIKI-L2-ES", "confianza": "media",
                                    "nota": "Copia antigua de Wikipedia en español."},
            "estado_percibido": ("Una nota de prensa sin fecha visible decía que señalización, pilotaje automático y vías no se habían renovado desde 1970 "
                                 "(nota «Tiene la Línea del Futuro modernización a medias» en vLex)."),
            "trabajos_2026": "Se anunció la modernización del pilotaje automático y del mando centralizado (Récord, febrero y abril de 2026); no se confirmó que se haya hecho.",
            "fuente": "PRENSA-OPERACION",
        },
        "tramos": {
            "subterraneo": {"desde": "L2-01", "hasta": "L2-14"},
            "superficial": {"desde": "L2-15", "hasta": "L2-24", "longitud_aprox_m": 8500,
                            "nota": "Diferencia de distancias acumuladas (12.3 a 20.8 km); aproximada."},
        },
        "rehabilitacion_2026": {
            "inicio": INICIO_OBRAS,
            "reinauguracion_cuatro_estaciones": "2026-06-22",
            "entrega_bellas_artes_hidalgo_allende": "2026-07-07",
            "estaciones_intervenidas_segun_prensa": 16,
            "nota_estaciones": "Son 16 estaciones de Tasqueña a Revolución. La cifra de 19 que citó Crónica cuenta estaciones de varias líneas.",
            "inversion_mdp": 2200,
            "inversion_mdp_anunciada_antes": [1600, 1730],
            "trabajos_informados": [
                "Rehabilitación estructural y rectificación de vía, y cambio de durmientes.",
                "25 cárcamos de bombeo por 21 millones de pesos.",
                "Red contra incendios en toda la línea (unos 38 km, según una nota).",
                "Unas 800 cámaras de videovigilancia en la línea; 202 solo en Bellas Artes, Hidalgo y Allende.",
                "Sistema de información al usuario en 8 estaciones.",
                ("Más de 6,300 m² de pisos, casi 7,000 m² impermeabilizados y más de 1,800 luminarias LED; "
                 "la nota de Crónica del 22 de junio no aclara si es de las cuatro estaciones entregadas ese día o de toda la línea."),
                "Trenes: luces LED, ventiladores recuperados, paredes y techos mejorados, 75 % de los vidrios atendidos y plásticos antiderrapantes en algunos asientos.",
            ],
            "nota_trabajos": "Cifras de prensa de gobierno; cada una viene de una nota distinta y no se contrastó con documentos del Metro.",
            "fuente": "PRENSA-OBRAS-2026",
        },
    }

    paquete = {
        "version": "borrador-L2-2",
        "fecha_corte": datetime.date.today().isoformat(),
        "alcance": "Paquete público preliminar de la Línea 2. No está conectado al simulador ni a datos.json.",
        "esquema_notas": [
            "Mismos campos que dist/datos.json para estaciones, interestaciones y lineas.",
            "Campos extra de L2: estaciones_vinculadas, cambios_2026, apertura, resolucion_m, accesibilidad, "
            "intervenida_2026_segun_prensa, cierres_prensa_2026, longitud_interestacion_detallada_m, distancia_en_linea_recta_m.",
            "Los datos hallados en la red llevan fuente y confianza (media o baja). Ninguno es dato oficial del Metro.",
            "Coordenadas, tipo_anden y accesos ya no son null donde la ficha pública los da; en datos.json siguen en null.",
        ],
        "linea": linea,
        "estaciones": estaciones,
        "interestaciones": interestaciones,
        "fuentes": {
            "WIKI-L2": "https://en.wikipedia.org/wiki/Mexico_City_Metro_Line_2",
            "WIKI-NM02": "https://en.wikipedia.org/wiki/NM-02_(Mexico_City_Metro)",
            "CSV-DIARIA": "dist/documentacion/afluencia-diaria.csv.gz (archivo del usuario, hasta 2026-07-31)",
            "PRENSA-L2-2026": [
                "https://www.cronica.com.mx/metropoli/2026/06/22/renuevan-cuatro-estaciones-de-la-l2-del-metro-con-inversion-de-2-mil-200-mdp/",
                "https://www.publimetro.com.mx/noticias/2026/06/22/linea-2-del-metro-estrena-nueva-cara-estas-son-las-estaciones-que-reabrieron-en-cdmx/",
                "https://www.chilango.com/noticias/transporte/cuando-abre-estacion-chabacano-linea-2-metro-cdmx-fecha/",
            ],
            "WIKI-EST": ("Ficha de cada estación en en.wikipedia.org (coordenadas, andenes, vías, estructura, accesibilidad), consultada el 2026-12-24 "
                         "por copias y resultados de búsqueda; la fecha de cada copia varía. Ejemplos: "
                         "https://en.wikipedia.org/wiki/Bellas_Artes_metro_station_(Mexico_City), "
                         "https://en.wikipedia.org/wiki/Revoluci%C3%B3n_metro_station_(Mexico_City)"),
            "WIKI-L2-ES": "https://es.wikipedia.org/wiki/L%C3%ADnea_2_del_Metro_de_la_Ciudad_de_M%C3%A9xico",
            "WIKI-BELLAS-ARTES-ES": "https://es.wikipedia.org/wiki/Bellas_Artes_(estaci%C3%B3n_del_Metro_de_Ciudad_de_M%C3%A9xico)",
            "COMMONS-NM02": "https://commons.wikimedia.org/wiki/Category:NM-02 (no se pudo abrir desde aquí; dato visto en un resultado de búsqueda)",
            "TRANSIT-APP": "https://transitapp.com/en/region/mexico-city/metro/metro-2",
            "PRENSA-FLOTA-2026": [
                "https://www.publimetro.com.mx/noticias/2026/07/07/con-inversion-historica-clara-brugada-entrega-la-modernizacion-integral-de-tres-estaciones-de-la-linea-2-del-metro/",
                "https://www.razon.com.mx/ciudad/2026/07/08/entrega-brugada-3-estaciones-de-la-l2-del-metro/",
                "https://www.cronica.com.mx/metropoli/2026/07/07/concluye-renovacion-de-16-estaciones-de-l2-del-metro-modelo-se-replicara-en-l3/",
                "https://politica.expansion.mx/cdmx/2026/06/22/clara-brugada-linea-3-metro-cdmx-renovacion-sin-cierres",
            ],
            "PRENSA-OBRAS-2026": [
                "https://www.record.com.mx/historia/remodelacion-de-la-linea-2-del-metro-que-estaciones-cerraran-y-cuanto-tiempo-duraran-las-obras-2026020322171968469",
                "https://www.chilango.com/noticias/transporte/linea-2-del-metro-tendra-intervencion-antes-del-mundial-asi-sera-y-esto-le-haran/",
                "https://www.tvazteca.com/aztecanoticias/linea-2-del-metro-cdmx-cerrara-por-obras-del-mundial-2026-conoce-las-fechas-clave",
                "https://www.chilango.com/noticias/transporte/linea-2-del-metro-asi-quedo-la-remodelacion-de-las-estaciones/",
                "https://www.cronica.com.mx/metropoli/2026/05/25/linea-2-del-metro-cdmx-que-estaciones-permanecen-cerradas/",
                "https://www.publimetro.com.mx/noticias/2026/05/20/adrian-rubalcava-supervisa-megaobra-en-la-linea-2-promete-a-turistas-estaciones-renovadas-en-mayo/",
            ],
            "PRENSA-OPERACION": [
                "https://portalautomotriz.com/print/noticias/transporte/dieciseis-trenes-en-operacion-en-el-reinicio-de-servicio-de-la-linea-2",
                "https://vlex.com.mx/vid/linea-futuro-modernizacion-medias-357803098",
                "https://www.record.com.mx/historia/metro-cdmx-linea-2-ya-tiene-fecha-de-reapertura-esto-dijo-el-gobierno-capitalino-2026042822303677933",
            ],
        },
        "pendientes_publicos": [
            "Coordenadas oficiales y alcaldía por estación (capa de SEMOVI en SIEG, hay que bajarla); las de ahora son de fichas públicas.",
            "Cota, ancho y largo de andén, lado de apertura por sentido y accesos de las estaciones sin conteo.",
            "Tipo de andén de L2 en Tacuba, Hidalgo, Pino Suárez, Chabacano y Ermita, donde la ficha mezcla líneas.",
            "Perfil longitudinal, curvas, velocidad límite y posición de subestaciones de rectificación.",
            "Página del manual de SEMOVI con el pictograma de cada estación.",
            "Inventario actual de trenes NM-02 asignados a la línea y su numeración.",
            "Intervalos oficiales por hora y sentido, y tiempos entre estaciones.",
            "Accesibilidad de las estaciones sin dato y de Viaducto tras 2026.",
            "Revisión de licencia de cada foto de Commons antes de usarla.",
        ],
        "pendientes_del_usuario": [
            "Video o fotos de cada una de las 24 estaciones, con fecha de grabación.",
            "Indicar cuáles se grabaron antes y cuáles después de la remodelación de 2026.",
            "Material del tren NM-02 (exterior, interior, cabina) si se quiere modelar.",
            "Material del taller Tasqueña si se quiere recorrer.",
        ],
        "advertencias": [
            "Las 24 estaciones son borrador: ninguna tiene geometría 3D.",
            "El mes de referencia (2026-07) no tiene días en cero en ninguna estación; los meses de febrero a junio sí por las obras.",
            "No se han inventado cotas, anchos, curvas ni posiciones de subestaciones.",
            "Coordenadas, andenes y accesibilidad vienen de fichas de Wikipedia, no de una fuente oficial; sirven para ubicar y dimensionar, no para topografía.",
            "Las copias de Wikipedia consultadas tienen fechas distintas y algunas se contradicen (Revolución, Bellas Artes, Chabacano, Viaducto); cada caso lleva confianza baja o nota.",
            "La distancia en línea recta se calculó con esas coordenadas y puede diferir de la distancia por vía; no sustituye a la publicada.",
            ("En varias interestaciones la línea recta resulta mayor que la distancia publicada, lo que no puede ser si ambos datos fueran exactos. "
             "Se marcan en coherencia_coordenadas_distancia; las coordenadas de las fichas son aproximadas y no deben usarse para medir."),
            "La prensa de 2026 da cifras de trenes y de estaciones que no coinciden entre sí; se conservan todas con su fuente.",
        ],
    }
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(paquete, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("escrito", SALIDA, "estaciones", len(estaciones), "interestaciones", len(interestaciones))


if __name__ == "__main__":
    main()
