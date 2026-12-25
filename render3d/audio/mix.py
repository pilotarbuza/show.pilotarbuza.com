# Сведение: голос через колонки шатра, эффекты, зал, музыка. python3 audio/mix.py  (cues.json, lines.json) -> sound/<сцена>.wav, стерео
import sys,os,json,wave,subprocess,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from syn import *
from sfx import fx,scratch
from crowd import pan
import score as SC
from scipy.ndimage import maximum_filter1d,uniform_filter1d
C=json.load(open(D+'/../cues.json')); VC=os.environ.get('VC','/tmp/vc'); MU=os.environ.get('MU','/tmp/mu'); IR=dict(np.load(D+'/tent.npz')); W={}
SEQ=[['pro','in1','in2','in3','in4','in5','in6','in7'],['cannon'],['guil1','guil2'],['cof1','cof2','cof3'],['toa1','toa2'],['fin1','fin2','fin3','bis'],['idc'],['idd'],['idh'],['w1'],['w2'],['w3'],['l1'],['l2'],['l3']]
MASK=[('in3',1.20,3.05),('fin2',3.96,6.60)]   # сцена, с какой по какую секунду открыта маска
HALL={'pro','in7','cannon','cof3','toa1','toa2','bis'}; dB=lambda x:10**(x/20); N=lambda t:int(round(t*SR))
def film(f,t):   # время сцены -> время ролика
    c=0
    for a,b,d,k in f['segs']:
        if not k and a-1e-6<=t<=b+1e-6: return c+t-a
        c+=d
    return c
def rd(o,p): i=np.clip(p.astype(int),0,len(o)-2); u=np.clip(p-i,0,1)[:,None]; return o[i]*(1-u)+o[i+1]*u
def edge(g,x=110,y=None):
    x=min(x,len(g)//2); y=min(y or x,len(g)//2); g=g.copy(); g[:x]*=np.linspace(0,1,x)[:,None]; g[-y:]*=np.linspace(1,0,y)[:,None]; return g
def cut(o,a,b,d,k,j=0):   # лаги по замерам с концерта. Назад: лента рвёт с места, разгоняется и тормозит. Повтор: каждый следующий ниже и глуше. Пауза: тянется одна гласная и мигает вместе с кадром
    n=N(d); g=np.zeros((n,o.shape[1])); v=o.shape[1]==1
    if n<8: return g
    u=np.arange(n)/n
    if k=='hold':
        r=np.random.default_rng(int(a*1000)); m=N(.075); w=np.hanning(m)[:,None]; p=0
        while p<n:   # зёрна из последних 0,13 с, высота плавно уходит вниз на 5 полутонов
            f=2**(-5*(p/n)/12); y=rd(o,max(0,N(a)-N(.13)+r.uniform(0,.05)*SR)+np.arange(m)*f)*w; z=min(m,n-p); g[p:p+z]+=y[:z]; p+=m//3
        g=g*.8*np.where((np.arange(n)/SR*15).astype(int)%2==0,1,.38)[:,None]; return edge(g,200,900)
    if k=='rev' or (k=='stut' and d<abs(b-a)-.006):   # назад или рывок пластинки вперёд
        q=.30 if k=='rev' and d>.2 else .15; e=q*u+(1-q)*u*u*(3-2*u); g=rd(o,(a+(b-a)*e)*SR)
        if v: g=bp(g[:,0],180,3400)[:,None]*(.40 if k=='rev' else .7)   # назад голос идёт вполсилы и глухо: это намёк на перемотку, а не удар
        return edge(g,130,260)
    f=2**(-2*j/12); g=rd(o,(a+u*d*f)*SR)   # заедание: каждый повтор на 2 полутона ниже
    if v and j: g=bp(g[:,0],None,(9000,5200,3600,2600)[min(j,3)])[:,None]*(1-.12*j)
    return edge(np.where((u<.88)[:,None],g,0),90,60) if n<8 else np.r_[edge(g[:int(n*.88)],90,260),np.zeros((n-int(n*.88),g.shape[1]))]
def again(y):   # слово после перемотки: лента чуть раскручивается, слово сразу ясное, следом слабое эхо
    n=min(len(y),N(1.1)); t=np.arange(n)/SR; z=rd(y,np.maximum(0,t-.0060*(t/.16)*np.exp(1-t/.16))*SR); lo=bp(z[:,0],None,2200)[:,None]; w=np.clip(t/.09,0,1)[:,None]; z=lo*(1-w)+z*w
    e=bp(z[:,0]*np.interp(t,[0,.42,.60],[1,1,0]),350,3200); c=np.zeros(n)
    for q,k in ((.118,.13),(.236,.05)): i=N(q); c[i:]+=e[:-i]*k
    x=np.interp(t,[0,.9,1.1],[1,1,0])[:,None]; out=y.copy(); out[:n]=y[:n]*(1-x)+z*x+c[:,None]; return out
def film_bus(f,o):   # дорожка сцены -> дорожка ролика, стыки обычных кусков без провалов
    n=N(f['dur']); out=np.zeros((n,o.shape[1])); c=0.; pr=None; j=0
    for a,b,d,k in f['segs']:
        j=j+1 if k=='stut' and pr==(a,b,k) else 0; i=N(c); y=cut(o,a,b,d,k,j) if k else o[N(a):N(a)+N(d)].copy()
        if not k and pr and pr[2]=='rev' and o.shape[1]==1 and len(y)>2000: y=again(y)
        pr=(a,b,k); m=min(len(y),n-i); y=y[:m]
        if not k and m>400:
            x=np.linspace(0,1,110)[:,None]
            if a>1e-6: y[:110]*=x
            if b<f['len']-1e-3: y[-110:]*=x[::-1]
        out[i:i+m]+=y; c+=d
    return out
def lag_list(f):
    c=0.; r=[]
    for a,b,d,k in f['segs']:
        if k: r.append((c,d,k))
        c+=d
    return r
def chop_music(m,t0,L):   # музыка заикается вместе с картинкой, но доля не съезжает
    src=m.copy()
    for c,d,k in L:
        i,n=N(t0+c),N(d); 
        if i<n or i+n>len(m): continue
        if k=='rev': u_=np.arange(n)/n; y=rd(src,i-1-n*(.3*u_+.7*u_*u_*(3-2*u_))); y=np.stack([bp(y[:,q],None,1800) for q in (0,1)],1)*.62
        elif k=='stut': y=src[i-n:i]
        else:
            q=N(.05); z=src[i-q:i]*np.hanning(q)[:,None]; y=np.zeros((n+q,2))
            for j in range(0,n,q//2): y[j:j+q]+=z
            y=y[:n]*np.linspace(1,.4,n)[:,None]
        x=min(90,n//3); w=np.linspace(0,1,x)[:,None]; y=y.copy(); y[:x]*=w; y[-x:]*=w[::-1]; m[i:i+n]=y; src[i:i+n]=y if k=='stut' else src[i:i+n]
    return m
def lp_sweep(x,fc):   # фильтр, который открывается во времени: смесь срезов
    B=[180,360,720,1500,3200,7000]; Y=[bp(x,None,b) for b in B]+[x]; L=np.log(np.array(B+[20000.])); v=np.interp(np.arange(len(x)),np.linspace(0,len(x)-1,len(fc)),np.log(fc)); p=np.clip(np.interp(v,L,np.arange(7)),0,6); i=np.minimum(p.astype(int),5); u=(p-i)[:,None]; o=np.zeros_like(x)
    for k in range(6): m=i==k; o[m]=Y[k][m]*(1-u[m])+Y[k+1][m]*u[m]
    return o
def env(x,a=.012,r=.32):   # огибающая голоса для приглушения музыки
    e=np.abs(x); k=SR//200; m=len(e)//k; e=e[:m*k].reshape(m,k).max(1); o=np.zeros(m); y=0.; ca,cr=np.exp(-1/(200*a)),np.exp(-1/(200*r))
    for i,v in enumerate(e): y=v+(y-v)*(ca if v>y else cr); o[i]=y
    return np.interp(np.arange(len(x)),np.arange(m)*k,o)
def crowd(kind,d,i=0,a=.02,r=1.2,s0=0.):
    if kind not in W: W[kind]=np.load(f'/tmp/crowd_{kind}.npy').astype(np.float64)
    x=W[kind]; n=N(d); j=N(s0+(i*5.7)%9) if kind!='cheer' else N(s0+(i*.31)%1); y=np.take(x,np.arange(j,j+n)%len(x),0); t=np.arange(n)/SR; return y*(np.minimum(1,t/a)*np.clip((d-t)/r,0,1))[:,None]
def song(n):   # SONGS=0: открытая версия, вместо песен своя 8-битная музыка с тем же темпом
    if os.environ.get('SONGS')=='0': y=SC.anthem(n); return y*dB(-11-lufs(y)[0])
    return np.fromfile(f'{MU}/{n}.f32',np.float32).reshape(-1,2).astype(np.float64)
def seq(S):
    T0={}; c=0.
    for id in S: T0[id]=c; c+=C[id]['dur']
    L=c; n=N(L+3.2); vo=np.zeros(n); fxb=np.zeros((n,2)); cr=np.zeros((n,2)); mu=np.zeros((n,2)); wet=np.zeros(n); air=np.zeros(n); air2=np.zeros(n); loop=S[0] in('idc','idd','idh')
    for id in S:
        f=C[id]; t0=T0[id]; m=N(f['len']+3.5); v=np.zeros((m,1)); x=np.zeros((m,2)); cnt={}; Q=f['cue']; hall=id in HALL; i0,i1=N(t0),min(n,N(t0+f['dur']))
        wet[i0:]=1. if hall else .55; hits=[t for t,k,q in Q if q in('boom','chop')]
        for t,k,q in Q:
            if k=='say': y=np.fromfile(f'{VC}/{q}.f32',np.float32).astype(np.float64); add(v[:,0],y,t); continue
            i=cnt[q]=cnt.get(q,-1)+1; u=film(f,t)
            if q=='murmur': continue
            nx=[h for h in hits if h>t+.05]; nxf=film(f,nx[0]) if nx else f['dur']
            if q in('roll','riser','fuse'): add(fxb,fx(q,i,min(3.2,max(.5,nxf-u))),t0+u); continue
            if q=='jet': add(fxb,fx(q,i,3.1),t0+u); continue
            if q=='scan': add(fxb,fx(q,i,f['dur']-u),t0+u); continue
            if q=='sizzle': add(fxb,fx(q,i,2.6 if id=='toa1' else 2.1),t0+u); continue
            if q=='crowd':
                big=id=='bis' or (id=='in7' and u>8); d=min(6.5 if big else 3.2,L+3-(t0+u)); add(cr,crowd('cheer',d,i,.10,d*.7),t0+u,.62 if big else .42); add(cr,crowd('claps',d+.4,i,.35,d*.6),t0+u+.12,.72 if big else .46); continue
            if q in('boom','boom2','chop','thud','steam','down','ding','shing','whoosh','whip'): add(fxb,fx(q,i),t0+u); continue   # большие удары не режутся лагами
            add(x,fx(q,i),t)
        if id=='pro': add(cr,crowd('murmur',f['dur']+2.2,0,.5,1.6),t0,.55)
        elif hall: add(cr,crowd('murmur',f['dur']+.3,len(id),.25,.3),t0,.26)
        elif not loop: add(cr,crowd('murmur',f['dur']+.3,len(id)+int(id[-1]) if id[-1].isdigit() else 1,.25,.3),t0,.10)
        vo[i0:i0+N(f['dur'])]+=film_bus(f,v)[:,0]; y=film_bus(f,x); fxb[i0:i0+len(y)]+=y
        for q,(c_,d_,k_) in enumerate(lag_list(f)):   # звук самой ленты: щелчок, визг перемотки снизу вверх, стоп
            if k_=='rev' and d_>.2: add(fxb,fx('rewind',q,d_),t0+c_); add(fxb,fx('click2',q),t0+c_-.004); add(fxb,fx('tstop',q),t0+c_+d_-.015)
            elif k_=='rev': add(fxb,fx('scr1',q,d_)*.6,t0+c_)
            elif k_=='stut': add(fxb,fx('tick2',q),t0+c_)
            else: add(fxb,fx('click2',q),t0+c_); add(fxb,fx('tstop',q),t0+c_+d_-.015)
        if id not in('pro','fin2','fin3','bis','in7'):
            y=SC.score(id,f['dur']); y=y*dB(-4.5); 
            if not loop: q=N(f['dur']+(.9 if id==S[-1] else .25)); y=y[:q].copy(); y[-N(.2):]*=np.linspace(1,0,N(.2))[:,None]
            z=np.zeros((n,2)); add(z,y,t0); mu+=chop_music(z,t0,lag_list(f))
    if S[0]=='pro':   # Cadillac: заставка, глухо за стенкой в первой сцене, стоп на «тсс», потом удар на открытии шоу
        K=song('Cadillac'); G=dB(-6.0); a=np.zeros((n,2)); e=T0['in1']+film(C['in1'],1.04); y=K[:N(e)].copy(); t=np.arange(len(y))/SR; off=T0['pro']+7.98; fc=np.interp(np.linspace(0,e,900),[0,4.3,4.571,off-.03,off+.06,e],[2600,5200,20000,20000,420,300]); y=lp_sweep(y,fc); q=N(.26); y[-q:]=y[np.clip((len(y)-q+np.cumsum(np.linspace(1,.05,q))).astype(int),0,len(y)-1)]*np.linspace(1,.2,q)[:,None]; a[:len(y)]+=y*G; add(fxb,norm(scratch(1,0),dB(-9)),e-.10)
        u=T0['in7']+film(C['in7'],9.35); s0=22.857-(u-T0['in7']); i=N(s0); b0=N(T0['in7']); m=min(n-b0,N(C['in7']['dur']+2.6)); y=K[i:i+m].copy(); T_=np.arange(m)/SR; du=u-T0['in7']; fc=np.interp(np.linspace(0,m/SR,900),[0,5.0,5.2,7.5,du-.35,du-.02,du,99],[380,520,260,420,1700,2600,20000,20000]); y=lp_sweep(y,fc); g=np.interp(T_,[0,.6,5.0,5.2,du-.4,du-.12,du-.1,du,C['in7']['dur']-.7,C['in7']['dur']+2.4],[0,.42,.50,.40,.62,.62,.06,1,1,0]); z=np.zeros((n,2)); add(z,y*g[:,None]*G,T0['in7']); L7=[q for q in lag_list(C['in7']) if q[0]+q[1]<du-.2]; mu+=a+chop_music(z,T0['in7'],L7)
    if 'fin2' in S:   # WATAFUK: тихо из-под финального монолога, удар на «Во!», поклон, последний удар на такте
        K=song('WATAFUK'); drop=T0['fin3']+film(C['fin3'],2.15); s0=11.034-(drop-T0['fin2']); st_=T0['fin2']; 
        if s0<0: st_-=s0; s0=0
        m=n-N(st_); y=K[N(s0):N(s0)+m].copy(); T_=np.arange(len(y))/SR; dr=drop-st_; end=T0['bis']+16*60/87-st_; fc=np.interp(np.linspace(0,len(y)/SR,1200),[0,dr-3.2,dr-.6,dr-.02,dr,99],[600,900,2600,4200,20000,20000]); y=lp_sweep(y,fc); g=np.interp(T_,[0,1.2,dr-3,dr-.15,dr-.13,dr,end,end+.02,end+.5],[0,.38,.50,.80,.10,1,1,.55,0]); z=np.zeros((n,2)); add(z,y*g[:,None]*dB(-6.2),st_); LG=[(T0['fin3']-T0['fin2']+q[0],*q[1:]) for q in lag_list(C['fin3'])]+lag_list(C['fin2']); mu+=chop_music(z,T0['fin2'],LG)
    if S[0]=='pro':   # конец шестой сцены: лента садится вместе со светом
        a=T0['in6']+film(C['in6'],C['in6']['cue'][0][0]); i=N(T0['in6']+film(C['in6'],3.98)); q=N(.62); y=vo[i:i+N(.5)].copy()
        if len(y): p=np.cumsum(np.linspace(1,.42,q)); vo[i:i+q]=np.interp(p,np.arange(len(y)),y)*np.linspace(1,.55,q)
    mk=np.zeros(n)   # пока маска открыта и звучит голос, эффекты и музыка отходят
    for id,a,b in MASK:
        if id in S: i,j=N(T0[id]+film(C[id],a)),N(T0[id]+film(C[id],b)); mk[i:j]=1
    mk=uniform_filter1d(mk,N(.12))
    # голос: ровнее, теснее, как из колонок под куполом
    e=env(vo,.006,.12)+1e-5; g=np.minimum(1,(e/.22)**-.38); g=np.where(e<.02,1,g); v=vo*g*1.25; 
    for id in S:   # объявление в аэропорту: узкая полоса и гонг перед ним
        if id=='cof2': a,b=N(T0[id]),N(T0[id]+C[id]['dur']); y=np.zeros(n); y[a:b]=v[a:b]; w=sat(bp(y,420,3300)*1.5,1.8)*.62; v=v-y+w; add(fxb,fx('chime')*.55,T0[id]-.45)
    pa=sat(bp(v,150,7200),1.25)*.95; k=N(.0075); L_=v*.55+pa*.45; early=np.stack([L_,np.r_[np.zeros(k),pa[:-k]]*.22+L_*.88],1); early[:,0]+=np.r_[np.zeros(2*k),pa[:-2*k]]*.10
    s=pa*wet*(1-.55*mk); hz_=lambda x:bp(x,170,6500); tail=np.stack([conv(hz_(s),IR['pa'][:,0])+.35*conv(hz_(s),IR['pb'][:,0]),conv(hz_(s),IR['pb'][:,1])+.35*conv(hz_(s),IR['pa'][:,1])],1)[:n]
    pw=lambda x:np.sqrt((x**2).mean()+1e-12); kv=pw(early[np.abs(vo)>.01] if (np.abs(vo)>.01).any() else early); 
    if kv>1e-5: early*=.170/kv; q=(np.abs(vo)>.01); tail*=(.170*dB(-5.4))/pw(tail[q]) if q.any() else 0   # в общих сценах хвост на 5 дБ тише прямого голоса, у будки ещё на 5
    else: tail*=0
    sl=np.zeros((n,2)); sd=N(.118); sl[sd:,0]+=pa[:-sd]*wet[:-sd]*.055; sd=N(.151); sl[sd:,1]+=pa[:-sd]*wet[:-sd]*.05   # отзвук от дальней стенки
    V=early+tail+sl
    fw=np.stack([conv(bp(fxb[:,0]*wet,120,8000),IR['ring'][:,0]),conv(bp(fxb[:,1]*wet,120,8000),IR['ring'][:,1])],1)[:n]*.30; mw=np.stack([conv(bp(mu[:,0]*wet,200,6000),IR['pa'][:,0]),conv(bp(mu[:,1]*wet,200,6000),IR['pb'][:,1])],1)[:n]*.16
    d=env(vo); du=np.clip(d/.10,0,1); song_=np.zeros(n)
    m=(mu+mw)*dB(-10.0*du-7*mk*du)[:,None]; k=env(fxb.mean(1),.004,.22); m*=dB(-4.5*np.clip(k/.55,0,1))[:,None]; c_=(cr*2.2)*dB(-6*du)[:,None]
    fx_=(fxb*.80+fw)*dB(-6.5*du-9*mk*(.35+.65*du))[:,None]; o=V+fx_+m+c_
    if loop: q=N(L); o[:n-q]+=o[q:]; o=o[:q]
    return o,T0,L,dict(voice=V,music=m,fx=fx_,crowd=c_,duck=du)
def limit(x,th=.86):   # мягкий сжим и потолок
    p=uniform_filter1d(maximum_filter1d(np.abs(x).max(1),331),331); return x*np.minimum(1,th/np.maximum(p,1e-6))[:,None]
def glue(x): e=env(np.abs(x).max(1),.02,.25)+1e-6; return x*np.minimum(1,(e/.42)**-.30)[:,None]
def lufs(x): r=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Summary')[-1]; g=lambda k:float(r.split(k)[1].split()[0]); return g('I:'),g('Peak:')
if __name__=='__main__':
    from multiprocessing import Pool
    for k in ('murmur','cheer','claps'): crowd(k,.1)
    with Pool(4) as P: R=P.map(seq,SEQ,1)
    os.makedirs(D+'/../sound',exist_ok=True); allx=np.concatenate([glue(o)[:N(L)] for o,_,L,_ in R]); I,_=lufs(limit(allx)); G=dB(-15.5-I); print('громкость до выравнивания',I,'поправка',round(-15.5-I,1),'дБ'); rep={}
    for S,(o,T0,L,B) in zip(SEQ,R):
        y=limit(glue(o)*G); I,pk=lufs(y[:N(L)]); np.save(f'/tmp/mix_{S[0]}.npy',y.astype(np.float32)); np.savez(f'/tmp/bus_{S[0]}.npz',**{k:v.astype(np.float32)*G for k,v in B.items()},t0=np.array(list(T0.values())))
        for id in S:
            a=N(T0[id]); n=N(C[id]['dur']); w=y[a:a+n].copy(); nxt=S[-1]!=id or S[0] in('idc','idd','idh')
            if not nxt: q=min(n//4,N(.35)); w[-q:]*=(np.linspace(1,0,q)**1.0)[:,None]
            q=wave.open(f'{D}/../sound/{id}.wav','wb'); q.setnchannels(2); q.setsampwidth(2); q.setframerate(SR); q.writeframes((np.clip(w,-1,1)*32767).astype('<i2').tobytes()); q.close()
        print(' '.join(S),'| %.1f с, %.1f LUFS, пик %.1f дБ'%(L,I,pk))
