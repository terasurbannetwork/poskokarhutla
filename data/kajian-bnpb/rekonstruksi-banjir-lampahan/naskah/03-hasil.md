# BAB 3 Hasil

## 3.1 Program hitung lolos uji dasar

Air tenang di atas lahan tidak rata tetap diam, dengan kecepatan semu yang praktis nol. Galat terhadap solusi bendungan jebol sebesar 0,41% untuk dasar kering dan 0,33% untuk dasar basah. Selisih volume air pada skenario utama dapat diabaikan.

Program memiliki dua bias. Pada lereng landai 2%, lapisan air setipis 2 cm terhitung 30% terlalu dangkal. Pada aliran sungai deras, kedalaman terhitung 8% sampai 20% terlalu besar, sedangkan debitnya tepat dalam batas 4%. Lampiran B memuat rinciannya.

## 3.2 Hujan satelit

Sub-DAS Lampahan seluas 18,8 km² membentang dari ketinggian 988 sampai 2.858 meter, dengan lereng rata-rata 47%. Bagian yang mengalir ke jalan nasional seluas 17,4 km². Ketiga model elevasi menghasilkan luas yang hampir sama, 18,73 sampai 18,76 km².

IMERG mencatat rata-rata 34,6 mm hujan di sub-DAS sejak pukul 19.00 sampai 07.00 WIB. Hujan terkuat jatuh pukul 01.30 sampai 02.30, sebesar 5,9 mm tiap 30 menit.

## 3.3 Debit di jalan nasional

Pada skenario utama, debit naik cepat setelah pukul 01.45, melewati 30 m³/s pukul 02.00, dan mencapai puncak 124 m³/s pukul 02.50 WIB. Jarak antara awal hujan terkuat dan terlampauinya 30 m³/s hanya sekitar 30 menit.

![Gambar 3.1. Hujan satelit sebelum dikalikan dan debit model di jalan nasional](gbr/hujan-debit.png)
Sumber: NASA GPM IMERG Late V07 dan hitungan BNPB, skenario utama dengan pengali hujan empat.

## 3.4 Genangan dan jam tiba

Air setinggi 15 cm pertama kali mencapai jalan nasional pukul 01.45 WIB. Luas genangan serentak mencapai 85,8 hektare pukul 02.35. Bila semua lokasi yang pernah tergenang digabung, luasnya 87,3 hektare. Jalan nasional tergenang sepanjang 168 meter dengan kedalaman sampai 0,80 meter dan kecepatan sampai 2,9 m/s.

![Gambar 3.2. Kedalaman genangan maksimum dan kelas bahaya bangunan](gbr/genangan.png)
Sumber: hitungan BNPB, skenario utama. Bangunan dan jalan dari OpenStreetMap, citra dasar Sentinel-2.

![Gambar 3.3. Jam air pertama kali mencapai 15 cm](gbr/jam-tiba.png)
Sumber: hitungan BNPB, skenario utama. Citra dasar Sentinel-2.

## 3.5 Bangunan tergenang

Dari 562 bangunan di area hitung, 166 tergenang paling sedikit 15 cm. Kedalaman terbesar di bangunan mencapai 1,18 meter. Hanya 28 bangunan masuk kelompok tengah, karena air yang cukup dalam di lembah ini umumnya juga mengalir deras.

Tabel 3.1. Bangunan tergenang menurut kelas bahaya, skenario utama

| Kelompok | Kelas | Bangunan | Bagian dari yang tergenang |
| --- | --- | ---: | ---: |
| Waspada | H1 dan H2 | 77 | 46% |
| Berbahaya | H3 dan H4 | 28 | 17% |
| Sangat berbahaya | H5 dan H6 | 61 | 37% |
| Jumlah | | 166 | 100% |
Sumber: hitungan BNPB. Bangunan dari OpenStreetMap.

## 3.6 Kepekaan terhadap hujan

Debit puncak sangat peka terhadap hujan. Hujan satelit apa adanya menghasilkan 0,6 m³/s, dan 1,5 kali hujan satelit menghasilkan 15,6 m³/s. Keduanya di bawah kapasitas gorong-gorong. Debit melewati 30 m³/s antara pukul 02.00 dan 03.00 bila pengali berada pada kisaran 2,5 sampai 4. Pengali lima menghasilkan pukul 01.55, masih dalam ketelitian jam laporan. Rentang pengali 2,5 sampai 5 setara dengan hujan 87 sampai 173 mm.

![Gambar 3.4. Debit puncak dan jam terlampauinya kapasitas menurut pengali hujan](gbr/pengali.png)
Sumber: hitungan BNPB pada grid 20 meter.

## 3.7 Kepekaan terhadap parameter lain

Pada pengali empat, debit puncak berada di antara 97 dan 150 m³/s walaupun resapan, kekasaran, model elevasi, dan kedalaman alur diganti. Batas genangan lebih rapuh. Indeks kesesuaian terhadap skenario utama hanya 0,55 sampai 0,71, dan model elevasi menjadi penyebab perbedaan terbesar.

Tabel 3.2. Hasil skenario kepekaan

| Skenario | Debit puncak (m³/s) | Jam melewati 30 m³/s | Indeks kesesuaian | Bangunan tergenang | Kelas H5 dan H6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Utama, grid 10 m | 124,0 | 02.00 | 1,00 | 166 | 61 |
| Grid 20 m | 125,2 | 02.15 | 0,70 | 206 | 59 |
| Pengali hujan 2 | 33,2 | 03.30 | 0,53 | 102 | 18 |
| Pengali hujan 2,5 | 54,1 | 02.55 | 0,64 | 133 | 28 |
| Pengali hujan 3 | 76,9 | 02.35 | 0,69 | 166 | 38 |
| Pengali hujan 5 | 176,0 | 01.55 | 0,67 | 236 | 93 |
| Pengali hujan 6 | 227,3 | 01.40 | 0,62 | 258 | 122 |
| CN turun 10 | 96,5 | 02.35 | 0,71 | 189 | 44 |
| CN naik 10 | 150,3 | 01.55 | 0,69 | 221 | 75 |
| Kekasaran 0,7 kali | 149,3 | 02.05 | 0,70 | 199 | 101 |
| Kekasaran 1,3 kali | 106,0 | 02.20 | 0,70 | 209 | 45 |
| Elevasi GEDTM30 | 125,3 | 02.10 | 0,55 | 157 | 55 |
| Elevasi GLO-30 | 136,5 | 02.15 | 0,64 | 193 | 65 |
| Alur diperdalam 1,5 m | 139,7 | 02.10 | 0,68 | 149 | 59 |
Sumber: hitungan BNPB. Selain skenario utama, semua memakai grid 20 meter. Pengali 1 dan 1,5 tidak dimuat karena debitnya tidak mencapai 30 m³/s.

## 3.8 Uji radar dan citra optik

Sentinel-1 melintas pukul 06.19 WIB tanggal 6 Desember, beberapa jam setelah banjir. Dalam radius 100 meter dari titik jalan nasional, 15,1% piksel genangan berubah kuat. Pada tanggal pembanding sebelum banjir, angkanya hanya 1,3% sampai 8,2%. Pada lintasan 11, 18, dan 23 Desember, perubahan kembali setingkat tanggal pembanding.

Untuk seluruh zona genangan, buktinya lemah. AUC tanggal 6 Desember sebesar 0,553, hanya sedikit di atas 0,473 sampai 0,512 pada tanggal pembanding. Angka di atas berasal dari polarisasi VV. Polarisasi VH memberi bukti yang lebih lemah: 8,2% piksel di sekitar jalan berubah kuat, dibanding 0,3% sampai 7,2% pada tanggal pembanding, dan AUC VH tertinggi justru muncul pada 18 Desember (0,546), bukan pada hari banjir.

![Gambar 3.5. Perubahan pantulan radar di zona genangan pada tiap tanggal lintasan](gbr/radar.png)
Sumber: Sentinel-1, diolah BNPB.

Citra Sentinel-2 sesudah kejadian hampir seluruhnya tertutup awan. Pada 9 Desember hanya 110 piksel di zona genangan yang terlihat, sehingga kami tidak menarik kesimpulan darinya.
