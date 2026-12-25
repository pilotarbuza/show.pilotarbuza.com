from kit import *
from kit import _m
Z=None
def data():
    global Z
    if Z is None:
        Z=dict(np.load(D+'/body.npz')); [Z.update(np.load(D+f'/head_{k}.npz')) for k in ('clown','host','devil','robo','lux')]
        for k,v in Z.items():
            if v.dtype==np.int16: Z[k]=v.astype(np.float32)/20000
            elif v.dtype==np.uint16: Z[k]=v.astype(np.float32)/65535
            elif v.dtype==np.uint8: Z[k]=(v.astype(np.float32)/255)**2
    return Z
rng=np.random.default_rng(5)
def norm(a): return a/np.maximum(1e-6,np.linalg.norm(a,axis=-1,keepdims=True))
def hmat(n,col=None,rough=.35):
    return mat(n,col or (1,1,1),rough,vc=False,sheen=.3) if col else vcol(n,rough)
def vcol(n,rough=.35):
    m=mat(n,(1,1,1),rough); nt=m.node_tree; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; h=nt.nodes.new('ShaderNodeHueSaturation'); h.name='hsv_show'; h.inputs['Value'].default_value=.60 if n=='dread' else 1; h.inputs['Saturation'].default_value=1.12 if n=='dread' else 1; nt.links.new(a.outputs['Color'],h.inputs['Color']); nt.links.new(h.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def inked(name,W): # наколки поверх кожи: рисунок натянут прямо в материале. W: [(файл, 'front'|'wrap', x0,x1, z0,z1)]
    m=_m.get(name) or vcol(name,.42); _m[name]=m; nt=m.node_tree
    if nt.nodes.get('ink'): return m
    b=nt.nodes['Principled BSDF']; L=b.inputs['Base Color'].links; rgb=None if L else nt.nodes.new('ShaderNodeRGB'); rgb and setattr(rgb.outputs[0],'default_value',b.inputs['Base Color'].default_value[:]); col=L[0].from_socket if L else rgb.outputs[0]; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); X,Y,Z_=sp.outputs
    def M(op,a,c=None):
        q=nt.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: nt.links.new(v,q.inputs[i])
        return q.outputs[0]
    ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=38; ns.inputs['Detail'].default_value=3; nt.links.new(tc.outputs['Object'],ns.inputs['Vector']); worn=M('SUBTRACT',1.12,M('MULTIPLY',ns.outputs[0],.42))
    for f,kind,x0,x1,z0,z1 in W:
        u=X if kind!='wrap' else M('ARCTAN2',X,M('MULTIPLY',Y,-1.)); cv=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('DIVIDE',M('SUBTRACT',u,x0),x1-x0),cv.inputs[0]); nt.links.new(M('DIVIDE',M('SUBTRACT',Z_,z0),z1-z0),cv.inputs[1])
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'/tat/'+f,check_existing=True); t.extension='CLIP'; nt.links.new(cv.outputs[0],t.inputs[0]); a=M('MULTIPLY',t.outputs['Alpha'],1. if f in ('shirt.png','shirtb.png','vest.png') else worn)
        if kind!='wrap': a=M('MULTIPLY',a,M('LESS_THAN' if kind=='front' else 'GREATER_THAN',Y,0.))
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.name='ink'; x.clamp_factor=True; nt.links.new(a,x.inputs[0]); nt.links.new(col,x.inputs[6]); g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=1.9 if f in ('shirt.png','shirtb.png') else 1.35 if f=='vest.png' else 1.25; nt.links.new(t.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],x.inputs[7]); col=x.outputs[2]
    nt.links.new(col,b.inputs['Base Color']); return m
def strands(base,nrm,length,K,flow,wob=.05,clump=0,curl=0):
    N=len(base); P=np.zeros((N,K,3)); P[:,0]=base; d=norm(nrm); cl=rng.normal(0,1,(N,3))*wob
    if clump: ids=rng.integers(0,clump,N); cd=rng.normal(0,1,(clump,3))*wob*2.4; cl=cl*.6+cd[ids]
    for k in range(1,K):
        t=k/(K-1); d=norm(d+flow(P[:,k-1],t)/K*3+cl*(1.6/K)*(1+curl*np.sin(t*9+cl[:,:1]*30))); P[:,k]=P[:,k-1]+d*(length/(K-1))[:,None]
    return P
def scalp(v,mask,n):  # случайные точки и нормали на черепе
    q=v[mask]; q=q[rng.integers(0,len(q),n)]+rng.normal(0,.003,(n,3)); c=np.array([0,.115,.165]); return q,norm(q-c)
def facemat(k):
    n='face_'+k
    if n in _m: return _m[n]
    m=mat(n,(1,1,1),.4,coat={'clown':.10,'host':.7,'devil':1.,'robo':.15,'lux':.30}[k],sss={'clown':.10,'host':.06,'lux':.14}.get(k,0)); nt=m.node_tree; b=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='uv'
    def T(f,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'/'+f,check_existing=True); t.image.colorspace_settings.name=cs; nt.links.new(uv.outputs[0],t.inputs[0]); return t
    c=T(f'tex_{k}_c.jpg','sRGB'); r=T(f'tex_{k}_r.jpg','Non-Color'); 
    if k in ('host','devil','robo'):
        at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='cut'; cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.10; e[0].color=(1,1,1,1); e[1].position=.135; C_={'devil':((.62,.30,.22),(.34,.10,.07),(.20,.05,.04))}.get(k,((.34,.17,.115),(.17,.070,.045),(.10,.032,.024))); e[1].color=(*C_[0],1); q=e.new(.42); q.color=(*C_[1],1); q=e.new(.85); q.color=(*C_[2],1); mm=nt.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=.1; nt.links.new(at.outputs['Fac'],mm.inputs[0]); nt.links.new(mm.outputs[0],cr.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(c.outputs[0],mx.inputs[6]); nt.links.new(cr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    else: nt.links.new(c.outputs[0],b.inputs['Base Color'])
    s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],b.inputs['Roughness']); nt.links.new(s.outputs[1],b.inputs['Metallic'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.012; nt.links.new(s.outputs[2],bp.inputs['Height']); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=130; nz.inputs['Detail'].default_value=3; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.16; b2.inputs['Distance'].default_value=.004; nt.links.new(nz.outputs[0],b2.inputs['Height']); nt.links.new(bp.outputs[0],b2.inputs['Normal']); nt.links.new(b2.outputs[0],b.inputs['Normal']); return m
def lensmat():   # коричневое стекло, книзу светлее, глаза чуть видны
    n='lens'
    if n in _m: return _m[n]
    m=mat(n,(.030,.012,.006),.04,coat=1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.62,.36,.20,1); mx=nt.nodes.new('ShaderNodeMixShader'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.10; mr.inputs[2].default_value=.08; mr.inputs[3].default_value=.30; mr.inputs[4].default_value=.82; nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
def irismat(k,col):
    n='iris_'+k
    if n in _m: return _m[n]
    m=mat(n,col,.6,coat=0,spec=.12); nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); g=nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/.031,1/.031,0); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.012,.014,.012,1); e[1].position=.34; e[1].color=(*col,1); x=e.new(.55); x.color=(*[min(1,v*1.7) for v in col],1); y=e.new(.60); y.color=(.001,.001,.001,1); nt.links.new(g.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); return m
def facemesh(z,k,q,p): 
    import maxhead as M; v,f=z[f'{k}_{q}_lv'],z[f'{k}_{q}_lf']; o=npmesh(k+q,v,f,None,facemat(k),p)
    if o.data.uv_layers: return o
    v=z.get(f'{k}_{q}_lu',v)   # рисунок клоунского рта привязан к коже
    th=np.arctan2(v[:,0],-(v[:,1]-M.AX))/np.pi; U=np.stack([.5+.5*th*(1.6-.6*np.abs(th)),(v[:,2]-M.LO[2])/(M.HI[2]-M.LO[2])],-1)[f]; w=U[...,0].max(1)-U[...,0].min(1)>.5; U[w,:,0]+=U[w,:,0]<.5   # шов развёртки на затылке
    dp=z.get(f'{k}_{q}_lc')
    if dp is not None:   # срез прорези и изнанка пластин: тёмный распил, чем глубже, тем чернее; губы внутрь темнеют позже
        x=np.abs(v[:,0]); lp=np.clip((.128-x)/.02,0,1)*np.clip((.085-np.abs(v[:,2]+.265))/.02,0,1)*(v[:,1]<-.05); a=o.data.attributes.new('cut','FLOAT','POINT'); a.data.foreach_set('value',np.clip(dp/(.0045+.0135*lp),0,20).astype(np.float32))
    u=o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv',U.astype(np.float32).ravel()); return o
def ribs(z,k):   # перегородки от подкладки до щеки: пряди парика внутри головы не видны сквозь угол рта
    U=z[f'{k}_up_lv']; U=U[(U[:,2]<-.12)&(U[:,2]>-.42)]; tu,ru=np.arctan2(np.abs(U[:,0]),.12-U[:,1]),np.hypot(U[:,0],.12-U[:,1]); zz=np.linspace(-.12,-.40,10); P=[]; F=[]
    for a in (.80,.95,1.08,1.20,1.31):
        for sg in (-1,1):
            n=len(P); q=np.abs(tu-a)<.05
            for v in zz:
                w=ru[q&(np.abs(U[:,2]-v)<.03)]; ro=(w.min() if len(w) else .245)+.004-.022*min(1,max(0,(-.24-v)/.08))*(a<1.1)
                P+=[(sg*r*math.sin(a),.12-r*math.cos(a),v) for r in (.200,max(.203,ro))]
            F+=[(n+2*j,n+2*j+1,n+2*j+3,n+2*j+2) for j in range(len(zz)-1)]
    return np.array(P,np.float32),np.array(F)
def gullet(o,m):   # изнанка щёк у рта тёмная: при широко открытом рте в углу не видно раскраску лица с обратной стороны
    me=o.data
    if len(me.materials)>1: return
    n=len(me.polygons); N=np.empty(n*3,np.float32); C=np.empty(n*3,np.float32); me.polygons.foreach_get('normal',N); me.polygons.foreach_get('center',C); N=N.reshape(-1,3); C=C.reshape(-1,3); d=C[:,:2]-(0,.12); r=np.hypot(*d.T); d/=r[:,None]
    e=(N[:,:2]*d).sum(1); e*=np.sign(e[(r>np.percentile(r,85))&(C[:,2]>-.1)].mean())   # наружу или внутрь смотрят нормали сетки
    q=(e<-.20)&(C[:,2]<-.08)&(C[:,2]>-.47)&(np.arctan2(np.abs(C[:,0]),.12-C[:,1])<1.75)
    me.materials.append(m); i=np.empty(n,np.int32); me.polygons.foreach_get('material_index',i); i[q]=1; me.polygons.foreach_set('material_index',i); me.update()
def liner(z,k,m,p):   # тёмная подкладка за зубами: сквозь углы открытого рта не видно изнанку головы и одежду
    U=z[f'{k}_up_lv']; U=U[(U[:,2]<-.15)&(U[:,2]>-.32)]; tu,ru=np.arctan2(np.abs(U[:,0]),.12-U[:,1]),np.hypot(U[:,0],.12-U[:,1]); A=np.linspace(-1.35,1.35,61); R=[]
    for a in np.abs(A): w=np.clip((a-.48)/.16,0,1); w=w*w*(3-2*w); q=ru[np.abs(tu-a)<.06]; R.append(min(.183+.055*w,(q.min()-.012 if len(q) else .23)))
    R=np.array(R); R=np.minimum(R,np.convolve(np.pad(R,2,'edge'),np.ones(5)/5,'valid')); lo=np.clip((np.abs(A)-.50)/.35,0,1); lo=-.425+.125*lo*lo*(3-2*lo); Z=-.13+(lo+.13)[:,None]*np.linspace(0,1,8)[None]; P=np.stack([np.repeat(R*np.sin(A),8),np.repeat(.12-R*np.cos(A),8),Z.ravel()],1); F=[(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(60) for j in range(7)]
    return npmesh('podkl',P.astype(np.float32),np.array(F),None,m,p)
def yfront(v,x,z):   # передняя поверхность одежды в точке (x,z)
    m=(np.abs(v[:,0]-x)<.012)&(np.abs(v[:,2]-z)<.012); return float(v[m,1].min()) if m.any() else -.30
EX,EY,EZ,ER=.1409,-.1587,.0475,.0578
YS=-.30   # ось, вокруг которой отворачиваются половины маски: передний край у носа
HAT=(0,.108,.158)   # шляпа сидит до самых бровей
class Pup:
    def __init__(s,kind,body=None,name='p',tri=False):
        global rng; rng=np.random.default_rng(5)   # причёска одна и та же во всех сценах
        import mimic; z=data(); s.kind=kind; body=body or kind; s.body_kind=body; lux=body=='lux'; body='clown' if lux else body; s.root=empty(name); s.body=empty(name+'_b',s.root); s.objs=[]
        vm=mat('vc',vc=True,coat=.25); skin=mat('skin'+(kind[0]),vc=True,coat=.12 if kind=='clown' else .6,sss=.04,bump=.22 if kind=='clown' else .05,bscale=22 if kind=='clown' else 14); hm=mat('wood',vc=True,coat=.4,bump=.06,bscale=30); s.parts={}
        for q in ['shirt','vest','btn','under','jacket','drape','collar','tie','lapel','hanky']:
            if f'{body}_{q}_v' in z and not (lux and q in ('vest','btn','lapel')):
                m={'jacket':mat('sequin',vc=True,glitter=85) if body=='host' else mat('wool',vc=True,bump=.14,bscale=170,sheen=.10),'drape':mat('silk',vc=True,sheen=.5,coat=.2),'vest':mat('twill',vc=True,coat=.04,sheen=.25,bump=.10,bscale=170)}.get(q,vm)
                if body=='clown' and q=='shirt': mat('ink_ch',vc=True,coat=.3); m=inked('ink_ch',[('chest.png','front',-.44,.44,-.535,-.113)])
                if body=='devil' and q=='shirt': mat('ink_chd',vc=True,coat=.45); m=inked('ink_chd',[('chest.png','front',-.44,.44,-.800,-.378)])
                if body=='devil' and q in ('vest','collar'): m=mat('cotton',vc=True,coat=0,sheen=.2,bump=.08,bscale=150)
                if body=='devil' and q=='lapel': m=_m['wool']
                if body=='clown' and q=='lapel': pass
                if body=='clown' and q=='vest': m=inked('twill',[('vest.png','front',-.5,.5,-1.30,.07),('vest.png','back',-.5,.5,-1.30,.07)])
                if body=='clown' and q=='lapel': m=mat('satin',vc=True,coat=.35,sheen=.3,bump=.04,bscale=120)
                s.parts[q]=npmesh(body+q,z[f'{body}_{q}_v'],z[f'{body}_{q}_f'],z[f'{body}_{q}_c'],m,s.body)
        if lux:   # рубашка с пальмами, расстёгнута
            pr=mat('aloha',(.8,.8,.8),.52,sheen=.35,bump=.05,bscale=240); pr=inked('aloha',[('shirt.png','front',-.66,.66,-1.36,.12),('shirtb.png','back',-.66,.66,-1.36,.12)]); s.parts['aloha']=npmesh('aloha',z['lux_aloha_v'],z['lux_aloha_f'],None,pr,s.body); s.parts['alohac']=npmesh('alohac',z['lux_collar_v'],z['lux_collar_f'],None,pr,s.body); pe=mat('pearl',(.72,.68,.62),.16,coat=1,sss=.05)
            for i in range(34): a=i/34*2*PI; prim('sph','prl',pe,s.body,(.222*math.sin(a),.035-.225*math.cos(a),-.040-.055*math.cos(a)),r=.0205,u=14,v=10)
            bt=mat('shbt',(.75,.70,.58),.25,coat=.8); [prim('sph','sbt',bt,s.body,(.125-.02*i,-.300-.008*i,-.66-.13*i),r=.016,u=14,v=8) for i in range(4)]
        if body=='clown' and not lux:   # пуговицы, цепочка от часов, платок
            bk=mat('vbtm',(.012,.012,.016),.22,coat=.7); th=mat('vthr',(.10,.09,.12),.7)
            for z_,x_ in ((-.50,-.080),(-.665,-.062),(-.83,-.088),(-.995,-.130)):
                y=yfront(z[f'{body}_vest_v'],x_,z_); g=empty('vbt',s.body,(x_,y-.004,z_),(PI/2,0,0)); lathe('vbt',[(0,.003),(.017,.003),(.019,.009),(.025,.011),(.029,.006),(.029,-.004),(0,-.004)],bk,g,28); [prim('cyl','vbh',th,g,(a_*.006,b_*.006,.0032),r=.0026,h=.002,u=8) for a_ in (-1,1) for b_ in (-1,1)]
        if body in ('devil','host'):   # цепочки, пуговицы, роза, брошь
            br=mat('brass',(.80,.52,.20),.18,1.); jv=z[f'{body}_jacket_v']; import detail; X=detail.Acc()
            fy=lambda x,z_: min(yfront(jv,x,z_),yfront(z['host_drape_v'],x,z_) if body=='host' else 9.)
            def chain(P,r=.0095,th=.0026):
                P=np.array(P); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=max(4,int(d[-1]/(r*1.55))); Q=np.stack([np.interp(np.linspace(0,d[-1],n),d,P[:,i]) for i in range(3)],-1); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
                for i in range(n): u=np.cross(T[i],[0,1,0]) if i%2 else np.array([0,1.,0]); u=u/max(1e-6,np.linalg.norm(u)); X.tube(br,[Q[i]+T[i]*r*math.cos(t)+u*r*.58*math.sin(t) for t in np.linspace(0,2*PI,9)[:-1]],th,5,True)
            if body=='devil':   # бахрома по рваным краям, пуговицы рубашки
                wt=mat('thrw',(.70,.70,.66),.7); v_=z['devil_vest_v']; g_=np.random.default_rng(4); xs=np.linspace(-.15,.42,50)
                for x_ in xs:
                    q_=v_[(np.abs(v_[:,0]-x_)<.008)&(v_[:,1]<.0)]
                    if len(q_)<4: continue
                    b_=q_[q_[:,2].argmin()]; n_=3+int(g_.random()*2)
                    for _ in range(n_): L_=.018+.055*g_.random()**2; c_=b_+[g_.normal(0,.004),0,.004]; dx=g_.normal(0,.35); X.tube(wt,[c_+np.array([dx*L_*u*u+.004*math.sin(u*9),-.006*u,-L_*u]) for u in np.linspace(0,1,6)],.0011,4)
                for z_ in (-.20,-.30): X.lathe(mat('shbt2',(.80,.78,.72),.25,coat=.8),[(0,.003),(.012,.004),(.015,0),(0,0)],(-.02,yfront(v_,-.02,z_)-.003,z_),(PI/2,0,0),16)
            else:
                for z_ in (-.52,-.66,-.80): X.lathe(br,[(0,.012),(.018,.012),(.024,.005),(.024,-.008),(0,-.008)],(.215,fy(.215,z_)-.006,z_),(PI/2,0,0),24)
                c=(.245,fy(.245,-.30)-.014,-.30); X.lathe(br,[(0,.018),(.020,.016),(.030,.006),(.058,.003),(.062,-.006),(0,-.006)],c,(PI/2,0,0),40,wob=(.22,5)); X.ball(mat('ruby',(.45,.004,.012),.06,coat=1),(c[0],c[1]-.018,c[2]),.018,16,10)
                for dz in (.10,.16): chain([(.245-.0*t+.165*t,fy(.245+.165*t,-.30+.10*t-dz*2.2*t*(1-t))-.013,-.30+.10*t-dz*2.2*t*(1-t)) for t in np.linspace(0,1,16)])
            X.out(s.body,'btn')
        s.neck=empty(name+'_n',s.body,(0,.04,.03))
        brass=mat('brass',(.80,.52,.20),.18,1.); s.nk=lathe('neck',[(0,.20),(.018,.20),(.024,.15),(.030,.14),(.030,.115),(.05,.11),(.05,.09),(.038,.085),(.038,.04),(.075,.035),(.085,.0),(.085,-.05),(0,-.05)],brass,s.neck,32)
        nm={'clown':mat('nkc',(.47,.250,.145),.5,coat=.1,bump=.2,bscale=18,sss=.06),'host':mat('nkh',(.62,.52,.45),.35,coat=.4),'devil':mat('nkd',(.30,.012,.010),.3,coat=.4),'robo':brass,'lux':mat('nkl',(.40,.235,.150),.45,coat=.15,bump=.1,bscale=18,sss=.10)}[kind]
        if kind in ('clown','host','lux'): inked(nm.name,[('neck.png','wrap',-1.42,1.42,-.092,.017)])
        s.nc=lathe('nskin',[(.0,.11),(.165,.10),(.172,.085),(.166,.04),(.170,-.04),(.195,-.12),(.0,-.12)],nm,s.neck,48); s.nc.scale=(1,1.08,1); s.nr=lathe('nring',[(.168,.085),(.180,.082),(.184,.066),(.180,.050),(.168,.047)],mat('iron',(.10,.09,.08),.35,1.),s.neck,48); s.nr.parent=s.nc
        s.head=empty(name+'_h',s.neck,(0,0,.10)); s.hs=empty(name+'_hs',s.head,(0,-.17,.41)); s.up=[]
        s.door=s.din=None   # лицо ведущего висит на петле у виска и открывается как дверца
        if kind=='host': import maxhead as M; s.door=empty(name+'_dv',s.hs,(M.HX,M.DY,0)); s.din=empty(name+'_dvi',s.door,(-M.HX,-M.DY,0))
        for q in ['up','face']:
            if f'{kind}_{q}_lv' in z: g=empty(name+q,s.din if q=='face' else s.hs); o=facemesh(z,kind,q,g); s.up.append(g); s.parts[q]=o
        if kind in ('host','lux','devil','clown') and s.up:   # серьги-гвоздики, как на рендерах
            gw,gd=mat('studw',(.75,.76,.80),.18,metal=1),mat('studd',(.95,.97,1),.02,metal=.55,coat=1)
            for i in (-1,1):
                g=empty(name+'st%d'%i,s.up[0],(i*.364,.212,-.066),(0,0,-i*.62)); prim('cyl','stb',gw,g,(i*.004,0,0),(0,math.pi/2,0),r=.019,h=.014,bevel=.003,u=24); prim('sph','std',gd,g,(i*.009,0,0),r=.0135,u=8,v=5,smooth=False)
                for q in range(4): an=q*math.pi/2+math.pi/4; prim('sph','stp',gw,g,(i*.012,.0115*math.cos(an),.0115*math.sin(an)),r=.0032,u=8,v=6)
        s.tri=[]; s.hin=[]; s.rig=[]
        if tri:   # маска на три части, как на концерте: половины лица разъезжаются и отворачиваются назад, челюсть съезжает вниз
            for i,q in enumerate(('fl','fr')): e=empty(name+'_t'+q,s.hs,(0,YS,0)); d=empty(name+'_i'+q,e,(0,-YS,0)); o=facemesh(z,kind,q,d); mimic.attach(o,'face',s.ctl_(name),None,kind); s.parts[q]=o; s.tri.append(e); s.hin.append(d)
        s.jaw=empty(name+'_j',s.din or s.hs,(0,.05,-.20)); w=z.get(f'{kind}_up_lw')   # мягкий рот (клоун, пальма): челюсть внутри, кожа тянется за ней
        if w is None: o=facemesh(z,kind,'jaw',s.jaw); o.location=(0,-.05,.20); s.parts['jaw']=o
        s.ctl_(name); [mimic.attach(o,q,s.ctl,w,kind) for q,o in s.parts.items() if q in ('up','face','jaw')]
        s.inn=empty(name+'_in',s.din or s.hs); dk=mat('mouth',(.02,.003,.003),.6,spec=.1) if kind not in ('host','devil') else mat('mouthh',(.17,.030,.025),.7,spec=.15); s.mouth=prim('box','mo',dk,s.inn,(0,.02,-.26),s=(.29,.20,.24)); gl_=mat('gorlo',(.006,.0015,.0015),1,spec=0); s.lin=liner(z,kind,dk,s.inn); w is None or gullet(s.parts['up'],gl_);  kind=='host' or npmesh('rebra'+kind,*ribs(z,kind),None,gl_,s.inn)
        import teeth as TT; tz=np.load(D+'/teeth.npz'); tm=mat('teeth_'+kind,vc=True,coat=.7 if kind!='robo' else .2,sss=.05 if kind!='robo' else 0); s.teeth=[npmesh('t_'+q,tz[q+'_v'],tz[q+'_f'],TT.color(tz[q+'_m'],kind),tm,g) for q,g in (('up',s.inn),('lo',s.jaw))]; tri and s.halfteeth(tz,TT,tm); s.teeth[0].location=(0,-.004,-.018 if kind in ('host','devil') else 0); s.teeth[1].location=(0,-.05,.20+(.047 if kind in ('host','devil') else .036 if kind=='clown' else .010 if kind=='lux' else 0)); kind!='robo' and setattr(prim('sph','yaz',mat('yazyk',(.36,.070,.060),.34,coat=.35,spec=.4),s.jaw,(0,-.125,-.092),r=1.),'scale',(.080,.112,.024) if not tri else (.072,.104,.013))   # ровная зубная дуга, см. teeth.py
        s.eyes=[]; s.lids=[]
        ew=mat('eyew',(.60,.55,.48),.45,coat=.05,spec=.3) if kind!='clown' else mat('eyewc',(.56,.48,.41),.35,coat=.2,spec=.3); lidm=mat('lid_'+kind,{'host':(.13,.07,.07),'clown':(.034,.022,.019),'devil':(.44,.016,.008),'robo':(.5,.34,.15),'lux':(.24,.12,.075)}[kind],.18 if kind=='devil' else .62,coat=.8 if kind=='devil' else .15 if kind=='robo' else 0,spec=.5 if kind=='devil' else .2)
        ir={'host':(.060,.030,.016),'clown':(.050,.038,.026),'devil':(.050,.022,.012),'robo':(1,.4,.05),'lux':(.060,.030,.016)}[kind]
        for q in (-1,1):
            I=s.hin[(q+1)//2] if tri else s.inn; e=empty(name+'_e',I,(q*EX,EY,EZ)); s.eyes.append(e)
            if kind=='robo': prim('sph','e',glow('robeye',(1,.33,.05),9),e,r=.055)
            else:
                kind=='host' and prim('sph','cup',mat('cupd',(.050,.040,.034),.35,spec=.6),I,(q*EX,EY+.014,EZ),r=ER+.002)   # чашка глаза с изнанки маски
                prim('sph','e',ew,e,r=ER-.004); i=prim('sph','i',irismat(kind,ir),e,(0,-(ER),0),(PI/2,0,0),r=.031,u=40,v=16); i.scale=(.89,.89,.18); i.location.y=-(ER-.0085)
            R=ER+.001; A=np.linspace(0,PI/2,14); prof=[(R*math.sin(a),R*math.cos(a)) for a in A]; u=lathe('lid',prof,lidm,I,40); u.location=(q*EX,EY,EZ); lo=lathe('lidl',[(r,-zz) for r,zz in prof],lidm,I,40); lo.location=u.location; s.lids.append((u,lo))
        s.hair=empty(name+'_hair',s.hs); s.mkhair(z)
        if 0:   # гофрированный воротник
            N=220; a=np.linspace(0,2*PI,N,endpoint=False); v=[]; f=[]; K=5
            for lay,(zz,R0) in enumerate([(-.085,.335),(-.045,.30)]):
                o=len(v)
                for i in range(N):
                    for q in range(K): t=q/(K-1); r=.125+(R0-.125)*t; w=math.sin(a[i]*17+lay*1.6)*.034*t; v.append((math.sin(a[i])*r*1.12,.02-math.cos(a[i])*r,zz-.05*t*t+w))
                for i in range(N):
                    for q in range(K-1): j=(i+1)%N; f.append((o+i*K+q,o+j*K+q,o+j*K+q+1,o+i*K+q+1))
            v=np.array(v); t=np.tile(np.linspace(0,1,K),len(v)//K); c=np.where((t>.9)[:,None],[.30,.010,.016],[.58,.55,.46]); rf=npmesh('ruff',v,np.array(f),np.concatenate([c,np.full((len(v),1),.5),np.zeros((len(v),1))],1),vm,s.body); mo=rf.modifiers.new('s','SOLIDIFY'); mo.thickness=.006
        s.arms=[]; ink={}; hk={-1:hm,1:hm}
        if body=='clown':
            for q,nn in ((-1,'R'),(1,'L')): mat('ink_f'+nn,vc=True,coat=.3); ink[q]=inked('ink_f'+nn,[(f'arm{nn}.png','wrap',-2.5,2.5,-.475,-.005)])
            mat('woodL',vc=True,coat=.4,bump=.06,bscale=30); hk[1]=inked('woodL',[('hand.png','back',-.10,.10,-.03,.17)])
        for q in (-1,1):
            u=empty(name+'_ua',s.body); f=empty(name+'_fa',s.body); h=empty(name+'_ha',s.body)
            for n,pp in (('upper',u),('band',u),('fore',f),('cuff',f)):
                if f'{body}_{n}_v' in z: s.parts[n+str(q)]=npmesh(body+n,z[f'{body}_{n}_v'],z[f'{body}_{n}_f'],z[f'{body}_{n}_c'],(mat('sequin') if body=='host' and n!='cuff' else ink[q] if body=='clown' and n=='fore' else vm),pp)
            if body=='devil':
                cot=mat('cotton'); 
                if q==1:   # голая рука в наколках и обрывок рукава
                    for n,pp in (('upper',u),('fore',f),('cuff',f)): bpy.data.objects.remove(s.parts.pop(n+'1'))
                    for n,pp in (('upper',u),('band',u),('fore',f),('cuff',f)):
                        c=z[f'clown_{n}_c'].copy()
                        if n in ('upper','fore'): lu=c[:,:3].mean(1,keepdims=True); c[:,:3]=np.clip(lu*np.array([1.50,.070,.050]),0,1); c[:,3]=.32
                        mt=vm
                        if n=='fore': mat('ink_fd',vc=True,coat=.4); mt=inked('ink_fd',[('armL.png','wrap',-2.5,2.5,-.475,-.005)])
                        s.parts[n+'1']=npmesh('devil'+n+'r',z[f'clown_{n}_v'],z[f'clown_{n}_f'],c,mt,pp)
                    s.parts['rag']=npmesh('rag',z['devil_rag_v'],z['devil_rag_f'],z['devil_rag_c'],cot,u); o=s.parts['scrap']=npmesh('scrap',z['devil_scrap_v'],z['devil_scrap_f'],z['devil_scrap_c'],cot,f); o.location=(0,0,-.385)
                else: s.parts['jcap']=npmesh('jcap',z['devil_jcap_v'],z['devil_jcap_f'],z['devil_jcap_c'],mat('wool'),u)
            for g in (u,f,h): g.rotation_mode='QUATERNION'
            red=(lambda c:c) if body!='devil' else (lambda c:np.concatenate([np.clip(c[:,:3].mean(1,keepdims=True)*np.array([2.3,.10,.07]),0,1),c[:,3:]],1).astype(np.float32)); nl=mat('nail',(.004,.004,.005),.10,coat=1) if body=='devil' else None
            hb=empty(name+'_hb',h); hb.scale=(q*1.5,1.5,1.5); pm=npmesh('handpalm',z['hand_palm_v'],z['hand_palm_f'],red(z['hand_palm_c']),hk[q],hb); fg=[]; hs={'palm':pm}
            for i in range(4):   # три фаланги друг за другом
                sc=(1,1.10,1.02,.80)[i]; pa=hb; lo=(-.0645+i*.043,0,.186-.012*abs(i-1.3)); row=[]
                for k in range(3): n='f%d_%d'%(round(sc*100),k); o=npmesh('hand'+n,z[f'hand_{n}_v'],z[f'hand_{n}_f'],red(z[f'hand_{n}_c']),hm,pa); o.location=lo; lo=(0,0,(.075,.055,.045)[k]*sc); pa=o; row.append(o); hs[n]=o
                fg.append(row)
                if nl: e=prim('sph','nail',nl,row[2],(0,.0152,.036*sc),(.10,0,0),r=1,u=16,v=10); e.scale=(.0118,.0050,.0160)
            tb=[]; pa=hb; lo=(-.074,-.012,.055)
            for k in range(2): o=npmesh('handt%d'%k,z[f'hand_t{k}_v'],z[f'hand_t{k}_f'],red(z[f'hand_t{k}_c']),hm,pa); o.location=lo; o.rotation_mode='QUATERNION'; pa=o; lo=(0,0,.075); tb.append(o); hs['t%d'%k]=o
            if nl: e=prim('sph','nail',nl,tb[1],(0,.0185,.046),(.10,0,0),r=1,u=16,v=10); e.scale=(.0145,.0055,.0185)
            if lux: sl=npmesh('sleeve',z['lux_sleeve_v'],z['lux_sleeve_f'],None,_m['aloha'],u)
            s.arms.append(dict(u=u,f=f,h=h,s=q,hands=hs,fg=fg,tb=tb))
        s.calm={'host':.16,'clown':.33,'devil':.18}.get(kind,.10); s.root.scale=(1.2,)*3; s.root.location=(0,.08,.02); s.lid(.15); s.pose()
    def mkhair(s,z):
        k=s.kind; v=np.concatenate([z[a] for a in z if a.startswith(k+'_up') and a.endswith('_v')])
        C=np.array([0,.115,.165]); s.sway=[empty(s.root.name+'_sw%d'%i,s.hair) for i in range(4)]
        if k in ('clown','lux'):
            (s.palm if k=='lux' else s.wig)(z)
            bk=mat('browh',(.016,.010,.008),.45) if k=='clown' else mat('browl',(.045,.022,.012),.5)
            def tuft(a,L,K,R,dr,cur,m=bk):
                b=z[f'max_{a}_p']; n=z[f'max_{a}_n']; e=3 if a=='brow' else 1; b,n,dr=b[::e],n[::e],dr[::e]; dn=norm(dr); dn=norm(dn-n*(dn*n).sum(1,keepdims=True)*.85+n*cur[0]); N=len(b); hair(a,strands(b-n*.002,dn,L*(.6+.6*rng.random(N)),K,lambda p,t:np.tile(np.array(cur[1]),(N,1)),.18),np.linspace(1,.2,K)[None]*np.full((N,1),R),m,s.up[0] if a!='stub' else s.hair)
            if s.up:
                tuft('lash',.030,5,.0016,z['max_lash_d'],(.0,(0,-.2,.9)))
        if k in ('host','lux','devil'):
            import maxhead as M; hl=M.HL(v[:,1]); o=np.linalg.norm((v-C)/[.335,.43,.40],axis=1)>.80; q=v[o&(v[:,2]>hl-.13)&~((np.abs(v[:,0])>.31)&(v[:,2]<.20))]; hq=M.HL(q[:,1]); den=np.clip((q[:,2]-hq+.13)/.13,0,1)**2*np.clip((q[:,1]+.16)/.10,0,1); den=np.where(q[:,2]>hq+.002,1,den*.75); den=np.where(M.door(q[:,1],q[:,2])<.004,0,den) if k=='host' else den; N=26000; pick=rng.integers(0,len(q),N*2); pick=pick[rng.random(N*2)<den[pick]][:N]; b=q[pick]+rng.normal(0,.0025,(len(pick),3)); n=norm(b-C); ab=(b[:,2]>M.HL(b[:,1])).astype(float)[:,None]; le=(.0045+.0075*ab)*(.7+.6*rng.random((len(b),1))); bk=np.stack([0*b[:,0],.45+0*b[:,0],-.25+0*b[:,0]],-1)
            hair('buzz',np.stack([b-n*.002,b+(n*.8+bk*.5)*le*.6,b+(n*.8+bk*1.2)*le],1),np.array([1,.8,.3])[None]*np.full((len(b),1),.00125),mat('buzzm',(.014,.011,.011),.5,spec=.35),s.hair)
        if k=='host':
            m=(v[:,2]>hl+.010+.012*np.abs(np.sin(v[:,0]*61)))&o; N=9000; b,n=scalp(v,m,N); b=b+n*.003
            def fl(p,t): c=p-C; nn=norm(c); d=np.array([0,.30,.72])-p; d=norm(d); return (d-nn*(d*nn).sum(1,keepdims=True)*.98)*1.6
            P=strands(b,fl(b,0),np.clip(np.linalg.norm(b-[0,.24,.56],axis=1)*1.05,.05,.6),8,fl,.03); hair('slick',P,np.linspace(1,.8,8)[None]*np.full((N,1),.0024),mat('black',(.010,.010,.014),.26,spec=.7),s.hair)
            N=420; a=rng.random(N)*2*PI; r=.05*np.sqrt(rng.random(N)); b=np.stack([r*np.cos(a),.24+r*np.sin(a),.608+0*r],-1); P=strands(b,np.stack([.35*np.cos(a),.1+.35*np.sin(a),1+0*a],-1),.22+.18*rng.random(N),9,lambda p,t:np.stack([1.2*p[:,0]*t,1.0*(p[:,1]-.24)*t,-1.2*t*t+0*p[:,0]],-1),.22,26); hair('knot',P,np.linspace(1,.2,9)[None]*np.full((N,1),.0052),mat('black'),s.hair); lathe('tie',[(.045,.540),(.062,.555),(.062,.575),(.045,.590)],mat('gold',(.8,.5,.12),.2,1),s.hair,24,loc=(0,.24,.038)); s.sway[0].location=(0,.24,.583); kn=s.hair.children[-2]; [(setattr(o,'parent',s.sway[0]),setattr(o,'location',(0,-.24,-.583))) for o in s.hair.children if o.name.startswith('knot')]
        if k=='robo': s.palm(z)
        if k=='devil':
            s.curls(v); g=empty('hat',s.hair,HAT,(-.09,.07,0)); s.hat=g; fe=mat('felt',(.010,.055,.19),.55,sheen=.10,bump=.18,bscale=70); rb=mat('ribbon',(.004,.012,.040),.30)   # синий котелок: высокая круглая тулья, узкие поля завёрнуты вверх
            a_=np.linspace(0,PI/2,14); P=[(.512,.066),(.526,.080),(.518,.092),(.500,.082),(.430,.034),(.356,.018),(.340,.040),(.334,.14),(.322,.36)]+[(.322*math.cos(t)**.62,.36+.185*math.sin(t)) for t in a_[1:]]
            h=lathe('hatm',[(.33,-.0),(.40,.012)]+P,fe,g,72); bent=h.data.get('bent'); h.data['bent']=1; vv=np.empty(len(h.data.vertices)*3,np.float32); h.data.vertices.foreach_get('co',vv); vv=vv.reshape(-1,3); a=np.arctan2(vv[:,0],vv[:,1]); r=np.hypot(vv[:,0],vv[:,1]); vv[:,2]+=-.040*np.cos(2*a)*np.clip((r-.33)/.12,0,1); t=np.clip(vv[:,2]/.5,0,1); vv[:,0]+=.030*t**2+.010*np.sin(t*7)*t; vv[:,2]-=.030*np.exp(-((vv[:,0]-.09)/.10)**2-((vv[:,1]+.10)/.13)**2)*t**3; vv[:,1]+=.055*np.exp(-(vv[:,0]/.075)**2)*(vv[:,1]<0)*np.clip((vv[:,2]-.17)/.2,0,1)*np.clip((.56-vv[:,2])/.05,0,1); vv[:,1]*=1.38; vv[:,0]*=1.06; bent or h.data.vertices.foreach_set('co',vv.ravel()); rr=lathe('rib',[(.343,.045),(.348,.05),(.342,.150),(.336,.155)],rb,g,64); rr.scale=(1.06,1.38,1)
            bw=empty('hbow',g,(-.326,-.250,.103),(0,-.03,.62)); [(lambda o:o.scale.__setitem__(slice(None),(.28,1,1)))(prim('box','hbo',rb,bw,(0,q*.050,0),(q*.10,0,0),s=(.050,.095,.074),bevel=.012)) for q in (-1,1)]; prim('box','hbk',rb,bw,(-.012,0,0),s=(.030,.028,.080),bevel=.008)   # бант на ленте
    def curls(s,v):   # чёрные кудри по бокам и на затылке из-под шляпы, как у чёрта на концерте
        g=np.random.default_rng(31); C=np.array([0,.115,.165]); ax=np.abs(v[:,0]); q=v[(v[:,2]>-.24)&(v[:,2]<.24)&(((v[:,1]>.27)&(ax<.40))|((v[:,1]>.17)&(v[:,2]>.06)&(ax>.20)))&(np.linalg.norm((v-C)/[.335,.43,.40],axis=1)>.72)&~((ax>.325)&(v[:,2]<.12))]
        M=430; keep=[]
        for i in g.permutation(len(q))[:M*14]:
            if len(keep)<M and (not keep or np.min(np.linalg.norm(q[keep]-q[i],axis=1))>.021): keep.append(i)
        b=q[keep]; M=len(b); n=norm((b-C)/np.array([.335,.43,.40])**2*np.array([1,1,.5])); S=np.sign(b[:,0]); K=34; t=np.linspace(0,1,K); side=np.clip((np.abs(b[:,0])-.18)/.1,0,1); L=(.17+.17*g.random(M))*(1+.25*np.clip(-b[:,2],0,.3)/.3)
        P=np.zeros((M,K,3)); P[:,0]=b; d=norm(n+np.stack([.75*S*side,.22+0*S,.10+0*S],-1)+g.normal(0,.22,(M,3)))
        for k in range(1,K): d=norm(d+np.array([0,0,-1.])*(2.3/K)+g.normal(0,.10,(M,3))); P[:,k]=P[:,k-1]+d*(L/(K-1))[:,None]
        T=np.gradient(P,axis=1); T=norm(T); u=norm(np.cross(T,np.array([.3,.9,.2]))); w=np.cross(T,u); ph=g.random(M)*6.3; fr=(17+9*g.random(M))*np.sign(g.random(M)-.5); R=(.0115+.0075*g.random(M))[:,None]*np.clip(t*7,0,1)*(1-.35*t); a=ph[:,None]+fr[:,None]*t*L[:,None]/.28; H=P+u*(R*np.cos(a))[...,None]+w*(R*np.sin(a))[...,None]
        m=15; F_=np.repeat(H,m,0); N=len(F_); of=g.normal(0,.0058,(N,1,3)); F_=F_+of*(1+.5*np.sin(t*9+g.random((N,1))*6))[...,None]+g.normal(0,1,(N,1,3))*.014*(t[None,:,None]**2)*(g.random((N,1,1))<.25)
        yl=.17+.07*g.random((N,1)); ov=np.maximum(yl-F_[...,1],0)*(np.abs(F_[...,0])>.20); F_[...,1]+=ov*(1+.8*g.random((N,1))); lm=HAT[2]-.040-.075*g.random((N,1))-.09*np.clip(-F_[...,1]-.0,0,.3); ov=np.maximum(F_[...,2]-lm,0); F_[...,2]-=ov*(1+.9*g.random((N,1))); side_=np.repeat(np.where(b[:,1]>.36,3,np.where(b[:,0]<0,0,1)),m)
        for k in (0,1,3): i=np.where(side_==k)[0]; s.sway[k].location=C; hair('kudri%d'%k,F_[i]-C,np.linspace(1,.45,K)[None]*np.full((len(i),1),.00165),mat('curl',(.010,.008,.009),.30,spec=.6),s.sway[k])
    def palm(s,z):   # «пальма»: виски выбриты, дреды стянуты на макушке и падают фонтаном
        g=np.random.default_rng(12); sk=z[s.kind+'_up_v']; C=np.array([0,.115,.165]); sk=sk[np.linalg.norm((sk-C)/[.335,.43,.40],axis=1)>.80]; T=np.array([-.015,.115,sk[(np.abs(sk[:,0])<.05)&(np.abs(sk[:,1]-.11)<.05),2].max()]); from scipy.spatial import cKDTree; tr=cKDTree(sk)
        def out(p,o): d,i=tr.query(p); q=sk[i]; n=norm(q-C); h=((p-q)*n).sum(-1,keepdims=True); return p+n*np.maximum(0,o-h)*(np.linalg.norm(p-q,axis=-1,keepdims=True)<.16)
        cr=lambda n,t: (np.array([.42,.004,.006])[None,None]*(1-t)[...,None]+np.array([.92,.030,.030])[None,None]*t[...,None])*(.72+.5*g.random((n,1,1)))
        # косы по голове от линии волос к узлу
        M=30; K=16; t=np.linspace(0,1,K); ph=np.linspace(0,2*PI,M,endpoint=False)+g.normal(0,.05,M); S0=np.stack([.235*np.sin(ph),T[1]-.02-.265*np.cos(ph)*np.where(np.cos(ph)>0,.98,1.05),0*ph],-1)
        for i in range(M): c=sk[(np.abs(sk[:,0]-S0[i,0])<.03)&(np.abs(sk[:,1]-S0[i,1])<.03)&(sk[:,2]>.0)]; S0[i,2]=c[:,2].max() if len(c) else .30
        A=S0[:,None]*(1-t[None,:,None])+T*t[None,:,None]; A=out(A.reshape(-1,3)+[0,0,.05],.010).reshape(M,K,3); A=np.stack([out(A[:,j]-norm(A[:,j]-C)*.03,.012+.022*t[j]**3) for j in range(K)],1); rope('furb',A,np.interp(t,[0,.15,1],[.006,.019,.017])[None]*(.9+.25*g.random((M,1))),vcol('dread',.40),s.hair,cr(M,np.tile(.25+.4*t,(M,1)))*np.clip((t-.45)/.4,0.03,1)[None,:,None])
        tube('furt',[(T[0]+.064*math.cos(a),T[1]+.064*math.sin(a),T[2]+.030) for a in np.linspace(0,2*PI,14)],.017,mat('hband',(.012,.010,.012),.5),s.hair)
        # фонтан
        M=78; K=22; t=np.linspace(0,1,K); ph=np.arange(M)*2.39996+g.normal(0,.10,M); ph=(ph+.36*np.sin(2*ph))%(2*PI); el=.30+1.05*((np.arange(M)+.5)/M)**.9; x,y=np.sin(ph),-np.cos(ph); fr=np.clip(-y,0,1)*np.exp(-(x/.5)**2); L=(.80+.42*g.random(M))*(1-.50*fr); fall=np.abs(x)>.45
        P=np.zeros((M,K,3)); P[:,0]=T+np.stack([.050*x*np.cos(el),.050*y*np.cos(el),.020+0*x],-1); d=np.stack([x*np.cos(el),y*np.cos(el),np.sin(el)],-1); grav=2.5+.9*g.random(M)+1.0*fr; cu=g.normal(0,.42,(M,3)); 
        for j in range(1,K):
            d=norm(d+(np.stack([0*x,0*x,-grav*(.35+1.3*t[j])],-1)+cu*np.sin(t[j]*5+ph*3)[:,None]+np.stack([x*.5,y*.4,0*x],-1))/K*1.55); q=P[:,j-1]+d*(L/(K-1))[:,None]; q=out(q,.030+.02*t[j]); k=np.linalg.norm((q-C)/[.365,.46,.43],axis=1,keepdims=True); q=np.where(k<1,C+(q-C)/np.maximum(k,.3),q); d=norm(q-P[:,j-1]); P[:,j]=q
        Rr=np.interp(t,[0,.10,.6,.93,.98,1],[.018,.0275,.0265,.0230,.0170,.004])[None]*(.80+.40*g.random((M,1))); col=cr(M,np.tile(np.interp(t,[0,.2,1],[.25,.75,1.25]),(M,1))); gr=np.where(y<-.55,2,np.where(y>.55,3,np.where(x<0,0,1)))
        for q in range(4):
            i=np.where(gr==q)[0]; o=s.sway[q]; o.location=T; rope('fur%d'%q,P[i]-T,Rr[i],vcol('dread',.40),o,col[i]); n=9; f=np.repeat(P[i]-T,n,0); N=len(f); f=f+g.normal(0,1,(N,1,3))*.012+np.cumsum(g.normal(0,.0035,(N,K,3)),1)+g.normal(0,1,(N,1,3))*.05*t[None,:,None]**3; hair('fuz%d'%q,f,np.linspace(1,.25,K)[None]*np.full((N,1),.0011),vcol('dread',.40),o,np.repeat(col[i],n,0)*1.15)
    def wig(s,z):   # клоунский парик по фото: широкая алая копна тонкого мягкого волоса, лоб открыт, низ у подбородка
        g=np.random.default_rng(21); s.swk=.45; C=np.array([0,.115,.165]); q=z['clown_up_v']; ax=np.abs(q[:,0]); hl=.330-2.35*np.clip(ax-.13,0,1)**1.5-1.5*np.clip(q[:,1]+.16,0,.42); m=(q[:,2]>hl)&(q[:,2]>-.26)&(ax<.358)&(np.linalg.norm(q-C,axis=1)>.29)&~((ax>.270)&(q[:,1]<.32)&(q[:,2]<.165)); q=q[m]; n=norm((q-C)/np.array([.335,.43,.40])**2)
        M=640; ci=g.permutation(len(q))[:M*12]; keep=[]
        for i in ci:
            if len(keep)<M and (not keep or np.min(np.linalg.norm(q[keep]-q[i],axis=1))>.026): keep.append(i)
        b=q[keep]; bn=n[keep]; M=len(b); E=np.array([0,.17,.15]); S=np.sign(b[:,0]+1e-4)
        # куда тянется прядь: точка на оболочке копны
        d=norm((b-E)/[.36,.42,.42]+np.stack([.16*S,-.02+0*S,.07+0*S],-1)+g.normal(0,.15,(M,3))); up=np.clip(d[:,2],0,1); dn=np.clip(-d[:,2],0,1); fr=np.clip(-d[:,1],0,1)
        crest=np.exp(-(d[:,0]/.42)**2)*up; rad=np.stack([.84-.28*dn-.10*up,.62-.13*fr,np.where(d[:,2]>0,.70+.24*crest,.84)],-1)*(.70+.46*g.random((M,1))**.8+.06*np.sin(b[:,:1]*23+b[:,1:2]*17)); T=E+d*rad; T[:,2]-=.10*np.abs(d[:,0])*(1-up*.6); T+=g.normal(0,.045,(M,3))
        K=7; t=np.linspace(0,1,K); L=np.linalg.norm(T-b,axis=1,keepdims=True); c1=b+bn*L*.42+np.stack([0*S,0*S,.10*L[:,0]*(1-.8*dn)],-1); c2=T-(d*.30+np.stack([.05*S,0*S,-.16-.22*dn],-1))*L*1.0; u=t[None,:,None]; bend=g.normal(0,1,(M,3))*L*.16; c2=c2+bend; c1=c1-bend*.35; A=b[:,None]*(1-u)**3+3*c1[:,None]*u*(1-u)**2+3*c2[:,None]*u*u*(1-u)+T[:,None]*u**3
        per=185; N=M*per; id=np.repeat(np.arange(M),per); of=g.normal(0,.023,(N,3)); of-=bn[id]*(of*bn[id]).sum(1,keepdims=True); fly=np.where(g.random(N)<.12,.060,.011); wild=g.normal(0,1,(N,3))*fly[:,None]; le=.66+.38*g.random(N)**.8
        tt=t[None]*le[:,None]; ix=tt*(K-1); i0=np.minimum(ix.astype(int),K-2); f_=(ix-i0)[...,None]; P=A[id[:,None],i0]*(1-f_)+A[id[:,None],i0+1]*f_+of[:,None]*(1.30-1.18*tt[...,None]**.8)+wild[:,None]*tt[...,None]**1.7; ph=g.random((N,3))*6; P=P+(.020*np.sin(t[None,:,None]*5+ph[:,None])+.009*np.sin(t[None,:,None]*12+ph[:,None,::-1]))*tt[...,None]
        zz=P[...,2]+g.normal(0,.055,(N,1)); ax_=np.abs(P[...,0])+g.normal(0,.025,(N,1)); s1=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1)); lim=.385*s1(.27,.13,zz)*s1(.20,.30,ax_)*s1(-.62,-.30,zz)+(-1)*(1-s1(.27,.13,zz)*s1(.20,.30,ax_)*s1(-.62,-.30,zz)); ov=np.maximum(lim-P[...,1],0); P[...,1]+=ov*(1+.45*g.random((N,1))); P[...,2]-=ov*(.10+.45*g.random((N,1)))   # у щёк волос лежит за ушами
        br=(.74+.30*g.random((N,1)))*(.80+.42*g.random((M,1)))[id]; dp=np.clip(np.linalg.norm((P-E)/[.80,.60,.66],axis=-1),0,1.15); sh=.16+.84*np.clip((dp-.40)/.30,0,1)**1.3; col=(np.array([.95,.014,.022])*br)[:,None]*sh[...,None]; tip=np.clip((tt-.62)/.38,0,1)[...,None]**1.5*np.clip((dp-.80)/.2,0,1)[...,None]; col=col*(1-.55*tip)+np.array([1.,.070,.060])*.55*tip; dx,dz=d[:,0],d[:,2]; q1=np.exp(-((dx-.40)/.24)**2-((dz-.84)/.30)**2)*(d[:,1]<.45); q2=np.exp(-((dx-.90)/.26)**2-((dz+.32)/.26)**2)*(d[:,1]<.35); sw=np.clip((q1+q2+g.normal(0,.10,M)-.36)/.20,0,1)[id]*np.where(g.random(N)<.90,1,.15); sw=(sw[:,None]*np.clip((tt-.30)/.35,0,1))[...,None]; sil=np.array([.92,1.0,1.02])*(.60+.50*g.random((N,1,1)))*(.35+.65*sh[...,None]); col=col*(1-sw)+sil*sw
        Rr=np.interp(t,[0,.5,1],[1,.85,.22])[None]*(.00072+.00045*g.random((N,1))); fm=vcol('furm',.50); x,y=b[:,0]/.3,(b[:,1]-.1)/.35; gr=np.where(y<-.75,2,np.where(y>.75,3,np.where(x<0,0,1)))[id]
        for k in range(4): i=np.where(gr==k)[0]; s.sway[k].location=C; hair('fur%d'%k,P[i]-C,Rr[i],fm,s.sway[k],col[i])
    def glasses(s,p=None):   # золотые круглые очки, над стёклами пальмы
        g=empty('gls',p or s.hs,(0,-.348,.032)); au=mat('gold2',(.86,.52,.10),.18,1.,bump=.25,bscale=60); au2=mat('gold3',(.92,.60,.16),.12,1.); ln=lensmat(); 
        for q in (-1,1):
            e=empty('gle',g,(q*.155,0,0),(0,0,q*.10)); r=.126; tube('gr',[(r*math.cos(a),0,r*math.sin(a)) for a in np.linspace(0,2*PI,33)[:-1]],.0135,au,e,closed=True); tube('gr2',[((r-.011)*math.cos(a),-.010,(r-.011)*math.sin(a)) for a in np.linspace(0,2*PI,33)[:-1]],.0045,au2,e,closed=True)
            for i in range(30): a=i/30*2*PI; prim('sph','gb',au2,e,((r+.013)*math.cos(a),-.007,(r+.013)*math.sin(a)),r=.0070+.0022*(i%3==0),u=10,v=8)
            o=prim('sph','gln',ln,e,(0,.004,0),r=r-.004,u=40,v=20); o.scale=(1,.14,1)
            pt=empty('gpt',e,(q*.030,-.004,r+.008),(0,q*.20,0)); H=.150; ax=[(q*.020*math.sin(u*2.2),0,H*u) for u in np.linspace(0,1,8)]; tube('gtr',[(*a,1.25-.55*i/7) for i,a in enumerate(ax)],.0095,au,pt)
            for i in range(6): tube('grg',[(ax[1+i][0]+.0105*math.cos(b),.0105*math.sin(b),ax[1+i][2]) for b in np.linspace(0,2*PI,9)[:-1]],.0026,au2,pt,closed=True,res=1)
            top=np.array(ax[-1]); V=[];F_=[]
            for i,(a,l) in enumerate(zip(np.linspace(-.30,PI+.30,9),(.105,.130,.138,.128,.110,.128,.138,.130,.105))):   # листья веером
                n=13; dx=np.array([math.cos(a),(-1)**i*.22,math.sin(a)*.75+.25]); dx/=np.linalg.norm(dx); c=top.copy(); L=[]
                for k in range(n): t=k/(n-1); L.append(c.copy()); dx=dx+np.array([0,0,-.17]); dx/=np.linalg.norm(dx); c=c+dx*l/(n-1)
                for sd in (-1,1):
                    o0=len(V); 
                    for k in range(n): t=k/(n-1); w=.031*math.sin(PI*min(1,t*.92+.10))**.8*(1 if k%2 else .52); nr=np.cross(L[min(k+1,n-1)]-L[max(k-1,0)],[0,1,0]); nr/=max(1e-6,np.linalg.norm(nr)); V+=[L[k]+[0,-.004,0],L[k]+nr*sd*w+[0,.006,0]]
                    F_+=[(o0+2*k,o0+2*k+1,o0+2*k+3,o0+2*k+2) for k in range(n-1)]
            o=npmesh('glf',np.array(V),np.array(F_),None,au2,pt,smooth=False); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.0035
            for i in range(3): prim('sph','gco',au,pt,(top[0]+(i-1)*.012,-.010,top[2]-.010-.004*(i%2)),r=.0085,u=12,v=8)
            for a,l in ((-.55,.05),(-.15,.062),(.25,.050)): prim('box','gps',au2,e,(q*(r+.012)*math.cos(a),-.006,(r+.012)*math.sin(a)+.0),(0,-q*(a+.6),0),s=(l*.5,.006,.013),bevel=.003)   # листья по внешнему краю
            tube('gtm',[(q*(r+.004),.006,.035),(q*(r+.055),.05,.040),(q*(r+.105),.18,.036),(q*(r+.110),.36,.022)],.0085,au,e)
        tube('gbr',[(-.046,-.004,.030),(-.02,-.020,.048),(.02,-.020,.048),(.046,-.004,.030)],.0100,au,g); [prim('sph','gb',au2,g,(x,-.028,.048),r=.008,u=10,v=8) for x in (-.018,0,.018)]; return g
    def lid(s,c,f=None,c2=None): # 0 открыт, 1 закрыт
        for i,(u,l) in enumerate(s.lids):
            k=c if (i==0 or c2 is None) else c2; k=k if s.kind=='robo' else -.05+.92*k; u.rotation_euler=(-.52+k*1.45+.25,0,0); u.rotation_euler.x=.25+(-.60)*(1-k)+.62*k; l.rotation_euler=(.42-.62*k,0,0)
            if f is not None: KI(u,'rotation_euler',f,0); KI(l,'rotation_euler',f,0)
    def look(s,x,y,f=None):
        for e in s.eyes:
            e.rotation_euler=(-y,0,x)
            if f is not None: KI(e,'rotation_euler',f)
    def setjaw(s,a,f=None,jx=0.):
        import mimic; R_,dr=mimic.JAW.get(s.kind,(.34,.05)); s.jaw.rotation_euler=(a*R_,jx*.35,jx*.25); s.jaw.location=(jx*.05,.05,-.20-a*dr); s.ctl[7].location=(a,a*a,jx)
        if f is not None: KI(s.jaw,'rotation_euler',f); KI(s.jaw,'location',f); KI(s.ctl[7],'location',f)
    def face(s,v,f=None,k=1.):   # мимика: вектор из mimic.CH
        if s.kind in ('robo',): k=k*.75
        for i,c in enumerate(s.ctl[:7]):
            c.location=tuple(float(x)*k for x in v[3*i:3*i+3])
            if f is not None: KI(c,'location',f)
    def ctl_(s,name):   # восемь пустышек, которые двигают мимику
        if not hasattr(s,'ctl'): s.ctl=[empty(name+'_м%d'%i) for i in range(8)]
        return s.ctl
    def halfteeth(s,tz,TT,tm):   # верхний ряд зубов делится пополам вместе с маской; стержни и бусы между половинами и головой
        v,F_=tz['up_v'],tz['up_f']; c=TT.color(tz['up_m'],s.kind); x=v[F_].mean(1)[:,0]; bpy.data.objects.remove(s.teeth[0]); G=empty('zub',s.hs)
        for i,q in enumerate((-1,1)): u,g=np.unique(F_[x*q>0],return_inverse=True); o=npmesh('t_up'+'LR'[i],v[u],g.reshape(-1,F_.shape[1]),c[u],tm,s.hin[i]); o.location=(0,-.004,-.018)
        s.teeth[0]=G; br=mat('brass',(.80,.52,.20),.18,1.); w=mat('studw',(.75,.76,.80),.18,metal=1)
        for i,q in enumerate((-1,1)):
            for A,B,r in (((q*.235,-.13,.05),(q*.080,-.205,.045),.0105),((q*.20,-.12,.27),(q*.075,-.235,.27),.0065),((q*.19,-.10,-.13),(q*.090,-.200,-.10),.0065)): g=empty('shtok',s.hs); g.rotation_mode='QUATERNION'; prim('cyl','sht',br,g,(0,0,.5),r=r,h=1,u=16); k=prim('sph','shb',br,s.hin[i],B,r=r*2.1,u=16,v=10); s.rig.append((i,Vector(A),Vector(B),[g],k))
        s.rig.append((1,Vector((.055,-.23,.405)),Vector((.060,-.262,.372)),[prim('sph','busy',w,s.hs,r=.0125,u=14,v=8) for _ in range(17)],None))   # нитка бус тянется от причёски к правой половине
        s.rod=[o for _,_,_,L,k in s.rig for g in L for o in ([g] if g.type=='MESH' else list(g.children))]+[k for *_,k in s.rig if k]
    def three(s,a,f=None):
        a=max(0,a); u,w=min(1,a/.55),min(1.15,max(0,(a-.42)/.58)); w=w*w*(3-2*w) if w<1 else w; th=.20*u+1.33*w; sx=.205*u+.225*w; P=[]
        for i,q in enumerate((-1,1)): e=s.tri[i]; e.location=(q*sx,YS-.015*u+.05*w,(.010*u if i else -.012*u)); e.rotation_euler=(0,q*.035*u*(1-w),q*th); f is None or (KI(e,'location',f),KI(e,'rotation_euler',f)); P.append(Matrix.Translation(e.location)@e.rotation_euler.to_matrix().to_4x4()@Matrix.Translation((0,-YS,0)))
        k=min(1,max(0,(a-.10)/.75)); k=k*k*(3-2*k); j=s.jaw; j.location.z-=.055*u+.010*k; j.location.y-=.030*u+.150*k; j.rotation_euler.x+=.08*u-.10*k; f is None or (KI(j,'location',f),KI(j,'rotation_euler',f))
        for i,A,B,L,_ in s.rig:
            b=P[i]@B; d=b-A
            if len(L)==1: g=L[0]; g.location=A; g.rotation_quaternion=d.to_track_quat('Z','Y'); g.scale=(1,1,max(.001,d.length)); f is None or [KI(g,c,f) for c in ('location','rotation_quaternion','scale')]
            else:
                for n,o in enumerate(L): t=n/(len(L)-1); o.location=A+d*t-Vector((0,0,.5*max(.05,.30-d.length)*4*t*(1-t))); f is None or KI(o,'location',f)
    def split(s,a,f=None): # раскрыть лицо
        if s.tri: return s.three(a,f)
        if s.door is None: return
        g=s.door; g.location=(.285+.030*a,-.040-.035*min(1,max(0,a*3)),0); g.rotation_euler=(0,-.05*a,a*2.05)
        if f is not None: KI(g,'location',f); KI(g,'rotation_euler',f)
    def arm(s,i,tgt,hand='rest',hrot=(0,0,0),f=None,elb=None,sh=0.):
        A=s.arms[i]; q=A['s']; S=Vector((q*(.485-.25*max(0,sh)),.02,-.17+sh)); T=Vector(tgt); a,b=.55,.50; d=T-S; L=min(d.length,(a+b)*.998); dn=d.normalized(); elb=elb or getattr(s,'elb',None); hint=Vector((q*elb[0],elb[1],elb[2]) if elb else (q*1.0,.35,-1.0)); hp=(hint-hint.dot(dn)*dn).normalized(); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(0,a*a-x*x)); E=S+dn*x+hp*h; W=S+dn*L
        up=(E-S).normalized(); fo=(W-E).normalized(); A['u'].location=S; A['u'].rotation_quaternion=(-up).to_track_quat('Z','Y'); A['f'].location=E; A['f'].rotation_quaternion=(-fo).to_track_quat('Z','Y'); A['h'].location=W; A['h'].rotation_quaternion=Euler((hrot[0],hrot[1]*q,hrot[2]*q)).to_quaternion()
        w=HANDS.get(hand,hand) if isinstance(hand,str) else hand
        for j,row in enumerate(A['fg']):
            c=float(w[j]); row[0].rotation_euler=(c*.9,(j-1.5)*float(w[4]),0); row[1].rotation_euler=(c*1.1,0,0); row[2].rotation_euler=(c*.8,0,0)
            if f is not None: [KI(o,'rotation_euler',f) for o in row]
        pq=None
        for k,o in enumerate(A['tb']):
            v=Vector((-math.cos(w[5])*.9,-math.sin(w[6]+k*.35)*.9,math.sin(w[5])+.25)); g=v.to_track_quat('Z','X'); o.rotation_quaternion=g if pq is None else pq.inverted()@g; pq=g
            if f is not None: KI(o,'rotation_quaternion',f)
        if f is not None:
            for g in (A['u'],A['f'],A['h']): KI(g,'location',f); KI(g,'rotation_quaternion',f)
    def grip(s,i,R,w,f=None,thumb=None,fing=None):   # кисть по матрице R (в системе тела): w смешивает с обычной позой; thumb: два направления большого пальца в осях кисти
        A=s.arms[i]; L0=A['h'].location.copy(); Q0=A['h'].rotation_quaternion.copy(); T=R.to_translation(); loc=L0.lerp(T,w); q=Q0.slerp(R.to_quaternion(),w); cur=[[o.rotation_euler.copy() for o in r] for r in A['fg']]; tb=[o.rotation_quaternion.copy() for o in A['tb']]; s.arm(i,loc,'rest',(0,0,0),None); A['h'].rotation_quaternion=q
        for j,r in enumerate(A['fg']):
            for k,o in enumerate(r): c=(fing[j]*(.9,1.1,.8)[k] if fing else cur[j][k].x); o.rotation_euler=(cur[j][k].x+(c-cur[j][k].x)*w,cur[j][k].y,0); f is not None and KI(o,'rotation_euler',f)
        pq=None
        for k,o in enumerate(A['tb']):
            if thumb: g=Vector((thumb[k][0]*A['s']*A['s'],thumb[k][1],thumb[k][2])).to_track_quat('Z','X'); t=g if pq is None else pq.inverted()@g; pq=g; o.rotation_quaternion=tb[k].slerp(t,w)
            else: o.rotation_quaternion=tb[k]
            f is not None and KI(o,'rotation_quaternion',f)
        if f is not None:
            for g in (A['u'],A['f'],A['h']): KI(g,'location',f); KI(g,'rotation_quaternion',f)
    def free(s,i,loc,q,f=None):   # кисть сама по себе, без руки
        h=s.arms[i]['h']; h.location=loc; h.rotation_quaternion=q
        if f is not None: KI(h,'location',f); KI(h,'rotation_quaternion',f)
    def pose(s):
        for i,q in ((0,-1),(1,1)): s.arm(i,(q*.44,-.60,-1.02),'rest',(PI/2-.02,0,-.30))
HANDS=dict(rest=(.42,.40,.42,.46,.13,.5,.3),open=(.10,.05,.08,.14,.20,.3,.2))
def glow(n,col,e): return mat(n,(0,0,0),.5,emit=col,es=e)
