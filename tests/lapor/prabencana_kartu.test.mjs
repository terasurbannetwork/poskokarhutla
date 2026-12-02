// U13, U14 (data/kajian-bnpb/lapor-prabencana/RENCANA-UJI.md): Kartu Gempa Terbaru F-D, fungsi murni public/lapor/gempa_kartu.js.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import * as K from "../../public/lapor/gempa_kartu.js";

const muat = b => { const c = {console, Math, JSON}; vm.createContext(c); vm.runInContext(fs.readFileSync(b, "utf8"), c); return c; };
const GG = muat("public/gempa/guncangan.js").GempaGuncangan;
const M = GG.pasang(JSON.parse(fs.readFileSync("public/gempa/data/model_guncangan.json", "utf8")));
const KINI = Date.parse("2026-12-02T05:00:00Z");
const jamLalu = j => new Date(KINI - j * 3600e3).toISOString();
const gempa = (x = {}) => ({id: "b:1", waktu: jamLalu(2), lat: -7.5, lon: 107.5, m: 5.6, mtipe: "M", dalam: 10, wilayah: "45 km BaratDaya KAB-GARUT-JABAR",
  prov: "32", kab: "Garut", sumber: "bmkg", tsunami: {kode: 0, teks: "Tidak berpotensi tsunami", usgs: null}, dirasakan: null, mmi_maks: null, shakemap: null, kej: "G0001", ...x});

test("U13: M 7,2 kedalaman 30 km tidak melempar galat lewat jalur ber-lat/lon", () => {
  const g = gempa({m: 7.2, dalam: 30, lat: -8.4, lon: 107.2});
  assert.throws(() => M.mmi(7.2, 40, 30));   // jalur tanpa lat/lon memang melempar: alasan D31
  for (const titik of [{lat: -8.2, lon: 107.3}, {lat: -6.9, lon: 107.6}, {lat: -8.4, lon: 107.2}, {lat: 0.5, lon: 101.4}]) {
    const h = K.perkiraanDiLokasi(M, g, titik);
    assert.ok(h && typeof h.kalimat === "string" && h.kalimat.length, JSON.stringify(h));
    if (!h.diLuar) { assert.ok(h.mmi >= 3 && h.mmi <= 8); assert.ok(h.kalimat.startsWith(`Skala MMI ${K.ROMAWI[h.kelas]}: `)); assert.equal(h.kalimat.slice(h.kalimat.indexOf(": ") + 2), K.KALIMAT_MMI[h.kelas]); }
  }
  // jenis yang dipakai sama dengan tebakJenis ber-lat/lon (pola M.kecamatan)
  const h = K.perkiraanDiLokasi(M, g, {lat: -7.8, lon: 107.4});
  if (!h.diLuar) assert.equal(h.jenis, M.tebakJenis(30, 7.2, -8.4, 107.2));
});

test("U13: MMI di luar 3 sampai 8 dan galat ditulis di luar rentang model", () => {
  const jauh = K.perkiraanDiLokasi(M, gempa({m: 5.0}), {lat: 3.6, lon: 98.7});   // Garut ke Medan: MMI < 3
  assert.equal(jauh.diLuar, true); assert.equal(jauh.kalimat, K.DI_LUAR);
  const dekat = K.perkiraanDiLokasi(M, gempa({m: 8.5, dalam: 10}), {lat: -7.5, lon: 107.5});   // tepat di pusat: MMI > 8
  assert.equal(dekat.diLuar, true);
  assert.equal(K.perkiraanDiLokasi(M, gempa({dalam: null}), {lat: -7.4, lon: 107.4}).diLuar, true);
  assert.equal(K.perkiraanDiLokasi({tebakJenis() { throw new Error("x"); }, mmi: () => 5}, gempa(), {lat: -7.4, lon: 107.4}).diLuar, true);
  assert.equal(K.perkiraanDiLokasi(null, gempa(), {lat: -7.4, lon: 107.4}).diLuar, true);
  for (const k of Object.keys(K.KALIMAT_MMI)) assert.ok(+k >= 3 && +k <= 8);
});

test("U13: kalimat tanpa anjuran tindakan dan tanpa kata terlarang; pil hipotesis berjudul baku", () => {
  const teks = [...Object.values(K.KALIMAT_MMI), K.DI_LUAR, K.JUDUL_HIPOTESIS].join(" ");
  assert.doesNotMatch(teks, /\baman\b|segera|keluar|evakuasi|berlindung|Pantau Bencana/i);
  assert.equal(K.JUDUL_HIPOTESIS, "Perkiraan model guncangan Centurisk97, belum diuji pada laporan Dirasakan BMKG");
  const src = fs.readFileSync("public/lapor/gempa_kartu.js", "utf8");
  assert.doesNotMatch(src, /\baman\b|Pantau Bencana|tidak berpotensi/i);
  assert.match(src, /"Hipotesis"/);
});

test("U14: syarat tampil: BMKG, paling lama 24 jam, M >= 5,0", () => {
  const o = {kini: KINI};
  assert.equal(K.pilihGempa([gempa()], o)?.id, "b:1");
  assert.equal(K.pilihGempa([gempa({m: 5.0})], o)?.id, "b:1");
  assert.equal(K.pilihGempa([gempa({m: 4.9})], o), null);
  assert.equal(K.pilihGempa([gempa({sumber: "usgs"})], o), null);
  assert.equal(K.pilihGempa([gempa({sumber: "gabung"})], o)?.id, "b:1");
  assert.equal(K.pilihGempa([gempa({waktu: jamLalu(25)})], o), null);
  assert.equal(K.pilihGempa([], o), null); assert.equal(K.pilihGempa(undefined, o), null);
  // yang terbaru menang
  assert.equal(K.pilihGempa([gempa({id: "lama", waktu: jamLalu(10)}), gempa({id: "baru", waktu: jamLalu(1)})], o).id, "baru");
});

test("U14: gempa di bawah M 5 tampil bila memicu peringatan BMKG di kab pengguna", () => {
  const g = gempa({id: "b:9", m: 4.4, mmi_maks: 4, kej: null, lat: -6.6, lon: 106.8, prov: "32", kab: "Bogor"});
  const p = [{kunci: "gempa:q123,-7,107:waspada", jenis: "gempa", sumber: "BMKG", prov: "32", kab: "Bogor", lat: -6.6, lon: 106.8}];
  const kab = K.kabDariDesa({kode: "32.01.01.2001", kab: "Bogor", provKode: "32"});
  assert.deepEqual(kab, {prov: "32", nama: "Bogor"});
  assert.equal(K.pilihGempa([g], {kini: KINI, kab, peringatan: p})?.id, "b:9");
  assert.equal(K.pilihGempa([g], {kini: KINI, kab: {prov: "32", nama: "Kota Bogor"}, peringatan: p}), null);   // kab lain
  assert.equal(K.pilihGempa([g], {kini: KINI, kab: null, peringatan: p}), null);
  assert.equal(K.pilihGempa([g], {kini: KINI, kab, peringatan: [{...p[0], sumber: "Deteksi Centurisk97"}]}), null);   // USGS bukan BMKG
  // cocok lewat kode kejadian G
  const gk = gempa({m: 4.8, kej: "G0042", lat: -6.6, lon: 106.8});
  assert.ok(K.pilihGempa([gk], {kini: KINI, kab, peringatan: [{kunci: "gempa:G0042:waspada", jenis: "gempa", sumber: "BMKG", prov: "32", kab: "Bogor", lat: null, lon: null}]}));
  assert.equal(K.kabDariDesa("32.01.01.2001"), null);   // kode saja: tanpa nama kab, cukup syarat M5
});

test("U14: tsunami kosong tidak ditulis; kode 1-3 teks BMKG apa adanya dan tebal", () => {
  assert.equal(K.barisTsunami(gempa({tsunami: {kode: null, teks: "Gempa ini dirasakan untuk diteruskan pada masyarakat", usgs: null}})), null);
  assert.equal(K.barisTsunami(gempa({tsunami: {kode: null, teks: null, usgs: true}})), null);
  assert.equal(K.barisTsunami(gempa({tsunami: {kode: 2, teks: "", usgs: null}})), null);
  assert.equal(K.barisTsunami({}), null);
  assert.deepEqual(K.barisTsunami(gempa({tsunami: {kode: 2, teks: "Berpotensi tsunami (Siaga)", usgs: null}})), {teks: "Berpotensi tsunami (Siaga)", awas: true});
  assert.deepEqual(K.barisTsunami(gempa()), {teks: "Tidak berpotensi tsunami", awas: false});   // teks BMKG, bukan karangan
});

test("format: koma desimal, waktu relatif, desa tersimpan, pusat desa dari geo", () => {
  assert.equal(K.angkaM({m: 5.6}), "M 5,6"); assert.equal(K.angkaM({m: 7}), "M 7,0");
  assert.equal(K.waktuRelatif(jamLalu(2), KINI), "2 jam lalu"); assert.equal(K.waktuRelatif(new Date(KINI - 15 * 60e3).toISOString(), KINI), "15 menit lalu");
  assert.equal(K.waktuRelatif(new Date(KINI - 10e3).toISOString(), KINI), "baru saja");
  assert.equal(K.waktuWib("2026-12-02T05:07:00Z"), "02/12/2026 12.07 WIB");
  assert.equal(K.bacaDesa("32.01.01.2001").kabKode, "32.01");
  assert.equal(K.bacaDesa(JSON.stringify({kode: "32.01.01.2001", lat: -6.5, lon: 106.8})).lat, -6.5);
  assert.equal(K.bacaDesa("bukan"), null); assert.equal(K.bacaDesa(null), null);
  const fc = {features: [{properties: {kd: "32.01.01.2001"}, geometry: {type: "Polygon", coordinates: [[[106, -7], [107, -7], [107, -6], [106, -6], [106, -7]]]}}]};
  assert.deepEqual(K.pusatDesaDariGeo(fc, "32.01.01.2001"), {lat: -6.5, lon: 106.5});
  assert.equal(K.pusatDesaDariGeo(fc, "32.01.01.9999"), null);
  assert.ok(Math.abs(K.jarakKm(0, 0, 0, 1) - 111.2) < 0.2);
});
