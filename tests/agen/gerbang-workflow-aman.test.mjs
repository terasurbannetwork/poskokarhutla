/* Gerbang keamanan workflow GitHub Actions (aturan pemilik via AGENTS.md §3.4 "aturan masuk gerbang";
   disaring dari skill github-actions-advanced §Security Hardening, 2 Des 2026).
   Dipindai: .github/workflows/*.yml (tanpa salinan " 2."). Pemindaian teks per baris, tanpa pustaka YAML.

   Enam aturan (1-5 di bawah, 6 menyusul):
   1. INJEKSI (mutlak, daftar tampung hanya sementara): ekspresi ${{ }} berisi data yang bisa dikendalikan orang luar
      (judul/isi issue dan PR, nama cabang, pesan commit, ...) tidak boleh ada langsung di blok `run:` atau `script:`.
      Akibat: penyerang menyuntikkan perintah shell lewat judul PR. Perbaiki: pindahkan ke `env:` lalu pakai "$VAR".
   2. PULL_REQUEST_TARGET (mutlak): tidak boleh memeriksa (checkout) kode head dari PR luar; token berhak tulis + kode asing = pengambilalihan.
   3. PERMISSIONS (ratchet): `permissions:` dinyatakan di tingkat workflow atau di setiap job (hak minimal).
   4. CONCURRENCY (ratchet): workflow/job yang `git push` meng-commit JSON ke repo wajib punya `concurrency:` agar dua jalan tak saling timpa.
   5. PIN SHA (ratchet per berkas): action pihak ketiga (bukan actions/*, github/*) dipakai dengan tag/branch, bukan SHA 40 karakter.

   6. MASUKAN (ratchet, BUKAN mutlak): `${{ inputs.x }}` atau `${{ github.event.inputs.x }}` langsung di run:/script:. Hanya pemegang hak tulis
      yang bisa memicu workflow_dispatch, jadi risikonya rendah dan memaksa mutlak akan memerahkan puluhan workflow lama; tetapi input teks bebas
      tetap pola injeksi dan pilihan (choice)/boolean pun lebih rapi lewat env:. Kode baru wajib lewat env:, yang lama menyusut.
   Daftar sisa: fixtures/workflow-aman-sisa.json
     { "sisa": {"<aturan>|<berkas>": jumlah}, "injeksi_tampung": {"<berkas>": jumlah} }
   Hanya boleh menyusut. Menurunkan: perbaiki workflow-nya (wilayah mekanik-mesin), lalu kurangi/hapus entri yang dilaporkan "BASI"/"TURUN".
   Perintis: ISI_DAFTAR=1 hanya menulis bila JSON belum ada. Entri "injeksi_tampung" adalah utang yang harus dilunasi, bukan izin. */
import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { berkas, baca, banding } from './fixtures/ratchet.mjs'

const TAK_TEPERCAYA = [
  /github\.event\.issue\.(title|body)/, /github\.event\.pull_request\.(title|body|head\.ref|head\.label)/,
  /github\.event\.comment\.body/, /github\.event\.review\.body/, /github\.event\.review_comment\.body/,
  /github\.event\.head_commit\.(message|author\.name|author\.email)/, /github\.event\.commits/, /github\.event\.pages/,
  /github\.head_ref/, /github\.event\.discussion\.(title|body)/,
  /github\.event\.workflow_run\.(head_branch|head_commit\.)/, /github\.event\.pull_request\.head\.repo\./,
]
/* Masukan workflow_dispatch: hanya pemegang hak tulis yang bisa mengisinya, jadi risikonya rendah dan BUKAN mutlak; tetap pola injeksi bila teks bebas. */
const MASUKAN = /^\s*(?:github\.event\.inputs|inputs)\.[\w-]+\s*$/
const EKSPR = /\$\{\{([\s\S]*?)\}\}/g

const indentasi = (s) => s.length - s.trimStart().length
const kosongAtauKomentar = (s) => /^\s*(#.*)?$/.test(s)
const tanpaKomentar = (s) => s.replace(/(^|\s)#.*$/, '$1')

/** Baris-baris yang berada di dalam nilai `run:`/`script:` (satu baris atau blok | >). Mengembalikan [{no, teks}]. */
export function barisSkrip(yaml) {
  const baris = yaml.split(/\r?\n/)
  const hasil = []
  for (let i = 0; i < baris.length; i++) {
    const m = baris[i].match(/^(\s*(?:-\s+)?)(run|script):\s*(.*)$/)
    if (!m) continue
    const dasar = m[1].length                       /* kolom kunci; blok berakhir saat indentasi <= kolom ini */
    const nilai = m[3]
    if (/^[|>][+-]?\d*\s*(#.*)?$/.test(nilai)) {
      for (let j = i + 1; j < baris.length; j++) {
        if (!kosongAtauKomentar(baris[j]) && indentasi(baris[j]) < dasar + 1) break
        hasil.push({ no: j + 1, teks: baris[j] })
        i = j
      }
    } else hasil.push({ no: i + 1, teks: nilai })
  }
  return hasil
}

/** Pelanggaran injeksi: [{no, ekspresi}] */
export function injeksi(yaml) {
  const out = []
  for (const { no, teks } of barisSkrip(yaml)) {
    for (const e of teks.matchAll(EKSPR)) if (TAK_TEPERCAYA.some((r) => r.test(e[1]))) out.push({ no, ekspresi: e[0].trim() })
  }
  return out
}

/** Jumlah `${{ inputs.x }}` / `${{ github.event.inputs.x }}` langsung di run:/script: (ratchet, bukan mutlak). */
export function masukanLangsung(yaml) {
  let n = 0
  for (const { teks } of barisSkrip(yaml)) for (const e of teks.matchAll(EKSPR)) if (MASUKAN.test(e[1])) n++
  return n
}

/** pull_request_target + checkout kode head PR. Mengembalikan nomor baris pelanggar. */
export function prTargetBahaya(yaml) {
  const baris = yaml.split(/\r?\n/).map(tanpaKomentar)
  if (!baris.some((l) => /(^|[\s\[,:-])pull_request_target\b/.test(l))) return []
  const out = []
  baris.forEach((l, i) => { if (/\b(ref|repository):.*(github\.event\.pull_request\.head|github\.head_ref|refs\/pull\/|github\.event\.number)/.test(l)) out.push(i + 1) })
  return out
}

/** Pecah workflow jadi bagian atas (di luar jobs) dan job-job (kunci indentasi 2 di bawah `jobs:`). */
function urai(yaml) {
  const baris = yaml.split(/\r?\n/)
  const atas = []
  const jobs = []
  let diJobs = false
  let sekarang = null
  baris.forEach((l, i) => {
    if (kosongAtauKomentar(l)) { (sekarang ? sekarang.baris : atas).push({ no: i + 1, teks: l }); return }
    if (/^jobs:\s*$/.test(l)) { diJobs = true; sekarang = null; return }
    if (diJobs && /^\S/.test(l)) { diJobs = false; sekarang = null }
    if (diJobs) {
      const m = l.match(/^ {2}([\w-]+):\s*$/)
      if (m) { sekarang = { nama: m[1], baris: [] }; jobs.push(sekarang); return }
      sekarang?.baris.push({ no: i + 1, teks: l })
    } else atas.push({ no: i + 1, teks: l })
  })
  return { atas, jobs }
}
const punyaKunci = (daftar, kunci, indent) => daftar.some((b) => !/^\s*#/.test(b.teks) && indentasi(b.teks) === indent && new RegExp(`^${kunci}:`).test(b.teks.trimStart()))
const dorong = (daftar) => daftar.some((b) => !/^\s*#/.test(b.teks) && /\bgit\s+(?:-\S+\s+\S+\s+)*push\b/.test(tanpaKomentar(b.teks)))

/** Jumlah pelanggaran permissions: 1 bila tak ada di tingkat workflow DAN ada job tanpa permissions. */
export function tanpaPermissions(yaml) {
  const { atas, jobs } = urai(yaml)
  if (punyaKunci(atas, 'permissions', 0)) return 0
  return jobs.some((j) => !punyaKunci(j.baris, 'permissions', 4)) || !jobs.length ? 1 : 0
}
/** Jumlah job/workflow yang git push tanpa concurrency (tingkat workflow menutupi semuanya). */
export function dorongTanpaConcurrency(yaml) {
  const { atas, jobs } = urai(yaml)
  if (punyaKunci(atas, 'concurrency', 0)) return 0
  const semua = [...atas, ...jobs.flatMap((j) => j.baris)]
  if (!dorong(semua) && !jobs.some((j) => dorong(j.baris))) return 0
  return jobs.filter((j) => dorong(j.baris) && !punyaKunci(j.baris, 'concurrency', 4)).length || (dorong(atas) ? 1 : 0)
}
/** Jumlah `uses:` pihak ketiga yang tidak di-pin ke SHA 40 karakter. */
export function belumDipin(yaml) {
  let n = 0
  for (const l of yaml.split(/\r?\n/)) {
    const m = tanpaKomentar(l).match(/^\s*(?:-\s+)?uses:\s*['"]?([^'"\s]+)/)
    if (!m) continue
    const u = m[1]
    if (u.startsWith('./') || u.startsWith('docker://')) continue
    const [nama, ref = ''] = u.split('@')
    if (/^(actions|github)\//.test(nama)) continue
    if (!/^[0-9a-f]{40}$/.test(ref)) n++
  }
  return n
}

const WORKFLOW = () => berkas('.github/workflows', /\.ya?ml$/)

export function ukurSemua() {
  const sisa = {}
  const tampung = {}
  const mutlak = []
  for (const f of WORKFLOW()) {
    const y = baca(f)
    const nama = f.split('/').pop()
    const inj = injeksi(y)
    if (inj.length) tampung[nama] = inj.length
    for (const no of prTargetBahaya(y)) mutlak.push(`PR_TARGET ${f}:${no}: pull_request_target memeriksa kode head PR luar | perbaiki: jangan checkout ref head PR, atau pakai pull_request biasa`)
    const p = tanpaPermissions(y); if (p) sisa[`permissions|${nama}`] = p
    const c = dorongTanpaConcurrency(y); if (c) sisa[`concurrency|${nama}`] = c
    const s = belumDipin(y); if (s) sisa[`pin|${nama}`] = s
    const q = masukanLangsung(y); if (q) sisa[`masukan|${nama}`] = q
  }
  return { sisa, tampung, mutlak }
}

function muat(ukur) {
  const u = new URL('./fixtures/workflow-aman-sisa.json', import.meta.url)
  if (!fs.existsSync(u) && process.env.ISI_DAFTAR === '1') fs.writeFileSync(u, JSON.stringify({ sisa: ukur.sisa, injeksi_tampung: ukur.tampung }, null, 1) + '\n')
  return JSON.parse(fs.readFileSync(u, 'utf8'))
}

test('pull_request_target tidak memeriksa kode head PR (mutlak)', () => {
  const { mutlak } = ukurSemua()
  assert.deepEqual(mutlak, [], `\n${mutlak.join('\n')}\n(akibat: kode penyerang jalan dengan token berhak tulis)`)
})

test('injeksi skrip: tanpa data luar di run:/script: (mutlak; tampungan hanya menyusut)', () => {
  const ukur = ukurSemua()
  const daftar = muat(ukur).injeksi_tampung || {}
  const rinci = []
  for (const f of WORKFLOW()) for (const v of injeksi(baca(f))) rinci.push(`  ${f}:${v.no} ${v.ekspresi}`)
  const m = banding(ukur.tampung, daftar)
  assert.deepEqual(m, [], `\n${m.join('\n')}\nRincian:\n${rinci.join('\n')}\n` +
    'Akibat: judul/isi/nama cabang buatan penyerang menjadi perintah shell. Perbaiki: env: NAMA: ${{ ... }} lalu "$NAMA" di skrip. ' +
    '(tampungan fixtures/workflow-aman-sisa.json "injeksi_tampung" hanya utang sementara)')
})

test('permissions, concurrency saat push, pin SHA, dan masukan langsung tidak bertambah (ratchet)', () => {
  const ukur = ukurSemua()
  const m = banding(ukur.sisa, muat(ukur).sisa)
  assert.deepEqual(m, [],
    `\n${m.join('\n')}\n(daftar: tests/agen/fixtures/workflow-aman-sisa.json; hanya boleh menyusut. ` +
    'permissions: tambah `permissions: contents: read` (write hanya job yang perlu). ' +
    'concurrency: tambah `concurrency: {group: <nama>, cancel-in-progress: false}` pada workflow yang git push. ' +
    'pin: ganti @tag dengan @<sha 40 karakter> # tag. masukan: env: X: ${{ inputs.x }} lalu "$X" di skrip)')
})

test('pemeriksa: jahat tertangkap, sah lolos', () => {
  const jahat = 'jobs:\n  a:\n    runs-on: x\n    steps:\n      - run: |\n          echo "${{ github.event.pull_request.title }}"\n'
  assert.equal(injeksi(jahat).length, 1, 'injeksi blok run harus tertangkap')
  assert.equal(injeksi('jobs:\n  a:\n    steps:\n      - run: echo ${{ github.head_ref }}\n').length, 1, 'injeksi run satu baris')
  assert.equal(injeksi('jobs:\n  a:\n    steps:\n      - uses: actions/github-script@v7\n        with:\n          script: |\n            console.log("${{ github.event.issue.body }}")\n').length, 1, 'injeksi script')
  const sah = 'jobs:\n  a:\n    steps:\n      - name: x\n        env:\n          J: ${{ github.event.pull_request.title }}\n        run: |\n          echo "$J"\n          echo "${{ github.event_name }}"\n'
  assert.equal(injeksi(sah).length, 0, 'lewat env dan event_name harus lolos')
  assert.equal(prTargetBahaya('on:\n  pull_request_target:\njobs:\n  a:\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n').length, 1)
  assert.equal(prTargetBahaya('on:\n  pull_request:\njobs:\n  a:\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n').length, 0)
  assert.equal(tanpaPermissions('on: x\njobs:\n  a:\n    runs-on: y\n    steps: []\n'), 1)
  assert.equal(tanpaPermissions('on: x\npermissions:\n  contents: read\njobs:\n  a:\n    runs-on: y\n'), 0)
  assert.equal(tanpaPermissions('on: x\njobs:\n  a:\n    permissions:\n      contents: read\n    runs-on: y\n'), 0)
  assert.equal(tanpaPermissions('on: x\njobs:\n  a:\n    permissions: {}\n    runs-on: y\n  b:\n    runs-on: y\n'), 1, 'satu job tanpa permissions')
  const dorongSaja = 'on: x\njobs:\n  a:\n    runs-on: y\n    steps:\n      - run: |\n          git commit -m x\n          git push\n'
  assert.equal(dorongTanpaConcurrency(dorongSaja), 1)
  assert.equal(dorongTanpaConcurrency('concurrency:\n  group: g\n' + dorongSaja), 0)
  assert.equal(dorongTanpaConcurrency(dorongSaja.replace('    runs-on: y', '    concurrency: g\n    runs-on: y')), 0)
  assert.equal(dorongTanpaConcurrency('on: x\njobs:\n  a:\n    steps:\n      - run: echo hi # git push\n'), 0, 'komentar bukan push')
  assert.equal(belumDipin('      - uses: peter-evans/create-pull-request@v6\n'), 1)
  assert.equal(belumDipin('      - uses: actions/checkout@v4\n      - uses: ./lokal\n      - uses: github/codeql-action/init@v3\n'), 0)
  assert.equal(belumDipin('      - uses: peter-evans/x@' + 'a'.repeat(40) + ' # v6\n'), 0)
})
