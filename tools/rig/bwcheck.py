"""bwcheck.py: every RSQBW gun's class names and capacities against the real Brutal Wolfenstein text (TEST ONLY)."""
import re, os
import drive as D
T = '/home/claude/bwmod/t'; txt = ''
for root, _, fs in os.walk(T + '/actors'):
    for f in fs: txt += '\n' + open(os.path.join(root, f), encoding='latin-1').read()
txt += open(T + '/DECORATE.txt', encoding='latin-1').read()
ACT = {}		# name (lower) -> body
for m in re.finditer(r'(?im)^[ \t]*actor[ \t]+"?(\w+)"?([^\n{]*)\n?[ \t]*\{', txt):
    e = txt.find('\n}', m.end()); ACT.setdefault(m.group(1).lower(), txt[m.end():e if e > 0 else m.end() + 4000])
ZS = open(D.ZS + 'weapons.zs').read() + open(D.ZS + 'melee.zs').read()
class _M:
    def __init__(s, b): s.b = b
    def group(s, i): return s.b
def actor(n):
    return _M(ACT[n.lower()]) if n.lower() in ACT else None
bad = 0
for orig, res, ld, spr, cap in re.findall(r"RigAmmo\('(\w+)', '(\w+)', '(\w+)', '(\w+)', (\d+)\)", ZS):
    mo = actor(orig); note = []
    if not mo: note.append('WEAPON MISSING')
    else:
        b = mo.group(1); g = lambda k: (re.search(r'(?i)%s\s+"?(\w+)"?' % k, b) or [None, None])[1]
        a1, a2 = g('Weapon.AmmoType1'), g('Weapon.AmmoType2') or g('Weapon.AmmoType(?!\\d)')
        a1 = a1 or g('Weapon.AmmoType(?!\\d)')
        if res != 'None' and (a1 or '').lower() != res.lower(): note.append('reserve: BWolf uses %s' % a1)
        if ld != 'None' and (g('Weapon.AmmoType2') or '').lower() != ld.lower(): note.append('loaded: BWolf uses %s' % g('Weapon.AmmoType2'))
    cells = []
    for n in (res, ld):
        if n == 'None': cells.append('-'); continue
        m = actor(n)
        if not m: cells.append(n + ' MISSING'); note.append(n + ' MISSING'); continue
        mx = re.search(r'(?i)Inventory\.MaxAmount\s+(\d+)', m.group(1)); am = re.search(r'(?i)Inventory\.Amount\s+(\d+)', m.group(1))
        cells.append('%s max %s pickup %s' % (n, mx.group(1) if mx else '?', am.group(1) if am else '?'))
        if n == ld and mx and int(mx.group(1)) != int(cap) and int(cap) > 0: note.append('capacity: ours %s, BWolf %s' % (cap, mx.group(1)))
    bad += bool(note)
    print('%-16s | %-34s | %-30s | cap %-3s | %s' % (orig, cells[0], cells[1], cap, '; '.join(note) or 'ok'))
print('guns with a mismatch:', bad)
