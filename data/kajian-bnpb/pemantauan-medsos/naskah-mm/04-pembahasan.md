# BAB 4 Pembahasan

## 4.1 Mengapa penghematan sebesar ini mungkin

Hampir semua komponen mahal di rancangan awal bersifat selalu menyala: X ditarik tiap 5 menit, semua kabar dibaca model bahasa, ringkasan ditulis tiap 30 menit walau tidak ada kejadian, dan server disewa untuk pekerjaan yang dapat dilakukan komputer yang sudah ada. Rancangan ini mengubahnya menjadi dipakai saat perlu: model bahasa hanya membaca kabar yang lolos saringan, ringkasan model hanya untuk kandidat kejadian baru, dan semua pekerjaan berjalan di Mac mini yang sudah menyala 24 jam. Penghematan terbesar datang dari tiga keputusan: piket yang sudah ada memeriksa sinyal, Mac mini menggantikan server sewaan, dan X ditunda.

## 4.2 Mengapa verifikasi manusia tidak boleh dilewati

Pustaka dan pengalaman sistem serupa menunjukkan bahwa sebagian besar kabar bencana di media sosial bukan laporan kejadian baru. Isinya kabar ulang, doa dan simpati, video lama yang diunggah ulang, kabar dari luar negeri, atau hoaks. Model bahasa dapat menyaring sebagian besar kabar itu, tetapi tetap akan keliru pada sebagian kecil kabar, dan model murah lebih sering keliru daripada model mahal. Bila sinyal langsung dicatat sebagai kejadian, kekeliruan itu masuk ke data resmi BNPB. Karena itu sinyal hanya menjadi bahan periksa piket, dan kejadian baru hanya dicatat sesudah ada konfirmasi resmi. Prinsip ini sama dengan aturan Cek Kabar Luar yang sudah berlaku: label dari kabar luar tidak pernah membuka atau menutup kejadian.

## 4.3 Risiko Mac mini sebagai titik tunggal

Mac mini menjadi satu-satunya mesin yang menjalankan penarik media sosial, pengolah, dan bot WhatsApp. Mac mini juga menjalankan pembuat laporan harian, sehingga model lokal dengan memori 16 GB hanya dipakai sebagai cadangan dan tidak dijalankan bersamaan dengan pembuat laporan. Bila Mac mini mati, berita tetap ditarik GitHub Actions dan pemilik diberi tahu lewat surel, tetapi Instagram, Threads, TikTok, halaman Facebook, dan notifikasi WhatsApp berhenti sampai Mac mini menyala lagi. Bila risiko ini dinilai terlalu besar, satu-satunya tambahan yang disarankan adalah catu daya cadangan untuk Mac mini dan modem.

## 4.4 Risiko model dan penyedia murah

Harga model bahasa murah dan daftar model di OpenRouter berubah cepat, dan sebagian model murah berasal dari pembuat di Tiongkok. Risiko harga dan ketersediaan kecil, karena tiap model dipanggil lewat perintah dan keluaran JSON yang sama; mengganti model cukup dengan mengganti satu nama di pengaturan, dan uji balik tiga bulanan menunjukkan kapan perlu diganti. Risiko data dikendalikan dengan hanya mengirim teks kabar publik tanpa nama akun dan tautan, membatasi penyedia pada yang tidak memakai data untuk pelatihan, dan menyediakan model lokal sebagai jalur tanpa data keluar.

## 4.5 Bias cakupan

Kabar media sosial lebih banyak datang dari kota besar, Pulau Jawa, dan daerah dengan sinyal internet yang baik. Daerah terpencil, yang sering paling membutuhkan bantuan, justru paling sedikit terwakili. Grup Facebook, tempat banyak kabar lokal beredar, tidak terjangkau jalur resmi. Jumlah kabar juga bukan ukuran besar bencana: kejadian di kota yang ramai media sosial dapat terlihat lebih besar daripada kejadian yang lebih parah di daerah terpencil. Karena itu jumlah kabar tidak boleh dipakai untuk menentukan prioritas bantuan, dan tidak adanya kabar tidak boleh dibaca sebagai tidak adanya kejadian. Media daerah, RRI, biro daerah ANTARA, dan halaman Facebook media lokal penting untuk menutup sebagian celah ini.

## 4.6 Aspek hukum dan privasi

Ada tiga aspek hukum yang perlu dijaga.

1. Pelindungan data pribadi. Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi berlaku untuk nama akun, foto, dan lokasi orang dalam kabar media sosial. Sistem hanya memproses kabar publik untuk tujuan penanggulangan bencana, menyimpan kabar paling lama 30 hari di Mac mini kantor dan salinan kabar bersihnya di R2 privat, tidak mengirim nama akun ke model bahasa, dan tidak pernah memuat nama akun atau isi kabar warga di halaman publik. Rekap yang keluar dari sistem hanya berisi angka per kabupaten dan tautan ke sumber.
2. Hak cipta. Seperti pipeline berita yang sudah berjalan, sistem hanya menyimpan judul, cuplikan, dan tautan ke laman asli. Isi artikel lengkap dan video tidak disalin.
3. Syarat layanan platform. Jalur resmi (API Meta, RSS) dipakai sebagai jalur utama. Penarik halaman publik TikTok dipakai tanpa login, tanpa mengakali verifikasi, dan dengan selang tarik yang wajar. Penarik berlogin, akun samaran, dan layanan penarik pihak ketiga tidak dipakai.

## 4.7 Risiko perubahan platform

Aturan dan harga platform dapat berubah tanpa pemberitahuan panjang. Sepanjang 2026, X mengganti paket bulanan dengan skema bayar per pemakaian, dan Meta mengubah kuota pencarian Threads. Rancangan penarik terpisah per sumber dibuat untuk risiko ini: bila satu sumber berubah atau ditutup, sumber lain tetap berjalan, dan hanya satu penarik yang perlu diperbaiki. Portal berita, yang tidak bergantung pada satu platform, menjadi tulang punggung yang paling stabil.

## 4.8 Perbandingan dengan PetaBencana.id

PetaBencana.id bekerja dengan laporan yang sengaja dikirim warga kepada bot, sehingga setiap laporan sudah menyebut lokasi dan jenis kejadian. Sistem yang diusulkan di sini bekerja secara pasif, yaitu membaca kabar yang tidak ditujukan kepada BNPB. Cara pasif menjangkau lebih banyak kabar, tetapi kabarnya lebih ramai dan lebih sulit dipetakan. Kedua cara saling melengkapi. BNPB dapat menjajaki kerja sama berbagi data dengan PetaBencana.id untuk banjir, sambil membangun pemantauan pasif untuk semua jenis bencana.

## 4.9 Keterbatasan kajian

Kajian ini punya lima keterbatasan. Pertama, harga model bahasa dan platform diambil dari laman penyedia dan ulasan pihak ketiga, bukan dari penawaran resmi, dan dapat berubah cepat. Kedua, volume kabar per hari, baik mentah maupun sesudah disaring, adalah perkiraan; volume nyata baru diketahui sesudah minggu pertama berjalan. Ketiga, mutu model bahasa murah untuk kabar berbahasa Indonesia dan ketepatan sinyal kejadian belum diuji. Keempat, kuota Threads, cakupan Reels pada pencarian tagar Instagram, dan lama persetujuan izin Meta belum diuji langsung dengan akun BNPB. Kelima, syarat penggunaan alat riset Meta belum dibaca langsung, sehingga batas pemakaian Meta Content Library untuk riset kampus mitra perlu diperiksa sebelum diajukan.
