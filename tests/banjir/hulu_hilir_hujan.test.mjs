import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

test("hulu_hilir_hujan.py uji lulus (zona waktu WIB, puncak, mulai naik, slot sah, tanpa token bukan 0, CHIRPS Range LZW sintetis, peringkat)", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_hujan.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /ok/);
});
