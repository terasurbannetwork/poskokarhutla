// Render setiap .fig[id] di gambar.html menjadi ../gbr/<id>.png (skala 3).
// Pakai: node gambar.mjs            (semua figur)
//        node gambar.mjs dikw dmaic (hanya figur tertentu)
// Huruf Roboto disisipkan dari aset skill ppt-konsultan supaya hasil sama di Mac dan Windows.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(DI, '../../../..');
const { luncur } = await import(pathToFileURL(path.join(REPO, 'data/laporan-bnpb/generator/pw.mjs')).href);
const FONT = path.join(os.homedir(), '.claude/skills/ppt-konsultan/bnpb/assets/fonts');
const uri = p => 'data:font/ttf;base64,' + fs.readFileSync(path.join(FONT, p)).toString('base64');
const html = fs.readFileSync(path.join(DI, 'gambar.html'), 'utf8')
  .split('{FR}').join(uri('Roboto-Regular.ttf'))
  .split('{FM}').join(uri('Roboto-Medium.ttf'))
  .split('{FB}').join(uri('Roboto-Bold.ttf'));
const kerja = path.join(DI, '_siap.html');
fs.writeFileSync(kerja, html);
const OUT = path.resolve(DI, process.env.GBR_KELUAR || '../gbr');
fs.mkdirSync(OUT, { recursive: true });
const pilih = process.argv.slice(2);
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1100, height: 1400 }, deviceScaleFactor: 3 });
await p.goto(pathToFileURL(kerja).href, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
let n = 0;
for (const f of await p.$$('.fig[id]')) {
  const id = await f.getAttribute('id');
  if (pilih.length && !pilih.includes(id)) continue;
  // cek teks meluap: elemen yang scrollWidth > clientWidth atau scrollHeight > clientHeight
  const luap = await f.evaluate(el => [...el.querySelectorAll('*')].filter(e => {
    const s = getComputedStyle(e);
    if (s.overflow === 'visible' && s.overflowY === 'visible') return false;
    return e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2;
  }).map(e => (e.className || e.tagName) + ': ' + (e.textContent || '').trim().slice(0, 40)));
  if (luap.length) console.warn('LUAP', id, luap);
  await f.screenshot({ path: path.join(OUT, id + '.png') });
  n++;
}
await b.close();
fs.unlinkSync(kerja);
console.log('gambar', n, '->', OUT);
