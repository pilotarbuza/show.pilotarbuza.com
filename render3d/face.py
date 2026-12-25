import sys; sys.path.insert(0,'.'); from stage import *
_,k,out,x,W,H,sp=sys.argv; E=__import__('os').environ.get; clear(); setup(int(W),int(H),'CPU',int(sp)); S=Stage(); p=Pup(k,E('BODY')); S.full(); x=float(x)
if E('GL'): p.glasses()
p.arm(0,(-.60,-.62,-.05),'open',(-.15,.1,.2)); p.setjaw(float(E('JAW','.35'))); p.head.rotation_euler=(.03,.05,x*.3); S.cam((x,-float(E('DIST','4.6')),.45),(0,0,float(E('AZ','.36'))),float(E('LENS','40')))
r=bpy.context.scene.render; r.image_settings.file_format='JPEG'; r.filepath=out; bpy.ops.render.render(write_still=True)
