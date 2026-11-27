# BAB 4 Pembahasan

## 4.1 Mengapa metode berbasis data lebih akurat, dan kapan tidak

Metode berbasis data lebih akurat karena bobotnya ditentukan oleh kejadian nyata, bukan pendapat. Random forest dan XGBoost juga dapat menangkap hubungan yang tidak lurus, misalnya pengaruh elevasi yang hanya kuat di bawah ketinggian tertentu, dan interaksi antarfaktor, misalnya lereng landai yang hanya berbahaya bila dekat sungai. Bobot AHP tidak dapat menangkap keduanya, dan sering menghitung pengaruh yang sama dua kali karena elevasi, lereng, jarak sungai, dan HAND saling tumpang tindih.

Keunggulan itu hilang dalam tiga keadaan:

- inventaris kejadian sedikit atau tidak mewakili, misalnya hanya dari satu kejadian besar;
- inventaris lebih mencerminkan kebiasaan melapor daripada genangan nyata, seperti yang tampak pada uji InaRISK lawan DIBI;
- model dipakai di wilayah yang sangat berbeda dari wilayah latihnya.

Karena itu, MCDA dan AHP tidak perlu dibuang. Peran yang tepat untuk AHP adalah menyusun peta awal di wilayah tanpa catatan kejadian, menyatukan pendapat pakar daerah, dan menjadi pembanding. Peta AHP tetap harus diuji terhadap kejadian sebelum dipakai untuk keputusan.

## 4.2 Rancangan prediksi banjir yang akurasinya dapat dipertanggungjawabkan

Berdasarkan Bab 3, akurasi tinggi tidak dicapai dengan memilih algoritma tercanggih, tetapi dengan menyusun seluruh rantai dengan benar. Tabel 4.1 menyusun rancangan yang diusulkan.

Tabel 4.1. Rancangan prediksi banjir berbasis GIS untuk BNPB

| Tahap | Isi | Alasan |
| --- | --- | --- |
| 1. Inventaris kejadian | Gabungkan DIBI, laporan BPBD, logbook Pusdalops, poligon genangan radar Sentinel-1 (Copernicus GFM), peta genangan resmi daerah, UNOSAT, dan PetaBencana; simpan sebagai titik atau poligon bertanggal | Mutu inventaris adalah batas atas akurasi model |
| 2. Unit analisis | Sel 30 sampai 100 m untuk peta rinci; kecamatan atau desa untuk peta operasi | DIBI per kabupaten terlalu kasar untuk peta kerawanan |
| 3. Parameter | Elevasi DEMNAS, HAND, jarak ke sungai, lereng, TWI, kerapatan aliran, hujan maksimum harian atau periode ulang, tutupan lahan setahun dengan kejadian, jenis tanah | Parameter dengan dasar fisik dan bukti terkuat |
| 4. Pembanding wajib | Riwayat kejadian, kepadatan penduduk, peta InaRISK | Model yang tidak mengalahkan pembanding belum berguna |
| 5. Model | Regresi logistik sebagai dasar; random forest atau XGBoost bila lebih baik pada uji; AHP hanya untuk wilayah tanpa inventaris | Model sederhana lebih mudah dijelaskan; model rumit hanya bila terbukti menambah |
| 6. Uji | Uji per blok wilayah (misalnya per DAS atau provinsi) dan per waktu (latih tahun lama, uji tahun baru); aturan uji ditulis sebelum data uji dibuka | Mencegah akurasi yang terlalu optimistis |
| 7. Ukuran | AUC dengan selang kepercayaan, AUC-PR, presisi dan recall pada ambang yang dipakai, CSI untuk poligon genangan | AUC sendiri tidak cukup bila kejadian jarang |
| 8. Penjelasan | Kontribusi tiap faktor per lokasi (misalnya SHAP), ditampilkan bersama ketidakpastiannya | Petugas perlu tahu mengapa suatu wilayah rawan |
| 9. Prakiraan waktu | Gabungkan peta kerawanan dengan prakiraan hujan BMKG, prakiraan debit GloFAS dan Google Flood Hub, serta ambang hujan per wilayah dan musim | Peta kerawanan tidak memberi tahu kapan |
| 10. Pembaruan | Ulangi latih dan uji tiap tahun sesudah musim hujan; catat skor tiap versi | Tutupan lahan dan pelaporan berubah dari tahun ke tahun |

Sumber: rancangan kajian ini, disusun dari Bab 3.

## 4.3 Cara memakai tutupan lahan dengan benar

Tutupan lahan perlu dipakai karena perubahannya, terutama hutan dan sawah menjadi lahan terbangun, menaikkan limpasan dan puncak banjir, seperti di Citarum Hulu. Agar tidak menyesatkan, tiga aturan berlaku:

1. Tahun peta tutupan lahan sama atau sedekat mungkin dengan tahun kejadian. Dengan Dynamic World atau peta tahunan KLHK, tiap kejadian dapat dipasangkan dengan tutupan lahan tahunnya.
2. Pengaruh tutupan lahan diperiksa sesudah kepadatan penduduk diperhitungkan, supaya model tidak sekadar belajar di mana orang tinggal dan melapor.
3. Untuk skenario perubahan lahan, misalnya pengaruh alih fungsi hutan di hulu, pakai model hidrologi per DAS seperti pada penelitian aforestasi Citarum Hulu, bukan peta kerawanan statistik. Peta kerawanan menggambarkan pola masa lalu, bukan sebab dan akibat.

## 4.4 Elevasi dan DEM

DEMNAS adalah DEM terbuka terbaik untuk Indonesia menurut penelitian Ibu Kota Nusantara, dan bebas dipakai. Untuk peta tingkat kota, DEM permukaan perlu dikoreksi dari gedung, karena gedung membuat kawasan padat tampak lebih tinggi. HAND sangat berguna di lembah sungai, tetapi uji Centurisk97 menunjukkan di dataran pesisir datar elevasi mutlak sama baiknya atau lebih baik. Karena itu kedua parameter sebaiknya dimasukkan bersama, dan model yang memilih bobotnya menurut wilayah.

Uji di subbab 3.5 membandingkan FABDEM 30 m, DEM tanpa gedung dan pohon, dengan GLO-90 90 m. Pada ringkasan per kecamatan, FABDEM tidak terbukti lebih tepat (selisih AUC +0,003). FABDEM menurunkan elevasi rata-rata sekitar 4 m dan mempercuram lereng, tetapi peringkat antarkecamatan hampir tidak berubah. Kelebihan DEM halus baru dapat dinilai pada peta sel 30 m di DAS percontohan. FABDEM berlisensi nonkomersial, sehingga untuk peta resmi DEMNAS atau GLO-30 yang dikoreksi lebih tepat dipakai.

## 4.5 Peluang kerja sama dengan ITB dan kampus lain

Penelitian ITB yang ditelaah menutup bagian-bagian yang berbeda: model klasifikasi GeoAI dengan data BIG, random forest per DAS, regresi logistik per kota, model hidrologi dan hidraulika banjir Jakarta, model hidrodinamika Kalimantan, dan pengaruh perubahan lahan di Citarum Hulu. Data banjir Jakarta Maret 2025 dari ITB Teknik Sipil terbuka di Zenodo dan memuat poligon genangan resmi DSDA dan BPBD DKI, yang sudah dipakai sistem Centurisk97 sebagai data uji. Kerja sama yang paling bermanfaat bukan meminta peta kerawanan baru, melainkan menyusun bersama inventaris genangan bertanggal dan aturan uji bersama, sehingga peta dari pihak mana pun dapat dibandingkan dengan ukuran yang sama.

## 4.6 Model faktor fisik sebagian membaca paparan dan sorotan berita

Label uji berasal dari Groundsource, yaitu kejadian banjir yang diekstrak dari berita. Jumlah kejadian yang tercatat naik tajam: sekitar 8 ribu per tahun pada 2016 sampai 2019 menjadi sekitar 36 ribu pada 2025. Jumlah kejadian pada periode uji (99,7 ribu) jauh lebih banyak dari periode latih (68,7 ribu). Label sering banjir dengan demikian mencerminkan sorotan media selain kejadian banjir itu sendiri.

Akibatnya terlihat pada faktor terpenting model faktor fisik: porsi lahan terbangun dan tutupan kedap air, bukan elevasi atau hujan. Lahan terbangun memang memperbesar limpasan, tetapi juga menandai tempat banyak orang tinggal dan tempat berita ditulis. Model ini lebih tepat dibaca sebagai ukuran paparan dan peluang tercatat, bukan ukuran kerawanan hidrologis murni. Lolosnya model faktor fisik melawan kepadatan penduduk tetap bermakna: faktor lahan, medan, dan hujan bersama-sama memberi informasi di atas jumlah penduduk. Namun bagian informasi yang murni hidrologis belum dapat dipisahkan dengan label berita.

Kenaikan jumlah berita juga membuat peluang dari model gabungan terlalu tinggi pada periode uji. Rata-rata peluang yang diberikan XGBoost gabungan 0,33, sedangkan porsi kecamatan yang benar sering banjir 0,26. Yang dapat dipakai dari model ini adalah urutan kecamatannya, bukan angka peluangnya.

Tiga langkah dapat memisahkan kedua hal itu. Pertama, latih ulang dengan label genangan dari citra radar Sentinel-1, yang tidak bergantung pada berita. Kedua, nilai model pada peta sel 30 m di DAS percontohan, tempat kelebihan FABDEM dapat terlihat. Ketiga, uji prospektif dengan kejadian 2026 ke atas yang belum pernah dibuka.

## 4.7 Keterbatasan

- Angka akurasi pustaka sebagian besar dari abstrak, dengan wilayah, data, dan cara uji yang berbeda. Rentang di Bab 3 tidak boleh dibaca sebagai peringkat metode yang pasti.
- Pencarian pustaka tidak sistematis penuh; sebagian tesis ITB hanya terbaca abstraknya.
- Uji sistem Centurisk97 memakai label tingkat kabupaten dan kecamatan dari laporan dan data Groundsource, yang memuat bias pelaporan. Uji dengan poligon genangan baru dilakukan di dua wilayah (koridor Ciliwung dan pesisir timur Sumatra).
- Label uji 2022 sampai 2025 sudah pernah dibuka sekali oleh uji model bahaya kecamatan pada 1 November 2026. Uji di subbab 3.5 adalah uji pakai ulang, bukan uji murni; koreksi Bonferroni hanya menebus sebagian. Uji murni baru mungkin dengan kejadian 2026 ke atas.
- Selang kepercayaan hanya mencerminkan ketidakpastian penilaian (pengambilan ulang 38 provinsi), bukan ketidakpastian pelatihan ulang model atau pembagian lipatan. Skor uji berasal dari lima model lipatan yang digabung.
- Data penduduk berasal dari tahun 2026, lebih baru dari periode uji. Riwayat DIBI kabupaten 2008 sampai 2021 tumpang tindih dengan periode label latih model gabungan. Keduanya bukan label uji, tetapi tidak sepenuhnya mendahului periode yang diprediksi.
- Sel DEM yang tingginya tepat 0 m dianggap laut, karena FABDEM dan GLO-90 memberi nilai 0 pada laut. Kecamatan dataran pesisir yang sangat rendah mungkin terpengaruh; besar pengaruhnya belum diukur.
- Aturan uji, kode, dan sidiknya belum dicatat di riwayat git sebelum hasil dibuka, sehingga urutan waktunya hanya dapat dibuktikan dari sidik berkas, bukan dari catatan eksternal.
- FABDEM berlisensi nonkomersial (CC BY-NC-SA). Nilai per kecamatan yang diturunkan darinya hanya dipakai di lingkungan uji dan tidak ditampilkan di layar publik.
