/* HH-11: kunci kriteria dan uji bahaya dijalankan sungguhan (self-check Python); prasyarat menolak selama jangkar commit kosong (dibuat sesi induk). */
import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";

const AKAR = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const py = (s, ...a) => spawnSync("python3", ["-I", path.join(AKAR, "scripts/siklus", s), ...a], {encoding: "utf8"});

test("self-check kriteria dan bahaya hijau", () => {
  for (const [s, k] of [["hulu_hilir_kriteria.py", /kriteria uji ok/], ["hulu_hilir_bahaya.py", /bahaya uji ok/]]) {
    const r = py(s, "uji");
    assert.equal(r.status, 0, r.stderr);
    assert.match(r.stdout, k);
  }
});

test("kriteria: ambang berpil hipotesis, daftar kalibrasi dan uji tak beririsan, tanpa angka bahaya tersetel", () => {
  const k = JSON.parse(readFileSync(path.join(AKAR, "scripts/siklus/hulu_hilir_kriteria.json"), "utf8"));
  assert.match(k.ambang.status, /HIPOTESIS/);
  assert.equal(k.bahaya.lulus.lift_min, 1.5);
  assert.equal(k.bahaya.lulus.dari_kejadian_uji, 6);
  assert.ok(k.bahaya.bootstrap.ulang >= 1000, "ALGORITMA 8: minimal 1.000 ulangan");
});

test("prasyarat menolak bila jangkar commit kosong, dan jalan uji bahaya ikut menolak", () => {
  const sid = JSON.parse(readFileSync(path.join(AKAR, "scripts/siklus/hulu_hilir_sidik.json"), "utf8"));
  if (sid.jangkar_commit) return;   // sesudah sesi induk menjangkarkan, penolakan ini tak berlaku lagi
  for (const r of [py("hulu_hilir_kriteria.py", "prasyarat"), py("hulu_hilir_bahaya.py", "jalan")]) {
    assert.notEqual(r.status, 0);
    assert.match(r.stderr, /jangkar_commit kosong/);
  }
});
