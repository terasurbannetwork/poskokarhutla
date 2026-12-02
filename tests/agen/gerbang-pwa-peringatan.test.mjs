// Gerbang paket pwa-peringatan (data/kajian-bnpb/pwa-peringatan, tiket PW-10). Statis: membaca berkas yang dilacak git apa adanya.
// Tiap pemeriksa punya uji "tidak buta" (masukan buatan yang melanggar harus tertangkap), baru diterapkan ke repo.
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, existsSync, readdirSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {join} from "node:path";
import {lf} from "./fixtures/lintas.mjs";   // checkout Windows CRLF dibaca seperti di indeks git (LF)

const AKAR = fileURLToPath(new URL("../../", import.meta.url));
const baca = rel => lf(readFileSync(join(AKAR, rel), "utf8"));
const tanpaKomentar = s => s.replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:"'`])\/\/.*$/gm, "$1");
const PAKET = "data/kajian-bnpb/pwa-peringatan";
const jsonc = s => JSON.parse(s.replace(/^\s*\/\/.*$/gm, ""));

// ---- 1. kata "aman" sebagai vonis ----
export const kataAman = src => tanpaKomentar(src).split("\n").map((l, i) => [i + 1, l]).filter(([, l]) => /\baman\b/i.test(l)).map(([i, l]) => `baris ${i}: ${l.trim().slice(0, 100)}`);
const berkasTeks = () => ["src/pw_peringatan.js", "src/pw_inti.js", "public/sw-lapor.js",
  ...readdirSync(join(AKAR, "public/lapor")).filter(f => /^peringatan.*\.js$/.test(f)).map(f => `public/lapor/${f}`)];
test("PW-10/1 mode gagal: 'aman' tertangkap, 'pengaman' dan 'keamanan' tidak", () => {
  assert.equal(kataAman('const t = "Wilayah Anda aman";').length, 1);
  assert.equal(kataAman('const t = "Aman.";').length, 1);
  assert.equal(kataAman('const t = "pengaman keamanan diamankan"; // aman di komentar').length, 0);
});
test("PW-10/1 teks peringatan tidak pernah menulis kata 'aman'", () => {
  const berkas = berkasTeks(); assert.ok(berkas.length >= 4, "berkas teks peringatan tidak ditemukan");
  const temu = berkas.flatMap(f => kataAman(baca(f)).map(x => `${f} ${x}`));
  assert.deepEqual(temu, [], `Peringatan yang bilang "aman" dibaca warga sebagai jaminan selamat padahal prakiraan bisa meleset (KEPUTUSAN-PWA, K4 Tangga). Ganti dengan tingkat prakiraan atau "belum ada peringatan"; jangan pernah vonis aman.\n${temu.join("\n")}`);
});

// ---- 2. langganan menyimpan kode wilayah, bukan GPS ----
export const kolomTabel = (sql, tabel) => {
  const m = new RegExp(`CREATE TABLE IF NOT EXISTS ${tabel}\\s*\\(([\\s\\S]*?)\\n\\);`).exec(sql); if (!m) return null;
  return m[1].split("\n").map(l => /^\s*([a-z_0-9]+)\s+(TEXT|INTEGER|REAL|BLOB)\b/i.exec(l)?.[1]).filter(Boolean);
};
export const kolomGPS = kol => kol.filter(k => /^(lat|lon|lng|lintang|bujur|latitude|longitude|gps|koordinat|geo)/i.test(k));
test("PW-10/2 mode gagal: kolom lat/lon tertangkap", () => {
  const sql = "CREATE TABLE IF NOT EXISTS pw_langganan (\n  id TEXT PRIMARY KEY,\n  lat REAL,\n  bujur REAL,\n  kec_kode TEXT NOT NULL\n);";
  assert.deepEqual(kolomGPS(kolomTabel(sql, "pw_langganan")), ["lat", "bujur"]);
});
test("PW-10/2 pw_langganan tidak punya kolom koordinat (kode wilayah saja)", () => {
  const sql = baca("migrations/0163_pw_peringatan.sql"), kol = kolomTabel(sql, "pw_langganan");
  assert.ok(kol && kol.includes("kec_kode") && kol.includes("kab_kode"), "pw_langganan tidak terbaca atau kehilangan kec_kode/kab_kode");
  assert.deepEqual(kolomGPS(kol), [], "Menyimpan GPS warga membuat riwayat lokasi yang bisa bocor dan melanggar KEAMANAN-PRIVASI. Simpan kode kecamatan saja; arahan memakai GPS di perangkat tanpa dikirim.");
  const alter = readdirSync(join(AKAR, "migrations")).filter(f => f.endsWith(".sql")).flatMap(f => (baca(`migrations/${f}`).match(/ALTER TABLE pw_langganan[^;]*/gi) || []).map(x => `${f}: ${x}`)).filter(x => kolomGPS([/ADD COLUMN\s+(\w+)/i.exec(x)?.[1] || ""]).length);
  assert.deepEqual(alter, [], `ALTER menambah kolom koordinat ke pw_langganan:\n${alter.join("\n")}`);
});

// ---- 3. prakiraan kita berlabel prakiraan, terpisah dari pernyataan BMKG ----
export const labelNotif = n => [/^Prakiraan\b/.test(n.isi) && "isi diawali 'Prakiraan'", /bukan peringatan resmi/i.test(n.isi) && "isi menyebut 'bukan peringatan resmi'"].filter(Boolean);
test("PW-10/3 mode gagal: teks tanpa label prakiraan tertangkap", () => {
  assert.equal(labelNotif({isi: "Banjir Siaga di Kab X."}).length, 0);
  assert.equal(labelNotif({isi: "Prakiraan Rabu: Banjir Siaga. Prakiraan Pantau Bencana, bukan peringatan resmi."}).length, 2);
});
test("PW-10/3 teksNotif berlabel prakiraan dan bukan peringatan resmi, tanpa mengaku pernyataan BMKG", async () => {
  const {teksNotif} = await import(new URL("../../src/pw_inti.js", import.meta.url));
  for (const [lv, jenis] of [[1, "BNJ"], [2, "LSR"], [3, "ASP"]]) {
    const n = teksNotif("Kab X", [{jenis, lv, tanggal: "2026-12-02"}], "Kec Y");
    assert.deepEqual(labelNotif(n).length, 2, `Notifikasi tanpa label "Prakiraan ... bukan peringatan resmi" bisa dibaca sebagai peringatan BMKG/BNPB. Pertahankan label di teksNotif (src/pw_inti.js). Isi: ${n.isi}`);
    assert.ok(!/\bBMKG\b/.test(n.judul + n.isi), "Notifikasi prakiraan kita tidak boleh menyebut BMKG: prakiraan kita dan pernyataan BMKG terpisah (K4 Tangga).");
  }
});

// ---- 4. rute staf dan kebocoran kolom rahasia ----
// badanFungsi/handlerRute disalin dari gerbang-profil.test.mjs (mengimpornya akan menjalankan ulang uji berkas itu)
export function badanFungsi(src, nama) {
  const m = new RegExp(`^([ \\t]*)(?:export\\s+)?(?:async\\s+)?function\\s+${nama}\\s*\\(`, "m").exec(src);
  if (!m) return null;
  const sisa = src.slice(m.index), akhir = sisa.indexOf(`\n${m[1]}}`, 1);
  return akhir < 0 ? sisa : sisa.slice(0, akhir + 2 + m[1].length);
}
export function handlerRute(src, kunci) {
  const m = new RegExp(`"${kunci.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}":\\s*(?:\\([^)]*\\)\\s*=>\\s*)?(\\w+)`).exec(src);
  return m?.[1] ?? null;
}
const RAHASIA = /\b(endpoint|p256dh|auth)\b/;
export const bocorRahasia = teks => RAHASIA.test(tanpaKomentar(teks));
// satu fungsi besar `function(env, ...)`: ambil badan fungsi bernama; src memuat fungsi bersarang berindentasi 2 spasi
const peta = () => baca("src/pw_peringatan.js");
test("PW-10/4 mode gagal: pemeriksa penjaga dan kebocoran tidak buta", () => {
  const palsu = 'async function jeda(env, req) {\n    return json(200, {ok: true});\n  }\n';
  assert.ok(!/adminOK/.test(badanFungsi(palsu, "jeda")), "pemeriksa adminOK harus gagal pada jeda tanpa penjaga");
  assert.ok(!/x-pb/.test(badanFungsi(palsu, "jeda")));
  assert.equal(bocorRahasia("return json(200, {endpoint: r.endpoint});"), true);
  assert.equal(bocorRahasia("return json(200, {n: 3}); // endpoint"), false);
  assert.equal(handlerRute('"GET /api/x/ringkas": (env, req) => ringkas(env, req)', "GET /api/x/ringkas"), "ringkas");
});
test("PW-10/4 staf/jeda hanya admin dan wajib x-pb; staf/ringkas lewat stafOK", () => {
  const s = peta();
  assert.equal(handlerRute(s, "POST /api/lapor/peringatan/staf/jeda"), "jeda", "rute staf/jeda hilang atau berganti handler");
  assert.equal(handlerRute(s, "GET /api/lapor/peringatan/staf/ringkas"), "ringkas", "rute staf/ringkas hilang atau berganti handler");
  const jeda = tanpaKomentar(badanFungsi(s, "jeda") || ""), ringkas = tanpaKomentar(badanFungsi(s, "ringkas") || "");
  assert.match(jeda, /adminOK\(/, "staf/jeda tanpa adminOK: siapa pun yang punya sesi staf bisa mematikan peringatan seluruh warga. Panggil adminOK sebelum menulis.");
  assert.match(jeda, /x-pb/, "staf/jeda tanpa header x-pb: rentan kiriman lintas situs (CSRF). Tolak bila x-pb !== '1'.");
  assert.ok(jeda.indexOf("x-pb") < jeda.indexOf("pwKendaliStmt"), "pemeriksaan x-pb harus sebelum penulisan pw_kendali");
  assert.match(ringkas, /stafOK\(/, "staf/ringkas tanpa stafOK: angka langganan per kab terbuka untuk umum. Panggil stafOK.");
  assert.ok(ringkas.indexOf("stafOK") < ringkas.indexOf("pwRingkasStaf"), "stafOK harus dicek sebelum data dibaca");
});
test("PW-10/4 rute GET peringatan tidak mengembalikan endpoint, p256dh, atau auth", () => {
  const s = peta(), gets = [...s.matchAll(/"GET \/api\/lapor\/peringatan\/([\w/]+)":\s*(?:async\s*)?\([^)]*\)\s*=>\s*(\w+)\(/g)].map(m => [m[1], m[2]]);
  assert.ok(gets.length >= 3, `rute GET peringatan terbaca terlalu sedikit (${gets.length}); peta rute berubah bentuk?`);
  const temu = gets.filter(([, h]) => bocorRahasia(badanFungsi(s, h) || "")).map(([r, h]) => `${r} (${h})`);
  assert.deepEqual(temu, [], `Endpoint push adalah rahasia pemegangnya: bocor = orang lain bisa mengirim push ke perangkat itu. Jawaban GET hanya boleh agregat/ publik.\n${temu.join("\n")}`);
  // rute kunci (inline) hanya boleh menjawab kunci publik VAPID
  assert.ok(!bocorRahasia((/"GET \/api\/lapor\/peringatan\/kunci":[^\n]*/.exec(s) || [""])[0]));
  // SELECT agregat staf di hak.js tidak memilih kolom rahasia
  const hak = baca("src/hak.js"), m = /export const pwRingkasStaf[\s\S]*?\n\n/.exec(hak);
  assert.ok(m, "pwRingkasStaf tidak ditemukan di src/hak.js");
  const sel = (m[0].match(/SELECT[^"`]*FROM/gi) || []).join(" ");
  assert.ok(sel && !bocorRahasia(sel), `SELECT staf memilih kolom rahasia: ${sel}`);
});

// ---- 5. tanpa jadwal cron baru ----
export const jumlahCron = c => (c?.triggers?.crons ?? []).length;
test("PW-10/5 mode gagal: dua cron tertangkap", () => {
  assert.equal(jumlahCron({triggers: {crons: ["* * * * *", "0 * * * *"]}}), 2);
});
test("PW-10/5 wrangler.jsonc tetap satu jadwal cron (peringatan menumpang cron menit)", () => {
  const n = jumlahCron(jsonc(baca("wrangler.jsonc")));
  assert.equal(n, 1, `wrangler.jsonc punya ${n} jadwal cron. Batas akun Free 5 jadwal dan paket PWA melarang menambah: kirim peringatan dari cron menit yang ada (DESAIN-TEKNIS PW, D11).`);
});

// ---- 6. service worker disajikan tanpa cache ----
// Blok per jalur di _headers: baris tanpa indentasi = jalur, baris berindentasi = header.
export const headerJalur = (txt, jalur) => {
  const out = []; let kena = false;
  for (const l of txt.split("\n")) { if (/^\s*#/.test(l) || !l.trim()) continue; if (/^\S/.test(l)) kena = l.trim() === jalur; else if (kena) out.push(l.trim()); }
  return out;
};
export const tanpaCache = h => h.some(x => /^cache-control:/i.test(x) && /(no-cache|no-store|max-age=0)/i.test(x) && !/immutable/i.test(x));
test("PW-10/6 mode gagal: sw tanpa aturan atau dengan immutable tertangkap", () => {
  assert.equal(tanpaCache(headerJalur("/*\n  X: 1\n", "/sw-lapor.js")), false);
  assert.equal(tanpaCache(headerJalur("/sw-lapor.js\n  Cache-Control: public, max-age=31536000, immutable\n", "/sw-lapor.js")), false);
  assert.equal(tanpaCache(headerJalur("/sw-lapor.js\n  Cache-Control: no-cache\n", "/sw-lapor.js")), true);
});
test("PW-10/6 /sw-lapor.js disajikan no-cache di public/_headers", () => {
  assert.ok(existsSync(join(AKAR, "public/sw-lapor.js")), "public/sw-lapor.js hilang");
  const h = headerJalur(baca("public/_headers"), "/sw-lapor.js");
  assert.ok(tanpaCache(h), "PELANGGARAN NYATA (dilaporkan, bukan diperbaiki oleh penulis gerbang): public/_headers tidak punya blok `/sw-lapor.js` dengan `Cache-Control: no-cache`. Akibatnya peramban bisa menyimpan service worker lama (dan blok `/*.js` immutable bila versi.py menambahnya), sehingga perbaikan push/luring tidak sampai ke warga. Perbaiki: tambahkan\n/sw-lapor.js\n  Cache-Control: no-cache\ndi public/_headers (pemilik: layar-peta/mekanik-mesin).");
});
