// Оформление вокруг игр: клоун на одноколёсном, зернистый переход, билет, коробка с пружиной. Картинки лежат в src/site, рисуются в art/site
import { $, R, gsap, onSize, clamp } from './core.js'; import S from './site.json'; import { sfx } from './audio.js';
export const TEARS = S.tears;
const TAU = Math.PI * 2, L1 = 150, L2 = 150, WR = 118;
// клоун: педали крутятся вместе с колесом, четыре куска билета летают по кругу. y: 0 на земле. k: масштаб
export function clown(par, { speed = 0, sway = 26 } = {}) {
  const box = document.createElement('div'); box.className = 'clown'; par.append(box); const E = {}, add = (id, n = id, flip) => { const [w, h, px, py] = S.rig[n], e = document.createElement('i'); e.className = 'c_' + n; e.style.cssText = `width:${w}px;height:${h}px;margin:${-py}px 0 0 ${-px}px;transform-origin:${px}px ${py}px`; box.append(e); E[id] = { e, f: flip ? -1 : 1 }; };
  add('t2', 'thigh'); add('s2', 'shin'); add('b2', 'boot'); add('al', 'arm', 1); add('wheel'); add('fork'); add('t1', 'thigh'); add('s1', 'shin'); add('b1', 'boot'); add('body'); add('ar', 'arm'); add('head'); for (let i = 1; i < 5; i++) add('p' + i, 'scrap' + i);
  const put = (id, x, y, r) => { const o = E[id]; o.e.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${r.toFixed(4)}rad)` + (o.f < 0 ? ' scaleX(-1)' : ''); };
  const C = { box, x: 0, a: .4, v: speed, t: Math.random() * 9, lean: 0, live: true }; let last = performance.now(), px = null;
  const leg = (i, a, hy, cy) => { const fx = Math.cos(a) * 50 - 8, fy = cy + Math.sin(a) * 50 - 46, dx = fx, dy = fy - hy, d = Math.min(Math.hypot(dx, dy), L1 + L2 - 2), t = Math.atan2(dy, dx) - Math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)), kx = Math.cos(t) * L1, ky = hy + Math.sin(t) * L1; put('t' + i, 0, hy, t - Math.PI / 2); put('s' + i, kx, ky, Math.atan2(fy - ky, fx - kx) - Math.PI / 2); put('b' + i, fx, fy, Math.sin(a) * .16); };
  const frame = now => { if (!C.live) return; const dt = Math.min(.05, (now - last) / 1000); last = now; C.t += dt; if (px !== null) C.a += (C.x - px) / WR; px = C.x; C.a += C.v * dt; const s = Math.sin(C.t * 1.7), rock = s * sway; C.a += Math.cos(C.t * 1.7) * 1.7 * sway / WR * dt; // балансирует: чуть вперёд, чуть назад
    const cy = -WR, sy = cy - 236, hy = sy - 6; box.style.setProperty('--x', rock.toFixed(2) + 'px'); box.style.setProperty('--r', (-s * .035 + C.lean).toFixed(4) + 'rad');
    leg(2, C.a + Math.PI, hy, cy); put('wheel', 0, cy, C.a); put('fork', 0, sy, 0); leg(1, C.a, hy, cy); const b = Math.sin(C.t * 3.4) * 2.5; put('body', 0, sy - 4 + b, 0); const T = 2.5, w = i => (C.t / T + i / 4) % 1, th = Math.sin(C.t / T * TAU * 4) * .07; put('al', -52, sy - 172 + b, .1 + th); put('ar', 52, sy - 172 + b, -.1 + th); put('head', 4, sy - 222 + b * 1.4, Math.sin(C.t * 1.7 + .6) * .07);
    for (let i = 0; i < 4; i++) { const u = w(i), hx = 262, y0 = sy - 372; let x, y; if (u < .74) { const q = u / .74; x = hx - 2 * hx * q; y = y0 - 4 * 330 * q * (1 - q); } else { const q = (u - .74) / .26; x = -hx + 2 * hx * q; y = y0 + 4 * 175 * q * (1 - q); } put('p' + (i + 1), x, y, Math.sin(u * TAU + i) * .5); }
    requestAnimationFrame(frame); };
  requestAnimationFrame(frame); C.stop = () => { C.live = false; box.remove(); }; return C;
}
// зернистый переход: краска проступает пятнами, как край мазка
const NW = 480, NH = 270; let N, cv, g2, img, D32, V = { v: 0 }, rgb = [5, 5, 6];
function field() { const lo = [], W = 22, H = 13; for (let i = 0; i < W * H; i++) lo.push(Math.random()); N = new Uint8Array(NW * NH); const v = new Float32Array(NW * NH), ss = t => t * t * (3 - 2 * t); let a = 9, b = -9; for (let y = 0; y < NH; y++) for (let x = 0; x < NW; x++) { const fx = x / NW * (W - 1.001), fy = y / NH * (H - 1.001), i = fx | 0, j = fy | 0, u = ss(fx - i), w = ss(fy - j), p = lo[j * W + i] * (1 - u) + lo[j * W + i + 1] * u, q = lo[(j + 1) * W + i] * (1 - u) + lo[(j + 1) * W + i + 1] * u, n = p * (1 - w) + q * w + Math.random() * .34; v[y * NW + x] = n; a = Math.min(a, n); b = Math.max(b, n); } for (let i = 0; i < v.length; i++) N[i] = 1 + (v[i] - a) / (b - a) * 254; }
function draw() { const L = new Uint32Array(256), c = rgb[0] | rgb[1] << 8 | rgb[2] << 16, v = V.v * 1.12 * 255; for (let i = 0; i < 256; i++) L[i] = (clamp((v - i) / 26) * 255 << 24 | c) >>> 0; for (let i = 0; i < N.length; i++) D32[i] = L[N[i]]; g2.putImageData(img, 0, 0); }
export function fade(to, dur = .35, color, from) { // сплошной цвет при 1, пусто при 0
  if (!cv) { field(); cv = document.createElement('canvas'); cv.width = NW; cv.height = NH; g2 = cv.getContext('2d'); img = g2.createImageData(NW, NH); D32 = new Uint32Array(img.data.buffer); $('#dip').append(cv); }
  if (color) rgb = [1, 3, 5].map(i => parseInt((color.length < 7 ? '#' + [...color.slice(1)].map(x => x + x).join('') : color).slice(i, i + 2), 16)); if (from !== undefined) V.v = from; gsap.killTweensOf(V); cv.style.visibility = 'visible'; draw(); if (!dur) { V.v = to; draw(); if (!to) cv.style.visibility = 'hidden'; return Promise.resolve(); }
  return gsap.to(V, { v: to, duration: dur, ease: 'none', onUpdate: draw, onComplete: () => { if (!to) cv.style.visibility = 'hidden'; } });
}
// кусочки билета: собранные горят, остальные только контуром
export const mini = n => `<div class="mini"><i class="no"></i>${TEARS.map((p, i) => `<i class="ok${i < n ? ' on' : ''}" style="clip-path:${p}"></i>`).join('')}</div>`;
// коробка: крышки нет, пружина тянется к перчатке. set(y) двигает перчатку, пружина рисуется следом
export function toy(par) {
  const e = document.createElement('div'); e.className = 'toy'; e.innerHTML = '<svg viewBox="-100 -1000 200 1000"><path class="a"/><path class="b"/></svg><i class="toyb"></i><i class="gl"></i>'; par.append(e); const [a, b] = e.querySelectorAll('path'), gl = $('.gl', e);
  const o = { e, set(h, dx = 0) { let d = ''; const n = 5, m = n * 22; for (let i = 0; i <= m; i++) { const t = i / m, w = t * n * TAU, r = 36 - 5 * t; d += (i ? 'L' : 'M') + (Math.sin(w) * r + dx * t * t).toFixed(1) + ' ' + (-t * h - 6 + Math.cos(w) * 9).toFixed(1); } a.setAttribute('d', d); b.setAttribute('d', d); gl.style.transform = `translate(${dx}px,${-h}px) rotate(${dx * .002}rad)`; } }; o.set(20); return o;
}
