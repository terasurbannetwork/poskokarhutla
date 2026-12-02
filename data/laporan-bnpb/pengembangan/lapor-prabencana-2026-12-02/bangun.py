#!/usr/bin/env python3
"""Bangun "Laporan Pengembangan Lapor Bencana Tahap Pra-bencana" (2 Des 2026), Word berisi tangkapan layar dari ss.mjs.

Pakai: node ss.mjs (tangkapan), lalu C:/Python314/python bangun.py. Logo BNPB kiri dan KRIS kanan di kepala halaman.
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
KELUAR = SINI / "Laporan Pengembangan Lapor Bencana Tahap Pra-bencana.docx"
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
r = kk.add_run("Laporan Pengembangan Lapor Bencana Tahap Pra-bencana, halaman ")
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

# ---------- isi ----------
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(2)
tulis(p, "Laporan Pengembangan Lapor Bencana Tahap Pra-bencana", ukuran=16, warna=NAVY, tebal_semua=True)
p = d.add_paragraph(); p.paragraph_format.space_after = Pt(12)
tulis(p, "Tim Ahli dan Tim Sus IT BNPB, 2 Desember 2026", ukuran=9.5, warna=ABU)

judul("Inti", 1)
para("Empat kesenjangan besar Lapor Bencana terhadap InaRISK Personal, ditambah notifikasi kabar resmi BNPB, **sudah dibangun dan berjalan di server tinjau lokal**. "
     "Semua memakai mesin yang sudah ada di sistem (pencari desa, kelas bahaya desa BNPB, IRBI, katalog gempa BMKG, level gunung api PVMBG, pengirim notifikasi, chatbot laporan), tanpa salinan mesin kedua. "
     "Fitur ini **belum terbit ke produksi**: dua migrasi basis data dan beberapa keputusan masih menunggu (lihat bagian Yang belum dan prioritasnya).")

FITUR = [
    ("1", "Risiko di lokasi saya", "Kartu di beranda: desa dari GPS atau pencarian nama desa, enam kelas bahaya desa BNPB, risiko kab/kota IRBI, gunung api terdekat dalam 50 km. Lokasi GPS tidak disimpan.", "Selesai"),
    ("2", "Notifikasi gempa, tsunami, dan erupsi", "Langganan peringatan mendapat bagian Kabar resmi. Penerima dihitung dari titik tengah kecamatan; teks diteruskan apa adanya dari BMKG dan PVMBG.", "Selesai, menunggu migrasi"),
    ("3", "Lapor kegiatan", "Jenis laporan baru di chatbot: kegiatan yang menaikkan atau menurunkan risiko. Nomor KG, hanya dibaca petugas, masuk meja Pusdalops dan bisa diteruskan ke BPBD.", "Selesai, menunggu migrasi"),
    ("4", "Gempa terbaru dan perkiraan guncangan", "Kartu gempa BMKG di beranda dengan perkiraan skala MMI di desa pengguna, berlabel hipotesis.", "Selesai"),
    ("5", "Notifikasi kabar resmi harian", "Kejadian baru dari Laporan Harian BNPB dikirim ke pelanggan kab/kota terkait, paling banyak satu per hari.", "Selesai, menunggu migrasi"),
]
tabel(["No", "Fitur", "Yang dibangun", "Status"], FITUR, [1.0, 3.6, 8.8, 3.0], tengah=(0, 3))

judul("Yang belum dan prioritasnya", 1)
para("Prioritas **Tinggi** harus beres sebelum fitur terbit ke produksi; **Sedang** sebaiknya beres di putaran berikutnya; **Rendah** bisa menyusul tanpa menahan terbit.")
BELUM = [
    ("1", "Menerapkan migrasi D1 produksi 0196 (langganan kabar resmi) dan 0197 (Lapor kegiatan). Tanpa ini notifikasi resmi dan Lapor kegiatan tertutup otomatis.", "Tinggi", "Pemilik"),
    ("2", "Memasang kunci VAPID warga dan menguji kiriman notifikasi di HP sungguhan dengan mode uji.", "Tinggi", "Pemilik dan tim IT"),
    ("3", "Daftar kategori kegiatan resmi InaRISK (Q7). Sementara hanya Lainnya; tidak ada kategori karangan.", "Sedang", "Pemilik"),
    ("4", "Meninjau sumber butir Yang bisa disiapkan di kartu risiko (Q13); sampai itu bagian ini dimatikan.", "Sedang", "Pemilik"),
    ("5", "Pembersih retensi laporan kegiatan, mengikuti aturan retensi laporan warga.", "Sedang", "Tim IT"),
    ("6", "Memeriksa kelengkapan terjemahan bahasa Inggris untuk teks Lapor kegiatan di mesin yang punya paket acorn.", "Sedang", "Tim IT"),
    ("7", "Menyelesaikan uji lengkap uji:warga di mesin yang tidak macet, dan memperbaiki uji lama yang gagal di Windows (folder rumah, jalur ganda).", "Sedang", "Tim IT"),
    ("8", "BPBD tetap bisa melihat laporan kegiatan yang ia tandai tidak valid; laporan tanpa wilayah tetap sampai ke BPBD yang tepat.", "Rendah", "Tim IT"),
    ("9", "Mengecek beban CPU cron menit 33 (kabar resmi harian) di log produksi sesudah terbit.", "Rendah", "Tim IT"),
]
tabel(["No", "Pekerjaan", "Prioritas", "Pihak"], BELUM, [1.0, 10.6, 2.2, 2.6], tengah=(0, 2))

judul("1. Risiko di lokasi saya", 1)
para("Warga menekan **Pakai lokasi saya** atau mencari nama desanya. Sistem menampilkan kelas bahaya desa dari data BNPB dengan meter tiga ruas, risiko kabupaten/kota dari IRBI, dan gunung api terdekat dengan level PVMBG. "
     "Kelas yang belum ada di sumber ditulis **Belum terukur**, tidak pernah rendah atau nol. Yang disimpan di perangkat hanya kode desa, bukan koordinat. "
     "Warna skala dipakai hemat: Rendah kuning, Sedang jingga, Tinggi merah, hanya di meter, titik pil kelas, dan ubin bahaya Tinggi; ubin lain netral. Ikon gunung api ikut warna level bila Level II ke atas.")
gambar("04-risiko-hasil", 12.5, "Gambar 1. Hasil untuk Desa Cibiuk Kaler, Kab. Garut (kelas bahaya desa BNPB, IRBI 2025, level gunung api PVMBG saat tangkapan).")

judul("2. Gempa terbaru dan perkiraan guncangan", 1)
para("Kartu tampil di beranda bila ada gempa magnitudo 5 atau lebih dalam 24 jam, atau ada peringatan di kab/kota pengguna. Isi resmi BMKG di atas (magnitudo, wilayah, kedalaman, waktu, potensi tsunami), lalu "
     "**perkiraan guncangan** di desa pengguna dihitung di peramban dengan model guncangan yang sudah ada di modul gempa. Perkiraan ini berlabel **Hipotesis** karena belum diuji pada laporan Dirasakan BMKG. Garis atas lencana MMI berwarna sesuai skala (III sampai IV kuning, V sampai VI jingga, VII ke atas merah); kotak magnitudo tetap navy.")
gambar("06-gempa-terbaru", 16.4, "Gambar 2. Gempa M5,1 BMKG 29 November 2026 dan perkiraan MMI IV di Desa Popodu, Bolaang Mongondow Selatan. Tangkapan memakai jendela 72 jam agar ada gempa yang tampil.")

judul("3. Notifikasi kabar resmi", 1)
para("Kartu kelola peringatan kini punya bagian **Kabar resmi** (gempa dan tsunami dari BMKG, erupsi dari PVMBG, kabar resmi harian dari BNPB) dan sakelar untuk mematikan prakiraan. "
     "Pelanggan lama mendapat pita **Jenis baru: gempa dan erupsi** untuk menyalakannya sendiri. Kiriman memakai anggaran permintaan per menit agar batas akun Cloudflare Free tidak terlampaui; sisa antrean dilanjutkan menit berikutnya. Notifikasi gempa dan tsunami dicek tiap menit (disetujui pemilik 2 Desember 2026); kabar resmi harian dikirim pada menit 33.")
gambar("08-kelola-peringatan", 15.0, "Gambar 3. Kelola peringatan dengan bagian Kabar resmi.")

judul("4. Lapor kegiatan", 1)
para("Kartu **Lapor kegiatan** masuk kisi layanan beranda. Chatbot menanyakan arah (menaikkan atau menurunkan risiko), lokasi, sejak kapan, uraian, foto, dan sudah melapor ke siapa. "
     "Nama orang sesudah sapaan disamarkan, termasuk yang berhuruf kecil, sebelum disimpan, sebelum diterjemahkan, dan sebelum dikirim ke AI. Laporan mendapat nomor **KG**, tidak tampil publik, dan tidak membuat kejadian.")
gambar("01-beranda-layanan", 16.4, "Gambar 4. Kisi layanan beranda: empat kartu lapor di atas, tiga kartu informasi di bawah.")
gambar("10-kegiatan-ringkasan", 14.5, "Gambar 5. Ringkasan sebelum dikirim. Isian di tangkapan adalah data uji, nomor WhatsApp disamarkan.")
gambar("11-kegiatan-terkirim", 14.5, "Gambar 6. Laporan terkirim dengan nomor KG.")
gambar("13-meja-rincian", 15.0, "Gambar 7. Rincian laporan kegiatan di meja petugas: status, tindak lanjut, pelapor, lokasi, dan log.")

judul("Hasil uji dan pemeriksaan", 1)
UJI = [
    ("Uji otomatis paket pra-bencana", "75 uji, semua lulus (rute risiko, kartu gempa, notifikasi resmi, anggaran kiriman, langganan, Lapor kegiatan, migrasi)."),
    ("Uji hak akses basis data", "1.297 uji, semua lulus."),
    ("Gerbang token warna dan anggaran cron", "Lulus (78 dan 5 uji)."),
    ("Pemeriksa keamanan (konteks bersih)", "Tidak ada temuan penting. Dua temuan sedang (penyamaran nama di Lapor kegiatan) sudah dibetulkan; batasan penyamaran dicatat di dokumen algoritma."),
    ("Pemeriksa respons layar (konteks bersih)", "Tujuh temuan (kartu hilang saat sinyal putus, GPS macet, fokus keyboard, formulir tertimpa, render ganda di meja) sudah dibetulkan."),
    ("Uji ujung ke ujung di server tinjau", "Cari desa, hasil risiko, kartu gempa, kelola peringatan, Lapor kegiatan sampai terkirim, dan meja petugas berjalan."),
]
tabel(["Pemeriksaan", "Hasil"], UJI, [5.4, 11.0])
para("Sebagian uji lama Lapor Bencana gagal di mesin Windows ini karena jalur folder rumah, jalur folder ganda, dan paket acorn yang belum terpasang. Uji yang sama lulus bila dijalankan satu per satu, jadi bukan akibat perubahan ini.", ukuran=9, warna=ABU)

p = d.add_paragraph(); p.paragraph_format.space_before = Pt(8)
tulis(p, "Tinjau langsung di http://localhost:8800/lapor/ dan http://localhost:8800/lapor/meja.html. Rancangan lengkap ada di paket dokumen lapor-prabencana.", miring=True, ukuran=8.5, warna=ABU)

d.save(KELUAR)
print(KELUAR)
