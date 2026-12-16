# Uji kewajaran "129.956 ha dipadamkan" per 12 Oktober 2026

Dikerjakan 2 Desember 2026. Skrip `uji.py` (laporan harian, rasio, bootstrap), hasil `hasil.json`.

## Asal angka

- Masuk repo 13 Oktober 2026 (commit 5c6e8caf4) sebagai angka ketik tangan dari rekap rapat terbatas 12 Oktober 2026 yang diteruskan pemilik.
- Tabel BNPB 12 Oktober yang sama (Bisnis, dikutip Harian Jogja 13 Okt) memuat tiga kolom untuk enam provinsi prioritas:
  kumulatif terbakar 129.899,59 ha, dipadamkan 129.260,36 ha, belum padam 639,23 ha. Dipadamkan enam provinsi + 696 ha wilayah lain = 129.956 ha.
- Cara hitung yang disebut di tabel: data SiPongi Kemenhut 1 Januari sampai 31 Juli 2026 (72.009,10 ha) ditambah "hitungan manual"
  1 Agustus sampai 11 Oktober (57.376,60 ha), ditambah 513,89 ha kebakaran baru Taman Nasional Tanjung Puting.
- Jadi "dipadamkan" = kumulatif terbakar dikurangi yang belum padam. Bagian Januari sampai Juli adalah luas terbakar SiPongi, bukan hasil operasi pemadaman.

## Uji

| Uji | Hasil |
| --- | --- |
| Laju harian yang diperlukan | 129 ribu ha butuh rata-rata 1.255 ha per hari bila dihitung 1 Jul sampai 11 Okt. Laporan resmi: 28 Sep 431,5 ha padam; 24 sampai 30 Sep rata-rata 543 ha per hari; 11 Okt 451 ha |
| Rasio padam per hotspot (14 hari berdata, 28 Sep sampai 8 Nov) | median 0,116 ha per hotspot (rentang 0,062 sampai 0,210) |
| Seluruh musim 1 Jan sampai 11 Okt (584.270 hotspot) | estimasi 67 ribu ha (selang 95 persen 50 sampai 82 ribu); klaim 129 ribu ha di luar selang |
| Bagian "hitungan manual" 1 Agu sampai 11 Okt (537.365 hotspot) | estimasi 62 ribu ha (selang 95 persen 48 sampai 74 ribu); klaim 57,4 ribu ha **di dalam selang** |
| Kalteng: dua angka kumulatif resmi (4.499 ha per 21 Agu dari Posko Kalteng, 22.780 ha per 12 Okt) | rasio turun dari 0,150 ke 0,083 ha per hotspot saat puncak; wajar karena kapasitas operasi jenuh |
| Per provinsi (klaim dibanding hitungan dari laporan harian) | Riau 23 kali, Kalsel 8 kali, Kalbar 7 kali, Kalteng 1,9 kali, Jambi 1,6 kali, Sumsel 0,6 kali. Riau, Kalsel, dan Kalbar besar karena memuat luas terbakar SiPongi Januari sampai Juli |
| Keruntutan seri | 23 Agu 73.425 ha lalu 7 Sep 72.009 ha (turun); angka 7 Sep sama persis dengan dasar SiPongi 31 Juli |

## Kesimpulan

1. Bagian Agustus sampai Oktober (57,4 ribu ha) konsisten dengan laporan harian Satgas dan aktivitas hotspot.
2. Angka 129.956 ha bukan luas yang dipadamkan Satgas. Sekitar 72 ribu ha di dalamnya adalah luas terbakar SiPongi Januari sampai Juli yang diberi label dipadamkan.
3. Label yang tepat: "luas terbakar kumulatif (SiPongi s.d. Juli + laporan operasi Agustus sampai Oktober), dikurangi yang belum padam".
4. Sesudah 12 Oktober belum ada angka kumulatif resmi; BNPB hanya merilis luas dalam penanganan per hari (data GIS, bersifat sementara).

Batasan: rasio dihitung dari hari akhir musim (28 Sep sampai 8 Nov) dan hanya enam provinsi; hotspot memakai semua tingkat keyakinan.
Arti "hitungan manual" tidak dijelaskan BNPB; kemungkinan penjumlahan laporan harian Satgas.

## Sumber utama

- Tabel 12 Okt: https://news.harianjogja.com/r-1274878/karhutla-kalimantan-capai-51389-hektare-asap-hambat-pemadaman
- 129.956 ha: https://investortrust.id/national/119107/
- 7 Sep 72.009,10 ha: https://infopublik.id/kategori/bencana/987866/update-penanganan-karhutla-7106965-hektare-lahan-berhasil-dipadamkan
- 23 Agu 73.425 ha: https://news.republika.co.id/berita/tk85dx393/bnpb-luas-karhutla-di-enam-provinsi-capai-73-425-hektare
- 24 sampai 30 Sep 3.799,73 ha: https://www.antaranews.com/berita/5767043/bnpb-padamkan-379973-hektare-karhutla-di-enam-provinsi
- 28 Sep: https://bnpb.go.id/berita/perkembangan-situasi-terkini-penanganan-karhutla-di-6-provinsi-prioritas
- Laporan harian Satgas 26 Okt sampai 27 Nov: data/laporan-bnpb/penanganan-karhutla/*/wa-satgas.txt; GIS BNPB 11 Okt: public/data/bnpb.json
