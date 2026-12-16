// Gerbang Misi Udara (paket data/kajian-bnpb/misi-udara/, tiket MU-07 dan MU-09).
// 1. Self-check Python hijau (batas bersumber, belokan, data basi, pola, daya tahan).
// 2. Kelayakan terbang: hasil Python = hasil JS (public/operasi_peta.js kelayakan) pada kasus bersama (satu rumus, ALGORITMA 7).
// 3. Tanpa kata "aman" di templat dan batas; tanpa keluaran di public/; misi kunjungan tidak ke dalam repo.
import {test} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync, statSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {join} from "node:path";
import {fileURLToPath} from "node:url";

const AKAR = fileURLToPath(new URL("../../", import.meta.url));
const py = (...a) => spawnSync("python3", ["-I", ...a], {cwd: AKAR, encoding: "utf-8"});

test("self-check misi_udara.py dan zona_terbang.py hijau", () => {
  for (const [berkas, kata] of [["scripts/umum/misi_udara.py", "lulus"], ["scripts/umum/zona_terbang.py", "hijau"]]) {
    const r = py(berkas, "uji");
    assert.equal(r.status, 0, r.stderr + r.stdout);
    assert.match(r.stdout, new RegExp(kata));
  }
});

// bentuk fungsi kelayakan(b) dari operasi_peta.js tanpa menjalankan seluruh layar (IIFE peramban)
function kelayakanJS() {
  const src = readFileSync(join(AKAR, "public/operasi_peta.js"), "utf-8");
  const i = src.indexOf("function kelayakan(b) {");
  assert.ok(i > 0, "fungsi kelayakan(b) tidak ketemu di public/operasi_peta.js");
  let d = 0, j = src.indexOf("{", i);
  for (let k = j; k < src.length; k++) {
    if (src[k] === "{") d++;
    else if (src[k] === "}" && --d === 0) { j = k + 1; break; }
  }
  const baki = Number(/const METAR_BASI_JAM = (\d+)/.exec(src)[1]);
  const km = (a, b, c, e) => { const r = x => x * Math.PI / 180; const p = Math.sin(r(c - a) / 2) ** 2 + Math.cos(r(a)) * Math.cos(r(c)) * Math.sin(r(e - b) / 2) ** 2; return 2 * 6371.0088 * Math.asin(Math.sqrt(p)); };
  return {kod: src.slice(i, j), baki, km};
}

test("kelayakan terbang: Python sama dengan JS pada kasus bersama", () => {
  const kb = JSON.parse(readFileSync(join(AKAR, "tests/agen/fixtures/misi_kelayakan.json"), "utf-8"));
  const {kod, baki, km} = kelayakanJS();
  const sekarang = Date.parse(kb.kini);
  const Tgl = {now: () => sekarang, parse: Date.parse};
  const hasilJS = kb.kasus.map(c => {
    const OP = {vis: null, metar: c.stasiun.map(m => ({icao: m.icao, lat: m.lat, lon: m.lon, vis_m: m.vis_m, wx: m.wx, waktu: m.waktu, raw: `METAR ${m.icao} 011030Z 120${String(m.kt).padStart(2, "0")}KT ${m.vis_m}`}))};
    const fn = new Function("OP", "km", "jamWIB", "METAR_BASI_JAM", "Date", `${kod}; return kelayakan;`);
    const k = fn(OP, km, ms => String(ms), baki, Tgl)(kb.base).kelas;
    return k === "?" ? "tidak ada data" : k;
  });
  const r = py("scripts/umum/zona_terbang.py", "kelayakan-kasus", "tests/agen/fixtures/misi_kelayakan.json");
  assert.equal(r.status, 0, r.stderr);
  const hasilPy = JSON.parse(r.stdout);
  assert.deepEqual(hasilPy, hasilJS);
  assert.deepEqual(hasilPy, kb.kasus.map(c => c.harapan));
});

test("templat dan batas terbang tanpa kata 'aman'", () => {
  for (const f of ["scripts/umum/misi_templat.json", "scripts/umum/batas_terbang.json"]) {
    assert.doesNotMatch(readFileSync(join(AKAR, f), "utf-8"), /\baman\b/i, f);
  }
});

test("keluaran tidak ke public/ dan kunjungan tidak ke dalam repo", () => {
  const dasar = ["scripts/umum/misi_udara.py", "buat", "--bencana", "banjir", "--base", "WIMK|Lanud|3.5|98.6", "--titik", "A|2.7949, 97.8966|darat=5", "--tanpa-citra"];
  for (const [misi, keluar, pesan] of [["dropping", "public/data/misi-uji", /public/], ["kunjungan", "data/misi-uji", /repo/]]) {
    const r = py(...dasar, "--misi", misi, "--keluar", keluar);
    assert.equal(r.status, 2, r.stdout + r.stderr);
    assert.match(r.stderr, pesan);
  }
  // tidak ada berkas flight plan nyasar di public/
  const cari = d => readdirSync(d).flatMap(n => { const p = join(d, n); return statSync(p).isDirectory() ? cari(p) : /^Flight Plan /i.test(n) ? [p] : []; });
  assert.deepEqual(cari(join(AKAR, "public")), []);
});
