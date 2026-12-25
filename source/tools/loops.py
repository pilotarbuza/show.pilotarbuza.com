# Музыкальные петли игры: по краям запас из той же петли, поэтому стык не слышен при любом сдвиге декодера
import sys, json, base64, subprocess, wave, numpy as np; from groups import *
sys.path.insert(0,S3+'/audio'); import score as SC; from mix import song, lufs, crowd, SR, N
def rdw(p): q=wave.open(p); return np.frombuffer(q.readframes(q.getnframes()),'<i2').reshape(-1,2).astype(np.float64)/32768
def pack(id,y,s,d,L):   # y: вступление до s, потом петля длиной d
    n0,n1=N(s),N(s)+N(d); p=N(.40); y=y[:n1]; core=y[n0:n1]; pre=core[-p:] if n0==0 else np.zeros((0,2)); post=core[:p].copy(); q=N(.006); 
    z=np.concatenate([pre,y,post]); off=(len(pre))/SR+s+.2   # точка возврата внутри запаса
    I,pk=lufs(np.concatenate([y]*max(1,int(np.ceil(6/(len(y)/SR)))))); g=min(10**((L-I)/20),.89/np.abs(z).max()); z=z*g
    a=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','112k','-movflags','+faststart',f'/tmp/lp_{id}.m4a'],input=z.astype(np.float32).tobytes(),capture_output=True); assert not a.returncode,a.stderr[-300:]
    b=open(f'/tmp/lp_{id}.m4a','rb').read(); print(id,'%.2f с'%d,'%.1f LUFS'%(I+20*np.log10(g)),len(b)//1024,'КБ',flush=True); return dict(a=base64.b64encode(b).decode(),d=round(N(d)/SR,6),s=round(off,6),i=round(len(pre)/SR,6))
O={}
for i,k in enumerate(('cake','table','jet','beach')): y=SC.loops(i); O[k]=pack(k,y,0,len(y)/SR,-23)
for k in LOOP: y=rdw(f'{S3}/sound/{k}.wav'); O[k]=pack(k,y,0,len(y)/SR,-19)
K=song('Cadillac'); b=60/105; O['cad']=pack('cad',K[:N(22.857+1)],8*b,32*b,-17)
m=crowd('murmur',8.4,0,.001,.001); q=N(.4); w=np.linspace(0,1,q)[:,None]; y=m[:N(8)].copy(); y[:q]=y[:q]*np.sqrt(w)+m[N(8):N(8)+q]*np.sqrt(1-w); O['hall']=pack('hall',y,0,8,-30)
json.dump(O,open(D+'/../src/loops.json','w'))
