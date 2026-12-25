# точки лица на новой поверхности (для глаз, губ, бровей и мимики) + поле расстояний на рабочей сетке
import sys; from core import *; from remesh import *; from scipy.ndimage import map_coordinates; sys.path.insert(0,'/root/quest/show3d')
S=.0018; U=lambda w: np.stack([w[...,0]*S,(w[...,1]+121.5)*S-.345,(w[...,2]-4.5)*S+.037],-1)
src=sys.argv[1]; m=np.load(src); v,f=m['v'].astype(float),m['f']; H=.0048/S
LO=np.array([-.48,-.48,-.58]); HI=np.array([.48,.60,.62]); iv=lambda u: np.stack([u[...,0]/S,(u[...,1]+.345)/S-121.5,(u[...,2]-.037)/S+4.5],-1)
d,lo,h=tosdf(v,f,H,iv(LO),iv(HI)+.01); d=.5*(d+d[::-1]) if d.shape[0]%2 else d; np.savez_compressed('/root/quest/show3d/skull.npz',d=np.clip(d*S,-.2,.2).astype(np.float16),h=.0048); print(d.shape)
def onsurf(p2):   # точка картинки анфас -> точка на поверхности
    R,c=CAM[2]; X=[]
    for u,w in p2:
        t=np.linspace(-190,150,1400); q=np.stack([(u-c[0])*(D+t)/D,t,-(w-c[1])*(D+t)/D],-1)@R; s=map_coordinates(d,((q-lo)/h).T,order=1,mode='nearest'); i=np.where(s<0)[0]; X.append(q[i[0]] if len(i) else q[600])
    return np.array(X)
L=np.load('l2.npy'); c0=991.9; m_=lambda pts: [(2*c0-x,y) for x,y in pts]
import maxhead as M
def setr(ids,pts): 
    for i,p in zip(ids,pts): L[i,:2]=p
res=lambda pts,n: (lambda p,s: np.stack([np.interp(np.linspace(0,s[-1],n),s,p[:,k]) for k in (0,1)],-1))(np.array(pts,float),np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.array(pts,float),axis=0),axis=1))]))
# веки: левый от зрителя глаз (x<0), наружный угол -> внутренний
up=[(876,372),(884,364.5),(897,358.5),(912,356),(926,358),(937,365.5),(945,374),(950,382)]; lw=[(950,382),(941,384),(930,383),(915,384),(900,384),(888,380),(876,372)]
R_=M.EYE_R; setr(R_[:9],res(up,9)); setr(R_[8:]+[R_[0]],res(lw,9)); L_=M.EYE_L; setr(L_[:9],res(m_(up),9)); setr(L_[8:]+[L_[0]],res(m_(lw),9))
bu=[(863,327.5),(880,328),(900,331),(925,339),(955,356)]; bl=[(867,342),(885,344),(903,346.5),(930,352),(957,358)]
setr(M.BR[0],bu); setr(M.BRB[0],bl); setr(M.BR[1],m_(bu)); setr(M.BRB[1],m_(bl))
half=lambda pts: pts+[(2*c0-x,y) for x,y in pts[:-1][::-1]]   # от угла к середине, затем зеркально
setr(M.LIPS_UP,res(half([(921,537),(940,537),(960,536),(977,534),(992,537.5)]),11)); setr(M.IN_UP,res(half([(924,538),(945,541),(965,542),(980,544),(992,546)]),11)); setr(M.IN_LO,res(half([(924,538.6),(945,541.8),(965,542.8),(980,544.8),(992,546.8)]),11)); setr(M.LIPS_LO,res(half([(921,538),(933,549),(950,559),(970,565),(992,567)]),11))
P=onsurf(L[:,:2]); from scipy.spatial import cKDTree; q=P*[-1,1,1]; _,i=cKDTree(q).query(P); P2=.5*(P+q[i]); keep=np.zeros(468,bool); keep[M.LIPS+M.EYE_R+M.EYE_L]=1; P=np.where(keep[:,None],P,P2); np.save('/root/quest/show3d/lm468.npy',U(P)); print('нос',U(P[4]),'глаз',U(P[M.EYE_R].mean(0)),'угол рта',U(P[61]))
e=np.load('eye.npz'); print('яблоко',U(e['EC']),e['ER']*S)
