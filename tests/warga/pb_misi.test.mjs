/* Misi Udara MU-11 dan MU-14 (src/pb_misi.js, src/hak.js pbMisi*, migrasi 0193) di workerd (Miniflare) dengan D1 dan R2 sungguhan.
   Dibuktikan: hak tulis (tamu, akun gerbang, staf berwilayah 403), validasi masukan (tautan bukan koordinat, nomor HP, bencana/misi asing), versi per rencana,
   callback HMAC mengikat isi, keluaran mesin disimpan apa adanya di R2 sekali, kunci nama orang ditolak, jenis kunjungan tertutup untuk selain pusdalops,
   zona pratinjau, hasil misi (MU-14), migrasi idempoten.
   Jalankan: node --test tests/warga/pb_misi.test.mjs */
import assert from "node:assert/strict";
import {createHmac, createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import path from "node:path";
import {DatabaseSync} from "node:sqlite";
import {siapkan, berantai, MOD2, GERBANG, ADMIN, sha256} from "./_bnpb.mjs";
import {AKAR, migrasi, pecah} from "./_bantu.mjs";
import "../../src/worker.js";

const uji = berantai(), KUNCI = "kunci-misi-uji";
const {DB, mf, api, n} = await siapkan("uji-pb-misi", {r2: true, ikat: {RENLAP_KUNCI: KUNCI}});
const R2 = await mf.getR2Bucket("MEDIA");
const hari = () => new Date(Date.now() + 7 * 36e5).toISOString().slice(0, 10);
const stafH = async (id, peran, wilayah) => {
  const tok = sha256(id).slice(0, 64);
  await DB.prepare(`INSERT INTO staf (id, username, nama, nip, unit, email, wa, peran, wilayah, garam, sandi_sha, wajib_ganti, dibuat, dibuat_oleh, dummy)
    VALUES (?, ?, 'Staf', ?, 'Pusdalops', ?, ?, ?, ?, ?, ?, 0, 1, 'tes', 0)`).bind(id, "u" + id, id.slice(-6), id + "@b.id", "6281200" + id.slice(-6).replace(/\D/g, "0"), JSON.stringify(peran), JSON.stringify(wilayah), "a".repeat(32), "0".repeat(64)).run();
  await DB.prepare("INSERT INTO staf_sesi (token_sha, staf_id, dibuat, kedaluwarsa) VALUES (?, ?, 1, ?)").bind(sha256(tok), id, Date.now() + 3600e3).run();
  return {cookie: "sesi_staf=" + tok, "x-pb": "1"};
};
const NAS = await stafH("staf0000misi0001", ["pusdalops"], []);
const WIL = await stafH("staf0000misi0002", ["pusdalops"], ["32"]);
const KOORD = await stafH("staf0000misi0003", ["koordalops"], []);
const buat = await api("POST", "/api/pemirsa/admin/buat", {nama: "Dir Dalops", tab: ["pusdalops"]}, ADMIN);
const m = await mf.dispatchFetch("https://centurisk97.id/admin/masuk", {method: "POST", redirect: "manual", headers: {"content-type": "application/x-www-form-urlencoded", origin: "https://centurisk97.id"}, body: new URLSearchParams({email: buat.j.username, sandi: buat.j.sandi}).toString()});
const PEMIRSA = {cookie: m.headers.getSetCookie().find(c => c.startsWith("sesi_pemirsa=")).split(";")[0]};

const M = (o = {}) => ({bencana: "banjir", misi: "dropping", tanggal: hari(), base: {kode: "WIMK", nama: "Lanud Soewondo", lat: 3.5589, lon: 98.6719},
  titik: [{nama: "Lapangan Bola Uji", lat: 2.7949, lon: 97.8966, di_titik_mnt: 30}, {nama: "Pandan", menyusul: true}], ...o});
const minta = (b, h = MOD2) => api("POST", "/api/pb/misi", b, h);
const ringkas = (isi = {}) => Object.keys(isi).sort().map(f => `${f}:${typeof isi[f] === "string" ? createHash("sha256").update(isi[f]).digest("hex") : "-"}`).join(",");
const tanda = (id, waktu, status, isi, kunci = KUNCI) => createHmac("sha256", kunci).update(`${id}|${waktu}|${status}|${ringkas(isi)}`).digest("hex");
const mesin = (b, {kunci = KUNCI, waktu = Math.floor(Date.now() / 1000), isi = b.berkas} = {}) =>
  api("POST", "/api/pb/misi/selesai", b, {"x-renlap-waktu": String(waktu), "x-renlap-kunci": tanda(b.id, waktu, b.status, isi, kunci)});
const KELUARAN = (o = {}) => JSON.stringify({dibuat: "2026-11-15T17:40:00+07:00", versi: 1, bencana: "banjir", misi: "dropping", status: "dibelokkan", tipe: "AW139",
  base: {kode: "WIMK"}, titik: [{urut: 1, nama: "Lapangan Bola Uji"}], leg: [{no: 1}], total: {km: 491, nm: 265, terbang_mnt: 147, di_titik_mnt: 30},
  zona: [{id: "ga-uji", tingkat: "larangan", hasil: "dibelokkan", jarak_km: 41, sumber: "uji", waktu_data: "2026-11-15"}], tidak_diperiksa: [], sementara: ["Q3"], ...o});
let a, b;

uji("minta: tamu, akun gerbang, staf berwilayah, koordalops dan pemirsa 403; moderator dan staf nasional 201", async () => {
  for (const h of [{}, GERBANG, WIL, KOORD, PEMIRSA]) assert.equal((await minta(M(), h)).s, 403, JSON.stringify(h).slice(0, 40));
  assert.equal(await n("pb_misi"), 0);
  const r = await minta(M()); assert.equal(r.s, 201, r.t); a = r.j;
  assert.equal(a.versi, 1); assert.equal(a.status, "diminta");
  assert.equal((await minta(M({bencana: "gunungapi"}), NAS)).s, 201);
  const baris = await DB.prepare("SELECT * FROM pb_misi WHERE id = ?").bind(a.id).first();
  assert.ok(baris.oleh.startsWith("admin:")); assert.equal(baris.jml_titik, 2);
  assert.ok(!Object.keys(baris).some(k => /^(lat|lon|nama|koordinat|titik)$/.test(k)), "D1 tanpa koordinat dan nama");
  assert.ok(await R2.head(`operasi/misi/${hari()}/${a.id}/permintaan`), "permintaan di R2");
});

uji("minta: validasi masukan (tautan bukan koordinat, nomor HP, bencana dan misi asing, tanggal, zona manual)", async () => {
  const buruk = [M({bencana: "tsunami"}), M({misi: "wisata"}), M({tanggal: "2020-01-01"}), M({tanggal: "besok"}), M({base: {nama: "X", lat: "3.5", lon: "98"}}),
    M({titik: []}), M({titik: [{nama: "T", lat: "https://maps.app.goo.gl/abc", lon: 98}]}), M({titik: [{nama: "Hubungi 081234567890", lat: 2, lon: 98}]}),
    M({titik: [{nama: "T", lat: 40, lon: 98}]}), M({titik: [{nama: "T", lat: NaN, lon: 98}]}), M({kecepatan_kmj: 9999}), M({berangkat: "kemarin"}),
    M({zona_manual: [{nama: "Z", lat: 2, lon: 98, radius_km: 5}]}),   // tanpa alasan dan sumber
    M({zona_manual: [{nama: "Z", alasan: "Q14 uji", sumber: "uji", lat: 2, lon: 98, radius_km: 0}]}), M({rencana: "xyz"})];
  for (const x of buruk) assert.equal((await minta(x)).s, 400, JSON.stringify(x).slice(0, 80));
  assert.equal((await minta(M({rencana: "0".repeat(16)}))).s, 404);
  const ok = await minta(M({tipe: "AW139", kecepatan_kmj: 200, berangkat: "2026-11-16T07:00+07:00", zona_manual: [{nama: "Sempadan Uji", alasan: "Perintah Pusdalops uji", sumber: "uji", lat: 2.7, lon: 97.9, radius_km: 3}]}));
  assert.equal(ok.s, 201, ok.t);
});

uji("minta: versi berikut per rencana; bencana atau misi tidak bisa berganti; laju 20 per jam per pengisi", async () => {
  const v2 = await minta(M({rencana: a.rencana})); assert.equal(v2.s, 201, v2.t); assert.equal(v2.j.versi, 2); assert.equal(v2.j.rencana, a.rencana);
  assert.equal((await minta(M({rencana: a.rencana, misi: "pantau"}))).s, 400);
  assert.equal((await minta(M({rencana: a.rencana, bencana: "longsor"}))).s, 400);
  const lain = await minta(M({misi: "kunjungan", titik: [{nama: "Titik Kunjungan Uji", lat: 2.5, lon: 98.1}]})); assert.equal(lain.s, 201); b = lain.j;
  let s; for (let i = 0; i < 30; i++) { s = (await minta(M(), NAS)).s; if (s !== 201) break; }
  assert.equal(s, 429);
});

uji("callback: HMAC salah, waktu basi, tanpa header, id tak dikenal = 403; status acak 400; bencana lain 400; kunci nama orang dan nomor HP ditolak", async () => {
  const isi = {json: KELUARAN()}, body = {id: a.id, status: "terbit", berkas: isi};
  assert.equal((await mesin(body, {kunci: "salah"})).s, 403);
  assert.equal((await mesin(body, {waktu: Math.floor(Date.now() / 1000) - 400})).s, 403);
  assert.equal((await api("POST", "/api/pb/misi/selesai", body, {})).s, 403);
  assert.equal((await mesin({...body, id: "0".repeat(16)})).s, 403);
  assert.equal((await mesin(body, {isi: {json: "{}"}})).s, 403);                         // badan diganti
  assert.equal((await mesin({id: a.id, status: "draf"})).s, 400);
  assert.equal((await mesin({id: a.id, status: "terbit"})).s, 400);                      // json wajib
  assert.equal((await mesin({id: a.id, status: "terbit", berkas: {pdf: "x", json: "{}"}})).s, 400);
  assert.equal((await mesin({id: a.id, status: "terbit", berkas: {json: KELUARAN({bencana: "longsor"})}})).s, 400);
  assert.equal((await mesin({id: a.id, status: "terbit", berkas: {json: KELUARAN({status: "aman"})}})).s, 400);
  assert.equal((await mesin({id: a.id, status: "terbit", berkas: {json: KELUARAN({kru: ["x"]})}})).s, 422);
  assert.equal((await mesin({id: a.id, status: "terbit", berkas: {json: KELUARAN({catatan: "telp 081234567890"})}})).s, 422);
  assert.equal(await n("pb_misi", "id = '" + a.id + "' AND status = 'diminta'"), 1);
  assert.equal((await R2.list({prefix: `operasi/misi/${hari()}/${a.id}/`})).objects.length, 1, "hanya permintaan; tak ada berkas separuh");
});

uji("callback sah: terbit, keluaran disimpan apa adanya sekali di R2, status zona dan angka masuk D1, ulang 409", async () => {
  const isi = {json: KELUARAN(), kml: "<kml/>", txt: "ringkasan"}, body = {id: a.id, status: "terbit", berkas: isi};
  const r = await mesin(body); assert.equal(r.s, 200, r.t);
  const x = await DB.prepare("SELECT status, status_zona, tipe, total_km, terbang_mnt FROM pb_misi WHERE id = ?").bind(a.id).first();
  assert.deepEqual({...x}, {status: "terbit", status_zona: "dibelokkan", tipe: "AW139", total_km: 491, terbang_mnt: 147});
  assert.equal(await (await R2.get(`operasi/misi/${hari()}/${a.id}/json`)).text(), isi.json);
  assert.equal((await mesin(body)).s, 409);
  const g = await minta(M({bencana: "cuaca"})); assert.equal(g.s, 201);
  assert.equal((await mesin({id: g.j.id, status: "gagal", galat: "mesin mati"})).s, 200);
  assert.equal((await DB.prepare("SELECT galat FROM pb_misi WHERE id = ?").bind(g.j.id).first()).galat, "mesin mati");
});

uji("baca: daftar dan berkas sesuai hak; header unduhan; kunjungan hanya pusdalops dan moderator; tamu 403", async () => {
  const q = `/api/pb/misi?dari=${hari()}&sampai=${hari()}`;
  assert.equal((await api("GET", q, undefined, {})).s, 403);
  assert.equal((await api("GET", q, undefined, GERBANG)).s, 200);   // akun gerbang membaca seperti peta operasi
  const dm = await api("GET", q, undefined, MOD2), jenis = dm.j.misi.map(x => x.misi);
  assert.ok(jenis.includes("dropping") && jenis.includes("kunjungan"));
  for (const h of [KOORD, PEMIRSA]) assert.ok(!(await api("GET", q, undefined, h)).j.misi.some(x => x.misi === "kunjungan"), "kunjungan tersaring");
  assert.ok((await api("GET", q, undefined, NAS)).j.misi.some(x => x.misi === "kunjungan"));
  const baris = dm.j.misi[0]; assert.ok(!("oleh" in baris), "kolom oleh tidak keluar");
  const f = await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=json`, undefined, KOORD);
  assert.equal(f.s, 200); assert.match(f.h.get("content-disposition"), /attachment/); assert.equal(f.h.get("cache-control"), "private, no-store"); assert.equal(f.h.get("x-content-type-options"), "nosniff");
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=json`, undefined, {})).s, 403);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=exe`, undefined, MOD2)).s, 400);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=pdf`, undefined, MOD2)).s, 400);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=kml`, undefined, MOD2)).s, 200);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=permintaan`, undefined, KOORD)).s, 403);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${a.id}&fmt=permintaan`, undefined, MOD2)).s, 200);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${b.id}&fmt=permintaan`, undefined, KOORD)).s, 403);   // kunjungan tertutup
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${b.id}&fmt=permintaan`, undefined, NAS)).s, 200);
  assert.equal((await api("GET", `/api/pb/misi/berkas?id=${b.id}&fmt=json`, undefined, NAS)).s, 409);        // belum terbit
});

uji("zona: dari flight plan terbit terbaru, kosong jujur bila belum ada; tamu 403", async () => {
  assert.equal((await api("GET", "/api/pb/misi/zona?bencana=banjir", undefined, {})).s, 403);
  const z = await api("GET", "/api/pb/misi/zona?bencana=banjir", undefined, KOORD);
  assert.equal(z.s, 200); assert.equal(z.j.zona[0].id, "ga-uji"); assert.equal(z.j.dari.id, a.id);
  const kosong = await api("GET", "/api/pb/misi/zona?bencana=gempa", undefined, KOORD);
  assert.deepEqual(kosong.j.zona, []); assert.match(kosong.j.pesan, /belum diperiksa/);
  assert.equal((await api("GET", "/api/pb/misi/zona?bencana=tsunami", undefined, KOORD)).s, 400);
});

uji("hasil MU-14: hanya misi terbit; sebagian dan batal wajib alasan; tanpa nomor HP; ulang mengganti; tamu dan koordalops 403", async () => {
  const hasil = (o, h = MOD2) => api("POST", "/api/pb/misi/hasil", {id: a.id, hasil: "terlaksana", ...o}, h);
  for (const h of [{}, GERBANG, KOORD, PEMIRSA]) assert.equal((await hasil({}, h)).s, 403);
  assert.equal((await api("POST", "/api/pb/misi/hasil", {id: b.id, hasil: "terlaksana"}, MOD2)).s, 409);   // kunjungan masih diminta
  assert.equal((await api("POST", "/api/pb/misi/hasil", {id: "0".repeat(16), hasil: "terlaksana"}, MOD2)).s, 404);
  for (const x of [{hasil: "selesai"}, {hasil: "batal"}, {hasil: "batal", alasan: "cuaca buruk", orang: -1}, {orang: 1.5}, {muatan_kg: -3}, {catatan: "hubungi 081234567890"}, {catatan: "lihat https://x.id"}])
    assert.equal((await hasil(x)).s, 400, JSON.stringify(x));
  assert.equal((await hasil({muatan_kg: 1200, orang: 14, catatan: "semua titik terjangkau"})).s, 200);
  assert.equal((await hasil({hasil: "sebagian", alasan: "cuaca memburuk di titik kedua"}, NAS)).s, 200);
  const h = await DB.prepare("SELECT hasil, alasan, oleh FROM pb_misi_hasil WHERE misi_id = ?").bind(a.id).first();
  assert.equal(h.hasil, "sebagian"); assert.ok(h.oleh.startsWith("staf:")); assert.equal(await n("pb_misi_hasil"), 1);
});

uji("perbaikan guard-api: nilai teks tanpa peran orang, peran titik tetap, kunci nama orang di permintaan ditolak", async () => {
  const S = await stafH("staf0000misi0004", ["pusdalops"], []);
  for (const x of [M({titik: [{nama: "Pilot Budi", lat: 2, lon: 98}]}), M({titik: [{nama: "Lapangan", lat: 2, lon: 98, peran: "pola"}]}), M({tipe: "kru AW139"}), M({base: {nama: "Base penumpang", lat: 3, lon: 98}}),
    M({zona_manual: [{nama: "Z", alasan: "korban di lokasi", sumber: "uji", lat: 2, lon: 98, radius_km: 3}]}), {...M(), kru: ["x"]}])
    assert.equal((await minta(x, S)).s, 400, JSON.stringify(x).slice(0, 70));
  assert.equal((await minta(M({titik: [{nama: "Lapangan", lat: 2, lon: 98, peran: "orbit"}]}), S)).s, 201);
});

uji("perbaikan guard-api: zona[] tak dikenal ditolak; R2 sudah ada dengan isi sama idempoten, isi beda 409", async () => {
  const S = await stafH("staf0000misi0005", ["pusdalops"], []);
  const baru = async () => (await minta(M(), S)).j;
  const k = (id, fmt) => `operasi/misi/${hari()}/${id}/${fmt}`;
  const x = await baru(), kirim = (id, j, extra = {}) => mesin({id, status: "terbit", berkas: {json: j, ...extra}});
  assert.equal((await kirim(x.id, KELUARAN({zona: [{id: "a", hasil: "aman"}]}))).s, 400);
  assert.equal((await kirim(x.id, KELUARAN({zona: ["x"]}))).s, 400);
  assert.equal((await kirim(x.id, KELUARAN({status: "tidak memotong zona yang diketahui", zona: [{id: "a", hasil: "terpotong, perlu diputuskan orang"}]}))).s, 400);
  const sama = KELUARAN();
  await R2.put(k(x.id, "json"), sama);                        // sisa percobaan sebelumnya yang gagal di tengah
  assert.equal((await kirim(x.id, sama)).s, 200, "isi sama: idempoten");
  const y = await baru(); await R2.put(k(y.id, "json"), "{}");
  assert.equal((await kirim(y.id, sama)).s, 409, "isi beda: tidak ditimpa");
  assert.equal(await (await R2.get(k(y.id, "json"))).text(), "{}");
});

uji("perbaikan guard-api: selesai tanpa header kunci ditolak sebelum badan dibaca dan dihitung per IP; hasil dibatasi laju", async () => {
  const besar = JSON.stringify({id: "0".repeat(16), status: "terbit", pad: "x".repeat(3e6)});
  // content-length > 2,3 MB tanpa kunci. Worker menjawab tanpa membaca badan, dan Windows memutus soketnya (RST): badan jawaban putus, sesekali sebelum status tiba.
  // Jadi hanya status yang dibaca; putus tanpa status diulang, dan status 403/429 tetap wajib diterima.
  let st = null, putus; for (let i = 0; i < 6 && st === null; i++) {
    try { const r = await mf.dispatchFetch("http://bnpb.lokal/api/pb/misi/selesai", {method: "POST", body: besar}); st = r.status; await r.body?.cancel().catch(() => {}); }
    catch (e) { if (!["ECONNRESET", "EPIPE", "ECONNABORTED", "UND_ERR_SOCKET"].includes(e.cause?.code)) throw e; putus = e; }
  }
  assert.ok([403, 429].includes(st), `status ${st} ${putus?.cause?.code || ""}`);
  let s; for (let i = 0; i < 30; i++) { s = (await api("POST", "/api/pb/misi/selesai", {id: a.id, status: "terbit"}, {"cf-connecting-ip": "10.77.0.1"})).s; if (s === 429) break; assert.equal(s, 403); }
  assert.equal(s, 429, "kegagalan tanpa header dihitung per IP");
  let h; for (let i = 0; i < 70; i++) { h = (await api("POST", "/api/pb/misi/hasil", {id: "0".repeat(16), hasil: "terlaksana"}, {...MOD2, "cf-connecting-ip": "10.77.0.2"})).s; if (h === 429) break; }
  assert.equal(h, 429, "hasil dibatasi 60 per jam per IP");
});

uji("skema: migrasi 0193 idempoten, hanya CREATE IF NOT EXISTS, CHECK menolak enumerasi asing, kueri daftar memakai indeks", () => {
  const sql = readFileSync(path.join(AKAR, "migrations/0193_pb_misi.sql"), "utf8"), db = new DatabaseSync(":memory:");
  for (const s of pecah(migrasi())) db.exec(s);
  for (const s of pecah(sql)) db.exec(s);
  assert.ok(pecah(sql).every(s => /^CREATE (TABLE|INDEX) IF NOT EXISTS/i.test(s)));
  assert.ok(!/^\s*(ALTER|DROP|INSERT|UPDATE|DELETE)\b/im.test(sql.replace(/--.*$/gm, "")));
  const ins = (o) => { const t = {id: "a".repeat(16), rencana: "b".repeat(16), versi: 1, bencana: "banjir", misi: "dropping", tanggal: "2026-11-15", status: "diminta", oleh: "staf:1", dibuat: 1, diubah: 1, ...o}, k = Object.keys(t); db.prepare(`INSERT INTO pb_misi (${k}) VALUES (${k.map(() => "?")})`).run(...Object.values(t)); };
  for (const o of [{bencana: "tsunami"}, {misi: "wisata"}, {status: "acak"}, {status_zona: "aman"}, {tanggal: "15-11-2026"}, {versi: 0}, {versi: 100}, {id: "pendek"}, {total_km: -1}]) assert.throws(() => ins(o), /CHECK/i, JSON.stringify(o));
  ins({}); assert.throws(() => ins({id: "c".repeat(16)}), /UNIQUE/i);
  assert.throws(() => db.prepare("INSERT INTO pb_misi_hasil (misi_id, hasil, oleh, dicatat) VALUES (?, 'terlaksana', 'x', 1)").run("z".repeat(16)), /FOREIGN KEY/i);
  const rencana = db.prepare("EXPLAIN QUERY PLAN SELECT * FROM pb_misi WHERE tanggal BETWEEN ? AND ? AND (? = '' OR bencana = ?) ORDER BY tanggal DESC, dibuat DESC LIMIT 50").all("a", "b", "", "");
  assert.match(rencana.map(r => r.detail).join(" "), /SEARCH pb_misi USING (COVERING )?INDEX pb_misi_tgl/);
});
