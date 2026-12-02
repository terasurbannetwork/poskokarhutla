/* PI-09 dan PI-10 (paket data/kajian-bnpb/lapor-prabencana, RENCANA-UJI U5 sampai U9): notifikasi resmi gempa, tsunami, erupsi, dan kabar harian.
   Bagian pertama fungsi murni src/pw_resmi.js (tanpa jaringan); bagian kedua jalankanResmi di atas D1 sungguhan (Miniflare, migrasi apa adanya) dengan
   fetch global tiruan yang mencatat tiap kiriman push (layanan push tidak pernah dipanggil sungguhan). Kunci VAPID dan kunci perangkat dibuat di sini.
   Jalan: node --test tests/lapor/prabencana_resmi.test.mjs */
import assert from "node:assert/strict";
import {generateKeyPairSync, randomBytes} from "node:crypto";
import {readFileSync} from "node:fs";
import {siapkan, berantai} from "../warga/_bnpb.mjs";
import "../../src/worker.js";   // worker dulu: modul saling impor (siklus)
import {nilaiGempa, TSUNAMI_KM} from "../../src/ews.js";
import * as R from "../../src/pw_resmi.js";
import {idLangganan} from "../../src/pw_inti.js";

const uji = berantai();
const JAM = 3600e3, MENIT = 60e3;
const raw = jwk => Buffer.concat([Buffer.from([4]), Buffer.from(jwk.x, "base64url"), Buffer.from(jwk.y, "base64url")]).toString("base64url");
const kunciEc = () => generateKeyPairSync("ec", {namedCurve: "P-256"}).privateKey.export({format: "jwk"});
const V = kunciEc(), VAPID = {VAPID_PUBLIK_WARGA: raw(V), VAPID_PRIVAT_WARGA: V.d, VAPID_SUBJEK: "mailto:uji@contoh.id"};
const PERANGKAT = {p256dh: raw(kunciEc()), auth: randomBytes(16).toString("base64url")};

/* ---------------- fungsi murni ---------------- */
const KINI = Date.now();
const baris = (o = {}) => ({kunci: "gempa:G1:waspada", jenis: "gempa", tingkat: "Waspada", lat: -7.0, lon: 110.0, judul: "Gempa M5,6", teks: "Pusat gempa di darat 10 km barat daya Kab. X. Kedalaman 10 km. Dirasakan: III Kab. X.",
  sumber: "BMKG", dibuat: KINI - MENIT, berlaku_hingga: KINI - 2 * MENIT + 6 * JAM, ...o});

uji("U5 gempa: baris BMKG memicu, Deteksi USGS tidak; tanpa lat atau lon dilewati; terlambat 31 menit dilewati", () => {
  const ev = R.peristiwaGempa(baris(), KINI);
  assert.equal(ev.lewat, undefined); assert.equal(ev.jenis, "gempa"); assert.equal(ev.data.m, 5.6); assert.equal(ev.id, "p:gempa:G1:waspada");
  assert.equal(R.peristiwaGempa(baris({sumber: "Deteksi Pantau Bencana"}), KINI), null, "USGS tidak memicu");
  assert.equal(R.peristiwaGempa(baris({jenis: "tsunami", sumber: "BMKG"}), KINI), null, "tsunami wajib InaTEWS");
  assert.equal(R.peristiwaGempa(baris({lat: null}), KINI).lewat, "dilewati, tanpa titik");
  assert.equal(R.peristiwaGempa(baris({lon: null}), KINI).lewat, "dilewati, tanpa titik");
  const telat = baris({berlaku_hingga: KINI - 31 * MENIT + 6 * JAM});
  assert.equal(R.peristiwaGempa(telat, KINI).lewat, "dilewati, terlambat");
  assert.equal(R.waktuGempa(baris({tingkat: "Siaga", berlaku_hingga: 12 * JAM + 5})), 5, "Siaga: 12 jam");
  assert.equal(R.waktuGempa(baris({jenis: "tsunami", tingkat: "Awas", berlaku_hingga: 12 * JAM + 7})), 7, "tsunami: 12 jam");
});

uji("U5 penerima gempa sama dengan nilaiGempa untuk 10 lokasi; satu baris per endpoint, urut jarak", () => {
  const ev = R.peristiwaGempa(baris({judul: "Gempa M6,2 dangkal", tingkat: "Siaga", berlaku_hingga: KINI - MENIT + 12 * JAM}), KINI);
  const g = {lat: -7.0, lon: 110.0, mag: 6.2, potensi: ""};
  const lokasi = Array.from({length: 10}, (_, i) => ({id: `id${i}`, endpoint: `https://fcm.googleapis.com/fcm/send/e${i}`, lat: -7.0 + i * 0.45, lon: 110.0 + i * 0.2}));
  const harap = lokasi.filter(l => nilaiGempa(g, l.lat, l.lon).gempa > 0).sort((a, b) => nilaiGempa(g, a.lat, a.lon).jarak - nilaiGempa(g, b.lat, b.lon).jarak).map(l => l.id);
  assert.ok(harap.length > 2 && harap.length < 10, `uji butuh lokasi di dalam dan di luar radius (${harap.length})`);
  assert.deepEqual(R.penerimaGempa(ev, lokasi), harap);
  const tiga = [{id: "k1", endpoint: "E", lat: -7.3, lon: 110.1}, {id: "k2", endpoint: "E", lat: -7.05, lon: 110.0}, {id: "k3", endpoint: "E", lat: -7.6, lon: 110.2}];
  assert.deepEqual(R.penerimaGempa(ev, tiga), ["k2"], "perangkat dengan tiga kecamatan: satu, kecamatan terdekat");
  assert.deepEqual(R.penerimaGempa(ev, [{id: "x", endpoint: "F", lat: null, lon: null}]), [], "pusat kecamatan kosong tidak menerima");
});

uji("U5 tsunami menjangkau sesuai TSUNAMI_KM walau di luar radius gempa", () => {
  const ts = R.peristiwaGempa(baris({kunci: "tsunami:G2:awas", jenis: "tsunami", tingkat: "Awas", sumber: "InaTEWS", judul: "Peringatan potensi tsunami",
    teks: "Berpotensi tsunami. 90 km barat daya Kab. Y. M6,1.", berlaku_hingga: KINI - MENIT + 12 * JAM}), KINI);
  assert.equal(ts.data.m, 6.1); assert.equal(ts.data.judul, "Info Tsunami BMKG");
  const km = d => ({lat: -7.0, lon: 110.0 + d / 110.3});   // derajat bujur di lintang 7 LS kira-kira 110 km
  const di = d => ({id: `d${d}`, endpoint: `E${d}`, ...km(d)});
  const calon = [di(100), di(400), di(TSUNAMI_KM - 20), di(TSUNAMI_KM + 30)];
  assert.equal(nilaiGempa({lat: -7, lon: 110, mag: 6.1, potensi: ""}, km(400).lat, km(400).lon).gempa, 0, "400 km di luar radius gempa M6");
  assert.deepEqual(R.penerimaGempa(ts, calon), ["d100", "d400", `d${TSUNAMI_KM - 20}`]);
});

uji("U6 teks: judul dan teks baris peringatan apa adanya; tsunami Info Tsunami BMKG; isi paling panjang 300 dan dipotong pada batas kata", () => {
  const ev = R.peristiwaGempa(baris(), KINI);
  assert.equal(ev.data.judul, "Info Gempa BMKG: Gempa M5,6");
  assert.ok(ev.data.isi.startsWith(baris().teks), "teks BMKG tidak dirakit ulang");
  assert.ok(ev.data.isi.endsWith("Diteruskan Centurisk97."));
  const panjang = "Pusat gempa berada di laut " + "kata ".repeat(120) + "akhir.";
  const p = R.peristiwaGempa(baris({teks: panjang}), KINI).data.isi;
  assert.ok(p.length <= 300, `isi ${p.length} karakter`);
  const potong = p.slice(0, p.indexOf("…"));
  assert.ok(panjang.startsWith(potong) && /\s/.test(panjang[potong.length]), "dipotong pada batas kata");
  assert.equal(R.potongKata("pendek"), "pendek");
  for (const t of [ev.data.judul, ev.data.isi, p]) assert.doesNotMatch(t, /\baman\b|Pantau Bencana/i);
});

uji("U7 erupsi: naik memicu, turun tidak; jangkauan 15, 30, 15 km; gunung tanpa koordinat dilewati", () => {
  const s = {nama: "Semeru", lat: -8.108, lon: 112.922, radius_km: 5};
  const naik = R.peristiwaErupsi({nama: "Semeru", dari: 2, ke: 3, waktu: KINI - MENIT}, s, KINI);
  assert.equal(naik.lewat, undefined);
  assert.equal(naik.data.judul, "Info PVMBG: Gunung Semeru Level III (Siaga)");
  assert.ok(naik.data.isi.startsWith("Radius rekomendasi 5 km dari kawah."));
  assert.equal(R.peristiwaErupsi({nama: "Semeru", dari: 3, ke: 2, waktu: KINI}, s, KINI).lewat, "dilewati, bukan kenaikan");
  assert.equal(R.jangkauGunung(5), 15); assert.equal(R.jangkauGunung(20), 30); assert.equal(R.jangkauGunung(null), 15);
  assert.equal(R.peristiwaErupsi({nama: "X", dari: 1, ke: 2, waktu: KINI}, {nama: "X", radius_km: null}, KINI).lewat, "dilewati, tanpa koordinat");
  assert.equal(R.peristiwaErupsi({nama: "X", dari: 1, ke: 2, waktu: KINI}, null, KINI).lewat, "dilewati, tanpa koordinat");
  const kosong = R.peristiwaErupsi({nama: "Semeru", dari: 2, ke: 4, waktu: KINI}, {...s, radius_km: null}, KINI);
  assert.ok(kosong.data.isi.startsWith("Radius rekomendasi belum tercantum di sumber."));
  assert.equal(kosong.data.judul, "Info PVMBG: Gunung Semeru Level IV (Awas)");
  const dekat = {id: "a", endpoint: "A", lat: s.lat + 14 / 111, lon: s.lon}, jauh = {id: "b", endpoint: "B", lat: s.lat + 16 / 111, lon: s.lon};
  assert.deepEqual(R.penerimaErupsi(naik, [dekat, jauh]), ["a"], "radius 5 km: jangkauan 15 km");
  const besar = R.peristiwaErupsi({nama: "Semeru", dari: 2, ke: 3, waktu: KINI}, {...s, radius_km: 20}, KINI);
  assert.deepEqual(R.penerimaErupsi(besar, [dekat, jauh, {id: "c", endpoint: "C", lat: s.lat + 31 / 111, lon: s.lon}]), ["a", "b"], "radius 20 km: jangkauan 30 km");
});

const KAB = JSON.parse(readFileSync(new URL("../../public/data/desa_cari.json", import.meta.url), "utf8")).kab, PETA = R.petaKab(KAB);
const kabar = (o = {}) => ({dibuat: new Date(KINI - JAM).toISOString(), hari: "2026-12-02", kejadian: [
  {jenis: "longsor", kab_kode: "35|Pacitan", baru: true}, {jenis: "banjir", kab_kode: "35|Pacitan", baru: true}, {jenis: "banjir", kab_kode: "32|Kota Bogor", baru: true},
  {jenis: "banjir", kab_kode: "32|Bogor", baru: false}, {jenis: "banjir", kab_kode: "99|Antah Berantah", baru: true}, {jenis: "banjir", kab_kode: "31|Kota Administrasi Jakarta Selatan", baru: true}], ...o});

uji("U8 kabar: dibuat sama dan 31 jam lalu tidak memicu; 35|Pacitan ke 3501; nama tak dikenal dicatat; satu perangkat dua kab satu pesan", () => {
  assert.equal(R.kodeKab(PETA, "35|Pacitan").kode, "3501");
  assert.equal(R.kodeKab(PETA, "31|Kota Administrasi Jakarta Selatan").kode, "3174");
  assert.equal(R.kodeKab(PETA, "32|Kota Bogor").kode, "3271"); assert.equal(R.kodeKab(PETA, "32|Bogor").kode, "3201");
  assert.equal(R.kodeKab(PETA, null), null);
  const k = kabar();
  assert.equal(R.peristiwaKabar(k, k.dibuat, KINI, PETA).ev, null, "terbitan sama");
  assert.equal(R.peristiwaKabar(kabar({dibuat: new Date(KINI - 31 * JAM).toISOString()}), "", KINI, PETA).ev, null, "basi 31 jam");
  const {ev, tidakCocok} = R.peristiwaKabar(k, "lama", KINI, PETA);
  assert.deepEqual(tidakCocok, ["99|Antah Berantah"]);
  assert.deepEqual(Object.keys(ev.data.perKab).sort(), ["3174", "3271", "3501"]);
  assert.deepEqual(ev.data.perKab["3501"], {nama: "Kab. Pacitan", jenis: ["tanah longsor", "banjir"], n: 2});
  assert.equal(ev.data.perKab["3174"].nama, "Kota Jakarta Selatan");
  const calon = [{id: "a1", endpoint: "A", kab_kode: "3501"}, {id: "a2", endpoint: "A", kab_kode: "3271"}, {id: "b1", endpoint: "B", kab_kode: "3201"}];
  assert.deepEqual(R.penerimaKabar(ev, calon), ["a1"], "satu baris per perangkat; kab tanpa kejadian baru tidak menerima");
  const t = R.teksKabar(ev.data, ["3501", "3271"]);
  assert.equal(t.isi, "Laporan Harian BNPB: 3 kejadian baru di Kab. Pacitan dan Kota Bogor (tanah longsor, banjir). Diteruskan Centurisk97.");
  assert.doesNotMatch(t.isi, /korban|rumah|aman/i);
  assert.equal(R.teksKabar(ev.data, ["3201"]), null);
});

uji("U9 anggaran: min(20, 50 - terpakai - 5); tanpa penghitung 10", () => {
  assert.equal(R.anggaranDari(20, 0), 20); assert.equal(R.anggaranDari(20, 30), 15); assert.equal(R.anggaranDari(20, 46), 0); assert.equal(R.anggaranDari(30, 10), 30);
  assert.equal(R.anggaranDari(20, null), 10);
  R.mulaiHitung(); const awal = R.subTerpakai(); assert.equal(awal, 0);
});

/* ---------------- jalankanResmi di atas D1 sungguhan ---------------- */
const U = await siapkan("uji-prabencana-resmi"), {DB, n} = U;
let KIRIM = [], JAWAB = () => 201;
const fetchAsli = globalThis.fetch;
globalThis.fetch = async (u, o) => { const url = String(u?.url ?? u); if (/fcm\.googleapis\.com|push\.apple\.com/.test(url)) { KIRIM.push({url, ttl: o?.headers?.ttl}); return new Response(null, {status: JAWAB(url)}); } return fetchAsli(u, o); };
const env = {DB, ...VAPID};
let urut = 0;
async function langganan({kec = "33.74.01", kab = "3374", lat, lon, jr = 3, pr = 1, endpoint, uji: u = 0}) {
  endpoint ||= `https://fcm.googleapis.com/fcm/send/p${++urut}`;
  const id = await idLangganan(endpoint, kec);
  await DB.batch([DB.prepare(`INSERT INTO pw_langganan (id, endpoint, p256dh, auth, kec_kode, kab_kode, kec_nama, jenis, ambang, bahasa, uji, dibuat, terakhir_aktif) VALUES (?, ?, ?, ?, ?, ?, 'Uji', 15, 1, 'id', ?, ?, ?)`)
    .bind(id, endpoint, PERANGKAT.p256dh, PERANGKAT.auth, kec, kab, u, KINI, KINI), DB.prepare("INSERT INTO pw_langganan_resmi (langganan_id, jenis_resmi, prakiraan, lat, lon) VALUES (?, ?, ?, ?, ?)").bind(id, jr, pr, lat, lon)]);
  return {id, endpoint};
}
const peringatan = r => DB.prepare("INSERT INTO peringatan (kunci, jenis, tingkat, prov, kab, lat, lon, judul, teks, sumber, sumber_url, dibuat, berlaku_hingga) VALUES (?, ?, ?, '33', 'Kota Semarang', ?, ?, ?, ?, ?, NULL, ?, ?)")
  .bind(r.kunci, r.jenis, r.tingkat, r.lat, r.lon, r.judul, r.teks, r.sumber, r.dibuat, r.berlaku_hingga).run();
/* pembungkus D1 yang menghitung kueri calon penerima (U9: antrean tidak dipindai ulang) */
let PINDAI = 0;
const envHitung = {...env, DB: new Proxy(DB, {get: (t, k) => k === "prepare" ? sql => { if (/WHERE \(r\.jenis_resmi & \?1\)/.test(sql)) PINDAI++; return t.prepare(sql); } : typeof t[k] === "function" ? t[k].bind(t) : t[k]})};

uji("U5 jalan: baris BMKG memicu satu kiriman per perangkat (tiga kecamatan dikirim sekali), USGS tidak, TTL 15 menit", async () => {
  const tiga = "https://fcm.googleapis.com/fcm/send/tiga-kec";
  for (const [kec, lat] of [["33.74.01", -6.99], ["33.74.02", -7.02], ["33.74.03", -7.05]]) await langganan({kec, lat, lon: 110.42, endpoint: tiga});
  await langganan({lat: -6.5, lon: 106.8});   // Bogor, ~400 km: di luar radius M5,6 (150 km)
  await peringatan(baris({kunci: "gempa:G1:waspada", lat: -7.05, lon: 110.4}));
  await peringatan(baris({kunci: "gempa:U1:waspada", lat: -7.05, lon: 110.4, sumber: "Deteksi Pantau Bencana", judul: "Gempa M5,9"}));
  KIRIM = [];
  const h = await R.jalankanResmi(env, KINI, {terpakai: () => 0});
  assert.equal(h.lahir, 1, JSON.stringify(h));
  assert.deepEqual(KIRIM.map(x => x.url), [tiga], "satu kiriman ke perangkat bertiga kecamatan; Bogor di luar radius");
  assert.equal(KIRIM[0].ttl, "900");
  assert.equal(await n("pw_resmi_peristiwa"), 1, "baris USGS tidak menjadi peristiwa");
  assert.equal(await n("pw_resmi_kirim", "peristiwa = 'p:gempa:G1:waspada'"), 1);
  KIRIM = [];
  await R.jalankanResmi(env, KINI + MENIT, {terpakai: () => 0});
  assert.equal(KIRIM.length, 0, "putaran berikut tidak mengulang");
});

uji("U5 jalan: tanpa titik dan terlambat dicatat sebagai dilewati, tanpa kiriman", async () => {
  await peringatan(baris({kunci: "gempa:G3:waspada", lat: null, lon: null, dibuat: KINI + MENIT}));
  await peringatan(baris({kunci: "gempa:G4:waspada", lat: -7.05, lon: 110.4, dibuat: KINI + MENIT, berlaku_hingga: KINI - 40 * MENIT + 6 * JAM}));
  KIRIM = [];
  const h = await R.jalankanResmi(env, KINI + 2 * MENIT, {terpakai: () => 0});
  assert.equal(h.lewat, 2, JSON.stringify(h)); assert.equal(KIRIM.length, 0);
  assert.equal(await n("pw_resmi_peristiwa", "id = 'p:gempa:G3:waspada' AND catatan = 'dilewati, tanpa titik' AND selesai = 1"), 1);
  assert.equal(await n("pw_resmi_peristiwa", "id = 'p:gempa:G4:waspada' AND catatan = 'dilewati, terlambat' AND selesai = 1"), 1);
});

uji("U9 jalan: tsunami didahulukan, paling banyak 20 per menit, anggaran turun bila subrequest terpakai banyak, antrean tidak dipindai ulang", async () => {
  await DB.prepare("DELETE FROM pw_langganan").run();
  for (let i = 0; i < 30; i++) await langganan({kec: `33.74.${String(10 + i)}`, lat: -6.9 - i * 0.01, lon: 110.4});
  const t = KINI + 3 * MENIT;
  await peringatan(baris({kunci: "gempa:G5:siaga", tingkat: "Siaga", judul: "Gempa M6,4 dangkal", lat: -6.95, lon: 110.4, dibuat: t, berlaku_hingga: t - MENIT + 12 * JAM}));
  await peringatan(baris({kunci: "tsunami:G5:awas", jenis: "tsunami", tingkat: "Awas", sumber: "InaTEWS", judul: "Peringatan potensi tsunami", teks: "Berpotensi tsunami. M6,4.", lat: -6.95, lon: 110.4, dibuat: t + 1, berlaku_hingga: t - MENIT + 12 * JAM}));
  KIRIM = []; PINDAI = 0;
  const h1 = await R.jalankanResmi(envHitung, t + MENIT, {terpakai: () => 0});
  assert.equal(h1.lahir, 2, JSON.stringify(h1));
  assert.equal(PINDAI, 1, "satu pindai calon untuk bit gempa dan tsunami sekaligus");
  assert.equal(KIRIM.length, 20, "paling banyak 20 per menit");
  assert.equal(await n("pw_resmi_kirim", "peristiwa = 'p:tsunami:G5:awas'"), 20, "tsunami lebih dulu");
  assert.equal(await n("pw_resmi_kirim", "peristiwa = 'p:gempa:G5:siaga'"), 0);
  KIRIM = []; PINDAI = 0;
  await R.jalankanResmi(envHitung, t + 2 * MENIT, {terpakai: () => 40});
  assert.equal(KIRIM.length, 5, "50 - 40 - 5 = 5");
  assert.equal(PINDAI, 0, "antrean tidak dipindai ulang");
  assert.equal(await n("pw_resmi_kirim", "peristiwa = 'p:tsunami:G5:awas'"), 25);
  KIRIM = [];
  await R.jalankanResmi(envHitung, t + 3 * MENIT, {terpakai: () => 48});
  assert.equal(KIRIM.length, 0, "anggaran habis: tunda ke menit berikutnya");
});

uji("U9 jalan: jeda per jenis menghentikan dan mencatat; jeda global menghentikan semua; langganan mati dihapus", async () => {
  const t = KINI + 10 * MENIT;
  await DB.prepare("INSERT INTO pw_resmi_jeda (jenis, oleh, sejak) VALUES ('gempa', 'uji', ?)").bind(t).run();
  KIRIM = [];
  await R.jalankanResmi(env, t, {terpakai: () => 0});
  assert.ok(KIRIM.length > 0, "tsunami tetap jalan");
  assert.equal(await n("pw_resmi_peristiwa", "id = 'p:gempa:G5:siaga' AND selesai = 1 AND catatan = 'dihentikan, jenis dijeda staf'"), 1);
  await DB.prepare("DELETE FROM pw_resmi_jeda").run();
  await DB.prepare("INSERT INTO pw_kendali (kunci, nilai) VALUES ('jeda', '1') ON CONFLICT(kunci) DO UPDATE SET nilai = '1'").run();
  KIRIM = [];
  assert.equal((await R.jalankanResmi(env, t + MENIT, {terpakai: () => 0})).lewat, "jeda");
  assert.equal(KIRIM.length, 0);
  await DB.prepare("DELETE FROM pw_kendali WHERE kunci = 'jeda'").run();
  const m = await langganan({kec: "33.74.99", lat: -6.95, lon: 110.41});
  await peringatan(baris({kunci: "gempa:G6:waspada", lat: -6.95, lon: 110.4, dibuat: t + 2 * MENIT, berlaku_hingga: t + MENIT + 6 * JAM}));
  JAWAB = u => u === m.endpoint ? 410 : 201;
  await R.jalankanResmi(env, t + 3 * MENIT, {terpakai: () => 0});
  JAWAB = () => 201;
  assert.equal(await n("pw_langganan", `id = '${m.id}'`), 0, "410: langganan dihapus");
  assert.equal(await n("pw_langganan_resmi", `langganan_id = '${m.id}'`), 0, "baris samping ikut terhapus");
});

uji("U9 jalan: mode PW_UJI hanya ke langganan uji; tanpa kunci VAPID warga langsung lewat", async () => {
  assert.equal((await R.jalankanResmi({DB}, KINI, {terpakai: () => 0})).lewat, "kunci VAPID warga belum terpasang");
  await DB.prepare("DELETE FROM pw_langganan").run();
  const biasa = await langganan({lat: -7.3, lon: 110.5}), coba = await langganan({lat: -7.31, lon: 110.5, uji: 1});
  const t = KINI + 20 * MENIT;
  await peringatan(baris({kunci: "gempa:G7:waspada", lat: -7.3, lon: 110.5, dibuat: t, berlaku_hingga: t - MENIT + 6 * JAM}));
  KIRIM = [];
  await R.jalankanResmi({...env, PW_UJI: "1"}, t + MENIT, {terpakai: () => 0});
  assert.deepEqual(KIRIM.map(x => x.url), [coba.endpoint]);
  assert.ok(biasa.endpoint);
});

uji("U7 jalan: kenaikan level gunung api memicu, penurunan tidak; TTL 1 jam", async () => {
  await DB.prepare("DELETE FROM pw_langganan").run();
  const s = {nama: "Merapi", lat: -7.54, lon: 110.446, radius_km: 3};
  const dekat = await langganan({lat: -7.54 + 10 / 111, lon: 110.446}), jauh = await langganan({lat: -7.54 + 40 / 111, lon: 110.446});
  const t = KINI + 30 * MENIT;
  await DB.batch([DB.prepare("INSERT INTO gunungapi_ubah (nama, dari, ke, naik, waktu) VALUES ('Merapi', 2, 3, 1, ?)").bind(t),
    DB.prepare("INSERT INTO gunungapi_ubah (nama, dari, ke, naik, waktu) VALUES ('Merapi', 3, 2, 0, ?)").bind(t + 1)]);
  KIRIM = [];
  const muat = async j => j.endsWith("gunungapi_status.json") ? {gunung: [s]} : null;
  const h = await R.jalankanResmi(env, t + MENIT, {terpakai: () => 0, muat});
  assert.equal(h.lahir, 1, JSON.stringify(h));
  assert.deepEqual(KIRIM.map(x => x.url), [dekat.endpoint]); assert.equal(KIRIM[0].ttl, "3600");
  assert.equal(await n("pw_resmi_peristiwa", "jenis = 'erupsi'"), 1);
  assert.ok(jauh.endpoint);
});

uji("U8 jalan: kabar ditahan jam tenang 22.00-05.00 WIB lalu terkirim; satu pesan per perangkat per hari; TTL 6 jam", async () => {
  await DB.prepare("DELETE FROM pw_langganan").run();
  const a = "https://fcm.googleapis.com/fcm/send/kabar-a";
  await langganan({kec: "35.01.01", kab: "3501", lat: -8.2, lon: 111.1, jr: 4, endpoint: a});
  await langganan({kec: "32.71.01", kab: "3271", lat: -6.6, lon: 106.8, jr: 4, endpoint: a});
  await langganan({kec: "35.01.02", kab: "3501", lat: -8.2, lon: 111.2, jr: 3});   // kabar tidak dipilih
  const malam = Date.UTC(2026, 11, 2, 16, 33), pagi = Date.UTC(2026, 11, 2, 22, 33);   // 23.33 WIB dan 05.33 WIB
  const k = kabar({dibuat: new Date(malam - 2 * JAM).toISOString()}), muat = async j => j.endsWith("kabar.json") ? k : j.endsWith("desa_cari.json") ? {kab: KAB} : null;
  KIRIM = [];
  const h1 = await R.jalankanResmi(env, malam, {jenis: ["kabar"], terpakai: () => 0, muat});
  assert.equal(h1.lahir, 1, JSON.stringify(h1)); assert.equal(KIRIM.length, 0, "jam tenang");
  assert.equal(h1.tidak_cocok, 1);
  assert.equal(await n("pw_resmi_peristiwa", "jenis = 'kabar' AND ditahan_sampai IS NOT NULL"), 1);
  const h2 = await R.jalankanResmi(env, pagi, {jenis: ["kabar"], terpakai: () => 0, muat});
  assert.deepEqual(KIRIM.map(x => x.url), [a], JSON.stringify(h2)); assert.equal(KIRIM[0].ttl, String(6 * 3600));
  KIRIM = [];
  await R.jalankanResmi(env, pagi + JAM, {jenis: ["kabar"], terpakai: () => 0, muat: async j => j.endsWith("kabar.json") ? {...k, dibuat: new Date(pagi).toISOString()} : {kab: KAB}});
  assert.equal(KIRIM.length, 0, "terbitan kedua di hari yang sama tidak mengirim lagi ke perangkat yang sama");
  globalThis.fetch = fetchAsli;
});
