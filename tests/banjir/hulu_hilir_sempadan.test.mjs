import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

test("hulu_hilir_sempadan.py uji lulus (kapsul lawan brute force, luas koridor, empat kelas, pilih langkah, hitung_hansen(koridor=))", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_sempadan.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /ok/);
});

test("uji lebar S=1,2,4 tanpa HydroRIVERS berkata jujur (tidak jalan, tidak 0)", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_sempadan.py", "lebar", "/tidak/ada.zip"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stderr, /belum ada.*izin pemilik/);
});
