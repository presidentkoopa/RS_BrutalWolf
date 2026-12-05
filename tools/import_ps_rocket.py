"""import_ps_rocket.py: the Panzerschreck's rocket (RPzB Gr. 4322) from the owner's model
(tools/src_models/panzerschreck_rocket_diakon22789.glb: "Panzerschreck rocket for 3D printing" by diakon22789, Sketchfab, CC-BY 4.0),
replacing rocket.obj, which was the Panzerfaust's warhead stretched to fit.

The source is life size (65.9 cm, 88 mm), 34,000 triangles in 11 turned parts with no texture or colours (a print model).
Each turned part is re-turned here from its own measured profile at 20 sides (the profile is kept to 0.2 mm; only the number of
sides drops), the six fins are kept as modelled on a 2 mm grid, and each part gets a paint colour from a small palette texture
(the colours are ours: olive warhead and motor tube, bare alloy fuze, dark steel collar, fins and nozzle).
Run with python3 -I. Then gen_holds.py, gen_modeldef.py."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
OUT = HERE + '/../pk3/models/rs_bw/panzerschreck/'
j, ms, imgs = load(HERE + '/src_models/panzerschreck_rocket_diakon22789.glb')
AY = 0.0684; SIDES = 20
PAL = {'olive': (74, 82, 52), 'tube': (58, 64, 44), 'alloy': (150, 150, 146), 'steel': (52, 54, 56)}
COL = {0: 'olive', 1: 'olive', 5: 'olive', 6: 'tube', 8: 'tube', 3: 'alloy', 4: 'alloy', 2: 'steel', 7: 'steel', 9: 'steel', 10: 'steel'}
names = list(PAL); rng = np.random.RandomState(4); T = np.zeros((16, 16 * len(names), 3), np.uint8)
for i, n in enumerate(names): T[:, i * 16:(i + 1) * 16] = np.clip(np.array(PAL[n])[None, None, :] + rng.randint(-5, 6, (16, 16, 1)), 0, 255)
Image.fromarray(T).save(OUT + 'ps_rocket_paint.png')
uv = {n: ((i + 0.5) / len(names), 0.5) for i, n in enumerate(names)}

def simplify(pts, tol):                      # Douglas-Peucker on an (x, r) polyline
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; d = b - a; L = np.hypot(*d) + 1e-12
    dist = np.abs(d[0] * (pts[:, 1] - a[1]) - d[1] * (pts[:, 0] - a[0])) / L; k = int(dist.argmax())
    if dist[k] < tol: return np.array([a, b])
    return np.vstack([simplify(pts[:k + 1], tol)[:-1], simplify(pts[k:], tol)])
def profile(P, outer=True):
    x = np.round(P[:, 0] / 0.0005) * 0.0005; r = np.hypot(P[:, 1] - AY, P[:, 2]); xs = np.unique(x)
    rr = np.array([(r[x == v].max() if outer else r[x == v].min()) for v in xs]); return simplify(np.c_[xs, rr], 0.0002)
V = []; VT = []; VN = []; Fc = []
def lathe(prof, col, flip=False, caps=True):
    base = len(V); n = len(prof)
    for i, (x, r) in enumerate(prof):
        j0, j1 = max(i - 1, 0), min(i + 1, n - 1); t = prof[j1] - prof[j0]; nx, nr = -t[1], t[0]; ln = np.hypot(nx, nr) + 1e-12; nx, nr = nx / ln, nr / ln
        if flip: nx, nr = -nx, -nr
        for s in range(SIDES):
            a = 2 * np.pi * s / SIDES; V.append((x, AY + r * np.cos(a), r * np.sin(a))); VN.append((nx, nr * np.cos(a), nr * np.sin(a))); VT.append(uv[col])
    for i in range(n - 1):
        if abs(prof[i][1]) < 1e-5 and abs(prof[i + 1][1]) < 1e-5: continue
        for s in range(SIDES):
            a, b, c, d = base + i * SIDES + s, base + i * SIDES + (s + 1) % SIDES, base + (i + 1) * SIDES + (s + 1) % SIDES, base + (i + 1) * SIDES + s
            Fc.extend([(a, b, c), (a, c, d)] if not flip else [(a, c, b), (a, d, c)])
    if caps:
        for end, sgn in ((0, -1), (n - 1, 1)):
            if prof[end][1] > 0.0015:
                c = len(V); V.append((prof[end][0], AY, 0)); VN.append((sgn, 0, 0)); VT.append(uv[col])
                for s in range(SIDES):
                    a, b = base + end * SIDES + s, base + end * SIDES + (s + 1) % SIDES; Fc.append((c, b, a) if sgn > 0 else (c, a, b))
for i, m in enumerate(ms):
    if i == 7:                                   # the fins: as modelled, on a 2 mm grid, both faces drawn
        key = np.round(m['P'] / 0.002).astype(np.int64); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); base = len(V)
        cen = np.array([m['P'][inv == k].mean(0) for k in range(len(u))])
        for p in cen: V.append(tuple(p)); VN.append((0, 1, 0)); VT.append(uv[COL[i]])
        seen = set()
        for f in inv[m['F']]:
            if len(set(f)) < 3 or tuple(sorted(f)) in seen: continue
            seen.add(tuple(sorted(f))); Fc.append((base + f[0], base + f[1], base + f[2])); Fc.append((base + f[0], base + f[2], base + f[1]))
        continue
    po = profile(m['P']); pin = profile(m['P'], False); hollow = pin[:, 1].min() > 0.006      # the tail ring is a hoop
    lathe(po, COL[i], caps=not hollow)
    if hollow: lathe(pin, COL[i], flip=True, caps=False)
# to the pack's frame: nose at the muzzle end, on the launch tube's axis, where the old rocket's nose was
Vn = np.array(V); nose = Vn[:, 0].min(); NOSE_F, AX_L, AX_U = 3.1, -0.65, 13.8      # the launch tube's own axis (fitted to its wall: radius 4.8 cm; the old rocket sat 2.5 cm low)
G = np.c_[-(Vn[:, 0] - nose) * 100 + NOSE_F, Vn[:, 2] * 100 + AX_L, (Vn[:, 1] - AY) * 100 + AX_U]
L = ['# Panzerschreck rocket by diakon22789 (Sketchfab), CC-BY 4.0; re-turned and painted by tools/import_ps_rocket.py', 'o rocket']
L += ['v %.6f %.6f %.6f' % (g[0] / 100, g[2] / 100, -g[1] / 100) for g in G] + ['vt %.5f %.5f' % t for t in VT] + ['vn %.4f %.4f %.4f' % (-n[0], n[1], -n[2]) for n in VN]
L += ['usemtl ps_rocket_paint.png', 's 1'] + ['f %d/%d/%d %d/%d/%d %d/%d/%d' % (a + 1, a + 1, a + 1, b + 1, b + 1, b + 1, c + 1, c + 1, c + 1) for a, b, c in Fc]
open(OUT + 'rocket.obj', 'w').write('\n'.join(L) + '\n')
print('rocket: %d triangles (source %d), F %.1f..%.1f, %.1f cm long, %.1f cm across' % (len(Fc), sum(len(m['F']) for m in ms), G[:, 0].min(), G[:, 0].max(), G[:, 0].max() - G[:, 0].min(), 2 * np.hypot(G[:, 1] - AX_L, G[:, 2] - AX_U).max()))
open(OUT + 'origin.txt', 'a').write('\nrocket.obj 2026-12-05: RPzB Gr. 4322 from diakon22789\'s print model (CC-BY 4.0, tools/src_models), re-turned at 20 sides and painted by tools/import_ps_rocket.py; it replaces the stretched Panzerfaust warhead.\n')
