import sys,json
import ink
k=sys.argv[1]; out={}
if k=='table':
    import food,decor,hands
    food.main(); decor.main()
    for fn in ('main',): getattr(hands,fn,lambda:None)()
    out={'art':{n:v for n,v in ink.ART.items() if not n.startswith('h') or not n[1:2].isdigit()},'hands':hands.RAW}
elif k=='cake':
    import cake; cake.main(); out={'art':dict(ink.ART)}
else:
    import beach; beach.main3(); out={'art':dict(ink.ART)}
json.dump(out,open(f'../src/art_{k}.json','w'),ensure_ascii=False,separators=(',',':'))
print(k,{n:len(v) if isinstance(v,str) else len(json.dumps(v)) for n,v in out['art'].items()})
