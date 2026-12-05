"""drive.py: rig driver for RSQBW reloads (TEST ONLY). Gun hand at the rig's rest pose, level; off hand oriented like it,
so the off hand's frame is the gun's frame and a held point d (drawn frame, right hand) sits at ctrl + (d.F, -d.L, d.U)."""
import re, subprocess, os, sys, glob
from PIL import Image
RH = (0.25, 1.3, -0.3)
ZS = '/home/claude/presidentkoopa/rs_brutalwolf/pk3/zscript/rsqbw/'
def lpose(F, L, U):		# metres, gun frame -> qz_lhand
    return '%.4f %.4f %.4f %.1f 0 %.1f' % (RH[0] - L, RH[1] + U, RH[2] - F, 30 + OFFP[0], OFFP[1])
def holds():
    out = {}
    for m in re.finditer(r"s == '(\w+)'\) \{ rHoldFrame = (\d+); rHeldTop = \(([^)]*)\); rHeldAxis = \(([^)]*)\); rHeldGrip = \(([^)]*)\); rMagMouth = ([\d.]+); rMagSeat = ([\d.]+)", open(ZS + 'holds.zs').read()):
        v = lambda s: [float(x) for x in s.split(',')]
        out[m.group(1)] = dict(frame=int(m.group(2)), top=v(m.group(3)), axis=v(m.group(4)), grip=v(m.group(5)), mouth=float(m.group(6)), seat=float(m.group(7)))
    return out
def guns():
    t = open(ZS + 'weapons.zs').read(); out = {}
    for m in re.finditer(r'class (\w+) : RSQBW_Gun(.*?)\n}', t, re.S):
        b = m.group(2); v = lambda s: [float(x) for x in s.split(',')]; g = dict(cls=m.group(1))
        a = re.search(r"RigAmmo\('(\w+)', '(\w+)', '(\w+)', '(\w+)', (\d+)", b)
        if not a: continue
        g.update(reserve=a.group(2), spr=a.group(4), cap=int(a.group(5)))
        mm = re.search(r'RigMag\(\(([^)]*)\), \(([^)]*)\), ([\d.]+), \(([^)]*)\), \(([^)]*)\)', b)
        if mm:
            r = v(mm.group(2)); n = sum(x * x for x in r) ** .5
            g.update(feed='mag', top=v(mm.group(1)), rail=[x / n for x in r], raillen=float(mm.group(3)))
        mp = re.search(r'RigPort\(\(([^)]*)\), \(([^)]*)\), (\d+), (\w+)', b)
        if mp: g.update(feed='port', port=v(mp.group(1)), needopen=mp.group(4) == 'true')
        ma = re.search(r'RigAction\((\w+), \(([^)]*)\), \(([^)]*)\), ([\d.]+)', b)
        if ma:
            ax = v(ma.group(3)); n = sum(x * x for x in ax) ** .5
            g.update(action=ma.group(1), bgrab=v(ma.group(2)), baxis=[x / n for x in ax], btravel=float(ma.group(4)))
        ml = re.search(r'rLidGrab = \(([^)]*)\)', b)
        if ml: g['lid'] = v(ml.group(1))
        g['consume'] = 'rMagConsume = true' in b
        mh = re.search(r'rHinge = \(([^)]*)\)', b); mr = re.search(r'rHingeRot = \(([^)]*)\)', b)
        if mh and mr: g['hinge'] = v(mh.group(1)); g['hingerot'] = v(mr.group(1))
        out[g['spr']] = g
    return out
PALM = (-0.015, 0.02, -0.045)
import math
OFFP = [0.0, 0.0]		# the off hand's pitch up and clockwise roll (degrees) relative to the gun hand
def offrot(d):			# a drawn-frame offset (right hand) -> gun frame, for the off hand at OFFP
    F, L, U = d[0], -d[1], d[2]; p = math.radians(OFFP[0]); r = math.radians(OFFP[1])
    L, U = L * math.cos(r) - U * math.sin(r), L * math.sin(r) + U * math.cos(r)
    F, U = F * math.cos(p) - U * math.sin(p), F * math.sin(p) + U * math.cos(p)
    return (F, L, U)
def ctrl_for(point, d):		# controller position (gun frame) that puts held point d at `point`
    o = offrot(d); return (point[0] - o[0], point[1] - o[1], point[2] - o[2])
def run(name, script, secs=200, shots=0, res=480, hmd=None):
    env = dict(os.environ)
    if os.environ.get('LEFTY'):		# the mirror image: gun on the left controller, off hand on the right, everything flipped left-right
        def flip(m):
            x, y, z, pi, ya, ro = [float(v) for v in m.group(1).split()]; return 'qz_rhand "%.4f %.4f %.4f %.1f %.1f %.1f"' % (-x, y, z, pi, -ya, -ro)
        script = re.sub(r'qz_lhand "([^"]*)"', flip, script).replace('qz_ltrigger', 'qz_rtrigger')
        script = 'vr_control_scheme 10; qz_lhand "%.2f %.2f %.2f 30 0 0"; ' % (-RH[0], RH[1], RH[2]) + script
    if shots: env.update(SHOTS=str(shots), RES=str(res))
    r = subprocess.run(['/home/claude/bwwork/run.sh', name, str(secs), script], env=env, capture_output=True, text=True)
    log = open('/home/claude/rigdata/logs/%s.log' % name, errors='replace').read()
    return r.stdout, [l for l in log.splitlines() if l.startswith('BW')]
def sheet(name, out, pick=None, cols=4, size=360):
    fs = sorted(glob.glob('/home/claude/rigdata/shots/%s/*.ppm' % name))
    if pick: fs = [fs[i] for i in pick if -len(fs) <= i < len(fs)]
    if not fs: return None
    rows = (len(fs) + cols - 1) // cols; S = Image.new('RGB', (size * cols, size * rows))
    for k, f in enumerate(fs): S.paste(Image.open(f).resize((size, size)), ((k % cols) * size, (k // cols) * size))
    S.save(out); return out
def lid_open(g):		# the reload button opens the top cover
    return '+reload; wait 3; -reload; wait 14; ' if g.get('lid') else ''
def lid_shut(g):		# the off hand takes the open cover and shuts it
    if not g.get('lid'): return ''
    l = g['lid']; return 'qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 5; qz_ltrigger 0; wait 14; ' % lpose(*ctrl_for((l[0] + 0.04, l[1], l[2] + 0.08), PALM))
def mag_script(g, h, look='qz_hmd "-0.35 1.38 -0.62 -8 -75 0"'):
    top, rail = g['top'], g['rail']; P = lambda s: lpose(*ctrl_for([top[k] + rail[k] * s for k in range(3)], h['top']))
    return ('wait 100; god; give %s; give %s 400; wait 5; use %s; wait 40; %s; wait 10; netevent bwp; +reload; wait 3; -reload; wait 12; netevent bwp; '
            'qz_ltrigger 1; wait 8; netevent bwp; qz_lhand "%s"; wait 12; netevent bwp; qz_lhand "%s"; wait 12; netevent bwp; qz_lhand "%s"; wait 12; netevent bwp; '
            'qz_ltrigger 0; wait 6; qz_lhand "%s"; wait 12; netevent bwp; quit'
            % (g['cls'], g['reserve'], g['cls'], look, P(-g['raillen'] - 0.06), P(-g['raillen'] * 0.5), P(0.004), lpose(0.2, 0.35, -0.2)))
if __name__ == '__main__':
    H = holds(); G = guns()
    for spr in sys.argv[1:]:
        g, h = G[spr], H[spr]
        out, lines = run('mag_' + spr, mag_script(g, h), shots=12)
        print(spr, g['cls'], out.strip().replace('\n', ' | '))
        for l in lines:
            if l.startswith('BWG'): print('  ', l)
        print('  ', sheet('mag_' + spr, '/home/claude/bwwork/out/mag_%s.png' % spr, pick=range(-26, 0, 3)))

def hinge_move(g, p):		# a point on the hinged part (M30 barrels), fully open: pitch only, negative = ahead of the hinge goes down
    import math
    if 'hinge' not in g: return p
    a = math.radians(g['hingerot'][1]); h = g['hinge']; dx, dz = p[0] - h[0], p[2] - h[2]
    return [h[0] + dx * math.cos(a) - dz * math.sin(a), p[1], h[2] + dx * math.sin(a) + dz * math.cos(a)]
