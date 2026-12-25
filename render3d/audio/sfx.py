# Эффекты: физика и формулы, стерео. fx(имя, номер по счёту, длина) -> (n,2)
import numpy as np
from syn import *
from crowd import pan
def st(x,w=.3,s=1):   # лёгкая ширина: у каждого уха свои ранние отражения
    n=len(x); o=np.zeros((n+2400,2)); r=rng(s); o[:n]+=x[:,None]
    for i in range(5):
        for c in range(2): k=int(r.uniform(180,2300)); o[k:k+n,c]+=x*w*r.uniform(.25,.6)*r.choice([-1,1])
    return o
def relay(i,d): return st(modal((92,181,410,1250),(.10,.06,.03,.012),(1,.6,.35,.3),.5,i)+bp(noise(.5,i),1500,6000)*dec(.5,.006)*.5+bp(saw(np.full(int(.5*SR),100.)),90,900)*dec(.5,.09)*.10,.35,i)
def bulb(i,d): k=2**((i%10)/24); x=modal((2130*k,3390*k,5230*k,7600*k),(.05,.035,.02,.01),(.5,.35,.3,.15),.45,i)+bp(noise(.45,i),2500,9000)*dec(.45,.004)*.6; t=T(.45); return st(x+bp(saw(np.full(len(t),100.)),700,3200)*np.exp(-t/.11)*.25,.3,i)
def gear(i,d):
    o=np.zeros(int(.75*SR)); t=.02
    for k in range(11): add(o,modal((640,1180,2350,3900),(.018,.014,.009,.005),(1,.7,.5,.3),.12,i*20+k)*(.55+.45*(k%2)),t); t+=.034+.0045*abs(k-4)
    return st(o+bp(noise(.75,i),300,900)*curve(.75,(0,0),(.1,.12),(.8,.10),(1,0)),.35,i)
def servo(i,d): f=curve(.5,(0,150),(.25,330),(.7,290),(1,170))*(1+.05*(i%3)); return st((bp(saw(f)+.5*saw(f*2.01),300,2600)+bp(noise(.5,i),900,2600)*.12)*curve(.5,(0,0),(.12,1),(.8,.8),(1,0)),.25,i)
def tuk(i,d): return st(modal((310,655,1130,1900),(.035,.026,.016,.008),(1,.7,.5,.3),.3,i)+bp(noise(.3,i),800,3500)*dec(.3,.004)*.4,.35,i)
def clack(i,d): return st(modal((195,790,1430,2320,3300),(.05,.03,.022,.014,.008),(.7,1,.7,.5,.3),.35,i)+bp(noise(.35,i),1200,6000)*dec(.35,.003)*.6,.35,i)
def click(i,d): return st(bp(noise(.2,i),1900,7000)*dec(.2,.004,.0002)+modal((1250,2600),(.018,.010),(.8,.6),.2,i),.3,i)
def zap(i,d):   # вспышка рентгена: короткий цифровой срыв плёнки
    n=int(.16*SR); r=rng(i); f=np.repeat(r.choice([220,330,494,740,1109,1480,2217],16),n//16+1)[:n]; q=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.35+np.repeat(r.uniform(-1,1,n//9+1),9)[:n]*.5; return st(bp(q*curve(.16,(0,1),(.35,.8),(.6,.25),(1,0))[:n],250,7500),.25,i)
def creak(i,d):   # скрип: сухое трение, дерево дёргается рывками
    D=.95; n=int(D*SR); r=rng(i+7); rate=curve(D,(0,26),(.3,70),(.6,95),(1,38))*(1+.25*np.interp(np.arange(n),np.linspace(0,n,14),r.normal(size=14))); ph=np.cumsum(rate)/SR; x=np.zeros(n); k=np.nonzero(np.diff(np.floor(ph)))[0]; x[k]=r.uniform(.5,1,len(k)); o=sum(g*res(x,f*(1+.04*(i%3)),b) for f,b,g in ((415,60,1),(930,90,.9),(1690,150,.7),(2850,260,.4))); return st(o*curve(D,(0,0),(.15,1),(.75,.8),(1,0))*9,.4,i)
def pop(i,d): n=int(.22*SR); f=curve(.22,(0,260),(.18,900),(1,1100))*(1+.07*(i%4)); return st(swp(f)[:n]*dec(.22,.035)[:n]+bp(noise(.22,i),700,4000)*dec(.22,.005)*.7,.3,i)
def down(i,d): D=1.7; f=curve(D,(0,196),(.12,185),(.5,82),(1,24)); x=sat(saw(f)*.6+saw(f*1.503)*.3,1.6); return st(bp(x,30,1500)*curve(D,(0,.9),(.5,.7),(1,0))+add(np.zeros(int(D*SR)),relay(i,0)[:,0]*1.2,0),.3,i)
def tail(D,s,c): return bp(noise(D,s),40,c)
def boom(i,d):
    D=3.4; t=T(D); f=30+95*np.exp(-t/.07); sub=swp(f)*np.exp(-t/.62); L=np.stack([bp(noise(D,i*9+c),35,2600)*np.exp(-t/.11)+bp(noise(D,i*9+c+3),30,520)*np.exp(-t/.55)*.9+bp(noise(D,i*9+c+5),30,160)*np.exp(-t/1.0)*1.1 for c in (0,1)],1); r=rng(i); c=np.zeros(len(t)); k=(r.exponential(.45,60)*SR).astype(int); k=k[k<len(c)]; c[k]=r.uniform(.2,1,len(k)); c=bp(c,900,5200)*2.0; return sat(np.stack([sub*1.15+L[:,0]*1.3+c,sub*1.15+L[:,1]*1.3+np.roll(c,300)],1),1.7)*np.minimum(1,(D-t)/.4)[:,None]
def boom2(i,d): D=2.2; t=T(D); f=36+54*np.exp(-t/.10); return st(sat(swp(f)*np.exp(-t/.7),2)+modal((143,287,519),(.5,.3,.2),(.3,.2,.12),D,i)+bp(noise(D,i),40,900)*np.exp(-t/.05)*.8,.35,i)
def steam(i,d): D=1.9; return np.stack([bp(noise(D,i*5+c),2200,12000)*curve(D,(0,0),(.03,1),(.25,.55),(1,0)) for c in (0,1)],1)
def swish(D,lo,hi,i,a=-.8,b=.8,pk=.45):   # поток воздуха летит слева направо
    n=int(D*SR); fc=curve(D,(0,lo),(pk,hi),(1,lo*.8)); x=noise(D,i); o=np.zeros(n); B=np.geomspace(lo*.6,hi*1.5,9)
    for k in range(8): w=np.exp(-((np.log(fc)-np.log(np.sqrt(B[k]*B[k+1])))/.42)**2); o+=bp(x,B[k],B[k+1])*w*1.6
    o*=curve(D,(0,0),(pk,1),(1,0))**1.5; p=(curve(D,(0,a),(1,b))+1)*np.pi/4; return np.stack([o*np.cos(p),o*np.sin(p)],1)*1.4
def whoosh(i,d): s=1 if i%2 else -1; return swish(.75,260,2400,i,-.85*s,.85*s)
def whip(i,d): s=1 if i%2 else -1; return swish(.34,500,4800,i,-.95*s,.95*s,.6)*1.1
def fuse(i,d):
    n=int(d*SR); r=rng(i); x=np.zeros((n,2)); k=(r.uniform(0,1,int(d*900))**.75*n).astype(int).clip(0,n-1); x[k,r.integers(0,2,len(k))]=r.exponential(.4,len(k)); x=bp(x,2500,11000)*2.2+bp(np.stack([noise(d,i+3),noise(d,i+4)],1),3000,9000)*.10; return x*curve(d,(0,.2),(.1,.6),(.9,1),(1,.9))[:,None]
def riser(i,d):
    f=curve(d,(0,110),(.6,230),(1,560)); x=sum(saw(f*k) for k in (1,1.007,1.498,2.003))*.22; e=curve(d,(0,0),(.5,.35),(.97,1),(1,0)); n=np.stack([noise(d,i+c) for c in (1,2)],1); u=curve(d,(0,0),(1,1)); lo,hi=bp(n,300,1500),bp(n,1800,9000); return (bp(x,120,4500)[:,None]+lo*((1-u)*.5)[:,None]+hi*(u*.55)[:,None])*e[:,None]
def roll(i,d):   # барабанная дробь перед трюком
    o=np.zeros((int((d+.4)*SR),2)); r=rng(i); t=0.; j=0
    while t<d-.01:
        u=t/d; g=(.30+.70*u**1.4)*r.uniform(.75,1); x=bp(noise(.16,j*3+i),1400,8500)*dec(.16,.028)+modal((188,331),(.05,.03),(.55,.3),.16,j); add(o,pan(x*g,(-.22,.22)[j%2]),t); t+=.052+.012*(1-u)+r.normal(0,.0025); j+=1
    return o
def shing(i,d): D=1.3; x=modal((1730,2870,4310,5930,7710,9650),(.55,.48,.40,.30,.22,.15),(.35,.5,.55,.45,.35,.25),D,i); u=T(D); return st(x*(1-np.exp(-u/.03))+bp(noise(D,i),3500,12000)*curve(D,(0,0),(.05,1),(.2,.12),(1,0))*.6,.35,i)
def chop(i,d):   # тяжёлый нож, плаха и хруст
    D=1.6; t=T(D); x=swp(38+80*np.exp(-t/.05))*np.exp(-t/.26)*1.1+modal((132,268,415,690),(.16,.10,.07,.04),(.9,.7,.5,.4),D,i)+bp(noise(D,i),200,5000)*np.exp(-t/.018)*1.1+modal((2380,3920,6110),(.7,.5,.3),(.14,.12,.08),D,i+2); r=rng(i)
    for q in range(9): add(x,bp(noise(.05,q+i*3),700,4500)*dec(.05,.006)*r.uniform(.4,.9),.015+q*.013)
    return st(sat(x,1.5),.4,i)
def boing(i,d): D=1.05; t=T(D); f=(118+20*(i%2))*(1+.42*np.exp(-t/.09)); m=np.sin(2*np.pi*np.cumsum(11.5+9*np.exp(-t/.3))/SR)*np.exp(-t/.42); x=saw(f*(1+.16*m)); o=sum(g*res(x,q,90) for q,g in ((420,.9),(900,.6))); return st((o+bp(x,1200,3600)*(.4+.5*m))*np.exp(-t/.33)*np.minimum(1,t/.003),.3,i)
def slap(i,d): return st(bp(noise(.3,i),500,5200)*dec(.3,.014,.0003)+modal((205,390),(.035,.02),(.8,.4),.3,i),.45,i)
def tick(i,d): k=1 if i%2 else .84; return st(modal((2150*k,3260*k,5100*k),(.020,.014,.008),(1,.7,.4),.2,i)+modal((610*k,),(.03,),(.5,),.2,i),.3,i)
def stamp(i,d): return st(modal((84,162,300),(.09,.05,.03),(1.2,.6,.3),.45,i)+bp(noise(.45,i),500,3800)*dec(.45,.013)*.8,.35,i)
def ding(i,d): return st(modal((1568,1574,4327,8480,3140),(1.1,1.0,.45,.2,.5),(.6,.5,.35,.15,.18),2.2,i)+bp(noise(2.2,i),3000,9000)*dec(2.2,.004)*.4,.35,i)
def thud(i,d): D=.8; t=T(D); return st(swp(42+70*np.exp(-t/.045))*np.exp(-t/.17)*1.2+bp(noise(D,i),60,1500)*np.exp(-t/.022)*.9,.4,i)
def scan(i,d): t=T(d); m=.5+.5*np.sin(2*np.pi*.42*t-1.4); x=saw(np.full(len(t),110.))+saw(np.full(len(t),110.7)); a,b=bp(x,150,700),bp(x,700,3200); h=np.sin(2*np.pi*(1450+620*m)*t*0+2*np.pi*np.cumsum(1450+620*m)/SR)*.10; q=a*.55+b*m*.55+h*m; return np.stack([q*(1-.7*m),q*(.3+.7*m)],1)*curve(d,(0,0),(.03,1),(.96,1),(1,0))[:,None]
def beep(i,d): o=np.zeros(int(.62*SR)); [add(o,np.sign(np.sin(2*np.pi*1245*T(.11)))*.4*curve(.11,(0,1),(.9,1),(1,0)),q) for q in (0,.19,.38)]; return st(bp(o,500,5000),.25,i)
def sinf(f): return np.sin(2*np.pi*np.cumsum(f*np.ones(1) if np.ndim(f) else f)/SR)
def click2(i,d): return click(i,d)   # щелчок ленты в лагах, тише кнопочного
def rewind(i,d):   # перемотка: визг снизу вверх 0,9 -> 1,3 кГц, как на концерте, и шелест ленты
    d=max(.12,d); n=int(d*SR); t=np.arange(n)/SR; f=(880+30*(i%4))*(1.48)**(t/d); w=np.minimum(1,t/.02)*np.clip((d-t)/.05,0,1)*(1-.35*np.abs(np.sin(2*np.pi*17*t))); o=(sinf(f)+.25*sinf(2*f))*.32+bp(noise(d,i)[:n],1200,5200)*.5; return st(o*w,.35,i)
def tstop(i,d):   # лента встала: короткий глухой удар
    D=.14; n=int(D*SR); t=np.arange(n)/SR; return st(sinf(150*np.exp(-t*16)+48)*np.exp(-t*26)+bp(noise(D,i)[:n],400,2600)*np.exp(-t*90)*.5,.1,i)
def tick2(i,d): D=.03; n=int(D*SR); t=np.arange(n)/SR; return st(bp(noise(D,i)[:n],1200,7000)*np.exp(-t*260),.2,i)
def scr1(i,d):   # короткий рывок пластинки
    d=max(.05,d); n=int(d*SR); u=np.arange(n)/n; return st((bp(noise(d,i)[:n],600,5200)*.7+saw(300+1100*np.sin(np.pi*u))*.25)*np.sin(np.pi*u),.3,i)
def jet(i,d): n=np.stack([noise(d,i+c) for c in (0,1)],1); e=curve(d,(0,0),(.06,1),(.7,.75),(1,0)); b=curve(d,(0,1),(1,.15)); t=T(d); return (bp(n,35,420)*1.5+bp(n,400,3200)*(.55*b)[:,None]+bp(n,3000,11000)*(.25*b*b)[:,None])*(1+.25*np.sin(2*np.pi*23*t))[:,None]*e[:,None]
def sizzle(i,d):
    n=int(d*SR); r=rng(i); x=np.zeros((n,2)); k=r.integers(0,n,int(d*420)); x[k,r.integers(0,2,len(k))]=r.exponential(.5,len(k)); return (bp(x,1800,10000)*2.0+bp(np.stack([noise(d,i+1),noise(d,i+2)],1),4200,12000)*.16)*curve(d,(0,0),(.1,.8),(.85,1),(1,0))[:,None]
def scratch(i,d):   # рука тормозит пластинку
    D=.42; n=int(D*SR); f=curve(D,(0,1500),(.3,300),(.45,1250),(.7,240),(1,90)); return st((bp(noise(D,i),500,5000)*.7+saw(f)*.30)*curve(D,(0,1),(.3,.35),(.45,1),(.9,.3),(1,0)),.3,i)
def chime(i,d): o=np.zeros(int(2.4*SR)); [add(o,modal((f,2*f,3*f),(.7,.35,.18),(1,.28,.10),1.7,q,.004),q*.42) for q,f in enumerate((783.99,659.26,523.25))]; return st(o,.3,i)
# громкость каждого эффекта относительно голоса, дБ пика
DB=dict(relay=-9,bulb=-13,gear=-13,servo=-17,tuk=-10,clack=-9,click=-14,zap=-17,creak=-14,pop=-9,down=-8,boom=-1.0,boom2=-4,steam=-15,whoosh=-12,whip=-11,fuse=-16,riser=-11,roll=-12,shing=-12,chop=-2,boing=-12,slap=-9,tick=-13,stamp=-6,ding=-12,thud=-6,scan=-24,beep=-15,rewind=-24,tstop=-19,tick2=-19,scr1=-19,click2=-22,jet=-16,sizzle=-17,scratch=-9,chime=-12)
C={}
def fx(n,i=0,d=1.):
    k=(n,i%8,round(d,2))
    if k not in C: x=globals()[n](i%8,d); C[k]=norm(x,10**(DB[n]/20)).astype(np.float32)
    return C[k]
if __name__=='__main__':
    import wave,time
    t0=time.time()
    for n in DB:
        x=fx(n,1,1.4); F=np.abs(np.fft.rfft(x.mean(1)))**2; f=np.fft.rfftfreq(len(x),1/SR); e=(x**2).sum(1); print(f"{n:8s}{len(x)/SR:5.2f}с пик {np.argmax(np.abs(x).max(1))/SR:.3f}с  спад90% {np.searchsorted(np.cumsum(e),.9*e.sum())/SR:.2f}с  центр {(F*f).sum()/F.sum():6.0f} Гц  конечность {np.isfinite(x).all()}")
    print(round(time.time()-t0,1),'с')
