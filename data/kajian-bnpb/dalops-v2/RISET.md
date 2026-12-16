# RISET: Dalops v2

## Yang berlaku (K4-K7): riwayat panel kiri Pusdalops

| Tanggal | Commit | Panel kiri |
| --- | --- | --- |
| 11 Nov 2026 | `3bc43cdcf` "Menu Pusdalops: 13 butir jadi 6 grup" | daftar tulisan tangan di `public/bnpb/menu_pusdalops.js` |
| sampai 24 Nov 2026 | `9ac79754f` | 12 butir, 6 grup (Pantau 3, Logbook, Laporan 2, Operasi 3, Perencanaan 2, Kontak) |
| 25 Nov 2026 | `cfdc34819` PS-01, `8a065cd3c` PS-03, `6ad2a8596` PS-04 | registri 141 entri, semua halaman staf masuk panel, 8 grup |
| 11 Des 2026 | | 77 butir untuk admin; per peran: pusdalops 29, koordalops 29, pimpinan 29, operator_cc 50 |

Menu ringkas per peran (registri 11 Des 2026): pusdalops 9 butir, koordalops 10, pimpinan 10, operator_cc 12, tmc 4, udara 3, verifikator 3; sisanya di "Halaman lain".

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


Riset paket ini adalah bedah kode Dalops yang sudah jalan, karena v2 menyusun ulang layar yang ada, bukan membuat kemampuan baru. Angka per 11 Des 2026.

## R1. Isi Dalops sekarang

| Bagian | Berkas | Baris | Isi yang tampil |
| --- | --- | --- | --- |
| Kerangka, tab, peta, tabel per jenis | `public/bnpb/dalops.js` | 1.398 | 14 tab; per jenis logbook: Peta Pantauan, Kondisi terkini (13 kolom, 4 tingkat), Kabar luar, Kelengkapan data, Tren, Peringatan dini, Prakiraan dan kejadian, Usulan langkah, Penanganan dan bantuan, Status layanan, Lapor Bencana |
| Hitungan murni | `public/bnpb/dalops_hitung.js` | 436 | kelompok, perProv, perluDitanya, statusKab, siaga, statusDariPrediksi, mitigasi, pesan WA, xlsx |
| Karhutla | `public/bnpb/dalops_karhutla.js` | 223 | peta hotspot, 7 ubin, Kondisi terkini, Kelengkapan data, Penanganan |
| Gunung api | `public/bnpb/dalops_gunungapi.js` | 193 | peta, 4 ubin level, kartu per gunung Siaga dan Awas, tabel Waspada |
| Prakiraan dan kejadian | `public/bnpb/dalops_prakiraan.js` | 177 | pemilih 7 tanggal, 4 kotak Kena, Luput, Belum ada laporan, Tenang, peta, tabel 120 baris |
| Dampak peringatan | `public/bnpb/dalops_dampak.js` | 124 | peta status prakiraan, tabel desa 11 kolom |
| Laporan Masuk | `public/bnpb/dalops_laporan_masuk.js` | 219 | Rekap harian, Data BPBD, Perlu ditagih, Kejadian baru, Pengkinian |
| Tren, Lifeline, Lapor, Ekspor | `dalops_tren.js`, `dalops_lifeline.js`, `dalops_lapor.js`, `dalops_ekspor.js` | 363 | grafik tahunan, ringkasan layanan, kelompok laporan warga, ekspor 4 format |
| Tab pembuka Data Bencana | `public/bnpb/data_bencana.js`, `public/bnpb/dibi_tren.js` | 1.583 | DIBI 365 hari, statistik sejak 2008, rekonsiliasi tiga sumber |

## R2. Duplikasi yang ditemukan

1. Peta: satu per tab jenis, ditambah peta Data Bencana, gunung api, Dampak, dan peta prakiraan per jenis. Tab jenis dirakit di latar, jadi petanya ikut dibangun walau tidak dilihat.
2. Saringan wilayah (provinsi, kab/kota) ada di Data Bencana, Statistik DIBI, Tren, Dampak, dan Kondisi terkini. Saringan status ada di peta dan di tabel yang sama.
3. "Siapa harus ditanya" ada di empat tempat dengan empat bentuk tabel, semuanya berujung tombol WA.
4. Level prakiraan ada di peta, Peringatan dini, Prakiraan dan kejadian, dan tab Dampak.
5. Total terdampak muncul di ubin, kalimat judul, subtotal provinsi, dan baris Jumlah.

## R3. Pola yang dipakai ulang

- Peta penuh dengan panel mengambang yang bisa ditarik: `public/inti/tarik_lebar.js` (`TarikLebar.pasang`, dipakai juga peta utama), tata letak legenda meniru `#legenda` peta utama.
- Mesin angka dan pesan: `DalopsHitung`, `DalopsKarhutla.rakit` dan `perluDitanya`, `DalopsPrakiraan.prediksi`, `Besok.levelSel`.
- Kontak Pusdalops BPBD dari `/data/bpbd.json` dengan aturan yang sama dengan fungsi `kontak()` di `dalops.js`.

## R4. Praktik lazim

Layar pusat operasi darurat umumnya menaruh gambaran umum di satu layar (peta dan daftar kejadian aktif), lalu rincian per kejadian saat dipilih. Pemilahan per jenis bencana dilakukan dengan saringan, bukan halaman terpisah. Pola ini sudah dipakai repo ini di `/lapor/meja` dan `/bnpb/operasi-lapangan`.
