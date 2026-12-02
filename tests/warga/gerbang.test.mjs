/* Gerbang mekanis standar uji (tanpa database): rute/tabel/trigger baru di src/ atau migrations/ yang belum
   tercatat di tests/warga/cakupan.json — diuji (dengan nama uji yang benar-benar ada) atau dikecualikan (dengan alasan) — ditolak. */
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync} from "node:fs";
import path from "node:path";
import {AKAR, migrasi} from "./_bantu.mjs";

const C = JSON.parse(readFileSync(path.join(AKAR, "tests/warga/cakupan.json"), "utf8"));
const BATAS_ANTRE = 2;   // hanya boleh diturunkan

function temukan() {
  const w = readFileSync(path.join(AKAR, "src/worker.js"), "utf8"), out = new Set(["GET /api/warga", "POST /api/warga", "GET /api/warga/:id", "aset statis"]);
  for (const [, x] of w.matchAll(/p\[0\] === "(\w+)"/g)) out.add("/" + x);
  for (const [, x] of w.matchAll(/p\[1\] === "(\w+)"/g)) out.add("POST /:id/" + x);
  for (const [, x] of w.matchAll(/url\.pathname === "(\/api\/\w+)"/g)) out.add("GET " + x);
  if (/bersihkan\(env\)/.test(w)) out.add("cron bersihkan");
  if (/perbaruiTitik\(env\)/.test(w)) out.add("cron titik");
  const f = readFileSync(path.join(AKAR, "src/foto.js"), "utf8");   // RUTE_FOTO digabung ke RUTE
  const e = readFileSync(path.join(AKAR, "src/ews.js"), "utf8") + readFileSync(path.join(AKAR, "src/sosmed.js"), "utf8") + readFileSync(path.join(AKAR, "src/posko.js"), "utf8");   // RUTE_EWS + RUTE_SOSMED + RUTE_POSKO digabung ke RUTE
  /* Ruang Koordinasi BNPB: RUTE_BNPB, RUTE_RELAWAN, RUTE_ALUN, RUTE_RISET, RUTE_MEJA digabung ke RUTE */
  const bn = ["bnpb", "wa_form", "wa_proyek", "relawan", "alun", "riset", "meja", "sitrep", "pengingat", "instansi", "profil", "penugasan", "staf", "pantau", "inventaris", "korban", "laporan_karhutla", "omc", "operasi_lapangan", "operasi_udara", "operasi_isian", "jarak_pandang", "push", "sla", "pipa", "kontak", "uji_lapangan", "uji_banjir", "monitor", "sippa", "wa", "kemitraan", "logbook", "sensor", "alat", "pemulihan", "lapsus", "rollcall", "lapangan", "lapangan_panel", "lapangan_wa", "berantai", "medsos_antre", "command_center", "ai", "logpal", "siklus_kejadian", "siklus_paparan", "siklus_kaji", "siklus_pulih", "siklus_renkon", "siklus_pintu", "siklus_dummy", "tiga_w", "masuk", "masuk_undang", "pengungsian_titik", "lapor_ai", "pw_peringatan", "lapor_lanjut", "lapor_selamat", "laporan_bnpb", "orang_hilang", "laporan_berkala", "pb_misi", "pos_komando"].map(m => readFileSync(path.join(AKAR, `src/${m}.js`), "utf8")).join("\n");
  if (/bersihkanBnpb\(env/.test(w)) out.add("cron bersihkanBnpb");
  if (/arsipkanSitrep\(env/.test(w)) out.add("cron arsipkanSitrep");
  if (/buatTugas\(env/.test(w)) out.add("cron buatTugas");
  if (/bersihkanInstansi\(env/.test(w)) out.add("cron bersihkanInstansi");
  if (/kirimPushDaerah\(env/.test(w)) out.add("cron kirimPushDaerah");
  if (/catatRiwayatStatus\(env/.test(w)) out.add("cron catatRiwayatStatus");
  if (/alarmHimawari\(env/.test(w)) out.add("cron alarmHimawari");
  if (/kabarDarurat\(/.test(readFileSync(path.join(AKAR, "src/penugasan.js"), "utf8"))) out.add("cron kabarDarurat");
  if (/kabarLevel3\(/.test(readFileSync(path.join(AKAR, "src/instansi.js"), "utf8"))) out.add("cron kabarLevel3");
  if (/catatAwalTugas\(/.test(readFileSync(path.join(AKAR, "src/instansi.js"), "utf8"))) out.add("cron kunciAlarmVIIRS");
  if (/bersihkanPantau\(env/.test(w)) out.add("cron bersihkanPantau");
  if (/bersihkanCc\(env/.test(w)) out.add("cron bersihkanCc");
  if (/bersihkanSippa\(env/.test(w)) out.add("cron bersihkanSippa");
  if (/bersihkanStaf\(env/.test(w)) out.add("cron bersihkanStaf");
  if (/jalankanUji\(env/.test(w)) out.add("cron jalankanUji");
  if (/buatPengingat\(env/.test(w)) out.add("cron buatPengingat");
  if (/buatPengingat\(env/.test(w)) out.add("cron buatPengingat");
  if (/buatDrafLaporanKarhutla\(env/.test(w)) out.add("cron buatDrafLaporanKarhutla");
  for (const [, x] of (w + "\n" + f + "\n" + e + "\n" + bn + "\n" + readFileSync(path.join(AKAR, "src/alun_instansi.js"), "utf8") + "\n" + readFileSync(path.join(AKAR, "src/kejadian_tautan.js"), "utf8")).matchAll(/^\s*"((?:GET|POST|PUT) \/[\w\/:]+)":/gm)) out.add(x);   // tabel RUTE (statistik, admin, pesan, foto)
  const gm = readFileSync(path.join(AKAR, "src/gempa.js"), "utf8");   // katalog gempa: rute baca + cron
  for (const [, x] of gm.matchAll(/j === "(\/api\/gempa\/\w+)"/g)) out.add("GET " + x);
  if (/perbaruiGempa\(env/.test(w)) out.add("cron gempa");
  for (const [, x] of readFileSync(path.join(AKAR, "src/sihka.js"), "utf8").matchAll(/"(\/api\/banjir\/[\w-]+)"/g)) out.add("GET " + x);   // SIHKA: semua rute baca
  if (/"\/api\/banjir\/sungai-ukur\/pos\/"/.test(readFileSync(path.join(AKAR, "src/sihka.js"), "utf8"))) out.add("GET /api/banjir/sungai-ukur/pos/:id");
  const bg = readFileSync(path.join(AKAR, "src/banjir_genangan.js"), "utf8");   // genangan radar publik dari R2 (GS-14, Q13)
  if (/jalur !== "\/api\/banjir\/genangan"/.test(bg)) out.add("GET /api/banjir/genangan");
  if (/RE_BERKAS = new RegExp\(`\^\/api\/banjir\/genangan\//.test(bg)) out.add("GET /api/banjir/genangan/:kj/v:n/:nama");
  if (/dasarSihka\(env/.test(w)) out.add("cron dasar sihka");
  if (/perbaruiSihka\(env/.test(w)) out.add("cron sihka");
  const pr = readFileSync(path.join(AKAR, "src/peringatan.js"), "utf8");   // peringatan dini: rute baca, rute admin, cron
  if (/j === "\/api\/peringatan\/aktif"/.test(pr)) out.add("GET /api/peringatan/aktif");
  for (const ext of ["cap", "geojson"]) if (new RegExp(`"/api/peringatan/aktif\\.${ext}"`).test(pr)) out.add(`GET /api/peringatan/aktif.${ext}`);   // feed CAP 1.2 + GeoJSON (W6)
  if (/\/api\/admin\/peringatan\//.test(pr)) out.add("POST /api/admin/peringatan/:kunci/cabut");
  if (/periksaPeringatan\(env/.test(w)) out.add("cron peringatan");
  if (/bersihkanFoto\(env\)/.test(w)) out.add("cron bersihkanFoto");
  if (/buatAntrean\(env/.test(w)) out.add("cron antrean posko");
  if (/bersihkanPosko\(env/.test(w)) out.add("cron bersihkanPosko");
  for (const [, x] of w.matchAll(/(prosesGempa|kirimEws|bersihkanEws)\(env/g)) out.add("cron " + x);
  if (/HTML_RUTE/.test(w)) out.add("hit HTML (HTML_RUTE)");
  for (const [, x] of w.matchAll(/(catatGangguan|musnahkanGaram|perbaruiRentang)\(/g)) out.add("cron " + x);
  for (const [, j, n] of migrasi().matchAll(/CREATE (TABLE|TRIGGER) (?:IF NOT EXISTS )?(\w+)/g)) out.add(j.toLowerCase() + " " + n);
  return [...out];
}

test("tiap rute, tabel, dan trigger tercatat di cakupan.json", () => {
  const belum = temukan().filter(k => !(k in C.diuji) && !(k in C.dikecualikan) && !(k in C.antre));
  assert.deepEqual(belum, [], `${belum.length} hal belum punya uji integrasi atau alasan pengecualian: ${belum.join(", ")} — tambahkan ke tests/warga/cakupan.json`);
});

test("tiap entri 'diuji' menunjuk nama uji yang benar-benar ada", () => {
  const teks = ["tests/warga", "tests/lapor"].flatMap(d => readdirSync(path.join(AKAR, d)).filter(f => f.endsWith(".test.mjs") && f !== "gerbang.test.mjs")   // tests/lapor: uji rute Lapor Bencana (src/lapor_ai.js)
    .map(f => readFileSync(path.join(AKAR, d, f), "utf8"))).join("\n");
  const yatim = Object.entries(C.diuji).filter(([, nama]) => !teks.includes(`uji("${nama}`)).map(([k, n]) => `${k} -> "${n}"`);
  assert.deepEqual(yatim, [], `${yatim.length} entri diuji tanpa uji yang cocok: ${yatim.join("; ")}`);
});

test("tiap pengecualian punya alasan, antre tidak bertambah", () => {
  const kosong = Object.entries(C.dikecualikan).filter(([, a]) => String(a).trim().length < 15).map(([k]) => k);
  assert.deepEqual(kosong, [], `pengecualian tanpa alasan memadai (< 15 karakter): ${kosong}`);
  const n = Object.keys(C.antre).length;
  assert.ok(n <= BATAS_ANTRE, `antre ${n} > batas ${BATAS_ANTRE}: utang uji hanya boleh menyusut`);
});
