# Сутки на улочке: складываем слои света в кадры. Небо, облака, солнце, луна и поезд рисует сама игра
import sys, json, os, math, numpy as np, bpy
from PIL import Image; from scipy.ndimage import gaussian_filter
I, O = sys.argv[1] + '/', sys.argv[2] + '/'; ONE = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; os.makedirs(O, exist_ok=True)
def load(n): i = bpy.data.images.load(I + n + '.exr'); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]
arc = json.load(open(I + 'arc.json')); K = arc['K']; sky = load('sky'); A = sky[..., 3:]; sky = sky[..., :3]; glow = load('glow')[..., :3]; LP = {}
for n, kl, ke, t in (('lamp', 1.25, .16, 1.2), ('sign', 1.1, .75, .35), ('neon', 1.0, .36, .3), ('street', 1.0, .05, 3), ('winA', 1.1, .30, .9), ('winB', 1.1, .28, .9), ('winC', 1.1, .28, .9)):   # e: сама лампа, l: свет от неё; зерно ниже порога лампой не считаем
    e = load('E_' + n)[..., :3]; e = e * np.clip((e.max(2, keepdims=True) / t - .6) / .6, 0, 1); l = load('L_' + n)[..., :3]; LP[n] = np.maximum(0, l - e) * kl + e * ke
SUN = [load(f'S_{k:02d}')[..., :3] for k in range(K)]; Z = load('z')[..., 0]; Z = np.where(A[..., 0] > .5, Z, 1e4)
lin = lambda c: np.array([(((v / 255) + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in (int(c[i:i + 2], 16) for i in (1, 3, 5))])
# ключи по часам: свет неба, цвет солнца, его сила, зарево в конце улицы, дымка, сила дымки
H = [0, 4, 5.2, 6.2, 7.6, 10, 13, 15.5, 17.4, 18.6, 19.6, 20.8, 22, 24]
def keys(*c): v = np.array([lin(x) if isinstance(x, str) else [x] for x in c]); return lambda h: np.array([np.interp(h, H, v[:, i]) for i in range(v.shape[1])])
amb = keys('#33418F', '#3A4796', '#8A78B8', '#D59CB8', '#C9C4DC', '#C4D8F0', '#CBDDF2', '#DCD3D8', '#F0B08E', '#B4749E', '#6C5CA6', '#43509E', '#364594', '#33418F'); ambk = keys(.55, .58, .72, .98, 1.35, 1.6, 1.7, 1.5, 1.15, .85, .66, .57, .55, .55)
sun = keys('#000000', '#000000', '#FF7A4A', '#FF9A62', '#FFC890', '#FFEBCB', '#FFF6E4', '#FFE4B4', '#FFB066', '#FF7A3E', '#FF5A30', '#000000', '#000000', '#000000'); sunk = keys(0, 0, .2, 1.4, 1.9, 2.1, 2.1, 2.1, 2.1, 1.4, .15, 0, 0, 0)
glo = keys('#26348A', '#4A4AA0', '#FF7E8E', '#FF9C78', '#FFD9B0', '#E8F2FF', '#F0F6FF', '#FFE2B4', '#FF9A52', '#FF5E5A', '#B04A9A', '#3A3E94', '#26348A', '#26348A'); glok = keys(.25, .45, 1.5, 1.9, .9, .35, .3, .55, 1.7, 1.9, 1.0, .4, .25, .25)
fog = keys('#1E2A66', '#3A3F86', '#C07CAA', '#F2A2A6', '#E6C6D2', '#BFD8F2', '#C6DFF6', '#EBD8C8', '#FFA878', '#D8688A', '#6E4C98', '#2E3678', '#202C6A', '#1E2A66'); fogk = keys(.007, .009, .013, .014, .008, .004, .0035, .005, .009, .012, .010, .008, .007, .007)
smooth = lambda h, a, b: float(np.clip((h - a) / (b - a), 0, 1)); night = lambda h, on, off, w=.35: max(smooth(h, on, on + w), 1 - smooth(h, off - w, off))
def frame(h):
    x = sky * amb(h) * ambk(h)[0] + glow * glo(h) * glok(h)[0]
    u = (h - 5.3) / (19.7 - 5.3)   # солнце на дуге с 5:18 до 19:42
    if 0 < u < 1: q = np.clip(u * K - .5, 0, K - 1); k = int(q); k2 = min(K - 1, k + 1); x = x + (SUN[k] * (1 - (q - k)) + SUN[k2] * (q - k)) * sun(h) * sunk(h)[0]
    m = ((h - 20.2) % 24) / 8.6   # луна идёт той же дорогой ночью
    if 0 < m < 1: q = np.clip(m * K - .5, 0, K - 1); k = int(q); k2 = min(K - 1, k + 1); x = x + (SUN[k] * (1 - (q - k)) + SUN[k2] * (q - k)) * lin('#8FA8FF') * .26 * min(1, m * 8, (1 - m) * 8)
    fl = 1 + .03 * math.sin(h * 37) + .02 * math.sin(h * 91)
    x = x + LP['lamp'] * 1.0 * night(h, 18.0, 6.4, .5) * fl + LP['sign'] * .9 * night(h, 18.5, 5.9) + LP['neon'] * (.35 + .75 * night(h, 18.2, 6.2)) + LP['street'] * lin('#FFD2A0') * .9 * night(h, 18.9, 5.6, .12) + LP['winA'] * .85 * night(h, 18.3, 0.8, .1) * (1 if h > 12 else (1 - smooth(h, .6, .8))) + LP['winB'] * .8 * (night(h, 19.1, 1.9, .1) if True else 0) + LP['winC'] * .8 * max(smooth(h, 19.7, 19.8) if h > 12 else 1 - smooth(h, 2.7, 2.8), smooth(h, 4.9, 5.0) * (1 - smooth(h, 6.8, 6.9)))
    a = np.minimum(1 - np.exp(-np.maximum(0, Z - 7) * fogk(h)[0]), .93)[..., None]; x = x * (1 - a) + fog(h) * 1.05 * a
    b = np.maximum(0, x - .9); b = np.minimum(b, 4); bl = np.zeros_like(x)   # свечение вокруг ламп
    for r, g in ((3, .5), (9, .35), (24, .22)): bl += g * gaussian_filter(b, (r, r, 0))
    x = x + bl; x = x * 1.12; x = x * (1 + x / 6.0) / (1 + x); y = np.clip(x * 1.18, 0, 1) ** (1 / 2.2); g = y.mean(2, keepdims=True); y = np.clip(g + (y - g) * 1.28, 0, 1); y = np.clip(y + .10 * (y - .5) * (1 - np.abs(2 * y - 1)), 0, 1)
    return y
if __name__ == '__main__':
    if ONE:
        for h in ONE: y = frame(h); f = fog(h) ** (1 / 2.2); y = y * A + np.clip(f, 0, 1) * (1 - A); Image.fromarray((y * 255).astype('uint8')).save(O + f't_{h:05.2f}.png')
    else:
        N = int(os.environ.get('N', 96)); m = Image.fromarray((np.clip(A[..., 0], 0, 1) * 255).astype('uint8')); m.save(O + 'mask.png'); far = gaussian_filter(((Z > 46) & (Z < 1e3)).astype(np.float32), .5) * 0 + ((Z > 46) | (A[..., 0] < .5)); Image.fromarray((far * 255).astype('uint8')).save(O + 'far.png')
        # для игры: цвет дымки у горизонта в каждом кадре и путь солнца по экрану
        tone = lambda x: np.clip(np.clip(x * 1.12 * (1 + x * 1.12 / 6) / (1 + x * 1.12) * 1.18, 0, 1) ** (1 / 2.2) * 255, 0, 255).astype(int).tolist(); th = math.radians(1.2); pos = []
        for d in arc['dirs']: r, f, z = d[0] * math.cos(th) + d[1] * math.sin(th), -d[0] * math.sin(th) + d[1] * math.cos(th), d[2]; pos.append([round(320 + 462.2 * r / f), round(253.6 - 462.2 * z / f)] if f > .05 else [0, -999])
        json.dump(dict(hor=[tone(fog(24 * i / N) * 1.05) for i in range(N)], sun=pos), open(O + 'meta.json', 'w'))
        for i in range(N): Image.fromarray((frame(24 * i / N) * 255).astype('uint8')).save(O + f'd{i:03d}.png')
        print('кадров', N)
