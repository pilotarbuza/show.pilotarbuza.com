# Вывески, доски, асфальт и прочие мелкие картинки для улицы. Всё рисуется кодом
import sys, random, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1] + '/'; JP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'; RU = sys.argv[2]; R = random.Random(5); G = np.random.default_rng(5)
def sv(n, i): i.save(O + n + '.png')
def fat(d, xy, t, f, c, w=0, **k): d.text(xy, t, font=f, fill=c, stroke_width=w, stroke_fill=c, **k)
def vsign(n, t, bg, fg, w=96, edge=None, s=74, st=3):
    h = len(t) * int(s * 1.12) + 40; i = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(i); f = ImageFont.truetype(JP, s)
    for k, c in enumerate(t):
        if c == 'ー': q = Image.new('L', (s, s)); ImageDraw.Draw(q).text((0, 0), c, font=f, fill=255, stroke_width=st); q = q.rotate(90); i.paste(fg, ((w - s) // 2, 20 + int(k * s * 1.12)), q)
        else: fat(d, (w / 2, 20 + int((k + .5) * s * 1.12)), c, f, fg, st, anchor='mm')
    d.rectangle((3, 3, w - 4, h - 4), outline=edge or fg, width=4); sv(n, i)
vsign('s_cafe', 'カフェ', '#8E1424', '#F6D9C8'); vsign('s_circus', 'サーカス', '#F0E6D2', '#A3182A', edge='#2A1A20'); vsign('s_ramen', 'ラーメン', '#1F3E9A', '#FFF2D8'); vsign('s_show', '見世物', '#C7272F', '#FFE9B8'); vsign('s_candy', '綿あめ', '#E86A9A', '#FFF6EE'); vsign('s_ghost', 'お化け屋敷', '#22182C', '#FFC861', s=64); vsign('s_blue', 'テント', '#2747C9', '#FFFFFF')
def hsign(n, t, bg, fg, s=84, st=3, font=JP, pad=26, h=128):
    f = ImageFont.truetype(font, s); w = int(f.getlength(t)) + pad * 2; i = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(i); fat(d, (w / 2, h / 2 - (6 if font != JP else 0)), t, f, fg, st, anchor='mm'); d.rectangle((3, 3, w - 4, h - 4), outline=fg, width=4); sv(n, i); return w / h
print(hsign('h_main', 'МОРГЕНЛЭНД', '#B0162A', '#FFE9C9', 78, 0, RU))
i = Image.new('RGB', (420, 128), '#3A2016'); d = ImageDraw.Draw(i)
for k, c in enumerate('居酒屋'): x = 8 + k * 137; d.rectangle((x, 8, x + 129, 120), fill=['#D9932F', '#C6751F', '#D9932F'][k]); fat(d, (x + 65, 64), c, ImageFont.truetype(JP, 96), '#2A120A', 4, anchor='mm')
sv('h_izak', i)
# автомат с напитками
i = Image.new('RGB', (160, 300), '#2338B8'); d = ImageDraw.Draw(i); d.rectangle((14, 14, 146, 166), fill='#E9FBFF')
for r in range(4):
    for c in range(8): x = 20 + c * 15.5; y = 22 + r * 36; q = R.choice(['#E0202B', '#25A05A', '#FFC61A', '#2F8FE8', '#7A3EC8', '#FF7A2E', '#FFFFFF', '#1D1D1B']); d.rectangle((x, y + 5, x + 10, y + 25), fill=q); d.rectangle((x + 3, y, x + 7, y + 5), fill=q); d.rectangle((x, y + 12, x + 10, y + 16), fill='#FFFFFF')
    d.rectangle((14, 49 + r * 36, 146, 53 + r * 36), fill='#8FB8D8')
d.rectangle((14, 180, 96, 232), fill='#16227A'); fat(d, (55, 206), 'さけ', ImageFont.truetype(JP, 36), '#FFFFFF', 1, anchor='mm'); d.rectangle((108, 180, 146, 232), fill='#C9D3E6'); d.rectangle((116, 190, 138, 196), fill='#16227A'); d.rectangle((24, 250, 136, 284), fill='#0B1040'); sv('vend', i)
# меловая доска
i = Image.new('RGB', (150, 220), '#15161C'); d = ImageDraw.Draw(i); fat(d, (75, 40), 'クラウン', ImageFont.truetype(JP, 30), '#F4EEE2', 1, anchor='mm'); fat(d, (75, 76), 'ショー', ImageFont.truetype(JP, 30), '#FFC861', 1, anchor='mm'); d.polygon([(30, 160), (75, 104), (120, 160)], outline='#F4EEE2', width=4); [d.line((75, 104, x, 160), fill='#E8475A', width=4) for x in (52, 75, 98)]; d.rectangle((38, 160, 112, 194), outline='#F4EEE2', width=4); d.line((20, 208, 130, 208), fill='#F4EEE2', width=3); sv('board', i)
# дорожный знак: треугольник с колпаком
i = Image.new('RGBA', (200, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(i); d.polygon([(100, 4), (196, 174), (4, 174)], fill='#F4EEE2'); d.polygon([(100, 20), (182, 166), (18, 166)], fill='#B0162A'); d.polygon([(100, 66), (132, 144), (68, 144)], fill='#F4EEE2'); d.ellipse((90, 54, 110, 74), fill='#F4EEE2'); [d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='#B0162A') for x, y in ((98, 98), (88, 124), (112, 122))]; sv('tri', i)
# знаки на дороге: 道化師, клоун
i = Image.new('RGBA', (300, 1500), (255, 255, 255, 0)); d = ImageDraw.Draw(i)
for k, c in enumerate('師化道'[::-1]): q = Image.new('RGBA', (300, 300), (255, 255, 255, 0)); ImageDraw.Draw(q).text((150, 150), c, font=ImageFont.truetype(JP, 270), fill='#FFFFFF', stroke_width=9, stroke_fill='#FFFFFF', anchor='mm'); i.alpha_composite(q.resize((300, 460)), (0, k * 510 + 10))
a = np.asarray(i).copy(); n = G.random((375, 75)).repeat(4, 0).repeat(4, 1); a[..., 3] = (a[..., 3] * np.where(n < .10, .35, 1)).astype('uint8'); sv('road_t', Image.fromarray(a))
# фактуры
def noise(h, w, k): z = G.random((h // k + 2, w // k + 2)); return np.asarray(Image.fromarray((z * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255.
def tex(n, c, h, w, amp, sc=(4, 16, 60), planks=0, horiz=False, streak=0):
    b = np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)], float); z = sum(noise(h, w, k) - .5 for k in sc) / len(sc); m = 1 + z * amp
    if planks:
        L = w if not horiz else h; p = np.zeros(L); x = 0
        while x < L: g = 1 + (R.random() - .5) * .34; p[x:x + planks] = g; p[x:x + 2] = .45; x += planks
        m = m * (p[None, :] if not horiz else p[:, None])
    if streak: s = noise(4, w, 6)[:1]; m = m * (1 - streak * s * np.linspace(1, .1, h)[:, None])
    sv(n, Image.fromarray(np.clip(b * m[..., None], 0, 255).astype('uint8')))
tex('asph', '#4B4A58', 1024, 512, .5, (3, 5, 90)); tex('walk', '#8A8088', 512, 256, .35, (3, 30)); tex('wood_d', '#4A2C24', 512, 512, .5, (3, 40), 42); tex('wood_m', '#7A4A30', 512, 512, .5, (3, 40), 42); tex('wood_h', '#5A3A32', 512, 512, .5, (3, 40), 38, True); tex('plast', '#D8CCBC', 512, 512, .22, (4, 60), streak=.35); tex('plast2', '#B9B4B8', 512, 512, .25, (4, 60), streak=.4); tex('plast3', '#CBB69A', 512, 512, .25, (4, 60), streak=.35); tex('tile', '#3B4358', 512, 512, .4, (3, 24)); tex('tile2', '#5A3038', 512, 512, .4, (3, 24)); tex('metal', '#6E7684', 256, 256, .3, (4, 40), 12)
# бумага сёдзи со светом внутри
i = Image.new('RGB', (128, 160), '#F6E2BC'); d = ImageDraw.Draw(i); [d.ellipse((x - r, y - r, x + r, y + r), fill=c) for x, y, r, c in ((40, 60, 34, '#FFF3D6'), (92, 110, 30, '#FFEFC8'), (70, 30, 18, '#FFF8E6'))]; i = i.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(i); [d.rectangle((x - 2, 0, x + 2, 160), fill='#3A2018') for x in (2, 42, 85, 126)]; [d.rectangle((0, y - 2, 128, y + 2), fill='#3A2018') for y in (2, 40, 80, 120, 158)]; sv('shoji', i)
i = Image.new('RGB', (128, 160), '#8FA6C4'); d = ImageDraw.Draw(i); d.polygon([(0, 110), (128, 20), (128, 60), (0, 150)], fill='#B7CADF'); d.rectangle((0, 100, 128, 160), fill='#C9B9A6'); [d.line((x, 100, x + 6, 160), fill='#A5937F', width=3) for x in range(8, 128, 14)]; [d.rectangle(b, outline='#2A2430', width=5) for b in ((0, 0, 127, 159), (0, 0, 63, 159))]; d.line((0, 80, 128, 80), fill='#2A2430', width=4); sv('wind', i)
# занавеска у входа
i = Image.new('RGB', (256, 96), '#7A1424'); d = ImageDraw.Draw(i)
for k in range(4): d.rectangle((k * 64, 14, k * 64 + 3, 96), fill='#2A0810'); d.ellipse((k * 64 + 14, 30, k * 64 + 52, 68), fill='#F4E2C4'); fat(d, (k * 64 + 33, 50), '道化師笑'[k], ImageFont.truetype(JP, 28), '#7A1424', 1, anchor='mm')
sv('noren', i)
i = Image.new('RGB', (64, 96), '#F4DCC4'); d = ImageDraw.Draw(i); [d.line((0, y, 64, y), fill='#D9A78C', width=2) for y in range(8, 96, 9)]; d.rectangle((0, 0, 64, 7), fill='#1A1014'); d.rectangle((0, 89, 64, 96), fill='#1A1014'); fat(d, (32, 48), '祭', ImageFont.truetype(JP, 40), '#B0162A', 2, anchor='mm'); sv('lant', i)
