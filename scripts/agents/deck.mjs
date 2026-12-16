#!/usr/bin/env node
// Satu pintu membangun deck BNPB dari harness mana pun (Claude, T3 Code, Codex, OpenCode, Antigravity, Kiro), Windows atau Mac.
// Resep lengkap: docs/pedoman-deck/RESEP-DECK.md. Mesinnya tetap skill ppt-konsultan; berkas ini hanya menyamakan cara memanggilnya.
//   npm run deck -- mulai <nama> [proyek-acuan]   salin pola proyek acuan jadi assets/proyek-<nama>
//   npm run deck -- bangun <nama>                 diagram, spek, deck.py: PPTX + PDF di proyek-<nama>/keluaran
//   npm run deck -- periksa <berkas.pptx> [--tanggal YYYY-MM-DD]   aturan pemilik untuk PPTX apa pun
//   npm run deck -- serah <nama> [rapor.md]       pemeriksa serah terima mesin
import {cpSync, existsSync, readdirSync, readFileSync, renameSync, statSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {homedir} from "node:os";
import path from "node:path";
import {fileURLToPath} from "node:url";

const WIN = process.platform === "win32";
export const ACUAN = "proyek-inpres11-nasional-041226";   // pola paparan terbaru yang disetujui pemilik (masterpiece 4 Des 2026)
export const MESIN = process.env.DECK_MESIN || path.join(homedir(), ".claude/skills/ppt-konsultan/bnpb");
// Hasil bangun proyek acuan tidak ikut tersalin: diagram, deck, dan cadangan harus lahir dari isi yang baru.
// Diagram dikenali dari id di gambar.html; gambar g-* lain (misalnya g-kris.png) tidak digambar ulang, jadi ikut tersalin.
export const ikut = (rel, html = "") => {
  if (/(^|[\\/])(keluaran|__pycache__|ss|qa)([\\/]|$)|\.bak|_siap\.html$|rapor\.md$/.test(rel)) return false;
  const id = (rel.match(/^foto[\\/](.+)\.png$/) || [])[1];
  return !(id && html.includes(`id="${id}"`));
};
export const namaSah = n => /^[a-z0-9][a-z0-9-]*$/.test(n || "");

const henti = p => { console.error(p); process.exit(1); };
const proyek = n => path.join(MESIN, "assets", n.startsWith("proyek-") ? n : `proyek-${n}`);
const terbaru = (dir, pola) => !existsSync(dir) ? null : readdirSync(dir).filter(f => pola.test(f)).map(f => path.join(dir, f))
  .sort((a, b) => statSync(b).mtimeMs - statSync(a).mtimeMs)[0] || null;

function jalan(perintah, arg, cwd) {
  const venv = path.join(MESIN, ".venv", WIN ? "Scripts" : "bin");
  const env = {...process.env, PYTHONUTF8: "1"};
  const kunci = Object.keys(env).find(k => k.toUpperCase() === "PATH") || "PATH";
  env[kunci] = venv + path.delimiter + env[kunci];
  const kantor = "C:/Program Files/LibreOffice/program/soffice.exe";
  if (WIN && !env.SOFFICE && existsSync(kantor)) env.SOFFICE = kantor;
  const r = spawnSync(perintah === "python" ? path.join(venv, WIN ? "python.exe" : "python") : perintah, arg, {cwd, env, stdio: "inherit"});
  if (r.error) henti(`Gagal menjalankan ${perintah}: ${r.error.message}`);
  return r.status ?? 1;
}
const wajib = (...a) => { const k = jalan(...a); if (k) process.exit(k); };

function utama([aksi, sasaran, ...sisa]) {
  if (!existsSync(path.join(MESIN, "scripts/deck.py"))) henti(`Mesin deck tidak ditemukan di ${MESIN}. Jangan merakit deck dengan cara lain; kabari pemilik.`);
  if (aksi === "periksa") {
    if (!sasaran || !existsSync(sasaran)) henti(`Berkas tidak ada: ${sasaran}`);
    return jalan("python", [path.join(MESIN, "scripts/aturan_slide.py"), path.resolve(sasaran), ...sisa], MESIN);
  }
  if (!["mulai", "bangun", "serah"].includes(aksi)) henti("Pakai: npm run deck -- mulai|bangun|serah <nama>, atau periksa <berkas.pptx>. Resep: docs/pedoman-deck/RESEP-DECK.md");
  if (!namaSah(sasaran)) henti("Nama proyek: huruf kecil, angka, dan tanda hubung, misalnya respon-bencana-151226");
  const akar = proyek(sasaran);
  if (aksi === "mulai") {
    const asal = proyek(sisa[0] || ACUAN);
    if (existsSync(akar)) henti(`${akar} sudah ada; lanjutkan di situ, jangan ditimpa.`);
    if (!existsSync(asal)) henti(`Proyek acuan tidak ada: ${asal}`);
    const sumber = path.join(asal, "gambar/gambar.html"), html = existsSync(sumber) ? readFileSync(sumber, "utf8") : "";
    cpSync(asal, akar, {recursive: true, filter: s => ikut(path.relative(asal, s), html)});
    const lama = terbaru(path.join(akar, "spek"), /\.json$/);
    if (lama) renameSync(lama, lama + ".bak-acuan");   // supaya "bangun" tidak pernah memakai spek deck acuan
    console.log(`Proyek siap: ${akar}\nUbah semua isi, nama berkas, sumber, dan tanggal di spek/bangun_spek.py dan gambar/; yang dipertahankan hanya polanya.\nSpek ditulis ke spek/${sasaran.replace(/^proyek-/, "")}.json, lalu: npm run deck -- bangun ${sasaran}`);
    return 0;
  }
  if (aksi === "bangun") {
    const pembuat = terbaru(path.join(akar, "gambar"), /^bangun_.*\.py$/);
    if (pembuat) wajib("python", [pembuat], path.dirname(pembuat));
    if (existsSync(path.join(akar, "gambar/gambar.mjs"))) wajib(process.execPath, ["gambar.mjs"], path.join(akar, "gambar"));
    if (existsSync(path.join(akar, "spek/bangun_spek.py"))) wajib("python", [path.join(akar, "spek/bangun_spek.py")], MESIN);
    const spek = terbaru(path.join(akar, "spek"), /\.json$/);
    if (!spek) henti(`Tidak ada spek JSON di ${path.join(akar, "spek")}`);
    wajib("python", ["scripts/deck.py", spek, "--pdf", "--akar", akar], MESIN);
  }
  const deck = terbaru(path.join(akar, "keluaran"), /^(?!~\$)(?!.*\.gagal\.).*\.pptx$/);
  if (!deck) henti("Belum ada PPTX yang lolos di folder keluaran.");
  // Sentuhan akhir pemilik di deck acuan (slide pesan tepi ke tepi, logo KRIS 1,3x) ada di luar deck.py; tanpa ini hasilnya beda.
  const rapikan = path.join(akar, "spek/rapikan.py");
  if (aksi === "bangun" && existsSync(rapikan)) wajib("python", [rapikan, deck], MESIN);
  console.log(`Deck: ${deck}`);
  if (aksi === "bangun") return jalan("python", ["scripts/aturan_slide.py", deck], MESIN);
  return jalan("python", ["scripts/periksa.py", "--serah", deck, "--akar", akar, ...(sisa[0] ? ["--rapor", path.resolve(sisa[0])] : [])], MESIN);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exit(utama(process.argv.slice(2)));
