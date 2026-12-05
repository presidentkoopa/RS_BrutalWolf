"""islands.py: the connected pieces of a gun's body.obj (source parts merged into the body are still separate islands).
  python3 tools/islands.py <dir> [out.png]          list the islands (gun frame cm, F L U) and draw the biggest ones, coloured
  import islands; islands.cut(dir, [ids], 'slide')  move those islands out of body.obj into <name>.obj"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wtable import R
import handview as H
COL = [(230, 80, 80), (80, 200, 90), (90, 140, 255), (240, 200, 60), (220, 110, 230), (70, 220, 220), (250, 150, 60), (160, 160, 255), (190, 230, 120), (255, 130, 170),
       (130, 110, 240), (120, 200, 160), (220, 180, 140), (170, 90, 90), (90, 170, 90), (90, 90, 170)]
def read(path):
    L = open(path, encoding='latin-1').read().split('\n'); V = []; F = []		# F: (line index, [vertex ids])
    for i, l in enumerate(L):
        if l.startswith('v '): p = l.split(); V.append((float(p[1]), float(p[2]), float(p[3])))
        elif l.startswith('f '): F.append((i, [int(x.split('/')[0]) - 1 for x in l.split()[1:]]))
    return L, np.array(V), F
def islands(path, weld=4):
    L, V, F = read(path)
    key = {}; rep = np.zeros(len(V), int)
    for i, v in enumerate(np.round(V, weld)): rep[i] = key.setdefault(tuple(v), i)
    par = list(range(len(V)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for _, f in F:
        r0 = find(rep[f[0]])
        for x in f[1:]:
            rx = find(rep[x])
            if rx != r0: par[rx] = r0
    comp = {}
    for k, (_, f) in enumerate(F): comp.setdefault(find(rep[f[0]]), []).append(k)
    out = sorted(comp.values(), key=len, reverse=True)
    return L, V, F, out
def flu(V): return np.stack([V[:, 0] * 100, -V[:, 2] * 100, V[:, 1] * 100], 1)
def cut(d, ids, name, path=None):
    """move islands `ids` (as listed by this tool) from body.obj to <name>.obj; vt / vn lines are shared, so both files keep them all"""
    path = path or R + d + '/body.obj'; L, V, F, isl = islands(path)
    take = set(k for i in ids for k in isl[i]); lines = set(F[k][0] for k in take)
    body = [l for i, l in enumerate(L) if i not in lines]
    part = [l for i, l in enumerate(L) if not l.startswith('f ') or i in lines]
    part = [('o ' + name) if l.startswith('o ') else l for l in part]
    open(path, 'w').write('\n'.join(body)); open(R + d + '/' + name + '.obj', 'w').write('\n'.join(part))
    vs = np.array(sorted(set(v for k in take for v in F[k][1]))); P = flu(V[vs])
    return P.min(0), P.max(0), len(take)
if __name__ == '__main__':
    d = sys.argv[1]; L, V, F, isl = islands(R + d + '/body.obj'); G = flu(V); ms = []
    print('%s: %d faces, %d islands' % (d, len(F), len(isl)))
    for i, c in enumerate(isl[:int(os.environ.get('N', 40))]):
        vs = np.array(sorted(set(v for k in c for v in F[k][1]))); P = G[vs]
        print('  #%-3d %6d faces  F %6.1f..%6.1f  L %5.1f..%5.1f  U %5.1f..%5.1f  %s' % (i, len(c), P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max(),
              '(colour %d)' % (i % len(COL)) if i < 16 else ''))
        tri = []
        for k in c:
            f = F[k][1]
            for j in range(1, len(f) - 1): tri.append((f[0], f[j], f[j + 1]))
        ms.append((G, np.array(tri), COL[i % len(COL)] if i < 16 else (120, 120, 120)))
    if len(sys.argv) > 2 and os.environ.get('ZOOM'):
        f0, f1, u0, u1 = [float(x) for x in os.environ['ZOOM'].split(',')]; box = max(f1 - f0, u1 - u0) / 2 * 1.05
        H.sheet(ms, sys.argv[2], d + ' zoom: islands 0..15 = red green blue yellow magenta cyan orange lilac lime pink violet teal tan maroon dkgreen navy', views=('side (from the left)', 'top', 'side (from the right)'), box=box, px=330 / box, centre=((f0 + f1) / 2, 0, (u0 + u1) / 2))
    elif len(sys.argv) > 2:
        allv = G; box = max(np.abs(allv).max() * 1.02, 20)
        H.sheet(ms, sys.argv[2], d + ': body islands 0..15 coloured (red green blue yellow magenta cyan orange ...)', views=('side (from the left)', 'top', 'side (from the right)'), box=box, px=330 / box, centre=((allv[:, 0].min() + allv[:, 0].max()) / 2, 0, (allv[:, 2].min() + allv[:, 2].max()) / 2))
