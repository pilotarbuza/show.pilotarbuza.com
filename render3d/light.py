# Облегчение сцен для окна Blender: неподвижные детали с одним материалом склеиваются, слишком густые сетки прореживаются
import bpy,bmesh,re,time,numpy as np
from mathutils import Matrix
KEEP=re.compile(r'(\d\d )?(wood|woodL|gwood|gwood2|ledge|twill|ink|face|iris|teeth|pl\d|luchm|glass|smoke|puff)')   # рисунок зависит от положения детали
DENSE=dict(clownvest=230000,clownshirt=110000,hostdrape=130000,hostunder=90000,devilshirt=100000,hostjacket=110000,devilvest=90000,deviljacket=80000,crowd0=70000,crowd1=70000,crowd2=78000,ribs=60000,clownbtn=30000,jcap=45000,rag=40000,sleeve=50000,toastb=70000,clownupper=50000,devilupperr=50000)
def thin():
    s=bpy.data.scenes.new('_thin'); bpy.context.window.scene=s; tot=0; T=time.time()
    for n,k in DENSE.items():
        m=bpy.data.meshes.get(n)
        if not m: continue
        t=len(m.loops)-2*len(m.polygons)
        if t<k*1.15: continue
        o=bpy.data.objects.new('_t',m); s.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=k/t; d.use_collapse_triangulate=True; bpy.context.view_layer.update()
        q=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); m.user_remap(q); bpy.data.meshes.remove(m); q.name=n; print('сетка',n,t,'→',len(q.polygons),f'{time.time()-T:.1f}s',flush=True); tot+=t-(len(q.loops)-2*len(q.polygons))
    return tot
def tidy(me,tries=5):   # вырожденные и вывернутые треугольники дают чёрные точки на ткани и коже: стягиваем их короткое ребро
    n0=None
    for it in range(tries):
        n=len(me.polygons)
        if n<200 or len(me.loops)!=3*n: return 0
        N=len(me.vertices); v=np.zeros(N*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float); f=np.zeros(3*n,np.int32); me.loops.foreach_get('vertex_index',f); f=f.reshape(-1,3)
        p=v[f]; c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); L=np.linalg.norm(c,axis=1); e=np.stack([np.linalg.norm(p[:,(i+1)%3]-p[:,i],axis=1) for i in range(3)],1); w=np.zeros((N,3))
        for i in range(3): [np.add.at(w[:,q],f[:,i],c[:,q]) for q in range(3)]
        w/=np.linalg.norm(w,axis=1)[:,None]+1e-20; d=(c/(L[:,None]+1e-20)*(w[f].sum(1)/3)).sum(1); h=L/(e.max(1)+1e-12); bad=((h<1.5e-4)|(d<.15))&(e.min(1)<.008)
        if n0 is None: n0=int(bad.sum())
        if not bad.any(): break
        b=np.nonzero(bad)[0]; k=e[b].argmin(1); A=f[b,k]; B=f[b,(k+1)%3]; used=set(); M={}
        for x,y in zip(A.tolist(),B.tolist()):
            if x!=y and x not in used and y not in used: M[y]=x; used|={x,y}
        bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.weld_verts(bm,targetmap={bm.verts[y]:bm.verts[x] for y,x in M.items()}); bm.to_mesh(me); bm.free()
    me.update(); return n0
def tidyall():
    T=time.time(); r=[(m.name,tidy(m)) for m in bpy.data.meshes if m.users and not m.shape_keys and len(m.polygons)>=200]; print('ЧИСТКА сеток',sum(1 for _,k in r if k),'точек',sum(k for _,k in r),f'{time.time()-T:.1f}s',flush=True)
CACHE={}
def moving(o): a=getattr(o,'animation_data',None); return bool(a and (a.action or a.drivers or a.nla_tracks))
def glue(s):
    bpy.context.window.scene=s; dg=bpy.context.evaluated_depsgraph_get(); par={o.parent for o in s.objects if o.parent}; used=set()
    for o in s.objects:
        for c in o.constraints:
            t=getattr(c,'target',None); t and used.add(t)
        for m in o.modifiers:
            for a in ('object','target','mirror_object'):
                t=getattr(m,a,None); t and used.add(t)
    G={}; dead=[]
    for o in s.objects:
        if o.hide_render and o.hide_viewport and not moving(o) and not moving(o.data) and o not in par and o not in used and o.type!='EMPTY': dead.append(o); continue   # спрятанное навсегда
        if o.type not in('MESH','FONT','CURVE') or o in par or o in used or moving(o) or moving(o.data) or o.constraints or o.hide_viewport or o.hide_render or (o.type=='MESH' and o.data.shape_keys) or o.parent_type!='OBJECT' or any(m.type!='BEVEL' for m in o.modifiers): continue
        M=[x.material for x in o.material_slots]
        if not M or any(m is None or KEEP.match(m.name) for m in M): continue
        G.setdefault((o.parent,tuple(M),o.visible_shadow,o.visible_camera,o.visible_glossy,o.visible_diffuse,o.visible_transmission),[]).append(o)
    n=len(dead); tmp=[]
    for (p,M,*f),L in G.items():
        if len(L)<2: continue
        L.sort(key=lambda o:o.name); K=tuple((o.data.name,tuple((round(m.width,5),m.segments) for m in o.modifiers),tuple(round(v,5) for r in o.matrix_parent_inverse@o.matrix_basis for v in r)) for o in L)
        me=CACHE.get(K)
        if me is None:
            b=bmesh.new()
            for o in L:
                t=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); X=o.matrix_parent_inverse@o.matrix_basis; t.transform(X)
                if X.determinant()<0: t.flip_normals()
                b.from_mesh(t); tmp.append(t)
            me=bpy.data.meshes.new('kley'); b.to_mesh(me); b.free(); me.materials.clear(); [me.materials.append(m) for m in M]; CACHE[K]=me
        o=bpy.data.objects.new(L[0].name+' +',me); L[0].users_collection[0].objects.link(o); o.parent=p
        for i,m in enumerate(M): o.material_slots[i].link='OBJECT'; o.material_slots[i].material=m
        o.visible_shadow,o.visible_camera,o.visible_glossy,o.visible_diffuse,o.visible_transmission=f
        dead.extend(L); n+=len(L)-1
    bpy.data.batch_remove(dead+tmp)
    return n
def lighten():
    cur=bpy.context.window.scene; t=thin(); q=bpy.data.scenes['_thin']; bpy.context.window.scene=cur; bpy.data.scenes.remove(q); T=time.time(); r=[(s.name[:2],glue(s),len(s.objects)) for s in sorted(bpy.data.scenes,key=lambda s:s.name) if s.get('id')]; bpy.context.window.scene=cur; print('ОБЛЕГЧИЛ треугольников',t,f'{time.time()-T:.1f}s',r,flush=True)
if __name__=='__main__':
    import sys; bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); lighten(); bpy.data.batch_remove([m for m in bpy.data.meshes if not m.users]); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=True)
