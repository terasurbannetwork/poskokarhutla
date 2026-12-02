import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

test("hulu_hilir_resmi.py uji lulus (kisi 110 m, zona tak, kesepakatan, desa_any dan desa_10, jalan 50 m, HDX poligon lawan tanpa_data)", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_resmi.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /ok/);
});
