# BAB 2 Metode

## 2.1 Telaah pustaka

Pustaka dicari pada November 2026 lewat mesin pencari umum, Digital Library ITB, portal jurnal Indonesia, dan penerbit internasional (MDPI, Springer Nature, IWA Publishing, IOP, Copernicus, PubMed Central). Kata kunci yang dipakai antara lain kerawanan banjir, flood susceptibility, random forest, AHP, MCDA, HAND, spatial cross-validation, dan nama daerah aliran sungai di Indonesia.

Pustaka dipilih bila memenuhi salah satu syarat berikut:

- penelitian di Indonesia yang melaporkan ukuran akurasi terhadap kejadian banjir;
- penelitian ITB tentang pemodelan banjir, baik peta kerawanan maupun hidrologi dan hidraulika;
- tinjauan atau perbandingan metode dan parameter di tingkat internasional;
- penelitian tentang cara menguji akurasi peta kerawanan.

Angka akurasi dicatat sebagaimana dilaporkan penulisnya. Sebagian besar angka diambil dari abstrak; angka yang belum diperiksa ke naskah lengkap disebut demikian di Daftar Pustaka.

## 2.2 Pembacaan hasil uji sistem Centurisk97

Sistem Centurisk97 sudah menjalankan beberapa uji balik terhadap peta bahaya dan model banjir pada Oktober dan November 2026. Kajian ini membaca catatan riset dan keluaran uji itu, tanpa menghitung ulang. Uji yang dipakai:

- uji peta bahaya InaRISK terhadap kejadian DIBI 2008 sampai 2025 di 515 kabupaten;
- uji model bahaya kecamatan dengan sembilan faktor fisik pada 7.270 kecamatan, label kejadian Groundsource, latih 2016 sampai 2021 dan uji 2022 sampai 2025;
- uji ketinggian di atas alur sungai terdekat (HAND) terhadap genangan UNOSAT banjir Sumatra 28 November 2025;
- uji simulasi genangan Jakarta terhadap poligon genangan resmi DSDA dan BPBD DKI 3 sampai 4 Maret 2025;
- uji balik aturan status peringatan banjir per kabupaten per hari, 2016 sampai 2025.

Semua uji itu memakai aturan yang ditulis sebelum data uji dibuka (pra-registrasi), sehingga hasilnya tidak disetel ke data uji.

## 2.3 Ukuran akurasi

Kajian ini memakai ukuran yang lazim di pustaka. Definisi lengkap ada di Glosarium.

- AUC, luas di bawah kurva ROC, untuk peta kerawanan. Nilai 0,5 berarti setara tebakan acak, 1 berarti sempurna. Pustaka umumnya menyebut 0,7 sampai 0,8 cukup, 0,8 sampai 0,9 baik, dan di atas 0,9 sangat baik.
- CSI, irisan dibagi gabungan antara genangan model dan genangan teramati, untuk peta genangan.
- NSE dan KGE untuk kecocokan debit model dengan debit terukur. Nilai 1 berarti sempurna; di atas 0,5 umumnya dianggap memadai.
- Probability of detection, false alarm ratio, dan equitable threat score untuk peringatan.

## 2.4 Kriteria penilaian akurasi yang dapat dipercaya

Untuk tiap kelompok metode, kajian ini menilai bukan hanya besar angka akurasinya, tetapi juga cara angka itu diperoleh. Empat pertanyaan dipakai:

1. Apakah data uji terpisah dari data latih, dan terpisah menurut wilayah atau waktu, bukan hanya titik acak?
2. Apakah model dibandingkan dengan pembanding sederhana, misalnya riwayat kejadian atau kepadatan penduduk?
3. Apakah titik "bukan banjir" benar-benar tidak pernah banjir, atau hanya tidak tercatat?
4. Apakah faktor dari tahun yang sama dengan kejadian, terutama tutupan lahan?

## 2.5 Pengembangan dan perbandingan model

Kajian ini menguji sendiri lima metode peta kerawanan pada data Indonesia. Bahannya parameter yang paling sering dipakai pustaka. Bila data suatu parameter belum dimiliki sistem, data itu diunduh dari sumber terbuka lalu diolah per kecamatan. Alurnya tampak pada Gambar 2.1.

![Gambar 2.1. Alur penelitian pengembangan model kerawanan banjir](gbr/pbg-alur.png)

Satuan analisis adalah 7.270 kecamatan. Sebuah kecamatan diberi label sering banjir bila jumlah kejadiannya dalam satu periode termasuk seperempat teratas nasional. Model dilatih dengan kejadian 2016 sampai 2021. Model lalu dinilai dengan kejadian 2022 sampai 2025 di provinsi yang tidak dipakai melatihnya. Aturan uji ditulis dan dikunci sebelum hasil terlihat. Isinya label, fitur, setelan tiap metode, pembagian provinsi, dan ambang lolos. Berkas aturan itu disidik dengan sha256 sebelum hasil dibuka.

Tabel 2.1 memuat seluruh data yang dipakai dalam uji ini.

Tabel 2.1. Data yang dipakai dalam pengembangan model

| Data | Sumber | Jenis | Resolusi asli | Tahun atau periode | Lisensi | Dipakai untuk |
| --- | --- | --- | --- | --- | --- | --- |
| Batas kecamatan | Peta batas wilayah sistem Centurisk97 | Vektor poligon | Kecamatan (7.270) | Batas terkini | Internal | Satuan analisis |
| Kejadian banjir | Groundsource, Google (Zenodo) | Vektor poligon dari berita | Poligon kejadian | 2016–2025 | CC BY 4.0 | Label: latih 2016–2021, uji 2022–2025 |
| DEM tanah asli | FABDEM V1-2, Universitas Bristol (Hawker dkk., 2022) | Raster DEM tanpa gedung dan pohon | 1 detik busur (sekitar 30 m) | Citra 2011–2015 | CC BY-NC-SA 4.0, hanya lab | Medan utama: elevasi, lereng, TWI, HAND, lengkung, alur |
| DEM permukaan | Copernicus GLO-90, ESA dan Airbus | Raster DSM | 3 detik busur (sekitar 90 m) | Citra 2011–2015 | Terbuka (lisensi Copernicus) | Pembanding sumber medan |
| Curah hujan harian | CHIRPS v2.0, UCSB Climate Hazards Center | Raster grid harian | 0,25 derajat (sekitar 28 km) | 1991–2021 | Domain publik | Hujan maksimum 1 dan 3 hari, persentil 99, hujan periode ulang 10 tahun, hari lebat, hujan tahunan |
| Tutupan lahan | ESA WorldCover v100 | Raster kelas | 10 m, diolah sekitar 40 m | 2020 | CC BY 4.0 | Porsi bangunan, tani, pohon, semak, lahan basah, air, terbuka, tutupan kedap |
| Tekstur tanah | SoilGrids 2.0, ISRIC | Raster sifat tanah | Agregat 1 km | Rilis 2020 | CC BY 4.0 | Persen lempung dan pasir kedalaman 0–30 cm |
| Jaringan sungai | HydroRIVERS v1.0, HydroSHEDS (Lehner dan Grill, 2013) | Vektor garis | Ruas dengan hulu 10 km² ke atas | Statis | Bebas pakai dengan atribusi | Jarak ke sungai, luas hulu dan debit sungai terbesar |
| Garis pantai | Natural Earth 10 m v5 dan batas kecamatan | Vektor | 1:10.000.000 | Statis | Domain publik | Jarak ke pantai, kecamatan pesisir |
| Penduduk | WorldPop Global2 R2025A | Raster jumlah jiwa | 100 m | 2026 | CC BY 4.0 | Kepadatan dan jumlah penduduk (model gabungan dan pembanding) |
| Bahaya banjir resmi | InaRISK BNPB | Raster kelas bahaya | 100 m | Versi terbit | Terbuka | Persen zona sedang dan tinggi (model gabungan dan pembanding) |
| Riwayat bencana kabupaten | DIBI BNPB | Tabel kejadian | Kabupaten, harian | 2008–2021 | Terbuka | Kejadian banjir per 100 ribu penduduk (model gabungan) |

Data dengan lisensi nonkomersial (FABDEM) hanya dipakai di lingkungan uji dan tidak ditampilkan di layar publik. Data penduduk berasal dari tahun 2026, lebih baru dari periode uji. Data itu hanya dipakai di model gabungan dan pembanding, dan keterbatasan ini dibahas di Bab 4.
