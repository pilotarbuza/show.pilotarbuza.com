from stage import *
from scipy.ndimage import gaussian_filter1d
import mimic,mouth; from mimic import IX
FPS=60; VO=json.load(open(D+'/lines.json',encoding='utf8')); LIP={k:dict(y=np.array(v['y'])/100,st=v['st'],ph=v['ph']) for k,v in json.load(open(D+'/lips.json')).items()}
def ez(k,x):
    if k=='s': return 0. if x<1 else 1.
    if k=='l': return x
    if k=='o': return 1-(1-x)**4
    if k=='i': return x**4
    if k=='b': c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
    if k=='e': return 1 if x>=1 else (0 if x<=0 else 1+2**(-9*x)*math.sin((x*8-.75)*2*PI/3)*1.0)
    return x*x*x*(x*(6*x-15)+10)
class Tr:   # дорожка: (секунда, значение[, плавность подхода])
    def __init__(s,*k): s.k=k
    def __call__(s,t):
        k=s.k
        if t<=k[0][0]: return np.array(k[0][1],float) if isinstance(k[0][1],(tuple,list)) else k[0][1]
        for a,b in zip(k,k[1:]):
            if t<b[0]:
                x=ez(b[2] if len(b)>2 else '',(t-a[0])/(b[0]-a[0])); A=np.array(a[1],float); B=np.array(b[1],float); r=A+(B-A)*x; return r if r.ndim else float(r)
        v=k[-1][1]; return np.array(v,float) if isinstance(v,(tuple,list)) else v
def val(q,t): return q(t) if callable(q) else q
class Shot:
    """Кадр шоу. Время сцены может заедать и идти назад: sh.gl = [('rev',сек,длина[,скорость]) | ('stut',сек,кусок,раз) | ('scr',сек,длина,раз) | ('hold',сек,пауза)]"""
    def __init__(s,name,dur): s.name=name; s.dur=dur; s.cue=[]; s.xr=[]; s.gl=[]; s.S=None; s.ps=[]; s.ex=[]; s.li={}; s.camt=None; s.rng=np.random.default_rng(len(name)*7+3)
    # карта времени: движения, поставленные под старую запись, растягиваются под новую. mp=[(новая сек, старая сек),…]; голос, лица, камера и лаги всегда в новом времени
    mp=None
    def om(s,t): return float(np.interp(t,*zip(*s.mp)))+max(0,t-s.mp[-1][0]) if s.mp else t
    def nt(s,t): return float(np.interp(t,*zip(*[q[::-1] for q in s.mp]))) if s.mp else t
    def say(s,id,t,p=None): s.cue.append([round(t,3),'say',id]); (p.vo.append((id,t)) if p else None); return t+VO[id]['d']
    def sfx(s,t,*n,new=False): t=t if new else s.nt(t); [s.cue.append([round(t,3),'sfx',x]) for x in n]
    def x(s,a,b,kind='neg'): a,b=s.nt(a),s.nt(b); s.xr.append([a,b,kind]); s.sfx(a,'zap',new=True)
    def segs(s):   # куски: (начало, конец по сцене, длительность, вид)
        o=[]; c=0.; P=lambda a,b,v=1.,k='': o.append((a,b,abs(b-a)/v if k!='hold' else v,k))
        for g in sorted(s.gl,key=lambda g:g[1]):
            k,t=g[:2]
            if t>c: P(c,t)
            if k=='rev': L=g[2]; P(t,t-L,g[3] if len(g)>3 else 1.5,'rev'); c=t-L
            elif k=='stut': [P(t-g[2],t,1.,'stut') for _ in range(g[3])]; c=t
            elif k=='scr':
                for _ in range(g[3]): P(t,t-g[2],2.,'rev'); P(t-g[2],t,1.7,'stut')
                c=t
            elif k=='hold': P(t,t,g[2],'hold'); c=t
        P(c,s.dur); return o
    @property
    def n(s): return round(sum(q[2] for q in s.segs())*FPS)
    def warp(s,f):   # кадр ролика -> (секунда сцены, вид, сколько секунд идёт этот кусок)
        u=(f-1)/FPS
        for a,b,d,k in s.segs():
            if u<d-1e-7: return a+(b-a)*(u/d),k,u
            u-=d
        return s.dur-1/FPS,'',9
    def flash(s,f):   # рентген: 1 негатив, 2 зелёный
        t,k,u=s.warp(f)
        if k=='rev': return 1 if u<.05 else (0 if .10<u<.15 else 2)
        if k=='stut': return 1 if u<.034 else 0
        if k=='hold': return 1 if int(u*15)%2==0 else 2
        for a,b,c in s.xr:
            if a<=t<b: return 1 if c=='neg' else 2
        return 0
    def long(s,f): return s.flash(max(1,f-6)) or s.flash(f+6)   # короткие щелчки остаются общим планом, длинные вспышки уходят в крупный план лица
    def close(s,c):
        a=s.ps[0]; bpy.context.view_layer.update(); h=a.p.hs.matrix_world.translation; k=1 if len(s.name)%2 else -1; return np.array([h.x+.16*k,h.y-2.15,h.z-.02,h.x+.05*k,h.y,h.z-.10-.02*k,60.])
#          указат. средний безым. мизинец  размах  большой
HP=dict(rest=(.42,.40,.42,.46,.13,.5,.3),open=(.10,.05,.08,.14,.20,.3,.2),point=(.04,1.35,1.4,1.45,.05,1.1,1.0),two=(.05,.07,1.4,1.45,.22,1.1,1.0),fist=(1.35,1.4,1.4,1.45,.03,1.1,1.0),hold=(.85,.85,.85,.9,.06,.9,1.0),claw=(.62,.55,.6,.66,.24,.2,.4),three=(.05,.05,.08,1.45,.20,1.1,1.0),zero=(.98,.98,1.0,1.05,.04,.85,.95),flat=(.06,.04,.05,.08,.05,.35,.2))
hp=lambda h: np.array(HP[h] if isinstance(h,str) else h,float)
SL=dict(head=(0,3,.055),lift=(3,4,.03),off=(4,6,.03),torso=(6,9,.085),root=(9,12,.03),jaw=(12,13,.020),lid=(13,14,.016),lid2=(14,15,.016),look=(15,17,.022),split=(17,18,.018),armL=(18,31,.060),armR=(31,44,.060))   # где лежит, насколько сглажено (сек)
def spring(X,f,z,r,R,lead=0.):
    """Движение с весом: догоняет цель с перелётом и мягкой остановкой; r<0 даёт замах в обратную сторону. lead: на сколько секунд сдвинуть назад задержку"""
    k1=z/(PI*f); k2=1/(2*PI*f)**2; k3=r*z/(2*PI*f); T=1/R; k2=max(k2,T*T/2+T*k1/2,T*k1); X=np.asarray(X,float); Y=X.copy(); y=X[0].copy(); v=np.zeros_like(y); D_=np.gradient(X,T,axis=0)
    for i in range(len(X)): y=y+T*v; v=v+T*(X[i]+k3*D_[i]-y-k1*v)/k2; Y[i]=y
    n=int(round(lead*R)); return np.concatenate([Y[n:],np.repeat(Y[-1:],n,0)]) if n>0 else Y
CALM,WOOD,JAWK=.30,.50,1.18   # покачивание, сила мимики, хлопанье челюсти
class Actor:
    """Кукла с дорожками. Поза считается 120 раз в секунду, сглаживается и только потом ложится на кадры"""
    def __init__(a,sh,kind,body=None,tri=False):
        a.p=Pup(kind,body,kind[:2]+str(len(sh.ps)),tri); a.vo=[]; a.tr=dict(head=(0,0,0),lift=0,torso=(0,0,0),lid=.10,lid2=None,look=(0,0),split=0,jaw=0,hs=1,armL=((-.46,-.66,-.80),'rest',(PI/2-.02,0,-.30)),armR=((.46,-.66,-.80),'rest',(PI/2-.02,0,-.30)),root=(0,0,0),amp=1,idle=1,off=(0,0),per=None); a.show=None; sh.ps.append(a); a.sh=sh; a.sd=len(sh.ps)*1.7; a.fx=mimic.track(sh.name,len(sh.ps)-1); a.gest=.62; a.last=0.; a.bl=[1.3,3.9,6.1,9.2,12.7]; a.Q=None
    def set(a,**k): a.tr.update(k); a.Q=None; return a
    def lvl(a,t):
        for id,t0 in a.vo:
            x=(t-t0)*30; i=int(math.floor(x)); e=VO[id]['e']
            if 0<=i<len(e): q=int(e[i]); r=int(e[i+1]) if i+1<len(e) else 0; return (q+(r-q)*(x-i))/9
        return 0
    def talk(a,T):   # речь: губы по буквам, ударения, фразы
        n=len(T); a.lp=np.zeros((n,6)); a.bt=np.zeros(n); a.on=np.zeros(n); a.gs=np.zeros((n,2)); a.til=np.zeros(n); a.hap=np.zeros(n); a.tick=np.zeros((n,3)); k=0; tk=((.02,.05,-.13),(-.05,-.06,.10),(.05,.03,.05),(-.03,.07,-.08),(.03,-.05,.14))
        for id,t0 in a.vo:
            L=LIP[id]; Y=L['y']; x=(T-t0)*60; m=(x>=0)&(x<len(Y)-1); a.lp[m]=np.stack([np.interp(x[m],np.arange(len(Y)),Y[:,c]) for c in range(6)],1)
            for s in L['st']: a.bt+=np.exp(-((T-t0-s-.02)/np.where(T<t0+s,.075,.16))**2)
            for u,w in L['ph']:
                e=mimic.sm(t0+u-.32,t0+u+.10,T)*mimic.sm(t0+w+.35,t0+w-.10,T); a.on=np.maximum(a.on,mimic.sm(t0+u-.1,t0+u+.05,T)*mimic.sm(t0+w+.1,t0+w-.02,T)); q=k%3; a.gs[:,0]=np.maximum(a.gs[:,0],e*(q in (0,2))); a.gs[:,1]=np.maximum(a.gs[:,1],e*(q in (1,2))); a.til+=e*(.05 if k%2 else -.04); a.tick[(T>=t0+u-.06)&(T<t0+w+.45)]=tk[(k+int(a.sd))%5]; mid=(t0+u+t0+w)/2; w-u>1.9 and a.tick.__setitem__((T>=mid)&(T<t0+w+.45),tk[(k+2+int(a.sd))%5]); k+=1   # как на концерте: щёлк в новую позу и замер
        a.bt=np.minimum(a.bt,1.2)
    def raw(a,t):
        T=a.tr; q=a.lvl(t); es=a.es(t); u=a.sh.om(t); idl=val(T['idle'],u); P=T['per']; F_=(lambda w,k:2*PI/P*k) if P else (lambda w,k:w); s=a.sd; S=math.sin; v=np.zeros(44)
        v[0:3]=np.array(val(T['head'],u),float)+CALM*idl*np.array([.040*S(t*F_(1.3,2)+s)+.018*S(t*F_(2.9,4)+2*s)-.10*es,.050*S(t*F_(1.1,1)+s*2)+.020*S(t*F_(2.3,3)+s),.085*S(t*F_(.83,1)+s*3)+.030*S(t*F_(1.9,2)+s)])
        v[3]=val(T['lift'],u)+.012*es*idl; v[4:6]=val(T['off'],u); v[6:9]=np.array(val(T['torso'],u),float)+CALM*idl*np.array([.012*S(t*F_(1.7,2)+s)+.022*es,.018*S(t*F_(.9,1)+s),.028*S(t*F_(.7,1)+s)]); v[9:12]=val(T['root'],u)
        v[12]=max(val(T['jaw'],u),0); l=val(T['lid'],u); b=max([0]+[1-abs(t%14-x)/.085 for x in a.bl]) if idl else 0; b=b*b*(3-2*b) if b>0 else 0; l2=val(T['lid2'],u) if T['lid2'] is not None else l; v[13]=max(l,b); v[14]=max(l2,b); v[15:17]=val(T['look'],u); v[17]=val(T['split'],u)
        for i,n in enumerate(('armL','armR')):
            k=T[n](u) if callable(T[n]) else T[n]; tg,h,hr=k[:3]; w=.014*idl; g=es*idl*(0 if isinstance(h,str) and h=='rest' else 1); o=18+13*i; h=hp(h).copy(); h[:4]+=idl*np.array([.05*S(t*F_(1.6,2)+i*2+j*.9)-.16*g*(j%2) for j in range(4)])
            v[o:o+3]=(tg[0]+w*S(t*F_(1.9,2)+i),tg[1]-.02*g,tg[2]+w*S(t*F_(2.3,3)+i*2)+.045*g); v[o+3:o+10]=h; v[o+10:o+13]=np.array(hr,float)+idl*np.array([.03*S(t*F_(1.4,2)+i),.04*S(t*F_(1.8,2)+i*3),.05*S(t*F_(1.2,1)+i)])
        return v
    def bake(a):
        R=120; P=a.tr['per']; pad=P or .6; a.t0=-pad; T=np.arange(-pad,a.sh.dur+pad+.3,1/R); n=len(T); a.es=lambda t:0; a.talk(T); S=np.sin
        e=gaussian_filter1d(np.array([a.lvl(t) for t in T]),.10*R); a.es=lambda t:float(np.interp(t,T,e)); Q=np.array([a.raw(t) for t in T]); om=a.sh.om; idl=np.array([float(val(a.tr['idle'],om(t))) for t in T]); amp=np.array([float(val(a.tr['amp'],om(t))) for t in T]); bt=gaussian_filter1d(a.bt,.03*R); F=np.array([a.fx(t) for t in T]); F=gaussian_filter1d(F,.035*R,axis=0)
        lau=np.clip((F[:,IX['smileL']]-.95)/.15,0,1)*np.clip((F[:,IX['squintL']]-.6)/.35,0,1); lau=gaussian_filter1d(lau,.08*R)*np.clip(idl*2,0,1); hah=S(T*2*PI*4.6)   # смех трясёт плечи и живот
        # жесты: свободная рука поднимается к фразе и отбивает ударения
        for i in (0,1):
            if a.gest and not callable(a.tr[('armL','armR')[i]]) or isinstance(a.tr[('armL','armR')[i]],Arm):
                o=18+13*i; q=(-1,1)[i]; low=np.clip((-.70-Q[:,o+2])/.06,0,1)*(np.abs(Q[:,o+3]-HP['rest'][0])<.12); g=gaussian_filter1d(a.gs[:,i]*gaussian_filter1d(low,.12*R)*low*np.clip(idl*1.5,0,1),.09*R)*a.gest; up=np.array([q*.13,.10,.46+.05*q]); arc=S(PI*g)*(g>0)
                Q[:,o:o+3]+=g[:,None]*up+arc[:,None]*np.array([q*.10,-.06,0]); Q[:,o+3:o+10]+=g[:,None]*(hp('open')+np.array([.12,.20,.30,.38,0,0,0])-Q[:,o+3:o+10]); Q[:,o+10:o+13]+=g[:,None]*(np.array([.10,.25*q*0+.1,.35])-Q[:,o+10:o+13])
                b=bt*np.clip(g*1.3,0,1); Q[:,o+2]-=.075*b; Q[:,o]+=q*.03*b; Q[:,o+10]+=.38*b; Q[:,o+3:o+7]-=.10*b[:,None]
                act=(1-low)*np.clip(idl,0,1)*(np.abs(Q[:,o+3]-HP['hold'][0])>.05)*(Q[:,o+10]<1.35); Q[:,o+2]-=.05*bt*act; Q[:,o+1]-=.03*bt*act; Q[:,o+10]+=.16*bt*act   # рука уже в жесте: только отбивает
        # голова и корпус: кивок на ударение, наклон на фразу, смех, перенос веса
        w=np.clip(idl,0,1.2); Q[:,0:3]+=gaussian_filter1d(a.tick,.020*R,axis=0)*w[:,None]; Q[:,0]+=.055*bt*w-.06*lau+.035*hah*lau; Q[:,1]+=a.til*w; Q[:,6]+=.035*bt*w+.02*hah*lau; Q[:,7]-=.35*a.til*w; Q[:,8]+=.30*Q[:,2]*np.clip(w,0,1); Q[:,9]+=.010*S(T*(2*PI/P if P else .72)+a.sd)*w; Q[:,11]+=(.006*S(T*(4*PI/P if P else 1.9))+.012*hah*lau)*w
        if a.p.kind in ('host','devil'): q_=np.maximum(0,Q[:,0]+Q[:,6]); Q[:,0]+=(.15*np.tanh(q_/.15)-q_)*gaussian_filter1d(np.clip(a.on,0,1),.12*R)*np.clip(w,0,1)   # на речи голову низко не опускает: иначе прорезь рта сверху выгибается и похожа на усы
        yaw=Q[:,2].copy(); pit=Q[:,0].copy(); 
        for x,y,s in SL.values(): Q[:,x:y]=gaussian_filter1d(Q[:,x:y],s*R*(.55 if x in (0,6,18,31) else 1),axis=0,mode='nearest')
        # вес: замах, перелёт, остановка. Голова первая, корпус за ней, кисть последняя
        Q[:,0:3]=spring(Q[:,0:3],2.5,.50,-.35,R,.095); Q[:,6:9]=spring(Q[:,6:9],1.7,.52,-.15,R,.060); Q[:,9:12]=spring(Q[:,9:12],2.2,.6,0,R,.08)
        for i in (0,1):
            if callable(a.tr[('armL','armR')[i]]) and not isinstance(a.tr[('armL','armR')[i]],Arm): continue
            o=18+13*i; Q[:,o:o+3]=spring(Q[:,o:o+3],2.5,.58,-.25,R,.085); Q[:,o+3:o+10]=spring(Q[:,o+3:o+10],3.4,.60,0,R,.015); v_=np.gradient(gaussian_filter1d(Q[:,o:o+3],.03*R,axis=0),1/R,axis=0); q=(-1,1)[i]
            Q[:,o+10]=Q[:,o+10]-np.clip(v_[:,2]*.13,-.5,.5); Q[:,o+12]=Q[:,o+12]+np.clip(v_[:,0]*q*.10,-.4,.4); Q[:,o+10:o+13]=spring(Q[:,o+10:o+13],3.0,.42,0,R,.045); Q[:,o+3:o+7]+=np.clip(-v_[:,2:3]*.10,-.25,.35)*np.array([.7,.9,1.,1.15])
        # взгляд: глаза идут раньше головы, держат зрителя и мелко прыгают
        d=int(.11*R); hy=gaussian_filter1d(yaw,.03*R); la=np.concatenate([hy[d:],np.repeat(hy[-1:],d)])-hy; r=np.random.default_rng(int(a.sd*10)+len(a.sh.name)); sx=np.zeros(n); sy=np.zeros(n); t=-pad
        while t<T[-1]: g=r.uniform(.35,1.5); m=(T>=t)&(T<t+g); sx[m]=r.normal(0,.055); sy[m]=r.normal(0,.030); t+=g
        if P: sx=.05*np.sign(S(T*4*PI/P)); sy=.02*np.sign(S(T*6*PI/P))
        c=np.clip(w,0,1); Q[:,15]+=(np.clip(la*1.5,-.35,.35)-np.clip(Q[:,2]+Q[:,8],-.7,.7)*.42)*c+gaussian_filter1d(sx,.012*R)*c; Q[:,16]+=np.clip(pit+Q[:,6],-.4,.5)*.42*c+gaussian_filter1d(sy,.012*R)*c; Q[:,15]=.44*np.tanh(Q[:,15]/.44); Q[:,16]=np.where(Q[:,16]>0,.22*np.tanh(Q[:,16]/.22),.30*np.tanh(Q[:,16]/.30))   # радужка не уходит под веко
        # лицо: выражение + буквы + ударения + мелкая дрожь кожи
        F[:,:16]*=1+.05*np.stack([S(T*(2*PI/P*(1+j%3) if P else 1.1+.23*j)+j*1.7) for j in range(16)],1)*w[:,None]; sp=np.clip(a.on,0,1); kd=a.p.kind; Y,jx_=mouth.style(kd,a.lp*amp[:,None],R,int(a.sd*10)); a.Y2=mouth.style(a.inr,a.lp*amp[:,None],R,3)[0] if getattr(a,'inr',None) else None; F[:,:16]*=WOOD; hard=kd in mouth.H
        for q in 'RL':
            F[:,IX['smile'+q]]*=1-.35*sp; F[:,IX['smile'+q]]+=Y[:,1]-.35*Y[:,2]; F[:,IX['frown'+q]]*=1-.4*sp; F[:,IX['brin'+q]]+=.38*bt*c; F[:,IX['brout'+q]]+=(.42 if q=='L' else .28)*bt*c; F[:,IX['squint'+q]]+=.10*Y[:,1]+.25*lau*(.5+.5*hah); F[:,IX['sneer'+q]]*=1-.4*sp
        F[:,IX['press']]=F[:,IX['press']]*(1-sp)+Y[:,3]; F[:,IX['pucker']]=F[:,IX['pucker']]*(1-sp)+Y[:,2]; F[:,IX['funnel']]=F[:,IX['funnel']]*(1-.6*sp)+.8*Y[:,5]; F[:,IX['under']]+=Y[:,4]; F[:,IX['jawx']]=.35*gaussian_filter1d(a.til,.1*R)*10*.12+.10*S(T*(4*PI/P if P else 2.1))*sp*(not hard)+jx_
        for q in 'RL': F[:,IX['smile'+q]]*=1-dict(host=.80,devil=.60,robo=1.,clown=.22,lux=.25)[kd]*np.clip(gaussian_filter1d(np.maximum(Q[:,12],Y[:,0]),.05*R)*3.2,0,1)   # рот открыт: прорезь челюсти остаётся прямой, уголки её не загибают
        flap=np.clip(Y[:,0],0,1.08); hj=np.tanh(4*hah) if hard else hah   # деревянная челюсть на смехе хлопает, мягкая трясётся
        Q[:,12]=np.maximum(np.maximum(Q[:,12],flap),lau*(1-sp)*(.42+(.26 if hard else .16)*hj)*amp)*(1-.9*np.clip(Y[:,3],0,1)*sp); lid=gaussian_filter1d(F[:,IX['lid']],.03*R); bl=(Q[:,13]<.5); Q[:,13]+=lid*bl; Q[:,14]+=lid*(Q[:,14]<.5); Q[:,13]=np.maximum(Q[:,13],a.p.calm); Q[:,14]=np.maximum(Q[:,14],a.p.calm)   # веки как на концерте: полуприкрыты, глаза не таращатся
        F[:,IX['shr']]=gaussian_filter1d(.030*np.maximum(a.gs[:,0],a.gs[:,1])*w+.045*lau*(.6+.4*hah)+.010*S(T*(2*PI/P if P else 1.6))*w+.05*np.clip(F[:,IX['brinL']]-.9,0,.3)*3*c,.05*R); a.F=F; a.spl=Q[:,17].max()>.2
        # причёска догоняет голову на пружинах
        W=np.zeros((n,4,3)); H=Q[:,0:3]+Q[:,6:9]*.8; H=H+np.stack([1.2*Q[:,11],0*Q[:,11],0*Q[:,11]],1); 
        for g,(k,c_) in enumerate(((95,5.5),(70,4.6),(120,6.5),(58,4.2))):
            x=H[0].copy(); v=np.zeros(3)
            for i in range(n): v+=((H[i]-x)*k-v*c_)/R; x+=v/R; W[i,g]=x-H[i]
        a.Q=np.concatenate([Q,np.clip(W,-.5,.5).reshape(n,12)],1); a.R=R
    def at(a,t,f):
        if a.Q is None: a.bake()
        x=(t-a.t0)*a.R; i=min(max(int(x),0),len(a.Q)-2); u_=min(1,max(0,x-i)); v=a.Q[i]+(a.Q[i+1]-a.Q[i])*u_; m=a.F[i]+(a.F[i+1]-a.F[i])*u_; a.m=m; a.last=float(v[12]); p=a.p; a.y2=a.Y2[i]+(a.Y2[i+1]-a.Y2[i])*u_ if a.Y2 is not None else None; p.face(m,f)
        p.head.rotation_euler=v[0:3]; KI(p.head,'rotation_euler',f); p.head.location=(v[4],v[5],.10+v[3]); KI(p.head,'location',f); p.body.rotation_euler=v[6:9]; KI(p.body,'rotation_euler',f); p.root.location=Vector((0,.08,.02))+Vector(v[9:12]); KI(p.root,'location',f)
        p.setjaw(float(v[12]*(1-.92*min(1,max(0,v[17]*2))) if p.door else v[12]),f,float(m[IX['jawx']])); p.lid(float(v[13]),f,float(v[14])); p.look(float(v[15]),float(v[16]),f); p.split(float(v[17]),f)
        if a.spl and p.door: [visible(o,v[17]<.03,f) for o in (p.mouth,p.lin) if o]   # коробка рта остаётся за кадром, у маски с изнанки только пластина
        if p.tri: q=v[17]>.004; visible(p.parts['face'],not q,f); [visible(o,q,f) for o in (p.parts['fl'],p.parts['fr'],*p.rod)]   # пока маска закрыта, лицо цельное, без шва
        if a.spl and p.door is None: visible(p.inn,v[17]<.18,f)   # лицо раскрыто: внутри другая голова
        Rb=Euler(v[6:9]).to_matrix().inverted(); off=Vector(v[9:12])/1.2; off=off if off.length<.12 else Vector((0,0,0))
        for i,q in enumerate((-1,1)):   # кисть, лежащая на стойке, остаётся на месте, когда корпус качается
            o=18+13*i; tg=Vector(v[o:o+3]); hr=v[o+10:o+13]; w=min(1,max(0,1.5-(tg-Vector((q*.46,-.66,-.80))).length/.12)) if getattr(a.sh,'plant',True) else 0
            if w>0: tg=tg.lerp(Rb@(tg-off),w); e=(__import__("mathutils").Quaternion().slerp(Rb.to_quaternion(),w)@Euler((hr[0],hr[1]*q,hr[2]*q)).to_quaternion()).to_euler('XYZ',Euler((hr[0],hr[1]*q,hr[2]*q))); hr=(e.x,e.y*q,e.z*q)
            p.arm(i,tg,v[o+3:o+10],hr,f,sh=float(m[IX['shr']]))
        for g,o in enumerate(p.sway): w=v[44+3*g:47+3*g]*getattr(p,'swk',1); o.rotation_euler=(w[0]*1.1,w[1]*1.1,w[2]*.9); KI(o,'rotation_euler',f)
class Arm:  # поза руки: (сек, точка, кисть, поворот[, плавность])
    def __init__(s,*k): s.k=k
    def __call__(s,t):
        k=s.k
        if t<=k[0][0]: return k[0][1:4]
        for a,b in zip(k,k[1:]):
            if t<b[0]:
                x=ez(b[4] if len(b)>4 else '',(t-a[0])/(b[0]-a[0])); m=lambda u,v:tuple(np.array(u,float)+(np.array(v,float)-np.array(u,float))*x); k_=m(a[1],b[1]); d=np.array(b[1],float)-np.array(a[1],float); L=float(np.linalg.norm(d)); y=max(0,min(1,(t-a[0])/(b[0]-a[0]))); h=math.sin(PI*y)*.16*L; s_=1 if (a[1][0]+b[1][0])>0 else -1; return (k_[0]+s_*h*(.8 if abs(d[2])>abs(d[0]) else .1),k_[1]-h*.5,k_[2]+h*(.8 if abs(d[0])>=abs(d[2]) else 0)),m(hp(a[2]),hp(b[2])),m(a[3],b[3])
        return k[-1][1:4]
RL=(-.46,-.66,-.80); RR=(.46,-.66,-.80); RH=(PI/2-.02,0,-.30)
def visible(o,on,f):  # показать/спрятать со всеми детьми
    for c in [o]+list(o.children_recursive):
        if c.type!='EMPTY': c.hide_render=not on; KI(c,'hide_render',f)
HIT=dict(slam=.05,boom=.11,chop=.07,thud=.05,stamp=.035,slap=.030,tuk=.028,clack=.010)
def kick(sh,t,c):   # удары на сцене толкают камеру
    if not hasattr(sh,'hits'): sh.hits=[(q[0],HIT[q[2]]) for q in sh.cue if q[1]=='sfx' and q[2] in HIT]
    s=sum(a*math.exp(-(t-h)*8.5)*math.sin((t-h)*82) for h,a in sh.hits if 0<t-h<.7)
    return c if abs(s)<1e-5 else (c[0]+s,c[1],c[2]+s*.7,c[3]+s*.4,c[4],c[5]+s*.2,*c[6:])
DIMM=dict(neon=1,bulb=1,lampL=1,lampR=1,mq=1,mir=1)   # на крупном плане вывеска и лампы за головой гаснут
def frame(sh,f):
    t,k,_=sh.warp(f); u=sh.om(t)
    for a in sh.ps: a.at(t,f)
    import detail; detail.turn(sh.S.b,t,f); sh.S.a.move(t,f)
    c=sh.camt(t); c=tuple(c[:3])+tuple(c[3:]) if getattr(sh,'noshake',False) else kick(sh,t,c); x=sh.flash(f); nz=.0 if hasattr(sh,'hid') else .010; hd=float(sh.hid(t)) if hasattr(sh,'hid') else 0.
    if x and getattr(sh,'cu',True) and sh.ps and sh.long(f): k_=.84; c=(*[c[3+i]+(c[i]-c[3+i])*k_ for i in range(3)],*c[3:]); nz=.0   # заедание: та же камера рывком ближе, без чужого плана
    dm=1-mimic.sm(.05,.92,hd)
    for k,q in sh.li.items(): v=float(val(q,u)); sh.S.set(k,v*dm if k in DIMM else v,f)
    cr=sh.S.b.crown; cr.location=(0,0,getattr(sh,'lift',.72)+(60 if hd>.97 else 0)); KI(cr,'location',f)   # на крупном плане за головой только чернота
    pw=getattr(sh,'per',None); w1,w2=(2*PI/pw,4*PI/pw) if pw else (1.1,1.5); sh.S.cam((c[0]+nz*math.sin(t*w1),c[1],c[2]+nz*math.sin(t*w2+1)),(c[3],c[4],c[5]),c[6],f,c[7] if len(c)>7 else None,getattr(sh,'roll',0)+(sh.rol(t) if hasattr(sh,'rol') else 0))
    for fn in sh.ex: fn(u,f)
    for q,i in (('neg',1),('green',2)): n=sh.S.fx[q]; n.default_value=float(x==i); KI(n,'default_value',f)
def bake(sh):
    s=bpy.context.scene; s.frame_start=1; s.frame_end=sh.n; REC.clear()
    for f in range(1,sh.n+1): frame(sh,f)
    flush(); s.render.fps=FPS
