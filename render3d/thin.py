# Облегчить сетки голов: мимика пересчитывается каждый кадр, лишние треугольники тормозят показ. python3 thin.py clown lux ...  (после maxhead.py)
import sys,numpy as np,fast_simplification as fs
import maxhead as M
def soft(v,f,k):   # мягкий рот: насколько каждая точка кожи идёт за челюстью. Верх лица 0, подбородок 1, между ними гармоническая функция по самой коже; щель губ и прорези рвут её сами
    from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import spsolve
    P=M.landmarks(); x,y,z=v.T.astype(float); ax=np.abs(x); zl=M.zlip(P,np.clip(x,-.13,.13)).astype(float); n=len(v); e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); W=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); W.data[:]=1; d=np.asarray(W.sum(1)).ravel(); from scipy.sparse.csgraph import connected_components; nc,lab=connected_components(W); print('  кусков',nc,np.bincount(lab)[:6])
    one=(z<-.365)&(ax<.120)&(y<-.12); zero=(z>zl+.060)|(y>.05)|(ax>.300)
    fx=one|zero; w=np.where(one,1.,0.); fr=~fx; A=(diags(d)-W).tocsr(); w[fr]=spsolve(A[fr][:,fr].tocsc(),-A[fr][:,fx]@w[fx]); return np.clip(w,0,1)
for k in sys.argv[1:]:
    z=dict(np.load(f'head_{k}.npz'))
    for q in ('up','face','fl','fr','jaw'):
        if f'{k}_{q}_v' not in z: continue
        v=z[f'{k}_{q}_v'].astype(np.float32)/20000; f=z[f'{k}_{q}_f'].astype(np.int32); n0=len(f)
        if q!='jaw' or len(f)>40000: v,f=fs.simplify(v,f,target_reduction=(.80 if k in M.SOFT else .85) if q!='jaw' else 1-34000/len(f),agg=2)
        if k in M.SOFT and q=='up':
            from weld import weld; ix,f=weld(v,f,6e-4); v=v[ix]; w=soft(v,f,k); z[f'{k}_up_lw']=w.astype(np.float32); u=v[:,2]-M.zlip(M.landmarks(),np.clip(v[:,0],-.13,.13)); m=np.exp(-(u/.022)**2)*np.clip((.13-np.abs(v[:,0]))/.03,0,1)*(v[:,1]<-.10); v=v.copy(); v[:,2]-=np.sign(u)*m*.0020   # губы сомкнуты
        if k not in M.SOFT and f'{k}_depth' in z:
            from scipy.ndimage import map_coordinates; D=z[f'{k}_depth'].astype(np.float32)/120*.06; z[f'{k}_{q}_lc']=np.maximum(0,map_coordinates(D,(v-np.array(M.LO,np.float32)).T/.010,order=1,mode='nearest')).astype(np.float32)
        if q in ('fl','fr'): c=z[f'{k}_{q}_lc']; c[np.abs(v[:,0])<.0025]=0   # торец половины светлый, как дерево куклы
        z[f'{k}_{q}_lv']=v.astype(np.float32); z[f'{k}_{q}_lf']=f.astype(np.int32); print(k,q,n0,'->',len(f),len(v))
    for n in [n for n in z if n.endswith('_lv') and '_jaw_' not in n]:   # затылок: у рендеров он уходит вниз прямо, без валика над воротником
        v=z[n]; w=np.clip((v[:,1]-.12)/.30,0,1); w=w*w*(3-2*w); back=np.interp(-v[:,2],[0,.05,.10,.15,.20,.25,.30,.35,.40,.45,.50],[.494,.487,.488,.496,.510,.523,.519,.496,.458,.420,.390]); to=np.interp(-v[:,2],[0,.05,.10,.20,.30,.40,.50],[.494,.484,.474,.452,.425,.385,.340]); v[:,1]-=w*(back-to)
    if k=='clown':   # постоянная ухмылка
        import mimic
        for q in ('up','jaw'):
            n=f'{k}_{q}_lv'; v=z[n].astype(np.float64); d=mimic.grin(v,q); b=mimic.sm(-.105,-.165,v[:,2])*mimic.sm(.10,-.06,v[:,1]); z[f'{k}_{q}_lu']=(v+d*(1-b[:,None])).astype(np.float32); z[n]=(v+d).astype(np.float32)   # рисунок у рта привязан к коже
    np.savez_compressed(f'head_{k}.npz',**z)
from subprocess import run; run([sys.executable,'weld.py']+['head_'+k for k in sys.argv[1:]],check=True)
