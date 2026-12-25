// Показ: ролики из Blender со своим звуком. Куклы на афишах крутятся по кругу, их музыка идёт отдельной петлёй без шва
import F from './film.json'; import TINY from './tiny.json'; import { $, R, gsap, onSize, clamp, pack, file, LOCK } from './core.js'; import { sfx, ctx, muted, loop, unloop, phase } from './audio.js'; import { el, click } from './ui.js';
const root = $('#film'), col = $('.col', root), V = [...col.querySelectorAll('video')];
let cur = 0, act = null, ver = 0; export const film = { id: '', F, root }; const live = () => ctx() && ctx().state === 'running';
// файл ролика заранее целиком в память; если не успел скачаться, играем прямо с сервера
const url = id => `film/${id}.mp4`, blob = {}, job = {}, stop = {}, disk = location.protocol === 'file:';
export function get(id) { if (disk || blob[id]) return Promise.resolve(); if (job[id]) return job[id]; const c = stop[id] = new AbortController(); return job[id] = (LOCK ? file(url(id)) : fetch(url(id), { signal: c.signal }).then(r => { if (!r.ok) throw 0; return r.blob(); }).then(b => URL.createObjectURL(new Blob([b], { type: 'video/mp4' })))).then(u => { blob[id] = u; }).catch(() => { }).then(() => { delete job[id]; }); }
export async function ahead(...ids) { for (const i of ids) await get(i); }
export function drop(id) { if (blob[id]) { URL.revokeObjectURL(blob[id]); delete blob[id]; } } // сыгранный длинный ролик больше не держим в памяти
function load(v, id, lp) { // если этот ролик уже грузится в этот экран, ждём ту же загрузку
  v.loop = !!lp; if (v.dataset.id === id) return v.ld; v.dataset.id = id;
  return v.ld = (async () => { if (LOCK) await get(id); else if (job[id]) await Promise.race([job[id], new Promise(r => setTimeout(r, 900))]); if (v.dataset.id !== id) return; if (!blob[id] && job[id]) stop[id].abort(); v.src = blob[id] || url(id); v.load(); })();
}
export function prep(id, lp) { const p = load(V[1 - cur], id, lp); p && p.catch(() => { }); }
export const prime = () => V.forEach(v => { if (!v.dataset.id) { v.src = TINY.v; v.muted = false; const p = v.play(); p && p.catch(() => { }); } }); // первое нажатие разрешает звук обоим экранам
export async function show(id, { loop: lp = false } = {}) {
  const my = ++ver, v = V[1 - cur], old = V[cur], f = F[id], A = { id, t: 0, fake: false, end: null, v, lp }; const fin = new Promise(r => A.end = r);
  root.classList.add('on'); film.id = id; let n, w = LOCK && setTimeout(() => n = el('<div class="wt">Клоун бежит за плёнкой</div>'), 900); await load(v, id, lp); clearTimeout(w); n && n.remove(); if (my !== ver) return; if (v.readyState > 0 && v.currentTime) v.currentTime = 0; v.playbackRate = 1;
  const ok = await start(v, lp); if (my !== ver) return; if (!ok) A.fake = true; // ролик не открылся: история идёт по часам с субтитрами
  else await new Promise(r => { let d = 0; const g = () => d++ || r(); if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(g); else v.addEventListener('timeupdate', g, { once: true }); setTimeout(g, 400); });
  if (my !== ver) return; v.classList.add('on'); old.classList.remove('on'); if (old !== v) old.pause(); cur = 1 - cur; if (act && act.lp) unloop(act.id, .3); act = A; sub(null); v.onended = () => { if (act === A && !lp) { sub(null); A.end(); } };
  return lp ? undefined : fin;
}
async function start(v, lp) {
  v.muted = lp || muted; for (let i = 0; ; i++) { try { await v.play(); return true; } catch (e) { if (v.error || (e && e.name === 'NotSupportedError')) return false; if (!e || e.name !== 'AbortError' || i > 4) break; await new Promise(r => setTimeout(r, 60)); } } // AbortError: ролик ещё перезагружался, пробуем снова
  await new Promise(r => { const b = el('<div class="veil"><button class="btn">Включить свет</button></div>'); click($('.btn', b), () => { v.play().catch(() => { }); b.remove(); r(); }); }); // браузер попросил нажатие
  try { await v.play(); return true; } catch { return false; }
}
export const mute = m => { if (act && !act.lp) act.v.muted = m; };
// субтитры: слово загорается, когда звучит
let se = null, sl = null, sp = []; export let subs = true; try { subs = localStorage.getItem('show.subs') !== '0'; } catch { }
export const setSubs = v => { subs = v; try { localStorage.setItem('show.subs', v ? '1' : '0'); } catch { } if (!v) sub(null); };
function sub(l) { if (l === sl) return; sl = l; if (se) { const e = se; se = null; gsap.to(e, { opacity: 0, duration: .15, onComplete: () => e.remove() }); } if (!l) return; se = el(`<div class="sub"><p>${l[2].split(' ').map(x => `<span>${x}</span>`).join(' ')}</p></div>`); sp = [...se.querySelectorAll('span')]; gsap.from(se, { opacity: 0, duration: .12 }); }
gsap.ticker.add((time, d) => {
  if (!act || R.paused) return; const A = act, f = F[A.id], v = A.v; let t = v.currentTime; if (A.fake) { t = A.t += Math.min(d, 100) / 1000; if (t >= f.dur && !A.lp) { act = null; sub(null); return A.end(); } }
  if (A.lp) { if (live() && phase(A.id) < 0) loop(A.id, { fade: .25 }); return; } // кукла крутится сама по себе, музыка меню играет своим кругом
  if (!subs || v.ended) return; const l = f.subs.find(q => t >= q[0] && t < q[1] + .12) || null; sub(l); if (l) for (let i = 0; i < sp.length; i++) sp[i].classList.toggle('on', t >= l[3][i] - .03);
});
export function hide() { ver++; root.classList.remove('on'); V.forEach(v => { v.pause(); v.classList.remove('on'); }); if (act && act.lp) unloop(act.id, .3); act = null; film.id = ''; sub(null); }
export const hold = p => { if (!act || act.fake) return; const v = act.v; p ? v.pause() : v.ended || v.play().catch(() => { }); };
// вспышка рентгена между состояниями одной куклы
export function zap() { sfx('zap'); gsap.fromTo(col, { filter: 'invert(1) hue-rotate(150deg) saturate(.4) brightness(1.3)' }, { filter: 'invert(0) hue-rotate(0deg) saturate(1) brightness(1)', duration: .2, ease: 'steps(3)', clearProps: 'filter' }); }
// камера отъезжает вбок, чтобы кукле и тексту хватило места: доля ширины экрана
let px = 0; const edges = () => { const b = col.getBoundingClientRect(); root.classList.toggle('bx', b.width < R.w - 4 || !!px); root.classList.toggle('by', b.height < R.h - 4); };
export const pan = (x, d = .7) => { px = x; if (x) edges(); return gsap.to(col, { x: R.wide ? x * R.w : 0, duration: d, ease: 'power2.inOut', onComplete: edges }); };
onSize(() => { gsap.killTweensOf(col, 'x'); gsap.set(col, { x: R.wide ? px * R.w : 0 }); edges(); });
// пролог: 504 кадра одного пролёта на холсте, листаются прокруткой. Сначала чётные пачки, остальные догружаются по дороге
const pc = $('#fly'), pg = pc.getContext('2d', { alpha: false }), N = 504, PK = 16; let P = [], at = -1, lo = 0;
window.FLY = (k, a) => a.forEach((b, i) => { const m = P[k + i * PK] = new Image(); m.src = 'data:image/webp;base64,' + b; });
const flyPack = k => pack(`film/fly/${k}.js`);
export async function loadFly(cb) { let n = 0; await Promise.all([[0, 4], [8, 12], [2, 6], [10, 14]].map(async q => { for (const k of q) { await flyPack(k); cb(++n / 8); } })); if (P[0]) await P[0].decode().catch(() => { }); (async () => { for (let k = 1; k < PK; k += 2) await flyPack(k); })(); }
const has = i => P[i] && P[i].naturalWidth;
export function fly(p) { // между соседними кадрами плавный переход, поэтому и медленная прокрутка идёт без ступенек
  const x = clamp(p) * (N - 1); let i = Math.floor(x), k = Math.round((x - i) * 8) / 8; if (k === 1) { i++; k = 0; } if (!has(i)) { i = has(i - 1) ? i - 1 : i + 1; k = 0; } if (k && !has(i + 1)) k = 0; if (i + k === at || !has(i)) return; const m = P[i], s = i + k >= lo ? 1 : -1; at = lo = i + k; for (let n = 1; n < 12; n++) { const q = P[i + s * n]; q && q.decode && q.decode().catch(() => { }); }
  if (pc.width !== m.naturalWidth) { pc.width = m.naturalWidth; pc.height = m.naturalHeight; } pg.globalAlpha = 1; pg.drawImage(m, 0, 0); if (k) { pg.globalAlpha = k; pg.drawImage(P[i + 1], 0, 0); }
}
export const flyAt = () => Math.max(0, at) / (N - 1);
export const flyOn = on => { pc.hidden = !on; root.classList.toggle('on', on); at = -1; if (!on) P = []; };
