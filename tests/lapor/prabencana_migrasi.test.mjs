/* Migrasi Lapor Kegiatan (paket data/kajian-bnpb/lapor-prabencana, TIKET PI-05; RENCANA-UJI U10 bagian kegiatan).
   Skema dibangun dari semua migrasi repo di SQLite sungguhan (pola tests/lapor/lk_migrasi.test.mjs), 0197 dijalankan dua kali (idempoten),
   lalu CHECK diuji dengan sisipan benar dan salah. Bagian pw (0196) ada di tests/lapor/prabencana_migrasi_pw.test.mjs.
   Jalankan: node --test tests/lapor/prabencana_migrasi.test.mjs */
import {test as uji} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import {DatabaseSync} from "node:sqlite";

const DIR = new URL("../../migrations/", import.meta.url), BERKAS = "0197_lapor_kegiatan.sql";
const db = new DatabaseSync(":memory:"); db.exec("PRAGMA foreign_keys = ON");
for (const f of readdirSync(DIR).filter(f => /^\d{4}_.*\.sql$/.test(f)).sort()) db.exec(readFileSync(new URL(f, DIR), "utf8"));
const SQL = readFileSync(new URL(BERKAS, DIR), "utf8");
const isi = (o = {}) => { const b = {nomor: "KG-021226-01", sesi_id: "abc123", arah: "naik", kategori: "Lainnya", desa_kode: "32.01.01.2001", kab_kode: "3201", kab_nama: "Kab. Bogor",
  lokasi_teks: "Desa/Kel. Sukamaju, Kec. Cibinong, Kab. Bogor, Jawa Barat", lat: -6.6, lon: 106.8, waktu: "Hari ini", uraian: "Galian pasir.", dihubungi: "BPBD", foto: "[]", status: "baru", dibuat: 1, ...o};
  const k = Object.keys(b); return db.prepare(`INSERT INTO lapor_kegiatan (${k.join(", ")}) VALUES (${k.map(() => "?").join(", ")})`).run(...k.map(x => b[x])); };

uji("U10 0197 di atas semua migrasi, dijalankan dua kali tanpa galat; tanpa trigger, tanpa ALTER, tanpa data contoh", () => {
  db.exec(SQL); db.exec(SQL);
  const t = db.prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name LIKE 'lapor_kegiatan%' ORDER BY name").all().map(r => r.name);
  assert.deepEqual(t, ["lapor_kegiatan", "lapor_kegiatan_riwayat"]);
  assert.equal(db.prepare("SELECT count(*) n FROM sqlite_master WHERE type = 'trigger' AND tbl_name LIKE 'lapor_kegiatan%'").get().n, 0);
  const ix = db.prepare("SELECT name FROM sqlite_master WHERE type = 'index' AND tbl_name LIKE 'lapor_kegiatan%'").all().map(r => r.name);
  for (const n of ["lk_kab_dibuat", "lapor_kegiatan_dibuat", "lapor_kegiatan_sesi", "lapor_kegiatan_riwayat_nomor"]) assert.ok(ix.includes(n), n);
  const tanpaKomentar = SQL.replace(/--[^\n]*/g, "");
  assert.doesNotMatch(tanpaKomentar, /\bALTER\b|\bTRIGGER\b|\bINSERT\b|\bDROP\b/i);
  assert.equal(db.prepare("SELECT count(*) n FROM lapor_kegiatan").get().n, 0);
});

uji("U10 nomor KG- salah pola ditolak; nomor unik", () => {
  isi();
  assert.throws(() => isi(), "nomor sama");
  for (const n of ["LA-021226-02", "KG-0212-02", "KG-021226-2", "KG-021226-0x", "KG-021226-01a", "kg-021226-03", "KG-021226-12345"]) assert.throws(() => isi({nomor: n}), n);
  isi({nomor: "KG-021226-100"});   // urut harian tiga angka tetap sah
});

uji("U10 arah, kategori, status, kode wilayah, dan panjang teks dijaga CHECK", () => {
  let n = 10; const no = () => `KG-021226-${n++}`;
  assert.throws(() => isi({nomor: no(), arah: "netral"}), "arah hanya naik atau turun");
  assert.throws(() => isi({nomor: no(), arah: null}), "arah wajib");
  assert.throws(() => isi({nomor: no(), kategori: ""}));
  assert.throws(() => isi({nomor: no(), kategori: "x".repeat(61)}));
  assert.throws(() => isi({nomor: no(), status: "publik"}), "tidak ada status tayang publik");
  assert.throws(() => isi({nomor: no(), kab_kode: "32.01"}), "kode kab 4 angka tanpa titik");
  assert.throws(() => isi({nomor: no(), desa_kode: "3201012001"}));
  assert.throws(() => isi({nomor: no(), uraian: "x".repeat(4001)}));
  assert.throws(() => isi({nomor: no(), lat: 20}), "titik di luar kotak Indonesia");
  isi({nomor: no(), arah: "turun", kab_kode: null, desa_kode: null, lat: null, lon: null, waktu: null, dihubungi: null, foto: null});   // kosong tetap null, bukan 0
  assert.equal(db.prepare("SELECT status FROM lapor_kegiatan WHERE nomor = 'KG-021226-01'").get().status, "baru");
});

uji("U10 riwayat status append-only: hanya status yang dikenal, pelaku wajib", () => {
  const r = (o = {}) => { const b = {nomor: "KG-021226-01", dari: null, ke: "baru", catatan: null, pelaku: "Sistem", waktu: 1, ...o}; const k = Object.keys(b);
    return db.prepare(`INSERT INTO lapor_kegiatan_riwayat (${k.join(", ")}) VALUES (${k.map(() => "?").join(", ")})`).run(...k.map(x => b[x])); };
  r(); r({dari: "baru", ke: "dilihat", pelaku: "staf:1"});
  assert.throws(() => r({ke: "tayang"})); assert.throws(() => r({pelaku: ""})); assert.throws(() => r({nomor: "LA-021226-01"}));
});

/* retensi: uraian dan foto dikosongkan sesudah 2 tahun lewat src/hak.js (kgLama, kgKosongkan) dengan pelaku lp_cron; arah, wilayah, status tetap */
uji("retensi kegiatan: hanya baris lebih tua dari batas yang dikosongkan, kolom bukan pribadi tetap", async () => {
  const H = await import("../../src/hak.js");
  const ikat = sql => ({bind: (...a) => ({all: async () => ({results: db.prepare(sql).all(...a)}), run: async () => db.prepare(sql).run(...a), first: async () => db.prepare(sql).get(...a)})});
  const env = {DB: {prepare: ikat}};
  db.exec("DELETE FROM lapor_kegiatan");
  isi({nomor: "KG-010124-01", dibuat: 1000, uraian: "Pak [nama] menebang.", foto: '["0123456789abcdef"]'});
  isi({nomor: "KG-010126-01", dibuat: 5000, uraian: "Masih baru.", foto: "[]"});
  const lama = await H.kgLama(env, H.pelakuLpCron, 2000);
  assert.deepEqual(lama.map(r => r.nomor), ["KG-010124-01"]);
  await H.kgKosongkan(env, H.pelakuLpCron, "KG-010124-01", 2000);
  await H.kgKosongkan(env, H.pelakuLpCron, "KG-010126-01", 2000);   // lebih baru dari batas: tidak berubah
  const a = db.prepare("SELECT uraian, foto, arah, kab_kode, status FROM lapor_kegiatan WHERE nomor = 'KG-010124-01'").get();
  assert.equal(a.uraian, null); assert.equal(a.foto, null); assert.equal(a.arah, "naik"); assert.equal(a.kab_kode, "3201"); assert.equal(a.status, "baru");
  assert.equal(db.prepare("SELECT uraian FROM lapor_kegiatan WHERE nomor = 'KG-010126-01'").get().uraian, "Masih baru.");
  assert.equal((await H.kgLama(env, H.pelakuLpCron, 2000)).length, 0);
  await assert.rejects(async () => H.kgKosongkan(env, H.pelakuLpPublik, "KG-010124-01", 2000));   // pelaku publik tidak boleh
});
