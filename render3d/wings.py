# Тёмная сцена с кулисами: чёрная пустота за куклой, по бокам бархат с бахромой, пол из досок. Шатёр остаётся только в общих сценах
from kit import *
class Wings:
    def __init__(s,loc=(0,0,0)):
        s.root=w=empty('kulisy',None,loc); s.obj=[]; s.crowd=[]; s.cur=[]; s.beams=[]; s.L=[]
        s.bm=[mat(f'gir{i}',(.30,.14,.04),.2,emit=(1,.42,.10),es=0) for i in range(3)]; [setattr(q.cycles,'emission_sampling','NONE') for q in s.bm]
        V=[];F=[]; rg=np.random.default_rng(4)
        for i in range(30):   # доски
            x0=-13.5+.9*i; z=-3.17-.004*(i%3); b=len(V); V+=[(x0+.008,-7,z),(x0+.892,-7,z),(x0+.892,9,z),(x0+.008,9,z),(x0+.008,-7,z-.1),(x0+.892,-7,z-.1),(x0+.892,9,z-.1),(x0+.008,9,z-.1)]; F+=[(b,b+1,b+2,b+3),(b+4,b,b+3,b+7),(b+1,b+5,b+6,b+2),(b+4,b+5,b+1,b)]
        V=np.array(V,float); F=np.array(F); V=V[F.ravel()]; F=np.arange(len(V)).reshape(-1,4); s.add(npmesh('brd',V,F,None,mat('stagef',(.030,.012,.008),  .48,coat=.12,bump=.20,bscale=5),w,smooth=False))
        leg=mat('velr',(.20,.003,.008),.76,sheen=.14,bump=.12,bscale=120); back=mat('velb',(.040,.005,.010),.88,sheen=.25,bump=.10,bscale=120); gold=mat('fringe',(.50,.28,.05),.38,.7,bump=.5,bscale=60)
        s.drape('kback',-14,14,7.6,-3.15,8.5,back,46,.20,seed=1,N=420,K=8)
        for q in (-1,1):
            for x0,x1,y,g,sd in ((3.35,7.4,1.7,(5.7,.42),2),(4.4,9.6,4.6,(7.4,.42),7)):
                s.drape('kleg',q*x0,q*x1,y,-3.12,7.6,leg,11,.17,(q*g[0],g[1]),sd+q)
                for v0,v1,k in ((.004,.028,2),(.036,.042,2)): s.drape('kfr',q*x0,q*x1,y,-3.12,7.6,gold,11,.17,(q*g[0],g[1]),sd+q,vr=(v0,v1),K=k+1,of=-.016)
            rope=[(q*(5.7+.42*math.cos(a)),1.7+.30*math.sin(a),1.38-.10*math.cos(a)) for a in np.linspace(0,2*PI,22)]; s.add(tube('ktie',rope,.055,gold,w)); s.add(tube('ktas',[(q*5.36,1.42,1.30),(q*5.34,1.40,1.0),(q*5.34,1.40,.68)],.030,gold,w)); s.add(lathe('ktsl',[(.0,.22),(.05,.20),(.07,.14),(.055,.10),(.10,-.22),(.0,-.22)],gold,w,24,loc=(q*5.34,1.40,.58)))
            # свет скользит по складкам сверху и на куклу не попадает
            for (x,y,z),(ax,ay,az),e,c,sz in (((3.9,.55,6.6),(4.7,1.75,-1.2),900,(1,.62,.42),.62),((5.2,3.2,6.8),(5.8,4.6,-1.0),700,(1,.40,.34),.62)): l=light('kul','SPOT',(q*x,y,z),0,c,.25,aim=(q*ax,ay,az),spot=sz); l.visible_camera=False; s.L.append((l,e))
    def add(s,o): s.obj.append(o); return o
    def drape(s,n,x0,x1,y,z0,z1,m,fr,amp,gather=None,seed=0,N=260,K=26,vr=(0,1),of=0):   # складки, внизу шире, с перехватом
        u=np.linspace(0,1,N); v=np.linspace(*vr,K); U,V=np.meshgrid(u,v); ph=np.random.default_rng(seed).random(4)*6; X=x0+(x1-x0)*U
        if gather: g=np.exp(-((V-gather[1])/.16)**2)*.80; X=X+(gather[0]-X)*g; amp=amp*(1-.45*g)
        f=np.sin(U*fr*2*PI+ph[0]+.6*np.sin(V*3+ph[1]))+.42*np.sin(U*fr*4.3*PI+ph[2]); Y=y+of+amp*f*(1.15-.35*V); P=np.stack([X,Y,z0+(z1-z0)*V],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(K-1),np.arange(N-1),indexing='ij'); q=i*N+j
        o=npmesh(n,P,np.stack([q,q+1,q+1+N,q+N],-1).reshape(-1,4),None,m,s.root); o.visible_shadow=False; return s.add(o)
    def set(s,v,f=None):
        for l,e in s.L: l.data.energy=v*e; f is not None and KI(l.data,'energy',f)
    def move(s,t,f=None): pass
