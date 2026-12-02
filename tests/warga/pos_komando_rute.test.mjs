/* Pos Komando PO-04..09 (RENCANA-UJI T3 sampai T15, T17 sampai T19): rute di src/pos_komando.js dengan worker.js utuh di Miniflare, D1 dan R2 sungguhan, migrasi apa adanya. Tanpa mock.
   Fixture tanpa nama dan nomor nyata. Jalankan: node --test tests/warga/pos_komando_rute.test.mjs */
import {test as uji} from "node:test";
import assert from "node:assert/strict";
import {mulai, kjAcak, id16} from "./_siklus.mjs";
import {sha256, MOD2} from "./_bnpb.mjs";
import {pengingatPosko} from "../../src/pos_komando_ingat.js";
import {dlTindakTerkini} from "../../src/hak.js";

const U = await mulai("uji-po-rute", {r2: true});
const {DB, api, GET, POST, n, mf} = U;
const R2 = await mf.getR2Bucket("MEDIA");
const [PD, KO, PM] = [await U.staf("Pd Po", ["pusdalops"]), await U.staf("Ko Po", ["koordalops"]), await U.staf("Pm Po", ["pimpinan"])];
const PDW = await U.staf("Pd Wilayah Po", ["pusdalops"], ["11"]);
const BP = await U.bp(), {SA, MOD, TAMU} = U;
const T0 = Date.parse("2026-03-02T05:00:00+07:00"), HARI = 864e5;
const hariWib = d => new Date(Date.now() + 7 * 36e5 + d * HARI).toISOString().slice(0, 10);
const kj = async (fase = "tanggap", kab = "3201") => {
  const id = kjAcak();
  await DB.prepare("INSERT INTO sk_kejadian (id, jenis, nama, kab4, mulai, fase, fase_diubah, asal, dibuat, diubah, oleh) VALUES (?, 'banjir', 'Banjir uji pos', ?, '2026-03-02', ?, ?, 'manual', ?, ?, 'uji')").bind(id, kab, fase, T0, T0, T0).run();
  await DB.prepare("INSERT INTO sk_kejadian_kab (kejadian_id, kab4, mulai, dibuat) VALUES (?, ?, '2026-03-02', ?)").bind(id, kab, T0).run();
  return id;
};
const gabung = async id => DB.prepare("UPDATE sk_kejadian SET fase = 'digabung', ke = ? WHERE id = ?").bind(await kj("tanggap"), id).run();
let nOrang = 0;
const orang = async (o = {}) => {
  const id = id16(), wa = o.wa === undefined ? `6280000${String(++nOrang).padStart(5, "0")}` : o.wa;
  await DB.prepare("INSERT INTO orang (id, jenis, nama, wa, status, wajah_status, dibuat, diubah, dummy) VALUES (?, 'relawan', ?, ?, 'aktif', 'belum', ?, ?, 0)").bind(id, o.nama ?? `Orang Uji ${nOrang}`, wa, T0, T0).run();
  if (o.setuju) await DB.prepare("INSERT INTO orang_setuju (id, orang_id, versi_teks, setuju, waktu) VALUES (?, ?, 'v1', 1, ?)").bind(id16(), id, T0).run();
  return {id, wa};
};
const buka = async (kejadian, a = KO, o = {}) => POST(a, "/posko", {kejadian_id: kejadian, tingkat: "kabkota", kab4: "3201", nama: "Pos Komando Uji", ...o});
const pos = async (fase = "tanggap") => { const k = await kj(fase), r = await buka(k); assert.equal(r.s, 201, r.t); return {k, id: r.j.id}; };
const periode = async (pid, a = KO, b = {}) => { const r = await POST(a, `/posko/${pid}/periode`, b); assert.equal(r.s, 201, r.t); return r.j.id; };
const komandan = async pid => assert.equal((await POST(KO, `/posko/${pid}/jabatan`, {jabatan: "komandan", unit_teks: "BPBD Uji"})).s, 201);
const TUGAS = (o = {}) => ({seksi: "operasi", judul: "Siapkan dapur umum untuk pengungsi", tenggat: hariWib(3), unit_teks: "Unit Operasi Uji", ...o});

uji("T3 T11 T12 buka pos: fase sah, peran sah, oleh dari sesi, tidak membuat atau mengubah kejadian", async () => {
  const k = await kj("terverifikasi"), sebelum = {fase: (await DB.prepare("SELECT fase FROM sk_kejadian WHERE id = ?").bind(k).first()).fase};
  assert.equal((await buka(k, TAMU)).s, 401);
  for (const a of [PM, BP]) assert.equal((await buka(k, a)).s, 403, "pimpinan dan BPBD tidak menulis");
  const r = await buka(k, PD, {oleh: "staf:palsu", nama: "<b>Pos Komando Uji</b>"}); assert.equal(r.s, 201, r.t);
  const baris = await DB.prepare("SELECT oleh, nama, kejadian_id, tingkat, prov, kab4 FROM po_posko WHERE id = ?").bind(r.j.id).first();
  assert.match(baris.oleh, /^staf:[0-9a-f]{16}$/, "oleh dari sesi, bukan badan"); assert.doesNotMatch(baris.nama, /[<>]/); assert.equal(baris.prov, "32"); assert.equal(baris.kab4, "3201");
  assert.equal((await buka(k, MOD)).s, 201, "moderator menulis"); assert.equal((await buka(k, SA)).s, 201);
  for (const f of ["terdeteksi", "selesai", "dibatalkan"]) assert.equal((await buka(await kj(f))).s, 409, f);
  const g = await kj("tanggap"); await gabung(g); assert.equal((await buka(g)).s, 409, "digabung");
  assert.equal((await DB.prepare("SELECT fase FROM sk_kejadian WHERE id = ?").bind(k).first()).fase, sebelum.fase, "fase tidak berubah");
  assert.equal((await buka("KJ-2026-ILOUILOU")).s, 400); assert.equal((await buka(kjAcak(2030))).s, 404);
  assert.equal((await buka(k, KO, {tingkat: "kabkota", kab4: undefined})).s, 400, "kabkota wajib kab4");
  assert.equal((await buka(k, KO, {nama: "Hubungi 0812-3456-7890 segera"})).s, 400, "T13 nomor telepon ditolak");
  assert.equal((await buka(k, KO, {nama: "Pos a@b.id"})).s, 400, "T13 surel ditolak");
  assert.equal(await n("po_posko", `kejadian_id = '${k}'`), 3);
  assert.equal(await n("sk_jejak", `obyek = 'pos_komando' AND aksi = 'buka'`) >= 3, true);
});

uji("T11 hak per peran: baca pimpinan boleh, tamu 401, BPBD 403 (belum ada rute BPBD), wilayah staf dicek, sahkan hanya Koordalops dan Super Admin", async () => {
  const {id} = await pos();
  assert.equal((await GET(PM, `/posko/${id}`)).s, 200); assert.equal((await GET(TAMU, `/posko/${id}`)).s, 401); assert.equal((await GET(BP, `/posko/${id}`)).s, 403);
  assert.equal((await GET(PDW, `/posko/${id}`)).s, 404, "staf wilayah lain: sama dengan tidak ada");
  assert.equal((await POST(PDW, `/posko/${id}/jabatan`, {jabatan: "komandan", unit_teks: "BPBD Uji"})).s, 403, "tulis di luar provinsi 403");
  assert.equal((await POST(PM, `/posko/${id}/jabatan`, {jabatan: "komandan", unit_teks: "BPBD Uji"})).s, 403);
  await komandan(id);
  const p = await periode(id);
  for (const a of [PD, PM, MOD]) assert.equal((await POST(a, `/posko/periode/${p}/sahkan`, {})).s, 403, "hanya Koordalops dan Super Admin");
  assert.equal((await POST(PD, `/posko/${id}/tutup`, {paksa: true, catatan: "tutup paksa uji"})).s, 403);
  assert.equal((await POST(SA, `/posko/periode/${p}/sahkan`, {})).s, 201);
  assert.equal((await POST(KO, `/posko/${id}/jabatan`, {jabatan: "komandan", unit_teks: "BPBD Uji"}, {"x-pb": ""})).s, 403, "tanpa x-pb");
  const luar = await GET(PDW, "/posko"); assert.equal(luar.s, 200); assert.ok(!luar.j.baris.some(b => b.id === id), "daftar aktif disaring wilayah");
  assert.ok((await GET(PD, "/posko")).j.baris.some(b => b.id === id), "daftar aktif lintas kejadian memuat pos terbuka");
});

uji("T4 jabatan: serah terima menambah baris, yang terbaru berlaku, tanpa baris = belum diisi, Pimpinan tanpa nama", async () => {
  const {id} = await pos(), o = await orang({nama: "Rahasia Satu"}), o2 = await orang({nama: "Rahasia Dua"});
  let g = await GET(KO, `/posko/${id}`); assert.equal(g.j.struktur.length, 8); assert.ok(g.j.struktur.every(s => !s.terisi && s.pemegang === null)); assert.equal(g.j.hipotesis_jabatan, true);
  for (const b of [{jabatan: "bupati", unit_teks: "BPBD"}, {jabatan: "komandan"}, {jabatan: "komandan", orang_id: o.id, unit_teks: "BPBD"}, {jabatan: "komandan", orang_id: "0123456789abcdef"}, {jabatan: "komandan", unit_teks: "x"}])
    assert.equal((await POST(KO, `/posko/${id}/jabatan`, b)).s, 400, JSON.stringify(b));
  assert.equal((await POST(KO, `/posko/${id}/jabatan`, {jabatan: "komandan", orang_id: o.id})).s, 201);
  assert.equal((await POST(KO, `/posko/${id}/jabatan`, {jabatan: "komandan", orang_id: o2.id})).s, 201);
  assert.equal(await n("po_penugasan", `posko_id = '${id}'`), 2, "baris lama utuh");
  g = await GET(KO, `/posko/${id}`); const kom = g.j.struktur.find(s => s.jabatan === "komandan");
  assert.deepEqual([kom.terisi, kom.pemegang.nama], [true, "Rahasia Dua"]); assert.equal(g.j.riwayat_jabatan.length, 2);
  assert.equal(g.j.struktur.find(s => s.jabatan === "humas").terisi, false);
  const pm = await GET(PM, `/posko/${id}`); assert.doesNotMatch(pm.t, /Rahasia|"oleh"|staf:|orang_id/, "Pimpinan: peran dan unit saja");
  assert.equal(pm.j.struktur.find(s => s.jabatan === "komandan").terisi, true);
  await assert.rejects(DB.prepare("DELETE FROM po_penugasan").run(), /append-only/);
});

uji("T5 periode: nomor berurutan, usulan berikut tidak tersimpan sebelum disimpan, tumpang tindih 409", async () => {
  const {id} = await pos(), a = await periode(id, KO, {tanggal: hariWib(0)});
  let g = await GET(KO, `/posko/${id}`); assert.equal(g.j.periode.length, 1); assert.equal(g.j.periode[0].nomor, 1);
  const p = g.j.periode[0]; assert.equal(p.akhir - p.mulai, HARI); assert.deepEqual(g.j.periode_berikut, {nomor: 2, mulai: p.akhir, akhir: p.akhir + HARI});
  assert.equal(await n("po_periode", `posko_id = '${id}'`), 1, "usulan tidak disimpan");
  assert.equal((await POST(KO, `/posko/${id}/periode`, {tanggal: hariWib(0)})).s, 409, "tumpang tindih");
  const b = await POST(KO, `/posko/${id}/periode`, {}); assert.equal(b.s, 201, b.t); assert.equal(b.j.mulai, p.akhir, "tanpa tanggal = tepat sesudah periode terakhir");
  assert.equal((await DB.prepare("SELECT nomor FROM po_periode WHERE id = ?").bind(b.j.id).first()).nomor, 2);
  assert.equal((await POST(KO, `/posko/${id}/periode`, {tanggal: "2026-02-30"})).s, 400); assert.equal((await POST(KO, `/posko/${id}/periode`, {tanggal: hariWib(400)})).s, 400);
  assert.equal((await POST(KO, `/posko/${id}/periode`, {sitrep_ref: "0123456789abcdef", tanggal: hariWib(20)})).s, 400, "sitrep_ref harus laporan situasi beku");
  assert.equal((await POST(KO, `/posko/periode/${a}/tutup`, {})).s, 200); assert.equal((await POST(KO, `/posko/periode/${a}/tutup`, {})).s, 409);
});

uji("T6 T7 ROP: tanpa komandan 409, sahkan v1 lalu v2 dengan v1 utuh, segel terverifikasi tanpa isi dan nama, sidik cocok hitung ulang, R2 tidak ditimpa", async () => {
  const {id} = await pos(), p = await periode(id), o = await orang({nama: "Rahasia Komandan"});
  assert.equal((await POST(KO, `/posko/periode/${p}/rencana`, {})).s, 400, "rencana kosong ditolak");
  assert.equal((await POST(KO, `/posko/periode/${p}/rencana`, {sasaran: "Hubungi 0812-3456-7890"})).s, 400, "T13");
  assert.equal((await POST(KO, `/posko/periode/${p}/rencana`, {sasaran: "Evakuasi warga ke titik aman sementara", strategi: "Perahu karet di tiga kecamatan"})).s, 200);
  assert.equal((await POST(KO, `/posko/periode/${p}/rencana`, {keselamatan: "Rompi pelampung wajib"})).s, 200);
  const rn = await DB.prepare("SELECT sasaran, strategi, keselamatan FROM po_rencana WHERE periode_id = ?").bind(p).first();
  assert.deepEqual([rn.sasaran !== "", rn.strategi !== "", rn.keselamatan], [true, true, "Rompi pelampung wajib"], "isian yang tidak dikirim tetap");
  assert.equal((await POST(KO, `/posko/periode/${p}/sahkan`, {})).s, 409, "tanpa komandan");
  assert.equal((await POST(KO, `/posko/${id}/jabatan`, {jabatan: "komandan", orang_id: o.id})).s, 201);
  const v1 = await POST(KO, `/posko/periode/${p}/sahkan`, {}); assert.equal(v1.s, 201, v1.t); assert.equal(v1.j.versi, 1); assert.match(v1.j.segel, /^[0-9A-HJKMNP-TV-Z]{10}$/);
  const b1 = await DB.prepare("SELECT id, sidik, kunci_r2 FROM po_beku WHERE jenis = 'rop' AND ref_id = ? AND versi = 1").bind(p).first();
  const o1 = await R2.get(b1.kunci_r2), teks1 = await o1.text(); assert.equal(sha256(teks1), b1.sidik, "sidik = sha256 teks R2"); assert.match(teks1, /Rahasia Komandan/, "nama hanya di R2 privat (Q5)");
  assert.equal((await DB.prepare("SELECT status FROM po_periode WHERE id = ?").bind(p).first()).status, "disahkan");
  const ip = {"cf-connecting-ip": "203.0.113.50"}, ver = kode => api("GET", "/api/verifikasi/" + kode, undefined, ip);
  const s1 = await ver(v1.j.segel); assert.equal(s1.s, 200, s1.t); assert.equal(s1.j.status, "berlaku"); assert.equal(s1.j.versi, 1);
  assert.doesNotMatch(s1.t, /Rahasia|Evakuasi|Perahu|sasaran|BPBD Uji/, "halaman verifikasi hanya sampul"); assert.match(s1.j.judul, /Rencana operasi Pos Komando/);
  await POST(KO, `/posko/periode/${p}/rencana`, {sasaran: "Evakuasi tahap dua di kecamatan hilir"});
  const v2 = await POST(KO, `/posko/periode/${p}/sahkan`, {}); assert.equal(v2.s, 201, v2.t); assert.equal(v2.j.versi, 2);
  assert.equal(await sha256(await (await R2.get(b1.kunci_r2)).text()), b1.sidik, "v1 utuh di R2"); assert.equal(await n("po_beku", `ref_id = '${p}'`), 2);
  assert.equal((await ver(v1.j.segel)).j.status, "lebih_baru", "segel v1 menunjuk versi lebih baru"); assert.equal((await ver(v2.j.segel)).j.status, "berlaku");
  await R2.put(`posko/rop/${id}/${p}/v3.json`, "yatim");   // pemenang pembekuan ditentukan R2: put kedua = 409, tanpa baris D1
  const k = await POST(KO, `/posko/periode/${p}/sahkan`, {}); assert.equal(k.s, 409, k.t); assert.equal(await n("po_beku", `ref_id = '${p}'`), 2);
  assert.equal((await POST(KO, `/posko/periode/${p}/rencana`, {sasaran: "x1x"})).s, 200, "boleh diubah sesudah disahkan; perubahan = versi baru");
  const bk = await DB.prepare("SELECT id FROM po_beku WHERE ref_id = ? AND versi = 2").bind(p).first();
  const j = await GET(KO, `/posko/beku/${bk.id}`); assert.equal(j.s, 200); assert.equal(j.j.tanpa_nama, false); assert.match(j.t, /Rahasia Komandan/);
  const pm = await GET(PM, `/posko/beku/${bk.id}`); assert.equal(pm.s, 200); assert.equal(pm.j.tanpa_nama, true); assert.doesNotMatch(pm.t, /Rahasia Komandan|nama_orang/);
  const h = await api("GET", `/api/siklus/posko/beku/${bk.id}?fmt=html`, undefined, KO.h); assert.equal(h.s, 200); assert.match(h.h.get("content-type"), /text\/html/); assert.match(h.h.get("content-security-policy"), /sandbox/);
  assert.equal((await GET(KO, `/posko/beku/${bk.id}?fmt=pdf`)).s, 400); assert.equal((await GET(KO, "/posko/beku/999999")).s, 404); assert.equal((await GET(TAMU, `/posko/beku/${bk.id}`)).s, 401);
});

uji("T8 rapat dan notulen: koreksi menunjuk butir lama, bekukan hanya sesudah selesai, notulen belum 24 jam sesudah jadwal, butir tugas membuat tugas", async () => {
  const {id} = await pos(), o = await orang();
  const r = await POST(KO, `/posko/${id}/rapat`, {jenis: "koordinasi", judul: "Rapat koordinasi harian", jadwal: Date.now() + 36e5, tempat: "Ruang Uji"}); assert.equal(r.s, 201, r.t);
  const rid = r.j.id;
  assert.equal((await POST(KO, `/posko/${id}/rapat`, {jenis: "pesta", judul: "Rapat salah jenis", jadwal: Date.now()})).s, 400);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/peserta`, {peserta: [{unit_teks: "Dinas Sosial Uji"}, {orang_id: o.id}]})).s, 201);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/peserta`, {orang_id: o.id})).s, 409, "orang yang sama tidak dobel");
  assert.equal((await POST(KO, `/posko/rapat/${rid}/peserta`, {orang_id: "0123456789abcdef"})).s, 400);
  const b1 = await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "bahasan", teks: "Debit sungai naik di hulu"}); assert.equal(b1.s, 201, b1.t);
  const no1 = (await DB.prepare("SELECT id FROM po_notulen WHERE rapat_id = ?").bind(rid).first()).id;
  assert.equal((await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "koreksi", teks: "Koreksi tanpa penunjuk"})).s, 400);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "bahasan", teks: "Bukan koreksi", mengganti: no1})).s, 400);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "koreksi", teks: "Menggantikan butir orang lain", mengganti: 9999})).s, 409, "butir lain rapat");
  assert.equal((await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "koreksi", teks: "Debit sungai naik di tengah, bukan hulu", mengganti: no1})).s, 201);
  assert.equal((await DB.prepare("SELECT teks FROM po_notulen WHERE id = ?").bind(no1).first()).teks, "Debit sungai naik di hulu", "butir lama tidak berubah");
  const bt = await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "tugas", teks: "Siapkan perahu tambahan", tugas: TUGAS({seksi: "logistik", judul: "Siapkan perahu tambahan"})}); assert.equal(bt.s, 201, bt.t);
  assert.match((await DB.prepare("SELECT kunci FROM po_tugas WHERE id = ?").bind(bt.j.tugas_id).first()).kunci, /^komando\|KJ-\d{4}-[0-9A-HJKMNP-TV-Z]{8}\|[0-9a-f]{16}$/);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/notulen`, {jenis: "bahasan", teks: "Tugas ada tapi jenis salah", tugas: TUGAS()})).s, 400);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/bekukan`, {})).s, 409, "belum selesai");
  assert.equal((await POST(KO, `/posko/rapat/${rid}/status`, {status: "selesai", hadir: [1, "x"]})).s, 400);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/status`, {status: "selesai", hadir: [(await DB.prepare("SELECT id FROM po_peserta WHERE rapat_id = ? ORDER BY id").bind(rid).first()).id]})).s, 200);
  assert.deepEqual((await DB.prepare("SELECT hadir FROM po_peserta WHERE rapat_id = ? ORDER BY id").bind(rid).all()).results.map(x => x.hadir), [1, 0]);
  assert.equal((await POST(KO, `/posko/rapat/${rid}/status`, {status: "berlangsung"})).s, 409, "selesai tidak mundur");
  const z = await POST(KO, `/posko/rapat/${rid}/bekukan`, {}); assert.equal(z.s, 201, z.t); assert.equal(z.j.versi, 1); assert.match(z.j.segel, /^[0-9A-HJKMNP-TV-Z]{10}$/);
  const d = await GET(KO, `/posko/rapat/${rid}`); assert.equal(d.s, 200); assert.equal(d.j.notulen.length, 3); assert.equal(d.j.rapat.notulen_beku, 1); assert.equal(d.j.rapat.notulen_belum, false);
  const lama = id16(); await DB.prepare("INSERT INTO po_rapat (id, posko_id, jenis, judul, jadwal, status, dibuat, oleh) VALUES (?, ?, 'evaluasi', 'Rapat lampau uji', ?, 'selesai', ?, 'staf:x')").bind(lama, id, Date.now() - 2 * HARI, Date.now()).run();
  const g = await GET(KO, `/posko/${id}`); assert.equal(g.j.rapat.find(x => x.id === lama).notulen_belum, true); assert.equal(g.j.rapat.find(x => x.id === rid).notulen_belum, false);
  const batal = (await POST(KO, `/posko/${id}/rapat`, {jenis: "lain", judul: "Rapat yang dibatalkan", jadwal: Date.now() + 36e5})).j.id;
  assert.equal((await POST(KO, `/posko/rapat/${batal}/status`, {status: "batal"})).s, 200); assert.equal((await POST(KO, `/posko/rapat/${batal}/notulen`, {jenis: "bahasan", teks: "Tidak boleh masuk"})).s, 409);
});

uji("T9 T18 T19 tugas: kunci komando valid, status satu batch dengan riwayat, selesai wajib catatan, tugas terbuka dibawa sebagai tautan, kosong bukan nol", async () => {
  const {id, k} = await pos();
  let g = await GET(PM, `/posko/${id}`); assert.equal(g.j.papan.total.ringkas, "belum ada tugas"); assert.equal(g.j.papan.total.semua, 0); assert.equal(g.j.papan.seksi.humas.jabatan_belum_diisi, true);
  const p1 = await periode(id, KO, {tanggal: hariWib(0)}), p2 = await periode(id, KO, {});
  for (const b of [TUGAS({seksi: "bupati"}), TUGAS({judul: "x"}), TUGAS({tenggat: "kemarin"}), TUGAS({tenggat: hariWib(400)}), TUGAS({unit_teks: undefined}), TUGAS({judul: "Hubungi 0812-3456-7890 hari ini"}), TUGAS({periode_id: id16()}), TUGAS({rapat_id: id16()})])
    assert.notEqual((await POST(KO, `/posko/${id}/tugas`, b)).s, 201, JSON.stringify(b).slice(0, 80));
  assert.equal(await n("po_tugas", `posko_id = '${id}'`), 0, "tak satu pun tugas buruk tersimpan");
  const t = await POST(KO, `/posko/${id}/tugas`, TUGAS({periode_id: p1})); assert.equal(t.s, 201, t.t);
  const kunci = `komando|${k}|${t.j.id}`;
  assert.equal(await n("dl_tindak", `kunci = '${kunci}' AND status = 'belum'`), 1); assert.equal(await n("dl_tindak_log", `kunci = '${kunci}' AND langkah IS NOT NULL`), 1);
  const S = b => POST(PD, `/posko/tugas/${t.j.id}/status`, b);
  assert.equal((await S({status: "selesai"})).s, 400); assert.equal((await S({status: "selesai", catatan: "pendek"})).s, 400); assert.equal((await S({status: "ngawur"})).s, 400);
  assert.equal((await S({status: "proses", catatan: "Sedang dikerjakan tim"})).s, 201);
  assert.equal((await POST(PM, `/posko/tugas/${t.j.id}/status`, {status: "proses"})).s, 403);
  g = await GET(KO, `/posko/${id}`);
  const tg = g.j.tugas[0]; assert.equal(tg.status, "proses"); assert.deepEqual(g.j.periode.find(x => x.id === p2).tugas_dibawa, [t.j.id], "dibawa sebagai tautan"); assert.equal(tg.periode_id, p1, "periode tugas tidak diubah");
  assert.equal(await n("dl_tindak", `kunci = '${kunci}'`), 1, "status tetap satu baris");
  assert.equal(g.j.papan.total.ringkas, "0 dari 1 selesai"); assert.equal(g.j.papan.seksi.humas.ringkas, "belum ada tugas");
  assert.equal((await S({status: "selesai", catatan: "Dapur umum berdiri dan melayani tiga posko"})).s, 201);
  g = await GET(KO, `/posko/${id}`); assert.deepEqual(g.j.periode.find(x => x.id === p2).tugas_dibawa, [], "selesai tidak dibawa"); assert.equal(g.j.papan.total.ringkas, "1 dari 1 selesai");
  const rw = await GET(PM, `/posko/tugas/${t.j.id}/riwayat`); assert.equal(rw.s, 200); assert.equal(rw.j.length, 3); assert.deepEqual(rw.j.map(x => x.status), ["selesai", "proses", "belum"]); assert.doesNotMatch(rw.t, /"oleh"|staf:/);
  assert.equal((await GET(PDW, `/posko/tugas/${t.j.id}/riwayat`)).s, 404);
});

uji("T10 daftar Dalops tidak memuat kunci komando dan 2000 baris banjir tetap termuat; rute Dalops tetap menolak kunci komando", async () => {
  const {id, k} = await pos(), now = Date.now();
  await DB.prepare("WITH RECURSIVE c(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM c WHERE i < 2000) INSERT INTO dl_tindak (kunci, status, catatan, oleh, waktu) SELECT 'banjir|11|Kab Uji ' || i || '|posko', 'belum', NULL, 'staf:x', ?1 + i FROM c").bind(now - 10 * 60e3).run();
  for (let i = 0; i < 3; i++) assert.equal((await POST(KO, `/posko/${id}/tugas`, TUGAS({judul: `Tugas komando nomor ${i}`}))).s, 201);
  await DB.prepare("UPDATE dl_tindak SET waktu = ?1 + 5000000 WHERE kunci LIKE 'komando|%'").bind(now).run();   // lebih baru dari semua baris banjir
  const baris = await dlTindakTerkini({DB}, now - 60 * HARI);
  assert.equal(baris.length, 2000, "LIMIT 2000 tidak termakan kunci komando"); assert.ok(baris.every(b => b.kunci.startsWith("banjir|")));
  const d = await api("GET", "/api/dalops/tindak", undefined, MOD2); assert.equal(d.s, 200, d.t); assert.ok(!d.t.includes("komando|")); assert.equal(d.j.butir.length, 2000);
  const kunci = `komando|${k}|${id16()}`;
  assert.equal((await api("POST", "/api/dalops/tindak", {kunci, status: "proses"}, MOD2)).s, 400, "Dalops menolak kunci komando");
  assert.equal((await api("POST", "/api/dalops/tindak", {kunci: "banjir|11|Kab Uji 7|posko", status: "proses"}, MOD2)).s, 201, "kunci banjir seperti sebelumnya");
});

uji("T11 tutup pos: tugas terbuka menahan, tutup paksa wajib catatan, pos tutup dan kejadian digabung tidak bisa ditulis tetapi terbaca", async () => {
  const {id, k} = await pos();
  assert.equal((await POST(KO, `/posko/${id}/tugas`, TUGAS())).s, 201);
  assert.equal((await POST(KO, `/posko/${id}/tutup`, {})).s, 409); assert.equal((await POST(KO, `/posko/${id}/tutup`, {paksa: true})).s, 400); assert.equal((await POST(KO, `/posko/${id}/tutup`, {paksa: true, catatan: "pendek"})).s, 400);
  assert.equal((await POST(KO, `/posko/${id}/tutup`, {paksa: true, catatan: "Pos digabung ke pos provinsi"})).s, 200);
  const baris = await DB.prepare("SELECT status, ditutup, catatan_tutup FROM po_posko WHERE id = ?").bind(id).first(); assert.equal(baris.status, "tutup"); assert.ok(baris.ditutup); assert.match(baris.catatan_tutup, /^paksa: /);
  assert.equal((await POST(KO, `/posko/${id}/tutup`, {paksa: true, catatan: "tutup lagi tidak boleh"})).s, 409);
  assert.equal((await POST(KO, `/posko/${id}/tugas`, TUGAS())).s, 409); assert.equal((await POST(KO, `/posko/${id}/periode`, {})).s, 409); assert.equal((await GET(KO, `/posko/${id}`)).s, 200);
  const q = await pos(); await gabung(q.k);
  assert.equal((await POST(KO, `/posko/${q.id}/tugas`, TUGAS())).s, 409); assert.equal((await GET(KO, `/posko/${q.id}`)).s, 200);
  const e = await pos(); assert.equal((await POST(KO, `/posko/${e.id}/tutup`, {})).s, 200, "tanpa tugas terbuka boleh tutup tanpa catatan");
});

uji("T14 batas laju: tulis ke-121 dalam 10 menit 429", async () => {
  const {id} = await pos("terverifikasi");
  const a = await U.staf("Pd Laju Po", ["pusdalops"]);
  assert.equal((await POST(a, `/posko/${id}/jabatan`, {jabatan: "humas", unit_teks: "Humas Uji"})).s, 201);
  const oleh = (await DB.prepare("SELECT oleh FROM po_penugasan ORDER BY id DESC LIMIT 1").first()).oleh;
  await DB.prepare("WITH RECURSIVE c(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM c WHERE i < 119) INSERT INTO laju_bnpb (kunci, aksi, waktu) SELECT ?1, 'po.tulis', ?2 FROM c").bind("sk:" + oleh, Date.now()).run();
  const r = await POST(a, `/posko/${id}/jabatan`, {jabatan: "humas", unit_teks: "Humas Uji Dua"}); assert.equal(r.s, 429, r.t);
  assert.equal(await n("po_penugasan", `posko_id = '${id}'`), 1, "yang ke-121 tidak tersimpan");
  assert.equal((await POST(KO, `/posko/${id}/jabatan`, {jabatan: "humas", unit_teks: "Humas Uji Tiga"})).s, 201, "pengisi lain tidak terdampak");
});

uji("T15 pengingat: H-1 dan lewat, satu pesan per orang per jam, batas 3 per tugas, tanpa persetujuan tidak dikirimi, isi tanpa nama", async () => {
  const {id} = await pos(), A = await orang({nama: "Rahasia Penanggung", setuju: true}), B = await orang({nama: "Tanpa Setuju"}), C = await orang({wa: null, setuju: true});
  const buat = async (o, judul) => { const r = await POST(KO, `/posko/${id}/tugas`, TUGAS({judul, orang_id: o.id, unit_teks: undefined})); assert.equal(r.s, 201, r.t); return r.j.id; };
  const KINI = Date.parse("2026-12-02T07:10:00+07:00"), ta1 = await buat(A, "Siapkan dapur umum tahap satu"), ta2 = await buat(A, "Siapkan dapur umum tahap dua"), tb = await buat(B, "Tugas tanpa persetujuan"), tc = await buat(C, "Tugas tanpa nomor"), ts = await buat(A, "Tugas yang sudah selesai");
  await DB.prepare("UPDATE po_tugas SET tenggat = ?1 WHERE id IN (?2, ?3, ?4, ?5)").bind(KINI + 10 * 36e5, ta1, tb, tc, ts).run();
  await DB.prepare("UPDATE po_tugas SET tenggat = ?1 WHERE id = ?2").bind(KINI + 12 * 36e5, ta2).run();
  assert.equal((await POST(PD, `/posko/tugas/${ts}/status`, {status: "selesai", catatan: "Sudah selesai dikerjakan semuanya"})).s, 201);
  const papan = await GET(KO, `/posko/${id}`), per = Object.fromEntries(papan.j.tugas.map(t => [t.id, t.tanpa_pengingat])); assert.deepEqual([per[ta1], per[tb], per[tc]], [false, true, true], "papan menandai tanpa pengingat");
  const antre = () => DB.prepare("SELECT tujuan, pesan, jenis, rujukan, status FROM wa_antre WHERE jenis = 'posko_tenggat' ORDER BY dibuat, id").all().then(r => r.results), env = {DB};
  assert.deepEqual(await pengingatPosko(env, Date.parse("2026-12-02T12:10:00+07:00")), {lewat: true}, "di luar jam pengingat: tanpa kueri");
  assert.equal((await antre()).length, 0);
  const h1 = await pengingatPosko(env, KINI); assert.equal(h1.kirim, 1, JSON.stringify(h1)); const [m1] = await antre();
  assert.equal(m1.tujuan, A.wa); assert.equal(m1.status, "antre"); assert.ok(m1.rujukan.length <= 40 && m1.rujukan.startsWith(ta1)); assert.match(m1.pesan, /^Pengingat tugas Pos Komando: Siapkan dapur umum tahap satu, tenggat 2026-12-02 17\.10 WIB\. Ada 1 tugas terbuka lain\.$/);
  assert.doesNotMatch(m1.pesan, /Rahasia|Penanggung|Orang Uji|\d{9,}/, "tanpa nama dan nomor");
  assert.equal((await pengingatPosko(env, KINI)).kirim ?? 0, 0, "jalan dua kali tidak menggandakan"); assert.equal((await antre()).length, 1);
  assert.equal((await pengingatPosko(env, KINI + 8 * 36e5)).kirim, 1, "jendela 15.10 WIB"); assert.equal((await antre()).length, 2);
  assert.match((await antre())[1].pesan, /tahap dua/, "yang paling jarang diingatkan didahulukan");
  for (const j of [24, 32, 48]) await pengingatPosko(env, KINI + j * 36e5);
  assert.equal((await antre()).length, 5, "5 pesan: dua tugas bergilir");
  await pengingatPosko(env, KINI + 56 * 36e5); await pengingatPosko(env, KINI + 72 * 36e5); await pengingatPosko(env, KINI + 80 * 36e5);
  const semua = await antre(), n1 = (await DB.prepare("SELECT id, ingat_n FROM po_tugas WHERE id IN (?, ?) ORDER BY id").bind(ta1, ta2).all()).results;
  assert.equal(semua.length, 6, "batas 3 per tugas: dua tugas, enam pesan, tidak lebih"); assert.ok(n1.every(x => x.ingat_n === 3), JSON.stringify(n1));
  assert.ok(semua.every(m => m.tujuan === A.wa), "hanya penanggung bersetuju yang dikirimi");
  const stat = (await DB.prepare("SELECT ingat_n FROM po_tugas WHERE id IN (?, ?, ?)").bind(tb, tc, ts).all()).results; assert.ok(stat.every(x => x.ingat_n === 0));
});

uji("T17 tabel belum ada: rute menjawab 503 berpesan migrasi", async () => {
  const L = await mulai("uji-po-tanpa-migrasi", {r2: true, sampai: "0194_"}), staf = await L.staf("Pd Tanpa Po", ["pusdalops"]);
  const r = await L.GET(staf, "/posko"); assert.equal(r.s, 503, r.t); assert.match(r.j.galat ?? r.t, /migrasi|0194/);
  assert.equal((await L.GET(staf, `/posko/${id16()}`)).s, 503);
});

uji("T6 batch D1 gagal bukan UNIQUE: objek R2 baru dibuang, percobaan kedua membekukan versi yang sama", async () => {
  const {id} = await pos(), p = await periode(id); await komandan(id);
  await DB.prepare("CREATE TRIGGER uji_po_gagal BEFORE INSERT ON po_beku BEGIN SELECT RAISE(ABORT, 'gagal buatan uji'); END").run();
  try { assert.equal((await POST(KO, `/posko/periode/${p}/sahkan`, {})).s, 500); } finally { await DB.prepare("DROP TRIGGER uji_po_gagal").run(); }
  assert.equal(await n("po_beku", `ref_id = '${p}'`), 0); assert.equal(await R2.head(`posko/rop/${id}/${p}/v1.json`), null, "yatim dibuang");
  const r = await POST(KO, `/posko/periode/${p}/sahkan`, {}); assert.equal(r.s, 201, r.t); assert.equal(r.j.versi, 1);
});

uji("T11 papan: batas laju baca 300 per 10 menit per pengisi", async () => {
  const {id} = await pos(), a = await U.staf("Pd Baca Po", ["pusdalops"]);
  assert.equal((await GET(a, `/posko/${id}`)).s, 200);
  const oleh = (await DB.prepare("SELECT oleh FROM po_posko WHERE id = ?").bind(id).first()).oleh;
  const w = await mf.getD1Database("DB");   // pengisi a belum menulis: ambil kuncinya dari laju yang baru tercatat
  const kunci = (await w.prepare("SELECT kunci FROM laju_bnpb WHERE aksi = 'po.baca' ORDER BY rowid DESC LIMIT 1").first()).kunci;
  await DB.prepare("WITH RECURSIVE c(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM c WHERE i < 299) INSERT INTO laju_bnpb (kunci, aksi, waktu) SELECT ?1, 'po.baca', ?2 FROM c").bind(kunci, Date.now()).run();
  assert.equal((await GET(a, `/posko/${id}`)).s, 429); assert.equal((await GET(KO, `/posko/${id}`)).s, 200, "pengisi lain tidak terdampak"); assert.ok(oleh);
});

uji("T11 fail-closed: pos non-pusat tanpa provinsi ditolak baca dan tulis", async () => {
  const k = await kj(), id = id16();
  await DB.prepare("INSERT INTO po_posko (id, kejadian_id, tingkat, nama, dibuka, oleh, dibuat, diubah) VALUES (?, ?, 'kabkota', 'Pos tanpa prov', ?, 'staf:x', ?, ?)").bind(id, k, T0, T0, T0).run();
  assert.equal((await GET(KO, `/posko/${id}`)).s, 404); assert.equal((await POST(KO, `/posko/${id}/tugas`, TUGAS())).s, 404);
});
