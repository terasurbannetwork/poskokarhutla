/* Peringatan dini warga (paket pwa-peringatan, PW-06, PW-07) di workerd (Miniflare) dengan D1 sungguhan dan migrasi 0163 apa adanya.
   Rute langganan, status, berhenti, cari, dan pemicu cron yang menulis pw_status, pw_peristiwa, pw_kendali. Tidak ada kiriman ke jaringan:
   langganan uji ada di kab yang tidak punya peristiwa, jadi pengirim tidak memanggil layanan push.
   Jalankan: node --test tests/lapor/peringatan_rute.test.mjs */
import assert from "node:assert/strict";
import {siapkan, berantai, ADMIN, sha256} from "../warga/_bnpb.mjs";
import "../../src/worker.js";   // worker dulu: modul saling impor (siklus)
import {jalankanPeringatan} from "../../src/pw_peringatan.js";
import {idLangganan} from "../../src/pw_inti.js";

const uji = berantai();
const VAPID = {VAPID_PUBLIK_WARGA: "B" + "A".repeat(86), VAPID_PRIVAT_WARGA: "d".repeat(43), VAPID_SUBJEK: "mailto:uji@contoh.id"};
const U = await siapkan("uji-peringatan", {ikat: VAPID}), {api, DB, n} = U;
const PB = {"x-pb": "1"};
const EP = "https://fcm.googleapis.com/fcm/send/uji-perangkat-satu", EP2 = "https://web.push.apple.com/uji-perangkat-dua";
const KUNCI = {p256dh: "B" + "x".repeat(86), auth: "a".repeat(22)};

uji("kunci publik tersedia bila VAPID warga terpasang; cari kecamatan tanpa akun", async () => {
  const k = await api("GET", "/api/lapor/peringatan/kunci");
  assert.equal(k.s, 200); assert.equal(k.j.tersedia, true); assert.equal(k.j.publik, VAPID.VAPID_PUBLIK_WARGA);
  const c = await api("GET", "/api/lapor/peringatan/cari?q=cakung");
  assert.equal(c.s, 200); assert.ok(c.j.hasil.some(x => x.kode === "31.75.06"), JSON.stringify(c.j));
});

uji("langganan: x-pb wajib, endpoint di luar layanan push ditolak, kecamatan 1 sampai 3, simpan satu baris per kecamatan", async () => {
  const b = {endpoint: EP, kunci: KUNCI, kec: ["31.75.06"], jenis: 15, ambang: 1};
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", b)).s, 403, "tanpa x-pb");
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {...b, endpoint: "https://contoh.com/push/x"}, PB)).s, 400, "endpoint sembarang");
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {...b, kec: ["31.75.01", "31.75.02", "31.75.03", "31.75.04"]}, PB)).s, 400, "lebih dari 3 kecamatan");
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {...b, kec: ["99.99.99"]}, PB)).s, 400, "kecamatan tidak dikenal");
  const r = await api("POST", "/api/lapor/peringatan/langganan", {...b, kec: ["31.75.06", "31.75.07"]}, PB);
  assert.equal(r.s, 200, r.t); assert.deepEqual(r.j.kec.map(x => x.kode), ["31.75.06", "31.75.07"]);
  assert.equal(await n("pw_langganan", `endpoint = '${EP}'`), 2);
  assert.equal(await n("pw_langganan", "kab_kode = '3175'"), 2);
});

uji("ubah daftar kecamatan menghapus yang tidak dipilih lagi; status hanya untuk pemegang endpoint; berhenti menghapus semua", async () => {
  const r = await api("POST", "/api/lapor/peringatan/ubah", {endpoint: EP, kunci: KUNCI, kec: ["31.75.07"], jenis: 1, ambang: 2}, PB);
  assert.equal(r.s, 200, r.t);
  assert.equal(await n("pw_langganan", `endpoint = '${EP}'`), 1);
  const s = await api("POST", "/api/lapor/peringatan/status", {endpoint: EP}, PB);
  assert.deepEqual(s.j.kec.map(x => x.kode), ["31.75.07"]); assert.equal(s.j.jenis, 1); assert.equal(s.j.ambang, 2);
  assert.equal((await api("POST", "/api/lapor/peringatan/status", {endpoint: EP2}, PB)).j.aktif, false);
  assert.equal((await api("POST", "/api/lapor/peringatan/berhenti", {endpoint: EP}, PB)).s, 200);
  assert.equal(await n("pw_langganan", `endpoint = '${EP}'`), 0);
});

uji("cron: peristiwa naik tingkat tercatat sekali per terbitan; terbitan sama tidak diulang; tanpa penerima peristiwa selesai", async () => {
  // langganan uji di kab lain (Bogor 3201), peristiwa di Jakarta Timur 3175: pengirim tidak memanggil layanan push
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {endpoint: EP2, kunci: KUNCI, kec: ["32.01.01"], jenis: 15, ambang: 1}, PB)).s, 200);
  const kini = Date.now(), tgl = d => new Date(kini + 7 * 3600e3 + d * 864e5).toISOString().slice(0, 10);
  const P = {dibuat: new Date(kini - 3600e3).toISOString(), kode: {HJN: {kol: ["tot"], hari: [tgl(0), tgl(1), tgl(2)]}, BNJ: {kol: ["lv", "ps"]}, LSR: {kol: ["lv", "ps"]}, ASP: {kol: ["pm", "kat"]}, CEX: {kol: ["emb", "lv"]}},
    kab: [{id: "3175", nama: "Kota Administrasi Jakarta Timur", BNJ: [[2, 0], [0, 0], [1, 0]], LSR: [[0, 0], [0, 0], [0, 0]], ASP: [null, null, null], CEX: [[0, 0], [0, 0], [0, 0]]}]};
  const env = {DB, ...VAPID}, muat = () => async () => P;
  const h1 = await jalankanPeringatan(env, kini, muat);
  assert.equal(h1.peristiwa, 1, JSON.stringify(h1));
  assert.equal(await n("pw_status", "kab_kode = '3175'"), 2, "dua sel naik: banjir hari 1 dan hari 3");
  assert.equal(await n("pw_kendali", `kunci = 'dibuat_terakhir' AND nilai = '${P.dibuat}'`), 1);
  assert.equal(h1.kirim?.ok ?? 0, 0, "tidak ada penerima di 3175");
  assert.equal(await n("pw_peristiwa", "selesai = 1"), 1, "peristiwa tanpa penerima langsung selesai");
  const h2 = await jalankanPeringatan(env, kini + 60e3, muat);
  assert.equal(h2.peristiwa, undefined, "terbitan sama tidak diproses ulang");
  assert.equal(await n("pw_peristiwa"), 1);
  const P2 = {...P, dibuat: new Date(kini).toISOString()};   // terbitan baru dengan tingkat sama: tidak ada peristiwa baru
  await jalankanPeringatan(env, kini + 120e3, () => async () => P2);
  assert.equal(await n("pw_peristiwa"), 1, "tingkat sama di terbitan baru tidak memicu");
  await DB.prepare("INSERT INTO pw_kendali (kunci, nilai) VALUES ('jeda', '1') ON CONFLICT(kunci) DO UPDATE SET nilai = '1'").run();
  assert.equal((await jalankanPeringatan(env, kini + 180e3, () => async () => ({...P, dibuat: "x"}))).lewat, "jeda");
});

uji("DP-13: status.json hilang = tanpa push; status naik jadi peristiwa; satu notifikasi per perangkat per kab per jenis per hari lintas kedua pemicu", async () => {
  const kini = Date.now() + 86400e3 * 3, wib = d => new Date(kini + 7 * 3600e3 + d * 864e5).toISOString().slice(0, 10);   // hari baru: tidak bentrok dengan uji di atas
  const dibuat = new Date(kini - 3600e3).toISOString();
  const hasHipo = {dibuat, kab: {"3172": {BNJ: {s: 2, hari: [0, 2, 0, 0], hipotesis: true}}}};
  const P = {dibuat, kode: {HJN: {kol: ["tot"], hari: [wib(0), wib(1), wib(2)]}, BNJ: {kol: ["lv", "ps"]}, LSR: {kol: ["lv", "ps"]}, ASP: {kol: ["pm", "kat"]}, CEX: {kol: ["emb", "lv"]}},
    kab: [{id: "3172", nama: "Kota Jakarta Utara", BNJ: [[0, 0], [0, 0], [0, 0]], LSR: [[0, 0], [0, 0], [0, 0]], ASP: [null, null, null], CEX: [[0, 0], [0, 0], [0, 0]]}]};
  const muat = () => async () => P, media = isi => ({get: async () => isi && ({text: async () => JSON.stringify(isi)})});
  const hStatus = {...hasHipo, dibuat: new Date(kini - 3600e3).toISOString().replace("Z", "+00:00")};
  await DB.prepare("DELETE FROM pw_kendali WHERE kunci = 'jeda'").run();
  const tanpa = await jalankanPeringatan({DB, ...VAPID, MEDIA: media(null)}, kini, muat);
  assert.equal(tanpa.peristiwa_status, undefined, "berkas hilang: tidak ada pemicu status");
  assert.equal(await n("pw_kendali_status"), 0);
  // perangkat berlangganan di 3172 dan SUDAH menerima BNJ hari ini lewat pemicu lain: pemicu status tidak mengirim lagi
  const EP3 = "https://fcm.googleapis.com/fcm/send/uji-perangkat-tiga";
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {endpoint: EP3, kunci: KUNCI, kec: ["31.72.01"], jenis: 15, ambang: 1}, PB)).s, 200);
  await DB.prepare("INSERT INTO pw_kirim_harian (perangkat, kab_kode, jenis, tanggal) VALUES (?1, '3172', 'BNJ', ?2)").bind(await idLangganan(EP3, ""), wib(0)).run();
  const h = await jalankanPeringatan({DB, ...VAPID, MEDIA: media(hStatus)}, kini, muat);
  assert.equal(h.peristiwa_status, 1, JSON.stringify([h, dibuat, wib(0)]));
  assert.equal(await n("pw_status", `kab_kode = '3172' AND jenis = 'BNJ'`), 1);
  assert.equal(h.kirim?.ok ?? 0, 0, "dedupe: tidak ada kiriman");
  assert.equal(await n("pw_peristiwa", "kab_kode = '3172' AND selesai = 1"), 1);
  assert.equal(await n("pw_kirim_harian", "kab_kode = '3172'"), 1);
  const lagi = await jalankanPeringatan({DB, ...VAPID, MEDIA: media(hStatus)}, kini + 60e3, muat);
  assert.equal(lagi.peristiwa_status, undefined, "terbitan status sama tidak diproses ulang");
});

uji("DP-13 tanpa migrasi 0184: pemicu status dilewati, jalur prediksi tetap mengirim", async () => {
  await DB.prepare("DROP TABLE pw_kirim_harian").run(); await DB.prepare("DROP TABLE pw_kendali_status").run();
  const kini = Date.now() + 86400e3 * 6, wib = d => new Date(kini + 7 * 3600e3 + d * 864e5).toISOString().slice(0, 10), dibuat = new Date(kini - 3600e3).toISOString();
  const EP4 = "https://fcm.googleapis.com/fcm/send/uji-perangkat-empat";
  assert.equal((await api("POST", "/api/lapor/peringatan/langganan", {endpoint: EP4, kunci: KUNCI, kec: ["31.73.01"], jenis: 15, ambang: 1}, PB)).s, 200);
  const P = {dibuat, kode: {HJN: {kol: ["tot"], hari: [wib(0), wib(1), wib(2)]}, BNJ: {kol: ["lv", "ps"]}, LSR: {kol: ["lv", "ps"]}, ASP: {kol: ["pm", "kat"]}, CEX: {kol: ["emb", "lv"]}},
    kab: [{id: "3173", nama: "Kota Jakarta Pusat", BNJ: [[2, 0], [0, 0], [0, 0]], LSR: [[0, 0], [0, 0], [0, 0]], ASP: [null, null, null], CEX: [[0, 0], [0, 0], [0, 0]]}]};
  const media = {get: async () => ({text: async () => JSON.stringify({dibuat, kab: {}})})};
  // kunci VAPID uji palsu: pengirim nyata melempar saat menandatangani, artinya jalur kirim tercapai (bukan galat tabel hilang)
  const e = await jalankanPeringatan({DB, ...VAPID, MEDIA: media}, kini, () => async () => P).then(() => null, x => x);
  assert.ok(e && !/no such table/i.test(String(e.message)), "jalur kirim tercapai tanpa galat tabel: " + e);
  assert.equal(await n("pw_peristiwa", "kab_kode = '3173'"), 1, "peristiwa prediksi tercatat");
  assert.equal(await n("pw_kendali", `kunci = 'dibuat_terakhir' AND nilai = '${dibuat}'`), 1);
});

uji("PW-07 staf: tamu 401/403, Pusdalops boleh ringkas tapi bukan jeda, admin keduanya; jeda menahan cron; ringkas hanya angka", async () => {
  const sesiStaf = async (id, peran) => { const tok = (id.slice(0, 2) + "7d").repeat(32).slice(0, 64);
    await DB.batch([DB.prepare(`INSERT INTO staf (id, username, nama, nip, unit, email, wa, peran, wilayah, garam, sandi_sha, wajib_ganti, dibuat, dibuat_oleh, dummy)
      VALUES (?, ?, 'Nama', ?, 'Unit', ?, ?, ?, '[]', 'gggggggggggggggggggggggggggggggg', ?, 0, 1, 'tes', 0)`).bind(id, "uji" + id.slice(0, 6), "200" + id.slice(0, 4), id.slice(0, 4) + "@b.id", "6281200" + id.slice(0, 4) + id.slice(-1), JSON.stringify([peran]), "a".repeat(64)),
      DB.prepare("INSERT INTO staf_sesi (token_sha, staf_id, dibuat, kedaluwarsa) VALUES (?, ?, 1, ?)").bind(sha256(tok), id, Date.now() + 3600e3)]);
    return {cookie: `sesi_staf=${tok}`, origin: "http://bnpb.lokal", "x-pb": "1"}; };
  const pus = await sesiStaf("1111aaaa22220001", "pusdalops"), lain = await sesiStaf("3333aaaa44440002", "tmc");
  const R = "/api/lapor/peringatan/staf/ringkas", J = "/api/lapor/peringatan/staf/jeda", AD = {...ADMIN, ...PB};
  await DB.prepare("DELETE FROM pw_kendali WHERE kunci = 'jeda'").run();
  assert.equal((await api("GET", R)).s, 403, "tamu"); assert.equal((await api("GET", R, undefined, lain)).s, 403, "staf peran lain");
  const r = await api("GET", R, undefined, pus); assert.equal(r.s, 200, r.t);
  assert.equal(r.j.tersedia, true); assert.equal(r.j.jeda, false);
  assert.ok(r.j.langganan.every(x => Object.keys(x).sort().join() === "kab_kode,n"), "hanya kab dan jumlah");
  assert.ok(r.j.peristiwa_7_hari.total >= 1); assert.ok(r.j.peristiwa_7_hari.per_hari_jenis.some(x => x.jenis === "BNJ" && x.n >= 1));
  assert.ok(!/endpoint|p256dh|auth|fcm\.googleapis|apple/i.test(r.t), "tanpa endpoint atau kunci");
  assert.equal((await api("GET", R, undefined, ADMIN)).s, 200, "admin boleh ringkas");
  assert.equal((await api("POST", J, {nyala: true}, PB)).s, 403, "tamu"); assert.equal((await api("POST", J, {nyala: true}, pus)).s, 403, "Pusdalops bukan admin");
  assert.equal((await api("POST", J, {nyala: true}, ADMIN)).s, 403, "tanpa x-pb");
  assert.equal((await api("POST", J, {nyala: "ya"}, AD)).s, 400);
  assert.equal((await api("POST", J, {nyala: true}, {...AD, origin: "http://jahat.example"})).s, 403, "lintas asal");
  assert.equal((await api("POST", J, {nyala: true}, AD)).s, 200);
  assert.equal((await api("GET", R, undefined, pus)).j.jeda, true);
  const env = {DB, ...VAPID}; assert.equal((await jalankanPeringatan(env, Date.now() + 9e5, () => async () => null)).lewat, "jeda", "jeda menahan cron");
  assert.equal((await api("POST", J, {nyala: false}, AD)).s, 200);
  const mati = await api("GET", R, undefined, pus); assert.equal(mati.j.jeda, false);
  // jejak jeda (migrasi 0192): tiap nyala dan mati tercatat siapa dan kapan, hanya bisa ditambah
  const log = (await DB.prepare("SELECT nyala, oleh, waktu FROM pw_jeda_log ORDER BY id").all()).results;
  assert.deepEqual(log.map(x => x.nyala), [1, 0], "dua baris: nyala lalu mati; kiriman yang ditolak tidak tercatat");
  assert.ok(log.every(x => /^[0-9a-f]{12}$/.test(x.oleh) && x.waktu > 0), "pelaku = penanda sesi admin, bukan token");
  assert.equal(mati.j.jeda_terakhir.nyala, false); assert.equal(mati.j.jeda_terakhir.oleh, log[1].oleh); assert.match(mati.j.jeda_terakhir.waktu, /^\d{4}-\d\d-\d\dT/);
  await assert.rejects(DB.prepare("UPDATE pw_jeda_log SET nyala = 1").run(), /hanya bisa ditambah/);
  await assert.rejects(DB.prepare("DELETE FROM pw_jeda_log").run(), /hanya bisa ditambah/);
  // migrasi 0192 belum diterapkan: jeda (rem darurat) tetap jalan, jawabannya mengaku tidak tercatat, ringkas menulis belum tersedia
  await DB.batch([DB.prepare("DROP TRIGGER pw_jeda_log_tetap_hapus"), DB.prepare("DROP TRIGGER pw_jeda_log_tetap_ubah"), DB.prepare("DROP TABLE pw_jeda_log")]);
  const tj = await api("POST", J, {nyala: true}, AD); assert.equal(tj.s, 200, tj.t); assert.equal(tj.j.tercatat, false);
  const tr = await api("GET", R, undefined, pus); assert.equal(tr.j.jeda, true); assert.deepEqual(tr.j.jeda_terakhir, {tersedia: false});
  assert.equal((await api("POST", J, {nyala: false}, AD)).j.tercatat, false);
  // migrasi 0163 belum diterapkan: jawaban jelas, bukan 500 dan bukan nol
  await DB.prepare("DROP TABLE pw_langganan").run();
  const b = await api("GET", R, undefined, pus); assert.equal(b.s, 200); assert.equal(b.j.tersedia, false); assert.equal(b.j.langganan, undefined);
  await DB.prepare("DROP TABLE pw_kendali").run();
  const bj = await api("POST", J, {nyala: true}, AD); assert.equal(bj.s, 503); assert.equal(bj.j.tersedia, false);
});
