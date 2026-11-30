// Halaman mendatar Lampiran 9 (tabel bantuan per provinsi) bergaya kepala dan kaki mesin buku BNPB.
// node mendatar.mjs <nomor_halaman_pertama>   -> keluaran/_mendatar.pdf (2 halaman A4 lanskap)
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = 'D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/generator/';
const HOME = process.env.USERPROFILE.replace(/\\/g, '/');
const SK = HOME + '/.claude/skills/ppt-konsultan/bnpb/assets/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const uri = (p, t) => `data:${t};base64,` + fs.readFileSync(p).toString('base64');
const BNPB = uri(SK + 'proyek-bnpb/logo/sumber-bnpb.png', 'image/png');
const KRIS = uri(GEN + 'sampul/media/kris-logo.png', 'image/png');
const F = n => uri(SK + `fonts/Roboto-${n}.ttf`, 'font/ttf');
const mulai = Number(process.argv[2] || 1);
const JUDUL = 'Pedoman Lengkap Menghadapi Bencana Hidrometeorologi Basah';
const HAL = [
  ['g-lprov1.png', 'Gambar L9.1. Bantuan logistik dan peralatan per provinsi, wilayah barat (Aceh sampai Nusa Tenggara Timur)',
   'Sumber: BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026; Paparan Kepala BNPB, Rakor 30 November 2026, halaman 20.'],
  ['g-lprov2.png', 'Gambar L9.2. Bantuan logistik dan peralatan per provinsi, wilayah timur dan total (Kalimantan sampai Papua)',
   'Sumber: BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026; Paparan Kepala BNPB, Rakor 30 November 2026, halaman 21.'],
];
const hal = (g, cap, src, no) => `<section>
 <header><div><b>${JUDUL}</b><br>Badan Nasional Penanggulangan Bencana</div><div class="lg"><img src="${KRIS}" style="height:7mm"><img src="${BNPB}" style="height:10mm"></div></header>
 <main><div class="cap">${cap}</div><img class="gb" src="${uri(path.join(DI, 'gbr', g), 'image/png')}"><div class="src">${src}</div></main>
 <footer><div>Graha BNPB, Jl. Pramuka Kav. 38, Jakarta Timur 13120. Call Center 117, www.bnpb.go.id</div><b>${no}</b></footer>
</section>`;
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:R;src:url(${F('Regular')});font-weight:400}@font-face{font-family:R;src:url(${F('Bold')});font-weight:700}
@page{size:297mm 210mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:R,Arial;color:#1A1A1A}
section{width:297mm;height:210mm;padding:10mm 17mm 8mm;display:flex;flex-direction:column;page-break-after:always}
header{display:flex;justify-content:space-between;align-items:center;font-size:7.5pt;color:#2E3440;border-bottom:.6pt solid #BFC5CC;padding-bottom:3mm}
header b{color:#051C2C}.lg{display:flex;gap:8px;align-items:center}
main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:3mm;padding:4mm 0}
.cap{font-size:9.5pt;font-weight:700;color:#051C2C}
.gb{width:100%;max-height:150mm;object-fit:contain}
.src{font-size:8pt;font-style:italic;color:#6B7280}
footer{display:flex;justify-content:space-between;font-size:7pt;color:#6B7280;border-top:.6pt solid #BFC5CC;padding-top:2mm}
footer b{color:#051C2C}
</style></head><body>${HAL.map((h, i) => hal(...h, mulai + i)).join('')}</body></html>`;
const kerja = path.join(DI, 'keluaran', '_mendatar.html');
fs.writeFileSync(kerja, html);
const b = await luncur();
const p = await b.newPage();
await p.goto(pathToFileURL(kerja).href, { waitUntil: 'load' });
await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: path.join(DI, 'keluaran', '_mendatar.pdf'), width: '297mm', height: '210mm', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
await b.close();
fs.unlinkSync(kerja);
console.log('mendatar ok', mulai);
