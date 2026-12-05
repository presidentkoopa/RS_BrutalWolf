"""import_bar.py: build the BAR from the owner's model (tools/src_models/bar_m1918a2_nielsen.glb:
"Browning M1918A2 BAR" by Connor S. Nielsen, Sketchfab, CC-BY 4.0), replacing the Peanut_Butcher model whose charging
handle was not a separate piece.

The source is 63 connected pieces at 1/17.9 scale, muzzle toward -x, left side toward +z. Writes body.obj, bolt.obj (the
charging handle: the part of the slot piece from the handle forward), carrier.obj (the bolt seen in the ejection port) and
mag.obj, and the colour texture. The bipod is removed. Run with python3 -I. Then gen_holds.py, gen_ports.py, gen_modeldef.py."""
import sys, os, io, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
OUT = HERE + '/../pk3/models/rs_bw/bar/'
j, ms, imgs = load(HERE + '/src_models/bar_m1918a2_nielsen.glb')
P = np.concatenate([m['P'] for m in ms]); off = np.cumsum([0] + [len(m['P']) for m in ms]); F = np.concatenate([m['F'] + off[i] for i, m in enumerate(ms)])
UV = np.concatenate([m['UV'] for m in ms]); N = np.concatenate([m['N'] for m in ms])
K = 121.5 / (P[:, 0].max() - P[:, 0].min())                      # life size: 121.5 cm
# gun frame, cm: F from 30.7 cm ahead of the butt (the hand on the wrist of the stock, as the old BAR), U so the stock and sights sit as before
G = np.c_[-(P[:, 0] - P[:, 0].max()) * K - 30.7, P[:, 2] * K, P[:, 1] * K + 14.45]
G[:, 1] -= np.median(G[:, 1])
def pieces():
    key = np.round(P * 5000).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); par = np.arange(inv.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f in inv[F]:
        a = find(f[0]); par[find(f[1])] = a; par[find(f[2])] = a
    root = np.array([find(x) for x in inv[F[:, 0]]]); return [np.where(root == i)[0] for i in np.unique(root)]
mag = handle = None; rec = None
for fc in pieces():
    v = G[np.unique(F[fc])]; lo, hi = v.min(0), v.max(0)
    if len(fc) > 300 and lo[2] < -9 and hi[2] < 2.5 and lo[0] > 9 and hi[0] < 21 and abs(lo[1]) < 1.2: mag = fc           # the box magazine under the receiver
    if hi[1] > 3.8 and lo[1] > 1.5 and lo[0] < 0 and hi[0] < 15 and hi[2] < 5: slotpiece = fc                              # slot floor + charging handle (left side)
    if len(fc) > 1500: rec = fc
rc = G[np.unique(F[rec])]; G[:, 1] -= (rc[:, 1].min() + rc[:, 1].max()) / 2                                               # receiver on the centre line
sv = G[F[slotpiece]]; hf = slotpiece[(sv[:, :, 0].min(1) > 6.5)]                                                         # the handle: every face wholly ahead of F 6.5
handle = hf; body = np.setdiff1d(np.arange(len(F)), np.concatenate([mag, handle]))
# the bipod comes off (owner 2026-12-05): every piece at the muzzle band that hangs below the barrel or stands out to a side
drop = []
for fc in pieces():
    v = G[np.unique(F[fc])]; lo, hi = v.min(0), v.max(0)
    if lo[0] > 79.0 and hi[0] < 84.0 and (lo[2] < 4.6 or hi[1] > 1.5 or lo[1] < -1.5): drop.append(fc)
drop = np.concatenate(drop); body = np.setdiff1d(body, drop); print('bipod: %d pieces, %d faces removed' % (len(drop) and sum(1 for _ in [0]), len(drop)))
# the bolt (owner 2026-12-05: "build a bolt into it"). The model's ejection port (right wall, F 11.8..19.1, U 5.9..7.0) is a real
# opening with nothing behind it but the barrel's rear end. carrier.obj is a steel block built here that fills the port from just
# inside its rim; the game slides it back out of sight while the gun is cocked and lets it fly forward on each shot.
wall = G[np.unique(F[rec])][:, 1].min(); PORT = (11.86, 19.06, 5.93, 6.98)
hv = G[np.unique(F[handle])]; knob = hv[hv[:, 1] > 2.9]
print('handle %d faces F %.1f..%.1f, knob F %.1f..%.1f L to %.1f U %.1f..%.1f' % (len(handle), hv[:, 0].min(), hv[:, 0].max(), knob[:, 0].min(), knob[:, 0].max(), knob[:, 1].max(), knob[:, 2].min(), knob[:, 2].max()))
# the magazine is modelled only below the receiver: carry its top 3.5 cm up into the well so it is a whole magazine in the hand
mv = np.unique(F[mag]); top = G[mv][:, 2].max(); up = mv[G[mv][:, 2] > top - 0.6]; G[up, 2] += 3.5
m2 = G[mv]; print('magazine F %.1f..%.1f U %.1f..%.1f (%.1f cm tall), %d top points raised' % (m2[:, 0].min(), m2[:, 0].max(), m2[:, 2].min(), m2[:, 2].max(), m2[:, 2].max() - m2[:, 2].min(), len(up)))
def write(name, faces):
    used = np.unique(F[faces]); remap = -np.ones(len(G), int); remap[used] = np.arange(len(used)); V = G[used] / 100.0
    L = ['# Browning M1918A2 BAR by Connor S. Nielsen (Sketchfab), CC-BY 4.0; converted by tools/import_bar.py', 'o ' + name]
    L += ['v %.6f %.6f %.6f' % (v[0], v[2], -v[1]) for v in V] + ['vt %.6f %.6f' % (u[0], 1 - u[1]) for u in UV[used]] + ['vn %.4f %.4f %.4f' % (-n[0], n[1], -n[2]) for n in N[used]]
    L += ['usemtl bar_nielsen.png', 's 1'] + ['f %d/%d/%d %d/%d/%d %d/%d/%d' % (a, a, a, b, b, b, c, c, c) for a, b, c in (remap[F[faces]] + 1)]
    open(OUT + name + '.obj', 'w').write('\n'.join(L) + '\n')
for f in os.listdir(OUT):
    if f.endswith('.obj') or f.endswith('.png'): os.remove(OUT + f)
# The source is a PBR material: its steel is a light grey that a PBR renderer darkens with reflections. This engine draws the
# colour as it is, which gives a bare-aluminium gun, so the metal (the metallic map's blue channel) is taken down to a
# parkerized gunmetal; the wood is left alone.
base = np.asarray(Image.open(io.BytesIO(imgs[0])).convert('RGB')).astype(float); metal = np.asarray(Image.open(io.BytesIO(imgs[1])).convert('RGB')).astype(float)[:, :, 2:3] / 255.0
Image.fromarray(np.clip(base * (1 - 0.55 * metal), 0, 255).astype(np.uint8)).save(OUT + 'bar_nielsen.png')
write('body', body); write('bolt', handle); write('mag', mag)
hu = UV[np.unique(F[handle])].mean(0)                       # a steel texel: the charging handle's
f0, f1, u0, u1 = PORT; l0, l1 = wall + 0.15, 0.6            # outer face 1.5 mm inside the wall
c8 = [(f0, l0, u0), (f1, l0, u0), (f1, l0, u1), (f0, l0, u1), (f0, l1, u0), (f1, l1, u0), (f1, l1, u1), (f0, l1, u1)]
quads = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]
L = ['# BAR bolt, built by tools/import_bar.py (not part of the source model)', 'o carrier'] + ['v %.6f %.6f %.6f' % (p[0] / 100, p[2] / 100, -p[1] / 100) for p in c8]
L += ['vt %.6f %.6f' % (hu[0], 1 - hu[1]), 'vn 0 0 1', 'usemtl bar_nielsen.png', 's off']
for q in quads: L += ['f ' + ' '.join('%d/1/1' % (k + 1) for k in q), 'f ' + ' '.join('%d/1/1' % (k + 1) for k in q[::-1])]
open(OUT + 'carrier.obj', 'w').write('\n'.join(L) + '\n')
print('bolt block F %.2f..%.2f U %.2f..%.2f, outer face L %.2f; travel to clear the port %.3f m' % (f0, f1, u0, u1, l0, (f1 - f0 + 0.4) / 100))
f3 = lambda v: '(%.4f, %.4f, %.4f)' % tuple(np.array(v) / 100.0)
mc = ((m2[:, 0].min() + m2[:, 0].max()) / 2, 0.0)
slot = G[np.unique(F[slotpiece])]; travel = hv[:, 0].min() - (slot[:, 0].min() + 1.5)
print('gun F %.1f..%.1f U %.1f..%.1f' % (G[:, 0].min(), G[:, 0].max(), G[:, 2].min(), G[:, 2].max()))
print('RigMag(%s, (0, 0, 1), 0.07, %s, %s);' % (f3((mc[0], 0, m2[:, 2].max())), f3((mc[0], 0, m2[:, 2].min() + 3.0)), f3((mc[0], 0, m2[:, 2].min()))))
print('RigAction(A_OPEN, %s, (-1, 0, 0), %.3f);' % (f3(((knob[:, 0].min() + knob[:, 0].max()) / 2, knob[:, 1].max() - 0.5, (knob[:, 2].min() + knob[:, 2].max()) / 2)), travel / 100))
open(OUT + 'origin.txt', 'w').write('''Browning M1918A2 BAR by Connor S. Nielsen (Sketchfab), CC-BY 4.0
Supplied by the owner 2026-12-04 (tools/src_models/bar_m1918a2_nielsen.glb), replacing the Peanut_Butcher model (charging handle not a separate piece).
Built by tools/import_bar.py: scaled to 121.5 cm; bolt.obj is the charging handle (left side); the magazine's top is carried 3.5 cm up into the well.
The bipod is removed. carrier.obj is the bolt seen in the ejection port: a steel block built by the script, not part of the source model. gun frame: metres, x forward, y up, z right; origin 30.7 cm ahead of the butt.
''')
