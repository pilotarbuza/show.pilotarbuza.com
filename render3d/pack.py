import numpy as np
def q8(z):
    o={}
    for k,v in z.items():
        if k.endswith('_v') and v.dtype.kind=='f': o[k]=np.round(v*20000).astype(np.int16)
        elif k.endswith('_c') and v.dtype!=np.uint8: o[k]=np.round(np.clip(v,0,1)**.5*255).astype(np.uint8)
        else: o[k]=v
    return o
