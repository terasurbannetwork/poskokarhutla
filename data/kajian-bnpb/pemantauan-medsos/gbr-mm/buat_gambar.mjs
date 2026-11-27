// Gambar kajian pemantauan kabar versi Mac mini (26 Nov 2026): HTML -> PNG 3x lewat Chromium.
//   node buat_gambar.mjs            -> semua gambar ke folder ini
//   node buat_gambar.mjs arsitektur -> hanya yang disebut
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = path.resolve(DI, '../../../laporan-bnpb/generator') + '/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const FONT = process.env.USERPROFILE.replace(/\\/g, '/') + '/.claude/skills/ppt-konsultan/bnpb/assets/fonts/';

const CSS = `
@font-face{font-family:Roboto;src:url(file:///${FONT}Roboto-Regular.ttf);font-weight:400}
@font-face{font-family:Roboto;src:url(file:///${FONT}Roboto-Medium.ttf);font-weight:500}
@font-face{font-family:Roboto;src:url(file:///${FONT}Roboto-Bold.ttf);font-weight:700}
:root{--navy:#051C2C;--oranye:#D9600B;--biru:#2F86D1;--emas:#A07A32;--slate:#5B7A99;--hijau:#2E7D32;--merah:#C8102E;
--t2:#2E3440;--t3:#6B7280;--garis:#BFC5CC;--tint:#F1F3F6;--biru-m:#DCEBF8;--oranye-m:#FBE6D6;--emas-m:#F6EDDF;--hijau-m:#E3F1E4}
*{box-sizing:border-box}body{margin:0;background:#fff;font-family:Roboto;color:var(--t2)}
#w{display:inline-block;padding:20px;background:#fff}
.kol{display:flex;gap:26px;align-items:stretch}
.k{display:flex;flex-direction:column;gap:12px;width:250px}
.kep{background:var(--navy);color:#fff;font-weight:700;font-size:17px;text-align:center;padding:10px;border-radius:22px}
.kot{border:2px solid var(--navy);border-radius:8px;padding:10px 12px;font-size:14.5px;text-align:center;line-height:1.35;background:#fff}
.kot b{font-weight:700;display:block}
.biru{background:var(--biru-m);border-color:var(--biru)}.oranye{background:var(--oranye-m);border-color:var(--oranye)}
.emas{background:var(--emas-m);border-color:var(--emas)}.abu{background:var(--tint)}.hijau{background:var(--hijau-m);border-color:var(--hijau)}
.putus{border-style:dashed}
.pan{text-align:center;color:var(--navy);font-size:20px;line-height:1;margin:-4px 0}
.kaki{margin-top:14px;color:var(--t3);font-size:13px;text-align:center}
.panah-k{display:flex;align-items:center;font-size:28px;color:var(--navy);margin:0 -14px}
.isi{flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px}
`;

const G = {};

// Arsitektur: kotak diletakkan mutlak, panah digambar SVG supaya alurnya jelas.
const KB = (x, y, w, h, isi, kelas = '') => `<div class="kot ${kelas}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;display:flex;flex-direction:column;justify-content:center">${isi}</div>`;
const KP = (x, w, t) => `<div class="kep" style="position:absolute;left:${x}px;top:0;width:${w}px">${t}</div>`;
const garis = (d, putus = false, warna = '#051C2C') => `<path d="${d}" fill="none" stroke="${warna}" stroke-width="2.4" ${putus ? 'stroke-dasharray="7 5"' : ''} marker-end="url(#ujung)"/>`;
const bus = d => `<path d="${d}" fill="none" stroke="#051C2C" stroke-width="2.4"/>`;
const ARS = (() => {
  const A = 20, B = 380, C = 700, D = 1020, E = 1400, W = 260;
  const src = ['Portal berita (RSS resmi)', 'Google News RSS', 'GDELT', 'Instagram (tagar dan Reels)', 'Threads (kata kunci)', 'Halaman Facebook media lokal dan info daerah (menyusul setelah izin Meta)', 'TikTok (halaman tagar publik)'];
  const kls = ['biru', 'biru', 'biru', 'oranye', 'oranye', 'oranye putus', 'oranye'];
  let html = KP(A, W, '1. Sumber') + KP(B, 240, '2. Tarik') + KP(C, 240, '3. Simpan') + KP(D, W, '4. Olah') + KP(E, W, '5. Periksa dan pakai');
  let svg = '';
  const ys = [];
  src.forEach((t, k) => { const y = 70 + k * 80, h = k === 5 ? 68 : 58; ys.push(y + h / 2); html += KB(A, y, W, h, t, kls[k]); svg += bus(`M${A + W},${y + h / 2} H${A + W + 40}`); });
  svg += bus(`M${A + W + 40},${ys[0]} V${ys[ys.length - 1]}`);
  const yb = 330;
  svg += garis(`M${A + W + 40},${yb} H${B - 4}`);
  html += KB(B, yb - 75, 240, 150, '<b>Penarik di Mac mini</b>satu penarik per sumber, tiap 15 menit (TikTok 30 menit)', 'abu');
  svg += garis(`M${B + 240},${yb} H${C - 4}`);
  html += KB(C, yb - 75, 240, 150, '<b>Basis data di Mac mini</b>kabar mentah dan bersih, dihapus sesudah 30 hari', 'emas');
  svg += garis(`M${C + 120},${yb + 75} V${yb + 141}`, true, '#2F86D1');
  html += KB(C, yb + 145, 240, 100, '<b>Salinan di R2 privat</b>kabar bersih tiap jam, tanpa nama akun, 30 hari', 'biru putus');
  const olah = [['Buang duplikat', ''], ['Saring kata bencana, tentukan kabupaten', ''], ['Golongkan dengan model bahasa murah (cadangan: model lokal)', 'oranye'], ['Kelompokkan jadi sinyal per kabupaten dalam 3 jam', ''], ['Cocokkan dengan Buku Besar Kejadian', '']];
  const yo = [];
  olah.forEach(([t, k], n) => { const y = 70 + n * 120; yo.push(y); html += KB(D, y, W, 80, t, k); if (n) svg += garis(`M${D + W / 2},${y - 40} V${y - 4}`); });
  svg += garis(`M${C + 240},${yb} H${C + 280} V${yo[0] + 40} H${D - 4}`);
  const yalam = 640;
  html += KB(A, yalam, W, 88, '<b>Data alam</b>gempa BMKG, hotspot satelit, hujan lebat (sudah ada di sistem)', 'emas');
  svg += garis(`M${A + W},${yalam + 44} H${D - 40} V${yo[3] + 40} H${D - 4}`, true, '#A07A32');
  html += `<div style="position:absolute;left:${A + W + 60}px;top:${yalam + 48}px;font-size:13px;color:#A07A32">menguatkan atau melemahkan sinyal</div>`;
  const e = [[70, 'Dashboard piket Pusdalops: semua sinyal', 'oranye', 80], [190, 'Notifikasi WhatsApp: hanya kandidat kejadian baru', 'abu', 80], [330, 'Piket memutuskan: benar, salah, atau ganda', '', 80], [450, 'Konfirmasi ke BPBD atau sumber resmi', '', 70], [560, 'Dicatat di Buku Besar Kejadian', 'hijau', 70]];
  e.forEach(([y, t, k, h]) => { html += KB(E, y, W, h, t, k); });
  const yc = yo[4] + 40;
  svg += bus(`M${D + W},${yc} H${E - 40} V110`) + garis(`M${E - 40},110 H${E - 4}`) + garis(`M${E - 40},230 H${E - 4}`);
  svg += `<circle cx="${E - 40}" cy="230" r="4" fill="#051C2C"/>`;
  svg += bus(`M${E + W},110 H${E + W + 30} V370`) + bus(`M${E + W},230 H${E + W + 30}`) + garis(`M${E + W + 30},370 H${E + W + 4}`);
  svg += garis(`M${E + W / 2},410 V446`) + garis(`M${E + W / 2},520 V556`);
  const Wt = E + W + 50, Ht = 750;
  return `<div style="position:relative;width:${Wt}px;height:${Ht}px">
<svg width="${Wt}" height="${Ht}" style="position:absolute;left:0;top:0"><defs><marker id="ujung" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>${svg}</svg>${html}</div>
<div class="kaki">Biru: berita tanpa biaya dan salinan di Cloudflare. Oranye: media sosial lewat jalur resmi tanpa biaya, dan model bahasa berbayar. Emas: disimpan atau data alam. Garis putus-putus: menyusul atau data pembanding. Cadangan bila Mac mini mati ada di gambar lapis cadangan.</div>`;
})();
G.arsitektur = ARS;

const LANE = (judul, warna, isi) => `<div style="width:190px;display:flex;flex-direction:column;background:#F7F8FA;border:1px solid #E1E5EA">
 <div style="background:${warna};color:#fff;font-weight:700;font-size:15px;text-align:center;padding:12px 6px">${judul}</div>
 <div style="display:grid;grid-template-rows:repeat(11,96px);padding:8px">${isi}</div></div>`;
const L = (baris, teks, kelas = '') => `<div class="kot ${kelas}" style="grid-row:${baris};align-self:center;font-size:15.5px;padding:7px 8px">${teks}</div>`;

G.proses = `<div style="display:flex">
${LANE('Penjadwal dan penarik (Mac mini)', 'var(--slate)',
  L(1, '1. launchd memicu siklus tiap 15 menit') + L(2, '2. Tarik tiap sumber sejak tarik terakhir; sumber gagal dicatat dan dilewati') + L(3, '3. Tulis tanda hidup dan status sumber'))}
${LANE('Penyimpanan Mac mini', 'var(--emas)',
  L(3, '4. Kabar mentah ke basis data berkas; hapus sesudah 30 hari', 'emas') + L(6, '7. Kabar bersih dengan golongan, tanpa nama akun', 'emas'))}
${LANE('Pengolah Python', 'var(--navy)',
  L(4, '5. Satu bentuk kabar; buang duplikat; saring kata; tentukan wilayah') + L(7, '8. Kelompokkan per jenis bencana, kabupaten, 3 jam; hitung kekuatan dengan data alam') + L(8, '9. Pencocok kejadian: kabar pendukung atau kandidat baru') + L(9, '10. Ringkasan baku dari angka sinyal; model hanya untuk kandidat baru'))}
${LANE('Model bahasa', 'var(--oranye)',
  L(5, '6. Model murah lewat OpenRouter, 20 kabar per permintaan, keluaran JSON; gagal: model kedua, lalu model lokal', 'oranye'))}
${LANE('Cloudflare dan layar piket', 'var(--biru)',
  L(10, '11. Sinyal ke R2; dashboard piket; notifikasi WA kandidat baru') + L(11, '12. Keputusan piket (benar, salah, ganda) ke D1 untuk uji balik'))}
</div>
<div class="kaki">Satu siklus berjalan tiap 15 menit. Nomor menunjukkan urutan langkah.</div>`;

G.cadangan = `<div style="display:flex;gap:40px;align-items:flex-start">
 <div class="k" style="width:330px"><div class="kep">Golongan kabar</div>
  <div class="kot oranye"><b>1. Model utama</b>pemenang uji balik, lewat OpenRouter</div>
  <div class="pan">&#9660; <span style="font-size:13px;color:var(--t3)">galat, lambat, atau saldo habis</span></div>
  <div class="kot oranye"><b>2. Model kedua</b>dari pembuat lain, lewat OpenRouter</div>
  <div class="pan">&#9660; <span style="font-size:13px;color:var(--t3)">ikut gagal</span></div>
  <div class="kot abu"><b>3. Model lokal di Mac mini</b>sekitar 8 miliar parameter, tanpa biaya</div>
  <div class="pan">&#9660; <span style="font-size:13px;color:var(--t3)">Mac mini sibuk</span></div>
  <div class="kot abu"><b>4. Penyaring kata saja</b>ditandai "belum digolongkan model", digolongkan ulang nanti</div>
 </div>
 <div class="k" style="width:330px"><div class="kep">Penarik dan pemantau</div>
  <div class="kot abu"><b>Mac mini</b>semua sumber tiap 15 menit</div>
  <div class="pan">&#9660; <span style="font-size:13px;color:var(--t3)">mati atau internet putus</span></div>
  <div class="kot abu putus"><b>GitHub Actions</b>berita tiap jam, gratis</div>
  <div class="kot abu" style="margin-top:22px"><b>Mac mini rusak atau hilang</b>arsip kabar bersih tetap ada di R2 privat; sinyal dan keputusan piket sudah di D1</div>
  <div class="kot emas" style="margin-top:22px"><b>Tanda hidup</b>Mac mini menulis ke R2 tiap putaran</div>
  <div class="pan">&#9660; <span style="font-size:13px;color:var(--t3)">lebih tua dari 30 menit</span></div>
  <div class="kot hijau"><b>Peringatan</b>surel otomatis GitHub ke pemilik repositori dan pita merah di dashboard</div>
 </div>
</div>
<div class="kaki">Kabar tidak pernah dibuang karena satu bagian gagal.</div>`;

const TAB = (judul, kelas, kolom, lebar = 300) => `<div style="width:${lebar}px;border:2px solid ${kelas === 'putus' ? 'var(--slate)' : 'var(--navy)'};border-radius:10px;overflow:hidden;${kelas === 'putus' ? 'border-style:dashed;' : ''}background:#fff">
 <div style="background:${kelas === 'oranye' ? 'var(--oranye)' : kelas === 'slate' ? 'var(--slate)' : kelas === 'putus' ? '#fff' : 'var(--navy)'};color:${kelas === 'putus' ? 'var(--slate)' : '#fff'};font-weight:700;font-size:17px;padding:9px 14px">${judul}</div>
 <div style="padding:8px 14px;font-size:14.5px;line-height:1.75">${kolom.map(c => c.startsWith('*') ? `<div style="color:var(--oranye)">${c.slice(1)}</div>` : `<div>${c}</div>`).join('')}</div></div>`;

G['model-data'] = `<div style="display:flex;gap:30px;align-items:flex-start">
 <div style="background:var(--emas-m);border:2px solid var(--emas);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:14px">
  <div style="font-weight:700;color:var(--emas);font-size:16px">Mac mini (basis data berkas, tidak keluar kantor)</div>
  ${TAB('kabar', 'navy', ['*id', 'sumber', 'waktu', 'teks', 'tautan', 'media', 'jenis_sumber', 'akun_sidik', 'jenis_bencana', 'laporan_langsung', 'kab', 'model', '*sinyal_id'], 270)}
  ${TAB('status_sumber', 'slate', ['sumber', 'waktu', 'berhasil', 'jumlah', 'galat'], 270)}
 </div>
 <div style="background:var(--biru-m);border:2px solid var(--biru);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:14px">
  <div style="font-weight:700;color:var(--biru);font-size:16px">Cloudflare paket gratis</div>
  <div style="display:flex;gap:14px">
   <div style="display:flex;flex-direction:column;gap:14px">
    ${TAB('pmk_sinyal (D1)', 'oranye', ['*id', 'jenis_bencana', 'kab', 'waktu_awal', 'waktu_akhir', 'n_sumber', 'skor', 'status', '*kejadian_id'], 270)}
    ${TAB('R2 pmk/sinyal/&lt;id&gt;.json', 'putus', ['ringkasan', 'kabar: teks pendek dan tautan, tanpa nama akun', 'data alam di sekitar'], 270)}
    ${TAB('R2 pmk/kabar/&lt;tanggal&gt;/&lt;jam&gt;.json', 'putus', ['salinan kabar bersih per jam', 'tanpa nama akun', 'dihapus sesudah 30 hari'], 270)}
   </div>
   <div style="display:flex;flex-direction:column;gap:14px">
    ${TAB('pmk_keputusan (D1)', 'navy', ['*id', '*sinyal_id', 'keputusan', 'catatan', 'staf', 'waktu'], 270)}
    ${TAB('pmk_notif (D1)', 'navy', ['*id', '*sinyal_id', 'jenis', 'waktu', '*wa_antre_id'], 270)}
    ${TAB('pmk_sumber (D1)', 'slate', ['sumber', 'waktu_terakhir', 'berhasil', 'jumlah_24_jam'], 270)}
   </div>
  </div>
 </div>
</div>
<div class="kaki">Oranye: kunci dan kunci rujukan. Kabar per butir tidak masuk D1: kabar mentah hanya di Mac mini, kabar bersih di Mac mini dan salinan per jamnya di R2 privat.</div>`;

G['sketsa-dashboard'] = `<div style="width:1080px;border:1px solid var(--garis);background:#F7F8FA">
 <div style="background:var(--navy);color:#fff;display:flex;justify-content:space-between;padding:14px 22px"><b style="font-size:22px">Pemantauan Kabar Kebencanaan</b><span style="font-size:14px">Pembaruan terakhir 14.35 WIB, penarik hidup</span></div>
 <div style="padding:16px 22px;display:flex;flex-direction:column;gap:14px">
  <div style="display:flex;gap:10px">${['Semua bencana', 'Banjir', 'Gempa', 'Longsor', 'Karhutla', 'Cuaca ekstrem', 'Semua status', 'Hari ini'].map((t, i) => `<div style="flex:1;text-align:center;padding:9px;border-radius:20px;font-size:14px;${i === 0 || i === 6 ? 'background:var(--navy);color:#fff' : 'background:#fff;border:1px solid var(--garis)'}">${t}</div>`).join('')}</div>
  <div style="display:flex;gap:12px">${[['12', 'sinyal hari ini', 'var(--navy)'], ['3', 'kandidat kejadian baru menunggu', 'var(--oranye)'], ['5', 'sinyal sudah dikonfirmasi', 'var(--biru)'], ['6 dari 6', 'sumber berhasil ditarik', 'var(--hijau)']].map(([a, b, w]) => `<div style="flex:1;background:#fff;border:1px solid var(--garis);border-radius:8px;padding:12px 16px"><div style="font-size:28px;font-weight:700;color:${w}">${a}</div><div style="font-size:13.5px;color:var(--t3)">${b}</div></div>`).join('')}</div>
  <div style="display:flex;gap:14px">
   <div style="flex:1.4;background:#fff;border:1px solid var(--garis);border-radius:8px;padding:12px 16px"><b style="font-size:15px">Peta sinyal per kabupaten</b>
    <div style="height:230px;margin-top:10px;background:var(--tint);border-radius:6px;position:relative;color:#B0B7C0;display:flex;align-items:center;justify-content:center">peta Indonesia
     ${[[18, 20, 'oranye'], [32, 40, 'slate'], [55, 62, 'oranye'], [62, 66, 'biru'], [72, 55, 'hijau'], [44, 80, 'biru'], [80, 30, 'slate']].map(([x, y, w]) => `<span style="position:absolute;left:${x}%;top:${y}%;width:16px;height:16px;border-radius:50%;background:var(--${w});border:2px solid #fff"></span>`).join('')}</div>
    <div style="font-size:12.5px;margin-top:8px;display:flex;gap:14px">${[['oranye', 'Kandidat kejadian baru'], ['slate', 'Pantau'], ['biru', 'Pendukung kejadian tercatat'], ['hijau', 'Terkonfirmasi']].map(([w, t]) => `<span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--${w})"></span> ${t}</span>`).join('')}</div></div>
   <div style="flex:1;background:#fff;border:1px solid var(--garis);border-radius:8px;padding:12px 16px;display:flex;flex-direction:column;gap:8px"><b style="font-size:15px">Antrean periksa</b>
    ${[['KEJADIAN BARU', 'oranye', 'Banjir, Kab. Bekasi', '4 sumber, 2 video lokasi, hujan lebat BMKG', '14.20'], ['KEJADIAN BARU', 'oranye', 'Longsor, Kab. Garut', '3 sumber, 1 portal daerah', '13.55'], ['PENDUKUNG', 'biru', 'Gempa, Kab. Nias Selatan', '6 kabar baru untuk kejadian tercatat', '13.10'], ['PANTAU', 'slate', 'Karhutla, Kab. Pulang Pisau', '1 sumber, hotspot satelit', '12.40']].map(([p, w, j, d, t], i) => `<div style="border:${i === 0 ? '2px solid var(--oranye);background:var(--oranye-m)' : '1px solid var(--garis)'};border-radius:6px;padding:7px 10px"><div style="display:flex;gap:8px;align-items:center;font-size:13.5px"><span style="background:var(--${w});color:#fff;font-size:10.5px;font-weight:700;padding:2px 7px;border-radius:9px">${p}</span><b>${j}</b><span style="margin-left:auto;color:var(--t3)">${t}</span></div><div style="font-size:12.5px;color:var(--t3);margin-top:3px">${d}</div></div>`).join('')}</div>
  </div>
  <div style="background:#fff;border:2px solid var(--oranye);border-radius:8px;padding:12px 16px;display:flex;gap:20px">
   <div style="flex:1"><b style="font-size:15px">Rincian sinyal: banjir, Kab. Bekasi</b><div style="font-size:13px;color:var(--t3);margin:6px 0">Ringkasan otomatis</div>${[90, 75, 82].map(w => `<div style="height:8px;width:${w}%;background:#E4E7EB;border-radius:4px;margin:6px 0"></div>`).join('')}</div>
   <div style="flex:1"><div style="font-size:13px;color:var(--t3);margin:26px 0 6px">Kabar asli (4) dengan tautan</div>${[80, 70, 76, 60].map(w => `<div style="height:8px;width:${w}%;background:#E4E7EB;border-radius:4px;margin:6px 0"></div>`).join('')}</div>
   <div style="flex:0.8"><div style="font-size:13px;color:var(--t3);margin:26px 0 6px">Data alam di sekitar</div>${[80, 60].map(w => `<div style="height:8px;width:${w}%;background:#E4E7EB;border-radius:4px;margin:6px 0"></div>`).join('')}</div>
   <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;align-self:center">${[['Benar', 'hijau'], ['Salah', 'merah'], ['Ganda', 'slate'], ['Hubungi BPBD', 'navy']].map(([t, w]) => `<div style="background:var(--${w});color:#fff;font-weight:700;font-size:14px;padding:9px 14px;border-radius:6px;text-align:center">${t}</div>`).join('')}</div>
  </div>
 </div></div>`;

const BAR = (label, mulai, lama, warna, catatan = '') => `<div style="display:flex;align-items:center;height:46px;border-bottom:1px solid #E6E9ED">
 <div style="width:330px;font-size:14px;padding-right:10px">${label}</div>
 <div style="position:relative;flex:1;height:100%">
  <div style="position:absolute;left:${mulai / 28 * 100}%;width:${lama / 28 * 100}%;top:10px;height:26px;background:var(--${warna});border-radius:5px;color:#fff;font-size:12px;display:flex;align-items:center;padding:0 8px;white-space:nowrap">${catatan}</div></div></div>`;
G.tahapan = `<div style="width:1100px">
 <div style="display:flex;margin-left:330px;font-weight:700;font-size:14px;color:#fff">${['Minggu 1', 'Minggu 2', 'Minggu 3', 'Minggu 4'].map(m => `<div style="flex:1;background:var(--navy);text-align:center;padding:8px;border-left:2px solid #fff">${m}</div>`).join('')}</div>
 ${BAR('Keputusan pimpinan, akun Instagram Business, ajukan izin Meta (Instagram, Threads, halaman Facebook), hari 1 sampai 2', 0, 2, 'navy', '')}
 ${BAR('Penarik berita dan TikTok di Mac mini untuk semua jenis bencana', 1, 7, 'biru', 'pipeline yang ada')}
 ${BAR('Uji balik lima model pada arsip berita, pilih model utama dan kedua', 3, 8, 'oranye', 'Rp178 ribu sekali')}
 ${BAR('Sinyal kejadian, dashboard piket, notifikasi WhatsApp', 7, 7, 'navy', 'Mulai jalan akhir minggu 2')}
 ${BAR('Lapis cadangan, tanda hidup, cadangan GitHub Actions', 9, 5, 'slate', '')}
 ${BAR('Instagram, Threads, halaman Facebook masuk begitu izin Meta turun', 10, 18, 'emas', 'bergantung pada Meta')}
 ${BAR('Berjalan berdampingan dengan piket; penilaian dan keputusan lanjut', 14, 14, 'hijau', 'keputusan akhir minggu 4')}
</div>
<div class="kaki">Lama izin Meta di luar kendali BNPB; izin diajukan pada hari pertama.</div>`;

const pilih = process.argv.slice(2);
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 3 });
for (const [nama, isi] of Object.entries(G)) {
  if (pilih.length && !pilih.includes(nama)) continue;
  await p.setContent(`<!doctype html><meta charset="utf-8"><style>${CSS}</style><body><div id="w">${isi}</div></body>`);
  await p.evaluate(() => document.fonts.ready);
  await (await p.$('#w')).screenshot({ path: path.join(DI, nama + '.png') });
  console.log('gambar', nama);
}
await b.close();
