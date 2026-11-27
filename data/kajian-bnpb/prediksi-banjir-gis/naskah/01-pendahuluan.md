# BAB 1 Pendahuluan

## 1.1 Latar belakang

Banjir adalah bencana yang paling sering tercatat di Indonesia. Dalam Data dan Informasi Bencana Indonesia (DIBI), kejadian banjir dan banjir bandang tahun 2008 sampai 2025 berjumlah 18.475 kejadian di 515 kabupaten dan kota. Laju pelaporannya terus naik, dari 823 hari banjir pada 2016 menjadi 2.938 hari banjir pada 2025, sebagian karena pelaporan yang makin lengkap.

Peta bahaya banjir resmi saat ini disusun mengikuti Peraturan Kepala BNPB Nomor 2 Tahun 2012 tentang Pedoman Umum Pengkajian Risiko Bencana. Indeks bahaya dihitung dengan analisis multikriteria dari faktor fisik, lalu dibagi tiga kelas: rendah, sedang, dan tinggi. Hasilnya tampil di InaRISK. Badan Informasi Geospasial memiliki standar tersendiri, SNI 8197:2015 tentang metode pemetaan rawan banjir skala 1:50.000. Banyak penelitian kampus di Indonesia, termasuk di ITB, memakai pendekatan sejenis dengan bobot dari metode Analytic Hierarchy Process (AHP).

Dalam sepuluh tahun terakhir, pustaka internasional bergeser ke metode berbasis data: model belajar sendiri hubungan antara faktor fisik dan lokasi kejadian banjir di masa lalu. Makalah dengan metode ini sering melaporkan AUC di atas 0,9. Bila angka itu benar, peta kerawanan BNPB dapat diperbaiki secara berarti. Bila angka itu terlalu optimistis, BNPB berisiko memakai peta yang tampak akurat di atas kertas tetapi gagal di lapangan.

## 1.2 Tujuan

Kajian ini bertujuan memberi dasar pemilihan metode dan parameter prediksi banjir berbasis GIS yang akurasinya tinggi dan dapat dipertanggungjawabkan, untuk dipakai BNPB dan BPBD.

## 1.3 Pertanyaan penelitian

1. Metode apa yang memberi akurasi tertinggi untuk memetakan di mana banjir mungkin terjadi: pembobotan pakar (MCDA dan AHP), statistik sederhana, atau pembelajaran mesin?
2. Parameter apa yang paling berpengaruh, termasuk tutupan lahan dan elevasi, dan bagaimana cara memakainya?
3. Seberapa jauh angka akurasi dalam pustaka dapat dipercaya, dan bagaimana menguji akurasi dengan jujur?
4. Bila lima metode itu diuji sendiri pada 7.270 kecamatan dengan parameter dari pustaka, metode mana yang paling tepat, dan apakah ada yang lebih tepat dari riwayat kejadian?
5. Bagaimana memprediksi kapan banjir terjadi, dan seberapa akurat cara yang tersedia di Indonesia?

## 1.4 Ruang lingkup

Kajian ini mencakup banjir sungai (fluvial), banjir genangan akibat hujan lokal (pluvial), dan banjir bandang. Banjir rob dibahas sekilas karena penyebabnya berbeda, yaitu pasang laut dan penurunan tanah. Kajian ini menilai metode dan parameter dari pustaka, lalu menguji lima metode peta kerawanan pada tingkat kecamatan. Peta sel halus per DAS belum dihitung. Kerentanan dan kapasitas, yang bersama bahaya membentuk risiko menurut Perka BNPB Nomor 2 Tahun 2012, berada di luar lingkup.

## 1.5 Dua jenis prediksi

Istilah "prediksi banjir" dipakai untuk dua hal yang berbeda, dan kajian ini memisahkannya sejak awal.

Tabel 1.1. Dua jenis prediksi banjir

| Hal | Peta kerawanan (susceptibility) | Prakiraan (forecast) |
| --- | --- | --- |
| Pertanyaan | Di mana banjir mungkin terjadi? | Kapan dan seberapa besar banjir akan terjadi? |
| Masukan utama | Faktor statis: elevasi, lereng, jarak sungai, tanah, tutupan lahan | Faktor dinamis: hujan prakiraan dan terukur, debit, tinggi muka air |
| Metode | MCDA dan AHP, frequency ratio, regresi logistik, random forest, XGBoost | Model hidrologi dan hidraulika, model AI debit, ambang hujan |
| Ukuran akurasi | AUC, presisi, recall | NSE, KGE, probability of detection, false alarm ratio, lead time |
| Pemakaian | Tata ruang, prioritas mitigasi, penempatan posko | Peringatan dini, evakuasi, pengerahan sumber daya |

Sumber: disusun dari pustaka dalam kajian ini.

Peta kerawanan yang paling akurat pun tidak dapat memberi tahu kapan banjir datang. Sebaliknya, prakiraan hujan tanpa peta kerawanan tidak dapat memberi tahu kecamatan mana yang akan tergenang. Sistem yang akurat untuk operasi membutuhkan keduanya.
