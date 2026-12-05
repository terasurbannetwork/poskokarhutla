// Render tiap .fig[id] di gambar.html (atau berkas argumen pertama, mis. ringkas.html) (dibuat bangun_deck.py) menjadi ../foto/<id>.png, skala 3.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = path.resolve(DI, '../../../../generator/');
const { luncur } = await import(pathToFileURL(path.join(GEN, 'pw.mjs')).href);
const OUT = path.resolve(DI, '../foto');
fs.mkdirSync(OUT, { recursive: true });
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1700, height: 1300 }, deviceScaleFactor: 3 });
await p.goto(pathToFileURL(path.join(DI, process.argv[2] || 'gambar.html')).href, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
const figs = await p.$$('.fig[id]');
for (const f of figs) {
  const id = await f.getAttribute('id');
  await f.screenshot({ path: path.join(OUT, id + '.png') });
}
// laporan teks yang meluap dari kotaknya (untuk QA)
const luap = await p.evaluate(() => [...document.querySelectorAll('.fig [data-cek]')]
  .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1)
  .map(e => e.closest('.fig').id + ': ' + e.textContent.trim().slice(0, 60)));
await b.close();
console.log('gambar', figs.length, luap.length ? 'MELUAP:\n' + luap.join('\n') : 'tanpa luapan');
