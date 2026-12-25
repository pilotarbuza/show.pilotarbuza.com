import sys; from fit import *; from remesh import *; from scipy.ndimage import gaussian_filter as gf
m=np.load('m1.npz'); v,f=m['v'],m['f']; v=smooth(v,f,3.)
d,lo,h=tosdf(v,f,6.)
# шея за челюстью: убрать полку, заполнить от затылка до угла челюсти
ax=[lo[i]+h*np.arange(d.shape[i]) for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); py=377-Z; px=Y+893.5   # координаты профиля
front=np.interp(py,[430,470,520,560,600,640,660,700,760,860],[1105,1112,1105,1080,1040,1015,1035,1062,1085,1100]); back=np.interp(py,[380,430,480,520,600,700,860],[1246,1244,1250,1260,1282,1305,1330]); hw=np.interp(py,[380,430,500,560,640,720,860],[150,140,128,122,120,124,132])
cy=(front+back)/2; ry=(back-front)/2; n=((np.abs(X)/hw)**2.3+(np.abs(px-cy)/ry)**2.3)**(1/2.3); n=(n-1)*np.minimum(hw,ry); n=np.maximum(n,400-py); n=np.maximum(n,py-800)
old=np.maximum(d,np.where(py>470,0,-99)*0+d); neckz=np.clip((py-470)/60,0,1); cut=np.where((px>front+18)&(py>455),1,0); d2=d+gf(cut.astype(np.float32),4)*60*0; rm=gf(((px>front+25)&(py>440)).astype(np.float32),2.5); d2=d*(1-rm)+np.maximum(d,30)*rm
def smin(a,b,k): t=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-t)+a*t-k*t*(1-t)
d=smin(d2,n,16.); d=np.where(py>800,np.maximum(d,py-800),d); v,f=mc(d.astype(np.float32),lo,h); from skimage.measure import label
v=smooth(v,f,1.5); print(len(v)); v,cf=run(v,f,(d,lo,h),it=260,lam=30.,blur=3.,lr=1.6,log=100,wsil=.03); v=smooth(v,f,.3); np.savez('m2.npz',v=v,f=f); sheet(v,f,'t2.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
