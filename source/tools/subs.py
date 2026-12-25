# Субтитры роликов: слова загораются в тот момент, когда звучат
import json; from groups import *
V=json.load(open(D+'/../src/voice.json')); W=json.load(open(S3+'/words.json')); O={}
cl=lambda s:''.join(c for c in s.lower().replace('ё','е') if c.isalnum())
for g,ids in G.items():
    T=0; L=[]
    for id in ids:
        f=C[id]
        for t,k,q in f['cue']:
            if k!='say': continue
            w=list(W[q]); j=0
            for a,b,tx,_ in V[q]['s']:
                ws=[]
                for x in tx.split():
                    c=cl(x); hit=None
                    for n in range(j,min(j+3,len(w))):
                        if cl(w[n][0])[:3]==c[:3]: hit=n; break
                    if hit is None: ws.append(None)
                    else: ws.append(round(T+film(f,t+w[hit][1]),2)); j=hit+1
                t0=round(T+film(f,t+a),2); t1=round(T+film(f,t+b),2)
                for i,x in enumerate(ws):   # чего распознавание не нашло, раскладываем между соседями
                    if x is None: p=ws[i-1] if i else t0; nx=[(k_,y) for k_,y in enumerate(ws) if k_>i and y is not None]; e=nx[0] if nx else (len(ws),t1); ws[i]=round(p+(e[1]-p)/(e[0]-i+1),2)
                L.append([t0,t1,tx,ws])
        T+=f['dur']
    O[g]=dict(dur=round(T,3),n=sum(C[i]['n'] for i in ids),subs=L)
json.dump(O,open(D+'/../src/film.json','w'),ensure_ascii=False,separators=(',',':'))
for g in O: print(g,O[g]['dur'],len(O[g]['subs']))
for l in O['open']['subs'][:8]: print(l)
