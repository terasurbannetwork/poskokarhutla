"""Template Word laporan harian pendataan bencana sosial, satu laporan per kabupaten/kota: diisi langsung tiap hari, tanpa Excel.

Pemilik 5 Des 2026: "bikin laporan untuk per kab/kota, jangan langsung prefilled Mimika".

Pemilik 5 Des 2026: "maksudnya agar ini menjadi template harian, lupakan excelnya, bikin di word".
Lembar Pembanding sengaja tidak ada di template: data pembanding hanya dipegang PIC dan tidak disebar.

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/format-pendataan/buat_template.py
"""
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
KELUAR = SINI / 'Revisi 5' / 'Template Laporan Harian Pendataan Bencana Sosial per Kabupaten Kota.docx'
LOGO_BNPB = SINI.parent / 'laporan-penanganan' / 'bahan' / 'logo-bnpb.png'
LOGO_KRIS = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/logo-bersama/kris-logo.png'
# Gaya formulir dinas (Bang Ghozi 5 Des 2026: "jangan keliatan AI kali"): teks hitam, kepala tabel abu, tanpa warna-warni,
# tanpa teks miring tuntunan; satu huruf dan ukuran tetap: isi 9, tabel 8, judul 12.
HITAM, KEPALA, SUBKEPALA, JUMLAH = '000000', 'D9D9D9', 'F2F2F2', 'F2F2F2'
F = 'Arial'
PT_ISI, PT_TABEL = 9, 8
LEBAR = 17.4   # A4 tegak, margin 1,8 cm (pemilik 5 Des 2026: portrait, jangan landscape)
DASAR = 26.1   # lebar kolom di bawah ditulis untuk 26,1 cm lalu diskalakan ke LEBAR


def skala(lebar):
    k = LEBAR / DASAR if sum(lebar) > LEBAR + 0.01 else 1
    return [w * k for w in lebar]
KOTAK = '☐'


def huruf(run, pt=PT_ISI, tebal=False, warna=HITAM, miring=False):
    run.font.name = F; run.font.size = Pt(pt); run.font.bold = tebal; run.font.italic = miring
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    run.font.color.rgb = RGBColor.from_string(warna or HITAM)
    return run


def para(d, teks='', pt=PT_ISI, tebal=False, warna=None, rata=WD_ALIGN_PARAGRAPH.LEFT, sebelum=0, sesudah=4):
    p = d.add_paragraph(); p.alignment = rata
    p.paragraph_format.space_before = Pt(sebelum); p.paragraph_format.space_after = Pt(sesudah)
    if teks:
        huruf(p.add_run(teks), pt, tebal, warna)
    return p


def arsir(sel, hexa):
    tc = sel._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    tc.append(sh)


def isi_sel(sel, teks, pt=PT_TABEL, tebal=False, warna=None, rata=WD_ALIGN_PARAGRAPH.CENTER):
    p = sel.paragraphs[0]; p.alignment = rata
    p.paragraph_format.space_after = Pt(0)
    huruf(p.add_run(teks), pt, tebal, warna)
    sel.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def muat(teks, cm, tebal=True, pt=PT_TABEL):
    # pemilik 5 Des 2026: "jangan ada yang kepotong": tiap kata judul kolom harus muat utuh di lebar selnya
    import pymupdf
    import re
    for kata in [k for k in re.split(r'(?<=/)|\s+', teks) if k]:   # Word boleh memutus sesudah garis miring
        perlu = pymupdf.get_text_length(kata, 'hebo' if tebal else 'helv', pt) / 28.35 + 0.25   # Arial = metrik Helvetica
        assert perlu <= cm, f'kata "{kata}" di "{teks}" butuh {perlu:.2f} cm, sel cuma {cm:.2f} cm'


def grid(t, lebar):
    g = t._tbl.tblGrid
    for gc, w in zip(g.findall(qn('w:gridCol')), lebar):
        gc.set(qn('w:w'), str(int(w * 567)))


def utuh(t):
    # satu tabel tidak terpotong antarhalaman bila muat: baris tak pecah dan menempel ke baris berikutnya
    rows = t.rows
    for i, r in enumerate(rows):
        trp = r._tr.get_or_add_trPr()
        if trp.find(qn('w:cantSplit')) is None:
            e = OxmlElement('w:cantSplit'); e.set(qn('w:val'), 'true'); trp.append(e)
        if i < len(rows) - 1:
            for c in r.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True


def tetap(t, lebar):
    lebar = skala(lebar)
    grid(t, lebar)
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    pr = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); pr.append(lay)
    mar = OxmlElement('w:tblCellMar')
    for sisi, v in (('top', 15), ('bottom', 15), ('left', 60), ('right', 60)):
        e = OxmlElement(f'w:{sisi}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    pr.append(mar)
    for row in t.rows:
        for j, w in enumerate(lebar):
            row.cells[j].width = Cm(w)


def ulang_kepala(row):
    trp = row._tr.get_or_add_trPr()
    for tag in ('w:tblHeader', 'w:cantSplit'):
        e = OxmlElement(tag); e.set(qn('w:val'), 'true'); trp.append(e)


def tinggi(row, cm):
    row.height = Cm(cm); row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST


def bagian(d, huruf_, teks):
    if huruf_ != 'A':   # tiap bagian di halaman sendiri (pemilik 5 Des 2026: jangan nyampur)
        d.add_page_break()
    p = para(d, f'{huruf_}.  {teks.upper()}', 10, True, sebelum=6, sesudah=4)
    p.paragraph_format.keep_with_next = True


def keterangan(d, teks):
    # keterangan di bawah tabel, gaya formulir dinas
    p = para(d, sesudah=8)
    huruf(p.add_run('Keterangan: '), PT_TABEL, True); huruf(p.add_run(teks), PT_TABEL)


def sub(d, teks):
    p = para(d, teks, PT_ISI, True, sebelum=4, sesudah=3)
    p.paragraph_format.keep_with_next = True


def tabel_isi(d, kepala, lebar, baris, jumlah=False, kiri=(1,), ket=''):
    """kepala: str atau (str, [sub]). baris: daftar isi kolom pertama (str) atau tuple isi beberapa kolom awal."""
    dua = any(isinstance(k, tuple) for k in kepala)
    ncol = sum(len(k[1]) if isinstance(k, tuple) else 1 for k in kepala)
    assert ncol == len(lebar), (ncol, len(lebar))
    lebar = skala(lebar)
    t = d.add_table(rows=2 if dua else 1, cols=ncol); tetap(t, lebar)
    j = 0
    for k in kepala:
        if isinstance(k, tuple):
            nm, subs = k
            a = t.rows[0].cells[j].merge(t.rows[0].cells[j + len(subs) - 1]) if len(subs) > 1 else t.rows[0].cells[j]
            arsir(a, KEPALA); isi_sel(a, nm, PT_TABEL, True); muat(nm, sum(lebar[j:j + len(subs)]))
            for i, s_ in enumerate(subs):
                c = t.rows[1].cells[j + i]; arsir(c, SUBKEPALA); isi_sel(c, s_, PT_TABEL, True); muat(s_, lebar[j + i])
            j += len(subs)
        else:
            c = t.rows[0].cells[j]
            if dua:
                c = c.merge(t.rows[1].cells[j])
            arsir(c, KEPALA); isi_sel(c, k, PT_TABEL, True); muat(k, lebar[j])
            j += 1
    for r in t.rows:
        ulang_kepala(r)
    for b in baris:
        r = t.add_row(); tinggi(r, 0.62)
        awal = b if isinstance(b, tuple) else (b,)
        for i, v in enumerate(awal):
            isi_sel(r.cells[i], v, PT_TABEL, False, None, WD_ALIGN_PARAGRAPH.LEFT if i in kiri else WD_ALIGN_PARAGRAPH.CENTER)
            muat(v, lebar[i], False)
    if jumlah:
        r = t.add_row(); tinggi(r, 0.62)
        for c in r.cells:
            arsir(c, JUMLAH)
        isi_sel(r.cells[0], 'Jumlah', PT_TABEL, True, None, WD_ALIGN_PARAGRAPH.LEFT)
    for row in t.rows:
        for i, w in enumerate(lebar):
            row.cells[i].width = Cm(w)
    utuh(t)
    if ket:
        keterangan(d, ket)
    else:
        para(d, sesudah=6)
    return t


def garis_bawah(p, tebal=12):
    pPr = p._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr')
    e = OxmlElement('w:bottom'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(tebal)); e.set(qn('w:space'), '1')
    e.set(qn('w:color'), HITAM); bdr.append(e); pPr.append(bdr)


def kepala_halaman(sek):
    k = sek.header
    t = k.add_table(rows=1, cols=3, width=Cm(LEBAR))
    t.rows[0].cells[0].paragraphs[0].add_run().add_picture(str(LOGO_BNPB), height=Cm(1.3))
    m = t.rows[0].cells[1].paragraphs[0]; m.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(m.add_run('BADAN NASIONAL PENANGGULANGAN BENCANA'), 11, True)
    muat('BADAN NASIONAL PENANGGULANGAN BENCANA', 11.2, True, 11)   # kop satu baris (pemilik 5 Des 2026: jangan turun)
    m2 = t.rows[0].cells[1].add_paragraph(); m2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(m2.add_run('PUSAT PENGENDALIAN OPERASI'), PT_ISI, True)
    b = t.rows[0].cells[2].paragraphs[0]; b.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    b.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.55))   # logo KRIS di tiap dokumen (pemilik 9 Nov 2026)
    grid(t, (3.1, 11.2, 3.1))
    for c, w in zip(t.rows[0].cells, (3.1, 11.2, 3.1)):
        c.width = Cm(w); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    k.paragraphs[0]._element.getparent().remove(k.paragraphs[0]._element)
    g = k.add_paragraph(); g.paragraph_format.space_after = Pt(0); garis_bawah(g, 12)   # garis kop
    p = sek.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    huruf(p.add_run('Halaman '), PT_TABEL)
    # nomor halaman: tiap bagian field di run sendiri dengan huruf yang sama (pemilik 5 Des 2026: ukuran dan warna jangan beda)
    for jenis, isi in (('begin', None), ('instr', ' PAGE '), ('separate', None), ('hasil', '1'), ('end', None)):
        r = p.add_run('1' if jenis == 'hasil' else ''); huruf(r, PT_TABEL)
        if jenis == 'instr':
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = isi; r._r.append(e)
        elif jenis != 'hasil':
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), jenis); r._r.append(e)


def pilihan(opsi):
    return '   '.join(f'{KOTAK} {o}' for o in opsi)


def main():
    d = docx.Document()
    sek = d.sections[0]
    sek.orientation = WD_ORIENT.PORTRAIT
    sek.page_width, sek.page_height = Cm(21), Cm(29.7)
    sek.left_margin = sek.right_margin = Cm(1.8); sek.top_margin = Cm(3.0); sek.bottom_margin = Cm(1.5)
    sek.header_distance = Cm(0.8); sek.footer_distance = Cm(0.7)
    st = d.styles['Normal']; st.font.name = F; st.font.size = Pt(PT_ISI)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), F)
    st.paragraph_format.space_after = Pt(0)
    kepala_halaman(sek)

    # ---- judul dan identitas laporan
    para(d, 'LAPORAN HARIAN PENDATAAN', 12, True, rata=WD_ALIGN_PARAGRAPH.CENTER, sebelum=4, sesudah=0)
    para(d, 'BENCANA SOSIAL', 12, True, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=10)
    IDENT = ['Kabupaten/Kota', 'Provinsi', 'Tanggal awal kejadian', 'Hari ke-', 'Tanggal laporan', 'Data sampai pukul',
             'Disusun oleh (instansi)']
    t = d.add_table(rows=len(IDENT), cols=3); tetap(t, [4.0, 0.4, 13.0]); t.style = None
    for r, k in zip(t.rows, IDENT):
        isi_sel(r.cells[0], k, PT_ISI, False, None, WD_ALIGN_PARAGRAPH.LEFT)
        isi_sel(r.cells[1], ':', PT_ISI, False, None, WD_ALIGN_PARAGRAPH.LEFT)
        isi_sel(r.cells[2], '.' * 60 + (' WIT' if 'pukul' in k else ''), PT_ISI, False, None, WD_ALIGN_PARAGRAPH.LEFT)
        tinggi(r, 0.55)
    para(d, sesudah=6)
    p = para(d, 'Petunjuk pengisian:', PT_TABEL, True, sesudah=1)
    for i, x in enumerate(['Kolom kosong berarti data belum ada. Angka 0 hanya ditulis bila sudah dihitung dan memang nol.',
                           'Satu laporan untuk satu kabupaten/kota. Angka pada Bagian B adalah jumlah sejak tanggal awal kejadian.',
                           'Jam ditulis dalam WIT. Nama orang, NIK, dan nomor telepon tidak ditulis.',
                           'Data utama dari Pusdalops BNPB; kebutuhan logistik dan peralatan dari Kedeputian Bidang Logistik dan Peralatan.',
                           'Baris tabel boleh ditambah bila kurang.'], 1):
        q = para(d, f'{i}.  {x}', PT_TABEL, sesudah=0)
        q.paragraph_format.left_indent = Cm(0.5); q.paragraph_format.first_line_indent = Cm(-0.4)
    para(d, sesudah=4)

    # ---- A. situasi (status keadaan dihapus, pemilik 5 Des 2026)
    bagian(d, 'A', 'Situasi')
    sub(d, '1.  Kondisi keamanan umum')
    t = d.add_table(rows=1, cols=1); tetap(t, [LEBAR]); tinggi(t.rows[0], 1.6)
    para(d, sesudah=6)
    sub(d, '2.  Kronologi 24 jam terakhir')
    tabel_isi(d, [('Waktu', ['Tanggal', 'Jam (WIT)']), ('Lokasi', ['Distrik', 'Kelurahan/kampung']),
                  ('Kejadian', ['Peristiwa yang terjadi'])],
              [2.0, 1.6, 2.6, 3.2, 8.0], [''] * 5, kiri=())
    sub(d, '3.  Lokasi terdampak dan akses')
    tabel_isi(d, [('Lokasi', ['Distrik', 'Kelurahan/kampung', 'Titik/lokasi rinci']), ('Koordinat', ['Lintang', 'Bujur']),
                  ('Kondisi', ['Keamanan', 'Akses jalan'])],
              [2.4, 2.8, 3.6, 1.7, 1.7, 3.4, 1.8], [''] * 5, kiri=(),
              ket='koordinat dalam derajat desimal; akses jalan T = terbuka, B = terbatas, X = tertutup.')

    # ---- B. dampak
    bagian(d, 'B', 'Dampak')
    sub(d, '1.  Korban jiwa')
    tabel_isi(d, [('Lokasi', ['Distrik', 'Kelurahan/kampung']), ('Meninggal', ['L', 'P']), ('Luka berat', ['L', 'P']),
                  ('Luka ringan', ['L', 'P']), ('Hilang', ['L', 'P']), ('Di antaranya', ['Anak (<18)', 'Lansia (60+)']),
                  ('Medis', ['Dirawat di faskes'])],
              [2.2, 2.8] + [0.95] * 8 + [1.4, 1.4, 2.0], [''] * 5, jumlah=True, kiri=(),
              ket='satuan jiwa; L = laki-laki, P = perempuan.')
    sub(d, '2.  Pengungsian')
    tabel_isi(d, [('Tempat', ['Nama lokasi pengungsian', 'Jenis tempat', 'Distrik / kelurahan']),
                  ('Jumlah pengungsi', ['KK', 'Jiwa', 'L', 'P']),
                  ('Kelompok rentan (jiwa)', ['Bayi (<1)', 'Balita (1-5)', 'Ibu hamil', 'Ibu menyusui', 'Lansia (60+)', 'Disabilitas']),
                  ('Kebutuhan', ['Paling mendesak'])],
              [2.05, 1.5, 1.65, 0.75, 0.9, 0.55, 0.55, 0.9, 1.05, 1.05, 1.6, 1.2, 1.7, 1.95], [''] * 5, jumlah=True, kiri=(0,),
              ket='jenis tempat: gereja, masjid, sekolah, kantor pemerintah, markas TNI/Polri, tenda, rumah keluarga, lainnya.')
    sub(d, '3.  Kerusakan bangunan dan kendaraan')
    objek = ['Rumah', 'Ruko/kios', 'Kantor pemerintah', 'Sekolah', 'Rumah ibadah', 'Fasilitas kesehatan', 'Pasar',
             'Sepeda motor (roda 2)', 'Mobil (roda 4)', 'Jalan/jembatan', 'Lainnya: ............']
    tabel_isi(d, [('Objek', ['Bangunan / kendaraan']),
                  ('Kondisi (unit)', ['Terbakar', 'Rusak berat', 'Rusak sedang', 'Rusak ringan', 'Total']),
                  ('Lokasi', ['Distrik / kelurahan']), ('Kerugian', ['Taksiran (Rp)'])],
              [3.3, 1.6, 1.6, 1.6, 1.6, 1.4, 3.6, 2.7], objek, kiri=(0,),
              ket='satuan unit; satu objek dihitung di satu kondisi saja.')

    # ---- C. penanganan
    bagian(d, 'C', 'Penanganan')
    sub(d, '1.  Kebutuhan barang bantuan')
    keb = ['Bahan makanan dan air bersih', 'Selimut dan alas tidur', 'Pakaian layak pakai', 'Obat-obatan dan layanan kesehatan',
           'Kebutuhan bayi dan balita', 'Kebutuhan ibu hamil dan lansia', 'Tenda/tempat pengungsian sementara',
           'Sanitasi dan kebersihan', 'Lainnya: ............']
    tabel_isi(d, [('Barang', ['Jenis kebutuhan', 'Nama barang', 'Satuan']),
                  ('Jumlah (sesuai satuan)', ['Dibutuhkan', 'Stok BPBD/ Pemda', 'Sudah diterima', 'Masih kurang']),
                  ('Penyaluran', ['Lokasi tujuan', 'Urgensi'])],
              [3.3, 2.1, 1.3, 1.85, 1.6, 1.6, 1.6, 2.45, 1.6], keb, kiri=(0,),
              ket='masih kurang = dibutuhkan dikurangi stok dan yang sudah diterima; urgensi M = mendesak, T = tinggi, S = sedang.')
    sub(d, '2.  Bantuan yang disalurkan hari ini')
    tabel_isi(d, [('Pengirim', ['Instansi pengirim']), ('Barang', ['Nama barang', 'Jumlah', 'Satuan']),
                  ('Penyerahan', ['Lokasi tujuan', 'Nomor berita acara serah terima'])],
              [3.4, 3.8, 1.6, 1.6, 3.6, 3.4], [''] * 5, kiri=())
    sub(d, '3.  Kegiatan penanganan hari ini')
    tabel_isi(d, [('Pelaksana', ['Instansi']), ('Kegiatan', ['Uraian kegiatan', 'Lokasi']),
                  ('Kekuatan yang dikerahkan', ['Personel (orang)', 'Kendaraan/ peralatan'])],
              [3.0, 6.4, 3.2, 1.9, 2.9], [''] * 5, kiri=())

    # ---- D. kendala dan rencana
    bagian(d, 'D', 'Kendala dan Rencana Tindak Lanjut')
    t = d.add_table(rows=2, cols=2); tetap(t, [LEBAR / 2] * 2)
    for j, k in enumerate(['Kendala di lapangan', 'Rencana tindak lanjut besok']):
        c = t.rows[0].cells[j]; arsir(c, KEPALA); isi_sel(c, k, PT_TABEL, True)
    tinggi(t.rows[1], 3.0); utuh(t)
    para(d, sesudah=2)

    d.core_properties.title = 'Template Laporan Harian Pendataan Bencana Sosial per Kabupaten/Kota'
    d.core_properties.author = 'BNPB'
    KELUAR.parent.mkdir(exist_ok=True)
    d.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
