# Лёгкие копии роликов для страницы по ссылке: два прохода под заданный поток, файл не больше 31 МиБ. python3 tools/web.py [Мбит/с] группы...
import sys, subprocess, os; from groups import *
A=sys.argv[1:]; W=6.0
if A and A[0].replace('.','').isdigit(): W=float(A.pop(0))
I=D+'/../dist/film/'; O=D+'/../dist_web/film/'; os.makedirs(O,exist_ok=True); ff=['ffmpeg','-v','error','-y']
for g in A or list(G):
    n=sum(C[i]['n'] for i in G[g]); t=n/60; a=0 if g in LOOP else 160; b=min(W*1000,31*1024*1024*8/1000/t*.985-a); P=f'/tmp/wrk/p_{g}'
    v=['-c:v','libx264','-preset','slow','-b:v',f'{b:.0f}k','-maxrate',f'{b*2.2:.0f}k','-bufsize',f'{b*3:.0f}k','-profile:v','high','-pix_fmt','yuv420p','-g','120','-x264-params','aq-mode=3','-passlogfile',P,'-r','60']
    subprocess.run(ff+['-i',I+g+'.mp4']+v+['-pass','1','-an','-f','null','/dev/null'],check=True)
    subprocess.run(ff+['-i',I+g+'.mp4']+v+['-pass','2']+(['-an'] if not a else ['-c:a','aac','-b:a',f'{a}k'])+['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',O+g+'.mp4'],check=True)
    s=os.path.getsize(O+g+'.mp4'); assert s<32*1024*1024,(g,s); print(g,'%.1f МБ, %.1f Мбит/с'%(s/1e6,s*8/1e6/t),flush=True)
