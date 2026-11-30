/* Cakupan Wilayah BPBD, bagian CW-01 (data/kajian-bnpb/cakupan-wilayah/, RENCANA-UJI UC-7, UC-8, UC-14, UC-16, UC-17): halaman /instansi/dalops,
   wilayah_bpbd di GET /api/instansi/saya, cakupanBpbd, dalamCakupanDalops, dan bakuKab yang diperluas.
   CW-02 (UC-1..UC-6, UC-9, UC-13, UC-15, UC-18, UC-21): GET /api/instansi/dalops/:jenis tersaring wilayah dan daftar izin kolom (src/dalops.js).
   CW-03 (UC-10, UC-11, UC-12, UC-19): GET /api/instansi/dalops/tindak dan /tindak/riwayat baca saja (src/dalops_tindak.js).
   UC-17 (uji meja lama tetap hijau) dibuktikan dengan menjalankan tests/warga/lapor* dan tests/lapor/** apa adanya.
   Jalankan: node --test tests/warga/cakupan_dalops.test.mjs */
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import path from "node:path";
import {siapkan, berantai, ADMIN, sha256} from "./_bnpb.mjs";
import {AKAR} from "./_bantu.mjs";
import {PROFIL_KUNCI, profilAktif} from "./_profil.mjs";
import "../../src/worker.js";
import {susunDefs} from "../../src/instansi.js";
import {entriLaporanCocok, RUTE_DALOPS_BPBD} from "../../src/dalops.js";
import {dlTindakTerkiniProv} from "../../src/hak.js";
import {bakuKab, cakupanBpbd, cakupanMeja, dalamCakupanDalops} from "../../src/lapor_meja_hak.js";

const uji = berantai();
const U = await siapkan("uji-cakupan-dalops", {r2: true, ikat: {PROFIL_KUNCI}}), {DB, mf} = U;
const R2 = await mf.getR2Bucket("MEDIA");
const SANDI = "SandiUji23456789";
let ak = 0, ipN = 0;
const ip = () => ({"cf-connecting-ip": `198.51.100.${(++ipN % 200) + 1}`});
const akun = async (jenis, {tingkat = ["pemprov", "polda", "kodam"].includes(jenis) ? "prov" : "kab", prov = "32", kab = null} = {}) => {
  const id = (++ak).toString(16).padStart(16, "d"), username = `${jenis}dalops${ak}x`, garam = "g".repeat(32);
  await DB.prepare(`INSERT INTO instansi_akun (id, username, jenis, tingkat, wilayah, kunci_wilayah, cakupan, prov, kab, garam, sandi_sha, status, dibuat, nama, nip, jabatan, unit, email, wa, surat, kartu, wajib_ganti)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'aktif', ?, 'PIC Uji', '198001012005011001', 'Kepala', 'BPBD', 'pic@bpbd.go.id', '6281200000000', 1, 1, 0)`)
    .bind(id, username, jenis, tingkat, tingkat === "prov" ? "Provinsi Jawa Barat" : `Pemerintah Kabupaten ${kab}`, `cd${ak}`, JSON.stringify([prov]), tingkat === "kab" ? prov : null, tingkat === "kab" ? kab : null,
      garam, sha256(garam + SANDI), Date.now()).run();
  const r = await mf.dispatchFetch("http://bnpb.lokal/api/instansi/masuk", {method: "POST", headers: {"content-type": "application/json", "x-pb": "1", ...ip()}, body: JSON.stringify({username, sandi: SANDI})});
  assert.equal(r.status, 200, await r.clone().text());
  const sesi = r.headers.getSetCookie().find(c => c.startsWith("sesi_instansi=")).split(";")[0];
  return {id, sesi};
};
const buka = async (j, cookie, h = {}) => { const r = await mf.dispatchFetch("https://centurisk97.id" + j, {redirect: "manual", headers: {...(cookie ? {cookie} : {}), ...ip(), ...h}}); return {s: r.status, ke: r.headers.get("location"), t: await r.text(), h: r.headers}; };

let KAB, PKAB;
uji("UC-8 /instansi/dalops: tanpa sesi 303 ke /instansi; staf (admin) 303 ke /bnpb/dalops; akun polres 403; BPBD bersesi profil 200 berkas Dalops yang sama", async () => {
  const t = await buka("/instansi/dalops"); assert.equal(t.s, 303); assert.equal(t.ke, "/instansi");
  const s = await buka("/instansi/dalops", null, ADMIN); assert.equal(s.s, 303); assert.equal(s.ke, "/bnpb/dalops");
  const pol = await akun("polres", {kab: "Bogor"}), p = await buka("/instansi/dalops", pol.sesi); assert.equal(p.s, 403, p.t);
  KAB = await akun("pemkab", {kab: "Bogor"}); PKAB = await profilAktif(DB, KAB.id);
  const ok = await buka("/instansi/dalops", `${KAB.sesi}; ${PKAB.cookie}`); assert.equal(ok.s, 200, ok.t.slice(0, 200));
  const judul = readFileSync(path.join(AKAR, "public/bnpb/dalops.html"), "utf8").match(/<title>[^<]*<\/title>/)[0];
  assert.ok(ok.t.includes(judul), "berkas halaman sama dengan /bnpb/dalops (D5)"); assert.match(ok.h.get("cache-control"), /no-store/);
  const pemirsa = await buka("/instansi/dalops", "sesi_pemirsa=" + "e".repeat(64)); assert.equal(pemirsa.s, 303); assert.equal(pemirsa.ke, "/instansi");
});

uji("UC-7 sesi akun BPBD tanpa sesi profil: /instansi/dalops 303 ke /instansi (layar pilih profil)", async () => {
  const r = await buka("/instansi/dalops", KAB.sesi); assert.equal(r.s, 303); assert.equal(r.ke, "/instansi");
});

uji("UC-14 GET /api/instansi/saya: wilayah_bpbd hanya bila sesi profil aktif; tanpa nama PIC atau id di dalamnya", async () => {
  const tanpa = await U.api("GET", "/api/instansi/saya", undefined, {cookie: KAB.sesi}); assert.equal(tanpa.s, 200, tanpa.t); assert.equal(tanpa.j.wilayah_bpbd, undefined);
  const dengan = await U.api("GET", "/api/instansi/saya", undefined, {cookie: `${KAB.sesi}; ${PKAB.cookie}`}); assert.equal(dengan.s, 200, dengan.t);
  assert.deepEqual(dengan.j.wilayah_bpbd, {tingkat: "kab", prov: "32", kab: "bogor", label: "BPBD Kabupaten Bogor"});
  const prov = await akun("pemprov"), pp = await profilAktif(DB, prov.id);
  assert.deepEqual((await U.api("GET", "/api/instansi/saya", undefined, {cookie: `${prov.sesi}; ${pp.cookie}`})).j.wilayah_bpbd, {tingkat: "prov", prov: "32", kab: null, label: "BPBD Provinsi Jawa Barat"});
  const lain = await akun("pemkab", {kab: "Garut"});   // sesi profil milik akun lain tidak memberi wilayah
  const x = await U.api("GET", "/api/instansi/saya", undefined, {cookie: `${lain.sesi}; ${PKAB.cookie}`}); assert.equal(x.j.wilayah_bpbd, undefined);
  const pol = await akun("polda"); assert.equal((await U.api("GET", "/api/instansi/saya", undefined, {cookie: pol.sesi})).j.wilayah_bpbd, undefined);
});

uji("dalamCakupanDalops (ALGORITMA 2): prov, kab, (provinsi), kode PP.KK ditolak, bentuk rusak ditolak", () => {
  const kab = cakupanBpbd({jenis: "pemkab", tingkat: "kab", prov: "32", kab: "Bogor", status: "aktif"}), prov = cakupanBpbd({jenis: "pemprov", tingkat: "prov", prov: "32", status: "aktif"});
  assert.equal(cakupanBpbd, cakupanMeja, "alias, bukan salinan (D3)");
  assert.equal(dalamCakupanDalops(kab, "32|Bogor"), true); assert.equal(dalamCakupanDalops(kab, "32|Kabupaten Bogor"), true);
  assert.equal(dalamCakupanDalops(kab, "32|Kota Bogor"), false, "Kota Bogor bukan Kabupaten Bogor"); assert.equal(dalamCakupanDalops(kab, "32|Bandung"), false);
  assert.equal(dalamCakupanDalops(kab, "31|Bogor"), false); assert.equal(dalamCakupanDalops(kab, "32|(provinsi)"), "provinsi", "Q2 bawaan");
  assert.equal(dalamCakupanDalops(prov, "32|Kota Bogor"), true); assert.equal(dalamCakupanDalops(prov, "32|(provinsi)"), true); assert.equal(dalamCakupanDalops(prov, "31|Bogor"), false);
  const kode = cakupanBpbd({jenis: "pemkab", tingkat: "kab", prov: "32", kab: "32.01", wilayah: "Kab Bogor", status: "aktif"});
  assert.equal(dalamCakupanDalops(kode, "32|Bogor"), false, "tanpa tebakan kode ke nama"); assert.equal(dalamCakupanDalops(kode, "32|(provinsi)"), "provinsi");
  for (const x of [null, undefined, "", "32", "3|Bogor", "ab|Bogor", "Bogor|32"]) assert.equal(dalamCakupanDalops(kab, x), false, String(x));
  assert.equal(dalamCakupanDalops(null, "32|Bogor"), false);
});

uji("bakuKab diperluas: Administrasi dibuang, alias logbook_bersih.py dipetakan; bentuk lama tidak berubah", () => {
  assert.equal(bakuKab("Administrasi Kepulauan Seribu"), "kepulauan seribu"); assert.equal(bakuKab("Kepulauan Seribu"), "kepulauan seribu");
  assert.equal(bakuKab("Kota Administrasi Jakarta Selatan"), "kota jakarta selatan"); assert.equal(bakuKab("Kota Jakarta Selatan"), "kota jakarta selatan");
  assert.equal(bakuKab("Kab. Toba Samosir"), "toba"); assert.equal(bakuKab("Toba"), "toba"); assert.equal(bakuKab("Kota Makasar"), "kota makassar");
  assert.equal(bakuKab("Kab. Lima Puluh"), "lima puluh kota"); assert.equal(bakuKab("Kabupaten  Bogor "), "bogor"); assert.equal(bakuKab("Kota Bogor"), "kota bogor");
  /* alias Python tercermin lengkap (sisi kiri tanpa "Kab.") */
  const py = readFileSync(path.join(AKAR, "scripts/data/logbook_bersih.py"), "utf8"), blok = py.slice(py.indexOf("ALIAS_KAB = {"), py.indexOf("}", py.indexOf("ALIAS_KAB = {")));
  const pasang = [...blok.matchAll(/"([^"]+)":\s*"([^"]+)"/g)];
  assert.ok(pasang.length >= 10, "daftar alias terbaca");
  for (const [, a, b] of pasang) assert.equal(bakuKab(a), bakuKab(b), `${a} -> ${b}`);
});

uji("UC-16 tiap nama kab/kota hasil buat massal cocok tepat satu kunci public/geo/kabupaten di provinsinya (termasuk Kepulauan Seribu dan Toba)", () => {
  const defs = susunDefs(JSON.parse(readFileSync(path.join(AKAR, "public/banjir/data/pusat_kec.json"), "utf8"))).filter(d => d.jenis === "pemkab" || d.jenis === "pemkot");
  const geo = {}; for (const f of readdirSync(path.join(AKAR, "public/geo/kabupaten")).filter(f => /^\d{2}\.json$/.test(f))) geo[f.slice(0, 2)] = JSON.parse(readFileSync(path.join(AKAR, "public/geo/kabupaten", f), "utf8")).features.map(x => bakuKab(x.properties.kab));
  const salah = defs.filter(d => (geo[d.prov] || []).filter(k => k === bakuKab(d.kab)).length !== 1).map(d => `${d.prov}|${d.kab}`);
  assert.deepEqual(salah, []);
  assert.ok(defs.some(d => d.kab === "Administrasi Kepulauan Seribu") && defs.some(d => d.kab === "Toba"));
  assert.ok(defs.length > 500);
});

/* ---------------- CW-02: data Dalops untuk BPBD ---------------- */
const kuki = async a => `${a.sesi}; ${(await profilAktif(DB, a.id)).cookie}`;
const ambilB = async (j, cookie) => U.api("GET", j, undefined, cookie ? {cookie} : {});
/* baris karangan berbentuk keluaran scripts/data/dalops_banjir.py baris() + rakit(), ditambah kolom yang tidak boleh keluar */
const B = (id, kab_kode, x = {}) => ({id, prov: "Jawa Barat", prov_kode: kab_kode[0]?.slice(0, 2) ?? "", kab: kab_kode.map(k => k.split("|")[1]), kab_kode, mulai: "2026-11-20", pertama: "2026-11-20",
  terakhir: "2026-11-26", n_laporan: 3, kk: 10, jiwa: 40, mengungsi: null, kk_u: null, rumah_terendam: null, n_kec: 1, n_desa: 2, tinggi_cm: 30, surut: false, kondisi: "Air masih tergenang",
  kec: ["Cibinong"], desa: [{nama: "Pakansari", kec: "Cibinong", kk: 5, jiwa: 20, tinggi_cm: 30, rahasia_desa: "x"}],
  riwayat: [{tgl: "2026-11-26", kk: 10, jiwa: 40, kk_u: null, jiwa_u: null, n_kec: 1, n_desa: 2, tinggi_cm: 30, surut: false, kondisi: "masih tergenang", desa: [], upaya: ["Asesmen"], terlibat: ["TNI"], kebutuhan: [], kendala: [], teks_logbook: "asli"}],
  upaya: ["Asesmen"], terlibat: ["TNI"], kebutuhan: ["Sembako"], kendala: [], upaya_tgl: "2026-11-26", pusat: {lat: -6.5, lon: 106.8, dasar: "pusat_desa", kd: "32.01.01.2001", nama_petugas: "x"},
  luar: {label: "ada berita", tautan: "https://contoh.id"}, ...x});
const BERKAS = {v: 1, dibuat: "2026-11-26T07:00+07:00", hari: "2026-11-26", sumber: "Logbook Pusdalops BNPB", rahasia: {nama_petugas: "Budi"}, kabar_dicek: "2026-11-26",
  kejadian: [B("A1", ["32|Bogor"], {nama_petugas: "Budi Santoso", teks_logbook: "teks asli logbook"}), B("A2", ["32|Kota Bogor"]), B("A3", ["32|Bandung"]), B("A4", ["31|Kota Administrasi Jakarta Selatan"]),
    B("A5", ["32|Bogor", "31|Kota Administrasi Jakarta Selatan"]), B("A6", ["32|(provinsi)"]), B("A7", []), {id: "A8", kab: ["Bogor"], surut: false}]};
let BOGOR, JABAR, JAKSEL, BANDUNG;
uji("UC-1 UC-2 UC-3 UC-4 UC-5 /api/instansi/dalops/banjir tersaring per wilayah; lintas kab ke tiap kab; (provinsi) bertanda tingkat_provinsi; tanpa kab_kode tidak pernah", async () => {
  await R2.put("dalops/banjir.json", JSON.stringify(BERKAS));
  BOGOR = await kuki(await akun("pemkab", {kab: "Bogor"})); JABAR = await kuki(await akun("pemprov"));
  JAKSEL = await kuki(await akun("pemkot", {prov: "31", kab: "Kota Administrasi Jakarta Selatan"})); BANDUNG = await kuki(await akun("pemkab", {kab: "Bandung"}));
  const id = r => r.j.kejadian.map(k => k.id + (k.tingkat_provinsi ? "*" : ""));
  const b = await ambilB("/api/instansi/dalops/banjir", BOGOR); assert.equal(b.s, 200, b.t);
  assert.deepEqual(id(b), ["A1", "A5", "A6*"], "UC-1 Kota Bogor tidak ikut; UC-4 (provinsi) berlabel");
  assert.deepEqual(b.j.cakupan, {tingkat: "kab", prov: "32", kab: "bogor", label: "BPBD Kabupaten Bogor"});
  assert.equal(b.h.get("cache-control"), "private, no-store"); assert.match(b.h.get("vary"), /cookie/i);
  assert.deepEqual(id(await ambilB("/api/instansi/dalops/banjir", JABAR)), ["A1", "A2", "A3", "A5", "A6"], "UC-2 seluruh prov 32, tanpa prov 31; akun provinsi tanpa tanda tingkat_provinsi");
  assert.deepEqual(id(await ambilB("/api/instansi/dalops/banjir", JAKSEL)), ["A4", "A5"], "UC-3 lintas kab tampil ke Jakarta Selatan");
  assert.deepEqual(id(await ambilB("/api/instansi/dalops/banjir", BANDUNG)), ["A3", "A6*"], "UC-3 lintas Bogor-Jaksel tidak ke Bandung");
  for (const c of [BOGOR, JABAR, JAKSEL, BANDUNG]) assert.ok(!id(await ambilB("/api/instansi/dalops/banjir", c)).some(x => /^A[78]/.test(x)), "UC-5 tanpa kab_kode tidak dikirim");
});

uji("UC-6 UC-21 daftar izin: kolom nama_petugas, teks_logbook, luar, kunci atas rahasia dan kabar_dicek tidak ada; kolom izin baris() dan rakit() utuh", async () => {
  const b = await ambilB("/api/instansi/dalops/banjir", BOGOR), t = JSON.stringify(b.j);
  for (const x of ["nama_petugas", "teks_logbook", "Budi", "rahasia", "kabar_dicek", "\"luar\"", "contoh.id", "rahasia_desa"]) assert.ok(!t.includes(x), x);
  assert.deepEqual(Object.keys(b.j).sort(), ["cakupan", "dibuat", "hari", "kejadian", "sumber", "v"]);
  const a1 = b.j.kejadian[0];
  assert.deepEqual(Object.keys(a1).sort(), ["desa", "id", "jiwa", "kab", "kab_kode", "kec", "kebutuhan", "kendala", "kk", "kk_u", "kondisi", "mengungsi", "mulai", "n_desa", "n_kec", "n_laporan",
    "pertama", "prov", "prov_kode", "pusat", "riwayat", "rumah_terendam", "surut", "terakhir", "terlibat", "tinggi_cm", "upaya", "upaya_tgl"].sort());
  assert.deepEqual(a1.pusat, {lat: -6.5, lon: 106.8, dasar: "pusat_desa", kd: "32.01.01.2001"}); assert.deepEqual(a1.desa, [{nama: "Pakansari", kec: "Cibinong", kk: 5, jiwa: 20, tinggi_cm: 30}]);
  assert.deepEqual(Object.keys(a1.riwayat[0]).sort(), ["desa", "jiwa", "jiwa_u", "kebutuhan", "kendala", "kk", "kk_u", "kondisi", "n_desa", "n_kec", "surut", "terlibat", "tgl", "tinggi_cm", "upaya"].sort());
  /* jenis BARU (gempa): md, hilang, status_darurat ikut */
  await R2.put("dalops/gempa.json", JSON.stringify({v: 1, hari: "2026-11-26", kejadian: [B("G1", ["32|Bogor"], {md: 2, hilang: 1, status_darurat: "Tanggap Darurat s.d. 30 Nov"})]}));
  const g = (await ambilB("/api/instansi/dalops/gempa", BOGOR)).j.kejadian[0]; assert.deepEqual([g.md, g.hilang, g.status_darurat], [2, 1, "Tanggap Darurat s.d. 30 Nov"]);
  /* sembilan jenis dari pembuat yang sama (scripts/data/dalops_banjir.py JENIS_BOLEH): tiap rute tersaring dan berdaftar izin, kunci R2 tidak bocor antarjenis */
  for (const j of ["karhutla", "cuaca", "kekeringan", "gelombang", "permukiman", "gunungapi", "longsor"]) {
    await R2.put(`dalops/${j}.json`, JSON.stringify({v: 1, hari: "2026-11-26", kejadian: [B(j + "1", ["32|Bogor"], {nama_petugas: "Budi"}), B(j + "2", ["32|Bandung"])]}));
    const r = await ambilB(`/api/instansi/dalops/${j}`, BOGOR); assert.equal(r.s, 200, j);
    assert.deepEqual(r.j.kejadian.map(k => k.id), [j + "1"], j); assert.ok(!r.t.includes("Budi"), j);
  }
  await R2.delete("dalops/longsor.json");
});

uji("UC-9 UC-18 jenis tak dikenal 404 tanpa baca R2; udara 404 belum tersedia untuk BPBD; berkas belum ada 404; tanpa sesi profil 401; polres 403; tanpa POST", async () => {
  await R2.put("dalops/rahasia.json", JSON.stringify({kejadian: [B("R1", ["32|Bogor"])]})); await R2.put("dalops/udara.json", JSON.stringify({kejadian: [B("U1", ["32|Bogor"])]}));
  const r = await ambilB("/api/instansi/dalops/rahasia", BOGOR); assert.equal(r.s, 404); assert.ok(!r.t.includes("R1"));
  const u = await ambilB("/api/instansi/dalops/udara", BOGOR); assert.equal(u.s, 404); assert.match(u.j.galat, /belum tersedia untuk BPBD/); assert.ok(!u.t.includes("U1"));
  assert.equal((await ambilB("/api/instansi/dalops/longsor", BOGOR)).s, 404, "belum diunggah");
  const kab = await akun("pemkab", {kab: "Garut"}), tp = await ambilB("/api/instansi/dalops/banjir", kab.sesi); assert.equal(tp.s, 401); assert.equal(tp.j.profil_perlu, true);
  assert.equal((await ambilB("/api/instansi/dalops/banjir")).s, 401);
  const pol = await akun("polres", {kab: "Bogor"}); assert.equal((await ambilB("/api/instansi/dalops/banjir", pol.sesi)).s, 403);
  const p = await U.api("POST", "/api/instansi/dalops/banjir", {}, {cookie: BOGOR, "x-pb": "1"}); assert.ok([404, 405].includes(p.s), String(p.s));
});

uji("UC-13 rute staf /api/dalops/* sesudah bacaR2: jawaban sama byte demi byte dengan berkas R2", async () => {
  const mentah = JSON.stringify(BERKAS, null, 1);
  await R2.put("dalops/karhutla.json", mentah);
  const r = await mf.dispatchFetch("http://bnpb.lokal/api/dalops/karhutla", {headers: ADMIN}); assert.equal(r.status, 200);
  assert.equal(await r.text(), mentah); assert.equal(r.headers.get("cache-control"), "private, no-store"); assert.ok(Date.parse(r.headers.get("x-diperbarui")));
  const l = await mf.dispatchFetch("http://bnpb.lokal/api/dalops/udara", {headers: ADMIN}); assert.equal(l.status, 200, "udara tetap terbuka untuk staf"); await l.text();
});

uji("UC-15 rekap laporan: entri Bogor dan tingkat provinsi ke BPBD Bogor; Bandung tidak; entri tak cocok tidak ke BPBD mana pun; hari kosong tetap", async () => {
  const lap = {versi: 1, diperbarui: 1764100000000, rahasia: "x", hari: [
    {tanggal: "2026-11-26", diterima: 1, jam: "07.42", status: "ok", laporan: 9, menonjol: 4, lewat: 0, pengirim: "6281200000000", kejadian: [
      {jenis: "banjir", prov: "Jawa Barat", lokasi: "Kabupaten Bogor", tempat: "", sifat: "baru", status: "belum", judul: "teks mentah"},
      {jenis: "banjir", prov: "32", lokasi: "Bandung", tempat: "Kab. Bandung", sifat: "baru", status: "belum"},
      {jenis: "karhutla", prov: "32", lokasi: "", tempat: "Prov. Jawa Barat", sifat: "pengkinian", status: "berjalan"},
      {jenis: "longsor", prov: "Jawa Barat", lokasi: "", tempat: "", sifat: "baru", status: "belum"},
      {jenis: "banjir", prov: "Negeri Antah", lokasi: "Bogor", tempat: "Kab. Bogor", sifat: "baru", status: "belum"},
      {jenis: "banjir", prov: "32", lokasi: "Bogor", tempat: "Kota Bogor", sifat: "baru", status: "belum"}]},
    {tanggal: "2026-11-25", diterima: 2, jam: "07.40", status: "ok", laporan: 2, menonjol: 1, lewat: 0, kejadian: [{jenis: "banjir", prov: "35", lokasi: "Lamongan", tempat: "Kab. Lamongan"}]}]};
  const kosong = await ambilB("/api/instansi/dalops/laporan", BOGOR); assert.equal(kosong.s, 200); assert.deepEqual(kosong.j.hari, [], "belum ada rekap: kosong, bukan 404");
  await R2.put("dalops/laporan.json", JSON.stringify(lap));
  const b = await ambilB("/api/instansi/dalops/laporan", BOGOR); assert.equal(b.s, 200, b.t);
  assert.deepEqual(b.j.hari.map(h => h.kejadian.map(e => (e.tempat || e.lokasi) + (e.tingkat_provinsi ? "*" : ""))), [["Kabupaten Bogor", "Prov. Jawa Barat*"], []], "hari kosong sesudah disaring tetap dikirim");
  const t = JSON.stringify(b.j); for (const x of ["rahasia", "pengirim", "6281200000000", "judul", "teks mentah"]) assert.ok(!t.includes(x), x);
  assert.deepEqual(Object.keys(b.j).sort(), ["cakupan", "diperbarui", "hari", "versi"]);
  const prov = (await ambilB("/api/instansi/dalops/laporan", JABAR)).j.hari[0].kejadian.map(e => e.tempat || e.lokasi);
  assert.deepEqual(prov, ["Kabupaten Bogor", "Kab. Bandung", "Prov. Jawa Barat", "Kota Bogor"], "provinsi: semua entri cocok di prov 32, tanpa entri tak cocok");
  const bdg = (await ambilB("/api/instansi/dalops/laporan", BANDUNG)).j.hari[0].kejadian.map(e => e.tempat || e.lokasi); assert.deepEqual(bdg, ["Kab. Bandung", "Prov. Jawa Barat"]);
  assert.ok(!JSON.stringify((await ambilB("/api/instansi/dalops/laporan", JAKSEL)).j.hari).includes("Bogor"));
});

/* ---------------- CW-03: Usulan langkah baca saja ---------------- */
uji("UC-10 UC-19 /api/instansi/dalops/tindak: hanya kunci banjir|32|Bogor|* untuk BPBD Bogor, tanpa catatan dan tanpa nama pengisi", async () => {
  const kini = Date.now(), tulis = (kunci, status, catatan, oleh, w) => DB.batch([
    DB.prepare("INSERT INTO dl_tindak (kunci, status, catatan, oleh, waktu) VALUES (?, ?, ?, ?, ?)").bind(kunci, status, catatan, oleh, w),
    DB.prepare("INSERT INTO dl_tindak_log (kunci, status, catatan, langkah, oleh, waktu) VALUES (?, ?, ?, ?, ?, ?)").bind(kunci, status, catatan, "Buka posko", oleh, w)]);
  await tulis("banjir|32|Bogor|posko", "proses", "catatan internal staf", "staf:s1s1s1s1s1s1s1s1", kini - 1000);
  await tulis("banjir|32|Kota Bogor|posko", "belum", "lain", "admin:x", kini - 900);
  await tulis("banjir|31|Kota Administrasi Jakarta Selatan|evakuasi", "selesai", null, "admin:x", kini - 800);
  await tulis("banjir|32|(provinsi)|pantau", "belum", "prov", "admin:x", kini - 700);
  const r = await ambilB("/api/instansi/dalops/tindak", BOGOR); assert.equal(r.s, 200, r.t);
  assert.deepEqual(r.j.butir.map(b => b.kunci).sort(), ["banjir|32|(provinsi)|pantau", "banjir|32|Bogor|posko"]); assert.equal(r.j.boleh_tulis, false);
  for (const b of r.j.butir) { assert.deepEqual(Object.keys(b).sort(), ["kunci", "oleh_nama", "status", "waktu"]); assert.equal(b.oleh_nama, "Pusdalops BNPB"); }
  assert.ok(!r.t.includes("catatan internal") && !r.t.includes("staf:")); assert.equal(r.h.get("cache-control"), "private, no-store"); assert.match(r.h.get("vary"), /cookie/i);
  assert.deepEqual((await ambilB("/api/instansi/dalops/tindak", JAKSEL)).j.butir.map(b => b.kunci), ["banjir|31|Kota Administrasi Jakarta Selatan|evakuasi"]);
  assert.equal((await ambilB("/api/instansi/dalops/tindak")).s, 401);
});

uji("UC-11 riwayat: kunci kab lain 403; kab sendiri tanpa nama staf, catatan, dan teks langkah; kunci rusak 400", async () => {
  const q = k => ambilB("/api/instansi/dalops/tindak/riwayat?kunci=" + encodeURIComponent(k), BOGOR);
  assert.equal((await q("banjir|32|Kota Bogor|posko")).s, 403); assert.equal((await q("banjir|31|Kota Administrasi Jakarta Selatan|evakuasi")).s, 403);
  assert.equal((await q("rusak")).s, 400);
  const r = await q("banjir|32|Bogor|posko"); assert.equal(r.s, 200, r.t);
  assert.deepEqual(r.j.map(x => Object.keys(x).sort()), [["oleh_nama", "status", "waktu"]]); assert.equal(r.j[0].oleh_nama, "Pusdalops BNPB");
  assert.ok(!/catatan internal|Buka posko|staf:/.test(r.t));
  assert.equal((await q("banjir|32|(provinsi)|pantau")).s, 200, "tingkat provinsi ikut Q2");
});

uji("UC-12 POST /api/instansi/dalops/tindak ditolak tanpa tulisan D1", async () => {
  const n = await U.n("dl_tindak_log");
  const r = await U.api("POST", "/api/instansi/dalops/tindak", {kunci: "banjir|32|Bogor|posko", status: "selesai"}, {cookie: BOGOR, "x-pb": "1"});
  assert.ok([404, 405].includes(r.s), String(r.s)); assert.equal(await U.n("dl_tindak_log"), n);
});

/* ---------------- perbaikan QA keamanan (27 Nov 2026) ---------------- */
uji("QA-6a Laporan Masuk akun kab: lokasi polos ambigu (Solok, Bogor) tidak ditebak; tempat atau lokasi berawalan Kab/Kota cocok tepat; akun provinsi tetap menerima", () => {
  const ck = (kab, prov = "13") => cakupanBpbd({jenis: kab.startsWith("Kota") ? "pemkot" : "pemkab", tingkat: "kab", prov, kab, status: "aktif"});
  const kabSolok = ck("Solok"), kotaSolok = ck("Kota Solok"), provSb = cakupanBpbd({jenis: "pemprov", tingkat: "prov", prov: "13", status: "aktif"});
  const e = (lokasi, tempat = "") => ({jenis: "banjir", prov: "13", lokasi, tempat});
  for (const c of [kabSolok, kotaSolok]) assert.equal(entriLaporanCocok(c, e("Solok")), false, `lokasi polos "Solok" tidak ke ${c.label}`);
  assert.equal(entriLaporanCocok(kabSolok, e("Solok", "Kab. Solok")), true); assert.equal(entriLaporanCocok(kotaSolok, e("Solok", "Kab. Solok")), false);
  assert.equal(entriLaporanCocok(kotaSolok, e("Solok", "Kota Solok")), true); assert.equal(entriLaporanCocok(kabSolok, e("Solok", "Kota Solok")), false);
  assert.equal(entriLaporanCocok(kotaSolok, e("Kota Solok")), true, "lokasi berawalan Kota: utuh"); assert.equal(entriLaporanCocok(kabSolok, e("Kabupaten Solok")), true);
  assert.equal(entriLaporanCocok(provSb, e("Solok")), true, "akun provinsi tetap menerima lokasi polos");
  const kabBogor = ck("Bogor", "32"), kotaBogor = ck("Kota Bogor", "32"), b = (lokasi, tempat = "") => ({jenis: "banjir", prov: "32", lokasi, tempat});
  for (const c of [kabBogor, kotaBogor]) assert.equal(entriLaporanCocok(c, b("Bogor")), false, c.label);
  assert.equal(entriLaporanCocok(kabBogor, b("Bogor", "Kab. Bogor")), true); assert.equal(entriLaporanCocok(kotaBogor, b("Bogor", "Kota Bogor")), true);
  assert.equal(entriLaporanCocok(kabBogor, b("Bogor", "Kota Bogor")), false); assert.equal(entriLaporanCocok(kotaBogor, b("", "Prov. Jawa Barat")), "provinsi");
});

uji("QA-6b Laporan Masuk BPBD: hitungan nasional hari (laporan, menonjol, lewat) tidak dikirim; staf tetap menerima berkas utuh", async () => {
  await R2.put("dalops/laporan.json", JSON.stringify({versi: 1, diperbarui: 1764100000001, hari: [{tanggal: "2026-11-27", diterima: 1, jam: "07.40", status: "ok", laporan: 31, menonjol: 12, lewat: 3,
    kejadian: [{jenis: "banjir", prov: "32", lokasi: "Bogor", tempat: "Kab. Bogor", sifat: "baru", status: "belum"}, {jenis: "banjir", prov: "32", lokasi: "Bogor", tempat: "", sifat: "baru", status: "belum"}]}]}));
  for (const c of [BOGOR, JABAR]) {
    const r = await ambilB("/api/instansi/dalops/laporan", c); assert.equal(r.s, 200, r.t);
    assert.deepEqual(Object.keys(r.j.hari[0]).sort(), ["diterima", "jam", "kejadian", "status", "tanggal"]);
  }
  assert.deepEqual((await ambilB("/api/instansi/dalops/laporan", BOGOR)).j.hari[0].kejadian.map(e => e.tempat), ["Kab. Bogor"], "lokasi polos Bogor tidak ke Kab. Bogor");
  assert.equal((await ambilB("/api/instansi/dalops/laporan", JABAR)).j.hari[0].kejadian.length, 2);
  const s = await (await mf.dispatchFetch("http://bnpb.lokal/api/dalops/laporan", {headers: ADMIN})).json(); assert.equal(s.hari[0].menonjol, 12, "rute staf tidak berubah");
});

uji("QA-7 Usulan langkah BPBD disaring provinsi di SQL sebelum LIMIT: rentang kunci banjir|PP|, tanpa catatan dan pengisi", async () => {
  const w = Date.now() - 500;
  await DB.batch([DB.prepare("INSERT INTO dl_tindak (kunci, status, catatan, oleh, waktu) VALUES ('banjir|33|Cilacap|posko', 'proses', 'x', 'admin:x', ?)").bind(w),
    DB.prepare("INSERT INTO dl_tindak (kunci, status, catatan, oleh, waktu) VALUES ('banjirx|32|Bogor|posko', 'proses', 'x', 'admin:x', ?)").bind(w)]);
  const r = await dlTindakTerkiniProv({DB}, 0, "32");
  assert.ok(r.length >= 3 && r.every(x => x.kunci.startsWith("banjir|32|")), r.map(x => x.kunci).join());
  assert.deepEqual(Object.keys(r[0]).sort(), ["kunci", "status", "waktu"], "tanpa catatan dan oleh");
  assert.ok((await dlTindakTerkiniProv({DB}, 0, "33")).every(x => x.kunci.startsWith("banjir|33|")));
  assert.deepEqual((await ambilB("/api/instansi/dalops/tindak", BOGOR)).j.butir.map(b => b.kunci).sort(), ["banjir|32|(provinsi)|pantau", "banjir|32|Bogor|posko"], "hasil rute tetap tepat per kab");
});

uji("QA-8 saringan Dalops BPBD disimpan Cache API per wilayah dan etag berkas: get dan parse sekali, hit tanpa cakupan tersimpan, berkas baru = kunci baru, wilayah lain tidak tercampur", async () => {
  /* Miniflare uji berjalan dengan cache: false, jadi rute dipanggil langsung dengan caches.default tiruan (Map) dan R2 uji yang dihitung bacaan badannya */
  const simpan = new Map(), asli = Object.getOwnPropertyDescriptor(globalThis, "caches");
  Object.defineProperty(globalThis, "caches", {configurable: true, value: {default: {match: async q => simpan.get(q.url)?.clone(), put: async (q, r) => { simpan.set(q.url, r.clone()); }}}});
  let baca = 0; const MEDIA = {head: k => R2.head(k), get: k => { baca++; return R2.get(k); }};
  const panggil = async cookie => { const r = await RUTE_DALOPS_BPBD["GET /api/instansi/dalops/kekeringan"]({DB, MEDIA}, new Request("https://centurisk97.id/api/instansi/dalops/kekeringan", {headers: {cookie}}), null, Date.now()); return {s: r.status, j: await r.json(), h: r.headers}; };
  try {
    const berkas = {v: 1, hari: "2026-11-27", kejadian: [B("C1", ["32|Bogor"]), B("C2", ["32|Bandung"])]};
    await R2.put("dalops/kekeringan.json", JSON.stringify(berkas));
    const pertama = await panggil(BOGOR); assert.equal(pertama.s, 200); assert.deepEqual(pertama.j.kejadian.map(k => k.id), ["C1"]); assert.equal(baca, 1);
    const kunci = [...simpan.keys()]; assert.equal(kunci.length, 1); assert.match(kunci[0], /^https:\/\/dalops-bpbd\.invalid\/v\d+\/kekeringan\/kab\/32\/\/bogor\//, "kunci = wilayah + etag di host sintetis");
    const tersimpan = await simpan.get(kunci[0]).clone().json(); assert.equal(tersimpan.cakupan, undefined, "cakupan akun tidak ikut tersimpan");
    const kedua = await panggil(BOGOR); assert.equal(baca, 1, "hit: badan R2 tidak dibaca dan tidak di-parse ulang"); assert.deepEqual(kedua.j, pertama.j, "cakupan ditempel per permintaan");
    assert.equal(kedua.h.get("cache-control"), "private, no-store");
    assert.deepEqual((await panggil(BANDUNG)).j.kejadian.map(k => k.id), ["C2"], "wilayah lain: kunci lain"); assert.equal(baca, 2);
    await R2.put("dalops/kekeringan.json", JSON.stringify({...berkas, kejadian: [B("C3", ["32|Bogor"])]}));
    assert.deepEqual((await panggil(BOGOR)).j.kejadian.map(k => k.id), ["C3"], "berkas berganti: etag baru, saringan baru"); assert.equal(baca, 3);
    assert.equal((await panggil("")).s, 401, "hak dicek sebelum cache"); assert.equal(baca, 3);
  } finally { if (asli) Object.defineProperty(globalThis, "caches", asli); else delete globalThis.caches; }
});
