"""check.py: every sound name RSQBW plays, against the sound names Brutal Wolfenstein and RSQBW define (SNDINFO).
Prints the missing ones and, per gun, what each slot plays and the lump behind it."""
import re, glob, os, zipfile, sys
BW = '/home/claude/bwmod/x/ZMC-BWIIv0.2.pk3'; R = '/home/claude/presidentkoopa/rs_brutalwolf/pk3/'
defs = {}; lumps = set()
def parse(text):
    for line in text.split('\n'):
        line = line.split('//')[0].strip()
        if not line: continue
        t = line.split()
        if t[0].startswith('$'):
            if t[0].lower() in ('$random', '$alias', '$limit', '$volume', '$rolloff', '$attenuation', '$pitchshift', '$singular') and len(t) > 1:
                if t[0].lower() in ('$random', '$alias'): defs[t[1].lower()] = line
            continue
        if len(t) >= 2: defs[t[0].lower()] = t[1]
z = zipfile.ZipFile(BW)
for n in z.namelist():
    b = os.path.basename(n).lower()
    if b.startswith('sndinfo'): parse(z.read(n).decode('latin-1'))
    if n.lower().startswith('sounds/') and not n.endswith('/'): lumps.add(os.path.splitext(os.path.basename(n))[0].lower())
for p in glob.glob(R + 'SNDINFO*'): parse(open(p, encoding='latin-1').read())
for p in glob.glob(R + 'sounds/**/*', recursive=True):
    if os.path.isfile(p): lumps.add(os.path.splitext(os.path.basename(p))[0].lower())
src = ''.join(open(p, encoding='latin-1').read() for p in glob.glob(R + 'zscript/rsqbw/*.zs'))
used = {}
for m in re.finditer(r'class (\w+) : RSQBW_(?:Gun|Melee)(.*?)\n}', src, re.S):
    b = m.group(2)
    for k in re.finditer(r'(RigSounds|RigBullets|RigMissile)\(([^;]*)\);', b):
        for s in re.findall(r'"([^"]*)"', k.group(2)): used.setdefault(s.lower(), set()).add(m.group(1))
    for k in re.finditer(r'(s\w+) = "([^"]*)"', b): used.setdefault(k.group(2).lower(), set()).add(m.group(1))
for s in re.findall(r'A_StartSound\("([^"]*)"', src): used.setdefault(s.lower(), set()).add('(code)')
for s in re.findall(r'(?:sDry|sSwing|sFire|sMag\w+|sBolt\w+|sLoad) *= *"([^"]*)"', src): used.setdefault(s.lower(), set()).add('(default)')
bad = 0
for s, who in sorted(used.items()):
    if s in defs:
        tgt = defs[s]
        if not tgt.startswith('$') and tgt.lower() not in lumps and os.path.splitext(os.path.basename(tgt))[0].lower() not in lumps:
            print('NO LUMP  %-16s -> %-20s used by %s' % (s, tgt, ', '.join(sorted(who)))); bad += 1
    elif s not in lumps:
        print('MISSING  %-16s used by %s' % (s, ', '.join(sorted(who)))); bad += 1
print(len(used), 'sound names,', bad, 'problems')
