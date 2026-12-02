/* Pos Komando PO-01 (RENCANA-UJI T1, T2): skema 0194 di SQLite sungguhan (node:sqlite), migrasi apa adanya. Tanpa Miniflare: hanya CHECK, pemicu, idempotensi.
   Jalankan: node --test tests/warga/pos_komando_skema.test.mjs */
import {test as uji} from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import path from "node:path";
import {DatabaseSync} from "node:sqlite";
import {AKAR, migrasi, pecah} from "./_bantu.mjs";
import {JABATAN_ID, SEKSI, TINGKAT, JENIS_RAPAT, STATUS_RAPAT, JENIS_NOTULEN, JENIS_BEKU, STATUS_PERIODE} from "../../src/po_konst.js";

const db = new DatabaseSync(":memory:");
for (const s of pecah(migrasi())) db.exec(s);
const sql = t => db.prepare("SELECT sql FROM sqlite_master WHERE name = ?").get(t).sql;
const gagal = (f, re) => assert.throws(f, e => re.test(String(e.message)), String(re));
const SHA = "a".repeat(64), T = 1700000000000;
db.exec(`INSERT INTO sk_kejadian (id, jenis, nama, kab4, mulai, fase, fase_diubah, asal, dibuat, diubah, oleh) VALUES ('KJ-2026-0000000A', 'banjir', 'Banjir uji', '3201', '2026-03-02', 'tanggap', ${T}, 'manual', ${T}, ${T}, 'uji')`);
db.exec(`INSERT INTO po_posko (id, kejadian_id, tingkat, nama, dibuka, oleh, dibuat, diubah) VALUES ('0123456789abcdef', 'KJ-2026-0000000A', 'kabkota', 'Pos uji', ${T}, 'staf:x', ${T}, ${T})`);
db.exec(`INSERT INTO po_penugasan (posko_id, jabatan, unit_teks, mulai, oleh) VALUES ('0123456789abcdef', 'komandan', 'BPBD uji', ${T}, 'staf:x')`);
db.exec(`INSERT INTO po_periode (id, posko_id, nomor, mulai, akhir, dibuat, oleh) VALUES ('1123456789abcdef', '0123456789abcdef', 1, ${T}, ${T + 864e5}, ${T}, 'staf:x')`);
db.exec(`INSERT INTO po_rapat (id, posko_id, jenis, judul, jadwal, dibuat, oleh) VALUES ('2123456789abcdef', '0123456789abcdef', 'koordinasi', 'Rapat uji', ${T}, ${T}, 'staf:x')`);
db.exec(`INSERT INTO po_notulen (rapat_id, jenis, teks, oleh, waktu) VALUES ('2123456789abcdef', 'bahasan', 'Bahasan uji', 'staf:x', ${T})`);
db.exec(`INSERT INTO po_beku (jenis, ref_id, versi, sidik, kunci_r2, dibuat, oleh) VALUES ('rop', '1123456789abcdef', 1, '${SHA}', 'posko/rop/x/y/v1.json', ${T}, 'staf:x')`);

uji("T1 skema pos komando: UPDATE, DELETE, dan INSERT yang menimpa po_penugasan, po_notulen, po_beku gagal", () => {
  for (const t of ["po_penugasan", "po_notulen", "po_beku"]) {
    gagal(() => db.exec(`UPDATE ${t} SET oleh = 'staf:y'`), /append-only/);
    gagal(() => db.exec(`DELETE FROM ${t}`), /append-only/);
    gagal(() => db.exec(`INSERT OR REPLACE INTO ${t} (id, ${t === "po_penugasan" ? "posko_id, jabatan, unit_teks, mulai" : t === "po_notulen" ? "rapat_id, jenis, teks, waktu" : "jenis, ref_id, versi, sidik, kunci_r2, dibuat"}, oleh) VALUES (1, ${t === "po_penugasan" ? `'0123456789abcdef', 'humas', 'unit', ${T}` : t === "po_notulen" ? `'2123456789abcdef', 'bahasan', 'timpa', ${T}` : `'rop', '1123456789abcdef', 9, '${SHA}', 'posko/rop/x/y/v9.json', ${T}`}, 'staf:y')`), /append-only/);
  }
  gagal(() => db.exec(`INSERT OR REPLACE INTO po_beku (jenis, ref_id, versi, sidik, kunci_r2, dibuat, oleh) VALUES ('rop', '1123456789abcdef', 1, '${"b".repeat(64)}', 'posko/rop/x/y/v1.json', ${T}, 'staf:y')`), /append-only/);   // (jenis, ref_id, versi) sama
  assert.equal(db.prepare("SELECT sidik FROM po_beku WHERE versi = 1").get().sidik, SHA, "versi 1 utuh");
});

uji("T1 skema pos komando: CHECK menolak penugasan tanpa orang dan unit, akhir <= mulai, jenis di luar katalog, koreksi tanpa mengganti", () => {
  gagal(() => db.exec(`INSERT INTO po_penugasan (posko_id, jabatan, mulai, oleh) VALUES ('0123456789abcdef', 'humas', ${T}, 'staf:x')`), /CHECK/);
  gagal(() => db.exec(`INSERT INTO po_penugasan (posko_id, jabatan, unit_teks, mulai, oleh) VALUES ('0123456789abcdef', 'bupati', 'x1', ${T}, 'staf:x')`), /CHECK/);
  gagal(() => db.exec(`INSERT INTO po_periode (id, posko_id, nomor, mulai, akhir, dibuat, oleh) VALUES ('3123456789abcdef', '0123456789abcdef', 2, ${T}, ${T}, ${T}, 'staf:x')`), /CHECK/);
  gagal(() => db.exec(`INSERT INTO po_periode (id, posko_id, nomor, mulai, akhir, dibuat, oleh) VALUES ('3123456789abcdef', '0123456789abcdef', 1, ${T + 9e8}, ${T + 9e9}, ${T}, 'staf:x')`), /UNIQUE/);
  gagal(() => db.exec(`INSERT INTO po_notulen (rapat_id, jenis, teks, oleh, waktu) VALUES ('2123456789abcdef', 'koreksi', 'tanpa penunjuk', 'staf:x', ${T})`), /CHECK/);
  gagal(() => db.exec(`INSERT INTO po_notulen (rapat_id, jenis, teks, mengganti, oleh, waktu) VALUES ('2123456789abcdef', 'bahasan', 'bukan koreksi', 1, 'staf:x', ${T})`), /CHECK/);
  db.exec(`INSERT INTO po_notulen (rapat_id, jenis, teks, mengganti, oleh, waktu) VALUES ('2123456789abcdef', 'koreksi', 'koreksi sah', 1, 'staf:x', ${T})`);
  gagal(() => db.exec(`INSERT INTO po_posko (id, kejadian_id, tingkat, nama, status, dibuka, oleh, dibuat, diubah) VALUES ('4123456789abcdef', 'KJ-2026-0000000A', 'pusat', 'Pos tutup', 'tutup', ${T}, 'staf:x', ${T}, ${T})`), /CHECK/);   // tutup tanpa waktu tutup
  gagal(() => db.exec(`INSERT INTO po_tugas (id, posko_id, kejadian_id, seksi, judul, tenggat, unit_teks, kunci, dibuat, oleh) VALUES ('5123456789abcdef', '0123456789abcdef', 'KJ-2026-0000000A', 'operasi', 'Tugas', ${T}, 'unit', 'banjir|11|x|posko', ${T}, 'staf:x')`), /CHECK/);   // kunci bukan komando|
  gagal(() => db.exec(`INSERT INTO po_tugas (id, posko_id, kejadian_id, seksi, judul, tenggat, kunci, dibuat, oleh) VALUES ('5123456789abcdef', '0123456789abcdef', 'KJ-2026-0000000A', 'operasi', 'Tugas', ${T}, 'komando|KJ-2026-0000000A|5123456789abcdef', ${T}, 'staf:x')`), /CHECK/);   // tanpa penanggung
  gagal(() => db.exec(`INSERT INTO po_beku (jenis, ref_id, versi, sidik, kunci_r2, dibuat, oleh) VALUES ('rop', '1123456789abcdef', 2, 'XYZ', 'posko/rop/x/y/v2.json', ${T}, 'staf:x')`), /CHECK/);
});

uji("T1 skema pos komando: enum di CHECK sama dengan src/po_konst.js", () => {
  const daftar = (t, k) => { const m = sql(t).match(new RegExp(`${k} IN \\(([^)]*)\\)`)); assert.ok(m, `${t}.${k}`); return m[1].split(",").map(x => x.trim().replace(/'/g, "")); };
  assert.deepEqual(daftar("po_penugasan", "jabatan"), JABATAN_ID);
  assert.deepEqual(daftar("po_tugas", "seksi"), SEKSI);
  assert.deepEqual(daftar("po_posko", "tingkat"), TINGKAT);
  assert.deepEqual(daftar("po_rapat", "jenis"), JENIS_RAPAT);
  assert.deepEqual(daftar("po_rapat", "status"), STATUS_RAPAT);
  assert.deepEqual(daftar("po_notulen", "jenis"), JENIS_NOTULEN);
  assert.deepEqual(daftar("po_beku", "jenis"), JENIS_BEKU);
  assert.deepEqual(daftar("po_periode", "status"), STATUS_PERIODE);
});

uji("T2 migrasi pos komando idempoten: dijalankan dua kali tanpa galat dan tanpa mengubah isi", () => {
  const n = () => db.prepare("SELECT (SELECT count(*) FROM po_penugasan) a, (SELECT count(*) FROM po_beku) b, (SELECT count(*) FROM sqlite_master WHERE name LIKE 'po_%') c").get();
  const sebelum = {...n()};
  for (let i = 0; i < 2; i++) for (const s of pecah(readFileSync(path.join(AKAR, "migrations/0194_pos_komando.sql"), "utf8"))) db.exec(s);
  assert.deepEqual({...n()}, sebelum);
});
