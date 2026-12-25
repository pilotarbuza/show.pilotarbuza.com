# Кадры из Blender + дорожки сцен -> ролики игры. python3 tools/film.py [draft] группы...   (draft: черновик из старой записи экрана)
import sys, subprocess, glob, wave, numpy as np; from groups import *
A=sys.argv[1:]; draft='draft' in A; A=[a for a in A if a!='draft'] or list(G)
R='/mnt/user-data/uploads/secret-santa-quest/web/render3d/out/'; T='/tmp/wrk/film/'; os.makedirs(T,exist_ok=True); OUT=D+'/../dist/film/'; ff=['ffmpeg','-v','error','-y']
def parts(id):   # чистовые куски сцены по порядку
    f=sorted(glob.glob(f'{R}film/{NUM[id]}_*.mp4')); n=0
    for x in f: a,b=map(int,os.path.basename(x)[3:-4].split('_')); assert a==n+1,(id,x); n=b
    assert n==C[id]['n'],(id,n,C[id]['n']); return f
def inputs(id):
    if not draft: open(f'{T}{id}.txt','w').write(''.join(f"file '{x}'\n" for x in parts(id))); return ['-f','concat','-safe','0','-i',f'{T}{id}.txt'],'null'
    f=max((x for x in glob.glob(f'{R}rec/{NUM[id]}.m*')),key=os.path.getsize); return (['-r','60'] if f.endswith('mjpg') else [])+['-i',f],'scale=1280:720'
def sound(ids,o):
    X=[]
    for id in ids: q=wave.open(f'{S3}/sound/{id}.wav'); X.append(np.frombuffer(q.readframes(q.getnframes()),'<i2').reshape(-1,2))
    q=wave.open(o,'wb'); q.setnchannels(2); q.setsampwidth(2); q.setframerate(44100); q.writeframes(np.concatenate(X).tobytes()); q.close()
for g in A:
    ids=SHOW if g=='show' else G[g]; OUT=D+('/../whole/' if g=='show' else '/../dist/film/'); os.makedirs(OUT,exist_ok=True); c=list(ff); fl=[]
    for i,id in enumerate(ids): a,v=inputs(id); c+=a; n=C[id]['n']; fl.append(f"[{i}:v]{v},setpts=N/60/TB,tpad=stop=-1:stop_mode=clone,trim=end_frame={n},setpts=N/60/TB,setsar=1[v{i}]")
    fc=';'.join(fl)+';'+''.join(f'[v{i}]' for i in range(len(ids)))+f'concat=n={len(ids)}:v=1:a=0[v]'; N_=sum(C[i]['n'] for i in ids); loop=g in LOOP
    if not loop: sound(ids,f'{T}{g}.wav'); c+=['-i',f'{T}{g}.wav']
    c+=['-filter_complex',fc,'-map','[v]']+([] if loop else ['-map',f'{len(ids)}:a','-c:a','aac','-b:a','192k'])
    c+=['-r','60','-frames:v',str(N_),'-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','120']
    c+=['-preset','veryfast','-crf','26','-threads','2'] if draft else ['-preset','slow','-crf',os.environ.get('CRF','20'),'-x264-params','aq-mode=3:aq-strength=1.0:deblock=-1,-1']
    c+=['-movflags','+faststart',OUT+g+'.mp4']; r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: print(g,'ОШИБКА',r.stderr[-600:]); sys.exit(1)
    d=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets,duration','-of','csv=p=0',OUT+g+'.mp4'],capture_output=True,text=True).stdout.strip(); s=os.path.getsize(OUT+g+'.mp4'); print(g,'кадров/длина',d,'надо',N_,'%.1f МБ, %.1f Мбит/с'%(s/1e6,s*8/1e6/(N_/60)),flush=True)
