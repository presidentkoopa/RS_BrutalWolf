"""import_mg42_belt.py: the MG 42's belt in the feed tray, from the owner's model
(tools/src_models/mg42_belt_box_davidfalke.glb: "VR ready MG42 belt box - low poly" by DavidFalke, Sketchfab, CC-BY 4.0).

The file is a display of three ammunition cans, one open with a belt of 7.92 mm rounds running out. The gun's own drum
(cut from body.obj into belt.obj) stays the thing you swap; from the owner's model comes the cartridge and its belt link:
one round with its link is lifted out and laid four times across the feed tray, bullets to the muzzle, running from the
drum's mouth on the left into the feed. They ride with the drum (same part), so the tray is empty when the drum is off.
The model has no texture or colours: brass, copper and steel are painted here from a palette. Run with python3 -I after the
drum has been cut (belt.obj must not already contain rounds: the script rebuilds them from the 'o rounds' marker on)."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
OUT = HERE + '/../pk3/models/rs_bw/mg42/'
N_ROUNDS = 4; BASE_F = 13.3; AXIS_U = 12.0; FIRST_L = 2.0        # cm, gun frame: case heads at F 13.3, on the tray (top 11.4), first round at the drum's mouth
j, ms, imgs = load(HERE + '/src_models/mg42_belt_box_davidfalke.glb')
def comps(P, F):
    key = np.round(P * 200).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); par = np.arange(inv.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f in inv[F]:
        a = find(f[0]); par[find(f[1])] = a; par[find(f[2])] = a
    root = np.array([find(x) for x in inv[F[:, 0]]]); return [np.where(root == i)[0] for i in np.unique(root)]
m4, m1 = ms[4], ms[1]
c4 = comps(m4['P'], m4['F']); bul = [c for c in c4 if len(c) == 134]            # the bullet-and-neck piece: one per round
cen = np.array([m4['P'][np.unique(m4['F'][c])].mean(0) for c in bul]); order = np.argsort(-cen[:, 2]); k = order[5]
v = m4['P'][np.unique(m4['F'][bul[k]])]; X = v - v.mean(0); w, E = np.linalg.eigh(X.T @ X); ax = E[:, 2]
# every piece of mesh 4 on this round's line
def on_axis(m, cs, c0, lim):
    keep = []
    for c in cs:
        q = m['P'][np.unique(m['F'][c])].mean(0) - c0; t = q @ ax
        if np.linalg.norm(q - t * ax) < lim and abs(t) < 8: keep.append(c)
    return np.concatenate(keep) if keep else np.zeros(0, int)
f4 = on_axis(m4, c4, v.mean(0), 0.25); R4 = m4['P'][np.unique(m4['F'][f4])]; t = (R4 - v.mean(0)) @ ax
if (v.mean(0) - R4.mean(0)) @ ax < 0: ax = -ax; t = -t                            # axis runs base -> bullet tip
base = v.mean(0) + ax * t.min() if True else None
t = (R4 - base) @ ax; length = t.max() - t.min(); K = 8.06 / length                 # life size: 80.6 mm overall
d = cen - cen[k]; dd = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1); nb = np.argsort(dd)[1]; b = d[nb] - (d[nb] @ ax) * ax; pitch = np.linalg.norm(b); b /= pitch
n = np.cross(ax, b)
f1 = on_axis(m1, comps(m1['P'], m1['F']), base + ax * (length * 0.4), 0.48)       # its link
rad = np.linalg.norm((R4 - base) - np.outer((R4 - base) @ ax, ax), axis=1).max()
print('round: %d triangles + link %d; %.2f units long -> scale %.3f; case %.1f mm across; belt pitch %.1f mm' % (len(f4), len(f1), length, K, 2 * rad * K * 10, pitch * K * 10))
PAL = {'brass': (176, 146, 68), 'copper': (150, 92, 58), 'steel': (66, 68, 70)}; names = list(PAL); rng = np.random.RandomState(2); T = np.zeros((16, 48, 3), np.uint8)
for i, nm in enumerate(names): T[:, i * 16:(i + 1) * 16] = np.clip(np.array(PAL[nm])[None, None, :] + rng.randint(-5, 6, (16, 16, 1)), 0, 255)
Image.fromarray(T).save(OUT + 'mg42_belt_paint.png'); uv = {nm: ((i + 0.5) / 3, 0.5) for i, nm in enumerate(names)}
def local(P): q = P - base; return np.c_[q @ ax, q @ b, q @ n] * K               # cm: along the round, along the belt, across
tri = []
for m, fs, kind in ((m4, f4, 'round'), (m1, f1, 'steel')):
    Q = local(m['P']); Nn = np.c_[m['N'] @ ax, m['N'] @ b, m['N'] @ n]
    for f in m['F'][fs]:
        col = kind if kind == 'steel' else ('copper' if Q[f][:, 0].mean() > 5.75 else 'brass')
        tri.append((Q[f], Nn[f], col))
old = open(OUT + 'belt.obj').read(); cut = old.find('o rounds'); old = (old[:cut] if cut >= 0 else old).rstrip('\n').split('\n')
nv = sum(1 for l in old if l.startswith('v ')); nt = sum(1 for l in old if l.startswith('vt ')); nn = sum(1 for l in old if l.startswith('vn '))
L = ['o rounds']; faces = []
for r in range(N_ROUNDS):
    for Q, Nn, col in tri:
        ids = []
        for p, nm in zip(Q, Nn):
            g = (BASE_F + p[0], FIRST_L - r * pitch * K - p[1], AXIS_U + p[2]); gn = (nm[0], -nm[1], nm[2])     # along -> F, belt -> toward the gun's right, across -> U
            L.append('v %.6f %.6f %.6f' % (g[0] / 100, g[2] / 100, -g[1] / 100)); L.append('vt %.5f %.5f' % uv[col]); L.append('vn %.4f %.4f %.4f' % (gn[0], gn[2], -gn[1]))
            nv += 1; nt += 1; nn += 1; ids.append('%d/%d/%d' % (nv, nt, nn))
        faces.append('f ' + ' '.join(ids)); faces.append('f ' + ' '.join(ids[::-1]))
open(OUT + 'belt.obj', 'w').write('\n'.join(old + L + ['usemtl mg42_belt_paint.png', 's off'] + faces) + '\n')
print('%d rounds laid: L %.1f .. %.1f, F %.1f .. %.1f, axis U %.1f; %d triangles' % (N_ROUNDS, FIRST_L, FIRST_L - (N_ROUNDS - 1) * pitch * K, BASE_F, BASE_F + 8.06, AXIS_U, len(faces)))
