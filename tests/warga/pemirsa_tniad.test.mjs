/* Akun TNI AD (paket data/kajian-bnpb/akun-tniad, migrasi 0198, src/pemirsa_profil.js): pemirsa bertab 'tniad' = lihat saja, semua bencana, masuk lewat pilih profil + PIN.
   Worker utuh di workerd + D1 + R2 sungguhan (TEST.md: tanpa mock). Jalankan: node --test tests/warga/pemirsa_tniad.test.mjs */
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import path from "node:path";
import {siapkan, berantai, ADMIN, MOD2} from "./_bnpb.mjs";
import {AKAR, pecah} from "./_bantu.mjs";
import "../../src/worker.js";
import {cekTab} from "../../src/pemirsa.js";
import {arahPemirsa, tabTniadUntuk, TAB_TNIAD} from "../../src/gerbang_halaman.js";
import {bacaIsian} from "../../src/pemirsa_profil.js";

const uji = berantai();
const U = await siapkan("uji-pemirsa-tniad", {r2: true, ikat: {PROFIL_KUNCI: "k".repeat(40)}});
const {DB, api, n, mf} = U;
let ipN = 0;
const situs = (j, h = {}, init = {}) => mf.dispatchFetch("https://centurisk97.id" + j, {redirect: "manual", ...init, headers: {"cf-connecting-ip": `198.51.100.${++ipN % 250}`, ...h}});
const masuk = (user, sandi, ke = "") => situs("/admin/masuk" + (ke ? "?ke=" + encodeURIComponent(ke) : ""), {"content-type": "application/x-www-form-urlencoded", origin: "https://centurisk97.id"},
  {method: "POST", body: new URLSearchParams({email: user, sandi}).toString()});
const kuki = r => r.headers.getSetCookie().find(c => c.startsWith("sesi_pemirsa="))?.split(";")[0];
const kirim = (j, badan, cookie) => situs(j, {cookie, origin: "https://centurisk97.id", "content-type": "application/json"}, {method: "POST", body: JSON.stringify(badan)});
/* foto profil yang dipakai akun ini (lambang TNI AD, K14) */
const JPEG = readFileSync(path.join(AKAR, "data/kajian-bnpb/akun-tniad/foto_profil_tniad.jpg"));
let A = null, cookie = null, KASAD = null, STAF = null;

uji("murni: tab tniad berdiri sendiri, arah halaman, daftar tab per halaman, isian profil", () => {
  assert.deepEqual(cekTab(["tniad"]), ["tniad"]); assert.equal(cekTab(["tniad", "peta"]), null, "tniad tidak digabung tab lain");
  const p = {tab: ["tniad"]};
  for (const j of ["/", "/peta", "/insight", "/kompleks", "/sim/K0001", "/k/K0001", "/operasi", "/monitor", "/prediksi", "/banjir/", "/banjir/rob", "/gempa/", "/gunungapi/", "/semua", "/pemirsa/profil"])
    assert.equal(arahPemirsa(p, j), null, j);
  for (const j of ["/dalops", "/pelaporan", "/bnpb/saham", "/bnpb/dalops", "/kemitraan", "/direktori", "/bnpb/unit", "/admin/akun", "/laporan", "/logpal"]) assert.equal(arahPemirsa(p, j), "/", j);
  for (const j of ["/", "/peta", "/prediksi", "/banjir/"]) assert.equal(arahPemirsa({...p, tanpaProfil: true}, j), "/pemirsa/profil", "tanpa profil: " + j);
  assert.equal(arahPemirsa({...p, tanpaProfil: true}, "/pemirsa/profil"), null);
  assert.deepEqual(tabTniadUntuk("/"), TAB_TNIAD); assert.ok(!TAB_TNIAD.includes("dalops") && !TAB_TNIAD.includes("pelaporan"), "Dalops dan Pelaporan tidak (K12)");
  assert.deepEqual(tabTniadUntuk("/prediksi"), ["besok", "tangga", "dampak"]); assert.equal(tabTniadUntuk("/banjir/"), null, "halaman bencana tampil utuh (K5)"); assert.equal(tabTniadUntuk("/monitor"), null);
  assert.equal(bacaIsian({nama: "A", pangkat: "Jenderal TNI", jabatan: "Kasad", golongan: "kasad"}, true).g, "nama minimal 2 karakter");
  assert.equal(bacaIsian({nama: "Nama", pangkat: "Jenderal TNI", jabatan: "Kasad", golongan: "panglima"}, true).g, "golongan harus kasad atau staf");
  assert.deepEqual(Object.keys(bacaIsian({nama: "Nama", pangkat: "Kolonel", jabatan: "Staf", nip: "123", wa: "0812"}, false).v), ["nama", "pangkat", "jabatan"], "hanya nama, pangkat, jabatan (K13)");
});

uji("migrasi 0198 idempoten; trigger menolak tniad bergabung tab lain; satu profil aktif per golongan", async () => {
  await DB.batch(pecah(readFileSync(path.join(AKAR, "migrations/0198_pemirsa_tniad.sql"), "utf8")).map(s => DB.prepare(s)));
  const sisip = tab => DB.prepare("INSERT INTO pemirsa (id, username, nama, tab, garam, sandi_sha, dibuat) VALUES (?, 'lihatuji', 'Uji', ?, ?, ?, 1)").bind("f".repeat(16), tab, "a".repeat(32), "0".repeat(64)).run();
  await assert.rejects(sisip('["tniad","peta"]'), /tab pemirsa tidak sah/);
  await sisip('["tniad"]');
  const prof = (id, g) => DB.prepare("INSERT INTO pemirsa_profil (id, pemirsa_id, golongan, nama, pangkat, jabatan, pin_garam, pin_sha, dibuat) VALUES (?, ?, ?, 'Nama', 'Pangkat', 'Jabatan', ?, ?, 1)")
    .bind(id, "f".repeat(16), g, "g".repeat(16), "0".repeat(64)).run();
  await prof("1".repeat(16), "kasad"); await assert.rejects(prof("2".repeat(16), "kasad"), /UNIQUE/);
  await DB.prepare("UPDATE pemirsa_profil SET status = 'dicabut' WHERE id = ?").bind("1".repeat(16)).run(); await prof("2".repeat(16), "kasad");
  await assert.rejects(DB.prepare("UPDATE pemirsa_profil_log SET jenis = 'buka'").run().then(() => DB.prepare("INSERT INTO pemirsa_profil_log (pemirsa_id, jenis, waktu) VALUES (?, 'buat', 1)").bind("f".repeat(16)).run())
    .then(() => DB.prepare("UPDATE pemirsa_profil_log SET jenis = 'buka'").run()), /append-only/);
  const baru = (await DB.prepare("INSERT INTO pemirsa_profil_log (pemirsa_id, jenis, waktu) VALUES (?, 'buat', ?) RETURNING id").bind("f".repeat(16), Date.now()).first()).id;
  await assert.rejects(DB.prepare("DELETE FROM pemirsa_profil_log WHERE id = ?").bind(baru).run(), /disimpan 2 tahun/, "log baru tidak bisa dihapus");
  await assert.rejects(DB.prepare("INSERT OR REPLACE INTO pemirsa_profil_log (id, pemirsa_id, jenis, waktu) VALUES (?, ?, 'buka', 1)").bind(baru, "f".repeat(16)).run(), /append-only/, "log tidak bisa ditimpa");
  await DB.prepare("DELETE FROM pemirsa WHERE id = ?").bind("f".repeat(16)).run();
  assert.equal(await n("pemirsa_profil"), 0, "hapus akun ikut menghapus profil");
  await DB.prepare("DELETE FROM pemirsa_profil_log WHERE waktu < 1000").run();
});

uji("Super Admin membuat akun TNI AD dan dua profil; PIN tampil sekali; moderator biasa ditolak", async () => {
  const r = await api("POST", "/api/pemirsa/admin/buat", {nama: "TNI Angkatan Darat", tab: ["tniad"]}, ADMIN);
  assert.equal(r.s, 201, r.t); A = {id: r.j.pemirsa.id, username: r.j.username, sandi: r.j.sandi};
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-buat/${A.id}`, {golongan: "kasad", nama: "Nama Kasad", pangkat: "Jenderal TNI", jabatan: "Kepala Staf Angkatan Darat"}, MOD2)).s, 403);
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-buat/${A.id}`, {golongan: "kasad", nama: "Nama Kasad", pangkat: "Jenderal TNI", jabatan: "Kasad", pin: "123456"}, ADMIN)).s, 400, "PIN deret ditolak");
  const k = await api("POST", `/api/pemirsa/admin/profil-buat/${A.id}`, {golongan: "kasad", nama: "Nama Kasad", pangkat: "Jenderal TNI", jabatan: "Kepala Staf Angkatan Darat", pin: "482915"}, ADMIN);
  assert.equal(k.s, 201, k.t); assert.equal(k.j.pin, "482915"); KASAD = {id: k.j.profil.id, pin: "482915"};
  const s = await api("POST", `/api/pemirsa/admin/profil-buat/${A.id}`, {golongan: "staf", nama: "Nama Staf", pangkat: "Kolonel Inf", jabatan: "Staf Kasad"}, ADMIN);
  assert.equal(s.s, 201, s.t); assert.match(s.j.pin, /^\d{6}$/, "PIN acak bila kosong"); STAF = {id: s.j.profil.id, pin: s.j.pin};
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-buat/${A.id}`, {golongan: "staf", nama: "Staf Dua", pangkat: "Mayor", jabatan: "Staf"}, ADMIN)).s, 409, "satu staf saja (K11)");
  const d = await api("GET", `/api/pemirsa/admin/profil/${A.id}`, undefined, ADMIN);
  assert.equal(d.s, 200); assert.equal(d.j.profil.length, 2); assert.ok(d.j.profil.every(p => !("pin_sha" in p) && !("pin_garam" in p) && !("salah" in p)));
  const lain = await api("POST", "/api/pemirsa/admin/buat", {nama: "Wartawan", tab: ["berita"]}, ADMIN);
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-buat/${lain.j.pemirsa.id}`, {golongan: "staf", nama: "Nama", pangkat: "Pangkat", jabatan: "Jabatan"}, ADMIN)).s, 409, "profil hanya untuk akun tniad");
  const f = await situs(`/api/pemirsa/admin/profil-foto/${KASAD.id}`, {...ADMIN, origin: "https://centurisk97.id", "content-type": "image/jpeg"}, {method: "POST", body: JPEG});
  assert.equal(f.status, 200, await f.text());
});

uji("sesudah sandi: belum masuk sampai PIN; semua halaman dan API dialihkan ke /pemirsa/profil", async () => {
  const r = await masuk(A.username, A.sandi, "/peta");
  assert.equal(r.status, 303); assert.equal(r.headers.get("location"), "/pemirsa/profil"); cookie = kuki(r); assert.ok(cookie);
  for (const j of ["/", "/peta", "/prediksi", "/banjir/", "/monitor"]) { const x = await situs(j, {cookie}); assert.equal(x.status, 303, j); assert.equal(x.headers.get("location"), "/pemirsa/profil", j); }
  const h = await situs("/pemirsa/profil", {cookie}); assert.equal(h.status, 200); assert.match(await h.text(), /Pilih profil/);
  assert.equal((await api("GET", "/api/operasi/peta", undefined, {cookie})).s, 403, "API operasi tertutup tanpa profil");
  const d = await api("GET", "/api/pemirsa/profil", undefined, {cookie});
  assert.equal(d.s, 200); assert.deepEqual(d.j.profil.map(p => p.golongan), ["kasad", "staf"], "Kasad lebih dulu"); assert.equal(d.j.aktif, null);
  assert.ok(d.j.profil.every(p => Object.keys(p).every(k => ["id", "golongan", "nama", "pangkat", "jabatan", "foto", "terkunci_sampai"].includes(k))), "tanpa kolom PIN");
  const ft = await situs(`/api/pemirsa/profil/foto/${KASAD.id}`, {cookie}); assert.equal(ft.status, 200); assert.equal(ft.headers.get("content-type"), "image/jpeg"); assert.match(ft.headers.get("content-security-policy"), /sandbox/); await ft.arrayBuffer();
  const tamu = await situs("/pemirsa/profil"); assert.equal(tamu.status, 303); assert.match(tamu.headers.get("location"), /^\/masuk/);
  assert.equal((await api("GET", "/api/pemirsa/profil")).s, 401);
});

uji("PIN salah dihitung dan mengunci profil sesudah 5 kali; PIN benar membuka situs", async () => {
  const salah = await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: STAF.pin === "000001" ? "000002" : "000001"}, cookie);
  assert.equal(salah.status, 401); assert.match((await salah.json()).galat, /Sisa 4 kali/);
  for (let i = 0; i < 3; i++) assert.equal((await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: "000001"}, cookie)).status, 401);
  const kunci = await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: "000001"}, cookie); assert.equal(kunci.status, 423, "salah kelima mengunci");
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: STAF.pin}, cookie)).status, 423, "PIN benar pun ditolak selama terkunci");
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-ubah/${STAF.id}`, {aksi: "buka"}, ADMIN)).s, 200);
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: "12"}, cookie)).status, 400);
  assert.equal((await kirim("/api/pemirsa/profil/pin/" + "9".repeat(16), {pin: "482915"}, cookie)).status, 403, "profil asing");
  const ok = await kirim(`/api/pemirsa/profil/pin/${KASAD.id}`, {pin: KASAD.pin}, cookie);
  assert.equal(ok.status, 200); assert.equal((await ok.json()).ke, "/");
  assert.equal((await api("GET", "/api/pemirsa/profil", undefined, {cookie})).j.aktif, KASAD.id);
  const jenis = (await DB.prepare("SELECT jenis FROM pemirsa_profil_log WHERE pemirsa_id = ? ORDER BY id").bind(A.id).all()).results.map(x => x.jenis);
  assert.deepEqual(jenis.filter(j => j !== "buat" && j !== "ubah"), ["pin_salah", "pin_salah", "pin_salah", "pin_salah", "terkunci", "buka", "pin_ok"]);
});

uji("PIN serentak: 12 tebakan salah sekaligus paling banyak 5 yang dibandingkan, sisanya ditolak terkunci", async () => {
  const sebelum = await n("pemirsa_profil_log");
  const hasil = await Promise.all([...Array(12)].map(() => kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: "000001"}, cookie).then(r => r.status)));
  assert.ok(hasil.every(x => x === 401 || x === 423), hasil.join(","));
  assert.ok(hasil.filter(x => x === 401).length <= 4, hasil.join(","));
  assert.ok(await n("pemirsa_profil_log") - sebelum <= 5, "paling banyak 5 percobaan yang sampai ke perbandingan PIN");
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-ubah/${STAF.id}`, {aksi: "buka"}, ADMIN)).s, 200);
});

uji("dengan profil: halaman izin terbuka bertanda tab, halaman lain dialihkan ke /, API Operasi baca saja, tulis ditolak", async () => {
  const p = await situs("/", {cookie}); assert.equal(p.status, 200); const html = (await p.text()).match(/<html[^>]*>/)[0];
  assert.match(html, new RegExp(`data-pemirsa-tab="${TAB_TNIAD.join(",")}"`)); assert.match(html, /data-tniad/); assert.match(html, /data-baca-saja/); assert.match(p.headers.get("cache-control"), /no-store/);
  const pr = await situs("/prediksi", {cookie}); assert.equal(pr.status, 200); assert.match((await pr.text()).match(/<html[^>]*>/)[0], /data-pemirsa-tab="besok,tangga,dampak"/);
  for (const j of ["/banjir/", "/banjir/rob", "/gempa/", "/monitor"]) { const x = await situs(j, {cookie}); assert.equal(x.status, 200, j); await x.arrayBuffer(); }
  for (const j of ["/dalops", "/bnpb/dalops", "/bnpb/saham", "/direktori", "/uji-lapangan", "/laporan"]) { const x = await situs(j, {cookie}); assert.equal(x.status, 303, j); assert.equal(x.headers.get("location"), "/", j); }
  assert.equal((await api("GET", "/api/operasi/peta", undefined, {cookie})).s, 200, "data tab Operasi terbaca");
  assert.equal((await api("GET", "/api/dalops/banjir", undefined, {cookie})).s === 200, false, "Dalops tetap tertutup (K12)");
  assert.equal((await api("POST", "/api/operasi/renlap", {}, {cookie})).s >= 400, true, "tulis ditolak");
  assert.equal((await api("GET", "/api/pemirsa/admin/daftar", undefined, {cookie})).s, 403);
});

uji("ganti profil dan cabut: keluar profil kembali ke layar pilih; cabut profil mengakhiri sesinya; keluar akun menghapus semuanya", async () => {
  assert.equal((await kirim("/api/pemirsa/profil/keluar", {}, cookie)).status, 200);
  assert.equal((await situs("/", {cookie})).headers.get("location"), "/pemirsa/profil");
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${KASAD.id}`, {pin: KASAD.pin}, cookie)).status, 200);
  assert.equal((await api("POST", `/api/pemirsa/admin/profil-ubah/${KASAD.id}`, {aksi: "cabut"}, ADMIN)).s, 200);
  assert.equal((await situs("/", {cookie})).headers.get("location"), "/pemirsa/profil", "profil dicabut = sesi profil mati");
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${KASAD.id}`, {pin: KASAD.pin}, cookie)).status, 403);
  const rp = await api("POST", `/api/pemirsa/admin/profil-ubah/${STAF.id}`, {aksi: "reset_pin", pin: "715284"}, ADMIN); assert.equal(rp.s, 200); assert.equal(rp.j.pin, "715284");
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: STAF.pin}, cookie)).status, 401, "PIN lama mati");
  assert.equal((await kirim(`/api/pemirsa/profil/pin/${STAF.id}`, {pin: "715284"}, cookie)).status, 200);
  const k = await situs("/admin/keluar", {cookie, origin: "https://centurisk97.id"}, {method: "POST"}); assert.equal(k.status, 303);
  assert.equal(await n("pemirsa_sesi_profil"), 0, "sesi profil ikut terhapus bersama sesi pemirsa");
});
