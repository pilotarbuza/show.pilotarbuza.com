# Свои цирковые буквы «МОРГЕНЛЭНД»: раздвоенные концы, шип посередине, белая прорезь, штрихованная тень. Встают по дуге
from engrave import *
H, W_ = 300, 54
def stem(x, y0=0, y1=H, w=W_, spur=True):  # стойка с «рыбьими хвостами»
    g = poly_([(x - w / 2, y0 + 26), (x - w / 2 - 20, y0 + 10), (x - w / 2 - 24, y0), (x - 6, y0), (x, y0 + 7), (x + 6, y0), (x + w / 2 + 24, y0), (x + w / 2 + 20, y0 + 10), (x + w / 2, y0 + 26), (x + w / 2, y1 - 26), (x + w / 2 + 20, y1 - 10), (x + w / 2 + 24, y1), (x + 6, y1), (x, y1 - 7), (x - 6, y1), (x - w / 2 - 24, y1), (x - w / 2 - 20, y1 - 10), (x - w / 2, y1 - 26)])
    if spur: m = (y0 + y1) / 2; g = g.union(poly_([(x - w / 2 - 15, m), (x - w / 2 - 1, m - 16), (x + w / 2 + 1, m - 16), (x + w / 2 + 15, m), (x + w / 2 + 1, m + 16), (x - w / 2 - 1, m + 16)]))
    return g
poly_ = lambda p: Polygon(p).buffer(0)
bar = lambda x0, x1, y, w=26: poly_([(x0, y - w / 2), (x1, y - w / 2), (x1, y + w / 2), (x0, y + w / 2)])
def ear(x, y, d=1, h=44, w=26): return poly_([(x, y), (x, y + d * h), (x - 8, y + d * (h + 4)), (x - w, y + d * 18), (x - w, y)])  # клювик на конце перекладины
def bowl(x0, x1, y0, y1, w=W_, open_=0):
    o = box(x0, y0, x1, y1).buffer(-54).buffer(54, 16); i = box(x0 + w, y0 + 27, x1 - w, y1 - 27); i = i.buffer(-22).buffer(22, 16) if x1 - x0 - 2 * w > 46 else i.buffer(-8).buffer(8, 12); return o.difference(i)
def sp(x, y): return poly_([(x - 14, y), (x, y - 17), (x + 14, y), (x, y + 17)])
def L_(c):
    if c == 'М': return unary_union([stem(46), stem(210), poly_([(20, 0), (82, 0), (128, 128), (174, 0), (236, 0), (146, 232), (110, 232)])]), 256
    if c == 'О': return unary_union([bowl(8, 168, 0, H), sp(8, 150), sp(168, 150)]), 176
    if c == 'Р': return unary_union([stem(46), bowl(24, 174, 0, 172), sp(174, 86)]), 182
    if c == 'Г': return unary_union([stem(46), bar(40, 160, 14, 28), ear(162, 2)]), 168
    if c == 'Е': return unary_union([stem(46), bar(40, 160, 14, 28), ear(162, 2), bar(40, 126, 150, 24), sp(132, 150), poly_([(126, 126), (138, 122), (138, 178), (126, 174)]), bar(40, 164, H - 14, 28), ear(166, H - 2, -1)]), 174
    if c == 'Н': return unary_union([stem(46, spur=False), stem(176, spur=False), bar(46, 176, 150, 28), sp(111, 132), sp(111, 168)]), 222
    if c == 'Л': return unary_union([stem(176), poly_([(62, 0), (180, 0), (180, 28), (104, 28), (92, 180), (70, 262), (36, 300), (2, 292), (6, 258), (30, 254), (44, 206), (56, 90)])]), 222
    if c == 'Э': o = bowl(4, 168, 0, H).difference(box(-10, 76, 52, H - 76)); return unary_union([o, bar(64, 150, 150, 24), sp(66, 150), sp(168, 150), poly_([(4, 60), (50, 60), (52, 92), (26, 78), (4, 96)]), poly_([(4, H - 60), (50, H - 60), (52, H - 92), (26, H - 78), (4, H - 96)])]), 176
    if c == 'Д': return unary_union([stem(176, 0, 262, spur=True), poly_([(66, 0), (180, 0), (180, 28), (106, 28), (96, 180), (80, 262), (34, 262), (48, 190), (58, 90)]), bar(8, 222, 256, 28), poly_([(8, 244), (38, 244), (32, 312), (20, 322), (8, 308)]), poly_([(222, 244), (192, 244), (198, 312), (210, 322), (222, 308)])]), 230
def word(t='МОРГЕНЛЭНД', gap=30):
    X = 0; O = []
    for c in t: g, w = L_(c); O.append((A.translate(g, X, 0), X, w)); X += w + gap
    return O, X - gap
def dens(g, d=7):
    def f(co): p = LineString(co); n = max(4, int(p.length / d)); return [p.interpolate(i / n, normalized=True).coords[0] for i in range(n)]
    return [(f(q.exterior.coords), [f(i.coords) for i in q.interiors]) for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > 6]
def warp(g, F): return unary_union([Polygon([F(*p) for p in e], [[F(*p) for p in i] for i in I]).buffer(0) for e, I in dens(g)])
def logo(R=2300, k=.62, pad=(40, 40), tall=.34):  # tall: середина слова выше краёв
    O, TW = word(); mid = TW / 2; w = int(TW * k) + pad[0] * 2 + 60; s = lambda x: 1 + tall * (1 - ((x - mid) / mid) ** 2)
    def F(x, y): hh = y / H; a = (x - mid) / R; r = R - (y - H) * s(x); return (mid + math.sin(a) * r - mid) * k, (R - math.cos(a) * r) * k
    top = min(F(x, 0)[1] for x in np.linspace(0, TW, 60)); bot = max(F(x, H + 24)[1] for x in (0, mid, TW)); h = int(bot - top) + pad[1] * 2 + 20; p = Plate(w, h, ox=w / 2 - 8, oy=pad[1] - top, seed=41, worm=5, wob=1.5, line=3.2, gap=3)
    sh = [(d * .62, d) for d in np.arange(3, 25, 3)]
    for g, X, lw in O:
        q = warp(g, F); drop = unary_union([A.translate(q, *d) for d in sh]).buffer(1.5).buffer(-1.5); b = drop.bounds
        hat = [[(b[0] - 5, y), (b[2] + 5, y - 10)] for y in np.arange(b[1] - 5, b[3] + 16, 6.4)]; p.part(drop.buffer(1), 0, hat, 3.0, edge=.8)
        p.part(q.buffer(2.4), .0, [], 2, edge=1.1)
        # прорезь: тонкая чёрная линия внутри и узор в нижней половине
        ins = q.buffer(-6); p.lin |= p.mask(ins.buffer(.9)) & ~p.mask(ins.buffer(-.9)); lowr = p.mask(warp(g.intersection(box(-9999, H * .56, 9999, 9999)), F).intersection(ins)); p.m[lowr] = .62
    return p
if __name__ == '__main__':
    p = logo(); im = p.bake((226, 222, 210)); print(im.size); im.save('/tmp/wrk/site/logo.png'); view(im).save('/tmp/wrk/site/logo_v.png')
