#!/usr/bin/env python3
"""Bangun Laporan Uji End to End Respon Bencana BNPB (18 Des 2026) dari tangkapan Playwright di folder ss."""
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
LOGO_BNPB = AKAR / "public/lapor/lambang-bnpb.png"
LOGO_KRIS = AKAR / "data/laporan-bnpb/generator/sampul/media/kris-logo.png"
KELUAR = SINI / "Revisi 2" / "Laporan Uji End to End Respon Bencana BNPB.docx"
SS = SINI / "ss"

NAVY = RGBColor(0x0B, 0x2A, 0x4A)
ABU = RGBColor(0x55, 0x5F, 0x6B)
HURUF = "Roboto"

d = docx.Document()
sek = d.sections[0]
sek.page_width, sek.page_height = Cm(21), Cm(29.7)
sek.left_margin = sek.right_margin = Cm(2.3)
sek.top_margin, sek.bottom_margin = Cm(2.4), Cm(2.2)

# ---------- gaya ----------
st = d.styles["Normal"]
st.font.name, st.font.size = HURUF, Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), HURUF)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for nama, ukuran, sebelum in (("Heading 1", 15, 16), ("Heading 2", 12, 12)):
    h = d.styles[nama]
    h.font.name, h.font.size, h.font.bold, h.font.color.rgb = HURUF, Pt(ukuran), True, NAVY
    rf = h.element.rPr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), HURUF)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(sebelum), Pt(6)
    h.paragraph_format.keep_with_next = True

# ---------- kepala dan kaki halaman ----------
kp = sek.header
t = kp.add_table(rows=1, cols=2, width=Cm(16.4))
t.alignment = WD_TABLE_ALIGNMENT.CENTER
a, b = t.rows[0].cells
a.width, b.width = Cm(8.2), Cm(8.2)
a.paragraphs[0].add_run().add_picture(str(LOGO_BNPB), height=Cm(1.0))
pb = b.paragraphs[0]
pb.alignment = WD_ALIGN_PARAGRAPH.RIGHT
pb.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.75))
for c in (a, b):
    c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
kp.paragraphs[0].text = ""

def medan(p, kode):
    r = p.add_run()
    for jenis, isi in (("begin", None), (None, kode), ("separate", None), ("end", None)):
        if jenis:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), jenis); r._r.append(e)
            if jenis == "separate":
                tt = OxmlElement("w:t"); tt.text = "1"; r._r.append(tt)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = isi; r._r.append(it)
    return r

kk = sek.footer.paragraphs[0]
kk.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = kk.add_run("Laporan Uji End to End Respon Bencana BNPB, halaman ")
r.font.size, r.font.color.rgb = Pt(8), ABU
medan(kk, "PAGE").font.size = Pt(8)

# ---------- pembantu ----------
_id = [0]

def penanda(p, nama):
    _id[0] += 1
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(_id[0])); s.set(qn("w:name"), nama)
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(_id[0]))
    p._p.insert(1, s); p._p.append(e)

def judul(teks, tingkat=1, kunci=None):
    p = d.add_heading(teks, level=tingkat)
    if kunci:
        penanda(p, kunci)
    return p

def para(teks, rata=True, miring=False, ukuran=None, warna=None):
    p = d.add_paragraph()
    if rata:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    tulis(p, teks, miring=miring, ukuran=ukuran, warna=warna)
    return p

def tulis(p, teks, miring=False, ukuran=None, warna=None, tebal_semua=False):
    """**tebal** didukung di dalam teks."""
    for i, bag in enumerate(teks.split("**")):
        if not bag:
            continue
        r = p.add_run(bag)
        r.bold = tebal_semua or bool(i % 2)
        r.italic = miring
        if ukuran: r.font.size = Pt(ukuran)
        if warna: r.font.color.rgb = warna

def butir(teks, nomor=False):
    p = d.add_paragraph(style="List Number" if nomor else "List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    tulis(p, teks)
    return p

def arsir(sel, warna):
    tc = sel._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), warna)
    tc.append(s)

def ulang_kepala(baris):
    trPr = baris._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)

def tabel(kepala, isi, lebar, ukuran=9, tengah=(), rapat=None):
    t = d.add_table(rows=1, cols=len(kepala))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, k in enumerate(kepala):
        c = t.rows[0].cells[i]
        c.width = Cm(lebar[i]); arsir(c, "0B2A4A")
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        tulis(p, k, ukuran=ukuran, warna=RGBColor(0xFF, 0xFF, 0xFF), tebal_semua=True)
    ulang_kepala(t.rows[0])
    for n, baris in enumerate(isi):
        cells = t.add_row().cells
        for i, v in enumerate(baris):
            c = cells[i]; c.width = Cm(lebar[i])
            if n % 2: arsir(c, "EEF3F8")
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in tengah else WD_ALIGN_PARAGRAPH.LEFT
            tulis(p, v, ukuran=ukuran)
            if rapat is not None: p.paragraph_format.keep_with_next = n < len(isi) - 1 or rapat
        trPr = t.rows[-1]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
    for c in t.rows[0].cells:
        c.paragraphs[0].paragraph_format.keep_with_next = True
    lebar_kolom(t, lebar)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def lebar_kolom(t, lebar):
    """tblGrid dan tblW wajib diisi; tanpa itu LibreOffice membagi kolom sama rata."""
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), lebar):
        gc.set(qn("w:w"), str(int(Cm(w).twips)))
    pr = t._tbl.tblPr
    tw = pr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW"); pr.append(tw)
    tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(int(Cm(sum(lebar)).twips)))
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); pr.append(lay)

def tautan_dalam(p, teks, kunci):
    h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), kunci)
    r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0B2A4A"); rp.append(c)
    r.append(rp); tt = OxmlElement("w:t"); tt.text = teks; tt.set(qn("xml:space"), "preserve"); r.append(tt)
    h.append(r); p._p.append(h)

def gambar(nama, lebar=16.4, keterangan=None):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(SS / f"{nama}.png"), width=Cm(lebar))
    if keterangan:
        k = d.add_paragraph(); k.alignment = WD_ALIGN_PARAGRAPH.CENTER; k.paragraph_format.space_after = Pt(10)
        tulis(k, keterangan, miring=True, ukuran=8.5, warna=ABU)

def dua_gambar(kiri, kanan, lk, lka, keterangan):
    t = d.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for c, (nama, lb) in zip(t.rows[0].cells, ((kiri, lk), (kanan, lka))):
        c.width = Cm(lb + 0.4); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(SS / f"{nama}.png"), width=Cm(lb))
    lebar_kolom(t, [lk + 0.4, lka + 0.4])
    k = d.add_paragraph(); k.alignment = WD_ALIGN_PARAGRAPH.CENTER; k.paragraph_format.space_after = Pt(10)
    tulis(k, keterangan, miring=True, ukuran=8.5, warna=ABU)


def temuan(no, judul_t, prioritas, langkah, terjadi, seharusnya, gbr=None, lebar=15.0, ket=None):
    judul(f"{no}. {judul_t}", 2)
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(3); p.paragraph_format.keep_with_next = True
    tulis(p, f"Prioritas: **{prioritas}**", ukuran=9.5, warna=ABU)
    tabel(["Bagian", "Isi"], [("Langkah uji", langkah), ("Yang terjadi", terjadi), ("Seharusnya", seharusnya)], [3.0, 13.4], ukuran=9, rapat=bool(gbr))
    if gbr:
        if isinstance(gbr, tuple):
            dua_gambar(gbr[0], gbr[1], lebar, lebar, ket)
        else:
            gambar(gbr, lebar, ket)

# ---------- isi ----------
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2)
tulis(p, "Laporan Uji End to End Respon Bencana BNPB", ukuran=16, warna=NAVY, tebal_semua=True)
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(12)
tulis(p, "respon.bnpb.go.id dan respon.bnpb.go.id/desk. Tim Ahli dan Tim Sus IT BNPB, 18 Desember 2026, diperbarui 22 Desember 2026", ukuran=9.5, warna=ABU)

judul("Inti", 1)
para("Kami menguji situs Respon Bencana BNPB di produksi dengan Playwright pada 18 Desember 2026, di layar komputer (1440 piksel) dan layar HP (390 piksel). "
     "Kami membuka 16 alamat publik, menekan tombol dan pilihan di tiap halaman, lalu mencocokkan isi yang muncul dengan janji di halaman lain (tur, Bantuan, Tentang, Kebijakan privasi). "
     "Semua halaman terbuka tanpa galat skrip, dan **pintu masuk meja laporan menolak akses tanpa akun**. "
     "Kami menemukan **18 hal yang perlu diperbaiki**: **3 prioritas tinggi**, **8 sedang**, dan **7 rendah**. Temuan terberat menyangkut isi, bukan tombol yang rusak: data uji tampil di peta publik, saran Info daerah tidak mengikuti ancaman tertinggi, dan alur lapor tidak menyorot 112 ketika pelapor menyatakan ada orang terjebak.")
para("Pada **22 Desember 2026** kami menguji ulang alur Lapor bencana lebih dalam, menindaklanjuti masukan bahwa isian yang diketik di chatbot tidak tampil di tempat lain dan hanya muncul di ringkasan, terutama jawaban yang diketik sendiri. "
     "Kami menjalankan 12 percakapan Sigap (banjir, karhutla, longsor, gempa) dengan jawaban pilihan, isian Lainnya, dan jawaban ketik bebas yang diberi kode unik, lalu mengirim **satu laporan uji dengan izin** dan menelusuri kode itu di ringkasan, PDF, Word, halaman lacak, dan meja laporan dengan akun uji BPBD DKI Jakarta. "
     "Uji ini menambah **12 temuan** (nomor 19 sampai 30): **1 prioritas tinggi**, **7 sedang**, dan **4 rendah**. Temuan nomor 4 dan 5 masih terjadi.")
para("**Masukan itu terbukti di halaman lacak.** PDF, Word, dan meja laporan memuat semua jawaban pelapor, termasuk jawaban ketik dan isian Lainnya. Halaman lacak yang dibuka pelapor hanya memuat jenis, karakteristik, lokasi, waktu, dan jumlah foto, sehingga jawaban lain hanya pernah dilihat pelapor di ringkasan sebelum kirim. "
     "Temuan terberat uji ini: **koreksi yang diketik pelapor tidak mengubah isian**, padahal Sigap meminta pelapor menulis koreksi di kotak pesan.")

judul("Insiden saat uji: satu laporan uji terkirim", 1)
para("Skrip uji kami menekan tombol **Kirim** di ringkasan laporan karena kami salah membaca nama tombolnya. Akibatnya satu laporan uji masuk ke produksi: "
     "tiket **LA-181226-01**, banjir di Desa/Kel. Utan Kayu Utara, Kec. Matraman, Kota Administrasi Jakarta Timur, dikirim 18 Desember 2026 pukul 14.40 WIB oleh pelapor \"Uji Tim IT\" dengan nomor HP palsu +62 812 0000 0000. "
     "Laporan itu memuat jawaban **orang terjebak: ya**, sehingga bisa tampil sebagai laporan mendesak di antrean BPBD Provinsi DKI Jakarta dan Pusdalops.")
butir("Pada 22 Desember 2026 pukul 10.20 WIB kami menandai tiket ini **Tidak dapat ditindaklanjuti** dengan catatan \"Laporan uji coba Tim IT BNPB, bukan kejadian nyata\" lewat akun uji BPBD DKI Jakarta.")
butir("Uji 22 Desember 2026 mengirim satu laporan uji lagi dengan izin, tiket **LA-221226-01**, berawalan \"UJI COBA TIM IT, MOHON DIABAIKAN\". Tiket itu ditutup dengan cara yang sama 9 menit sesudah dikirim.")
butir("Pelapor tidak bisa membatalkan laporan sendiri: halaman lacak tidak punya tombol batal. Kami mencatat ini sebagai bahan pertimbangan, bukan temuan, karena keputusan itu menyangkut aturan layanan.")
butir("Mulai uji berikutnya, skrip berhenti di layar ringkasan dan tidak menekan tombol kirim.")

judul("Cakupan uji", 1)
CAKUP = [
    ("Beranda", "Contoh percakapan dalam empat bahasa, tur singkat 9 langkah, tema gelap, tautan menu dan kaki halaman", "Berjalan, 2 temuan"),
    ("Lapor bencana", "Validasi data pelapor, Tidak setuju, Petugas BPBD, percakapan Sigap sampai ringkasan dan terkirim, halaman lacak", "Berjalan, 6 temuan"),
    ("Lapor darurat dan Orang hilang", "Jalur /emergency, /report?emergency=1, tombol Isi data pelapor", "Berjalan, 1 temuan"),
    ("Info daerah", "Cari kab/kota, kecamatan, desa, kata acak; pakai lokasi; prakiraan 3 hari; nomor BPBD; peringatan ke ponsel", "Berjalan, 4 temuan"),
    ("Situasi terkini", "Saring jenis dan periode, mode Peringatan, klik penanda peta, Ikuti kejadian, Kabar warga, tautan rusak", "Berjalan, 3 temuan"),
    ("Bantuan dan Edukasi siaga", "Cari pertanyaan (ada hasil dan tanpa hasil), 38 jawaban dibaca dan dicocokkan", "Berjalan, 1 temuan"),
    ("Laporan saya", "Tempel nomor tiket, tempel tautan palsu", "Berjalan, pesan galat jelas"),
    ("Bahasa", "Indonesia, English, Jawa, Batak Toba, Papua", "Berjalan, 1 temuan"),
    ("Nomor penting, Tentang, Kebijakan privasi, halaman 404", "Isi dan tautan telepon", "Berjalan"),
    ("Meja laporan /desk", "Pintu masuk, akun salah, isian kosong, akses langsung ke /desk/* dan API tanpa sesi; 22 Desember: daftar, rincian, dokumen, ubah status dengan akun uji BPBD DKI Jakarta", "Pintu aman, 2 temuan"),
    ("Lapor bencana, uji lanjutan 22 Desember", "12 percakapan banjir, karhutla, longsor, gempa; jawaban pilihan, Lainnya, dan ketik bebas; koreksi, kembali, Ubah, Enter; 1 laporan terkirim lalu PDF, Word, dan lacak", "Berjalan, 10 temuan"),
]
tabel(["Bagian", "Yang diuji", "Hasil"], CAKUP, [3.4, 9.2, 3.8], tengah=(2,))

judul("Daftar temuan", 1)
para("Prioritas **Tinggi** bisa menyesatkan warga atau petugas saat bencana; **Sedang** membuat isi tidak konsisten atau tidak sesuai janji; **Rendah** soal kerapian dan kejelasan.")
DAFTAR = [
    ("1", "Laporan berisi data janggal tampil di Situasi terkini publik", "Situasi terkini", "Tinggi"),
    ("2", "Saran Yang perlu disiapkan tidak mengikuti ancaman tertinggi", "Info daerah", "Tinggi"),
    ("3", "Jawaban ada orang terjebak tidak memunculkan ajakan menelepon 112 atau Basarnas", "Lapor bencana", "Tinggi"),
    ("4", "Sigap tidak menanyakan jawaban yang bertentangan dengan cerita pelapor", "Lapor bencana", "Sedang"),
    ("5", "Sigap menambah kalimat dan keterangan yang tidak ditulis pelapor", "Lapor bencana", "Sedang"),
    ("6", "Nama status laporan berbeda di lima tempat", "Beranda, Tentang, Bantuan, lacak, Situasi terkini", "Sedang"),
    ("7", "Teks tur dan jalur darurat tidak sesuai alur sebenarnya", "Tur, Lapor darurat, Orang hilang", "Sedang"),
    ("8", "Label Hipotesis tidak tampil di prakiraan longsor dan asap", "Info daerah", "Sedang"),
    ("9", "Pencarian wilayah membawa kab/kota yang tidak terkait", "Info daerah", "Sedang"),
    ("10", "Kota Bogor menampilkan nomor BPBD provinsi dengan format janggal", "Info daerah", "Sedang"),
    ("11", "Terjemahan belum tuntas dan ragam bahasa Jawa bercampur", "Bahasa", "Sedang"),
    ("12", "Warna legenda peta sama dan penanda bertumpuk tanpa angka", "Situasi terkini", "Rendah"),
    ("13", "Kolom Nomor HP menerima huruf dan pesan galatnya membingungkan", "Lapor bencana", "Rendah"),
    ("14", "Siapa pun bisa mengaku Petugas BPBD dengan isian teks bebas", "Lapor bencana", "Rendah"),
    ("15", "Kartu Turut prihatin muncul sebelum pelapor bercerita", "Lapor bencana", "Rendah"),
    ("16", "Sigap disebut petugas BNPB dan Super Intelligence", "Tur, Sigap, Bantuan, Kebijakan privasi", "Rendah"),
    ("17", "Imbauan gunung api diringkas tanpa sektor arah", "Situasi terkini, mode Peringatan", "Rendah"),
    ("18", "Edukasi siaga tayang dengan catatan belum ditinjau resmi", "Edukasi siaga", "Rendah"),
    ("19", "Halaman lacak tidak memuat jawaban pelapor selain lima isian", "Lacak laporan", "Sedang"),
    ("20", "Jawaban ketik di pertanyaan pilihan diambil sebagian dan pertanyaannya diulang", "Lapor bencana", "Sedang"),
    ("21", "Koreksi yang diketik pelapor tidak mengubah isian", "Lapor bencana", "Tinggi"),
    ("22", "Sigap mengisi kesimpulan sendiri tanpa menunjukkannya kepada pelapor", "Lapor bencana", "Sedang"),
    ("23", "Ubah di ringkasan meninggalkan jawaban yang bertentangan", "Lapor bencana", "Sedang"),
    ("24", "Kata Lainnya ikut tertulis di daftar kebutuhan", "Ringkasan, PDF, Word, meja", "Rendah"),
    ("25", "Tombol Enter di kolom RT dan RW menghapus isian", "Lapor bencana", "Sedang"),
    ("26", "Waktu dalam cerita gempa tidak ditangkap", "Lapor bencana", "Sedang"),
    ("27", "Kotak ketik menutupi isi kartu dan ringkasan", "Lapor bencana", "Rendah"),
    ("28", "Luka ringan langsung diberi label Darurat, nyawa terancam", "Meja laporan", "Sedang"),
    ("29", "Peringatan awasi lereng muncul untuk Jakarta Timur", "Meja laporan", "Rendah"),
    ("30", "Lacak tiket yang ditolak masih menjanjikan pelapor dihubungi", "Lacak laporan", "Rendah"),
]
tabel(["No", "Temuan", "Di mana", "Prioritas"], DAFTAR, [1.0, 8.6, 4.6, 2.2], tengah=(0, 3))

judul("Rincian temuan", 1)

temuan(1, "Laporan berisi data janggal tampil di Situasi terkini publik", "Tinggi",
    "Buka Situasi terkini dengan saringan Semua.",
    "Tiga kejadian tampil, semuanya di Jakarta. Satu kejadian berjenis **Abrasi pantai** di Desa/Kel. Jatipulo, Kec. Pal Merah, Jakarta Barat, padahal Palmerah tidak berbatasan dengan laut. Kartu yang sama menulis **2 hilang** dengan status **Selesai ditangani**. Dua kartu banjir di Utan Kayu Utara tertulis Dampak belum didata. Pola ini mirip laporan uji yang lolos ke tampilan publik. Nama kecamatan juga tertulis Pal Merah, bukan Palmerah.",
    "Laporan uji tidak pernah tampil publik. Petugas memeriksa ulang laporan Jatipulo; kejadian dengan orang hilang tidak ditandai selesai sebelum statusnya jelas. Nama wilayah mengikuti kode Kemendagri.",
    "P-feed", 15.5, "Gambar 1. Situasi terkini, 18 Desember 2026: abrasi pantai di Palmerah dengan 2 hilang dan status selesai.")

temuan(2, "Saran Yang perlu disiapkan tidak mengikuti ancaman tertinggi", "Tinggi",
    "Info daerah, cari Bogor, pilih Kab. Bogor.",
    "Status 3 hari Kab. Bogor **Siaga** dengan ancaman tertinggi **Longsor** di ketiga hari. Bagian Yang perlu disiapkan hanya berisi \"Imbauan masker; sekolah kurangi kegiatan luar ruang\" untuk Jumat dan Sabtu, yaitu saran untuk asap. Tidak ada saran longsor maupun banjir, dan Minggu tidak punya saran sama sekali.",
    "Saran mengikuti ancaman dengan tingkat tertinggi lebih dulu (longsor Siaga), lalu ancaman lain. Hari yang berstatus Waspada ke atas selalu punya saran.",
    "P-info-bogor-saran", 15.5, "Gambar 2. Kab. Bogor berstatus Siaga longsor, tetapi saran hanya soal masker.")

temuan(3, "Jawaban ada orang terjebak tidak memunculkan ajakan menelepon 112 atau Basarnas", "Tinggi",
    "Lapor bencana. Di pertanyaan Orang terjebak pilih Ya, ada yang terlihat atau terdengar.",
    "Sigap langsung pindah ke pertanyaan pertolongan medis, lalu foto, lalu ringkasan. Tidak ada pesan khusus yang meminta pelapor menelepon 112 atau Basarnas 115 sekarang; yang tampil hanya pita umum yang sama sejak awal. Halaman Laporan terkirim juga tidak menyorot nomor darurat. Pilihan Tidak ada, sudah tertangani di pertanyaan medis menggabungkan dua keadaan yang berbeda.",
    "Begitu pelapor menyatakan ada orang terjebak, Sigap menampilkan ajakan menelepon 112 dan 115 yang menonjol, dan laporan otomatis ditandai darurat. Pilihan medis dipisah menjadi Tidak ada dan Sudah tertangani.",
    "K06-alur", 12.5, "Gambar 3. Sesudah jawaban ada orang terjebak, Sigap langsung bertanya soal medis.")

temuan(4, "Sigap tidak menanyakan jawaban yang bertentangan dengan cerita pelapor", "Sedang",
    "Cerita: \"... belum ada korban jiwa ...\". Di pertanyaan Ada korban pilih Ya, ada.",
    "Sigap menerima jawaban itu tanpa bertanya. Ringkasan memuat **Ada korban: Ya, ada** dan **Meninggal: tidak ada** berdampingan tanpa keterangan jenis korban.",
    "Bila pilihan bertentangan dengan cerita, Sigap menanyakan ulang, misalnya \"Tadi Anda menulis belum ada korban jiwa. Siapa yang menjadi korban?\"",
    "P-ringkasan", 7.5, "Gambar 4. Ringkasan laporan uji: ada korban ya, meninggal tidak ada, orang terjebak ya.")

temuan(5, "Sigap menambah kalimat dan keterangan yang tidak ditulis pelapor", "Sedang",
    "Kirim cerita banjir, pilih Karakteristik: Tidak tahu, lalu buka ringkasan.",
    "Kronologi diawali kalimat **\"Genangan merendam permukiman warga.\"** yang tidak ada di cerita, padahal karakteristik dipilih Tidak tahu. Kebutuhan \"perahu karet\" menjadi **\"Perahu karet untuk evakuasi\"**. Halaman Bantuan menjanjikan \"Sigap tidak menebak: yang dicatat hanya yang Anda tulis\".",
    "Kronologi memakai kata-kata pelapor apa adanya. Tambahan dari Sigap, bila perlu, diberi tanda sebagai rangkuman Sigap.",
    "P-tangkap-cerita", 8.5, "Gambar 5. Hasil tangkapan Sigap dari cerita pelapor.")

temuan(6, "Nama status laporan berbeda di lima tempat", "Sedang",
    "Bandingkan beranda, Tentang, Bantuan, halaman terkirim dan lacak, serta Situasi terkini.",
    "Beranda: Diterima, Dilihat, Ditindaklanjuti. Tentang: Diterima, Diperiksa, Ditangani. Bantuan: Diterima, Dilihat, Ditelaah, **Diteruskan**, Ditindaklanjuti, Selesai. Halaman lacak: Diterima, Dilihat, Ditelaah, Ditindaklanjuti, Selesai, tanpa Diteruskan. Situasi terkini: Sedang ditangani, Selesai ditangani.",
    "Satu daftar status di semua halaman. Bila Situasi terkini sengaja diringkas, Bantuan menjelaskan padanannya.")

temuan(7, "Teks tur dan jalur darurat tidak sesuai alur sebenarnya", "Sedang",
    "Jalankan tur 9 langkah, buka Lapor darurat dan Orang hilang.",
    "Tur langkah 2 dan halaman Lapor darurat menulis \"Cukup isi lokasi, jenis kejadian, dan ada korban atau tidak\" dan \"Jalur singkat: lokasi, kejadian, korban, lalu kirim\", tetapi langkah pertama tetap mengisi nama, nomor HP, dan persetujuan. "
    "Tur langkah 4 menulis \"Isi nama, ciri, dan tempat terakhir terlihat\", tetapi tombol Isi data pelapor di Orang hilang membawa ke formulir berjudul **Lapor bencana** dengan enam langkah bencana. "
    "Tur langkah 9 menulis \"Semua laporan yang pernah Anda kirim\", padahal Laporan saya hanya memuat laporan dari perangkat ini.",
    "Teks tur dan jalur darurat menyebut langkah kenalan diri. Formulir dari Orang hilang berjudul Lapor orang hilang. Tur langkah 9 menyebut \"dari perangkat ini\".",
    ("A2-tur-9", "H1-orang-hilang-isi-data"), 7.9, "Gambar 6. Kiri: tur langkah 9. Kanan: tombol Isi data pelapor dari Orang hilang membuka formulir Lapor bencana.")

temuan(8, "Label Hipotesis tidak tampil di prakiraan longsor dan asap", "Sedang",
    "Buka Info daerah Kab. Bogor, lalu baca Bantuan, pertanyaan Bagaimana mendapat peringatan dini di ponsel.",
    "Bantuan menulis \"Peringatan longsor, angin kencang, dan asap berlabel Hipotesis karena belum diuji dengan kejadian nyata\". Kartu Kab. Bogor menampilkan **Longsor Siaga** dan **Asap Waspada** tanpa label itu (lihat Gambar 2).",
    "Tingkat longsor, angin kencang, dan asap di kartu Info daerah membawa label Hipotesis, sesuai janji Bantuan.")

temuan(9, "Pencarian wilayah membawa kab/kota yang tidak terkait", "Sedang",
    "Info daerah, cari Bogor, Cibinong, Palu.",
    "Bogor menampilkan **Blora, Jawa Tengah**. Cibinong menampilkan Bogor (benar) ditambah **Purwakarta** dan **Cianjur**. Palu menampilkan Kota Palu ditambah **Sikka** dan **Agam**. Kab. Bogor tertulis \"Bogor, Jawa Barat\" di daftar, tetapi \"Kab. Bogor\" di halaman hasil.",
    "Hasil hanya wilayah yang cocok namanya atau memuat kecamatan atau desa itu. Bila memakai pencocokan mirip, hasil mirip ditaruh di bawah judul tersendiri. Label Kab. dan Kota seragam.",
    "P-info-cari-bogor", 14.0, "Gambar 7. Cari Bogor memunculkan Blora.")

temuan(10, "Kota Bogor menampilkan nomor BPBD provinsi dengan format janggal", "Sedang",
    "Info daerah, tekan Pakai lokasi saat ini dari titik Kota Bogor.",
    "Lokasi terbaca benar sebagai Kota Bogor. Nomor yang tampil **BPBD Jawa Barat 0821-1242-43629**, bukan BPBD Kota Bogor. Pengelompokan angka 4-4-5 janggal sehingga sulit dibaca atau disalin. Kab. Bogor menampilkan nomor BPBD Kab. Bogor dengan benar.",
    "Kab/kota yang punya BPBD sendiri menampilkan nomornya. Bila belum ada di data, tampil keterangan bahwa yang tertera nomor BPBD provinsi. Nomor provinsi dicek ulang.",
    "P-info-kotabogor-bpbd", 15.5, "Gambar 8. Kota Bogor menampilkan nomor BPBD Jawa Barat.")

temuan(11, "Terjemahan belum tuntas dan ragam bahasa Jawa bercampur", "Sedang",
    "Ganti bahasa ke English, Batak Toba, Jawa, lalu buka beranda dan Info daerah.",
    "English: Info daerah tetap menulis Jumat, 18 Desember, Desember, pukul, Banjir, Longsor, Siaga, Waspada, dan saran \"Imbauan masker\" dalam bahasa Indonesia. "
    "Batak Toba: tombol Lapor darurat tidak diterjemahkan, dan orang hilang ditulis dua cara (Jolma na hilang di menu, jolma na mago di tombol). "
    "Jawa: kalimat krama (Wonten, panjenengan) dan ngoko (Ana korban, wong kejebak, liya-liyané) bercampur di layar yang sama.",
    "Tanggal, hari, tingkat, dan nama ancaman ikut diterjemahkan. Satu istilah satu terjemahan. Ragam Jawa dipilih satu, krama atau ngoko.",
    ("F3-info-english", "F2-bahasa-Batak-Toba"), 7.9, "Gambar 9. Kiri: Info daerah versi English. Kanan: beranda Batak Toba.")

temuan(12, "Warna legenda peta sama dan penanda bertumpuk tanpa angka", "Rendah",
    "Situasi terkini, lihat legenda, klik penanda.",
    "Legenda Banjir dan Gelombang pasang dan abrasi sama-sama biru. Dua kejadian di Utan Kayu Utara tertumpuk menjadi satu penanda tanpa angka, sehingga peta menunjukkan 2 penanda untuk 3 kejadian. Klik penanda menandai titik, tetapi kartu yang sesuai tidak tersorot atau tergulir.",
    "Tiap jenis bencana punya warna atau ikon berbeda di legenda. Penanda bertumpuk menampilkan angka. Klik penanda menyorot kartunya.",
    "C3-feed-klik-penanda", 15.5, "Gambar 10. Peta Situasi terkini sesudah penanda abrasi diklik.")

temuan(13, "Kolom Nomor HP menerima huruf dan pesan galatnya membingungkan", "Rendah",
    "Data pelapor: ketik abc!@#, lalu 19 angka, lalu tekan Setuju.",
    "Kolom menerima huruf, simbol, dan 19 angka; galat baru muncul sesudah dikirim ke server. Pesan galat meminta nomor \"yang diawali 08, 62 atau +62\", padahal kolom sudah berawalan +62 dan contohnya 8xx.",
    "Kolom hanya menerima angka dan membatasi panjang. Pesan galat mengikuti bentuk kolom, misalnya \"Tulis 9 sampai 13 angka sesudah +62, misalnya 812 3456 7890\".",
    "G3-lapor-hp-salah", 12.5, "Gambar 11. Galat nama dan nomor HP.")

temuan(14, "Siapa pun bisa mengaku Petugas BPBD dengan isian teks bebas", "Rendah",
    "Data pelapor: pilih Petugas BPBD.",
    "Muncul kolom BPBD dan Jabatan berupa teks bebas tanpa daftar pilihan, dengan contoh \"Kabupaten Contoh\". Tidak ada pemeriksaan apakah pelapor benar petugas.",
    "BPBD dipilih dari daftar kab/kota. Meja laporan menandai peran ini sebagai pengakuan pelapor sampai diperiksa.",
    "G5-lapor-petugas-bpbd", 12.5, "Gambar 12. Isian Petugas BPBD.")

temuan(15, "Kartu Turut prihatin muncul sebelum pelapor bercerita", "Rendah",
    "Selesaikan data pelapor, lihat layar pertama percakapan.",
    "Kartu samping \"Turut prihatin. Utamakan keselamatan...\" sudah tampil sebelum pelapor menulis apa pun. Sesudah pelapor bercerita, Sigap mengucapkan belasungkawa lagi.",
    "Ucapan simpati muncul sekali, sesudah pelapor bercerita.",
    "J1-sigap-awal", 12.5, "Gambar 13. Layar pertama percakapan Sigap.")

temuan(16, "Sigap disebut petugas BNPB dan Super Intelligence", "Rendah",
    "Jalankan tur, mulai percakapan, baca Bantuan dan Kebijakan privasi.",
    "Tur langkah 1 menulis \"Saya Sigap, **petugas BNPB**\". Percakapan, Bantuan, dan Kebijakan privasi menyebut Sigap \"asisten **SI (Super Intelligence)**\". Pelapor bisa mengira berbicara dengan manusia, dan istilah Super Intelligence melebihkan kemampuan.",
    "Sigap disebut asisten otomatis atau asisten AI BNPB, dan sejak awal jelas bahwa pesan dibaca mesin sebelum petugas.",
    "A2-tur-1", 12.5, "Gambar 14. Tur langkah 1.")

temuan(17, "Imbauan gunung api diringkas tanpa sektor arah", "Rendah",
    "Situasi terkini, mode Peringatan, bagian Status gunung api.",
    "Merapi tertulis \"Jauhi radius 3 km dari kawah\" dan Semeru \"Jauhi radius 5 km\", tanpa sektor arah yang biasanya ada di rekomendasi PVMBG untuk gunung berstatus Siaga. Gunung Awu hanya \"Ikuti imbauan petugas setempat\".",
    "Imbauan diambil utuh dari laporan MAGMA terbaru, termasuk jarak per sektor, atau diberi tautan dengan keterangan bahwa isinya ringkasan.")

temuan(18, "Edukasi siaga tayang dengan catatan belum ditinjau resmi", "Rendah",
    "Buka Edukasi siaga.",
    "Halaman publik menulis \"Teks ini disusun dari sumber resmi dan menunggu tinjauan resmi BNPB\".",
    "Isi ditinjau dan disahkan BNPB sebelum tayang, atau catatan ini diganti rujukan sumbernya.")

temuan(19, "Halaman lacak tidak memuat jawaban pelapor selain lima isian", "Sedang",
    "Kirim laporan uji LA-221226-01 berisi RT dan RW, 2 orang luka, tinggi air, kebutuhan dengan isian Lainnya, dan kronologi. Buka tautan lacak.",
    "Halaman lacak hanya memuat jenis, karakteristik, lokasi, waktu kejadian, waktu dilaporkan, dan jumlah foto. Data yang dikirim server ke halaman itu juga hanya memuat isian tersebut. "
    "RT dan RW, korban, orang terjebak, pertolongan medis, tinggi air, kebutuhan, dan kronologi tidak tampil, padahal semuanya ada di PDF, Word, dan meja laporan. Pelapor hanya melihat jawabannya di ringkasan sebelum kirim, sesuai masukan penguji.",
    "Halaman lacak memuat isian yang sama dengan ringkasan, atau menautkan PDF laporan, tanpa nama dan nomor pelapor.",
    "R-lacak", 13.5, "Gambar 15. Halaman lacak LA-221226-01 hanya memuat enam baris kejadian.")

temuan(20, "Jawaban ketik di pertanyaan pilihan diambil sebagian dan pertanyaannya diulang", "Sedang",
    "Di pertanyaan Orang terjebak, ketik \"butuh perahu karet dua unit dan obat-obatan\" alih-alih memilih tombol.",
    "Sigap mengisi Kebutuhan mendesak dengan Obat dan layanan kesehatan serta Perahu karet untuk evakuasi, membuang jumlah **dua unit**, lalu mengulang pertanyaan Orang terjebak. Sisa kalimat hanya ditempel ke kronologi, sehingga keterangan itu hanya tampil sebagai kalimat di ringkasan.",
    "Bila jawaban ketik tidak menjawab pertanyaan yang sedang ditanya, Sigap mengatakannya dan menunjukkan isian apa saja yang ia ambil dari kalimat itu, termasuk jumlah.",
    "R-ketik-diulang", 12.5, "Gambar 16. Jawaban ketik dipakai untuk isian Kebutuhan, lalu pertanyaan Orang terjebak muncul lagi.")

temuan(21, "Koreksi yang diketik pelapor tidak mengubah isian", "Tinggi",
    "Di kartu Ini yang saya tangkap dari cerita Anda, ketik \"koreksi: airnya sepinggang, kejadiannya jam 8 pagi bukan jam 6\".",
    "Sigap menjawab \"Cerita Anda sudah kami simpan\" lalu menampilkan kartu yang sama dengan nilai lama. Ringkasan tetap memuat **Tinggi air: Selutut** dan **Waktu kejadian: pukul 06.00 WIB**; kalimat koreksi hanya ditempel di akhir kronologi. "
    "Hasil sama saat koreksi diketik di kartu Jenis bencana. Padahal Sigap sendiri menulis \"Kalau ada yang kurang tepat, tulis saja koreksinya di kotak pesan\". Petugas menerima angka yang sudah dikoreksi pelapor sebagai angka resmi laporan.",
    "Koreksi mengubah isian yang disebut, lalu Sigap menampilkan nilai baru untuk dikonfirmasi. Bila Sigap tidak bisa memprosesnya, ia meminta pelapor memakai tombol Ubah.",
    "R-koreksi", 12.5, "Gambar 17. Ringkasan sesudah koreksi: tinggi air dan jam tetap nilai lama, koreksi hanya ada di kronologi.")

temuan(22, "Sigap mengisi kesimpulan sendiri tanpa menunjukkannya kepada pelapor", "Sedang",
    "Laporan karhutla. Di pertanyaan Ada korban, ketik \"ada dua warga lansia sesak napas\".",
    "Ringkasan memuat **Butuh pertolongan medis: Banyak warga mendadak sakit**, padahal pelapor menyebut dua orang. Ringkasan juga memuat **Kelompok rentan: Lansia** dan **Keadaan sekarang: Masih berlangsung atau membesar**, padahal kedua pertanyaan itu tidak pernah ditanyakan dan tidak ditampilkan di percakapan sebagai hasil tangkapan.",
    "Setiap isian yang Sigap simpulkan dari kalimat pelapor ditampilkan di percakapan sebagai hasil tangkapan untuk dibenarkan, dan tidak melebihkan jumlah.")

temuan(23, "Ubah di ringkasan meninggalkan jawaban yang bertentangan", "Sedang",
    "Jawab Ada korban: Ya, Orang terjebak: Ya, Pertolongan medis: Ada luka berat. Di ringkasan tekan Ubah pada Korban dan pilih Tidak ada.",
    "Ringkasan baru memuat **Ada korban: tidak ada** bersama **Orang terjebak: Ya, ada yang terlihat atau terdengar** dan **Butuh pertolongan medis: Ada luka berat**. Sigap tidak menanyakan ulang jawaban yang bergantung pada pertanyaan korban.",
    "Mengubah jawaban yang menjadi syarat pertanyaan lain membuat Sigap menanyakan ulang pertanyaan turunannya, atau menghapusnya.",
    "R-ubah", 12.5, "Gambar 18. Ringkasan sesudah Korban diubah menjadi Tidak ada. Baris Orang terjebak tertutup kotak ketik (temuan 27).")

temuan(24, "Kata Lainnya ikut tertulis di daftar kebutuhan", "Rendah",
    "Di Kebutuhan mendesak pilih Makanan siap saji dan Lainnya, lalu tulis genset tiga unit.",
    "Ringkasan, PDF, Word, dan meja laporan menulis **\"Makanan siap saji, Lainnya, dan genset tiga unit\"**. Isian ketik itu sendiri tampil utuh di semua tempat.",
    "Kata Lainnya diganti isian pelapor: \"Makanan siap saji dan genset tiga unit\".")

temuan(25, "Tombol Enter di kolom RT dan RW menghapus isian", "Sedang",
    "Di kartu RT dan RW isi RT 3 dan RW 7, lalu tekan Enter (di HP: tombol Kirim atau Go di papan ketik).",
    "Ringkasan memuat **RT dan RW: tidak tahu**. Enter menjalankan tombol pertama di formulir, yaitu Tidak tahu, bukan Simpan jawaban. Dengan menekan Simpan jawaban, RT dan RW tersimpan benar.",
    "Enter di kolom isian menjalankan Simpan jawaban.",
    "R-rtrw", 12.5, "Gambar 19. RT 3 dan RW 7 sudah diisi, ringkasan menulis tidak tahu.")

temuan(26, "Waktu dalam cerita gempa tidak ditangkap", "Sedang",
    "Cerita: \"Gempa terasa kuat di Desa Cijeruk Bogor jam 10 pagi tadi, dinding rumah retak\".",
    "Kartu hasil tangkapan memuat cerita, reaksi warga, dan tingkat guncangan, tetapi tanpa waktu. Sigap lalu menanyakan Waktu kejadian dengan tanggal dan jam kosong. Pada cerita banjir dengan kalimat \"tadi pagi jam 6\", waktu tertangkap benar.",
    "Waktu dalam cerita ditangkap untuk semua jenis bencana dan mengisi kartu Waktu kejadian lebih dulu.",
    "R-gempa-waktu", 12.5, "Gambar 20. Kartu Waktu kejadian kosong padahal cerita menyebut jam 10 pagi tadi.")

temuan(27, "Kotak ketik menutupi isi kartu dan ringkasan", "Rendah",
    "Buka percakapan di layar komputer 1440 piksel, cari lokasi, lalu buka ringkasan.",
    "Kotak Tulis jawaban Anda menempel di bawah layar dan menutupi isi kartu. Hasil pencarian desa tidak bisa diklik sampai halaman digulir, dan baris Penyelamatan dan medis di ringkasan tertutup (lihat Gambar 18).",
    "Kartu dan ringkasan diberi ruang di bawah setinggi kotak ketik, sehingga tidak ada isi yang tertutup.",
    "R-kotak-ketik", 12.5, "Gambar 21. Kotak ketik menutupi keterangan di kartu Lokasi kejadian.")

temuan(28, "Luka ringan langsung diberi label Darurat, nyawa terancam", "Sedang",
    "Laporan LA-221226-01: 2 orang luka ringan, Orang terjebak: Tidak ada, Pertolongan medis: Tidak ada, sudah tertangani. Buka meja laporan.",
    "Daftar meja menampilkan **Nyawa terancam** dan label **Darurat**. Rincian menulis \"Pelapor menyebut nyawa terancam: ada yang terjebak, tertimbun, hilang, luka, atau meninggal\". Luka ringan yang sudah tertangani masuk kelompok yang sama dengan orang terjebak, sehingga antrean darurat BPBD bisa penuh oleh laporan yang tidak mendesak.",
    "Label darurat mengikuti jawaban orang terjebak, butuh pertolongan medis, hilang, atau meninggal. Luka yang sudah tertangani tidak membuat laporan darurat.",
    "R-meja-darurat", 15.0, "Gambar 22. Meja laporan: LA-221226-01 berlabel Darurat walau korban hanya luka ringan.")

temuan(29, "Peringatan awasi lereng muncul untuk Jakarta Timur", "Rendah",
    "Buka rincian LA-221226-01 di meja laporan.",
    "Bagian atas rincian menulis \"Sesudah banjir, longsor di kabupaten yang sama tercatat dua kali lebih sering selama 3 hari. Awasi lereng sampai 25 Desember 2026\" untuk Kota Administrasi Jakarta Timur yang wilayahnya datar (lihat Gambar 22).",
    "Peringatan longsor sesudah banjir hanya tampil di kab/kota yang punya catatan longsor atau wilayah berlereng.")

temuan(30, "Lacak tiket yang ditolak masih menjanjikan pelapor dihubungi", "Rendah",
    "Tandai LA-221226-01 Tidak dapat ditindaklanjuti, lalu buka tautan lacak.",
    "Alasan petugas tampil dengan benar, tetapi di bawahnya tetap tertulis \"Petugas akan menghubungi pelapor bila perlu keterangan tambahan\" (lihat Gambar 15).",
    "Sesudah tiket ditolak atau selesai, kalimat itu diganti, misalnya \"Tiket ini sudah ditutup. Buat laporan baru bila ada kejadian lain\".")

judul("Temuan lama yang masih terjadi", 1)
butir("**Temuan 4.** Cerita karhutla menyebut \"kebakaran lahan gambut\", tetapi pilihan Karakteristik Kebakaran hutan diterima tanpa pertanyaan.")
butir("**Temuan 5.** Sigap masih menambah kalimat di depan kronologi, misalnya \"Material longsor menimpa rumah warga, menimbun warga.\" dan \"Terjadi kebakaran di lahan gambut. Api mengancam kebun atau lahan warga.\"")

judul("Yang sudah berjalan baik", 1)
BAIK = [
    ("Semua halaman", "16 alamat terbuka dengan status 200 tanpa galat skrip; tidak ada geser ke samping di layar HP. Alamat salah memberi halaman 404 yang jelas."),
    ("Meja laporan", "Semua alamat /desk/* meminta masuk, API meja menjawab 401 tanpa sesi, dan kata sandi salah dijawab dengan pesan umum tanpa membocorkan apakah email terdaftar."),
    ("Data pelapor", "Pesan galat nama dan nomor jelas; nomor HP tidak hilang saat nama ditolak; Tidak setuju meminta konfirmasi dan menyatakan data tidak disimpan."),
    ("Sigap", "Menangkap jenis, waktu (tadi pagi jam 6 menjadi 06.00 WIB), tinggi air, jumlah rumah yang ditulis dengan huruf, dan kebutuhan dari satu kalimat; langsung mengusulkan desa yang disebut."),
    ("Laporan terkirim", "Nomor tiket, tautan lacak, kode QR, PDF, Word, nomor BPBD, dan fasilitas terdekat dengan jarak dan rute tampil."),
    ("Laporan saya", "Nomor tiket yang ditempel ditolak dengan alasan privasi yang jelas."),
    ("Info daerah", "Lokasi Kota Bogor terbaca benar; kata acak memberi pesan tidak ditemukan; peringatan ke ponsel menampilkan pilihan kecamatan, jenis, dan tingkat setelah izin notifikasi diberikan."),
    ("Situasi terkini", "Saringan jenis dan periode bekerja; Ikuti kejadian menyimpan pilihan; tautan kejadian yang tidak ada memberi pesan yang jelas."),
    ("Bantuan", "Pencarian foto menemukan 4 pertanyaan yang relevan; kata tanpa hasil memberi pesan dan tombol telepon."),
    ("Angka yang diketik", "\"ada 2 orang meninggal, 1 hilang, dan 5 luka-luka\" tercatat sebagai Meninggal 2, Hilang 1, Luka-luka 5; angka dalam cerita longsor (2 meninggal, 2 rumah tertimbun) juga tertangkap."),
    ("Perintah kembali", "Mengetik kembali membatalkan jawaban terakhir dan pertanyaan sebelumnya muncul lagi dengan benar."),
    ("PDF, Word, dan meja", "Ketiganya memuat semua jawaban pelapor, termasuk jawaban ketik dan isian Lainnya, lengkap dengan asal tiap isian (dipilih pelapor atau dari kata pelapor). Nama dan nomor pelapor tidak dimuat."),
    ("Tutup tiket", "Status Tidak dapat ditindaklanjuti wajib bercatatan, tercatat di riwayat tiket, dan alasannya tampil di halaman lacak."),
]
tabel(["Bagian", "Hasil"], BAIK, [3.4, 13.0])

judul("Yang belum diuji", 1)
butir("Ambil laporan, pengecekan lapangan, balas pelapor, berkas data lanjutan, dan peta di meja laporan, karena menyentuh antrean produksi.")
butir("Unggah foto dan video dari kamera, Tambah kabar sesudah laporan terkirim, laporan tanpa sinyal, dan aplikasi Android serta iPhone.")
butir("Kiriman notifikasi peringatan ke HP sungguhan.")
p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8)
tulis(p, "Uji memakai Chromium lewat Playwright di Windows. Semua tangkapan layar ada di folder ss bersama laporan ini.", miring=True, ukuran=8.5, warna=ABU)

d.save(KELUAR)
print(KELUAR)
