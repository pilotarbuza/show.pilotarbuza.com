import numpy as np, numba as nb
from PIL import Image,ImageDraw
z=np.load('/tmp/fit/cam.npz'); D,C=float(z['D']),z['C']; LMX=dict(zip(z['n'].tolist(),z['X']))
def Rm(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    return np.array([[cr,0,-sr],[0,1,0],[sr,0,cr]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])
CAM={2:(Rm(*C[0,:3]),C[0,3:]),6:(Rm(*C[1,:3]),C[1,3:]),1:(Rm(*C[2,:3]),C[2,3:])}
def proj(X,cam): R,c=cam; q=X@R.T; k=D/(D+q[:,1]); return np.stack([c[0]+q[:,0]*k,c[1]-q[:,2]*k],-1),q[:,1]
def normals(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); N=np.zeros_like(v)
    for i in range(3): N+=np.stack([np.bincount(f[:,i],n[:,k],len(v)) for k in range(3)],-1)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
@nb.njit(cache=True,fastmath=True)
def rast(p,d,f,W,H):
    zb=np.full((H,W),1e9,np.float32); tid=np.full((H,W),-1,np.int32); bc=np.zeros((H,W,2),np.float32)
    for t in range(len(f)):
        a,b,c=f[t]; x0,y0=p[a]; x1,y1=p[b]; x2,y2=p[c]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-9: continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(W-1,int(max(x0,x1,x2)))+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/ar; v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/ar; w=1-u-v
                if u<-1e-6 or v<-1e-6 or w<-1e-6: continue
                q=u*d[a]+v*d[b]+w*d[c]
                if q<zb[y,x]: zb[y,x]=q; tid[y,x]=t; bc[y,x,0]=u; bc[y,x,1]=v
    return zb,tid,bc
def outward(v,f,N): return N if ((v-v.mean(0))*N).sum()>0 else -N
def interp(A,f,tid,bc): t=f[tid]; u=bc[...,:1]; w=bc[...,1:]; return A[t[...,0]]*u+A[t[...,1]]*w+A[t[...,2]]*(1-u-w)
def gray(v,f,cam,box,N=None,sh=None):   # серый вид: как рендер в скульпторе
    N=outward(v,f,normals(v,f)) if N is None else N; p,d=proj(v,cam); zb,tid,bc=rast(p,d,f,1920,1080); m=tid>=0; n=interp(N,f,np.maximum(tid,0),bc)@cam[0].T; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    if sh is not None: s=sh(n)
    else:
        def l(d,p=1): d=np.array(d,float); return np.clip(n@(d/np.linalg.norm(d)),0,1)**p
        s=.10+.50*l((0,-.75,.55))+.10*l((.9,-.2,.2))+.10*l((-.9,-.2,.2))+.10*l((0,-.6,.6),18)
    s=np.where(m,s,.06); return (np.clip(s,0,1)**.85*255).astype(np.uint8)[box[1]:box[3],box[0]:box[2]]
BOX={2:(735,40,1245,740),6:(745,40,1305,740),1:(760,40,1280,740)}
def sheet(v,f,out,extra=(),sh=None):
    from PIL import Image; rows=[]; 
    for k in (2,6,1): b=BOX[k]; r=(np.clip(G[f'g{k}'],0,1)**.75*255).astype(np.uint8)[b[1]:b[3],b[0]:b[2]]; rows.append(np.vstack([r,gray(v,f,CAM[k],b,sh=None if sh is None else sh[k])]))
    for (yaw,pit,dx,dy) in extra: R=Rm(yaw,pit,0); b=(700,40,1260,740); rows.append(np.vstack([gray(v,f,(R,np.array([980+dx,377+dy])),b)*0,gray(v,f,(R,np.array([980+dx,377+dy])),b)]))
    Image.fromarray(np.hstack(rows)).save(out)
G=np.load('/tmp/fit/img.npz')
