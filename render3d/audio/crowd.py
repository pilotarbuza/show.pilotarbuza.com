# Зал: гул, возгласы и аплодисменты, всё синтезом. python3 crowd.py -> crowd.npz (по 24 с каждой дорожки, стерео)
import sys,numpy as np
from syn import *
VOW=[((700,1150,2500),(90,110,160)),((480,850,2450),(80,90,150)),((330,1900,2550),(70,120,170)),((360,700,2400),(70,80,150)),((560,1650,2450),(80,120,160))]   # а о и у э
def pan(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)
def slow(r,n,hz): k=max(4,int(n/SR*hz)+3); return np.interp(np.linspace(0,k-1,n),np.arange(k),r.normal(size=k))
def talker(d,s,lo=88,hi=235):   # один человек бормочет: слоги, паузы, гласные перетекают
    r=rng(s); n=int(d*SR); f0=np.exp(r.uniform(np.log(lo),np.log(hi)))*np.exp(.10*slow(r,n,1.6)); t=0.; amp=np.zeros(n); W=np.zeros((len(VOW),n))
    while t<d:
        for _ in range(r.integers(3,12)):
            L=r.uniform(.10,.24); a,b=int(t*SR),int(min(d,t+L)*SR)
            if b-a<200: break
            e=np.sin(np.linspace(0,np.pi,b-a))**.7*r.uniform(.5,1); amp[a:b]=e; W[r.integers(len(VOW)),a:b]=1; t+=L*r.uniform(.8,1.1)
            if t>=d: break
        t+=r.uniform(.15,1.3)
    src=saw(f0)*.8+r.normal(size=n)*.10; o=np.zeros(n)
    for w,(F,B) in zip(W,VOW):
        if w.any(): x=src*w*amp; o+=sum(g*res(x,f*(1.12 if lo>150 else 1),b) for f,b,g in zip(F,B,(1,.6,.25)))
    return bp(o,130,2600)
def shout(d,s):   # одно «у-у» или «а-а» из зала
    r=rng(s); L=r.uniform(.6,1.7); n=int(L*SR); hi=r.random()<.45; f=(r.uniform(250,430) if hi else r.uniform(150,260))*np.interp(np.linspace(0,1,n),[0,.18,.55,1],[.82,1.12,1.05,.78])*(1+.012*np.sin(2*np.pi*r.uniform(4.5,6.5)*np.arange(n)/SR)); F,B=VOW[r.choice([0,1,3,3,1])]; x=saw(f)*.8+r.normal(size=n)*.16
    o=sum(g*res(x,q*(1.14 if hi else 1),b) for q,b,g in zip(F,B,(1,.7,.35))); return fade(o*np.sin(np.linspace(0,np.pi,n))**.6,.05,.2)
def whistle(s):
    r=rng(s); L=r.uniform(.35,.8); n=int(L*SR); a=r.uniform(1700,2300); f=a*np.interp(np.linspace(0,1,n),[0,.35,.6,1],[1,1.35,1.2,1.75 if r.random()<.5 else .9]); return fade(swp(f)+bp(r.normal(size=n),a,a*1.8)*.12,.03,.09)
def claps(d,N,s,rate=(3.1,5.2)):   # хлопки: у каждого свои ладони, темп и место
    n=int(d*SR); o=np.zeros((n+SR,2)); r=rng(s); K=26
    for b in range(K):
        fc=np.exp(r.uniform(np.log(750),np.log(2700))); imp=np.zeros((n+SR,2))
        for q in range(max(1,N//K)):
            q=r.uniform(*rate); p=r.uniform(-1,1); g=r.uniform(.35,1)**1.5; t=np.cumsum(np.clip(r.normal(1/q,.035,int(d*q)),.12,.6))+r.uniform(0,.3); t=t[t<d]; i=((t+r.normal(0,.006,len(t)))*SR).astype(int).clip(0,n); a=(p+1)*np.pi/4; h=g*r.uniform(.6,1,len(i)); np.add.at(imp[:,0],i,h*np.cos(a)); np.add.at(imp[:,1],i,h*np.sin(a))
        m=int(.045*SR); k=rng(s*97+b).normal(size=m)*np.exp(-np.arange(m)/SR/r.uniform(.005,.012)); k=bp(k,fc*.62,fc*1.7)+.25*bp(k,2500,8000); o+=conv(imp,k[:,None])[:n+SR]
    return o[:n]
if __name__=='__main__':
    D=24.; n=int(D*SR); Z=np.load(__file__.replace('crowd.py','tent.npz')); part=sys.argv[1]; r=rng(3); wet=lambda x,k=.8:x+conv(x,np.stack([Z['seatl'][:,0]+.5*Z['seats'][:,0],Z['seats'][:,1]+.5*Z['seatl'][:,1]],1))[:len(x)]*k
    if part=='murmur':
        o=np.zeros((n,2))
        for i in range(44): o+=pan(norm(talker(D,500+i,*((88,150) if i%2 else (165,250))),1)*r.uniform(.25,1),r.uniform(-1,1))
        o=wet(o,1.1); x=o
    elif part=='cheer':
        o=np.zeros((n+3*SR,2))
        for i in range(210):   # вал возгласов: густо в начале, потом редеет
            add(o,pan(norm(shout(1,900+i),1)*r.uniform(.2,1),r.uniform(-1,1)),r.exponential(2.2)%(D-2) if i<150 else r.uniform(0,D-2))
        for i in range(9): add(o,pan(whistle(40+i)*.30,r.uniform(-.9,.9)),r.uniform(.1,7.5) if i<7 else r.uniform(7,18))
        x=wet(o[:n],1.1)
    else: x=wet(claps(D,230,11),.8)
    x=x/np.sqrt((x**2).mean())*.1; np.save(f'/tmp/crowd_{part}.npy',x.astype(np.float32)); print(part,np.abs(x).max())
