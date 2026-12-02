/* Lapor tanpa sinyal DL3/DL4/DL5: `waktu` dan `ringkasan` dari butir luring sampai ke laporan, dan lacak serta bahan dokumen membawa penanda luring.
   Mesin sungguhan (scripts/lapor/lokal.mjs lewat HTTP, pakai src/lapor_mesin.js). Klien putarUlang belum mengirim dua isian itu; uji menyuntiknya ke pesan pertama
   persis seperti perubahan klien yang diminta (luring_waktu, luring_ringkasan). Jalankan: node --test tests/lapor/luring_isian.test.mjs */
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import http from "node:http";

const RUMAH = fs.mkdtempSync(path.join(os.tmpdir(), "lapor-lri-uji-"));
process.env.HOME = RUMAH; process.argv.push("--tanpa-ai");
const {tanganiLapor} = await import("../../scripts/lapor/lokal.mjs");
const DIR = path.join(RUMAH, ".lapor-lokal"), BERKAS = path.join(DIR, "data.json");
const srv = http.createServer((q, s) => tanganiLapor(q, s, new URL(q.url, "http://x"))).listen(0);
const DASAR = `http://127.0.0.1:${srv.address().port}`;
test.after(() => { srv.close(); fs.rmSync(RUMAH, {recursive: true, force: true}); });

const simpanan = new Map();
Object.assign(globalThis, {
  localStorage: {getItem: k => simpanan.get(k) ?? null, setItem: (k, v) => simpanan.set(k, String(v)), removeItem: k => simpanan.delete(k)},
  document: {getElementById: () => null, body: {prepend() {}}},
  addEventListener() {}, window: {PbAntre: {saluran: () => ({daftar: async () => []}), dengar() {}}},
});
globalThis.dispatchEvent ??= () => true;
Object.defineProperty(globalThis, "navigator", {value: {onLine: true}, configurable: true});
const fetchAsli = globalThis.fetch; let suntik = null;
globalThis.fetch = (u, o) => {
  if (suntik && o?.body) { const b = JSON.parse(o.body); if (b.teks === "darurat") o = {...o, body: JSON.stringify({...b, ...suntik})}; }
  return fetchAsli(new URL(u, DASAR), o);
};
const {putarUlang} = await import("../../public/lapor/luring.js");
const {WAKTU, BATAS} = await import("../../public/inti/luring_spek.js");

const GPS = {lat: -6.2031, lon: 106.9168, akurasi: 15}, JAM = 36e5;
function benih(wa) {
  fs.mkdirSync(DIR, {recursive: true});
  fs.writeFileSync(BERKAS, JSON.stringify({pelapor: {[wa]: {nama: "Uji Luring", peran: "warga", setuju: Date.now()}}, sesi: {}, aktif: {}, urut: {}, kotak: {}}));
  simpanan.set("lapor-wa", JSON.stringify(wa));
}
const sesiTerkirim = nomor => Object.values(JSON.parse(fs.readFileSync(BERKAS, "utf8")).sesi).find(s => s.nomor === nomor);
const kirimButir = async (wa, extra, d = {}) => { benih(wa); suntik = extra; const r = await putarUlang({jenis: "Banjir", korban: "tidak", ...GPS, waktu_klien: Date.now() - JAM / 2, ...d}); suntik = null; assert.equal(r.s, 200, JSON.stringify(r.j)); return sesiTerkirim(r.j.nomor); };
const lacakDari = async s => (await fetchAsli(`${DASAR}/api/lapor/lacak?t=${s.token}`)).json();

test("waktu dan ringkasan luring masuk laporan; waktu laporan tetap jam terima (DL5); angka tidak diurai (DL4)", async () => {
  const [kunci, nama] = WAKTU[1];
  const s = await kirimButir("62812999900051", {luring_waktu: kunci, luring_ringkasan: "Air masuk rumah, 12 orang mengungsi, 3 rumah rusak berat"});
  assert.match(s.isian.waktu.nilai, new RegExp(`^${nama}, dilaporkan `));
  assert.ok(Math.abs(s.isian.waktu.ms - s.terkirim) < 5000, "waktu laporan = jam terima, bukan jam simpan");
  assert.equal(s.isian.kronologi.nilai, "Air masuk rumah, 12 orang mengungsi, 3 rumah rusak berat", "ringkasan dipakai apa adanya");
  for (const n of ["mengungsi_jiwa", "rumah_berat", "meninggal", "luka", "hilang"]) assert.equal(s.isian[n], undefined, `${n} tetap kosong, bukan nol`);
});

test("waktu tak sah dibuang, ringkasan melebihi batas dipangkas, ringkasan kosong tidak disimpan", async () => {
  let s = await kirimButir("62812999900052", {luring_waktu: "bukan_kunci", luring_ringkasan: "a ".repeat(400)});
  assert.match(s.isian.waktu.nilai, /^Sedang berlangsung saat dilaporkan, /, "kunci tak sah: bawaan lama");
  assert.equal(s.isian.kronologi.nilai.length <= BATAS.ringkasan, true);
  assert.ok(s.isian.kronologi.nilai.length > 100);
  s = await kirimButir("62812999900053", {luring_waktu: WAKTU[0][0], luring_ringkasan: "   "});
  assert.equal(s.isian.kronologi, undefined, "kosong tidak disimpan");
  assert.match(s.isian.waktu.nilai, /^Sedang berlangsung, dilaporkan /);
  s = await kirimButir("62812999900054", {luring_waktu: 5, luring_ringkasan: {x: 1}});
  assert.equal(s.isian.kronologi, undefined, "bukan teks: dibuang");
});

test("butir lama tanpa dua isian tetap diterima dan tanpa kronologi", async () => {
  const s = await kirimButir("62812999900055", null);
  assert.equal(s.status, "terkirim");
  assert.equal(s.isian.kronologi, undefined);
  assert.match(s.isian.waktu.nilai, /^Sedang berlangsung saat dilaporkan, /);
});

test("lacak membawa penanda luring dan terlambat hanya untuk laporan luring; bahan dokumen menyebutnya", async () => {
  const {bahanDokumen, lacakTampil} = await import("../../src/lapor_tampil.js");
  const w = Date.now() - 3 * JAM;
  const s = await kirimButir("62812999900056", null, {waktu_klien: w});
  const l = await lacakDari(s);
  assert.deepEqual(l.luring, {simpan: w}); assert.equal(l.terlambat, true);
  assert.equal(JSON.stringify(l).includes("62812999900056"), false, "nomor WA tidak keluar di lacak");
  const dok = bahanDokumen({...s, foto: [], tiket: {riwayat: []}}, {nama: "Uji"}, () => "");
  assert.match(dok.narasi.butir.find(b => b[0] === "Sumber")[1], /dikirim dari luring \(disimpan di HP .+\), terlambat/);
  const biasa = await kirimButir("62812999900057", null, {waktu_klien: undefined, waktu_simpan: undefined});
  // laporan darurat tanpa waktu simpan = bukan butir luring
  const l2 = await lacakDari(biasa);
  assert.equal("luring" in l2, false); assert.equal("terlambat" in l2, false);
  assert.equal(typeof lacakTampil, "function");
});
