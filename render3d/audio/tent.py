# Акустика шатра: лучи летают внутри купола 42 м, стены из ткани, трибуны с людьми, опилки. python3 tent.py -> tent.npz
import numpy as np
from syn import *
B=[125,250,500,1000,2000,4000,8000]; R=21.; HW=5.2; HT=15.5 # радиус, высота стены, вершина купола
CAN=np.array([.42,.24,.15,.12,.12,.13,.16]); PPL=np.array([.30,.46,.62,.72,.78,.78,.80]); SAW=np.array([.12,.20,.34,.44,.52,.58,.62]); AIR=np.array([.0001,.0003,.0007,.0012,.0024,.0062,.021])
def trace(src,ear,yaw=np.pi/2,N=26000,B_=70,seed=1,L=2.4):
    r=rng(seed); v=r.normal(size=(N,3)); v/=np.linalg.norm(v,axis=1)[:,None]; p=np.tile(np.array(src,float),(N,1)); e=np.ones((N,7)); l=np.zeros(N)
    H=np.zeros((2,7,int(L*1000))); ax=np.array([np.cos(yaw-np.pi/2),np.sin(yaw-np.pi/2),0]); ER=.9
    for b in range(B_):
        # ближайшая поверхность: пол, стена-цилиндр, купол-конус
        tf=np.where(v[:,2]<-1e-6,-p[:,2]/v[:,2],1e9); A=(v[:,:2]**2).sum(1)+1e-12; Bq=(p[:,:2]*v[:,:2]).sum(1); C=(p[:,:2]**2).sum(1)-R*R; tw=(-Bq+np.sqrt(np.maximum(Bq*Bq-A*C,0)))/A
        k=(HT-HW)/R; # купол: z=HT-k*r
        a=(v[:,2]**2)-k*k*A; h=HT-p[:,2]; b2=-(h*v[:,2])-k*k*Bq; c=h*h-k*k*(p[:,:2]**2).sum(1); D=np.maximum(b2*b2-a*c,0); q=np.sqrt(D); s1=(-b2-q)/np.where(abs(a)<1e-9,1e-9,a); s2=(-b2+q)/np.where(abs(a)<1e-9,1e-9,a)
        def ok(s): return np.where((s>1e-4)&((HT-p[:,2]-v[:,2]*s)>=0),s,1e9)
        tc=np.minimum(ok(s1),ok(s2)); t=np.minimum(np.minimum(tf,tw),tc); w=np.argmin(np.stack([tf,tw,tc]),0); t=np.minimum(t,120)
        # слышит ли зритель луч на этом отрезке
        d=np.array(ear)-p; s=np.clip((d*v).sum(1),0,t); m=np.linalg.norm(d-v*s[:,None],axis=1)<ER; m&=s>0
        if b==0: m[:]=False # прямой звук добавляю отдельно
        if m.any():
            tt=((l+s)[m]/343*1000).astype(int); g=e[m]*np.exp(-AIR*(l+s)[m][:,None]*2); lat=-(v[m]@ax) # откуда пришёл: слева или справа
            for c_,sg in ((0,-1),(1,1)):
                il=np.stack([10**(np.clip(sg*lat,-1,1)*x/20) for x in (0,.8,2,3.5,5,6.5,8)],1); z=np.clip(tt+(sg*-lat*.33).astype(int),0,H.shape[2]-1)
                for f in range(7): np.add.at(H[c_,f],z,g[:,f]*il[:,f])
        p=p+v*t[:,None]; l+=t; rad=np.hypot(p[:,0],p[:,1]); n=np.zeros_like(p); fl=w==0; wl=w==1; ro=w==2
        n[fl,2]=1; n[wl,0]=-p[wl,0]/np.maximum(rad[wl],1e-6); n[wl,1]=-p[wl,1]/np.maximum(rad[wl],1e-6); z=1/np.sqrt(1+k*k); n[ro,2]=-z; n[ro,0]=-k*z*p[ro,0]/np.maximum(rad[ro],1e-6); n[ro,1]=-k*z*p[ro,1]/np.maximum(rad[ro],1e-6)
        al=np.where(fl[:,None],np.where((rad<7)[:,None],SAW,PPL),np.where((wl&(p[:,2]<3.2))[:,None],PPL*.8,CAN)); e=e*(1-al)
        sp=v-2*(v*n).sum(1)[:,None]*n; df=r.normal(size=(N,3)); df/=np.linalg.norm(df,axis=1)[:,None]; df=df+n; df/=np.linalg.norm(df,axis=1)[:,None]+1e-9
        sc=np.where(fl&(rad>=7),.75,np.where(fl,.4,.22)); v=np.where((r.random(N)<sc)[:,None],df,sp); p=p+n*1e-3
    return H/N/(np.pi*ER*ER)*4*np.pi
def synth(H,seed=5): # энергия по полосам -> живой хвост: много мелких отражений, у каждого уха свои
    n=H.shape[2]*SR//1000; o=np.zeros((n,2)); r=rng(seed); com=r.normal(size=n)
    for c in range(2):
        for f,b in enumerate(B):
            E=np.interp(np.arange(n)/SR*1000,np.arange(H.shape[2])+.5,H[c,f]); w=com*.35+r.normal(size=n)*.94
            if f==0: x=bp(w,None,b*1.41)
            elif f==6: x=bp(w,b/1.41,None)
            else: x=bp(w,b/1.41,b*1.41)
            x/=np.sqrt((x**2).mean()); o[:,c]+=x*np.sqrt(E/(SR/1000))
    return o
def rt(ir,b): # время затухания в полосе
    x=bp(ir.mean(1),b/1.41,b*1.41)**2; s=np.cumsum(x[::-1])[::-1]; s=10*np.log10(s/s[0]+1e-12); a=np.argmax(s<-5); c=np.argmax(s<-25); return (c-a)/SR*3
if __name__=='__main__':
    out={}
    for nm,src,ear in (('ring',(0,1.5,1.8),(0,-10.5,2.6)),('pa',(-7.5,2,6.5),(0,-10.5,2.6)),('pb',(7.5,2,6.5),(0,-10.5,2.6)),('seats',(13.5,4,3.),(0,-10.5,2.6)),('seatl',(-13.5,4,3.),(0,-10.5,2.6))):
        H=trace(src,ear,seed=len(nm)+ord(nm[0])); d=np.linalg.norm(np.array(src)-ear); ir=synth(H,ord(nm[-1])); ir*=d # относительно прямого звука уровня 1
        i0=int(d/343*SR); ir=ir[i0:]; n=int(1.9*SR); ir=ir[:n]*np.r_[np.ones(n-SR//4),np.linspace(1,0,SR//4)][:,None]; out[nm]=ir.astype(np.float32)
        e=(ir**2).sum(1); c50=10*np.log10((1+e[:int(.05*SR)].sum())/e[int(.05*SR):].sum()); print(nm,'до уха',round(d,1),'м, затухание',[round(rt(ir,b),2) for b in (125,500,1000,2000,4000)],'с, C50',round(c50,1),'дБ, хвост к прямому',round(10*np.log10(e.sum()/2),1))
    np.savez(__file__.replace('tent.py','tent.npz'),**out)
