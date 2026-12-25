# Шапито: манеж с барьером, ярусы со зрителями, купол, мачты, гирлянды, форганг. Всё неподвижное сшито в две сетки, тёплый свет гирлянд запечён в цвет вершин.
from kit import *
RR,R1,R2,WALL,TOP=11.0,13.2,23.4,24.8,16.5; ROWS=9; DZ,DR=.44,1.13; GA=.20   # радиус манежа, первый ряд, стена, высота купола, полуширина прохода
class Mx:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.n=0
    def add(s,v,f,c,ro=.7,me=0.):
        v=np.asarray(v,np.float32).reshape(-1,3); f=np.asarray(f,np.int32).reshape(-1,4); c=np.asarray(c,np.float32); c=np.broadcast_to(c,(len(v),3)); s.V.append(v); s.F.append(f+s.n); s.C.append(np.concatenate([c,np.full((len(v),1),ro,np.float32),np.full((len(v),1),me,np.float32)],1)); s.n+=len(v)
    def rev(s,prof,col,seg=192,a0=0.,a1=2*PI,ro=.7,me=0.,cf=None,at=(0,0,0),flat=True):   # тело вращения; грани не делят вершины, чтобы полосы были резкими
        P=np.array(prof,np.float32); a=np.linspace(a0,a1,seg+1); 
        for i in range(len(P)-1):
            (r0,z0),(r1,z1)=P[i],P[i+1]; A,B=a[:-1],a[1:]; Q=lambda r,z,t: np.stack([r*np.sin(t),r*np.cos(t),0*t+z],-1); v=np.stack([Q(r0,z0,A),Q(r0,z0,B),Q(r1,z1,B),Q(r1,z1,A)],1).reshape(-1,3)+np.array(at); c=np.tile(np.array(col,np.float32),(len(v),1)) if cf is None else np.repeat(cf((A+B)/2,i),4,0); s.add(v,np.arange(len(v)).reshape(-1,4),c,ro,me)
    def boxes(s,c,d,yaw,col,ro=.6,me=0.):   # много брусков сразу: центры, размеры, повороты
        c=np.asarray(c,float).reshape(-1,3); n=len(c); d=np.broadcast_to(np.asarray(d,float),(n,3)); yaw=np.broadcast_to(np.asarray(yaw,float),(n,)); col=np.broadcast_to(np.asarray(col,float),(n,3)); K=np.array([(x,y,z) for z in (-.5,.5) for y in (-.5,.5) for x in (-.5,.5)]); F=np.array([(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
        p=K[None]*d[:,None]; x=p[...,0]*np.cos(yaw)[:,None]-p[...,1]*np.sin(yaw)[:,None]; y=p[...,0]*np.sin(yaw)[:,None]+p[...,1]*np.cos(yaw)[:,None]; v=np.stack([x,y,p[...,2]],-1)+c[:,None]; v=v[:,F].reshape(-1,3); s.add(v,np.arange(len(v)).reshape(-1,4),np.repeat(col,24,0),ro,me)
    def cyl(s,a,b,r0,r1,col,seg=10,ro=.5,me=0.,cf=None):
        a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; n=np.cross(d,[.31,.17,.93]); n/=np.linalg.norm(n); m=np.cross(d,n); t=np.arange(seg)/seg*2*PI; R=np.cos(t)[:,None]*n+np.sin(t)[:,None]*m; v=np.concatenate([a+R*r0,b+R*r1]); i=np.arange(seg); j=(i+1)%seg; s.add(v,np.stack([i,j,j+seg,i+seg],-1),col,ro,me)
    def tube(s,P,r,col,seg=5,ro=.6,me=0.):
        P=np.array(P,float); K=len(P); T=np.gradient(P,axis=0); T/=np.maximum(1e-9,np.linalg.norm(T,axis=1,keepdims=True)); n=np.cross(T,[.31,.17,.93]); n/=np.linalg.norm(n,axis=1,keepdims=True); m=np.cross(T,n); t=np.arange(seg)/seg*2*PI; v=(P[:,None]+r*(np.cos(t)[None,:,None]*n[:,None]+np.sin(t)[None,:,None]*m[:,None])).reshape(-1,3); i,q=np.meshgrid(np.arange(K-1),np.arange(seg),indexing='ij'); w=(q+1)%seg; s.add(v,np.stack([i*seg+q,i*seg+w,(i+1)*seg+w,(i+1)*seg+q],-1),col,ro,me)
    def inst(s,v,f,M,col,ro=.8,me=0.):   # копии формы: M [n,3,4], цвет [n,len(v),3]
        n=len(M); V=np.einsum('nij,kj->nki',M[:,:,:3],v)+M[:,None,:,3]; F=(np.asarray(f)[None]+np.arange(n)[:,None,None]*len(v)).reshape(-1,4); s.add(V.reshape(-1,3),F,np.asarray(col).reshape(-1,3),ro,me)
    def get(s): return np.concatenate(s.V),np.concatenate(s.F),np.concatenate(s.C)
def ball(u=8,v=5):
    a=np.linspace(0,PI,v+1); t=np.arange(u)/u*2*PI; V=np.array([[math.sin(x)*math.cos(y),math.sin(x)*math.sin(y),math.cos(x)] for x in a for y in t]); i,q=np.meshgrid(np.arange(v),np.arange(u),indexing='ij'); w=(q+1)%u; return V,np.stack([i*u+q,(i+1)*u+q,(i+1)*u+w,i*u+w],-1).reshape(-1,4)
def roof(r,th):   # высота полога: от мачт к стене с прогибом, между канатами провисает
    x=np.clip(r/WALL,0,1); z=6.6+(TOP-6.6)*(1-x)**1.25; return z-.45*np.sin(12*th)**2*np.sin(PI*np.clip(x,0,1))**.7
def normals(v,f):
    n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); o=np.zeros_like(v)
    for k in range(4): np.add.at(o,f[:,k],n)
    return o/np.maximum(1e-9,np.linalg.norm(o,axis=1,keepdims=True))
POLES=[(12.35*math.sin(a),12.35*math.cos(a)) for a in (.62,2.45,-2.45,-.62)]
def strings():   # гирлянды: список ломаных с лампами
    S=[]; cat=lambda a,b,sg,n:(lambda t:np.array(a)*(1-t)+np.array(b)*t-np.array([0,0,1])*sg*4*t*(1-t))(np.linspace(0,1,n)[:,None])
    P=[np.array([x,y,9.6]) for x,y in POLES]; 
    for i in range(4): a,b=P[i],P[(i+1)%4]; S.append(cat(a,b,2.1,int(np.linalg.norm(a-b)/.62)))
    for k in range(20):
        a=(k+.5)/20*2*PI; w=np.array([23.9*math.sin(a),23.9*math.cos(a),6.3]); p=min(P,key=lambda q:np.linalg.norm(q-w)); S.append(cat(p,w,1.5,int(np.linalg.norm(p-w)/.70)))
    a=np.linspace(0,2*PI,161)[:-1]; S.append(np.stack([24.1*np.sin(a),24.1*np.cos(a),5.75+.16*np.cos(20*a)],-1))   # пояс по стене: он и даёт огни за плечами кукол
    for x,y in POLES: q=math.hypot(x,y); z=np.arange(1.0,9.6,.42); S.append(np.stack([0*z+x*(1-.24/q),0*z+y*(1-.24/q),z],-1))
    return S
def people(near=False):
    """низ у сиденья, лицом к +y. Профили: (высота, полуширина, полуглубина, сдвиг)"""
    rg=np.random.default_rng(5); out=[]
    B=[(-.10,.25,.22,.06),(.10,.24,.18,0),(.32,.25,.17,.0),(.50,.29,.17,-.01),(.60,.30,.16,-.02),(.68,.22,.14,-.02),(.73,.105,.10,-.01),(.80,.082,.085,.01),(.85,.095,.11,.02),(.93,.118,.140,.02),(1.02,.122,.145,.01),(1.10,.105,.125,.0),(1.15,.06,.07,-.01),(1.165,.0,.0,-.01)]
    H=[B,[*B[:-3],(1.08,.140,.165,-.02),(1.18,.125,.15,-.03),(1.24,.07,.08,-.03),(1.255,0,0,-.03)],   # пышные волосы
       [*B[:-4],(1.02,.13,.15,.01),(1.035,.20,.24,.02),(1.05,.20,.24,.02),(1.06,.115,.13,0),(1.17,.105,.12,0),(1.18,0,0,0)],   # шляпа
       [*B[:-2],(1.14,.075,.09,-.03),(1.20,.07,.07,-.05),(1.27,.055,.055,-.05),(1.295,0,0,-.05)],   # пучок
       [*[(z,a,b,c) if not .7<z<1.0 else (z,a*1.45,b*1.25,c-.03) for z,a,b,c in B]]]   # длинные волосы
    seg=12 if near else 8
    for h in H:
        P=np.array(h); 
        if near: z=np.interp(np.linspace(0,len(P)-1,34),np.arange(len(P)),P[:,0]); P=np.stack([np.interp(np.linspace(0,len(P)-1,34),np.arange(len(P)),P[:,k]) for k in range(4)],1); from scipy.ndimage import gaussian_filter1d as gf; P[1:-1,1:]=gf(P[:,1:],1.0,axis=0)[1:-1]
        t=np.arange(seg)/seg*2*PI; V=np.stack([np.outer(P[:,1],np.sin(t)),np.outer(P[:,2],np.cos(t))+P[:,3:4],np.repeat(P[:,:1],seg,1)],-1).reshape(-1,3); K=len(P); i,q=np.meshgrid(np.arange(K-1),np.arange(seg),indexing='ij'); w=(q+1)%seg; F=np.stack([i*seg+q,(i)*seg+w,(i+1)*seg+w,(i+1)*seg+q],-1).reshape(-1,4)
        for sx in (-1,1):   # руки на коленях
            a=np.array([sx*.27,0,.56]); b=np.array([sx*.32,.10,.26]); c=np.array([sx*.13,.30,.16]); n0=len(V); m=6; tt=np.arange(m)/m*2*PI
            R=np.concatenate([p+np.stack([.052*k*np.cos(tt),.052*k*np.sin(tt)*.8,.052*k*np.sin(tt)*.6],-1) for p,k in ((a,1.1),(b,1.),(c,.8))]); V=np.concatenate([V,R]); F=np.concatenate([F,np.array([(n0+i*m+q,n0+i*m+(q+1)%m,n0+(i+1)*m+(q+1)%m,n0+(i+1)*m+q) for i in range(2) for q in range(m)])])
        out.append((V.astype(np.float32),F))
    return out
def masks():   # белые театральные маски зрителей: улыбка и грусть
    out=[]; Y=lambda x,z:.176-3.2*x*x-1.1*(z-.965)**2
    for sad in (0,1):
        X=Mx(); W_=np.array((.80,.77,.70)); n=11; vv=np.linspace(-1,1,n); u,v=np.meshgrid(vv,vv); r=np.sqrt(np.maximum(1-.5*v*v,0)); q=np.sqrt(np.maximum(1-.5*u*u,0)); x=.118*u*r*(1-.16*np.clip(-v,0,1)); z=.965+.168*v*q; y=Y(x,z)+.030*np.exp(-(x/.022)**2-((z-.950)/.045)**2); V=np.stack([x,y,z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij'); k=i*n+j; c=np.tile(W_,(n*n,1)); ck=np.exp(-((np.abs(V[:,0])-.066)/.024)**2-((V[:,2]-.925)/.026)**2)[:,None]; c=c*(1-ck*.8)+np.array((.60,.03,.03))*ck*.8; X.add(V,np.stack([k,k+n,k+n+1,k+1],-1).reshape(-1,4),c)
        def blob(cx,cz,a,b,rot,col,o=.004):
            t=np.arange(12)/12*2*PI; p=a*np.cos(t); q=b*np.sin(t); xx=cx+p*math.cos(rot)-q*math.sin(rot); zz=cz+p*math.sin(rot)+q*math.cos(rot); X.add(np.stack([xx,Y(xx,zz)+o+.030*np.exp(-(xx/.022)**2-((zz-.950)/.045)**2),zz],-1),[(0,1,2,11),(11,2,3,10),(10,3,4,9),(9,4,5,8),(8,5,6,7)][:5],col)
        for s_ in (-1,1): blob(s_*.047,.992,.026,.018 if not sad else .015,s_*(-.12 if not sad else .35),(.006,.004,.005)); blob(s_*.047,1.034,.030,.0045,s_*(-.25 if not sad else .5),(.03,.015,.012))
        t=np.linspace(-1,1,9); mx=.056*t; mz=.876+(.030*t*t if not sad else .018-.030*t*t); th=.0145*(1-t*t*.85); P=np.concatenate([np.stack([mx,Y(mx,mz)+.005,mz-th],-1),np.stack([mx,Y(mx,mz)+.005,mz+th],-1)]); X.add(P,[(i,i+9,i+10,i+1) for i in range(8)],(.05,.004,.006)); out.append(X.get())
    return out
def seat(i,a,dz=0): r=R1+.55+DR*i; return np.array([r*math.sin(a),r*math.cos(a),.42+DZ*i+dz])
EMPTY=(2,PI+.105)   # пустое кресло: третий ряд, чуть левее середины
def crowd():
    rg=np.random.default_rng(11); lo,hi=people(),people(True); X=Mx(); ph=[Mx() for _ in range(3)]; q=[Mx() for _ in range(3)]; mk=[Mx() for _ in range(3)]; MK=masks(); ML={}
    cloth=np.array([(.20,.03,.04),(.05,.08,.16),(.16,.14,.12),(.05,.14,.12),(.24,.17,.07),(.10,.05,.13),(.30,.28,.25),(.05,.05,.06),(.24,.07,.05)]); skin=np.array([(.42,.24,.16),(.36,.20,.13),(.46,.28,.19),(.20,.11,.07)]); hair_=np.array([(.02,.015,.012),(.07,.035,.015),(.18,.10,.04),(.012,.012,.014),(.16,.05,.02)])
    B={}
    for i in range(ROWS):
        r=R1+.55+DR*i; n=int(2*PI*r/.74)
        for k in range(n):
            a=(k+.5*(i%2))/n*2*PI+rg.normal(0,.05)/r; w=(a+PI)%(2*PI)-PI
            if abs(w)<GA*(R1/r)+.02 or rg.random()<.06: continue
            d=abs(((a-EMPTY[1]+PI)%(2*PI))-PI)*r
            if i==EMPTY[0] and d<.92: continue
            near=abs(abs(w)-PI)<.42 and i<8; kd=int(rg.integers(5)); s_=rg.uniform(.94,1.10); lean=rg.normal(0,.05); sw=int(rg.integers(3)); p=seat(i,a)+[0,0,rg.normal(0,.02)]; yaw=a+PI+rg.normal(0,.16)   # лицом к манежу
            c,s=math.cos(-yaw),math.sin(-yaw); Rz=np.array([[c,-s,0],[s,c,0],[0,0,1.]]); Rx=np.array([[1,0,lean],[0,1,rg.normal(.04,.05)],[0,0,1]]); M=np.concatenate([Rz@Rx*s_,p[:,None]],1)
            v,_=(hi if near else lo)[kd]; z=v[:,2]; col=np.tile(cloth[rg.integers(len(cloth))]*rg.uniform(.7,1.2),(len(v),1)); sk=skin[rg.integers(4)]; ha=hair_[rg.integers(5)] if kd!=2 else cloth[rg.integers(len(cloth))]*.8; m=z>.74; col[m]=sk; m=(z>.74)&((v[:,1]<.03)|(z>1.055)); col[m]=ha; m=(z<.24)&(v[:,1]>.2); col[m]=sk; B.setdefault((sw,near,kd),[]).append((M,col)); (near or (abs(abs(w)-PI)<.9 and i<6)) and ML.setdefault((sw,int(rg.random()<.35)),[]).append(M)
            if rg.random()<.10 and not (abs(abs(w)-PI)<.10 and i<4):   # телефон в поднятой руке
                h=p+Rz@np.array([.20,.30,1.02+rg.uniform(0,.25)])*s_; ph[sw].boxes(h-Rz@[0,.011,0],(.105,.003,.20),-yaw,(1,1,1)); ph[sw].boxes(h+Rz@[.034,.012,.078],(.024,.004,.024),-yaw,(1,1,1)); q[sw].boxes(h,(.122,.018,.218),-yaw,(.01,.01,.012),.3); q[sw].cyl(p+Rz@np.array([.29,.02,.55]),h+[0,0,-.12],.05,.035,sk,6)
    for (sw,near,kd),L_ in B.items(): v,f=(hi if near else lo)[kd]; q[sw].inst(v,f,np.array([m for m,_ in L_]),np.array([c for _,c in L_]))
    for (sw,sd),L_ in ML.items(): v,f,c=MK[sd]; mk[sw].inst(v,f,np.array(L_),np.tile(c[None,:,:3],(len(L_),1,1)),ro=.35)
    return q,ph,mk
def build():
    """возвращает сетки в системе манежа: z=0 пол, +y к форгангу"""
    A=Mx(); rg=np.random.default_rng(3); red=np.array((.30,.012,.016)); cream=np.array((.55,.46,.32)); gold=(.50,.29,.06); wood=np.array((.13,.055,.025)); dark=(.03,.018,.016); blue=(.03,.07,.20)
    # пол: опилки, круги, звезда
    nr,na=46,160; r=np.concatenate([np.linspace(0,RR,34),np.linspace(RR+.2,R1+.2,12)]); a=np.linspace(0,2*PI,na,endpoint=False); X=r[:,None]*np.sin(a); Y=r[:,None]*np.cos(a); v=np.stack([X,Y,0*X],-1).reshape(-1,3); i,q=np.meshgrid(np.arange(nr-1),np.arange(na),indexing='ij'); w=(q+1)%na; n1=np.sin(v[:,0]*1.9+np.sin(v[:,1]*1.3)*2)*np.sin(v[:,1]*2.3+v[:,0]*.7)*.5+rg.normal(0,.35,len(v)); c=np.array([(.34,.185,.085)])*(1+.30*n1[:,None]); R_=np.hypot(v[:,0],v[:,1]); c=np.where((R_>RR+.1)[:,None],np.array([[.055,.022,.018]]),c); A.add(v,np.stack([i*na+q,i*na+w,(i+1)*na+w,(i+1)*na+q],-1),np.clip(c,0,1),.9)
    for r0,r1,cc in ((9.7,10.35,red),(9.35,9.55,cream)): A.rev([(r0,.012),(r1,.012)],cc,160,ro=.8)
    st=[(5.9 if k%2==0 else 2.5) for k in range(10)]; pt=np.array([(st[k]*math.sin(k*PI/5),st[k]*math.cos(k*PI/5),.012) for k in range(10)]); 
    for k in range(10): A.add([(0,0,.012),(0,0,.012),pt[k],pt[(k+1)%10]],[(0,2,3,1)],red*(1. if k%2 else .72),.8)
    for k in range(10):
        p,q_=pt[k],pt[(k+1)%10]; d=q_-p; n=np.array([d[1],-d[0],0]); n/=np.linalg.norm(n); n=n*np.sign(n@(p+q_)); A.add([p+[0,0,.004],q_+[0,0,.004],q_+n*.16+[0,0,.004],p+n*.16+[0,0,.004]],[(0,1,2,3)],cream,.8)
    # барьер: мягкий бархатный верх, расписные панели, проход к форгангу
    g=GA*1.0; N=96; ang=np.linspace(g,2*PI-g,N+1); pan=lambda t,i: np.where(((t*N/(2*PI)/3).astype(int)%2==0)[:,None],red,cream)
    A.rev([(RR,0),(RR,.10)],gold,N,g,2*PI-g,.4,.6); A.rev([(RR,.10),(RR,.60)],red,N,g,2*PI-g,.45,cf=pan); A.rev([(RR,.60),(RR-.04,.63),(RR-.04,.68),(RR,.70)],gold,N,g,2*PI-g,.35,.7)
    A.rev([(RR-.02,.70),(RR-.05,.78),(RR+.05,.90),(RR+.30,.95),(RR+.55,.90),(RR+.62,.78),(RR+.60,.0)],red*1.1,N,g,2*PI-g,.6)
    for t in np.linspace(g,2*PI-g,N//3+1): A.boxes((( RR-.03)*math.sin(t),(RR-.03)*math.cos(t),.36),(.10,.06,.62),-t,gold,.35,.7)
    for t in np.linspace(g,2*PI-g,N//3+1)[:-1]+(2*PI-2*g)/(N//3)/2:   # звезда на каждой панели
        c0=np.array([(RR-.012)*math.sin(t),(RR-.012)*math.cos(t),.35]); ux=np.array([math.cos(t),-math.sin(t),0]); s5=np.array([c0+ux*(.19 if k%2==0 else .08)*math.sin(k*PI/5)+np.array([0,0,(.19 if k%2==0 else .08)*math.cos(k*PI/5)]) for k in range(10)]); [A.add([c0,c0,s5[k],s5[(k+1)%10]],[(0,2,3,1)],gold,.35,.5) for k in range(10)]
    # ярусы
    b=GA*R1/(R1+2); prof=[(R1,0),(R1,.36)]
    for i in range(ROWS): z=.36+DZ*i; r=R1+DR*i; prof+=[(r+DR,z),(r+DR,z+DZ)]
    cf=lambda t,i: np.where((np.full(len(t),i)%2==0)[:,None],wood*.62*(1+.25*np.sin(t*97))[:,None],wood*(1+.35*np.sin(t*61)*np.sin(t*37))[:,None]); A.rev(prof[:-1],wood,180,b,2*PI-b,.6,cf=cf)
    for i in range(ROWS): z=.36+DZ*i; r=R1+DR*i+.30; A.rev([(r,z+.24),(r,z+.30),(r+.46,z+.30),(r+.46,z+.24)],red*.8,150,b,2*PI-b,.55); A.rev([(R1+DR*i-.008,z-.05),(R1+DR*i-.008,z)],gold,150,b,2*PI-b,.4,.6)
    for s in (-1,1):   # боковины прохода: бархат
        P=[]; 
        for i in range(ROWS): 
            for r_,z_ in ((R1+DR*i,.36+DZ*i+.95),): t=s*b; p=lambda r,z:(r*math.sin(t),r*math.cos(t),z); A.add([p(r_,0),p(r_+DR,0),p(r_+DR,z_),p(r_,z_)],[(0,1,2,3)],red*.55,.8); A.cyl(p(r_,z_),p(r_+DR,z_+(DZ if i<ROWS-1 else 0)),.05,.05,gold,8,.3,.8)
    # стена и купол: 48 полос
    ns=192; stripe=lambda t,i: np.where(((t/(2*PI)*48).astype(int)%2==0)[:,None],red*1.15,cream*.85); A.rev([(R2+.2,.36+DZ*(ROWS-1)),(WALL,3.9),(WALL,6.6)],red,ns,cf=stripe,ro=.85)
    rr=np.array([1.3,2.2,3.4,5,6.8,8.8,11,13.4,16,18.6,21,23,WALL]); a=np.linspace(0,2*PI,ns+1); 
    for i in range(len(rr)-1):
        Q=lambda r,t:np.stack([r*np.sin(t),r*np.cos(t),roof(r,t)],-1); v=np.stack([Q(rr[i],a[:-1]),Q(rr[i+1],a[:-1]),Q(rr[i+1],a[1:]),Q(rr[i],a[1:])],1).reshape(-1,3); A.add(v,np.arange(len(v)).reshape(-1,4),np.repeat(stripe((a[:-1]+a[1:])/2,0),4,0),.85)
    sc=np.linspace(0,2*PI,48*6+1); u=(sc/(2*PI)*48)%1; low=6.6-.35-.42*np.sin(PI*np.clip(u,0,1)); top=0*sc+6.72; rv=WALL-.25; f=lambda z:np.stack([rv*np.sin(sc),rv*np.cos(sc),z],-1); v=np.stack([f(top)[:-1],f(low)[:-1],f(low)[1:],f(top)[1:]],1).reshape(-1,3); A.add(v,np.arange(len(v)).reshape(-1,4),np.repeat(stripe((sc[:-1]+sc[1:])/2,0)[:, ::1]*1.1,4,0),.8); A.tube(np.concatenate([f(low)]),.035,gold,5,.4,.5)
    for k in range(24): t=k/24*2*PI; r=np.linspace(1.3,WALL,16); A.tube(np.stack([r*np.sin(t),r*np.cos(t),roof(r,t)-.03],-1),.045,(.10,.07,.04),5)
    # кольцо под куполом: фермы с прожекторами
    for r_,z_ in ((3.6,12.2),(3.6,12.9)): t=np.linspace(0,2*PI,49); A.tube(np.stack([r_*np.sin(t),r_*np.cos(t),0*t+z_],-1),.055,(.10,.10,.11),6,.4,.8)
    for k in range(24): t=k/24*2*PI; t2=(k+.5)/24*2*PI; p=lambda t,z:(3.6*math.sin(t),3.6*math.cos(t),z); A.cyl(p(t,12.2),p(t2,12.9),.03,.03,(.10,.10,.11),5,.4,.8); A.cyl(p(t2,12.9),p(t+2*PI/24,12.2),.03,.03,(.10,.10,.11),5,.4,.8)
    lens=Mx()
    for k in range(12): t=(k+.5)/12*2*PI; p=np.array([3.6*math.sin(t),3.6*math.cos(t),12.05]); d=np.array([-math.sin(t)*.25,-math.cos(t)*.25,-1]); d/=np.linalg.norm(d); A.cyl(p,p+d*.55,.14,.20,(.02,.02,.024),12,.4,.4); lens.cyl(p+d*.50,p+d*.555,.0,.18,(1,1,1),12)
    for k in range(6): t=k/6*2*PI; A.cyl((3.6*math.sin(t),3.6*math.cos(t),12.9),(1.6*math.sin(t),1.6*math.cos(t),roof(1.6,t)),.02,.02,(.05,.05,.05),4)
    # мачты со спиралью
    for x,y in POLES:
        zt=float(roof(math.hypot(x,y),math.atan2(x,y))); K=40; z=np.linspace(0,zt,K+1); t0=np.arange(20)/20*2*PI; v=np.stack([np.stack([x+.17*np.cos(t0-q*1.9),y+.17*np.sin(t0-q*1.9),0*t0+q],-1) for q in z]); i,q=np.meshgrid(np.arange(K),np.arange(20),indexing='ij'); w=(q+1)%20; F=np.stack([v[i,q],v[i,w],v[i+1,w],v[i+1,q]],-2).reshape(-1,3); s_=(q%10<5).reshape(-1); A.add(F,np.arange(len(F)).reshape(-1,4),np.repeat(np.where(s_[:,None],red,cream),4,0),.4); A.rev([(.36,0),(.36,.12),(.26,.20),(.24,.42),(.19,.48)],gold,20,at=(x,y,0),ro=.35,me=.7); A.rev([(.17,9.5),(.30,9.6),(.30,9.75),(.17,9.85)],gold,20,at=(x,y,0),ro=.35,me=.7)
    # форганг: арка, над ней балкон оркестра
    y0=12.4; W=2.45; H=4.3; 
    for s in (-1,1): A.boxes([(s*(W+.35),y0,H/2)],(.70,.8,H),0,red*.9,.5); A.boxes([(s*(W+.35),y0-.42,z) for z in (.15,H-.15)],(.82,.10,.22),0,gold,.35,.7); A.boxes([(s*(W+.35),y0-.415,H/2)],(.42,.05,H-.9),0,cream,.45); A.cyl((s*(W+.35),y0-.46,.7),(s*(W+.35),y0-.46,H-.7),.07,.07,gold,10,.3,.8)
    t=np.linspace(0,PI,25)
    for k in range(24):   # арка
        o=lambda r,u,y:(r*math.cos(u),y,H+r*.62*math.sin(u)); A.add([o(W,t[k],y0-.4),o(W+.7,t[k],y0-.4),o(W+.7,t[k+1],y0-.4),o(W,t[k+1],y0-.4)],[(0,1,2,3)],(red if k%2 else cream),.5); A.add([o(W,t[k],y0-.4),o(W,t[k+1],y0-.4),o(W,t[k+1],y0+.4),o(W,t[k],y0+.4)],[(0,1,2,3)],red*.5,.6); A.add([o(W+.7,t[k],y0-.4),o(W+.7,t[k],y0+.4),o(W+.7,t[k+1],y0+.4),o(W+.7,t[k+1],y0-.4)],[(0,1,2,3)],gold,.4,.6)
    for r_ in (W,W+.7): A.tube([(r_*math.cos(u),y0-.42,H+r_*.62*math.sin(u)) for u in t],.06,gold,6,.3,.8)
    s5=np.array([((.62 if k%2==0 else .26)*math.sin(k*PI/5),y0-.55,H+2.35+(.62 if k%2==0 else .26)*math.cos(k*PI/5)) for k in range(10)]); [A.add([(0,y0-.66,H+2.35),(0,y0-.66,H+2.35),s5[k],s5[(k+1)%10]],[(0,2,3,1)],np.array(gold)*(1.1 if k%2 else .7),.3,.8) for k in range(10)]
    bk=red*.42; ar_=[(W*math.cos(u),H+W*.62*math.sin(u)) for u in t]; ar_=[(W,0)]+ar_+[(-W,0)]   # тёмный проход за занавесом
    for q0,q1 in zip(ar_,ar_[1:]): A.add([(q0[0],y0+.4,q0[1]),(q1[0],y0+.4,q1[1]),(q1[0],y0+9,q1[1]),(q0[0],y0+9,q0[1])],[(0,1,2,3)],bk,.9); A.add([(q0[0],y0+9,q0[1]),(q1[0],y0+9,q1[1]),(0,y0+9,2.),(0,y0+9,2.)],[(0,1,2,3)],bk*.03,.9)
    # гирлянды: провод, лампы, флажки
    bs,bf=ball(8,5); bu=[Mx() for _ in range(3)]; L=[]
    for j,P in enumerate(strings()): A.tube(P,.012,(.02,.02,.02),4); L.append(P)
    e=[((RR+.02)*math.sin(t),(RR+.02)*math.cos(t),.99) for t in np.linspace(g+.02,2*PI-g-.02,150)]; ar=[((W+.35)*math.cos(u),y0-.47,H+(W+.35)*.62*math.sin(u)) for u in np.linspace(0,PI,26)]+[(s*(W+.02),y0-.45,z) for s in (-1,1) for z in np.arange(.4,H,.36)]; s6=[tuple(np.array([0,y0-.70,H+2.35])*(1-.86)+np.array(q)*.86) if 0 else (q[0]*.98,y0-.60,H+2.35+(q[2]-H-2.35)*.98) for q in s5]
    for P,r in [(P,.075) for P in L]+[(np.array(e),.052),(np.array(ar),.062),(np.array(s6),.070)]:
        P=np.array(P)
        for k in range(3): p=P[k::3]; M=np.zeros((len(p),3,4)); M[:,0,0]=M[:,1,1]=r; M[:,2,2]=r*1.2; M[:,:,3]=p-[0,0,r if r>.07 else 0]; bu[k].inst(bs,bf,M,np.ones((len(p),len(bs),3)))
    k=0
    for P in L[:4]:   # флажки
        for i in range(0,len(P)-1): d=P[i+1]-P[i]; d=d/np.linalg.norm(d)*.20; p=(P[i]+P[i+1])/2; A.add([p-d,p+d,p-[0,0,.52],p-[0,0,.52]],[(0,1,2,3)],[red,cream,np.array(blue)*1.5,np.array(gold)][k%4],.8); k+=1
    # запечённый свет: лампы гирлянд, холодный контровой сверху, отсвет будки
    q,ph,mk=crowd(); out=[]
    src=[]; [src.extend([(p,c) for p in P[::max(1,len(P)//7)]]) for P,c in [(P,len(P)/7) for P in L]]; src+=[(np.array(p),6.) for p in e[::6]]; src+=[(np.array(p),3.) for p in ar[::6]]; SP=np.array([s for s,_ in src]); SW=np.array([w for _,w in src])*.115
    def lit(v,f,c,two=False):
        n=normals(v,f); E=np.zeros((len(v),3),np.float32)
        for lo in range(0,len(v),20000):
            V=v[lo:lo+20000]; Nn=n[lo:lo+20000]; d=SP[None]-V[:,None]; r2=(d**2).sum(-1); co=(d*Nn[:,None]).sum(-1)/np.sqrt(r2+1e-6); co=np.abs(co)*.8+.2 if two else np.clip(co*.75+.25,0,1); I=(co*SW/(r2+.55)).sum(1); w=I[:,None]*np.array([1.,.56,.26])
            up_=np.clip((V[:,2]-6.4)/9,0,1); w=w*(1-.80*up_[:,None]**.6); top=np.clip(Nn[:,2]*.6+.4,0,1)*(.035+.030*np.clip(V[:,2]/6,0,1))*(1-.75*up_); back=np.clip((Nn*np.array([0,0,.4])).sum(1)+(Nn[:,:2]*V[:,:2]).sum(1)/np.maximum(1,np.hypot(V[:,0],V[:,1]))*.9,0,1)*.16; w=w+top[:,None]*np.array([.25,.55,.9])+back[:,None]*np.array([.10,.55,.80])   # бирюзовая кромка на спинах
            fr=np.clip(-(Nn[:,:2]*V[:,:2]).sum(1)/np.maximum(1,np.hypot(V[:,0],V[:,1])),0,1)*np.clip(1-np.abs(np.hypot(V[:,0],V[:,1])-13)/12,0,1)*np.clip(1-V[:,2]/7,0,1)*.20; w=w+fr[:,None]*np.array([1.,.36,.16]); E[lo:lo+20000]=w
        return E*c[:,:3]
    v,f,c=A.get(); hz=v[:,2]>6.2; E=lit(v,f,c,False); E2=lit(v[hz],np.zeros((0,4),np.int32),c[hz],True) if 0 else None; out.append(('arena',v,f,c,E))
    for i,m in enumerate(q): v,f,c=m.get(); out.append((f'crowd{i}',v,f,c,lit(v,f,c)))
    for i,m in enumerate(mk): v,f,c=m.get(); out.append((f'maski{i}',v,f,c,lit(v,f,c)*2.1))
    return dict(solid=out,bulbs=[b.get() for b in bu],phones=[p.get() for p in ph],lens=lens.get())
_B=None
def built():
    global _B
    if _B is None:   # сетки считаются 9 секунд, поэтому лежат рядом готовыми, пока этот файл не менялся
        import hashlib,pickle,tempfile; h=hashlib.md5(open(__file__,'rb').read()).hexdigest()[:12]; f=os.path.join(tempfile.gettempdir(),f'arena_{h}.pkl')
        if os.path.exists(f): _B=pickle.load(open(f,'rb'))
        else: _B=build(); t=f+str(os.getpid()); pickle.dump(_B,open(t,'wb')); os.replace(t,f)
    return _B
def amat():
    n='shapito'
    if n in __import__('kit')._m: return __import__('kit')._m[n]
    m=mat(n,(1,1,1),.7,vc=True); nt=m.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='em'; nt.links.new(a.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=0; m.cycles.emission_sampling='NONE'; return m
def beamm():
    n='luchm'; K=__import__('kit')._m
    if n in K: return K[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; l=nt.links.new; o=N('ShaderNodeOutputMaterial'); ad=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.78,.50,1); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; M=lambda op,a,b:(lambda q:(q.__setattr__('operation',op),[l(v,q.inputs[i]) if hasattr(v,'links') else q.inputs[i].__setattr__('default_value',v) for i,v in enumerate((a,b))],q.outputs[0])[2])(N('ShaderNodeMath')); tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); l(tc.outputs['Object'],sp.inputs[0]); z=M('DIVIDE',sp.outputs[2],12.); fa=M('POWER',M('MAXIMUM',M('SUBTRACT',1.,lw.outputs['Facing']),0.),1.6); g=M('MULTIPLY',fa,M('ADD',M('POWER',z,2.2),.18)); v=N('ShaderNodeValue'); v.name='sila'; v.outputs[0].default_value=0; l(M('MULTIPLY',g,v.outputs[0]),e.inputs[1]); l(tr.outputs[0],ad.inputs[0]); l(e.outputs[0],ad.inputs[1]); l(ad.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.cycles.emission_sampling='NONE'; K[n]=m; return m
def poolm():   # пятно луча на опилках
    n='pyatno'; K=__import__('kit')._m
    if n in K: return K[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; l=nt.links.new; o=N('ShaderNodeOutputMaterial'); ad=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.60,.30,1); e.inputs[1].default_value=0; e.name='sila'; l(tr.outputs[0],ad.inputs[0]); l(e.outputs[0],ad.inputs[1]); l(ad.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.cycles.emission_sampling='NONE'; K[n]=m; return m
class Arena:
    def __init__(s,loc=(0,-2.2,-3.17)):
        B=built(); s.root=empty('shapito',None,loc); m=amat(); s.obj=[]; s.crowd=[]
        for n,v,f,c,E in B['solid']:
            o=npmesh(n,v,f,c,m,s.root,smooth=n!='arena'); me=o.data
            if 'em' not in me.attributes: a=me.attributes.new('em','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([E,np.ones((len(E),1))],1).astype(np.float32).ravel())
            o.visible_shadow=False; s.obj.append(o); n.startswith(('crowd','maski')) and s.crowd.append((int(n[-1]),o))
        s.bm=[]
        for i,(v,f,c) in enumerate(B['bulbs']): q=mat(f'gir{i}',(.30,.14,.04),.2,emit=(1,.42,.10),es=0); q.cycles.emission_sampling='NONE'; o=npmesh('gir',v,f,None,q,s.root); o.visible_shadow=False; s.bm.append(q); s.obj.append(o)
        q=mat('phones',(0,0,0),.4,emit=(.62,.80,1),es=0); q.cycles.emission_sampling='NONE'; s.ph=q   # телефоны качаются вместе со своей группой зрителей
        for i,(v,f,c) in enumerate(B['phones']): o=npmesh('phones%d'%i,v,f,None,q,s.root,smooth=False); o.visible_shadow=False; s.obj.append(o); s.crowd.append((i,o))
        q=mat('lensm',(.1,.1,.1),.3,emit=(1,.86,.66),es=0); q.cycles.emission_sampling='NONE'; v,f,c=B['lens']; o=npmesh('lens',v,f,None,q,s.root); o.visible_shadow=False; s.ln=q; s.obj.append(o)
        s.bmn=beamm(); s.beams=[]
        for (x,y),(tx,ty),r in (((-2.6,-2.5),(-6.2,-4.6),1.5),((2.6,-2.5),(6.0,-3.4),1.5),((0,3.6),(0,2.2),2.0)):
            a=Vector((x,y,11.6)); b_=Vector((tx,ty,.03)); d=a-b_; L=d.length; o=lathe('luch',[(r,0),(.16,L)],s.bmn,s.root,40); o.location=b_; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.visible_shadow=False; s.beams.append(o); pl=prim('cyl','luchp',poolm(),s.root,(tx,ty,.03),r=r*1.02,h=.004,u=40); pl.scale=(1,1.12,1); pl.visible_shadow=False
        s.cur=[]; vel=mat('forg',(.20,.004,.012),.75,sheen=.5,emit=(.20,.010,.012),es=0); s.vel=vel   # занавес форганга, две половины
        for q in (-1,1):
            U,V=np.meshgrid(np.linspace(0,1,70),np.linspace(0,1,14)); x=q*(2.62*(1-U)); y=.11*np.sin(U*11*2*PI+.8*np.sin(V*3)); z=5.75*V*(1-.0*U); v=np.stack([x-q*2.62,y,z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(13),np.arange(69),indexing='ij'); g=i*70+j; h=empty('fg',s.root,(q*2.62,12.45,.02)); o=npmesh('forg%d'%(q>0),v,np.stack([g,g+1,g+71,g+70],-1).reshape(-1,4),None,vel,h); o.visible_shadow=False; s.cur.append((h,q))
    def move(s,t,f=None):   # зал дышит: три группы зрителей качаются по-разному
        for i,o in s.crowd:
            o.location=(0,0,.020*math.sin(t*(1.3+.4*i)+i*2)); o.rotation_euler=(0,0,.0022*math.sin(t*(.9+.3*i)+i))
            if f is not None: KI(o,'location',f); KI(o,'rotation_euler',f)
