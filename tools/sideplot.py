"""sideplot.py <out.png> weapon... : filled side silhouettes (F right, U up) of every part on a 5 cm grid."""
import sys, glob, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
R = '/home/claude/rs_brutalwolf/pk3/models/rs_bw/'
out, ws = sys.argv[1], sys.argv[2:]
cols = {'body': '#777777'}
pal = ['#e6194b', '#3cb44b', '#4363d8', '#f58231', '#911eb4', '#42d4f4', '#f032e6']
n = len(ws); c = min(n, 3); r = (n + c - 1) // c
fig, axs = plt.subplots(r, c, figsize=(12 * c, 6 * r), squeeze=False)
for ax, w in zip(axs.flat, ws):
    parts = sorted(f for f in glob.glob(R + w + '/*.obj') if not f.endswith('_w.obj'))
    parts.sort(key=lambda f: 0 if f.endswith('body.obj') else 1)
    k = 0
    for f in parts:
        V = []; T = []
        for l in open(f, encoding='latin-1'):
            if l.startswith('v '):
                x, y, z = map(float, l.split()[1:4]); V.append((x, y))
            elif l.startswith('f '):
                T.append([int(t.split('/')[0]) - 1 for t in l.split()[1:4]])
        V = np.array(V); name = os.path.basename(f)[:-4]
        col = cols.get(name) or pal[k % len(pal)]
        if name != 'body': k += 1
        ax.add_collection(PolyCollection(V[np.array(T)], facecolor=col, edgecolor='none', alpha=0.85 if name == 'body' else 0.9, label=name))
    ax.autoscale(); ax.set_aspect('equal'); ax.set_title(w, fontsize=18)
    ax.xaxis.set_major_locator(plt.MultipleLocator(0.05)); ax.yaxis.set_major_locator(plt.MultipleLocator(0.05))
    ax.grid(True, lw=0.5); ax.tick_params(labelsize=7, rotation=90); ax.legend(fontsize=10, loc='upper right')
for ax in axs.flat[n:]: ax.axis('off')
plt.tight_layout(); plt.savefig(out, dpi=60)
