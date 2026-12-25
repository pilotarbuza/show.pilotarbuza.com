# Живая запись ведущего -> реплики по сценам. Голос остаётся собой: только чистка, лёгкий характер куклы и трюки ленты. Шатёр добавляет audio/mix.py
import numpy as np,subprocess as sp,json,base64,os
HERE=os.path.dirname(os.path.abspath(__file__))+'/../'; SR=44100
def ff(a,b=None): return sp.run(['ffmpeg','-v','error',*a],input=b,capture_output=True,check=True).stdout
X=np.frombuffer(ff(['-i',HERE+'voice_src/ali.mp3','-af','highpass=f=68,equalizer=f=250:t=q:w=1.1:g=-1.6,equalizer=f=3100:t=q:w=1.0:g=1.8,deesser=i=.25:m=.5:f=.5','-f','f32le','-ac','1','-ar',str(SR),'-']),np.float32)
def rb(x,p,form=False): return np.frombuffer(ff(['-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=pitch={p}:formant={"preserved" if form else "shifted"}:transients=crisp','-f','f32le','-'],x.astype(np.float32).tobytes()),np.float32).copy()
def fit(y,n): return np.pad(y,(0,max(0,n-len(y))))[:n]
def band(x,lo,hi): F=np.fft.rfft(x,len(x)*2); f=np.fft.rfftfreq(len(x)*2,1/SR); return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**8))[:len(x)]
def dev(x): return fit(rb(x,.93),len(x))+.34*fit(rb(x,.5),len(x))          # рогатый: чуть ниже, под голосом тень на октаву
def head(x): return fit(rb(x,1.13),len(x))                                  # голова без тела: воздуха меньше, голос выше
def robo(x):
    y=fit(rb(x,.97),len(x)); t=np.arange(len(x))/SR; z=y.copy()
    for k,d in enumerate((.0031,.0062,.0093)): n=int(d*SR); z[n:]+=y[:-n]*.42*.8**k
    return z*.8+.16*y*np.sin(2*np.pi*46*t)
def air(x): return np.tanh(band(x,420,3300)*3.2)*.42
def burnt(x): r=np.random.default_rng(4); g=np.ones(len(x)); [g.__setitem__(slice(i,i+int(.006*SR)),.35) for i in r.integers(0,len(x),int(len(x)/SR*16))]; k=np.hanning(120); return x*np.convolve(g,k/k.sum(),'same')*(1+.10*np.sin(2*np.pi*31*np.arange(len(x))/SR))
def drop(x,t0,t1,st=-10.,fo=-2.5,t2=99.,t3=99.1):   # раскрытие маски: голос садится в бас, но слова разборчивы. Окно короткое, шипящие остаются от живой записи, громкость ровняется по полосе речи 400-4000 Гц
    S_=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1)); W=lambda t:S_((t-t0)/(t1-t0))*(1-S_((t-t2)/(t3-t2)))
    def go(y,semi,form):
        c=';'.join(f'{t:.3f} rubberband pitch {2**(semi*w/12):.5f}' for t in np.arange(0,len(x)/SR,.012) for w in [float(W(t))]); open('/tmp/vc/cmd.txt','w').write(c+';')
        y=np.r_[y,np.zeros(400)]; q=np.frombuffer(ff(['-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f"asetnsamples=256,asendcmd=f=/tmp/vc/cmd.txt,rubberband=pitch=1:formant={form}:pitchq=consistency:transients=crisp:window=short",'-f','f32le','-'],y.astype(np.float32).tobytes()),np.float32); return fit(q[110:].copy(),len(x))   # 110 отсчётов: задержка фильтра
    y=go(go(x,st-fo,'preserved'),fo,'shifted'); t=np.arange(len(x))/SR; w=W(t); lo=band(y,45,240); sub=fit(rb(lo,.5,False),len(x)); z=band(y,30,3200)*w+y*(1-w)+.85*w*band(x,3200,20000)+.22*w*band(sub,28,130)+.42*w*band(x,850,3300)   # тонкий слой живого голоса сверху держит согласные
    e=lambda q:np.sqrt((band(q,400,4000)[w>.9]**2).mean()+1e-12); return z*(1-w+w*e(x)/e(z)*1.08)
def lux(x): return fit(rb(x,1.03),len(x))
def stop(x,a): # батарейка садится: лента тормозит с секунды a
    i=int(a*SR); y=x[i:]; r=np.linspace(1,.30,int(len(y)*1.75)); p=np.cumsum(r); p=p[p<len(y)-1]; return np.r_[x[:i],np.interp(p,np.arange(len(y)),y)*np.linspace(1,.55,len(p))]
# id: начало, конец в записи, [фразы: начало, конец, текст], характер, громкость дБ
L=dict(
 i1=(.08,2.36,[(.10,2.28,'Тсс! Да тише ты, разбудишь.')],None,-4),
 i2=(3.24,9.02,[(3.28,5.38,'О! Живая! Лейла, привет!'),(5.42,6.40,'Ха-ха-ха-ха!'),(6.43,7.22,'Проходи давай.'),(7.46,8.92,'Живые к нам редко заходят.')],None,0),
 i3=(9.88,14.76,[(9.92,12.50,'Был тут до тебя один, тоже за подарком пришёл.'),(13.08,14.66,'Вон, сидит, в третьем ряду.')],lambda x:drop(x,.93,1.34,t2=2.72,t3=2.84),0),
 h1=(15.47,17.02,[(15.50,16.90,'Ха-ха-ха-ха-ха-ха-ха!')],dev,1),
 i4=(17.18,23.36,[(17.22,18.03,'Билет видишь?'),(18.28,19.21,'Раз, два,'),(19.47,20.36,'три, четыре.'),(20.63,21.60,'По куску за номер.'),(21.74,23.24,'Склеишь, и подарок твой.')],None,0),
 i5=(24.12,28.06,[(24.16,25.72,'Не склеишь, тоже не беда.'),(26.02,27.96,'Третий ряд большой, подвинутся.')],robo,0),
 i6=(28.83,37.50,[(28.87,30.45,'Почтеннейшая публика!'),(30.70,33.02,'Главный шоумен Российской Федерации,'),(33.05,34.72,'Алишер Моргенштерн,'),(34.78,37.40,'представляет вашему вниманию новое шоу:')],None,2),
 c1=(38.20,45.00,[(38.25,39.86,'Здоровья тебе в новом году!'),(40.18,42.78,'Но в меру, а то некоторые уже перекачались.'),(43.08,44.90,'Угадывай, где качок, а где торт.')],None,0),
 g1=(46.08,55.52,[(46.12,46.99,'Номер второй.'),(47.36,49.64,'Ай, шею прищемили!'),(50.27,53.26,'Лейла, салаты мои никому не давай, сожрут же.'),(54.04,54.32,'Стоп,'),(54.66,55.44,'а нож зачем?')],None,0),
 g3=(56.44,58.12,[(56.48,58.02,'О, шея прошла!')],head,0),
 g4=(58.54,60.52,[(58.58,60.42,'Э, руки! Брысь со стола!')],head,0),
 p1=(60.76,65.28,[(60.80,62.40,'В Японию, недорого!'),(62.78,65.18,'Место лежачее, есть где ноги протянуть.')],dev,0),
 p2=(66.04,69.24,[(66.08,66.70,'Внимание.'),(66.86,68.05,'Чей клоун в багаже?'),(68.22,69.16,'Подойдите к стойке.')],air,0),
 t1=(71.36,76.36,[(71.41,73.66,'Так, ну и путешествуй побольше, слышишь?'),(73.84,76.26,'Я бы тоже на море, да белый весь, стыдно.')],None,0),
 t3=(77.06,80.26,[(77.11,78.46,'О, греет.'),(78.74,80.16,'Мне до хрустящей корочки.')],None,0),
 t2=(80.82,84.80,[(80.86,82.10,'Пересушили.'),(82.47,83.23,'Масло есть?'),(83.87,84.70,'О, спасибо.')],burnt,0),
 f1=(85.40,91.96,[(85.45,89.34,'Ахринеть, да ладно, красотка, родная, дошла!'),(89.72,91.86,'А я сотню на третий ряд поставил.')],None,0),
 f2=(92.48,98.02,[(92.53,95.28,'Ну ладушки, забирай подарок, заслужила.'),(95.59,97.32,'А что у меня там внутри, ты не видела.'),(97.46,97.94,'Поняла?')],lambda x:drop(x,3.10,3.60),1),
 f3=(98.52,101.62,[(98.57,98.98,'Погоди,'),(99.22,99.80,'печатает.'),(100.38,101.54,'Во! Лови!')],None,1),
 w1=(102.36,106.12,[(102.40,104.76,'Ишь ты, какая, справилась.'),(105.15,106.04,'Аж бесишь.')],lux,0),
 w2=(106.78,108.18,[(106.82,108.10,'В третьем ряду плачут.')],lux,0),
 w3=(108.93,110.84,[(108.98,110.76,'Ладно, живи пока.')],lux,0),
 l1=(111.24,114.56,[(111.28,112.36,'Ха-ха-ха-ха-ха!'),(112.40,113.90,'Третий ряд уже подвинулся.'),(113.96,114.46,'Садись.')],dev,0),
 l2=(115.18,119.12,[(115.22,117.68,'Аргентина Ямайка два ноль.'),(118.05,119.02,'Ещё хочешь?')],dev,0),
 l3=(119.70,121.30,[(119.74,121.16,'Ха-ха-ха-ха-ха-ха-ха!')],dev,1))
V={};J={}
for id,(a,b,ph,fx,db) in L.items():
    x=X[int(a*SR):int(b*SR)].astype(float).copy(); n=int(.012*SR); x[:n]*=np.linspace(0,1,n); n=int(.05*SR); x[-n:]*=np.linspace(1,0,n); s=[[round(u-a,2),round(w-a,2),t,'live'] for u,w,t in ph]; ev=[]
    if fx: x=fx(x)
    if id=='i5': k=s[-1][0]+1.18; x=stop(x,k); s[-1][1]=round(len(x)/SR-.06,2); ev=[[round(k,2),'down']]
    if 'Ха-ха' in ''.join(q[2] for q in s): 
        for q in s:
            if 'Ха-ха' in q[2]: m=q[2].count('а'); ev+=[[round(q[0]+(q[1]-q[0])*i/m,2),'ha'] for i in range(m)]
    # общая громкость речи одинаковая: средняя по звучащим местам
    e=np.sqrt(np.convolve(x**2,np.ones(1764)/1764,'same')); act=e>e.max()*.12; x*=.115*10**(db/20)/np.sqrt((x[act]**2).mean()); pk=np.abs(x).max(); x=np.where(np.abs(x)>.80,np.sign(x)*(.80+.18*np.tanh((np.abs(x)-.80)/.18)),x)
    x.astype(np.float32).tofile(f'/tmp/vc/{id}.f32'); h=SR//30; r=np.array([np.sqrt((x[i*h:i*h+h]**2).mean()) for i in range(len(x)//h)]); q=np.clip((20*np.log10(r/np.percentile(r,96)+1e-6)+30)/30,0,1)**1.4*9
    m=ff(['-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','96k','-f','mp3','-'],x.astype(np.float32).tobytes()); V[id]=dict(a=base64.b64encode(m).decode(),d=round(len(x)/SR,2),e=''.join(str(int(round(min(9,v)))) for v in q)+'0000',ev=ev,s=s); J[id]={k:v for k,v in V[id].items() if k!='a'}; print(id,J[id]['d'],'пик до ограничения',round(pk,2),len(m)//1024,'КБ')
json.dump(V,open(HERE+'src/voice.json','w'),ensure_ascii=False); json.dump(J,open(HERE+'show3d/lines.json','w'),ensure_ascii=False); print(len(V),'реплик')
