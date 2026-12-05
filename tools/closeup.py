"""closeup.py <out_prefix> [gun ...]: each gun's moving part close up with a centimetre grid, left side over top view, for checking that the
part rests where the real weapon's does (bolt / slide fully forward in the stored mesh; the game pulls it back from there)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import handview as H
from wtable import W, R
COL = {'A': (150, 150, 160), 'B': (240, 200, 60), 'C': (90, 140, 255), 'D': (90, 200, 110)}
def tile(d, shift=None):
    parts = W[d][2]; ms = [(*H.obj_flu(R + d + '/body.obj'), COL['A'])]
    for fr, p in parts.items():
        if fr in 'BCD': ms.append((*H.obj_flu(R + d + '/' + p + '.obj'), COL[fr]))
    c = [m for m in ms if m[2] == COL['C']]
    if shift is not None and c: i = ms.index(c[0]); ms[i] = (c[0][0] + np.array(shift), c[0][1], c[0][2])
    Pc = np.concatenate([m[0][np.unique(m[1])] for m in (c or ms[:1])]); lo, hi = Pc.min(0), Pc.max(0); cen = (lo + hi) / 2
    half = max(14.0, (hi[0] - lo[0]) / 2 + 9); px = 700 / half; img = Image.new('RGB', (1400, 900), (58, 60, 72)); dr = ImageDraw.Draw(img)
    Lg = np.array([0.3, 0.5, 0.8]); Lg /= np.linalg.norm(Lg)
    for row, (ax, y0) in enumerate(((2, 280), (1, 700))):
        P = lambda p: (700 + (p[0] - cen[0]) * px, y0 - (p[ax] - cen[ax]) * px); polys = []
        for V, F, col in ms:
            a, b, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; keep = (np.abs((a[:, 0] + b[:, 0] + cc[:, 0]) / 3 - cen[0]) < half + 2)
            a, b, cc = a[keep], b[keep], cc[keep]; n = np.cross(b - a, cc - a); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12); sh = np.abs(n @ Lg) * 0.7 + 0.3
            z = (a[:, 1] + b[:, 1] + cc[:, 1]) / 3 if ax == 2 else (a[:, 2] + b[:, 2] + cc[:, 2]) / 3
            for i in range(len(a)): polys.append((z[i], (P(a[i]), P(b[i]), P(cc[i])), tuple(int(x * sh[i]) for x in col)))
        polys.sort(key=lambda t: t[0]); lim = (y0 - 270, y0 + 190)
        for z, pts, col in polys:
            if all(lim[0] < q[1] < lim[1] for q in pts): dr.polygon(pts, fill=col)
        for f in range(int(cen[0] - half), int(cen[0] + half) + 1):
            x = P((f, 0, 0))[0]; dr.line((x, lim[0], x, lim[1]), fill=(200, 200, 90) if f % 5 == 0 else (84, 86, 98))
            if f % 5 == 0: dr.text((x + 2, lim[0] + 2), str(f), fill=(255, 255, 0))
    dr.text((6, 4), '%s   left side (top), from above (bottom)   action part blue' % d, fill=(255, 255, 0)); return img
if __name__ == '__main__':
    guns = sys.argv[2:] or [d for d, w in W.items() if 'C' in w[2]]
    for k in range(0, len(guns), 2):
        S = Image.new('RGB', (1400, 1800))
        for i, d in enumerate(guns[k:k + 2]): S.paste(tile(d), (0, i * 900))
        S = S.resize((1000, 1286)); S.save('%s%d.png' % (sys.argv[1], k // 2 + 1)); print('%s%d.png' % (sys.argv[1], k // 2 + 1), guns[k:k + 2])
