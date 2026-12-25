import sys,os; sys.path.insert(0,'/root/quest/show3d'); os.chdir('/root/quest/show3d'); import numpy as np, maxhead as M
from sdf import *
S=.0018; H=.0108; LO=(-.50,-.48,-.86); HI=(.50,.80,.62)
P=M.landmarks(); ok=M.skin(P); c,ax=M.surf(P[ok],M.LO,M.HI,.014); p=grid(LO,HI,H); q=np.stack([np.clip(p[i],M.LO[i],M.HI[i]) for i in range(3)]); x,y,z=q; m=M.mir(q)
d=M.up(c,ax,M.square(q,c,ax))+L(p-q); x,y,z=p; m=M.mir(p)
src=open('maxhead.py').read(); a=src.index("    a_=(m[0]-.351)"); b=src.index("    r=lambda c,w:"); exec(__import__('textwrap').dedent(src[a:b]))
# шея: наклонный столб за челюстью
Yp=lambda px:(px-774)*S+M.NY
a=np.array([0,Yp(1140),M.zf(500)]); b=np.array([0,Yp(1200),M.zf(800)]); t=np.clip((z-a[2])/(b[2]-a[2]),-.3,1.3); cy=a[1]+(b[1]-a[1])*t; ry=np.interp(t,[0,.55,1],[112*S,122*S,135*S]); rx=np.interp(t,[0,.55,1],[118*S,116*S,124*S]); n=(np.hypot(x/rx,(y-cy)/ry)-1)*np.minimum(rx,ry); n=np.maximum(n,z-M.zf(440)); n=np.maximum(n,M.zf(800)-z)
low=np.maximum(d,-(z-M.zf(640))-9)   # голова как есть
back=np.maximum(d,y-Yp(1120)); cut=sm(M.zf(470),M.zf(560),z)   # круглый низ затылка убрать: там шея
d2=d+.30*np.maximum(0,sm(Yp(1085),Yp(1130),y)*cut); k_=.022+.05*sm(Yp(1060),Yp(1120),y)*sm(M.zf(640),M.zf(560),z); d=su(d2,n,k_)
np.savez('/tmp/fit/s0.npz',d=d.astype(F),lo=np.array(LO),H=H)
v,f=mesh(d.astype(F),LO,H); w=np.stack([v[:,0]/S,(v[:,1]-M.NY)/S-121.5,(v[:,2]-.037)/S+4.5],-1); np.savez('/tmp/fit/m0.npz',v=w,f=f); print(v.shape,f.shape,w.min(0),w.max(0))
