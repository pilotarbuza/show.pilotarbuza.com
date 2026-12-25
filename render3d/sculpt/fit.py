import sys,time; from core import *; import jax,jax.numpy as jnp; from scipy.sparse import coo_matrix,identity,diags; from scipy.sparse.linalg import splu; from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt,binary_erosion; from scipy.spatial import cKDTree
MG=G
def poly(w,pts,val=0.,soft=2.5):
    im=Image.new('L',(1920,1080),0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=255); a=gaussian_filter(np.asarray(im,np.float32)/255,soft); return w*(1-a)+a*val
def rect(w,x0,y0,x1,y1,val=0.,soft=2.5): return poly(w,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],val,soft)
def weights():
    W={}
    for k in (2,6,1): W[k]=gaussian_filter(binary_erosion(MG[f'm{k}'],iterations=3).astype(np.float32),1.5)
    w=W[2]; w=poly(w,[(700,0),(1300,0),(1300,232),(1127,232),(1114,190),(1090,176),(895,176),(870,190),(856,232),(700,232)]); w=poly(w,[(700,1080),(700,585),(845,585),(905,622),(985,665),(1080,622),(1140,585),(1300,585),(1300,1080)])
    for r in ((842,184,896,246),(1076,264,1150,330),(826,370,882,492),(902,515,1080,536),(962,570,1020,600),(905,622,1078,680),(1165,420,1192,450)): w=rect(w,*r)
    for s in (1,-1): X=lambda x: x if s>0 else 1983-x; w=poly(w,[(X(a),b) for a,b in ((858,324),(905,328),(960,352),(958,362),(900,350),(858,345))]); w=poly(w,[(X(a),b) for a,b in ((845,325),(860,325),(860,346),(845,346))]); w=poly(w,[(X(a),b) for a,b in ((878,372),(900,360),(925,359),(950,380),(930,382),(900,383),(884,379))],.0,1.2)
    w=poly(w,[(938,486),(960,486),(992,502),(1024,486),(1046,486),(1030,505),(1000,524),(984,524),(955,505)],.0,2); W[2]=w
    w=W[6]; w=poly(w,[(700,0),(1400,0),(1400,215),(1180,212),(1050,224),(885,228),(878,186),(815,184),(700,230)]); w=poly(w,[(905,612),(1000,596),(1064,570),(1098,520),(1108,470),(1300,470),(1300,1000),(905,1000)],.0,3)
    for r in ((800,262,884,328),(795,326,832,346),(838,326,862,346),(818,518,864,538),(820,570,850,594),(840,616,915,670),(1078,418,1098,444),(1078,440,1135,466)): w=rect(w,*r)
    w=poly(w,[(790,345),(840,345),(870,372),(850,402),(795,400)],.0,2); W[6]=w
    w=W[1]; w=poly(w,[(700,0),(1300,0),(1300,232),(1180,222),(1020,228),(1008,182),(980,174),(800,176),(700,230)]); w=poly(w,[(980,625),(1060,612),(1115,588),(1148,540),(1162,480),(1300,480),(1300,1000),(980,1000)],.0,3)
    for r in ((915,262,1022,326),(970,322,1004,346),(876,516,960,538),(855,570,904,600),(850,618,985,680),(1182,420,1205,448),(836,496,880,528)): w=rect(w,*r)
    w=poly(w,[(885,352),(930,328),(972,322),(972,344),(925,350),(900,362)]); w=poly(w,[(918,382),(928,362),(960,360),(982,371),(965,381),(940,384)],.0,1.2); w=poly(w,[(790,335),(850,365),(852,400),(815,400)],.0,2); W[1]=w
    return W
W=weights()
def sil():   # точки силуэта, по которым подгоняем
    S={}
    for k in (2,6,1):
        m=MG[f'm{k}']; g=gaussian_filter(m.astype(np.float32),2.0); from skimage.measure import find_contours; c=max(find_contours(g,.5),key=len)[:,::-1]; gy,gx=np.gradient(gaussian_filter(m.astype(np.float32),3)); n=-np.stack([map_coordinates(gx,c[:,::-1].T,order=1),map_coordinates(gy,c[:,::-1].T,order=1)],-1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        x,y=c.T; hair=(y<(222 if k!=1 else 225)); 
        if k==6: hair=np.where(x<900,y<182,y<212)
        if k==1: hair=np.where(x<900,y<178,y<222)
        if k==2: hair=y<226
        c=c-n*np.where(hair,8.,0)[:,None]; ok=np.ones(len(c),bool)
        if k==2: ok&=y<588
        if k==6: ok&=~((x>1195)&(y>515))&~((x>1050)&(y>690))&~((y>515)&(y<538)&(x<840))&~((y>572)&(y<596)&(x<860))&~((y>640)&(x<915))&(y<700)
        if k==1: ok&=~((x>1160)&(y>530))&~((x>985)&(y>655))&~((y>628)&(x<990))&~((y>515)&(y<540)&(x<860))&~((y>568)&(y<600)&(x<870))&(y<660)
        S[k]=(c[ok][::2],n[ok][::2])
    return S
SIL=sil()
def shf(n):
    x,y,z=n[...,0],n[...,1],n[...,2]; o=jnp if isinstance(n,jnp.ndarray) and not isinstance(n,np.ndarray) else np
    return o.stack([1+0*x,x,y,z,x*y,y*z,x*z,x*x-y*y,3*z*z-1,x*(x*x-3*y*y),y*(3*x*x-y*y),z*(x*x-y*y),x*y*z,x*(5*z*z-1),y*(5*z*z-1),z*(5*z*z-3)],-1)
def sdfao(d,lo,h,v,N,S=1.):
    a=0; wt=0
    for r in (6,12,24,48,80): q=(v+N*r-lo)/h; s=map_coordinates(d,q.T,order=1,mode='nearest'); w=1/r**.5; a+=w*np.clip(s/r,0,1); wt+=w
    return a/wt
def run(v,f,sd,it=300,lam=12.,blur=2.,ws=1.,wsil=.02,lr=.6,wl=0.,LMK=None,reg=2e-4,log=50):
    v=v.astype(np.float64); N0=normals(v,f); sgn=1. if ((v-v.mean(0))*N0).sum()>0 else -1.; n=len(v); d,lo,h=sd
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; deg=np.asarray(A.sum(1)).ravel(); Lp=(diags(deg)-A).tocsc(); Ln=(identity(n)-diags(1/deg)@A).tocsr(); P=splu((identity(n)+lam*Lp).tocsc()); u=(identity(n)+lam*Lp)@v; m1=np.zeros_like(u); m2=np.zeros(1); el=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1).mean(); L0=Ln@v
    IM={k:gaussian_filter(MG[f'g{k}'],blur) for k in (2,6,1)}; F=jnp.array(f); imj={k:jnp.array(IM[k]) for k in IM}; RR={k:(jnp.array(CAM[k][0],jnp.float32),jnp.array(CAM[k][1],jnp.float32)) for k in CAM}
    def nrm(v):
        c=jnp.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); N=jnp.zeros_like(v).at[F[:,0]].add(c).at[F[:,1]].add(c).at[F[:,2]].add(c); return sgn*N/(jnp.linalg.norm(N,axis=1,keepdims=True)+1e-9)
    def bil(im,p): x=jnp.clip(p[:,0],1,1917); y=jnp.clip(p[:,1],1,1077); i=jnp.floor(x).astype(int); j=jnp.floor(y).astype(int); a=x-i; b=y-j; return (im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b
    mirr=jnp.array([-1.,1,1])
    @jax.jit
    def loss(v,wt,cf,ao):
        N=nrm(v); L=0.
        for j,(k,s) in enumerate(VS):
            R,c=RR[k]; X=v*mirr if s else v; M=N*mirr if s else N; q=X@R.T; kk=D/(D+q[:,1]); p=jnp.stack([c[0]+q[:,0]*kk,c[1]-q[:,2]*kk],-1); B=shf(M@R.T); pr=(B@cf[k][:16])+ao*(B[:,:4]@cf[k][16:]); r=(pr-bil(imj[k],p)); L=L+jnp.sum(wt[j]*(.06**2)*(jnp.sqrt(1+(r/.06)**2)-1))
        return L
    VS=[(k,s) for k in (2,6,1) for s in (0,1)]; gl=jax.jit(jax.value_and_grad(loss)); cf={}
    t0=time.time(); 
    for i in range(it):
        if i%25==0:
            N=sgn*normals(v,f); ao=sdfao(d,lo,h,v,N); wt=[]; data={k:[] for k in (2,6,1)}; ct=[]; ar=np.bincount(f.ravel(),np.repeat(np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/6,3),n); ar/=ar.mean()
            for k,s in VS:
                X=v*[-1,1,1] if s else v; M=N*[-1,1,1] if s else N; p,dp=proj(X,CAM[k]); zb,_,_=rast(p,dp,f,1920,1080); zz=np.minimum.reduce([map_coordinates(np.minimum(zb,1e4),[p[:,1]+a,p[:,0]+b],order=0) for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1))]); nv=-(M@CAM[k][0].T)[:,1]; vis=(dp<np.minimum(zz,1e4)+4)&(nv>.12); w=vis*np.clip((nv-.12)/.35,0,1)*map_coordinates(W[k],[p[:,1],p[:,0]],order=1)*ar
                sm_=map_coordinates(IM[k],[p[:,1],p[:,0]],order=1); wt.append(w); B=shf(M@CAM[k][0].T); data[k].append((np.concatenate([B,ao[:,None]*B[:,:4]],1),sm_,w))
                # контур
                c,nn=SIL[k]; con=np.where((np.abs(nv)<.30)&(dp<zz+14))[0]; t=cKDTree(p[con]); dd,ii=t.query(c,k=6); g=np.array([]); # берём самую внешнюю из ближних
                ex=np.einsum('ijk,ik->ij',p[con][ii]-c[:,None],nn)-.6*np.abs(np.einsum('ijk,ik->ij',p[con][ii]-c[:,None],np.stack([-nn[:,1],nn[:,0]],-1))); b=np.argmax(ex,1); idx=con[ii[np.arange(len(c)),b]]; dd=np.linalg.norm(p[idx]-c,axis=1); ok=dd<40; ct.append((idx[ok],c[ok],nn[ok],k,s))
            for k in data:
                B=np.concatenate([x[0] for x in data[k]]); y=np.concatenate([x[1] for x in data[k]]); w=np.concatenate([x[2] for x in data[k]]); 
                for _ in range(4): cfk=np.linalg.solve((B*w[:,None]).T@B+np.diag([1e-3]+[2.]*3+[8.]*12+[2.]*4)*w.sum()*2e-4,(B*w[:,None]).T@y); r=B@cfk-y; w=np.concatenate([x[2] for x in data[k]])/np.sqrt(1+(r/.05)**2)
                cf[k]=cfk; 
                if i%log==0: print(k,'ost',np.sqrt((w*r*r).sum()/w.sum()).round(4),end=' ')
            wj=[jnp.array(w,jnp.float32) for w in wt]; cj={k:jnp.array(cf[k],jnp.float32) for k in cf}; aj=jnp.array(ao,jnp.float32)
        l,gv=gl(jnp.array(v,jnp.float32),wj,cj,aj); gv=np.asarray(gv,np.float64)*ws*2000; sl=0
        for idx,c,nn,k,s in ct:   # силуэт: сдвиг вдоль нормали контура
            X=v[idx]*([-1,1,1] if s else [1,1,1]); p,_=proj(X,CAM[k]); r=((p-c)*nn).sum(1); r=np.clip(r,-25,25); sl+=np.abs(r).mean()/6; g2=(r[:,None]*nn); g3=np.stack([g2[:,0],0*r,-g2[:,1]],-1)@CAM[k][0]; g3=g3*([-1,1,1] if s else [1,1,1]); np.add.at(gv,idx,wsil*g3)
        if LMK is not None and wl:
            for idx,tg in LMK: gv[idx]+=wl*(v[idx]-tg)
        gv+=reg*(Ln.T@(Ln@v-L0*0.3))*50
        g=P.solve(P.solve(gv)); m1=.9*m1+.1*g; m2=.99*m2+.01*np.abs(g).max()**2 if i else np.abs(g).max()**2; u=u-lr*(m1/(1-.9**(i+1)))/np.sqrt(m2)*np.minimum(1,(it-i)/(it*.35)); v=P.solve(u)
        if i%log==0 or i==it-1: print(i,'svet',round(float(l),3),'kontur px',round(sl,2),'t',round(time.time()-t0,1),flush=True)
    return v,cf
