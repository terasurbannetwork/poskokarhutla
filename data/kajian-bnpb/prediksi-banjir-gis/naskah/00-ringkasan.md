# Ringkasan untuk Pimpinan

:::kalimat
Prediksi banjir yang akurat tidak lahir dari satu metode atau satu parameter, melainkan dari tiga hal: inventaris kejadian banjir yang baik, bobot parameter yang dipelajari dari data, dan uji pada wilayah serta tahun yang tidak dipakai menyusun model. Metode berbasis data seperti random forest lebih akurat dari pembobotan pakar (AHP), tetapi angka akurasi 0,9 lebih yang banyak dilaporkan umumnya terlalu optimistis.
:::

:::kartu
0,87 sampai 0,94 | AUC random forest dan XGBoost yang dilaporkan untuk peta kerawanan banjir di Indonesia dan negara tetangga
0,74 sampai 0,85 | AUC metode pembobotan pakar (AHP) pada studi yang sama atau sejenis
0,04 sampai 0,09 | Kelebihan AUC bila model diuji dengan titik acak, dibanding uji per blok wilayah
0,778 lawan 0,891 | AUC model XGBoost faktor fisik terbaik lawan riwayat kejadian tiga tahun, uji sendiri pada 7.270 kecamatan
:::

## Apa masalahnya

Peta bahaya banjir yang dipakai saat ini (InaRISK, sesuai Perka BNPB Nomor 2 Tahun 2012) disusun dengan menumpuk faktor fisik berbobot, cara yang dalam pustaka disebut multi-criteria decision analysis (MCDA). Banyak penelitian kampus di Indonesia memakai cara yang sama dengan bobot AHP. Pertanyaannya, apakah cara ini cukup akurat untuk dipakai menentukan prioritas dan peringatan, dan apa yang bisa menaikkan akurasinya.

## Lima kesimpulan

:::temuan
#### 1. Bedakan dua jenis prediksi
Peta kerawanan menjawab di mana banjir mungkin terjadi; prakiraan menjawab kapan. Peta kerawanan memakai faktor statis seperti elevasi dan jarak sungai. Prakiraan memakai hujan dan debit yang berubah tiap hari. Keduanya perlu, dan akurasinya diukur dengan cara berbeda.
#### 2. Metode berbasis data lebih akurat dari AHP, bila ada inventaris kejadian
Random forest dan XGBoost melaporkan AUC 0,87 sampai 0,94; AHP 0,74 sampai 0,85. AHP hanya memeriksa konsistensi pendapat pakar, bukan ketepatan peta. AHP tetap berguna untuk wilayah yang tidak punya catatan kejadian, asal hasilnya diuji.
#### 3. Parameter terkuat adalah bentuk lahan dan hujan ekstrem
Elevasi, ketinggian di atas alur sungai terdekat, jarak ke sungai, lereng, indeks kebasahan topografi, dan curah hujan ekstrem paling konsisten berpengaruh. Tutupan lahan menaikkan akurasi, tetapi harus dari tahun yang sama dengan kejadian. Curah hujan rata-rata tahunan, yang sering diberi bobot terbesar, bukan pemicu banjir.
#### 4. Angka akurasi tinggi di pustaka perlu dibaca hati-hati
Sebagian besar makalah menguji model dengan titik acak di wilayah yang sama, tanpa pembanding sederhana. Kajian ini menguji sendiri lima metode pada 7.270 kecamatan dengan aturan yang dikunci lebih dulu. XGBoost (AUC 0,778) dan random forest (0,769) lebih tepat dari kepadatan penduduk (0,689), sedangkan AHP bobot pustaka (0,670) tidak. Tidak ada model yang lebih tepat dari riwayat kejadian tiga tahun terakhir (0,891). Faktor terpenting model adalah lahan terbangun, sehingga dengan label dari berita model sebagian membaca paparan, bukan hanya bahaya. DEM FABDEM tidak terbukti lebih tepat dari GLO-90 pada skala kecamatan.
#### 5. Untuk menentukan waktu, perlu model hidrologi dan ambang hujan per wilayah
Model HEC-HMS dan HEC-RAS 2D ITB untuk banjir Jakarta Maret 2025 mencapai NSE 0,52 sampai 0,64. Model AI global Google Flood Hub memberi prakiraan andal sampai tujuh hari di sungai besar tanpa alat ukur. Ambang hujan harus ditetapkan per wilayah dan musim.
:::

## Tiga keputusan yang diminta

:::keputusan
#### Keputusan 1: ganti bobot pakar dengan bobot dari data
Rekomendasi: peta kerawanan baru memakai random forest atau XGBoost yang dilatih dengan inventaris kejadian, dengan AHP hanya sebagai cadangan di wilayah tanpa catatan kejadian. Sampai model itu lebih tepat dari riwayat kejadian, riwayat kejadian kecamatan tetap menjadi acuan prioritas.
#### Keputusan 2: tetapkan aturan uji sebelum model dipakai
Rekomendasi: model baru hanya dipakai bila lulus uji pada wilayah dan tahun yang ditahan, dan mengalahkan riwayat kejadian serta kepadatan penduduk.
#### Keputusan 3: perbaiki inventaris kejadian lebih dulu
Rekomendasi: kumpulkan poligon genangan dari citra radar Sentinel-1, laporan BPBD, dan peta genangan resmi daerah, karena kualitas inventaris menentukan batas atas akurasi model.
:::

## Batas kajian

Angka AUC dari pustaka sebagian besar diambil dari abstrak dan belum diperiksa ke naskah lengkap; wilayah, data, dan cara ujinya berbeda sehingga tidak dapat diperingkat langsung. Hasil uji Centurisk97 memakai label tingkat kabupaten dan kecamatan, belum tingkat poligon genangan. Uji lima metode adalah uji pakai ulang, karena label 2022 sampai 2025 sudah pernah dibuka sekali; semua model berstatus hipotesis sampai lolos uji prospektif dengan kejadian 2026 ke atas. Istilah teknis dijelaskan di Glosarium (Lampiran B).
