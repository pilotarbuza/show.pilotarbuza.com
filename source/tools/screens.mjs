// снимки экранов оформления: node ui.mjs W H имя что...
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/')('playwright');
const [,, W, H, out, ...what] = process.argv, port = 8123, b = await chromium.launch({ executablePath: '/opt/google/chrome/chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
const mk = async (u, fn) => { const p = await b.newPage({ viewport: { width: +W, height: +H } }); p.on('pageerror', e => console.log('ERR', e.stack.slice(0, 500))); p.on('console', m => m.type() === 'error' && console.log('C', m.text().slice(0, 200))); await p.goto(`http://localhost:${port}/${u}`); await fn(p, n => p.screenshot({ path: `/tmp/shots/${out}_${n}.jpg`, type: 'jpeg', quality: 88 })); await p.close(); };
const J = {
  load: () => mk('', async (p, s) => { await p.waitForSelector('#load .base'); await p.waitForTimeout(700); await s('load0'); await p.waitForSelector('#load.ok .btn', { timeout: 60000 }); await p.waitForTimeout(3500); await s('load1'); }),
  act: () => mk('?act=' + (process.env.N || 1), async (p, s) => { await p.waitForSelector('.veil .btn'); await p.waitForTimeout(500); await p.click('.veil .btn'); await p.waitForSelector('.act .btn', { timeout: 60000 }); await p.waitForTimeout(3000); await s('act' + (process.env.N || 1)); }),
  fin: () => mk('?act=1', async (p, s) => { await p.waitForFunction(() => window.__q); await p.evaluate(() => { localStorage.setItem('show.quest.v2', 4); location.href = '/'; }); await p.waitForSelector('.card .btn', { timeout: 60000 }); await p.waitForTimeout(1500); await s('back'); await p.click('.card .btn'); await p.waitForSelector('.fin'); await p.waitForTimeout(2300); await s('fin0'); await p.waitForTimeout(5500); await s('fin1'); await p.evaluate(() => localStorage.clear()); }),
};
for (const w of what) await J[w](); await b.close();
