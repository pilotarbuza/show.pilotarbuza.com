import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/')('playwright');
const [,, W, H, o] = process.argv; const b = await chromium.launch({ executablePath: '/opt/google/chrome/chrome', args: ['--no-sandbox'] });
await Promise.all([1, 2, 3, 4].map(async g => { const p = await b.newPage({ viewport: { width: +W, height: +H } }); p.on('pageerror', e => console.log('ERR', g, e.stack.slice(0, 300))); await p.goto(`http://localhost:8123/?game=${g}&quick`); await p.waitForFunction(g => window.__q && __q[g].on, ['', 'cake', 'table', 'jet', 'beach'][g], { timeout: 20000 }); await p.waitForTimeout(4500); await p.screenshot({ path: `/tmp/shots/g_${o}_${g}.jpg`, type: 'jpeg', quality: 80 }); }));
await b.close();
