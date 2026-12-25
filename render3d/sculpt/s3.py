import sys; from fit import *; from remesh import *; import ear; from scipy.ndimage import gaussian_filter as gf
m=np.load('m2.npz'); v,f=m['v'],m['f']; h=4.; v=.5*(v+0*v)+.5*v; lo=np.array([-240.,-140,-400]); hi=np.array([240.,450,330]); d,lo,h=tosdf(v,f,h,lo,hi)
ax=[lo[i]+h*np.arange(d.shape[i]) for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); py=377-Z; px=Y+893.5; d=.5*(d+d[::-1]) if abs(ax[0][0]+ax[0][-1])<.01 else d
def smin(a,b,k): t=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-t)+a*t-k*t*(1-t)
def smax(a,b,k): return -smin(-a,-b,k)
aX=np.abs(X)
# старое ухо срезать: бок головы ровный по окружению
side=np.interp(py,[230,300,330,360,400,440,480,520],[185,184,182,180,177,174,170,166]); m_=gf(((px>1062)&(px<1175)&(py>280)&(py<462)).astype(np.float32),2.); dcut=smax(d,aX-side+np.maximum(0,px-1100)*.10,8.); d=d*(1-m_)+dcut*m_
# гладкий затылок
b=gf(d,(6,6,8)); w=gf(((px>1135)&(py>340)&(py<560)|(px>1165)&(py>300)&(py<620)).astype(np.float32),5.); d=d*(1-w)+b*w
# дно подбородка
sub=smax(smax(py-(640-.0024*X**2),aX-(48+(px-880)*.42),10),smax(872-px,px-1075,10),10); sub=smax(sub,560-py,10); d=smin(d,sub,14.)
e=ear.sdf(X,Y,Z,D,CAM[6]); d=smin(d,e,3.5); d=gf(d,.5)
v,f=mc(d.astype(np.float32),lo,h); v=smooth(v,f,.15); print(len(v)); np.savez('m2b.npz',v=v,f=f); sheet(v,f,'t3a.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
v,cf=run(v,f,(d,lo,h),it=300,lam=14.,blur=1.8,lr=1.2,log=100,wsil=.03); np.savez('m3.npz',v=v,f=f); sheet(v,f,'t3.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
