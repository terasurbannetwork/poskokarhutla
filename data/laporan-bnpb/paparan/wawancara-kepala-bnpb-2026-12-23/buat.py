"""Bahan jawaban Kepala BNPB untuk 11 pertanyaan wawancara, 23 Desember 2026 (Word)."""
import importlib.util
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt

SINI = Path(__file__).resolve().parent
KELUAR = SINI / 'Revisi 5' / 'Jawaban Wawancara Kepala BNPB 231226.docx'
_s = importlib.util.spec_from_file_location('ringkas', SINI.parent / 'kabinetalks-bnpb-bmkg-2026-12-21/buat_jawaban_ringkas.py')
R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
T, para, huruf, C = R.T, R.para, R.huruf, R.C

# (judul, pertanyaan, [(jawaban, sumber)], bagian tanpa sumber). Tiap butir WAJIB bersumber.
SOAL = [
 ('Konsolidasi 100 hari dan kepercayaan publik',
  'Setelah operasi senyap KPK, seberapa dalam konsolidasi 100 hari mampu memulihkan kepercayaan publik terhadap pengelolaan anggaran bencana?',
  [('"BNPB menegaskan bahwa penanganan bencana dan pelayanan kepada masyarakat terdampak harus tetap berjalan."', 'ucapan Kepala BNPB, siaran pers BNPB, 30 Oktober 2026'),
   ('Konsolidasi 100 hari memuat tiga agenda: Bersih, Siaga, dan Terhubung. Agenda Bersih mengevaluasi tata kelola pengadaan dan penggunaan anggaran, serta memeriksa pertanggungjawaban. Inspektorat Utama memperkuat pengawasan internal.', 'siaran pers BNPB, 30 Oktober 2026'),
   ('Dana Siap Pakai bencana alam tersalur Rp5,34 triliun dari pagu Rp8,74 triliun per 30 November.', 'paparan Raker Komisi VIII DPR, 3 Desember 2026, slide 10')],
  'seberapa dalam kepercayaan publik bisa pulih dalam 100 hari.'),
 ('Indikator agenda bersih dan dasbor transparansi',
  'Apa indikator konkret keberhasilan agenda bersih, dan akankah dasbor transparansi anggaran darurat bisa diakses publik secara real-time?',
  [('Kegiatan senilai Rp1,53 triliun sudah berjalan tetapi belum selesai surat pertanggungjawabannya per 30 November.', 'paparan Raker Komisi VIII DPR, 3 Desember 2026, slide 10'),
   ('Tindak lanjut hasil pengawasan internal mencapai 46 persen pada 2025. Targetnya 70 persen pada 2029.', 'laporan kinerja BNPB 2025 dan Renstra BNPB 2025-2029, lewat kajian internal'),
   ('Agenda Terhubung memuat dasbor transparansi untuk masyarakat.', 'siaran pers BNPB, 30 Oktober 2026')],
  'indikator resmi agenda Bersih, tanggal peluncuran dasbor, dan apakah datanya real-time.'),
 ('Status bencana nasional dan petugas gugur di Bromo',
  'Ketika enam petugas meninggal di Bromo, apakah definisi kecepatan masih bisa diterima publik, atau status nasional justru dibutuhkan untuk mobilisasi yang lebih besar?',
  [('"Kami akan melihat secara mendalam mengapa hal ini bisa terjadi." Hasil evaluasi menjadi landasan untuk memperkuat prosedur operasional.', 'ucapan Kepala BNPB, Liputan6, Oktober 2026'),
   ('BNPB mengeluarkan enam imbauan keselamatan bagi relawan karhutla.', 'rekap kegiatan BNPB, merujuk Katadata, 23 Oktober 2026'),
   ('Tentang status nasional: "Ada indikator yang harus dipenuhi, mulai dari luas wilayah terdampak, jumlah korban", dan seterusnya.', 'ucapan Kepala BNPB, Liputan6, Oktober 2026'),
   ('"Apa pun statusnya, penanganan di lapangan terus kami optimalkan secara maksimal."', 'ucapan Kepala BNPB, Liputan6, Oktober 2026')],
  'hasil evaluasi Bromo. Laporan harian BNPB mencatat 5 meninggal, sedangkan berita menyebut 6.'),
 ('Karhutla Kalimantan Selatan',
  'OMC dan operasi iceberg baru disiapkan sekarang. Apakah ini bukan indikasi bahwa respons pemerintah terlambat?',
  [('OMC di Kalimantan Selatan berjalan 10 sorti pada 15-21 Juli, 31 sorti pada 5 September-14 Oktober, dan 84 sorti pada 15-31 Oktober.', 'rekap OMC BNPB, 1 November 2026'),
   ('"Teknologi iceberg diarahkan untuk membantu membuka kondisi atmosfer yang tertutup asap." Setelah itu, OMC memakai garam.', 'ucapan Kepala BNPB, Antara, 19 Oktober 2026')],
  'tanggapan langsung atas penilaian bahwa pemerintah terlambat.'),
 ('Tawaran bantuan asing',
  'Mengapa BNPB belum menjelaskan bentuk bantuan dan negara yang terlibat? Apakah ada pertimbangan politik atau kedaulatan?',
  [('Australia menawarkan empat aset udara dan tenaga ahli.', 'bahan pertemuan BNPB-Australia, 26 Oktober 2026'),
   ('Malaysia menawarkan satu pesawat amfibi, satu helikopter, dan 44 personel. Kementerian Luar Negeri memfasilitasi pembahasan kesesuaiannya.', 'bahan pertemuan BNPB-Malaysia, 27 Oktober 2026'),
   ('Komando dan kendali tetap di otoritas Indonesia.', 'kedua bahan pertemuan')],
  'alasan BNPB belum menjelaskannya ke publik, hasil pertemuan, dan keputusan akhirnya. Minta izin Kementerian Luar Negeri sebelum menyebut negara.'),
 ('Komunikasi risiko',
  'Bagaimana pengalaman sebagai Kapuspen TNI digunakan untuk memperbaiki komunikasi risiko BNPB yang dikritik lambat dan birokratis?',
  [('Saat BMKG mengeluarkan peringatan hujan lebat, Pusdalops BNPB meneruskannya ke Posko Operasi Lilin. Petugas Polri lalu bersiaga di ruas rawan dan mengingatkan pengguna jalan.', 'naskah Rakor Operasi Lilin, 14 Desember 2026'),
   ('Pusdalops BNPB dapat dihubungi lewat Call Center 117.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')],
  'pengalaman sebagai Kapuspen TNI dan penerapannya di BNPB.'),
 ('Memotong birokrasi pusat dan daerah',
  'Apa langkah tegas Bapak untuk memotong birokrasi yang menghambat respons cepat di lapangan?',
  [('"Satu untai mudah putus, tetapi empat untai yang dipilin menjadi satu jauh lebih kuat. Begitu pula kekuatan penanggulangan bencana terletak pada pilinan pusat dan daerah."', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'),
   ('Kepala daerah menetapkan status paling lambat 24 jam sesudah rekomendasi. BPBD melapor paling lambat 3 hari. Permohonan dukungan dilampiri enam dokumen pokok.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'),
   ('Bila status belum ditetapkan, Dana Siap Pakai dapat diberikan lewat Status Keadaan Tertentu.', 'Peraturan BNPB Nomor 4 Tahun 2020 Pasal 7, dikutip di naskah yang sama'),
   ('Revisi Undang-Undang Nomor 24 Tahun 2007 termasuk isu aktual yang dipaparkan ke DPR.', 'paparan Raker Komisi VIII DPR, 3 Desember 2026, slide 5 dan 18')],
  ''),
 ('Dasbor terpusat dan pelaporan BPBD',
  'Apakah dasbor akan menggantikan pelaporan manual BPBD, dan bagaimana memastikan datanya akurat saat bencana terjadi?',
  [('Aplikasi Respon Bencana masih diuji coba. BPBD dan BNPB menerima laporan warga pada saat dikirim, tanpa menunggu pelaporan berjenjang.', 'paparan Respon Bencana, 15 Desember 2026, slide 5 dan 11'),
   ('Setiap laporan melewati enam status yang tercatat waktunya.', 'paparan yang sama, slide 11'),
   ('Sebanyak 149 dari 514 kabupaten/kota belum tercatat melaporkan satu pun kejadian hidrometeorologi basah ke DIBI tahun ini.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')],
  'apakah dasbor akan menggantikan pelaporan manual BPBD.'),
 ('Prioritas bencana hidrometeorologi',
  'Sebanyak 99 persen bencana 2026 adalah hidrometeorologi, tetapi perhatian dan anggaran sering lebih besar untuk karhutla atau gempa. Bagaimana membalikkan prioritas ini?',
  [('Bencana hidrometeorologi mencapai 2.526 dari 2.544 kejadian. Karhutla termasuk di dalamnya dengan 1.107 kejadian, disusul banjir dengan 724 kejadian.', 'paparan Raker Komisi VIII DPR, 3 Desember 2026, slide 7'),
   ('Gempa tercatat 14 kejadian.', 'paparan Raker Komisi VIII DPR, 3 Desember 2026, slide 7'),
   ('Gempa menewaskan 160 orang.', 'DIBI BNPB sampai 19 November 2026')],
  'arah prioritas anggaran.'),
 ('Bila daerah tidak mampu',
  'Apakah BNPB akan turun tangan langsung jika pemerintah daerah gagal melaksanakan delapan langkah kesiapsiagaan?',
  [('"BNPB siap mendampingi setiap daerah."', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'),
   ('Saat siaga darurat, BNPB mendampingi posko dan penyusunan rencana operasi, melaksanakan OMC, menempatkan logistik dan peralatan, serta mendukung evakuasi dini.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'),
   ('Sebanyak 218 kabupaten/kota berkapasitas rendah, dan 10 kabupaten/kota belum memiliki BPBD.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')],
  'tindakan BNPB bila daerah gagal menjalankan delapan langkah itu.'),
 ('Distribusi peralatan tepat sasaran',
  'Bagaimana memastikan pergeseran peralatan ke kabupaten rawan tepat sasaran dan tidak hanya menjadi formalitas administratif?',
  [('Pompa, perahu, dan genset dikeluarkan dari gudang BNPB dan BPBD untuk diuji dan dicatat kondisinya, lalu digeser ke kabupaten rawan sebelum puncak musim hujan.', 'siaran pers BNPB, 30 Oktober 2026'),
   ('Jumlah bantuan per kabupaten/kota mengikuti kelas Indeks Risiko Bencana Indonesia. Bantuan itu dijadwalkan untuk 38 provinsi dan 504 kabupaten/kota pada 10-16 Desember.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'),
   ('Isinya antara lain 100 truk tangki air, 73 perahu dan mesin, serta 50.600 paket makanan. Stok penyangga di Jatiasih dan Sumatera Barat dikirim atas permintaan daerah.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')],
  'bukti barang sudah diterima dan dipakai. Per 22 Desember, laporan harian mencatat Rokan Hilir masih membutuhkan perahu karet.'),
]

# ANALISIS tim per nomor: (kesimpulan, dasar). BELUM_ADA: data yang tidak ditemukan.
ANALISIS = [
 ('Kepercayaan publik belum bisa dinyatakan pulih dalam 100 hari. Yang bisa ditunjukkan adalah kemajuan pertanggungjawaban dana.', 'OTT KPK pada 13 Oktober menyangkut paket Dana Siap Pakai (Liputan6, 31 Oktober 2026), sedangkan Rp1,53 triliun masih belum selesai surat pertanggungjawabannya per 30 November (paparan Raker, slide 10).'),
 ('Dua angka di atas layak menjadi indikator agenda Bersih karena keduanya sudah tercatat dan bisa dibandingkan dari waktu ke waktu. Akses real-time belum bisa dijanjikan.', 'agenda Bersih mencakup pertanggungjawaban, dan siaran pers 30 Oktober tidak menyebut real-time maupun tanggal peluncuran.'),
 ('Bantuan pusat tidak harus menunggu status nasional.', 'Dana Siap Pakai dapat dimohonkan sejak daerah menetapkan status (naskah Rakor, 30 November 2026), sejalan dengan ucapan Kepala BNPB "apa pun statusnya".'),
 ('OMC tidak baru dimulai pada Oktober, tetapi operasinya memang paling padat sesudah 15 Oktober. Data ini membantah anggapan "baru mulai", tetapi tidak membuktikan bahwa respons sudah cukup cepat.', 'perbandingan sorti pada rekap OMC: 10 pada Juli, 31 pada 5 September-14 Oktober, dan 84 pada 15-31 Oktober.'),
 ('Rincian belum disampaikan kemungkinan karena kesesuaian bantuan masih dibahas. Soal kedaulatan, jawabannya adalah kendali tetap di Indonesia.', 'bahan pertemuan dengan Malaysia mencantumkan pembahasan kesesuaian sebagai tindak lanjut, dan kedua bahan menempatkan kendali pada otoritas Indonesia. Tidak ada dokumen yang menyatakan alasannya secara langsung.'),
 ('Perbaikan yang bisa ditunjukkan adalah jalur informasi yang lebih pendek, baik dari BNPB ke petugas maupun dari warga ke BNPB.', 'alur peringatan di naskah Rakor Operasi Lilin dan alur laporan warga di paparan Respon Bencana, 15 Desember 2026.'),
 ('Langkah tegasnya ada dua: tenggat yang jelas bagi daerah, dan jalan keluar agar dana tetap turun ketika status terlambat ditetapkan.', 'tenggat 24 jam dan 3 hari di naskah Rakor, serta Pasal 7 Peraturan BNPB Nomor 4 Tahun 2020.'),
 ('Dasbor mempercepat laporan, tetapi BPBD tetap dibutuhkan. Akurasinya bergantung pada kedisiplinan daerah melapor.', 'BPBD memiliki akun petugas di aplikasi itu (paparan Respon Bencana, slide 12-13), dan 149 kabupaten/kota belum tercatat melapor ke DIBI.'),
 ('Perhatian pada karhutla tidak bertentangan dengan angka 99 persen, karena karhutla mencakup 43,8 persen dari kejadian hidrometeorologi. Jumlah kejadian saja juga tidak cukup untuk menentukan prioritas, karena gempa jarang terjadi tetapi banyak menelan korban.', '1.107 dibagi 2.526 kejadian (paparan Raker, slide 7), serta 14 kejadian gempa dengan 160 korban meninggal (DIBI). Tanggal kedua data berbeda: 2 Desember dan 19 November.'),
 ('BNPB turun membantu, tetapi komando tetap di kepala daerah. Bila daerah belum menetapkan status, Status Keadaan Tertentu bisa menjadi jalan masuk dukungan pusat.', 'naskah Rakor menyebut gubernur, bupati, dan wali kota memimpin komando darurat, sedangkan pos pendamping nasional membantu. Pasal 7 Peraturan BNPB Nomor 4 Tahun 2020 mengatur status tersebut.'),
 ('Pembagiannya punya dasar yang jelas, yaitu kelas risiko. Ketepatan pemakaiannya belum bisa dibuktikan karena data penerimaan dan pemakaian belum ada.', 'aturan pembagian di naskah Rakor, dan laporan harian 22 Desember yang mencatat Rokan Hilir masih membutuhkan perahu karet.'),
]
BELUM_ADA = ['', '', 'hasil evaluasi Bromo. Laporan harian BNPB mencatat 5 meninggal, sedangkan berita menyebut 6.', '', 'hasil pertemuan dan keputusan akhir. Minta izin Kementerian Luar Negeri sebelum menyebut negara.', 'pengalaman sebagai Kapuspen TNI, diisi sendiri oleh Kepala BNPB.', '', '', 'pembagian anggaran per jenis bencana.', '', 'bukti penerimaan dan pemakaian barang di daerah.']
assert len(SOAL) == len(ANALISIS) == len(BELUM_ADA)

# Jawaban siap ucap; isinya hanya dari SOAL dan ANALISIS.
JAWABAN = [
 'Kepercayaan publik belum bisa kami nyatakan pulih dalam 100 hari. Yang bisa kami tunjukkan adalah pembenahannya. Kami mengevaluasi pengadaan dan penggunaan anggaran, memeriksa pertanggungjawaban, dan memperkuat pengawasan Inspektorat Utama. Selama pembenahan itu, pelayanan kepada masyarakat terdampak harus tetap berjalan.',
 'Ada dua angka yang bisa dipantau. Pertama, kegiatan senilai Rp1,53 triliun yang belum selesai surat pertanggungjawabannya per 30 November. Kedua, tindak lanjut pengawasan internal, yang baru 46 persen pada 2025 dan kami targetkan 70 persen pada 2029. Dasbor transparansi untuk masyarakat ada dalam agenda kami, tetapi kami belum bisa menjanjikan akses real-time.',
 'Kami mengevaluasi secara mendalam mengapa hal itu bisa terjadi, dan hasilnya menjadi landasan untuk memperkuat prosedur. Status nasional punya indikator yang harus dipenuhi, seperti luas wilayah terdampak dan jumlah korban. Namun, bantuan pusat tidak harus menunggu status nasional. Daerah dapat memohon Dana Siap Pakai sejak menetapkan status darurat. Apa pun statusnya, penanganan di lapangan terus kami optimalkan.',
 'Operasi Modifikasi Cuaca di Kalimantan Selatan tidak baru dimulai pada Oktober. Kami menjalankan 10 sorti pada Juli dan 31 sorti dari 5 September sampai 14 Oktober. Sesudah itu kami menambahnya menjadi 84 sorti pada 15-31 Oktober. Teknologi iceberg membantu membuka udara yang tertutup asap sebelum penyemaian awan.',
 'Tawaran datang dari Australia dan Malaysia. Australia menawarkan empat aset udara dan tenaga ahli. Malaysia menawarkan satu pesawat amfibi, satu helikopter, dan 44 personel. Kami membahas kesesuaiannya dengan kebutuhan Indonesia, dengan fasilitasi Kementerian Luar Negeri. Soal kedaulatan, komando dan kendali tetap di otoritas Indonesia.',
 'Kami memperpendek jalur informasi. Saat BMKG mengeluarkan peringatan hujan lebat, Pusdalops BNPB meneruskannya ke Posko Operasi Lilin, lalu petugas bersiaga di ruas rawan dan mengingatkan pengguna jalan. Dari arah sebaliknya, kami menguji aplikasi yang mengirim laporan warga ke BPBD dan BNPB pada saat yang sama. Warga juga dapat menghubungi Call Center 117.',
 'Satu untai tali mudah putus, tetapi empat untai yang dipilin jauh lebih kuat. Karena itu tenggatnya kami buat jelas. Kepala daerah menetapkan status paling lambat 24 jam sesudah rekomendasi, dan BPBD melapor paling lambat 3 hari. Bila status belum ditetapkan, Dana Siap Pakai tetap dapat turun lewat Status Keadaan Tertentu.',
 'BPBD tetap dibutuhkan. Lewat aplikasi Respon Bencana yang sedang kami uji, laporan warga masuk ke BPBD dan BNPB pada saat yang sama, tanpa menunggu pelaporan berjenjang. Setiap laporan melewati enam status yang tercatat waktunya. Akurasinya tetap bergantung pada kedisiplinan daerah, karena 149 kabupaten/kota belum tercatat melaporkan satu pun kejadian hidrometeorologi basah tahun ini.',
 'Karhutla termasuk bencana hidrometeorologi. Dari 2.526 kejadian hidrometeorologi, 1.107 di antaranya karhutla. Jadi, perhatian pada karhutla sejalan dengan angka 99 persen itu. Jumlah kejadian juga bukan satu-satunya ukuran. Gempa hanya tercatat 14 kejadian, tetapi menewaskan 160 orang.',
 'BNPB siap mendampingi setiap daerah, tetapi komando tetap di tangan kepala daerah. Saat siaga darurat, kami mendampingi posko, menjalankan Operasi Modifikasi Cuaca, menempatkan logistik, dan mendukung evakuasi dini. Pendampingan ini penting karena 218 kabupaten/kota masih berkapasitas rendah, dan 10 kabupaten/kota belum memiliki BPBD.',
 'Kami menguji dan mencatat kondisi pompa, perahu, dan genset sebelum menggesernya ke kabupaten rawan. Jumlah bantuan untuk setiap daerah mengikuti kelas risikonya. Kami menjadwalkan pengirimannya pada 10-16 Desember untuk 38 provinsi dan 504 kabupaten/kota. Bila daerah masih membutuhkan tambahan, kami menyiapkan stok penyangga di Jatiasih dan Sumatera Barat.',
]
assert len(JAWABAN) == len(SOAL)

# Versi yang hanya memakai sumber BNPB: pengganti untuk nomor yang tadinya bersumber media (indeks mulai 0).
KHUSUS_BNPB = {
 0: {'analisis': ('Kepercayaan publik belum bisa dinyatakan pulih dalam 100 hari. Yang bisa ditunjukkan adalah kemajuan pertanggungjawaban dana.', 'Rp1,53 triliun masih belum selesai surat pertanggungjawabannya per 30 November (paparan Raker, slide 10), dan pembenahan pengadaan serta anggaran masih menjadi isi agenda Bersih (siaran pers BNPB, 30 Oktober 2026).')},
 2: {'jawaban': 'Bantuan pusat tidak harus menunggu status nasional. Daerah dapat memohon Dana Siap Pakai sejak menetapkan status darurat. Saat siaga darurat, kami mendampingi posko, menempatkan logistik dan peralatan, serta mendukung evakuasi dini. Saat tanggap darurat, pos pendamping nasional membantu komando kepala daerah. Jadi, mobilisasi yang lebih besar dapat berjalan sejak status daerah ditetapkan.', 'fakta': [('Dana Siap Pakai dapat dimohonkan sejak daerah menetapkan status.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'), ('Saat siaga darurat, BNPB mendampingi posko dan penyusunan rencana operasi, menempatkan logistik dan peralatan, serta mendukung evakuasi dini.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026'), ('Saat tanggap darurat, pos pendamping nasional membantu komando kepala daerah.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')], 'analisis': ('Mobilisasi pusat dapat berjalan sejak status daerah ditetapkan, tanpa menunggu status nasional.', 'aturan Dana Siap Pakai dan bentuk dukungan BNPB pada naskah yang sama.'), 'kosong': 'hasil evaluasi kejadian Bromo. Pertanyaan menyebut enam petugas meninggal, sedangkan laporan harian BNPB mencatat 5. Pastikan angkanya sebelum wawancara.'},
 3: {'jawaban': 'Operasi Modifikasi Cuaca di Kalimantan Selatan tidak baru dimulai pada Oktober. Kami menjalankan 10 sorti pada Juli dan 31 sorti dari 5 September sampai 14 Oktober. Sesudah itu kami menambahnya menjadi 84 sorti pada 15-31 Oktober, dengan 2,3 ton es kering dan 14,2 ton garam. Hujan turun antara lain di Banjarmasin, Banjarbaru, dan Banjar.', 'fakta': [('OMC di Kalimantan Selatan berjalan 10 sorti pada 15-21 Juli, 31 sorti pada 5 September-14 Oktober, dan 84 sorti pada 15-31 Oktober.', 'rekap OMC BNPB, 1 November 2026'), ('Operasi 15-31 Oktober memakai 2,3 ton es kering dan 14,2 ton garam. Hujan dilaporkan turun di 13 kabupaten/kota, antara lain Banjarmasin, Banjarbaru, dan Banjar.', 'rekap OMC BNPB, 1 November 2026')], 'kosong': 'penjelasan tentang operasi iceberg. Rekap BNPB hanya mencatat pemakaian es kering.'},
}

def dokumen(judul, keterangan):
    d = Document(); s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.5)
    T.kepala_halaman(s)
    for sel in s.header.tables[0].rows[0].cells:
        for q in list(sel.paragraphs):
            if 'PUSAT PENGENDALIAN OPERASI' in q.text: q._element.getparent().remove(q._element)
    para(d, judul, 12, True, rata=C, sebelum=6, sesudah=0)
    para(d, 'Letnan Jenderal TNI Dr. Kristomei Sianturi, S.Sos., M.Si. (Han)', 11, True, rata=C, sesudah=2)
    para(d, keterangan, 9, False, rata=C, sesudah=6)
    return d

def buat(SOAL, ANALISIS, BELUM_ADA, JAWABAN):
    """Dua berkas: jawaban untuk Kepala BNPB dan lampiran sumber untuk tim pendamping."""
    KELUAR.parent.mkdir(exist_ok=True)
    d = dokumen('JAWABAN WAWANCARA KEPALA BNPB', 'Draf 23 Desember 2026')
    wa = ['*JAWABAN WAWANCARA KEPALA BNPB*', '_Draf 23 Desember 2026_']
    for n, ((judul, tanya, _, _), ucap) in enumerate(zip(SOAL, JAWABAN), 1):
        R.judul_bagian(d, str(n), judul)
        R.label(d, 'Pertanyaan: ', tanya, miring=True, sebelum=0)
        p = R.label(d, 'Jawaban: ', ucap)
        p.paragraph_format.keep_with_next = False; p.paragraph_format.keep_together = True
        for r in p.runs: r.font.size = Pt(12.5)
        wa += ['', f'*{n}. {judul}*', f'_Tanya: {tanya}_', '', f'*Jawab:* {ucap}']
    d.save(KELUAR)
    d = dokumen('SUMBER JAWABAN WAWANCARA KEPALA BNPB', 'Draf 23 Desember 2026. Untuk tim pendamping, tidak dibacakan.')
    for n, (judul, tanya, jawab, _) in enumerate(SOAL, 1):
        (simpul, dasar), kosong = ANALISIS[n-1], BELUM_ADA[n-1]
        R.judul_bagian(d, str(n), judul)
        for b, sumber in jawab: R.butir(d, f'{b} [Sumber: {sumber}]')
        R.label(d, 'Analisis tim: ', simpul)
        R.label(d, 'Dasar analisis: ', dasar, miring=True)
        if kosong: R.label(d, 'Data belum ada: ', kosong)
        d.paragraphs[-1].paragraph_format.keep_with_next = False
    d.save(KELUAR.with_name('Lampiran Sumber ' + KELUAR.name)); print('\n'.join(wa))

# Versi Gabungan: jawaban terkuat dari dua versi, langsung menjawab di kalimat pertama.
GABUNGAN = [
 'Seratus hari belum cukup untuk menyatakan kepercayaan publik sudah pulih. Yang bisa kami tunjukkan adalah pembenahannya. Kami mengevaluasi pengadaan dan penggunaan anggaran, memeriksa pertanggungjawaban, dan memperkuat pengawasan Inspektorat Utama. Angkanya juga kami paparkan di DPR. Dana Siap Pakai tersalur Rp5,34 triliun, dan Rp1,53 triliun di antaranya masih harus kami selesaikan pertanggungjawabannya.',
 'Ukurannya harus berupa angka. Pertama, sisa pertanggungjawaban Rp1,53 triliun per 30 November harus terus berkurang. Kedua, tindak lanjut pengawasan internal harus naik dari 46 persen pada 2025 menjadi 70 persen pada 2029. Dasbor transparansi untuk masyarakat ada dalam agenda kami, tetapi kami belum bisa menjanjikan akses real-time.',
 'Kami berduka atas gugurnya para petugas. Untuk mobilisasi, bantuan pusat tidak harus menunggu status nasional. Daerah dapat memohon Dana Siap Pakai sejak menetapkan status darurat. Saat siaga darurat kami mendampingi posko dan menempatkan peralatan, lalu saat tanggap darurat pos pendamping nasional membantu komando kepala daerah. Kami juga mengevaluasi secara mendalam mengapa kejadian di Bromo bisa terjadi, dan hasilnya menjadi landasan untuk memperkuat prosedur.',
 'Operasi Modifikasi Cuaca di Kalimantan Selatan sudah berjalan sejak Juli, bukan baru disiapkan pada Oktober. Kami menjalankan 10 sorti pada Juli, 31 sorti dari 5 September sampai 14 Oktober, lalu 84 sorti pada 15-31 Oktober. Hujan turun di 13 kabupaten/kota. Teknologi iceberg membantu membuka udara yang tertutup asap sebelum penyemaian awan.',
 'Kami membahas kesesuaian setiap tawaran dengan kebutuhan Indonesia, dengan fasilitasi Kementerian Luar Negeri. Australia menawarkan empat aset udara dan tenaga ahli. Malaysia menawarkan satu pesawat amfibi, satu helikopter, dan 44 personel. Soal kedaulatan, sikap kami jelas: komando dan kendali tetap di otoritas Indonesia.',
 'Kami memperpendek jalur informasi ke dua arah. Dari pusat ke lapangan, Pusdalops BNPB meneruskan peringatan hujan lebat dari BMKG ke Posko Operasi Lilin, lalu petugas bersiaga di ruas rawan dan mengingatkan pengguna jalan. Dari warga ke pemerintah, kami menguji aplikasi yang mengirim laporan ke BPBD dan BNPB pada saat yang sama. Warga juga dapat menghubungi Call Center 117.',
 'Kami memberi tenggat yang jelas dan menyiapkan jalan keluar bila ada yang terlambat. Kepala daerah menetapkan status paling lambat 24 jam sesudah rekomendasi, dan BPBD melapor paling lambat 3 hari. Bila status belum ditetapkan, Dana Siap Pakai tetap dapat turun lewat Status Keadaan Tertentu. Satu untai tali mudah putus, tetapi untai pusat dan daerah yang dipilin menjadi satu jauh lebih kuat.',
 'BPBD tetap dibutuhkan. Yang kami ubah adalah kecepatannya. Lewat aplikasi Respon Bencana yang sedang kami uji, laporan warga masuk ke BPBD dan BNPB pada saat yang sama, tanpa menunggu pelaporan berjenjang. Setiap laporan melewati enam status yang tercatat waktunya. Tantangannya adalah kedisiplinan melapor, karena 149 kabupaten/kota belum tercatat melaporkan satu pun kejadian hidrometeorologi basah tahun ini.',
 'Karhutla justru bagian terbesar dari angka 99 persen itu, yaitu 1.107 dari 2.526 kejadian hidrometeorologi. Banjir menyusul dengan 724 kejadian. Jadi, perhatian pada karhutla sejalan dengan data. Jumlah kejadian juga bukan satu-satunya ukuran. Gempa hanya tercatat 14 kejadian, tetapi menewaskan 160 orang.',
 'Ya, BNPB turun membantu, tetapi komando tetap di tangan kepala daerah. Saat siaga darurat, kami mendampingi posko, menjalankan Operasi Modifikasi Cuaca, menempatkan logistik, dan mendukung evakuasi dini. Bila daerah belum menetapkan status, Status Keadaan Tertentu dapat membuka dukungan dana. Pendampingan ini penting karena 218 kabupaten/kota masih berkapasitas rendah, dan 10 kabupaten/kota belum memiliki BPBD.',
 'Kami membagi bantuan menurut kelas risiko setiap daerah, bukan membaginya sama rata. Sebelum menggeser pompa, perahu, dan genset ke kabupaten rawan, kami menguji dan mencatat kondisinya. Kami menjadwalkan pengiriman pada 10-16 Desember ke 38 provinsi dan 504 kabupaten/kota, termasuk 100 truk tangki air serta 73 perahu dan mesin. Bila daerah meminta tambahan, stok penyangga tersedia di Jatiasih dan Sumatera Barat.',
]
FAKTA_TAMBAHAN = {
 2: [('BNPB menyampaikan duka atas petugas yang gugur di Bromo.', 'rekap kegiatan BNPB, merujuk RCTI+, 17 Oktober 2026'), ('Dana Siap Pakai dapat dimohonkan sejak daerah menetapkan status.', 'naskah Rakor Hidrometeorologi Basah, 30 November 2026')],
 3: [('Pada operasi 15-31 Oktober, hujan dilaporkan turun di 13 kabupaten/kota di Kalimantan Selatan.', 'rekap OMC BNPB, 1 November 2026')],
 9: [('Bila status belum ditetapkan, Dana Siap Pakai dapat diberikan lewat Status Keadaan Tertentu.', 'Peraturan BNPB Nomor 4 Tahun 2020 Pasal 7, dikutip di naskah Rakor')],
}
ambil = lambda i, kunci, asal: KHUSUS_BNPB.get(i, {}).get(kunci, asal)
MEDIA = ('RCTI+', 'Liputan6', 'Antara,', 'Katadata')
def susun(i, f):  # sumber BNPB dahulu, media hanya penguat
    semua = f + FAKTA_TAMBAHAN.get(i, []) + (KHUSUS_BNPB.get(i, {}).get('fakta', [])[1:] if i == 2 else [])
    luar = [(b, s + '; penguat dari media') for b, s in semua if any(m in s for m in MEDIA)]
    return [x for x in semua if not any(m in x[1] for m in MEDIA)] + luar
soal3 = [(j, q, susun(i, f), k) for i, (j, q, f, k) in enumerate(SOAL)]
analisis3 = [ambil(i, 'analisis', x) for i, x in enumerate(ANALISIS)]
luar = sum('penguat dari media' in s for _, _, f, _ in soal3 for _, s in f); total = sum(len(f) for _, _, f, _ in soal3)
print(f'##### butir fakta {total}, dari media {luar}')
buat(soal3, analisis3, BELUM_ADA, GABUNGAN)
