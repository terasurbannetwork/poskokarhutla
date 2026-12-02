/* Alun-alun: forum publik warga, relawan, BPBD. Rancangan: docs/bnpb/ARSITEKTUR.md, docs/bnpb/RENCANA-12-JAM.md R2. Skema: migrations/0024_alun.sql.
   Setiap rute bergerbang sejak awal: tulis = bersihTeks + Turnstile + laju per IP; pengumuman/moderasi = modOK; tabel belum ada = 503. */
import {json, gagal, sha, acak, ipHash, bacaBody, bersihTeks, turnstileOK, cacheTepi} from "./worker.js";
import {sesiMasuk, tokenDari} from "./masuk_sesi.js";
import * as H from "./hak.js";   // SQL baru di hak.js (gerbang d1)
import {mkSesiDiblokir, alunPenulisTulis, alunPenulisBaca} from "./hak.js";
import {namaKab4, kab4DariTeks, NAMA_KAB4} from "./siklus_kab.js";
import {ALASAN_TUTUP, NAMA_RESMI_TAMBAHAN, BUKA_LAGI_HARI, MAKS_CATATAN, REKAP_LAMA_JAM, transisiSah} from "./alun_konst.js";
import {kabarAlun} from "./kabar.js";
import {modAtauStaf, wilayahStaf} from "./staf.js";
import {laju, lajuIP, kodeBaru, pemegangKode, halamanBnpbPublik} from "./bnpb.js";
import {modOK, num} from "./posko.js";
import {halamanAdmin} from "./statistik.js";
import {halamanBnpb} from "./admin_halaman.js";
import {hidup} from "./bencana.js";
import {sisipPermintaan, KEAHLIAN} from "./relawan.js";
import {sisipLogistik} from "./meja.js";
import {BARANG} from "./meja_spek.js";

const JAM = 3600e3, HARI = 24 * JAM;
export const JENIS = ["tanya", "butuh_bantuan", "info_lapangan", "pengumuman"];
export const BANTUAN = ["terbuka", "ditangani", "selesai"];
export const ALASAN = ["spam", "kasar", "hoaks", "data_pribadi", "lainnya"];
export const MODERASI = ["tampil", "dilaporkan", "tersembunyi"];
export const TERUSKAN = ["relawan", "logistik"];
export const TAUTAN = TERUSKAN;   // alun_tautan.jenis (migrasi 0028) memakai daftar yang sama
export const URUT = ["terbaru", "terpopuler", "belum_terjawab"];
export const PROV = {"11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi", "16": "Sumatera Selatan", "17": "Bengkulu", "18": "Lampung",
  "19": "Kepulauan Bangka Belitung", "21": "Kepulauan Riau", "31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah", "34": "DI Yogyakarta", "35": "Jawa Timur", "36": "Banten",
  "51": "Bali", "52": "Nusa Tenggara Barat", "53": "Nusa Tenggara Timur", "61": "Kalimantan Barat", "62": "Kalimantan Tengah", "63": "Kalimantan Selatan", "64": "Kalimantan Timur",
  "65": "Kalimantan Utara", "71": "Sulawesi Utara", "72": "Sulawesi Tengah", "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara", "75": "Gorontalo", "76": "Sulawesi Barat",
  "81": "Maluku", "82": "Maluku Utara", "91": "Papua", "92": "Papua Barat", "93": "Papua Selatan", "94": "Papua Tengah", "95": "Papua Pegunungan", "96": "Papua Barat Daya"};
const BENCANA = () => new Set([...hidup().map(b => b.id), "umum"]);   // registry public/bencana.json + "umum" (tidak terkait satu bencana)
const BATAS = {tulis: [[JAM, 5], [HARI, 20]], balas: [[JAM, 20]], upvote: [[JAM, 120]], lapor: [[JAM, 20]], terjawab: [[JAM, 30]]};
const MAKS_JUDUL = 120, MAKS_UTAS = 1000, MAKS_BALAS = 280, MAKS_NAMA = 40, MAKS_KAB = 60, GLOBAL_UTAS_JAM = 200, AMBANG_ADUAN = 5, MAKS_BALASAN_UTAS = 300, MAKS_SEMATAN = 5, HALAMAN = 20;

/* nama tampil bebas tidak boleh meniru petugas (moderator memakai lencana Petugas, bukan nama) */
const NAMA_RESMI = /petugas|bpbd|bnpb|admin|moderator|resmi|pemerintah|polisi|\btni\b|basarnas/i;
const tolakNama = nama => nama != null && (NAMA_RESMI.test(nama) || NAMA_RESMI_TAMBAHAN.test(nama)) ? "nama: tidak boleh memuat sebutan petugas/instansi resmi" : null;
/* kunci cache dari parameter yang sudah divalidasi saja; query liar (?x=1, urutan lain) tidak membuat kunci baru */
export const kunciDaftar = (url, {jenis, bencana, prov, urut, kursor}) => {
  const k = new URL("/api/alun", url);
  for (const [a, v] of [["bencana", bencana], ["jenis", jenis], ["kursor", kursor === "0" ? "" : kursor], ["prov", prov], ["urut", urut === "terbaru" ? "" : urut]]) if (v) k.searchParams.set(a, v);
  return new Request(k, {method: "GET"});
};
const tolakMod = () => gagal(403, "hanya untuk moderator ke atas (bukan akun gerbang situs)");
const tabelBelum = f => async (...a) => {
  try { return await f(...a); }
  catch (e) { if (/no such table/i.test(String(e?.message || e))) return gagal(503, "fitur belum diaktifkan (migrasi alun belum dijalankan (0024 atau 0150))"); throw e; }
};

/* ---------------- teks ---------------- */
/* teks utas sampai 1000 huruf: bersihTeks yang sama dengan Lapor Warga (tolak kata kasar, buang tautan & nomor HP), hanya batasnya yang dinaikkan */
export function bersihPanjang(t, maks = MAKS_UTAS) {
  const r = bersihTeks(t, maks); if (r.galat) return r;
  return r.teks ? r : {galat: "teks kosong"};
}
const opsi = (v, maks, nama) => {   // teks opsional pendek: null bila kosong
  if (v == null || v === "") return {teks: null};
  if (typeof v !== "string") return {galat: `${nama} harus teks`};
  const r = bersihPanjang(v.trim(), maks); return r.galat ? {galat: `${nama}: ${r.galat}`} : r;
};

/* ---------------- tautan ke relawan / logistik (C1) ---------------- */
/* tabel tautan (migrasi 0028) boleh belum ada: alun-alun tetap jalan tanpa pil */
let ADA_TAUTAN = false;
const adaTautan = async env => ADA_TAUTAN ||= !!(await env.DB.prepare("SELECT 1 FROM sqlite_master WHERE name = 'alun_tautan'").first());
const LOGISTIK = {diminta: "Bantuan diminta", disetujui: "Bantuan disetujui", dikirim: "Bantuan dikirim", diterima: "Bantuan diterima"};
/* status tujuan -> pil publik. Hanya angka dan tahap; tidak ada nama, kontak, atau id relawan. admin menambah id tujuan. */
export function labelTautan(t) {
  if (t.jenis === "relawan") {
    if (t.pstatus == null) return null;
    let butuh = 0; try { butuh = JSON.parse(t.butuh).reduce((a, x) => a + (+x.jumlah || 0), 0); } catch (e) {}
    if (butuh && t.ditugaskan >= butuh) return {tahap: "terpenuhi", label: "Kebutuhan relawan terpenuhi"};
    return t.pstatus === "ditutup" ? {tahap: "ditutup", label: "Permintaan relawan ditutup"} : {tahap: "buka", label: `Relawan ditugaskan ${t.ditugaskan} dari ${butuh}`};
  }
  return t.mstatus == null ? null : {tahap: t.mstatus, label: LOGISTIK[t.mstatus]};
}
async function tautanUtas(env, ids, admin) {
  const out = new Map();
  if (!ids.length || !await adaTautan(env)) return out;
  let rows;
  try {
    rows = (await env.DB.prepare(`SELECT t.id, t.utas_id, t.jenis, t.tujuan_id, t.dibuat, p.status pstatus, p.butuh,
      (SELECT count(*) FROM relawan_penugasan g WHERE g.permintaan_id = p.id AND g.status IN ('ditawarkan', 'diterima', 'bertugas', 'selesai')) ditugaskan, m.status mstatus
      FROM alun_tautan t LEFT JOIN relawan_permintaan p ON t.jenis = 'relawan' AND p.id = t.tujuan_id LEFT JOIN meja_catatan m ON t.jenis = 'logistik' AND m.id = t.tujuan_id
      WHERE t.utas_id IN (SELECT value FROM json_each(?)) ORDER BY t.dibuat, t.id`).bind(JSON.stringify(ids)).all()).results;
  } catch (e) { if (/no such table/i.test(String(e?.message || e))) return out; throw e; }   // modul tujuan (0023/0026) belum dimigrasi
  for (const t of rows) {
    const l = labelTautan(t); if (!l) continue;
    if (!out.has(t.utas_id)) out.set(t.utas_id, []);
    out.get(t.utas_id).push({jenis: t.jenis, ...l, ...(admin ? {id: t.tujuan_id, dibuat: t.dibuat} : {})});
  }
  return out;
}
const idBantuan = rs => rs.filter(r => r.jenis === "butuh_bantuan").map(r => r.id);

/* ---------------- baca ---------------- */
const KOLOM = "id, moderasi, aduan_n, dummy, jenis, judul, bencana, prov, kab, nama, sematan, bantuan, teruskan_ke, terjawab_id IS NOT NULL terjawab, balasan_n, upvote, dibuat";
const baris = (r, admin, tm, pn, kj) => ({id: r.id, jenis: r.jenis, judul: r.judul, bencana: r.bencana, prov: r.prov, prov_nama: PROV[r.prov] || null, kab: r.kab, nama: r.nama || null,
  resmi: r.jenis === "pengumuman", sematan: !!r.sematan, bantuan: r.bantuan, teruskan_ke: r.teruskan_ke, terjawab: !!r.terjawab, balasan: r.balasan_n, upvote: r.upvote, dibuat: r.dibuat,
  ...(r.jenis === "butuh_bantuan" ? {tautan: tm?.get(r.id) || []} : {}),
  kejadian: kj?.get(r.id) ?? null,   // AT-10: hanya kejadian yang lolos syarat ringkasan publik
  ...(pn?.has(r.id) ? {terverifikasi: true} : {}),   // PM-15: ditulis akun yang masuk; D7: tanpa label lembaga pada kiriman pribadi, tanpa id akun dan nomor
  ...(admin ? {moderasi: r.moderasi, aduan: r.aduan_n} : {})});
const sapaan = r => r.petugas ? "Petugas" : r.nama || null;

async function daftar(env, req, url, kini, ctx) {
  const jenis = url.searchParams.get("jenis") || "", bencana = url.searchParams.get("bencana") || "", prov = url.searchParams.get("prov") || "", urut = url.searchParams.get("urut") || "terbaru";
  const kursor = url.searchParams.get("kursor") || "0";
  if (jenis && !JENIS.includes(jenis)) return gagal(400, "jenis tidak dikenal");
  if (bencana && !/^[a-z_]{3,30}$/.test(bencana)) return gagal(400, "bencana tidak sah");
  if (prov && !PROV[prov]) return gagal(400, "prov harus kode provinsi 2 digit");
  if (!URUT.includes(urut)) return gagal(400, "urut harus terbaru, terpopuler, atau belum_terjawab");
  if (!/^\d{1,6}$/.test(kursor)) return gagal(400, "kursor tidak sah");
  const buat = async () => {
    const w = ["moderasi <> 'tersembunyi'", "dummy = 0"], b = [];
    if (jenis) { w.push("jenis = ?"); b.push(jenis); }
    if (bencana) { w.push("bencana = ?"); b.push(bencana); }
    if (prov) { w.push("prov = ?"); b.push(prov); }
    if (urut === "belum_terjawab") w.push("terjawab_id IS NULL AND jenis IN ('tanya', 'butuh_bantuan')");
    const mulai = +kursor === 0 && (!jenis || jenis === "pengumuman");
    const sematan = mulai ? (await env.DB.prepare(`SELECT ${KOLOM} FROM alun_utas WHERE sematan = 1 AND moderasi <> 'tersembunyi' AND dummy = 0 ORDER BY dibuat DESC LIMIT ${MAKS_SEMATAN}`).all()).results : [];
    const susun = urut === "terpopuler" ? "upvote DESC, dibuat DESC" : urut === "belum_terjawab" ? "dibuat ASC" : "dibuat DESC";
    const rs = (await env.DB.prepare(`SELECT ${KOLOM} FROM alun_utas WHERE ${w.join(" AND ")} AND sematan = 0 ORDER BY ${susun}, id LIMIT ${HALAMAN + 1} OFFSET ${+kursor}`).bind(...b).all()).results;
    const semua = [...rs.slice(0, HALAMAN), ...sematan].map(r => r.id), tm = await tautanUtas(env, idBantuan(rs.slice(0, HALAMAN)), false), pn = await alunPenulisBaca(env, semua), kj = await H.alunKejadianPublik(env, semua);
    return json({utas: rs.slice(0, HALAMAN).map(r => baris(r, false, tm, pn, kj)), sematan: sematan.map(r => baris(r, false, undefined, pn, kj)), berikut: rs.length > HALAMAN ? String(+kursor + HALAMAN) : null});
  };
  return cacheTepi(kunciDaftar(url, {jenis, bencana, prov, urut, kursor}), ctx, 10, buat);
}

async function rincian(env, req, id, ctx) {
  const admin = await modOK(env, req);
  if (!admin) return cacheTepi(new Request(new URL("/api/alun/" + id, req.url), {method: "GET"}), ctx, 10, () => rincianBaca(env, id, null, false));
  return rincianBaca(env, id, admin);
}
async function rincianBaca(env, id, admin) {
  const u = await env.DB.prepare(`SELECT ${KOLOM}, teks, lat, lon, teruskan_catatan, terjawab_id FROM alun_utas WHERE id = ?`).bind(id).first();
  if (!u || (u.moderasi === "tersembunyi" && !admin) || u.dummy) return gagal(404, "utas tidak ada");
  const bs = (await env.DB.prepare(`SELECT id, teks, nama, petugas, moderasi, upvote, aduan_n, dibuat, dummy FROM alun_balas WHERE utas_id = ? ${admin ? "" : "AND moderasi <> 'tersembunyi'"} ORDER BY dibuat, id LIMIT 300`).bind(id).all()).results;
  const tm = await tautanUtas(env, idBantuan([u]), !!admin), pn = await alunPenulisBaca(env, [u.id, ...bs.map(r => r.id)]), lm = await H.alunLembagaBaca(env, bs.map(r => r.id)), kj = await H.alunKejadianPublik(env, [u.id]);
  const rw = await H.alunRiwayatBaca(env, u.id, !!admin), td = admin ? await H.alunTandaBanyak(env, [u.id]) : null;
  return json({...baris(u, !!admin, tm, pn, kj), riwayat: rw, ...(admin ? {tidak_valid: td.get(u.id) ?? null} : {}), teks: u.teks, lat: u.lat, lon: u.lon, terjawab_id: u.terjawab_id, ...(admin ? {teruskan_catatan: u.teruskan_catatan} : {}),
    balasan_daftar: bs.map(r => ({id: r.id, teks: r.teks, nama: sapaan(r), petugas: !!r.petugas, upvote: r.upvote, dibuat: r.dibuat, lembaga: lm.get(r.id) ?? null, ...(pn.has(r.id) ? {terverifikasi: true} : {}), ...(admin ? {moderasi: r.moderasi, aduan: r.aduan_n} : {})}))});
}

/* ---------------- tulis ---------------- */
/* PM-15: penulis yang masuk lewat /masuk (cookie sesi_masuk) dikenali server; tamu tidak. Label = nama lembaga hanya bila ia pemilik nomor atau anggota aktif TEPAT satu akun instansi aktif (dihitung di server).
   Akun yang diblokir tidak menulis (403). Tabel masuk belum ada = tamu. Kembalian null | {s, label} | Response. */
async function penulis(env, req, kini) {
  const t = tokenDari(req); if (!t) return null;
  try {
    const s = await sesiMasuk(env, req, kini);
    if (!s) return await mkSesiDiblokir(env, await sha(t), kini) ? gagal(403, "akun ini diblokir") : null;
    return {s, label: null};   // D7: label lembaga hanya pada balasan lembaga (alun_lembaga), tidak pada kiriman pribadi
  } catch (e) { if (/no such table/i.test(String(e?.message || e))) return null; throw e; }
}
async function tulis(env, req, kini, ctx) {
  const b = await bacaBody(req, 8192); if (b.galat) return gagal(b.status || 400, b.galat);
  const o = b.o;
  if (typeof o.jenis !== "string" || !JENIS.includes(o.jenis)) return gagal(400, "jenis harus tanya, butuh_bantuan, info_lapangan, atau pengumuman");
  const resmi = o.jenis === "pengumuman", mod = resmi ? await modOK(env, req) : null;
  if (resmi && !mod) return gagal(403, "pengumuman resmi hanya untuk admin");
  if (typeof o.judul !== "string" || o.judul.length > MAKS_JUDUL) return gagal(400, `judul wajib, maksimal ${MAKS_JUDUL} huruf`);
  const judul = bersihPanjang(o.judul.trim(), MAKS_JUDUL); if (judul.galat) return gagal(400, "judul: " + judul.galat);
  if (judul.teks.length < 3) return gagal(400, "judul minimal 3 huruf");
  if (typeof o.teks !== "string") return gagal(400, "teks wajib");
  const teks = bersihPanjang(o.teks.trim()); if (teks.galat) return gagal(400, teks.galat);
  if (typeof o.bencana !== "string" || !BENCANA().has(o.bencana)) return gagal(400, "bencana tidak dikenal");
  if (typeof o.prov !== "string" || !PROV[o.prov]) return gagal(400, "prov harus kode provinsi 2 digit");
  const kab = opsi(o.kab, MAKS_KAB, "kab"); if (kab.galat) return gagal(400, kab.galat);
  if (kab.teks != null && kab.teks.length < 2) return gagal(400, "kab minimal 2 huruf");
  let kab4 = null, kabNama = kab.teks;   // D4: kabupaten baku; kode dari daftar menang atas teks, teks lama dicocokkan ke kode yang sama
  if (o.kab4 != null) { kabNama = namaKab4(o.prov, o.kab4); kab4 = kabNama ? o.kab4 : null; if (!kab4) return gagal(400, "pilih kabupaten atau kota dari daftar"); }
  else if (kab.teks != null) { kab4 = kab4DariTeks(o.prov, kab.teks); if (!kab4) return gagal(400, "pilih kabupaten atau kota dari daftar"); kabNama = NAMA_KAB4[kab4]; }
  const nama = opsi(o.nama, MAKS_NAMA, "nama"); if (nama.galat) return gagal(400, nama.galat);
  if (nama.teks != null && nama.teks.length < 2) return gagal(400, "nama minimal 2 huruf");
  const tn = !mod && tolakNama(nama.teks); if (tn) return gagal(400, tn);
  const lat0 = num(o.lat, -11.5, 6.5), lon0 = num(o.lon, 94.5, 141.5);
  if (Number.isNaN(lat0) || Number.isNaN(lon0) || (lat0 == null) !== (lon0 == null)) return gagal(400, "lat dan lon harus berpasangan dan di dalam Indonesia");
  const kira = v => v == null ? null : Math.round(v * 100) / 100, lat = kira(lat0), lon = kira(lon0);   // privasi: disimpan dibulatkan 2 desimal (sekitar 1 km); presisi penuh tidak pernah masuk D1
  if (o.sematan != null && (!resmi || typeof o.sematan !== "boolean")) return gagal(400, "sematan hanya untuk pengumuman");
  if (!mod) { const l = await lajuIP(env, req, "alun.tulis", BATAS.tulis, kini); if (l) return l; }   // laju SEBELUM membaca sesi/akun: bot tidak membebani D1 tanpa hitungan
  const w = mod ? null : await penulis(env, req, kini); if (w instanceof Response) return w;
  if (!mod) {
    if (!(await turnstileOK(env, o.turnstile, req))) return gagal(403, "verifikasi Turnstile gagal");
    if ((await env.DB.prepare("SELECT count(*) n FROM alun_utas WHERE dibuat > ? AND dummy = 0").bind(kini - JAM).first()).n >= GLOBAL_UTAS_JAM)
      return gagal(429, "forum sedang ramai sekali; coba lagi sebentar lagi", {"retry-after": "600"});
  }
  if (o.sematan && (await env.DB.prepare("SELECT count(*) n FROM alun_utas WHERE sematan = 1").first()).n >= MAKS_SEMATAN) return gagal(409, `paling banyak ${MAKS_SEMATAN} pengumuman tersemat`);
  const id = acak(8), {kode, kode_sha} = await kodeBaru();
  await H.alunUtasTulis(env, [id, o.jenis, judul.teks, teks.teks, o.bencana, o.prov, kabNama, lat, lon, nama.teks, kode_sha, o.sematan ? 1 : 0, o.jenis === "butuh_bantuan" ? "terbuka" : null, kini], kab4 ? {prov: o.prov, kab4} : null);
  if (w) await alunPenulisTulis(env, id, w.s.id, w.label);
  /* AT-08 (D8): pemberitahuan hanya kebutuhan dari orang yang sudah masuk, berkabupaten baku, bukan moderator, dan hanya bila Turnstile aktif; kegagalan tidak menggagalkan penulisan */
  if (w && !mod && o.jenis === "butuh_bantuan" && kab4 && env.TURNSTILE_SECRET) ctx?.waitUntil?.(kabarAlun(env, id, o.prov, kab4, kini).catch(e => console.error("kabar alun", e?.message)));
  return json({ok: true, id, kode}, 201);   // kode pemilik tampil sekali; hanya sha256-nya disimpan
}

const hitungBalas = (env, utas) => env.DB.prepare("UPDATE alun_utas SET balasan_n = (SELECT count(*) FROM alun_balas WHERE utas_id = ?1 AND moderasi <> 'tersembunyi') WHERE id = ?1").bind(utas);

async function balas(env, req, id, kini) {
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  const o = b.o, petugas = o.petugas === true, mod = petugas ? await modOK(env, req) : null;
  if (petugas && !mod) return tolakMod();
  if (typeof o.teks !== "string") return gagal(400, "teks wajib");
  const teks = bersihTeks(o.teks.trim()); if (teks.galat) return gagal(400, teks.galat);
  if (!teks.teks) return gagal(400, "teks kosong");
  const nama = petugas ? {teks: null} : opsi(o.nama, MAKS_NAMA, "nama"); if (nama.galat) return gagal(400, nama.galat);
  if (nama.teks != null && nama.teks.length < 2) return gagal(400, "nama minimal 2 huruf");
  const tn = tolakNama(nama.teks); if (tn) return gagal(400, tn);
  if (!mod) { const l = await lajuIP(env, req, "alun.balas", BATAS.balas, kini); if (l) return l; }   // laju SEBELUM SELECT utas dan sesi
  const u = await env.DB.prepare("SELECT id, moderasi, dummy, balasan_n FROM alun_utas WHERE id = ?").bind(id).first();
  if (!u || (u.moderasi === "tersembunyi" && !mod) || u.dummy) return gagal(404, "utas tidak ada");
  const w = mod ? null : await penulis(env, req, kini); if (w instanceof Response) return w;
  if (!mod) {
    if (!(await turnstileOK(env, o.turnstile, req))) return gagal(403, "verifikasi Turnstile gagal");
  }
  if (u.balasan_n >= MAKS_BALASAN_UTAS) return gagal(409, "utas ini sudah penuh");
  const rid = acak(8);
  await env.DB.batch([env.DB.prepare("INSERT INTO alun_balas (id, utas_id, teks, nama, petugas, dibuat) VALUES (?, ?, ?, ?, ?, ?)").bind(rid, id, teks.teks, nama.teks, petugas ? 1 : 0, kini), hitungBalas(env, id)]);
  if (w) await alunPenulisTulis(env, rid, w.s.id, w.label);
  return json({ok: true, id: rid}, 201);
}

/* pos = utas atau balasan: kedua tabel berbagi ruang id acak 64-bit */
const cariPos = async (env, id) => {
  const u = await env.DB.prepare("SELECT id, jenis, moderasi, dummy, bantuan, id utas_id, 'alun_utas' tabel FROM alun_utas WHERE id = ?").bind(id).first();
  return u || await env.DB.prepare("SELECT b.id, b.petugas, b.moderasi, b.dummy, b.utas_id, 'alun_balas' tabel, u.jenis FROM alun_balas b JOIN alun_utas u ON u.id = b.utas_id WHERE b.id = ?").bind(id).first();
};
/* hitung ulang cacah dari alun_suara (satu sumber kebenaran). Aduan >= ambang menyembunyikan, kecuali pos resmi (pengumuman, balasan petugas) dan permintaan bantuan (butuh_bantuan serta balasannya): tidak bisa dibungkam massa, cukup 'dilaporkan' untuk moderator. */
const hitungSuara = (env, p) => env.DB.prepare(`UPDATE ${p.tabel} SET upvote = (SELECT count(*) FROM alun_suara WHERE pos_id = ?1 AND jenis = 'upvote'),
  aduan_n = (SELECT count(*) FROM alun_suara WHERE pos_id = ?1 AND jenis = 'aduan'),
  moderasi = CASE WHEN moderasi <> 'tampil' AND moderasi <> 'dilaporkan' THEN moderasi
    WHEN ?2 = 1 THEN moderasi
    WHEN ?3 = 0 AND (SELECT count(*) FROM alun_suara WHERE pos_id = ?1 AND jenis = 'aduan') >= ${AMBANG_ADUAN} THEN 'tersembunyi'
    WHEN (SELECT count(*) FROM alun_suara WHERE pos_id = ?1 AND jenis = 'aduan') > 0 THEN 'dilaporkan' ELSE moderasi END WHERE id = ?1`).bind(p.id, p.jenis === "pengumuman" || p.petugas ? 1 : 0, p.jenis === "butuh_bantuan" || p.lembaga ? 1 : 0);   // balasan lembaga: dilaporkan, tidak pernah tersembunyi otomatis (alun-terpadu D6)

async function suara(env, req, id, jenis, kini) {
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  const alasan = jenis === "aduan" ? b.o.alasan : null;
  if (jenis === "aduan" && (typeof alasan !== "string" || !ALASAN.includes(alasan))) return gagal(400, "alasan harus " + ALASAN.join(", "));
  const p = await cariPos(env, id);
  if (!p || p.moderasi === "tersembunyi" || p.dummy) return gagal(404, "konten tidak ada");
  if (p.tabel === "alun_balas" && !p.petugas && await H.alunLembagaAda(env, id)) p.lembaga = true;   // balasan lembaga: diadukan jadi dilaporkan, tidak pernah tersembunyi otomatis (D6)
  const l = await lajuIP(env, req, jenis === "aduan" ? "alun.lapor" : "alun.upvote", jenis === "aduan" ? BATAS.lapor : BATAS.upvote, kini); if (l) return l;
  if (jenis === "aduan" && !(await turnstileOK(env, b.o.turnstile, req))) return gagal(403, "verifikasi Turnstile gagal");   // aduan hanya dihitung dari manusia terverifikasi (anti pembungkaman massal)
  const baru = (await env.DB.prepare("INSERT OR IGNORE INTO alun_suara (pos_id, kunci, jenis, alasan, waktu) VALUES (?, ?, ?, ?, ?)").bind(id, await ipHash(env, req), jenis, alasan, kini).run()).meta.changes;
  if (baru) await env.DB.batch([hitungSuara(env, p), ...(jenis === "aduan" && p.tabel === "alun_balas" ? [hitungBalas(env, p.utas_id)] : [])]);
  const t = await env.DB.prepare(`SELECT upvote, aduan_n, moderasi FROM ${p.tabel} WHERE id = ?`).bind(id).first();
  return json({ok: true, baru: !!baru, upvote: t.upvote, tersembunyi: t.moderasi === "tersembunyi"});
}

async function terjawab(env, req, id, kini) {
  const mod = await modOK(env, req);
  if (!mod) {   // bukan moderator: harus pemilik utas (header x-kode, token dari saat membuat)
    const g = await pemegangKode(env, req, "alun", async h => env.DB.prepare("SELECT id FROM alun_utas WHERE id = ? AND pemilik_sha = ?").bind(id, h).first());
    if (g instanceof Response) return g;
    const l = await laju(env, "alun.kode:" + g.id, "alun.terjawab", BATAS.terjawab, kini); if (l) return l;
  }
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  const bid = b.o.balasan_id;
  if (bid !== null && (typeof bid !== "string" || !/^[0-9a-f]{16}$/.test(bid))) return gagal(400, "balasan_id wajib (16 hex) atau null untuk mencabut");
  const u = await env.DB.prepare("SELECT jenis FROM alun_utas WHERE id = ?").bind(id).first();
  if (!u) return gagal(404, "utas tidak ada");
  if (u.jenis === "pengumuman") return gagal(400, "pengumuman tidak ditandai terjawab");
  if (bid === null) { await env.DB.prepare("UPDATE alun_utas SET terjawab_id = NULL, terjawab_pada = NULL WHERE id = ?").bind(id).run(); return json({ok: true, terjawab: false}); }
  const r = await env.DB.prepare("SELECT id FROM alun_balas WHERE id = ? AND utas_id = ? AND moderasi <> 'tersembunyi'").bind(bid, id).first();
  if (!r) return gagal(404, "balasan tidak ada di utas ini");
  await env.DB.prepare("UPDATE alun_utas SET terjawab_id = ?, terjawab_pada = ? WHERE id = ?").bind(bid, kini, id).run();
  return json({ok: true, terjawab: true});
}

/* ---------------- admin ---------------- */
async function adminDaftar(env, req, url, kini) {
  if (!await modOK(env, req)) return tolakMod();
  const ft = "dummy = 0";
  const ut = (await env.DB.prepare(`SELECT ${KOLOM}, teruskan_catatan FROM alun_utas WHERE ${ft} ORDER BY dibuat DESC LIMIT 150`).all()).results;
  const rb = (await env.DB.prepare(`SELECT b.id, b.utas_id, b.teks, b.nama, b.petugas, b.moderasi, b.aduan_n, b.upvote, b.dibuat, b.dummy, u.judul FROM alun_balas b JOIN alun_utas u ON u.id = b.utas_id
    WHERE b.moderasi <> 'tampil' AND b.dummy = 0 ORDER BY b.dibuat DESC LIMIT 40`).all()).results;
  const antrean = (await env.DB.prepare(`SELECT id, judul, teks, moderasi, aduan_n, dibuat, dummy FROM alun_utas WHERE moderasi <> 'tampil' AND ${ft} ORDER BY aduan_n DESC, dibuat DESC LIMIT 60`).all()).results;
  const ids = JSON.stringify([...antrean.map(x => x.id), ...rb.map(x => x.id)]);
  const al = (await env.DB.prepare("SELECT pos_id, alasan, count(*) n FROM alun_suara WHERE jenis = 'aduan' AND pos_id IN (SELECT value FROM json_each(?)) GROUP BY pos_id, alasan").bind(ids).all()).results;
  const alasan = id => Object.fromEntries(al.filter(x => x.pos_id === id).map(x => [x.alasan, x.n]));
  const rk = await bacaRekap(env, "rekap_ringkas", kini);   // AT-09c: angka dari rekap pipeline (R2), tanpa pindai tabel
  const tm = await tautanUtas(env, idBantuan(ut), true), tanda = await H.alunAntreanTanda(env);
  return json({
    tanda_antrean: tanda,
    stat: {rekap: rk && rk.nasional ? {dihitung: rk.dihitung, lama: rk.lama, nasional: rk.nasional} : null, antrean: antrean.length + rb.length},
    antrean: [...antrean.map(x => ({tipe: "utas", id: x.id, utas_id: x.id, judul: x.judul, teks: x.teks, moderasi: x.moderasi, aduan: x.aduan_n, alasan: alasan(x.id), dibuat: x.dibuat})),
      ...rb.map(x => ({tipe: "balasan", id: x.id, utas_id: x.utas_id, judul: x.judul, teks: x.teks, moderasi: x.moderasi, aduan: x.aduan_n, alasan: alasan(x.id), dibuat: x.dibuat, petugas: !!x.petugas}))]
      .sort((a, b) => b.aduan - a.aduan || b.dibuat - a.dibuat),
    utas: ut.map(x => ({...baris(x, true, tm), teruskan_catatan: x.teruskan_catatan})),
    bantuan: ut.filter(x => x.bantuan && x.bantuan !== "selesai").sort((a, b) => a.dibuat - b.dibuat).map(x => ({...baris(x, true, tm), teruskan_catatan: x.teruskan_catatan})),
    prov: PROV, bencana: [...BENCANA()], keahlian: KEAHLIAN, barang: BARANG,
  });
}

const hapusTautan = async (env, where, ...b) => await adaTautan(env) ? [env.DB.prepare(`DELETE FROM alun_tautan WHERE ${where}`).bind(...b)] : [];
/* "Teruskan ke relawan/logistik": membuat permintaan relawan atau catatan logistik SUNGGUHAN lewat validasi modul tujuan, lalu menautkannya (satu utas boleh banyak tautan).
   Wilayah dan judul diisi dari utas, jadi utas tanpa kabupaten/kota tidak bisa diteruskan. Meneruskan menandai utas 'ditangani' bila masih 'terbuka'. */
async function teruskanTautan(env, jenis, id, o, mod, kini) {
  const u = await env.DB.prepare("SELECT jenis, judul, bencana, prov, kab, lat, lon, dummy, bantuan FROM alun_utas WHERE id = ?").bind(id).first();
  if (u.jenis !== "butuh_bantuan" || u.dummy) return gagal(400, "teruskan hanya untuk utas butuh_bantuan");
  if (!u.prov || !u.kab) return gagal(400, "utas ini tanpa provinsi atau kabupaten/kota, jadi belum bisa diteruskan; wilayah tujuan diambil dari utas");
  if (!await adaTautan(env)) return gagal(503, "tautan belum diaktifkan (migrasi 0028_pengingat belum dijalankan)");
  let r;
  try {
    r = jenis === "relawan"
      ? await sisipPermintaan(env, {judul: u.judul, bencana: u.bencana, prov: u.prov, kab: u.kab, lat: u.lat, lon: u.lon, butuh: [{keahlian: o.keahlian, jumlah: o.jumlah}],
        mulai: o.mulai, selesai: o.selesai ?? o.mulai, catatan: `Dari Alun-alun, utas ${id}`}, kini, mod, 0)
      : await sisipLogistik(env, {prov: u.prov, kab: u.kab, data: {barang: o.barang, jumlah_diminta: o.jumlah, satuan: o.satuan, posko: o.posko, kebutuhan_untuk: o.kebutuhan_untuk}}, kini, "admin:" + mod, 0);
  } catch (e) { if (/no such table/i.test(String(e?.message || e))) return gagal(503, `modul ${jenis} belum diaktifkan (migrasi belum dijalankan)`); throw e; }
  if (r.galat) return gagal(400, r.galat);
  const tid = acak(8);
  try {
    await H.alunTeruskanBatch(env, {tid, utas: id, jenis, tujuan: r.id, kini, oleh: mod}, {utas: id, dari: "terbuka", ke: "ditangani", pelaku: "teruskan", rw: acak(8), kini});   // D10: Teruskan menulis riwayat bila masih terbuka
  } catch (e) {
    /* tujuan sudah tersimpan di modul lain sebelum tautan: hapus lagi supaya tidak ada permintaan/logistik yatim tanpa utas asalnya */
    await env.DB.prepare(jenis === "relawan" ? "DELETE FROM relawan_permintaan WHERE id = ?" : "DELETE FROM meja_catatan WHERE id = ?").bind(r.id).run().catch(() => {});
    throw e;
  }
  return json({ok: true, jenis, tujuan_id: r.id}, 201);
}

const AKSI_ADMIN = ["tampilkan", "sembunyikan", "hapus", "sematkan", "lepas_sematan", "status", "teruskan", "teruskan_relawan", "teruskan_logistik", "cabut_tanda"];
async function adminAksi(env, req, id, kini) {
  const mod = await modOK(env, req); if (!mod) return tolakMod();
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  const o = b.o, aksi = o.aksi;
  if (typeof aksi !== "string" || !AKSI_ADMIN.includes(aksi)) return gagal(400, "aksi harus " + AKSI_ADMIN.join(", "));
  const p = await cariPos(env, id); if (!p) return gagal(404, "konten tidak ada");
  const utas = p.tabel === "alun_utas";
  if (["sematkan", "lepas_sematan", "status", "teruskan", "teruskan_relawan", "teruskan_logistik", "cabut_tanda"].includes(aksi) && !utas) return gagal(400, "aksi ini hanya untuk utas");
  if (aksi === "teruskan_relawan" || aksi === "teruskan_logistik") return teruskanTautan(env, aksi.slice(9), id, o, mod, kini);
  const dibatalkan = env.DB.prepare("UPDATE alun_utas SET terjawab_id = NULL, terjawab_pada = NULL WHERE terjawab_id = ?").bind(id);
  const sisa = utas ? [] : [hitungBalas(env, p.utas_id)];
  if (aksi === "tampilkan") await env.DB.batch([env.DB.prepare(`UPDATE ${p.tabel} SET moderasi = 'tampil', aduan_n = 0 WHERE id = ?`).bind(id), env.DB.prepare("DELETE FROM alun_suara WHERE pos_id = ? AND jenis = 'aduan'").bind(id), ...sisa]);
  else if (aksi === "sembunyikan") { await env.DB.batch([env.DB.prepare(`UPDATE ${p.tabel} SET moderasi = 'tersembunyi' WHERE id = ?`).bind(id), dibatalkan, ...sisa]); if (utas) await H.alunCabutTautan(env, id); }   // D12: tautan kejadian dicabut saat itu juga
  else if (aksi === "hapus") await env.DB.batch(utas
    ? [...await H.alunStmtHapusSamping(env, id), ...await hapusTautan(env, "utas_id = ?", id), env.DB.prepare("DELETE FROM alun_suara WHERE pos_id = ?1 OR pos_id IN (SELECT id FROM alun_balas WHERE utas_id = ?1)").bind(id), env.DB.prepare("DELETE FROM alun_balas WHERE utas_id = ?").bind(id), env.DB.prepare("DELETE FROM alun_utas WHERE id = ?").bind(id)]
    : [...await H.alunStmtHapusBalas(env, id), env.DB.prepare("DELETE FROM alun_suara WHERE pos_id = ?").bind(id), env.DB.prepare("DELETE FROM alun_balas WHERE id = ?").bind(id), dibatalkan, ...sisa]);
  else if (aksi === "sematkan" || aksi === "lepas_sematan") {
    if (p.jenis !== "pengumuman") return gagal(400, "hanya pengumuman yang bisa disematkan");
    if (aksi === "sematkan" && (await env.DB.prepare("SELECT count(*) n FROM alun_utas WHERE sematan = 1 AND id <> ?").bind(id).first()).n >= MAKS_SEMATAN) return gagal(409, `paling banyak ${MAKS_SEMATAN} pengumuman tersemat`);
    await env.DB.prepare("UPDATE alun_utas SET sematan = ? WHERE id = ?").bind(aksi === "sematkan" ? 1 : 0, id).run();
  } else if (aksi === "status") {
    if (p.jenis !== "butuh_bantuan") return gagal(400, "status hanya untuk utas butuh_bantuan");
    if (!BANTUAN.includes(o.status)) return gagal(400, "status harus " + BANTUAN.join(", "));
    if (!transisiSah(p.bantuan, o.status)) return gagal(409, `status tidak bisa berpindah dari ${p.bantuan} ke ${o.status}`);
    if (o.status === "selesai" && !ALASAN_TUTUP.includes(o.alasan)) return gagal(400, "menutup wajib alasan: " + ALASAN_TUTUP.join(", "));
    const cat = opsi(o.catatan, MAKS_CATATAN, "catatan"); if (cat.galat) return gagal(400, cat.galat);
    if (!await H.alunUbahStatus(env, {utas: id, dari: p.bantuan, ke: o.status, pelaku: "admin", alasan: o.status === "selesai" ? o.alasan : null, catatan: cat.teks, rw: acak(8), kini})) return gagal(409, "status sudah berubah; muat ulang");
  } else if (aksi === "cabut_tanda") {   // D9: moderator mencabut tanda tidak valid
    if (!await H.alunTandaCabut(env, id)) return gagal(404, "utas ini tidak ditandai");
  } else {   // teruskan
    if (p.jenis !== "butuh_bantuan") return gagal(400, "teruskan hanya untuk utas butuh_bantuan");
    if (o.ke !== null && !TERUSKAN.includes(o.ke)) return gagal(400, "ke harus " + TERUSKAN.join(", ") + " atau null");
    const c = opsi(o.catatan, 300, "catatan"); if (c.galat) return gagal(400, c.galat);
    await env.DB.prepare("UPDATE alun_utas SET teruskan_ke = ?, teruskan_catatan = ? WHERE id = ?").bind(o.ke, o.ke ? c.teks : null, id).run();
  }
  return json({ok: true});
}

/* ---------------- rekap (AT-09c) dan buka lagi (AT-06) ---------------- */
/* berkas rekap dari R2 siklus/saji/alun/ (dihitung scripts/siklus/alun_rekap.py); tanpa D1. null = belum ada. lama = lebih dari 36 jam sejak dihitung (ALGORITMA 10). */
async function bacaRekap(env, nama, kini) {
  const o = await env.MEDIA?.get(`siklus/saji/alun/${nama}.json`); if (!o) return null;
  if (o.size > 1e6) { o.body?.cancel?.(); return null; }
  let d; try { d = JSON.parse(await o.text()); } catch (e) { return null; }
  return d && typeof d === "object" ? {...d, lama: !(Date.parse(d.dihitung) > kini - REKAP_LAMA_JAM * JAM)} : null;
}
const PERAN_REKAP = ["pimpinan", "koordalops", "pusdalops"];
async function rekap(env, req, url, kini) {
  const m = await modAtauStaf(env, req, PERAN_REKAP);   // admin, moderator, atau staf berperan; pemirsa (baca saja) ditolak di bawah (Q11)
  if (!m || String(m).startsWith("pemirsa:")) return gagal(m ? 403 : 401, m ? "rekap alun-alun hanya untuk admin dan staf pimpinan, koordalops, pusdalops" : "belum masuk");
  if (!env.MEDIA) return gagal(503, "penyimpanan rekap belum terpasang");
  const rinci = url.searchParams.get("tingkat") === "rinci";
  const d = await bacaRekap(env, rinci ? "rekap_rinci" : "rekap_ringkas", kini);
  if (!d) return json({tersedia: false});
  const wil = wilayahStaf(req);   // kosong = nasional (admin dan staf nasional)
  if (rinci && wil.length && d.kab) d.kab = Object.fromEntries(Object.entries(d.kab).filter(([k]) => wil.includes(k.slice(0, 2))));
  return json({tersedia: true, ...d});
}
/* pelapor (kode pemilik atau sesi masuk penulisnya) membuka lagi kebutuhan yang ditutup dalam 14 hari (D10) */
async function bukaLagi(env, req, id, kini) {
  const b = await bacaBody(req, 1024); if (b.galat) return gagal(b.status || 400, b.galat);
  const l = await lajuIP(env, req, "alun.buka", [[JAM, 10]], kini); if (l) return l;
  const u = await H.alunUtasDalam(env, id);
  if (!u || u.jenis !== "butuh_bantuan") return gagal(404, "utas tidak ada");
  let pelapor = false;
  const w = await penulis(env, req, kini); if (w instanceof Response) return w;
  if (w) { const mk = await H.alunPenulisMk(env, id); pelapor = !!mk && mk === w.s.id; }
  if (!pelapor) {
    const g = await pemegangKode(env, req, "alun", async h => env.DB.prepare("SELECT id FROM alun_utas WHERE id = ? AND pemilik_sha = ?").bind(id, h).first());
    if (g instanceof Response) return g;
  }
  if (u.bantuan !== "selesai") return gagal(409, "kebutuhan ini belum ditutup");
  const t = await H.alunTutupTerakhir(env, id);
  if (t == null || kini - t > BUKA_LAGI_HARI * HARI) return gagal(409, `kebutuhan hanya bisa dibuka lagi dalam ${BUKA_LAGI_HARI} hari sejak ditutup`);
  if (!await H.alunUbahStatus(env, {utas: id, dari: "selesai", ke: "terbuka", pelaku: "pelapor", alasan: "belum_selesai", rw: acak(8), kini})) return gagal(409, "status sudah berubah; muat ulang");
  return json({ok: true, bantuan: "terbuka"});
}

const T = tabelBelum;
export const RUTE_ALUN = {
  /* forum utas pensiun dari publik (KEPUTUSAN-LAPOR-AI K94-K95, pemilik 25 Nov 2026): buka langsung di peramban dialihkan ke peta Alun-alun Pantau Bencana.
     Klien tanpa Sec-Fetch-Dest (uji, curl) tetap dilayani; API /api/alun* tetap untuk kotak masuk instansi dan rekap pimpinan. */
  "GET /alun-alun": (env, req, url) => req.headers.get("sec-fetch-dest") === "document"
    ? new Response(null, {status: 302, headers: {location: "/lapor/?alun", "cache-control": "no-store"}})
    : halamanBnpbPublik(env, url, "alun-alun", {turnstile: true}),
  "GET /admin/alun": (env, req, url, kini) => halamanAdmin(env, req, kini, halamanBnpb("alun")),
  "GET /api/alun": T((env, req, url, kini, ctx) => daftar(env, req, url, kini, ctx)),
  "GET /api/alun/admin": T((env, req, url, kini) => adminDaftar(env, req, url, kini)),
  "GET /api/alun/:id": T((env, req, url, kini, ctx, id) => rincian(env, req, id, ctx)),
  "POST /api/alun": T((env, req, url, kini, ctx) => tulis(env, req, kini, ctx)),
  "POST /api/alun/balas/:id": T((env, req, url, kini, ctx, id) => balas(env, req, id, kini)),
  "POST /api/alun/upvote/:id": T((env, req, url, kini, ctx, id) => suara(env, req, id, "upvote", kini)),
  "POST /api/alun/lapor/:id": T((env, req, url, kini, ctx, id) => suara(env, req, id, "aduan", kini)),
  "GET /api/alun/rekap": T((env, req, url, kini) => rekap(env, req, url, kini)),
  "POST /api/alun/buka/:id": T((env, req, url, kini, ctx, id) => bukaLagi(env, req, id, kini)),
  "POST /api/alun/terjawab/:id": T((env, req, url, kini, ctx, id) => terjawab(env, req, id, kini)),
  "POST /api/alun/admin/:id": T((env, req, url, kini, ctx, id) => adminAksi(env, req, id, kini)),
};
