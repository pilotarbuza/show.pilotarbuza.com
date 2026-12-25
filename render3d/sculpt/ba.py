import numpy as np
from scipy.optimize import least_squares
# имя: (фас слева от зрителя-зеркало, фас, профиль, три четверти)
T=dict(nasion=((992,385),(803,385),None),nunder=((992,505),(795,501),(850,505)),stom=((992,546),(822,545),(875,546)),
mouthc=((1062,537),(866,540),(950,538)),incan=((1036,382),None,(918,381)),outcan=((1105,370),(866,374),(980,370)),ala=((1049,472),(837,478),(920,470)),alat=((1040,455),(827,457),(905,452)),
nost=((1040,487),(836,490),(912,487)),brow=((1119,330),(832,330),(969,327)),tr1=((1126,330),(842,329),(981,327)),tr2=((1136,343),(858,342),(999,340)),
s1=((1098,319),(812,322),(938,318)),s2=((1120,320),(834,321),(970,318)),s3=((1134,323),(860,324),(1001,322)),iris=((1070,380),(840,383),(939,380)),
soul=((990,596),(845,590),(886,595)),ring=((1178,436.5),(1086,430),(1193,434)),eartop=((1201,312),(1112.5,298),(1234,305)),lobe=((1183,449),(1087,446),(1192,447.5)),
hc1=((1135,222),(891,222),(1027,222)),hc2=((1117.5,186),(878,179),(1009,179)))
M=dict(incan=(948,383),outcan=(878,371),ala=(936,473),mouthc=(921,537),brow=(864,330),alat=(944,455))
n=list(T); mid={'nasion','nunder','stom','soul'}
def R(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    return np.array([[cr,0,-sr],[0,1,0],[sr,0,cr]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])
def cam(X,c,D):   # мир: x вправо, y вглубь, z вверх
    q=X@R(*c[:3]).T; k=D/(D+q[:,1]); return np.stack([c[3]+q[:,0]*k,c[4]-q[:,2]*k],-1)
def unp(v): D=v[0]*1000; C=v[1:16].reshape(3,5)*np.array([1,1,1,1000,1000]); X=v[16:].reshape(-1,3)*100; return D,C,X
def res(v):
    D,C,X=unp(v); r=[]
    for k,i in zip(range(3),(0,1,2)):
        q=cam(X,C[k],D)
        for j,m in enumerate(n):
            if T[m][i] is not None: r+=list(q[j]-np.array(T[m][i]))
    q=cam(X*[-1,1,1],C[0],D)
    for m,p in M.items(): r+=list(q[n.index(m)]-np.array(p))
    r+=[X[n.index(m),0]*2 for m in mid]; r+=[(C[1,0]+np.pi/2)*300,C[0,1]*30,(D-3000)/2000, C[:,2][0]*50]+list((C[:,3]/1000-np.array([.991,1.016,1.03]))*30)+list((C[:,4]-372)*.03)+list(X.mean(0)[1:]*.0)+list((C[:,1]-0)*20)+list(C[:,2]*60)
    return np.array(r)
v0=[3.]+[0,0,0,.991,.372]+[-1.57,0,0,1.016,.372]+[-.8,0,0,1.03,.372]; X0=[]
for m in n: f,p,q=T[m]; X0+=[(f[0]-991)/100,((p[0] if p else 830)-1016)/100,-(f[1]-372)/100]
s=least_squares(res,np.array(v0+X0),loss='soft_l1',f_scale=1.5); D,C,X=unp(s.x); print('D',D.round()); print(C.round(3))
for k in range(3):
    q=cam(X,C[k],D); print(k,{m:(q[j]-np.array(T[m][k])).round(1).tolist() for j,m in enumerate(n) if T[m][k] is not None})
np.savez('cam.npz',D=D,C=C,X=X,n=np.array(n)); print({m:X[j].round().tolist() for j,m in enumerate(n)})
