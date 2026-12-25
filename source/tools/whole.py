# Весь показ одним файлом: пролог и готовые ролики игры подряд, без повторного сжатия картинки. python3 tools/whole.py (после film.py)
import subprocess, os, wave, numpy as np; from groups import *
W=D+'/../whole/'; F=D+'/../dist/film/'; os.makedirs(W,exist_ok=True); P=['open','cannon','guil','cof','toa','fin']; ff=['ffmpeg','-v','error','-y']
R='/mnt/user-data/uploads/secret-santa-quest/web/render3d/out/film/'; n=C['pro']['n']; import glob
open('/tmp/wrk/pro.txt','w').write(''.join(f"file '{x}'\n" for x in sorted(glob.glob(R+'01_*.mp4'))))
subprocess.run(ff+['-f','concat','-safe','0','-i','/tmp/wrk/pro.txt','-r','60','-frames:v',str(n),'-an','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','120','-preset','slow','-crf','20','-x264-params','aq-mode=3:aq-strength=1.0:deblock=-1,-1',W+'pro.mp4'],check=True)
L=[W+'pro.mp4']+[F+g+'.mp4' for g in P]; ids=['pro']+[i for g in P for i in G[g]]; assert ids==SHOW,ids
open('/tmp/wrk/all.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\nduration {n/60:.6f}\n" for x,n in zip(L,[n]+[sum(C[i]['n'] for i in G[g]) for g in P])))
X=[]
for id in ids: q=wave.open(f'{S3}/sound/{id}.wav'); X.append(np.frombuffer(q.readframes(q.getnframes()),'<i2').reshape(-1,2))
q=wave.open('/tmp/wrk/all.wav','wb'); q.setnchannels(2); q.setsampwidth(2); q.setframerate(44100); q.writeframes(np.concatenate(X).tobytes()); q.close()
subprocess.run(ff+['-f','concat','-safe','0','-i','/tmp/wrk/all.txt','-i','/tmp/wrk/all.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',W+'show.mp4'],check=True)
print(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_type,nb_read_packets,duration,width,height,r_frame_rate','-of','csv=p=0',W+'show.mp4'],capture_output=True,text=True).stdout,'надо кадров',sum(C[i]['n'] for i in ids),'%.0f МБ'%(os.path.getsize(W+'show.mp4')/1e6))
