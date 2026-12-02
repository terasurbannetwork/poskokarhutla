/* segel.js: fungsi murni segel dokumen (paket data/kajian-bnpb/segel-dokumen/, SG-03, ALGORITMA bagian 1 dan 3). Fungsi murni di atas; rute di bawah. SQL ada di src/hak.js bagian Segel. */
import {json, gagal, sha, ipHash, bacaBody} from "./worker.js";
import {modOK} from "./posko.js";
import {halamanAdmin} from "./statistik.js";
import {halamanSegel} from "./admin_halaman.js";
import {stafPeran} from "./staf.js";
import {laju} from "./bnpb.js";
import {adaTabelSegel, segelCari, segelDaftar, segelCabut, segelUntuk, segelIsiLk, segelIsiLkb, segelIsiLj, segelIsiBerkala, pbDokById, pelakuPbBaca, stmtSegel, batchTulis, poBekuKunci} from "./hak.js";
import {kunciBeku} from "./pb_dokumen.js";

export const ABJAD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";   // Crockford base32: tanpa I, L, O, U
const POLA = /^[0-9A-HJKMNP-TV-Z]{10}$/;

/* 10 huruf acak (50 bit). 256 habis dibagi 32, jadi byte & 31 tidak berat sebelah. */
export const buatKode = (acak = b => crypto.getRandomValues(b)) => Array.from(acak(new Uint8Array(10)), b => ABJAD[b & 31]).join("");

/* masukan pengguna: huruf besar, buang spasi dan tanda hubung, O jadi 0, I dan L jadi 1. null bila hasilnya bukan kode sah. */
export const normalKode = s => {
  const k = String(s ?? "").toUpperCase().replace(/[\s-]/g, "").replace(/O/g, "0").replace(/[IL]/g, "1");
  return POLA.test(k) ? k : null;
};

/* tampilan di lembar cetak dan halaman: ABCDE-FGHJK */
export const tampilKode = k => `${k.slice(0, 5)}-${k.slice(5)}`;

/* rujukan dasar = rujukan tanpa bagian #<ralat> atau #<versi> */
export const dasarRujukan = r => String(r).split("#")[0];

/* urutan ALGORITMA 3: Dicabut menang atas Tidak cocok, lalu versi lebih baru, lalu Berlaku */
export const STATUS = {dicabut: "Dicabut", tidak_cocok: "Tidak cocok", lebih_baru: "Ada versi lebih baru", berlaku: "Berlaku"};
export const statusSegel = ({dicabut, cocok, terbaru}) =>
  dicabut != null ? "dicabut" : !cocok ? "tidak_cocok" : terbaru ? "lebih_baru" : "berlaku";

/* ---------- SG-05 sampai SG-07: segel ikut batch pembeku (ALUR A1, KEPUTUSAN D3, D13) ----------
   st = pernyataan pembeku; s = sampul {jenis, rujukan, versi, sidik, judul, wilayah, periode, penerbit} (penerbit = nama lembaga, tidak pernah nama staf).
   Baris dummy dan tabel segel yang belum ada: batch berjalan tanpa segel. Segel selalu pernyataan TERAKHIR, jadi indeks hasil pembeku tidak bergeser.
   Bentrok kode (peluang sangat kecil) = batch gagal utuh; diulang dengan kode baru paling banyak 3 kali (Q9). Kembalian {r: hasil batch, kode | null}.
   o.batch = pengirim batch (bawaan batchTulis; lj memakai ljBatch berpelaku), o.stmt = pembuat pernyataan segel (bawaan stmtSegel; lj memakai stmtSegelLj). */
export async function batchBersegel(env, st, s, dummy = 0, {batch = x => batchTulis(env, x), stmt = stmtSegel} = {}) {
  if (dummy || !await adaTabelSegel(env)) return {r: await batch(st), kode: null};
  for (let i = 0; ; i++) {
    const kode = buatKode();
    try { return {r: await batch([...st, stmt(env, {...s, kode, dasar: dasarRujukan(s.rujukan)})]), kode}; }
    catch (e) { if (i < 2 && /segel\.kode/.test(String(e?.message))) continue; throw e; }
  }
}

/* Laporan Berkala (LB-07): sidik segel = sha256 dari sidik berkas angka beku dan isian staf; satu definisi untuk pembeku dan halaman verifikasi */
export const isiBerkala = (shaAngka, isian) => shaAngka + "\n" + isian;

/* kode segel satu dokumen untuk jawaban snapshot staf (QR slide akhir, KEPUTUSAN K5); null bila tabel belum ada atau dokumen tak bersegel */
export const segelDokumen = async (env, jenis, rujukan) => await adaTabelSegel(env) ? await segelUntuk(env, jenis, rujukan) : null;

/* ---------- SG-04: GET /api/verifikasi/<kode> (publik, DESAIN-TEKNIS 3, ALGORITMA 3-5, KEAMANAN-PRIVASI) ----------
   Batas laju dihitung sebelum kode dibaca, jadi kode salah format ikut terhitung. Kode tidak ada, salah format, dan tabel belum ada dijawab 404 yang sama (D12).
   Sidik dihitung ulang tiap pembukaan, tanpa cache (D15). Jawaban hanya data sampul: tanpa isi, rujukan, dasar, alasan cabut, atau sidik isi penuh. */

const MENIT = 60e3, BATAS = [[10 * MENIT, 60]];   // Q9 bawaan sementara
const PUBLIK = {"x-robots-tag": "noindex, nofollow", "referrer-policy": "no-referrer"};
const tidakAda = () => json({galat: "Kode tidak ditemukan."}, 404, PUBLIK);

/* teks sumber beku sesuai ALGORITMA 2, atau null bila tidak ada. lk: <tanggal>#<ralat>; lkb: <bencana>/<tanggal>#<ralat>; pb: id pb_dokumen beku */
async function isiSumber(env, s) {
  const m = s.rujukan.match(/^(?:([a-z]+)\/)?(\d{4}-\d{2}-\d{2})#(\d+)$/);
  if (s.jenis === "lk") return m && !m[1] ? (await segelIsiLk(env, m[2], Number(m[3])))?.isi ?? null : null;
  if (s.jenis === "lkb") return m && m[1] ? (await segelIsiLkb(env, m[1], m[2], Number(m[3])))?.isi ?? null : null;
  if (s.jenis === "pb") {
    const po = s.rujukan.match(/^po:(rop|notulen|struktur):([0-9a-f]{16})#(\d+)$/);   // Pos Komando (PO-08): po_beku lewat UNIQUE (jenis, ref_id, versi); isi = teks R2 yang disidik
    if (po) { const r = await poBekuKunci(env, po[1], po[2], Number(po[3])), o = r ? await env.MEDIA?.get(r.kunci_r2) : null; return o ? o.text() : null; }
    const d = await pbDokById(env, pelakuPbBaca, s.rujukan);
    const o = d?.status === "beku" ? await env.MEDIA?.get(kunciBeku(d, "json")) : null;
    return o ? o.text() : null;
  }
  if (s.jenis === "lj") {   // SG-13: <berkas>#<versi>, sidik = sha256 isi lj_beku (isiBeku, src/lapor_lanjut_spek.js)
    const j = s.rujukan.match(/^([^#]{16})#(\d+)$/);
    return j ? (await segelIsiLj(env, j[1], Number(j[2])))?.isi ?? null : null;
  }
  if (s.jenis === "berkala") {   // LB-07: <periode>/<kode>#<versi>; isi = sidik objek beku R2 (dihitung ulang) + isian staf versi itu (isiBerkala)
    const b = s.rujukan.match(/^(harian|mingguan|bulanan|tahunan)\/([0-9W-]{4,10})#(\d+)$/), r = b && await segelIsiBerkala(env, b[1], b[2], Number(b[3]));
    const o = r && await env.MEDIA?.get(r.angka_kunci);
    return o ? isiBerkala(await sha(await o.text()), r.isian) : null;
  }
  return null;
}

async function periksa(env, req, url, kini) {
  if (!env.IP_SALT) return gagal(503, "server belum dikonfigurasi (IP_SALT)", PUBLIK);
  const g = await laju(env, await ipHash(env, req), "segel.cari", BATAS, kini);
  if (g) return json({galat: "Terlalu banyak pemeriksaan, coba lagi beberapa menit lagi."}, 429, {...PUBLIK, "retry-after": g.headers.get("retry-after")});
  let mentah = "";
  try { mentah = decodeURIComponent(url.pathname.split("/")[3] ?? ""); } catch { /* % rusak = kode salah format */ }
  const kode = normalKode(mentah);
  if (!kode || !await adaTabelSegel(env)) return tidakAda();
  const s = await segelCari(env, kode);
  if (!s) return tidakAda();
  const isi = await isiSumber(env, s), cocok = isi != null && await sha(isi) === s.sidik;
  if (!cocok) console.warn(JSON.stringify({segel: "tidak_cocok", kode, jenis: s.jenis}));   // tercatat di log Worker (T8); tanpa isi
  const status = statusSegel({dicabut: s.dicabut, cocok, terbaru: s.terbaru});
  return json({kode, jenis: s.jenis, status, label: STATUS[status], judul: s.judul, wilayah: s.wilayah, periode: s.periode, versi: s.versi, penerbit: s.penerbit, terbit: s.terbit,
    sidik12: s.sidik.slice(0, 12), sidik_berkas: s.sidik_berkas, ...(s.dicabut != null ? {dicabut: s.dicabut} : {}), ...(s.terbaru ? {terbaru: s.terbaru} : {})}, 200, PUBLIK);
}

/* galat D1 atau R2 tetap dijawab generik dan bertanda noindex (D15); pesan asli hanya ke log */
async function verifikasi(env, req, url, kini) {
  try { return await periksa(env, req, url, kini); } catch (e) { console.error("verifikasi", e); return gagal(500, "galat server", PUBLIK); }
}

/* ---------- SG-10: daftar dan cabut untuk staf (KEPUTUSAN K4 = Q5: moderator dan staf pimpinan mencabut; pusdalops ikut membaca) ----------
   Daftar tidak menghitung ulang sidik (100 baca D1 per buka); pemeriksaan penuh tetap lewat /api/verifikasi/<kode> (ALGORITMA 5).
   ponytail: bila staf butuh status Tidak cocok di daftar, tambah tombol Periksa per baris, bukan hitung ulang massal. */
const PERAN_BACA = ["pimpinan", "pusdalops"], PERAN_CABUT = ["pimpinan"];
const pelaku = async (env, req, peran) => { const m = await modOK(env, req); return m ? "admin:" + m : stafPeran(env, req, peran); };

async function daftar(env, req, url) {
  if (!await pelaku(env, req, PERAN_BACA)) return gagal(403, "hanya moderator, staf pimpinan, atau pusdalops");
  const status = url.searchParams.get("status") ?? "";
  if (!["", "berlaku", "dicabut"].includes(status)) return gagal(400, "status: berlaku atau dicabut");
  if (!await adaTabelSegel(env)) return json({tersedia: false, segel: []});
  return json({tersedia: true, segel: await segelDaftar(env, status)});
}

async function cabut(env, req, url, kini) {
  const oleh = await pelaku(env, req, PERAN_CABUT); if (!oleh) return gagal(403, "hanya moderator atau staf pimpinan yang mencabut segel");
  const b = await bacaBody(req, 4096); if (b.galat) return gagal(b.status || 400, b.galat);
  const kode = normalKode(b.o?.kode), alasan = typeof b.o?.alasan === "string" ? b.o.alasan.trim().replace(/\s+/g, " ") : "";
  if (!kode) return gagal(400, "kode segel tidak sah");
  if (alasan.length < 5 || alasan.length > 500) return gagal(400, "alasan wajib 5 sampai 500 huruf");
  if (!await adaTabelSegel(env)) return gagal(503, "migrasi segel belum diterapkan");
  try { if (!await segelCabut(env, kode, alasan, oleh, kini)) return gagal(404, "segel tidak ditemukan"); }
  catch (e) { if (/UNIQUE|PRIMARY KEY/i.test(String(e?.message))) return gagal(409, "segel ini sudah dicabut"); throw e; }
  return json({ok: true, kode, dicabut: kini}, 201);
}

export const RUTE_SEGEL = {"GET /api/verifikasi/:kode": verifikasi, "GET /api/segel": daftar, "POST /api/segel/cabut": cabut,
  "GET /admin/segel": (env, req, url, kini) => halamanAdmin(env, req, kini, halamanSegel, PERAN_BACA)};
