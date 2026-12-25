# Япония: 96 кадров суток из art/street/day.py -> dist/film/jp/0..3.js (WebP), вместе с масками неба и дальнего конца улицы
import sys, io, json, base64, os; from PIL import Image
D, O = sys.argv[1] + '/', os.path.dirname(os.path.abspath(__file__)) + '/../dist/film/jp/'; os.makedirs(O, exist_ok=True); N, Q = 96, int(os.environ.get('Q', 80)); b64 = lambda b: base64.b64encode(b).decode()
def webp(im, **k): f = io.BytesIO(); im.save(f, 'WEBP', method=6, **k); return b64(f.getvalue())
def alpha(n): m = Image.open(D + n).convert('L'); o = Image.new('RGBA', m.size, (0, 0, 0, 0)); o.putalpha(m); return webp(o, lossless=True)
W = [webp(Image.open(f'{D}d{i:03d}.png').convert('RGB'), quality=Q) for i in range(N)]; M = json.load(open(D + 'meta.json')); M.update(mask=alpha('mask.png'), far=alpha('far.png'))
for k in range(4): s = 'JP(%d,%s%s)' % (k, json.dumps(W[k::4], separators=(',', ':')), ',' + json.dumps(M, separators=(',', ':')) if k == 0 else ''); open(f'{O}{k}.js', 'w').write(s)
print('%.2f МБ' % (sum(os.path.getsize(f'{O}{k}.js') for k in range(4)) / 1e6)); print(M['sun'])
