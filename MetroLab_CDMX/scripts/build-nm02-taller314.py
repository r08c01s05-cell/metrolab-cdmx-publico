#!/usr/bin/env python3
"""Prepara los GLB del NM-02 para el taller del simulador (revisión 314).

Entrada: assets-source/nm02_linea2/NM02_Mc.glb y NM02_M.glb (coches armados)
         y sus equivalentes *_despiece.glb (mismas mallas, con un nodo
         Pieza_<id> por pieza y su desplazamiento).
Salida:  dist/models/NM02_cabina.glb.gz (coche Mc) y NM02_intermedio.glb.gz (coche M).

No se toca la geometría ni el binario. Solo se escriben extras en los nodos:
  familia_visual  familia que el taller usa para agrupar (techo, interior, cabina...)
  pieza172        identificador de la pieza del despiece, por ejemplo 01_techo
  pieza_nombre314 nombre en español de la pieza
  pieza_texto314  descripción de lo que se modeló en esa pieza
  despiece172     desplazamiento de la vista explotada en metros, ejes del GLB (Y arriba)
Los nodos se renombran como "<pieza> · <material>" para que la lista del taller se lea bien,
salvo las hojas de puerta, cuyo nombre lo usan las prácticas de puertas.

Uso: python3 scripts/build-nm02-taller314.py   (desde MetroLab_CDMX)
"""
import gzip, json, os, struct, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEN = os.path.join(RAIZ, 'assets-source', 'nm02_linea2')
DESTINO = os.path.join(RAIZ, 'dist', 'models')

# Categoría del taller y familia visual que la produce (ver partCategory en workshop-core.js).
FAMILIA = {
    '01_techo': 'roof',
    '02_cielo_interior': 'interior314_cielo',
    '03_pasamanos': 'interior314_pasamanos',
    '04_asientos': 'interior314_asientos',
    '05_piso_interior': 'interior314_piso',
    '06_cabina_interior': 'cab',
    '07_pared_pos': 'wallPos',
    '08_pared_neg': 'wallNeg',
    '09_rejillas_pos': 'rejillas314',
    '10_rejillas_neg': 'rejillas314',
    '11_marcos_puerta_pos': 'Puerta_S1_marco314',
    '12_marcos_puerta_neg': 'Puerta_S-1_marco314',
    '13_ventanas_pos': 'ventanas314',
    '14_ventanas_neg': 'ventanas314',
    '15_hojas_puerta_pos': 'Puerta_S1_hojas314',
    '16_hojas_puerta_neg': 'Puerta_S-1_hojas314',
    '17_umbrales': 'umbrales314',
    '18_bastidor': 'mecanica',
    '19_equipo_bajo_caja': 'mecanica',
    '20_bogie_trasero': 'mecanica',
    '21_bogie_delantero': 'mecanica',
    '22_fuelle_trasero': 'fuelle314',
    '23_fuelle_delantero': 'fuelle314',
    '24_frente_cabina': 'cab',
}


def leer_glb(ruta):
    datos = open(ruta, 'rb').read()
    magia, version, largo = struct.unpack('<4sII', datos[:12])
    assert magia == b'glTF' and version == 2, ruta
    pos, js, binario = 12, None, b''
    while pos < len(datos):
        n, tipo = struct.unpack('<II', datos[pos:pos + 8])
        trozo = datos[pos + 8:pos + 8 + n]
        pos += 8 + n
        if tipo == 0x4E4F534A:
            js = json.loads(trozo)
        elif tipo == 0x004E4942:
            binario = trozo
    return js, binario


def escribir_glb(js, binario):
    texto = json.dumps(js, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    texto += b' ' * (-len(texto) % 4)
    binario += b'\0' * (-len(binario) % 4)
    total = 12 + 8 + len(texto) + 8 + len(binario)
    return (struct.pack('<4sII', b'glTF', 2, total)
            + struct.pack('<II', len(texto), 0x4E4F534A) + texto
            + struct.pack('<II', len(binario), 0x004E4942) + binario)


def prefijo(nombre):
    return (nombre or '').split('__')[0]


def tabla_despiece(js):
    """prefijo de nodo -> datos de la pieza, leído de los nodos Pieza_<id> del GLB de despiece."""
    nodos = js['nodos'] if 'nodos' in js else js['nodes']
    tabla = {}
    def bajar(i, pieza):
        n = nodos[i]
        nombre = n.get('name', '')
        if 'mesh' in n or nombre.startswith('Puerta_'):
            tabla[prefijo(nombre)] = pieza
        for hijo in n.get('children', []):
            bajar(hijo, pieza)
    for n in nodos:
        nombre = n.get('name', '')
        if not nombre.startswith('Pieza_'):
            continue
        ex = n.get('extras', {})
        t = n.get('translation', [0, 0, 0])
        pieza = {
            'id': nombre[len('Pieza_'):],
            'nombre': ex.get('nm02_pieza', nombre),
            'texto': ex.get('nm02_descripcion', ''),
            'offset': [round(float(v), 4) for v in t],
        }
        for hijo in n.get('children', []):
            bajar(hijo, pieza)
    return tabla


def preparar(coche, salida, etiqueta):
    js, binario = leer_glb(os.path.join(ORIGEN, f'NM02_{coche}.glb'))
    jd, _ = leer_glb(os.path.join(ORIGEN, f'NM02_{coche}_despiece.glb'))
    tabla = tabla_despiece(jd)
    nodos = js['nodes']
    sin_pieza, usados = [], set()
    for n in nodos:
        nombre = n.get('name', '')
        es_hoja = nombre.startswith('Puerta_') and '__' not in nombre
        if 'mesh' not in n and not es_hoja:
            continue
        p = tabla.get(prefijo(nombre))
        if p is None:
            sin_pieza.append(nombre)
            continue
        usados.add(p['id'])
        extras = dict(n.get('extras') or {})
        familia = FAMILIA[p['id']]
        if p['id'].startswith(('15_', '16_')):
            # El taller y las prácticas de puertas buscan familias y nombres de hoja Puerta_S*_Hoja_*.
            familia = prefijo(nombre) if prefijo(nombre).startswith('Puerta_S') else familia
        extras.update({
            'familia_visual': familia,
            'pieza172': p['id'],
            'pieza_nombre314': p['nombre'],
            'pieza_texto314': p['texto'],
            'despiece172': p['offset'],
        })
        n['extras'] = extras
        if 'mesh' in n and '__' in nombre and not prefijo(nombre).startswith('Puerta_'):
            material = nombre.split('__', 1)[1]
            titulo = p['nombre']
            # El taller calcula la altura del piso con los nodos cuyo nombre contiene "piso":
            # los topes y asideros de las puertas no deben llevar esa palabra.
            if p['id'] == '05_piso_interior' and not any(k in material.lower() for k in ('piso', 'calcoman', 'señal')):
                titulo = 'Topes y asideros de puerta'
            n['name'] = f"{titulo} · {material}"
    if sin_pieza:
        sys.exit(f'{coche}: nodos sin pieza de despiece: {sin_pieza[:6]}')
    esperadas = {p['id'] for p in tabla.values()}
    if usados != esperadas:
        sys.exit(f'{coche}: piezas sin nodos: {sorted(esperadas - usados)}')
    asset = js.setdefault('asset', {})
    asset.setdefault('extras', {}).update({
        'revision314': True,
        'origen314': 'Modelo Blender NM-02 de este repositorio (scripts/build-nm02-linea2.py), coche ' + coche,
        'alcance314': 'Interpretación visual a partir de fotografías; cotas aproximadas, no es plano de fabricante. '
                      'No se modelan motores de tracción, captadores ni cofre de tracción.',
    })
    raiz = js['scenes'][0]['nodes'][0]
    nodos[raiz]['name'] = f'NM02_Linea2_{etiqueta}'
    crudo = escribir_glb(js, binario)
    destino = os.path.join(DESTINO, f'NM02_{salida}.glb.gz')
    with open(destino, 'wb') as f:
        f.write(gzip.compress(crudo, 9, mtime=0))
    print(f'{coche}: {len(usados)} piezas, {len(crudo)/1e6:.2f} MB sin comprimir, '
          f'{os.path.getsize(destino)/1e6:.2f} MB gz -> {os.path.relpath(destino, RAIZ)}')


if __name__ == '__main__':
    os.makedirs(DESTINO, exist_ok=True)
    preparar('Mc', 'cabina', 'Coche_con_cabina')
    preparar('M', 'intermedio', 'Coche_intermedio')
