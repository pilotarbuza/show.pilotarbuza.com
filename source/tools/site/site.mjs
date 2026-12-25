// Сборка для show.pilotarbuza.com: node tools/site/site.mjs <папка игры с index.html и film> <куда> <файл с ключом>
// Файлы игры шифруются (AES-GCM), снаружи видна только дверь. Ключ живёт в ссылке после решётки и в репозиторий не попадает
import fs from 'fs'; import path from 'path'; import zlib from 'zlib'; import { randomBytes, createCipheriv, createHash } from 'crypto';
const [,, from, to, kf] = process.argv, here = path.dirname(new URL(import.meta.url).pathname), root = path.join(here, '../..');
if (!fs.existsSync(kf)) { let k; do k = randomBytes(16).toString('base64url'); while (/^(act|game|[-_])/.test(k) || /[-_]$/.test(k)); fs.writeFileSync(kf, k + '\n', { mode: 0o600 }); }
const k = fs.readFileSync(kf, 'utf8').trim(), raw = Buffer.from(k, 'base64url'); if (raw.length !== 16) throw Error('ключ');
const list = ['index.html']; (function walk(d) { for (const f of fs.readdirSync(path.join(from, d)).sort()) { const p = d + '/' + f; fs.statSync(path.join(from, p)).isDirectory() ? walk(p) : /\.(js|mp4)$/.test(f) && list.push(p); } })('film');
fs.rmSync(path.join(to, 'd'), { recursive: true, force: true }); fs.mkdirSync(path.join(to, 'd'), { recursive: true }); let sum = 0; const V = createHash('sha256');
for (const p of list) { const src = fs.readFileSync(path.join(from, p)), z = !p.endsWith('.mp4'), body = z ? zlib.gzipSync(src, { level: 9 }) : src, iv = randomBytes(12), c = createCipheriv('aes-128-gcm', raw, iv);
  const out = Buffer.concat([Buffer.from([+z]), iv, c.update(body), c.final(), c.getAuthTag()]); V.update(createHash('sha256').update(src).digest()); sum += out.length;
  fs.writeFileSync(path.join(to, 'd', createHash('sha256').update(raw).update(p).digest('hex').slice(0, 20)), out); }
const b64 = f => fs.readFileSync(path.join(root, f)).toString('base64'), F = 'node_modules/@fontsource/alice/files/alice-';
fs.writeFileSync(path.join(to, 'index.html'), fs.readFileSync(path.join(here, 'door.html'), 'utf8').replace('/*FONT*/', () => [['cyrillic', 'U+0400-045F'], ['latin', 'U+0000-00FF']].map(([s, u]) => `@font-face{font-family:Alice;src:url(data:font/woff2;base64,${b64(`${F}${s}-400-normal.woff2`)}) format('woff2');unicode-range:${u}}`).join('')).replace('/*LOGO*/', () => 'data:image/webp;base64,' + b64('src/site/logo.webp')).replace('/*V*/', V.digest('hex').slice(0, 10)));
for (const f of ['favicon.ico', 'poster.jpg', 'README.md']) fs.copyFileSync(path.join(here, f), path.join(to, f));
fs.writeFileSync(path.join(to, 'CNAME'), 'show.pilotarbuza.com\n'); fs.writeFileSync(path.join(to, '.nojekyll'), '');
console.log(list.length, 'файлов', (sum / 1e6).toFixed(1), 'МБ');
