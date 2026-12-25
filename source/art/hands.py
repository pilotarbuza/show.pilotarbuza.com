# 13 рук: у каждой открытая ладонь и три хвата (канапе, тарталетка, бутерброд). Рука смотрит вправо, 1100×375
from food import *
W_, H_ = 1100, 375
POSE = {
 'o': dict(f=[[(792, 128), (838, 84), (874, 34)], [(818, 140), (900, 96), (972, 60)], [(828, 168), (930, 146), (1030, 132)], [(824, 204), (924, 212), (1014, 226)]], th=[(778, 240), (828, 290), (884, 338)]),
 'a': dict(f=[[(790, 128), (838, 80), (892, 44)], [(812, 138), (884, 92), (940, 84), (958, 116)], [(824, 156), (896, 116), (948, 112), (966, 142)], [(828, 184), (900, 142), (960, 146), (984, 180)]], th=[(778, 240), (850, 268), (930, 248), (974, 216)]),
 'b': dict(f=[[(792, 118), (868, 52), (950, 34), (1006, 58)], [(812, 134), (890, 88), (974, 74), (1024, 102)], [(824, 162), (900, 128), (974, 118), (1014, 146)], [(826, 194), (890, 172), (950, 164), (984, 188)]], th=[(778, 246), (846, 306), (930, 326), (992, 306)]),
 'c': dict(f=[[(792, 126), (868, 84), (948, 72), (1004, 92)], [(812, 142), (890, 112), (972, 104), (1020, 126)], [(824, 166), (900, 142), (972, 136), (1008, 160)], [(826, 194), (890, 178), (948, 174), (980, 196)]], th=[(778, 244), (846, 290), (930, 302), (988, 280)])}
ITEM = {'a': ('canape', 972, 186, 1.0, -6), 'b': ('olivie', 972, 196, .98, 6), 'c': ('caviar', 968, 190, 1.02, -4)}
SZ = {'canape': (152, 118), 'olivie': (211, 235), 'caviar': (177, 139)}
def item(pose, n=0):
    n, x, y, k, r = ITEM[pose]; s = {'canape': skewer, 'olivie': tart, 'caviar': bread}[n](); w, h = SZ[n]; return f'<g class="it" transform="translate({x} {y}) rotate({r}) scale({k}) translate({-w/2} {-h/2})">{s}</g>'
def tipdir(p): a, b = p[-2], p[-1]; L = math.dist(a, b); return (b[0] - a[0]) / L, (b[1] - a[1]) / L
def shade(s, c, dy=-9, dx=-3): return F(s.difference(A.translate(s, dx, dy)).buffer(-.6), c)
def light(s, c, dy=9): return F(s.buffer(-7).difference(A.translate(s.buffer(-7), 2, dy)).buffer(-2.2).buffer(1.4), c)
def nail(p, w, c, kind):
    (x, y), (dx, dy) = p[-1], tipdir(p); a = math.degrees(math.atan2(dy, dx))
    if kind == 'long': d = f'M-10 {f(-w*.34)}Q12 {f(-w*.42)} 56 0Q12 {f(w*.42)} -10 {f(w*.34)}Q-17 0 -10 {f(-w*.34)}Z'
    elif kind == 'claw': d = f'M4 {f(-w*.30)}Q28 {f(-w*.26)} 40 6Q22 {f(w*.22)} 4 {f(w*.22)}Z'
    else: d = f'M-8 {f(-w*.30)}Q12 {f(-w*.36)} {f(w*.46)} 0Q12 {f(w*.36)} -8 {f(w*.30)}Q-14 0 -8 {f(-w*.30)}Z'
    return G(P(d, c, LN, 3) + L(f'M-2 {f(-w*.14)}L{f(w*.2)} {f(-w*.12)}', 2.6, '#FFFFFF', 'opacity=".75"'), x, y, 1, a)
def hand(pose, sk, dk, lt, w=(40, 44, 46, 44, 50), taper=.74, nl=None, kind='short', palm=None, knuck=True, ex='', hole=None, over=None):
    """задний слой, предмет, передний слой"""
    q = POSE[pose]; pal = palm or [(716, 118), (770, 100), (828, 118), (856, 168), (850, 214), (812, 254), (762, 262), (716, 250)]
    pal = poly(pal); fs = [limb(p, [w[i] * 1.06, w[i], w[i] * .94, w[i] * taper][:len(p) - 1] + [w[i] * taper]) for i, p in enumerate(q['f'])]; th = limb(q['th'], [w[4] * 1.25, w[4], w[4] * .9][:len(q['th']) - 1] + [w[4] * .72])
    N = lambda i: nail(q['f'][i] if i < 4 else q['th'], w[i] * taper / .8, nl, kind) if nl else ''
    def one(s, i=None):
        o = P(s, sk) + clip(s, shade(s, dk) + (light(s, lt) if lt else '')) + P(s, 'none')
        return o
    def fold(p, k): (a, b) = p[1], p[2] if len(p) > 2 else p[1]; x, y = p[1]; dx, dy = tipdir(p[:2]); r = w[0] * .30; return L([(x - dy * r - 3, y + dx * r * -1), (x + dx * 5, y + dy * 5), (x + dy * r - 3, y - dx * r * -1)], 2.6)
    if pose == 'o':
        s = soft(unary_union([pal, th] + fs), 9); o = one(s) + ''.join(N(i) for i in range(5))
        if knuck: o += L([(806, 150), (832, 142)], 3) + L([(816, 182), (842, 178)], 3) + L([(796, 226), (822, 236), (836, 254)], 3) + L([(752, 226), (776, 200), (780, 170)], 3)
        if over: o += over(pose, s, q)
        return '', o
    if pose == 'a': back = one(fs[0]) + N(0) + one(fs[1]) + N(1) + one(fs[2]) + N(2); m = soft(unary_union([pal, fs[3], th]), 9); front = one(m) + N(3) + N(4)
    else: back = one(pal); front = ''.join(one(fs[i]) + N(i) for i in (0, 1, 2)) ; m = soft(unary_union([pal, fs[3], th]).difference(Point(935, 246).buffer(0.1)), 7); front += one(m) + N(3) + N(4)
    if knuck: front += L([(806, 214), (836, 214), (856, 228)], 3) + L([(752, 226), (772, 200)], 3)
    if over: front += over(pose, m, q)
    return back, front
def sleeve(w0, w1, x1, c, dk, lt=None, pat='', wob=3, seed=1, x0=-30):
    r = random.Random(seed); n = 9; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; up = [(x, 188 - (w0 + (w1 - w0) * i / n) / 2 + r.uniform(-wob, wob)) for i, x in enumerate(xs)]; dn = [(x, 190 + (w0 + (w1 - w0) * i / n) / 2 + r.uniform(-wob, wob)) for i, x in enumerate(xs)]
    s = Polygon(dense(up) + dense(dn)[::-1]).buffer(0); return s, P(s, c) + clip(s, pat + shade(s, dk, -15, 0) + (light(s, lt, 10) if lt else '')) + P(s, 'none')
def cuff(x, w, h, c, dk, ribs=0, rc=None, wob=0):
    s = round_(poly([(x, 188 - h / 2), (x + w * .5, 186 - h / 2 - 3), (x + w, 188 - h / 2 + 2), (x + w + 5, 189), (x + w, 190 + h / 2 - 2), (x + w * .5, 192 + h / 2 + 3), (x, 190 + h / 2), (x - 5, 189)]), 5)
    return P(s, c) + clip(s, shade(s, dk, -12, 0) + ''.join(L([(x - 4, y), (x + w + 6, y + (189 - y) * .04)], 3, rc or LN) for y in [189 - h / 2 + h * (i + 1) / (ribs + 1) for i in range(ribs)])) + P(s, 'none')
def fluff(x, w, h, c, dk):   # меховой манжет
    p = []; n = 9
    for i in range(n): p.append((x + (i % 2) * -0 + w + (10 if i % 2 else 0), 189 - h / 2 + h * i / (n - 1)))
    r = random.Random(3); top = [(x + w * i / 4, 189 - h / 2 - (12 if i % 2 else 0)) for i in range(4)]; bot = [(x + w * i / 4, 189 + h / 2 + (12 if i % 2 else 0)) for i in range(4)]; lf = [(x - (10 if i % 2 else 0), 189 + h / 2 - h * i / (n - 1)) for i in range(1, n - 1)]
    s = poly(top + p + bot[::-1] + lf); return P(s, c) + clip(s, shade(s, dk, -14, 0)) + P(s, 'none') + ''.join(L([(a, b), (a + 9, b + 5), (a + 7, b + 14)], 2.8) for a, b in [(x + 16, 130), (x + 34, 168), (x + 14, 204), (x + 38, 232), (x + 20, 176)])
def flake(x, y, r, c, w=4):
    s = ''
    for i in range(6):
        a = i * math.pi / 3; ca, sa = math.cos(a), math.sin(a); s += f'M0 0L{f(r*ca)} {f(r*sa)}'
        for t in (.55, .8):
            for q in (-1, 1): b = a + q * .7; s += f'M{f(r*t*ca)} {f(r*t*sa)}l{f(r*.28*math.cos(b))} {f(r*.28*math.sin(b))}'
    return G(L(s, w, c), x, y)
def hairs(pts, c='#3A1A10'): return ''.join(L([(x, y), (x + 5, y - 7), (x + 13, y - 9)], 2.6, c) for x, y in pts)
H = {}; SL = {}
def add(n, sl, **k):
    SL[n] = sl, CUFF.get(n, '')
    for p in 'oabc':
        b, fr = hand(p, **k); H[n, p] = '@s' + b + ('@' + ITEM[p][0] if p != 'o' else '') + fr + '@c'
CUFF = {}
SK, SKD, SKL = '#F7B58C', '#E08F66', '#FFD3B4'
# 1. кожаный рукав, перчатка с ножницами
_, s = sleeve(170, 132, 726, '#2B2A33', '#17161D', None, ''.join(L([(x, 96), (x + 30, 124), (x - 6, 156), (x + 34, 190), (x - 4, 226), (x + 28, 262), (x, 292)], 7, '#8C8B99') for x in range(30, 700, 88)), 7)
CUFF[1] = cuff(690, 52, 150, '#3A3944', '#1D1C24') + P('M700 150h34v78h-34z', '#D9DBE3', LN, 4) + L('M708 168h18M708 188h18M708 208h18', 3)
def blades(pose, s, q):
    o = ''
    for i, p in enumerate(q['f'][:4]):
        (x, y), (dx, dy) = p[-1], tipdir(p); a = math.degrees(math.atan2(dy, dx)); o += G(P('M-34 -13L6 -11Q46 -9 74 2Q40 14 -34 12Z', '#D5DAE4', LN, 3.6) + L('M-26 2L58 2', 2.4, '#8D94A6') + C(-20, 0, 4.4, '#8D94A6', LN, 2.4) + (P('M-44 -20h15v40h-15z', '#2E86E8', LN, 3.2) if i % 2 else P('M-44 -19h11v38h-11z', '#6A6978', LN, 3.2)), x, y, .72 if pose != 'o' else .84, a)
    return o
add(1, s, sk='#34333D', dk='#1C1B22', lt='#5A5966', w=(38, 42, 44, 42, 50), over=blades)
# 2. рукав со снежинками, длинные зелёные пальцы
_, s = sleeve(178, 150, 660, '#E3262C', '#B0141B', '#F4595A', ''.join(flake(x, y, r, '#FFF3DC', 4.6) for x, y, r in [(60, 160, 30), (150, 226, 24), (240, 150, 32), (330, 222, 26), (420, 158, 28), (510, 226, 28), (590, 152, 26)]) + ''.join(C(x, y, 4, '#FFF3DC', None) for x, y in [(105, 130), (195, 190), (290, 246), (380, 190), (470, 200), (555, 190)]))
CUFF[2] = fluff(650, 70, 176, '#FFFDF4', '#DDD9CC')
add(2, s, sk='#8CC63F', dk='#5F9A28', lt='#B9E16C', w=(25, 27, 28, 27, 32), taper=.66, nl='#F4E27A', kind='claw', palm=[(700, 138), (764, 132), (824, 126), (846, 168), (838, 210), (800, 242), (756, 240), (700, 232)])
# 3. голая рука и огромный игрушечный кулак
_, s = sleeve(122, 104, 760, SK, SKD, SKL, hairs([(120, 170), (190, 200), (260, 172), (330, 206), (420, 180), (500, 208), (560, 176)]), 5)
CUFF[3] = P('M704 82Q742 72 748 92L752 286Q744 306 706 294Q688 190 704 82Z', '#B9E86A', LN, 4.6) + L('M722 92Q712 190 724 288', 4, '#7FB83A') + G(P('M-20 -4L18 -10L24 18L-16 26Z', '#FFD23E', LN, 3.4) + L('M-8 6L12 3M-7 14L10 11', 2.6), 690, 300, 1, 12)
add(3, s, sk='#3FA648', dk='#237A33', lt='#74CF6A', w=(56, 60, 62, 60, 66), taper=.9, palm=[(716, 88), (780, 70), (848, 96), (884, 160), (876, 230), (826, 286), (766, 300), (716, 288)])
# 4. свитер ёлочкой с пёрышками, детская ладонь с буквами
hb = ''.join(L([(x, 100 + r * 44), (x + 22, 122 + r * 44), (x + 44, 100 + r * 44)], 7, '#8E1119') for x in range(-20, 700, 44) for r in range(5))
fe = lambda x, y, r: G(P('M0 0Q10 -26 34 -34Q40 -12 14 4Z', '#FFF3DC', LN, 3) + L('M2 0L26 -24', 2.2), x, y, 1, r)
_, s = sleeve(176, 142, 690, '#D93A3F', '#A81F28', None, hb, 5); s += fe(90, 118, -20) + fe(260, 104, 10) + fe(440, 118, -10) + fe(150, 278, 120) + fe(350, 270, 150) + fe(560, 262, 130)
CUFF[4] = cuff(676, 60, 144, '#C22B33', '#8E1119', 6, '#7C0D15')
def letters(pose, s, q): return ''.join(G(T(c, 0, 9, 25, '#2747C9', 'Shantell Sans', 'text-anchor="middle"'), *(p[1] if pose == 'o' else p[2])) for c, p in zip('ДАЙ!', q['f'])) + (G(L('M0 -9L3 -2L10 -2L4 3L7 10L0 6L-7 10L-4 3L-10 -2L-3 -2Z', 3, '#E3262C'), 778, 190) if 1 else '')
add(4, s, sk='#FFC9A6', dk='#EE9F78', lt='#FFE2CC', w=(40, 43, 44, 43, 48), taper=.86, over=letters, nl='#FFE4D2')
# 5. рыжая лапа
cur = ''.join(L([(x, y), (x + 14, y - 12), (x + 26, y), (x + 14, y + 8), (x + 10, y - 1)], 4, '#C4590F') for x in range(0, 720, 62) for y in (130 + (x // 62 % 2) * 18, 176 + (x // 62 % 2) * 14, 224 + (x // 62 % 2) * 12))
def curly(x0, x1, w, c, dk):
    p = []; n = 15
    for i in range(n): p.append((x0 + (x1 - x0) * i / (n - 1), 189 - w / 2 - (13 if i % 2 else 0)))
    b = [(x, 378 - y) for x, y in p]; s = poly(p + b[::-1]); return P(s, c) + clip(s, shade(s, dk, -16, 0) + cur) + P(s, 'none')
s = curly(-30, 740, 150, '#F28A2E', '#C9620F')
def pads(pose, s, q):
    o = ''.join(L([(x, y), (x + 9, y - 6), (x + 18, y - 2)], 3.4, '#C4590F') for x, y in [(748, 150), (760, 196), (752, 236), (790, 168)])
    return o + (''.join(L([(p[1][0] - 6, p[1][1] - 12), (p[1][0] + 5, p[1][1]), (p[1][0], p[1][1] + 12)], 4, '#C4590F') for p in q['f'][1:]) if pose == 'o' else '')
def stub(P_, k): return [(792 + (x - 792) * k, y) if x > 792 else (x, y) for x, y in P_]
_sv = {k: dict(f=[list(p) for p in v['f']], th=list(v['th'])) for k, v in POSE.items()}
POSE['o'] = dict(f=[[(800, 126), (850, 94), (896, 74)], [(824, 140), (892, 118), (944, 106)], [(830, 172), (904, 166), (960, 164)], [(824, 208), (894, 220), (944, 230)]], th=[(782, 244), (828, 276), (868, 298)])
add(5, s, sk='#F28A2E', dk='#C9620F', lt='#FFB45E', w=(56, 60, 62, 60, 58), taper=.96, nl='#FFF6E0', kind='claw', over=pads, knuck=False); POSE.update(_sv)
# 6. реглан, красные ногти
_, s = sleeve(164, 124, 560, '#D8242B', '#A2141B', '#F0585A', F('M-40 60L250 60L330 320L-40 320Z', '#F58A33') + L('M252 90L330 292', 5), 5)
_, a6 = sleeve(98, 86, 740, SK, SKD, SKL, '', 2, 4, 520); s = a6 + s + cuff(540, 40, 128, '#F58A33', '#C9620F') + G(L('M0 0C-14 -20 -34 0 0 22C34 0 14 -20 0 0M-20 30L24 -14', 4, '#2747C9'), 660, 182)
add(6, s, sk=SK, dk=SKD, lt=SKL, w=(32, 35, 36, 35, 42), taper=.72, nl='#D3122B', kind='short')
# 7. синий рукав с лампасами
_, s = sleeve(172, 146, 690, '#2C56C8', '#1A3790', '#5C83E6', L([(-20, 160), (300, 164), (720, 166)], 17, '#C9E23B') + L([(-20, 206), (300, 206), (720, 204)], 17, '#C9E23B'), 5)
CUFF[7] = cuff(672, 64, 146, '#23479F', '#14296B', 7, '#142860')
add(7, s, sk='#C98458', dk='#A2623A', lt='#E3A67C', w=(40, 44, 46, 44, 50), nl='#EBB08C')
# 8. бордовый пиджак, волосатая рука с перстнем
_, s = sleeve(184, 156, 640, '#7C1622', '#520A14', '#A03040', L([(40, 110), (90, 180), (60, 260)], 4) + L([(300, 116), (330, 190), (310, 250)], 4) + L([(500, 118), (520, 190), (505, 246)], 4), 6)
_, a8 = sleeve(112, 108, 752, '#D99A6C', '#B57448', '#EDBB93', '', 2, 7, 620)
s = a8 + hairs([(694, 158), (712, 186), (698, 212), (722, 232), (730, 160)]) + s; s = s + cuff(620, 62, 168, '#1D1B22', '#0C0B10') + C(640, 226, 8, '#FFC61A') + C(640, 252, 8, '#FFC61A')
def ringg(pose, s, q):
    p = q['f'][2]; a, b = p[0], p[1]; x, y = a[0] * .42 + b[0] * .58, a[1] * .42 + b[1] * .58; r = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); return hairs([(760, 140), (778, 160), (762, 186), (784, 206), (800, 150), (766, 226)]) + G(P('M-10 -27h20v54h-20z', '#FFC61A', LN, 3.6) + P('M-15 -13L0 -22L15 -13L12 12L-12 12Z', '#E0202B', LN, 3.4) + L('M-6 -10L2 -14', 3, '#FFB0B0'), x, y, .94, r)
add(8, s, sk='#D99A6C', dk='#B57448', lt='#EDBB93', w=(46, 50, 52, 50, 56), taper=.8, nl='#F2CFAE', over=ringg)
# 9. чёрный тонкий рукав, длинные чёрные ногти
_, s = sleeve(112, 88, 706, '#26242C', '#121116', '#4B4856', ''.join(L([(x, 140), (x + 14, 188), (x, 236)], 3.4, '#4B4856') for x in range(60, 680, 90)), 4)
CUFF[9] = cuff(690, 24, 92, '#3A3745', '#1B1922')
add(9, s, sk='#F6E3D6', dk='#D7B6A6', lt='#FFFFFF', w=(29, 31, 32, 31, 37), taper=.68, nl='#17151C', kind='long', palm=[(706, 146), (764, 126), (826, 124), (848, 168), (840, 212), (802, 246), (756, 246), (706, 232)])
# 10. синий рукав со снежинками, меховой манжет
_, s = sleeve(180, 156, 660, '#2E8DE0', '#1B65AE', '#6CB6F2', ''.join(flake(x, y, r, '#FFFFFF', 4.6) for x, y, r in [(50, 220, 28), (140, 150, 30), (235, 226, 26), (325, 154, 32), (425, 222, 26), (515, 154, 28), (600, 226, 24)]))
CUFF[10] = fluff(650, 78, 184, '#FFFFFF', '#CFDCE8')
add(10, s, sk='#FFD9C2', dk='#EBAA8E', lt='#FFEDE2', w=(36, 39, 40, 39, 46), nl='#7FC4F5')
# 11. перчатка в клетку «коза»
_, s = sleeve(160, 134, 690, '#2747C9', '#182E8C', '#5674E8', '', 6, 5); s += L([(40, 250), (120, 232), (210, 262), (300, 236)], 3.4, '#FFF3DC')
CUFF[11] = cuff(684, 50, 146, '#1C3399', '#101F63', 5, '#0E1B56') + ''.join(C(752 + (i % 2) * 3, 122 + i * 19, 10, ['#FFC61A', '#FF5C9E', '#39C6C0'][i % 3], LN, 3) for i in range(8))
def plaid(pose, s, q):
    g = ''.join(L([(x, 0), (x + 20, 375)], 7, '#8E0F18') for x in range(730, 1060, 38)) + ''.join(L([(700, y), (1080, y + 14)], 7, '#8E0F18') for y in range(20, 370, 38)) + ''.join(L([(x + 19, 0), (x + 39, 375)], 2.6, '#FFD9A0') for x in range(730, 1060, 38))
    return clip(s, g) + P(s, 'none') + L([(870, 250), (900, 290), (880, 330), (910, 352)], 3.2, '#FFFFFF')
P11 = dict(POSE['o']); POSE['o'] = dict(f=[[(792, 128), (850, 76), (906, 26)], [(818, 142), (880, 124), (898, 152), (866, 168)], [(828, 168), (890, 162), (904, 190), (868, 200)], [(824, 208), (930, 218), (1036, 234)]], th=[(778, 242), (840, 262), (888, 236), (896, 206)])
add(11, s, sk='#E0202B', dk='#A81019', lt=None, w=(38, 42, 43, 42, 46), taper=.86, over=plaid, knuck=False); POSE['o'] = P11
# 12. картонная перчатка силы с самоцветами
_, s = sleeve(124, 108, 640, '#E2A578', '#BF7B4C', '#F5C6A2', hairs([(100, 176), (210, 200), (330, 176), (450, 206)]), 5)
s += P('M560 104L742 84L748 292L566 278Q548 190 560 104Z', '#EE8B2D', LN, 4.6) + F('M566 250L748 262L748 292L566 278Z', '#BD6212') + L('M590 104L596 278M716 90L722 288', 4) + L('M612 140l16 -8l14 12l16 -10l16 12M612 236l16 -8l14 12l16 -10l16 12', 4, '#BD6212') + P('M628 178L650 160L674 178L668 204L634 204Z', '#39C6C0', LN, 4) + L('M640 178l10 -8', 3.4, '#FFF')
def gems(pose, s, q):
    c = ['#A24BE0', '#2E86E8', '#E3262C', '#FFC61A']; o = P('M744 176L772 150L804 168L800 204L760 212Z', '#4DBB4A', LN, 4) + L('M758 178l14 -12', 3.6, '#D9FFD0')
    for i, p in enumerate(q['f']): a, b = p[0], p[1]; x, y = a[0] * .62 + b[0] * .38, a[1] * .62 + b[1] * .38; o += C(x, y, 11.5, c[i], LN, 3.4) + C(x - 3, y - 4, 3, '#FFFFFF', None)
    if pose == 'o': o += ''.join(L([(p[1][0] + 8 - 3, p[1][1] - 20), (p[1][0] + 10, p[1][1] + 19)], 3.4) for p in q['f'])
    return o
add(12, s, sk='#EE8B2D', dk='#BD6212', lt='#FFB565', w=(42, 46, 48, 46, 54), taper=.94, over=gems, knuck=False)
# 13. розовый рукав, бусы, мятные ногти
_, s = sleeve(170, 146, 670, '#FF8FBE', '#DB5C93', '#FFC0DA', L([(120, 116), (140, 190), (126, 262)], 4, '#DB5C93') + L([(360, 118), (384, 190), (366, 258)], 4, '#DB5C93'), 7)
CUFF[13] = cuff(646, 62, 150, '#F573AB', '#C9447F', 7, '#C03A76') + ''.join(C(730 + (i % 2) * 3, 128 + i * 18, 9.6, ['#FFFFFF', '#FFC61A', '#8A5BE0', '#39C6C0'][i % 4], LN, 3) for i in range(7)) + ''.join(C(754 + (i % 2) * 3, 120 + i * 20, 8, ['#E0202B', '#FFF3DC'][i % 2], LN, 3) for i in range(7))
add(13, s, sk='#FFCFAF', dk='#EDA17C', lt='#FFE6D4', w=(33, 36, 37, 36, 43), taper=.74, nl='#7FE0C0')
RAW = {'s': {n: list(v) for n, v in SL.items()}, 'h': {f'{n}{p}': v for (n, p), v in H.items()}, 'i': {ITEM[p][0]: item(p) for p in 'abc'}}
for (n, p), v in H.items():
    for q in 'abc': v = v.replace('@' + ITEM[q][0], RAW['i'][ITEM[q][0]])
    put(f'h{n}{p}', W_, H_, v.replace('@s', SL[n][0]).replace('@c', SL[n][1]))
if __name__ == '__main__':
    import sys; sheet([f'h{n}{p}' for n in range(1, 14) for p in 'oabc'], '/tmp/hands.png', 4, 470); print(len(json.dumps(RAW)) // 1024, 'КБ')
