/* Gerbang bundel Worker bisa mulai (pemilik 2 Des 2026, sesudah terbit gagal di langkah "Terbitkan ke Cloudflare").
   Kejadian: semua uji hijau, tetapi Cloudflare menolak versi baru dengan "Uncaught Error: Top-level await in module is unsettled".
   Penyebabnya import("./bnpb.js") dinamis di src/lapor_risiko.js: uji memuat src/** lewat Node atau Miniflare per berkas, jadi
   tidak pernah menjalankan BUNDEL esbuild yang benar-benar diunggah wrangler. informasi_jenis.js memakai await tingkat atas,
   sehingga inisialisasi modul di bundel menjadi async dan impor dinamis yang melingkar ke worker.js menunggu selamanya.
   Gerbang ini membangun bundel persis seperti terbit (wrangler deploy --dry-run) lalu menyalakannya di workerd (Miniflare)
   dengan tanggal dan bendera kompatibilitas dari wrangler.jsonc. Jawaban HTTP apa pun (termasuk 503 karena D1 kosong) = lulus;
   runtime gagal mulai = merah. */
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, mkdtempSync, rmSync, existsSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

const ROOT = fileURLToPath(new URL('../../', import.meta.url))
const BIN = join(ROOT, 'node_modules', 'wrangler', 'bin', 'wrangler.js')
const MF = join(ROOT, 'node_modules', 'miniflare', 'dist', 'src', 'index.js')
const ada = existsSync(BIN) && existsSync(MF)

/* tanggal dan bendera kompatibilitas dari wrangler.jsonc (komentar // dibuang dulu) */
export function kompat(teks) {
  const t = teks.replace(/^\s*\/\/.*$/gm, '')
  const tgl = /"compatibility_date"\s*:\s*"([^"]+)"/.exec(t)?.[1]
  const fl = /"compatibility_flags"\s*:\s*\[([^\]]*)\]/.exec(t)?.[1]
  return { compatibilityDate: tgl, compatibilityFlags: fl ? [...fl.matchAll(/"([^"]+)"/g)].map(m => m[1]) : [] }
}

test('kompat membaca tanggal dan bendera wrangler.jsonc', () => {
  assert.deepEqual(kompat('{\n  // x\n  "compatibility_date": "2026-10-01",\n  "compatibility_flags": ["nodejs_compat", "a"]\n}'),
    { compatibilityDate: '2026-10-01', compatibilityFlags: ['nodejs_compat', 'a'] })
  assert.ok(kompat(readFileSync(join(ROOT, 'wrangler.jsonc'), 'utf8')).compatibilityDate, 'wrangler.jsonc tanpa compatibility_date: gerbang buta')
})

/* Bundel rusak gagal mulai setiap kali; workerd di Windows yang berebut CPU dengan uji:warga gagal sesekali (12 Des 2026, push ditolak,
   bundel yang sama lolos saat dijalankan sendiri). Jadi coba sampai 3 kali, dan merah bila ketiganya gagal. */
export async function nyalakan(Miniflare, opsi, kali = 3) {
  let galat
  for (let i = 0; i < kali; i++) {
    const mf = new Miniflare(opsi)
    try {
      await mf.ready
      const r = await mf.dispatchFetch('http://gerbang.lokal/api/status')
      await r.arrayBuffer()
      return { status: r.status }
    } catch (e) { galat = e || new Error('gagal tanpa pesan') } finally { await mf.dispose().catch(() => {}) }
  }
  return { galat }
}

test('bundel yang modulnya gagal mulai tetap merah sesudah semua percobaan', { skip: !ada && !process.env.CI && 'wrangler/miniflare belum terpasang (npm ci)', timeout: 300000 }, async () => {
  const { Miniflare } = await import(pathToFileURL(MF).href)
  const opsi = skrip => ({ modules: true, script: skrip, compatibilityDate: '2026-01-01' })
  const ekspor = 'export default { fetch() { return new Response("ok") } }'
  assert.ok((await nyalakan(Miniflare, opsi(`await new Promise(() => {});\n${ekspor}`))).galat, 'await tingkat atas yang tak selesai harus ditolak')
  assert.equal((await nyalakan(Miniflare, opsi(ekspor))).status, 200)
})

/* CI wajib menjalankannya; di mesin tanpa dependensi terpasang dilewati dengan alasan jelas */
test('bundel wrangler (dry-run) menyala di workerd tanpa galat mulai', { skip: !ada && !process.env.CI && 'wrangler/miniflare belum terpasang (npm ci)', timeout: 600000 }, async () => {
  assert.ok(ada, 'CI tanpa wrangler/miniflare: gerbang buta')
  const keluar = mkdtempSync(join(tmpdir(), 'bundel-mulai-'))
  try {
    try {
      execFileSync(process.execPath, [BIN, 'deploy', '--dry-run', '--outdir', keluar], { cwd: ROOT, stdio: 'pipe', maxBuffer: 1 << 28, env: { ...process.env, WRANGLER_SEND_METRICS: 'false' } })
    } catch (e) { assert.fail(`wrangler deploy --dry-run gagal membangun bundel:\n${String(e.stderr || e.stdout || e.message).slice(-2000)}`) }
    const skrip = join(keluar, 'worker.js')
    assert.ok(existsSync(skrip), 'bundel worker.js tidak terbentuk')
    const { Miniflare, supportedCompatibilityDate } = await import(pathToFileURL(MF).href)
    const k = kompat(readFileSync(join(ROOT, 'wrangler.jsonc'), 'utf8'))
    /* workerd lokal bisa lebih tua dari tanggal wrangler.jsonc: pakai yang lebih awal dari keduanya (perilaku mulai modul tidak bergantung tanggal) */
    if (supportedCompatibilityDate && k.compatibilityDate > supportedCompatibilityDate) k.compatibilityDate = supportedCompatibilityDate
    const g = await nyalakan(Miniflare, { modules: true, scriptPath: skrip, ...k, d1Databases: ['DB'], r2Buckets: ['MEDIA'] })
    if (g.galat) assert.fail(`Worker hasil bundel gagal mulai di workerd (Cloudflare akan menolak terbit): ${String(g.galat?.message || g.galat).slice(0, 400)}. Cari await tingkat atas atau import() dinamis yang melingkar ke src/worker.js.`)
    assert.ok(g.status >= 200 && g.status < 600, `jawaban tidak sah ${g.status}`)
  } finally { rmSync(keluar, { recursive: true, force: true }) }
})
