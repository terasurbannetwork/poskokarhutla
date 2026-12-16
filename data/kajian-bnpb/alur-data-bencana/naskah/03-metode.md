# BAB 3 Metode

## 3.1 Rancangan kajian

Kajian ini adalah studi kasus perbaikan proses dengan DMAIC sebagai kerangka utama. Kajian ini memadukan tiga cara kerja. Pertama, analisis data sekunder kuantitatif atas basis data kejadian bencana BNPB untuk mengukur mutu data. Kedua, analisis dokumen, yaitu prosedur sistematis untuk menelaah dan menilai isi dokumen tertulis (Bowen, 2009), atas peraturan dan rancangan standar data BNPB. Ketiga, pemetaan proses atas alur data dari kabar pertama sampai DIBI. Gambar 3.1 memperlihatkan pertanyaan, alat, dan keluaran setiap tahap, beserta kerangka pendamping yang dipakai di seluruh tahap.

![Gambar 3.1. Kerangka kajian: DMAIC beserta alat dan kerangka pendamping](gbr/kerangka.png)

Sumber: disusun dalam kajian ini dari ISO 13053-1:2011, Womack dan Jones (1996), dan Imai (1986).

## 3.2 Tahap dan alat

Tabel 3.1. Tahap DMAIC, alat, dan bahan

| Tahap | Pertanyaan | Alat | Bahan | Keluaran |
| --- | --- | --- | --- | --- |
| Define | Siapa pemakai data dan mutu apa yang dibutuhkan? | Model DIKW, SIPOC, suara pemakai, kebutuhan mutu kritis | Peraturan, keluhan pengguna data, peta pelaku | Pernyataan masalah dan kebutuhan mutu |
| Measure | Seberapa telat, tidak baku, bolong, dan tidak terlacak data hari ini? | Enam dimensi mutu data, keterlacakan, Pareto | DIBI, logbook Pusdalops, rekap Koordalops, rekonsiliasi Dalops dan DIBI | Angka dasar mutu data |
| Analyze | Mengapa masalah terus terjadi? | Peta alur nilai, muda-mura-muri, diagram tulang ikan, 5 Why, analisis kesenjangan | Hasil Measure, peraturan, praktik baik | Akar sebab dan kesenjangan |
| Improve | Apa perubahannya? | ECRS, prinsip Lean, rancangan alur baru, kegunaan menurut ISO 9241-11 | Rancangan Juklak Praktis, inventaris modul sistem | Tiga solusi dan rancangan pengalaman petugas |
| Control | Bagaimana mutu dijaga? | Indikator, bagan kendali, PDCA | Angka dasar Measure | Indikator, target, pemilik, peta jalan |

Sumber: disusun dalam kajian ini.

## 3.3 Sumber data

Tabel 3.2. Sumber data yang dianalisis

| Sumber | Isi | Periode | Ukuran |
| --- | --- | --- | ---: |
| DIBI, antarmuka data publik | Baris kejadian per tanggal, kabupaten/kota, dan jenis, beserta waktu pembuatan baris | 2025 sampai 11 Desember 2026 | 13.369 baris |
| DIBI, antarmuka data publik | Mutu isian per tahun | 2018 sampai 2026 | 45.194 baris |
| Logbook Pusdalops | Kejadian beserta tanggal kejadian, tanggal pertama dan terakhir dicatat, dan jumlah laporan | 2011 sampai 1 November 2026 | 56.685 kejadian |
| Logbook Pusdalops harian | Baris laporan harian beserta sumber instansi | 1 Januari sampai 29 Oktober 2026 | 9.459 baris |
| Rekap Koordalops | Kejadian beserta tanggal mulai, tanggal terlihat, dan tanggal surut atau selesai | 1 Januari sampai 11 November 2026 | 2.346 kejadian |
| Rekonsiliasi Dalops dan DIBI | Pasangan kejadian per hari, kabupaten/kota, dan jenis dengan jendela tiga hari | 2013 sampai November 2026 | 50.006 kejadian Dalops dan 47.178 kejadian DIBI |
| Layar Dalops | Kejadian berstatus berlangsung tanpa laporan selesai | 11 November 2026 | 103 kejadian |
| Titik panas satelit | Titik panas NASA FIRMS (MODIS dan VIIRS) per provinsi per bulan, lokasi unik per hari, tanpa sumber panas tetap, diolah sistem Centurisk97 | 1 Januari sampai 27 Oktober 2026 | 1.367.233 titik |
| Dokumen | Peraturan, telaah Juklak 7/2023, Rancangan Juklak Praktis dan buku praktisnya, inventaris modul sistem Centurisk97 | 2007 sampai 2026 | Daftar Pustaka |

Sumber: disusun dalam kajian ini.

Semua data diolah tanpa nama orang. Kolom nama petugas penginput di logbook tidak dipakai.

## 3.4 Cara mengukur keterlambatan entri DIBI

Selama ini jeda entri DIBI hanya diasumsikan, misalnya "sekitar 14 hari", karena tabel publik DIBI tidak menampilkan tanggal entri. Kajian ini menemukan bahwa antarmuka data DIBI menyimpan kolom waktu pembuatan baris yang dapat dibaca lewat ekspresi hitung. Jeda entri dihitung sebagai selisih hari kalender antara tanggal pembuatan baris dan tanggal kejadian.

Empat hal perlu diperhatikan dalam membaca angka ini:

1. **Hanya bermakna sejak 2025.** Semua baris kejadian 2024 ke bawah dibuat pada Februari dan Mei 2025 karena pemindahan data massal, sehingga jedanya tidak mencerminkan entri sebenarnya.
2. **Kolom tanggal kejadian memang tanggal kejadian.** Jam pada kolom itu berpuncak pukul 12.00 sampai 17.00 WIB, pola khas waktu kejadian, sedangkan jam pembuatan baris berpuncak pukul 08.00 sampai 09.00 WIB, pola khas jam kerja entri.
3. **Zona waktu hampir tidak menggeser hari.** Waktu pembuatan baris tersimpan tanpa zona dan tampaknya dalam UTC. Kurang dari 1 persen baris dibuat pada pukul 00.00 sampai 07.00 WIB, sehingga pergeseran tanggal akibat zona waktu dapat diabaikan.
4. **Bulan terakhir tampak lebih baik dari sebenarnya.** Kejadian bulan Desember 2026 yang akan dientri terlambat belum masuk saat data ditarik. Karena itu Desember 2026 tidak dimasukkan ke grafik bulanan.

Jeda ini mengukur entri pertama saja. Perubahan angka sesudah entri pertama tidak terlihat, sehingga angka ini adalah batas bawah keterlambatan data yang lengkap. Ambang yang dilaporkan adalah hari yang sama, lebih dari 1 hari, lebih dari 3 hari, 5 hari atau lebih, lebih dari 7 hari, dan lebih dari 30 hari. Ambang 5 hari dipakai untuk menguji langsung kesan pengguna data bahwa kejadian pada tanggal tertentu kerap baru tercatat lima hari kemudian.

## 3.5 Definisi indikator

Tabel 3.3. Definisi indikator mutu data

| Dimensi | Indikator | Cara menghitung |
| --- | --- | --- |
| Ketepatan waktu | Jeda entri DIBI | Tanggal pembuatan baris dikurangi tanggal kejadian; dilaporkan median, persentil ke-90, dan persen per ambang |
| Ketepatan waktu | Jeda logbook | Tanggal pertama dicatat dikurangi tanggal kejadian |
| Kelengkapan | Baris tanpa dampak | Baris DIBI yang ketiga belas isian dampaknya bernilai nol, yaitu korban meninggal, hilang, luka, menderita, mengungsi, rumah rusak berat, sedang, ringan, terendam, serta fasilitas pendidikan, kantor, jembatan, dan fasilitas umum rusak |
| Kelengkapan | Kosong dibedakan dari nol | Jumlah isian dampak DIBI yang bernilai kosong |
| Keabsahan | Label jenis bencana | Jumlah nilai berbeda pada kolom jenis bencana DIBI sejak 2020 |
| Keunikan | Jumlah kejadian pecahan | Baris DIBI dengan jumlah kejadian bukan bilangan bulat |
| Konsistensi | Cakupan silang | Persen kejadian Dalops yang punya pasangan di DIBI, dan sebaliknya |
| Konsistensi | Angka sama | Persen pasangan kejadian dengan angka korban atau rumah yang sama |
| Keterlacakan | Sekali lapor | Persen kejadian logbook yang hanya dilaporkan satu kali |
| Keterlacakan | Tidak pernah selesai | Persen kejadian Koordalops tanpa tanggal surut, padam, atau selesai |
| Keterlacakan | Kanal tercatat | Baris logbook yang sumbernya menyebut WhatsApp, media sosial, atau berita |
| Mewakili wilayah | Porsi baris lawan porsi titik panas | Porsi baris kebakaran hutan dan lahan DIBI tiap provinsi dibandingkan porsi titik panas satelitnya pada periode yang sama, serta jumlah titik panas per satu baris DIBI |

Sumber: disusun dalam kajian ini.

## 3.6 Keterbatasan metode

Kajian ini memakai data sekunder dan dokumen. Beban kerja petugas Pusdalops dan BPBD belum diukur lewat survei atau wawancara, sehingga sebagian akar sebab pada tahap Analyze masih berupa dugaan dan ditandai sebagai dugaan. Antarmuka data DIBI yang dipakai adalah antarmuka publik, bukan salinan resmi basis data. Rekap Koordalops hanya tersedia untuk 2026. Rekonsiliasi Dalops dan DIBI memakai jendela tiga hari, sehingga dua kejadian berbeda yang berdekatan dapat terhitung sebagai satu pasangan. Titik panas satelit bukan kejadian: satu kebakaran besar menghasilkan ribuan titik, sedangkan kebakaran kecil sering tidak terekam. Karena itu perbandingan baris DIBI dengan titik panas hanya dipakai untuk melihat arah dan besar selisih antarprovinsi, bukan untuk menghitung jumlah kebakaran yang seharusnya tercatat. Arsip gugus api per tahun belum tersedia di sistem sehingga belum dapat dipakai sebagai pembanding yang lebih dekat dengan kejadian.
