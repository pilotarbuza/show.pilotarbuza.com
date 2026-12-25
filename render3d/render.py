# blender -b --python render.py -- сцена1 сцена2 ...
import sys,os,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import scenes as X; from anim import *
W,H,SPP=810,1080,28; os.makedirs(D+'/out',exist_ok=True)
for n in sys.argv[sys.argv.index('--')+1:]:
    if n.startswith('wait:'):
        while not os.path.exists(D+'/out/'+n[5:]+'.json'): time.sleep(2)
        continue
    t=time.time(); sh=getattr(X,n)(); bake(sh); __import__("light").tidyall(); setup(W,H,'OPTIX',SPP); s=bpy.context.scene; r=s.render; r.image_settings.media_type='VIDEO'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'; r.ffmpeg.ffmpeg_preset='GOOD'; r.ffmpeg.gopsize=12; r.ffmpeg.audio_codec='NONE'; r.filepath=D+f'/out/{n}.mp4'; r.use_file_extension=False
    bpy.app.handlers.render_post.clear(); bpy.app.handlers.render_post.append(lambda sc,*a: open(D+'/out/now.txt','w').write(f'{n} {sc.frame_current}/{sh.n} {time.time()-t:.0f}s'))
    bpy.ops.render.render(animation=True); json.dump(dict(n=sh.n,dur=sh.n/FPS,cue=sorted(sh.cue),xr=sh.xr),open(D+f'/out/{n}.json','w')); open(D+'/out/done.txt','a').write(f'{n} {sh.n} {time.time()-t:.0f}s\n')
