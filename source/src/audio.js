// Звуки игр синтезируются на лету, музыка это петли: песни в играх и 8-битный цирк в меню, у роликов звук свой
import { pack } from './core.js'; import L from './loops.json';
let ac, out, mus, lp, noise, cur = ''; export let muted = false;
try { muted = localStorage.getItem('show.mute') === '1'; } catch {}
export function unlock() {
  if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ac = new C(); out = ac.createGain(); out.gain.value = muted ? 0 : .5; const cp = ac.createDynamicsCompressor(); out.connect(cp); cp.connect(ac.destination);
    mus = ac.createGain(); mus.gain.value = muted ? 0 : 1; lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = .4; lp.frequency.value = 20000; mus.connect(lp); lp.connect(ac.destination);
    noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  if (ac.state === 'suspended') ac.resume();
}
document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ice || ac.resume(); });
let ice = false; export const freeze = p => { ice = p; if (ac) p ? ac.suspend() : ac.resume(); }; // пауза: голос и эффекты стоят вместе с картинкой
export const ctx = () => ac, bus = () => out;
export function setMute(m) { muted = m; if (out) { out.gain.value = m ? 0 : .5; mus.gain.value = m ? 0 : 1; } try { localStorage.setItem('show.mute', m ? '1' : '0'); } catch {} }
const T = (f0, f1, d, { type = 'square', v = .2, at = 0 } = {}) => { const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g); g.connect(out); o.start(t); o.stop(t + d + .02); };
const N = (d, f, { v = .4, at = 0, q = 1, type = 'lowpass', f1 } = {}) => { const t = ac.currentTime + at, s = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noise; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (f1) b.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); s.connect(b); b.connect(g); g.connect(out); s.start(t); s.stop(t + d + .02); };
const S = {
  tap: () => T(520, 260, .07, { v: .12 }), pop: () => T(300, 900, .09, { type: 'sine', v: .3 }),
  slap: () => { N(.09, 2600, { v: .7, type: 'bandpass' }); T(190, 60, .1, { type: 'sine', v: .5 }); },
  ouch: () => T(480 + Math.random() * 200, 180, .18, { type: 'sawtooth', v: .1, at: .06 }),
  crash: () => { N(.3, 5200, { v: .5, type: 'highpass' });[1900, 2700, 3400].forEach((f, i) => T(f, f * .8, .2, { type: 'triangle', v: .12, at: i * .03 })); },
  steal: () => { T(700, 160, .22, { type: 'triangle', v: .25 }); }, thud: () => { T(120, 45, .2, { type: 'sine', v: .7 }); N(.12, 400); },
  boom: () => { T(150, 28, .7, { type: 'sine', v: .9 }); N(.6, 1400, { v: .9, f1: 90 }); }, fizz: () => N(.14, 3000, { v: .3, type: 'highpass', f1: 900 }),
  hit: () => { T(260, 70, .25, { type: 'sawtooth', v: .25 }); N(.15, 900); }, tick: () => T(1100, 1050, .05, { v: .1 }), alarm: () => T(880, 870, .1, { v: .14 }),
  good: () => [523, 659, 784].forEach((f, i) => T(f, f, .14, { type: 'triangle', v: .3, at: i * .07 })), bad: () => [330, 311, 233].forEach((f, i) => T(f, f * .97, .2, { type: 'sawtooth', v: .13, at: i * .13 })),
  win: () => [392, 523, 659, 784, 659, 784, 1047].forEach((f, i) => { T(f, f, .18, { v: .12, at: i * .11 }); T(f / 2, f / 2, .18, { type: 'triangle', v: .25, at: i * .11 }); }),
  relay: () => { N(.05, 1800, { v: .7, type: 'bandpass' }); T(95, 40, .18, { type: 'sine', v: .8 }); N(.5, 160, { v: .25, at: .02 }); }, bulb: () => T(1500 + Math.random() * 900, 1400, .03, { v: .05 }),
  gear: () => { for (let i = 0; i < 9; i++) { N(.03, 2400, { v: .35, type: 'bandpass', at: i * .055 }); T(210 + i * 16, 180, .03, { v: .07, at: i * .055 }); } }, servo: () => T(140, 420, .35, { type: 'sawtooth', v: .06 }), clack: () => { N(.06, 3200, { v: .8, type: 'bandpass' }); T(230, 70, .12, { v: .3 }); },
  zap: () => { T(1800, 60, .28, { type: 'sawtooth', v: .16 }); N(.25, 6000, { v: .25, type: 'highpass' }); }, scan: () => { T(180, 900, 1.1, { type: 'sine', v: .12 }); T(184, 905, 1.1, { type: 'sine', v: .12 }); }, beep: () => T(1250, 1250, .12, { v: .12 }),
  steam: () => N(1.5, 5200, { v: .6, type: 'highpass', f1: 1400 }), crowd: () => { for (let i = 0; i < 7; i++) N(2.6, 500 + i * 260, { v: .2, type: 'bandpass', q: 3, at: i * .05, f1: 420 + i * 160 }); }, murmur: () => { for (let i = 0; i < 4; i++) N(5, 260 + i * 130, { v: .07, type: 'bandpass', q: 4 }); },
  heart: () => { T(62, 38, .2, { type: 'sine', v: .9 }); T(56, 34, .24, { type: 'sine', v: .7, at: .22 }); }, down: () => { T(420, 24, 1.3, { type: 'sawtooth', v: .13 }); T(210, 20, 1.4, { type: 'sine', v: .4 }); }, riser: () => { N(1.6, 300, { v: .02, type: 'bandpass', f1: 6000 }); T(60, 480, 1.6, { type: 'sawtooth', v: .05 }); },
  shing: () => { N(.35, 7000, { v: .3, type: 'highpass' }); [2900, 4300, 5150].forEach(f => T(f, f * .97, .7, { type: 'sine', v: .07 })); }, chop: () => { N(.12, 1500, { v: 1 }); T(140, 30, .4, { type: 'sine', v: 1 }); N(.08, 5200, { v: .5, type: 'highpass' }); }, boing: () => { for (let i = 0; i < 7; i++) T(170 + i % 2 * 130 - i * 8, 300 - i * 20, .1, { type: 'triangle', v: .3 - i * .035, at: i * .085 }); },
  stamp: () => { T(110, 38, .25, { type: 'sine', v: 1 }); N(.1, 900, { v: .8 }); }, ding: () => { [1568, 3136, 4710].forEach((f, i) => T(f, f, 1.1 - i * .25, { type: 'sine', v: .3 / (i + 1) })); }, sizzle: () => { for (let i = 0; i < 22; i++) N(.05, 4200 + Math.random() * 3000, { v: .22 * Math.random(), type: 'highpass', at: i * .07 + Math.random() * .05 }); }, jet: () => { N(1.6, 200, { v: .9, f1: 2600 }); T(50, 190, 1.5, { type: 'sawtooth', v: .15 }); }, creak: () => { for (let i = 0; i < 5; i++) T(300 + Math.random() * 90, 240, .07, { type: 'sawtooth', v: .05, at: i * .09 }); }, dingdong: () => { T(784, 784, .6, { type: 'sine', v: .25 }); T(622, 622, .9, { type: 'sine', v: .25, at: .42 }); },
  drum: () => { for (let i = 0; i < 16; i++) N(.05, 900, { v: .12 + i * .018, at: i * .05 }); }, whoosh: () => N(.45, 300, { v: .45, type: 'bandpass', f1: 3200 }),
  fuse: () => { for (let i = 0; i < 40; i++) N(.045, 3600 + Math.random() * 3600, { v: .10 + i * .006, type: 'highpass', at: i * .048 }); }, click: () => { N(.03, 2600, { v: .6, type: 'bandpass' }); T(760, 380, .04, { v: .1 }); },
  cup: () => { T(900, 1300, .06, { type: 'sine', v: .14 }); N(.05, 1500, { v: .1 }); }, honk: () => { T(330, 300, .16, { type: 'sawtooth', v: .2 }); T(247, 220, .22, { type: 'sawtooth', v: .2, at: .17 }); },
};
export const sfx = n => { if (ac && !muted) try { S[n](); } catch {} };
export const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch {} };
// петли: один источник, точка возврата лежит в запасе по краям файла, поэтому шва нет
const buf = {}, on = {}, bytes = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };
// песни игр и музыка меню лежат отдельными файлами film/mus/*.js, подгружаются заранее
const src = {}, file = k => L[k] ? Promise.resolve() : src[k] ||= pack(`film/mus/${k}.js`); window.MUS = q => { L[q.k] = q; };
export const warm = (...ids) => ac ? Promise.all(ids.map(k => buf[k] ||= file(k).then(() => new Promise(r => { try { const p = ac.decodeAudioData(bytes(L[k].a), b => r(b), () => r(null)); p && p.catch && p.catch(() => r(null)); } catch { r(null); } })))) : Promise.resolve([]);
export const cool = k => { delete buf[k]; }; // сыгранную песню из памяти убираем
export async function loop(k, { at = () => 0, v = 1, fade = .05 } = {}) { // at: откуда играть, спрашиваем в последний момент
  if (!ac || on[k]) return; const o = on[k] = { t0: 0 }, [b] = await warm(k); if (on[k] !== o || !b) return; const q = L[k], s = ac.createBufferSource(), g = ac.createGain(), t = ac.currentTime; s.buffer = b; s.loop = true; s.loopStart = q.s; s.loopEnd = q.s + q.d; g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + fade); s.connect(g); g.connect(mus); const a = at() % q.d; s.start(0, q.i + a); o.s = s; o.g = g; o.t0 = t - a; o.d = q.d;
}
export function unloop(k, fade = .25) { const o = on[k]; if (!o) return; delete on[k]; if (!o.s) return; const t = ac.currentTime; o.g.gain.cancelScheduledValues(t); o.g.gain.setTargetAtTime(0, t, fade / 3); o.s.stop(t + fade * 1.6); }
export const phase = k => { const o = on[k]; return o && o.s ? (ac.currentTime - o.t0) % o.d : -1; };
export const muffle = (f, t = .08) => lp && lp.frequency.setTargetAtTime(f, ac.currentTime, t); // музыка за брезентом
// пока идут правила и отсчёт, песня глухо слышна из-за брезента, а игра начинается ровно с бочки
export function music(k) { if (k === cur) return; unloop(cur, .3); cur = k; if (k) { muffle(480, .01); loop(k, { fade: .5, v: .8 }); } else muffle(20000, .3); }
export function go() { if (!cur) return; unloop(cur, .03); muffle(20000, .004); loop(cur, { fade: .003, v: .85 }); }
