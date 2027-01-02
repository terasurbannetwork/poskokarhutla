# Isi naskah paparan Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS, versi 6 bulan (Januari sampai Juni 2027).
# Sumber isi satu-satunya: deck Revisi 4 (6 Bulan) 121226, 10 slide, beserta spek/bangun_spek.py dan gambar/bangun_gambar.py (V=6).
# ((kurung ganda)) = petunjuk panggung, tidak dibacakan. Penyaji: Tim Ahli dan Tim Sus IT BNPB, kepada pimpinan BNPB.

NAMA = "Naskah Paparan Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS (6 Bulan) 211226"
JUDUL_DOK = "Naskah Paparan Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS, Timeline 6 Bulan"
DECK = ("D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/paparan/roadmap-jmrsl-hgs-2026-12-12/2026-12-12/Revisi 4/"
        "Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS (6 Bulan) 121226.pdf")
JUMLAH_SLIDE = 10
ACARA = "PAPARAN KEPADA PIMPINAN BADAN NASIONAL PENANGGULANGAN BENCANA"
SUB = "Roadmap Kerja Sama BNPB dengan JMRSL Universitas Chiba dan PT HGS, timeline 6 bulan, Januari sampai Juni 2027"
TANGGAL = "Jakarta, Desember 2026"
JUDUL_SAMPUL = "Naskah Paparan"
PENYAJI = ("Tim Ahli dan Tim Sus IT BNPB", "Badan Nasional Penanggulangan Bencana")

KUNCI = [
    r"tiga dari sembilan program", r"tiga program", r"lolos uji lapangan", r"Januari sampai Juni 2027",
    r"peta tanggap darurat", r"pelatihan analis", r"pemantauan gerak tanah", r"enam analis",
    r"dua laporan triwulanan", r"akhir Maret 2027", r"akhir Juni 2027", r"batas 24 jam",
    r"4 sampai 10 hari", r"empat syarat teknis", r"51\.591 dari 102\.384 rumah",
    r"penguasaan data", r"akurasi peta", r"nonkomersial", r"tiga keputusan",
    r"penanggung jawab", r"uji akurasi", r"telaah hukum bersama BRIN", r"KRIS",
    r"(?<=^)(?:Pertama|Kedua|Ketiga|Keempat),",
]

SAPA = [
    "Yang terhormat Bapak dan Ibu pimpinan Badan Nasional Penanggulangan Bencana,",
    "Bapak dan Ibu yang kami hormati,",
]

BAGIAN = [
{"label": "PEMBUKA", "judul": "Salam, Daftar Isi, dan Ringkasan", "pendek": "Pembuka", "kunci": "b0",
 "slide": [
  (1, "Sampul", "Salam dan maksud paparan", SAPA + [
   "",
   "Assalamu'alaikum warahmatullahi wabarakatuh, selamat pagi, dan salam sejahtera bagi kita semua.",
   "Kami dari Tim Ahli dan Tim Sus IT BNPB menyampaikan usulan roadmap kerja sama BNPB dengan Josaphat Microwave Remote Sensing Laboratory atau JMRSL di Universitas Chiba, Jepang, dan PT Herdento Global Solusi atau PT HGS, mitra JMRSL di Indonesia.",
   "Roadmap ini mencakup enam bulan, Januari sampai Juni 2027. Foto di sampul menunjukkan pesawat tanpa awak JX-1 milik JMRSL, pembawa radar yang mereka kembangkan.",
  ]),
  (2, "Daftar isi", "Empat bagian paparan", [
   "Paparan ini terdiri atas empat bagian: program kerja sama, timeline dan laporan, risiko dan mitigasi, serta keputusan yang kami mohonkan kepada pimpinan.",
  ]),
  (3, "Ringkasan", "Tiga program dengan syarat uji lapangan", [
   "Pesan utama paparan ini: BNPB dapat menjalankan tiga program JMRSL dan PT HGS dalam enam bulan, dengan syarat petanya lolos uji lapangan.",
   "Ketiga program itu adalah peta tanggap darurat dari radar satelit yang mulai Januari, serta pelatihan analis BNPB dan pemantauan gerak tanah yang mulai Februari. Program lain kami tempatkan sebagai tahap lanjutan atau kami pantau saja.",
   "Di bagian bawah slide tercantum timeline singkat, empat risiko utama, dan tiga keputusan yang kami mohonkan sampai Januari 2027. Rinciannya kami sampaikan pada slide berikutnya.",
  ]),
 ]},
{"label": "BAGIAN 01, SLIDE 4", "judul": "Program Kerja Sama", "pendek": "Program", "kunci": "b1",
 "slide": [
  (4, "Program kerja sama", "Tiga dari sembilan program mitra", [
   "JMRSL dan PT HGS memaparkan sembilan program kepada BNPB pada 1 Desember 2026. Kami mengelompokkannya menurut bukti dalam bahan mitra.",
   "Kelompok hijau sudah memiliki alat dan metode, dan kami usulkan berjalan Januari sampai Juni 2027. Pertama, peta tanggap darurat dari radar satelit; JMRSL sudah membuat peta banjir Aceh dan Sumatra 2025 serta gempa Flores 2026. Kedua, pelatihan enam analis BNPB dengan perangkat lunak JMRSLPro yang sudah mencapai versi 31. Ketiga, pemantauan gerak tanah di satu lokasi uji, kota pesisir atau gunung api.",
   "Kelompok oranye masih berupa prototipe, yaitu AI Disaster, indeks turbulensi, dan radar CP-SAR pada pesawat udara. Uji terbang radar pesawat terakhir dalam bahan mitra berlangsung pada Maret 2018. Kelompok ini menunggu keputusan pimpinan dalam Laporan 2.",
   "Kelompok abu-abu belum siap digunakan, yaitu penyemaian awan dari darat, radar pada balon stratosfer, dan mikrosatelit radar. BNPB cukup memantau perkembangannya. ((tunjuk kolom Kebutuhan BNPB))",
  ]),
 ]},
{"label": "BAGIAN 02, SLIDE 5 SAMPAI 6", "judul": "Timeline dan Laporan", "pendek": "Timeline", "kunci": "b2",
 "slide": [
  (5, "Timeline", "Enam bulan dalam dua triwulan", [
   "Timeline ini memuat lima kegiatan dari Desember 2026 sampai Juni 2027.",
   "Pada Desember, pimpinan menunjuk satu penanggung jawab. Triwulan pertama kami pakai untuk telaah hukum, penawaran harga, dan perjanjian, sekaligus uji akurasi peta Flores 2026 dan Aceh 2025. Seleksi enam analis dan penetapan lokasi uji gerak tanah juga berjalan pada triwulan ini.",
   "Triwulan kedua kami pakai untuk pelatihan analis, penggunaan peta pada bencana besar setelah lolos uji, pengolahan data gerak tanah, dan penyusunan usulan tahap lanjutan.",
   "Pimpinan menerima dua laporan triwulanan, pada akhir Maret dan akhir Juni 2027. Laporan kedua menjadi dasar keputusan kelanjutan kerja sama. ((tunjuk baris Keputusan pimpinan))",
  ]),
  (6, "Laporan triwulanan", "Isi dua laporan per kegiatan", [
   "Baris pada slide ini sama dengan baris pada timeline, sehingga pimpinan dapat membandingkan kondisi awal dengan hasil tiap laporan.",
   "Laporan 1 pada akhir Maret 2027 memuat perjanjian, hasil uji peta Flores dan Aceh, enam analis terpilih, dan satu lokasi uji. Keputusan yang kami mohonkan adalah penggunaan peta pada bencana berikutnya.",
   "Laporan 2 pada akhir Juni 2027 memuat perbandingan harga lisensi dengan perangkat lunak gratis, akurasi dan waktu kirim peta terhadap batas 24 jam, enam analis yang lulus pelatihan, peta gerak tanah pertama, dan usulan tahap lanjutan. Keputusannya adalah kelanjutan kerja sama.",
   "Setiap laporan berisi dua halaman: hasil kegiatan dan keputusan pada halaman pertama, lalu contoh peta, hasil uji, dan perubahan risiko pada halaman kedua.",
  ]),
 ]},
{"label": "BAGIAN 03, SLIDE 7 SAMPAI 8", "judul": "Risiko dan Mitigasi", "pendek": "Risiko", "kunci": "b3",
 "slide": [
  (7, "Kecepatan citra", "Citra ALOS dan syarat teknis BNPB", [
   "Grafik di kiri menunjukkan kapan citra radar tersedia setelah tiga bencana. Pada erupsi Lewotobi Laki-laki 2025, banjir dan longsor Aceh dan Sumatra 2025, serta gempa Flores 2026, citra ALOS untuk peta JMRSL baru tersedia 4 sampai 10 hari setelah kejadian. Citra radar lain, yaitu Sentinel-1 dan EOS-04, tersedia lebih cepat.",
   "Contoh di bawahnya berasal dari Meureudu, Aceh. JMRSL membandingkan citra April 2022 dengan citra Desember 2025. Selang 3,6 tahun membuat perubahan sebelum banjir dapat terhitung sebagai dampak.",
   "Karena itu BNPB mengajukan empat syarat teknis. Pertama, JMRSL memakai citra radar tercepat tanpa menunggu ALOS. Kedua, peta awal tersedia dalam 24 jam sejak citra tersedia. Ketiga, citra pembanding memakai yang terbaru. Keempat, peta lolos uji akurasi dengan data lapangan; untuk Flores, BNPB telah memverifikasi 51.591 dari 102.384 rumah per 8 September 2026.",
   "BRIN mengajukan permintaan citra untuk ketiga bencana ini. BNPB juga anggota Sentinel Asia dan dapat mengajukan permintaan sendiri.",
  ]),
  (8, "Risiko dan mitigasi", "Delapan risiko kerja sama", [
   "Kami mencatat delapan risiko. Tiga di antaranya bertingkat tinggi.",
   "Pertama, penguasaan data wilayah Indonesia oleh pihak luar, karena JMRSL dan PT HGS mengolah data dan situs JMRSL memuat laporannya secara terbuka. Mitigasinya, perjanjian menetapkan BNPB sebagai pemilik peta dan mewajibkan izin publikasi. Kedua, pelanggaran ketentuan nonkomersial Sentinel Asia, karena lisensi JMRSLPro berbayar. Mitigasinya, peta tanggap darurat tetap tanpa biaya dan BNPB hanya membayar pelatihan atau perangkat lunak. Ketiga, kesalahan peta dalam penyaluran bantuan. Mitigasinya, peta berstatus indikasi awal sampai uji Flores dan Aceh membuktikan akurasinya.",
   "Risiko tingkat sedang meliputi keterlambatan peta, ketergantungan pada satu laboratorium dan satu perusahaan, kegiatan sebelum izin lengkap, serta ketidakpastian biaya. Risiko tingkat rendah adalah tumpang tindih dengan InaRISK dan layanan BMKG. Setiap risiko memiliki usulan penanggung jawab di kolom kanan.",
  ]),
 ]},
{"label": "BAGIAN 04, SLIDE 9 SAMPAI 10", "judul": "Keputusan Pimpinan dan Penutup", "pendek": "Keputusan", "kunci": "b4",
 "slide": [
  (9, "Keputusan pimpinan", "Tiga keputusan dan tiga dokumen", [
   "Untuk memulai kerja sama pada Januari 2027, kami memohon tiga keputusan pimpinan.",
   "Pertama, Kepala BNPB menunjuk satu penanggung jawab pada Desember 2026 untuk mengoordinasikan kerja sama dan menyusun laporan triwulanan. Tanpa itu, mitra dapat menghubungi banyak unit dan hasilnya tidak tercatat.",
   "Kedua, Pusdatinkom dan Direktorat Koordinasi Pengendalian Operasi Darurat menjalankan uji akurasi peta Flores dan Aceh mulai Januari 2027, lalu melaporkan hasilnya pada akhir Maret 2027.",
   "Ketiga, Biro Hukum, Organisasi, dan Kerja Sama melakukan telaah hukum bersama BRIN mulai Januari 2027, sebagai dasar perjanjian data dan perizinan yang BNPB tandatangani pada akhir Maret 2027.",
   "Dari JMRSL dan PT HGS, BNPB memerlukan tiga dokumen pada Januari 2027: data digital peta Flores dan Aceh beserta metodenya, penawaran tertulis berisi harga dan hak BNPB atas data, serta profil dan legalitas PT HGS. ((tunjuk pita di bawah tabel))",
  ]),
  (10, "Penutup", "Terima kasih", [
   "Demikian usulan roadmap yang dapat kami sampaikan. Unit penanggung jawab, jumlah analis, dan jadwal dalam paparan ini masih berupa usulan dan menunggu arahan pimpinan.",
   "Atas perhatian Bapak dan Ibu pimpinan, kami mengucapkan terima kasih.",
   "Wassalamu'alaikum warahmatullahi wabarakatuh.",
  ]),
 ]},
]
