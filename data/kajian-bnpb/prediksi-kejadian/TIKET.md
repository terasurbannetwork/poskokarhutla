# TIKET: Prakiraan lawan Kejadian (PK-*)

Status diperbarui 1 Des 2026: PK-0 sampai PK-7 selesai (sebelumnya per 20 Nov 2026). Kerjakan berurutan; tiap tiket hanya cakupannya.

| ID | Tiket | Pengerja, pemeriksa | Status |
| --- | --- | --- | --- |
| PK-0 | Paket dokumen ini, bagian baca-dulu di `AGENTS.md`, tombol ↔ `/lapor/meja` dihapus (K6) | induk | selesai |
| PK-1 | `dalops_hitung.js`: `pasangkan()` dengan level dari `/prediksi/besok_inti.js`, `ubin()`, uji murni + golden | `ruang-bnpb` | selesai (26294bf5c) |
| PK-2 | Dalops banjir dan longsor membaca `prediksi.json` (K4), `status.json` tidak dimuat lagi | `ruang-bnpb`, `inp-reviewer` | selesai (26294bf5c) |
| PK-3 | Prakiraan menyala di cuaca, gelombang, udara, karhutla | `ruang-bnpb`, `selera-angka` | selesai (26294bf5c) |
| PK-4 | Rute `GET /api/dalops/lapor` + uji integrasi | `warga-api`, `guard-api`, `security-reviewer` | selesai (d448b2553) |
| PK-5 | Seksi "Prakiraan dan kejadian": tanggal, ubin, tabel, pop-up | `ruang-bnpb`, `inp-reviewer`, `selera-angka` | selesai (26294bf5c) |
| PK-6 | Lapis peta: warna prakiraan, titik kejadian, titik laporan (K5) | `ruang-bnpb`, `inp-reviewer` | selesai (26294bf5c) |
| PK-7 | Label `logbook` di `/api/prediksi/konfirmasi`, `konfirmasi.py`, skor per label di `nilai.py` dan rapor | `warga-api` lalu `prediksi`, `validasi-model` | selesai (d448b2553 lalu 3636f4773) |
