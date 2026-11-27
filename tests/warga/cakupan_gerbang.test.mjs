/* Cakupan Wilayah BPBD, gerbang halaman dan atribut wilayah (data/kajian-bnpb/cakupan-wilayah/, RENCANA-UJI UG-*; tiket CW-01).
   Worker utuh di workerd (Miniflare) + D1 sungguhan, migrasi apa adanya; akun dan sesi profil lewat sisipan D1 langsung (tests/warga/_profil.mjs).
   Catatan rancangan: UG-2 lama menulis /laporan dan /operasi ditolak, tetapi KEPUTUSAN-CAKUPAN K9, K11, D20, D22 (menang atas dokumen lain) membuka tab Operasi
   dan /laporan untuk BPBD; uji di bawah mengikuti KEPUTUSAN. Jalankan: node --test tests/warga/cakupan_gerbang.test.mjs */
import assert from "node:assert/strict";
import path from "node:path";
import {existsSync, readFileSync} from "node:fs";
import {siapkan, berantai, ADMIN, sha256} from "./_bnpb.mjs";
import {AKAR} from "./_bantu.mjs";
import {PROFIL_KUNCI, profilAktif} from "./_profil.mjs";
import "../../src/worker.js";
import {arahBpbd, HALAMAN_BPBD, TAB_BPBD, TAB_BPBD_BENCANA, TAB_BPBD_PREDIKSI, bolehHalaman, HTML_RUTE} from "../../src/gerbang_halaman.js";
import {kukiProfil} from "../../src/profil_sesi.js";
import {K} from "../../src/profil_konst.js";
import {akunDariProfil} from "../../src/instansi.js";
import {sandiPeranTulis, mkCabutSesiAkun} from "../../src/hak.js";

/* aset dengan ETag, supaya pembuangan ETag pada halaman beratribut bisa diuji (UG-8) */
const asetKu = async req => {
  const p = decodeURIComponent(new URL(req.url).pathname), f = path.join(AKAR, "public", p);
  if (req.headers.get("if-none-match") === '"aset-uji"') return new Response(null, {status: 304, headers: {etag: '"aset-uji"'}});   // validasi bersyarat seperti ASSETS (butir QA 5)
  return existsSync(f) && f.startsWith(path.join(AKAR, "public")) && !p.endsWith("/") ? new Response(readFileSync(f), {headers: {etag: '"aset-uji"'}}) : new Response("tidak ada", {status: 404});
};
const uji = berantai();
const U = await siapkan("uji-cakupan-gerbang", {asetKu, ikat: {PROFIL_KUNCI}}), {DB, mf} = U;
const KUNCI = "https://centurisk97.id", LAIN = "http://bpbd.lokal";
let ak = 0, ipN = 0;
const akun = async (jenis, {tingkat = jenis === "pemprov" || jenis === "polda" ? "prov" : "kab", prov = "32", kab = null, status = "aktif"} = {}) => {
  const id = (++ak).toString(16).padStart(16, "c"), username = `${jenis}cakup${ak}x`, garam = "g".repeat(32);
  await DB.prepare(`INSERT INTO instansi_akun (id, username, jenis, tingkat, wilayah, kunci_wilayah, cakupan, prov, kab, garam, sandi_sha, status, dibuat, nama, nip, jabatan, unit, email, wa, surat, kartu, wajib_ganti)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PIC Uji', '198001012005011001', 'Kepala', 'BPBD', 'pic@bpbd.go.id', '6281200000000', 1, 1, 0)`).bind(id, username, jenis, tingkat, tingkat === "prov" ? "Provinsi Jawa Barat" : `Pemerintah Kabupaten ${kab}`, `cw${ak}`, JSON.stringify([prov]),
    tingkat === "kab" ? prov : null, tingkat === "kab" ? kab : null, garam, sha256(garam + "SandiUji23456789"), status, Date.now()).run();
  return id;
};
const buka = (j, cookie, host = KUNCI) => mf.dispatchFetch(host + j, {redirect: "manual", headers: {...(cookie ? {cookie} : {}), "cf-connecting-ip": `198.51.100.${(++ipN % 200) + 1}`}});
const halaman = async (j, cookie, host) => { const r = await buka(j, cookie, host); return {s: r.status, ke: r.headers.get("location"), h: r.headers, t: await r.text()}; };
const atribut = (t, nama) => { const m = t.match(new RegExp(`<html[^>]*\\s${nama}="([^"]*)"`)); return m ? m[1].replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&") : null; };
const wilayah = t => { const a = atribut(t, "data-bpbd-wilayah"); return a == null ? null : JSON.parse(a); };

let KAB, PROV, PKAB, PPROV;
uji("siapan: akun BPBD kab Bogor dan BPBD provinsi Jawa Barat, masing-masing satu profil aktif bersesi", async () => {
  KAB = await akun("pemkab", {kab: "Bogor"}); PROV = await akun("pemprov");
  PKAB = await profilAktif(DB, KAB, {nama: "Rina Putri"}); PPROV = await profilAktif(DB, PROV, {nama: "Agus Salim"});
  assert.ok(PKAB.cookie.startsWith("sesi_profil=") && PPROV.cookie.startsWith("sesi_profil="));
});

uji("UG-1 sesi profil BPBD membuka peta utama, banjir, gempa, prediksi, monitor di host terkunci dengan data-bpbd-wilayah; data-bpbd-tab per halaman (peta utama, bencana, prediksi; monitor tanpa daftar)", async () => {
  for (const j of ["/", "/peta", "/banjir", "/banjir/", "/gempa", "/prediksi", "/monitor"]) {
    const r = await halaman(j, PKAB.cookie); assert.equal(r.s, 200, `${j}: ${r.s} ${r.ke}`);
    assert.deepEqual(wilayah(r.t), {tingkat: "kab", prov: "32", kab: "bogor", label: "BPBD Kabupaten Bogor"}, j);
    const tab = atribut(r.t, "data-bpbd-tab");
    const harap = j === "/" || j === "/peta" ? TAB_BPBD : j.startsWith("/banjir") ? TAB_BPBD_BENCANA.banjir : j === "/gempa" ? TAB_BPBD_BENCANA.gempa : j === "/prediksi" ? TAB_BPBD_PREDIKSI.kab : null;
    assert.equal(tab, harap ? harap.join(",") : null, j);
  }
  const p = await halaman("/", PPROV.cookie); assert.equal(p.s, 200);
  assert.deepEqual(wilayah(p.t), {tingkat: "prov", prov: "32", kab: null, label: "BPBD Provinsi Jawa Barat"});
  const tab = atribut(p.t, "data-bpbd-tab").split(",");
  for (const t of ["saham", "ringkasan", "posko", "informasi", "kompleks", "satelit", "tentang", "foto"]) assert.ok(!tab.includes(t), `tab ${t} tidak untuk BPBD (Saham, TAB_SEMBUNYI)`);
  for (const t of ["peta", "dalops", "insight", "berita", "tren", "dampak", "metode", "sim", "monitor", "operasi", "pelaporan"]) assert.ok(tab.includes(t), `tab ${t} untuk BPBD (Q12, K9, K11)`);
});

uji("UG-2 halaman yang tidak diizinkan dan berkas .html yang dibuka langsung 303 ke /instansi", async () => {
  for (const j of ["/saham", "/bnpb/saham", "/direktori", "/ai", "/index.html", "/banjir/index.html", "/dokumen", "/ringkasan", "/prediksi/ringkas", "/semua"]) {
    const r = await halaman(j, PKAB.cookie); assert.equal(r.s, 303, j); assert.equal(r.ke, "/instansi", j);
  }
});

uji("UG-2b jalur eksplisit lolos: pesisir, cuaca, gunung api, kekeringan, udara, kompleks, simulasi kejadian, tab Operasi dan Laporan", async () => {
  const sim = await halaman("/cuaca/simulasi", PKAB.cookie); assert.equal(sim.s, 303); assert.equal(sim.ke, "/cuaca/", "tab nasional halaman bencana -> Peta halaman itu (TAB_BPBD_BENCANA)");
  for (const j of ["/pesisir", "/cuaca", "/cuaca/kejadian", "/gunungapi", "/kekeringan", "/udara", "/banjir/peta", "/kompleks", "/sim/K0001", "/operasi", "/pelaporan", "/dalops"]) {
    const r = await halaman(j, PKAB.cookie); assert.equal(r.s, 200, `${j}: ${r.s} ${r.ke}`); assert.ok(wilayah(r.t), j);
  }
});

uji("UG-15 /paparan hanya BPBD provinsi; /laporan untuk keduanya; /laporan-bnpb 303 ke /instansi untuk keduanya", async () => {
  const k = await halaman("/paparan", PKAB.cookie); assert.equal(k.s, 303); assert.equal(k.ke, "/instansi");
  assert.equal((await halaman("/paparan", PPROV.cookie)).s, 200);
  for (const c of [PKAB.cookie, PPROV.cookie]) {
    assert.equal((await halaman("/laporan", c)).s, 200);
    const b = await halaman("/laporan-bnpb", c); assert.equal(b.s, 303); assert.equal(b.ke, "/instansi");
  }
});

uji("UG-3 sesi akun tanpa profil, sesi profil akun dicabut, sesi profil kedaluwarsa: 303 ke /masuk", async () => {
  const tanpa = await halaman("/", "sesi_instansi=" + "a".repeat(64)); assert.equal(tanpa.s, 303); assert.equal(tanpa.ke, "/masuk?ke=%2F");
  const c = await akun("pemkab", {kab: "Bandung"}), pc = await profilAktif(DB, c, {baru: true});
  assert.equal((await halaman("/banjir", pc.cookie)).s, 200);
  await DB.prepare("UPDATE instansi_akun SET status = 'dicabut' WHERE id = ?").bind(c).run();
  const cabut = await halaman("/banjir", pc.cookie); assert.equal(cabut.s, 303); assert.equal(cabut.ke, "/masuk?ke=%2Fbanjir");
  const d = await akun("pemkab", {kab: "Garut"}), pd = await profilAktif(DB, d, {baru: true});
  await DB.prepare("UPDATE instansi_sesi_profil SET kedaluwarsa = ? WHERE sesi_sha = ?").bind(Date.now() - 1, sha256(pd.token)).run();
  const basi = await halaman("/", pd.cookie); assert.equal(basi.s, 303); assert.equal(basi.ke, "/masuk?ke=%2F");
});

uji("UG-9 profil wajib ganti PIN: halaman peta 303 ke /masuk dan Monitor 401", async () => {
  const c = await akun("pemkab", {kab: "Cianjur"}), pc = await profilAktif(DB, c, {baru: true, wajibGanti: 1});
  const r = await halaman("/", pc.cookie); assert.equal(r.s, 303); assert.equal(r.ke, "/masuk?ke=%2F");
  const m = await U.api("GET", "/api/monitor", undefined, {cookie: pc.cookie}); assert.equal(m.s, 401, m.t);
});

uji("UG-4 tanpa kuki dan admin tidak berubah: tamu 303 ke /masuk, admin tanpa atribut BPBD", async () => {
  const t = await halaman("/banjir", null); assert.equal(t.s, 303); assert.equal(t.ke, "/masuk?ke=%2Fbanjir");
  const a = await mf.dispatchFetch(KUNCI + "/", {redirect: "manual", headers: {...ADMIN, cookie: PKAB.cookie}}), at = await a.text();
  assert.equal(a.status, 200); assert.equal(atribut(at, "data-bpbd-wilayah"), null, "admin tidak ditandai, sama dengan pemirsa");
});

uji("UG-5 pengunjung tanpa kuki membuka /lapor/: tanpa atribut BPBD; dengan sesi profil atribut ditulis", async () => {
  const t = await halaman("/lapor/", null); assert.equal(t.s, 200); assert.equal(atribut(t.t, "data-bpbd-wilayah"), null);
  const b = await halaman("/lapor/", PKAB.cookie); assert.equal(b.s, 200); assert.equal(wilayah(b.t).prov, "32");
});

uji("UG-8 halaman beratribut: private, no-store, vary cookie, tanpa ETag di host terkunci dan host lain; atribut tanpa nama, id, atau token", async () => {
  for (const host of [KUNCI, LAIN]) {
    const r = await halaman("/lapor/", PKAB.cookie, host); assert.equal(r.s, 200, host);
    assert.equal(r.h.get("cache-control"), "private, no-store", host); assert.match(r.h.get("vary") || "", /cookie/i, host); assert.equal(r.h.get("etag"), null, host);
    assert.deepEqual(Object.keys(wilayah(r.t)).sort(), ["kab", "label", "prov", "tingkat"]);
    const html = r.t.match(/<html[^>]*>/)[0];
    for (const rahasia of [PKAB.nama, KAB, PKAB.id, PKAB.token]) assert.ok(!html.includes(rahasia), `atribut tidak memuat ${rahasia}`);
  }
  const anon = await halaman("/lapor/", null, LAIN); assert.equal(anon.h.get("etag"), '"aset-uji"', "tanpa sesi: aset apa adanya");
});

uji("UG-10 GET /api/peta-situs dengan sesi profil BPBD: pintu instansi (memuat /instansi/dalops) dan halaman peta yang diizinkan; tamu tanpa pintu instansi", async () => {
  const r = await mf.dispatchFetch(KUNCI + "/api/peta-situs", {headers: {cookie: PKAB.cookie}}), m = await r.json();
  assert.equal(r.status, 200);
  const pintu = m.map(p => p.pintu), rute = m.flatMap(p => p.grup.flatMap(g => g.butir.map(b => b.rute)));
  assert.ok(pintu.includes("instansi"), pintu.join()); assert.ok(rute.includes("/instansi/dalops"));
  for (const j of ["/", "/banjir", "/prediksi", "/monitor"]) assert.ok(rute.includes(j), `menu memuat ${j}`);
  assert.ok(!rute.includes("/prediksi/ringkas"), "halaman di luar HALAMAN_BPBD tidak di menu");
  const tamu = await (await mf.dispatchFetch(KUNCI + "/api/peta-situs")).json();
  assert.ok(!tamu.some(p => p.pintu === "instansi"));
});

uji("UG-7, UG-11 Monitor lewat sesi profil saja: GET 200 tersaring wilayah akun; POST baca tercatat di log profil (catatKerja)", async () => {
  const id16 = () => [...crypto.getRandomValues(new Uint8Array(8))].map(b => b.toString(16).padStart(2, "0")).join(""), t = Date.now() - 36e5, ids = {};
  for (const [k, prov] of [["jabar", "32"], ["riau", "14"]]) {
    ids[k] = id16();
    await DB.prepare("INSERT INTO tugas_api (id, prov, kab, kec, lat, lon, level, n24, luas_ha, dibuat, terakhir_terdeteksi, status, dummy) VALUES (?, ?, 'Bogor', 'Kec Uji', -6.5, 106.8, 3, 10, 50, ?, ?, 'buka', 0)").bind(ids[k], prov, t, t).run();
  }
  const g = await U.api("GET", "/api/monitor", undefined, {cookie: PPROV.cookie}); assert.equal(g.s, 200, g.t);
  assert.equal(g.j.pihak, "bpbd"); assert.ok(g.j.tugas.some(x => x.id === ids.jabar)); assert.ok(!g.j.tugas.some(x => x.id === ids.riau), "tugas provinsi lain tidak ada");
  const sebelum = await U.n("instansi_profil_log", `akun_id = '${PROV}' AND jenis = 'kerja'`);
  const p = await U.api("POST", "/api/monitor/baca", {tugas: [ids.jabar]}, {cookie: PPROV.cookie, "x-pb": "1", origin: "http://bnpb.lokal"}); assert.equal(p.s, 200, p.t); assert.equal(p.j.dicatat, 1);
  assert.equal(await U.n("instansi_profil_log", `akun_id = '${PROV}' AND jenis = 'kerja' AND rute = 'POST /api/monitor/baca'`), sebelum + 1);
  assert.equal(await U.n("monitor_baca", `tugas_id = '${ids.jabar}' AND pihak = 'bpbd'`), 1);
});

uji("UG-6 kuki profil: terbit di Path / dengan penghapus tiga Path lama lebih dulu; hapus di keempatnya", () => {
  assert.deepEqual(K.KUKI_PATH, ["/"]);
  const t = kukiProfil("f".repeat(64), 43200), h = kukiProfil("", 0), jalur = c => c.match(/Path=([^;]+)/)[1];
  assert.deepEqual(t.map(jalur), ["/instansi", "/api/instansi", "/api/lapor", "/"]);
  assert.ok(t.slice(0, 3).every(c => c.startsWith("sesi_profil=;") && c.includes("Max-Age=0")), "penghapus Path lama");
  assert.ok(t[3].startsWith("sesi_profil=" + "f".repeat(64)) && t[3].includes("Max-Age=43200"), "kuki baru terakhir");
  assert.ok(h.every(c => c.startsWith("sesi_profil=;") && c.includes("Max-Age=0"))); assert.deepEqual(h.map(jalur).sort(), ["/", "/api/instansi", "/api/lapor", "/instansi"]);
  for (const c of [...t, ...h]) for (const f of ["HttpOnly", "Secure", "SameSite=Lax"]) assert.ok(c.includes(f), f);
});

uji("arahBpbd murni dan bolehHalaman cermin gerbang (D17, D19); GC-7 tiap jalur HALAMAN_BPBD dikenal HTML_RUTE dan Saham tidak ada", () => {
  for (const j of ["/", "/peta", "/kompleks", "/sim/K0001", "/k/K0001", "/banjir", "/banjir/peta", "/prediksi", "/monitor", "/laporan"]) assert.equal(arahBpbd(j, "kab"), null, j);
  for (const j of ["/saham", "/bnpb/saham", "/index.html", "/laporan-bnpb", "/direktori", "/x/y"]) assert.equal(arahBpbd(j, "prov"), "/instansi", j);
  assert.equal(arahBpbd("/paparan", "kab"), "/instansi"); assert.equal(arahBpbd("/paparan", "prov"), null);
  for (const j of [...HALAMAN_BPBD.jalur, ...HALAMAN_BPBD.hanyaProv]) assert.ok(HTML_RUTE.some(([re]) => re.test(j)), `${j} dikenal HTML_RUTE`);
  assert.ok(!TAB_BPBD.includes("saham") && !HALAMAN_BPBD.jalur.some(j => /saham/.test(j)));
  const bpbd = {jenis: "instansi", peran: [], bpbd: {tingkat: "kab"}};
  assert.equal(bolehHalaman("/banjir", bpbd), true); assert.equal(bolehHalaman("/saham", bpbd), false); assert.equal(bolehHalaman("/paparan", bpbd), false);
  assert.equal(bolehHalaman("/paparan", {...bpbd, bpbd: {tingkat: "prov"}}), true);
  assert.equal(bolehHalaman("/banjir", {jenis: "instansi", peran: []}), false, "akun instansi tanpa sesi profil: tetap tertutup");
  assert.equal(bolehHalaman("/instansi/dalops", {jenis: "instansi", peran: []}), true, "/instansi/dalops menjaga dirinya sendiri");
});

/* ---------------- perbaikan QA keamanan (27 Nov 2026) ---------------- */
const dariProfil = async (cookie, h = {}) => akunDariProfil({DB}, new Request("https://centurisk97.id/", {headers: {cookie, ...h}}));
const hapusKuki = h => h.getSetCookie().filter(c => c.startsWith("sesi_profil=;") && c.includes("Max-Age=0"));

uji("QA-1 sesi profil ikut mati saat sesi akun dicabut: sandi lewat kode WA (sandiPeranTulis), cabut semua sesi (mkCabutSesiAkun), admin cabut dan reset", async () => {
  const jalur = {
    sandi: id => sandiPeranTulis({DB}, "instansi", id, "h".repeat(32), "f".repeat(64), Date.now()),
    cabutSesi: id => mkCabutSesiAkun({DB}, id),
    adminCabut: id => U.adm("POST", `/api/instansi/admin/akun/${id}`, {aksi: "cabut", alasan: "uji QA"}),
    adminReset: id => U.adm("POST", `/api/instansi/admin/akun/${id}`, {aksi: "reset", alasan: "uji QA"})};
  for (const [nama, cabut] of Object.entries(jalur)) {
    const id = await akun("pemkab", {kab: "Sukabumi"}), p = await profilAktif(DB, id, {baru: true});
    assert.ok(!((await dariProfil(p.cookie)) instanceof Response), `${nama}: sesi profil sah sebelum dicabut`);
    assert.equal((await halaman("/banjir", p.cookie)).s, 200, nama);
    const r = await cabut(id); if (r?.s) assert.equal(r.s, 200, `${nama}: ${r.t}`);
    assert.equal(await U.n("instansi_sesi_profil", `akun_id = '${id}'`), 0, `${nama}: baris sesi profil terhapus`);
    const a = await dariProfil(p.cookie); assert.ok(a instanceof Response && a.status === 401, `${nama}: akunDariProfil 401`);
    const h = await halaman("/banjir", p.cookie); assert.equal(h.s, 303, nama); assert.equal(h.ke, "/masuk?ke=%2Fbanjir", nama);
  }
});

uji("QA-2 staf, admin, atau pemirsa yang juga membawa kuki sesi_profil tidak diberi data-bpbd-wilayah atau data-bpbd-tab", async () => {
  const sid = "e1".repeat(8), stok = "e".repeat(64), ptok = "d".repeat(64), pid = "d1".repeat(8);
  await DB.prepare(`INSERT INTO staf (id, username, nama, nip, unit, email, wa, peran, wilayah, garam, sandi_sha, wajib_ganti, dibuat, dibuat_oleh, dummy)
    VALUES (?, 'stafcakupqa', 'Staf QA', '9100900000', 'Pusdalops', 'qa@b.id', '6281200000999', '["pusdalops"]', '[]', ?, ?, 0, 1, 'tes', 0)`).bind(sid, "a".repeat(32), "a".repeat(64)).run();
  await DB.prepare("INSERT INTO staf_sesi (token_sha, staf_id, dibuat, kedaluwarsa) VALUES (?, ?, 1, ?)").bind(sha256(stok), sid, Date.now() + 36e5).run();
  await DB.batch([DB.prepare("INSERT INTO pemirsa (id, username, nama, tab, garam, sandi_sha, dibuat) VALUES (?, 'lihatcakupqa', 'Pemirsa QA', '[\"peta\"]', ?, ?, 1)").bind(pid, "g".repeat(32), "0".repeat(64)),
    DB.prepare("INSERT INTO pemirsa_sesi (token_sha, pemirsa_id, dibuat, kedaluwarsa) VALUES (?, ?, 1, ?)").bind(sha256(ptok), pid, Date.now() + 36e5)]);
  for (const host of [LAIN, KUNCI]) {
    const st = await halaman("/", `sesi_staf=${stok}; ${PKAB.cookie}`, host); assert.equal(st.s, 200, `staf ${host} ${st.ke}`);
    assert.equal(atribut(st.t, "data-bpbd-wilayah"), null, `staf ${host}`); assert.equal(atribut(st.t, "data-bpbd-tab"), null, `staf ${host}`);
    const pm = await halaman("/peta", `sesi_pemirsa=${ptok}; ${PKAB.cookie}`, host); assert.equal(pm.s, 200, `pemirsa ${host} ${pm.ke}`);
    assert.equal(atribut(pm.t, "data-bpbd-wilayah"), null, `pemirsa ${host}`); assert.equal(atribut(pm.t, "data-pemirsa-tab"), "peta", `pemirsa ${host}: perilaku pemirsa tetap`);
    const a = await mf.dispatchFetch(host + "/", {redirect: "manual", headers: {...ADMIN, cookie: PKAB.cookie}}); assert.equal(atribut(await a.text(), "data-bpbd-wilayah"), null, `admin ${host}`);
  }
  assert.deepEqual(wilayah((await halaman("/", PKAB.cookie, LAIN)).t)?.kab, "bogor", "BPBD saja tetap ditandai");
});

uji("QA-3 akunDariProfil memeriksa x-akun seperti akunMasuk: akun lain 401, akun sendiri lolos; Monitor ikut menolak", async () => {
  assert.ok(!((await dariProfil(PKAB.cookie, {"x-akun": KAB})) instanceof Response));
  const r = await dariProfil(PKAB.cookie, {"x-akun": PROV}); assert.ok(r instanceof Response); assert.equal(r.status, 401);
  const m = await U.api("GET", "/api/monitor", undefined, {cookie: PKAB.cookie, "x-akun": PROV}); assert.equal(m.s, 401, m.t);
});

uji("QA-4 kuki sesi_profil mati dihapus di jawaban halaman dan gerbang (Path / dan Path lama); sesi wajib ganti PIN tidak dihapus", async () => {
  const id = await akun("pemkab", {kab: "Tasikmalaya"}), p = await profilAktif(DB, id, {baru: true});
  await DB.prepare("DELETE FROM instansi_sesi_profil WHERE sesi_sha = ?").bind(sha256(p.token)).run();
  const g = await halaman("/banjir", p.cookie); assert.equal(g.s, 303);
  assert.deepEqual(hapusKuki(g.h).map(c => c.match(/Path=([^;]+)/)[1]).sort(), ["/", "/api/instansi", "/api/lapor", "/instansi"], "gerbang menghapus kuki");
  const l = await halaman("/lapor/", p.cookie, LAIN); assert.equal(l.s, 200); assert.equal(hapusKuki(l.h).length, 4, "halaman terbuka ikut menghapus");
  assert.equal(l.h.get("cache-control"), "private, no-store"); assert.equal(atribut(l.t, "data-bpbd-wilayah"), null);
  const w = await profilAktif(DB, await akun("pemkab", {kab: "Ciamis"}), {baru: true, wajibGanti: 1});
  assert.equal(hapusKuki((await halaman("/banjir", w.cookie)).h).length, 0, "sesi sah yang wajib ganti PIN tetap dipakai /instansi");
  assert.equal(hapusKuki((await halaman("/lapor/", null, LAIN)).h).length, 0, "tamu tanpa kuki tidak diberi set-cookie");
  assert.equal(hapusKuki((await halaman("/lapor/", PKAB.cookie, LAIN)).h).length, 0, "sesi sah tidak dihapus");
});

uji("QA-5 pembawa kuki sesi_profil: if-none-match dibuang ke ASSETS (200 beratribut, bukan 304) di host mana pun; tamu tetap boleh 304", async () => {
  for (const host of [KUNCI, LAIN]) {
    const r = await mf.dispatchFetch(host + "/lapor/", {redirect: "manual", headers: {cookie: PKAB.cookie, "if-none-match": '"aset-uji"', "if-modified-since": "Wed, 01 Jan 2025 00:00:00 GMT"}});
    const t = await r.text(); assert.equal(r.status, 200, host); assert.equal(wilayah(t)?.kab, "bogor", host);
  }
  const anon = await mf.dispatchFetch(LAIN + "/lapor/", {redirect: "manual", headers: {"if-none-match": '"aset-uji"'}}); await anon.text();
  assert.equal(anon.status, 304, "tanpa kuki profil: validasi bersyarat apa adanya");
});

uji("QA tab halaman bencana: tab yang tidak di daftar BPBD dialihkan ke Peta halaman itu; tab di daftar lolos", () => {
  assert.equal(arahBpbd("/banjir/insight", "kab"), "/banjir/");
  assert.equal(arahBpbd("/gempa/katalog", "prov"), "/gempa/");
  assert.equal(arahBpbd("/banjir/berita", "kab"), null);
  assert.equal(arahBpbd("/cuaca/kejadian", "kab"), null);
  for (const [id, daftar] of Object.entries(TAB_BPBD_BENCANA)) assert.ok(daftar.includes("peta") && !daftar.includes("insight"), id);
  assert.ok(!TAB_BPBD_PREDIKSI.kab.includes("laporan") && TAB_BPBD_PREDIKSI.prov.includes("laporan"), "laporan prediksi hanya provinsi");
});
