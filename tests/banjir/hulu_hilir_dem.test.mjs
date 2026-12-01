import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";

test("hulu_hilir_dem.py uji lulus (bin lereng, zona, Medan sintetis, penanda ke hitung_hansen, tabel)", () => {
  const r = spawnSync("python3", ["-I", "scripts/banjir/hulu_hilir_dem.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /ok/);
});

test("lereng_dem.py (milik longsor, hanya dibaca) tetap lulus", () => {
  const r = spawnSync("python3", ["-I", "scripts/longsor/lereng_dem.py", "uji"], {encoding: "utf8"});
  assert.equal(r.status, 0, r.stderr);
});
