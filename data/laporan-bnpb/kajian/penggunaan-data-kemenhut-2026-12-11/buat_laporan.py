"""Laporan Penggunaan Data Kementerian Kehutanan: Kawasan Hutan Juni 2026 dan PBPH Mei 2026 (pemilik 11 Des 2026).

Format meniru contoh di masukan/ (Rincian data, Hasil Analisis, Kesimpulan, Dokumentasi), ditambah kop BNPB dan logo KRIS.
Angka di HASIL dihitung 11 Des 2026 dari lapisan peta yang terbit (kawasan hutan dan konsesi) dan dari rekap titik panas
per kluster api di situs (acuan 11 Des 2026 02.57 WIB). Tangkapan layar dari foto_layar.mjs (folder dokumentasi/).

    py -3.14 data/laporan-bnpb/kajian/penggunaan-data-kemenhut-2026-12-11/buat_laporan.py
"""
import subprocess
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
NAMA = 'Laporan Penggunaan Data Kementerian Kehutanan'
KELUAR = SINI / 'Revisi 1' / f'{NAMA}.docx'
LOGO_BNPB = AKAR / 'data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/bahan/logo-bnpb.png'
LOGO_KRIS = AKAR / 'data/laporan-bnpb/generator/sampul/media/kris-logo.png'
FOTO = SINI / 'dokumentasi'
F, PT = 'Arial', 11
LEBAR = 16.0   # A4, margin 2,5 cm

RINCIAN = [
    ('Kawasan Hutan', [
        ('Jenis Data/Nama IGT dan Skala', 'Kawasan Hutan, Skala 1:250.000, kondisi Juni 2026 (revisi 1), memuat '
                                          'penetapan dan pengukuhan kawasan hutan sampai Desember 2025'),
        ('Cakupan Wilayah', 'Nasional (38 provinsi, 30.896 poligon)'),
        ('Format', 'File Geodatabase (.gdb)')]),
    ('Perizinan Berusaha Pemanfaatan Hutan (PBPH)', [
        ('Jenis Data/Nama IGT dan Skala', 'Areal PBPH, Skala 1:50.000, kondisi Mei 2026'),
        ('Cakupan Wilayah', 'Nasional (541 PBPH aktif)'),
        ('Format', 'File Geodatabase (.gdb)')]),
]

HASIL = [
    ('Pengganti peta lama', 'Tim mengganti peta kawasan hutan tahun 2017 dan batas izin kehutanan dari sumber pihak ketiga '
     'dengan kedua data ini. Sejak 20 November 2026, sistem pemantauan karhutla BNPB memakai data Kementerian Kehutanan '
     'sebagai acuan status lahan setiap titik panas.'),
    ('Cakupan pemantauan', 'Di sembilan provinsi pantauan karhutla (Riau, Jambi, Sumatera Selatan, Kalimantan Barat, '
     'Kalimantan Tengah, Kalimantan Selatan, Kalimantan Timur, Nusa Tenggara Timur, dan Papua Selatan), sistem memuat '
     '2.648 poligon kawasan hutan seluas sekitar 52,7 juta hektare. Hutan produksi tetap mencakup areal terluas, yaitu '
     'sekitar 17,7 juta hektare (Tabel 1).'),
    ('Areal PBPH', 'Sistem memuat 541 PBPH aktif, terdiri atas 285 PBPH hutan alam dan restorasi ekosistem seluas sekitar '
     '19,5 juta hektare serta 256 PBPH hutan tanaman seluas sekitar 9,2 juta hektare. Kalimantan Tengah (108 PBPH) dan '
     'Kalimantan Timur (105 PBPH) memiliki PBPH aktif terbanyak (Gambar 4).'),
    ('Titik panas di kawasan hutan', 'Sistem memeriksa letak setiap titik panas terhadap kedua data ini secara otomatis '
     'setiap 3 jam. Dalam tujuh hari sampai 11 Desember 2026 pukul 02.57 WIB, sekitar 789 dari 2.336 titik panas di '
     'kluster api (34%) berada di dalam kawasan hutan. Kawasan konservasi memuat titik panas terbanyak (397 titik), '
     'terutama di Pulau Kimaam, Kabupaten Merauke (Gambar 3).'),
    ('Titik panas di areal PBPH', 'Sejak kedua data terpasang (21 November sampai 11 Desember 2026), sistem mencatat '
     '175 titik panas di areal PBPH hutan tanaman dan 71 titik panas di areal PBPH hutan alam. Sistem menyajikan angka '
     'ini sebagai letak titik panas terhadap batas izin, bukan penetapan pihak yang membakar.'),
    ('Pemakaian di sistem', 'Tim memakai kedua data di peta pemantauan karhutla, kartu situasi karhutla harian, laporan '
     'karhutla per areal izin, panel pemantauan untuk Presiden, daftar prioritas pencegahan, dan simulasi sebaran api.'),
]

TABEL = (['Fungsi Kawasan Hutan', 'Jumlah Poligon', 'Luas (juta ha)'], [
    ('Hutan Produksi Tetap', '800', '17,7'),
    ('Hutan Produksi Terbatas', '523', '12,4'),
    ('Hutan Lindung', '643', '9,1'),
    ('Kawasan Konservasi', '303', '8,1'),
    ('Hutan Produksi yang dapat Dikonversi', '341', '5,1'),
    ('Taman Hutan Raya', '38', '0,3'),
], ('Jumlah', '2.648', '52,7'))

KESIMPULAN = ('Data Kawasan Hutan Juni 2026 dan PBPH Mei 2026 dari Kementerian Kehutanan menjadi peta acuan status lahan '
              'di sistem pemantauan karhutla BNPB sejak 20 November 2026. Sistem memakai kedua data untuk menandai letak '
              'setiap titik panas terhadap kawasan hutan dan areal PBPH, menyusun laporan karhutla per areal izin, dan '
              'menentukan prioritas pencegahan. Pada tahap berikutnya, tim juga akan memakai kedua data untuk melatih '
              'ulang model sebaran api.')

GAMBAR = [
    ('1-kawasan-hutan-status-2026.png', 'Lapisan Kawasan Hutan 2026 dari layanan peta Kementerian Kehutanan di peta '
                                        'pemantauan karhutla, Pulau Kalimantan.'),
    ('2-kawasan-hutan-fungsi-gdb.png', 'Lapisan kawasan hutan menurut fungsi hasil olahan data Kawasan Hutan Juni 2026, '
                                       'Pulau Kalimantan.'),
    ('3-titik-panas-kawasan-merauke.png', 'Titik panas di kawasan konservasi Pulau Kimaam, Kabupaten Merauke, '
                                          '11 Desember 2026.'),
    ('4-batas-pbph-2026.png', 'Lapisan batas izin konsesi dengan areal PBPH Mei 2026 di Kalimantan Tengah dan '
                              'Kalimantan Timur.'),
]


def huruf(run, pt=PT, tebal=False, miring=False):
    run.font.name = F; run.font.size = Pt(pt); run.font.bold = tebal; run.font.italic = miring
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    run.font.color.rgb = RGBColor(0, 0, 0)
    return run


def para(d, teks='', tebal=False, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sebelum=0, sesudah=6, pt=PT, kiri=0.0, gantung=0.0):
    p = d.add_paragraph(); p.alignment = rata
    f = p.paragraph_format; f.space_before = Pt(sebelum); f.space_after = Pt(sesudah); f.line_spacing = 1.15
    if kiri: f.left_indent = Cm(kiri)
    if gantung: f.first_line_indent = Cm(-gantung)
    if teks: huruf(p.add_run(teks), pt, tebal)
    return p


def arsir(sel, hexa):
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    sel._tc.get_or_add_tcPr().append(sh)


def garis_bawah(p):
    b = OxmlElement('w:pBdr'); e = OxmlElement('w:bottom')
    for k, v in (('w:val', 'single'), ('w:sz', '12'), ('w:space', '1'), ('w:color', '000000')): e.set(qn(k), v)
    b.append(e); p._p.get_or_add_pPr().append(b)


def tanpa_garis(t):
    tb = OxmlElement('w:tblBorders')
    for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{s}'); e.set(qn('w:val'), 'nil'); tb.append(e)
    t._tbl.tblPr.append(tb)


def lebar_tetap(t, lebar):
    """Lebar kolom tetap (LibreOffice mengabaikan lebar sel tanpa tblLayout fixed dan tblGrid)."""
    t.autofit = False
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
    for g, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), lebar): g.set(qn('w:w'), str(int(w * 567)))
    for row in t.rows:
        for c, w in zip(row.cells, lebar): c.width = Cm(w)


def kop(sek):
    k = sek.header
    t = k.add_table(rows=1, cols=3, width=Cm(LEBAR)); tanpa_garis(t); lebar_tetap(t, (2.8, 10.4, 2.8))
    for c, w in zip(t.rows[0].cells, (2.8, 10.4, 2.8)):
        c.width = Cm(w); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    t.rows[0].cells[0].paragraphs[0].add_run().add_picture(str(LOGO_BNPB), height=Cm(1.3))
    m = t.rows[0].cells[1].paragraphs[0]; m.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(m.add_run('BADAN NASIONAL PENANGGULANGAN BENCANA'), 11, True)
    b = t.rows[0].cells[2].paragraphs[0]; b.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    b.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.6))   # logo KRIS di tiap dokumen (pemilik 9 Nov 2026)
    k.paragraphs[0]._element.getparent().remove(k.paragraphs[0]._element)
    g = k.add_paragraph(); g.paragraph_format.space_after = Pt(0); garis_bawah(g)
    p = sek.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    huruf(p.add_run('Halaman '), 9)
    for jenis in ('begin', 'instr', 'separate', 'hasil', 'end'):
        r = p.add_run('1' if jenis == 'hasil' else ''); huruf(r, 9)
        if jenis == 'instr':
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = ' PAGE '; r._r.append(e)
        elif jenis != 'hasil':
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), jenis); r._r.append(e)


def isi_sel(sel, teks, tebal=False, rata=WD_ALIGN_PARAGRAPH.CENTER):
    p = sel.paragraphs[0]; p.alignment = rata
    p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
    huruf(p.add_run(teks), 10, tebal); sel.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def tabel(d):
    kepala, baris, jumlah = TABEL
    lebar = (9.0, 3.5, 3.5)
    t = d.add_table(rows=1 + len(baris) + 1, cols=3); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(kepala):   # kepala tabel selalu rata tengah (pemilik)
        isi_sel(t.rows[0].cells[i], h, True); arsir(t.rows[0].cells[i], 'D9D9D9')
    for r, row in enumerate(baris + [jumlah], 1):
        for i, v in enumerate(row):
            isi_sel(t.rows[r].cells[i], v, r == len(baris) + 1, WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER)
            if r == len(baris) + 1: arsir(t.rows[r].cells[i], 'F2F2F2')
    lebar_tetap(t, lebar)


def main():
    d = docx.Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.5); s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.0); s.header_distance = Cm(1.0)
    kop(s)

    para(d, 'LAPORAN PENGGUNAAN DATA', True, WD_ALIGN_PARAGRAPH.CENTER, 6, 18, 14)
    para(d, 'Rincian data yang diterima dari Kementerian Kehutanan sebagai berikut:')
    for n, (judul, butir) in enumerate(RINCIAN, 1):
        para(d, f'{n}.\t{judul}', True, WD_ALIGN_PARAGRAPH.LEFT, 4, 2, kiri=0.6, gantung=0.6)
        for lab, isi in butir:
            p = para(d, '', rata=WD_ALIGN_PARAGRAPH.LEFT, sesudah=2, kiri=1.4, gantung=0.6)
            huruf(p.add_run('\u27a2\t')); huruf(p.add_run(f'{lab}: '), tebal=True); huruf(p.add_run(isi))
    para(d, 'Tim menerima kedua data pada 20 November 2026 dan memasangnya di sistem pemantauan karhutla BNPB pada '
            'hari yang sama.', sebelum=6, sesudah=12)

    para(d, 'Hasil Analisis', True, WD_ALIGN_PARAGRAPH.LEFT, 6, 6)
    for lab, isi in HASIL:
        p = para(d, '', kiri=0.6, gantung=0.6, sesudah=4)
        huruf(p.add_run('\u2022\t')); huruf(p.add_run(f'{lab}: '), tebal=True); huruf(p.add_run(isi))
    para(d, 'Tabel 1. Kawasan hutan di sembilan provinsi pantauan karhutla menurut fungsi', True,
         WD_ALIGN_PARAGRAPH.CENTER, 8, 4, 10)
    tabel(d)
    para(d, 'Tim menghitung luas dari poligon peta Kawasan Hutan Juni 2026.', rata=WD_ALIGN_PARAGRAPH.LEFT, sebelum=2,
         sesudah=12, pt=9)

    para(d, 'Kesimpulan', True, WD_ALIGN_PARAGRAPH.LEFT, 6, 6)
    para(d, KESIMPULAN, sesudah=6)

    para(d, 'Dokumentasi', True, WD_ALIGN_PARAGRAPH.LEFT, 12, 8).paragraph_format.keep_with_next = True
    for n, (berkas, kap) in enumerate(GAMBAR, 1):
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(FOTO / berkas), width=Cm(LEBAR))
        para(d, f'Gambar {n}. {kap}', rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=12, pt=9)

    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    d.save(KELUAR)
    subprocess.run([r'C:\Program Files\LibreOffice\program\soffice.exe', '--headless', '--convert-to', 'pdf',
                    '--outdir', str(KELUAR.parent), str(KELUAR)], check=True, capture_output=True)
    print(KELUAR); print(KELUAR.with_suffix('.pdf'))


if __name__ == '__main__':
    main()
