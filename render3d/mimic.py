# Мимика: сдвиги кожи для бровей, век, щёк и губ. Голова хранит сдвиги как атрибуты, силу каждого задают пустышки (по три числа в положении).
import numpy as np
SIDE=['brin','brout','brdn','squint','smile','frown','sneer','wide']; MID=['pucker','press','funnel','puff','under']   # первые восемь отдельно слева и справа
CH=[n+q for n in SIDE for q in 'RL']+MID+['jawx','lid','shr']; IX={n:i for i,n in enumerate(CH)}; N=len(CH)
_P=None
def marks():
    global _P
    if _P is None: import maxhead as M; P=M.landmarks(); _P=(P,M)
    return _P
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
g=lambda x,s: np.exp(-(x/s)**2)
def lower(w): return sm(.22,.62,w)   # мягкий рот: где уже нижняя губа
def fields(v,part,L=None):
    if part=='soft':   # одна кожа на верх и низ: поля верхней и нижней губы перетекают друг в друга в углах рта
        a,sd=fields(v,'up'); b,_=fields(v,'jaw'); q=np.asarray(L,np.float32)[None,:,None]; return a*(1-q)+b*q,sd
    if part=='face': part='up'
    P,M=marks(); x,y,z=v.T.astype(np.float64); ax=np.abs(x); s=np.sign(x); fr=sm(.10,-.06,y); zl=M.zlip(P,np.clip(x,-.15,.15)); u=z-zl; O={}
    def D(dx=0,dy=0,dz=0): return np.stack([np.broadcast_to(q,x.shape) for q in (dx,dy,dz)],-1)
    up=part!='jaw'; h=fr*sm(.40,.26,z)   # выше линии волос кожа стоит
    # брови: зона от верхнего века до середины лба
    bz=np.where(z>.10,g(z-.10,.105),g(z-.10,.052)); a=g(ax-.070,.070)*bz*h; O['brin']=D(-.004*s*a,-.006*a,.052*a)
    a=g(ax-.215,.085)*bz*h; O['brout']=D(.004*s*a,-.004*a,.046*a)
    a=g(ax-.095,.085)*bz*h; c=g(ax-.028,.020)*g(z-.10,.05)*h; O['brdn']=D(-s*.024*a,-.014*a-.012*c,-.040*a-.010*g(ax-.215,.08)*bz*h)
    # нижнее веко и щека вверх
    e=np.hypot((ax-.148)/1.25,z-.034); lo=sm(.045,.015,z)*fr; a=g(ax-.165,.085)*g(z+.045,.070)*lo; b=g(ax-.148,.075)*g(z-.012,.022)*lo; O['squint']=D(.008*s*a,-.026*a,.025*a+.010*b)
    # уголки рта
    C=.128; r=np.hypot((ax-C)/1.0,(z+.267)/.80); a=g(r,.080)*fr; ln=g(u,.050)*sm(.02,.13,ax)*sm(.24,.15,ax)*fr; ck=g(ax-.205,.070)*g(z+.165,.080)*fr
    k=np.maximum(a,.75*ln); O['smile']=D(s*.034*k+.012*s*ck,.016*k-.030*ck,.046*k+.020*ck); O['frown']=D(s*.008*a,.004*a,-.058*a)
    # верхняя губа и крыло носа
    if up: a=g(ax-.070,.050)*g(u-.030,.050)*fr; b=g(ax-.080,.035)*g(z+.165,.050)*fr; O['sneer']=D(0*a,-.008*a,.030*a+.016*b)
    else: O['sneer']=D()
    b=g(ax-.148,.080)*fr; O['wide']=D(0,0,b*(.020*g(z-.085,.030)-.008*g(z-.005,.022)))
    # губы: труба, сжатие, открытие, щёки, нижняя губа под зубы
    m=sm(.200,.090,ax)*fr; lip=(g(u-.028,.045) if up else g(u+.030,.050))*m; O['pucker']=D(-x*.40*lip,-.036*lip*g(x,.11),(-.006 if up else .006)*lip)
    q=sm(.175,.110,ax)*fr; O['press']=D(0,-.004*q*g(u,.04),q*(-.026*g(np.maximum(u-.012,0),.030) if up else .024*g(np.maximum(-u-.012,0),.034)))
    le=np.sqrt(np.clip(1-(x/.114)**2,0,1))*fr; O['funnel']=D(0,-.012*lip*g(x,.12),(.030*g(np.maximum(u-.010,0),.042) if up else -.044*g(np.maximum(-u-.014,0),.060))*le)   # губы раскрываются чечевицей, углы на месте
    a=g(ax-.215,.075)*g(z+.215,.095)*fr; O['puff']=D(s*.030*a,-.030*a,0*a)
    O['under']=D() if up else D(0,.020*m*g(u+.015,.030),.030*m*g(u+.015,.035))
    return np.stack([O[n] for n in SIDE+MID]).astype(np.float32), sm(-.035,.035,x).astype(np.float32)
def grin(v,part):   # постоянная ухмылка клоуна: рот шире и выше, щёки подняты, глаза прищурены (как на фото-образце)
    P,M=marks(); v=np.asarray(v,np.float64); x,y,z=v.T; fr=sm(.10,-.06,y); O,_=fields(v,part); O=dict(zip(SIDE+MID,O)); d=.66*O['smile']+.78*O['squint']+.20*O['sneer']+.22*O['brdn']
    r=g(np.maximum(np.abs(z+.262)-.03,0),.060)*fr*sm(.27,.12,np.abs(x)); jw=g(z+.375,.085)*sm(.20,-.05,y); d[:,2]+=.014*r; li=g(np.maximum(np.abs(x)-.075,0),.050)*fr; zl=M.zlip(P,np.clip(x,-.15,.15))
    d[:,2]+=(.017*g(np.maximum(z-zl-.012,0),.030) if part!='jaw' else -.012*g(np.maximum(zl-z-.012,0),.030))*li; d[:,0]+=.10*x*r+.115*x*jw; return d
def board(v,part,F):   # клоунская челюсть деревянная: у прорези кожа по обе стороны стоит, губы двигаются только внутри доски
    P,M=marks(); x,y,z=np.asarray(v,np.float64).T; e=np.abs(x)-M.XC; u=z-M.zlip(P,np.clip(x,-.15,.15)); q=sm(0,.055,-e) if part=='jaw' else 1-(1-sm(0,.055,e))*sm(.030,-.015,u); return F*q[None,:,None].astype(np.float32)
X=lambda **k:k
FACE=dict(   # значения: число сразу на обе стороны или (справа, слева); lid прибавляется к векам
 neu=X(press=.10),
 grin=X(smile=.95,squint=.45,brout=.35,brin=.15),
 sly=X(smile=(.25,1.),squint=(.65,.30),brout=(-.1,1.),brin=(0,.55),brdn=(.75,0),lid=.02),
 smug=X(smile=(.45,.65),brout=.55,brin=.25,squint=.30,lid=.09,press=.30),
 evil=X(brdn=1.,smile=.90,squint=.55,sneer=.35,brout=.25),
 angry=X(brdn=1.1,sneer=.85,frown=.55,squint=.50,wide=.25),
 surp=X(brin=1.1,brout=1.1,wide=1.,funnel=.45,pucker=.15),
 fear=X(brin=1.2,brout=.25,wide=1.,frown=.75,funnel=.25),
 sad=X(brin=1.1,brout=-.45,frown=.95,brdn=.25,lid=.06,under=0),
 laugh=X(smile=1.1,squint=.95,brin=.45,brout=.55,sneer=.40,lid=.03),
 dist=X(sneer=(.95,.35),brdn=.65,frown=.55,squint=.55),
 pain=X(squint=1.1,brdn=.95,sneer=.70,frown=.45,brin=.35,lid=.16),
 shout=X(brdn=.55,wide=1.,funnel=.80,sneer=.35,brout=.5,smile=.35),
 kiss=X(pucker=1.,brin=.5,lid=.3),puff=X(puff=1.,press=.8,brin=.7,wide=.4))
def vec(e):
    if not isinstance(e,str): return np.array(e,float)
    v=np.zeros(N)
    for k,q in FACE[e].items():
        if k in SIDE: q=q if isinstance(q,tuple) else (q,q); v[IX[k+'R']],v[IX[k+'L']]=q
        else: v[IX[k]]=q
    return v
# игра лиц по сценам: у каждой куклы своя дорожка (секунда сцены, выражение[, плавность])
PLAY=dict(
 pro=[[(0,'neu')]],
 in1=[[(0,'neu'),(.95,'neu'),(1.2,'dist'),(2.0,'sly'),(3.3,'neu'),(3.9,'surp'),(4.4,'neu'),(4.9,'pain')]],
 in2=[[(0,'neu'),(1.03,'neu'),(1.2,'surp'),(2.2,'surp'),(2.55,'grin'),(3.2,'grin'),(3.42,'laugh'),(4.2,'laugh'),(4.5,'sly'),(5.3,'grin'),(5.75,'sly'),(6.9,'sly'),(7.3,'evil')]],
 in3=[[(0,'smug'),(.8,'sad'),(1.15,'sly'),(1.30,'surp'),(2.95,'surp'),(3.3,'sly'),(3.6,'evil')]],
 in4=[[(0,'evil'),(1.50,'evil'),(1.66,'laugh'),(3.2,'laugh'),(3.38,'surp'),(4.35,'surp')],[(0,'neu'),(.4,'neu'),(.55,'surp')]],
 in5=[[(0,'sly'),(1.2,'sly'),(1.5,'smug'),(3.1,'smug'),(3.5,'surp'),(4.2,'grin'),(5.3,'grin'),(5.75,'sly'),(6.35,'sly'),(6.6,'evil'),(7.1,'evil'),(7.4,'laugh')]],
 in6=[[(0,'surp'),(.45,'surp'),(.8,'smug'),(1.7,'sly'),(2.4,'evil'),(3.9,'evil'),(4.15,'fear'),(5.2,'sad')]],
 in7=[[(0,'neu'),(.5,'smug'),(2.2,'smug'),(2.6,'grin'),(4.7,'grin'),(4.95,'shout'),(5.4,'smug'),(6.3,'smug'),(6.7,'sly'),(8.4,'evil'),(9.0,'neu'),(9.34,'neu'),(9.42,'shout'),(10.3,'shout'),(10.9,'laugh'),(13.6,'laugh')]],
 cannon=[[(0,'smug'),(.6,'grin'),(1.9,'grin'),(2.4,'smug'),(3.6,'sly'),(4.1,'angry'),(4.9,'smug'),(5.3,'sly'),(5.9,'grin'),(6.7,'laugh'),(7.1,'surp'),(7.4,'fear'),(7.9,'shout')]],
 guil1=[[(0,'grin'),(1.4,'grin'),(1.58,'surp'),(1.75,'pain'),(3.0,'pain'),(3.6,'sad'),(4.3,'sad'),(4.7,'sly'),(6.1,'sly'),(6.7,'angry'),(7.4,'grin'),(8.2,'grin'),(8.35,'surp'),(8.85,'fear'),(9.55,'sad'),(9.82,'shout')]],
 guil2=[[(0,'surp'),(.65,'surp'),(.9,'smug'),(1.3,'smug'),(1.5,'fear'),(2.0,'surp'),(2.6,'laugh'),(4.2,'laugh'),(4.6,'angry'),(6.0,'angry'),(6.4,'shout')]],
 cof1=[[(0,'sly'),(1.2,'sly'),(1.6,'grin'),(2.4,'grin'),(2.7,'sad'),(3.5,'evil'),(4.2,'laugh'),(4.7,'neu')]],
 toa1=[[(0,'smug'),(.8,'smug'),(1.3,'grin'),(2.6,'grin'),(3.8,'smug'),(4.1,'fear'),(4.8,'surp'),(5.4,'smug'),(5.9,'smug'),(6.3,'surp'),(6.9,'shout'),(8.0,'shout'),(8.4,'grin'),(9.4,'smug'),(10.6,'sly'),(11.2,'surp'),(11.6,'pain'),(11.9,'shout')]],
 fin1=[[(0,'neu'),(.5,'neu'),(.75,'surp'),(1.7,'surp'),(2.3,'grin'),(3.2,'sly'),(4.4,'grin'),(5.2,'sly'),(6.6,'smug'),(7.1,'evil')]],
 fin2=[[(0,'smug'),(1.0,'grin'),(2.4,'grin'),(3.0,'sly'),(3.80,'surp'),(6.3,'surp'),(6.6,'smug')]],
 fin3=[[(0,'surp'),(.7,'sly'),(1.8,'sly'),(2.15,'shout'),(2.6,'laugh')]],
 bis=[[(0,'evil'),(5.4,'evil'),(5.7,'laugh')],[(0,'smug'),(5.4,'smug'),(5.7,'grin')],[(0,'laugh'),(9.8,'laugh')],[(0,'grin'),(5.4,'grin'),(5.7,'laugh')],[(0,'sly'),(5.4,'sly'),(5.7,'grin')]],
 idc=[[(0,'grin'),(1.1,'grin'),(1.7,'sly'),(2.8,'sly'),(3.5,'grin'),(4.5,'grin')]],idd=[[(0,'evil'),(1.3,'evil'),(1.8,'angry'),(2.7,'sly'),(3.3,'sly'),(4.0,'evil'),(4.5,'evil')]],idh=[[(0,'smug'),(1.0,'smug'),(1.6,'grin'),(3.0,'grin'),(3.6,'smug'),(4.5,'smug')]],
 w1=[[(0,'surp'),(.9,'smug'),(1.7,'grin'),(2.7,'grin'),(3.0,'angry'),(3.9,'angry')]],w2=[[(0,'sad'),(.9,'sad'),(1.2,'grin')]],w3=[[(0,'angry'),(.55,'angry'),(.95,'smug'),(1.7,'grin')]],
 l1=[[(0,'laugh'),(.7,'laugh'),(1.2,'evil'),(2.3,'grin'),(3.0,'sly')]],l2=[[(0,'pain'),(1.0,'pain'),(1.9,'sly'),(2.8,'sly'),(3.3,'laugh')]],l3=[[(0,'neu'),(.2,'neu'),(.35,'laugh')]])
INNER=dict(in3='evil',fin2='evil')
def ease(x): return x*x*x*(x*(6*x-15)+10)
def track(name,i):
    L=PLAY.get(name); K=[(k[0],vec(k[1])) for k in (L[i] if L and i<len(L) else [(0,'neu')])]
    def f(t):
        if t<=K[0][0]: return K[0][1]
        for a,b in zip(K,K[1:]):
            if t<b[0]: return a[1]+(b[1]-a[1])*ease((t-a[0])/(b[0]-a[0]))
        return K[-1][1]
    return f
# --- узлы: одна группа на все головы ---
def group():
    import bpy
    ng=bpy.data.node_groups.get('Мимика')
    if ng: return ng
    ng=bpy.data.node_groups.new('Мимика','GeometryNodeTree'); I=ng.interface; I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    for i in range(8): I.new_socket(f'К{i}',in_out='INPUT',socket_type='NodeSocketObject')
    n=ng.nodes.new; l=ng.links.new; gi=n('NodeGroupInput'); go=n('NodeGroupOutput'); W=[]
    for i in range(8):
        o=n('GeometryNodeObjectInfo'); o.transform_space='ORIGINAL'; l(gi.outputs[i+1],o.inputs['Object']); s=n('ShaderNodeSeparateXYZ'); l(o.outputs['Location'],s.inputs[0]); W+=list(s.outputs)
    def at(name,t): a=n('GeometryNodeInputNamedAttribute'); a.data_type=t; a.inputs['Name'].default_value=name; return a.outputs['Attribute']
    sd=at('sd','FLOAT'); acc=None
    for i,q in enumerate(SIDE+MID):
        if i<8: m=n('ShaderNodeMix'); m.data_type='FLOAT'; l(sd,m.inputs[0]); l(W[2*i],m.inputs[2]); l(W[2*i+1],m.inputs[3]); w=m.outputs[0]
        else: w=W[8+i]
        d=at('m_'+q,'FLOAT_VECTOR'); v=n('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; l(d,v.inputs[0]); l(w,v.inputs[1]); acc and l(acc,v.inputs[2]); acc=v.outputs[0]
    for i in range(3):   # мягкая челюсть: угол, угол в квадрате, вбок
        d=at('j_%d'%i,'FLOAT_VECTOR'); v=n('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; l(d,v.inputs[0]); l(W[21+i],v.inputs[1]); l(acc,v.inputs[2]); acc=v.outputs[0]
    sp=n('GeometryNodeSetPosition'); l(gi.outputs[0],sp.inputs['Geometry']); l(acc,sp.inputs['Offset']); l(sp.outputs[0],go.inputs[0]); return ng
JAW=dict(host=(.05,.100),devil=(.13,.080),robo=(.04,.105),clown=(.06,.098),lux=(.34,.040))   # сколько челюсть поворачивается и сколько падает прямо вниз
def attach(o,part,ctrl,w=None,kind=''):   # модификатор на кусок головы
    me=o.data
    if 'sd' not in me.attributes:
        v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); F,sd=fields(v,part if w is None else 'soft',None if w is None else lower(w)); F=board(v,part,F) if kind=='clown' else F
        for q,d in zip(SIDE+MID,F): a=me.attributes.new('m_'+q,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',d.ravel())
        me.attributes.new('sd','FLOAT','POINT').data.foreach_set('value',sd)
        if w is not None:   # те же движения, что у зубов на челюсти, с весом кожи
            R,dr=JAW[kind]; x,y,z=v.T-np.array([[0],[.05],[-.20]]); q=w[:,None]
            for i,d in enumerate((np.stack([0*x,-R*z,R*y-dr],-1),np.stack([0*x,-R*R/2*y,-R*R/2*z],-1),np.stack([.35*z-.25*y+.05,.25*x,-.35*x],-1))): a=me.attributes.new('j_%d'%i,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',(d*q).astype(np.float32).ravel())
    ng=group(); m=o.modifiers.new('Мимика','NODES'); m.node_group=ng; S=[s.identifier for s in ng.interface.items_tree if s.in_out=='INPUT' and s.socket_type=='NodeSocketObject']
    for k,c in zip(S,ctrl): getattr(m.properties.inputs,k).value=c
    return m
