# ALGORITMA: Akun BPBD hanya melihat daerahnya

## 1. Cakupan akun (dipakai ulang, tidak ditulis baru)

`c = cakupanMeja({jenis, tingkat, prov, kab, wilayah, status: "aktif", nama: profil_nama})` dari `src/lapor_meja_hak.js:14`, dengan baris `instansi_akun` yang dikembalikan `akunAktif` (sesi profil sudah diperiksa). Hasil:

- `{tingkat: "prov", prov, kab: null, label}` untuk BPBD provinsi;
- `{tingkat: "kab", prov, kab: kode|null, kabNama: bakuKab(nama)|null, label}` untuk BPBD kab/kota.

`c === null` (jenis bukan pemda, atau prov/kab rusak) → 403 "akun ini tidak punya wilayah BPBD".

## 2. Saring baris Dalops (CW-02)

Satu fungsi murni baru `dalamCakupanDalops(c, kabKode)` di `src/lapor_meja_hak.js` di samping `dalamWilayah`. `kabKode` adalah satu nilai dari larik `kab_kode` baris Dalops, berbentuk `"PP|Nama Kab"` atau `"PP|(provinsi)"`.

```
[p, n] = kabKode.split("|")
jika p tidak dua angka: tolak
jika c.tingkat = "prov": terima bila p = c.prov
jika c.tingkat = "kab":
  jika p != c.prov: tolak
  jika n = "(provinsi)": terima (Q2 bawaan), tandai tingkat_provinsi
  jika c.kab berupa kode "PP.KK" (bukan keluaran buat massal): tolak; tidak ada tebakan kode ke nama
  selain itu: terima bila bakuKab(n) = c.kabNama
```

### 2.1 Penyamaan nama

`bakuKab` di `src/lapor_meja_hak.js` diperluas sekali (CW-01) supaya juga membuang "Administrasi " di depan nama (Kepulauan Seribu) dan memetakan alias yang tercatat (misalnya Toba Samosir ke Toba, dari daftar yang sudah ada di `logbook_bersih.py:40`, dibaca, tidak disalin). Uji meja lama wajib tetap hijau. Gerbang UC-16: tiap nama kab/kota hasil buat massal (`src/instansi.js:83`) cocok dengan **tepat satu** kunci `public/geo/kabupaten` di provinsinya.

### 2.2 Bentuk keluaran

Baris diterima bila **salah satu** nilai `kab_kode` diterima (kejadian lintas kab tampil ke tiap kab yang tersentuh). Baris tanpa `kab_kode` tidak pernah dikirim ke BPBD.

Kunci tingkat atas yang diteruskan: `v`, `versi`, `dibuat`, `diperbarui`, `hari`, `sumber`, lalu `kejadian` tersaring, ditambah `cakupan: {tingkat, prov, kab, label}`. Kunci tingkat atas lain **dibuang**. Kolom tiap baris mengikuti daftar izin KEAMANAN-PRIVASI 2; kolom lain dibuang.

### 2.3 Rekap Laporan Masuk (`laporan`, Q4)

Entri tidak punya kode kab. Tiap `hari[].kejadian[]` diterima bila nama provinsi `prov` sama dengan provinsi akun (lewat daftar nama provinsi yang sama dengan `PROV` di `src/instansi.js`) dan, untuk akun kab, `bakuKab(lokasi)` = `c.kabNama`. Entri yang `tempat`-nya tingkat provinsi mengikuti Q2. Entri yang tidak bisa dicocokkan tidak dikirim. Hari yang kosong sesudah disaring tetap dikirim dengan larik kosong.

### 2.4 Jenis tanpa pembuat

`udara` dan jenis lain tanpa pembuat tercatat di `scripts/` menjawab 404 "belum tersedia untuk BPBD" (KEPUTUSAN D12).

## 3. Wilayah ke halaman (CW-05, D7)

Halaman peta dan `/lapor`: `layaniHTML` memanggil `akunDariProfil` (D18) hanya bila kuki `sesi_profil` ada (pengunjung tanpa kuki tidak menambah baca D1). Sah: `c = cakupanBpbd(akun)`, lalu di tag `<html>` ditulis

```
data-bpbd-wilayah='{"tingkat":"prov"|"kab","prov":"PP","kab":"<nama kab baku>"|null,"label":"BPBD <nama>"}'
data-bpbd-tab="peta,operasi,..."   (hanya di peta utama, daftar izin D13)
```

Nilai di-escape seperti `data-pemirsa-tab`. `c === null` atau sesi tidak sah: atribut tidak ditulis.

Layar `/instansi/*`: `wilayah_bpbd: {tingkat, prov, kab, label}` di `GET /api/instansi/saya`, hanya bila sesi profil aktif.

`public/inti/wilayah_bpbd.js` membaca salah satu sumber itu dan menolak isi rusak (JSON tidak sah, `prov` bukan dua angka, `tingkat` lain): perlakuannya sama dengan tanpa sesi.

## 4. Terbang ke daerah (CW-06, CW-07)

1. Cari fitur batas: tingkat `prov` → fitur provinsi `prov`; tingkat `kab` → fitur kab/kota dengan `prov` sama dan `bakuKab(nama) = kab`.
2. Fitur ketemu: `peta.fitBounds(kotak(fitur), {padding: padRuang(), duration: 0, maxZoom: 10})`. Tanpa animasi saat muat pertama supaya peta tidak melompat dua kali.
3. Fitur tidak ketemu (nama tidak cocok): tetap seluruh Indonesia, pil menulis "BPBD <nama>: batas belum ketemu, peta menampilkan seluruh Indonesia". Tidak menebak dari titik tengah.

## 5. Tab peta utama (CW-08, D13)

```
izin   = HALAMAN_BPBD.tab                 (Worker, Q12)
tampil = TABS yang ada di izin dan tidak ada di TAB_SEMBUNYI
```

`public/index.html` menghitung `BPBD_TAB` dari `data-bpbd-tab` di tempat yang sama dengan `PEMIRSA` (awal skrip sebaris, sebelum tombol tab dirakit), lalu memakai `tampil` saat merakit tombol dan di `bukaTab`. Atribut ditulis Worker sebelum halaman dikirim, jadi tersedia saat skrip berjalan; tidak bergantung pada modul lain. Bila `data-pemirsa-tab` dan `data-bpbd-tab` sama-sama ada (tidak terjadi dalam pemakaian biasa), dipakai irisannya. Tab yang tidak ada di `tampil` tidak dirakit dan, bila dibuka lewat tautan langsung, dialihkan Worker (D14, D17).

## 5a. Bagian di dalam halaman (CW-07, CW-08, CW-09)

1. Tiap bagian yang tampil dinilai sekali di tiket pemasangnya, menurut D16:
   - **saring**: butir punya kode provinsi, atau provinsi dan nama kab, atau koordinat; disaring dengan `cocok(prov, namaKab)` atau dengan batas daerah (titik di dalam poligon kab/kota atau provinsi dari berkas batas yang sudah dimuat peta, dihitung sekali per muat data, bukan per gerak peta);
   - **sembunyikan**: angka agregat nasional yang tidak bisa dipecah, dan butir yang wilayahnya tidak lengkap (misalnya klaster warga Alun-alun yang hanya membawa nama kab, `public/lapor/alun_kabar.js:44`);
   - **biarkan**: isi yang tidak terikat wilayah tetapi relevan (legenda, cara baca, Metode).
   Hasil penilaian per bagian dicatat di ilmu pemilik halaman, supaya pemeriksa bisa mencocokkan.
2. Bagian tersaring yang kosong menulis "Belum ada <kejadian/laporan> tercatat untuk <nama>", bukan 0.
3. Klik "Seluruh Indonesia" melepas saringan wilayah dan zoom sampai halaman dimuat ulang; daftar tab tetap.

## 6. Usulan langkah baca saja (CW-03)

`GET /api/instansi/dalops/tindak`: ambil hasil `terkini` yang sama dengan rute staf, lalu buang kunci yang `kunci.split("|")` bagian ke-2 dan ke-3 (`PP|Nama Kab`) tidak lolos `dalamCakupanDalops`. Tiap butir hanya membawa kunci, status, dan waktu ubah; `catatan` dibuang (Q10). Riwayat (`/riwayat?kunci=`): kunci di luar cakupan → 403; tiap baris riwayat hanya status dan waktu, pengisi "Pusdalops BNPB" (Q5), tanpa catatan. Tidak ada `POST`.

## 7. Saring operasi (CW-10, D21)

```
c = cakupanBpbd(akun)
B = base WHERE prov = c.prov                         (id)
A = armada WHERE base_id IN B                        (registrasi)
gerak  = gerak  WHERE registrasi IN A
renlap = renlap WHERE base_id IN B ; target = target milik renlap itu   (Q14)
temuan = temuan WHERE kab_kode dalam cakupan c
         OR (kab_kode IS NULL AND registrasi IN A)    (D23; peramban lalu membuang titik di luar poligon daerah)
```

Saringan dikerjakan di SQL (`WHERE ... IN`), bukan menarik semua baris lalu membuang, supaya tidak menambah baca D1. Staf, admin, dan pemirsa tetap mendapat jawaban yang sama byte demi byte.

## 8. Laporan daerah (CW-11, D20)

- `/laporan`: `st.prov` diambil dari `data-bpbd-wilayah.prov` bila ada, mengalahkan `?prov=`. Untuk tingkat `kab`, `kabProv()` disaring ke `bakuKab(nama) = kab`, dan baris serta angka total provinsi tidak dirakit.
- `/paparan`: tingkat `prov` saja, provinsi terkunci; tingkat `kab` dialihkan gerbang ke `/instansi` (Q15).
- Kartu di tab Laporan peta utama: dirakit dari daftar yang sama dengan `HALAMAN_BPBD`, jadi kartu yang halamannya tidak diizinkan tidak tampil.
