# BAB 1 Kabar Datang Lebih Dulu daripada Laporan

## 1.1 Jam-jam pertama sesudah bencana

Kabar paling awal tentang bencana hampir selalu datang dari warga, media lokal, dan portal berita, bukan dari laporan resmi. Pada jam-jam pertama sesudah banjir, longsor, gempa, atau kebakaran, warga mengunggah foto dan video, sedangkan laporan BPBD ke Pusdalops BNPB biasanya baru tiba sesudah petugas turun ke lokasi dan mengumpulkan data. Akibatnya, BNPB kadang mengetahui kejadian dari pemberitaan, bukan dari sistemnya sendiri.

## 1.2 Yang sudah dibuktikan di tempat lain

Pemantauan media sosial untuk bencana sudah lama diteliti dan dipakai. Penelitian tentang gempa di Jepang menunjukkan bahwa unggahan di Twitter dapat menandai gempa lebih cepat daripada pengumuman resmi pada sebagian kasus. Lembaga kemanusiaan memakai alat penggolongan otomatis untuk memilah unggahan darurat dalam jumlah besar. Di Indonesia, PetaBencana.id memetakan laporan banjir dari warga yang melapor lewat media sosial dan aplikasi pesan.

## 1.3 Yang sudah dimiliki BNPB

Sistem Centurisk97 sudah punya sebagian besar bahannya. Pipeline berita karhutla menghimpun 3.987 artikel dari 1.108 sumber dalam 120 hari terakhir. Penarik TikTok mengambil keterangan video bertagar karhutla lewat peramban tanpa login. Sistem juga menentukan wilayah dari teks, mencocokkan laporan dengan Buku Besar Kejadian, dan mengirim pesan lewat bot WhatsApp yang berjalan di Mac mini kantor. Semua bagian itu baru melayani karhutla, dan belum ada yang memberi peringatan kejadian baru kepada piket.

## 1.4 Batasan dari pimpinan

Rancangan awal (kajian 20 November 2026) menawarkan Paket Mulai Rp8,8 juta per bulan dan Paket Lengkap Rp59,2 juta per bulan. Pimpinan menilai biaya itu terlalu besar untuk tahap awal dan meminta sistem yang sederhana, hemat, tetapi tetap andal. Whitepaper ini memaparkan rancangan yang memenuhi batas itu.

# BAB 2 Sumber yang Dapat Dipantau

## 2.1 Hampir semua sumber dapat dipantau tanpa biaya

Portal berita, Instagram, Threads, TikTok, dan halaman Facebook dapat dipantau lewat jalur yang tidak memungut biaya, sedangkan X ditunda. Tabel 2.1 merangkum jalur aksesnya.

Tabel 2.1. Jalur akses tiap sumber per November 2026

| Sumber | Jalur utama | Batas utama | Biaya |
| --- | --- | --- | --- |
| Portal berita | RSS portal, Google News RSS, GDELT | Hanya judul dan cuplikan; isi dibaca di laman asli | Gratis |
| Instagram dan Reels | Pencarian tagar Instagram Graph API dengan akun Business resmi BNPB | 30 tagar unik per 7 hari per akun; perlu persetujuan Meta | Gratis |
| Threads | Pencarian kata kunci Threads API | Perlu izin dari Meta; kuota kueri per 7 hari [BELUM TERVERIFIKASI] | Gratis |
| TikTok | Halaman tagar publik lewat peramban di Mac mini, tanpa login | Halaman dapat meminta login; penarik tidak mengakali | Gratis |
| Facebook | Akses konten halaman publik untuk daftar halaman tertentu | Tanpa pencarian kata kunci; grup tidak dapat dibaca | Gratis |
| X | X API skema bayar per pemakaian | Ditagih per post yang dibaca | Sekitar US$0,005 per post [BELUM TERVERIFIKASI] |

Sumber: dokumentasi pengembang Meta, X, TikTok, dan GDELT, dibuka 20 sampai 26 November 2026.

## 2.2 Portal berita tetap tulang punggung

Berita sudah disunting redaksi, menyebut lokasi, dan bertanggal jelas, sehingga paling mudah dipetakan ke kabupaten dan paling jarang keliru. Pipeline berita karhutla yang sudah berjalan membuktikannya: 3.987 artikel dari 1.108 sumber hanya dengan kueri karhutla. Media sosial menambah kecepatan dan laporan langsung dari lokasi, tetapi lebih ramai kabar ulang, video lama, dan hoaks. Kedua jenis sumber saling melengkapi.

## 2.3 Facebook: halaman bisa, grup tidak

Hanya halaman publik Facebook yang dapat dipantau lewat jalur resmi, sedangkan grup tidak. Meta mencabut Groups API pada April 2024 dan tidak menyediakan pencarian kata kunci untuk post publik. Yang dibaca adalah halaman publik tempat kabar lokal pertama kali muncul, yaitu halaman media lokal seperti koran, portal, dan radio daerah, serta halaman informasi daerah yang dikelola warga, lewat akses konten halaman publik di Graph API dengan izin yang diajukan bersamaan dengan izin Instagram dan Threads. Halaman BPBD dan pemerintah daerah tidak dipantau, karena laporan BPBD sudah masuk langsung ke Pusdalops dan halamannya sering lebih lambat daripada media lokal. Sekitar 2 sampai 5 halaman per kabupaten dibaca bertingkat: tiap 15 menit di kabupaten dengan peringatan atau kejadian aktif, dan tiap 1 sampai 2 jam di kabupaten lain.

Celah yang tetap ada adalah grup Facebook. Kabar dari grup baru tertangkap bila diberitakan portal lokal, diunggah ulang ke Instagram atau TikTok, atau dilaporkan warga lewat kanal resmi BNPB. Celah ini tidak ditutup dengan penarik berlogin atau akun samaran, karena melanggar syarat layanan Meta dan berisiko bagi nama BNPB. Meta Content Library, yang memberi akses arsip konten publik kepada peneliti, tidak cocok untuk pemantauan harian, tetapi dapat dijajaki lewat perguruan tinggi mitra untuk riset.

## 2.4 X ditunda sampai sistem stabil

X tidak dipantau pada tahap ini karena biayanya dihitung dari jumlah post yang terbaca, bukan dari berapa kali sistem menarik. Jumlah post berbahasa Indonesia yang memuat kata bencana per hari belum diketahui dan dapat mencapai ribuan saat musim hujan.

Tabel 2.2. Biaya X menurut jumlah post terbaca

| Post terbaca per hari | Biaya per bulan (Rp) |
| ---: | ---: |
| 200 | 495.000 |
| 400 | 990.000 |
| 1.000 | 2.475.000 |
| 10.000 | 24.750.000 |

Sumber: perhitungan Tim Ahli dan Tim Sus IT BNPB dengan tarif US$0,005 per post dan kurs Rp16.500; tarif X perlu diperiksa ulang [BELUM TERVERIFIKASI].

Sesudah sistem stabil, volume X diukur selama tiga hari dengan batas belanja sekitar Rp82 ribu sebelum pimpinan memutuskan.

# BAB 3 Cara Kerja

## 3.1 Satu Mac mini, empat tugas

Semua tugas berjalan di Mac mini kantor yang sudah menyala 24 jam untuk bot WhatsApp. Sistem memisahkan empat tugas: menarik kabar dari tiap sumber, mengolahnya menjadi kabar bersih, mengelompokkannya menjadi sinyal kejadian, dan menyerahkan sinyal kepada piket. Pemisahan ini membuat satu sumber yang berubah aturan tidak menghentikan sumber lain.

![Gambar 3.1. Susunan sistem pemantauan kabar kebencanaan](gbr/arsitektur.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Kabar mentah dan kabar bersih disimpan di Mac mini selama 30 hari lalu dihapus. Tiap jam kabar bersih disalin ke R2 privat tanpa nama akun sebagai arsip cadangan bila Mac mini rusak; kabar mentah tidak disalin. Cloudflare hanya menerima sinyal, keputusan piket, dan status sumber, puluhan baris per hari, sehingga akun Cloudflare tetap pada paket gratis.

## 3.2 Dari kabar menjadi sinyal kejadian

Sekitar 20.000 kabar mentah per hari disaring menjadi sekitar 3.000 kabar yang dibaca model bahasa (perkiraan). Penyaringan membuang duplikat, kabar tanpa kata bencana, kabar lebih tua dari 48 jam, dan kabar yang tidak dapat dipetakan ke wilayah. Langkah ini menekan biaya model sekitar 85 persen dan mencegah piket kebanjiran sinyal yang tidak relevan.

![Gambar 3.2. Proses teknis satu siklus pemantauan](gbr/proses.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Kabar yang lolos digolongkan oleh model bahasa murah: jenis bencananya, laporan langsung atau kabar ulang, kejadian baru atau lama, dan kebutuhan yang disebut. Kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam digabung menjadi satu sinyal kejadian.

## 3.3 Kuat lemahnya sinyal

Sinyal masuk daftar "perlu dicek segera" bila punya sedikitnya tiga sumber yang berdiri sendiri, atau satu media berita ditambah data alam yang cocok, seperti gempa BMKG, *hotspot* satelit, atau hujan lebat. Satu kabar saja bisa berupa video lama atau hoaks, sedangkan tiga sumber yang tidak saling menyalin jauh lebih kecil kemungkinannya keliru bersamaan. Satu video yang dibagikan ulang seratus akun tetap dihitung satu sumber. Sinyal yang lebih lemah masuk daftar "pantau". Ambang ini masih hipotesis dan baru menjadi aturan sesudah diuji balik terhadap logbook Pusdalops.

## 3.4 Keputusan tetap di tangan manusia

Tidak ada kabar media sosial yang langsung menjadi kejadian resmi. Gambar 3.3 menunjukkan alur keputusan dari satu sinyal sampai tindak lanjutnya.

![Gambar 3.3. Alur keputusan untuk satu sinyal kejadian](gbr/alur-verifikasi.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Piket Pusdalops membaca kabar aslinya, melihat data alam di sekitar lokasi, lalu memutuskan benar, salah, atau ganda. Bila sinyal masuk akal, piket menghubungi BPBD setempat. Kejadian baru hanya dicatat di Buku Besar Kejadian sesudah BPBD atau sumber resmi lain mengonfirmasi. Keputusan piket disimpan dan menjadi ukuran ketepatan sistem dari waktu ke waktu. Verifikasi dikerjakan piket yang sudah bertugas 24 jam, tanpa verifikator tambahan.

## 3.5 Model bahasa murah dipilih lewat uji balik

Model bahasa murah di OpenRouter berbiaya sekitar Rp24 ribu sampai Rp106 ribu per bulan untuk menggolongkan 3.000 kabar per hari, dan model yang dipakai dipilih dari uji balik, bukan dari klaim penyedia. Lima model diuji: Qwen3.7 Flash, gpt-oss-120b, Gemma 4 26B, DeepSeek V4.1 Flash, dan GLM-5.3 Flash. Contoh 50.000 kabar arsip dijalankan lewat sistem dengan tiap model, lalu dihitung berapa kejadian di logbook Pusdalops yang muncul sebagai sinyal dan berapa sinyal yang bukan kejadian. Model terbaik menjadi model utama, dan model terbaik kedua dari pembuat lain menjadi model kedua. Uji ini berbiaya sekitar Rp178 ribu sekali dan diulang tiap tiga bulan. Mutu model murah untuk kabar berbahasa Indonesia belum diuji.

Kabar yang dikirim ke model hanya berisi teks kabar publik dan nama wilayah, tanpa nama akun dan tanpa tautan. Penyedia di OpenRouter dapat dibatasi pada yang tidak memakai data untuk pelatihan. Bila pimpinan tidak mengizinkan teks kabar keluar sama sekali, model lokal di Mac mini dapat menjadi model utama dengan biaya Rp0, dengan akibat penggolongan lebih lambat dan lebih sering keliru.

## 3.6 Empat lapis cadangan

Sistem dirancang agar tidak ada satu kegagalan yang membuat kabar hilang atau pemantauan berhenti diam-diam. Gambar 3.4 dan Tabel 3.1 menunjukkan lapisnya.

![Gambar 3.4. Lapis cadangan penggolongan, penarik, dan pemantau](gbr/cadangan.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Tabel 3.1. Lapis cadangan

| Bagian | Bila gagal | Cadangan |
| --- | --- | --- |
| Model utama | Penyedia lambat, galat, atau saldo habis | Model kedua dari pembuat lain lewat OpenRouter |
| Model kedua | Ikut gagal | Model lokal di Mac mini, sekitar 8 miliar parameter |
| Model lokal | Mac mini sedang sibuk | Kabar tampil dengan golongan dari penyaring kata saja, ditandai "belum digolongkan model", lalu digolongkan ulang saat model kembali |
| Penarik di Mac mini | Mac mini mati atau internet kantor putus | GitHub Actions menarik berita tiap jam, gratis karena repositori publik |
| Mac mini rusak atau hilang | Arsip kabar di Mac mini ikut hilang | Salinan kabar bersih per jam di R2 privat (30 hari); sinyal dan keputusan piket sudah di D1 |
| Pemantau kesehatan | Penarik berhenti tanpa galat | Tanda hidup dikirim tiap putaran; pemeriksa di GitHub Actions gagal bila tanda hidup lebih tua dari 30 menit dan GitHub mengirim surel; dashboard menampilkan peringatan yang sama |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Kabar tidak pernah dibuang karena model gagal. Paling buruk, piket melihat kabar dengan golongan kasar dari penyaring kata. Risiko yang tersisa adalah Mac mini sebagai titik tunggal: bila mati, berita tetap ditarik GitHub Actions, tetapi Instagram, Threads, TikTok, halaman Facebook, dan notifikasi WhatsApp berhenti sampai Mac mini menyala lagi. Catu daya cadangan untuk Mac mini dan modem dapat mengurangi risiko ini.

## 3.7 Jeda 15 sampai 30 menit

Selama Mac mini menyala, jeda dari kabar terbit sampai muncul di layar piket sekitar 15 sampai 30 menit. Yang membatasi kecepatan adalah selang tarik dan jeda indeks tiap sumber, bukan pengolahnya. TikTok sekitar 30 sampai 45 menit karena ditarik tiap 30 menit, dan berita lewat cadangan GitHub Actions 45 sampai 90 menit. Jeda ini adalah perkiraan rancangan dan belum diukur.

# BAB 4 Dashboard dan Notifikasi

## 4.1 Dashboard untuk semua sinyal

Dashboard pemantauan menampilkan semua sinyal: kandidat kejadian baru, sinyal yang masih dipantau, kabar pendukung kejadian yang sudah tercatat, dan kejadian terkonfirmasi. Piket memeriksa dan memutuskan dari layar yang sama.

![Gambar 4.1. Sketsa layar dashboard pemantauan](gbr/sketsa-dashboard.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Sketsa menunjukkan susunan, bukan tampilan akhir.

Tabel 4.1. Bagian dashboard dan isinya

| Bagian | Isi |
| --- | --- |
| Angka ringkas | Jumlah sinyal hari ini, kandidat yang menunggu diperiksa, sinyal terkonfirmasi, dan jumlah sumber yang berhasil ditarik |
| Peta sinyal | Titik per kabupaten, berwarna menurut status |
| Antrean periksa | Sinyal yang perlu diputuskan piket, kandidat kejadian baru di urutan teratas |
| Rincian sinyal | Ringkasan, kabar asli dengan tautannya, data alam di sekitar lokasi, dan tombol benar, salah, atau ganda |
| Rapor sumber | Jumlah kabar per sumber, sumber yang gagal ditarik, waktu tanda hidup terakhir, dan persen sinyal benar per sumber |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 4.2 Notifikasi hanya untuk kejadian baru

Notifikasi WhatsApp dikirim hanya untuk kandidat kejadian baru, yaitu sinyal "perlu dicek segera" yang belum cocok dengan kejadian mana pun di Buku Besar Kejadian. Penerimanya piket Pusdalops yang sedang bertugas. Satu kandidat hanya dikirim sekali, paling banyak 10 notifikasi per jam, dan pesan tidak memuat nama akun warga maupun isi kabar asli.

Ada satu pengecualian: kejadian yang sudah tercatat dapat dikirim ulang bila kabar menyebut korban jiwa atau pengungsian yang belum ada di Buku Besar, paling banyak sekali per 6 jam per kejadian. Kabar seperti itu dapat mengubah tingkat penanganan dan sering muncul di media sosial lebih dulu. Notifikasi yang belum diputuskan dalam 30 menit diingatkan sekali ke piket yang sama.

Contoh isi notifikasi:

> Kandidat kejadian baru: banjir, Kabupaten Bekasi, Jawa Barat. Empat sumber berdiri sendiri sejak 14.20 WIB, dua di antaranya video dari lokasi. Data alam: hujan lebat menurut BMKG. Belum ada di Buku Besar Kejadian. Periksa di dashboard: tautan rincian sinyal.

# BAB 5 Manfaat

Sistem ini memberi manfaat berbeda bagi empat pengguna, dan memperkuat modul yang sudah ada.

Tabel 5.1. Manfaat menurut pengguna

| Pengguna | Manfaat |
| --- | --- |
| Piket Pusdalops | Tahu lebih awal tentang kejadian yang belum dilaporkan, dengan kabar asli dan data alam di satu layar |
| BPBD | Dihubungi lebih cepat untuk konfirmasi, dengan gambaran awal lokasi dan kebutuhan warga |
| Pimpinan BNPB | Gambaran kejadian yang lebih utuh, termasuk kejadian di daerah yang laporannya terlambat |
| Pusdatinkom | Pemeriksaan silang antara laporan resmi dan kabar publik, serta ukuran seberapa sering kabar publik mendahului laporan |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Cek Kabar Luar mendapat sumber tambahan untuk kejadian yang belum dilaporkan selesai, dan Buku Besar Kejadian mendapat kabar pendukung untuk kejadian yang sedang ditangani.

# BAB 6 Tata Kelola, Hukum, dan Risiko

## 6.1 Prinsip yang dipegang

1. Jalur resmi lebih dulu. API Meta dan RSS menjadi jalur utama. Halaman publik TikTok hanya ditarik tanpa login, tanpa mengakali verifikasi, dan dengan selang yang wajar. Penarik berlogin, akun samaran, dan layanan penarik pihak ketiga tidak dipakai.
2. Privasi sejak rancangan. Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi berlaku untuk nama akun, foto, dan lokasi orang. Kabar disimpan paling lama 30 hari di Mac mini kantor dan salinannya di R2 privat, nama akun tidak dikirim ke model bahasa, dan tidak ada nama akun atau isi kabar warga di halaman publik.
3. Hormati hak cipta. Sistem hanya menyimpan judul, cuplikan, dan tautan ke laman asli, sesuai Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta.
4. Akun atas nama lembaga. Akun dan kunci akses atas nama BNPB, dan kunci tidak pernah ditulis di berkas.

## 6.2 Risiko dan penanganannya

Tabel 6.1. Risiko utama

| Risiko | Akibat | Penanganan |
| --- | --- | --- |
| Hoaks dan video lama | Sinyal palsu | Ambang tiga sumber yang tidak saling menyalin, data alam, dan keputusan piket |
| Bias kota dan Pulau Jawa | Daerah terpencil kurang terwakili | Media daerah, RRI, dan biro daerah ANTARA; jumlah kabar tidak dipakai untuk prioritas bantuan; tidak adanya kabar tidak dibaca sebagai tidak adanya kejadian |
| Aturan atau harga platform berubah | Satu sumber berhenti | Penarik terpisah per sumber; portal berita sebagai tulang punggung |
| Mac mini mati | Media sosial dan notifikasi berhenti | Berita tetap ditarik GitHub Actions; pemilik diberi tahu lewat surel; catu daya cadangan disarankan |
| Model murah keliru atau harganya berubah | Sinyal salah atau biaya naik | Penggantian model cukup dengan satu nama di pengaturan; uji balik tiga bulanan; keputusan piket |
| Penyalahgunaan data warga | Pelanggaran privasi | Tanpa nama akun di model bahasa, tabel olahan, dan pesan; penyimpanan 30 hari; akses hanya staf |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

# BAB 7 Biaya

## 7.1 Sekitar Rp113 ribu per bulan

Biaya rutin sekitar Rp113 ribu per bulan, hanya untuk model bahasa, ditambah sekitar Rp178 ribu sekali untuk uji pemilihan model. Jumlah tahun pertama sekitar Rp1,5 juta, turun hampir 99 persen dibandingkan rancangan awal. Pengembangan dikerjakan swakelola oleh Tim Sus IT BNPB dan memakai bot WhatsApp yang sudah ada, sehingga tidak ada biaya pengembangan tambahan.

Tabel 7.1. Rencana anggaran biaya (rupiah)

| Butir | Per bulan | Sekali di awal |
| --- | ---: | ---: |
| Penggolongan dengan model murah (batas atas: DeepSeek V4.1 Flash) | 95.000 | 0 |
| Ringkasan kandidat kejadian baru | 3.000 | 0 |
| Biaya isi saldo OpenRouter [BELUM TERVERIFIKASI] | 5.000 | 0 |
| Uji balik lima model pada contoh 50.000 kabar arsip | 0 | 178.000 |
| Mac mini, Cloudflare paket gratis, GitHub Actions, bot WhatsApp, piket | 0 | 0 |
| Cadangan 10 persen | 10.000 | 0 |
| Jumlah | 113.000 | 178.000 |
| Jumlah tahun pertama | 1.534.000 | |

Sumber: perhitungan Tim Ahli dan Tim Sus IT BNPB dengan kurs Rp16.500 per dolar Amerika Serikat; harga model dibaca dari OpenRouter pada 26 November 2026 dan perlu diperiksa ulang. Rincian di Lampiran A.

## 7.2 Yang dicoret dari rancangan awal

Lima butir mahal dicoret karena dapat diganti sesuatu yang sudah dimiliki BNPB.

Tabel 7.2. Butir rancangan awal yang tidak diperlukan

| Butir | Biaya per bulan pada rancangan awal (Rp) | Pengganti |
| --- | ---: | --- |
| Penarik pihak ketiga | 7.408.000 | Tagar Instagram terpilih; penarik TikTok di Mac mini; halaman Facebook lewat jalur resmi Meta |
| Server virtual | 1.000.000 sampai 2.000.000 | Mac mini kantor |
| Cloudflare Workers Paid | 412.000 sampai 825.000 | Kabar disimpan di Mac mini; Cloudflare paket gratis |
| Verifikator tambahan | 24.000.000 | Piket Pusdalops yang sudah ada |
| Model bahasa mahal untuk semua kabar | 2.841.000 sampai 7.218.000 | Model murah hanya untuk kabar yang lolos saringan; ringkasan rutin disusun program |

Sumber: kajian 20 November 2026; telaah repositori Centurisk97.

## 7.3 Batas belanja

Saldo OpenRouter diisi prabayar Rp150 ribu per bulan, cukup untuk rata-rata sekitar 4.700 kabar per hari, sehingga tagihan tidak pernah melampaui saldo. Bila saldo habis sebelum akhir bulan, penggolongan pindah ke model lokal di Mac mini tanpa biaya dan tidak pernah pindah otomatis ke layanan berbayar lain. Saat bencana besar jumlah kabar dapat naik beberapa kali lipat; bila rata-rata sebulan menjadi 10.000 kabar per hari, biaya penggolongan menjadi sekitar Rp317 ribu.

# Penutup

BNPB tidak perlu menunggu laporan resmi untuk mulai menyiapkan respons. Dengan memantau kabar publik secara teratur, mengubahnya menjadi sinyal yang dapat diperiksa, dan menyerahkan keputusan kepada piket, BNPB dapat tahu lebih awal tanpa mengorbankan ketepatan data resmi. Sebagian besar mesinnya sudah ada, dan biayanya sekitar Rp113 ribu per bulan; yang dibutuhkan adalah keputusan untuk menyambungkannya.

Rincian teknis sistem ini dimuat dalam dokumen terpisah, Blueprint Sistem Pemantauan Kabar Kebencanaan.
