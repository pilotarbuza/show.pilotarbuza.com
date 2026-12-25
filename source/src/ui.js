import { $, gsap, wait, R, rnd, letters } from './core.js'; import { sfx, unlock } from './audio.js';
export const el = (html, p = $('#ui')) => { const d = document.createElement('div'); d.innerHTML = html.trim(); const e = d.firstElementChild; p.append(e); return e; };
export const click = (b, cb) => b.addEventListener('click', e => { e.stopPropagation(); unlock(); sfx('tap'); cb(e); });
export function popIn(e, o = {}) { return gsap.from(e, { y: 26, opacity: 0, rotation: rnd(-3, 3), duration: .55, ease: 'power3.out', ...o }); }
export function title(e, o = {}) { return gsap.from(e.querySelectorAll('i'), { yPercent: 70, rotation: () => rnd(-10, 10), opacity: 0, duration: .6, stagger: .028, ease: 'power3.out', ...o }); }
// карточка с выбором: возвращает индекс кнопки
// who: чья рука держит маску над карточкой (joy, sad), x: вставка под текстом
export function card({ t, p, btns, stars, score, need, who, x = '', cls = '' }) {
  return new Promise(res => {
    const v = el(`<div class="veil in ${cls}"><div class="card" role="dialog">${who ? `<span class="held"><i class="${who}"></i></span>` : ''}<div class="fr"></div>${stars !== undefined ? `<div class="stars">${[0, 1, 2].map(i => `<i class="${i < stars ? 'on sr' + (i + 1) : 'sr0'}"></i>`).join('')}</div>` : ''}<div class="t">${t}</div>${score ? `<div class="sco"><b class="mk">${score}</b><i>${need}</i></div>` : '<i class="rule"></i>'}<p>${p}</p>${x}<div class="row">${btns.map((b, i) => `<button class="btn ${b[1] || ''}">${b[0]}</button>`).join('')}</div></div></div>`), c = v.firstElementChild, h = v.querySelector('.held i');
    gsap.from(v, { opacity: 0, duration: .25 }); gsap.from(c, { y: 60, opacity: 0, duration: .6, ease: 'power3.out' }); if (h) { gsap.from(h, { x: -R.w * .4, rotation: 16, duration: 1, delay: .25, ease: 'power3.out' }); gsap.to(h, { y: 7, rotation: -2.5, duration: 1.9, yoyo: true, repeat: -1, ease: 'sine.inOut', delay: 1.3 }); }
    if (stars) v.querySelectorAll('.stars .on').forEach((s, i) => { gsap.from(s, { scale: 0, rotation: -120, duration: .5, delay: .45 + i * .16, ease: 'back.out(2)' }); setTimeout(() => sfx('pop'), 500 + i * 160); });
    let done = 0; const bs = [...v.querySelectorAll('.btn')]; bs.forEach((b, i) => click(b, () => { if (done++) return; gsap.to(c, { y: -40, duration: .3, ease: 'power2.in' }); gsap.to(v, { opacity: 0, duration: .3, onComplete: () => { gsap.killTweensOf(h); v.remove(); res(i); } }); })); setTimeout(() => bs[0].focus({ preventScroll: true, focusVisible: false }), 700);
  });
}
export async function countdown() { for (const n of ['3', '2', '1', 'Го!']) { const c = el(`<div class="cd"><div class="h">${n}</div></div>`); sfx(n === 'Го!' ? 'honk' : 'tick'); gsap.from(c.firstChild, { scale: 1.9, opacity: 0, rotation: rnd(-12, 12), duration: .28, ease: 'power3.out' }); await wait(.65); gsap.to(c, { scale: .4, opacity: 0, duration: .13, onComplete: () => c.remove() }); await wait(.15); } }
export function pop(txt, x, y, color) { const e = el(`<div class="pop" style="left:${x}px;top:${y}px;${color ? 'color:' + color : ''}">${txt}</div>`); gsap.set(e, { xPercent: -50, yPercent: -50, x: 0, y: 0 }); gsap.fromTo(e, { scale: .3 }, { scale: 1, duration: .2, ease: 'back.out(3)' }); gsap.to(e, { y: -70, opacity: 0, duration: .5, delay: .35, onComplete: () => e.remove() }); }
let fl; export function flash(c = '#8C1D3C', a = .5) { fl ||= el('<div class="flash"></div>'); $('#ui').append(fl); fl.style.background = c; gsap.fromTo(fl, { opacity: a }, { opacity: 0, duration: .35 }); }
export { letters };
// обучение: пузыри по очереди, листает кнопка или нажатие в любое место
export async function guide(steps) {
  for (let i = 0; i < steps.length; i++) await new Promise(res => {
    const s = steps[i], v = el(`<div class="veil gd in ${s.at || ''}"><div class="foot"><div class="note"><div class="fr"></div><p>${s.t}</p></div><button class="btn">${s.b || 'Понятно'}</button></div></div>`), n = v.querySelector('.note p'); popIn(v.firstElementChild);
    if (s.type) { const T = document.createTreeWalker(n, NodeFilter.SHOW_TEXT), L = []; while (T.nextNode()) { const x = T.currentNode, f = document.createDocumentFragment(); for (const c of x.textContent) { const e = document.createElement('span'); e.textContent = c; e.style.opacity = 0; f.append(e); L.push(e); } setTimeout(() => x.replaceWith(f)); } setTimeout(() => gsap.to(L, { opacity: 1, duration: .001, stagger: .024 }), 60); } // печатается по 24 мс на букву
    let d = 0; const go = () => { if (d++) return; gsap.to(v, { opacity: 0, duration: .18, onComplete: () => { v.remove(); res(); } }); }; click(v.querySelector('.btn'), go); v.addEventListener('click', () => { sfx('tap'); go(); });
  });
}
