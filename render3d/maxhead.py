# Кукольная голова: пропорции лица (468 точек) -> контур челюсти -> гладкая поверхность -> доработка лепкой. Фотографий здесь нет.
import numpy as np
from sdf import *
from scipy.spatial import cKDTree
from scipy.ndimage import zoom
S=.0018; EZ0=.037; NY=-.345   # масштаб: точка картинки -> единицы куклы; высота глаз; кончик носа
yf=lambda px: (px-774)*S+NY   # профиль: слева направо = вглубь
zf=lambda py: EZ0-(py-372)*S
# форма: skull.npz (поле расстояний), точки лица: lm468.npy. Лепка подогнана по шести рендерам головы, см. tools в sculpt/
def landmarks(): return np.load('lm468.npy').astype(np.float64)
def HL(y,k=1.): return .302+.086*sm(-.128,-.150,y)*k   # линия волос: ровный кант надо лбом, ступенька на висках
LIPS=sorted({61,185,40,39,37,0,267,269,270,409,291,146,91,181,84,17,314,405,321,375,78,191,80,81,82,13,312,311,310,415,308,95,88,178,87,14,317,402,318,324})
LIPS_UP=[61,185,40,39,37,0,267,269,270,409,291]; LIPS_LO=[61,146,91,181,84,17,314,405,321,375,291]; IN_UP=[78,191,80,81,82,13,312,311,310,415,308]; IN_LO=[78,95,88,178,87,14,317,402,318,324,308]
EYE_R=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; EYE_L=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
BR=[[70,63,105,66,107],[300,293,334,296,336]]; BRB=[[46,53,52,65,55],[276,283,282,295,285]]
def up(c,ax,p):   # грубую сетку -> на точки
    from scipy.ndimage import map_coordinates,spline_filter
    h=ax[0][1]-ax[0][0]; q=np.stack([(p[i]-ax[i][0])/h for i in range(3)]).reshape(3,-1); return map_coordinates(spline_filter(c,3),q,order=3,mode='nearest',prefilter=False).reshape(p.shape[1:]).astype(F)
def pdist(x,z,poly):  # знаковое расстояние до многоугольника в плоскости xz (<0 внутри)
    d=np.full(x.shape,1e9,F); ins=np.zeros(x.shape,bool); n=len(poly)
    for i in range(n):
        a,b=poly[i],poly[(i+1)%n]; e=b-a; wx,wz=x-a[0],z-a[1]; t=np.clip((wx*e[0]+wz*e[1])/(e@e+1e-12),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wz-e[1]*t)**2); c=((a[1]<=z)&(b[1]>z))|((b[1]<=z)&(a[1]>z)); 
        with np.errstate(all='ignore'): xi=a[0]+(z-a[1])/(b[1]-a[1])*e[0]
        ins^=c&(x<xi)
    return np.where(ins,-1,1)*np.sqrt(d)
def line(P,ids,x): q=P[ids]; o=np.argsort(q[:,0]); return np.interp(x,q[o,0],q[o,2]).astype(F)
EO=1.; JW=.150; EC=(.1409,-.1587,.0487); ER=.0558; AX=.08   # полуширина челюстной вставки, центр и радиус глаза, ось развёртки
LO=(-.48,-.48,-.58); HI=(.48,.60,.62)
def mir(p): q=p.copy(); q[0]=np.abs(q[0]); return q
G=lambda x,s: np.exp(-(x/s)**2)
def zlip(P,x): return .5*(line(P,IN_UP,x)+line(P,IN_LO,x))
def eyed(x,z,P):   # расстояние до глазной щели, чуть раскрытой по высоте
    r=[]
    for E in (EYE_R,EYE_L): q=P[E][:,[0,2]].copy(); m=q[:,1].mean(); q[:,1]=m+(q[:,1]-m)*EO; r.append(pdist(x,z,q))
    return np.minimum(*r)
def base(p,P,o):
    from scipy.ndimage import map_coordinates
    x,y,z=p; m=mir(p); k=np.load('skull.npz'); h=float(k['h']); nk=sm(.02,.12,y);   # шея опускается отвесно в воротник, а не назад
    d=map_coordinates(k['d'].astype(F),np.stack([(q_-LO[i])/h for i,q_ in enumerate((x*(1+.10*nk*sm(-.40,-.56,z)),y+.25*nk*sm(-.24,-.58,z)*sm(.05,.34,y),z))]).reshape(3,-1),order=1,mode='nearest').reshape(x.shape).astype(F); fr=sm(.06,-.06,y); eye=eyed(x,z,P)
    d=d-.0022*G(np.maximum(eye-.002,0),.005)*fr*(eye<.05)+.0030*G(eye-.013,.004)*fr*(z>.045)   # край век и складка верхнего века
    lo=np.concatenate([P[LIPS_UP],P[LIPS_LO][::-1][1:-1]])[:,[0,2]]; lp=pdist(x,z,lo); d=d-.0022*sm(.002,-.010,lp)*fr
    ys=P[2,1]; zs=P[2,2]; d=ss(d,ell(m,(.043,ys-.020,zs+.012),(.017,.026,.014)),.007)          # ноздри
    jl=np.interp(y,[-.24,-.12,-.02,.05,.10,.14,.165,.185,.22],[-.475,-.452,-.428,-.398,-.350,-.285,-.215,-.130,-.02]).astype(F); xn=np.interp(z,[-.58,-.42,-.25,-.10,.02,.10],[.205,.214,.228,.255,.305,.40]).astype(F); yb=np.interp(z,[-.58,-.40,-.25,-.10,.0,.10],[.255,.252,.252,.272,.315,.40]).astype(F); yr=y-.17; nd=(np.sqrt((x/xn)**2+(yr/np.where(yr>0,yb,.25))**2)-1)*.20; d=ss(d,np.maximum((z-jl)*.80,-nd),.030)   # под линией челюсти шея уже, затылок уходит в неё плавно
    if o.get('devil'): d=su(d,ell(m,(.205,-.125,-.055),(.085,.075,.050)),.05)   # скулы плоские и широкие
    return d+.0007*noise(p,9,5,3), eye, lp
def cseams(p):
    x,y,z=p; ax=np.abs(x); off=lambda c: np.where(c,0,1).astype(F)
    return [seam(p)+off(y<.03), z+.232-.16*(ax-.15)+off((ax>.152)&(y<.15)), z+.085-.10*np.sin(ax*11+1.1*np.sign(x))*.3+off((ax>.225)&(y<.15)), y+.030-.10*(z+.16)+off((ax>.2)&(z<-.088)&(z>-.40))]
# --- чёрт: крупные лаковые пластины со щелями, раскладка с концерта
def dseams(p):
    x,y,z=p; ax=np.abs(x); off=lambda c: np.where(c,0,1).astype(F); it=lambda a,b:np.interp(ax,a,b).astype(F)
    f2=it([0,.03,.06,.10,.15,.21,.28,.34],[-.002,-.006,-.022,-.044,-.060,-.066,-.056,-.040]); f4=it([0,.05,.10,.16,.24,.34],[-.2065,-.2060,-.196,-.182,-.172,-.165]); v3=np.interp(z,[-.21,-.12,-.03],[.112,.124,.138]).astype(F); fr=y<.085
    return [np.abs(ax-.0125)+off((z>f2)&(y<.05)), z-f2+off(fr), z-f4+off(fr), ax-v3+off((z<f2)&(z>f4)&fr), y-.085+off((z>-.165)&(z<.30)&(ax>.2))]
XC=.150   # клоун: челюсть отдельной доской, прорези идут отвесно от углов рта до самого низа подбородка и падает она вся
SOFT=('lux',)   # губы мягкие, щека и челюсть одним куском; у остальных челюсть отдельной деталью
_XJ=None
def xj(z):   # где резать до ухмылки, чтобы после неё линия стояла ровно на XC
    global _XJ
    if _XJ is None:
        import mimic; zz=np.linspace(-.56,-.15,83); x=np.full(83,XC)
        for _ in range(12): x=x+.7*(XC-(x+mimic.grin(np.stack([x,0*x-.20,zz],-1),'jaw')[:,0]))
        _XJ=(zz,x)
    return np.interp(z,*_XJ).astype(F)
DY=-.040; HX=.285   # ведущий: лицо отдельной пластиной, край у виска; петля маски
def door(y,z): return np.maximum(y-DY,z-(HL(y)-.004))
def cutjaw(p,P,k=''):   # у каждого образа своя челюсть, как на концерте
    x,y,z=p; ax=np.abs(x)
    if k=='devil': ln=zlip(P,np.clip(x,-.122,.122))-.26*np.clip(ax-.122,0,1)-.55*np.clip(ax-.122,0,1)**2; return np.maximum(z-ln,(y-.055)*.9)   # прорезь дугой: от губ вниз к углам челюсти
    if k=='host': ln=zlip(P,np.clip(x,-.13,.13))-.055*np.clip(ax-.13,0,1)-.9*np.clip(ax-.13,0,1)**2; return np.maximum(z-ln,y-DY)   # у ведущего падает вся нижняя пластина лица, от щеки до щеки
    if k=='clown': return np.maximum(np.maximum(ax-xj(z),z-zlip(P,np.clip(x,-.13,.13))),y-DY)
    return np.maximum(np.maximum(ax-JW-.07*(z+.25),z-zlip(P,x)),y-.02)
def cutlips(p,P,k):   # мягкий рот: щель только между губами
    x,y,z=p; ax=np.abs(x); zl=zlip(P,np.clip(x,-.13,.13)); s=np.maximum(np.maximum(np.abs(z-zl)-.0034,ax-(.120 if k=='lux' else .114)),y+.06)
    return s
def groove(d,g,w=.0035,dep=.016,k=.005): return ss(d,np.maximum(np.abs(g)-w,np.abs(d)-dep),k)
def seam(p): x,y,z=p; return z-.292-.052*np.sin(x*7.5+.9)-.10*x*np.abs(x)                                # шов поперёк лба
def cheek(p): x,y,z=p; return np.where(np.abs(x)>JW-.004,z+.245+.03*np.sign(x)*0-.10*(np.abs(x)-JW),1)
OPT=dict(lux=dict(young=1),clown=dict(young=1),host=dict(young=1),devil=dict(devil=1),robo={})
def build(k,H=.0050):
    P=landmarks(); o=OPT[k]; p=grid(LO,HI,H); x,y,z=p; m=mir(p); d,eye,lp=base(p,P,o); fr=y<.0
    if k=='devil':
        S_=dseams(p); [d:=groove(d,g,.0050,.030,.006) for g in S_]
        for g in S_[1:3]: d=d-.0022*np.exp(-((g-.013)/.008)**2)*(np.abs(g)<.1)   # край пластины чуть приподнят
    if k=='clown':   # тонкие стыки пластин: через лоб, по щеке к уху и вниз от скулы
        off=lambda c: np.where(c,0,1).astype(F); ax=m[0]
        for g in cseams(p): d=groove(d,g,.0022,.012,.004)
    if k=='robo':
        for g in (z-.215-.02*np.cos(m[0]*10),m[0]-.215-.05*z,z+.115+np.where(m[0]>.13,0,1),np.where(z>.21,x,1)): d=groove(d,g+np.where(y<.20,0,1),.0035,.018)
        for zz in np.linspace(-.38,.40,10): 
            xx=.232+.05*zz; s=np.hypot(m[0]-xx,z-zz); d=su(d,np.maximum(s-.010,np.abs(d)-.009),.003)
        d=su(d,np.maximum(np.abs(eye-.016)-.009,np.abs(d)-.014),.004)
    solid=d; shell=np.maximum(d,-(d+.034)); cj=cutjaw(p,P,k); gap=.0030; slit=np.maximum(eye+(.002 if k!='robo' else -.004),y-.02)
    U=np.maximum(np.maximum(np.maximum(shell,-(cj-gap)),-slit),-(z+.505)); J=np.maximum(np.maximum(d,-(d+.055)),cj+gap); parts={'up':U,'jaw':J}
    if k=='host': dr=door(y,z); parts={'up':np.maximum(U,-dr+.0016),'face':np.maximum(U,dr+.0016),'jaw':J}; parts['fl'],parts['fr']=[np.maximum(parts['face'],q*x+.0003) for q in (1,-1)]   # то же лицо двумя половинами: маска на три части
    if k in SOFT:
        U=ss(np.maximum(np.maximum(shell,-slit),-(z+.505)),cutlips(p,P,k),.007); parts={'up':U}
    out={f'{k}_depth':np.clip(-solid[::2,::2,::2]/.06*120,-20,120).astype(np.int8)}   # глубина под поверхностью: по ней красится распил
    for n,s in parts.items(): v,f=mesh(s,LO,H); q=v.T; th=np.arctan2(q[0],-(q[1]-AX))/np.pi; out[f'{k}_{n}_v']=v; out[f'{k}_{n}_f']=f; out[f'{k}_{n}_uv']=np.stack([.5+.5*th*(1.6-.6*np.abs(th)),(q[2]-LO[2])/(HI[2]-LO[2])],-1).astype(F)
    return P,solid,out,H
def texpos(solid,H,W=1792,Hh=1280):   # трёхмерная точка под каждым пикселем развёртки
    from scipy.ndimage import map_coordinates
    u=(np.arange(W)+.5)/W*2-1; a=np.abs(u); th=np.sign(u)*(1.6-np.sqrt(2.56-2.4*a))/1.2*np.pi; z=LO[2]+(np.arange(Hh)+.5)/Hh*(HI[2]-LO[2]); T,Zz=np.meshgrid(th,z); dx,dy=np.sin(T),-np.cos(T); r=np.full(T.shape,.46,F)
    for _ in range(16): q=np.stack([(dx*r-LO[0])/H,(dy*r+AX-LO[1])/H,(Zz-LO[2])/H]); r-=np.clip(map_coordinates(solid,q,order=1,mode='nearest'),-.05,.08)*.85; r=np.clip(r,.02,.6)
    return np.stack([dx*r,dy*r+AX,Zz]).astype(F)

def bez(P,ids,x): return line(P,ids,x)
def browmap(P,q,seed=8):   # густая тёмная бровь: волоски от переносицы вверх, дальше по дуге к виску; возвращает закраску на точках q
    from PIL import Image,ImageDraw; from scipy.ndimage import map_coordinates,gaussian_filter
    R=3200; W,Hh=int(.64*R),int(.24*R); X0,Z0=-.32,-.02; im=Image.new('L',(W,Hh)); d=ImageDraw.Draw(im); g=np.random.default_rng(seed); so=np.zeros((Hh,W),F); zz,xx=np.mgrid[0:Hh,0:W]; xx=X0+xx/R; zz=Z0+zz/R
    for i in (0,1):
        a=P[BR[i]][:,[0,2]].copy(); b=P[BRB[i]][:,[0,2]].copy(); s=-1 if i==0 else 1; o=np.argsort(np.abs(a[:,0])); a,b=a[o],b[np.argsort(np.abs(b[:,0]))]; t=np.linspace(0,1,40); f=lambda p:np.stack([np.interp(t,np.linspace(0,1,5),p[:,k]) for k in (0,1)],-1); A,B=f(a),f(b)
        A[:,1]=gaussian_filter(A[:,1],4,mode='nearest')+.004; B[:,1]=gaussian_filter(B[:,1],4,mode='nearest')+.004; th=np.interp(t,[0,.12,.55,1],[.60,.95,.82,.16]); m=(A+B)/2; hw=(A-B)/2*th[:,None]; hw[:,0]*=.3; A,B=m+hw,m-hw
        sd=pdist(xx.astype(F),zz.astype(F),np.concatenate([A,B[::-1]])); so=np.maximum(so,sm(.006,-.008,sd))
        T=np.gradient(m,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        for _ in range(1500):
            u=g.random()**.9; j=u*39; k=int(j); w=g.random(); p=B[k]*(1-w)+A[k]*w-[0,.004]; an=np.interp(u,[0,.18,.6,1],[1.25,.75,.28,.05])*(1-.45*w)+g.normal(0,.10); c,e=np.cos(an),np.sin(an); D=np.array([T[k,0]*c-s*0*e,T[k,1]*c+e]); L=.030*np.interp(u,[0,.2,.8,1],[.75,1,.95,.75])*(.7+.5*g.random()); pts=[]
            for n in range(6): pts.append(((p[0]-X0)*R,(p[1]-Z0)*R)); p=p+D*L/5; D=D+np.array([T[k,0]*.10,-.07])
            v=int(150+105*g.random()); d.line(pts[:4],fill=v,width=6); d.line(pts[3:],fill=int(v*.75),width=4)
    A=np.maximum(np.asarray(im,F)/255,so*.86); return map_coordinates(gaussian_filter(A,1.2),np.stack([(q[2]-Z0)*R,(q[0]-X0)*R]),order=1,mode='constant')*(q[1]<.05)
def paint(k,q,P,solid,H):
    from scipy.ndimage import map_coordinates,gaussian_filter
    x,y,z=q; sh=x.shape; N=lambda f,s=0,o=4,sc=(1,1,1): snoise(q*np.array(sc,F).reshape(3,1,1),f,s,o); px=sh[0]/928; ax=np.abs(x); front=sm(.05,-.03,y); c=np.zeros((3,)+sh,F); r=np.full(sh,.45,F); me=np.zeros(sh,F); h=np.full(sh,.5,F)
    def put(col,a,ro=None,m=None):
        nonlocal c,r,me
        a=np.clip(a,0,1); c=c*(1-a)+np.array(col,F).reshape(3,1,1)*a
        if ro is not None: r=r*(1-a)+ro*a
        if m is not None: me=me*(1-a)+m*a
    # впадины по самой форме: грязь собирается там сама
    g=(q-np.array(LO,F).reshape(3,1,1))/H; bl=gaussian_filter(solid,3.2); cav=np.clip((solid-bl)[tuple(np.clip(g.round().astype(int)[i],0,solid.shape[i]-1) for i in range(3))]/.005,-1,1)
    eye=eyed(x,z,P)+np.where(y>.0,1,0); lo=np.concatenate([P[LIPS_UP],P[LIPS_LO][::-1][1:-1]])[:,[0,2]]; lp=pdist(x,z,lo)+np.where(y>0,1,0); n1=N(2.2,2); n2=N(7,4); n3=N(26,6,3); drip=N(1,7,4,(22,8,2.6)); zl=zlip(P,x)
    iso=lambda v:(lambda g:np.abs(v)/(np.hypot(g[0],g[1])*px+1e-4))(np.gradient(v)); wq=.10*n2+.03*n3; ck=iso(N(3.0,11,2)+wq); ck2=iso(N(6.6,17,2)+wq*1.4); ck3=iso(N(11,19,1)+wq); mk=sm(-.10,.30,N(1.7,21,2)+.55*sm(.08,.22,z)); crack=np.maximum(np.maximum(sm(1.9,.7,ck+.8*n3)*mk,.85*sm(1.5,.5,ck2)*sm(.0,.35,N(2.4,23,2)+.35*sm(.10,.24,z))),.6*sm(1.3,.4,ck3)*sm(.15,.4,N(2.9,29,2)+.2*sm(.12,.24,z))); ct=P[4]; nose=np.sqrt((x/.050)**2+((z-ct[2]+.014-.05*np.clip(n2,0,1)*G(x,.03))/.042)**2+((y-ct[1]-.02)/.060)**2)
    bl_,br_=[(P[BR[i]][:,[0,2]],P[BRB[i]][:,[0,2]]) for i in (0,1)]; brow=np.minimum(*[pdist(x,z,np.concatenate([a,b[::-1]])) for a,b in (bl_,br_)])+np.where(y>.05,1,0)
    ec=np.where(x<0,P[EYE_R][:,0].mean(),P[EYE_L][:,0].mean()); ez=P[EYE_R][:,2].mean(); sx=(x-ec)*np.sign(x)
    bw=browmap(P,q)
    if k=='host': bw=bw*(1-sm(.0095,.0055,np.abs(x+.196+.35*(z-.115)))*(x<0))   # бровь с разрывом, как у ведущего на концерте
    if k=='clown':
        put((.50,.30,.205),np.ones(sh),.42); put((.36,.17,.11),sm(-.1,.7,n1)*.5); put((.60,.20,.14),G(ax-.20,.07)*G(z+.09,.09)*.35*front)
        cov=sm(-.62,-.05,n2*.7+n1*.5+.55-(.62*sm(-.38,-.54,z) if k=='clown' else 1.0*sm(-.24,-.50,z))-(.7 if k=='clown' else 1.1)*sm(.29,.38,ax)*sm(.3,.1,z)-.9*sm(.02,.16,y)*sm(.32,.2,z)-.45*G(np.hypot(sx+.02,z-ez+.02),.05)); cov=cov*(1-.55*sm(.25,.75,n3)*sm(.95,.4,cov)); cov=cov*(1-(.55*sm(.225,.31,ax+.03*n2)*sm(.14,.02,z)+.30*sm(-.36,-.47,z+.03*n2)) if k=='clown' else 1)
        put((.70,.625,.535) if k=='clown' else (.47,.455,.425),cov*.98,.44 if k=='clown' else .16); put((.60,.47,.38) if k=='clown' else (.62,.52,.44),cov*sm(.05,.6,n2)*(.42 if k=='clown' else .45)); h=h+.22*cov-.05
        if k=='clown': put((.20,.17,.12),cov*sm(.25,.95,N(4.2,51,4)+.25*n3)*.30,.6); put((.10,.075,.055),sm(.2,.8,N(1.4,57,4,(10,10,2.2))+.2*n3)*.16*front,.5)
    if k=='clown':   # грим по фото: белила, тёмные глазницы под бровями, красные клинья над бровями, кровь под глазами, размазанный тёмный рот
        sg=np.sign(x); zb=np.where(x<0,np.interp(x,P[BR[0]][:,0],P[BR[0]][:,2]),np.interp(-x,-P[BR[1]][:,0],P[BR[1]][:,2])); u=z-ez; zu=z-zl
        put((.130,.065,.050),sm(1.50,.62,np.sqrt(((sx-.012)/.122)**2+((u-.008)/.080)**2)+.16*n2)*.74*front,.55)            # мягкая тень вокруг глаза
        put((.020,.013,.012),sm(1.18,.70,np.sqrt(((sx-.016)/.106)**2+((u-.030)/.044)**2)+.14*n2+.07*n3)*.96*front,.6)      # глазница от брови до века
        put((.016,.010,.010),sm(1.25,.62,np.sqrt(((sx-.010)/.106)**2+((u+.032)/.034)**2)+.20*n2+.10*n3)*.88*front,.55)     # под нижним веком
        put((.024,.014,.013),sm(1.2,.5,np.sqrt(((sx-.095)/.045)**2+((u+.004-.35*(sx-.095))/.022)**2)+.2*n2)*.85*front,.5)  # стрелка наружу
        put((.36,.185,.130),sm(1.35,.35,np.sqrt(((sx-.022)/.115)**2+((u+.085)/.085)**2)+.30*n2+.16*n3)*.74*front,.5)   # белила стёрлись, видна кожа
        gr=sm(-.25,.75,N(1,31,4,(26,8,7))+.45*G(sx-.03,.06)+.4*n3); put((.095,.034,.026),gr*sm(ez-.035,ez-.060,z)*sm(ez-.215,ez-.090,z)*sm(.115,.060,np.abs(sx-.010))*.85*front,.5)   # грязные потёки
        an=np.arctan2(sx-.045,-(u-.004)); rr=np.hypot(sx-.045,u-.004); Lr=.082+.085*(.5+.5*np.sin(an*7+1.2+sg*.7))*(.45+.55*np.sin(an*19+sg*2+n2)**2)+.030*n3; st=.5+.5*np.sin(an*41+2.6*n2+sg); st=st*.55+.45*(.5+.5*np.sin(an*87+3*n3+1)); w_=sm(-.95,-.35,an)*sm(1.75,1.25,an)*front   # кровь под глазом: рваный веер тонких потёков
        bl=sm(.0,.022,Lr-rr)*sm(.034,.046,rr)*w_*sm(.22,.50,st+.35*sm(.075,.045,rr)+.25*n3); put((.34,.010,.012),bl*.94,.26); put((.58,.016,.018),bl*sm(.55,.85,st+.2*n3)*.8,.18); put((.075,.012,.012),bl*sm(.052,.036,rr)*.75,.3); sp_=sm(.62,.80,N(70,79,2)+.25*n2)*w_*sm(.20,.10,rr)*sm(.05,.07,rr); put((.34,.010,.012),sp_*.85,.25); h=h+.12*bl+.1*sp_
        dirt=sm(.30,.75,N(34,53,3)+.35*n2)*(G(ax-.17,.11)*G(z-ez+.13,.11)+.55*G(ax-.10,.07)*G(z-ct[2]+.12,.05)); put((.16,.095,.070),dirt*.62*front,.6)   # мелкая грязь на щеках и у рта
        q_=np.clip((z-zb+.010)/.088,-1,2); tri=np.abs(sx+.016+.012*q_)-.024*np.clip(1-q_,0,1)**.9+.007*n2+.006*n3; put((.30,.007,.010),sm(.0045,-.003,tri)*(q_>0)*(q_<1)*front*(.95-.35*sm(.4,.9,n3)),.34)
        put((.017,.011,.009),np.clip(bw*1.35,0,1)*.97,.6); h=h+.10*bw
        put((.135,.070,.055),(sm(1.45,.75,np.sqrt((x/.060)**2+((z-ct[2]+.010)/.050)**2)+.12*n2)*.60+.60*G(ax-.050,.014)*G(z-ct[2]-.050,.060)*sm(.02,.045,ax))*front,.5); put((.07,.030,.024),sm(.95,.35,np.sqrt((x/.042)**2+((z-ct[2]+.026)/.020)**2)+.2*n2)*.75*front,.45)   # нос: тень по бокам и на кончике
        nt_=np.sqrt((x/(.034-.10*np.clip(z-ct[2]-.004,0,.2)))**2+((z-ct[2]-.012)/np.where(z>ct[2]+.012,.056,.030))**2); put((.36,.006,.010),sm(1.06,.80,nt_+.05*n2)*front*sm(ct[1]+.085,ct[1]+.045,y)*.96,.09); h=h+.05*sm(1.,.8,nt_)   # лаковый красный кончик носа, как на концерте
        put((.30,.19,.15),(G(ax-.255-.10*(z+.17),.030)*sm(-.33,-.24,z)*sm(-.02,-.10,z)*.55+G(ax-.060-(-.120-z)*.86,.013)*sm(-.262,-.225,z)*sm(-.105,-.135,z)*.62)*front,.5)   # под скулой и складка у рта
        zz=zlip(P,np.clip(x,-.13,.13)); T=lambda *v:np.array(v,F); r_=[(0,.047),(.030,.060),(.062,.066),(.100,.052),(.140,.036),(.196,.034),(.166,.004),(.140,-.030),(.118,-.054),(.085,-.074),(.045,-.084),(0,-.086)]; l_=[(-u,v+.004*np.sin(u*40)) for u,v in r_[::-1][1:-1]]; sp_d=pdist(x,z-zz,np.array(r_+l_,F))+np.where(y>-.02,1,0)   # чёрная клякса: верхняя и нижняя губа целиком, острые хвосты в стороны
        put((.10,.045,.036),sm(.030,-.002,sp_d+.010*n2)*.45*front,.55); put((.020,.012,.011),sm(.006,-.005,sp_d+.012*n2+.007*n3)*.97*front,.30); put((.030,.012,.012),sm(.006,-.006,lp)*front*.9,.10); h=h+.06*sm(.004,-.004,sp_d+.010*n2)
        put((.020,.010,.009),sm(.0085,.0040,np.abs(ax-xj(z)+.0012*n3))*sm(.004,-.010,z-zz)*sm(.02,-.02,y)*.95,.6); put((.20,.12,.09),sm(.030,.008,np.abs(ax-xj(z)))*sm(-.040,-.070,z-zz)*front*(.35+.35*n2),.55)      # прорези дощечки
        cs_=np.min([np.abs(g) for g in cseams(q)],0); put((.05,.025,.020),sm(.0048,.0022,cs_),.7); put((.24,.15,.115),sm(.020,.004,cs_)*(.4+.4*n2)*.7,.55)
        por=N(120,83,2); put((.30,.19,.14),sm(.35,.9,por)*cov*.22,.6); h=h+.05*por*cov
    fade=lambda: sm(.17,.0,HL(y)-z)*sm(-.13,.02,y)*(z<HL(y)); dots=sm(.15,.55,N(150,91,2)+.25*n3)   # выбритый висок: плавно густеющая щетина
    if k=='host':   # светлая кукольная кожа: тёплый тон, румянец, лёгкие потёртости
        put((.46,.385,.325),np.ones(sh),.34); put((.52,.40,.33),sm(-.2,.8,n1)*.35); put((.40,.31,.25),sm(.0,.9,n2)*.25); put((.55,.27,.22),(G(ax-.205,.075)*G(z+.09,.085)*.40+np.exp(-((x/.055)**2+((z-ct[2])/.06)**2))*.32)*front); put((.34,.25,.20),sm(-.20,-.42,z)*.45)
        put((.17,.105,.095),sm(1.45,.70,np.sqrt((sx/.092)**2+((z-ez-.004)/.052)**2)+.06*n2)*.55*front,.4); put((.40,.13,.115),sm(.007,-.004,lp)*front*.85,.24); put((.10,.02,.02),G(z-zl,.006)*sm(.004,-.002,lp)*front*.85)
        put((.016,.011,.010),np.clip(bw*1.4,0,1)*.98,.6); h=h+.10*bw
        put((.05,.045,.045),fade()*(.30+.55*dots),.55); put((.010,.010,.013),sm(-.0015,.0015,z-HL(y)),.5); crack=crack*0
    if k=='lux':   # живая кожа: загар, румянец, поры, блик на лбу и носу
        put((.52,.285,.175),np.ones(sh),.40); put((.40,.19,.11),sm(-.2,.8,n1)*.35); put((.62,.23,.155),(G(ax-.20,.085)*G(z+.09,.10)*.55+np.exp(-((x/.06)**2+((z-ct[2])/.07)**2))*.55+G(ax-.36,.04)*.45)*front); put((.60,.36,.23),G(x,.13)*G(z-.24,.10)*.5*front,.32); put((.34,.165,.105),sm(-.20,-.40,z)*.30*front); put((.33,.17,.115),G(np.hypot(sx/1.5,z-ez+.055),.035)*.45*front)
        put((.30,.15,.10),sm(.55,.9,n3)*.25); put((.40,.095,.085),sm(.008,-.004,lp)*front*.85,.26); put((.10,.02,.02),G(z-zl,.006)*sm(.004,-.002,lp)*front*.9); put((.022,.013,.010),np.clip(bw*1.4,0,1)*.97,.6); h=h+.10*bw
        put((.07,.040,.034),fade()*(.28+.55*dots),.55); hz=sm(-.0015,.0015,z-HL(y)); put((.030,.018,.016),hz*.94,.55); h=h+.10*n3+.05*N(60,81,2)
        put((.17,.035,.028),G(z-zl,.012)*sm(.004,-.004,lp)*front*.7,.20)
    if k=='devil':   # красный лак: глазниц нет, веки того же цвета, брови рельефом, губы ярче, в щелях чернота
        put((.46,.017,.008),np.ones(sh),.15); put((.60,.040,.014),sm(-.1,.9,n1)*.30); put((.30,.009,.006),sm(.1,.9,n2)*.22,.20); put((.62,.055,.022),(G(x,.10)*G(z-.20,.09)*.5+G(ax-.19,.07)*G(z+.10,.06)*.45)*front)
        put((.20,.006,.004),sm(1.25,.55,np.sqrt((sx/.092)**2+((z-ez-.004)/.044)**2)+.06*n2)*.42*front); put((.13,.005,.004),np.clip(bw*1.3,0,1)*.62,.28); h=h+.22*bw
        put((.56,.030,.022),sm(.006,-.004,lp)*front*.9,.10); put((.05,.003,.003),G(z-zl,.005)*sm(.004,-.002,lp)*front*.9); put((.26,.008,.006),G(z-zl+.085,.014)*G(x,.05)*.5*front)
        sm_=np.min([np.abs(g) for g in dseams(q)],0); put((.006,.002,.002),sm(.0085,.0050,sm_)*(y<.12),.6); put((.17,.006,.005),sm(.024,.007,sm_)*(.45+.35*n2)*(y<.12)*.6)
        lz=zlip(P,np.clip(x,-.122,.122))-.26*np.clip(ax-.122,0,1)-.55*np.clip(ax-.122,0,1)**2; put((.010,.002,.002),sm(.0085,.0035,np.abs(z-lz))*sm(.118,.130,ax)*(y<.05),.6); put((.17,.006,.005),sm(.026,.008,np.abs(z-lz))*sm(.112,.135,ax)*(.45+.35*n2)*(y<.05)*.6)
        put((.74,.30,.22),sm(.70,.92,N(46,61,2)+.25*n2)*sm(.030,.010,sm_)*.5*front,.4)   # лак сбит по краям
    if k=='robo':
        put((.62,.42,.20),np.ones(sh),.22,1.); put((.72,.70,.66),sm(.205,.215,z+.02*np.cos(ax*10)),.16,1.); put((.10,.05,.02),sm(.0,.8,n1+.3*n2)*.75,.55,.3); put((.10,.28,.22),sm(.35,.8,N(3.5,41))*.5,.6,.0); put((.86,.58,.20),sm(.030,.022,np.abs(eye-.016)*2)*front,.12,1.); put((.16,.05,.025),sm(.006,-.004,lp)*front,.28,.8); h=h+.05*n3
    put((.030,.022,.018) if k!='robo' else (.03,.015,.008),np.clip(cav,0,1)*(.75 if k not in ('host','lux') else .5),.55); h=h+.05*n3*(k!='host')
    if k in ('host','lux','devil'):   # поры и мелкие следы кисти под лаком
        por=N(135,83,2); br=N(1,87,3,(9,9,150)); h=h+(.050 if k=='lux' else .030)*por+.030*br*(k!='lux'); r=r+(.05*por+.05*n3)*(1 if k!='devil' else .5)
    if k in ('clown','host','lux'):   # наколки на лице: 666, нота, звезда
        from PIL import Image; t=np.asarray(Image.open('tat/face2.png' if k=='clown' else 'tat/face.png').convert('RGBA'),F)[...,3]/255; xw=x+np.sign(x)*.80*np.clip(y+.150,0,.4)*sm(.18,.24,ax); w=map_coordinates(t,np.stack([(.5-z)*1000,(xw+.5)*1000]),order=1,mode='constant')*(y<.12); put((.012,.017,.026),w*(.97-.16*sm(.4,.9,n3))*(1. if k!="clown" else .60*(z>.128)),.5)
    return np.clip(c,0,1),np.clip(r,.05,1),np.clip(me,0,1),np.clip(h,0,1)
def snoise(p,f,seed=0,oct=4):
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng(seed); out=0; amp=1
    for o in range(oct): g=rng.random((40,40,40)).astype(F)*2-1; q=(p.reshape(3,-1)*f*2**o); i=np.floor(q); t=q-i; q=i+t*t*(3-2*t); out=out+amp*map_coordinates(g,q,order=1,mode='grid-wrap').reshape(p.shape[1:]); amp*=.5
    return out
def brow_m(b,n): return sm(.010,-.006,b+.006*n)
def roots(P,solid,H):   # корни бровей, щетины, ресниц: позиции и направления
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng(4); out={}
    def onsurf(xz):   # с передней стороны внутрь до поверхности
        y=np.full(len(xz),-.46); 
        for _ in range(26): g=np.stack([(xz[:,0]-LO[0])/H,(y-LO[1])/H,(xz[:,1]-LO[2])/H]); y+=np.clip(map_coordinates(solid,g,order=1,mode='nearest'),0,.05)*.9
        p=np.stack([xz[:,0],y,xz[:,1]],-1); n=np.stack([map_coordinates(solid,((p+e*.012-np.array(LO))/H).T,order=1)-map_coordinates(solid,((p-e*.012-np.array(LO))/H).T,order=1) for e in np.eye(3)],-1); return p,n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None]
    B=[];Dd=[]
    for i,q in ((0,-1),(1,1)):
        a=P[BR[i]][:,[0,2]]; b=P[BRB[i]][:,[0,2]]; po=np.concatenate([a,b[::-1]]); lo_,hi_=po.min(0)-.012,po.max(0)+.012; r=lo_+rng.random((5000,2))*(hi_-lo_); r=r[pdist(r[:,0],r[:,1],po)<.006*rng.random(5000)]; B.append(r[:900]); t=(np.abs(r[:900,0])-.03)/.22; Dd.append(np.stack([q*(.55+.6*t),0*t,.75-1.5*t],-1))
    p,n=onsurf(np.concatenate(B)); out['brow_p'],out['brow_n'],out['brow_d']=p,n,np.concatenate(Dd)
    r=np.stack([rng.uniform(-.21,.21,9000),rng.uniform(-.47,-.18,9000)],-1); zl=zlip(P,r[:,0]); w=np.where(r[:,1]>zl,np.exp(-((r[:,1]-zl-.055)/.018)**2)*.55*(np.abs(r[:,0])<.17),np.clip((-.335-r[:,1]-.25*np.maximum(0,np.abs(r[:,0])-.06)*0)/.07,0,1)); lo=np.concatenate([P[LIPS_UP],P[LIPS_LO][::-1][1:-1]])[:,[0,2]]; k=(rng.random(9000)<w)&(pdist(r[:,0],r[:,1],lo)>.008); p,n=onsurf(r[k]); out['stub_p'],out['stub_n']=p,n
    L=[];Q=[]
    for E,q in ((EYE_R,-1),(EYE_L,1)):
        e=P[E][:,[0,2]].copy(); m=e[:,1].mean(); e[:,1]=m+(e[:,1]-m)*EO; o=e[e[:,1]>=m-.004]; o=o[np.argsort(o[:,0])]; xx=np.linspace(o[0,0],o[-1,0],90); L.append(np.stack([xx,np.interp(xx,o[:,0],o[:,1])],-1)); Q.append(np.stack([(xx-e[:,0].mean())*6,-1+0*xx,.55+0*xx],-1))
    p,n=onsurf(np.concatenate(L)+[0,.003]); out['lash_p'],out['lash_n'],out['lash_d']=p,n,np.concatenate(Q); return {'max_'+k:v.astype(F) for k,v in out.items()}
def geo(k,hq):
    P,s,o,H=build(k,.0044 if hq else .0050); q=texpos(s,H,2304,1664); np.savez(f'/tmp/geo_{k}.npz',P=P,s=s,q=q,H=H); Q={}
    for n,v in o.items(): Q[n]=(v*20000).round().astype(np.int16) if n.endswith('_v') else (v*65535).clip(0,65535).round().astype(np.uint16) if n.endswith('_uv') else v
    if k=='clown': Q.update(roots(P,s,H))
    np.savez_compressed(f'head_{k}.npz',**Q)
def tex(k):
    from PIL import Image; g=np.load(f'/tmp/geo_{k}.npz'); c,r,m,h=paint(k,g['q'],g['P'],g['s'],float(g['H'])); srgb=lambda v:np.where(v<.0031308,v*12.92,1.055*np.power(np.maximum(v,1e-6),1/2.4)-.055)
    im=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8).transpose(1,2,0)[::-1]); im(srgb(c)).save(f'tex_{k}_c.jpg',quality=93); im(np.stack([r,m,h])).save(f'tex_{k}_r.jpg',quality=93)
if __name__=='__main__':
    import sys; k,w=sys.argv[1:3]
    if 'g' in w: geo(k,'h' in w)
    if 't' in w: tex(k)
