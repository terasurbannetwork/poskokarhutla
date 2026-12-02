// LA-48: penanda perhatian meja (public/lapor/perhatian.js; ALGORITMA A21). Fungsi murni, tanpa DOM.
import {test} from "node:test";
import assert from "node:assert/strict";
import {penanda, skor, bandingPerhatian, PENANDA_PERHATIAN, J_BELUM_DIBUKA} from "../../public/lapor/perhatian.js";

const KINI = 1_800_000_000_000, ids = (b, k = KINI) => penanda(b, k).map(p => p.id);
const baris = (o = {}) => ({nomor: "LA-1", status: "dilihat", terkirim: KINI - 1000, dampak: {}, tanggap: {dibuka: 5}, gugus: null, periksa: null, adaSusulan: false, ...o});

test("tujuh penanda, bobot sama, ambang 6 jam", () => {
  assert.equal(PENANDA_PERHATIAN.length, 7);
  assert.ok(PENANDA_PERHATIAN.every(p => p.bobot === 1));
  assert.equal(J_BELUM_DIBUKA, 6 * 3600e3);
});

test("skor = jumlah penanda; tanpa penanda 0 dan tiap penanda membawa sebab", () => {
  assert.equal(skor(baris()), 0);
  const b = baris({dampak: {meninggal: 2}, adaSusulan: true, gugus: {label: "gugus kuat"}, periksa: "valid"});
  assert.deepEqual(ids(b).sort(), ["gugus_kuat", "korban", "susulan", "terverifikasi"]);
  assert.equal(skor(b), 4);
  assert.ok(penanda(b, KINI).every(p => p.sebab.length > 10 && p.ikon));
});

test("kosong atau belum didata tidak menyalakan Korban; luka dan mengungsi tidak", () => {
  for (const d of [{}, {meninggal: null, hilang: null}, {meninggal: 0, hilang: 0}, {luka: 9, mengungsi: 200}, null]) assert.ok(!ids(baris({dampak: d})).includes("korban"));
  assert.ok(ids(baris({dampak: {hilang: 1}})).includes("korban"));
});

test("lokasi WA atau perkiraan desa (lat dan lon ada) tidak menyalakan GPS; kolom yang belum dikirim Worker tidak menyala", () => {
  const b = baris({lat: -6.2, lon: 106.8, foto: 3, wilayah: {desa: "X"}});
  assert.deepEqual(ids(b), []);
  assert.ok(!ids(b).includes("gps") && !ids(b).includes("foto_sah"));
});

test("lama belum dibuka: tepat 6 jam belum, lewat sedikit menyala; sudah dibuka atau bukan baru tidak", () => {
  const b = (ms, o) => baris({status: "baru", tanggap: {dibuka: null}, terkirim: KINI - ms, ...o});
  assert.ok(!ids(b(J_BELUM_DIBUKA)).includes("lama_belum_dibuka"));
  assert.ok(ids(b(J_BELUM_DIBUKA + 1)).includes("lama_belum_dibuka"));
  assert.ok(!ids(b(J_BELUM_DIBUKA + 1, {tanggap: {dibuka: 30}})).includes("lama_belum_dibuka"));
  assert.ok(!ids(b(J_BELUM_DIBUKA + 1, {status: "dilihat"})).includes("lama_belum_dibuka"));
  assert.ok(ids(b(J_BELUM_DIBUKA + 1, {tanggap: undefined})).includes("lama_belum_dibuka"), "tanpa kolom tanggap = pakai status saja");
});

test("terverifikasi hanya valid atau sebagian; gugus biasa tidak", () => {
  assert.ok(ids(baris({periksa: "sebagian"})).includes("terverifikasi"));
  assert.ok(!ids(baris({periksa: "tidak_valid"})).includes("terverifikasi"));
  assert.ok(!ids(baris({gugus: {label: "gugus"}})).includes("gugus_kuat"));
});

test("urutan: skor menurun, lalu tertua dulu; baris tanpa penanda tetap ada", () => {
  const a = baris({nomor: "a", terkirim: KINI - 100}), b = baris({nomor: "b", terkirim: KINI - 900}), c = baris({nomor: "c", terkirim: KINI - 500, adaSusulan: true}),
    d = baris({nomor: "d", terkirim: KINI - 50, adaSusulan: true, dampak: {meninggal: 1}});
  const urut = [a, b, c, d].sort(bandingPerhatian(KINI)).map(x => x.nomor);
  assert.deepEqual(urut, ["d", "c", "b", "a"]);
});
