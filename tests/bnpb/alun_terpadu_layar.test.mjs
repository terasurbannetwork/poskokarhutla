/* AT-03 (sisi layar), AT-12: bukti statis. Perilaku peramban dibuktikan di tinjau lokal dan tests/bnpb/layar.test.mjs. */
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const baca = f => readFileSync(new URL("../../public/" + f, import.meta.url), "utf8");
const js = baca("bnpb/alun-alun.js"), html = baca("bnpb/alun-alun.html"), pim = baca("admin/pimpinan.js");

test("L-1: form tulis memilih kabupaten dari daftar dan mengirim kode kab4, bukan teks", () => {
  assert.match(html, /<select name="kab4" id="tKab">/);
  assert.match(js, /kamus\.json/);
  assert.match(js, /\.\.\.\(d\.kab4 \? \{kab4: d\.kab4\} : \{\}\)/);
  assert.doesNotMatch(js, /kab: d\.kab/);
});
test("L-3: riwayat, lembaga per balasan, tautan kejadian, Belum selesai tanpa dialog bawaan", () => {
  for (const k of ["u.riwayat", "x.lembaga", "u.kejadian", "/api/alun/buka/", "Belum selesai", "Memproses…"]) assert.ok(js.includes(k), k);
  assert.doesNotMatch(js, /\b(alert|prompt|confirm)\(/);
  assert.doesNotMatch(js, /x\.label/);
});
test("L-4 dan L-5: kartu Alun-alun pimpinan dari rekap, kepala nama seksi, tanpa titik tengah", () => {
  assert.ok(pim.includes("/api/alun/rekap?tingkat=ringkas"));
  assert.ok(pim.includes('["aln", "Alun-alun", "pesan"'));
  assert.doesNotMatch(pim, /\/api\/alun\/admin/);
  assert.ok(pim.includes("Rekap belum tersedia."));
  assert.ok(!pim.includes("·") && !js.includes("·"));
});
