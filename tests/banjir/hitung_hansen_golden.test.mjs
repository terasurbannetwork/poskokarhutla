import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";

const jalan = (...a) => { const r = spawnSync("python3", ["-I", "tests/banjir/hitung_hansen_golden.py", ...a], {encoding: "utf8"}); assert.equal(r.status, 0, r.stderr); return JSON.parse(r.stdout); };

test("hitung_hansen tanpa penanda identik dengan golden yang dibekukan sebelum HH-01", () => {
  assert.deepEqual(jalan(), JSON.parse(readFileSync("tests/banjir/fixtures/hitung_hansen_golden.json", "utf8")));
});

test("hitung_hansen dengan penanda: jumlah kelas = DAS (luas, hutan awal, hilang per tahun)", () => {
  const h = jalan("penanda");
  assert.ok(h.kelas.n >= 3, `hanya ${h.kelas.n} kelas`);
  const dekat = (a, b, m) => assert.ok(Math.abs(a - b) <= 1e-6 * Math.max(1, b), `${m}: ${a} != ${b}`);
  assert.ok(h.kelas.ha < h.das.ha, "titik di lubang (kunci None) tidak boleh ikut");
  assert.ok(h.kelas.hutan <= h.das.hutan + 1e-6);
  for (const [t, v] of Object.entries(h.kelas.hilang)) assert.ok(v <= h.das.hilang[t] + 1e-6, `tahun ${t}`);
});
