import os, sys, colorsys, json
from PIL import Image
import numpy as np
root='/home/claude/bwtex/textures'; out={}
def kind(path, name, flat):
    n=name.upper()
    try: im=Image.open(path).convert('RGBA').resize((32,32))
    except Exception: return None
    a=np.asarray(im).astype(float)/255; m=a[...,3]>0.5
    if m.sum()<50: return None
    r,g,b=[a[...,i][m].mean() for i in range(3)]
    h,s,v=colorsys.rgb_to_hsv(r,g,b); h*=360
    px=a[...,:3][m]; sat=(px.max(1)-px.min(1)).mean()
    if '/LIQUIDS/' in path or n.startswith(('ZMCWATER','FWATER')):
        if 'LAVA' in n or n.startswith(('FHDM',)): return 'lava'
        if 'SLIME' in n or 'SEWAG' in n or 'SLUDGE' in n or n.startswith(('FHDS','GFALL')): return 'slime'
        return 'liquid'
    if 'SKY' in n or 'SK1' in n or 'SK3' in n or 'SK4' in n: return None
    if 'GRASS' in n: return 'dirt'
    if 'GLASS' in n or 'WINDO' in n or 'MIRR' in n: return 'glass'
    if 'WDOOR' in n: return 'wood'
    if 'DOOR' in n or 'DOR' in n or 'ELEV' in n or 'GATE' in n or 'DOCK' in n: return 'metal'
    if s<0.13:                               # grey: stone unless it is plainly blue-grey steel
        return 'concrete'
    if 12<=h<=45 and s>=0.28: return 'wood' if v<0.62 else 'dirt' if flat else 'wood'
    if (h<=12 or h>=345) and s>=0.33: return 'brick'
    if 70<=h<=160 and s>=0.2: return 'dirt' if flat else 'concrete'
    if 190<=h<=250 and s>=0.2 and s<0.45 and v<0.55: return 'metal'
    return 'concrete'
for dp,_,fs in os.walk(root):
    for f in fs:
        name=os.path.splitext(f)[0]; p=os.path.join(dp,f)
        flat = 'Flats' in dp or name.upper().startswith(('FLOOR','BWFLO','HEFLOR','F1','F2','F3','F4','F5','F6','F7','F8','F9'))
        k=kind(p,name,flat)
        if k: out[name.upper()]=(k,flat,p)
json.dump(out,open('/home/claude/bwtexwork/kinds.json','w'))
from collections import Counter
print(Counter(k for k,_,_ in out.values()))
