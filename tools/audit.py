"""audit.py <out_prefix> [left|right|top]: every gun from its left side, all parts in place (body grey, magazine yellow, action blue, extra green),
six to a sheet, for checking each one against the real weapon."""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import handview as H
from wtable import W, R
COL = {'A': (150, 150, 160), 'B': (240, 200, 60), 'C': (90, 140, 255), 'D': (90, 200, 110), 'E': (240, 120, 60)}
VIEW = sys.argv[2] if len(sys.argv) > 2 else 'left'
tiles = []
for d, (cls, spr, parts) in W.items():
    ms = [(*H.obj_flu(R + d + '/body.obj'), COL['A'])]
    for fr, p in parts.items():
        if fr == 'E': continue
        ms.append((*H.obj_flu(R + d + '/' + p + '.obj'), COL[fr]))
    A = np.concatenate([m[0][np.unique(m[1])] for m in ms]); lo, hi = A.min(0), A.max(0); c = (lo + hi) / 2
    vi = 1 if VIEW == 'top' else 2		# the picture's vertical axis: L for the top view, U for the sides
    w = max(hi[0] - lo[0], (hi[vi] - lo[vi]) * 2.2) * 1.06; px = 760 / w
    img = Image.new('RGB', (780, 345), (58, 60, 72)); dr = ImageDraw.Draw(img); polys = []
    Lg = np.array([0.3, 0.5, 0.8]); Lg /= np.linalg.norm(Lg)
    for V, F, col in ms:
        a, b, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, cc - a); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
        sh = np.abs(n @ Lg) * 0.7 + 0.3
        if VIEW == 'left': z = (a[:, 1] + b[:, 1] + cc[:, 1]) / 3; P = lambda p: (390 + (p[0] - c[0]) * px, 185 - (p[2] - c[2]) * px)
        elif VIEW == 'right': z = -(a[:, 1] + b[:, 1] + cc[:, 1]) / 3; P = lambda p: (390 - (p[0] - c[0]) * px, 185 - (p[2] - c[2]) * px)
        else: z = (a[:, 2] + b[:, 2] + cc[:, 2]) / 3; P = lambda p: (390 + (p[0] - c[0]) * px, 185 - (p[1] - c[1]) * px)
        for i in range(len(F)): polys.append((z[i], (P(a[i]), P(b[i]), P(cc[i])), tuple(int(x * sh[i]) for x in col)))
    polys.sort(key=lambda t: t[0])
    for z, pts, col in polys: dr.polygon(pts, fill=col)
    dr.text((6, 4), VIEW + ': %s   %.0f cm long   parts: %s' % (d, hi[0] - lo[0], ', '.join(parts.values()) or 'none'), fill=(255, 255, 0)); tiles.append(img)
for k in range(0, len(tiles), 6):
    S = Image.new('RGB', (1560, 345 * 3))
    for i, t in enumerate(tiles[k:k + 6]): S.paste(t, ((i % 2) * 780, (i // 2) * 345))
    S.save('%s%d.png' % (sys.argv[1], k // 6 + 1)); print('%s%d.png' % (sys.argv[1], k // 6 + 1))
