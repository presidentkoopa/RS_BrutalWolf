"""gen_holds.py: seats every held part (magazine, clip, shell, round) in the off hand.

The off hand is BD22 VR's baked hold mesh (one frame per kind of object). tools/holdref.json records where BD22 VR's own
object sits in each frame (off-hand drawn frame, cm, F forward / L left / U up; tools/holdref.py in the working notes).
Each of our parts is turned so its axis lies on that object's axis and moved so the hand closes on it at the same place,
then written as <part>_h.obj (already in the hand: the layer needs no offset). The top and axis it ends up with go to
pk3/zscript/rsqbw/holds.zs, which the reload reads to judge the part against the well.
OBJ axes: x forward, y up, z right.  usage: python3 tools/gen_holds.py"""
import os, re, json, numpy as np
from wtable import W, R, PK3, HOLD
REF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'holdref.json')))
REF = {v['letter']: v for v in REF.values()}
PALM = np.array([-1.5, 2.0, -4.5])		# BD22 VR RSR.PalmGrab: the middle of the closed off hand, cm
UPRIGHT = ('mg42',)			# boxes: kept as they sit in the gun, centre on the reference object's centre
FLIP = ('teslagewehr', 'leichenfaust')		# parts pushed DOWN into the gun: the leading end leaves the bottom of the fist
GRIP_AT = {'panzerfaust': 30.0, 'panzerschreck': 30.0}	# cm from the trailing end: the hand closes on the stem behind the warhead

def rigs():
    """class -> ('mag', top, rail) | ('port', port) from weapons.zs (gun frame, metres, F L U)"""
    t = open(PK3 + 'zscript/rsqbw/weapons.zs').read(); out = {}
    for m in re.finditer(r'class (\w+) : RSQBW_Gun(.*?)\n}', t, re.S):
        v = lambda s: np.array([float(x) for x in s.split(',')])
        mm = re.search(r'RigMag\(\(([^)]*)\), \(([^)]*)\)', m.group(2))
        if mm: out[m.group(1)] = ('mag', v(mm.group(1)), v(mm.group(2)) / np.linalg.norm(v(mm.group(2))))
        mp = re.search(r'RigPort\(\(([^)]*)\)', m.group(2))
        if mp: out[m.group(1)] = ('port', v(mp.group(1)), None)
    return out

def raillens():
    t = open(PK3 + 'zscript/rsqbw/weapons.zs').read(); out = {}
    for m in re.finditer(r'class (\w+) : RSQBW_Gun(.*?)\n}', t, re.S):
        mm = re.search(r'RigMag\(\([^)]*\), \([^)]*\), ([\d.]+)', m.group(2))
        if mm: out[m.group(1)] = float(mm.group(1))
    return out

def rot_to(a, b):
    """the smallest rotation taking unit a to unit b"""
    v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        if c > 0: return np.eye(3)
        p = np.cross(a, [1, 0, 0]);  p = np.cross(a, [0, 1, 0]) if np.linalg.norm(p) < 1e-6 else p; p /= np.linalg.norm(p)
        return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

def load(p):
    L = open(p, encoding='latin-1').read().split('\n')
    V = np.array([[float(x) for x in l.split()[1:4]] for l in L if l.startswith('v ')])
    return L, V

def g2o(g): return np.stack([g[:, 0], g[:, 2], -g[:, 1]], 1)	# gun frame F L U -> OBJ x y z
def o2g(o): return np.stack([o[:, 0], -o[:, 2], o[:, 1]], 1)

def seat(d, part, kind, top, rail, letter):
    L, Vo = load(R + d + '/' + part + '.obj'); V = o2g(Vo) * 100.0		# cm, gun frame
    ref = REF[letter]; rc = np.array(ref['centre']); ra = np.array(ref['axis'])
    if ref['top'] is not None and (np.array(ref['top']) - rc) @ ra < 0: ra = -ra		# the reference axis points at its top
    if kind == 'mag': a = rail
    else:
        X = V - V.mean(0); w, E = np.linalg.eigh(X.T @ X); a = E[:, 2]
        if a[0] < 0: a = -a
        ra = ra if ref['top'] is not None else (-ra if ra[2] > 0 else ra)	# a loose round: its nose away from the wrist
    if d in FLIP: ra = -ra
    Rm = rot_to(a, ra); c = (V.min(0) + V.max(0)) / 2
    if d in UPRIGHT:
        # The off hand is drawn mirrored by the engine, and a part kept "as it sits in the gun" is mirrored with it. That is
        # invisible for a part that is the same left and right, but the MG 42's drum goes on SIDEWAYS: mirrored, its mouth
        # faces away from the gun and it can never line up with its rail. So the held copy is stored mirrored left-right
        # here (finish() turns its faces round), which the engine's mirror then puts right.
        Rm = np.diag([1.0, -1.0, 1.0]); t = rc - Rm @ c; ra = Rm @ a
        return finish(d, part, L, V, Rm, t, top * 100.0, ra, rc, (V.max(0) - V.min(0)).max(), ref['ext'][0], letter)
    s = (V - c) @ a; lo, hi = s.min(), s.max(); Lp = hi - lo
    rs = (np.array([ref['lo'], ref['hi']]) - rc) @ ra; Lr = abs(rs[1] - rs[0]) if abs(ra[2]) > 0.9 or abs(ra[0]) > 0.9 else ref['ext'][0]
    rlo = -Lr / 2
    sh = float((PALM - rc) @ ra) - rlo		# where the palm is along the reference object, from its bottom
    sh = min(max(sh, 0.0), Lr)
    if kind == 'mag' and Lp > 9.0: sp = min(sh, Lp * 0.5)	# a long part: the hand closes the same distance from its bottom
    else: sp = Lp * (sh / Lr)								# a short part: the same fraction along it
    if d in GRIP_AT: sp = GRIP_AT[d]
    q_part = c + a * (lo + sp); q_ref = rc + ra * (rlo + sh)
    t = q_ref - Rm @ q_part
    tip = top * 100.0 if kind == 'mag' else c + a * hi		# magazine: its top in the gun; round: its nose
    return finish(d, part, L, V, Rm, t, tip, ra, q_ref, Lp, Lr, letter)

def finish(d, part, L, V, Rm, t, tip, ra, grip, Lp, Lr, letter):
    Vh = V @ Rm.T + t
    # write the held mesh
    out = []; Ro = None
    for l in L:
        if l.startswith('v '):
            p = l.split(); g = o2g(np.array([[float(p[1]), float(p[2]), float(p[3])]])) * 100.0; h = (g @ Rm.T + t) / 100.0; o = g2o(h)[0]
            out.append('v %.6f %.6f %.6f' % tuple(o) + ((' ' + ' '.join(p[4:])) if len(p) > 4 else ''))
        elif l.startswith('vn '):
            p = l.split(); g = o2g(np.array([[float(p[1]), float(p[2]), float(p[3])]])); o = g2o(g @ Rm.T)[0]
            out.append('vn %.4f %.4f %.4f' % tuple(o))
        elif l.startswith('f ') and np.linalg.det(Rm) < 0:
            p = l.split(); out.append('f ' + ' '.join(p[:0:-1]))		# a mirrored copy: faces turned round
        else: out.append(l)
    open(R + d + '/' + part + '_h.obj', 'w').write('\n'.join(out))
    htop = Rm @ tip + t
    return dict(letter=letter, top=htop / 100.0, axis=ra, grip=grip / 100.0, len=Lp, ref_len=Lr, lo=Vh.min(0), hi=Vh.max(0))

MINSEP = 9.6		# cm: the two controllers are never asked closer than this (BD22 VR's pistol seats at 8.7; the rig test holds them 9.0 apart)
def mouth_and_seat(d, cls, top, rail, raillen, h):
    """Mouth: how far the magazine's top is inside the gun when seated (cm along the rail), from the body mesh around the
    magazine's axis. Seat: the depth from home at which it counts as in: BD22 VR's rule (60% of the way in from the mouth),
    moved out toward the mouth until the off controller is MINSEP from the gun hand's (wells inside the grip: pistols)."""
    L, Vo = load(R + d + '/body.obj'); B = o2g(Vo) * 100.0; t = top * 100.0
    rel = B - t; sv = rel @ rail; lat = np.linalg.norm(rel - np.outer(sv, rail), axis=1)
    near = sv[(lat < 3.5) & (sv < 0)]
    m = -float(near.min()) if len(near) else raillen * 100
    m = float(np.clip(m, raillen * 100 * 0.8, max(raillen * 100 * 2.2, 3.0)))
    m = min(m, h['len'])
    def sep(depth):		# off controller to gun controller, the off hand turned so the part points down the rail
        Rm = rot_to(np.array(h['axis']) * np.array([1, -1, 1]), rail)
        ht = Rm @ (h['top'] * 100.0 * np.array([1, -1, 1]))
        return float(np.linalg.norm(t - rail * depth - ht))
    seat = max(0.6, m * 0.4)
    while sep(seat) < MINSEP and seat < m + 3.0: seat += 0.25
    return m / 100.0, seat / 100.0, sep(seat), sep(m + 8.0)

def main():
    rg = rigs(); rows = []; RL = raillens()
    for d, (cls, spr, parts) in W.items():
        for fr in 'BE':
            if fr not in parts: continue
            kind, top, rail = rg[cls] if fr == 'B' else ('port', None, None)
            h = seat(d, parts[fr], 'mag' if fr == 'B' else 'round', top, rail, HOLD[d])
            h['mouth'], h['seat'] = 0.0, 0.0
            if fr == 'B':
                h['mouth'], h['seat'], s1, s0 = mouth_and_seat(d, cls, top, rail, RL[cls], h)
                print('   %-14s mouth %4.1f cm  seats %4.1f cm from home  controllers then %4.1f cm apart (caught at %4.1f)' % (d, h['mouth'] * 100, h['seat'] * 100, s1, s0))
            rows.append((spr, cls, d, h))
            print('%-14s %-8s hold %s  len %5.1f (ref %5.1f)  top %s  axis %s  box %s .. %s' % (d, parts[fr], h['letter'], h['len'], h['ref_len'],
                  np.round(h['top'] * 100, 1), np.round(h['axis'], 2), np.round(h['lo'], 1), np.round(h['hi'], 1)))
    z = ['// GENERATED by tools/gen_holds.py: how each gun\'s magazine, clip, shell or round sits in the off hand.',
         '// Frame: the off hand\'s hold (RSQ_Hands sprite RQWF). Top / axis / grip: the part\'s leading end, its insertion axis and',
         '// where the hand closes on it, in the off hand\'s drawn frame (metres, x forward, y left, z up; a RIGHT hand: the engine',
         '// mirrors it left-right on the off controller).', '', 'extend class RSQBW_Gun', '{', '\tvoid ApplyHold()', '\t{', '\t\tName s = rSprite;']
    for spr, cls, d, h in rows:
        z.append("\t\tif (s == '%s') { rHoldFrame = %d; rHeldTop = (%.4f, %.4f, %.4f); rHeldAxis = (%.4f, %.4f, %.4f); rHeldGrip = (%.4f, %.4f, %.4f); rMagMouth = %.4f; rMagSeat = %.4f; return; }	// %s"
                 % (spr, ord(h['letter']) - 65, *h['top'], *h['axis'], *h['grip'], h['mouth'], h['seat'], d))
    z += ['\t}', '}', '']
    open(PK3 + 'zscript/rsqbw/holds.zs', 'w').write('\n'.join(z))
    print('ok', len(rows))
if __name__ == '__main__': main()
