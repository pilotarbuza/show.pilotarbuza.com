# точечная замена чисел двух игр в index.html: python3 games.py вход правки.json выход старый_sha новый_sha
import sys, json, hashlib
src, rep, out, old, new = sys.argv[1:]
raw = open(src, 'rb').read(); assert hashlib.sha256(raw).hexdigest() == old, 'исходная страница другая'
s = raw.decode('utf-8')
for a, b in json.load(open(rep)):
    assert s.count(a) == 1, ('найдено раз: %d' % s.count(a), a[:60]); s = s.replace(a, b)
raw = s.encode('utf-8'); h = hashlib.sha256(raw).hexdigest(); assert h == new, ('итог другой', h)
open(out, 'wb').write(raw); print('ok', h, len(raw))
