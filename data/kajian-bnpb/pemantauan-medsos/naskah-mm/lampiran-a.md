# Lampiran A. Rincian Rencana Anggaran Biaya

Semua angka dalam rupiah, dibulatkan ke ribuan. Kurs Rp16.500 per dolar Amerika Serikat. Harga model dibaca dari daftar model OpenRouter pada 26 November 2026 dan wajib diperiksa ulang saat saldo diisi.

## A.1 Dasar hitung klasifikasi

Volume 3.000 kabar per hari yang lolos penyaring kata, dikirim 20 kabar per permintaan, sehingga 150 permintaan per hari atau 4.500 permintaan per bulan. Tiap permintaan berisi 1.500 token instruksi tetap dan 4.000 token kabar (5.500 token masukan), dan menghasilkan 1.200 token keluaran JSON. Untuk model di OpenRouter, instruksi tetap dihitung penuh tanpa potongan cache supaya anggaran tidak kurang.

Tabel A.1. Hitungan biaya klasifikasi per bulan

| Model | Masukan 24,75 juta token (US$) | Keluaran 5,4 juta token (US$) | Jumlah (US$) | Jumlah (Rp) |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.7 Flash | 0,74 | 0,70 | 1,45 | 24.000 |
| gpt-oss-120b | 1,24 | 1,35 | 2,59 | 43.000 |
| Gemma 4 26B | 1,88 | 1,38 | 3,26 | 54.000 |
| DeepSeek V4.1 Flash | 3,47 | 2,27 | 5,73 | 95.000 |
| GLM-5.3 Flash | 3,71 | 2,70 | 6,41 | 106.000 |
| Claude Haiku 5.5, dengan cache instruksi | Lihat kajian Opsi Biaya Rendah | | 4,79 | 79.000 |

Sumber: perhitungan kajian ini.

## A.2 Ringkasan kandidat kejadian baru

Sekitar 5 kandidat kejadian baru per hari, atau 150 per bulan. Tiap ringkasan berisi 8.000 token masukan dan 600 token keluaran. Dengan DeepSeek V4.1 Flash: 150 × (8.000 × US$0,14 per juta + 600 × US$0,42 per juta) = US$0,21, atau sekitar Rp3.000.

## A.3 Uji balik pemilihan model (biaya sekali)

Lima model dijalankan pada contoh 50.000 kabar arsip dengan susunan permintaan yang sama dengan Subbab A.1.

Tabel A.2. Biaya uji balik sekali

| Model | Contoh 50.000 kabar (Rp) | Seluruh arsip sekitar 200.000 kabar (Rp) |
| --- | ---: | ---: |
| Qwen3.7 Flash | 13.000 | 53.000 |
| gpt-oss-120b | 24.000 | 95.000 |
| Gemma 4 26B | 30.000 | 120.000 |
| DeepSeek V4.1 Flash | 53.000 | 210.000 |
| GLM-5.3 Flash | 59.000 | 235.000 |
| Jumlah | 178.000 | 713.000 |

Sumber: perhitungan kajian ini. Ukuran arsip 200.000 kabar adalah perkiraan.

## A.4 Rencana anggaran biaya

Tabel A.3. Biaya rutin per bulan

| No | Uraian | Volume dan harga satuan | Per bulan |
| ---: | --- | --- | ---: |
| 1 | Klasifikasi model murah | Tabel A.1, batas atas DeepSeek V4.1 Flash | 95.000 |
| 2 | Ringkasan kandidat kejadian baru | Subbab A.2 | 3.000 |
| 3 | Biaya isi saldo OpenRouter | Sekitar 5,5 persen dari saldo yang dipakai [BELUM TERVERIFIKASI] | 5.000 |
| 4 | Mac mini kantor | Sudah ada, menyala 24 jam | 0 |
| 5 | Cloudflare paket gratis (R2 dan D1) | Sinyal dan keputusan piket saja | 0 |
| 6 | GitHub Actions | Cadangan penarik berita dan pemeriksa tanda hidup | 0 |
| 7 | Bot WhatsApp | Sudah ada | 0 |
| 8 | Verifikasi | Piket Pusdalops | 0 |
|  | Jumlah |  | 103.000 |
|  | Cadangan 10 persen |  | 10.000 |
|  | Jumlah per bulan |  | 113.000 |
|  | Jumlah 12 bulan |  | 1.356.000 |
|  | Uji balik sekali (Tabel A.2, contoh 50.000 kabar) |  | 178.000 |
|  | Jumlah tahun pertama |  | 1.534.000 |

Sumber: perhitungan kajian ini.

Pengembangan dikerjakan swakelola oleh Tim Sus IT BNPB. X tidak dianggarkan karena ditunda sampai sistem stabil (Subbab 3.11). Bila pimpinan ingin mengurangi risiko listrik padam, satu tambahan yang disarankan adalah catu daya cadangan untuk Mac mini dan modem; harganya belum dihitung di kajian ini.

## A.5 Pengaman tagihan

1. Saldo OpenRouter prabayar diisi paling banyak Rp150 ribu per bulan, sehingga tagihan tidak dapat melampaui saldo.
2. Bila saldo OpenRouter habis, sistem pindah ke model lokal di Mac mini dan tidak pernah pindah otomatis ke layanan berbayar lain.
3. Uji balik dijalankan dengan saldo terpisah sebesar Tabel A.2, sehingga tidak memakan saldo operasi bulanan.
