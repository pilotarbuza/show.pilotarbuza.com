// игры: правила, подсказка, отсчёт, счётчики, пауза. node ing.mjs W H имя
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/')('playwright');
const [,, W, H, o] = process.argv, b = await chromium.launch({ executablePath: '/opt/google/chrome/chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
for (const g of [1, 2, 3, 4]) { const p = await b.newPage({ viewport: { width: +W, height: +H } }), s = n => p.screenshot({ path: `/tmp/shots/${o}_g${g}_${n}.jpg`, type: 'jpeg', quality: 86 }); p.on('pageerror', e => console.log('ERR', g, e.stack.slice(0, 400)));
  await p.goto(`http://localhost:8123/?game=${g}`); await p.waitForSelector('.gd .btn', { timeout: 40000 }); await p.waitForTimeout(g === 3 ? 4200 : 1200); await s('rule'); 
  if (g === 2 || g === 4) { await p.click('.gd .btn'); await p.waitForSelector('.tipb', { timeout: 9000 }); await p.waitForTimeout(500); await s('tip'); }
  await p.close(); const q = await b.newPage({ viewport: { width: +W, height: +H } }); q.on('pageerror', e => console.log('ERR', g, e.stack.slice(0, 400))); await q.goto(`http://localhost:8123/?game=${g}&quick`); const S = n => q.screenshot({ path: `/tmp/shots/${o}_g${g}_${n}.jpg`, type: 'jpeg', quality: 86 });
  if (g !== 1) { await q.waitForSelector('.cd', { timeout: 40000 }); await q.waitForTimeout(330); await S('cd'); } await q.waitForFunction(g => window.__q && __q[g].on, ['', 'cake', 'table', 'jet', 'beach'][g], { timeout: 40000 }); await q.waitForTimeout(3500); await S('play'); if (g === 2) { await q.click('#pause'); await q.waitForTimeout(1500); await S('pause'); } await q.close(); }
await b.close();
