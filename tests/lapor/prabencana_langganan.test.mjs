/* PI-11 (paket data/kajian-bnpb/lapor-prabencana, RENCANA-UJI U15, U16) dan rute staf PI-10: jenis_resmi dan prakiraan di rute langganan, ubah, status;
   langganan hanya-resmi lolos CHECK lama dan tidak menerima prakiraan; pusat kecamatan dari pencari desa; isi-ulang pusat langganan lama; ringkas dan jeda staf.
   Worker utuh di workerd (Miniflare) dengan D1 sungguhan dan aset public/ apa adanya. Jalan: node --test tests/lapor/prabencana_langganan.test.mjs */
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {siapkan, berantai, ADMIN} from "../warga/_bnpb.mjs";
import "../../src/worker.js";
import * as H from "../../src/hak.js";
import {penerima, idLangganan} from "../../src/pw_inti.js";
import {pusatKec, penerimaGempa, isiPusatLama} from "../../src/pw_resmi.js";
import {buatWilayah} from "../../src/lapor_wilayah.js";

const uji = berantai();
const VAPID = {VAPID_PUBLIK_WARGA: "B" + "A".repeat(86), VAPID_PRIVAT_WARGA: "d".repeat(43), VAPID_SUBJEK: "mailto:uji@contoh.id"};
const U = await siapkan("uji-prabencana-langganan", {ikat: VAPID}), {api, DB, n} = U;
const PB = {"x-pb": "1"}, KUNCI = {p256dh: "B" + "x".repeat(86), auth: "a".repeat(22)};
const EP1 = "https://fcm.googleapis.com/fcm/send/resmi-satu", EP2 = "https://fcm.googleapis.com/fcm/send/resmi-dua", EP3 = "https://web.push.apple.com/resmi-lama";
const LAMA = await idLangganan(EP3, "31.75.06");
const WIL = buatWilayah(async j => JSON.parse(readFileSync(new URL(`../../public${j}`, import.meta.url), "utf8")));

uji("U15 langganan hanya-resmi: prakiraan 0 lolos CHECK lama (jenis tetap 15), baris samping berpusat kecamatan", async () => {
  const r = await api("POST", "/api/lapor/peringatan/langganan", {endpoint: EP1, kunci: KUNCI, kec: ["31.75.06"], prakiraan: 0, jenis_resmi: 1}, PB);
  assert.equal(r.s, 200, r.t); assert.equal(r.j.prakiraan, 0); assert.equal(r.j.jenis_resmi, 1); assert.equal(r.j.jenis, 15);
  const b = await DB.prepare("SELECT l.jenis, r.jenis_resmi, r.prakiraan, r.lat, r.lon FROM pw_langganan l JOIN pw_langganan_resmi r ON r.langganan_id = l.id WHERE l.endpoint = ?").bind(EP1).first();
  assert.equal(b.jenis, 15); assert.equal(b.prakiraan, 0); assert.equal(b.jenis_resmi, 1);
  assert.ok(b.lat > -6.3 && b.lat < -6.1 && b.lon > 106.85 && b.lon < 107.0, `pusat Cakung ${b.lat},${b.lon}`);
  assert.equal((await api("POST", "/api/lapor/peringatan/ubah", {endpoint: EP1, kunci: KUNCI, kec: ["31.75.06"], prakiraan: 0, jenis_resmi: 0}, PB)).s, 400, "tanpa jenis apa pun ditolak");
  assert.equal((await api("POST", "/api/lapor/peringatan/ubah", {endpoint: EP1, kunci: KUNCI, kec: ["31.75.06"], prakiraan: 0, jenis_resmi: 8}, PB)).j.jenis_resmi, 1, "jenis_resmi di luar 0..7 diabaikan, nilai lama tetap");
  const s = await api("POST", "/api/lapor/peringatan/status", {endpoint: EP1}, PB);
  assert.deepEqual([s.j.resmi_tersedia, s.j.jenis_resmi, s.j.prakiraan], [true, 1, 0]);
});

uji("U15 langganan hanya-resmi tidak menerima prakiraan tetapi menerima gempa", async () => {
  const baris = await H.pwPenerima({DB}, H.pelakuPwCron, "3175", "", false, true);
  assert.equal(baris.length, 1); assert.equal(baris[0].prakiraan, 0);
  assert.deepEqual(penerima(baris, [{jenis: "BNJ", tanggal: "2026-12-03", lv: 3}]), [], "prakiraan Awas tidak dikirim ke langganan hanya-resmi");
  assert.equal(penerima(baris.map(b => ({...b, prakiraan: 1})), [{jenis: "BNJ", tanggal: "2026-12-03", lv: 3}]).length, 1, "pembanding: prakiraan 1 menerima");
  const calon = await H.pwrCalon({DB}, H.pelakuPwCron, 1, false);
  const ev = {jenis: "gempa", data: {lat: -6.2, lon: 106.95, m: 5.5}};
  assert.deepEqual(penerimaGempa(ev, calon), [calon[0].id], "gempa M5,5 dekat Cakung menjangkau langganan hanya-resmi");
});

uji("Q4: pelanggan baru gempa dan erupsi menyala, kabar mati; pelanggan lama tanpa baris samping tetap 0 sampai menyalakan sendiri", async () => {
  const r = await api("POST", "/api/lapor/peringatan/langganan", {endpoint: EP2, kunci: KUNCI, kec: ["31.75.07"], jenis: 3, ambang: 2}, PB);
  assert.equal(r.s, 200, r.t); assert.equal(r.j.jenis_resmi, 3); assert.equal(r.j.prakiraan, 1);
  await DB.prepare(`INSERT INTO pw_langganan (id, endpoint, p256dh, auth, kec_kode, kab_kode, kec_nama, jenis, ambang, bahasa, uji, dibuat, terakhir_aktif)
    VALUES (?, ?, ?, ?, '31.75.06', '3175', 'Cakung', 15, 1, 'id', 0, 1, 1)`).bind(LAMA, EP3, KUNCI.p256dh, KUNCI.auth).run();
  const s = await api("POST", "/api/lapor/peringatan/status", {endpoint: EP3}, PB);
  assert.deepEqual([s.j.aktif, s.j.jenis_resmi, s.j.prakiraan], [true, 0, 1], "pita Jenis baru tampil dari jenis_resmi 0");
  const u = await api("POST", "/api/lapor/peringatan/ubah", {endpoint: EP3, kunci: KUNCI, kec: ["31.75.06"], jenis: 15, ambang: 1}, PB);
  assert.equal(u.j.jenis_resmi, 0, "simpan ulang dari halaman lama tidak menyalakan jenis baru");
  const y = await api("POST", "/api/lapor/peringatan/ubah", {endpoint: EP3, kunci: KUNCI, kec: ["31.75.06"], jenis: 15, ambang: 1, jenis_resmi: 3}, PB);
  assert.equal(y.j.jenis_resmi, 3, "tombol Nyalakan");
});

uji("U16 pusat kecamatan: rata-rata pusat desa berawalan kode; kecamatan tanpa desa memberi null dan tidak menerima gempa", async () => {
  const tiruan = {cariNama: async (q, dalam) => [{tingkat: "desa", kode: dalam + "2001"}, {tingkat: "desa", kode: dalam + "2002"}, {tingkat: "desa", kode: "99.99.99.0001"}],
    pusat: async kd => ({"11.01.01.2001": {lat: -1, lon: 100}, "11.01.01.2002": {lat: -2, lon: 102}})[kd] || null};
  assert.deepEqual(await pusatKec(tiruan, "11.01.01"), {lat: -1.5, lon: 101, n: 2}, "desa kode lain tidak ikut");
  assert.equal(await pusatKec({cariNama: async () => [], pusat: async () => null}, "11.01.02"), null);
  assert.equal(await pusatKec(tiruan, "bukan-kode"), null);
  const desa = (await WIL.cariNama("", "31.75.06.")).filter(d => d.tingkat === "desa");
  const pts = (await Promise.all(desa.map(d => WIL.pusat(d.kode)))).filter(Boolean);
  const p = await pusatKec(WIL, "31.75.06");
  assert.equal(p.n, pts.length); assert.ok(Math.abs(p.lat - pts.reduce((s, x) => s + x.lat, 0) / pts.length) < 1e-4);
  assert.deepEqual(penerimaGempa({jenis: "gempa", data: {lat: -6.2, lon: 106.9, m: 6}}, [{id: "n", endpoint: "N", lat: null, lon: null}]), []);
});

uji("isi-ulang pusat langganan lama: dibatasi per putaran, jenis_resmi 0, prakiraan 1", async () => {
  await DB.prepare("DELETE FROM pw_langganan_resmi WHERE langganan_id = ?").bind(LAMA).run();
  const h = await isiPusatLama({DB}, 10, WIL);
  assert.equal(h.isi, 1, JSON.stringify(h));
  const b = await DB.prepare("SELECT jenis_resmi, prakiraan, lat FROM pw_langganan_resmi WHERE langganan_id = ?").bind(LAMA).first();
  assert.equal(b.jenis_resmi, 0); assert.equal(b.prakiraan, 1); assert.ok(b.lat < -6);
  assert.equal((await isiPusatLama({DB}, 10, WIL)).isi, 0, "sudah terisi: tidak ada pekerjaan");
});

uji("rute staf resmi: ringkas dan jeda hanya untuk admin atau staf Pusdalops; jeda wajib x-pb dan jenis sah", async () => {
  assert.equal((await api("GET", "/api/lapor/peringatan/resmi/ringkas")).s, 403);
  const r = await api("GET", "/api/lapor/peringatan/resmi/ringkas", undefined, ADMIN);
  assert.equal(r.s, 200, r.t); assert.ok(r.j.langganan.some(x => x.kab_kode === "3175")); assert.equal(r.j.jeda_global, false);
  assert.ok(!r.t.includes("fcm.googleapis.com"), "endpoint push tidak keluar ke staf");
  assert.equal((await api("POST", "/api/lapor/peringatan/resmi/jeda", {jenis: "gempa", jeda: true}, PB)).s, 403, "tanpa staf");
  assert.equal((await api("POST", "/api/lapor/peringatan/resmi/jeda", {jenis: "gempa", jeda: true}, ADMIN)).s, 403, "tanpa x-pb");
  assert.equal((await api("POST", "/api/lapor/peringatan/resmi/jeda", {jenis: "prakiraan", jeda: true}, {...ADMIN, ...PB})).s, 400);
  const j = await api("POST", "/api/lapor/peringatan/resmi/jeda", {jenis: "gempa", jeda: true}, {...ADMIN, ...PB});
  assert.equal(j.s, 200, j.t); assert.deepEqual(j.j.jeda, ["gempa"]);
  assert.equal(await n("pw_resmi_jeda", "jenis = 'gempa'"), 1);
  assert.deepEqual((await api("POST", "/api/lapor/peringatan/resmi/jeda", {jenis: "gempa", jeda: false}, {...ADMIN, ...PB})).j.jeda, []);
});
