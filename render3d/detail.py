# Мелкие детали будки и сцены. Всё неподвижное сшивается по материалам в несколько сеток, чтобы показ не тормозил
from kit import *
from kit import _m
def grime(m,dirt=(.02,.012,.008),amt=.6,sc=3.2,scr=0):   # потёртости и грязь прямо в материале
    nt=m.node_tree
    if nt.nodes.get('grime'): return m
    b=nt.nodes['Principled BSDF']; i=b.inputs['Base Color']; n=nt.nodes.new; l=nt.links.new; tc=n('ShaderNodeTexCoord'); z=n('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc; z.inputs['Detail'].default_value=8; z.inputs['Roughness'].default_value=.68; l(tc.outputs['Object'],z.inputs['Vector']); r=n('ShaderNodeMapRange'); r.inputs[1].default_value=.47; r.inputs[2].default_value=.72; r.inputs[4].default_value=amt; l(z.outputs[0],r.inputs[0])
    x=n('ShaderNodeMix'); x.data_type='RGBA'; x.name='grime'; l(r.outputs[0],x.inputs[0]); src=i.links[0].from_socket if i.links else None
    if src: l(src,x.inputs[6])
    else: x.inputs[6].default_value=i.default_value[:]
    x.inputs[7].default_value=(*dirt,1); l(x.outputs[2],i); ro=b.inputs['Roughness']
    if not ro.links: q=n('ShaderNodeMapRange'); q.inputs[1].default_value=.35; q.inputs[2].default_value=.75; q.inputs[3].default_value=max(.06,ro.default_value*.75); q.inputs[4].default_value=min(1,ro.default_value*1.25+.30); l(z.outputs[0],q.inputs[0]); l(q.outputs[0],ro)
    return m
class Acc:
    def __init__(s): s.d={}
    def add(s,m,v,f,T=None,sm=True):
        v=np.asarray(v,float).reshape(-1,3); f=np.asarray(f).reshape(-1,4)
        if T is not None: v=v@np.array(T.to_3x3()).T+np.array(T.translation)
        s.d.setdefault((m.name,sm),[m,[],[],0]); q=s.d[(m.name,sm)]; q[1].append(v); q[2].append(f+q[3]); q[3]+=len(v)
    def box(s,m,c,d,rot=(0,0,0),b=.008):   # брусок со снятой фаской
        d=np.array(d,float)/2; b=min(b,*(d*.45)); V=[]; ix={}
        for a in range(3):
            for g in np.ndindex(2,2,2): sg=np.array(g)*2-1; p=sg*d; k=[i for i in range(3) if i!=a]; p[k[0]]-=sg[k[0]]*b; p[k[1]]-=sg[k[1]]*b; ix[(a,)+g]=len(V); V.append(p)
        F=[]
        for a in range(3):
            k=[i for i in range(3) if i!=a]
            for q in (0,1):
                r=[]
                for u,w in ((0,0),(1,0),(1,1),(0,1)): g=[0]*3; g[a]=q; g[k[0]]=u; g[k[1]]=w; r.append(ix[(a,*g)])
                F.append(r if (q==1)^(a==1) else r[::-1])
        for a in range(3):   # рёбра вдоль оси a
            k=[i for i in range(3) if i!=a]
            for u,w in np.ndindex(2,2):
                def I(x,q): g=[0]*3; g[a]=q; g[k[0]]=u; g[k[1]]=w; return ix[(x,*g)]
                r=[I(k[0],0),I(k[0],1),I(k[1],1),I(k[1],0)]; F.append(r if ((u==w)^(a==1)) else r[::-1])
        for g in np.ndindex(2,2,2): F.append([ix[(0,*g)],ix[(1,*g)],ix[(2,*g)],ix[(2,*g)]])
        s.add(m,V,F,Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4(),False)
    def lathe(s,m,prof,c=(0,0,0),rot=(0,0,0),seg=24,sc=(1,1,1),wob=None):
        A=np.linspace(0,2*PI,seg,endpoint=False); P=np.array(prof,float); K=len(P); w=1 if wob is None else (1+wob[0]*np.cos(A*wob[1]))[:,None]; R=P[None,:,0]*w; v=np.stack([np.sin(A)[:,None]*R,-np.cos(A)[:,None]*R,np.tile(P[:,1],(seg,1))],-1).reshape(-1,3); i,q=np.meshgrid(np.arange(seg),np.arange(K-1),indexing='ij'); j=(i+1)%seg; f=np.stack([i*K+q,j*K+q,j*K+q+1,i*K+q+1],-1); s.add(m,v,f,Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*sc,1)))
    def ball(s,m,c,r,u=10,v=7,sc=(1,1,1)): a=np.linspace(0,PI,v); s.lathe(m,[(r*math.sin(x),-r*math.cos(x)) for x in a],c,seg=u,sc=sc)
    def cyl(s,m,a,b,r,seg=14,r2=None):
        a,b=Vector(a),Vector(b); h=(b-a).length; T=Matrix.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4(); r2=r if r2 is None else r2; A=np.linspace(0,2*PI,seg,endpoint=False); K=4; P=[(0,0),(r,0),(r2,h),(0,h)]; v=np.array([[math.sin(t)*p,-math.cos(t)*p,z] for t in A for p,z in P]); i,q=np.meshgrid(np.arange(seg),np.arange(3),indexing='ij'); j=(i+1)%seg; s.add(m,v,np.stack([i*K+q,j*K+q,j*K+q+1,i*K+q+1],-1),T)
    def tube(s,m,P,r,seg=8,closed=False):
        P=np.array(P,float); K=len(P); r=np.broadcast_to(np.asarray(r,float),(K,)); T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.maximum(1e-9,np.linalg.norm(T,axis=1,keepdims=True)); N=np.cross(T[0],[.31,.17,.93]); V=[]; a=np.arange(seg)/seg*2*PI
        for k in range(K): N=N-T[k]*(N@T[k]); N/=max(1e-9,np.linalg.norm(N)); B=np.cross(T[k],N); V.append(P[k]+r[k]*(np.cos(a)[:,None]*N+np.sin(a)[:,None]*B))
        i,q=np.meshgrid(np.arange(K if closed else K-1),np.arange(seg),indexing='ij'); j=(i+1)%K; w=(q+1)%seg; s.add(m,np.concatenate(V),np.stack([i*seg+q,i*seg+w,j*seg+w,j*seg+q],-1))
    def spiral(s,m,c,r,z0,z1,turns,th,n=None,rot=(0,0,0)): t=np.linspace(0,1,n or int(turns*16)); P=np.stack([r*np.cos(t*turns*2*PI),r*np.sin(t*turns*2*PI),z0+(z1-z0)*t],-1); s.tube(m,P@np.array(Euler(rot).to_matrix()).T+np.array(c),th,7)
    def gear(s,m,c,r,w,n,rot=(0,0,0),hub=.2,holes=5):
        T=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4(); k=n*8; a=np.linspace(0,2*PI,k,endpoint=False); ph=(a*n/(2*PI))%1; R=r*np.where((ph>.22)&(ph<.62),1,.90); inr=r*.70; V=[]; ring=lambda R,z: V.append(np.stack([R*np.cos(a),R*np.sin(a),0*a+z],-1))
        for q,z in ((inr+0*a,-w/2),(R,-w/2),(R,w/2),(inr+0*a,w/2)): ring(q,z)
        i,q=np.meshgrid(np.arange(4),np.arange(k),indexing='ij'); j=(i+1)%4; p=(q+1)%k; s.add(m,np.concatenate(V),np.stack([i*k+q,i*k+p,j*k+p,j*k+q],-1),T,False)
        for h in range(holes): t=h/holes*2*PI; d=Vector((math.cos(t),math.sin(t),0)); s.cyl(m,T@(d*r*hub*.8),T@(d*inr*1.03),r*.075,8,r*.055)
        s.lathe(m,[(0,-w*.9),(r*hub,-w*.9),(r*hub*1.1,-w*.5),(r*hub*1.1,w*.5),(r*hub,w*.9),(r*hub*.45,w*.9),(r*hub*.4,w*1.3),(0,w*1.3)],T.translation,T.to_euler(),20)
    def text(s,*a): pass
    def out(s,p,pre='dt'):
        r=[]
        for (n,sm),(m,v,f,_) in s.d.items():
            o=npmesh(pre+'_'+n,np.concatenate(v),np.concatenate(f),None,m,p,smooth=True); r.append(o)
            if sm or True: o.data.set_sharp_from_angle(angle=.62)
        return r
def text(t,m,p,loc,rot,size,ext=.006,font=None):
    c=bpy.data.curves.new('tx','FONT'); c.body=t; c.align_x='CENTER'; c.align_y='CENTER'; c.size=size; c.extrude=ext; c.bevel_depth=.0015; c.materials.append(m); f=next((q for q in bpy.data.fonts if 'swald' in q.name),None)
    if f: c.font=f
    return link(bpy.data.objects.new('tx',c),p,loc,rot)
BAL=[(0,0),(.052,0),(.052,.05),(.040,.06),(.044,.09),(.028,.11),(.026,.16),(.040,.26),(.046,.36),(.040,.50),(.026,.68),(.024,.74),(.040,.76),(.040,.79),(.026,.81),(.050,.86),(.050,.93),(.054,.94),(.054,1.),(0,1.)]
def details(b):
    r,w,cab,d=b.root,b.wing,b.cab,b.drum; R=b.R; M=mat; brass=M('brass'); gold=M('goldp'); chrome=M('chrome'); dark=M('darkp'); red=M('redd',(.26,.010,.016),.34,coat=.6,bump=.08,bscale=30); cream=M('creamd',(.56,.47,.33),.42,coat=.4,bump=.08,bscale=26); iron=M('irond',(.045,.045,.050),.42,.9,bump=.15,bscale=30); wood=M('woodd',(.13,.055,.022),.42,coat=.45,bump=.25,bscale=12); leath=M('leath',(.16,.060,.022),.48,coat=.2,bump=.30,bscale=60); leat2=M('leat2',(.03,.075,.070),.50,coat=.2,bump=.30,bscale=60); leat3=M('leat3',(.20,.022,.020),.46,coat=.2,bump=.30,bscale=60); rope_=M('ropem',(.30,.21,.11),.85,bump=.5,bscale=90); bone=M('boned',(.62,.55,.42),.40,coat=.3,bump=.1,bscale=30); wax=M('wax',(.62,.50,.34),.35,coat=.3,sss=.2); cop=M('copper',(.55,.16,.05),.25,1.); vio=M('vio')
    for n,c,a,sc in (('brass',(.10,.045,.012),.75,4),('goldp',(.05,.022,.006),.7,5),('redp2',(.045,.004,.004),.8,2.6),('cabp',(.004,.007,.012),.75,2.4),('vio',(.006,.003,.008),.7,3),('ledge',(.008,.010,.010),.7,2.2),('polec',(.10,.065,.035),.7,3.4),('poler',(.07,.004,.004),.7,3),('stagef',(.006,.004,.003),.8,1.6),('chrome',(.06,.05,.045),.6,5)):
        if n in _m: grime(_m[n],c,a,sc)
    for q in (red,cream,iron,wood,leath,leat2,leat3): grime(q,(.012,.008,.006),.65,4.2)
    # ---- прилавок и тумба
    A=Acc(); f=-.945
    for i in range(5): A.box(M('ledge'),(0,-.88+i*.118,-1.088),(2.96,.112,.012),b=.004)
    for i in range(46): A.box(gold,(-1.46+i*2.92/45,f+.012,-1.215),(.034,.045,.050),b=.006)
    A.box(brass,(0,f+.02,-1.255),(3.0,.05,.022)); A.box(M('cabp'),(0,-.36,-1.28),(2.98,1.10,.05),b=.012); A.box(M('cabp'),(0,-.36,-3.075),(3.10,1.16,.13),b=.03); A.box(brass,(0,-.955,-3.00),(3.06,.03,.025)); A.box(brass,(0,-.955,-3.145),(3.12,.03,.022))
    for i in range(16): x=-1.44+i*.192; A.ball(brass,(x,f-.010,-1.140),.014)
    for q in (-1,1): A.box(brass,(q*1.455,-.90,-1.139),(.11,.12,.112),b=.012); [A.ball(iron,(q*(1.44+.03*k),f-.018,-1.139+.03*k),.008) for k in (-1,1)]
    for x in (-1.425,-.477,.477,1.425):   # точёные колонки между панелями
        A.lathe(gold,[(p,-3.0+z*1.70) for p,z in BAL],(x,-.905,0),seg=20); A.spiral(brass,(x,-.905,0),.040,-2.62,-1.86,5,.009)
    for q in (-1,0,1):
        X=q*.95
        for sx,sz,ln,vr in ((0,.70,.62,0),(0,-.70,.62,0),(-.31,0,1.40,1),(.31,0,1.40,1)): A.box(gold,(X+sx,-.884,-2.15+sz),(ln if not vr else .018,.018,ln if vr else .018),b=.005)
        for sx in (-1,1):
            for sz in (-1,1): A.lathe(brass,[(0,.030),(.018,.028),(.022,.016),(.052,.012),(.060,0),(0,0)],(X+sx*.31,-.884,-2.15+sz*.70),(PI/2,0,0),24,wob=(.10,8)); 
        for i in range(15): z=-2.90+i*.107; [A.ball(brass,(X+sx*.41,-.898,z),.010) for sx in (-1,1)]
    def scroll(m,c,s,fx=1,fz=1,th=.014):   # завиток
        t=np.linspace(0,1,34); a=t*2*PI*1.35; rr=.115*(1-t*.80); P=np.stack([c[0]+fx*s*(rr*np.cos(a)-.02),0*t+c[1],c[2]+fz*s*(rr*np.sin(a))],-1); A.tube(m,P,th*s*(1.25-.7*t),7); A.ball(m,tuple(P[-1]),th*s*1.5)
        q=np.linspace(0,1,14); P=np.stack([c[0]+fx*s*(.095+.03*np.sin(q*3)),0*q+c[1],c[2]-fz*s*q*.30],-1); A.tube(m,P,th*s*(1.2-.9*q),7)
        for k in range(4): u=.12+k*.20; A.ball(m,(c[0]+fx*s*(.135+.02*k%2),c[1],c[2]-fz*s*u*.30/.3*.30),.020*s,8,6,(1.5,.5,.8))
    for q in (-1,1):
        X=q*.95
        for fx in (-1,1): scroll(gold,(X+fx*.12,-.892,-2.52),1.0,fx,-1); scroll(gold,(X+fx*.12,-.892,-2.62),.62,fx,1)
    # правая панель: лоток билета. левая: монетоприёмник, решётка, ручка
    A.box(brass,(.95,-.890,-1.60),(.52,.020,.13),b=.01); [A.ball(iron,(.95+x*.235,-.903,-1.60+z*.045),.010) for x in (-1,1) for z in (-1,1)]; A.box(brass,(.95,-.925,-1.635),(.46,.07,.012),b=.004)
    A.box(brass,(-.95,-.890,-1.66),(.46,.022,.26),b=.012); [A.box(dark,(-.95,-.902,-1.60+i*-.026),(.34,.006,.012),b=.002) for i in range(6)]; [A.ball(iron,(-.95+x*.20,-.903,-1.66+z*.105),.010) for x in (-1,1) for z in (-1,1)]
    A.lathe(brass,[(0,.05),(.055,.05),(.065,.035),(.065,.0),(.08,0)],(-.95,-.885,-2.10),(PI/2,0,0),32); A.box(dark,(-.95,-.938,-2.10),(.012,.010,.075),b=.002)
    A.cyl(iron,(1.30,-.88,-2.15),(1.30,-1.04,-2.15),.022); A.cyl(brass,(1.30,-1.03,-2.15),(1.30,-1.03,-2.38),.016); A.lathe(red,[(0,0),(.028,.0),(.036,.05),(.028,.11),(0,.12)],(1.30,-1.03,-2.38),(PI/2,0,0),16)
    for i in range(12): t=i/12*2*PI; A.ball(iron,(.39*math.cos(t),-.925,-1.98+.312*math.sin(t)),.011)
    # предметы на прилавке: не мешают рукам
    S=Acc(); z0=-1.082; bx,by=-1.26,-.74
    S.lathe(dark,[(0,0),(.105,0),(.105,.018),(.09,.026),(0,.026)],(bx,by,z0)); S.lathe(brass,[(.088,.026),(.090,.035),(.080,.075),(.050,.105),(.014,.115),(.010,.13),(.018,.134),(.018,.144),(0,.148)],(bx,by,z0),seg=32)
    rg=np.random.default_rng(6)
    for (x,y,n) in ((-1.03,-.80,7),(-1.10,-.70,4),(-.98,-.69,3)):
        for i in range(n): S.lathe([brass,cop][int(rg.random()>.7)],[(0,.0),(.040,.0),(.042,.004),(.040,.011),(.034,.012),(.033,.009),(0,.009)],(x+rg.normal(0,.004),y+rg.normal(0,.004),z0+i*.0118),seg=20)
    cx,cy=1.30,-.72; S.lathe(brass,[(0,0),(.095,0),(.10,.012),(.03,.03),(.026,.05),(.052,.06),(.056,.075),(0,.075)],(cx,cy,z0)); S.lathe(wax,[(0,.07),(.036,.07),(.038,.12),(.036,.23),(.030,.245),(.012,.235),(0,.236)],(cx,cy,z0),seg=20,wob=(.06,5)); [S.tube(wax,[(cx+.037*math.cos(a),cy+.037*math.sin(a),z0+h) for h in np.linspace(.235,.235-l,6)],[.006,.007,.007,.008,.010,.006],6) for a,l in ((3.6,.10),(4.4,.06),(5.2,.13),(2.6,.05))]; S.cyl(iron,(cx,cy,z0+.232),(cx+.004,cy,z0+.262),.003)
    px=1.07
    for q in (0,1):   # кости
        c=(px+.085*q,-.78+.05*q,z0+.036); S.box(bone,c,(.070,.070,.070),(0,0,.5+q*.9),b=.012); e=Euler((0,0,.5+q*.9)).to_matrix(); [S.ball(dark,tuple(Vector(c)+e@Vector((x*.017,-.0352,z*.017))),.0062,8,5) for x,z in (((-1,1),(0,0),(1,-1)),((-1,-1),(-1,1),(1,1),(1,-1),(0,0)))[q]]; [S.ball(dark,tuple(Vector(c)+e@Vector((x*.017,z*.017,.0352))),.0062,8,5) for x,z in ((-1,1),(1,-1))]
    # ---- барабан: ламбрекен, заклёпки, пояса
    B=Acc(); P=lambda a,z,o=0.:(math.sin(a)*(R+o),-math.cos(a)*(R+o),z)
    for z in (.105,.915): B.tube(gold,[P(a,z,.012) for a in np.linspace(-1.72,1.72,90)],.016)
    for z in (.045,.975): [B.ball(brass,P(a,z,.004),.016,8,6) for a in np.linspace(-1.68,1.68,76)]
    register(b,S,A,brass,chrome,iron,cop,dark,cream,wood); b.det=A.out(r,'dtb')+B.out(d,'dtd'); b.props=empty('cprops',r); S.out(b.props,'dtp'); prim('sph','flame',emi_('flamem',(1,.42,.08),14),b.props,(1.304,-.72,z0+.292),r=.016,u=12,v=10).scale=(1,1,2.1)
    text('ШОУ НАЧИНАЕТСЯ ЗА ОДНУ МОНЕТУ',gold,r,(0,-.972,-1.139),(PI/2,0,0),.050,.003); text('БИЛЕТ',dark,cab,(.95,-.901,-1.555),(PI/2,0,0),.042,.002); text('МОНЕТА',dark,cab,(-.95,-.904,-1.762),(PI/2,0,0),.042,.002)
    # ---- крутящиеся шестерни
    b.gears=[]
    def gear(p,c,R_,n,sp,m=brass,rot=(PI/2,0,0),w_=.05):
        e=empty('ge',p,c,rot); G=Acc(); G.gear(m,(0,0,0),R_,w_,n,holes=5 if R_>.2 else 3); G.out(e,'dtg'); b.gears.append((e,sp))
    gear(cab,(-.09,-.905,-1.95),.155,14,.8,w_=.018); gear(cab,(.135,-.903,-2.04),.095,9,-.8*14/9,cop,w_=.018); gear(cab,(.115,-.903,-1.82),.075,7,-1.6,iron,w_=.018)
def emi_(n,c,e):
    m=mat(n,tuple(x*.2 for x in c),.4,emit=c,es=e); return m
def fringe(b): pass
def turn(b,t,f=None):   # шестерни идут по времени сцены, поэтому заедают и крутятся назад вместе со всем
    for e,sp in b.gears:
        e.rotation_euler[1 if False else 1]=0; e.rotation_euler=(PI/2,sp*t,0)
        if f is not None: KI(e,'rotation_euler',f)

def register(b,S,A,brass,chrome,iron,cop,dark,cream,wood):   # на заднем прилавке: слева кассовый аппарат, справа бутылки и стаканы
    M=mat; gl=M('glassb',(.10,.30,.34),.04,coat=1.); gr=M('glassg',(.02,.12,.06),.05,coat=1.); am=M('glassa',(.30,.10,.015),.05,coat=1.); z=-.65; cx,cy=-1.42,1.18; T=Euler((0,0,.35)).to_matrix(); g=lambda x,y,q:tuple(Vector((cx,cy,z))+T@Vector((x,y,q))); a=(0,0,.35)
    S.box(chrome,g(0,0,.09),(.50,.40,.18),a,b=.02); S.box(brass,g(0,-.205,.09),(.44,.02,.12),a,b=.008); S.ball(iron,g(0,-.225,.09),.016)
    S.box(chrome,g(0,.05,.29),(.46,.26,.24),a,b=.05); S.box(brass,g(0,.08,.47),(.40,.14,.14),a,b=.03); S.box(cream,g(0,.005,.475),(.32,.012,.09),a,b=.004)
    for i in range(3):
        for k in range(6): S.lathe([cream,cream,cop][i],[(0,.014),(.017,.012),(.020,0),(0,0)],g(-.175+.07*k,-.085-.030*i,.33-.055*i),(1.05,0,.35),12); S.cyl(iron,g(-.175+.07*k,-.085-.030*i,.33-.055*i),g(-.175+.07*k,-.02,.27-.055*i),.005,6)
    S.cyl(iron,g(.26,.05,.24),g(.33,-.05,.44),.012); S.ball(cop,g(.33,-.05,.46),.030)
    BT=[(0,0),(.050,0),(.054,.01),(.054,.20),(.046,.25),(.020,.30),(.018,.40),(.023,.405),(.023,.425),(0,.425)]; GL=[(0,.012),(.030,.012),(.034,.0),(.040,.12),(.037,.12),(.031,.02),(0,.02)]; rg=np.random.default_rng(4)
    for i,(x,y,k,m) in enumerate([(1.12,1.02,1.05,gr),(1.27,1.12,.92,am),(1.44,1.06,1.18,gl),(1.60,1.22,1.0,gr),(1.36,1.28,1.25,am)]): S.lathe(m,[(r*1.05,h*k) for r,h in BT],(x,y,z),seg=24); S.box(cream,(x,y-.056,z+.11*k),(.070,.004,.085),b=.002)
    for x,y in ((.96,.90),(1.06,.84),(1.52,.92),(1.66,1.02)): S.lathe(gl,GL,(x,y,z),seg=24)
    for i in range(3): S.lathe(gl,GL,(1.30+.09*i,.88,z),seg=24)
