# Naskah paparan Kepala BNPB, Rakor Tingkat Menteri Pengamanan Natal 2026 dan Tahun Baru 2027, 1 Desember 2026.
# Mesin dan gaya = naskah acuan Hidromet Basah 301126 (references/standar-paparan/acuan-hidromet-301126/bangun_naskah.py),
# yang memakai mesin AMMDM (data/kegiatan-bnpb/ammdm-14-251126/sumber/bangun_desain.py); berkas itu hanya diimpor.
# Sumber isi satu-satunya: deck Revisi 3 "Paparan Kepala BNPB Rakor Nataru 011226" (26 halaman).
# ((kurung ganda)) = petunjuk panggung (tidak dibacakan). Kata kunci di KUNCI dicetak tebal navy.
# Pakai: PYTHONUTF8=1 python -I bangun_naskah.py [folder_keluar]
import math, re, shutil, subprocess, sys, tempfile
from pathlib import Path

AKAR = Path(r"D:\Project\Work\BNPB\poskokarhutla")
sys.path.insert(0, str(AKAR / "data/kegiatan-bnpb/ammdm-14-251126/sumber"))
import bangun_desain as BD                     # noqa: E402
from bangun_desain import (Naskah, huruf, shade, p_border, tbl_borders, tetap, margin_sel, tautan,  # noqa: E402
                           NAVY, ORANYE, BIRU, TEKS2, TEKS3, GARIS, LEBAR, SOFFICE, RE_POT)
from docx.enum.section import WD_SECTION       # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement               # noqa: E402
from docx.oxml.ns import qn                     # noqa: E402
from docx.shared import Pt, Cm                  # noqa: E402
from docx.enum.section import WD_ORIENT        # noqa: E402
LEBAR = 29.7 - BD.KIRI - BD.KANAN
BD.LEBAR = LEBAR
KOL1 = 10.8

KELUAR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
NAMA = "Naskah Paparan Kepala BNPB Rakor Nataru 011226"
JUDUL_DOK = "Naskah Paparan Kepala BNPB, Rakor Pengamanan Natal 2026 dan Tahun Baru 2027"
KATA_MENIT = 120
DECK_PDF = Path(r"D:/Project/Work/BNPB/poskokarhutla/data/laporan-bnpb/paparan/rakor-nataru-2026-12-01/Revisi 11/Paparan Kepala BNPB Rakor Nataru 011226.pdf")
SS = Path(__file__).parent / "ss"


def siapkan_ss():
    import pymupdf
    SS.mkdir(exist_ok=True)
    d = pymupdf.open(DECK_PDF)
    for i, pg in enumerate(d, 1):
        pg.get_pixmap(dpi=130).save(str(SS / f"slide-{i:02d}.png"))
    return len(d)

JUMLAH_SLIDE = 27
ACARA = "RAPAT KOORDINASI TINGKAT MENTERI PENGAMANAN NATAL 2026 DAN TAHUN BARU 2027"
SUB = ("Antisipasi dan Kesiapan Penanganan Bencana Selama Nataru 2026/2027, disampaikan dalam Rapat Koordinasi yang dipimpin "
       "Menteri Koordinator Bidang Pembangunan Manusia dan Kebudayaan")
TANGGAL = "Jakarta, 1 Desember 2026"

KUNCI = [
    r"KRIS", r"Kolaborasi", r"Responsif", r"Integratif", r"Sinkronisasi", r"seutas tali",
    r"puncak musim hujan", r"364 kabupaten/kota", r"70 kabupaten/kota", r"365 kecamatan", r"41 dari 60 kabupaten/kota",
    r"868 jiwa", r"178 kejadian hidrometeorologi basah", r"107 kabupaten/kota", r"25 jiwa meninggal dunia", r"7\.856 jiwa mengungsi",
    r"setiap hari", r"65 persen", r"17 lokasi", r"Tindak lanjut segera", r"Tuntaskan sebelum Nataru", r"Pantau dan perbarui",
    r"Perlu verifikasi", r"15 kabupaten/kota", r"25 kabupaten/kota", r"35 kabupaten/kota", r"10 kabupaten/kota",
    r"Dua belas destinasi", r"38 provinsi dan 504 kabupaten/kota", r"10 sampai 16 Desember", r"Bandara Sultan Hasanuddin", r"Bandara Internasional Minangkabau",
    r"5 provinsi dan 21 kabupaten/kota", r"perlu dikonfirmasi", r"penghubung tunggal", r"enam usulan keputusan",
    r"(?<=^)(?:Pertama|Kedua|Ketiga|Keempat|Kelima|Keenam),",
]
BD.RE_KUNCI["id"] = re.compile(
    "(" + "|".join(f"(?<![\\w-]){x}" if not x.startswith("(?<=^)") else "^" + x[6:]
                   for x in sorted(KUNCI, key=len, reverse=True)) + r")(?![\w-])")

SAPA = [
    "Yang terhormat Bapak Menteri Koordinator Bidang Pembangunan Manusia dan Kebudayaan,",
    "Yang terhormat para menteri dan pimpinan kementerian dan lembaga,",
    "Yang terhormat Panglima TNI dan Kepala Kepolisian Negara Republik Indonesia, atau yang mewakili,",
    "Hadirin yang saya hormati,",
]

BAGIAN = [
{"label": "PEMBUKA", "judul": "Salam dan Pengantar", "pendek": "Pembuka", "kunci": "b0",
 "slide": [
  (1, "Sampul", "Salam, sapaan, dan maksud paparan", SAPA + [
   "",
   "Assalamu'alaikum warahmatullahi wabarakatuh, salam sejahtera bagi kita semua, shalom, om swastiastu, namo buddhaya, salam kebajikan.",
   "Puji syukur kita panjatkan ke hadirat Tuhan Yang Maha Esa, karena atas rahmat-Nya kita dapat berkumpul dalam Rapat Koordinasi Pengamanan Natal dan Tahun Baru ini.",
   "Pada kesempatan ini saya menyampaikan antisipasi dan kesiapan penanganan bencana selama Nataru 2026/2027, dengan satu tujuan: melindungi keselamatan warga yang beribadah, bepergian, dan berlibur.",
  ]),
  (2, "Daftar isi", "Empat bagian paparan", [
   "Paparan saya terdiri atas empat bagian: kondisi dan periode Nataru, lokasi prioritas per wilayah, kesiapan dan skenario respons, serta usulan keputusan.",
  ]),
 ]},
{"label": "BAGIAN 01, SLIDE 3 SAMPAI 7", "judul": "Kondisi dan Periode Nataru", "pendek": "Kondisi", "kunci": "b1",
 "slide": [
  (3, "Pembatas bagian 01", "Masuk ke kondisi dan periode Nataru", [
   "((Slide pembatas, pindah ke slide berikutnya.)) Bagian pertama: kondisi dan periode Nataru.",
  ]),
  (4, "Ringkasan dan usulan tindak lanjut", "Lima temuan dan lima usulan tindak lanjut", [
   "Nataru 2026/2027 jatuh tepat pada puncak musim hujan. Ada lima temuan yang saya sampaikan.",
   "Pertama, BMKG memperingatkan curah hujan tinggi pada Desember di 364 kabupaten/kota; 70 kabupaten/kota berlevel Awas di 365 kecamatan.",
   "Kedua, 41 dari 60 kabupaten/kota yang banjir sepekan terakhir belum dilaporkan surut, dan 868 jiwa masih mengungsi.",
   "Ketiga, pada Nataru lalu tercatat 178 kejadian hidrometeorologi basah di 107 kabupaten/kota.",
   "Keempat, kawasan wisata pegunungan dan pantai serta dua bandara berada di kecamatan berlevel Awas.",
   "Kelima, logistik BNPB dikirim ke BPBD pada 10 sampai 16 Desember, sedangkan kesiapan per lokasi perlu dikonfirmasi bersama BPBD.",
   "Dari temuan ini, kami mengusulkan lima tindak lanjut: menyepakati lokasi prioritas, menetapkan status siaga darurat di daerah berperingatan Awas, memeriksa ruas dan lereng koridor wisata, melayani warga yang tertahan dalam perjalanan, dan menyatukan laporan harian posko sampai arus balik.",
  ]),
  (5, "Periode kesiapan dan kegiatan masyarakat", "Enam tahap Nataru dan pekerjaan sebelumnya", [
   "Kami membagi Nataru menjadi enam tahap: persiapan, perjalanan Natal, Natal, libur dan wisata, Tahun Baru, serta arus balik. Setiap tahap punya pekerjaan yang harus selesai lebih dulu.",
   "Jadwal perjalanan dan arus balik mengikuti jadwal Kementerian Perhubungan dan Polri.",
   "Pada Nataru lalu, kejadian tercatat setiap hari, termasuk pada Natal dan malam Tahun Baru. Karena itu pekerjaan antisipasi harus tuntas sebelum perjalanan Natal dimulai.",
  ]),
  (6, "Pelajaran Nataru lalu", "Kejadian 20 Desember 2025 sampai 5 Januari 2026", [
   "Pada Nataru lalu, 178 kejadian hidrometeorologi basah melanda 107 kabupaten/kota; 25 jiwa meninggal dunia dan 7.856 jiwa mengungsi.",
   "Rata-rata sepuluh kejadian terjadi setiap hari. Sekitar 65 persen kejadian ada di Jawa, sejalan dengan arus perjalanan dan wisata terbesar, dan sebagian besar berupa banjir.",
  ]),
  (7, "Peta nasional lokasi prioritas", "Peringatan BMKG dan 17 lokasi awal", [
   "Peta ini menggabungkan peringatan curah hujan BMKG Desember dengan banjir yang belum surut. Merah berarti Awas, oranye Siaga, dan kuning Waspada.",
   "Kami menandai 17 lokasi prioritas awal. Lokasi dipilih bila memenuhi salah satu kriteria: berperingatan Awas atau Siaga di kawasan yang ramai saat Nataru, masih menangani banjir atau pengungsi, atau merupakan pelabuhan dan bandara padat.",
   "Setiap lokasi diberi satu dari empat kategori tindakan, dan kami sertakan kelas risiko dasar IRBI dari InaRISK sebagai pembanding.",
  ]),
 ]},
{"label": "BAGIAN 02, SLIDE 8 SAMPAI 16", "judul": "Lokasi Prioritas per Wilayah", "pendek": "Lokasi Prioritas", "kunci": "b2",
 "slide": [
  (8, "Pembatas bagian 02", "Masuk ke lokasi prioritas per wilayah", [
   "((Slide pembatas.)) Bagian kedua: lokasi prioritas per wilayah.",
  ]),
  (9, "Sumatra", "Awas dan banjir yang belum surut", [
   "Di Sumatra, 15 kabupaten/kota berlevel Awas dan 25 kabupaten/kota masih menangani banjir menjelang Nataru.",
   "Aceh Singkil dan Subulussalam, Tapanuli Tengah, serta Rokan Hilir kami usulkan untuk tindak lanjut segera. Kota Padang dan Padang Pariaman perlu dituntaskan sebelum Nataru karena mencakup Bandara Internasional Minangkabau dan jalan nasional ke Solok dan Bukittinggi.",
  ]),
  (10, "Jawa", "Koridor wisata dan pengungsi Cilacap", [
   "Jawa memiliki 35 kabupaten/kota berlevel Awas, termasuk koridor wisata Puncak dan Dieng yang ramai saat Nataru.",
   "Sukabumi dan Cianjur selatan, serta kawasan Batu, Pacet, dan Prigen perlu pemeriksaan lereng dan jalur sebelum libur. Di Cilacap, 471 jiwa masih mengungsi dan empat titik tanggul jebol perlu ditutup.",
  ]),
  (11, "Bali dan Nusa Tenggara", "Sukasada dan data lapangan Nusa Tenggara", [
   "Sukasada di Buleleng menjadi satu-satunya kecamatan Awas di Bali, dengan Baturiti dan Penebel berlevel Siaga di kawasan wisata Bedugul.",
   "Untuk Nusa Tenggara, kami memerlukan data lapangan BPBD, termasuk untuk lokasi ibadah Natal di Manggarai Raya yang masih dalam transisi pascagempa.",
  ]),
  (12, "Kalimantan", "Kapuas Hulu dan Kalimantan Barat utara", [
   "Kalimantan Barat memiliki 10 kabupaten/kota berlevel Awas, ditambah banjir yang belum surut di Kapuas Hulu dan Sambas. Sebagian warga di Sambas terisolasi.",
   "Di Kalimantan Selatan, Banjar dan Banjarbaru berlevel Siaga, termasuk kecamatan tempat Bandara Syamsudin Noor.",
  ]),
  (13, "Sulawesi", "Maros, Makassar, dan Malino", [
   "Kecamatan Awas di Maros dan Makassar mencakup Bandara Sultan Hasanuddin, dan kecamatan Awas di Gowa mencakup kawasan wisata Malino.",
   "Kepulauan Sangihe berlevel Waspada dan masih dalam pemulihan pascagempa, sehingga jalur evakuasi dan komunikasi cadangan perlu diperiksa.",
  ]),
  (14, "Maluku dan Papua", "Akses laut dan udara", [
   "Wilayah Maluku dan Papua bergantung pada kapal dan pesawat, sehingga memerlukan cadangan logistik sebelum Natal tiba.",
   "Kaimana dan Fakfak berlevel Awas. Untuk wilayah pegunungan dan tepi sungai, kami memerlukan data lokal BPBD tentang potensi isolasi dan dukungan terdekat.",
  ]),
  (15, "Jalur perjalanan dan penyeberangan", "Pelabuhan dan bandara", [
   "Bandara Makassar dan Padang berada di wilayah dengan peringatan hujan tertinggi pada Desember. Hujan lebat dapat menunda dan mengalihkan penerbangan, sehingga ruang tunggu penumpang dan jalur alternatif perlu disiapkan.",
   "Empat pelabuhan penyeberangan utama, yaitu Merak, Bakauheni, Ketapang, dan Gilimanuk, tidak masuk peringatan hujan; gangguan utamanya adalah kepadatan dan cuaca laut harian.",
  ]),
  (16, "Peribadatan dan destinasi wisata", "Destinasi di kecamatan Awas dan Siaga", [
   "Dua belas destinasi wisata pegunungan dan pantai berada di kecamatan berlevel Awas, antara lain Puncak, Dieng, Kota Batu, Tawangmangu, dan Malino.",
   "Pengelola perlu memeriksa lereng, pohon, dan bangunan; menyiapkan jalur evakuasi; dan membatasi kegiatan saat hujan lebat. Lokasi ibadah Natal skala besar kami lengkapi bersama Kementerian Agama dan pemerintah daerah.",
  ]),
 ]},
{"label": "BAGIAN 03, SLIDE 17 SAMPAI 23", "judul": "Kesiapan dan Skenario Respons", "pendek": "Kesiapan", "kunci": "b3",
 "slide": [
  (17, "Pembatas bagian 03", "Masuk ke kesiapan dan skenario respons", [
   "((Slide pembatas.)) Bagian ketiga: kesiapan dan skenario respons.",
  ]),
  (18, "Pekerjaan antisipasi sebelum Nataru", "Tujuh pekerjaan dan tenggat usulan", [
   "Penetapan status dan distribusi logistik sudah berjalan. Status siaga darurat berlaku di 5 provinsi dan 21 kabupaten/kota per 29 November.",
   "Lima pekerjaan lain, yaitu pemeriksaan lereng, perbaikan akses, penyiapan evakuasi, uji komunikasi, dan layanan warga tertahan, perlu ditindaklanjuti lewat laporan BPBD per lokasi, dengan tenggat usulan 18 sampai 20 Desember.",
  ]),
  (19, "Stok penyangga gudang BNPB", "Gudang Jatiasih dan UPT Sumatera Barat", [
   "Stok penyangga di gudang Jatiasih dan UPT Sumatera Barat siap dikirim bila daerah membutuhkan tambahan logistik dan peralatan.",
   "Di Jatiasih tersedia antara lain 53.100 lembar matras, 34.620 lembar selimut, 22.500 paket makanan siap saji, 202 set tenda pengungsi, dan 18 unit mobil rescue. Gudang UPT Sumatera Barat menyimpan antara lain 315 set tenda keluarga, 24 unit perahu, dan 39 unit pompa air.",
   "Stok ini dikirim atas permintaan daerah dan melengkapi bantuan yang dikirim ke BPBD pada 10 sampai 16 Desember.",
  ]),
  (20, "Bantuan per provinsi, Sumatra sampai Nusa Tenggara", "Pengiriman ke wilayah barat", [
   "Setiap BPBD provinsi dan kabupaten/kota menerima logistik dan peralatan. Pengiriman ke wilayah barat, yaitu Sumatra, Jawa, Bali, dan Nusa Tenggara, tuntas pada pertengahan Desember.",
  ]),
  (21, "Bantuan per provinsi, Kalimantan sampai Papua", "Pengiriman ke wilayah timur", [
   "Pengiriman ke Kalimantan, Sulawesi, Maluku, dan Papua dimulai lebih awal, sejak 10 Desember, karena jarak tempuhnya lebih jauh.",
   "Secara keseluruhan, bantuan menjangkau 38 provinsi dan 504 kabupaten/kota, termasuk 66 unit mobil rescue dan 100 unit truk tangki air.",
  ]),
  (22, "Skenario respons dan pemicu tindakan", "Empat skenario, satu alur kerja", [
   "Kami menyiapkan empat skenario: jalan atau jembatan tidak dapat dilalui, lokasi ibadah atau wisata terdampak, perjalanan tertahan, serta wilayah terisolasi atau komunikasi terputus.",
   "Keempatnya memakai satu alur: terima informasi, periksa lapangan, putuskan tindakan, kerahkan dukungan, dan laporkan hasil, dengan rute cadangan bila saluran utama gagal.",
  ]),
  (23, "Hubungan posko dan informasi kepada masyarakat", "Posko daerah sebagai penghubung tunggal", [
   "Posko daerah menjadi penghubung tunggal di setiap lokasi prioritas. BMKG, Kementerian Perhubungan, operator, dan Kementerian PU memberi informasi ke posko, sedangkan Polri, Basarnas, TNI, Kementerian Kesehatan, dan Kementerian Sosial bergerak bersama posko di lapangan.",
   "Laporan naik dari posko kabupaten/kota ke BPBD provinsi, Pusdalops BNPB, lalu ke rapat koordinasi Kemenko PMK bila kebutuhan melebihi kemampuan tingkat di bawahnya.",
  ]),
 ]},
{"label": "BAGIAN 04, SLIDE 24 SAMPAI 27", "judul": "Usulan Keputusan dan Penutup", "pendek": "Keputusan", "kunci": "b4",
 "slide": [
  (24, "Pembatas bagian 04", "Masuk ke usulan keputusan", [
   "((Slide pembatas.)) Bagian keempat: usulan keputusan.",
  ]),
  (25, "Usulan keputusan dan tindak lanjut", "Enam usulan keputusan", [
   "Kami mengajukan enam usulan keputusan untuk disepakati agar pekerjaan antisipasi tuntas sebelum perjalanan Natal dimulai.",
   "Pertama, menyepakati daftar lokasi prioritas yang telah diverifikasi. Kedua, kabupaten/kota berperingatan Awas menetapkan status siaga darurat. Ketiga, memeriksa ruas dan lereng koridor wisata beserta jalur alternatif. Keempat, menyiapkan layanan warga tertahan di pelabuhan, bandara, dan ruas padat. Kelima, menempatkan alat, operator, dan logistik di lokasi prioritas. Keenam, menyatukan laporan harian posko sampai arus balik.",
   "Tenggat pada slide ini adalah usulan dan dapat disesuaikan dengan keputusan rapat serta kewenangan setiap instansi.",
  ]),
  (26, "KRIS dan rope analogy", "Cara kerja bersama", [
   "Sebagai penutup, izinkan saya menyampaikan cara kerja yang kami pegang, yaitu KRIS: Kolaborasi, Responsif, Integratif, dan Sinkronisasi.",
   "Kementerian, lembaga, TNI, Polri, dan pemerintah daerah bekerja untuk satu tujuan. Peringatan dini segera diubah menjadi tindakan di lapangan. Data lokasi dipadukan dengan data posko, dan jadwal setiap instansi diselaraskan selama Nataru.",
   "Kami menggambarkannya sebagai seutas tali: satu untai mudah putus, tetapi empat untai yang dipilin menjadi satu jauh lebih kuat.",
  ]),
  (27, "Penutup", "Terima kasih", [
   "Demikian paparan yang dapat saya sampaikan. Semoga Natal dan Tahun Baru dapat kita lalui dengan aman bagi seluruh masyarakat. Atas perhatian Bapak dan Ibu sekalian, saya ucapkan terima kasih.",
   "Wassalamu'alaikum warahmatullahi wabarakatuh.",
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
    N.p(ACARA, size=9.5, sebelum=120, sesudah=6, bold=True, color=ORANYE)
    N.p("Naskah Paparan Kepala BNPB", size=28, sesudah=10, spasi=1.05, bold=True, color=NAVY)
    N.p(SUB, size=11.5, sesudah=14, color=TEKS2)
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
    huruf(par.add_run(TANGGAL), 10.5, True, color="FFFFFF")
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
    """Dua kolom supaya muat satu halaman landscape: Alur sampai Bagian 02 di kiri, sisanya di kanan."""
    N.p("Daftar Isi", size=20, sesudah=8, bold=True, color=NAVY)
    kol = [[("alur", "Alur Paparan", 1)], []]
    for i, b in enumerate(BAGIAN):
        k = kol[0 if i < 3 else 1]
        k.append((b["kunci"], b["judul"], 1))
        k += [(f"s{s[0]}", judul_slide(s[0], s[1]), 2) for s in b["slide"]]
    t = N.d.add_table(rows=1, cols=2); tbl_borders(t, sisi=()); margin_sel(t, atas=0, kiri=0)
    lebar = (LEBAR - 1.2) / 2
    asli = N.d
    for c, ent in zip(t.rows[0].cells, kol):
        N.d = c
        for ke, teks, tg in ent:
            par = N.p(sesudah=2 if tg == 1 else 0.5, sebelum=6 if tg == 1 else 0, spasi=1.05)
            f = par.paragraph_format; f.tab_stops.add_tab_stop(Cm(lebar - 0.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            if tg == 2: f.left_indent = Cm(0.6)
            kw = dict(size=10.5 if tg == 1 else 9, bold=tg == 1, color=NAVY if tg == 1 else TEKS2)
            tautan(par, teks, ke, **kw)
            tautan(par, "	", ke, size=kw["size"], bold=False, color=TEKS3)
            tautan(par, str(hal.get(ke, "")), ke, size=kw["size"], bold=tg == 1, color=ORANYE)
        if not c.paragraphs[0].text and not c.paragraphs[0].runs:
            c.paragraphs[0]._element.getparent().remove(c.paragraphs[0]._element)
    N.d = asli
    tetap(t, [lebar + 1.2, lebar])


def alur(N, hal):
    N.h1("ALUR", "Alur Paparan", "alur")
    N.p(f"Urutan bicara mengikuti {JUMLAH_SLIDE} slide deck final. Durasi dihitung dari jumlah kata pada tempo "
        f"{KATA_MENIT} kata per menit; total sekitar {round(total_menit())} menit. Kolom Hal. menunjuk halaman naskahnya.",
        size=9, sesudah=4, color=TEKS3)
    baris = []
    for b in BAGIAN:
        for j, s in enumerate(b["slide"]):
            baris.append(((b.get("pendek", b["judul"]),) if j == 0 else ("",), str(s[0]), s[2], durasi(s[3], True), str(hal.get(f"s{s[0]}", ""))))
    t = N.tabel(("Bagian", "Slide", "Pokok yang disampaikan", "Durasi", "Hal."), baris, (4.6, 1.6, 14.6, 2.8, 1.6),
                tengah=(1, 3, 4), gabung=(0,), size=8.5)
    margin_sel(t, atas=8, kiri=100)
    for r in t.rows:
        for c in r.cells:
            for q in c.paragraphs: q.paragraph_format.line_spacing = 1.0
        tp = r._tr.get_or_add_trPr(); e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); tp.append(e)


def bagian(N, b):
    """Satu halaman = satu slide: kepala bagian kecil, judul slide dan durasi sebaris, gambar slide selebar
    mungkin, naskah di bawahnya. Tinggi gambar dihitung dari panjang naskah supaya halaman terisi tanpa tumpah."""
    TINGGI = 21.0 - 2.6 - 2.0                          # tinggi bidang tulis landscape
    for k, (no, judul, pokok, teks) in enumerate(b["slide"]):
        eb = N.p(sesudah=1, lanjut=True)
        eb.paragraph_format.page_break_before = True
        huruf(eb.add_run(b["label"]), 8.5, True, color=ORANYE)
        huruf(eb.add_run(" "), 8.5)
        huruf(eb.add_run(b["judul"]), 8.5, color=TEKS3)
        if k == 0:
            N.nid += 1; BD.tanda(eb, b["kunci"], N.nid)
        h = N.p(sesudah=4, lanjut=True)
        h.paragraph_format.tab_stops.add_tab_stop(Cm(LEBAR), WD_TAB_ALIGNMENT.RIGHT)
        N.tulis(h, judul_slide(no, judul), size=13, bold=True, color=NAVY)
        huruf(h.add_run("	"), 9)
        huruf(h.add_run(f"Slide {no} dari {JUMLAH_SLIDE}, {durasi(teks)}"), 9, color=TEKS3)
        N.nid += 1; BD.tanda(h, f"s{no}", N.nid)
        par = [t for t in teks if t]
        baris = sum(math.ceil(len(BD.isi(t)) / 130) for t in par)
        tinggi_teks = baris * 0.49 + len(par) * 0.22
        img = max(7.5, min(12.6, TINGGI - 1.6 - tinggi_teks - 0.8))
        ss = SS / f"slide-{no:02d}.png"
        if ss.exists():
            q = N.p(sesudah=8, lanjut=True, rata="c")
            q.add_run().add_picture(str(ss), height=Cm(img))
        N.badan(teks, "id")


def lengkap(hal):
    N = Naskah(JUDUL_DOK)
    sampul(N)
    daftar_isi(N, hal)
    alur(N, hal)
    for b in BAGIAN: bagian(N, b)
    for sec in N.d.sections:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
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
            if s in teks[i]:
                kaki = re.search(r"www\.bnpb\.go\.id (\d+)", teks[i])
                hal[ke] = int(kaki.group(1)) if kaki else i; mulai = i; break
    n = len(pdf); pdf.close(); shutil.rmtree(tmp, ignore_errors=True)
    return hal, n


if __name__ == "__main__":
    assert siapkan_ss() == JUMLAH_SLIDE
    KELUAR.mkdir(parents=True, exist_ok=True)
    jalur = KELUAR / f"{NAMA}.docx"
    lengkap({}).simpan(jalur)
    hal, _ = halaman(jalur)
    perlu = 1 + len(BAGIAN) + sum(len(b["slide"]) for b in BAGIAN)
    assert len(hal) == perlu, (perlu, sorted(hal))
    assert sorted(s[0] for b in BAGIAN for s in b["slide"]) == list(range(1, JUMLAH_SLIDE + 1))
    for _ in range(3):                      # nomor terisi bisa menggeser tata letak: hitung ulang sampai tetap
        lengkap(hal).simpan(jalur)
        baru, _n = halaman(jalur)
        if baru == hal: break
        hal = baru
    pdf = ke_pdf(jalur, KELUAR)
    import pymupdf
    n = len(pymupdf.open(pdf))
    print(jalur); print(pdf, f"({n} halaman, sekitar {round(total_menit())} menit, {sum(kata(s[3]) for b in BAGIAN for s in b['slide'])} kata)")
