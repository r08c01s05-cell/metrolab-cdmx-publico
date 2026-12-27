#!/usr/bin/env python3
"""NM-83A (Línea 3): coches con cabina e intermedio para el patio y el taller.

Parte de los GLB del NM-79 (misma familia Concarril, mismo ancho de 2.50 m y alto de 3.60 m según la ficha del STC)
y los ajusta con cuatro fotografías de referencia del NM-83A (unidades 461, 498 y 499 y una con pintura anterior).
No lee ni modifica el NM-79: escribe archivos nuevos.

Uso (desde MetroLab_CDMX):
    python3 scripts/build-nm83a-taller315.py

Entrada:  dist/models/NM79_cabina.glb.gz y NM79_intermedio.glb.gz
Salida:   dist/models/NM83A_cabina.glb.gz y NM83A_intermedio.glb.gz
Requiere numpy y Pillow. No necesita Blender.

Lo que cambia respecto al NM-79 (todo visible en las fotos):
  - Pintura naranja más roja y franja lateral verde lima; techo más oscuro.
  - Hojas de las puertas en gris, no en acero oscuro.
  - Se quitan los rótulos blancos del NM-79 (bandera, "NM79", textos laterales), los focos rojos y el destino
    "GARIBALDI", que es de la Línea 8. Se quitan también las cerraduras de testero de la Línea 8.
  - Frente: panel gris con cuatro focos redondos, rótulo "CDMX" y número de coche, destino "UNIVERSIDAD".
  - Puertas de cabina cerradas, con ventana angosta, y la franja verde que sube en curva por detrás de la puerta
    de cabina y se abre sobre ella.
  - Rótulo "CDMX" en el costado, junto a la cabina.
Lo que NO cambia (no hay fotografías): interior, bogies, motores, equipo bajo caja y techo equipado.
Las cotas del frente salen de las fotos y del modelo del NM-79; son aproximadas, no un plano de fabricante.
Ejes del modelo (marco de Blender): X = largo, frente de la cabina en -X; Y = ancho (+Y lado "wallPos"); Z = arriba.
En el GLB el eje vertical es Y y el ancho es -Z (conversión x, z, -y).
"""
import gzip
import io
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / 'dist' / 'models'
UNIDAD = '461'  # número de coche rotulado en el frente (serie A; la foto de la unidad 461 es de esa serie)

FONT_CANDIDATES = [
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
]


# ---------------------------------------------------------------------------------------------------------------
# GLB mínimo: lectura, edición de triángulos, mallas nuevas y compactación
# ---------------------------------------------------------------------------------------------------------------
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def local_matrix(node):
    """Matriz local de un nodo glTF (traslación, rotación en cuaternión y escala, o matriz explícita)."""
    if 'matrix' in node:
        return np.array(node['matrix'], dtype=float).reshape(4, 4).T
    x, y, z, w = node.get('rotation', [0, 0, 0, 1])
    rot = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4)
    m[:3, :3] = rot * np.array(node.get('scale', [1, 1, 1]), dtype=float)
    m[:3, 3] = node.get('translation', [0, 0, 0])
    return m


class GLB:
    def __init__(self, path):
        raw = Path(path).read_bytes()
        if str(path).endswith('.gz'):
            raw = gzip.decompress(raw)
        magic, _version, _length = struct.unpack('<4sII', raw[:12])
        assert magic == b'glTF'
        off, self.js, self.bin = 12, None, b''
        while off < len(raw):
            size, kind = struct.unpack('<II', raw[off:off + 8])
            chunk = raw[off + 8:off + 8 + size]
            off += 8 + size
            if kind == 0x4E4F534A:
                self.js = json.loads(chunk)
            elif kind == 0x004E4942:
                self.bin = bytearray(chunk)
        self.bin = bytearray(self.bin)
        self.nodes = self.js['nodes']
        self.root = next(i for i, n in enumerate(self.nodes) if 'Coche' in n.get('name', ''))
        assert 'translation' not in self.nodes[self.root] and 'rotation' not in self.nodes[self.root]

    # ---- lectura -----------------------------------------------------------------------------------------
    def read(self, accessor):
        a = self.js['accessors'][accessor]
        bv = self.js['bufferViews'][a['bufferView']]
        dt = np.dtype(CT[a['componentType']])
        n = NC[a['type']]
        base = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride') or dt.itemsize * n
        if stride == dt.itemsize * n:
            return np.frombuffer(bytes(self.bin), dtype=dt, count=a['count'] * n, offset=base).reshape(a['count'], n).copy()
        raw = np.frombuffer(bytes(self.bin), dtype=np.uint8, count=a['count'] * stride, offset=base).reshape(a['count'], stride)
        return np.frombuffer(raw[:, :dt.itemsize * n].tobytes(), dtype=dt).reshape(a['count'], n).copy()

    # ---- escritura ---------------------------------------------------------------------------------------
    def add_view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        view = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target:
            view['target'] = target
        self.bin += data
        self.js['bufferViews'].append(view)
        return len(self.js['bufferViews']) - 1

    def add_accessor(self, array, kind, target=None):
        array = np.ascontiguousarray(array)
        comp = {np.dtype(np.float32): 5126, np.dtype(np.uint32): 5125, np.dtype(np.uint16): 5123}[array.dtype]
        acc = {'bufferView': self.add_view(array.tobytes(), target), 'componentType': comp,
               'count': int(array.shape[0]), 'type': kind}
        if kind == 'VEC3' and comp == 5126:
            acc['min'] = [float(v) for v in array.min(axis=0)]
            acc['max'] = [float(v) for v in array.max(axis=0)]
        self.js['accessors'].append(acc)
        return len(self.js['accessors']) - 1

    def material(self, name):
        for i, m in enumerate(self.js['materials']):
            if m['name'] == name:
                return i
        raise KeyError(name)

    def new_material(self, definition):
        self.js['materials'].append(definition)
        return len(self.js['materials']) - 1

    def node_named(self, name):
        found = [i for i, n in enumerate(self.nodes) if n.get('name') == name and i != self.root]
        assert len(found) == 1, (name, found)
        return found[0]

    def remove_node(self, index):
        for n in self.nodes:
            if index in n.get('children', []):
                n['children'].remove(index)
        scene = self.js['scenes'][0]['nodes']
        if index in scene:
            scene.remove(index)
        self.nodes[index] = {'name': 'removido'}

    def remove_family(self, family):
        for i in list(self.js['scenes'][0]['nodes']):
            if self.nodes[i].get('extras', {}).get('familia_visual') == family:
                self.remove_node(i)

    def filter_triangles(self, node_index, drop):
        """Quita triángulos de una malla de un solo primitivo. drop(centros_mundo Nx3 en marco GLB) -> máscara."""
        node = self.nodes[node_index]
        matrix = local_matrix(node)
        mesh = self.js['meshes'][node['mesh']]
        assert len(mesh['primitives']) == 1
        prim = mesh['primitives'][0]
        pos = self.read(prim['attributes']['POSITION'])
        idx = self.read(prim['indices']).ravel() if 'indices' in prim else np.arange(len(pos))
        tri = idx.reshape(-1, 3)
        centers = (pos[tri].mean(axis=1) @ matrix[:3, :3].T) + matrix[:3, 3]
        keep = ~drop(centers)
        tri = tri[keep]
        used = np.unique(tri)
        remap = np.full(len(pos), -1, dtype=np.int64)
        remap[used] = np.arange(len(used))
        for name, acc in list(prim['attributes'].items()):
            data = self.read(acc)[used]
            prim['attributes'][name] = self.add_accessor(data.astype(self.read(acc).dtype), self.js['accessors'][acc]['type'], 34962)
        prim['indices'] = self.add_accessor(remap[tri].astype(np.uint32).ravel(), 'SCALAR', 34963)
        return int((~keep).sum())

    def add_mesh_node(self, name, family, parts, parent=None):
        """parts: lista de (material, P, N, UV, I) en el marco GLB y coordenadas absolutas."""
        prims = []
        for material, P, N, UV, I in parts:
            attrs = {'POSITION': self.add_accessor(P.astype(np.float32), 'VEC3', 34962),
                     'NORMAL': self.add_accessor(N.astype(np.float32), 'VEC3', 34962)}
            if UV is not None:
                attrs['TEXCOORD_0'] = self.add_accessor(UV.astype(np.float32), 'VEC2', 34962)
            prims.append({'attributes': attrs, 'indices': self.add_accessor(I.astype(np.uint32).ravel(), 'SCALAR', 34963),
                          'material': material})
        self.js['meshes'].append({'name': name, 'primitives': prims})
        self.nodes.append({'name': name, 'mesh': len(self.js['meshes']) - 1, 'extras': {'familia_visual': family}})
        index = len(self.nodes) - 1
        self.nodes[self.root if parent is None else parent].setdefault('children', []).append(index)
        return index

    def add_texture(self, png_bytes, name):
        view = self.add_view(png_bytes)
        self.js.setdefault('images', []).append({'name': name, 'mimeType': 'image/png', 'bufferView': view})
        self.js.setdefault('samplers', []).append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071})
        self.js.setdefault('textures', []).append({'source': len(self.js['images']) - 1, 'sampler': len(self.js['samplers']) - 1})
        return len(self.js['textures']) - 1

    # ---- compactar y guardar -----------------------------------------------------------------------------
    def compact(self):
        js = self.js
        reachable, stack = set(), list(js['scenes'][0]['nodes'])
        while stack:
            i = stack.pop()
            if i in reachable:
                continue
            reachable.add(i)
            stack += self.nodes[i].get('children', [])
        mesh_map, accessor_map, view_map = {}, {}, {}
        for i in sorted(reachable):
            if 'mesh' in self.nodes[i]:
                mesh_map.setdefault(self.nodes[i]['mesh'], len(mesh_map))
        old_meshes = js['meshes']
        new_meshes = [None] * len(mesh_map)
        for old, new in mesh_map.items():
            new_meshes[new] = old_meshes[old]
        for mesh in new_meshes:
            for prim in mesh['primitives']:
                for key in list(prim['attributes']):
                    prim['attributes'][key] = accessor_map.setdefault(prim['attributes'][key], len(accessor_map))
                if 'indices' in prim:
                    prim['indices'] = accessor_map.setdefault(prim['indices'], len(accessor_map))
        old_accessors = js['accessors']
        new_accessors = [None] * len(accessor_map)
        for old, new in accessor_map.items():
            new_accessors[new] = old_accessors[old]
        for acc in new_accessors:
            acc['bufferView'] = view_map.setdefault(acc['bufferView'], len(view_map))
        for image in js.get('images', []):
            image['bufferView'] = view_map.setdefault(image['bufferView'], len(view_map))
        old_views = js['bufferViews']
        new_views = [None] * len(view_map)
        out = bytearray()
        for old, new in view_map.items():
            while len(out) % 4:
                out.append(0)
            view = dict(old_views[old])
            data = bytes(self.bin[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']])
            view['byteOffset'] = len(out)
            out += data
            new_views[new] = view
        for i in range(len(self.nodes)):
            if 'mesh' in self.nodes[i]:
                if i in reachable:
                    self.nodes[i]['mesh'] = mesh_map[self.nodes[i]['mesh']]
                else:
                    del self.nodes[i]['mesh']
        js['meshes'], js['accessors'], js['bufferViews'] = new_meshes, new_accessors, new_views
        js['buffers'] = [{'byteLength': len(out)}]
        self.bin = out

    def save(self, path):
        self.compact()
        js = json.dumps(self.js, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        js += b' ' * (-len(js) % 4)
        binary = bytes(self.bin) + b'\0' * (-len(self.bin) % 4)
        total = 12 + 8 + len(js) + 8 + len(binary)
        blob = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js
        blob += struct.pack('<II', len(binary), 0x004E4942) + binary
        Path(path).write_bytes(gzip.compress(blob, 9, mtime=0))
        return total


# ---------------------------------------------------------------------------------------------------------------
# Geometría en el marco de Blender (X largo, Y ancho, Z arriba); se convierte al marco GLB al guardar
# ---------------------------------------------------------------------------------------------------------------
def to_gl(v):
    v = np.asarray(v, dtype=np.float64)
    return np.stack([v[..., 0], v[..., 2], -v[..., 1]], axis=-1)


def box(x0, x1, y0, y1, z0, z1):
    xs, ys, zs = (x0, x1), (y0, y1), (z0, z1)
    P, N, I = [], [], []
    faces = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
             ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
             ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]
    for normal, corners in faces:
        base = len(P)
        for cx, cy, cz in corners:
            P.append((xs[cx], ys[cy], zs[cz]))
            N.append(normal)
        I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    return np.array(P), np.array(N, dtype=float), np.array(I)


def cylinder_x(cx, cy, cz, radius, x_from, x_to, segments=28):
    """Cilindro con eje X entre x_from y x_to, tapas incluidas."""
    ang = np.linspace(0, 2 * math.pi, segments, endpoint=False)
    ring = np.stack([np.cos(ang), np.sin(ang)], axis=1) * radius
    P, N, I = [], [], []
    for s in range(segments):
        a, b = s, (s + 1) % segments
        base = len(P)
        for (px, pz), x in ((ring[a], x_from), (ring[a], x_to), (ring[b], x_to), (ring[b], x_from)):
            P.append((x, cy + px, cz + pz))
        n0 = (0, math.cos(ang[a]), math.sin(ang[a]))
        n1 = (0, math.cos(ang[b]), math.sin(ang[b]))
        N += [n0, n0, n1, n1]
        I += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    for x, direction in ((x_from, -1), (x_to, 1)):
        base = len(P)
        P.append((x, cy, cz))
        N.append((direction, 0, 0))
        for s in range(segments):
            P.append((x, cy + ring[s][0], cz + ring[s][1]))
            N.append((direction, 0, 0))
        for s in range(segments):
            a, b = base + 1 + s, base + 1 + (s + 1) % segments
            I.append((base, a, b) if direction > 0 else (base, b, a))
    return np.array(P), np.array(N, dtype=float), np.array(I)


def merge(parts):
    P, N, I, offset = [], [], [], 0
    for p, n, i in parts:
        P.append(p)
        N.append(n)
        I.append(i + offset)
        offset += len(p)
    return np.concatenate(P), np.concatenate(N), np.concatenate(I)


def face_normals_outward(P, I, normal):
    """Orienta los triángulos de modo que su normal geométrica mire hacia `normal`."""
    I = I.copy()
    for k, (a, b, c) in enumerate(I):
        if np.dot(np.cross(P[b] - P[a], P[c] - P[a]), normal) < 0:
            I[k] = (a, c, b)
    return I


def catmull(points, per_segment=14):
    pts = np.asarray(points, dtype=float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for t in np.linspace(0, 1, per_segment, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(ext[-2])
    return np.array(out)


def ribbon(path_xzw, y, side):
    """Cinta plana sobre el plano y=constante. path_xzw: (x, z, semiancho). Mira hacia +Y si side>0, -Y si side<0."""
    pts = catmull(path_xzw)
    xz, hw = pts[:, :2], np.maximum(pts[:, 2], 0.0015)
    tangent = np.gradient(xz, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    normal2 = np.stack([-tangent[:, 1], tangent[:, 0]], axis=1)
    left, right = xz + normal2 * hw[:, None], xz - normal2 * hw[:, None]
    P = np.zeros((2 * len(xz), 3))
    P[0::2, 0], P[0::2, 2], P[1::2, 0], P[1::2, 2] = left[:, 0], left[:, 1], right[:, 0], right[:, 1]
    P[:, 1] = y
    P[:, 2] = np.clip(P[:, 2], 1.205, 3.30)
    I = []
    for k in range(len(xz) - 1):
        a, b, c, d = 2 * k, 2 * k + 1, 2 * k + 2, 2 * k + 3
        I += [(a, b, c), (b, d, c)]
    I = face_normals_outward(P, np.array(I), np.array([0, side, 0]))
    N = np.tile([0, side, 0], (len(P), 1)).astype(float)
    return P, N, I


def decal(x_or_y, a0, a1, z0, z1, plane, facing):
    """Rectángulo con UV. plane='x': plano x=constante, ancho en Y de a0 a a1. plane='y': plano y=constante, ancho en X."""
    if plane == 'x':
        P = np.array([(x_or_y, a0, z0), (x_or_y, a1, z0), (x_or_y, a1, z1), (x_or_y, a0, z1)], dtype=float)
        n = np.array([facing, 0, 0], dtype=float)
    else:
        P = np.array([(a0, x_or_y, z0), (a1, x_or_y, z0), (a1, x_or_y, z1), (a0, x_or_y, z1)], dtype=float)
        n = np.array([0, facing, 0], dtype=float)
    return P, np.tile(n, (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]), n


# ---------------------------------------------------------------------------------------------------------------
# Rótulos como textura (el taller no carga fuentes)
# ---------------------------------------------------------------------------------------------------------------
def font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def text_png(text, color, width_px, height_px, size_px, background=None, letter_spacing=0.0):
    image = Image.new('RGBA', (width_px, height_px), background or (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    f = font(size_px)
    widths = [draw.textlength(ch, font=f) for ch in text]
    total = sum(widths) + letter_spacing * size_px * (len(text) - 1)
    x = (width_px - total) / 2
    bbox = draw.textbbox((0, 0), 'H', font=f)
    y = (height_px - (bbox[3] - bbox[1])) / 2 - bbox[1]
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=color)
        x += w + letter_spacing * size_px
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    return buffer.getvalue()


# ---------------------------------------------------------------------------------------------------------------
# Edición común a los dos coches
# ---------------------------------------------------------------------------------------------------------------
BODY = [0.84, 0.085, 0.014, 1]     # naranja de las fotos (más rojo que el del NM-79)
LIME = [0.50, 0.70, 0.05, 1]       # franja verde lima
ROOF = [0.50, 0.105, 0.04, 1]      # techo más oscuro y mate
DOOR = [0.60, 0.62, 0.63, 1]       # hoja de puerta gris


def retint(glb):
    m = glb.js['materials']
    m[glb.material('Pintura naranja exterior')]['pbrMetallicRoughness']['baseColorFactor'] = BODY
    m[glb.material('Franja verde limón')]['pbrMetallicRoughness']['baseColorFactor'] = LIME
    verde = m[glb.material('Verde Línea 8')]
    verde['name'] = 'Verde interior lima NM83A'
    verde['pbrMetallicRoughness']['baseColorFactor'] = [0.40, 0.56, 0.07, 1]
    door = glb.new_material({'name': 'Hoja de puerta gris NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': DOOR, 'metallicFactor': 0.05, 'roughnessFactor': 0.5}})
    roof = glb.new_material({'name': 'Techo rojizo NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': ROOF, 'metallicFactor': 0.05, 'roughnessFactor': 0.6}})
    steel_door = glb.material('Acero inoxidable cepillado PBR41')
    for node in glb.nodes:
        name = node.get('name', '')
        if 'mesh' not in node:
            continue
        for prim in glb.js['meshes'][node['mesh']]['primitives']:
            if name.startswith('Puerta_S') and prim.get('material') == steel_door:
                prim['material'] = door
            if name.startswith('roof__Pintura naranja'):
                prim['material'] = roof


def clean_l8(glb):
    glb.remove_node(glb.node_named('exterior__Bandera blanco'))
    glb.remove_family('lock92')


def build_intermediate(src, dst):
    glb = GLB(src)
    clean_l8(glb)
    retint(glb)
    return glb.save(dst)


# ---------------------------------------------------------------------------------------------------------------
# Coche con cabina
# ---------------------------------------------------------------------------------------------------------------
def build_cab(src, dst):
    glb = GLB(src)
    clean_l8(glb)
    for name in ('exterior__Luz roja / pulsador', 'exterior__Luz blanca cálida', 'exterior__Franja verde limón'):
        glb.remove_node(glb.node_named(name))

    # Bandera del NM-79: caja de 0.48 x 0.28 m en el frente, a la izquierda del parabrisas (marco Blender: y 0.56..1.04, z 2.80..3.08).
    def bandera(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] < -8.40) & (blender[:, 1] > 0.52) & (blender[:, 1] < 1.08) & (blender[:, 2] > 2.76) & (blender[:, 2] < 3.12))
    for node in list(glb.nodes[glb.root]['children']):
        name = glb.nodes[node].get('name', '')
        if name.startswith('exterior__') and 'mesh' in glb.nodes[node]:
            glb.filter_triangles(node, bandera)

    # Ventanilla de la puerta de cabina del NM-79 (marco de goma y vidrio): la reemplaza la puerta cerrada de abajo.
    def ventanilla_vieja(centers):
        blender = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        return ((blender[:, 0] > -7.80) & (blender[:, 0] < -7.05) & (np.abs(blender[:, 1]) > 1.15) & (blender[:, 2] > 2.30) & (blender[:, 2] < 3.20))
    for name in ('exterior__Goma y juntas', 'exterior__Cristal azul gris transparente'):
        glb.filter_triangles(glb.node_named(name), ventanilla_vieja)

    # La franja lateral termina en el borde trasero de la puerta de cabina (x = -7.10); desde ahí la cierra la curva.
    for side in ('wallPos', 'wallNeg'):
        glb.filter_triangles(glb.node_named(f'{side}__Franja verde limón'), lambda c: c[:, 0] < -7.095)

    retint(glb)
    paint = glb.material('Pintura naranja exterior')
    lime = glb.material('Franja verde limón')
    glass = glb.material('Cristal azul gris transparente')
    trim = glb.new_material({'name': 'Marco gris de cabina NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.20, 0.22, 0.23, 1], 'metallicFactor': 0.4, 'roughnessFactor': 0.45}})
    panel = glb.new_material({'name': 'Panel de focos gris NM83A', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.52, 0.55, 0.57, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.42}})
    lens = glb.new_material({'name': 'Lente de foco NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.80, 0.83, 0.84, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.18}})
    ring = glb.new_material({'name': 'Aro de foco NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.10, 0.11, 0.12, 1], 'metallicFactor': 0.2, 'roughnessFactor': 0.5}})

    # --- Frente ---------------------------------------------------------------------------------------------
    # Panel gris de focos delante de la tira de acero del NM-79 (tapa los alojamientos de sus cinco focos).
    p, n, i = box(-8.548, -8.498, -1.13, 0.66, 1.78, 2.00)
    parts = [(panel, to_gl(p), to_gl(n), None, i)]
    lamp_y = [-0.94, -0.47, 0.0, 0.47]
    lens_parts, ring_parts = [], []
    for y in lamp_y:
        lens_parts.append(cylinder_x(-8.548, y, 1.89, 0.047, -8.564, -8.548))
        ring_parts.append(cylinder_x(-8.548, y, 1.89, 0.066, -8.556, -8.548))
    lp, ln, li = merge(lens_parts)
    rp, rn, ri = merge(ring_parts)
    parts += [(ring, to_gl(rp), to_gl(rn), None, ri), (lens, to_gl(lp), to_gl(ln), None, li)]
    glb.add_mesh_node('exterior__Panel de focos NM83A', 'exterior', parts)

    def textured(png, name, emissive=False):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'alphaMode': 'BLEND', 'doubleSided': False,
                      'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.5}}
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': 1.6}}
        return glb.new_material(definition)

    def decal_part(material, plane, level, a0, a1, z0, z1, facing, flip_u=False):
        P, N, I, n = decal(level, a0, a1, z0, z1, plane, facing)
        I = face_normals_outward(P, I, n)
        u = np.array([0, 1, 1, 0], dtype=float)
        if flip_u:
            u = 1 - u
        UV = np.stack([u, np.array([1, 1, 0, 0], dtype=float)], axis=1)
        return (material, to_gl(P), to_gl(N), UV, I)

    # Rótulos del frente: "CDMX" y número de coche, en blanco, a la izquierda de la fascia vista de frente (+Y).
    white = (246, 246, 240, 255)
    cdmx_front = textured(text_png('CDMX', white, 1024, 256, 190, letter_spacing=0.06), 'Rotulo CDMX frente NM83A')
    number_front = textured(text_png(UNIDAD, white, 512, 256, 190, letter_spacing=0.04), 'Rotulo numero frente NM83A')
    glb.add_mesh_node('exterior__Rotulos del frente NM83A', 'exterior', [
        decal_part(cdmx_front, 'x', -8.503, 0.28, 1.04, 1.36, 1.56, -1, flip_u=True),
        decal_part(number_front, 'x', -8.503, -0.30, 0.10, 1.36, 1.56, -1, flip_u=True)])

    # Destino de la Línea 3 en la pantalla del frente (el NM-79 traía "GARIBALDI", de la Línea 8).
    sign = textured(text_png('UNIVERSIDAD', (205, 232, 90, 255), 1536, 160, 130, letter_spacing=0.07), 'Destino Universidad NM83A', emissive=True)
    screen = glb.new_material({'name': 'Pantalla de destino NM83A', 'doubleSided': True,
                               'pbrMetallicRoughness': {'baseColorFactor': [0.012, 0.014, 0.014, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.35}})
    sp, sn, si = box(-8.4515, -8.446, -0.79, 0.33, 3.05, 3.28)
    glb.add_mesh_node('exterior__Destino Universidad NM83A', 'exterior', [(screen, to_gl(sp), to_gl(sn), None, si),
                      decal_part(sign, 'x', -8.4535, -0.74, 0.28, 3.115, 3.215, -1, flip_u=True)])

    # --- Costados: puerta de cabina cerrada, franja curva y rótulo (ambos lados) -------------------------------
    cdmx_side = textured(text_png('CDMX', white, 768, 192, 150, letter_spacing=0.06), 'Rotulo CDMX costado NM83A')
    door_x0, door_x1, door_z0, door_z1 = -7.77, -7.10, 1.20, 3.14
    win_x0, win_x1, win_z0, win_z1 = -7.58, -7.29, 1.98, 3.04
    swoosh = [(-6.90, 1.43, 0.225), (-7.10, 1.43, 0.225), (-7.20, 1.62, 0.12), (-7.235, 1.98, 0.045), (-7.215, 2.45, 0.022),
              (-7.20, 2.88, 0.025), (-7.28, 3.05, 0.07), (-7.45, 3.15, 0.125), (-7.64, 3.19, 0.15), (-7.76, 3.18, 0.14)]
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        y_in, y_out, y_trim, y_glass, y_deco = side * 1.205, side * 1.258, side * 1.266, side * 1.235, side * 1.2635
        lo, hi = sorted((y_in, y_out))
        door_parts = [box(door_x0, win_x0, lo, hi, door_z0, door_z1), box(win_x1, door_x1, lo, hi, door_z0, door_z1),
                      box(win_x0, win_x1, lo, hi, door_z0, win_z0), box(win_x0, win_x1, lo, hi, win_z1, door_z1)]
        pp, pn, pi = merge(door_parts)
        tlo, thi = sorted((y_out, y_trim))
        frame_parts = [box(win_x0 - 0.022, win_x0, tlo, thi, win_z0 - 0.022, win_z1 + 0.022), box(win_x1, win_x1 + 0.022, tlo, thi, win_z0 - 0.022, win_z1 + 0.022),
                       box(win_x0, win_x1, tlo, thi, win_z0 - 0.022, win_z0), box(win_x0, win_x1, tlo, thi, win_z1, win_z1 + 0.022)]
        fp, fn, fi = merge(frame_parts)
        gp, gn, gi, g_normal = decal(y_glass, win_x0, win_x1, win_z0, win_z1, 'y', side)
        sp, sn, si = ribbon(swoosh, y_deco, side)
        nose = box(-8.50, door_x0, lo, hi, 1.20, 1.66)  # tapa el panel interior que dejó al descubierto la franja quitada
        npp, npn, npi = merge([nose, box(-8.50, -8.20, lo, hi, 1.66, 3.30)])  # cierra el hueco entre el costado y el frente
        parts = [(paint, to_gl(np.concatenate([pp, npp])), to_gl(np.concatenate([pn, npn])), None, np.concatenate([pi, npi + len(pp)])), (trim, to_gl(fp), to_gl(fn), None, fi),
                 (glass, to_gl(gp), to_gl(gn), None, face_normals_outward(gp, gi, g_normal)), (lime, to_gl(sp), to_gl(sn), None, si)]
        label = decal_part(cdmx_side, 'y', y_deco, -7.0, -6.62, 3.0, 3.1, side, flip_u=(side > 0))
        parts.append(label)
        glb.add_mesh_node(f'{family}__Puerta de cabina y franja NM83A', family, parts)
    return glb.save(dst)


def main():
    MODELS.mkdir(exist_ok=True)
    a = build_cab(MODELS / 'NM79_cabina.glb.gz', MODELS / 'NM83A_cabina.glb.gz')
    b = build_intermediate(MODELS / 'NM79_intermedio.glb.gz', MODELS / 'NM83A_intermedio.glb.gz')
    for name in ('NM83A_cabina', 'NM83A_intermedio'):
        print(name, round((MODELS / f'{name}.glb.gz').stat().st_size / 1e6, 2), 'MB comprimido')
    print('GLB sin comprimir:', a, b)


if __name__ == '__main__':
    sys.exit(main())
