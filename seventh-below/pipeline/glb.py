"""Minimal GLB reader / writer (numpy only)."""
import json, struct
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

class Glb:
    def __init__(self, path):
        d = open(path, 'rb').read()
        n = struct.unpack('<I', d[12:16])[0]
        self.j = json.loads(d[20:20 + n]); self.b = d[20 + n + 8:]
    def acc(self, i):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]
        t = CT[a['componentType']]; c = NC[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0); sz = np.dtype(t).itemsize * c
        if st and st != sz:
            r = np.stack([np.frombuffer(self.b, t, c, o + k * st) for k in range(a['count'])])
        else:
            r = np.frombuffer(self.b, t, a['count'] * c, o).reshape(-1, c)
        if a.get('normalized'): r = np.maximum(r / np.iinfo(t).max, -1)
        return r

class Writer:
    def __init__(self):
        self.bin = bytearray(); self.j = {'asset': {'version': '2.0', 'generator': 'seventh-below pipeline'}, 'accessors': [], 'bufferViews': [], 'buffers': [{}]}
    def view(self, raw, target=None):
        while len(self.bin) % 4: self.bin.append(0)
        v = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(raw)}
        if target: v['target'] = target
        self.bin += raw; self.j['bufferViews'].append(v); return len(self.j['bufferViews']) - 1
    def acc(self, a, kind, target=None, norm=False, mm=False):
        ct = {np.dtype(v): k for k, v in CT.items()}[a.dtype]
        d = {'bufferView': self.view(a.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': kind}
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        self.j['accessors'].append(d); return len(self.j['accessors']) - 1
    def image(self, raw, mime='image/webp'):
        self.j.setdefault('images', []).append({'bufferView': self.view(raw), 'mimeType': mime}); return len(self.j['images']) - 1
    def save(self, path):
        while len(self.bin) % 4: self.bin.append(0)
        self.j['buffers'][0]['byteLength'] = len(self.bin)
        js = json.dumps(self.j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(self.bin)))
            f.write(struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(self.bin), 0x004E4942) + self.bin)
