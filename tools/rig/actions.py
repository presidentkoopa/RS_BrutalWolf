"""actions.py: every magazine gun that has a bolt, slide or handle: shoot it dry, load it, check the trigger is dead,
work the action by hand, check it fires (TEST ONLY).  BWMOD=<pk3> python3 actions.py [sprites]"""
import sys, re, math
import drive as D
import allguns as A
H = D.holds(); G = D.guns()
ZS = open(D.ZS + 'weapons.zs').read()
def fire_info(cls):
    b = re.search(r'class %s : RSQBW_Gun(.*?)\n}' % cls, ZS, re.S).group(1)
    m = re.search(r'RigBullets\("[^"]*", [^,]+, [^,]+, [^,]+, [^,]+, [^,]+, (\d+), (true|false)', b)
    return (int(m.group(1)), m.group(2) == 'true', 'rSeatCloses = true' in b) if m else (10, False, False)
def script(g, h):
    tics, auto, seatcloses = fire_info(g['cls']); cap = g['cap']
    D.OFFP[:] = A.POSE.get(g['spr'], (0, 0))
    top, rail = g['top'], g['rail']; P = lambda s: D.lpose(*D.ctrl_for([top[k] + rail[k] * s for k in range(3)], h['top']))
    sep = lambda s: math.dist((0, 0, 0), D.ctrl_for([top[k] + rail[k] * s for k in range(3)], h['top']))
    stop = -h['seat'] + 0.004
    while sep(stop) < 0.09 and stop > -h['mouth'] - 0.07: stop -= 0.002
    far = D.lpose(0.1, 0.45, -0.25)
    dry = ('+attack; wait %d; -attack; wait 12; ' % ((cap + 3) * tics + 15)) if auto else ''.join('+attack; wait 3; -attack; wait %d; ' % (tics + 3) for _ in range(cap + 2))
    one = '+attack; wait 3; -attack; wait %d; ' % (tics + 6)
    bg, ba, tr = g['bgrab'], g['baxis'], g['btravel']; B = lambda x: D.lpose(*D.ctrl_for([bg[k] + ba[k] * x for k in range(3)], D.PALM))
    lock = 'rLockBack = true' in re.search(r'class %s : RSQBW_Gun(.*?)\n}' % g['cls'], ZS, re.S).group(1)
    at = tr if g['action'] == 'A_CLOSED' and lock else 0.0		# a slide that locks back is taken where it stands
    return ('wait 150; qz_aimroll 1; god; give %s; give %s 400; wait 12; use %s; wait 40; netevent bwp; ' % (g['cls'], g['reserve'], g['cls']) + dry + 'netevent bwp; '
            + D.lid_open(g) + 'qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 8; qz_lhand "%s"; wait 10; qz_lhand "%s"; wait 10; qz_ltrigger 0; wait 6; ' % (far, P(-h['mouth'] - 0.07), P(stop)) + D.lid_shut(g) + 'qz_lhand "%s"; wait 8; netevent bwp; ' % far
            + one + 'netevent bwp; '
            + 'qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 6; qz_lhand "%s"; wait 6; qz_lhand "%s"; wait 6; qz_ltrigger 0; wait 8; qz_lhand "%s"; wait 6; netevent bwp; ' % (B(at), B(tr * 0.6), B(tr * 1.3), far)
            + one + 'netevent bwp; wait 6; quit'), seatcloses
for spr in (sys.argv[1:] or [s for s, g in G.items() if g.get('feed') == 'mag' and g.get('action') in ('A_OPEN', 'A_CLOSED') and s in H]):
    g, h = G[spr], H[spr]; scr, sc = script(g, h)
    out, lines = D.run('act_' + spr, scr, secs=420)
    S = [A.st(l) for l in lines if l.startswith('BWG')]; tot = [int(s['mag'] + s['chamb']) for s in S]
    err = ' | '.join(out.strip().split('\n')[1:])[:160]
    if len(tot) < 6: print('%-5s %-20s FAIL (only %d reports) %s %s' % (spr, g['cls'], len(tot), tot, err)); continue
    start, dry, loaded, dead, racked, fired = tot[:6]
    ok = dry == 0 and loaded > 0 and (sc or dead == loaded) and fired < racked and (not sc or dead < loaded)
    print('%-5s %-20s %-4s start %d, dry %d, loaded %d, trigger before working it %d, after working it %d, then fired %d %s %s' % (spr, g['cls'], 'OK' if ok and not err else 'FAIL', start, dry, loaded, dead, racked, fired,
          '(clip closes the bolt)' if sc else '', err))
