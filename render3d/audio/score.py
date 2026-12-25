# Цирковая партитура для 8-битной приставки, темы свои. Каждый кусок укладывается в сцену целым числом тактов
import numpy as np
from chip import *
CH=dict(Dm=('D','F','A'),Gm=('G','Bb','D'),A7=('A','C#','G'),D7=('D','F#','C'),E7=('E','G#','D'),Bb=('Bb','D','F'),F=('F','A','C'),C7=('C','E','Bb'),F7=('F','A','Eb'),Bbm=('Bb','Db','F'),G7=('G','B','F'),dim=('B','D','G#'),Am=('A','C','E'))
FIFTH=dict(D='A',G='D',A='E',E='B',Bb='F',F='C',C='G',B='F')
def M(s): return [[(n,float(l)) for n,l in (q.split('/') for q in b.split())] for b in s.split('|')]
# тема А: галоп, ре минор, 2/4, шестнадцатые
A_=M('A5/2 G#5/1 A5/1 F5/2 D5/2|A5/1 G#5/1 G5/1 F#5/1 F5/2 D5/2|E5/2 D#5/1 E5/1 C#5/2 A4/2|E5/1 F5/1 E5/1 D#5/1 E5/2 G5/2|G5/2 F#5/1 G5/1 E5/2 C#5/2|G5/1 F#5/1 F5/1 E5/1 D#5/1 E5/1 F5/1 G5/1|F5/2 E5/1 F5/1 D5/2 A4/2|D5/2 D5/2 D5/2 R/2|F#5/2 F5/1 F#5/1 A5/2 C6/2|Bb5/2 A5/1 Bb5/1 G5/2 D5/2|Bb5/1 A5/1 G#5/1 G5/1 D5/2 G5/2|A5/2 G#5/1 A5/1 F5/2 D5/2|B5/1 A#5/1 B5/1 G#5/1 E5/2 D5/2|C#5/1 D5/1 D#5/1 E5/1 F5/1 F#5/1 G5/1 G#5/1|A5/2 F5/2 D5/2 A5/2|D6/2 D5/2 D6/2 R/2')
Ac='Dm Dm A7 A7 A7 A7 Dm Dm D7 Gm Gm Dm E7 A7 Dm Dm'.split()
# тема Б: трио, фа мажор
B_=M('C5/2 A5/3 G#5/1 A5/2|C5/2 A5/3 G#5/1 A5/2|C5/2 Bb5/3 A5/1 Bb5/2|G5/2 E5/2 C5/4|C5/2 Bb5/3 A5/1 Bb5/2|D6/2 C6/2 Bb5/2 G5/2|A5/3 G#5/1 A5/1 Bb5/1 B5/2|C6/4 A5/2 F5/2|Eb6/3 D6/1 C6/2 A5/2|D6/3 C#6/1 D6/2 Bb5/2|F6/2 D6/2 Bb5/2 D6/2|Db6/3 C6/1 Db6/2 Bb5/2|C6/2 A5/2 F5/2 A5/2|Bb5/1 A5/1 G#5/1 G5/1 E5/2 G5/2|F5/2 A5/2 C6/2 A5/2|F6/2 C6/2 F6/2 R/2')
Bc='F F C7 C7 C7 C7 F F F7 Bb Bb Bbm F C7 F F'.split()
# тема В: вальс на плахе, ре минор, 3/4, восьмые
W_=M('A5/4 F5/2|D5/4 F5/2|Bb5/3 A5/1 G5/2|D5/4 G5/2|A5/1 G#5/1 A5/1 G5/1 E5/2|C#5/4 E5/2|F5/3 E5/1 D5/2|A4/6|D6/4 Bb5/2|F5/4 Bb5/2|Bb5/1 A5/1 Bb5/1 G5/1 D5/2|E5/2 G#5/2 B5/2|A5/1 Bb5/1 A5/1 G#5/1 A5/2|G5/2 E5/2 C#5/2|D5/2 A4/2 F5/2|D5/4 R/2')
Wc='Dm Dm Gm Gm A7 A7 Dm Dm Bb Bb Gm E7 A7 A7 Dm Dm'.split()
# тема Г: на цыпочках, 4/4
S_=M('R/4 D5/1 R/1 F5/1 R/1 E5/1 R/1 D#5/1 R/5|R/4 A4/1 R/1 C5/1 R/1 B4/1 R/1 Bb4/1 R/5|R/4 G5/1 R/1 Bb5/1 R/1 A5/1 R/1 G#5/1 R/5|A5/1 R/1 G5/1 R/1 F5/1 R/1 E5/1 R/1 C#5/2 R/6'); Sc='Dm Dm Gm A7'.split()
# тема Д: хабанера в зале вылета
H_=M('R/3 A5/1 G#5/1 A5/3|F5/2 R/2 E5/1 F5/1 D5/2|R/3 Bb5/1 A5/1 Bb5/3|G5/2 R/2 F5/1 G5/1 E5/2|R/3 G5/1 F#5/1 G5/3|E5/2 R/2 D5/1 E5/1 C#5/2|R/2 F5/1 E5/1 D5/2 A4/2|D5/2 R/6'); Hc='Dm Dm Gm Gm A7 A7 Dm Dm'.split()
def oc(n,o): return n+str(o)
def near(n,o0): f=hz(n+'4'); lo=hz(o0); return f*2**np.ceil(np.log2(lo/f)-1e-9)
class Tape:
    def __init__(s,d): s.n=int((d+2.5)*SR); s.p1=np.zeros(s.n); s.p2=np.zeros(s.n); s.tr=np.zeros(s.n); s.dr=np.zeros(s.n); s.d=d
    def mel(s,mel,ch,t0,bar,units,idx,g=.62,duty=.25,env='lead',oct_=0,echo=True,gate=.92,harm=False):
        for k,b in enumerate(idx):
            t=t0+k*bar; u=bar/units
            for n,l in mel[b%len(mel)]:
                if n!='R':
                    f=hz(n)*2**oct_; L=max(.035,l*u*gate); add(s.p1,note(f,L,duty,env,vib=l*u>.24),t,g)
                    if echo: add(s.p2,note(f,L,.125,env,vib=False),t+u*1.5,g*.26)
                    if harm: c=[near(q,'D4') for q in CH[ch[b%len(ch)]]]; h=max([x*m for x in c for m in (.5,1,2) if x*m<f*.97],default=f/2); add(s.p2,note(h,L,.5,env,vib=False),t,g*.42)
                t+=l*u
    def comp(s,ch,t0,bar,idx,style,g=.5,drums=1.):
        for k,b in enumerate(idx):
            c=CH[ch[b%len(ch)]]; t=t0+k*bar; R=near(c[0],'A1' if c[0] not in ('A','Bb','B') else 'A1'); V=near(FIFTH[c[0]],'E2'); tri3=[near(q,'F4') for q in c]
            def pah(x,L=.10,gg=1.,env='pah'): add(s.p2,arp(sorted(tri3),L,.25,env),t+x*bar,g*.55*gg)
            def bs(f,x,L): add(s.tr,tri(f*1.0,L*bar),t+x*bar,g*1.25)
            D=lambda x,f,gg=1.: add(s.dr,f,t+x*bar,g*.8*drums*gg)
            if style=='galop':
                bs(R*2,0,.20); bs(V,.5,.20); pah(.25); pah(.75)
                if drums: D(0,kick()); D(.25,snare(.55,k)); D(.5,kick(.8)); D(.75,snare(.7,k+9)); [D(x,hat(.7,k)) for x in (.125,.375,.625,.875)]
            elif style=='march':
                bs(R*2,0,.22); bs(V,.5,.22); pah(.25,.12); pah(.75,.12)
                if drums: D(0,kick()); D(.5,snare(.8,k)); D(.75,hat(1,k)); D(.875,hat(.7,k)); D(.25,hat(1,k+3))
            elif style=='waltz':
                bs(R*2 if k%2==0 else V,0,.30); pah(1/3,.12); pah(2/3,.12,.8)
                if drums: D(0,kick(.9)); D(1/3,hat(1,k)); D(2/3,hat(.8,k+1))
            elif style=='sneak':
                [bs(f,x,.07) for f,x in ((R*2,0),(V,.25),(R*2,.5),(V*2**(-1/12),.75))]
                if drums: D(0,kick(.6)); D(.5,kick(.5)); D(.25,hat(.8,k)); D(.75,hat(.8,k+1))
            elif style=='haban':
                bs(R*2,0,.30); bs(V,.375,.10); bs(V,.5,.18); bs(R*4,.75,.18); pah(.25,.09,.8); pah(.625,.09,.8)
                if drums: D(0,kick(.9)); D(.375,hat(1,k)); D(.5,snare(.45,k)); D(.75,hat(1,k+1)); D(.875,hat(.6,k+2))
            elif style=='arp':
                q=[tri3[0],tri3[1],tri3[2],tri3[0]*2,tri3[2],tri3[1]]; [add(s.p1,note(q[i%6]*2,bar/16*.9,.125,'pluck',False),t+i*bar/16,g*.62) for i in range(16)]; [add(s.p2,note(q[i%6]*2,bar/16*.9,.5,'pluck',False),t+(i+3)*bar/16,g*.20) for i in range(16)]; bs(R*2,0,.42); bs(R*2,.5,.30)
                if drums: D(0,kick(.9)); D(.5,kick(.7)); [D(x,hat(.7,k)) for x in (.25,.75)]
    def roll(s,t0,t1,g=.4,ch='dim',up=5):   # дробь и растущий тремоло-аккорд
        t=t0; j=0; c=[near(q,'D4') for q in CH[ch]]
        while t<t1-.01: u=(t-t0)/(t1-t0); add(s.dr,snare(.35+.65*u,j),t,g); f=c[j%3]*2**(np.floor(u*up)/12); add(s.p1,note(f*2,.05,.25,'flat',False),t,g*(.30+.55*u)); add(s.tr,tri(hz('A2')*2**(np.floor(u*up)/12),.05),t,g*.9); t+=.0625; j+=1
    def hit(s,t,ch='Dm',g=.8,L=.22): c=[near(q,'D4') for q in CH[ch]]; add(s.p1,arp([x*2 for x in c],L,.25,'pluck'),t,g); add(s.p2,arp(c,L,.5,'pluck'),t,g*.8); add(s.tr,tri(near(CH[ch][0],'A1')*2,L),t,g*1.3); add(s.dr,snare(1),t,g*.9); add(s.dr,kick(1),t,g)
    def tada(s,t,g=.8,ch=('C7','F')): s.hit(t,ch[0],g*.8,.10); s.hit(t+.13,ch[0],g*.7,.08); c=[near(q,'F4') for q in CH[ch[1]]]; add(s.p1,arp([x*2 for x in c],.75,.25,'pad'),t+.27,g); add(s.p2,arp(c,.75,.5,'pad'),t+.27,g*.8); add(s.tr,tri(near(CH[ch[1]][0],'A1')*2,.7),t+.27,g*1.3); add(s.dr,crash(.8),t+.27,g); add(s.dr,kick(1),t+.27,g)
    def rim(s,t,g=.8): add(s.dr,snare(.9,1),t,g); add(s.dr,snare(.8,2),t+.11,g); add(s.dr,kick(1),t+.30,g); add(s.dr,crash(.7),t+.30,g)   # ба-дум-тсс
    def wah(s,t,g=.7,q=.24):   # грустный тромбон
        for n,x,L,sl in (('D5',0,q*.9,0),('C#5',1,q*.9,0),('C5',2,q*.9,0),('B4',3,q*3.2,-3.5)): add(s.p1,note(hz(n),L,.5,'flat',True,slide=sl),t+x*q,g); add(s.p2,note(hz(n)/2,L,.25,'flat',True,slide=sl),t+x*q,g*.6)
    def slide(s,t,a,b,L,g=.5,duty=.5): n=int(L*SR); f=np.geomspace(a,b,n)*(1+.012*np.sin(2*np.pi*7*np.arange(n)/SR)); add(s.p1,fade(pulse(f,duty),.01,.03),t,g)
    def run(s,t,n0,k,dt,g=.6,st_=1): f=hz(n0); [add(s.p1,note(f*2**(i*st_/12),dt*.9,.25,'lead',False),t+i*dt,g) for i in range(k)]
    def mix(s,loop=False):
        o=np.zeros((s.n,2)); P=lambda x,p:pan2(x,p); o=P(s.p1,-.28)*.50+P(s.p2,.34)*.50+P(s.tr,0)*.62+P(s.dr,.10)*.62; o=bp(o,45,None,1)
        if loop: n=int(round(s.d*SR)); o[:s.n-n][:n]+=o[n:][:n]; o=o[:n]
        return o
def pan2(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)
def bars(t0,t1,want): return max(1,int(round((t1-t0)/want)))
def sect(T_,mel,ch,t0,t1,style,idx0=0,want=.9,units=8,g=1.,mg=.62,**k):
    n=bars(t0,t1,want); b=(t1-t0)/n; ix=[idx0+i for i in range(n)]
    if n>=2 and k.pop('close',True): ix[-1]=len(mel)-1; ix[-2]=len(mel)-3 if mel is not S_ else ix[-2]
    dr=k.pop('drums',1.); T_.comp(ch,t0,b,ix,style,.5*g,dr)
    if mg: T_.mel(mel,ch,t0,b,units,ix,mg*g,**k)
    return n,60/(b/(3 if style=='waltz' else 2 if style in('galop','march','haban') else 4))
def score(id,d):
    T_=Tape(d); loop=False
    if id=='in1':   # после «тсс» тишина, потом музыкальная шкатулка крадётся из темноты
        b=(d-2.2)/2; T_.mel(S_,Sc,2.2,b,16,[0,3],.42,.125,'bell',1); T_.comp(Sc,2.2,b,[0,3],'sneak',.26,0)
    elif id=='in2': sect(T_,S_,Sc,0,d,'sneak',0,1.95,16,.9,.55,duty=.125,env='pluck')
    elif id=='in3': sect(T_,W_,Wc,0,4.56,'waltz',0,.72,6,.8,.52,env='bell',close=False); sect(T_,W_,Wc,4.56,d,'waltz',12,.76,6,.9,.66,env='bell',oct_=1)   # скелет играет на косточках
    elif id=='in4': T_.roll(0,1.5,.22,'dim',3); [T_.hit(1.55+.2*i,('Dm','dim')[i%2],.34,.09) for i in range(5)]; T_.slide(3.7,hz('D6'),hz('D4'),.75,.34); T_.comp(Sc,4.45,(d-4.45),[3],'sneak',.4,.8)
    elif id=='in5': [T_.hit(t,c,.62,.16) for t,c in ((1.5,'Dm'),(2.25,'Gm'),(2.91,'A7'),(3.28,'Dm'))]; T_.comp(Ac,0,.75,[0,1],'galop',.36,.5); sect(T_,A_,Ac,3.64,8.34,'galop',8,.78,8,1.,.62); T_.run(8.34,'A4',7,.055,.45)
    elif id=='in6': T_.comp(['Dm','dim','Dm','dim'],0,4.42/4,[0,1,2,3],'sneak',.42,.9); T_.mel(M('R/4 A4/6 G#4/6|B4/8 Bb4/8'),['Dm','dim'],0,2.21,16,[0,1],.30,.5,'lead',0)
    elif id=='cannon': sect(T_,A_,Ac,0,6.94,'galop',0,.86,8,1.,.62); T_.roll(6.94,9.19,.50,'dim',8)
    elif id=='guil1': sect(T_,W_,Wc,0,9.68,'waltz',0,.95,6,.95,.60,duty=.5); T_.roll(9.68,11.55,.46,'dim',7); T_.slide(11.86,hz('A4'),hz('D3'),.42,.42)
    elif id=='guil2': T_.rim(1.62,.55); sect(T_,B_,Bc,2.57,8.03,'galop',0,.78,8,.95,.60,harm=True); T_.tada(8.03,.6)
    elif id=='cof1': sect(T_,H_,Hc,0,4.96,'haban',0,.99,8,.95,.55,duty=.5,close=False); T_.run(5.0,'A5',10,.09,.42,-1); [T_.hit(t,c,.60,.14) for t,c in ((6.36,'Gm'),(6.98,'A7'))]; T_.roll(7.5,8.30,.38,'dim',5)
    elif id=='cof2': T_.comp(['Dm','Bb','Gm','A7'],0,d/4,[0,1,2,3],'arp',.62,.9)
    elif id=='cof3': T_.roll(0,1.1,.45,'dim',5); sect(T_,A_,Ac,1.15,4.55,'galop',0,.68,8,1.15,.66,harm=True); T_.rim(4.66,.7)
    elif id=='toa1': sect(T_,W_,Wc,0,6.77,'waltz',0,.95,6,.9,.56,env='bell',duty=.5); T_.roll(6.9,7.82,.5,'dim',6); T_.slide(7.82,hz('A6'),hz('D4'),1.8,.40,.25); T_.comp(Sc,10.2,2.34/2,[0,3],'sneak',.42,.8); [T_.hit(12.54+.25*i,('A7','A7','A7','A7','Dm')[i],.30+.05*i,.07) for i in range(5)]
    elif id=='toa2': T_.roll(0,1.85,.34,'C7',6); T_.tada(1.89,.62); sect(T_,B_,Bc,2.95,d-1.2,'galop',0,.76,8,.95,.62,harm=True); T_.tada(d-1.2,.6)
    elif id=='fin1': sect(T_,B_,Bc,0,8.59,'march',0,.955,8,.95,.58,harm=True); T_.roll(8.6,11.36,.34,'C7',7)
    elif id=='idc': loop=True; sect(T_,A_,Ac,0,d,'galop',0,d/12,8,.9,.55)
    elif id=='idd': loop=True; sect(T_,H_,Hc,0,d,'haban',0,d/8,8,.9,.55,duty=.5)
    elif id=='idh': loop=True; sect(T_,B_,Bc,0,d,'march',0,d/10,8,.9,.55,harm=True)
    elif id in ('w1','w2','w3'):
        T_.run(.06,'C5',5,.045,.45); T_.hit(.30,'F',.6); 
        if id=='w1': sect(T_,B_,Bc,.62,d-1.15,'galop',0,.62,8,.9,.58,harm=True)
        T_.tada(d-1.15,.72)
    elif id in ('l1','l2','l3'):
        T_.wah(.05,.52 if id!='l3' else .6,.20)
        if id!='l3': sect(T_,S_,Sc,1.6,d-.35,'sneak',0,1.4,16,.7,.42,duty=.125,env='pluck'); T_.hit(d-.35,'Dm',.5)
        else: T_.hit(d-.45,'dim',.5)
    return T_.mix(loop)
# петли для мини-игр: по 16 тактов без шва
def loops(k):
    m,c,st_,bar,u,kw=[(A_,Ac,'galop',.86,8,{}),(W_,Wc,'waltz',.86,6,dict(duty=.5)),(H_,Hc,'haban',.92,8,dict(duty=.5)),(B_,Bc,'galop',.80,8,dict(harm=True))][k]; T_=Tape(16*bar); T_.comp(c,0,bar,range(16),st_,.5); T_.mel(m,c,0,bar,u,range(16),.6,**kw); return T_.mix(True)
# замена песням для открытой версии: те же темп и точки удара, мелодии свои
def anthem(n):
    if n=='Cadillac':   # 105 ударов в минуту: вступление 8 долей, удар на 40-й
        b=120/105; T_=Tape(48*b); T_.comp(Sc,0,2*b,[0,3],'sneak',.42,.8); T_.mel(S_,Sc,0,2*b,16,[0,3],.40,duty=.125,env='pluck'); T_.comp(Ac,4*b,b,range(16),'galop',.5); T_.mel(A_,Ac,4*b,b,8,range(16),.62); T_.comp(Bc,20*b,b,range(28),'galop',.56); T_.mel(B_,Bc,20*b,b,8,range(28),.68,harm=True)
    else:   # 87 ударов в минуту: удар на 16-й доле
        b=120/87; T_=Tape(32*b); T_.comp(Ac,0,b,range(8),'march',.42,.7); T_.mel(A_,Ac,0,b,8,range(8),.50,duty=.5); T_.comp(Bc,8*b,b/2,range(48),'galop',.56); T_.mel(B_,Bc,8*b,b/2,8,range(48),.70,harm=True)
    return T_.mix()
