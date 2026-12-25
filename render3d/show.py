# Все сцены в одном файле Blender: blender -b --factory-startup --python show.py -- out.blend [сцены…]
import sys,os,time,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kit; kit.SHARE={}
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; import bpy
def clear(): # вместо очистки файла: новая сцена
    s=bpy.data.scenes.new('…'); bpy.context.window.scene=s
kit.clear=clear; import scenes as X; X.clear=clear; from anim import *
import pup
FIN=bool(os.environ.get('FINAL'))   # FINAL=1: файл для чистового рендера Cycles, без послаблений для окна
TITLE=dict(pro='Пролог, зал смотрит на тебя',in1='Он просыпается',in2='Живой человек',in3='Лицо раскрывается, скелет в кресле',in4='Ха-ха-ха',in5='Четыре номера',in6='Третий ряд',in7='Начинаем шоу',cannon='Пушка',guil1='Гильотина, голова на плахе',guil2='Гильотина, голова отдельно',cof1='Гроб до Японии',cof2='Рентген багажа',cof3='Гроб улетает по полу',toa1='С вышки в тостер',toa2='Тостер, готово',fin1='Финал, до самого конца',fin2='Финал, забирай подарок',fin3='Финал, билет',bis='Поклон, все пятеро',idc='Афиша, клоун ждёт',idd='Афиша, чёрт ждёт',idh='Афиша, ведущий ждёт',w1='Победа, чистая работа',w2='Победа, третий ряд расстроен',w3='Победа, живи',l1='Проигрыш, место освободили',l2='Проигрыш, было больно',l3='Проигрыш, хохот')
ORDER=list(TITLE); todo=A[1:] or ORDER; bpy.ops.wm.read_factory_settings(use_empty=True); old=bpy.context.scene
def mirror(o): # что скрыто на рендере, скрыто и в окне
    o.hide_viewport=o.hide_render; ad=o.animation_data
    if not ad or not ad.action: return
    for l in ad.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                f=cb.fcurves.find('hide_render')
                if f:
                    g=cb.fcurves.find('hide_viewport') or cb.fcurves.new('hide_viewport'); n=len(f.keyframe_points); a=np.zeros(n*2,np.float32); f.keyframe_points.foreach_get('co',a); g.keyframe_points.clear(); g.keyframe_points.add(n); g.keyframe_points.foreach_set('co',a); [setattr(k,'interpolation','CONSTANT') for k in g.keyframe_points]; g.update()
for id in todo:
    t=time.time(); have=set(bpy.data.objects)|set(bpy.data.materials)|set(bpy.data.worlds); sh=getattr(X,id)(); bake(sh); s=bpy.context.scene; i=ORDER.index(id)+1; s.name=f'{i:02d} {TITLE[id]}'
    if FIN: setup(1920,1080,'CPU',24); s.frame_set(1); s['id']=id
    else:
        setup(1280,720,'EEVEE',16); e=s.eevee; e.use_raytracing=False; e.taa_samples=4; s.frame_set(1); s.sync_mode='AUDIO_SYNC'; s['id']=id; e.shadow_resolution_scale=.35; e.shadow_ray_count=1; e.shadow_step_count=2   # лёгкие тени: иначе память видеокарты кончается и показ тормозит
        for o in s.objects:
            mirror(o)
            if o.type=='CURVES': o.visible_shadow=False
            if o.type=='LIGHT' and not re.match(r'(key|cabl|sp|bk)' if id in X.HALL else r'(key|rim|cabl|sp|bk)',o.name): o.data.use_shadow=False
        for m in set(bpy.data.materials)-have:   # прозрачные материалы (рентген) в окне рисуются послойно
            if m.node_tree and any(n.type=='BSDF_TRANSPARENT' for n in m.node_tree.nodes): m.surface_render_method='BLENDED'; m.use_transparency_overlap=True
        for m in set(bpy.data.materials)-have:   # парик и дреды в окне без самозатенения горят, поэтому темнее и без блеска
            h=m.node_tree and m.node_tree.nodes.get('hsv_show'); k=m.name.split('.')[0]
            if h and k in ('furm','dread'): b=m.node_tree.nodes['Principled BSDF']; h.inputs['Hue'].default_value=.5; h.inputs['Saturation'].default_value=1.06 if k=='furm' else 1.03; h.inputs['Value'].default_value=.60 if k=='furm' else .48; b.inputs['Roughness'].default_value=1 if k=='furm' else .55; b.inputs['Specular IOR Level'].default_value=0 if k=='furm' else .3; b.inputs['Coat Weight'].default_value=0; k=='furm' and (m.node_tree.links.new(h.outputs[0],b.inputs['Emission Color']),b.inputs['Emission Strength'].__setattr__('default_value',.08))
            if k=='face_robo':   # золото в окне без отражений выглядит чёрным, поэтому часть металла заменена цветом
                nt=m.node_tree; b=nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value=.68; b.inputs['Coat Weight'].default_value=.25; g=nt.nodes.new('ShaderNodeHueSaturation'); g.inputs['Value'].default_value=1.5; g.inputs['Saturation'].default_value=1.25; l=b.inputs['Base Color'].links[0]; q=l.from_socket; nt.links.remove(l); nt.links.new(q,g.inputs['Color']); nt.links.new(g.outputs[0],b.inputs['Base Color'])
    for c in (bpy.data.objects,bpy.data.materials,bpy.data.worlds):
        for d in list(c):
            if d not in have: d.name=f'{i:02d} {d.name}'
    wav=D+f'/sound/{id}.wav'
    if os.path.exists(wav) and not FIN: q=s.sequence_editor_create(); q.strips.new_sound('Звук',wav,1,1)
    print('СЦЕНА',s.name,sh.n,f'{time.time()-t:.1f}s',len(bpy.data.meshes),flush=True)
bpy.data.scenes.remove(old); bpy.context.window.scene=next(s for s in bpy.data.scenes if s['id']==todo[0]); bpy.ops.outliner.orphans_purge(do_recursive=True) if 0 else None
import light
if FIN: light.thin=lambda: bpy.data.scenes.new('_thin') and 0
light.lighten(); light.tidyall()
if 'bis' in todo and not FIN:   # поклон впятером: куклы склеены, ткань и волосы реже, конфетти на узлах
    import lite; s=next(s for s in bpy.data.scenes if s['id']=='bis'); bpy.context.window.scene=s; q=s.name[:3]; lite.flakes(s,8*X.WB,(0,-.6,-.6),5.4); print('ПОКЛОН предметов',lite.weld(s,[bpy.data.objects[q+k] for k in ('de0','ho1','cl2','ro4','lu3')],600),flush=True); bpy.context.window.scene=next(s for s in bpy.data.scenes if s['id']==todo[0])
bpy.data.batch_remove([m for m in bpy.data.meshes if not m.users])
x=bpy.data.texts.new('panel.py'); x.from_string(open(D+'/panel.py',encoding='utf8').read()); x.use_module=False
[f.pack() for f in bpy.data.fonts if f.filepath!='<builtin>' and not f.packed_file]; [im.pack() for im in bpy.data.images if im.filepath and not im.packed_file]; [x.pack() for x in bpy.data.sounds if not x.packed_file]
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('ФАЙЛ',os.path.getsize(A[0])//2**20,'МБ')
