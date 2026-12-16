# BAB 5 Pembahasan

Bab ini menjawab dua pertanyaan terakhir DMAIC. Tahap Improve merancang perubahan yang menghilangkan tiga akar sebab pada Bab 4. Tahap Control menetapkan cara menjaga hasilnya. Ketiga solusi yang diusulkan saling mengunci: standar data menetapkan aturan main, DIBI menyimpan data menurut aturan itu, dan platform menjalankan aturan itu setiap hari tanpa ketik ulang.

## 5.1 Prinsip rancangan

Rancangan perbaikan berpegang pada lima prinsip Lean (Womack dan Jones, 1996) dan dua prinsip tambahan dari pustaka pengalaman pengguna.

Tabel 5.1. Prinsip rancangan dan penerapannya

| Prinsip | Penerapan pada alur data kejadian bencana |
| --- | --- |
| Nilai ditetapkan pemakai | Ukuran keberhasilan adalah kebutuhan mutu kritis pada Tabel 4.2, bukan jumlah formulir yang terisi |
| Petakan alur nilai | Setiap langkah yang tidak menambah nilai, terutama ketik ulang, dihapus atau digabung |
| Alir | Data mengalir dari laporan pertama sampai DIBI tanpa berhenti di rekap manual |
| Tarik | Sistem menagih data ketika tenggat lewat, bukan menunggu petugas ingat melapor |
| Sempurna | Indikator ditinjau tiap triwulan dan aturan disetel lewat siklus PDCA |
| Lapor sekali | Petugas melapor satu kali, lalu logbook, laporan harian, dasbor, dan DIBI membaca data yang sama |
| Petugas sebagai pelanggan | Sistem memberi kembali rekap dan umpan balik yang berguna bagi BPBD |

Sumber: diolah dari Womack dan Jones (1996), ISO 9241-11:2018, dan Uni Eropa (2017).

## 5.2 Alur baru

Gambar 5.1 memperlihatkan alur baru. Tujuh langkah lama menjadi enam langkah baru, dan tiga kali ketik ulang hilang. Tabel 5.2 menjelaskan tindakan ECRS pada setiap langkah dan pemborosan yang hilang.

![Gambar 5.1. Alur baru data kejadian bencana](gbr/alur-baru.png)

Sumber: disusun dalam kajian ini.

Tabel 5.2. Penerapan ECRS pada alur data kejadian bencana

| Langkah lama | Tindakan ECRS | Langkah baru | Pemborosan yang hilang |
| --- | --- | --- | --- |
| Terima kabar lewat WhatsApp tanpa catatan | Tata ulang | Kabar dicatat sebagai belum dikonfirmasi, lengkap dengan kanal dan waktu diketahui | Mencari kabar di banyak grup |
| Konfirmasi ke BPBD satu per satu | Sederhanakan | BPBD mengonfirmasi lewat web atau chatbot; sistem menagih apabila 24 jam lewat | Menunggu jawaban |
| Catat di logbook | Gabung | BPBD mengisi 12 isian inti satu kali; logbook terisi dari data yang sama | Ketik ulang pertama |
| Mencocokkan kejadian antarsumber secara manual, tersembunyi di langkah 3 sampai 6 | Hapus | Sistem memberi kode identitas bencana dan nomor induk kejadian | Pencocokan dan pencatatan ganda |
| Susun laporan harian | Hapus | Laporan harian terbit otomatis dari data | Ketik ulang kedua |
| Mutakhirkan angka dengan laporan lengkap | Sederhanakan | Petugas hanya mengisi angka yang berubah; riwayatnya tersimpan | Proses berlebih |
| Entri ke DIBI | Hapus | DIBI menerima data dari platform | Ketik ulang ketiga dan menunggu |
| Nyatakan selesai, tanpa pemilik | Tata ulang | BPBD menutup dalam 30 hari; walidata menutup kejadian yang senyap | Kejadian menggantung |

Sumber: disusun dalam kajian ini.

Perubahan paling penting adalah memindahkan pemeriksaan mutu ke awal alur. Hari ini cacat seperti label tidak baku dan jumlah kejadian pecahan baru terlihat saat rekap tahunan atau konferensi pers. Pada alur baru, aturan mutu menandai cacat saat petugas mengisi, ketika memperbaikinya masih murah.

## 5.3 Solusi 1: standar data yang praktis

BNPB tidak perlu menyusun standar baru dari nol. Rancangan Juklak Praktis dan buku praktisnya, yang disusun tim pada November 2026 dari telaah Juklak 7/2023, sudah menjawab sebagian besar akar sebab pada Bab 4. Tabel 5.3 memetakan masalah ke ketentuan yang menjawabnya.

Tabel 5.3. Masalah dan ketentuan Rancangan Juklak Praktis yang menjawabnya

| Masalah | Ketentuan dalam Rancangan Juklak Praktis |
| --- | --- |
| Kejadian tidak didefinisikan | Enam kriteria kejadian bencana dan aturan batas satu kejadian per jenis |
| Tidak ada nomor bersama | Kode Identitas Bencana 16 digit per kabupaten/kota sejak laporan awal; nomor induk kejadian terbit otomatis ketika KIB pertama memenuhi kriteria; tanpa sistem, Pusdalops BNPB menerbitkannya dalam 72 jam |
| Laporan terlambat | 12 isian inti wajib dilaporkan dalam 24 jam; apabila BPBD kabupaten/kota belum melapor, BPBD provinsi atau Pusdalops BNPB membuat laporan awal |
| Kelengkapan berbeda-beda | Tiga lapis isian: inti pada laporan awal, penting pada saat *rapid assessment*, pelengkap pada pemutakhiran atau penutupan |
| Kosong dicatat nol | Tiga keadaan isian: ada nilai, nihil, dan belum didata; isian yang tetap belum didata saat penutupan menjadi tidak tersedia |
| Kabar berita dipakai tanpa periksa | Tiga status konfirmasi: belum dikonfirmasi, dikonfirmasi BPBD, dan terverifikasi walidata; angka berita dan media sosial tetap belum dikonfirmasi |
| Kejadian tidak pernah selesai | BPBD menutup paling lambat 30 hari sesudah kejadian berakhir; walidata menutup kejadian yang 30 hari tanpa perubahan dengan tanda ditutup walidata |
| Verifikasi tanpa ukuran | Walidata memeriksa kejadian intensif, kejadian berangka perkiraan atau berbeda sumber, dan sampel acak paling sedikit 10 persen |
| Petugas tanpa sinyal | Laporan boleh lewat telepon, SMS, WhatsApp, radio, atau kertas, lalu dientri oleh pihak yang ditunjuk |

Sumber: Rancangan Juklak Praktis dan buku praktisnya, November 2026.

Dua belas isian inti itu adalah kode identitas bencana, jenis dan subjenis, waktu kejadian, waktu diketahui, lokasi, kronologi singkat paling panjang 500 karakter, korban meninggal, korban hilang, pengungsi, rumah rusak, sumber data, dan pelapor. Isian waktu diketahui dan sumber data menjawab langsung masalah kanal kabar yang tidak tercatat.

Rancangan ini masih menunggu empat keputusan sebelum dapat ditetapkan. Pertama, pimpinan perlu memilih versi dasar, yaitu jalur lengkap, jalur praktis, atau gabungan keduanya. Kedua, pimpinan perlu memutuskan enam angka bawaan jalur praktis. Keenam angka itu adalah 20 persen selisih antarsumber untuk tanda beda sumber, 14 hari untuk tenggat data sektor dan pemeriksaan tiap jenjang, dan 30 hari tanpa perubahan sebelum walidata menutup. Tiga angka lainnya adalah 10 persen sampel acak verifikasi, 1 kilometer toleransi koordinat, dan 15 hari bantuan air bersih untuk proksi kekeringan. Ketiga, biro hukum perlu menelaah daya ikat standar terhadap daerah. Keempat, rancangan perlu diuji di lapangan oleh petugas BPBD sungguhan di dua provinsi uji coba yang kapasitasnya berbeda, karena uji meja yang ada baru dikerjakan penyusun.

## 5.4 Solusi 2: penyesuaian DIBI

DIBI tetap menjadi basis data resmi kejadian bencana. Yang berubah adalah struktur isiannya dan cara data masuk. Tabel 5.4 merinci sebelas perubahan.

Tabel 5.4. Usulan penyesuaian DIBI

| Perubahan | Isi | Kebutuhan mutu | Fase |
| --- | --- | --- | --- |
| Kamus kode jenis | Satukan 35 label ke kode jenis dan subjenis baku; tolak label di luar kamus | Baku | 1 |
| Keadaan isian | Setiap isian dampak boleh bertanda belum didata, nihil, atau ada nilai | Lengkap | 1 |
| Kolom waktu | Waktu kejadian, waktu diketahui, waktu entri, dan waktu pemutakhiran terakhir | Tepat waktu | 1 |
| Kolom sumber | Kanal kabar dan sumber data | Terlacak | 1 |
| Penanda di bawah kriteria | Baris yang tidak memenuhi kriteria tersimpan dengan tanda, dan tidak masuk angka resmi | Baku | 1 |
| Kolom identitas | Kode identitas bencana, nomor induk kejadian, dan tautan kejadian pemicu dan terpicu | Unik | 2 |
| Kolom status | Status konfirmasi, status kejadian, tanggal berakhir, dan pihak yang menutup | Terlacak | 2 |
| Riwayat pemutakhiran | Perubahan angka disimpan berurutan, tidak ditimpa | Konsisten | 2 |
| Tanpa jumlah pecahan | Satu kejadian lintas kabupaten memakai satu nomor induk dan satu baris per KIB | Unik | 2 |
| Terima dari platform | DIBI menerima data lewat antarmuka data, tanpa ketik ulang | Konsisten | 2 |
| Tanda kelengkapan per daerah | Setiap penyajian DIBI per daerah memuat tanda kelengkapan pelaporan dari pembanding independen; peringkat daerah tidak terbit tanpa tanda itu | Mewakili wilayah | 1 |

Sumber: disusun dalam kajian ini.

Data lama tidak ditulis ulang. Baris 2018 sampai 2026 dipetakan ke kamus kode jenis dengan tetap menyimpan label aslinya, dan baris tanpa dampak diberi tanda bahwa kosong dan nol belum dapat dibedakan. Cara ini menjaga deret waktu lama tetap dapat dibaca tanpa menyamarkan kekurangannya. Di sisi keterbukaan, DIBI sebaiknya menampilkan tanggal entri setiap baris, supaya pemakai dapat menilai sendiri ketepatan waktunya.

## 5.5 Solusi 3: platform data satu pintu

Platform satu pintu menjalankan standar dan mengisi DIBI setiap hari. Platform ini tidak dibangun dari nol. Sebagian besar modulnya sudah berjalan atau sudah dibangun di sistem Centurisk97, termasuk layar Dalops yang hari ini masih berantakan dan perlu dirapikan menjadi satu layar pemantauan. Gambar 5.2 memperlihatkan arsitekturnya dalam lima lapis, yaitu kumpulkan, kelola dan periksa, lacak, sajikan, dan bagikan, ditambah lapis data sekunder. Warna setiap modul menunjukkan statusnya.

Modul yang perlu dibangun terutama ada di lapis periksa, lacak, dan bagikan: aturan mutu saat entri, verifikasi walidata, tagih otomatis, penutupan walidata, kartu kendali mutu, sambungan ke DIBI, metadata Satu Data Indonesia, dan antarmuka data untuk K/L. Modul lapis kumpulkan sudah dibangun tetapi belum dipakai BPBD secara luas.

![Gambar 5.2. Arsitektur platform data kejadian bencana satu pintu](gbr/arsitektur.png)

Sumber: disusun dalam kajian ini dari inventaris modul sistem Centurisk97 per Desember 2026.

### 5.5.1 Peran setiap pihak

Platform membagi kerja menurut peran, dan setiap pihak hanya melihat dan mengubah data sesuai kewenangannya. Akun BPBD hanya melihat wilayahnya sendiri.

Tabel 5.5. Peran setiap pihak di platform

| Pihak | Yang dikerjakan di platform | Yang didapat |
| --- | --- | --- |
| Petugas lapangan dan tim reaksi cepat | Melapor dari telepon genggam, dengan foto bergeotag, juga tanpa sinyal | Tanda terima dan nomor laporan |
| BPBD kabupaten/kota | Membuat, membaca, mengubah, dan menutup data kejadian daerahnya; mengisi data lanjutan per rumah, pengungsi, dan korban | Dasbor daerah, rekap siap pakai untuk kepala daerah, dan unduhan |
| BPBD provinsi | Memeriksa dan mengonfirmasi laporan kabupaten/kota, menautkan KIB dalam provinsi, membuat laporan awal apabila kabupaten/kota belum melapor dalam 24 jam | Pantauan seluruh kabupaten/kota di provinsinya |
| Piket Pusdalops BNPB | Mencatat kabar masuk, menagih BPBD, menautkan kejadian lintas provinsi | Satu layar pemantauan nasional |
| Walidata bencana | Memverifikasi berbasis risiko, menutup kejadian yang senyap, menerbitkan ke DIBI | Kartu kendali mutu per provinsi |
| Pimpinan dan kedeputian | Membaca dasbor dan laporan | Angka dari satu sumber |
| K/L teknis | Berbagi data ancaman lewat antarmuka data | Data kejadian dan dampak yang sudah diverifikasi |

Sumber: disusun dalam kajian ini dari Perka BNPB 7/2012, Perban BNPB 1/2023, dan Rancangan Juklak Praktis.

### 5.5.2 Siklus status kejadian

Setiap kejadian melewati lima status, dari kabar masuk sampai terverifikasi, seperti pada Gambar 5.3. Setiap status punya pemilik dan tenggat. Tiga alarm menjaga agar tidak ada kejadian yang menggantung: alarm 24 jam untuk kabar yang belum dikonfirmasi, alarm senyap untuk kejadian berlangsung tanpa pemutakhiran dalam jangka yang ditetapkan walidata, dan alarm 30 hari untuk kejadian yang angkanya tidak berubah dan belum ditutup BPBD.

![Gambar 5.3. Siklus status kejadian bencana beserta tenggat dan alarmnya](gbr/siklus.png)

Sumber: disusun dalam kajian ini dari Rancangan Juklak Praktis.

Siklus ini menjawab langsung 103 kejadian menggantung di layar Dalops. Pada alur lama, kejadian itu hilang dari layar sesudah 14 sampai 30 hari tanpa kabar. Pada alur baru, kejadian yang senyap memicu tagihan kepada BPBD, dan apabila tetap senyap, walidata menutupnya dengan tanda yang jelas. Pemakai data selalu tahu apakah sebuah kejadian selesai karena dinyatakan selesai atau ditutup karena tidak ada kabar.

### 5.5.3 Pengalaman petugas

Perbaikan data di hulu adalah perbaikan kerja petugas di hulu. Gambar 5.4 membandingkan pengalaman petugas hari ini dan sesudah perbaikan pada tujuh tahap kerja.

![Gambar 5.4. Pengalaman petugas BPBD hari ini dan sesudah perbaikan](gbr/ux.png)

Sumber: disusun dalam kajian ini.

Setiap perubahan pengalaman petugas menjawab satu kebutuhan mutu kritis. Tabel 5.6 memetakannya ke tiga unsur kegunaan menurut ISO 9241-11:2018.

Tabel 5.6. Perubahan pengalaman petugas, unsur kegunaan, dan kebutuhan mutu yang dijawab

| Perubahan | Unsur kegunaan | Kebutuhan mutu yang dijawab |
| --- | --- | --- |
| Satu pintu lapor lewat web atau chatbot WhatsApp | Efisien | Mudah dilaporkan, konsisten |
| Laporan awal cukup 12 isian inti, sisanya bertahap | Efisien | Tepat waktu |
| Pilihan belum didata untuk setiap isian angka | Efektif | Lengkap |
| Lokasi dipilih dari daftar atau titik GPS, kode wilayah terisi otomatis | Efektif | Baku |
| Laporan tersimpan di telepon genggam dan terkirim sendiri saat ada sinyal | Efektif | Tepat waktu |
| Pemutakhiran hanya untuk angka yang berubah | Efisien | Terlacak |
| Tanda mutu dan tagihan tampil di dasbor BPBD | Memuaskan | Lengkap, terlacak |
| Dasbor dan rekap daerah dari data yang sama | Memuaskan | Konsisten |

Sumber: disusun dalam kajian ini dari ISO 9241-11:2018 dan Tabel 4.2.

Pengalaman petugas perlu diukur, bukan diasumsikan. Uji coba di dua provinsi sebaiknya mengukur waktu mengisi laporan awal, jumlah kali melapor untuk satu kejadian, persen laporan yang terkirim dari keadaan tanpa sinyal, dan kepuasan petugas lewat survei singkat. Survei yang sama mengukur beban muri yang belum terukur dalam kajian ini.

### 5.5.4 Data sekunder K/L untuk peringatan dini dan aksi dini

Selain data primer dari BPBD, platform menarik data sekunder dari K/L: prakiraan dan peringatan BMKG, status gunung api PVMBG, tinggi muka air sungai SIHKA dari Ditjen Sumber Daya Air Kementerian PU, titik panas dan genangan dari satelit, kelas bahaya InaRISK, dan penduduk dari BPS. Data ini punya tiga kegunaan:

1. **Menandai kejadian yang mungkin belum dilaporkan.** Apabila ada peringatan banjir, kenaikan muka air sungai, atau gugus titik panas di suatu kabupaten tanpa laporan BPBD, sistem menagih BPBD setempat. Data yang sama mengukur kelengkapan pelaporan tiap daerah, sehingga daerah yang jarang melapor tidak lagi tampak paling tenang. Untuk kebakaran hutan dan lahan pembandingnya gugus api satelit, untuk banjir genangan satelit dan peringatan BMKG.
2. **Peringatan berbasis dampak.** Platform menghitung penduduk dan fasilitas di area peringatan, sehingga peringatan berbicara tentang dampak, bukan hanya cuaca (WMO, 2015).
3. **Aksi dini.** Pimpinan dapat menyiagakan logistik dan personel sebelum kejadian berdasarkan pemicu yang disepakati.

Kegunaan kedua dan ketiga bergantung pada solusi 1 dan 2. Ambang peringatan berbasis dampak hanya dapat diuji apabila tersedia pasangan kejadian dan dampak yang bersih per jenis bencana dan per wilayah. Selama data kejadian masih bolong dan tidak baku, peringatan berbasis dampak tetap berstatus hipotesis. Status resmi tetap milik lembaga berwenang, yaitu BMKG untuk cuaca dan gempa bumi dan PVMBG untuk gunung api. Platform meneruskan status itu apa adanya dan memisahkannya dari perkiraan model. Hari ini sebagian data K/L ditarik dari halaman publik tanpa perjanjian, sehingga BNPB perlu perjanjian berbagi data dengan BMKG, PVMBG, dan Kementerian PU agar alirannya andal dan sah.

## 5.6 Control: menjaga hasil

### 5.6.1 Indikator dan target

Tabel 5.7 menetapkan indikator, angka dasar, dan usulan target. Target ini adalah usulan kajian dan perlu disepakati dengan pemilik proses sebelum uji coba.

Tabel 5.7. Indikator, angka dasar, dan usulan target

| Indikator | Angka dasar | Target akhir fase 2 | Target akhir fase 3 | Pemilik |
| --- | ---: | ---: | ---: | --- |
| Baris DIBI masuk 5 hari atau lebih | 7,8% | 3% | 1% | Walidata |
| Laporan awal 12 isian inti dalam 24 jam | belum terukur | 80% | 95% | BPBD |
| Kejadian bernomor induk | belum ada | 90% | 100% | Pusdalops BNPB |
| Label jenis di luar kode baku pada data baru | 35 label | 0 | 0 | Walidata |
| Isian dampak yang dapat bertanda belum didata | 0 dari 13 | 13 dari 13 | 13 dari 13 | Walidata |
| Kejadian dengan kanal kabar tercatat | 0% | 90% | 100% | Pusdalops BNPB |
| Kejadian Dalops yang ada di DIBI | 74,4% | 95% | 100% | Walidata |
| Kejadian tidak pernah dinyatakan selesai | 60,6% | 20% | 5% | BPBD dan walidata |
| Kejadian menggantung tanpa tagihan | 103 | 0 | 0 | Pusdalops BNPB |
| Kali melapor per kejadian untuk satu petugas | belum terukur | 1 | 1 | BPBD |
| Gugus api satelit besar yang punya catatan kejadian di DIBI | belum terukur | 70% | 90% | Walidata dan BPBD |

Sumber: angka dasar dari Tabel 4.10; target disusun dalam kajian ini.

### 5.6.2 Kartu kendali dan siklus PDCA

Walidata menerbitkan kartu kendali bulanan per provinsi berisi indikator pada Tabel 5.7. Kartu ini memakai bagan kendali: provinsi yang indikatornya keluar dari batas kendali tiga bulan berturut-turut masuk daftar perbaikan triwulan berikutnya. Perbaikan berjalan dengan siklus PDCA, seperti pada Tabel 5.8.

Tabel 5.8. Siklus PDCA triwulanan

| Langkah | Isi | Pelaku |
| --- | --- | --- |
| Rencanakan | Pilih satu sampai tiga indikator terburuk dan provinsinya; tetapkan satu perubahan kecil | Walidata bersama BPBD provinsi |
| Jalankan | Terapkan perubahan di provinsi terpilih selama satu triwulan | BPBD provinsi dan kabupaten/kota |
| Periksa | Bandingkan indikator sebelum dan sesudah pada kartu kendali | Walidata |
| Tindaklanjuti | Bakukan perubahan yang berhasil ke seluruh provinsi, atau ulangi dengan perubahan lain | Walidata dan Pusdalops BNPB |

Sumber: diolah dari ASQ (tanpa tahun) dan Imai (1986).

### 5.6.3 Peta jalan

Gambar 5.5 menyusun ketiga solusi dalam tiga fase selama 18 bulan. Fase 1 menetapkan standar dan mengukur angka dasar. Fase 2 menyatukan alur lewat uji coba di dua provinsi, lalu memperluas dasbor BPBD ke semua provinsi. Fase 3 memperluas platform ke seluruh kabupaten/kota dan menyambungkan DIBI serta data K/L. Durasi tiap fase adalah usulan.

![Gambar 5.5. Peta jalan perbaikan data kejadian bencana](gbr/peta-jalan.png)

Sumber: disusun dalam kajian ini.

## 5.7 Risiko dan mitigasi

Tabel 5.9. Risiko pelaksanaan dan mitigasinya

| Risiko | Mitigasi |
| --- | --- |
| BPBD enggan memakai platform karena terasa sebagai beban tambahan | Platform memberi kembali dasbor dan rekap daerah; chatbot WhatsApp memakai saluran yang sudah biasa dipakai; masa peralihan dibatasi |
| Sinyal buruk di wilayah terpencil | Laporan tersimpan di telepon genggam; saluran telepon, SMS, dan radio tetap sah; BPBD provinsi membuat laporan awal apabila 24 jam lewat |
| Petugas di kabupaten/kota sedikit | Laporan awal cukup 12 isian; isian lain bertahap sesuai tenggatnya |
| Data K/L terputus atau tanpa izin | Perjanjian berbagi data; sumber yang terputus tampil sebagai tidak tersedia, tidak pernah sebagai nol |
| Data pribadi korban dan pengungsi bocor | Hak akses per peran sesuai UU 27/2022; data pribadi tidak tampil di halaman publik |
| Perbaikan berhenti sebagai proyek sekali jalan | Pemilik proses, kartu kendali bulanan, dan siklus PDCA triwulanan |
| Perubahan DIBI memutus deret waktu lama | Data lama diberi penanda dan dipetakan, tidak ditimpa |
| Standar belum ditetapkan saat uji coba dimulai | Uji coba memakai Rancangan Juklak Praktis dengan label rancangan, lalu hasilnya menjadi bahan penetapan |

Sumber: disusun dalam kajian ini.

## 5.8 Perbandingan dengan pustaka

Temuan kajian ini sejalan dengan pustaka internasional. Isian kosong yang tercatat sebagai nol di DIBI sama dengan masalah yang ditemukan Jones dkk. (2022) di EM-DAT, dan perbedaan angka antara Dalops, laporan harian, dan DIBI sama polanya dengan perbedaan antarbasis data yang ditemukan Huggel dkk. (2015) di Peru. Rancangan nomor induk kejadian, waktu mulai dan berakhir, serta status kejadian mengikuti pola katalog kejadian WMO-CHE, sehingga data BNPB kelak lebih mudah dipadankan dengan katalog internasional. Peringatan Radnor dan Osborne (2013) bahwa Lean di sektor publik sering berhenti sebagai alat menjadi alasan kajian ini menempatkan pemilik proses, kartu kendali, dan PDCA sebagai bagian dari solusi, bukan pelengkap.
