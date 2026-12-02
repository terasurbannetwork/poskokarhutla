/* Pos Komando Digital PO-04..08: rute pos, jabatan, periode dan rencana, rapat dan notulen, tugas dan status, sahkan dan baca beku.
   Kontrak: data/kajian-bnpb/pos-komando/DESAIN-TEKNIS.md (Rute), KEPUTUSAN-POSKO (D1-D16, Q bawaan sementara), KEAMANAN-PRIVASI, ALGORITMA.
   TIDAK menyentuh env.DB: SQL ada di bagian Pos komando src/hak.js. Digabung ke RUTE_SIKLUS (src/siklus.js); halaman milik public/siklus (PO-10).
   `oleh` selalu dari sesi (c.h.oleh), tidak pernah dari badan, dan tidak pernah ada di jawaban. Nama orang hanya untuk penulis; Pimpinan melihat peran dan unit saja.
   Pelaku: Super Admin dan Koordalops = po_sahkan (sahkan ROP, tutup pos); Pusdalops dan moderator = po_tulis; Pimpinan = po_baca (bawaan sementara Q3, Q4).
   Akun BPBD belum punya rute (PO-13, bawaan sementara Q14: baca-saja menyusul). Impor: tests harus mengimpor src/worker.js SEBELUM modul ini (siklus.js dan worker.js melingkar). */
import {json, gagal, acak} from "./worker.js";
import {tolak, teks, tglSah} from "./pusdalops_umum.js";
import {laju} from "./bnpb.js";
import {dalamWilayahStaf, wilayahStaf} from "./staf.js";
import {PROV} from "./lapor_wilayah.js";
import * as H from "./hak.js";
import {NO, bodi, masukan, lihat, lihatTulis, polos, kab4Sah, bersihNama} from "./siklus_kejadian.js";
import {JABATAN, JABATAN_ID, SEKSI, TINGKAT, JENIS_RAPAT, STATUS_RAPAT, GESER_RAPAT, JENIS_NOTULEN, STATUS_TUGAS, KOLOM_ROP, BATAS, HARI, HIPOTESIS_JABATAN, AWALAN_KUNCI} from "./po_konst.js";
import {bisaBuka, kejadianTertutup, mulaiPeriode, akhirPeriode, tumpangTindih, periodeBerjalan, periodeBerikut, pemegangTerkini, lewat, sisaJam, labelSisa, hitungPapan, tugasDibawa, notulenBelum, kunciTugas} from "./po_hitung.js";
import {rakitRop, rakitNotulen, bekukan, ketRop, ketNotulen, bacaBeku} from "./pos_komando_beku.js";

const MIGRASI = "Pos Komando belum diaktifkan (migrasi 0194_pos_komando belum diterapkan)";
const RE_KJ = /^KJ-\d{4}-[0-9A-HJKMNP-TV-Z]{8}$/, RE_ID = /^[0-9a-f]{16}$/;
const aman = async f => { try { return await f(); } catch (e) { if (/no such (table|index): (main\.)?(po_|dl_tindak)/i.test(String(e?.message || e))) return gagal(503, MIGRASI); throw e; } };
const tglWib = kini => new Date(kini + 7 * 36e5).toISOString().slice(0, 10);

/* ---------------------------------------------------------------- pelaku dan konteks */
const penulisSah = h => !!(h.sa || h.pd || h.ko || String(h.oleh).startsWith("admin:"));   // moderator (admin:) menulis seperti Pusdalops (T11)
const pelaku = c => (c.h.sa || c.h.ko) ? H.pelakuPoSahkan : penulisSah(c.h) ? H.pelakuPoTulis : H.pelakuPoBaca;
const bolehNama = c => pelaku(c) !== H.pelakuPoBaca;   // Pimpinan: peran dan unit, tanpa nama dan tanpa id orang
const lajuPo = c => laju(c.env, "sk:" + c.h.oleh, "po.tulis", [[BATAS.lajuJendela, BATAS.laju]], c.kini);   // 120 per 10 menit per pengisi (T14)

/* pos + kejadiannya. Baca: di luar lingkup = 404 yang sama dengan tidak ada. Tulis: staf berwilayah di luar provinsinya 403; kejadian digabung atau dibatalkan dan pos tutup 409 */
async function konteks(c, tulis, poskoId = c.p.sid) {
  const pos = await H.poPosById(c.env, H.pelakuPoBaca, poskoId); if (!pos) return {r: NO()};
  const k = await H.skKejadianRingkas(c.env, c.h.pelaku, pos.kejadian_id);
  if (!(tulis ? lihatTulis : lihat)(c, k)) return {r: NO()};
  const prov = pos.prov;
  if (pos.tingkat !== "pusat" && !prov) return {r: NO()};   // fail-closed: pos non-pusat tanpa provinsi tidak dilayani (tulis maupun baca)
  const luar = tulis && (pos.tingkat === "pusat" ? wilayahStaf(c.req).length > 0 : !!prov && !dalamWilayahStaf(c.req, [prov]));
  if (luar) return {r: gagal(403, "pos di luar wilayah akun Anda")};
  if (!tulis && prov && pos.tingkat !== "pusat" && !dalamWilayahStaf(c.req, [prov])) return {r: NO()};
  if (tulis) {
    if (kejadianTertutup(k)) return {r: gagal(409, "kejadian digabung atau dibatalkan; pos hanya bisa dibaca")};
    if (pos.status !== "buka") return {r: gagal(409, "pos sudah ditutup")};
  }
  return {pos, k};
}

/* ---------------------------------------------------------------- validasi */
const tb = (v, nama, maks, min = 0) => { const t = teks(v, nama, maks, min); if (t == null) return t; const b = bersihNama(t, maks); if (b.length < Math.max(min, 1)) tolak(`${nama} ${Math.max(min, 1)}-${maks} karakter setelah dibersihkan`); return b; };
const opsi = (v, nama, maks, min) => v == null || v === "" ? null : tb(v, nama, maks, min);
const idSah = (v, nama) => { if (typeof v !== "string" || !RE_ID.test(v)) tolak(`${nama} bukan id yang sah`); return v; };
const pilih = (v, daftar, nama) => { if (typeof v !== "string" || !daftar.includes(v)) tolak(`${nama} harus salah satu dari: ${daftar.join(", ")}`); return v; };
/* waktu: bilangan ms epoch, "YYYY-MM-DD" (akhir hari 23.59 WIB bila akhirHari, selain itu 00.00 WIB), atau teks tanggal-waktu yang dibaca Date.parse */
function waktuSah(v, nama, kini, {belakang, depan, akhirHari = false}) {
  let t = typeof v === "number" ? v : typeof v === "string" ? (tglSah(v) ? Date.parse(v + (akhirHari ? "T23:59:00+07:00" : "T00:00:00+07:00")) : Date.parse(v)) : NaN;
  if (!Number.isFinite(t)) tolak(`${nama} wajib: YYYY-MM-DD atau tanggal dan jam yang sah`);
  if (t < kini - belakang * HARI || t > kini + depan * HARI) tolak(`${nama} di luar rentang wajar (maks ${belakang} hari ke belakang, ${depan} hari ke depan)`);
  return Math.round(t);
}
/* penanggung atau pemegang: tepat satu dari orang_id (register orang) dan unit_teks (bawaan sementara Q9: unit tanpa orang boleh, tidak membuat baris orang) */
function pihak(b) {
  const o = b.orang_id == null || b.orang_id === "" ? null : idSah(b.orang_id, "orang_id"), u = opsi(b.unit_teks, "unit_teks", 120, 2);
  if ((o == null) === (u == null)) tolak("isi tepat satu: orang_id atau unit_teks");
  return {orangId: o, unitTeks: u};
}
const orangAda = async (c, orangId) => orangId == null || await H.poOrangAda(c.env, H.pelakuPoBaca, orangId);

/* ---------------------------------------------------------------- baca */
const penanggung = (c, orang, nama, unit) => bolehNama(c) ? {nama: nama ?? null, unit_teks: unit ?? null} : {unit_teks: unit ?? null, orang: orang != null};

async function daftarPos(c) {
  return aman(async () => {
    const q = c.url.searchParams.get("kejadian"), w = c.h.wilayah ?? [], p = H.pelakuPoBaca;
    let baris;
    if (q) {
      masukan(() => { if (!RE_KJ.test(q)) tolak("kejadian bukan nomor Buku Besar yang sah"); });
      if (!lihat(c, await H.skKejadianRingkas(c.env, c.h.pelaku, q))) return NO();
      baris = await H.poPosKejadian(c.env, p, q, w);
    } else {   // F-12: pos aktif lintas kejadian
      baris = await H.poPosAktif(c.env, p, w);
      const ks = new Map((await H.skKejadianRingkasBanyak(c.env, c.h.pelaku, [...new Set(baris.map(b => b.kejadian_id))])).map(k => [k.id, k]));
      baris = baris.filter(b => lihat(c, ks.get(b.kejadian_id)));
    }
    return json({baris, boleh: {tulis: pelaku(c) !== p, sahkan: pelaku(c) === H.pelakuPoSahkan}});
  });
}

async function papan(c) {
  return aman(async () => {
    const lb = await laju(c.env, "sk:" + c.h.oleh, "po.baca", [[BATAS.lajuJendela, 300]], c.kini); if (lb) return lb;   // ringan, demi kuota baca D1 (tujuh bacaan per papan)
    const x = await konteks(c, false); if (x.r) return x.r;
    const {pos, k} = x, p = pelaku(c), kini = c.kini, d = await H.poPapan(c.env, p, pos.id);
    const terpotong = d.tugas.length > BATAS.tugas, tugas = d.tugas.slice(0, BATAS.tugas), peg = pemegangTerkini(d.jabatan);
    const pemegang = r => r ? penanggung(c, r.orang_id, r.nama, r.unit_teks) : null;
    const ids = new Set(tugas.map(t => t.id)), gagalIng = (await H.poIngatGagal(c.env)).filter(r => ids.has(String(r).split(".")[0])).length;
    const dibawa = tugasDibawa(d.periode, tugas), rencana = new Map(d.rencana.map(r => [r.periode_id, r])), berjalan = periodeBerjalan(d.periode, kini);
    const hitung = hitungPapan(tugas, peg, kini);
    return json({
      pos: {id: pos.id, tingkat: pos.tingkat, prov: pos.prov, kab4: pos.kab4, nama: pos.nama, status: pos.status, dibuka: pos.dibuka, ditutup: pos.ditutup, catatan_tutup: pos.catatan_tutup},
      kejadian: {id: k.id, fase: k.fase, jenis: k.jenis},
      hipotesis_jabatan: HIPOTESIS_JABATAN,   // bawaan sementara Q2: susunan jabatan hipotesis sampai pemilik menjawab
      struktur: JABATAN.map(j => ({jabatan: j.id, label: j.label, kelompok: j.kelompok, terisi: !!peg[j.id], pemegang: pemegang(peg[j.id]), mulai: peg[j.id]?.mulai ?? null})),
      riwayat_jabatan: d.riwayat.map(r => ({jabatan: r.jabatan, mulai: r.mulai, pemegang: pemegang(r)})),
      periode: d.periode.map(r => ({...r, berjalan: r.id === berjalan?.id, rencana: rencana.get(r.id) ?? null, tugas_dibawa: dibawa[r.id] ?? []})),
      periode_berikut: periodeBerikut(d.periode),
      rapat: d.rapat.map(r => ({...r, notulen_belum: notulenBelum(r, r.notulen_beku != null, kini)})),
      tugas: tugas.map(t => ({id: t.id, periode_id: t.periode_id, rapat_id: t.rapat_id, seksi: t.seksi, judul: t.judul, tenggat: t.tenggat, status: t.status, catatan: t.catatan, status_waktu: t.status_waktu,
        penanggung: penanggung(c, t.orang_id, t.nama, t.unit_teks), lewat: lewat(t, kini), sisa: labelSisa(t.tenggat, kini), sisa_jam: sisaJam(t.tenggat, kini), tanpa_pengingat: !!t.tanpa_ingat, pengingat_terkirim: t.ingat_n})),
      terpotong,
      papan: hitung,
      pengingat: {gagal_24_jam: gagalIng},   // wa_antre dibersihkan 24 jam sesudah selesai, jadi jendela ini
      beku: d.beku,
      boleh: {tulis: p !== H.pelakuPoBaca, sahkan: p === H.pelakuPoSahkan}});
  });
}

async function lihatRapat(c) {
  return aman(async () => {
    const rapat = await H.poRapatById(c.env, H.pelakuPoBaca, c.p.sid); if (!rapat) return NO();
    const x = await konteks(c, false, rapat.posko_id); if (x.r) return x.r;
    const p = pelaku(c), [peserta, notulen] = await Promise.all([H.poPesertaDaftar(c.env, p, rapat.id), H.poNotulenDaftar(c.env, p, rapat.id)]);
    return json({rapat: {...rapat, notulen_belum: notulenBelum(rapat, rapat.notulen_beku != null, c.kini)},
      peserta: peserta.map(s => ({id: s.id, hadir: s.hadir, ...penanggung(c, s.orang_id, s.nama, s.unit_teks)})), notulen});
  });
}

async function riwayatTugas(c) {
  return aman(async () => {
    const t = await H.poTugasById(c.env, H.pelakuPoBaca, c.p.sid); if (!t) return NO();
    const x = await konteks(c, false, t.posko_id); if (x.r) return x.r;
    return json((await H.poTugasRiwayat(c.env, pelaku(c), t.kunci)).map(({waktu, status, catatan, langkah}) => ({waktu, status, catatan, langkah})));   // tanpa oleh
  });
}

async function lihatBeku(c) {
  return aman(async () => {
    const fmt = c.url.searchParams.get("fmt") ?? "json";
    masukan(() => pilih(fmt, ["json", "html"], "fmt"));
    const row = await H.poBekuById(c.env, H.pelakuPoBaca, Number(c.p.n)); if (!row?.posko_id) return NO();
    const x = await konteks(c, false, row.posko_id); if (x.r) return x.r;
    return bacaBeku(c.env, row, fmt, bolehNama(c));
  });
}

/* ---------------------------------------------------------------- tulis: pos dan jabatan */
async function bukaPos(c) {
  const b = await bodi(c, 4096);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => ({id: typeof b.kejadian_id === "string" && RE_KJ.test(b.kejadian_id) ? b.kejadian_id : tolak("kejadian_id bukan nomor Buku Besar yang sah"), tingkat: pilih(b.tingkat, TINGKAT, "tingkat"), nama: tb(b.nama, "nama", 120, 3),
    kab4: b.kab4 == null || b.kab4 === "" ? null : kab4Sah(b.kab4), prov: b.prov == null || b.prov === "" ? null : typeof b.prov === "string" && Object.hasOwn(PROV, b.prov) ? b.prov : tolak("prov bukan kode provinsi yang dikenal")}));
  masukan(() => {
    if (v.tingkat === "pusat") { v.prov = null; v.kab4 = null; }
    else if (v.tingkat === "provinsi") { if (!v.prov) tolak("prov wajib untuk tingkat provinsi"); v.kab4 = null; }
    else if (v.tingkat === "kabkota") { if (!v.kab4) tolak("kab4 wajib untuk tingkat kabkota"); v.prov = v.kab4.slice(0, 2); }
    else { if (!v.kab4 && !v.prov) tolak("prov atau kab4 wajib untuk Pos Lapangan"); if (v.kab4) v.prov = v.kab4.slice(0, 2); }
    if (v.kab4 && b.prov && b.prov !== v.kab4.slice(0, 2)) tolak("prov tidak sama dengan awalan kab4");
  });
  const k = await H.skKejadianRingkas(c.env, c.h.pelaku, v.id);
  if (!lihatTulis(c, k)) return NO();
  if (v.tingkat === "pusat" ? wilayahStaf(c.req).length > 0 : !dalamWilayahStaf(c.req, [v.prov])) return gagal(403, "wilayah di luar wilayah akun Anda");
  if (kejadianTertutup(k)) return gagal(409, "kejadian digabung atau dibatalkan tidak diberi pos komando");
  if (!bisaBuka(k)) return gagal(409, "pos komando hanya dibuka untuk kejadian berfase terverifikasi, tanggap, atau transisi");
  const lj = await lajuPo(c); if (lj) return lj;
  return aman(async () => {
    const id = acak(8);
    return await H.poPosBaru(c.env, H.pelakuPoTulis, {id, kejadianId: v.id, tingkat: v.tingkat, prov: v.prov, kab4: v.kab4, nama: v.nama, oleh: c.h.oleh, dummy: k.dummy}, c.kini)
      ? json({ok: true, id}, 201) : gagal(409, "pos tidak dapat dibuka (fase kejadian berubah atau sudah ada 20 pos)");
  });
}

async function tutupPos(c) {
  const b = await bodi(c, 2048);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); if (b.paksa != null && typeof b.paksa !== "boolean") tolak("paksa harus true atau false"); });
  return aman(async () => {
    const x = await konteks(c, true); if (x.r) return x.r;
    const terbuka = await H.poTugasTerbukaN(c.env, H.pelakuPoBaca, x.pos.id), paksa = b.paksa === true;
    const catatan = masukan(() => paksa && terbuka && b.catatan == null ? tolak("tutup paksa wajib catatan 10-300 karakter") : opsi(b.catatan, "catatan", 300, paksa && terbuka ? 10 : 1));
    if (terbuka && !paksa) return gagal(409, `masih ada ${terbuka} tugas terbuka; selesaikan dengan catatan penutup, atau tutup paksa dengan catatan`);
    const lj = await lajuPo(c); if (lj) return lj;
    return await H.poPosTutup(c.env, H.pelakuPoSahkan, {id: x.pos.id, oleh: c.h.oleh, catatan: catatan ? (terbuka ? `paksa: ${catatan}` : catatan).slice(0, 300) : null, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, terbuka_saat_tutup: terbuka}) : gagal(409, "pos sudah ditutup");
  });
}

async function pasangJabatan(c) {
  const b = await bodi(c, 2048);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => ({jabatan: pilih(b.jabatan, JABATAN_ID, "jabatan"), ...pihak(b)}));
  return aman(async () => {
    const x = await konteks(c, true); if (x.r) return x.r;
    if (!await orangAda(c, v.orangId)) return gagal(400, "orang tidak ditemukan atau tidak aktif di register");
    const lj = await lajuPo(c); if (lj) return lj;
    return await H.poJabatanBaru(c.env, pelaku(c), {id: x.pos.id, jabatan: v.jabatan, orangId: v.orangId, unitTeks: v.unitTeks, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true}, 201) : gagal(409, "jabatan tidak dapat dipasang (pos ditutup atau orang tidak aktif)");
  });
}

/* ---------------------------------------------------------------- tulis: periode dan rencana */
async function buatPeriode(c) {
  const b = await bodi(c, 2048);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  return aman(async () => {
    const x = await konteks(c, true); if (x.r) return x.r;
    const ada = await H.poPeriodeDaftar(c.env, H.pelakuPoBaca, x.pos.id), usul = periodeBerikut(ada);
    const v = masukan(() => {
      let mulai;
      if (b.tanggal != null) mulai = tglSah(b.tanggal) ? mulaiPeriode(b.tanggal) : tolak("tanggal harus YYYY-MM-DD yang sah");
      else mulai = usul ? usul.mulai : mulaiPeriode(tglWib(c.kini));   // usulan berikutnya = akhir periode terakhir; belum ada periode: hari ini
      if (Math.abs(mulai - c.kini) > 60 * HARI) tolak("tanggal di luar rentang wajar (maks 60 hari dari hari ini)");
      return {mulai, akhir: akhirPeriode(mulai), sitrep: b.sitrep_ref == null || b.sitrep_ref === "" ? null : idSah(b.sitrep_ref, "sitrep_ref")};
    });
    if (tumpangTindih(ada, v.mulai, v.akhir)) return gagal(409, "periode tumpang tindih dengan periode lain di pos ini");
    if (v.sitrep) { const d = await H.pbDokById(c.env, H.pelakuPbBaca, v.sitrep); if (!d || d.status !== "beku") return gagal(400, "sitrep_ref harus menunjuk laporan situasi beku"); }
    const lj = await lajuPo(c); if (lj) return lj;
    const periodeId = acak(8);
    return await H.poPeriodeBaru(c.env, pelaku(c), {id: x.pos.id, periodeId, mulai: v.mulai, akhir: v.akhir, sitrepRef: v.sitrep, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, id: periodeId, mulai: v.mulai, akhir: v.akhir}, 201) : gagal(409, "periode tidak dapat dibuat (tumpang tindih, pos ditutup, atau sudah 99 periode)");
  });
}

async function periodeKonteks(c, tulis) {
  const pr = await H.poPeriodeById(c.env, H.pelakuPoBaca, c.p.sid); if (!pr) return {r: NO()};
  const x = await konteks(c, tulis, pr.posko_id); return x.r ? x : {...x, pr};
}
async function tutupPeriode(c) {
  const b = await bodi(c, 1024);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  return aman(async () => {
    const x = await periodeKonteks(c, true); if (x.r) return x.r;
    const lj = await lajuPo(c); if (lj) return lj;
    return await H.poPeriodeTutup(c.env, pelaku(c), {id: x.pos.id, periodeId: x.pr.id, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini) ? json({ok: true}) : gagal(409, "periode sudah ditutup");
  });
}

async function simpanRencana(c) {
  const b = await bodi(c, 16384);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); if (!KOLOM_ROP.some(n => Object.hasOwn(b, n))) tolak(`isi salah satu dari: ${KOLOM_ROP.join(", ")}`); });
  const v = masukan(() => Object.fromEntries(KOLOM_ROP.filter(n => Object.hasOwn(b, n)).map(n => [n, tb(b[n], n, BATAS.rop) ?? ""])));
  return aman(async () => {
    const x = await periodeKonteks(c, true); if (x.r) return x.r;
    if (x.pr.status === "ditutup") return gagal(409, "periode sudah ditutup");
    const lama = await H.poRencanaPeriode(c.env, H.pelakuPoBaca, x.pr.id), isi = {sasaran: "", strategi: "", keselamatan: "", sumber_daya: "", ...lama, ...v};   // yang tidak dikirim tetap
    const lj = await lajuPo(c); if (lj) return lj;
    return await H.poRencanaSimpan(c.env, pelaku(c), {id: x.pos.id, periodeId: x.pr.id, sasaran: isi.sasaran, strategi: isi.strategi, keselamatan: isi.keselamatan, sumber_daya: isi.sumber_daya, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, status: x.pr.status}) : gagal(409, "rencana tidak dapat disimpan");
  });
}

/* sahkan ROP (Koordalops atau Super Admin, bawaan sementara Q4): komandan wajib terisi (ALUR 2.3); sahkan ulang = versi baru, versi lama utuh */
async function sahkanRop(c) {
  const b = await bodi(c, 1024);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  return aman(async () => {
    const x = await periodeKonteks(c, true); if (x.r) return x.r;
    if (x.pr.status === "ditutup") return gagal(409, "periode sudah ditutup");
    const p = H.pelakuPoSahkan;
    if (!pemegangTerkini(await H.poJabatanTerkini(c.env, p, x.pos.id)).komandan) return gagal(409, "jabatan komandan belum diisi; ROP tidak bisa disahkan");
    const lj = await lajuPo(c); if (lj) return lj;
    return bekukan(c, p, {jenis: "rop", refId: x.pr.id, pos: x.pos, isi: await rakitRop(c.env, p, x.pos, x.pr), ket: ketRop(x.pr), periodeId: x.pr.id, dummy: x.k.dummy});
  });
}

/* ---------------------------------------------------------------- tulis: rapat dan notulen */
async function buatRapat(c) {
  const b = await bodi(c, 4096);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => ({jenis: pilih(b.jenis, JENIS_RAPAT, "jenis"), judul: tb(b.judul, "judul", 120, 3), tempat: tb(b.tempat, "tempat", 120), jadwal: waktuSah(b.jadwal, "jadwal", c.kini, {belakang: 30, depan: 365}),
    periodeId: b.periode_id == null || b.periode_id === "" ? null : idSah(b.periode_id, "periode_id")}));
  return aman(async () => {
    const x = await konteks(c, true); if (x.r) return x.r;
    const lj = await lajuPo(c); if (lj) return lj;
    const rapatId = acak(8);
    return await H.poRapatBaru(c.env, pelaku(c), {id: x.pos.id, rapatId, periodeId: v.periodeId, jenis: v.jenis, judul: v.judul, jadwal: v.jadwal, tempat: v.tempat, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, id: rapatId}, 201) : gagal(409, "rapat tidak dapat dibuat (pos ditutup, periode bukan milik pos ini, atau sudah 200 rapat)");
  });
}

async function rapatKonteks(c, tulis) {
  const r = await H.poRapatById(c.env, H.pelakuPoBaca, c.p.sid); if (!r) return {r: NO()};
  const x = await konteks(c, tulis, r.posko_id); return x.r ? x : {...x, rapat: r};
}
async function geserRapat(c) {
  const b = await bodi(c, 2048);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => {
    const ke = pilih(b.status, STATUS_RAPAT, "status");
    if (b.hadir != null && (ke !== "selesai" || !Array.isArray(b.hadir) || b.hadir.length > BATAS.peserta || !b.hadir.every(n => Number.isInteger(n) && n > 0))) tolak("hadir hanya bersama status selesai: larik id peserta");
    return {ke, hadir: b.hadir ?? null};
  });
  return aman(async () => {
    const x = await rapatKonteks(c, true); if (x.r) return x.r;
    if (!GESER_RAPAT[x.rapat.status].includes(v.ke)) return gagal(409, `rapat ${x.rapat.status} tidak bisa menjadi ${v.ke}`);
    const lj = await lajuPo(c); if (lj) return lj;
    return await H.poRapatGeser(c.env, pelaku(c), {id: x.pos.id, rapatId: x.rapat.id, dari: x.rapat.status, ke: v.ke, hadir: v.hadir, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, status: v.ke}) : gagal(409, "status rapat berubah bersamaan; muat ulang");
  });
}

async function tambahPeserta(c) {
  const b = await bodi(c, 8192);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const daftar = masukan(() => { const a = Array.isArray(b.peserta) ? b.peserta : [b]; if (!a.length || a.length > 20) tolak("peserta 1-20"); return a.map(o => { if (!polos(o)) tolak("peserta harus objek"); return pihak(o); }); });
  return aman(async () => {
    const x = await rapatKonteks(c, true); if (x.r) return x.r;
    for (const s of daftar) if (!await orangAda(c, s.orangId)) return gagal(400, "orang tidak ditemukan atau tidak aktif di register");
    const lj = await lajuPo(c); if (lj) return lj;
    let n = 0;
    for (const s of daftar) if (await H.poPesertaBaru(c.env, pelaku(c), {id: x.pos.id, rapatId: x.rapat.id, orangId: s.orangId, unitTeks: s.unitTeks, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)) n++;
    return n ? json({ok: true, ditambah: n, dilewati: daftar.length - n}, 201) : gagal(409, "peserta tidak ditambah (rapat batal atau sudah penuh, atau orang itu sudah terdaftar)");
  });
}

/* tugas: validasi bersama rute tugas dan butir notulen jenis tugas */
function validasiTugas(b, kini) {
  if (!polos(b)) tolak("tugas harus objek");
  return {seksi: pilih(b.seksi, SEKSI, "seksi"), judul: tb(b.judul, "judul", 160, 3), tenggat: waktuSah(b.tenggat, "tenggat", kini, {belakang: 1, depan: BATAS.hari_tenggat_maks, akhirHari: true}), ...pihak(b),
    periodeId: b.periode_id == null || b.periode_id === "" ? null : idSah(b.periode_id, "periode_id")};
}
const tugasObj = (v, pos, k, rapatId, oleh) => { const id = acak(8); return {id, poskoId: pos.id, periodeId: v.periodeId, rapatId, seksi: v.seksi, judul: v.judul, tenggat: v.tenggat, orangId: v.orangId, unitTeks: v.unitTeks, kunci: kunciTugas(pos.kejadian_id, id), oleh, dummy: k.dummy}; };

async function tambahNotulen(c) {
  const b = await bodi(c, 8192);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => {
    const jenis = pilih(b.jenis, JENIS_NOTULEN, "jenis"), mengganti = b.mengganti == null ? null : Number.isInteger(b.mengganti) && b.mengganti > 0 ? b.mengganti : tolak("mengganti harus id butir");
    if ((jenis === "koreksi") !== (mengganti != null)) tolak("butir koreksi wajib menunjuk butir yang diganti, dan hanya butir koreksi");
    if (b.tugas != null && jenis !== "tugas") tolak("tugas hanya untuk butir jenis tugas");
    return {jenis, mengganti, teks: tb(b.teks, "teks", 400, 3), tugas: b.tugas == null ? null : validasiTugas(b.tugas, c.kini)};
  });
  return aman(async () => {
    const x = await rapatKonteks(c, true); if (x.r) return x.r;
    if (v.tugas && !await orangAda(c, v.tugas.orangId)) return gagal(400, "orang tidak ditemukan atau tidak aktif di register");
    const lj = await lajuPo(c); if (lj) return lj;
    const tugas = v.tugas ? tugasObj(v.tugas, x.pos, x.k, x.rapat.id, c.h.oleh) : null;
    return await H.poNotulenBaru(c.env, pelaku(c), {poskoId: x.pos.id, rapatId: x.rapat.id, jenis: v.jenis, teks: v.teks, mengganti: v.mengganti, tugas, oleh: c.h.oleh, dummy: x.k.dummy}, c.kini)
      ? json({ok: true, tugas_id: tugas?.id ?? null}, 201) : gagal(409, "butir tidak tersimpan (rapat batal, butir yang diganti bukan milik rapat ini, tugas tak dapat dibuat, atau sudah 200 butir)");
  });
}

async function bekukanNotulen(c) {
  const b = await bodi(c, 1024);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  return aman(async () => {
    const x = await rapatKonteks(c, true); if (x.r) return x.r;
    if (x.rapat.status !== "selesai") return gagal(409, "notulen dibekukan hanya sesudah rapat berstatus selesai");
    const p = pelaku(c), lj = await lajuPo(c); if (lj) return lj;
    return bekukan(c, p, {jenis: "notulen", refId: x.rapat.id, pos: x.pos, isi: await rakitNotulen(c.env, p, x.pos, x.rapat), ket: ketNotulen(x.rapat), dummy: x.k.dummy});
  });
}

/* ---------------------------------------------------------------- tulis: tugas dan status */
async function buatTugas(c) {
  const b = await bodi(c, 4096);
  const v = masukan(() => ({...validasiTugas(b, c.kini), rapatId: b.rapat_id == null || b.rapat_id === "" ? null : idSah(b.rapat_id, "rapat_id")}));
  return aman(async () => {
    const x = await konteks(c, true); if (x.r) return x.r;
    if (!await orangAda(c, v.orangId)) return gagal(400, "orang tidak ditemukan atau tidak aktif di register");
    const lj = await lajuPo(c); if (lj) return lj;
    const t = tugasObj(v, x.pos, x.k, v.rapatId, c.h.oleh);
    return await H.poTugasBaru(c.env, pelaku(c), t, c.kini)
      ? json({ok: true, id: t.id}, 201) : gagal(409, "tugas tidak dapat dibuat (pos ditutup, periode ditutup atau bukan milik pos ini, atau sudah 500 tugas)");
  });
}

async function ubahStatus(c) {
  const b = await bodi(c, 2048);
  masukan(() => { if (!polos(b)) tolak("badan harus objek"); });
  const v = masukan(() => { const status = pilih(b.status, STATUS_TUGAS, "status"); return {status, catatan: status === "selesai" ? tb(b.catatan, "catatan", 300, 20) : opsi(b.catatan, "catatan", 300, 1)}; });   // selesai wajib catatan penutup 20-300
  return aman(async () => {
    const t = await H.poTugasById(c.env, H.pelakuPoBaca, c.p.sid); if (!t) return NO();
    const x = await konteks(c, true, t.posko_id); if (x.r) return x.r;
    if (!t.kunci.startsWith(AWALAN_KUNCI)) return NO();
    const lj = await lajuPo(c); if (lj) return lj;
    await H.poTugasStatus(c.env, pelaku(c), {kunci: t.kunci, status: v.status, catatan: v.catatan, judul: t.judul, oleh: c.h.oleh}, c.kini);
    return json({ok: true, status: v.status}, 201);
  });
}

const PO = ["PO"], KO = ["KO"], STAF = ["STAF"];
export const RUTE_POS_KOMANDO = {
  "GET /api/siklus/posko": {izin: STAF, f: daftarPos},
  "GET /api/siklus/posko/:sid": {izin: STAF, f: papan},
  "POST /api/siklus/posko": {izin: PO, f: bukaPos},
  "POST /api/siklus/posko/:sid/tutup": {izin: KO, f: tutupPos},
  "POST /api/siklus/posko/:sid/jabatan": {izin: PO, f: pasangJabatan},
  "POST /api/siklus/posko/:sid/periode": {izin: PO, f: buatPeriode},
  "POST /api/siklus/posko/periode/:sid/rencana": {izin: PO, f: simpanRencana},
  "POST /api/siklus/posko/periode/:sid/tutup": {izin: PO, f: tutupPeriode},
  "POST /api/siklus/posko/periode/:sid/sahkan": {izin: KO, f: sahkanRop},
  "POST /api/siklus/posko/:sid/rapat": {izin: PO, f: buatRapat},
  "GET /api/siklus/posko/rapat/:sid": {izin: STAF, f: lihatRapat},
  "POST /api/siklus/posko/rapat/:sid/status": {izin: PO, f: geserRapat},
  "POST /api/siklus/posko/rapat/:sid/peserta": {izin: PO, f: tambahPeserta},
  "POST /api/siklus/posko/rapat/:sid/notulen": {izin: PO, f: tambahNotulen},
  "POST /api/siklus/posko/rapat/:sid/bekukan": {izin: PO, f: bekukanNotulen},
  "POST /api/siklus/posko/:sid/tugas": {izin: PO, f: buatTugas},
  "POST /api/siklus/posko/tugas/:sid/status": {izin: PO, f: ubahStatus},
  "GET /api/siklus/posko/tugas/:sid/riwayat": {izin: STAF, f: riwayatTugas},
  "GET /api/siklus/posko/beku/:n": {izin: STAF, f: lihatBeku},
};
