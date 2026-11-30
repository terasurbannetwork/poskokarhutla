/* UT-1, UT-2, UT-3, UT-5, GC-1 (cakupan-wilayah CW-05): fungsi murni public/inti/wilayah_bpbd.js */
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { baca, dariSaya, cocok, dalamPoligon, cariBatas, terbang, bakuKab, namaDaerah, kosong, belumTermuat, cocokProv, saringTitik, urlBatas, saringTemuan, tabIzin, saringBerita, beritaKab } from '../../public/inti/wilayah_bpbd.js'
import { bakuKab as bakuKabWorker } from '../../src/lapor_meja_hak.js'

const akar = (v) => ({ dataset: { bpbdWilayah: v } })
const kabBogor = { tingkat: 'kab', prov: '32', kab: 'bogor', label: 'BPBD Kabupaten Bogor' }

test('UT-1 atribut rusak diperlakukan tanpa sesi', () => {
  assert.equal(baca(akar('{bukan json')), null)
  assert.equal(baca(akar(JSON.stringify({ tingkat: 'kab', prov: '3', kab: 'bogor' }))), null)
  assert.equal(baca(akar(JSON.stringify({ tingkat: 'kab', prov: 'ab', kab: 'bogor' }))), null)
  assert.equal(baca(akar(JSON.stringify({ tingkat: 'nasional', prov: '32', kab: null }))), null)
  assert.equal(baca(akar(JSON.stringify({ tingkat: 'kab', prov: '32', kab: null }))), null)
  assert.equal(baca(akar(JSON.stringify({ tingkat: 'kab', prov: '32', kab: 5 }))), null)
  assert.equal(baca(akar(undefined)), null)
  assert.equal(baca({ dataset: {} }), null)
  assert.equal(dariSaya({}), null)
  assert.equal(dariSaya({ wilayah_bpbd: { tingkat: 'prov', prov: '9' } }), null)
})

test('UT-1 atribut sah dibaca, hanya empat kunci', () => {
  const w = baca(akar(JSON.stringify({ tingkat: 'kab', prov: '32', kab: 'Kabupaten Bogor', label: 'BPBD Kabupaten Bogor', id: 7, token: 'x' })))
  assert.deepEqual(w, { tingkat: 'kab', prov: '32', kab: 'bogor', label: 'BPBD Kabupaten Bogor' })
  assert.deepEqual(dariSaya({ wilayah_bpbd: { tingkat: 'prov', prov: '32', kab: null, label: 'BPBD Provinsi Jawa Barat' } }),
    { tingkat: 'prov', prov: '32', kab: null, label: 'BPBD Provinsi Jawa Barat' })
})

test('UT-2 cocok: kab Bogor lawan Kota Bogor', () => {
  assert.equal(cocok(kabBogor, '32', 'Kabupaten Bogor'), true)
  assert.equal(cocok(kabBogor, '32', 'Kab. Bogor'), true)
  assert.equal(cocok(kabBogor, '32', 'Kota Bogor'), false)
  assert.equal(cocok(kabBogor, '31', 'Kabupaten Bogor'), false)
  assert.equal(cocok(null, '32', 'Kabupaten Bogor'), false)
  const prov = { tingkat: 'prov', prov: '32', kab: null, label: 'x' }
  assert.equal(cocok(prov, '32', 'Kota Bogor'), true)
  assert.equal(cocok(prov, '32', ''), true)
  assert.equal(cocok(prov, '33', 'Kota Bogor'), false)
})

test('UT-3 butir tanpa provinsi tidak tampil saat tersaring', () => {
  for (const w of [kabBogor, { tingkat: 'prov', prov: '32', kab: null, label: '' }]) {
    assert.equal(cocok(w, undefined, 'Kabupaten Bogor'), false)
    assert.equal(cocok(w, null, 'Kabupaten Bogor'), false)
    assert.equal(cocok(w, '', 'Kabupaten Bogor'), false)
  }
  assert.equal(cocok(kabBogor, '32', ''), false)
})

const persegi = (x0, y0, x1, y1) => [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]
const fKab = { type: 'Feature', properties: { prov: '32', nama: 'Kabupaten Bogor' }, geometry: { type: 'Polygon', coordinates: persegi(106.4, -6.8, 107.2, -6.2) } }
const fKota = { type: 'Feature', properties: { prov: '32', nama: 'Kota Bogor' }, geometry: { type: 'Polygon', coordinates: persegi(106.77, -6.65, 106.83, -6.55) } }

test('UT-5 titik berkoordinat: dalam poligon kab diterima, di luar ditolak', () => {
  assert.equal(dalamPoligon(kabBogor, 106.9, -6.5, fKab), true)
  assert.equal(dalamPoligon(kabBogor, 108, -6.5, fKab), false)
  assert.equal(dalamPoligon(kabBogor, 106.9, -6.5, fKota), false)
  assert.equal(dalamPoligon(null, 106.9, -6.5, fKab), false)
  assert.equal(dalamPoligon(kabBogor, NaN, -6.5, fKab), false)
  // lubang (Kota Bogor di tengah kab) tidak ikut
  const berlubang = { type: 'Polygon', coordinates: [...persegi(106.4, -6.8, 107.2, -6.2), ...persegi(106.77, -6.65, 106.83, -6.55)] }
  assert.equal(dalamPoligon(kabBogor, 106.8, -6.6, berlubang), false)
  assert.equal(dalamPoligon(kabBogor, 106.5, -6.3, berlubang), true)
  const multi = { type: 'MultiPolygon', coordinates: [persegi(0, 0, 1, 1), persegi(10, 10, 11, 11)] }
  assert.equal(dalamPoligon(kabBogor, 10.5, 10.5, multi), true)
})

test('terbang: ketemu memanggil fitBounds tanpa animasi, tidak ketemu tidak menebak', () => {
  const panggil = []
  const peta = { fitBounds: (...a) => panggil.push(a) }
  assert.deepEqual(cariBatas(kabBogor, [fKab, fKota]).map((f) => f.properties.nama), ['Kabupaten Bogor'])
  assert.equal(terbang(peta, kabBogor, [fKab, fKota], { padding: 50 }), true)
  assert.deepEqual(panggil[0][1], { padding: 50, duration: 0, maxZoom: 10 })
  assert.deepEqual(panggil[0][0], [[106.4, -6.8], [107.2, -6.2]])
  assert.equal(terbang(peta, { ...kabBogor, kab: 'tidak ada' }, [fKab, fKota]), false)
  assert.equal(panggil.length, 1)
})

test('GC-1 cermin bakuKab sama dengan Worker untuk daftar nama uji', () => {
  const nama = ['Kabupaten Bogor', 'Kab. Bogor', 'Bogor', 'Kota Bogor', 'Kota Administrasi Jakarta Selatan', 'Kota  Administrasi   Jakarta Timur',
    'Administrasi Kepulauan Seribu', 'Kabupaten Administrasi Kepulauan Seribu', 'Kepulauan Seribu', 'Toba Samosir', 'Toba', '  Kab.   Bandung  Barat ', '', null, undefined]
  for (const n of nama) assert.equal(bakuKab(n), bakuKabWorker(n), `beda untuk ${JSON.stringify(n)}`)
})

test('teks bersama: namaDaerah, kosong, belumTermuat', () => {
  assert.equal(namaDaerah(kabBogor), 'Kabupaten Bogor')
  assert.equal(namaDaerah(null), 'daerah ini')
  assert.equal(namaDaerah({ label: '' }), 'daerah ini')
  assert.equal(kosong(kabBogor, 'laporan'), 'Belum ada laporan tercatat untuk Kabupaten Bogor')
  assert.equal(belumTermuat(kabBogor), 'Batas Kabupaten Bogor belum termuat, daftar belum bisa disaring')
  assert.ok(!belumTermuat(kabBogor).startsWith('Belum ada'))
})

test('cocokProv: provinsi sama saja', () => {
  assert.equal(cocokProv(kabBogor, '32'), true)
  assert.equal(cocokProv(kabBogor, '3201'), true)
  assert.equal(cocokProv(kabBogor, '31'), false)
  assert.equal(cocokProv(kabBogor, undefined), false)
  assert.equal(cocokProv(null, '32'), false)
})

test('saringTitik: dalam, luar, batas kosong, tanpa wilayah', () => {
  const baris = [{ lon: 106.9, lat: -6.5 }, { lon: 108, lat: -6.5 }]
  assert.deepEqual(saringTitik(kabBogor, baris, [fKab]), [baris[0]])
  assert.deepEqual(saringTitik(kabBogor, baris, []), [])
  assert.deepEqual(saringTitik(kabBogor, baris, null), [])
  assert.equal(saringTitik(null, baris, [fKab]), baris)
})

test('urlBatas per tingkat', () => {
  assert.equal(urlBatas(kabBogor), '/geo/kabupaten/32.json')
  assert.equal(urlBatas({ tingkat: 'prov', prov: '32', kab: null }), '/geo/provinsi.json')
})

test('saringTemuan dengan fetch tiruan', async () => {
  const fetchAsli = globalThis.fetch
  const dokAsli = Object.getOwnPropertyDescriptor(globalThis, 'document')
  try {
    const d = { temuan: [{ lon: 106.9, lat: -6.5 }, { lon: 108, lat: -6.5 }], x: 1 }
    // tanpa atribut: apa adanya
    globalThis.document = { documentElement: { dataset: {} } }
    assert.equal(await saringTemuan(d), d)
    globalThis.document = { documentElement: { dataset: { bpbdWilayah: JSON.stringify({ tingkat: 'kab', prov: '32', kab: 'Kabupaten Bogor', label: 'BPBD Kabupaten Bogor' }) } } }
    globalThis.fetch = async () => ({ ok: true, json: async () => ({ features: [fKab, fKota] }) })
    const r = await saringTemuan(d)
    assert.deepEqual(r.temuan, [d.temuan[0]])
    assert.equal(r.x, 1)
    assert.equal(r.batasGagal, undefined)
    // batas provinsi lain: kab prov 33 gagal dimuat
    globalThis.document.documentElement.dataset.bpbdWilayah = JSON.stringify({ tingkat: 'kab', prov: '33', kab: 'Kabupaten Kudus', label: 'BPBD Kabupaten Kudus' })
    globalThis.fetch = async () => { throw new Error('putus') }
    const g = await saringTemuan(d)
    assert.deepEqual(g.temuan, [])
    assert.equal(g.batasGagal, true)
    // temuan bukan larik: apa adanya
    const lain = { temuan: null }
    assert.equal(await saringTemuan(lain), lain)
  } finally {
    globalThis.fetch = fetchAsli
    if (dokAsli) Object.defineProperty(globalThis, 'document', dokAsli); else delete globalThis.document
  }
})

test('tabIzin: atribut data-bpbd-tab menang, tanpa atribut pakai cadangan, alih selalu ikut', () => {
  const cad = ['berita', 'metode']
  assert.deepEqual([...tabIzin(cad, ['peta'], { dataset: {} })].sort(), ['berita', 'metode', 'peta'])
  assert.deepEqual([...tabIzin(cad, ['peta'], { dataset: { bpbdTab: 'tren, sim ,' } })].sort(), ['peta', 'sim', 'tren'])
  assert.deepEqual([...tabIzin(['besok'], ['besok'], null)], ['besok'])
})

test('saringBerita: akun prov per kode provinsi, akun kab per nama baku, tanpa wilayah apa adanya', () => {
  const d = { artikel: [
    { cerita: 1, sumber: 'A', prov: ['32'], kab: ['32|Kota Bogor'], tgl: '2026-11-02T01:00' },
    { cerita: 2, sumber: 'A', prov: ['32'], kab: ['32|Kabupaten Bogor'], tgl: '2026-11-02T02:00', topik: ['banjir'] },
    { cerita: 3, sumber: 'B', prov: ['35'], kab: ['35|Kota Malang'], tgl: '2026-11-01T02:00' },
    { cerita: 4, sumber: 'B', tgl: '2026-11-01T02:00' }],
  cerita: [{ id: 1, prov: ['32'] }, { id: 2, prov: ['32'], kab: ['32|Kabupaten Bogor'] }, { id: 3, prov: ['35'] }],
  harian: { '2026-10-30': { n: 5 }, '2026-11-01': { n: 2 }, '2026-11-02': { n: 2 } } }
  const prov = { tingkat: 'prov', prov: '32', kab: null, label: 'BPBD Provinsi Jawa Barat' }
  assert.equal(saringBerita(null, d), d)
  assert.deepEqual(saringBerita(prov, d).artikel.map(a => a.cerita), [1, 2], 'artikel tanpa wilayah dan provinsi lain tidak tampil')
  assert.deepEqual(saringBerita(prov, d).cerita.map(c => c.id), [1, 2], 'cerita ikut artikel lolos')
  assert.deepEqual(saringBerita(prov, d).media, [{ sumber: 'A', n: 2 }])
  const kab = saringBerita(kabBogor, d, { harian: true, cerita: 'sendiri' })
  assert.deepEqual(kab.artikel.map(a => a.cerita), [2], 'Kota Bogor tidak lolos ke BPBD Kabupaten Bogor')
  assert.deepEqual(kab.cerita.map(c => c.id), [2])
  assert.deepEqual(Object.keys(kab.harian), ['2026-11-01', '2026-11-02'], 'hari sebelum artikel tertua dibuang, bukan 0')
  assert.equal(kab.harian['2026-11-02'].n, 1)
  assert.equal(kab.harian['2026-11-02'].per_topik.banjir, 1)
  assert.equal(kab.harian['2026-11-01'].n, 0)
  const b = beritaKab(kabBogor, 'berita banjir')
  assert.equal(b.saring(d), b.saring(d), 'memo per berkas')
  assert.match(b.kosong, /^Belum ada berita banjir tercatat untuk Kabupaten Bogor$/)
})
