# Свой рот у каждого образа, как на концерте. Буквы из lips.py одни и те же, а двигается каждый по-своему:
# ведущий: вся нижняя пластина лица падает прямо вниз на «а», на «и» и «э» челюсть почти стоит и видны сжатые зубы, на «о» и «у» маленький круглый рот; позы щёлкают за 1-2 кадра и стоят
# чёрт: та же механика, прорезь дугой, чуть мягче. золотой робот: только люк, губы не двигаются. клоун: челюсть падает доской целиком от углов рта, как у куклы чревовещателя. пальма: живой мягкий рот
import numpy as np
from scipy.ndimage import gaussian_filter1d as gs
H=dict(host=(.085,.0065),devil=(.070,.009),robo=(.080,.007))   # сколько секунд поза стоит и как быстро меняется
def snap(X,R,hold,w=1.,thr=.16):   # поза держится, потом рывком сменяется самой яркой из ближайших
    n=len(X); O=np.empty_like(X); c=X[0]*0; last=-9999; h=int(hold*R); la=int(.055*R); I=np.zeros(n,int); k=0
    for i in range(n):
        if i-last>=h:
            q=X[i:i+la]; d=np.abs((q-c)*w).max(1); j=int(d.argmax())
            if d[j]>thr or (np.abs(q).max()<.05 and np.abs(c).max()>0): c=q[j].copy() if np.abs(q).max()>=.05 else c*0; last=i; k+=1
        O[i]=c; I[i]=k
    return O,I
def style(kind,L,R,seed=0):
    """L: челюсть, растянуть, труба, сжать, губа под зубы, открыть. Назад: челюсть, улыбка, труба, сжать, под зубы, линза губ, сдвиг челюсти вбок"""
    j,w,r,p,u,o=[np.clip(q,0,1.2) for q in L.T]; n=len(j); rd=np.clip(r/.60,0,1); ii=np.clip((w-.28)/.30,0,1)*np.clip((.75-j)/.25,0,1)*(1-rd); jx=np.zeros(n); f=.8
    if kind in ('host','devil'):
        a,b=(.86,.80) if kind=='host' else (.70,.55); jw=np.interp(j*(1-a*rd)*(1-b*ii),[0,.12,.32,.45,.58,.95],[0,0,.07,.34,.86,1.05]); cons=np.clip((.40-j)/.2,0,1)*np.clip(o/.25,0,1)*(1-rd); op=np.maximum(.72*rd,np.maximum(.62*ii,.50*cons))*(1-.60*np.clip(jw,0,1)); op=np.maximum(op,.55*np.clip((j-.10)/.2,0,1)*np.clip((.6-jw)/.3,0,1)*(1-np.clip(p,0,1)))
        X=np.stack([jw,.30*ii,.80*rd,np.clip(p,0,1)*.75,.5*u,op],1); X[p>.55,0]=0; X[p>.55,5]=0
        X,I=snap(X,R,H[kind][0]); g=np.random.default_rng(seed).uniform(-1,1,I.max()+2); jx=g[I]*np.clip(X[:,0]-.25,0,1)*(.30 if kind=='host' else .16); s=H[kind][1]*R; X=gs(X,s,axis=0); jx=gs(jx,s)
    elif kind=='robo':
        X=np.zeros((n,6)); X[:,0]=np.interp(j,[0,.16,.30,.62,.95],[0,.05,.42,.82,1.08])*(1-.35*rd); X[p>.55,0]=0; X,I=snap(X,R,H[kind][0]); g=np.random.default_rng(seed).uniform(-1,1,I.max()+2); jx=g[I]*X[:,0]*.10; X=gs(X,H[kind][1]*R,axis=0); jx=gs(jx,H[kind][1]*R)
    elif kind=='clown':   # деревянная челюсть ходит вверх-вниз целиком, чёрные губы чуть помогают
        jw=np.interp(j*(1-.45*rd),[0,.10,.30,.45,.60,.95],[0,.02,.24,.52,.86,1.08]); X=np.stack([jw,.36*w,.50*r,.42*p,.35*u,.25*np.clip(o*2,0,1)*(1-p)+.35*rd],1); X[:,0]*=1-.8*np.clip((p-.35)/.3,0,1); X=gs(X,.012*R,axis=0)
    else:   # пальма
        X=np.stack([1.05*j*(1-.30*rd),.55*w+.10*np.clip(j*2,0,1),.78*r,.66*p,.5*u,.55*rd+.40*o*(1-rd)],1); X=gs(X,.012*R,axis=0)
    X=X.copy(); X[:,5]/=f; return X,jx
