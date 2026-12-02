/* Pos Komando PO-03 (RENCANA-UJI T20): fungsi murni src/po_hitung.js tanpa D1. Jalankan: node --test tests/warga/pos_komando_hitung.test.mjs */
import {test as uji} from "node:test";
import assert from "node:assert/strict";
import {bisaBuka, kejadianTertutup, mulaiPeriode, akhirPeriode, tumpangTindih, periodeBerikut, periodeBerjalan, pemegangTerkini, lewat, labelSisa, hitungPapan, tugasDibawa, notulenBelum,
  kanonik, sidikHex, kunciTugas, jamIngat, rujukanIngat, pesanIngat, pilihPengingat} from "../../src/po_hitung.js";
import {RE_KUNCI_TUGAS} from "../../src/po_konst.js";

const JAM = 36e5, HARI = 24 * JAM, KINI = Date.parse("2026-12-02T10:00:00+07:00");

uji("T20 fase buka: terverifikasi, tanggap, transisi boleh; lainnya tidak", () => {
  for (const f of ["terverifikasi", "tanggap", "transisi"]) assert.equal(bisaBuka({fase: f}), true, f);
  for (const f of ["terdeteksi", "selesai", "dibatalkan", "digabung"]) assert.equal(bisaBuka({fase: f}), false, f);
  assert.equal(bisaBuka(null), false);
  assert.equal(kejadianTertutup({fase: "digabung"}), true); assert.equal(kejadianTertutup({fase: "selesai"}), false);
});

uji("T20 periode: mulai 07.00 WIB, 24 jam, tumpang tindih, usulan berikut, periode berjalan", () => {
  const m = mulaiPeriode("2026-12-02"); assert.equal(new Date(m).toISOString(), "2026-12-02T00:00:00.000Z");
  assert.equal(akhirPeriode(m) - m, HARI);
  const p = [{id: "a", nomor: 1, mulai: m, akhir: m + HARI}];
  assert.equal(tumpangTindih(p, m + HARI - 1, m + 2 * HARI), true);
  assert.equal(tumpangTindih(p, m + HARI, m + 2 * HARI), false, "bersambung tepat bukan tumpang tindih");
  assert.deepEqual(periodeBerikut(p), {nomor: 2, mulai: m + HARI, akhir: m + 2 * HARI});
  assert.equal(periodeBerikut([]), null);
  assert.equal(periodeBerjalan(p, m + 1)?.id, "a"); assert.equal(periodeBerjalan(p, m + HARI), null);
});

uji("T20 pemegang jabatan: id terbesar menang, tanpa baris = belum diisi", () => {
  const h = pemegangTerkini([{id: 1, jabatan: "komandan", unit_teks: "A"}, {id: 3, jabatan: "komandan", unit_teks: "B"}, {id: 2, jabatan: "humas", unit_teks: "C"}]);
  assert.equal(h.komandan.unit_teks, "B"); assert.equal(h.logistik, undefined);
});

uji("T20 lewat tenggat: dihitung, bukan status; selesai tidak pernah lewat; tanpa baris dl_tindak = belum", () => {
  assert.equal(lewat({tenggat: KINI - 1, status: "belum"}, KINI), true);
  assert.equal(lewat({tenggat: KINI - 1}, KINI), true);
  assert.equal(lewat({tenggat: KINI - 1, status: "selesai"}, KINI), false);
  assert.equal(lewat({tenggat: KINI + 1, status: "proses"}, KINI), false);
  assert.equal(labelSisa(KINI + 5 * JAM, KINI), "5 jam"); assert.equal(labelSisa(KINI - 3 * JAM, KINI), "lewat 3 jam");
});

uji("T19 T20 hitungan papan: kosong tertulis belum ada tugas, bukan nol persen; seksi tanpa pemegang tertanda", () => {
  const kosong = hitungPapan([], {komandan: {}}, KINI);
  assert.equal(kosong.total.ringkas, "belum ada tugas"); assert.equal(kosong.total.semua, 0);
  assert.equal(kosong.seksi.komandan.jabatan_belum_diisi, false); assert.equal(kosong.seksi.humas.jabatan_belum_diisi, true);
  const t = [{seksi: "operasi", status: "selesai", tenggat: KINI - 5}, {seksi: "operasi", status: "belum", tenggat: KINI - 5}, {seksi: "operasi", tenggat: KINI + 5}];
  const h = hitungPapan(t, {}, KINI);
  assert.deepEqual([h.total.semua, h.total.selesai, h.total.terbuka, h.total.lewat], [3, 1, 2, 1]);
  assert.equal(h.seksi.operasi.ringkas, "1 dari 3 selesai"); assert.equal(h.seksi.logistik.ringkas, "belum ada tugas");
});

uji("T18 T20 tugas terbuka dibawa ke periode berikutnya sebagai tautan, selesai tidak", () => {
  const p = [{id: "p1", nomor: 1}, {id: "p2", nomor: 2}], t = [{id: "t1", periode_id: "p1", status: "belum"}, {id: "t2", periode_id: "p1", status: "selesai"}, {id: "t3", periode_id: "p2"}];
  assert.deepEqual(tugasDibawa(p, t), {p2: ["t1"]});
});

uji("T8 T20 notulen belum: 24 jam sesudah jadwal tanpa beku; batal tidak", () => {
  const r = {status: "selesai", jadwal: KINI - HARI - 1};
  assert.equal(notulenBelum(r, false, KINI), true); assert.equal(notulenBelum(r, true, KINI), false);
  assert.equal(notulenBelum({...r, jadwal: KINI - HARI + 1}, false, KINI), false); assert.equal(notulenBelum({...r, status: "batal"}, false, KINI), false);
});

uji("T20 kanonik tetap sama pada urutan kunci berbeda dan sidik stabil", async () => {
  const a = {b: 1, a: {d: [1, {z: 1, y: 2}], c: "x"}}, b = {a: {c: "x", d: [1, {y: 2, z: 1}]}, b: 1};
  assert.equal(kanonik(a), kanonik(b)); assert.equal(kanonik(a), '{"a":{"c":"x","d":[1,{"y":2,"z":1}]},"b":1}');
  assert.equal(await sidikHex(kanonik(a)), await sidikHex(kanonik(b)));
  assert.equal(await sidikHex("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
});

uji("T9 T20 kunci tugas sah mengikuti komando|KJ|id", () => {
  assert.ok(RE_KUNCI_TUGAS.test(kunciTugas("KJ-2026-0000000A", "0123456789abcdef")));
  assert.equal(kunciTugas("KJ-2026-0000000A", "0123456789abcdef").length, 41);
  assert.ok(!RE_KUNCI_TUGAS.test("banjir|11|Pidie|posko"));
});

uji("T15 T20 pilihan pengingat: satu pesan per orang, 3 per tugas, jam lalu, rujukan di bawah 40, pesan tanpa nama", () => {
  assert.equal(jamIngat(Date.parse("2026-12-02T07:10:00+07:00")), true); assert.equal(jamIngat(Date.parse("2026-12-02T15:10:00+07:00")), true); assert.equal(jamIngat(Date.parse("2026-12-02T12:10:00+07:00")), false);
  const k = (id, tujuan, tenggat, n = 0, w = null) => ({tugas_id: id.repeat(16), tujuan, judul: "Siapkan dapur umum untuk pengungsi di lokasi " + id, tenggat, ingat_n: n, ingat_waktu: w});
  const ada = pilihPengingat([k("a", "1", KINI + 5), k("b", "1", KINI + 1), k("c", "2", KINI + 9, 3), k("d", "3", KINI + 9, 0, KINI - 10)], new Set(), KINI);
  assert.equal(ada.length, 1, "orang 1 satu pesan; c sudah 3; d baru diingatkan");
  assert.equal(ada[0].tugas_id, "b".repeat(16), "paling mendesak bila sama sering"); assert.match(ada[0].pesan, /Ada 1 tugas terbuka lain\.$/);
  assert.ok(ada[0].rujukan.length <= 40 && ada[0].rujukan === rujukanIngat("b".repeat(16), KINI));
  assert.equal(pilihPengingat([k("a", "1", KINI)], new Set(["1"]), KINI).length, 0, "sudah dikirimi dalam sejam");
  assert.equal(pilihPengingat([k("a", "1", KINI, 2), k("b", "1", KINI - 99, 0)], new Set(), KINI)[0].tugas_id, "b".repeat(16), "yang paling jarang diingatkan didahulukan");
  assert.doesNotMatch(pesanIngat("Judul uji", KINI, 0), /\d{9,}|@/);
});
