# Трещины и кракелюр на кукольных лицах, как на рендерах с концерта. python3 cracks.py clown host   (после maxhead.py; исходники лежат рядом в tex_*_0.jpg)
import sys,os,shutil,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,zoom
W,H=2304,1664
def walk(d,p,q,w,rg,dep=0,wob=.30):   # ломаная от p к q с ветками
    p=np.array(p,float)*[W,H]; q=np.array(q,float)*[W,H]; pts=[p]; v=(q-p)/np.linalg.norm(q-p); bend=rg.normal(0,.25)
    while np.linalg.norm(q-pts[-1])>16 and len(pts)<220:
        t=(q-pts[-1])/np.linalg.norm(q-pts[-1]); a=rg.normal(0,wob)+bend*(1-len(pts)/120); v=.55*v+.45*t; v/=np.linalg.norm(v); c,s=np.cos(a),np.sin(a); pts.append(pts[-1]+np.array([v[0]*c-v[1]*s,v[0]*s+v[1]*c])*rg.uniform(6,17))
    n=len(pts)
    for i,(a,b) in enumerate(zip(pts,pts[1:])): d.line([tuple(a),tuple(b)],fill=int(255*min(1,.45+.55*np.sin(np.pi*min(1,(i+4)/n)))),width=max(1,int(round(w*(1-.75*i/n)*rg.uniform(.7,1.3)))))
    if dep<2:
        for i in range(5,n-3):
            if rg.random()<.095: k=(q-p)/np.linalg.norm(q-p); s=rg.choice([-1,1])*rg.uniform(.5,1.2); c_,s_=np.cos(s),np.sin(s); e=pts[i]+np.array([k[0]*c_-k[1]*s_,k[0]*s_+k[1]*c_])*rg.uniform(40,170)/(dep+1); walk(d,pts[i]/[W,H],e/[W,H],w*.55,rg,dep+1,wob)
SEED=dict(
 clown=(7,5,[((.462,.05),(.27,.40)),((.585,.04),(.755,.44)),((.505,.07),(.532,.27)),((.735,.50),(.655,.80)),((.262,.52),(.325,.77)),((.30,.20),(.18,.34)),((.69,.16),(.82,.27)),((.44,.90),(.36,.80)),((.57,.89),(.63,.79))],.95,.55),
 host=(11,3.2,[((.60,.12),(.735,.42)),((.30,.30),(.245,.52)),((.70,.56),(.665,.77))],.62,.20),
 devil=(5,2.2,[((.665,.60),(.640,.72)),((.335,.30),(.318,.40))],.55,.0))
for k in [a for a in sys.argv[1:] if a[0]!='-']:
    sd,w,L,am,cr=SEED[k]; rg=np.random.default_rng(sd)
    for q in 'cr':
        if not os.path.exists(f'tex_{k}_{q}_0.jpg') or os.path.getmtime(f'tex_{k}_{q}_0.jpg')<os.path.getmtime(f'tex_{k}_{q}.jpg')-5 and '--new' in sys.argv: shutil.copy(f'tex_{k}_{q}.jpg',f'tex_{k}_{q}_0.jpg')
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); [walk(d,p,q,w,rg) for p,q in L]
    if k=='clown':   # вертикальные прорези на подбородке, как у клоуна на концерте
        for i in range(-4,5): u=.5+i*.0215; y0=.815+.004*abs(i); d.line([(u*W,y0*H),((u+.001*i)*W,(.872-.0035*i*i)*H)],fill=190,width=4)
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
    # кракелюр: границы ячеек, пятнами
    s=np.array([rg.uniform(0,W,5200),rg.uniform(0,H,5200)]).T; yy,xx=np.mgrid[0:H:2,0:W:2]; dd,_=cKDTree(s).query(np.stack([xx.ravel(),yy.ravel()],-1),k=2); e=np.clip(1-(dd[:,1]-dd[:,0])/2.6,0,1).reshape(xx.shape); n=gaussian_filter(rg.normal(0,1,xx.shape),38); n=np.clip((n/n.std()+.1)*.9,0,1); e=zoom((e*n).astype(np.float32),2,order=1)[:H,:W]*cr
    v,u=np.mgrid[0:H,0:W].astype(np.float32); u/=W; v/=H; free=1-np.clip(1.6*np.exp(-(((np.abs(u-.5)-.112)/.052)**2+((v-.475)/.050)**2)**2),0,1); free*=1-np.clip(1.6*np.exp(-(((u-.5)/.125)**2+((v-.745)/.050)**2)**2),0,1); m=m*free*am; e=e*free
    c=np.asarray(Image.open(f'tex_{k}_c_0.jpg'),np.float32); r=np.asarray(Image.open(f'tex_{k}_r_0.jpg'),np.float32).copy(); hi=np.roll(np.roll(m,2,0),2,1)*(1-m); dk=np.array([26,16,13] if k!='devil' else [14,2,3],np.float32); a=np.clip(m+.55*e,0,1)[...,None]
    c=c*(1-a)+dk*a; c=c+hi[...,None]*np.array([26,24,22]); r[...,0]=np.clip(r[...,0]+m*70,0,255); r[...,2]=np.clip(r[...,2]-m*120-e*40+hi*35,0,255)
    Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(f'tex_{k}_c.jpg',quality=92); Image.fromarray(np.clip(r,0,255).astype(np.uint8)).save(f'tex_{k}_r.jpg',quality=92); print(k)
