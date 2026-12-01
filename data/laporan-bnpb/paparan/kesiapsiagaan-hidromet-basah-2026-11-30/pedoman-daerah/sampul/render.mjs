// Render sampul-<v>.html menjadi sampul-<v>.png (2480x3508) dan sampul-<v>.pdf (A4 tanpa margin).
// Pakai: node render.mjs a b      (bawaan: a b)
// Pilih varian akhir: node render.mjs --pilih b   -> salin ke sampul.png dan sampul.pdf
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = path.resolve(DI, '../../../../generator') + '/';
const SK = path.join(os.homedir(), '.claude/skills/ppt-konsultan/bnpb/assets') + '/';
const LOGO = { bnpb: SK + 'proyek-hidromet-basah-301126/gambar/logo/bnpb.png', kris: SK + 'logo-bersama/kris-logo.png' };
const arg = process.argv.slice(2);

if (arg[0] === '--pilih') {
  for (const e of ['png', 'pdf']) fs.copyFileSync(path.join(DI, `sampul-${arg[1]}.${e}`), path.join(DI, `sampul.${e}`));
  console.log('terpilih', arg[1]);
  process.exit(0);
}

const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const uri = (p, t) => `data:${t};base64,` + fs.readFileSync(p).toString('base64');
const b = await luncur();
for (const v of (arg.length ? arg : ['a', 'b'])) {
  let html = fs.readFileSync(path.join(DI, `sampul-${v}.html`), 'utf8')
    .split('{FR}').join(uri(SK + 'fonts/Roboto-Regular.ttf', 'font/ttf'))
    .split('{FM}').join(uri(SK + 'fonts/Roboto-Medium.ttf', 'font/ttf'))
    .split('{FB}').join(uri(SK + 'fonts/Roboto-Bold.ttf', 'font/ttf'));
  html = html.replace(/\{IMG:([a-z0-9.-]+)\}/g, (_, n) => uri(path.join(DI, 'foto', n), 'image/jpeg'));
  html = html.replace(/\{LOGO:([a-z]+)\}/g, (_, n) => uri(LOGO[n], 'image/png'));
  const kerja = path.join(DI, `_siap-${v}.html`);
  fs.writeFileSync(kerja, html);
  const p = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2480 / 794 });
  await p.goto(pathToFileURL(kerja).href, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(DI, `sampul-${v}.png`), clip: { x: 0, y: 0, width: 794, height: 1123 } });
  await p.pdf({ path: path.join(DI, `sampul-${v}.pdf`), width: '210mm', height: '297mm', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
  await p.close();
  fs.unlinkSync(kerja);
  console.log('selesai', v);
}
await b.close();
