# TIKET: Pengungsian Terpadu (`PG-*`)

Ambil tiket berurutan, kerjakan hanya cakupannya. Tiap tiket layar ditinjau pemilik di `http://localhost:8800/lapor/data/`. Pengerja menurut peta modul AGENTS.md bagian 2 (tahap 2 milik `warga-api` dan `layar-peta`). Subagent tidak commit dan tidak push; sesi induk yang melakukannya. Tiap perubahan perilaku bot WA menaikkan versi Lapor di changelog Lapor (bukan changelog Bot Laporan).

| Tiket | Cakupan | Pengerja | Pemeriksa | Bukti siap | Bergantung |
| --- | --- | --- | --- | --- | --- |
| PG-00 | Bagian 2.57 di AGENTS.md (sudah tertempel); catat paket di `data/kajian-bnpb/PRIORITAS.md` bila daftarnya ada | sesi induk | `higiene-repo` | `node --test tests/agen/gerbang-paket-modul.test.mjs` | paket ini |
| PG-01 | migrasi paket ini (`migrations/0195_pengungsian_terpadu.sql` (0193 dipakai pb_misi, 0194 direncanakan pos-komando; periksa ulang nomor bebas sebelum dibuat); paket pos-komando juga mengklaim 0193, yang lebih dulu membuat mengambilnya); entri `MATRIKS` `pg_*` di `src/hak.js`; `tests/warga/cakupan.json`; isi awal `pg_tempat` idempoten | `warga-api` | `migrasi-idempoten` | `node --test tests/lapor/pengungsian_rute.test.mjs` bagian migrasi (semua migrasi di SQLite, 0193 dua kali, indeks unik, FK) | PG-00 |
| PG-02 | `src/pengungsian.js` murni: `aktif`, `pindah`, `kebutuhan`, `STANDAR` bersumber Perka BNPB 7/2008 (Q3, Q7), `rekapDistribusi`; ganti `S(mengungsi, t)` di spek agar membaca penempatan | `warga-api` | `validasi-model` | `tests/lapor/pengungsian_murni.test.mjs` dan `pengungsian_standar.test.mjs` | PG-01 |
| PG-03 | Isian sarana pada spek `titik` (luas, jamban, sampah, cuci, sumber air, mode pangan; Q5, Q6, Q14); rute `GET /api/lapor/data/posko` dan `POST .../posko/sarana`; `titikHari` dan `dorongRekap` membaca `pg_tempat` | `warga-api` | `guard-api`, `validasi-model` | uji rute posko; rekap meja `pengungsi` tidak berubah untuk berkas tanpa pindah | PG-02 |
| PG-04 | Kartu: `terbit`, `cabut`, `cari` (HMAC, laju, galat seragam, `lj_akses`), halaman tetap `GET /kartu/<kode>` di `src/worker.js` (Q1) | `warga-api` | `security-reviewer`, `guard-api` | uji rute kartu: terbit sekali, galat seragam, `/kartu` identik dan tanpa D1 | PG-01 |
| PG-05 | Blok QR dan lembar cetak A6 (`public/lapor/data/kartu.js`, `kartu.css`), tanpa nama orang (Q2); QR vendor dimuat sekali | `layar-peta` | `inp-reviewer`, `selera-angka`, `security-reviewer` | uji DOM isi QR hanya kode; tinjau `http://localhost:8800/lapor/data/` tab Kartu | PG-04 |
| PG-06 | Pindai kartu (`BarcodeDetector`, cadangan ketik kode), tampilan keluarga untuk petugas (Q12), tombol Cabut dan terbit ulang | `layar-peta` | `inp-reviewer`, `security-reviewer` | uji DOM dan pindai gambar uji; tinjau tab Kartu | PG-05 |
| PG-07 | Rute `kartu/pindah`: tutup dan buka `pg_tempat`, perbarui `jiwa.titik`, `lj_jejak` aksi `pindah`, hitung ulang rekap dua titik, idempoten `klien_id`; hanya tim berkas (Q4) | `warga-api` | `guard-api`, `security-reviewer` | uji rute pindah: rekap tanggal lalu tidak berubah, 409 tujuan tidak aktif | PG-03, PG-04 |
| PG-08 | Penjaga lintas berkas: kartu berkas lain dan titik berkas lain ditolak seragam, tanpa petunjuk (Q8); uji bahwa tidak ada jalan pindah antarkab | `warga-api` | `security-reviewer` | uji rute bagian lintas berkas | PG-07 |
| PG-09 | Rute distribusi `catat` dan `batal`, peringatan ganda, rekap per posko per butir (Q9, Q10, Q11), tanpa tulis LogPal | `warga-api` | `guard-api`, `security-reviewer` | uji rute distribusi: append-only, `CHECK`, tulis kalah bila berkas tertutup | PG-07 |
| PG-10 | Tab Posko: sarana, tabel kebutuhan, kartu distribusi, formulir catat dan batal, tampilan penerima dari hasil pindai; teks lewat `bahasa-indonesia-plain` | `layar-peta` | `inp-reviewer`, `selera-angka`, `security-reviewer` | tinjau `http://localhost:8800/lapor/data/` tab Posko; uji DOM "belum didata" bukan 0 | PG-03, PG-09 |
| PG-11 | Luring: tiga butir antrean (`kartu_pindai`, `distribusi`, `pindah`) lewat `antre.js` biasa, tanpa nama di perangkat, kirim ulang idempoten, penolakan server ditandai di layar | `layar-peta` | `inp-reviewer`, `security-reviewer` | `tests/lapor/pengungsian_luring.test.mjs` | PG-06, PG-10 |
| PG-12 | Penutupan: versi beku memuat `distribusi` dan `kartu` tanpa penerima; kartu `kedaluwarsa` saat penutupan diterima (Q13) | `warga-api` | `validasi-model`, `security-reviewer` | uji rute penutupan: isi beku tanpa pribadi dan tanpa penerima | PG-09 |
| PG-13 | Gerbang `tests/agen/gerbang-kartu-tanpa-pribadi.test.mjs` dengan mode gagal; daftarkan di gerbang ilmu agent bila pemilik berkas baru perlu | `penulis-gerbang` | `security-reviewer` | `node --test tests/agen/gerbang-kartu-tanpa-pribadi.test.mjs` | PG-05 |
| PG-14 | Perintah WA `kartu`, `pindah`, `bagi` di `src/lapor_lanjut_mesin.js`, tanpa AI, balasan tanpa nama; naikkan versi Lapor dan changelog | `warga-api` | `security-reviewer` | uji mesin: penyadap AI tidak terpanggil, balasan tanpa pribadi | PG-07, PG-09 |
| PG-15 | Rincian staf di `/lapor/meja`: seksi Posko dan Distribusi, Tampilkan tercatat; uji F0 bagian 3 RENCANA-UJI dengan catatan hasil | `layar-peta` | `inp-reviewer`, `selera-angka`, `security-reviewer` | tinjau `http://localhost:8800/lapor/meja`; catatan F0 di akhir berkas ini | PG-10, PG-12 |

## Langkah pemilik (bukan tiket kode)

- Menerapkan migrasi paket ini di D1 produksi (belum ada yang menerapkannya; tanpa migrasi rute menjawab 503 dan layar tetap tampil tanpa tab Posko dan Kartu).
- Menjawab Q1, Q2, Q3, Q5 sebelum F1; Q15 sebelum kartu dipakai untuk keluarga berisiko.
- Memasok teks standar kemanusiaan lain bila hendak dipakai di samping Perka 7/2008.

Tiket tidak digandakan dengan paket lain: pencarian orang hilang tetap `OH-*`, stok gudang `LG-*`, tawaran bantuan organisasi `TW-*`, tahap 2 dasar `LJ-*`.
