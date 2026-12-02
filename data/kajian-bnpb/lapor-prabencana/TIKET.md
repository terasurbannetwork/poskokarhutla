# TIKET: Lapor Bencana tahap pra-bencana (`PI-*`)

Ambil tiket berurutan, kerjakan hanya cakupannya. Tiap tiket layar ditinjau pemilik di `http://localhost:8800/lapor/`. Subagent tidak commit dan tidak deploy; sesi induk yang melakukannya. Migrasi diterapkan ke D1 produksi oleh pemilik.

| Tiket | Fitur | Cakupan | Pengerja | Pemeriksa | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- | --- |
| PI-00 | semua | Bagian §2.56 di AGENTS.md (baca dulu, baru bangun) | sesi induk | `higiene-repo` | `npm run uji:agen` | paket diterima |
| PI-01 | F-D | `public/lapor/gempa_kartu.js`: kartu, syarat tampil, perkiraan MMI lewat jalur ber-lat/lon, pil hipotesis, tautan peta guncangan BMKG dan panduan; slot di beranda | `layar-peta` | `selera-angka`, `inp-reviewer`, `validasi-model` | U13, U14; M7; halaman `/gempa` tetap jalan | PI-00 |
| PI-02 | F-A | `src/lapor_risiko.js` fungsi murni `risikoTitik` dan rute `POST /api/lapor/risiko`, pemetaan di `src/lapor_ai.js`, entri `tests/warga/cakupan.json`; impor `InariskHitung.kelas` tanpa salinan | `warga-api` | `guard-api`, `security-reviewer`, `validasi-model` | U1 sampai U4 | PI-00 |
| PI-03 | F-A | `public/lapor/risiko.js` kartu dan keadaannya, pencarian desa, simpan kode desa di perangkat, bendera `PI_TINDAKAN` | `layar-peta` | `selera-angka`, `inp-reviewer` | uji keadaan; M1 sampai M3 | PI-02 |
| PI-04 | F-A, F-D | Tiruan lokal rute risiko di `scripts/lapor/lokal.mjs`, tinjau pemilik | `warga-api` | `inp-reviewer` | buka `http://localhost:8800/lapor/` | PI-01, PI-03 |
| PI-05 | F-C | `migrations/0197_lapor_kegiatan.sql`; tarik dan bekukan 20 kategori InaRISK ke `src/lapor_kegiatan_kategori.json` | `warga-api` | `migrasi-idempoten` | U10 (bagian kegiatan) | PI-00 |
| PI-06 | F-C | Mode `kegiatan` di `src/lapor_mesin.js` dan `src/lapor_spek.js`, simpan dan nomor di `src/lapor_ai.js`, kata kunci WA | `warga-api` | `guard-api`, `security-reviewer` | U11 | PI-05, Q7 |
| PI-07 | F-C | Kartu layanan, aksi `kegiatan` di `lapor.js`, label jalur; meja `JENIS`, saringan, rincian, teruskan | `layar-peta`, `warga-api` (rute meja) | `inp-reviewer`, `selera-angka`, `security-reviewer` | U12; M6 | PI-06 |
| PI-08 | F-B, F-E | `migrations/0196_pw_resmi.sql` (lima tabel) | `warga-api` | `migrasi-idempoten` | U10 (bagian pw) | PI-00 |
| PI-09 | F-B, F-E | `src/pw_resmi.js` fungsi murni: `pusatKec`, peristiwa dan penerima gempa (via `nilaiGempa`), tsunami, erupsi, kabar harian (pemetaan nama kab ke kode), teks | `warga-api` | `validasi-model`, `selera-angka` | U5 sampai U8 | PI-08 |
| PI-10 | F-B, F-E | `jalankanResmi` di invokasi `CRON_GEMPA`, kabar di menit 33, penghitung subrequest, antrean `antre`, jeda per jenis, retensi di `bersihSemua`, TTL opsional di `src/push.js`, rute staf `resmi/ringkas` dan `resmi/jeda`, `src/hak.js` | `warga-api` | `guard-api`, `security-reviewer`, `migrasi-idempoten` | U9, U9a; `tests/warga/push.test.mjs` tetap hijau | PI-09, Q10 |
| PI-11 | F-B, F-E | `jenis_resmi` dan `prakiraan` di rute `langganan`, `ubah`, `status`; isi-ulang pusat kecamatan langganan lama; `pw_inti.penerima` melewati `prakiraan = 0`; bagian Kabar resmi dan pita jenis baru di `public/lapor/peringatan.js`; klik notifikasi membuka kartu | `warga-api`, `layar-peta` | `inp-reviewer`, `security-reviewer` | U15, U16; M4 | PI-08, Q4 |
| PI-12 | F-B, F-E | Uji perangkat dengan `PW_UJI=1` | sesi induk dengan pemilik | `security-reviewer` | M5, catatan hasil di tiket | PI-10, PI-11, kunci VAPID warga |
| PI-13 | semua | Gerbang `tests/agen/gerbang-prabencana.test.mjs` (U17) | `penulis-gerbang` | `higiene-repo` | `npm run uji:agen` | PI-03, PI-07, PI-11 |
| PI-14 | semua | Kebijakan privasi diperluas (bersama PW-13), versi aplikasi dan changelog, buka publik sesudah Q1 dan Q10 | sesi induk dan pemilik | `security-reviewer` | teks terbit dan keputusan pemilik | semua |

## Catatan lintas tiket

- Tidak ada tiket yang menambah jadwal cron.
- `src/push.js` hanya diubah di PI-10 (TTL opsional, bawaan tetap).
- `src/peringatan.js`, `src/ews.js`, `src/gunungapi.js`, `src/gempa.js`, dan `public/gempa/guncangan.js` tidak diubah. `src/gempa.js` dan `src/worker.js` sedang diubah untuk Laporan Khusus Gempa (1 Des 2026), jadi PI-10 menunggu perubahan itu di-commit.
- Berkas `* 2.*` tidak disentuh.
- F1 (PI-01 sampai PI-04) bisa jalan bersamaan dengan F2 (PI-05 sampai PI-07), kecuali `src/lapor_ai.js` (PI-02 dan PI-06 dikerjakan berurutan).
