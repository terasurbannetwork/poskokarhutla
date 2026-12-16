# Naskah paparan Kepala BNPB, Rakor Tingkat Menteri tentang KRESNA, 14 Desember 2026.
# Mesin dan gaya = naskah Nataru 071226 (standar Hidromet 301126, mesin AMMDM); sumber isi: deck Revisi 1 (21 halaman).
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
NAMA = "Naskah Paparan Kepala BNPB Rakor KRESNA 141226"
JUDUL_DOK = "Naskah Paparan Kepala BNPB, Rakor Tingkat Menteri tentang KRESNA"
KATA_MENIT = 120
DECK_PDF = Path(__file__).resolve().parents[1] / "keluaran" / "Paparan Kepala BNPB Rakor KRESNA 141226.pdf"
SS = Path(__file__).parent / "ss"


def siapkan_ss():
    import pymupdf
    SS.mkdir(exist_ok=True)
    d = pymupdf.open(DECK_PDF)
    for i, pg in enumerate(d, 1):
        pg.get_pixmap(dpi=130).save(str(SS / f"slide-{i:02d}.png"))
    return len(d)


JUMLAH_SLIDE = 21
ACARA = "RAPAT KOORDINASI TINGKAT MENTERI/KEPALA LEMBAGA TENTANG KEBIJAKAN RUANG DAN EKOSISTEM SPASIAL NASIONAL"
SUB = ("Risiko Bencana dalam Ekosistem Spasial Nasional: pemanfaatan InaRISK dan Centurisk97 serta rencana Satu Data Bencana, "
       "disampaikan dalam Rapat Koordinasi yang dipimpin Kementerian Koordinator Bidang Infrastruktur dan Pembangunan Kewilayahan")
TANGGAL = "Jakarta, 14 Desember 2026"

KUNCI = [
    r"KRIS", r"Kolaborasi", r"Responsif", r"Integratif", r"Sinkronisasi", r"seutas tali",
    r"lapisan rujukan", r"3\.106 kejadian bencana", r"4\.095 fasilitas pendidikan", r"835 jembatan", r"370 ribu rumah",
    r"109,6 juta jiwa", r"514 kabupaten/kota", r"169 kabupaten/kota", r"8 jenis bencana", r"7\.270 kecamatan",
    r"InaRISK", r"Centurisk97", r"Buku Besar Kejadian", r"satu nomor kejadian", r"59,8 persen", r"1\.779 jiwa meninggal", r"Satu Data Bencana",
    r"single source of truth", r"fit for purpose", r"komponen rujukan", r"lima tindak lanjut",
    r"(?<=^)(?:Pertama|Kedua|Ketiga|Keempat|Kelima),",
]
BD.RE_KUNCI["id"] = re.compile(
    "(" + "|".join(f"(?<![\\w-]){x}" if not x.startswith("(?<=^)") else "^" + x[6:]
                   for x in sorted(KUNCI, key=len, reverse=True)) + r")(?![\w-])")

SAPA = [
    "Yang terhormat Bapak Menteri Koordinator Bidang Infrastruktur dan Pembangunan Kewilayahan, atau yang mewakili,",
    "Yang terhormat para menteri dan pimpinan kementerian dan lembaga,",
    "Hadirin yang saya hormati,",
]

BAGIAN = [
{"label": "PEMBUKA", "judul": "Salam dan Pengantar", "pendek": "Pembuka", "kunci": "b0",
 "slide": [
  (1, "Sampul", "Salam, sapaan, dan maksud paparan", SAPA + [
   "",
   "Assalamu'alaikum warahmatullahi wabarakatuh, salam sejahtera bagi kita semua, shalom, om swastiastu, namo buddhaya, salam kebajikan.",
   "Puji syukur kita panjatkan ke hadirat Tuhan Yang Maha Esa, karena atas rahmat-Nya kita dapat berkumpul dalam Rapat Koordinasi tentang Kebijakan Ruang dan Ekosistem Spasial Nasional ini.",
   "Pada kesempatan ini BNPB menyampaikan satu pesan: risiko bencana perlu menjadi bagian dari peta pembangunan. BNPB membawa dua sistem yang sudah berjalan untuk mendukung KRESNA, yaitu InaRISK dan Centurisk97.",
  ]),
  (2, "Daftar isi", "Empat bagian paparan", [
   "Paparan saya terdiri atas empat bagian: risiko dalam ruang pembangunan, InaRISK dan Centurisk97, prinsip KRESNA dan Satu Data Bencana, serta usulan kepada forum.",
  ]),
 ]},
{"label": "BAGIAN 01, SLIDE 3 SAMPAI 5", "judul": "Risiko dalam Ruang Pembangunan", "pendek": "Risiko", "kunci": "b1",
 "slide": [
  (3, "Pembatas bagian 01", "Masuk ke risiko dalam ruang pembangunan", [
   "((Slide pembatas, pindah ke slide berikutnya.)) Bagian pertama: risiko dalam ruang pembangunan.",
  ]),
  (4, "Ringkasan", "Lima pokok paparan dan angka kunci", [
   "Saya mulai dari ringkasannya. Risiko bencana perlu menjadi lapisan rujukan dalam KRESNA.",
   "Pertama, bencana menimpa ruang yang kita rencanakan bersama: dalam setahun terakhir tercatat 3.106 kejadian bencana.",
   "Kedua, BNPB memiliki dua sistem yang saling melengkapi. InaRISK memetakan risiko untuk perencanaan, sedangkan Centurisk97 memantau, memprakirakan, dan mencatat kejadian.",
   "Ketiga, empat prinsip KRESNA sudah berjalan di sistem data kebencanaan kami. Keempat, Satu Data Bencana menyambungkan data kejadian ke Kebijakan Satu Peta. Kelima, kami mengusulkan agar lapisan risiko bencana menjadi rujukan wajib dalam KRESNA, apa pun bentuk kebijakannya.",
  ]),
  (5, "Kerusakan dan keterpaparan", "Hasil pembangunan yang rusak dan penduduk di zona bahaya", [
   "Dalam dua belas bulan terakhir, 3.106 kejadian bencana merusak 4.095 fasilitas pendidikan, 835 jembatan, dan lebih dari 370 ribu rumah. Kejadian yang sama menyebabkan 1.779 jiwa meninggal.",
   "Di sisi kanan, InaRISK mencatat penduduk di zona bahaya untuk sepuluh jenis bahaya, antara lain 248,4 juta jiwa di zona kekeringan, 131,9 juta jiwa di zona gempa bumi, dan 109,6 juta jiwa di zona banjir. Satu orang dapat tinggal di beberapa zona bahaya sekaligus, sehingga angka ini tidak kami jumlahkan.",
  ]),
 ]},
{"label": "BAGIAN 02, SLIDE 6 SAMPAI 11", "judul": "InaRISK dan Centurisk97", "pendek": "Sistem BNPB", "kunci": "b2",
 "slide": [
  (6, "Pembatas bagian 02", "Masuk ke InaRISK dan Centurisk97", [
   "((Slide pembatas.)) Bagian kedua: dua sistem BNPB.",
  ]),
  (7, "Peran dua sistem", "Prabencana, tanggap darurat, dan pascabencana", [
   "InaRISK melayani perencanaan ruang sebelum bencana. Peta bahaya, kerentanan, kapasitas, dan risikonya dipakai untuk RTRW, KLHS, dan pemilihan lokasi program.",
   "Centurisk97 melayani pantauan saat bencana: pantauan otomatis, prediksi tiga hari per kabupaten/kota, laporan warga dan BPBD, serta rencana operasi lapangan.",
   "Sesudah bencana, setiap kejadian dicatat dalam Buku Besar Kejadian dengan satu nomor. Kejadian yang tercatat kembali memperbarui peta risiko.",
  ]),
  (8, "InaRISK", "Indeks risiko untuk 514 kabupaten/kota", [
   "InaRISK memetakan Indeks Risiko Bencana Indonesia untuk 514 kabupaten/kota sejak 2015. Pada 2025, 169 kabupaten/kota berada di kelas risiko tinggi dan 345 di kelas sedang.",
   "Sebaran kelas risiko berbeda antarpulau. Di Sumatra 50 dari 154 kabupaten/kota berisiko tinggi, di Papua 37 dari 42, sedangkan di Jawa hanya 1 dari 119. Peta risiko inilah yang kami usulkan menjadi tema rujukan dalam Kebijakan Satu Peta.",
  ]),
  (9, "Centurisk97", "Satu peta untuk delapan jenis bencana", [
   "Centurisk97 memantau 8 jenis bencana di 7.270 kecamatan dalam satu peta yang diperbarui otomatis.",
   "Sumbernya antara lain satelit titik panas tiap tiga jam, citra Himawari tiap sepuluh menit, peringatan dini BMKG, status gunung api PVMBG, peta bahaya InaRISK, dan laporan harian Pusdalops. Status resmi lembaga teknis tampil apa adanya dan terpisah dari prakiraan model.",
  ]),
  (10, "Dari peringatan ke dampak", "Penduduk dan fasilitas di area peringatan", [
   "Peringatan tidak berhenti sebagai warna di peta. Prakiraan diubah menjadi level per kabupaten/kota untuk tiga hari ke depan, lalu ditumpuk dengan zona bahaya InaRISK per desa.",
   "Hasilnya adalah daftar penduduk dan fasilitas di area peringatan, sehingga BPBD tahu di mana harus bertindak. Prakiraan yang belum lulus uji terhadap kejadian nyata kami tandai sebagai hipotesis.",
  ]),
  (11, "Laporan warga dan BPBD", "Lima langkah dari laporan ke data resmi", [
   "Warga dan petugas melapor lewat web atau WhatsApp dalam 24 pilihan bahasa. Asisten AI menanyakan isian yang kurang sesuai formulir juklak tanpa mengarang angka.",
   "Lokasi dan foto bergeotag tercatat dengan kode desa Kemendagri. BPBD memeriksa laporan itu, baru kemudian laporan masuk Buku Besar Kejadian dengan nomor tetap.",
  ]),
 ]},
{"label": "BAGIAN 03, SLIDE 12 SAMPAI 15", "judul": "Prinsip KRESNA dan Satu Data Bencana", "pendek": "Satu Data", "kunci": "b3",
 "slide": [
  (12, "Pembatas bagian 03", "Masuk ke prinsip KRESNA dan Satu Data Bencana", [
   "((Slide pembatas.)) Bagian ketiga: prinsip KRESNA dan Satu Data Bencana.",
  ]),
  (13, "Empat prinsip KRESNA", "Prinsip yang sudah berjalan di sistem BNPB", [
   "Empat prinsip KRESNA sudah berjalan di sistem data kebencanaan BNPB dan berpijak pada Peraturan BNPB Nomor 1 Tahun 2023 tentang Satu Data Bencana.",
   "Untuk single source of truth, satu kejadian memiliki satu nomor di semua modul, dengan kode wilayah Kemendagri sampai desa. Untuk akses yang semakin terbuka, data agregat terbuka tanpa kunci, sedangkan data rinci dan data pribadi hanya untuk peran yang berhak.",
   "Untuk akurasi fit for purpose, prakiraan diuji terhadap kejadian nyata setiap hari. Untuk kebutuhan lokasi, kami memantau 7.270 kecamatan dan menghitung penduduk serta fasilitas di area peringatan per desa.",
  ]),
  (14, "Arus data lintas lembaga", "Masuk dari K/L, keluar sebagai lapisan risiko", [
   "BNPB menerima data dari BMKG, Badan Geologi, BIG, Kementerian ATR/BPN, Kemendagri, dan Kementerian PU melalui SPLP dan layanan peta.",
   "Data itu kami olah di InaRISK, Centurisk97, dan DIBI, lalu kami kembalikan sebagai lapisan risiko bagi Geoportal Kebijakan Satu Peta, kementerian dan lembaga, pemerintah daerah, dan masyarakat.",
  ]),
  (15, "Rencana Satu Data Bencana", "Lima komponen dan empat tahap", [
   "Satu Data Bencana dimulai dari satu nomor kejadian. Dalam Buku Besar Kejadian, 59,8 persen kejadian DIBI pada tahun yang tercatat di kedua sumber sudah kami padankan dengan logbook Pusdalops. Dengan satu nomor kejadian, pemadanan data baru berjalan otomatis sejak laporan pertama.",
   "Sesudah satu nomor kejadian, menyusul satu kode wilayah, satu formulir, satu pintu bagi BPBD, dan sambungan ke Kebijakan Satu Peta.",
   "Kami menjalankannya dalam empat tahap: fondasi Buku Besar Kejadian, uji coba di beberapa provinsi, perluasan nasional, dan sambungan layanan data ke Geoportal.",
  ]),
 ]},
{"label": "BAGIAN 04, SLIDE 16 SAMPAI 21", "judul": "Usulan kepada Forum", "pendek": "Usulan", "kunci": "b4",
 "slide": [
  (16, "Pembatas bagian 04", "Masuk ke usulan kepada forum", [
   "((Slide pembatas.)) Bagian keempat: usulan kepada forum.",
  ]),
  (17, "Opsi kebijakan KRESNA", "Syarat dari sisi kebencanaan untuk tiap opsi", [
   "Tiga opsi kebijakan masih dibahas, dan masing-masing memiliki kelebihan. BNPB tidak berpihak pada bentuknya, tetapi pada isinya.",
   "Apa pun opsi yang dipilih, lapisan risiko bencana dari InaRISK dan data kejadian dari Satu Data Bencana perlu menjadi komponen rujukan dalam perencanaan, penempatan, dan pengendalian program pembangunan.",
  ]),
  (18, "Usulan tindak lanjut", "Lima tindak lanjut", [
   "Kami mengusulkan lima tindak lanjut, lengkap dengan penanggung jawab dan usulan waktunya.",
   "Pertama, BNPB masuk kelompok kerja teknis KRESNA untuk tema risiko bencana, mulai Desember ini. Kedua, lapisan bahaya dan risiko InaRISK masuk Geoportal Kebijakan Satu Peta sebagai tema rujukan, bersama BIG pada triwulan pertama 2027. Ketiga, kode wilayah dan nomor kejadian bencana disepakati sebagai kunci data bersama, bersama Kemendagri dan BPS. Keempat, rencana tata ruang dan rencana lokasi program dibagikan ke BNPB melalui SPLP. Kelima, lokasi program strategis diuji silang terhadap zona bahaya sejak penyusunan RKP 2028.",
   "BNPB memohon forum menyepakati lima tindak lanjut ini sebagai bagian rencana kerja KRESNA.",
  ]),
  (19, "Penekanan", "Peta risiko adalah bagian dari peta pembangunan", [
   "((Jeda sejenak.)) Pembangunan yang memperhitungkan risiko bencana melindungi warga dan menjaga hasil pembangunan. Peta risiko bencana adalah bagian dari peta pembangunan.",
  ]),
  (20, "KRIS dan rope analogy", "Cara kerja bersama", [
   "Sebagai penutup, izinkan saya menyampaikan cara kerja yang kami pegang, yaitu KRIS: Kolaborasi, Responsif, Integratif, dan Sinkronisasi.",
   "Semua kementerian, lembaga, dan pemerintah daerah memakai rujukan data yang sama. Data risiko dan kejadian tersedia saat keputusan diambil. Peta risiko ditumpuk dengan peta ruang, dan rencana program diselaraskan dengan zona bahaya.",
   "Kami menggambarkannya sebagai seutas tali: satu untai mudah putus, tetapi empat untai yang dipilin menjadi satu jauh lebih kuat.",
  ]),
  (21, "Penutup", "Terima kasih", [
   "Demikian paparan yang dapat saya sampaikan. BNPB siap bekerja bersama dalam KRESNA. Atas perhatian Bapak dan Ibu sekalian, saya ucapkan terima kasih.",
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
    N.p(ACARA, size=9.5, sebelum=50, sesudah=6, bold=True, color=ORANYE)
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
    q = N.p(sebelum=30, sesudah=0, size=8)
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
