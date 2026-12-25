# Японская улочка для «Не моргни, Япония»: одна локация в 3D. Свет снимается слоями (небо, солнце по дуге, фонари, окна),
# а сутки из них потом собирает day.py. Запуск: python3 street.py <текстуры> <куда> [что рендерить]
import bpy, sys, math, random, os, json, numpy as np
from mathutils import Vector
T, OUT = sys.argv[1] + '/', sys.argv[2] + '/'; WHAT = sys.argv[3].split(',') if len(sys.argv) > 3 else ['all']; W, H = 640, 360; SPP = int(os.environ.get('SPP', 96)); os.makedirs(OUT, exist_ok=True)
R = random.Random(11); X = 3.55   # фасады стоят на x=±X
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) for i in (1, 3, 5)))
MAT, GEO, GLOW = {}, {}, {}
def mat(n, c=None, tex=None, glow=None, k=1., alpha=False, gloss=0, sc=None):   # glow: имя группы света, k: сила
    if n in MAT: return n
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfDiffuse'); src = None
    if tex:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + tex + '.png', check_existing=True); t.interpolation = 'Linear'; src = t.outputs[0]; L.new(src, b.inputs[0])
        if c: q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; L.new(src, q.inputs[6]); q.inputs[7].default_value = (*lin(c), 1); src = q.outputs[2]; L.new(src, b.inputs[0])
    else: b.inputs[0].default_value = (*lin(c), 1)
    sh = b.outputs[0]
    if gloss: g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .25; x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = gloss; L.new(sh, x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); sh = x.outputs[0]
    if glow:
        e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 0
        if src: L.new(src, e.inputs[0])
        else: e.inputs[0].default_value = (*lin(c), 1)
        a = N.new('ShaderNodeAddShader'); L.new(sh, a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); sh = a.outputs[0]; GLOW.setdefault(glow, []).append((e, k))
    if alpha: x = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); L.new(t.outputs[1], x.inputs[0]); L.new(tr.outputs[0], x.inputs[1]); L.new(sh, x.inputs[2]); sh = x.outputs[0]
    L.new(sh, out.inputs[0]); MAT[n] = m; return n
def geo(m): return GEO.setdefault(m, ([], [], []))
def poly(m, P, uv=None):
    v, f, u = geo(m); i = len(v); v.extend(P); f.append(tuple(range(i, i + len(P)))); u.extend(uv or [(0, 0), (1, 0), (1, 1), (0, 1)][:len(P)] if len(P) <= 4 else [(0, 0)] * len(P))
def box(m, x0, x1, y0, y1, z0, z1, s=1.):   # s: сколько метров в одном повторе фактуры
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); a = lambda *q: [(p[0] / s, p[1] / s) for p in q]
    poly(m, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], a((x0, z0), (x1, z0), (x1, z1), (x0, z1))); poly(m, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], a((x1, z0), (x0, z0), (x0, z1), (x1, z1)))
    poly(m, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], a((y1, z0), (y0, z0), (y0, z1), (y1, z1))); poly(m, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], a((y0, z0), (y1, z0), (y1, z1), (y0, z1)))
    poly(m, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], a((x0, y0), (x1, y0), (x1, y1), (x0, y1))); poly(m, [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], a((x0, y1), (x1, y1), (x1, y0), (x0, y0)))
def tube(m, P, r, n=6):
    P = [Vector(p) for p in P]; v, f, u = geo(m); i0 = len(v)
    for k, p in enumerate(P):
        d = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized(); a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); b = d.cross(a); q = r[k] if isinstance(r, (list, tuple)) else r
        v.extend(tuple(p + (a * math.cos(t) + b * math.sin(t)) * q) for t in (2 * math.pi * j / n for j in range(n)))
    for k in range(len(P) - 1):
        for j in range(n): f.append((i0 + k * n + j, i0 + k * n + (j + 1) % n, i0 + (k + 1) * n + (j + 1) % n, i0 + (k + 1) * n + j)); u.extend([(j / n, k), ((j + 1) / n, k), ((j + 1) / n, k + 1), (j / n, k + 1)])
def ball(m, c, r, n=10, sq=(1, 1, 1)):
    v, f, u = geo(m); i0 = len(v); h = n // 2 + 1
    for a in range(h + 1):
        for b in range(n): t, p = math.pi * a / h, 2 * math.pi * b / n; v.append((c[0] + r * sq[0] * math.sin(t) * math.cos(p), c[1] + r * sq[1] * math.sin(t) * math.sin(p), c[2] + r * sq[2] * math.cos(t)))
    for a in range(h):
        for b in range(n): f.append((i0 + a * n + b, i0 + (a + 1) * n + b, i0 + (a + 1) * n + (b + 1) % n, i0 + a * n + (b + 1) % n)); u.extend([(b / n, a / h), (b / n, (a + 1) / h), ((b + 1) / n, (a + 1) / h), ((b + 1) / n, a / h)])
def lantern(c, r=.17, h=.5, grp='lamp', red=False):
    m = mat('lant_r' if red else 'lant', '#FF5A46' if red else None, 'lant', grp, 9 if not red else 8); P = [(c[0], c[1], c[2] - h / 2 + h * k / 6) for k in range(7)]; rr = [r * q for q in (.62, .88, .98, 1, .98, .88, .62)]; v0 = len(geo(m)[2]); tube(m, P, rr, 12); u = geo(m)[2]
    for k in range(v0, len(u)): a, b = u[k]; u[k] = ((a * 2) % 1.0001, b / 6)
    [box(mat('ink', '#17121A'), c[0] - r * .5, c[0] + r * .5, c[1] - r * .5, c[1] + r * .5, z, z + .03) for z in (c[2] + h / 2, c[2] - h / 2 - .03)]
def leaf(m, c, s): a, b = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))); b = a.cross(b).normalized(); c = Vector(c); poly(m, [tuple(c + a * s), tuple(c + b * s * .6), tuple(c - a * s), tuple(c - b * s * .6)])
GR = [mat('g1', '#2F5A3A'), mat('g2', '#46793F'), mat('g3', '#1E3F33'), mat('g4', '#6B8F3E')]; AU = [mat('a1', '#C8372A'), mat('a2', '#E0602C'), mat('a3', '#8E1F2A'), mat('a4', '#F08A3A')]
def bush(c, r, n, M=GR, s=.07, sq=(1, 1, .8)): [leaf(R.choice(M), [c[i] + v * r * sq[i] for i, v in enumerate(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * R.random() ** .4)], s * R.uniform(.7, 1.4)) for _ in range(n)]
INK = mat('ink', '#17121A'); DK = mat('beam', '#2B1A1C'); WD, WM, WH = mat('wood_d', None, 'wood_d'), mat('wood_m', None, 'wood_m'), mat('wood_h', None, 'wood_h'); P1, P2, P3 = mat('plast', None, 'plast'), mat('plast2', None, 'plast2'), mat('plast3', None, 'plast3'); MT = mat('metal', None, 'metal'); CR = mat('cream', '#E8DCC8'); RED = mat('red', '#B0162A'); STL = mat('steel', '#5B6170')
class Side:   # местные координаты: d от фасада к дороге, y вдоль улицы
    def __init__(s, k): s.k = k
    def x(s, d): return s.k * (X - d)
    def box(s, m, d0, d1, y0, y1, z0, z1, t=1.): box(m, s.x(d0), s.x(d1), y0, y1, z0, z1, t)
    def face(s, m, d, y0, y1, z0, z1): P = [(s.x(d), y0, z0), (s.x(d), y1, z0), (s.x(d), y1, z1), (s.x(d), y0, z1)]; P = P if s.k > 0 else P; poly(m, P, [(1, 0), (0, 0), (0, 1), (1, 1)] if s.k > 0 else [(0, 0), (1, 0), (1, 1), (0, 1)])
    def front(s, m, y, d0, d1, z0, z1): a, b = sorted((s.x(d0), s.x(d1))); poly(m, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)])   # лицом к зрителю
    def roof(s, y0, y1, z, drop, out, back=2.6, rise=1.25, m='tile', hip=True):   # скат черепицы с выпуклыми рядами
        M = mat('t_' + m, None, m, gloss=.06); n = max(3, int((y1 - y0) / .22)); dy = (y1 - y0) / n
        for i in range(n):
            a, b = y0 + i * dy, y0 + (i + 1) * dy; c = (a + b) / 2
            for q0, q1, h0, h1 in ((a, c, 0, .07), (c, b, .07, 0)): poly(M, [(s.x(out), q0, z - drop + h0), (s.x(out), q1, z - drop + h1), (s.x(-back), q1, z + rise + h1), (s.x(-back), q0, z + rise + h0)], [(0, 0), (.5, 0), (.5, 3), (0, 3)])
        s.box(DK, out - .02, out + .05, y0, y1, z - drop - .12, z - drop + .05)
        for q in (y0, y1): e = .06 if q == y0 else -.06; poly(DK, [(s.x(out + .03), q, z - drop - .12), (s.x(out + .03), q, z - drop + .1), (s.x(-back), q, z + rise + .14), (s.x(-back), q, z + rise - .12)])
        for i in range(int((y1 - y0) / .5)): s.box(DK, -.05, out - .03, y0 + .25 + i * .5, y0 + .31 + i * .5, z - drop - .16, z - drop - .04)
    def win(s, y0, y1, z0, z1, lit=None, kind='shoji', d=.03, bars=0):
        g = lit or R.choice(['winA', 'winB', 'winC']); m = mat(f'{kind}_{g}', None if kind == 'shoji' else '#C9D6EA', kind, g, 5.2 if kind == 'shoji' else 4.4, gloss=.10 if kind != 'shoji' else 0) if g != 'off' else mat('glass', '#34465E', gloss=.35)
        n = max(1, round((y1 - y0) / max(.5, (z1 - z0) * .8))); [s.face(m, d - .015, y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n, z0, z1) for i in range(n)]
        for a, b, c, e in ((y0 - .07, y0, z0 - .07, z1 + .07), (y1, y1 + .07, z0 - .07, z1 + .07), (y0, y1, z0 - .09, z0), (y0, y1, z1, z1 + .07)): s.box(DK, -.02, d + .05, a, b, c, e)
        for i in range(1, n): q = y0 + (y1 - y0) * i / n; s.box(DK, -.02, d + .01, q - .025, q + .025, z0, z1)
        for i in range(bars): q = y0 + (y1 - y0) * (i + .5) / bars; s.box(DK, d + .06, d + .09, q - .015, q + .015, z0, z1)
    def wall(s, m, y0, y1, z0, z1, deep=6, t=2.2): s.box(m, 0, -deep, y0, y1, z0, z1, t)
    def rail(s, d, y0, y1, z, h=.85, m=None, step=.16):
        m = m or DK; s.box(m, d - .03, d + .03, y0, y1, z + h - .05, z + h); s.box(m, d - .02, d + .02, y0, y1, z + .08, z + .12); [s.box(m, d - .012, d + .012, y0 + i * step, y0 + i * step + .03, z, z + h) for i in range(int((y1 - y0) / step) + 1)]
    def sign(s, tex, y, z1, h, asp, d=.12, glow='sign', k=2.2):   # вертикальная вывеска торцом к зрителю
        w = h * asp; m = mat('S_' + tex, None, tex, glow, k); s.front(m, y - .061, d, d + w, z1 - h, z1); a, b = sorted((s.x(d), s.x(d + w))); box(INK, a - .025, b + .025, y - .06, y + .06, z1 - h - .025, z1 + .025); [s.box(INK, -.02, d + .02, y - .02, y + .02, z, z + .04) for z in (z1 - .2, z1 - h + .15)]
    def ac(s, y, z): s.box(CR, .02, .34, y, y + .8, z, z + .56); s.face(mat('grill', '#8E8B92'), .345, y + .1, y + .55, z + .06, z + .5); s.box(STL, 0, .34, y - .02, y + .82, z - .06, z)
    def pipe(s, y, z0, z1, d=.08): x = s.x(d); tube(STL, [(x, y, z0), (x, y, z1)], .045)
    def ivy(s, y0, y1, z0, z1, n, M=GR, d=.1): [leaf(R.choice(M), (s.x(d * R.uniform(.3, 1.6)), y0 + (y1 - y0) * R.random(), z1 - (z1 - z0) * R.random() ** 1.5), .075 * R.uniform(.7, 1.4)) for _ in range(n)]
L, Q = Side(-1), Side(1)
# --- дорога
RT = mat('asph', None, 'asph'); WK = mat('walk', None, 'walk'); LN = mat('line', '#EDE6E0'); box(RT, -2.75, 2.75, -4, 47, -.2, 0, 5); [box(WK, k * 2.75, k * 6, -4, 46.4, -.2, .13, 1.6) for k in (-1, 1)]
for k in (-1, 1): box(mat('curb', '#A79CA6'), k * 2.62, k * 2.78, -4, 46, -.1, .15); poly(LN, [(k * 2.18 - .055, -4, .004), (k * 2.18 + .055, -4, .004), (k * 2.18 + .055, 45, .004), (k * 2.18 - .055, 45, .004)])
rt = mat('road_t', None, 'road_t', alpha=True); poly(rt, [(-.62, 4.3, .006), (.82, 4.3, .006), (.82, 14.5, .006), (-.62, 14.5, .006)])
for i in range(60): leaf(R.choice(AU), (R.choice([-1, 1]) * abs(R.gauss(2.0, .7)) if i % 3 else R.uniform(-2, 2), R.uniform(3, 30), .02), .07)
box(mat('hatch', '#3A3A46'), 1.2, 1.9, 9.2, 9.9, 0, .006); box(mat('gut', '#55505C'), -2.6, -2.25, 6, 6.8, 0, .008)
# --- слева: идзакая, бетонный дом, деревянные дома
L.wall(P1, 1.0, 9.4, 0, 3.0); L.wall(P1, 1.6, 9.2, 3.0, 5.6); L.box(WD, 0, .06, 1, 9.4, 0, .75, 1.6); L.win(5.6, 9.1, .8, 2.15, 'winA', bars=9); L.win(2.0, 4.0, .8, 2.15, 'winA'); [L.box(DK, -.02, .10, y, y + .14, 0, 3) for y in (1.0, 4.4, 5.3, 9.25)]
m = mat('S_izak', None, 'h_izak', 'sign', 1.9); L.face(m, .24, 4.9, 9.2, 2.36, 3.1); L.box(DK, .0, .23, 4.85, 9.25, 2.32, 3.14); L.roof(.9, 9.5, 3.55, .32, .95, back=.05, rise=.18)
for i, y in enumerate((6.9, 7.8, 8.7)): lantern((L.x(.72), y, 2.08), .15, .44, 'lamp')
L.win(5.4, 8.6, 3.95, 5.25, 'winB', 'wind'); L.box(CR, .0, .86, 3.6, 9.0, 3.62, 3.74); L.rail(.84, 3.6, 9.0, 3.74, .8, CR); L.front(CR, 9.0, 0, .86, 3.74, 3.8); L.ivy(6.6, 9.1, 2.6, 4.6, 520, GR, .9); L.roof(1.0, 9.7, 5.75, .42, 1.05, m='tile2'); L.ac(3.8, 3.78)
v = mat('vend', None, 'vend', 'neon', 3.2); b = mat('vbox', '#2338B8'); box(b, L.x(.12), L.x(.92), 5.25, 6.05, .13, 2.02); L.front(v, 5.245, .12, .92, .16, 2.0); L.face(v, .925, 5.27, 6.03, .16, 2.0)
box(WM, L.x(.25), L.x(.95), 9.7, 10.5, .13, .5, .8); bush((L.x(.6), 10.1, .66), .42, 260, AU, .075, (1, 1, .6))
L.wall(P2, 9.9, 16.4, 0, 8.4); L.box(P2, -.2, .12, 9.8, 16.5, 8.3, 8.75, 2); [L.win(10.6, 12.4, z, z + 1.2, g, 'wind') for z, g in ((3.7, 'winC'), (6.4, 'winA'))]; [L.win(13.6, 15.6, z, z + 1.2, g, 'wind') for z, g in ((3.7, 'winB'), (6.4, 'winC'))]; L.win(10.7, 12.6, .5, 2.4, 'winB', 'wind'); L.win(13.4, 15.7, .8, 2.3, 'winA'); L.sign('s_cafe', 9.86, 5.75, 3.0, 96 / 289, .14); L.sign('s_candy', 13.0, 7.0, 2.4, 96 / 289, .16); L.box(RED, 0, .9, 10.3, 13.0, 2.62, 2.72); L.ac(12.6, 5.6); L.pipe(16.1, .1, 8.3); L.box(STL, 0, .1, 9.95, 16.3, 3.05, 3.2)
for x, y, h in ((-4.6, 11, 2.0), (-5.4, 12.5, 1.5)): tube(INK, [(x, y, 8.6), (x, y, 8.7 + h)], .025); [tube(INK, [(x - .45 + .08 * k, y, 8.7 + h - .25 * k), (x + .45 - .08 * k, y, 8.7 + h - .25 * k)], .016) for k in range(4)]
def old(s, y0, y1, h, wl, a, b, sg=None, roof='tile', lan=0):   # простой двухэтажный дом
    s.wall(wl, y0, y1, 0, h); s.box(WD, 0, .05, y0, y1, 0, .8, 1.6); n = max(1, int((y1 - y0 - .6) / 2.2)); w = (y1 - y0 - .5) / n
    for i in range(n): q = y0 + .4 + i * w; s.win(q, q + w - .5, .85, 2.2, a if i % 2 else b); s.win(q, q + w - .5, 3.7, 4.8, b if i % 2 else a, R.choice(['wind', 'shoji']), bars=R.choice([0, 0, 7]))
    [s.box(DK, -.02, .09, y, y + .13, 0, h) for y in (y0, y1 - .13)]; s.roof(y0 - .1, y1 + .1, 3.2, .3, .85, back=.05, rise=.16, m=roof); s.roof(y0 - .2, y1 + .2, h + .1, .4, .95, m=roof)
    if sg: s.sign(sg, y0 + .5, 5.2, 2.1, 96 / (4 * 82 + 40 if len(sg) > 6 else 289), .3)
    for i in range(lan): lantern((s.x(.6), y0 + .6 + i * .8, 2.3), .15, .44, 'lamp', True)
old(L, 17.0, 23.5, 5.9, P3, 'winB', 'winA', 's_blue', 'tile', 4); old(L, 23.9, 30.5, 6.6, WH, 'winC', 'winB', None, 'tile2', 0); old(L, 31, 37, 5.6, P1, 'winA', 'winC', 's_show', 'tile', 5); L.wall(P2, 37.4, 45, 0, 7.6); [L.win(y, y + 1.6, z, z + 1.1, None, 'wind') for y in (38.2, 41.4) for z in (1.0, 3.5, 5.7)]
# --- справа: чайная «Шатёр» с балконом, дальше дома и дерево
Q.wall(WD, 1.0, 11.2, 0, 3.1, t=2.4); Q.wall(P1, 1.2, 11.0, 3.1, 6.3); [Q.box(DK, -.02, .13, y, y + .2, 0, 6.3) for y in (1.0, 5.2, 8.2, 11.0)]; Q.box(DK, -.02, .13, 1, 11.2, 5.95, 6.3); Q.box(DK, -.02, .10, 1, 11.2, 4.45, 4.55)
Q.win(8.55, 10.8, .75, 2.3, 'winA', bars=0); Q.win(5.6, 7.9, .12, 2.35, 'winA'); nr = mat('noren', None, 'noren', 'lamp', .5); Q.face(nr, .22, 5.5, 8.0, 1.75, 2.45); tube(DK, [(Q.x(.22), 5.4, 2.46), (Q.x(.22), 8.1, 2.46)], .025); Q.win(2.2, 4.8, .75, 2.3, 'winA'); Q.box(WM, 0, .5, 8.5, 10.9, .13, .55, 1.2)
Q.roof(.8, 11.5, 3.75, .45, 1.35, back=.05, rise=.3); Q.win(7.0, 9.4, 3.75, 5.6, 'winB'); Q.win(5.2, 6.6, 4.0, 5.4, 'winC', 'wind'); Q.win(2.4, 4.6, 4.0, 5.4, 'winC', 'wind'); Q.box(WD, 0, 1.0, 5.2, 9.7, 3.72, 3.84, 1.2); Q.rail(.98, 5.2, 9.7, 3.84, .85); [Q.box(DK, .0, 1.0, y, y + .05, 4.62, 4.69) for y in (5.2, 9.65)]
Q.roof(.7, 11.6, 6.5, .55, 1.45, m='tile2')
for i, y in enumerate((5.2, 6.1, 7.0, 7.9, 8.8, 9.7)): lantern((Q.x(1.05), y, 2.78), .19, .56, 'lamp', i % 2 == 1); tube(INK, [(Q.x(1.05), y, 3.08), (Q.x(1.05), y, 3.3)], .01)
bulb = mat('bulb', '#FFD9A0', glow='lamp', k=26)
for i in range(17): t = i / 16; y = 1.4 + t * 9.8; ball(bulb, (Q.x(1.30), y, 5.55 - .16 * abs(math.sin(t * math.pi * 4))), .055, 8)
tube(INK, [(Q.x(1.30), 1.4 + t / 32 * 9.8, 5.62 - .16 * abs(math.sin(t / 32 * math.pi * 4))) for t in range(33)], .012)
# вывеска поперёк улицы
hm = mat('S_main', None, 'h_main', 'neon', 3.0); a, b = Q.x(1.15), Q.x(3.15); poly(hm, [(b, 11.55, 4.55), (a, 11.55, 4.55), (a, 11.55, 4.89), (b, 11.55, 4.89)]); box(INK, b - .05, a + .05, 11.56, 11.66, 4.5, 4.94); box(INK, a, Q.x(-.1), 11.58, 11.63, 4.84, 4.88); [tube(INK, [(x, 11.6, 4.9), (Q.x(.0), 11.6, 5.9)], .012) for x in (b + .2, a - .3)]
# клоун сидит на перилах балкона
cx, cy, cz = Q.x(1.12), 8.35, 4.72; ST = [mat('st_r', '#D8232F'), mat('st_w', '#F4EEE2')]; HR = mat('hair', '#E03A1E')
tube(ST[0], [(cx, cy, cz), (cx + .04, cy, cz + .28), (cx + .05, cy, cz + .56)], [.17, .18, .11], 8); ball(ST[1], (cx - .01, cy, cz + .74), .15, 12, (1, 1, 1.12)); [ball(HR, (cx + .05 + .13 * math.cos(a) * .6, cy + .17 * math.cos(a), cz + .80 + .13 * abs(math.sin(a)) + q), .085) for a, q in ((0, 0), (.6, .03), (1.2, .06), (1.9, .06), (2.5, .03), (3.14, 0), (0, -.1), (3.14, -.1))]
for k in (-1, 1):
    P = [(cx - .02, cy + .10 * k, cz + .02), (cx - .36, cy + .12 * k, cz + .02), (cx - .40, cy + .13 * k, cz - .22), (cx - .42, cy + .14 * k, cz - .46)]
    for j in range(8): t = j / 8 * 3; a = int(t); f = t - a; g = min(3, t + .39); c = min(2, int(g)); h = g - c; A = Vector(P[a]).lerp(Vector(P[a + 1]), f); B = Vector(P[c]).lerp(Vector(P[c + 1]), h); tube(ST[j % 2], [tuple(A), tuple(B)], .062, 7)
    ball(mat('shoe', '#FFC61A'), (cx - .50, cy + .14 * k, cz - .52), .10, 8, (1.7, .9, .7)); tube(ST[k > 0], [(cx + .02, cy + .16 * k, cz + .48), (cx - .10, cy + .30 * k, cz + .28), (cx - .02, cy + .34 * k, cz + .06)], .05, 6)
for x, z in ((-.13, .78),): [ball(INK, (cx + x - .01, cy + .055 * k, cz + z), .024, 6) for k in (-1, 1)]; ball(ST[0], (cx - .145, cy, cz + .67), .035, 6, (.5, 2, .5))
# перед чайной: доска, куст с дарумой, знак, велосипед
def easel(x, y): m = mat('S_board', None, 'board', 'lamp', .35); a = .10; poly(m, [(x - .33, y, .2), (x + .33, y, .2), (x + .33, y + a, 1.16), (x - .33, y + a, 1.16)]); [tube(WM, [(x + q, y - .02, .13), (x + q, y + a, 1.24)], .035) for q in (-.36, .36)]; tube(WM, [(x - .36, y + a, 1.2), (x + .36, y + a, 1.2)], .035); [tube(WM, [(x + q, y + .5, .13), (x + q, y + a, 1.2)], .025) for q in (-.34, .34)]
easel(2.42, 4.55); box(DK, Q.x(.2), Q.x(1.0), 8.5, 9.7, .13, .55); bush((Q.x(.6), 9.1, .72), .5, 420, GR, .08, (1, 1.2, .6)); ball(RED, (Q.x(.95), 8.7, 1.0), .26, 14); ball(ST[1], (Q.x(1.10), 8.58, 1.0), .18, 12); [ball(INK, (Q.x(1.21) + .0, 8.45 + .13 * k, 1.06), .035, 6) for k in (0, 1)]
tr = mat('tri', None, 'tri', alpha=True); px, py = 2.95, 5.6; tube(STL, [(px, py + .03, .13), (px, py + .03, 2.75)], .035); poly(tr, [(px - .42, py, 1.95), (px + .42, py, 1.95), (px + .42, py, 2.7), (px - .42, py, 2.7)]); box(INK, px - .3, px + .3, py, py + .02, 1.55, 1.82); poly(mat('w', '#F4EEE2'), [(px - .2, py - .005, 1.68), (px - .08, py - .005, 1.58), (px - .08, py - .005, 1.65), (px + .2, py - .005, 1.65), (px + .2, py - .005, 1.72), (px - .08, py - .005, 1.72), (px - .08, py - .005, 1.78)]); Q.ivy(1.2, 4.4, .3, 3.6, 1500, GR, .14)
def bike(x, y, s=1): 
    for q in (0, 1.05): tube(INK, [(x, y + q + .33 * math.cos(t), .46 + .33 * math.sin(t)) for t in (i * math.pi / 8 for i in range(17))], .022, 5)
    [tube(RED, [(x, y + a, b), (x, y + c, d)], .022, 5) for a, b, c, d in ((0, .46, .38, .92), (.38, .92, .5, .46), (.5, .46, 0, .46), (.38, .86, .92, .92), (.5, .46, .92, .92), (.92, 1.05, 1.05, .46))]; box(INK, x - .08, x + .08, y + .26, y + .5, .96, 1.0); tube(INK, [(x - .24, y + .9, 1.08), (x + .24, y + .9, 1.08)], .018)
bike(2.62, 11.9); bike(2.75, 13.4); box(mat('crate', '#3B6FB5'), 2.75, 3.25, 10.2, 10.7, .13, .45)
old(Q, 11.9, 17.6, 5.4, P3, 'winC', 'winB', 's_circus', 'tile', 0); old(Q, 18.0, 23.0, 6.1, WH, 'winA', 'winC', 's_ramen', 'tile2', 4); old(Q, 27.0, 33.5, 5.7, P1, 'winB', 'winA', 's_ghost', 'tile', 5); old(Q, 34, 40, 6.6, P3, 'winC', 'winA', None, 'tile2', 0); Q.wall(P2, 40.4, 45, 0, 5.0)
Q.box(RED, 0, 1.0, 12.4, 15.6, 2.55, 2.63)
tube(WD, [(4.2, 25, 0), (4.0, 25, 3.2), (3.7, 24.8, 5)], [.28, .2, .12], 8); [bush((3.7 + a, 24.8 + b, 5.8 + c), 1.5, 900, AU, .15) for a, b, c in ((0, 0, 0), (-.9, .5, .9), (.8, -.6, 1.3), (.2, .4, 2.3))]
# --- столбы и провода
def pole(x, y, h=7.6, lamp=True):
    tube(mat('pole', '#4A4550'), [(x, y, 0), (x, y, h)], [.13, .10], 8); [box(INK, x - .75, x + .75, y - .05, y + .05, z, z + .08) for z in (h - .5, h - 1.1)]; tube(STL, [(x + .28, y, h - 2.3), (x + .28, y, h - 1.55)], .2, 10); [ball(CR, (x + q, y, h - .36), .06, 6) for q in (-.65, -.3, .3, .65)]
    if lamp: k = -1 if x > 0 else 1; tube(INK, [(x, y, 4.4), (x + .5 * k, y, 4.75), (x + .95 * k, y, 4.7)], .03); ball(mat('street', '#FFE7C0', glow='street', k=70), (x + 1.0 * k, y, 4.6), .11, 8)
PL = [(-3.0, 9.65), (-3.0, 24), (-3.05, 38), (3.05, 17.8), (3.05, 33.7)]; [pole(*p) for p in PL]
def wire(a, b, sag, r=.014, n=18): a, b = Vector(a), Vector(b); tube(INK, [tuple(a.lerp(b, t / n) - Vector((0, 0, sag * 4 * (t / n) * (1 - t / n)))) for t in range(n + 1)], r, 4)
for dx in (-.65, -.3, .3, .65): wire((-3.0 + dx, 9.65, 7.2), (-3.0 + dx, 24, 7.2), .7); wire((-3.0 + dx, 24, 7.2), (-3.05 + dx, 38, 7.2), .7); wire((3.05 + dx, 17.8, 7.2), (3.05 + dx, 33.7, 7.2), .7); wire((-3.0 + dx, -3, 7.4), (-3.0 + dx, 9.65, 7.2), .5)
wire((-3.0, 9.65, 6.5), (3.05, 17.8, 6.6), .7, .02); wire((-3.0, 9.65, 6.3), (3.5, 11.2, 6.0), .55, .02); wire((-3, 24, 6.6), (3.05, 17.8, 6.9), .8, .018); wire((-3, 24, 6.2), (3.05, 33.7, 6.6), .7, .018); wire((3.05, 17.8, 7.2), (3.6, 8, 6.9), .4, .016)
for i in range(11): t = (i + .5) / 11; a, b = Vector((-3.0, 9.65, 5.6)), Vector((3.4, 13.8, 5.0)); p = a.lerp(b, t) - Vector((0, 0, .8 * 4 * t * (1 - t))); poly([RED, CR, mat('blue', '#2747C9'), mat('yel', '#FFC61A')][i % 4], [(p.x - .17, p.y, p.z), (p.x + .17, p.y, p.z), (p.x, p.y, p.z - .34)])   # цирковые флажки
wire((-3.0, 9.65, 5.6), (3.4, 13.8, 5.0), .8, .012, 24)
# --- переезд, поезд рисуется в игре; дальше кусты, мачта, холмы и шатёр
for k in (-1, 1):
    for j in range(9): box([mat('yel', '#FFC61A'), INK][j % 2], k * 2.3 - .07, k * 2.3 + .07, 45.6, 45.74, j * .4, j * .4 + .4)
    for j in range(8): a = k * 2.3 - k * j * .28; box([mat('yel', '#FFC61A'), INK][j % 2], a, a - k * .28, 45.64, 45.7, 1.0, 1.1)
    box(INK, k * 2.3 - .42, k * 2.3 + .42, 45.55, 45.6, 2.5, 2.85); [ball(mat('cross', '#FF3A2A', glow='sign', k=30), (k * 2.3 + q, 45.5, 2.68), .13, 8) for q in (-.25, .25)]
box(mat('rail', '#6B5A58'), -30, 30, 47.2, 52, -.15, .05); box(mat('ground', '#4A5A48'), -120, 120, 52, 400, -.3, -.02); [box(STL, -30, 30, y, y + .1, .05, .16) for y in (48.4, 50.2)]
for i in range(26): x = R.uniform(-16, 16); bush((x, R.uniform(54, 66), 1.0), R.uniform(1.2, 2.4), 150, GR if R.random() < .7 else AU, .32)
for i in range(14): x = R.uniform(-26, 26); y = R.uniform(70, 100); h = R.uniform(3, 7); box([P1, P2, P3][i % 3], x, x + R.uniform(4, 8), y, y + 5, 0, h, 3); poly(mat('t_tile2', None, 'tile2', gloss=.06), [(x - .5, y - .5, h), (x + 7, y - .5, h), (x + 6, y + 2.5, h + 1.6), (x + .8, y + 2.5, h + 1.6)]); [poly(mat('far', '#FFD98A', glow=R.choice(['winA', 'winB', 'winC']), k=5), [(x + q, y - .02, 1.4), (x + q + .8, y - .02, 1.4), (x + q + .8, y - .02, 2.4), (x + q, y - .02, 2.4)]) for q in (1, 2.6)]
x, y, h = -7.5, 118, 34   # мачта
for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): tube(RED, [(x + a * 1.5, y + b * 1.5, 0), (x + a * .5, y + b * .5, h)], .16, 5)
for j in range(11): z = j * 3.1; w = 1.5 - z / h; q = 1.5 - (z + 3.1) / h; [tube([RED, CR][j % 2], p, .10, 4) for p in ([(x - w, y - w, z), (x + q, y - q, z + 3.1)], [(x + w, y - w, z), (x - q, y - q, z + 3.1)], [(x - w, y - w, z), (x + w, y - w, z)])]
tube(RED, [(x, y, h), (x, y, h + 6)], .10, 5); [box(CR, x + a - .5, x + a + .5, y - .6, y + .6, z, z + 1.6) for a, z in ((-1.1, h - 4), (1.1, h - 6), (0, h - 1.5))]; [ball(mat('beacon', '#FF2A2A', glow='sign', k=60), (x, y - .4, z), .35, 8) for z in (h + 6, h * .55)]
cx, cy, r = 11, 104, 9   # шапито на горизонте
for i in range(16): a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; m = [RED, CR][i % 2]; f = lambda t, q, z: (cx + q * math.cos(t), cy + q * math.sin(t), z); poly(m, [f(a, r, 0), f(b, r, 0), f(b, r, 5), f(a, r, 5)]); poly(m, [f(a, r + .6, 4.8), f(b, r + .6, 4.8), f(b, 2.4, 10), f(a, 2.4, 10)]); poly(m, [f(a, 2.4, 10), f(b, 2.4, 10), (cx, cy, 14.5)])
tube(INK, [(cx, cy, 14), (cx, cy, 17)], .1); poly(mat('yel', '#FFC61A'), [(cx, cy, 17), (cx - 2.2, cy, 16.4), (cx, cy, 15.8)]); [ball(mat('bulb2', '#FFD9A0', glow='lamp', k=30), (cx + (r + .7) * math.cos(t), cy + (r + .7) * math.sin(t), 4.9), .22, 6) for t in (math.pi + i * math.pi / 12 for i in range(13))]
HL = mat('hill', '#5B7A5A'); HF = mat('fuji', '#8493B4'); SN = mat('snow', '#F4F6FF')
def ridge(m, y, base, amp, seed, x0=-170, x1=170, n=60): q = random.Random(seed); ph = [q.uniform(0, 6.3) for _ in range(5)]; P = [(x0 + (x1 - x0) * i / n, base + amp * sum(math.sin(i / n * f * 6.3 + p) / f for f, p in zip((1.3, 2.7, 5.1, 9, 17), ph))) for i in range(n + 1)]; [poly(m, [(a[0], y, -2), (b[0], y, -2), (b[0], y + 20, b[1]), (a[0], y + 20, a[1])]) for a, b in zip(P, P[1:])]
ridge(HL, 210, 15, 7, 3); ridge(mat('hill2', '#6E8596'), 300, 30, 10, 8, -300, 300)
F = lambda t: 95 * (1 - abs(t) ** .62) * (1 if abs(t) < 1 else 0)
for i in range(40): a, b = -1 + i / 20, -1 + (i + 1) / 20; xa, xb = 28 + a * 170, 28 + b * 170; za, zb = F(a), F(b); poly(HF, [(xa, 600, -5), (xb, 600, -5), (xb, 640, zb), (xa, 640, za)]); s = 48 + 5 * math.sin(i * 2.1); t = 48 + 5 * math.sin(i * 2.1 + 2.1); za > s and zb > t and poly(SN, [(xa, 600 + 40 * s / za - 1, s), (xb, 600 + 40 * t / zb - 1, t), (xb, 639, zb), (xa, 639, za)])
# --- сборка сеток
for m, (v, f, u) in GEO.items():
    me = bpy.data.meshes.new(m); me.from_pydata(v, [], f); uv = me.uv_layers.new(); co = np.array(u, np.float32).ravel(); assert len(co) == 2 * len(me.loops), (m, len(co), len(me.loops)); uv.data.foreach_set('uv', co); me.materials.append(MAT[m]); o = bpy.data.objects.new(m, me); S.collection.objects.link(o)
print('граней', sum(len(f) for _, f, _ in GEO.values()), 'групп света', {k: len(v) for k, v in GLOW.items()}, flush=True)
# --- камера, свет, рендер
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.location = (.26, -.9, 1.6); cam.rotation_euler = (math.radians(90), 0, math.radians(1.2)); cam.data.lens = 26; cam.data.sensor_width = 36; cam.data.shift_y = .115; cam.data.clip_end = 2000
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.transparent_max_bounces = 6; S.cycles.filter_width = .8; S.cycles.sample_clamp_indirect = 4; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
S.render.resolution_x, S.render.resolution_y = W, H; S.render.film_transparent = True; S.cycles.transparent_max_bounces = 8; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'; S.render.use_persistent_data = True; S.view_settings.view_transform = 'Raw' if 'Raw' in [i.name for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; N_, L_ = wd.node_tree.nodes, wd.node_tree.links
sd = bpy.data.lights.new('sun', 'SUN'); sd.angle = math.radians(.9); so = bpy.data.objects.new('sun', sd); S.collection.objects.link(so)
gl = bpy.data.lights.new('glow', 'AREA'); gl.shape = 'RECTANGLE'; gl.size = 60; gl.size_y = 24; go = bpy.data.objects.new('glow', gl); go.location = (0, 95, 14); go.rotation_euler = (math.radians(-90), 0, 0); go.rotation_euler = Vector((0, -1, 0)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(go); go.visible_camera = False
def arc(k, n):   # дуга солнца: всходит в конце улицы слева, проходит над домами, садится в конце улицы справа
    t = (k + .5) / n; el = math.radians(4 + 72 * math.sin(math.pi * t) ** .85); az = math.radians(np.interp(t, [0, .10, .30, .5, .70, .90, 1], [-6, -14, -62, -160 + 80, 60, 14, 7])) if False else math.radians(np.interp(t, [0, .10, .30, .47, .53, .70, .90, 1], [-6, -16, -58, -80, 80, 58, 16, 7])); return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
def shot(name, sky=0, sun=None, glow=0, grp=None):
    bg.inputs[1].default_value = sky; bg.inputs[0].default_value = (1, 1, 1, 1); sd.energy = 3.2 if sun else 0
    if sun: so.rotation_euler = (-sun).to_track_quat('-Z', 'Y').to_euler()
    so.hide_render = not sun; gl.energy = glow; go.hide_render = not glow
    for g, L in GLOW.items():
        for e, k in L: e.inputs[1].default_value = k if g == grp else 0
    S.render.filepath = OUT + name + '.exr'; bpy.ops.render.render(write_still=True); print('готов', name, flush=True)
K = 36; json.dump(dict(K=K, dirs=[list(arc(k, K)) for k in range(K)]), open(OUT + 'arc.json', 'w')); go_ = lambda n: 'all' in WHAT or n in WHAT
if go_('test'): shot('test', .9, arc(5, K)); 
if go_('sky'): shot('sky', 1.)
if go_('glow'): shot('glow', 0, None, 60000)
for g in GLOW:
    if go_('L') or go_(g):
        shot('L_' + g, 0, None, 0, g); q = S.cycles.max_bounces, S.cycles.samples, S.cycles.use_denoising; S.cycles.max_bounces = 0; S.cycles.samples = 24; S.cycles.use_denoising = False; shot('E_' + g, 0, None, 0, g); S.cycles.max_bounces, S.cycles.samples, S.cycles.use_denoising = q   # E: сами лампы, без света от них
for k in range(K):
    if go_('suns') or go_(f's{k}'): shot(f'S_{k:02d}', 0, arc(k, K))
if go_('z'):   # глубина и маска
    S.cycles.samples = 16; S.cycles.use_denoising = False; vl = S.view_layers[0]; vl.use_pass_z = True; M = bpy.data.materials.new('z'); M.use_nodes = True; n = M.node_tree.nodes; n.clear(); o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission'); c = n.new('ShaderNodeCameraData'); M.node_tree.links.new(c.outputs['View Z Depth'], e.inputs[1]); M.node_tree.links.new(e.outputs[0], o.inputs[0]); vl.material_override = M; bg.inputs[1].default_value = 0; so.hide_render = go.hide_render = True; S.render.image_settings.color_depth = '32'; S.render.filepath = OUT + 'z.exr'; bpy.ops.render.render(write_still=True)
