# Проверка чистовых сцен: число кадров, чёрные и застывшие кадры, одиночные вспышки, шов между кусками; лист кадров /tmp/fr/s_NN.jpg
import subprocess,sys,glob,os,numpy as np; from groups import *; from multiprocessing import Pool
R='/mnt/user-data/uploads/secret-santa-quest/web/render3d/out/film/'
def one(id):
    k=NUM[id]; f=sorted(glob.glob(f'{R}{k}_*.mp4')); open(f'/tmp/wrk/{k}.txt','w').write(''.join(f"file '{x}'\n" for x in f)); n=C[id]['n']; st=max(1,n//12)
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-f','concat','-safe','0','-i',f'/tmp/wrk/{k}.txt','-filter_complex',f"[0:v]split[a][b];[a]scale=320:180:flags=area[o];[b]select='not(mod(n-{st//2},{st}))',scale=640:360,tile=4x3[t]",'-map','[o]','-pix_fmt','rgb24','-f','rawvideo','-','-map','[t]','-frames:v','1','-q:v','3',f'/tmp/fr/s_{k}.jpg'],capture_output=True)
    a=np.frombuffer(r.stdout,np.uint8).reshape(-1,180,320,3).astype(np.float32); m=a.mean((1,2,3)); d=np.abs(np.diff(a,axis=0)).mean((1,2,3)); s2=np.abs(m[1:-1]-(m[:-2]+m[2:])/2)
    ac=np.abs(a[2:]-a[:-2]).mean((1,2,3)); lone=[i+2 for i in range(len(ac)) if d[i]>4 and d[i+1]>4 and ac[i]<.25*min(d[i],d[i+1])]   # кадр не похож на соседей, а они похожи друг на друга
    same=[i+2 for i in range(len(d)) if d[i]<1e-3]; return f"{k} {id}: кадров {len(a)}/{n}, яркость {m.min():.1f}..{m.max():.1f}, чёрных {(m<.4).sum()}, застывших {len(same)} {same[:6]}, одиночных {lone[:10]}, резкие смены {[int(i)+2 for i in np.where(d>25)[0]][:14]} {r.stderr.decode()[-200:]}"
if __name__=='__main__':
    I=[i for i in ORDER if NUM[i] in sys.argv[1:]]
    with Pool(2) as P: [print(x,flush=True) for x in P.imap(one,I)]
