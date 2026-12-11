// node render.mjs [Revisi N] [berkas.html] [nama keluaran]. Render peta.html menjadi PNG (skala 2, 3840x2160) dan PDF satu halaman di ../Revisi N/.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = 'D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/generator/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const SK = path.join(os.homedir(), '.claude/skills/ppt-konsultan/bnpb/assets/fonts') + '/';
const uri = p => 'data:font/ttf;base64,' + fs.readFileSync(p).toString('base64');
const html = fs.readFileSync(path.join(DI, process.argv[3] || 'peta.html'), 'utf8')
  .split('{FR}').join(uri(SK + 'Roboto-Regular.ttf'))
  .split('{FM}').join(uri(SK + 'Roboto-Medium.ttf'))
  .split('{FB}').join(uri(SK + 'Roboto-Bold.ttf'));
const kerja = path.join(DI, '_siap.html');
fs.writeFileSync(kerja, html);
const rev = process.argv[2] || 'Revisi 1';
const OUT = path.resolve(DI, '..', rev);
fs.mkdirSync(OUT, { recursive: true });
const nama = process.argv[4] || 'Peta 70 Kab Kota Awas Curah Hujan BMKG Desember 2026';
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
await p.goto(pathToFileURL(kerja).href, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: path.join(OUT, nama + '.png') });
await p.pdf({ path: path.join(OUT, nama + '.pdf'), width: '1920px', height: '1080px', printBackground: true, pageRanges: '1' });
await b.close();
fs.unlinkSync(kerja);
console.log('selesai', OUT);
