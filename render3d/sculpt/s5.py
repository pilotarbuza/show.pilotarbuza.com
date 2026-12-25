from core import *; from remesh import *; from scipy.ndimage import gaussian_filter as gf
h=2.7; lo=np.array([-89*2.7,-140,-400]); hi=np.array([89*2.7,440,380]); m=np.load('m4.npz'); d,lo,h=tosdf(m['v'].astype(float),m['f'],h,lo,hi); m1=np.load('m1.npz'); v1=smooth(m1['v'].astype(float),m1['f'],60.); d1,_,_=tosdf(v1,m1['f'],h,lo,hi)
ax=[lo[i]+h*np.arange(d.shape[i]) for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True); aX=np.abs(X); py=377-Z; px=Y+893.5; sg=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
w=sg(262,175,py+.10*(px-840)*sg(1000,900,px)); d1=gf(d1,5); d=d*(1-w)+d1*w
def bl(d,w,s): return d*(1-w)+gf(d,s)*w
d=bl(d,sg(285,235,py)*sg(120,170,py)*1.,9.)                       # линия волос без ступеньки
ear=sg(12,2,np.maximum(np.abs(px-1112)-42,np.abs(py-370)-76))*sg(172,180,aX)
bk=sg(1085,1125,px)*sg(330,360,py)*(1-ear); d=bl(d,bk,8.); d=bl(d,sg(980,1010,px)*sg(575,600,py),7.); d=bl(d,sg(600,618,py)*sg(935,965,px),7.)
d=.5*(d+d[::-1]); v,f=mc(d.astype(np.float32),lo,h); v=smooth(v,f,.05); np.savez('m5.npz',v=v,f=f); sheet(v,f,'t5.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
