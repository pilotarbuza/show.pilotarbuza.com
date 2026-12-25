# Всё оформление в src/site: webp нужного размера и оси вращения. Запуск: python3 pack.py (сначала clown, letters, figures, ink2)
import os, json, pickle; from PIL import Image
B, D = '/tmp/wrk/site/', '/root/quest/src/site/'; os.makedirs(D, exist_ok=True); META = {}; tot = 0
def put(n, im, k, q=78):
    global tot; w, h = im.size
    if k != 1: im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    im.save(D + n + '.webp', quality=q, alpha_quality=88, method=6); tot += os.path.getsize(D + n + '.webp')
for n, (im, px, py) in pickle.load(open(B + 'clown.pkl', 'rb')).items(): put('c_' + n, im, .72); META[n] = [im.width, im.height, px, py]
for n, k in dict(logo=.9, base=.8, rule=.7, joy=.9, sad=.9, e1=.9, e2=.9, e3=.9, e4=.9, st0=.8, st1=.75, st2=.75, st3=.75, st3b=.75, st4=.75, spl=.75, bt=.62, btr=.62, bta=.62, btk=.7, btd=.62, tipb=.7, tkp=.7, fr1=.72, fr2=.72, fr3=.72, fr4=.72, i_s1=.8, i_s0=.8, i_t1=.8, i_t0=.8, i_p=.8, i_dn=.8, sr1=.9, sr2=.9, sr3=.9, sr0=.9, tk=.86, tko=.4, toy=.9, glove=.9).items(): put(n, Image.open(B + n + '.png'), k, 60 if n in ('tk', 'tkp', 'logo') else 78)
json.dump({'rig': META, 'tears': json.load(open(B + 'tears.json'))}, open('/root/quest/src/site.json', 'w')); print(round(tot / 1024), 'KB')
