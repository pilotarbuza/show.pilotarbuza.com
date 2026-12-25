import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening,binary_fill_holes,label,gaussian_filter
out={}
for i in (2,6,1):
    a=np.asarray(Image.open(f'/tmp/ref/{i}.png').convert('RGB')).astype(float); m=(a[...,0]-a[...,2]*.5-a[...,1]*.5)<9; m[:,:600]=0; m[:,1400:]=0; m=binary_opening(m,iterations=2); l,n=label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1; m=binary_fill_holes(m); out[f'm{i}']=m; out[f'g{i}']=(a.mean(-1)/255).astype(np.float32); print(i,m.sum(),np.where(m.any(1))[0][[0,-1]],np.where(m.any(0))[0][[0,-1]])
np.savez('img.npz',**out)
Image.fromarray(np.hstack([(out[f'm{i}'][:,700:1300]*120+out[f'g{i}'][:,700:1300]*135).astype(np.uint8) for i in (2,6,1)])).save('m.png')
