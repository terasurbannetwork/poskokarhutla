/* HH-10 (RENCANA-UJI T15): fungsi murni layar hulu ke hilir diuji di Node dari berkas keluaran perakit sungguhan (jalan --kering), tanpa DOM. */
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, mkdtempSync} from "node:fs";
import {runInThisContext} from "node:vm";
import {spawnSync} from "node:child_process";
import {tmpdir} from "node:os";
import path from "node:path";
import {sajikan, bukaPeramban, cariChrome, galatNyata} from "./_layar.mjs";
runInThisContext(readFileSync("public/inti/format.js", "utf8") + ";globalThis.fmt = fmt;");
const M = await import("../../public/siklus/hulu_hilir.js");
const SUMBER = readFileSync("public/siklus/hulu_hilir.js", "utf8");
const d = mkdtempSync(path.join(tmpdir(), "hhl-"));
assert.equal(spawnSync("python3", ["-I", "scripts/siklus/hulu_hilir.py", "jalan", "--kering", "--keluar", d], {encoding: "utf8"}).status, 0);
const doc = JSON.parse(readFileSync(path.join(d, "KJ-2025-HHUJI001_hulu_hilir_v1.json"), "utf8")), rg = JSON.parse(readFileSync(path.join(d, "KJ-2025-HHUJI001_hulu_hilir_ringkas.json"), "utf8"));
const das = doc.das[0];

test("format: di bawah 10 ha tampil ~, nol hanya bila dihitung nol, bukan angka = null", () => {
  assert.equal(M.fmtHa(4.2), "~4,2");
  assert.equal(M.fmtHa(0), "0");
  assert.equal(M.fmtHa(null), null);
  assert.equal(M.fmtHa(1234), "1.234");
  assert.equal(M.fmtHa(12000), "12 rb");
  assert.equal(M.fmtPersen(52.34), "52,3 persen");
  assert.equal(M.fmtSelisih(-3.54), "-3,5 poin");
  assert.equal(M.fmtSelisih(12.4), "+12,4 poin");
});

test("label waktu: tahun kejadian terpisah; Y di luar rilis Hansen = belum tercakup, bukan angka", () => {
  const nl = M.namaLabel(doc);
  assert.match(nl.sebelum, /Sebelum 2024/); assert.match(nl.tahun_kejadian, /Tahun kejadian 2024/); assert.match(nl.sesudah, /Sesudah 2024/);
  const luar = M.namaLabel({kejadian: {tahun: 2026, tahun_akhir_hansen: 2025}});
  assert.match(luar.tahun_kejadian, /belum tercakup/); assert.match(luar.sesudah, /Belum tercakup/);
  assert.deepEqual(M.labelAda(das), ["sebelum", "tahun_kejadian", "sesudah"]);
});

test("tabel lereng: hilang selalu bersama porsi hutan awal; kelas tanpa hutan tanpa laju", () => {
  const b = M.barisKelas(das, "lereng", "tahun_kejadian", M.KELAS);
  assert.equal(b.length, 3);
  const curam = b.find(r => r.kelas === ">40");
  assert.ok(curam.porsiHilang != null && curam.porsiHutan != null && curam.selisih != null, "porsi hilang tak berdiri sendiri");
  const tanpa = M.barisKelas({lereng: {turunan: {sebelum: {"<25": {hutan_awal_ha: 0, hilang_ha: 0, porsi_hutan: 0, porsi_hilang: null, laju: null, selisih_porsi: null}}}}}, "lereng", "sebelum", ["<25"])[0];
  assert.equal(tanpa.laju, null); assert.equal(tanpa.alasan, "tidak ada hutan di kelas ini");
  assert.deepEqual(M.barisKelas(das, "lereng", "tidak_ada", M.KELAS), []);
});

test("DEM tidak cukup: kartu menutup angka kelas", () => {
  assert.equal(M.demCukup(das), true);
  assert.equal(M.demCukup({status: "dem_tidak_cukup"}), false);
  assert.match(M.alasanDem({status: "dem_tidak_cukup", alasan: "DEM tidak cukup untuk DAS ini"}), /DEM tidak cukup/);
});

test("enam angka: tanpa nilai = belum dihitung, tidak pernah 0", () => {
  const a = M.enamAngka(rg);
  assert.equal(a.length, 6);
  const hujan = a.find(x => x.nama === "Puncak hujan");
  assert.equal(hujan.nilai, null); assert.equal(hujan.alasan, "belum dihitung");
  assert.ok(a.every(x => x.nilai == null || !/^0( |$)/.test(x.nilai)));
  assert.equal(M.enamAngka(null).every(x => x.nilai === null), true);
});

test("sempadan: empat kelas saling lepas dan berjumlah luas; kelas tahun kejadian null bila belum tercakup", () => {
  const b = M.barisSempadan(das.sempadan);
  assert.equal(b.length, 4);
  assert.ok(Math.abs(b.reduce((a, x) => a + x.ha, 0) - das.sempadan.luas_ha) < 0.5);
  const belum = M.barisSempadan({luas_ha: 100, berhutan: 60, dibuka_tahun_kejadian: null, dibuka_sesudah: null, kritis: 40});
  assert.equal(belum[1].ha, null); assert.equal(belum[1].alasan, "belum tercakup rilis Hansen");
  assert.deepEqual(M.barisSempadan(null), []);
});

test("hujan: IMERG tak terbaca = alasan; dua produk berdampingan, tidak dirata-rata", () => {
  const [im, ch] = M.barisHujan(doc.hujan);
  assert.equal(im.ok, false); assert.match(im.alasan, /EARTHDATA_TOKEN/);
  assert.equal(ch.ok, true); assert.equal(ch.t3, 310.5);
  assert.equal(ch.peringkat, null); assert.equal(ch.peringkatAlasan, "menunggu anggaran");
});

test("genangan per zona: zona tanpa area null, bukan 0", () => {
  const b = M.barisZonaGenangan({ha: {hulu: 0.0, tengah: 8.0, hilir: 42.5}, porsi: {hulu: null, tengah: 15.8, hilir: 84.2}});
  assert.equal(b.find(x => x.zona === "hulu").porsi, null);
  assert.deepEqual(M.barisZonaGenangan(null), []);
});

test("kalimat templat memakai angka berlabel dan lolos daftar kata terlarang", () => {
  const t = M.templat(doc, das, "sebelum");
  assert.ok(t.some(x => /lereng lebih dari 40 persen/.test(x)));
  assert.ok(t.some(x => /Dari hutan yang hilang pada tahun kejadian/.test(x)));
  assert.ok(t.some(x => /Rata-rata DAS menerima 311 mm/.test(x)), t.join("|"));
  for (const x of t) assert.doesNotMatch(x, /\b(menyebabkan|akibat|gara-gara|pemicu|aman|surut|terdampak|memperparah|melindungi)\b/i);
});

test("sumber layar: tanpa kata terlarang, tanpa kaki Sumber, tanpa kepala kalimat temuan, tanpa 'total'", () => {
  assert.doesNotMatch(SUMBER.replace(/\/\*[\s\S]*?\*\//g, ""), /\b(menyebabkan|akibat|gara-gara|pemicu|aman|tidak banjir|surut|terdampak|memperparah|melindungi|karena penebangan)\b/i);
  assert.doesNotMatch(SUMBER, /Sumber: |class:\s*"ex-ft"|"h2"|\bhl\(/);
  assert.doesNotMatch(SUMBER.replace(/\/\*[\s\S]*?\*\//g, ""), /\btotal\b|jumlah_gabungan/);
});

const SID = "a1b2c3d4e5f60718", KJID = "KJ-2025-HHUJI001";
const BARIS = {id: SID, kejadian_id: KJID, model: "hulu_hilir", versi: 1, status: "dihitung", dihitung: Date.now(), diubah: Date.now(), ringkas: rg, galat_kalibrasi: null};
const api = (m, j) => {
  if (j === "/api/staf/saya") return [200, {staf: {peran: ["koordalops"]}}];
  if (j === `/api/siklus/kaji/${SID}`) return [200, {kaji: BARIS, kejadian: {id: KJID, jenis: "banjir", mulai: "2024-11-24", kab4: "1116", fase: "tanggap"}, hasil: doc, hasil_status: "ada", hasil_selaras: true, meja: {catatan: "isian petugas BPBD", baris: []}}];
  return null;
};
const chrome = cariChrome();
test("layar hulu ke hilir di Chrome nyata (1440 dan 390), ganti label tanpa membekukan, lembar cetak A4", {skip: !chrome && "Chrome tidak ditemukan; set CHROME_BIN"}, async () => {
  const pb = await bukaPeramban(), s = await sajikan(api);
  try {
    const T = await pb.tab(); await T.ukuran(1440, 900); await T.buka(`${s.url}/siklus/kaji/${SID}`, {tunggu: "#hh-lereng table"});
    const d = await T.eval(`(() => ({ey: [...document.querySelectorAll('.ex-ey')].map(x => x.innerText), id: [...document.querySelectorAll('section.ex-std')].map(x => x.id), hl: document.querySelectorAll('.hh-kartu .hl, #hh-isi .hl, #hh-kepala .hl').length,
      lereng: document.querySelector('#hh-lereng').innerText, kep: document.querySelector('#hh-kepala').innerText, semua: document.body.innerText, lembar: document.querySelector('.hh-lembar') && getComputedStyle(document.querySelector('.hh-lembar')).display,
      ft: !!document.querySelector('.ex-ft'), met: document.querySelector('#hh-metode').textContent}))()`);
    for (const id of ["hh-kepala", "hh-lereng", "hh-zona", "hh-sempadan", "hh-hujan", "hh-genangan", "hh-metode"]) assert.ok(d.id.includes(id), id);
    assert.equal(d.hl, 0, "kepala kartu tanpa kalimat temuan"); assert.ok(!d.ft); assert.equal(d.lembar, null, "tanpa lembar cetak di layar");
    assert.match(d.lereng, /Sebelum 2024/); assert.match(d.kep, /belum dihitung/); assert.match(d.semua, /EARTHDATA_TOKEN/);
    assert.doesNotMatch(d.semua, /\b(aman|surut|terdampak|tidak banjir|menyebabkan)\b/i); assert.doesNotMatch(d.semua, /\bnull\b|undefined|\bNaN\b|\[object|·|—/);
    assert.match(d.met, /Dari hutan yang hilang pada tahun kejadian/);
    // ganti label: segmen berubah seketika, tabel menyusul
    await T.eval(`[...document.querySelectorAll('#hh-lereng .seg button')].find(b => /Tahun kejadian/.test(b.innerText)).click()`);
    assert.equal(await T.eval(`[...document.querySelectorAll('#hh-lereng .seg button')].find(b => /Tahun kejadian/.test(b.innerText)).getAttribute('aria-pressed')`), "true");
    await T.tungguFungsi(`document.querySelector('#hh-lereng').innerText.includes('Tahun kejadian 2024')`, 3000);
    // cetak: lembar tidak ada di DOM sebelum Cetak ditekan; ada sesudahnya (memuat versi dan data); dilepas di afterprint
    assert.equal(await T.eval(`document.querySelectorAll('.hh-lembar').length`), 0, "lembar tidak dibangun sebelum cetak");
    await T.eval(`window.print = () => {}; [...document.querySelectorAll('#hh-kepala button')].find(b => /Cetak/.test(b.innerText)).click()`);
    const c = await T.eval(`(() => { const l = document.querySelector('.hh-lembar'); return {ada: !!l, induk: l && l.parentElement.tagName, teks: l && l.textContent, mencetak: document.body.classList.contains('hh-mencetak')} })()`);
    assert.ok(c.ada && c.mencetak && c.induk === "BODY"); assert.match(c.teks, /Versi 1/); assert.match(c.teks, /Data dari/);
    await T.eval(`window.dispatchEvent(new Event('afterprint'))`);
    assert.equal(await T.eval(`document.querySelectorAll('.hh-lembar').length + (document.body.classList.contains('hh-mencetak') ? 1 : 0)`), 0, "lembar dilepas sesudah afterprint");
    assert.deepEqual(galatNyata(T), []);
    await T.ukuran(390, 844); await T.buka(`${s.url}/siklus/kaji/${SID}`, {tunggu: "#hh-lereng table"});
    const l = await T.lebihLebar(); assert.ok(l.sw <= l.iw + 1, `gulir mendatar di 390: ${JSON.stringify(l)}`);
    await T.tutup();
  } finally { await s.tutup(); await pb.tutup(); }
});

test("batang: tiap rect punya title; bukan angka tidak digambar", () => {
  assert.match(SUMBER, /createElementNS\(SVG, "title"\)/);
  assert.match(SUMBER, /: tidak ada/);
  assert.doesNotMatch(SUMBER, /\?\? 0\)/);
});
