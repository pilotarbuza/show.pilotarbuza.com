// Площадка игры: чертёж фиксированного размера (на компьютере и телефоне свой), который вписывается в экран
import { $, R, gsap, onSize, clamp } from './core.js'; import { im } from './art.js';
export const box = $('#game');
export function stage({ desk, mob, bg, cls = '' }) {
  const root = document.createElement('div'); root.className = 'g ' + cls; root.innerHTML = '<div class="bg"></div><div class="st"></div>'; box.replaceChildren(root); const st = $('.st', root), S = { root, st, k: 1, x: 0, y: 0, W: 1, H: 1, lay: null };
  const off = onSize(() => { const w = R.wide, D = w ? desk : mob; S.W = D[0]; S.H = D[1]; const top = D[2] || 0, k = S.k = Math.min(R.w / S.W, (R.h - top * R.h) / S.H); S.x = (R.w - S.W * k) / 2; S.y = top * R.h + (R.h * (1 - top) - S.H * k) / 2; st.style.cssText = `width:${S.W}px;height:${S.H}px;transform:translate(${S.x}px,${S.y}px) scale(${k})`; if (S.wide !== w) { S.wide = w; if (bg) $('.bg', root).innerHTML = im(bg[w ? 0 : 1]); S.lay && S.lay(w); } S.fit && S.fit(); });
  S.pt = e => [(e.clientX - S.x) / S.k, (e.clientY - S.y) / S.k]; S.leave = () => { off(); root.remove(); };
  return S;
}
export const enter = () => gsap.fromTo('#game', { opacity: 0 }, { opacity: 1, duration: .5, ease: 'none' });
export const bump = (e, r = 6) => gsap.fromTo(e, { rotation: r }, { rotation: 0, duration: .7, ease: 'elastic.out(1.6,.3)' });
