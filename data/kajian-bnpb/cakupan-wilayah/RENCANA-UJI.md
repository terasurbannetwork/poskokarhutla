# RENCANA-UJI: Akun BPBD hanya melihat daerahnya

Semua uji Worker di `tests/warga/cakupan_dalops.test.mjs` (`npm run uji:warga`), dengan D1 dan R2 tiruan yang sudah dipakai uji profil (`tests/warga/profil*.test.mjs`): profil aktif disiapkan lewat sisipan D1 langsung, berkas `dalops/<jenis>.json` karangan ditaruh di R2 tiruan.

## Uji Worker (UC)

| No | Uji | Lulus bila |
| --- | --- | --- |
| UC-1 | BPBD kab "Bogor" (prov 32) membaca `/api/instansi/dalops/banjir` berisi baris Bogor, Kota Bogor, Bandung, dan satu baris prov 31 | hanya baris Bogor; "Kota Bogor" tidak ikut |
| UC-2 | BPBD provinsi 32 membaca berkas yang sama | Bogor, Kota Bogor, Bandung; prov 31 tidak |
| UC-3 | Baris lintas kab `kab_kode: ["32|Bogor", "31|Kota Administrasi Jakarta Selatan"]` (bentuk nama `public/geo/kabupaten`) | tampil ke BPBD Bogor dan ke BPBD Kota Jakarta Selatan, tidak ke Bandung |
| UC-4 | Baris `32|(provinsi)` | tampil ke BPBD provinsi 32 dan BPBD Bogor berlabel tingkat provinsi (Q2); tidak ke prov 31 |
| UC-5 | Baris tanpa `kab_kode` | tidak dikirim ke BPBD mana pun |
| UC-6 | Baris berkolom tambahan `nama_petugas`, `teks_logbook` | kolom itu tidak ada di jawaban (daftar izin) |
| UC-7 | Sesi akun tanpa sesi profil | 401 `profil_perlu` di semua rute baru |
| UC-8 | Tanpa sesi, sesi staf, akun polres | 401, 401, 403 sesuai matriks |
| UC-9 | Jenis tidak dikenal `/api/instansi/dalops/rahasia` | 404, R2 tidak dibaca |
| UC-10 | `/api/instansi/dalops/tindak` | hanya kunci `banjir|32|Bogor|*` untuk BPBD Bogor |
| UC-11 | Riwayat kunci kab lain | 403; riwayat kab sendiri tanpa nama staf |
| UC-12 | `POST /api/instansi/dalops/tindak` | 404 atau 405, tidak ada tulisan D1 |
| UC-13 | `/api/dalops/*` staf sesudah perubahan | uji Dalops lama tetap hijau, jawaban sama byte demi byte untuk berkas contoh |
| UC-14 | `GET /api/instansi/saya` dengan dan tanpa sesi profil | `wilayah_bpbd` hanya ada bila sesi profil aktif |
| UC-15 | Rekap `laporan` dengan entri `{prov: "Jawa Barat", lokasi: "Kabupaten Bogor"}`, `{prov: "Jawa Barat", lokasi: "Bandung"}`, satu entri tingkat provinsi, satu entri yang lokasinya tidak bisa dicocokkan | BPBD Bogor menerima entri Bogor dan entri tingkat provinsi; entri tak cocok tidak dikirim ke BPBD mana pun; hari kosong tetap ada |
| UC-16 | Tiap nama kab/kota hasil buat massal (`src/instansi.js:83`) | cocok dengan tepat satu kunci `public/geo/kabupaten` di provinsinya, termasuk Administrasi Kepulauan Seribu dan alias Toba |
| UC-17 | Uji meja lama sesudah `bakuKab` diperluas | `tests/warga/lapor*` dan `tests/lapor/**` tetap hijau |
| UC-18 | `/api/instansi/dalops/udara` | 404 "belum tersedia untuk BPBD" |
| UC-19 | Butir tindak dan riwayat untuk BPBD | tanpa `catatan`, tanpa nama pengisi |
| UC-20 | `wilayah_bpbd.sampai` | sama dengan kedaluwarsa sesi profil; memanggil `saya` dua kali tidak menggesernya |
| UC-21 | Kunci tingkat atas tambahan `rahasia` di berkas Dalops | tidak ada di jawaban |

## Uji gerbang halaman (UG, `tests/warga/cakupan_gerbang.test.mjs`)

| No | Uji | Lulus bila |
| --- | --- | --- |
| UG-1 | Sesi profil BPBD sah membuka `/`, `/peta`, `/banjir`, `/gempa`, `/prediksi`, `/monitor` di host terkunci | 200, `<html>` memuat `data-bpbd-wilayah` dengan wilayah akun dan, di `/`, `data-bpbd-tab` |
| UG-2 | Sesi profil BPBD membuka `/saham`, `/bnpb/saham`, `/laporan-bnpb`, `/direktori`, `/ai`, `/presiden`, dan `/index.html` langsung | 303 ke `/instansi` (`/laporan` dan `/operasi` dibuka, D20, D22) |
| UG-16 | Sesi profil BPBD membuka tab halaman bencana di luar `TAB_BPBD_BENCANA` (mis. `/banjir/insight`, `/cuaca/simulasi`) | 303 ke Peta halaman itu; `data-bpbd-tab` halaman bencana dan `/prediksi` berisi daftar D24 |
| UG-2b | Sesi profil BPBD membuka `/gempa`, `/pesisir`, `/cuaca`, `/kompleks`, `/sim/K0001` | lolos sesuai daftar (jalur eksplisit, bukan urai segmen `/banjir/`) |
| UG-3 | Sesi akun tanpa profil, sesi profil akun dicabut, sesi profil kedaluwarsa | 303 ke `/masuk` |
| UG-4 | Pemirsa dan staf sesudah perubahan | perilaku sama dengan sebelum (uji pemirsa dan gerbang lama hijau) |
| UG-5 | Pengunjung tanpa kuki membuka `/lapor/` | tidak ada baca D1 tambahan, tidak ada atribut |
| UG-6 | Kuki `sesi_profil` sesudah PIN, sesudah ganti profil, dan sesudah keluar | terbit dengan `Path=/` disertai penghapus tiga Path lama; ganti profil dan keluar menghapus di `/` dan tiga Path lama; permintaan yang masih membawa kuki lama dan baru membaca token baru |
| UG-9 | Profil `pin_wajib_ganti` | `akunDariProfil` 401, halaman peta 303 ke `/masuk` |
| UG-10 | `GET /api/peta-situs` dengan sesi profil BPBD | menu pintu `instansi`, bukan menu tamu |
| UG-11 | `POST /api/monitor/baca` lewat sesi profil saja | tercatat di log profil (`catatKerja`) |
| UG-7 | `GET /api/monitor` dengan sesi profil BPBD saja | 200 tersaring `lingkupSql` |
| UG-8 | Halaman beratribut di host terkunci dan di host lain | `cache-control: private, no-store`, `vary: cookie`, tanpa `ETag`; atribut tanpa nama, id, atau token |

| UG-12 | `GET /api/operasi/peta` dengan sesi profil BPBD provinsi 62 dan kab di 62, pada data contoh berisi base 61, 62, 63 | hanya base 62 beserta armada, gerak, renlap, target miliknya; temuan dengan `kab_kode` dalam cakupan, ditambah temuan tanpa `kab_kode` dari armada base provinsi itu (D23); temuan tanpa `kab_kode` dari armada provinsi lain tidak ada |
| UG-13 | `GET /api/operasi/peta` untuk staf dan pemirsa sesudah perubahan | jawaban sama dengan sebelum (uji operasi lama hijau) |
| UG-14 | Tulisan operasi (`POST /api/operasi/*`) dengan sesi profil BPBD | ditolak seperti sekarang |
| UG-15 | Sesi profil BPBD kab membuka `/paparan`; BPBD provinsi membuka `/paparan` dan `/laporan`; keduanya membuka `/laporan-bnpb` | 303 ke `/instansi`; lolos; `/laporan-bnpb` 303 ke `/instansi` |

## Uji modul tampilan (UT, `node:test` murni)

| No | Uji | Lulus bila |
| --- | --- | --- |
| UT-1 | Atribut rusak atau `prov` bukan dua angka | diperlakukan tanpa sesi |
| UT-2 | `cocok("32", "Kabupaten Bogor")` untuk wilayah kab Bogor | benar; "Kota Bogor" salah |
| UT-3 | Butir yang hanya punya nama kab tanpa provinsi | tidak tampil saat tersaring |
| UT-4 | Tab tampil dari `data-bpbd-tab` dan `TAB_SEMBUNYI` | Saham tidak ada; Laporan dan Operasi ada (K9, K11); tab di `TAB_SEMBUNYI` tetap tidak ada; menu bencana di kepala tetap tampil; tautan `.stat a[href="/laporan"]` tetap tampil |
| UT-5 | Saring titik berkoordinat ke poligon kab Bogor | titik di dalam diterima, titik di Kota Bogor ditolak |
| UT-6 | "Seluruh Indonesia" | saringan wilayah dan zoom lepas; daftar tab tetap |

## Gerbang (GC, `tests/agen/gerbang-cakupan-wilayah.test.mjs`, `npm run uji:agen`)

| No | Aturan | Mode gagal yang diuji |
| --- | --- | --- |
| GC-1 | Cermin peramban sama dengan Worker: `bakuKab` di `public/inti/wilayah_bpbd.js` memberi hasil sama dengan `src/lapor_meja_hak.js` untuk daftar nama uji (Kabupaten, Kab., Kota, Kota Administrasi, spasi ganda); berkas lain paket ini mengimpor, tidak mendefinisikan | cermin yang berbeda hasil, atau definisi baru di `public/bnpb/dalops*.js` atau `public/index.html`, ditolak |
| GC-2 | Penulis atribut `data-bpbd-wilayah` hanya memakai kunci `tingkat`, `prov`, `kab`, `label` | kunci lain ditolak |
| GC-3 | Rute `/api/instansi/dalops/*` hanya `GET` | rute `POST` ditolak |
| GC-4 | `/instansi/dalops` ada di registri `src/peta_situs.js` pintu `instansi` | entri hilang ditolak |
| GC-5 | Teks layar baru tanpa kata "aman" | kata "aman" ditolak |
| GC-6 | Tiap panggilan `fetch` di `public/bnpb/dalops*.js` masuk tepat satu kelompok di DESAIN-TEKNIS 6 (tidak dirakit untuk BPBD, tetap diambil, publik); cabang BPBD tidak memanggil `/api/logbook`, `/api/meja/`, `/api/akademisi/`, `/api/dampak-peringatan/desa`, `/api/siklus/`, `/api/peta-situs`, `/api/dalops/` atau `POST` apa pun | panggilan baru tanpa kelompok, atau panggilan terlarang di cabang BPBD, ditolak |
| GC-7 | Tiap halaman di `HALAMAN_BPBD` ada di `HTML_RUTE` atau registri bencana, dan `/bnpb/saham` tidak ada di daftar | halaman tak dikenal atau Saham ditolak |

## Tinjau lokal (L)

| No | Layar | Yang dilihat pemilik |
| --- | --- | --- |
| L-1 | `http://localhost:8800/instansi` lalu menu "Pantau Dalops" | kepala BPBD, hanya daerahnya, bagian staf tidak tampil |
| L-2 | `http://localhost:8800/` sesudah PIN | peta terbuka untuk BPBD, mulai di daerah, pil wilayah, "Seluruh Indonesia" bekerja |
| L-3 | `http://localhost:8800/instansi/data-bencana` | wilayah terkunci ke akun |
| L-4 | Keluar profil lalu buka `/` | dialihkan ke `/masuk` |
| L-5 | `http://localhost:8800/` mode BPBD, tiap tab | tab Saham tidak ada; Laporan dan Operasi versi daerahnya ada; Monitor dan Metode ada; Insight, Berita, Dampak, Tren hanya bagian daerahnya; tab Dalops membuka `/instansi/dalops` |
| L-6 | `http://localhost:8800/lapor/` tab Alun-alun dan `/lapor/hari-ini` | kabar resmi, kejadian, dan laporan warga hanya daerahnya |
| L-8 | `http://localhost:8800/laporan` dan `/paparan` sebagai BPBD | wilayah terkunci, BPBD kab hanya baris kab/kotanya |
| L-9 | `http://localhost:8800/operasi` sebagai BPBD | base, armada, temuan hanya daerahnya |
| L-7 | `http://localhost:8800/banjir`, `/gempa`, halaman peta bencana lain, `/prediksi`, `/monitor` | terbuka untuk BPBD, terbang ke daerah, saring sesuai catatan per halaman |

Pemeriksa `inp-reviewer` memeriksa biaya saring titik ke poligon di tiap halaman (dikerjakan sekali per muat data, bukan per gerak peta).

Login uji di localhost diketik pemilik sendiri; tulisan lewat server tinjau mengenai produksi (AGENTS.md §3.8).
