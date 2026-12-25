# Сцена с пятью куклами сразу: неподвижные друг относительно друга детали склеены в одну сетку, волос меньше. Только для окна Blender, рендер берёт целых кукол из scenes.py
import bpy, numpy as np
from collections import defaultdict
XF=('location','rotation_euler','rotation_quaternion','scale','delta_location','delta_rotation_euler')
def bags(o):
    ad=o.animation_data
    return [cb for l in ad.action.layers for st in l.strips for cb in st.channelbags if cb.slot==ad.action_slot] if ad and ad.action else []
def vals(f):
    a=np.zeros(len(f.keyframe_points)*2,np.float32); f.keyframe_points.foreach_get('co',a); return a.reshape(-1,2)
def still(o):   # кривые, в которых ничего не меняется, убираем
    mv=False
    for cb in bags(o):
        for f in list(cb.fcurves):
            if f.data_path in XF:
                v=vals(f)[:,1]
                if np.ptp(v)<1e-5: getattr(o,f.data_path)[f.array_index]=float(v[0]); cb.fcurves.remove(f)
                else: mv=True
    return mv or bool(o.constraints) or bool(o.animation_data and o.animation_data.drivers)
def vis(o): return tuple((f.data_path,vals(f).round(3).tobytes()) for cb in bags(o) for f in cb.fcurves if f.data_path in('hide_viewport','hide_render'))
def flakes(s,t0,c,sp,fps=60):   # конфетти: вместо сотни предметов с ключами одна сетка, полёт считают узлы
    O=sorted([o for o in s.objects if o.name.split(' ')[-1].split('.')[0]=='cf'],key=lambda o:o.name); n=len(O)
    if not n: return
    rg=np.random.default_rng(8); q=np.array([(-.03,-.02,0),(.03,-.02,0),(.03,.02,0),(-.03,.02,0)]); V=[];A=[];B=[]
    for i in range(n): d=rg.normal(0,1,3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.2+.3; d[1]*=.6; d=d*sp*(.35+.9*rg.random()); w=rg.normal(0,5,3); V+=list(q); A+=[d]*4; B+=[w]*4
    m=bpy.data.meshes.new('confetti'); m.from_pydata([tuple(x) for x in V],[],[tuple(range(4*i,4*i+4)) for i in range(n)])
    for nm,a in (('d',A),('w',B)): m.attributes.new(nm,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(a,np.float32).ravel())
    ms=[]; [ms.append(o.data.materials[0]) for o in O if o.data.materials[0] not in ms]; [m.materials.append(x) for x in ms]; m.polygons.foreach_set('material_index',[ms.index(o.data.materials[0]) for o in O])
    ob=bpy.data.objects.new(O[0].name.replace('cf','confetti'),m); s.collection.objects.link(ob); g=bpy.data.node_groups.new('confetti','GeometryNodeTree'); N=g.nodes; L=g.links.new
    g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput'); st=N.new('GeometryNodeInputSceneTime')
    def M(op,a,b=None):
        x=N.new('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,b)):
            if v is not None: L(v,x.inputs[i]) if hasattr(v,'node') else setattr(x.inputs[i],'default_value',v)
        return x.outputs[0]
    def VM(op,a,b):
        x=N.new('ShaderNodeVectorMath'); x.operation=op; L(a,x.inputs[0])
        if op=='SCALE': L(b,x.inputs['Scale'])
        else: L(b,x.inputs[1])
        return x.outputs[0]
    def at(nm): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type='FLOAT_VECTOR'; x.inputs['Name'].default_value=nm; return next(o for o in x.outputs if o.name=='Attribute' and o.enabled)
    u=M('SUBTRACT',M('DIVIDE',M('SUBTRACT',st.outputs['Frame'],1.),float(fps)),float(t0)); k=M('MAXIMUM',u,0.); dr=M('DIVIDE',M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',k,-2.2))),2.2)
    ro=N.new('ShaderNodeVectorRotate'); ro.rotation_type='EULER_XYZ'; L(N.new('GeometryNodeInputPosition').outputs[0],ro.inputs['Vector']); L(VM('SCALE',at('w'),k),ro.inputs['Rotation'])
    cb=N.new('ShaderNodeCombineXYZ'); cb.inputs[0].default_value,cb.inputs[1].default_value=c[0],c[1]; L(M('SUBTRACT',float(c[2]),M('MULTIPLY',M('MULTIPLY',k,k),.55)),cb.inputs[2])
    sp_=N.new('GeometryNodeSetPosition'); L(gi.outputs[0],sp_.inputs[0]); L(VM('ADD',VM('ADD',ro.outputs[0],VM('SCALE',at('d'),dr)),cb.outputs[0]),sp_.inputs['Position']); L(sp_.outputs[0],go.inputs[0]); ob.modifiers.new('confetti','NODES').node_group=g
    f0=int(round(t0*fps))+1
    for a in ('hide_viewport','hide_render'):
        for f,v in ((1,True),(f0,False)): setattr(ob,a,v); ob.keyframe_insert(a,frame=f)
    for cb_ in bags(ob):
        for f in cb_.fcurves:
            for q_ in f.keyframe_points: q_.interpolation='CONSTANT'
    bpy.data.batch_remove(O); return ob
def weld(s,roots,frame,hair=.45,cloth=.35,keep=lambda o:False):
    w=bpy.context.window; w.scene=s; s.frame_set(frame); vl=w.view_layer; dg=bpy.context.evaluated_depsgraph_get(); n0=len(s.objects); mv={}
    allo=[o for r in roots for o in [r]+list(r.children_recursive)]
    for o in allo: mv[o]=still(o)
    tub=[o for o in allo if o.type=='CURVE' and o.data.bevel_depth+o.data.extrude>0]
    if tub:   # очки и шнуры из трубок превращаем в сетку
        for o in tub:
            m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); n=bpy.data.objects.new(o.name+'_',m); s.collection.objects.link(n); n.parent=o.parent; n.matrix_parent_inverse=o.matrix_parent_inverse.copy(); n.location=o.location; n.rotation_mode=o.rotation_mode; n.rotation_euler=o.rotation_euler; n.rotation_quaternion=o.rotation_quaternion; n.scale=o.scale; n.visible_shadow=o.visible_shadow
            for i,x in enumerate(o.data.materials): i<len(m.materials) or m.materials.append(x)
            if o.animation_data and o.animation_data.action: n.animation_data_create(); n.animation_data.action=o.animation_data.action.copy(); n.animation_data.action_slot=n.animation_data.action.slots[0]
            for c in list(o.children): MW=c.matrix_world.copy(); c.parent=n
            allo.append(n); mv[n]=mv.pop(o); allo.remove(o)
        bpy.data.batch_remove(tub); dg.update(); s.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get()
    dec={}   # ткань тяжелее 30 тысяч граней: в общем плане лишняя точность не видна
    for o in allo:
        if o.type=='MESH' and len(o.data.polygons)>30000 and not o.data.name.split('.')[0].endswith(('up','jaw','face')) and not o.name.split('.')[0].endswith(('up','jaw','face')) and not o.modifiers:
            if o.data not in dec: q=o.modifiers.new('d','DECIMATE'); q.ratio=cloth; dg.update(); dec[o.data]=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); __import__('light').tidy(dec[o.data])
            o.data=dec[o.data]
    g=defaultdict(list)
    for o in allo:
        if o.type!='MESH' or keep(o): continue
        p=o
        while p.parent and not mv.get(p,True): p=p.parent
        g[(p,vis(o),o.visible_shadow)].append(o)
    for (p,_,_),L in g.items():
        if len(L)<2: continue
        for o in L:
            if o.modifiers:
                m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=m
        a=p if p in L else max(L,key=lambda o:len(o.data.vertices)); a.data=a.data.copy(); a.data.name='w_'+a.name
        ch=[c for o in L if o is not a for c in o.children]; MW={c:c.matrix_world.copy() for c in ch}
        for c in ch: c.parent=a; c.matrix_parent_inverse=a.matrix_world.inverted()@MW[c]@c.matrix_basis.inverted()
        with bpy.context.temp_override(window=w,scene=s,view_layer=vl,object=a,active_object=a,selected_objects=L,selected_editable_objects=L): bpy.ops.object.join()
    done={}
    for o in list(s.objects):
        if o.type=='CURVES' and hair<1:
            c=o.data
            if c not in done: d=c.copy(); n=len(d.curves); k=np.random.default_rng(3).permutation(n)[:int(n*(1-hair))]; n>2000 and d.remove_curves(indices=[int(i) for i in np.sort(k)]); done[c]=d
            o.data=done[c]
    for o in [o for o in s.objects if o.type=='EMPTY' and not o.children and not (o.animation_data and o.animation_data.drivers)]: o.name.split(' ')[-1][:2]!='bg' and bpy.data.objects.remove(o)
    s.frame_set(1); return n0,len(s.objects)
