# Сцены шоу. Каждая функция собирает свой кадр и возвращает дорожки, реплики и звуки.
from anim import *
from detail import Acc,grime,text
def base(name,dur): clear(); import kit; kit._m.clear(); sh=Shot(name,dur); sh.gl=list(GLITCH.get(name,[])); sh.S=Stage(hall=name in HALL or name=='in3',wings=name=='in3'); return sh
HALL=('pro','in7','cannon','cof3','toa1','toa2','bis')   # шатёр только в общих сценах, остальное играется в темноте с кулисами
ON=dict(key=1,fill=1,rim=1,rimc=1,low=.35,cab=1,mq=1,bulb=1,neon=1,lampL=1,lampR=1,mir=1,tent=.55,tb=.75)
def lit(**k): d=dict(ON); d.update(k); return d
DARK=dict(key=.85,fill=.5,rim=.9,rimc=1.1,low=.5,bulb=.0,neon=0,lampL=0,lampR=0,cab=0,mq=0,mir=0,tent=.10,tb=.35)
def cam(*k): # (сек, x,y,z, ax,ay,az, lens[, плавность])
    tr=Tr(*[(q[0],q[1:8],*(q[8:9])) for q in k]); return lambda t:tuple(tr(t))
SH=dict(W=(-.95,-9.9,-.05,0,.2,-.04,43),M=(-.80,-6.15,.40,0,.1,.80,44),C=(-.36,-3.05,.74,.0,0,.72,46,1),T=(-.35,-4.0,1.02,.02,-.30,.34,40,1),F=(-.95,-7.2,.45,0,.1,.55,38))   # общий, средний, крупный, поднос, повыше
MOVE=((.115,3.0,.010),(.095,-3.6,.030),(-.075,2.8,.045),(.130,-2.2,-.015))   # наезд (доля пути), дуга вокруг цели (градусы), подъём
def drift(a,t,t0,t1,j):   # оператор не стоит: наезд, отъезд и дуга вокруг героя
    L=max(.15,t1-t0); g=min(1.,L/3.4)*(1. if a[6]<60 else .5); u=min(1,max(0,(t-t0)/L)); p,w,r=MOVE[j%4]; aim=np.array(a[3:6]); d=np.array(a[:3])-aim; q=math.radians(w*g*(u-.35)); c,s=math.cos(q),math.sin(q); d=np.array([d[0]*c-d[1]*s,d[0]*s+d[1]*c,d[2]+r*g*u*np.linalg.norm(d)])*(1-p*g*u); return np.array([*(aim+d),*aim,a[6]*(1+.030*math.exp(-(t-t0)/.085))])
def shots(sh,*k):   # планы меняются резкой склейкой, внутри плана камера живёт. (сек, план[, куда едет, сколько сек, плавность])
    g=lambda q:SH[q] if isinstance(q,str) else q; K=[(q[0],g(q[1]),*((g(q[2]),*q[3:]) if len(q)>2 else ())) for q in k]; j0=sum(map(ord,sh.name)); idx=lambda t:max([i for i,q in enumerate(K) if q[0]<=t+1e-6] or [0])
    def f(t):
        i=idx(t); q=K[i]; a=np.array(q[1][:7],float); t1=K[i+1][0] if i+1<len(K) else sh.dur
        return tuple(drift(a,t,q[0],t1,j0+i) if len(q)<3 else Tr((q[0],a),(q[0]+q[3],np.array(q[2][:7],float),*(q[4:5])))(t))
    sh.hid=lambda t:len(K[idx(t)][1])>7; sh.camt=f
def sph(A,B,x,s=0):   # полёт между двумя планами по дуге вокруг цели: расстояние, угол, высота и фокус идут вместе
    P=lambda c:(lambda d:(np.linalg.norm(d),math.atan2(d[0],-d[1]),math.asin(max(-1,min(1,d[2]/np.linalg.norm(d))))))(np.array(c[:3])-np.array(c[3:6])); (ra,za,ea),(rb,zb,eb)=P(A),P(B); w=(zb-za+PI)%(2*PI)-PI; w=w+2*PI if s>0 and w<0 else w-2*PI if s<0 and w>0 else w; aim=np.array(A[3:6])*(1-x)+np.array(B[3:6])*x
    r=math.exp(math.log(ra)*(1-x)+math.log(rb)*x); z=za+w*x; e=ea+(eb-ea)*x; return np.array([aim[0]+r*math.cos(e)*math.sin(z),aim[1]-r*math.cos(e)*math.cos(z),aim[2]+r*math.sin(e),*aim,math.exp(math.log(A[6])*(1-x)+math.log(B[6])*x)])
def drift2(a,t,t0,t1,j):   # как drift, но без остановок на границах плана: полёт подхватывает движение на ходу
    L=max(.15,t1-t0); g=min(1.,L/3.4)*(1. if a[6]<60 else .5); u=min(1.4,max(-.4,(t-t0)/L)); p,w,r=MOVE[j%4]; aim=np.array(a[3:6]); d=np.array(a[:3])-aim; q=math.radians(w*g*(u-.35)); c,s=math.cos(q),math.sin(q); d=np.array([d[0]*c-d[1]*s,d[0]*s+d[1]*c,d[2]+r*g*u*np.linalg.norm(d)])*(1-p*g*u); return np.array([*(aim+d),*aim,a[6]])
WID=dict(fly=.8,punch=.26,whip=.36,strobe=.20,cut=0.); PRE=dict(fly=.5,punch=.12,whip=.5,strobe=.8,cut=0.)
def film(sh,*k):
    """Камера одним дыханием. (сек, план[, {to: куда едет внутри плана, d: сколько сек, e: плавность, how: fly|punch|whip|strobe|cut, w: длина перехода, s: в какую сторону}])
    fly: пролёт по дуге; punch: рывок с перелётом под удар; whip: бросок камеры вбок; strobe: два плана моргают через рентген; cut: только вместе с ударом или вспышкой"""
    g=lambda q:SH[q] if isinstance(q,str) else q; K=[]; j0=sum(map(ord,sh.name))
    for q in k: o=dict(q[2]) if len(q)>2 else {}; A=g(q[1]); o['to']=np.array(g(o['to'])[:7],float) if 'to' in o else None; h=o.get('how','fly'); w=o.get('w',WID[h]); K.append({**o,'t':q[0],'a':np.array(A[:7],float),'h':float(len(A)>7),'how':h,'w':w,'ta':q[0]-w*PRE[h],'tb':q[0]+w*(1-PRE[h])})
    K[0]['ta']=K[0]['tb']=-9
    for a,b in zip(K,K[1:]):
        if b['ta']<a['tb']: m=max(a['t'],min(b['t'],(b['ta']+a['tb'])/2)); a['tb']=b['ta']=m
    for q in K[1:]:
        if q['how']=='strobe': n=int(round((q['tb']-q['ta'])*30)); [sh.xr.append([q['ta']+i/30,q['ta']+(i+1)/30,'neg' if i%2 else 'green']) for i in range(n)]; sh.sfx(q['ta'],'zap',new=True)
        if q['how']=='whip': sh.sfx(q['ta'],'whip',new=True)
    def plan(i,t):
        q=K[i]; t0=q['t']; t1=K[i+1]['t'] if i+1<len(K) else sh.dur
        if q['to'] is not None: return sph(q['a'],q['to'],ez(q.get('e',''),min(1,max(0,(t-t0)/q['d']))),q.get('s2',0))
        return drift2(q['a'],t,t0,t1,j0+i)
    def yaw(c,w): d=c[3:6]-c[:3]; a,b=math.cos(w),math.sin(w); return np.array([*c[:3],c[0]+d[0]*a-d[1]*b,c[1]+d[0]*b+d[1]*a,c[5],c[6]])
    def at(t):
        i=max([j for j,q in enumerate(K) if t>=q['ta']-1e-6] or [0]); q=K[i]
        if t>=q['tb'] or i==0: return tuple(plan(i,t)),q['h']
        u=(t-q['ta'])/max(1e-6,q['tb']-q['ta']); h0=K[i-1]['h']; hw=q['how']
        if hw=='whip': s=q.get('s',1)*math.radians(80); return (tuple(yaw(plan(i-1,t),s*(2*u)**3)),h0) if u<.5 else (tuple(yaw(plan(i,t),-s*(2-2*u)**3)),q['h'])
        if hw=='strobe': o=int((t-q['ta'])*30+1e-4)%2==0; return (tuple(plan(i,t)),q['h']) if o else (tuple(plan(i-1,t)),h0)
        x=ez('b' if hw=='punch' else q.get('e2',''),u); return tuple(sph(plan(i-1,t),plan(i,t),x,q.get('s',0))),h0+(q['h']-h0)*min(1,max(0,x))
    sh.camt=lambda t:at(t)[0]; sh.hid=lambda t:at(t)[1]; sh.K=K
def flick(t0,s=1): return lambda t: 0 if t<t0 else (s*[.75,.75,.1,.1,.9,.2,.2,.2,1][min(8,int((t-t0)*FPS/1.3))])
def tdet(o,q,sx,sz,W,H):   # рамка, перфорация, штрихкод, надписи на куске билета
    ink=mat('tkd',(.020,.012,.016),.6); lt=mat('tkl',(.75,.66,.45),.4); A=Acc(); zz=.0085; x1,z1=W-.022,H-.020
    A.tube(ink,[(sx*.05,sz*z1,zz),(sx*x1,sz*z1,zz),(sx*x1,sz*.03,zz)],.0022,5); A.tube(lt,[(sx*.05,sz*(z1-.012),zz),(sx*(x1-.012),sz*(z1-.012),zz),(sx*(x1-.012),sz*.03,zz)],.0014,5)
    for i in range(7): A.lathe(ink,[(0,.002),(.0065,.002),(.0065,-.001)],(sx*(W-.009),sz*(.025+i*.031),.0062),seg=10)
    if q in (1,2): rg=np.random.default_rng(q); u=.055; [A.box(ink,(sx*(u+.0085*i),sz*.045,zz),(.0028+.0032*rg.random(),.050,.002),b=.0005) for i in range(11)]
    A.out(o,'dtk'); t=['МОРГЕН','РЯД 3','МЕСТО 13','ЛЭНД'][q]; text(t,ink,o,(sx*(.215,.292,.262,.215)[q],sz*(.098 if q in (0,3) else .098),.0085),(0,0,0),.088 if q in (0,3) else .052,.0012)
def ticket(p=None,scale=1):
    """четыре куска билета: рваные края, золото и красный"""
    out=[]; rg=np.random.default_rng(4); W,H=.40,.24; vx=[0+.02*math.sin(i*2.1) +.012*rg.normal() for i in range(9)]; hz=[.012*math.sin(i*1.7)+.010*rg.normal() for i in range(13)]
    cols=[(.62,.36,.05),(.46,.012,.02),(.03,.09,.42),(.55,.10,.22)]
    for q,(sx,sz) in enumerate([(-1,1),(1,1),(-1,-1),(1,-1)]):
        ys=np.linspace(0,H,5); xs=np.linspace(0,W,7); a=[(vx[4+int(sz*i)],sz*y) for i,y in enumerate(ys)]; b=[(sx*x,hz[6+int(sx*i)]) for i,x in enumerate(xs)]; a[0]=b[0]=(vx[4],hz[6]); poly=a[::-1]+b[1:]+[(sx*W,sz*H)]
        c=bpy.data.curves.new('tk','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.006; s=c.splines.new('POLY'); s.points.add(len(poly)-1); [setattr(pt,'co',(x,y,0,1)) for pt,(x,y) in zip(s.points,poly)]; s.use_cyclic_u=True
        m=mat('tk%d'%q,cols[q],.35,coat=.5,bump=.08,bscale=60); c.materials.append(m); o=link(bpy.data.objects.new('tk',c),p); o.scale=(scale,)*3
        for i in range(2): l=prim('box','tl',mat('tkl',(.75,.66,.45),.4),o,(sx*(.12+.09*i),sz*.172,.009),s=(.05,.010,.004))
        sc=bpy.data.curves.new('ts','CURVE'); sc.dimensions='2D'; sc.fill_mode='BOTH'; sc.extrude=.004; sp=sc.splines.new('POLY'); sp.points.add(9); [setattr(pt,'co',((.034 if i%2==0 else .014)*math.sin(i*PI/5),(.034 if i%2==0 else .014)*math.cos(i*PI/5),0,1)) for i,pt in enumerate(sp.points)]; sp.use_cyclic_u=True; sc.materials.append(mat('tkl')); link(bpy.data.objects.new('ts',sc),o,(sx*.325,sz*.172,.010)); tdet(o,q,sx,sz,W,H); out.append(o)
    return out
def tray(p):
    g=empty('tray',p); m=mat('tray',(.40,.20,.05),.30,.75,bump=.12,bscale=8); prim('box','tb',m,g,(0,0,0),s=(1.25,.66,.02),bevel=.01)
    for s,l in (((1.28,.035,.09),(0,.33,.03)),((1.28,.035,.09),(0,-.33,.03)),((.035,.66,.09),(.63,0,.03)),((.035,.66,.09),(-.63,0,.03))): prim('box','te',m,g,l,s=s,bevel=.012)
    A=Acc(); br=mat('brass'); grime(m,(.05,.02,.008),.6,5); [A.ball(br,(x_,y_,.078),.013) for x_ in np.linspace(-.6,.6,13) for y_ in (-.33,.33)]; [A.ball(br,(x_,y_,.078),.013) for x_ in (-.63,.63) for y_ in np.linspace(-.22,.22,5)]; [A.tube(br,[(x_*(.65+.07*math.sin(t)),.16*math.cos(t),.035) for t in np.linspace(0,PI,14)],.014) for x_ in (-1,1)]; [A.tube(br,[(-.58,y_,.0125),(.58,y_,.0125)],.004,5) for y_ in (-.28,.28)]; [A.tube(br,[(x_,-.28,.0125),(x_,.28,.0125)],.004,5) for x_ in (-.58,.58)]; A.out(g,'dty')
    return g
def inner(host): # лицо клоуна внутри раскрывшейся головы
    c=Pup('clown',None,'in'); c.hs.parent=host.hs; c.hs.location=(0,.02,.0); c.hs.scale=(.80,.80,.82)
    keep={c.hs,*c.hs.children_recursive}
    for o in list(c.root.children_recursive)+[c.root]:
        if o not in keep: bpy.data.objects.remove(o)
    for o in list(c.hair.children_recursive): bpy.data.objects.remove(o)
    prim('sph','ge',glow('hot',(1,.12,.02),10),c.eyes[0],(0,-.024,0),r=.064); c.gl=light('gl','POINT',(-.12,-.40,.05),0,(1,.12,.03),.05,p=c.hs); 
    mm=mat('gear',(.45,.26,.09),.3,1.)
    for i,(x,z,r) in enumerate([(-.22,.30,.10),(.20,.26,.12),(-.24,-.20,.08),(.25,-.22,.09)]):
        g=empty('g',host.hs,(x,.055 if host.tri else -.02,z),(PI/2,0,0)); prim('cyl','gg',mm,g,r=r,h=.03,u=40)
        for q in range(12): a=q/12*2*PI; prim('box','gt',mm,g,(math.cos(a)*r,math.sin(a)*r,0),(0,0,a),s=(.035,.022,.03))
        c.__dict__.setdefault('gears',[]).append(g)
    return c
def confetti(sh,n,t0,c=(0,-1.3,-.3),sp=4.6):
    rg=np.random.default_rng(8); v=np.array([(-.03,-.02,0),(.03,-.02,0),(.03,.02,0),(-.03,.02,0)]); ms=[mat('cf%d'%i,q,.35,coat=.6) for i,q in enumerate([(.6,.36,.03),(.5,.01,.02),(.6,.55,.45),(.03,.12,.5)])]; O=[]
    for i in range(n): o=npmesh('cf',v,np.array([[0,1,2,3]]),None,ms[i%4]); d=rg.normal(0,1,3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.2+.3; d[1]*=.6; O.append((o,d*sp*(.35+.9*rg.random()),rg.normal(0,5,3)))
    def fn(t,f):
        u=t-t0
        for o,d,w in O:
            k=max(0,u); dr=(1-math.exp(-2.2*k))/2.2; o.location=(c[0]+d[0]*dr,c[1]+d[1]*dr,c[2]+d[2]*dr-1.1*k*k*.5); o.rotation_euler=tuple(w*k); KI(o,'location',f); KI(o,'rotation_euler',f)
            if f==1 or abs(u)<.06: o.hide_render=u<0; KI(o,'hide_render',f)
    sh.ex.append(fn)
def beams(sh,tr):
    m=bpy.data.materials.new('beam'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeAddShader'); tr0=nt.nodes.new('ShaderNodeBsdfTransparent'); e=nt.nodes.new('ShaderNodeEmission'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=0; e.inputs[0].default_value=(1,.07,.03,1); l=nt.links.new; l(lw.outputs['Facing'],iv.inputs[1]); l(iv.outputs[0],pw.inputs[0]); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); l(tc.outputs['Object'],sp.inputs[0]); rg=nt.nodes.new('ShaderNodeMapRange'); rg.inputs[1].default_value=-5; rg.inputs[2].default_value=4.2; rg.inputs[3].default_value=1; rg.inputs[4].default_value=0; l(sp.outputs[2],rg.inputs[0]); fa=nt.nodes.new('ShaderNodeMath'); fa.operation='POWER'; fa.inputs[1].default_value=1.7; l(rg.outputs[0],fa.inputs[0]); mf=nt.nodes.new('ShaderNodeMath'); mf.operation='MULTIPLY'; l(pw.outputs[0],mf.inputs[0]); l(fa.outputs[0],mf.inputs[1]); l(mf.outputs[0],ml.inputs[0]); l(ml.outputs[0],e.inputs[1]); l(tr0.outputs[0],mx.inputs[0]); l(e.outputs[0],mx.inputs[1]); l(mx.outputs[0],o.inputs[0])
    B=[]
    for i in range(9): g=empty('bg',None,((i-4)*.72,5.6,-3.4)); prim('cyl','bm',m,g,(0,0,5),r=.05,r2=.70,h=10,caps=False); B.append(g)
    def fn(t,f):
        ml.inputs[1].default_value=tr(t)*.5; KI(ml.inputs[1],'default_value',f)
        for i,g in enumerate(B): g.rotation_euler=(.0,.55*math.sin(t*2.6+i*1.3)+(i-4)*.10,0); KI(g,'rotation_euler',f)
    sh.ex.append(fn)
UP=(-.62,-.45,.28); 
def spin(sh,a,t0,d,first,turns=1):
    """Чёрт прокручивается на месте и возвращается в другом образе: котелок <-> красная пальма"""
    p=a.p; old=set(p.hair.children_recursive); keep={o for o in old if o.name.startswith('buzz')}; cu=[o for o in old if o.name.startswith('kudri')]; c0=Vector(p.sway[0].location); p.palm(data()); [(o.__setattr__('parent',p.hair),o.__setattr__('location',c0)) for o in cu]; pm=[o for o in p.hair.children_recursive if o not in old and o.type!='EMPTY']; ht=[o for o in p.hat.children_recursive if o.type!='EMPTY']+cu; A,B=(pm,ht) if first=='palm' else (ht,pm); k=Tr((t0,0),(t0+d,1)); sg=((0,1),(0,-1),(-1,0),(1,0))
    def fn(t,f):
        x=k(t); w=(k(t+.02)-k(t-.02))/.04*d/1.9; p.root.rotation_euler=(0,0,-2*PI*turns*x); KI(p.root,'rotation_euler',f)
        for o in A: o.hide_render=x>=.45; KI(o,'hide_render',f)
        for o in B: o.hide_render=x<.45; KI(o,'hide_render',f)
        for g,o in enumerate(p.sway): o.rotation_euler=(o.rotation_euler.x+sg[g][0]*1.15*w,o.rotation_euler.y+sg[g][1]*1.15*w,o.rotation_euler.z+.55*w); KI(o,'rotation_euler',f)
    sh.ex.append(fn); sh.sfx(t0,'whoosh')
# --- вступление ---
def in1():
    sh=base('in1',5.0); a=Actor(sh,'host').set(head=Tr((0,(.24,.05,.16)),(1.5,(.27,.03,.12)),(3.1,(.24,.06,.17)),(3.55,(.15,.02,.05),'b'),(4.4,(.20,.04,.10)),(5.0,(.22,.04,.10))),lid=Tr((3.38,1),(3.46,.72),(3.60,.72),(3.66,1),(3.86,1),(3.94,.52),(4.30,.52),(4.38,1)),jaw=lambda t:.03+.03*math.sin(t*2.6),idle=.30,look=Tr((3.86,(.30,.1)),(4.05,(.30,.1)),(4.12,(-.25,.1),'s'))); sh.li=dict(lampL=flick(.45,1),lampR=flick(1.75,.55),rimc=Tr((.40,.10),(1.2,.85)),rim=Tr((1.6,0),(2.3,.45)),key=Tr((.5,.02),(1.3,.16),(2.2,.18),(3.3,.42)),fill=.5,low=Tr((0,.10),(1,.45)),cab=.25,tent=.16,tb=.24)
    film(sh,(0,'W',dict(to=(-.72,-7.9,.20,0,.1,.32,43),d=2.4,e='l')),(2.85,(-.30,-3.35,.40,.0,-.02,.60,45,1),dict(w=1.7,to=(-.14,-2.65,.44,.0,-.02,.62,45),d=2.6,e='l'))); sh.sfx(0,'murmur'); sh.sfx(.45,'relay'); sh.say('i1',1.0,a); sh.sfx(3.40,'click'); sh.sfx(3.9,'click'); return sh
def in4():
    T=1.45; sh=base('in4',2.9+T); a=Actor(sh,'devil').set(root=Tr((0,(0,.46,-.02)),(.20,(0,.46,-.02)),(.70,(.60,.44,.02),'b'),(T-.03,(.60,.44,.02)),(T,(0,0,0),'s')),idle=Tr((T-.1,.2),(T+.3,1)),head=Tr((0,(0,0,0)),(.25,(0,.05,-.1)),(.75,(.02,.24,-.34),'b'),(T,(.06,0,-.3)),(T+.5,(-.02,0,.05),'b'),(T+1.9,(-.10,.10,.0))),look=(.1,0),lid=.2,armL=Arm((T-.02,(-.42,-.24,-.50),'rest',(.6,0,-.2)),(T,RL,'rest',RH,'s')),armR=Arm((.20,(.52,-.26,-.30),'claw',(-.1,.2,.2)),(.72,(.62,-.34,.10),'claw',(-.2,.2,.25),'b'),(T-.02,(.62,-.34,.10),'claw',(-.2,.2,.25)),(T,(.50,-.64,-.52),'rest',RH,'s'),(T+.40,RR,'rest',RH))); z=data(); g=empty('hg',a.p.hs); c=Pup('clown'); ha=c.hair; ha.parent=g
    for o in list(c.root.children_recursive)+[c.root]:
        if o!=ha and o not in ha.children_recursive: bpy.data.objects.remove(o)
    h_=Actor(sh,'host').set(idle=.35,head=Tr((0,(0,0,.02)),(.35,(0,0,.02)),(.8,(.02,-.10,-.12),'b')),look=Tr((.42,(0,0)),(.47,(.42,.02),'s')),lid=.08); hv=[o for o in h_.p.root.children_recursive if o.type!='EMPTY']
    def fn(t,f):
        x=Tr((T+.9,.02),(T+1.5,.62,'b'),(T+1.9,.62),(T+2.4,1.0,'b'))(t); g.scale=(x,x,x*(.7 if x<.63 else 1)); KI(g,'scale',f); h=a.p.hat; h.location=(HAT[0],HAT[1],HAT[2]+Tr((T+1.9,0),(T+2.4,.75,'b'))(t)); h.rotation_euler=(-.09,.07+Tr((T+1.9,0),(T+2.4,.35))(t),0); KI(h,'location',f); KI(h,'rotation_euler',f)
        for o in hv:
            o.hide_render=t>=T
            if f==1 or abs(t-T)<.06: KI(o,'hide_render',f)
    sh.ex.append(fn); sh.li=lit(); film(sh,(0,'M'),(T+1.45,'C',dict(w=1.0)),(T+2.40,'M',dict(how='punch',w=.34))); sh.x(0,.10); sh.sfx(.2,'servo'); sh.x(T-.46,T-.02,'green'); sh.x(T,T+.12); sh.say('h1',T+.10,a); sh.sfx(T+.9,'servo'); sh.sfx(T+1.9,'pop'); sh.x(T+2.72,T+2.84,'green'); return sh
def in6():
    sh=base('in6',6.05); b=Actor(sh,'robo','host'); eye=bpy.data.materials['robeye']; gz=b.p.glasses(); [(o.material_slots[0].__setattr__('link','OBJECT'),o.material_slots[0].__setattr__('material',eye)) for o in gz.children_recursive if o.name.startswith('gln')]; gz.location.y-=.02; b.set(head=Tr((0,(0,0,3.6)),(.62,(0,0,-.10),'b'),(1.9,(-.03,.10,.05)),(2.42,(.06,.04,.0),'b'),(3.0,(-.05,.12,.10)),(4.05,(-.03,.12,.08)),(5.25,(.45,.18,.3),'i')),torso=Tr((4.05,(0,0,0)),(5.25,(.14,0,.08),'i')),idle=Tr((.2,0),(.9,1),(4.0,1),(4.55,0)),armL=Arm((.6,RL,'rest',RH),(1.75,RL,'rest',RH),(2.12,(-.62,-.50,-.06),'fist',(-.1,.05,.1),'b'),(2.32,(-.62,-.50,-.06),'fist',(-.1,.05,.1)),(2.42,(-.62,-.50,.02),'three',(-.1,.05,.1),'o'),(4.05,(-.62,-.50,-.02),'three',(-.1,.05,.1)),(5.25,RL,'rest',RH,'i')))
    dn=lambda v:Tr((4.0,v),(4.25,v*.4),(4.35,v*.7,'s'),(5.15,0)); L=lit(low=.6); sh.li={k:dn(v) for k,v in L.items()}; sh.li['rimc']=Tr((4.0,1.05),(4.25,.6),(5.15,.42),(5.85,.30),(5.97,0,'s'))
    ey=Tr((4.0,5.5),(4.30,2.6),(4.40,5.0,'s'),(5.25,3.4),(5.47,3.4),(5.49,.6,'s'),(5.57,4.2,'s'),(5.75,3.0),(5.97,0,'i'))   # свет гаснет, а глаза ещё горят
    def fn(t,f): em(eye,ey(t)*(1+.12*math.sin(t*40)),f)
    sh.ex.append(fn); film(sh,(0,'M'),(1.55,'C',dict(w=.9)),(2.36,'M',dict(w=.6)),(4.25,(-.34,-3.6,.74,0,0,.76,44,1),dict(w=.9,to=(.24,-1.85,.38,.34,0,.31,44),d=1.72,e='i'))); sh.x(0,.12,'neg'); sh.sfx(.1,'gear'); sh.say('i5',.45,b); sh.sfx(2.40,'click'); sh.sfx(4.0,'down'); return sh
GLITCH=dict(   # секунды сцены: заедания на растянутых словах; обратный ход сразу после слова, чтобы слово прозвучало назад и ещё раз, как на концерте
 in1=[('stut',1.86,.15,2),('rev',3.20,.78,2.66)],
 in2=[('stut',1.84,.13,2),('rev',6.82,.48,1.86)],
 in3=[('rev',2.87,.41,1.65),('stut',4.44,.15,2)],
 in4=[('scr',1.96,.16,1),('rev',2.82,.60,2.21)],
 in5=[('stut',1.62,.12,2),('rev',6.42,.73,2.54)],
 in6=[('rev',1.20,.56,2.10),('stut',2.55,.14,2),('hold',4.02,.28)],
 in7=[('stut',3.02,.14,2),('rev',6.17,.83,2.77)],
 cannon=[('stut',.62,.14,2),('rev',4.89,.75,2.59)],
 guil1=[('stut',1.86,.13,2),('rev',3.85,.64,2.31),('hold',8.43,.28)],
 guil2=[('rev',3.75,.46,1.80),('scr',5.40,.18,1)],
 cof1=[('stut',.74,.13,2),('rev',4.73,.52,1.98)],
 cof2=[('stut',1.66,.13,2),('scr',3.26,.16,1)],
 cof3=[('rev',1.62,.55,2.07)],
 toa1=[('rev',2.60,.49,1.89),('hold',5.08,.26),('rev',7.62,.34,1.41)],
 toa2=[('rev',.52,.46,1.80),('stut',5.86,.15,2)],
 fin1=[('stut',1.14,.14,2),('rev',4.68,.66,2.36)],
 fin2=[('stut',4.92,.13,1),('rev',6.42,.48,1.86)],
 fin3=[('stut',1.24,.13,2)],
 idc=[('stut',2.6,.12,2)],idd=[('scr',2.4,.14,1)],idh=[('stut',2.1,.12,2)],
 w1=[('rev',2.61,.86,2.87)],w2=[('stut',1.28,.12,2)],w3=[('scr',.68,.18,1)],l1=[('stut',.62,.13,2)],l2=[('rev',1.20,.92,3.07)],l3=[('scr',.95,.18,1)])
INTRO=['in1','in2','in3','in4','in5','in6','in7']
# --- номера ---
def puffs(sh,n,src,t0,t1,life=1.6,r=.22,rise=1.6,col=(.30,.27,.26),emit=None,spread=.5,al=1):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); me=bpy.data.meshes.new('puff'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); d=sum(np.abs(np.sin(v@np.array(k)+p))*a for k,p,a in [((3.1,1.7,2.3),1,.20),((5.3,-4.1,3.7),2,.13),((-7.9,6.1,8.3),4,.07)]); v*=(.78+d)[:,None]; me.vertices.foreach_set('co',v.ravel())
    m=bpy.data.materials.new('smoke'); me.materials.append(m); m.surface_render_method='BLENDED'; m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; oi=nt.nodes.new('ShaderNodeObjectInfo'); mm=nt.nodes.new('ShaderNodeMath'); mm.operation='SUBTRACT'; mm.inputs[0].default_value=1; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.6; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l=nt.links.new; l(lw.outputs['Facing'],mm.inputs[1]); l(mm.outputs[0],pw.inputs[0]); l(pw.outputs[0],mu.inputs[0]); l(oi.outputs['Alpha'],mu.inputs[1]); ge=nt.nodes.new('ShaderNodeNewGeometry'); bf=nt.nodes.new('ShaderNodeMath'); bf.operation='SUBTRACT'; bf.inputs[0].default_value=1; m2=nt.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l(ge.outputs['Backfacing'],bf.inputs[1]); l(mu.outputs[0],m2.inputs[0]); l(bf.outputs[0],m2.inputs[1]); l(m2.outputs[0],b.inputs['Alpha'])
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=2.2
    rg=np.random.default_rng(6); O=[]
    for i in range(n): o=link(bpy.data.objects.new('pf',me)); O.append((o,t0+(t1-t0)*i/n,rg.normal(0,1,3),rg.random(3)))
    def fn(t,f):
        for o,b0,d,u in O:
            k=(t-b0)/life
            if 0<=k<1: s=r*(.35+1.5*k**.6)*(.7+.6*u[0]); o.location=(src[0]+d[0]*spread*(.25+k),src[1]+d[1]*spread*.4*(.25+k),src[2]+rise*k*(.6+.7*u[1])); o.scale=(s,)*3; o.rotation_euler=(u[0]*6+k*1.5,u[1]*6,u[2]*6+k); a=min(1,k*8)*(1-k)**1.1*.55*al
            else: o.scale=(.0001,)*3; a=0
            o.color=(1,1,1,a); KI(o,'color',f); [KI(o,c,f) for c in ('location','scale','rotation_euler')]
    sh.ex.append(fn)
def head_z(lift=0): return .02+1.2*(.05+.10+lift+.52)
def cannon():
    sh=base('cannon',8.65); sh.mp=[(0,0),(2.3,2.2),(3.95,3.9),(5.4,5.5),(6.95,7.3),(8.0,8.85),(8.65,9.5)]; a=Actor(sh,'clown'); g=empty('can',None,(0,-1.45,-1.9)); br=mat('brass'); rd=mat('canr',(.22,.006,.010),.28,coat=.7,bump=.05); 
    lathe('bar',[(0,-.75),(.20,-.74),(.34,-.62),(.38,-.45),(.36,-.2),(.33,.35),(.31,.62),(.36,.64),(.39,.70),(.36,.77),(.27,.78),(.25,.74),(.25,-.3),(0,-.3)],rd,g,72); [lathe('rg',[(r-.02,z-.03),(r+.018,z-.02),(r+.018,z+.02),(r-.02,z+.03)],br,g,72) for r,z in ((.375,-.38),(.345,.05),(.325,.45))]; grime(rd,(.012,.004,.004),.75,4); A=Acc(); ir=mat('irond'); cr=mat('creamd')
    for k in range(20): t=k/20*2*PI; A.ball(br,(.315*math.cos(t),.315*math.sin(t),.775),.014); A.ball(br,(.392*math.cos(t),.392*math.sin(t),.70),.012,8,5)
    for k in range(16): t=k/16*2*PI; e=PI/16; A.tube(br,[(.342*math.cos(t-e),.342*math.sin(t-e),.50),(.336*math.cos(t),.336*math.sin(t),.58),(.342*math.cos(t+e),.342*math.sin(t+e),.50)],.007,6)
    A.lathe(ir,[(.262,.772),(.285,.784),(.300,.772)],seg=48); A.tube(mat('ropem'),[(.366*math.cos(t),.366*math.sin(t),-.26+.0016*k) for k,t in enumerate(np.linspace(0,8*PI,90))],.014,6)
    for q in (-1,1):   # колёса и лафет
        c=(q*.56,0,-.02); R_=Euler((0,PI/2,0)); A.lathe(br,[(.40,-.045),(.46,-.045),(.47,-.03),(.47,.03),(.46,.045),(.40,.045),(.40,-.045)],c,R_,48); A.lathe(mat('woodd'),[(.34,-.035),(.40,-.035),(.40,.035),(.34,.035),(.34,-.035)],c,R_,48); A.lathe(br,[(0,-.07),(.07,-.07),(.085,-.04),(.085,.04),(.07,.07),(0,.07)],c,R_,24)
        for k in range(10): t=k/10*2*PI; A.cyl(cr,(c[0],.07*math.cos(t),c[2]+.07*math.sin(t)),(c[0],.35*math.cos(t),c[2]+.35*math.sin(t)),.024,10,.017)
    [A.cyl(ir,(q*.34,0,-.02),(q*.60,0,-.02),.040) for q in (-1,1)]; A.out(g,'dtc'); hot=glow('fire',(1,.42,.10),0); prim('cyl','fc',hot,g,(0,0,-.28),r=.245,h=.01)
    for q in range(10): A=q/10*2*PI; s=prim('cyl','st',mat('cream',(.6,.5,.32),.4),g,(math.cos(A)*.352,math.sin(A)*.352,.22),(0,PI/2,A),r=.05,h=.02,u=5)
    sp=light('sp','POINT',(0,-1.0,-.1),0,(1,.5,.15),.02); 
    def fn(t,f):
        z=Tr((3.9,-2.1),(4.7,-.98,'b'))(t); g.location=(0,-1.40,z); g.rotation_euler=(Tr((4.7,1.05),(5.4,1.42,'b'))(t)+.01*math.sin(t*50)*(t>7.4),0,0); KI(g,'location',f); KI(g,'rotation_euler',f); em(hot,Tr((8.25,0),(8.5,1),(9.0,30,'i'),(9.25,60))(t),f); sp.data.energy=(8+10*sh.rng.random())*(5.9<t<8.7); sp.location=(.15*math.sin(t*37),-1.55,-.60+.1*math.sin(t*29)); KI(sp.data,'energy',f); KI(sp,'location',f)
    sh.ex.append(fn); a.set(lid=.05,head=Tr((0,(0,0,-.1)),(1.9,(.02,.05,.08)),(2.2,(-.05,-.12,-.10),'b'),(3.6,(-.02,-.08,-.05)),(4.0,(.22,.02,.04),'b'),(5.3,(.18,.0,.08)),(5.7,(-.04,.12,-.12),'b'),(7.2,(.0,.08,.05)),(7.6,(.12,.10,.0),'b'),(9.5,(.14,.08,0))),look=Tr((3.95,(0,0)),(4.05,(0,-.5),'s'),(5.4,(0,0),'s'),(7.3,(0,0)),(7.4,(0,-.35),'s')),armL=Arm((.5,RL,'rest',RH),(.95,(-.60,-.52,-.02),'open',(-.2,.1,.2),'b'),(3.3,(-.60,-.52,.0),'open',(-.2,.1,.2)),(3.80,(-.72,-.22,.36),'fist',(-.1,.35,.55),'b'),(4.30,(-.68,-.24,.30),'fist',(-.1,.35,.65)),(4.60,(-.74,-.22,.38),'fist',(-.1,.35,.55),'b'),(5.4,(-.72,-.24,.34),'fist',(-.1,.35,.6)),(5.85,(-.60,-.50,.02),'point',(-.1,.05,.15),'b'),(7.2,(-.60,-.50,.02),'point',(-.1,.05,.15)),(7.6,(-.50,-.20,.55),'claw',(0,.5,.8),'b')),armR=Arm((1.8,RR,'rest',RH),(2.15,(.34,-.62,-.16),'open',(.9,-.2,-.9),'b'),(3.4,(.34,-.60,-.16),'open',(.9,-.2,-.9)),(3.85,(.72,-.22,.36),'fist',(-.1,.35,.55),'b'),(4.34,(.68,-.24,.30),'fist',(-.1,.35,.65)),(4.66,(.74,-.22,.38),'fist',(-.1,.35,.55),'b'),(5.4,(.72,-.24,.34),'fist',(-.1,.35,.6)),(5.9,(.80,-.30,.10),'open',(-.1,.25,.3),'b'),(7.3,(.80,-.30,.06),'open',(-.1,.25,.3)),(7.65,(.50,-.20,.55),'claw',(0,.5,.8),'b')))
    sh.li=lit(low=.6,key=Tr((8.3,1),(8.6,.5))); film(sh,(0,'M'),(2.25,'C',dict(w=.9)),(4.05,(-1.1,-7.6,.30,0,-.4,-.10,38),dict(w=.9)),(5.75,'C',dict(w=.8)),(7.0,(0,-7.0,-.35,0,-.6,-.35,38),dict(w=.8)),(7.72,(0,-6.4,-.44,0,-.75,-.46,38),dict(w=.4,to=(0,-2.05,-.80,0,-1.0,-.93,30),d=.62,e='i'))); sh.say('c1',.3,a); sh.sfx(4.0,'gear'); sh.sfx(4.7,'clack'); sh.sfx(5.9,'fuse'); sh.sfx(7.45,'riser'); sh.sfx(8.85,'boom'); return sh
def xmat(n,col,e,p=1.6,base=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; l=nt.links.new; o=N('ShaderNodeOutputMaterial'); ad=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); em_=N('ShaderNodeEmission'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=p; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=e; mu.inputs[2].default_value=base; em_.inputs[0].default_value=(*col,1); mx=N('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=1e-4; l(lw.outputs['Facing'],mx.inputs[0]); l(mx.outputs[0],pw.inputs[0]); l(pw.outputs[0],mu.inputs[0]); l(mu.outputs[0],em_.inputs[1]); l(tr.outputs[0],ad.inputs[0]); l(em_.outputs[0],ad.inputs[1]); l(ad.outputs[0],o.inputs[0]); return m
UPL=((-.40,-.06,.55),'open',(-.05,.1,.1)); UPR=((.40,-.06,.55),'open',(-.05,.1,.1))   # руки вверх, чтобы пройти в люк
WB=60/87.; FIN3=round((2.15+8*WB)*60)/60; BIS=round((16*WB+1.6)*60)/60   # WATAFUK: удар приходится на «Во!», дальше сцены кончаются ровно на такте
def fin1():
    sh=base('fin1',10.3); sh.mp=[(0,0),(.7,.7),(1.2,1.2),(4.9,3.2),(7.2,5.4),(10.3,8.5)]; a=Actor(sh,'clown').set(root=Tr((0,(0,.10,-2.2)),(.32,(0,.10,-2.2)),(.66,(0,0,0),'b')),jaw=Tr((.3,.9),(.72,.9),(.95,0)),head=Tr((0,(-.70,.0,.0)),(.62,(-.70,.0,.0)),(1.0,(-.02,0,0),'b'),(3.0,(0,.05,-.05)),(3.4,(.04,.14,.22),'b'),(5.35,(.02,.05,.10)),(5.6,(0,0,0),'b')),lid=Tr((3.2,.1),(3.4,.35)),armL=Arm((.66,*UPL),(.92,(-.56,-.62,-.25),'open',(.6,.1,-.1)),(1.12,RL,'rest',RH),(3.2,RL,'rest',RH),(3.6,(-.60,-.5,-.1),'open',(-.3,.1,.3),'b'),(5.4,(-.60,-.5,-.1),'open',(-.3,.1,.3)),(5.8,RL,'rest',RH)),armR=Arm((.70,*UPR),(.96,(.56,-.62,-.25),'open',(.6,.1,-.1)),(1.17,RR,'rest',RH))); L={k:(flick(.1+.06*i) if k in('lampL','lampR') else Tr((.3,.0),(.34,v,'s'))) for i,(k,v) in enumerate(ON.items())}; sh.li=dict(ltr=lambda t:t-.15,**L); film(sh,(0,'W'),(.78,'M',dict(how='punch',w=.5)),(2.75,'C',dict(w=1.0)),(4.75,'M',dict(w=1.0)),(6.15,'C',dict(w=.9)),(7.40,(-1.0,-8.3,.75,0,.1,.95,38),dict(w=.8,to=(-.7,-7.2,1.75,0,.1,1.75,37),d=1.9)),(9.20,(-.36,-3.6,.86,0,0,.80,46),dict(w=.7))); sh.sfx(.1,'relay'); sh.sfx(.4,'gear'); sh.say('f1',.75,a)
    p=a.p; c=Pup('host',None,'in'); g=empty('ing',p.neck,(0,0,.10)); c.hs.parent=g; keep={c.hs,*c.hs.children_recursive}; up=Tr((5.62,0),(5.78,-.05),(5.98,.16,'o'),(6.12,.16),(6.92,1.74),(7.75,1.74),(7.86,1.66),(8.16,4.8,'i')); br=mat('brass'); rod=[lathe('rod',[(0,0),(r_,0),(r_,.42),(r_+.010,.425),(r_+.010,.455),(0,.455)],br,p.neck,28) for r_ in (.082,.070,.058,.047,.037)]; tw=Tr((6.12,0),(6.92,.62),(7.8,.62),(8.1,-1.2)); vis=[o for o in c.hs.children_recursive if o.type!='EMPTY']
    for o in list(c.root.children_recursive)+[c.root]:
        if o not in keep: bpy.data.objects.remove(o)
    def fn(t,f):
        u=up(t); p.head.location.z+=u; KI(p.head,'location',f); p.head.rotation_euler.z+=tw(t); KI(p.head,'rotation_euler',f); [(o.__setattr__('location',(0,0,.0+max(u,0)*(i_+.2)/5)),KI(o,'location',f)) for i_,o in enumerate(rod)]; q=Tr((6.46,.04),(7.26,1,'b'))(t); g.scale=(q,)*3; KI(g,'scale',f); g.rotation_euler=Tr((6.46,(.16,0,-.5)),(7.26,(.05,.0,.0),'b'),(7.42,(.05,0,0)),(7.60,(-.03,.05,.10),'b'))(t); KI(g,'rotation_euler',f); c.lid(Tr((7.40,1),(7.50,.16,'s'))(t),f); c.setjaw(0,f)
        for o in vis: o.hide_render=t<6.46; KI(o,'hide_render',f)
    sh.ex.append(fn); [KI(o,'location',1) for o in rod]; sh.sfx(5.62,'clack'); sh.sfx(6.22,'servo'); sh.sfx(6.7,'gear'); sh.sfx(7.42,'click'); sh.sfx(7.9,'whoosh'); sh.x(5.80,5.98,'neg'); sh.x(8.42,8.6,'green'); return sh
def gift(sh,t0):   # коробка с бантом падает на прилавок, крышка подпрыгивает
    g=empty('podarok',None,(0,-.96,-50)); w=mat('korob',(.40,.010,.018),.30,coat=.8,bump=.05); r=mat('lentag',(.80,.50,.10),.25,.9); A=Acc(); prim('box','kb',w,g,(0,0,.19),s=(.52,.44,.36),bevel=.012); L=empty('kr',g,(0,.22,.37)); prim('box','kk',w,L,(0,-.22,.035),s=(.56,.48,.09),bevel=.012)
    [prim('box','kl',r,g,(0,0,.19),s=q,bevel=.004) for q in ((.09,.452,.362),(.532,.09,.362))]; [prim('box','kl',r,L,(0,-.22,.035),s=q,bevel=.004) for q in ((.09,.492,.096),(.572,.09,.096))]
    for q in (-1,1):
        for k in range(2): A.tube(r,[(q*(.02+.15*math.sin(u)*(1-.25*k)),-.22+.05*(k*2-1)*math.sin(u)+.02*k,.09+.13*(1-math.cos(u))/2*(1+.3*k)) for u in np.linspace(0,PI*1.85,16)],.013,6)
    A.ball(r,(0,-.22,.105),.035); A.out(L,'bant'); Z=-1.0
    def fn(t,f):
        z=Tr((t0-.34,3.6),(t0,Z,'i'),(t0+.11,Z+.16,'o'),(t0+.23,Z,'i'),(t0+.29,Z+.04,'o'),(t0+.35,Z,'i'))(t) if t>t0-.36 else -50; g.location.z=z; g.rotation_euler=(0,Tr((t0,-.10),(t0+.11,.06),(t0+.23,0))(t),Tr((t0-.34,.9),(t0,.22),(t0+.23,.16))(t)); L.rotation_euler=(-Tr((t0,0),(t0+.08,.30,'o'),(t0+.23,0,'i'),(6.52,0),(6.60,.22,'o'),(6.74,0,'i'))(t),0,0); KI(g,'location',f); KI(g,'rotation_euler',f); KI(L,'rotation_euler',f)
    sh.ex.append(fn); sh.sfx(t0,'thud'); sh.sfx(t0+.23,'tuk')
def fin2():
    sh=base('fin2',7.3); a=Actor(sh,'host'); a.inr='robo'; c=Pup('robo','host','in'); c.hs.parent=a.p.hs; c.hs.location=(0,.02,0); c.hs.scale=(.78,.78,.80); keep={c.hs,*c.hs.children_recursive}
    for o in list(c.root.children_recursive)+[c.root]:
        if o not in keep: bpy.data.objects.remove(o)
    for o in list(c.hair.children_recursive): bpy.data.objects.remove(o)
    ey=bpy.data.materials['robeye']; gl=light('gl','POINT',(0,-.55,-.15),0,(1,.45,.10),.08,p=c.hs); k=Tr((3.96,0),(4.10,.12,'s'),(4.48,1,'b'),(6.36,1),(6.55,0,'i'))
    def fn(t,f):
        x=k(t); q=float(a.y2[0])*(3.95<t<6.45); c.setjaw(q*min(1,max(0,x)),f); e=mimic.vec('evil'); e[2:4]+=(a.m[2:4]-.5)*.6; c.face(e,f); em(ey,22*max(0,x)*(1+.1*math.sin(t*31)),f); gl.data.energy=16*max(0,x)*(1+.5*q); KI(gl.data,'energy',f)
    sh.ex.append(fn); a.set(split=k,head=Tr((0,(.05,0,.06)),(1.1,(-.03,.05,-.05),'b'),(2.0,(.0,.02,.04)),(2.5,(.20,.05,.02),'b'),(3.1,(.02,-.06,.05)),(3.8,(.05,0,0)),(4.3,(-.12,0,0),'b'),(6.3,(-.02,.03,.02)),(6.55,(.14,0,0),'b'),(6.9,(.02,.06,-.05))),look=Tr((2.3,(0,0)),(2.4,(0,-.4),'s'),(3.2,(0,0),'s')),lid=.1,idle=.7,armL=Arm((1.1,RL,'rest',RH),(1.5,(-.66,-.46,-.10),'open',(-.2,.1,.3),'b'),(2.1,(-.66,-.46,-.10),'open',(-.2,.1,.3)),(2.6,(-.52,-.66,-.36),'open',(.5,.0,-.5),'b'),(3.6,(-.52,-.66,-.36),'open',(.5,0,-.5)),(4.1,(-.50,-.60,-.40),'open',(.4,0,-.4))),armR=Arm((1.15,RR,'rest',RH),(1.55,(.66,-.46,-.10),'open',(-.2,.1,.3),'b'),(2.1,(.66,-.46,-.10),'open',(-.2,.1,.3)),(2.6,(.52,-.66,-.36),'open',(.5,0,-.5),'b'),(5.0,(.52,-.66,-.36),'open',(.5,0,-.5)),(5.25,(.60,-.52,.02),'point',(-.1,.05,.15),'b'),(6.3,(.60,-.52,.02),'point',(-.1,.05,.15)),(6.8,(.56,-.56,-.36),'open',(.4,0,.4)))); sh.li=dict(DARK,rim=.22); film(sh,(0,'M'),(2.05,(-.70,-5.2,.35,0,-.3,.22,42),dict(w=.9)),(3.55,'C',dict(w=1.0)),(4.75,(-.14,-2.45,.88,-.03,0,.82,46,1),dict(w=.8,to=(-.04,-1.55,.84,0,0,.81,42),d=1.6)),(6.44,'M',dict(how='punch',w=.38))); gift(sh,2.53); sh.sfx(3.98,'gear','clack'); sh.say('f2',.95,a); sh.sfx(6.52,'clack'); return sh
def fin3():
    sh=base('fin3',FIN3); sh.mp=[(0,0),(.9,1.4),(2.0,2.5),(2.79,2.9),(3.6,3.65),(FIN3,FIN3+.05)]; a=Actor(sh,'clown'); G=empty('tick',None); tk=ticket(G,1.15); 
    def fn(t,f):
        k=Tr((1.4,0),(2.5,1,'l'))(t); G.location=(.95,-.92-.0-.30*k-Tr((2.9,0),(3.6,.9))(t),-1.60-Tr((2.9,0),(3.6,-.55))(t)); G.rotation_euler=(Tr((2.7,.12),(3.5,PI/2-.05))(t),0,Tr((2.9,0),(3.6,.0))(t)); G.location.x=.95-Tr((2.9,0),(3.6,.95))(t); KI(G,'location',f); KI(G,'rotation_euler',f)
    sh.ex.append(fn); a.set(head=Tr((0,(0,0,.1)),(1.0,(.25,.05,-.2),'b'),(5,(.3,.05,-.2))),look=(-.1,-.4)); sh.li=lit(slot=Tr((.9,0),(1.0,1,'s')),key=Tr((2.9,1),(3.7,.85)),fill=Tr((2.9,1),(3.7,.8)),low=Tr((2.9,.35),(3.7,.15)),cab=Tr((2.9,1),(3.7,.45)),mir=Tr((2.9,1),(3.7,.4))); tl=light('tkl','AREA',(-.9,-1.9,.9),0,(1,.90,.72),.7,aim=(0,-.9,-.5)); tl.visible_glossy=False; sh.ex.append(lambda t,f:(tl.data.__setattr__('energy',26*Tr((2.8,0),(3.4,1))(t)),KI(tl.data,'energy',f))); film(sh,(0,'M'),(.72,(.55,-3.5,-1.35,.92,-.9,-1.55,40),dict(w=.8)),(2.12,(0,-6.4,-.10,.25,-.9,-.55,38),dict(how='punch',w=.5)),(3.55,(-.25,-5.6,-.10,0,-.7,-.22,38),dict(w=.9,to=(0,-4.55,-.32,0,-.8,-.52,38),d=3.6))); sh.sfx(.9,'gear'); sh.say('f3',.25,a); sh.sfx(2.5,'clack'); sh.sfx(2.9,'whoosh'); return sh
# --- петли и реплики на карточках ---
CAMI=SH['M']
def _idle(name,kind,knock=None,**k):   # петля 9 секунд: кукла не стоит, а заигрывает со зрителем; камера ходит по дуге и возвращается
    sh=base(name,9.0); sh.per=9.0; a=Actor(sh,kind).set(per=9.0,**k); kind=='lux' and a.p.glasses(); a.bl=[1.4,3.6,6.4]; sh.li=lit()
    def cm(t): w=2*PI*t/9; q=.115*math.sin(w); d=6.05-.75*(.5-.5*math.cos(w)); return (-.13*d+d*math.sin(q),.1-d*math.cos(q),.40+.10*math.sin(w),0,.1,.78,44)
    sh.camt=cm; sh.hid=lambda t:False; [sh.sfx(q,'tuk') for q in knock or ()]; return sh
EAR=((-.60,-.52,.34),(.10,.10,.16,.24,.05,.4,.4),(.05,.75,-.30)); LH=((-.60,-.52,-.06),'open',(-.2,.1,.2)); KN=((-.50,-.74,.16),'fist',(-.35,.05,.1)); KN2=((-.47,-.84,.24),'fist',(.25,.05,.1)); COME=lambda c:((.58,-.62,.02),(c,1.35,1.4,1.45,.05,1.1,1.0),(-.55,-.1,.2))
def idc(): return _idle('idc','clown',(5.30,5.50),armL=Arm((.6,RL,'rest',RH),(1.15,*EAR,'b'),(2.9,*EAR),(3.5,RL,'rest',RH),(4.6,RL,'rest',RH),(5.0,*KN,'b'),(5.22,*KN),(5.30,*KN2,'s'),(5.40,*KN),(5.50,*KN2,'s'),(5.62,*KN),(6.2,RL,'rest',RH)),armR=Arm((6.0,RR,'rest',RH),(6.45,*COME(.1),'b'),(6.75,*COME(1.3)),(7.05,*COME(.1)),(7.35,*COME(1.3)),(7.65,*COME(.1)),(8.3,RR,'rest',RH)),torso=Tr((0,(0,0,0)),(4.5,(0,0,0)),(5.0,(.17,0,.06),'b'),(6.4,(.17,0,.02)),(7.8,(.12,0,0)),(8.5,(0,0,0)),(9,(0,0,0))),head=Tr((0,(0,0,0)),(.6,(0,0,0)),(1.2,(.02,-.17,.24),'b'),(2.9,(.02,-.17,.24)),(3.5,(-.04,.10,-.10),'b'),(4.6,(0,.02,-.05)),(5.0,(-.06,.12,.12),'b'),(6.3,(-.02,-.05,.10)),(6.6,(.06,.14,-.14),'b'),(7.9,(.05,.12,-.10)),(8.6,(0,0,0)),(9,(0,0,0))),lid=.08)
def idd():
    HB=((-.50,-.36,.56),(.45,.40,.45,.5,.08,.4,.7),(.05,.55,.10)); FN=lambda c:((.52,-.50,-.10),(c,.06+.5*c,.08+.8*c,.14+c,.18,.3,.2),(-.2,.1,.25))
    sh=_idle('idd','devil',None,lid=.12,armL=Arm((1.0,RL,'rest',RH),(1.5,*HB,'b'),(2.5,*HB),(3.1,RL,'rest',RH)),armR=Arm((3.6,RR,'rest',RH),(4.1,*FN(0.),'b'),(4.5,*FN(1.1)),(4.9,*FN(0.)),(5.3,*FN(1.1)),(5.7,(.56,-.56,.02),'point',(-.15,.05,.15),'b'),(7.0,(.56,-.56,.02),'point',(-.15,.05,.15)),(7.8,RR,'rest',RH)),torso=Tr((0,(0,0,0)),(5.4,(0,0,0)),(5.8,(.19,0,-.05),'b'),(7.2,(.17,0,-.03)),(8.2,(0,0,0)),(9,(0,0,0))),head=Tr((0,(0,0,0)),(1.0,(0,0,0)),(1.5,(.04,.12,-.10),'b'),(1.85,(.20,.10,-.10),'b'),(2.5,(.02,.05,0)),(3.6,(-.02,-.10,.12)),(5.4,(.0,-.08,.08)),(5.8,(-.08,.12,-.16),'b'),(7.2,(-.06,.10,-.12)),(8.3,(0,0,0)),(9,(0,0,0)))); h=sh.ps[0].p.hat
    def fn(t,f): k=Tr((1.55,0),(1.85,1,'b'),(2.3,1),(2.6,0,'b'))(t); h.location=(0,HAT[1]+.05*k,HAT[2]+.19*k); h.rotation_euler=(-.09-.34*k,.07-.16*k,0); KI(h,'location',f); KI(h,'rotation_euler',f)
    sh.ex.append(fn); return sh
def idh(): TW=lambda z,r:((-.62,-.52,z),'two' if r else 'fist',(-.15,.1,.2)); GL=((.30,-.56,.40),(.35,1.2,1.3,1.4,.06,.7,.8),(-.3,-.35,-.5)); return _idle('idh','lux',None,lid=.12,armL=Arm((.5,RL,'rest',RH),(.95,*TW(-.10,0),'b'),(1.05,*TW(-.02,1),'o'),(2.9,*TW(-.02,1)),(3.4,RL,'rest',RH)),armR=Arm((4.2,RR,'rest',RH),(4.7,*GL,'b'),(5.5,*GL),(6.0,(.60,-.54,-.04),'open',(-.25,.1,.3),'b'),(7.4,(.60,-.54,-.04),'open',(-.25,.1,.3)),(8.2,RR,'rest',RH)),head=Tr((0,(0,0,0)),(.6,(0,0,0)),(1.1,(-.03,.13,.14),'b'),(2.9,(-.02,.10,.10)),(4.2,(0,-.05,-.05)),(4.75,(.17,.0,-.06),'b'),(5.4,(.15,.0,-.05)),(5.8,(-.12,.08,.10),'b'),(7.4,(-.06,.05,.08)),(8.4,(0,0,0)),(9,(0,0,0))))
def _re(name,kind,id,**k):
    sh=base(name,VO[id]['d']+.55); a=Actor(sh,kind).set(**k); kind=='lux' and a.p.glasses(); sh.li=lit(); film(sh,(0,'M'),(max(.95,VO[id]['d']*.52),'C',dict(w=.8))); sh.say(id,.2,a); sh.x(0,.1,'green'); return sh
clap=lambda q:(lambda t:((q*(.10+.16*abs(math.sin(t*9))),-.70,-.34),'open',(.1,q*0+.5,.9)))
def w1():
    sh=_re('w1','lux','w1',armL=lambda t:clap(-1)(t) if t<2.35 else Arm((2.35,*clap(-1)(2.35)),(2.75,(-.62,-.50,-.06),'open',(-.2,.1,.2)),(3.12,(-.60,-.54,.06),'fist',(-.35,.05,.1),'b'),(3.24,(-.52,-.78,-.62),'fist',(.35,.05,.1),'i'),(4.4,(-.52,-.78,-.62),'fist',(.35,.05,.1)))(t),armR=lambda t:clap(1)(t) if t<2.35 else Arm((2.35,*clap(1)(2.35)),(2.75,(.62,-.50,-.06),'open',(-.2,.1,.2)),(4.4,RR,'rest',RH))(t),head=Tr((0,(-.05,0,.1)),(1.0,(0,.12,-.12),'b'),(1.75,(-.04,-.06,.10),'b'),(2.8,(.0,.10,-.05)),(3.12,(-.10,.05,0)),(3.26,(.16,.0,.05),'b'),(4.3,(.05,.05,.05)))); sh.sfx(3.24,'stamp'); return sh
def w2(): return _re('w2','lux','w2',armL=Arm((.05,RL,'rest',RH),(.24,(-.60,-.5,-.10),'fist',(-.1,.1,.1),'b'),(.32,(-.60,-.5,.02),'three',(-.1,.1,.1),'o')),head=Tr((0,(.0,.12,.1)),(.9,(.0,.10,.08)),(1.15,(.10,-.12,-.08),'b')))
def w3(): return _re('w3','lux','w3',armR=((.60,-.5,.0),'open',(-.2,.1,.2)),head=Tr((0,(0,0,0)),(.5,(.05,-.12,.2),'b'),(1.2,(.03,-.10,.18)),(1.5,(-.05,.08,-.10),'b'),(1.75,(.08,.10,-.12),'b')))
def l1():
    H=((-.50,-.36,.56),(.45,.40,.45,.5,.08,.4,.7),(.05,.55,.10)); sh=_re('l1','devil','l1',armR=Arm((1.15,RR,'rest',RH),(1.45,(.60,-.52,-.02),'three',(-.1,.1,.1),'b'),(2.35,(.60,-.52,-.02),'three',(-.1,.1,.1)),(2.90,(.56,-.72,-.30),'point',(.75,.05,-.1),'b'),(4.2,(.56,-.72,-.30),'point',(.75,.05,-.1))),armL=Arm((.35,RL,'rest',RH),(.80,*H,'b'),(1.55,*H),(2.0,RL,'rest',RH)),head=Tr((0,(0,0,0)),(.7,(.03,.1,-.1),'b'),(.95,(.16,.1,-.1),'b'),(1.5,(.0,.06,-.05)),(2.6,(-.02,-.08,.05)),(2.95,(.14,.05,-.10),'b'))); h=sh.ps[0].p.hat
    def fn(t,f): k=Tr((.85,0),(1.12,1,'b'),(1.45,1),(1.75,0,'b'))(t); h.location=(0,HAT[1]+.05*k,HAT[2]+.19*k); h.rotation_euler=(-.09-.34*k,.07-.16*k,0); KI(h,'location',f); KI(h,'rotation_euler',f)
    sh.ex.append(fn); return sh
def l2():
    T=VO['l2']['d']+.45; sh=base('l2',T+2.0); a=Actor(sh,'devil'); b=Actor(sh,'clown'); lo=(0,.12,-2.3)
    a.set(armL=Arm((1.35,RL,'rest',RH),(1.72,(-.60,-.5,-.12),'fist',(-.1,.1,.1),'b'),(1.86,(-.60,-.5,-.02),'two',(-.1,.1,.1),'o'),(T-.1,(-.60,-.5,-.05),'two',(-.1,.1,.1)),(T+.28,*UPL,'b')),armR=Arm((1.85,RR,'rest',RH),(2.20,(.60,-.5,-.02),'zero',(-.1,.1,.1),'b'),(T-.05,(.60,-.5,-.04),'zero',(-.1,.1,.1)),(T+.30,*UPR,'b')),head=Tr((0,(0,-.1,.1)),(1.2,(.02,.10,-.08),'b'),(1.9,(.05,-.06,.05),'b'),(2.9,(-.04,.04,0)),(3.3,(.10,.10,-.08),'b'),(T,(0,-.05,.05)),(T+.30,(-.80,0,0),'b')),root=Tr((T+.34,(0,0,0)),(T+.78,lo,'i')),idle=Tr((T,1),(T+.2,0)))
    b.set(armL=Arm((T+1.12,*UPL),(T+1.36,(-.56,-.62,-.25),'open',(.6,.1,-.1)),(T+1.56,RL,'rest',RH)),armR=Arm((T+1.15,*UPR),(T+1.40,(.56,-.62,-.25),'open',(.6,.1,-.1)),(T+1.75,RR,'rest',RH)),root=Tr((T+.80,lo),(T+1.12,(0,0,0),'b')),head=Tr((T+.8,(-.80,0,0)),(T+1.10,(-.80,0,0)),(T+1.36,(.02,.05,-.05),'b')),lid=Tr((T+1.2,1),(T+1.3,.0,'s')),jaw=Tr((T+1.3,0),(T+1.42,.7,'b'),(T+2.0,.45)),idle=Tr((T+1.1,0),(T+1.4,1)))
    A,B=[[o for o in q.p.root.children_recursive if o.type!='EMPTY'] for q in (a,b)]
    def fn(t,f):
        for L,h in ((A,t>=T+.80),(B,t<T+.79)):
            for o in L:
                o.hide_render=h
                if f==1 or abs(t-T-.8)<.08: KI(o,'hide_render',f)
    sh.ex.append(fn); sh.li=lit(); film(sh,(0,'M'),(1.0,'C',dict(w=.8)),(1.80,'M',dict(w=.6)),(3.15,'C',dict(w=.8)),(T-.05,'M',dict(w=.5)),(T+1.30,'C',dict(how='punch',w=.3))); sh.say('l2',.2,a); sh.x(0,.1,'green'); sh.sfx(T+.02,'creak'); sh.sfx(T+.36,'down'); sh.sfx(T+.84,'gear'); sh.sfx(T+1.32,'clack'); sh.x(T+.76,T+.86,'neg'); return sh
def l3():
    sh=_re('l3','devil','l3',head=Tr((0,(.05,0,0)),(.4,(-.2,0,0),'b')),armL=((-.7,-.34,.10),'claw',(-.1,.3,.1)),armR=((.7,-.34,.10),'claw',(-.1,.3,.1))); spin(sh,sh.ps[0],.55,.8,'hat'); return sh
# --- пролог: пролёт через тёмный зал ---
import stunts as T
def bare(sh,y=0.,crown=True,keep=()):
    sh.plant=False   # вместо тумбы номер: прилавок, тумба и стойки убраны, вывеска висит позади
    b=sh.S.b; ar=set(sh.S.a.root.children_recursive)|set(sh.S.w.root.children_recursive if sh.S.w else ())|{o for r in keep for o in r.children_recursive}; cr=set(b.crown.children_recursive) if crown else set()
    for o in list(bpy.context.scene.objects):
        if o.type in ('LIGHT','CAMERA','EMPTY') or o in ar: continue
        if o not in cr or o.name.startswith(('post','pb','pole','brk')): o.hide_render=True
    b.root.location=(0,y,0)
def rig(sh,tr):   # свет ходит за артистом
    g=empty('svet'); [setattr(o,'parent',g) for o,_ in sh.S.K.values()]
    def fn(t,f): g.location=tr(t); KI(g,'location',f)
    sh.ex.append(fn); return g
def whiteout(sh,t0,t1):   # кадр уходит в белый свет
    m=bpy.data.materials.new('belo'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; l=nt.links.new; o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.97,.90,1); e.inputs[1].default_value=6; l(tr.outputs[0],mx.inputs[1]); l(e.outputs[0],mx.inputs[2]); l(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.cycles.emission_sampling='NONE'
    q=npmesh('belo',np.array([(-.2,-.2,-.03),(.2,-.2,-.03),(.2,.2,-.03),(-.2,.2,-.03)],float),np.array([[0,1,2,3]]),None,m,sh.S.c); q.visible_shadow=False
    def fn(t,f): v=mx.inputs[0]; v.default_value=min(1,max(0,(t-t0)/(t1-t0)))**2; KI(v,'default_value',f); q.hide_render=t<t0; KI(q,'hide_render',f)
    sh.ex.append(fn)
def burst(sh,n,t0,src,ms,sp=3.,size=.05,up=1.2,g=9.,box=(.05,.05,.05),floor=None,seed=5):   # россыпь кубиков, летят и падают
    rg=np.random.default_rng(seed); O=[]
    for i in range(n): o=prim('box','bst',ms[i%len(ms)],None,(0,0,-50),s=tuple(np.array(box)*rg.uniform(.6,1.4)),bevel=.004); d=rg.normal(0,1,3); d/=np.linalg.norm(d); d[2]=abs(d[2])*.8+up*rg.uniform(.5,1.1); O.append((o,d*sp*rg.uniform(.4,1.),rg.normal(0,7,3)))
    def fn(t,f):
        k=t-t0
        for o,v,w in O:
            u=max(0,k); z=src[2]+v[2]*u-g*u*u/2; st=floor is not None and z<floor
            if st: u=(v[2]+math.sqrt(max(0,v[2]**2+2*g*(src[2]-floor))))/g; z=floor
            o.location=(src[0]+v[0]*u,src[1]+v[1]*u,z); o.rotation_euler=tuple(w*u); KI(o,'location',f); KI(o,'rotation_euler',f)
            if f==1 or abs(k)<.06: o.hide_render=k<0; KI(o,'hide_render',f)
    sh.ex.append(fn)
# --- вступление ---
def in2():
    o=1.15; sh=base('in2',8.25); a=Actor(sh,'host'); W=(-.62,-.50,.10); KU=(-.56,-.70,.20); CM=lambda c:((.58,-.62,.02),(c,1.35,1.4,1.45,.05,1.1,1.0),(-.55,-.1,.2)); CO=lambda c:((.58,-.62,.02),(c,c*.9,c*.95,c,.10,.4,.4),(-.55,-.1,.2))
    a.set(head=Tr((0,(.22,.04,.10)),(.8,(.22,.04,.10)),(1.25,(-.06,0,0),'b'),(1.65,(-.05,0,0)),(1.85,(.05,.03,-.05),'b'),(2.3,(-.02,0,0)),(2.6,(.04,.16,.14),'b'),(3.15,(.02,.10,.10)),(3.42,(-.32,-.05,-.05),'b'),(4.15,(-.24,.06,.05)),(4.45,(.05,.12,-.12),'b'),(5.2,(.02,.08,-.06)),(5.6,(.07,-.12,-.16),'b'),(8.25,(.04,-.12,-.12))),lid=Tr((1.05,1),(1.2,.0),(5.3,.0),(5.5,.22)),idle=Tr((.8,.2),(1.4,1)),look=Tr((1.3,(-.35,0)),(1.45,(.35,0),'s'),(1.62,(0,0),'s'),(5.7,(0,0)),(5.8,(.30,.05),'s'),(6.5,(0,0),'s')),torso=Tr((1.4,(0,0,0)),(1.75,(.10,0,.06),'b'),(2.4,(.05,0,0)),(2.65,(.10,0,-.10),'b'),(3.25,(.04,0,0)),(3.45,(-.10,0,0),'b'),(4.2,(-.06,0,0)),(4.5,(.05,0,.06),'b'),(5.3,(.08,0,.04)),(5.75,(.20,0,.05),'b'),(7.9,(.20,0,.04)),(8.25,(.12,0,.03))),root=Tr((5.35,(0,0,0)),(5.75,(0,-.26,.03),'b'),(8.25,(0,-.26,.03))),
        armL=Arm((2.30,RL,'rest',RH),(2.58,W,'open',(-.25,.05,.55),'b'),(2.76,W,'open',(-.25,.05,-.25)),(2.94,W,'open',(-.25,.05,.55)),(3.12,W,'open',(-.25,.05,-.25)),(3.24,W,'open',(-.25,.05,.35)),(3.55,(-.22,-.58,-.50),'open',(.2,.6,1.0),'b'),(4.25,(-.22,-.58,-.48),'open',(.2,.6,1.0)),(4.7,RL,'rest',RH),(6.35,RL,'rest',RH),(6.75,KU,'fist',(-.35,.05,.1),'b'),(6.88,KU,'fist',(-.35,.05,.1)),(6.95,(-.53,-.80,.26),'fist',(.25,.05,.1),'s'),(7.05,KU,'fist',(-.35,.05,.1)),(7.13,(-.53,-.80,.26),'fist',(.25,.05,.1),'s'),(7.27,(-.58,-.66,.16),'fist',(-.35,.05,.1)),(7.65,(-.62,-.60,.02),'open',(-.25,.1,.3),'b')),
        armR=Arm((1.42,RR,'rest',RH),(1.74,(.60,-.56,-.02),'point',(-.1,.05,.15),'b'),(2.35,(.60,-.56,-.02),'point',(-.1,.05,.15)),(2.8,(.58,-.52,-.30),'open',(-.2,.1,.3)),(3.45,(.60,-.50,-.10),'point',(-.1,.05,.2),'b'),(4.15,(.60,-.50,-.08),'point',(-.1,.05,.2)),(4.42,*CO(.1),'b'),(4.62,*CO(1.25)),(4.82,*CO(.1)),(5.02,*CO(1.25)),(5.22,*CO(.1)),(5.65,(.58,-.52,-.22),'open',(-.25,.1,.35),'b'),(8.25,(.58,-.52,-.22),'open',(-.25,.1,.35))))
    L={k:Tr((.0,.0),(1.0,.0),(1.12,v)) for k,v in ON.items()}; L.update(lampL=1,lampR=flick(.15),ltr=lambda t:t-.55,neon=1,mir=Tr((.9,0),(1.0,1)),bulb=Tr((.24,0),(.25,1,'s')),key=Tr((.9,.05),(1.0,1,'s')),rimc=Tr((.9,.35),(1.0,1,'s')),tb=Tr((.24,.1),(.30,.75,'s')),tent=Tr((.9,.10),(1.2,.5))); sh.li=L
    sh.ex.append(lambda t,f: sh.S.v.__setitem__('wipe',(t-.2)*9)); film(sh,(0,'W',dict(to=(-.70,-8.4,.10,0,.15,.22,43),d=1.3,e='l')),(1.70,'M',dict(w=.8)),(3.30,'C',dict(w=.7)),(4.55,'M',dict(w=.8)),(5.65,(-.34,-3.75,.70,-.02,-.2,.58,42,1),dict(w=.9,to=(-.20,-3.05,.74,-.02,-.2,.62,42),d=2.5,e='l')))
    sh.sfx(.15,'relay'); [sh.sfx(.25+i*.1,'bulb') for i in range(9)]; sh.sfx(1.0,'relay'); sh.sfx(1.05,'gear'); sh.say('i2',o,a); [sh.sfx(q,'servo') for q in (1.45,2.35,5.4)]; [sh.sfx(q,'tuk') for q in (6.95,7.13)]; return sh
def in3():
    sh=base('in3',6.45); a=Actor(sh,'host',tri=True); a.inr='clown'; c=inner(a.p); o=3.0; a.set(head=Tr((0,(-.02,.0,.10)),(1.15,(.03,.0,-.10)),(1.45,(-.10,0,0),'b'),(2.9,(-.02,.02,.03)),(3.12,(.06,0,0),'o'),(3.40,(-.03,.06,-.42),'b'),(6.45,(-.03,.05,-.40))),split=Tr((1.20,0),(1.27,.035,'s'),(1.58,.52,'o'),(1.64,.54),(1.96,1,'b'),(2.84,1),(3.13,0,'i')),amp=1,lid=.12,torso=Tr((0,(.05,0,0)),(1.2,(.10,0,.0)),(3.1,(.08,0,0)),(3.42,(.10,0,-.12),'b')),armL=Arm((.45,RL,'rest',RH),(.90,(-.52,-.62,-.18),'fist',(-.2,.1,.4),'b'),(1.18,(-.50,-.66,-.14),'fist',(-.2,.1,.4)),(1.30,(-.52,-.62,-.10),'open',(-.2,.1,.2),'s'),(3.0,(-.54,-.60,-.12),'open',(-.2,.1,.2)),(3.3,RL,'rest',RH)),armR=Arm((3.12,RR,'rest',RH),(3.42,(.70,-.46,.06),'point',(-.15,.05,-.45),'b'),(6.45,(.70,-.46,.06),'point',(-.15,.05,-.45))))
    def fn(t,f):
        k=Tr((1.20,0),(1.33,.3,'s'),(1.62,1,'o'),(2.98,1),(3.13,0,'i'))(t); c.gl.data.energy=10*k*(1+.12*math.sin(t*37)); KI(c.gl.data,'energy',f); [(g.__setattr__('scale',(max(.001,k),)*3),KI(g,'scale',f)) for g in c.gears]
        y_=a.y2 if 1.4<t<3.05 else a.y2*0; c.setjaw(float(y_[0]),f); e=mimic.vec('evil'); e[:16]+=(a.m[:16]-e[:16])*.55*k; e[mimic.IX['pucker']]=y_[2]; e[mimic.IX['press']]=y_[3]; e[mimic.IX['funnel']]=.8*y_[5]; e[mimic.IX['smileR']]+=y_[1]; e[mimic.IX['smileL']]+=y_[1]; c.face(e,f); c.lid(.0,f); c.look(.0,0,f)
        for i,g in enumerate(c.gears): g.rotation_euler=(PI/2,0,(-1)**i*t*1.6); KI(g,'rotation_euler',f)
    sh.ex.append(fn)
    # скелет прошлого гостя в третьем ряду
    from arena import seat,EMPTY; q=sh.S.a.root.matrix_world.translation if 0 else Vector((0,-2.2,-3.17)); P=q+Vector(seat(*EMPTY)); g=empty('mesto',None,P+Vector((0,0,.42)),(0,0,2*PI-EMPTY[1]),(.92,)*3); T.chair(empty('kr',g,(0,0,0),(0,0,PI))); sp=empty('skel',g,(0,-.10,1.24)); bm=mat('kost',(.66,.57,.40),.42,coat=.35,bump=.14,bscale=26,sss=.05); grime(bm,(.10,.055,.025),.75,5); S=T.Skel(sp,bm)
    ht=mat('kolp',(.42,.010,.016),.45,coat=.3); hp_=empty('kolp',S.hs,(.05,.03,.43),(.06,.22,0)); lathe('kolp',[(.21,0),(.215,.012),(.0,.52)],ht,hp_,40); [prim('sph','kp',mat('creamd'),hp_,(.215*(1-z/.52)*math.sin(b),-.215*(1-z/.52)*math.cos(b),z),r=.022,u=12,v=8) for z in (.10,.22,.34) for b in np.linspace(-1.4,1.4,4)]; prim('sph','kp2',mat('butter',(.80,.50,.09),.4),hp_,(0,0,.53),r=.05)
    tk=ticket(empty('bil',S.body,(.50,-.62,-.60),(1.1,0,.1)),.55); w0=[tuple(k.location) for k in tk]; web=mat('pautina',(.45,.45,.42),.8); A=Acc(); [A.tube(web,[(.02+.44*u,.02-.05*u,.30-.42*u-.10*math.sin(PI*u)*(1+.4*i)) for u in np.linspace(0,1,10)],.0022,4) for i in range(4)]; A.out(S.body,'web')
    v0=P+Vector((0,.35,2.05)); ls=light('spm','SPOT',tuple(v0+Vector((.5,1.6,4.2))),0,(1,.80,.52),.12,aim=tuple(v0+Vector((0,-.3,-.5))),spot=.42); lr=light('spr','AREA',tuple(v0+Vector((-1.6,-1.2,1.0))),0,(.30,.75,1),.6,aim=tuple(v0)); lf=light('spf','AREA',tuple(v0+Vector((1.0,2.6,.2))),0,(1,.45,.20),.8,aim=tuple(v0))
    def sk(t,f):
        on=t>3.5; e=Tr((3.66,.0),(3.74,1,'s'),(3.82,.2,'s'),(3.88,1,'s'),(6.18,1),(6.24,.15,'s'),(6.30,.8,'s'),(6.36,0,'s'))(t) if on else 0
        for l_,k in ((ls,1500),(lr,110),(lf,60)): l_.data.energy=k*e; KI(l_.data,'energy',f)
        j=.30*abs(math.sin((t-5.1)*13)) if 5.10<t<5.74 else Tr((5.76,0),(5.84,.36,'o'),(5.98,0,'i'))(t); S.jaw.rotation_euler=(j,0,0); KI(S.jaw,'rotation_euler',f); S.hs.rotation_euler=(Tr((3.5,.30),(4.60,.30),(4.86,-.06,'b'))(t),Tr((5.7,.10),(5.9,-.16,'b'))(t),Tr((3.5,-.42),(4.60,-.42),(4.86,.10,'b'))(t)+.03*math.sin(t*40)*(5.10<t<5.74)); KI(S.hs,'rotation_euler',f)
    zal,kul=sh.S.a.root.children_recursive,sh.S.w.root.children_recursive
    def gde(t,f):
        q=t+.004>=3.68
        for L,h in ((zal,not q),(kul,q)):
            for o in L:
                if o.type!='EMPTY': o.hide_render=h; (f==1 or abs(t-3.68)<.06) and KI(o,'hide_render',f)
    sh.ex.append(gde); sh.ex.append(sk); sh.cu=False; sh.li=dict(DARK,rim=.22); c0=v0+Vector((.75,3.5,.18)); c1=v0+Vector((.45,2.75,.08)); aim=v0+Vector((0,0,-.10)); film(sh,(0,'M'),(1.02,(-.42,-4.1,.76,0,0,.74,60,1),dict(w=.7,to=(-.08,-2.20,.76,0,0,.715,30),d=1.15)),(3.12,(-.62,-5.0,.52,.10,0,.62,44),dict(how='punch',w=.34)),(3.68,(*c0,*aim,40),dict(how='whip',w=.40,s=1,to=(*c1,*aim,42),d=2.6)))
    sh.say('i3',.25,a); sh.sfx(.6,'servo'); sh.sfx(1.22,'gear','clack'); sh.sfx(1.34,'servo'); sh.sfx(1.60,'clack'); sh.sfx(1.92,'tuk'); sh.sfx(2.86,'servo'); sh.sfx(3.10,'clack'); sh.sfx(3.72,'relay'); sh.sfx(4.6,'creak'); [sh.sfx(5.12+.12*i,'clack') for i in range(5)]; t0=1.22
    sh.x(t0-.02,t0+.05,'neg'); return sh   # одна вспышка: дальше видно, как маска расходится на три части
def in5():
    sh=base('in5',7.7); a=Actor(sh,'clown'); g=tray(a.p.body); tk=ticket(g,1.0); o=.35; pop=[1.50,2.01,2.67,3.04]; PX=[-.154,.165,-.165,.149]
    def fn(t,f):
        y=Tr((.0,-.6),(.5,0,'b'))(t); g.location=(.06,-.80,-.30+y); g.rotation_euler=(1.02+.05*math.sin(t*1.7),.12*math.sin(t*1.1),-.10); KI(g,'location',f); KI(g,'rotation_euler',f)
        jn=Tr((4.94,1),(5.36,0,'i'))(t)
        for i,k in enumerate(tk):
            t1=pop[i]; h=Tr((t1,0),(t1+.14,.16),(t1+.30,0,'i'))(t); X=[-.28,.30,-.30,.27][i]*jn; Y=[.02,.05,-.03,-.02][i]*jn; k.location=(X*.55,Y,.03+h); k.rotation_euler=(0,0,[.35,-.4,.5,-.3][i]*jn); k.scale=(.88,)*3; KI(k,'location',f); KI(k,'rotation_euler',f)
        # правая кисть держит поднос снизу за край, большой палец снаружи у бортика; левая тычет в куски, но подноса не касается
        M=Matrix.Translation(g.location)@g.rotation_euler.to_matrix().to_4x4(); R=Matrix(((0,0,-1,.815),(1,0,0,-.02),(0,-1,0,-.062),(0,0,0,1))); a.p.grip(1,M@R,1.,f,thumb=((-.25,-.95,.18),(-.05,-1.,.0)),fing=(.10,.08,.10,.14))
        w=Tr((1.02,0),(1.36,1),(3.45,1),(3.80,0))(t)
        if w>0:
            tx=Tr((1.4,PX[0]),*[(pop[i]-.02,PX[i],'b') for i in range(4)])(t); tap=sum(math.exp(-((t-q+.02)/.055)**2) for q in pop); d=Vector((.62,-.62,-.44)).normalized(); up=Vector((0,0,1)); up=(up-d*up.dot(d)).normalized(); x=up.cross(d); B=Matrix((x,up,d)).transposed(); tip=Vector((tx-.02,.10,.20-.075*tap)); q=tip-B@Vector((.080*1.21,0,.447*1.21)); a.p.grip(0,M@(Matrix.Translation(q)@B.to_4x4()),w,f)
    he=glow('hotg',(1,.05,.015),0); eg=prim('sph','ge',he,a.p.eyes[0],(0,-.014,0),r=.060); el=light('gl','POINT',(-.13,-.46,.07),0,(1,.05,.02),.05,p=a.p.hs)
    def ef(t,f): k=Tr((6.48,0),(6.56,1,'o'),(6.64,.35),(6.76,1.25,'o'),(7.05,1.0),(7.22,0))(t); em(he,26*k,f); el.data.energy=7*k; KI(el.data,'energy',f); eg.scale=(max(.001,k>0),)*3; KI(eg,'scale',f)
    sh.ex.append(ef); sh.sfx(6.50,'gear')
    sh.ex.append(fn); a.set(head=Tr((0,(.02,0,.12)),(1.0,(.0,.05,-.05)),(1.35,(.16,.04,-.04),'b'),(3.2,(.18,0,.06)),(3.85,(-.02,-.10,.08),'b'),(4.85,(.0,-.06,.04)),(5.2,(.16,.02,.0),'b'),(5.6,(-.02,.08,-.06),'b'),(6.45,(.02,-.06,.04)),(6.62,(.14,0,0),'b'),(7.2,(.10,0,.02)),(7.7,(0,0,-2.2),'i')),lid=.05,look=Tr((1.2,(0,0)),(1.3,(.05,-.45),'s'),(3.4,(0,0),'s'),(4.8,(0,0)),(4.9,(.05,-.40),'s'),(5.5,(0,0),'s')),torso=(.03,0,0),armR=((.72,-.66,-.40),'open',(.5,-.2,-.7)),armL=Arm((0,(-.60,-.50,-.05),'open',(-.2,.0,.25)),(1.0,(-.58,-.55,-.0),'open',(-.2,.1,.2)),(1.32,(-.55,-.60,.02),'point',(.6,0,.2),'b'),(3.5,(-.55,-.60,.02),'point',(.6,0,.2)),(3.95,(-.60,-.52,.05),'point',(-.1,.05,.1),'b'),(7.7,(-.60,-.52,.03),'point',(-.1,.05,.1))))
    dm=Tr((6.45,1),(6.48,.06,'s'),(7.14,.06),(7.18,1,'s')); sh.li={k:(lambda t,v=v:v*dm(t)) for k,v in dict(DARK,low=.7,key=1).items()}; sh.li['rimc']=Tr((6.45,1.1),(6.48,.40,'s'),(7.14,.4),(7.18,1.1,'s')); sh.sfx(6.45,'relay'); sh.sfx(7.16,'relay','whoosh'); film(sh,(0,'M'),(1.18,'T',dict(w=.8)),(4.15,(-.40,-3.75,.72,.02,-.22,.34,40,1),dict(w=1.0)),(5.85,'C',dict(w=.8)),(7.17,'M',dict(how='punch',w=.34))); sh.say('i4',o,a); [sh.sfx(q,'pop') for q in pop]; sh.sfx(5.36,'clack'); return sh
def in7():   # объявление: зал ищут прожекторы, камера обходит клоуна из-за спины, имя, темнота, дробь, удар
    o=9.35; D_=14.0; sh=base('in7',D_); UPa=lambda q,z=.42:((q*.80,-.25,z),'open',(-.1,.3,.1)); BR=((-.20,-.60,-.34),'flat',(.2,.6,1.05)); RUB=lambda q,k:((q*.12,-.70,-.26+k),'flat',(.1,.55,.95))
    a=Actor(sh,'clown').set(head=Tr((0,(.34,0,.1)),(.45,(.30,0,.1)),(.95,(-.04,.06,.14),'b'),(1.9,(.04,-.05,-.16)),(2.7,(-.06,.04,.05),'b'),(4.6,(.02,.0,.02)),(4.92,(-.24,0,0),'b'),(6.2,(-.18,.05,.06)),(6.62,(.14,-.10,.12),'b'),(7.9,(.12,.08,-.10)),(8.4,(.0,.0,.0)),(8.72,(-.10,.03,.0),'b'),(9.12,(.40,0,0)),(o,(.44,0,0)),(o+.16,(-.24,0,0),'b'),(o+1.4,(-.08,.0,.0)),(D_,(-.05,.05,.0))),lift=Tr((o,0),(o+.2,.16,'b')),lid=Tr((0,.12),(8.9,.12),(9.05,1),(o,1),(o+.05,-.1,'s')),jaw=Tr((o,0),(o+.1,1,'s'),(o+.40,.7),(o+.8,0)),torso=Tr((6.2,(0,0,0)),(6.6,(.14,0,.04),'b'),(8.3,(.12,0,-.03)),(9.1,(.16,0,0)),(o,(.18,0,0)),(o+.2,(-.06,0,0),'b')),
        armL=Arm((1.95,RL,'rest',RH),(2.45,*BR,'b'),(4.5,*BR),(4.92,*UPa(-1),'b'),(6.1,*UPa(-1,.38)),(6.65,*RUB(-1,0),'b'),(7.0,*RUB(-1,.05)),(7.35,*RUB(-1,-.02)),(7.7,*RUB(-1,.05)),(8.1,*RUB(-1,0)),(8.6,(-.62,-.50,.05),'open',(-.2,.1,.2),'b'),(9.1,(RL[0],RL[1]-.06,RL[2]+.24),'fist',RH),(o,(RL[0],RL[1]-.06,RL[2]+.24),'fist',RH),(o+.2,*UPa(-1),'b'),(D_,*UPa(-1,.38))),
        armR=Arm((.40,RR,'rest',RH),(.90,(.82,-.28,.06),'open',(-.1,.25,.3),'b'),(1.95,(.84,-.30,.10),'open',(-.1,.25,.35)),(2.5,RR,'rest',RH),(4.6,RR,'rest',RH),(4.96,*UPa(1),'b'),(6.1,*UPa(1,.38)),(6.70,(.12,-.60,-.36),'flat',(.1,.55,.95),'b'),(7.05,(.12,-.60,-.41),'flat',(.1,.55,.95)),(7.4,(.12,-.60,-.34),'flat',(.1,.55,.95)),(7.75,(.12,-.60,-.41),'flat',(.1,.55,.95)),(8.1,(.12,-.60,-.36),'flat',(.1,.55,.95)),(8.6,(.62,-.50,.05),'open',(-.2,.1,.2),'b'),(9.1,(RR[0],RR[1]-.06,RR[2]+.24),'fist',RH),(o,(RR[0],RR[1]-.06,RR[2]+.24),'fist',RH),(o+.2,*UPa(1),'b'),(D_,*UPa(1,.38))))
    p=lambda v,r=0: (lambda t: 0 if t<o else v*(1-r+r*(1 if int((t-o)*FPS/5)%2 else .35))*(1-.22+.22*beat(t,o,105.,5.))); fl=lambda t: (.45 if t<o+1.2 else .12); pre=lambda v,*k:(lambda tr,b:lambda t:tr(t) if t<o else b(t))(Tr(*k,(9.0,k[-1][1]),(9.05,0,'s')),p(v))
    sh.li=dict(flood=lambda t: 0 if t<o else (1 if int((t-o)*FPS/5)%2 else .35)*fl(t),key=pre(1.0,(1.5,0),(3.2,.10),(4.84,.12),(4.88,.42,'s'),(6.3,.42),(6.7,.22)),fill=pre(1,(0,.10),(2.5,.35),(4.84,.35),(4.88,.9,'s'),(6.3,.9),(6.7,.45)),rim=pre(1.3,(0,.0),(.5,.55),(4.84,.55),(4.88,1.2,'s'),(6.3,1.2),(6.7,.6)),rimc=pre(1.,(0,.0),(.5,.75),(4.84,.75),(4.88,1.2,'s'),(6.3,1.2),(6.7,.8)),low=pre(.6,(0,.05),(2.5,.30),(6.3,.3),(6.7,.75)),bulb=p(1.2),neon=p(1.3,.4),lampL=p(1),lampR=p(1),mir=p(1),cab=p(.6),mq=p(1),white=lambda t: max(0,1-(t-o)/.16)*1.0 if t>=o else 0,tent=Tr((0,.12),(1.5,.30),(4.6,.24),(4.9,.16),(9.0,.12),(9.05,.0,'s'),(o,.0),(o+.12,.95,'o')),tb=Tr((0,.10),(9.0,.10),(9.05,0,'s'),(o,0),(o+.10,1.1,'s')))
    C0=(-.05,-.2,.45); A_=[Tr((0,(7.5,-19.,-.6)),(1.6,(-6.5,-20.,-1.0)),(3.2,(5.0,-18.,-.8)),(4.2,(-2.5,-12.,-2.0)),(4.86,C0),(6.4,C0),(7.6,(-7.,-19.,.5)),(9.0,(8.,-20.,-.5)),(9.4,(-8.,-20.,1.)),(11.,(7.,-19.,1.)),(12.6,(-7.,-19.,0.)),(D_,(5.,-19.,.6))),Tr((0,(-8.,-20.,.2)),(1.5,(6.5,-18.,-.9)),(3.0,(-5.5,-19.,-.4)),(4.2,(3.0,-11.,-2.2)),(4.86,C0),(6.4,C0),(7.4,(6.,-18.,-.6)),(9.0,(-8.,-19.,.4)),(9.4,(8.,-20.,1.)),(11.,(-7.,-19.,.6)),(12.6,(8.,-20.,.8)),(D_,(-5.,-19.,.2)))]
    n1=Tr((0,1),(4.80,1),(4.84,0,'s'),(6.35,0),(6.8,1)); on=lambda t:(1 if t<6.4 else Tr((6.4,1),(6.8,.35),(9.0,.35),(9.05,0,'s'),(o,0),(o+.02,1,'s'))(t)); search(sh,A_,[on,on],lambda t:.10+.90*Tr((3.8,1),(4.7,0),(6.4,0),(7.0,1))(t),lambda t:1-.55*(1-n1(t)))
    beams(sh,p(1)); confetti(sh,150,o); film(sh,(0,(1.15,3.3,1.10,0,.0,.60,30,1),dict(to=(.75,2.9,.92,0,0,.62,30),d=1.8,e='l')),(3.15,(-.70,-4.9,.34,0,0,.62,42,1),dict(w=3.0)),(4.86,(-.22,-3.0,.36,0,0,.74,42,1),dict(how='punch',w=.36)),(6.65,(.34,-3.5,.84,0,-.05,.70,46,1),dict(w=1.1,to=(.08,-2.2,.80,0,0,.78,48),d=2.3,e='i')),(o,'W',dict(how='cut')),(o+1.75,(-6.6,-17.5,3.4,0,1.5,1.2,25),dict(w=1.5,to=(-5.0,-15.2,2.6,0,1.5,1.0,26),d=1.9)),(o+3.85,'M',dict(w=1.3)))
    sh.sfx(0,'murmur'); sh.sfx(.05,'relay'); sh.say('i6',.5,a); sh.sfx(4.84,'relay','boom2'); sh.sfx(5.9,'crowd'); sh.sfx(6.55,'relay'); sh.sfx(6.6,'roll'); sh.sfx(8.0,'riser'); sh.sfx(9.02,'relay'); sh.sfx(o,'boom','steam','crowd'); sh.sfx(o+1.35,'whoosh'); sh.x(o+.12,o+.2,'neg'); sh.x(o+BAR,o+BAR+.08,'neg'); return sh
# --- гильотина: вертикальная рама, скошенный нож с грузом, колодка из двух половин с отверстиями для шеи и рук ---
def plaha(sh,a):
    p=a.p; bare(sh,2.9,keep=(p.root,)); g=empty('gil',None,(0,.72,.31)); G=T.guillotine(g,sh.S.a.bm,floor=-3.48); T.salad(empty('stol',None,(0,-.75,0)),-.62)
    p.root.rotation_euler=(PI/2,0,0); p.elb=(.25,-1.,.1); p.neck.rotation_euler=(-PI/2,0,0); p.neck.location=(0,-.172,.59); p.nc.parent=p.body; p.nc.location=(0,.04,.03); p.nk.hide_render=True; nm=p.nc.material_slots[0].material; br=mat('brass')
    prim('cyl','nex1',nm,p.body,(0,.04,.128),r=.166,h=.105); prim('cyl','nexd',br,p.body,(0,.04,.182),r=.150,h=.006); prim('cyl','nex2',nm,p.neck,(0,.220,.212),(PI/2,0,0),r=.166,h=.33); prim('cyl','nexe',br,p.neck,(0,.387,.212),(PI/2,0,0),r=.150,h=.006); G['legs']=T.Legs(p); return G
HOL=lambda q:(q*.517,.04,.13)   # запястья в отверстиях колодки
GW=(-2.9,-9.4,1.0,0,.4,.72,36); GM=(-1.5,-5.9,.85,0,-.1,.22,38)
def kick(L,t,f,k=1.):   # ноги дрыгаются на лавке
    u=lambda ph:.18+.42*k*max(0,math.sin(t*5.2+ph)); L.pose((.02,.10,u(0),-.5),(.02,.10,u(2.4),-.5),f)
def guil1():
    D_=11.75; sh=base('guil1',10.7); sh.mp=[(0,0),(1.0,.55),(1.55,1.10),(2.3,1.9),(4.4,4.3),(7.2,7.2),(8.28,7.45),(9.85,10.86),(10.7,11.71)]; a=Actor(sh,'clown'); G=plaha(sh,a); o2=4.9; sl=o2+5.96
    def fn(t,f):
        z=Tr((4.62,1.55),(5.0,1.75),(5.45,1.75),(5.85,2.10),(6.4,2.10),(7.0,2.55))(sh.nt(t)) if t<8 else Tr((sl,2.55),(sl+.13,.42,'i'),(sl+.19,.47),(sl+.25,.42))(t)+(.008*math.sin(t*70) if 7.6<t<sl else 0); G['fall'](z,f)
        G['up'].location=(0,0,Tr((.85,.66),(1.10,0,'i'),(1.18,.05),(1.26,0))(t)); KI(G['up'],'location',f); kick(G['legs'],t,f,Tr((0,.5),(7.4,.5),(7.8,1.3),(sl,1.6),(sl+.1,0,'s'))(t))
    sh.ex.append(fn); H=lambda *k:Arm(*k)
    a.set(root=(0,.756,.242),lid=Tr((7.4,.1),(7.55,-.1,'s')),look=Tr((2.2,(0,0)),(2.35,(.10,.30),'s'),(3.7,(0,0),'s'),(7.9,(0,0)),(8.0,(0,-.45),'s'),(9.0,(.35,0),'s'),(9.6,(0,0),'s'),(10.3,(-.10,.30),'s')),head=Tr((0,(0,0,.12)),(1.05,(0,0,.1)),(1.15,(.10,0,.05),'b'),(1.7,(0,.06,-.08)),(2.3,(-.20,.05,.20),'b'),(3.7,(-.16,0,.10)),(4.2,(.02,-.10,-.10),'b'),(5.0,(.0,.05,.0)),(6.2,(.0,-.12,.12),'b'),(7.7,(.14,.06,0),'b'),(9.0,(.10,-.08,.10)),(10.2,(-.12,.05,-.12),'b'),(D_,(-.12,.05,-.1))),
        armL=H((0,HOL(-1),'open',(0,0,.0)),(1.0,HOL(-1),'open',(0,0,0)),(1.2,HOL(-1),'claw',(0,0,.1),'b'),(1.7,HOL(-1),'rest',(0,0,0)),(1.95,HOL(-1),'point',(0,0,0),'b'),(3.4,HOL(-1),'point',(0,0,0)),(3.7,HOL(-1),'rest',(.2,0,0)),(5.2,HOL(-1),'open',(-.2,0,.2),'b'),(7.5,HOL(-1),'open',(-.1,0,0)),(7.9,HOL(-1),'fist',(.1,0,0),'b'),(8.2,HOL(-1),'open',(-.2,0,0)),(8.5,HOL(-1),'fist',(.1,0,0),'b'),(9.2,HOL(-1),'point',(.0,0,-.2),'b'),(10.4,HOL(-1),'claw',(-.1,0,0),'b'),(sl,HOL(-1),'open',(-.3,0,.2))),
        armR=H((0,HOL(1),'open',(0,0,.0)),(1.0,HOL(1),'open',(0,0,0)),(1.2,HOL(1),'claw',(0,0,.1),'b'),(1.9,HOL(1),'rest',(0,0,0)),(3.0,HOL(1),'open',(-.1,0,0),'b'),(3.7,HOL(1),'rest',(.2,0,0)),(6.3,HOL(1),'two',(-.2,0,0),'b'),(7.5,HOL(1),'two',(-.1,0,0)),(8.0,HOL(1),'fist',(.1,0,0),'b'),(8.35,HOL(1),'open',(-.2,0,0)),(8.65,HOL(1),'fist',(.1,0,0),'b'),(9.4,HOL(1),'claw',(.0,0,0),'b'),(sl,HOL(1),'open',(-.3,0,.2))))
    dk=lambda v,k:Tr((7.45,v),(7.55,v*k,'s')); L=lit(low=.8,cab=.6); sh.li={k:dk(v,.35 if k in ('bulb','neon','tent','tb','mq') else .85) for k,v in L.items()}
    film(sh,(0,GW,dict(to=(-2.2,-8.4,.95,0,.3,.72,36),d=1.4,e='l')),(1.62,(-.62,-4.3,.80,0,0,.60,42),dict(how='punch',w=.40)),(4.55,(-1.9,-6.9,.95,0,.45,1.30,36),dict(w=1.5,to=(-1.3,-6.7,1.25,0,.45,1.75,36),d=1.9)),(6.75,(-.36,-3.15,.74,0,0,.70,42),dict(w=1.1)),(8.30,GM,dict(how='punch',w=.34)),(8.98,(-5.6,-3.9,1.15,0,1.2,.75,36),dict(w=.75)),(9.58,(-.9,-7.9,1.6,0,.4,1.50,36),dict(w=.5,to=(-.35,-4.9,.95,0,.35,1.05,31),d=1.0,e='i'))); sh.say('g1',.3,a); sh.sfx(1.10,'clack'); [sh.sfx(q,'creak',new=True) for q in (4.62,5.45,6.4)]; sh.sfx(7.0,'shing',new=True); sh.sfx(7.45,'relay'); sh.sfx(9.2,'riser'); sh.sfx(sl+.02,'shing'); sh.sfx(sl+.12,'chop'); sh.x(sl+.13,sl+.30,'neg'); return sh
def helix(p,m,n=7,r=.11): return tube('spr',[(r*math.cos(i/10*2*PI),r*math.sin(i/10*2*PI),i/(n*10)) for i in range(n*10+1)],.016,m,p,res=2)
def guil2():
    sh=base('guil2',7.6); a=Actor(sh,'clown'); G=plaha(sh,a); p=a.p; G['fall'](.42); T0=1.45; g=empty('prz',None,(0,.60,.31)); g.rotation_mode='QUATERNION'; sp=helix(g,mat('steel2',(.50,.56,.60),.16,1.),9,.135); S0=Vector((0,.60,.31))
    Nw=Tr((0,(0,.128,.056)),(T0,(0,.128,.056)),(T0+1.15,(0,-.62,-.26),'e'),(6.05,(0,-.62,-.25)),(6.5,(0,-.70,-.08),'b'),(7.6,(0,-.70,-.08)))
    def fn(t,f):
        n=np.array(Nw(t),float); k=1 if T0+.8<t<6.3 else 0; n=n+[.10*math.sin(t*3.1)*k,.02*math.sin(t*4)*k,.030*math.sin(t*5.7)*k]; p.neck.location=(n[0]/1.2,(n[2]-.262)/1.2,(.836-n[1])/1.2); KI(p.neck,'location',f)
        B=Vector(n)+Vector((0,.46,.254)); d=B-S0; L=max(.012,d.length); g.rotation_quaternion=(d if d.length>.03 else Vector((0,-1,-.1))).to_track_quat('Z','Y'); g.scale=(1,1,L); KI(g,'rotation_quaternion',f); KI(g,'scale',f); sp.hide_render=t<T0; KI(sp,'hide_render',f); kick(G['legs'],t,f,Tr((T0,0),(T0+.4,0),(2.2,1.0),(6,1.0))(t))
        # руки отдельно: падают на стол и ползут к салату на пальцах
        for i,q in enumerate((-1,1)):
            u=t-T0-.10*i; hp_=Tr((0,(q*.62,.68,.31)),(.40,(q*.98,-.12,-.555),'i'),(.55,(q*1.0,-.16,-.47)),(.68,(q*1.0,-.18,-.555),'i'),(1.15,(q*1.0,-.18,-.555)),(3.0,(q*.80,-.62,-.555)),(3.25,(q*1.08,-.22,-.30),'o'),(3.5,(q*1.16,-.05,-.555),'i'),(4.4,(q*1.16,-.05,-.555)),(4.9,(q*1.0,-.30,-.555)))(max(0,u)) if u>0 else (q*.62,.66,.31)
            w=np.array(hp_,float); gait=1.15<u<3.0 or 4.4<u<4.9; w[2]+=.035*abs(math.sin(t*9+i*1.5)) if gait else 0; to=Vector((q*.35-w[0],-1.0-w[1],0)).normalized() if u>.35 else Vector((0,-1,0)); to=Vector((0,-1,0)).lerp(to,min(1,max(0,(u-.35)/.4))).normalized(); up=Vector((0,0,1)); pt=.22 if u>.4 else 0; z=(to*math.cos(pt)-up*math.sin(pt)).normalized(); y=(up*math.cos(pt)+to*math.sin(pt)).normalized(); x=y.cross(z); bd=lambda v:Vector((v.x,v.z,-v.y)); R_=Matrix((bd(x),bd(y),bd(z))).transposed(); p.free(i,(w[0]/1.2,(w[2]-.262)/1.2,(.836-w[1])/1.2),R_.to_quaternion(),f)
    sh.ex.append(fn); cr=lambda i,q:(lambda t:(HOL(q),(np.array([.30+.34*math.sin(t*9+j*1.7+i) for j in range(4)]+[.16,.3,.4]) if (T0+1.1<t<T0+3.05 or t>T0+4.4) else hp('rest' if t<T0 else (.12,.10,.12,.16,.22,.3,.2))),(0,0,0)))
    ms=[mat('s%d'%i) for i in range(5)]; burst(sh,46,T0+.42,(0,-.89,-.22),ms,2.6,floor=-.585,g=8.,seed=9)
    a.set(root=(0,.756,.242),off=(0,0),idle=Tr((1.4,.0),(2.2,1)),lid=Tr((0,-.05),(1.3,-.05),(2.2,.05)),lid2=Tr((0,-.05),(.70,-.05),(.75,1,'s'),(.95,-.05,'s')),head=Tr((0,(0,0,0)),(1.0,(0,0,0)),(1.35,(.02,.16,.0)),(1.75,(.35,-.1,0),'b'),(2.3,(-.06,.08,.0),'b'),(4.4,(.0,-.12,.10)),(4.7,(.06,.10,-.22),'b'),(5.5,(.04,.12,.22),'b'),(6.2,(0,.05,0)),(6.5,(-.08,0,0))),jaw=Tr((6.35,0),(6.6,1.0,'b')),armL=cr(0,-1),armR=cr(1,1)); sh.li=lit(low=.7,cab=.6)
    film(sh,(0,(-.36,-3.15,.74,0,0,.70,42)),(1.46,(-2.1,-7.2,1.05,0,-.2,.10,38),dict(how='punch',w=.40)),(3.30,(-1.9,-4.6,.45,0,-.5,.12,42),dict(w=.9,to=(.3,-4.8,.70,0,-.5,.12,42),d=1.2)),(4.62,(1.5,-5.9,1.05,0,-.5,-.08,38),dict(w=.8)),(6.28,(-.1,-5.6,.72,0,-.8,.33,38),dict(w=.7,to=(0,-1.13,.17,0,0,.19,28),d=1.2,e='i'))); sh.sfx(.72,'click'); sh.sfx(1.5,'boing'); sh.sfx(T0+.42,'slap'); sh.sfx(T0+.5,'tick'); [sh.sfx(2.7+.35*i,'tick') for i in range(5)]; sh.say('g3',2.2,a); sh.say('g4',4.55,a); sh.sfx(4.75,'pop'); sh.sfx(6.5,'whoosh'); return sh
# --- гроб: стоит, закрывается, падает плашмя, улетает по полу ---
PIV=Vector((0,.71,-3.15))
def grob(sh):
    piv=empty('oporа',None,PIV); g=empty('grob',piv,(0,-.63,3.10)); return piv,T.coffin(g)
RLb=(-.34,-.42,-.72); RRb=(.38,-.40,-.76)
def cof1():
    D_=8.35; sh=base('cof1',D_); bare(sh,3.4); sh.lift=1.9; a=Actor(sh,'devil'); piv,C=grob(sh); tc,ts,tf=5.30,5.87,6.50; lp_=[o for o in a.p.root.children_recursive if o.type!='EMPTY']; st=[C['stamp']]+[c for c in C['stamp'].children]
    ga=Tr((0,1),(tc-.6,1),(tc,0,'i')); th=Tr((tf,0),(tf+.18,.03),(tf+.80,1,'i'),(tf+.92,.965,'o'),(tf+1.04,1,'i'),(tf+1.10,.992,'o'),(tf+1.16,1,'i'))
    def fn(t,f):
        C['lid'](ga(t),f); k=Tr((ts-.07,2.6),(ts+.06,1,'i'))(t); s=C['stamp']; s.scale=(k,)*3; KI(s,'scale',f)
        for c in s.children: c.hide_render=t<ts-.07; KI(c,'hide_render',f)
        piv.rotation_euler=(-PI/2*th(t)+(.012*math.sin(t*50) if ts<t<ts+.25 else 0),0,0); KI(piv,'rotation_euler',f)
    sh.ex.append(fn); spin(sh,a,.0,.75,'palm')
    def hd(t,f):   # крышка закрылась: чёрта больше не видно
        if t>=tc+.02:
            for o in lp_: o.hide_render=True
        for o in lp_:
            if f==1 or t>tc-.08: KI(o,'hide_render',f)   # после закрытия всегда: разворот пишет видимость шляпы на каждом кадре
    sh.ex.append(hd)
    a.set(head=Tr((0,(0,0,.1)),(2.3,(.02,.0,-.1)),(2.7,(-.05,.12,.15),'b'),(3.8,(0,.05,.0)),(4.3,(-.14,0,0),'b'),(5,(-.10,0,.0))),look=Tr((2.5,(0,0)),(2.6,(.35,0),'s'),(3.6,(-.35,0),'s'),(4.2,(0,0),'s')),lid=Tr((4.55,.12),(4.85,1)),armL=Arm((3.75,RLb,'rest',RH),(4.22,(-.13,-.50,-.18),'flat',(.2,.6,1.10),'b'),(D_,(-.13,-.50,-.18),'flat',(.2,.6,1.10))),armR=Arm((.35,RRb,'rest',RH),(.75,(.60,-.50,-.05),'point',(-.1,.05,.1),'b'),(1.9,(.60,-.50,-.05),'point',(-.1,.05,.1)),(2.4,(.62,-.50,-.2),'open',(-.3,.1,.3),'b'),(3.7,(.62,-.50,-.2),'open',(-.3,.1,.3)),(4.25,(.13,-.42,-.33),'flat',(.2,.6,1.10),'b'),(D_,(.13,-.42,-.33),'flat',(.2,.6,1.10))))
    lg=light('spg','SPOT',(-2.2,-1.2,5.6),0,(1,.90,.74),.20,aim=(0,2.4,-2.6),spot=.62); lg.visible_camera=False; e_=Tr((tf-.12,0),(tf-.10,1,'s')); sh.ex.append(lambda t,f:(lg.data.__setattr__('energy',2600*e_(t)),KI(lg.data,'energy',f)))
    for x in (-1.1,0,1.1): puffs(sh,9,(x,3.4,-3.0),tf+.80,tf+1.0,1.3,.30,.8,(.50,.38,.24),spread=1.5)
    sh.li=lit(); im=lambda t,t0,k: k*math.exp(-(t-t0)*8)*math.sin(t*85) if t>t0 else 0; film(sh,(0,(-1.0,-7.2,.45,0,.1,.30,40)),(2.55,'C',dict(w=1.0)),(4.10,(-1.0,-7.8,.45,0,.15,.10,38),dict(w=1.0)),(ts-.05,(-.35,-5.4,.55,0,0,.40,38),dict(how='punch',w=.34)),(tf+.05,(-7.4,-6.6,.9,.2,2.2,-1.0,32),dict(w=.8,to=(-5.2,-7.6,-1.9,.1,1.4,-2.2,30),d=1.8))); sh.noshake=True; c0=sh.camt; sh.camt=lambda t:tuple(np.array(c0(t))+(lambda s:np.array([s,0,s*.7,s,0,0,0]))(im(t,tc,.05)+im(t,ts+.06,.04)+im(t,tf+.80,.12))); sh.say('p1',.3,a); sh.sfx(tc-.6,'creak'); sh.sfx(tc,'stamp'); sh.sfx(ts+.05,'stamp'); sh.sfx(ts+.35,'ding'); sh.sfx(tf+.05,'creak'); sh.sfx(tf+.25,'whoosh'); sh.sfx(tf+.80,'boom','thud'); sh.sfx(tf+1.04,'thud'); return sh
def cof2():
    sh=base('cof2',5.0); bare(sh,0,False); sh.roll=PI/2; a=Actor(sh,'clown'); p=a.p; z=dict(np.load(D+'/props.npz'))
    for o in sh.S.a.root.children_recursive: o.hide_render=o.type!='EMPTY' or o.hide_render
    g=empty('grob',None,(0,.08,-.05)); C=T.coffin(g); C['lid'](0); W=set(g.children_recursive)
    bone=xmat('bone',(.62,1,.78),.85,1.7,.16); flesh=xmat('flesh',(.05,.8,.30),.10,3.5); fur=xmat('xfur',(.05,.7,.25),.012,1,.006); wall=xmat('wall',(.03,.6,.22),.05,4); met=xmat('xm',(.8,1,.9),1.2,1.2,.5); edge_=xmat('xe',(.10,.9,.40),.22,2.2,.012)
    own=set(p.root.children_recursive)
    for o in list(W|own):
        if o.type not in('MESH','CURVE','FONT','CURVES'): continue
        m=(edge_ if o.type=='CURVE' or o.name.startswith('cback') else wall) if o in W else fur if o.name.startswith(('fur','fuz','stub')) else met if o.name.startswith(('neck','btn')) else flesh
        if o in W and ((o.type=='FONT' and o.data.body!='НЕГАБАРИТ') or o.name.startswith(('stp','stq')) or any(s.material and s.material.name.startswith('pad') for s in o.material_slots)): o.hide_render=True
        for s in o.material_slots: s.link='OBJECT'; s.material=m
    for q in ('vest','lapel','btn'): p.parts[q].hide_render=True
    for o in own:
        if o.name.startswith(('chn','vbt','rebra')): o.hide_render=True
    for e in p.eyes+[p.mouth]:
        for c in [e]+list(e.children): c.hide_render=True
    for o in p.teeth: o.hide_render=True
    T.bones(p,p,bone); T.legbones(p,bone,(.10,.06,.18),(.04,.08,.10)); [(o.material_slots[0].__setattr__('link','OBJECT'),o.material_slots[0].__setattr__('material',xmat('hb',(.62,1,.78),.9,2,.10))) for A in p.arms for o in A['hands'].values()]
    bar=prim('box','bar',xmat('bar',(.3,1,.5),0,1,5),None,(0,-1.35,0),s=(3.6,.01,.020)); o0=.35
    def fn(t,f):
        bar.location=(0,-1.35,-.5+2.7*math.sin(t*1.9+1)); KI(bar,'location',f)
    sh.ex.append(fn); UP=((.62,-.34,.40),'point',(-.1,.1,.15))   # «Чей клоун в багаже?» Скелет машет, потом тянет руку, как на уроке
    a.set(head=Tr((0,(0,0,.3)),(.8,(0,.1,-.3)),(1.35,(0,-.1,.2)),(2.2,(0,.02,-.02)),(2.55,(-.10,.10,-.12),'b'),(3.4,(-.06,.08,-.10)),(3.75,(.22,0,.04),'b')),jaw=Tr((.2,.2),(.6,.7),(1.2,.2),(1.7,.6),(2.3,.1),(2.55,.9,'b'),(2.9,.25),(3.15,.8,'b'),(3.6,.2)),armL=Arm((.3,RLb,'rest',RH),(.8,(-.60,-.32,.1),'open',(-.1,.3,.2),'b'),(1.2,(-.70,-.32,.12),'open',(-.1,-.2,.2)),(1.6,(-.60,-.32,.1),'open',(-.1,.3,.2)),(2.0,(-.70,-.32,.12),'open',(-.1,-.2,.2)),(2.5,RLb,'rest',RH)),armR=Arm((2.15,RRb,'rest',RH),(2.55,*UP,'b'),(2.85,(.66,-.34,.44),*UP[1:]),(3.1,*UP),(3.35,(.66,-.34,.44),*UP[1:]),(3.6,*UP),(4.1,RRb,'rest',RH)))
    sh.li=dict(key=0,tent=0,tb=0); w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[1].default_value=0; film(sh,(0,(0,-9.6,-.50,0,0,-.50,50,1)),(1.40,(.0,-4.6,.62,0,0,.50,46,1),dict(w=1.2)),(3.95,(0,-9.6,-.50,0,0,-.50,50,1),dict(w=1.0))); sh.sfx(0,'zap'); sh.sfx(.1,'scan'); sh.sfx(1.6,'beep'); sh.say('p2',o0); sh.sfx(3.55,'beep'); return sh
def cof3():
    D_=4.4; sh=base('cof3',D_); bare(sh,3.4); sh.lift=2.6; piv,C=grob(sh); C['lid'](0); go=1.15; Y=Tr((go,0),(go+1.75,26,'i')); hit=go+1.75*(.165)**.25; cu=sh.S.a.cur
    fm=xmat('ogon',(1,.36,.06),0,1.4,0.); fm2=xmat('ogon2',(.55,.75,1),0,1.2,0.); F_=[]; mu=[next(n for n in m.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY_ADD') for m in (fm,fm2)]
    for x in (-.42,.42):   # два сопла в торце у ног
        j=empty('soplo',piv,(x,-.62,0),(PI,0,0)); A=Acc(); A.lathe(mat('irond'),[(.13,-.04),(.15,.0),(.24,.20),(.225,.20),(.13,.02)],(0,0,0),seg=36); A.lathe(mat('brass'),[(.232,.185),(.250,.20),(.232,.215)],(0,0,0),seg=36); A.out(j,'dsp'); e=empty('fak',j,(0,0,.16)); lathe('fk',[(.20,0),(.27,.35),(.20,1.0),(.0,2.2)],fm,e,40); lathe('fk2',[(.13,0),(.15,.25),(.0,.95)],fm2,e,32); F_.append(e)
    fl=light('fl','AREA',(0,-.6,-2.4),0,(1,.32,.06),1.6,rot=(PI/2,0,0)); fl2=light('fl2','POINT',(0,-1.0,-2.2),0,(1,.35,.08),.5)
    def fn(t,f):
        s=Tr((.0,0),(.9,1),(go,1),(go+.4,.3))(t); y=Y(t); piv.location=PIV+Vector((.030*s*math.sin(t*83),y,.03*s*abs(math.sin(t*71)))); piv.rotation_euler=(-PI/2-.012*s*abs(math.sin(t*61)),0,.012*s*math.sin(t*47)); KI(piv,'location',f); KI(piv,'rotation_euler',f); e=Tr((.35,0),(.45,.5,'s'),(.55,.1,'s'),(.9,1),(go+.1,1.5),(go+2.2,1.2))(t)*(1+.18*math.sin(t*47))
        for i,q in enumerate(F_): q.scale=(1+.08*math.sin(t*90+i),1+.08*math.sin(t*77+i),max(.001,e*(1+.15*math.sin(t*63+i*2)))); KI(q,'scale',f)
        for m,k in zip(mu,(5,7)): m.inputs[1].default_value=k*min(1,e); KI(m.inputs[1],'default_value',f)
        for o_,k in ((fl,700),(fl2,420)): o_.data.energy=e*k; o_.location.y=(-.6 if o_==fl else -1.0)+y*.98; KI(o_.data,'energy',f); KI(o_,'location',f)
        op=Tr((hit-.03,1),(hit+.07,.10,'o'),(hit+.5,.30),(hit+.85,1.04,''),(hit+1.1,.97),(hit+1.35,1))(t)
        for h,q in cu: h.scale=(op,1+1.5*(1-op),1); h.rotation_euler=(0,0,q*(-.55*(1-op))); KI(h,'scale',f); KI(h,'rotation_euler',f)
    sh.ex.append(fn); puffs(sh,26,(0,-.9,-2.9),.40,go+.4,1.2,.34,.7,(.42,.36,.33),spread=1.3)
    for k in range(6): tk_=go+1.75*((k*1.7+.6)/26)**.25; puffs(sh,5,(0,.4+k*1.7,-2.95),tk_,tk_+.1,1.0,.30,.45,(.46,.38,.32),spread=1.1,al=.8)
    burst(sh,50,go+.1,(0,.6,-3.05),[mat('opil',(.42,.24,.10),.8)],4.,g=9,box=(.05,.05,.02),floor=-3.15,seed=3)
    sh.li=lit(tent=.7); film(sh,(0,(-3.9,-4.9,-1.35,0,2.0,-2.5,30)),(go+.10,(-1.5,-6.2,.1,0,5.0,-2.3,30),dict(w=.9,to=(-.6,-3.0,-.5,0,9.0,-1.9,32),d=2.0))); sh.sfx(.35,'fuse'); sh.sfx(.55,'jet'); sh.sfx(go,'boom'); sh.sfx(hit,'whoosh','slap'); sh.sfx(hit+.5,'crowd'); return sh
# --- тостер: клоун прыгает в него с вышки ---
TY,TT=1.2,-4.6; PZ=3.4   # вышка, тостер, высота площадки
def toa1():
    D_=12.6; sh=base('toa1',D_); bare(sh,6.4); sh.lift=2.2; B=sh.S.a.bm; tw=empty('vysh',None,(0,TY,PZ)); T.tower(tw,PZ+3.17,B); to=empty('tost',None,(0,TT,-3.17)); Q=T.toaster(to,B); a=Actor(sh,'clown'); p=a.p; L=T.Legs(p); t0,t1=7.0,8.1; UP_=6.42; IN=1.13; bk=TT+.70; ec=1.0*1.2
    def pos(t):   # путь: край доски, два подскока, сальто, щель тостера
        if t<5.9: return (0,TY-.55,UP_),0,(.02,.02),0
        if t<t0:
            u=t-5.9; cr=Tr((.0,0),(.22,.30),(.42,-.0,'o'),(.58,-.34),(.74,0,'i'),(.90,.36),(1.10,0,'o'))(u); return (0,TY-2.65,UP_-(cr if cr>0 else 1.6*cr)),0,(0,0),max(0,cr)
        if t<t1: u=t-t0; k=u/(t1-t0); th=2*PI*ez('',min(1,max(0,(u-.04)/.98))); tu=math.sin(PI*min(1,max(0,(k-.06)/.80)))**.8 if .06<k<.86 else 0; return (0,TY-2.65+(bk-TY+2.65)*k,UP_+4.6*u-17.03*u*u/2),th,(1.75*tu,2.1*tu),0
        z=Tr((t1,IN),(t1+.09,IN-.42,'o'),(t1+.30,IN+.10),(t1+.46,IN),(11.62,IN),(11.70,IN+.10),(11.92,IN-1.55,'i'))(t); return (0,bk,z),0,(.06,.12),0
    def fn(t,f):
        P,th,(h,k),cr=pos(t); c=Vector((0,0,-ec)); P=Vector(P); R_=Matrix.Rotation(th,3,'X'); o=p.root.location-Vector((0,.08,.02))-Vector(val(a.tr['root'],t)); p.root.location=P+c-R_@c+o; p.root.rotation_euler=(th if t<t1 else 0,0,0); KI(p.root,'location',f); KI(p.root,'rotation_euler',f)
        if cr>0: q=math.acos(max(.2,1-cr/1.2/1.22)); h,k=q,2*q
        w=.05*math.sin(t*1.3) if t<5.9 else 0; L.pose((h+w,.05,k,h-k),(h-w,.07,k+.02,h-k),f)
        Q['heat'](Tr((8.75,0),(9.4,.45),(11.0,.9),(11.9,1.5),(12.25,1.5),(12.3,0,'s'))(t)*(1+.05*math.sin(t*23)),f); Q['lever'](Tr((8.55,0),(8.68,1,'i'),(8.74,.94),(8.80,1))(t),f); Q['knob'].rotation_euler=(PI/2,Tr((8.95,-1.8),(9.6,1.9,'b'))(t),0) if 0 else (PI/2,0,0)
        s=.018*math.sin(t*74)*(1 if t1<t<t1+.18 else .22 if t>10.6 and t<12.3 else 0); to.location=(s,TT,-3.17); to.rotation_euler=(0,Tr((t1,0),(t1+.07,.022),(t1+.2,-.012),(t1+.34,0))(t),0); KI(to,'location',f); KI(to,'rotation_euler',f)
    sh.ex.append(fn); sv=light('svz','AREA',(0,bk-.55,1.06),0,(1,.22,.04),.9,aim=(0,bk,2.2)); sh.ex.append(lambda t,f:(sv.data.__setattr__('energy',110*Tr((8.8,0),(9.6,.5),(11.4,1.),(11.9,1.6),(12.3,0,'s'))(t)),KI(sv.data,'energy',f)))
    rig(sh,lambda t:(0,TY-.55,UP_) if t<5.9 else (0,-1.6,4.4) if t<7.75 else (0,bk,IN)); fr=light('frt','AREA',(-3.5,-11.5,3.0),0,(.85,.95,1),2.4,aim=(0,TT,-1.0)); fr.data.energy=420; fr.visible_glossy=False
    g=p.glasses(); g0=tuple(g.location); G0=4.75
    def gf(t,f): g.location=(g0[0],g0[1],g0[2]+Tr((G0,1.3),(G0+.5,0,'i'),(G0+.58,.05),(G0+.68,0))(t)); g.rotation_euler=(Tr((G0,-1.2),(G0+.5,.0),(G0+.58,.12),(G0+.75,0))(t),0,Tr((G0,.6),(G0+.5,0))(t)); KI(g,'location',f); KI(g,'rotation_euler',f)
    for o in g.children_recursive: pass
    sh.ex.append(gf); hgl=[o for o in g.children_recursive if o.type!='EMPTY']; sh.ex.append(lambda t,f:[(o.__setattr__('hide_render',t<G0),KI(o,'hide_render',f)) for o in hgl if f==1 or abs(t-G0)<.06])
    UPA=((-.62,-.30,.62),'open',(-.05,.1,.15)); UPS=((-.50,-.06,.64),'open',(-.05,.1,.1)); TP=((-.52,-.52,.035),(.10,.08,.10,.14,.20,.3,.2),(PI/2-.05,0,-.15)); mr=lambda q:((-q[0][0],*q[0][1:]),*q[1:])
    AL=lambda S:Arm((.5,S(((-.46,-.30,-.78),'rest',(PI/2-.6,0,-.2))),),) if 0 else None
    lo=((-.56,-.16,-1.0),'rest',(PI-.35,0,.1)); hi=((-.64,-.46,.12),'open',(-.2,.1,.2)); pn=((-.58,-.62,-.30),'point',(1.2,0,.1)); K=[(0,lo),(.6,lo),(1.0,hi,'b'),(3.4,hi),(3.8,pn,'b'),(4.7,pn),(5.1,lo,'b'),(5.9,lo),(6.1,((-.66,-.35,-.70),'open',(PI/2,0,.2))),(6.35,UPA,'b'),(6.7,((-.70,-.35,-.60),'open',(PI/2,0,.3))),(6.98,UPA,'b'),(7.25,((-.40,-.52,-.80),'fist',(1.2,0,-.3))),(7.75,((-.40,-.52,-.80),'fist',(1.2,0,-.3))),(7.95,UPA),(8.16,UPA),(8.46,TP),(9.6,TP),(9.9,hi,'b'),(11.0,hi),(11.35,TP),(11.44,TP),(11.68,UPS)]
    K2=[(0,lo),(3.4,lo),(5.1,lo),(5.9,lo)]+K[8:18]+[(11.42,TP),(11.68,UPS)]; a.set(lid=.1,armL=Arm(*[(q[0],*q[1],*q[2:]) for q in K]),armR=Arm(*[(q[0],*mr(q[1]),*q[2:]) for q in K2]),head=Tr((0,(.05,0,.1)),(.9,(0,0,-.05)),(2.4,(.0,.10,.12),'b'),(3.6,(.05,0,0)),(3.9,(.36,.05,.0),'b'),(4.6,(.30,.05,.0)),(4.8,(-.35,0,0),'b'),(5.2,(-.30,0,0)),(5.4,(-.02,.06,.05),'b'),(6.0,(.0,0,0)),(8.1,(.0,0,0)),(8.2,(.25,0,0),'b'),(8.6,(0,0,0),'b'),(9.4,(-.10,.06,.08)),(10.6,(-.05,-.10,-.10)),(11.4,(-.16,0,0),'b'),(12.6,(-.1,0,0))),look=Tr((3.8,(0,0)),(3.9,(0,-.4),'s'),(4.7,(0,.2),'s'),(5.3,(0,0),'s')),idle=Tr((5.8,1),(6.0,.25),(8.4,.25),(8.8,1)))
    sh.li={k:Tr((12.25,v),(12.32,v*.10,'s')) for k,v in lit(cab=0,low=.5).items()}
    film(sh,(0,(-3.6,-15.5,-1.5,0,-1.2,2.0,27),dict(to=(-3.3,-14.8,-1.4,0,-1.0,2.5,28),d=1.0)),(1.55,(-1.5,TY-7.0,6.85,0,TY-.5,6.55,40),dict(w=1.9)),(4.55,(-.45,TY-3.9,7.15,0,TY-.55,7.08,42),dict(w=.9)),(5.45,(.75,TY+1.1,UP_+2.35,.0,TT+1.6,1.6,22),dict(w=.62,s=1)),(6.35,(-12.6,-9.8,2.2,0,-2.0,4.3,24),dict(w=.62,s=-1,to=(-11.6,-9.4,.8,0,-2.6,2.3,25),d=1.7,e='i')),(8.10,(-3.4,-12.2,1.7,0,-4.0,.55,32),dict(how='punch',w=.40)),(9.05,(-.8,-8.9,1.95,0,bk,1.60,40),dict(w=1.0)),(10.85,(-3.0,-13.4,.6,0,-4.4,-.45,33),dict(w=1.0)))
    sh.say('t1',.3,a); sh.sfx(3.85,'creak'); sh.sfx(G0+.5,'clack'); sh.sfx(5.95,'creak'); sh.sfx(6.2,'riser'); sh.sfx(6.45,'boing'); sh.sfx(t0,'boing','whoosh'); sh.sfx(t1,'boom','clack'); sh.sfx(t1+.15,'crowd'); sh.sfx(8.6,'clack'); sh.say('t3',8.75,a); sh.sfx(9.0,'gear'); sh.sfx(11.0,'sizzle'); [sh.sfx(11.0+i*.25,'tick') for i in range(5)]; sh.sfx(11.92,'thud'); sh.sfx(12.28,'relay')
    sh.cu=False; puffs(sh,14,(0,bk,.9),t1,t1+.12,1.1,.30,1.2,(.50,.44,.38),spread=1.2); puffs(sh,16,(0,TT,1.1),11.0,12.4,1.5,.22,1.8,(.16,.14,.13),spread=1.0); return sh
def mjakish(v,c,seed=3):   # мякиш: поры, подпалины, румяный край
    from scipy.spatial import cKDTree
    v=v.copy(); c=c.copy(); rg=np.random.default_rng(seed); hue=np.abs(c[:,0]-2.05*c[:,1])/(c[:,0]+.02)<.45; br=hue&(c[:,2]<c[:,1]*.45)&(c[:,3]>.6); fr=br&(c[:,0]>.27)
    P=v[fr]; n=850; sd=P[rg.integers(0,len(P),n)]; R_=.0035+.013*rg.random(n)**3; d,i=cKDTree(sd).query(v,k=4); k=np.clip(1-d/R_[i],0,1).max(1)*fr; v[:,1]+=.014*k**.7
    w=lambda a,b,q:np.sin(v[:,0]*a+q)*np.sin(v[:,2]*b+q*1.7); big=.5+.5*(.5*w(7.3,5.9,1)+.3*w(13.1,15.7,2)+.2*w(31,27,3)); X,Z=v[:,0],v[:,2]; ed=np.clip((np.abs(X)-.24)/.13,0,1); ed=np.maximum(ed,np.clip((Z-.33)/.17,0,1)); ed=np.maximum(ed,np.clip((-.42-Z)/.10,0,1)*.8); q=np.clip(.25+.55*ed+.75*(big-.55),0,1)[:,None]
    crumb=np.array([.66,.43,.20]); gold=np.array([.42,.185,.045]); ch=np.array([.055,.020,.008]); col=crumb+(gold-crumb)*np.clip(q*2,0,1); col=col+(ch-col)*np.clip(q*2.1-1.05,0,1)**1.2; col*=(1-.55*k[:,None]); c[fr,:3]=col[fr]; c[fr,3]=.85; sm=br&~fr; c[sm,:3]*=.75; return v,c
def toa2():
    # голова клоуна подрумянилась до настоящего тоста и выскакивает из щели
    D_=7.5; sh=base('toa2',D_); bare(sh,6.4); sh.lift=2.2; B=sh.S.a.bm; to=empty('tost',None,(0,TT,-3.17)); Q=T.toaster(to,B); bk=TT+.70; IN=1.13; o=1.0
    a=Actor(sh,'clown'); p=a.p; z=dict(np.load(D+'/props.npz')); ts=[]; vm=mat('toastm',vc=True,bump=.5,bscale=34)
    for q in ('up','jaw'):
        if q in p.parts: p.parts[q].hide_render=True
    for q in p.teeth+[p.mouth]: q.hide_render=True
    u_,uc=mjakish(z['toU_v'],z['toU_c']); j_,jc=mjakish(z['toJ_v'],z['toJ_c'],7); T1=npmesh('toU',u_,z['toU_f'],uc,vm,p.hs); T2=npmesh('toJ',j_,z['toJ_f'],jc,vm,p.jaw); T2.location=(0,-.05,.16); prim('sph','nose',mat('nose',(.42,.010,.014),.12,coat=1),p.hs,(0,-.27,-.045),r=.072); prim('box','mo2',mat('mouth'),p.hs,(0,-.085,-.26),s=(.33,.10,.15),bevel=.045)
    for q in p.up[0].children_recursive: q.hide_render=True   # серьги тосту не идут
    for e,s in zip(p.eyes,(-1,1)): e.location=(s*.135,-.185,.10)
    lm=mat('lidt',(.10,.03,.008),.6)
    for (u,l),s in zip(p.lids,(-1,1)):
        for q in (u,l): q.location=(s*.135,-.185,.10); q.material_slots[0].link='OBJECT'; q.material_slots[0].material=lm
    bt=prim('box','butter',mat('butter',(.80,.50,.09),.18,coat=.8,sss=.2),p.hs,(0,-.2,.5),s=(.20,.06,.15),bevel=.022); p.hair.scale=(1.12,1,1.02); p.hair.location=(0,.10,-.02)
    for q in (-1,1):
        g=empty('ts',None); prim('box','tb',mat('bread',(.34,.15,.045),.8,bump=.6,bscale=30),g,s=(1.55,.30,1.5),bevel=.14); prim('box','tc',mat('crust',(.10,.035,.010),.7,bump=.4,bscale=20),g,s=(1.68,.25,1.62),bevel=.12); ts.append((g,q))
    def fn(t,f):
        for g,q in ts: k=max(0,t-o-.05*(q>0)); g.location=(q*(.95+.9*k),TT-.70-.25*k,-.55+8.2*k-5.2*k*k); g.rotation_euler=(k*4.4*q,.5*q*k,k*1.2*q); KI(g,'location',f); KI(g,'rotation_euler',f)
        zt=Tr((o,-1.05),(o+.30,2.05,'o'),(o+.62,1.02),(o+.78,1.24),(o+.95,IN))(t); a_=Vector(val(a.tr['root'],t)); r=p.root.location-Vector((0,.08,.02))-a_; p.root.location=Vector((0,bk,zt))+r; KI(p.root,'location',f)
        h=Tr((0,1.3),(o,1.4),(o+.1,.6),(3.,.12))(t); Q['heat'](h,f); Q['lever'](Tr((o-.02,1),(o+.08,-.02,'o'),(o+.2,0))(t),f); s=.028*math.sin(t*70)*Tr((0,.3),(o-.05,1),(o+.05,1),(o+.3,0))(t); to.location=(s,TT,-3.17+abs(s)*.5); to.rotation_euler=(0,s*.35,0); KI(to,'location',f); KI(to,'rotation_euler',f)
    def bf(t,f): b0=4.95; k=Tr((b0,0),(b0+.20,1,'i'))(t); s=Tr((b0+.20,0),(D_,1,'l'))(t); bt.location=(.06,-.265+(-.35)*(1-k),.50+.5*(1-k)-.30*s*s-.02*s); bt.rotation_euler=(0,.25+.2*s,0); bt.scale=(1,1,1) if k else (.001,)*3; KI(bt,'location',f); KI(bt,'rotation_euler',f); KI(bt,'scale',f)
    sh.ex.append(fn); sh.ex.append(bf); sh.sfx(5.13,'slap'); TP=((-.52,-.52,.035),(.10,.08,.10,.14,.20,.3,.2),(PI/2-.05,0,-.15)); mr=lambda q:((-q[0][0],*q[0][1:]),*q[1:]); U=((-.72,-.20,.30),'open',(-.1,.3,.1)); K=[(0,U),(o+.5,U),(o+1.0,TP),(o+1.6,TP),(o+1.95,((-.64,-.46,.12),'open',(-.2,.1,.2)),'b'),(D_,((-.64,-.46,.12),'open',(-.2,.1,.2)))]
    a.set(idle=Tr((o+1.0,.1),(o+1.6,.8)),lid=Tr((0,-.1),(o+.8,-.1),(o+.86,1,'s'),(o+.98,-.1,'s'),(o+1.12,1,'s'),(o+1.24,-.1,'s')),head=Tr((0,(0,0,0)),(o+1.4,(0,0,.0)),(o+2.6,(0,.12,.1),'b'),(D_,(0,.1,.0))),armL=Arm(*[(q[0],*q[1],*q[2:]) for q in K]),armR=Arm(*[(q[0],*mr(q[1]),*q[2:]) for q in K[:3]]))
    rig(sh,lambda t:(0,bk,IN)); fr=light('frt','AREA',(-3.5,-11.5,3.0),0,(.85,.95,1),2.4,aim=(0,TT,-1.0)); fr.data.energy=420; fr.visible_glossy=False; sh.li=lit(low=.8,cab=0); sh.cu=False
    puffs(sh,26,(0,TT,1.1),0,o+.2,1.5,.26,2.0,(.14,.12,.11),spread=1.1); puffs(sh,12,(0,bk,2.2),o+.4,o+3.5,1.6,.14,1.3,(.20,.18,.17),spread=.5); burst(sh,34,o,(0,bk,1.1),[mat('kroh',(.24,.10,.03),.8)],3.6,g=9,box=(.06,.05,.04),floor=1.05,seed=4)
    film(sh,(0,(-3.0,-13.4,.6,0,-4.4,-.2,33),dict(to=(-2.6,-12.4,.7,0,-4.4,.1,33),d=1.0,e='i')),(o+.12,(-1.2,-9.6,2.0,0,bk,1.50,40),dict(how='punch',w=.50)),(3.10,(-.36,bk-3.1,1.88,0,bk,1.78,44),dict(w=1.3)),(6.05,(-.30,bk-3.3,1.90,0,bk,1.78,44),dict(w=.3,to=(-.05,bk-1.9,1.86,0,bk,1.78,40),d=1.4,e='i'))); whiteout(sh,D_-1.0,D_-.12); sh.sfx(0,'sizzle'); sh.sfx(o-.03,'relay','ding'); sh.sfx(o+.05,'boing'); sh.sfx(o+.95,'thud'); sh.say('t2',o+1.35,a); sh.sfx(D_-1.2,'riser'); return sh
def search(sh,A_,on,E,V):   # два луча из-под купола: куда светят, включены ли, сила пятна и сила самого луча
    from arena import beamm; LP=[]
    for i,(x,y) in enumerate(((-2.6,-4.7),(2.6,-4.7))):
        m=beamm().copy(); lu=lathe('lampa%d'%i,[(1.25,0),(.12,12.)],m,None,40); lu.rotation_mode='QUATERNION'; lu.visible_shadow=False; sp=light('luch%d'%i,'SPOT',(x,y,8.7),0,(1,.80,.52) if i==0 else (.72,.90,1),.12,aim=(0,-19,-1),spot=.150); sp.rotation_mode='QUATERNION'; LP.append((Vector((x,y,8.7)),m.node_tree.nodes['sila'].outputs[0],lu,sp))
    def fn(t,f):
        for (P,v,lu,sp),A,o in zip(LP,A_,on):
            T_=Vector(A(t)); d=T_-P; L=d.length+2.0; k=o(t); n=d.normalized(); lu.location=P+n*L; lu.rotation_quaternion=(-n).to_track_quat('Z','Y'); lu.scale=(L/14,L/14,L/12); v.default_value=.30*k*V(t); KI(lu,'location',f); KI(lu,'rotation_quaternion',f); KI(lu,'scale',f); KI(v,'default_value',f)
            sp.rotation_quaternion=d.to_track_quat('-Z','Y'); sp.data.energy=26000*k*E(t); KI(sp,'rotation_quaternion',f); KI(sp.data,'energy',f)
    sh.ex.append(fn)
BAR=240/105.   # такт Cadillac
beat=lambda n,t0,bpm=105.,k=6.: math.exp(-k*(((n-t0)*bpm/60)%1)) if n>=t0 else 0.
def pro():   # зритель стоит на арене: на него смотрят маски, прожекторы находят его, разворот, и под первый удар музыки вывеска загорается по буквам
    D_=8.4; sh=base('pro',D_); GO=2*BAR; OFF=8.0; sh.S.v['lst']=BAR/16; a=Actor(sh,'host').set(head=(.24,.05,.16),lid=1,idle=.2); up=lambda n,p:1-p+p*beat(n,GO)
    A_=[Tr((.45,(8.5,-20.,-1.2)),(1.9,(-5.5,-19.,-.6)),(2.75,(.3,-17.6,-1.0)),(3.55,(-.4,-13.4,-1.0)),(4.30,(-.1,-5.,-2.2)),(4.9,(-.1,.6,.4)),(D_,(-.1,.6,.4))),Tr((1.0,(-9.,-21.,-.4)),(2.3,(6.0,-18.5,-1.2)),(3.05,(-1.8,-16.5,-1.4)),(3.75,(.2,-12.6,-.9)),(4.40,(.5,-4.,-2.4)),(5.1,(.1,.8,1.0)),(D_,(.1,.8,1.0)))]
    search(sh,A_,[Tr((.45,0),(.50,1,'s'),(.56,.2,'s'),(.62,1,'s'),(OFF-.02,1),(OFF,0,'s')),Tr((1.0,0),(1.05,1,'s'),(1.11,.2,'s'),(1.17,1,'s'),(OFF-.02,1),(OFF,0,'s'))],lambda t:1-.93*Tr((4.0,0),(4.8,1))(t),lambda t:1-.72*Tr((4.5,0),(5.2,1))(t))
    dn=lambda v,t0,t1,p=0.:(lambda tr:lambda t:tr(t)*up(t,p))(Tr((t0,0),(t1,v),(OFF-.02,v),(OFF,v*.10,'s'),(OFF+.08,v*.5,'s'),(OFF+.13,.0,'s')))
    sh.li=dict(ltr=lambda t:t-GO,neon=dn(1,GO-.05,GO-.01,.25),bulb=dn(1.15,GO+.02,GO+.04,.55),lampL=dn(1,GO+BAR/2,GO+BAR/2+.02,.4),lampR=dn(1,GO+BAR*.75,GO+BAR*.75+.02,.4),mq=dn(1,4.7,5.6,.3),cab=dn(1,5.2,6.2),rimc=dn(.9,4.6,5.6,.3),rim=dn(.7,4.8,5.8),key=dn(.30,5.8,6.8),low=.12,mir=dn(1,5.4,5.5),tent=Tr((0,.16),(2.2,.34),(4.5,.30),(OFF-.02,.34),(OFF,.10,'s')),tb=Tr((0,.0),(.9,.05),(4.5,.25),(5.8,.60),(OFF-.02,.6),(OFF,.05,'s')))
    sh.ex.append(lambda t,f: sh.S.v.__setitem__('wipe',(t-GO)*9/(BAR*.6)))
    W=SH['W']; loc=Tr((0,(3.0,-13.6,-1.15)),(2.7,(-.9,-12.3,-.85)),(3.9,(-1.0,-12.6,-.70)),(4.05,(-1.0,-12.6,-.70)),(4.62,(-2.35,-1.75,1.95)),(GO+BAR*.72,(2.05,-1.55,2.35)),(GO+BAR*1.02,(.30,-8.2,.55)),(OFF,W[:3])); aim=Tr((3.9,(-.3,2.0,1.0)),(4.62,(-1.72,1.70,2.12)),(GO+BAR*.36,(.0,.86,2.12)),(GO+BAR*.72,(1.55,1.62,2.12)),(GO+BAR*1.02,(.05,.3,.35)),(OFF,W[3:6]))
    yaw=Tr((0,PI*.90),(2.6,PI*1.015),(3.9,PI*2.0+.055)); pit=Tr((0,.06),(2.6,.065),(3.9,.116)); ln=Tr((0,40),(2.6,34),(3.3,24),(4.05,30),(4.62,26),(GO+BAR*.72,27),(GO+BAR*1.02,40),(D_,43))
    def cm(t):
        l=np.array(loc(t)); y,p=yaw(t),pit(t); a_=np.array([l[0]+9*math.sin(y),l[1]+9*math.cos(y),l[2]+9*p]); k=ez('',min(1,max(0,(t-3.8)/.7))); d=np.array(aim(t))-l; d=d/np.linalg.norm(d)*9; return (*l,*(a_*(1-k)+(l+d)*k),ln(t))
    sh.camt=cm; sh.sfx(0,'murmur'); sh.sfx(.45,'relay'); sh.sfx(1.0,'relay'); sh.sfx(2.75,'whoosh'); sh.sfx(4.05,'whip'); [sh.sfx(GO+BAR/16*i,'bulb') for i in range(10)]; sh.sfx(GO+BAR/2,'relay'); sh.sfx(OFF-.02,'down'); return sh
def bis():   # поклон: на каждую долю новый образ, потом все пятеро в ряд на арене
    D_=BIS; sh=base('bis',D_); bare(sh,2.6); sh.lift=1.25; OFF=16*WB; T3=8*WB; Z0=-.17; KD=[('devil',None),('host',None),('clown',None),('lux',None),('robo','host')]; X_=[(-3.0,.25),(-1.55,-.15),(0,-.55),(1.55,-.15),(3.0,.25)]
    turn=[2,1,0,3,4]; sw=[(i*WB,(i+1)*WB,k) for i,k in enumerate(turn)]+[((5+i/2)*WB,(5.5+i/2)*WB,k) for i,k in enumerate((2,1,0,3,4,2))]; P_=lambda q,z,h='open':((q*.70,-.28,z),h,(-.1,.3,.2)); LO=lambda q:((q*.60,-.40,-.34),'fist',(.3,.2,.1)); HB=((-.50,-.36,.56),(.45,.40,.45,.5,.08,.4,.7),(.05,.55,.10))
    POSE={0:(HB,((.60,-.50,-.05),'claw',(-.2,.1,.2))),1:(((-.22,-.58,-.46),'open',(.2,.6,1.0)),((.80,-.28,.10),'open',(-.1,.3,.3))),2:(P_(-1,.46),P_(1,.46)),3:(((-.62,-.50,.05),'two',(-.1,.1,.1)),((.62,-.50,.05),'two',(-.1,.1,.1))),4:(((-.66,-.34,.16),'fist',(0,.05,0)),((.66,-.34,-.40),'fist',(PI/2,.05,0)))}
    b0=T3+6*WB; bow=Tr((b0,0),(b0+.55,.62),(OFF-.55,.62),(OFF-.08,0,'b')); A=[]
    cr=lambda t:.02+.15*(beat(t,0,87.,4.5) if t<T3 else (.5+.5*math.cos(2*PI*t/WB))*(1 if t<b0 else max(0,1-(t-b0)/.4)) if t<OFF else 0)
    for n,(k,bd) in enumerate(KD):
        x,y=X_[n]; a=Actor(sh,k,bd); A.append(a); sd=1 if n%2 else -1
        def arm(i):
            q=(-1,1)[i]; K=[(0,*POSE[n][i]),(T3-.10,*POSE[n][i])]
            for j in range(6): up=(j+i+n)%2==0; K.append((T3+j*WB+.16,*(P_(q,.50) if up else LO(q)),'b')); K.append((T3+j*WB+.50,*(P_(q,.46) if up else LO(q))))
            be=((q*.80,-.30,-.05),'open',(-.1,.3,.3)); return Arm(*K,(b0+.5,*(((-.20,-.60,-.40),'open',(.2,.6,1.0)) if i==0 else be),'b'),(OFF-.55,*(((-.20,-.60,-.40),'open',(.2,.6,1.0)) if i==0 else be)),(OFF,*P_(q,.56),'b'))
        hd=[(0,(0,0,0)),(T3-.05,(0,0,0))]+[(T3+j*WB+.14,(-.05,.17*(1 if (j+n)%2 else -1),.10*(1 if (j+n)%2 else -1)),'b') for j in range(6)]+[(b0+.45,(.30,0,0)),(OFF-.55,(.30,0,0)),(OFF,(-.20,.05*sd,0),'b')]
        rt=lambda t,x=x,y=y:((0,-1.15,Z0-cr(t)) if t<T3 else (x,y-1.39*math.sin(bow(t)),Z0-cr(t)-1.39*(1-math.cos(bow(t)))))
        a.set(root=rt,torso=lambda t:(bow(t),0,.05*math.sin(PI*t/WB)*(T3<t<b0)),head=Tr(*hd),armL=arm(0),armR=arm(1),lid=.08); k in ('lux','robo') and a.p.glasses()
        CL=dict(clown={},host=dict(red=(.030,.028,.034),cr=(.045,.040,.050),sc=(.55,.52,.46),tag='h'),devil=dict(red=(.020,.018,.020),cr=(.16,.012,.012),sc=(.02,.018,.02),tag='d'),lux=dict(red=(.035,.16,.32),cr=(.60,.54,.42),sc=(.62,.40,.08),tag='l'),robo=dict(red=(.36,.22,.06),cr=(.10,.06,.03),sc=(.60,.38,.08),tag='r'))[k]
        L=T.Legs(a.p,**CL); hv=[o for o in a.p.root.children_recursive if o.type!='EMPTY']; on=[(u,v) for u,v,w in sw if w==n]+[(T3,D_+1)]
        def fn(t,f,L=L,hv=hv,on=on):
            c=cr(t); q=math.acos(max(.2,1-c/1.2/1.22)); b=bow(t); L.pose((q+b,.07,2*q,q),(q+b,.07,2*q,q),f); v=any(u-1e-4<=t<w-1e-4 for u,w in on)
            nr=f==1 or min(abs(t-z) for u,w in on for z in (u,w))<.06
            for o in hv:
                if o.hide_render==v: o.hide_render=not v
                nr and KI(o,'hide_render',f)
        sh.ex.append(fn)
    pu=lambda v,p=.35:lambda t:v*(1-p+p*beat(t,0,87.,5.)) if t<OFF else 0
    sh.li=dict(key=pu(1.05,.2),fill=pu(1,.2),rim=pu(1.3),rimc=pu(1.3),low=pu(.5),bulb=pu(1.2,.5),neon=lambda t:(1-.3+.3*beat(t,0,87.,5.)) if t<OFF else (1 if t<D_-.75 else 0),lampL=pu(1),lampR=pu(1),mq=pu(1),mir=pu(1),cab=pu(.5),white=lambda t:.32*math.exp(-14*((t/WB)%1)) if t<T3 else max(0,1-(t-T3)/.16) if t<OFF else max(0,1-(t-OFF)/.12)*.8,tent=lambda t:.10 if t<T3 else pu(.95,.25)(t),tb=lambda t:.10 if t<T3 else pu(1.1,.5)(t))
    rig(sh,Tr((0,(0,-1.1,-.1)),(T3-.01,(0,-1.1,-.1)),(T3,(0,0,-.1),'s'))); fr=light('frt','AREA',(-3.0,-9.5,2.6),0,(1,.93,.84),2.6,aim=(0,0,-.6)); fr.visible_glossy=False; sh.ex.append(lambda t,f:(fr.data.__setattr__('energy',430 if T3<=t<OFF else 0),KI(fr.data,'energy',f)))
    beams(sh,lambda t:(1 if T3<t<OFF else 0)); confetti(sh,170,T3,c=(0,-.6,-.6),sp=5.4); PL=[(-.75,-5.6,.55,0,-1.1,.42,40),(.95,-5.2,.20,0,-1.1,.46,40),(-.25,-4.9,.75,0,-1.1,.55,40),(.70,-5.5,.65,0,-1.1,.42,40),(-1.05,-5.1,.10,0,-1.1,.46,40)]
    film(sh,(0,PL[0]),*[(i*WB,PL[i],dict(how='punch',w=.24)) for i in range(1,5)],(5*WB,(-.1,-5.9,.55,0,-1.1,.40,40),dict(how='punch',w=.24,to=(.05,-3.9,.62,0,-1.1,.56,40),d=3*WB,e='i')),(T3,(-.8,-12.4,-.35,0,.2,-.42,43),dict(how='cut')),(T3+3*WB,(-5.2,-9.4,-2.1,.1,0,-.05,36),dict(w=1.9)),(b0+.5,(.4,-11.2,-.55,0,.1,-.55,43),dict(w=1.7)))
    for i in range(1,8): sh.x(i*WB,i*WB+.05,'neg' if i%2 else 'green')
    sh.x(T3+.10,T3+.16,'neg'); sh.sfx(T3,'boom','crowd'); sh.sfx(b0+.3,'crowd'); sh.sfx(OFF,'boom'); sh.sfx(OFF+.1,'crowd'); sh.sfx(D_-.76,'relay','down'); return sh
ALL=INTRO+['cannon','guil1','guil2','cof1','cof2','cof3','toa1','toa2','fin1','fin2','fin3','bis','idc','idd','idh','w1','w2','w3','l1','l2','l3','pro']
