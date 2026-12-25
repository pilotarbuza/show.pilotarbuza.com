import numpy as np, sys
from sdf import *
def mir(p): q=p.copy(); q[0]=np.abs(q[0]); return q
F=np.float32; PI2=np.pi*2
def torso(p,kind):
    m=mir(p); d=ell(p,(0,.02,-.52),(.40,.27,.62)); d=su(d,cap(m,(.0,.03,-.13),(.40,.03,-.22),.13,.145),.13); d=su(d,cap(p,(0,.02,-.9),(0,.02,-1.35),.33,.36),.12); d=su(d,cap(p,(0,.02,.10),(0,.02,-.1),.105,.13),.06)
    return d
def folds(p,a,s=1): return a*(np.sin(p[0]*9*s+3*noise(p,1.2,4)+p[2]*5*s)*.5+noise(p*np.array([1,1,.45],F).reshape(3,1,1,1),3.2*s,7,3))
def star(x,z,cx,cz,r):
    a=np.arctan2(x-cx,z-cz); q=np.hypot(x-cx,z-cz); k=np.abs(((a/(2*np.pi/5))%1)-.5)*2; return q-r*(.42+.58*k**1.3)
def make(k):
    H=.0062
    lo=(-.62,-.45,-1.35); hi=(.62,.42,.22); p=grid(lo,hi,H); t=torso(p,k); m=mir(p); x,y,z=p; front=y<0; P=[]
    def out(n,d,colf,h=H,l=lo):
        v,f=mesh(d,l,h); c,r,me=colf(v.T); P.append((n,v,f,np.concatenate([c.T,r[:,None],me[:,None]],1).astype(F)))
    sol=lambda col,ro=.5,me=0: (lambda q: (np.repeat(np.array(col,F)[:,None],q.shape[1],1),np.full(q.shape[1],ro,F),np.full(q.shape[1],me,F)))
    if k=='clown':   # жилет на голое тело
        vee=np.abs(x)-.016-.335*np.clip((z+.86)/.66,0,1.12)**.9; ch=t+.010
        ch=su(ch,ell(m,(.17,-.155,-.40),(.17,.095,.13)),.07); ch=ss(ch,cap(p,(0,-.32,-.28),(0,-.34,-.85),.022,.018),.06); ch=su(ch,cap(m,(.05,-.17,-.115),(.36,-.05,-.075),.026,.022),.035); ch=ss(ch,sph(p,(0,-.215,-.055),.045),.05); ch=ss(ch,ell(p,(0,-.36,-.62),(.12,.05,.05)),.06)
        def cs(q):
            a,b,c=q; n=q.shape[1]; n1=noise(q,2.2,3); n2=noise(q,7,5,4); col=np.tile(np.array([.47,.260,.150],F)[:,None],(1,n)); col*=1-.55*sm(-.1,.7,n1); col=col*(1-.30*sm(.2,.8,n2))
            sm_=sm(.15,.6,noise(q*np.array([14,6,2.4],F)[:,None],1,9)); col=col*(1-.55*sm_*(b<0)); w=sm(.3,.8,n1+.5*n2)*sm(-.20,-.02,c)*.18; col=col*(1-w)+np.array([.70,.66,.58],F)[:,None]*w
            return col,np.full(n,.42,F)-.10*n1.clip(-1,1),np.zeros(n,F)
        out('shirt',np.maximum(ch,z-.03),cs)
        H2=.0044; l2=(-.60,-.40,-1.30); p=grid(l2,(.60,.36,.09),H2); x,y,z=p; m=mir(p); t=torso(p,k)   # жилет: плотная ткань, лацканы, кант, карманы, накладные звёзды
        cz=su(t+.010,ell(m,(.17,-.155,-.40),(.17,.095,.13)),.07); cz=su(cz,cap(m,(.05,-.17,-.115),(.36,-.05,-.075),.026,.022),.035); vb=su(t-.016,cz-.014,.05); vb=su(vb,ell(m,(.472,.02,-.165),(.182,.186,.186)),.07); ax=np.abs(x)   # плечо жилета накрывает сустав
        ZK=np.array([-1.30,-1.16,-.90,-.74,-.62,-.45,-.28,-.12,-.03,.10]); I=lambda c,t:np.interp(c,ZK,t).astype(F); XL=lambda c:-I(c,[.20,.150,.075,.042,.030,.062,.108,.152,.172,.180]); XR=lambda c:I(c,[.24,.190,.110,.070,.045,.066,.108,.152,.172,.180])   # края распахнутых полочек
        XO=lambda c:np.interp(c,[-.655,-.635,-.60,-.55,-.48,-.38,-.22,-.03,.1],[.030,.090,.150,.200,.238,.262,.284,.305,.31]).astype(F); fr=y<.03
        ve=np.where(fr,np.minimum(x-XL(z),XR(z)-x),-1.); ar=np.minimum(ell(m,(.700,.02,-.43),(.262,.42,.335)),.578-ax)   # ve>0: вырез
        fo=folds(p,.011)+.010*np.sin((ax*.9-z*.55)*30+2.5*noise(p,1.1,6))*sm(-.30,-.70,z)+.006*np.sin((ax+z)*55+3*noise(p,1.6,8))*sm(.22,.36,ax); off=.012+.020*sm(-.55,-1.0,z); o1=vb-off-.017-.75*fo; o0=vb-off-.75*fo
        vest=np.maximum(np.maximum(np.maximum(o1,-o0),ve),np.maximum(-ar,z-.045))
        lt=.010+.016*sm(.0,.10,XO(z)-x)*sm(.0,.05,x-XR(z)); lap=np.maximum(np.maximum(o1-lt,-(o1-.004)),np.maximum(np.maximum(XR(z)-.006-x,x-XO(z)),np.maximum(y-.03,-(z+.655)))); lap=np.maximum(lap,z+.012)
        nk=np.hypot(x,(y-.02)*1.0); cb=np.maximum(np.maximum(np.abs(vb-off-.030)-.012,nk-.255),np.maximum(-(y-.0),z-.02)); lap=np.minimum(lap,np.maximum(cb,-(nk-.165)))   # лацкан уходит за шею
        E=lambda e,c,w:L(np.stack([np.maximum(np.abs(c)-w,0),e])); dx=np.where((z>-.655)&(z<.0),x-XO(z),1.); gr=np.clip(np.sqrt(1+((XO(z+.004)-XO(z-.004))/.008)**2),1,6)
        pip=np.maximum(np.maximum(E(dx/gr,o1-.008,.004)-.0085,y-.03),z+.008); pip2=np.maximum(E(ar,(o1+o0)/2,.009)-.0095,z-.055); pip3=np.maximum(E(ve,(o1+o0)/2,.007)-.0040,np.maximum(y-.03,z+.02))
        wt=lambda q:(np.tile(np.array([.78,.76,.72],F)[:,None],(1,q.shape[1]))*(1-.22*sm(0,.7,noise(q,5,2))),np.full(q.shape[1],.45,F),np.zeros(q.shape[1],F))
        def cl_(q): n=q.shape[1]; return np.tile(np.array([.62,.010,.014],F)[:,None],(1,n))*(1-.22*sm(0,.8,noise(q,3,2))),np.full(n,.27,F),np.zeros(n,F)
        out('vest',vest,lambda q:(np.tile(np.array([.007,.016,.195],F)[:,None],(1,q.shape[1])),np.full(q.shape[1],.60,F),np.zeros(q.shape[1],F)),H2,l2); out('lapel',lap,cl_,H2,l2); out('btn',np.minimum(np.minimum(pip,pip2),pip3),wt,H2,l2)
    if k=='devil':   # голый торс, оборванная белая рубашка, обрезанный галстук, пиджак на одном плече
        ax=np.abs(x); ch=t+.010; ch=su(ch,ell(m,(.17,-.155,-.40),(.17,.095,.13)),.07); ch=ss(ch,cap(p,(0,-.32,-.28),(0,-.34,-.85),.022,.018),.06); ch=su(ch,cap(m,(.05,-.17,-.115),(.36,-.05,-.075),.026,.022),.035); ch=ss(ch,ell(p,(0,-.36,-.62),(.12,.05,.05)),.06)
        for zz in (-.62,-.74,-.86): ch=ss(ch,cap(m,(.03,-.33,zz),(.15,-.30,zz+.015),.012,.010),.035)   # пресс
        def rs(q): n=q.shape[1]; n1=noise(q,2.2,3); n2=noise(q,7,5,4); c=np.tile(np.array([.40,.016,.012],F)[:,None],(1,n)); g=np.sin(q[2]*110+10*np.sin(q[0]*8)+n1*8); c=c*(1-.45*sm(-.2,.9,g))*(1-.45*sm(.1,.7,n1))*(1-.2*sm(.2,.8,n2)); return c,np.full(n,.30,F),np.zeros(n,F)
        out('shirt',np.maximum(ch,z-.03),rs)
        base_=su(t+.010,ell(m,(.17,-.155,-.40),(.17,.095,.13)),.07); base_=su(base_,cap(m,(.05,-.17,-.115),(.36,-.05,-.075),.026,.022),.035); saw=lambda a,f,s_:np.abs(((a*f+s_)%1)-.5)*2
        jag=lambda q,s_:.030*noise(q*np.array([1,1,.15],F).reshape((3,)+(1,)*(q.ndim-1)),4.5,s_)+.016*saw(q[0]+.6*q[1],13,.2)*noise(q,1.7,s_+4)+.007*saw(q[0]*1.3+q[1],41,.1)
        fo=folds(p,.020)+.020*(1-np.abs(np.sin((ax*.9+z*1.5)*8.5+2.2*noise(p,1.4,12))))**1.6*sm(.02,.16,ax)+.010*np.sin((x*1.2+z)*24+3*noise(p,1.2,12)); hem=-.430-.05*sm(-.1,-.35,x)-.10*sm(.23,.40,x)-.24*np.exp(-((x-.355)/.055)**2)+jag(p,6); d0=base_-.016-.6*fo-.030*sm(-.30,-.46,z); sh=np.maximum(np.maximum(d0-.014,-(d0)),np.maximum(hem-z,z-.02)); nk_=np.maximum(np.hypot(x*1.0,y-.0)-.165-.9*np.clip(-z-.02,0,1)*0,y-.0); sh=np.maximum(sh,-np.maximum(ax-.012-.55*np.clip(z+.150,0,.2),y+.02)); sh=ss(sh,np.maximum(np.abs(ax-.030)-.0025,np.maximum(np.abs(d0-.014)-.004,y)),.003)
        def cw(q): n=q.shape[1]; w=np.sin(q[0]*900)*np.sin(q[2]*900); return np.tile(np.array([.50,.50,.485],F)[:,None],(1,n))*(1+.03*w)*(1-.30*sm(.1,.8,noise(q,3,8)))*(1-.35*sm(.05,.0,q[2]-(-.43)+.0)*sm(.3,.8,noise(q,8,3))),np.full(n,.62,F),np.zeros(n,F)
        H3=.0050; out('vest',sh,cw)
        # воротник широкий, концы острые, расстёгнут
        a_=np.hypot(x,(y-.02)*1.02); bot=.060+.30*np.clip(-y-.02,0,.18)*sm(.02,.14,ax)+.10*sm(.05,.15,ax)*sm(-.05,-.14,y); cl=np.maximum(np.abs(a_-.205-.55*np.clip(.055-z,0,.3)-.06*np.clip(.02-y,0,.3))-.009,np.maximum(z-.060-.03*sm(-.12,.10,y),-(z+bot))); cl=np.maximum(cl,-np.maximum(ax-.050-.55*np.clip(.040-z,0,.09)+.75*np.clip(-.05-z,0,.2),y+.02)); out('collar',cl,sol((.53,.53,.515),.55))
        # галстук: узел, короткий конец, второй торчит вбок; срез светлый
        yy=base_-.055-.4*fo; tx=x-.035*np.clip(-z-.10,0,1)*1.2; w=.034+.115*np.clip(-z-.125,0,.35); t1=np.maximum(np.maximum(np.abs(yy)-.012+.006*sm(.6,1.,np.abs(tx)/w),np.abs(tx)-w),np.maximum(z+.12,-(z+.470-.05*tx/.06*.5+.006*saw(x,30,0)))); tx2=x-.045-.42*np.clip(-z-.13,0,1); t2=np.maximum(np.maximum(np.abs(yy+.020)-.010,np.abs(tx2)-w*.85),np.maximum(z+.13,-(z+.415-.30*tx2))); kn=ell(p,(.0,-.205,-.105),(.058,.045,.048)); kn=np.maximum(kn,-(z+.155)); lp_=np.maximum(np.maximum(np.abs(base_-.040)-.010,np.abs(z+.075-.28*ax)-.020),np.maximum(ax-.20,y+.03))
        ty=np.minimum(np.minimum(t1,t2),np.minimum(kn,lp_)); 
        def ctie(q): n=q.shape[1]; tq=q[0]-.035*np.clip(-q[2]-.10,0,1)*1.2; e=np.minimum(np.abs(q[2]+.470-.025*tq/.06),9.); t2q=q[0]-.045-.42*np.clip(-q[2]-.13,0,1); e2=np.abs(q[2]+.415-.30*t2q); c=np.tile(np.array([.008,.008,.011],F)[:,None],(1,n))*(1+.5*(np.sin((q[0]+q[2])*420)>.3)); k_=np.maximum(sm(.013,.007,e),sm(.013,.007,e2)*(q[0]>.10)); return c*(1-k_)+np.array([.62,.55,.40],F)[:,None]*k_,np.full(n,.34,F)+.3*k_,np.zeros(n,F)
        out('tie',ty,ctie)
        # пиджак: одно плечо, сзади через спину на второе плечо узкой полосой
        fj=folds(p,.014); j0=base_-.036-.7*fj-.02*sm(-.3,-.7,z); jv=x+.165+.10*np.clip(-z-.30,0,.3)-.10*np.clip(z+.30,0,.3)*0; jh=-.660+.09*sm(-.15,-.42,x)*0+jag(p,17)*1.3; jo=np.minimum(j0-.020,d0-.026); jk=np.maximum(np.maximum(jo,-j0),z-.02); fjx=np.where(y<.02,jv,-1.); jk=np.maximum(np.maximum(jk,fjx),jh-z); bz=np.where(x>.05,-.16-.05*x+jag(p,23),-9.); jk=np.maximum(jk,np.where(y>=.02,bz-z,-1.)); st_=np.maximum(np.maximum(np.maximum(j0-.026,-j0),z-.02),np.maximum(.05-x,np.maximum(y-.03,-(y+.085-.02*noise(p,3,5))))); st_=np.maximum(st_,-(z+.22+jag(p,29))); jk=np.minimum(jk,st_)
        lw=.105*sm(-.60,-.40,z)*sm(.02,-.07,z)+.045*sm(-.30,-.21,z)*sm(-.10,-.2,z); lap=np.maximum(np.maximum(np.minimum(j0-.044,jo-.022),-(j0-.012)),np.maximum(jv,-(jv+lw))); lap=np.maximum(np.maximum(lap,y-.0),z+.02); lap=np.maximum(lap,-np.maximum(np.abs(z+.225+.45*(jv+.05))-.007,(jv+.045))); 
        def cj(q): n=q.shape[1]; w=np.sin((q[0]+q[2])*600); c=np.tile(np.array([.010,.010,.013],F)[:,None],(1,n))*(1+.5*(w>.2))*(1-.3*sm(.1,.8,noise(q,4,8))); return c,np.full(n,.60,F),np.zeros(n,F)
        out('jacket',jk,cj); out('lapel',lap,cj)
        # обрывки на руках: белый короткий рукав справа, чёрный верх слева
        l3=(-.22,-.22,-.50); q=grid(l3,(.22,.22,.20),H3); an=np.arctan2(q[0],-q[1]); bz=lambda s_,f:.028*np.sin(an*3+s_)+.020*saw(an,f/6.283,.3)+.030*noise(q,3.2,s_)
        c0=su(cap(q,(0,0,0),(0,0,-.50),.150,.138),sph(q,(0,0,.0),.156),.05)-.7*folds(q,.012); a1=np.maximum(np.maximum(c0,-(c0+.012)),-(q[2]+.170+bz(5,17))); a1=np.maximum(a1,q[2]-.17); out('rag',a1,cw,H3,l3); c1=c0-.016; a2=np.maximum(np.maximum(c1,-(c1+.014)),-(q[2]+.215+bz(9,11))); out('jcap',np.maximum(a2,q[2]-.17),cj,H3,l3)
        q=grid((-.17,-.17,-.12),(.17,.17,.12),.0046); an=np.arctan2(q[0],-q[1]); r_=np.hypot(q[0],q[1]); a3=np.maximum(np.abs(r_-.100-.012*np.sin(an*7+q[2]*30)-.02*noise(q,4,6)-.10*np.clip(-q[2],0,.1))-.006,np.abs(q[2]+.012*np.sin(an*5))-.050-.012*saw(an,2.4,.1)); out('scrap',a3,cw,.0046,(-.17,-.17,-.12))
    if k=='host':
        def ct(q): n=q.shape[1]; return np.tile(np.array([.035,.028,.030],F)[:,None],(1,n)),np.full(n,.3,F),np.zeros(n,F)
        out('under',np.maximum(t-.004,z-.03),ct)
        jk=np.maximum(np.maximum(t-.045-folds(p,.008),-(t-.012)),-(x-.05-.12*np.clip(z+.7,0,1))); jk=np.maximum(jk,z-.02); out('jacket',jk,sol((.05,.012,.016),.18,.7))
        pl=.022*np.sin((x*1.0+z*.10)*62+1.5*noise(p,.8,3)); dr=np.maximum(np.maximum(t-.060-pl-folds(p,.012),-(t-.014)),x+.02+.24*np.clip(z+.75,0,1)-.10); dr=np.maximum(dr,z-.02)
        def cd(q): n=q.shape[1]; c=np.tile(np.array([.78,.80,.76],F)[:,None],(1,n)); w=np.sin((q[0]+q[2]*.10)*62+1.5*noise(q,.8,3)); c*=(1-.28*(w<-.2)); return c,np.full(n,.42,F),np.zeros(n,F)
        out('drape',dr,cd)
    if k=='lux':   # свободная рубашка нараспашку, отложной воротник, рукав до локтя
        vee=np.abs(x+.0)-.050-.150*np.clip((z+.66)/.54,0,1.2)**.8; nf=folds(p,.016)+.010*np.sin(p[0]*16+2*noise(p,.9,3))*np.clip(-z-.35,0,.6); sh=t-.052-.10*np.clip(-z-.55,0,1)*.5-.6*nf; s0=np.maximum(np.maximum(sh,-(t-.030-.10*np.clip(-z-.55,0,1)*.5-.5*nf)),-np.maximum(vee,y-.02)); s0=np.maximum(np.maximum(s0,-ell(m,(.505,.02,-.21),(.10,.20,.21))),z-.02); out('aloha',s0,sol((.8,.8,.8),.5))
        a_=np.hypot(x,(y-.02)*1.02); cl=np.maximum(np.abs(a_-.205-.42*np.clip(-z+.02,0,.2)-.09*np.clip(.02-y,0,.3))-.009,np.maximum(z-.045-.05*sm(-.12,.10,y),-(z+.095+.55*np.clip(-y-.05,0,.22)-.40*np.clip(m[0]-.13,0,.2)))); cl=np.maximum(cl,-np.maximum(np.abs(x)-.045-.55*np.clip(z+.10,0,.2)*0-.30*np.clip(.06-z,0,.2)*0-.075,y+.02)); out('collar',cl,sol((.8,.8,.8),.5))
        lo2=(-.26,-.26,-.66); q=grid(lo2,(.26,.26,.24),H); w=.010*np.sin(np.arctan2(q[0],q[1])*7+2*noise(q,1.3,5))*np.clip(-q[2],0,.5)*2; sl=cap(q,(0,0,.0),(0,0,-.60),.172,.168); sl=su(sl,sph(q,(-.0,0,.0),.178),.04); sl=sl-w-.9*folds(q,.012); sl=np.maximum(np.maximum(sl,-(sl+.013)),-(q[2]+.46-.01*np.sin(np.arctan2(q[0],q[1])*3))); out('sleeve',sl,sol((.8,.8,.8),.5),H,lo2)
        Q={}
        for n,v,f,c in P: Q.update({f'{k}_{n}_v':v,f'{k}_{n}_f':f}); print(k,n,len(v))
        return Q
    # руки: плечо и предплечье (ось вниз, начало в суставе)
    SL=dict(clown=((.62,.60,.50),.5,0),devil=((.49,.49,.475),.60,0),host=((.05,.012,.016),.18,.7))[k]
    lo2=(-.24,-.24,-.80); q=grid(lo2,(.24,.24,.18),H); up=cap(q,(0,0,0),(0,0,-.56),.125,.095); up=su(up,sph(q,(0,0,.0),.13),.05); fo=cap(q,(0,0,0),(0,0,-.46),.092,.076); fo=su(fo,sph(q,(0,0,-.46),.080),.02)
    def fl(a): return a*(np.sin(q[2]*46+6*q[0]+3*noise(q,1.5,2))*.6+noise(q,2.6,5))
    if k=='clown':   # голые руки на шарнирах, наколки
        q=grid((-.21,-.21,-.70),(.21,.21,.19),.0048); lo2=(-.21,-.21,-.70); a=np.arctan2(q[0],-q[1])
        d=cap(q,(0,0,-.02),(0,0,-.54),.138,.098); d=su(d,ell(q,(.015,-.04,-.27),(.105,.105,.17)),.05); d=su(d,ell(q,(.045,.0,-.03),(.140,.145,.17)),.05); g=np.abs(q[2]+.055+.05*np.cos(a))-.004; d=ss(d,np.maximum(g,np.abs(d)-.016),.004); d=np.maximum(d,-(q[2]+.525)); d=np.minimum(d,sph(q,(0,0,-.55),.084))
        def th_(v): return np.minimum.reduce([cap(v,(R_*np.sin(b),-R_*np.cos(b),z0+.030),(R_*np.sin(b+.05),-R_*np.cos(b+.05),z0-.030),.0062,.0062) for b in np.linspace(-2.6,2.6,13) for R_,z0 in ((.1445,-.055-.05*np.cos(b)),)])
        d=np.minimum(d,th_(q))
        def cu(sd,dark):
            def fn(v):
                an=np.arctan2(v[0],-v[1]); n=v.shape[1]; n1=noise(v,2.4,sd); n2=noise(v,8,sd+2,4); col=np.tile(np.array([.47,.260,.150],F)[:,None],(1,n)); col*=1-.55*sm(-.1,.7,n1); col*=1-.25*sm(.2,.8,n2); w=sm(.35,.9,n1+.5*n2)*.12; col=col*(1-w)+np.array([.70,.66,.58],F)[:,None]*w
                j=sm(-.512,-.524,v[2]) if dark else sm(.03,.05,v[2]); col=col*(1-j)+np.array([.20,.12,.075],F)[:,None]*j
                if dark: h=sm(.002,-.001,th_(v)); col=col*(1-h)+np.array([.030,.018,.014],F)[:,None]*h
                return col,np.full(n,.42,F),np.zeros(n,F)
            return fn
        out('upper',d,cu(11,1),.0048,lo2)
        rg=np.maximum(np.abs(np.hypot(q[0],q[1])-.095)-.007,np.abs(q[2]+.515)-.012); out('band',rg,sol((.16,.13,.11),.35,1.),.0048,lo2)
        d=cap(q,(0,0,-.02),(0,0,-.46),.106,.068); d=su(d,ell(q,(.02,-.02,-.13),(.108,.100,.16)),.05); d=np.maximum(d,-(-q[2]-.030)); d=np.maximum(d,-(q[2]+.455)); g=np.abs(q[2]+.40)-.0035; d=ss(d,np.maximum(g,np.abs(d)-.012),.003); out('fore',d,cu(23,0),.0048,lo2)
        cf=np.maximum(np.abs(np.hypot(q[0],q[1])-.067)-.008,np.abs(q[2]+.455)-.014); out('cuff',cf,sol((.16,.13,.11),.35,1.),.0048,lo2)
    else:
        out('upper',up-fl(.0045),sol(*SL),H,lo2); cf=np.maximum(np.hypot(q[0],q[1])-.090,np.abs(q[2]+.49)-.035); out('fore',np.maximum(fo-fl(.004),-(q[2]+.50)),sol(*SL),H,lo2); out('cuff',cf,sol((.75,.80,.86),.4),H,lo2)
    Q={}
    for n,v,f,c in P: Q.update({f'{k}_{n}_v':v,f'{k}_{n}_f':f,f'{k}_{n}_c':c}); print(k,n,len(v))
    return Q
def hand(name,curl,spread=.10,thumb=(.5,.5)):
    H=.0042; lo=(-.17,-.20,-.06); hi=(.17,.10,.46); p=grid(lo,hi,H); Rx=lambda a:np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]); Ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
    d=box(p,(0,0,.105),(.078,.030,.085),.03); d=su(d,cap(p,(0,0,-.03),(0,0,.03),.050,.055),.05); d=su(d,ell(p,(-.055,-.022,.075),(.035,.032,.06)),.02); d=d+.0
    for u in (-.040,.0,.040): d=ss(d,np.maximum(np.abs(p[0]-u*(.75+p[2]*1.6))-.0030,np.maximum(np.abs(d)-.010,-(p[2]-.03))),.004)   # пропилы между пястными
    d=ss(d,np.maximum(np.abs(p[2]-.028)-.0028,np.abs(d)-.010),.004)
    jt=1e3+0*p[0]; seg=1e3+0*p[0]
    def piece(a,b,r0,r1):
        v=b-a; l=np.linalg.norm(v); n=v/l; h=np.tensordot(n.astype(F),p-a.astype(F).reshape(3,1,1,1),(0,0)); s=cap(p,a,b,r0,r1); s=su(s,sph(p,a+v*.12,r0*1.06),.006); return np.maximum(np.maximum(s,.0045-h),h-l+.0045)
    for i in range(4):
        x=-.060+i*.040; a=np.array([x,0,.186-.012*abs(i-1.3)]); l=[.075,.055,.045]; s=[1,1.10,1.02,.80][i]; th=0; sp=(i-1.5)*spread; jt=np.minimum(jt,sph(p,a,.0185))
        for q in range(3):
            th+=curl[i]*[.9,1.1,.8][q]; b=a+Ry(sp)@Rx(th)@np.array([0,0,l[q]*s]); r=[.0225,.0205,.0185][q]*(.92 if i==3 else 1)
            if q<2: seg=np.minimum(seg,piece(a,b,r,r*.95)); jt=np.minimum(jt,sph(p,b,r*.80))
            else: s2=cap(p,a,b,r,r*.86); v=(b-a)/np.linalg.norm(b-a); h=np.tensordot(v.astype(F),p-a.astype(F).reshape(3,1,1,1),(0,0)); seg=np.minimum(seg,np.maximum(s2,.0045-h))
            a=b
    a=np.array([-.070,-.012,.055]); jt=np.minimum(jt,sph(p,a,.022))
    for q,(l,r) in enumerate([(.075,.027),(.060,.0225)]):
        v=np.array([-np.cos(thumb[0])*.9,-np.sin(thumb[1]+q*.35)*.9,np.sin(thumb[0])+.25]); v/=np.linalg.norm(v); b=a+v*l; s2=cap(p,a,b,r,r*.86); h=np.tensordot(v.astype(F),p-a.astype(F).reshape(3,1,1,1),(0,0)); s2=np.maximum(s2,.004-h) if q else np.maximum(s2,h-l+.004); seg=np.minimum(seg,s2); jt=np.minimum(jt,sph(p,b,r*.80)) if not q else jt; a=b
    body=np.minimum(d,seg); al=np.minimum(body,jt)
    v,f=mesh(al,lo,H); from scipy.ndimage import map_coordinates; vi=((v-np.array(lo))/H).T; J=map_coordinates(jt-body,vi,order=1); j=sm(.002,-.002,J); near=sm(.010,.0,map_coordinates(np.abs(jt)+np.abs(body)*.6,vi,order=1)); n1=noise(v.T,5,3); g=np.sin(v.T[2]*150+noise(v.T,6,8)*5+v.T[0]*90)
    c=np.tile(np.array([.44,.27,.175],F)[:,None],(1,len(v))); c*=1-.40*sm(-.1,.7,n1); c*=1-.22*sm(.55,.95,g); c*=1-.70*near; w=sm(.1,.7,noise(v.T,9,12))*.30; c=c*(1-w)+np.array([.66,.58,.48],F)[:,None]*w; c=c*(1-j)+np.array([.07,.045,.035],F)[:,None]*j; bl=gb(al)-al; k=np.clip(map_coordinates(-bl,vi,order=1)/.004,0,1); c*=1-.75*k
    return {f'hand_{name}_v':v,f'hand_{name}_f':f,f'hand_{name}_c':np.concatenate([c.T,(.30+.25*k)[:,None],np.zeros((len(v),1))],1).astype(F)}
def gb(a):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a,2.6)
if __name__=='__main__':
    if len(sys.argv)>1: # только одна кукла: python3 body.py clown
        from pack import q8; z=dict(np.load('body.npz')); z.update(q8(make(sys.argv[1]))); np.savez_compressed('body.npz',**z); sys.exit()
    import concurrent.futures as cf
    with cf.ProcessPoolExecutor(4) as ex:
        J=[ex.submit(make,k) for k in ('clown','devil','host')]+[ex.submit(hand,*a) for a in [('rest',[.42,.40,.42,.46],.13,(.5,.3)),('open',[.06,.02,.05,.10],.20,(.3,.2)),('point',[.03,1.35,1.4,1.45],.05,(1.1,1.0)),('two',[.03,.05,1.4,1.45],.22,(1.1,1.0)),('fist',[1.35,1.4,1.4,1.45],.03,(1.1,1.0)),('hold',[.85,.85,.85,.9],.06,(.9,1.0)),('claw',[.62,.55,.6,.66],.24,(.2,.4))]]
        Q={}; [Q.update(j.result()) for j in J]; 
        from pack import q8; np.savez_compressed('body.npz',**q8(Q))
