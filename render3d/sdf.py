# Лепка голов и рук полем расстояний -> сетка с цветом вершин. Всё своё, без чужих моделей.
import numpy as np, sys
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
F=np.float32
def grid(lo,hi,h):
    ax=[np.arange(a,b+h,h,dtype=F) for a,b in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing='ij'),0)
def L(v): return np.sqrt((v**2).sum(0))
def V(*a): return np.array(a,F).reshape(3,1,1,1) if True else a
def _c(p,c): return p-np.array(c,F).reshape((3,)+(1,)*(p.ndim-1))
def ell(p,c,r):
    q=_c(p,c); r=np.array(r,F).reshape((3,)+(1,)*(p.ndim-1)); k0=L(q/r); k1=L(q/r**2)+1e-9; return k0*(k0-1)/k1
def sph(p,c,r): return L(_c(p,c))-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.array(a,F); b=np.array(b,F); q=_c(p,a); d=b-a; h=np.clip(np.tensordot(d,q,(0,0))/max(1e-9,(d@d)),0,1); return L(q-d.reshape((3,)+(1,)*(p.ndim-1))*h)-(ra+(rb-ra)*h)
def box(p,c,s,r=0):
    q=np.abs(_c(p,c))-np.array(s,F).reshape((3,)+(1,)*(p.ndim-1))+r; return L(np.maximum(q,0))+np.minimum(q.max(0),0)-r
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)          # a минус b
def si(a,b,k): return -su(-a,-b,k)
def noise(p,f,seed=0,oct=3):
    rng=np.random.default_rng(seed); out=0; amp=1
    for o in range(oct):
        g=rng.random((32,32,32)).astype(F)*2-1; q=(p.reshape(3,-1)*f*2**o); out=out+amp*map_coordinates(g,q,order=1,mode='grid-wrap').reshape(p.shape[1:]); amp*=.5
    return out
def mesh(d,lo,h,level=0.):
    v,f,_,_=marching_cubes(d,level); return (v*h+np.array(lo)).astype(F), f[:,::-1].astype(np.int32)
def sm(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
