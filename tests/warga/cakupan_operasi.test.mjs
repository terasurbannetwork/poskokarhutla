/* Cakupan Wilayah BPBD, bagian CW-10 (data/kajian-bnpb/cakupan-wilayah/, KEPUTUSAN K11, D21, Q14; ALGORITMA 7; RENCANA-UJI UG-12, UG-13, UG-14):
   rute baca operasi (/api/operasi/peta, monitor, nilai, foto) untuk akun BPBD bersesi profil disaring ke base provinsinya dan temuan kab/kotanya, di workerd (Miniflare)
   dengan D1 + R2 lokal sungguhan, migrasi apa adanya. Staf dan akun centurisk97 tetap menerima semua baris; tulisan operasi tetap ditolak untuk BPBD.
   Data contoh: base seed 0103 (61 PNK/KTG, 62 PKY/SMQ/KLP, 63 BDJ, dan lainnya), satu armada per base 61/62/63, temuan berbagai bentuk kab_kode.
   Jalankan: node --test tests/warga/cakupan_operasi.test.mjs */
import assert from "node:assert/strict";
import {siapkan, berantai, ADMIN, GERBANG, sha256} from "./_bnpb.mjs";
import {PROFIL_KUNCI, profilAktif} from "./_profil.mjs";
import "../../src/worker.js";   // worker dulu: modul saling impor (siklus)
import {temuanDalam} from "../../src/operasi_udara.js";

const uji = berantai();
const U = await siapkan("uji-cakupan-operasi", {r2: true, ikat: {PROFIL_KUNCI}}), {DB, mf, api} = U;
const SANDI = "SandiUji23456789", T = "2026-11-20", PB = {"x-pb": "1", origin: "http://bnpb.lokal"};
let ak = 0, ipN = 0;
const ip = () => ({"cf-connecting-ip": `198.51.100.${(++ipN % 200) + 1}`});
const sisip = (t, o) => { const k = Object.keys(o); return DB.prepare(`INSERT INTO ${t} (${k.join(", ")}) VALUES (${k.map(() => "?").join(", ")})`).bind(...Object.values(o)).run(); };
/* akun pemda aktif lewat SQL, masuk lewat rute sungguhan, lalu sesi profil (paket profil-bpbd) */
const akun = async (jenis, {tingkat = "kab", prov = "62", kab = null} = {}) => {
  const id = (++ak).toString(16).padStart(16, "c"), username = `${jenis}ops${ak}x`, garam = "g".repeat(32);
  await DB.prepare(`INSERT INTO instansi_akun (id, username, jenis, tingkat, wilayah, kunci_wilayah, cakupan, prov, kab, garam, sandi_sha, status, dibuat, nama, nip, jabatan, unit, email, wa, surat, kartu, wajib_ganti)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'aktif', ?, 'PIC Uji', '198001012005011001', 'Kepala', 'BPBD', 'pic@bpbd.go.id', '6281200000000', 1, 1, 0)`)
    .bind(id, username, jenis, tingkat, tingkat === "prov" ? "Provinsi Kalimantan Tengah" : `Pemerintah Kabupaten ${kab}`, `co${ak}`, JSON.stringify([prov]), tingkat === "kab" ? prov : null, tingkat === "kab" ? kab : null,
      garam, sha256(garam + SANDI), Date.now()).run();
  const r = await mf.dispatchFetch("http://bnpb.lokal/api/instansi/masuk", {method: "POST", headers: {"content-type": "application/json", "x-pb": "1", ...ip()}, body: JSON.stringify({username, sandi: SANDI})});
  assert.equal(r.status, 200, await r.clone().text());
  const sesi = r.headers.getSetCookie().find(c => c.startsWith("sesi_instansi=")).split(";")[0], p = await profilAktif(DB, id);
  return {sesi, cookie: `${sesi}; ${p.cookie}`, profil: p.cookie};
};

let PROV, KAB, KAB_KODE, REG = {};
uji("siapkan data contoh: base 61, 62, 63 dengan armada, gerak, status, renlap + target, temuan, foto", async () => {
  const base = (await DB.prepare("SELECT id, prov FROM op_base ORDER BY id").all()).results;
  for (const p of ["61", "62", "63"]) assert.ok(base.some(b => b.prov === p), `seed 0103 memuat base provinsi ${p}`);
  for (const [p, b] of [["61", "PNK"], ["62", "PKY"], ["63", "BDJ"]]) {
    REG[p] = `PK-C${p}`;
    await sisip("op_armada", {registrasi: REG[p], tipe: "Uji", peran: "wb", pemilik: "bnpb_sewa", base_id: b});
    await sisip("op_armada_status", {tanggal: T, registrasi: REG[p], status: "siap", sumber: "uji"});
    const g = await sisip("op_gerak", {tanggal: T, registrasi: REG[p], jenis: "berangkat", jam_utc: Date.parse(`${T}T02:00:00Z`), misi: "WB", lat: -2, lon: 113});
    await sisip("op_renlap", {id: `rl-${b}`, tanggal: T, versi: "malam", base_id: b, dibuat: 1, isi_json: JSON.stringify({base: {id: b}})});
    await sisip("op_target", {id: `tg-${b}`, renlap_id: `rl-${b}`, urut: 1, jenis: "patroli", lat: -2.5, lon: 113, skor: 0.5});
    const w = await sisip("wa_masuk", {diterima: 1, tanggal: T, jenis: "karhutla", dari: "uji", berkas: `uji/op-${p}.jpg`, tipe: "image/jpeg"});
    await sisip("op_foto", {wa_id: w.meta.last_row_id, diterima: 1, tanggal: T, registrasi: REG[p], gerak_id: g.meta.last_row_id});
    await (await mf.getR2Bucket("MEDIA")).put(`uji/op-${p}.jpg`, new Uint8Array([0xff, 0xd8, 0xff, 0xd9]));
  }
  const tem = [["62|Pulang Pisau", -2.7], ["62|Kabupaten Pulang Pisau", -2.71], ["62|Kotawaringin Timur", -2.6], ["62.11", -2.65], ["61|Kubu Raya", -0.3], ["63|Banjar", -3.3], [null, -2.8], ["62|(provinsi)", -2.75]];
  for (const [k, lat] of tem) await sisip("op_temuan", {tanggal: T, registrasi: REG["62"], lat, lon: 113.5, status: "fs", kab_kode: k});
  await sisip("op_temuan", {tanggal: T, registrasi: REG["61"], lat: -0.31, lon: 109.5, status: "fs", kab_kode: null});   // D23: tanpa kab_kode dari armada provinsi lain
  PROV = await akun("pemprov", {tingkat: "prov"}); KAB = await akun("pemkab", {kab: "Pulang Pisau"}); KAB_KODE = await akun("pemkab", {kab: "62.11"});
});

const peta = c => api("GET", `/api/operasi/peta?tanggal=${T}`, undefined, {cookie: c});
uji("UG-12 GET /api/operasi/peta untuk BPBD provinsi 62: hanya base 62 beserta armada, gerak, status, renlap, target; temuan dalam provinsi, tanpa kab_kode hanya dari armada base 62 (D23)", async () => {
  const r = await peta(PROV.cookie); assert.equal(r.s, 200, r.t);
  const B = new Set(r.j.base.map(b => b.id)), prov62 = (await DB.prepare("SELECT id FROM op_base WHERE prov = '62' ORDER BY id").all()).results.map(x => x.id);
  assert.deepEqual([...B], prov62, "base persis base provinsi 62");
  assert.ok(r.j.armada.length && r.j.armada.every(a => B.has(a.base_id)), "armada hanya milik base 62");
  assert.equal(r.j.armada.find(a => a.registrasi === REG["62"]).status, "siap");
  assert.ok(!r.j.armada.some(a => a.registrasi === REG["61"] || a.registrasi === REG["63"]));
  assert.deepEqual(r.j.gerak.map(g => g.registrasi), [REG["62"]]);
  assert.deepEqual(r.j.renlap.map(x => [x.base_id, x.target.length]), [["PKY", 1]], "renlap dan target base 62 (Q14)");
  assert.deepEqual(r.j.temuan.map(t => t.kab_kode).sort(), ["62.11", "62|(provinsi)", "62|Kabupaten Pulang Pisau", "62|Kotawaringin Timur", "62|Pulang Pisau", null]);
  assert.ok(r.j.temuan.filter(t => t.kab_kode == null).every(t => t.registrasi === REG["62"]), "temuan tanpa kab_kode hanya dari armada base 62; poligon diperiksa peramban (D23)");
});

uji("UG-12 BPBD kab Pulang Pisau: base dan renlap provinsinya (Q14), temuan hanya kab/kotanya (nama baku); akun berkode PP.KK hanya temuan berkode sama", async () => {
  const r = await peta(KAB.cookie); assert.equal(r.s, 200, r.t);
  assert.ok(r.j.base.length && r.j.base.every(b => b.prov === "62"));
  assert.deepEqual(r.j.renlap.map(x => x.base_id), ["PKY"]);
  assert.deepEqual(r.j.temuan.map(t => t.kab_kode).sort(), ["62|Kabupaten Pulang Pisau", "62|Pulang Pisau", null], "Kotawaringin Timur, (provinsi), kode, dan provinsi lain tidak; NULL dari armada 62 ikut (D23)");
  const k = await peta(KAB_KODE.cookie); assert.equal(k.s, 200, k.t);
  assert.deepEqual(k.j.temuan.map(t => t.kab_kode).sort(), ["62.11", null], "kode tidak ditebak ke nama; NULL dari armada 62 ikut (D23)");
});

uji("UG-12 rute baca lain tab Operasi: monitor, nilai, dan foto disaring dengan aturan yang sama; jejak ADS-B tetap tertutup", async () => {
  const m = await api("GET", `/api/operasi/monitor?dari=${T}&sampai=${T}`, undefined, {cookie: PROV.cookie}); assert.equal(m.s, 200, m.t);
  assert.deepEqual(m.j.aksi.map(a => [a.registrasi, a.base_id]), [[REG["62"], "PKY"]]);
  assert.deepEqual(Object.keys(m.j.kpi.base), ["PKY"]); assert.deepEqual(Object.keys(m.j.kpi.armada), [REG["62"]]);
  const fotoKu = m.j.aksi[0].foto[0].url;
  const ms = await api("GET", `/api/operasi/monitor?dari=${T}&sampai=${T}`, undefined, ADMIN);
  assert.deepEqual(ms.j.aksi.map(a => a.registrasi).sort(), Object.values(REG).sort(), "staf melihat semua aksi");
  const n = await api("GET", `/api/operasi/nilai?dari=${T}&sampai=${T}`, undefined, {cookie: PROV.cookie}); assert.equal(n.s, 200, n.t);
  const ns = await api("GET", `/api/operasi/nilai?dari=${T}&sampai=${T}`, undefined, ADMIN); assert.equal(ns.s, 200, ns.t);
  assert.ok(!JSON.stringify(n.j).includes("PNK") && !JSON.stringify(n.j).includes("BDJ"), "nilai BPBD tanpa base provinsi lain");
  assert.ok(JSON.stringify(ns.j).includes("PNK"), "nilai staf memuat base provinsi lain");
  assert.equal((await api("GET", fotoKu, undefined, {cookie: PROV.cookie})).s, 200, "foto armada base 62");
  const fotoLain = (await DB.prepare("SELECT f.id FROM op_foto f WHERE registrasi = ?").bind(REG["61"]).first()).id;
  assert.equal((await api("GET", `/api/operasi/foto/${fotoLain}`, undefined, {cookie: PROV.cookie})).s, 404, "foto armada provinsi lain");
  assert.equal((await api("GET", `/api/operasi/foto/${fotoLain}`, undefined, ADMIN)).s, 200, "staf tetap membuka foto itu");
  assert.equal((await api("GET", `/api/operasi/jejak?tanggal=${T}`, undefined, {cookie: PROV.cookie})).s, 403, "jejak ADS-B tidak dibuka untuk BPBD");
});

uji("UG-12 tanpa sesi profil atau sesi profil saja (tanpa akun aktif): 403 seperti dulu; sesi akun saja tanpa PIN 403", async () => {
  for (const [nama, c] of [["tamu", ""], ["sesi akun tanpa profil", PROV.sesi], ["kuki profil palsu", "sesi_profil=" + "a".repeat(64)]]) {
    assert.equal((await peta(c)).s, 403, nama);
    assert.equal((await api("GET", "/api/operasi/peta?tanggal=bukan", undefined, {cookie: c})).s, 403, `${nama}: hak sebelum validasi`);
  }
});

uji("UG-13 staf dan akun centurisk97: jawaban tanpa saringan (semua base, semua armada, semua temuan termasuk tanpa kab_kode)", async () => {
  for (const h of [ADMIN, GERBANG]) {
    const r = await api("GET", `/api/operasi/peta?tanggal=${T}`, undefined, h); assert.equal(r.s, 200, r.t);
    assert.equal(r.j.base.length, (await DB.prepare("SELECT count(*) n FROM op_base").first()).n);
    assert.equal(r.j.armada.length, (await DB.prepare("SELECT count(*) n FROM op_armada").first()).n);
    assert.equal(r.j.temuan.length, 9); assert.ok(r.j.temuan.some(t => t.kab_kode == null));
    assert.deepEqual(r.j.renlap.map(x => x.base_id).sort(), ["BDJ", "PKY", "PNK"]);
  }
});

uji("UG-14 tulisan operasi (POST /api/operasi/*) dengan sesi profil BPBD tetap ditolak", async () => {
  const JALUR = ["/api/operasi/dummy", "/api/operasi/renlap", "/api/operasi/isian/gelar", "/api/operasi/isian/sortie", "/api/operasi/isian/hasil", "/api/operasi/isian/temuan", "/api/operasi/isian/hapus",
    "/api/operasi/semai/target", "/api/operasi/semai/target/hapus", "/api/operasi/semai/sasaran", "/api/operasi/semai/sasaran/hapus"];
  const sebelum = await DB.prepare("SELECT (SELECT count(*) FROM op_temuan) + (SELECT count(*) FROM op_gerak) + (SELECT count(*) FROM op_renlap) n").first();
  for (const j of JALUR) {
    const r = await api("POST", j, {aksi: "isi", tanggal: T, registrasi: REG["62"], status: "siap", lat: -2, lon: 113}, {cookie: PROV.cookie, ...PB});
    assert.ok([401, 403].includes(r.s), `${j}: ${r.s} ${r.t.slice(0, 120)}`);
  }
  assert.deepEqual(await DB.prepare("SELECT (SELECT count(*) FROM op_temuan) + (SELECT count(*) FROM op_gerak) + (SELECT count(*) FROM op_renlap) n").first(), sebelum, "tidak ada baris tertulis");
});

uji("temuanDalam (ALGORITMA 7, D23): bentuk kab_kode PP|Nama dan PP.KK; rusak ditolak, kosong diserahkan ke SQL dan poligon", () => {
  const prov = {tingkat: "prov", prov: "62", kab: null}, kab = {tingkat: "kab", prov: "62", kab: "pulang pisau"}, kode = {tingkat: "kab", prov: "62", kab: "62.11"};
  assert.equal(temuanDalam(prov, "62|Kotawaringin Timur"), true); assert.equal(temuanDalam(prov, "62.11"), true); assert.equal(temuanDalam(prov, "61|Kubu Raya"), false);
  assert.equal(temuanDalam(kab, "62|Kabupaten Pulang Pisau"), true); assert.equal(temuanDalam(kab, "62|(provinsi)"), false); assert.equal(temuanDalam(kab, "62.11"), false);
  assert.equal(temuanDalam(kode, "62.11"), true); assert.equal(temuanDalam(kode, "62.12"), false); assert.equal(temuanDalam(kode, "62|Pulang Pisau"), false);
  for (const x of ["62", "6|X", "62-11", "Pulang Pisau"]) assert.equal(temuanDalam(prov, x), false, String(x));
  for (const x of [null, undefined, ""]) assert.equal(temuanDalam(prov, x), true, "kosong: SQL sudah membatasi ke armada provinsi (D23) " + String(x));
});
