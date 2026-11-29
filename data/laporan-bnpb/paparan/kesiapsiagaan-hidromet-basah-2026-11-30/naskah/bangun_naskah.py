# Naskah paparan Kepala BNPB, Rakor Antisipasi Bencana Hidrometeorologi Basah, 30 November 2026.
# Gaya dan mesin dipakai ulang dari naskah AMMDM ke-14 (data/kegiatan-bnpb/ammdm-14-251126/sumber/bangun_desain.py);
# berkas AMMDM hanya diimpor, tidak diubah.
# Sumber isi satu-satunya: teks deck final
#   ~/.claude/skills/ppt-konsultan/bnpb/assets/proyek-hidromet-basah-301126/keluaran/
#   Paparan Kepala BNPB Kesiapsiagaan Hidromet Basah 301126.pdf (31 halaman).
# ((kurung ganda)) = petunjuk panggung (miring, tidak dibacakan). Kata kunci di KUNCI dicetak tebal navy.
# Pakai: PYTHONUTF8=1 python -I bangun_naskah.py [folder_keluar]   (dua lintasan: nomor halaman dari PDF LibreOffice)
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

AKAR = Path(r"D:\Project\Work\BNPB\poskokarhutla")
sys.path.insert(0, str(AKAR / "data/kegiatan-bnpb/ammdm-14-251126/sumber"))
import bangun_desain as BD                     # noqa: E402  (mesin gaya AMMDM)
from bangun_desain import (Naskah, huruf, shade, p_border, tbl_borders, tetap, margin_sel, tautan,  # noqa: E402
                           NAVY, ORANYE, BIRU, TEKS2, TEKS3, GARIS, LEBAR, SOFFICE, RE_POT)
from docx.enum.section import WD_SECTION       # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement               # noqa: E402
from docx.oxml.ns import qn                     # noqa: E402
from docx.shared import Pt, Cm                  # noqa: E402

KELUAR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
NAMA = "Naskah Paparan Kepala BNPB Rakor Hidromet Basah 301126"
JUDUL_DOK = "Naskah Paparan Kepala BNPB, Rakor Antisipasi Bencana Hidrometeorologi Basah"
KATA_MENIT = 120        # tempo bicara pidato resmi
JUMLAH_SLIDE = 31

# ---------------------------------------------------------------- kata kunci (tebal navy)
KUNCI = [
    r"KRIS", r"Kolaborasi", r"Responsif", r"Integratif", r"Sinkronisasi", r"seutas tali",
    r"lebih awal", r"jembatan", r"status siaga darurat lebih awal",
    r"375 kejadian hidrometeorologi basah", r"1\.253", r"2\.498", r"56,9%",
    r"149 dari 514 kabupaten/kota", r"9,0 juta jiwa", r"paling lambat 3 hari", r"paling lambat 24 jam",
    r"1\.202 jiwa meninggal dunia", r"1\.202 korban jiwa", r"970\.876 jiwa mengungsi",
    r"Rp205,26 triliun", r"18 provinsi", r"36,9%", r"61,1%", r"120 kabupaten/kota",
    r"218 kabupaten/kota", r"5 provinsi dan 21 kabupaten/kota", r"8 provinsi", r"Lebak dan Sukabumi",
    r"6 dokumen pokok", r"enam dokumen pokok", r"99 sirene", r"47 kabupaten/kota", r"50,91%", r"26,97%",
    r"504 kabupaten/kota", r"10 sampai 16 Desember 2026", r"Rp564,57 miliar", r"36 pemerintah daerah", r"7 Desember 2026",
    r"mencegah korban", r"data penerima yang rapi", r"delapan arahan",
    r"Tidak ada tanggap darurat yang efektif tanpa kesiapsiagaan yang optimal",
    r"tidak ada tanggap darurat yang efektif tanpa kesiapsiagaan yang optimal",
    r"(?<=^)(?:Pertama|Kedua|Ketiga|Keempat|Kelima|Keenam|Ketujuh|Kedelapan),",
]
BD.RE_KUNCI["id"] = re.compile(
    "(" + "|".join(f"(?<![\\w-]){x}" if not x.startswith("(?<=^)") else "^" + x[6:]
                   for x in sorted(KUNCI, key=len, reverse=True)) + r")(?![\w-])")

# ---------------------------------------------------------------- isi
SAPA = [
    "Yang terhormat Bapak Menteri Dalam Negeri Republik Indonesia,",
    "Yang terhormat para menteri dan pimpinan kementerian dan lembaga,",
    "Yang terhormat para gubernur,",
    "Yang terhormat para bupati dan wali kota,",
    "Hadirin yang saya hormati,",
]

BAGIAN = [
# ---------------------------------------------------------------- pembuka
{"label": "PEMBUKA", "judul": "Salam, Pengantar, dan Cara Kerja KRIS", "pendek": "Pembuka", "kunci": "b0",
 "slide": [
  (1, "Sampul", "Salam, sapaan, dan maksud paparan", SAPA + [
   "",
   "Assalamu'alaikum warahmatullahi wabarakatuh, salam sejahtera bagi kita semua, shalom, om swastiastu, namo buddhaya, salam kebajikan.",
   "Puji syukur kita panjatkan ke hadirat Tuhan Yang Maha Esa, karena atas rahmat-Nya kita dapat berkumpul dalam Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah ini.",
   "Saya menyampaikan terima kasih kepada Bapak Menteri Dalam Negeri atas kesempatan untuk menyampaikan paparan di hadapan para gubernur, bupati, dan wali kota.",
   "Pada kesempatan ini saya akan memaparkan arahan dan langkah kesiapsiagaan menghadapi puncak musim hujan 2026/2027.",
  ]),
  (2, "Daftar isi", "Empat bagian paparan", [
   "Paparan saya terdiri atas empat bagian: kondisi dan ancaman bencana hidrometeorologi basah, status siaga darurat sebagai jembatan dukungan pusat, kesiapan dan upaya BNPB, serta arahan kepada kepala daerah.",
  ]),
  (3, "Empat untai KRIS", "Cara kerja KRIS dan analogi tali", [
   "Sebelum masuk ke data, izinkan saya menyampaikan cara kerja BNPB dalam setiap penanganan bencana, yaitu KRIS: Kolaborasi, Responsif, Integratif, dan Sinkronisasi.",
   "Kolaborasi berarti pemerintah pusat dan daerah bersama TNI dan Polri bekerja untuk satu tujuan. Responsif berarti peringatan dini segera diubah menjadi penetapan status dan tindakan di lapangan. Integratif berarti data dan sumber daya pusat dan daerah dipadukan di bawah satu komando. Sinkronisasi berarti waktu dan peran setiap lembaga diselaraskan agar tidak tumpang tindih.",
   "Kami menggambarkannya sebagai seutas tali. Satu untai mudah putus, tetapi empat untai yang dipilin menjadi satu jauh lebih kuat. Begitu pula kekuatan penanggulangan bencana terletak pada pilinan pusat dan daerah.",
  ]),
 ]},
# ---------------------------------------------------------------- 01
{"label": "BAGIAN 01, SLIDE 4 SAMPAI 12", "judul": "Kondisi dan Ancaman Bencana Hidrometeorologi Basah", "pendek": "Kondisi dan Ancaman", "kunci": "b1",
 "slide": [
  (4, "Pembatas bagian 01", "Peralihan ke bagian pertama", [
   "Bapak dan Ibu sekalian, saya mulai dengan bagian pertama, yaitu kondisi dan ancaman bencana hidrometeorologi basah.",
  ]),
  (5, "Ringkasan eksekutif", "Status siaga darurat sebagai jembatan; lima arahan utama", [
   "Pesan utama paparan ini adalah puncak musim hujan pada Desember menuntut daerah menetapkan status siaga darurat lebih awal agar dukungan pusat segera masuk. Status siaga darurat adalah jembatan antara kesiapsiagaan dan tanggap darurat.",
   "BMKG memprakirakan puncak musim hujan terjadi pada Desember di lebih dari sepertiga daratan Indonesia, dengan peringatan Awas hujan di 2 kabupaten, Siaga di 8 provinsi, dan Siaga hujan lebat di 18 provinsi sampai 3 Desember. Namun status siaga darurat baru berlaku di 5 provinsi dan 21 kabupaten/kota.",
   "Sejak status ditetapkan, daerah dapat meminta Dana Siap Pakai, logistik, peralatan, dan pendampingan BNPB dengan 6 dokumen pokok. Tahun lalu, Desember 2025 mencatat 375 kejadian hidrometeorologi basah, terbanyak dalam setahun, termasuk banjir dan longsor Sumatra yang menelan 1.202 korban jiwa. Pemutakhiran laporan kejadian ke DIBI juga belum merata antardaerah.",
   "Karena itu ada lima arahan utama: tetapkan status siaga darurat, aktifkan posko dan Pusdalops, siapkan evakuasi dini, mutakhirkan data kebencanaan, dan ajukan dukungan pusat. Rinciannya akan saya sampaikan pada bagian akhir.",
  ]),
  (6, "Kejadian per bulan", "375 kejadian Desember 2025; dampak 2026", [
   "Mari kita lihat polanya. Desember 2025 mencatat 375 kejadian hidrometeorologi basah, terbanyak dalam dua belas bulan terakhir. Jumlahnya menurun sampai titik terendah, 19 kejadian, pada Agustus, lalu naik lagi menjadi 117 kejadian pada November, yang baru dihitung sampai 23 November.",
   "Banjir menyumbang 56,9% dari seluruh kejadian hidrometeorologi basah. Provinsi dengan kejadian terbanyak tahun ini adalah Jawa Barat dengan 195 kejadian, Jawa Tengah 193 kejadian, Jawa Timur 152 kejadian, dan Sumatera Utara 108 kejadian.",
   "Untuk semua jenis bencana sepanjang 2026, tercatat 452 orang meninggal dunia, 37 orang hilang, 3.306 orang luka-luka, 6,29 juta jiwa menderita dan mengungsi, 32.893 rumah rusak berat, dan 2.428 sekolah rusak.",
  ]),
  (7, "Kejadian per provinsi dan kelengkapan data", "1.253 dari 2.498 kejadian; 149 kab/kota belum melapor", [
   "Dari 2.498 kejadian bencana tahun 2026, sebanyak 1.253 adalah hidrometeorologi basah, terdiri atas 703 banjir, 410 cuaca ekstrem, 126 tanah longsor, dan 14 gelombang pasang. Untuk semua jenis bencana, Jawa Tengah mencatat kejadian terbanyak, yaitu 414 kejadian, disusul Jawa Timur 301 kejadian dan Jawa Barat 261 kejadian.",
   "Bapak dan Ibu kepala daerah, ada satu hal yang perlu kita perbaiki bersama, yaitu kelengkapan data. Sebanyak 149 dari 514 kabupaten/kota belum tercatat melaporkan satu pun kejadian hidrometeorologi basah ke DIBI tahun ini. Sebanyak 38 di antaranya masing-masing memiliki lebih dari 100 ribu warga di zona banjir, dengan total 9,0 juta jiwa.",
   "Contohnya banjir Kota Palembang pada 26 November, banjir Kota Pontianak pada 16 Juni yang disebut terparah dalam 30 tahun, dan rob Kota Banjarmasin selama tiga pekan. Kejadian itu diberitakan media, tetapi belum tercatat di DIBI. Karena itu, mari kita lengkapi data bersama. Laporkan kejadian ke BNPB paling lambat 3 hari, lalu catat di DIBI.",
  ]),
  (8, "Dampak banjir dan longsor Sumatra 2025", "Korban Sumatra 2025; tiga langkah lebih awal", [
   "Kita juga perlu mengingat pelajaran mahal dari Sumatra. Banjir dan longsor di 3 provinsi Sumatra pada akhir November 2025 menyebabkan 1.202 jiwa meninggal dunia, 140 jiwa hilang, 970.876 jiwa mengungsi, dan 62.956 rumah rusak berat.",
   "Dari kejadian itu ada tiga hal yang perlu dilakukan lebih awal. Pertama, peringatan BMKG segera diikuti penetapan status dan kesiapan evakuasi. Kedua, jalur evakuasi dan tempat pengungsian disiapkan sebelum hujan memuncak. Ketiga, posko beserta logistik dan peralatan siap di daerah rawan sejak awal musim.",
  ]),
  (9, "Kebutuhan pemulihan Sumatra", "Kebutuhan Rp205,26 triliun; rumah yang sudah dibantu", [
   "Pemulihannya pun berat. Rencana Induk Percepatan Rehabilitasi dan Rekonstruksi untuk tiga provinsi membutuhkan Rp205,26 triliun. Aceh membutuhkan Rp153,25 triliun atau 74,7% dari total kebutuhan, Sumatera Utara Rp30,56 triliun atau 14,9%, dan Sumatera Barat Rp21,45 triliun atau 10,4%.",
   "Rumah yang sudah dibantu melalui bantuan stimulan perbaikan dan pembangunan di Aceh, Sumatera Utara, dan Sumatera Barat berjumlah 72.802 unit senilai Rp1,45 triliun, terdiri atas 48.489 unit rusak ringan dan 24.313 unit rusak sedang.",
   "Untuk hunian tetap rusak berat, 31.234 dari 38.472 usulan sudah lolos reviu APIP, dan dari 1.688 unit yang dibangun di tempat atau melalui relokasi mandiri, 856 unit sudah selesai.",
   "Yang perlu dijaga bersama adalah ketersediaan material dan tukang di lapangan, serta kelengkapan laporan pertanggungjawaban daerah agar bantuan tahap berikutnya dapat disalurkan. Beban pemulihan sebesar ini menjadi alasan kesiapsiagaan harus dimulai sekarang.",
  ]),
  (10, "Peringatan dini BMKG", "Hujan lebat di 18 provinsi; puncak musim hujan Desember", [
   "Lalu, apa yang kita hadapi pada Desember ini? BMKG memperingatkan hujan lebat di 18 provinsi pada awal Desember, saat puncak musim hujan tiba. Peringatan Awas berlaku di Lebak dan Sukabumi, dan peringatan Siaga berlaku di 8 provinsi. Siaga hujan lebat BMKG berlaku sampai 3 Desember.",
   "Puncak musim hujan terjadi pada Desember di 36,9% wilayah daratan. Catatan kejadian kita juga menunjukkan 120 kabupaten/kota memiliki pola puncak kejadian pada Desember.",
   "Musim hujan tahun ini datang terlambat di 61,1% wilayah daratan akibat El Nino dan IOD positif. Keterlambatan itu tidak boleh membuat kita lengah, karena Desember tetap menjadi bulan puncaknya.",
  ]),
  (11, "Paparan banjir dan kapasitas daerah", "5 provinsi prioritas; 218 kab/kota kapasitas rendah", [
   "Ancaman itu bertemu dengan kapasitas daerah yang belum merata, diukur dengan Indeks Kapasitas Daerah atau IKD.",
   "Lima provinsi berpaparan banjir tinggi tetapi berkapasitas di bawah rata-rata. Sumatera Utara memiliki 7,0 juta jiwa terpapar dengan IKD 0,37. Sumatera Selatan 4,7 juta jiwa dengan IKD 0,38. Sulawesi Selatan 3,8 juta jiwa dengan IKD 0,39. Riau 3,3 juta jiwa dengan IKD 0,33. Aceh 2,9 juta jiwa dengan IKD 0,37. Kelima provinsi ini menjadi prioritas pendampingan.",
   "Jawa Timur, Jawa Barat, dan Jawa Tengah memiliki penduduk terpapar terbesar, yaitu 17,3 juta, 14,5 juta, dan 14,2 juta jiwa, dengan kapasitas di atas rata-rata. Rata-rata IKD seluruh provinsi adalah 0,43.",
   "IKD dinilai dari 71 indikator dalam 7 komponen, dengan skor 0 sampai 1, dan kapasitas disebut rendah bila skornya di bawah 0,4. Saat ini 218 kabupaten/kota masih berkapasitas rendah.",
  ]),
  (12, "Wilayah berstatus siaga darurat", "Status baru di 5 provinsi dan 21 kab/kota", [
   "Sekarang kita lihat status di daerah. Peringatan Awas dan Siaga BMKG berlaku di 8 provinsi, tetapi baru 5 provinsi dan 21 kabupaten/kota yang berstatus siaga darurat hidrometeorologi basah.",
   "Saya memberikan apresiasi kepada daerah yang telah menetapkan status, antara lain empat kabupaten di Aceh, tiga daerah di Sumatera Barat, dan tiga kabupaten di Kalimantan Timur, sebagaimana tertera pada tabel. Lampung menetapkan status di tingkat provinsi.",
   "Sebaliknya, Banten, Bengkulu, dan Jawa Tengah berperingatan Siaga BMKG tanpa wilayah yang berstatus siaga darurat. Lebak dan Sukabumi berperingatan Awas, tetapi belum menetapkan status. Saya meminta daerah-daerah ini segera menindaklanjutinya.",
  ]),
 ]},
# ---------------------------------------------------------------- 02
{"label": "BAGIAN 02, SLIDE 13 SAMPAI 17", "judul": "Status Siaga Darurat sebagai Jembatan Dukungan Pusat", "pendek": "Status Siaga Darurat", "kunci": "b2",
 "slide": [
  (13, "Pembatas bagian 02", "Peralihan ke bagian kedua", [
   "Bapak dan Ibu sekalian, mengapa penetapan status siaga darurat begitu penting? Hal itu akan saya jelaskan pada bagian kedua.",
  ]),
  (14, "Tahapan status keadaan darurat", "Siaga darurat sebagai status pertama; yang menetapkan", [
   "Status keadaan darurat bencana terdiri atas tiga tahap, yaitu siaga darurat, tanggap darurat, dan transisi darurat ke pemulihan. Sebelumnya ada tahap kesiapsiagaan, dengan fokus rencana kontinjensi, gladi, dan logistik awal.",
   "Siaga darurat adalah status pertama. Status ini berlaku ketika ancaman pasti mengarah pada bencana, tetapi kejadiannya belum terjadi. Pemicunya adalah peringatan dini dan rekomendasi instansi teknis seperti BMKG atau PVMBG, yang dikuatkan dengan rapid assessment. Fokusnya adalah aktivasi komando dan evakuasi warga yang terancam. Inilah jembatan antara kesiapsiagaan dan tanggap darurat, sehingga dukungan pusat dapat masuk sebelum bencana terjadi.",
   "Status ditetapkan oleh Presiden untuk tingkat nasional dengan masa berlaku awal 1 sampai 3 bulan, oleh gubernur untuk tingkat provinsi selama 14 hari sampai 1 bulan, dan oleh bupati atau wali kota untuk tingkat kabupaten/kota selama 7 sampai 14 hari, atas rekomendasi rapat koordinasi BPBD dan instansi teknis berdasarkan rapid assessment.",
   "Perlu saya tegaskan, siaga darurat hanya untuk ancaman yang perkembangannya dapat dipantau sistem peringatan dini dan tidak mendadak.",
  ]),
  (15, "Alur dukungan dan dokumen pokok", "Lima langkah sampai dukungan tiba; 6 dokumen pokok", [
   "Bagaimana dukungan pusat masuk? Ada lima langkah.",
   "Pertama, BPBD melaporkan ancaman atau kejadian ke BNPB, paling lambat 3 hari sejak ancaman.",
   "Kedua, kepala daerah menetapkan status melalui rapid assessment dan rapat koordinasi dengan instansi teknis, paling lambat 24 jam sesudah rekomendasi, bersama keputusan posko. Langkah inilah pintu masuk dukungan pusat.",
   "Ketiga, kepala daerah mengajukan dukungan melalui surat kepada Kepala BNPB.",
   "Keempat, tim BNPB memverifikasi kebutuhan dan dokumen, lalu Kepala BNPB memberikan persetujuan.",
   "Kelima, dana, barang, atau jasa disalurkan melalui perjanjian kerja sama dengan BPBD.",
   "Surat bupati atau wali kota dilampiri enam dokumen pokok, yaitu keputusan status, keputusan posko, rencana operasi, rincian kebutuhan, kajian kebutuhan dari instansi teknis, dan laporan ancaman atau kejadian. Dengan dokumen itu, Dana Siap Pakai dapat dimohonkan sejak status ditetapkan.",
  ]),
  (16, "Bentuk dukungan saat siaga dan tanggap darurat", "Siaga mencegah korban; tanggap menyelamatkan", [
   "Dukungan pusat saat siaga darurat bertujuan mencegah korban sebelum bencana terjadi, sedangkan saat tanggap darurat bertujuan menyelamatkan warga dan memenuhi kebutuhan dasar.",
   "Saat siaga darurat, BNPB mendampingi posko dan penyusunan rencana operasi, melaksanakan Operasi Modifikasi Cuaca bersama BMKG, BRIN, dan TNI AU di wilayah rawan, menempatkan logistik dan peralatan di dekat wilayah rawan, dan mendukung evakuasi dini warga di zona bahaya. Dana Siap Pakai dapat dimohonkan atas dasar status siaga darurat.",
   "Saat tanggap darurat, pos pendamping nasional membantu komando kepala daerah, pangan, air bersih, tenda, dan hunian sementara disalurkan, serta pencarian dan evakuasi dilakukan bersama Basarnas serta TNI dan Polri.",
   "Selama status keadaan darurat berlaku, BNPB dan BPBD juga memperoleh kemudahan akses, sehingga pengerahan sumber daya dan pengadaan barang dapat dipercepat.",
  ]),
  (17, "Dukungan sampai pemulihan", "Alur hibah RR; nilai bantuan rumah; agar dana tidak tertahan", [
   "Dukungan pusat berlanjut sampai pemulihan. Dari siaga darurat sampai transisi ke pemulihan, dukungan diberikan melalui Dana Siap Pakai, lalu pada rehabilitasi dan rekonstruksi melalui hibah dan sumber lain.",
   "Alur pengusulan hibah terdiri atas tujuh langkah, dimulai dari kajian kebutuhan melalui Jitupasna, lalu praverifikasi, e-Proposal, e-Konsultasi, penetapan hibah, penyusunan RKA bersama BNPB paling lambat 10 hari, sampai penyaluran yang dicatat dalam APBD. Bantuan stimulan perbaikan rumah bernilai Rp70 juta per unit untuk rusak berat, Rp30 juta untuk rusak sedang, dan Rp15 juta untuk rusak ringan.",
   "Agar dana tidak tertahan, ada tiga syarat. Pertama, data penerima dengan NIK dan KK yang cocok dikumpulkan sejak tanggap darurat. Kedua, laporan pertanggungjawaban tiap tahap diselesaikan sebelum tahap berikutnya diajukan. Ketiga, kajian kelayakan lahan tersedia untuk usulan relokasi. Data penerima yang rapi sejak tanggap darurat mempercepat cairnya bantuan rumah.",
  ]),
 ]},
# ---------------------------------------------------------------- 03
{"label": "BAGIAN 03, SLIDE 18 SAMPAI 27", "judul": "Kesiapan dan Upaya BNPB", "kunci": "b3",
 "slide": [
  (18, "Pembatas bagian 03", "Peralihan ke bagian ketiga", [
   "Bapak dan Ibu sekalian, berikutnya saya sampaikan kesiapan dan upaya yang telah dilakukan BNPB.",
  ]),
  (19, "Sirene dan penguatan kesiapsiagaan", "99 sirene di 47 kab/kota; SOP aksi dini", [
   "Sirene peringatan dini telah terpasang di 47 kabupaten/kota. Jumlahnya 99 sirene, terdiri atas 37 sirene milik BNPB dan 62 sirene program IDRIP, hasil kerja sama Indonesia dengan Bank Dunia. Dari 99 sirene itu, 25 dipasang untuk banjir, sedangkan sisanya untuk tsunami, longsor, dan gunung api.",
   "Rencana kontinjensi telah disusun di 7 kabupaten/kota, desa tangguh bencana dibina di 10 desa/kelurahan di Karangasem, Bali, dan 58 unit layanan disabilitas terbentuk di BPBD.",
   "BNPB juga memperkuat SOP peringatan ke aksi dini banjir bersama Kementerian PU dan BMKG. Ketiga lembaga menyusun ambang bersama agar peringatan banjir langsung diikuti tindakan.",
  ]),
  (20, "Sistem komando dan apel kesiapsiagaan", "Lima langkah komando; empat aspek apel", [
   "Apel kesiapsiagaan dan penguatan sistem komando memastikan peringatan dini langsung menjadi penugasan di lapangan. Alurnya terdiri atas lima langkah.",
   "Deteksi dini dari BMKG dan Pusdalops membuat ancaman dikenali. Analisis data oleh Pusdalops menentukan wilayah prioritas. Aktivasi komando oleh kepala daerah membuat posko aktif. Mobilisasi TRC, tim SAR, dan logistik oleh BNPB dan BPBD memastikan sumber daya tiba. Respons oleh semua unsur di lapangan memastikan warga selamat.",
   "Dalam apel kesiapsiagaan, ada empat aspek yang diperiksa, yaitu personel, sarana dan peralatan, logistik darurat, serta peringatan dini berupa sirene, jalur evakuasi, dan titik kumpul.",
  ]),
  (21, "Operasi Modifikasi Cuaca di Aceh", "Kejadian turun dari 55 menjadi 27; rencana tindak lanjut", [
   "Operasi Modifikasi Cuaca juga menunjukkan hasil. Di Aceh, kejadian bencana turun dari 55 sebelum operasi menjadi 27 selama operasi, atau turun 50,91%. Operasi ini menjalankan 23 sorti penerbangan semai awan dengan 20,4 ton bahan semai berupa garam dan kapur tohor, dan rata-rata hujan harian turun 26,97%. Operasi dilaksanakan BNPB bersama BMKG, BRIN, dan TNI AU.",
   "Untuk tindak lanjutnya, operasi di Aceh diusulkan diperpanjang sampai awal Desember. Di Sumatera Utara, dukungan darurat banjir dan longsor diprioritaskan untuk Tapanuli. Di Sumatera Barat, direncanakan tambahan satu pesawat CASA TNI AU.",
  ]),
  (22, "Logistik dan peralatan pengadaan 2026", "Ke BPBD di 504 kab/kota, 10 sampai 16 Desember", [
   "Logistik pengadaan 2026 dikirim ke BPBD di 504 kabupaten/kota untuk memperkuat penanganan awal pada puncak musim hujan. Pengiriman dilakukan ke 7 regional dengan jadwal 10 sampai 16 Desember.",
   "Peralatan yang disiapkan meliputi 56 unit mobil rescue, 105 unit truk tangki air, 75 unit perahu beserta mesin, 360 set tenda pengungsi, 500 set tenda keluarga, dan 40 unit mobil dapur umum. Logistik yang disiapkan meliputi 55.000 paket makanan siap saji, 65.000 paket selimut, 65.000 lembar matras, dan 45.000 lembar terpal. Sebagian barang itu menjadi stok penyangga di gudang BNPB.",
  ]),
  (23, "Stok penyangga BNPB", "Gudang Jatiasih dan UPT Sumatera Barat siap dikirim", [
   "Stok penyangga itu tersimpan di Gudang BNPB Jatiasih, Bekasi, dan Gudang UPT BNPB Sumatera Barat. Stok ini siap dikirim bila daerah membutuhkan tambahan logistik dan peralatan.",
   "Di Jatiasih tersedia antara lain 53.100 lembar matras, 34.620 lembar selimut, 30.913 lembar terpal, 22.500 paket makanan siap saji, dan 18 unit mobil rescue. Di UPT Sumatera Barat, sebagai penyangga wilayah Sumatra, tersedia antara lain 315 set tenda keluarga, 24 unit perahu dengan 16 mesin, dan 39 unit pompa air.",
   "Stok ini dikirim atas permintaan daerah dan melengkapi bantuan yang dikirim ke BPBD pada 10 sampai 16 Desember 2026.",
  ]),
  (24, "Penerima logistik per provinsi, wilayah barat", "Wilayah barat tuntas pertengahan Desember", [
   "Setiap BPBD provinsi dan kabupaten/kota menerima logistik dan peralatan. Tabel ini memuat rincian per provinsi untuk wilayah barat. Pengiriman ke Bali, Nusa Tenggara Barat, dan Nusa Tenggara Timur dijadwalkan 14 Desember, ke provinsi di Sumatra 15 Desember, dan ke provinsi di Jawa 16 Desember. Dengan demikian, pengiriman ke wilayah barat tuntas pada pertengahan Desember.",
   "Jumlah per kabupaten/kota mengikuti kelas Indeks Risiko Bencana Indonesia. DKI Jakarta hanya menerima di tingkat provinsi karena kota administrasi belum memiliki BPBD.",
  ]),
  (25, "Penerima logistik per provinsi, wilayah timur", "Wilayah timur dikirim lebih awal; total 38 provinsi", [
   "Pengiriman ke Kalimantan, Sulawesi, Maluku, dan Papua dimulai lebih awal karena jarak tempuhnya lebih jauh. Papua dijadwalkan 10 Desember, Maluku 11 Desember, Sulawesi 12 Desember, dan Kalimantan 13 Desember.",
   "Secara keseluruhan, bantuan ini menjangkau 38 BPBD provinsi dan 504 BPBD kabupaten/kota, antara lain 54.840 lembar selimut, 50.600 paket makanan siap saji, 100 unit truk tangki air, dan 73 unit perahu dan mesin.",
  ]),
  (26, "Hibah rehabilitasi dan rekonstruksi 2026", "Rp564,57 miliar, 36 pemda; tenggat 7 Desember", [
   "Untuk pemulihan, hibah rehabilitasi dan rekonstruksi 2026 sebesar Rp564,57 miliar diberikan kepada 36 pemerintah daerah provinsi, kabupaten, dan kota. Penerimanya 16 daerah di Sulawesi, 5 daerah di Sumatra, 5 daerah di Nusa Tenggara, 5 daerah di Maluku dan Papua, 4 daerah di Jawa, dan 1 daerah di Kalimantan.",
   "Ada tiga tenggat yang harus dipenuhi daerah. Tahap pertama, segera menyusun RKA bersama BNPB paling lambat 10 hari sejak SPPH terbit. Tahap kedua, menyampaikan permintaan penyaluran dana hibah ke BNPB dengan batas akhir 7 Desember 2026. Tahap ketiga, mengalokasikan dana dalam APBD 2026 dan 2027.",
   "Selain itu, usulan Kota Dumai, Kabupaten Landak, Kota Sungai Penuh, Kabupaten Sarolangun, dan Kabupaten Kebumen masih dalam proses e-Proposal, dan praverifikasi kelima daerah itu segera ditugaskan.",
  ]),
  (27, "Peran kementerian, lembaga, TNI, Polri, dan pemda", "Pembagian peran penanganan", [
   "Penanganan bencana hidrometeorologi basah menuntut peran yang jelas dari setiap pihak.",
   "Kemenko PMK mengoordinasikan kebijakan lintas sektor. Kemendagri membina pemerintah daerah dan belanja tidak terduga. Kementerian PU menangani sungai, tanggul, pompa, dan alat berat. Kemensos menyediakan logistik dan dapur umum, dan Kemenkes memberikan layanan kesehatan. BNPB memegang komando darurat dan Dana Siap Pakai, BMKG memberikan peringatan dini cuaca, dan Basarnas melaksanakan pencarian dan pertolongan. TNI mendukung personel, helikopter, dan jembatan darurat, sedangkan Polri mengamankan lokasi dan jalur evakuasi.",
   "Di daerah, gubernur, bupati, dan wali kota menetapkan status dan memimpin komando darurat. BPBD menjalankan Pusdalops dan posko siaga sepanjang hari. Camat dan kepala desa menyiapkan relawan desa, jalur evakuasi, dan titik pengungsian.",
  ]),
 ]},
# ---------------------------------------------------------------- 04
{"label": "BAGIAN 04, SLIDE 28 DAN 29", "judul": "Arahan kepada Kepala Daerah", "kunci": "b4",
 "slide": [
  (28, "Pembatas bagian 04", "Peralihan ke arahan", [
   "Bapak dan Ibu kepala daerah, sampailah saya pada bagian keempat, yaitu arahan kepada kepala daerah.",
  ]),
  (29, "Delapan arahan", "Delapan langkah sebelum puncak musim hujan", [
   "Ada delapan arahan kepada gubernur dan bupati/wali kota untuk bertindak sebelum puncak musim hujan.",
   "Pertama, tetapkan status siaga darurat. Gubernur dan bupati/wali kota menetapkan status atas dasar rapid assessment dan rekomendasi instansi teknis seperti BMKG atau PVMBG, paling lambat 24 jam sesudah rapat koordinasi. Lebak dan Sukabumi kini berperingatan Awas.",
   "Kedua, aktifkan posko dan Pusdalops. Bentuk pos komando dengan keputusan kepala daerah, dan pastikan Pusdalops BPBD berjaga sepanjang hari selama status berlaku.",
   "Ketiga, siapkan evakuasi dini. BPBD bersama camat dan kepala desa menetapkan jalur evakuasi dan tempat pengungsian di desa rawan, dengan prioritas warga bantaran sungai.",
   "Keempat, siapkan belanja tidak terduga. Sekretaris daerah menganggarkan belanja tidak terduga dan logistik awal, dengan pembinaan Kemendagri. Penetapan status menjadi dasar penggunaannya, agar penanganan berjalan sebelum bantuan pusat tiba.",
   "Kelima, mutakhirkan data kebencanaan. Laporkan kejadian dan dampak ke BNPB paling lambat 3 hari, lalu catat di DIBI. Data menjadi dasar keputusan dukungan pusat. Laporan yang lengkap juga menjadi dasar strategi kesiapsiagaan dan tanggap darurat, termasuk data stok peralatan BPBD.",
   "Keenam, ajukan dukungan pusat. Kirim surat kepala daerah kepada Kepala BNPB dengan 6 dokumen pokok, agar Dana Siap Pakai dan logistik segera disalurkan.",
   "Ketujuh, perkuat kapasitas daerah. Sebanyak 218 kabupaten/kota berkapasitas rendah agar menuntaskan rencana kontinjensi banjir dan longsor serta gladinya, dengan pendampingan BNPB.",
   "Kedelapan, tuntaskan administrasi pemulihan. Selesaikan laporan pertanggungjawaban tahap I, cocokkan NIK dan KK penerima, dan sampaikan permintaan penyaluran hibah rehabilitasi dan rekonstruksi paling lambat 7 Desember 2026.",
   "Bila status belum ditetapkan, Dana Siap Pakai juga dapat diberikan melalui penetapan Status Keadaan Tertentu oleh Kepala BNPB, sesuai Peraturan BNPB Nomor 4 Tahun 2020, Pasal 7.",
  ]),
 ]},
# ---------------------------------------------------------------- penekanan dan penutup
{"label": "PENEKANAN DAN PENUTUP, SLIDE 30 DAN 31", "judul": "Penekanan dan Penutup", "kunci": "b5",
 "slide": [
  (30, "Penekanan", "Pelajaran Sumatra; kesiapsiagaan yang optimal", [
   "Bapak dan Ibu sekalian, sebelum menutup, izinkan saya menyampaikan satu penekanan. Pelajaran dari Sumatra pada akhir 2025 memberi kita tiga catatan.",
   "Pertama, rapat serupa sudah digelar, termasuk di Aceh satu bulan sebelum bencana.",
   "Kedua, tidak ada daerah yang menetapkan status siaga darurat.",
   "Ketiga, saat bencana terjadi, semua terdadak dan tidak siap.",
   "((Jeda sejenak.))",
   "Karena itu, rapat ini harus ditindaklanjuti. Tidak ada tanggap darurat yang efektif tanpa kesiapsiagaan yang optimal.",
   "Para kepala daerah, saya mohon tindak lanjuti rapat ini. Tetapkan status siaga darurat begitu ada peringatan dini dan rekomendasi instansi teknis.",
  ]),
  (31, "Penutup", "Terima kasih dan salam", [
   "Demikian paparan yang dapat saya sampaikan. BNPB siap mendampingi setiap daerah, dan Pusdalops BNPB dapat dihubungi melalui call center 117.",
   "Mari kita pilin kekuatan pusat dan daerah menjadi satu tali yang kuat, agar kita siap sebelum puncak musim hujan tiba.",
   "Atas perhatian Bapak dan Ibu sekalian, saya ucapkan terima kasih.",
   "Wassalamu'alaikum warahmatullahi wabarakatuh, salam sejahtera bagi kita semua, shalom, om swastiastu, namo buddhaya, salam kebajikan.",
  ]),
 ]},
]


# ---------------------------------------------------------------- hitung durasi
def kata(baris):
    return sum(len(re.findall(r"[A-Za-z0-9][\w'\-.,%/]*", RE_POT.sub("", t))) for t in baris)


def durasi(baris, pendek=False):
    m = kata(baris) / KATA_MENIT
    if m < 1: return "< 1 menit" if pendek else "kurang dari 1 menit"
    return f"± {round(m)} menit" if pendek else f"sekitar {round(m)} menit"


def total_menit():
    return sum(kata(s[3]) for b in BAGIAN for s in b["slide"]) / KATA_MENIT


# ---------------------------------------------------------------- tata letak (tiru AMMDM)
def sampul(N):
    s = N.d.sections[0]
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin, s.bottom_margin = Cm(2.0), Cm(1.5)
    t = N.d.add_table(rows=1, cols=3); tbl_borders(t, sisi=()); margin_sel(t, atas=0, kiri=0)
    c0, c1, c2 = t.rows[0].cells
    for c in (c0, c1, c2):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
    c0.paragraphs[0].add_run().add_picture(BD.LOGO_BNPB, height=Cm(2.2))
    c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    tcb = OxmlElement("w:tcBorders"); e = OxmlElement("w:left")
    for k, v in (("w:val", "single"), ("w:sz", "8"), ("w:color", GARIS)): e.set(qn(k), v)
    tcb.append(e); c1._element.get_or_add_tcPr().append(tcb)
    huruf(c1.paragraphs[0].add_run(" "), 30)
    c2.paragraphs[0].add_run().add_picture(BD.LOGO_KRIS, width=Cm(4.6))
    tetap(t, [2.2, 0.9, 5.2]); t.alignment = WD_TABLE_ALIGNMENT.LEFT
    N.p("RAPAT KOORDINASI ANTISIPASI BENCANA HIDROMETEOROLOGI BASAH", size=9.5, sebelum=120, sesudah=6, bold=True, color=ORANYE)
    N.p("Naskah Paparan Kepala BNPB", size=28, sesudah=10, spasi=1.05, bold=True, color=NAVY)
    N.p("Arahan dan Langkah Kesiapsiagaan Menghadapi Puncak Musim Hujan 2026/2027, disampaikan dalam Rapat Koordinasi "
        "bersama Menteri Dalam Negeri, para gubernur, dan bupati/wali kota", size=11.5, sesudah=14, color=TEKS2)
    q = N.p(sesudah=14); p_border(q, "bottom", GARIS, 8, 1)
    N.p("Disampaikan oleh", size=9.5, sesudah=2, color=TEKS2)
    N.p("Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)", size=12, sesudah=0, bold=True, color=NAVY)
    N.p("Kepala Badan Nasional Penanggulangan Bencana", size=10.5, sesudah=16, color=TEKS2)
    t = N.d.add_table(rows=1, cols=1); tbl_borders(t, sisi=()); margin_sel(t, atas=90, kiri=200)
    c = t.cell(0, 0); shade(c._element.get_or_add_tcPr(), NAVY)
    tcb = OxmlElement("w:tcBorders"); e = OxmlElement("w:left")
    for k, v in (("w:val", "single"), ("w:sz", "36"), ("w:color", ORANYE)): e.set(qn(k), v)
    tcb.append(e); c._element.get_or_add_tcPr().append(tcb)
    par = c.paragraphs[0]; par.paragraph_format.space_after = Pt(0)
    huruf(par.add_run("Jakarta, 30 November 2026"), 10.5, True, color="FFFFFF")
    tetap(t, [6.0]); t.alignment = WD_TABLE_ALIGNMENT.LEFT
    ind = OxmlElement("w:tblInd"); ind.set(qn("w:w"), "200"); ind.set(qn("w:type"), "dxa"); t._element.tblPr.append(ind)
    q = N.p(sebelum=150, sesudah=0, size=8)
    huruf(q.add_run(f"Naskah mengikuti urutan {JUMLAH_SLIDE} slide paparan, sekitar {round(total_menit())} menit bicara. "
                    "Teks dalam kurung siku miring adalah petunjuk dan tidak dibacakan; teks tebal adalah penekanan."), 8, color=TEKS3)
    q.add_run().add_break()
    huruf(q.add_run("© 2026 Badan Nasional Penanggulangan Bencana"), 8, color=BIRU)
    sec = N.d.add_section(WD_SECTION.NEW_PAGE); N.atur_isi(sec)


def judul_slide(no, judul):
    return f"Slide {no}  {judul}"


def daftar_isi(N, hal):
    N.p("Daftar Isi", size=20, sesudah=12, bold=True, color=NAVY)
    ent = [("alur", "Alur Paparan", 1)]
    for b in BAGIAN:
        ent.append((b["kunci"], b["judul"], 1))
        ent += [(f"s{s[0]}", judul_slide(s[0], s[1]), 2) for s in b["slide"]]
    for ke, teks, tg in ent:
        par = N.p(sesudah=3 if tg == 1 else 1, sebelum=7 if tg == 1 else 0, spasi=1.05)
        f = par.paragraph_format; f.tab_stops.add_tab_stop(Cm(LEBAR), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        if tg == 2: f.left_indent = Cm(0.8)
        kw = dict(size=10.5 if tg == 1 else 9, bold=tg == 1, color=NAVY if tg == 1 else TEKS2)
        tautan(par, teks, ke, **kw)
        tautan(par, "\t", ke, size=kw["size"], bold=False, color=TEKS3)
        tautan(par, str(hal.get(ke, "")), ke, size=kw["size"], bold=tg == 1, color=ORANYE)


def alur(N, hal):
    N.h1("ALUR", "Alur Paparan", "alur")
    N.p(f"Urutan bicara mengikuti {JUMLAH_SLIDE} slide deck final. Durasi dihitung dari jumlah kata pada tempo "
        f"{KATA_MENIT} kata per menit; total sekitar {round(total_menit())} menit. Kolom Hal. menunjuk halaman naskahnya.",
        size=9.5, sesudah=10, color=TEKS3)
    baris = []
    for b in BAGIAN:
        for j, s in enumerate(b["slide"]):
            baris.append(((b.get("pendek", b["judul"]),) if j == 0 else ("",), str(s[0]), s[2], durasi(s[3], True), str(hal.get(f"s{s[0]}", ""))))
    N.tabel(("Bagian", "Slide", "Pokok yang disampaikan", "Durasi", "Hal."), baris, (3.2, 1.2, 9.4, 1.9, 1.0),
            tengah=(1, 3, 4), gabung=(0,), size=8.5)


def bagian(N, b):
    N.h1(b["label"], b["judul"], b["kunci"])
    for k, (no, judul, pokok, teks) in enumerate(b["slide"]):
        N.h2(judul_slide(no, judul), f"s{no}", baru=False)
        N.p(f"Slide {no} dari {JUMLAH_SLIDE}, {durasi(teks)}", size=9.5, sesudah=8, lanjut=True, color=TEKS3)
        N.badan(teks, "id")
        if k < len(b["slide"]) - 1:
            N.p(sesudah=4, size=6)


def lengkap(hal):
    N = Naskah(JUDUL_DOK)
    sampul(N)
    daftar_isi(N, hal)
    alur(N, hal)
    for b in BAGIAN: bagian(N, b)
    return N


def ke_pdf(docx, keluar):
    tmp = Path(tempfile.mkdtemp())
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///" + str(tmp / "lo").replace("\\", "/"), "--headless",
                    "--convert-to", "pdf", "--outdir", str(keluar), str(docx)], check=True, capture_output=True, timeout=300)
    shutil.rmtree(tmp, ignore_errors=True)
    return keluar / (docx.stem + ".pdf")


def halaman(docx):
    import pymupdf
    tmp = Path(tempfile.mkdtemp())
    pdf = pymupdf.open(ke_pdf(docx, tmp))
    teks = [re.sub(r"\s+", " ", pg.get_text()) for pg in pdf]
    cari = [("alur", "ALUR Alur Paparan Urutan bicara")]
    for b in BAGIAN:
        cari.append((b["kunci"], f"{b['label']} {b['judul']}"))
        cari += [(f"s{s[0]}", " ".join(judul_slide(s[0], s[1]).split()) + f" Slide {s[0]} dari") for s in b["slide"]]
    hal, mulai = {}, 2
    for ke, s in cari:
        for i in range(mulai, len(teks)):
            if s in teks[i]: hal[ke] = i; mulai = i; break
    n = len(pdf); pdf.close(); shutil.rmtree(tmp, ignore_errors=True)
    return hal, n


if __name__ == "__main__":
    KELUAR.mkdir(parents=True, exist_ok=True)
    jalur = KELUAR / f"{NAMA}.docx"
    lengkap({}).simpan(jalur)
    hal, _ = halaman(jalur)
    perlu = 1 + len(BAGIAN) + sum(len(b["slide"]) for b in BAGIAN)
    assert len(hal) == perlu, (perlu, sorted(hal))
    assert sorted(s[0] for b in BAGIAN for s in b["slide"]) == list(range(1, JUMLAH_SLIDE + 1))
    lengkap(hal).simpan(jalur)
    pdf = ke_pdf(jalur, KELUAR)
    import pymupdf
    n = len(pymupdf.open(pdf))
    print(jalur); print(pdf, f"({n} halaman, sekitar {round(total_menit())} menit, {sum(kata(s[3]) for b in BAGIAN for s in b['slide'])} kata)")
