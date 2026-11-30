// Cakupan wilayah akun BPBD di /lapor (paket cakupan-wilayah CW-09; RENCANA-UJI UT-3, L-6 bagian yang bisa diuji tanpa peramban).
// Fungsi murni public/lapor/cakupan.js dengan cocok(), cariBatas(), muatBatas() asli dari public/inti/wilayah_bpbd.js, dan gabung() asli dari alun_kabar.js.
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import * as cakupan from "../../public/lapor/cakupan.js";
import {baca, periksa, cocok, cariBatas, kotak, muatBatas, urlBatas, kosong, namaDaerah, belumTermuat} from "../../public/inti/wilayah_bpbd.js";
import {gabung, saring} from "../../public/lapor/alun_kabar.js";

const {saringKabar, saringWarga, saringHariIni, urlHariIni, kabPeringatan} = cakupan;
const akar = new URL("../../", import.meta.url);
const teks = p => readFileSync(new URL(p, akar), "utf8");
const KAB_BOGOR = periksa({tingkat: "kab", prov: "32", kab: "Kabupaten Bogor", label: "BPBD Kabupaten Bogor"});
const PROV_JABAR = periksa({tingkat: "prov", prov: "32", kab: null, label: "BPBD Provinsi Jawa Barat"});

const kabar = {hari: "2026-11-26", kejadian: [
  {id: "banjir|32|Bogor|2026-11-25", jenis: "banjir", kab: "Bogor", prov: "32", kab_kode: "32|Bogor", mulai: "2026-11-25", lap_terakhir: "2026-11-26", status: "berjalan"},
  {id: "banjir|32|Kota Bogor|2026-11-25", jenis: "banjir", kab: "Kota Bogor", prov: "32", kab_kode: "32|Kota Bogor", mulai: "2026-11-25", lap_terakhir: "2026-11-26", status: "berjalan"},
  {id: "longsor|35|Pacitan|2026-11-24", jenis: "longsor", kab: "Pacitan", prov: "35", kab_kode: "35|Pacitan", mulai: "2026-11-24", lap_terakhir: "2026-11-26", status: "berjalan"}]};
const warga = (id, provKode, kab, jenisId = "longsor") => ({id, jenisId, jenis: "Tanah longsor", waktu: "2026-11-26T08:00", ms: 1, lokasi: {provKode, kab}, status: "ditindak"});
const barisWarga = [warga("w1", "32", "Bogor", "banjir"), warga("w2", "32", "Garut"), warga("w3", null, "Bogor"), warga("w4", "", "Bogor"), warga("w5", "35", "Bogor")];

test("tanpa atribut: baca() null dan semua daftar apa adanya (halaman warga tidak berubah)", () => {
  assert.equal(baca({dataset: {}}), null);
  assert.equal(baca({dataset: {bpbdWilayah: "{rusak"}}), null);
  const item = saring(gabung(kabar, barisWarga));
  assert.equal(saringKabar(item, null, cocok), item);
  assert.equal(saringWarga(barisWarga, null, cocok), barisWarga);
  const hi = [{lokasi: {kab: "Bogor"}}];
  assert.equal(saringHariIni(hi, null, cocok), hi);
  assert.equal(urlHariIni(null), "/api/lapor/hari-ini");
});

test("Alun-alun kab Bogor: kabar resmi dan warga hanya Kabupaten Bogor; Kota Bogor dan provinsi lain tidak", () => {
  const item = saringKabar(saring(gabung(kabar, barisWarga)), KAB_BOGOR, cocok);
  const id = item.map(x => x.id);
  assert.ok(id.includes("banjir|32|Bogor|2026-11-25"));
  assert.ok(!id.includes("banjir|32|Kota Bogor|2026-11-25"), "Kota Bogor lolos ke BPBD Kabupaten Bogor");
  assert.ok(!id.some(x => x.startsWith("longsor|35")), "provinsi lain lolos");
  assert.ok(!id.includes("warga|w2"), "kab lain di provinsi sama lolos ke BPBD kab");
  assert.ok(!id.includes("warga|w5"), "nama kab sama di provinsi lain lolos");
});

test("UT-3: klaster warga yang hanya membawa nama kab tanpa provinsi tidak tampil saat tersaring", () => {
  for (const w of [KAB_BOGOR, PROV_JABAR]) {
    const id = saringKabar(saring(gabung(kabar, barisWarga)), w, cocok).map(x => x.id);
    assert.ok(!id.includes("warga|w3") && !id.includes("warga|w4"), `butir tanpa kode provinsi tampil untuk ${w.label}`);
    const g = saringWarga(barisWarga, w, cocok).map(x => x.id);
    assert.ok(!g.includes("w3") && !g.includes("w4"), `baris warga tanpa provKode tampil untuk ${w.label}`);
  }
});

test("BPBD provinsi: semua kab/kota provinsinya, tanpa provinsi lain", () => {
  const id = saringKabar(saring(gabung(kabar, barisWarga)), PROV_JABAR, cocok).map(x => x.id);
  assert.ok(id.includes("banjir|32|Bogor|2026-11-25") && id.includes("banjir|32|Kota Bogor|2026-11-25") && id.includes("warga|w2"));
  assert.ok(!id.some(x => x.startsWith("longsor|35")) && !id.includes("warga|w5"));
  assert.deepEqual(saringWarga(barisWarga, PROV_JABAR, cocok).map(x => x.id), ["w1", "w2"]);
});

test("laporan warga yang menempel ke kejadian resmi ikut kejadiannya, tidak bocor ke daerah lain", () => {
  const item = saringKabar(saring(gabung(kabar, barisWarga)), KAB_BOGOR, cocok);
  const bogor = item.find(x => x.id === "banjir|32|Bogor|2026-11-25");
  assert.deepEqual(bogor.warga.map(g => g.id), ["w1"]);
  assert.ok(item.every(x => x.warga.every(g => g.lokasi.provKode === "32")));
});

test("/lapor/hari-ini: provinsi lewat ?prov= di server, kab/kota dicocokkan di klien", () => {
  assert.equal(urlHariIni(KAB_BOGOR), "/api/lapor/hari-ini?prov=32");
  assert.equal(urlHariIni(PROV_JABAR), "/api/lapor/hari-ini?prov=32");
  const baris = [{id: "a", lokasi: {kab: "Bogor", prov: "Jawa Barat"}}, {id: "b", lokasi: {kab: "Kota Bogor"}}, {id: "c", lokasi: {}}, {id: "d"}];
  assert.deepEqual(saringHariIni(baris, KAB_BOGOR, cocok).map(x => x.id), ["a"]);
  assert.equal(saringHariIni(baris, PROV_JABAR, cocok), baris, "tingkat provinsi: server sudah menyaring");
});

test("teks kosong tersaring menyebut nama daerah, bukan 0", () => {
  assert.equal(kosong(KAB_BOGOR, "kejadian"), "Belum ada kejadian tercatat untuk Kabupaten Bogor");
  assert.equal(namaDaerah(periksa({tingkat: "prov", prov: "32", kab: null})), "daerah ini");
  const t = [kosong(KAB_BOGOR, "kejadian"), kosong(PROV_JABAR, "laporan warga")].join(" ");
  assert.ok(!/\baman\b|·|\b0\b/.test(t));
});

test("batas terbang: provinsi dari properti kode, kab/kota dari nama dengan provinsi akun; tidak ketemu = kosong, tidak menebak", () => {
  assert.equal(urlBatas(PROV_JABAR), "/geo/provinsi.json");
  assert.equal(urlBatas(KAB_BOGOR), "/geo/kabupaten/32.json");
  const kotakFitur = (x, y, p) => ({type: "Feature", properties: p, geometry: {type: "Polygon", coordinates: [[[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1], [x, y]]]}});
  const kabKode = {prov: () => "32"};   // berkas /geo/kabupaten/<prov>.json tanpa kode provinsi: provinsi akun (sama dengan muatBatas)
  assert.deepEqual(kotak(cariBatas(KAB_BOGOR, [kotakFitur(106, -7, {kab: "Bogor"}), kotakFitur(107, -7, {kab: "Kota Bogor"})], kabKode)), [[106, -7], [107, -6]]);
  assert.deepEqual(kotak(cariBatas(PROV_JABAR, [kotakFitur(106, -8, {kode: "32"}), kotakFitur(110, -8, {kode: "33"})])), [[106, -8], [107, -7]]);
  assert.equal(kotak(cariBatas(KAB_BOGOR, [kotakFitur(1, 1, {kab: "Garut"})], kabKode)), null);
});

test("berkas batas nyata lewat muatBatas inti: Kabupaten Bogor dan Jawa Barat ketemu; gagal dimuat = [] (belum termuat, bukan kosong)", async () => {
  const asli = globalThis.fetch;
  globalThis.fetch = async u => { const p = String(u); if (p === "/geo/kabupaten/32.json" || p === "/geo/provinsi.json") return new Response(teks("public" + p)); return new Response("", {status: 404}); };
  try {
    assert.equal((await muatBatas(KAB_BOGOR)).length, 1);
    assert.equal((await muatBatas(PROV_JABAR)).length, 1);
    assert.deepEqual(await muatBatas(periksa({tingkat: "kab", prov: "99", kab: "Entah", label: "BPBD Entah"})), []);
  } finally { globalThis.fetch = asli; }
  assert.equal(belumTermuat(KAB_BOGOR), "Batas Kabupaten Bogor belum termuat, daftar belum bisa disaring");
});

test("Alun-alun Peringatan: kab 4 angka disaring ke provinsi akun, akun kab ke kab-nya, tak ketemu = kosong", () => {
  const status = {kab: {"3201": {nama: "Kab. Bogor"}, "3271": {nama: "Kota Bogor"}, "3205": {nama: "Kab. Garut"}, "3501": {nama: "Kab. Pacitan"}, "32": {nama: "bukan kab"}}};
  assert.equal(kabPeringatan(status, null, cocok), null, "tanpa wilayah: tanpa saringan");
  assert.deepEqual(kabPeringatan(status, PROV_JABAR, cocok).sort(), ["3201", "3205", "3271"]);
  assert.deepEqual(kabPeringatan(status, KAB_BOGOR, cocok), ["3201"], "Kota Bogor lolos ke BPBD Kabupaten Bogor");
  assert.deepEqual(kabPeringatan({kab: {"3201": {}}}, KAB_BOGOR, cocok, {kab: {"3201": {nama: "Bogor"}}}), ["3201"], "nama dari ringkas dipakai");
  const tak = periksa({tingkat: "kab", prov: "32", kab: "Pangandaran", label: "BPBD Kabupaten Pangandaran"});
  assert.deepEqual(kabPeringatan(status, tak, cocok), [], "kode kab tak ketemu: kosong, tidak jatuh ke seluruh provinsi (D16)");
  assert.deepEqual(kabPeringatan({}, KAB_BOGOR, cocok), []);
});

test("kontrak layar: modul wilayah hanya dimuat bila atribut ada, tanpa salinan fungsi inti, klik pil tidak menggambar seketika", () => {
  const lj = teks("public/lapor/lapor.js"), hj = teks("public/lapor/hari-ini.js"), cj = teks("public/lapor/cakupan.js");
  for (const [n, s] of [["lapor.js", lj], ["hari-ini.js", hj]]) {
    assert.ok(!/^import[^\n]*(wilayah_bpbd|cakupan)\.js/m.test(s), `${n} masih mengimpor statis modul wilayah: semua pengunjung mengunduhnya`);
    assert.match(s, /dataset\.bpbdWilayah\s*\?\s*Promise\.all\(\[import\("\/inti\/wilayah_bpbd\.js"\), import\("\/lapor\/cakupan\.js\?v=\d+"\)\]\)/, `${n}: impor dinamis berpagar atribut, wilayah_bpbd.js tanpa ?v= (satu instance)`);
    assert.ok(!/localStorage[^\n]*bpbd|bpbd[^\n]*localStorage/i.test(s), `${n} menyimpan wilayah BPBD di peramban (D7)`);
  }
  assert.match(lj, /saringKabar\(saring\(gabung\(/, "kabar Alun-alun tidak disaring wilayah");
  assert.match(lj, /saringWarga\(alunData, cwAktif\(\)/, "laporan warga (tanpa kabar.json) tidak disaring wilayah");
  assert.match(lj, /const ulang = nas => \{ cwNasional = nas; alunProv = ""; requestAnimationFrame\(\(\) => setTimeout\(/, "klik pil Alun-alun menggambar ulang seketika (INP)");
  assert.match(lj, /kabPeringatan\(dpDok\.status, CW/, "tampilan Peringatan tidak disaring wilayah");
  assert.ok(!/cwPilAlun\.el\.parentNode\.hidden = per/.test(lj), "pil masih disembunyikan di tampilan Peringatan");
  assert.match(hj, /fetch\(urlHariIni\(w\)/);
  assert.match(hj, /saringHariIni\(/);
  for (const f of ["urlBatas", "batasDaerah", "namaDaerah", "kosong", "muatBatas"]) assert.ok(!new RegExp(`export (const|function) ${f}\\b`).test(cj), `cakupan.js menyalin ${f} dari inti`);
  assert.ok(!/cwKosong|cwBaca|batasDaerah/.test(lj + hj), "sisa nama lama salinan cakupan.js");
  for (const h of ["public/lapor/index.html", "public/lapor/hari-ini.html"]) assert.ok(!/\/inti\/wilayah_bpbd\.css/.test(teks(h)), `${h} memuat CSS wilayah untuk semua pengunjung; pil() memasangnya sendiri`);
});
