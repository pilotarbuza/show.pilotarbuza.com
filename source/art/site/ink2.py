# Тушь и краска: рваные мазки, кнопка-овал, рамки из клякс, значки каракулями, звёзды, билет, коробка с пружиной
from engrave import *
import json; from figures import e_cake, e_table, e_eye, e_beach
BUR, GRN, CRM, DK = (106, 25, 46), (46, 110, 73), (228, 220, 200), (17, 14, 14); OUT = {}
def save(n, im): OUT[n] = im; im.save(f'/tmp/wrk/site/{n}.png')
def an(h, w, sy, sx, seed): r = np.random.default_rng(seed); n = nd.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (sy, sx)); return n / n.std()
def out(g, w, h, col, seed, var=.1): return tint(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), col, seed=seed, var=var)
def stroke(w, h, seed, tail=(1, 1), full=.62):  # рваная лента: дрожащие края, рассечённые концы, зерно, редкие подтёки
    H, W = h * 2, w * 2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(seed); c = H / 2 + an(1, W, 0, W / 7, seed)[0] * H * .035; top = c - H * full / 2 + an(1, W, 0, 60, seed + 1)[0] * H * .026 + an(1, W, 0, 5, seed + 2)[0] * H * .006; bot = c + H * full / 2 + an(1, W, 0, 70, seed + 3)[0] * H * .026 + an(1, W, 0, 5, seed + 4)[0] * H * .006
    for q in range(3): k = np.exp(-((x[0] - W * r.uniform(.05, .95)) / (W * .02)) ** 2) * H * .1; (top.__isub__(k) if q % 2 else bot.__iadd__(k))
    v = (y - c) / (H * full / 2); e = np.maximum(top - y, y - bot)                                            # >0 снаружи
    nv = an(H, 1, 26, 0, seed + 5)[:, :1] * H * .07 + an(H, 1, 6, 0, seed + 6)[:, :1] * H * .018; m = H * .5
    fl, fr = [(np.abs(v) ** 1.6 * -m * .85 if t else 0 * v) + m * .95 + nv * s for t, s in zip(tail, (1, -1))]; e = np.maximum(e, np.maximum(fl - x, x - (W - fr)))
    for q in range(4): cx = r.uniform(.05, .95) * W; sgn = 1 if r.random() < .6 else -1; L = r.uniform(.1, .28) * H; d = (y - (bot if sgn > 0 else top)) * sgn; e = np.where((np.abs(x - cx) < 1.6) & (d > -4) & (d < L), -6, e)
    gr = an(H, W, .9, .9, seed + 7); lo = an(H, W, 22, 60, seed + 8); g = (e < 0) & (gr > -2.05 - np.minimum(-e, 60) / 60 * .9 + np.clip(lo - .55, 0, 2) * .95) | (e < 9) & (e >= 0) & (gr > 1.9 + e * .14); return g, w, h
def blot(n, w, h, seed, col=None, full=.66, cn=.3):  # пятно с острыми углами и вогнутыми боками
    H, W = h * 2, w * 2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); X = (x - W / 2) / (W / 2); Y = (y - H / 2) / (H / 2); k = min(H, W); q = lambda n_, s, a, i: an(1, n_, 0, s, seed + i)[0] * a
    T, B = [full + cn * np.abs(X) ** 2.4 + q(W, k * .11, .035, i)[None, :] + q(W, 5, .012, i + 4)[None, :] for i in (0, 1)]; L, R_ = [full + cn * np.abs(Y) ** 2.4 + q(H, k * .11, .035, i)[:, None] + q(H, 5, .012, i + 4)[:, None] for i in (2, 3)]
    e = np.maximum.reduce([-Y - T, Y - B, -X - L, X - R_]) * k / 2; gr = an(H, W, .9, .9, seed + 9); lo = an(H, W, k * .09, k * .16, seed + 10); g = (e < 0) & (gr > -2.05 - np.minimum(-e, 60) / 60 * .9 + np.clip(lo - .7, 0, 2) * .9) | (e < 9) & (e >= 0) & (gr > 1.9 + e * .14); save(n, out(g, w, h, col or BUR, seed, .05))
def paint(n, w, h, seed, col=BUR, **k): g, w, h = stroke(w, h, seed, **k); save(n, out(g, w, h, col, seed, .05))
def oval(n, w, h, seed, col, fill=True, ring=True, back=None, streak=1.0):  # овал кистью: просветы вдоль мазка и кольцо пером вокруг
    H, W = h * 2, w * 2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); X = (x - W / 2) / (W / 2); Y = (y - H / 2) / (H / 2); a = np.arctan2(Y, X); wv = an(1, 720, 0, 26, seed)[0]; wv = np.concatenate([wv, wv]); wb = np.interp(((a + math.pi) / 6.2832 * 720) % 720, np.arange(720), .5 * (wv[:720] + wv[:720][::-1]))
    q = 2.7; R = (np.abs(X) ** q + np.abs(Y) ** q) ** (1 / q); d = (R - 1) * H / 2; s = an(H, W, 3.0, 130, seed + 1); s2 = an(H, W, 1.2, 40, seed + 2); gr = an(H, W, .9, .9, seed + 3); f = d + wb * 4 + H * .1; ed = np.clip(1 - np.abs(Y) * 1.3, 0, 1)
    g = (f < s2 * 5) & (s > (-1.25 - ed * .75) / streak + np.clip(np.abs(X) - .8, 0, 1) * 1.6) & (gr > -2.7) if fill else np.zeros_like(X, bool)
    if ring:
        for off, th, sd in ((.03, 4.6, 31), (.058, 2.4, 47)): w2 = np.interp(((a + math.pi) / 6.2832 * 720) % 720, np.arange(720), np.roll(wv[:720], sd * 7)); o = d + H * off + w2 * H * .012; g |= (np.abs(o) < th * (1 + .3 * s2)) & (gr > -2.2) & ((th > 3) | (np.sin(a * 2 + sd) > .1))
    im = out(g, w, h, col, seed, .05)
    if back: b = Image.fromarray(((d + H * .022 < 0) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); B = Image.new('RGBA', (w, h), (*back[:3], 0)); B.putalpha(b.point(lambda v: v * back[3] // 255)); B.alpha_composite(im); im = B
    save(n, im)
def rough(sh, w, h, seed, col, grain=2.5, wob=1.0, k=3, ox=0, oy=0):  # форма тушью: чуть дрожит, с выбоинами
    im = Image.new('L', (w * k, h * k)); dr = ImageDraw.Draw(im)
    for p in sorted(sh.geoms, key=lambda q: -q.area) if hasattr(sh, 'geoms') else [sh]:
        if p.geom_type != 'Polygon': continue
        dr.polygon([((x + ox) * k, (y + oy) * k) for x, y in p.exterior.coords], fill=255)
        for q in p.interiors: dr.polygon([((x + ox) * k, (y + oy) * k) for x, y in q.coords], fill=0)
    a = nd.gaussian_filter(np.asarray(im, np.float32) / 255, k * .5); H, W = a.shape; g = a + an(H, W, 2.2 * k, 2.2 * k, seed) * .11 * wob * (a > .02) > .5; g &= an(H, W, .8, .8, seed + 1) < grain; return out(g, w, h, col, seed)
def corner(seed, L1, L2):  # угол рамки: две дрожащие плети от угла, узлы-кляксы, петли и хвосты
    r = random.Random(seed); G = []
    def vine(p0, a, L, w=4.6, amp=7, nodes=True):
        n = int(L / 9); P = []; W = []; ph = r.uniform(0, 6); nx, ny = -math.sin(a), math.cos(a)
        for i in range(n + 1): t = i / n; o = amp * (math.sin(t * L / 38 + ph) * .6 + r.uniform(-.35, .35)) * min(1, t * 4 + .2); P.append((p0[0] + math.cos(a) * L * t + nx * o, p0[1] + math.sin(a) * L * t + ny * o)); W.append(w * r.uniform(.55, 1.35) * (1 - t * .35))
        P = spl(P, 4); G.append(tube(P, list(np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(W)), W))))
        if nodes:
            for t in sorted(r.uniform(.04, .97) for _ in range(int(L / 58))): q = P[int(t * (len(P) - 1))]; s = r.uniform(6, 13) * (1.2 - t * .5); G.append(A.rotate(poly([(q[0] + math.cos(j * 1.047) * s * r.uniform(1.0, 2.1), q[1] + math.sin(j * 1.047) * s * r.uniform(.6, 1.0)) for j in range(6)]), math.degrees(a) + r.uniform(-20, 20), origin=q))
            G.append(C(*P[-1], r.uniform(5, 8)))
        return P
    A1 = vine((0, 0), 0, L1); A2 = vine((0, 0), math.pi / 2, L2); vine((14, 5), .03, L1 * .8, 2.6, 9); vine((6, 16), math.pi / 2 - .03, L2 * .74, 2.6, 9)
    G += [poly([(-16, -12), (4, -18), (30, -10), (20, 6), (2, 14), (-14, 8)]), poly([(-12, 24), (4, 18), (12, 40), (4, 64), (-9, 58)]), poly([(40, -7), (62, -10), (70, 2), (52, 9)])]; G.append(tube(spl([(0, 0), (-30, -26), (-62, -64)]), [7 - 6 * i / 20 for i in range(21)])); G.append(tube(spl([(-6, 2), (-34, -34), (-40, -58)]), [4 - 3 * i / 20 for i in range(21)]))
    for P, s in ((A1, 1), (A2, -1)):
        for _ in range(4):  # петля или усик внутрь и наружу
            i = int(r.uniform(.1, .8) * (len(P) - 1)); x, y = P[i]; a = (0 if s > 0 else math.pi / 2) + r.uniform(-.9, .9) + (math.pi if r.random() < .3 else 0); L = r.uniform(80, 180); g, Q = curl(x, y, a, L, r.uniform(-.006, .006), r.choice((-1, 1)) * r.uniform(.03, .085), 4.2, 2.0, 50, 1.6); G.append(g); G.append(C(*Q[-1], r.uniform(4, 7.5)))
    G.append(curl(4, 60, -.5, 150, .004, -.05, 3.2, 1.6, 50, 1.2)[0]); return unary_union(G)
def icon(n, shapes, hatch, w=120, seed=1, lines=()):  # контур пером в два прохода, внутри каракули
    r = random.Random(seed); G = []
    j = lambda P, a: [(x + r.uniform(-a, a), y + r.uniform(-a, a)) for x, y in P]
    for s in shapes:
        co = LineString(s.exterior.coords); m = max(8, int(co.length / 12)); P = [co.interpolate(i / m, normalized=True).coords[0] for i in range(m)]
        for _ in range(2): q = j(P, 1.3); G.append(tube(spl(q + q[:2], 5), [3.4 * (1 + .25 * math.sin(k)) for k in range((len(q) + 1) * 5 + 1)]))
    for s, ang, st in hatch:
        t = A.rotate(s, -ang, origin=(60, 60)); b = t.bounds; y = b[1]; Z = []; f = 0
        while y < b[3]:
            c = LineString([(b[0] - 9, y), (b[2] + 9, y + r.uniform(-2, 2))]).intersection(t)
            for e in (c.geoms if hasattr(c, 'geoms') else [c]):
                if e.is_empty or e.length < 3: continue
                G.append(A.rotate(LineString(j(list(e.coords), 1.2)).buffer(r.uniform(1.2, 2.3)), ang, origin=(60, 60)))
            y += st * r.uniform(.7, 1.3)
    for l, lw in lines:
        for _ in range(2): q = spl(j(l, 1.2), 8) if len(l) > 2 else j(l, 1.2); G.append(tube(q, [lw * r.uniform(.85, 1.1)] * len(q)))
    return rough(unary_union(G), w, w, seed, (196, 192, 182), 2.7, .7)
def icons():
    sp = poly_([(18, 46), (38, 46), (64, 22), (64, 98), (38, 74), (18, 74)]); arc = lambda R, a=.75: [(66 + math.cos(t) * R, 60 + math.sin(t) * R) for t in np.linspace(-a, a, 9)]
    save('i_s1', icon('s1', [sp], [(sp, 35, 5)], seed=2, lines=[(arc(18), 5), (arc(33), 5)])); save('i_s0', icon('s0', [sp], [(sp, 35, 5)], seed=2, lines=[([(78, 46), (104, 74)], 6), ([(104, 46), (78, 74)], 6)]))
    bub = poly_([(16, 24), (104, 24), (106, 78), (62, 80), (40, 100), (42, 79), (15, 78)]); tl = [([(30, 44), (60, 42), (90, 45)], 5), ([(30, 60), (52, 61), (74, 59)], 5)]
    save('i_t1', icon('t1', [bub], [], seed=4, lines=tl)); save('i_t0', icon('t0', [bub], [], seed=4, lines=tl + [([(14, 104), (106, 14)], 7)]))
    a, b = box(32, 24, 50, 96), box(70, 24, 88, 96); save('i_p', icon('p', [a, b], [(a, 60, 4.4), (b, 60, 4.4)], seed=6)); save('i_dn', icon('dn', [], [], seed=8, lines=[([(60, 12), (57, 40), (62, 70), (60, 100)], 6), ([(32, 74), (48, 90), (60, 104)], 6), ([(90, 72), (74, 90), (60, 104)], 6)]))
poly_ = lambda p: Polygon(p).buffer(0)
def star(n, seed, on):
    r = random.Random(seed); P = []
    for i in range(10): a = -math.pi / 2 + i * math.pi / 5; R = (52 if i % 2 == 0 else 24) + r.uniform(-2.5, 2.5); P.append((60 + math.cos(a) * R, 62 + math.sin(a) * R))
    g = Polygon(P); save(n, icon(n, [g], [(g, 28 + seed * 31, 3.1)] if on else [], seed=seed) if not on else Image.alpha_composite(rough(g.buffer(3), 120, 120, seed, (10, 9, 9)), rough(g.buffer(-3), 120, 120, seed + 3, (222, 176, 66), 2.0, 1.4)))
# билет: линии разрыва общие для картинки и для clip-path
TW, TH = 1400, 800
def tears():
    r = random.Random(12); V = [(50 + r.uniform(-2.2, 2.2) * (0 if i in (12,) else 1), i / 24 * 100) for i in range(25)]; H_ = [(i / 30 * 100, 50 + r.uniform(-3.2, 3.2) * (0 if i == 15 else 1)) for i in range(31)]; V[12] = H_[15] = (50, 50)
    up, dn, lf, rt = V[:13], V[12:], H_[:16], H_[15:]; Q = [[(0, 0)] + up + lf[::-1], up + rt + [(100, 0)], [(0, 100)] + lf + dn[1:], dn + [(100, 100)] + rt[::-1]]; return Q
def ticket(TW=TW, TH=TH):
    p = Plate(TW, TH, ox=0, oy=0, seed=81, worm=6.4, wob=2, line=0.01, gap=3.4); ed = []; n = 15
    for i in range(n): ed += [(36, 62 + (TH - 124) * i / n + 6), (18, 62 + (TH - 124) * i / n + 14), (18, 62 + (TH - 124) * (i + 1) / n - 14), (36, 62 + (TH - 124) * (i + 1) / n - 6)]
    g = poly_([(70, 24), (TW - 70, 24)] + [(TW - x, y) for x, y in ed] + [(TW - 70, TH - 24), (70, TH - 24)] + ed[::-1]); p.part(g, 0)
    fr = lambda d, w: box(d, d - 14, TW - d, TH - d + 14).difference(box(d + w, d - 14 + w, TW - d - w, TH - d + 14 - w)); p.part(fr(66, 40), .78); p.part(fr(118, 5), 0)
    return p
def bigticket(TW=TW, TH=TH, K=(210, 180)):
    p = ticket(TW, TH); im = p.bake(CRM, var=.02); a = np.asarray(im).copy(); bg = np.array(DK); al = im.split()[3]
    for f, x, y in ((e_cake, 244, 222), (e_table, TW - 244, 222), (e_eye, 244, TH - 218), (e_beach, TW - 244, TH - 218)): e = f().bake(CRM).resize(K, Image.LANCZOS); im.alpha_composite(e, (x - K[0] // 2, y - K[1] // 2))
    im.putalpha(al); return im
def outline():  # пустой билет: только пунктир разрывов и контур
    p = ticket(); g = p.ins; W, H = TW * S, TH * S; e = nd.binary_dilation(g, iterations=9) & ~g; im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for q in tears(): d.line([(x / 100 * W, y / 100 * H) for x, y in q + q[:1]], fill=255, width=21)
    e = (nd.binary_dilation(g, iterations=5) & ~nd.binary_erosion(g, iterations=18)) | ((np.asarray(im) > 127) & g); return out(e, TW, TH, (120, 118, 112), 5)
# коробка с пружиной и перчатка: плоская краска, чёрная тушь
RED, BLU, YEL, GRE, BON = (176, 52, 40), (56, 84, 134), (214, 168, 64), (62, 132, 82), (222, 212, 186)
class Color(Plate):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.pal = []; s.cm = np.zeros(s.ins.shape, np.uint8)
    def part(s, g, c, *a, **k): super().part(g, *a, **k); s.pal.append(c); s.cm[s.mask(g)] = len(s.pal); return s
    def bake(s):
        ln = s.line; s.line = .01; im = super().bake((255, 255, 255)); s.line = ln; a = np.asarray(im, np.float32); L = np.array([(8, 8, 9)] + s.pal, np.float32); c = np.asarray(Image.fromarray(nd.maximum_filter(s.cm, 5)[S // 2::S, S // 2::S]))[:s.h, :s.w]; rgb = L[c] * a[..., :3] / 255; return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), 'RGBA')
def toybox():
    p = Color(620, 360, ox=310, oy=20, seed=91, worm=5, gap=6.5, wob=1.6); f = lambda *l: [spl(q) if len(q) > 2 else q for q in l]
    p.part(poly_([(-230, 60), (-150, 10), (160, 10), (236, 60), (150, 104), (-150, 104)]), RED, 0); p.part(poly_([(-196, 60), (-136, 26), (146, 26), (202, 60), (140, 88), (-140, 88)]), (58, 26, 20), 0)
    p.part(poly_([(-236, 62), (-150, 106), (-146, 330), (-222, 268)]), RED, 0); p.part(poly_([(236, 62), (150, 106), (146, 330), (222, 268)]), RED, 0); p.part(poly_([(-152, 106), (152, 106), (148, 330), (-148, 330)]), RED, 0)
    p.part(poly_([(-216, 98), (-168, 124), (-164, 288), (-206, 252)]), BLU, .1); p.part(poly_([(216, 98), (168, 124), (164, 288), (206, 252)]), BLU, .1); p.part(poly_([(-126, 128), (126, 128), (122, 306), (-122, 306)]), YEL, .06)
    for i in range(4): x = -126 + i * 63; p.part(poly_([(x + 16, 129), (x + 47, 129), (x + 46, 305), (x + 17, 305)]), GRE if i % 2 else BLU, .1)
    p.part(C(0, 218, 66, 62), BON, 0); mask_c(p, 0, 214, .52)
    for x, y in ((-138, 118), (138, 118), (-134, 318), (134, 318), (-226, 84), (226, 84)): p.part(C(x, y, 8), YEL, 0)
    p.part(poly_([(226, 150), (284, 142), (286, 168), (226, 180)]), YEL, 0); p.part(poly_([(266, 136), (290, 134), (294, 222), (270, 224)]), YEL, 0); p.part(C(282, 232, 24), RED, 0); return p
def mask_c(p, x, y, k):
    T = lambda l: [(x + a * k, y + b * k) for a, b in l]; L = [spl(T(q)) for q in ([(-70, -40), (-44, -62), (-18, -42)], [(18, -42), (44, -62), (70, -40)], [(-6, -30), (-10, 6), (4, 12)], [(-62, 26), (0, 44), (62, 26)], [(-62, 26), (-34, 76), (0, 88), (34, 76), (62, 26)], [(-34, 36), (-30, 70)], [(0, 42), (0, 88)], [(34, 36), (30, 70)])]; p.lin |= p.lines(L, 4.2) & p.ins
    for d in (-1, 1): p.lin |= p.mask(A.translate(poly([(d * 58 * k, -14 * k), (d * 40 * k, -30 * k), (d * 20 * k, -14 * k), (d * 40 * k, -20 * k)]), x, y))
def glove():  # перчатка снизу держит край билета двумя пальцами; ось в манжете (0,0)
    p = Color(300, 300, ox=140, oy=260, seed=95, worm=5, gap=6, wob=1.5); f = lambda *l: [spl(q) for q in l]
    p.part(poly([(-52, -6), (0, 8), (52, -6), (58, -44), (0, -32), (-58, -44)]), RED, .1, f([(-54, -26), (0, -12), (54, -26)]), 4); p.part(limb([(34, -80), (66, -128), (58, -186)], [46, 42, 34]), BON, 0)
    p.part(poly([(-50, -42), (-66, -96), (-50, -140), (0, -154), (48, -138), (60, -92), (46, -42), (0, -32)]), BON, 0, f([(-22, -52), (-26, -82)], [(2, -48), (2, -82)], [(26, -52), (28, -80)]), 5)
    for x, h in ((-44, -196), (-10, -210), (24, -200)): p.part(limb([(x + 6, -120), (x - 2, (h - 120) / 2 - 6), (x + 4, h)], [40, 40, 34]), BON, 0)
    return p
if __name__ == '__main__':
    only = sys.argv[1:]; ok = lambda k: not only or k in only
    if ok('st'): paint('st1', 1300, 190, 101); paint('st2', 1300, 190, 207); paint('st3', 1000, 190, 303, tail=(0, 1)); paint('st3b', 900, 190, 611); paint('st4', 760, 200, 411); blot('st0', 210, 210, 77); blot('spl', 640, 520, 512, full=.62, cn=.32)
    if ok('bt'): oval('bt', 1200, 300, 21, GRN, back=(8, 8, 9, 240)); oval('btr', 1200, 300, 33, BUR, back=(8, 8, 9, 240)); oval('bta', 1200, 300, 45, (120, 118, 112), fill=False, back=(8, 8, 9, 190)); oval('btk', 620, 230, 57, (120, 118, 112), fill=False, back=(8, 8, 9, 225)); oval('tipb', 900, 230, 83, (120, 118, 112), fill=False, back=(8, 8, 9, 235)); oval('btd', 300, 300, 69, (120, 118, 112), fill=False, back=(8, 8, 9, 215))
    if ok('fr'):
        for i, (a, b, sd) in enumerate(((330, 380, 5), (210, 260, 9), (270, 300, 14), (300, 200, 23))): g = corner(sd, a, b); fx = -1 if i in (1, 2) else 1; fy = -1 if i > 1 else 1; g = A.scale(g, fx, fy, origin=(0, 0)); save(f'fr{i + 1}', rough(g, 500, 500, 60 + i, (122, 121, 119), 2.5, 1.2, ox=90 if fx > 0 else 410, oy=90 if fy > 0 else 410))
    if ok('ic'): icons(); [star(f'sr{i + 1}', i + 1, True) for i in range(3)]; star('sr0', 9, False)
    if ok('tk'): save('tk', bigticket()); save('tkp', bigticket(900, 1180, (230, 197))); save('tko', outline()); json.dump(['polygon(' + ','.join(f'{x:.1f}% {y:.1f}%' for x, y in q) + ')' for q in tears()], open('/tmp/wrk/site/tears.json', 'w'))
    if ok('toy'): save('toy', toybox().bake()); save('glove', glove().bake())
