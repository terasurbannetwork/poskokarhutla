#!/usr/bin/env python3
"""Bangun dokumen Word "Perbandingan Fitur InaRISK Personal dan Lapor Bencana BNPB" (1 Des 2026).

Pakai: C:/Python314/python data/laporan-bnpb/kajian/inarisk-lapor-2026-12-01/bangun.py
Keluaran: berkas .docx di folder ini. Logo BNPB kiri dan logo KRIS kanan di kepala halaman (aturan pemilik 9 Nov 2026).
Versi ringkas (Revisi 2): inti, tabel kesenjangan, urutan pengembangan.
"""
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
KELUAR = SINI / "Revisi 2" / "Perbandingan Fitur InaRISK Personal dan Lapor Bencana BNPB.docx"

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
r = kk.add_run("Perbandingan Fitur InaRISK Personal dan Lapor Bencana BNPB, halaman ")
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

def tabel(kepala, isi, lebar, ukuran=9, tengah=()):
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

# ---------- isi ringkas (Revisi 2, pemilik: "kepanjangan", "yang penting2 aja") ----------
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2)
tulis(p, "Perbandingan Fitur InaRISK Personal dan Lapor Bencana BNPB", ukuran=16, warna=NAVY, tebal_semua=True)
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(12)
tulis(p, "Tim Ahli dan Tim Sus IT BNPB, 1 Desember 2026", ukuran=9.5, warna=ABU)

judul("Inti", 1)
para("InaRISK Personal melayani tahap **sebelum bencana** (risiko di lokasi pengguna, peringatan dini, edukasi, survei kesiapsiagaan), sedangkan Lapor Bencana melayani tahap **saat dan sesudah kejadian** (pelaporan, verifikasi, pemantauan). "
     "Oleh karena itu, hampir semua fitur yang belum ada di Lapor Bencana berada di tahap pra-bencana. Empat di antaranya penting dan dapat dibangun dengan mesin yang sudah ada. "
     "Sebaliknya, Lapor Bencana sudah unggul di chatbot yang menuntun laporan, foto bertanda lokasi dan waktu, laporan tanpa sinyal, tombol darurat, kabar selamat dan orang hilang, verifikasi BPBD, serta meja pemantauan Pusdalops.")

judul("Fitur InaRISK Personal yang belum ada di Lapor Bencana", 1)
GAP = [
    ("1", "Risiko di titik lokasi pengguna dan rekomendasi tindakan", "Baru ada tingkat risiko per wilayah, belum per titik GPS.", "Besar"),
    ("2", "Notifikasi gempa bumi, erupsi gunung api, dan gerakan tanah", "Langganan notifikasi baru untuk banjir, tanah longsor, asap, dan angin kencang.", "Besar"),
    ("3", "Lapor Kegiatan yang menaikkan atau menurunkan risiko, misalnya penebangan hutan", "Belum ada. Lapor Bencana hanya menerima laporan kejadian.", "Besar"),
    ("4", "Info gempa terbaru dan perkiraan guncangan (ShakeMap)", "Belum ada. Mesin gempa sudah ada di modul gempa, tetapi belum tersambung.", "Besar"),
    ("5", "Survei kesiapsiagaan keluarga", "Belum ada.", "Sedang"),
    ("6", "Evaluasi Satuan Pendidikan Aman Bencana (SPAB) untuk sekolah", "Belum ada.", "Sedang"),
    ("7", "Notifikasi berita BNPB", "Kabar resmi harian sudah ada di tab Alun-alun, tetapi belum dikirim sebagai notifikasi.", "Sedang"),
    ("8", "Sinkronisasi data ke ACEBS dan Jitupasna", "Belum ada.", "Sedang"),
]
tabel(["No", "Fitur InaRISK Personal", "Kondisi di Lapor Bencana", "Nilai"], GAP, [1.0, 6.4, 7.2, 1.8], tengah=(0, 3))
para("Fitur kecil lain yang belum ada adalah game edukasi, video mitigasi, Lapor Klaster untuk warga, dan layer jalur mudik.")

judul("Usulan urutan pengembangan", 1)
URUT = [
    ("1", "Notifikasi gempa bumi dan erupsi gunung api", "Menambah jenis ancaman di langganan notifikasi yang sudah ada, dengan sumber resmi BMKG dan PVMBG."),
    ("2", "Risiko di titik lokasi pengguna", "Membaca desa dari GPS, lalu menampilkan kelas bahaya desa BNPB dan imbauan dari teks sumber resmi."),
    ("3", "Lapor Kegiatan", "Menambah jenis laporan baru di chatbot yang sama."),
    ("4", "Info gempa terbaru dan perkiraan guncangan", "Menyambungkan mesin di modul gempa ke Lapor Bencana."),
    ("5", "Survei keluarga dan SPAB", "Dikerjakan hanya bila pimpinan memutuskan Lapor Bencana mengambil peran InaRISK Personal, agar tidak ada dua sumber data."),
]
tabel(["Urutan", "Fitur", "Yang dikerjakan"], URUT, [1.6, 5.4, 9.4], tengah=(0,))

p = d.add_paragraph(); p.paragraph_format.space_before = Pt(10)
tulis(p, "Sumber: halaman inaRISK Personal di App Store versi 7.1.3 beserta riwayat versinya, IDN Times, Antara, serta dokumen rancangan dan kode Lapor Bencana. Fitur InaRISK yang hanya muncul di riwayat versi belum dipastikan masih tersedia.", miring=True, ukuran=8.5, warna=ABU)

KELUAR.parent.mkdir(exist_ok=True)
d.save(KELUAR)
print(KELUAR)
