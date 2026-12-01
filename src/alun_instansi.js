/* Alun-alun Terpadu: kotak masuk akun instansi (AT-04), balasan atas nama lembaga (AT-05), status bantuan dengan riwayat (AT-06), tanda tidak valid (AT-07).
   Rancangan: data/kajian-bnpb/alun-terpadu/ (DESAIN-TEKNIS 3, ALGORITMA 5-7, KEAMANAN-PRIVASI 1). TIDAK menyentuh D1: semua SQL di bagian Alun-alun Terpadu src/hak.js.
   Rute di bawah /api/instansi/alun*: kuki sesi_instansi hanya sampai ke /instansi dan /api/instansi (T3). Tiap POST wajib header x-pb: 1. Utas di luar wilayah, tersembunyi,
   atau tidak ada dijawab 404 yang sama. Nama lembaga diambil server dari akun; klien tidak pernah mengirimnya. */
import {json, gagal, acak, bacaBody, bersihTeks} from "./worker.js";
import {akunAktif, jsonAman, wilayahBpbd} from "./instansi.js";
import {laju, lajuIP} from "./bnpb.js";
import {lingkupKab4, daftarKab4} from "./siklus_kab.js";
import {JENIS, BANTUAN, PROV} from "./alun.js";
import * as H from "./hak.js";
import {ALASAN_TUTUP, ALASAN_TANDA, JENIS_UBAH_STATUS, TANDA_PER_AKUN_HARI, BALAS_LEMBAGA_JAM, STATUS_JAM, MAKS_CATATAN, HARI, JAM, transisiSah} from "./alun_konst.js";

const NO = () => gagal(404, "tidak ada");
const MAKS_BALASAN_UTAS = 300;
const provsAkun = a => a.tingkat === "prov" ? (jsonAman(a.cakupan) || []) : [a.prov];
/* utas dalam wilayah akun: kabupaten baku lewat lingkupKab4; utas tanpa kabupaten hanya untuk akun provinsi (ALGORITMA 5) */
const dalam = (a, u) => u.kab4 ? lingkupKab4(a, u.kab4) : u.kab == null && a.tingkat === "prov" && provsAkun(a).includes(u.prov);
const namaLembaga = a => String((JENIS_UBAH_STATUS.includes(a.jenis) && wilayahBpbd(a)?.label) || a.wilayah || "").slice(0, 120);
const tampilNama = r => r.petugas ? "Petugas" : r.nama || null;

const nyatakan = fn => async (env, req, url, kini, ctx, id) => {
  if (req.method === "POST" && req.headers.get("x-pb") !== "1") return gagal(403, "kiriman instansi wajib membawa header x-pb: 1 (dikirim otomatis oleh halaman /instansi)");
  try {
    const a = await akunAktif(env, req, kini); if (a instanceof Response) return a;
    return await fn(env, req, url, kini, a, id);
  } catch (e) {
    if (/no such table: (main\.)?alun_/i.test(String(e?.message))) return gagal(503, "kotak masuk alun-alun belum diaktifkan (migrasi 0150 belum diterapkan)");
    throw e;
  }
};

async function kotak(env, req, url, kini, a) {
  const q = url.searchParams, jenis = q.get("jenis") || "", status = q.get("status") || "", kursor = q.get("kursor") || "0";
  if (jenis && !JENIS.includes(jenis)) return gagal(400, "jenis tidak dikenal");
  if (status && !BANTUAN.includes(status)) return gagal(400, "status tidak dikenal");
  if (!/^\d{1,5}$/.test(kursor)) return gagal(400, "kursor tidak sah");
  const rs = await H.alunKotak(env, {tingkat: a.tingkat === "prov" ? "prov" : "kab", provs: provsAkun(a), kab4s: daftarKab4(a)}, {jenis, status, belum: q.get("belum_dijawab") === "1", kursor: +kursor}, kini);
  return json({utas: rs.slice(0, 20).map(r => ({id: r.id, jenis: r.jenis, judul: r.judul, bencana: r.bencana, prov: r.prov, prov_nama: PROV[r.prov] || null, kab: r.kab, bantuan: r.bantuan,
    balasan: r.balasan_n, dibuat: r.dibuat, dijawab_resmi: !!r.resmi, tidak_valid: !!r.tidak_valid})), berikut: rs.length > 20 ? String(+kursor + 20) : null, bisa_ubah_status: JENIS_UBAH_STATUS.includes(a.jenis)});
}

async function rincian(env, req, url, kini, a, id) {
  const u = await H.alunUtasDalam(env, id); if (!u || !dalam(a, u)) return NO();
  const bs = await H.alunBalasDaftar(env, id), [lm, rw, td] = [await H.alunLembagaBaca(env, bs.map(r => r.id)), await H.alunRiwayatBaca(env, id, true), await H.alunTandaBanyak(env, [id])];
  return json({utas: {id: u.id, jenis: u.jenis, judul: u.judul, teks: u.teks, bencana: u.bencana, prov: u.prov, prov_nama: PROV[u.prov] || null, kab: u.kab, lat: u.lat, lon: u.lon, bantuan: u.bantuan, dibuat: u.dibuat},
    balasan: bs.map(r => ({id: r.id, teks: r.teks, nama: tampilNama(r), petugas: !!r.petugas, lembaga: lm.get(r.id) ?? null, dibuat: r.dibuat})), riwayat: rw, tanda: td.get(id) ?? null,
    bisa_ubah_status: JENIS_UBAH_STATUS.includes(a.jenis) && u.jenis === "butuh_bantuan"});
}

async function balas(env, req, url, kini, a, id) {
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  if (typeof b.o.teks !== "string") return gagal(400, "teks wajib");
  const t = bersihTeks(b.o.teks.trim()); if (t.galat) return gagal(400, t.galat);
  if (!t.teks) return gagal(400, "teks kosong");
  const lembaga = namaLembaga(a); if (lembaga.length < 2) return gagal(403, "akun ini belum punya nama lembaga");
  const u = await H.alunUtasDalam(env, id); if (!u || !dalam(a, u)) return NO();
  if (u.balasan_n >= MAKS_BALASAN_UTAS) return gagal(409, "utas ini sudah penuh");
  const l = await laju(env, "alun.akun:" + a.id, "alun.balas_lembaga", [[JAM, BALAS_LEMBAGA_JAM]], kini); if (l) return l;
  const rid = acak(8);
  await H.alunBalasLembaga(env, {rid, utas: id, teks: t.teks, akun: a.id, lembaga, kini});
  return json({ok: true, id: rid}, 201);
}

async function status(env, req, url, kini, a, id) {
  if (!JENIS_UBAH_STATUS.includes(a.jenis)) return gagal(403, "hanya BPBD provinsi, kabupaten, dan kota yang mengubah status kebutuhan");
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  const ke = b.o.status;
  if (!BANTUAN.includes(ke)) return gagal(400, "status harus " + BANTUAN.join(", "));
  let catatan = null;
  if (b.o.catatan != null && b.o.catatan !== "") {
    if (typeof b.o.catatan !== "string" || b.o.catatan.length > MAKS_CATATAN) return gagal(400, `catatan paling banyak ${MAKS_CATATAN} huruf`);
    const c = bersihTeks(b.o.catatan.trim(), MAKS_CATATAN); if (c.galat) return gagal(400, "catatan: " + c.galat); catatan = c.teks || null;
  }
  const u = await H.alunUtasDalam(env, id); if (!u || !dalam(a, u)) return NO();
  if (u.jenis !== "butuh_bantuan") return gagal(400, "status hanya untuk utas butuh_bantuan");
  if (!transisiSah(u.bantuan, ke)) return gagal(409, `status tidak bisa berpindah dari ${u.bantuan} ke ${ke}`);
  if (ke === "selesai" && !ALASAN_TUTUP.includes(b.o.alasan)) return gagal(400, "menutup wajib alasan: " + ALASAN_TUTUP.join(", "));
  const l = await laju(env, "alun.akun:" + a.id, "alun.status", [[JAM, STATUS_JAM]], kini); if (l) return l;
  const ok = await H.alunUbahStatus(env, {utas: id, dari: u.bantuan, ke, pelaku: "instansi", akun: a.id, lembaga: namaLembaga(a) || null, alasan: ke === "selesai" ? b.o.alasan : null, catatan, rw: acak(8), kini});
  return ok ? json({ok: true, bantuan: ke}) : gagal(409, "status sudah berubah; muat ulang");
}

async function tandai(env, req, url, kini, a, id) {
  const b = await bacaBody(req); if (b.galat) return gagal(b.status || 400, b.galat);
  if (!ALASAN_TANDA.includes(b.o.alasan)) return gagal(400, "alasan harus " + ALASAN_TANDA.join(", "));
  const l = await lajuIP(env, req, "alun.tanda", [[JAM, 60]], kini); if (l) return l;
  const u = await H.alunUtasDalam(env, id); if (!u || !dalam(a, u)) return NO();
  if (u.jenis === "pengumuman") return gagal(400, "pengumuman resmi tidak bisa ditandai tidak valid");
  if (!await H.alunTandai(env, {utas: id, alasan: b.o.alasan, akun: a.id, kini, sejak: kini - HARI, maks: TANDA_PER_AKUN_HARI})) {
    return await H.alunTandaHari(env, a.id, kini - HARI) >= TANDA_PER_AKUN_HARI ? gagal(429, "batas tanda tidak valid hari ini tercapai", {"retry-after": "3600"}) : gagal(409, "utas ini sudah ditandai");
  }
  await H.alunCabutTautan(env, id);   // D12: keluar dari pencocok dan rekap saat itu juga; utas tetap tampil
  return json({ok: true});
}

export const RUTE_ALUN_INSTANSI = {
  "GET /api/instansi/alun": nyatakan(kotak),
  "GET /api/instansi/alun/:id": nyatakan(rincian),
  "POST /api/instansi/alun/balas/:id": nyatakan(balas),
  "POST /api/instansi/alun/status/:id": nyatakan(status),
  "POST /api/instansi/alun/tanda/:id": nyatakan(tandai),
};
