"""allguns.py: every gun through its hand reload on the rig (TEST ONLY). Prints the state trail and a verdict."""
import sys, re, concurrent.futures as cf
import drive as D
H = D.holds(); G = D.guns()
POSE = {'RQFG': (0, 90), 'RQPF': (60, 0), 'RQPS': (-60, 0)}	# off-hand pitch / roll for side, front and rear loading
def st(l):
    return dict((k, float(v)) for k, v in re.findall(r'(held|heldRounds|magIn|mag|chamb|res|bolt) (-?[\d.]+)', l))
def script(g, h):
    D.OFFP[:] = POSE.get(g['spr'], (0, 0))
    pre = 'wait 100; qz_aimroll 1; god; give %s; give %s 400; wait 5; use %s; wait 40; netevent bwp; ' % (g['cls'], g['reserve'], g['cls'])
    far = D.lpose(0.1, 0.45, -0.25)
    if g.get('feed') == 'mag':
        top, rail = g['top'], g['rail']; P = lambda s: D.lpose(*D.ctrl_for([top[k] + rail[k] * s for k in range(3)], h['top']))
        import math
        sep = lambda s: math.dist((0, 0, 0), D.ctrl_for([top[k] + rail[k] * s for k in range(3)], h['top']))
        # a real pair of hands: the off controller never comes closer than 9 cm to the gun hand's. Push in from outside the
        # mouth and stop at the seat depth, or earlier if the hands would touch.
        stop = -h['seat'] + 0.004
        while sep(stop) < 0.09 and stop > -h['mouth'] - 0.07: stop -= 0.002
        drop = '+attack; wait 6; -attack; wait 20; ' if g['consume'] else ''		# no reload button: the new magazine pushes the old one out
        return pre + drop + D.lid_open(g) + ('netevent bwp; qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 8; netevent bwp; qz_lhand "%s"; wait 10; netevent bwp; qz_lhand "%s"; wait 10; netevent bwp; '
                'qz_ltrigger 0; wait 6; ' % (far, P(-h['mouth'] - 0.07), P(stop)) + D.lid_shut(g) + 'qz_lhand "%s"; wait 10; netevent bwp; wait 6; quit' % far)
    if g.get('feed') == 'port':
        port = g['port']; s = pre + '+attack; wait 3; -attack; wait 30; '
        if g.get('action') == 'A_MANUAL':		# work the bolt / pump: back (stays), so the port is open and there is room
            bg, ba, tr = g['bgrab'], g['baxis'], g['btravel']; B = lambda x: D.lpose(*D.ctrl_for([bg[k] + ba[k] * x for k in range(3)], D.PALM))
            s += 'qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 6; qz_lhand "%s"; wait 8; qz_lhand "%s"; wait 8; qz_ltrigger 0; wait 6; netevent bwp; ' % (B(0), B(tr * 0.5), B(tr * 1.05))
        if g.get('action') == 'A_BREAK': s += '+reload; wait 3; -reload; wait 20; '
        if g.get('action') == 'A_BREAK':	# the port rides the opened action
            ba, tr = g['baxis'], g['btravel']; port = [port[k] + ba[k] * tr for k in range(3)]; port = D.hinge_move(g, port)
        s += 'netevent bwp; qz_lhand "%s"; wait 6; qz_ltrigger 1; wait 8; netevent bwp; qz_lhand "%s"; wait 12; netevent bwp; qz_ltrigger 0; wait 6; qz_lhand "%s"; wait 8; netevent bwp; wait 6; quit' % (
            far, D.lpose(*D.ctrl_for(port, h['top'])), far)
        return s
    return None
def one(spr):
    g = G[spr]; h = H.get(spr)
    if not h or not script(g, h): return spr, g['cls'], 'no hand reload', [], ''
    out, lines = D.run('all_' + spr, script(g, h), secs=120)
    S = [st(l) for l in lines if l.startswith('BWG')]; err = ' | '.join(out.strip().split('\n')[1:])[:200]
    trail = ' '.join('h%d/m%d%s/in%d' % (s['held'], s['mag'], '+1' if s['chamb'] else '', s['magIn']) for s in S)
    ok = False
    if S:
        if g.get('feed') == 'mag': ok = S[-1]['magIn'] == 1 and S[-1]['held'] == 0 and S[-1]['mag'] + S[-1]['chamb'] >= min(g['cap'], 1) and any(s['held'] == 2 for s in S)		# held 2: the new magazine was caught on its rail (a pass used to need only a magazine in the hand)
        else: ok = any(s['held'] == 4 for s in S) and S[-1]['mag'] > min(s['mag'] for s in S) and S[-1]['held'] == 0
    return spr, g['cls'], 'OK' if ok and not err else 'FAIL', trail, err
if __name__ == '__main__':
    sprs = sys.argv[1:] or [s for s in G if s in H]
    with cf.ThreadPoolExecutor(1) as ex:
        for spr, cls, v, trail, err in ex.map(one, sprs): print('%-5s %-22s %-5s %s %s' % (spr, cls, v, trail, err), flush=True)
