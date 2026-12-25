import numpy as np; from core import normals; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; from skimage.measure import marching_cubes
def tosdf(v,f,h,lo=None,hi=None,band=26.,pad=20.):   # сетка -> поле расстояний
    N=normals(v,f); N=N if ((v-v.mean(0))*N).sum()>0 else -N; tri=v[f]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
    pts=[v]; nn=[N]
    for w in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)): w=np.array(w); pts.append(np.einsum('j,ijk->ik',w,tri)); nn.append(np.einsum('j,ijk->ik',w,N[f]))
    pts=np.concatenate(pts); nn=np.concatenate(nn); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; t=cKDTree(pts)
    lo=v.min(0)-pad if lo is None else lo; hi=v.max(0)+pad if hi is None else hi; ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; sh=[len(a) for a in ax]
    # грубо, потом точно в полосе
    c=4; axc=[a[::c] for a in ax]; g=np.stack(np.meshgrid(*axc,indexing='ij'),-1).reshape(-1,3); dd,ii=t.query(g,workers=4); sg=np.sign(((g-pts[ii])*nn[ii]).sum(1)); dc=(dd*sg).reshape([len(a) for a in axc]).astype(np.float32)
    from scipy.ndimage import map_coordinates; X=np.stack(np.meshgrid(*[np.arange(n)/c for n in sh],indexing='ij')); d=map_coordinates(dc,X.reshape(3,-1),order=1,mode='nearest').reshape(sh); m=np.abs(d)<max(5*h,band*0+4*h); q=np.stack([ax[i][w] for i,w in enumerate(np.where(m))],-1); dd,ii=t.query(q,k=4,workers=4); r=q[:,None]-pts[ii]; pl=(r*nn[ii]).sum(-1); w=1/(dd+.15*h)**2; s=np.sign((pl*w).sum(1)); val=(pl*w).sum(1)/w.sum(1); far=dd[:,0]>1.6*h; d[m]=np.where(far,s*dd[:,0],val); return d.astype(np.float32),np.array([a[0] for a in ax]),h
def mc(d,lo,h): v,f,_,_=marching_cubes(d,0.); return v*h+lo,f[:,::-1].astype(np.int32)
def smooth(v,f,lam,k=1):
    from scipy.sparse import coo_matrix,identity,diags; from scipy.sparse.linalg import splu
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); n=len(v); A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; L=diags(np.asarray(A.sum(1)).ravel())-A; M=identity(n)+lam*(L@L)/6.; P=splu(M.tocsc()); return P.solve(v)
