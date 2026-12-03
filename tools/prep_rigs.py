"""prep_rigs.py [weapon ...]
Final mesh prep for the HUD rigs, in gun coordinates (F forward, L left, U up, metres):
  copy   : bring a part from another weapon (+ its textures)
  fix    : rotate (deg about F/L/U through the part's centre) and/or translate a part
  merge  : fold static parts into body.obj (one layer fewer)
  drop   : delete parts that are not used
  grip   : re-seat every part so the grip is the origin
Idempotent per weapon: writes origin.txt and skips weapons that have it."""
import sys, os, re, glob, shutil, math
R = '/home/claude/rs_brutalwolf/pk3/models/rs_bw/'

CFG = {
 'colt1911':   dict(grip=(-0.065, 0, -0.005), merge=['hammer'], merge_into={'barrel': 'slide', 'rounds': 'mag'}),
 'waltherp38': dict(grip=(-0.045, 0, -0.02), drop=['round'], fix={'mag': dict(rotFU=47.5, top_to=((0.276, 0, 0.961), (-0.03, 0, 0.03)))}),
 'lugerp08':   dict(grip=(-0.065, 0, -0.01), merge=['trigger'], merge_into={'rounds': 'mag'}),
 'revolver357':dict(grip=(-0.07, 0, -0.03)),
 'thompsonm1a1':dict(grip=(-0.045, 0, -0.03)),
 'ppsh41':     dict(grip=(-0.10, 0, 0.0), merge_into={'round': 'drum'}),
 'stg44':      dict(grip=(-0.16, 0, -0.04), merge=['trigger']),
 'fg42':       dict(grip=(-0.20, 0, -0.05), merge=['bipod', 'trigger']),
 'bar':        dict(grip=(-0.30, 0, -0.02), merge=['handle', 'trigger'], fix={'mag': dict(move=(0, -0.26, 0))}),
 'g43':        dict(grip=(-0.24, 0, -0.02)),
 'm1garand':   dict(grip=(-0.25, 0, -0.03), fix={'clip': dict(move=(0, 0, -0.075))}),
 'kar98k':     dict(grip=(-0.25, 0, -0.02), copy={'round': ('revolver357', 'round', dict(move=(-0.12, 0, -0.03)))}),
 'mg42':       dict(grip=(-0.28, 0, -0.05), merge=['cover'], copy={'belt': ('gatling', 'mag', dict(move=(-0.3015, 0.0085, 0.109)))}),
 'aa12':       dict(grip=(-0.10, 0, -0.06), merge=['bolt', 'magrelease'], drop=['drum', 'shell'], fix={'mag': dict(rotFU=90, top_to=((0, 0, 1), (0.01, 0, 0.02)))}),
 'auto5':      dict(grip=(-0.24, 0, -0.03), merge=['boltcatch', 'trigger']),
 'trenchgun':  dict(grip=(-0.17, 0, -0.03), merge=['hammer', 'trigger']),
 'm30':        dict(grip=(-0.05, 0, -0.01), merge=['release', 'trigger'], copy={'shell': ('trenchgun', 'shell', dict(move=(0.12, 0, 0.08)))}),
 'gatling':    dict(grip=(-0.15, 0, -0.03), merge=['mag', 'lid', 'round']),
 'panzerfaust':dict(grip=(0.0, 0, -0.06), merge=['sight']),
 'panzerschreck':dict(grip=(-0.06, 0, -0.12), copy={'rocket': ('panzerfaust', 'warhead', dict(move=(-0.861, -0.027, 0.025)))}),
 'flammenwerfer':dict(grip=(-0.37, 0, -0.08), drop=['pack']),
 'teslagewehr':dict(grip=(-0.12, 0, -0.08), merge=['trigger']),
 'knife':      dict(grip=(-0.08, 0, 0.0), drop=['scabbard']),
 'axe':        dict(grip=(-0.15, 0, -0.09)),
 'spearofdestiny':dict(grip=(-0.30, 0, 0.0)),
}

def read(p):
    return open(p, encoding='latin-1').read().split('\n')

def verts(L):
    return [(float(l.split()[1]), -float(l.split()[3]), float(l.split()[2])) for l in L if l.startswith('v ')]  # gun F,L,U

def mapv(L, fn):
    out = []
    for l in L:
        if l.startswith('v '):
            p = l.split(); F, Lf, U = fn((float(p[1]), -float(p[3]), float(p[2])))
            out.append('v %.6f %.6f %.6f' % (F, U, -Lf))
        elif l.startswith('vn '):
            p = l.split(); out.append(l)  # normals fixed below when rotating
        else:
            out.append(l)
    return out

def rotmat(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'F': return ((1, 0, 0), (0, c, -s), (0, s, c))
    if axis == 'L': return ((c, 0, s), (0, 1, 0), (-s, 0, c))
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))

def mul(M, v):
    return tuple(sum(M[i][j] * v[j] for j in range(3)) for i in range(3))

def rotate_lines(L, M, ctr):
    out = []
    for l in L:
        if l.startswith('v '):
            p = l.split(); g = (float(p[1]) - ctr[0], -float(p[3]) - ctr[1], float(p[2]) - ctr[2]); r = mul(M, g)
            out.append('v %.6f %.6f %.6f' % (r[0] + ctr[0], r[2] + ctr[2], -(r[1] + ctr[1])))
        elif l.startswith('vn '):
            p = l.split(); g = (float(p[1]), -float(p[3]), float(p[2])); r = mul(M, g)
            out.append('vn %.4f %.4f %.4f' % (r[0], r[2], -r[1]))
        else:
            out.append(l)
    return out

def bbox(L):
    V = verts(L)
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]
    return lo, hi, [(lo[i] + hi[i]) / 2 for i in range(3)]

def apply_fix(L, fx):
    if 'rot' in fx:
        ax, deg = fx['rot']; L = rotate_lines(L, rotmat(ax, deg), bbox(L)[2])
    if 'rotFU' in fx:
        a = math.radians(fx['rotFU']); c, sn = math.cos(a), math.sin(a)
        M = ((c, 0, -sn), (0, 1, 0), (sn, 0, c))	# counter-clockwise in the F-U plane (F towards U)
        L = rotate_lines(L, M, bbox(L)[2])
    if 'top_to' in fx:
        d, tgt = fx['top_to']; V = verts(L)
        top = max(V, key=lambda p: p[0] * d[0] + p[1] * d[1] + p[2] * d[2])
        cx = bbox(L)[2]
        # keep the part centred across the axis: move the axis-extreme point's depth, centre the rest
        t = [tgt[i] - (top[i] if d[i] else cx[i]) for i in range(3)]
        if abs(d[0]) > 0 and abs(d[2]) > 0:
            # slanted axis: place the top end's centre (mean of verts near the top) on the target
            proj = [p[0] * d[0] + p[1] * d[1] + p[2] * d[2] for p in V]; m = max(proj)
            near = [p for p, q in zip(V, proj) if q > m - 0.01]
            ctr = [sum(p[i] for p in near) / len(near) for i in range(3)]
            t = [tgt[i] - ctr[i] for i in range(3)]
        L = mapv(L, lambda p: (p[0] + t[0], p[1] + t[1], p[2] + t[2]))
    if 'center_to' in fx:
        c = bbox(L)[2]; t = [fx['center_to'][i] - c[i] for i in range(3)]
        L = mapv(L, lambda p: (p[0] + t[0], p[1] + t[1], p[2] + t[2]))
    if 'move' in fx:
        t = fx['move']; L = mapv(L, lambda p: (p[0] + t[0], p[1] + t[1], p[2] + t[2]))
    return L

def merge(A, B):
    nv = sum(1 for l in A if l.startswith('v ')); nt = sum(1 for l in A if l.startswith('vt ')); nn = sum(1 for l in A if l.startswith('vn '))
    def fix_face(l):
        out = ['f']
        for t in l.split()[1:]:
            q = t.split('/')
            q[0] = str(int(q[0]) + nv)
            if len(q) > 1 and q[1]: q[1] = str(int(q[1]) + nt)
            if len(q) > 2 and q[2]: q[2] = str(int(q[2]) + nn)
            out.append('/'.join(q))
        return ' '.join(out)
    return A + [fix_face(l) if l.startswith('f ') else l for l in B if not l.startswith(('mtllib', 'o '))]

def write(p, L):
    open(p, 'w').write('\n'.join(L))

def textures_of(L):
    return {l.split(None, 1)[1].strip() for l in L if l.startswith('usemtl')}

def run(w):
    d = R + w + '/'
    if os.path.exists(d + 'origin.txt'): print(w, 'already prepared'); return
    c = CFG[w]
    for name, (sw, sp, fx) in c.get('copy', {}).items():
        import subprocess	# copies come from the committed originals (the source weapon may be re-seated already)
        src = subprocess.run(['git', '-C', R, 'show', 'HEAD:./' + sw + '/' + sp + '.obj'], capture_output=True, text=True, encoding='latin-1').stdout
        L = apply_fix(src.split('\n'), fx)
        for t in textures_of(L):
            if os.path.exists(R + sw + '/' + t) and not os.path.exists(d + t): shutil.copy(R + sw + '/' + t, d + t)
        write(d + name + '.obj', L)
    for name, fx in c.get('fix', {}).items():
        write(d + name + '.obj', apply_fix(read(d + name + '.obj'), fx))
    for src, dst in c.get('merge_into', {}).items():
        write(d + dst + '.obj', merge(read(d + dst + '.obj'), read(d + src + '.obj'))); os.remove(d + src + '.obj')
    for src in c.get('merge', []):
        write(d + 'body.obj', merge(read(d + 'body.obj'), read(d + src + '.obj'))); os.remove(d + src + '.obj')
    for src in c.get('drop', []):
        if os.path.exists(d + src + '.obj'): os.remove(d + src + '.obj')
    g = c['grip']
    for f in glob.glob(d + '*.obj'):
        if f.endswith('_w.obj'): continue
        write(f, mapv(read(f), lambda p: (p[0] - g[0], p[1] - g[1], p[2] - g[2])))
    open(d + 'origin.txt', 'w').write('gun-frame origin (F L U m) %g %g %g\n' % g)
    print(w, 'ok', sorted(os.path.basename(f)[:-4] for f in glob.glob(d + '*.obj')))

if __name__ == '__main__':
    for w in (sys.argv[1:] or sorted(CFG)): run(w)
