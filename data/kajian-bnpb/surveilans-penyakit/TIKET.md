# TIKET: Surveilans penyakit pascabencana

Kerjakan urut; ambil satu tiket, kerjakan hanya cakupannya. Nomor migrasi diambil saat tiket. Subagent tidak commit dan tidak push; sesi induk yang melakukannya. Tiap tiket layar ditutup dengan tautan `http://localhost:8800/siklus`.

| Tiket | Isi | Pengerja | Pemeriksa | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- |
| SV-00 | Verifikasi sumber: cari dan kutip (berkas, nomor, halaman) pedoman SKDR, kriteria KLB, WHO EWARN, Sphere, rentang waktu leptospirosis dan DBD pascabanjir, pasal UU 27/2022 yang dipakai; isi ulang tabel RISET bagian 3 (hapus tanda INGATAN yang terbukti) dan ganti atau tegaskan ambang ALGORITMA 4 (tiap ambang bersumber atau tetap HIPOTESIS). Daftarkan bagian "baca dulu, baru bangun" di AGENTS.md | sesi induk (docs-situs bila memuat halaman metode) | validasi-model | tidak ada kutipan bertanda INGATAN tersisa di angka kode; `node --test tests/agen/gerbang-paket-modul.test.mjs` | Q3 |
| SV-01 | Migrasi `sv_laporan`, `sv_diteruskan`, `sv_cache` (skema DESAIN-TEKNIS) + sidik migrasi beku | warga-api | migrasi-idempoten | T3, T11, T14; `npm run uji:warga` | Q6 |
| SV-02 | Konstanta bersama `public/inti/surveilans_konst.js` (penyakit, kelompok, sumber, AMBANG bertanda HIPOTESIS, jendela) | inti-layar | selera-angka | T18 | SV-00 |
| SV-03 | Bagian Surveilans di `src/hak.js`: entri matriks hak, pelaku, baca kisi dan laci, tulis baris, koreksi, catat diteruskan; satu batch bila lebih dari satu pernyataan | warga-api | guard-api | T1, T3, T14 | SV-01 |
| SV-04 | Fungsi murni `src/surveilans_sinyal.js`: agregasi, data cukup, label, laju, penyamaran; jendela Q4 | warga-api | validasi-model | T5, T6, T7, T8, T10, T15 | SV-02, SV-03, Q4 |
| SV-05 | Ekspor `aman` dan `adaNomor` dari `src/lifeline.js` (atau pindah ke modul bersama; tanpa salinan). Rute tulis dan koreksi dan catat diteruskan di `src/surveilans.js`, digabung ke `RUTE_SIKLUS`; batas laju, validasi, 503 saat migrasi belum ada | warga-api | guard-api, security-reviewer | T2, T4, T11, T13 | SV-03, SV-04, Q1 |
| SV-06 | Rute baca kisi dan laci kab, cache 15 menit, penyamaran per peran, tautan Lifeline faskes (baca) | warga-api | guard-api, security-reviewer | T9, T10, T12, T14 | SV-05 |
| SV-07 | Formulir lapor dan antrean luring (pos dan faskes, tombol nihil) | siklus (antrean oleh inti-layar bila perlu ubah) | inp-reviewer | T17, tinjau lokal | SV-05 |
| SV-08 | Kartu "Surveilans penyakit" dan laci kab di halaman kejadian `/siklus`, model murni diuji tanpa DOM, pil hipotesis gagal-tertutup | siklus | inp-reviewer, selera-angka | T15, T16, T19, tinjau lokal | SV-06, SV-07, Q8 |
| SV-09 | Tautan Lifeline faskes di laci: warna status resmi, usulan, tombol buka laci Lifeline | siklus | selera-angka | T12, tinjau lokal | SV-08 |
| SV-10 | Ringkasan per kejadian di `/bnpb/dalops` | ruang-bnpb | inp-reviewer | tinjau lokal di `http://localhost:8800/bnpb/dalops` | SV-06, Q8 |
| SV-11 | Impor sumber `skdr` (`scripts/data/skdr_impor.py`) | pipa-data | security-reviewer | swa-uji impor; tidak ada data di repo | Q2 (izin tertulis) |
| SV-12 | Uji balik dan gerbang: `scripts/umum/surveilans_uji.py`, `public/data/gerbang/surveilans.json` (vonis saja), pembaca gagal-tertutup | pipa-umum | validasi-model | T20; `python3 -I scripts/umum/surveilans_uji.py uji` | SV-04, label Q12, Q13 |
| SV-13 | Tabel hitungan per kejadian di Laporan Berkala | pipa-data + layar-peta | selera-angka | paket Laporan Berkala | Q9 |
| SV-14 | Halaman metode di Docs Centurisk97 (apa yang dihitung, apa yang tidak) | docs-situs | selera-angka | `python3 -I scripts/docs/bangun.py --cek` | SV-04 |
| SV-15 | Gerbang `tests/agen/gerbang-surveilans.test.mjs` (T18) dan pendaftaran uji di `npm run uji:warga` | penulis-gerbang | higiene-repo | `node --test tests/agen/gerbang-surveilans.test.mjs` | SV-02 |
| SV-16 | Pemilik menerapkan migrasi di D1 produksi | pemilik | - | `wrangler d1 migrations apply` | SV-01 |
| SV-17 | Kalibrasi ambang sesudah 10 kejadian berlabel (hanya dari kejadian pembeku, bukan kejadian uji) | pipa-umum | validasi-model | catatan kalibrasi di ALGORITMA 8 | SV-12 |

## Urutan ringkas

SV-00, lalu SV-01 dan SV-02 bersamaan, lalu SV-03, SV-04, SV-05, SV-06, lalu SV-07 sampai SV-10, SV-15 kapan saja sesudah SV-02. SV-11, SV-12, SV-13, SV-17 menunggu jawaban pemilik atau data.

## Catatan penyerahan

- Hak (Q1) harus dijawab atau bawaannya diterima eksplisit sebelum SV-05.
- Tidak ada agent baru diusulkan; semua tiket di bawah pemilik yang ada. Bila SV-03 sampai SV-06 menembus plafon 40 KB ilmu `warga-api`, buat agent `surveilans` lewat pintu roster (AGENTS.md 1.5) dan sebut di laporan.
- Penyakit tambahan hanya lewat SV-02 dan jawaban Q5.
