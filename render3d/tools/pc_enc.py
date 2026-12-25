# сжимает поток JPEG в mp4 через монтажный стол Blender: blender -b --factory-startup --python pc_enc.py -- in.mjpg out.mp4 кадров
import bpy,sys,os,struct
def wrap(p):
    # поток JPEG оборачивается в AVI с оглавлением, иначе Blender видит один кадр
    b=open(p,'rb').read(); C=[]; k=b.find(b'\xff\xd8\xff')
    while k>=0: e=b.find(b'\xff\xd9\xff\xd8\xff',k); e=len(b) if e<0 else e+2; C.append((k,e)); k=e if e<len(b) else -1
    F=len(C); W,H=1280,720; ck=lambda t,d: t+struct.pack('<I',len(d))+d; ls=lambda t,d: ck(b'LIST',t+d)
    h=ls(b'hdrl',ck(b'avih',struct.pack('<14I',16667,0,0,0x10,F,0,1,0,W,H,0,0,0,0))+ls(b'strl',ck(b'strh',b'vidsMJPG'+struct.pack('<IHHIIIIIIII4H',0,0,0,0,1,60,0,F,0,0xffffffff,0,0,0,W,H))+ck(b'strf',struct.pack('<IiiHH4sIiiII',40,W,H,1,24,b'MJPG',W*H*3,0,0,0,0))))
    ix=b''; pos=4; o=p+'.avi'; M=sum(8+(e-k)+((e-k)&1) for k,e in C)+4
    with open(o,'wb') as f:
        f.write(b'RIFF'+struct.pack('<I',4+len(h)+8+M+8+16*F)+b'AVI '+h+b'LIST'+struct.pack('<I',M)+b'movi')
        for k,e in C: z=e-k; f.write(b'00dc'+struct.pack('<I',z)+b[k:e]+b'\0'*(z&1)); ix+=b'00dc'+struct.pack('<III',0x10,pos,z); pos+=8+z+(z&1)
        f.write(ck(b'idx1',ix))
    print('КАДРОВ',F); return o
i,o,n=sys.argv[sys.argv.index('--')+1:][:3]; n=int(n); src=i; i=wrap(src); s=bpy.context.scene; r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage=1280,720,100; r.fps=60; r.fps_base=1; s.frame_start=1; s.frame_end=n
s.display_settings.display_device='sRGB'; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.sequencer_colorspace_settings.name='sRGB'
q=s.sequence_editor_create(); c=q.strips; m=c.new_movie('m',i,1,1); print('ДЛИНА',m.frame_final_duration if hasattr(m,'frame_final_duration') else m.duration,n)
try: r.image_settings.media_type='VIDEO'
except Exception as e: print(e)
r.image_settings.file_format='FFMPEG'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='MEDIUM'; f.ffmpeg_preset='REALTIME'; f.gopsize=60; f.audio_codec='NONE'
r.use_sequencer=True; r.use_compositing=False; r.filepath=o; r.use_file_extension=False; bpy.ops.render.render(animation=True,write_still=False); print('ГОТОВО',os.path.getsize(o))
