# TIKET: Paritas Bencana (`PB-*`)

Tunduk pada `KEPUTUSAN-PARITAS.md`. Kerjakan berurutan menurut kolom "Bergantung". Ambil satu tiket, kerjakan hanya cakupannya, buktikan dengan perintah di `RENCANA-UJI.md`, lalu tiket berikutnya. Tiket layar menutup laporannya dengan tautan `http://localhost:8800/<jalur>` (AGENTS.md 3.8). Subagent tidak commit dan tidak push (AGENTS.md bagian 9); sesi induk yang commit dengan path spesifik di `main`.

Aturan kolom:

| Kolom | Arti |
| ----- | ---- |
| Pengerja | pemilik berkas menurut `node scripts/agents/ilmu.mjs pemilik <berkas>` (D11); `inti-layar` untuk `public/inti/**`, `warga-api` untuk `src/**` dan migrasi, `pipa-umum` untuk `scripts/umum/**`, `mekanik-mesin` untuk workflow dan `scripts/agents/**`, `penulis-gerbang` untuk `tests/agen/**` |
| Pemeriksa | bukan pengerja yang sama (AGENTS.md 3.2), dari AGENTS.md bagian 6; "verifier bersih" = subagent baru tanpa riwayat pekerja |
| Q menahan | Q yang bawaan sementaranya dipakai dan bisa berubah bila pemilik menjawab lain (K10: kerja jalan terus); "-" = tidak ada |
| Bukti siap | perintah pembuktian utama; kriteria lengkap di `RENCANA-UJI.md` bagian 3 |

Aturan semua tiket (PRD bagian 6): tanpa data dummy, kepala kartu nama seksi, tanpa kapital dipaksa, tanpa titik tengah, nama situs Centurisk97, satu mesin per kemampuan, tanpa nama kru, tanpa data operasi di `public/`, tanpa gerbang atau plafon yang dilemahkan. Tiket yang menyentuh migrasi menulis di laporannya: "pemilik menerapkan ke produksi" (PRD bagian 6 butir 10).

## Fase F1: fondasi generik (W1 sampai W4)

| Tiket | Fitur | Cakupan berkas | Pengerja → pemeriksa | Bergantung | Q menahan | Bukti siap |
| ----- | ----- | -------------- | -------------------- | ---------- | --------- | ---------- |
| PB-01 | Q12, ukuran PRD 8 | `scripts/agents/paritas.mjs` (baru, aturan ALGORITMA 8.2), `public/data/paritas.json` (keluaran), `docs/multi-bencana/PARITAS-2026-11-15.md` (tabel dari keluaran), hitungan acuan beku di `tests/agen/fixtures/paritas-acuan.json`, `tests/agen/paritas-hitung.test.mjs` (baru); langkah CI hanya bila berkas `docs/multi-bencana/bencana/*.md` atau `public/bencana.json` berubah, skrip `uji:paritas` di `package.json` (Q35 di RENCANA-UJI) | `mekanik-mesin` (skrip, package.json, langkah CI) + `penulis-gerbang` (fixture acuan dan uji `tests/agen/**`) → verifier bersih, `higiene-repo` | - | Q12 (dihitung ulang di tiket ini, K5 berlaku) | `node --test tests/agen/paritas-hitung.test.mjs` dan `node scripts/agents/paritas.mjs` |
| PB-02 | D12 | `public/inti/dasbor.js` `DasborA` (pegangan tarik panel kiri 200 sampai 320 px, lebar tersimpan per penonton di `localStorage` dengan try/catch), `public/inti/dasbor.css`, `tests/layar/dasbor_tarik.test.mjs` (baru) | `inti-layar` (`public/inti/**`) + `layar-peta` (`tests/layar/**`) → `inp-reviewer`, `selera-angka` | - | - | `node --test tests/layar/dasbor_tarik.test.mjs tests/agen/gerbang-dasbor.test.mjs`; tinjau `http://localhost:8800/bnpb/sitrep` |
| PB-03 | D4 | `tests/warga/pb_karhutla_tetap.test.mjs` (baru; menguji lewat rute `RUTE_OPS` dengan Miniflare, karena `awalPeriode` `src/operasi_lapangan.js:358` dan `infoKluster` `:162` tidak diekspor; tanpa menyentuh `src`) dan fixture string beku `tests/warga/fixtures/pb_karhutla_golden.json`, dibuat DARI kode sebelum refaktor; commit terpisah dan lebih awal dari PB-07 | `warga-api` (`tests/warga/**`) → verifier bersih | - | - | `node --test tests/warga/pb_karhutla_tetap.test.mjs tests/warga/operasi_lapangan.test.mjs` hijau pada kode yang belum diubah |
| PB-04 | D1, F-1 sampai F-23 (registri) | `public/bencana.json` (kunci `kemampuan`, delapan entri registri termasuk karhutla (longsor menyusul bila punya entri sendiri, Q1), semua bawaan `false`/kosong), `scripts/umum/bencana.py` (`periksa`, `bangkitkan`, tabel `JENIS_LOGBOOK_KE_BENCANA`, Q25), `src/bencana.generated.js` (dibangkitkan), `tests/agen/gerbang-bencana.test.mjs` (tambah baris kunci baru) | `pipa-umum` (bencana.py) + `inti-layar` (bencana.json) + `warga-api` (generated) + `penulis-gerbang` (gerbang-bencana) → `higiene-repo`, `guard-api` | PB-03 | Q25 | `python3 -I scripts/umum/bencana.py uji` dan `node --test tests/agen/gerbang-bencana.test.mjs` |
| PB-05 | F-1 sampai F-7 (skema) | `migrations/0130_paritas_operasi.sql` (baru; nomor dicek ulang saat tiket: `ls migrations`), `tests/warga/migrasi_beku.json` (tambah hash SETELAH pemilik menerapkan), `tests/warga/cakupan.json` (tabel baru), `tests/warga/pb_skema.test.mjs` (baru) | `warga-api` → `migrasi-idempoten` | PB-04 | - | `node --test tests/warga/pb_skema.test.mjs tests/warga/migrasi_beku.test.mjs`; laporan menulis "pemilik menerapkan ke produksi" |
| PB-06 | D8, KEAMANAN 7 | `tests/agen/gerbang-paritas.test.mjs` (baru: skema `pb_*` tanpa kolom orang, tanpa tulis `public/` di luar daftar putih, ukuran ringkas 100 KB dan lainnya 1 MB, workflow `contents: read`), `tests/agen/gerbang-d1.test.mjs` dan `fixtures/d1-sisa.json` (hanya bila daftar berkas perlu entri; plafon tidak naik) | `penulis-gerbang` → `security-reviewer`, `higiene-repo` | PB-05 | Q29 | `node --test tests/agen/gerbang-paritas.test.mjs tests/agen/gerbang-d1.test.mjs` |
| PB-07 | F-1 (H1, H2) | `src/tugas_bencana.js` (`BENCANA` longsor dan pesisir, kunci `sasaran`, `keselamatan`, `deteksi`, `SARANA`, `FASILITAS`), `src/operasi_lapangan.js:363,599` (teks dari `BENCANA`; `infoKluster` tidak berubah), `src/hak.js` (`tugasBencanaPer` dengan penangkap `tanpaTabelPb`), `src/instansi.js:335` `bencanaPer` didelegasikan, `tests/agen/fixtures/d1-sisa.json` (menyusut satu) | `warga-api` + `penulis-gerbang` (hanya `tests/agen/fixtures/d1-sisa.json`) → `guard-api`, verifier bersih | PB-03, PB-05 | - | `node --test tests/warga/pb_karhutla_tetap.test.mjs tests/warga/pb_skema.test.mjs tests/warga/instansi_bencana_layar.test.mjs tests/agen/gerbang-d1.test.mjs` |
| PB-08 | F-6 (H3) | `src/penugasan.js:42-47` (daftar periksa pesisir dan longsor; butir lain hanya yang bertanda [repo] atau [korpus] dari PRAKTIK-PENANGANAN 2.2), `tests/warga/pb_penugasan.test.mjs` (baru) | `warga-api` → `selera-angka`, `security-reviewer` | PB-07 | Q9 (butir [ingatan] tidak dipakai) | `node --test tests/warga/pb_penugasan.test.mjs tests/warga/pusdalops_operasi.test.mjs` |
| PB-09 | F-6 (H4) | `scripts/umum/tugas.py` (adaptor longsor dan pesisir, `umurMaksJam` 72, `reda` kosong), `public/data/tugas_longsor.json`, `tugas_pesisir.json` (keluaran, kontrak `tugas_<id>.json`), langkah di `.github/workflows/lintas.yml`, uji `python3 -I scripts/umum/tugas.py uji` diperluas | `pipa-umum` + `mekanik-mesin` (workflow) → `higiene-repo` | PB-07 | - | `python3 -I scripts/umum/tugas.py uji` dan `node --test tests/agen/gerbang-anggaran-cf.test.mjs` |
| PB-10 | F-2, F-7, F-4 (staf) | `src/pb_isian.js` (baru: `/api/pb/titik`, `/api/pb/titik/hapus`), `src/hak.js` (`pbTitik*`, `pbLog*`, tabel `pb_*` masuk `MATRIKS`), ekspor `tanggalSah` dan `teks` di `src/operasi_udara.js` atau `src/operasi_isian.js` tanpa ubah perilaku, `src/worker.js` (`...RUTE_PB`), `src/staf.js` `IZIN_PEMIRSA_PUSDALOPS`, `tests/warga/pb_titik.test.mjs` dan `tests/warga/cakupan.json` | `warga-api` → `guard-api`, `security-reviewer` | PB-05, PB-06, PB-07 | Q3 | `node --test tests/warga/pb_titik.test.mjs tests/agen/gerbang-d1.test.mjs tests/agen/gerbang-d1-pindai.test.mjs` |
| PB-11 | F-4, Q3, Q19, Q30 | `src/pb_isian.js` fungsi `penulis(env, req, prov, kab)` (akun instansi pemprov, pemkab, pemkot aktif, `prov` akun, kab lewat `kunci_wilayah`), tabel pemetaan kab dibangkitkan dari `scripts/umum/nama_wilayah.py` ke `src/bencana.generated.js` atau berkas data setara, `tests/warga/pb_hak.test.mjs` (baru, matriks KEAMANAN 2) | `warga-api` + `pipa-umum` (pemetaan) → `guard-api`, `security-reviewer` | PB-10 | Q3, Q19, Q30 | `node --test tests/warga/pb_hak.test.mjs` |
| PB-12 | F-3 (rute) | `src/pb_isian.js` rute renlap (`POST /api/pb/renlap`, `/selesai` HMAC, `/terbit`, `/selesai-tandai`, `GET /api/pb/renlap`, `/berkas`), `src/hak.js` (`pbRenlap*`), R2 tulis sekali, `tests/warga/pb_renlap.test.mjs`, `tests/warga/cakupan.json` | `warga-api` → `guard-api`, `security-reviewer` | PB-10, PB-11 | Q26 | `node --test tests/warga/pb_renlap.test.mjs` |
| PB-13 | F-3 (mesin) | `scripts/umum/renlap.py` (baru: penilai `SKOR[bencana]`, subperintah `buat` dan `uji`), `scripts/umum/renlap_keluaran.py` (KML, GPX, teks WA, PDF diekstrak dari `scripts/operasi/renlap.py` dan `renlap_pdf.py`), `scripts/operasi/bobot_renlap.json` (bagian per bencana, label HIPOTESIS) | `pipa-umum` + `pipa-data` (ekstraksi di `scripts/operasi`) → `validasi-model`, verifier bersih | PB-03 | - | `python3 -I scripts/umum/renlap.py uji` dan `python3 -I scripts/operasi/renlap.py uji` (keluaran karhutla byte-identik) |
| PB-14 | F-3 (workflow) | `.github/workflows/renlap-pb.yml` (baru, `permissions: contents: read`, `concurrency`, `timeout-minutes: 15`, masukan lewat `env:`), pemicu `workflow_dispatch` di `src/pb_isian.js` memakai `GITHUB_TOKEN` yang ada, uji statis di `tests/agen/gerbang-paritas.test.mjs` | `mekanik-mesin` + `warga-api` → `higiene-repo`, `security-reviewer` | PB-12, PB-13 | - | `node --test tests/agen/gerbang-paritas.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-15 | F-3 (banjir) | `scripts/operasi/renlap_banjir.py` ditarik ke `scripts/umum/renlap.py` lalu dihapus di tiket yang sama setelah keluaran identik diuji; `docs/multi-bencana/bencana/banjir.md` baris renlap | `pipa-data` + `pipa-umum` → `validasi-model` | PB-13 | - | `python3 -I scripts/umum/renlap.py uji` (kasus banjir identik dengan fixture lama) dan `node --test tests/banjir/*.test.mjs` |
| PB-16 | F-5 | `src/pb_isian.js` (`POST /api/pb/hasil`, `GET /api/pb/kepatuhan`), `src/hak.js` (`pbHasil*`), `tests/warga/pb_hasil.test.mjs` | `warga-api` → `guard-api`, `selera-angka` | PB-12 | - | `node --test tests/warga/pb_hasil.test.mjs` |
| PB-17 | F-2, F-7 (layar) | `public/inti/pb_titik.js` (baru: daftar sarana, peta fasilitas, form isian), `public/inti/dasbor.css` (varian `.db-jenis` bila perlu), `public/operasi.js` dan `public/operasi_laporan.js` (seksi), `tests/layar/pb_titik.test.mjs` (baru), gerbang `gerbang-kartu-std`, `gerbang-tanpa-kesimpulan`, `gerbang-tinjau-lokal` | `inti-layar` (`public/inti/**`) + `layar-peta` (`public/operasi*.js`, `tests/layar/**`) → `inp-reviewer`, `selera-angka` | PB-10, PB-02 | - | `node --test tests/layar/pb_titik.test.mjs tests/agen/gerbang-kartu-std.test.mjs tests/agen/gerbang-tanpa-kesimpulan.test.mjs`; tinjau `http://localhost:8800/operasi` |
| PB-18 | F-1, F-3, F-5 (layar) | `public/inti/renlap.js` (baru: kartu renlap, versi, PDF, KML, GPX, teks WA, hasil dan kepatuhan; kode alasan `sudah_aman` dari CHECK 0130 tidak pernah tampil apa adanya, labelnya "tidak diperlukan lagi" karena kata "aman" dilarang; `belum_diisi` tampil terpisah dari tidak didatangi), pemilih jenis di `public/operasi_laporan.js`, tab `operasi` per bencana lewat registri, `tests/layar/pb_renlap.test.mjs`; kartu kluster api tidak dirender untuk jenis lain | `inti-layar` + `layar-peta` → `inp-reviewer`, `selera-angka` | PB-12, PB-16, PB-17 | - | `node --test tests/layar/pb_renlap.test.mjs`; tinjau `http://localhost:8800/operasi` |
| PB-19 | F-13, F-19 (data) | `scripts/umum/pb_ringkas.py` (baru: `buat`, `uji`), `public/data/ringkas/<id>.json` (delapan entri registri termasuk karhutla (longsor menyusul bila punya entri sendiri, Q1), paling besar 100 KB), blok `laporan_berkala` (nama kunci dari `data/kajian-bnpb/laporan-berkala/DESAIN-TEKNIS.md`; bila belum ada, blok ditunda dan dicatat, tidak dikarang), langkah di workflow data tiap bencana dan sekali per hari di `lintas.yml` | `pipa-umum` + `mekanik-mesin` → `selera-angka`, `validasi-model` | PB-04 | - | `python3 -I scripts/umum/pb_ringkas.py uji` dan `node --test tests/agen/gerbang-paritas.test.mjs` |
| PB-20 | F-8 sampai F-13, F-15, F-20 (skema) | `migrations/0131_paritas_dokumen.sql` (baru; nomor dicek ulang), `tests/warga/migrasi_beku.json`, `tests/warga/cakupan.json`, `tests/warga/pb_skema.test.mjs` (diperluas) | `warga-api` → `migrasi-idempoten` | PB-05 | - | `node --test tests/warga/pb_skema.test.mjs tests/warga/migrasi_beku.test.mjs`; "pemilik menerapkan ke produksi" |
| PB-21 | D13 (F-14 skema) | migrasi baru bernomor berikutnya yang kosong sesudah PB-20 (cek `ls migrations`; Q36), isinya hanya `CREATE TABLE IF NOT EXISTS peringatan_x` dan `CREATE INDEX IF NOT EXISTS peringatan_x_aktif` (rancangan DESAIN-TEKNIS 3.4; tabel `peringatan` lama tidak disentuh), fungsi tulis dan baca UNION ALL di `src/hak.js`, jalur jenis baru di `src/peringatan.js`, `tests/warga/peringatan.test.mjs` dan `tests/warga/pb_skema.test.mjs`, entri `tests/warga/cakupan.json` | `warga-api` → `migrasi-idempoten` (wajib), `guard-api` | PB-20 | - | `node --test tests/warga/peringatan.test.mjs tests/warga/pb_skema.test.mjs tests/warga/migrasi_beku.test.mjs`; migrasi jalan dua kali tanpa galat, UNION ALL dan `EXPLAIN` SEARCH per cabang; "pemilik menerapkan ke produksi" |
| PB-22 | F-8, F-9, F-10 (rute) | `src/pb_dokumen.js` (baru: rakit, bekukan, daftar, berkas), `src/hak.js` (`pbDokumen*`), pemindai nomor telepon dan NIK (422), R2 `dokumen/...` tulis sekali, `tests/warga/pb_dokumen.test.mjs`, `tests/warga/cakupan.json` | `warga-api` → `guard-api`, `security-reviewer` | PB-20, PB-19 | Q23, Q31, Q32, Q33 | `node --test tests/warga/pb_dokumen.test.mjs` |
| PB-23 | F-10 | `scripts/umum/laporan_kejadian.py` (`MODUL` longsor, pesisir, gunung api, gempa lengkap; `BATASAN_MODUL` diperbarui), `public/data/laporan_kejadian/*.json`, uji `python3 -I scripts/umum/laporan_kejadian.py uji` | `pipa-umum` → `validasi-model`, `selera-angka` | PB-19 | Q23 | `python3 -I scripts/umum/laporan_kejadian.py uji` |
| PB-24 | F-8 sampai F-10 (layar) | `public/inti/dokumen.js` (baru), `public/bnpb/sitrep.html` dan `sitrep.js` (pembuat dokumen dilebur, Q13), `tests/layar/pb_dokumen.test.mjs`, gerbang dasbor, kartu, kesimpulan | `inti-layar` (`public/inti/dokumen.js`) + `ruang-bnpb` (`public/bnpb/sitrep.*`) + `layar-peta` (`tests/layar/**`) → `inp-reviewer`, `selera-angka` | PB-22, PB-23, PB-02 | Q13 | `node --test tests/layar/pb_dokumen.test.mjs tests/agen/gerbang-dasbor.test.mjs`; tinjau `http://localhost:8800/bnpb/sitrep` |
| PB-25 | F-12 | `scripts/siklus/arsip_kejadian.py` (awalan B, C, D, E, P, U, V dari `bencana.json kejadian.awalan`), `public/siklus/renkon.js` (penunjuk dokumen `renkon_peta`), `tests/siklus/*.test.mjs` | `siklus` → `validasi-model`, `selera-angka` | PB-20 | - | `npm run uji:siklus` |
| PB-26 | F-14 (fondasi) | `src/peringatan.js` (produsen jenis baru WAJIB lewat `tulisPeringatan` ke `peringatan_x`, bukan `tulis()`/`MASUK` ke tabel lama, dengan sumber `DETEKSI` bukan `DETEKSI_D1`, karena INSERT OR IGNORE diam pada CHECK; uji: produsen jenis baru menulis ke `peringatan_x`; penilai F2 memakai sumber resmi hanya dari daftar tetap per jenis di `peringatanJenisBaru`, sumber lain jatuh ke kata Deteksi, dengan uji sumber tak dikenal; daftar jenis, `CAP_KATEGORI`, `CAP_PASTI`, `senderName` jujur), `src/ews.js` (kerangka penilai jenis baru tanpa menyala), `tests/warga/ews.test.mjs` dan `tests/warga/peringatan.test.mjs` | `warga-api` → `guard-api`, `validasi-model` | PB-21 | Q17, Q18 | `node --test tests/warga/ews.test.mjs tests/warga/peringatan.test.mjs` |
| PB-27 | F-15 | `public/ews_tindakan.js` (`tugasUntuk(bencana, t, peran)`), `public/inti/peringatan.js` (checklist), `src/pb_isian.js` (`GET` dan `POST /api/pb/tindakan`), `src/hak.js` (`pbTindakan*`), `public/inti/tangga_tugas.js`, `tests/warga/pb_tindakan.test.mjs`, `tests/layar/pb_tindakan.test.mjs` | `warga-api` (rute, `tests/warga/**`) + `layar-peta` (`public/ews_tindakan.js`, `tests/layar/**`) + `inti-layar` (`public/inti/**`) → `inp-reviewer`, `guard-api` | PB-20, PB-02 | Q20 | `node --test tests/warga/pb_tindakan.test.mjs tests/layar/pb_tindakan.test.mjs` |
| PB-28 | F-20 (rute) | `src/pb_ringkas.js` (baru: `GET /api/pb/papan-sk`), `src/hak.js` (`papanSk`), `scripts/umum/status_darurat.py` (jenis gunung api, udara, kekeringan; saran), `tests/warga/pb_papan_sk.test.mjs` | `warga-api` + `pipa-umum` → `guard-api`, `validasi-model` | PB-20 | Q5, Q27 | `node --test tests/warga/pb_papan_sk.test.mjs` dan `python3 -I scripts/umum/status_darurat.py uji` |
| PB-29 | F-20 (layar) | `public/bnpb/siaga.html` dan `siaga.js` (papan dilebur; tinjau tumpang tindih dulu dan catat hasilnya), `public/inti/papan_sk.js`, `tests/layar/pb_papan_sk.test.mjs`, gerbang dasbor | `inti-layar` (`public/inti/papan_sk.js`) + `ruang-bnpb` (`public/bnpb/siaga.*`) + `layar-peta` (`tests/layar/**`) → `inp-reviewer`, `selera-angka` | PB-28 | Q13 | `node --test tests/layar/pb_papan_sk.test.mjs tests/agen/gerbang-dasbor.test.mjs`; tinjau `http://localhost:8800/bnpb/siaga` |
| PB-30 | F-18, F-19 (rute) | `src/pb_ringkas.js` (`GET /api/pb/ringkas`, cache isolate 5 menit berkunci hak dan wilayah, `LIMIT 500`), `src/hak.js`, `tests/warga/pb_ringkas.test.mjs` | `warga-api` → `guard-api`, `security-reviewer` | PB-16, PB-28 | - | `node --test tests/warga/pb_ringkas.test.mjs` |
| PB-31 | F-18 (layar) | `public/bnpb/pimpinan.html`, `pimpinan.js` (baru), `public/inti/dasbor_pimpinan.js` (baru), saringan jenis jamak (Q14), `tests/agen/gerbang-dasbor.test.mjs` (`LAYAR`, `MODEL_A`), `gerbang-kartu-std`, `gerbang-tanpa-kesimpulan`, `gerbang-tinjau-lokal`, `tests/layar/pb_pimpinan.test.mjs` | `ruang-bnpb` (`public/bnpb/pimpinan.*`) + `inti-layar` (`public/inti/dasbor_pimpinan.js`) + `penulis-gerbang` (entri gerbang) + `layar-peta` (`tests/layar/**`) → `inp-reviewer`, `selera-angka` | PB-19, PB-29, PB-30, PB-02 | Q2, Q13, Q14, Q15, Q16 | `node --test tests/agen/gerbang-dasbor.test.mjs tests/layar/pb_pimpinan.test.mjs`; tinjau `http://localhost:8800/bnpb/pimpinan` |
| PB-32 | Gerbang F2 (D4, DESAIN-TEKNIS 9) | pengukuran `wrangler d1 insights` baca per muat dashboard dan renlap, hasil dicatat di `docs/OUTSTANDING.md`; cache dinaikkan ke 15 menit bila lebih dari 1 juta baris per hari | `warga-api` → `guard-api` | PB-31 | - | angka terukur tertulis; `node --test tests/agen/gerbang-d1-pindai.test.mjs` |

Syarat selesai F1 (PRD bagian 7): hitungan ADA karhutla dan banjir tidak turun (PB-01 dibandingkan dengan acuan), uji generik hijau, pemilik meninjau di `http://localhost:8800`.

## Fase F2: pasang per bencana (D5)

Tiap bencana dua tiket: "a" menyalakan operasi, renlap, dan sarana (W1); "b" menyalakan peringatan, tangga, dokumen, dan ringkas (W2 sampai W4). Registri `kemampuan` di `public/bencana.json` diubah di tiket itu, tanpa percabangan baru di kode layar. Syarat selesai tiap bencana: Belum = 0 pada hitung ulang PB-01 untuk komponen yang tidak tertahan Q.

| Tiket | Bencana | Cakupan berkas | Pengerja → pemeriksa | Bergantung | Q menahan | Bukti siap |
| ----- | ------- | -------------- | -------------------- | ---------- | --------- | ---------- |
| PB-33-0 | Longsor: entri registri sendiri (Q1) | `public/bencana.json` entri `longsor` (awalan E, `layar` tab di `/banjir`, `model_status` hipotesis, semua kemampuan mati) dan `src/bencana.generated.js`; rambatan yang wajib selesai di tiket yang sama (dicoba 15 Nov, patch di catatan sesi `pb33-registri-longsor.patch`): `lapor_bahaya` longsor pindah dari banjir sehingga alur laporan warga berubah (keputusan pemilik dulu atau tetap di banjir dengan pengecualian keunikan di `bencana.py`), seed `foto_kategori` longsor lewat migrasi baru, enum bencana Worker, jejak HAL, korban, `SKOR.longsor`, gerbang-bencana (tabel tahap dan pengecualian `JENIS_LOGBOOK_KE_BENCANA`), uji halaman per id registri untuk entri ber-`layar` | `inti-layar` + `warga-api` (migrasi, enum) + `pipa-umum` (`SKOR.longsor`, `bencana.py`) + `penulis-gerbang` → `migrasi-idempoten`, `guard-api`, `validasi-model` | PB-32 | Q1, Q41 | semua uji yang mencacah registri hijau tanpa pengecualian baru selain entri ber-`layar` |
| PB-33 | Longsor a | `public/bencana.json` (operasi, renlap sarana alat berat dan SAR, bobot), `scripts/operasi/bobot_renlap.json` (bagian longsor, HIPOTESIS; milik `pipa-data`), `SKOR.longsor` di `scripts/umum/renlap.py`, `scripts/longsor/**` bila perlu data target, tab di `/banjir` (`public/banjir/longsor.js`, milik `banjir`; Q1) | `longsor` (`scripts/longsor/**`) + `pipa-umum` (`SKOR.longsor`) + `pipa-data` (`bobot_renlap.json`) + `banjir` (tab di `/banjir`) + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-09, PB-32 | Q1 | `python3 -I scripts/umum/renlap.py uji`, `node --test tests/longsor/longsor.test.mjs tests/warga/pb_renlap.test.mjs`; tinjau `http://localhost:8800/banjir` |
| PB-34a | Longsor b: peringatan dan tangga (F-14, F-15) | `src/ews.js` penilai longsor dari status longsor kecamatan (kunci `l` di `status.json`), `sumber_jenis = "hipotesis"` sampai PB-49 lolos: tampil di layar, tidak dikirim keluar (Q17); `public/ews_tindakan.js` kamus longsor per wilayah; tulis ke `peringatan_x` hanya untuk sumber bukan hipotesis | `warga-api` + `layar-peta` → `validasi-model`, `guard-api` | PB-33, PB-26, PB-27 | Q17 | `node --test tests/warga/ews.test.mjs` |
| PB-34b | Longsor b: ringkas, saran status, dokumen (F-13, F-19) | `public/bencana.json` (kunci `ews`, `tangga`, `dokumen`, `dasbor` longsor), `scripts/umum/saran_status.py` (`sinyal_longsor`: saran, bukan SK), `public/data/ringkas/longsor.json` dengan pil hipotesis (keluaran PB-19), dokumen sitrep, renops, laporan KIB lewat modul longsor di `laporan_kejadian.py` (PB-23); Dalops longsor sudah ada di `src/dalops.js`, tidak diubah | `inti-layar` + `pipa-umum` → `validasi-model`, `selera-angka` | PB-34a, PB-23 | Q17 | `node --test tests/warga/pb_dokumen.test.mjs` dan `python3 -I scripts/umum/pb_ringkas.py uji` |
| PB-35 | Pesisir a | registri pesisir (Q25), sarana perahu dan alat berat, `SKOR.pesisir` (transek kritis `abrasi.py`), jenis tugas pesisir | `pesisir` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-09, PB-32 | Q25 | `python3 -I scripts/umum/renlap.py uji`, `node --test tests/pesisir/layar.test.mjs tests/warga/pb_renlap.test.mjs`; tinjau `http://localhost:8800/pesisir` |
| PB-36a | Pesisir b: peringatan dan tangga (F-14, F-15) | `src/ews.js` penilai gelombang BMKG diteruskan (label BMKG, tanpa hitungan sendiri; abrasi hanya kartu), kamus `pesisir` di `public/ews_tindakan.js` | `warga-api` + `layar-peta` → `validasi-model`, `guard-api` | PB-35, PB-26, PB-27 | Q9 | `node --test tests/warga/ews.test.mjs` |
| PB-36b | Pesisir b: Pantau Dalops (F-16) | `scripts/data/dalops_banjir.py:36` (rob pesisir), `public/bnpb/dalops.js` (saringan dan kartu pesisir); `src/dalops.js:28-33` hanya bila rute `gelombang` yang sudah ada belum mencakup abrasi (dicek di awal tiket; bila perlu, satu sesi `warga-api` terpisah); tanpa rute dan tabel baru (AGENTS 2.11) | `pipa-data` + `ruang-bnpb` → `inp-reviewer`, `selera-angka` | PB-35 | - | `node --test tests/warga/dalops.test.mjs`; tinjau `http://localhost:8800/bnpb/dalops` |
| PB-36c | Pesisir b: abrasi terjadwal, ringkas, dokumen | `scripts/pesisir/abrasi.py` terjadwal dan terbukti jalan (workflow `statis.yml` atau `lintas.yml`, berkas data lebih muda dari 400 hari), `public/bencana.json` (kunci pesisir), ringkas pesisir (keluaran PB-19), dokumen laporan KIB lewat modul pesisir di `laporan_kejadian.py` (PB-23) | `pesisir` + `mekanik-mesin` (workflow) → `validasi-model`, `higiene-repo` | PB-36a, PB-23 | - | `python3 -I scripts/pesisir/abrasi.py uji` dan `node --test tests/pesisir/layar.test.mjs` |
| PB-37 | Udara a | registri udara (masker, ruang udara bersih, K5), `SKOR.udara` dari `scripts/udara/dampak_udara.py`, jenis sarana `masker` dan `ruang_udara_bersih` | `cuaca-udara` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-32 | Q4 | `python3 -I scripts/umum/renlap.py uji` dan `node --test tests/udara/layar.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-38a | Udara b: peringatan dan tangga (F-14, F-15) | `src/ews.js` penilai PM2,5 (BMKG dan OpenAQ, ISPU bila terjangkau; pemetaan tingkat BAWAAN SEMENTARA Q37), kamus `udara` di `public/ews_tindakan.js`, kesegaran 6 jam (ALGORITMA 7.2) | `warga-api` + `layar-peta` → `validasi-model`, `guard-api` | PB-37, PB-26, PB-27 | Q24, Q37 | `node --test tests/warga/ews.test.mjs` |
| PB-38b | Udara b: Pantau Dalops (F-16) | `src/dalops.js:31` jenis udara, `public/bnpb/dalops.js` saringan udara; tanpa rute dan tabel baru selain jenis (AGENTS 2.11) | `warga-api` + `ruang-bnpb` → `guard-api`, `inp-reviewer` | PB-37 | - | `node --test tests/warga/dalops.test.mjs`; tinjau `http://localhost:8800/bnpb/dalops` |
| PB-38c | Udara b: ringkas dan dokumen | `public/bencana.json` (kunci udara), ringkas udara (keluaran PB-19), dokumen sitrep, renops, laporan KIB; `public/data` PM2,5 dari `scripts/udara/**` bila adaptor ringkas butuh bidang baru | `cuaca-udara` + `pipa-umum` → `validasi-model`, `selera-angka` | PB-38a | Q24 | `python3 -I scripts/umum/pb_ringkas.py uji` dan `node --test tests/udara/*.test.mjs` |
| PB-39 | Kekeringan a | registri kekeringan (tangki, sumber air), `SKOR.kekeringan`, tugas kekeringan (`embung.py`) | `gunungapi-kering` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model` | PB-18, PB-32 | - | `python3 -I scripts/umum/renlap.py uji` dan `node --test tests/kekeringan/sim_tanggap.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-40 | Kekeringan b | penilai EWS dari `kekeringan_wilayah.json` dengan `sumber_jenis = hipotesis` (tidak dikirim keluar, Q17), kamus `kekeringan`, dokumen, ringkas dengan pil hipotesis | `gunungapi-kering` + `warga-api` + `layar-peta` (`public/ews_tindakan.js`) + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `guard-api` | PB-39, PB-26, PB-27 | Q17, Q18 | `node --test tests/warga/ews.test.mjs` (kasus hipotesis tidak masuk CAP) |
| PB-41 | Cuaca a | registri cuaca (terpal, atap darurat, alat berat, K5), `SKOR.cuaca`, tugas cuaca | `cuaca-udara` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-32 | Q4 | `python3 -I scripts/umum/renlap.py uji` dan `node --test tests/cuaca/sim_dampak.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-42 | Cuaca b | **SELESAI 17 Nov 2026.** kamus tangga cuaca di `public/ews_tindakan.js` kini bersumber per butir (BNPB Buku Saku Tanggap Tangkas Tangguh 2012, bagian Angin Puting Beliung, Banjir, Gelombang Pasang); butir tanpa sumber dibuang; registri cuaca `ews.kunci` [cuaca] dan `ews.tangga` menyala; ringkas dan papan SK cuaca sudah menyala; skor renlap cuaca sudah berlabel hipotesis (uji balik hujan 50 mm belum lolos); `dokumen` tetap mati (menunggu migrasi 0131 di produksi); selisih skala tingkat email dan tangga dicatat di ALGORITMA; uji `tests/cuaca/pb42.test.mjs`. Rencana awal: checklist tangga cuaca per wilayah, dokumen, ringkas (pil hipotesis bila POD hujan 50 mm belum lolos), papan SK | `cuaca-udara` + `warga-api` + `layar-peta` (`public/ews_tindakan.js`) + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `inp-reviewer` | PB-41, PB-27, PB-28 | Q17 | `node --test tests/warga/ews.test.mjs tests/warga/pb_tindakan.test.mjs` |
| PB-43 | Gempa dan tsunami a | registri gempa (SAR runtuhan, tenda, air, K5; tsunami tanpa tingkat 1), `SKOR.gempa` dari `scripts/umum/paparan_bangunan.py`, aset udara dari isian manual | `gempa` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-32 | Q4 | `python3 -I scripts/umum/renlap.py uji` dan `node --test tests/gempa/*.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-44 | Gempa dan tsunami b | **SELESAI 17 Nov 2026.** kamus tangga gempa dan tsunami di `public/ews_tindakan.js` kini bersumber per butir (BMKG "Petunjuk Keselamatan Gempabumi dan Tsunami", BNPB Buku Saku Tanggap Tangkas Tangguh 2012); butir tanpa sumber dibuang (minimal 3 km, lantai 3, naik motor, listrik dan gas, 112); registri gempa `ews.kunci` [gempa, tsunami] dan `ews.tangga` menyala; penjaga umur data harian gempa `cek_basi.py gempa` di `gempa.yml`; saran status tanpa Siaga dan modul gempa `laporan_kejadian.py` sudah ada sejak PB-23; `dokumen` tetap mati seperti bencana lain (menunggu migrasi 0131 di produksi); uji `tests/gempa/pb44.test.mjs`. Catatan: nomor butir tangga berubah, jadi centang `pb_tindakan` dari peringatan gempa yang masih aktif saat deploy bisa menunjuk butir lain. Rencana awal: checklist tangga per wilayah, `laporan_kejadian.py` modul gempa lengkap, dokumen, ringkas, perbaikan data basi gempa (F-30), saran status gempa tetap tanpa Siaga | `gempa` + `warga-api` + `layar-peta` (`public/ews_tindakan.js`) + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `guard-api` | PB-43, PB-23, PB-27 | - | `node --test tests/warga/ews.test.mjs tests/gempa/*.test.mjs` |
| PB-45 | Gunung api a | registri gunungapi (barak, masker, truk), `SKOR.gunungapi` dari `scripts/gunungapi/risiko.py` dan `pop_grid.py` 39 gunung terjadwal, jenis tugas | `gunungapi-kering` + `pipa-umum` + `inti-layar` (satu baris registri `public/bencana.json`) → `validasi-model`, `selera-angka` | PB-18, PB-32 | - | `python3 -I scripts/umum/renlap.py uji` dan `node --test tests/gunungapi/sim_tanggap.test.mjs tests/warga/pb_renlap.test.mjs` |
| PB-46a | Gunung api b: peringatan dan tangga (F-14, F-15) | `src/ews.js` penilai kenaikan level PVMBG (**[BAWAAN SEMENTARA, Q37]** hanya kenaikan memicu), kamus `gunungapi` di `public/ews_tindakan.js` | `warga-api` + `layar-peta` → `validasi-model`, `guard-api` | PB-45, PB-26, PB-27 | Q9, Q37 | `node --test tests/warga/ews.test.mjs` |
| PB-46b | Gunung api b: Pantau Dalops (F-16) | `scripts/data/dalops_kabar.py:23` `AMBANG` gunung api, `public/bnpb/dalops.js:21-29` saringan; `src/dalops.js` hanya bila jenis belum ada (satu sesi `warga-api` terpisah bila perlu) | `pipa-data` + `ruang-bnpb` → `inp-reviewer`, `selera-angka` | PB-45 | - | `node --test tests/warga/dalops.test.mjs`; tinjau `http://localhost:8800/bnpb/dalops` |
| PB-46c | Gunung api b: ringkas dan dokumen | `public/bencana.json` (kunci gunungapi), ringkas gunung api (keluaran PB-19; kesegaran 48 jam), dokumen sitrep, renops, laporan KIB (modul gunung api di PB-23) | `gunungapi-kering` + `pipa-umum` → `validasi-model`, `selera-angka` | PB-46a, PB-23 | - | `python3 -I scripts/umum/pb_ringkas.py uji` dan `node --test tests/gunungapi/sim_tanggap.test.mjs` |
| PB-47 | Banjir (dan rob) | `public/bencana.json` (entri banjir: menyalakan semua kunci `kemampuan`), `public/banjir/data/validasi.json` (basi sejak 13 Okt: ditulis ulang oleh skrip uji balik banjir yang dijalankan, nama skripnya dicek di `ilmu.mjs baca banjir`; tidak disunting tangan), `public/data/ringkas/banjir.json` (keluaran PB-19, tidak disunting tangan), `public/ews_tindakan.js` (hanya bila butir banjir belum selengkap `tindakanUntuk`); tidak ada berkas kode lain | `banjir` + `inti-layar` + `layar-peta` (`public/ews_tindakan.js`, hanya bila disentuh) → `validasi-model`, `inp-reviewer` | PB-15, PB-27, PB-31 | - | `node --test tests/banjir/*.test.mjs tests/warga/ews.test.mjs` dan `node scripts/agents/paritas.mjs` |
| PB-48 | Penutup F2 | hitung ulang paritas semua bencana, `docs/multi-bencana/bencana/*.md` baris diperbarui dari bukti, ADA karhutla dan banjir dibandingkan acuan | `mekanik-mesin` → verifier bersih, `higiene-repo` | PB-33 sampai PB-47 | Q12 | `node scripts/agents/paritas.mjs` dan `node --test tests/agen/paritas-hitung.test.mjs` |

## Fase F3: lanjutan (W5, W6, W7)

| Tiket | Fitur | Cakupan berkas | Pengerja → pemeriksa | Bergantung | Q menahan | Bukti siap |
| ----- | ----- | -------------- | -------------------- | ---------- | --------- | ---------- |
| PB-49 | F-24 longsor | `scripts/longsor/**` (pembagian waktu kronologis, ambang dipilih di periode latih), laporan uji balik `{auc, klimatologi, lolos}` | `longsor` → `validasi-model` | PB-34b | - | `node --test tests/longsor/longsor.test.mjs` dan uji balik `python3 -I scripts/longsor/<uji balik>.py uji` (nama dicek di `ilmu.mjs baca longsor`) |
| PB-50 | F-24 cuaca | uji balik hujan 50 mm ke atas, POD dan FAR lawan persistensi dan klimatologi | `cuaca-udara` → `validasi-model` | PB-42 | - | `python3 -I scripts/cuaca/<uji balik>.py uji` dan `node --test tests/cuaca/sim_dampak.test.mjs` |
| PB-51 | F-25 | `scripts/prediksi/catat.py:16-20`, `nilai.py:7-8` kode `GNA` dan `KEK` bila ada prakiraan bersumber; kartu prospektif semua bencana | `prediksi` → `validasi-model`, `selera-angka` | PB-46c, PB-40 | - | `npm run uji:prediksi` |
| PB-52 | F-26 | `scripts/siklus/arsip_kejadian.py`, `public/siklus/kejadian.js` (kasus historis: kandidat dari ambang aktivasi Pusdalops logbook pada 10 tahun terakhir, Q23, tanpa ambang baru) | `siklus` → `validasi-model`, `selera-angka` | PB-25 | Q23 | `npm run uji:siklus` |
| PB-53 | F-27 | `public/inti/tren.css`, komponen tren di `public/inti`, `scripts/umum/iklim_outlook.py`, `outlook12.py` (deret paling sedikit 60 bulan, regresi dan selang 95 persen, tooltip) | `inti-layar` + `pipa-umum` → `validasi-model`, `inp-reviewer` | PB-48 | - | `node --test tests/layar/pb_tren.test.mjs` dan `python3 -I scripts/umum/iklim_outlook.py uji` |
| PB-54a | F-28 (komponen) | `public/inti/cerita.js` (baru), `tests/layar/pb_cerita.test.mjs` (baru) | `inti-layar` + `layar-peta` → `selera-angka`, `inp-reviewer` | PB-48 | - | `node --test tests/layar/pb_cerita.test.mjs` |
| PB-54b | F-28 (halaman metode) | tepat tujuh berkas, satu sesi per pemilik: `public/cuaca/metode.js` dan `public/udara/metode.js` (`cuaca-udara`), `public/gunungapi/metode.js` dan `public/kekeringan/metode.js` (`gunungapi-kering`), `public/gempa/metode.js` (`gempa`), `public/banjir/metode.js` bagian longsor (`banjir`), serta `public/pesisir/metode.js` (baru, `pesisir`); tiap berkas hanya memakai komponen `cerita.js`, tanpa kalimat kesimpulan di kepala kartu | pemilik tiap berkas (lima sesi, satu pemilik per sesi) → `selera-angka` | PB-54a | - | `node --test tests/layar/pb_cerita.test.mjs`; tinjau halaman bencana terkait |
| PB-55 | F-21 | `scripts/umum/ekonomi.py`, `public/data/ekonomi/<id>.json`, `public/inti/ekonomi.js`, berkas tarif dengan tiga isian wajib | `pipa-umum` + `inti-layar` → `validasi-model`, `selera-angka` | PB-49, PB-50 | Q6, Q22 | `python3 -I scripts/umum/ekonomi.py uji` dan `node --test tests/agen/gerbang-paritas.test.mjs` |
| PB-56 | F-22 | `scripts/umum/pencegahan.py`, `public/data/pencegahan/<id>.json` (butir [repo] dan [korpus] saja) | `pipa-umum` → `selera-angka` | PB-48 | Q9 | `python3 -I scripts/umum/pencegahan.py uji` |
| PB-57 | F-23 | `scripts/umum/prioritas.py`, `public/data/prioritas/<id>.json`, berkas bobot, label HIPOTESIS | `pipa-umum` → `validasi-model` | PB-49 | Q21 | `python3 -I scripts/umum/prioritas.py uji` |
| PB-58 | F-11 generator | **SELESAI 17 Nov 2026** (gempa dan kekeringan; kolom diputuskan pemilik 17 Nov: gempa M 4+, M 5+, dirasakan, M terbesar; kekeringan penduduk di HTH 31+ hari, HTH terpanjang, kabupaten HTH 31+, hujan rerata). Mesin `data/laporan-bnpb/generator/penanganan_jenis.py` dengan pembungkus `penanganan_gempa.py` dan `penanganan_kekeringan.py`; modul bersama `penanganan/*` memakai PROFIL per bencana di `kisi.py` (deck karhutla dan banjir diperiksa sama byte demi byte); pil tabel: gempa M terbesar dan jumlah M 4+ 7 hari, kekeringan kelas HTH BMKG dan hujan 7 hari; keluaran lewat `lewat_deck.bingkai`, `pdf.ke_pdf`, `serah_revisi`; kedua deck lolos `aturan_slide.py`. `harian.py` tidak punya daftar jenis penanganan, jadi tidak diubah. Rencana awal: `data/laporan-bnpb/generator/penanganan_<id>.py` (baru, satu per bencana, pola `penanganan_banjir.py`) dan satu entri per bencana di daftar jenis `data/laporan-bnpb/generator/harian.py` hanya bila daftar itu ada (219 KB: tidak ada perubahan lain); keluaran lewat `lewat_deck.serah_revisi` ke `Revisi 3/<nama deck>.pptx` dan `.pdf` (AGENTS 3.6); tidak menyunting `penanganan.py`, `penanganan_banjir.py`, `situasi_banjir.py` | `pipa-data` → verifier bersih; skill `ppt-konsultan` memeriksa `aturan_slide.py` | PB-48 | - | `python3 data/laporan-bnpb/generator/<generator>.py uji` dan `bnpb/scripts/aturan_slide.py` pada PPTX keluaran |
| PB-59 | F-11 pemicu | `scripts/wa/otomatis.mjs:42` (entri per bencana) | `wa-bot` → `guard-api` | PB-58 | - | `npm run uji:wa` |
| PB-60 | F-17 | `scripts/prediksi/tangga.py:224`, `kalender.py:9`, `public/ews_tindakan.js` (ambang dari naskah penerbit yang sudah dibaca) | `prediksi` + `layar-peta` (`public/ews_tindakan.js`) → `validasi-model` | PB-48 | Q9 (tidak dikerjakan sebelum dijawab) | `node --test tests/prediksi/tangga.test.mjs` |
| PB-61 | F-29 | satu tiket anak per data (PB-61.1, PB-61.2, dan seterusnya) dari `DATA-PUBLIK.md` berstatus Baru atau Sebagian bernilai Tinggi: `scripts/umum/<nama>.py` dengan `uji`, satu langkah workflow dengan `timeout-minutes`, satu baris `DATA-PUBLIK.md` menjadi Dipakai | `pipa-umum` + `mekanik-mesin` → `higiene-repo`, verifier bersih | PB-62 | - | `python3 -I scripts/umum/<nama>.py uji` per data |
| PB-61.1 | F-29 | A1 ISPU KLHK (Baru): **Tertahan**: ispu.menlhk.go.id tidak terjangkau dari CI (`scripts/udara/kualitas.py:9`); butuh proxy atau pengganti A132 | cuaca-udara | PB-61 | jalur akses | - |
| PB-61.2 | F-29 | A2 USGS Ground Failure (Baru): **SELESAI 25 Nov 2026**: `scripts/umum/usgs_produk.py` (kunci `longsor`, `likuefaksi`) -> `public/data/usgs_produk.json`, langkah "Panen produk USGS per gempa" di `data.yml` (5 menit); pemakai di `scripts/gempa/`, `public/longsor/` tiket lanjutan pemiliknya | pipa-umum + mekanik-mesin | PB-61 | - | `python3 -I scripts/umum/usgs_produk.py uji` |
| PB-61.3 | F-29 | A3 MOD13Q1 NDVI/EVI (Baru): **Tertahan**: NASA Earthdata butuh login; raster HDF bukan stdlib | model-sebaran / kekeringan | PB-61 | login | - |
| PB-61.4 | F-29 | A4 ERA5 pressure levels (Baru): **Tertahan**: Copernicus CDS butuh kunci; GRIB/netCDF bukan stdlib | cuaca-udara | PB-61 | kunci | - |
| PB-61.5 | F-29 | A5 Slab2 (Baru): **Tertahan**: grid besar ScienceBase, dipasang hanya bila model subduksi dikerjakan (kolom Bukti); izin unduh pemilik | gempa | PB-61 | izin unduh | - |
| PB-61.6 | F-29 | A6 SPEI Global (Baru): **Tertahan**: netCDF global (bukan stdlib), hanya pembanding SPI; izin unduh pemilik | kekeringan | PB-61 | izin unduh | - |
| PB-61.7 | F-29 | A7 GFAS emisi (Baru): **Tertahan**: Copernicus ADS butuh kunci | cuaca-udara | PB-61 | kunci | - |
| PB-61.8 | F-29 | A8 BATNAS (Baru): **Tertahan**: unduh tanahair.indonesia.go.id butuh akun; URL [perlu cek] | gempa / pesisir | PB-61 | login | - |
| PB-61.9 | F-29 | A9 GRanD (Baru): **Tertahan**: unduh lewat formulir pendaftaran Global Dam Watch; izin unduh pemilik | banjir / kekeringan | PB-61 | izin unduh | - |
| PB-61.10 | F-29 | A10 Mekanisme fokus USGS (Baru): **SELESAI 25 Nov 2026**: `scripts/umum/usgs_produk.py` (kunci `mekanisme`), satu permintaan detail dengan PB-61.2; pemakai di `scripts/gempa/guncangan.py` tiket lanjutan `gempa` | pipa-umum + mekanik-mesin | PB-61 | - | `python3 -I scripts/umum/usgs_produk.py uji` |
| PB-61.11 | F-29 | A11 Vs30 global (Baru): **Tertahan**: GeoTIFF global (bukan stdlib) dan mengubah model `scripts/gempa/guncangan.py` (perlu `validasi-model`); izin unduh pemilik | gempa | PB-61 | izin unduh | - |
| PB-61.12 | F-29 | A12 KRB gunung api (Baru): **Tertahan**: MAGMA hanya gambar tanpa lisensi (`scripts/gunungapi/magma.py:8`); butuh izin Badan Geologi | gunungapi-kering | PB-61 | lisensi | - |
| PB-61.13 | F-29 | A13 Global Mangrove Watch (Baru): **Tertahan**: raster/GeoPackage per tahun, modul pesisir; izin unduh pemilik | pesisir | PB-61 | izin unduh | - |
| PB-61.14 | F-29 | A14 WorldPop umur dan jenis kelamin (Baru): **Tertahan**: GeoTIFF per kelompok umur (bukan stdlib), puluhan berkas; izin unduh pemilik | ruang-bnpb | PB-61 | izin unduh | - |
| PB-61.15 | F-29 | A15 Katalog tsunami NCEI (Baru): **Dialihkan**: perluasan `scripts/gempa/tsunami_runup.py` (HazEL, sudah ada) ke `tsunamis/events`; logika khas tsunami tidak masuk `scripts/umum` | gempa | PB-61 | - | - |
| PB-61.16 | F-29 | B1 GDACS (Sebagian): **SELESAI (diperiksa 25 Nov 2026)**: sudah dipanen untuk EQ, TC, FL, VO, DR, WF oleh `scripts/siklus/adapter_g1.py` (`siklus.yml` langkah Panen G1); baris diubah Dipakai, tanpa skrip kedua | pipa-umum | PB-61 | - | - |
| PB-61.17 | F-29 | B2 Himawari (Sebagian): **Tidak dipasang**: kolom Bukti "tidak perlu dipasang ulang" (`scripts/udara/awan_himawari.py`) | - | PB-61 | - | - |
| PB-61.18 | F-29 | B3 PetaBencana area banjir dan pos duga (Sebagian): **Dialihkan**: perluasan `scripts/banjir/arsip_petabencana.py`; lisensi PetaBencana belum dinyatakan (`scripts/siklus/adapter_g1.py:5`) | banjir | PB-61 | lisensi | - |
| PB-61.19 | F-29 | B4 NOAA ISD per jam (Sebagian): **Ditunda**: kolom Bukti "pasang bila SYNOP BMKG kurang"; belum ada bukti kurang | cuaca-udara | PB-61 | - | - |
| PB-61.20 | F-29 | B5 ECMWF IFS terbuka (Sebagian): **Tidak dipasang**: kolom Bukti "pakai Open-Meteo saja"; GRIB bukan stdlib | - | PB-61 | - | - |
| PB-61.21 | F-29 | B6 HTH BMKG (Sebagian): **Tidak dipasang**: sumber BMKG hanya gambar; HTH dihitung sendiri (`scripts/cuaca/hth.py`) | - | PB-61 | - | - |
| PB-61.22 | F-29 | B7 Pasut BIG (Sebagian): **Ditunda**: kolom Bukti "pasang SRGI hanya bila datum BIG perlu" | banjir | PB-61 | - | - |
| PB-61.23 | F-29 | B8 Peringatan cuaca ekstrem 3 hari BMKG (Sebagian): **Dialihkan**: endpoint BMKG belum diverifikasi; perluasan `scripts/cuaca/laporan_cuaca.py` | cuaca-udara | PB-61 | jalur akses | - |
| PB-61.24 | F-29 | B9 Copernicus Marine (Sebagian): **Tertahan**: butuh akun Copernicus Marine | pesisir | PB-61 | login | - |
| PB-61.25 | F-29 | B10 International Charter (Sebagian): **Dialihkan**: perluasan `scripts/banjir/charter.py` ke semua bencana; pindah ke `scripts/umum` hanya lewat serah-terima keluaran identik | banjir | PB-61 | - | - |
| PB-61.26 | F-29 | B11 MCD64A1 (Sebagian): **Tertahan**: NASA Earthdata butuh login | pipa-data | PB-61 | login | - |
| PB-61.27 | F-29 | B12 APBD DJPK (Sebagian): **Dialihkan**: jalur unduh otomatis DJPK belum diverifikasi; pemakai `scripts/bnpb/risiko_hvc.py` | ruang-bnpb | PB-61 | jalur akses | - |
| PB-61.28 | F-29 | B13 Microsoft Buildings (Sebagian): **Tertahan**: unduh besar per ubin; satu sumber bangunan per angka (Overture dan Open Buildings tidak dijumlah); izin unduh pemilik | siklus | PB-61 | izin unduh | - |
| PB-61.29 | F-29 | B14 BPS kependudukan dan kemiskinan (Sebagian): **Tertahan**: BPS Web API butuh kunci (Keychain lokal, belum secret GitHub) | ruang-bnpb | PB-61 | kunci | - |
| PB-61.30 | F-29 | B15 ShakeMap USGS (Sebagian): **Dialihkan**: panen sudah ada (`siklus.yml` langkah Panen USGS ShakeMap, `scripts/siklus/adapter_g2.py`); sisa = validasi `scripts/gempa/guncangan.py` (kerja model) | gempa → validasi-model | PB-61 | - | - |
| PB-61.31 | F-29 | B16 OpenCelliD (Sebagian): **Tertahan**: kode siap (`scripts/umum/menara.py`), menunggu secret `OPENCELLID_KEY` | pipa-umum | PB-61 | kunci | - |
| PB-62 | F-30 CI | `tests/agen/gerbang-uji-skrip.test.mjs` (baru), satu perintah `npm run` yang menjalankan semua `scripts/umum/*.py uji` dari direktori | `penulis-gerbang` + `mekanik-mesin` → `higiene-repo` | PB-48 | - | `node --test tests/agen/gerbang-uji-skrip.test.mjs` |
| PB-63 | F-30 basi | `scripts/umum/pb_ringkas.py` (`segar`, `basi`, `mati`, ALGORITMA 7), panel kesegaran, `scripts/agents/kesegaran.py` | `pipa-umum` + `mekanik-mesin` → `validasi-model`, `selera-angka` | PB-19 | - | `python3 -I scripts/umum/pb_ringkas.py uji` dan `python3 -I scripts/agents/kesegaran.py uji` |
| PB-64 | F-31 | `public/i18n.js`, `public/i18n/en.json` untuk layar paritas | `layar-peta` + `inti-layar` → `selera-angka` | PB-48 | Q8 | `node --test tests/layar/pb_i18n.test.mjs` |
| PB-65 | F-32 | `public/tentang.html` (bagian kredit dan lisensi data per sumber, dari baris Dipakai di `docs/multi-bencana/DATA-PUBLIK.md`), laporan ukur 375 px ditulis ke `docs/OUTSTANDING.md`; perbaikan lebar hanya pada halaman yang gagal ukur, tiap halaman gagal menjadi satu tiket anak (PB-65.1, PB-65.2, dan seterusnya) yang menyebut berkas persisnya | `layar-peta` (+ pemilik berkas halaman yang gagal ukur per tiket anak) → `selera-angka`, `inp-reviewer` | PB-48 | - | ukur di emulasi 375 px dan `http://localhost:8800/<halaman>` |
| PB-66 | F-33 | mulai dengan grep ulang (hasil grep ditulis di laporan; butir yang sudah beres tidak dikerjakan): sisa dummy di `public/img/dummy/*`, `src/instansi.js:1618,1637`, `public/admin/foto.js:1,21` (bukan `src/foto.js`: baris dummy di sana adalah rute API tanpa tombol), kepala kartu kalimat temuan di `public/banjir/longsor.js:31,46,54`, dan salinan `* 2.json` nyasar; teks "Berita diperbarui tangan" dan plafon ilmu agent sudah beres per 15 Nov (cuaca-udara 39.389 byte) dan tidak dikerjakan | pengerja pemilik berkas → `higiene-repo`, `selera-angka` | PB-06 | - | `npm run uji:agen` |
| PB-67 | Penutup F3 | **SELESAI 26 Nov 2026** (hitungan dan pembanding di bagian Penutup F3 di bawah; sasaran F3 belum tercapai). hitung ulang paritas, tabel target PRD bagian 3 dibandingkan, pengecualian A34 (Q7) dan baris tertahan Q ditulis | `mekanik-mesin` → verifier bersih | PB-49 sampai PB-66 | Q7, Q12 | `node scripts/agents/paritas.mjs` |

## Fase F4: layar publik setara karhutla (W8, K12)

Dasar: audit layar 16 Nov 2026 terhadap `/gempa`, `/kekeringan`, `/gunungapi`, `/cuaca` dengan acuan laman karhutla. PB-68.x adalah perbaikan temuan audit, boleh dikerjakan lebih dulu dan bersamaan bila berkasnya tidak beririsan (K12 (d)); tiket yang menyentuh `public/inti/**` dikerjakan satu sesi pada satu waktu. PB-69 sampai PB-78 adalah pilot gempa; PB-79 menunggu pemilik menyetujui pilot di PB-78. Semua tiket layar tunduk pada aturan tampilan di bagian atas berkas ini dan ditinjau di `http://localhost:8800`.

| Tiket | Fitur | Cakupan berkas | Pengerja → pemeriksa | Bergantung | Q menahan | Bukti siap |
| ----- | ----- | -------------- | -------------------- | ---------- | --------- | ---------- |
| PB-68.1 | Perbaikan gempa | nama wilayah mentah di `public/gempa/kejadian.js` dan kartu Cerita (`public/gempa/insight.js`), memakai penulis nama yang sudah dipakai `public/gempa/sim.js`; kartu fasilitas ganda di Insight dan Dampak TIDAK diubah (K14, ditinjau di PB-82); label sumber (BMKG atau USGS) pada angka laporan harian gempa, berkas penghasilnya ditetapkan dari grep di awal tiket dan ditulis di laporan; `tests/gempa/nama_wilayah.test.mjs` (baru) | `gempa` → `selera-angka` | - | - | `node --test tests/gempa/nama_wilayah.test.mjs`; tinjau `/gempa/kejadian` |
| PB-68.2 | Perbaikan cuaca | pop-up Situasi menampilkan prakiraan 12 Nov pada 16 Nov karena `S.pr` dipasang di `public/cuaca/cuaca.js:113` sebelum `S.h0` ditetapkan di `:121`, sedangkan `siap()` di `public/cuaca/sapa.js:10` menunggu `S.pr`, `S.meta`, dan `Insight` tetapi tidak menunggu `S.h0`; kepala kartu kalimat temuan di Insight, Dampak, Tren (AGENTS.md 3.5) | `cuaca-udara` → `inp-reviewer`, `selera-angka` | - | - | `node --test tests/cuaca/sapa_hari.test.mjs` (baru: nowcast ditunda, pop-up tetap menyebut hari ini); tinjau `/cuaca` |
| PB-68.3 | Perbaikan kekeringan | `/kekeringan/data/air_minum.json` 404 dari `public/kekeringan/simulasi.js` (penghasil dicari dulu; bila tidak ada, muatan dibuang dan bagian ditulis belum tersedia); nama kab ganda Pahuwato dan Pohuwato; judul hujan 7 hari paling sedikit yang isinya tampak terbalik; tabel kab laporan kosong di 9 provinsi; teks "Memuat" yang tertinggal | `gunungapi-kering` (+ pemilik penghasil data laporan bila di luar wilayahnya) → `selera-angka` | - | - | konsol tanpa galat; tinjau `/kekeringan/simulasi`, `/kekeringan/laporan.html` |
| PB-68.4 | Perbaikan gunung api | kolom "Mulai" tab Kejadian yang berisi awal pemantauan sistem (19 Okt) untuk semua gunung; satuan ganda di judul tabel laporan ("Erupsi tercatat erupsi"); `/gunungapi/data/citra/index.json` 404; kepala kartu kalimat temuan di Insight | `gunungapi-kering` → `selera-angka` | - | - | konsol tanpa galat; tinjau `/gunungapi/kejadian` |
| PB-68.5 | Data basi | gunung api `risiko.json` (19 Okt), `paparan.json` (7 Nov, padahal `lintas.yml:205` menjadwalkannya), `rezim_letusan`, kegempaan; kekeringan `kekeringan_prakiraan.json` (19 Okt) dan uji balik (21 Okt); laporan harian cuaca dan gunung api yang tertinggal; gempa ikut PB-44 dan tidak dikerjakan di sini | pemilik skrip masing-masing (`gunungapi-kering`, `cuaca-udara`) + `mekanik-mesin` bila penyebabnya workflow → verifier bersih | - | - | `gh run list` per workflow; tanggal `dibuat` tiap berkas |
| PB-68.10 | Kebekuan data tak terlihat di CI | temuan PB-68.5 (16 Nov): langkah `continue-on-error` di `.github/workflows/lintas.yml` menelan galat `prakiraan.py`, `neraca.py`, `paparan.py` hampir empat minggu sementara run tetap hijau. Usulan: (1) langkah akhir yang gagal atau kuning bila berkas kunci lebih tua dari ambangnya; (2) jadwal bulanan `scripts/gunungapi/risiko.py` (mis. `statis.yml`) dengan keluaran di-commit; (3) cache atau commit `data/raw/gunungapi/krb.geojson` supaya paparan tahan saat ESDM mati; (4) jadwal laporan harian cuaca dan gunung api lebih awal (keputusan pemilik, bukan bug) | `mekanik-mesin` → verifier bersih | PB-68.5 | - | run `lintas.yml` berikutnya: `kekeringan_prakiraan.json`, `kekeringan_neraca.json`, `paparan.json` bertanggal baru |
| PB-68.6 | Jam data | `public/inti/gaya.css:42` menyembunyikan `.stat .upd` di bawah 1500 px, sedangkan karhutla hanya menyembunyikannya di bawah 900 px (`public/index.html:83-85`); jam data laman bencana lain jadi tidak terlihat di laptop. Aturan di bawah 900 px (`gaya.css:41`) mengikuti karhutla dan tidak diubah | `inti-layar` → `inp-reviewer` | - | - | ukur 1280 px di empat laman, sama dengan karhutla |
| PB-68.7 | Alarm di laman bencana lain | `public/inti/alarm.js` dan CSS-nya: alarm jenis yang sama dengan halaman tetap kartu penuh; jenis lain jadi pil ringkas di kepala halaman yang bisa dibuka menjadi kartu (K13); opsi lain di K13 tidak dibangun | `inti-layar` → `inp-reviewer` | PB-68.6 (satu sesi `public/inti` pada satu waktu) | - | ukur 375 px di empat laman |
| PB-68.8 | Gempa susulan | `kelompokkan` di `src/gempa.js` hanya menautkan gempa M 5 ke atas, sehingga kolom susulan hampir selalu 0 (audit 19 Okt A04, A05); aturan tautan susulan di bawah M 5 ditulis dengan sumber dan diuji balik pada arsip katalog sebelum dipakai (D6); bila tidak lolos, jumlah susulan tampil berpil hipotesis; uji di `tests/warga/` | `warga-api` + `gempa` → `validasi-model`, `guard-api` | - | - | `node --test tests/warga/gempa*.test.mjs` |
| PB-68.9 | Tab Tentang per bencana | `public/tentang.html?tertanam=1` dimuat oleh tab Tentang semua laman bencana (contoh `public/gempa/tab.js`) dan berisi foto serta kartu karhutla; parameter bencana dan isi per bencana dari registri | `layar-peta` → `selera-angka` | - | - | tinjau tab Tentang empat laman |
| PB-69 | Registri `kemampuan.layar` (D15) | `scripts/umum/bencana.py` (`galat_kemampuan` memeriksa `layar`), `public/bencana.json` (kunci `layar` semua entri, bawaan mati), `src/bencana.generated.js` (dibangkitkan lewat `bencana.py js`) | `pipa-umum` + `inti-layar` + `warga-api` (berkas bangkitan) → verifier bersih | - | - | `python3 -I scripts/umum/bencana.py uji`, `npm run uji:agen` |
| PB-70 | F-34 mesin unduh tabel | `public/inti/unduh_tabel.js` dan `.css` (baru, dari `public/unduh_tabel.js`), adaptor karhutla, `public/index.html` (muatan skrip), `tests/layar/pb_unduh_tabel.test.mjs` (baru: berkas karhutla sebelum dan sesudah sama) | `inti-layar` + `layar-peta` → `inp-reviewer`, `selera-angka` | PB-69 | - | `node --test tests/layar/pb_unduh_tabel.test.mjs` |
| PB-71 | F-34 gempa | `public/gempa/unduh.js` (baru: tabel provinsi, katalog, kejadian), `public/gempa/index.html`, kunci `layar.unduh_tabel` gempa | `gempa` + `inti-layar` (satu baris registri) → `selera-angka` | PB-70 | - | uji PB-70 dengan id gempa; tinjau `/gempa` |
| PB-72 | F-35 brief pimpinan | `public/inti/brief.js` dan `.css` (baru, lembar cetak dari `public/ringkasan.js`), `public/gempa/brief.js` (adaptor), `tests/layar/pb_brief.test.mjs` | `inti-layar` + `gempa` → `selera-angka` | PB-69 | - | `node --test tests/layar/pb_brief.test.mjs`; cetak A4 dari `/gempa` |
| PB-73 | F-36 pemilih tanggal | `public/inti/pilih_tanggal.js` (baru), adaptor di `public/gempa/peta.js` (tanggal dari katalog yang dimuat), `tests/layar/pb_pilih_tanggal.test.mjs` | `inti-layar` + `gempa` → `inp-reviewer` | PB-69 | - | uji dan `inp-reviewer`; tinjau `/gempa` |
| PB-74 | F-37 profil kab/kota | `public/gempa/index.html` (muat `public/inti/profil_wilayah.js` dan CSS-nya), klik peta di `public/gempa/peta.js`, `tests/layar/pb_profil_kab.test.mjs` | `gempa` → `inp-reviewer` | PB-69 | - | uji; tinjau `/gempa` |
| PB-75 | F-38 cari luas | `public/inti/cari.js` (baru, lapisan umum dari `public/cari.js`), adaptor gempa, `tests/layar/pb_cari.test.mjs` | `inti-layar` + `gempa` → `inp-reviewer` | PB-69 | - | uji; tinjau `/gempa` |
| PB-76 | F-39 tabel provinsi multi-ukuran | segmen ukuran di `public/inti/tabel.js`, ukuran gempa di `public/gempa/peta.js` (Gempa M 5+, Dirasakan, Terbesar, Jiwa terpapar; tanpa Siaga), `tests/layar/pb_ukuran_provinsi.test.mjs` | `inti-layar` + `gempa` → `selera-angka`, `inp-reviewer` | PB-69 | - | uji; tinjau `/gempa` |
| PB-77 | F-40 tab Operasi gempa | `public/gempa/tab.js` (tab `operasi` tersembunyi untuk tamu, pola `public/operasi_peta.js:243-248`), pemasangan `public/inti/renlap.js` dan `pb_titik.js`; tangga tindakan gempa menyusul PB-44 | `gempa` → `guard-api`, `inp-reviewer` | PB-69, PB-17, PB-18 | - | `node --test tests/layar/pb_tab_operasi.test.mjs`; tinjau `/gempa` sebagai tamu dan staf |
| PB-78 | Tinjau pilot | **DISETUJUI pemilik 16 Nov 2026** ("saya sudah tinjau dan saya rasa sudah cukup"); PB-79a sampai PB-79c terbuka. pemilik meninjau `/gempa` dan menyetujui atau mengoreksi bentuk PB-70 sampai PB-77; koreksi masuk tiket asalnya. Koreksi 16 Nov: daftar gempa per provinsi dirapikan (ringkasan, lokasi dua baris, riwayat provinsi, tanpa kaki jumlah satu halaman), laci gempa jadi kartu dengan nilai rata kanan, pil peringatan bergeser dari laci, Tanggal lain jadi kalender seperti karhutla untuk semua bencana (K15) | pemilik | PB-70 sampai PB-77 | - | catatan tinjauan di laporan |
| PB-79a | Kekeringan | adaptor `public/kekeringan/*` untuk F-34 sampai F-40 dan kunci `layar` kekeringan; ukuran provinsi dari data yang ada (SPI, jiwa, status); tab Operasi bila registri operasi kekeringan menyala | `gunungapi-kering` + `inti-layar` (registri) → `selera-angka`, `inp-reviewer` | PB-78 | - | uji `tests/layar/pb_*.test.mjs` id kekeringan; tinjau `/kekeringan` |
| PB-79b | Gunung api | adaptor `public/gunungapi/*`, kunci `layar` gunung api; tangga tindakan tampil karena PB-46a sudah menyala | `gunungapi-kering` + `inti-layar` (registri) → `selera-angka`, `inp-reviewer` | PB-78 | - | sama, id gunungapi; tinjau `/gunungapi` |
| PB-79c | Cuaca | adaptor `public/cuaca/*`, kunci `layar` cuaca; angka prakiraan berpil hipotesis (D6) | `cuaca-udara` + `inti-layar` (registri) → `selera-angka`, `inp-reviewer` | PB-78 | - | sama, id cuaca; tinjau `/cuaca` |
| PB-80 | Karhutla pindah ke mesin inti | brief dari `public/ringkasan.js`, cari dari `public/cari.js`, pemilih tanggal dan segmen ukuran panel dari `public/index.html` ke `public/inti/brief.js`, `cari.js`, `pilih_tanggal.js`, `tabel.js` dengan adaptor karhutla; lapisan konsesi dan Daops tetap adaptor karhutla; mengakhiri pengecualian masa pilot di D15 | `layar-peta` + `inti-layar` → `inp-reviewer`, verifier bersih | PB-78 | - | `node --test tests/layar/pb_brief.test.mjs tests/layar/pb_cari.test.mjs tests/layar/pb_pilih_tanggal.test.mjs tests/layar/pb_ukuran_provinsi.test.mjs`; tinjau `/` |
| PB-82 | Tinjau ulang kartu ganda gempa | **DIPUTUSKAN pemilik 16 Nov 2026: dibiarkan dobel** ("biarkan dobel"); tidak ada perubahan berkas. pemilik memutuskan letak enam kartu fasilitas gempa yang tampil di Insight dan Dampak (K14); bila dipindah, `public/gempa/insight.js` dan `dampak.js` | pemilik, lalu `gempa` → `selera-angka` | PB-79a, PB-79b, PB-79c | - | tinjau `/gempa/insight` dan `/gempa/dampak` |
| PB-81 | F-41 lanjutan | satu tiket anak per butir (PB-81.1 dan seterusnya): lapisan peta per kab/kota; banding citra dan timelapse lewat jalur citra yang sudah ada (`public/inti/citra_ubin.js`, citra gunung api); sinyal komunikasi lewat mesin dan aturan Status Lifeline (AGENTS.md 2.19: IODA per provinsi tidak pernah jadi warna kab), bukan lapisan baru; tiap anak dimulai dengan memastikan datanya ada (D16) | pemilik berkas per butir | PB-79a-c | - | per tiket anak |
| PB-81.1 | F-41 banding citra dan timelapse | **SELESAI 16 Nov 2026.** mesin `public/inti/banding.js` dan `public/inti/timelapse.js` (dari `public/banding.js`, `public/timelapse.js`; karhutla tetap memakai berkasnya sendiri sampai PB-80); kunci registri `layar.citra`; dipasang di `/gunungapi` (abu dan awan erupsi) dan `/cuaca` (awan konvektif); gempa dan kekeringan tidak, karena citra harian 250 m tidak memperlihatkan kerusakan gempa atau kekeringan (D16) | `inti-layar` + pengerja bencana → `inp-reviewer` | PB-79b, PB-79c | - | `tests/layar/pb_citra.test.mjs`; tinjau `/gunungapi`, `/cuaca` |
| PB-81.2 | F-41 kartu sinyal komunikasi | **SELESAI 16 Nov 2026.** mesin kartu `public/inti/sinyal.js` dari `public/sinyal.js` (data `public/data/menara.json`, `internet_padam.json` apa adanya); hanya konteks PROVINSI, tidak pernah warna kab (Lifeline D6, AGENTS.md 2.19); kunci registri `layar.sinyal`; dipasang di tab Dampak `/gempa`, `/gunungapi`, `/cuaca` | `inti-layar` + pengerja bencana → `selera-angka` | PB-79a-c | - | `tests/layar/pb_sinyal.test.mjs`; tinjau tab Dampak |
| PB-81.3 | F-41 lapisan peta per kab/kota | **SELESAI 16 Nov 2026.** lapisan choropleth metrik utama per kab/kota dari seri `kab` di `public/<id>/data/laporan.json` (sumber yang sama dengan laporan harian, tidak dihitung ulang) dengan geometri `geo/kabupaten/<prov>.json`; mesin `public/inti/peta_kab.js`; kunci registri `layar.peta_kab`; dipasang di bencana yang laporan.json-nya punya seri kab | `inti-layar` + pengerja bencana → `inp-reviewer`, `selera-angka` | PB-81.1 (berkas peta per bencana) | - | `tests/layar/pb_peta_kab.test.mjs`; tinjau peta tiap bencana |
| PB-83 | F-42 unduh laporan rentang | **SELESAI 16 Nov 2026** (tombol Unduh rentang di kepala laporan; kalender inti dan mesin unduh dimuat malas, jadi `laporan.html` tiap bencana tidak berubah). `public/inti/laporan.js`, `public/inti/kalender.js`, `public/inti/laporan.css` bila perlu, `public/i18n/en.json`, `tests/layar/pb_laporan_rentang.test.mjs` (baru); diuji di `/gempa/laporan`, lalu bencana lain yang memakai mesin yang sama; karhutla tidak disentuh. Bawaan sementara Q44: PDF rentang berisi satu ringkasan periode, bukan halaman per hari | `inti-layar` → `selera-angka` + `inp-reviewer` | PB-71 (unduh tabel), PB-73 (kalender) | Q44 (bawaan sementara, tidak menahan) | `node --test tests/layar/pb_laporan_rentang.test.mjs`; tinjau `/gempa/laporan` |
| PB-84 | Dampak dan kejadian pesisir (celah audit 15 Nov, dipilih pemilik 16 Nov 2026) | **SEBAGIAN 16 Nov 2026**: tab Dampak jadi; kejadian P di peta menunggu adaptor `pesisir` di `scripts/umum/kejadian.py`. tab Dampak `/pesisir` (paparan penduduk, bangunan, fasilitas di zona rob dan transek abrasi kritis) dan kejadian pesisir kode P di peta, hanya dari data yang ada (D16), pola tab Dampak gempa dan kejadian kekeringan; tanpa data = berhenti dan lapor | `pesisir` → `selera-angka`, `inp-reviewer` | - | - | uji `tests/pesisir/**`; tinjau `http://localhost:8800/pesisir` |
| PB-85 | Layar bersama udara (F-34 sampai F-41) | **SELESAI 16 Nov 2026.** adaptor `public/udara/*` untuk mesin `public/inti/` (unduh tabel, brief, pilih tanggal, cari luas, profil kab, ukuran, tab Operasi bila registri operasi menyala, citra asap, sinyal, per kab/kota dari `udara/data/laporan.json`); dipilih pemilik 16 Nov 2026 | `cuaca-udara` + `inti-layar` (registri) → `selera-angka`, `inp-reviewer` | PB-79c, PB-81 | - | uji `tests/layar/pb_*_udara.test.mjs`; tinjau `/udara` |
| PB-86 | Layar bersama pesisir (F-34 sampai F-41) | **SELESAI 16 Nov 2026** (citra dan per kab/kota tidak dipasang: data tidak mendukung, D16). adaptor `public/pesisir/*` untuk mesin `public/inti/` (unduh tabel, brief, pilih tanggal, cari luas, profil kab, ukuran, tab Operasi bila registri operasi menyala, citra, sinyal, per kab/kota bila datanya ada); dipilih pemilik 16 Nov 2026 | `pesisir` + `inti-layar` (registri) → `selera-angka`, `inp-reviewer` | PB-84 | - | uji `tests/layar/pb_*_pesisir.test.mjs`; tinjau `/pesisir` |

## Ringkasan

| Fase | Tiket | Jumlah |
| ---- | ----- | ------ |
| F1 | PB-01 sampai PB-32 | 32 |
| F2 | PB-33 sampai PB-48 (PB-34, PB-36, PB-38, PB-46 dipecah menjadi 2 sampai 3 tiket bersuffiks huruf) | 23 |
| F3 | PB-49 sampai PB-67 (PB-54 dipecah a dan b; PB-61 dan PB-65 berisi tiket anak) | 20 |
| F4 | PB-68.1 sampai PB-68.10, PB-69 sampai PB-83 (PB-79 dipecah a, b, c; PB-81 berisi tiket anak) | 27 |
| Total | | 102 |

Tiket pertama yang siap dikerjakan: PB-01, PB-02, dan PB-03 (ketiganya tanpa kebergantungan dan boleh bersamaan karena berkasnya tidak beririsan). PB-66 bisa disisipkan kapan saja sesudah PB-06.

F4: PB-68.1 sampai PB-68.5, PB-68.8, PB-68.9 boleh bersamaan karena berkasnya tidak beririsan; PB-68.6 dan PB-68.7 menyentuh `public/inti/` sehingga berurutan; PB-69 membuka pilot gempa.

## Tiket yang menunggu pemilik

| Tiket | Menunggu |
| ----- | -------- |
| PB-05, PB-20, PB-21 | pemilik menerapkan migrasi ke produksi; uji lokal tidak menunggu, `migrasi_beku.json` diisi sesudah diterapkan |
| PB-60 | Q9 dijawab dan naskah penerbit dibaca |
| PB-55 | Q6 untuk koefisien rupiah (tanpa koefisien bersumber, kartu menulis "koefisien tidak tersedia") |
| PB-64 | Q8 (sudah dijadwalkan sesudah F2) |
| tidak dikerjakan | A34 video (Q7), papan komando SKPDB (Q11), layar `/longsor` sendiri (Q1), penarikan SK dari JDIH (Q5) |

## Penutup F3 (26 Nov 2026)

Hitungan dari `node scripts/agents/paritas.mjs` (26 Nov 2026), komponen A sampai F (113 per bencana). Berlaku = ADA + Sebagian + Belum. Sasaran nyata F3 = target F3 PRD bagian 3 dikurangi 1 (A34 video tidak dikerjakan, Q7; A34 berstatus Belum di kedelapan bencana). Selisih = sasaran nyata dikurangi ADA hasil.

Sebelum dihitung, 31 butir ADA yang diturunkan skrip ke Sebagian karena kolom buktinya tidak menyebut berkas dilengkapi dengan jalur berkas nyata di `docs/multi-bencana/bencana/*.md` (banjir 1, longsor 2, pesisir 1, cuaca 3, udara 8, gempa 6, gunung api 10). Sesudahnya skrip tidak mencetak baris TURUN lagi.

| Bencana | ADA hasil | Sebagian | Belum | Berlaku hasil | Target F3 PRD | Sasaran nyata (tanpa A34) | Selisih |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Banjir | 75 | 32 | 3 | 110 | 110 | 109 | 34 |
| Longsor | 33 | 64 | 11 | 108 | 108 | 107 | 74 |
| Pesisir | 37 | 51 | 21 | 109 | 109 | 108 | 71 |
| Cuaca ekstrem | 69 | 28 | 10 | 107 | 107 | 106 | 37 |
| Kualitas udara | 69 | 25 | 14 | 108 | 107 | 106 | 37 |
| Gempa dan tsunami | 67 | 32 | 5 | 104 | 103 | 102 | 35 |
| Gunung api | 78 | 23 | 6 | 107 | 107 | 106 | 28 |
| Kekeringan | 64 | 32 | 8 | 104 | 104 | 103 | 39 |

Catatan pembanding:

- Berlaku hasil udara (108) dan gempa (104) satu lebih banyak dari target F3 PRD (107 dan 103); selisih di atas memakai target PRD. Penyebabnya belum ditelusuri; PRD bagian 3 perlu diselaraskan dengan hitungan skrip (Q12).
- Sasaran akhir F2 (Belum = 0) juga belum tercapai: Belum masih 3 sampai 21 per bencana.
- ADA karhutla dan banjir tidak turun dari acuan `tests/agen/fixtures/paritas-acuan.json` (skrip tidak mencetak GALAT).
- Komponen G01 sampai G11 (ADA, berlaku): banjir 5 dari 10, longsor 4 dari 10, pesisir 0 dari 10, cuaca 5 dari 10, udara 3 dari 11, gempa 3 dari 10, gunung api 1 dari 9, kekeringan 0 dari 11.

Pengecualian dan baris tertahan:

| Butir | Penahan |
| --- | --- |
| A34 video, semua bencana | Q7: tidak dikerjakan sampai pemilik memutuskan; dikurangkan dari sasaran |
| PB-61.1 ISPU KLHK | jalur akses: ispu.menlhk.go.id tidak terjangkau dari CI |
| PB-61.3 MOD13Q1, PB-61.8 BATNAS, PB-61.24 Copernicus Marine, PB-61.26 MCD64A1 | login atau akun |
| PB-61.4 ERA5 pressure levels, PB-61.7 GFAS, PB-61.29 BPS, PB-61.31 OpenCelliD | kunci API atau secret GitHub |
| PB-61.5 Slab2, PB-61.6 SPEI, PB-61.9 GRanD, PB-61.11 Vs30, PB-61.13 Global Mangrove Watch, PB-61.14 WorldPop umur, PB-61.28 Microsoft Buildings | izin unduh pemilik |
| PB-61.12 KRB gunung api | lisensi: butuh izin Badan Geologi |
| PB-61.18 PetaBencana | lisensi belum dinyatakan (dialihkan ke `banjir`) |
| PB-61.23 peringatan BMKG 3 hari, PB-61.27 APBD DJPK | jalur akses belum diverifikasi (dialihkan) |
| PB-61.19 NOAA ISD, PB-61.22 Pasut BIG | ditunda sampai ada bukti perlu |
| PB-65.3 ukur 375 px `/laporan-konsesi` dan `/statistik` | butuh pemilik masuk dulu di `http://localhost:8800` (`docs/OUTSTANDING.md`) |
| PB-65.4 kolom Lisensi kredit data `/tentang` | lisensi tiap sumber belum tercatat di `docs/multi-bencana/DATA-PUBLIK.md` bagian C (116 baris) |

## Status 1 Des 2026

Diperiksa dari pesan commit bertanda ID (subjek commit). Tiket anak PB-61.n, PB-68.n, PB-81.n mengikuti induknya; PB-68 punya belasan commit (PB-68.5, PB-68.7, PB-68.8, PB-68.10 dan lainnya). Pemeriksa bersih per tiket tidak dicek ulang di sini.

| Tiket | Status |
| --- | --- |
| PB-01 | selesai (8f0179871, 1d9ac048f) |
| PB-02 | selesai (25df27ff9) |
| PB-03 | selesai (cca3fc179) |
| PB-04 | selesai (d9425ae1d, 97a25c40b) |
| PB-05 | selesai (0b23a9932) |
| PB-06 | selesai (e6c89c3d0) |
| PB-07 | selesai (0904b1ceb) |
| PB-08 | selesai (0e6748792) |
| PB-09 | selesai (c8ddaa3ec) |
| PB-10 | selesai (c58a43f9a) |
| PB-11 | selesai (0c1d1d26f, e6b84a46a) |
| PB-12 | selesai (26e0bc463, 0c1d1d26f) |
| PB-13 | selesai (3451b407b) |
| PB-14 | selesai (a6f5b509c) |
| PB-15 | selesai (8ef2a74fe) |
| PB-16 | selesai (cecaf3b18) |
| PB-17 | selesai (8a73795da) |
| PB-18 | selesai (cbf185b2e) |
| PB-19 | selesai (45e899a1f) |
| PB-20 | selesai (26e0bc463) |
| PB-21 | selesai (e46e616af) |
| PB-22 | selesai (8fba90849) |
| PB-23 | selesai (4e408528f) |
| PB-24 | selesai (5c2d5accd, 29fb58a17) |
| PB-25 | selesai (4f2278206) |
| PB-26 | selesai (617a1c988) |
| PB-27 | selesai (9a303d7df, 1c8cede56) |
| PB-28 | selesai (b3090e1aa) |
| PB-29 | selesai (aa6f169e9, 0f800ec35) |
| PB-30 | selesai (1ee930133) |
| PB-31 | selesai (7077acf2a) |
| PB-32 | selesai (7d7c76ad1) |
| PB-33-0 | selesai (6b9751be5, 1fe149752) |
| PB-33 | selesai (6b9751be5, 1fe149752) |
| PB-34a | selesai (94163fe87) |
| PB-34b | belum terverifikasi |
| PB-35 | selesai (3d1f4fa87, 928ec268e) |
| PB-36a | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-36b | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-36c | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-37 | selesai (3f97eb81c, 9c92f8bf7) |
| PB-38a | selesai (f67cb1c0b, 5aa2dd4a3) |
| PB-38b | selesai (f67cb1c0b, 5aa2dd4a3) |
| PB-38c | selesai (f67cb1c0b, 5aa2dd4a3) |
| PB-39 | selesai (3f97eb81c, 9c92f8bf7) |
| PB-40 | selesai (0dcd58e2e, e76543dd9) |
| PB-41 | selesai (3f97eb81c, 9c92f8bf7) |
| PB-42 | selesai (1da09fcf0) |
| PB-43 | selesai (3f97eb81c, 9c92f8bf7) |
| PB-44 | selesai (76d2bc501) |
| PB-45 | selesai (3f97eb81c, 9c92f8bf7) |
| PB-46a | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-46b | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-46c | selesai (5aa2dd4a3, 0dcd58e2e) |
| PB-47 | selesai (f3e164bda, 3aa3632e9) |
| PB-48 | selesai (54d592839) |
| PB-49 | selesai (e963ab514) |
| PB-50 | selesai (e628c1314) |
| PB-51 | selesai (05fc6ca76, cfb73c8b9) |
| PB-52 | selesai (0d50b943c, 5b7bbb479) |
| PB-53 | selesai (6b4a64c15) |
| PB-54a | selesai (14e278c19, 94ade9f9a) |
| PB-54b | selesai (14e278c19, 94ade9f9a) |
| PB-55 | selesai (698d7e20b) |
| PB-56 | selesai (a91b4cbb1) |
| PB-57 | selesai (96391c8c2) |
| PB-58 | selesai (2c6d5b547) |
| PB-59 | selesai (073af270f) |
| PB-60 | selesai (08631714c) |
| PB-61 | selesai (8e32d59e7) |
| PB-62 | selesai (ffbb1ca9c) |
| PB-63 | selesai (b2fbc310d, ff293838d) |
| PB-64 | selesai (77b4ce72d) |
| PB-65 | selesai (82111b77f) |
| PB-66 | selesai (c8b6959c7) |
| PB-67 | selesai (d6df57bd4) |
| PB-69 | selesai (a5f28d77d) |
| PB-70 | selesai (997f46673) |
| PB-71 | selesai (8cc1c14ea) |
| PB-72 | selesai (abeb8edf7) |
| PB-73 | selesai (b587eb203, 7280c6567) |
| PB-74 | selesai (0b2079bfa) |
| PB-75 | selesai (f75abe2f8) |
| PB-76 | selesai (ed1d0aec8) |
| PB-77 | selesai (d5be8bc91) |
| PB-78 | selesai (c9a04acb1) |
| PB-79a | selesai (27b5dc3bd, c9a04acb1) |
| PB-79b | selesai (27b5dc3bd, c9a04acb1) |
| PB-79c | selesai (27b5dc3bd, c9a04acb1) |
| PB-80 | belum terverifikasi |
| PB-82 | diputuskan pemilik 16 Nov 2026: dibiarkan dobel, tanpa perubahan berkas |
| PB-81 | selesai (90a1642f0, 8acc9060f) |
| PB-83 | selesai (c10b4a01a, d3b0d0736) |
| PB-84 | selesai (8e0348173) |
| PB-85 | selesai (b9a7b0b30) |
| PB-86 | selesai (b9a7b0b30) |

Tertahan pada pemilik: pertanyaan terbuka Q lain di `KEPUTUSAN-PARITAS.md`, antara lain Q23 (ambang aktivasi Pusdalops); migrasi paket ini (0130, 0131, 0137 dan seterusnya) diterapkan pemilik di D1 produksi (belum terverifikasi sudah diterapkan).
