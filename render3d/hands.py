# Кисть куклы по частям: ладонь и 14 фаланг, каждая вокруг своего сустава. Пальцы сгибаются плавно, а не подменой сетки.
from sdf import *; from scipy.ndimage import map_coordinates,gaussian_filter
H=.0036; LEN=[.075,.055,.045]; SC=[1,1.10,1.02,.80]; RAD=[.0250,.0232,.0210]; TH=[(.075,.0300),(.060,.0252)]
def wood(d,lo,v,seed,h):   # цвет дерева, грязь в пропилах
    vi=((v-np.array(lo))/h).T; n1=noise(v.T,5,3+seed); g=np.sin(v.T[2]*150+noise(v.T,6,8+seed)*5+v.T[0]*90); c=np.tile(np.array([.64,.43,.32],F)[:,None],(1,len(v))); c*=1-.26*sm(-.1,.7,n1); c*=1-.16*sm(.55,.95,g); w=sm(.1,.7,noise(v.T,9,12+seed))*.30; c=c*(1-w)+np.array([.78,.66,.56],F)[:,None]*w
    k=np.clip(map_coordinates(d-gaussian_filter(d,2.8),vi,order=1)/.004,0,1); c*=1-.8*k; return c,.30+.25*k
def pack(n,d,lo,seed,joint=None,h=H):
    v,f=mesh(d,lo,h); c,r=wood(d,lo,v,seed,h)
    if joint is not None: j=sm(.0012,-.0012,joint(v.T)); c=c*(1-j)+np.array([.07,.045,.035],F)[:,None]*j
    return {f'hand_{n}_v':v,f'hand_{n}_f':f,f'hand_{n}_c':np.concatenate([c.T,r[:,None],np.zeros((len(v),1))],1).astype(F)}
def palm():
    lo=(-.13,-.09,-.06); hi=(.13,.09,.24); p=grid(lo,hi,H); d=box(p,(0,0,.105),(.084,.034,.085),.034); d=su(d,cap(p,(0,0,-.03),(0,0,.03),.050,.055),.05); d=su(d,ell(p,(-.055,-.022,.075),(.035,.032,.06)),.02)
    for u in (-.043,.0,.043): d=ss(d,np.maximum(np.abs(p[0]-u*(.75+p[2]*1.6))-.0026,np.maximum(np.abs(d)-.010,-(p[2]-.03))),.004)
    d=ss(d,np.maximum(np.abs(p[2]-.028)-.0026,np.abs(d)-.010),.004)
    for i in range(4): d=ss(d,sph(p,(-.0645+i*.043,0,.186-.012*abs(i-1.3)),.0238),.004)
    d=ss(d,sph(p,(-.074,-.012,.055),.0268),.004); return pack('palm',d,lo,0)
def phal(q,s,thumb=False,h=.0027):   # вдоль z от сустава, шар сустава в начале
    l,r=TH[q] if thumb else (LEN[q]*s,RAD[q]*(.92 if s<.9 else 1)); last=q==(1 if thumb else 2); lo=(-.037,-.037,-.034); hi=(.037,.037,l+.038); p=grid(lo,hi,h)*np.array([1,-1,1],F).reshape(3,1,1,1); R=.0224 if (q==0 and not thumb) else .0246 if q==0 else r*.84
    a=r*.99; b=r*(.86 if last else .93); s2=cap(p,(0,0,.0),(0,0,l),a,b); s2=su(s2,ell(p,(0,.002,l*.16),(r*1.10,r*1.06,r*.8)),.006); s2=ss(s2,ell(p,(0,r*.9,l*.55),(r*.9,r*.35,l*.42)),.010)   # подушечка чуть вогнута
    s2=np.maximum(s2,.0055-p[2]); s2=s2 if last else np.maximum(s2,p[2]-l+.0055)
    if not last: s2=ss(s2,sph(p,(0,0,l),r*.90),.003)
    if last: nl=ell(p,(0,-b*.80,l+.004),(b*.66,b*.42,.0165)); s2=su(s2,nl,.0022); s2=ss(s2,np.maximum(np.abs(ell(p,(0,-b*.8,l+.004),(b*.74,b*.62,.0190)))-.0012,np.abs(s2)-.0035),.0015)   # ноготь
    for z in ((.32,.40) if q==0 else ()): s2=ss(s2,np.maximum(np.abs(p[2]-l*z)-.0010,np.abs(s2)-.003),.0015)
    j=sph(p,(0,0,0),R); pin=np.maximum(np.hypot(p[1],p[2])-.0062,np.abs(p[0])-R-.0016); d=np.minimum(np.minimum(s2,j),pin); return pack(('t' if thumb else 'f%d_'%round(s*100))+str(q),d,lo,q+int(s*50),lambda v:np.minimum(sph(v,(0,0,0),R),0*v[0]+1)-.0008,h)
if __name__=='__main__':
    from pack import q8; z={k:v for k,v in dict(np.load('body.npz')).items() if not k.startswith('hand_')}; Q=palm(); [Q.update(phal(q,s)) for s in SC for q in range(3)]; [Q.update(phal(q,1,True)) for q in (0,1)]; z.update(q8(Q)); np.savez_compressed('body.npz',**z); print({k:len(v) for k,v in Q.items() if k.endswith('_v')})
