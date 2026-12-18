/* Uji worker di CI dengan satu ulangan sempit untuk crash runtime (21 Nov 2026: empat run terbit berturut-turut gagal karena workerd di
   runner GitHub mati di tengah berkas, lalu uji sesudahnya "fetch failed" atau "poisoned stub"; berkas yang sama lulus di lokal).
   Tiap berkas jalan sendiri, berurutan (sama dengan node --test --test-concurrency=1, yang juga memberi tiap berkas prosesnya sendiri).
   Berkas yang gagal diulang SEKALI hanya bila SETIAP kegagalannya bersidik crash runtime (SIDIK) atau rantai lanjutannya ("gagal lebih
   dulu"); satu saja kegagalan asersi = gagal tanpa ulangan. Ulangan yang gagal lagi = gagal. Tidak ada uji yang dilewati.
   Shard (18 Des 2026): UJI_SHARD="i/n" (i = 1..n) membagi daftar berkas ke n bagian tanpa tumpang tindih dan tanpa sisa; tiap bagian dijalankan
   job CI sendiri (mesin terpisah, jadi miniflare/D1 lokal tidak berbagi apa pun). Pembagian deterministik: berkas diurut dari yang terbesar
   (tebakan waktu uji), lalu masing-masing masuk ke bagian yang kini paling ringan. Tanpa UJI_SHARD semua berkas jalan seperti biasa (pre-push).
   Pakai: node scripts/agents/uji_ulang.mjs tests/warga/*.test.mjs */
import {spawnSync} from "node:child_process";
import {statSync} from "node:fs";
import {pathToFileURL} from "node:url";

/* Bagian ke-i (1..n) dari daftar berkas. Gabungan semua bagian = daftar utuh, tiap berkas tepat satu bagian. ukur(f) -> bobot. */
export function bagi(berkas, i, n, ukur = f => { try { return statSync(f).size; } catch { return 0; } }) {
  if (!Number.isInteger(n) || n < 1 || !Number.isInteger(i) || i < 1 || i > n) throw new Error(`UJI_SHARD tidak sah: ${i}/${n}`);
  const urut = [...new Set(berkas)].map(f => [f, ukur(f)]).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1));
  const beban = Array(n).fill(0), isi = Array.from({length: n}, () => []);
  for (const [f, w] of urut) { const k = beban.indexOf(Math.min(...beban)); beban[k] += w + 1; isi[k].push(f); }
  return isi[i - 1].sort();
}

const SIDIK = [/fetch failed/, /poisoned stub/i, /ECONNREFUSED|ECONNRESET|socket hang up|other side closed/, /workerd/i];
const RANTAI = /gagal lebih dulu/;

/* TAP satu berkas -> daftar kegagalan {err, infra}. Induk yang gagal karena anaknya dilewati; anaknya sudah dihitung. */
export function kegagalan(tap) {
  const hasil = [], baris = tap.split("\n");
  for (let i = 0; i < baris.length; i++) {
    if (!/^\s*not ok \d+ - /.test(baris[i])) continue;
    let blok = ""; for (let j = i + 1; j < baris.length && !/^\s*(not )?ok \d+ - /.test(baris[j]); j++) blok += baris[j] + "\n";
    if (/failureType: 'subtestsFailed'/.test(blok)) continue;
    const err = (blok.match(/^\s*error: (.*)$/m) || [])[1] || "";
    hasil.push({err, infra: SIDIK.some(r => r.test(blok)) || RANTAI.test(err)});
  }
  return hasil;
}

function satu(f) {
  const r = spawnSync(process.execPath, ["--test", "--test-reporter=tap", f], {encoding: "utf8", maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "inherit"]});
  return {kode: r.status ?? 1, tap: r.stdout || ""};
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  let gagal = 0, diulang = 0, berkas = process.argv.slice(2);
  const sh = process.env.UJI_SHARD;
  if (sh) {
    const m = sh.match(/^(\d+)\/(\d+)$/); if (!m) { console.error(`uji_ulang: UJI_SHARD harus i/n, bukan "${sh}"`); process.exit(2); }
    const semua = berkas.length; berkas = bagi(berkas, Number(m[1]), Number(m[2]));
    console.error(`uji_ulang: shard ${sh}: ${berkas.length} dari ${semua} berkas.`);
    if (!berkas.length) { console.error("uji_ulang: shard kosong; ada yang salah dengan daftar berkas."); process.exit(2); }
  }
  for (const f of berkas) {
    let r = satu(f); process.stdout.write(r.tap);
    if (r.kode === 0) continue;
    const k = kegagalan(r.tap), asersi = k.filter(x => !x.infra);
    if (k.length && !asersi.length) {
      diulang++; console.error(`uji_ulang: ${f}: ${k.length} kegagalan bersidik crash runtime; diulang sekali.`);
      r = satu(f); process.stdout.write(r.tap);
      if (r.kode === 0) { console.error(`uji_ulang: ${f}: ulangan lulus.`); continue; }
    }
    gagal++; console.error(`uji_ulang: ${f} GAGAL${asersi.length ? ` (${asersi.length} kegagalan asersi, tidak diulang)` : ""}.`);
  }
  console.error(`uji_ulang: ${gagal} berkas gagal, ${diulang} berkas diulang karena crash runtime.`);
  process.exit(gagal ? 1 : 0);
}
