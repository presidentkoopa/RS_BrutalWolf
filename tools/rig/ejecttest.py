"""ejecttest.py: every self-loading gun fires in VR on the rig; each casing must appear at the gun's port and leave the right way."""
import sys, re, drive as D
G = D.guns(); ZS = open('/home/claude/presidentkoopa/rs_brutalwolf/pk3/zscript/rsqbw/ports.zs').read()
ports = {m.group(1): (tuple(float(x) for x in m.group(2).split(',')), int(m.group(3))) for m in re.finditer(r"s == '(\w+)'\) \{ rEject = \(([^)]*)\); rEjectMode = (\d)", ZS)}
bad = 0
for spr, (port, mode) in ports.items():
    if sys.argv[1:] and spr not in sys.argv[1:]: continue
    g = G[spr]
    scr = 'wait 150; qz_aimroll 1; god; give %s; give %s 400; wait 12; use %s; wait 40; ' % (g['cls'], g['reserve'], g['cls']) + '+attack; wait 3; -attack; wait 30; ' * 3 + 'wait 6; quit'
    out, lines = D.run('ej_' + spr, scr, secs=300)
    cs = [l for l in lines if l.startswith('BWC')]
    if not cs:
        print('%-5s %-22s %s' % (spr, g['cls'], 'no casing (worked by hand: thrown when the bolt or pump comes back)' if g.get('action') == 'A_MANUAL' else 'FAIL no casing')); bad += g.get('action') != 'A_MANUAL'; continue
    ok = True; far = 0
    for l in cs:
        m = re.search(r'at F ([-\d.]+) L ([-\d.]+) U ([-\d.]+) vel F ([-\d.]+) L ([-\d.]+) U ([-\d.]+)', l); q = [float(x) for x in m.groups()]
        dist = sum((q[k] - port[k]) ** 2 for k in range(3)) ** 0.5; far = max(far, dist)
        way = {1: q[4] < 0, 2: q[4] > 0, 3: q[5] > 0, 4: q[5] < 0}[mode]
        ok = ok and dist < 0.03 and way
    print('%-5s %-22s %-4s %d casings, furthest %.1f cm from the port, way out %s' % (spr, g['cls'], 'OK' if ok else 'FAIL', len(cs), far * 100, ['', 'right', 'left', 'up', 'down'][mode])); bad += not ok
print('failures', bad)
