# BAB 3 Hasil

Bab ini menjawab empat pertanyaan penelitian berurutan. Jawaban tiap subbab ada di kalimat pertamanya.

## 3.1 Metode berbasis data memberi akurasi tertinggi untuk peta kerawanan

Bila tersedia inventaris kejadian banjir, metode pembelajaran mesin seperti random forest dan XGBoost melaporkan AUC tertinggi, umumnya 0,87 sampai 0,94, disusul metode statistik sederhana seperti frequency ratio, lalu pembobotan pakar AHP. Gambar 3.1 merangkum angka yang dilaporkan.

![Gambar 3.1. AUC peta kerawanan banjir yang dilaporkan beberapa penelitian](gbr/pbg-auc-literatur.png)

Sumber: abstrak makalah dalam Daftar Pustaka nomor 10 sampai 18.

Metode yang dipakai untuk peta kerawanan dapat dikelompokkan menjadi empat. Tabel 3.1 merangkum cara kerja, kebutuhan data, dan akurasinya.

Tabel 3.1. Kelompok metode peta kerawanan banjir

| Kelompok | Contoh metode | Cara menentukan bobot | Butuh inventaris kejadian | AUC dilaporkan |
| --- | --- | --- | --- | --- |
| Pembobotan pakar (MCDA) | AHP, fuzzy AHP, weighted overlay, skoring Perka BNPB 2/2012 | Pendapat pakar | Tidak, kecuali untuk uji | 0,74 sampai 0,85 |
| Statistik bivariat | Frequency ratio, weight of evidence, Shannon entropy | Perbandingan sebaran kejadian per kelas faktor | Ya | Sekitar 0,86; sebagian di atas 0,9 |
| Statistik multivariat | Regresi logistik | Dipelajari dari data, hubungan lurus | Ya | 0,73 (uji Centurisk97) sampai sekitar 0,9 |
| Pembelajaran mesin | Random forest, XGBoost, SVM, jaringan saraf, MaxEnt | Dipelajari dari data, hubungan tidak lurus dan interaksi antarfaktor | Ya, minimal ratusan titik | 0,87 sampai 0,95 |

Sumber: Daftar Pustaka nomor 10 sampai 18 dan 22; rentang AUC adalah rentang angka yang dilaporkan, bukan hasil uji setara.

Beberapa penelitian membandingkan metode pada wilayah yang sama, sehingga perbandingannya lebih adil. Di Naraipur, India, random forest mencapai AUC 0,936, frequency ratio 0,855, dan AHP 0,822. Di sebuah DAS miskin data di timur laut India, AHP 0,849 dan random forest 0,948. Di Jakarta, XGBoost mencapai AUC 0,91, gradient boosting 0,89, dan random forest 0,87. Di pesisir Jawa Timur, keempat metode yang dibandingkan (frequency ratio, weight of evidence, random forest, dan jaringan saraf) mencapai AUC sangat baik, dengan weight of evidence terendah.

Penelitian di Indonesia, termasuk di ITB, menunjukkan pola yang sama.

Tabel 3.2. Penelitian peta kerawanan banjir di Indonesia

| Penelitian | Wilayah | Metode | Parameter utama | Hasil |
| --- | --- | --- | --- | --- |
| Nugroho, tesis ITB | Nasional, data Badan Informasi Geospasial | Random forest, SVM, jaringan saraf, dibandingkan SNI 8197:2015 | Curah hujan, kelerengan, tutupan lahan | Random forest terbaik di antara tiga algoritma |
| Prataura, tugas akhir ITB 2026 | DAS Grenjeng, Cirebon | Random forest regressor | Faktor fisik dan risiko | Divalidasi terhadap catatan kejadian BPBD |
| Putra, tesis ITB 2026 | Kota Bandung | Regresi logistik biner | Faktor fisik kota | Peta rawan banjir per wilayah |
| Penelitian Sumedang | Kabupaten Sumedang | Random forest dan frequency ratio | Faktor topografi dan hidrologi | Random forest AUC 0,895 |
| Penelitian Kalimantan dan Sumatra | Sekitar Ibu Kota Nusantara | Random forest, naive Bayes, k-nearest neighbors | Faktor multibahaya | Random forest AUC 0,912 |
| Penelitian Jakarta | DKI Jakarta | XGBoost, random forest, gradient boosting dengan SHAP | Intensitas hujan, elevasi, jarak sungai, persen lahan terbangun | XGBoost AUC 0,91 |
| Penelitian Deli Serdang | Kabupaten Deli Serdang | AHP dengan citra satelit | Faktor fisik | AUC 0,741 |
| Penelitian Nias | Kepulauan Nias | AHP dalam MCDA | Elevasi dan curah hujan paling berbobot | Peta kerawanan per kelas |

Sumber: Daftar Pustaka nomor 3 sampai 5, 10, 11, 13, 14, dan 22.

Dua catatan penting. Pertama, AHP hanya memeriksa apakah pendapat pakar konsisten (rasio konsistensi di bawah 0,1), bukan apakah petanya tepat. Peta AHP yang konsisten bisa saja salah. Kedua, keunggulan metode berbasis data hanya berlaku bila inventaris kejadiannya cukup dan benar. Di wilayah tanpa catatan kejadian, AHP tetap menjadi pilihan, dan beberapa penelitian menggabungkan keduanya: AHP untuk menyusun peta awal, lalu bobotnya disetel dengan data yang tersedia.

## 3.2 Parameter terkuat adalah bentuk lahan, jarak ke sungai, dan hujan ekstrem

Parameter yang paling konsisten berpengaruh adalah elevasi atau ketinggian di atas alur sungai terdekat, kemiringan lereng, jarak ke sungai, indeks kebasahan topografi, dan curah hujan ekstrem. Tutupan lahan dan jenis tanah berpengaruh sedang, dengan catatan.

Tinjauan internasional terhadap penelitian peta kerawanan banjir mencatat parameter yang paling sering dipakai: kemiringan lereng (paling sering), elevasi (90% penelitian), curah hujan (81%), tutupan lahan (80%), jarak ke sungai (76%), dan indeks kebasahan topografi (71%). Sering dipakai belum tentu paling berpengaruh. Tabel 3.3 merangkum pengaruh tiap parameter dan cara memakainya.

Tabel 3.3. Parameter peta kerawanan banjir dan cara memakainya

| Parameter | Pengaruh | Alasan fisik | Sumber data di Indonesia | Catatan pemakaian |
| --- | --- | --- | --- | --- |
| Elevasi | Tinggi | Air mengalir ke tempat rendah | DEMNAS (BIG, 8 m), Copernicus GLO-30, FABDEM | Lebih bermakna bila relatif terhadap sungai (lihat HAND) |
| Ketinggian di atas alur sungai terdekat (HAND) | Tinggi di dataran sungai | Mengukur seberapa tinggi lokasi dari sungai yang akan meluap | Diturunkan dari DEM | Kalah dari elevasi mutlak di dataran pesisir datar (uji Centurisk97, Subbab 3.3) |
| Jarak ke sungai | Tinggi | Banjir sungai dimulai dari tepi sungai | Peta Rupabumi BIG, OpenStreetMap, jaringan sungai turunan DEM | Pakai jarak sepanjang permukaan, bukan garis lurus, bila memungkinkan |
| Kemiringan lereng | Tinggi | Lereng landai menahan air, lereng curam mempercepat aliran | Diturunkan dari DEM | Pengaruhnya tumpang tindih dengan elevasi dan HAND |
| Indeks kebasahan topografi (TWI) | Sedang sampai tinggi | Mengukur kecenderungan air berkumpul | Diturunkan dari DEM | Peka terhadap mutu DEM |
| Curah hujan ekstrem | Tinggi | Banjir dipicu hujan lebat jangka pendek | BMKG, GSMaP, IMERG, CHIRPS | Pakai hujan maksimum harian atau periode ulang, bukan rata-rata tahunan |
| Tutupan dan penggunaan lahan | Sedang | Lahan terbangun dan lahan terbuka memperbesar limpasan | KLHK, ESA WorldCover, Dynamic World | Harus dari tahun yang sama dengan kejadian |
| Jenis tanah | Sedang | Tanah liat menyerap lebih lambat | Peta tanah Kementerian Pertanian, SoilGrids | Data nasional kasar; pada data global yang dipakai sistem, sebagian besar wilayah jatuh di satu kelompok hidrologi sehingga kurang membedakan |
| Kerapatan aliran | Sedang | Jaringan sungai rapat mempercepat puncak banjir | Diturunkan dari DEM | Bermakna di tingkat DAS |
| Kelengkungan permukaan | Rendah | Cekungan menampung air | Diturunkan dari DEM | Pengaruh kecil di sebagian besar penelitian |
| Riwayat kejadian | Sangat tinggi | Tempat yang pernah banjir cenderung banjir lagi | DIBI, laporan BPBD, poligon genangan radar | Dipakai sebagai pembanding wajib, bukan hanya faktor |

Sumber: Daftar Pustaka nomor 9, 19 sampai 23, 27, 35, dan uji sistem Centurisk97.

### Elevasi dan ketinggian di atas sungai

Elevasi adalah parameter yang paling sering menjadi faktor terpenting. Di DAS Triyuga, Nepal, random forest menempatkan elevasi, lereng, dan indeks kebasahan topografi sebagai tiga faktor teratas. Di sebuah DAS kecil yang dimodelkan dengan regresi logistik, urutannya elevasi, jarak ke sungai, curah hujan, kelengkungan, dan indeks vegetasi. Di Jakarta, analisis SHAP menempatkan intensitas hujan, elevasi, jarak ke sungai, dan persen lahan terbangun sebagai faktor paling berpengaruh.

Mutu DEM menentukan mutu parameter ini. Penelitian pemodelan genangan HEC-RAS di Ibu Kota Nusantara menemukan DEMNAS memberi hasil terbaik di antara DEM terbuka karena resolusinya lebih halus. Galat tegak DEM global di wilayah itu cukup besar: FABDEM 4,28 m, MERIT 3,87 m, SRTM 4,83 m, dan ASTER 5,35 m. Di kawasan kota, DEM permukaan seperti SRTM dan Copernicus memuat tinggi gedung, sehingga sebagian kawasan padat tampak lebih tinggi dari sebenarnya. FABDEM membuang gedung dan pohon, tetapi lisensinya nonkomersial.

### Tutupan lahan: menaikkan akurasi, tetapi bisa menyesatkan

Tutupan lahan berpengaruh nyata pada limpasan. Penelitian di Sub-DAS Cirasea, Citarum Hulu, yang terbit di jurnal Perencanaan Wilayah dan Kota ITB, menemukan perubahan hutan dan semak menjadi pertanian di daerah resapan menaikkan limpasan dari 48,49 mm (1999) menjadi 51,8 mm (2018) untuk hujan rencana 120 mm per 24 jam. Penelitian lain di Citarum Hulu mencatat lahan terbangun naik dari 4% menjadi 24% antara 2000 dan 2023, sejalan dengan makin seringnya banjir di sekitar pos Dayeuhkolot.

Namun memasukkan tutupan lahan ke peta kerawanan punya jebakan. Sebuah penelitian 2025 menemukan tutupan lahan menaikkan AUC peta kerawanan banjir menjadi 0,85 sampai 0,89, tetapi sekaligus memasukkan bias ruang dan waktu: peta tutupan lahan satu tahun dipasangkan dengan kejadian dari banyak tahun, dan kelasnya terlalu kasar. Penulisnya menyarankan tutupan lahan tidak dipakai kecuali tahunnya diselaraskan dengan inventaris kejadian. Ada juga jebakan lain: lahan terbangun berkorelasi dengan jumlah penduduk, sehingga model dapat belajar "di mana orang melapor", bukan "di mana air menggenang".

### Curah hujan: ekstrem, bukan rata-rata

Banyak peta AHP memberi bobot terbesar pada curah hujan rata-rata tahunan. Contohnya bobot 25% pada sebuah pemetaan kerentanan dengan delapan faktor. Pemicu banjir adalah hujan lebat jangka pendek, bukan jumlah hujan setahun, sehingga parameter yang tepat adalah hujan maksimum harian, hujan periode ulang, atau persentil atas hujan harian. Sumber hujan juga penting: di Padang, hujan periode ulang 10 tahun dari ERA5 (192,3 mm) 25% lebih rendah dari stasiun BRIN (255,5 mm), dan selisihnya makin besar untuk hujan yang makin langka.

## 3.3 Angka akurasi di pustaka umumnya terlalu optimistis

Sebagian besar angka AUC di atas 0,9 diperoleh dengan cara uji yang melebihkan akurasi. Uji yang lebih ketat, termasuk uji sistem Centurisk97, memberi angka yang jauh lebih rendah.

Ada empat penyebab utama.

1. Uji dengan titik acak. Titik banjir yang berdekatan mirip satu sama lain. Bila data uji diambil acak dari wilayah yang sama dengan data latih, model cukup menghafal sekitarnya. Beberapa penelitian mengukur kelebihannya: AUC uji acak 0,04 sampai 0,06 lebih tinggi dari uji per blok wilayah pada satu penelitian, dan 0,06 sampai 0,09 pada penelitian banjir bandang Feni, Bangladesh. Pada penelitian banjir kota, uji acak memberi AUC-PR 0,951, sedangkan uji per blok 2 km hanya 0,868.
2. Tanpa pembanding sederhana. Hampir tidak ada makalah yang menunjukkan modelnya lebih baik dari tebakan "tempat yang pernah banjir akan banjir lagi" atau "tempat padat penduduk lebih sering tercatat banjir".
3. Titik bukan banjir yang belum tentu kering. Titik negatif sering diambil acak dari wilayah tanpa catatan banjir, padahal banyak banjir kecil tidak tercatat. Titik negatif yang diambil jauh dari sungai juga membuat model terlalu mudah membedakan.
4. Akurasi tanpa laju dasar. "Akurasi 87%" tidak bermakna bila 85% wilayah memang tidak pernah banjir.

Sistem Centurisk97 menguji beberapa pendekatan dengan aturan yang ditulis sebelum data uji dibuka. Gambar 3.2 dan Tabel 3.4 menunjukkan hasil uji pada 7.270 kecamatan.

![Gambar 3.2. AUC peta kerawanan pada data uji 2022 sampai 2025, uji sistem Centurisk97](gbr/pbg-auc-uji-sistem.png)

Sumber: catatan riset banjir sistem Centurisk97, 1 November 2026 (Daftar Pustaka nomor 36).

Tabel 3.4. Hasil uji peta kerawanan banjir tingkat kecamatan

| Skor | AUC | Selang 95% |
| --- | ---: | --- |
| Riwayat kejadian kecamatan 2016 sampai 2021 | 0,909 | 0,893 sampai 0,926 |
| Model regresi logistik, sembilan faktor fisik | 0,728 | 0,680 sampai 0,784 |
| Peta bahaya InaRISK, persen zona sedang dan tinggi | 0,688 | 0,636 sampai 0,739 |
| Kepadatan penduduk | 0,678 | 0,618 sampai 0,741 |

Sumber: catatan riset banjir sistem Centurisk97. Label uji adalah kuartil atas jumlah kejadian Groundsource 2022 sampai 2025 per kecamatan; selang dari bootstrap 1.000 ulangan per provinsi.

Tiga uji lain memberi pesan yang sama.

- Peta InaRISK lawan kejadian DIBI 2008 sampai 2025 di 515 kabupaten: luas zona banjir berkorelasi dengan jumlah kejadian (rho 0,245), tetapi kepadatan penduduk lebih kuat (rho 0,590). Sesudah penduduk diperhitungkan, keterkaitan zona InaRISK tinggal 0,042, tidak berbeda nyata dari nol. Ini tidak berarti InaRISK salah; DIBI mencatat kejadian yang dilaporkan, dan banjir di wilayah sepi lebih jarang tercatat.
- HAND lawan genangan UNOSAT banjir Sumatra 28 November 2025 di 23 situs: HAND kalah dari tebakan "sel terendah" di semua tingkat muka air dari 0,5 sampai 10 m (CSI 0,245 lawan 0,268 pada setelan yang dikunci). Di dataran pesisir datar timur Sumatra, elevasi mutlak menebak genangan sama baiknya atau lebih baik.
- Simulasi genangan Jakarta lawan poligon genangan resmi DSDA dan BPBD DKI Maret 2025: simulasi mengenai 71% genangan resmi tetapi membasahi enam kali luasnya (CSI 0,110), kalah dari tebakan "sel terdekat ke tebing Ciliwung" (CSI 0,132).

Kesimpulannya, faktor fisik memang membawa informasi (semua skor jauh di atas 0,5), tetapi riwayat kejadian adalah pembanding yang sangat sulit dikalahkan. Model yang tidak diuji melawan riwayat kejadian dan kepadatan penduduk belum dapat disebut akurat.

## 3.4 Prakiraan waktu membutuhkan model hidrologi dan ambang hujan per wilayah

Untuk menjawab kapan banjir terjadi, pilihan yang tersedia adalah model hidrologi dan hidraulika per DAS, model AI debit global, dan ambang hujan per wilayah. Akurasinya berbeda menurut skala dan ketersediaan data.

Tabel 3.5. Pilihan prakiraan banjir dan akurasinya

| Pendekatan | Contoh di Indonesia | Akurasi yang dilaporkan | Kekuatan | Kelemahan |
| --- | --- | --- | --- | --- |
| Hidrologi dan hidraulika per DAS | HEC-HMS dan HEC-RAS 2D, banjir Jakarta Maret 2025 (ITB Teknik Sipil) | NSE 0,52 sampai 0,64; PBIAS 12% sampai 30% | Memberi kedalaman dan luas genangan | Butuh data debit, DEM halus, dan kalibrasi per DAS; drainase kota tidak termodelkan |
| Ambang hujan kritis per DAS | Citarum Hulu, ambang hujan dan tinggi muka air | Lead time beberapa jam | Sederhana, cepat dipakai BPBD | Berlaku hanya untuk DAS itu |
| Model debit global berbasis fisika | GloFAS (Copernicus) | Rendah di DAS kecil; satu pos Citarum memberi KGE -0,03 pada uji musiman | Gratis, seluruh Indonesia | Kasar untuk sungai kecil dan banjir bandang |
| Model debit global berbasis AI | Google Flood Hub (Nearing dkk. 2024, Nature) | Andal sampai 5 hari, kini 7 hari, pada sungai tanpa alat ukur | Lebih baik dari GloFAS di negara miskin data | Hanya sungai besar; validasi terbatas di Indonesia |
| Model hidrodinamika regional | CaMa-Flood, Pulau Kalimantan (tesis ITB) | Bahaya per sel sungai | Cakupan pulau | Resolusi kasar |
| Indeks geomorfik cepat | Geomorphic flood index, Ciliwung | Luas genangan 150% lebih besar dari HEC-RAS | Cepat, tanpa data debit | Melebihkan genangan |

Sumber: Daftar Pustaka nomor 6, 7, dan 29 sampai 34.

Hasil uji balik aturan peringatan sistem Centurisk97 menunjukkan tantangan yang sama dengan peta kerawanan. Peringatan berbasis hujan per kabupaten per hari menyala di 27% sampai 32% kabupaten-hari, sedangkan kejadian yang tercatat hanya 1,2% sampai 1,7%, sehingga false alarm ratio 0,96 sampai 0,98. Sebagian alarm palsu itu sebenarnya banjir yang tidak dilaporkan. Penyesuaian ambang per wilayah menaikkan probability of detection tingkat Siaga dari 6% menjadi 13%, tetapi peningkatannya kecil. Model yang lebih rumit (gradient boosting) tidak lebih baik dari regresi logistik.

Artinya, akurasi prakiraan lebih dibatasi oleh mutu data kejadian dan data hujan daripada oleh kecanggihan metode.

## 3.5 Uji lima metode: model faktor fisik mengalahkan kepadatan penduduk, tetapi belum mengalahkan riwayat kejadian

Lima metode diuji dengan rancangan di subbab 2.5 dan data di Tabel 2.1. Aturan ujinya dikunci sebelum hasil dibuka. Semua skor dinilai pada kecamatan di provinsi yang tidak dipakai melatih, dengan kejadian 2022 sampai 2025. Hasilnya tampak pada Gambar 3.3, Tabel 3.6, dan Tabel 3.7.

![Gambar 3.3. AUC lima metode dan pembanding pada data uji 2022 sampai 2025](gbr/pbg-auc-model.png)

Sumber: uji sistem Centurisk97, 26 November 2026; 7.270 kecamatan, 1.887 di antaranya berlabel sering banjir pada periode uji.

Tabel 3.6. AUC tiap metode pada data uji

| Metode | Faktor fisik saja | Faktor fisik, penduduk, dan riwayat |
| --- | --- | --- |
| XGBoost | 0,778 (0,700 sampai 0,849) | 0,887 (0,860 sampai 0,922) |
| Random forest | 0,769 (0,701 sampai 0,835) | 0,876 (0,838 sampai 0,915) |
| Regresi logistik | 0,707 (0,618 sampai 0,795) | 0,873 (0,833 sampai 0,916) |
| Frequency ratio | 0,703 (0,628 sampai 0,782) | 0,749 (0,679 sampai 0,823) |
| AHP, bobot pustaka | 0,670 (0,590 sampai 0,755) | tidak diuji |
| Pembanding: riwayat kejadian 2019 sampai 2021 | 0,891 (0,867 sampai 0,920) | |
| Pembanding: riwayat kejadian 2016 sampai 2021 | 0,909 (0,886 sampai 0,932) | |
| Pembanding: kepadatan penduduk | 0,689 (0,593 sampai 0,797) | |
| Pembanding: peta bahaya InaRISK | 0,688 (0,614 sampai 0,764) | |

Sumber: uji sistem Centurisk97. Angka dalam kurung adalah selang 99,55% dari bootstrap 1.000 ulangan per provinsi, dikoreksi Bonferroni untuk 11 perbandingan.

Tabel 3.7. Vonis uji yang dikunci sebelum hasil dibuka

| Pertanyaan | Selisih AUC (selang 99,55%) | Vonis |
| --- | --- | --- |
| XGBoost faktor fisik lebih tepat dari kepadatan penduduk? | +0,089 (+0,020 sampai +0,159) | Lolos |
| Random forest faktor fisik lebih tepat dari kepadatan penduduk? | +0,079 (+0,003 sampai +0,145) | Lolos, tipis |
| Regresi logistik, frequency ratio, AHP lebih tepat dari kepadatan penduduk? | +0,018, +0,014, -0,019; batas bawah semua di bawah nol | Tidak lolos |
| Model gabungan terbaik (XGBoost) lebih tepat dari riwayat kejadian 2019 sampai 2021? | -0,003 (-0,013 sampai +0,009) | Tidak lolos |
| Random forest, regresi logistik, frequency ratio gabungan lebih tepat dari riwayat? | -0,015, -0,018, -0,142 | Tidak lolos |
| Medan FABDEM lebih tepat dari GLO-90, model faktor fisik? | +0,003 (-0,0001 sampai +0,008) | Tidak lolos |
| Medan FABDEM lebih tepat dari GLO-90, model gabungan? | +0,002 (-0,0003 sampai +0,006) | Tidak lolos |

Sumber: uji sistem Centurisk97, berkas aturan uji `scripts/banjir/PRAREG-KERAWANAN.md`.

Lima temuan muncul dari uji ini.

1. Metode berbasis pohon keputusan (XGBoost dan random forest) adalah satu-satunya yang lolos melawan kepadatan penduduk. AHP dengan bobot pustaka memberi AUC terendah, 0,670, dan tidak lebih tepat dari kepadatan penduduk. Selang XGBoost, random forest, dan regresi logistik saling tumpang tindih, sehingga urutan di antara ketiganya tidak dapat dipastikan.
2. Tidak ada model yang lebih tepat dari riwayat kejadian. Model gabungan terbaik (0,887) setara dengan riwayat tiga tahun terakhir (0,891), dan riwayat enam tahun (0,909) lebih tinggi lagi. Untuk menunjuk kecamatan yang paling sering banjir, riwayat kejadian tetap acuan terbaik.
3. FABDEM 30 m tidak terbukti lebih tepat dari GLO-90 90 m pada skala kecamatan. Ini tidak berarti keduanya sama. Pada skala kecamatan, peringkat elevasi dari kedua DEM hampir identik (korelasi Spearman 0,94 sampai 1,00), sehingga kelebihan FABDEM baru mungkin terlihat pada peta sel 30 m, bukan ringkasan per kecamatan.
4. Ketepatan berbeda menurut pulau. AUC XGBoost faktor fisik adalah 0,675 di Sumatra, 0,685 di Kalimantan, 0,745 di Jawa dan Bali, 0,778 di Sulawesi, dan 0,842 di Nusa Tenggara, Maluku, dan Papua. Bila satu pulau utuh tidak dipakai melatih, AUC turun dari 0,778 menjadi 0,731.
5. Hasil tidak berubah bila label hanya memakai poligon kejadian kecil yang jatuh di satu kecamatan: AUC XGBoost faktor fisik 0,783, riwayat tiga tahun 0,861.

Faktor yang paling memengaruhi model XGBoost faktor fisik tampak pada Gambar 3.4.

![Gambar 3.4. Dua belas faktor paling berpengaruh dalam model XGBoost faktor fisik](gbr/pbg-faktor.png)

Sumber: uji sistem Centurisk97; nilai SHAP rata-rata pada skor uji.

Lima faktor teratas adalah porsi lahan terbangun, porsi tutupan kedap air, porsi lahan pertanian, luas kecamatan, dan elevasi rendah. Faktor medan lain (ketinggian di atas alur, lereng, kerapatan alur) dan hujan berada di bawahnya. Uji permutasi memberi urutan yang sama untuk dua faktor teratas: menghapus informasi lahan terbangun menurunkan AUC 0,105, sedangkan menghapus elevasi rendah hanya 0,009. Urutan ini menjelaskan isi model, bukan sebab fisik banjir. Labelnya berasal dari berita, sehingga lahan terbangun dapat menandai tempat banjir lebih sering diberitakan, bukan hanya tempat banjir lebih sering terjadi (dibahas di subbab 4.6).
