# BAB 1 Pendahuluan

Kajian Pemantauan Kabar Kebencanaan (20 November 2026) mengusulkan Paket Mulai seharga Rp8.761.000 per bulan dan Paket Lengkap seharga Rp59.209.000 per bulan. Pimpinan menilai biaya itu terlalu besar dan meminta sistem yang sederhana, hemat, tetapi tetap andal. Pimpinan juga memutuskan empat hal: verifikator tambahan tidak diadakan, Mac mini kantor dipakai sebagai mesin, penarik pihak ketiga dan Cloudflare berbayar perlu dibuktikan perlu atau dicoret, dan model bahasa dicari yang murah, termasuk model dari Tiongkok dan dari OpenRouter.

Kajian ini menjawab tiga pertanyaan: susunan paling sederhana apa yang tetap memenuhi rancangan awal, model bahasa murah mana yang layak, dan bagaimana sistem tetap berjalan bila satu bagian gagal. Model sinyal kejadian, alur verifikasi oleh piket Pusdalops, dashboard, dan aturan notifikasi WhatsApp tidak berubah dari kajian sebelumnya.

# BAB 2 Metode

Setiap butir biaya Paket Mulai dan Paket Lengkap diperiksa: apa gunanya, apakah sudah ada pengganti di sistem Centurisk97, dan apa akibatnya bila dicoret. Kemampuan yang sudah ada diperiksa langsung di repositori: penarik TikTok lewat peramban lokal, pipeline berita, bot WhatsApp di Mac mini, dan pemakaian Cloudflare.

Harga model bahasa dibaca dari daftar model OpenRouter pada 26 November 2026, ditambah harga Claude Haiku 5.5 dari Anthropic sebagai pembanding. Biaya dihitung untuk volume yang sama dengan kajian sebelumnya sesudah disaring: 3.000 kabar per hari, dikirim 20 kabar per permintaan. Kurs Rp16.500 per dolar Amerika Serikat.

Mutu model tidak dinilai dari klaim penyedia. Model dipilih lewat uji balik pada arsip berita terhadap logbook Pusdalops, sesuai keputusan sebelumnya bahwa tidak ada pelabelan data uji terpisah.

# BAB 3 Hasil

## 3.1 Lima butir mahal tidak diperlukan

Kelima butir termahal di rancangan awal punya pengganti yang sudah dimiliki BNPB, atau dapat dihilangkan tanpa mengubah alur.

Tabel 3.1. Butir yang dicoret, gunanya dulu, dan penggantinya

| Butir | Biaya per bulan | Gunanya dulu | Pengganti |
| --- | ---: | --- | --- |
| Penarik pihak ketiga | 7.408.000 | Instagram di luar batas 30 tagar per minggu, TikTok tanpa peramban sendiri, Facebook | Instagram Graph API dengan tagar terpilih; penarik TikTok yang sudah ada di Mac mini; halaman Facebook lewat jalur resmi Meta (Subbab 3.5) |
| Server virtual | 1.000.000 sampai 2.000.000 | Menjalankan penarik dan peramban TikTok 24 jam | Mac mini kantor yang sudah menyala 24 jam |
| Cloudflare Workers Paid | 412.000 sampai 825.000 | Kelebihan kuota D1 dan R2 bila tiap kabar menjadi baris D1 | Kabar disimpan di Mac mini; Cloudflare hanya menerima sinyal dan keputusan piket |
| Verifikator tambahan | 24.000.000 | Memeriksa sinyal 24 jam | Piket Pusdalops yang sudah ada |
| Claude Haiku dan Sonnet untuk semua kabar dan ringkasan rutin | 2.841.000 sampai 7.218.000 | Klasifikasi 20.000 sampai 60.000 kabar per hari dan ringkasan tiap 30 menit | Model murah hanya untuk kabar yang lolos saringan; ringkasan rutin disusun program |

Sumber: Lampiran A kajian 20 November 2026; telaah repositori Centurisk97.

Batas 30 tagar Instagram per minggu cukup bila dipakai hemat: sekitar 12 tagar umum per jenis bencana (misalnya banjir, gempa, longsor, karhutla, puting beliung) dan sisanya digilir untuk wilayah yang sedang punya kejadian aktif. Kabar Instagram yang tidak memakai tagar itu umumnya tetap tertangkap lewat berita, TikTok, atau Threads.

## 3.2 Satu mesin, empat tugas

Semua tugas berjalan di Mac mini kantor (M4, memori 16 GB), yang sudah menyala 24 jam dan menjalankan bot WhatsApp. Gambar susunan dan alur keputusan sama dengan kajian sebelumnya; yang berubah hanya tempat menjalankannya.

Tabel 3.2. Susunan sistem

| Tugas | Isi | Tempat | Selang |
| --- | --- | --- | --- |
| Tarik | Satu penarik per sumber: RSS portal, Google News RSS, GDELT, Instagram Graph API, Threads API, halaman Facebook terpilih setelah izin Meta, halaman tagar TikTok | Mac mini | 15 menit; TikTok 30 menit |
| Olah | Buang duplikat, saring kata, tentukan wilayah (mesin yang sudah ada), lalu klasifikasi oleh model bahasa | Mac mini | Tiap selesai tarik |
| Sinyal | Kelompokkan kabar per jenis bencana dan kabupaten dalam jendela 3 jam; cocokkan dengan Buku Besar Kejadian | Mac mini | Tiap selesai olah |
| Sajikan | Kirim sinyal ke R2 untuk dashboard; simpan keputusan piket di D1; kirim notifikasi kandidat kejadian baru lewat bot WhatsApp | Mac mini ke Cloudflare paket gratis | Tiap ada sinyal baru |

Sumber: rancangan kajian ini.

Kabar mentah disimpan di basis data berkas di Mac mini selama 30 hari lalu dihapus, dan tidak pernah dikirim ke repositori publik. Setiap penarik berjalan sendiri, sehingga satu sumber yang gagal tidak menghentikan sumber lain.

## 3.3 Model bahasa murah: biayanya Rp24 ribu sampai Rp106 ribu per bulan

Model murah di OpenRouter berbiaya Rp24 ribu sampai Rp106 ribu per bulan untuk tugas klasifikasi ini. Model dari Tiongkok tidak otomatis lebih murah: Claude Haiku 5.5 dengan cache instruksi (Rp79 ribu) lebih murah daripada DeepSeek V4.1 Flash dan GLM-5.3 Flash, dan yang jelas lebih murah hanya Qwen3.7 Flash, gpt-oss-120b, dan Gemma 4 26B. Tabel 3.3 membandingkan biayanya untuk 3.000 kabar per hari.

Tabel 3.3. Biaya klasifikasi 3.000 kabar per hari per model (harga 26 November 2026)

| Model | Pembuat | Harga masukan per juta token (US$) | Harga keluaran per juta token (US$) | Biaya per bulan (Rp) | Catatan |
| --- | --- | ---: | ---: | ---: | --- |
| Qwen3.7 Flash | Alibaba, Tiongkok | 0,03 | 0,13 | 24.000 | Termurah; model bernalar, mode nalar harus dimatikan supaya token keluaran tidak membengkak |
| gpt-oss-120b | OpenAI, bobot terbuka | 0,05 | 0,25 | 43.000 | Bobot terbuka, banyak penyedia |
| Gemma 4 26B | Google, bobot terbuka | 0,076 | 0,255 | 54.000 | Ada versi gratis dengan batas pemakaian |
| DeepSeek V4.1 Flash | DeepSeek, Tiongkok | 0,14 | 0,42 | 95.000 | Dipakai sebagai batas atas anggaran |
| GLM-5.3 Flash | Z.ai, Tiongkok | 0,15 | 0,50 | 106.000 | Versi antrean (batch) jauh lebih murah tetapi lambat |
| Claude Haiku 5.5 (pembanding) | Anthropic | 0,10 | 0,50 | 79.000 | Dengan cache instruksi; dari kajian Opsi Biaya Rendah |
| Model lokal di Mac mini | Bobot terbuka sekitar 8 miliar parameter | 0 | 0 | 0 | Cadangan; lebih lambat dan kurang teliti |

Sumber: daftar model OpenRouter, dibaca 26 November 2026; perhitungan di Lampiran A.

Harga bukan satu-satunya ukuran. Kelima model berbayar diuji dengan cara yang sama: arsip berita satu sampai dua tahun dijalankan lewat sistem dengan tiap model, lalu dihitung berapa kejadian di logbook Pusdalops yang muncul sebagai sinyal dan berapa sinyal yang bukan kejadian. Model dengan hasil terbaik dipakai sebagai model utama, dan model terbaik kedua dari pembuat lain dipakai sebagai model kedua. Uji ini diulang tiap tiga bulan, karena harga dan model baru berganti cepat.

Kabar yang dikirim ke model hanya berisi teks kabar dan nama wilayah, tanpa nama akun dan tanpa tautan. Kabar itu sendiri adalah konten publik. Di OpenRouter, penyedia dapat dibatasi pada yang tidak memakai data untuk pelatihan. Bila pimpinan tidak mengizinkan teks kabar keluar sama sekali, model lokal di Mac mini dapat menjadi model utama dengan biaya Rp0, dengan akibat klasifikasi lebih lambat dan lebih sering keliru.

## 3.4 Empat lapis cadangan supaya sistem tetap berjalan

Sistem dirancang agar tidak ada satu kegagalan yang membuat kabar hilang atau pemantauan berhenti diam-diam.

Tabel 3.4. Lapis cadangan

| Bagian | Bila gagal | Cadangan |
| --- | --- | --- |
| Model utama | Penyedia lambat, galat, atau saldo habis | Model kedua dari pembuat lain lewat OpenRouter |
| Model kedua | Ikut gagal | Model lokal di Mac mini, sekitar 8 miliar parameter |
| Model lokal | Mac mini sedang sibuk membuat laporan harian | Kabar tampil dengan golongan dari penyaring kata saja, ditandai "belum digolongkan model", lalu digolongkan ulang saat model kembali |
| Penarik di Mac mini | Mac mini mati atau internet kantor putus | GitHub Actions menarik berita tiap jam sebagai cadangan, gratis karena repositori publik |
| Pemantau kesehatan | Penarik berhenti tanpa galat | Mac mini mengirim tanda hidup ke R2 tiap putaran; pemeriksa di GitHub Actions gagal bila tanda hidup lebih tua dari 30 menit, dan GitHub otomatis mengirim surel ke pemilik repositori; dashboard menampilkan peringatan yang sama |

Sumber: rancangan kajian ini.

Kabar tidak pernah dibuang karena model gagal. Paling buruk, piket melihat kabar dengan golongan kasar dari penyaring kata.

## 3.5 Facebook: hanya halaman publik yang dapat dipantau, grup tidak

Facebook masih paling banyak dipakai di daerah, terutama halaman BPBD, pemerintah daerah, media lokal, dan grup informasi warga per kota atau kecamatan. Namun Meta tidak menyediakan jalur resmi untuk mencari post publik Facebook berdasarkan kata kunci, dan isi grup sudah tidak dapat dibaca aplikasi luar. Tabel 3.5 merangkum jalur yang diperiksa pada dokumentasi Meta.

Tabel 3.5. Jalur akses Facebook menurut dokumentasi Meta (dibaca 26 November 2026)

| Jalur | Yang dapat dibaca | Syarat | Biaya | Penilaian |
| --- | --- | --- | --- | --- |
| Akses konten halaman publik (Page Public Content Access) di Graph API | Post, komentar publik, dan data dasar dari halaman publik yang disebut satu per satu | Lolos tinjauan aplikasi Meta dan verifikasi bisnis; Meta dapat meminta perjanjian tambahan | Tidak tercantum | Layak untuk daftar halaman BPBD, pemerintah daerah, dan media lokal; tidak dapat mencari kata kunci |
| Groups API | Tidak ada | Dicabut Meta pada Graph API versi 19.0 (Januari 2024), berlaku untuk semua versi sejak 22 April 2024 | Tidak ada | Grup tidak dapat dipantau lewat jalur resmi |
| Meta Content Library dan API-nya | Post publik di halaman, grup, dan acara Facebook, serta Instagram, Threads, dan saluran WhatsApp; pencarian kata kunci sampai 100.000 hasil per kueri; disebut hampir real time | Peneliti dari lembaga akademik atau lembaga nirlaba berorientasi riset; ditinjau lembaga independen (CASD atau ICPSR) | Gratis | Tidak cocok untuk operasi: data hanya boleh diolah di lingkungan riset Meta dan tidak boleh diunduh atau diekspor, sehingga tidak dapat disambungkan ke dashboard piket |
| Penarik pihak ketiga | Sebagian halaman dan post publik | Wilayah abu-abu syarat layanan | Berbayar | Dicoret, sama dengan Subbab 3.1 |

Sumber: dokumentasi Meta for Developers dan Meta Transparency Center; rincian di Daftar Pustaka.

Usulannya dua langkah. Pertama, izin akses konten halaman publik diajukan bersamaan dengan izin Instagram dan Threads, karena ketiganya memakai aplikasi Meta dan verifikasi bisnis yang sama. Bila disetujui, sistem membaca daftar halaman Facebook BPBD provinsi dan kabupaten, pemerintah daerah, dan media lokal tiap 15 menit di Mac mini, tanpa biaya tambahan. Daftar halaman disusun dari akun resmi dan diperbarui tiap bulan. Kabar dari halaman ini masuk sebagai sumber berita atau instansi dalam model sinyal.

Kedua, Meta Content Library dapat diajukan lewat perguruan tinggi mitra BNPB untuk riset, misalnya mengukur seberapa sering kabar bencana muncul lebih dulu di grup Facebook dibandingkan di sumber yang dipantau sistem. Hasil riset itu menunjukkan besar celah yang tersisa, tetapi tidak menjadi bagian dari pemantauan harian.

Celah yang tetap ada adalah grup Facebook. Kabar dari grup baru tertangkap bila diberitakan portal lokal, diunggah ulang ke Instagram atau TikTok, atau dilaporkan warga lewat kanal resmi BNPB. Celah ini tidak ditutup dengan penarik berlogin atau akun samaran, karena melanggar syarat layanan Meta dan berisiko bagi nama BNPB.

## 3.6 Biaya: Rp113 ribu per bulan ditambah sekitar Rp180 ribu sekali di awal

Biaya rutin hanya untuk model bahasa. Biaya satu kali hanya untuk uji balik pemilihan model.

Tabel 3.6. Rencana anggaran biaya (rupiah)

| Butir | Per bulan | Sekali di awal |
| --- | ---: | ---: |
| Klasifikasi model murah (batas atas: DeepSeek V4.1 Flash) | 95.000 | 0 |
| Ringkasan kandidat kejadian baru, model yang sama | 3.000 | 0 |
| Biaya isi saldo OpenRouter | 5.000 | 0 |
| Uji balik lima model pada contoh 50.000 kabar arsip | 0 | 178.000 |
| Mac mini, Cloudflare paket gratis, GitHub Actions, bot WhatsApp, piket | 0 | 0 |
| Cadangan 10 persen | 10.000 | 0 |
| Jumlah | 113.000 | 178.000 |
| Jumlah tahun pertama (12 bulan ditambah biaya sekali) | 1.534.000 | |
| Pembanding: Paket Mulai per bulan | 8.761.000 | |

Sumber: perhitungan kajian ini. Rincian di Lampiran A.

Bila uji balik memilih Qwen3.7 Flash, biaya rutin turun menjadi sekitar Rp29 ribu per bulan. Bila uji balik dijalankan pada seluruh arsip (sekitar 200.000 kabar, perkiraan) dan bukan contoh 50.000 kabar, biaya sekali di awal naik menjadi sekitar Rp713 ribu.

Angka per bulan berlaku untuk hari biasa, yaitu sekitar 3.000 kabar per hari sesudah disaring. Saat bencana besar, jumlah kabar dapat naik beberapa kali lipat. Bila rata-rata sebulan naik menjadi 10.000 kabar per hari, biaya klasifikasi menjadi sekitar Rp317 ribu. Saldo OpenRouter diisi prabayar Rp150 ribu per bulan, cukup untuk rata-rata sekitar 4.700 kabar per hari. Bila saldo habis sebelum akhir bulan, sistem tidak berhenti: klasifikasi pindah ke model lokal di Mac mini tanpa biaya, dengan ketelitian lebih rendah, sampai saldo diisi ulang. Tagihan tidak pernah melampaui saldo yang diisi.

## 3.7 X ditunda sampai sistem stabil

X tidak dipantau pada tahap ini. Berbeda dengan sumber lain, biaya X dihitung dari jumlah post yang terbaca (sekitar US$0,005 per post), bukan dari berapa kali sistem menarik. Menarik lebih jarang tidak membuat X lebih murah bila semua post yang cocok tetap terbaca. Jumlah post berbahasa Indonesia yang memuat kata bencana per hari belum diketahui dan dapat mencapai ribuan saat musim hujan.

Tabel 3.7. Biaya X menurut jumlah post terbaca

| Post terbaca per hari | Biaya per bulan (Rp) |
| ---: | ---: |
| 200 | 495.000 |
| 400 | 990.000 |
| 1.000 | 2.475.000 |
| 10.000 | 24.750.000 |

Sumber: perhitungan kajian ini dengan tarif US$0,005 per post dan kurs Rp16.500; tarif X perlu diperiksa ulang [BELUM TERVERIFIKASI].

Bila sistem sudah stabil dan pimpinan ingin menambah X, langkahnya: (1) X ditarik tiap 3 jam, terpisah dari sumber gratis yang tetap tiap 15 menit; (2) tiap tarikan dibatasi, misalnya 10 post terbaru per jenis bencana; (3) kueri membuang unggahan ulang dan balasan dan hanya mengambil bahasa Indonesia, atau dibatasi pada daftar akun BPBD, BMKG, pemerintah daerah, dan media lokal; (4) sebelum dipakai, volume diukur selama tiga hari dengan batas belanja US$5 (sekitar Rp82 ribu); (5) batas belanja bulanan dikunci di konsol X.

# BAB 4 Pembahasan

Sistem ini sederhana karena semuanya berada di satu mesin yang sudah ada dan memakai mesin pengolah yang sudah berjalan untuk berita karhutla. Tidak ada server baru, akun cloud baru selain OpenRouter, atau tenaga baru. Penghematan terbesar datang dari tiga keputusan: piket yang sudah ada memeriksa sinyal, Mac mini menggantikan server sewaan, dan model mahal hanya dipakai bila memang ada kabar yang perlu dibaca.

Risiko utamanya adalah Mac mini menjadi titik tunggal. Mac mini juga menjalankan bot WhatsApp dan pembuat laporan harian, sehingga model lokal dengan memori 16 GB hanya dipakai sebagai cadangan dan tidak dijalankan bersamaan dengan pembuat laporan. Bila Mac mini mati, berita tetap ditarik GitHub Actions, tetapi Instagram, Threads, TikTok, dan notifikasi WhatsApp berhenti sampai Mac mini menyala lagi, dan pemilik diberi tahu lewat surel. Bila risiko ini dinilai terlalu besar, satu-satunya tambahan yang disarankan adalah catu daya cadangan (UPS) untuk Mac mini dan modem.

Risiko kedua adalah ketergantungan pada model dan penyedia murah yang harganya cepat berubah. Risiko ini kecil karena tiap model dipanggil lewat perintah dan keluaran JSON yang sama, sehingga mengganti model cukup dengan mengganti satu nama di pengaturan, dan uji balik tiga bulanan menunjukkan kapan perlu diganti.

# BAB 5 Kesimpulan

1. Penarik pihak ketiga, server virtual, Cloudflare berbayar, dan verifikator tambahan tidak diperlukan. Mac mini kantor, penarik yang sudah ada, Cloudflare paket gratis, dan piket Pusdalops menggantikannya.
2. Model bahasa murah lewat OpenRouter berbiaya Rp24 ribu sampai Rp106 ribu per bulan untuk 3.000 kabar per hari. Model dipilih lewat uji balik terhadap logbook Pusdalops, bukan dari klaim penyedia.
3. Biaya sistem Rp113 ribu per bulan ditambah sekitar Rp178 ribu sekali di awal untuk uji model, atau Rp1,5 juta pada tahun pertama, turun hampir 99 persen dari Paket Mulai. X ditunda sampai sistem stabil karena biayanya bergantung pada jumlah post yang belum terukur.
4. Facebook hanya dapat dipantau lewat daftar halaman publik setelah izin Meta turun; grup Facebook tidak terjangkau jalur resmi dan tetap menjadi celah.
5. Empat lapis cadangan model, penarik berita cadangan di GitHub Actions, dan pemantau tanda hidup membuat sistem tidak berhenti diam-diam.
