# TIKET: Akun BPBD hanya melihat daerahnya

Ambil satu tiket, kerjakan hanya cakupannya. Pemeriksa bukan pengerjanya (AGENTS.md §3.2).

## Urutan

CW-00 dahulu. CW-01 (kuki, gerbang halaman, atribut) sebelum semua tiket layar. CW-02 lalu CW-03 (keduanya `src/dalops*.js`, satu per satu). CW-04 sesudah CW-02 dan CW-03. CW-05 sesudah CW-01. CW-06 lalu CW-08 (berkas sama, `public/index.html`). CW-07 dan CW-09 sesudah CW-05; tiap halaman di CW-07 dikerjakan pemiliknya sendiri, satu halaman satu pengerja.

## Tiket

| ID | Isi | Berkas | Pengerja | Pemeriksa | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- | --- |
| CW-00 | Bagian "baca dulu, baru bangun" paket ini di `AGENTS.md`; entri roster untuk `public/inti/wilayah_bpbd.*` ke `inti-layar` dan `tests/warga/cakupan_*.test.mjs` ke `warga-api`; kerangka `tests/agen/gerbang-cakupan-wilayah.test.mjs` GC-1..GC-7 dengan uji mode gagal | `AGENTS.md`, `scripts/agents/roster.json`, `tests/agen/gerbang-cakupan-wilayah.test.mjs` | `mekanik-mesin`, `penulis-gerbang` | `higiene-repo` | `npm run agents:build`, `npm run uji:agen`; `ilmu.mjs pemilik public/inti/wilayah_bpbd.js` menyebut `inti-layar` | - |
| CW-01 | Kuki `sesi_profil` berjalur `/`, tiap terbit dan hapus ikut menghapus tiga Path lama (D1); `akunDariProfil` dengan tolak `pin_wajib_ganti` dan isi `PROFIL_REQ` (D18); `sesiMenu` dan `bolehHalaman` mengenal BPBD (D19); `HALAMAN_BPBD` dan `arahBpbd` (D17, daftar tab Q12); gerbang halaman di `src/worker.js` sesudah pemirsa; `layaniHTML` menulis `data-bpbd-wilayah` dan `data-bpbd-tab` dengan `private, no-store`, `vary: cookie`, tanpa `ETag`, di host mana pun; pembaca pihak Monitor menerima `akunDariProfil` (K8); `saya` menambah `wilayah_bpbd`; `cakupanBpbd`, `dalamCakupanDalops`, dan perluasan `bakuKab` di `src/lapor_meja_hak.js`; rute halaman `GET /instansi/dalops`; entri registri peta situs; perbarui pernyataan tiga Path di `tests/warga/profil.test.mjs` (`:396`, `:401`) dan di profil-bpbd DESAIN-TEKNIS 4, ALGORITMA (`:106`, `:122`), ALUR (`:68`), RENCANA-UJI (UP-6, UP-25) dengan rujukan ke KEPUTUSAN-CAKUPAN K7 | `src/profil_konst.js`, `src/profil_sesi.js`, `src/profil.js`, `src/instansi.js`, `src/gerbang_halaman.js`, `src/worker.js`, `src/monitor.js`, `src/lapor_meja_hak.js`, `src/peta_situs.js`, `data/kajian-bnpb/profil-bpbd/{DESAIN-TEKNIS,ALGORITMA,ALUR,RENCANA-UJI}.md`, `tests/warga/profil.test.mjs`, `tests/warga/cakupan_gerbang.test.mjs`, `tests/warga/cakupan_dalops.test.mjs` | `warga-api` | `guard-api`, `security-reviewer` | UG-1 sampai UG-11; UC-7, UC-8, UC-14, UC-16, UC-17; GC-4, GC-7; uji pemirsa lama hijau dan uji profil lama hijau sesudah dua pernyataan Path diperbarui; `npm run uji:warga` | CW-00 |
| CW-02 | `GET /api/instansi/dalops/:jenis` tersaring dengan daftar izin kolom; catat bentuk berkas tiap jenis dari pembuatnya dan daftar izin per jenis, jenis tanpa pembuat 404 (D12); `security-reviewer` memeriksa isi nyata satu berkas tiap jenis sebelum kolom rincian Q8 dibuka; `bacaR2` bersama rute staf; ukur ukuran berkas Dalops terbesar dan waktu saring (DESAIN-TEKNIS 5) | `src/dalops.js`, `tests/warga/cakupan_dalops.test.mjs` | `warga-api` | `guard-api`, `security-reviewer` | UC-1 sampai UC-6, UC-9, UC-13, UC-15, UC-18, UC-21; GC-3 | CW-01 |
| CW-03 | Usulan langkah baca saja untuk BPBD: `terkini` dan `riwayat` tersaring, tanpa catatan, pengisi "Pusdalops BNPB" | `src/dalops_tindak.js`, `tests/warga/cakupan_dalops.test.mjs` | `warga-api` | `guard-api`, `security-reviewer` | UC-10, UC-11, UC-12, UC-19 | CW-02 |
| CW-04 | Dalops mode BPBD di peramban: dasar API, identitas dari `saya`, menu instansi, bagian staf tidak dirakit, kepala "BPBD <nama>", "Belum ada kejadian tercatat" | `public/bnpb/dalops.js` dan modul `public/bnpb/dalops_*.js` yang memanggil rute staf | `ruang-bnpb` | `inp-reviewer`, `selera-angka` | GC-6; L-1; tautan `http://localhost:8800/instansi/dalops` | CW-02, CW-03 |
| CW-05 | Modul `wilayah_bpbd.js` dan `.css` (baca atribut atau `saya`, `cocok`, saring titik ke poligon, pil); `/instansi/data-bencana` memakai wilayah akun | `public/inti/wilayah_bpbd.js`, `public/inti/wilayah_bpbd.css`, `public/bnpb/data_bencana.js`, `public/bnpb/data_bencana_halaman.js` | `inti-layar` (modul), `ruang-bnpb` (Data Bencana) | `inp-reviewer`, `selera-angka`, `security-reviewer` | UT-1 sampai UT-3, UT-5; GC-1, GC-2, GC-5; L-3; tautan `http://localhost:8800/instansi/data-bencana` | CW-01 |
| CW-06 | Peta utama: pasang modul, terbang ke daerah tanpa animasi, pil "Seluruh Indonesia" | `public/index.html` | `layar-peta` | `inp-reviewer`, `selera-angka` | L-2, L-4; UT-6; tautan `http://localhost:8800/` | CW-05 |
| CW-07 | Halaman peta bencana memasang `wilayah_bpbd.js`, satu halaman per pengerja: `/banjir` (`banjir`), `/pesisir` (`pesisir`), `/cuaca` dan `/udara` (`cuaca-udara`), `/gempa` (`gempa`), `/gunungapi` dan `/kekeringan` (`gunungapi-kering`), `/prediksi` (`prediksi`), `/monitor` (pemilik `public/monitor*`). Terbang ke daerah, saring butir berwilayah lengkap, sembunyikan angka nasional (D16); penilaian per bagian dicatat di ilmu pemilik halaman | `public/<id>/**`, `public/prediksi/**`, `public/monitor*` (pastikan lewat `ilmu.mjs pemilik`) | pemilik halaman masing-masing | `inp-reviewer`, `selera-angka` | L-7; tautan tiap halaman di `http://localhost:8800` | CW-05 |
| CW-08 | Peta utama tab: `BPBD_TAB` dari `data-bpbd-tab` sejajar `PEMIRSA` dikurangi `TAB_SEMBUNYI` (D13); tab Dalops ke `/instansi/dalops`; Operasi dan Laporan versi daerah (K9, K11); tautan `.stat a[href="/laporan"]` tetap tampil; saring isi Insight dan Simulasi (kompleks api di daerah), Berita (`prov`, `kab`), Dampak (bagian per provinsi saja), Tren (`porsi_prov` saja), sembunyikan bagian nasional (Q12, D16); catat penilaian per bagian di ilmu `layar-peta` | `public/index.html` dan modul tab berita, dampak, tren (cek `ilmu.mjs pemilik` per berkas) | `layar-peta` (berkas lain: pemiliknya) | `inp-reviewer`, `selera-angka` | UT-4; L-5; tautan `http://localhost:8800/` | CW-06 |
| CW-09 | `/lapor`: kabar resmi Alun-alun (`prov`, `kab_kode`), kejadian hari ini, dan laporan warga terverifikasi disaring ke daerah BPBD; butir yang hanya punya nama kab tanpa provinsi tidak tampil saat tersaring (klaster warga `alun_kabar.js:44`); pil wilayah | `public/lapor/alun_kabar.js`, `public/lapor/hari-ini.html` dan modul `/lapor` yang merakit daftar itu | `layar-peta` | `inp-reviewer`, `selera-angka` | UT-3; L-6; tautan `http://localhost:8800/lapor/` | CW-05 |
| CW-10 | Operasi tersaring untuk BPBD: `peta()` di `src/operasi_udara.js` menerima `akunDariProfil` dan menyaring di SQL (ALGORITMA 7); data rute baca operasi lain yang dipanggil tab Operasi (`public/operasi_peta.js`, `public/operasi_laporan.js`): yang bisa disaring sama dibuka, sisanya bagiannya tidak dirakit di mode BPBD; tab Operasi masuk daftar tab BPBD | `src/operasi_udara.js`, `src/gerbang_halaman.js`, `public/operasi_peta.js`, `public/operasi_laporan.js`, `tests/warga/cakupan_operasi.test.mjs` | `warga-api` (Worker), `layar-peta` (layar) | `guard-api`, `security-reviewer`, `inp-reviewer` | UG-12, UG-13, UG-14; L-9 | CW-01 |
| CW-11 | Laporan daerah: `/laporan` dan `/paparan` membaca `data-bpbd-wilayah` (ALGORITMA 8), kartu tab Laporan peta utama hanya yang diizinkan, `/laporan` dan `/paparan` masuk `HALAMAN_BPBD` (D20) | `public/laporan.js`, `public/paparan.js`, `public/index.html`, `src/gerbang_halaman.js` | `layar-peta`, `warga-api` (gerbang) | `inp-reviewer`, `selera-angka` | UG-15; L-8 | CW-01, CW-05 |

## Letak jawaban Q di tiket

| Q | Tiket |
| --- | --- |
| Q1 | CW-07, CW-09 |
| Q2, Q3, Q4, Q8 | CW-02 |
| Q5, Q10 | CW-03 |
| Q7 | CW-05, CW-06 |
| Q9 | CW-04 |
| Q12 | CW-01 (daftar tab), CW-08, CW-07 |
| Q13, Q14 | CW-10 |
| Q15 | CW-11 |

## Yang harus dilakukan pemilik

| Tindakan | Tiket |
| --- | --- |
| Jawab Q1 sampai Q12 (terutama Q12, daftar tab dan bagian yang disembunyikan); putuskan sebelum CW-01 bila ingin satu URL `/bnpb/dalops` untuk dua peran (DESAIN-TEKNIS A1). Bawaan sementara berlaku sampai dijawab | semua |
| Login uji BPBD di localhost diketik sendiri; akun uji BPBD perlu 3 PIC aktif dulu (alur profil-bpbd) | CW-01 sampai CW-09 |
| Tinjau `http://localhost:8800/instansi/dalops`, `/`, `/instansi/data-bencana`, `/lapor/`, halaman peta bencana, `/prediksi`, `/monitor` | CW-04 sampai CW-09 |
| Bila CW-02 mengukur saringan lewat batas CPU Worker: putuskan berkas Dalops per provinsi (DESAIN-TEKNIS A3) | CW-02 |
| Sesudah CW-01 terbit: PIC BPBD yang sedang masuk perlu memasukkan PIN sekali lagi supaya kuki profil berjalur `/` terbit (kuki lama dihapus otomatis saat itu) | CW-01 |

Tidak ada migrasi D1 dan tidak ada secret baru.

## Status 1 Des 2026

Seluruh paket masuk dalam satu commit, 4719f2c37 (118 berkas, termasuk `public/inti/wilayah_bpbd.*`, `tests/agen/gerbang-cakupan-wilayah.test.mjs`, `tests/warga/cakupan_*.test.mjs`, `tests/bnpb/dalops_bpbd.test.mjs`, `tests/inti/wilayah_bpbd.test.mjs`, `tests/lapor/cakupan_lapor.test.mjs`).

| Tiket | Status | Bukti |
| --- | --- | --- |
| CW-00 | selesai | AGENTS.md bagian 2.55, gerbang cakupan wilayah |
| CW-01 | selesai | `src/profil_sesi.js`, `src/gerbang_halaman.js`, `src/worker.js` |
| CW-02 | selesai | `src/dalops.js`, `tests/warga/cakupan_dalops.test.mjs` |
| CW-03 | selesai | `src/dalops_tindak.js` |
| CW-04 | selesai | `public/bnpb/dalops.js`, `tests/bnpb/dalops_bpbd.test.mjs` |
| CW-05 | selesai | `public/inti/wilayah_bpbd.js` dan `.css` |
| CW-06 | selesai | `public/index.html` |
| CW-07 | selesai | `cakupan.js` di `public/banjir`, `pesisir`, `cuaca`, `udara`, `gempa`, `gunungapi`, `kekeringan`, `prediksi` |
| CW-08 | selesai | `src/gerbang_halaman.js` (daftar tab per halaman), `public/index.html` |
| CW-09 | selesai | `public/lapor/cakupan.js`, `tests/lapor/cakupan_lapor.test.mjs` |
| CW-10 | selesai | `src/operasi_udara.js`, `tests/warga/cakupan_operasi.test.mjs` |
| CW-11 | selesai | `public/laporan.js`, `public/paparan.js` |

## Keadaan 11 Des 2026

Q1 sampai Q13 sudah dijawab pemilik (KEPUTUSAN-CAKUPAN K9 sampai K11, 26 Nov 2026). Q14 dan Q15 masih memakai bawaan sementara. Tidak ada commit baru untuk paket ini sesudah 4719f2c37.

Hitungan agregat di D1 produksi `poskowarga`: 553 akun BPBD masih `belum_klaim` dan belum ada akun dengan 3 PIC aktif. Artinya cakupan wilayah belum pernah dipakai PIC sungguhan; tinjauan layar baru bisa dilakukan lewat akun uji.

Tertahan pada pemilik:

- Meninjau layar di `http://localhost:8800/instansi/dalops`, `http://localhost:8800/`, dan halaman peta bencana dengan sesi PIC BPBD.
- Menyiapkan 3 PIC aktif pada satu akun uji BPBD untuk tinjauan itu (alurnya di paket profil-bpbd).
- Menjawab Q14 dan Q15 bila bawaannya ingin diubah.
- Setelah CW-01 terbit, PIC yang sedang masuk memasukkan PIN sekali lagi.
