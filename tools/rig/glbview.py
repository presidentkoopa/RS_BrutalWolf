import sys, json, numpy as np, io
sys.path.insert(0,'/home/claude/bwwork')
from glbload import load
from PIL import Image, ImageDraw
p,outp=sys.argv[1],sys.argv[2]
j,ms,imgs=load(p)
for i,im in enumerate(imgs):
    I=Image.open(io.BytesIO(im)); print('image',i,I.size,I.mode)
for mi,m in enumerate(j.get('materials',[])): print('mat',mi,json.dumps(m)[:300] if 0 else {k:(v if not isinstance(v,dict) else {kk:vv for kk,vv in v.items()}) for k,v in m.items() if k!='name'})
A=np.concatenate([m['P'] for m in ms]); print('world bounds',A.min(0).round(3),A.max(0).round(3))
for m in ms: print(' ',m['name'],m['P'].min(0).round(3),m['P'].max(0).round(3),len(m['F']))
ext=A.max(0)-A.min(0); order=np.argsort(-ext); la,ua,wa=order[0],order[1],order[2]; cen=(A.max(0)+A.min(0))/2
cols=[(150,150,160),(240,200,60),(230,120,60),(90,200,110),(90,140,255),(200,90,200)]
W=1400; px=1200/ext[la]; img=Image.new('RGB',(W,1500),(58,60,72)); dr=ImageDraw.Draw(img); Lg=np.array([.4,.6,.7]); Lg/=np.linalg.norm(Lg)
for row,(h,v,dep,sg) in enumerate(((la,ua,wa,1),(la,ua,wa,-1),(la,wa,ua,1))):
    y0=[270,760,1250][row]; polys=[]
    for k,m in enumerate(ms):
        P=m['P']; F=m['F']; a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; sh=np.abs(n@Lg)*.7+.3
        z=sg*(a[:,dep]+b[:,dep]+c[:,dep])/3; col=cols[k%len(cols)]
        pr=lambda q:np.c_[W/2+sg*(q[:,h]-cen[h])*px, y0-(q[:,v]-cen[v])*px]
        A2,B2,C2=pr(a),pr(b),pr(c)
        for i in range(len(F)): polys.append((z[i],(tuple(A2[i]),tuple(B2[i]),tuple(C2[i])),tuple(int(x*sh[i]) for x in col)))
    polys.sort(key=lambda t:t[0])
    for z,pts,col in polys: dr.polygon(pts,fill=col)
dr.text((8,6),p.split('/')[-1]+'  parts: '+', '.join('%s'%m['name'] for m in ms),fill=(255,255,0))
img.resize((933,1000)).save(outp)
