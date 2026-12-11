# BAB 4 Hasil

Bab ini menyajikan hasil tiga tahap pertama DMAIC. Tahap Define menetapkan pemakai data dan mutu yang mereka butuhkan. Tahap Measure mengukur kondisi kini. Tahap Analyze mencari akar sebab dan mengukur jarak kondisi kini dari aturan dan praktik baik.

## 4.1 Define: pemakai data dan kebutuhan mutunya

Data kejadian bencana dipakai untuk paling sedikit tujuh jenis keputusan, dan setiap keputusan menuntut data yang tepat waktu, baku, lengkap, unik, dan konsisten. Tabel 4.1 memperlihatkan keputusan itu beserta akibatnya apabila data cacat.

Tabel 4.1. Keputusan yang bergantung pada data kejadian bencana

| Keputusan | Data yang dibutuhkan | Akibat apabila data cacat |
| --- | --- | --- |
| Status tanggap darurat | Jenis, wilayah, korban, pengungsi, rumah rusak | Status terlambat atau tidak sebanding dengan skala kejadian |
| Dana Siap Pakai | Pengungsi, rumah rusak, kebutuhan mendesak | Dana tidak sampai ke daerah yang paling membutuhkan |
| Pengiriman logistik | Jumlah jiwa per tempat pengungsian | Kelebihan di satu tempat dan kekurangan di tempat lain |
| Rehabilitasi dan rekonstruksi | Rumah per tingkat kerusakan per desa | Anggaran tidak cocok dengan kerusakan nyata |
| Laporan kepada Presiden dan publik | Jumlah kejadian dan korban per periode | Angka berubah sesudah diumumkan |
| Peringatan dini dan aksi dini | Pasangan kejadian dan dampak per wilayah selama bertahun-tahun | Ambang peringatan tidak dapat diuji |
| Perencanaan dan kajian risiko | Deret kejadian tahunan yang sebanding | Tren palsu akibat entri yang bergelombang |

Sumber: disusun dalam kajian ini.

### 4.1.1 SIPOC alur data kejadian bencana

Gambar 4.1 memetakan alur data dalam satu lembar. Pemasok utamanya adalah BPBD kabupaten/kota, BPBD provinsi, tim reaksi cepat BNPB, K/L teknis, serta warga dan media. Proses intinya ada tujuh langkah, dari menerima kabar sampai menyatakan kejadian selesai. Pelanggannya adalah pimpinan BNPB, kedeputian, Presiden dan K/L, BPBD, serta publik dan peneliti.

![Gambar 4.1. SIPOC alur data kejadian bencana](gbr/sipoc.png)

Sumber: disusun dalam kajian ini dari Perka BNPB 7/2012, Perban BNPB 1/2023, dan alur kerja Pusdalops.

BPBD punya kedudukan ganda. BPBD adalah pemasok data pertama sekaligus pelanggan, karena BPBD membutuhkan rekap daerahnya sendiri untuk melapor kepada kepala daerah dan DPRD. Kedudukan ganda ini menjadi dasar rancangan pengalaman petugas di Bab 5: sistem yang hanya meminta data tanpa memberi kembali rekap yang berguna akan sulit diterima BPBD.

### 4.1.2 Suara pemakai dan kebutuhan mutu kritis

Tabel 4.2 menerjemahkan keluhan yang berulang dari pemakai data dan petugas pelapor menjadi kebutuhan mutu kritis yang terukur.

Tabel 4.2. Suara pemakai dan kebutuhan mutu kritis

| Suara pemakai | Kebutuhan mutu kritis | Ukuran |
| --- | --- | --- |
| "Kejadian tanggal x baru masuk tanggal x+5" | Tepat waktu | Jeda dari kejadian sampai entri; persen baris yang masuk 5 hari atau lebih |
| "Angka laporan harian beda dengan DIBI" | Konsisten | Persen kejadian yang tercatat di kedua sumber dengan angka sama |
| "Kejadian ini sudah selesai atau belum dilaporkan saja?" | Terlacak | Persen kejadian dengan status jelas; jumlah kejadian menggantung |
| "Satu kejadian tercatat berkali-kali" | Unik | Persen kejadian bernomor induk; jumlah baris pecahan |
| "Nama jenis bencananya beda-beda" | Baku | Jumlah label jenis bencana di luar kode baku |
| "Yang belum didata ditulis nol" | Lengkap | Persen isian inti terisi; kosong dibedakan dari nol |
| "Kabar masuk lewat WhatsApp, lalu hilang jejaknya" | Terlacak | Persen kejadian dengan kanal dan waktu diketahui tercatat |
| Petugas BPBD: "Harus lapor ke banyak pihak dengan format berbeda" | Mudah dilaporkan | Jumlah kali lapor per kejadian; jumlah isian pada laporan awal |
| "Menurut DIBI, kebakaran hutan dan lahan terbanyak justru di Jawa Tengah" | Mewakili wilayah | Porsi catatan DIBI per daerah dibanding porsi sinyal independen seperti titik panas satelit |

Sumber: keluhan pengguna data di lingkungan BNPB pada Oktober sampai Desember 2026, diolah dalam kajian ini.

### 4.1.3 Pernyataan masalah

Data kejadian bencana BNPB belum memenuhi kebutuhan mutu kritis di atas, sehingga pimpinan mengambil keputusan dengan angka yang dapat berubah, berbeda antarsumber, tidak jelas statusnya, dan tidak setara antardaerah. Lingkup perbaikan adalah alur dari kabar pertama sampai DIBI untuk semua jenis bencana. Tujuannya terukur: kejadian tercatat paling lambat 24 jam sesudah diketahui, satu kejadian satu nomor, isian kosong dibedakan dari nol, setiap kejadian punya status sampai ditutup, angka yang terbit di semua laporan berasal dari satu sumber, dan setiap penyajian per daerah memuat tanda kelengkapan pelaporannya.

## 4.2 Measure: kondisi kini

### 4.2.1 Ketepatan waktu

Kesan bahwa kejadian tanggal x baru tercatat tanggal x+5 benar untuk sebagian kecil baris pada 2026, tetapi bukan pola umum. Pada 2026 median jeda dari kejadian sampai entri DIBI adalah 2 hari, dan 290 dari 3.740 baris (7,8 persen) baru masuk 5 hari atau lebih. Hanya 1,4 persen baris masuk pada hari yang sama. Kondisi 2025 jauh lebih buruk: pada semester pertama median jedanya 91 hari dan 86,1 persen baris telat 5 hari atau lebih.

Tabel 4.3. Jeda dari kejadian sampai entri DIBI per periode

| Periode | Baris | Median (hari) | Persentil ke-90 (hari) | Hari sama | Lebih dari 1 hari | 5 hari atau lebih | Lebih dari 30 hari |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Semester 1 2025 | 5.399 | 91 | 149 | 0,3% | 89,8% | 86,1% | 74,0% |
| Semester 2 2025 | 4.230 | 2 | 109 | 1,2% | 59,7% | 40,2% | 26,8% |
| Semester 1 2026 | 1.864 | 2 | 4 | 1,1% | 60,5% | 8,2% | 1,1% |
| Semester 2 2026 | 1.876 | 2 | 4 | 1,6% | 60,7% | 7,3% | 0,5% |
| Tahun 2025 | 9.629 | 47 | 144 | 0,7% | 76,6% | 65,9% | 53,3% |
| Tahun 2026 | 3.740 | 2 | 4 | 1,4% | 60,6% | 7,8% | 0,8% |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026, diolah dalam kajian ini.

Gambar 4.2 memperlihatkan perbaikan itu per bulan. Entri DIBI bergelombang sepanjang 2025, termasuk 4.367 baris yang dientri dalam satu bulan pada Juni 2025. Sejak Februari 2026 persen baris yang telat 5 hari atau lebih bertahan di bawah 13 persen, dengan kenaikan kecil pada Juli dan Agustus, bulan puncak kebakaran hutan dan lahan.

![Gambar 4.2. Persen baris DIBI yang masuk 5 hari atau lebih sesudah kejadian, per bulan kejadian](gbr/telat-dibi.png)

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026, diolah dalam kajian ini. Desember 2026 tidak ditampilkan karena entri yang terlambat belum masuk.

Keterlambatan tidak merata. Tabel 4.4 memperlihatkan bahwa kekeringan, gerakan tanah, dan tanah longsor paling sering telat, sedangkan banjir paling cepat. Kekeringan juga punya ekor yang panjang: 10 persen baris kekeringan masuk 16 hari atau lebih sesudah kejadian.

Tabel 4.4. Jeda entri DIBI 2026 per jenis bencana, untuk jenis dengan paling sedikit 20 baris

| Jenis bencana | Baris | Median (hari) | Persentil ke-90 (hari) | 5 hari atau lebih | Lebih dari 7 hari |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gerakan tanah | 27 | 3 | 12 | 33,3% | 18,5% |
| Kekeringan | 127 | 2 | 16 | 28,3% | 23,6% |
| Angin topan | 23 | 1 | 5 | 13,0% | 4,3% |
| Tanah longsor | 358 | 2 | 5 | 11,7% | 6,7% |
| Gempa bumi | 66 | 1 | 4 | 9,1% | 4,5% |
| Kebakaran hutan dan lahan | 1.118 | 2 | 4 | 8,9% | 5,0% |
| Kebakaran lahan | 72 | 2 | 3 | 8,3% | 5,6% |
| Banjir dan tanah longsor | 55 | 2 | 4 | 7,3% | 3,6% |
| Cuaca ekstrem | 430 | 2 | 3 | 5,1% | 2,3% |
| Angin kencang | 300 | 2 | 3 | 5,0% | 2,7% |
| Banjir genangan | 21 | 1 | 2 | 4,8% | 0,0% |
| Kebakaran gedung dan permukiman | 171 | 2 | 2 | 3,5% | 2,9% |
| Banjir bandang | 30 | 2 | 3 | 3,3% | 0,0% |
| Banjir | 848 | 2 | 3 | 3,2% | 0,9% |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026, diolah dalam kajian ini.

Pareto atas 290 baris yang telat memberi gambaran yang berbeda dari persennya. Kebakaran hutan dan lahan menyumbang 100 baris telat atau 34,5 persen, disusul tanah longsor 42 baris dan kekeringan 36 baris. Tiga jenis ini saja menyumbang 61,4 persen baris telat. Menurut wilayah, provinsi di Jawa menyumbang baris telat terbanyak karena jumlah barisnya besar, sedangkan persen telat tertinggi ada di kawasan timur. Tabel 4.5 memperlihatkan sepuluh provinsi dengan persen telat tertinggi. Rincian seluruh provinsi ada di Lampiran B.

Tabel 4.5. Sepuluh provinsi dengan persen baris DIBI telat 5 hari atau lebih tertinggi, 2026

| Provinsi | Baris | Median (hari) | Persentil ke-90 (hari) | Baris telat | Persen telat |
| --- | ---: | ---: | ---: | ---: | ---: |
| Papua Pegunungan | 10 | 4 | 11 | 5 | 50,0% |
| Papua Barat Daya | 28 | 3 | 67 | 13 | 46,4% |
| Nusa Tenggara Timur | 56 | 3 | 15 | 19 | 33,9% |
| Papua Barat | 12 | 3 | 18 | 4 | 33,3% |
| Maluku | 45 | 3 | 11 | 14 | 31,1% |
| Kalimantan Barat | 59 | 3 | 11 | 17 | 28,8% |
| Papua | 11 | 2 | 13 | 3 | 27,3% |
| Sulawesi Tenggara | 40 | 2 | 12 | 10 | 25,0% |
| Kepulauan Riau | 22 | 2 | 6 | 4 | 18,2% |
| Daerah Istimewa Yogyakarta | 25 | 1 | 7 | 4 | 16,0% |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026, diolah dalam kajian ini. Provinsi dengan baris sedikit perlu dibaca hati-hati.

Logbook Pusdalops lebih cepat daripada DIBI. Dari 56.026 kejadian 2011 sampai 2026 yang tanggalnya sah, median jeda dari kejadian sampai pertama dicatat adalah 1 hari. Sebanyak 19,6 persen kejadian tercatat lebih dari 1 hari, 6,9 persen lebih dari 3 hari, 3,3 persen lebih dari 7 hari, dan 1,2 persen lebih dari 30 hari. Untuk 2024 sampai 2026 angkanya hampir sama, yaitu 19,3, 8,0, 4,2, dan 1,5 persen. Sebagian jeda 1 hari berasal dari siklus laporan pukul 07.00 sampai 07.00, bukan dari keterlambatan petugas.

### 4.2.2 Kebakuan dan konsistensi

Definisi dan kode jenis bencana belum baku. DIBI memakai 35 label jenis bencana sejak 2020. Sebagian label adalah subjenis yang sah, tetapi banyak label lain tumpang tindih atau hanya berbeda ejaan dan spasi. Rekap Koordalops 2026 bahkan memakai 68 label untuk 2.346 kejadian, termasuk 143 baris berlabel kegiatan, bukan kejadian, seperti "Penanganan karhutla" dan "Tidak ada penambahan kejadian karhutla". Tabel 4.6 memperlihatkan contoh tumpang tindih di DIBI. Cara menghitung satu kejadian juga belum baku. Kajian Penghitungan dan Klasifikasi Kejadian Bencana menemukan jumlah kejadian logbook 2026 bergeser 27 persen hanya karena pilihan cara menggabungkan baris laporan menjadi satu kejadian.

Tabel 4.6. Contoh label jenis bencana yang tumpang tindih di DIBI sejak 2020

| Kelompok | Label yang dipakai |
| --- | --- |
| Gempa bumi | "Gempabumi", "Gempa Bumi dan Tsunami", "Gempabumi Reruntuhan", "Tsunami" |
| Kebakaran hutan dan lahan | "Kebakaran Hutan", "Kebakaran Hutan dan Lahan", "Kebakaran Lahan", "Kebakaran Lahan Gambut" |
| Angin dan cuaca | "Angin Kencang", "Angin Topan", "Puting Beliung", "Cuaca Ekstrem" |
| Banjir | "Banjir", "Banjir Bandang", "Banjir Genangan", "Banjir Rob", "Banjir dan Tanah Longsor", "Banjir Lahar (Lahar)" |
| Gelombang dan abrasi | "Gelombang Pasang", "Gelombang Pasang / Abrasi", "Abrasi Pantai" |
| Penyakit | "Epidemi", "Epidemi dan Wabah Penyakit", "Wabah Penyakit" |
| Kegagalan teknologi | "Gagal Teknologi", "Kecelakaan Industri", "Kegagalan Industri" |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026. Empat label tersimpan dengan spasi di akhir, tanda bahwa isian tidak diperiksa saat entri.

Juklak 7/2023 sebagai standar yang berlaku juga belum mendefinisikan "kejadian". Telaah tim menemukan pula kode jenis 202 tertulis dua kali, batas umur dewasa yang berbeda antara formulir dan petunjuk pengisiannya, dan definisi terdampak yang berbeda dengan Juklak 3/2022 tentang Pengkajian Cepat.

Karena definisi belum baku, jumlah kejadian berbeda menurut sumber dan waktu. Untuk 2024, konferensi pers 7 Januari 2025 menyebut 2.107 kejadian, DIBI kini mencatat 3.548 kejadian, dan portal data terbuka BNPB mencatat 3.472 kejadian. Untuk 2025, jumlah dua belas Buletin bulanan adalah 2.778 kejadian, sedangkan DIBI mencatat 5.077 kejadian bencana alam. DIBI sendiri menyimpan baris yang bukan bencana menurut kolom penandanya, yaitu 3.955 baris pada 2025 dan 943 baris pada 2026, serta baris dengan jumlah kejadian pecahan karena satu kejadian dibagi ke beberapa kabupaten.

Rekonsiliasi Dalops dan DIBI untuk 2013 sampai November 2026 memperlihatkan konsistensi yang rendah. Hanya 58,9 persen kejadian di layar Dalops yang punya pasangan di DIBI, dan hanya 62,4 persen kejadian DIBI yang punya pasangan di Dalops. Dari kejadian yang berpasangan, angka korban sama pada 70,3 persen pasangan dan angka rumah sama pada 59,3 persen pasangan. Kondisi 2026 lebih baik, dengan cakupan silang 74,4 dan 88,8 persen, tetapi tetap jauh dari satu sumber.

### 4.2.3 Kelengkapan

Ketiga belas isian dampak DIBI tidak pernah kosong. Semua isian yang tidak diketahui tercatat sebagai nol, sehingga DIBI tidak dapat membedakan kejadian tanpa korban dari kejadian yang korbannya belum didata. Akibatnya terlihat pada Tabel 4.7: sejak 2023 sepertiga sampai dua perlima baris DIBI tampak tanpa dampak sama sekali. Kenaikan ini sejalan dengan masuknya baris kebakaran hutan dan lahan, yang 99,0 persen di antaranya tidak berisi angka dampak. Baris bukan bencana tidak mengubah gambaran ini: tanpa 943 baris bukan bencana, 1.133 dari 2.797 baris bencana 2026 (40,5 persen) tetap tanpa angka dampak, dan 1.105 di antaranya adalah kebakaran hutan dan lahan.

Tabel 4.7. Mutu isian DIBI per tahun kejadian

| Tahun | Baris | Baris tanpa dampak | Persen tanpa dampak | Baris berjumlah kejadian pecahan | Baris bukan bencana |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018 | 3.517 | 663 | 18,9% | 197 | 0 |
| 2019 | 3.894 | 900 | 23,1% | 84 | 0 |
| 2020 | 4.949 | 747 | 15,1% | 511 | 0 |
| 2021 | 6.233 | 697 | 11,2% | 1.308 | 0 |
| 2022 | 3.728 | 344 | 9,2% | 316 | 0 |
| 2023 | 5.615 | 2.215 | 39,4% | 321 | 0 |
| 2024 | 3.889 | 1.065 | 27,4% | 378 | 93 |
| 2025 | 9.629 | 3.096 | 32,2% | 550 | 3.955 |
| 2026 | 3.740 | 1.464 | 39,1% | 91 | 943 |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026, diolah dalam kajian ini. Tahun 2026 sampai 11 Desember.

Logbook Pusdalops juga bolong pada isian penting. Pada arsip tiga tahun terakhir, kecamatan hanya terisi pada 45,5 persen dari 13.693 kejadian dan status keadaan darurat pada 25,7 persen kejadian.

### 4.2.4 Keterlacakan

Sebagian besar kejadian tidak dilacak sampai selesai. Dari 56.685 kejadian di logbook Pusdalops 2011 sampai 2026, sebanyak 43.016 kejadian (75,9 persen) hanya sekali dilaporkan. Kejadian yang berlangsung berhari-hari, seperti banjir dan kekeringan, tetap tercatat dengan angka hari pertama.

Rekap Koordalops 2026 memperlihatkan masalah yang sama dari sisi penutupan. Dari 2.346 kejadian, 1.422 kejadian (60,6 persen) tidak pernah dinyatakan surut, padam, atau selesai, dan 446 kejadian tidak punya tanggal mulai. Tabel 4.8 memperlihatkan bahwa kejadian yang lambat muncul paling jarang ditutup.

Tabel 4.8. Kejadian rekap Koordalops 2026 yang tidak pernah dinyatakan selesai, per jenis

| Jenis | Kejadian | Dinyatakan selesai | Tidak pernah selesai |
| --- | ---: | ---: | ---: |
| Kebakaran hutan dan lahan | 931 | 617 | 33,7% |
| Banjir | 496 | 245 | 50,6% |
| Kekeringan | 344 | 13 | 96,2% |
| Cuaca ekstrem | 333 | 14 | 95,8% |
| Tanah longsor | 124 | 3 | 97,6% |
| Banjir dan tanah longsor | 43 | 17 | 60,5% |
| Banjir bandang | 25 | 12 | 52,0% |
| Gempa bumi | 23 | 0 | 100,0% |

Sumber: rekap laporan harian Koordalops, 1 Januari sampai 11 November 2026, diolah dalam kajian ini.

Di layar Dalops, kejadian tanpa laporan selesai menumpuk. Pada 11 November 2026 ada 103 kejadian berstatus berlangsung tanpa laporan selesai, yaitu 43 kekeringan, 24 banjir, 23 cuaca ekstrem, 12 tanah longsor, dan 1 gempa bumi. Kejadian itu kemudian hilang dari layar sesudah 14 sampai 30 hari tanpa kabar, bukan karena dinyatakan selesai.

### 4.2.5 Kanal kabar

Kanal kabar awal tidak tercatat sama sekali. Kolom sumber pada 9.459 baris logbook Pusdalops 1 Januari sampai 29 Oktober 2026 hanya berisi nama instansi, seperti BPBD, Pusdalops BPBD, dan BNPB, dan 299 baris kosong. Tidak satu pun baris menyebut WhatsApp, media sosial, atau berita. Sejak 1 November 2026 data kejadian masuk lewat rekap WhatsApp Koordalops, sehingga porsi kabar yang datang lewat WhatsApp kini tidak dapat diukur, padahal kanal itu menjadi jalur utama.

### 4.2.6 Sebaran per daerah

Jumlah kejadian per daerah di DIBI lebih mencerminkan kerajinan daerah menginput daripada banyaknya kejadian di daerah itu. Kebakaran hutan dan lahan memperlihatkannya paling jelas, karena satelit merekam api tanpa bergantung pada laporan BPBD. Pada 1 Januari sampai 27 Oktober 2026, Jawa Tengah mencatat 194 baris kebakaran hutan dan lahan di DIBI, terbanyak dari semua provinsi, atau 17,3 persen dari 1.123 baris nasional. Pada periode yang sama Jawa Tengah hanya memegang 0,6 persen dari 1.367.233 titik panas satelit. Sebaliknya, Kalimantan Tengah, Kalimantan Barat, Papua Selatan, dan Sumatera Selatan memegang 58,4 persen titik panas, tetapi keempatnya hanya mencatat 105 baris, lebih sedikit daripada Jawa Tengah seorang diri.

![Gambar 4.3. Porsi titik panas satelit dan porsi baris kebakaran hutan dan lahan di DIBI per provinsi, 1 Januari sampai 27 Oktober 2026](gbr/rajin-karhutla.png)

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026; titik panas NASA FIRMS (MODIS dan VIIRS) yang diolah sistem Centurisk97; diolah dalam kajian ini. Provinsi yang ditampilkan adalah enam provinsi dengan titik panas terbanyak dan lima provinsi dengan baris DIBI terbanyak.

Tabel 4.9 menyatakan selisih itu dalam satu ukuran. Di Jawa Tengah ada satu baris DIBI untuk setiap 45 titik panas, sedangkan di Kalimantan Barat satu baris untuk setiap 9.972 titik panas, atau 223 kali lebih jarang. Papua Selatan, provinsi dengan titik panas terbanyak ketiga, hanya mencatat 5 baris. Empat provinsi, yaitu Bengkulu, DKI Jakarta, Gorontalo, dan Papua, tidak mencatat satu pun baris kebakaran hutan dan lahan meskipun satelit merekam 11.472 titik panas di sana. Rincian seluruh provinsi ada di Lampiran C.

Tabel 4.9. Titik panas per satu baris kebakaran hutan dan lahan di DIBI, provinsi terpilih, 1 Januari sampai 27 Oktober 2026

| Provinsi | Titik panas | Baris DIBI | Titik panas per satu baris |
| --- | ---: | ---: | ---: |
| Jawa Tengah | 8.676 | 194 | 45 |
| Aceh | 7.210 | 67 | 108 |
| Jawa Timur | 27.590 | 143 | 193 |
| Sulawesi Selatan | 23.443 | 95 | 247 |
| Kalimantan Timur | 78.371 | 64 | 1.225 |
| Kalimantan Tengah | 335.341 | 63 | 5.323 |
| Sumatera Selatan | 106.759 | 19 | 5.619 |
| Kalimantan Barat | 179.493 | 18 | 9.972 |
| Papua Selatan | 176.683 | 5 | 35.337 |

Sumber: antarmuka data publik DIBI, ditarik 11 Desember 2026; titik panas NASA FIRMS yang diolah sistem Centurisk97; diolah dalam kajian ini.

Titik panas bukan kejadian, sehingga angka ini perlu dibaca dengan dua catatan. Pertama, satu kebakaran gambut yang besar menghasilkan ribuan titik panas, sedangkan kebakaran kecil yang lazim di Jawa, seperti kebakaran lahan tegalan dan rumput, sering tidak terekam satelit. Akibatnya perbandingan ini melebihkan selisihnya. Namun selisih sebesar 223 kali tidak dapat dijelaskan oleh ukuran api saja, karena provinsi dengan ratusan ribu titik panas tidak mungkin hanya mengalami belasan kebakaran. Kedua, cara mencatat berbeda antardaerah: sebagian BPBD mencatat satu baris per kebakaran per desa, sebagian satu baris per kabupaten untuk satu periode, dan sebagian tidak mencatat sama sekali. Perbedaan itu adalah masalah definisi pada subbab 4.2.2 yang muncul kembali sebagai peta yang menyesatkan.

Akibatnya, peringkat daerah menurut jumlah kejadian DIBI tidak dapat dibaca sebagai peringkat kerawanan. Peta yang menempatkan Jawa Tengah sebagai provinsi dengan kebakaran hutan dan lahan terbanyak akan mengarahkan perhatian, logistik, dan anggaran ke daerah yang keliru, sementara daerah yang paling terbakar tampak tenang karena jarang melapor. Pola ini sesuai dengan bias geografis yang dijelaskan Gall dkk. (2009): angka dari basis data kejadian tidak setara antarwilayah karena kemampuan dan kebiasaan mencatat setiap wilayah berbeda. Bias yang sama kemungkinan juga berlaku untuk jenis bencana lain, tetapi kajian ini belum dapat mengukurnya karena belum ada pembanding independen yang setara dengan titik panas untuk jenis lain.

### 4.2.7 Angka dasar

Tabel 4.10 merangkum angka dasar untuk setiap kebutuhan mutu kritis. Angka ini menjadi titik awal pengukuran pada tahap Control.

Tabel 4.10. Angka dasar mutu data kejadian bencana

| Kebutuhan mutu | Indikator | Angka dasar | Periode |
| --- | --- | ---: | --- |
| Tepat waktu | Median jeda kejadian sampai entri DIBI | 2 hari | 2026 |
| Tepat waktu | Baris DIBI masuk 5 hari atau lebih | 7,8% | 2026 |
| Tepat waktu | Baris DIBI masuk pada hari yang sama | 1,4% | 2026 |
| Baku | Label jenis bencana di DIBI | 35 label | 2020 sampai 2026 |
| Baku | Label jenis bencana di rekap Koordalops | 68 label | 2026 |
| Lengkap | Isian dampak DIBI yang dapat bernilai kosong | 0 dari 13 | 2026 |
| Lengkap | Baris DIBI tanpa dampak | 39,1% | 2026 |
| Unik | Baris DIBI berjumlah kejadian pecahan | 91 baris | 2026 |
| Konsisten | Kejadian Dalops yang punya pasangan di DIBI | 74,4% | 2026 |
| Terlacak | Kejadian logbook yang hanya sekali dilaporkan | 75,9% | 2011 sampai 2026 |
| Terlacak | Kejadian Koordalops yang tidak pernah selesai | 60,6% | 2026 |
| Terlacak | Baris logbook dengan kanal kabar tercatat | 0% | 2026 |
| Mewakili wilayah | Titik panas per satu baris karhutla DIBI, Kalimantan Barat lawan Jawa Tengah | 9.972 lawan 45 | Januari sampai Oktober 2026 |

Sumber: Tabel 4.3 sampai 4.8 dan Tabel 4.9.

## 4.3 Analyze: akar sebab dan kesenjangan

### 4.3.1 Peta alur nilai kondisi kini

Alur data kejadian bencana hari ini terdiri atas tujuh langkah, dan hanya dua langkah yang benar-benar menambah nilai, yaitu menerima kabar dan memutakhirkan angka. Gambar 4.4 memperlihatkan bahwa satu kejadian diketik ulang di tiga tempat, yaitu logbook, laporan harian, dan DIBI. Langkah terakhir, menyatakan kejadian selesai, tidak punya pemilik.

![Gambar 4.4. Peta alur nilai data kejadian bencana kondisi kini](gbr/alur-kini.png)

Sumber: disusun dalam kajian ini dari alur kerja Pusdalops, Perka BNPB 7/2012, dan hasil Measure.

### 4.3.2 Muda, mura, dan muri

Gambar 4.5 mengelompokkan pemborosan yang ditemukan. Muda terbesar adalah ketik ulang dan menunggu. Mura tampak pada entri yang bergelombang dan keterlambatan yang tidak merata antarwilayah. Muri menimpa tiga kelompok orang sekaligus: piket Pusdalops yang memantau banyak grup WhatsApp, petugas BPBD yang melapor ke banyak pihak, dan pengentri DIBI yang mengejar entri susulan dalam jumlah besar.

![Gambar 4.5. Muda, mura, dan muri pada alur data kejadian bencana](gbr/tiga-m.png)

Sumber: disusun dalam kajian ini dari hasil Measure. Beban muri belum diukur lewat survei.

Ketiganya saling terkait sesuai pola yang dijelaskan Lean Enterprise Institute. Entri yang menumpuk pada bulan tertentu (mura) membebani pengentri secara berlebih (muri), dan beban berlebih memicu cacat seperti label tidak baku dan angka nol pada isian yang belum didata (muda).

### 4.3.3 Akar sebab

Gambar 4.6 mengelompokkan sebab ke dalam enam kelompok. Kotak abu adalah sebab yang terbukti dengan data, sedangkan kotak bergaris putus-putus adalah dugaan yang perlu diukur.

![Gambar 4.6. Diagram tulang ikan masalah data kejadian bencana](gbr/tulang-ikan.png)

Sumber: disusun dalam kajian ini dari hasil Measure dan telaah dokumen.

Tabel 4.11 menelusuri lima masalah utama dengan 5 Why. Kelima penelusuran bermuara pada tiga akar sebab yang sama: tidak ada nomor kejadian bersama sejak laporan pertama, standar belum mengatur definisi kejadian, keadaan isian, dan siklus status kejadian, dan tidak ada satu sumber data yang menerbitkan semua laporan. Penelusuran kelima menambah satu hal: tidak ada pihak yang memeriksa kelengkapan pelaporan per daerah terhadap sinyal independen.

Tabel 4.11. Penelusuran 5 Why atas lima masalah utama

| Masalah | Mengapa 1 | Mengapa 2 | Mengapa 3 | Akar sebab |
| --- | --- | --- | --- | --- |
| 7,8% baris DIBI masuk 5 hari atau lebih | Entri DIBI dikerjakan terpisah sesudah logbook dan laporan harian | Logbook dan DIBI tidak tersambung | Tidak ada nomor kejadian bersama untuk menautkan keduanya | Nomor induk kejadian dalam Perban BNPB 1/2023 belum dijalankan sistem |
| 60,6% kejadian tidak pernah selesai | BPBD tidak mengirim laporan penutupan | Tidak ada kewajiban dan tenggat penutupan | Juklak 7/2023 tidak mengatur status dan penutupan kejadian | Standar belum mengatur siklus status kejadian |
| Angka DIBI beda dengan laporan harian | Keduanya dicatat dan dimutakhirkan pada waktu berbeda | Laporan harian disusun dari logbook, DIBI dientri terpisah | Tidak ada sistem yang menerbitkan keduanya dari data yang sama | Tidak ada satu sumber data |
| Isian yang belum didata tercatat nol | Basis data tidak punya pilihan belum didata | Petugas mengisi 0 supaya data bisa disimpan | Standar tidak membedakan nihil dari belum didata | Standar belum mengatur keadaan isian |
| Jawa Tengah mencatat 17,3% baris karhutla DIBI dengan 0,6% titik panas | Sebagian BPBD tidak mencatat kebakaran yang terjadi, sebagian mencatat per desa | Tidak ada batas satu kejadian yang sama untuk semua daerah | Tidak ada pembanding independen yang menagih daerah yang senyap | Standar belum mendefinisikan kejadian; walidata belum memeriksa kelengkapan per daerah |

Sumber: disusun dalam kajian ini.

### 4.3.4 Analisis kesenjangan

Tabel 4.12 membandingkan kondisi kini dengan dua patokan kondisi seharusnya, yaitu aturan yang berlaku atau dirancang dan praktik baik internasional. Sepuluh dari tiga belas aspek berkesenjangan besar. Kesenjangan terbesar bukan pada aturan, karena sebagian besar aturannya sudah ada atau sudah dirancang, melainkan pada pelaksanaan dan sistem.

Tabel 4.12. Analisis kesenjangan alur data kejadian bencana

| Aspek | Kondisi kini | Kondisi seharusnya menurut aturan | Praktik baik | Kesenjangan |
| --- | --- | --- | --- | --- |
| Definisi kejadian | Juklak 7/2023 tidak mendefinisikan kejadian | Perban BNPB 1/2023 Pasal 8 huruf c meminta kriteria kejadian; Rancangan Juklak Praktis mendefinisikannya | Kriteria masuk EM-DAT; profil bahaya UNDRR dan ISC | Besar |
| Nomor kejadian | Tidak ada nomor bersama; hanya 58,9% kejadian Dalops berpasangan di DIBI | Perban BNPB 1/2023 meminta nomor induk kejadian | GLIDE dan WMO-CHE: satu nomor bertaut | Besar |
| Kode jenis bencana | 35 label di DIBI dan 68 label di rekap Koordalops | Perka BNPB 8/2011 dan Juklak 7/2023 menetapkan kode jenis | Klasifikasi baku IRDR dan UNDRR | Besar |
| Tenggat lapor | Tidak tertulis; median 2 hari sampai DIBI | Perban BNPB 1/2023 meminta jangka waktu pengumpulan; Rancangan Juklak Praktis: 12 isian inti dalam 24 jam | Prakiraan berbasis dampak butuh data hari yang sama | Sedang |
| Kosong dan nol | Tidak dibedakan; 0 dari 13 isian dapat kosong | Rancangan Juklak Praktis: ada nilai, nihil, belum didata | Jones dkk. (2022): kosong tidak boleh diisi nol | Besar |
| Status dan penutupan | Tidak ada; 60,6% kejadian tidak pernah selesai | Rancangan Juklak Praktis: BPBD menutup dalam 30 hari, walidata menutup apabila senyap | WMO-CHE: waktu berakhir dan status catatan | Besar |
| Verifikasi | Berjenjang tanpa ukuran; tanpa status konfirmasi | Perban BNPB 1/2023: walidata memeriksa; Rancangan: verifikasi berbasis risiko dan sampel | Status catatan WMO-CHE | Sedang |
| Kanal kabar | Tidak dicatat | Rancangan Juklak Praktis: sumber data termasuk isian inti; kabar berita belum dikonfirmasi | Pemantauan kabar dengan status verifikasi | Besar |
| Satu sumber | Tiga kali ketik ulang | Perka BNPB 7/2012: satu data satu pintu; Perpres 39/2019 | Prinsip sekali lapor | Besar |
| Data K/L | Masuk tanpa perjanjian berbagi data | Perpres 39/2019: interoperabilitas; Perpres 95/2018 | Empat pilar Early Warnings for All | Sedang |
| Umpan balik petugas | Tidak ada | Belum diatur | Kegunaan menurut ISO 9241-11 | Besar |
| Kelengkapan per daerah | Tidak diukur; Jawa Tengah mencatat 17,3% baris karhutla DIBI dengan 0,6% titik panas | Perban BNPB 1/2023: walidata memeriksa mutu data | Gall dkk. (2009): bias geografis; pembanding satelit dan data K/L | Besar |
| Ukuran mutu rutin | Tidak ada indikator dan pemilik | Perban BNPB 1/2023: walidata memeriksa mutu | Tahap Control DMAIC | Besar |

Sumber: disusun dalam kajian ini dari peraturan pada Tabel 1.1, Rancangan Juklak Praktis, dan pustaka pada Bab 2.
