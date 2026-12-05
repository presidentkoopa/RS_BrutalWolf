"""import_k98clip.py: the Kar98k's ammunition, a five-round stripper clip, from the owner's model
(tools/src_models/kar98k_snellman.glb: "Kar98k Mauser Karabiner 98k bolt action rifle" by Harri Snellman, Sketchfab, CC-BY 4.0).
Replaces round.obj (which was the revolver's cartridge). The clip stands in the receiver's clip guide, rounds pointing at
the muzzle, stacked upward from the loading port; scaled so each cartridge is its real 80.6 mm. Run with python3 -I."""
import sys, os, io, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbload import load
from PIL import Image
OUT = HERE + '/../pk3/models/rs_bw/kar98k/'
j, ms, imgs = load(HERE + '/src_models/kar98k_snellman.glb')
clip, rounds, single = ms[0], ms[1], ms[3]
K = 8.06 / ((single['P'][:, 0].max() - single['P'][:, 0].min()) * 100)        # source -> life size
A = np.concatenate([clip['P'], rounds['P']]) * 100
x0, y0, zc = rounds['P'][:, 0].min() * 100, A[:, 1].min(), (A[:, 2].min() + A[:, 2].max()) / 2
PORT = (9.0, 8.5)        # cm: the rounds' bases 9 cm ahead of the grip, the lowest round at the loading port's height
def conv(Q): Q = Q * 100; return np.c_[(Q[:, 0] - x0) * K + PORT[0], (Q[:, 1] - y0) * K + PORT[1], (Q[:, 2] - zc) * K] / 100.0
L = ['# Kar98k stripper clip by Harri Snellman (Sketchfab), CC-BY 4.0; converted by tools/import_k98clip.py', 'o round']; nv = 0
for m in (clip, rounds):
    V = conv(m['P']); L += ['v %.6f %.6f %.6f' % tuple(v) for v in V] + ['vt %.6f %.6f' % (u[0], 1 - u[1]) for u in m['UV']] + ['vn %.4f %.4f %.4f' % tuple(n) for n in m['N']]
    L += ['usemtl kar98k_snellman.png', 's 1'] + ['f %d/%d/%d %d/%d/%d %d/%d/%d' % (a, a, a, b, b, b, c, c, c) for a, b, c in (m['F'] + nv + 1)]; nv += len(V)
open(OUT + 'round.obj', 'w').write('\n'.join(L) + '\n')
Image.open(io.BytesIO(imgs[0])).convert('RGB').save(OUT + 'kar98k_snellman.png')
if os.path.exists(OUT + 'revolver357_revolver_albedo.png'): os.remove(OUT + 'revolver357_revolver_albedo.png')
V = conv(np.concatenate([clip['P'], rounds['P']])) * 100
print('scale %.3f; clip of rounds F %.1f..%.1f U %.1f..%.1f width %.1f cm' % (K, V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].max() - V[:, 2].min()))
open(OUT + 'origin.txt', 'a').write('\nround.obj 2026-12-04: now a five-round stripper clip from Harri Snellman\'s Kar98k (CC-BY 4.0, tools/src_models/kar98k_snellman.glb), tools/import_k98clip.py\n')
