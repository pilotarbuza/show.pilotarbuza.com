# раскадровка: несколько кадров сцены на одном листе
import sys,os; sys.path.insert(0,'.'); import scenes as X; from anim import *
name=sys.argv[-2]; N=int(sys.argv[-1]); clear(); sh=getattr(X,name)(); bake(sh); setup(228,304,'CPU',5); r=bpy.context.scene.render; r.image_settings.file_format='JPEG'; r.use_persistent_data=True; os.makedirs(f'/tmp/pv/{name}',exist_ok=True); [os.remove(f'/tmp/pv/{name}/'+x) for x in os.listdir(f'/tmp/pv/{name}')]
fs=[round(1+(sh.n-1)*i/(N-1)) for i in range(N)]
for i,f in enumerate(fs): bpy.context.scene.frame_set(f); r.filepath=f'/tmp/pv/{name}/{i:02d}.jpg'; bpy.ops.render.render(write_still=True)
from PIL import Image,ImageDraw
C=6; b=Image.new('RGB',(228*C,304*((N+C-1)//C)))
for i,f in enumerate(fs):
    im=Image.open(f'/tmp/pv/{name}/{i:02d}.jpg').convert('RGB')
    for a,e,k in sh.xr:
        if a<f-1+1<=e: im=im.point(lambda v:255-v)
    ImageDraw.Draw(im).text((4,4),f'{(f-1)/24:.1f}',fill=(255,255,0)); b.paste(im,(228*(i%C),304*(i//C)))
b.save(f'/tmp/pv/{name}.jpg')
