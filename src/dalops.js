/* Pantau Dalops (/bnpb/dalops): layar staf Pusdalops/Koordalops untuk menindaklanjuti kab/kota terdampak karhutla, banjir, longsor, gempa, cuaca, kekeringan.
   Data kejadian dari logbook harian Pusdalops (isi internal, ada nama petugas) TIDAK boleh di public/ (repo publik):
   satu berkas JSON per jenis di R2 MEDIA kunci dalops/<jenis>.json, dibuat dan diunggah dari mesin pemilik lewat
   `python3 scripts/data/dalops_banjir.py --unggah`. Rute ini hanya meneruskan berkas itu setelah sesi staf lolos.
   Akun BPBD (KEPUTUSAN-CAKUPAN D5): rute /api/instansi/dalops/* di bawah, tersaring per wilayah dan per daftar izin kolom sebelum dikirim. */
import {json, gagal} from "./worker.js";
import {modAtauStaf} from "./staf.js";   // RU-109: akun gerbang AKUN_SITUS* bukan staf, tidak lolos (stafOK memakai adminOK)
import {halamanBnpbPublik} from "./bnpb.js";
import {bacaLaporan, dummyLaporan} from "./dalops_laporan.js";
import {RUTE_TINDAK, hakBpbd} from "./dalops_tindak.js";
import {PROV} from "./instansi.js";
import {dalamCakupanDalops, bakuKab} from "./lapor_meja_hak.js";
import {lajuIP} from "./bnpb.js";
import {tglSah, wib} from "./posko.js";
import {lpTitikDalops, pelakuLpStaf} from "./hak.js";

import {PERAN_DALOPS} from "./gerbang_halaman.js";   // nilai tinggal di modul daun gerbang (dipakai bolehHalaman tanpa mengimpor modul ini)
export {PERAN_DALOPS};
/* Pantau = Karhutla, Banjir, Longsor, Gempa, Cuaca, Kekeringan (pemilik 5 Nov 2026), Gelombang Pasang, Kebakaran Permukiman (11 Nov 2026); satu rute per jenis, kunci R2 dalops/<jenis>.json */
export const JENIS_DALOPS = ["banjir", "longsor", "karhutla", "gempa", "cuaca", "kekeringan",
  "gelombang",    // gelombang pasang, abrasi, rob (11 Nov 2026)
  "permukiman",   // kebakaran permukiman (11 Nov 2026)
  "gunungapi",    // gunung api dari logbook dan MAGMA (PB-46b)
  "udara"];       // kualitas udara dan asap (PB-38b)
/* "laporan" (rekap WA 07.00, src/dalops_laporan.js) juga berkas dalops/laporan.json, tetapi rutenya dilayani lewat bacaLaporan */

/* satu baca R2 per jenis, dipakai rute staf (data) dan rute BPBD (dataBpbd) */
export const bacaR2 = (env, jenis) => env.MEDIA.get(`dalops/${jenis}.json`);

async function data(env, req, jenis) {
  if (!(await modAtauStaf(env, req, PERAN_DALOPS))) return gagal(401, "masuk sebagai staf Pusdalops, Koordalops, atau Pimpinan");
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const o = await bacaR2(env, jenis);
  if (!o && jenis === "laporan") return new Response(JSON.stringify({versi: 1, diperbarui: null, hari: []}), {headers: {"content-type": "application/json; charset=utf-8", "cache-control": "private, no-store", vary: "cookie", "x-content-type-options": "nosniff"}});   // belum ada rekap masuk: kosong, bukan 404
  if (!o) return gagal(404, `data ${jenis} belum diunggah, jalankan scripts/data/dalops_banjir.py --unggah`);
  return new Response(o.body, {headers: {"content-type": "application/json; charset=utf-8", "cache-control": "private, no-store", vary: "cookie",
    "x-content-type-options": "nosniff", "x-diperbarui": o.uploaded.toISOString()}});
}

/* ---------- Dalops untuk BPBD (KEPUTUSAN-CAKUPAN D5, D6, D12; ALGORITMA 2; KEAMANAN-PRIVASI 2) ----------
   Pembuat tercatat (diperiksa CW-02, 27 Nov 2026): SEMBILAN jenis berkas (banjir, longsor, karhutla, gempa, cuaca, kekeringan, gelombang, permukiman,
   gunungapi) dibuat SATU pembuat, scripts/data/dalops_banjir.py (JENIS_BOLEH, --jenis, --unggah), lewat baris() + rakit() yang sama; jenis BARU
   menambah md, hilang, status_darurat. Jalur WA (main_wa, perbarui_wa) memakai kunci yang sama. Jadi satu daftar izin berlaku untuk sembilan jenis itu.
   "laporan" dibuat Worker (src/dalops_laporan.js catatRekap), daftar izinnya sendiri. "udara" tanpa pembuat di scripts/ (D12): 404.
   Kolom berkas yang TIDAK diteruskan: luar (label cek kabar luar dari scripts/data/dalops_kabar.py periksa(): judul dan tautan berita), kabar_dicek,
   dan kolom apa pun yang ditambahkan pipeline kelak (harus masuk daftar izin lewat tiket, KEAMANAN-PRIVASI 2). */
export const JENIS_BPBD = JENIS_DALOPS.filter(j => j !== "udara");
const ATAS = ["v", "versi", "dibuat", "diperbarui", "hari", "sumber"];
/* baris(): skalar; upaya_tgl dari rakit() */
const KOLOM_SKALAR = ["id", "prov", "prov_kode", "mulai", "pertama", "terakhir", "n_laporan", "kk", "jiwa", "mengungsi", "kk_u", "rumah_terendam", "n_kec", "n_desa",
  "tinggi_cm", "surut", "kondisi", "md", "hilang", "status_darurat", "upaya_tgl"];
/* larik teks: kab, kab_kode (baris()); kec dan tindakan (rakit(), Q8). Teks rakit() sudah lewat logbook_pusdalops.bersih (penyamar nama) di pembuatnya. */
const TINDAK = ["upaya", "terlibat", "kebutuhan", "kendala"], KOLOM_TEKS = ["kab", "kab_kode", "kec", ...TINDAK];
const DESA = ["nama", "kec", "kk", "jiwa", "tinggi_cm"];   // rincian_desa(): nama desa, bukan nama orang
const RIWAYAT = ["tgl", "kk", "jiwa", "kk_u", "jiwa_u", "n_kec", "n_desa", "tinggi_cm", "surut", "kondisi"];   // riwayat(): angka harian, lalu desa dan tindakan
const PUSAT = ["lat", "lon", "dasar", "kd"];   // beri_pusat(): titik pusat desa
const prim = v => v === null || typeof v === "string" || typeof v === "number" || typeof v === "boolean";
const ambil = (o, daftar) => { const r = {}; if (o && typeof o === "object") for (const k of daftar) if (Object.hasOwn(o, k) && prim(o[k])) r[k] = o[k]; return r; };
const larikTeks = v => Array.isArray(v) ? v.filter(x => typeof x === "string") : [];
const desaIzin = v => Array.isArray(v) ? v.map(d => ambil(d, DESA)) : [];
const tindakIzin = o => Object.fromEntries(TINDAK.filter(k => Array.isArray(o?.[k])).map(k => [k, larikTeks(o[k])]));
function barisIzin(b) {
  const r = ambil(b, KOLOM_SKALAR);
  for (const k of KOLOM_TEKS) if (Object.hasOwn(b, k)) r[k] = larikTeks(b[k]);
  if (Object.hasOwn(b, "desa")) r.desa = desaIzin(b.desa);
  if (Array.isArray(b.riwayat)) r.riwayat = b.riwayat.map(h => ({...ambil(h, RIWAYAT), ...(Array.isArray(h?.desa) ? {desa: desaIzin(h.desa)} : {}), ...tindakIzin(h)}));
  if (b.pusat && typeof b.pusat === "object") r.pusat = ambil(b.pusat, PUSAT);
  return r;
}

/* murni (ALGORITMA 2.2): berkas Dalops -> jawaban BPBD. Baris diterima bila salah satu kab_kode dalam cakupan; baris tanpa kab_kode tidak pernah;
   baris yang hanya lolos lewat "PP|(provinsi)" bertanda tingkat_provinsi (Q2). Kunci tingkat atas di luar ATAS dibuang. */
export function saringDalops(d, c, cakupan) {
  const kejadian = [];
  for (const b of Array.isArray(d?.kejadian) ? d.kejadian : []) {
    if (!b || typeof b !== "object") continue;
    let kena = false, prov = false;
    for (const k of larikTeks(b.kab_kode)) { const h = dalamCakupanDalops(c, k); if (h === true) { kena = true; break; } if (h === "provinsi") prov = true; }
    if (kena || prov) kejadian.push(kena ? barisIzin(b) : {...barisIzin(b), tingkat_provinsi: true});
  }
  return {...ambil(d, ATAS), kejadian, cakupan};
}

/* murni (ALGORITMA 2.3, Q4): rekap Laporan Masuk. Entri tanpa kode kab: provinsi (kode BPS dari hariDariRekap, atau nama lewat PROV src/instansi.js) sama dengan akun;
   untuk akun kab, nama tempat ("Kab. Solok", "Kota Solok") = kab akun. Bila tempat kosong, lokasi dipakai HANYA bila berawalan Kab./Kabupaten/Kota: lokasi rekap
   membuang awalan, jadi "Solok" polos bisa Kab. Solok atau Kota Solok, dan mesin tidak menebak (KEPUTUSAN-CAKUPAN: butir tanpa wilayah lengkap tidak ditebak);
   entri itu tidak dikirim ke akun kab mana pun, tetap sampai ke akun provinsi. Tempat "Prov. ..." = tingkat provinsi (Q2). Entri tanpa provinsi dikenal atau tanpa tempat dan lokasi tidak dikirim ke BPBD mana pun.
   Hari kosong tetap dikirim. KEAMANAN (D16, KEAMANAN-PRIVASI 2): kunci hari `laporan`, `menonjol`, `lewat` adalah hitungan NASIONAL rekap WA, tidak ikut ke BPBD. */
const HARI_LAP = ["tanggal", "diterima", "jam", "status", "alasan"], ENTRI_LAP = ["jenis", "prov", "lokasi", "tempat", "sifat", "status", "label"];
const BERAWALAN = /^(kab\.|kabupaten\s|kota\s)/i;
const bakuProv = t => String(t || "").toLowerCase().replace(/^(prov\.|provinsi)\s*/, "").replace(/\s+/g, " ").trim();
const kodeProv = p => { const s = String(p ?? "").trim(); return /^\d{2}$/.test(s) ? s : Object.keys(PROV).find(k => bakuProv(PROV[k][1]) === bakuProv(s)) || null; };
export function entriLaporanCocok(c, e) {
  if (!c || !e || typeof e !== "object" || kodeProv(e.prov) !== c.prov) return false;
  const tempat = String(e.tempat ?? "").trim(), nama = tempat || String(e.lokasi ?? "").trim();
  const tingkatProv = /^(prov\.?|provinsi)(\s|$)/i.test(tempat);
  if (!tingkatProv && !nama) return false;
  if (c.tingkat === "prov") return true;
  if (c.tingkat !== "kab") return false;
  if (tingkatProv) return "provinsi";
  const lokasi = String(e.lokasi ?? "").trim(), utuh = tempat || (BERAWALAN.test(lokasi) ? lokasi : "");   // lokasi tanpa awalan Kab/Kota: ambigu, tidak ditebak
  return !c.kab && !!c.kabNama && !!utuh && bakuKab(utuh) === c.kabNama;
}
export function saringLaporan(d, c, cakupan) {
  const hari = (Array.isArray(d?.hari) ? d.hari : []).filter(h => h && typeof h === "object").map(h => ({...ambil(h, HARI_LAP),
    kejadian: (Array.isArray(h.kejadian) ? h.kejadian : []).flatMap(e => { const x = entriLaporanCocok(c, e); return !x ? [] : [x === "provinsi" ? {...ambil(e, ENTRI_LAP), tingkat_provinsi: true} : ambil(e, ENTRI_LAP)]; })}));
  return {...ambil(d, ["v", "versi", "dibuat", "diperbarui"]), hari, cakupan};
}

/* Batas CPU (Workers Free 10 ms): JSON.parse berkas nasional per permintaan BPBD mahal. Hasil saringan (TANPA `cakupan` akun) disimpan di Cache API per
   (jenis, tingkat, prov, kab, nama kab, etag objek R2, versi saringan), TTL SIMPAN_DETIK, jadi berkas nasional di-parse paling banyak sekali per wilayah per versi
   berkas per pusat data. Kunci berhost sintetis .invalid: tidak pernah cocok dengan URL permintaan pengguna, jadi tidak pernah tersaji langsung; jawaban tetap dibangun
   per permintaan SESUDAH hakBpbd, dan isi kunci = wilayah, jadi satu wilayah tidak pernah menerima saringan wilayah lain. Berkas berganti = etag baru = kunci baru.
   Tanpa `caches` (uji, workers.dev) atau galat cache: jalan seperti biasa. Bila berkas tetap terlalu besar, pemecahan per provinsi di pipeline
   (DESAIN-TEKNIS A3) tetap keputusan pemilik, bukan di sini. */
const SIMPAN_DETIK = 300, V_SARING = 2;
const kunciSaring = (jenis, c, etag) => new Request(`https://dalops-bpbd.invalid/v${V_SARING}/${jenis}/${[c.tingkat, c.prov, c.kab ?? "", c.kabNama ?? "", etag].map(x => encodeURIComponent(String(x ?? ""))).join("/")}`);
const cacheDalops = () => { try { return globalThis.caches?.default ?? null; } catch { return null; } };
const jawabBpbd = (isi, w) => json({...isi, cakupan: w}, 200, {"cache-control": "private, no-store", vary: "cookie"});
async function dataBpbd(env, req, jenis, kini) {
  const h = await hakBpbd(env, req, kini); if (h instanceof Response) return h;   // hak dulu, baru jenis dan R2
  if (!JENIS_BPBD.includes(jenis) && jenis !== "laporan") return gagal(404, `data ${jenis} belum tersedia untuk BPBD`);
  if (!env.MEDIA) return gagal(503, "penyimpanan belum tersedia");
  const cache = cacheDalops();
  if (cache && env.MEDIA.head) try {   // head = metadata saja (tanpa badan): cukup untuk etag
    const m = await env.MEDIA.head(`dalops/${jenis}.json`), etag = m?.etag || m?.httpEtag;
    const hit = etag && await cache.match(kunciSaring(jenis, h.c, etag));
    if (hit) return jawabBpbd(await hit.json(), h.w);   // isi tersimpan tanpa `cakupan`: cakupan akun ini ditempel di sini
  } catch (e) { console.error("dalops cache baca", e?.message); }
  const o = await bacaR2(env, jenis);
  if (!o && jenis !== "laporan") return gagal(404, `data ${jenis} belum tersedia`);
  let d = {versi: 1, diperbarui: null, hari: []};   // laporan belum ada: kosong, bukan 404 (sama dengan rute staf)
  if (o) try { d = await o.json(); } catch { return gagal(502, `berkas ${jenis} tidak terbaca`); }
  const { cakupan, ...isi } = jenis === "laporan" ? saringLaporan(d, h.c, h.w) : saringDalops(d, h.c, h.w);   // eslint-disable-line no-unused-vars
  const etag = o?.etag || o?.httpEtag;
  if (cache && etag) try { await cache.put(kunciSaring(jenis, h.c, etag), new Response(JSON.stringify(isi), {headers: {"content-type": "application/json", "cache-control": `max-age=${SIMPAN_DETIK}`}})); }
  catch (e) { console.error("dalops cache tulis", e?.message); }
  return jawabBpbd(isi, h.w);
}
/* hanya GET (GC-3); jenis tanpa rute = 404 router tanpa baca R2; udara ada rutenya supaya 404 berpesan "belum tersedia untuk BPBD" (D12) */
export const RUTE_DALOPS_BPBD = Object.fromEntries([...JENIS_DALOPS, "laporan"].map(j => [`GET /api/instansi/dalops/${j}`, (env, req, url, kini) => dataBpbd(env, req, j, kini)]));

/* Titik laporan Lapor Bencana di peta Dalops (data/kajian-bnpb/prediksi-kejadian/, PK-4, D10). Jenis Dalops -> jenis lapor (ALGORITMA "Pasangan jenis").
   Sesi staf Dalops yang sama dengan /api/dalops/* (Q3). Hanya tiket, jenis, tingkat, kab, lat, lon, waktu, status, periksa: tanpa nama, WA, isi, foto. tidak_valid dibuang di SQL. */
const JENIS_LAPOR = {banjir: ["banjir"], longsor: ["longsor"], cuaca: ["cuaca"], gelombang: ["abrasi", "tsunami"], karhutla: ["karhutla"]};
const MAKS_SEJAK_HARI = 14, HARI_MS = 864e5;
async function titikLaporan(env, req, url, kini = Date.now()) {
  if (!(await modAtauStaf(env, req, PERAN_DALOPS))) return gagal(401, "masuk sebagai staf Pusdalops, Koordalops, atau Pimpinan");
  const lim = await lajuIP(env, req, "dalops.lapor", [[600e3, 60]], kini); if (lim) return lim;
  const jenis = url.searchParams.get("jenis") || "", sejak = url.searchParams.get("sejak") || wib(kini - 7 * HARI_MS);
  if (!Object.hasOwn(JENIS_LAPOR, jenis)) return gagal(400, "jenis harus salah satu dari: " + Object.keys(JENIS_LAPOR).join(", "));
  if (!tglSah(sejak)) return gagal(400, "sejak harus YYYY-MM-DD");
  if (sejak < wib(kini - MAKS_SEJAK_HARI * HARI_MS)) return gagal(400, `sejak maksimal ${MAKS_SEJAK_HARI} hari lalu`);
  let baris;
  try { baris = await lpTitikDalops(env, pelakuLpStaf, JENIS_LAPOR[jenis], Date.parse(sejak + "T00:00:00+07:00")); }
  catch (e) { if (/no such table: lapor_/i.test(String(e?.message))) return gagal(503, "laporan belum tersedia (migrasi Lapor Bencana belum diterapkan)"); throw e; }
  const laporan = baris.map(r => ({tiket: r.tiket, jenis: r.jenis, tingkat: r.tingkat === "bpbd" ? "bpbd" : "warga", kab: r.kab, lat: r.lat, lon: r.lon, waktu: r.waktu, status: r.status, periksa: r.periksa || null}));
  return new Response(JSON.stringify({laporan}), {headers: {"content-type": "application/json; charset=utf-8", "cache-control": "private, no-store", vary: "cookie", "x-content-type-options": "nosniff"}});
}

export const RUTE_DALOPS = {
  ...RUTE_TINDAK,   // log tindak lanjut Usulan langkah (data/kajian-bnpb/tindak-langkah/), staf dan BPBD
  ...RUTE_DALOPS_BPBD,
  "GET /bnpb/dalops": (env, req, url) => halamanBnpbPublik(env, url, "dalops", {pribadi: true, bingkai: true}),   // layar staf; boleh dibingkai /admin/laporan
  "GET /bnpb/dalops-v2": (env, req, url) => halamanBnpbPublik(env, url, "dalops", {pribadi: true, bingkai: true}),   // Dalops v2 (data/kajian-bnpb/dalops-v2 K4-K7): halaman Pantau Dalops yang SAMA (dalops.html), panel kirinya menu ringkas
  ...Object.fromEntries(JENIS_DALOPS.map(j => [`GET /api/dalops/${j}`, (env, req) => data(env, req, j)])),
  "GET /api/dalops/laporan": (env, req, url) => bacaLaporan(env, req, url, data),   // Laporan Masuk: ringkasan rekap WA 07.00 (src/dalops_laporan.js)
  "GET /api/dalops/lapor": (env, req, url, kini) => titikLaporan(env, req, url, kini),   // titik Lapor Bencana untuk peta (PK-4)
  "POST /api/dalops/laporan/dummy": (env, req, url, kini) => dummyLaporan(env, req, kini),
};
