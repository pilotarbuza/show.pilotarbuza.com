# Голос и эффекты каждой сцены одним файлом вместе с лагами и реверсами. python3 sound.py /tmp/sfx  (cues.json делает cues.py)
import json,base64,subprocess,sys,os,numpy as np,wave
D=os.path.dirname(os.path.abspath(__file__)); SR=44100; F=json.load(open(D+'/cues.json')); V=json.load(open(D+'/../src/voice.json')); S=sys.argv[1]; C={}
def voice(k):
    if k not in C: C[k]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar',str(SR),'-'],input=base64.b64decode(V[k]['a']),capture_output=True,check=True).stdout,np.float32)*.58
    return C[k]
def cut(o,a,b,d,k): # кусок дорожки: назад звучит назад, пауза держит один звук
    n=round(d*SR); g=np.zeros(n,np.float32); x=132
    if n<2: return g
    if k=='hold':
        m=int(.034*SR); i=max(0,int(a*SR)-m); y=o[i:i+m]; w=np.hanning(m); h=m//2
        for j in range(0,n,h): z=min(m,n-j); g[j:j+z]+=(y*w)[:z]
        g*=np.linspace(1,.55,n)
    else: g=np.interp(a*SR+(b-a)*SR*np.arange(n)/n,np.arange(len(o)),o).astype(np.float32)
    if k:   # щелчок ленты на стыке
        r=np.random.default_rng(int(a*1000)); c=r.normal(0,.10,min(n,500))*np.exp(-np.arange(min(n,500))/90); g[:len(c)]+=c
        if k=='rev': g=g*1.12+.018*np.sin(2*np.pi*np.cumsum(np.linspace(420,1500,n))/SR)*np.linspace(.2,1,n)
    x=min(x,n//2); f=np.linspace(0,1,x); g[:x]*=f; g[-x:]*=f[::-1]; return g
for id,f in F.items():
    n=int(f['len']*SR); o=np.zeros(n+SR*8,np.float32)
    for t,k,x in f['cue']:
        a=voice(x) if k=='say' else np.fromfile(f'{S}/{x}.raw',np.int16).astype(np.float32)/32768; i=int(t*SR); a=a[:len(o)-i]; o[i:i+len(a)]+=a
        if k=='say':
            for d,g in ((.031,.22),(.053,.16),(.089,.11),(.147,.07),(.211,.045)): j=i+int(d*SR); b=a[:len(o)-j]; o[j:j+len(b)]+=b*g
    o=np.concatenate([cut(o[:n+1],*q) for q in f['segs']]); o=np.tanh(o*1.25); o[-800:]*=np.linspace(1,0,800); w=wave.open(f'{D}/sound/{id}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32000).astype(np.int16).tobytes()); w.close()
    assert abs(len(o)/SR-f['dur'])<.03,(id,len(o)/SR,f['dur'])
print(len(F),'дорожек')
