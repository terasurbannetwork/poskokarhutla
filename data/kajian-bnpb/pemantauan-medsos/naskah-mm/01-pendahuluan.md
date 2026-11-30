# BAB 1 Pendahuluan

## 1.1 Latar

Pada jam-jam pertama sesudah bencana, kabar paling awal sering datang dari warga yang mengunggah foto atau video, dari akun media lokal, dan dari portal berita daerah. Laporan resmi BPBD ke Pusdalops BNPB biasanya baru tiba sesudah petugas daerah turun ke lokasi dan mengumpulkan data. Selisih waktu itu berarti BNPB kadang mengetahui kejadian dari pemberitaan, bukan dari sistemnya sendiri.

Pemantauan media sosial untuk bencana bukan gagasan baru. Penelitian tentang gempa di Jepang menunjukkan bahwa unggahan di Twitter dapat mendeteksi gempa lebih cepat daripada pengumuman resmi di sebagian kasus. Survei pengolahan unggahan media sosial saat darurat merangkum cara menyaring, mengelompokkan, dan memverifikasi kabar dalam jumlah besar. Di Indonesia, PetaBencana.id memetakan laporan banjir dari warga yang melapor lewat media sosial dan aplikasi pesan.

Sistem Centurisk97 sudah punya sebagian bahannya. Pipeline berita karhutla menarik judul dan cuplikan dari Google News, menentukan wilayah, dan mengelompokkan artikel menjadi cerita. Penarik TikTok mengambil keterangan video dari tagar karhutla lewat peramban tanpa login. Bot WhatsApp sudah berjalan di Mac mini kantor yang menyala 24 jam. Semua bagian itu baru melayani karhutla, dan belum ada yang memberi peringatan kejadian baru kepada piket.

Kajian sebelumnya (20 November 2026) mengusulkan Paket Mulai seharga Rp8,8 juta per bulan dan Paket Lengkap seharga Rp59,2 juta per bulan. Pimpinan menilai biaya itu terlalu besar untuk tahap awal dan meminta sistem yang sederhana, hemat, tetapi tetap andal. Kajian ini menyusun ulang rancangan dengan batas itu.

## 1.2 Masalah

Masalahnya ada empat. Pertama, kabar tersebar di banyak platform dengan aturan akses yang berbeda dan berubah; harga API X, misalnya, berubah beberapa kali sepanjang 2026, dan Meta mencabut akses grup Facebook pada 2024. Kedua, jumlah kabar sangat besar dan sebagian besar bukan laporan kejadian baru, melainkan kabar ulang, doa, kabar lama, atau hoaks. Ketiga, BNPB belum punya alur yang menentukan siapa yang memeriksa kabar itu dan apa tindak lanjutnya. Keempat, sistem harus berjalan dengan anggaran sangat kecil tanpa menjadi rapuh.

## 1.3 Pertanyaan penelitian

1. Platform dan portal berita mana yang dapat dipantau, dengan cara apa, dan dengan batas apa?
2. Rancangan sistem paling sederhana seperti apa yang tetap efektif mengubah kabar menjadi sinyal kejadian bagi piket Pusdalops, dan tetap berjalan bila satu bagiannya gagal?
3. Seberapa cepat sistem itu dapat bekerja, dan apa yang membatasinya?
4. Berapa biaya terendahnya, dan bagaimana tahapan implementasinya?

## 1.4 Tujuan dan manfaat

Kajian ini bertujuan memberi dasar keputusan untuk membangun alat pemantauan kabar kebencanaan dengan biaya serendah mungkin. Manfaatnya adalah deteksi lebih awal atas kejadian yang belum dilaporkan, pemeriksaan silang atas laporan yang sudah masuk, dan gambaran kebutuhan warga di lokasi kejadian.

## 1.5 Batas kajian

Kajian ini adalah kajian rancangan, bukan uji coba. Harga dan aturan akses diambil dari laman resmi platform, daftar harga OpenRouter, dan ulasan pihak ketiga per November 2026. Volume kabar per hari adalah perkiraan yang belum diukur pada semua jenis bencana. Mutu model bahasa murah untuk kabar berbahasa Indonesia belum diuji. Kajian ini tidak membahas pemantauan grup tertutup, pesan pribadi, atau akun yang memerlukan login, karena ketiganya di luar batas yang sah dan etis bagi lembaga pemerintah.

## 1.6 Susunan laporan

Bab 2 menjelaskan metode. Bab 3 menjawab empat pertanyaan penelitian berurutan, termasuk rancangan sistem, lapis cadangan, alur verifikasi, dan rencana anggaran biaya. Bab 4 membahas risiko, aspek hukum, dan keterbatasan. Bab 5 memuat kesimpulan dan rekomendasi. Rincian anggaran ada di Lampiran A, dan daftar istilah di Lampiran B.
