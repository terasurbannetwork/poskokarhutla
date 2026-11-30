# BAB 5 Kesimpulan dan Rekomendasi

## 5.1 Kesimpulan

1. Untuk peta kerawanan, metode berbasis data (random forest, XGBoost) memberi akurasi tertinggi bila inventaris kejadian tersedia, dengan AUC dilaporkan 0,87 sampai 0,94, di atas AHP (0,74 sampai 0,85). AHP tetap berguna di wilayah tanpa catatan kejadian, asal diuji.
2. Parameter terkuat adalah elevasi dan ketinggian di atas alur sungai, jarak ke sungai, lereng, indeks kebasahan topografi, dan curah hujan ekstrem. Tutupan lahan berpengaruh, tetapi harus dari tahun yang sama dengan kejadian dan diperiksa terhadap kepadatan penduduk. Curah hujan rata-rata tahunan bukan parameter yang tepat.
3. Angka akurasi di pustaka umumnya terlalu optimistis karena uji acak, tanpa pembanding, dan titik negatif yang belum tentu kering. Pada uji Centurisk97 di 7.270 kecamatan, model sembilan faktor fisik mencapai AUC 0,728, kalah dari riwayat kejadian (0,909), sementara InaRISK (0,688) hampir setara kepadatan penduduk (0,678).
4. Uji sendiri lima metode pada 7.270 kecamatan, dengan aturan yang dikunci sebelum hasil dibuka, memberi AUC XGBoost 0,778, random forest 0,769, regresi logistik 0,707, frequency ratio 0,703, dan AHP bobot pustaka 0,670. Hanya XGBoost dan random forest yang lebih tepat dari kepadatan penduduk (0,689). Tidak ada model, termasuk model gabungan terbaik (0,887), yang lebih tepat dari riwayat kejadian tiga tahun terakhir (0,891). FABDEM tidak terbukti lebih tepat dari GLO-90 pada skala kecamatan. Faktor terpenting model adalah lahan terbangun, sehingga dengan label dari berita model ini sebagian membaca paparan dan sorotan media. Semua model berstatus hipotesis, belum lolos uji.
5. Untuk prakiraan waktu, model hidrologi dan hidraulika per DAS memberi kedalaman dan luas genangan (NSE 0,52 sampai 0,64 pada banjir Jakarta Maret 2025), model AI global memberi prakiraan andal sampai tujuh hari di sungai besar, dan ambang hujan harus per wilayah dan musim. Akurasi prakiraan lebih dibatasi mutu data kejadian dan hujan daripada metode.

## 5.2 Rekomendasi

:::aksi
#### Segera
Kumpulkan inventaris genangan bertanggal dari Sentinel-1, BPBD, Pusdalops, dan peta resmi daerah. Tetapkan aturan uji bersama: uji per blok wilayah dan waktu, pembanding riwayat kejadian dan kepadatan penduduk.
#### Tiga sampai enam bulan
Latih ulang XGBoost dan random forest dengan label genangan radar Sentinel-1, bukan label berita, pada sel 30 m di beberapa DAS percontohan, misalnya Citarum Hulu dan Ciliwung, lalu uji pada DAS lain dan kejadian 2026 ke atas yang belum pernah dibuka. Sampai itu, riwayat kejadian kecamatan tetap acuan peta kerawanan.
#### Sesudah lulus uji
Pakai peta yang lulus sebagai lapisan kerawanan baru berdampingan dengan InaRISK, gabungkan dengan prakiraan hujan dan debit untuk peringatan, dan usulkan pemutakhiran metode bahaya banjir dalam pedoman pengkajian risiko.
:::

Sampai ada model yang lulus uji, peta kerawanan apa pun, termasuk hasil kajian kampus dan pihak ketiga, sebaiknya ditampilkan sebagai perkiraan dengan keterangan cara ujinya, bukan sebagai kepastian.
