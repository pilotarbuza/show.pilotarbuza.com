// «Не моргни, Япония»: 40 секунд на одной улочке, сутки летят таймлапсом, веки слипаются всё быстрее, нажатие приоткрывает их
import { $, $$, R, gsap, wait, onTick, onSize, clamp, mix, rnd } from './core.js'; import { box } from './stage.js'; import { street, loadStreet } from './street.js'; import { el, guide } from './ui.js'; import { sfx, buzz, go } from './audio.js'; import { CONFIG } from './config.js';
const C = CONFIG.jet, clock = h => { h = (h % 24 + 24) % 24; const m = Math.floor(h * 6) * 10; return `${String(m / 60 | 0).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
// значки из крупных точек: фотоаппарат и зевающий рот
const dots = (r, c) => `<svg viewBox="0 0 ${r[0].length} ${r.length}" shape-rendering="crispEdges">${r.map((s, y) => [...s].map((q, x) => c[q] ? `<path d="M${x} ${y}h1v1h-1z" fill="${c[q]}"/>` : '').join('')).join('')}</svg>`;
const CAM = dots(['...kkkk.....', '.kkkwwkkkkk.', 'kkkkkkkkkrkk', 'kggkkbbkkggk', 'kgkkbwbbkkgk', 'kgkkbbbbkkgk', 'kggkkbbkkggk', 'kkkkkkkkkkkk'], { k: '#150508', w: '#fff', r: '#e02526', g: '#8a7f74', b: '#2f8fe8' }), ZZZ = dots(['..kkkkkkkk..', '.kkwwwwwwkk.', 'kkkkkkkkkkkk', 'kkkkkkkkkkkk', 'kkkkrrrrkkkk', 'kkkrrrrrrkkk', '.kkkrrrrkkk.', '..kkkkkkkk..'], { k: '#150508', w: '#fff', r: '#ff5c7a' });
export const jet = {
  lost: 0, soft: 1,
  build() { return loadStreet(); },
  open() {
    this.close(); const g = this.g = document.createElement('div'); g.className = 'g jet px'; g.innerHTML = `<div class="view"><canvas></canvas><div class="fl"></div></div><div class="ev"></div><div class="low"><div class="ph"></div><div class="ey"><div></div></div><div class="tap"></div></div>`; box.replaceChildren(g);
    this.cv = $('canvas', g); this.S ||= street(); this.h = C.hours[0]; this.o = 1; this.t = 0; this.ph = 0; this.on = false; this.z = 0; this.add = 0; this.al = 0; this.lt = 9; this.ev = null; this.nx = C.first; this.pk = 0;
    this.of1 = onSize(() => { const v = $('.view', g).getBoundingClientRect(); this.S.size(this.cv, v.width / v.height); this.S.draw(this.z, 0, this.h, this.o); }); this.of2 = onTick(dt => this.tick(dt)); g.addEventListener('pointerdown', () => this.tap());
  },
  close() { this.of1 && (this.of1(), this.of2()); this.of1 = null; this.on = false; this.g && this.g.remove(); this.ui && this.ui.remove(); this.ui = null; },
  tap() { if (!this.on || R.paused) return; this.n++; const e = this.ev; if (e && e.k === 'f' && e.t >= C.warn) { if (e.t - (e.p ?? -1) > .2) { e.p = e.t; this.add -= C.fine; sfx('zap'); buzz(60); gsap.fromTo($('.view', this.g), { x: 14 }, { x: 0, duration: .35, ease: 'elastic.out(2,.25)' }); } return; } this.add += C.tap * Math.min(1, this.lt / C.min); this.lt = 0; sfx('cup'); buzz(8); gsap.fromTo($('.ey', this.g), { scale: 1.06 }, { scale: 1, duration: .15 }); },
  tick(dt) {
    this.z += dt;
    if (this.on) { this.t += dt; const tot = C.phase * 4, ph = Math.min(3, this.t / C.phase | 0); this.h = mix(this.h0, C.hours[1], Math.min(1, this.t / tot)); this.lt += dt; this.event(dt, tot); this.o = clamp(this.o - dt / (C.phases[ph] * this.soft) + this.add); this.add = 0; const f = Math.floor(this.t / tot * 12); if (f !== this.lf) { this.lf = f; $$('.bar i', this.ui).forEach((e, i) => e.classList.toggle('on', i < f)); } const n = Math.max(0, Math.ceil(tot - this.t)); if (n !== this.ln) { this.ln = n; $('.sec', this.ui).textContent = n; }
      if (this.o < .3 && (this.al -= dt) < 0) { this.al = .5; sfx('alarm'); buzz(30); } this.g.classList.toggle('bad', this.o < .3); if (this.o <= 0) this.end(); else if (this.t >= tot) this.end(); }
    else this.h += dt * .12;
    this.S.draw(this.z, dt, this.h, clamp(this.o)); if (this.o !== this.lo) { this.lo = this.o; $('.ey div', this.g).style.scale = `1 ${this.o}`; } const k = clock(this.h); if (k !== this.lc) $('.ph', this.g).textContent = this.lc = k;
  },
  // зевок роняет веки сам, на вспышке жать нельзя: сначала предупреждение, потом удар
  event(dt, tot) {
    const e = this.ev, b = $('.ev', this.g);
    if (!e) { if (this.t >= this.nx && this.t < tot - 2) { let k = Math.random() < C.flash ? 'f' : 'y'; if (k === this.pv && ++this.pk > 1) { k = k === 'f' ? 'y' : 'f'; this.pk = 0; } else if (k !== this.pv) this.pk = 0; this.pv = k; this.ev = { k, t: 0 }; b.className = 'ev on ' + k; b.innerHTML = k === 'f' ? `${CAM}<b>Вспышка! Замри</b>` : `${ZZZ}<b>Зевок! Жми</b>`; sfx(k === 'f' ? 'beep' : 'servo'); } return; }
    e.t += dt; if (e.k === 'f') { if (!e.go && e.t >= C.warn) { e.go = true; sfx('shing'); gsap.fromTo($('.fl', this.g), { opacity: .92 }, { opacity: 0, duration: C.dur, ease: 'power1.in' }); } if (e.t >= C.warn + C.dur) this.calm(b); }
    else { if (e.t >= C.warn) { if (!e.go) { e.go = true; sfx('creak'); } this.add -= Math.min(dt, .35) / .35 * C.yawn; } if (e.t >= C.warn + .35) this.calm(b); } },
  calm(b) { this.ev = null; this.nx = this.t + rnd(...C.gap) - C.warn; b.className = 'ev'; },
  end() { if (!this.on) return; this.on = false; $('.ev', this.g).className = 'ev'; this.g.classList.remove('bad'); this.done(clamp(this.t / (C.phase * 4))); },
  async play(first) {
    this.soft = 1 + CONFIG.ease.jet * clamp(this.lost - 2, 0, CONFIG.ease.max); this.open(); this.o = 0; gsap.to(this, { o: 1, duration: 1.1, ease: 'back.out(1.4)' }); this.ui = el(`<div class="hud px"><div class="bar">${'<i></i>'.repeat(12)}</div><div class="pill sec">40</div></div>`); this.lf = this.ln = -1; this.n = 0;
    if (first) { await wait(1.2); const m = 'Рейс ночной, сон отменён. Жми куда угодно, иначе глаза закроются. '; await guide([{ t: `${m}<b>Продержись все 40 секунд.</b>`, type: 1 }, { t: 'Зевок роняет веки: жми чаще. На вспышке туриста <b>замри</b>: нажмёшь, и зажмуришься.', type: 1 }]); }
    for (const n of [3, 2, 1]) { const c = el(`<div class="cd"><div class="h px">${n}</div></div>`); sfx('tick'); await wait(.7); c.remove(); await wait(.1); } sfx('honk'); go(); this.h0 = this.h; this.on = true;
    const p = await new Promise(r => this.done = r); if (p < 1) { sfx('down'); gsap.to(this, { o: 0, duration: .2 }); } await wait(1); const s = Math.floor(p * 40); this.lost = p >= 1 ? 0 : this.lost + 1;
    return { win: p >= 1, stars: p >= 1 ? 3 : 0, score: `${s} с`, need: 'нужно 40 с', px: 1, t: p >= 1 ? 'Глаза на месте' : p >= .5 ? 'Почти дошли' : 'Сладких снов', p: p >= 1 ? 'Два рассвета, два заката, одна улица. Всё увидено, ничего не проспано.' : p >= .5 ? 'Половина Японии посмотрена. Вторая приснилась.' : 'Самая дорогая ночь в отеле: ты проспал страну.' };
  },
};
