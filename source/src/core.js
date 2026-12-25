// Общие мелочи: размеры экрана, покадровые часы, случайные числа
import gsap from 'gsap';
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const rnd = (a, b) => a + Math.random() * (b - a), pick = a => a[Math.random() * a.length | 0], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
export const wait = s => new Promise(r => gsap.delayedCall(s, r));
export const R = { w: 1, h: 1, a: 1, wide: false, paused: false, slow: matchMedia('(prefers-reduced-motion: reduce)').matches };
export const letters = (t, hi = -1) => t.split(' ').map((w, n) => `<span class="wd${n === hi ? ' mk' : ''}">${[...w].map(c => `<i>${c}</i>`).join('')}</span>`).join(' '); // hi: слово на мазке

const subs = new Set();
const size = () => { R.w = innerWidth; R.h = innerHeight; R.a = R.w / R.h; R.wide = R.a > 1; document.documentElement.classList.toggle('wide', R.wide); document.documentElement.style.setProperty('--un', R.wide ? Math.min(R.w * .005, R.h * .0074) : Math.min(R.w * .01, R.h * .0056)); subs.forEach(f => f()); };
addEventListener('resize', size); size();
export const onSize = f => { subs.add(f); f(); return () => subs.delete(f); };

// покадровые функции: на паузе стоят
const ticks = new Set(); export const stat = { fps: 60 };
let last = performance.now(), acc = 0, nf = 0;
gsap.ticker.add(() => { const now = performance.now(), raw = (now - last) / 1000; last = now; if (raw < .5) { acc += raw; if (++nf > 60) { stat.fps = nf / acc; acc = nf = 0; } } if (!R.paused) { const dt = Math.min(raw, .05); ticks.forEach(f => f(dt)); } });
gsap.ticker.lagSmoothing(200, 33);
export const onTick = f => { ticks.add(f); return () => ticks.delete(f); };
export { gsap };
// Файлы игры. На сайте с ключом они лежат зашифрованными: дверь (tools/site) ставит window.OPEN, и файл приходит уже открытым, адресом blob:
export const LOCK = !!window.OPEN; export const file = p => LOCK ? window.OPEN(p) : Promise.resolve(p);
export const pack = p => file(p).then(u => new Promise(r => { const e = document.createElement('script'); e.src = u; e.onload = e.onerror = () => { e.remove(); if (LOCK) URL.revokeObjectURL(u); r(); }; document.head.append(e); }), () => { });
