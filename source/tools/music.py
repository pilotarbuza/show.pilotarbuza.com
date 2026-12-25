# Музыка игр и меню -> dist/film/mus/<имя>.js. В играх четыре песни с того места, где уже работает бочка, в меню 8-битный цирк.
# SONGS=0: открытая версия без песен, в играх свои 8-битные мелодии. Запуск: python3 tools/music.py [имена]. Исходники песен лежат в music/
import sys, json, base64, subprocess, os, numpy as np; from groups import *
sys.path.insert(0, S3 + '/audio'); import score as SC; from score import Tape, M; from mix import lufs, SR, N
O = os.environ.get('OUT', D + '/../dist/film/mus/'); MU = os.environ.get('MUS', D + '/../music'); os.makedirs(O, exist_ok=True)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def pack(id, y, L):   # петля с запасом по краям: стык попадает внутрь одинакового звука
    p = N(.4); z = np.concatenate([y[-p:], y, y[:p]]); I, _ = lufs(y); g = min(10 ** ((L - I) / 20), .89 / np.abs(z).max()); z = z * g
    f = f'/tmp/mus_{id}.m4a'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', f], input=z.astype(np.float32).tobytes(), check=True)
    b = open(f, 'rb').read(); open(f'{O}{id}.js', 'w').write('MUS(%s)' % json.dumps(dict(k=id, d=round(len(y) / SR, 6), s=.6, i=.4, a=base64.b64encode(b).decode()), separators=(',', ':'))); print(f'{id}: {len(y)/SR:.2f} с, {I+20*np.log10(g):.1f} LUFS, {len(b)//1024} КБ', flush=True)
# --- песни: темп, начало сетки и куски в тактах, где есть бочка
ROCK = dict(cake=('rock1', 'Пососи', 129.0, .8033, [(7, 31)]), table=('rock2', 'Папин танк', 99.0, 1.262, [(8, 16), (35, 43), (47, 55)]), jet=('rock3', 'Быстро', 150.375, 1.082, [(8, 24), (64, 72), (32, 36), (40, 44)]), beach=('rock4', 'Ратататата', 138.0, .054, [(4, 20), (56, 72)]))
def rock(id):
    f, nm, bpm, t0, seg = ROCK[id]; x = dec(f'{MU}/{f}.m4a'); bar = 240 / bpm; out = None; q = N(.008); w = np.linspace(0, 1, q)[:, None]
    for a, b in seg:   # режем за 8 мс до доли, склейка успевает до удара
        i = N(t0 + a * bar - .008); j = i + N((b - a) * bar); print(f'  {nm}: такты {a}–{b}, {i/SR:.3f}–{j/SR:.3f} с'); y = x[i:j + q].copy()
        if out is None: out = y
        else: out[-q:] = out[-q:] * (1 - w) + y[:q] * w; out = np.concatenate([out, y[q:]])
    out[:q] = out[:q] * w + out[-q:] * (1 - w); pack(id, out[:-q], -19)
# --- меню: «Выход гладиаторов» Юлиуса Фучика (1897), канкан Жака Оффенбаха (1858) и свои цирковые темы из score.py
SC.CH.update(C=('C', 'E', 'G'), Dm7=('D', 'F', 'C')); SC.FIFTH.update(C='G')
P1, P2 = 'C6/2 B5/2 Bb5/1 B5/1 Bb5/1 A5/1|Ab5/2 G5/2 F#5/2 G5/2', 'A5/2 G#5/2 G5/1 G#5/1 G5/1 F#5/1|F5/2 E5/2 D#5/2 E5/2'
P3 = 'G5/2 F5/1 F5/1 C#5/2 D5/2'; UP = 'B4/1 C5/1 C#5/1 D5/1 D#5/1 E5/1 F5/1 F#5/1'
G1 = M('|'.join([P1, P2, P3, P3, UP, 'G5/1 G#5/1 A5/1 Bb5/1 A5/2 G5/2'])); G2 = M('|'.join([P1, P2, P3, UP, 'G5/2 B5/2 D6/2 B5/2', 'C6/2 G5/2 C6/2 R/2'])); Gc1 = 'C C C C C C C C Dm7 G7 Dm7 G7 G7 G7 G7 G7'.split(); Gc2 = 'C C C C C C C C Dm7 G7 G7 G7 G7 G7 C C'.split()
CAN = M('C5/8|D5/2 F5/2 E5/2 D5/2|G5/4 G5/4|G5/2 A5/2 E5/2 F5/2|D5/4 D5/4|D5/2 F5/2 E5/2 D5/2|C5/2 C6/2 B5/2 A5/2|G5/2 F5/2 E5/2 D5/2'); CANe = CAN[:6] + M('C5/2 C6/2 B5/2 G5/2|C6/4 C5/2 R/2'); Cc = 'C G7 C Am G7 G7 C G7'.split(); Cce = 'C G7 C Am G7 G7 G7 C'.split()
def glad():   # четверть 0,2885 с: живой цирковой темп
    q = .2885; b = 4 * q; T = Tape(40 * b); t = 0
    for mel, ch, kw in ((G1, Gc1, {}), (G2, Gc2, dict(harm=True)), (None, None, {}), (G1, Gc1, dict(duty=.5)), (G2, Gc2, dict(harm=True))):
        if mel is None: T.comp(SC.Bc, t, b / 2 * 1, [i // 2 for i in range(16)], 'march', .5, .9) if False else [T.comp(SC.Bc, t + i * b / 2, b / 2, [i], 'galop', .46, .8) for i in range(16)]; T.mel(SC.B_, SC.Bc, t, b / 2, 8, range(16), .56, duty=.5, env='lead', harm=True); t += 8 * b; continue
        T.comp(ch, t, b / 2, range(16), 'galop', .52); T.mel(mel, ch[::2], t, b, 8, range(8), .62, **kw); t += 8 * b
    return T.mix(True)
def can():
    b = .70; T = Tape(48 * b); t = 0
    for mel, ch, n, kw in ((CAN, Cc, 8, {}), (CANe, Cce, 8, dict(harm=True)), (SC.A_, SC.Ac, 16, dict(duty=.5)), (CAN, Cc, 8, dict(oct_=0, harm=True)), (CANe, Cce, 8, dict(harm=True, duty=.5))): T.comp(ch, t, b, range(n), 'galop', .5); T.mel(mel, ch, t, b, 8, range(n), .6, **kw); t += n * b
    return T.mix(True)
def march():
    b = .77; h = .96; T = Tape(32 * b + 16 * h); T.comp(SC.Bc, 0, b, range(16), 'march', .5); T.mel(SC.B_, SC.Bc, 0, b, 8, range(16), .58, harm=True); t = 16 * b; T.comp(SC.Hc, t, h, range(16), 'haban', .5); T.mel(SC.H_, SC.Hc, t, h, 8, range(16), .55, duty=.5); t += 16 * h; T.comp(SC.Bc, t, b, range(16), 'galop', .46); T.mel(SC.B_, SC.Bc, t, b, 8, range(16), .58, duty=.5, harm=True); return T.mix(True)
MENU = dict(idc=glad, idd=can, idh=march)
if __name__ == '__main__':
    for k in sys.argv[1:] or [*ROCK, *MENU]: pack(k, SC.loops([*ROCK].index(k)), -21) if k in ROCK and os.environ.get('SONGS') == '0' else rock(k) if k in ROCK else pack(k, MENU[k](), -21)
