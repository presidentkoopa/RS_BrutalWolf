import json, sys
from PIL import Image, ImageDraw
k=json.load(open('/home/claude/bwtexwork/kinds.json'))
def sheet(kinds, out, T=56, W=26):
    it=sorted((n,v) for n,v in k.items() if v[0] in kinds)
    H=(len(it)+W-1)//W; im=Image.new('RGB',(W*T,H*(T+9)),(40,0,60)); d=ImageDraw.Draw(im)
    for i,(n,v) in enumerate(it):
        x,y=(i%W)*T,(i//W)*(T+9)
        try: im.paste(Image.open(v[2]).convert('RGB').resize((T-2,T-2)),(x,y))
        except Exception: pass
        d.text((x,y+T-3),n[:8],fill=(255,255,0) if v[0]==kinds[0] else (0,255,255))
    im.save(out); print(out,len(it),im.size)
sheet(sys.argv[2].split(','),sys.argv[1])
