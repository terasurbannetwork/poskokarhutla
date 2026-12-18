"""Daftar input aplikasi Respon Bencana BNPB (respon.bnpb.go.id) dan perbandingannya dengan Daftar Input Pelaporan Bencana 181126.

  py data/kajian-bnpb/standar-data-bencana/04-landasan-formulir/buat_daftar_respon.py

Isi dibaca 15 Desember 2026 dari halaman publik respon.bnpb.go.id, kode tampilannya yang terbuka (katalog isian laporan,
spek data lanjutan BPBD, formulir orang hilang, lapor darurat), kebijakan privasi versi 8, dan meja laporan lewat akun
dummy BPBD Lampung (hanya dibaca, tanpa mengubah apa pun). Label isian dan pilihan disalin dari kamus bahasa Indonesia
aplikasi. Halaman meja khusus BNPB (rekap respons, sumber data, nomor penting, blokir) tertutup untuk akun BPBD; isiannya
dibaca dari kamus label saja. Gaya dokumen sama dengan buat_daftar_word.py.
"""
import datetime
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(DI, '../../../..'))
NAVY = RGBColor(0x05, 0x1C, 0x2C)
ORANYE = RGBColor(0xD9, 0x60, 0x0B)
ABU = RGBColor(0x6B, 0x72, 0x80)
FONT = 'Roboto'

# ---------------------------------------------------------------- isi
LAYANAN = [
    'Lapor bencana: percakapan dengan asisten Sigap, enam langkah, untuk warga dan petugas BPBD. Tiap laporan mendapat nomor tiket.',
    'Lapor darurat: jalur singkat lima langkah (kenalkan diri, lokasi, kejadian, korban, kirim), bisa disimpan di HP saat tanpa sinyal.',
    'Kabar tambahan: pelapor menambah kabar atau foto ke tiket yang sama; tiap kabar menjadi versi baru laporan.',
    'Kabar warga: warga yang pernah melapor menulis kabar di halaman kejadian; petugas bisa menerima angkanya ke laporan.',
    'Lapor orang hilang: formulir untuk keluarga, kerabat, atau tetangga. Hanya BNPB dan BPBD daerah itu yang membacanya.',
    'Meja laporan: petugas BNPB dan BPBD menelaah, mengecek ke lapangan, membetulkan angka, membalas pelapor, dan mengubah status.',
    'Berkas data lanjutan: tim BPBD mencatat status penanganan dan data per objek (rumah, prasarana, tempat pengungsian, pengungsi, '
    'korban, usaha, kebutuhan), lalu menutup berkas untuk diterima BNPB.',
]

PELAPOR = [
    'Melapor sebagai: Warga atau Petugas BPBD',
    'Nama (nama lengkap)',
    'Nomor HP (+62)',
    'Untuk Petugas BPBD: BPBD (kabupaten/kota) dan Jabatan',
    'Persetujuan kebijakan privasi',
]

# tanda [P] = isian yang aplikasi tandai untuk didata petugas BPBD
LAPOR = [
    ('Kejadian', [
        'Lokasi: desa atau kelurahan, lewat pencarian nama atau GPS perangkat; tercatat titik, ketelitian dalam meter, dan asal lokasi '
        '(GPS perangkat atau data foto); kecamatan, kabupaten/kota, dan provinsi terisi dari desa',
        'RT dan RW',
        'Jenis kejadian (11 pilihan, lihat bagian berikutnya)',
        'Karakteristik (subjenis kejadian)',
        'Kronologi singkat (paling banyak 500 huruf) dan keterangan tambahan (paling banyak 300 huruf)',
        'Waktu kejadian: tanggal, pukul, dan zona waktu; boleh tanggal saja ("jam tidak diketahui") atau "sudah lebih dari 30 hari"',
        'Foto dan rekam video, beserta waktu dan asal lokasinya',
    ]),
    ('Korban', [
        'Ada korban? (ya, tidak ada korban). Keterangan di aplikasi untuk warga: "Jumlahnya didata petugas BPBD"',
        'Meninggal (orang) [P]',
        'Hilang (orang) [P]',
        'Luka-luka (orang) [P], dan dari jumlah itu yang dirawat inap [P]',
    ]),
    ('Pertolongan (ditanya bila ada korban)', [
        'Orang terjebak: Ya, ada yang terlihat atau terdengar; Ada kabar, belum dipastikan; tidak ada; belum tahu. '
        'Pertanyaannya menyesuaikan jenis, misalnya tertimbun tanah, tertimpa reruntuhan, terkepung api. Kecuali kekeringan dan gelombang pasang',
        'Butuh pertolongan medis: Ada luka berat, belum dibawa berobat; Banyak warga mendadak sakit; keduanya; Tidak ada, sudah tertangani; belum tahu',
    ]),
    ('Situasi sekarang', [
        'Keadaan sekarang [P]: Masih berlangsung atau membesar; Masih ada, tidak bertambah; berkurang, belum selesai; Sudah berakhir; belum tahu',
        'Akses ke lokasi [P]: Mobil dan truk bisa masuk; Hanya motor; hanya jalan kaki; perahu atau helikopter; belum tahu. Kecuali kekeringan',
        'Warga terancam [P]: Beberapa rumah (sekitar belasan orang); Satu kampung atau dusun (puluhan sampai ratusan orang); '
        'Beberapa desa (ribuan orang); tidak ada; belum tahu. Banjir, longsor, erupsi, karhutla, tsunami, cuaca ekstrem',
        'Warga sudah pindah sebelum bahaya [P]: ya, banyak; Ya, sebagian; Belum ada perintah pindah; belum tahu. '
        'Erupsi, banjir, tsunami, cuaca ekstrem, karhutla',
        'Kampung terputus [P]: terputus total (tidak bisa dihubungi dan didatangi); jalan putus (masih ada sinyal atau kabar); '
        'tidak ada; belum tahu. Banjir, longsor, gempa, erupsi, tsunami, cuaca ekstrem, gelombang pasang',
    ]),
    ('Terdampak dan mengungsi', [
        'Keluarga terdampak (KK) [P]',
        'Warga terdampak (orang) [P]',
        'Warga mengungsi (orang) [P], termasuk yang dievakuasi sebelum dampak',
        'Keluarga mengungsi (KK) [P]',
        'Titik pengungsian (teks) [P]',
    ]),
    ('Kerusakan rumah', [
        'Rumah rusak berat, rusak sedang, rusak ringan (unit) [P]. Kecuali kekeringan',
        'Rumah terendam tanpa kerusakan struktur (unit) [P]. Banjir, tsunami, gelombang pasang',
    ]),
    ('Kelompok rentan', [
        'Bayi atau balita; ibu hamil atau menyusui; lansia; penyandang disabilitas; tidak ada; belum tahu [P]. Pilihan ganda, tanpa angka',
    ]),
    ('Fasilitas dan jalan', [
        'Sekolah atau madrasah rusak (unit) dan nama sekolah rusak [P]. Kecuali kekeringan',
        'Fasilitas kesehatan rusak: puskesmas, klinik, rumah sakit (unit) dan namanya [P]. Kecuali kekeringan',
        'Tempat ibadah rusak (unit) dan nama tempat ibadah rusak [P]. Kecuali kekeringan',
        'Jalan atau jembatan rusak atau putus (titik) dan namanya [P]. Kecuali karhutla, kekeringan, kebakaran gedung',
        'Jalan masih bisa dilewati [P]: Bisa dilewati semua kendaraan; Hanya motor dan pejalan kaki; Putus, tidak bisa dilewati; belum tahu',
    ]),
    ('Layanan dasar', [
        'Layanan terganggu [P], pilihan ganda: Listrik padam; Sinyal telepon putus; Air bersih terhenti; BBM atau gas sulit didapat; '
        'Pasar atau toko tutup; Pelabuhan, bandara, atau terminal tutup; Semua masih berjalan; belum tahu',
    ]),
    ('Kebutuhan dan petugas', [
        'Kebutuhan mendesak, pilihan ganda (daftar di bawah)',
        'Petugas di lokasi [P]: BPBD; Sudah, pemadam kebakaran (Damkar atau Manggala Agni); Sudah, tim SAR (Basarnas); '
        'Sudah, petugas lain (TNI, Polri, desa, relawan); Belum ada petugas; belum tahu',
    ]),
]

KEBUTUHAN = [
    'Makanan siap saji (semua jenis kecuali kekeringan)',
    'Paket pangan atau sembako',
    'Air bersih atau air minum',
    'Paket sandang (kecuali karhutla dan kekeringan)',
    'Matras, kasur lipat, atau tikar (kecuali karhutla dan kekeringan)',
    'Tenda atau terpal (kecuali karhutla dan kekeringan)',
    'Paket kebersihan keluarga (family kit) (kecuali karhutla dan kekeringan)',
    'Perlengkapan bayi dan anak (kidsware) (kecuali karhutla dan kekeringan)',
    'Obat dan layanan kesehatan',
    'Masker (karhutla, erupsi)',
    'Perahu karet untuk evakuasi (banjir, tsunami, gelombang pasang)',
    'Pompa air (banjir)',
    'Tandon atau mobil tangki air (kekeringan)',
    'Mesin dan selang pemadam (karhutla, kebakaran gedung)',
    'Karung atau bronjong (longsor, banjir, gelombang pasang)',
    'Alat berat (longsor, gempa, banjir, erupsi, tsunami)',
    'Gergaji mesin (cuaca ekstrem, longsor)',
    'Bahan atap (cuaca ekstrem, gempa)',
    'Genset dan lampu penerangan (gempa, tsunami, banjir, cuaca ekstrem, erupsi)',
    'Toilet atau MCK darurat (kecuali karhutla dan kekeringan)',
    'Lampu atau penerangan (karhutla, kebakaran gedung, longsor, gelombang pasang)',
    'Kebutuhan lainnya (teks, paling banyak 120 huruf)',
    'Belum ada kebutuhan mendesak',
]

LAHAN = 'Lahan pertanian rusak [P]: tidak ada; kurang dari 1 ha; 1 sampai 10 ha; 10 sampai 100 ha; lebih dari 100 ha; belum tahu'
JENIS = [
    ('Banjir', 'luapan sungai, genangan, banjir bandang, banjir rob, banjir lahar, banjir akibat tanggul, waduk, atau bendungan jebol', [
        'Tinggi air [P]: semata kaki (sekitar 10 cm), selutut (50 cm), sepinggang (100 cm), sedada (130 cm), di atas kepala (170 cm)',
        'Rumah terendam (unit) [P]',
        LAHAN + ', dengan label "Sawah atau kebun terendam"',
    ]),
    ('Tanah longsor', 'longsoran, jatuhan batuan, aliran bahan rombakan, gerakan tanah lambat', [
        LAHAN + ', dengan label "Sawah atau kebun tertimbun"',
    ]),
    ('Gelombang pasang dan abrasi', 'gelombang pasang, abrasi pantai', [
        'Pantai tergerus [P]: kurang dari 1 meter; 1 sampai 5 meter; lebih dari 5 meter; belum tahu',
        'Rumah terendam (unit) [P]',
        LAHAN + ', dengan label "Sawah terendam air laut"',
    ]),
    ('Cuaca ekstrem', 'puting beliung, angin kencang, siklon tropis, hujan es, suhu udara ekstrem', [
        'Sebaran kerusakan angin [P]: satu titik (beberapa rumah berdekatan), satu dusun, beberapa desa',
        LAHAN + ', dengan label "Tanaman rusak angin atau hujan es"',
    ]),
    ('Kekeringan', 'meteorologis, pertanian, hidrologis', [
        'Keadaan air bersih [P]: masih cukup; mulai sulit (antre, membeli, atau mengambil jauh); tidak ada air bersih (butuh kiriman air)',
        LAHAN + ', dengan label "Tanaman puso atau gagal panen"',
        'Tidak ditanya: kerusakan rumah, fasilitas, jalan, akses ke lokasi',
    ]),
    ('Kebakaran hutan dan lahan', 'hutan, lahan bukan gambut, lahan gambut', [
        'Luas terbakar [P]: kurang dari 1 hektare; 1 sampai 5 hektare; 5 sampai 25 hektare; lebih dari 25 hektare; belum tahu',
    ]),
    ('Gempa bumi', 'tektonik, vulkanik, runtuhan', [
        'Guncangan dirasakan [P]: SIG I hampir tidak terasa; SIG II terasa, tanpa kerusakan; SIG III kerusakan ringan; '
        'SIG IV kerusakan sedang; SIG V kerusakan berat',
        'Gempa yang dirasakan: pelapor memilih dari daftar gempa yang bisa terasa di tempat itu (magnitudo, tanggal, pukul), '
        'atau "gempa lain" atau "tidak yakin"; petugas bisa mengaitkan atau melepas kaitannya',
    ]),
    ('Tsunami', 'seismik, nonseismik', [
        'Tinggi air laut [P]: semata kaki (sekitar 0,1 m); selutut (0,5 m); sepinggang (1 m); melebihi kepala orang dewasa (lebih dari 1,7 m); belum tahu',
        'Rumah terendam (unit) [P]',
        LAHAN,
    ]),
    ('Erupsi gunung api', 'awan panas guguran, awan panas letusan, hujan abu, gas vulkanik beracun, lontaran material pijar', [
        'Tebal abu [P]: tipis seperti debu (kurang dari 1 mm); setebal koin (1 sampai 5 mm); menutupi tanah dan atap (5 mm sampai 2 cm); '
        'tebal (lebih dari 2 cm)',
        'Jarak dari kawah [P]: kurang dari 3 km; 3 sampai 5 km; 5 sampai 10 km; lebih dari 10 km; belum tahu',
        LAHAN,
    ]),
    ('Kebakaran gedung dan permukiman', 'kebakaran gedung, kebakaran permukiman', [
        'Tidak ada isian khusus. Pertanyaan rumah menjadi "rumah terbakar habis (rusak berat), rusak sedang, atau rusak ringan"; '
        'jalan dan jembatan tidak ditanya',
    ]),
    ('Lainnya', 'kejadian lain (diceritakan di kronologi)', [
        'Isian umum saja',
    ]),
]

DARURAT = [
    'Data pelapor (sama dengan lapor bencana)',
    'Lokasi: titik GPS',
    'Jenis kejadian',
    'Ada korban? (ada korban, tidak ada korban, korban belum diketahui)',
    'Foto (tidak wajib); saat tanpa sinyal, laporan dan foto tersimpan di HP lalu terkirim saat sinyal ada',
    'Laporan darurat menyalakan alarm suara dan notifikasi di meja petugas',
]

KABAR = [
    ('Kabar tambahan pelapor', [
        'Pelapor mengubah isian, menulis kabar, atau menambah foto dan video untuk tiket yang sama',
        'Penilaian kemudahan melapor (angka 1 sampai 5)',
    ]),
    ('Kabar warga di halaman kejadian', [
        'Tulis kabar (paling banyak 500 huruf); nomor HP, email, akun, tautan, dan alamat rumah terbuang otomatis',
        'Angka dari kabar (meninggal, hilang, luka-luka, mengungsi, rumah rusak, rumah terendam): petugas menerima ke laporan atau menolak',
        'Laporkan kabar yang tidak pantas atau tidak benar; kabar yang tiga orang laporkan tersembunyi sampai petugas memeriksa',
    ]),
]

HILANG = [
    ('Pelapor', [
        'Data pelapor wajib diisi lebih dulu (nama dan nomor HP)',
        'Nomor HP Anda, untuk kabar dari petugas',
        'Tempat Anda menunggu kabar (nama posko, rumah kerabat, atau alamat dengan nama jalan)',
    ]),
    ('Orang yang dicari', [
        'Nama lengkap',
        'Nama panggilan (tidak wajib)',
        'Hubungan dengan Anda: anak, orang tua, suami atau istri, saudara kandung, teman atau tetangga, lainnya',
        'Jenis kelamin: pria, wanita, tidak tahu',
        'Umur dalam tahun (tidak wajib)',
        'Pakaian terakhir, warna dan jenis (tidak wajib)',
        'Ciri khusus, misalnya tahi lalat atau bekas luka (tidak wajib)',
        'Nomor HP orang yang dicari (tidak wajib)',
        'Foto orang yang dicari; foto lama dari galeri boleh, JPEG paling besar 5 MB',
    ]),
    ('Kapan dan di mana terakhir terlihat', [
        'Tanggal',
        'Jam (tidak wajib)',
        'Desa atau kelurahan (cari nama desa, lalu pilih)',
    ]),
    ('Diisi petugas di menu Orang dicari', [
        'Status baru: dicari, ditemukan selamat, ditemukan meninggal, diteruskan ke Basarnas, ditutup',
        'Catatan petugas dan riwayat perubahan status',
        'Nama, nomor, dan foto terhapus dua tahun sesudah laporan ditutup',
    ]),
]

MEJA = [
    ('Status tiket', [
        'Status: diterima, dilihat, ditelaah, diteruskan, ditindaklanjuti, selesai, tidak dapat ditindaklanjuti',
        'Catatan atau alasan perubahan status; wajib untuk tidak dapat ditindaklanjuti, membuka lagi, dan selesai tanpa foto penanganan. '
        'Pelapor membaca alasannya di halaman lacak',
        'Teruskan ke meja BPBD kabupaten/kota, atau serahkan ke BPBD lain atau BPBD provinsi',
    ]),
    ('Pengecekan lapangan', [
        'Hasil pengecekan: valid, sebagian benar, tidak valid',
        'Angka di lapangan (koreksi angka laporan)',
        'Catatan pengecekan (paling sedikit 5 huruf)',
    ]),
    ('Penanganan', [
        'Foto penanganan dengan titik GPS petugas, atau foto teruskan bertanda "bukan foto langsung"; '
        'petugas memilih tampil atau tidak di Situasi terkini',
        'Balasan untuk pelapor',
        'Lepaskan laporan dari kejadian (gugus laporan satu desa)',
        'Kaitkan atau lepas gempa yang dirasakan',
    ]),
    ('Laporan yang diragukan (Sampah)', [
        'Jadikan laporan, atau tandai tidak benar',
        'Dari mana Anda tahu: telepon BPBD setempat, telepon pelapor, data baru di laporan, berita, foto, lainnya',
        'Alasan untuk pelapor (wajib)',
    ]),
    ('Halaman khusus BNPB (tertutup untuk akun BPBD)', [
        'Nomor penting: nomor BPBD (jenis nomor: kantor, Pusdalops, WhatsApp; halaman sumber; tandai nomor lama) dan nomor fasilitas '
        '(puskesmas, rumah sakit, pemadam, polisi; nama, telepon, lintang, bujur)',
        'Blokir perangkat atau akun pelapor yang menyalahgunakan obrolan',
        'Rekap respons per BPBD per bulan (waktu ambil, nilai kemudahan melapor) dan unduhan CSV',
        'Sumber data dan jeda peringatan dini',
    ]),
]

PENDUKUNG = [
    'Titik panas di kecamatan atau kabupaten/kota (karhutla)',
    'Hujan lebat di pos hujan, dalam mm per hari (banjir, longsor, cuaca ekstrem)',
    'Tingkat pos air sungai: Siaga 3, Siaga 2, Siaga 1 (banjir)',
    'Tingkat banjir kabupaten/kota (banjir, longsor)',
    'Status gunung api: Normal, Waspada, Siaga, Awas, dan catatan letusan',
    'Gempa dari daftar gempa: magnitudo dan tempat',
    'Peringatan dini cuaca, catatan DIBI, catatan Pusdalops, log BPBD Jawa Timur',
    'Pelapor lain dari perangkat lain untuk bencana yang sama di kecamatan itu dalam 24 jam, dan foto di tempat dalam 3 jam',
]

BERKAS_UMUM = [
    ('Status penanganan', [
        'Status darurat: belum ditetapkan, siaga darurat, tanggap darurat, transisi darurat ke pemulihan',
        'Nomor SK dan tanggal SK',
        'Upaya penanganan',
        'Jumlah personel',
        'Nama posko dan telepon posko',
    ]),
    ('Tim dan pengelolaan', [
        'Anggota tim: nama dan nomor HP anggota; tiap anggota masuk lewat tautan',
        'Titik lokasi tiap data (lintang, bujur) dan foto, dengan tanda: foto jauh dari titik, foto lebih tua dari kejadian, '
        'titik di luar kabupaten/kota, NIK sama dengan data lain, titik sama dengan data lain',
        'Tandai nihil per jenis data, batalkan data dengan alasan',
        'Penutupan berkas: tanggal kejadian selesai dan catatan penutupan; BNPB menerima penutupan, lalu berkas menjadi versi beku',
    ]),
    ('Rekap otomatis dari data per objek', [
        'Meninggal, hilang, luka, mengungsi',
        'Rumah rusak berat, sedang, ringan, dan terendam',
        'Sekolah, fasilitas kesehatan, tempat ibadah, kantor pemerintah, pasar, dan jembatan, masing-masing rusak berat, sedang, ringan',
        'Jalan rusak (km) dan prasarana putus',
        'Listrik, air bersih, telekomunikasi, irigasi, transportasi, dan SPBU terdampak (unit)',
    ]),
]

# (objek, jumlah foto, [butir]); * = wajib, (P) = data pribadi
LANJUTAN = [
    ('Rumah', 2, [
        'Kepala keluarga penghuni* (P)', 'Pemilik rumah (P)', 'NIK kepala keluarga (P)', 'Desa/kelurahan*', 'Kecamatan*', 'Alamat atau RT/RW*',
        'Tingkat kerusakan*: rusak berat, rusak sedang, rusak ringan, tidak rusak', 'Terendam*: ya, tidak',
        'Status huni*: dihuni, penghuni mengungsi, rata dengan tanah, belum tahu', 'Jumlah jiwa*', 'Keterangan',
    ]),
    ('Prasarana', 2, [
        'Jenis*: jembatan, jalan, sekolah, fasilitas kesehatan, tempat ibadah, kantor pemerintah, pasar, listrik, air, '
        'sinyal telekomunikasi, irigasi, transportasi, SPBU, lainnya',
        'Nama*', 'Desa/kelurahan*', 'Tingkat kerusakan*: rusak berat, sedang, ringan', 'Fungsi*: putus, terbatas, berfungsi',
        'Panjang rusak (meter), wajib untuk jalan dan jembatan',
        'Kendaraan yang bisa lewat: tidak ada, sepeda motor, mobil, truk, belum tahu; wajib untuk jalan dan jembatan', 'Jalur alternatif',
    ]),
    ('Tempat pengungsian', 1, [
        'Nama tempat*', 'Desa/kelurahan*', 'Jenis tempat*: terkonsentrasi, tidak terkonsentrasi',
        'Tipe tempat*: fasilitas umum, tanah lapang, lahan atau gedung swasta, tempat ibadah, rumah perorangan', 'Tanggal dibuka*',
        'Butuh air, butuh pangan, butuh sandang, butuh layanan kesehatan, butuh hunian, butuh layanan pendidikan* (ya atau tidak)',
        'MCK tersedia, dapur umum tersedia, listrik tersedia (ya atau tidak)', 'Kapasitas (orang)',
    ]),
    ('Pengungsi (per jiwa)', 0, [
        'Tempat pengungsian*', 'Nama* (P)', 'Umur (tahun)*', 'Jenis kelamin*: laki-laki, perempuan', 'Desa asal*', 'Tanggal masuk*',
        'Kepala keluarga*: diri sendiri atau nama kepala keluarga',
        'Nomor HP kepala keluarga (P), wajib bila ia kepala keluarga', 'NIK (P)',
        'Kelompok rentan (P): balita, hamil trimester 1, 2, atau 3, menyusui, lansia, disabilitas fisik, sensorik, intelektual, '
        'atau mental, sakit',
        'Kebutuhan khusus (P)', 'Menolak difoto', 'Tanggal keluar', 'Foto wajah (petugas menandai "ini foto wajah")',
    ]),
    ('Korban (per orang)', 0, [
        'Status*: meninggal, hilang, luka berat, luka ringan', 'Nama* (P)', 'Umur*', 'Jenis kelamin*', 'Desa/kelurahan*',
        'Nama kontak keluarga* (P)', 'Nomor HP kontak keluarga* (P)',
        'Bila hilang: lokasi terakhir terlihat*, tanggal terakhir terlihat*, status pencarian* (masih dicari, ditemukan hidup, '
        'ditemukan meninggal)',
        'Dirawat di', 'Tempat meninggal', 'Sumber konfirmasi: rumah sakit, keluarga, aparat', 'Ciri-ciri (P)', 'NIK (P)',
    ]),
    ('Usaha', 1, [
        'Jenis usaha*: sawah, kebun, tambak, ternak, kios, lainnya', 'Desa/kelurahan*', 'Besaran*', 'Satuan*: hektare, ekor, unit',
    ]),
    ('Kebutuhan', 0, [
        'Tempat pengungsian', 'Desa/kelurahan (wajib bila tanpa tempat pengungsian)',
        'Kebutuhan*: logistik, air, obat, tenda, alat berat, lainnya', 'Jumlah*', 'Satuan*', 'Mendesak*: ya, tidak',
        'Bantuan masuk dari', 'Bantuan berupa', 'Jumlah bantuan',
    ]),
]

OTOMATIS = [
    'Nomor tiket, versi laporan, dan riwayat tiket',
    'Asal tiap angka: dipilih pelapor, diisi pelapor di kotak isian, dari kata pelapor, koreksi lapangan, atau dicatat sistem',
    'Tingkat keyakinan laporan: terkonfirmasi, belum terkonfirmasi, diragukan, sampah, beserta alasannya',
    'Waktu dan asal lokasi tiap foto dan video',
    'Percakapan dengan asisten SI, waktu pesan, dan nilai yang pelapor berikan',
    'Peringatan dini: kecamatan langganan dan alamat notifikasi perangkat, tanpa nama, nomor, atau titik',
]

A, S, B = 'Ada', 'Sebagian', 'Belum ada'
BANDING_UMUM = [
    ('Identitas dan waktu', [
        ('Jenis bencana', A, '11 jenis ditambah karakteristik (subjenis)'),
        ('Waktu kejadian (tanggal, jam, zona waktu)', A, 'Boleh tanggal saja'),
        ('Waktu pengkinian', S, 'Tidak ada isian; tiap kabar tambahan menjadi versi baru laporan'),
    ]),
    ('Lokasi', [
        ('Provinsi, kabupaten/kota, kecamatan, desa', A, 'Pilih desa atau GPS, ditambah RT dan RW'),
        ('Jumlah kecamatan dan desa terdampak', B, 'Satu tiket untuk satu desa; sebaran hanya pilihan beberapa rumah, satu dusun, beberapa desa'),
    ]),
    ('Kronologi', [
        ('Kronologi kejadian', A, 'Kronologi singkat 500 huruf dan keterangan tambahan'),
    ]),
    ('Korban', [
        ('Meninggal (orang)', A, 'Laporan dan data lanjutan korban per orang'),
        ('Hilang (orang)', A, 'Ditambah Lapor orang hilang dan data lanjutan korban'),
        ('Luka-luka (orang)', A, 'Ditambah jumlah dirawat inap'),
        ('Terdampak (KK dan jiwa)', A, ''),
        ('Mengungsi (KK dan jiwa)', A, 'Ditambah titik pengungsian dan data per jiwa'),
        ('Terancam (KK dan jiwa)', S, 'Hanya pilihan cakupan, tanpa angka KK dan jiwa'),
        ('Kelompok rentan (balita, lansia, ibu hamil, disabilitas)', S, 'Laporan hanya ada atau tidak; rinci per jiwa di data lanjutan pengungsi'),
    ]),
    ('Kerusakan rumah', [
        ('Rumah rusak berat, rusak sedang, dan rusak ringan (unit)', A, 'Kecuali kekeringan; data lanjutan per rumah'),
        ('Rumah terdampak (unit)', S, 'Hanya rumah terendam untuk banjir, tsunami, gelombang pasang'),
    ]),
    ('Kerusakan fasilitas dan prasarana', [
        ('Fasilitas: sekolah, rumah ibadah, fasilitas kesehatan, kantor, pasar (unit)', A,
         'Laporan: sekolah, kesehatan, ibadah; data lanjutan semua lima, per tingkat rusak berat, sedang, ringan'),
        ('Jalan rusak atau terputus (meter, titik)', A, 'Laporan dalam titik; data lanjutan panjang meter per ruas dan rekap km'),
        ('Jembatan rusak (unit)', A, 'Laporan menggabung dengan jalan; data lanjutan per tingkat kerusakan'),
        ('Listrik, air bersih, dan telekomunikasi', A, 'Layanan terganggu di laporan; unit terdampak di data lanjutan'),
    ]),
    ('Kerugian', [
        ('Kendaraan rusak (unit)', B, ''),
        ('Taksiran kerugian (rupiah)', B, ''),
    ]),
    ('Status dan penanganan', [
        ('Status keadaan darurat (nomor SK dan masa berlaku)', S, 'Data lanjutan: status darurat, nomor dan tanggal SK; masa berlaku tidak ada'),
        ('Upaya penanganan', A, 'Data lanjutan (teks) dan foto penanganan di meja'),
        ('Unsur yang terlibat', S, 'Jumlah personel dan pilihan petugas di lokasi, tanpa rincian per unsur'),
        ('Pos komando dan dapur umum', A, 'Nama dan telepon posko; dapur umum per tempat pengungsian'),
        ('Distribusi logistik', S, 'Data lanjutan kebutuhan: bantuan masuk dari, berupa, dan jumlah'),
    ]),
    ('Kebutuhan dan kondisi', [
        ('Kebutuhan mendesak', A, '23 pilihan menurut jenis, dan kebutuhan per tempat pengungsian'),
        ('Kendala', B, ''),
        ('Kondisi mutakhir', A, 'Keadaan sekarang, akses ke lokasi, kampung terputus'),
    ]),
    ('Sumber', [
        ('Sumber laporan', A, 'Identitas pelapor, asal tiap angka, dan tingkat keyakinan'),
        ('Dokumentasi', A, 'Foto dan video pelapor, foto per objek, foto penanganan'),
    ]),
]

BANDING_KHUSUS = [
    ('Banjir', [
        ('Hujan pemicu (intensitas)', S, 'Tidak ditanya; meja menampilkan hujan pos hujan (mm per hari) sebagai data pendukung'),
        ('Debit atau status sungai dan pintu air', S, 'Tidak ditanya; meja menampilkan tingkat pos air sungai'),
        ('Tinggi muka air atau genangan (cm)', S, 'Lima kelas, dari semata kaki sampai di atas kepala'),
        ('Material yang terbawa (lumpur, kayu, batu)', B, 'Tidak ditanya; tersirat di karakteristik banjir bandang dan lahar'),
        ('Rumah terendam (unit)', A, ''),
        ('Rumah hanyut atau tertimbun (unit)', S, 'Data lanjutan rumah: status huni rata dengan tanah'),
        ('Tanggul, talud, atau irigasi rusak (meter, titik)', S, 'Irigasi di data lanjutan prasarana; tanggul dan talud lewat jenis lainnya'),
        ('Sawah terdampak (ha)', S, 'Laporan: kelas luas sawah atau kebun terendam; hektare di data lanjutan usaha'),
        ('Kebun terdampak (ha)', S, 'Sama dengan sawah'),
        ('Tambak atau kolam terdampak (ha)', S, 'Hanya di data lanjutan usaha'),
        ('Ternak (ekor)', S, 'Hanya di data lanjutan usaha'),
        ('Pompa air yang dioperasikan (unit)', S, 'Hanya sebagai kebutuhan, bukan yang sudah dioperasikan'),
        ('Alat berat (unit)', S, 'Kebutuhan, dan jumlah di data lanjutan kebutuhan'),
    ]),
    ('Tanah longsor', [
        ('Hujan pemicu (intensitas)', S, 'Tidak ditanya; meja menampilkan hujan pos hujan'),
        ('Material longsor, gerakan tanah, atau retakan', A, 'Lewat karakteristik'),
        ('Dimensi longsoran (panjang, lebar, tinggi, volume)', B, ''),
        ('Rumah tertimbun (unit)', S, 'Rusak berat dan status rata dengan tanah, tanpa isian tertimbun'),
        ('Talud atau tebing rusak (meter, titik)', B, ''),
        ('Alat berat (unit)', S, 'Kebutuhan, dan jumlah di data lanjutan kebutuhan'),
        ('Pencarian dan pertolongan korban', A, 'Orang terjebak, tim SAR di lokasi, status pencarian korban hilang'),
    ]),
    ('Gelombang pasang dan abrasi', [
        ('Rob, pasang laut, atau abrasi garis pantai', A, 'Lewat karakteristik'),
        ('Hujan atau cuaca pemicu', B, ''),
        ('Panjang pantai tergerus (meter)', S, 'Kelas pantai tergerus (kurang dari 1 m sampai lebih dari 5 m), bukan panjang garis pantai'),
        ('Tanggul atau talud pantai rusak (meter)', B, 'Hanya lewat jenis prasarana lainnya'),
        ('Perahu atau kapal rusak (unit)', B, 'Hanya lewat jenis usaha lainnya'),
    ]),
    ('Cuaca ekstrem', [
        ('Hujan dan angin pemicu (intensitas)', S, 'Karakteristik saja; meja menampilkan hujan pos hujan'),
        ('Pohon tumbang (batang, titik)', B, 'Hanya kebutuhan gergaji mesin'),
        ('Atap rusak atau terbang (unit)', S, 'Masuk rusak berat, sedang, ringan; ditambah sebaran kerusakan angin'),
        ('Tiang listrik roboh atau listrik padam', A, 'Listrik padam, dan listrik terdampak di data lanjutan'),
    ]),
    ('Kekeringan', [
        ('Hari tanpa hujan atau musim kemarau', B, ''),
        ('Kondisi sumber air (sungai, sumur, mata air)', S, 'Keadaan air bersih tiga kelas, tanpa jenis sumber'),
        ('Krisis air bersih (desa, KK, jiwa)', S, 'Terdampak KK dan jiwa per tiket satu desa'),
        ('Sawah terdampak atau puso (ha)', A, 'Kelas luas tanaman puso atau gagal panen; hektare di data lanjutan usaha'),
        ('Distribusi air bersih (liter, tangki)', S, 'Kebutuhan air dan tangki; jumlah bantuan di data lanjutan'),
        ('Pompa air (unit)', B, 'Pilihan pompa hanya untuk banjir'),
    ]),
    ('Kebakaran hutan dan lahan', [
        ('Hotspot atau titik api', S, 'Tidak ditanya; meja menampilkan titik panas di kecamatan atau kabupaten/kota'),
        ('Status api (aktif, dikendalikan, pendinginan, padam)', S, 'Keadaan sekarang: api masih menjalar, tidak bertambah, berkurang, berakhir'),
        ('Jenis lahan (gambut, mineral, semak belukar)', A, 'Karakteristik hutan, lahan bukan gambut, lahan gambut'),
        ('Luas lahan terbakar (ha)', S, 'Empat kelas, bukan angka'),
        ('Kebun terbakar (ha)', B, ''),
        ('Asap, kualitas udara, dan jarak pandang', B, 'Hanya kebutuhan masker'),
        ('Operasi udara (bom air, patroli udara, modifikasi cuaca)', B, ''),
        ('Pompa dan peralatan pemadam (unit)', S, 'Kebutuhan mesin dan selang pemadam'),
    ]),
    ('Gempa bumi', [
        ('Magnitudo', A, 'Pelapor memilih gempa dari daftar gempa, petugas mengaitkan; magnitudo ikut dari daftar'),
        ('Kedalaman dan pusat gempa (km, koordinat)', S, 'Tempat pusat ikut gempa yang terkait; kedalaman tidak tampil'),
        ('Intensitas guncangan (MMI) atau wilayah yang merasakan', A, 'Guncangan dirasakan skala SIG I sampai V'),
        ('Gempa susulan', S, 'Hanya lewat keadaan sekarang: gempa susulan masih terasa'),
        ('Retakan tanah atau tanah bergerak', S, 'Hanya di keterangan SIG V: tanah retak atau ambles'),
    ]),
    ('Erupsi gunung api', [
        ('Level aktivitas gunung api', S, 'Tidak ditanya; meja menampilkan status gunung api Normal sampai Awas'),
        ('Awan panas, lahar, dan radius bahaya (km)', S, 'Karakteristik awan panas, banjir lahar, dan kelas jarak dari kawah'),
        ('Kolom abu dan hujan abu', S, 'Tebal abu empat kelas; tinggi kolom tidak ada'),
        ('Arah dan kecepatan angin', B, ''),
        ('Asap dan jarak pandang', B, ''),
        ('Gangguan kesehatan (ISPA)', S, 'Banyak warga mendadak sakit (contoh sesak napas) dan kebutuhan masker'),
        ('Atap rusak atau tertimbun abu (unit)', S, 'Masuk rusak berat, sedang, ringan; keterangan tebal abu "atap bisa berat"'),
        ('Kebun terdampak (ha)', S, 'Kelas luas lahan pertanian'),
        ('Pencarian dan pertolongan korban', A, 'Tim SAR di lokasi, orang terjebak'),
        ('Helikopter untuk pemantauan atau evakuasi', S, 'Hanya akses ke lokasi lewat perahu atau helikopter'),
    ]),
    ('Kebakaran gedung dan permukiman', [
        ('Penyebab kebakaran', B, 'Hanya bisa ditulis di kronologi'),
        ('Status api (padam, pendinginan)', S, 'Keadaan sekarang: api masih menyala, tidak bertambah, berkurang, berakhir'),
        ('Rumah atau bangunan terbakar (unit)', A, 'Rumah terbakar habis (rusak berat), rusak sedang, rusak ringan'),
        ('Luas area terbakar', B, ''),
        ('Unit pemadam kebakaran yang dikerahkan', S, 'Hanya pemadam ada di lokasi, tanpa jumlah unit; jumlah personel di data lanjutan'),
    ]),
]

TAMBAHAN = [
    'Karakteristik (subjenis) untuk semua jenis kejadian',
    'RT dan RW, titik GPS, ketelitian, dan asal lokasi',
    'Korban dirawat inap, orang terjebak, dan kebutuhan pertolongan medis',
    'Akses ke lokasi, kampung terputus, dan warga yang sudah pindah sebelum bahaya datang',
    'Nama sekolah, fasilitas kesehatan, tempat ibadah, dan jalan yang rusak, serta jalan yang masih bisa dilewati',
    'Layanan terganggu: sinyal telepon, BBM atau gas, pasar, pelabuhan, bandara, terminal',
    'Isian tsunami: tinggi air laut; daftar 181126 belum punya isian tsunami',
    'Data per orang dan per objek: rumah, prasarana, tempat pengungsian, pengungsi, korban, usaha, kebutuhan dan bantuan',
    'Lapor orang hilang untuk masyarakat, dengan status pencarian dari petugas',
    'Pengecekan lapangan, tingkat keyakinan laporan, dan data pendukung otomatis dari sumber lain',
    'Kabar warga dan penilaian kemudahan melapor',
]


# ---------------------------------------------------------------- tata letak
def gaya(run, ukuran=11, tebal=False, warna=None):
    run.font.name = FONT
    run.font.size = Pt(ukuran)
    run.font.bold = tebal
    if warna:
        run.font.color.rgb = warna


def garis_bawah(p, warna='D9600B'):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '1'), ('w:color', warna)):
        b.set(qn(k), v)
    bdr.append(b)
    pPr.append(bdr)


def isi_sel(sel, warna):
    tcPr = sel._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    for k, v in (('w:val', 'clear'), ('w:color', 'auto'), ('w:fill', warna)):
        shd.set(qn(k), v)
    tcPr.append(shd)


def ulang_kepala(baris):
    trPr = baris._tr.get_or_add_trPr()
    h = OxmlElement('w:tblHeader')
    h.set(qn('w:val'), 'true')
    trPr.append(h)


def hitung(banding):
    n = {A: 0, S: 0, B: 0}
    for _, rows in banding:
        for _, st, _ in rows:
            n[st] += 1
    return n


def main():
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(2)
        s.left_margin = s.right_margin = Cm(2.5)
    st = doc.styles['Normal']
    st.font.name = FONT
    st.font.size = Pt(11)

    kris = os.path.join(REPO, 'data/laporan-bnpb/generator/sampul/media/kris-logo.png')
    bnpb = os.path.expanduser('~/.claude/skills/ppt-konsultan/bnpb/assets/proyek-bnpb/logo/sumber-bnpb.png')
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if os.path.exists(kris):
        p.add_run().add_picture(kris, height=Cm(0.9))
        p.add_run('   ')
    if os.path.exists(bnpb):
        p.add_run().add_picture(bnpb, height=Cm(1.3))

    p = doc.add_paragraph()
    gaya(p.add_run('Daftar Input Aplikasi Respon Bencana BNPB'), 16, True, NAVY)
    p = doc.add_paragraph()
    gaya(p.add_run('Tim membaca isian aplikasi respon.bnpb.go.id pada 15 Desember 2026, dari halaman publik, meja laporan dengan akun '
                   'uji BPBD, dan kebijakan privasi versi 8, lalu membandingkannya dengan Daftar Input Pelaporan Bencana 181126. '
                   'Nama isian dan pilihan mengikuti kata di aplikasi.'), 10, warna=ABU)

    def judul(t):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        gaya(p.add_run(t), 14, True, NAVY)
        garis_bawah(p)

    def kelompok(t):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        gaya(p.add_run(t), 11, True, ORANYE)

    def teks(t, ukuran=11, warna=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        gaya(p.add_run(t), ukuran, warna=warna)

    def daftar(butir):
        for i, b in enumerate(butir):
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.keep_with_next = i < len(butir) - 1
            gaya(p.add_run(b))

    def kelompok_daftar(isi):
        for nama_kel, butir in isi:
            kelompok(nama_kel)
            daftar(butir)

    def tabel_banding(rows, utuh=False):
        t = doc.add_table(rows=1, cols=3)
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        lebar = (Cm(6.2), Cm(2.3), Cm(7.5))
        for sel, judul_k, w in zip(t.rows[0].cells, ('Isian daftar 181126', 'Di aplikasi', 'Keterangan'), lebar):
            sel.width = w
            isi_sel(sel, '051C2C')
            pp = sel.paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            gaya(pp.add_run(judul_k), 10, True, RGBColor(0xFF, 0xFF, 0xFF))
        ulang_kepala(t.rows[0])
        warna_st = {A: RGBColor(0x1B, 0x7F, 0x3B), S: RGBColor(0xB4, 0x5A, 0x09), B: RGBColor(0xB4, 0x23, 0x18)}
        for nama, stt, ket in rows:
            r = t.add_row().cells
            for sel, w in zip(r, lebar):
                sel.width = w
            gaya(r[0].paragraphs[0].add_run(nama), 10)
            r[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            gaya(r[1].paragraphs[0].add_run(stt), 10, True, warna_st[stt])
            gaya(r[2].paragraphs[0].add_run(ket), 10)
        for i, baris in enumerate(t.rows):
            jangan = OxmlElement('w:cantSplit')
            jangan.set(qn('w:val'), 'true')
            baris._tr.get_or_add_trPr().append(jangan)
            if utuh and i < len(t.rows) - 1:   # tabel pendek tidak terpotong halaman
                for sel in baris.cells:
                    sel.paragraphs[0].paragraph_format.keep_with_next = True

    # ---- ringkasan
    nu, nk = hitung(BANDING_UMUM), hitung(BANDING_KHUSUS)
    tot = {k: nu[k] + nk[k] for k in nu}
    semua = sum(tot.values())
    judul('Ringkasan')
    daftar([
        f'Aplikasi mengikuti daftar 181126 sebagian. Dari {semua} isian daftar, {tot[A]} ada penuh, {tot[S]} ada sebagian, '
        f'dan {tot[B]} belum ada.',
        f'Isian umum hampir lengkap: {nu[A]} dari {sum(nu.values())} ada penuh, terutama karena berkas data lanjutan BPBD '
        f'memuat status darurat, SK, upaya penanganan, posko, dan kerusakan fasilitas per tingkat. Isian khusus per jenis bencana '
        f'paling banyak yang kurang: {nk[A]} ada penuh, {nk[S]} sebagian, {nk[B]} belum ada.',
        'Aplikasi menanyakan sebagian angka dalam bentuk kelas pilihan (tinggi air, luas terbakar, tebal abu, jarak dari kawah, '
        'lahan pertanian, guncangan), bukan angka pasti dalam cm, ha, atau km.',
        'Parameter dari sumber resmi (hujan pos hujan, pos air sungai, titik panas, status gunung api, gempa) tidak diisi pelapor. '
        'Meja petugas menampilkannya otomatis sebagai data pendukung.',
        'Yang belum ada sama sekali: kendaraan rusak dan taksiran kerugian, kendala, jumlah kecamatan dan desa terdampak, '
        'dimensi longsor, pohon tumbang, kebun terbakar, asap dan jarak pandang, operasi udara, serta luas dan penyebab kebakaran gedung.',
        'Menurut keterangan aplikasi, warga cukup memilih ada atau tidak ada korban, dan jumlahnya didata petugas BPBD. Isian bertanda '
        '[P] di dokumen ini adalah isian yang aplikasi tandai untuk didata petugas.',
        'Catatan: kebijakan privasi untuk pelapor menulis aplikasi tidak meminta nama korban atau NIK, sedangkan berkas data lanjutan '
        'BPBD meminta nama dan NIK korban, pengungsi, dan kepala keluarga.',
    ])

    # ---- isi aplikasi
    judul('Layanan yang mengumpulkan data')
    daftar(LAYANAN)

    judul('Data pelapor')
    teks('Semua layanan pelaporan meminta data ini lebih dulu, tanpa membuat akun.')
    daftar(PELAPOR)

    judul('Lapor bencana: isian umum')
    teks('Asisten Sigap menanyakan isian satu per satu dan sebagian besar jawabannya cukup dipilih. Tanda [P] berarti aplikasi '
         'menandai isian itu untuk didata petugas BPBD; petugas meja juga bisa membetulkannya. Keterangan di akhir butir menyebut '
         'jenis bencana yang mendapat pertanyaan itu.')
    kelompok_daftar(LAPOR)
    kelompok('Pilihan kebutuhan mendesak')
    daftar(KEBUTUHAN)

    judul('Lapor bencana: karakteristik dan data khusus per jenis')
    for nama, sub, butir in JENIS:
        kelompok(nama)
        daftar([f'Karakteristik: {sub}'] + butir)

    judul('Lapor darurat')
    daftar(DARURAT)

    judul('Kabar tambahan dan kabar warga')
    kelompok_daftar(KABAR)

    judul('Lapor orang hilang')
    kelompok_daftar(HILANG)

    judul('Meja laporan (diisi petugas)')
    kelompok_daftar(MEJA)
    kelompok('Data pendukung yang meja tampilkan otomatis')
    daftar(PENDUKUNG)

    judul('Berkas data lanjutan BPBD')
    teks('BPBD membuka berkas dari tiket laporan. Tanda * berarti wajib diisi. Tanda P berarti data pribadi yang tampil tersamar '
         'dan hanya terbuka satu per satu, dengan catatan siapa yang membukanya.')
    kelompok_daftar(BERKAS_UMUM)
    for nama, foto, butir in LANJUTAN:
        kelompok(f'{nama}' + (f' (foto: {foto})' if foto else ''))
        daftar(butir)

    judul('Tercatat otomatis')
    daftar(OTOMATIS)

    # ---- perbandingan
    judul('Perbandingan dengan Daftar Input 181126: umum')
    teks('Ada berarti aplikasi mengumpulkan isian itu, di laporan atau di berkas data lanjutan. Sebagian berarti aplikasi '
         'mengumpulkannya dalam bentuk lain (kelas pilihan, gabungan, hanya sebagai kebutuhan, atau hanya sebagai data pendukung '
         'otomatis). Belum ada berarti tidak ada isiannya.')
    rows = []
    for nama_kel, r in BANDING_UMUM:
        rows += r
    tabel_banding(rows)

    judul('Perbandingan dengan Daftar Input 181126: khusus per jenis bencana')
    for nama, r in BANDING_KHUSUS:
        kelompok(nama)
        tabel_banding(r, utuh=True)
    kelompok('Tsunami')
    teks('Daftar 181126 belum punya isian tsunami. Aplikasi menanyakan karakteristik, tinggi air laut, rumah terendam, '
         'lahan pertanian, warga terancam, warga yang sudah pindah, dan kampung terputus.')

    judul('Isian aplikasi yang tidak ada di daftar 181126')
    daftar(TAMBAHAN)

    kel = os.path.join(DI, '..', 'keluaran', '04 Landasan Formulir Pelaporan', 'Revisi 2',
                       f'Daftar Input Aplikasi Respon Bencana BNPB {datetime.date.today():%d%m%y}.docx')
    os.makedirs(os.path.dirname(kel), exist_ok=True)
    doc.save(kel)
    print(os.path.abspath(kel))
    print(tot, nu, nk)


if __name__ == '__main__':
    main()
