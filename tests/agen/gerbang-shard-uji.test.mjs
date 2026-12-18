// Gerbang shard uji worker (18 Des 2026): terbit.yml memecah `uji_ulang.mjs tests/warga/*.test.mjs` ke beberapa job paralel lewat UJI_SHARD=i/n.
// Dijaga: gabungan semua shard = semua berkas (tak ada yang terlewat), tak ada berkas di dua shard, pembagian deterministik,
// dan jumlah shard di workflow sama dengan matriks (tak ada shard yang tak pernah dijalankan).
import test from "node:test";
import assert from "node:assert/strict";
import {readdirSync, readFileSync} from "node:fs";
import {bagi} from "../../scripts/agents/uji_ulang.mjs";

const berkas = readdirSync("tests/warga").filter(f => f.endsWith(".test.mjs")).map(f => `tests/warga/${f}`);

test("shard 1..n bersama = semua berkas tests/warga, tanpa tumpang tindih", () => {
  for (const n of [1, 2, 3, 4, 5, 7]) {
    const semua = [];
    for (let i = 1; i <= n; i++) semua.push(...bagi(berkas, i, n));
    assert.equal(semua.length, berkas.length, `n=${n}: jumlah berkas shard tidak sama dengan daftar`);
    assert.deepEqual([...new Set(semua)].sort(), [...berkas].sort(), `n=${n}: ada berkas terlewat atau ganda`);
  }
});

test("pembagian deterministik dan cukup seimbang (bobot terbesar tak lebih dari 1,5x rata-rata)", () => {
  const ukur = f => readFileSync(f).length;
  const a = bagi(berkas, 2, 4), b = bagi([...berkas].reverse(), 2, 4);
  assert.deepEqual(a, b, "urutan masukan tak boleh mengubah pembagian");
  const bobot = [1, 2, 3, 4].map(i => bagi(berkas, i, 4).reduce((s, f) => s + ukur(f), 0)), rata = bobot.reduce((s, x) => s + x, 0) / 4;
  assert.ok(Math.max(...bobot) <= rata * 1.5, `shard timpang: ${bobot.join(", ")}`);
});

test("shard tak sah ditolak", () => {
  assert.throws(() => bagi(berkas, 0, 4)); assert.throws(() => bagi(berkas, 5, 4)); assert.throws(() => bagi(berkas, 1, 0));
});

test("terbit.yml: langkah uji worker memakai UJI_SHARD dari matriks dan semua nomor shard 1..n ada di matriks", () => {
  const t = readFileSync(".github/workflows/terbit.yml", "utf8").replace(/^\s*#.*$/gm, "");
  assert.match(t, /UJI_SHARD:\s*\$\{\{\s*matrix\.shard\s*\}\}\/(\d+)/, "UJI_SHARD harus i/n dari matriks");
  const n = Number(t.match(/UJI_SHARD:\s*\$\{\{\s*matrix\.shard\s*\}\}\/(\d+)/)[1]);
  const daftar = t.match(/shard:\s*\[([^\]]+)\]/)?.[1].split(",").map(x => Number(x.trim()));
  assert.deepEqual(daftar, Array.from({length: n}, (_, i) => i + 1), "matriks shard harus 1..n tanpa lubang");
  assert.match(t, /uji_ulang\.mjs tests\/warga\/\*\.test\.mjs/);
});
