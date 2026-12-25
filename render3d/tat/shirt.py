# ткань рубашки: своя картина с пальмами, домиками, волнами и солнцем
from PIL import Image,ImageDraw,ImageFont
import numpy as np, math
W=2600; H=2900; g=np.random.default_rng(6); im=Image.new('RGB',(W,H)); a=np.zeros((H,W,3),np.uint8)
y=np.linspace(0,1,H)[:,None]; sky=np.array([28,150,190])*(1-y)+np.array([120,205,215])*y; a[:]=sky[:,None].reshape(H,1,3); im=Image.fromarray(a); d=ImageDraw.Draw(im)
def blob(x,y,r,c,n=9,k=.25): d.polygon([(x+r*(1+k*math.sin(i*2.7+x))*math.cos(i/ (n*3)*2*math.pi),y+r*.6*(1+k*math.sin(i*1.9+y))*math.sin(i/(n*3)*2*math.pi)) for i in range(n*3)],fill=c)
def hill(y0,amp,c,s): p=[(x,y0+amp*math.sin(x/ (190+40*s)+s)+amp*.5*math.sin(x/83+s*2)) for x in range(0,W+20,20)]; d.polygon(p+[(W,H),(0,H)],fill=c)
def palm(x,y,h,c1,c2,l):
    tx=x+l*h*.22; 
    for i in range(26): t=i/25; X=x+(tx-x)*t**1.6; Y=y-h*t; w=h*.045*(1.3-.6*t); d.ellipse([X-w,Y-w*.9,X+w,Y+w*.9],fill=c1 if i%2 else tuple(int(v*.75) for v in c1))
    for k in range(9):
        a=-math.pi*.98+k*math.pi*1.02/8-.04; L=h*(.42+.08*math.sin(k*2)); P=[]; cx,cy=tx,y-h; dx,dy=math.cos(a),math.sin(a)
        for i in range(15): P.append((cx,cy)); dy+=.13; n=math.hypot(dx,dy); dx/=n; dy/=n; cx+=dx*L/14; cy+=dy*L/14
        for i in range(1,14):
            px,py=P[i]; qx,qy=P[i-1]; nx,ny=-(py-qy),px-qx; n=math.hypot(nx,ny)+1e-6; w=L*.24*math.sin(math.pi*min(1,i/14+.08)); 
            for s in (-1,1): d.polygon([(qx,qy),(px,py),(px+nx/n*s*w+(px-qx)*1.2,py+ny/n*s*w+(py-qy)*1.2+w*.35)],fill=c2 if (i+k)%2 else tuple(int(v*.72) for v in c2))
def house(x,y,w,h,c,r):
    d.rectangle([x,y-h,x+w,y],fill=c); d.rectangle([x+w*.72,y-h,x+w,y],fill=tuple(int(v*.78) for v in c)); d.polygon([(x-w*.08,y-h),(x+w*1.08,y-h),(x+w*.86,y-h-w*.28),(x+w*.14,y-h-w*.28)],fill=r)
    n=max(2,int(h/ (w*.34)))
    for i in range(n):
        for j in range(3): X=x+w*(.12+.29*j); Y=y-h+h*(i+.25)/n; d.rounded_rectangle([X,Y,X+w*.15,Y+h/n*.55],radius=int(w*.07),fill=(38,58,92)); d.line([X-3,Y+h/n*.6,X+w*.15+3,Y+h/n*.6],fill=(250,240,220),width=7)
for i in range(9): blob(g.integers(0,W),g.integers(60,900),g.integers(90,190),(236,246,244))
for x,yy,r in ((520,430,170),(2020,560,190)):
    for k in range(18): b=k/18*2*math.pi; d.polygon([(x+r*1.12*math.cos(b-.10),yy+r*1.12*math.sin(b-.10)),(x+r*1.12*math.cos(b+.10),yy+r*1.12*math.sin(b+.10)),(x+r*1.7*math.cos(b),yy+r*1.7*math.sin(b))],fill=(252,150,40))
    d.ellipse([x-r,yy-r,x+r,yy+r],fill=(255,205,60)); d.ellipse([x-r*.55,yy-r*.28,x-r*.28,yy],fill=(60,30,20)); d.ellipse([x+r*.28,yy-r*.28,x+r*.55,yy],fill=(60,30,20)); d.arc([x-r*.5,yy-r*.35,x+r*.5,yy+r*.55],20,160,fill=(170,30,30),width=20)
hill(980,70,(24,120,90),1); hill(1120,60,(40,150,84),2)
for i,(x,w,h) in enumerate(((60,230,420),(330,200,560),(560,260,360),(1540,240,520),(1810,210,380),(2060,270,600),(2360,200,420))): house(x,1420,w,h,[(244,150,150),(250,214,110),(240,120,70),(246,238,214),(180,90,150),(250,170,80),(236,90,100)][i],[(170,50,40),(30,110,120),(120,40,60)][i%3])
hill(1430,40,(60,170,90),3); hill(1560,55,(20,96,72),4)
for i in range(8): palm(120+i*340+g.integers(-50,50),1640+g.integers(-40,60),g.integers(420,640),(120,74,44),[(18,92,60),(10,64,80),(46,130,60)][i%3],1 if i%2 else -1)
for r in range(12):
    y0=1740+r*62; c=[(16,82,150),(28,120,186),(70,176,206),(238,250,248)][r%4]
    for x in range(-60,W+80,118): X=x+(r%2)*59; d.pieslice([X-70,y0-60,X+70,y0+90],180,360,fill=c); d.arc([X-46,y0-34,X+46,y0+60],180,360,fill=(238,250,248),width=8)
d.rectangle([0,2440,W,H],fill=(240,202,130))
for i in range(11): house(20+i*250,2700+int(40*math.sin(i*2)),190,int(180+120*abs(math.sin(i*1.7))),[(250,130,140),(255,220,120),(130,190,200),(245,160,90)][i%4],(150,40,50))
for i in range(10): palm(140+i*270,2890,300,(130,84,50),[(20,110,66),(12,74,96)][i%2],1 if i%2 else -1)
for i in range(26):   # лимоны и цветы россыпью
    x,yy=g.integers(40,W-40),g.integers(980,2880); r=g.integers(34,54)
    if i%2: d.ellipse([x-r*1.3,yy-r*.85,x+r*1.3,yy+r*.85],fill=(255,222,60)); d.polygon([(x+r*1.2,yy-14),(x+r*1.7,yy),(x+r*1.2,yy+14)],fill=(255,222,60)); d.ellipse([x-r*.7,yy-r*.5,x-r*.1,yy-r*.2],fill=(255,244,170))
    else:
        for k in range(5): b=k/5*2*math.pi; d.ellipse([x+r*math.cos(b)-r*.75,yy+r*math.sin(b)-r*.75,x+r*math.cos(b)+r*.75,yy+r*math.sin(b)+r*.75],fill=(230,40,80))
        d.ellipse([x-r*.4,yy-r*.4,x+r*.4,yy+r*.4],fill=(255,210,70))
f=ImageFont.truetype('/root/quest/show3d/oswald.ttf',250)
im.resize((1300,1450),3).convert('RGBA').save('/root/quest/show3d/tat/shirtb.png')   # спина и рукава без букв: спереди они читались бы задом наперёд
for x,yy,t,c in ((560,980,'МОРГЕН',(255,196,30)),(1560,1010,'ЛЭНД',(250,240,220))): 
    for dx in (-10,10): 
        for dy in (-10,10): d.text((x+dx,yy+dy-300),t,font=f,fill=(16,40,80))
    d.text((x,yy-300),t,font=f,fill=c)
im=im.resize((1300,1450),3).convert('RGBA'); im.save('/root/quest/show3d/tat/shirt.png'); im.convert('RGB').resize((520,580)).save('/tmp/sh.jpg')
