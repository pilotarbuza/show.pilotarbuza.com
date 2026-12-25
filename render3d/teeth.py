# Зубы одним рядом по дуге: резцы, клыки, премоляры, десна. Поле расстояний -> сетка. python3 teeth.py -> teeth.npz
import numpy as np, fast_simplification as fs
from scipy.spatial import cKDTree
from sdf import *
UPT=[(.0375,.054,.000),(.0290,.047,.0050),(.0325,.053,.0012),(.0290,.045,.0055),(.0285,.042,.0070),(.0360,.038,.0085)]   # ширина, высота коронки, подъём края
LOT=[(.0225,.040,.000),(.0250,.041,.0005),(.0290,.044,-.0010),(.0285,.040,.0020),(.0285,.037,.0030),(.0360,.034,.0040)]
def arch(T,a,b,Y0,e0,sg,curve,seed,h=.0018):   # sg=+1 верхние (край внизу), -1 нижние (край вверху)
    rg=np.random.default_rng(seed); s=np.linspace(-1.75,1.75,1400); C=np.stack([a*np.sin(s),Y0+b*(1-np.cos(s))],-1); t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); t-=t[700]; N=np.gradient(C,axis=0); N=np.stack([N[:,1],-N[:,0]],-1); N/=np.linalg.norm(N,axis=1)[:,None]
    lo=(-a-.02,Y0-.016,e0-.016 if sg>0 else e0-.082); hi=(a+.02,Y0+b+.02,e0+.082 if sg>0 else e0+.016); p=grid(lo,hi,h); x,y,z=p; d2,i=cKDTree(C).query(np.stack([x[:,:,0].ravel(),y[:,:,0].ravel()],-1)); q=np.stack([x[:,:,0].ravel(),y[:,:,0].ravel()],-1)-C[i]; n=(q*N[i]).sum(1).reshape(x.shape[:2])[...,None].astype(F); tt=t[i].reshape(x.shape[:2])[...,None].astype(F); far=(np.abs(i-700)>695).reshape(x.shape[:2])[...,None]*.02
    D=np.full(x.shape,1.,F); D2=D.copy(); gl=np.zeros(tt.shape,F)+9; k=(z-e0)*sg-curve*np.abs(tt)**1.7   # высота от режущего края
    for sd in (-1,1):
        c=.0004
        for j,(w,H,e) in enumerate(T):
            u=(tt-sd*(c+w/2))*sd; c+=w+.0003; e=e+rg.normal(0,.0007); hw=w/2; r=u/hw; H=H+rg.normal(0,.001); vv=np.clip((k-e)/H,0,1.3); hx=hw*(1-.17*sm(.30,1.05,vv)-.035*sm(.12,0,vv)); cusp=.0095*np.abs(r-.05)**1.2 if j==2 else .0060*np.abs(r)**1.4 if j>2 else (.0016*np.clip(r,0,2)**2.4+.0007*np.abs(r)**4)
            nf=.0052*(1-np.clip(np.abs(r),0,1.2)**2.4)*(.55+.45*sm(1.1,.2,vv))+.0030*np.sin(np.pi*np.clip(vv*.9+.05,0,1))-.0010*G_(r,.13)*(j<2)*sm(.1,.5,vv)+(.0020 if j==2 else 0)*G_(r,.35)+rg.normal(0,.0006); th=.007+.011*sm(.0,.55,vv)+(.012 if j>2 else 0)
            Q=np.stack(np.broadcast_arrays(np.abs(u)-hx,np.maximum(e+cusp-k,k-H-.012),np.maximum(n-nf,-n-th)))+.0042; s_=L(np.maximum(Q,0))+np.minimum(Q.max(0),0)-.0042; D2=np.where(s_<D,D,np.minimum(D2,s_)); D=np.minimum(D,s_)
            inz=np.abs(r)<=1.03; gl=np.where(inz,e+H-.0095*np.clip(np.abs(r),0,1)**2.2-.003,gl)
    gl=np.where(gl>5,.035,gl); gu=np.maximum(np.maximum(gl-k,k-(.080 if sg>0 else .050)),np.maximum(n-.0062-.0025*np.sin(tt*230)*0-.004*sm(.0,.03,k-gl),-n-.024))
    gu=gu+.0; A=np.minimum(D,D2+0)+far; S=su(A,gu+far,.0016); v,f=mesh(S,lo,h); v,f=fs.simplify(v.astype(np.float32),f,target_reduction=.72,agg=3)
    from scipy.ndimage import map_coordinates
    g=((v-np.array(lo))/h).T; sa=lambda a:map_coordinates(np.broadcast_to(a,x.shape).astype(F),g,order=1,mode='nearest'); da,dg,d_2,kk=sa(D),sa(gu),sa(D2),sa(k); gum=sm(-.0012,.0012,da-dg); gap=np.exp(-((d_2-da)/.0035)**2); root=sm(.018,.046,kk); edge=sm(.010,.0,kk)
    return v.astype(np.float32),f.astype(np.int32),np.stack([gum,gap,root,edge],-1).astype(np.float32)
G_=lambda x,s:np.exp(-(x/s)**2)
def color(m,kind):   # цвет эмали, десны и грязи между зубами
    en,dk,gm={'clown':((.62,.53,.38),(.10,.045,.025),(.20,.022,.024)),'host':((.70,.67,.60),(.12,.07,.05),(.30,.05,.05)),'devil':((.70,.66,.57),(.10,.03,.02),(.26,.010,.010)),'lux':((.86,.85,.82),(.25,.18,.15),(.42,.10,.10)),'robo':((.86,.60,.24),(.10,.05,.02),(.55,.32,.12))}[kind]; en,dk,gm=map(np.array,(en,dk,gm)); g,gp,rt,ed=m.T[...,None]
    c=en*(1-.22*rt*np.array([.4,.8,1.3])); c=c*(1-.10*ed)+np.array([.05,.06,.075])*.10*ed; c=c*(1-gp*.72)+dk*gp*.72; c=c*(1-g)+gm*g; ro=.16*(1-g)+.22*g; me=np.full_like(ro,1. if kind=='robo' else 0.); return np.concatenate([c,ro,me],-1).astype(np.float32)
if __name__=='__main__':
    O={}
    for n,a in dict(up=(UPT,.116,.150,-.2335,-.2925,1,.55,3),lo=(LOT,.100,.132,-.2070,-.3000,-1,.35,4)).items(): O[n+'_v'],O[n+'_f'],O[n+'_m']=arch(*a); print(n,O[n+'_v'].shape,O[n+'_f'].shape,O[n+'_v'].min(0),O[n+'_v'].max(0))
    np.savez_compressed('teeth.npz',**O)
