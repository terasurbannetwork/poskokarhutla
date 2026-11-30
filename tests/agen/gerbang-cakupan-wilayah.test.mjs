/* Gerbang Cakupan Wilayah BPBD (CW-00, GC-1..GC-7 + D1; data/kajian-bnpb/cakupan-wilayah/RENCANA-UJI.md).
   Jalankan: node --test tests/agen/gerbang-cakupan-wilayah.test.mjs
   Gerbang hanya MEMBACA berkas. Tiap aturan punya fungsi murni (diuji dengan contoh buruk) dan pemeriksaan repo nyata. */
import {test} from "node:test";
import assert from "node:assert/strict";
import {existsSync, readFileSync, readdirSync} from "node:fs";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {bakuKab as bakuCermin} from "../../public/inti/wilayah_bpbd.js";
import "../../src/worker.js";   // urutan impor: worker.js dulu, modul src saling melingkar (sama dengan gerbang-peta-situs)
import {bakuKab as bakuWorker} from "../../src/lapor_meja_hak.js";
import {wilayahBpbd} from "../../src/instansi.js";
import {HALAMAN_BPBD, HTML_RUTE, TAB_BPBD} from "../../src/gerbang_halaman.js";
import {HALAMAN} from "../../src/peta_situs.js";
import {K} from "../../src/profil_konst.js";
import {kukiProfil} from "../../src/profil_sesi.js";

const AKAR = fileURLToPath(new URL("../../", import.meta.url));
const baca = p => readFileSync(join(AKAR, p), "utf8");
function jalan(dir, pakai, hasil = []) {
  for (const e of readdirSync(join(AKAR, dir), {withFileTypes: true})) {
    const p = `${dir}/${e.name}`;
    if (e.isDirectory()) jalan(p, pakai, hasil); else if (pakai(p)) hasil.push(p);
  }
  return hasil;
}
const BUANG_KOMENTAR = s => s.replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:])\/\/.*$/gm, "$1");

/* ---------- GC-1 ---------- */
const NAMA_UJI = ["Kabupaten Bogor", "Kab. Bogor", "Kab.Bogor", "Kota Bogor", "Kota Administrasi Jakarta Barat", "Administrasi Jakarta Pusat", "  Kabupaten   Lima  Puluh ",
  "Kutai Kertanegara", "Toba Samosir", "Kota Makasar", "BIREUN", "", null, undefined, "Maluku Tenggara Barat", "Grobongan"];
const bedaBaku = (a, b, nama = NAMA_UJI) => nama.filter(n => a(n) !== b(n));
const definisiBaku = teks => /(?:function\s+bakuKab\b|(?:const|let|var)\s+bakuKab\s*=)/.test(BUANG_KOMENTAR(teks));
test("GC-1 cermin bakuKab di peramban memberi hasil sama dengan Worker", () => {
  const beda = bedaBaku(bakuCermin, bakuWorker);
  assert.deepEqual(beda, [], `bakuKab cermin berbeda dari src/lapor_meja_hak.js untuk: ${JSON.stringify(beda)}.\nAkibat: peramban menyaring daerah lain dari yang diizinkan Worker.\nPerbaiki: samakan public/inti/wilayah_bpbd.js dengan src/lapor_meja_hak.js pada commit yang sama.`);
});
test("GC-1 mode gagal: cermin yang menyimpang terdeteksi", () => {
  assert.notDeepEqual(bedaBaku(t => String(t ?? "").toLowerCase(), bakuWorker), []);
});
test("GC-1 bakuKab hanya didefinisikan di Worker (lapor_meja_hak.js) dan cermin (wilayah_bpbd.js)", () => {
  const sah = new Set(["src/lapor_meja_hak.js", "public/inti/wilayah_bpbd.js"]);
  const lain = [...jalan("src", p => p.endsWith(".js")), ...jalan("public", p => p.endsWith(".js"))].filter(p => !sah.has(p) && definisiBaku(baca(p)));
  assert.deepEqual(lain, [], `Definisi bakuKab liar di: ${lain.join(", ")}.\nAkibat: aturan nama kab/kota bercabang, saringan peramban dan Worker tak lagi sama.\nPerbaiki: impor dari public/inti/wilayah_bpbd.js (peramban) atau src/lapor_meja_hak.js (Worker).`);
});
test("GC-1 mode gagal: definisi liar terdeteksi, komentar dan impor tidak", () => {
  assert.equal(definisiBaku("const bakuKab = t => t;"), true);
  assert.equal(definisiBaku("function bakuKab(t){}"), true);
  assert.equal(definisiBaku("// const bakuKab = 1\nimport {bakuKab} from './x.js'"), false);
});

/* ---------- GC-2 ---------- */
const KUNCI_SAH = ["kab", "label", "prov", "tingkat"];
const kunciWilayah = o => o == null ? null : Object.keys(o).sort();
test("GC-2 wilayahBpbd hanya mengembalikan tingkat, prov, kab, label", () => {
  const akun = [
    {id: 9, nama: "Budi", token: "rahasia", hp: "0812", email: "a@b.id", jenis: "pemkab", tingkat: "kab", prov: "32", kab: "Kabupaten Bogor", status: "aktif"},
    {id: 10, nama: "Sari", token: "x", jenis: "pemprov", tingkat: "prov", prov: "32", status: "aktif"}];
  let ada = 0;
  for (const a of akun) {
    const w = wilayahBpbd(a);
    if (w) { ada++; assert.deepEqual(kunciWilayah(w), KUNCI_SAH, `kunci wilayahBpbd: ${kunciWilayah(w)}.\nAkibat: nama, id, atau token ikut tertulis ke <html> semua halaman.\nPerbaiki: kembalikan hanya tingkat, prov, kab, label di src/instansi.js.`); }
  }
  assert.ok(ada >= 1, "tidak ada contoh akun yang menghasilkan wilayah; uji tak bermakna, periksa kontrak wilayahBpbd");
});
test("GC-2 mode gagal: kunci tambahan ditolak", () => {
  assert.notDeepEqual(kunciWilayah({tingkat: "kab", prov: "32", kab: "x", label: "y", id: 1}), KUNCI_SAH);
});
test("GC-2 worker.js menulis data-bpbd-wilayah hanya dari wilayah sesi BPBD (wilayahBpbd)", () => {
  const w = BUANG_KOMENTAR(baca("src/worker.js"));
  const tulis = [...w.matchAll(/setAttribute\(\s*["']data-bpbd-wilayah["']\s*,\s*([^)]*\))/g)];
  assert.equal(tulis.length, 1, "harus tepat satu penulis atribut data-bpbd-wilayah di src/worker.js");
  assert.match(tulis[0][1], /^JSON\.stringify\(bw\)/, "nilai atribut harus JSON.stringify(bw), bukan objek lain");
  assert.match(w, /\bbw\s*=\s*bp\?\.wilayah\b/, "bw harus berasal dari bp?.wilayah (sesiBpbd)");
  assert.match(w, /akun:\s*a,\s*wilayah:\s*wilayahBpbd\(a\)/, "sesiBpbd harus memberi wilayah dari wilayahBpbd(a)");
  const lain = jalan("src", p => p.endsWith(".js") && p !== "src/worker.js").filter(p => /data-bpbd-wilayah/.test(BUANG_KOMENTAR(baca(p))));
  assert.deepEqual(lain, [], `Penulis atribut wilayah liar di: ${lain.join(", ")}`);
});

/* ---------- GC-3 ---------- */
const rutaSelainGet = teks => [...BUANG_KOMENTAR(teks).matchAll(/["'`](POST|PUT|PATCH|DELETE)\s+\/api\/instansi\/dalops[^"'`]*["'`]/g)].map(m => m[0]);
test("GC-3 rute /api/instansi/dalops* hanya GET", () => {
  const salah = ["src/dalops.js", "src/dalops_tindak.js"].flatMap(p => rutaSelainGet(baca(p)).map(r => `${p}: ${r}`));
  assert.deepEqual(salah, [], `Rute tulis untuk BPBD: ${salah.join("; ")}.\nAkibat: akun BPBD bisa mengubah data Dalops, padahal cakupannya baca saja (D5).\nPerbaiki: hapus rute tulis; tulisan hanya lewat /api/dalops/* staf.`);
  assert.match(baca("src/dalops.js"), /`GET \/api\/instansi\/dalops\/\$\{j\}`/, "pembangun RUTE_DALOPS_BPBD harus berawalan GET");
});
test("GC-3 mode gagal: rute POST terdeteksi", () => {
  assert.equal(rutaSelainGet(`"POST /api/instansi/dalops/tindak": f`).length, 1);
  assert.equal(rutaSelainGet(`"GET /api/instansi/dalops/tindak": f`).length, 0);
});

/* ---------- GC-4 ---------- */
const adaDiPintu = (halaman, rute, pintu) => halaman.some(e => e.rute === rute && e.pintu === pintu);
test("GC-4 /instansi/dalops ada di registri peta_situs pintu instansi", () => {
  assert.ok(adaDiPintu(HALAMAN, "/instansi/dalops", "instansi"), "entri /instansi/dalops pintu instansi hilang di src/peta_situs.js.\nAkibat: Dalops BPBD tak muncul di menu dan gerbang peta situs menandainya yatim.\nPerbaiki: tambah baris di grup T(\"instansi\", ...).");
});
test("GC-4 mode gagal: entri hilang atau salah pintu terdeteksi", () => {
  assert.equal(adaDiPintu([], "/instansi/dalops", "instansi"), false);
  assert.equal(adaDiPintu([{rute: "/instansi/dalops", pintu: "bnpb"}], "/instansi/dalops", "instansi"), false);
});

/* ---------- GC-5 ---------- */
const pelanggaranTeks = teks => [/\baman\b/i.test(teks) && 'kata "aman"', /·/.test(teks) && 'pemisah titik tengah'].filter(Boolean);
const BERKAS_PAKET = ["public/inti/wilayah_bpbd.js", "public/inti/wilayah_bpbd.css", "public/lapor/cakupan.js", "public/banjir/cakupan.js", "public/gempa/cakupan.js", "public/kekeringan/cakupan.js"];
test("GC-5 berkas paket tanpa kata \"aman\" dan tanpa pemisah titik tengah", () => {
  assert.ok(existsSync(join(AKAR, "public/inti/wilayah_bpbd.js")) && existsSync(join(AKAR, "public/lapor/cakupan.js")), "berkas inti paket hilang");
  const salah = BERKAS_PAKET.filter(p => existsSync(join(AKAR, p))).flatMap(p => pelanggaranTeks(baca(p)).map(x => `${p}: ${x}`));
  assert.deepEqual(salah, [], `${salah.join("; ")}.\nAkibat: layar menjanjikan keadaan yang tak bisa dibuktikan (aturan "tidak pernah menulis aman") atau melanggar gaya pemilik.\nPerbaiki: tulis ulang dengan kalimat biasa atau koma.`);
});
test("GC-5 mode gagal: contoh buruk terdeteksi, kata mirip tidak", () => {
  assert.deepEqual(pelanggaranTeks("wilayah Aman"), ['kata "aman"']);
  assert.deepEqual(pelanggaranTeks("a · b"), ['pemisah titik tengah']);
  assert.deepEqual(pelanggaranTeks("keamanan dan pengaman"), []);
});

/* ---------- GC-6 (dirujuk, tidak digandakan: CW-04) ---------- */
test("GC-6 uji statis cabang BPBD Dalops ada di tests/bnpb/dalops_bpbd.test.mjs", () => {
  const p = "tests/bnpb/dalops_bpbd.test.mjs";
  assert.ok(existsSync(join(AKAR, p)), `${p} hilang.\nAkibat: tak ada yang menolak panggilan staf (/api/logbook, /api/meja/, /api/dalops/ ...) di mode BPBD.\nPerbaiki: pulihkan uji CW-04, jangan dihapus.`);
  assert.match(baca(p), /GC-6/);
});

/* ---------- GC-7 ---------- */
const jalurTakDilayani = (jalur, rute) => jalur.filter(j => !rute.some(([re]) => re.test(j)));
test("GC-7 tiap jalur HALAMAN_BPBD dilayani HTML_RUTE atau registri bencana", () => {
  const tak = jalurTakDilayani([...HALAMAN_BPBD.jalur, ...HALAMAN_BPBD.hanyaProv], HTML_RUTE);
  assert.deepEqual(tak, [], `Jalur izin BPBD tanpa penyaji: ${tak.join(", ")}.\nAkibat: BPBD diizinkan membuka halaman yang 404.\nPerbaiki: daftarkan di HTML_RUTE (src/gerbang_halaman.js) atau hapus dari HALAMAN_BPBD.`);
  assert.ok(HALAMAN_BPBD.bencana.length > 0, "pola bencana BPBD kosong; registri bencana tak terbaca");
});
test("GC-7 mode gagal: jalur tak dilayani terdeteksi", () => {
  assert.deepEqual(jalurTakDilayani(["/tidak-ada"], HTML_RUTE), ["/tidak-ada"]);
});
test("GC-7 Saham tidak ada di TAB_BPBD dan jalur BPBD", () => {
  assert.ok(!TAB_BPBD.includes("saham"), "saham ada di TAB_BPBD (src/gerbang_halaman.js). Akibat: tab saham tak relevan bagi BPBD.");
  assert.ok(![...HALAMAN_BPBD.jalur, ...HALAMAN_BPBD.hanyaProv].some(j => /saham/.test(j)), "jalur saham ada di HALAMAN_BPBD");
});
test("GC-7 index.html mengurangi TAB_SEMBUNYI dari daftar BPBD", () => {
  const h = baca("public/index.html");
  assert.match(h, /BPBD_TAB\.filter\(t\s*=>\s*!TAB_SEMBUNYI\.has\(t\)\)/, "tabIzin tak lagi mengurangi TAB_SEMBUNYI dari BPBD_TAB.\nAkibat: tab yang disembunyikan pemilik muncul lagi untuk BPBD.\nPerbaiki: pulihkan filter di tabIzin (public/index.html).");
  assert.match(h, /TB\s*=\s*TABS\.filter\(t\s*=>\s*IZ\s*\?\s*IZ\.includes/, "daftar tombol tab harus memakai IZ (tabIzin)");
});

/* ---------- D1 ---------- */
test("D1 kuki sesi_profil berjalur / dan penghapus Path lama dikirim", () => {
  assert.deepEqual(K.KUKI_PATH, ["/"], "KUKI_PATH harus tepat [\"/\"] (K7).\nAkibat: halaman peta tak menerima sesi profil, atau kuki bocor ke jalur sempit ganda.");
  assert.ok(K.KUKI_PATH_LAMA.length >= 1 && K.KUKI_PATH_LAMA.every(p => p !== "/"), "KUKI_PATH_LAMA harus memuat Path lama (bukan /) agar kuki lama terhapus");
  const k = kukiProfil("nilai", 60);
  for (const lama of K.KUKI_PATH_LAMA) assert.ok(k.some(c => c.includes(`Path=${lama};`) && c.includes("Max-Age=0")), `kukiProfil tak mengirim penghapus untuk Path ${lama}.
Akibat: kuki lama bertahan dan bentrok dengan kuki Path /.
Perbaiki: src/profil_sesi.js harus memetakan KUKI_PATH_LAMA ke Max-Age=0.`);
  assert.ok(k.some(c => c.includes("Path=/;") && !c.includes("Max-Age=0")), "kukiProfil tak menerbitkan kuki Path=/");
});
