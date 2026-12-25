# Общие кирпичи синтеза: всё считается формулами, чужих записей нет
import numpy as np
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
SR=44100
def T(d): return np.arange(int(d*SR))/SR
def rng(s): return np.random.default_rng(s)
def noise(d,s=0): return rng(s).normal(0,1,int(d*SR))
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: q=butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos')
    elif lo: q=butter(o,lo,'high',fs=SR,output='sos')
    else: q=butter(o,min(hi,SR*.49),'low',fs=SR,output='sos')
    return sosfilt(q,x,axis=0)
def res(x,f,bw): # один резонатор
    r=np.exp(-np.pi*bw/SR); return lfilter([(1-r*r)],[1,-2*r*np.cos(2*np.pi*f/SR),r*r],x)
def modal(fs,ds,am,d,s=0,at=.0006): # удар по предмету: набор затухающих собственных частот
    t=T(d); r=rng(s); o=sum(a*np.sin(2*np.pi*f*t+r.uniform(0,.6))*np.exp(-t/q) for f,q,a in zip(fs,ds,am)); return o*(1-np.exp(-t/at))
def dec(d,q,at=.001): t=T(d); return np.exp(-t/q)*(1-np.exp(-t/at))
def swp(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
def curve(d,*p): # кривая по точкам (доля, значение)
    return np.interp(np.linspace(0,1,int(d*SR)),[a for a,_ in p],[b for _,b in p])
def add(o,x,t,g=1.):
    i=int(round(t*SR)); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(o)-i)
    if n>0: o[i:i+n]+=x[:n]*g
    return o
def norm(x,p=.9): return x/(np.abs(x).max()+1e-9)*p
def sat(x,g=1.): return np.tanh(x*g)/np.tanh(g)
def fade(x,a=.003,b=.01):
    x=x.copy(); n=max(1,int(a*SR)); m=max(1,int(b*SR)); w=np.linspace(0,1,n); v=np.linspace(1,0,m)
    if x.ndim>1: w=w[:,None]; v=v[:,None]
    x[:n]*=w; x[-m:]*=v; return x
def conv(x,ir): return fftconvolve(x,ir,axes=0)
def saw(f): # пила без наложения спектра (polyBLEP)
    dt=f/SR; p=np.cumsum(dt)%1; y=2*p-1; a=p<dt; b=p>1-dt; q=p/dt; y=y-np.where(a,2*q-q*q-1,0); q=(p-1)/dt; return y-np.where(b,q*q+2*q+1,0)
