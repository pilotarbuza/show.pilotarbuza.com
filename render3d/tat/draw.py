# Рисунки татуировок: свои контуры в духе олдскула. python3 draw.py -> chest.png, armL.png, armR.png, neck.png, face.png, hand.png
import math as M, random, subprocess, json
INK='#0d1416'
def P(d,f='none',w=5,s=INK,x=''): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def G(t,b): return f'<g transform="{t}">{b}</g>'
DEF='''<defs>
<radialGradient id="ro" cx=".5" cy=".95" r=".95"><stop offset="0" stop-color="#1c0205"/><stop offset=".42" stop-color="#8e0d18"/><stop offset=".8" stop-color="#e0242f"/><stop offset="1" stop-color="#f4706a"/></radialGradient>
<linearGradient id="fl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#2a0405"/><stop offset=".35" stop-color="#c3141f"/><stop offset=".68" stop-color="#ff7a1c"/><stop offset="1" stop-color="#ffd23c"/></linearGradient>
<linearGradient id="lf" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#06230f"/><stop offset=".5" stop-color="#1f7a35"/><stop offset="1" stop-color="#b9d23c"/></linearGradient>
<radialGradient id="bo" cx=".5" cy=".35" r=".75"><stop offset="0" stop-color="#efe4cd"/><stop offset=".6" stop-color="#a79c8c"/><stop offset="1" stop-color="#2b2a2c"/></radialGradient>
<linearGradient id="pi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd84a"/><stop offset=".6" stop-color="#e5901d"/><stop offset="1" stop-color="#5a2606"/></linearGradient>
<linearGradient id="tq" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6fd6c4"/><stop offset=".6" stop-color="#1b7f80"/><stop offset="1" stop-color="#06272d"/></linearGradient>
<linearGradient id="bl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6db8ec"/><stop offset=".6" stop-color="#1e4fa3"/><stop offset="1" stop-color="#081736"/></linearGradient></defs>'''
def petal(a,r,w,h): # лепесток от центра наружу, с загибом
    return G(f'rotate({a}) translate(0 {-r})',P(f'M{-w*.34} {h*.42}C{-w*1.05} {h*.1} {-w*.85} {-h*.72} {-w*.22} {-h*.62}Q0 {-h*.78} {w*.22} {-h*.62}C{w*.85} {-h*.72} {w*1.05} {h*.1} {w*.34} {h*.42}Z','url(#ro)',5)+P(f'M{-w*.62} {-h*.30}Q{-w*.2} {-h*.46} 0 {-h*.36}Q{w*.3} {-h*.5} {w*.62} {-h*.26}','none',3.4,'#5a0810'))
def rose(x,y,s,a=0):
    b=''.join(petal(a+i*72,50,54,72) for i in range(5))+''.join(petal(a+36+i*72,31,42,58) for i in range(5))+''.join(petal(a+10+i*120,14,32,42) for i in range(3))
    b+=P('M-16 2C-18 -18 14 -22 17 -3C18 13 -9 14 -8 0C-7 -9 7 -9 7 0','#a30f1b',4.4); return G(f'translate({x} {y}) scale({s})',b)
def leaf(x,y,a,s,f='url(#lf)'): return G(f'translate({x} {y}) rotate({a}) scale({s})',P('M0 0C-34 -26 -30 -84 0 -128C30 -84 34 -26 0 0Z',f)+P('M0 -4V-112M0 -30L-17 -50M0 -30L17 -50M0 -56L-16 -76M0 -56L16 -76M0 -82L-9 -96M0 -82L9 -96','none',3))
def palm(x,y,a,s): return G(f'translate({x} {y}) rotate({a}) scale({s})',''.join(G(f'rotate({t}) scale({.55+.45*M.cos(M.radians(t))})',P('M0 0C-16 -34 -13 -92 0 -132C13 -92 16 -34 0 0Z','url(#lf)',5)+P('M0 -8V-112','none',2.6)) for t in (-104,104,-72,72,-37,37,0)))
def flame(x,y,a,s,b=1): return G(f'translate({x} {y}) rotate({a}) scale({s*b} {s})',P('M-24 8C-46 -40 -8 -62 -20 -112C10 -92 14 -70 11 -52C24 -64 26 -84 22 -100C50 -66 42 -20 24 8Z','url(#fl)'))
def skull(x,y,s,eyes='gem',a=0):
    b=P('M0 -118C-66 -118 -100 -78 -96 -26C-95 -2 -88 10 -90 28C-90 44 -66 48 -58 58C-52 70 -54 84 -50 98C-30 112 30 112 50 98C54 84 52 70 58 58C66 48 90 44 90 28C88 10 95 -2 96 -26C100 -78 66 -118 0 -118Z','url(#bo)',6)
    for q in (-1,1):
        b+=G(f'scale({q} 1)',P('M14 -8C16 -34 60 -42 76 -18C84 6 66 28 42 26C24 26 12 12 14 -8Z','#0a0b0d',5)+(P('M46 -24L64 -8L46 14L28 -8ZM28 -8H64M46 -24L38 -8L46 14L54 -8Z','#d8f0f2',2.6) if eyes=='gem' else P('M45 -10m-9 0a9 9 0 1 0 18 0a9 9 0 1 0 -18 0','#d3202a',3))+P('M60 34C74 34 80 30 84 24M22 -50C40 -60 60 -56 72 -44M66 -84C78 -70 84 -56 84 -44','none',3.4)+P('M4 24C10 34 16 40 12 48C8 50 4 46 0 42','#0a0b0d',4))
    b+=P('M-52 62C-30 70 30 70 52 62M-48 82C-28 90 28 90 48 82','none',4)+''.join(P(f'M{i*13-32.5} {63+abs(i-2.5)*-.4}V{102-abs(i-2.5)*1.2}','none',3.4) for i in range(6))+P('M-6 -112C-14 -96 4 -90 -6 -74M8 -72L2 -58','none',3); return G(f'translate({x} {y}) rotate({a}) scale({s})',b)
def wire(pts,k=9): # колючая проволока вдоль ломаной
    d='M'+' '.join(f'{x:.1f} {y:.1f}' for x,y in pts); L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+M.dist(a,b))
    o=P(d,'none',6.5); n=int(L[-1]/46)
    for i in range(1,n):
        t=i*L[-1]/n; j=next(q for q in range(1,len(L)) if L[q]>=t); u=(t-L[j-1])/(L[j]-L[j-1]); x=pts[j-1][0]+(pts[j][0]-pts[j-1][0])*u; y=pts[j-1][1]+(pts[j][1]-pts[j-1][1])*u; a=M.degrees(M.atan2(pts[j][1]-pts[j-1][1],pts[j][0]-pts[j-1][0])); o+=G(f'translate({x:.1f} {y:.1f}) rotate({a:.0f})',P('M-7 -17L7 17M7 -17L-7 17M-10 0H10','none',5.4))
    return o
def pine(x,y,s,a=0):
    b=''.join(leaf(0,-70,t,.62) for t in (-62,62,-32,32,0))+P('M0 -78C48 -78 62 -34 60 10C58 58 34 84 0 84C-34 84 -58 58 -60 10C-62 -34 -48 -78 0 -78Z','url(#pi)',6)+'<clipPath id="pc"><path d="M0 -76C46 -76 60 -34 58 10C56 56 34 82 0 82C-34 82 -56 56 -58 10C-60 -34 -46 -76 0 -76Z"/></clipPath><g clip-path="url(#pc)">'+''.join(P(f'M{i*26-190} -90L{i*26-10} 90M{i*26+10} -90L{i*26-170} 90','none',3.4) for i in range(9))+'</g>'; return G(f'translate({x} {y}) rotate({a}) scale({s})',b)
def drum(x,y,s,a): return G(f'translate({x} {y}) rotate({a}) scale({s})',P('M-70 -36V34C-60 62 60 62 70 34V-36Z','url(#tq)',6)+P('M-70 -30L-46 50L-22 -14L0 57L22 -14L46 50L70 -30','none',4,'#f3e6c4')+P('M-70 -36a70 24 0 1 0 140 0a70 24 0 1 0 -140 0','#f0e2c2',6)+P('M-70 34C-60 62 60 62 70 34','none',9,'#b9232b')+P('M-96 -84L-16 -40M100 -80L18 -38','none',8,'#8a4a1c'))
def lock(x,y,s,t): return G(f'translate({x} {y}) scale({s})',P('M-22 -10V-34C-22 -62 22 -62 22 -34V-10','none',13)+P('M-22 -10V-34C-22 -62 22 -62 22 -34V-10','none',5,'#d8b13c')+P('M-44 -12H44V56H-44Z','url(#tq)',6)+f'<text x="0" y="35" font-family="Oswald" font-size="38" text-anchor="middle" fill="#0d1416">{t}</text>')
def chain(pts,s=1): return ''.join(G(f'translate({x} {y}) rotate({a}) scale({s})',P('M-9 -16C-9 -24 9 -24 9 -16V16C9 24 -9 24 -9 16Z','none',10)+P('M-9 -16C-9 -24 9 -24 9 -16V16C9 24 -9 24 -9 16Z','none',3.6,'#e2b43c')) for x,y,a in pts)
def bottle(x,y,s): return G(f'translate({x} {y}) scale({s})',P('M-13 -150H13V-96C32 -84 34 -66 34 -46V40H-34V-46C-34 -66 -32 -84 -13 -96Z','url(#tq)',6)+P('M-34 -38H34V14H-34Z','#f0e2c2',5)+P('M-15 -164H15V-150H-15Z','#e2b43c',5)+P('M-24 -60C-22 -78 -14 -84 -8 -90','none',4,'#d9fff4')+P('M0 -30L6 -16L21 -15L9 -6L13 8L0 0L-13 8L-9 -6L-21 -15L-6 -16Z','#c3141f',3))
def swallow(x,y,s,a): return G(f'translate({x} {y}) rotate({a}) scale({s})',P('M-6 10C-70 -6 -120 -58 -132 -120C-84 -112 -30 -92 10 -40Z','url(#bl)',6)+P('M20 6C60 -40 116 -64 168 -58C146 -14 96 30 34 34Z','url(#bl)',6)+P('M-36 78L-92 128L-52 116L-58 152L-6 84Z','url(#bl)',6)+P('M-40 84C-22 40 -8 -4 34 -28C50 -42 76 -40 82 -22L104 -12L80 -6C70 34 30 66 -6 90Z','url(#bl)',6)+P('M-8 76C12 52 40 36 62 6C52 0 40 4 32 12C16 34 0 52 -20 78Z','#e8742c',4)+P('M64 -24m-4 0a4 4 0 1 0 8 0a4 4 0 1 0 -8 0',INK,2)+P('M-110 -102L-24 -16M-92 -98L-12 -26M-70 -92L-2 -34M150 -52L50 8M132 -34L44 16','none',3.6))
def dots(n,x0,y0,x1,y1,sd): r=random.Random(sd); return ''.join(P(f'M{r.uniform(x0,x1):.0f} {r.uniform(y0,y1):.0f}h.1','none',r.uniform(5,9)) for _ in range(n))
W={}
# грудь: ширина 2000 = 1.0 в сцене
arc=lambda x0,y0,x1,y1,h,n=16:[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n+h*M.sin(M.pi*i/n)) for i in range(n+1)]
b=wire(arc(1000-430,420,1430,420,-250))+wire(arc(560,430,960,760,150))+wire(arc(1440,430,1040,760,150))
b+=palm(610,560,-118,1.15)+palm(1390,560,118,1.15)+palm(720,350,-34,1.0)+palm(1280,350,34,1.0)
b+=''.join(leaf(x,y,a,1.0) for x,y,a in ((330,330,-92),(360,430,-150),(300,250,-40),(1670,330,92),(1640,430,150),(1700,250,40)))
b+=rose(420,330,1.5,8)+rose(1580,330,1.5,-20)
b+=pine(700,520,1.12,-16)+drum(1310,520,1.15,14)
b+=''.join(flame(1000+q*x,y,q*a,s,q) for q in (-1,1) for x,y,a,s in ((150,470,84,1.35),(158,396,66,1.55),(146,326,48,1.65),(108,280,30,1.6),(58,262,12,1.5)))+bottle(1000,250,.98)
b+=skull(1000,450,1.55)+P('M978 600C970 640 978 676 1000 700C1022 676 1030 640 1022 600Z','url(#ro)',6)+chain([(905,640,-22),(922,682,-26),(946,722,-34),(976,752,-55),(1095,640,22),(1078,682,26),(1054,722,34),(1024,752,55)],1.05)+lock(1000,826,1.12,'ШОУ')
b+=dots(26,560,150,900,300,1)+dots(26,1100,150,1440,300,2); W['chest']=(2000,960,b)
# руки: развёртка 1200 x 1200, ноль угла посередине (перед руки)
b=skull(600,330,1.7,'dot',-6)+rose(420,560,1.35,12)+rose(740,610,1.45,40)+leaf(560,700,190,1.2)+leaf(880,560,110,1.2)+leaf(300,500,-80,1.2)+palm(900,250,40,1.0)+wire(arc(120,820,1080,820,60))+swallow(600,1010,.95,-14)+rose(200,300,1.0,30)+rose(1040,900,.95,3)+leaf(180,420,200,.9)+dots(40,100,60,1100,180,5)+dots(30,150,880,1050,1150,7); W['armL']=(1200,1200,b)
b=swallow(600,430,2.0,8)+rose(640,790,1.35,20)+leaf(780,730,60,1.3)+leaf(500,730,-60,1.3)+leaf(640,960,180,1.3)+palm(420,880,-110,.9)+dots(34,420,900,800,1120,9); W['armR']=(1200,1200,b)
# шея: полоса, два слова по бокам
T=lambda t,x,y,s: f'<text x="{x}" y="{y}" font-family="Oswald" font-weight="700" font-size="{s}" text-anchor="middle" fill="{INK}" stroke="{INK}" stroke-width="3">{t}</text>'
def block(t,x,y,s): # буквы в рваных плашках, часть вывороткой
    o=''; w=s*.62
    for i,c in enumerate(t):
        X=x+(i-(len(t)-1)/2)*w*1.12; r=random.Random(i*7+len(t)); a=r.uniform(-5,5)
        if i%2: o+=G(f'translate({X} {y}) rotate({a:.1f})',P(f'M{-w*.5} {-s*.52}L{w*.46} {-s*.56}L{w*.5} {s*.5}L{-w*.48} {s*.54}Z',INK,3)+f'<text x="0" y="{s*.37}" font-family="Oswald" font-size="{s}" text-anchor="middle" fill="#d9cdb8">{c}</text>')
        else: o+=G(f'translate({X} {y}) rotate({a:.1f})',f'<text x="0" y="{s*.37}" font-family="Oswald" font-weight="700" font-size="{s*1.08}" text-anchor="middle" fill="{INK}" stroke="{INK}" stroke-width="4">{c}</text>')
    return o
W['neck']=(1600,320,block('МОРГЕН',480,165,112)+block('ЛЭНД',1100,165,140))
# лицо: 1000 x 1000 = кадр ±.5 по x, z от 0 до 1 (в координатах головы)
six='M34 -78C-4 -70 -26 -34 -26 0C-26 30 -8 44 8 44C30 44 38 24 38 8C38 -14 22 -26 6 -22C-4 -20 -10 -12 -12 -4C-10 -36 8 -56 40 -66ZM6 -8C16 -8 20 0 20 10C20 22 14 30 6 30C-4 30 -8 18 -8 8C-8 -2 -2 -8 6 -8ZM-26 0L-38 -6L-27 10ZM38 8L50 4L39 20Z'
six='M12 44L30 26L30 106L46 120L32 136L12 116Z M30 26L54 2L84 18L74 36L52 24L30 46Z M36 66L62 50L86 68L86 112L58 140L32 136L46 120L56 126L66 114L66 78L56 70L36 84Z M2 40L14 30L12 44Z M84 18L92 8L88 24Z M4 122L12 112L16 124Z'     # ломаная готическая шестёрка
def num(x,y,s,a): return G(f'translate({x} {y}) rotate({a}) scale({s})',''.join(G(f'translate({i*90-135} {[-70,-64,-73][i]})',f'<path d="{six}" fill="{INK}" fill-rule="evenodd" stroke="{INK}" stroke-width="3"/>') for i in range(3)))
note=P('M-20 44a17 13 -20 1 1 -6 -14V-56L40 -70V28a17 13 -20 1 1 -6 -14V-44L-20 -32Z',INK,3)
star=P('M4 -92L20 -34L74 -52L42 -6L80 40L22 28L2 92L-14 32L-72 50L-38 4L-70 -44L-14 -30Z','none',9)+P('M4 -40L10 -10L38 -12L18 6L24 30L4 16L-16 30L-10 4L-30 -12L-4 -10Z','none',7)
json.dump(dict(six=1),open('/dev/null','w'))
def face(num_at,note_at,star_at): return num(*num_at)+G('translate(%g %g) rotate(%g) scale(%g)'%note_at,note)+G('translate(%g %g) rotate(%g) scale(%g)'%star_at,star)
W['face']=(1000,1000,face((716,318,.50,5),(284,232,-6,.62),(216,548,6,.86)))
W['face2']=(1000,1000,face((716,318,.50,5),(396,258,-6,.50),(216,548,6,.86)))   # у клоуна нота ниже шва
W['hand']=(600,600,rose(300,300,1.5,10)+leaf(300,450,180,1.0)+leaf(170,250,-60,1.0)+leaf(430,250,60,1.0))
if __name__=='__main__':
    import base64; F=base64.b64encode(open('../oswald.ttf','rb').read()).decode()
    open('/tmp/tat.html','w').write(f'<style>@font-face{{font-family:Oswald;src:url(data:font/ttf;base64,{F})}}*{{margin:0}}svg{{display:block}}</style>'+''.join(f'<svg id="{k}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{DEF}{b}</svg>' for k,(w,h,b) in W.items()))
    open('/tmp/tat.mjs','w').write('''import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/')('playwright'); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 2000, height: 1000 } }); await p.goto('file:///tmp/tat.html'); await p.evaluate(() => document.fonts.ready); for (const k of ['chest','armL','armR','neck','face','face2','hand']) await p.locator('#' + k).screenshot({ path: process.argv[2] + k + '.png', omitBackground: true }); await b.close();''')
    subprocess.run(['node','/tmp/tat.mjs','./'],check=True)
