/* Alun-alun Terpadu bagian Worker (data/kajian-bnpb/alun-terpadu/RENCANA-UJI.md U-1 sampai U-26): kabupaten baku, kotak masuk akun instansi, balasan lembaga, status dan riwayat,
   tanda tidak valid, pemberitahuan, ingest Buku Besar, rekap R2, kabar warga per kejadian. Worker utuh di workerd + D1 lokal (migrasi apa adanya), akun instansi dan sesi masuk
   lewat alur sungguhan. Jalankan: node --test tests/warga/alun_terpadu.test.mjs */
import assert from "node:assert/strict";
import {execFileSync} from "node:child_process";
import {siapkan, berantai, ADMIN, MOD2, sha256} from "./_bnpb.mjs";
import path from "node:path";
import {AKAR} from "./_bantu.mjs";
import {PROFIL_KUNCI, denganProfil} from "./_profil.mjs";
import "../../src/worker.js";
import {NAMA_KAB4, namaKab4, kab4Dari} from "../../src/siklus_kab.js";
import {ALASAN_TUTUP, transisiSah, REKAP_LAMA_JAM} from "../../src/alun_konst.js";

const uji = berantai();
const KUNCI = {PROFIL_KUNCI, PIPA_TOKEN: "token-pipa-uji", MASUK_KUNCI: "kunci-masuk-uji-panjang-lebih-dari-32-karakter", TURNSTILE_SECRET: "ts-rahasia-uji", TURNSTILE_SITEKEY: "ts-situs-uji",
  EMAIL_API_KEY: "kunci-resend-uji", EMAIL_FROM: "Centurisk97 <masuk@contoh.id>"};
const surat = [];
const luar = async req => {
  const u = new URL(req.url);
  if (u.hostname === "challenges.cloudflare.com") return Response.json({success: (await req.formData()).get("response") === "ok"});
  if (u.hostname === "api.resend.com") { surat.push(await req.json()); return Response.json({id: "x" + surat.length}); }
  return new Response("diblok di uji", {status: 599});
};
const U = await siapkan("uji-alun-terpadu", {r2: true, ikat: KUNCI, luar}), {DB, api, mf, n} = U;
const R2 = await mf.getR2Bucket("MEDIA");
const ASAL = "http://bnpb.lokal";
let ipN = 0;
const H = (t = {}) => ({"cf-connecting-ip": `10.7.${Math.floor(++ipN / 250)}.${ipN % 250}`, "x-pb": "1", origin: ASAL, ...t});
const id16 = () => [...crypto.getRandomValues(new Uint8Array(8))].map(b => b.toString(16).padStart(2, "0")).join("");
const SAH = {jenis: "butuh_bantuan", judul: "Butuh air bersih", teks: "Kami butuh air bersih di dusun kami.", bencana: "banjir", prov: "32", kab4: "3201", turnstile: "ok"};
const tulis = (b = {}, h = H()) => api("POST", "/api/alun", {...SAH, ...b}, h);
let akunN = 0;
async function akun(o = {}, {profil = true} = {}) {   // akun instansi sungguhan, masuk lewat /api/instansi/masuk, sesi profil bila pemda
  const username = "atuji" + ++akunN, garam = "c".repeat(32), id = id16(), t = Date.now(), jenis = o.jenis ?? "pemkab";
  const baris = {id, username, jenis, tingkat: "kab", wilayah: "Pemerintah Kabupaten Bogor", kunci_wilayah: "k" + id, cakupan: '["32"]', prov: "32", kab: "Bogor", garam, sandi_sha: sha256(garam + "SandiUji123456"),
    status: "aktif", nama: "Budi", nip: "198001012005011001", jabatan: "Kalak", unit: "BPBD", email: `b${akunN}@contoh.go.id`, wa: "628123456789", surat: 1, kartu: 1, dikirim: 1, diputus: 1, wajib_ganti: 0, dibuat: t, ...o};
  await DB.prepare(`INSERT INTO instansi_akun (${Object.keys(baris).join(", ")}) VALUES (${Object.keys(baris).map(() => "?").join(", ")})`).bind(...Object.values(baris)).run();
  const m = await api("POST", "/api/instansi/masuk", {username, sandi: "SandiUji123456"}, H()); assert.equal(m.s, 200, m.t);
  const k = {cookie: m.h.get("set-cookie").split(";")[0]};
  return {id, h: profil ? await denganProfil(DB, id, k) : k};
}
const g = (a, j) => api("GET", j, undefined, {...a.h, ...H()});
const p = (a, j, b) => api("POST", j, b ?? {}, {...a.h, ...H()});
const kodeTerkirim = async nomor => (await DB.prepare("SELECT pesan FROM wa_antre WHERE tujuan = ? AND jenis = 'otp' ORDER BY dibuat DESC LIMIT 1").bind(nomor).first())?.pesan.match(/\b([0-9]{6})\b/)[1];
async function masukOrang(i) {   // akun umum lewat kode WA sungguhan; kembalian header kuki sesi_masuk
  const nomor = `62800777${String(i).padStart(4, "0")}`, lokal = "0" + nomor.slice(2);
  await DB.prepare("UPDATE mk_kode SET dibuat = dibuat - 120000").run(); await DB.prepare("DELETE FROM laju_bnpb WHERE aksi LIKE 'masuk.%' AND kunci <> 'global'").run();
  assert.equal((await api("POST", "/api/masuk/kode", {wa: lokal, turnstile: "ok"}, H())).s, 200);
  const r = await api("POST", "/api/masuk/periksa", {wa: lokal, kode: await kodeTerkirim(nomor)}, H()); assert.equal(r.s, 200, r.t);
  return {cookie: "sesi_masuk=" + r.h.getSetCookie().find(l => l.startsWith("sesi_masuk=")).split(";")[0].slice(11)};
}
const S = {};

/* ---------------- AT-03 kabupaten baku ---------------- */
uji("U-1 kode kabupaten sah menyimpan nama baku dan baris wilayah; kode provinsi lain, tak dikenal, dan teks tak dikenal 400; tanpa kabupaten tetap 201 tanpa baris wilayah", async () => {
  const a = await tulis(); assert.equal(a.s, 201, a.t);
  assert.deepEqual(await DB.prepare("SELECT kab FROM alun_utas WHERE id = ?").bind(a.j.id).first(), {kab: "Bogor"});
  assert.deepEqual(await DB.prepare("SELECT prov, kab4 FROM alun_wilayah WHERE utas_id = ?").bind(a.j.id).first(), {prov: "32", kab4: "3201"});
  for (const x of [{kab4: "3301"}, {kab4: "9999"}, {kab4: "32"}, {kab4: 3201}, {kab4: undefined, kab: "Atlantis"}, {kab4: undefined, kab: "Kota Bogor Raya"}]) { const r = await tulis(x); assert.equal(r.s, 400, JSON.stringify(x) + r.t); assert.match(r.j.galat, /pilih kabupaten atau kota dari daftar/); }
  const teks = await tulis({kab4: undefined, kab: "Kabupaten Bogor"}); assert.equal(teks.s, 201, teks.t); assert.equal((await DB.prepare("SELECT kab4 FROM alun_wilayah WHERE utas_id = ?").bind(teks.j.id).first()).kab4, "3201");
  const kota = await tulis({kab4: undefined, kab: "Kota Bogor"}); assert.equal((await DB.prepare("SELECT kab4 FROM alun_wilayah WHERE utas_id = ?").bind(kota.j.id).first()).kab4, "3271");
  const tanpa = await tulis({kab4: undefined}); assert.equal(tanpa.s, 201, tanpa.t); assert.equal(await n("alun_wilayah", `utas_id = '${tanpa.j.id}'`), 0);
  assert.equal(namaKab4("32", "3201"), "Bogor"); assert.equal(namaKab4("33", "3201"), null);
});
uji("U-2 kode kabupaten Worker sama dengan hasil pipeline (KN.kab4) untuk semua kabupaten dan kota", () => {
  const py = `import importlib.util, json, sys
s = importlib.util.spec_from_file_location("pasang_u2", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
print(json.dumps({k: m.KN.kab4(v, k[:2]) for k, v in json.load(sys.stdin).items()}))`;
  const hasil = JSON.parse(execFileSync("python3", ["-I", "-c", py, path.join(AKAR, "scripts/siklus/pasang.py")], {cwd: AKAR, input: JSON.stringify(NAMA_KAB4)}).toString());
  const beda = Object.entries(NAMA_KAB4).filter(([k]) => hasil[k] !== k && hasil[k] !== kab4Dari(k.slice(0, 2), NAMA_KAB4[k]) ).map(([k]) => k);
  assert.deepEqual(beda, [], "kab4 pipeline beda dari Worker");
  assert.equal(Object.keys(NAMA_KAB4).filter(k => hasil[k] !== k).length, 0);
});

/* ---------------- AT-04 kotak masuk ---------------- */
uji("U-3 kotak masuk: akun kab hanya kabupatennya; akun prov provinsi cakupannya termasuk utas tanpa kabupaten; wilayah lain, belum aktif, dan tamu ditolak", async () => {
  const bogor = await akun(), garut = await akun({kab: "Garut"}), prov = await akun({jenis: "pemprov", tingkat: "prov", kab: null, wilayah: "Provinsi Jawa Barat"}), jateng = await akun({jenis: "pemprov", tingkat: "prov", prov: "33", cakupan: '["33"]', kab: null, wilayah: "Provinsi Jawa Tengah"});
  const uBogor = (await tulis({judul: "Utas Bogor"})).j.id, uGarut = (await tulis({kab4: "3205", judul: "Utas Garut"})).j.id, uTanpa = (await tulis({kab4: undefined, judul: "Utas tanpa kab"})).j.id;
  const ids = r => r.j.utas.map(x => x.id);
  const k1 = await g(bogor, "/api/instansi/alun"); assert.equal(k1.s, 200, k1.t); assert.ok(ids(k1).includes(uBogor)); assert.ok(!ids(k1).includes(uGarut) && !ids(k1).includes(uTanpa));
  const k2 = await g(garut, "/api/instansi/alun"); assert.ok(ids(k2).includes(uGarut) && !ids(k2).includes(uBogor));
  const k3 = await g(prov, "/api/instansi/alun"); for (const i of [uBogor, uGarut, uTanpa]) assert.ok(ids(k3).includes(i), i);
  assert.ok(!ids(await g(jateng, "/api/instansi/alun")).includes(uBogor), "provinsi lain");
  assert.equal((await g(bogor, "/api/instansi/alun/" + uGarut)).s, 404, "rincian di luar wilayah sama dengan tidak ada");
  assert.equal((await g(bogor, "/api/instansi/alun/" + "0".repeat(16))).s, 404);
  assert.equal((await g(bogor, "/api/instansi/alun/" + uBogor)).s, 200);
  assert.equal((await api("GET", "/api/instansi/alun", undefined, H())).s, 401, "tamu");
  const tanpaProfil = await akun({}, {profil: false}); assert.equal((await g(tanpaProfil, "/api/instansi/alun")).s, 401, "sesi akun tanpa profil");
  const belum = await akun({status: "menunggu"}); assert.equal((await g(belum, "/api/instansi/alun")).s, 403);
  assert.equal((await api("GET", "/api/instansi/alun", undefined, {...ADMIN, ...H()})).s, 401, "token admin bukan akun instansi");
  Object.assign(S, {bogor, garut, prov, jateng, uBogor, uGarut, uTanpa});
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tersembunyi' WHERE id = ?").bind(uGarut).run();
  assert.ok(!ids(await g(garut, "/api/instansi/alun")).includes(uGarut), "utas tersembunyi tidak masuk"); assert.equal((await g(garut, "/api/instansi/alun/" + uGarut)).s, 404);
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tampil' WHERE id = ?").bind(uGarut).run();
});
uji("U-3 penyaringan terjadi di SQL: rencana kueri memakai indeks alun_wilayah_kab", async () => {
  const r = (await DB.prepare("EXPLAIN QUERY PLAN SELECT u.id FROM alun_wilayah k JOIN alun_utas u ON u.id = k.utas_id WHERE k.kab4 IN (SELECT value FROM json_each(?)) AND u.moderasi <> 'tersembunyi'").bind('["3201"]').all()).results.map(x => x.detail).join("\n");
  assert.match(r, /USING (COVERING )?INDEX alun_wilayah_kab/); assert.doesNotMatch(r, /SCAN k\b(?! USING)/);
});
uji("U-4 kotak masuk berhalaman, kebutuhan terbuka paling lama dulu; saringan jenis, status, belum dijawab resmi", async () => {
  const {bogor} = S;
  const lama = (await tulis({judul: "Kebutuhan paling lama"})).j.id; await DB.prepare("UPDATE alun_utas SET dibuat = dibuat - 5 * 86400000 WHERE id = ?").bind(lama).run();
  const tanya = (await tulis({jenis: "tanya", judul: "Pertanyaan baru"})).j.id;
  const k = await g(bogor, "/api/instansi/alun"); assert.equal(k.j.utas[0].id, lama, "terbuka paling lama dulu"); assert.equal(k.j.bisa_ubah_status, true);
  assert.deepEqual((await g(bogor, "/api/instansi/alun?jenis=tanya")).j.utas.map(x => x.id).includes(tanya), true);
  assert.ok((await g(bogor, "/api/instansi/alun?jenis=tanya")).j.utas.every(x => x.jenis === "tanya"));
  assert.equal((await g(bogor, "/api/instansi/alun?jenis=ngawur")).s, 400); assert.equal((await g(bogor, "/api/instansi/alun?status=ngawur")).s, 400); assert.equal((await g(bogor, "/api/instansi/alun?kursor=x")).s, 400);
  for (let i = 0; i < 22; i++) { const m = id16(); await DB.batch([DB.prepare("INSERT INTO alun_utas (id, jenis, judul, teks, bencana, prov, pemilik_sha, bantuan, dibuat) VALUES (?, 'butuh_bantuan', 'Isian massal', 'x', 'banjir', '32', ?, 'ditangani', ?)").bind(m, "0".repeat(64), Date.now() - i),
    DB.prepare("INSERT INTO alun_wilayah (utas_id, prov, kab4) VALUES (?, '32', '3201')").bind(m)]); }
  const hal1 = await g(bogor, "/api/instansi/alun?kursor=0"); assert.equal(hal1.j.utas.length, 20); assert.equal(hal1.j.berikut, "20"); assert.ok((await g(bogor, "/api/instansi/alun?kursor=20")).j.utas.length > 0);
  await DB.batch([DB.prepare("DELETE FROM alun_wilayah WHERE utas_id IN (SELECT id FROM alun_utas WHERE judul = 'Isian massal')"), DB.prepare("DELETE FROM alun_utas WHERE judul = 'Isian massal'")]);
  const ditangani = (await g(bogor, "/api/instansi/alun?status=ditangani")).j.utas; assert.ok(ditangani.every(x => x.bantuan === "ditangani"));
  Object.assign(S, {lama, tanya});
});

/* ---------------- AT-05 balasan lembaga, nama resmi ---------------- */
uji("U-5 balasan atas nama lembaga: petugas 0 dan nama NULL, baris alun_lembaga, tampil publik sebagai lembaga; klien tidak bisa mengirim nama lembaga", async () => {
  const {bogor, uBogor} = S;
  const r = await p(bogor, "/api/instansi/alun/balas/" + uBogor, {teks: "Tim kami menuju lokasi.", lembaga: "Lembaga Palsu", nama: "Palsu", petugas: true}); assert.equal(r.s, 201, r.t);
  assert.deepEqual(await DB.prepare("SELECT petugas, nama FROM alun_balas WHERE id = ?").bind(r.j.id).first(), {petugas: 0, nama: null});
  const l = await DB.prepare("SELECT lembaga, akun_id FROM alun_lembaga WHERE pos_id = ?").bind(r.j.id).first(); assert.equal(l.akun_id, bogor.id); assert.equal(l.lembaga, "BPBD Kabupaten Bogor");
  const pub = await api("GET", "/api/alun/" + uBogor); const b = pub.j.balasan_daftar.find(x => x.id === r.j.id);
  assert.equal(b.lembaga, "BPBD Kabupaten Bogor"); assert.equal(b.nama, null); assert.equal(b.petugas, false); assert.ok(!pub.t.includes(bogor.id), "id akun tidak keluar");
  assert.equal((await g(bogor, "/api/instansi/alun")).j.utas.find(x => x.id === uBogor).dijawab_resmi, true);
  assert.equal((await p(bogor, "/api/instansi/alun/balas/" + uBogor, {})).s, 400);
  assert.equal((await api("POST", "/api/instansi/alun/balas/" + uBogor, {teks: "tanpa x-pb"}, {...bogor.h, "cf-connecting-ip": "10.9.9.9"})).s, 403);
  S.balasLembaga = r.j.id;
});
uji("U-6 balasan lembaga untuk utas di luar wilayah, tersembunyi, atau dari akun tidak aktif ditolak", async () => {
  const {bogor, garut, uBogor, uGarut} = S, awal = await n("alun_balas");
  assert.equal((await p(bogor, "/api/instansi/alun/balas/" + uGarut, {teks: "Bukan wilayah saya"})).s, 404);
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tersembunyi' WHERE id = ?").bind(uBogor).run();
  assert.equal((await p(bogor, "/api/instansi/alun/balas/" + uBogor, {teks: "Utas tersembunyi"})).s, 404);
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tampil' WHERE id = ?").bind(uBogor).run();
  await DB.prepare("UPDATE instansi_akun SET status = 'dicabut' WHERE id = ?").bind(garut.id).run();
  assert.ok([401, 403].includes((await p(garut, "/api/instansi/alun/balas/" + uGarut, {teks: "Akun dicabut"})).s), "akun tidak aktif");
  await DB.prepare("UPDATE instansi_akun SET status = 'aktif' WHERE id = ?").bind(garut.id).run();
  assert.equal(await n("alun_balas"), awal);
});
uji("U-7 lima aduan atas balasan lembaga menjadikannya dilaporkan, tidak tersembunyi", async () => {
  const id = S.balasLembaga;
  for (let i = 0; i < 5; i++) { const r = await api("POST", "/api/alun/lapor/" + id, {alasan: "spam", turnstile: "ok"}, H()); assert.equal(r.s, 200, r.t); }
  assert.equal((await DB.prepare("SELECT moderasi, aduan_n FROM alun_balas WHERE id = ?").bind(id).first()).moderasi, "dilaporkan");
  await api("POST", "/api/alun/admin/" + id, {aksi: "tampilkan"}, ADMIN);
});
uji("U-8 kiriman pribadi orang yang masuk bertanda terverifikasi tanpa label lembaga, termasuk pemilik nomor akun instansi", async () => {
  await DB.prepare("INSERT INTO instansi_akun (id, username, jenis, tingkat, wilayah, kunci_wilayah, cakupan, prov, kab, garam, sandi_sha, status, nama, nip, jabatan, unit, email, wa, surat, kartu, wajib_ganti, dibuat) VALUES (?, 'milikwa', 'pemkab', 'kab', 'Pemerintah Kabupaten Bogor', 'kmilikwa', '[\"32\"]', '32', 'Bogor', ?, ?, 'aktif', 'Budi', '198001012005011001', 'Kalak', 'BPBD', 'wa@contoh.go.id', '62800777' || '0001', 1, 1, 0, ?)")
    .bind(id16(), "d".repeat(32), "0".repeat(64), Date.now()).run();
  const j = await masukOrang(1);
  const a = await tulis({}, H(j)); assert.equal(a.s, 201, a.t);
  assert.equal(await n("alun_penulis", `pos_id = '${a.j.id}'`), 1);
  const pub = (await api("GET", "/api/alun/" + a.j.id)).j; assert.equal(pub.terverifikasi, true); assert.ok(!("label" in pub)); assert.ok(!("lembaga" in pub));
  assert.equal(await n("alun_lembaga", `pos_id = '${a.j.id}'`), 0);
  S.orang = j; S.utasOrang = a.j;
});
uji("U-9 nama tampil dengan sebutan resmi tambahan ditolak; nama biasa diterima", async () => {
  for (const nama of ["Dinsos Kab Bogor", "Damkar Kota", "Satpol Desa", "Kodim 0606", "Polres Bogor", "Petugas Lapangan", "BPBD Bogor"]) assert.equal((await tulis({nama})).s, 400, nama);
  assert.equal((await tulis({nama: "Ibu Sari"})).s, 201);
});

/* ---------------- AT-06 status dan riwayat ---------------- */
uji("U-10 ubah status: hanya pemprov/pemkab/pemkot dalam wilayah; TNI dan Polri ditolak; menutup tanpa alasan baku ditolak; tiap transisi menulis satu baris riwayat", async () => {
  const {bogor, garut, uBogor} = S, polres = await akun({jenis: "polres", wilayah: "Polres Bogor"}, {profil: false});
  const ub = (a, b) => p(a, "/api/instansi/alun/status/" + uBogor, b);
  assert.equal((await ub(polres, {status: "ditangani"})).s, 403, "Polri");
  assert.equal((await ub(garut, {status: "ditangani"})).s, 404, "luar wilayah");
  assert.equal((await ub(bogor, {status: "ngawur"})).s, 400);
  assert.equal((await ub(bogor, {status: "selesai"})).s, 400, "alasan wajib"); assert.equal((await ub(bogor, {status: "selesai", alasan: "karangan"})).s, 400);
  assert.equal((await ub(bogor, {status: "terbuka"})).s, 409, "terbuka ke terbuka bukan transisi");
  assert.equal(await n("alun_riwayat", `utas_id = '${uBogor}'`), 0);
  const a = await ub(bogor, {status: "ditangani", catatan: "tim berangkat"}); assert.equal(a.s, 200, a.t);
  const b = await ub(bogor, {status: "selesai", alasan: "bantuan_tiba"}); assert.equal(b.s, 200, b.t);
  assert.equal((await ub(bogor, {status: "ditangani"})).s, 409, "selesai tidak turun ke ditangani");
  const rw = (await DB.prepare("SELECT dari, ke, pelaku, akun_id, lembaga, alasan, catatan_staf FROM alun_riwayat WHERE utas_id = ? ORDER BY waktu, rowid").bind(uBogor).all()).results;
  assert.deepEqual(rw, [{dari: "terbuka", ke: "ditangani", pelaku: "instansi", akun_id: bogor.id, lembaga: "BPBD Kabupaten Bogor", alasan: null, catatan_staf: "tim berangkat"},
    {dari: "ditangani", ke: "selesai", pelaku: "instansi", akun_id: bogor.id, lembaga: "BPBD Kabupaten Bogor", alasan: "bantuan_tiba", catatan_staf: null}]);
  const info = await ub(polres, {status: "ditangani"}); assert.equal(info.s, 403);
  assert.ok(transisiSah("selesai", "terbuka") && !transisiSah("selesai", "ditangani")); assert.equal(ALASAN_TUTUP.length, 5);
});
uji("U-11 moderator mengubah status dan fitur Teruskan menulis riwayat", async () => {
  const id = (await tulis({judul: "Untuk moderator"})).j.id;
  assert.equal((await api("POST", "/api/alun/admin/" + id, {aksi: "status", status: "selesai"}, ADMIN)).s, 400, "alasan wajib");
  assert.equal((await api("POST", "/api/alun/admin/" + id, {aksi: "status", status: "selesai", alasan: "ganda", catatan: "dobel"}, ADMIN)).s, 200);
  assert.deepEqual(await DB.prepare("SELECT dari, ke, pelaku, alasan, catatan_staf FROM alun_riwayat WHERE utas_id = ?").bind(id).first(), {dari: "terbuka", ke: "selesai", pelaku: "admin", alasan: "ganda", catatan_staf: "dobel"});
  const id2 = (await tulis({judul: "Untuk teruskan"})).j.id;
  const kab = await api("POST", "/api/alun/admin/" + id2, {aksi: "teruskan_logistik", barang: "beras", jumlah: 10, satuan: "kg", posko: "Posko A", kebutuhan_untuk: 5}, ADMIN); assert.equal(kab.s, 201, kab.t);
  assert.deepEqual(await DB.prepare("SELECT dari, ke, pelaku FROM alun_riwayat WHERE utas_id = ?").bind(id2).first(), {dari: "terbuka", ke: "ditangani", pelaku: "teruskan"});
  S.utasTutup = id;
});
uji("U-12 riwayat publik hanya dari, ke, pelaku, lembaga, alasan, waktu; akun_id dan catatan staf tidak keluar; staf melihat catatan", async () => {
  const {uBogor, bogor} = S;
  const pub = await api("GET", "/api/alun/" + uBogor); assert.equal(pub.j.riwayat.length, 2);
  assert.deepEqual(Object.keys(pub.j.riwayat[0]).sort(), ["alasan", "dari", "ke", "lembaga", "pelaku", "waktu"]);
  assert.ok(!pub.t.includes("tim berangkat") && !pub.t.includes(bogor.id));
  assert.equal((await api("GET", "/api/alun/" + uBogor, undefined, ADMIN)).j.riwayat[0].catatan_staf, "tim berangkat");
  assert.equal((await g(bogor, "/api/instansi/alun/" + uBogor)).j.riwayat[0].catatan_staf, "tim berangkat");
});
uji("U-13 pelapor (kode pemilik atau sesi masuk penulis) membuka lagi dalam 14 hari; orang lain dan sesudah 14 hari ditolak", async () => {
  const a = await tulis({judul: "Dibuka lagi"}, H()), id = a.j.id, kode = a.j.kode;
  await api("POST", "/api/alun/admin/" + id, {aksi: "status", status: "selesai", alasan: "bantuan_tiba"}, ADMIN);
  assert.equal((await api("POST", "/api/alun/buka/" + id, {}, H({"x-kode": "0".repeat(26)}))).s, 403, "kode salah");
  assert.equal((await api("POST", "/api/alun/buka/" + id, {}, H())).s, 403, "tanpa kode");
  const lain = await api("POST", "/api/alun/buka/" + id, {}, H(await masukOrang(2))); assert.equal(lain.s, 403, "orang lain yang masuk");
  const ok = await api("POST", "/api/alun/buka/" + id, {}, H({"x-kode": kode})); assert.equal(ok.s, 200, ok.t);
  assert.deepEqual(await DB.prepare("SELECT dari, ke, pelaku, alasan FROM alun_riwayat WHERE utas_id = ? AND pelaku = 'pelapor'").bind(id).first(), {dari: "selesai", ke: "terbuka", pelaku: "pelapor", alasan: "belum_selesai"});
  assert.equal((await api("POST", "/api/alun/buka/" + id, {}, H({"x-kode": kode}))).s, 409, "sudah terbuka");
  await api("POST", "/api/alun/admin/" + id, {aksi: "status", status: "selesai", alasan: "lainnya"}, ADMIN);
  await DB.prepare("UPDATE alun_riwayat SET waktu = waktu - 15 * 86400000 WHERE utas_id = ? AND ke = 'selesai'").bind(id).run();
  assert.equal((await api("POST", "/api/alun/buka/" + id, {}, H({"x-kode": kode}))).s, 409, "lewat 14 hari");
  const sesi = await tulis({judul: "Utas sesi masuk"}, H(S.orang)); await api("POST", "/api/alun/admin/" + sesi.j.id, {aksi: "status", status: "selesai", alasan: "tidak_ditemukan"}, ADMIN);
  assert.equal((await api("POST", "/api/alun/buka/" + sesi.j.id, {}, H(S.orang))).s, 200, "sesi masuk penulis");
});
uji("U-14 hapus utas ber-riwayat oleh moderator berhasil dan membuang riwayat, tanda, wilayah, lembaga, penulis, dan tautan kejadian", async () => {
  const {bogor, uBogor} = S;
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + uBogor, {alasan: "ganda"})).s, 200);
  await DB.prepare("INSERT INTO sk_kejadian_sumber (id, sumber, kode, kejadian_id, status, jenis, mulai, diambil, dibuat, diubah, dummy) VALUES (?, 'alun', ?, NULL, 'ambigu', 'banjir', '2026-03-02', 1, 1, 1, 0)").bind(id16(), uBogor).run();
  for (const t of ["alun_riwayat", "alun_tanda", "alun_wilayah"]) assert.ok(await n(t, t === "alun_wilayah" ? `utas_id = '${uBogor}'` : `utas_id = '${uBogor}'`) > 0, t);
  assert.ok(await n("alun_lembaga", `pos_id = '${S.balasLembaga}'`) > 0);
  const r = await api("POST", "/api/alun/admin/" + uBogor, {aksi: "hapus"}, ADMIN); assert.equal(r.s, 200, r.t);
  for (const [t, w] of [["alun_riwayat", "utas_id"], ["alun_tanda", "utas_id"], ["alun_wilayah", "utas_id"], ["alun_lembaga", "pos_id"], ["alun_balas", "utas_id"], ["alun_utas", "id"]]) assert.equal(await n(t, `${w} = '${t === "alun_lembaga" ? S.balasLembaga : uBogor}'`), 0, t);
  assert.equal(await n("sk_kejadian_sumber", `sumber = 'alun' AND kode = '${uBogor}'`), 0);
  S.uBogor = (await tulis({judul: "Utas Bogor pengganti"})).j.id;
});

/* ---------------- AT-07 tanda tidak valid ---------------- */
uji("U-15 tandai tidak valid: hanya akun dalam wilayah; keluar dari ingest dan rekap, tautan dicabut, masuk antrean moderator, tetap tampil; batas 30 per akun per hari; moderator mencabut", async () => {
  const {bogor, garut, uBogor} = S;
  assert.equal((await p(garut, "/api/instansi/alun/tanda/" + uBogor, {alasan: "ganda"})).s, 404, "luar wilayah");
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + uBogor, {alasan: "karangan"})).s, 400);
  const ing = async () => { const r = await api("GET", "/api/siklus/ingest/modul?sumber=alun&dari=2026-05-01&sampai=2026-06-30", undefined, {authorization: "Bearer token-pipa-uji"}); assert.equal(r.s, 200, r.t); return r; };
  await DB.prepare("UPDATE alun_utas SET dibuat = ? WHERE id = ?").bind(Date.parse("2026-05-10T03:00:00Z"), uBogor).run();
  await DB.prepare("INSERT INTO sk_kejadian_sumber (id, sumber, kode, kejadian_id, status, jenis, mulai, diambil, dibuat, diubah, dummy) VALUES (?, 'alun', ?, NULL, 'ambigu', 'banjir', '2026-05-10', 1, 1, 1, 0)").bind(id16(), uBogor).run();
  assert.ok((await ing()).j.baris.some(x => x.kode === uBogor), "sebelum ditandai ikut ingest");
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + uBogor, {alasan: "bukan_kebutuhan"})).s, 200);
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + uBogor, {alasan: "ganda"})).s, 409, "sudah ditandai");
  assert.ok(!(await ing()).j.baris.some(x => x.kode === uBogor), "sesudah ditandai tidak ikut ingest");
  assert.equal(await n("sk_kejadian_sumber", `sumber = 'alun' AND kode = '${uBogor}'`), 0, "tautan dicabut");
  assert.equal((await api("GET", "/api/alun/" + uBogor)).s, 200, "tetap tampil");
  assert.equal((await g(bogor, "/api/instansi/alun")).j.utas.find(x => x.id === uBogor).tidak_valid, true);
  const adm = await api("GET", "/api/alun/admin", undefined, ADMIN); assert.equal(adm.s, 200, adm.t); assert.ok(adm.j.tanda_antrean.some(x => x.id === uBogor && x.alasan === "bukan_kebutuhan"));
  assert.ok(!JSON.stringify(adm.j.tanda_antrean).includes(bogor.id), "id akun tidak keluar");
  assert.equal((await api("POST", "/api/alun/admin/" + uBogor, {aksi: "cabut_tanda"}, ADMIN)).s, 200); assert.equal(await n("alun_tanda", `utas_id = '${uBogor}'`), 0);
  assert.equal((await api("POST", "/api/alun/admin/" + uBogor, {aksi: "cabut_tanda"}, ADMIN)).s, 404);
  const pengum = (await api("POST", "/api/alun", {...SAH, jenis: "pengumuman", judul: "Pengumuman resmi"}, {...ADMIN, ...H()})).j.id;
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + pengum, {alasan: "ganda"})).s, 400, "pengumuman resmi tidak bisa ditandai");
  for (let i = 0; i < 30; i++) await DB.prepare("INSERT INTO alun_tanda (utas_id, tanda, alasan, akun_id, waktu) VALUES (?, 'tidak_valid', 'ganda', ?, ?)").bind(id16(), bogor.id, Date.now()).run();
  assert.equal((await p(bogor, "/api/instansi/alun/tanda/" + uBogor, {alasan: "ganda"})).s, 429, "batas 30 per hari");
  await DB.prepare("DELETE FROM alun_tanda").run();
});

/* ---------------- AT-08 pemberitahuan ---------------- */
uji("U-16 pemberitahuan hanya utas butuh_bantuan dari orang yang masuk dan berkabupaten; tamu, tanpa kabupaten, tanya tidak memicu; isi tanpa judul dan nama", async () => {
  await DB.prepare("DELETE FROM laju_bnpb WHERE aksi LIKE 'alun.%'").run(); surat.length = 0;
  const j = await masukOrang(3);
  const judul = "RAHASIA judul utas";
  const tamu = await tulis({judul}); assert.equal(tamu.s, 201); await new Promise(r => setTimeout(r, 150));
  assert.equal(surat.length, 0, "tamu tidak memicu");
  assert.equal((await tulis({judul, kab4: undefined}, H(j))).s, 201); assert.equal((await tulis({judul, jenis: "tanya"}, H(j))).s, 201); await new Promise(r => setTimeout(r, 150));
  assert.equal(surat.length, 0, "tanpa kabupaten dan tanya tidak memicu");
  assert.equal((await tulis({judul, nama: "Nama Pengirim"}, H(j))).s, 201); await new Promise(r => setTimeout(r, 400));
  assert.ok(surat.length >= 1, "kebutuhan dari orang yang masuk memicu email ke akun wilayah");
  const isi = JSON.stringify(surat); assert.ok(!isi.includes("RAHASIA") && !isi.includes("Nama Pengirim") && !isi.includes("Kami butuh air"), "tanpa judul, isi, nama");
  assert.match(isi, /Kebutuhan baru di alun-alun, Bogor/);
  assert.ok(await n("kabar_terkirim", "kunci LIKE 'alun:%'") >= 1);
  const mod = await api("POST", "/api/alun", {...SAH, jenis: "butuh_bantuan"}, {...MOD2, ...H()}); assert.equal(mod.s, 201);
});
uji("U-17 batas 3 per kabupaten per jam dan 20 per akun per jam; tanpa TURNSTILE_SECRET tidak ada pemberitahuan; kegagalan kirim tidak menggagalkan penulisan", async () => {
  await DB.prepare("DELETE FROM laju_bnpb WHERE aksi LIKE 'alun.%'").run(); surat.length = 0;
  const {kabarAlun} = await import("../../src/kabar.js");
  const env = {DB, EMAIL_API_KEY: "kunci", EMAIL_FROM: "x@contoh.id", TURNSTILE_SECRET: "x"};
  const acc = await akun({kab: "Sukabumi", email: "sukabumi@contoh.go.id"});
  for (let i = 0; i < 5; i++) await kabarAlun(env, id16(), "32", "3202", Date.now());
  assert.equal(await n("laju_bnpb", "kunci = 'alun.kab:3202'"), 3, "paling banyak 3 per kabupaten per jam");
  assert.equal(await n("laju_bnpb", `kunci = 'alun.akun:${acc.id}'`), 3);
  await DB.prepare("DELETE FROM laju_bnpb WHERE aksi = 'alun.kabar'").run();
  for (let i = 0; i < 25; i++) await DB.prepare("INSERT INTO laju_bnpb (kunci, aksi, waktu) VALUES (?, 'alun.kabar', ?)").bind("alun.akun:" + acc.id, Date.now()).run();
  const sebelum = await n("kabar_terkirim", "1"); await kabarAlun(env, id16(), "32", "3202", Date.now()); assert.equal(await n("kabar_terkirim", "1"), sebelum, "batas 20 per akun per jam");
  const j = await masukOrang(4), tanpaSecret = await mf.dispatchFetch(ASAL + "/api/alun", {method: "POST", headers: {"content-type": "application/json", ...H(j)}, body: JSON.stringify({...SAH})});
  assert.ok([201, 403].includes(tanpaSecret.status));
  const gagalKirim = await tulis({judul: "Kirim gagal"}, H(await masukOrang(5))); assert.equal(gagalKirim.s, 201);
  assert.equal(await n("alun_utas", `id = '${gagalKirim.j.id}'`), 1);
});

/* ---------------- AT-09a ingest dan penjaga ---------------- */
uji("U-18 ingest modul sumber alun hanya utas yang memenuhi ALGORITMA 2; tanpa token ditolak", async () => {
  const bearer = {authorization: "Bearer token-pipa-uji"}, rentang = "dari=2026-05-01&sampai=2026-06-30";
  const ing = () => api("GET", `/api/siklus/ingest/modul?sumber=alun&${rentang}`, undefined, bearer);
  const t = (b = {}) => tulis(b).then(r => r.j.id);
  const sah = await t({judul: "Ingest sah", bencana: "banjir"}), info = await t({jenis: "info_lapangan", judul: "Info lapangan", bencana: "banjir"}), tanya = await t({jenis: "tanya"}), umum = await t({bencana: "umum"}),
    tanpaKab = await t({kab4: undefined}), lapor = await t({}), sembunyi = await t({}), tanda = await t({}), pengum = (await api("POST", "/api/alun", {...SAH, jenis: "pengumuman", judul: "Pengumuman"}, {...ADMIN, ...H()})).j.id;
  await DB.prepare("UPDATE alun_utas SET dibuat = ? WHERE id IN (SELECT id FROM alun_utas WHERE dibuat > ?)").bind(Date.parse("2026-06-01T03:00:00Z"), Date.now() - 600000).run();
  await DB.prepare("UPDATE alun_utas SET moderasi = 'dilaporkan' WHERE id = ?").bind(lapor).run(); await DB.prepare("UPDATE alun_utas SET moderasi = 'tersembunyi' WHERE id = ?").bind(sembunyi).run();
  await DB.prepare("INSERT INTO alun_tanda (utas_id, tanda, alasan, akun_id, waktu) VALUES (?, 'tidak_valid', 'ganda', ?, 1)").bind(tanda, id16()).run();
  const r = await ing(); assert.equal(r.s, 200, r.t); const kode = r.j.baris.map(x => x.kode);
  assert.ok(kode.includes(sah) && kode.includes(info), "butuh_bantuan dan info_lapangan banjir ikut");
  for (const x of [tanya, umum, tanpaKab, lapor, sembunyi, tanda, pengum]) assert.ok(!kode.includes(x), x);
  const b = r.j.baris.find(x => x.kode === sah); assert.deepEqual(Object.keys(b).sort(), ["jenis", "kab", "kode", "mulai", "prov", "sumber"]); assert.equal(b.kab, "Bogor"); assert.equal(b.prov, "32");
  assert.equal(r.j.baris.find(x => x.kode === info).jenis, "banjir");
  assert.equal((await api("GET", `/api/siklus/ingest/modul?sumber=alun&${rentang}`)).s, 401); assert.equal((await api("GET", `/api/siklus/ingest/modul?sumber=alun&${rentang}`, undefined, {authorization: "Bearer salah"})).s, 401);
});
uji("U-19 ingest kejadian dengan aksi baru untuk sumber alun ditolak; jumlah sk_kejadian tidak berubah; tambah tanpa kab4 diterima", async () => {
  const bearer = {authorization: "Bearer token-pipa-uji"}, awal = await n("sk_kejadian"), kodeBaru = id16();
  const baru = await api("POST", "/api/siklus/ingest/kejadian", {keputusan: [{aksi: "baru", sumber: "alun", kode: kodeBaru, jenis: "banjir", kab4: "3201", nama: "Banjir palsu dari alun", mulai: "2026-06-01", diambil: Date.now()}]}, bearer);
  assert.equal(baru.s, 400, baru.t); assert.match(baru.t, /alun/); assert.equal(await n("sk_kejadian"), awal); assert.equal(await n("sk_kejadian_sumber", `kode = '${kodeBaru}'`), 0);
  const bawaKab = await api("POST", "/api/siklus/ingest/kejadian", {keputusan: [{aksi: "ambigu", sumber: "alun", kode: kodeBaru, jenis: "banjir", kab4: "3201", kandidat: ["KJ-2026-AAAAAAAA"], mulai: "2026-06-01", diambil: Date.now()}]}, bearer);
  assert.equal(bawaKab.s, 400, "kab4 ikut = ditolak");
  const ambigu = await api("POST", "/api/siklus/ingest/kejadian", {keputusan: [{aksi: "ambigu", sumber: "alun", kode: kodeBaru, jenis: "banjir", kandidat: ["KJ-2026-AAAAAAAA", "KJ-2026-BBBBBBBB"], mulai: "2026-06-01", diambil: Date.now()}]}, bearer);
  assert.equal(ambigu.s, 200, ambigu.t); assert.equal(await n("sk_kejadian"), awal);
  const antrean = await api("GET", "/api/siklus/antrean", undefined, ADMIN); assert.ok(!JSON.stringify(antrean.j).includes(kodeBaru), "alun ambigu tidak masuk antrean tinjau staf");
});
uji("U-20 sembunyikan atau hapus utas mencabut baris sk_kejadian_sumber saat itu juga", async () => {
  const tambah = async id => DB.prepare("INSERT INTO sk_kejadian_sumber (id, sumber, kode, kejadian_id, status, jenis, mulai, diambil, dibuat, diubah, dummy) VALUES (?, 'alun', ?, NULL, 'ambigu', 'banjir', '2026-06-01', 1, 1, 1, 0)").bind(id16(), id).run();
  const a = (await tulis()).j.id, b = (await tulis()).j.id; await tambah(a); await tambah(b);
  assert.equal((await api("POST", "/api/alun/admin/" + a, {aksi: "sembunyikan"}, ADMIN)).s, 200); assert.equal(await n("sk_kejadian_sumber", `kode = '${a}'`), 0);
  assert.equal((await api("POST", "/api/alun/admin/" + b, {aksi: "hapus"}, ADMIN)).s, 200); assert.equal(await n("sk_kejadian_sumber", `kode = '${b}'`), 0);
});

/* ---------------- AT-10 tanda kejadian ---------------- */
uji("U-21 jawaban baca publik memuat kejadian hanya untuk kejadian yang lolos syarat ringkasan publik; jawaban sama untuk staf dan tamu", async () => {
  const id = (await tulis({judul: "Terpasang"})).j.id;
  const kj = (publik, fase) => { const k = "KJ-2026-" + id16().slice(0, 8).toUpperCase().replace(/[ILOU]/g, "Z"); return DB.prepare("INSERT INTO sk_kejadian (id, jenis, nama, prov, kab4, mulai, fase, fase_diubah, asal, publik, ringkasan_publik, yakin, dibuat, diubah, oleh, dummy) VALUES (?, 'banjir', 'Banjir uji', '32', '3201', '2026-06-01', ?, 1, 'manual', ?, 'ringkas', 'terverifikasi', 1, 1, 'uji', 0)").bind(k, fase, publik).run().then(() => k); };
  const privat = await kj(0, "tanggap"), publik = await kj(1, "tanggap");
  const pasang = k => DB.prepare("UPDATE sk_kejadian_sumber SET kejadian_id = ?, status = 'terpasang' WHERE sumber = 'alun' AND kode = ?").bind(k, id).run();
  await DB.prepare("INSERT INTO sk_kejadian_sumber (id, sumber, kode, kejadian_id, status, jenis, kab4, mulai, diambil, dibuat, diubah, dummy) VALUES (?, 'alun', ?, ?, 'terpasang', 'banjir', NULL, '2026-06-01', 1, 1, 1, 0)").bind(id16(), id, privat).run();
  assert.equal((await api("GET", "/api/alun/" + id)).j.kejadian, null, "kejadian belum publik tidak terungkap");
  const tamu = await api("GET", "/api/alun/" + id), sama = await api("GET", "/api/alun?jenis=butuh_bantuan");
  await pasang(publik); await new Promise(r => setTimeout(r, 11000));
  const t2 = await api("GET", "/api/alun/" + id); assert.equal(t2.j.kejadian, publik);
  const staf = await api("GET", "/api/alun/" + id, undefined, MOD2); assert.equal(staf.j.kejadian, publik);
  assert.ok(sama.j.utas.every(x => "kejadian" in x));
  assert.equal(tamu.j.kejadian, null);
  S.kejPublik = publik; S.utasKej = id;
});
uji("U-22 tabel tautan kejadian belum ada: forum jalan tanpa tanda", async () => {
  const {alunKejadianPublik} = await import("../../src/hak.js");
  const palsu = {DB: {prepare: () => ({bind: () => ({all: async () => { throw new Error("no such table: sk_kejadian_sumber"); }})})}};
  assert.deepEqual([...await alunKejadianPublik(palsu, ["a"])], []);
});

/* ---------------- AT-09b/c rekap ---------------- */
uji("U-23 ingest rekap: hanya kolom hitungan, tanpa judul, isi, nama, nomor, mk_id; tersembunyi dan ditandai tidak ikut; balasan resmi pertama dan jenisnya benar", async () => {
  const bearer = {authorization: "Bearer token-pipa-uji"};
  const id = (await tulis({judul: "Rekap sasaran"}, H(S.orang))).j.id, tanya = (await tulis({jenis: "tanya", judul: "Rekap tanya"})).j.id, sembunyi = (await tulis({})).j.id;
  await DB.prepare("UPDATE alun_utas SET dibuat = ? WHERE id IN (?, ?, ?)").bind(Date.parse("2026-07-01T03:00:00Z"), id, tanya, sembunyi).run();
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tersembunyi' WHERE id = ?").bind(sembunyi).run();
  await p(S.bogor, "/api/instansi/alun/balas/" + id, {teks: "balasan lembaga"}); await api("POST", "/api/alun/balas/" + id, {teks: "petugas pusat", petugas: true}, {...ADMIN, ...H()});
  const r = await api("GET", "/api/siklus/ingest/alun_rekap?dari=2026-06-15&sampai=2026-09-30", undefined, bearer); assert.equal(r.s, 200, r.t);
  const b = r.j.baris.find(x => x.id === id); assert.ok(b); assert.ok(!r.j.baris.some(x => x.id === sembunyi)); assert.ok(r.j.baris.some(x => x.id === tanya));
  assert.deepEqual(Object.keys(b).sort(), ["balas_lembaga", "balas_petugas", "bantuan", "bencana", "dibuat", "dibuka_lagi", "dibuka_lagi_waktu", "id", "jenis", "kab4", "prov", "tautan", "terverifikasi"]);
  assert.equal(b.terverifikasi, true); assert.ok(b.balas_lembaga > 0 && b.balas_petugas > 0); assert.equal(b.kab4, "3201");
  for (const x of ["Rekap sasaran", "balasan lembaga", "petugas pusat", "mk_id", "judul", "teks"]) assert.ok(!r.t.includes(x), x);
  assert.equal((await api("GET", "/api/siklus/ingest/alun_rekap?dari=2026-06-15&sampai=2026-09-30")).s, 401);
});
uji("U-24 rute rekap membaca R2 tanpa D1; tamu, akun umum, akun instansi, dan pemirsa ditolak; staf berwilayah hanya rincian wilayahnya; berkas belum ada menjawab belum tersedia", async () => {
  assert.deepEqual((await api("GET", "/api/alun/rekap", undefined, ADMIN)).j, {tersedia: false});
  const ringkas = {dihitung: new Date().toISOString(), rentang: {dari: "2026-09-01", sampai: "2026-11-30"}, sumber: "alun", nasional: {kebutuhan_terbuka: 4}, prov: {"32": {kebutuhan_terbuka: 3}, "33": {kebutuhan_terbuka: 1}}};
  const rinci = {...ringkas, kab: {"3201": {kebutuhan_terbuka: 3}, "3301": {kebutuhan_terbuka: 1}}};
  await R2.put("siklus/saji/alun/rekap_ringkas.json", JSON.stringify(ringkas)); await R2.put("siklus/saji/alun/rekap_rinci.json", JSON.stringify(rinci));
  const a = await api("GET", "/api/alun/rekap", undefined, ADMIN); assert.equal(a.j.tersedia, true); assert.equal(a.j.lama, false); assert.equal(a.j.nasional.kebutuhan_terbuka, 4);
  assert.equal((await api("GET", "/api/alun/rekap?tingkat=rinci", undefined, ADMIN)).j.kab["3301"].kebutuhan_terbuka, 1);
  assert.equal((await api("GET", "/api/alun/rekap")).s, 401, "tamu"); assert.equal((await api("GET", "/api/alun/rekap", undefined, S.orang)).s, 401, "akun umum");
  assert.equal((await api("GET", "/api/alun/rekap", undefined, S.bogor.h)).s, 401, "akun instansi");
  const baru = async (peran, wilayah, i) => {
    const r = await api("POST", "/api/staf/admin/buat", {nama: "Staf " + i, nip: `1991${String(i).padStart(2, "0")}0012005`.padEnd(18, "5"), unit: "Pusdalops BNPB", email: `st${i}@bnpb.go.id`, wa: "0812345678" + i, peran, wilayah}, ADMIN); assert.equal(r.s, 201, r.t);
    await DB.prepare("UPDATE staf SET wajib_ganti = 0 WHERE id = ?").bind(r.j.staf.id).run();
    const m = await api("POST", "/api/staf/masuk", {username: r.j.username, sandi: r.j.sandi}, H()); assert.equal(m.s, 200, m.t);
    return {cookie: m.h.getSetCookie().find(l => l.startsWith("sesi_staf=")).split(";")[0]};
  };
  const wil = await baru(["pusdalops"], ["32"], 11), nas = await baru(["koordalops"], [], 12), lain = await baru(["verifikator"], [], 13);
  const kw = await api("GET", "/api/alun/rekap?tingkat=rinci", undefined, wil); assert.equal(kw.s, 200, kw.t); assert.deepEqual(Object.keys(kw.j.kab), ["3201"]);
  assert.deepEqual(Object.keys((await api("GET", "/api/alun/rekap?tingkat=rinci", undefined, nas)).j.kab).sort(), ["3201", "3301"]);
  assert.ok([401, 403].includes((await api("GET", "/api/alun/rekap", undefined, lain)).s), "peran lain ditolak");
  await R2.put("siklus/saji/alun/rekap_ringkas.json", JSON.stringify({...ringkas, dihitung: new Date(Date.now() - (REKAP_LAMA_JAM + 1) * 36e5).toISOString()}));
  assert.equal((await api("GET", "/api/alun/rekap", undefined, ADMIN)).j.lama, true, "lebih dari 36 jam ditandai lama");
});
uji("U-25 statistik admin dibaca dari rekap, tanpa pindai tabel", async () => {
  const a = await api("GET", "/api/alun/admin", undefined, ADMIN); assert.equal(a.s, 200); assert.ok(a.j.stat.rekap, "stat dari rekap"); assert.equal(a.j.stat.rekap.nasional.kebutuhan_terbuka, 4);
  assert.ok(!("per_jenis" in a.j.stat));
  await R2.delete("siklus/saji/alun/rekap_ringkas.json"); assert.equal((await api("GET", "/api/alun/admin", undefined, ADMIN)).j.stat.rekap, null);
});

/* ---------------- AT-11 kabar warga per kejadian ---------------- */
uji("U-26 kabar warga satu kejadian: hanya utas terpasang yang masih tampil, hanya yang berhak di Siklus", async () => {
  const {kejPublik, utasKej} = S;
  const lihat = await api("GET", `/api/siklus/kejadian/${kejPublik}/alun`, undefined, ADMIN); assert.equal(lihat.s, 200, lihat.t); assert.deepEqual(lihat.j.utas.map(x => x.id), [utasKej]);
  assert.deepEqual(Object.keys(lihat.j.utas[0]).sort(), ["bantuan", "bencana", "dibuat", "id", "jenis", "judul", "kab"]);
  assert.equal((await api("GET", `/api/siklus/kejadian/${kejPublik}/alun`)).s, 401, "tamu");
  assert.equal((await api("GET", `/api/instansi/siklus/kejadian/${kejPublik}/alun`, undefined, {...S.jateng.h, ...H()})).s, 404, "BP luar wilayah");
  assert.equal((await api("GET", `/api/instansi/siklus/kejadian/${kejPublik}/alun`, undefined, {...S.prov.h, ...H()})).s, 200, "BP dalam wilayah");
  await DB.prepare("UPDATE alun_utas SET moderasi = 'tersembunyi' WHERE id = ?").bind(utasKej).run();
  assert.deepEqual((await api("GET", `/api/siklus/kejadian/${kejPublik}/alun`, undefined, ADMIN)).j.utas, [], "tersembunyi tidak ikut");
  assert.equal((await api("GET", `/api/siklus/kejadian/KJ-2026-ZZZZZZZZ/alun`, undefined, ADMIN)).s, 404);
});
