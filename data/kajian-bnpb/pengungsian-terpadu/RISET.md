# RISET: Pengungsian Terpadu

## 1. Aturan dan standar yang dipakai

| Sumber | Letak | Isi yang dipakai | Dipakai di |
| --- | --- | --- | --- |
| Perka BNPB 7/2008 Pedoman Tata Cara Pemberian Bantuan Pemenuhan Kebutuhan Dasar | `data/raw/hukum/teks/perka-nomor-7-tahun-2008.json`, Bab IV, halaman tercetak 7 sampai 11 (entri `pustaka.json` id yang memuat "2008pbbnpb007") | Standar minimal: hunian 3 m2 per orang; beras 400 g per orang per hari atau dapur umum 2 kali makan, setara 2.100 kcal; air bersih 7 liter tiga hari pertama lalu 15 liter per orang per hari; air minum 2,5 liter; satu jamban keluarga paling banyak 20 orang; tempat sampah 100 liter per 10 keluarga; satu tempat cuci paling banyak 100 orang; sabun mandi 250 g dan sabun cuci 200 g per orang per bulan; 12 popok cuci dan selimut 100 x 70 cm untuk bayi dan anak di bawah 2 tahun; jarak jamban dari penampungan 50 m, jarak sumber air 500 m | ALGORITMA 3 |
| Perban BNPB 3/2018 Penanganan Pengungsi pada Keadaan Darurat Bencana | `data/raw/hukum/teks/perban-nomor-3-tahun-2018.json`, Pasal 12 (halaman 9) dan Pasal 13 (halaman 10) | Pendataan pengungsi dapat memakai aplikasi telepon seluler; verifikasi dan validasi oleh petugas pendataan di tempat pengungsian; data diprioritaskan: jumlah pengungsi menurut nama dan alamat, usia, status, jenis kelamin, kelompok rentan, jumlah dan jenis kebutuhan dasar, jumlah dan jenis barang bantuan; pengarsipan dan pemutakhiran periodik. Pemberi bantuan wajib memberi informasi barang yang didistribusikan kepada pos komando atau pos lapangan, dan dapat memberi bantuan langsung setelah tercatat dan disetujui | KEPUTUSAN D7, ALUR |
| Perban 3/2018 Pasal 1 angka 13 | halaman 5 | Kelompok rentan: bayi, anak di bawah lima tahun, anak-anak, ibu hamil atau menyusui, penyandang disabilitas, lanjut usia | ALGORITMA 2 |
| Juklak 9/2023 (meja `pengungsi`) | `juklak/KEPUTUSAN-JUKLAK.md` J2, T4, T6 | Satu catatan per tempat per hari, agregat tanpa nama; enam sektor kebutuhan ada atau tidak | Rekap ke meja |
| UU 27/2022 Pelindungan Data Pribadi | paket induk `lapor-lanjutan/KEAMANAN-PRIVASI.md` | Data anak dan kesehatan data spesifik; pembatasan tujuan | KEAMANAN-PRIVASI |
| Perka 23/2014 Standarisasi Logistik | `logpal/KEPUTUSAN-LOGPAL.md` bagian dasar hukum | Persediaan minimal 72 jam untuk stok gudang; angka "hari" tidak ditemukan. **Tidak dipakai** untuk hitung kebutuhan posko: tujuannya stok gudang, bukan jatah harian pengungsi. | Pembeda saja |

Tidak ditemukan di repo: angka standar makanan bayi dan lansia, pembalut per perempuan, ukuran tenda per keluarga, dan teks Sphere Handbook (pencarian `sphere` di `data/` hanya mengenai korpus hukum dan deck tanpa angka standar). Butir itu tidak dihitung (KEPUTUSAN Q6). Status berlaku Perka 7/2008 belum diperiksa (Q3). Catatan: entri `pustaka.json` untuk Perka 7/2008 memuat nomor Berita Negara yang tampak keliru untuk peraturan 2008; nomor itu tidak dipakai di paket ini.

## 2. Praktik lazim yang dirujuk (bukan dikarang angkanya)

| Praktik | Bentuk umum | Dipakai |
| --- | --- | --- |
| Registrasi keluarga dengan kartu dan kode batang di kamp (praktik registrasi kemanusiaan) | Satu kartu per keluarga, kode tanpa data pribadi, data di sistem | D2, D3: ya, kode acak saja |
| Pelacakan kebutuhan per lokasi pengungsian dan perpindahan antarlokasi (praktik pelacakan perpindahan seperti DTM) | Satu catatan orang, lokasi berganti, riwayat dicatat | D1, D9: ya |
| Distribusi dengan tanda terima penerima | Catat siapa menerima apa kapan | D7: ya, tanpa tanda tangan elektronik |
| Standar minimal kemanusiaan | Hunian, air, sanitasi, pangan per orang | Hanya angka yang tertulis di Perka 7/2008 |

Angka dan nama standar internasional tidak dikutip karena teksnya tidak ada di repo (Q3); bila pemilik memasoknya, tabel `STANDAR` diperluas.

## 3. Kode repo yang dipakai ulang

| Kebutuhan | Yang sudah ada | Berkas |
| --- | --- | --- |
| Spek `jiwa` (titik, nama, umur, jk, desa_asal, masuk, kk, hp, nik, rentan, kebutuhan, menolak_foto, keluar) | ada | `src/lapor_lanjut_spek.js:41-45` |
| Spek `titik` (nama, desa, jenis_tempat, tipe_tempat, tgl_buka, enam sektor, mck, dapur, listrik, kapasitas) | ada; luas, jamban, sumber air belum | `src/lapor_lanjut_spek.js:37-40` |
| `S(mengungsi, t)` dan `titik_hari` | ada, memakai satu `titik` per jiwa | `src/lapor_lanjut_spek.js:235` (`titikHari`, rekap), `src/lapor_lanjut_meja.js:114` (`dorongRekap`) |
| Meja `pengungsi` dengan `titik_id` | ada | `src/meja_spek.js:251-257`, migrasi 0135 |
| Register `titik_pengungsian` | ada | `migrations/0134_titik_pengungsian.sql` |
| Tim, token per orang, kuki | ada | `migrations/0161_lapor_data.sql` (`lj_tim`), D11, D20 |
| Jejak, akses, versi beku | ada | `lj_jejak`, `lj_akses`, `lj_beku` |
| Kode Crockford dan normalisasi masukan | ada | `src/segel.js:11-24` |
| Pembuat QR di peramban | ada | `public/vendor/qrcode/qrcode.min.js`, pola blok di `public/inti/segel.js` |
| Pembaca QR kamera | pola ada (`BarcodeDetector`, isian manual cadangan) | `public/pipa/layar_kit.js:444-459` |
| Antrean luring | ada | `public/inti/antre.js` |
| Layar tahap 2 | ada | `public/lapor/data/` (`data.js`, `data.css`, `murni.js`) |
| Hapus data pribadi 5 tahun | ada | cron menit 17 `hapusPribadiLama` |

## 4. Temuan dari kode yang membentuk rancangan

1. `jiwa.titik` hanya satu nilai: pindah posko di model sekarang berarti menimpa titik, sehingga rekap harian titik lama sebelum tanggal pindah ikut berubah. Karena itu perlu riwayat penempatan (D1, ALGORITMA 1).
2. Kepala keluarga ditandai `kk = "diri"` dan wajib punya HP atau "tidak ada"; anggota merujuk id objek jiwa kepala keluarga. Kartu cukup menempel di objek kepala keluarga.
3. Titik belum menyimpan sarana fisik (luas, jamban, sumber air), jadi kebutuhan jamban dan hunian tidak bisa dibandingkan dengan yang tersedia tanpa isian baru (hanya isian JSON `data`, tanpa migrasi kolom).
4. Tidak ada tempat mencatat apa yang diberikan kepada siapa; meja `klaster` dan LogPal tidak mencatat penerima.
5. Tidak ada peta kebutuhan per posko; rekap meja hanya jumlah per kelompok umur dan L/P.
