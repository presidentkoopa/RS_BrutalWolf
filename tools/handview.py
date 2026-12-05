"""handview.py: flat-shaded check views of a hand frame with parts, in the controller's drawn frame (cm, F L U).
Used by gen_holds / gen_grips check sheets. Not an engine render: the rig is the final check."""
import os, struct, math, numpy as np
from PIL import Image, ImageDraw

def md3(path, frame):
    d = open(path, 'rb').read(); nfr, ntag, nsurf, nskin, ofr, otag, osurf, oeof = struct.unpack_from('<8i', d, 76); out = []; off = osurf
    for s in range(nsurf):
        flags, snfr, nsh, nv, nt, otri, osh, ost, oxyz, oend = struct.unpack_from('<10i', d, off + 68)
        tris = np.frombuffer(d, dtype='<i4', count=nt * 3, offset=off + otri).reshape(nt, 3)
        xyz = np.frombuffer(d, dtype='<i2', count=snfr * nv * 4, offset=off + oxyz).reshape(snfr, nv, 4)[:, :, :3].astype(float) / 64.0
        out.append((xyz[min(frame, snfr - 1)], tris)); off += oend
    return out

def md3_flu(path, frame, scale=(-1, 1, 1), off=(0, -24, -10), ws=1.02):
    """an MD3 frame as QuestZDoom draws it as a HUD model (models.cpp RenderHUDModel): cm, F L U"""
    V = []; F = []; n = 0
    for v, t in md3(path, frame):
        r = np.stack([v[:, 0], v[:, 2], v[:, 1]], 1) * ws
        p = np.stack([r[:, 2], r[:, 1], -r[:, 0]], 1)
        p = p * np.array([scale[0], scale[2], scale[1]]) + np.array([off[0], off[2], off[1]]) + np.array([0, 5, 30])
        V.append(np.stack([-p[:, 2], -p[:, 0], p[:, 1]], 1)); F.append(t + n); n += len(v)
    return np.concatenate(V), np.concatenate(F)

def obj_flu(path):
    """one of our metre OBJs (x forward, y up, z right; MODELDEF Scale 100, Offset 0 -30 -5): cm, F L U"""
    V = []; F = []
    for l in open(path, encoding='latin-1'):
        if l.startswith('v '): p = l.split(); V.append((float(p[1]) * 100, -float(p[3]) * 100, float(p[2]) * 100))
        elif l.startswith('f '):
            ix = [int(x.split('/')[0]) - 1 for x in l.split()[1:]]
            for k in range(1, len(ix) - 1): F.append((ix[0], ix[k], ix[k + 1]))
    return np.array(V), np.array(F)

VIEWS = {'side (from the left)': ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 'top': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'behind': ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
         'side (from the right)': ((-1, 0, 0), (0, 0, 1), (0, -1, 0)), 'below': ((1, 0, 0), (0, -1, 0), (0, 0, -1))}
def sheet(meshes, out, title='', views=('side (from the left)', 'top', 'behind'), box=22, centre=None, px=14, marks=()):
    """meshes: [(V, F, rgb)]; one panel per view, a 5 cm grid, the controller origin as a yellow ring"""
    allv = np.concatenate([m[0] for m in meshes]); c = np.array(centre) if centre is not None else (allv.min(0) + allv.max(0)) / 2
    S = int(box * 2 * px); img = Image.new('RGB', (S * len(views), S + 22), (58, 60, 72)); dr = ImageDraw.Draw(img)
    Lg = np.array([0.3, 0.5, 0.8]); Lg /= np.linalg.norm(Lg)
    for k, vn in enumerate(views):
        h, v, dep = (np.array(a, float) for a in VIEWS[vn]); ox = k * S
        P = lambda p: (ox + S / 2 + ((p - c) @ h) * px, 22 + S / 2 - ((p - c) @ v) * px)
        for g in range(-40, 41, 5):
            dr.line((ox + S / 2 + g * px, 22, ox + S / 2 + g * px, 22 + S), fill=(70, 72, 86)); dr.line((ox, 22 + S / 2 - g * px, ox + S, 22 + S / 2 - g * px), fill=(70, 72, 86))
        polys = []
        for V, F, col in meshes:
            a, b, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, cc - a); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
            sh = np.abs(n @ Lg) * 0.7 + 0.3; z = ((a + b + cc) / 3) @ dep
            for i in range(len(F)): polys.append((z[i], (P(a[i]), P(b[i]), P(cc[i])), tuple(int(x * sh[i]) for x in col)))
        polys.sort(key=lambda t: t[0])
        for z, pts, col in polys: dr.polygon(pts, fill=col)
        x, y = P(np.zeros(3)); dr.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(255, 255, 0), width=2)
        for m, mc in marks: x, y = P(np.array(m)); dr.ellipse((x - 4, y - 4, x + 4, y + 4), outline=mc, width=2)
        dr.rectangle((ox, 22, ox + S - 1, 22 + S - 1), outline=(20, 20, 20)); dr.text((ox + 6, 26), vn, fill=(255, 255, 0))
    dr.text((6, 5), title, fill=(255, 255, 255)); img.save(out); return out
