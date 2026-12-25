# Свет и камера: все каналы живут по времени t (кадры)
from kit import *; from booth import *; from pup import *; from arena import Arena,poolm; from wings import Wings
FONT=D+'/oswald.ttf'
class Stage:
    def __init__(s,hall=True,wings=False):   # hall: шатёр с ареной, wings: темнота и кулисы, в сцене могут быть оба
        s.b=Booth(FONT); s.w=Wings() if wings or not hall else None; s.a=Arena() if hall else s.w; s.hall=hall; b=s.b; A=lambda n,*a,**k: light(n,'AREA',*a,**k)
        s.K=dict(key=(A('key',(-2.5,-3.3,2.1),1,(.76,1,.93),.50,aim=(0,0,.35)),105),fill=(A('fill',(2.0,-4.4,.5),1,(.80,.94,1),1.4,aim=(0,0,.3)),9),rim=(A('rim',(2.1,.95,1.0),1,(.50,.90,1),.6,aim=(0,0,.4)),120),rimc=(A('rimc',(-2.1,1.0,1.0),1,(.16,.78,1),.6,aim=(0,0,.4)),135),low=(A('low',(.3,-2.4,-1.0),1,(1,.30,.16),.6,aim=(0,0,.5)),12),cab=(A('cabl',(-1.4,-3.6,-1.0),1,(.06,.5,1),.7,aim=(0,-.8,-2.1)),70),mq=(A('mq',(0,-2.6,3.4),1,(1,.60,.26),2.2,aim=(0,1.0,2.3)),105),flood=(A('flood',(0,-6,3.2),1,(1,.012,.02),2.5,aim=(0,0,.2)),620),white=(A('white',(0,-5,2.4),1,(1,1,1),1.5,aim=(0,0,.4)),900),heat=(A('heat',(0,-.2,1.25),1,(1,.16,.02),1.0,aim=(0,-.1,0)),160))
        s.v={}; s.fx=grade()
        for k in s.K: s.set(k,0); s.K[k][0].visible_camera=False
        for k in ('bulb','neon','lampL','lampR','mir','slot','tent','tb'): s.set(k,0)
        c=bpy.data.cameras.new('cam'); s.c=link(bpy.data.objects.new('cam',c)); c.sensor_fit='VERTICAL'; c.sensor_height=24; c.lens=40; c.clip_start=.02; c.dof.use_dof=True; c.dof.aperture_fstop=1.8; bpy.context.scene.camera=s.c; w=bpy.data.worlds.new('w'); w.use_nodes=True; bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.004,.010,.014,1); bg.inputs[1].default_value=.10; bpy.context.scene.world=w
    def set(s,k,v,f=None):
        s.v[k]=v; b=s.b
        def L(o,e):
            o.data.energy=e
            if f is not None: KI(o.data,'energy',f)
        if k in s.K:
            L(s.K[k][0],v*s.K[k][1])
            if k=='rimc': em(bpy.data.materials['stoik'],v*.42,f)
        elif k=='neon':
            for i in range(10):   # буквы загораются по одной и дрожат, пока не разгорятся: 'ltr' это секунды с включения
                u=s.v.get('ltr',99)-i*s.v.get('lst',.17); x=v*(0 if u<0 else 1 if u>.42 else (.9,.1,.7,.0,.8,.2,1.)[min(6,int(u*16))]); m=bpy.data.materials; em(m['neon%d'%i],x*1.5,f); em(m['pl%d'%i],x*.10,f)
        elif k=='lampL': s.lp(0,v,f)
        elif k=='lampR': s.lp(1,v,f)
        elif k=='tent':   # зал: запечённый тёплый свет, телефоны, прожекторы под куполом, занавес форганга
            if s.w: s.w.set(v,f)
            if not s.hall: return
            em(bpy.data.materials['shapito'],v*1.25,f); em(s.a.ph,1.3*(.4+.6*min(1,v*2)) if v>0 else 0,f); em(s.a.ln,v*5,f); em(s.a.vel,v*.8,f); q=s.a.bmn.node_tree.nodes['sila'].outputs[0]; q.default_value=v*.25; f is not None and KI(q,'default_value',f); q=poolm().node_tree.nodes['sila'].inputs[1]; q.default_value=v*.10; f is not None and KI(q,'default_value',f)
        elif k=='tb':   # гирлянды шапито бегут волной
            for i,m in enumerate(s.a.bm): em(m,v*4.2*(1 if f is None or ((f//9)+i)%3 else .45),f)
        elif k=='mir': em(bpy.data.materials['mirg'],v*.55,f)
        elif k=='slot': em(bpy.data.materials['slotm'],v*6,f)
        elif k=='bulb':
            for i,m in enumerate(b.bm):
                x=v if f is None else v*(1 if ((f//3)+i)%3 else .30)*(1 if s.v.get('wipe',9)>i else 0); em(m,x*1.35,f)
    def lp(s,i,v,f):
        o=s.b.lamps[i]; o.data.energy=v*20
        if f is not None: KI(o.data,'energy',f)
        n='lampm%d'%i
        if n not in bpy.data.materials:
            m=s.b.lampm.copy(); m.name=n; [setattr(c.material_slots[0],'material',m) for c in s.b.lpos[i].children if c.name.startswith('lb')]
        em(bpy.data.materials[n],v*16,f)
    def full(s,v=1): 
        for k,x in dict(key=1,fill=1,rim=1,rimc=1,low=.35,cab=1,mq=1,bulb=1,neon=1,lampL=1,lampR=1,mir=1,tent=.6,tb=.8).items(): s.set(k,x*v)
    def cam(s,loc,aim,lens=None,f=None,focus=None,roll=0):
        o=s.c; o.location=loc; o.rotation_euler=((Vector(aim)-Vector(loc)).to_track_quat('-Z','Y')@Euler((0,0,roll)).to_quaternion()).to_euler(); o.data.dof.focus_distance=focus or max(.6*(Vector(aim)-Vector(loc)).length,(Vector(aim)-Vector(loc)).length-.25)
        if lens: o.data.lens=lens
        if f is not None: KI(o,'location',f); KI(o,'rotation_euler',f); KI(o.data,'lens',f); KI(o.data.dof,'focus_distance',f)
def grade():   # свечение ламп и рентген-вспышки прямо в окне Blender: ('neg','green') 0 или 1
    sc=bpy.context.scene; g=bpy.data.node_groups.new('Рентген и свечение','CompositorNodeTree'); sc.compositing_node_group=g; g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N=g.nodes.new; l=g.links.new
    rl=N('CompositorNodeRLayers'); rl.scene=sc; gl=N('CompositorNodeGlare'); gl.inputs['Type'].default_value='Bloom'; gl.inputs['Quality'].default_value='Medium'; [gl.inputs[k].__setattr__('default_value',v) for k,v in dict(Threshold=1.1,Smoothness=.4,Strength=.42,Size=.55,Saturation=1.05).items()]; l(rl.outputs[0],gl.inputs['Image'])
    bw=N('CompositorNodeRGBToBW'); l(rl.outputs[0],bw.inputs[0]); out=gl.outputs[0]; r={}
    for k,E in (('neg',[(0,(1.5,1.6,1.65)),(.05,(1.0,1.08,1.12)),(.22,(.16,.19,.21)),(.8,(.0,.004,.006))]),('green',[(0,(.0,.010,.006)),(.04,(.012,.13,.060)),(.25,(.10,.95,.46)),(.9,(.75,1.6,1.05))])):
        c=N('ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=E[0][0]; e[0].color=(*E[0][1],1); e[1].position=E[-1][0]; e[1].color=(*E[-1][1],1)
        for p,v in E[1:-1]: e.new(p).color=(*v,1)
        l(bw.outputs[0],c.inputs[0]); m=N('ShaderNodeMix'); m.data_type='RGBA'; m.name=k; m.inputs[0].default_value=0; l(out,m.inputs[6]); l(c.outputs[0],m.inputs[7]); out=m.outputs[2]; r[k]=m.inputs[0]
    ic=N('CompositorNodeImageCoordinates'); l(rl.outputs[0],ic.inputs[0]); sx=N('ShaderNodeSeparateXYZ'); l(ic.outputs['Pixel'] if 'Pixel' in ic.outputs else ic.outputs[0],sx.inputs[0]); M=lambda op,a,b=0.,c=0.: (lambda n:(n.__setattr__('operation',op),[l(v,n.inputs[i]) if hasattr(v,'links') else n.inputs[i].__setattr__('default_value',v) for i,v in enumerate((a,b,c)) if i<len(n.inputs)],n.outputs[0])[2])(N('ShaderNodeMath'))
    li=M('MULTIPLY_ADD',M('SINE',M('MULTIPLY',sx.outputs[1],1.05)),.34,.80)
    for k in ('neg','green'):   # полосы живут внутри своей ветки
        m=next(n for n in g.nodes if n.name==k); src=m.inputs[7].links[0].from_socket; mu=N('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; cb=N('CompositorNodeCombineColor'); [l(li,cb.inputs[i]) for i in range(3)]; l(src,mu.inputs[6]); l(cb.outputs[0],mu.inputs[7]); l(mu.outputs[2],m.inputs[7])
    o=N('NodeGroupOutput'); l(out,o.inputs[0]); return r
def setup(W=900,H=1200,engine='EEVEE',spp=32):
    s=bpy.context.scene; s.render.resolution_x=W; s.render.resolution_y=H; s.render.fps=60; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.15
    s.render.compositor_device='CPU' if engine=='CPU' else 'GPU'
    if engine=='EEVEE':
        s.render.engine='BLENDER_EEVEE'; e=s.eevee; e.taa_render_samples=spp; e.use_raytracing=True; e.ray_tracing_options.resolution_scale='2'; e.use_shadows=True
    else:
        s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.max_bounces=5; c.transparent_max_bounces=48; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False
        if engine=='OPTIX':
            p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c.device='GPU'; c.denoiser='OPTIX'; s.render.use_persistent_data=True
