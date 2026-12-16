# BAB 2 Tinjauan Pustaka

Bab ini menelaah empat kelompok pustaka. Kelompok pertama menjelaskan mengapa data menjadi dasar kebijakan dan apa yang dimaksud dengan data yang bermutu. Kelompok kedua merangkum masalah data kejadian bencana yang sudah dikenali di dunia dan cara lembaga internasional menjawabnya. Kelompok ketiga memuat tata kelola data kebencanaan di Indonesia. Kelompok keempat menjelaskan kerangka perbaikan proses yang dipakai kajian ini, termasuk pengalaman petugas sebagai pengguna sistem.

## 2.1 Data sebagai dasar keputusan: model DIKW

Ackoff (1989) menguraikan hierarki dari data ke informasi, pengetahuan, pemahaman, dan kebijaksanaan. Data adalah simbol hasil pengamatan atas sifat objek atau peristiwa. Informasi adalah data yang sudah diolah sehingga menjawab pertanyaan siapa, apa, di mana, kapan, dan berapa. Pengetahuan menjawab bagaimana pola dan hubungannya, sedangkan kebijaksanaan menjawab apa yang sebaiknya dilakukan dan mengapa. Ackoff menekankan bahwa perbedaan data dan informasi bersifat fungsional, bukan struktural: angka yang sama menjadi informasi ketika menjawab pertanyaan pemakainya. Bentuk piramida yang kini lazim muncul belakangan dan menyederhanakan lima lapis Ackoff menjadi empat.

Rowley (2007) menelaah cara buku teks sistem informasi dan manajemen pengetahuan merumuskan DIKW. Hasilnya, sebagian besar buku teks membahas data, informasi, dan pengetahuan, tetapi jarang membahas kebijaksanaan. Frické (2009) mengkritik hierarki ini sebagai tidak kokoh secara logika, terutama anggapan bahwa pengetahuan lahir lurus dari data yang belum ditafsirkan.

Kritik Frické menentukan cara kajian ini memakai DIKW. Kajian ini tidak mengklaim bahwa memperbaiki data otomatis menghasilkan kebijakan yang baik. Kajian ini memakai DIKW sebagai alat berpikir untuk menemukan titik hambatan antarlapis, yaitu titik ketika data kejadian gagal menjadi informasi yang andal dan titik ketika informasi gagal menjadi pengetahuan yang bisa dipakai pimpinan. Syaratnya tetap satu: tanpa data yang baik di lapis bawah, lapis di atasnya tidak punya pijakan.

## 2.2 Dimensi mutu data

Wang dan Strong (1996) meneliti cara konsumen data menilai mutu dan menemukan bahwa pandangan mereka jauh lebih luas daripada akurasi. Mereka mengelompokkan mutu data ke dalam empat kategori. Kategori intrinsik memuat akurasi, objektivitas, keterpercayaan, dan reputasi. Kategori kontekstual memuat nilai tambah, relevansi, ketepatan waktu, kelengkapan, dan jumlah data yang memadai. Kategori representasional memuat kemudahan ditafsirkan, kemudahan dipahami, konsistensi penyajian, dan keringkasan. Kategori aksesibilitas memuat kemudahan diakses dan keamanan akses.

Praktisi tata kelola data merumuskan dimensi yang lebih mudah diukur. Kerangka mutu data pemerintah Inggris, yang mengikuti DAMA UK, memakai enam dimensi: akurasi, kelengkapan, keunikan, konsistensi, ketepatan waktu, dan keabsahan (Government Data Quality Hub, 2021). ISO/IEC 25012:2008 menetapkan model mutu data dengan lima belas karakteristik yang dilihat dari dua sudut, yaitu yang melekat pada data dan yang bergantung pada sistem.

Kajian ini memakai enam dimensi praktisi karena masing-masing dapat diukur dari data BNPB yang tersedia. Tabel 2.1 menjelaskan arti tiap dimensi untuk data kejadian bencana.

Tabel 2.1. Enam dimensi mutu data dan artinya untuk data kejadian bencana

| Dimensi | Arti umum | Arti untuk data kejadian bencana | Contoh ukuran |
| --- | --- | --- | --- |
| Ketepatan waktu | Data tersedia saat dibutuhkan | Kejadian tercatat pada hari yang sama atau sesudah kejadian diketahui | Jeda hari dari kejadian sampai entri |
| Kelengkapan | Isian wajib terisi | Isian inti terisi, dan isian yang belum didata dibedakan dari nol | Persen isian inti terisi |
| Keunikan | Satu entitas tercatat sekali | Satu kejadian punya satu nomor dan tidak tercatat ganda | Persen kejadian bernomor induk |
| Konsistensi | Nilai sama di semua tempat | Angka sama di laporan harian, layar Dalops, dan DIBI | Persen pasangan kejadian dengan angka sama |
| Keabsahan | Nilai patuh aturan dan format | Jenis bencana memakai kode baku, wilayah memakai kode resmi | Jumlah label jenis bencana yang dipakai |
| Akurasi | Nilai mendekati kenyataan | Angka korban dan rumah sesuai hasil pendataan lapangan | Selisih terhadap verifikasi walidata |

Sumber: diolah dari Wang dan Strong (1996), Government Data Quality Hub (2021), dan ISO/IEC 25012:2008.

Kajian ini menambahkan satu dimensi yang tidak menonjol di pustaka umum tetapi penting bagi kebencanaan, yaitu keterlacakan: setiap kejadian punya status yang jelas dari kabar pertama sampai dinyatakan selesai. Kejadian bencana berlangsung berhari-hari dan angkanya berubah, sehingga data yang benar pada hari pertama bisa menyesatkan pada hari kesepuluh apabila tidak dimutakhirkan.

## 2.3 Masalah data kejadian bencana di dunia

Masalah data kejadian bencana bukan khas Indonesia. Jones, Guha-Sapir, dan Tubeuf (2022) menelaah EM-DAT, basis data kejadian bencana internasional, untuk periode 1990 sampai 2020. Isian biaya rekonstruksi kosong pada 96,2 persen kejadian, kerugian yang diasuransikan kosong pada 88,1 persen, dan total kerugian ekonomi kosong pada 41,5 persen, sedangkan jumlah korban meninggal kosong pada 1,3 persen. Kekosongan itu tidak acak, tetapi bergantung pada jenis bencana dan tingkat pendapatan negara. Dari dua puluh studi yang paling banyak mengutip EM-DAT, delapan tidak menyinggung data yang hilang, dan separuhnya menanganinya seadanya, misalnya dengan mengisi nol. Pelajarannya langsung berlaku bagi BNPB: isian kosong yang diperlakukan sebagai nol membuat kejadian tampak tanpa dampak.

Huggel dkk. (2015) membandingkan tiga basis data untuk Peru, yaitu EM-DAT, DesInventar, dan basis data nasional SINPAD. Jumlah kejadian, korban, dan kerugian berbeda besar antarbasis data untuk wilayah dan periode yang sama, dan penulis meminta kriteria pelaporan yang lebih baku. EM-DAT sendiri mengakui keterbatasannya, antara lain jumlah sumber yang terbatas, mutu data sebelum 2000 yang lebih rendah, dan korban kekeringan yang sering terlewat (CRED, tanpa tahun).

Gall, Borden, dan Cutter (2009) menelaah empat basis data kerugian bencana yang banyak dipakai, termasuk EM-DAT, dan menemukan enam bias yang sering tidak disadari pemakainya, yaitu bias jenis ancaman, bias waktu, bias ambang, bias cara menghitung, bias geografis, dan bias sistemik. Bias geografis paling relevan bagi kajian ini. Angka kejadian dari satu basis data tidak dapat langsung dibandingkan antarwilayah, karena kemampuan dan kebiasaan mencatat tiap wilayah berbeda. Wilayah yang rajin mencatat tampak lebih sering dilanda bencana, sedangkan wilayah yang jarang mencatat tampak tenang. Karena itu, perbandingan antarwilayah membutuhkan pembanding yang tidak bergantung pada pelapor, misalnya pengamatan satelit.

UNDP (2013) membandingkan basis data kerugian bencana tingkat negara dan kawasan dari sisi isi, jaminan mutu, aksesibilitas, dan pemakaiannya. Banyak basis data nasional, termasuk DIBI, berakar pada metodologi DesInventar yang dikenalkan UNDP. Metodologi ini mencatat kejadian kecil yang berulang, yang disebut UNDRR sebagai risiko ekstensif, dan yang sering tidak masuk basis data internasional karena berada di bawah ambang pencatatannya. Untuk memantau Kerangka Sendai, UNDRR (2017) menerbitkan panduan teknis yang mendefinisikan 38 indikator global beserta metodologi dan kebutuhan datanya. Pemantauan itu berjalan lewat Sendai Framework Monitor sejak 2018 dan bergantung sepenuhnya pada mutu basis data nasional.

## 2.4 Identitas dan definisi kejadian

Lembaga internasional menjawab masalah pencatatan ganda dan definisi yang berbeda dengan dua alat: nomor identitas kejadian dan klasifikasi jenis ancaman yang baku.

GLIDE adalah nomor identitas bencana yang dikelola Asian Disaster Reduction Center sejak awal 2000-an untuk menautkan catatan satu bencana di banyak situs. Susunannya terdiri atas kode jenis, tahun, nomor urut, dan kode negara, misalnya FL-2026-000123-IDN (ADRC, tanpa tahun). Sesudah GLIDE menjadi layanan atas permintaan, tautan sistematisnya ke EM-DAT terputus, dan EM-DAT harus menelusuri ulang kejadiannya pada 2025 (CRED, 2025).

WMO mengembangkan katalog kejadian cuaca, air, dan iklim ekstrem yang disebut WMO-CHE (WMO, tanpa tahun). Setiap kejadian diberi nomor unik dengan atribut waktu mulai, waktu berakhir, jenis, wilayah, tautan ke nomor lain, dan status catatan, lalu ditautkan ke basis data kerugian. Rancangan ini ditujukan khusus untuk kejadian yang lambat muncul, berantai, atau kompleks. UNDP, WMO, dan UNDRR (2022) menyatakan bersama bahwa sistem pelacakan kejadian dan kerugian harus selaras dengan Kerangka Sendai dan dapat saling bertukar data dengan katalog WMO. Untuk jenis ancaman, UNDRR dan ISC (2020) menyusun profil informasi bahaya yang memberi definisi baku setiap jenis ancaman, melanjutkan klasifikasi IRDR (2014).

Ada tiga pelajaran bagi BNPB. Pertama, satu kejadian perlu satu nomor yang dipakai semua sumber. Kedua, kejadian perlu atribut waktu mulai, waktu berakhir, dan status, sehingga jelas kapan kejadian selesai. Ketiga, kejadian berantai perlu ditautkan sebagai kejadian pemicu dan kejadian terpicu. BNPB tidak perlu merancang konsep ini dari nol karena polanya sudah tersedia.

## 2.5 Data kejadian untuk peringatan dini dan aksi dini

Pedoman WMO tentang prakiraan dan peringatan berbasis dampak mengubah pertanyaan dari "cuaca apa yang akan terjadi" menjadi "dampak apa yang akan ditimbulkan cuaca itu" (WMO, 2015). Untuk menjawabnya, lembaga peringatan membutuhkan pasangan data historis antara kejadian ancaman dan dampaknya per wilayah, serta alat pemantauan dan verifikasi berbasis dampak. Inisiatif Early Warnings for All yang diluncurkan Sekretaris Jenderal PBB pada 2022 menargetkan semua orang terlindungi sistem peringatan dini pada akhir 2027. Inisiatif ini bertumpu pada empat pilar, yaitu pengetahuan risiko bencana, pengamatan dan prakiraan, penyebaran peringatan, dan kesiapan merespons (WMO, 2023).

Pilar pertama bergantung langsung pada data kejadian. Prakiraan berbasis dampak dan aksi dini hanya dapat diuji apabila tersedia catatan kejadian yang bersih per jenis bencana dan per wilayah. Karena itu perbaikan data kejadian BNPB bukan hanya urusan pelaporan, tetapi juga prasyarat bagi peringatan dini yang menggabungkan data BMKG, PVMBG, PU SDA, dan satelit.

## 2.6 Tata kelola data kebencanaan di Indonesia

Perpres 39/2019 tentang Satu Data Indonesia mewajibkan data pemerintah memenuhi standar data, memiliki metadata, memenuhi kaidah interoperabilitas, dan memakai kode referensi atau data induk. Perpres ini membagi tiga peran. Pembina data menetapkan standar dan metadata, walidata mengumpulkan, memeriksa, dan menyajikan data, dan produsen data menghasilkan data sesuai standar. Perpres 95/2018 tentang Sistem Pemerintahan Berbasis Elektronik mengatur integrasi sistem antarinstansi, dan Permenpan RB 59/2020 mengukur kematangannya sebagai Indeks SPBE.

Di lingkungan BNPB, Perka BNPB 8/2011 menetapkan standardisasi data kebencanaan dan mencatat bahwa format pelaporan antardaerah berbeda-beda. Perka BNPB 7/2012 mengatur alur DIBI: BPBD kabupaten/kota mengentri, BPBD provinsi memverifikasi, dan BNPB menyetujui, dengan prinsip satu data satu pintu. Perban BNPB 1/2023 tentang Satu Data Bencana menetapkan peran walidata bencana dan, pada Pasal 8 huruf c, meminta walidata menyusun kriteria kejadian, jangka waktu pengumpulan, nomor induk setiap kejadian, dan prosedur baku. Juklak BNPB 7/2023 kemudian menetapkan standar data kejadian dan dampak bencana.

Telaah tim atas Juklak 7/2023 menilai 65 butir, yaitu 58 ketentuan yang ada dan 7 hal yang belum diatur. Hasilnya 22 butir dipertahankan, 34 disesuaikan, 2 diganti, dan 7 ditambahkan. Kata "kejadian" sendiri tidak didefinisikan, dan isian kosong belum dibedakan dari nol. Dari telaah itu tim menyusun Rancangan Juklak Praktis dan buku praktisnya pada November 2026. Rancangan ini memperkenalkan Kode Identitas Bencana per kabupaten/kota, nomor induk kejadian yang terbit otomatis, dan 12 isian inti yang wajib dilaporkan dalam 24 jam. Rancangan ini juga mengatur tiga lapis isian, tiga keadaan isian (ada nilai, nihil, belum didata), tiga status konfirmasi, tenggat pemutakhiran dan penutupan, verifikasi walidata berbasis risiko, serta saluran lapor tanpa sinyal. Rancangan ini belum ditetapkan, dan enam angka bawaannya masih menunggu keputusan pimpinan.

## 2.7 Kerangka perbaikan proses

### 2.7.1 DMAIC dan Six Sigma

Six Sigma lahir di Motorola pada pertengahan 1980-an dan dipopulerkan General Electric pada 1990-an sebagai cara mengurangi variasi dan cacat proses. DMAIC adalah siklus perbaikannya: *Define* menetapkan masalah, pelanggan, dan kebutuhan mutunya; *Measure* mengukur kondisi kini; *Analyze* mencari akar sebab; *Improve* merancang dan menguji perbaikan; dan *Control* menjaga hasilnya. ISO 13053-1:2011 membakukan kelima tahap ini dan menyatakan bahwa DMAIC berlaku juga untuk proses layanan dan transaksional, bukan hanya manufaktur.

Setiap tahap punya alat yang lazim (ASQ, tanpa tahun). SIPOC memetakan pemasok, masukan, proses, keluaran, dan pelanggan dalam satu lembar. Suara pelanggan diterjemahkan menjadi kebutuhan mutu kritis yang terukur. Diagram Pareto mengurutkan penyebab dari yang terbesar. Diagram tulang ikan mengelompokkan dugaan sebab, dan 5 Why menelusuri satu sebab sampai akarnya dengan bertanya "mengapa" berulang kali. Tahap Control memakai rencana kendali dan bagan kendali untuk melihat apakah proses tetap stabil.

### 2.7.2 Lean: alir, tarik, dan tiga jenis pemborosan

Lean berakar pada Sistem Produksi Toyota. Womack dan Jones (1996) merangkumnya dalam lima prinsip: tetapkan nilai dari sudut pandang pelanggan, petakan alur nilai, buat pekerjaan mengalir tanpa henti, kerjakan hanya yang ditarik kebutuhan pelanggan, dan kejar kesempurnaan. Ohno (1988) mengenalkan tiga jenis pemborosan. Muda adalah kerja yang tidak menambah nilai, yang dirinci menjadi tujuh jenis. Mura adalah ketidakrataan alur, dan muri adalah beban berlebih pada orang atau mesin. Ketiganya saling terkait: alur yang tidak rata membebani orang secara berlebih, dan beban berlebih menimbulkan pemborosan (Lean Enterprise Institute, tanpa tahun).

Lean juga berlaku untuk pekerjaan kantor. Bedanya, yang mengalir adalah informasi, dan informasi tidak terlihat menumpuk seperti barang di gudang (NIST MEP, tanpa tahun). Peta alur nilai membuat alur yang tidak terlihat itu tampak, dengan mencatat setiap langkah, pelaku, waktu tunggu, dan titik pemborosannya (Rother dan Shook, 1999). Tabel 2.2 menerjemahkan tujuh jenis muda ke pekerjaan data kejadian bencana.

Tabel 2.2. Tujuh jenis muda pada pekerjaan data kejadian bencana

| Jenis muda | Di pabrik | Di alur data kejadian bencana |
| --- | --- | --- |
| Proses berlebih | Mengerjakan lebih dari yang diminta | Mengetik ulang kejadian yang sama di logbook, laporan harian, dan DIBI |
| Menunggu | Mesin atau orang menganggur menunggu | Menunggu jawaban BPBD, menunggu rekap, menunggu entri DIBI |
| Cacat | Produk harus diperbaiki | Label jenis tidak baku, jumlah kejadian pecahan, angka kosong dicatat nol |
| Persediaan | Barang setengah jadi menumpuk | Kejadian berstatus berlangsung tanpa kabar dan tanpa penutupan |
| Gerakan | Gerak orang yang tidak perlu | Mencari kabar di banyak grup WhatsApp dan berkas |
| Transportasi | Memindahkan barang tanpa nilai | Meneruskan pesan dan berkas antartingkat tanpa perubahan isi |
| Produksi berlebih | Membuat lebih dari kebutuhan | Menyusun rekap serupa untuk banyak pihak dalam format berbeda |

Sumber: diolah dari Ohno (1988) dan Lean Enterprise Institute (tanpa tahun).

### 2.7.3 Kaizen dan siklus PDCA

Imai (1986) mengenalkan kaizen sebagai perbaikan kecil yang terus-menerus dan melibatkan semua orang, bukan perubahan besar sekali jalan. Alat kerjanya adalah siklus PDCA (*Plan, Do, Check, Act*) yang berakar pada siklus Shewhart dan dipopulerkan Deming: rencanakan perubahan kecil, jalankan, periksa hasilnya, lalu bakukan atau ulangi (ASQ, tanpa tahun). Kaizen cocok sebagai lapisan pengendalian sesudah DMAIC, karena standar data dan sistem baru perlu terus disetel berdasarkan hasil ukur per provinsi.

### 2.7.4 ECRS

ECRS (*Eliminate, Combine, Rearrange, Simplify*) adalah alat lazim dalam studi kerja di teknik industri untuk merancang ulang langkah kerja. Setiap langkah diuji dengan empat pertanyaan berurutan: dapatkah langkah ini dihapus, digabung dengan langkah lain, ditata ulang urutannya, atau disederhanakan. Urutan itu penting, karena langkah yang bisa dihapus tidak perlu disederhanakan.

### 2.7.5 Analisis kesenjangan

Analisis kesenjangan membandingkan kondisi kini dengan kondisi yang seharusnya, lalu menyusun tindakan untuk menutup selisihnya. Kondisi yang seharusnya dapat diambil dari peraturan, standar, atau praktik baik lembaga lain. Di Indonesia, evaluasi SPBE menurut Permenpan RB 59/2020 memakai pola yang sama dengan skala tingkat kematangan. Kajian ini memakai tiga patokan kondisi seharusnya: Perban BNPB 1/2023, Rancangan Juklak Praktis, dan praktik baik internasional pada subbab 2.3 sampai 2.5.

### 2.7.6 Lean dan Six Sigma di sektor publik dan kebencanaan

Bukti penerapan Lean di sektor publik bercampur. Radnor dan Osborne (2013) menilai banyak penerapan Lean di layanan publik hanya memakai alat teknisnya tanpa mengubah cara organisasi memandang pelanggan dan alur kerja, sehingga hasilnya tidak bertahan. Rodgers dan Antony (2019) menelaah 121 makalah Lean dan Six Sigma di sektor publik pada 2000 sampai 2017 dan menemukan penerapan yang tidak terstruktur dan sporadis. Di bidang kebencanaan, Hussain dkk. (2021) memakai peta alur nilai, SIPOC, diagram tulang ikan, dan PDCA untuk memperkuat ketahanan operasi bantuan bencana, sedangkan Mogotsi dan Saruchera (2023) menunjukkan pengaruh cara berpikir Lean pada proses respons bencana lembaga filantropi. Kedua studi itu berfokus pada logistik, bukan alur data.

Pelajarannya bagi BNPB ada tiga. Pemilik proses, yaitu Pusdalops, BPBD, dan walidata, perlu terlibat sejak tahap Define. Perbaikan perlu infrastruktur tetap berupa indikator, pemilik, dan jadwal tinjau, bukan proyek sekali jalan. Alat Lean perlu disesuaikan dengan keadaan darurat, bukan disalin dari pabrik.

## 2.8 Pengalaman petugas sebagai pengguna sistem

ISO 9241-11:2018 mendefinisikan kegunaan sebagai sejauh mana suatu produk dapat dipakai pengguna tertentu untuk mencapai tujuan tertentu secara efektif, efisien, dan memuaskan dalam konteks pemakaian tertentu. Efektif berarti tujuan tercapai dengan tepat dan lengkap, efisien berarti tenaga dan waktu yang dihabiskan sepadan, dan memuaskan berarti pengguna tidak terbebani dan mau terus memakainya. Konteks pemakaian mencakup pengguna, tugas, peralatan, dan lingkungannya.

Konteks petugas BPBD berbeda dari pegawai kantor. Mereka melapor di tengah penanganan darurat, sering dengan sinyal lemah, memakai telepon genggam, dan kepada lebih dari satu pihak. Pengalaman pengumpulan data di wilayah dengan jaringan terbatas menunjukkan bahwa formulir di telepon genggam yang tetap bekerja tanpa sinyal dan mengirim sendiri saat sinyal tersedia dapat diandalkan untuk pengumpulan data lapangan (Hartung dkk., 2010). Di sisi tata kelola, prinsip sekali lapor dalam Deklarasi Tallinn tentang pemerintahan elektronik meminta warga dan pelaku usaha cukup menyerahkan informasi satu kali, lalu instansi pemerintah memakai ulang data itu di antara mereka (Uni Eropa, 2017).

Bagi kajian ini, kedua pustaka itu memberi ukuran yang jelas: sistem pelaporan yang baik mengurangi jumlah isian dan jumlah kali lapor, tetap bekerja tanpa sinyal, dan memberi manfaat balik kepada pelapornya. Apabila melapor terasa berat, petugas akan menunda atau mengisi seadanya, dan cacat itu terbawa sampai DIBI.

## 2.9 Kerangka yang dipakai kajian ini

Tabel 2.3 merangkum kerangka yang dipakai, pertanyaan yang dijawab masing-masing, dan tempat pemakaiannya dalam kajian ini. Pustaka di atas juga memperlihatkan dua celah. Pertama, belum ada pengukuran keterlambatan entri DIBI per baris, karena selama ini jeda DIBI hanya diasumsikan. Kedua, belum ada telaah Lean atas alur data kejadian bencana di Indonesia; studi Lean kebencanaan yang ada berfokus pada logistik.

Tabel 2.3. Kerangka yang dipakai dan perannya

| Kerangka | Pertanyaan yang dijawab | Dipakai di |
| --- | --- | --- |
| DMAIC | Bagaimana urutan perbaikan dari masalah sampai pengendalian? | Seluruh kajian |
| Model DIKW | Mengapa data kejadian menentukan mutu kebijakan? | Subbab 1.1, 4.1 |
| SIPOC | Siapa pemasok, pelanggan, dan langkah alur data? | Subbab 4.1 |
| Suara pemakai dan kebutuhan mutu kritis | Mutu seperti apa yang dibutuhkan pemakai dan petugas? | Subbab 4.1 |
| Enam dimensi mutu data | Apa yang diukur? | Subbab 4.2 |
| Pareto | Di mana masalah terbesar menumpuk? | Subbab 4.2 |
| Peta alur nilai | Langkah mana yang tidak menambah nilai? | Subbab 4.3 |
| Muda, mura, muri | Pemborosan jenis apa yang terjadi? | Subbab 4.3 |
| Diagram tulang ikan dan 5 Why | Apa akar sebabnya? | Subbab 4.3 |
| Analisis kesenjangan | Seberapa jauh kondisi kini dari aturan dan praktik baik? | Subbab 4.3 |
| ECRS dan prinsip Lean | Bagaimana alur baru dirancang? | Subbab 5.1, 5.2 |
| Kegunaan menurut ISO 9241-11 | Apakah alur baru meringankan petugas? | Subbab 5.5 |
| Kaizen dan PDCA | Bagaimana hasil dijaga dan terus disetel? | Subbab 5.6 |

Sumber: disusun dalam kajian ini.
