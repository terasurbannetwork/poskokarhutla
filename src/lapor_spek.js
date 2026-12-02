/* Spek isian Lapor Bencana BNPB (data/kajian-bnpb/lapor-ai, ALGORITMA A0).
   Jenis dan subjenis = Tabel 1 batang tubuh Rancangan Juklak Standar Data (standar-data-bencana/03-juklak-baru/naskah/01-batang-tubuh.md).
   ponytail: isian di bawah adalah subset awal Lampiran I (tahap Laporan awal) + satu isian khusus per jenis dari deck pemilik;
   tiket LA-01 menggantinya dengan berkas bangkitan scripts/lapor/spek.py dari Lampiran I dan III tanpa mengubah bentuk objek ini. */

/* sub: [nama, penjelasan awam]. Penjelasan untuk warga yang tidak hafal istilah (pemilik 19 Nov 2026: "warga umum mana tau gempa tektonik"). */
const S = (...p) => p.map(([nama, ket]) => ({nama, ket}));
export const JENIS = [
  {id: "banjir", label: "Banjir", ket: "Air menggenangi rumah, jalan, atau sawah", sub: S(
    ["Banjir luapan sungai", "Air sungai meluap ke permukiman atau sawah"],
    ["Banjir genangan", "Air hujan menggenang karena tidak bisa mengalir atau meresap"],
    ["Banjir bandang", "Air datang tiba-tiba dan deras, membawa lumpur, batu, atau kayu"],
    ["Banjir rob", "Air laut pasang masuk ke daratan di pesisir"],
    ["Banjir lahar", "Lumpur dan batu dari gunung api terbawa air hujan"],
    ["Banjir akibat tanggul, waduk, atau bendungan jebol", "Air keluar karena tanggul, waduk, atau bendungan rusak"])},
  {id: "longsor", label: "Tanah longsor", ket: "Tanah, lereng, atau tebing bergerak turun", sub: S(
    ["Longsoran", "Tanah atau lereng bergerak turun"],
    ["Jatuhan batuan", "Batu jatuh atau runtuh dari tebing"],
    ["Aliran bahan rombakan", "Campuran tanah, batu, dan air mengalir cepat menuruni lereng"],
    ["Gerakan tanah lambat", "Tanah retak atau bergeser pelan selama berhari-hari"])},
  {id: "abrasi", label: "Gelombang pasang dan abrasi", ket: "Ombak tinggi atau pantai terkikis", sub: S(
    ["Gelombang pasang", "Ombak tinggi menerjang pantai dan permukiman"],
    ["Abrasi pantai", "Garis pantai terkikis ombak sehingga daratan berkurang"])},
  {id: "cuaca", label: "Cuaca ekstrem", ket: "Angin kencang, puting beliung, atau hujan es", sub: S(
    ["Puting beliung", "Angin berputar kencang dari awan gelap, berlangsung singkat"],
    ["Angin kencang", "Angin keras bertiup lama tanpa berputar"],
    ["Siklon tropis", "Badai besar dari laut, angin dan hujan lebat berhari-hari"],
    ["Hujan es", "Butiran es jatuh bersama hujan"],
    ["Suhu udara ekstrem", "Udara jauh lebih panas atau dingin dari biasanya"])},
  {id: "kekeringan", label: "Kekeringan", ket: "Kekurangan air dalam waktu lama", sub: S(
    ["Kekeringan meteorologis", "Hujan jauh lebih sedikit dari biasanya dalam waktu lama"],
    ["Kekeringan pertanian", "Tanaman layu atau gagal panen karena kurang air"],
    ["Kekeringan hidrologis", "Sumur, sungai, atau waduk mengering"])},
  {id: "karhutla", label: "Kebakaran hutan dan lahan", ket: "Api di hutan, kebun, ladang, atau gambut", sub: S(
    ["Kebakaran hutan", "Api membakar kawasan hutan"],
    ["Kebakaran lahan bukan gambut", "Api membakar kebun, semak, atau ladang di tanah biasa"],
    ["Kebakaran lahan gambut", "Api di tanah gambut, berasap tebal dan bisa menjalar di bawah tanah"])},
  {id: "gempa", label: "Gempa bumi", ket: "Tanah dan bangunan terasa berguncang", sub: S(
    ["Gempa tektonik", "Guncangan karena pergeseran lempeng atau patahan bumi, paling sering terjadi"],
    ["Gempa vulkanik", "Guncangan di sekitar gunung api yang sedang aktif"],
    ["Gempa runtuhan", "Guncangan kecil karena runtuhnya gua atau lubang tambang"])},
  {id: "tsunami", label: "Tsunami", ket: "Gelombang laut besar naik ke daratan", sub: S(
    ["Tsunami seismik", "Gelombang laut besar sesudah gempa kuat"],
    ["Tsunami nonseismik", "Gelombang laut besar tanpa gempa, misalnya karena longsor bawah laut atau letusan gunung api"])},
  {id: "erupsi", label: "Erupsi gunung api", ket: "Gunung api meletus, abu, atau awan panas", sub: S(
    ["Awan panas guguran", "Awan panas meluncur dari kubah lava yang runtuh"],
    ["Awan panas letusan", "Awan panas keluar saat gunung api meletus"],
    ["Hujan abu", "Abu gunung api turun seperti hujan"],
    ["Gas vulkanik beracun", "Gas berbau menyengat atau membuat sesak di sekitar gunung api"],
    ["Lontaran material pijar", "Batu atau kerikil membara terlempar dari kawah"])},
  {id: "kebakaran_gedung", label: "Kebakaran gedung dan permukiman", ket: "Api di rumah warga atau bangunan", sub: S(
    ["Kebakaran gedung", "Api di gedung kantor, sekolah, pasar, atau bangunan besar"],
    ["Kebakaran permukiman", "Api membakar rumah warga"])},
  /* Lainnya (pemilik 19 Nov 2026): kejadian di luar daftar tidak dipaksa masuk jenis yang salah; kronologi diketik bebas karena tidak ada pandu per jenis */
  {id: "lainnya", label: "Lainnya", ket: "Kejadian lain yang tidak ada di daftar", sub: S(
    ["Kejadian lain", "Ceritakan jenis kejadiannya di kronologi"])},
];

/* kelompok berurutan (ALGORITMA A2). tanya = pertanyaan kelompok sekaligus; "tidak ada" mengisi nihil seluruh kelompok. */
export const KELOMPOK = [
  {id: "kejadian", label: "Kejadian", wajib: true},
  {id: "korban", label: "Korban", tanya: "Ada korban jiwa, hilang, atau luka? Sebutkan jumlahnya, atau ketik *tidak ada*."},
  /* K94-K96, K98, K102-K103 (pemilik 25 Nov 2026, riset R-PERTANYAAN-LANJUT): penyelamatan dan situasi sekarang ditanya satu per satu, tanpa formulir kelompok */
  {id: "penyelamatan", label: "Penyelamatan dan medis"},
  {id: "situasi", label: "Situasi sekarang"},
  /* terdampak dan mengungsi dua kelompok terpisah (pemilik 19 Nov 2026: "dipisah 2") */
  {id: "terdampak", label: "Warga terdampak", tanya: "Berapa keluarga dan warga yang terdampak?"},
  {id: "pengungsian", label: "Pengungsian", tanya: "Berapa warga dan keluarga yang mengungsi?"},
  /* pertanyaan kelompok mengikuti jenis (pemilik 19 Nov 2026: "karhutla masa jalan atau jembatan rusak"); isian yang tidak cocok disaring lewat jenis/kecuali */
  {id: "rumah", label: "Kerusakan rumah", tanya: "Berapa rumah rusak berat, rusak sedang, rusak ringan, atau terendam?",
    tanyaJenis: {karhutla: "Ada rumah yang terbakar atau rusak? Berapa yang rusak berat, sedang, atau ringan?", kebakaran_gedung: "Berapa rumah terbakar habis (rusak berat), rusak sedang, atau rusak ringan?",
      gempa: "Berapa rumah rusak berat, rusak sedang, atau rusak ringan?", longsor: "Berapa rumah tertimbun atau rusak berat, rusak sedang, atau rusak ringan?",
      cuaca: "Berapa rumah rusak berat, rusak sedang, atau rusak ringan (atap terbang, roboh)?", erupsi: "Berapa rumah rusak berat, rusak sedang, atau rusak ringan (atap ambruk karena abu)?", lainnya: "Berapa rumah rusak berat, rusak sedang, atau rusak ringan?"}},
  {id: "rentan", label: "Kelompok rentan"},
  {id: "fasilitas", label: "Fasilitas dan jalan", tanya: "Ada sekolah, fasilitas kesehatan, tempat ibadah, jalan, atau jembatan yang rusak?",
    tanyaJenis: {karhutla: "Ada sekolah, fasilitas kesehatan, atau tempat ibadah yang terbakar atau rusak?", kebakaran_gedung: "Ada sekolah, fasilitas kesehatan, atau tempat ibadah yang terbakar?"}},
  {id: "layanan", label: "Layanan dasar"},
  {id: "khusus", label: "Data khusus"},
  {id: "kebutuhan", label: "Kebutuhan"},
];

/* tipe: pilihan_jenis | pilihan_sub | waktu | lokasi | teks | angka. wajib = wajib laporan awal (D5). */
/* bencana yang biasanya membuat warga mengungsi: perlengkapan pengungsian hanya ditawarkan di sini */
const UNGSI = ["banjir", "longsor", "abrasi", "cuaca", "gempa", "tsunami", "erupsi", "kebakaran_gedung"];
export const ISIAN = [
  {nama: "jenis", label: "Jenis bencana", kelompok: "kejadian", tipe: "pilihan_jenis", wajib: true},
  {nama: "subjenis", label: "Subjenis", kelompok: "kejadian", tipe: "pilihan_sub", wajib: true},
  {nama: "waktu", label: "Waktu kejadian", kelompok: "kejadian", tipe: "waktu", wajib: true, tanya: "Kapan kejadiannya? Tulis tanggal dan jam."},
  {nama: "lokasi", label: "Lokasi", kelompok: "kejadian", tipe: "lokasi", wajib: true, tanya: "Di mana lokasinya? Bagikan lokasi, atau tulis nama desa, kecamatan, dan kabupaten/kota."},
  {nama: "kronologi", label: "Kronologi singkat", kelompok: "kejadian", tipe: "teks", wajib: true, maks: 500, tanya: "Ceritakan singkat apa yang terjadi."},
  /* ket = definisi yang tampil di formulir (pemilik 19 Nov 2026: "kasih definisi mengungsi", "definisi rusak berat ... itu dari mana?").
   Sumber: Rancangan Juklak Standar Data Kejadian dan Dampak Bencana (standar-data-bencana/03-juklak-baru/naskah):
   korban dan pengungsi = Lampiran II no. 16-20 dan 56; tingkat kerusakan rumah = Lampiran I bagian C angka 1-4. Diringkas, makna tidak diubah.
   KK tidak didefinisikan juklak (juklak menghitung orang); keterangannya mengikuti arti Kartu Keluarga. Perbandingan ukuran (selutut, hektare)
   adalah alat bantu perkiraan, bukan definisi juklak. */
  {nama: "meninggal", label: "Meninggal", kelompok: "korban", tipe: "angka", satuan: "orang", maks: 100000, ket: "Orang yang meninggal dunia karena kejadian ini"},
  {nama: "hilang", label: "Hilang", kelompok: "korban", tipe: "angka", satuan: "orang", maks: 100000, ket: "Orang yang tidak ditemukan atau tidak diketahui keberadaannya setelah kejadian"},
  {nama: "luka", label: "Luka-luka", kelompok: "korban", tipe: "angka", satuan: "orang", maks: 1000000, ket: "Orang yang luka atau sakit karena kejadian ini, dirawat inap maupun berobat jalan"},
  {nama: "luka_inap", label: "Dirawat inap", kelompok: "korban", tipe: "angka", satuan: "orang", maks: 1000000, bila: "luka",
    tanya: "Dari korban luka itu, berapa orang yang dirawat inap di puskesmas atau rumah sakit?", ket: "Luka berat = dirawat inap; sisanya luka ringan (berobat jalan)"},
  {nama: "terdampak_kk", label: "Keluarga terdampak", kelompok: "terdampak", tipe: "angka", satuan: "KK", maks: 5000000,
    ket: "Keluarga yang rumahnya terkena atau kehidupannya terganggu oleh kejadian ini, mengungsi atau tidak. Dihitung per Kartu Keluarga"},
  {nama: "terdampak_jiwa", label: "Warga terdampak", kelompok: "terdampak", tipe: "angka", satuan: "orang", maks: 20000000,
    ket: "Jumlah orang dalam keluarga terdampak. Biarkan ? bila hanya tahu jumlah KK"},
  {nama: "mengungsi_jiwa", label: "Mengungsi", kelompok: "pengungsian", tipe: "angka", satuan: "orang", maks: 5000000,
    ket: "Orang yang terpaksa keluar dari tempat tinggalnya karena kejadian ini, termasuk yang dievakuasi sebelum dampak. Tinggal di tenda, gedung publik, atau rumah kerabat"},
  {nama: "mengungsi_kk", label: "Keluarga mengungsi", kelompok: "pengungsian", tipe: "angka", satuan: "KK", maks: 2000000,
    ket: "Jumlah keluarga yang mengungsi, dihitung per Kartu Keluarga (KK), bukan per orang. Satu rumah tangga dengan satu KK = 1, berapa pun anggotanya"},
  {nama: "titik_pengungsian", label: "Titik pengungsian", kelompok: "pengungsian", tipe: "teks", maks: 300, bila: "mengungsi_jiwa",
    tanya: "Di mana saja warga mengungsi? Tulis nama tempatnya, misalnya Masjid Al Ikhlas, SDN 2 Cibeber, tenda di lapangan desa."},
  {nama: "rumah_berat", label: "Rusak berat", kelompok: "rumah", kecuali: ["kekeringan"], tipe: "angka", satuan: "rumah", maks: 2000000, ket: "Rumah roboh, atau sebagian besar struktur utama, dinding, dan lantai rusak"},
  {nama: "rumah_sedang", label: "Rusak sedang", kelompok: "rumah", kecuali: ["kekeringan"], tipe: "angka", satuan: "rumah", maks: 2000000, ket: "Sebagian kecil struktur utama rusak, tetapi rumah masih berdiri"},
  {nama: "rumah_ringan", label: "Rusak ringan", kelompok: "rumah", kecuali: ["kekeringan"], tipe: "angka", satuan: "rumah", maks: 2000000, ket: "Retak-retak pada dinding plesteran, struktur masih bisa dipakai"},
  {nama: "rumah_terendam", label: "Terendam", kelompok: "rumah", jenis: ["banjir", "tsunami", "abrasi"], tipe: "angka", satuan: "rumah", maks: 5000000, ket: "Rumah tergenang air tanpa kerusakan struktur"},
  {nama: "fasilitas_sekolah", label: "Sekolah", kelompok: "fasilitas", kecuali: ["kekeringan"], tipe: "angka", satuan: "unit", maks: 100000, ket: "Gedung sekolah atau madrasah yang rusak"},
  {nama: "fasilitas_kesehatan", label: "Fasilitas kesehatan", kelompok: "fasilitas", kecuali: ["kekeringan"], tipe: "angka", satuan: "unit", maks: 100000, ket: "Puskesmas, klinik, atau rumah sakit yang rusak"},
  {nama: "fasilitas_ibadah", label: "Tempat ibadah", kelompok: "fasilitas", kecuali: ["kekeringan"], tipe: "angka", satuan: "unit", maks: 100000, ket: "Masjid, musala, gereja, pura, vihara, atau kelenteng yang rusak"},
  {nama: "jalan_jembatan", label: "Jalan atau jembatan", kelompok: "fasilitas", kecuali: ["karhutla", "kekeringan", "kebakaran_gedung"], tipe: "angka", satuan: "titik", maks: 100000, ket: "Ruas jalan atau jembatan yang rusak atau putus"},
  {nama: "nama_sekolah", label: "Nama sekolah rusak", kelompok: "fasilitas", tipe: "teks", maks: 300, bila: "fasilitas_sekolah", tanya: "Sekolah mana saja yang rusak? Tulis nama sekolahnya."},
  {nama: "nama_faskes", label: "Nama fasilitas kesehatan rusak", kelompok: "fasilitas", tipe: "teks", maks: 300, bila: "fasilitas_kesehatan", tanya: "Puskesmas, klinik, atau rumah sakit mana yang rusak? Tulis namanya."},
  {nama: "nama_ibadah", label: "Nama tempat ibadah rusak", kelompok: "fasilitas", tipe: "teks", maks: 300, bila: "fasilitas_ibadah", tanya: "Tempat ibadah mana yang rusak? Tulis namanya."},
  {nama: "nama_jalan", label: "Jalan atau jembatan rusak", kelompok: "fasilitas", tipe: "teks", maks: 300, bila: "jalan_jembatan", tanya: "Jalan atau jembatan mana yang rusak atau putus? Tulis nama jalan atau jembatannya."},
  /* akses jadi pertanyaan pilihan sendiri (pemilik 19 Nov 2026: "apakah masih bisa dilewati harusnya di pertanyaan selanjutnya") */
  {nama: "akses_jalan", label: "Jalan masih bisa dilewati", kelompok: "fasilitas", tipe: "opsi", bila: "jalan_jembatan", tanya: "Apakah jalan atau jembatan itu masih bisa dilewati?", opsi: [
    ["Bisa dilewati semua kendaraan", "Mobil dan truk masih lewat, mungkin pelan"], ["Hanya motor dan pejalan kaki", "Mobil tidak bisa lewat"],
    ["Putus, tidak bisa dilewati", "Harus memutar atau terisolasi"], ["Tidak tahu", "Belum ada yang melihat langsung"]]},
  /* opsi: [label, penjelasan, nilai?]. Pelapor memilih, tidak mengetik (pemilik 19 Nov 2026: "usahakan semuanya itu adalah pilihan"). Perbandingan tubuh = perkiraan. */
  {nama: "kedalaman_genangan", label: "Tinggi air", kelompok: "khusus", tipe: "opsi", satuan: "cm", jenis: ["banjir"], tanya: "Setinggi apa air di lokasi, diukur dari lantai rumah atau permukaan jalan?", opsi: [
    ["Semata kaki", "Sekitar 10 cm", 10], ["Selutut", "Sekitar 50 cm", 50], ["Sepinggang", "Sekitar 100 cm", 100], ["Sedada", "Sekitar 130 cm", 130], ["Melebihi kepala orang dewasa", "Lebih dari 170 cm", 170]]},
  {nama: "luas_terbakar", label: "Luas terbakar", kelompok: "khusus", tipe: "opsi", satuan: "ha", jenis: ["karhutla"], tanya: "Kira-kira seluas apa yang terbakar? Satu hektare = 100 m kali 100 m.", opsi: [
    ["Kurang dari 1 hektare", "Seluas beberapa rumah"], ["1 sampai 5 hektare", "Seluas satu sampai beberapa lapangan bola"], ["5 sampai 25 hektare", "Satu hamparan kebun"], ["Lebih dari 25 hektare", "Sejauh mata memandang"], ["Tidak tahu", "Belum bisa diperkirakan"]]},
  /* intensitas: Lampiran III Tabel III.2 meminta MMI atau SIG-BMKG per desa; pelapor memilih fenomena yang ia amati, tingkat SIG-BMKG I-V */
  {nama: "intensitas", label: "Guncangan dirasakan", kelompok: "khusus", tipe: "opsi", jenis: ["gempa"],
    tanya: "Apa yang Anda lihat dan rasakan saat guncangan? Pilih yang paling sesuai.", opsi: [
      ["SIG I: Hampir tidak terasa", "Hanya sedikit orang yang merasakan, benda tidak bergoyang"],
      ["SIG II: Terasa, tanpa kerusakan", "Banyak orang merasakan, lampu atau benda gantung bergoyang, jendela bergetar"],
      ["SIG III: Kerusakan ringan", "Plester dinding retak, genteng bergeser, barang jatuh dari rak"],
      ["SIG IV: Kerusakan sedang", "Dinding retak lebar atau sebagian runtuh, orang sulit berdiri"],
      ["SIG V: Kerusakan berat", "Banyak bangunan roboh, tanah retak atau ambles"]]},
  {nama: "tebal_abu", label: "Tebal abu", kelompok: "khusus", tipe: "opsi", satuan: "mm", jenis: ["erupsi"], tanya: "Seberapa tebal abu di tanah atau atap?", opsi: [
    ["Tipis seperti debu", "Kurang dari 1 mm"], ["Setebal koin", "1 sampai 5 mm"], ["Menutupi tanah dan atap", "5 mm sampai 2 cm"], ["Tebal", "Lebih dari 2 cm, atap bisa berat"]]},
  {nama: "tinggi_rayapan", label: "Tinggi air laut di darat", kelompok: "khusus", tipe: "opsi", satuan: "m", jenis: ["tsunami"], tanya: "Setinggi apa air laut naik di daratan?", opsi: [
    ["Semata kaki", "Sekitar 0,1 m"], ["Selutut", "Sekitar 0,5 m"], ["Sepinggang", "Sekitar 1 m"], ["Melebihi kepala orang dewasa", "Lebih dari 1,7 m"], ["Tidak tahu", "Tidak melihat langsung"]]},
  {nama: "krisis_air", label: "Keadaan air bersih", kelompok: "khusus", tipe: "opsi", jenis: ["kekeringan"], tanya: "Bagaimana keadaan air bersih warga?", opsi: [
    ["Masih cukup", "Sumur atau mata air masih ada airnya"], ["Mulai sulit", "Harus antre, membeli, atau mengambil ke tempat jauh"], ["Tidak ada air bersih", "Warga butuh kiriman air"]]},
  {nama: "lintasan_angin", label: "Sebaran kerusakan angin", kelompok: "khusus", tipe: "opsi", jenis: ["cuaca"], tanya: "Seberapa luas kerusakan akibat angin?", opsi: [
    ["Satu titik", "Beberapa rumah berdekatan"], ["Satu kampung atau dusun", "Belasan sampai puluhan rumah"], ["Beberapa desa", "Kerusakan tersebar ke desa lain"]]},
  {nama: "garis_pantai", label: "Pantai tergerus", kelompok: "khusus", tipe: "opsi", jenis: ["abrasi"], tanya: "Seberapa jauh daratan pantai tergerus?", opsi: [
    ["Kurang dari 1 meter", "Bibir pantai sedikit terkikis"], ["1 sampai 5 meter", "Pohon atau pagar tumbang ke laut"], ["Lebih dari 5 meter", "Rumah atau jalan terancam atau rusak"], ["Tidak tahu", "Belum bisa diperkirakan"]]},
  /* lahan pertanian rusak untuk semua jenis yang merusak tanaman (pemilik 19 Nov 2026); kalimat tanya mengikuti jenis (tanyaJenis), satu isian supaya angkanya satu kolom.
     Karhutla tidak ditanya (sudah ada Luas terbakar), gempa dan kebakaran gedung jarang merusak lahan. Nama isian tetap lahan_terendam supaya data lama terbaca. */
  {nama: "lahan_terendam", label: "Lahan pertanian rusak", kelompok: "khusus", tipe: "opsi", satuan: "ha", jenis: ["banjir", "longsor", "kekeringan", "erupsi", "cuaca", "tsunami", "abrasi"],
    tanya: "Seluas apa sawah atau kebun yang rusak? Satu hektare = 100 m kali 100 m, kira-kira satu setengah lapangan sepak bola.",
    tanyaJenis: {banjir: "Seluas apa sawah atau kebun yang terendam?", longsor: "Seluas apa sawah atau kebun yang tertimbun longsor?", kekeringan: "Seluas apa tanaman yang puso atau gagal panen?",
      erupsi: "Seluas apa tanaman yang tertutup abu?", cuaca: "Seluas apa tanaman yang rusak karena angin atau hujan es?", tsunami: "Seluas apa sawah atau kebun yang terendam air laut?", abrasi: "Seluas apa sawah atau kebun yang terendam air laut?"},
    labelJenis: {banjir: "Sawah atau kebun terendam", longsor: "Sawah atau kebun tertimbun", kekeringan: "Tanaman puso atau gagal panen", erupsi: "Tanaman tertutup abu", cuaca: "Tanaman rusak angin atau hujan es", tsunami: "Sawah terendam air laut", abrasi: "Sawah terendam air laut"}, opsi: [
    ["Tidak ada", "Hanya permukiman dan jalan", 0], ["Kurang dari 1 ha", "Beberapa petak", 0.5], ["1 sampai 10 ha", "Satu hamparan sawah", 5], ["10 sampai 100 ha", "Beberapa hamparan", 50], ["Lebih dari 100 ha", "Sejauh mata memandang", 100], ["Tidak tahu", "", null]]},
  {nama: "jarak_kawah", label: "Jarak dari kawah", kelompok: "khusus", tipe: "opsi", satuan: "km", jenis: ["erupsi"], tanya: "Kira-kira berapa jauh lokasi Anda dari puncak atau kawah gunung?", opsi: [
    ["Kurang dari 3 km", "Sangat dekat puncak", 2], ["3 sampai 5 km", "", 4], ["5 sampai 10 km", "", 7], ["Lebih dari 10 km", "", 10], ["Tidak tahu", "", null]]},
  /* kelompok rentan (pemilik 19 Nov 2026): pilihan, tanpa jumlah; untuk prioritas bantuan. Jumlah terpilah tetap diisi BPBD di logbook. */
  {nama: "rentan", label: "Kelompok rentan", kelompok: "rentan", tipe: "opsi_banyak", tanya: "Ada warga dari kelompok ini yang butuh bantuan khusus? Boleh pilih lebih dari satu.", opsi: [
    ["Bayi atau balita", ""], ["Ibu hamil atau menyusui", ""], ["Lansia", "Usia 60 tahun ke atas"], ["Penyandang disabilitas", "Termasuk yang sulit berjalan atau melihat"],
    ["Tidak ada", "", null, null, "Lainnya"], ["Tidak tahu", "", null, null, "Lainnya"]]},
  /* layanan dasar yang terlihat warga (pemilik 19 Nov 2026, dari daftar Kendala logbook); jalan tidak di sini karena sudah ditanya di akses_jalan. Bukti untuk status Lifeline per kab/kota; status resmi tetap ditetapkan staf (KEPUTUSAN-LIFELINE). */
  {nama: "layanan_terganggu", label: "Layanan terganggu", kelompok: "layanan", tipe: "opsi_banyak", tanya: "Layanan apa yang terganggu di lokasi? Boleh pilih lebih dari satu.", opsi: [
    ["Listrik padam", ""], ["Sinyal telepon putus", "Tidak bisa menelepon atau internet"], ["Air bersih terhenti", "PDAM atau sumur tidak mengalir"],
    // K101: BBM, pangan, dan transportasi (Lampiran I 7.4, 7.5); belum mengalir ke Lifeline (Q41)
    ["BBM atau gas sulit didapat", "SPBU tutup atau antre panjang"], ["Pasar atau toko tutup", "Makanan sulit dibeli"], ["Pelabuhan, bandara, atau terminal tutup", "Angkutan umum berhenti"],
    ["Semua masih berjalan", "", null, null, "Lainnya"], ["Tidak tahu", "", null, null, "Lainnya"]]},
  {nama: "kebutuhan", label: "Kebutuhan mendesak", kelompok: "kebutuhan", tipe: "opsi_banyak", tanya: "Apa yang paling dibutuhkan warga sekarang? Boleh pilih lebih dari satu.", opsi: [
    // Logistik: kategori Perka 18/2009 Standarisasi Logistik dan Perka 23/2014, nama barang mengikuti katalog LogPal (pangan, sandang, family kit, kidsware, logistik lain).
    // Disesuaikan per jenis bencana (pemilik 19 Nov 2026: "kebutuhan masing-masing bencana mungkin berbeda"): perlengkapan pengungsian hanya untuk bencana yang
    // membuat warga mengungsi; karhutla dan kekeringan memakai kebutuhan khasnya (masker, air).
    ["Makanan siap saji", "", null, [...UNGSI, "karhutla"], "Logistik"], ["Paket pangan atau sembako", "Beras, mi instan, lauk", null, null, "Logistik"],
    ["Air bersih atau air minum", "", null, null, "Logistik"], ["Paket sandang", "Pakaian dan selimut", null, UNGSI, "Logistik"],
    ["Matras, kasur lipat, atau tikar", "", null, UNGSI, "Logistik"], ["Tenda atau terpal", "Tempat berteduh sementara", null, UNGSI, "Logistik"],
    ["Paket kebersihan keluarga (family kit)", "Perlengkapan mandi dan kebersihan keluarga", null, UNGSI, "Logistik"], ["Perlengkapan bayi dan anak (kidsware)", "Popok, susu, botol, dan kebutuhan anak", null, UNGSI, "Logistik"],   // nama katalog LogPal dalam kurung (pemilik 20 Nov 2026: tidak ada bahasa Inggris di pilihan)
    ["Obat dan layanan kesehatan", "", null, null, "Logistik"], ["Masker", "Untuk asap atau abu", null, ["karhutla", "erupsi"], "Logistik"],
    // Peralatan: khas per jenis bencana, dari permintaan yang paling sering tercatat di logbook Pusdalops 2024-2026
    ["Perahu karet untuk evakuasi", "", null, ["banjir", "tsunami", "abrasi"], "Peralatan"], ["Pompa air", "Menyedot genangan", null, ["banjir"], "Peralatan"],
    ["Tandon atau mobil tangki air", "", null, ["kekeringan"], "Peralatan"], ["Mesin dan selang pemadam", "", null, ["karhutla", "kebakaran_gedung"], "Peralatan"],
    ["Karung atau bronjong", "Menahan tanah atau air", null, ["longsor", "banjir", "abrasi"], "Peralatan"],
    ["Alat berat", "Membuka jalan atau mencari korban", null, ["longsor", "gempa", "banjir", "erupsi", "tsunami"], "Peralatan"],
    ["Gergaji mesin", "Memotong pohon tumbang", null, ["cuaca", "longsor"], "Peralatan"], ["Bahan atap", "Seng, asbes, atau terpal atap", null, ["cuaca", "gempa"], "Peralatan"],
    ["Genset dan lampu penerangan", "Listrik padam", null, ["gempa", "tsunami", "banjir", "cuaca", "erupsi"], "Peralatan"],
    // K99: sanitasi dan penerangan (Lampiran I 9.1, Perka 9/2008 Format-9)
    ["Toilet atau MCK darurat", "Tempat buang air dan mandi sementara", null, UNGSI, "Logistik"], ["Lampu atau penerangan", "Senter, lampu darurat", null, ["karhutla", "kebakaran_gedung", "longsor", "abrasi"], "Peralatan"],
    ["Lainnya", "Tulis sendiri kebutuhannya", null, null, "Lainnya"], ["Belum ada kebutuhan mendesak", "", null, null, "Lainnya"]]},
  /* sudah ada petugas di lokasi (pemilik 25 Nov 2026: "harusnya ada pertanyaan apakah sudah ada orang BPBD yang datang") */
  {nama: "petugas_datang", label: "Petugas di lokasi", kelompok: "kebutuhan", tipe: "opsi", tanya: "Apakah petugas BPBD sudah datang ke lokasi?", opsi: [
    ["Sudah, petugas BPBD", "Petugas BPBD sudah di lokasi atau pernah datang"], ["Sudah, pemadam kebakaran", "Damkar atau Manggala Agni", null, ["kebakaran_gedung", "karhutla"]],
    ["Sudah, tim SAR", "Basarnas atau tim pencarian dan pertolongan", null, ["banjir", "longsor", "gempa", "tsunami", "erupsi", "abrasi"]],   // K100
    ["Sudah, petugas lain", "TNI, Polri, desa, atau relawan, belum BPBD"],
    ["Belum ada petugas", "Belum ada yang datang membantu"], ["Tidak tahu", "Belum tahu ada petugas atau belum"]]},
  /* ----- K94, K98: penyelamatan dan medis ----- */
  {nama: "butuh_penyelamatan", label: "Orang terjebak", kelompok: "penyelamatan", tipe: "opsi", kecuali: ["kekeringan", "abrasi"],
    tanya: "Apakah masih ada orang yang terjebak atau tertimbun dan butuh diselamatkan sekarang?",
    tanyaJenis: {longsor: "Apakah masih ada orang yang tertimbun tanah atau material dan butuh diselamatkan sekarang?", gempa: "Apakah masih ada orang yang tertimpa reruntuhan dan butuh diselamatkan sekarang?",
      banjir: "Apakah masih ada orang yang terjebak atau terseret air dan butuh diselamatkan sekarang?", tsunami: "Apakah masih ada orang yang terjebak atau terseret air dan butuh diselamatkan sekarang?",
      kebakaran_gedung: "Apakah masih ada orang yang terjebak di dalam bangunan?", erupsi: "Apakah masih ada orang yang terjebak di dekat gunung dan butuh diselamatkan sekarang?",
      karhutla: "Apakah ada orang yang terkepung api dan butuh diselamatkan sekarang?"}, opsi: [
    ["Ya, ada yang terlihat atau terdengar", "Ada orang yang diketahui masih terjebak"], ["Ada kabar, belum dipastikan", "Seseorang bilang ada yang terjebak, belum dilihat sendiri"],
    ["Tidak ada", "Semua orang yang diketahui sudah keluar"], ["Tidak tahu", "Belum bisa memeriksa"]]},
  {nama: "butuh_medis", label: "Butuh pertolongan medis", kelompok: "penyelamatan", tipe: "opsi", bila: "luka", bilaJenis: ["erupsi", "karhutla", "banjir", "kekeringan"],
    tanya: "Apakah ada warga yang butuh pertolongan medis sekarang?", opsi: [
    ["Ada luka berat, belum dibawa berobat", "Perlu dibawa ke puskesmas atau rumah sakit"], ["Banyak warga mendadak sakit", "Misalnya diare, sesak napas, mata perih, gatal"],
    ["Ada keduanya", "Luka berat dan banyak yang sakit"], ["Tidak ada, sudah tertangani", ""], ["Tidak tahu", ""]]},
  /* ----- K95, K96, K102, K103: situasi sekarang ----- */
  {nama: "situasi_sekarang", label: "Keadaan sekarang", kelompok: "situasi", tipe: "opsi", tanya: "Bagaimana keadaan kejadiannya sekarang?", opsi: [
    ["Masih berlangsung atau membesar", {   // keterangan mengikuti jenis kejadian (pemilik 25 Nov 2026: "sesuaikan lah bencananya apa")
      banjir: "Air masih naik atau meluas", longsor: "Tanah masih bergerak atau retakan bertambah", abrasi: "Ombak masih tinggi, pantai masih terkikis",
      cuaca: "Angin atau hujan masih kencang", kekeringan: "Sumber air makin kering", karhutla: "Api masih menjalar, asap masih tebal",
      gempa: "Gempa susulan masih terasa", tsunami: "Air laut masih naik atau datang lagi", erupsi: "Gunung masih menyemburkan abu atau lava",
      kebakaran_gedung: "Api masih menyala atau merambat", _: "Kejadiannya masih terjadi atau makin besar"}], ["Masih ada, tidak bertambah", "Bertahan, belum turun"],
    ["Mulai mereda", "Berkurang, belum selesai"], ["Sudah berakhir", "Tidak ada lagi tanda kejadian"], ["Tidak tahu", "Tidak melihat langsung"]]},
  {nama: "akses_ke_lokasi", label: "Akses ke lokasi", kelompok: "situasi", tipe: "opsi", kecuali: ["kekeringan"],
    tanya: "Bagaimana petugas dan kendaraan bisa sampai ke lokasi dari jalan besar terdekat?", opsi: [
    ["Mobil dan truk bisa masuk", "Jalan masih bisa dilewati kendaraan besar"], ["Hanya motor", "Mobil tidak bisa lewat"], ["Hanya jalan kaki", "Kendaraan tidak bisa masuk"],
    ["Harus lewat air atau udara", "Perahu atau helikopter"], ["Tidak tahu", ""]]},
  {nama: "warga_terancam", label: "Warga terancam", kelompok: "situasi", tipe: "opsi", jenis: ["longsor", "banjir", "erupsi", "karhutla", "tsunami", "cuaca"],
    tanya: "Kira-kira seberapa banyak warga di sekitar yang terancam tetapi belum terkena dampak?", opsi: [   // pita, bukan angka (Lampiran I 4.6)
    ["Beberapa rumah", "Sekitar belasan orang"], ["Satu kampung atau dusun", "Puluhan sampai ratusan orang"], ["Beberapa desa", "Ribuan orang"], ["Tidak ada", ""], ["Tidak tahu", ""]]},
  {nama: "evakuasi_pencegahan", label: "Pindah sebelum bahaya", kelompok: "situasi", tipe: "opsi", jenis: ["erupsi", "banjir", "tsunami", "cuaca", "karhutla"],
    tanya: "Apakah ada warga yang sudah pindah sebelum bahaya datang, karena peringatan atau perintah petugas?", opsi: [   // Lampiran I 5.2, terpisah dari pengungsi
    ["Ya, sudah banyak yang pindah", ""], ["Ya, sebagian", ""], ["Belum ada perintah pindah", ""], ["Tidak tahu", ""]]},
  {nama: "wilayah_terisolasi", label: "Kampung terputus", kelompok: "situasi", tipe: "opsi", jenis: ["banjir", "longsor", "gempa", "erupsi", "tsunami", "cuaca", "abrasi"],
    tanya: "Apakah ada dusun atau kampung lain yang tidak bisa dihubungi atau didatangi sama sekali?", opsi: [
    ["Ya, terputus total", "Tidak bisa dihubungi dan tidak bisa didatangi"], ["Ya, hanya jalannya terputus", "Masih ada sinyal atau kabar"], ["Tidak ada", ""], ["Tidak tahu", ""]]},

];

export const isianNama = Object.fromEntries(ISIAN.map(i => [i.nama, i]));
/* pilihan yang berlaku untuk jenis kejadian ini: opsi berelemen ke-4 berisi daftar jenis hanya muncul untuk jenis itu (kebutuhan khas per bencana, logbook Pusdalops) */
/* keterangan opsi (o[1]) boleh berupa peta per jenis {banjir: "...", _: bawaan}; diselesaikan di sini supaya pemanggil tetap menerima teks */
export const opsiBerlaku = (i, jenis) => (i.opsi || []).filter(o => !o[3] || (jenis && o[3].includes(jenis)))
  .map(o => o[1] && typeof o[1] === "object" ? [o[0], o[1][jenis] || o[1]._, ...o.slice(2)] : o);
export const berlaku = (jenis) => ISIAN.filter(i => (!i.jenis || (jenis && i.jenis.includes(jenis))) && !(jenis && i.kecuali?.includes(jenis)));
/* isian yang berlaku untuk sesi ini: pertanyaan lanjutan (bila) hanya bila isian induknya lebih dari 0 (pemilik 19 Nov 2026: "harusnya ada follow up questionnya") */
export const berlakuSesi = (sesi) => berlaku(sesi.isian.jenis?.nilai).filter(i => !i.bila || Number(sesi.isian[i.bila]?.nilai) > 0 || i.bilaJenis?.includes(sesi.isian.jenis?.nilai));   // bilaJenis: tetap ditanya untuk jenis ini walau induknya kosong

/* Kronologi berpandu per jenis (pemilik 19 Nov 2026: "kronologisnya bukan disuruh ketik panjang tapi dipandu", "ambil dari laporan Koordalops").
   Tiap langkah satu pertanyaan pilihan; frasa yang dipilih dirangkai jadi kalimat kronologi bergaya laporan Pusdalops
   ("Hujan dengan intensitas tinggi mengakibatkan ... sehingga ..."). Frasa ditulis netral tanpa angka: angka korban, rumah,
   dan pengungsi tetap ditanya lewat kotak angka sesudahnya. */
/* Isi langkah dari riset 19 Nov 2026 (data/kajian-bnpb/lapor-ai/riset/KRONOLOGI.md, pemilik: "riset sangat mendalam, pertanyaan gokil"):
   logbook Pusdalops 2024-2026 (agregat) plus panduan BMKG, PVMBG, IASC MIRA, USGS DYFI. Urutan: tanda awal, pemicu, kejadian utama, dampak terlihat,
   kondisi sekarang, bahaya lanjutan, fenomena lain. opsi: [label, frasa (null = tidak masuk kalimat), bahaya?]; bahaya = tampilkan peringatan keselamatan
   langkah itu. Langkah banyak: kalimat = awalan + daftar frasa. */
export const KRONOLOGI = {
  banjir: [
    {tanya: "Sebelum air naik, apa yang pertama kali Anda lihat atau alami?", opsi: [["Hujan deras berjam-jam", "Hujan dengan intensitas tinggi turun dalam waktu lama"], ["Air sungai atau selokan naik cepat", "Debit sungai atau saluran air meningkat hingga meluap"], ["Di sini cerah, air datang dari arah hulu", "Air kiriman dari wilayah hulu tiba di lokasi meski di lokasi tidak turun hujan"], ["Air laut pasang masuk ke darat", "Air laut pasang masuk ke daratan"], ["Tanggul, talud, atau pintu air jebol", "Tanggul atau pintu air jebol"], ["Tidak tahu", "Air naik dengan penyebab yang belum diketahui"]]},
    {tanya: "Bagaimana air naik?", bahaya: "Air yang naik cepat atau deras bisa menghanyutkan orang. Jangan menyeberangi arus, segera naik ke tempat tinggi atau lantai atas, dan hubungi 112.", opsi: [["Pelan, sedikit demi sedikit", "Air naik perlahan"], ["Cepat, dalam hitungan menit", "Air naik dengan cepat dalam hitungan menit", true], ["Tiba-tiba, deras, berlumpur, membawa kayu atau batu", "Air datang tiba-tiba, deras, berlumpur, dan membawa material kayu serta batu, mengindikasikan banjir bandang", true], ["Tidak tahu", null]]},
    {tanya: "Apa saja yang terendam?", banyak: true, awalan: "Genangan merendam", opsi: [["Rumah warga", "permukiman warga"], ["Jalan", "jalan"], ["Sawah atau kebun", "sawah dan kebun"], ["Sekolah atau tempat ibadah", "sekolah atau tempat ibadah"], ["Pasar atau pertokoan", "pasar atau pertokoan"], ["Belum tahu", null]]},
    {tanya: "Apa yang terganggu karena banjir ini?", banyak: true, awalan: "Dampak yang terlihat:", bahaya: "Orang yang terjebak: tetap di tempat tinggi dan terlihat (atap, jendela atas), jangan berenang di arus, kirim lokasi ke 112 atau Basarnas 115.", opsi: [["Jalan tidak bisa dilewati kendaraan", "akses jalan terputus"], ["Listrik padam", "listrik padam"], ["Air bersih keruh atau terhenti", "air bersih terganggu"], ["Sinyal telepon lemah atau hilang", "jaringan telepon terganggu"], ["Warga terjebak di rumah atau di atap", "warga terjebak di dalam rumah", true], ["Tidak ada yang terganggu", null]]},
    {tanya: "Sudah berapa lama air menggenang di lokasi?", opsi: [["Baru, kurang dari 3 jam", "Genangan berlangsung kurang dari tiga jam."], ["3 sampai 12 jam", "Genangan berlangsung tiga sampai 12 jam."], ["Lebih dari setengah hari", "Genangan berlangsung lebih dari setengah hari."], ["Lebih dari sehari", "Genangan berlangsung lebih dari satu hari."]]},
    {tanya: "Bagaimana air sekarang?", bahaya: "Air masih naik: pindahkan orang sakit, anak, dan lansia ke tempat tinggi sekarang, matikan listrik dari saklar utama bila bisa dijangkau tanpa menyentuh air.", opsi: [["Masih naik", "Saat dilaporkan, air masih naik.", true], ["Bertahan, tidak naik tidak turun", "Saat dilaporkan, ketinggian air bertahan."], ["Mulai surut", "Saat dilaporkan, air mulai surut."], ["Sudah surut, lumpur tersisa", "Saat dilaporkan, air sudah surut dan meninggalkan lumpur."]]},
    {tanya: "Apakah ada tanda bahaya lanjutan di sekitar?", banyak: true, awalan: "Potensi bahaya lanjutan:", bahaya: "Jauhi kabel listrik dan genangan di dekat tiang. Jangan menyeberangi tanggul atau jembatan yang retak.", opsi: [["Hujan masih deras di sini", "hujan masih turun deras", true], ["Tebing atau tanggul tampak retak", "tebing atau tanggul retak", true], ["Kabel listrik terendam atau putus", "kabel listrik terendam atau putus", true], ["Ada kabar air kiriman dari hulu", "ada peringatan kiriman air dari hulu", true], ["Tidak ada", null]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Arus deras", "arus deras"], ["Sampah atau kayu menumpuk di jembatan", "sampah dan kayu menumpuk di jembatan"], ["Ternak hanyut", "hewan ternak hanyut"], ["Longsor di tebing sekitar", "longsor di tebing sekitar"], ["Air sumur tercemar", "air sumur tercemar"], ["Tidak ada", null]]},
  ],
  longsor: [
    {tanya: "Sebelum tanah bergerak, apa yang Anda lihat atau dengar? Boleh pilih lebih dari satu.", banyak: true, awalan: "Sebelum longsor terlihat tanda:", bahaya: "Retakan melebar atau gemuruh dari lereng berarti lereng bisa bergerak lagi. Menjauh dari lereng dan dari alur di bawahnya, jangan kembali ke rumah, hubungi 112.", opsi: [["Retakan baru di tanah atau dinding rumah", "muncul retakan baru di tanah atau dinding", true], ["Mata air keruh atau tiba-tiba keluar", "mata air berubah keruh atau muncul rembesan baru"], ["Pohon, tiang, atau pagar mulai miring", "pohon, tiang, atau pagar mulai miring"], ["Suara gemuruh dari arah lereng", "terdengar suara gemuruh dari lereng", true], ["Tidak ada tanda, tiba-tiba", null]]},
    {tanya: "Apa pemicunya menurut Anda?", opsi: [["Hujan deras hari ini", "Hujan dengan intensitas tinggi mengakibatkan tanah di lereng jenuh air dan longsor"], ["Hujan terus beberapa hari", "Hujan yang turun terus beberapa hari mengakibatkan tanah di lereng jenuh air dan longsor"], ["Gempa", "Guncangan gempa mengakibatkan lereng longsor"], ["Tebing digali, dipotong, atau dibebani", "Lereng yang digali, dipotong, atau dibebani bangunan longsor"], ["Tidak tahu", "Tanah di lereng longsor dengan pemicu yang belum diketahui"]]},
    {tanya: "Seperti apa tanah bergerak?", bahaya: "Aliran lumpur dan batu bergerak cepat dan jauh. Menjauh ke arah menyamping dari alurnya, bukan lurus ke bawah.", opsi: [["Merayap pelan sedikit demi sedikit", "Tanah bergerak perlahan menuruni lereng"], ["Runtuh tiba-tiba dari tebing", "Tanah dan batu runtuh tiba-tiba dari tebing"], ["Mengalir seperti lumpur bercampur batu dan kayu", "Material longsor mengalir seperti lumpur bercampur batu dan kayu", true], ["Amblas turun ke bawah", "Tanah amblas ke bawah"]]},
    {tanya: "Apa yang tertimpa atau terdampak material longsor?", banyak: true, awalan: "Material longsor", bahaya: "Jika ada yang tertimbun atau sungai tersumbat: telepon 112 atau Basarnas 115, sebutkan perkiraan lokasi, jangan menggali dengan tangan di dekat lereng yang masih bergerak.", opsi: [["Rumah", "menimpa rumah warga"], ["Jalan", "menutup jalan"], ["Sawah atau kebun", "menimbun sawah atau kebun"], ["Sungai atau saluran air", "menyumbat sungai atau saluran air", true], ["Ada orang tertimbun", "menimbun warga", true], ["Tidak ada yang terdampak", null]]},
    {tanya: "Bagaimana lereng sekarang?", bahaya: "Lereng yang masih bergerak: tidak ada yang boleh mendekat, evakuasi warga di bawah dan di atas lereng.", opsi: [["Masih bergerak atau retakan melebar", "Saat dilaporkan, tanah masih bergerak dan retakan melebar.", true], ["Ada retakan baru, belum bergerak", "Saat dilaporkan, terdapat retakan baru namun belum ada gerakan."], ["Sudah berhenti, tidak ada gerakan baru", "Saat dilaporkan, gerakan tanah sudah berhenti."], ["Tidak tahu", "Kondisi lereng saat dilaporkan belum diketahui."]]},
    {tanya: "Bagaimana akses ke lokasi?", opsi: [["Bisa dilewati kendaraan", "Akses ke lokasi masih bisa dilalui kendaraan."], ["Hanya bisa jalan kaki", "Akses ke lokasi hanya bisa dilalui dengan berjalan kaki."], ["Terputus, alat berat belum bisa masuk", "Akses ke lokasi terputus sehingga alat berat belum dapat masuk."]]},
    {tanya: "Apakah ada bahaya lanjutan di sekitar?", banyak: true, awalan: "Potensi bahaya lanjutan:", bahaya: "Longsor susulan sering datang setelah hujan atau beberapa jam kemudian. Pindahkan warga ke tempat yang jauh dari lereng dan alur sungai.", opsi: [["Hujan masih turun", "hujan masih turun", true], ["Lereng lain di sekitar retak", "lereng lain di sekitar retak", true], ["Air terbendung di sungai atas", "air terbendung di sungai bagian atas", true], ["Warga masih berada di bawah lereng rawan", "warga masih berada di bawah lereng rawan", true], ["Tidak ada", null]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Longsor susulan kecil", "longsor susulan kecil"], ["Pohon tumbang", "pohon tumbang"], ["Listrik padam atau kabel putus", "listrik padam atau kabel putus"], ["Air sumur atau mata air keruh", "air sumur atau mata air keruh"], ["Jalan amblas", "jalan amblas"], ["Tidak ada", null]]},
  ],
  abrasi: [
    {tanya: "Sebelum air laut naik atau pantai terkikis, apa yang Anda lihat?", bahaya: "Jika air laut surut mendadak, terlebih setelah gempa, segera menjauh dari pantai ke tempat tinggi tanpa menunggu peringatan resmi.", opsi: [["Angin kencang dan cuaca buruk di laut", "Angin kencang dan cuaca buruk di laut diikuti gelombang tinggi"], ["Air laut surut mendadak lalu naik lagi", "Air laut surut mendadak lalu kembali naik", true], ["Ombak besar datang padahal cuaca cerah", "Gelombang besar datang meski cuaca tampak cerah"], ["Air pasang purnama, lebih tinggi dari biasa", "Air laut pasang tinggi melebihi biasanya"], ["Tidak tahu", "Gelombang tinggi menerjang kawasan pesisir dengan penyebab yang belum diketahui"]]},
    {tanya: "Apa yang terjadi di pantai?", opsi: [["Ombak menghantam bibir pantai", "Gelombang tinggi menghantam bibir pantai"], ["Air laut masuk ke permukiman", "Air laut masuk ke permukiman dan menggenangi pesisir"], ["Pantai terkikis dan mundur", "Garis pantai terkikis dan mundur"], ["Tanah atau pohon di tepi pantai runtuh ke laut", "Tanah dan pohon di tepi pantai runtuh ke laut"]]},
    {tanya: "Sebelum ini, apakah pantai di sini sering terkikis?", opsi: [["Baru kali ini", "Menurut pelapor, kejadian ini baru pertama kali di lokasi."], ["Terulang setiap musim gelombang tinggi", "Menurut pelapor, kejadian serupa terulang setiap musim gelombang tinggi."], ["Terkikis terus beberapa tahun terakhir", "Menurut pelapor, pantai di lokasi terkikis terus beberapa tahun terakhir."]]},
    {tanya: "Apa saja yang terdampak?", banyak: true, awalan: "Terdampak:", opsi: [["Rumah di pesisir", "rumah warga di pesisir"], ["Perahu atau dermaga", "perahu atau dermaga"], ["Tambak atau kebun kelapa", "tambak atau kebun"], ["Warung atau lapak", "warung atau lapak"], ["Jalan pesisir", "jalan pesisir"], ["Tanggul atau turap", "tanggul atau turap"], ["Belum tahu", null]]},
    {tanya: "Bagaimana gelombang atau air laut sekarang?", bahaya: "Jangan mendekati pantai, melaut, atau berenang. Gelombang susulan bisa lebih besar daripada yang pertama.", opsi: [["Masih tinggi", "Saat dilaporkan, gelombang masih tinggi.", true], ["Mulai mereda", "Saat dilaporkan, gelombang mulai mereda."], ["Sudah tenang", "Saat dilaporkan, gelombang sudah tenang."]]},
    {tanya: "Apakah ada bahaya lanjutan?", banyak: true, awalan: "Potensi bahaya lanjutan:", bahaya: "Warga di rumah dekat bibir pantai sebaiknya pindah sementara ke tempat yang lebih jauh dari garis air.", opsi: [["Air masih pasang", "air laut masih pasang", true], ["Tebing pantai retak atau menggantung", "tebing pantai retak atau menggantung", true], ["Rumah dekat bibir pantai terancam roboh", "rumah dekat bibir pantai terancam roboh", true], ["Peringatan gelombang tinggi BMKG masih berlaku", "peringatan gelombang tinggi BMKG masih berlaku"], ["Tidak ada", null]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Air asin masuk sawah atau sumur", "air asin masuk ke sawah atau sumur"], ["Perahu hanyut", "perahu hanyut"], ["Pohon pantai tumbang", "pohon pantai tumbang"], ["Sampah laut terdampar", "sampah laut terdampar"], ["Garis pantai tampak berubah", "garis pantai tampak berubah"], ["Tidak ada", null]]},
  ],
  cuaca: [
    {tanya: "Sebelum kejadian, apa yang Anda rasakan atau lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Sebelum kejadian,", opsi: [["Udara gerah dan panas sebelumnya", "udara terasa panas dan gerah"], ["Awan berubah gelap pekat bergumpal", "awan berubah dari putih menjadi gelap pekat bergumpal"], ["Tiba-tiba dingin dan angin kencang", "udara tiba-tiba dingin disertai angin kencang"], ["Petir dan kilat sering", "petir dan kilat sering terjadi"], ["Tidak ada tanda", null]]},
    {tanya: "Cuaca ekstrem seperti apa yang terjadi?", bahaya: "Pusaran angin: berlindung di bangunan kokoh, jauhi jendela, pohon, tiang, dan baliho, berjongkok melindungi kepala.", opsi: [["Angin berputar seperti pusaran dari awan ke tanah", "Angin kencang berputar seperti pusaran dari awan ke permukaan tanah, diduga puting beliung, melanda permukiman", true], ["Angin kencang lurus dari satu arah", "Angin kencang dari satu arah melanda permukiman"], ["Hujan es", "Hujan es turun di permukiman"], ["Hujan sangat deras dengan petir", "Hujan sangat deras disertai petir melanda permukiman"]]},
    {tanya: "Sudah berapa lama anginnya berlangsung?", bahaya: "Cuaca buruk masih berlangsung: tetap di dalam bangunan kokoh, jauhi pohon dan tiang listrik.", opsi: [["Hanya beberapa menit", "Kejadian berlangsung singkat, hanya beberapa menit."], ["Sekitar seperempat sampai setengah jam", "Kejadian berlangsung seperempat sampai setengah jam."], ["Lebih dari setengah jam", "Kejadian berlangsung lebih dari setengah jam."], ["Masih berlangsung", "Saat dilaporkan, cuaca buruk masih berlangsung.", true]]},
    {tanya: "Apa saja yang rusak?", banyak: true, awalan: "Angin merusak", opsi: [["Atap rumah", "atap rumah warga"], ["Pohon tumbang", "pohon tumbang"], ["Tiang listrik atau baliho roboh", "tiang listrik atau baliho"], ["Dinding atau bangunan roboh", "dinding atau bangunan"], ["Kendaraan tertimpa", "kendaraan yang tertimpa"], ["Tenda atau warung", "tenda atau warung"], ["Tidak ada kerusakan", null]]},
    {tanya: "Apakah ada bahaya langsung di sekitar sekarang?", banyak: true, awalan: "Bahaya langsung di lokasi:", bahaya: "Jauhi kabel putus, jangan sentuh genangan dekatnya. Orang yang terjepit: panggil 112, jangan digeser bila tidak perlu.", opsi: [["Kabel listrik putus menjuntai", "kabel listrik putus menjuntai", true], ["Pohon atau baliho miring hampir roboh", "pohon atau baliho miring hampir roboh", true], ["Ada orang tertimpa atau terjepit", "ada orang tertimpa atau terjepit", true], ["Tidak ada", null]]},
    {tanya: "Bagaimana cuaca sekarang?", bahaya: "Cuaca masih buruk: tunda evakuasi di luar bila angin masih kencang kecuali ada ancaman langsung.", opsi: [["Masih buruk", "Saat dilaporkan, cuaca buruk masih berlangsung.", true], ["Reda, masih mendung", "Saat dilaporkan, cuaca sudah reda namun masih mendung."], ["Reda dan cerah", "Saat dilaporkan, cuaca sudah reda dan cerah."]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Hujan es", "hujan es"], ["Petir menyambar bangunan atau orang", "petir menyambar bangunan atau orang"], ["Genangan atau banjir setelahnya", "genangan atau banjir setelahnya"], ["Longsor kecil", "longsor kecil"], ["Listrik padam", "listrik padam"], ["Ombak tinggi di pantai", "ombak tinggi di pantai"], ["Tidak ada", null]]},
  ],
  kekeringan: [
    {tanya: "Apa tanda pertama bahwa air mulai sulit? Boleh pilih lebih dari satu.", banyak: true, awalan: "Tanda awal yang dirasakan:", opsi: [["Hujan tidak turun lama", "hujan lama tidak turun"], ["Air sumur atau mata air mengecil", "debit sumur atau mata air mengecil"], ["Sungai, embung, atau waduk menyusut", "sungai, embung, atau waduk menyusut"], ["Tanaman layu atau tanah retak", "tanaman layu dan tanah retak"], ["Tidak tahu", null]]},
    {tanya: "Sejak kapan air mulai sulit?", opsi: [["Kurang dari 2 minggu", "Kesulitan air bersih berlangsung kurang dari dua minggu."], ["2 minggu sampai 1 bulan", "Kesulitan air bersih berlangsung dua minggu sampai satu bulan."], ["1 sampai 3 bulan", "Kesulitan air bersih berlangsung satu sampai tiga bulan."], ["Lebih dari 3 bulan", "Kesulitan air bersih berlangsung lebih dari tiga bulan."]]},
    {tanya: "Sumber air apa yang sudah mengering?", banyak: true, awalan: "Sumber air yang mengering:", opsi: [["Sumur gali", "sumur gali"], ["Sumur bor atau pompa", "sumur bor atau pompa"], ["Mata air", "mata air"], ["Sungai, embung, atau waduk", "sungai, embung, atau waduk"], ["Air PDAM atau pipa", "air PDAM atau perpipaan"], ["Belum ada yang mengering", null]]},
    {tanya: "Bagaimana warga mendapat air sekarang?", bahaya: "Air keruh atau tercemar bisa menyebabkan diare. Rebus hingga mendidih atau gunakan tablet klorin.", opsi: [["Antre di sumber yang tersisa", "Warga mengantre di sumber air yang tersisa."], ["Membeli air galon atau tangki", "Warga membeli air untuk kebutuhan sehari-hari."], ["Mengambil dari tempat jauh", "Warga mengambil air dari tempat yang jauh."], ["Sudah ada kiriman air", "Sudah ada distribusi air bersih untuk warga."], ["Memakai air sungai atau genangan keruh", "Sebagian warga memakai air keruh yang tidak layak minum.", true]]},
    {tanya: "Apa dampak yang terlihat?", banyak: true, awalan: "Dampak yang terlihat:", opsi: [["Tanaman mati atau gagal panen", "tanaman mati atau gagal panen"], ["Ternak kekurangan air", "ternak kekurangan air"], ["Warga diare atau sakit kulit", "warga diare atau sakit kulit"], ["Sekolah atau tempat ibadah kekurangan air", "sekolah atau tempat ibadah kekurangan air"], ["Tidak ada dampak yang terlihat", null]]},
    {tanya: "Apakah ada bahaya lanjutan?", banyak: true, awalan: "Potensi bahaya lanjutan:", bahaya: "Lahan kering mudah terbakar: jangan membakar sampah atau lahan, laporkan asap pertama ke 112 atau Manggala Agni.", opsi: [["Kemarau masih panjang", "kemarau diperkirakan masih panjang"], ["Lahan sangat kering, mudah terbakar", "lahan sangat kering dan mudah terbakar", true], ["Harga air makin naik", "harga air makin naik"], ["Tidak ada", null]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Tanah retak-retak", "tanah retak-retak"], ["Sungai kering total", "sungai kering total"], ["Kabut asap", "kabut asap"], ["Warga mengungsi sementara untuk mencari air", "warga berpindah sementara untuk mencari air"], ["Tidak ada", null]]},
  ],
  karhutla: [
    {tanya: "Apa yang terbakar?", opsi: [["Hutan", "Terjadi kebakaran hutan"], ["Kebun atau ladang", "Terjadi kebakaran di kebun atau ladang"], ["Semak atau padang rumput", "Terjadi kebakaran semak belukar atau padang rumput"], ["Lahan gambut (tanah hitam berserat)", "Terjadi kebakaran di lahan gambut"], ["Lahan kosong atau pekarangan", "Terjadi kebakaran di lahan kosong atau pekarangan"], ["Tidak tahu", "Terjadi kebakaran lahan"]]},
    {tanya: "Bagaimana Anda pertama tahu ada api?", opsi: [["Melihat asap membumbung", "Api diketahui pertama kali dari asap yang membumbung."], ["Melihat api menyala", "Api diketahui pertama kali dari nyala api."], ["Mencium bau terbakar", "Api diketahui pertama kali dari bau terbakar."], ["Asap keluar dari tanah, tanpa api", "Api diketahui pertama kali dari asap yang keluar dari tanah tanpa nyala api."], ["Diberi tahu warga lain", "Api diketahui pertama kali dari laporan warga."]]},
    {tanya: "Apa dugaan penyebabnya?", opsi: [["Pembukaan lahan dengan membakar", "Kebakaran diduga berasal dari pembukaan lahan dengan cara membakar."], ["Membakar sampah atau semak yang menjalar", "Kebakaran diduga berasal dari pembakaran sampah atau semak yang menjalar."], ["Puntung rokok, api unggun, atau sisa memasak", "Kebakaran diduga berasal dari puntung rokok, api unggun, atau sisa memasak."], ["Petir", "Kebakaran diduga akibat sambaran petir."], ["Cuaca sangat kering saja", "Kebakaran terjadi saat cuaca sangat kering."], ["Tidak tahu", "Penyebab kebakaran belum diketahui."]]},
    {tanya: "Bagaimana apinya sekarang?", bahaya: "Jangan memadamkan api besar sendirian. Telepon 112 atau Manggala Agni, jauhi arah angin dan lahan gambut yang berasap (tanah bisa ambles).", opsi: [["Menjalar cepat di permukaan, tertiup angin", "Saat dilaporkan, api menjalar cepat di permukaan tertiup angin.", true], ["Asap tebal, tanpa nyala (di bawah tanah)", "Saat dilaporkan, api membara di bawah tanah dengan asap tebal tanpa nyala.", true], ["Api kecil di beberapa titik", "Saat dilaporkan, api terlihat kecil di beberapa titik."], ["Padam, masih berasap atau berbara", "Saat dilaporkan, api sudah padam namun masih berasap atau berbara."], ["Sudah padam", "Saat dilaporkan, api sudah padam."]]},
    {tanya: "Ke arah mana api mengancam?", banyak: true, awalan: "Api mengancam", bahaya: "Jika api mendekati rumah atau fasilitas berbahaya: evakuasi warga lebih dulu, hubungi damkar atau 112.", opsi: [["Permukiman atau rumah", "permukiman atau rumah", true], ["Kebun atau lahan warga", "kebun atau lahan warga"], ["Jalan", "jalan"], ["Fasilitas berbahaya (SPBU, gudang, tabung gas)", "fasilitas berbahaya seperti SPBU atau gudang", true], ["Tidak mengancam apa pun", null]]},
    {tanya: "Bagaimana asapnya?", bahaya: "Pakai masker N95 atau kain basah, tetap di dalam ruangan. Balita, lansia, dan penderita asma sebaiknya ke tempat berudara bersih; bila sesak, segera ke fasilitas kesehatan.", opsi: [["Tidak ada asap", "Tidak terlihat asap."], ["Tipis, berbau", "Asap yang timbul tipis."], ["Tebal, jarak pandang pendek, mata perih", "Asap tebal, jarak pandang pendek, dan mata terasa perih."], ["Tebal, warga sesak napas", "Asap tebal mengganggu pernapasan warga.", true]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Api muncul lagi setelah padam", "api muncul kembali setelah dipadamkan"], ["Sekolah diliburkan", "sekolah diliburkan"], ["Jalan tertutup asap", "jalan tertutup asap"], ["Hewan liar keluar ke permukiman", "hewan liar keluar ke permukiman"], ["Abu beterbangan", "abu beterbangan"], ["Tidak ada", null]]},
  ],
  gempa: [
    {tanya: "Apa yang pertama Anda rasakan?", opsi: [["Getaran halus lalu membesar", "Warga merasakan getaran yang awalnya halus lalu membesar."], ["Hentakan keras mendadak", "Warga merasakan hentakan keras mendadak."], ["Goyangan bergelombang pelan dan lama", "Warga merasakan goyangan bergelombang pelan dan lama."], ["Bunyi gemuruh sebelum terasa", "Warga mendengar bunyi gemuruh sebelum guncangan terasa."]]},
    {tanya: "Seberapa lama guncangan terasa?", bahaya: "Jika Anda di dekat pantai dan guncangan lama: segera naik ke tempat tinggi atau gedung kokoh, jauh dari pantai, tanpa menunggu sirene. Tetap di sana sampai BMKG mengumumkan peringatan berakhir.", opsi: [["Sebentar, hitungan detik", "Guncangan berlangsung singkat, hanya hitungan detik."], ["Cukup lama, sekitar setengah menit", "Guncangan berlangsung cukup lama, sekitar setengah menit.", true], ["Sangat lama, lebih dari setengah menit", "Guncangan berlangsung sangat lama, lebih dari setengah menit.", true], ["Tidak tahu", null]]},
    {tanya: "Apa yang dilakukan warga sekitar?", opsi: [["Tidak ada yang keluar rumah", "Sebagian besar warga tetap berada di dalam rumah."], ["Sebagian keluar rumah", "Sebagian warga keluar rumah."], ["Hampir semua lari keluar, panik", "Hampir semua warga berlari keluar rumah dalam keadaan panik."], ["Sulit berdiri atau berjalan", "Guncangan membuat warga sulit berdiri atau berjalan."]]},
    {tanya: "Sesudah guncangan, apa yang terjadi di sekitar? Boleh pilih lebih dari satu.", banyak: true, awalan: "Sesudah gempa terlihat:", bahaya: "Air laut tidak biasa: ke tempat tinggi sekarang. Bau gas atau api: jauhi bangunan, jangan menyalakan api atau listrik. Orang terjebak: 112 atau Basarnas 115.", opsi: [["Air laut surut atau naik tidak biasa", "air laut surut atau naik tidak biasa", true], ["Tanah retak, ambles, atau keluar lumpur dan pasir", "tanah retak, ambles, atau mengeluarkan lumpur dan pasir", true], ["Longsor di lereng", "longsor di lereng"], ["Bau gas atau ada api", "bau gas atau api", true], ["Listrik padam atau kabel putus", "listrik padam atau kabel putus"], ["Ada orang terjebak di reruntuhan", "ada orang terjebak di reruntuhan", true], ["Tidak ada yang terlihat", null]]},
    {tanya: "Bagaimana gempa susulan?", bahaya: "Gempa susulan bisa lebih kuat. Tetap di tempat terbuka, jauh dari bangunan retak.", opsi: [["Belum terasa", "Belum terasa gempa susulan."], ["Terasa satu dua kali, kecil", "Terasa gempa susulan satu dua kali dengan getaran kecil."], ["Terasa berkali-kali", "Warga masih merasakan gempa susulan berkali-kali."], ["Ada yang lebih kuat dari yang pertama", "Terasa gempa susulan yang lebih kuat dari gempa pertama.", true]]},
    {tanya: "Di mana warga sekarang?", opsi: [["Di rumah masing-masing", "Warga berada di rumah masing-masing."], ["Berkumpul di lapangan terbuka", "Warga berkumpul di lapangan terbuka."], ["Sudah mengungsi ke tempat tinggi atau tenda", "Warga sudah mengungsi ke tempat tinggi atau tenda."], ["Takut kembali ke rumah", "Warga takut kembali ke rumah."]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Hewan gelisah", "hewan gelisah"], ["Air sumur keruh atau berubah", "air sumur keruh atau berubah"], ["Bangunan tinggi bergoyang", "bangunan tinggi bergoyang"], ["Suara dentuman", "suara dentuman"], ["Tidak ada", null]]},
  ],
  tsunami: [
    {tanya: "Apa tanda pertama yang Anda lihat atau rasakan?", bahaya: "Segera naik ke tempat tinggi atau gedung kokoh jauh dari pantai, jangan menonton laut, dan tetap di sana sampai BMKG mengumumkan peringatan berakhir. Hubungi 112.", opsi: [["Gempa kuat dan lama", "Setelah gempa kuat dan lama terasa, air laut naik ke daratan", true], ["Air laut surut tiba-tiba", "Air laut surut tiba-tiba, lalu gelombang besar datang", true], ["Gemuruh keras dari laut", "Terdengar gemuruh keras dari laut, lalu gelombang besar datang", true], ["Sirene peringatan berbunyi", "Sirene peringatan berbunyi, lalu gelombang datang ke daratan", true], ["Tidak ada tanda, gelombang langsung datang", "Gelombang besar datang dari laut tanpa tanda yang terlihat", true]]},
    {tanya: "Seperti apa air datang?", bahaya: "Gelombang pertama bukan yang terakhir. Jangan turun sebelum ada pengumuman resmi bahwa peringatan berakhir.", opsi: [["Naik pelan seperti pasang cepat", "Air naik seperti pasang yang sangat cepat."], ["Seperti dinding air", "Air datang seperti dinding air."], ["Datang berkali-kali", "Gelombang datang berulang kali."], ["Datang dengan suara gemuruh", "Air datang disertai suara gemuruh."]]},
    {tanya: "Sampai mana air masuk?", opsi: [["Hanya sampai pantai", "Air mencapai bibir pantai."], ["Masuk ke permukiman dekat pantai", "Air masuk ke permukiman dekat pantai."], ["Jauh ke darat melewati permukiman", "Air masuk jauh ke daratan melewati permukiman."], ["Menyusuri sungai ke hulu", "Air menyusuri sungai ke arah hulu."]]},
    {tanya: "Apa yang terseret atau terdampar?", banyak: true, awalan: "Air membawa serta", bahaya: "Warga hilang: laporkan perkiraan lokasi terakhir ke 112 atau Basarnas 115, jangan masuk air yang masih surut-pasang.", opsi: [["Perahu atau kapal ke darat", "perahu atau kapal terdampar ke darat"], ["Rumah hanyut atau roboh", "rumah hanyut atau roboh"], ["Kendaraan terseret", "kendaraan terseret"], ["Puing dan pohon menumpuk", "puing dan pohon menumpuk"], ["Warga hanyut atau hilang", "warga hanyut atau hilang", true], ["Tidak ada", null]]},
    {tanya: "Bagaimana warga?", bahaya: "Bila jalur macet, naik ke gedung kokoh bertingkat atau perbukitan terdekat dengan berjalan kaki.", opsi: [["Sudah di tempat tinggi", "Warga sudah menyelamatkan diri ke tempat tinggi."], ["Sedang bergerak naik", "Warga sedang bergerak ke tempat tinggi."], ["Sebagian belum mengungsi", "Sebagian warga belum mengungsi.", true], ["Jalur evakuasi macet atau tertutup", "Jalur evakuasi macet atau tertutup.", true]]},
    {tanya: "Bagaimana laut sekarang?", bahaya: "Tetap di tempat tinggi sampai BMKG mengumumkan peringatan berakhir. Gelombang susulan bisa lebih besar.", opsi: [["Masih bergejolak, gelombang berulang", "Saat dilaporkan, laut masih bergejolak dan gelombang berulang.", true], ["Air surut lagi", "Saat dilaporkan, air laut kembali surut.", true], ["Tenang, belum ada pernyataan resmi", "Saat dilaporkan, laut tampak tenang namun belum ada pengumuman resmi bahwa peringatan berakhir."], ["Tidak tahu", "Kondisi laut saat dilaporkan belum diketahui."]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Gempa susulan", "gempa susulan"], ["Kebakaran", "kebakaran"], ["Listrik padam, jalan terputus", "listrik padam dan jalan terputus"], ["Ikan atau biota terdampar", "ikan atau biota laut terdampar"], ["Sirene tidak berbunyi", "sirene tidak berbunyi"], ["Tidak ada", null]]},
  ],
  erupsi: [
    {tanya: "Sebelum erupsi, apa yang terlihat atau terasa? Boleh pilih lebih dari satu.", banyak: true, awalan: "Sebelum erupsi,", opsi: [["Getaran atau gempa terasa", "terasa getaran atau gempa dari arah gunung"], ["Suara gemuruh atau dentuman", "terdengar suara gemuruh atau dentuman"], ["Bau belerang", "tercium bau belerang"], ["Air sumber berubah hangat atau keruh", "air sumber berubah hangat atau keruh"], ["Hewan hutan turun ke permukiman", "hewan hutan turun ke permukiman"], ["Tidak ada tanda", null]]},
    {tanya: "Apa yang keluar dari gunung?", banyak: true, awalan: "Erupsi disertai", bahaya: "Awan panas atau lahar: tinggalkan radius dan bantaran sungai sekarang, ikuti arahan PVMBG dan BPBD, jangan menonton dari dekat.", opsi: [["Kolom asap atau abu menjulang", "kolom asap atau abu menjulang"], ["Hujan abu", "hujan abu"], ["Lontaran batu pijar atau kerikil", "lontaran batu pijar atau kerikil"], ["Awan panas atau guguran", "awan panas atau guguran", true], ["Lahar atau lumpur di sungai", "aliran lahar di sungai", true], ["Lava pijar mengalir", "aliran lava pijar"]]},
    {tanya: "Seperti apa langit dan udara di lokasi Anda?", bahaya: "Pakai masker N95 atau kain basah, kacamata, tetap di dalam ruangan bila abu tebal, bersihkan atap perlahan agar tidak runtuh.", opsi: [["Normal", "Langit di lokasi tampak normal."], ["Mendung keabuan", "Langit di lokasi mendung keabuan karena abu."], ["Gelap seperti malam di siang hari", "Langit di lokasi gelap seperti malam di siang hari."], ["Jarak pandang pendek, napas sesak", "Jarak pandang pendek dan warga sesak napas.", true]]},
    {tanya: "Bagaimana sungai yang berhulu di gunung?", bahaya: "Jauhi aliran dan bantaran sungai; lahar bisa datang meski hujan hanya di puncak.", opsi: [["Normal", "Aliran sungai yang berhulu di gunung tampak normal."], ["Debit naik dan keruh", "Debit sungai yang berhulu di gunung naik dan keruh."], ["Mengalir lumpur pekat membawa batu", "Sungai mengalirkan lumpur pekat membawa batu.", true], ["Tiba-tiba kering", "Sungai tiba-tiba kering.", true]]},
    {tanya: "Bagaimana warga di sekitar?", bahaya: "Warga di radius berbahaya harus dievakuasi ke luar radius yang ditetapkan PVMBG dan BPBD.", opsi: [["Beraktivitas seperti biasa", "Warga masih beraktivitas seperti biasa."], ["Sebagian sudah mengungsi", "Sebagian warga sudah mengungsi."], ["Semua sudah mengungsi", "Seluruh warga di zona rawan sudah mengungsi."], ["Masih ada warga di radius berbahaya", "Masih ada warga di dalam radius berbahaya.", true]]},
    {tanya: "Bagaimana gunung sekarang?", bahaya: "Erupsi bisa berulang tanpa banyak jeda; tetap di luar radius yang ditetapkan.", opsi: [["Masih terus erupsi atau bergemuruh", "Saat dilaporkan, gunung masih terus erupsi atau bergemuruh.", true], ["Berhenti, masih berasap", "Saat dilaporkan, erupsi berhenti dan gunung masih berasap."], ["Tampak tenang", "Saat dilaporkan, gunung tampak tenang."], ["Tidak tahu", "Kondisi gunung saat dilaporkan belum diketahui."]]},
    {tanya: "Apa dampak yang dialami warga? Boleh pilih lebih dari satu.", banyak: true, awalan: "Dampak yang terlihat:", bahaya: "Abu basah berat dan bisa meruntuhkan atap. Bersihkan atap perlahan dengan pelindung napas, jangan menyapu saat abu masih turun.", opsi: [["Mata perih, batuk", "warga mengalami mata perih dan batuk"], ["Atap tertimbun abu", "atap tertimbun abu", true], ["Tanaman dan ternak tertutup abu", "tanaman dan ternak tertutup abu"], ["Sekolah atau kegiatan diliburkan", "sekolah atau kegiatan diliburkan"], ["Bandara atau jalan ditutup", "bandara atau jalan ditutup"], ["Tidak ada", null]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Gempa terasa lagi", "gempa terasa lagi"], ["Hujan kerikil", "hujan kerikil"], ["Sirene atau kentongan berbunyi", "sirene atau kentongan berbunyi"], ["Listrik padam", "listrik padam"], ["Air sumur keruh", "air sumur keruh"], ["Tidak ada", null]]},
  ],
  kebakaran_gedung: [
    {tanya: "Bagaimana Anda pertama tahu ada kebakaran?", opsi: [["Melihat asap", "Kebakaran diketahui pertama kali dari asap yang membumbung."], ["Melihat api", "Kebakaran diketahui pertama kali dari nyala api."], ["Mendengar ledakan atau letupan", "Kebakaran diketahui pertama kali dari suara ledakan atau letupan."], ["Mencium bau gosong atau gas", "Kebakaran diketahui pertama kali dari bau gosong atau gas."], ["Teriakan warga", "Kebakaran diketahui pertama kali dari teriakan warga."]]},
    {tanya: "Apa dugaan penyebabnya?", opsi: [["Korsleting listrik", "Kebakaran diduga akibat korsleting listrik"], ["Kompor atau tabung gas", "Kebakaran diduga berasal dari kompor atau tabung gas"], ["Lilin, rokok, obat nyamuk, atau dupa", "Kebakaran diduga berasal dari lilin, rokok, obat nyamuk, atau dupa"], ["Membakar sampah yang menjalar", "Kebakaran diduga berasal dari pembakaran sampah yang menjalar"], ["Kendaraan atau pengisian bahan bakar", "Kebakaran diduga berasal dari kendaraan atau pengisian bahan bakar"], ["Tidak tahu", "Kebakaran terjadi dengan penyebab yang belum diketahui"]]},
    {tanya: "Bangunan apa yang terbakar?", opsi: [["Rumah tinggal", "dan menghanguskan rumah tinggal."], ["Toko, kios, atau pasar", "dan menghanguskan toko, kios, atau pasar."], ["Pabrik, gudang, atau bengkel", "dan menghanguskan pabrik, gudang, atau bengkel."], ["Kantor, sekolah, atau asrama", "dan menghanguskan kantor, sekolah, atau asrama."], ["Banyak jenis bangunan sekaligus", "dan menghanguskan beberapa jenis bangunan sekaligus."]]},
    {tanya: "Bagaimana api menyebar?", bahaya: "Warga di bangunan sebelah dan sekitar agar segera keluar membawa dokumen penting, jauhi arah angin, beri jalan untuk damkar.", opsi: [["Terbatas di satu bangunan", "Api terbatas di satu bangunan."], ["Merambat ke bangunan sebelah", "Api merambat ke bangunan di sebelahnya.", true], ["Menjalar cepat karena angin", "Api menjalar cepat karena tertiup angin.", true], ["Sulit dijangkau karena gang sempit", "Api sulit dijangkau karena akses gang sempit."]]},
    {tanya: "Apakah ada bahaya langsung di sana? Boleh pilih lebih dari satu.", banyak: true, awalan: "Bahaya langsung yang terlihat:", bahaya: "Jangan masuk menyelamatkan barang. Orang terjebak: telepon 112 atau damkar 113, sebut lantai dan sisi bangunan. Jauhi bangunan yang bergemeretak atau miring.", opsi: [["Tabung gas atau bahan mudah meledak", "ada tabung gas atau bahan mudah meledak di dalam", true], ["Asap hitam tebal", "asap hitam tebal"], ["Orang masih terjebak di dalam", "ada orang masih terjebak di dalam", true], ["Kabel listrik atau trafo menyala", "kabel listrik atau trafo menyala", true], ["Bangunan mulai runtuh", "bangunan mulai runtuh", true], ["Tidak ada", null]]},
    {tanya: "Bagaimana apinya sekarang?", bahaya: "Api masih membesar: menjauh minimal satu blok dan jangan menghalangi jalan damkar.", opsi: [["Masih membesar", "Saat dilaporkan, api masih membesar.", true], ["Masih menyala, mulai terkendali", "Saat dilaporkan, api masih menyala namun mulai terkendali."], ["Padam, masih berasap", "Saat dilaporkan, api sudah padam namun masih berasap."], ["Padam total", "Saat dilaporkan, api sudah padam."]]},
    {tanya: "Ada hal lain yang Anda lihat? Boleh pilih lebih dari satu.", banyak: true, awalan: "Fenomena lain yang terlihat:", opsi: [["Ledakan susulan", "terdengar ledakan susulan"], ["Air untuk memadamkan kurang", "air untuk memadamkan kurang"], ["Hidran tidak berfungsi", "hidran tidak berfungsi"], ["Listrik dipadamkan", "listrik dipadamkan"], ["Warga membantu memadamkan dengan ember", "warga membantu memadamkan dengan ember"], ["Tidak ada", null]]},
  ],
};
/* frasa langkah dirangkai: langkah yang diawali huruf kecil menyambung kalimat sebelumnya */
export function rangkaiKronologi(frasa) {
  return frasa.reduce((t, f) => !t ? f : /^[a-z]/.test(f) ? `${t.replace(/\.$/, "")} ${f}` : `${/[.!?]$/.test(t) ? t : `${t}.`} ${f}`, "").replace(/([^.!?])$/, "$1.");
}

/* langkah kronologi lengkap untuk satu jenis (lama kejadian dan fenomena lain sudah tertulis per jenis sejak riset 19 Nov 2026) */
// langkah pilih-banyak selalu punya "Lainnya" (diketik sendiri) sebelum pilihan "Tidak ada" (pemilik 19 Nov 2026: "harusnya ada pilihan Lainnya")
export const langkahKronologi = jenis => (KRONOLOGI[jenis] || []).map(l => {
  if (!l.banyak || l.opsi.some(o => o[0] === "Lainnya")) return l;
  const akhir = l.opsi.findIndex(o => o[1] == null && /^tidak/i.test(o[0])), opsi = [...l.opsi];
  opsi.splice(akhir < 0 ? opsi.length : akhir, 0, ["Lainnya", null]);
  return {...l, opsi};
});

/* nomor seluler Indonesia yang masuk akal: 62 8x lalu 7 sampai 10 angka (08xx 10 sampai 13 angka); angka sama 7 kali beruntun
   atau deret naik/turun 7 angka (nomor contoh 0812 3456 7890) dianggap aneh dan diminta ulang (pemilik 26 Nov 2026) */
export const nomorSeluler = n => /^628[1-9]\d{6,9}$/.test(String(n || "")) && !/(\d)\1{6}/.test(n) && !/0123456|1234567|2345678|3456789|9876543|8765432|7654321|6543210/.test(String(n).slice(2));

/* ---------- Lapor Kegiatan (data/kajian-bnpb/lapor-prabencana: KEPUTUSAN D24-D28, ALGORITMA 7) ----------
   Mode sesi sendiri, bukan jenis baru di JENIS: tanpa isian korban, rumah, atau pengungsian. Urutan isian tetap; isian berikutnya = isian pertama yang masih kosong.
   Kategori dari berkas beku src/lapor_kegiatan_kategori.json (D25, Q7); selama berkas itu bawaan sementara hanya "Lainnya". */
import KG_BERKAS from "./lapor_kegiatan_kategori.js";   // cermin JS dari berkas beku .json (Miniflare uji Worker hanya memuat ESModule)
export const KG_URUTAN = ["arah", "kategori", "lokasi", "waktu", "uraian", "foto", "dihubungi"];
export const KG_ARAH = [["naik", KG_BERKAS.arah?.naik || "Menaikkan risiko", "Kegiatan atau kondisi yang membuat bencana lebih mungkin atau lebih parah"],
  ["turun", KG_BERKAS.arah?.turun || "Menurunkan risiko", "Kegiatan atau kondisi yang membuat bencana lebih kecil kemungkinannya atau dampaknya"]];
export const KG_SUMBER_KATEGORI = KG_BERKAS.sumber || null;
/* kategori untuk satu arah: yang arahnya sama, lalu "Lainnya" (arah null) selalu di akhir */
export const kategoriKegiatan = arah => {
  const semua = Array.isArray(KG_BERKAS.kategori) ? KG_BERKAS.kategori.filter(k => k && typeof k.nama === "string" && k.nama.length <= 60) : [];
  const milik = semua.filter(k => k.arah === arah && k.nama !== "Lainnya").map(k => k.nama);
  return [...new Set([...milik, "Lainnya"])];
};
export const KG_WAKTU = ["Hari ini", "Minggu ini", "Sudah lama berlangsung", "Tanggal tertentu"];
/* "Sudah melapor ke siapa?" (ALUR C.8) */
export const KG_DIHUBUNGI = ["Belum ke siapa pun", "RT/RW atau desa", "BPBD", "Dinas lain", "Lainnya"];
/* saringan luar topik selama mode kegiatan (ALGORITMA 7): kata yang menandai cerita kegiatan atau kondisi lingkungan, ditambah kata dari nama kategori berkas beku.
   ponytail: daftar dasar ini sementara selama berkas kategori hanya "Lainnya"; kata nama 20 kategori InaRISK ikut otomatis saat berkas diisi (Q7). */
const KG_KATA_DASAR = ["tebang", "ditebang", "penebangan", "gundul", "penggundulan", "hutan", "tambang", "galian", "menggali", "pasir", "batu", "bakar", "membakar", "pembakaran",
  "sampah", "selokan", "saluran", "drainase", "sungai", "kali", "tanggul", "bendungan", "waduk", "embung", "talud", "tebing", "lereng", "retak", "longsor", "banjir", "bangunan",
  "membangun", "pembangunan", "urug", "timbun", "reklamasi", "mangrove", "bakau", "tanam", "menanam", "penanaman", "reboisasi", "penghijauan", "sumur", "resapan", "biopori",
  "jalur", "evakuasi", "rambu", "sirene", "latihan", "simulasi", "gotong", "royong", "kerja bakti", "normalisasi", "pengerukan", "lahan", "kebun", "sawit", "gambut", "kanal",
  "sekat", "pantai", "abrasi", "jembatan", "jalan", "kegiatan", "proyek", "alat berat", "ekskavator"];
const kataKategori = () => (Array.isArray(KG_BERKAS.kategori) ? KG_BERKAS.kategori : []).flatMap(k => String(k?.nama || "").toLowerCase().split(/[^\p{L}]+/u)).filter(w => w.length > 3 && w !== "lainnya");
const lolosRegex = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
export const RE_KEGIATAN = new RegExp(`\\b(${[...new Set([...KG_KATA_DASAR, ...kataKategori()])].map(lolosRegex).join("|")})`, "i");
