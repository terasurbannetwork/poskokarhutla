/* HH-05/HH-07: perakit hulu_hilir.py benar-benar dijalankan (self-check, jalan --kering) dan bentuk JSON hulu_hilir/1 diperiksa dari berkasnya. Tanpa jaringan. */
import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {mkdtempSync, readFileSync} from "node:fs";
import {tmpdir} from "node:os";
import path from "node:path";
import {fileURLToPath} from "node:url";

const AKAR = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const py = (...a) => spawnSync("python3", ["-I", path.join(AKAR, "scripts/siklus/hulu_hilir.py"), ...a], {encoding: "utf8"});

test("self-check hulu_hilir.py hijau", () => {
  const r = py("uji");
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /hulu_hilir uji ok/);
});

test("jalan --kering menulis rincian dan ringkas yang sah", () => {
  const d = mkdtempSync(path.join(tmpdir(), "hh-"));
  const r = py("jalan", "--kering", "--keluar", d);
  assert.equal(r.status, 0, r.stderr);
  const doc = JSON.parse(readFileSync(path.join(d, "KJ-2025-HHUJI001_hulu_hilir_v1.json"), "utf8")), rg = JSON.parse(readFileSync(path.join(d, "KJ-2025-HHUJI001_hulu_hilir_ringkas.json"), "utf8"));
  assert.equal(doc.skema, "hulu_hilir/1");
  const lb = doc.das[0].lereng.label;
  assert.ok(lb.tahun_kejadian && lb.sebelum && lb.sesudah, "tiga label terpisah");
  assert.equal(lb.sebelum[">40"], 10 + 12 + 9 + 11, "jumlah tahun sebelum 2024 di lereng curam hulu (2019, 2021, 2022, 2023)");
  assert.equal(doc.genangan.gfm.kab_dikeluarkan.length, 1, "kab tak sah tercatat, tidak dihitung");
  assert.equal(doc.hujan.imerg.status, "tidak_tersedia");
  assert.equal(rg.angka.hujan_puncak_mm_jam, null, "tanpa data: null, bukan 0");
  assert.ok(JSON.stringify(rg).length <= 1500);
  assert.ok(doc.das[0].subdas.some(s => s.id === "?"), "titik di luar sub-DAS tampil terpisah");
  assert.doesNotMatch(JSON.stringify(doc), /"(total|jumlah_gabungan|rata)"/);
});

test("jalan nyata tanpa izin jaringan berhenti", () => {
  const r = py("jalan", "--mulai", "2025-11-24T00:00", "--kab", "11|Aceh Tamiang");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /izin pemilik/);
});
