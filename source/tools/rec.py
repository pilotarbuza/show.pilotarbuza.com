# запись показа из окна Blender: кадры сцен рисуются как в окне и пишутся потоком JPEG в out/rec/NN.mjpg
# запуск внутри Blender: exec(...); rec_start([номера сцен с 1]); состояние в driver_namespace['REC']
import bpy,gpu,imbuf,os,time,threading,queue,subprocess
import numpy as np
RW,RH=1280,720
RD=os.path.join(os.path.dirname(bpy.data.filepath),'out','rec')
def rec_enc(n,frames):
    # вторая, невидимая копия Blender жмёт поток в mp4 с низким приоритетом
    p=os.path.join(RD,'pc_enc.py')
    return subprocess.Popen([bpy.app.binary_path,'-b','--factory-startup','--python',p,'--',os.path.join(RD,n+'.mjpg'),os.path.join(RD,n+'.mp4'),str(frames)],creationflags=0x08000000|0x4000,stdout=open(os.path.join(RD,n+'.log'),'w'),stderr=subprocess.STDOUT)
def rec_start(ids,maxf=None,enc=True):
    os.makedirs(RD,exist_ok=True); D=bpy.app.driver_namespace; ns=D['show_ns']; w=bpy.context.window_manager.windows[0]
    if w.screen.is_animation_playing: raise RuntimeError('идёт просмотр')
    a=max((x for x in w.screen.areas if x.type=='VIEW_3D'),key=lambda x:x.width); v=a.spaces.active; rg=next(r for r in a.regions if r.type=='WINDOW')
    off=gpu.types.GPUOffScreen(RW,RH); Q=queue.Queue(12); R=D['REC']={'todo':list(ids),'done':[],'now':None,'f':0,'n':0,'err':None,'stop':False,'t0':time.time(),'enc':[],'mp4':[],'bad':[],'fin':False}
    def work():
        fo=None; ib=imbuf.new((RW,RH)); ib.file_type='JPEG'; ib.quality=90
        while True:
            it=Q.get()
            if it is None: break
            k,x=it
            try:
                if k=='open': fo=open(os.path.join(RD,x+'.mjpg'),'wb')
                elif k=='close':
                    fo.close(); fo=None; R['done'].append(x[0])
                    if enc: R['enc'].append((x[0],x[1]))
                else:
                    with ib.with_buffer(write=True) as b: np.asarray(b)[:]=x[:,:,:np.asarray(b).shape[2]]
                    p=os.path.join(RD,'_k.jpg'); imbuf.write(ib,filepath=p); fo.write(open(p,'rb').read())
            except Exception as e: R['err']=repr(e); R['stop']=True
    th=threading.Thread(target=work,daemon=True); th.start(); cur={}; P=[]
    def encoders():
        for it in list(P):
            if it[0].poll() is None: continue
            P.remove(it); n,c=it[1:]; f=os.path.join(RD,n); ok='ДЛИНА %d %d'%(c,c) in open(f+'.log',encoding='utf-8',errors='replace').read() and os.path.exists(f+'.mp4') and os.path.getsize(f+'.mp4')>20000
            R['mp4' if ok else 'bad'].append(n)
            if ok: [os.remove(f+x) for x in ('.mjpg','.mjpg.avi') if os.path.exists(f+x)]
        while R['enc'] and len(P)<2: n,c=R['enc'].pop(0); P.append((rec_enc(n,c),n,c))
        return bool(P or R['enc'])
    def fin():
        off.free(); Q.put(None)
        try: ns['goto'](bpy.data.scenes[0].name,False)
        except Exception as e: R['err']=repr(e)
    def tick():
        try:
            encoders()
            if R['stop'] and 'ended' not in cur: cur['ended']=1; fin()
            if 'ended' in cur:
                if th.is_alive() or encoders(): return .5
                R['fin']=True; return None
            if not cur.get('s'):
                if not R['todo']: cur['ended']=1; fin(); return .5
                i=R['todo'].pop(0); s=bpy.data.scenes[i-1]; ns['goto'](s.name,False); cur.update(s=s,i='%02d'%i,f=1,taa=s.eevee.taa_samples,wait=4); s.eevee.taa_samples=2; R['now']=cur['i']; R['n']=min(maxf or 10**9,s.frame_end); Q.put(('open',cur['i'])); return .3
            if cur['wait']: cur['wait']-=1; a.tag_redraw(); return .15
            s=cur['s']; t=time.time()
            while time.time()-t<.35 and cur['f']<=R['n']:
                if Q.full(): break
                s.frame_set(cur['f']); vl=w.view_layer; dg=vl.depsgraph; c=s.camera.evaluated_get(dg)
                off.draw_view3d(s,vl,v,rg,c.matrix_world.inverted(),s.camera.calc_matrix_camera(dg,x=RW,y=RH),do_color_management=True,draw_background=True)
                with off.bind(): b=gpu.state.active_framebuffer_get().read_color(0,0,RW,RH,4,0,'UBYTE')
                b.dimensions=RW*RH*4; Q.put(('px',np.array(b,dtype=np.uint8).reshape(RH,RW,4))); R['f']=cur['f']; cur['f']+=1
            if cur['f']>R['n']: s.eevee.taa_samples=cur['taa']; Q.put(('close',(cur['i'],R['n']))) ; cur['s']=None
            return .01
        except Exception as e:
            import traceback; R['err']=traceback.format_exc()[-600:]; R['stop']=True
            if 'ended' in cur: return None
            return .2
    bpy.app.timers.register(tick,first_interval=.1); return R
