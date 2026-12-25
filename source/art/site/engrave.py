# Гравюра: из плоских форм делает рисунок «как с медной доски»: серый контур, чёрный зазор, внутри пятна и червячки.
import sys, math, random; sys.path.insert(0, '/root/quest/art')
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity as A
from ink import dense, limb, poly, soft
S = 3  # запас по точкам, потом сжимаем
def noise(h, w, s, seed):
    r = np.random.default_rng(seed); k = max(1, int(s / 3)); a = r.standard_normal((h // k + 9, w // k + 9)).astype(np.float32); n = nd.gaussian_filter(a, s / k) - nd.gaussian_filter(a, s / k * 1.7)
    n = nd.zoom(n, k, order=1)[:h, :w] if k > 1 else n[:h, :w]; return n / n.std()
def fillpoly(dr, g, v, ox, oy):
    for p in sorted(g.geoms, key=lambda q: -q.area) if hasattr(g, 'geoms') else [g]:
        if p.geom_type != 'Polygon' or p.is_empty: continue
        dr.polygon([((x + ox) * S, (y + oy) * S) for x, y in p.exterior.coords], fill=v)
        for q in p.interiors: dr.polygon([((x + ox) * S, (y + oy) * S) for x, y in q.coords], fill=0)
class Plate:
    def __init__(s, w, h, line=3.2, gap=3.4, worm=6.2, seed=1, wob=2.2, ox=0, oy=0):
        s.w, s.h, s.line, s.gap, s.worm, s.seed, s.ox, s.oy = w, h, line, gap, worm, seed, ox, oy; H, W = h * S, w * S
        s.ins = np.zeros((H, W), bool); s.lin = np.zeros((H, W), bool); s.m = np.zeros((H, W), np.float32); s.wob = wob
    def mask(s, g):
        im = Image.new('L', (s.w * S, s.h * S)); d = ImageDraw.Draw(im); fillpoly(d, g, 255, s.ox, s.oy); return np.asarray(im) > 127
    def lines(s, ls, w):
        im = Image.new('L', (s.w * S, s.h * S)); d = ImageDraw.Draw(im); r = w * S / 2
        for l in ls:
            p = [((x + s.ox) * S, (y + s.oy) * S) for x, y in l]; d.line(p, fill=255, width=max(1, round(w * S)), joint='curve')
            for q in (p[0], p[-1]): d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
        return np.asarray(im) > 127
    def part(s, g, m=.5, ls=(), lw=None, edge=1.0, cut=0):  # m: сколько узора (0 гладко, 1 сплошные червячки); cut: чёрный зазор вокруг детали
        k = s.mask(g); 
        if cut: c = s.mask(g.buffer(cut)); s.ins[c] = False; s.lin[c] = False
        s.ins[k] = True; s.lin[k] = False; s.m[k] = m; e = max(1, round(s.gap * .32 * S * edge)); s.lin |= k & ~nd.binary_erosion(k, iterations=e)
        if ls: s.lin |= s.lines(ls, lw or s.gap * .55) & k
        return s
    def erase(s, g): k = s.mask(g); s.ins[k] = False; s.lin[k] = False; return s
    def bake(s, col=(88, 91, 97), a=255, solid=True, var=.07):
        H, W = s.h * S, s.w * S; ins, lin = s.ins, s.lin
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = [noise(H, W, 26 * S / 2, s.seed + q) * s.wob * S * .5 for q in (11, 12)]; wx, wy = xx + u, yy + v
        ins = nd.map_coordinates(ins.astype(np.float32), [wy, wx], order=1) > .5; lin = nd.map_coordinates(lin.astype(np.float32), [wy, wx], order=1) > .5; m = nd.map_coordinates(s.m, [wy, wx], order=0)
        dout = nd.distance_transform_edt(~ins) / S; din = nd.distance_transform_edt(ins & ~lin) / S
        n = noise(H, W, s.worm * S * .5, s.seed); n2 = noise(H, W, s.worm * S * .27, s.seed + 5); L = s.line * (1 + .22 * noise(H, W, 9 * S, s.seed + 7))
        g = ~ins & (dout > 0) & (dout < L)                                                      # внешний контур
        q = din - s.gap * .75 - .7 * n2                                                         # глубина от штриха, край дрожит
        fill = (q > 0) & (n + n2 * .25 > -2.6 + 3.3 * m)                                        # заливка с дырами
        worm = (q > .2) & (np.abs(n + n2 * .15 - (-2.6 + 3.3 * m) + .75) < .22) & (m > .4)                        # червячки в просветах
        g |= ins & (fill | worm)
        r = np.random.default_rng(s.seed + 3); sp = nd.gaussian_filter(r.standard_normal((H // 2 + 1, W // 2 + 1)).astype(np.float32), .9); sp = np.repeat(np.repeat(sp / sp.std(), 2, 0), 2, 1)[:H, :W]
        g &= sp < 2.35; near = dout < 26; g |= near & ~ins & (dout > 5) & (sp > 4.3)             # зерно: выбоины и редкие точки рядом
        al, bk = [Image.fromarray((z * 255).astype(np.uint8)).resize((s.w, s.h), Image.LANCZOS) for z in (g, ins | g)]
        return tint(al, col, a, s.seed, var, back=bk if solid else None)
def tint(al, col, a=255, seed=1, var=.10, back=None, dark=(6, 6, 7)):
    x = np.asarray(al, np.float32) / 255; h, w = x.shape; n = noise(h, w, 30, seed + 21) * var; f = noise(h, w, 1.2, seed + 22) * .05; k = np.clip(1 + n + f, .6, 1.35)[..., None]
    rgb = np.clip(np.array(col, np.float32) * k, 0, 255)
    if back is not None: b = np.maximum(np.asarray(back, np.float32) / 255, x); t = (x / np.maximum(b, 1e-3))[..., None]; rgb = rgb * t + np.array(dark, np.float32) * (1 - t); x = b  # чёрное тело закрывает то, что сзади
    return Image.fromarray(np.dstack([rgb, x * a]).astype(np.uint8), 'RGBA')
def view(im, bg=(5, 5, 6), k=1): b = Image.new('RGB', im.size, bg); b.paste(im, (0, 0), im); return b.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) if k != 1 else b
# формы
def C(x, y, r, ry=None, rot=0): e = A.scale(Point(0, 0).buffer(1, 32), r, ry or r); return A.translate(A.rotate(e, rot, origin=(0, 0)), x, y)
def spl(p, n=10): return dense(p, False, n)
def spiral(x, y, r0, r1, a0, turns, w0, w1, n=60):  # завиток от хвоста к глазку
    P = []; W = []
    for i in range(n + 1): t = i / n; a = a0 + turns * 2 * math.pi * t; r = r0 + (r1 - r0) * t ** .8; P.append((x + math.cos(a) * r, y + math.sin(a) * r)); W.append(w0 + (w1 - w0) * t)
    return tube(P, W)
def tube(P, W): return unary_union([unary_union([Point(P[i]).buffer(max(.4, W[i] / 2), 10), Point(P[i + 1]).buffer(max(.4, W[i + 1] / 2), 10)]).convex_hull for i in range(len(P) - 1)])
def mir(g, x): return A.scale(g, -1, 1, origin=(x, 0))
def mirl(ls, x): return [[(2 * x - a, b) for a, b in l] for l in ls]
def frill(x, y, rx, ry, n, d, a0=0, a1=360):  # зубчатый воротник
    P = []
    for i in range(n * 2 + 1): a = math.radians(a0 + (a1 - a0) * i / (n * 2)); k = 1 + (d if i % 2 else -d); P.append((x + math.cos(a) * rx * k, y + math.sin(a) * ry * k))
    return Polygon(P).buffer(0)

def curl(x, y, a, L, k0, k1, w0, w1, n=90, pw=2.0):  # завиток: кривизна растёт к концу, линия худеет
    P = [(x, y)]; W = [w0]; th = a; d = L / n
    for i in range(1, n + 1): t = i / n; th += (k0 + (k1 - k0) * t ** pw) * d; P.append((P[-1][0] + math.cos(th) * d, P[-1][1] + math.sin(th) * d)); W.append(w0 + (w1 - w0) * t)
    return tube(P, W), P
