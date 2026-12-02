# TIKET: Pelacak Rumah Rusak sampai Dihuni (RD-*)

Kerjakan urut; ambil satu tiket, kerjakan hanya cakupannya. Nomor migrasi diambil saat tiket (0193 sudah diklaim paket lain; cek folder migrations saat tiket). Tiket layar ditinjau pemilik di `http://localhost:8800/siklus/kejadian`. Pengerja ditentukan `node scripts/agents/ilmu.mjs pemilik <berkas>`; pemeriksa tidak pernah pengerja yang sama (AGENTS 3.2). Prefiks `RD-` belum dipakai paket lain (diperiksa dengan grep pada `data/kajian-bnpb`, 1 Des 2026).

| Tiket | Isi | Pengerja | Pemeriksa | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- |
| RD-00 | Sesi induk: bagian "baca dulu, baru bangun" rumah-dihuni di AGENTS.md (§2.59) dan baris peta modul; perluas wilayah pengerja `siklus` di roster untuk `public/siklus/rumah*`, `src/rumah_dihuni*.js`, `tests/siklus/rumah_*` dan `warga-api` untuk bagian hak dan migrasi (`npm run agents:build`) | pemilik sesi induk | `penulis-gerbang` | `node --test tests/agen/gerbang-paket-modul.test.mjs tests/agen/gerbang-ilmu-agent.test.mjs` | paket ini |
| RD-01 | Migrasi `rd_*` (rumah, jejak, dana, foto, serah, tugas) dengan indeks, CHECK, pemicu tolak ubah dan hapus, sidik migrasi beku; migrasi bangun ulang `segel` untuk jenis `rd` mengikuti `0179` | warga-api | `migrasi-idempoten` | T4, T23 | RD-00 |
| RD-02 | Bagian "Rumah Dihuni" di `src/hak.js`: `MATRIKS_RD`, SQL baca dan tulis `rd_*`, tiga tingkat baca, pemetaan peran (Q16) | warga-api | `guard-api`, `security-reviewer` | T4 (jejak dan pemicu); T8 dan T9 diuji di RD-04 dan RD-05 | RD-01, Q16 |
| RD-03 | `src/rumah_dihuni_hitung.js` murni: mesin tahap, tanda, papan, isi beku, pengurai CSV; uji murni | warga-api | `selera-angka` | T1, T3, T14 | RD-00 |
| RD-04 | Rute angkat dari `lj_objek`, impor CSV, rumah manual, SK, tahap; batas laju; cakupan wilayah | warga-api | `guard-api`, `security-reviewer` | T2, T7, T8, T14, T16, T19 | RD-02, RD-03, Q3, Q13, Q14 |
| RD-05 | Rute dana (catat, batalkan) dan tanda `di_atas_acuan` | warga-api | `guard-api`, `security-reviewer` | T5, T9 | RD-04, Q1, Q2 |
| RD-06 | Rute foto progres: kamera, EXIF dibuang, jarak, `foto_jauh`, `foto_lama`, `foto_dobel`, R2 privat, terima atau tolak foto | warga-api | `security-reviewer` | T10, T11, T12 | RD-04, Q4, Q8 |
| RD-07 | Rute tugas fasilitator, sanggah, daftar tanda, papan per kab dan nasional (satu kueri teragregasi), selisih terhadap `rehab` dan Jitupasna | warga-api | `guard-api`, `selera-angka` | T3, T6, T21 | RD-04, Q15 |
| RD-08 | Serah terima: titik beku `rd_serah`, `batchBersegel`, cabang `rd` di `isiSumber`, koreksi berversi | warga-api | `security-reviewer` | T13 | RD-05, RD-06, Q5 |
| RD-09 | Rute kunjungan dihuni dan tahap `dihuni` | warga-api | `guard-api` | T1, T6 | RD-08, Q7 |
| RD-10 | Layar tab Rumah, papan, laci riwayat, kartu tanda dan macet, kartu selisih; ukur kinerja pada kejadian sintetis puluhan ribu baris | siklus | `inp-reviewer`, `selera-angka` | T3, T15, T22, tinjau lokal | RD-07, Q9 |
| RD-11 | Layar fasilitator seluler: daftar tugas, kamera, stempel (impor), antrean luring dengan saluran rahasia; cetak A4 berita acara ber-QR | siklus | `inp-reviewer`, `security-reviewer` | T15, T16, tinjau lokal | RD-06, RD-07, RD-08 |
| RD-12 | Pembersihan 5 tahun lewat jalur retensi yang ada, tanpa cron baru; catatan dasar hukum PDP ditulis staf hukum (pertanyaan ke pemilik) | warga-api | `security-reviewer` | T20 | RD-08, Q6 |
| RD-13 | Gerbang berkas dan uji tidak ada kebocoran: `tests/agen/gerbang-rumah-dihuni.test.mjs`; sambungan peta situs (halaman baru wajib entri registri `src/peta_situs.js`) | penulis-gerbang | `higiene-repo` | T17, T18, T22 | RD-10, RD-11 |
| RD-14 | Pemilik menerapkan migrasi di D1 produksi dan menguji satu kejadian kecil nyata dengan BPBD yang dipilih | pemilik | - | `wrangler d1 migrations apply`, daftar periksa lapangan | RD-01 sampai RD-13 |
| RD-15 | Ringkasan hitungan ke Laporan Berkala (opsional) | pipa-data dan layar-peta | `selera-angka` | paket Laporan Berkala | RD-14, Q10 |

## Catatan lintas tiket

- Dokumen ini tidak menjawab Q1 sampai Q16. Tiket yang bergantung pada Q boleh dikerjakan dengan bawaan sementara hanya bila bawaan itu tertulis ulang di kode dan di layar sebagai asumsi.
- Tidak ada commit atau push oleh subagen (AGENTS bagian 9); sesi induk yang commit dengan path spesifik.
- Tiap tiket layar mengakhiri laporan dengan tautan tinjau lokal (AGENTS 3.8).
- Teks Indonesia tiap layar lewat skill `bahasa-indonesia-plain`; kode klien lewat `modern-web-guidance`.
- Bila RD-04 sampai RD-09 menemukan bahwa Juklak 5/2024 memuat syarat yang bertentangan dengan alur di sini, berhenti dan tanya pemilik; jangan mengarang.
