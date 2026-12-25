# Скелет, утка, лезвие, тосты: тот же способ лепки
from sdf import *; from heads import mir
def bones():
    H=.007; lo=(-.62,-.45,-1.2); hi=(.62,.40,1.12); p=grid(lo,hi,H); m=mir(p); q=p-np.array([0,.0,.58],F).reshape(3,1,1,1); mq=mir(q)
    d=ell(q,(0,.05,.18),(.30,.35,.34)); d=su(d,ell(q,(0,-.12,-.10),(.19,.17,.20)),.08); d=ss(d,ell(mq,(.115,-.31,.03),(.082,.14,.075)),.03); d=ss(d,ell(mq,(.022,-.33,-.10),(.028,.12,.055)),.015); d=su(d,cap(mq,(.13,-.24,-.06),(.25,.0,-.02),.022,.02),.03); d=ss(d,ell(mq,(.21,-.05,-.14),(.07,.14,.09)),.03)
    j=cap(mq,(0,-.27,-.37),(.17,-.12,-.33),.040,.035); j=su(j,cap(mq,(.17,-.12,-.33),(.20,.02,-.10),.035,.025),.03)
    for i in range(5):
        x=.022+i*.030; y=-.285+x*x*2.2
        d=su(d,ell(mq,(x,y,-.225),(.0135,.016,.034)),.004); j=su(j,ell(mq,(x,y-.0,-.300),(.0125,.015,.034)),.004)
    b=1e3+0*p[0]
    for i in range(15): z=.13-i*.085; b=np.minimum(b,su(ell(p,(0,.12,z),(.050,.048,.034)),cap(p,(0,.12,z),(0,.21,z-.02),.018,.010),.02))
    for i in range(8):   # рёбра — сплюснутые кольца
        z=-.20-i*.092; rx=.23+.10*np.sin((i+1.2)/8*2.6); ry=.20+.03*np.sin(i/8*3); zz=p[2]-z-.10*(p[1]/.25)*.8; ring=np.hypot(L(np.stack([p[0]/rx,(p[1]-.0)/ry]))*min(rx,ry)-min(rx,ry),zz)-.017; ring=np.maximum(ring,-np.maximum(np.abs(p[0])-.055,p[1])); b=np.minimum(b,ring)
    b=np.minimum(b,cap(p,(0,-.20,-.22),(0,-.235,-.66),.030,.020)); b=np.minimum(b,cap(m,(.03,-.17,-.14),(.44,.02,-.13),.022,.022))
    v,f=mesh(b,lo,H); r={'sk_v':None}; a={}; a['ribs']=(v,f); v,f=mesh(d,lo,H); a['skull']=(v,f); v,f=mesh(j,lo,H); a['sjaw']=(v,f)
    lo=(-.10,-.10,-.62); q=grid(lo,(.10,.10,.06),.006); bn=lambda L0,r:su(su(cap(q,(0,0,0),(0,0,-L0),r,r),sph(q,(.018,0,0),r*1.7),.03),sph(q,(-.012,0,-L0),r*1.7),.03); a['hum']=mesh(bn(.52,.022),lo,.006); a['rad']=mesh(np.minimum(bn(.46,.015),cap(q,(.04,0,-.02),(.03,0,-.46),.013,.013)),lo,.006)
    return a
def duck():
    H=.009; lo=(-.36,-.55,-.32); hi=(.36,.42,.50); p=grid(lo,hi,H); m=mir(p); d=ell(p,(0,.03,-.06),(.26,.33,.20)); d=su(d,ell(p,(0,.30,.05),(.10,.10,.09)),.12); d=su(d,sph(p,(0,-.16,.24),.175),.07); w=ell(m,(.235,.08,-.02),(.05,.19,.10)); d=su(d,w,.03); bk=su(ell(p,(0,-.35,.215),(.095,.10,.026)),ell(p,(0,-.33,.185),(.075,.075,.022)),.008); v,f=mesh(d,lo,H); v2,f2=mesh(bk,lo,H); return (v,f),(v2,f2)
def toast():
    H=.0062; lo=(-.50,-.36,-.60); hi=(.50,.10,.62); p=grid(lo,hi,H); m=mir(p); x,y,z=p
    pl=su(box(np.stack([x,z,0*x]),(0,-.12,0),(.36,.40,1),.07),sph(np.stack([m[0],z,0*x]),(.215,.33,0),.215),.05); pl=pl+.010*noise(p,2.2,3); th=np.abs(y+.13)-.085-.012*noise(p,3.0,5)-.02*sm(-.10,.0,pl); d=np.maximum(pl,th); d=-su(-pl,-th,.05)*1.0 if False else si(pl,th,.045)
    por=np.abs(noise(p,7.5,8,2)); d=d+.010*sm(.16,.04,por)*(y<-.17)*sm(-.02,-.06,pl)
    for s in (0,): d=ss(d,ell(m,(.135,-.24,.10),(.070,.07,.056)),.02)
    ml=z+.215-.9*x*x; a=np.maximum(np.abs(x)-.20,ml); gp=.006; up=np.maximum(d,-(a-gp)); jw=np.maximum(d,a+gp); Q={}
    for k,s in (('toU',up),('toJ',jw)):
        v,f=mesh(s,lo,H); q=v.T; X,Y,Z=q; mx=np.abs(X); n=noise(q,1.8,4); c=np.tile(np.array([.50,.24,.055],F)[:,None],(1,len(v))); r=np.full(len(v),.75,F)
        def put(col,w,ro=None):
            nonlocal c,r; w=np.clip(w,0,1); c=c*(1-w)+np.array(col,F)[:,None]*w; r=r if ro is None else r*(1-w)+ro*w
        put([.30,.10,.016],sm(-.1,.7,n)*.8); pd=su(box(np.stack([X,Z,0*X]),(0,-.12,0),(.36,.40,1),.07),sph(np.stack([mx,Z,0*X]),(.215,.33,0),.215),.05); put([.20,.060,.010],sm(-.055,-.02,pd)); put([.09,.026,.006],sm(-.018,.0,pd)); put([.09,.026,.006],sm(-.12,-.07,Y))
        fr=sm(-.14,-.17,Y); di=np.abs(mx-.135)/.082+np.abs(Z-.10)/.185; put([.022,.009,.005],sm(1.08,.95,di)*fr); sl=np.sqrt((X/.27)**2+((Z+.215-1.5*X*X)/.075)**2); put([.022,.009,.005],sm(1.06,.92,sl)*fr); put([.30,.012,.012],sm(.80,.62,sl)*fr,.4); put([.28,.03,.012],sm(.062,.045,np.hypot(mx-.27,Z+.07))*fr*.8)
        Q.update({k+'_v':v,k+'_f':f,k+'_c':np.concatenate([c.T,r[:,None],np.zeros((len(v),1))],1).astype(F)})
    return Q
if __name__=='__main__':
    Q={}; [Q.update({k+'_v':v,k+'_f':f}) for k,(v,f) in bones().items()]; a,b=duck(); Q.update(duck_v=a[0],duck_f=a[1],bill_v=b[0],bill_f=b[1]); Q.update(toast()); np.savez_compressed('props.npz',**Q); print({k:len(v) for k,v in Q.items() if k.endswith('_v')})
