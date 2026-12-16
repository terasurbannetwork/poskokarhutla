"""Dokumen Word Format Pendataan Bencana Sosial Kabupaten Mimika (pasangan Excel dan deck format di folder ini).

Kolom tiap lembar dibaca dari bangun_format.py dan kelompoknya dari buat_deck_format.py, jadi Word, Excel, dan deck tidak bisa
berbeda isi. Pemilik 5 Des 2026: "Coba bikin docx untuk pendataannya dong".

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/format-pendataan/buat_docx.py
"""
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import bangun_format as BF
import buat_deck_format as DF

SINI = Path(__file__).resolve().parent
KELUAR = SINI / 'Revisi 3' / 'Pedoman Pendataan Bencana Sosial Kabupaten Mimika 051226.docx'   # nama beda dari deck: PDF tidak saling timpa
GAMBAR = SINI / 'bahan' / 'ringkasan-format.png'   # potongan panel deck format (pemilik 5 Des 2026: masuk halaman awal)
LOGO_BNPB = SINI.parent / 'laporan-penanganan' / 'bahan' / 'logo-bnpb.png'
LOGO_KRIS = DF.KRIS
NAVY, ORANYE, ABU, MERAH_TEKS = '051C2C', 'D9600B', '6B7280', 'C8102E'
F = 'Roboto'

KOLOM = {nama: kolom for nama, _, _, kolom, _, _ in BF.LEMBAR}
PILIHAN = {nama: pil for nama, _, _, kolom, _, pil in BF.LEMBAR}
KET = {nama: ket for nama, _, ket, _, _, _ in BF.LEMBAR}


def huruf(run, pt=10.5, tebal=False, warna=None, miring=False):
    run.font.name = F; run.font.size = Pt(pt); run.font.bold = tebal; run.font.italic = miring
    run._element.rPr.rFonts.set(qn('w:eastAsia'), F)
    if warna:
        run.font.color.rgb = RGBColor.from_string(warna)
    return run


def para(d, teks='', pt=10.5, tebal=False, warna=None, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sesudah=6, gaya=None):
    p = d.add_paragraph(style=gaya) if gaya else d.add_paragraph()
    p.alignment = rata
    p.paragraph_format.space_after = Pt(sesudah)
    if teks:
        huruf(p.add_run(teks), pt, tebal, warna)
    return p


def judul(d, teks, tingkat=1):
    p = d.add_heading(level=tingkat)
    huruf(p.add_run(teks), 13 if tingkat == 1 else 11.5, True, NAVY if tingkat == 1 else ORANYE)
    p.paragraph_format.space_before = Pt(12 if tingkat == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    return p


def arsir(sel, hexa):
    tc = sel._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    tc.append(sh)


def tabel(d, kepala, baris, lebar):
    t = d.add_table(rows=1, cols=len(kepala))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, k in enumerate(kepala):   # kepala tabel rata tengah (aturan pemilik)
        c = t.rows[0].cells[j]; arsir(c, NAVY)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        huruf(p.add_run(k), 9.5, True, 'FFFFFF')
    tr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); tr.append(h)
    for i, br in enumerate(baris):
        sel = t.add_row().cells
        for j, v in enumerate(br):
            p = sel[j].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT
            huruf(p.add_run(str(v)), 9.5, j == 1 and len(br) > 2)
            if i % 2:
                arsir(sel[j], 'F3F5F8')
    for row in t.rows:
        for j, w in enumerate(lebar):
            row.cells[j].width = Cm(w)
    para(d, sesudah=4)
    return t


def kepala_halaman(d):
    sek = d.sections[0]
    k = sek.header
    t = k.add_table(rows=1, cols=2, width=Cm(16))
    a = t.rows[0].cells[0].paragraphs[0]; a.add_run().add_picture(str(LOGO_BNPB), height=Cm(1.1))
    b = t.rows[0].cells[1].paragraphs[0]; b.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    b.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.8))   # logo KRIS di tiap dokumen (pemilik 9 Nov 2026)
    if k.paragraphs and not k.paragraphs[0].text:
        k.paragraphs[0]._element.getparent().remove(k.paragraphs[0]._element)
    # kaki: nomor halaman
    p = sek.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(p.add_run('Badan Nasional Penanggulangan Bencana   |   Halaman '), 8.5, warna=ABU)
    r = p.add_run(); huruf(r, 8.5, warna=ABU)
    for tag, isi in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = isi
        r._r.append(e)


def main():
    d = docx.Document()
    sek = d.sections[0]
    sek.page_width, sek.page_height = Cm(21), Cm(29.7)
    sek.left_margin = sek.right_margin = Cm(2); sek.top_margin = Cm(2.2); sek.bottom_margin = Cm(1.5); sek.footer_distance = Cm(0.8)
    st = d.styles['Normal']; st.font.name = F; st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), F)
    kepala_halaman(d)

    # ---- halaman awal: judul, satu paragraf, gambar format (sama dengan deck), aturan isian
    para(d, 'FORMAT PENDATAAN', 10, True, ORANYE, WD_ALIGN_PARAGRAPH.LEFT, 0)
    para(d, 'Bencana Sosial Kabupaten Mimika, Provinsi Papua Tengah', 17, True, NAVY, WD_ALIGN_PARAGRAPH.LEFT, 0)
    para(d, 'Desk Bencana Non Alam Papua, Pusat Pengendalian Operasi BNPB, 5 Desember 2026', 9.5, False, ABU,
         WD_ALIGN_PARAGRAPH.LEFT, 10)
    para(d, 'Konflik sosial di Distrik Wania dan Distrik Mimika Baru sejak 2 Desember 2026 ditangani dengan status tanggap '
            'darurat bencana sosial Provinsi Papua Tengah yang berlaku 3 sampai 9 Desember 2026. Format ini menyatukan data dari '
            'berbagai sumber ke dalam satu susunan agar dapat direkap dan dilaporkan setiap hari, seperti pelaporan penanganan '
            'kebakaran hutan dan lahan. Data utama berasal dari Pusat Pengendalian Operasi BNPB; kebutuhan logistik dan '
            'peralatan ditangani Kedeputian Bidang Logistik dan Peralatan.', sesudah=8)
    p = para(d, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=2)
    p.add_run().add_picture(str(GAMBAR), width=Cm(17))
    para(d, f'Gambar 1. Alur data dan {len(BF.LEMBAR)} lembar isian pendataan', 8.5, False, ABU, WD_ALIGN_PARAGRAPH.CENTER, 10)

    judul(d, 'Aturan Pengisian')
    for t in ['Kolom kosong berarti data belum ada. Angka nol hanya ditulis bila sudah dihitung dan memang nol.',
              'Setiap baris mencantumkan sumber, yaitu instansi dan tanggal laporan.',
              'Angka Rekap Harian bersifat kumulatif sejak awal kejadian, satu baris untuk setiap tanggal batas data.',
              'Tanggal ditulis hari/bulan/tahun (dd/mm/yyyy); jam memakai Waktu Indonesia Timur (WIT).',
              'Tanpa nama orang, Nomor Induk Kependudukan, atau nomor telepon; daftar nama tetap di BPBD dan tidak disebarkan.',
              'Lembar Pembanding hanya diisi penanggung jawab desk di salinan kerjanya sendiri dan tidak dibagikan.']:
        p = para(d, rata=WD_ALIGN_PARAGRAPH.LEFT, sesudah=2)
        huruf(p.add_run('•  '), 10, True, ORANYE); huruf(p.add_run(t), 10)
        p.paragraph_format.left_indent = Cm(0.55); p.paragraph_format.first_line_indent = Cm(-0.4)

    # ---- rincian kolom per lembar, mulai halaman baru
    d.add_page_break()
    judul(d, 'Rincian Kolom Tiap Lembar')
    para(d, 'Urutan kolom sama dengan Excel; semua lembar juga memuat kolom Sumber. Pilihan distrik: Wania, Mimika Baru, '
            'Kuala Kencana, Mimika Timur, Mimika Barat, Lainnya. Pilihan status data: Belum diverifikasi, Sudah diverifikasi, '
            'Dalam pendataan. Lembar tanpa kolom Pilihan isian berarti semua kolomnya diisi bebas.', 9.5, sesudah=4)
    UMUM = {'Wania', 'Belum diverifikasi'}   # daftar yang sudah disebut di paragraf atas
    WARNA = {kel: w for kel, (w, _, _) in DF.KELOMPOK.items()}
    t = d.add_table(rows=1, cols=3)
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    lebar = [Cm(3.0), Cm(8.8), Cm(5.2)]
    tbl = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tbl.append(lay)
    mar = OxmlElement('w:tblCellMar')   # sel rapat: rincian muat dua halaman
    for sisi, v in (('top', 20), ('bottom', 20), ('left', 70), ('right', 70)):
        e = OxmlElement(f'w:{sisi}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tbl.append(mar)
    for j, k in enumerate(['Lembar', 'Kolom yang diisi', 'Pilihan isian']):
        c = t.rows[0].cells[j]; arsir(c, NAVY); c.width = lebar[j]
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        huruf(p.add_run(k), 9.5, True, 'FFFFFF')
    tr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); tr.append(h)

    def tak_pecah(row):
        trp = row._tr.get_or_add_trPr(); e = OxmlElement('w:cantSplit'); e.set(qn('w:val'), 'true'); trp.append(e)

    for kel, (_, _, daftar) in DF.KELOMPOK.items():
        r = t.add_row(); tak_pecah(r)
        sel = r.cells[0].merge(r.cells[2]); arsir(sel, WARNA[kel])
        p = sel.paragraphs[0]; huruf(p.add_run(f'Kelompok {kel}'), 9.5, True, 'FFFFFF')
        p.paragraph_format.keep_with_next = True
        for n, _, isi in daftar:
            r = t.add_row(); tak_pecah(r)
            c0, c1, c2 = r.cells
            huruf(c0.paragraphs[0].add_run(DF.nama(n)), 9.5, True, MERAH_TEKS if n == DF.TERBATAS else None)
            if n == DF.TERBATAS:
                huruf(c0.add_paragraph().add_run('Hanya PIC, tidak disebar'), 8, False, MERAH_TEKS)
            kolom = [k for k, _, _ in KOLOM[n] if k != 'Sumber']
            huruf(c1.paragraphs[0].add_run(', '.join(kolom)), 8.5)
            pil = PILIHAN[n]
            teks = []
            for hk, opsi in pil.items():
                if UMUM & set(opsi):
                    continue
                nm = KOLOM[n][ord(hk) - 65][0]
                teks.append((nm, ', '.join(opsi)))
            otomatis = [k for k, _, c in KOLOM[n] if c == 'otomatis']
            if otomatis:
                teks.append((', '.join(otomatis), 'terhitung otomatis'))
            p = c2.paragraphs[0]
            for i, (nm, isi_) in enumerate(teks):
                if i:
                    p = c2.add_paragraph()
                huruf(p.add_run(nm + ': '), 8, True); huruf(p.add_run(isi_), 8)
            for j, c in enumerate((c0, c1, c2)):
                c.width = lebar[j]
            if not teks:   # isian bebas: kolom memakai lebar penuh supaya baris pendek
                c1.merge(c2)
    para(d, sesudah=2)

    d.core_properties.title = 'Format Pendataan Bencana Sosial Kabupaten Mimika'; d.core_properties.author = 'BNPB'
    KELUAR.parent.mkdir(exist_ok=True)
    d.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
