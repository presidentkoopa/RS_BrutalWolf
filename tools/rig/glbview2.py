import sys, numpy as np
sys.path.insert(0,'/home/claude/bwwork')
from glbload import load
from PIL import Image, ImageDraw
p,outp=sys.argv[1],sys.argv[2]
j,ms,imgs=load(p)
A=np.concatenate([m['P'] for m in ms]); ext=A.max(0)-A.min(0); order=np.argsort(-ext); la,ua,wa=order[0],order[1],order[2]; cen=(A.max(0)+A.min(0))/2
print('axes long',la,'up',ua,'wide',wa,'extent',ext.round(3))
for i,m in enumerate(ms): print(i,m['name'],len(m['F']),m['P'].min(0).round(3),m['P'].max(0).round(3))
rng=np.random.RandomState(5); cols=[tuple(int(x) for x in rng.randint(80,255,3)) for _ in ms]
W=1800; px=1700/ext[la]; Hh=int(ext[ua]*px)+80; Ht=int(ext[wa]*px)+80
img=Image.new('RGB',(W,Hh*2+Ht),(50,52,62)); dr=ImageDraw.Draw(img); Lg=np.array([.4,.6,.7]); Lg/=np.linalg.norm(Lg)
for row,(v,dep,sg,y0) in enumerate(((ua,wa,1,Hh/2),(ua,wa,-1,Hh*1.5),(wa,ua,1,Hh*2+Ht/2))):
    polys=[]
    for k,m in enumerate(ms):
        P=m['P']; F=m['F']; a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; sh=np.abs(n@Lg)*.7+.3
        z=sg*(a[:,dep]+b[:,dep]+c[:,dep])/3
        pr=lambda q:np.c_[W/2+sg*(q[:,la]-cen[la])*px, y0-(q[:,v]-cen[v])*px]
        A2,B2,C2=pr(a),pr(b),pr(c)
        for i in range(len(F)): polys.append((z[i],(tuple(A2[i]),tuple(B2[i]),tuple(C2[i])),tuple(int(x*sh[i]) for x in cols[k])))
        cx=pr(P.mean(0)[None])[0]; polys.append((1e9,('t',cx[0],cx[1],str(k)),None))
    polys.sort(key=lambda t:t[0])
    for z,pts,col in polys:
        if col is None: dr.text((pts[1],pts[2]),pts[3],fill=(255,255,255))
        else: dr.polygon(pts,fill=col)
img.save(outp)
