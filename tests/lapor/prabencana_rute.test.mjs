/* Rute POST /api/lapor/risiko (paket lapor-prabencana, RENCANA-UJI U4): header x-pb wajib, koordinat di URL diabaikan,
   badan tidak tercatat, batas laju per IP 60 per jam memakai lajuIP asli (src/bnpb.js) di atas D1 tiruan tabel laju_bnpb. */
import test from "node:test";
import assert from "node:assert/strict";
import "../../src/worker.js";   // worker dulu: modul saling impor (pola tests/lapor/hilang_rute)
import {buatWilayah} from "../../src/lapor_wilayah.js";
import {buatRuteRisiko} from "../../src/lapor_risiko.js";
import {lajuIP} from "../../src/bnpb.js";
import {DESA_A, DESA_C, muatRekaan, LEVEL_SEGAR} from "./fixtures/prabencana/rekaan.mjs";

/* D1 tiruan: hanya dua pernyataan lajuIP (hitung dan catat) atas laju_bnpb */
function d1Laju() {
  const baris = [];
  return {baris, prepare(sql) {
    return {bind(...a) {
      return {
        first: async () => { assert.match(sql, /SELECT count\(\*\) n FROM laju_bnpb/); const [kunci, aksi, sejak] = a; return {n: baris.filter(b => b.kunci === kunci && b.aksi === aksi && b.waktu > sejak).length}; },
        run: async () => { assert.match(sql, /INSERT INTO laju_bnpb/); const [kunci, aksi, waktu] = a; baris.push({kunci, aksi, waktu}); return {}; },
      };
    }};
  }};
}
const siapkan = () => {
  const muat = muatRekaan(), wil = buatWilayah(muat), DB = d1Laju();
  const rute = buatRuteRisiko({muat: () => muat, wilayah: () => wil, levelGunung: async () => LEVEL_SEGAR, laju: lajuIP});
  return {f: rute["POST /api/lapor/risiko"], env: {DB, IP_SALT: "garam-uji"}, DB, muat};
};
const minta = (badan, {pb = true, ip = "203.0.113.7", url = "https://contoh.invalid/api/lapor/risiko"} = {}) =>
  new Request(url, {method: "POST", headers: {"content-type": "application/json", ...(pb ? {"x-pb": "1"} : {}), "cf-connecting-ip": ip}, body: badan == null ? "" : JSON.stringify(badan)});

test("U4 tanpa header x-pb ditolak 403 sebelum menyentuh laju dan data", async () => {
  const {f, env, DB, muat} = siapkan();
  const r = await f(env, minta({desa: DESA_A}, {pb: false}));
  assert.equal(r.status, 403);
  assert.equal(DB.baris.length, 0); assert.equal(muat.dibaca.length, 0);
});

test("U4 koordinat di URL diabaikan: yang dipakai hanya badan POST", async () => {
  const {f, env} = siapkan();
  const r1 = await f(env, minta({desa: DESA_A}, {url: "https://contoh.invalid/api/lapor/risiko?lat=35.6&lon=139.7"}));
  assert.equal(r1.status, 200);
  assert.equal((await r1.json()).desa.kode, DESA_A);
  const r2 = await f(env, minta({}, {url: "https://contoh.invalid/api/lapor/risiko?lat=0.55&lon=100.01"}));
  assert.equal(r2.status, 400, "badan kosong tetap ditolak walau URL membawa koordinat");
  assert.equal(r1.headers.get("cache-control"), "no-store");
});

test("U4 badan dan koordinat tidak tercatat di console, tidak dikembalikan, tidak disimpan di D1", async () => {
  const {f, env, DB} = siapkan(), panggil = [], asli = {};
  for (const k of ["log", "info", "warn", "error", "debug"]) { asli[k] = console[k]; console[k] = (...a) => panggil.push([k, a]); }
  try {
    const r = await f(env, minta({lat: 0.5512345, lon: 100.0112345}));
    assert.equal(r.status, 200);
    assert.doesNotMatch(await r.text(), /0\.5512345|100\.0112345/);
    await f(env, minta("rusak"));
    await f(env, minta({lat: 35.6, lon: 139.7}));
  } finally { Object.assign(console, asli); }
  assert.deepEqual(panggil, [], "jalur rute tidak boleh memanggil console");
  assert.doesNotMatch(JSON.stringify(DB.baris), /0\.55|100\.01|35\.6|139\.7/, "D1 hanya menyimpan hash IP, aksi, dan waktu");
  assert.ok(DB.baris.every(b => b.aksi === "lapor.risiko" && /^[0-9a-f]{64}$/.test(b.kunci)));
});

test("U4 permintaan ke-61 dalam satu jam dari IP yang sama dijawab 429; IP lain tetap dilayani", async () => {
  const {f, env} = siapkan();
  for (let i = 1; i <= 60; i++) { const r = await f(env, minta({desa: DESA_A})); assert.equal(r.status, 200, `permintaan ke-${i}`); }
  const r61 = await f(env, minta({desa: DESA_A}));
  assert.equal(r61.status, 429);
  const lain = await f(env, minta({desa: DESA_A}, {ip: "198.51.100.9"}));
  assert.equal(lain.status, 200);
});

test("U4 di luar wilayah dijawab 404 berkode, badan rusak 400", async () => {
  const {f, env} = siapkan();
  const r = await f(env, minta({lat: 35.6, lon: 139.7}));
  assert.equal(r.status, 404); assert.equal((await r.json()).galat, "di_luar_wilayah");
  assert.equal((await f(env, minta(null))).status, 400);
  assert.equal((await f(env, minta([1, 2]))).status, 400);
});

test("bendera PI_TINDAKAN dari env: mati tanpa tindakan, menyala membawa tindakan bersumber", async () => {
  const {f, env} = siapkan();
  assert.deepEqual((await (await f(env, minta({desa: DESA_A}))).json()).tindakan, []);
  const r = await (await f({...env, PI_TINDAKAN: "1"}, minta({desa: DESA_A}))).json();
  assert.ok(r.tindakan.length > 0 && r.tindakan.every(t => t.butir.length && t.sumber.length));
});

test("M2 pencarian desa lewat badan {cari}: hasil desa dari cariNama, tanpa nomor WA, paling banyak 10, tanpa koordinat", async () => {
  const {f, env, DB} = siapkan();
  const r = await f(env, minta({cari: "rekaan dua"}, {url: "https://contoh.invalid/api/lapor/risiko?wa=08123"}));
  assert.equal(r.status, 200);
  const j = await r.json();
  assert.deepEqual(j.hasil, [{kode: DESA_C, desa: "Desa Rekaan C", kec: "Kec Rekaan Dua", kab: "Kabupaten Rekaan"}]);
  const semua = await (await f(env, minta({cari: "rekaan"}))).json();
  assert.ok(semua.hasil.length >= 1 && semua.hasil.length <= 10 && semua.hasil.every(x => /^\d{2}\.\d{2}\.\d{2}\.\d{4}$/.test(x.kode) && !("lat" in x)));
  assert.ok(DB.baris.every(b => b.aksi === "lapor.risiko.cari"), "laju pencarian terpisah dari laju risiko");
});

test("M2 pencarian: teks kurang dari 2 atau lebih dari 60 karakter 400, tanpa x-pb 403, ke-121 per jam 429, tanpa console", async () => {
  const {f, env} = siapkan(), panggil = [], asli = console.log;
  console.log = (...a) => panggil.push(a);
  try {
    assert.equal((await f(env, minta({cari: "a"}))).status, 400);
    assert.equal((await f(env, minta({cari: "x".repeat(61)}))).status, 400);
    assert.equal((await f(env, minta({cari: "rekaan"}, {pb: false}))).status, 403);
  } finally { console.log = asli; }
  assert.deepEqual(panggil, []);
  const {f: g, env: e2} = siapkan();
  for (let i = 1; i <= 120; i++) assert.equal((await g(e2, minta({cari: "rekaan"}))).status, 200, `cari ke-${i}`);
  assert.equal((await g(e2, minta({cari: "rekaan"}))).status, 429);
  assert.equal((await g(e2, minta({desa: DESA_A}))).status, 200, "laju risiko tidak termakan pencarian");
});
