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
  - Pintura naranja más roja y franja lateral verde lima; el techo va del mismo naranja que el cuerpo.
  - Hojas de las puertas en gris claro con ventana angosta, no en acero oscuro con ventana ancha.
  - Ventanas laterales de 1.02 x 1.06 m con esquinas pequeñas, marco claro y vidrio oscuro (el NM-79 las trae de 2.0 m con marco negro).
  - Se quitan los rótulos blancos del NM-79 (bandera, "NM79", textos laterales), los focos rojos y el destino
    "GARIBALDI", que es de la Línea 8. Se quitan también las cerraduras de testero de la Línea 8.
  - Frente: marco plateado y vidrio oscuro en el parabrisas, panel gris con cuatro focos redondos, emblema, "CDMX" y número de
    coche, destino "UNIVERSIDAD", y sin el travesaño ni el enganche que el NM-79 saca al frente.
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
import re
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

    def take_triangles(self, node_index, pick):
        """Saca de una malla de un solo primitivo los triángulos que cumplen pick(centros) y los devuelve (P, N, I) en el marco GLB."""
        node = self.nodes[node_index]
        matrix = local_matrix(node)
        prim = self.js['meshes'][node['mesh']]['primitives'][0]
        pos = self.read(prim['attributes']['POSITION'])
        nrm = self.read(prim['attributes']['NORMAL'])
        tri = self.read(prim['indices']).ravel().reshape(-1, 3)
        centers = (pos[tri].mean(axis=1) @ matrix[:3, :3].T) + matrix[:3, 3]
        chosen = tri[pick(centers)].ravel()
        P = (pos[chosen] @ matrix[:3, :3].T) + matrix[:3, 3]
        N = nrm[chosen] @ matrix[:3, :3].T
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        self.filter_triangles(node_index, pick)
        return P, N, np.arange(len(P)).reshape(-1, 3)

    def world_matrix(self, index):
        parent = {c: i for i, n in enumerate(self.nodes) for c in n.get('children', [])}
        m = local_matrix(self.nodes[index])
        while index in parent:
            index = parent[index]
            m = local_matrix(self.nodes[index]) @ m
        return m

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


def flat_polys(polys, y, side):
    """Polígonos planos (listas de (x, z) convexas o abanicos) en el plano y = constante, mirando hacia `side`."""
    P, I = [], []
    for poly in polys:
        base = len(P)
        P += [(x, y, z) for x, z in poly]
        I += [(base, base + k, base + k + 1) for k in range(1, len(poly) - 1)]
    P, I = np.array(P, dtype=float), np.array(I)
    n = np.array([0, side, 0], dtype=float)
    return P, np.tile(n, (len(P), 1)), face_normals_outward(P, I, n)


def rounded_loop(cx, cz, w, h, r, per_corner=7):
    """Contorno de un rectángulo redondeado (sentido antihorario en x,z)."""
    pts = []
    for (ax, az, a0) in ((cx + w / 2 - r, cz + h / 2 - r, 0), (cx - w / 2 + r, cz + h / 2 - r, 90),
                         (cx - w / 2 + r, cz - h / 2 + r, 180), (cx + w / 2 - r, cz - h / 2 + r, 270)):
        for k in range(per_corner + 1):
            a = math.radians(a0 + 90 * k / per_corner)
            pts.append((ax + r * math.cos(a), az + r * math.sin(a)))
    return pts


def strip(loop_a, ya, loop_b, yb, hint):
    """Banda entre dos contornos con el mismo número de puntos y distinta profundidad (y). Normales planas por tramo,
    orientadas hacia hint(centro del tramo). Sirve para el marco y el rebaje de las ventanas."""
    P, N, I = [], [], []
    for k in range(len(loop_a)):
        k2 = (k + 1) % len(loop_a)
        q = np.array([(loop_a[k][0], ya, loop_a[k][1]), (loop_a[k2][0], ya, loop_a[k2][1]),
                      (loop_b[k2][0], yb, loop_b[k2][1]), (loop_b[k][0], yb, loop_b[k][1])], dtype=float)
        n = np.cross(q[1] - q[0], q[3] - q[0])
        if np.linalg.norm(n) < 1e-12:
            continue
        n /= np.linalg.norm(n)
        if np.dot(n, hint(q.mean(axis=0))) < 0:
            n = -n
        base = len(P)
        P += list(q)
        N += [n] * 4
        for tri in ((0, 1, 2), (0, 2, 3)):
            a, b, c = (base + t for t in tri)
            P_ = [P[a], P[b], P[c]]
            I.append((a, b, c) if np.dot(np.cross(P_[1] - P_[0], P_[2] - P_[0]), n) >= 0 else (a, c, b))
    return np.array(P), np.array(N), np.array(I)


def const_uv(P):
    """Un solo texel: la textura de 1 x 1 sólo marca el material como "de autor" para que el visor respete su metal y rugosidad."""
    return np.full((len(P), 2), 0.5)


def satin(glb, name, color, metal, rough):
    """Metal satinado propio. Lleva una textura blanca de un texel porque el visor reclasifica por nombre los materiales sin
    mapa (ver material-realism110.js) y los lleva a acero oscuro o a plástico mate; con mapa respeta lo definido aquí."""
    if not hasattr(glb, 'satin_cache'):
        glb.satin_cache = {}
    if name in glb.satin_cache:
        return glb.satin_cache[name]
    if not hasattr(glb, 'satin_tex'):
        buf = io.BytesIO()
        Image.new('RGB', (4, 4), (255, 255, 255)).save(buf, 'PNG')
        glb.satin_tex = glb.add_texture(buf.getvalue(), 'Satinado NM83A')
    glb.satin_cache[name] = glb.new_material({'name': name, 'doubleSided': True, 'pbrMetallicRoughness': {
        'baseColorFactor': color, 'baseColorTexture': {'index': glb.satin_tex}, 'metallicFactor': metal, 'roughnessFactor': rough}})
    return glb.satin_cache[name]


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


def emblem_png(size):
    """Emblema azul y blanco aproximado del rótulo CDMX de las fotos (disco azul, aro blanco y un símbolo simple)."""
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    m = size * 0.04
    draw.ellipse((m, m, size - m, size - m), fill=(255, 255, 255, 255))
    draw.ellipse((m * 2.6, m * 2.6, size - m * 2.6, size - m * 2.6), fill=(24, 82, 156, 255))
    cx = cy = size / 2
    r = size * 0.27
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=int(size * 0.045))
    draw.line((cx - r, cy, cx + r, cy), fill=(255, 255, 255, 255), width=int(size * 0.04))
    draw.arc((cx - r * 0.5, cy - r, cx + r * 0.5, cy + r), 90, 270, fill=(255, 255, 255, 255), width=int(size * 0.035))
    draw.arc((cx - r * 0.5, cy - r, cx + r * 0.5, cy + r), 270, 450, fill=(255, 255, 255, 255), width=int(size * 0.035))
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    return buffer.getvalue()


# ---------------------------------------------------------------------------------------------------------------
# Edición común a los dos coches
# ---------------------------------------------------------------------------------------------------------------
# Ojo con los nombres de material: dist/material-realism110.js clasifica por nombre y, si no reconoce el del material, por el
# nombre de la malla ('...Acero inoxidable...' lo vuelve acero de 0.88 de metal). 'Pintura ...' lo clasifica como pintura.
BODY = [0.97, 0.14, 0.025, 1]    # naranja bermellón de las fotos (el visor lo oscurece, por eso va alto)
LIME = [0.50, 0.70, 0.05, 1]       # franja verde lima
DOOR = [0.74, 0.76, 0.77, 1]       # hoja de puerta de aluminio satinado
DOOR_JOINT = [0.30, 0.31, 0.32, 1]  # nervaduras y juntas de la hoja, gris oscuro y no negro
TRIM = [0.84, 0.86, 0.88, 1]       # marcos de aluminio satinado de ventanas y parabrisas


def retint(glb):
    m = glb.js['materials']
    m[glb.material('Pintura naranja exterior')]['pbrMetallicRoughness']['baseColorFactor'] = BODY
    m[glb.material('Franja verde limón')]['pbrMetallicRoughness']['baseColorFactor'] = LIME
    # El costado queda en penumbra en el taller y la pintura se ve marrón; un realce emisivo muy bajo la deja en bermellón.
    m[glb.material('Pintura naranja exterior')]['emissiveFactor'] = [0.10, 0.014, 0.003]
    m[glb.material('Franja verde limón')]['emissiveFactor'] = [0.05, 0.07, 0.006]
    verde = m[glb.material('Verde Línea 8')]
    verde['name'] = 'Verde interior lima NM83A'
    verde['pbrMetallicRoughness']['baseColorFactor'] = [0.40, 0.56, 0.07, 1]
    door = glb.new_material({'name': 'Pintura gris de puerta NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': DOOR, 'metallicFactor': 0.05, 'roughnessFactor': 0.5}})
    joint = glb.new_material({'name': 'Junta de puerta gris NM83A', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': DOOR_JOINT, 'metallicFactor': 0.05, 'roughnessFactor': 0.7}})
    steel_door = glb.material('Acero inoxidable cepillado PBR41')
    rubber = glb.material('Goma y juntas')
    glass_old = glb.material('Cristal azul gris transparente')
    glass_door = glb.new_material({'name': 'Tinte oscuro de puerta NM83A', 'alphaMode': 'BLEND', 'doubleSided': True,
                                   'pbrMetallicRoughness': {'baseColorFactor': [0.030, 0.038, 0.044, 0.58], 'metallicFactor': 0.2, 'roughnessFactor': 0.1}})
    for node in glb.nodes:
        name = node.get('name', '')
        if 'mesh' not in node:
            continue
        for prim in glb.js['meshes'][node['mesh']]['primitives']:
            if name.startswith('Puerta_S') and prim.get('material') == steel_door:
                prim['material'] = door
            if name.startswith('Puerta_S') and prim.get('material') == rubber:
                prim['material'] = joint
            if name.startswith('Puerta_S') and prim.get('material') == glass_old:
                prim['material'] = glass_door
                # El visor clasifica también por el nombre de la malla: con "Cristal" lo vuelve vidrio claro (opacidad 0.18).
                node['name'] = name.replace('Cristal azul gris transparente', 'Tinte oscuro de puerta NM83A')
                glb.js['meshes'][node['mesh']]['name'] = node['name']


def smooth_normals(P, I, angle_deg=40.0):
    """Normales suavizadas entre caras que forman menos de angle_deg; los cantos vivos (tapas del techo) se respetan."""
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = fn / np.maximum(area, 1e-12)
    keys = {}
    for t, face in enumerate(I):
        for v in face:
            keys.setdefault(tuple(np.round(P[v], 4)), []).append(t)
    cos_max = math.cos(math.radians(angle_deg))
    N = np.zeros_like(P)
    for t, face in enumerate(I):
        for v in face:
            acc = np.zeros(3)
            for u in keys[tuple(np.round(P[v], 4))]:
                if np.dot(fn[u], fn[t]) >= cos_max:
                    acc += fn[u] * area[u]
            N[v] = acc / max(np.linalg.norm(acc), 1e-12)
    return N


def polish_roof(glb):
    """El techo del NM-79 es una cáscara de pocas facetas con normales planas: en el visor se ve a bandas oscuras y claras,
    como sin pintar. Se reconstruye con normales suavizadas y con el mismo naranja del cuerpo (foto de la unidad 498)."""
    node = glb.node_named('roof__Pintura naranja exterior')
    matrix = local_matrix(glb.nodes[node])
    prim = glb.js['meshes'][glb.nodes[node]['mesh']]['primitives'][0]
    pos = glb.read(prim['attributes']['POSITION'])
    P = pos @ matrix[:3, :3].T + matrix[:3, 3]
    I = glb.read(prim['indices']).ravel().reshape(-1, 3).astype(np.int64)
    glb.remove_node(node)
    P, I = P[I.ravel()], np.arange(len(I) * 3).reshape(-1, 3)  # sin vértices compartidos: cada cara conserva su propia normal
    centers = P[I].mean(axis=1)
    for k, (a, b, c) in enumerate(I):  # orientar hacia afuera del eje del coche (marco GLB: y arriba)
        n = np.cross(P[b] - P[a], P[c] - P[a])
        if np.dot(n, centers[k] - np.array([0.0, 2.4, 0.0])) < 0:
            I[k] = (a, c, b)
    N = smooth_normals(P, I)
    roof = glb.material('Pintura naranja exterior')
    glb.add_mesh_node('roof__Pintura naranja del techo NM83A', 'roof', [(roof, P, N, None, I)])


def clean_l8(glb):
    glb.remove_node(glb.node_named('exterior__Bandera blanco'))
    glb.remove_family('lock92')


WIN_W, WIN_H, WIN_Z0, WIN_R, WIN_T = 1.02, 1.06, 2.09, 0.075, 0.034   # ventana de las fotos: casi cuadrada, esquinas pequeñas


def rebuild_windows(glb):
    """Cambia las ventanas laterales del NM-79 (2.0 m de ancho, marco negro y barra) por las de las fotos: casi cuadradas,
    esquinas pequeñas, marco de aluminio satinado con rebaje y vidrio oscuro tintado. El hueco viejo de la pintura se rellena
    con paneles naranjas."""
    paint = glb.material('Pintura naranja exterior')
    frame = satin(glb, 'Moldura lustrosa de ventana NM83A', [0.92, 0.93, 0.95, 1], 0.28, 0.20)
    tint = glb.new_material({'name': 'Tinte oscuro de ventana NM83A', 'alphaMode': 'BLEND', 'doubleSided': False,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.030, 0.038, 0.044, 0.74], 'metallicFactor': 0.25, 'roughnessFactor': 0.09}})
    for side, family in ((1, 'wallPos'), (-1, 'wallNeg')):
        gnode = glb.node_named(f'{family}__Cristal azul gris transparente')
        node = glb.nodes[gnode]
        matrix = glb.world_matrix(gnode)
        pos = glb.read(glb.js['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION'])
        idx = glb.read(glb.js['meshes'][node['mesh']]['primitives'][0]['indices']).ravel().reshape(-1, 3)
        xs = (pos @ matrix[:3, :3].T + matrix[:3, 3])[:, 0][idx]
        lo, hi = xs.min(axis=1), xs.max(axis=1)
        ranges, cur = [], None
        for k in np.argsort(lo):
            if cur and lo[k] <= cur[1] + 0.05:
                cur[1] = max(cur[1], hi[k])
            else:
                if cur:
                    ranges.append(cur)
                cur = [float(lo[k]), float(hi[k])]
        ranges.append(cur)
        for name in ('Cristal azul gris transparente', 'Goma y juntas', 'Acero inoxidable cepillado'):
            glb.remove_node(glb.node_named(f'{family}__{name}'))
        y_fill, y_ring, y_glass = side * 1.2575, side * 1.2635, side * 1.232
        fill, glass_p, ring_parts, reveal_parts = [], [], [], []
        z0, z1 = WIN_Z0, WIN_Z0 + WIN_H
        for a, b in ranges:
            c, half = (a + b) / 2, (b - a) / 2 + 0.04
            x0, x1 = c - WIN_W / 2, c + WIN_W / 2
            hz0, hz1 = 2.05, 3.22
            polys = [[(c - half, hz0), (x0, hz0), (x0, hz1), (c - half, hz1)], [(x1, hz0), (c + half, hz0), (c + half, hz1), (x1, hz1)],
                     [(x0, z1), (x1, z1), (x1, hz1), (x0, hz1)], [(x0, hz0), (x1, hz0), (x1, z0), (x0, z0)]]
            for bx, bz, ax, az, a0 in ((x1, z1, x1 - WIN_R, z1 - WIN_R, 0), (x0, z1, x0 + WIN_R, z1 - WIN_R, 90),
                                       (x0, z0, x0 + WIN_R, z0 + WIN_R, 180), (x1, z0, x1 - WIN_R, z0 + WIN_R, 270)):
                arc = [(ax + WIN_R * math.cos(math.radians(a0 + 90 * k / 7)), az + WIN_R * math.sin(math.radians(a0 + 90 * k / 7))) for k in range(8)]
                polys.append([(bx, bz)] + arc)
            fill += polys
            zc = (z0 + z1) / 2
            inner = rounded_loop(c, zc, WIN_W, WIN_H, WIN_R)
            outer = rounded_loop(c, zc, WIN_W + 2 * WIN_T, WIN_H + 2 * WIN_T, WIN_R + WIN_T)
            glass_p.append(inner)
            # Marco plano y rebaje hacia el vidrio: el rebaje mira hacia el centro de la ventana y atrapa los reflejos del techo.
            ring_parts.append(strip(inner, y_ring, outer, y_ring, lambda q, s=side: np.array([0, s, 0.0])))
            reveal_parts.append(strip(inner, y_ring, inner, y_glass, lambda q, cx=c, cz=zc, s=side: np.array([cx - q[0], 0.15 * s, cz - q[2]])))
        parts = []
        P, N, I = flat_polys(fill, y_fill, side)
        parts.append((paint, to_gl(P), to_gl(N), None, I))
        for group in (ring_parts, reveal_parts):
            P, N, I = merge(group)
            parts.append((frame, to_gl(P), to_gl(N), const_uv(P), I))
        P, N, I = flat_polys(glass_p, y_glass, side)
        parts.append((tint, to_gl(P), to_gl(N), None, I))
        glb.add_mesh_node(f'{family}__Ventanas NM83A', family, parts)


DOOR_WIN_W, DOOR_WIN_H, DOOR_WIN_Z, DOOR_WIN_R = 0.24, 0.82, 2.76, 0.045   # ventana angosta de cada hoja (fotos de las unidades 461 y 499)


def plate_with_hole(xa, xb, za, zb, cx, cz, w, h, r):
    """Placa rectangular con un hueco de esquinas redondeadas, como polígonos convexos (listas de (x, z))."""
    x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2
    polys = [[(xa, za), (x0, za), (x0, zb), (xa, zb)], [(x1, za), (xb, za), (xb, zb), (x1, zb)],
             [(x0, z1), (x1, z1), (x1, zb), (x0, zb)], [(x0, za), (x1, za), (x1, z0), (x0, z0)]]
    for bx, bz, ax, az, a0 in ((x1, z1, x1 - r, z1 - r, 0), (x0, z1, x0 + r, z1 - r, 90), (x0, z0, x0 + r, z0 + r, 180), (x1, z0, x1 - r, z0 + r, 270)):
        polys.append([(bx, bz)] + [(ax + r * math.cos(math.radians(a0 + 90 * k / 7)), az + r * math.sin(math.radians(a0 + 90 * k / 7))) for k in range(8)])
    return polys


def narrow_door_windows(glb):
    """Las fotos muestran una ventana angosta y alta, con marco fino y vidrio oscuro, en cada hoja. La del NM-79 es ancha y lleva
    una junta negra gruesa abajo: se quita esa junta y se cierra el hueco con una placa gris por fuera y otra por dentro, ambas con
    la ventana angosta. Todo es hijo del nodo de la hoja y viaja con ella."""
    door = glb.material('Pintura gris de puerta NM83A')
    frame = satin(glb, 'Moldura lustrosa de puerta NM83A', [0.74, 0.76, 0.78, 1], 0.28, 0.24)
    for index, node in enumerate(list(glb.nodes)):
        name = node.get('name', '')
        if not name.startswith('Puerta_S') or 'mesh' in node or '__' in name or not node.get('children'):
            continue
        side = -1 if name.startswith('Puerta_S-1') else 1
        tx = np.array(node.get('translation', [0, 0, 0]), dtype=float)
        cx = tx[0]
        # 1) fuera la junta negra de la ventana ancha (se conserva el sello del borde donde se juntan las hojas)
        for child in node['children']:
            if glb.nodes[child].get('name', '').endswith('__Goma y juntas'):
                def pick(c):  # take_triangles entrega los centros en el marco de la hoja (x local), con la z absoluta
                    bl = np.stack([c[:, 0], -c[:, 2], c[:, 1]], axis=1)
                    return (np.abs(bl[:, 0]) < 0.33) & (bl[:, 2] > 2.18) & (bl[:, 2] < 3.30)
                glb.take_triangles(child, pick)
        # 1b) el sello metálico y la junta inferior del vidrio ancho (piezas de detalle del NM-79) quedarían sueltos, como una barra negra
        for child in list(node['children']):
            if re.search(r'(puerta|vidrio)45$', glb.nodes[child].get('name', '')):
                glb.remove_node(child)
        # 2) placa exterior (8 mm por delante de la hoja), marco fino y rebaje hasta el vidrio
        polys = plate_with_hole(cx - 0.343, cx + 0.343, 2.18, 3.26, cx, DOOR_WIN_Z, DOOR_WIN_W, DOOR_WIN_H, DOOR_WIN_R)
        parts = []
        P, N, I = flat_polys(polys, side * 1.300, side)
        parts.append((door, to_gl(P) - tx, to_gl(N), None, I))
        inner = rounded_loop(cx, DOOR_WIN_Z, DOOR_WIN_W, DOOR_WIN_H, DOOR_WIN_R)
        outer = rounded_loop(cx, DOOR_WIN_Z, DOOR_WIN_W + 0.03, DOOR_WIN_H + 0.03, DOOR_WIN_R + 0.015)
        P, N, I = strip(inner, side * 1.3015, outer, side * 1.3015, lambda q, s=side: np.array([0, s, 0.0]))
        parts.append((frame, to_gl(P) - tx, to_gl(N), const_uv(P), I))
        P, N, I = strip(inner, side * 1.3015, inner, side * 1.279, lambda q, c=cx, z=DOOR_WIN_Z, s=side: np.array([c - q[0], 0.15 * s, z - q[2]]))
        parts.append((frame, to_gl(P) - tx, to_gl(N), const_uv(P), I))
        glb.add_mesh_node(f'{name}__Cierre de ventana NM83A', name, parts, parent=index)
        # 3) placa interior, con la misma ventana, para que la cara de adentro también sea angosta
        P, N, I = flat_polys(plate_with_hole(cx - 0.343, cx + 0.343, 2.18, 3.26, cx, DOOR_WIN_Z, DOOR_WIN_W, DOOR_WIN_H, DOOR_WIN_R), side * 1.224, -side)
        glb.add_mesh_node(f'{name}__Cierre interior de ventana NM83A', name, [(door, to_gl(P) - tx, to_gl(N), None, I)], parent=index)


def recolor_door_frames(glb):
    """Las jambas de las puertas vienen en goma negra gruesa; en las fotos son líneas finas grises. Se separan y se recolorean."""
    centers = {}
    for node in glb.nodes:
        name = node.get('name', '')
        if name.startswith('Puerta_S') and 'mesh' not in node and '__' not in name and node.get('children'):
            side = -1 if name.startswith('Puerta_S-1') else 1
            centers.setdefault((side, name.split('_')[2]), []).append(node.get('translation', [0, 0, 0])[0])
    spans = [(side, sum(xs) / len(xs)) for (side, _n), xs in centers.items()]

    def pick(c):
        bl = np.stack([c[:, 0], -c[:, 2], c[:, 1]], axis=1)
        mask = np.zeros(len(c), dtype=bool)
        for side, cx in spans:
            mask |= (np.sign(bl[:, 1]) == side) & (np.abs(bl[:, 1]) > 1.20) & (np.abs(bl[:, 1]) < 1.34) & (np.abs(bl[:, 0] - cx) < 0.80) & (bl[:, 2] > 1.1) & (bl[:, 2] < 3.4)
        return mask
    frame = satin(glb, 'Moldura lustrosa de puerta NM83A', [0.74, 0.76, 0.78, 1], 0.28, 0.24)
    fp, fn, fi = glb.take_triangles(glb.node_named('exterior__Goma y juntas'), pick)
    glb.add_mesh_node('exterior__Marcos de puerta NM83A', 'exterior', [(frame, fp, fn, const_uv(fp), fi)])


def build_intermediate(src, dst):
    glb = GLB(src)
    clean_l8(glb)
    retint(glb)
    polish_roof(glb)
    rebuild_windows(glb)
    narrow_door_windows(glb)
    recolor_door_frames(glb)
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
    polish_roof(glb)
    rebuild_windows(glb)
    narrow_door_windows(glb)
    recolor_door_frames(glb)
    paint = glb.material('Pintura naranja exterior')
    lime = glb.material('Franja verde limón')
    glass = glb.new_material({'name': 'Tinte oscuro de cabina NM83A', 'alphaMode': 'BLEND', 'doubleSided': False,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.030, 0.038, 0.044, 0.66], 'metallicFactor': 0.25, 'roughnessFactor': 0.09}})
    trim = satin(glb, 'Moldura lustrosa de cabina NM83A', [0.92, 0.93, 0.95, 1], 0.28, 0.20)
    panel = glb.new_material({'name': 'Panel de focos gris NM83A', 'doubleSided': True,
                              'pbrMetallicRoughness': {'baseColorFactor': [0.52, 0.55, 0.57, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.42}})
    lens = glb.new_material({'name': 'Lente de foco NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.80, 0.83, 0.84, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.18}})
    ring = satin(glb, 'Aro lustroso de foco NM83A', [0.88, 0.90, 0.92, 1], 0.85, 0.18)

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
    parts += [(lens, to_gl(lp), to_gl(ln), None, li)]
    glb.add_mesh_node('exterior__Panel de focos NM83A', 'exterior', parts)
    glb.add_mesh_node('exterior__Aros de focos NM83A', 'exterior', [(ring, to_gl(rp), to_gl(rn), const_uv(rp), ri)])

    # Marco del parabrisas: en las fotos es plateado, no acero oscuro. Se separan sus triángulos (fuera del vidrio) y se recolorean.
    def marco(centers):
        bl = np.stack([centers[:, 0], -centers[:, 2], centers[:, 1]], axis=1)
        dentro = (bl[:, 1] > -0.97) & (bl[:, 1] < 0.51) & (bl[:, 2] > 2.08) & (bl[:, 2] < 3.33)
        return (bl[:, 0] < -8.38) & (bl[:, 2] > 1.93) & (bl[:, 2] < 3.5) & (np.abs(bl[:, 1]) < 1.2) & ~dentro
    silver = satin(glb, 'Moldura lustrosa de parabrisas NM83A', [0.90, 0.92, 0.94, 1], 0.78, 0.22)
    fp, fn, fi = glb.take_triangles(glb.node_named('exterior__Acero inoxidable cepillado'), marco)
    glb.add_mesh_node('exterior__Marco del parabrisas NM83A', 'exterior', [(silver, fp, fn, const_uv(fp), fi)])

    # Vidrio oscuro del parabrisas: en las fotos no se ve la cabina. Placa de una sola cara detrás del vidrio y del limpiaparabrisas,
    # para que desde la cámara de cabina (por dentro) no tape la vista.
    tint = glb.new_material({'name': 'Parabrisas oscuro NM83A', 'alphaMode': 'BLEND', 'doubleSided': False,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.012, 0.016, 0.02, 0.93], 'metallicFactor': 0.0, 'roughnessFactor': 0.12}})
    tp, tn, ti, tnormal = decal(-8.412, -1.0, 0.54, 2.04, 3.37, 'x', -1)
    glb.add_mesh_node('exterior__Parabrisas oscuro NM83A', 'exterior', [(tint, to_gl(tp), to_gl(tn), None, face_normals_outward(tp, ti, tnormal))])

    # Costado izquierdo del parabrisas (visto de frente): la caja de bandera quitada dejaba ver el interior; en las fotos es naranja liso.
    np_, nn_, ni_ = box(-8.51, -8.46, 0.58, 1.10, 1.96, 3.40)
    glb.add_mesh_node('exterior__Fascia lateral NM83A', 'exterior', [(paint, to_gl(np_), to_gl(nn_), None, ni_)])

    # El NM-79 saca un travesaño y la cabeza del enganche 0.4 m delante de la fascia. En las fotos el bajo del frente es un hueco
    # oscuro sin nada que sobresalga: se cortan esas piezas y se cierra con un faldón.
    for name in ('exterior__Bastidor y equipos gris carbón', 'exterior__Acero inoxidable cepillado'):
        glb.filter_triangles(glb.node_named(name), lambda c: c[:, 0] < -8.43)
    dark = glb.new_material({'name': 'Faldon frontal oscuro NM83A', 'doubleSided': True,
                             'pbrMetallicRoughness': {'baseColorFactor': [0.045, 0.047, 0.052, 1], 'metallicFactor': 0.1, 'roughnessFactor': 0.6}})
    kp, kn, ki = box(-8.47, -8.42, -0.98, 0.98, 0.62, 1.30)
    glb.add_mesh_node('exterior__Faldon frontal NM83A', 'exterior', [(dark, to_gl(kp), to_gl(kn), None, ki)])
    # Tapa del enganche: en la foto de la unidad 461 se ve un rectángulo gris al centro del hueco oscuro.
    cover = satin(glb, 'Tapa lustrosa de enganche NM83A', [0.56, 0.58, 0.60, 1], 0.60, 0.34)
    cp, cn, ci = box(-8.52, -8.47, -0.33, 0.33, 0.74, 1.02)
    glb.add_mesh_node('exterior__Tapa de enganche NM83A', 'exterior', [(cover, to_gl(cp), to_gl(cn), const_uv(cp), ci)])

    def textured(png, name, emissive=False, strength=1.6):
        tex = glb.add_texture(png, name)
        definition = {'name': name, 'alphaMode': 'BLEND', 'doubleSided': False,
                      'pbrMetallicRoughness': {'baseColorTexture': {'index': tex}, 'metallicFactor': 0.0, 'roughnessFactor': 0.5}}
        if emissive:
            definition['emissiveTexture'] = {'index': tex}
            definition['emissiveFactor'] = [1, 1, 1]
            definition['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': strength}}
        return glb.new_material(definition)

    def decal_part(material, plane, level, a0, a1, z0, z1, facing, flip_u=False):
        P, N, I, n = decal(level, a0, a1, z0, z1, plane, facing)
        I = face_normals_outward(P, I, n)
        u = np.array([0, 1, 1, 0], dtype=float)
        if flip_u:
            u = 1 - u
        UV = np.stack([u, np.array([1, 1, 0, 0], dtype=float)], axis=1)
        return (material, to_gl(P), to_gl(N), UV, I)

    # Rótulos del frente (visto de frente, +Y queda a la izquierda): emblema, "CDMX" y número de coche, en blanco.
    white = (250, 250, 246, 255)
    cdmx_front = textured(text_png('CDMX', white, 1024, 416, 330, letter_spacing=0.05), 'Rotulo CDMX frente NM83A', emissive=True, strength=0.45)
    number_front = textured(text_png(UNIDAD, white, 768, 410, 300, letter_spacing=0.04), 'Rotulo numero frente NM83A', emissive=True, strength=0.45)
    badge = textured(emblem_png(256), 'Emblema CDMX frente NM83A')
    glb.add_mesh_node('exterior__Rotulos del frente NM83A', 'exterior', [
        decal_part(badge, 'x', -8.503, 0.80, 1.06, 1.33, 1.59, -1, flip_u=True),
        decal_part(cdmx_front, 'x', -8.503, 0.02, 0.76, 1.31, 1.61, -1, flip_u=True),
        decal_part(number_front, 'x', -8.503, -0.86, -0.30, 1.31, 1.61, -1, flip_u=True)])

    # Destino de la Línea 3 en la pantalla del frente (el NM-79 traía "GARIBALDI", de la Línea 8).
    sign = textured(text_png('UNIVERSIDAD', (205, 232, 90, 255), 1536, 160, 130, letter_spacing=0.07), 'Destino Universidad NM83A', emissive=True)
    screen = glb.new_material({'name': 'Pantalla de destino NM83A', 'doubleSided': True,
                               'pbrMetallicRoughness': {'baseColorFactor': [0.012, 0.014, 0.014, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.35}})
    sp, sn, si = box(-8.4515, -8.446, -0.79, 0.33, 3.05, 3.28)
    glb.add_mesh_node('exterior__Destino Universidad NM83A', 'exterior', [(screen, to_gl(sp), to_gl(sn), None, si),
                      decal_part(sign, 'x', -8.4535, -0.74, 0.28, 3.115, 3.215, -1, flip_u=True)])

    # --- Costados: puerta de cabina cerrada, franja curva y rótulo (ambos lados) -------------------------------
    cdmx_side = textured(text_png('CDMX', white, 768, 250, 210, letter_spacing=0.05), 'Rotulo CDMX costado NM83A', emissive=True, strength=0.45)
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
        parts = [(paint, to_gl(np.concatenate([pp, npp])), to_gl(np.concatenate([pn, npn])), None, np.concatenate([pi, npi + len(pp)])), (trim, to_gl(fp), to_gl(fn), const_uv(fp), fi),
                 (glass, to_gl(gp), to_gl(gn), None, face_normals_outward(gp, gi, g_normal)), (lime, to_gl(sp), to_gl(sn), None, si)]
        label = decal_part(cdmx_side, 'y', y_deco, -7.04, -6.56, 3.03, 3.19, side, flip_u=(side > 0))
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
