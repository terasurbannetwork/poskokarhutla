# TIKET: Pos Komando Digital

Kerjakan urut; ambil satu tiket, kerjakan hanya cakupannya. Awalan `PO-` dicek belum dipakai paket lain (grep `data`, `docs`, `tests`, `scripts`, `src`, `AGENTS.md`, 1 Des 2026). Nomor migrasi diambil saat PO-01. Subagent tidak commit dan tidak push.

| Tiket | Isi | Berkas | Pengerja (pemeriksa) | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- |
| PO-00 | Bagian "baca dulu, baru bangun" dan baris peta modul di AGENTS.md; verifikasi pemilik tiap berkas baru dengan `node scripts/agents/ilmu.mjs pemilik <berkas>` (roster hanya diubah bila ada berkas tanpa pemilik atau salah pemilik) | `AGENTS.md` | mekanik-mesin | `node --test tests/agen/gerbang-paket-modul.test.mjs tests/agen/gerbang-ilmu-agent.test.mjs` | paket ini |
| PO-01 | Migrasi `po_*` dengan pemicu append-only; sidik migrasi beku | `migrations/0194_pos_komando.sql`, `tests/warga/migrasi_beku.json`, `tests/warga/pos_komando_skema.test.mjs` | warga-api (migrasi-idempoten) | T1, T2 | PO-00 |
| PO-02 | Bagian Pos komando di hak.js: `MATRIKS_PO`, pelaku, SQL baca dan tulis | `src/hak.js` | warga-api (guard-api) | T11, T12, `gerbang-d1` | PO-01 |
| PO-03 | Konstanta dan fungsi murni | `src/po_konst.js`, `src/po_hitung.js`, `tests/warga/pos_komando_hitung.test.mjs` | warga-api (validasi-model untuk pemeriksaan hitungan) | T20 | PO-01, Q2 |
| PO-04 | Rute pos dan jabatan: buka, tutup, serah terima | `src/pos_komando.js`, `src/siklus.js` | warga-api (guard-api, security-reviewer) | T3, T4, T11, T14, T17 | PO-02, PO-03, Q9 |
| PO-05 | Rute periode dan rencana | `src/pos_komando.js` | warga-api (guard-api) | T5, T13 | PO-04, Q6 |
| PO-06 | Rute rapat, peserta, notulen | `src/pos_komando.js` | warga-api (guard-api) | T8, T13 | PO-04 |
| PO-07 | Rute tugas dan status lewat `dl_tindak`; saring kunci `komando\|` di `dlTindakTerkini` | `src/pos_komando.js`, `src/hak.js` | warga-api (guard-api, security-reviewer) | T9, T10 (daftar Dalops tidak memuat kunci komando dan LIMIT 2000 tidak termakan), T12, T18, T19 | PO-05, PO-06 |
| PO-08 | Sahkan dan bekukan ROP dan notulen; R2; segel; baca beku | `src/pos_komando_beku.js`, `src/pos_komando.js` | warga-api (guard-api, security-reviewer) | T6, T7 | PO-07, Q4, Q5 |
| PO-09 | Langkah cron pengingat tenggat | `src/pos_komando_ingat.js`, `src/worker.js` (satu pemanggilan di dispatch cron) | warga-api (guard-api) | T15 | PO-07, Q7 |
| PO-10a | Alamat `posko` di `RE_HAL` dan gabung rute | `src/siklus.js` | warga-api |
| PO-10 | Layar: kartu di halaman kejadian, daftar pos, papan (struktur, tugas); cek peta situs | `public/siklus/posko.*`, `public/siklus/kejadian.js` | siklus (inp-reviewer, selera-angka) | T21, tinjau `http://localhost:8800/siklus/posko` | PO-07, PO-10a, Q1 |
| PO-11 | Layar: periode dan ROP, rapat dan notulen | `public/siklus/posko.js`, `posko_rapat.js`, `posko.css` | siklus (inp-reviewer, selera-angka) | T21, tinjau lokal | PO-08, PO-10 |
| PO-12 | Cetak A4 dari versi beku, kode segel dan QR | `public/siklus/posko_cetak.css`, `posko.js` | siklus (selera-angka) | T21, tinjau lokal | PO-08, PO-11 |
| PO-13 | Baca BPBD: rute `/api/instansi/siklus/posko/*` dan tab di `/instansi` (`public/instansi_posko.js`, pola `public/instansi_kaji_ulang.js`; semua milik warga-api, cek `ilmu.mjs pemilik`) | `src/pos_komando.js`, `public/instansi_posko.js` | warga-api (security-reviewer) | T16 | PO-08, Q14 |
| PO-14 | Ringkasan di Layar Pimpinan atau Laporan Berkala | pemilik layar terkait | ruang-bnpb atau pipa-data | paket terkait | PO-12, Q13 |
| PO-15 | Pemilik menerapkan migrasi 0194 di D1 produksi | - | pemilik | `wrangler d1 migrations apply` | PO-01 |
| PO-16 | Tinjau pemakaian pada tiga pos nyata; catat Kasus lewat `ilmu.mjs kasus`; usulkan penyesuaian katalog jabatan | `.claude/ilmu-agent/*` | siklus (validasi-model tidak diperlukan) | catatan tinjauan | PO-15 |
| PO-17 | Tindak lanjut lintas paket (bukan cakupan paket ini): sesi induk mengubah baris Q11 di `paritas-bencana` dan `PERTANYAAN-TERBUKA.md`, dan Kaji ulang menambah hitungan rapat dan tugas komando di kartu Koordinasi | paket lain | sesi induk | catatan | PO-12 |
