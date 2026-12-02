/* PI-08 (paket data/kajian-bnpb/lapor-prabencana, RENCANA-UJI U10 bagian pw): migrasi 0196 pw_langganan_resmi, pw_resmi_peristiwa, pw_resmi_kirim, pw_resmi_jeda,
   pw_resmi_status. Skema dibangun dari semua migrasi repo di SQLite sungguhan (pola tests/lapor/lk_migrasi.test.mjs), 0196 diterapkan sekali lagi (idempoten),
   CHECK diuji dengan sisipan benar dan salah, hapus pw_langganan menghapus baris samping (ON DELETE CASCADE), lalu fungsi SQL src/hak.js dijalankan lewat pembungkus
   D1 tipis di atas SQLite yang sama, termasuk penolakan matriks hak. Bagian kegiatan (0197) diuji di berkas lain.
   Jalan: node --test tests/lapor/prabencana_migrasi_pw.test.mjs */
import {test as uji} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import {DatabaseSync} from "node:sqlite";
import * as H from "../../src/hak.js";

const DIR = new URL("../../migrations/", import.meta.url);
const db = new DatabaseSync(":memory:"); db.exec("PRAGMA foreign_keys = ON");
for (const f of readdirSync(DIR).filter(f => /^\d{4}_.*\.sql$/.test(f)).sort()) db.exec(readFileSync(new URL(f, DIR), "utf8"));
const k = Date.now();
const ikat = (sql, a = []) => { const s = db.prepare(sql); return {run: async () => ({meta: {changes: s.run(...a).changes}}), all: async () => ({results: s.all(...a)}), first: async () => s.get(...a) ?? null}; };
const env = {DB: {prepare: sql => ({bind: (...a) => ikat(sql, a), ...ikat(sql)}), batch: async st => { for (const x of st) await x.run(); }}};
const CRON = H.pelakuPwCron, PUBLIK = H.pelakuPwPublik, STAF = H.pelakuLpStaf, LAIN = H.pelakuLpPublik;
const langganan = (id, endpoint, kec = "31.75.06", kab = "3175") => db.prepare(`INSERT INTO pw_langganan (id, endpoint, p256dh, auth, kec_kode, kab_kode, kec_nama, jenis, ambang, bahasa, uji, dibuat, terakhir_aktif)
  VALUES (?, ?, ?, ?, ?, ?, 'Cakung', 15, 1, 'id', 0, ?, ?)`).run(id, endpoint, "B" + "x".repeat(86), "a".repeat(22), kec, kab, k, k);
const TABEL = ["pw_langganan_resmi", "pw_resmi_peristiwa", "pw_resmi_kirim", "pw_resmi_jeda", "pw_resmi_status"];

uji("0196: lima tabel ada, dijalankan dua kali tanpa galat, tanpa trigger, indeks ada", () => {
  db.exec(readFileSync(new URL("0196_pw_resmi.sql", DIR), "utf8"));
  const t = db.prepare(`SELECT name FROM sqlite_master WHERE type = 'table' AND name IN (${TABEL.map(() => "?").join(",")}) ORDER BY name`).all(...TABEL).map(r => r.name);
  assert.deepEqual(t, [...TABEL].sort());
  assert.equal(db.prepare(`SELECT count(*) n FROM sqlite_master WHERE type = 'trigger' AND tbl_name LIKE 'pw_resmi%'`).get().n, 0);
  const ix = db.prepare("SELECT name FROM sqlite_master WHERE type = 'index'").all().map(r => r.name);
  for (const n of ["pwrp_belum", "pwrk_waktu"]) assert.ok(ix.includes(n), n);
  assert.equal(readFileSync(new URL("0196_pw_resmi.sql", DIR), "utf8").match(/ALTER TABLE/i), null, "tanpa ALTER pada tabel lama");
});

uji("0196: jenis_resmi 0 sampai 7, 8 ditolak; prakiraan 0 atau 1; lat dan lon di kotak Indonesia", () => {
  langganan("aaaaaaaaaaaaaaaa", "https://fcm.googleapis.com/fcm/send/satu");
  const isi = (jr, pr = 1, lat = -6.2, lon = 106.9) => db.prepare("INSERT OR REPLACE INTO pw_langganan_resmi (langganan_id, jenis_resmi, prakiraan, lat, lon) VALUES ('aaaaaaaaaaaaaaaa', ?, ?, ?, ?)").run(jr, pr, lat, lon);
  for (const jr of [0, 1, 3, 7]) isi(jr);
  assert.throws(() => isi(8), "jenis_resmi 8 ditolak");
  assert.throws(() => isi(-1));
  assert.throws(() => isi(3, 2), "prakiraan 2 ditolak");
  assert.throws(() => isi(3, 1, 20, 106), "lat di luar Indonesia");
  assert.throws(() => isi(3, 1, -6, 60), "lon di luar Indonesia");
  isi(3, 0, null, null);   // pusat belum diketahui: boleh kosong
  assert.throws(() => db.prepare("INSERT INTO pw_langganan_resmi (langganan_id, jenis_resmi) VALUES ('tidakadaxxxxxxxx', 1)").run(), "langganan_id wajib ada di pw_langganan");
});

uji("0196: hapus pw_langganan menghapus baris pw_langganan_resmi (ON DELETE CASCADE)", () => {
  langganan("bbbbbbbbbbbbbbbb", "https://fcm.googleapis.com/fcm/send/dua");
  db.prepare("INSERT INTO pw_langganan_resmi (langganan_id, jenis_resmi, prakiraan) VALUES ('bbbbbbbbbbbbbbbb', 3, 1)").run();
  db.prepare("DELETE FROM pw_langganan WHERE id = 'bbbbbbbbbbbbbbbb'").run();
  assert.equal(db.prepare("SELECT count(*) n FROM pw_langganan_resmi WHERE langganan_id = 'bbbbbbbbbbbbbbbb'").get().n, 0);
});

uji("0196: peristiwa, kirim, jeda, status menolak nilai di luar CHECK", () => {
  const ev = (id, jenis = "gempa", selesai = 0) => db.prepare("INSERT INTO pw_resmi_peristiwa (id, jenis, dibuat, data, selesai) VALUES (?, ?, ?, '{}', ?)").run(id, jenis, k, selesai);
  ev("p:gempa:a:waspada"); ev("ga:Semeru:3:1", "erupsi"); ev("kabar:2026-12-02", "kabar"); ev("p:tsunami:a:awas", "tsunami");
  assert.throws(() => ev("p:x", "banjir"), "jenis di luar empat");
  assert.throws(() => ev("x".repeat(161)), "id > 160");
  assert.throws(() => ev("p:y", "gempa", 2), "selesai 0 atau 1");
  db.prepare("INSERT INTO pw_resmi_kirim (perangkat, peristiwa, waktu) VALUES (?, 'p:gempa:a:waspada', ?)").run("p".repeat(16), k);
  assert.throws(() => db.prepare("INSERT INTO pw_resmi_kirim (perangkat, peristiwa, waktu) VALUES (?, 'p:gempa:a:waspada', ?)").run("p".repeat(16), k), "perangkat dan peristiwa unik");
  assert.throws(() => db.prepare("INSERT INTO pw_resmi_kirim (perangkat, peristiwa, waktu) VALUES ('pendek', 'p:z', ?)").run(k), "perangkat 16 karakter");
  assert.throws(() => db.prepare("INSERT INTO pw_resmi_jeda (jenis, oleh, sejak) VALUES ('prakiraan', 'x', ?)").run(k));
  assert.throws(() => db.prepare("INSERT INTO pw_resmi_status (kunci, nilai) VALUES ('lain', '1')").run());
  db.prepare("DELETE FROM pw_resmi_peristiwa").run(); db.prepare("DELETE FROM pw_resmi_kirim").run();
});

uji("0196 lewat src/hak.js: simpan, calon, peristiwa, maju, dedup, jeda, status, bersih; pelaku lain ditolak 403", async () => {
  langganan("cccccccccccccccc", "https://fcm.googleapis.com/fcm/send/tiga");
  await H.pwrSimpanStmt(env, PUBLIK, "cccccccccccccccc", 5, 0, -6.21, 106.93).run();
  assert.deepEqual((await H.pwrMilik(env, PUBLIK, "https://fcm.googleapis.com/fcm/send/tiga")).map(r => [r.jenis_resmi, r.prakiraan]), [[5, 0]]);
  db.prepare("DELETE FROM pw_langganan WHERE id = 'aaaaaaaaaaaaaaaa'").run();
  assert.deepEqual((await H.pwrCalon(env, CRON, 1, false)).map(r => r.id), ["cccccccccccccccc"]);
  assert.deepEqual((await H.pwrCalon(env, CRON, 2, false)).map(r => r.id).filter(x => x === "cccccccccccccccc"), [], "bit 2 tidak dipilih");
  assert.deepEqual(await H.pwrCalon(env, CRON, 1, true), [], "mode uji hanya langganan uji");
  await H.pwrPeristiwaStmt(env, CRON, {id: "p:uji", jenis: "gempa", dibuat: k, data: {judul: "Info Gempa BMKG: Gempa M5,6"}, antre: ["cccccccccccccccc"]}).run();
  assert.equal((await H.pwrPeristiwaBelum(env, CRON, k)).length, 1);
  assert.equal((await H.pwrKirimBaris(env, CRON, ["cccccccccccccccc"]))[0].kabs, "3175");
  await H.pwrKirimStmt(env, CRON, "q".repeat(16), "p:uji", k).run();
  assert.deepEqual(await H.pwrSudah(env, CRON, "p:uji", ["q".repeat(16), "r".repeat(16)]), ["q".repeat(16)]);
  await H.pwrPeristiwaMajuStmt(env, CRON, "p:uji", 1, true, 1, 0, 0, null).run();
  assert.deepEqual({...db.prepare("SELECT selesai, ok, antre FROM pw_resmi_peristiwa WHERE id = 'p:uji'").get()}, {selesai: 1, ok: 1, antre: "[]"}, "antrean dikosongkan saat selesai");
  await H.pwrJedaStmt(env, STAF, "gempa", true, "staf:x", k).run();
  assert.deepEqual((await H.pwrJeda(env, CRON)).map(r => r.jenis), ["gempa"]);
  await H.pwrJedaStmt(env, STAF, "gempa", false, "staf:x", k).run();
  assert.equal((await H.pwrJeda(env, CRON)).length, 0);
  await H.pwrStatusStmt(env, CRON, "peringatan_sejak", k).run();
  assert.equal((await H.pwrStatus(env, CRON)).peringatan_sejak, String(k));
  const r = await H.pwrRingkasStaf(env, STAF);
  assert.equal(r.langganan.find(x => x.kab_kode === "3175").gempa, 1); assert.equal(r.peristiwa[0].judul, "Info Gempa BMKG: Gempa M5,6");
  db.prepare("UPDATE pw_resmi_kirim SET waktu = ?").run(k - 31 * 864e5);
  await H.pwrBersih(env, CRON, k);
  assert.equal(db.prepare("SELECT count(*) n FROM pw_resmi_kirim").get().n, 0, "kirim lebih tua dari 30 hari dibuang");
  const tolak = e => e instanceof H.Galat && e.status === 403;
  await assert.rejects(async () => H.pwrPeristiwaStmt(env, PUBLIK, {id: "p:x", jenis: "gempa", dibuat: k, data: {}}), tolak, "publik tidak menulis peristiwa");
  await assert.rejects(async () => H.pwrSudah(env, PUBLIK, "p:uji", []), tolak, "publik tidak membaca catatan kirim");
  await assert.rejects(async () => H.pwrJedaStmt(env, CRON, "gempa", true, "x", k), tolak, "cron tidak menjeda");
  await assert.rejects(async () => H.pwrPeringatanBaru(env, LAIN, 0), tolak, "pembaca publik lain tidak membaca peringatan lewat jalur ini");
  await assert.rejects(async () => H.pwrRingkasStaf(env, PUBLIK), tolak);
  assert.throws(() => H.pwBatch(env, STAF, []), tolak, "batch hanya pelaku pw_*");
});

uji("isi-ulang pusat: langganan lama tanpa baris samping terdaftar sekali dengan jenis_resmi 0", async () => {
  langganan("dddddddddddddddd", "https://fcm.googleapis.com/fcm/send/empat", "31.75.07", "3175");
  const t = await H.pwrTanpaPusat(env, CRON, 10);
  assert.deepEqual(t.map(r => r.id), ["dddddddddddddddd"]);
  await H.pwrIsiPusatStmt(env, CRON, "dddddddddddddddd", -6.2, 106.9).run();
  await H.pwrIsiPusatStmt(env, CRON, "dddddddddddddddd", -1, 100).run();   // INSERT OR IGNORE: tidak menimpa
  assert.deepEqual({...db.prepare("SELECT jenis_resmi, prakiraan, lat FROM pw_langganan_resmi WHERE langganan_id = 'dddddddddddddddd'").get()}, {jenis_resmi: 0, prakiraan: 1, lat: -6.2});
  assert.equal((await H.pwrTanpaPusat(env, CRON, 10)).length, 0);
});
