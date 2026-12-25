# Ткань жилета: фиолетовая, парные красные полосы и белые звёзды. python3 tat/vest.py
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
W,H=2000,2740; X,Z=np.meshgrid(np.linspace(-.5,.5,W),np.linspace(.07,-1.30,H)); a=np.abs(X); u=a+.17*Z+.0*X; rg=np.random.default_rng(3); px=.0005
S=lambda d:np.clip(.5-d/(1.6*px),0,1)[...,None]
im=np.ones((H,W,3))*[20,34,122]; red=np.array([226,38,36.]); wh=np.array([246,243,240.])
def put(m,c): global im; im=im*(1-m)+np.array(c)*m
for c0 in (-.165,.005,.175,.345):
    for s,w in ((-.0225,.0150),(.0225,.0150)): put(S(np.abs(u-c0-s)-w),red)
from PIL import ImageDraw
im=np.broadcast_to(im,(H,W,3)); g=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS); dr=ImageDraw.Draw(g)
for k,c0 in enumerate((-.08,.09,.26,.43)):
    for i in range(10):
        z=.03-.158*i-.079*(k%2); x0=c0-.17*z
        if not .02<x0<.50: continue
        for s in (-1,1): ro=rg.uniform(-.3,.3); dr.polygon([((s*x0+(.050 if q%2==0 else .0205)*np.sin(ro+q*np.pi/5)+.5)*W*2,(.07-z-(.050 if q%2==0 else .0205)*np.cos(ro+q*np.pi/5))/1.37*H*2) for q in range(10)],fill=(246,243,240))
im=np.asarray(g.resize((W,H),Image.LANCZOS)).astype(float)
put(S(np.maximum(.425-a-.10*(Z+.6),Z+.42)),red)   # боковая вставка
n=gaussian_filter(rg.normal(0,1,(H,W)),1.2)*5
wv=2.5*np.sin(np.arange(W)*np.pi/2)[None]+2.5*np.sin(np.arange(H)*np.pi/2)[:,None]; im=im+(n+wv)[...,None]
o=np.concatenate([np.clip(im,0,255),np.full((H,W,1),255)],2).astype(np.uint8); Image.fromarray(o).save('/root/quest/show3d/tat/vest.png')
