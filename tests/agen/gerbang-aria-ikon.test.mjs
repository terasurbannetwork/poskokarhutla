/* Gerbang nama aksesibel tombol ikon (ratchet). Asal aturan: AGENTS.md §3.4 (aturan masuk gerbang), skill
   fixing-accessibility prioritas kritis "accessible names", 2 Des 2026.
   Aturan:
   1. <button> (dan <a role="button">) yang isinya hanya ikon (svg, <i>, simbol/emoji tanpa huruf atau angka) atau kosong
      wajib punya aria-label, aria-labelledby, atau teks tersembunyi visual (kelas sr-only/sr/sr-sr/visually-hidden). `title` saja TIDAK cukup.
   2. <div>/<span>/<li>/<td> ber-onclick= di markup wajib role interaktif (button, link, tab, menuitem, ...) DAN tabindex.
   Dipindai: semua .html dan .js di bawah public/ (templat HTML di string), tanpa vendor/, salinan " 2.", *.min.js, dan public/docs/ (hasil generator).
   Sengaja TIDAK ditangkap: pemasangan lewat addEventListener, nama yang diisi JS sesudah render (aria-label via setAttribute),
   tombol KOSONG yang (atau anaknya) ber-id (keputusan: dianggap diisi JS; kosong tanpa id tetap dihitung),
   ekspresi ${...} di luar svg/<i> (dianggap teks; di dalam svg/<i> TIDAK membebaskan), kecocokan yang ternyata string kode
   (mengandung .replace(, mis. sapa.js), <input type=button>, <a> tanpa role="button".
   Daftar sisa: fixtures/aria-ikon-sisa.json ({"berkas#kategori": jumlah}). Hanya boleh menyusut: berkas baru atau hitungan naik = merah;
   hitungan turun atau entri bersih = merah juga, sampai fixture diturunkan (sunting angkanya, hapus entri bila 0).
   Perintis: ISI_DAFTAR=1 hanya menulis bila JSON belum ada. */
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { berkas, baca, muatDaftar, buangKomentarJs } from './fixtures/ratchet.mjs'

const SR = /\bclass\s*=\s*["'][^"']*(?<![\w-])(?:sr-only|sr|sr-sr|visually-hidden|visuallyhidden)(?![\w-])/i   /* kelas UTUH: .sr-a/.sr-nav/.sr-angka adalah komponen lain */
const BUTTON = /<(button|a)\b([^>]*)>([\s\S]*?)<\/\1>/gi
const BERINTERAKSI = /<(div|span|li|td)\b([^>]*\sonclick\s*=[^>]*)>/gi
const ROLE_OK = /\brole\s*=\s*["']?(?:button|link|tab|menuitem|menuitemcheckbox|menuitemradio|option|switch|checkbox|radio|treeitem|gridcell)\b/i

const punyaNama = (attr) => /\baria-label\s*=\s*["'][^"']*\S|\baria-labelledby\s*=\s*["'][^"']*\S/i.test(attr)

/** true bila isi tombol tidak memuat teks terbaca (hanya ikon/simbol/kosong) dan tidak memuat teks sr-only. */
function isiHanyaIkon(isi) {
  const sr = /<(\w+)\b[^>]*>([^<]*\S[^<]*)<\/\1>/g
  for (const m of isi.matchAll(sr)) if (SR.test(m[0].slice(0, m[0].indexOf('>')))) return false
  const polos = isi
    .replace(/<svg\b[\s\S]*?<\/svg>/gi, '')
    .replace(/<i\b[^>]*>[\s\S]*?<\/i>/gi, '')
    .replace(/<[^>]*>/g, '')
    .replace(/\$\{[^}]*\}/g, 'x')                                /* ekspresi di LUAR svg/<i>: dianggap teks (bernama) */
    .replace(/&(?:#\d+|#x[0-9a-f]+|\w+);/gi, (e) => (/^&(?:nbsp|times|plus|minus|larr|rarr|uarr|darr|hellip|middot|bull);$/i.test(e) || /^&#/.test(e) ? '' : 'x'))
  return !/[\p{L}\p{N}]/u.test(polos)
}

/** {tombol, onclick}: jumlah pelanggaran di satu teks. */
export function hitung(teks) {
  const t = buangKomentarJs(teks).replace(/<!--[\s\S]*?-->/g, '')
  let tombol = 0, onclick = 0
  for (const m of t.matchAll(BUTTON)) {
    const [, tag, attr, isi] = m
    if (tag.toLowerCase() === 'a' && !/\brole\s*=\s*["']?button\b/i.test(attr)) continue
    if (punyaNama(attr)) continue
    if (/\.replace\(|["'`]\s*\)/.test(m[0])) continue                  /* string kode (mis. .replace(/<\/div>$/, "</button>")), bukan markup */
    if (/\bid\s*=/.test(attr + isi) && !/[\p{L}\p{N}]/u.test(isi.replace(/<[^>]*>/g, ''))) continue   /* kosong ber-id (di tombol atau anaknya): diisi JS sesudah render */
    if (isiHanyaIkon(isi)) tombol++
  }
  for (const m of t.matchAll(BERINTERAKSI)) if (!(ROLE_OK.test(m[2]) && /\btabindex\s*=/i.test(m[2]))) onclick++
  return { tombol, onclick }
}

export const dipindai = () =>
  [...berkas('public', /\.(html|js)$/)].filter((f) => !/\.min\.js$/.test(f) && !f.startsWith('public/docs/'))

const KATEGORI = { tombol: 'tombol-ikon-tanpa-nama', onclick: 'onclick-tanpa-role-tabindex' }
const CARA = {
  tombol: 'beri aria-label="..." (title saja tidak cukup) atau <span class="sr-only">teks</span> di dalam tombol',
  onclick: 'ganti dengan <button>, atau tambah role="button" dan tabindex="0" (plus penangan Enter/Spasi)',
}

export function ukurSemua() {
  const ukur = {}
  for (const f of dipindai()) {
    const h = hitung(baca(f))
    for (const k of Object.keys(KATEGORI)) if (h[k]) ukur[`${f}#${KATEGORI[k]}`] = h[k]
  }
  return ukur
}

export function bandingKetat(ukur, daftar) {
  const m = []
  const cara = (k) => CARA[Object.keys(KATEGORI).find((x) => k.endsWith(KATEGORI[x]))]
  for (const [k, n] of Object.entries(ukur)) {
    if (!(k in daftar)) m.push(`BARU ${k}: ${n} pelanggaran; akibatnya pembaca layar tak tahu fungsi kontrol; perbaiki: ${cara(k)} (jangan masukkan ke daftar)`)
    else if (n > daftar[k]) m.push(`NAIK ${k}: ${n} > plafon ${daftar[k]}; kurangi pelanggarannya: ${cara(k)}`)
    else if (n < daftar[k]) m.push(`TURUN ${k}: ${n} < plafon ${daftar[k]}; turunkan angka di tests/agen/fixtures/aria-ikon-sisa.json menjadi ${n}`)
  }
  for (const k of Object.keys(daftar)) if (!(k in ukur)) m.push(`BASI ${k}: sudah bersih; hapus entri ini dari tests/agen/fixtures/aria-ikon-sisa.json`)
  return m
}

test('tombol ikon tanpa nama dan onclick tanpa role tidak bertambah (ratchet)', () => {
  const ukur = ukurSemua()
  const m = bandingKetat(ukur, muatDaftar('aria-ikon-sisa.json', ukur))
  assert.deepEqual(m, [], `\n${m.join('\n')}\n(daftar: tests/agen/fixtures/aria-ikon-sisa.json; hanya boleh menyusut, jangan dilonggarkan)`)
})

test('pemeriksa: pelanggaran tertangkap, yang sah lolos', () => {
  const langgar = [
    '<button class="x"><svg viewBox="0 0 1 1"><path d="M0 0"/></svg></button>',
    '<button title="Tutup">&times;</button>',
    '<button>✕</button>',
    '<button class="b"></button>',
    '<button class="b"><svg>${x}</svg></button>',
    '<button class="b"><i class="${k}"></i></button>',
    '<button onclick="f(1)"><svg></svg></button>',
    '<button><i class="ik"></i></button>',
    '<a role="button" href="#"><svg></svg></a>',
    "h.innerHTML = `<button class=\"t\"><svg></svg></button>`",
  ]
  for (const k of langgar) assert.equal(hitung(k).tombol, 1, `harus langgar: ${k}`)
  const sah = [
    '<button aria-label="Tutup"><svg></svg></button>',
    '<button aria-labelledby="jdl"><svg></svg></button>',
    '<button><svg></svg><span class="sr-only">Tutup</span></button>',
    '<button><svg></svg><span class="x sr">Tutup</span></button>',
    '<button>Simpan</button>',
    '<button><svg></svg> Simpan</button>',
    '<button>${t}</button>',
    '<button id="x"></button>',
    '<button><span id="n"></span></button>',
    '<button onclick="f(1)">Ok</button>',
    'k = h.replace(/^<div/, `<button type="button" aria-expanded="false"`).replace(/<\/div>$/, "</button>")',
    '<a href="/x"><svg></svg></a>',
    '<!-- <button><svg></svg></button> -->',
  ]
  for (const k of ['class="sr-a"','class="sr-nav"','class="sr-angka"']) assert.ok(!SR.test(k), 'bukan teks tersembunyi: '+k)
  for (const k of ['class="sr"','class="a sr-only b"']) assert.ok(SR.test(k), k)
  for (const s of sah) assert.equal(hitung(s).tombol, 0, `harus lolos: ${s}`)
  for (const k of ['<div onclick="a()">x</div>', '<span class="c" onclick="a()" tabindex="0">x</span>', '<li role="button" onclick="a()">x</li>']) assert.equal(hitung(k).onclick, 1, `harus langgar: ${k}`)
  for (const s of ['<div role="button" tabindex="0" onclick="a()">x</div>', '<div>x</div>', '<button onclick="a()">x</button>']) assert.equal(hitung(s).onclick, 0, `harus lolos: ${s}`)
})

test('banding: baru, naik, turun, basi = merah', () => {
  assert.equal(bandingKetat({ 'a.js#tombol-ikon-tanpa-nama': 1 }, {}).length, 1)
  assert.equal(bandingKetat({ 'a.js#tombol-ikon-tanpa-nama': 3 }, { 'a.js#tombol-ikon-tanpa-nama': 2 }).length, 1)
  assert.equal(bandingKetat({ 'a.js#onclick-tanpa-role-tabindex': 1 }, { 'a.js#onclick-tanpa-role-tabindex': 2 }).length, 1)
  assert.equal(bandingKetat({}, { 'a.js#tombol-ikon-tanpa-nama': 2 }).length, 1)
  assert.deepEqual(bandingKetat({ 'a.js#tombol-ikon-tanpa-nama': 2 }, { 'a.js#tombol-ikon-tanpa-nama': 2 }), [])
})
