import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

test("hulu_hilir_longsor.py uji lulus (golongan tak ditebak, rasio dua kali dipulihkan, selang memuat 1 tanpa beda, kelas < 50 ha dikeluarkan, jarak sungai)", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_longsor.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /ok/);
});
