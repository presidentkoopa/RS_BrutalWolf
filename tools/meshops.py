"""meshops.py: surgery on the exported gun parts.
  move_islands(dir, src, dst, ids)   move connected pieces (ids as tools/islands.py lists them for <src>.obj) into <dst>.obj
  turn_part(dir, part, yaw)          turn one part about the vertical through its own centre (degrees, + = to the left)
  scale_gun(dir, k)                  scale every part about the grip (the controller origin)"""
import sys, os, glob, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wtable import R
import islands as I
def log(d, s): open(R + d + '/origin.txt', 'a').write('\nmeshops.py: ' + s + '\n')
def move_islands(d, src, dst, ids):
    ps, pd = R + d + '/' + src + '.obj', R + d + '/' + dst + '.obj'
    L, V, F, isl = I.islands(ps); take = sorted(k for i in ids for k in isl[i]); lines = set(F[k][0] for k in take)
    vt = [l for l in L if l.startswith('vt ')]; vn = [l for l in L if l.startswith('vn ')]; v = [l for l in L if l.startswith('v ')]
    D = open(pd, encoding='latin-1').read().split('\n'); D = [l for l in D if l.strip()]
    nv, nt, nn = (sum(1 for l in D if l.startswith(p)) for p in ('v ', 'vt ', 'vn '))
    mv, mt, mn = {}, {}, {}; add_v, add_t, add_n, add_f = [], [], [], []
    for i in sorted(lines):
        out = []
        for x in L[i].split()[1:]:
            a = (x.split('/') + ['', ''])[:3]
            iv = mv.setdefault(int(a[0]), len(mv)); s = str(nv + iv + 1)
            it = mt.setdefault(int(a[1]), len(mt)) if a[1] else None; inn = mn.setdefault(int(a[2]), len(mn)) if a[2] else None
            out.append(s + ('/' + (str(nt + it + 1) if it is not None else '') + ('/' + str(nn + inn + 1) if inn is not None else '') if (it is not None or inn is not None) else ''))
        add_f.append('f ' + ' '.join(out))
    for k, _ in sorted(mv.items(), key=lambda t: t[1]): add_v.append(v[k - 1])
    for k, _ in sorted(mt.items(), key=lambda t: t[1]): add_t.append(vt[k - 1])
    for k, _ in sorted(mn.items(), key=lambda t: t[1]): add_n.append(vn[k - 1])
    open(pd, 'w').write('\n'.join(D + add_v + add_t + add_n + add_f) + '\n')
    open(ps, 'w').write('\n'.join(l for i, l in enumerate(L) if i not in lines))
    log(d, 'islands %s of %s.obj moved into %s.obj (%d faces)' % (ids, src, dst, len(add_f))); return len(add_f)
def _xf(path, fn, fnn=None):
    out = []
    for l in open(path, encoding='latin-1').read().split('\n'):
        if l.startswith('v ') or (l.startswith('vn ') and fnn):
            p = l.split(); g = np.array([float(p[1]), -float(p[3]), float(p[2])]); g = fn(g) if p[0] == 'v' else fnn(g)
            out.append('%s %.6f %.6f %.6f' % (p[0], g[0], g[2], -g[1]) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
        else: out.append(l)
    open(path, 'w').write('\n'.join(out))
def turn_part(d, part, yaw):
    import handview as H
    v, f = H.obj_flu(R + d + '/' + part + '.obj'); P = v[np.unique(f)] / 100; c = (P.min(0) + P.max(0)) / 2; a = math.radians(yaw)
    M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    _xf(R + d + '/' + part + '.obj', lambda g: c + M @ (g - c), lambda n: M @ n); log(d, 'part %s turned %.0f degrees about the vertical through its centre' % (part, yaw))
def scale_gun(d, k):
    for f in glob.glob(R + d + '/*.obj'):
        if f.endswith('_w.obj') or f.endswith('_h.obj'): continue
        _xf(f, lambda g: g * k)
    log(d, 'every part scaled x%.3f about the grip' % k)
