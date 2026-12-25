import bpy, math, os, sys, json, numpy as np
from mathutils import Vector, Euler, Matrix
D=os.path.dirname(os.path.abspath(__file__)); PI=math.pi
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
_m={}
SHARE=None   # сборка всех сцен в один файл: одинаковые сетки хранятся один раз (см. show.py)
def shared(kind,n,m,p,*arr):
    if SHARE is None: return None,None
    import hashlib; h=hashlib.md5(kind.encode()); [h.update(np.ascontiguousarray(a).tobytes()) for a in arr if a is not None]; k=h.hexdigest(); d=SHARE.get(k)
    if d is None: return k,None
    o=bpy.data.objects.new(n,d); link(o,p)
    if m: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    return k,o
def mat(name,col=(1,1,1),rough=.4,metal=0,emit=None,es=1,coat=0,vc=False,bump=0,bscale=40,sss=0,alpha=1,spec=.5,sheen=0,glitter=0):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); s=lambda k,v: b.inputs[k].__setattr__('default_value',v)
    s('Base Color',(*col,1)); s('Roughness',rough); s('Metallic',metal); s('Coat Weight',coat); s('Coat Roughness',.08); s('Specular IOR Level',spec); s('Sheen Weight',sheen)
    if sss: s('Subsurface Weight',sss); s('Subsurface Radius',(.06,.02,.012)); s('Subsurface Scale',.5)
    if emit: s('Emission Color',(*emit,1)); s('Emission Strength',es)
    if vc:
        a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; nt.links.new(a.outputs['Color'],b.inputs['Base Color']); q=nt.nodes.new('ShaderNodeAttribute'); q.attribute_name='rm'; sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(q.outputs['Vector'],sp.inputs[0]); nt.links.new(sp.outputs[0],b.inputs['Roughness']); nt.links.new(sp.outputs[1],b.inputs['Metallic'])
    if bump or glitter:
        tc=nt.nodes.new('ShaderNodeTexCoord'); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump or 1; bp.inputs['Distance'].default_value=.01
        if glitter:
            vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=glitter; nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[0].default_value=.55; ge=nt.nodes.new('ShaderNodeNewGeometry'); sb=nt.nodes.new('ShaderNodeVectorMath'); sb.operation='SUBTRACT'; sb.inputs[1].default_value=(.5,.5,.5); nt.links.new(vo.outputs['Color'],sb.inputs[0]); nt.links.new(ge.outputs['Normal'],mx.inputs[4]); nt.links.new(sb.outputs[0],mx.inputs[5]); nn=nt.nodes.new('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; nt.links.new(mx.outputs[1],nn.inputs[0]); nt.links.new(nn.outputs[0],b.inputs['Normal'])
        else:
            nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=bscale; nz.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    _m[name]=m; return m
def link(o,p=None,loc=None,rot=None,scale=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if p: o.parent=p
    if loc is not None: o.location=loc
    if rot is not None: o.rotation_euler=rot
    if scale is not None: o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    return o
def empty(n,p=None,loc=(0,0,0),rot=(0,0,0),sc=None):
    o=bpy.data.objects.new(n,None); o.empty_display_size=.1; o=link(o,p,loc,rot)
    if sc: o.scale=sc
    return o
def npmesh(n,v,f,c=None,m=None,p=None,smooth=True):
    K,o=shared('m',n,m,p,v,f,c)
    if o: return o
    me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); k=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); 
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True)
    if c is not None:
        a=me.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([c[:,:3],np.ones((len(c),1))],1).astype(np.float32).ravel()); b=me.attributes.new('rm','FLOAT_VECTOR','POINT'); b.data.foreach_set('vector',np.concatenate([c[:,3:5],np.zeros((len(c),1))],1).astype(np.float32).ravel())
    o=bpy.data.objects.new(n,me); 
    if m: me.materials.append(m)
    if K: SHARE[K]=me
    return link(o,p)
def prim(kind,n,m=None,p=None,loc=(0,0,0),rot=(0,0,0),scale=1,smooth=True,bevel=0,**k):
    import bmesh
    bm=bmesh.new()
    if kind=='box': bmesh.ops.create_cube(bm,size=1); s=k['s']; [setattr(v,'co',Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))) for v in bm.verts]
    if kind=='sph': bmesh.ops.create_uvsphere(bm,u_segments=k.get('u',32),v_segments=k.get('v',20),radius=k['r'])
    if kind=='cyl': bmesh.ops.create_cone(bm,cap_ends=k.get('caps',True),segments=k.get('u',48),radius1=k['r'],radius2=k.get('r2',k['r']),depth=k['h'])
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me)
    if m: me.materials.append(m)
    if smooth:
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        if kind!='sph': me.set_sharp_from_angle(angle=.7)
    link(o,p,loc,rot,scale)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.harden_normals=False
    return o
def lathe(n,prof,m,p=None,seg=64,a0=0,a1=2*PI,**k):
    cl=abs(a1-a0-2*PI)<1e-6; N=seg if cl else seg+1; A=np.linspace(a0,a1,seg+1)[:N]; P=np.array(prof,np.float32); v=np.stack([np.outer(np.sin(A),P[:,0]),-np.outer(np.cos(A),P[:,0]),np.tile(P[:,1],(N,1))],-1).reshape(-1,3); K=len(P); f=[]
    for i in range(seg):
        j=(i+1)%N
        for q in range(K-1): f.append((i*K+q,j*K+q,j*K+q+1,i*K+q+1))
    o=npmesh(n,v,np.array(f),None,m,p); o.data.set_sharp_from_angle(angle=.6); 
    return link(o,None,**k) if k else o
def tube(n,pts,r,m,p=None,closed=False,res=3,smooth=True):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; s=c.splines.new('NURBS' if smooth else 'POLY'); s.points.add(len(pts)-1)
    for q,t in zip(s.points,pts): q.co=(*t[:3],1); q.radius=t[3] if len(t)>3 else 1
    if smooth: s.order_u=3; s.use_endpoint_u=True
    s.use_cyclic_u=closed; c.use_fill_caps=True; o=bpy.data.objects.new(n,c); c.materials.append(m) if m else 0; return link(o,p)
def hair(n,P,R,m,p=None,col=None): # P: [N,K,3], R: [N,K]
    k_,o=shared('h',n,m,p,P,R,col)
    if o: return o
    h=bpy.data.hair_curves.new(n); N,K=P.shape[:2]; h.add_curves([K]*N); h.position_data.foreach_set('vector',P.astype(np.float32).ravel()); a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',R.astype(np.float32).ravel())
    if col is not None: a=h.attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col.reshape(-1,3) if col.ndim==3 else np.repeat(col,K,0),np.ones((N*K,1))],1).astype(np.float32).ravel())
    o=bpy.data.objects.new(n,h); h.materials.append(m)
    if k_: SHARE[k_]=h
    return link(o,p)
def key(o,path,t,v,i='BEZIER',idx=None):
    if idx is None: setattr(o,path,v); o.keyframe_insert(path,frame=t)
    else: getattr(o,path)[idx]=v; o.keyframe_insert(path,index=idx,frame=t)
def light(n,kind,loc,e,col=(1,1,1),size=1,rot=None,aim=None,p=None,spot=None,blend=.6):
    l=bpy.data.lights.new(n,kind); l.energy=e; l.color=col
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=size
    if spot: l.spot_size=spot; l.spot_blend=blend
    o=bpy.data.objects.new(n,l); link(o,p,loc,rot)
    if aim is not None: o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o

# --- запись движения: значения копятся по кадрам и ложатся в кривые разом ---
REC={}
def KI(o,path,f,idx=None):
    k=(o.as_pointer(),path); r=REC.get(k)
    if r is None: r=REC[k]=[o,path,idx,[],[]]
    if idx is None: r[2]=None
    v=getattr(o,path); r[3].append(f); r[4].append(tuple(v) if hasattr(v,'__len__') else v)
def flush(eps=2e-4):
    cb={}
    for (o,path,idx,F_,V_) in REC.values():
        try: ID=o.id_data; dp=path if o==ID else o.path_from_id(path)
        except ReferenceError: continue
        A=np.array(V_,dtype=np.float64).reshape(len(F_),-1); X=np.array(F_,np.float64); X,u=np.unique(X[::-1],return_index=True); A=A[::-1][u]; flag=isinstance(V_[0],bool); multi=hasattr(V_[0],'__len__')
        for j in range(A.shape[1]):
            if idx is not None and j!=idx: continue
            y=A[:,j]
            if np.ptp(y)<1e-6: continue
            keep=np.ones(len(y),bool)
            if flag: keep[1:]=y[1:]!=y[:-1]
            else:
                e=eps*(1 if np.ptp(y)<20 else np.ptp(y)*.02)
                for _ in range(5):   # лишние точки на прямых участках убираем
                    k=np.where(keep)[0]
                    if len(k)<5: break
                    a,b,c=k[:-2:2],k[1:-1:2],k[2::2]; n=min(len(a),len(b),len(c)); a,b,c=a[:n],b[:n],c[:n]; t=(X[b]-X[a])/(X[c]-X[a]); ok=np.abs(y[a]*(1-t)+y[c]*t-y[b])<e; keep[b[ok]]=False
            if ID not in cb:
                ad=ID.animation_data_create(); ac=ad.action or bpy.data.actions.new(ID.name); ad.action=ac; sl=ad.action_slot or ac.slots.new(ID.id_type,ID.name); ad.action_slot=sl; l=ac.layers[0] if ac.layers else ac.layers.new('L'); st=l.strips[0] if l.strips else l.strips.new(type='KEYFRAME'); cb[ID]=st.channelbag(sl,ensure=True)
            fc=cb[ID].fcurves.new(dp,index=j if multi else 0); n=int(keep.sum()); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.stack([X[keep],y[keep]],1).astype(np.float32).ravel()); fc.keyframe_points.foreach_set('interpolation',np.full(n,0 if flag or path=='energy' and 0 else 1,np.int32)); fc.update()
    REC.clear()
def rope(n,A,R,m,p=None,col=None,sides=7,twist=5.,ridge=.22,flat=.72):   # пряди-косицы: A [M,K,3] оси, R [M,K] толщина
    M,K=A.shape[:2]; T=np.gradient(A,axis=1); T/=np.maximum(1e-6,np.linalg.norm(T,axis=2,keepdims=True)); N=np.cross(T[:,0],np.array([.3,.2,1.])); N/=np.maximum(1e-6,np.linalg.norm(N,axis=1,keepdims=True)); V=np.empty((M,K,sides,3)); a=np.arange(sides)/sides*2*PI; t=np.linspace(0,1,K); ph=np.random.default_rng(3).random(M)*6
    for k in range(K):
        N=N-T[:,k]*(N*T[:,k]).sum(1,keepdims=True); N/=np.maximum(1e-6,np.linalg.norm(N,axis=1,keepdims=True)); B=np.cross(T[:,k],N); w=a[None]+0*ph[:,None]; r=R[:,k,None]*(1+ridge*np.cos(2*w+ph[:,None]+twist*2*PI*t[k])+.10*np.cos(5*w-ph[:,None]*2+9*t[k])); V[:,k]=A[:,k,None]+N[:,None]*(r*np.cos(w))[...,None]+B[:,None]*(r*flat*np.sin(w))[...,None]
    i,k,s=np.meshgrid(np.arange(M),np.arange(K-1),np.arange(sides),indexing='ij'); q=lambda k,s:(i*K+k)*sides+s%sides; f=np.stack([q(k,s),q(k,s+1),q(k+1,s+1),q(k+1,s)],-1).reshape(-1,4)
    c=None if col is None else np.concatenate([np.repeat(col[:,:,None],sides,2).reshape(-1,3),np.zeros((M*K*sides,2))+[.42,0]],1); return npmesh(n,V.reshape(-1,3),f,c,m,p)
