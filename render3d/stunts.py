# Крупный реквизит номеров: ноги клоуна, вышка, тостер, гильотина, гроб, кресло и скелет
from kit import *
from detail import Acc,grime,text
from sdf import grid,box as sbox,cap,su,ss,sph,ell,mesh as smesh,noise,sm
F32=np.float32
def stripes(ang,n,a,b): return np.where((np.floor(ang/(2*PI)*n)%2==0)[:,None],np.array(a,F32),np.array(b,F32))
def cloth(n,prof,p,m,ns,ca,cb,wob=.05,seg=96,sy=1.,ph=0.):   # штанина: полосы вдоль, складки
    a=np.linspace(0,2*PI,seg,endpoint=False); P=np.array(prof,float); z=np.interp(np.linspace(0,len(P)-1,26),np.arange(len(P)),P[:,1]); r=np.interp(np.linspace(0,len(P)-1,26),np.arange(len(P)),P[:,0]); R=r[None]*(1+wob*np.sin(a[:,None]*5+z[None]*9+ph)+wob*.6*np.sin(z[None]*31+a[:,None]*2+ph)); v=np.stack([np.sin(a)[:,None]*R,-np.cos(a)[:,None]*R*sy,np.tile(z,(seg,1))],-1).reshape(-1,3); K=26; i,q=np.meshgrid(np.arange(seg),np.arange(K-1),indexing='ij'); j=(i+1)%seg; f=np.stack([i*K+q,j*K+q,j*K+q+1,i*K+q+1],-1).reshape(-1,4)
    v=v[f].reshape(-1,3); c=np.repeat(stripes(np.repeat(a+PI/seg,K-1),ns,ca,cb),4,0); c=np.concatenate([c,np.full((len(c),1),.62),np.zeros((len(c),1))],1); f=np.arange(len(v)).reshape(-1,4); return weldn(n,v,f,c,m,p)
def weldn(n,v,f,c,m,p):   # полосы резкие, а поверхность гладкая: нормали общие по положению
    o=npmesh(n,v,f,c,m,p); me=o.data
    if not me.get('nr'):
        k=np.round(v*2e4).astype(np.int64); _,ix=np.unique(k,axis=0,return_inverse=True); ix=ix.ravel(); fn=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); N=np.zeros((ix.max()+1,3)); [np.add.at(N,ix[f[:,q]],fn) for q in range(4)]; N/=np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True)); me.normals_split_custom_set_from_vertices(N[ix].tolist()); me['nr']=1
    return o
class Legs:
    """ноги клоуна: полосатые штаны и огромные ботинки; бедро и колено гнутся"""
    H,K=.62,.60
    def __init__(s,p,red=(.34,.012,.016),cr=(.60,.54,.44),sc=(.36,.010,.014),tag=''):
        m=mat('pants',vc=True,sheen=.3,bump=.14,bscale=110); bl=(.045,.03,.20); s.hip=[]; s.knee=[]; s.ank=[]
        cloth('pelv',[(.340,-.98),(.375,-1.04),(.372,-1.16),(.335,-1.28),(.21,-1.38),(.0,-1.40)],p.body,m,18,red,cr,.02,sy=.82); lathe('belt',[(.352,-1.00),(.366,-1.00),(.372,-.965),(.360,-.93),(.345,-.93)],mat('beltm',(.012,.012,.016),.3,coat=.6),p.body,48).scale=(1.03,.86,1); prim('box','bkl',mat('brass'),p.body,(0,-.325,-.965),s=(.13,.03,.10),bevel=.012)
        for q in (-1,1):
            h=empty('hip',p.body,(q*.175,.01,-1.16)); cloth('thigh',[(.0,.10),(.13,.08),(.188,.0),(.195,-.15),(.182,-.40),(.176,-.60),(.12,-.70),(0,-.72)],h,m,10,red,cr,.045,ph=q); k=empty('kne',h,(0,0,-s.H)); cloth('shin',[(.0,.08),(.12,.06),(.175,.0),(.176,-.16),(.186,-.36),(.215,-.50),(.225,-.52),(.19,-.52),(.10,-.44)],k,m,10,red,cr,.045,ph=q*2)
            [prim('box','ptch',mat('patch',bl and (.05,.03,.25),.7,sheen=.3),h,(q*.02,-.186,-.33),(.02,0,.1),s=(.13,.012,.13),bevel=.004)] if q<0 and not tag else 0
            a=empty('ank',k,(0,0,-s.K)); A=Acc(); sh=mat('shoe'+tag,sc,.18,coat=1); cp=mat('shoec',(.62,.56,.44),.22,coat=.8); so=mat('shoes',(.02,.018,.018),.5)
            A.cyl(mat('sock',(.60,.54,.42),.8),(0,.02,.16),(0,.02,-.02),.082,18,.085); A.ball(sh,(0,.05,-.03),.125,24,14,(1,1.05,.82)); A.ball(sh,(0,-.13,-.055),.14,24,14,(.92,1.45,.60)); A.ball(cp,(0,-.36,-.045),.165,28,16,(1.05,1.12,.66)); A.lathe(so,[(0,-.012),(.150,-.012),(.158,.012),(.150,.032),(0,.032)],(0,-.16,-.145),(0,0,0),36,(1.0,2.35,1))
            for i in range(4): A.tube(cp,[(x,-.05-.052*i+.02*abs(x)*8,.035-.022*i-abs(x)*.25) for x in np.linspace(-.07,.07,7)],.011,6)
            [A.ball(cp,(b*.045,-.04,.062),.030,10,7,(1.3,.7,.8)) for b in (-1,1)]; A.out(a,'shoe'); s.hip.append(h); s.knee.append(k); s.ank.append(a)
    def pose(s,L,R,f=None):   # (бедро вперёд, в сторону, колено, носок)
        for i,(a,b,c,d) in enumerate((L,R)):
            q=(-1,1)[i]; s.hip[i].rotation_euler=(-a,-q*b,0); s.knee[i].rotation_euler=(c,0,0); s.ank[i].rotation_euler=(d,0,0)
            if f is not None: [KI(o,'rotation_euler',f) for o in (s.hip[i],s.knee[i],s.ank[i])]
def ringbulbs(p,P,ms,r=.055,n0=0):   # лампочки из общих гирлянд шапито
    from arena import ball; v,f=ball(10,6)
    for k in range(3):
        q=np.array(P)[k::3]
        if len(q): V=(v[None]*[r,r,r*1.15]+q[:,None]).reshape(-1,3); F_=(f[None]+np.arange(len(q))[:,None,None]*len(v)).reshape(-1,4); npmesh('rb',V,F_,None,ms[(k+n0)%3],p).visible_shadow=False
def tower(p,H,ms):
    """вышка: ноль это верх площадки, вниз H"""
    A=Acc(); red=mat('twr',(.34,.012,.018),.32,coat=.6,bump=.06,bscale=24); cr=mat('twc',(.58,.50,.36),.38,coat=.4,bump=.06,bscale=24); br=mat('brass'); ir=mat('irond'); wd=mat('twd',(.16,.07,.03),.5,coat=.3,bump=.25,bscale=9); grime(red,(.02,.006,.005),.6,3); grime(cr,(.10,.06,.03),.6,3); grime(wd,(.012,.007,.004),.7,3)
    b=lambda z:.92+.42*(-z)/H   # полуширина на высоте
    n=max(4,round(H/1.35)); Z=np.linspace(-.20,-H,n+1)
    for sx in (-1,1):
        for sy in (-1,1):
            for i in range(n*2): z0,z1=-.2-(H-.2)*i/(n*2),-.2-(H-.2)*(i+1)/(n*2); A.cyl(red if i%2 else cr,(sx*b(z0),sy*b(z0),z0),(sx*b(z1),sy*b(z1),z1),.075,14)
            A.box(ir,(sx*b(-H),sy*b(-H),-H+.05),(.42,.42,.10),b=.02)
    for i in range(n):
        z0,z1=Z[i],Z[i+1]; B0,B1=b(z0),b(z1)
        for (x0,y0),(x1,y1) in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): A.cyl(ir,(x0*B1,y0*B1,z1+.02),(x1*B1,y1*B1,z1+.02),.040,8); A.cyl(br,(x0*B0,y0*B0,z0),(x1*B1,y1*B1,z1),.024,7); A.cyl(br,(x1*B0,y1*B0,z0),(x0*B1,y0*B1,z1),.024,7); A.ball(br,((x0*B0+x1*B1+x1*B0+x0*B1)/4,(y0*B0+y1*B1+y1*B0+y0*B1)/4,(z0+z1)/2),.055,12,8)
    for q in (-1,1): A.cyl(cr,(q*.24,1.12+0*q,.95),(q*.24,b(-H)+.30,-H),.036,8)   # лесенка сзади
    for i in range(int(H/.34)): t=(i+.5)/int(H/.34); A.cyl(br,(-.24,1.12+(b(-H)+.30-1.12)*t,-H*t),(.24,1.12+(b(-H)+.30-1.12)*t,-H*t),.022,7)
    for i in range(9): A.box(wd,(-1.16+i*.29,0,-.045),(.282,2.5-.5*abs(i-4)/4,.08),b=.008)
    A.lathe(red,[(1.30,-.24),(1.42,-.24),(1.46,-.20),(1.46,-.06),(1.42,-.02),(1.28,-.02)],seg=64); A.lathe(br,[(1.45,-.235),(1.48,-.22),(1.45,-.205)],seg=64); A.lathe(br,[(1.45,-.055),(1.48,-.04),(1.45,-.025)],seg=64); A.lathe(ir,[(0,-.12),(1.30,-.12)],seg=40)
    a=np.linspace(.62,2*PI-.62,13); pt=lambda t,z:(1.36*math.sin(t+PI),1.36*math.cos(t+PI),z)   # перила, спереди проход на трамплин
    for t in a: A.cyl(cr,pt(t,-.02),pt(t,1.05),.032,10); A.ball(br,pt(t,1.08),.060,12,8)
    for z in (.55,1.05): A.tube(br,[pt(t,z) for t in np.linspace(.62,2*PI-.62,40)],.034,8)
    for i in range(24): t0,t1=a[0]+(a[-1]-a[0])*i/24,a[0]+(a[-1]-a[0])*(i+.5)/24; A.tube(red,[pt(t0,1.02),pt(t1,.60),pt(t0+(a[-1]-a[0])/24,1.02)],.014,5)
    A.box(wd,(0,-1.95,.0),(.86,2.5,.07),b=.02); A.box(red,(0,-1.95,.040),(.62,2.46,.016),b=.004); [A.box(br,(q*.42,-1.95,.0),(.03,2.5,.10),b=.006) for q in (-1,1)]; A.cyl(br,(-.46,-1.35,-.10),(.46,-1.35,-.10),.07,16)
    for q in (-1,1): A.cyl(ir,(q*.36,-2.3,-.05),(q*.62,-1.0,-1.15),.030,8)
    A.out(p,'dtw'); e=[(1.50*math.sin(t),1.50*math.cos(t),-.13) for t in np.linspace(0,2*PI,37)[:-1]]+[(q*.46,-3.15+i*.21,.03) for q in (-1,1) for i in range(10)]; ringbulbs(p,e,ms)
    s=empty('shld',p,(0,-1.52,-.98)); c=bpy.data.curves.new('sc','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.03; c.bevel_depth=.012; sp=c.splines.new('POLY'); sp.points.add(9); [setattr(q,'co',((.60 if i%2==0 else .25)*math.sin(i*PI/5),(.60 if i%2==0 else .25)*math.cos(i*PI/5),0,1)) for i,q in enumerate(sp.points)]; sp.use_cyclic_u=True; c.materials.append(br); link(bpy.data.objects.new('sc',c),s,(0,0,0),(PI/2,0,0)); return p
TW,TD,TH=6.4,3.1,3.9; SY=.70; SW_=.44; SL=2.45   # тостер: ширина, глубина, высота; щели на y=±SY, полуширина, полудлина
def toaster(p,ms):
    """ноль на полу под центром"""
    h=.060; lo=(-3.6,-1.95,.12); g=grid(lo,(3.6,1.95,TH+.45),h); x,y,z=g; q=np.abs(np.stack([x,y,z-(TH/2+.22)]))-np.array([TW/2-.75,TD/2-.62,TH/2-.52],F32).reshape(3,1,1,1); d=np.sqrt((np.maximum(q,0)**2).sum(0))+np.minimum(q.max(0),0)-.62; d=d-.13*np.clip(1-((z-1.9)/2.2)**2,0,1)*np.clip(1-(x/3.2)**4,0,1)   # бока чуть выпуклые
    d=d+.035*np.exp(-((np.abs(x)-2.30)/.06)**2); d=ss(d,np.maximum(np.maximum(np.abs(np.abs(x)-0)-2.05,np.abs(((z-.4)/.62)%1-.5)*.62-.035),np.abs(y)*0-1+0*x)+.0*x+.0,.02) if 0 else d
    for sy in (-1,1): d=ss(d,sbox(g,(0,sy*SY,TH*.5+1.35),(SL,SW_,TH*.5+.6),.10),.10)
    d=ss(d,sbox(g,(3.25,0,2.1),(.5,.10,1.25),.05),.05)
    def col(v):
        X,Y,Z=v.T; n=len(v); c=np.tile(np.array([.36,.010,.016],F32),(n,1)); ro=np.full(n,.20,F32); me=np.zeros(n,F32); e=np.abs(X)>2.30; c[e]=(.62,.64,.66); ro[e]=.14; me[e]=1; b=Z<.62; c[b]=(.60,.52,.36); ro[b]=.35; me[b]=0; t=Z>TH+.02; c[t]=(.62,.64,.66); ro[t]=.18; me[t]=1; i=(np.abs(np.abs(Y)-SY)<SW_+.02)&(np.abs(X)<SL+.03)&(Z<TH+.06); k=np.clip((TH-Z)/1.6,0,1)[:,None]; c[i]=(np.array([[.20,.17,.15]])*(1-k)+.03*k)[i]; ro[i]=.55; me[i]=.4; s=(X>2.9)&(np.abs(Y)<.125)&(Z>.8)&(Z<3.4); c[s]=.01; me[s]=0; return np.concatenate([c,ro[:,None],me[:,None]],1)
    v,f=smesh(d,lo,h); m=mat('toastb',vc=True,coat=.8); o=npmesh('toastb',v,f,col(v),m,p); A=Acc(); ch=mat('chrome'); br=mat('brass'); bk=mat('bakel',(.012,.011,.012),.18,coat=1); cr=mat('creamd'); ir=mat('irond')
    A.box(bk,(0,0,.20),(6.0,2.8,.26),b=.06); [A.lathe(bk,[(0,0),(.26,0),(.30,.06),(.24,.20),(0,.20)],(sx*2.5,sy*1.05,0),seg=28) for sx in (-1,1) for sy in (-1,1)]
    yf=lambda X,Z:float(v[(np.abs(v[:,0]-X)<.05)&(np.abs(v[:,2]-Z)<.05),1].min())
    for Z in (.70,.80): A.tube(ch,[(X,yf(X,Z)-.012,Z) for X in np.linspace(-2.2,2.2,30)],.026,8)
    for i in range(5): A.tube(ch,[(X,yf(X,3.05+.13*i)-.010,3.05+.13*i) for X in np.linspace(-2.18+.20*i,2.18-.20*i,26)],.022,8)
    kx,kz=1.55,1.62; ky=yf(kx,kz); A.lathe(ch,[(0,.02),(.50,.02),(.54,.0),(.54,-.04)],(kx,ky,kz),(PI/2,0,0),48); A.lathe(cr,[(0,.03),(.47,.03)],(kx,ky,kz),(PI/2,0,0),48)
    for i in range(7): t=-2.25+i*.75; A.box(mat('redd') if i>4 else bk,(kx+.385*math.sin(t),ky-.036,kz+.385*math.cos(t)),(.030,.010,.09),(0,t,0),b=.003)
    kn=empty('knob',p,(kx,ky-.03,kz),(PI/2,0,0)); K=Acc(); K.lathe(bk,[(0,.17),(.17,.17),(.215,.13),(.235,.0)],seg=40,wob=(.03,10)); K.box(cr,(0,.115,.175),(.030,.12,.014),b=.004); K.out(kn,'dkn')
    A.out(p,'dts'); text('МОРГЕНЛЭНД',mat('bukvy',(.86,.72,.46),.30,coat=.7),p,(-.62,yf(-.62,1.95)-.035,1.98),(PI/2-.02,0,0),.50,.030); text('ДО ХРУСТА',mat('bukvy'),p,(-.62,yf(-.62,1.40)-.030,1.42),(PI/2-.02,0,0),.26,.016); text('ЗАГАР',bk,p,(kx,yf(kx,.98)-.012,.98),(PI/2,0,0),.17,.006)
    e=[]; [e.append((X,sy*(TD/2-.24),TH+.215)) for sy in (-1,1) for X in np.linspace(-2.45,2.45,24)]; ringbulbs(p,e,ms,.060)
    lv=empty('lever',p,(3.42,0,3.1)); L=Acc(); L.box(ch,(-.05,0,0),(.55,.12,.10),b=.02); L.box(bk,(.34,0,0),(.34,.74,.22),b=.08); L.out(lv,'dlv')
    hot=mat('coil',(.10,.01,.002),.5,emit=(1,.13,.012),es=0); inn=mat('glowin',(.02,.01,.008),.7,emit=(1,.16,.02),es=0); C=Acc()
    for sy in (-1,1):
        C2=[]; 
        for w in (-1,1):
            P=[]; [P.extend([(-2.30+i*.23,sy*SY+w*(SW_-.05),.75 if i%2 else 3.55),(-2.30+i*.23+.23,sy*SY+w*(SW_-.05),.75 if i%2 else 3.55)]) for i in range(20)]; C.tube(hot,P,.030,6)
        C.box(inn,(0,sy*SY,.62),(2*SL-.1,2*SW_-.06,.05),b=.004)
    C.out(p,'dco'); Ls=[light('tl%d'%i,'AREA',(0,sy*SY,3.0),0,(1,.22,.04),1,p=p) for i,sy in enumerate((-1,1))]
    for l in Ls: l.data.shape='RECTANGLE'; l.data.size=4.6; l.data.size_y=.7; l.rotation_euler=(PI,0,0); l.visible_camera=False
    rk=[]
    for sy in (-1,1): r=empty('rack',p,(0,sy*SY,.8)); R_=Acc(); [R_.cyl(ir,(X,w*.34,0),(X,w*.34,2.3),.022,6) for X in np.linspace(-2.1,2.1,9) for w in (-1,1)]; R_.out(r,'drk'); rk.append(r)
    def heat(v,f=None):
        for q,k in ((hot,14),(inn,5)): b=q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; b.default_value=v*k; f is not None and KI(b,'default_value',f)
        for l in Ls: l.data.energy=v*700; f is not None and KI(l.data,'energy',f)
    def lever(k,f=None): lv.location=(3.42,0,3.12-2.05*k); f is not None and KI(lv,'location',f)   # 0 вверху, 1 нажат
    return dict(heat=heat,lever=lever,knob=kn,body=o,root=p)
def guillotine(p,ms,deck=-1.72,floor=-3.59):
    """ноль: центр отверстия для шеи, доска в плоскости y=0, нож идёт перед доской, со стороны головы"""
    YB=-.115
    wd=mat('gwood',(.085,.032,.014),.42,coat=.45,bump=.32,bscale=7); w2=mat('gwood2',(.13,.055,.024),.46,coat=.35,bump=.32,bscale=8); br=mat('brass'); ir=mat('irond'); red=mat('redd'); grime(wd,(.010,.005,.003),.7,3); grime(w2,(.014,.007,.004),.7,3); A=Acc(); X=1.16; top=3.55
    for q in (-1,1):
        A.box(wd,(q*X,.06,(top+deck)/2),(.24,.34,top-deck),b=.02); A.box(ir,(q*(X-.125),-.085,(top+deck)/2+.4),(.012,.10,top-deck-.9),b=.003); [A.box(br,(q*X,.06,z),(.27,.37,.10),b=.012) for z in (deck+.12,-.62,1.05,2.3,top-.12)]; [A.ball(br,(q*X+s*.07,-.128,z),.020,10,6) for z in (deck+.12,-.62,1.05,2.3,top-.12) for s in (-1,1)]
        A.box(wd,(q*(X+.02),.06,deck+.10),(.34,2.1,.20),b=.03); [A.cyl(w2,(q*X,.06+s*.95,deck+.18),(q*X,.06+s*.12,deck+1.35),.065,10) for s in (-1,1)]
        A.lathe(br,[(0,.0),(.15,.0),(.17,.05),(.10,.09),(.13,.20),(.09,.30),(0,.34)],(q*X,.06,top+.08),seg=24)
    A.box(wd,(0,.06,top),(2*X+.62,.42,.26),b=.03); A.box(br,(0,-.155,top),(2*X+.30,.02,.10),b=.006); A.lathe(ir,[(0,-.05),(.13,-.05),(.15,-.03),(.10,0),(.15,.03),(.13,.05),(0,.05)],(0,.06,top-.28),(0,PI/2,0),28); A.box(ir,(0,.06,top-.17),(.16,.05,.22),b=.01)
    # эшафот
    dy0,dy1=-1.75,4.35
    for i in range(12): A.box(w2,(-2.42+i*.44,(dy0+dy1)/2,deck-.07),(.428,dy1-dy0,.14),b=.012)
    [A.box(wd,(x,y,(deck-.14+floor)/2),(.20,.20,deck-.14-floor),b=.02) for x in (-2.35,0,2.35) for y in (dy0+.15,1.2,dy1-.15)]; A.box(wd,(0,dy0-.03,deck-.12),(5.3,.10,.30),b=.02); A.box(br,(0,dy0-.09,deck-.12),(5.3,.02,.06),b=.006)
    [A.box(w2,(2.95+.42*i,.9,deck-.10-.36*(i+.6)),(.44,1.7,.07),b=.01) for i in range(5)]; [A.cyl(wd,(2.6,.9+s*.88,deck-.12),(4.75,.9+s*.88,floor+.03),.07,8) for s in (-1,1)]
    # лавка с ремнями
    A.box(w2,(0,2.15,-.40),(.86,3.5,.09),b=.015); [A.box(wd,(x,y,(-.44+deck)/2),(.11,.11,-.44-deck),b=.01) for x in (-.34,.34) for y in (.75,2.2,3.7)]
    A.out(p,'dgu'); V=np.linspace(0,1,90); u=V*5.2-2.6; fl=np.stack([u,dy0-.06-.07*np.abs(np.sin(u*5)),0*u+deck-.26],-1); lo=fl.copy(); lo[:,2]=floor+.05+.20*np.abs(np.sin(u*2.42)); lo[:,1]-=.05; v=np.stack([fl[:-1],lo[:-1],lo[1:],fl[1:]],1).reshape(-1,3); c=np.repeat(np.where((np.floor((u[:-1]+2.6)/.65)%2==0)[:,None],[.30,.012,.016],[.52,.45,.33]),4,0); npmesh('skirt',v,np.arange(len(v)).reshape(-1,4),np.concatenate([c,np.full((len(c),1),.8),np.zeros((len(c),1))],1),mat('skirtm',vc=True,sheen=.3),p,smooth=False)
    ringbulbs(p,[(x,dy0-.12,deck-.12) for x in np.linspace(-2.55,2.55,27)],ms,.055); ringbulbs(p,[(x,-.19,top) for x in np.linspace(-1.25,1.25,14)],ms,.052)
    # нож: скошенное лезвие с грузом
    b=empty('blade',p,(0,YB,2.5)); st=mat('steel',(.62,.68,.72),.24,1.,bump=.10,bscale=9); grime(st,(.16,.050,.018),.55,3.4); W=X-.135; P=[(-W,.02),(W,.02),(W,-.40),(-W,-.98)]; c=bpy.data.curves.new('bl','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.012; c.bevel_depth=.008; s=c.splines.new('POLY'); s.points.add(3); [setattr(q,'co',(x,y,0,1)) for q,(x,y) in zip(s.points,P)]; s.use_cyclic_u=True; c.materials.append(st); link(bpy.data.objects.new('bl',c),b,(0,0,0),(PI/2,0,0)); B=Acc()
    edge=mat('edge',(.85,.90,.92),.08,1.); B.add(edge,[(-W,-.021,-.98),(W,-.021,-.40),(W,-.021,-.33),(-W,-.021,-.91)],[(0,1,2,3)],sm=False); B.box(ir,(0,0,.20),(2*W-.01,.20,.36),b=.03); [B.lathe(br,[(0,.03),(.055,.028),(.07,.01),(.07,0),(0,0)],(x,-.10,.20),(PI/2,0,0),18) for x in (-.75,-.25,.25,.75)]; B.box(br,(0,0,.40),(.30,.12,.06),b=.012); B.lathe(br,[(.05,-.02),(.085,-.02),(.085,.02),(.05,.02),(.05,-.02)],(0,0,.49),(PI/2,0,0),20); B.out(b,'dbl')
    e=empty('eng',b,(0,-.030,-.34)); text('ДО СВИДАНИЯ',mat('engr',(.02,.016,.018),.6),e,(-.10,0,0),(PI/2,.10,0),.20,.001)
    rp=tube('rope',[(0,YB,0),(0,YB,1)],.022,mat('ropem'),p,smooth=False)
    # колодка: две половины с вырезом под шею
    def half(up):
        g=empty('lun%d'%up,p,(0,0,0)); h1=.52 if up else .38; r=.245; a=np.linspace(0,PI,20); pts=[(-W,0)]+[(cx-q*math.cos(t),q*math.sin(t)) for cx,q in ((-.62,.112),(0,r),(.62,.112)) for t in a]+[(W,0),(W,h1),(-W,h1)]; sg=1 if up else -1; c=bpy.data.curves.new('lu','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.062; c.bevel_depth=.010; s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(q,'co',(x,sg*y,0,1)) for q,(x,y) in zip(s.points,pts)]; s.use_cyclic_u=True; c.materials.append(w2); link(bpy.data.objects.new('lu',c),g,(0,0,0),(PI/2,0,0)); G=Acc()
        for q in (-1,1): G.box(ir,(q*.87,0,sg*h1*.55),(.10,.162,h1*.86),b=.008); [G.ball(br,(q*.87,-.084,sg*h1*z),.019,10,6) for z in (.25,.55,.85)]
        [G.tube(br,[(cx-(q+.030)*math.cos(t),-.076,sg*(q+.030)*math.sin(t)) for t in a],.013,7) for cx,q in ((-.62,.112),(0,r),(.62,.112))]; G.box(br,(0,-.078,sg*(h1-.07)),(1.1,.012,.05),b=.004)
        if up: [G.lathe(ir,[(.045,-.012),(.065,-.012),(.065,.012),(.045,.012),(.045,-.012)],(q*.40,-.10,.36),(PI/2,0,0),18) for q in (-1,1)]
        G.out(g,'dlu'); return g
    lo,up=half(0),half(1)
    def fall(z,f=None): b.location=(0,YB,z); f is not None and KI(b,'location',f); L=top-.30-z-.52; rp.location=(0,0,z+.52); rp.scale=(1,1,max(.01,L)); f is not None and (KI(rp,'location',f),KI(rp,'scale',f))
    return dict(blade=b,up=up,lo=lo,fall=fall,deck=deck,top=top)
def salad(p,z):   # стол с белой скатертью и таз оливье вместо корзины
    A=Acc(); cl=mat('skat',(.60,.58,.54),.75,sheen=.4,bump=.10,bscale=60); wd=mat('gwood'); 
    U=np.linspace(0,2*PI,121); rx,ry=1.42,.66; sq=lambda t:(np.sign(np.sin(t))*np.abs(np.sin(t))**.35*rx,-np.sign(np.cos(t))*np.abs(np.cos(t))**.35*ry); x,y=sq(U); R=[np.stack([x*k,y*k,0*x+zz],-1) for k,zz in ((0,z),(.96,z),(1,z-.015))]; w=np.sin(U*13)*.5+np.sin(U*8+1)*.5; R+=[np.stack([x*(1+.02*k+.035*k*w),y*(1+.03*k+.06*k*w),0*x+z-.015-.44*k-.03*k*np.sin(U*4)],-1) for k in (.25,.5,.75,1)]; V=np.concatenate(R); n=121; i,q=np.meshgrid(np.arange(len(R)-1),np.arange(n-1),indexing='ij'); npmesh('skat',V,np.stack([i*n+q,(i+1)*n+q,(i+1)*n+q+1,i*n+q+1],-1).reshape(-1,4),None,cl,p)
    [A.cyl(wd,(sx*1.2,sy*.48,z-.05),(sx*1.2,sy*.48,-1.72),.06,10) for sx in (-1,1) for sy in (-1,1)]
    g=mat('bowl',(.70,.72,.74),.10,coat=1.); bl=mat('bowlb',(.03,.08,.35),.2,coat=1); c=(0,-.14,z); A.lathe(g,[(0,.02),(.20,.0),(.22,.02),(.42,.14),(.52,.32),(.535,.335),(.51,.34),(.40,.17),(.0,.07)],c,seg=64); A.lathe(bl,[(.462,.215),(.482,.255),(.500,.255),(.478,.212)],c,seg=64)
    rg=np.random.default_rng(3); ms=[mat('s%d'%i,q,.45,coat=.3,sss=.1) for i,q in enumerate([(.55,.38,.15),(.62,.20,.03),(.12,.30,.04),(.60,.55,.42),(.55,.16,.12)])]; mayo=mat('mayo',(.72,.68,.52),.35,coat=.5,sss=.2); A.lathe(mayo,[(.49,.26),(.40,.31),(.25,.36),(.10,.39),(0,.40)],c,seg=48,wob=(.03,7))
    for i in range(240): a=rg.random()*2*PI; r=.47*math.sqrt(rg.random()); h=.30+.09*(1-(r/.49)**2); k=rg.integers(5); p0=(r*math.sin(a),c[1]+r*math.cos(a),z+h+.012*rg.random()); (A.ball(ms[2],p0,.017,7,5) if k==2 else A.box(ms[k],p0,(.045,.045,.045),tuple(rg.random(3)*3),b=.004))
    for sx in (-1,1): A.lathe(g,[(0,0),(.10,.0),(.18,.022),(.17,.026),(.0,.012)],(sx*1.02,-.18,z),seg=36); A.tube(mat('steel'),[(sx*.80,-.36,z+.012),(sx*.80,-.12,z+.016),(sx*.80,-.02,z+.02)],[.009,.007,.018],6)
    A.tube(mat('steel'),[(.30,-.42,z+.36),(.46,-.58,z+.50),(.58,-.72,z+.62)],[.05,.013,.016],8); A.out(p,'dsa')
HEX=[(.74,2.12),(1.40,1.06),(.82,-3.10)]   # полуширины гроба по высоте
def hexw(z): return float(np.interp(z,[-3.10,1.06,2.12],[.82,1.40,.74]))
def coffin(p,seam=-1.02,xr=None):
    """гроб стоя, лицом к зрителю: ноль как у куклы. Крышка из двух половин: нижняя закрыта, верхняя на петлях слева"""
    wd=mat('cof',(.075,.026,.011),.30,coat=.75,bump=.20,bscale=5); w2=mat('cofb',(.110,.042,.016),.34,coat=.6,bump=.26,bscale=6); br=mat('brass'); pd=mat('pad',(.30,.006,.020),.40,sheen=.7,coat=.2); grime(wd,(.010,.005,.003),.6,3); grime(w2,(.014,.007,.004),.65,3); Y0,Y1=-.64,.60; A=Acc(); O=[(x,z) for x,z in HEX]+[(-x,z) for x,z in HEX[::-1]]
    for i in range(6):   # борта
        (x0,z0),(x1,z1)=O[i],O[(i+1)%6]; d=np.array([x1-x0,z1-z0]); L=np.linalg.norm(d); t=math.atan2(d[0],d[1]); c=((x0+x1)/2,(Y0+Y1)/2,(z0+z1)/2); A.box(wd,c,(.085,Y1-Y0,L+.03),(0,t,0),b=.012)
        for y in (Y0+.05,Y1-.05): n=np.array([-d[1],d[0]])/L; s=-np.sign(n@np.array([c[0],c[2]+.5])); A.box(br,(c[0]-s*n[0]*.045,y,c[2]-s*n[1]*.045),(.022,.05,L+.02),(0,t,0),b=.005)
    def poly(n,pts,y,th,m,g):
        c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=th/2; c.bevel_depth=.014; s=c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(q,'co',(x,z,0,1)) for q,(x,z) in zip(s.points,pts)]; s.use_cyclic_u=True; c.materials.append(m); return link(bpy.data.objects.new(n,c),g,(0,y,0),(PI/2,0,0))
    poly('cback',O,Y1,.06,wd,p)
    def quilt(m,x0,y,z0,z1,cut,dep,sg,S_=.33,step=.022):   # стёжка ромбами: в узлах пуговицы, между ними мягкие подушки
        zz=np.arange(z0,z1+step,step); xm=max(hexw(z) for z in zz); xx=np.arange(-xm,xm+step,step); X,Z=np.meshgrid(xx,zz); lim=np.vectorize(hexw)(Z)-cut; X=np.clip(X,-lim,lim); u=(X/S_+Z/(S_*1.25)); v=(X/S_-Z/(S_*1.25)); f=lambda q:np.abs(np.sin(PI*q)); h=(f(u)*f(v))**.42; ed=np.clip((lim-np.abs(X))/.07,0,1)*np.clip((Z-z0)/.07,0,1)*np.clip((z1-Z)/.07,0,1); w=.012*np.sin(X*31+Z*17)*np.sin(Z*23-X*9); Y=y+sg*(dep*h*ed**.5+w*h*.5); n,k=X.shape; V=np.stack([X+x0,Y,Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(k-1),indexing='ij'); q=i*k+j; Q=np.stack([q,q+1,q+1+k,q+k],-1).reshape(-1,4); ww=np.abs(np.diff(X,axis=1))[:-1].reshape(-1)>1e-5; B=[]
        for a_ in range(-9,10):
            for b_ in range(-14,15):
                x=(a_+b_)*S_/2; z=(a_-b_)*S_*1.25/2
                if z0+.08<z<z1-.08 and abs(x)<hexw(z)-cut-.06: B.append((x+x0,y+sg*.012,z))
        return V,(Q if sg>0 else Q[:,::-1])[ww],B
    V,Q,B_=quilt(pd,0,Y1-.03,-3.02,2.06,.05,.11,-1); npmesh('cpad',V,Q,None,pd,p); [A.ball(br,q,.022,10,6,(1,.6,1)) for q in B_]
    A.tube(pd,[(q[0]*.93,Y0+.03,-.5+(q[1]+.5)*.965) for q in O+O[:1]],.045,8)   # мягкий кант по краю
    for q in (-1,1):   # ручки по бортам
        for z in (.55,-.75,-2.05): x=hexw(z)+.05; A.tube(br,[(q*x,-.28,z+.20),(q*(x+.13),-.28,z+.16),(q*(x+.13),-.28,z-.16),(q*x,-.28,z-.20)],.026,8); [A.ball(br,(q*x,-.28,z+s*.20),.045,12,8) for s in (-1,1)]
    A.out(p,'dcf'); yl=Y0-.055
    def lid(n,pts,g,hx):
        P=[(x-hx,z) for x,z in pts]; poly(n,P,yl,.09,w2,g); C=np.mean(P,0); B=Acc(); I=[tuple(C+(np.array(q)-C)*.86) for q in P]; I2=[tuple(C+(np.array(q)-C)*.70) for q in P]; B.tube(br,[(x,yl-.062,z) for x,z in I+I[:1]],.020,7); B.tube(br,[(x,yl-.060,z) for x,z in I2+I2[:1]],.010,6)
        for (x0,z0),(x1,z1) in zip(P,P[1:]+P[:1]): [B.ball(br,(x0+(x1-x0)*t+(C[0]-x0-(x1-x0)*t)*.05,yl-.062,z0+(z1-z0)*t+(C[1]-z0-(z1-z0)*t)*.05),.022,10,6) for t in np.linspace(0,1,max(2,int(math.hypot(x1-x0,z1-z0)/.26)))[:-1]]
        return B,C
    hl=empty('lidl',p); hu=empty('lidu',p,(-1.42,yl+.04,0)); ws=hexw(seam); low=[(-ws,seam-.012),(ws,seam-.012),(.82,-3.10),(-.82,-3.10)]; up=[(-ws,seam+.012),(ws,seam+.012),(1.40,1.06),(.74,2.12),(-.74,2.12),(-1.40,1.06)]
    B,C=lid('lid_lo',low,hl,0.); [B.add(br,[(0,yl-.07,-2.05),(0,yl-.07,-2.05),(.30*(1 if k%2==0 else .42)*math.sin(k*PI/5),yl-.055,-2.05+.30*(1 if k%2==0 else .42)*math.cos(k*PI/5)),(.30*(1 if (k+1)%2==0 else .42)*math.sin((k+1)*PI/5),yl-.055,-2.05+.30*(1 if (k+1)%2==0 else .42)*math.cos((k+1)*PI/5))],[(0,2,3,1)],sm=False) for k in range(10)]; B.out(hl,'dcl')
    gu=empty('lidg',hu,(0,-yl-.04,0)); B,C=lid('lid_up',up,gu,-1.42); 
    V,Q,B_=quilt(pd,1.42,yl+.05,seam+.05,2.04,.09,.085,1); npmesh('lpad',V,Q,None,pd,gu); [B.ball(br,q,.020,10,6,(1,.6,1)) for q in B_]
    [B.cyl(br,(.02,yl+.02,z-.12),(.02,yl+.02,z+.12),.035,10) for z in (-.6,.7)]; B.out(gu,'dcu'); st=[]
    for t,w,h,(x,z),r_ in (('ХРУПКОЕ',.62,.20,(-.62,1.34),.10),('НЕ КАНТОВАТЬ',.66,.19,(.62,-.58),-.08),('ГРУЗ МОЛЧИТ',.62,.19,(-.60,-.60),.07),('ЯПОНИЯ, 7 500 КМ',.80,.19,(.55,1.30),-.12)):
        e=empty('stk',gu,(x+1.42,yl-.064,z),(0,r_,0)); prim('box','stp',mat('stkp',(.60,.52,.36),.6,bump=.1,bscale=40),e,(0,0,0),s=(w,.004,h)); prim('box','stq',mat('redd'),e,(0,-.0025,h*.40),s=(w*.94,.003,h*.08)); prim('box','stq',mat('redd'),e,(0,-.0025,-h*.40),s=(w*.94,.003,h*.08)); text(t,mat('tkd',(.020,.012,.016),.6),e,(0,-.004,0),(PI/2,0,0),min(.10,w/len(t)*1.55),.001)
    f_=next((q for q in bpy.data.fonts if 'swald' in q.name),None); s_=empty('stamp',gu,(1.42,yl-.085,.36),(0,-.16,0)); mi=mat('ink',(.55,.010,.012),.5,emit=(1,.02,.02),es=.35); c=bpy.data.curves.new('t','FONT'); c.body='НЕГАБАРИТ'; c.size=.50; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.006; c.materials.append(mi); 
    if f_: c.font=f_
    link(bpy.data.objects.new('t',c),s_,(0,0,0),(PI/2,0,0)); w,h=1.08,.31; tube('fr',[(-w,0,-h),(w,0,-h),(w,0,h),(-w,0,h),(-w,0,-h)],.020,mi,s_,smooth=False)
    def lidk(k,f=None): hu.rotation_euler=(0,0,-k*2.05); f is not None and KI(hu,'rotation_euler',f)   # 1 открыта
    return dict(lid=lidk,stamp=s_,up=hu,low=hl)
def chair(p):   # красное театральное кресло
    v=mat('velk',(.24,.005,.014),.62,sheen=.7,bump=.10,bscale=140); br=mat('brass'); A=Acc(); wd=mat('gwood',(.085,.032,.014),.42,coat=.45,bump=.32,bscale=7)
    prim('box','s1',v,p,(0,.02,0),s=(.96,.90,.24),bevel=.09); prim('box','s2',v,p,(0,-.46,.74),(-.10,0,0),s=(1.0,.20,1.42),bevel=.09)
    for i in range(3):
        for k in range(4): A.ball(br,(-.27+.27*i,-.335-.02*k*0-.028*k+.03,.36+.27*k),.017,8,6)
    for q in (-1,1): A.box(wd,(q*.56,.0,.10),(.11,.86,.70),b=.03); prim('box','s3',v,p,(q*.56,.02,.47),s=(.16,.78,.12),bevel=.05); A.lathe(br,[(0,.03),(.05,.03),(.065,0),(0,0)],(q*.56,.445,.30),(-PI/2,0,0),18)
    A.box(br,(0,-.53,1.50),(.30,.03,.12),(-.10,0,0),b=.01); A.box(ir_(),(0,0,-.24),(.9,.5,.24),b=.02); A.out(p,'dch'); text('13',mat('tkd',(.020,.012,.016),.6),p,(0,-.512+.0,1.50),(PI/2,0,PI),.10,.004)
def ir_(): return mat('irond',(.045,.045,.050),.42,.9,bump=.15,bscale=30)
def bones(P,p,m,skull=True):   # кости внутри куклы: рёбра, череп, челюсть, руки
    z=dict(np.load(D+'/props.npz')); npmesh('ribs',z['ribs_v'],z['ribs_f'],None,m,p.body); sk=npmesh('skull',z['skull_v'],z['skull_f'],None,m,p.hs); sk.location=(0,0,-.60); j=npmesh('sj',z['sjaw_v'],z['sjaw_f'],None,m,p.jaw); j.location=(0,-.05,.16-.60); r=[sk,j]
    for A in p.arms: npmesh('hum',z['hum_v'],z['hum_f'],None,m,A['u']); npmesh('rad',z['rad_v'],z['rad_f'],None,m,A['f'])
    return r
def legbones(p,m,L,R):   # таз, бёдра, голени, стопы. L,R: (бедро вперёд, в сторону, колено)
    A=Acc(); A.lathe(m,[(.10,-1.10),(.22,-1.04),(.27,-.96),(.25,-.94),(.19,-1.02),(.07,-1.08)],(0,0,0),seg=28,sc=(1,.62,1)); A.ball(m,(0,.05,-1.0),.09,12,8,(1,.7,1.3)); A.out(p.body,'pel')
    for q,(a,b,c) in ((-1,L),(1,R)):
        h=empty('bh',p.body,(q*.17,0,-1.10),(-a,-q*b,0)); k=empty('bk',h,(0,0,-.62),(c,0,0)); B=Acc(); B.ball(m,(0,0,0),.062,12,8); B.cyl(m,(0,0,0),(0,0,-.30),.040,12,.030); B.cyl(m,(0,0,-.30),(0,0,-.60),.030,12,.044); [B.ball(m,(s*.036,0,-.60),.048,12,8) for s in (-1,1)]; B.out(h,'fem'); B=Acc(); B.cyl(m,(0,0,-.04),(0,0,-.55),.040,12,.028); B.cyl(m,(q*.045,.01,-.06),(q*.04,.01,-.55),.016,8,.013); B.ball(m,(0,0,-.05),.050,12,8,(1.2,1,.7)); B.ball(m,(0,.03,-.59),.048,12,8)
        for i in range(5): B.cyl(m,((i-2)*.022,-.02,-.60),((i-2)*.036,-.26+.02*abs(i-1),-.625),.014,7,.010)
        B.out(k,'tib')

class Skel:
    """скелет зрителя: сидит в кресле, челюсть и голова двигаются"""
    def __init__(s,p,m):
        s.body=empty('skb',p); s.hs=empty('skh',s.body,(0,-.13,.52)); s.jaw=empty('skj',s.hs,(0,.05,-.20)); s.arms=[]
        for q in (-1,1):   # локти на подлокотниках, кисти вперёд
            S=Vector((q*.40,.02,-.20)); E=Vector((q*.50,.10,-.72)); W=Vector((q*.50,-.36,-.70)); u=empty('sku',s.body,S); u.rotation_mode='QUATERNION'; u.rotation_quaternion=(S-E).to_track_quat('Z','Y'); f=empty('skf',s.body,E); f.rotation_mode='QUATERNION'; f.rotation_quaternion=(E-W).to_track_quat('Z','Y'); s.arms.append(dict(u=u,f=f)); A=Acc(); A.ball(m,tuple(W),.045,12,8,(1.2,1,.7))
            for i in range(4): x=q*.50+(i-1.5)*.034; P=[(x*.3+q*.35,W.y-.03,W.z),(x,W.y-.13,W.z+.012),(x+(i-1.5)*.008,W.y-.20,W.z-.005),(x+(i-1.5)*.010,W.y-.245,W.z-.05),(x+(i-1.5)*.010,W.y-.262,W.z-.095)]; [A.cyl(m,P[j],P[j+1],.0115,8,.0095) for j in range(4)]; [A.ball(m,P[j],.0165,8,6) for j in range(1,4)]
            A.out(s.body,'skq')
        s.r=bones(s,s,m); legbones(s,m,(1.45,.12,1.45),(1.45,.10,1.40))
