# ALUR: Akun BPBD hanya melihat daerahnya

Langkah 1 sampai 4 adalah alur profil-bpbd yang sudah ada dan **tidak diubah** (KEPUTUSAN K5, D4). Paket ini mulai di langkah 5.

## A. Masuk (sudah ada)

1. PIC membuka `/masuk` (pintu-masuk K21), mengetik username dan sandi lembaga BPBD di form sandi.
2. Worker menerbitkan sesi akun (kuki `sesi_instansi`); layar diarahkan ke `/instansi`.
3. Bila akun belum punya 3 PIC aktif: layar daftar PIC dan menunggu persetujuan admin (profil-bpbd ALUR). Tidak ada layar kerja dan tidak ada halaman peta.
4. Bila sudah aktif: layar pilih profil, klik foto, isi PIN. Worker menerbitkan sesi profil 12 jam. **Berubah satu hal (K7, D1):** kuki `sesi_profil` kini berjalur `/`.

## B. Sesudah PIN

5. Layar kerja `/instansi` tampil seperti sekarang. Menu memuat "Pantau Dalops" (`/instansi/dalops`) di grup `kerja`, dan tautan ke peta.
6. `GET /api/instansi/saya` kini membawa `wilayah_bpbd` untuk layar `/instansi/*`.

## C. Membuka Dalops (layar kerja)

7. PIC klik "Pantau Dalops". Worker memeriksa `akunAktif` (sesi akun dan sesi profil). Gagal: 401 `profil_perlu`, layar kembali ke pilih profil.
8. Halaman Dalops yang sama dengan staf dimuat dalam **mode BPBD**: kepala menulis "BPBD <nama>", pemilih wilayah di luar cakupan tidak tampil, bagian khusus staf tidak dirakit (KEPUTUSAN D6).
9. Tiap jenis bencana diambil dari `/api/instansi/dalops/<jenis>`; Worker membaca R2, menyaring baris, lalu mengirim hanya baris dalam cakupan.
10. Usulan langkah tampil dengan status dan waktu ubah dari `/api/instansi/dalops/tindak` (tersaring), tanpa tombol ubah dan tanpa catatan teks bebas staf (Q10).
11. Kab/kota tanpa baris: kartu menulis "Belum ada kejadian tercatat untuk <nama>", bukan 0.

## D. Membuka halaman peta (seperti akun pemirsa, K7)

12. PIC membuka `/`, `/banjir`, `/gempa`, halaman peta bencana lain, `/prediksi`, atau `/monitor`. Gerbang halaman: bukan admin, bukan staf, bukan pemirsa, maka diperiksa `akunDariProfil` (D18). Sah dan halaman ada di `HALAMAN_BPBD`: lolos. Sah tetapi halaman tidak diizinkan: 303 ke `/instansi`. Tidak sah: 303 ke `/masuk` seperti sekarang (form sandi di sana menerima akun BPBD). Menu kepala memakai pintu `instansi` (D19).
13. `layaniHTML` menulis `data-bpbd-wilayah` dan `data-bpbd-tab` di `<html>`.
14. Halaman membaca atribut lewat `wilayah_bpbd.js`: peta terbang ke batas kab/kota atau provinsi, bagian berwilayah disaring, bagian nasional yang tidak bisa dipecah disembunyikan, pil "BPBD <nama>" tampil. Di peta utama hanya tab dalam daftar yang dirakit, dan tab yang disembunyikan pemilik tetap tersembunyi (D13).
15. PIC boleh menggeser keluar. Klik "Seluruh Indonesia": saringan wilayah dan zoom dilepas untuk kunjungan ini; daftar tab tidak berubah.
16. Tab Dalops di peta utama membuka `/instansi/dalops` (langkah 7).

## E. Lapor dan Data Bencana

17. `/lapor` (tab Alun-alun, `/lapor/hari-ini`) adalah halaman publik. Kuki `sesi_profil` kini sampai ke sana, jadi `layaniHTML` menulis atribut yang sama bila sesi profil sah; tanpa sesi, halaman tetap seperti sekarang untuk warga.
18. `/instansi/data-bencana` mengambil cakupan dari `wilayah_bpbd` di `saya`; parameter `?prov=` dan `?kab=` di URL diabaikan untuk akun BPBD.

## F. Keluar

19. Keluar profil (ganti profil) atau keluar akun: Worker menghapus kuki `sesi_profil` di Path `/` dan tiga Path lama. Setiap kuki profil baru terbit, penghapus Path lama ikut terkirim (D1).
20. Sesi profil kedaluwarsa: halaman peta mengalihkan ke `/masuk`, rute kerja menjawab 401.

## Status

| Keadaan | Dalops BPBD | Halaman peta | `/lapor` |
| --- | --- | --- | --- |
| Tanpa sesi | 303 ke `/instansi` | 303 ke `/masuk` | publik biasa |
| Sesi akun saja (belum PIN) | 401 `profil_perlu` | 303 ke `/masuk` | publik biasa |
| Sesi profil aktif | tersaring | lolos, terbang ke daerah | tersaring tampilan |
| Akun dicabut atau sandi diganti admin | 401 (sesi dicabut, profil-bpbd PF-02) | 303 ke `/masuk` | publik biasa |
