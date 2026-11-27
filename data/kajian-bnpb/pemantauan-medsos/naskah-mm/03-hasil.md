# BAB 3 Hasil

Bab ini menjawab empat pertanyaan penelitian berurutan: sumber yang dapat dipantau (Subbab 3.1 sampai 3.3), rancangan sistem dan cara kerjanya (Subbab 3.4 sampai 3.9), biaya (Subbab 3.10 dan 3.11), serta cara mengukur ketepatan, menyajikan hasil, dan menjalankannya (Subbab 3.12 sampai 3.14). Jawaban tiap subbab ada di kalimat pertamanya.

## 3.1 Semua sumber utama dapat dipantau tanpa biaya, kecuali X

Portal berita, Instagram, Threads, TikTok, dan halaman Facebook dapat dipantau lewat jalur yang tidak memungut biaya. X memungut biaya per post yang dibaca, sehingga ditunda sampai sistem stabil.

Tabel 3.1. Jalur akses tiap sumber per November 2026

| Sumber | Jalur | Batas utama | Biaya | Dipakai |
| --- | --- | --- | --- | --- |
| Portal berita | RSS portal, Google News RSS, GDELT DOC 2.0 | Hanya judul dan cuplikan; isi artikel dibaca di laman asli | Gratis | Ya, tulang punggung |
| Instagram dan Reels | Pencarian tagar Instagram Graph API dengan akun Business resmi BNPB | 30 tagar unik per 7 hari per akun; perlu persetujuan Meta | Gratis | Ya, sesudah izin Meta |
| Threads | Pencarian kata kunci Threads API | Perlu izin pencarian kata kunci dari Meta; kuota kueri per 7 hari [BELUM TERVERIFIKASI] | Gratis | Ya, sesudah izin Meta |
| TikTok | Halaman tagar publik lewat peramban di Mac mini, tanpa login | Research API hanya untuk peneliti di Amerika Serikat dan Eropa; halaman publik dapat meminta login | Gratis | Ya, penarik sudah ada |
| Facebook | Akses konten halaman publik di Graph API untuk daftar halaman media lokal dan info daerah | Tanpa pencarian kata kunci; grup tidak dapat dibaca | Gratis | Ya, halaman saja, sesudah izin Meta (Subbab 3.3) |
| X | X API skema bayar per pemakaian | Ditagih per post yang dibaca; harga berubah beberapa kali pada 2026 | Sekitar US$0,005 per post | Ditunda (Subbab 3.11) |

Sumber: dokumentasi pengembang Meta, X, TikTok, dan GDELT, dibuka 20 sampai 26 November 2026. Rincian di Daftar Pustaka.

Meta Content Library memberi akses arsip konten publik Facebook, Instagram, dan Threads kepada peneliti, tetapi tidak dapat dipakai untuk pemantauan harian (Subbab 3.3). Layanan penarik pihak ketiga, yang menjual hasil tarikan halaman publik sekitar US$0,25 sampai US$5 per 1.000 hasil, tidak dipakai: jalur resmi sudah cukup untuk tahap awal, dan layanan itu berada di wilayah abu-abu syarat layanan platform.

## 3.2 Portal berita tetap sumber yang paling andal

Portal berita adalah sumber paling andal karena isinya sudah disunting redaksi, menyebut lokasi, dan bertanggal jelas. Pipeline berita karhutla yang sudah berjalan membuktikannya: dalam 120 hari terakhir pipeline itu menghimpun 3.987 artikel dari 1.108 sumber, hanya dengan kueri karhutla.

Tabel 3.2. Kelompok portal berita dan cara menariknya

| Kelompok | Contoh | Cara tarik | Catatan |
| --- | --- | --- | --- |
| Kantor berita dan biro daerahnya | ANTARA dan biro provinsi | RSS resmi | Liputan daerah paling rata |
| Portal nasional | detikcom, Kompas.com, CNN Indonesia, Liputan6, Tempo, Tribunnews, MetroTVNews, Media Indonesia | RSS resmi bila ada, Google News RSS bila tidak | Paling cepat untuk kejadian besar |
| Radio dan televisi publik | RRI, TVRI | RSS atau Google News RSS | RRI menjangkau daerah terpencil |
| Media daerah | Pontianak Post, media daerah Riau, Kalimantan, Sulawesi | Google News RSS per kueri wilayah | Banyak yang tidak punya RSS |
| Kanal pemerintah dan aparat | Media center provinsi, situs berita Polri | RSS atau Google News RSS | Bukan media independen; diberi label tersendiri |
| Agregator global | Google News RSS, GDELT DOC 2.0 | Kueri per jenis bencana dan wilayah | GDELT diperbarui tiap 15 menit dalam 65 bahasa |
| Media asing | The Straits Times, The Star, CNA | Google News RSS edisi Inggris dan Melayu | Penting untuk asap lintas batas |

Sumber: keluaran pipeline berita karhutla per 20 November 2026; dokumentasi GDELT.

Lima sumber terbanyak pada data karhutla adalah detikcom (179 artikel), Kompas.com (173), RRI (160), ANTARA (115), dan MetroTVNews (104). Sisanya tersebar di lebih dari seribu sumber, sebagian besar media daerah. Artinya, daftar portal tetap tidak cukup; kueri per jenis bencana dan wilayah lewat agregator tetap diperlukan supaya media daerah ikut terjaring.

## 3.3 Facebook: hanya halaman publik yang dapat dipantau, grup tidak

Facebook masih paling banyak dipakai di daerah, terutama halaman media lokal, halaman informasi daerah, dan grup warga per kota atau kecamatan. Namun Meta tidak menyediakan jalur resmi untuk mencari post publik Facebook berdasarkan kata kunci, dan isi grup sudah tidak dapat dibaca aplikasi luar.

Tabel 3.3. Jalur akses Facebook menurut dokumentasi Meta (dibaca 26 November 2026)

| Jalur | Yang dapat dibaca | Syarat | Biaya | Penilaian |
| --- | --- | --- | --- | --- |
| Akses konten halaman publik (Page Public Content Access) di Graph API | Post, komentar publik, dan data dasar dari halaman publik yang disebut satu per satu | Lolos tinjauan aplikasi Meta dan verifikasi bisnis; Meta dapat meminta perjanjian tambahan | Tidak tercantum | Layak untuk daftar halaman media lokal dan info daerah; tidak dapat mencari kata kunci |
| Groups API | Tidak ada | Dicabut Meta pada Graph API versi 19.0 (Januari 2024), berlaku untuk semua versi sejak 22 April 2024 | Tidak ada | Grup tidak dapat dipantau lewat jalur resmi |
| Meta Content Library dan API-nya | Post publik di halaman, grup, dan acara Facebook, serta Instagram, Threads, dan saluran WhatsApp; pencarian kata kunci sampai 100.000 hasil per kueri; disebut hampir real time | Peneliti dari lembaga akademik atau lembaga nirlaba berorientasi riset; ditinjau lembaga independen (CASD atau ICPSR) | Gratis | Tidak cocok untuk operasi: data hanya boleh diolah di lingkungan riset Meta dan tidak boleh diunduh atau diekspor |
| Penarik pihak ketiga | Sebagian halaman dan post publik | Wilayah abu-abu syarat layanan | Berbayar | Tidak dipakai |

Sumber: dokumentasi Meta for Developers dan Meta Transparency Center; rincian di Daftar Pustaka.

Usulannya dua langkah. Pertama, izin akses konten halaman publik diajukan bersamaan dengan izin Instagram dan Threads, karena ketiganya memakai aplikasi Meta dan verifikasi bisnis yang sama. Bila disetujui, sistem membaca daftar halaman publik tempat kabar lokal pertama kali muncul: halaman media lokal (koran, portal, dan radio daerah, misalnya Radar Cianjur) dan halaman informasi daerah yang dikelola warga, misalnya halaman info kota atau info lalu lintas. Halaman BPBD dan pemerintah daerah tidak dimasukkan, karena laporan BPBD sudah masuk langsung ke Pusdalops; memantau halamannya hanya mengulang kabar yang sama dan sering lebih lambat daripada media lokal. Daftar disusun per kabupaten dari halaman yang aktif dan sering memberitakan kejadian, sekitar 2 sampai 5 halaman per kabupaten atau 1.000 sampai 2.500 halaman secara nasional (perkiraan), dan diperbarui tiap bulan. Karena halaman sebanyak itu tidak dapat dibaca semuanya tiap 15 menit tanpa menyentuh batas laju Graph API, selang tarik dibuat bertingkat: tiap 15 menit untuk halaman di kabupaten yang sedang punya peringatan cuaca, sinyal, atau kejadian aktif, dan tiap 1 sampai 2 jam untuk halaman lainnya. Batas laju Graph API untuk akses ini belum diuji [BELUM TERVERIFIKASI]. Tidak ada biaya tambahan. Kedua, Meta Content Library dapat diajukan lewat perguruan tinggi mitra BNPB untuk riset, misalnya mengukur seberapa sering kabar bencana muncul lebih dulu di grup Facebook dibandingkan di sumber yang dipantau sistem.

Celah yang tetap ada adalah grup Facebook. Kabar dari grup baru tertangkap bila diberitakan portal lokal, diunggah ulang ke Instagram atau TikTok, atau dilaporkan warga lewat kanal resmi BNPB. Celah ini tidak ditutup dengan penarik berlogin atau akun samaran, karena melanggar syarat layanan Meta dan berisiko bagi nama BNPB.

## 3.4 Rancangan sistem: satu Mac mini, empat tugas

Rancangan yang paling sederhana dan tetap efektif menjalankan semua tugas di Mac mini kantor (M4, memori 16 GB), yang sudah menyala 24 jam untuk bot WhatsApp. Sistem memisahkan empat tugas: menarik kabar dari tiap sumber, mengolahnya menjadi kabar bersih, mengelompokkannya menjadi sinyal kejadian, dan menyerahkan sinyal itu kepada piket. Gambar 3.1 menunjukkan susunannya.

![Gambar 3.1. Arsitektur sistem pemantauan kabar kebencanaan](gbr/arsitektur.png)

Sumber: rancangan kajian ini.

Tabel 3.4. Tugas dan tempat berjalannya

| Tugas | Isi | Tempat | Selang |
| --- | --- | --- | --- |
| Tarik | Satu penarik per sumber: RSS portal, Google News RSS, GDELT, Instagram Graph API, Threads API, halaman Facebook terpilih, halaman tagar TikTok | Mac mini; GitHub Actions sebagai cadangan penarik berita | 15 menit; TikTok 30 menit |
| Olah | Buang duplikat, saring kata, tentukan wilayah, lalu golongkan dengan model bahasa | Mac mini | Tiap selesai tarik |
| Sinyal | Kelompokkan kabar per jenis bencana dan kabupaten dalam jendela 3 jam; cocokkan dengan Buku Besar Kejadian | Mac mini | Tiap selesai olah |
| Sajikan | Sinyal ke R2 untuk dashboard; keputusan piket di D1; notifikasi kandidat kejadian baru lewat bot WhatsApp | Mac mini ke Cloudflare paket gratis | Tiap ada sinyal baru |

Sumber: rancangan kajian ini.

Penarik berjalan terpisah per sumber, sehingga satu sumber yang gagal atau berubah aturan tidak menghentikan sumber lain. Kabar mentah dan kabar bersih disimpan di basis data berkas di Mac mini selama 30 hari lalu dihapus. Tiap jam, kabar bersih jam itu disalin ke R2 privat sebagai satu berkas, misalnya `pmk/kabar/2026-11-26/14.json`, tanpa nama akun, dan dihapus sesudah 30 hari, supaya arsip tetap ada bila Mac mini rusak. Salinan ini arsip cadangan, bukan basis data untuk pencarian; dashboard piket membuka kabar lewat sinyalnya. Kabar mentah tidak disalin karena sebagian besar tidak relevan dan dapat ditarik ulang dari sumbernya. Kabar per butir tidak pernah dikirim ke repositori publik atau ke tabel D1; D1 hanya menerima sinyal, keputusan piket, dan status sumber, sehingga akun Cloudflare tetap pada paket gratis. Tabel 3.5 merinci langkah pengolahan.

Tabel 3.5. Langkah pengolahan kabar

| Langkah | Isi | Sudah ada atau baru |
| --- | --- | --- |
| 1. Buang duplikat | Satu kabar yang dibagikan ulang atau dimuat banyak portal dihitung sekali | Sudah ada (kunci judul) |
| 2. Bahasa dan teks gaul | Mengenali bahasa Indonesia, Inggris, dan Melayu; mengubah singkatan seperti "gak" dan "bgt" | Sudah ada |
| 3. Saring relevan | Membuang kabar tanpa kata bencana atau dengan kata pengecualian, misalnya "banjir diskon" atau "gempa" sebagai judul lagu, serta kabar lebih tua dari 48 jam | Sudah ada untuk karhutla; diperluas ke semua bencana |
| 4. Tentukan wilayah | Mencari nama provinsi, kabupaten, dan kecamatan dari teks dan tagar | Sudah ada |
| 5. Golongkan | Model bahasa murah menentukan jenis bencana, laporan langsung atau kabar ulang, kejadian baru atau lama, dan kebutuhan yang disebut | Baru |
| 6. Kelompokkan jadi sinyal | Kabar dengan jenis bencana dan kabupaten sama dalam jendela 3 jam digabung jadi satu sinyal kejadian | Baru |
| 7. Cocokkan dengan Buku Besar Kejadian | Sinyal yang cocok dengan kejadian terdaftar menjadi kabar pendukung; yang tidak cocok menjadi kandidat kejadian baru | Pencocok kejadian sudah ada |
| 8. Ringkas untuk piket | Kalimat baku disusun program dari angka sinyal; model bahasa hanya meringkas kandidat kejadian baru | Baru |

Sumber: telaah kode pipeline berita, TikTok, dan media sosial di repositori sistem Centurisk97.

Langkah 1 sampai 4 menyaring sekitar 20.000 kabar mentah per hari menjadi sekitar 3.000 kabar yang dibaca model bahasa (perkiraan). Penyaringan ini menekan biaya model sekitar 85 persen, mempercepat pengolahan, dan mencegah piket kebanjiran sinyal yang tidak relevan. Risikonya, kabar penting yang tidak menyebut nama wilayah dapat ikut terbuang; karena itu saringan dibuat longgar dulu dan kejadian yang terlewat diukur dalam uji balik.

Gambar 3.2 menunjukkan proses teknis satu siklus, dari pemicu terjadwal sampai keputusan piket, menurut komponen yang mengerjakannya. Penggolongan memakai keluaran JSON terstruktur supaya setiap kabar punya kolom yang sama dan dapat dihitung. Keputusan piket disimpan di D1 dan dipakai untuk menguji ambang sinyal.

![Gambar 3.2. Proses teknis satu siklus pemantauan menurut komponen](gbr/proses.png)

Sumber: rancangan kajian ini.

## 3.5 Model sinyal kejadian

Satu sinyal kejadian adalah kumpulan kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam. Kuat lemahnya sinyal dinilai dari empat hal yang mudah dijelaskan:

1. jumlah sumber yang berdiri sendiri, yaitu akun atau portal berbeda yang mengabarkan kejadian yang sama. Kabar yang hanya membagikan ulang atau mengutip kabar lain dihitung satu sumber bersama kabar aslinya. Contohnya, dua warga mengunggah video banjir dari lokasi dan satu portal daerah memberitakannya: itu tiga sumber. Satu video yang dibagikan ulang seratus akun tetap satu sumber;
2. ada tidaknya laporan langsung, misalnya foto atau video yang diunggah dari lokasi;
3. ada tidaknya media berita, halaman instansi, atau akun instansi di antara sumbernya;
4. kecocokan dengan data alam, misalnya gempa BMKG di sekitar lokasi, *hotspot* satelit, atau hujan lebat.

Ambang awal yang diusulkan adalah: sinyal masuk daftar "perlu dicek segera" bila punya sedikitnya tiga sumber yang berdiri sendiri, atau satu media berita ditambah data alam yang cocok. Alasannya, satu kabar saja bisa berupa video lama atau hoaks, sedangkan tiga sumber yang tidak saling menyalin jauh lebih kecil kemungkinannya keliru bersamaan. Sinyal yang lebih lemah masuk daftar "pantau" dan diperbarui tiap kali kabar baru masuk. Ambang ini masih hipotesis dan baru boleh dipakai sebagai aturan sesudah diuji balik terhadap logbook Pusdalops.

## 3.6 Alur verifikasi: mesin memberi sinyal, manusia yang memutuskan

Tidak ada kabar media sosial yang langsung menjadi kejadian resmi. Gambar 3.3 menunjukkan alur keputusan dari satu sinyal sampai tindak lanjutnya.

![Gambar 3.3. Alur keputusan untuk satu sinyal kejadian](gbr/alur-verifikasi.png)

Sumber: rancangan kajian ini.

Piket Pusdalops memeriksa sinyal di layar yang memuat ringkasan, tautan ke kabar aslinya, peta lokasi, dan data alam di sekitarnya. Bila sinyal masuk akal, piket menghubungi BPBD setempat. Kejadian baru hanya dicatat sesudah BPBD atau sumber resmi lain mengonfirmasi. Keputusan piket (benar, salah, atau ganda) disimpan dan dipakai untuk menguji dan memperbaiki ambang sinyal. Verifikasi dikerjakan piket yang sudah bertugas 24 jam, tanpa verifikator tambahan.

## 3.7 Model bahasa murah: Rp24 ribu sampai Rp106 ribu per bulan

Model murah di OpenRouter berbiaya Rp24 ribu sampai Rp106 ribu per bulan untuk menggolongkan 3.000 kabar per hari. Model dari Tiongkok tidak otomatis lebih murah: Claude Haiku 5.5 dengan cache instruksi (Rp79 ribu) lebih murah daripada DeepSeek V4.1 Flash dan GLM-5.3 Flash, dan yang jelas lebih murah hanya Qwen3.7 Flash, gpt-oss-120b, dan Gemma 4 26B.

Tabel 3.6. Biaya menggolongkan 3.000 kabar per hari per model (harga 26 November 2026)

| Model | Pembuat | Masukan per juta token (US$) | Keluaran per juta token (US$) | Biaya per bulan (Rp) | Catatan |
| --- | --- | ---: | ---: | ---: | --- |
| Qwen3.7 Flash | Alibaba, Tiongkok | 0,03 | 0,13 | 24.000 | Termurah; mode nalar harus dimatikan supaya token keluaran tidak membengkak |
| gpt-oss-120b | OpenAI, bobot terbuka | 0,05 | 0,25 | 43.000 | Bobot terbuka, banyak penyedia |
| Gemma 4 26B | Google, bobot terbuka | 0,076 | 0,255 | 54.000 | Ada versi gratis dengan batas pemakaian |
| DeepSeek V4.1 Flash | DeepSeek, Tiongkok | 0,14 | 0,42 | 95.000 | Dipakai sebagai batas atas anggaran |
| GLM-5.3 Flash | Z.ai, Tiongkok | 0,15 | 0,50 | 106.000 | Versi antrean (batch) lebih murah tetapi lambat |
| Claude Haiku 5.5 (pembanding) | Anthropic | 0,10 | 0,50 | 79.000 | Dengan cache instruksi |
| Model lokal di Mac mini | Bobot terbuka sekitar 8 miliar parameter | 0 | 0 | 0 | Cadangan; lebih lambat dan kurang teliti |

Sumber: daftar model OpenRouter, dibaca 26 November 2026; perhitungan di Lampiran A.

Mutu tidak dinilai dari klaim penyedia. Kelima model berbayar diuji dengan cara yang sama: contoh 50.000 kabar arsip dijalankan lewat sistem dengan tiap model, lalu dihitung berapa kejadian di logbook Pusdalops yang muncul sebagai sinyal dan berapa sinyal yang bukan kejadian. Model dengan hasil terbaik dipakai sebagai model utama, dan model terbaik kedua dari pembuat lain dipakai sebagai model kedua. Uji ini berbiaya sekitar Rp178 ribu sekali dan diulang tiap tiga bulan, karena harga dan model baru berganti cepat.

Kabar yang dikirim ke model hanya berisi teks kabar dan nama wilayah, tanpa nama akun dan tanpa tautan. Kabar itu sendiri adalah konten publik. Di OpenRouter, penyedia dapat dibatasi pada yang tidak memakai data untuk pelatihan. Bila pimpinan tidak mengizinkan teks kabar keluar sama sekali, model lokal di Mac mini dapat menjadi model utama dengan biaya Rp0, dengan akibat penggolongan lebih lambat dan lebih sering keliru.

## 3.8 Empat lapis cadangan supaya sistem tetap berjalan

Sistem dirancang agar tidak ada satu kegagalan yang membuat kabar hilang atau pemantauan berhenti diam-diam. Gambar 3.4 dan Tabel 3.7 menunjukkan lapisnya.

![Gambar 3.4. Lapis cadangan penggolongan, penarik, dan pemantau](gbr/cadangan.png)

Sumber: rancangan kajian ini.

Tabel 3.7. Lapis cadangan

| Bagian | Bila gagal | Cadangan |
| --- | --- | --- |
| Model utama | Penyedia lambat, galat, atau saldo habis | Model kedua dari pembuat lain lewat OpenRouter |
| Model kedua | Ikut gagal | Model lokal di Mac mini, sekitar 8 miliar parameter |
| Model lokal | Mac mini sedang sibuk membuat laporan harian | Kabar tampil dengan golongan dari penyaring kata saja, ditandai "belum digolongkan model", lalu digolongkan ulang saat model kembali |
| Penarik di Mac mini | Mac mini mati atau internet kantor putus | GitHub Actions menarik berita tiap jam sebagai cadangan, gratis karena repositori publik |
| Mac mini rusak atau hilang | Arsip kabar di Mac mini ikut hilang | Salinan kabar bersih per jam di R2 privat (30 hari); sinyal dan keputusan piket sudah di D1 |
| Pemantau kesehatan | Penarik berhenti tanpa galat | Mac mini mengirim tanda hidup ke R2 tiap putaran; pemeriksa di GitHub Actions gagal bila tanda hidup lebih tua dari 30 menit, dan GitHub otomatis mengirim surel ke pemilik repositori; dashboard menampilkan peringatan yang sama |

Sumber: rancangan kajian ini.

Kabar tidak pernah dibuang karena model gagal. Paling buruk, piket melihat kabar dengan golongan kasar dari penyaring kata.

## 3.9 Jeda 15 sampai 30 menit selama Mac mini menyala

Selama Mac mini menyala, sistem bekerja dengan jeda 15 sampai 30 menit dari kabar terbit sampai muncul di layar piket. Yang membatasi kecepatan adalah selang tarik dan jeda indeks tiap sumber, bukan pengolahnya.

Tabel 3.8. Perkiraan jeda per sumber

| Sumber | Selang tarik | Jeda sampai layar piket | Pembatas |
| --- | --- | --- | --- |
| Google News RSS dan RSS portal | 15 menit | 15 sampai 30 menit | Jeda indeks Google News |
| GDELT | 15 menit | 15 sampai 30 menit | Pembaruan GDELT tiap 15 menit |
| Threads | 15 menit | 15 sampai 20 menit | Kuota kueri per 7 hari |
| Instagram dan Reels | 15 menit | 15 sampai 20 menit | 30 tagar unik per 7 hari |
| Halaman Facebook | 15 menit di kabupaten dengan peringatan atau kejadian aktif; 1 sampai 2 jam lainnya | 15 menit sampai 2 jam | Batas laju Graph API; hanya halaman dalam daftar |
| TikTok | 30 menit | 30 sampai 45 menit | Halaman publik dapat meminta login atau verifikasi |
| Berita lewat cadangan GitHub Actions | 1 jam | 45 sampai 90 menit | Jadwal GitHub tertunda sekitar 35 menit (median) |

Sumber: dokumentasi platform; jadwal pipeline yang sudah berjalan. Jeda adalah perkiraan rancangan, belum diukur.

Karena Instagram dibatasi 30 tagar per 7 hari per akun, tagar dipilih hemat: sekitar 12 tagar umum per jenis bencana (misalnya banjir, gempa, longsor, karhutla, puting beliung) dan sisanya digilir untuk wilayah yang sedang punya kejadian aktif. Penarik TikTok tidak boleh mencoba mengakali login atau verifikasi; bila halaman meminta login, tarikan untuk tagar itu dicatat gagal dan dilewati.

## 3.10 Biaya: Rp113 ribu per bulan ditambah Rp178 ribu sekali di awal

Biaya rutin sistem sekitar Rp113 ribu per bulan, hanya untuk model bahasa. Biaya sekali di awal sekitar Rp178 ribu untuk uji balik pemilihan model. Jumlah tahun pertama sekitar Rp1,5 juta, turun hampir 99 persen dibandingkan rancangan awal yang menyewa server, memakai X, dan membaca semua kabar dengan model berbayar.

Tabel 3.9. Butir rancangan awal yang tidak diperlukan

| Butir | Biaya per bulan pada rancangan awal | Gunanya dulu | Pengganti |
| --- | ---: | --- | --- |
| Penarik pihak ketiga | 7.408.000 | Instagram di luar batas 30 tagar per minggu, TikTok tanpa peramban sendiri, Facebook | Tagar Instagram terpilih; penarik TikTok di Mac mini; halaman Facebook lewat jalur resmi Meta |
| Server virtual | 1.000.000 sampai 2.000.000 | Menjalankan penarik dan peramban TikTok 24 jam | Mac mini kantor |
| Cloudflare Workers Paid | 412.000 sampai 825.000 | Kelebihan kuota D1 bila tiap kabar menjadi baris D1 | Kabar disimpan di Mac mini |
| Verifikator tambahan | 24.000.000 | Memeriksa sinyal 24 jam | Piket Pusdalops yang sudah ada |
| Akses X | 3.712.000 sampai 12.375.000 | Memantau X tiap 5 menit | Ditunda sampai sistem stabil |
| Claude untuk semua kabar dan ringkasan rutin | 2.841.000 sampai 7.218.000 | Membaca 20.000 sampai 60.000 kabar per hari dan meringkas tiap 30 menit | Model murah hanya untuk kabar yang lolos saringan; ringkasan rutin disusun program |

Sumber: Lampiran A kajian 20 November 2026; telaah repositori Centurisk97.

Tabel 3.10. Rencana anggaran biaya (rupiah)

| Butir | Per bulan | Sekali di awal |
| --- | ---: | ---: |
| Penggolongan dengan model murah (batas atas: DeepSeek V4.1 Flash) | 95.000 | 0 |
| Ringkasan kandidat kejadian baru, model yang sama | 3.000 | 0 |
| Biaya isi saldo OpenRouter | 5.000 | 0 |
| Uji balik lima model pada contoh 50.000 kabar arsip | 0 | 178.000 |
| Mac mini, Cloudflare paket gratis, GitHub Actions, bot WhatsApp, piket | 0 | 0 |
| Cadangan 10 persen | 10.000 | 0 |
| Jumlah | 113.000 | 178.000 |
| Jumlah tahun pertama (12 bulan ditambah biaya sekali) | 1.534.000 | |

Sumber: perhitungan kajian ini. Rincian di Lampiran A.

Bila uji balik memilih Qwen3.7 Flash, biaya rutin turun menjadi sekitar Rp29 ribu per bulan. Angka per bulan berlaku untuk hari biasa. Saat bencana besar, jumlah kabar dapat naik beberapa kali lipat; bila rata-rata sebulan naik menjadi 10.000 kabar per hari, biaya penggolongan menjadi sekitar Rp317 ribu. Saldo OpenRouter diisi prabayar Rp150 ribu per bulan, cukup untuk rata-rata sekitar 4.700 kabar per hari. Bila saldo habis sebelum akhir bulan, sistem tidak berhenti: penggolongan pindah ke model lokal di Mac mini tanpa biaya sampai saldo diisi ulang. Tagihan tidak pernah melampaui saldo yang diisi. Pengembangan dikerjakan swakelola oleh Tim Sus IT BNPB, sehingga tidak dihitung sebagai biaya tambahan.

## 3.11 X ditunda sampai sistem stabil

X tidak dipantau pada tahap ini. Berbeda dengan sumber lain, biaya X dihitung dari jumlah post yang terbaca, bukan dari berapa kali sistem menarik. Menarik lebih jarang tidak membuat X lebih murah bila semua post yang cocok tetap terbaca. Jumlah post berbahasa Indonesia yang memuat kata bencana per hari belum diketahui dan dapat mencapai ribuan saat musim hujan.

Tabel 3.11. Biaya X menurut jumlah post terbaca

| Post terbaca per hari | Biaya per bulan (Rp) |
| ---: | ---: |
| 200 | 495.000 |
| 400 | 990.000 |
| 1.000 | 2.475.000 |
| 10.000 | 24.750.000 |

Sumber: perhitungan kajian ini dengan tarif US$0,005 per post dan kurs Rp16.500; tarif X perlu diperiksa ulang [BELUM TERVERIFIKASI].

Bila sistem sudah stabil dan pimpinan ingin menambah X, langkahnya: (1) X ditarik tiap 3 jam, terpisah dari sumber gratis yang tetap tiap 15 menit; (2) tiap tarikan dibatasi, misalnya 10 post terbaru per jenis bencana; (3) kueri membuang unggahan ulang dan balasan dan hanya mengambil bahasa Indonesia, atau dibatasi pada daftar akun BPBD, BMKG, pemerintah daerah, dan media lokal; (4) sebelum dipakai, volume diukur selama tiga hari dengan batas belanja US$5 (sekitar Rp82 ribu); (5) batas belanja bulanan dikunci di konsol X.

## 3.12 Ketepatan diukur dari keputusan piket, tanpa pelabelan terpisah

Ketepatan sistem tidak perlu diukur dengan pelabelan kabar terpisah sebelum sistem berjalan. Setiap notifikasi sudah diperiksa piket, sehingga kekeliruan penggolongan tidak langsung masuk ke data resmi. Ketepatan diukur dari dua hal yang tersedia tanpa kerja tambahan:

1. keputusan piket (benar, salah, atau ganda) atas setiap sinyal, yang tersimpan otomatis di dashboard; dari sini terlihat persen sinyal yang benar per sumber, per jenis bencana, dan per model bahasa;
2. uji balik berita arsip terhadap logbook Pusdalops: apakah kejadian di logbook muncul sebagai sinyal, berapa jam lebih awal, dan berapa sinyal yang ternyata bukan kejadian. Uji yang sama dipakai untuk memilih model bahasa (Subbab 3.7).

Bila keputusan piket menunjukkan banyak sinyal salah pada satu jenis bencana atau satu sumber, ambang dan perintah penggolongannya diperbaiki pada minggu berikutnya.

## 3.13 Dashboard pemantauan dan notifikasi kejadian baru

Hasil pemantauan disajikan di dua tempat: dashboard pemantauan untuk semua sinyal, dan notifikasi WhatsApp yang khusus untuk kandidat kejadian baru. Pemisahan ini menjaga notifikasi tetap jarang dan penting, sehingga piket tidak terbiasa mengabaikannya.

### 3.13.1 Dashboard pemantauan

Dashboard memuat semua sinyal, baik yang menyangkut kejadian baru maupun kejadian yang sudah ada di Buku Besar Kejadian. Gambar 3.5 adalah sketsa layarnya.

![Gambar 3.5. Sketsa layar dashboard pemantauan](gbr/sketsa-dashboard.png)

Sumber: rancangan kajian ini. Sketsa menunjukkan susunan, bukan tampilan akhir; tampilan akhir mengikuti sistem desain Centurisk97.

Tabel 3.12. Bagian dashboard dan isinya

| Bagian | Isi |
| --- | --- |
| Angka ringkas | Jumlah sinyal hari ini, kandidat kejadian baru yang menunggu diperiksa, sinyal yang sudah dikonfirmasi, dan jumlah sumber yang berhasil ditarik |
| Peta sinyal | Titik per kabupaten, berwarna menurut status: kandidat kejadian baru, pantau, kabar pendukung kejadian yang sudah ada, dan terkonfirmasi |
| Antrean periksa | Daftar sinyal yang perlu diputuskan piket, kandidat kejadian baru di urutan teratas |
| Rincian sinyal | Ringkasan otomatis, daftar kabar asli dengan tautannya, data alam di sekitar lokasi, dan tombol keputusan: benar, salah, atau ganda |
| Rapor sumber | Jumlah kabar per sumber, sumber yang sedang gagal ditarik, waktu tanda hidup terakhir Mac mini, dan persen sinyal benar per sumber |

Sumber: rancangan kajian ini.

### 3.13.2 Aturan notifikasi

Notifikasi WhatsApp dikirim hanya untuk kandidat kejadian baru, yaitu sinyal berstatus "perlu dicek segera" yang tidak cocok dengan kejadian mana pun di Buku Besar Kejadian. Kabar tentang kejadian yang sudah tercatat cukup tampil di dashboard sebagai kabar pendukung.

Tabel 3.13. Aturan kirim notifikasi

| Aturan | Isi |
| --- | --- |
| Kapan dikirim | Sinyal lolos ambang "perlu dicek segera" dan tidak cocok dengan kejadian di Buku Besar Kejadian |
| Penerima | Piket Pusdalops yang sedang bertugas. BPBD dan pimpinan tidak menerima notifikasi dari sinyal yang belum diperiksa |
| Sekali per kejadian | Satu kandidat kejadian hanya dikirim sekali. Kabar baru tentang kandidat yang sama menambah isi dashboard, tidak mengirim pesan baru |
| Satu pengecualian | Kejadian yang sudah tercatat dapat dikirim ulang satu kali bila kabar menyebut korban jiwa atau pengungsian yang belum ada di Buku Besar, paling banyak sekali per 6 jam per kejadian |
| Batas kirim | Paling banyak 10 notifikasi per jam; sisanya digabung menjadi satu pesan ringkasan |
| Isi pesan | Jenis bencana, kabupaten, jumlah sumber, waktu kabar pertama, ada tidaknya data alam yang cocok, dan tautan ke rincian sinyal di dashboard. Tanpa nama akun warga dan tanpa isi kabar asli |
| Tindak lanjut | Piket memutuskan benar, salah, atau ganda di dashboard. Notifikasi yang belum diputuskan dalam 30 menit diingatkan sekali ke piket yang sama |

Sumber: rancangan kajian ini.

Contoh isi notifikasi:

> Kandidat kejadian baru: banjir, Kabupaten Bekasi, Jawa Barat. Empat sumber berdiri sendiri sejak 14.20 WIB, dua di antaranya video dari lokasi. Data alam: hujan lebat menurut BMKG. Belum ada di Buku Besar Kejadian. Periksa di dashboard: tautan rincian sinyal.

Pengecualian korban jiwa dan pengungsian dibuat karena kabar itu dapat mengubah tingkat penanganan kejadian yang sudah tercatat, dan sering muncul di media sosial lebih dulu daripada pemutakhiran laporan resmi.

## 3.14 Tahapan implementasi: berjalan dalam dua minggu

Sistem dapat berjalan dalam dua minggu, dan seluruh tahapan selesai dalam empat minggu. Jadwal sependek ini mungkin karena pipeline berita, penarik TikTok, penentu wilayah, pencocok kejadian, bot WhatsApp, dan Mac mini sudah ada. Satu-satunya hal di luar kendali BNPB adalah lama persetujuan izin dari Meta untuk Instagram, Threads, dan halaman Facebook, sehingga izin itu diajukan pada hari pertama dan ketiga sumber itu menyusul begitu izin turun. Gambar 3.6 menunjukkan urutannya.

![Gambar 3.6. Tahapan implementasi empat minggu](gbr/tahapan.png)

Sumber: rancangan kajian ini.

- Hari 1 sampai 2: keputusan pimpinan; akun Instagram Business resmi; pengajuan izin Meta untuk Instagram, Threads, dan halaman Facebook; akun OpenRouter atas nama lembaga dengan saldo prabayar.
- Minggu 1: berita untuk semua jenis bencana dan TikTok mulai ditarik di Mac mini dengan pipeline yang sudah ada; uji balik lima model bahasa pada arsip berita.
- Minggu 2: sinyal kejadian, dashboard pemantauan versi awal, notifikasi WhatsApp kejadian baru, lapis cadangan, dan tanda hidup. Pada akhir minggu ini sistem berjalan.
- Minggu 3 sampai 4: sistem berjalan berdampingan dengan piket; Instagram, Threads, dan halaman Facebook masuk begitu izin Meta turun; penilaian hasil dan keputusan langkah berikutnya pada akhir minggu keempat, termasuk apakah X perlu diukur.
