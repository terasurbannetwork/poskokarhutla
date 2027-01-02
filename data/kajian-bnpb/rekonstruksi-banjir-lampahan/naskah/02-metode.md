# BAB 2 Metode

## 2.1 Alur kerja dan data

Gambar 2.1 merangkum alur kerja. Semua data berasal dari sumber terbuka dan kami tarik pada Desember 2026.

![Gambar 2.1. Alur kerja rekonstruksi](gbr/alur.png)
Sumber: BNPB, 2026.

Tabel 2.1. Data masukan

| Data | Resolusi | Kegunaan |
| --- | --- | --- |
| FABDEM V1-2 | 30 m | Bentuk lahan skenario utama, tanpa pohon dan bangunan |
| GEDTM30 dan Copernicus GLO-30 | 30 m | Pembanding bentuk lahan |
| GPM IMERG Late V07 | sekitar 11 km, 30 menit | Hujan |
| ESA WorldCover 2021 | 10 m | Resapan dan kekasaran permukaan |
| OpenStreetMap | denah | Bangunan dan jalan |
| Sentinel-1 | 10 m | Uji perubahan permukaan |
| Sentinel-2 | 10 m | Citra dasar dan uji perubahan vegetasi |
Sumber: Hawker dkk. (2022), Ho dkk. (2025), Huffman dkk. (2023), Zanaga dkk. (2022), Copernicus, dan kontributor OpenStreetMap.

## 2.2 Batas daerah aliran sungai

Kami mengubah model elevasi ke grid 10 meter, mengisi cekungan semu dengan metode Priority-Flood (Barnes dkk., 2014), lalu menelusuri arah aliran ke delapan sel tetangga. Titik keluaran berada 1,5 km di hilir jalan nasional. Area hitung mencakup seluruh sub-DAS dan sabuk 200 meter di sekitar alur utama, agar luapan tidak terpotong oleh batas sub-DAS.

## 2.3 Hujan dan resapan

Hujan tiap 30 menit dari IMERG kami rata-ratakan menurut luas sel satelit di atas sub-DAS, mulai pukul 19.00 WIB tanggal 5 Desember. Simulasi berakhir pukul 04.30 WIB. IMERG versi final, yang sudah dikoreksi dengan pos hujan, belum terbit saat kajian ini disusun.

Hujan yang menjadi aliran permukaan kami hitung dengan metode Curve Number dari dinas konservasi Amerika Serikat (NRCS, 2004):

```
Q = (P - 0,2 S)^2 / (P + 0,8 S)   bila P > 0,2 S
S = 25.400 / CN - 254
```

P adalah hujan kumulatif dan Q adalah limpasan kumulatif, keduanya dalam milimeter. CN adalah angka 0 sampai 100 yang makin besar bila tanah makin sulit menyerap air. Kami memakai nilai untuk tanah yang sudah basah, karena wilayah itu mengalami hujan berhari-hari sebelumnya.

Tabel 2.2. Parameter tutupan lahan

| Tutupan lahan | Porsi sub-DAS | CN keadaan biasa | Kekasaran Manning |
| --- | ---: | ---: | ---: |
| Hutan dan kebun berpohon | 89,2% | 60 | 0,100 |
| Semak dan rumput | 9,8% | 69 | 0,050 |
| Pertanian | 0,0% | 75 | 0,050 |
| Permukiman | 1,0% | 85 | 0,080 |
| Alur sungai | mengikuti alur | tutupan asal | 0,045 |
Sumber: porsi dari ESA WorldCover 2021. Nilai CN dan kekasaran kami pilih dalam rentang yang lazim (NRCS, 2004; Chow, 1959), bukan hasil pengukuran lapangan.

## 2.4 Simulasi aliran

Program hitung menyelesaikan persamaan air dangkal dua dimensi secara penuh, termasuk percepatan dan loncatan air:

```
dh/dt + d(hu)/dx + d(hv)/dy = r
d(hu)/dt + d(hu^2 + g h^2/2)/dx + d(huv)/dy = -g h dz/dx - g n^2 u |U| / h^(1/3)
d(hv)/dt + d(huv)/dx + d(hv^2 + g h^2/2)/dy = -g h dz/dy - g n^2 v |U| / h^(1/3)
```

Lambang h adalah kedalaman, u dan v kecepatan ke dua arah, z elevasi dasar, r limpasan dari hujan, n kekasaran Manning, dan g percepatan gravitasi. Kami memakai metode volume hingga orde satu dengan fluks HLL (Harten dkk., 1983) dan rekonstruksi hidrostatik (Audusse dkk., 2004; Chen dan Noelle, 2017). Langkah waktu mengikuti batas Courant 0,45. Air dapat keluar dari tepi area hitung, tetapi tidak dapat masuk.

Skenario utama memakai grid 10 meter. Skenario kepekaan memakai grid 20 meter agar 15 simulasi dapat selesai dalam waktu wajar.

## 2.5 Kalibrasi hujan

Tidak ada pos hujan atau pos debit yang datanya kami miliki di sub-DAS ini. Karena itu kami mengalikan hujan satelit dengan satu angka tetap, yang kami sebut pengali hujan, lalu mencari nilai yang membuat debit melewati kapasitas gorong-gorong pada jam kejadian yang paling sering dilaporkan, yaitu pukul 02.00 sampai 03.00 WIB. Skenario utama memakai pengali empat, sama dengan pilihan GISACT, supaya kedua hasil dapat dibandingkan.

Konsekuensinya, kecocokan jam banjir pada skenario utama bukan bukti ketepatan model, sebab jam itulah yang dipakai untuk memilih hujannya.

## 2.6 Kapasitas gorong-gorong

Kami memperkirakan kapasitas gorong-gorong 3 x 3 meter dengan rumus lubang tenggelam, yaitu 0,6 kali luas bukaan kali akar dari 2 g H. H adalah tinggi air di hulu diukur dari tengah lubang. Untuk muka air 3 sampai 4,5 meter di atas dasar, hasilnya 29 sampai 41 m³/s. Perhitungan ini menganggap lubang bersih. Model aliran tidak memuat gorong-gorong tersebut.

## 2.7 Kelas bahaya bangunan

Bangunan kami nyatakan tergenang bila air mencapai paling sedikit 15 cm. Kelas bahaya mengikuti kurva bahaya Australia yang menggabungkan kedalaman dan kecepatan (Smith dkk., 2014; AIDR, 2017).

Tabel 2.3. Kelas bahaya banjir

| Kelas | Kedalaman paling besar (m) | Kecepatan paling besar (m/s) | Kedalaman x kecepatan (m²/s) | Kelompok dalam kajian ini |
| --- | ---: | ---: | ---: | --- |
| H1 | 0,3 | 2,0 | 0,3 | Waspada |
| H2 | 0,5 | 2,0 | 0,6 | Waspada |
| H3 | 1,2 | 2,0 | 0,6 | Berbahaya |
| H4 | 2,0 | 2,0 | 1,0 | Berbahaya |
| H5 | 4,0 | 4,0 | 4,0 | Sangat berbahaya |
| H6 | di atas H5 | di atas H5 | di atas H5 | Sangat berbahaya |
Sumber: AIDR (2017). Pengelompokan tiga tingkat dibuat untuk kajian ini.

## 2.8 Cara menguji

1. **Program hitung.** Kami membandingkan keluaran program dengan solusi matematis bendungan jebol, air tenang, dan aliran seragam (Delestre dkk., 2013).
2. **Kepekaan.** Kami mengganti pengali hujan, resapan, kekasaran, model elevasi, dan kedalaman alur, lalu mengukur kesamaan luas genangan. Ukurannya adalah indeks kesesuaian, yaitu luas irisan dua genangan dibagi luas gabungannya (Bates dan De Roo, 2000).
3. **Radar.** Kami membandingkan perubahan pantulan Sentinel-1 di dalam genangan sedalam paling sedikit 30 cm (2.728 piksel) dengan daerah 50 sampai 300 meter di luarnya (18.942 piksel). Tanggal sebelum banjir menjadi pembanding. Ukurannya AUC, yang bernilai 0,5 bila tidak ada beda.
4. **Laporan kejadian.** Kami membandingkan lokasi, jam, dan kerusakan dengan laporan resmi dan media.
