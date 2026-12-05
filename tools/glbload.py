import json, struct, numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); b=d[20+n+8:]
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); nc=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0)
        if st and st!=dt.itemsize*nc:
            raw=np.frombuffer(b,np.uint8,st*(a['count']-1)+dt.itemsize*nc,off); idx=(np.arange(a['count'])[:,None]*st+np.arange(dt.itemsize*nc)[None,:])
            return np.frombuffer(raw[idx].tobytes(),dt).reshape(a['count'],nc)
        return np.frombuffer(b,dt,a['count']*nc,off).reshape(a['count'],nc)
    def mat(nd):
        if 'matrix' in nd: return np.array(nd['matrix'],float).reshape(4,4).T
        M=np.eye(4)
        if 'scale' in nd: M=np.diag(list(nd['scale'])+[1.0])
        if 'rotation' in nd:
            x,y,z,w=nd['rotation']; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); R4=np.eye(4); R4[:3,:3]=R; M=R4@M
        if 'translation' in nd: T=np.eye(4); T[:3,3]=nd['translation']; M=T@M
        return M
    out=[]
    def walk(i,M):
        nd=j['nodes'][i]; M=M@mat(nd)
        if 'mesh' in nd:
            for pr in j['meshes'][nd['mesh']]['primitives']:
                P=acc(pr['attributes']['POSITION']).astype(float); P=(M@np.c_[P,np.ones(len(P))].T).T[:,:3]
                F=acc(pr['indices']).reshape(-1,3).astype(int); UV=acc(pr['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in pr['attributes'] else None
                N=acc(pr['attributes']['NORMAL']).astype(float) if 'NORMAL' in pr['attributes'] else None
                if N is not None: N=(M[:3,:3]@N.T).T; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
                if np.linalg.det(M[:3,:3])<0: F=F[:,::-1]
                out.append(dict(name=nd.get('name'),parent=None,P=P,F=F,UV=UV,N=N,mat=pr.get('material')))
        for c in nd.get('children',[]): walk(c,M)
    for r in j['scenes'][j.get('scene',0)]['nodes']: walk(r,np.eye(4))
    imgs=[]
    for im in j.get('images',[]):
        bv=j['bufferViews'][im['bufferView']]; imgs.append(b[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])
    return j,out,imgs
