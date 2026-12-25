// «Торт или качок?»: шесть силуэтов в окошке, ответы и порядок как в оригинале
import { $, R, gsap, wait } from './core.js'; import { stage } from './stage.js'; import { im, warmArt } from './art.js'; import { el, click, popIn, flash, guide } from './ui.js'; import { sfx, buzz, go } from './audio.js'; import { CONFIG } from './config.js';
// реплики b (до ответа) и c (после): что видно на скриншотах сайта, взято оттуда; l и cl: облачко слева
const K = 'К', T = 'Т', Q = [
  { a: K, l: 1, b: 'Как думаете, что это?', c: 'Да, я тоже слежу за формой. За формой для кексов', ok: ['В яблочко', 'Точнее, в вишенку. Глаз у тебя намётан, как крем.'], no: ['Мимо', 'Это был качок. Зато теперь ты знаешь, как выглядит сдобный бицепс.'], n: 'Дальше' },
  { a: T, l: 1, b: 'Хлеб я дрожащий или право налево?', c: 'Я не толстый. Я пятиярусный', ok: ['Чистая работа', 'Пять ярусов, ноль подходов. Тебя такой ерундой не проведёшь.'], no: ['Ой, нет', 'Это торт. Он тоже качался, но только на полке в холодильнике.'], n: 'Кто следующий?' },
  { a: T, l: 1, b: 'Просто торт, никаких подвохов', c: 'Руки у меня из карамели. Не жми', ok: ['Верно, пирог', 'Иногда клоуны говорят правду. По средам.'], no: ['А вот и пирог', 'Мы предупреждали. Никто никогда не верит клоунам.'], n: 'Ладно, дальше' },
  { a: K, b: 'Клубничный, двухъярусный', cl: 1, c: 'Эти шапочки нам мама подарила', ok: ['Ого', 'Клубника не прошла. Ребята расстроены, но держат форму.'], no: ['Купили на клубнику', 'Под каждой ягодой сидел качок. Шапки вязала бабушка.'], n: 'Продолжаем' },
  { a: K, b: '', c: 'Булки тут только две<small>(вы и я)</small>', ok: ['Есть!', 'Это не ломтик, а чемпионка по растяжке.'], no: ['Не ломтик', 'Кусать нельзя. Она успеет увернуться и сделать подсечку.'], n: 'И последний' },
  { a: T, b: 'Ну тут точно качок. Два качка', c: 'Мы не жирные, мы кремовые', ok: ['Финальный аккорд', 'Коты сахарные, лапы сахарные, интуиция железная.'], no: ['Попались', 'Это торт с котами. Коты довольны, тебя обвели вокруг хвоста.'], n: 'Посмотреть итог' }];
export const cake = {
  build() { return warmArt('k_bg', [1, 2, 3, 4, 5, 6].flatMap(i => ['k' + i, 'k' + i + 'd'])); },
  open() { this.close(); this.S = stage({ desk: [1680, 1000], mob: [375, 667], bg: ['k_bg', 'k_bg'], cls: 'cake' }); this.S.st.innerHTML = '<div class="win"><div class="bar"><i></i><i></i><i></i></div><div class="body"></div><div class="strip"></div></div>'; this.w = $('.win', this.S.st); this.b = $('.body', this.w); },
  close() { this.S && this.S.leave(); this.S = null; this.on = false; },
  async play(first) {
    this.open(); this.on = true; gsap.from(this.w, { y: 900, rotation: 4, duration: .8, ease: 'back.out(1.1)' }); if (first) { await wait(.6); await guide([{ t: `Шесть силуэтов. Угадай, где торт, а где качок. Чтобы пройти, нужно <b>${CONFIG.cake.pass}&nbsp;верных ответов из&nbsp;6</b>.` }]); } let good = 0; go();
    for (let i = 0; i < 6; i++) {
      const q = Q[i]; this.b.innerHTML = `<div class="cnt">${i + 1} из 6</div><div class="ttl">Торт<br class="m"> или качок?</div><div class="ob">${im(`k${i + 1}`, '', 'full')}${im(`k${i + 1}d`, '', 'dark')}</div><div class="bb q${i + 1}${q.l ? ' lf' : ''}"${q.b ? '' : ' hidden'}>${q.b}</div><div class="ans"><button class="bt pk">Качок</button><button class="bt">Торт</button></div>`;
      const o = $('.ob', this.b), bb = $('.bb', this.b), ans = $('.ans', this.b); gsap.from(o, { y: 420, scale: .7, duration: .6, ease: 'back.out(1.2)' }); gsap.from(bb, { scale: 0, duration: .4, delay: .6, ease: 'back.out(2)' }); gsap.from(ans.children, { y: 200, duration: .5, delay: .3, stagger: .08, ease: 'back.out(1.5)' }); setTimeout(() => sfx('thud'), 300);
      const a = await new Promise(r => { let d = 0;[K, T].forEach((v, j) => click(ans.children[j], () => d++ || r(v))); }); const ok = a === q.a; good += ok; gsap.to(ans.children, { y: 200, duration: .25, stagger: .04, ease: 'back.in(1.4)' }); gsap.to(bb, { scale: 0, duration: .2 }); sfx('drum');
      await gsap.to(o, { scale: .93, duration: .75, ease: 'power2.in' }); sfx('boom'); buzz(40); gsap.to($('.dark', o), { opacity: 0, duration: .4 }); this.w.classList.add('open'); gsap.to(o, { scale: .889, y: this.S.wide ? -20 : -8, duration: .6, ease: 'elastic.out(1.1,.5)' }); setTimeout(() => sfx(ok ? 'good' : 'bad'), 240);
      const [h, p] = ok ? q.ok : q.no; bb.hidden = false; bb.innerHTML = q.c; bb.classList.toggle('lf', !!q.cl); gsap.fromTo(bb, { scale: 0 }, { scale: 1, duration: .4, delay: .25, ease: 'back.out(2)' }); ans.className = 'ans res'; ans.innerHTML = `<div class="v ${ok ? 'ok' : 'no'}">${h}</div><p>${p}</p><button class="bt">${q.n}</button>`; gsap.from(ans.children, { y: 140, opacity: 0, duration: .45, stagger: .08, delay: .3, ease: 'back.out(1.5)' });
      await new Promise(r => click($('.bt', ans), r)); this.w.classList.remove('open'); sfx('whoosh'); await gsap.to([o, bb, ans], { y: 60, opacity: 0, duration: .22, stagger: .03 });
    }
    this.on = false; const win = good >= CONFIG.cake.pass; return { win, stars: good === 6 ? 3 : win ? 2 : 0, score: `${good} из 6`, need: `нужно ${CONFIG.cake.pass}`, t: win ? 'Кондитер-рентген' : 'Сладкая наивность', p: win ? 'Видишь крем сквозь бицепс и бицепс сквозь крем. С таким глазом ничего не спрячешь.' : 'Торты и качки сговорились и обвели тебя вокруг пальца. Присмотрись ещё раз.' };
  },
};
