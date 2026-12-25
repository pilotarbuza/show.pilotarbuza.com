# Декор стола, фон, мухобойка, бантики
from food import *
import random
def fir(x, y, r, n=7, c='#2F7D3B', L_=70):
    s = ''
    p = [(0, 0), (L_ * .5, -5), (L_, 2)]
    s += L(p, 5, '#6B3A1E')
    for i in range(n):
        t = i / n; a, b = L_ * t, -5 * math.sin(t * 3)
        for q in (-1, 1): s += L([(a, b), (a + 14, b + q * 11), (a + 22, b + q * 20)], 6.5, LN) + L([(a, b), (a + 14, b + q * 11), (a + 22, b + q * 20)], 3.6, c)
    return G(s, x, y, 1, r)
def bottle(c1, c2, liq, lab, txt, cap):
    b = 'M70 8L118 8Q124 60 128 104Q174 134 176 196L180 452Q178 486 146 488L42 488Q12 486 10 452L14 196Q16 134 62 104Q66 60 70 8Z'
    s = P(b, c1, LN, 6) + clip(b, F('M0 150H190V500H0Z', liq) + F('M130 100Q190 130 190 500H146Q160 300 130 100Z', c2) + ''.join(C(x, y, r, 'none', '#FFFFFF', 2.6) for x, y, r in [(46, 170, 6), (62, 440, 8), (120, 428, 5), (90, 160, 4)]) + F('M28 170Q36 142 52 128L58 132Q42 150 40 450L28 452Z', 'rgba(255,255,255,.45)')) + P(b, 'none', LN, 6)
    l = 'M8 236Q94 254 182 236L184 392Q94 412 8 392Z'; s += P(l, lab, LN, 5) + clip(l, F('M0 372H190V410H0Z', c2) + ''.join(P(f'M{x} 262l5 13h14l-11 9l4 14l-12 -8l-12 8l4 -14l-11 -9h14z', '#FFC61A', LN, 2.4) for x in (36, 94, 152))) + G(T(txt, 0, 0, 40, '#FFF3DC', 'Dela Gothic One', 'text-anchor="middle"'), 95, 348, 1, -4)
    return s + P('M62 -8Q94 -18 126 -8L124 24Q94 32 64 24Z', cap, LN, 5) + L('M74 -6v26M86 -9v28M98 -9v28M110 -7v26', 3)
def flame(x, y, k=1): return G(P('M0 0Q-20 -20 -8 -44Q-4 -30 2 -34Q0 -56 12 -70Q12 -46 22 -32Q32 -12 0 0Z', '#FF9A1F', LN, 4) + F('M2 -4Q-8 -16 0 -30Q12 -22 12 -10Q8 -4 2 -4Z', '#FFE45C'), x, y, k)
def candle(x, y, w, h, c, d, k=1): 
    b = f'M{x} {y}V{y+h}Q{x+w/2} {y+h+14} {x+w} {y+h}V{y}Z'; s = P(b, c, LN, 5) + clip(b, F(f'M{x+w*.66} {y-20}H{x+w+5}V{y+h+20}H{x+w*.66}Z', d)) + C(x + w / 2, y, w / 2, '#FFF3DC', LN, 5, w * .17)
    s += P(f'M{x+4} {y+3}Q{x+6} {y+46} {x+13} {y+46}Q{x+20} {y+46} {x+20} {y+20}Q{x+26} {y+74} {x+34} {y+74}Q{x+40} {y+72} {x+40} {y+10}Z', '#FFF3DC', LN, 4) + L([(x + w / 2, y), (x + w / 2 + 1, y - 14)], 5); return s + flame(x + w / 2 + 1, y - 10, .9)
def cone(x, y, k=1, r=0):
    s = P(poly([(0, -50), (30, -26), (34, 10), (18, 42), (-18, 42), (-34, 10), (-30, -26)]), '#8A4B22', LN, 4)
    for j, (yy, n, w) in enumerate([(-30, 2, 17), (-10, 3, 20), (12, 3, 20), (32, 2, 18)]):
        for i in range(n): xx = (i - (n - 1) / 2) * w * 1.05; s += P(f'M{f(xx-w*.52)} {yy-6}Q{f(xx)} {yy+18} {f(xx+w*.52)} {yy-6}Q{f(xx)} {yy-14} {f(xx-w*.52)} {yy-6}Z', ['#B8703A', '#A25F2E'][j % 2], LN, 3)
    return G(s, x, y, k, r)
def berry(x, y, r=11): return C(x, y, r, '#E3262C', LN, 3.4) + C(x - 3, y - 4, 2.8, '#FFC9C4', None)
def moose(ball=0):  # лось в красной толстовке
    ant = lambda q: G(P(poly([(20, 0), (40, -30), (30, -60), (48, -92), (62, -64), (76, -100), (92, -66), (112, -92), (116, -54), (138, -56), (122, -18), (84, 2), (50, 12)]), '#E9B872', LN, 5) + L([(44, -4), (72, -26), (100, -40)], 3.4, '#B98242'), 150 + q * 26, 92, 1, 0, q)
    s = ant(-1) + ant(1)
    s += P('M54 420Q40 300 82 270Q150 236 218 270Q262 300 248 420Q250 470 200 470L104 470Q54 470 54 420Z', '#D8242B', LN, 6) + clip('M54 420Q40 300 82 270Q150 236 218 270Q262 300 248 420Q250 470 200 470L104 470Q54 470 54 420Z', F('M200 250Q270 300 262 480L190 480Q230 360 200 250Z', '#A8141B') + F('M96 392H206V440H96Z', '#B71A21') + L('M96 392H206V440H96Z', 4)) + G(T('ДА', 0, 0, 46, '#FFF3DC', 'Dela Gothic One', 'text-anchor="middle"'), 150, 372, 1, -5)
    s += P(limb([(66, 300), (30, 360), (44, 410)], [54, 50, 40]), '#D8242B', LN, 5) + C(48, 420, 21, '#B9713F', LN, 5) + P(limb([(234, 300), (272, 356), (258, 408)], [54, 50, 40]), '#A8141B', LN, 5) + C(254, 418, 21, '#B9713F', LN, 5)
    s += C(108, 474, 34, '#B9713F', LN, 5, 22) + C(194, 474, 34, '#B9713F', LN, 5, 22)
    s += P('M52 128Q30 108 22 124Q24 148 60 148Z', '#B9713F', LN, 5) + P('M248 128Q270 108 278 124Q276 148 240 148Z', '#B9713F', LN, 5)
    h = poly([(150, 70), (208, 92), (222, 140), (236, 200), (212, 250), (150, 264), (88, 250), (64, 200), (78, 140), (92, 92)]); s += P(h, '#C67F48', LN, 6) + clip(h, F('M206 80Q262 160 220 270L190 262Q222 200 196 80Z', '#9C5C2C')) + P(poly([(150, 178), (206, 186), (222, 216), (200, 248), (150, 258), (100, 248), (78, 216), (94, 186)]), '#E9B07C', LN, 4) + C(122, 206, 9, '#5A2512', None, 0, 12) + C(178, 206, 9, '#5A2512', None, 0, 12) + L([(112, 232), (150, 244), (190, 230)], 4.4)
    for x in (124, 176): s += C(x, 150, 17, '#FFFFFF', LN, 4.4, 21) + C(x + 3, 155, 8, '#2A0F0A', None, 0, 10) + C(x, 150, 3, '#FFF', None)
    s += L([(104, 124), (122, 118), (138, 126)], 5) + L([(162, 126), (180, 116), (198, 124)], 5)
    s += P('M84 108Q88 52 150 46Q214 52 216 108Q150 86 84 108Z', '#D8242B', LN, 5) + P('M78 112Q150 82 222 112L220 132Q150 104 80 132Z', '#FFF3DC', LN, 5) + C(150, 42, 17, '#FFF3DC', LN, 5)
    if ball: s = s + G(bauble('#2747C9', '#182E8C', '#FFC61A'), 236, 330, .86, 8)
    return s
def bauble(c, d, b): 
    s = C(80, 104, 70, c, LN, 6); i = F('M112 34Q190 104 100 180Q150 110 112 34Z', d) + L([(4, 96), (40, 116), (80, 100), (120, 120), (160, 100)], 15, b) + L([(4, 128), (40, 146), (80, 130), (120, 150), (160, 128)], 6, '#FFF3DC')
    o = Point(80, 104).buffer(69, 40); return s + clip(o, i) + C(80, 104, 70, 'none', LN, 6) + F('M34 78Q42 54 62 48Q66 56 54 64Q44 74 42 88Q34 90 34 78Z', 'rgba(255,255,255,.75)') + P('M62 24h36v16h-36z', '#FFC61A', LN, 5) + L('M80 24Q66 4 80 2Q94 4 80 24', 5)
def globe():
    s = C(150, 146, 138, '#BFE6F2', LN, 6); o = Point(150, 146).buffer(136, 40)
    i = F('M0 204Q80 176 150 200Q230 178 300 206V300H0Z', '#FFFFFF') + G(P('M0 -86L34 -34L18 -36L44 4L20 0L52 44L-52 44L-20 0L-44 4L-18 -36L-34 -34Z', '#2F8D45', LN, 5) + L('M-24 2Q0 12 28 0M-14 -34Q0 -28 16 -36', 4, '#FFC61A') + ''.join(berry(x, y, 6) for x, y in [(-20, 26), (6, 18), (26, 30), (-4, -14)]), 72, 176) + G(moose(), 118, 82, .33) + ''.join(C(x, y, r, '#FFFFFF', None) for x, y, r in [(60, 70, 6), (110, 40, 5), (170, 60, 7), (220, 50, 5), (236, 110, 6), (40, 120, 5), (130, 90, 4), (252, 160, 5), (200, 24, 4)]) + F('M250 60Q300 146 238 240Q270 150 250 60Z', '#8FC8DA')
    return s + clip(o, i) + C(150, 146, 138, 'none', LN, 6) + F('M46 104Q58 62 96 44L102 54Q72 72 62 112Q50 116 46 104Z', 'rgba(255,255,255,.85)') + P('M56 262Q150 292 244 262L268 330Q150 366 32 330Z', '#D8242B', LN, 6) + clip('M56 262Q150 292 244 262L268 330Q150 366 32 330Z', F('M210 262L250 260L274 336L226 346Z', '#A8141B')) + G(T('шоу', 0, 0, 40, '#FFF3DC', 'Dela Gothic One', 'text-anchor="middle"'), 150, 326)
def phone():
    b = 'M26 8L204 2Q226 2 228 24L240 408Q240 432 218 434L38 440Q14 440 12 418L2 32Q2 10 26 8Z'
    s = P(b, '#E0202B', LN, 6) + clip(b, F('M200 0H244V440H214Z', '#A8141B')) + P('M26 28L104 26Q114 26 114 36L117 110Q117 120 107 120L30 122Q20 122 20 112L17 38Q17 28 26 28Z', '#B5151E', LN, 4.6)
    for x, y in ((44, 54), (46, 95), (88, 74)): s += C(x, y, 17, '#2A2A35', LN, 4) + C(x, y, 8, '#4F6BD8', None) + C(x - 4, y - 5, 3, '#FFF', None)
    s += G(P(cr([(math.cos(a) * (46 if i % 2 else 30), math.sin(a) * (46 if i % 2 else 30)) for i, a in enumerate([k * math.pi / 8 for k in range(16)])], True), '#FFC61A', LN, 4.4) + C(-10, -6, 5, LN, None) + C(12, -6, 5, LN, None) + L([(-14, 10), (0, 18), (16, 8)], 4.4), 168, 176, 1, 10)
    s += G(P('M-44 -20H44V22H-44Z', '#FFFFFF', LN, 4) + T('хо-хо', 0, 10, 27, '#2747C9', 'Shantell Sans', 'text-anchor="middle"'), 78, 222, 1, -14) + G(P('M0 26C-46 -4 -30 -38 0 -16C30 -38 46 -4 0 26Z', '#FF8FBE', LN, 4.4) + L('M-18 -8Q-16 -18 -8 -18', 4, '#FFF'), 176, 292, 1.1, 14)
    s += G(P('M0 -40L11 -13L40 -12L17 6L25 34L0 17L-25 34L-17 6L-40 -12L-11 -13Z', '#39C6C0', LN, 4.4), 74, 328, 1, -10) + G(T('НЕ БЕРИ', 0, 0, 27, '#FFF3DC', 'Dela Gothic One', 'text-anchor="middle"'), 132, 404, 1, -2); return s
def mandarin(leaf=1):
    s = C(74, 86, 62, '#FF8A1F', LN, 5.4, 56); s += clip(Point(74, 86).buffer(55, 30), F('M104 20Q170 90 92 150Q136 90 104 20Z', '#DB6409') + ''.join(C(x, y, 2.4, '#C9550A', None) for x, y in [(40, 80), (56, 104), (74, 116), (92, 92), (62, 66), (36, 100), (84, 70)])) + F('M28 74Q34 52 54 46Q58 54 46 60Q38 68 36 80Z', '#FFC88A') + L('M66 36L74 42L82 35M74 42V48', 4)
    return s + (P('M76 34Q92 2 134 10Q128 44 78 38Z', '#4C9B3E', LN, 5) + L([(82, 34), (104, 24), (124, 14)], 3, '#24571F') if leaf else '')
def bow(st=2):  # 2 целый, 1 половина, 0 пустой
    l = 'M60 44Q22 6 8 18Q0 44 8 74Q24 84 60 54Z'; r = 'M64 44Q102 6 116 18Q124 44 116 74Q100 84 64 54Z'; t1 = 'M56 54L34 104L50 98L58 108L64 58Z'; t2 = 'M68 54L90 104L74 98L66 108L60 58Z'
    c = lambda on: '#E0202B' if on else 'rgba(20,60,35,.55)'; d = lambda on: '#A8141B' if on else 'rgba(10,40,20,.5)'
    s = P(t1, c(st > 0), LN, 5) + P(t2, c(st > 1), LN, 5) + P(l, c(st > 0), LN, 5) + P(r, c(st > 1), LN, 5)
    if st > 0: s += F('M54 48Q24 40 14 26Q12 50 16 68Q30 62 54 52Z', d(1)) + L('M20 24Q36 26 50 42', 4, '#FF8A8A')
    if st > 1: s += F('M70 48Q100 40 110 26Q112 50 108 68Q94 62 70 52Z', d(1)) + L('M104 24Q90 26 76 42', 4, '#FF8A8A')
    return s + P('M50 36Q62 28 74 36Q80 48 74 62Q62 70 50 62Q44 48 50 36Z', '#FFC61A' if st else 'rgba(20,60,35,.8)', LN, 5)
def swat():  # мухобойка-ладонь
    s = P(limb([(196, 250), (250, 330), (330, 440)], [22, 20, 24]), '#FFF3DC', LN, 6) + P(limb([(286, 380), (330, 440)], [30, 32]), '#2747C9', LN, 6) + L('M292 396l22 -16M304 414l22 -16M318 432l22 -16', 4, '#FFF3DC')
    pal = poly([(96, 150), (150, 118), (206, 150), (220, 210), (196, 256), (140, 256), (100, 214)]); fs = [limb(p, w) for p, w in [([(104, 170), (62, 116), (34, 78)], [44, 42, 38]), ([(124, 142), (96, 72), (82, 26)], [46, 44, 38]), ([(154, 132), (146, 60), (146, 10)], [46, 44, 38]), ([(188, 146), (198, 80), (208, 34)], [46, 42, 36]), ([(208, 196), (250, 158), (280, 136)], [46, 42, 38])]]
    h = soft(unary_union([pal] + fs), 7); s += P(h, '#E0202B', LN, 6.5) + clip(h, F(h.difference(A.translate(h, -8, -8)), '#A8141B'))
    for x in range(104, 214, 24):
        for y in range(152, 250, 24): s += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{LN}"/>' if pal.buffer(-14).contains(Point(x + 6, y + 6)) else ''
    return s
def spark(): return ''.join(L([(50 + math.cos(a) * 12, 50 + math.sin(a) * 12), (50 + math.cos(a) * r, 50 + math.sin(a) * r)], 5, c) for a, r, c in [(i * math.pi / 8, 44 if i % 2 else 30, '#FFC61A' if i % 2 else '#FFFFFF') for i in range(16)]) + C(50, 50, 11, '#FFFFFF', None)
def lights(w, pts, seed=2):  # гирлянда
    r = random.Random(seed); q = dense(pts, False, 8); s = L(pts, 7, LN) + L(pts, 3, '#2F6B45')
    for i, (x, y) in enumerate(q[::3]): a = r.uniform(-30, 30); s += G(P('M-7 0h14v11h-14z', '#2F6B45', LN, 3.4) + P('M0 44Q-17 30 -11 14Q0 7 11 14Q17 30 0 44Z', '#FFD43A', LN, 4) + F('M-6 20Q-4 14 1 14Q-2 22 -3 30Q-8 26 -6 20Z', '#FFF7C9') , x, y, 1, a)
    return s
def cloth(w, h, vert):
    s = f'<rect width="{w}" height="{h}" fill="#17754A"/>'; k = 118 if not vert else 64
    for i in range(-1, int(w / k) + 2):
        for j in range(-1, int(h / k / 1.4) + 2):
            if (i + j) % 2 == 0: x, y = i * k, j * k * 1.4; s += f'<path d="M{f(x)} {f(y-k*.7)}L{f(x+k/2)} {f(y)}L{f(x)} {f(y+k*.7)}L{f(x-k/2)} {f(y)}Z" fill="#126340" transform="translate({f(k/2)} {f(k*.7)})"/>'
    s += ''.join(f'<path d="M{f(a)} {-20}L{f(a+ (h+40)/2.8)} {h+20}M{f(a+(h+40)/2.8)} {-20}L{f(a)} {h+20}" stroke="#2A9A66" stroke-width="{3 if not vert else 1.8}" stroke-dasharray="{"14 10" if not vert else "7 5"}" fill="none"/>' for a in [i * k * 2 - h / 2.8 for i in range(int(w / k) + 6)])
    if vert:
        s += f'<rect x="{w*.17}" y="-10" width="{w*.66}" height="{h+20}" fill="#D3222B" stroke="{LN}" stroke-width="3"/><path d="M{w*.205} -10V{h+10}M{w*.795} -10V{h+10}" stroke="#FFE9BE" stroke-width="2"/>' + G(f'<rect x="-92" y="-92" width="184" height="184" rx="4" fill="#A9161E" stroke="{LN}" stroke-width="3"/><rect x="-80" y="-80" width="160" height="160" fill="none" stroke="#FFE9BE" stroke-width="1.8" stroke-dasharray="6 4"/>', w / 2, 322, 1, 38)
    else:
        s += f'<path d="M-10 262L{w+10} 250V712L-10 700Z" fill="#D3222B" stroke="{LN}" stroke-width="6"/><path d="M-10 288L{w+10} 276M-10 674L{w+10} 686" stroke="#FFE9BE" stroke-width="4" fill="none"/>' + G(f'<rect x="-226" y="-226" width="452" height="452" rx="8" fill="#A9161E" stroke="{LN}" stroke-width="6"/><rect x="-202" y="-202" width="404" height="404" fill="none" stroke="#FFE9BE" stroke-width="4" stroke-dasharray="14 9"/>', w / 2 + 8, 470, 1, 45)
    return s
def main():
    put('t_bg', 1920, 980, cloth(1920, 980, 0) + lights(1920, [(-40, 86), (180, 40), (420, 92), (680, 36), (960, 82), (1240, 34), (1500, 88), (1740, 38), (1960, 84)]) + lights(1920, [(-40, 900), (220, 948), (480, 900), (760, 944), (1010, 898), (1290, 946), (1540, 900), (1780, 946), (1960, 902)], 5))
    put('t_bgm', 375, 667, cloth(375, 667, 1) + G(lights(700, [(-40, 40), (120, 100), (300, 44), (480, 104), (700, 40)]), 0, -8, .56) + G(lights(700, [(-40, 1230), (150, 1170), (330, 1226), (520, 1168), (720, 1230)], 4), 0, -8, .54))
    put('d_cola', 206, 520, bottle('#8E1A20', '#5C0C12', '#6A1015', '#E0202B', 'КОЛЯ', '#FFC61A'), -8, -22); put('d_fanta', 206, 520, bottle('#FF9A2E', '#D96A0A', '#FF8412', '#2747C9', 'ФАНЯ', '#4DBB4A'), -8, -22)
    put('d_candles', 360, 440, fir(150, 340, 200) + fir(170, 344, -18, 7) + fir(170, 356, 24, 6) + candle(66, 150, 62, 190, '#D8242B', '#A8141B') + candle(190, 196, 60, 150, '#FFC61A', '#D9920A') + candle(126, 92, 66, 262, '#F7F1DE', '#D8CDAE') + cone(92, 350, .92, -18) + berry(140, 366) + berry(160, 354, 9) + berry(206, 366) + cone(238, 356, .74, 22))
    put('d_moose', 320, 510, moose(), -10, -10); put('d_moose2', 350, 510, moose(1), -10, -10); put('d_globe', 304, 366, globe(), -2, -2); put('d_phone', 252, 450, phone(), -5, -4); put('d_mand', 150, 152, mandarin()); put('d_mand2', 150, 152, mandarin(0)); put('d_ball', 160, 184, bauble('#E0202B', '#A8141B', '#FFC61A'), 0, -4); put('d_ball2', 160, 184, bauble('#2747C9', '#182E8C', '#FF5C9E'), 0, -4)
    for i in (0, 1, 2): put('bow%d' % i, 124, 116, bow(i))
    put('swat', 370, 470, swat(), -4, -14); put('spark', 100, 100, spark())
    # вся сцена одним листом для просмотра
if __name__ == '__main__':
    main(); sheet(['t_bg'], '/tmp/bg.png', 1, 1000); sheet([k for k in ART if k[0] in 'dbs' and not k.startswith('t_')], '/tmp/dec.png', 6, 250)
