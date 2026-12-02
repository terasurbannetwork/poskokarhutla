/* F-A Risiko di Lokasi Saya (paket lapor-prabencana, RENCANA-UJI U1-U3): risikoTitik dan hitungRisiko dijalankan nyata
   dengan pencari desa asli (src/lapor_wilayah.js) di atas data rekaan tests/lapor/fixtures/prabencana/rekaan.mjs. */
import test from "node:test";
import assert from "node:assert/strict";
import "../../src/worker.js";   // worker dulu: modul saling impor (pola tests/lapor/hilang_rute)
import {readFileSync} from "node:fs";
import {buatWilayah} from "../../src/lapor_wilayah.js";
import {risikoTitik, hitungRisiko, kab4, kelasDigit, gunungTerdekat, muatTembolok, BAHAYA_DESA, KOLOM_IRBI} from "../../src/lapor_risiko.js";
import {DATA, DESA_A, DESA_B, DESA_C, muatRekaan, KINI, LEVEL_SEGAR, LEVEL_BASI} from "./fixtures/prabencana/rekaan.mjs";

await import("../../public/bnpb/inarisk_hitung.js");
const IH = globalThis.InariskHitung;

const siapkan = (o = {}) => { const muat = muatRekaan(o.ubah); return {muat, deps: {muat, wilayah: buatWilayah(muat), levelGunung: o.level === null ? null : async () => o.level ?? LEVEL_SEGAR, tindakan: !!o.tindakan}}; };
const kelasDari = (daftar, b) => daftar.find(x => x.bahaya === b)?.kelas;

/* ---------------- U1 ---------------- */
test("U1 titik di dalam desa: desa benar, tepat, kelas dari kolom baseline", async () => {
  const {deps} = siapkan();
  const [kode, r] = await hitungRisiko(deps, {lat: 0.55, lon: 100.01}, KINI);
  assert.equal(kode, 200);
  assert.equal(r.desa.kode, DESA_A); assert.equal(r.tepat, true); assert.equal(r.dari, "lokasi");
  assert.equal(kelasDari(r.desaBahaya, "BNJ"), "tinggi");
  assert.equal(kelasDari(r.desaBahaya, "LSR"), "sedang");
  assert.equal(kelasDari(r.desaBahaya, "KHT"), "rendah");
  assert.equal(r.desaAdaData, true);
});

test("U1 titik di laut dekat pantai (pusat desa terdekat kurang dari 3 km) memakai desa terdekat, tidak tepat", async () => {
  const {deps} = siapkan();
  const [kode, r] = await hitungRisiko(deps, {lat: 0.55, lon: 99.995}, KINI);
  assert.equal(kode, 200);
  assert.equal(r.desa.kode, DESA_A); assert.equal(r.tepat, false);
});

test("U1 titik di luar Indonesia dan di luar semua desa: di_luar_wilayah", async () => {
  const {deps} = siapkan();
  for (const t of [{lat: 35.6, lon: 139.7}, {lat: 1.5, lon: 110}]) {
    const [kode, r] = await hitungRisiko(deps, t, KINI);
    assert.equal(kode, 404); assert.equal(r.galat, "di_luar_wilayah");
  }
  assert.deepEqual(risikoTitik({wilayah: null}, {}), {galat: "di_luar_wilayah"});
});

test("U1 desa tanpa baris kelas: semua hidromet belum terukur, desaAdaData false", async () => {
  const {deps} = siapkan();
  const [kode, r] = await hitungRisiko(deps, {desa: DESA_C}, KINI);
  assert.equal(kode, 200); assert.equal(r.desa.kode, DESA_C); assert.equal(r.dari, "desa");
  assert.equal(r.desaAdaData, false);
  assert.deepEqual(r.desaBahaya.map(x => x.kelas), Array(6).fill("belum_terukur"));
});

test("U1 digit 0 jadi belum terukur, bukan rendah; berkas provinsi hilang juga belum terukur", async () => {
  assert.equal(kelasDigit("302010", 1), "belum_terukur");
  assert.equal(kelasDigit("302010", 4), "rendah");
  assert.equal(kelasDigit("", 0), "belum_terukur");
  assert.equal(kelasDigit("9", 0), "belum_terukur");
  const {deps} = siapkan();
  const [, b] = await hitungRisiko(deps, {desa: DESA_B}, KINI);
  assert.equal(b.desaAdaData, true);
  assert.ok(b.desaBahaya.every(x => x.kelas === "belum_terukur"), "baseline 000000");
  assert.ok(!b.desaBahaya.some(x => x.kelas === "rendah"));
  const s2 = siapkan({ubah: {"/data/kelas_desa/14.json": null}});
  const [k2, r2] = await hitungRisiko(s2.deps, {desa: DESA_A}, KINI);
  assert.equal(k2, 200); assert.ok(r2.desaBahaya.every(x => x.kelas === "belum_terukur"));
});

test("U1 kode kab bertitik dinormalisasi tanpa titik untuk kunci berkas", async () => {
  assert.equal(kab4("11.06"), "1106");
  assert.equal(kab4("14.06"), "1406");
  const {deps} = siapkan();
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  assert.equal(r.desa.kab4, "1406");
  assert.equal(r.desa.kabKode, "14.06"); assert.equal(r.desa.provKode, "14"); assert.equal(r.desa.kab, "Kabupaten Rekaan");
  assert.ok(Math.abs(r.desa.lat - 0.55) < 1e-9 && Math.abs(r.desa.lon - 100.01) < 1e-9, "pusat desa");
  const [, g] = await hitungRisiko(deps, {lat: 0.5512345, lon: 100.0112345}, KINI);
  assert.ok(Math.abs(g.desa.lat - 0.55) < 1e-9 && Math.abs(g.desa.lon - 100.01) < 1e-9, "masukan GPS: yang dikembalikan pusat desa, bukan titik GPS");
});

test("U1 masukan tidak sah ditolak tanpa memuat data", async () => {
  const {deps, muat} = siapkan();
  assert.equal((await hitungRisiko(deps, {desa: "../../rahasia"}, KINI))[0], 400);
  assert.equal((await hitungRisiko(deps, {lat: "x", lon: 100}, KINI))[0], 400);
  assert.equal((await hitungRisiko(deps, {}, KINI))[0], 400);
  assert.equal(muat.dibaca.length, 0);
});

/* ---------------- U2 ---------------- */
test("U2 bagian desa dan bagian IRBI kab terpisah; kelas IRBI sama dengan InariskHitung.kelas", async () => {
  const {deps} = siapkan();
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  assert.deepEqual(r.desaBahaya.map(x => x.bahaya).sort(), [...BAHAYA_DESA].sort());
  assert.deepEqual(r.kabRisiko.map(x => x.bahaya).sort(), [...KOLOM_IRBI].sort());
  const irbi = DATA["/data/inarisk/irbi.json"];
  for (const kol of KOLOM_IRBI) {
    const s = IH.skor(irbi, "1406", 2025, kol), k = s === null ? null : IH.kelas(s, kol, 2025);
    assert.equal(kelasDari(r.kabRisiko, kol), k ? k.toLowerCase() : "belum_terukur", kol);
  }
  assert.equal(kelasDari(r.kabRisiko, "tsunami"), "belum_terukur", "skor kosong bukan rendah");
  assert.equal(r.irbiTahun, 2025);
});

test("U2 urutan tampil: tinggi, sedang, rendah, belum terukur; kelas sama urut BAHAYA", async () => {
  const {deps} = siapkan();
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  assert.deepEqual(r.desaBahaya.map(x => x.bahaya), ["BNJ", "LSR", "KHT", "BDG", "GEL", "KEK"]);
  assert.deepEqual(r.kabRisiko.map(x => x.bahaya), ["gempabumi", "gunungapi", "tsunami"]);
});

test("U2 gunung api: dalam 50 km tampil berlevel, radius kosong ditulis belum tercantum, lebih dari 50 km tidak tampil", async () => {
  const {deps} = siapkan();
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  assert.equal(r.gunungapi.status, "ada");
  assert.equal(r.gunungapi.gunung.nama, "Rekaan Dekat");
  assert.equal(r.gunungapi.gunung.level, 3);
  assert.equal(r.gunungapi.gunung.radiusKm, null);
  assert.match(r.gunungapi.kalimat, /Level III \(Siaga\)/);
  assert.match(r.gunungapi.kalimat, /dari tengah desa/);
  assert.match(r.gunungapi.kalimat, /Radius rekomendasi belum tercantum\./);
  const jauh = gunungTerdekat({lat: 0.55, lon: 100.01}, {gunung: [DATA["/banjir/data/gunungapi_status.json"].gunung[1]]}, LEVEL_SEGAR, KINI, false);
  assert.equal(jauh.status, "tidak_ada"); assert.equal(jauh.gunung, null);
  assert.match(jauh.kalimat, /Tidak ada gunung api dalam 50 km dari lokasi ini/);
  const berradius = gunungTerdekat({lat: 2.9, lon: 100.05}, DATA["/banjir/data/gunungapi_status.json"], LEVEL_SEGAR, KINI, false);
  assert.match(berradius.kalimat, /Level II \(Waspada\).*Radius rekomendasi 5 km\./);
});

test("U2 status gunung api basi (lebih dari 90 menit) atau tidak tersedia ditulis tidak terbaca", async () => {
  for (const level of [LEVEL_BASI, null]) {
    const {deps} = siapkan({level});
    const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
    assert.equal(r.gunungapi.status, "tidak_terbaca");
    assert.equal(r.gunungapi.gunung.level, null);
    assert.match(r.gunungapi.kalimat, /Status gunung api sedang tidak terbaca\./);
  }
  const s = siapkan({ubah: {"/banjir/data/gunungapi_status.json": null}});
  const [, r] = await hitungRisiko(s.deps, {desa: DESA_A}, KINI);
  assert.equal(r.gunungapi.status, "tidak_terbaca");
});

/* ---------------- U3 ---------------- */
test("U3 bendera PI_TINDAKAN mati: tindakan kosong dan edukasi.json tidak dimuat", async () => {
  const {deps, muat} = siapkan({tindakan: false});
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  assert.deepEqual(r.tindakan, []);
  assert.ok(!muat.dibaca.includes("/lapor/edukasi.json"));
});

test("U3 bendera menyala: butir sebelum[] dari topik yang benar beserta sumber topik; bahaya rendah tanpa tindakan", async () => {
  const {deps} = siapkan({tindakan: true});
  const [, r] = await hitungRisiko(deps, {desa: DESA_A}, KINI);
  const ed = DATA["/lapor/edukasi.json"].topik;
  assert.deepEqual(r.tindakan.map(t => t.topik).sort(), ["banjir", "longsor"]);
  const b = r.tindakan.find(t => t.topik === "banjir");
  assert.deepEqual(b.butir, ed[0].sebelum); assert.deepEqual(b.bahaya, ["BNJ"]);
  assert.equal(b.sumber[0].judul, "Buku rekaan banjir");
  assert.ok(!r.tindakan.some(t => t.bahaya.includes("KHT")), "KHT rendah tidak membawa tindakan");
  const tanpaSumber = risikoTitik({wilayah: {kode: DESA_A, kabKode: "14.06", provKode: "14"}, titik: null, dariDesa: true},
    {kelasProv: DATA["/data/kelas_desa/14.json"], tindakan: true, edukasi: {topik: [{id: "banjir", sebelum: ["x"], sumber: []}]}});
  assert.deepEqual(tanpaSumber.tindakan, [], "butir tanpa sumber tidak tampil");
});

/* ---------------- tembolok dan larangan teks ---------------- */
test("tembolok: kelas desa 1 jam, gunung api 10 menit", async () => {
  let t = 0, n = 0; const m = muatTembolok(async () => ++n, () => t);
  await m("/data/kelas_desa/14.json"); await m("/banjir/data/gunungapi_status.json");
  t = 11 * 60e3; await m("/data/kelas_desa/14.json"); await m("/banjir/data/gunungapi_status.json");
  assert.equal(n, 3);
  t = 61 * 60e3; await m("/data/kelas_desa/14.json"); assert.equal(n, 4);
});

test("jawaban tidak mengembalikan koordinat masukan, dan berkas baru bebas kata terlarang", async () => {
  const {deps} = siapkan({tindakan: true});
  const [, r] = await hitungRisiko(deps, {lat: 0.5512345, lon: 100.0112345}, KINI);
  assert.doesNotMatch(JSON.stringify(r), /0\.5512345|100\.0112345/);
  for (const f of ["src/lapor_risiko.js", "public/lapor/risiko.js", "public/lapor/risiko.css"]) {
    const s = readFileSync(new URL(`../../${f}`, import.meta.url), "utf8");
    assert.doesNotMatch(s, /\baman\b|bebas bencana|tidak berisiko|Pantau Bencana/i, f);
  }
});
