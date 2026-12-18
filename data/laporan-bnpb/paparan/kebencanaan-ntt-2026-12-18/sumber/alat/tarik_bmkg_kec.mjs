// Tarik Peringatan Dini Curah Hujan Bulanan BMKG per kecamatan ke ../data/nt/bmkg_pdch_kec.txt (provinsi|W/S/A|kab|kec,kec)
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = 'D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/generator/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1400, height: 1000 } });
await p.goto('https://www.bmkg.go.id/peringatan-dini/curah-hujan/bulanan', { waitUntil: 'domcontentloaded', timeout: 90000 });
await p.waitForSelector('table tbody tr', { timeout: 60000 });
const hasil = await p.evaluate(() => {
  const out = [];
  for (const tr of document.querySelectorAll('table tbody tr')) {
    const td = [...tr.querySelectorAll('td')];
    if (td.length < 5) continue;
    const prov = td[1].innerText.trim();
    ['W', 'S', 'A'].forEach((lv, i) => {
      const t = td[2 + i].innerText.trim();
      if (!t || t === '-') return;
      const ls = t.split('\n').map(s => s.trim()).filter(Boolean);
      for (let k = 0; k < ls.length; k += 2) out.push([prov, lv, ls[k].replace('Kabupaten ', ''), (ls[k + 1] || '').replace(/, /g, ',')].join('|'));
    });
  }
  const judul = (document.body.innerText.match(/Peringatan Dini Curah Hujan Bulanan [A-Za-z]+ \d{4}/) || [''])[0];
  return { judul, out };
});
await b.close();
const kepala = `# BMKG, ${hasil.judul}, per kecamatan; diambil ${new Date().toISOString()}\n# provinsi|tingkat W/S/A|kab/kota|kecamatan dipisah koma\n`;
fs.writeFileSync(path.join(DI, '..', 'data', 'bmkg_pdch_kec.txt'), kepala + hasil.out.join('\n'), 'utf8');
console.log(hasil.judul, hasil.out.length);
