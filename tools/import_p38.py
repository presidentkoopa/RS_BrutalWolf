"""import_p38.py: build the Walther P38 from the owner's model (tools/src_models/walther_p38_cgenesis.glb:
"Walther P38" by CGenesis, Sketchfab, CC-BY 4.0, https://sketchfab.com/3d-models/walther-p38-1ac10334fe70472880ec3f60a09d763a).

The source is one gun mesh (30 connected pieces), a magazine, its column of rounds and a loose cartridge, 1.64x life size,
with the left-side controls (safety, slide stop, take-down lever, lanyard loop) on the model's right: it is mirrored here.
Writes body.obj / slide.obj / mag.obj and the two colour textures into pk3/models/rs_bw/waltherp38 and prints the rig numbers.
Run with python3 -I. Then gen_holds.py, gen_modeldef.py."""
import sys, os, io, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
SRC = HERE + '/src_models/walther_p38_cgenesis.glb'; OUT = HERE + '/../pk3/models/rs_bw/waltherp38/'
SLIDE = None    # filled below from piece boxes
j, ms, imgs = load(SRC)
gun, mag, rounds = ms[0], ms[1], ms[3]

def pieces(P, F):
    key = np.round(P * 20000).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); par = np.arange(inv.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f in inv[F]:
        a = find(f[0]); par[find(f[1])] = a; par[find(f[2])] = a
    root = np.array([find(x) for x in inv[F[:, 0]]]); ids = np.unique(root); return [np.where(root == i)[0] for i in ids]

# ---- the slide: pieces chosen by where they are on the real pistol (source centimetres x 100: x to the muzzle, y up) ----
P = gun['P'] * 100.0; F = gun['F']; slide_faces = []; names = []
for fc in pieces(P, F):
    v = P[np.unique(F[fc])]; lo, hi = v.min(0), v.max(0); n = len(fc); c = (lo + hi) / 2
    is_slide = (
        (n > 3000 and lo[1] > 8.5 and hi[0] < 8)                                # the slide itself
        or (lo[1] > 10.2 and hi[0] < 7.6 and lo[0] > -16.0 and hi[0] < 7.6 and not (lo[0] < -13.6 and hi[0] < -13.0))   # sights, safety, top cover, extractor, rails
    )
    if lo[0] > -17 and hi[0] < -13.6 and lo[1] > 9.8 and n > 900: is_slide = False   # the hammer
    if lo[0] < -2.0 and hi[0] > 17.0: is_slide = False                              # the barrel
    if lo[0] > 16.5: is_slide = False                                               # muzzle cap
    if is_slide: slide_faces.append(fc); names.append('%d tris x %.1f..%.1f y %.1f..%.1f' % (n, lo[0], hi[0], lo[1], hi[1]))
slide_faces = np.concatenate(slide_faces); body_faces = np.setdiff1d(np.arange(len(F)), slide_faces)
print('slide pieces:'); [print('   ' + s) for s in names]

# ---- seat the magazine: its front edge along the frame's front strap, base plate under the frame ----
def edge(Pm, lo, hi, front=True):
    ys = np.arange(lo, hi, 1.0); xs = []
    for y in ys:
        s = Pm[(Pm[:, 1] >= y) & (Pm[:, 1] < y + 1) & (np.abs(Pm[:, 2]) < 0.9)]; xs.append(s[:, 0].max() if front else s[:, 0].min())
    return np.polyfit(ys + 0.5, xs, 1)       # x = k*y + b
M = mag['P'] * 100.0; Rn = rounds['P'] * 100.0
km, bm = edge(M, -11.5, -5.5)
frame = P[np.unique(F[body_faces])]; inner = frame[(np.abs(frame[:, 2]) < 0.9) & (frame[:, 0] < -5.0)]     # the well's front wall, not the trigger
fy = np.array([-7.5, 5.2]); fx = np.array([inner[(inner[:, 1] > -8) & (inner[:, 1] < -6.5)][:, 0].max(), inner[(inner[:, 1] > 4.8) & (inner[:, 1] < 5.6)][:, 0].max()])
kf = (fx[1] - fx[0]) / (fy[1] - fy[0]); a = np.arctan(km) - np.arctan(kf); ca, sa = np.cos(a), np.sin(a)
Rz = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
M2 = M @ Rz.T; R2 = Rn @ Rz.T
k2, b2 = edge(M2, M2[:, 1].min() + 5, M2[:, 1].min() + 11)
grip_bottom = -7.5                                   # the grips' lower edge (source cm)
dy = (grip_bottom - 0.25) - M2[:, 1].min()           # base plate just proud of the grip, as on the pistol
# after the lift, the edge line is x = k2*(y - dy) + b2; the strap is x = kf*(y - fy0) + fx0; match them at mid grip, 0.12 behind
ym = -1.0; dx = (kf * (ym - fy[0]) + fx[0] - 0.12) - (k2 * (ym - dy) + b2)
zc = -(M2[:, 2].max() + M2[:, 2].min()) / 2
T = np.array([dx, dy, zc]); M2 += T; R2 += T
print('magazine: turned %.1f deg, moved %s; top y %.2f, slide underside y %.2f' % (np.degrees(a), T.round(2), M2[:, 1].max(), P[np.unique(F[slide_faces])][:, 1].min()))

# ---- to the pack's frame: metres, x forward, y up, z right; life size; origin in the grip ----
K = 21.6 / (P[:, 0].max() - P[:, 0].min())
S = P[np.unique(F[slide_faces])]; rail_y = S[:, 1].min()
grips = P[(P[:, 1] > 0.6) & (P[:, 1] < 1.6)]; back_x = grips[:, 0].min()
U0 = 4.6; F0 = -2.3          # slide underside 4.6 cm above the controller, backstrap 2.3 cm behind it (as the Colt / Luger)
def conv(Q): return np.c_[(Q[:, 0] - back_x) * K + F0, (Q[:, 1] - rail_y) * K + U0, -Q[:, 2] * K] / 100.0
def write(name, items):
    L = ['# Walther P38 by CGenesis (Sketchfab), CC-BY 4.0; converted by tools/import_p38.py', 'o ' + name]; nv = 0
    for Q, Fc, UV, N, tex in items:
        used = np.unique(Fc); remap = -np.ones(len(Q), int); remap[used] = np.arange(len(used)); V = conv(Q[used])
        L += ['v %.6f %.6f %.6f' % tuple(v) for v in V]
        L += ['vt %.6f %.6f' % (u[0], 1 - u[1]) for u in UV[used]]
        L += ['vn %.4f %.4f %.4f' % (n[0], n[1], -n[2]) for n in N[used]]
        L += ['usemtl ' + tex, 's 1']
        for f in Fc: a, b, c = remap[f] + nv + 1; L.append('f %d/%d/%d %d/%d/%d %d/%d/%d' % (a, a, a, c, c, c, b, b, b))   # mirrored: winding reversed
        nv += len(used)
    open(OUT + name + '.obj', 'w').write('\n'.join(L) + '\n')
for f in os.listdir(OUT):
    if f.endswith('.obj') or f.endswith('.png'): os.remove(OUT + f)
Image.open(io.BytesIO(imgs[0])).convert('RGB').save(OUT + 'waltherp38_gun.png'); Image.open(io.BytesIO(imgs[3])).convert('RGB').save(OUT + 'waltherp38_mag.png')
write('body', [(P, F[body_faces], gun['UV'], gun['N'], 'waltherp38_gun.png')])
write('slide', [(P, F[slide_faces], gun['UV'], gun['N'], 'waltherp38_gun.png')])
write('mag', [(M2, mag['F'], mag['UV'], mag['N'] @ Rz.T, 'waltherp38_mag.png'), (R2, rounds['F'], rounds['UV'], rounds['N'] @ Rz.T, 'waltherp38_mag.png')])

# ---- rig numbers (gun frame: metres, F forward, L left, U up) ----
g = lambda q: np.array([(q[0] - back_x) * K + F0, q[2] * K, (q[1] - rail_y) * K + U0]) / 100.0
rail = np.array([kf, 0, 1.0]); rail /= np.linalg.norm(rail)
body_m = M2[np.abs(M2[:, 2]) <= 1.1]; ytop = body_m[:, 1].max(); ybot = M2[:, 1].min()
cx = lambda y: ((k2 * (y - dy) + b2 + dx) + (edge(M2, ybot + 5, ybot + 11, False)[0] * y + edge(M2, ybot + 5, ybot + 11, False)[1])) / 2
top = g((cx(ytop), ytop, 0)); bot = g((cx(ybot), ybot, 0)); grab = bot + rail * 0.022
f3 = lambda v: '(%.4f, %.4f, %.4f)' % tuple(v)
print('scale %.4f; gun %.1f cm long, %.1f cm tall; magazine %.1f cm' % (K, 21.6, (P[:, 1].max() - min(P[:, 1].min(), M2[:, 1].min())) * K, np.linalg.norm(top - bot) * 100))
print('RigMag(%s, (%.3f, 0, %.3f), %.3f, %s, %s);' % (f3(top), rail[0], rail[2], 0.06, f3(grab), f3(bot)))
sr = S[(S[:, 0] < -11.5)]; print('RigAction(A_CLOSED, %s, (-1, 0, 0), 0.0395);' % f3(g((-13.0, sr[:, 1].max() - 0.8, 0))))
print('muzzle', f3(g((P[:, 0].max(), 12.0, 0))), 'slide F %.3f..%.3f' % (g((S[:, 0].min(), 0, 0))[0], g((S[:, 0].max(), 0, 0))[0]))
