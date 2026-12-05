"""straighten.py: turn a crooked gun upright in the hand frame (all its OBJ parts together, about the grip origin).
  python3 tools/straighten.py <dir> fit                 print the roll / yaw / left-shift that makes the gun mirror-symmetric
  python3 tools/straighten.py <dir> apply ROLL YAW PITCH SHIFT_F SHIFT_L SHIFT_U   (degrees, cm) and log it in origin.txt
  python3 tools/straighten.py <dir> view out.png        side / top / behind of all parts
Gun frame: F forward, L left, U up. Roll is about F, yaw about U, pitch about L. Run gen_holds + gen_modeldef afterwards."""
import sys, os, glob, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wtable import R
import handview as H
def parts(d): return [f for f in sorted(glob.glob(R + d + '/*.obj')) if not f.endswith('_w.obj') and not f.endswith('_h.obj')]
def rot(roll, yaw, pitch):
    a, b, c = (math.radians(x) for x in (roll, yaw, pitch))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(c), 0, -math.sin(c)], [0, 1, 0], [math.sin(c), 0, math.cos(c)]])
    return Rz @ Ry @ Rx
def allv(d):
    return np.concatenate([H.obj_flu(f)[0] for f in parts(d)])
def fit(d):
    from scipy.spatial import cKDTree
    from scipy.optimize import minimize
    V = allv(d)
    if len(V) > 7000: V = V[np.random.RandomState(0).choice(len(V), 7000, replace=False)]
    def asym(p):
        W = V @ rot(p[0], p[1], 0).T - [0, p[2], 0]; return float(np.mean(cKDTree(W).query(W * [1, -1, 1])[0]))
    best = (asym([0, 0, 0]), (0, 0, 0)); a0 = best[0]
    for r0 in (0, -10, 10, -25, 25, 90, -90):
        for y0 in (0, -5, 5, -25, 25):
            r = minimize(asym, [r0, y0, 0], method='Nelder-Mead', options=dict(xatol=0.05, fatol=1e-4, maxiter=200))
            if r.fun < best[0]: best = (r.fun, tuple(r.x))
    print('%s: asymmetry %.2f cm as is -> %.2f at roll %.1f yaw %.1f, then shift left by %.1f cm' % (d, a0, best[0], best[1][0], best[1][1], -best[1][2]))
    return best[1]
def apply(d, roll, yaw, pitch, sF, sL, sU):
    M = rot(roll, yaw, pitch); t = np.array([sF, sL, sU]) / 100.0
    for f in parts(d):
        out = []
        for l in open(f, encoding='latin-1').read().split('\n'):
            if l.startswith('v ') or l.startswith('vn '):
                p = l.split(); g = np.array([float(p[1]), -float(p[3]), float(p[2])]); g = M @ g + (t if p[0] == 'v' else 0)
                out.append('%s %.6f %.6f %.6f' % (p[0], g[0], g[2], -g[1]) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
            else: out.append(l)
        open(f, 'w').write('\n'.join(out))
    open(R + d + '/origin.txt', 'a').write('\nstraighten.py: roll %.2f yaw %.2f pitch %.2f deg, shift F %.2f L %.2f U %.2f cm\n' % (roll, yaw, pitch, sF, sL, sU))
def mirror(d, only=None):
    """flip left-right about L = 0 (a source model that was built mirrored); face winding is reversed to keep normals out"""
    for f in parts(d):
        if only and os.path.basename(f)[:-4] not in only: continue
        out = []
        for l in open(f, encoding='latin-1').read().split('\n'):
            if l.startswith('v ') or l.startswith('vn '):
                p = l.split(); out.append('%s %s %s %.6f' % (p[0], p[1], p[2], -float(p[3])) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
            elif l.startswith('f '):
                p = l.split(); out.append('f ' + ' '.join(reversed(p[1:])))
            else: out.append(l)
        open(f, 'w').write('\n'.join(out))
    open(R + d + '/origin.txt', 'a').write('\nstraighten.py: mirrored left-right %s\n' % (only or 'all parts'))
def move_part(d, part, sF, sL, sU):
    f = R + d + '/' + part + '.obj'; out = []
    for l in open(f, encoding='latin-1').read().split('\n'):
        if l.startswith('v '):
            p = l.split(); out.append('v %.6f %.6f %.6f' % (float(p[1]) + sF / 100, float(p[2]) + sU / 100, float(p[3]) - sL / 100) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
        else: out.append(l)
    open(f, 'w').write('\n'.join(out))
    open(R + d + '/origin.txt', 'a').write('\nstraighten.py: part %s moved F %.2f L %.2f U %.2f cm\n' % (part, sF, sL, sU))
def view(d, out):
    ms = []
    for f in parts(d):
        v, t = H.obj_flu(f); ms.append((v, t, (125, 105, 85) if f.endswith('body.obj') else (175, 175, 195)))
    A = np.concatenate([m[0] for m in ms]); box = max(np.abs(A).max() * 1.02, 20)
    H.sheet(ms, out, d + ' (ring = controller)', views=('side (from the left)', 'top', 'behind'), box=box, px=300 / box, centre=(0, 0, 0))
if __name__ == '__main__':
    d, cmd = sys.argv[1], sys.argv[2]
    if cmd == 'fit': fit(d)
    elif cmd == 'apply': apply(d, *[float(x) for x in sys.argv[3:9]])
    elif cmd == 'view': view(d, sys.argv[3])
