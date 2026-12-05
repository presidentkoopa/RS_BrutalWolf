import sys, numpy as np
sys.path.insert(0,'/home/claude/presidentkoopa/rs_brutalwolf/tools')
import handview as H
from PIL import Image, ImageDraw
from wtable import R
def tex_obj(path):
    V=[];VT=[];F=[];FT=[];tex=None;FM=[]
    for l in open(path,encoding='latin-1'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(p[1]),float(p[2]),float(p[3])])
        elif p[0]=='vt': VT.append([float(p[1]),float(p[2])])
        elif p[0]=='usemtl': tex=p[1]
        elif p[0]=='f':
            ids=[x.split('/') for x in p[1:]]
            for k in range(1,len(ids)-1):
                F.append([int(ids[0][0])-1,int(ids[k][0])-1,int(ids[k+1][0])-1]); FT.append([int(ids[0][1])-1,int(ids[k][1])-1,int(ids[k+1][1])-1]); FM.append(tex)
    return np.array(V)*100,np.array(VT),np.array(F),np.array(FT),FM
def render(d, parts, shift={}, view='left', px=58, size=(1400,900), org=(330,560), title=''):
    img=Image.new('RGB',size,(58,60,72)); dr=ImageDraw.Draw(img); polys=[]; Lg=np.array([.35,.45,.82]); Lg/=np.linalg.norm(Lg); cache={}
    for part in parts:
        V,VT,F,FT,FM=tex_obj(R+d+'/'+part+'.obj'); V=V+np.array(shift.get(part,(0,0,0)))
        a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        if view=='left': sh=np.abs(n@(Lg*np.array([1,1,-1])))*.75+.25; z=-(a[:,2]+b[:,2]+c[:,2])/3; P=lambda q:(org[0]+q[0]*px, org[1]-q[1]*px)
        elif view=='right': sh=np.abs(n@Lg)*.75+.25; z=(a[:,2]+b[:,2]+c[:,2])/3; P=lambda q:(size[0]-org[0]-q[0]*px, org[1]-q[1]*px)
        else: sh=np.abs(n@np.array([.3,.9,.3]))*.75+.25; z=(a[:,1]+b[:,1]+c[:,1])/3; P=lambda q:(org[0]+q[0]*px, org[1]+q[2]*px)
        for i in range(len(F)):
            t=FM[i]
            if t not in cache:
                try: cache[t]=np.asarray(Image.open(R+d+'/'+t).convert('RGB'))
                except Exception: cache[t]=None
            T=cache[t]
            if T is not None:
                uv=VT[FT[i]].mean(0); h,w=T.shape[:2]; col=T[int((1-uv[1])%1*(h-1)),int(uv[0]%1*(w-1))].astype(float)+38
            else: col=np.array([150,150,160.])
            polys.append((z[i],(P(a[i]),P(b[i]),P(c[i])),tuple(int(min(255,x*sh[i]*1.5)) for x in col)))
    polys.sort(key=lambda t:t[0])
    for z,pts,col in polys: dr.polygon(pts,fill=col)
    dr.text((10,8),title,fill=(255,255,0)); return img
