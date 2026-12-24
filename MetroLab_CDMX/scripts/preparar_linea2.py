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
            cambios = (f"Afluencia en cero {res['dias_en_cero_desde_inicio_obras']} días desde el 9 de febrero de 2026: "
                       "cierre por obras probable, no confirmado en documento. Su aspecto pudo cambiar.")
        if nombre == "Tasqueña":
            notas.append("Terminal con correspondencia al Tren Ligero a Xochimilco (no Metro). Taller Tasqueña de trenes NM-02.")
        if nombre == "Cuatro Caminos":
            notas.append("Está en el municipio de Naucalpan (Estado de México), no en una alcaldía de la CDMX.")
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
            "coordenadas": None,
            "cota_anden_m": None,
            "ancho_anden_m": None,
            "tipo_anden": None,
            "lado_apertura_por_sentido": None,
            "tipo_construccion_actual": None,
            "accesos": None,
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
            interestaciones.append({
                "id": f"L2-T{i - 1:02d}",
                "linea": 2,
                "origen": f"L2-{i - 1:02d}",
                "destino": ident,
                "longitud_interestacion_publicada_m": int(round(d_km * 1000)),
                "resolucion_m": 100,
                "fuente": "WIKI-L2",
                "estado": "borrador_publico_por_validar",
                "distancia_entre_puntos_de_parada_m": None,
                "perfil_longitudinal": None,
                "curvas": None,
                "velocidad_limite": None,
                "subestaciones_asociadas": None,
                "nota": "Distancia con un decimal en km tomada de Wikipedia; no usar como kilometraje topográfico.",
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
            "cantidad": None, "composicion": "9 coches comunicados entre sí (Wikipedia)",
            "fuente": "WIKI-NM02",
        }],
        "flota_indicaciones_prensa_2026": {
            "adquiridos_2003": 45,
            "trenes_en_revision_en_taller_tasqueña": 37,
            "trenes_en_revision_general_anunciada": 28,
            "meta_trenes_en_operacion": 32,
            "trenes_recuperados_reincorporados": 7,
            "estado": "Cifras de prensa de 2025 y 2026 que no coinciden entre sí; no sustituyen un inventario.",
        },
        "taller": "Tasqueña",
        "traccion": {"tension_V_cc": 750, "captacion": "barra guía", "fuente": "WIKI-L2"},
        "tramos": {
            "subterraneo": {"desde": "L2-01", "hasta": "L2-14"},
            "superficial": {"desde": "L2-15", "hasta": "L2-24", "longitud_aprox_m": 8500,
                            "nota": "Diferencia de distancias acumuladas (12.3 a 20.8 km); aproximada."},
        },
        "rehabilitacion_2026": {
            "inicio": INICIO_OBRAS,
            "reinauguracion_cuatro_estaciones": "2026-06-22",
            "estaciones_intervenidas_segun_prensa": 19,
            "inversion_mdp": 2200,
            "fuente": "PRENSA-L2-2026",
        },
    }

    paquete = {
        "version": "borrador-L2-1",
        "fecha_corte": datetime.date.today().isoformat(),
        "alcance": "Paquete público preliminar de la Línea 2. No está conectado al simulador ni a datos.json.",
        "esquema_notas": [
            "Mismos campos que dist/datos.json para estaciones, interestaciones y lineas.",
            "Campos extra de L2: estaciones_vinculadas, cambios_2026, apertura, resolucion_m.",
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
        },
        "pendientes_publicos": [
            "Coordenadas y alcaldía oficial por estación (capa de SEMOVI en SIEG, hay que bajarla).",
            "Cota, ancho y tipo de andén, lado de apertura y accesos por estación.",
            "Perfil longitudinal, curvas, velocidad límite y posición de subestaciones de rectificación.",
            "Página del manual de SEMOVI con el pictograma de cada estación.",
            "Inventario actual de trenes NM-02 asignados a la línea.",
            "Intervalos por hora y sentido.",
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
        ],
    }
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(paquete, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("escrito", SALIDA, "estaciones", len(estaciones), "interestaciones", len(interestaciones))


if __name__ == "__main__":
    main()
