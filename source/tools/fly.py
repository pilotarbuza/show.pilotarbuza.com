# Пролог: все 504 кадра сцены 01 -> dist/film/fly/0..15.js. Пачка k держит кадры k, k+16, k+32..., поэтому после восьми чётных пачек весь пролёт уже есть
import subprocess, os, glob, base64, json, sys; from groups import *; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
R='/mnt/user-data/uploads/secret-santa-quest/web/render3d/out/film/'; T='/tmp/wrk/fly/'; O=D+'/../dist/film/fly/'; os.makedirs(T,exist_ok=True); os.makedirs(O,exist_ok=True); Q=int(os.environ.get('Q','70'))
f=sorted(glob.glob(R+'01_*.mp4')); open(T+'l.txt','w').write(''.join(f"file '{x}'\n" for x in f))
if len(glob.glob(T+'f*.png'))!=504: subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',T+'l.txt','-vf','scale=1600:900:flags=lanczos','-vsync','0','-start_number','0',T+'f%03d.png'],check=True)
P=sorted(glob.glob(T+'f*.png')); assert len(P)==C['pro']['n']==504,len(P)
def one(p): o=p[:-3]+'webp'; Image.open(p).save(o,quality=Q,method=4); return o
with ThreadPoolExecutor(4) as X: W=list(X.map(one,P))
B=[open(w,'rb').read() for w in W]; print('%.1f МБ, в среднем %d КБ, самый большой %d КБ'%(sum(map(len,B))/1e6,sum(map(len,B))/504e3,max(map(len,B))/1e3))
for k in range(16): s='FLY(%d,%s)'%(k,json.dumps([base64.b64encode(b).decode() for b in B[k::16]],separators=(',',':'))); open(f'{O}{k}.js','w').write(s)
