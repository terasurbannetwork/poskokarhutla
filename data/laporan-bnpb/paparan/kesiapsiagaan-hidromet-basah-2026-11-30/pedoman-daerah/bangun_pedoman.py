# Pedoman Kesiapsiagaan Bencana Hidrometeorologi Basah untuk Pemerintah Daerah (BNPB, 30 Nov 2026).
# Disusun dari paparan Kepala BNPB pada Rakor 30 Nov 2026 (Revisi 24) atas permintaan Mendagri agar bahan
# dibagikan kepada daerah. Gaya: mesin naskah AMMDM (data/kegiatan-bnpb/ammdm-14-251126/sumber/bangun_desain.py).
# Ilustrasi: diagram paparan di skill ppt-konsultan (assets/proyek-hidromet-basah-301126/foto/g-*.png).
# Pakai: py -I bangun_pedoman.py [folder_keluar]   (dua lintasan: nomor halaman daftar isi dari PDF LibreOffice)
import csv, re, shutil, subprocess, sys, tempfile
from pathlib import Path
AKAR = Path(r"D:\Project\Work\BNPB\poskokarhutla")
sys.path.insert(0, str(AKAR / "data/kegiatan-bnpb/ammdm-14-251126/sumber"))
import bangun_desain as BD
from bangun_desain import Naskah, huruf, tanda, tautan, NAVY, ORANYE, TEKS, TEKS2, TEKS3, LEBAR
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER

KELUAR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
NAMA = "Pedoman Kesiapsiagaan Bencana Hidrometeorologi Basah untuk Pemerintah Daerah"
FOTO = Path(r"C:\Users\USER\.claude\skills\ppt-konsultan\bnpb\assets\proyek-hidromet-basah-301126\foto")
DATA = FOTO.parent / "data" / "hb"

# ---------------------------------------------------------------- isi
# tiap bab: (kunci, label, judul, [butir]); butir = ("p", teks) | ("h2", teks) | ("g", berkas, keterangan, sumber)
#            | ("t", kepala, baris, lebar) | ("kutip", teks)
BAB = [
("b1", "BAB 1", "Pendahuluan", [
 ("p", "Puncak musim hujan 2026/2027 diperkirakan BMKG terjadi pada Desember. Pada saat yang sama, peringatan Awas dan Siaga hujan sudah berlaku di banyak wilayah, sedangkan penetapan status siaga darurat di daerah belum merata."),
 ("p", "Pedoman ini disusun dari paparan Kepala BNPB dalam Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah bersama Menteri Dalam Negeri pada 30 November 2026. Menteri Dalam Negeri meminta bahan paparan dibagikan kepada seluruh pemerintah daerah sebagai acuan rapat koordinasi di wilayah masing-masing."),
 ("p", "Isinya mencakup kondisi dan ancaman, cara menetapkan status keadaan darurat bencana, dukungan pusat yang dapat dimohonkan, kesiapan BNPB, dan langkah yang perlu diambil gubernur serta bupati dan wali kota sebelum puncak musim hujan."),
 ("h2", "Cara kerja KRIS"),
 ("p", "Seluruh langkah dalam pedoman ini dijalankan dengan cara kerja KRIS: Kolaborasi, Responsif, Integratif, dan Sinkronisasi. Pusat dan daerah, bersama TNI dan Polri, bekerja sebagai satu tali yang dipilin dari empat untai."),
 ("g", "g-kris.png", "Empat untai KRIS: untai yang dipilin lebih kuat daripada untai yang lepas.", "Prinsip kerja KRIS BNPB"),
]),
("b2", "BAB 2", "Kondisi dan Ancaman", [
 ("h2", "Pola kejadian setahun terakhir"),
 ("p", "Dalam satu tahun terakhir, kejadian hidrometeorologi basah terbanyak tercatat pada Desember 2025, yaitu 375 kejadian. Jumlahnya turun sampai 19 kejadian pada Agustus 2026, lalu naik lagi menjelang musim hujan. Banjir menyumbang 56,9% dari kejadian hidrometeorologi basah."),
 ("g", "g-bulan.png", "Kejadian hidrometeorologi basah per bulan dan delapan provinsi dengan kejadian terbanyak tahun 2026.", "DIBI BNPB, Desember 2025 sampai 23 November 2026; Infografis BNPB, 28 November 2026"),
 ("h2", "Sebaran kejadian dan kelengkapan data"),
 ("p", "Sebanyak 1.253 dari 2.498 kejadian bencana tahun 2026 adalah hidrometeorologi basah. Namun 149 dari 514 kab/kota belum tercatat melaporkan satu pun kejadian hidrometeorologi basah ke DIBI tahun ini, termasuk daerah dengan banjir yang diberitakan media. Laporan daerah yang lengkap dan tepat waktu membuat kebutuhan setiap daerah terbaca utuh saat dukungan pusat diputuskan."),
 ("g", "g-peta.png", "Kejadian bencana per provinsi tahun 2026 dan contoh kejadian yang belum tercatat di DIBI.", "Infografis BNPB, 28 November 2026; DIBI BNPB per 23 November 2026; InaRISK BNPB; media daring"),
 ("h2", "Paparan banjir dan kapasitas daerah"),
 ("p", "Lima provinsi berpaparan banjir tinggi masih berkapasitas di bawah rata-rata, dan 218 kab/kota berkapasitas rendah menurut Indeks Kapasitas Daerah (IKD). Daerah ini menjadi prioritas pendampingan."),
 ("g", "g-matriks.png", "Penduduk terpapar banjir dan Indeks Kapasitas Daerah per provinsi.", "InaRISK BNPB, pemutakhiran 24 November 2026"),
 ("h2", "Status di daerah saat ini"),
 ("p", "Peringatan Awas dan Siaga BMKG berlaku di 8 provinsi, tetapi baru 5 provinsi dan 21 kab/kota yang berstatus siaga darurat hidrometeorologi basah. Lebak dan Sukabumi berperingatan Awas."),
 ("siaga",),
]),
("b3", "BAB 3", "Status Keadaan Darurat Bencana", [
 ("h2", "Tiga tahap status"),
 ("p", "Status keadaan darurat bencana dapat dimulai sejak siaga darurat, tanggap darurat, dan transisi darurat ke pemulihan. Siaga darurat adalah jembatan antara kesiapsiagaan dan tanggap darurat, sehingga dukungan pusat dapat masuk sebelum bencana terjadi."),
 ("g", "g-status.png", "Tahapan status keadaan darurat bencana, pemicu, fokus, dan pejabat yang menetapkan.", "BNPB, Pedoman Penetapan Status Keadaan Darurat Bencana (2016); PP Nomor 21 Tahun 2008, Pasal 23; Juklak BNPB Nomor 3 Tahun 2022"),
 ("p", "Siaga darurat ditetapkan ketika ancaman sudah mengarah pada bencana berdasarkan sistem peringatan dini dan rekomendasi instansi teknis yang berwenang, seperti BMKG atau PVMBG, tetapi kejadiannya belum terjadi. Status ini hanya berlaku untuk ancaman yang perkembangannya dapat dipantau dan tidak mendadak."),
 ("h2", "Langkah menetapkan status"),
 ("t", ("No.", "Langkah", "Waktu"), [
   ("1", ("Rapid assessment situasi dan kebutuhan",), "Paling lambat 1 x 24 jam sesudah informasi diterima"),
   ("2", ("Rapat koordinasi BPBD dan instansi terkait, menghasilkan rekomendasi darurat atau tidak darurat",), "Paling lambat 24 jam sesudah hasil rapid assessment"),
   ("3", ("Keputusan bupati/wali kota tentang status, jenis bencana, wilayah, dan masa berlaku",), "Paling lambat 24 jam sesudah rekomendasi"),
   ("4", ("Perpanjangan dengan keputusan perpanjangan; pernyataan resmi berakhirnya status",), "Sesuai perkembangan situasi"),
 ], (1.0, 10.4, 5.8)),
 ("p", "Masa berlaku awal: kab/kota 7 sampai 14 hari, provinsi 14 hari sampai 1 bulan, nasional 1 sampai 3 bulan. Status naik ke tingkat provinsi bila bupati/wali kota menyatakan tidak mampu, dikuatkan rapid assessment BPBD provinsi; kenaikan ke tingkat nasional mengikuti cara yang sama."),
 ("h2", "Alur permohonan dukungan pusat"),
 ("g", "g-mekanisme.png", "Alur dari laporan ancaman sampai dukungan tiba di daerah.", "Peraturan BNPB Nomor 4 Tahun 2020 tentang Penggunaan Dana Siap Pakai, Pasal 4"),
 ("p", "Surat permohonan bupati/wali kota kepada Kepala BNPB dilampiri enam dokumen pokok:"),
 ("t", ("No.", "Dokumen", "Keterangan"), [
   ("1", ("Keputusan status keadaan darurat",), "Keputusan bupati/wali kota"),
   ("2", ("Keputusan pembentukan posko",), "Pos Komando Penanganan Darurat Bencana"),
   ("3", ("Rencana kegiatan atau operasi",), "Memuat batas waktu penyelesaian kegiatan"),
   ("4", ("Rincian kebutuhan anggaran",), "Rincian biaya yang dimohonkan"),
   ("5", ("Pengkajian kebutuhan",), "Dari instansi atau lembaga teknis berwenang"),
   ("6", ("Laporan ancaman atau kejadian",), "Disampaikan BPBD kepada BNPB paling lambat 3 hari"),
 ], (1.0, 6.6, 9.6)),
 ("p", "Permohonan gubernur melampirkan lima dokumen tanpa laporan ancaman terpisah. Bila status belum ditetapkan, Dana Siap Pakai juga dapat diberikan melalui penetapan Status Keadaan Tertentu oleh Kepala BNPB (Peraturan BNPB Nomor 4 Tahun 2020, Pasal 7)."),
 ("h2", "Dukungan yang dapat dimohonkan"),
 ("g", "g-dukungan.png", "Bentuk dukungan pusat saat siaga darurat dan saat tanggap darurat.", "Peraturan BNPB Nomor 4 Tahun 2020; UU Nomor 24 Tahun 2007, Pasal 50"),
 ("p", "Penetapan status juga menjadi dasar kemudahan akses bagi BNPB dan BPBD, antara lain pengerahan sumber daya dan pengadaan barang dan jasa, serta dasar penggunaan belanja tidak terduga APBD. Tanpa penetapan status yang sah, penggunaan anggaran darurat dapat menjadi temuan pemeriksa."),
 ("h2", "Dukungan sampai pemulihan"),
 ("g", "g-pulalur.png", "Dukungan pusat dari siaga darurat sampai rehabilitasi dan rekonstruksi.", "Perban BNPB 4/2024; Juklak BNPB 9/2024; Kepka BNPB 393/2026"),
 ("p", "Data penerima dengan NIK dan KK yang cocok, dikumpulkan sejak tanggap darurat, mempercepat penyaluran bantuan rumah pada tahap pemulihan."),
]),
("b4", "BAB 4", "Kesiapan dan Dukungan BNPB", [
 ("h2", "Peringatan dini dan kesiapsiagaan"),
 ("g", "g-sirene.png", "Sirene peringatan dini dan penguatan kesiapsiagaan daerah.", "BNPB, bahan kegiatan kesiapsiagaan hidrometeorologi basah, 29 November 2026"),
 ("h2", "Sistem komando dan apel kesiapsiagaan"),
 ("g", "g-komando.png", "Alur peringatan dini sampai penugasan dan aspek yang diperiksa dalam apel kesiapsiagaan.", "BNPB, bahan kegiatan 29 November 2026; Perka BNPB Nomor 3 Tahun 2016"),
 ("h2", "Operasi Modifikasi Cuaca"),
 ("p", "Di Aceh, kejadian bencana turun dari 55 menjadi 27 selama Operasi Modifikasi Cuaca, dengan 23 sorti penerbangan dan 20,4 ton bahan semai. OMC memindahkan curah hujan dari wilayah rawan, dan langkah pencegahan ini lebih hemat dibandingkan penanganan sesudah bencana. Daerah dapat memohon OMC sebagai bagian dari dukungan saat siaga darurat."),
 ("g", "g-omcfoto.png", "Pesawat OMC di Aceh Besar, 26 November 2026, dan pemuatan bahan semai, 28 November 2026.", "BNPB, laporan OMC, 28 November 2026", 9.0),
 ("h2", "Logistik dan peralatan untuk BPBD"),
 ("g", "g-logistik.png", "Logistik dan peralatan pengadaan 2026 untuk BPBD.", "Data logistik BNPB, 29 November 2026"),
 ("p", "Bantuan dikirim ke 542 BPBD provinsi dan kab/kota dari 552 daerah, karena 10 kab/kota belum memiliki BPBD, pada 10 sampai 16 Desember 2026. Rincian per provinsi tercantum pada Lampiran."),
 ("h2", "Stok penyangga BNPB"),
 ("g", "g-stok.png", "Stok penyangga di Gudang BNPB Jatiasih dan Gudang UPT BNPB Sumatera Barat.", "BNPB, buffer stock gudang, 29 November 2026"),
 ("h2", "Hibah rehabilitasi dan rekonstruksi 2026"),
 ("g", "g-hibah.png", "Hibah rehabilitasi dan rekonstruksi 2026 dan tenggat yang harus dipenuhi daerah.", "Laporan RR BNPB per 27 November 2026; Perban BNPB 4/2024"),
 ("h2", "Peran lintas instansi"),
 ("g", "g-peran.png", "Peran kementerian, lembaga, TNI, Polri, dan pemerintah daerah.", "BNPB, bahan kegiatan 29 November 2026; UU Nomor 24 Tahun 2007"),
]),
("b5", "BAB 5", "Arahan dan Langkah Daerah", [
 ("p", "Kepala BNPB menyampaikan delapan arahan kepada gubernur dan bupati/wali kota untuk bertindak sebelum puncak musim hujan."),
 ("g", "g-arahan.png", "Delapan arahan Kepala BNPB kepada kepala daerah.", "Perban BNPB 4/2020 dan 4/2024; Pedoman Penetapan Status Keadaan Darurat (2016); InaRISK BNPB"),
 ("h2", "Tanggapan Menteri Dalam Negeri"),
 ("t", ("No.", "Tanggapan", "Maksud bagi daerah"), [
   ("1", ("Bahan paparan dibagikan",), "Bahan paparan menjadi acuan rapat koordinasi di wilayah masing-masing."),
   ("2", ("Operasi Modifikasi Cuaca",), "OMC mengurangi potensi banjir di darat dan lebih hemat biaya dibandingkan penanganan sesudah bencana."),
   ("3", ("Respons peringatan dini",), "Segera tanggapi peringatan dini BMKG dengan menetapkan status siaga darurat agar bantuan pusat tersalur cepat."),
   ("4", ("Prosedur dan anggaran",), "Anggaran darurat hanya digunakan atas dasar penetapan status siaga darurat yang sah agar tidak menjadi temuan BPK."),
 ], (1.0, 4.4, 11.8)),
 ("h2", "Daftar periksa tindak lanjut daerah"),
 ("t", ("No.", "Langkah", "Batas waktu"), [
   ("1", ("Gelar rapat koordinasi daerah memakai pedoman dan bahan paparan ini",), "Segera"),
   ("2", ("Tetapkan status siaga darurat bila ada peringatan dini dan rekomendasi instansi teknis",), "Paling lambat 24 jam sesudah rapat koordinasi"),
   ("3", ("Bentuk posko dan aktifkan Pusdalops BPBD sepanjang hari",), "Sejak status ditetapkan"),
   ("4", ("Tetapkan jalur evakuasi dan tempat pengungsian di desa rawan",), "Sebelum puncak musim hujan"),
   ("5", ("Gunakan belanja tidak terduga atas dasar keputusan status",), "Sejak status ditetapkan"),
   ("6", ("Laporkan kejadian dan dampak ke BNPB, lalu catat di DIBI",), "Paling lambat 3 hari sejak kejadian"),
   ("7", ("Ajukan dukungan pusat dengan 6 dokumen pokok, termasuk OMC bila diperlukan",), "Sejak status ditetapkan"),
   ("8", ("Terima dan catat logistik serta peralatan BNPB",), "10 sampai 16 Desember 2026"),
   ("9", ("Tuntaskan rencana kontinjensi banjir dan longsor serta gladinya",), "Sebelum puncak musim hujan"),
   ("10", ("Sampaikan permintaan penyaluran hibah rehabilitasi dan rekonstruksi",), "Paling lambat 7 Desember 2026"),
 ], (1.0, 10.4, 5.8)),
 ("kutip", "Tidak ada tanggap darurat yang efektif tanpa kesiapsiagaan yang optimal."),
 ("p", "Pelajaran dari Sumatra akhir 2025: rapat serupa sudah digelar, termasuk di Aceh satu bulan sebelum bencana, tetapi tidak ada daerah yang menetapkan status siaga darurat, sehingga saat bencana terjadi semua terdadak dan tidak siap. Para kepala daerah diminta menindaklanjuti rapat ini dengan menetapkan status siaga darurat begitu ada peringatan dini dan rekomendasi instansi teknis."),
]),
("lp", "LAMPIRAN", "Bantuan Logistik dan Peralatan per Provinsi", [
 ("g", "g-lprov1.png", "Bantuan logistik dan peralatan per provinsi: Sumatra, Jawa, Bali, dan Nusa Tenggara.", "BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026"),
 ("g", "g-lprov2.png", "Bantuan logistik dan peralatan per provinsi: Kalimantan, Sulawesi, Maluku, dan Papua.", "BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026"),
 ("p", "Pada kolom BPBD, angka pertama adalah BPBD provinsi dan angka kedua jumlah BPBD kab/kota penerima. Jumlah per kab/kota mengikuti kelas Indeks Risiko Bencana Indonesia (IRBI). Rincian per kab/kota tersedia di BNPB."),
 ("h2", "Dasar hukum"),
 ("t", ("No.", "Peraturan", "Pokok"), [
   ("1", ("UU Nomor 24 Tahun 2007",), "Penanggulangan bencana; kemudahan akses saat status keadaan darurat (Pasal 50)"),
   ("2", ("PP Nomor 21 Tahun 2008, Pasal 23",), "Penetapan status keadaan darurat oleh Presiden, gubernur, bupati/wali kota"),
   ("3", ("Peraturan BNPB Nomor 4 Tahun 2020",), "Penggunaan Dana Siap Pakai; persyaratan permohonan; Status Keadaan Tertentu"),
   ("4", ("Peraturan BNPB Nomor 4 Tahun 2024",), "Penyelenggaraan hibah rehabilitasi dan rekonstruksi pascabencana"),
   ("5", ("Juklak BNPB Nomor 3 Tahun 2022",), "Pengkajian cepat pada keadaan darurat bencana"),
   ("6", ("Pedoman Penetapan Status Keadaan Darurat Bencana, BNPB 2016",), "Indikator, prosedur, dan masa berlaku status"),
 ], (1.0, 6.8, 9.4)),
]),
]

# ---------------------------------------------------------------- bangun
NO_GB = [0]


def gambar(N, berkas, ket, sumber, lebar=LEBAR):
    NO_GB[0] += 1
    par = N.p(sebelum=4, sesudah=2, rata="c", lanjut=True)
    par.add_run().add_picture(str(FOTO / berkas), width=Cm(lebar))
    q = N.p(sesudah=10, spasi=1.1)
    huruf(q.add_run(f"Gambar {NO_GB[0]}. "), 8.5, True, color=NAVY)
    huruf(q.add_run(ket + " "), 8.5, color=TEKS2)
    huruf(q.add_run("Sumber: " + sumber + "."), 8.5, italic=True, color=TEKS3)


def tabel(N, kepala, baris, lebar):
    N.tabel(kepala, baris, lebar, tengah=(0,), size=9)
    N.p(sesudah=6, size=4)


def siaga(N):
    rows = list(csv.DictReader(open(DATA / "siaga.csv", encoding="utf-8")))
    baris = [(str(i), (r["provinsi"],), r["wilayah"], r["jumlah"] or "provinsi") for i, r in enumerate(rows, 1)]
    N.tabel(("No.", "Provinsi", "Wilayah berstatus siaga darurat", "Jumlah"), baris, (1.0, 4.2, 9.6, 2.4), tengah=(0, 3), size=9)
    q = N.p(sebelum=3, sesudah=10, spasi=1.1)
    huruf(q.add_run("Sumber: Pusdalops BNPB, 29 November 2026. Tabel memuat wilayah yang tertera pada peta status; total menurut Pusdalops 21 kab/kota."), 8.5, italic=True, color=TEKS3)


def kutip(N, teks):
    t = N.d.add_table(rows=1, cols=1); BD.tbl_borders(t, sisi=()); BD.margin_sel(t, atas=200, kiri=320)
    c = t.cell(0, 0); BD.shade(c._element.get_or_add_tcPr(), NAVY)
    par = c.paragraphs[0]; par.alignment = WD_ALIGN_PARAGRAPH.LEFT; par.paragraph_format.space_after = Pt(0)
    huruf(par.add_run("\u201C" + teks + "\u201D"), 15, True, color="FFFFFF")
    BD.tetap(t, [LEBAR])
    N.p(sesudah=6, size=4)


def bangun(hal):
    NO_GB[0] = 0
    N = Naskah("Pedoman Kesiapsiagaan Hidrometeorologi Basah untuk Pemerintah Daerah")
    s = N.d.sections[0]; N.atur_isi(s, mulai_satu=False)
    kop = s.header.tables[0]; BD.tetap(kop, [LEBAR - 6.2, 6.2])
    # judul dan daftar isi
    N.p("PEDOMAN", size=9.5, sesudah=2, bold=True, color=ORANYE)
    N.p("Kesiapsiagaan Bencana Hidrometeorologi Basah untuk Pemerintah Daerah", size=21, sesudah=4, bold=True, color=NAVY, spasi=1.05)
    N.p("Menghadapi Puncak Musim Hujan 2026/2027", size=12, sesudah=4, color=TEKS2)
    N.p("Disusun dari paparan Kepala BNPB, Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han), dalam Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah bersama Menteri Dalam Negeri, Jakarta, 30 November 2026.",
        size=10, sesudah=16, color=TEKS3, rata="j")
    N.p("Daftar Isi", size=14, sesudah=6, bold=True, color=NAVY)
    for kunci, label, judul, _ in BAB:
        par = N.p(sesudah=3, spasi=1.05)
        par.paragraph_format.tab_stops.add_tab_stop(Cm(LEBAR), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        tautan(par, f"{label}  {judul}", kunci, size=10.5, bold=True, color=NAVY)
        tautan(par, "\t", kunci, size=10.5, color=TEKS3)
        tautan(par, str(hal.get(kunci, "")), kunci, size=10.5, bold=True, color=ORANYE)
    for kunci, label, judul, isi in BAB:
        lebar_gb = LEBAR
        if kunci == "lp":   # lampiran tabel per provinsi: halaman mendatar agar angka terbaca
            from docx.enum.section import WD_SECTION, WD_ORIENT
            sec = N.d.add_section(WD_SECTION.NEW_PAGE); sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Cm(29.7), Cm(21)
            N.atur_isi(sec, mulai_satu=False); BD.tetap(sec.header.tables[0], [LEBAR - 6.2, 6.2])
            sec.left_margin = sec.right_margin = Cm(1.9)
            lebar_gb = 25.9
            N.h1(label, judul, kunci, baru=False)
        else:
            N.h1(label, judul, kunci, baru=True)
        for b in isi:
            k = b[0]
            if k == "p": N.p(b[1], rata="j", sesudah=6, color=TEKS)
            elif k == "h2": N.h2(b[1])
            elif k == "g": gambar(N, b[1], b[2], b[3], *(b[4:] or (lebar_gb,)))
            elif k == "t": tabel(N, b[1], b[2], b[3])
            elif k == "siaga": siaga(N)
            elif k == "kutip": kutip(N, b[1])
    return N


def ke_pdf(docx, keluar):
    tmp = Path(tempfile.mkdtemp())
    subprocess.run([BD.SOFFICE, "-env:UserInstallation=file:///" + str(tmp / "lo").replace("\\", "/"), "--headless",
                    "--convert-to", "pdf", "--outdir", str(keluar), str(docx)], check=True, capture_output=True, timeout=300)
    shutil.rmtree(tmp, ignore_errors=True)
    return keluar / (docx.stem + ".pdf")


def halaman(docx):
    import pymupdf
    tmp = Path(tempfile.mkdtemp())
    pdf = pymupdf.open(ke_pdf(docx, tmp))
    teks = [re.sub(r"\s+", " ", pg.get_text()) for pg in pdf]
    hal = {}
    for kunci, label, judul, _ in BAB:
        for i in range(1, len(teks)):
            if f"{label} {judul}" in teks[i]: hal[kunci] = i + 1; break
    n = len(pdf); pdf.close(); shutil.rmtree(tmp, ignore_errors=True)
    return hal, n


jalur = bangun({}).simpan(KELUAR / f"{NAMA}.docx")
hal, n = halaman(jalur)
jalur = bangun(hal).simpan(KELUAR / f"{NAMA}.docx")
pdf = ke_pdf(jalur, KELUAR)
print(jalur); print(pdf, f"({n} halaman)", hal)
