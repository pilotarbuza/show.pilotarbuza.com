from fit import *
z=np.load('s0.npz'); S=.0018; d=z['d']/S; lo=np.array([z['lo'][0]/S,(z['lo'][1]+.345)/S-121.5,(z['lo'][2]-.037)/S+4.5]); h=float(z['H'])/S
m=np.load('m0.npz'); v,cf=run(m['v'],m['f'],(d,lo,h),it=300,lam=40.,blur=4.,lr=2.0,log=50); np.savez('m1.npz',v=v,f=m['f']); np.save('cf1.npy',cf,allow_pickle=True); sheet(v,m['f'],'t1.jpg',extra=[(-2.3,0,0,0),(.6,-.4,0,0)])
