/* Uji layar /lapor/hari-ini (LK-06) di Chrome sungguhan: saring provinsi (pilihan dari nama provinsi di kartu) dan saring jenis bekerja bersama.
   Server Node kecil menyajikan public/ apa adanya dan menjawab /api/lapor/hari-ini dengan kartu buatan. Tanpa Chrome seluruh berkas dilewati. */
import {test, before, after} from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import {readFileSync, existsSync} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {bukaPeramban, cariChrome} from "../bnpb/_peramban.mjs";

const PUB = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../public");
const MIME = {".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png", ".html": "text/html; charset=utf-8"};
const kartu = (id, jenis, prov, kab) => ({id, jenis, judul: `${jenis} di ${kab}`, lokasi: {desa: "Desa Contoh", kec: "Kecamatan Contoh", kab, prov}, titik: null,
  waktu: Date.now() - 36e5, verifikasi: {oleh: `BPBD ${kab}`, waktu: Date.now() - 18e5}, dampak: {}});
const BARIS = [kartu("a".repeat(16), "Banjir", "Riau", "Kota Pekanbaru"), kartu("b".repeat(16), "Tanah longsor", "Riau", "Kab. Kampar"), kartu("c".repeat(16), "Banjir", "Jawa Barat", "Kab. Bogor")];
const CHROME = cariChrome();

if (!CHROME) test("uji layar hari-ini DILEWATI: Chrome tidak ditemukan", {skip: "tidak ada Chrome/Chromium (set CHROME_BIN)"}, () => {});
else {
  let srv, base, br, tab, baris = BARIS;
  before(async () => {
    srv = http.createServer((q, s) => {
      const u = new URL(q.url, "http://x");
      if (u.pathname === "/api/lapor/hari-ini") { s.setHeader("content-type", "application/json"); return s.end(JSON.stringify({baris, jumlah: baris.length, dibuat: Date.now(), jendela_jam: 24})); }
      const f = path.join(PUB, u.pathname === "/lapor/hari-ini" ? "lapor/hari-ini.html" : u.pathname);
      if (f.startsWith(PUB) && existsSync(f) && !f.endsWith("/")) { s.setHeader("content-type", MIME[path.extname(f)] || "application/octet-stream"); return s.end(readFileSync(f)); }
      s.statusCode = 404; s.end();
    });
    await new Promise(ok => srv.listen(0, "127.0.0.1", ok)); base = "http://127.0.0.1:" + srv.address().port;
    br = await bukaPeramban(CHROME); tab = await br.tab();
  });
  after(async () => { await tab?.tutup(); await br?.tutup(); srv?.close(); });
  /* textContent, bukan innerText: kartu di luar layar dilewati innerText (content-visibility) */
  const kartuTampil = () => tab.eval("document.querySelectorAll('#daftar article.hi-kartu').length");
  const teks = () => tab.eval("document.querySelector('#daftar').textContent");

  test("saring provinsi: pilihan dari kartu, berlabel, menyaring daftar bersama saring jenis", async () => {
    baris = BARIS; await tab.buka(base + "/lapor/hari-ini"); await tab.tungguFungsi("document.querySelector('#daftar')?.getAttribute('aria-busy') === 'false'", 15000);
    assert.equal(await tab.eval("document.querySelector('#kotakProv').hidden"), false, "dua provinsi: saringan tampil");
    assert.equal(await tab.eval("document.querySelector('label[for=saringProv]').textContent"), "Provinsi", "label terlihat dan terikat");
    assert.deepEqual(await tab.eval("[...document.querySelectorAll('#saringProv option')].map(o => o.textContent)"), ["Semua provinsi", "Jawa Barat", "Riau"]);
    assert.equal(await kartuTampil(), 3); assert.match(await teks(), /Pekanbaru/); assert.match(await teks(), /Bogor/);
    await tab.eval("(() => { const s = document.querySelector('#saringProv'); s.value = 'Riau'; s.dispatchEvent(new Event('change', {bubbles: true})); })()");
    await tab.tungguFungsi("!document.querySelector('#daftar').textContent.includes('Bogor')", 5000);
    assert.equal(await kartuTampil(), 2); assert.match(await teks(), /Pekanbaru/); assert.match(await teks(), /Kampar/);
    await tab.klikTeks("#saring .hi-chip", "^Banjir$");
    await tab.tungguFungsi("!document.querySelector('#daftar').textContent.includes('Kampar')", 5000);
    assert.match(await teks(), /Pekanbaru/); assert.doesNotMatch(await teks(), /Bogor|Kampar/, "provinsi dan jenis berlaku bersama");
    await tab.eval("(() => { const s = document.querySelector('#saringProv'); s.value = ''; s.dispatchEvent(new Event('change', {bubbles: true})); })()");
    await tab.tungguFungsi("document.querySelector('#daftar').textContent.includes('Bogor')", 5000);
    assert.doesNotMatch(await teks(), /Kampar/, "Semua provinsi: saring jenis tetap berlaku");
    assert.equal(await kartuTampil(), 2, "dua kartu banjir dari dua provinsi");
  });

  test("satu provinsi: saringan provinsi tidak tampil", async () => {
    baris = BARIS.slice(0, 2); await tab.buka(base + "/lapor/hari-ini"); await tab.tungguFungsi("document.querySelector('#daftar')?.getAttribute('aria-busy') === 'false'", 15000);
    assert.equal(await tab.eval("document.querySelector('#kotakProv').hidden"), true);
  });
}
