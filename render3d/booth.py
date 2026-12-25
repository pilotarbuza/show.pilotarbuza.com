from kit import *
def neon(txt,font,m,p,size=.5): pass
class Booth:
    """Будка-автомат: барабан-вывеска с лампами, неон, две лампы под козырьком, стойки, прилавок, тумба"""
    def __init__(s,font=None):
        rng=np.random.default_rng(3); s.root=empty('booth'); r=s.root; s.R=1.72; R=s.R; s.bulbs=[]; s.sets=[]
        chrome=mat('chrome',(.42,.60,.66),.16,1.); gold=mat('goldp',(.42,.24,.035),.34,.55,bump=.10,bscale=22); red=mat('redp',(.20,.008,.010),.30,coat=.6,bump=.06,bscale=25); dark=mat('darkp',(.008,.012,.016),.35,coat=.4); wood=mat('ledge',(.035,.060,.060),.22,coat=.8,bump=.12,bscale=9); brass=mat('brass',(.80,.52,.20),.18,1.); vio=mat('vio',(.035,.012,.055),.35,coat=.4,bump=.08,bscale=30)
        # барабан: центр над куклой, радиус R
        s.crown=empty('crown',r,(0,0,0)); K_=1.16; s.drum=empty('drum',s.crown,(0,2.95,.80),(0,0,0),(K_,)*3); d=s.drum; H=1.02
        def arc(n,prof,m,a0,a1,seg=60): return lathe(n,prof,m,d,seg,a0,a1)
        band=[(R,.0),(R,H)]; arc('dr',band,mat('redp2',(.66,.235,.010),.62,coat=.04,bump=.16,bscale=9),-1.75,1.75,120)
        for z in (-.02,H+.02): lathe('rim',[(R-.02,z-.075),(R+.075,z-.075),(R+.10,z-.045),(R+.10,z+.045),(R+.075,z+.075),(R-.02,z+.075)],brass,d,96)
        lathe('ceil',[(0,-.04),(R-.02,-.09)],dark,d,64); lathe('top',[(0,H+.05),(R,H+.05)],dark,d,64)
        s.bm=[]
        for g in range(6): s.bm.append(bulbmat('bulb%d'%g))
        me=None
        for row,(z,n,up) in enumerate([(H+.13,44,1),(-.13,44,-1)]):
            for i in range(n):
                a=-1.66+3.32*(i+.5*(row%2))/(n-1); rr=R+.055; o=prim('sph','bl',s.bm[(i*2+row)%6],d,(math.sin(a)*rr,-math.cos(a)*rr,z+(.030*up)),r=.050,u=20,v=12) if me is None else link(bpy.data.objects.new('bl',me),d,(math.sin(a)*rr,-math.cos(a)*rr,z+.030*up))
                if me is None: me=o.data; me.materials.clear(); me.materials.append(None)
                o.material_slots[0].link='OBJECT'; o.material_slots[0].material=s.bm[(i*2+row)%6]; o.scale=(1,1,1.18); s.bulbs.append((o,a,row))
        # неоновые буквы трубкой по контуру
        s.nm=emi('neonR',(1,.012,.012)); s.nm2=emi('neonG',(1,.36,.03)); f=bpy.data.fonts.load(font) if font else None; s.letters=[]
        def word(t,a0,a1,z,size,m,plate):
            n=len(t); wd=[dict(М=1.22,Г=.80,Р=.94,Е=.86,Л=1.06,Д=1.10).get(c,1.) for c in t]; tot=sum(wd); go=dict(Г=.10)
            for i,ch in enumerate(t):
                if ch==' ': continue
                a=a0+(a1-a0)*(sum(wd[:i])+wd[i]*(.5+go.get(ch,0)))/tot
                for q,(dep,ofs,mm) in enumerate([(.028,0,mat('pl%d'%i,(.40,.010,.014),.28,coat=.8,bump=.10,bscale=26,emit=(1,.015,.02),es=0)),(0,.05,emi('neon%d'%i,(1,.012,.012)))]):
                    c=bpy.data.curves.new('L','FONT'); c.body=ch; c.align_x='CENTER'; c.align_y='CENTER'; c.size=size; c.extrude=dep
                    if f: c.font=f
                    if q: c.fill_mode='NONE'; c.bevel_depth=.0125; c.bevel_resolution=2; c.offset=-.010
                    c.materials.append(mm); o=link(bpy.data.objects.new('L',c),d,(math.sin(a)*(R+.03+ofs),-math.cos(a)*(R+.03+ofs),z),(PI/2,0,a)); s.letters.append(o)
        pl=mat('pl1',(.40,.010,.014),.28,coat=.8,bump=.10,bscale=26,emit=(1,.015,.02),es=0); s.plm=pl
        word('МОРГЕНЛЭНД',-1.07,1.07,.52,.66,s.nm,pl)
        # лампы под козырьком
        s.lampm=emi('lampm',(1,.24,.03)); s.lamps=[]; s.lpos=[]
        for q in (-1,1):
            g=empty('lamp',s.crown,(q*.98,1.30,.24),(.30,q*.22,0),(1.95,)*3); lathe('shade',[(.03,.14),(.05,.12),(.075,.05),(.19,-.03),(.195,-.04),(.185,-.035),(.07,.04),(.0,.05)],mat('copper',(.55,.16,.05),.25,1.),g,40); prim('sph','lb',s.lampm,g,(0,0,-.02),r=.065); tube('arm',[(0,0,.12),(q*.04,.05,.20),(q*.02,.12,.30)],.009,brass,g); s.lamps.append(light('ll','POINT',(q*.96,1.14,.02),0,(1,.45,.14),.10,p=s.crown)); s.lpos.append(g)
        # стойки и задник: хром светится бирюзовой кромкой вместе с контровым светом
        stoik=mat('stoik',(.30,.62,.72),.18,.9,emit=(.03,.55,.75),es=0)
        for q in (-1,1):
            for x,y in ((1.66,1.62),(1.50,4.10)): prim('cyl','post',stoik,s.crown,(q*x,y,-1.56),r=.036,h=4.82); prim('sph','pb',brass,s.crown,(q*x,y,.74),r=.07)
            tube('brk',[(q*1.66,1.62,.40),(q*1.50,1.66,.60),(q*1.22,1.72,.72)],.018,chrome,s.crown)
        prim('cyl','pole',mat('green',(.02,.10,.055),.35,coat=.5),s.crown,(0,3.2,-1.56),r=.17,h=4.82)
        # задний прилавок с голубой кромкой: виден по бокам за плечами, дальше чернота
        g=empty('back',r,(0,1.30,-.70)); tl=lambda n,p,m,w: tube(n,p,w,m,g,res=2); P=[(1.95*math.sin(a),.25-.62*math.cos(a)+.4,0) for a in np.linspace(-1.35,1.35,40)]
        v=np.array([(x*k,y+(1-k)*1.4,z) for z in (-.05,.05) for k in (1,.72) for x,y,_ in P]); n=len(P); fc=[]
        for A_,B_ in ((0,1),(2,3),(0,2),(1,3)): fc+=[(A_*n+i,A_*n+i+1,B_*n+i+1,B_*n+i) for i in range(n-1)]
        npmesh('bktop',v,np.array(fc),None,wood,g); tl('bkr',[(x,y-.01,.05) for x,y,_ in P],stoik,.018); tl('bkr2',[(x,y-.01,-.05) for x,y,_ in P],brass,.012)
        # прилавок
        L=[(0,0)]; prim('box','ledge',wood,r,(0,-.62,-1.14),s=(3.0,.62,.10),bevel=.03); prim('box','ledge2',brass,r,(0,-.945,-1.14),s=(3.02,.02,.045),bevel=.008); prim('box','floor',dark,r,(0,.4,-1.18),s=(3.0,1.9,.04))
        for i in range(0):   # фигурки-фишки вдоль прилавка
            x=-1.15+i*.145
            if abs(x)<.62 and i%2: continue
            m=[mat('pc1',(.5,.02,.02),.2,coat=1),mat('pc2',(.02,.25,.35),.2,coat=1),brass,mat('pc3',(.5,.42,.3),.3,coat=1)][i%4]; h=.07+.05*rng.random(); lathe('pc',[(.0,h+.03),(.018,h+.02),(.018,h),(.010,h-.012),(.013,.02),(.028,.012),(.03,0)],m,r,20,loc=(x,-.86+.05*rng.random(),-1.09))
        # тумба
        s.cab=empty('cab',r); prim('box','cb',mat('cabp',(.012,.035,.075),.30,coat=.6,bump=.06,bscale=12),s.cab,(0,-.35,-2.15),s=(2.9,1.0,1.95),bevel=.03)
        for q in (-1,0,1):
            prim('box','pn',vio,s.cab,(q*.95,-.862,-2.15),s=(.82,.03,1.6),bevel=.015)
            for t in ((0,.80),(0,-.80)): prim('box','pf',brass,s.cab,(q*.95,-.88,-2.15+t[1]),s=(.84,.03,.03),bevel=.008)
            for t in (-.41,.41): prim('box','pf',brass,s.cab,(q*.95+t,-.88,-2.15),s=(.03,.03,1.62),bevel=.008)
        o=lathe('mir',[(.0,0),(.33,.0),(.335,.02),(.36,.05),(.40,.045),(.42,.0)],brass,s.cab,64); o.location=(0,-.875,-1.98); o.rotation_euler=(PI/2,0,0); o.scale=(1,.8,1); s.mir=prim('cyl','mg',emi('mirg',(.05,.16,1.)),s.cab,(0,-.885,-1.98),(PI/2,0,0),(1,.8,1),r=.33,h=.015)
        for q in range(14): a=q/14*2*PI; prim('sph','mb',s.bm[q%6],s.cab,(math.cos(a)*.47,-.90,-1.98+math.sin(a)*.38),r=.026,u=10,v=8)
        for q in (-1,1):
            tube('orn',[(q*.62,-.89,-1.6),(q*.85,-.90,-1.5),(q*1.1,-.90,-1.65),(q*1.15,-.9,-1.95),(q*.95,-.9,-2.1),(q*.82,-.9,-1.95),(q*.92,-.9,-1.82)],.018,brass,s.cab); tube('orn2',[(q*.62,-.89,-2.8),(q*.85,-.90,-2.86),(q*1.1,-.90,-2.7),(q*1.15,-.9,-2.4),(q*.95,-.9,-2.28),(q*.82,-.9,-2.42),(q*.92,-.9,-2.54)],.018,brass,s.cab)
        s.slot=prim('box','slot',emi('slotm',(1,.9,.75)),s.cab,(.95,-.90,-1.60),s=(.42,.02,.035)); s.wing=empty('wing'); import detail; detail.details(s)
    def wings(s):   # сцена вокруг будки: пол, занавес, столбы с лампами, гирлянды
        rng=np.random.default_rng(9); w=s.wing=empty('wing'); brass=mat('brass'); fl=mat('stagef',(.030,.012,.008),.30,coat=.5,bump=.20,bscale=5)
        for i in range(15): prim('box','brd',fl,w,(-6.3+i*.9,-.4,-3.20+.004*(i%3)),s=(.885,8.6,.10),bevel=.012)
        def drape(n,x0,x1,y,z0,z1,m,fr,amp,gather=None,seed=0,N=260,K=26,vr=(0,1),of=0):   # складки, внизу шире, с перехватом
            u=np.linspace(0,1,N); v=np.linspace(*vr,K); U,V=np.meshgrid(u,v); ph=np.random.default_rng(seed).random(4)*6; X=x0+(x1-x0)*U
            if gather: g=np.exp(-((V-gather[1])/.16)**2)*.80+np.clip((V-gather[1])*0,0,1); X=X+(gather[0]-X)*g; amp=amp*(1-.45*g)
            f=np.sin(U*fr*2*PI+ph[0]+.6*np.sin(V*3+ph[1]))+.42*np.sin(U*fr*4.3*PI+ph[2]); Y=y+of+amp*f*(1.15-.35*V); P=np.stack([X,Y,z0+(z1-z0)*V],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(K-1),np.arange(N-1),indexing='ij'); q=i*N+j; return npmesh(n,P,np.stack([q,q+1,q+1+N,q+N],-1).reshape(-1,4),None,m,w)
        back=mat('velb',(.050,.006,.012),.85,sheen=.35,bump=.10,bscale=120); leg=mat('velr',(.16,.004,.010),.70,sheen=.5,bump=.12,bscale=120); gold=mat('fringe',(.50,.28,.05),.38,.7,bump=.5,bscale=60)
        drape('dback',-9,9,3.1,-3.15,6.2,back,34,.16,seed=1)
        for q in (-1,1):
            drape('dleg',q*3.05,q*6.6,1.7,-3.12,6.2,leg,11,.17,(q*5.2,.42),2+q)
            for v0,v1,k in ((.004,.030,2),(.040,.046,2),(.062,.067,2)): drape('dfr',q*3.05,q*6.6,1.7,-3.12,6.2,gold,11,.17,(q*5.2,.42),2+q,vr=(v0,v1),K=k+1,of=-.016)
            rope=[(q*(5.2+.42*math.cos(a)),1.7+.30*math.sin(a),.80-.10*math.cos(a)) for a in np.linspace(0,2*PI,22)]; tube('tie',rope,.055,gold,w); [tube('tas',[(q*4.86,1.42,.72),(q*4.84,1.40,.40),(q*4.84,1.40,.10)],.030,gold,w)]; lathe('tsl',[(.0,.22),(.05,.20),(.07,.14),(.055,.10),(.10,-.22),(.0,-.22)],gold,w,24,loc=(q*4.84,1.40,.0))
            # столб: спираль и лампы по кругу
            col=mat('polec',(.42,.36,.26),.32,coat=.5,bump=.08,bscale=14); red=mat('poler',(.40,.010,.016),.28,coat=.7); P=empty('pil',w,(q*2.62,.35,0)); prim('cyl','pc',col,P,(0,0,-.2),r=.135,h=5.9,u=40)
            tube('ps',[(.128*math.cos(a),.128*math.sin(a),-3.1+a*.105) for a in np.linspace(0,54,240)],.030,red,P,res=2)
            for z,r in ((-3.02,.30),(-2.86,.23),(2.70,.23),(2.84,.30)): lathe('pr',[(.12,z-.08),(r,z-.08),(r+.02,z),(r,z+.08),(.12,z+.08)],brass,P,40)
            me=None
            for i in range(26):
                z=-2.55+i*.20; o=prim('sph','plb',s.bm[i%6],P,(-q*.02+0,-.170,z),r=.046,u=16,v=10) if me is None else link(bpy.data.objects.new('plb',me),P,(-q*.02,-.170,z)); me=o.data; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=s.bm[i%6]
            # звезда из ламп над столбом и гирлянда к барабану
            st=empty('st',w,(q*2.62,.20,3.42)); pt=[((.46 if k%2==0 else .20)*math.sin(k*PI/5),(.46 if k%2==0 else .20)*math.cos(k*PI/5)) for k in range(10)]; c=bpy.data.curves.new('sc','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.03; c.bevel_depth=.012; sp=c.splines.new('POLY'); sp.points.add(9); [setattr(a,'co',(x,y,0,1)) for a,(x,y) in zip(sp.points,pt)]; sp.use_cyclic_u=True; c.materials.append(red); link(bpy.data.objects.new('sc',c),st,(0,0,0),(PI/2,0,0))
            for k in range(10):
                for h in (0,.5): a,b=pt[k],pt[(k+1)%10]; o=link(bpy.data.objects.new('plb',me),st,((a[0]+(b[0]-a[0])*h)*.90,-.055,(a[1]+(b[1]-a[1])*h)*.90)); o.scale=(.62,)*3; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=s.bm[(k*2+int(h*2))%6]
            for (x0,z0),(x1,z1),sg in (((q*1.55,2.95),(q*2.62,2.75),.38),((q*2.62,2.75),(q*5.6,3.6),.75)):
                g=[(x0+(x1-x0)*t,.05+1.2*max(0,t if x1*q>3 else 0),z0+(z1-z0)*t-sg*4*t*(1-t)) for t in np.linspace(0,1,15)]; tube('wire',g,.011,mat('darkp'),w,res=1)
                for i,t in enumerate(g[1:-1]): o=link(bpy.data.objects.new('plb',me),w,(t[0],t[1],t[2]-.06)); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=s.bm[i%6]
        N=26; [link(bpy.data.objects.new('plb',me),w,(-5.2+10.4*i/(N-1),-3.5,-3.06)).material_slots[0].__setattr__('link','OBJECT') for i in range(N)]
        for i,o in enumerate([o for o in w.children if o.name.startswith('plb') and abs(o.location.y+3.5)<.01]): o.material_slots[0].material=s.bm[i%6]
def emi(n,c):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=mat(n,tuple(x*.12 for x in c),.15,emit=c,es=0,coat=1); return m
def bulbmat(n):
    m=mat(n,(.40,.16,.04),.08,emit=(1,.30,.030),es=0,coat=1); return m
def em(m,v,f=None):
    s=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; s.default_value=v
    if f is not None: KI(s,'default_value',f)
