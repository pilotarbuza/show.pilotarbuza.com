# Губы по буквам: текст реплики раскладывается по звуку, на выходе lips.json (60 раз в секунду: челюсть, растянуть, труба, сжать, губа под зубы, открыть + ударения). python3 lips.py
import json,base64,subprocess,os,re,numpy as np
from scipy.ndimage import gaussian_filter1d as gs
D=os.path.dirname(os.path.abspath(__file__)); V=json.load(open(D+'/../src/voice.json')); L=json.load(open(D+'/lines.json',encoding='utf8')); SR=16000; HOP=160
#      челюсть растян. труба  сжать  под зубы открыть | длина  громкость  шипение
P=dict(а=(.95,.15,0,0,0,.35,1.3,.9,.1),о=(.66,0,.75,0,0,.3,1.3,.9,.05),у=(.30,0,1.1,0,0,.1,1.2,.7,.05),э=(.62,.45,0,0,0,.3,1.2,.85,.15),и=(.28,.85,0,0,0,.25,1.1,.7,.2),ы=(.36,.55,0,0,0,.2,1.1,.7,.15),
 м=(0,0,.1,1.1,0,0,.9,.4,.03),б=(0,0,.1,1.1,0,0,.7,.3,.05),п=(0,0,.1,1.1,0,0,.8,.1,.1),ф=(.10,.1,0,0,1,.1,.9,.2,.7),в=(.12,.1,0,0,.9,.1,.6,.4,.2),
 н=(.22,.15,0,0,0,.2,.7,.5,.1),л=(.30,.1,0,0,0,.25,.7,.55,.1),т=(.18,.2,0,0,0,.25,.7,.1,.5),д=(.20,.15,0,0,0,.2,.6,.35,.2),р=(.32,.15,0,0,0,.25,.7,.5,.15),й=(.2,.5,0,0,0,.1,.5,.5,.1),
 с=(.08,.45,0,0,0,.4,1.,.25,1),з=(.10,.4,0,0,0,.35,.8,.35,.7),ц=(.08,.4,0,0,0,.4,1.,.2,.9),ш=(.15,0,.55,0,0,.55,1.1,.3,.9),ж=(.16,0,.55,0,0,.5,.9,.4,.6),ч=(.14,.05,.45,0,0,.5,1.,.2,.9),щ=(.12,.1,.4,0,0,.5,1.2,.25,.95),
 к=(.28,.1,0,0,0,.15,.8,.1,.3),г=(.28,.1,0,0,0,.1,.7,.35,.1),х=(.34,.1,0,0,0,.2,.9,.2,.4)); P['_']=(0,0,0,.12,0,0,.6,.0,.05)
def phones(t):
    o=['_']; pv=''
    for c in t.lower():
        if c in 'яёюе': o+=(['й'] if pv in '' or pv in 'аеёиоуыэюяьъ_ ' else [])+[dict(я='а',ё='о',ю='у',е='э')[c]]
        elif c in P: o.append(c)
        elif c in ',.!?:' and o[-1]!='_': o.append('_')
        pv=c
    return o+['_']
def align(ph,E,H): # каждому звуку свой отрезок: цена = непохожесть громкости и шипения + штраф за длину
    T=len(E); N=len(ph); A=np.array([P[p] for p in ph]); tot=A[:,6].sum(); nom=A[:,6]/tot*T; C=np.zeros((N,T+1)); 
    for i in range(N): C[i,1:]=np.cumsum(1.6*(E-A[i,7])**2+1.2*(H-A[i,8])**2)
    B=np.full((N+1,T+1),1e9); B[0,0]=0; K=np.zeros((N+1,T+1),int)
    for i in range(N):
        for d in range(2,int(max(8,nom[i]*4.5))):
            if d>T: break
            c=B[i,:T+1-d]+C[i,d:]-C[i,:T+1-d]+.9*np.log(d/max(2,nom[i]))**2; m=c<B[i+1,d:]; B[i+1,d:][m]=c[m]; K[i+1,d:][m]=d
    e=T; o=[]
    for i in range(N,0,-1): d=K[i,e]; o.append((e-d,e)); e-=d
    return o[::-1]
def words(t,se,a):   # начало и конец каждого слова, секунды в реплике
    o=[]; i=1; 
    for w in re.findall(r'[а-яё-]+|[,.!?:]',t.lower()):
        n=len(phones(w))-2
        if w in ',.!?:': i+=1 if w in ',.!?:' and i<len(se)-1 else 0; continue
        j=min(i+n,len(se))-1; o.append([w,round(a+se[i][0]*.01,2),round(a+se[j][1]*.01,2)]); i+=n
    return o
out={}; WD={}
for id,l in L.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ac','1','-ar',str(SR),'-'],input=base64.b64decode(V[id]['a']),capture_output=True,check=True).stdout,np.float32); n=len(x)//HOP; X=np.pad(x,(0,512)); W=np.hanning(400)
    S=np.array([np.abs(np.fft.rfft(X[i*HOP:i*HOP+400]*W))**2 for i in range(n)])+1e-9; e=S.sum(1); fr=np.arange(S.shape[1])*SR/400; hf=S[:,(fr>2600)].sum(1)/e; dur=max(l['d'],n*HOP/SR)+.4; M=round(dur*60); Y=np.zeros((M,6)); st=[]; tm=(np.arange(M)+.5)/60
    for a,b,t,fx in l['s']:
        i,j=int(a*100),min(n,int(b*100)); ee=e[i:j]; db=10*np.log10(ee); lo,hi=np.percentile(db,8),np.percentile(db,96); E=np.clip((db-max(lo,hi-38))/(hi-max(lo,hi-38)+1e-6),0,1); h=hf[i:j]; H=np.clip((h-np.percentile(h,10))/(np.percentile(h,95)-np.percentile(h,10)+1e-6),0,1); ph=phones(t); se=align(ph,E,H); WD.setdefault(id,[]).extend(words(t,se,a)); Es=gs(E,3)
        for p,(u,w) in zip(ph,se):
            q=np.array(P[p][:6]); k=(tm>=a+u*.01)&(tm<a+w*.01); g=.72+.42*Es[u:w].mean() if w>u else 1; Y[k]=q*[g,g,1,1,1,g]
            if p in 'аоуэиы' and w-u>7 and Es[u:w].mean()>.62: st.append((round(a+(u+w)*.005,3),float(Es[u:w].mean()*(w-u))))
    # ударения не чаще раза в .28 с, сильнейшие
    q=[]; 
    for s in sorted(st,key=lambda s:-s[1]):
        if all(abs(s[0]-r)>.28 for r in q): q.append(s[0])
    Y=np.stack([gs(Y[:,c],s,mode='nearest') for c,s in enumerate((1.7,2.4,2.4,1.15,1.3,2.2))],1); out[id]=dict(y=np.round(Y*100).astype(int).tolist(),st=sorted(q),ph=[[round(a,2),round(b,2)] for a,b,*_ in l['s']])
    if id in('i2','f2'): print(id,''.join(ph),[(p,round((w-u)*10)) for p,(u,w) in zip(ph,se)][:40],q[:9])
json.dump(out,open(D+'/lips.json','w'),separators=(',',':')); json.dump(WD,open(D+'/words.json','w'),ensure_ascii=False); print(os.path.getsize(D+'/lips.json')//1024,'КБ')
