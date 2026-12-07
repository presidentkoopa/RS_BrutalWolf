#!/usr/bin/env python3
# gunshots.py: a side view of each Brutal Wolf VR gun, drawn from the pack's own parts (pk3/models/rs_bw/<gun>/*.obj and
# their textures), every part where the gun carries it (no held or loose copies). Flat-shaded triangles, back to front,
# each coloured from its texture at the triangle's UV centre. Used by make_bw_art.py; not a game tool.
import os, re
import numpy as np
from PIL import Image, ImageDraw

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'pk3', 'models', 'rs_bw')
SKIP = re.compile(r'(_h|_hl|_w)$|^(shell|round|empty|qa_.*|qk_.*)$')

def load(path):
    V, VT, F, FT, FM = [], [], [], [], []; mat = None
    for l in open(path, encoding='latin-1'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': VT.append([float(x) for x in p[1:3]])
        elif p[0] == 'usemtl': mat = p[1]
        elif p[0] == 'f':
            ids = [x.split('/') for x in p[1:]]
            for k in range(1, len(ids) - 1):
                tri = (ids[0], ids[k], ids[k + 1])
                F.append([int(t[0]) - 1 for t in tri])
                FT.append([int(t[1]) - 1 if len(t) > 1 and t[1] else -1 for t in tri]); FM.append(mat)
    return np.array(V), np.array(VT) if VT else np.zeros((1, 2)), np.array(F), np.array(FT), FM

_tex = {}
def texture(d, name):
    key = (d, name)
    if key not in _tex:
        m = re.search(r'flat_([0-9a-fA-F]{6})', name or '')
        p = os.path.join(MODELS, d, name or '')
        if os.path.isfile(p): _tex[key] = np.asarray(Image.open(p).convert('RGB'))
        elif m: _tex[key] = np.array([[[int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)]]], np.uint8)
        else: _tex[key] = np.array([[[120, 120, 120]]], np.uint8)
    return _tex[key]

def parts(d):
    return sorted(f[:-4] for f in os.listdir(os.path.join(MODELS, d)) if f.endswith('.obj') and not SKIP.search(f[:-4]))

def shot(d, W=360, H=200, ss=3, bg=(0, 0, 0, 0)):
    tris = []
    for part in parts(d):
        V, VT, F, FT, FM = load(os.path.join(MODELS, d, part + '.obj'))
        if not len(F): continue
        a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        n = np.cross(b - a, c - a); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        for i in range(len(F)):
            t = texture(d, FM[i]); h, w = t.shape[:2]
            if FT[i][0] >= 0:
                uv = VT[FT[i]].mean(0); col = t[int((1 - uv[1] % 1) * (h - 1)), int((uv[0] % 1) * (w - 1))]
            else: col = t[0, 0]
            tris.append((a[i], b[i], c[i], n[i], col))
    P = np.array([[x for x in t[:3]] for t in tris])                       # (N,3,3)
    xs, ys = P[:, :, 0], P[:, :, 1]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    k = min((W - 16) / (x1 - x0), (H - 16) / (y1 - y0)) * ss
    ox = (W * ss - (x1 - x0) * k) / 2 - x0 * k; oy = (H * ss + (y1 - y0) * k) / 2 + y0 * k
    img = Image.new('RGBA', (W * ss, H * ss), bg); dr = ImageDraw.Draw(img)
    L = np.array([0.35, 0.55, 0.75]); L /= np.linalg.norm(L)
    depth = P[:, :, 2].mean(1)
    for i in np.argsort(depth):                                          # far (low z) first: the viewer is at +z
        a, b, c, n, col = tris[i]
        s = 0.35 + 0.65 * abs(float(n @ L))
        rgb = tuple(int(min(255, v * s * 1.15)) for v in col)
        dr.polygon([(ox + q[0] * k, oy - q[1] * k) for q in (a, b, c)], fill=rgb + (255,))
    return img.resize((W, H), Image.LANCZOS)

if __name__ == '__main__':
    import sys
    for d in sys.argv[1:]: shot(d).save('/tmp/gun_%s.png' % d); print(d)
