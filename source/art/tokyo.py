# «Джетлаг»: улица в Японии, четыре времени суток. Рисуем вектором, потом честно превращаем в пиксели
from ink import *
import subprocess, sys, random
from PIL import Image, ImageFilter
import numpy as np
W, H, VX, VY = 672, 302, 336, 158
MOOD = {
 'dawn': dict(sky=['#6B4FA0', '#D46A9A', '#FFB08A', '#FFE3B0'], fuji='#8A6BB0', snow='#FFE4EC', hill='#5A4684', wall=1.0, tint=('#FF7FA8', .20), win='#FFD98A', wa=.75, road='#5B4A72', line='#F6D7DF', leaf=['#E8486B', '#FF7A86', '#C22F58'], lamp=.8, sun=(300, 128, 20, '#FFF1C8')),
 'noon': dict(sky=['#2E8DE8', '#6CC2FF', '#B8E6FF', '#E9F8FF'], fuji='#6E93C8', snow='#FFFFFF', hill='#3E8A5A', wall=1.0, tint=('#FFFFFF', .02), win='#9FD4F0', wa=.7, road='#7A8296', line='#FFFFFF', leaf=['#E8402E', '#FF7A3A', '#C22A22'], lamp=.0, sun=None),
 'dusk': dict(sky=['#4A2C78', '#C8415A', '#FF7A3C', '#FFC75A'], fuji='#7A3D6E', snow='#FFC9A0', hill='#4A2650', wall=.9, tint=('#FF5A1E', .26), win='#FFC75A', wa=.95, road='#51354F', line='#FFD0A0', leaf=['#B82A2A', '#FF5A2A', '#8A1A2A'], lamp=1, sun=(352, 138, 26, '#FFF0B0')),
 'night': dict(sky=['#070A2A', '#121A52', '#24317E', '#3C4C9E'], fuji='#27346F', snow='#8FA4E0', hill='#141B48', wall=.42, tint=('#1A2A8A', .34), win='#FFE08A', wa=1, road='#1C2145', line='#8FA0E8', leaf=['#5A2456', '#7E2E66', '#3E1A48'], lamp=1, sun=(446, 66, 25, '#FFF6D0'))}
def q(s, d, h, w=1): return (VX + s * 300 * w / d, VY + (146 - h) / d)
def pg(p, c, x=''): return '<path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in p) + f'Z" fill="{c}" {x}/>'
def mixc(a, b, t): A_, B_ = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]; return '#%02X%02X%02X' % tuple(max(0, min(255, int(x + (y - x) * t))) for x, y in zip(A_, B_))
def scene(m):
    M = MOOD[m]; r = random.Random(3); k = M['wall']; dk = lambda c, t=1: mixc(c, '#0A0820', max(0, 1 - k * t)); s = '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{i/3*.62}" stop-color="{c}"/>' for i, c in enumerate(M['sky'])) + f'</linearGradient><radialGradient id="gl"><stop offset="0" stop-color="{M["win"]}" stop-opacity=".9"/><stop offset="1" stop-color="{M["win"]}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#g)"/>'
    if m == 'night': s += ''.join(f'<rect x="{r.randint(0,W)}" y="{r.randint(0,130)}" width="1.4" height="1.4" fill="#FFF" opacity="{r.uniform(.4,1):.2f}"/>' for _ in range(110))
    if M['sun']: x, y, R, c = M['sun']; s += ''.join(f'<circle cx="{x}" cy="{y}" r="{R*z}" fill="{c}" opacity="{o}"/>' for z, o in ((2.4, .10), (1.7, .16), (1.25, .25), (1, 1))) + (C(x - 8, y - 5, 5, '#E9DDA8', None) + C(x + 7, y + 8, 7, '#E9DDA8', None) + C(x + 9, y - 10, 3.4, '#E9DDA8', None) if m == 'night' else '')
    cl = {'dawn': '#FFC9C0', 'noon': '#FFFFFF', 'dusk': '#FF9A6A', 'night': '#3A488E'}[m]
    for x, y, z in [(236, 62, 1.1), (392, 40, .9), (300, 98, .7), (430, 104, .8), (330, 24, .6)]: s += f'<g opacity=".9" transform="translate({x} {y}) scale({z})">' + F('M-46 8Q-50 -4 -34 -4Q-30 -18 -14 -14Q-4 -26 10 -16Q28 -20 30 -4Q48 -4 46 8Z', cl) + F('M-46 8Q-20 2 46 8Q20 14 -46 8Z', mixc(cl, M['sky'][1], .35)) + '</g>'
    s += pg([(196, 160), (268, 104), (292, 84), (310, 78), (330, 82), (352, 100), (450, 160)], M['fuji']) + pg([(268, 104), (292, 84), (310, 78), (330, 82), (352, 100), (340, 98), (332, 106), (320, 97), (308, 108), (296, 98), (286, 106)], M['snow']) + F('M180 160Q230 138 280 150Q330 140 390 150Q440 138 500 160Z', M['hill'])
    if m == 'noon': s += G(F('M0 0L30 -5Q38 -6 40 -2L10 8Z', '#FFFFFF') + F('M12 2L2 -10L8 -10L22 -2ZM18 4L10 16L16 15L28 1Z', '#D4E4F4') + L('M-60 14L-6 3', 2, '#FFFFFF', 'opacity=".7"'), 402, 74, 1.1, -8)
    # дорога
    s += pg([(VX - 7, VY + 2), (VX + 7, VY + 2), (VX + 520, H), (VX - 520, H)], M['road'])
    for i in range(26): d = 1 + i * .32; y0 = VY + 146 / d; s += f'<path d="M0 {y0:.1f}H{W}" stroke="{mixc(M["road"], "#000000", .16)}" stroke-width="{1.4/d:.2f}"/>'
    for sd in (-1, 1): s += pg([q(sd, 1, 0, .62), q(sd, 1, 0, .67), q(sd, 14, 0, .67), q(sd, 14, 0, .62)], M['line']) + pg([q(sd, 1, 0, .75), q(sd, 1, 0, 1.4), q(sd, 14, 0, 1.4), q(sd, 14, 0, .75)], mixc(M['road'], '#C8B8C0', .28)) + pg([q(sd, 1, 0, .73), q(sd, 1, 0, .75), q(sd, 14, 0, .75), q(sd, 14, 0, .73)], mixc(M['road'], '#FFFFFF', .45))
    def tx(ch, d0, d1, w):   # крупные знаки на дороге в перспективе
        o = ''
        for p in ch: o += pg([(VX + (a - .5) * 2 * 300 * w / (d0 + (d1 - d0) * b), VY + 146 / (d0 + (d1 - d0) * b)) for a, b in p], M['line'], 'opacity=".92"')
        return o
    bar = lambda x0, y0, x1, y1: [(x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)]
    s += tx([bar(.46, 0, .54, 1), bar(.54, .34, .84, .46), bar(.22, .30, .30, 1), bar(.06, .90, .94, 1)], 2.8, 3.8, .30) + tx([bar(.1, .18, .9, .30), bar(.1, .46, .9, .58), bar(.46, 0, .54, .80), bar(.22, .76, .78, .9), bar(.22, .76, .30, 1)], 1.86, 2.4, .30) + tx([bar(.26, 0, .36, 1), bar(.06, .22, .56, .34), bar(.52, .22, .60, .86), bar(.60, .82, .94, .94), bar(.1, .60, .36, .70)], 1.28, 1.62, .30)
    # дома
    cols = ['#8A5A3C', '#B98A5A', '#6E4632', '#D8C09A', '#7C4A38', '#A87850']; lit = []
    for sd in (-1, 1):
        d = .62; i = 0 if sd < 0 else 2
        seg = []
        while d < 11: d1 = d * r.uniform(1.34, 1.6); seg.append((d, d1, r.uniform(150, 215) if i % 3 else r.uniform(225, 275), cols[i % 6], i)); d = d1; i += 1
        for d0, d1, h, c, i in seg[::-1]:
            c = dk(c); w = 1.0 + (i % 2) * .05; P_ = lambda a, b: q(sd, 1 / (1 / d0 + (1 / d1 - 1 / d0) * a), b, w)   # a: доля вдоль фасада
            z = [P_(0, 0), P_(0, h), P_(1, h), P_(1, 0)]; s += pg(z, c)
            for t in range(1, 9): s += pg([P_(0, h * t / 9), P_(0, h * t / 9 + 1.6), P_(1, h * t / 9 + 1.6), P_(1, h * t / 9)], mixc(c, '#000000', .22))
            ed = q(sd, d1, 0, w + .10); s += pg([P_(1, 0), P_(1, h), q(sd, d1, h, w + .3), q(sd, d1, 0, w + .3)], mixc(c, '#000000', .4))
            hw = h * .5
            # окно второго этажа с решёткой
            y0, y1 = h * .60, h * .84; wc = mixc(dk('#4A4058'), M['win'], M['wa'] * (1 if (i * 7 + (sd > 0) * 3) % 4 else .15)); s += pg([P_(.14, y0), P_(.14, y1), P_(.86, y1), P_(.86, y0)], mixc(c, '#000000', .55)) + pg([P_(.17, y0 + 3), P_(.17, y1 - 3), P_(.83, y1 - 3), P_(.83, y0 + 3)], wc)
            for t in range(1, 8): a = .17 + .66 * t / 8; s += pg([P_(a - .006, y0), P_(a - .006, y1), P_(a + .008, y1), P_(a + .008, y0)], mixc(c, '#000000', .5))
            s += pg([P_(.14, (y0 + y1) / 2 - 1), P_(.14, (y0 + y1) / 2 + 1), P_(.86, (y0 + y1) / 2 + 1), P_(.86, (y0 + y1) / 2 - 1)], mixc(c, '#000000', .5))
            # первый этаж: сёдзи и занавески
            wc = mixc(dk('#E8D8B8', .9), M['win'], M['wa']); s += pg([P_(.10, 4), P_(.10, h * .42), P_(.90, h * .42), P_(.90, 4)], mixc(c, '#000000', .6)) + pg([P_(.13, 14), P_(.13, h * .40), P_(.87, h * .40), P_(.87, 14)], wc)
            for t in range(1, 6): a = .13 + .74 * t / 6; s += pg([P_(a - .007, 4), P_(a - .007, h * .42), P_(a + .009, h * .42), P_(a + .009, 4)], mixc(c, '#000000', .55))
            nc = dk(['#C8283A', '#2747A8', '#2F7D5A', '#D8761E'][i % 4], 1.15)
            for t in range(5): a = .2 + t * .12; s += pg([P_(a, h * .27), P_(a, h * .42), P_(a + .108, h * .42), P_(a + .108, h * .27)], nc) + pg([P_(a + .035, h * .32), P_(a + .035, h * .37), P_(a + .073, h * .37), P_(a + .073, h * .32)], dk('#FFF3DC', 1.1))
            # козырёк и крыша
            for hh, o, tc in ((h * .46, .20, '#3B3F58'), (h, .26, '#30344C')):
                tc = dk(tc, 1.1); s += pg([q(sd, d0, hh + 16, w), q(sd, d1, hh + 16, w), q(sd, d1, hh - 4, w - o), q(sd, d0, hh - 4, w - o)], tc) + pg([q(sd, d0, hh - 4, w - o), q(sd, d1, hh - 4, w - o), q(sd, d1, hh - 9, w - o), q(sd, d0, hh - 9, w - o)], mixc(tc, M['sky'][2], .35))
                for t in range(1, 12): u = 1 / (1 / d0 + (1 / d1 - 1 / d0) * t / 12); s += f'<path d="M{q(sd,u,hh+16,w)[0]:.1f} {q(sd,u,hh+16,w)[1]:.1f}L{q(sd,u,hh-4,w-o)[0]:.1f} {q(sd,u,hh-4,w-o)[1]:.1f}" stroke="{mixc(tc, "#000000", .35)}" stroke-width="{1.5/u:.2f}"/>'
            # фонарики
            for t in ((.12, .5, .88) if i % 2 == 0 else (.3, .7)):
                u = 1 / (1 / d0 + (1 / d1 - 1 / d0) * t); x, y = q(sd, u, h * .385, w - .17); R = 15 / u; lit.append((x, y, R)); s += C(x, y, R * .78, mixc(dk('#D8303A'), '#FF7A4A', M['lamp'] * .8), None, 0, R) + ''.join(f'<path d="M{x-R*.74:.1f} {y+R*b:.1f}H{x+R*.74:.1f}" stroke="{dk("#7A1420")}" stroke-width="{.9/u:.2f}"/>' for b in (-.5, -.15, .2, .55)) + f'<rect x="{x-R*.4:.1f}" y="{y-R*1.18:.1f}" width="{R*.8:.1f}" height="{R*.26:.1f}" fill="#1A1420"/><rect x="{x-R*.4:.1f}" y="{y+R*.94:.1f}" width="{R*.8:.1f}" height="{R*.26:.1f}" fill="#1A1420"/>'
            # вертикальная вывеска
            if i % 2: 
                x, y = q(sd, d0 * 1.05, h * .88, w - .06); u = d0 * 1.05; ww, hh = 30 / u, 92 / u; x0 = x - (ww if sd > 0 else 0); bc = dk(['#E8C23A', '#E0406A', '#39B6C0', '#F0EAD8'][i % 4], 1.25) if m != 'night' else ['#FFE04A', '#FF4A8A', '#4AE8F0', '#FFF6D8'][i % 4]
                s += f'<rect x="{x0-2/u:.1f}" y="{y-2/u:.1f}" width="{ww+4/u:.1f}" height="{hh+4/u:.1f}" fill="#1A1420"/><rect x="{x0:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="{bc}"/>' + ''.join(f'<path d="M{x0+ww*.2:.1f} {y+hh*(b+.03):.1f}h{ww*.6:.1f}M{x0+ww*.5:.1f} {y+hh*(b-.05):.1f}v{hh*.17:.1f}M{x0+ww*.24:.1f} {y+hh*(b+.1):.1f}h{ww*.52:.1f}" stroke="#1A1420" stroke-width="{2.6/u:.2f}"/>' for b in (.12, .40, .68))
                if m == 'night': lit.append((x0 + ww / 2, y + hh / 2, hh * .5))
    # столбы и провода
    wr = mixc('#1A1626', M['sky'][0], .2)
    for sd, d in ((1, 4.6), (-1, 3.1), (1, 2.05), (-1, 1.45)): 
        x, y = q(sd, d, 0, .80); s += f'<rect x="{x-3.4/d:.1f}" y="{q(sd,d,330,.8)[1]:.1f}" width="{7/d:.1f}" height="{(330)/d:.1f}" fill="{wr}"/>' + ''.join(f'<rect x="{x-30/d:.1f}" y="{q(sd,d,b,.8)[1]:.1f}" width="{60/d:.1f}" height="{5/d:.1f}" fill="{wr}"/>' for b in (312, 286)) + f'<rect x="{x+4/d:.1f}" y="{q(sd,d,262,.8)[1]:.1f}" width="{16/d:.1f}" height="{26/d:.1f}" rx="{4/d:.1f}" fill="{wr}"/>'
    for y0, y1, sg in [(14, 40, 26), (24, 52, 22), (2, 28, 30), (50, 70, 14), (62, 84, 10)]: s += f'<path d="M-10 {y0}Q{VX-90} {y0+sg+34} {VX+60} {y1}T{W+10} {y0-6}" fill="none" stroke="{wr}" stroke-width="1.1"/>'
    # ночью машина и отражения
    if m == 'night':
        s += G(F('M-40 0V-16Q-38 -22 -28 -22L-18 -40Q-14 -44 0 -44Q14 -44 18 -40L28 -22Q38 -22 40 -16V0Z', '#C82A44') + F('M-20 -24L-13 -38H13L20 -24Z', '#1B2350') + F('M-38 -1h14v8h-14zM24 -1h14v8h-14z', '#0A0A18') + C(-29, -13, 5.4, '#FFF6C8', None) + C(29, -13, 5.4, '#FFF6C8', None) + F('M-12 -10h24v7h-24z', '#F0EAD8') + F('M-60 60L-30 -10H-26L-6 60ZM60 60L30 -10H26L6 60Z', 'rgba(255,246,200,.22)'), 408, 208, .74)
        s += ''.join(f'<ellipse cx="{x:.1f}" cy="{VY+146*(y2):.1f}" rx="{6+18*y2:.1f}" ry="{2+5*y2:.1f}" fill="{c}" opacity=".28"/>' for x, y2, c in [(150, .75, '#FF4A8A'), (240, .42, '#4AE8F0'), (520, .7, '#FFE04A'), (430, .38, '#FF7A4A'), (300, .3, '#FFE08A')])
    s += f'<rect width="{W}" height="{H}" fill="{M["tint"][0]}" opacity="{M["tint"][1]}" style="mix-blend-mode:soft-light"/>'
    if M['lamp']: s += ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R*3.1:.1f}" fill="url(#gl)" opacity="{.34*M["lamp"]:.2f}" style="mix-blend-mode:screen"/>' for x, y, R in lit)
    # клён сверху
    ml = 'M0 -9L2 -4L7 -7L5 -1L10 1L4 3L5 8L0 5L-5 8L-4 3L-10 1L-5 -1L-7 -7L-2 -4Z'
    s += L([(-10, -4), (80, 22), (170, 14), (232, 30)], 5, '#2A1418') + L([(90, 22), (130, 44)], 3, '#2A1418') + L([(682, -6), (600, 26), (520, 18), (462, 28)], 5, '#2A1418') + L([(590, 26), (556, 50)], 3, '#2A1418')
    for i in range(230):
        a = r.choice([0, 0, 1, 1, 1]); x = r.gauss(70, 74) if a == 0 else r.gauss(606, 78); y = abs(r.gauss(0, 24)) + 4; s += f'<path d="{ml}" fill="{r.choice(M["leaf"])}" transform="translate({x:.1f} {y:.1f}) rotate({r.randint(0,180)}) scale({r.uniform(.7,1.35):.2f})"/>'
    for i in range(16): s += f'<path d="{ml}" fill="{r.choice(M["leaf"])}" transform="translate({r.randint(40,630)} {r.randint(90,296)}) rotate({r.randint(0,180)}) scale({r.uniform(.4,.8):.2f})"/>'
    return s
def shoji(half):  # створка: тёмная решётка, снизу глухая панель, за бумагой размытые тёплые огни
    w, h = 336, 302; r = random.Random(half); s = f'<defs><filter id="b"><feGaussianBlur stdDeviation="11"/></filter></defs><rect width="{w}" height="{h}" fill="#F3D9A2"/><g filter="url(#b)">' + ''.join(C(r.randint(0, w), r.randint(0, 220), r.randint(12, 40), r.choice(['#FFB45A', '#FF8F4A', '#FFE9B0', '#F0708A', '#FFD070']), None) for _ in range(20)) + '</g>'
    W2, D2, L2 = '#2B130D', '#170806', '#54281A'
    for i in range(1, 6): x = i * w / 6; s += f'<rect x="{x-3}" width="6" height="216" fill="{W2}"/><rect x="{x-3}" width="1.6" height="216" fill="{L2}"/>'
    for j in range(1, 7): y = j * 216 / 7; s += f'<rect y="{y-2.6}" width="{w}" height="5.2" fill="{W2}"/><rect y="{y-2.6}" width="{w}" height="1.4" fill="{L2}"/>'
    s += f'<rect y="212" width="{w}" height="90" fill="{W2}"/><rect y="212" width="{w}" height="3" fill="{L2}"/><rect x="24" y="230" width="{w-48}" height="54" fill="#3B1B12"/><rect x="24" y="230" width="{w-48}" height="3" fill="{D2}"/><rect x="24" y="281" width="{w-48}" height="3" fill="{L2}"/>' + ''.join(f'<path d="M30 {y}Q{w/2} {y-5+i*2} {w-30} {y+2}" stroke="#2B130D" stroke-width="1.6" fill="none"/>' for i, y in enumerate((242, 252, 262, 272)))
    e = 0 if half else w - 15; s += f'<rect width="{w}" height="12" fill="{D2}"/><rect x="0" width="15" height="{h}" fill="{W2}"/><rect x="{w-15}" width="15" height="{h}" fill="{W2}"/><rect x="{e}" width="15" height="{h}" fill="{D2}"/><rect x="{(26 if half else w-38)}" y="140" width="12" height="30" rx="3" fill="{D2}"/><rect x="{(28 if half else w-36)}" y="143" width="8" height="24" rx="2" fill="#C8923A"/>'; return s
def pixels(name, s, w, h, n=60, dith=True):
    open(f'/tmp/{name}.html', 'w').write(f'<meta charset=utf-8><style>body{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w*2}" height="{h*2}" viewBox="0 0 {w} {h}">{s}</svg>')
    subprocess.run(f'google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size={w*2},{h*2+100} --user-data-dir=/tmp/ch_{name} --screenshot=/tmp/{name}.png file:///tmp/{name}.html', shell=True, capture_output=True)
    im = Image.open(f'/tmp/{name}.png').convert('RGB').crop((0, 0, w * 2, h * 2)).resize((w, h), Image.BOX); a = np.asarray(im).astype(int)
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47; t = np.tile(b, (h // 4 + 1, w // 4 + 1))[:h, :w, None]; pal = im.quantize(n, Image.Quantize.MEDIANCUT, dither=0); im2 = Image.fromarray(np.clip(a + t * 13, 0, 255).astype('uint8')).quantize(palette=pal, dither=0)
    os.makedirs('px', exist_ok=True); im2.save(f'px/{name}.png', optimize=True)
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor as X
    with X(4) as e: list(e.map(lambda a: pixels(*a), [(f'j_{m}', scene(m), W, H) for m in MOOD] + [('j_dl', shoji(0), 336, 302, 40), ('j_dr', shoji(1), 336, 302, 40)]))
    o = Image.new('RGB', (W * 2, H * 3)); [o.paste(Image.open(f'px/j_{m}.png').convert('RGB'), ((i % 2) * W, i // 2 * H)) for i, m in enumerate(MOOD)]; o.paste(Image.open('px/j_dl.png').convert('RGB'), (0, 2 * H)); o.paste(Image.open('px/j_dr.png').convert('RGB'), (336, 2 * H)); o.save('/tmp/j.png'); print({f: os.path.getsize('px/' + f) // 1024 for f in os.listdir('px')})
