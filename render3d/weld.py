# Сшить слипшиеся точки и убрать вырожденные треугольники: от них на гладкой коже и ткани чёрные крапинки. python3 weld.py body props head_host ...
import sys,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def weld(v,f,e):
    p=cKDTree(v).query_pairs(e,output_type='ndarray'); n=len(v); l=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),(n,n)),directed=False)[1] if len(p) else np.arange(n)
    f=l[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]; keep=np.full(l.max()+1,-1); keep[l[::-1]]=np.arange(n)[::-1]   # первая точка группы
    c=np.cross(v[keep[f[:,1]]]-v[keep[f[:,0]]],v[keep[f[:,2]]]-v[keep[f[:,0]]]); f=f[np.linalg.norm(c,axis=1)>1e-9]; u,i=np.unique(f,return_inverse=True); return keep[u],i.reshape(-1,3).astype(np.int32)
if __name__=='__main__':
    for n in sys.argv[1:]:
        z=dict(np.load(n+'.npz')); t=[0,0]
        for k in list(z):
            if not k.endswith('v') or k[:-1]+'f' not in z: continue
            b=k[:-1]; v=z[k].astype(np.float32)/(20000 if z[k].dtype==np.int16 else 1)
            if z[b+'f'].shape[1]!=3: continue
            ix,f=weld(v,z[b+"f"],4e-4 if b+'w' in z else 1.1e-3); t[0]+=len(z[b+'f'])-len(f); t[1]+=len(f); N=len(v)
            for q in ('v','c','uv','n','w','u'):
                if b+q in z and len(z[b+q])==N: z[b+q]=z[b+q][ix]
            z[b+'f']=f
        np.savez_compressed(n+'.npz',**z); print(n,'убрано',t[0],'из',t[0]+t[1],flush=True)
