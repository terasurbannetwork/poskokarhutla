// Render setiap .fig[id] di gambar.html menjadi ../foto/<id>.png (skala 3).
// Logo instansi: {LOGO:nama} diganti data URI dari logo/<nama>.png; bila berkas tidak ada, diganti kosong (lingkaran inisial tampil).
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = 'D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/generator/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const SK = path.resolve(DI, '../../../assets/') + '/';
const uri = (p, t = 'font/ttf') => `data:${t};base64,` + fs.readFileSync(p).toString('base64');
let html = fs.readFileSync(path.join(DI, 'gambar.html'), 'utf8')
  .split('{IKON}').join(fs.readFileSync(path.join(DI, '_ikon.html'), 'utf8'))
  .split('{FR}').join(uri(SK + 'fonts/Roboto-Regular.ttf'))
  .split('{FM}').join(uri(SK + 'fonts/Roboto-Medium.ttf'))
  .split('{FB}').join(uri(SK + 'fonts/Roboto-Bold.ttf'));
html = html.replace(/\{FRAG:([a-z_]+)\}/g, (_, n) => fs.readFileSync(path.join(DI, 'frag', n + '.html'), 'utf8'));
html = html.replace(/\{IMG:([a-z0-9.-]+)\}/g, (_, n) => uri(path.join(DI, '..', 'foto', n), n.endsWith('.png') ? 'image/png' : 'image/jpeg'));
html = html.replace(/\{LOGO:([a-z0-9-]+)\}/g, (_, n) => {
  const f = path.join(DI, 'logo', n + '.png');
  return fs.existsSync(f) ? uri(f, 'image/png') : '';
});
const kerja = path.join(DI, '_siap.html');
fs.writeFileSync(kerja, html);
const OUT = path.resolve(DI, '../foto');
const b = await luncur();
const p = await b.newPage({ viewport: { width: 2000, height: 1200 }, deviceScaleFactor: 3 });
await p.goto(pathToFileURL(kerja).href, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
await p.evaluate(() => document.querySelectorAll('img.logo').forEach(i => { if (!i.getAttribute('src')) i.closest('.lg').classList.add('tanpa'); }));
const figs = await p.$$('.fig[id]');
for (const f of figs) {
  const id = await f.getAttribute('id');
  await f.screenshot({ path: path.join(OUT, id + '.png') });
}
await b.close();
fs.unlinkSync(kerja);
console.log('gambar', figs.length);
