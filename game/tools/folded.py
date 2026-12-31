"""Faces turned against their own normals, in finished models: a plate whose corners are rounded tighter than its rim is rolled folds over itself,
and a faint line runs across its whole face.   python tools/folded.py assets/models/<set>/*.glb   prints piece, paint, (faces, cm2, where)."""
import json,struct,sys,numpy as np
def look(path):
    f=open(path,'rb').read(); n=struct.unpack('<I',f[12:16])[0]; g=json.loads(f[20:20+n]); b=f[28+n:]
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0)
        t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(b,t,a['count']*c,o).reshape(-1,c)
    out={}
    for m in g.get('meshes',[]):
        for p in m['primitives']:
            if 'NORMAL' not in p['attributes'] or 'indices' not in p: continue
            P=acc(p['attributes']['POSITION']).astype('f8'); N=acc(p['attributes']['NORMAL']).astype('f8'); I=acc(p['indices']).reshape(-1,3); T=P[I]
            c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(c,axis=1)/2; d=(c*N[I].mean(1)).sum(1); bad=(d<0)&(a>5e-5)
            if bad.any():
                k=(m['name'],g['materials'][p['material']]['name']); out[k]=(int(bad.sum()),round(float(a[bad].sum()*1e4),1),np.round(T[bad][np.argmax(a[bad])].mean(0),2).tolist())
    return out
for q in sys.argv[1:]:
    try: o=look(q)
    except Exception as e: print(q,'??',e); continue
    for k,v in sorted(o.items(),key=lambda x:-x[1][1])[:12]: print(q.split('models/')[-1],*k,v)
