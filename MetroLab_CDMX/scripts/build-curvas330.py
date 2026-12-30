#!/usr/bin/env python3
"""Curvas de los modelos de conducción NM-22, NM-79 y MP-82 (revisión 330).

El techo y el frente de estos coches son cáscaras de pocas facetas con normales planas: en el visor el techo se ve a bandas claras
y oscuras y las esquinas del frente a cortes rectos, como sin pulir. Los taller del NM-83A, el NE-92 y el NM-73 ya lo resolvían con
normales suavizadas (polish_roof). Aquí se aplica lo mismo a los modelos de conducción sin mover ninguna posición: las mallas
elegidas se desindexan (una esquina por vértice) y cada esquina recibe una normal promediada solo con las caras vecinas que forman
menos que el ángulo de arista viva, así las aristas rectas siguen rectas y las curvas se ven redondas. La forma, los UV, los nodos y
los nombres quedan igual, así que cámaras, bogies, pasajeros y colisiones no cambian.

Uso: python3 scripts/build-curvas330.py            (reescribe dist/models/{NM22,NM79,MP82}_{cabina,intermedio}.glb.gz)
"""
import gzip
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / 'dist' / 'models'
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

# Mallas que se suavizan: (prefijo del nodo, material) -> ángulo de arista viva en grados.
TARGETS = {
    'NM22': {('roof__', 'Pintura naranja exterior'): 55, ('exterior__', 'Pintura naranja exterior'): 50, ('exterior__', 'Bandera blanco'): 45},
    'NM79': {('roof__', 'Pintura naranja exterior'): 55},
    'MP82': {('roof__', 'Naranja esmalte'): 55},
}


class File:
    def __init__(self, path):
        raw = gzip.decompress(Path(path).read_bytes())
        assert raw[:4] == b'glTF'
        off, self.js, self.bin = 12, None, b''
        while off < len(raw):
            size, kind = struct.unpack('<II', raw[off:off + 8])
            chunk = raw[off + 8:off + 8 + size]
            off += 8 + size
            if kind == 0x4E4F534A:
                self.js = json.loads(chunk)
            elif kind == 0x004E4942:
                self.bin = bytearray(chunk)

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

    def write_accessor(self, array, like, target=34962, ctype=None):
        """Escribe `array` como accesor nuevo con el mismo tipo de componente, forma y 'normalized' que el accesor `like`."""
        src = self.js['accessors'][like]
        ctype = ctype or src['componentType']
        array = np.ascontiguousarray(array.astype(CT[ctype]))
        while len(self.bin) % 4:
            self.bin.append(0)
        self.js['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': array.nbytes, 'target': target})
        self.bin += array.tobytes()
        acc = {'bufferView': len(self.js['bufferViews']) - 1, 'componentType': ctype, 'count': int(array.shape[0]), 'type': src['type']}
        if src.get('normalized'):
            acc['normalized'] = True
        if src['type'] == 'VEC3' and ctype == 5126 and array.shape[0]:
            acc['min'] = [float(v) for v in array.min(axis=0)]
            acc['max'] = [float(v) for v in array.max(axis=0)]
        self.js['accessors'].append(acc)
        return len(self.js['accessors']) - 1

    def save(self, path):
        js = json.dumps(self.js, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        js += b' ' * (-len(js) % 4)
        binary = bytes(self.bin) + b'\0' * (-len(self.bin) % 4)
        total = 12 + 8 + len(js) + 8 + len(binary)
        blob = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<II', len(js), 0x4E4F534A) + js
        blob += struct.pack('<II', len(binary), 0x004E4942) + binary
        Path(path).write_bytes(gzip.compress(blob, 9, mtime=0))
        return total


def smooth_corner_normals(P, I, original, angle_deg):
    """Una normal por esquina de cara (T x 3 x 3): promedio, ponderado por área, de las caras que comparten posición con la esquina
    y forman menos de angle_deg con su cara. Cada cara se orienta con las normales originales, porque el orden de los vértices de
    estas mallas no es uniforme."""
    tri = P[I]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(fn, axis=1)
    fn = fn / np.maximum(area[:, None], 1e-12)
    ref = original[I].mean(axis=1)
    fn *= np.where((fn * ref).sum(axis=1) < 0, -1.0, 1.0)[:, None]
    keys = {}
    for t, face in enumerate(I):
        for v in face:
            keys.setdefault(tuple(np.round(P[v], 4)), []).append(t)
    cos_max = math.cos(math.radians(angle_deg))
    out = np.zeros((len(I), 3, 3))
    for t, face in enumerate(I):
        for k, v in enumerate(face):
            total = np.zeros(3)
            for u in keys[tuple(np.round(P[v], 4))]:
                if area[u] >= 1e-12 and np.dot(fn[u], fn[t]) >= cos_max:
                    total += fn[u] * area[u]
            norm = np.linalg.norm(total)
            out[t, k] = total / norm if norm > 1e-12 else (fn[t] if area[t] >= 1e-12 else original[v])
    return out


def process(model):
    for part in ('cabina', 'intermedio'):
        path = MODELS / f'{model}_{part}.glb.gz'
        glb = File(path)
        done, seen = [], set()
        for node in glb.js['nodes']:
            if 'mesh' not in node:
                continue
            name = node.get('name', '')
            for (prefix, material), angle in TARGETS[model].items():
                if not name.startswith(prefix) or name != f'{prefix}{material}':
                    continue
                if node['mesh'] in seen:
                    continue
                seen.add(node['mesh'])
                prims = glb.js['meshes'][node['mesh']]['primitives']
                assert len(prims) == 1, name
                prim = prims[0]
                assert prim.get('mode', 4) == 4 and not prim.get('targets'), name
                P = glb.read(prim['attributes']['POSITION']).astype(float)
                original = glb.read(prim['attributes']['NORMAL']).astype(float)
                I = glb.read(prim['indices']).ravel().reshape(-1, 3).astype(np.int64)
                corner = smooth_corner_normals(P, I, original, angle)
                flat = I.ravel()
                changed = int((np.linalg.norm(corner.reshape(-1, 3) - original[flat], axis=1) > 0.02).sum())
                attrs = {}
                for key, accessor in prim['attributes'].items():
                    data = corner.reshape(-1, 3) if key == 'NORMAL' else glb.read(accessor)[flat]
                    attrs[key] = glb.write_accessor(data, accessor)
                prim['attributes'] = attrs
                prim['indices'] = glb.write_accessor(np.arange(len(flat), dtype=np.uint32).reshape(-1, 1), prim['indices'], target=34963, ctype=5125)
                done.append((name, len(I), changed))
        size = glb.save(path)
        print(f'{model}_{part}: ' + '; '.join(f'{n} {t} caras, {c} esquinas con normal nueva' for n, t, c in done) + f'  ({size} bytes)')


def main():
    for model in (sys.argv[1:] or list(TARGETS)):
        process(model)


if __name__ == '__main__':
    sys.exit(main())
