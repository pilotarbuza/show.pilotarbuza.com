# Маленькая рисовалка: конечности с переменной толщиной, мягкие стыки, ровный контур. Всё в SVG
import math, json, os, random
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity as A
LN = '#4A0A08'
f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
def cr(p, closed=False, k=.5):  # кривая через точки (центростремительный Catmull-Rom, приближённо)
    n = len(p); g = (lambda i: p[i % n]) if closed else (lambda i: p[max(0, min(n - 1, i))]); d = 'M' + f(p[0][0]) + ' ' + f(p[0][1])
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2); L = math.dist(b, c) or 1; L0 = math.dist(a, b) or L; L1 = math.dist(c, e) or L
        u = (k / 3 * 2) * L / (L0 + L); v = (k / 3 * 2) * L / (L1 + L)
        d += f'C{f(b[0]+(c[0]-a[0])*u)} {f(b[1]+(c[1]-a[1])*u)} {f(c[0]-(e[0]-b[0])*v)} {f(c[1]-(e[1]-b[1])*v)} {f(c[0])} {f(c[1])}'
    return d + ('Z' if closed else '')
def dense(p, closed=False, n=12):  # те же точки, но густо: для операций над формой
    out = []; N = len(p); g = (lambda i: p[i % N]) if closed else (lambda i: p[max(0, min(N - 1, i))])
    for i in range(N if closed else N - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * t ** 3) for q in (0, 1)))
    return out if closed else out + [p[-1]]
def poly(p): return Polygon(dense(p, True)).buffer(0)
def limb(p, w):  # w: толщина в каждой точке
    q = dense(p, False, 10); W = []; n = len(p) - 1
    for i in range(len(q)):
        s = i / 10; j = min(n - 1, int(s)); W.append(w[j] + (w[j + 1] - w[j]) * (s - j))
    return unary_union([unary_union([Point(q[i]).buffer(W[i] / 2, 12), Point(q[i + 1]).buffer(W[i + 1] / 2, 12)]).convex_hull for i in range(len(q) - 1)])
soft = lambda s, r=8: s.buffer(r, 12).buffer(-r * 1.0, 12)            # скруглить впадины
round_ = lambda s, r=6: s.buffer(-r, 12).buffer(r, 12)                 # скруглить углы
def ring(co, tol=.45):
    L = LineString(co).simplify(tol); p = list(L.coords)[:-1]
    if len(p) < 3: return ''
    # углы оставляем острыми
    n = len(p); d = ''; ang = []
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; t = abs((math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi); ang.append(t > .75)
    d = 'M' + f(p[0][0]) + ' ' + f(p[0][1])
    for i in range(n):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]; L = math.dist(b, c); u = L / ((math.dist(a, b) + L) or 1) / 3 * 1.0; v = L / ((math.dist(c, e) + L) or 1) / 3 * 1.0
        if ang[i]: a = b; u = .33
        if ang[(i + 1) % n]: e = c; v = .33
        d += f'C{f(b[0]+(c[0]-a[0])*u)} {f(b[1]+(c[1]-a[1])*u)} {f(c[0]-(e[0]-b[0])*v)} {f(c[1]-(e[1]-b[1])*v)} {f(c[0])} {f(c[1])}'
    return d + 'Z'
def D(s, tol=.9):
    if s.is_empty: return ''
    gs = s.geoms if hasattr(s, 'geoms') else [s]
    return ''.join(ring(g.exterior.coords, tol) + ''.join(ring(h.coords, tol) for h in g.interiors) for g in gs if g.geom_type == 'Polygon' and g.area > 2)
def P(d, fill='none', st=LN, w=4, x=''):
    if not isinstance(d, str): d = D(d)
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{f(w)}"' if st else '') + (' ' + x if x else '') + '/>'
F = lambda d, c, x='': P(d, c, None, 0, x)                             # заливка без контура
def L(p, w=3, c=LN, x=''): return P(cr(p) if not isinstance(p, str) else p, 'none', c, w, x)
def C(x, y, r, fill, st=LN, w=4, ry=None, rot=0): return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(ry or r)}" fill="{fill}"' + (f' stroke="{st}" stroke-width="{f(w)}"' if st else '') + (f' transform="rotate({f(rot)} {f(x)} {f(y)})"' if rot else '') + '/>'
def G(s, x=0, y=0, k=1, r=0, kx=None): return f'<g transform="translate({f(x)} {f(y)})' + (f' rotate({f(r)})' if r else '') + (f' scale({kx or k:.3g} {k:.3g})' if k != 1 or kx else '') + f'">{s}</g>'
_c = [0]
def clip(shape, inner):
    _c[0] += 1; i = 'c%d' % _c[0]; d = shape if isinstance(shape, str) else D(shape)
    return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{inner}</g>'
_FT = {}
def T(t, x, y, s, fill, font='Shantell Sans', x2='', w=700):  # текст сразу кривыми: картинке не нужны шрифты
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen
    pk, w = {'Shantell Sans': ('shantell-sans', 700), 'Dela Gothic One': ('dela-gothic-one', 400), 'Press Start 2P': ('press-start-2p', 400)}[font]
    if font not in _FT:
        import glob; _FT[font] = [TTFont(p) for p in glob.glob(f'/root/quest/node_modules/@fontsource/{pk}/files/{pk}-*-{w}-normal.woff2')]
        if font == 'Dela Gothic One' and not _FT[font]: raise SystemExit(font)
    X = 0; O = []
    for ch in t:
        for ft in _FT[font]:
            g = ft.getBestCmap().get(ord(ch))
            if g: k = s / ft['head'].unitsPerEm; O.append((ft, g, k, X)); X += ft['hmtx'][g][0] * k; break
        else: X += s * .3
    x0 = x - (X / 2 if 'middle' in x2 else 0); d = ''
    for ft, g, k, a in O: gs = ft.getGlyphSet(); p = SVGPathPen(gs, ntos=f); gs[g].draw(TransformPen(p, (k, 0, 0, -k, x0 + a, y))); d += p.getCommands()
    import re; ex = re.sub(r'text-anchor="\w+"|letter-spacing="[^"]*"', '', x2); return f'<path d="{d}" fill="{fill}" {ex}/>'
ART = {}
def put(n, w, h, s, x=0, y=0): ART[n] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x)} {f(y)} {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}"><g stroke-linejoin="round" stroke-linecap="round">{s}</g></svg>'
def save(fn): json.dump(ART, open(fn, 'w'), ensure_ascii=False, separators=(',', ':')); print(fn, len(ART), sum(map(len, ART.values())) // 1024, 'КБ')
def sheet(names, out, cols=3, cw=520, bg='#1E7A4B', W=None):  # лист для просмотра
    fnt = ''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(file:///root/quest/node_modules/@fontsource/{p}/files/{p}-{s}-{w}-normal.woff2);unicode-range:{u}}}" for n, p, w in [('Dela Gothic One', 'dela-gothic-one', 400), ('Shantell Sans', 'shantell-sans', 700)] for s, u in [('cyrillic', 'U+0400-04FF'), ('latin', 'U+0-FF')])
    h = f'<meta charset=utf-8><style>{fnt}body{{margin:0;background:{bg};display:grid;grid-template-columns:repeat({cols},{cw}px);gap:8px;align-items:center}}svg{{width:{cw}px;height:auto;display:block}}</style>' + ''.join(ART[n] for n in names)
    open('/tmp/sheet.html', 'w').write(h); rows = 0
    import re
    hs = [cw * float(re.search(r'height="([\d.]+)"', ART[n])[1]) / float(re.search(r'width="([\d.]+)"', ART[n])[1]) for n in names]; H = sum(max(hs[i:i + cols]) + 8 for i in range(0, len(hs), cols))
    os.system(f'google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size={cols*(cw+8)},{int(H)} --screenshot={out} file:///tmp/sheet.html >/dev/null 2>&1')
