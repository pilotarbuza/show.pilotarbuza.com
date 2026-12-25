# Чистовой рендер одной сцены: blender -b film.blend --python film_job.py -- 06 папка [кадры в куске]
# Куски по 120 кадров: если рендер прервётся, готовые куски не пересчитываются
import bpy,sys,os,time
A=sys.argv[sys.argv.index('--')+1:]; no,O=A[0],A[1]; K=int(A[2]) if len(A)>2 else 120
s=next(x for x in bpy.data.scenes if x.name.startswith(no)); r=s.render; bpy.context.window.scene=s
r.engine='BLENDER_EEVEE'; e=s.eevee; e.taa_render_samples=32; e.use_raytracing=True; e.ray_tracing_options.resolution_scale='2'; e.shadow_resolution_scale=1; e.shadow_ray_count=2; e.shadow_step_count=6
r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; r.fps=60; r.fps_base=1; r.compositor_device='GPU'; r.use_persistent_data=True; r.use_sequencer=False; r.use_file_extension=False
r.image_settings.media_type='VIDEO'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='PERC_LOSSLESS'; f.ffmpeg_preset='REALTIME'; f.gopsize=30; f.audio_codec='NONE'
n0,n1=s.frame_start,s.frame_end; t0=time.time(); d=[0]
def tick(sc,*a): d[0]+=1; open(O+'/now.txt','w').write(f'{no} {sc.frame_current}/{n1} {(time.time()-t0)/d[0]:.2f} c/кадр {time.time():.0f}')
bpy.app.handlers.render_post.append(tick)
for a in range(n0,n1+1,K):
    b=min(n1,a+K-1); q=f'{O}/{no}_{a:04d}_{b:04d}.mp4'
    if os.path.exists(q): continue
    s.frame_start,s.frame_end=a,b; r.filepath=O+f'/_{no}.mp4'; bpy.ops.render.render(animation=True,scene=s.name); os.replace(O+f'/_{no}.mp4',q); print('КУСОК',q,flush=True)
open(O+f'/{no}.ok','w').write(f'{n1-n0+1} {time.time()-t0:.0f}')
