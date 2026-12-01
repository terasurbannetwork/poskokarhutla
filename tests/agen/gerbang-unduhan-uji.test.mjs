/* Pemilik 1 Des 2026: "Yang kaya gini gausah ada lagi ya" (49 draf-kaji-cepat-*.pdf di ~/Downloads, dua per pre-push).
   SEBAB: Chrome headless di uji menyimpan unduhan ke folder Downloads bawaan. ATURAN: tiap berkas di tests/ yang meluncurkan
   Chrome (--remote-debugging-port) wajib menetapkan setDownloadBehavior (ke profil sementara atau deny). Jalan: node --test tests/agen/gerbang-unduhan-uji.test.mjs */
import test from "node:test";
import assert from "node:assert/strict";
import {readdirSync, readFileSync, statSync} from "node:fs";
import path from "node:path";

const AKAR = path.resolve(import.meta.dirname, "../..");
const semua = d => readdirSync(d).flatMap(n => { const f = path.join(d, n); return statSync(f).isDirectory() ? (n === "fixtures" || n === "node_modules" ? [] : semua(f)) : /\.m?js$/.test(n) ? [f] : []; });
export const melanggar = teks => /--remote-debugging-port/.test(teks) && !/setDownloadBehavior/.test(teks);

test("mode gagal: peluncur Chrome tanpa setDownloadBehavior terdeteksi, yang mengalihkan tidak", () => {
  assert.equal(melanggar('spawn(c, ["--headless=new", "--remote-debugging-port=0"])'), true);
  assert.equal(melanggar('spawn(c, ["--remote-debugging-port=0"]); kirim("Browser.setDownloadBehavior", {behavior: "deny"})'), false);
  assert.equal(melanggar("tanpa peramban"), false);
});

test("repo nyata: tiap peluncur Chrome di tests/ mengalihkan unduhan dari ~/Downloads", () => {
  const salah = semua(path.join(AKAR, "tests")).filter(f => !f.endsWith("gerbang-unduhan-uji.test.mjs") && melanggar(readFileSync(f, "utf8"))).map(f => path.relative(AKAR, f));
  assert.deepEqual(salah, [], `Chrome di uji ini bisa menaruh berkas di ~/Downloads pemilik. Perbaiki: kirim Browser.setDownloadBehavior (allow ke profil sementara, atau deny) sesudah tab dibuka.`);
});
