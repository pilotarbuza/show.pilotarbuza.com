# ухо: рельеф в плоскости профиля (координаты картинки), толщина, наклон к голове
import numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,map_coordinates
from scipy.interpolate import splprep,splev
X0,Y0,W,Hh,Q=1050,275,130,190,4
def P_(pts,close=False,n=300): p=np.array(pts,float); t,_=splprep(p.T,s=0,per=close,k=3); return np.stack(splev(np.linspace(0,1,n),t),-1)
def fill(pts): im=Image.new('L',(W*Q,Hh*Q),0); ImageDraw.Draw(im).polygon([((x-X0)*Q,(y-Y0)*Q) for x,y in pts],fill=1); return np.asarray(im)>0
gx,gy=np.meshgrid(X0+(np.arange(W*Q)+.5)/Q,Y0+(np.arange(Hh*Q)+.5)/Q)
def near(pts,vals):   # расстояние до линии и значение вдоль неё
    from scipy.spatial import cKDTree; p=P_(pts); d,i=cKDTree(p).query(np.stack([gx.ravel(),gy.ravel()],-1)); return d.reshape(gx.shape),np.interp(i/299,np.linspace(0,1,len(vals)),vals).reshape(gx.shape)
OUT=[(1080,325),(1084,314),(1090,306),(1099,300),(1110,297.5),(1122,299),(1133,305),(1142,314),(1149,326),(1153,340),(1153.5,356),(1151.5,372),(1147,386),(1140,398),(1130,411),(1118,423),(1107,432),(1096,441),(1087,445.5),(1079,442),(1074.5,432),(1072.5,420),(1072,406),(1074,392),(1077,378),(1079,364),(1079,350),(1078.5,337)]
o=P_(OUT,True); ins=fill(o); sd=np.where(ins,-edt(ins),edt(~ins))/Q
base=181+.60*(gx-1080)+.22*np.maximum(0,340-gy)+.10*np.maximum(0,gy-390)*np.clip((1110-gx)/40,0,1); base=np.where(gy>385,base+(gy-385)*.10,base); base=np.minimum(base,224+.0*gx); base=gf(base,6*Q)
rim,rv=near([(1108,369),(1102,361),(1096,351),(1089.5,338),(1087.5,322),(1094,309.5),(1107,303),(1121,304),(1133,311),(1141,323),(1145.5,338),(1146.5,356),(1143.5,373),(1137,388),(1128,400)],[2.,5,6.5,6.5,6.,5.5,5,4,1.5]); rw,_=near([(1108,369),(1102,361),(1096,351),(1089.5,338),(1087.5,322),(1094,309.5),(1107,303),(1121,304),(1133,311),(1141,323),(1145.5,338),(1146.5,356),(1143.5,373),(1137,388),(1128,400)],[1])
h=np.zeros_like(gx)
anti,av=near([(1099,337),(1110,341),(1119,347),(1126,358),(1128.5,370),(1124,383),(1115,394),(1103,400),(1092,404.5)],[1.5,2.5,3.5,5,5.5,5,4,4,2]); h=np.maximum(h,av*np.exp(-(anti/5.0)**2))
sup,sv=near([(1127,358),(1128,342),(1124,327),(1115,315)],[5,4,2.5,.5]); h=np.maximum(h,sv*np.exp(-(sup/6.)**2))
con=gf(fill(P_([(1098,341.5),(1111,346),(1119.5,353),(1124,366),(1121,380),(1111,391),(1099,397),(1088,403),(1083.5,402),(1086,394),(1092.5,386),(1093.5,375),(1096,367),(1100,360),(1096,349)],True)).astype(float),1.6*Q); h=h*(1-con)-15*con
cr,cv=near([(1097,352),(1102,361),(1109,367.5),(1119,372)],[14,13,10,3]); h=h+cv*np.exp(-(cr/4.6)**2)*np.clip(con*1.3,0,1)
tri=gf(fill(P_([(1096,333),(1099,322),(1108,318),(1117,327),(1121,339),(1119,344),(1106,338)],True)).astype(float),2.2*Q); h=h-6*tri
sca=gf(fill(P_([(1100,312),(1112,308.5),(1124,311),(1133,320),(1137.5,335),(1138,356),(1134.5,374),(1131,372),(1133,355),(1132,336),(1126,321),(1113,314)],True)).astype(float),1.7*Q); h=h-4.5*sca
h=np.maximum(h,rv*np.exp(-(np.maximum(rim-2.6,0)/2.2)**2)+np.where(rim<9,-7*(1-np.exp(-(np.maximum(rim-2.6,0)/2.2)**2)),-99))*(rim<9)+h*(rim>=9)
tr=np.exp(-(((gx-1087)*.95+(gy-377)*.22)/6.5)**2-((gy-377)/14)**2); h=h+7*tr*(1-con); lob=np.exp(-((gx-1089)/14)**2-((gy-428)/18)**2); h=h+4*lob
h=gf(h,.8*Q); front=base+h; edge=np.clip(-sd/5.5,0,1); front=front-6*(1-np.sqrt(np.clip(1-(1-edge)**2,0,1))); thick=6+5*np.clip(-sd/14,0,1); back=gf(base,3*Q)-thick-3
def sdf(X,Y,Z,D,cam):   # поле в координатах куклы (точки сетки), только правая половина и зеркало
    P=np.stack([np.abs(X).ravel(),Y.ravel(),Z.ravel()],-1); q=P@cam[0].T; k=D/(D+q[:,1]); u=(cam[1][0]+q[:,0]*k-X0)*Q-.5; v=(cam[1][1]-q[:,2]*k-Y0)*Q-.5; s=lambda a,c: map_coordinates(a,[v,u],order=1,mode='nearest').reshape(X.shape)
    f,b,e=s(front,0),s(back,0),s(sd,0); x=np.abs(X); gyf,gxf=np.gradient(front,1/Q); sl=np.sqrt(1+np.minimum(gxf**2+gyf**2,6)); return np.maximum(np.maximum((x-f)/s(sl,0),(b-x)),e)
if __name__=='__main__':
    Image.fromarray(((front-front.min())/(front.max()-front.min())*255*(ins|1)).astype(np.uint8)).save('ear.png')
