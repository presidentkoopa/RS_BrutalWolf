"""Re-seat OBJ part files: subtract a gun-frame origin (F,L,U metres) from every vertex.
OBJ axes (Blender export fwd -Z up Y): x = forward, y = up, z = right (= -left).
usage: reseat.py <dir> F L U   -> rewrites *.obj in place, records offset in <dir>/origin.txt
       reseat.py --world <dir> <part>  -> writes <part>_w.obj centred on x/z, bottom at y=0"""
import sys, os, glob

def rd(p):
    return open(p, encoding='latin-1').read().split('\n')

def bounds(lines):
    vs = [list(map(float, l.split()[1:4])) for l in lines if l.startswith('v ')]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]

def shift(lines, d):
    out = []
    for l in lines:
        if l.startswith('v '):
            p = l.split()
            x, y, z = (float(p[1]) - d[0], float(p[2]) - d[1], float(p[3]) - d[2])
            out.append('v %.6f %.6f %.6f' % (x, y, z) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
        else:
            out.append(l)
    return out

def main():
    if sys.argv[1] == '--world':
        d, part = sys.argv[2], sys.argv[3]
        L = rd(os.path.join(d, part + '.obj'))
        lo, hi = bounds(L)
        c = [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]
        open(os.path.join(d, part + '_w.obj'), 'w').write('\n'.join(shift(L, c)))
        print(part, 'world origin', c)
    else:
        d = sys.argv[1]; F, Lf, U = map(float, sys.argv[2:5])
        o = (F, U, -Lf)
        if os.path.exists(os.path.join(d, 'origin.txt')):
            sys.exit('already re-seated: ' + open(os.path.join(d, 'origin.txt')).read())
        for f in sorted(glob.glob(os.path.join(d, '*.obj'))):
            if f.endswith('_w.obj'): continue
            L = shift(rd(f), o)
            open(f, 'w').write('\n'.join(L))
            lo, hi = bounds(L)
            print(os.path.basename(f), [round(v, 3) for v in lo], [round(v, 3) for v in hi])
        open(os.path.join(d, 'origin.txt'), 'w').write('gun-frame origin (F L U m) %g %g %g\n' % (F, Lf, U))

if __name__ == '__main__':
    main()
