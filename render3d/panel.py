# Панель МОРГЕНЛЭНД в окне Blender (клавиша N): список сцен и показ подряд
import bpy
ST=bpy.app.driver_namespace.setdefault('show',{'go':False})
def shows(): return sorted((s for s in bpy.data.scenes if s.get('id')),key=lambda s:s.name)
def win(): return next((w for w in bpy.context.window_manager.windows if any(a.type=='VIEW_3D' for a in w.screen.areas)),bpy.context.window_manager.windows[0])
def play(on):
    w=win(); a=next(a for a in w.screen.areas if a.type=='VIEW_3D'); r=next(r for r in a.regions if r.type=='WINDOW')
    if bool(w.screen.is_animation_playing)!=on:
        with bpy.context.temp_override(window=w,screen=w.screen,area=a,region=r): bpy.ops.screen.animation_play()
def view(w):
    for a in w.screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active; v.region_3d.view_perspective='CAMERA'; v.shading.type='RENDERED'; v.shading.use_compositor='ALWAYS'; v.overlay.show_overlays=False; v.show_gizmo=False
            r=next(r for r in a.regions if r.type=='WINDOW')
            with bpy.context.temp_override(window=w,screen=w.screen,area=a,region=r): bpy.ops.view3d.view_center_camera()
def free(s): # отдаёт память видеокарты: слой сцены пересоздаётся, вместе со старым уходит её копия всех сеток
    old=list(s.view_layers); n=old[0].name; k=s.view_layers.new('_')
    for l in old: s.view_layers.remove(l)
    k.name=n
def goto(name,run=True):
    play(False); w=win(); s=bpy.data.scenes[name]; o=w.scene; w.scene=s; s.render.use_border=True; s.frame_set(1); view(w)
    if o!=s and o.get('id'): free(o)
    if run: play(True)
def nxt(name):
    L=[s.name for s in shows()]; i=L.index(name)+1
    def f(): goto(L[i]) if i<len(L) else play(False)
    return f
def tick(sc,*_):
    # кадры могут пропускаться, поэтому конец сцены ловится и по прыжку назад
    f=sc.frame_current; n,k=ST.get('last',('',0)); ST['last']=(sc.name,f)
    if not ST['go'] or not sc.get('id') or ST.get('lock') or not win().screen.is_animation_playing: return
    if f>=sc.frame_end-2 or (n==sc.name and f<k-20):
        ST['lock']=True; h=nxt(sc.name)
        def go():
            try: h()
            finally: ST['lock']=False
        bpy.app.timers.register(go,first_interval=.01)
class SHOW_OT_go(bpy.types.Operator):
    bl_idname='show.go'; bl_label='Показать сцену'; name: bpy.props.StringProperty(); seq: bpy.props.BoolProperty()
    def execute(self,c):
        ST['go']=self.seq; ST['lock']=False; n=self.name or shows()[0].name; bpy.app.timers.register(lambda: goto(n),first_interval=.01); return {'FINISHED'}
class SHOW_OT_stop(bpy.types.Operator):
    bl_idname='show.stop'; bl_label='Стоп'
    def execute(self,c): ST['go']=False; play(False); return {'FINISHED'}
class SHOW_PT(bpy.types.Panel):
    bl_label='МОРГЕНЛЭНД'; bl_idname='SHOW_PT_list'; bl_space_type='VIEW_3D'; bl_region_type='UI'; bl_category='МОРГЕНЛЭНД'
    def draw(self,c):
        l=self.layout; o=l.operator('show.go',text='Всё шоу подряд',icon='PLAY'); o.name=''; o.seq=True; l.operator('show.stop',icon='PAUSE'); k=l.column(align=True)
        for s in shows(): o=k.operator('show.go',text=s.name,depress=s==c.scene); o.name=s.name; o.seq=False
def register():
    for q in (SHOW_OT_go,SHOW_OT_stop,SHOW_PT):
        old=getattr(bpy.types,q.bl_idname if q is SHOW_PT else 'SHOW_OT_'+q.bl_idname.split('.')[1],None)
        if old:
            try: bpy.utils.unregister_class(old)
            except Exception: pass
        bpy.utils.register_class(q)
    h=bpy.app.handlers.frame_change_post; [h.remove(f) for f in list(h) if f.__name__=='tick']; h.append(tick)
if __name__=='__main__': register()
