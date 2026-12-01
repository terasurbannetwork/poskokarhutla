// AT-11: model murni kartu Kabar warga. Jalan: node --test tests/siklus/alun_layar.test.mjs
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInThisContext} from 'node:vm';
runInThisContext(readFileSync('public/inti/format.js', 'utf8') + ';globalThis.fmt = fmt;');
const {modelKabar, JENIS_UTAS, STATUS_BANTUAN} = await import('../../public/siklus/alun.js');

test('baris: jenis dan status berlabel, status hanya untuk butuh bantuan, kosong tertulis tidak ada data', () => {
  const m = modelKabar({utas: [{id: 'a', jenis: 'butuh_bantuan', judul: ' Air bersih ', kab: 'Bogor', bantuan: 'terbuka', dibuat: Date.UTC(2026, 10, 1, 3)},
    {id: 'b', jenis: 'info_lapangan', judul: '', bantuan: 'terbuka', dibuat: null}, {id: 'c', jenis: 'aneh', judul: 'x', kab: 'Bekasi', bantuan: 'selesai', dibuat: 1}]});
  assert.equal(m.jumlah, 3);
  assert.deepEqual(m.baris.map(b => [b.jenis, b.judul, b.kab, b.bantuan]), [['Butuh bantuan', 'Air bersih', 'Bogor', 'Terbuka'], ['Info lapangan', 'tidak ada data', 'tidak ada data', null], ['tidak ada data', 'x', 'Bekasi', null]]);
  assert.equal(m.baris[1].waktu, 'tidak ada data');
});
test('tanpa data: nol baris, bukan galat', () => {
  assert.equal(modelKabar(null).jumlah, 0); assert.deepEqual(modelKabar({}).baris, []);
});
test('teks tampil tanpa titik tengah, tanpa kapital penuh, tanpa kata aman', () => {
  for (const n of [...Object.values(JENIS_UTAS), ...Object.values(STATUS_BANTUAN)]) assert.doesNotMatch(n, /·|^[A-Z ]+$/);
  assert.doesNotMatch(readFileSync('public/siklus/alun.js', 'utf8'), /\baman\b/i);
});
test('rute yang dipanggil layar tertulis di sumbernya dan dipasang di halaman kejadian', () => {
  assert.ok(readFileSync('public/siklus/alun.js', 'utf8').includes('/api/siklus/kejadian/${id}/alun'));
  assert.match(readFileSync('public/siklus/kejadian.js', 'utf8'), /kartuAlun\(id\)/);
});
