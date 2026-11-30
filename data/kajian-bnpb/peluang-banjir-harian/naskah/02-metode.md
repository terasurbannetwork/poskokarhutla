# BAB 2 Cara Kerja Sistem

## 2.1 Alur

![Gambar 2.1. Alur sistem peluang banjir harian](gbr/ph-alur.png)

Setiap hari sistem mengambil curah hujan di tiap kecamatan, menggabungkannya dengan kondisi kecamatan itu, lalu menghitung peluang banjir. Dari peluang itu ditentukan statusnya, lalu hasilnya tampil di dashboard.

## 2.2 Parameter

Tabel 2.1. Parameter yang dipakai sistem

| Kelompok | Parameter | Berubah atau tetap |
| --- | --- | --- |
| Curah hujan | hujan hari ini, hujan 3 hari, hujan 7 hari, hujan 30 hari, hujan dibanding biasanya di daerah itu, musim | setiap hari |
| Medan | elevasi, lereng, ketinggian di atas sungai terdekat (HAND), indeks kebasahan tanah (TWI), kelengkungan, kerapatan alur sungai | tetap |
| Sungai dan pantai | jarak ke sungai, besar sungai terdekat, jarak ke pantai, kecamatan pesisir | tetap |
| Lahan | lahan terbangun, tutupan kedap air, sawah dan ladang, hutan, semak, lahan basah, badan air | tetap |
| Tanah | kadar lempung, kadar pasir | tetap |
| Iklim setempat | hujan tahunan, hujan ekstrem yang biasa terjadi | tetap |

Kondisi tetap dihitung untuk 7.270 kecamatan dari data peta yang terbuka untuk umum. Seberapa besar pengaruh tiap parameter tidak ditebak, tetapi dipelajari dari catatan lama: hujan sekian, di kecamatan seperti apa, lalu banjir atau tidak.

## 2.3 Data

Tabel 2.2. Sumber data

| Data | Sumber | Resolusi | Periode |
| --- | --- | --- | --- |
| Curah hujan harian | CHIRPS, Climate Hazards Center | sekitar 28 km | 1991 sampai 2025 |
| Kejadian banjir | Groundsource, Google (dari berita) | per kecamatan, harian | 2016 sampai 2025 |
| Elevasi dan turunannya | Copernicus DEM GLO-90 | sekitar 90 m | citra 2011 sampai 2015 |
| Tutupan lahan | ESA WorldCover | 10 m | 2020 |
| Tanah | SoilGrids, ISRIC | 1 km | 2020 |
| Sungai | HydroRIVERS | ruas sungai | tetap |
| Batas kecamatan | sistem Centurisk97 | 7.270 kecamatan | terkini |

## 2.4 Cara menguji

Sistem belajar dari catatan banjir 2016 sampai 2021. Sesudah itu diuji pada 2022 sampai 2025, di provinsi yang tidak ikut dipakai belajar. Jadi sistem diuji pada daerah dan tahun yang belum pernah dilihatnya. Aturan pengujian ditulis dan dikunci sebelum hasilnya dilihat.

Hasil sistem dibandingkan dengan dua cara sederhana:

- **hujan saja**: status ditentukan dari jumlah hujan tiga hari;
- **kebiasaan banjir bulanan**: status ditentukan dari seberapa sering kecamatan itu banjir pada bulan yang sama di tahun-tahun sebelumnya.

Supaya adil, ketiga cara memberi status kepada jumlah kecamatan yang sama setiap hari: sekitar 2.180 kecamatan Waspada, 180 kecamatan Siaga, dan 11 kecamatan Awas. Jumlah ini mengikuti banyaknya status yang dikeluarkan sistem sekarang. Lalu dihitung: dari 100 banjir yang terjadi, berapa yang terjadi di kecamatan yang sudah diberi status itu.
