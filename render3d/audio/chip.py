# 8-битная приставка: два квадрата, ступенчатый треугольник и шум, громкость меняется 60 раз в секунду, 16 уровней
import re,numpy as np
from syn import *
NT=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def hz(n): m=re.match(r'([A-G])([#b]?)(\d)',n); return 440*2**((NT[m[1]]+(m[2]=='#')-(m[2]=='b')+12*(int(m[3])+1)-69)/12)
def quant(e,n): k=SR//60; q=np.round(np.clip(e,0,1)*15)/15; return np.repeat(q,k)[:n] if len(q)*k>=n else np.pad(np.repeat(q,k),(0,n-len(q)*k),mode='edge')
def frames(n): return np.arange(n//(SR//60)+2)/60.
def pulse(f,duty): p=np.cumsum(f/SR); return bl(p,f)-bl(p+duty,f)
def bl(p,f): dt=f/SR; p=p%1; a=p<dt; b=p>1-dt; q=p/dt; y=2*p-1-np.where(a,2*q-q*q-1,0); q=(p-1)/dt; return y-np.where(b,q*q+2*q+1,0)
def note(f,L,duty=.25,env='lead',vib=True,g=1.,slide=None):
    n=int(L*SR); t=frames(n); k=SR//60
    if env=='lead': e=np.where(t<.03,1,.80-.30*np.minimum(1,t/.5))
    elif env=='pluck': e=np.exp(-t/.075)
    elif env=='bell': e=np.exp(-t/.16)
    elif env=='pah': e=np.exp(-t/.055)*.9
    else: e=np.ones(len(t))*.8
    r=t>L-.03; e=np.where(r,e*np.clip((L-t)/.03,0,1),e); F=np.full(len(t),float(f))
    if vib: F*=1+.007*np.sin(2*np.pi*6*t)*np.clip((t-.16)/.12,0,1)
    if slide: F*=2**(np.interp(t/L,[0,.25,1],[0,0,slide])/12)
    x=pulse(np.repeat(F,k)[:n],duty)*quant(e,n)*g; return fade(x,.0008,.002)
def arp(fs,L,duty=.125,env='pah',g=1.):   # аккорд одним голосом: ноты бегут каждый кадр
    n=int(L*SR); t=frames(n); k=SR//60; F=np.array(fs)[(np.arange(len(t))//1)%len(fs)]; e={'pah':np.exp(-t/.060),'pad':np.where(t<.05,.7,.5),'pluck':np.exp(-t/.10)}[env]; e=np.where(t>L-.03,e*np.clip((L-t)/.03,0,1),e); return fade(pulse(np.repeat(F,k)[:n],duty)*quant(e,n)*g,.0008,.002)
def tri(f,L,g=1.,drop=0,rel=.02):
    n=int(L*SR); t=np.arange(n)/SR; F=f*2**(-drop*t/L/12) if drop else np.full(n,float(f)); p=np.cumsum(F/SR)%1; x=np.floor(np.abs(p*2-1)*15.999)/7.5-1; x=bp(x,None,7000); return fade(x*g,.001,rel)
def nz(L,rate,d,g=1.,short=False,s=0):   # шумовой канал: регистр сдвига, короткий режим звенит
    n=int(L*SR); r=rng(s); m=int(n*rate/SR)+2; b=np.tile(r.choice([-1.,1.],93),m//93+1)[:m] if short else r.choice([-1.,1.],m); x=b[(np.arange(n)*rate/SR).astype(int)]; t=frames(n); return fade(x*quant(np.exp(-t/d),n)*g,.0005,.002)
def kick(g=1.): n=int(.13*SR); f=45+150*np.exp(-np.arange(n)/SR/.022); x=np.floor(np.abs((np.cumsum(f)/SR%1)*2-1)*15.99)/7.5-1; return fade(bp(x,None,5000)*np.exp(-np.arange(n)/SR/.055)*g,.0005,.01)
def snare(g=1.,s=0): return nz(.14,11000,.040,.75*g,s=s)
def hat(g=1.,s=0): return nz(.05,34000,.012,.40*g,s=s)
def crash(g=1.,s=0): return nz(1.0,26000,.28,.55*g,s=s)
