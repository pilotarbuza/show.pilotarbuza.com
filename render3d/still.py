# кадры сцены: python3 still.py сцена W H spp out.jpg сек1 сек2 ... (секунды ролика, с лагами)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import scenes as X; from anim import *
n,W,H,spp,out=sys.argv[-1-len(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])+1:][:5] if 0 else sys.argv[1:6]; T=[float(t) for t in sys.argv[6:]]; sh=getattr(X,n)(); s=bpy.context.scene; s.frame_start=1; s.frame_end=sh.n
setup(int(W),int(H),os.environ.get('ENG','CPU'),int(spp)); r=s.render; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; r.use_persistent_data=True; print('N',sh.n,round(sh.n/FPS,2))
for t in T:
    f=min(sh.n,round(t*FPS)+1); REC.clear(); frame(sh,f); REC.clear(); s.frame_current=f; bpy.context.view_layer.update(); r.filepath=out if len(T)==1 else out.replace('.jpg',f'_{t:05.2f}.jpg'); bpy.ops.render.render(write_still=True)
