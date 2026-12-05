"""punchtest.py: the free off hand thrown forward 30 cm in 3 tics; BWS lines = Brutal Wolfenstein's MeleeStrike2 spawned (TEST ONLY)."""
import drive as D, re, sys
s = 'wait 100; give RSQBW_MP40; wait 5; use RSQBW_MP40; wait 40; ' + 'qz_lhand "%s"; wait 20; ' % D.lpose(0.0, 0.25, -0.1)
for i in range(1, 7): s += 'qz_lhand "%s"; wait 1; ' % D.lpose(0.08 * i, 0.25, -0.1)
s += 'wait 20; netevent bwp; wait 6; quit'
log = D.run('punch', s, 120)
print(len(re.findall(r'BWS t\d+ spawned MeleeStrike2', open('/home/claude/rigdata/logs/punch.log').read())), 'punches')
