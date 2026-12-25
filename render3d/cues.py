# Звук и лаги каждой сцены: python3 cues.py сцены…  -> /tmp/cue_<первая>.json
import sys,os,json; sys.path.insert(0,'.'); import scenes as X; from anim import *
o={}
for n in sys.argv[1:]:
    sh=getattr(X,n)(); o[n]=dict(n=sh.n,len=sh.dur,dur=round(sh.n/FPS,3),cue=sorted(sh.cue),segs=[[round(float(v),4) if not isinstance(v,str) else v for v in q] for q in sh.segs()])
json.dump(o,open(f'/tmp/cue_{sys.argv[1]}.json','w'))
