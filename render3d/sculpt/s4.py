import sys; from fit import *; from remesh import *; from scipy.ndimage import gaussian_filter as gf; from ear import P_
m=np.load('m3.npz'); v,f=m['v'],m['f']; h=2.7; lo=np.array([-89*2.7,-140,-400]); hi=np.array([89*2.7,440,330]); d,lo,h=tosdf(v,f,h,lo,hi); d=.5*(d+d[::-1])
ax=[lo[i]+h*np.arange(d.shape[i]) for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True); aX=np.abs(X); py=377-Z; px=Y+893.5
def smin(a,b,k): t=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-t)+a*t-k*t*(1-t)
def smax(a,b,k): return -smin(-a,-b,k)
sg=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# под челюстью и темя: гладко
b=gf(d,8); w=sg(603,630,py+.10*(px-900)*0)*sg(905,960,px)+0; w=np.maximum(w*sg(150,120,aX)*sg(760,720,py),sg(215,185,py-.0*px)*sg(800,850,px)); w=np.maximum(w,sg(1060,1100,px)*sg(520,560,py)*sg(700,680,py)); d=d*(1-w)+b*w
# глазное яблоко под веками
EC=np.array([78.3,-18.,11.]); ER=31.
LU=[(-36.5,-6.5),(-30,1),(-18,5.5),(-3,7.8),(10,6.5),(22,1),(31,-8),(36,-16)]; LD=[(36,-16),(27,-17.5),(14,-15),(-2,-16.5),(-14,-16.5),(-26,-12.5),(-36.5,-6.5)]   # веки: от наружного угла к внутреннему, относительно зрачка
r=np.sqrt((aX-EC[0])**2+(Y-EC[1])**2+(Z-EC[2])**2); front=sg(-8,-20,Y)
lid=r-(ER+4.6); d=smin(d,np.maximum(lid,(np.hypot((aX-EC[0])/1.15,Z-EC[2]+3)-27)),7.)
np.savez('eye.npz',EC=EC,ER=ER,LU=LU,LD=LD)
# линия рта: чёткая складка
zl=377-np.interp(aX,[0,15,30,50,62,70,80],[546,544.6,542.3,541.5,540,537.5,536]); fr=sg(40,10,Y)*sg(78,68,aX); dep=np.interp(aX,[0,60,72],[13,10,4.]); d=smax(d,-(np.maximum(np.abs(Z-zl)-.9,0)+np.where((np.abs(d)<dep)&(fr>.5),0,9)-1.2),2.5)
d=gf(d,.45); v,f=mc(d.astype(np.float32),lo,h); from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
nc,lb=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),len(v))),directed=False); big=np.argmax(np.bincount(lb)); keep=lb==big; ix=np.cumsum(keep)-1; f=ix[f[keep[f[:,0]]]].astype(np.int32); v=v[keep]; v=smooth(v,f,.12); print(len(v),nc,flush=True); np.savez('m3b.npz',v=v,f=f)
v,cf=run(v,f,(d,lo,h),it=220,lam=9.,blur=1.0,lr=.8,log=100,wsil=.03,reg=4e-4); np.savez('m4.npz',v=v,f=f); sheet(v,f,'t4.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
