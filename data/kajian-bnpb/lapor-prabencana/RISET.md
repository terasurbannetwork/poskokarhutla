# RISET: Lapor Bencana tahap pra-bencana

## 1. Pembanding: InaRISK Personal

Sumber: halaman inaRISK Personal di App Store versi 7.1.3 (deskripsi, riwayat versi, ulasan), IDN Times, dan Antara, dibaca 1 Des 2026. Rincian dan tabel lengkap ada di `data/laporan-bnpb/kajian/inarisk-lapor-2026-12-01/`.

| Kemampuan InaRISK Personal | Dipakai paket ini |
| --- | --- |
| Peta risiko dan status bahaya untuk lokasi pengguna | F-A |
| Notifikasi gempa, erupsi, dan pergerakan tanah dalam satu tab | F-B (gerakan tanah ditunda, D17) |
| Lapor Kegiatan: kegiatan yang menaikkan atau menurunkan risiko, misalnya penggundulan hutan | F-C |
| Info gempa terbaru, perhitungan dampak gempa, ShakeMap | F-D |
| Notifikasi potensi bencana dan berita BNPB | F-E (kabar harian; siaran pers Q9) |

Keluhan pengguna InaRISK Personal di App Store (nilai 3,6 dari 77 penilai): peta pernah tampil putih, banyak kesalahan aplikasi, pilihan desa di survei tidak muncul, pertanyaan berkalimat negatif membingungkan. Paket ini memasukkan pelajaran itu ke RENCANA-UJI (peta dan pilihan desa diuji di layar 360 px, kalimat tanpa negasi ganda).

## 2. Kode repo yang dipakai ulang

| Kebutuhan | Yang sudah ada | Catatan |
| --- | --- | --- |
| Titik ke desa | `src/lapor_wilayah.js:72-95` `cari(lat, lon)`: titik dalam poligon provinsi, lalu poligon desa `public/geo/desa/<kab>.json`, pusat desa terdekat dalam 3 km bila tidak ada | Batas desa disederhanakan, bukan SK batas; hasil perlu dikonfirmasi pengguna |
| Kelas bahaya desa | `scripts/siklus/kelas_desa_bnpb.py` dari dasbor hidromet InaRISK; keluaran `public/data/kelas_desa/<prov>.json` (38 berkas, 5,0 MB, 83.119 desa, 513 kab) | Enam bahaya hidromet BNJ, BDG, LSR, GEL, KHT, KEK; digit 0 belum terukur, 1 rendah, 2 sedang, 3 tinggi; proyeksi tanpa definisi tahun |
| Risiko gempa, tsunami, gunung api per kab | `public/data/inarisk/irbi.json` (kunci `tahun`, `kolom`, `kab`, `prov`, `nilai`): skor IRBI per kab 2015-2025, sembilan bahaya; kelas per bahaya dihitung `public/bnpb/inarisk_hitung.js` `kelas(skor, kolom)` | Indeks risiko per kab/kota, bukan kelas bahaya desa; berkas hanya memuat kelas total |
| Gunung api | Worker `src/gunungapi.js` menarik MAGMA tiap 30 menit ke D1 `gunungapi_level` dan `gunungapi_ubah` (`naik = 1`, dibaca `kenaikanGunungapi`); aset `public/banjir/data/gunungapi_status.json` dari `scripts/gunungapi/magma.py` (koordinat, `radius_km` yang bisa kosong, larik `letusan`) | Level hampir waktu nyata di D1; koordinat dan radius di aset |
| Aturan peringatan gempa dan tsunami | `src/peringatan.js` `aturanGempa` tiap menit: M 5 di darat atau 100 km dari pusat kecamatan, atau Dirasakan MMI IV -> Waspada; M 6 dangkal -> Siaga; potensi tsunami kode 1-3 -> Awas (InaTEWS); ditulis ke D1 `peringatan` untuk CAP | Mesin pemicu yang dipakai F-B |
| Radius gempa per lokasi | `src/ews.js` `nilaiGempa`, `radiusGempa`, `TSUNAMI_KM`; `prosesGempa` mengirim email pelanggan EWS dekat pusat gempa | Mesin penerima yang dipakai F-B |
| Gempa | `src/gempa.js`: BMKG `autogempa` tiap menit, `gempaterkini` dan `gempadirasakan` tiap 5 menit, USGS menempel; D1 `gempa`; rute `/api/gempa/terbaru` dengan kolom `tsunami{kode,teks}`, `dirasakan`, `shakemap` | Cache tepi 60 detik |
| Perkiraan guncangan | `public/gempa/guncangan.js` (`GempaGuncangan.pasang(model)` -> `mmi`, `pga`, `kecamatan`; `tebakJenis` melempar galat untuk M 7 atau lebih di kedalaman 15-50 km tanpa lat/lon; dimuat `/gempa` sebagai skrip klasik) dan kembaran Python `scripts/gempa/guncangan.py`; BSSA14 kerak, Zhao 2006 antarmuka dan intraslab, Worden 2012 PGA ke MMI; Vs30 400 | `n_laporan: 0`, pembanding MAGMA MAE 0,73; label perkiraan |
| Langganan push | `migrations/0163_pw_peringatan.sql` (`kec_kode`, `kab_kode`, `jenis` 1..15), `0184`, `src/pw_peringatan.js`, `src/pw_inti.js`, `src/push.js`, `public/sw-lapor.js`, `public/lapor/peringatan.js` | `jenis` dikunci 1..15; cron menit 29; 40 kiriman per putaran; TTL tetap 3 jam di `push.js`; service worker memotong isi 300 karakter |
| Mesin percakapan | `src/lapor_spek.js`, `src/lapor_mesin.js` (mode sesi `cari`, `temu`, `darurat` dari kata kunci) | Mode baru tidak ikut kelompok isian kejadian |
| Meja staf | `public/lapor/meja.js` peta `JENIS` tulis tangan; `src/lapor_ai.js` `mejaDaftar`, aksi `teruskan` (D97) | Jenis baru perlu entri di meja |
| Tindakan berujukan | `public/lapor/edukasi.json` (`sebelum[]`, sumber per topik BNPB, BMKG, PVMBG); `public/ews_tindakan.js` (rujukan per butir, per tingkat 1 sampai 3) | `edukasi.json` bercatatan "perlu ditinjau Direktorat Kesiapsiagaan BNPB sebelum publik" |
| Kabar resmi | `scripts/data/alun_kabar.py` -> `public/data/alun/kabar.json` dari Laporan Harian BNPB, kolom `baru`, `kab_kode` (berisi `"<prov>\|<nama kab>"`, bukan kode), `jenis` | Dijalankan dari skrip laporan harian, tanpa workflow tersendiri; bisa telat |

## 3. Praktik dan acuan

- **Skala MMI.** Tingkat IV: getaran dirasakan banyak orang di dalam rumah; benda pecah belah, jendela, dan pintu bergetar. Dipakai untuk kalimat di kartu F-D.
- **Web Push.** Isi dibatasi sekitar 4 KB; iOS hanya menerima push dari PWA yang ditambahkan ke Layar Utama (PWA Q17).
- **Status tsunami.** Hanya BMKG yang berwenang; kode `uraiPotensi` di `src/gempa.js:27-32` membedakan "tidak berpotensi" (0) dari "tidak disebut" (kosong).
- **Radius gunung api.** PVMBG menerbitkan radius rekomendasi per level; wilayah di dalamnya dilarang dimasuki. Penyangga 10 km adalah bawaan agent (Q5), bukan angka PVMBG.

## 4. Yang tidak ditemukan

- Peringatan gerakan tanah harian (hanya prakiraan bulanan via sigi.pu.go.id; vsi.esdm.go.id dilarang robots).
- Kelas bahaya gempa, tsunami, atau gunung api per desa.
- Pusat kecamatan berkode wilayah (geometri kecamatan di repo berkunci nama); dihitung dari pusat desa (ALGORITMA 2).
- Kode wilayah di daftar Dirasakan BMKG (teks bebas).
- Data ShakeMap dalam bentuk grid; BMKG hanya menyediakan gambar.
- Rute publik titik evakuasi resmi BPBD (`titik_pengungsian` tanpa kolom `publik`, PWA Q8).
