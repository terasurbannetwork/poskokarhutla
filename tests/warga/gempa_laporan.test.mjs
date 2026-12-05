/* Laporan Khusus Gempa otomatis dari cloud (src/gempa_laporan.js): pemicu laporan-gempa.yml dari D1 gempa, dan email "laporan siap".
   D1 dan R2 asli Miniflare; satu-satunya tiruan api.github.com dan api.resend.com (eksternal).
   Jalankan: node --test tests/warga/gempa_laporan.test.mjs */
import {test, before, after} from "node:test";
import assert from "node:assert/strict";
import path from "node:path";
import {readFileSync, existsSync} from "node:fs";
import {Miniflare} from "miniflare";
import {AKAR, migrasi, pecah} from "./_bantu.mjs";
import "../../src/worker.js";   // muat worker.js dulu: gempa_laporan.js mengimpor json/gagal dari worker.js (impor melingkar seperti pipa.js)
import {picuLaporanGempa, layak, uraiSiap, emailSiap, UMUR_MAKS, MAKS_PICU} from "../../src/gempa_laporan.js";

const MENIT = 60e3, JAM = 60 * MENIT, KINI = Date.parse("2026-12-01T04:00:00Z");
let mf, DB, MEDIA, kirimEmail = [];

before(async () => {
  const luar = async req => {
    if (new URL(req.url).hostname === "api.resend.com") { kirimEmail.push(await req.json()); return Response.json({id: "e1"}); }
    return new Response("diblok", {status: 599});
  };
  mf = new Miniflare({modules: true, scriptPath: path.join(AKAR, "src/worker.js"), modulesRoot: AKAR, modulesRules: [{type: "ESModule", include: ["**/*.js"]}],
    compatibilityDate: "2024-09-23", d1Databases: {DB: "uji-gempa-laporan"}, r2Buckets: {MEDIA: "uji-gempa-laporan"},
    bindings: {IP_SALT: "garam-uji", PIPA_TOKEN: "pipa-uji", EMAIL_API_KEY: "re_uji", EMAIL_FROM: "Uji <uji@contoh.id>", LAPORAN_GEMPA_EMAIL: "a@contoh.id, bukan-email, b@contoh.id"},
    serviceBindings: {ASSETS: async () => new Response("tidak ada", {status: 404})}, outboundService: luar, cache: false});
  DB = await mf.getD1Database("DB"); MEDIA = await mf.getR2Bucket("MEDIA");
  await DB.batch(pecah(migrasi()).map(s => DB.prepare(s)));
});
after(() => mf?.dispose());

const gempa = (id, umur, m, sumber = "bmkg", dirasakan = null) =>
  DB.prepare("INSERT OR REPLACE INTO gempa (id,t,lat,lon,m,sumber,dirasakan,diperbarui) VALUES (?,?,?,?,?,?,?,1)").bind(id, KINI - umur, -2.6, 140.9, m, sumber, dirasakan).run();
function github(status = 204) {
  const panggil = [];
  const f = async (url, o = {}) => { panggil.push({url, auth: o.headers?.authorization, body: JSON.parse(o.body || "{}")}); return new Response(null, {status}); };
  return {f, panggil};
}
const env = () => ({DB, MEDIA, GITHUB_TOKEN: "ghp_uji"});

test("layak: BMKG M5 ke atas atau dirasakan; USGS saja tidak; M4 tanpa dirasakan tidak", () => {
  assert.equal(layak({sumber: "bmkg", m: 5.1, dirasakan: null}), true);
  assert.equal(layak({sumber: "gabung", m: 3.2, dirasakan: "III Kota Mataram"}), true);
  assert.equal(layak({sumber: "bmkg", m: 4.4, dirasakan: "  "}), false);
  assert.equal(layak({sumber: "usgs", m: 6, dirasakan: null}), false);
});

test("picu: tanpa GITHUB_TOKEN lewat tanpa membaca apa pun", async () => {
  const g = github();
  assert.deepEqual(await picuLaporanGempa({DB, MEDIA}, KINI, g.f), {lewat: "tanpa GITHUB_TOKEN"});
  assert.equal(g.panggil.length, 0);
});

test("picu: pemasangan pertama hanya mengisi penanda, tidak memicu gempa lama", async () => {
  await gempa("b:lama", 2 * JAM, 5.4);
  const g = github(), h = await picuLaporanGempa(env(), KINI, g.f);
  assert.deepEqual(h, {awal: 1}); assert.equal(g.panggil.length, 0);
  assert.ok(JSON.parse(await (await MEDIA.get("mesin/laporan_gempa.json")).text()).dipicu["b:lama"]);
});

test("picu: gempa baru layak dipicu sekali, dengan waktu ISO dan ref main; > 6 jam, USGS, dan M4 tak dirasakan dilewati", async () => {
  await gempa("b:baru", 10 * MENIT, 4.1, "bmkg", "II - III Kota Jayapura");
  await gempa("b:tua", UMUR_MAKS + MENIT, 5.5);
  await gempa("u:usgs", 20 * MENIT, 5.8, "usgs");
  await gempa("b:kecil", 20 * MENIT, 4.4);
  const g = github(), h = await picuLaporanGempa(env(), KINI, g.f);
  assert.deepEqual(h, {dipicu: 1, gagal: 0});
  const [p] = g.panggil;
  assert.equal(p.url, "https://api.github.com/repos/terasurbannetwork/poskokarhutla/actions/workflows/laporan-gempa.yml/dispatches");
  assert.equal(p.auth, "Bearer ghp_uji");
  assert.deepEqual(p.body, {ref: "main", inputs: {waktu: new Date(KINI - 10 * MENIT).toISOString(), id: "b:baru"}});
  const g2 = github(); assert.deepEqual(await picuLaporanGempa(env(), KINI + MENIT, g2.f), {dipicu: 0, gagal: 0});
  assert.equal(g2.panggil.length, 0, "tidak dipicu dua kali");
});

test("picu: GitHub menolak = tidak ditandai, dicoba lagi menit berikutnya; paling banyak 3 per menit", async () => {
  for (let i = 0; i < 5; i++) await gempa(`b:banyak${i}`, (20 + i) * MENIT, 5 + i / 10);
  const tolak = github(500), h = await picuLaporanGempa(env(), KINI, tolak.f);
  assert.deepEqual(h, {dipicu: 0, gagal: MAKS_PICU});
  const ok = github(), h2 = await picuLaporanGempa(env(), KINI + MENIT, ok.f);
  assert.equal(h2.dipicu, MAKS_PICU);
  const h3 = await picuLaporanGempa(env(), KINI + 2 * MENIT, github().f);
  assert.equal(h3.dipicu, 5 - MAKS_PICU);
});

test("picu: fetch melempar (timeout/jaringan) = gempa yang sudah dipicu tetap ditandai, tidak dipicu ulang", async () => {
  await gempa("b:lempar1", 30 * MENIT, 5.6); await gempa("b:lempar2", 31 * MENIT, 5.7);
  let n = 0;
  const f = async () => { if (n++ === 0) return new Response(null, {status: 204}); throw new DOMException("waktu habis", "TimeoutError"); };
  const h = await picuLaporanGempa(env(), KINI + 3 * MENIT, f);
  assert.deepEqual(h, {dipicu: 1, gagal: 1});
  const g = github(), h2 = await picuLaporanGempa(env(), KINI + 4 * MENIT, g.f);
  assert.deepEqual(h2, {dipicu: 1, gagal: 0}, "hanya yang gagal yang dicoba lagi");
  assert.equal(g.panggil.length, 1);
});

test("uraiSiap: tautan dikunci ke berkas Drive dan repo ini; teks jadi satu baris", () => {
  assert.match(uraiSiap({judul: "x", tautan: [{label: "PDF", url: "https://github.com/orang-lain/repo/x"}]}).galat, /url/);
  assert.match(uraiSiap({judul: "x", tautan: [{label: "PDF", url: "https://docs.google.com/forms/d/x"}]}).galat, /url/);
  assert.equal(uraiSiap({judul: "Gempa\r\nBcc: x@y.z"}).judul, "Gempa Bcc: x@y.z");
});

test("uraiSiap: tautan hanya Drive dan GitHub https, judul wajib, gagal teks", () => {
  assert.match(uraiSiap({}).galat, /judul/);
  assert.match(uraiSiap({judul: "x", tautan: [{label: "PDF", url: "https://evil.example/a"}]}).galat, /drive\.google\.com/);
  assert.match(uraiSiap({judul: "x", tautan: [{label: "PDF", url: "javascript:alert(1)"}]}).galat, /url/);
  assert.match(uraiSiap({judul: "x", gagal: 5}).galat, /gagal/);
  const u = uraiSiap({judul: "Laporan Khusus Gempa M4,1 Jayapura 011226", waktu: "1 Des 2026 05.18 WIB",
    tautan: [{label: "PDF", url: "https://drive.google.com/file/d/abc/view"}, {label: "Commit", url: "https://github.com/terasurbannetwork/poskokarhutla/commit/1a2b"}]});
  assert.equal(u.tautan.length, 2); assert.equal(u.gagal, null);
  const e = emailSiap({...u, judul: "<b>x</b>"});
  assert.ok(!e.html.includes("<b>x"), "judul di-escape");
});

test("picu: penanda R2 rusak diisi ulang tanpa memicu (bukan memicu ulang semua gempa 6 jam)", async () => {
  await MEDIA.put("mesin/laporan_gempa.json", "{rusak");
  const g = github(), h = await picuLaporanGempa(env(), KINI + 10 * MENIT, g.f);
  assert.ok(h.awal >= 1); assert.equal(g.panggil.length, 0);
});

test("emailSiap: 'terunggah ke Drive' hanya bila ada tautan Drive", () => {
  assert.match(emailSiap({judul: "x", tautan: [{label: "PDF di Drive", url: "https://drive.google.com/file/d/a/view"}]}).text, /terunggah ke Drive/);
  assert.match(emailSiap({judul: "x", tautan: [{label: "Log", url: "https://github.com/a/b/actions/runs/1"}]}).text, /belum terunggah ke Drive/);
});

const kirim = (body, token = "pipa-uji") => mf.dispatchFetch("http://uji.lokal/api/gempa/laporan-siap", {method: "POST",
  headers: {"content-type": "application/json", ...(token ? {authorization: `Bearer ${token}`} : {})}, body: JSON.stringify(body)});

test("rute laporan-siap: tanpa token 401; body salah 400; sah = email ke alamat sah di LAPORAN_GEMPA_EMAIL", async () => {
  assert.equal((await kirim({judul: "x"}, null)).status, 401);
  assert.equal((await kirim({judul: "x"}, "salah")).status, 401);
  assert.equal((await kirim({tautan: []})).status, 400);
  kirimEmail = [];
  const r = await kirim({judul: "Laporan Khusus Gempa M4,1 Jayapura 011226", waktu: "1 Des 2026 05.18 WIB", tautan: [{label: "PDF di Drive", url: "https://drive.google.com/file/d/abc/view"}]});
  assert.equal(r.status, 200); assert.deepEqual(await r.json(), {ok: true, terkirim: 2});
  assert.equal(kirimEmail.length, 1);
  assert.deepEqual(kirimEmail[0].to, ["a@contoh.id", "b@contoh.id"]);
  assert.equal(kirimEmail[0].subject, "Laporan Khusus Gempa M4,1 Jayapura 011226");
  assert.match(kirimEmail[0].text, /drive\.google\.com\/file\/d\/abc/);
  const g = await kirim({judul: "Laporan Khusus Gempa 011226", gagal: "BMKG tidak menjawab"});
  assert.equal(g.status, 200); assert.match(kirimEmail[1].subject, /^Gagal: /);
});

test("ujung ke ujung: cron Worker menyimpan gempa dirasakan baru dari BMKG lalu memicu laporan-gempa.yml sekali; menit diam tidak memicu", async () => {
  const T = Math.floor(Date.now() / 300e3) * 300e3 + 60e3;   // bukan kelipatan 5 menit: hanya autogempa yang ditarik
  const dt = new Date(T - 2 * MENIT).toISOString().replace(".000Z", "+00:00");
  const auto = JSON.stringify({Infogempa: {gempa: {Tanggal: "-", Jam: "-", DateTime: dt, Coordinates: "-2.61,140.99", Lintang: "2.61 LS", Bujur: "140.99 BT",
    Magnitude: "4.1", Kedalaman: "16 km", Wilayah: "Pusat gempa berada di darat 33 timur Kota Jayapura", Potensi: "Gempa ini dirasakan untuk diteruskan pada masyarakat", Dirasakan: "II - III Kota Jayapura"}}});
  const picu = [];
  const luar = async req => {
    const u = new URL(req.url);
    if (u.hostname === "data.bmkg.go.id" && u.pathname.endsWith("/autogempa.json")) return new Response(auto, {headers: {"content-type": "application/json", etag: '"e1"'}});
    if (u.hostname === "api.github.com" && u.pathname.endsWith("/laporan-gempa.yml/dispatches")) { picu.push(await req.json()); return new Response(null, {status: 204}); }
    return new Response("diblok", {status: 599});
  };
  const aset = async req => { const f = path.join(AKAR, "public", decodeURIComponent(new URL(req.url).pathname)); return existsSync(f) ? new Response(readFileSync(f)) : new Response("tidak ada", {status: 404}); };
  const mf3 = new Miniflare({modules: true, scriptPath: path.join(AKAR, "src/worker.js"), modulesRoot: AKAR, modulesRules: [{type: "ESModule", include: ["**/*.js"]}],
    compatibilityDate: "2024-09-23", d1Databases: {DB: "uji-gempa-laporan-e2e"}, r2Buckets: {MEDIA: "uji-gempa-laporan-e2e"},
    bindings: {IP_SALT: "garam-uji", GITHUB_TOKEN: "ghp_uji"}, serviceBindings: {ASSETS: aset}, outboundService: luar, cache: false});
  try {
    const D = await mf3.getD1Database("DB"), R = await mf3.getR2Bucket("MEDIA"), w = await mf3.getWorker();
    await D.batch(pecah(migrasi()).map(s => D.prepare(s)));
    await R.put("mesin/laporan_gempa.json", JSON.stringify({dipicu: {}}));   // bukan pemasangan pertama
    await w.scheduled({cron: "* * * * *", scheduledTime: new Date(T)});
    assert.equal(picu.length, 1, "gempa baru dirasakan memicu sekali");
    assert.deepEqual(picu[0].inputs, {waktu: new Date(dt).toISOString(), id: `b:${dt}|-2.61,140.99`});
    await w.scheduled({cron: "* * * * *", scheduledTime: new Date(T + MENIT)});   // BMKG sama (etag 304 tidak ditiru: isi sama = tanpa perubahan)
    assert.equal(picu.length, 1, "menit berikutnya tanpa perubahan katalog tidak memicu lagi");
  } finally { await mf3.dispose(); }
});
