/* Dalops mode BPBD (/instansi/dalops), paket data/kajian-bnpb/cakupan-wilayah: tiket CW-04, gerbang GC-6 (RENCANA-UJI), DESAIN-TEKNIS 6.
   Uji murni tanpa peramban:
   1. pagar panggilan H.bolehBpbd: rute staf dan tulisan ditolak, kelompok "tetap diambil" dan berkas publik lolos;
   2. tiap panggilan fetch di public/bnpb/dalops*.js masuk tepat satu kelompok DESAIN-TEKNIS 6 (panggilan baru tanpa kelompok ditolak);
   3. cabang BPBD di dalops.js: dasar API, identitas, menu, pagar dipasang sebelum panggilan pertama, bagian staf tidak dirakit;
   4. mode staf (/bnpb/dalops) tetap memakai /api/dalops dan menu Pusdalops;
   5. kelompok baris tingkat provinsi (Q2) dan saringan status.json ke wilayah akun. */
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import "../../public/bnpb/dalops_hitung.js";

const H = globalThis.DalopsHitung;
const akar = new URL("../../public/bnpb/", import.meta.url);
const baca = f => readFileSync(new URL(f, akar), "utf8");
const BERKAS = readdirSync(akar).filter(f => /^dalops.*\.js$/.test(f)).sort();
const ASAL = "https://centurisk97.id";

/* DESAIN-TEKNIS 6: tiga kelompok. STAF = tidak dirakit untuk BPBD (panggilannya tidak pernah dilakukan); TETAP = tetap diambil; publik = jalur bukan /api/ */
const STAF = [/^\/api\/logbook\//, /^\/api\/meja\//, /^\/api\/akademisi\//, /^\/api\/dampak-peringatan\/desa$/, /^\/api\/siklus\//, /^\/api\/peta-situs$/,
  /^\/api\/dalops(\/|$)/, /^\/api\/inarisk\/dampak$/];
const TETAP = [/^\/api\/instansi\//, /^\/api\/lapor\/meja(\/rekon)?$/, /^\/api\/dampak-peringatan\/(ringkas|status)$/];
const kelompok = p => [!p.startsWith("/api/") && "publik", STAF.some(r => r.test(p)) && "staf", TETAP.some(r => r.test(p)) && "tetap"].filter(Boolean);

test("GC-6 pagar: rute staf dan semua tulisan ditolak di mode BPBD", () => {
  for (const u of ["/api/logbook/hari?tgl=2026-11-26", "/api/meja/catatan?meja=dampak&status=diverifikasi", "/api/meja/catatan/12", "/api/meja/saya", "/api/akademisi/saya",
    "/api/dampak-peringatan/desa?kab=3201", "/api/siklus/kejadian?batas=20&jenis=banjir", "/api/siklus/kejadian/KJ1/lifeline", "/api/peta-situs", "/api/dalops/banjir",
    "/api/dalops/tindak", "/api/dalops/laporan", "/api/meja/dummy", "/api/dalops/laporan/dummy", "/data/../api/meja/saya", ASAL + "/api/logbook/hari"])
    assert.equal(H.bolehBpbd(u, "GET", ASAL), false, u);
  for (const [u, m] of [["/api/instansi/dalops/tindak", "POST"], ["/api/dalops/tindak", "POST"], ["/api/meja/catatan/7", "POST"], ["/api/inarisk/dampak", "POST"], ["/data/bpbd.json", "PUT"]])
    assert.equal(H.bolehBpbd(u, m, ASAL), false, `${m} ${u}`);
});

test("GC-6 pagar: kelompok tetap diambil dan berkas publik lolos", () => {
  for (const u of ["/api/instansi/dalops/banjir", "/api/instansi/dalops/tindak", "/api/instansi/dalops/tindak/riwayat?kunci=banjir%7C32%7CBogor%7Cposko", "/api/instansi/saya",
    "/api/instansi/peta-situs", "/api/lapor/meja", "/api/lapor/meja/rekon?dari=2025-10-24&sampai=2026-11-27", "/api/dampak-peringatan/ringkas", "/api/dampak-peringatan/status",
    "/data/bpbd.json", "/banjir/data/status.json", "/gempa/data/inatews_katalog.json", "/lambang/kabkota.json", "/geo/kabupaten/32.json", "/inti/wilayah_bpbd.js",
    "https://tiles.openfreemap.org/styles/positron"])
    assert.equal(H.bolehBpbd(u, "GET", ASAL), true, u);
  assert.equal(H.bolehBpbd("/api/instansi/saya", undefined, ASAL), true, "metode kosong = GET");
});

test("GC-6: tiap fetch di dalops*.js masuk tepat satu kelompok DESAIN-TEKNIS 6", () => {
  const tanpa = [];
  for (const f of BERKAS) {
    const src = baca(f);
    for (const m of src.matchAll(/fetch\(\s*(?:"([^"]*)"|`([^`$]*))/g)) {
      const p = (m[1] ?? m[2]).split("?")[0];
      if (!p.startsWith("/")) continue;   // fetch(u) lewat pembantu: alamatnya diuji di pemanggil
      const k = kelompok(p);
      if (k.length !== 1) tanpa.push(`${f}: ${p} -> ${k.join(",") || "tanpa kelompok"}`);
    }
    for (const m of src.matchAll(/["'`](\/api\/[^"'`?$]*)/g)) if (m[1] !== "/api/" && kelompok(m[1]).length !== 1) tanpa.push(`${f}: ${m[1]} -> tanpa kelompok`);   // "/api/" polos = awalan di pagar, bukan rute
  }
  assert.deepEqual(tanpa, []);
});

test("GC-6 cabang BPBD dalops.js: dasar API, identitas, menu, pagar sebelum panggilan pertama", () => {
  const src = baca("dalops.js");
  assert.match(src, /const BPBD = location\.pathname\.startsWith\("\/instansi\/"\);/);
  assert.match(src, /const DASAR = BPBD \? "\/api\/instansi\/dalops" : "\/api\/dalops";/);
  /* identitas dari /api/instansi/saya lewat satu janji bersama di inti (dariInstansi), tanpa salinan nama atau kalimat kosong (cakupan-wilayah D3, D10) */
  assert.match(src, /WB = await m\.dariInstansi\(\); m\.pasangCss\(\);/, "identitas dari dariInstansi() wilayah_bpbd.js");
  assert.match(baca("../inti/wilayah_bpbd.js"), /fetch\("\/api\/instansi\/saya"/, "dariInstansi memanggil /api/instansi/saya");
  assert.ok(!/namaWil|replace\(\/\^BPBD/.test(src), "salinan namaDaerah di dalops.js");
  assert.match(src, /teks: WBM\.kosong\(WB, benda\)/, "kalimat kosong dari inti");
  assert.match(src, /teks: gagal \? WBM\.belumTermuat\(WB\) : WBM\.kosong\(WB, "gunung api"\)/, "batas gagal dimuat tertulis belum termuat, bukan kosong");
  const db = baca("data_bencana.js");
  assert.match(db, /const w = await mod\.dariInstansi\(\); if \(!w\) return null;/, "Data Bencana: wilayah dari dariInstansi()");
  assert.ok(!/document\.createElement\("link"\)[^\n]*wilayah_bpbd\.css/.test(db), "Data Bencana menyalin pasangCss");
  assert.equal((db.match(/requestAnimationFrame\(\(\) => setTimeout\(\(\) => terap\(true\), 0\)\)/g) || []).length, 2, "klik pil Data Bencana: terap(true) ditunda (INP)");
  assert.match(src, /fetch\("\/api\/instansi\/peta-situs"/, "menu dari /api/instansi/peta-situs");
  assert.match(src, /const MP = BPBD \? null : window\.MenuPusdalops;/, "menu Pusdalops tidak dipakai di mode BPBD");
  assert.equal((src.match(/window\.MenuPusdalops/g) || []).length, 1, "semua pemakaian menu Pusdalops lewat MP");
  /* rute staf yang tidak dirakit tidak muncul di dalops.js sama sekali (modulnya tidak dipanggil di mode BPBD, dicek di bawah) */
  for (const r of ["/api/logbook", "/api/meja/", "/api/akademisi/", "/api/dampak-peringatan/desa", "/api/siklus/", "/api/peta-situs\""]) assert.ok(!src.includes(r), r);
  /* data Dalops selalu lewat DASAR; satu-satunya /api/dalops literal adalah POST staf di dalam penjaga !BPBD */
  const lit = [...src.matchAll(/"\/api\/dalops[^"]*"/g)].map(m => m.index);
  assert.equal(lit.length, 2, "DASAR staf dan POST tindak");
  const post = src.indexOf('fetch("/api/dalops/tindak", {method: "POST"');
  assert.ok(post > 0 && src.lastIndexOf("if (d.boleh_tulis && !BPBD)", post) > src.lastIndexOf("function bukaTL", post), "POST tindak hanya di dalam penjaga !BPBD");
  assert.match(src, /boleh_tulis: !BPBD && !!d\.boleh_tulis/, "Usulan langkah baca saja di mode BPBD");
  /* pagar dipasang di awal pemeriksaan akses, sebelum fetch DASAR pertama */
  const mulai = src.lastIndexOf("(async () => {");
  const pagar = src.indexOf("if (BPBD) { pagarFetch(); lepasMenuStaf(); }", mulai), awal = src.indexOf('fetch(DASAR + "/banjir"', mulai);
  assert.ok(pagar > mulai && awal > pagar, "pagarFetch() sebelum panggilan pertama");
  assert.match(src, /window\.fetch = \(masuk, opsi\) => \{[\s\S]{0,300}H\.bolehBpbd\(url, metode, location\.origin\)/);
});

test("GC-6: modul yang memanggil rute staf tidak dirakit di mode BPBD", () => {
  const src = baca("dalops.js");
  const tab = src.match(/const TAB_STAF = new Set\(\[([^\]]*)\]\)/)?.[1] || "";
  for (const k of ["laporan_masuk", "laporan", "udara"]) assert.ok(tab.includes(`"${k}"`), `tab ${k} tidak dirakit`);   // Laporan Masuk: logbook, meja, akademisi, dummy; Laporan: arsip WA
  assert.match(src, /if \(BPBD\) for \(let i = TAB\.length - 1; i >= 0; i--\) if \(TAB_STAF\.has\(TAB\[i\]\[0\]\)\) TAB\.splice\(i, 1\);/);
  assert.match(src, /function bagianLifeline\(\) \{\s*if \(BPBD \|\|/, "Lifeline (/api/siklus) tidak dirakit");
  assert.match(src, /function bagianTren\(\) \{\s*if \(!window\.DalopsTren \|\| BPBD\)/, "tren logbook nasional tidak dirakit");
  assert.match(src, /if \(!BPBD\) for \(const x of kel\) if \(!x\.surut && x\.luar\)/, "Kabar luar tidak dirakit");
  assert.match(src, /const sekitarDesa = x => !BPBD &&/, "hitung /api/inarisk/dampak tidak dipanggil");
  assert.match(baca("dalops_gunungapi.js"), /g\.DampakRadius && !U\.bpbd/, "gunung api tanpa /api/inarisk/dampak");
  const dd = baca("dalops_dampak.js");
  assert.match(dd, /kartuPeta, U\.bpbd \? null : kartuTabel/, "tabel per desa tidak dirakit");
  assert.match(dd, /function isiKab\(\) \{\s*if \(U\.bpbd\) return;/, "/api/dampak-peringatan/desa tidak dipanggil");
});

test("mode staf tetap: /bnpb/dalops memakai /api/dalops, menu Pusdalops, tombol tulis", () => {
  const src = baca("dalops.js");
  assert.match(src, /slot = MP \|\| BPBD \?/);
  assert.match(src, /grup\("Bencana", "banjir"\)/);
  assert.match(src, /const tombolWA = \(x, teks, apa\) => BPBD \? null :/);
  const html = readFileSync(new URL("dalops.html", akar), "utf8");
  assert.match(html, /<script src="\/bnpb\/menu_pusdalops\.js\?v=\d+"><\/script>/);
});

test("kelompok: baris tingkat provinsi dikunci di PP|(provinsi) dan bertanda; berkas staf tanpa kunci baru", () => {
  const baris = {id: "a", prov: "Jawa Barat", prov_kode: "32", kab: ["Jawa Barat"], kab_kode: ["32|Bekasi", "32|(provinsi)"], mulai: "2026-11-20", terakhir: "2026-11-25", surut: false, tingkat_provinsi: true};
  const [x] = H.kelompok([baris], "2026-11-26");
  assert.equal(x.kab_kode, "32|(provinsi)");
  assert.equal(x.nama, "Jawa Barat");
  assert.equal(x.tingkat_provinsi, true);
  const [y] = H.kelompok([{...baris, tingkat_provinsi: undefined}], "2026-11-26");
  assert.equal(y.kab_kode, "32|Bekasi");
  assert.ok(!Object.hasOwn(y, "tingkat_provinsi"), "bentuk staf tidak berubah");
});

test("saringStatus: status.json dipersempit ke kecamatan wilayah akun", () => {
  const st = {hari: ["2026-11-27"], kec: {"32|Bogor|Cibinong": {b: [2]}, "32|Bekasi|Tambun": {b: [1]}, "11|Aceh Barat|Johan Pahlawan": {b: [3]}}};
  const kab = H.saringStatus(st, k => k === "32|Bogor"), prov = H.saringStatus(st, k => k.startsWith("32|"));
  assert.deepEqual(Object.keys(kab.kec), ["32|Bogor|Cibinong"]);
  assert.deepEqual(Object.keys(prov.kec).sort(), ["32|Bekasi|Tambun", "32|Bogor|Cibinong"]);
  assert.deepEqual(kab.hari, st.hari);
  assert.equal(H.saringStatus(null, () => true), null);
});

test("dibi_tren.js: event wilayah-bpbd mengunci provinsi dan kab; tanpa event perilaku lama", () => {
  const src = baca("dibi_tren.js");
  assert.match(src, /document\.addEventListener\("wilayah-bpbd"/);
  assert.match(src, /const jepitWB = \(\) => \{ if \(!WB\) return false;/, "tanpa event: tidak mengubah saringan");
  assert.match(src, /function gambar\(\) \{ if \(jepitWB\(\)\)/, "tiap gambar ulang kembali ke wilayah akun");
  assert.match(src, /sProv\.disabled = !!WB/);
});
