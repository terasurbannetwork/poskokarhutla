# TIKET (PH-*)

Kerjakan urut; tiap tiket hanya cakupannya.

| No | Tiket | Pengerja | Bukti |
| --- | --- | --- | --- |
| PH-00 | AGENTS.md bagian baca-dulu, pemilik berkas di roster, folder uji (entri registri `/potensi` masuk bersama PH-09) | `mekanik-mesin`, `warga-api` | `npm run uji:agen` |
| PH-01 | `kelas_desa_bnpb.py`: tarik, periksa, tulis kelas desa dan kelas kab; laporkan sebaran K (D23) | `siklus` | U1, U13, U14 |
| PH-02 | Status: K dari kelas desa, BDG, sidik v3, label uji balik bandang terpisah | `prediksi` | U2 |
| PH-03 | `iklim.py` cadangan IOD BoM dan umur | `pipa-data` | U4 |
| PH-04 | `debit_glofas.py` keluaran `debit_kab.json` | `banjir` | U5 |
| PH-05 | `analisis_wilayah.py` | `prediksi` | U3 |
| PH-06 | Workflow: `hth.py`, `debit_glofas`, `analisis_wilayah`, `kelas_desa_bnpb` bulanan | `mekanik-mesin` | lint workflow |
| PH-07 | Rute `src/potensi.js` dan katalog rekomendasi | `warga-api` | U6, U7 |
| PH-08 | Fungsi murni di `public/inti/dampak_peringatan.js` | `inti-layar` | U8 |
| PH-09 | Cangkang `/potensi`: pil tab, peta bersama, panel lipat, lembar bawah; entri registri `src/peta_situs.js`; daftarkan layar di `LAYAR` gerbang kartu standar, gerbang tanpa kesimpulan, dan gerbang token warna; pola klien dirujuk ke skill `modern-web-guidance` | `layar-peta`, `warga-api` | U10, U11 |
| PH-10 | Tab Status dan kartu fakta | `layar-peta` | U10, U11 |
| PH-11 | Tab Dampak dan Iklim | `layar-peta` | U10 |
| PH-12 | Tab Analisis, Lapisan, Ringkasan, Sumber | `layar-peta` | U10 |
| PH-13 | Tab Rekomendasi (staf) dan tautan dari Alun-alun | `layar-peta` | U6, U10 |
| PH-14 | `/docs` metode dan sumber | `docs-situs` | `python3 -I scripts/docs/bangun.py --cek` |
| PH-15 | Gerbang U9 | `penulis-gerbang` | U9 |
| PH-16 | Pemeriksaan bersih: `validasi-model` (K baru, BDG), `security-reviewer` dan `guard-api` (rute), `inp-reviewer` dan `selera-angka` (layar) | pemeriksa | laporan |

## Status 1 Des 2026

| Tiket | Status | Bukti |
| --- | --- | --- |
| PH-00 | selesai | 8ad795311 |
| PH-01, PH-04, PH-07, PH-09 | selesai | 797e2fae9 |
| PH-02 | selesai | 574cf999d |
| PH-03 | selesai dengan simpangan | `scripts/data/iklim.py` memakai DMI dari OISST; cadangan BoM sengaja tidak dipakai karena situsnya memblokir akses otomatis (403) |
| PH-05 | selesai | 32c37c44f |
| PH-06 | selesai | 1543ad885 |
| PH-08 | selesai | 83a338e19 |
| PH-10, PH-13 | selesai | fc9371f35 |
| PH-11 | selesai | b2929c49e |
| PH-12 | selesai | b3d2fbd13 |
| PH-14 | selesai | fadbab5fb, fc9371f35 |
| PH-15 | selesai | 2e03fea61 |
| PH-16 | selesai | 70d6fb5c7, f43611636 |

Catatan: pemasangan layar sudah dialihkan ke mode Peringatan `/lapor` (K7).
