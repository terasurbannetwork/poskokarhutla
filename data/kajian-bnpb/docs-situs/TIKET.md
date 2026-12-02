# Tiket

Dikerjakan urut. Tiket layar ditinjau pemilik di `http://localhost:8800/docs`. Tiap tiket: ambil, kerjakan hanya
cakupannya, jalankan bukti siap. Subagent tidak commit dan tidak push (AGENTS.md §9).

| Tiket | Cakupan | Di luar | Bukti siap |
| --- | --- | --- | --- |
| DC-00 | Daftarkan modul: tempel bagian "### 2.50 Docs Centurisk97" (draf di `BAGIAN-AGENTS.md`) dan satu baris peta modul di AGENTS.md; entri agent `docs-situs` di `scripts/agents/roster.json`, `npm run agents:build`, isi `.claude/ilmu-agent/docs-situs.md` dari kode nyata. Pemilik: sesi induk dan `mekanik-mesin` | Kode generator dan layar | `npm run uji:agen` hijau, termasuk gerbang paket modul dan gerbang ilmu agent |
| DC-01 | Generator `scripts/docs/bangun.py` dan `templat.html`: pembaca, pemeriksa sumber, penghurai subset Markdown, penulis `public/docs/<slug>.html`, `_bangun.json`; mode `--uji`, `--cek`, `--cek-sumber`, `--slug`. Pemilik: `docs-situs` | Gaya, perilaku peramban, Worker, isi Markdown | `python3 -I scripts/docs/bangun.py --uji` hijau; `--cek-sumber` mencetak galat nyata pada berkas contoh yang salah |
| DC-02 | Layar: `public/docs/docs.css`, `docs.js` (sudut, daftar isi, laci, tombol salin), kepala bersama dan kaki Docs sendiri, beranda, cetak, mode gelap; tautan GitHub rujukan hanya bila pemilik memutuskan (T1). `public/kaki.js` sudah diperiksa dan tidak cocok (T2). Pemilik: `docs-situs` | Pencarian, rute Worker | Tinjau lokal lebar 1440, 900, 390; `tests/docs/halaman.test.mjs`; token warna tanpa penambahan sisa |
| DC-03 | Rute Worker: `src/docs_rute.js` (`DOCS_SLUG`, `ruteDocs`), sisipan di `HTML_RUTE`, pengecualian `halamanTerkunci`, entri `PUBLIK_TANPA_SESI` beralasan (Q1). Pemilik: `warga-api`; pemeriksa `guard-api` dan `security-reviewer` | Generator, isi | `tests/docs/rute.test.mjs`, `tests/warga/docs_rute.test.mjs`, `npm run uji:warga` |
| DC-04 | Indeks cari: `cari.json` dari generator, kotak cari dan hasil di `docs.js`, pintasan `/`, papan kunci. Pemilik: `docs-situs` | Layanan pencarian, D1 | `tests/docs/perilaku.test.mjs` (kasus cari); tinjau lokal: kueri "model" menemukan bagian Metode |
| DC-05 | Uji dan gerbang: `tests/docs/*.test.mjs`, `tests/agen/gerbang-docs.test.mjs`, `npm run uji:docs`, dan gerbang kartu Docs sendiri atas HTML keluaran (bukan `WAJIB_BERSIH`). Pemilik: `penulis-gerbang` bersama `docs-situs` | Perubahan kode produk | `npm run uji:docs` dan `npm run uji:agen` hijau; mode gagal terbukti (sumber salah ditolak) |
| DC-06 | Alias `docs.centurisk97.id`: penggantian jalur per `Host` di Worker; DNS dan rute worker dikerjakan pemilik di dasbor (Q5). Pemilik kode: `warga-api` | DNS (tindakan pemilik), isi | `tests/warga/docs_rute.test.mjs` kasus alias; pemilik membuka host sungguhan |
| DC-07 | Pemeriksaan isi: tiap pengerja pemilik modul memeriksa berkas Docs yang menyangkut modulnya (5 klaim acak per topik, RENCANA-UJI bagian 7); pemeriksa bukan penulis | Penulisan ulang besar | Catatan `ilmu.mjs kasus` per modul; nol klaim salah tersisa |
| DC-08 | Langkah `bangun.py --cek` dan `npm run uji:docs` di `.github/workflows/terbit.yml` sebelum deploy dan di `.githooks/pre-push` (pemicu di `scripts/agents/uji_pilih.mjs`); skrip npm `uji:docs`. Pemilik: `mekanik-mesin` | Jadwal baru | Run `terbit.yml` hijau; Docs ikut ter-deploy |
| DC-09 | Tautan masuk: "Docs" di kaki Docs sendiri (T2; `public/kaki.js` tidak cocok) dan, bila pemilik memutuskan Q7, jalan lain ke halaman lain dan, bila pemilik setuju, di menu; `sitemap`/OG bila ada. Pemilik: `layar-peta` | Perubahan kepala tanpa persetujuan | Tinjau lokal; tautan jalan di semua halaman yang memuat kaki |
| DC-10 | Versi Inggris (Q4): hanya setelah pemilik menjawab; bentuk `docs/centurisk97/en/` dan slug sama | Mesin terjemah otomatis | Belum dimulai; menunggu keputusan |
| DC-11 | Kesegaran isi: pemeriksa konteks bersih menelusuri sampel rujukan tiap modul besar berubah; pengingat saat berkas yang dirujuk berubah banyak (usulan di `pengingat-paket.mjs`). Pemilik: `mekanik-mesin` | Memperbaiki kode produk | Pengingat tampil pada percobaan; catatan kasus |
| DC-12 | Peninjauan kedua keamanan: pindai semua halaman terbit untuk nama orang, nomor, rahasia; pastikan angka pengaman penyalahgunaan tidak tertulis (Q2). Pemeriksa: `security-reviewer` | Menyunting isi | Laporan pemeriksa; temuan diperbaiki penulis |
| DC-13 | Struktur: `docs/centurisk97/peta.json` (selesai 24 Nov 2026: 14 modul, Panduan 129 halaman, Pengembang 178 halaman) dan uji skema `tests/docs/peta.test.mjs` (id unik, berkas ada, NN berurutan, halaman pertama `sekilas` atau `ikhtisar`, terakhir `batasan`, judul sampai 40 karakter, `ikon` dikenal, `mulai.tautan` ada). Pemilik: `docs-situs` | Menulis isi halaman, mengubah generator | `node --test tests/docs/peta.test.mjs` hijau; `peta.json` terbaca `python3 -I -c "import json;json.load(open('docs/centurisk97/peta.json',encoding='utf-8'))"` |
| DC-14 | Pecah sumber: tiap halaman di `peta.json` menjadi berkas `panduan/<modul>/NN-<id>.md` dan `pengembang/<modul>/NN-<id>.md` mengikuti kolom `isi` (heading yang dipindah apa adanya; heading `h3` lama menjadi `h2` halaman baru; tambah satu kalimat pengantar per halaman; tidak ada isi baru). Panduan tanpa nama berkas, kode, rute API, tabel, workflow, "Worker", "D1", "R2", "cron". Setelah semua halaman ada, hapus 28 berkas modul lama. Dikerjakan per modul, boleh paralel antarmodul. Pemilik: `docs-situs`; pemeriksa bersih per modul (5 klaim acak terhadap kode, RENCANA-UJI bagian 7) | Mengubah makna isi, menambah angka atau rujukan baru | Skrip pemeriksa: setiap heading berkas lama muncul tepat satu kali di berkas baru (selisih kata kurang dari 3 persen); `bangun.py --cek-sumber` hijau |
| DC-15 | Generator: baca `peta.json`; tulis halaman, halaman depan modul, dua beranda, `cari.json` (per bagian bila lewat ambang); Sebelumnya dan Berikutnya lintas halaman; "Di halaman ini" hanya `h2` dan hilang bila kurang dari 2; mode `--jalur`; hapus `LABEL_NAV` dan penamaan `NN-slug`. Pemilik: `docs-situs` | Templat dan gaya (DC-17), rute (DC-16) | `python3 -I scripts/docs/bangun.py --uji` dan `--cek` hijau; `tests/docs/generator.test.mjs` |
| DC-16 | Rute Worker: `DOCS_PETA` dari `--jalur`, pencocok bersarang, `halamanTerkunci` untuk `/docs/**/*.html`, pengalihan 301 slug lama (5 slug berganti), uji `tests/docs/rute.test.mjs` dan `tests/warga/docs_rute.test.mjs`. Pemilik: `warga-api`; pemeriksa `guard-api` dan `security-reviewer` | Isi, templat | `node --test tests/warga/docs_rute.test.mjs tests/docs/rute.test.mjs` hijau |
| DC-17 | Templat dan layar: satu bilah atas Docs (DESIGN-SYSTEM 4.1), bilah samping tiga tingkat (4.2), halaman depan modul dan beranda per bagian (4.4, 7), kaki halaman (4.6); hapus kepala situs bersama, `kepala.js`, `sudut.js`, pemilih sudut, pemilih bencana, tombol Keluar. Hanya token `tema.css`. Pemilik: `docs-situs`; pemeriksa `inp-reviewer` dan `selera-angka` | Mengubah token, isi | `python3 -I scripts/docs/bangun.py --cek`; `node --test tests/agen/gerbang-token-warna.test.mjs`; tinjau `http://localhost:8800/docs` dan `/docs/pengembang` di 1440 px dan 390 px |
| DC-18 | Uji dan gerbang: perbarui `tests/docs/*.test.mjs` (hapus uji sudut, tambah uji peta, nav tiga tingkat, "Di halaman ini" hanya `h2`, tanpa pemilih bencana dan tanpa `kepala.js` di HTML keluaran, kisi modul, Sebelumnya dan Berikutnya lintas modul, panduan tanpa kata teknis terlarang); gerbang kepala situs di `tests/agen` mengecualikan `/docs` (K8). Pemilik: `penulis-gerbang` bersama `docs-situs` | Melemahkan gerbang lain | `npm run uji:docs` dan `npm run uji:agen` hijau |
| DC-19 | Pemeriksaan awam: pembaca konteks bersih (bukan penulis) membaca tiap halaman Panduan dari sudut warga dan petugas; memeriksa judul, pengantar, jargon, halaman terlalu panjang. Perbarui `AGENTS.md` 2.50 dan ilmu `docs-situs` (struktur modul dan halaman menggantikan lima bagian baku). Pemeriksa: `inp-reviewer`; pembaruan AGENTS.md oleh pemilik repo | Menulis ulang besar | Laporan pemeriksa; temuan diperbaiki penulis |

## Urutan dan ketergantungan

```
DC-00 -> DC-01 -> DC-05 (uji generator) -> DC-02 -> DC-04
              \-> DC-03 (setelah DC-01 menetapkan slug) -> DC-06
DC-07 dan DC-12 setelah 14 berkas sumber selesai; DC-08 setelah DC-01 dan DC-05; DC-09 setelah DC-02
Restruktur (K6, K7, K8): DC-13 -> DC-14 (per modul, paralel) dan DC-15 -> DC-16 dan DC-17 -> DC-18 -> DC-19; DC-17 butuh keluaran DC-15 (daftar halaman dari peta);
DC-07 dan DC-12 diulang atas halaman baru setelah DC-14
```

Tiket DC-00 harus selesai sebelum folder `public/docs` atau `scripts/docs` dibuat; gerbang paket modul menolak
folder baru tanpa bagian baca-dulu. DC-10 dan DC-06 menunggu jawaban pemilik atas Q4 dan Q5.

## Status 1 Des 2026

Diperiksa dari commit 65b174a63 dan berkas: `scripts/docs/bangun.py`, `public/docs/`, `src/docs_rute.js`, `tests/docs/*`, `docs/centurisk97/peta.json`.

| Tiket | Status | Keterangan |
| --- | --- | --- |
| DC-00 sampai DC-04 | selesai | 65b174a63 |
| DC-05 | sebagian | uji di `tests/docs/` ada; skrip `npm run uji:docs` belum ada di `package.json` |
| DC-06 | belum | alias `docs.centurisk97.id` tidak ditemukan di `src/docs_rute.js` |
| DC-07 | belum terverifikasi | pemeriksaan isi per modul |
| DC-08 | belum | langkah `bangun.py --cek` belum ada di workflow |
| DC-09 | belum | tautan Docs di kaki situs belum ditemukan |
| DC-10 | tertahan | versi Inggris menunggu jawaban Q4 |
| DC-11, DC-12, DC-19 | belum terverifikasi | pemeriksaan kesegaran, keamanan, awam |
| DC-13 sampai DC-18 | selesai | `docs/centurisk97/peta.json`, bagian Panduan dan Pengembang, generator dan uji ada (002682c01 membangun ulang) |
