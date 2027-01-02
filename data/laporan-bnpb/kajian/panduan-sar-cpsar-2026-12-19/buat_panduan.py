"""Panduan belajar radar satelit untuk staf BNPB: SAR, polarisasi, CP-SAR, teknik olah, JMRSLPro, cara membaca peta.
Pemilik 19 Des 2026 (Revisi 2): "judulnya bukan panduan belajar, yg general aja".
Revisi 3: "judulnya to the point aja, jangan verbose".
Revisi 4: judul bab dan subbab dipersingkat ("bertele2 ini judulnya").
Revisi 5 (21 Des 2026): 12 diagram dari buat_gambar.py ("coba tambahkan ilustrasi, gambar, atau diagram").

Pemilik 19 Des 2026: "coba buat dokumen panduan untuk belajar: apa itu SAR, apa itu CP-SAR, dst.
Outcomenya bisa memahami apa ini. Pakai bahasa yang medium, jangan terlalu susah. Bikin docx".
Bahan: paparan JMRSL dan PT HGS untuk BNPB (Desember 2026), halaman kejadian Sentinel Asia, dan pengetahuan umum SAR.

    py -3.14 data/laporan-bnpb/kajian/panduan-sar-cpsar-2026-12-19/buat_panduan.py
"""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
KELUAR = SINI / 'Revisi 5' / 'SAR dan CP-SAR.docx'
GAMBAR = SINI / 'gambar'
LOGO_BNPB = AKAR / 'data/kajian-bnpb/skill/surat-bnpb/assets/logo-bnpb.png'
LOGO_KRIS = AKAR / 'data/laporan-bnpb/generator/sampul/media/kris-logo.png'

F = 'Arial'
HITAM = '000000'
KEPALA = 'D9D9D9'
LEMBUT = 'F2F2F2'
PT_ISI, PT_TABEL = 11, 9.5
LEBAR = 16.0  # A4, margin 2,5 cm

d = Document()
_bm = [0]


# ---------- atom ----------
def huruf(run, pt=PT_ISI, tebal=False, miring=False, warna=HITAM):
    run.font.name = F
    run.font.size = Pt(pt)
    run.font.bold = tebal
    run.font.italic = miring
    run.font.color.rgb = RGBColor.from_string(warna)
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    return run


def isi_teks(p, teks, pt=PT_ISI, tebal_dasar=False):
    """Teks dengan **tebal** sederhana."""
    bagian = teks.split('**')
    for i, b in enumerate(bagian):
        if b:
            huruf(p.add_run(b), pt, tebal=tebal_dasar or (i % 2 == 1))
    return p


def para(teks='', pt=PT_ISI, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sebelum=0, sesudah=6, tebal=False):
    p = d.add_paragraph()
    p.alignment = rata
    f = p.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(sebelum), Pt(sesudah), 1.15
    if teks:
        isi_teks(p, teks, pt, tebal)
    return p


def bookmark(p, nama):
    _bm[0] += 1
    a = OxmlElement('w:bookmarkStart')
    a.set(qn('w:id'), str(_bm[0])); a.set(qn('w:name'), nama)
    b = OxmlElement('w:bookmarkEnd'); b.set(qn('w:id'), str(_bm[0]))
    p._p.insert(1, a); p._p.append(b)


def judul_bab(teks, nama, level=1):
    p = d.add_paragraph(style=f'Heading {level}')
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    f = p.paragraph_format
    f.space_before = Pt(18 if level == 1 else 10)
    f.space_after = Pt(6 if level == 1 else 4)
    f.keep_with_next = True
    huruf(p.add_run(teks), 14 if level == 1 else 12, tebal=True)
    bookmark(p, nama)
    return p


def butir(teks, nomor=None):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    f = p.paragraph_format
    f.left_indent, f.first_line_indent = Cm(0.9), Cm(-0.6)
    f.space_after, f.line_spacing = Pt(3), 1.15
    isi_teks(p, (f'{nomor}.' if nomor else '–') + '\t' + teks)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
    return p


def arsir(sel, hexa):
    tc = sel._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    tc.append(sh)


def kunci_lebar(t, lebar):
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    for i, w in enumerate(lebar):
        t.columns[i].width = Cm(w)
        for s in t.columns[i].cells:
            s.width = Cm(w)
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        e = OxmlElement('w:cantSplit'); e.set(qn('w:val'), 'true'); trPr.append(e)


def ulang_kepala(baris):
    trPr = baris._tr.get_or_add_trPr()
    e = OxmlElement('w:tblHeader'); e.set(qn('w:val'), 'true'); trPr.append(e)


def tabel(kepala, isi, lebar, ket=None, rata_isi=None):
    t = d.add_table(rows=1, cols=len(kepala))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    k = LEBAR / sum(lebar)
    lebar = [w * k for w in lebar]
    for i, h in enumerate(kepala):
        s = t.rows[0].cells[i]
        s.width = Cm(lebar[i]); arsir(s, KEPALA)
        s.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = s.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
        huruf(p.add_run(h), PT_TABEL, tebal=True)
    ulang_kepala(t.rows[0])
    for baris in isi:
        r = t.add_row()
        for i, v in enumerate(baris):
            s = r.cells[i]; s.width = Cm(lebar[i])
            s.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = s.paragraphs[0]
            p.alignment = (rata_isi[i] if rata_isi else (WD_ALIGN_PARAGRAPH.LEFT))
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
            isi_teks(p, v, PT_TABEL)
    kunci_lebar(t, lebar)
    if ket:
        para('Keterangan: ' + ket, pt=9, sebelum=3, sesudah=8)
    else:
        para('', sesudah=4)
    return t


def kotak(judul, baris):
    """Kotak abu lembut untuk rangkuman 'Intinya'."""
    t = d.add_table(rows=1, cols=1); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    s = t.rows[0].cells[0]; s.width = Cm(LEBAR); arsir(s, LEMBUT)
    p = s.paragraphs[0]; p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(2)
    huruf(p.add_run(judul), 10, tebal=True)
    for b in baris:
        q = s.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        q.paragraph_format.left_indent, q.paragraph_format.first_line_indent = Cm(0.5), Cm(-0.4)
        q.paragraph_format.space_after = Pt(2)
        isi_teks(q, '–  ' + b, 10)
    s.paragraphs[-1].paragraph_format.space_after = Pt(5)
    kunci_lebar(t, [LEBAR])
    para('', sesudah=4)


def tautan_dalam(p, teks, nama, pt=PT_ISI, tebal=False):
    h = OxmlElement('w:hyperlink'); h.set(qn('w:anchor'), nama)
    r = p.add_run(teks); huruf(r, pt, tebal)
    h.append(r._r); p._p.append(h)
    return p


_gb = [0]


def gambar(berkas, ket, lebar=14.5):
    p = para(rata=WD_ALIGN_PARAGRAPH.CENTER, sebelum=6, sesudah=2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(GAMBAR / berkas), width=Cm(lebar))
    _gb[0] += 1
    para(f'**Gambar {_gb[0]}.** {ket}', 9, WD_ALIGN_PARAGRAPH.CENTER, sesudah=10)


def pisah_halaman():
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def nomor_halaman(p):
    r = p.add_run(); huruf(r, 9)
    for jenis, teks in (('begin', None), (None, 'PAGE'), ('end', None)):
        if jenis:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), jenis); r._r.append(e)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = teks; r._r.append(e)


# ---------- halaman ----------
sek = d.sections[0]
sek.page_width, sek.page_height = Cm(21), Cm(29.7)
sek.left_margin = sek.right_margin = Cm(2.5)
sek.top_margin, sek.bottom_margin = Cm(2.2), Cm(2.2)
gaya = d.styles['Normal']; gaya.font.name = F; gaya.font.size = Pt(PT_ISI)
gaya.element.rPr.rFonts.set(qn('w:eastAsia'), F)
for lv in (1, 2):
    g = d.styles[f'Heading {lv}']; g.font.name = F; g.font.color.rgb = RGBColor(0, 0, 0)
    g.element.rPr.rFonts.set(qn('w:eastAsia'), F)

# kop: logo BNPB kiri, nama lembaga tengah, logo KRIS kanan
kop = sek.header
tk = kop.add_table(rows=1, cols=3, width=Cm(LEBAR))
LEBAR_KOP = (2.6, 10.6, 2.8)
p = tk.rows[0].cells[0].paragraphs[0]; p.add_run().add_picture(str(LOGO_BNPB), height=Cm(1.5))
p = tk.rows[0].cells[1].paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
huruf(p.add_run('BADAN NASIONAL PENANGGULANGAN BENCANA'), 11, tebal=True)
tk.rows[0].cells[1].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
p = tk.rows[0].cells[2].paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p.add_run().add_picture(str(LOGO_KRIS), width=Cm(2.2))
kunci_lebar(tk, LEBAR_KOP)
for s_ in tk.rows[0].cells:
    s_.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
garis = kop.add_paragraph()
pPr = garis._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr'); bw = OxmlElement('w:bottom')
for k_, v_ in (('val', 'single'), ('sz', '12'), ('space', '1'), ('color', '000000')):
    bw.set(qn(f'w:{k_}'), v_)
bdr.append(bw); pPr.append(bdr)
kaki = sek.footer.paragraphs[0]; kaki.alignment = WD_ALIGN_PARAGRAPH.CENTER
nomor_halaman(kaki)

# ---------- sampul ----------
para('', sesudah=60)
para('SAR DAN CP-SAR', 20, WD_ALIGN_PARAGRAPH.CENTER, sesudah=220, tebal=True)
para('Tim Ahli dan Tim Sus IT BNPB', 11, WD_ALIGN_PARAGRAPH.CENTER, sesudah=2, tebal=True)
para('Jakarta, 19 Desember 2026', 11, WD_ALIGN_PARAGRAPH.CENTER)
pisah_halaman()

# ---------- daftar isi ----------
BAB = [
    ('bab0', 'Pengantar'),
    ('bab1', '1. Optik dan Radar'),
    ('bab2', '2. SAR'),
    ('bab3', '3. Pita dan Polarisasi'),
    ('bab4', '4. CP-SAR'),
    ('bab5', '5. Teknik Olah SAR'),
    ('bab6', '6. JMRSLPro'),
    ('bab7', '7. Membaca Peta SAR'),
    ('bab8', '8. Tanggap Darurat'),
    ('bab9', '9. Teknologi PT HGS'),
    ('bab10', '10. Pertanyaan Kunci'),
    ('bab11', '11. Latihan'),
    ('bab12', 'Glosarium'),
    ('bab13', 'Rujukan'),
]
para('DAFTAR ISI', 13, WD_ALIGN_PARAGRAPH.CENTER, sesudah=12, tebal=True)
for nama, teks in BAB:
    p = para(rata=WD_ALIGN_PARAGRAPH.LEFT, sesudah=5)
    tautan_dalam(p, teks, nama)
para('Klik judul untuk melompat ke babnya.', 9, sebelum=8)
pisah_halaman()

# ---------- isi ----------
judul_bab('Pengantar', 'bab0')
para('Dokumen ini menjelaskan teknologi yang dipaparkan JMRSL dan PT HGS kepada BNPB pada Desember 2026: '
     'radar satelit **SAR**, versi khususnya **CP-SAR**, dan perangkat lunak pengolahnya **JMRSLPro**. '
     'Sesudah membaca dokumen ini, pembaca diharapkan mampu:')
for i, t in enumerate([
    'menjelaskan beda citra optik dan citra radar, serta kapan radar lebih berguna;',
    'menjelaskan arti SAR, pita gelombang, dan polarisasi dengan bahasa sendiri;',
    'menjelaskan apa yang membuat CP-SAR berbeda dari SAR biasa, dan sejauh mana teknologinya sudah siap;',
    'membaca peta hasil SAR (genangan, longsor, proksi kerusakan, deformasi) tanpa salah tafsir;',
    'mengajukan pertanyaan yang tepat saat menilai tawaran layanan peta SAR.'], 1):
    butir(t, i)
para('Setiap bab ditutup kotak **Intinya** berisi ringkasan. Istilah teknis yang lebih lazim dalam bahasa Inggris '
     'tetap ditulis Inggris dan dijelaskan di Glosarium. Bab 11 berisi latihan beserta kuncinya.', sebelum=4)

# 1
judul_bab('1. Optik dan Radar', 'bab1')
para('Satelit pengamat bumi bekerja dengan dua cara. **Sensor pasif** seperti kamera biasa: sensor menangkap '
     'cahaya matahari yang dipantulkan permukaan bumi. Contohnya Landsat, Sentinel-2, dan citra yang tampil di Google Earth. '
     '**Sensor aktif** membawa "lampu senter" sendiri: sensor memancarkan gelombang lalu merekam pantulannya. '
     'Radar termasuk sensor aktif, dan gelombang yang radar pakai adalah gelombang mikro, sejenis gelombang yang dipakai oven microwave dan sinyal Wi-Fi.')
para('Perbedaan ini sangat menentukan di Indonesia. Saat banjir, longsor, atau erupsi terjadi, langit hampir selalu '
     'tertutup awan, hujan, asap, atau abu. Kamera optik hanya melihat puncak awan, sedangkan gelombang mikro menembus '
     'awan dan bisa bekerja siang maupun malam.')
gambar('01_optik_radar.png', 'Kamera optik terhalang awan, sedangkan radar menembus awan dan bekerja siang maupun malam.')
tabel(['Aspek', 'Citra optik', 'Citra radar (SAR)'], [
    ['Sumber energi', 'Cahaya matahari (pasif)', 'Gelombang mikro dari sensor sendiri (aktif)'],
    ['Malam hari', 'Tidak bisa', 'Bisa'],
    ['Awan, hujan, asap, abu', 'Terhalang', 'Tembus (hujan sangat lebat masih bisa mengganggu pita pendek)'],
    ['Tampilan', 'Berwarna, mirip foto', 'Hitam-putih berbintik, perlu latihan untuk membacanya'],
    ['Yang terukur', 'Warna dan kecerahan permukaan', 'Kekasaran, kelembapan, bentuk, dan jarak permukaan'],
    ['Kekuatan khusus', 'Mudah ditafsirkan, cocok untuk vegetasi dan warna air', 'Mengukur gerak tanah sampai orde sentimeter; peka air genangan'],
], [3.2, 5.6, 7.2])
kotak('Intinya', [
    'Optik melihat dengan cahaya matahari, radar melihat dengan gelombangnya sendiri.',
    'Radar tetap bekerja saat awan, malam, asap, dan abu, keadaan yang lazim pada hari pertama bencana di Indonesia.',
    'Radar dan optik saling melengkapi, bukan saling menggantikan.'])

# 2
judul_bab('2. SAR', 'bab2')
judul_bab('2.1 Cara Kerja', 'bab2a', 2)
para('**SAR** adalah singkatan dari **Synthetic Aperture Radar**, radar berapertur sintetis. Sensor SAR dipasang di satelit '
     'atau pesawat dan memancarkan denyut gelombang mikro ke arah samping-bawah, bukan tegak lurus ke bawah. '
     'Gelombang itu mengenai permukaan, sebagian kembali ke sensor, dan sensor mencatat dua hal: '
     '**seberapa kuat pantulannya** (amplitudo) dan **kapan gelombang itu kembali** (fase, yang berkaitan dengan jarak).')
para('Pantulan yang kembali ke sensor disebut **hamburan balik** (backscatter), dilambangkan σ⁰ (sigma-nol). '
     'Citra SAR pada dasarnya peta kekuatan hamburan balik: piksel terang berarti banyak gelombang yang kembali, '
     'piksel gelap berarti sedikit.')
gambar('02_geometri_sar.png', 'SAR memandang miring ke samping-bawah dan menyapu satu jalur selebar puluhan sampai ratusan kilometer.', 13)
judul_bab('2.2 Apertur Sintetis', 'bab2b', 2)
para('Ketajaman radar bergantung pada panjang antenanya: makin panjang antena, makin tajam citranya. Untuk mendapat '
     'citra setajam beberapa meter dari orbit, satelit butuh antena sepanjang beberapa kilometer, dan itu mustahil dibawa. '
     'SAR memecahkan masalah ini dengan cara cerdik: satelit terus bergerak, mengirim dan merekam ribuan denyut di sepanjang '
     'lintasannya, lalu komputer menggabungkan semua rekaman itu seolah-olah berasal dari satu antena raksasa. '
     'Antena raksasa "buatan" itulah yang disebut apertur sintetis.')
para('Analoginya seperti memotret panorama dengan ponsel: ponsel digeser pelan sambil mengambil banyak gambar, lalu '
     'perangkat lunak menjahitnya menjadi satu gambar lebar. SAR melakukan hal serupa, tetapi yang dijahit adalah gema gelombang.')
gambar('03_apertur_sintetis.png', 'Satelit merekam satu titik dari banyak posisi di sepanjang lintasan; gabungannya setara antena raksasa.', 13.5)
judul_bab('2.3 Terang dan Gelap', 'bab2c', 2)
gambar('04_hamburan.png', 'Cara empat jenis permukaan memantulkan gelombang radar dan kecerahannya di citra.', 15.5)
tabel(['Permukaan', 'Tampak di citra SAR', 'Alasannya'], [
    ['Air tenang (genangan, danau)', 'Sangat gelap', 'Air memantulkan gelombang menjauh seperti cermin, hampir tidak ada yang kembali'],
    ['Bangunan dan kota', 'Sangat terang', 'Dinding dan tanah membentuk sudut siku yang memantulkan gelombang balik ke sensor (double bounce)'],
    ['Hutan dan kebun', 'Abu-abu sedang', 'Daun dan ranting menghamburkan gelombang ke segala arah'],
    ['Pohon atau rumah yang tergenang', 'Terang sekali', 'Air dan batang pohon atau dinding membentuk pantulan siku'],
    ['Tanah terbuka basah', 'Lebih terang dari tanah kering', 'Air di tanah menaikkan pantulan gelombang mikro'],
    ['Lereng menghadap sensor', 'Terang, tampak memendek', 'Efek geometri karena radar melihat ke samping'],
    ['Lereng membelakangi sensor', 'Hitam (bayangan radar)', 'Gelombang tidak sampai ke lereng itu'],
], [4.2, 3.6, 8.2])
judul_bab('2.4 Keterbatasan', 'bab2d', 2)
for t in [
    '**Speckle**: citra SAR selalu berbintik seperti semut televisi. Bintik ini bawaan cara kerja radar, bukan kerusakan data, dan dikurangi dengan penyaringan.',
    '**Distorsi di daerah bergunung**: karena melihat ke samping, lereng terjal bisa tampak terlipat (layover) atau tertutup bayangan. Hasil di lereng curam perlu hati-hati.',
    '**Jadwal lintasan**: satelit hanya lewat di atas satu tempat tiap beberapa hari. Citra pertama sesudah bencana bisa datang pada hari yang sama atau baru beberapa hari kemudian.',
    '**Perlu pembanding**: kebanyakan analisis bencana membandingkan citra sebelum dan sesudah kejadian, jadi arsip citra lama juga penting.',
    '**Perlu analis terlatih**: citra hitam-putih berbintik mudah disalahtafsirkan oleh orang yang belum terbiasa.']:
    butir(t)
kotak('Intinya', [
    'SAR memancarkan gelombang mikro ke samping dan merekam pantulannya; terang berarti banyak pantulan.',
    '"Apertur sintetis" adalah antena raksasa buatan komputer dari gerakan satelit.',
    'Air tenang gelap, bangunan terang. Prinsip sederhana ini dasar peta genangan dan kerusakan.'])

# 3
judul_bab('3. Pita dan Polarisasi', 'bab3')
judul_bab('3.1 Pita Gelombang', 'bab3a', 2)
para('Radar memakai panjang gelombang yang berbeda-beda, dikelompokkan menjadi **pita** (band) berlabel huruf. '
     'Aturan praktisnya: **gelombang pendek memantul di permukaan, gelombang panjang menembus lebih dalam**. '
     'Pita X melihat pucuk daun, sedangkan pita L bisa menembus tajuk hutan sampai ke batang dan tanah.')
gambar('05_pita.png', 'Makin panjang gelombangnya, makin dalam radar menembus tajuk pohon.', 13)
tabel(['Pita', 'Panjang gelombang', 'Kekuatan', 'Contoh satelit'], [
    ['X', '± 3 cm', 'Citra sangat tajam, cocok untuk kota dan bangunan', 'TerraSAR-X, COSMO-SkyMed, ICEYE'],
    ['C', '± 5,6 cm', 'Serba guna, cocok untuk banjir dan pertanian', 'Sentinel-1 (Eropa), RADARSAT'],
    ['S', '± 10 cm', 'Di antara C dan L', 'NISAR (bersama pita L)'],
    ['L', '± 24 cm', 'Menembus vegetasi, stabil untuk mengukur gerak tanah di daerah tropis berhutan', 'ALOS-2 dan ALOS-4 (Jepang), NISAR'],
    ['P', '± 70 cm', 'Menembus paling dalam, untuk biomassa hutan', 'BIOMASS (Eropa)'],
], [1.4, 2.8, 7.0, 4.8], rata_isi=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
      ket='angka panjang gelombang dibulatkan. JMRSL menyebut laboratoriumnya mengembangkan sensor di pita P, L, C, X, K, dan W.')
para('Pita L penting bagi Indonesia. Di daerah berhutan lebat, pita C sering kehilangan jejak karena daun bergerak '
     'dan berubah antarpengamatan, sedangkan pita L menembus sampai ke tanah sehingga hasil pengukuran gerak tanahnya lebih stabil.')
judul_bab('3.2 Polarisasi', 'bab3b', 2)
para('Gelombang radar bergetar ke satu arah tertentu, dan arah getaran itu disebut **polarisasi**. SAR biasa memakai '
     'polarisasi **linear**: getaran **H** (horizontal, mendatar) atau **V** (vertikal, tegak). Radar bisa mengirim dengan satu arah dan '
     'menerima dengan arah lain, sehingga ada empat kombinasi:')
tabel(['Kode', 'Artinya', 'Peka terhadap'], [
    ['HH', 'Kirim H, terima H', 'Permukaan datar dan struktur tegak seperti bangunan; baik untuk genangan'],
    ['VV', 'Kirim V, terima V', 'Kekasaran permukaan, gelombang air, tanah terbuka'],
    ['HV atau VH', 'Kirim satu arah, terima arah silang', 'Vegetasi, karena daun dan ranting "memutar" arah getaran'],
], [2.4, 4.6, 9.0], rata_isi=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
para('Dengan membandingkan kombinasi itu, analis bisa membedakan air, bangunan, hutan, dan tanah terbuka. Teknik yang '
     'memanfaatkan semua kombinasi ini disebut **polarimetri** atau PolSAR.')
kotak('Intinya', [
    'Pita pendek (X, C) memantul di permukaan; pita panjang (L, P) menembus vegetasi.',
    'Polarisasi adalah arah getaran gelombang. SAR biasa memakai H dan V.',
    'Kombinasi polarisasi membantu membedakan jenis permukaan.'])

# 4
judul_bab('4. CP-SAR', 'bab4')
judul_bab('4.1 Polarisasi Sirkular', 'bab4a', 2)
para('**CP-SAR** singkatan dari **Circularly Polarized Synthetic Aperture Radar**, yaitu SAR berpolarisasi sirkular. '
     'Teknologi ini dikembangkan di laboratorium Prof. Josaphat Tetuko Sri Sumantyo di Chiba University, Jepang.')
para('Pada polarisasi linear, gelombang bergetar maju-mundur pada satu garis. Pada polarisasi sirkular, arah getaran '
     '**berputar seperti spiral** sambil gelombang merambat, seperti ujung tali lompat yang diputar. Putarannya bisa ke kanan '
     '(**RHCP**, right-hand circular polarization) atau ke kiri (**LHCP**). CP-SAR mengirim gelombang berputar ke satu arah, lalu '
     'menerima pantulannya dalam dua arah putaran.')
gambar('06_polarisasi.png', 'Polarisasi linear bergetar pada satu bidang; polarisasi sirkular berputar seperti spiral.', 15.5)
judul_bab('4.2 Keunggulan', 'bab4b', 2)
for i, t in enumerate([
    '**Kebal rotasi Faraday.** Saat menembus ionosfer (lapisan udara bermuatan listrik di ketinggian ratusan kilometer), arah getaran gelombang linear bisa ikut terputar. '
    'Efek ini makin kuat pada gelombang panjang seperti pita L dan pada wilayah dekat khatulistiwa seperti Indonesia, sehingga pembacaan polarisasi menjadi kacau. '
    'Pada gelombang sirkular, putaran tambahan itu hanya menggeser fase dan tidak merusak informasi polarisasinya.',
    '**Tidak rewel soal posisi antena.** Hasil CP-SAR tidak bergantung pada orientasi antena terhadap permukaan. '
    'Ini penting untuk wahana kecil yang bergoyang seperti drone, pesawat ringan, dan mikrosatelit.',
    '**Informasi baru.** Pantulan gelombang sirkular berbentuk elips. Bentuk elips itu memberi tiga ukuran baru: '
    '**rasio aksial** (sumbu panjang dibagi sumbu pendek), **elipsitas** (seberapa pipih elipsnya, dipengaruhi kekasaran dan kelembapan), '
    'dan **sudut kemiringan** (arah elips, dipengaruhi struktur seperti bangunan dan barisan tanaman).',
    '**Antena ringan dan ringkas.** JMRSL memakai antena mikrostrip sirkular yang tipis, sehingga cocok dipasang di wahana kecil.'], 1):
    butir(t, i)
gambar('07_elips.png', 'Pantulan gelombang sirkular berbentuk elips; bentuk dan arah elips itu menjadi ukuran baru CP-SAR.', 13)
judul_bab('4.3 Wahana dan Kesiapan', 'bab4c', 2)
para('Menurut paparan JMRSL dan PT HGS, CP-SAR dikembangkan untuk empat jenis wahana. Tingkat kesiapannya tidak sama, '
     'dan pembaca perlu membedakan alat yang sudah pernah terbang dari alat yang masih berupa rancangan.')
gambar('08_wahana.png', 'Empat wahana CP-SAR menurut ketinggian dan tingkat kesiapannya.', 12.5)
tabel(['Wahana', 'Ketinggian dan cakupan', 'Yang tercatat di paparan', 'Kesiapan'], [
    ['Drone (UAV) JX-1', '1–4 km, lokal dan cepat', 'Wahana uji CP-SAR pita L 1,27 GHz, muatan sensor 25 kg', 'Wahana uji'],
    ['Pesawat (misi Hinotori)', 'Beberapa km, setingkat kabupaten/kota', 'Hinotori-C1 dan X1 (2017); Hinotori-C2 CP-SAR pita C di pesawat CN235MPA, uji terbang 14–15 Maret 2018 di Sulawesi Selatan', 'Sudah diuji terbang'],
    ['HAPS (program STRATOS)', '18–22 km, pemantauan menerus 1–6 bulan', 'Wahana di stratosfer dengan CP-SAR enam pita', 'Target rancangan'],
    ['Mikrosatelit', 'Orbit rendah, nasional', 'Kelas 150 kg, pita L, antena jaring yang dibentangkan; konsep konstelasi bersama LAPAN (kini BRIN)', 'Konsep dan purwarupa antena'],
], [3.2, 3.6, 6.4, 2.8], rata_isi=[WD_ALIGN_PARAGRAPH.LEFT] * 3 + [WD_ALIGN_PARAGRAPH.CENTER],
      ket='kolom Kesiapan disimpulkan tim dari kata-kata di paparan ("wahana uji", "uji terbang", "target rancangan", "konsep"). Paparan tidak menyebut satelit CP-SAR yang sudah beroperasi di orbit.')
para('Akibatnya, peta bencana yang JMRSL tampilkan selama ini (Aceh, Lewotobi, Flores, dan lain-lain) **dibuat dari satelit SAR '
     'biasa** seperti ALOS-2, ALOS-4, dan Sentinel-1, bukan dari CP-SAR. CP-SAR adalah teknologi pengembangan; JMRSLPro adalah '
     'perangkat lunak yang dipakai sekarang. Keduanya sering disebut bersamaan, padahal tingkat kesiapannya berbeda.')
kotak('Intinya', [
    'CP-SAR adalah SAR yang gelombangnya berputar (sirkular), bukan bergetar lurus (linear).',
    'Keunggulannya: tahan gangguan ionosfer di khatulistiwa, cocok untuk wahana kecil yang bergoyang, dan memberi ukuran permukaan baru.',
    'CP-SAR sudah diuji di drone dan pesawat; versi HAPS dan satelit masih rancangan. Peta bencana JMRSL saat ini memakai satelit SAR biasa.'])

# 5
judul_bab('5. Teknik Olah SAR', 'bab5')
para('Citra SAR mentah belum bisa langsung dipakai untuk mengambil keputusan. Analis mengolahnya dengan beberapa teknik, '
     'dan tiap teknik menjawab pertanyaan yang berbeda.')
judul_bab('5.1 Perubahan Hamburan Balik', 'bab5a', 2)
para('Analis membandingkan kecerahan citra sebelum dan sesudah kejadian. Sawah atau permukiman yang berubah dari abu-abu menjadi '
     'gelap kemungkinan besar tergenang. Lereng hijau yang berubah drastis bisa menandakan longsor atau timbunan abu. '
     'Teknik ini menjadi dasar **peta genangan** dan **peta longsor**.')
gambar('10_perubahan.png', 'Ilustrasi sintetis peta genangan dari citra SAR sebelum dan sesudah banjir.', 15.5)
judul_bab('5.2 Koherensi', 'bab5b', 2)
para('Koherensi mengukur seberapa mirip "sidik jari" gelombang dari dua pengamatan, dari 0 (berubah total) sampai 1 (sama persis). '
     'Bangunan yang utuh memberi pantulan yang stabil sehingga koherensinya tinggi. Bila bangunan runtuh atau tertimbun, '
     'koherensinya turun. Penurunan koherensi dipakai sebagai **proksi kerusakan**, yaitu petunjuk tidak langsung bahwa di area itu kemungkinan ada kerusakan. '
     'Proksi bukan hitungan rumah rusak: vegetasi yang tumbuh, tanah yang dibajak, atau hujan juga bisa menurunkan koherensi.')
judul_bab('5.3 InSAR dan DInSAR', 'bab5c', 2)
para('**InSAR** (Interferometric SAR) membandingkan **fase** gelombang dari dua pengamatan di tempat yang sama. Fase adalah posisi '
     'gelombang dalam satu putaran. Bila tanah naik atau turun sedikit saja, jarak ke satelit berubah dan fasenya bergeser. '
     'Hasilnya berupa pola pita warna-warni yang disebut **interferogram**; tiap satu putaran warna setara perubahan jarak '
     'setengah panjang gelombang, sekitar 2,8 cm untuk pita C dan sekitar 12 cm untuk pita L.')
gambar('09_insar.png', 'Kiri: tanah yang naik memperpendek jarak ke satelit. Kanan: contoh sintetis interferogram dari penggembungan gunung api.', 15.5)
para('**DInSAR** (Differential InSAR) membuang pengaruh bentuk muka bumi memakai model elevasi (DEM) sehingga yang tersisa hanya '
     'perubahan. DInSAR dipakai untuk mengukur gerak tanah akibat gempa, penggembungan gunung api, dan longsor, sampai orde sentimeter. '
     'Gerak yang terukur adalah gerak **searah pandang satelit** (line of sight, LOS), bukan langsung naik-turun. Dengan menggabungkan '
     'lintasan orbit naik dan orbit turun, analis bisa memisahkan komponen vertikal dan timur-barat.')
judul_bab('5.4 PSInSAR', 'bab5d', 2)
para('**PSInSAR** (Persistent Scatterer InSAR) memakai puluhan citra selama berbulan-bulan sampai bertahun-tahun dan hanya memilih titik '
     'yang pantulannya selalu stabil, seperti atap, tiang, dan batu. Teknik ini mengukur gerak yang sangat lambat, sampai milimeter per tahun. '
     'Contohnya penurunan muka tanah di kota pesisir seperti Jakarta dan Semarang, serta gerak lereng sebelum longsor.')
judul_bab('5.5 Teknik Lain', 'bab5e', 2)
for t in [
    '**Polarimetri (PolSAR)**: memakai semua kombinasi polarisasi untuk memetakan tutupan lahan.',
    '**Model sesar**: dari pola gerak tanah, analis memperkirakan letak, arah, dan besar pergeseran sesar penyebab gempa (contohnya model Okada).',
    '**Pixel offset**: melacak pergeseran besar beberapa meter, misalnya massa longsor yang bergerak jauh, yang terlalu besar untuk InSAR.']:
    butir(t)
tabel(['Pertanyaan di lapangan', 'Teknik', 'Jenis bencana'], [
    ['Di mana genangan?', 'Perubahan hamburan balik', 'Banjir, rob'],
    ['Di mana longsor dan timbunan abu?', 'Perubahan hamburan balik, pixel offset', 'Longsor, erupsi'],
    ['Di mana kemungkinan bangunan rusak?', 'Koherensi (proksi kerusakan)', 'Gempa, banjir bandang, erupsi'],
    ['Berapa sentimeter tanah bergeser?', 'DInSAR', 'Gempa, gunung api'],
    ['Seberapa cepat tanah turun tiap tahun?', 'PSInSAR', 'Amblesan kota pesisir, lereng'],
    ['Apa tutupan lahannya?', 'Polarimetri', 'Perencanaan, kajian risiko'],
], [5.6, 5.4, 5.0])
kotak('Intinya', [
    'Kecerahan dipakai untuk genangan dan longsor; koherensi untuk proksi kerusakan; fase untuk gerak tanah.',
    'Proksi kerusakan adalah petunjuk, bukan jumlah rumah rusak.',
    'Gerak tanah dari DInSAR diukur searah pandang satelit; dua arah orbit diperlukan untuk memisahkan naik-turun dan geser.'])

# 6
judul_bab('6. JMRSLPro', 'bab6')
para('**JMRSLPro** adalah perangkat lunak yang JMRSL kembangkan dalam bahasa pemrograman Python untuk mengolah citra SAR dari data mentah '
     'sampai menjadi peta. Paparan menyebut versi operasionalnya Ver.31 dan lisensi bisnisnya disalurkan lewat PT Herdento Global Solusi. '
     'Buku pendampingnya berjudul *SAR Image Processing with Python* (CRC Press).')
gambar('11_alur_jmrslpro.png', 'Enam langkah JMRSLPro dari data mentah sampai peta.', 14)
tabel(['Langkah', 'Yang dikerjakan', 'Penjelasan singkat'], [
    ['1. Data', 'Mengambil data mentah dan data siap olah', 'Dari JAXA (ALOS-2, ALOS-4) atau lewat Sentinel Asia'],
    ['2. Fokus', 'Membentuk citra dan mengkalibrasi', 'Menjahit ribuan gema menjadi citra tajam (apertur sintetis)'],
    ['3. Koregistrasi', 'Menumpuk citra sebelum dan sesudah', 'Menyamakan posisi tiap piksel agar bisa dibandingkan'],
    ['4. Analisis', 'Menjalankan teknik di Bab 5', 'InSAR, DInSAR, polarimetri, perubahan hamburan balik'],
    ['5. Koreksi', 'Membuang gangguan', 'Bentuk muka bumi dari DEM, gangguan uap air atmosfer dari data cuaca ERA5 atau GACOS'],
    ['6. Peta', 'Menyusun keluaran siap pakai', 'Ditambah jalan dan bangunan OpenStreetMap, statistik per wilayah'],
], [2.6, 5.4, 8.0])
para('Keluaran yang dijanjikan meliputi peta siap cetak (JPEG atau PDF), GeoTIFF, KMZ untuk Google Earth, shapefile untuk aplikasi GIS, '
     'dan CSV berisi statistik per wilayah. Setiap peta memuat legenda berbahasa Indonesia, sumber data, dan tanggal pengamatan.')
kotak('Intinya', [
    'JMRSLPro mengubah data satelit SAR menjadi peta genangan, longsor, proksi kerusakan, dan gerak tanah.',
    'JMRSLPro dipakai untuk data satelit SAR biasa yang ada sekarang; CP-SAR adalah sensor, JMRSLPro adalah pengolah.',
    'Keluarannya bisa langsung masuk aplikasi GIS dan Google Earth.'])

# 7
judul_bab('7. Membaca Peta SAR', 'bab7')
para('Peta SAR terlihat meyakinkan, tetapi setiap angka di dalamnya punya batas. Periksa tujuh hal berikut setiap kali menerima peta SAR.')
for i, t in enumerate([
    '**Satelit dan tanggal.** Cari nama satelit serta tanggal citra sebelum dan sesudah. Citra "sesudah" yang diambil seminggu setelah kejadian tidak lagi menggambarkan puncak banjir.',
    '**Jenis angka.** Bedakan "genangan terdeteksi", "kandidat longsor", dan "proksi kerusakan". Ketiganya perkiraan dari satelit, bukan hasil hitung di lapangan.',
    '**Label hasil awal.** Peta yang berlabel hasil awal (preliminary) belum diverifikasi lapangan.',
    '**Daerah yang dikeluarkan.** Contohnya lereng di atas 20 derajat yang dikeluarkan dari kelas kerusakan karena distorsi geometri radar. Daerah yang dikeluarkan berarti tidak terukur, bukan tidak rusak.',
    '**Bangunan dan jalan.** Jumlah bangunan dan panjang jalan "di area terdampak" biasanya dihitung dari OpenStreetMap, yang di banyak daerah Indonesia belum lengkap.',
    '**Ukuran galat.** Untuk peta gerak tanah, lihat rentang derau. Contohnya peta DInSAR Lewotobi Juni 2025 yang menulis "tidak ada deformasi di atas derau (−2,6 sampai 2,0 cm)", artinya gerak yang lebih kecil dari itu tidak bisa dibedakan dari gangguan.',
    '**Pembanding.** Bandingkan dengan laporan BPBD, data petugas, dan peta dari sumber lain. Angka antarsumber disandingkan, tidak dijumlahkan.'], 1):
    butir(t, i)
judul_bab('Contoh: Aceh 2025', 'bab7a', 2)
para('Paparan JMRSL menampilkan hasil berikut untuk kejadian ini, dengan data ALOS-2 PALSAR-2 (JAXA), ResourceSat-2A (ISRO), dan FORMOSAT-5 (TASA) lewat Sentinel Asia:')
tabel(['Angka di paparan', 'Cara membacanya dengan benar'], [
    ['6.440 ha genangan banjir, ditambah 690 ha vegetasi tergenang', 'Luas air yang terdeteksi radar pada tanggal citra sesudah; genangan yang sudah surut sebelum satelit lewat tidak tercatat'],
    ['390 ha longsor di 275 lokasi, ditambah 180 ha debris', 'Kandidat longsor dari perubahan citra; perlu pengecekan lapangan atau citra optik'],
    ['± 4.000 bangunan di area terdampak', 'Bangunan OpenStreetMap yang berada di dalam area terdeteksi, bukan jumlah bangunan rusak'],
    ['61 km jalan utama terdampak', 'Panjang jalan OpenStreetMap yang melintasi area terdeteksi, bukan panjang jalan putus'],
], [6.4, 9.6])
kotak('Intinya', [
    'Selalu cek satelit, tanggal, dan jenis angka sebelum mengutip peta SAR.',
    'Daerah yang tidak terukur bukan berarti aman atau nol.',
    '"Di area terdampak" berbeda dengan "rusak".'])

# 8
judul_bab('8. Tanggap Darurat', 'bab8')
para('Saat bencana besar, negara terdampak bisa meminta citra satelit lewat jaringan internasional. Untuk kawasan Asia-Pasifik, jaringan '
     'utamanya adalah **Sentinel Asia**, yang dipimpin JAXA dan beranggotakan badan antariksa, lembaga penanggulangan bencana, dan universitas. '
     'BNPB tercatat sebagai anggota Joint Project Team Sentinel Asia, bersama BRIN, BIG, dan ITB. Untuk kejadian sangat besar, permintaan bisa '
     'dinaikkan ke **International Charter Space and Major Disasters**, jaringan badan antariksa sedunia.')
para('Tiga kejadian di Indonesia memperlihatkan seberapa cepat citra SAR pertama tersedia sesudah kejadian, menurut halaman kejadian Sentinel Asia:')
tabel(['Kejadian', 'Tanggal kejadian', 'Pemohon', 'Citra SAR pertama sesudah kejadian'], [
    ['Erupsi Lewotobi Laki-laki', '17 Juni 2025', 'BRIN', 'EOS-04 (ISRO), 21 Juni 2025; ALOS-2, 27 Juni 2025'],
    ['Banjir dan longsor Sumatra', '28 November 2025', 'BRIN', 'Sentinel-1, 28 November 2025; ALOS-2, 2 Desember 2025'],
    ['Gempa M7,7 Flores', '15 Agustus 2026', 'BRIN', 'Sentinel-1 dan EOS-04, 18 Agustus 2026; ALOS-4, 23 Agustus 2026'],
], [3.8, 3.0, 2.0, 7.2], rata_isi=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
      ket='peta jadi dari berbagai pembuat produk (EOS Singapura, AIT, JAXA, BRIN, dan universitas) terbit beberapa hari sesudah citra diterima.')
gambar('12_linimasa.png', 'Jarak hari dari kejadian sampai citra SAR pertama pada tiga kejadian di Indonesia.', 14.5)
para('Pelajarannya: pada tiga contoh itu citra satelit SAR pertama datang **pada hari yang sama sampai empat hari** sesudah kejadian, bergantung jadwal lintasan. Celah inilah yang ingin diisi '
     'CP-SAR di drone atau pesawat, yang bisa diterbangkan ke lokasi prioritas tanpa menunggu satelit lewat. Namun pesawat dan drone survei '
     'udara di Indonesia memerlukan izin, dan wahana atau pihak asing menambah syarat perizinan.')
kotak('Intinya', [
    'Sentinel Asia adalah jalur utama BNPB untuk mendapat citra satelit saat bencana; BNPB anggotanya.',
    'Pada tiga contoh di Indonesia, citra SAR pertama datang pada hari yang sama sampai empat hari sesudah kejadian.',
    'Wahana udara bisa lebih cepat, tetapi membutuhkan izin terbang dan izin keamanan.'])

# 9
judul_bab('9. Teknologi PT HGS', 'bab9')
para('Selain SAR, PT HGS memaparkan tiga teknologi lain. Ketiganya berbeda bidang dari SAR dan menurut paparan masih berstatus prototipe atau pilot.')
tabel(['Teknologi', 'Gagasannya', 'Status di paparan'], [
    ['Weather Modification (unit darat)', 'Truk berisi generator uap air dan penyembur aerosol (biomassa jerami atau garam) untuk membantu pembentukan tetes awan di daerah rendah, jangkauan 300–500 m', 'Prototipe, desain sementara'],
    ['AI Disaster', 'Platform web yang mengolah data satelit dan sensor menjadi peta zona bahaya empat tingkat dan rute evakuasi', 'Pilot di Chiba, Jepang; perlu dilatih ulang dengan data Indonesia'],
    ['Turbulence', 'Indeks potensi turbulensi 0–100 dari enam indikator citra Himawari, diperbarui tiap 10 menit, untuk perencanaan sorti udara bantuan', 'Prototipe; integrasi radar cuaca dan prakiraan masih rencana'],
], [3.6, 8.4, 4.0])
para('Untuk ketiganya, BNPB perlu menanyakan bukti hasil di Indonesia sebelum menilai manfaatnya. Untuk layanan cuaca penerbangan, '
     'BMKG tetap pemegang kewenangan; paparan HGS sendiri menyebut teknologinya sebagai pelengkap, bukan pengganti.')

# 10
judul_bab('10. Pertanyaan Kunci', 'bab10')
para('Dokumen ini disusun agar staf BNPB bisa berdiskusi setara dengan penyedia teknologi. Pertanyaan berikut membantu memisahkan '
     'kemampuan yang sudah terbukti dari janji.')
for i, t in enumerate([
    '**Ketepatan**: berapa persen genangan, longsor, atau kerusakan di peta yang terbukti benar saat dicek di lapangan pada kejadian di Indonesia?',
    '**Kecepatan**: berapa jam sejak citra diterima sampai peta sampai ke BNPB, dan siapa yang menjamin waktu itu?',
    '**Sumber data**: citra apa yang dipakai, dan bolehkah data dari Sentinel Asia dipakai untuk layanan berbayar?',
    '**Tempat data**: di mana data wilayah Indonesia diolah dan disimpan, dan siapa yang memegang salinannya?',
    '**Kesiapan alat**: apakah alat yang ditawarkan sudah beroperasi, sudah diuji, atau masih rancangan?',
    '**Kemandirian**: setelah pelatihan, bisakah analis BNPB membuat peta sendiri tanpa bergantung pada penyedia?',
    '**Biaya dan lisensi**: berapa harga lisensi, pelatihan, dan layanan per kejadian, dan apa yang terjadi bila kontrak berakhir?',
    '**Legalitas**: apa dasar hukum kerja sama, siapa pihak Indonesia yang bertanggung jawab, dan izin apa yang diperlukan untuk penerbangan sensor?'], 1):
    butir(t, i)
kotak('Intinya', [
    'Teknologi yang bagus di paparan belum tentu terbukti di lapangan Indonesia.',
    'Ketepatan, kecepatan, tempat data, dan kemandirian adalah empat pertanyaan pertama.'])

# 11
judul_bab('11. Latihan', 'bab11')
para('Jawab pertanyaan berikut tanpa melihat bab sebelumnya, lalu cocokkan dengan kunci di bawahnya.')
SOAL = [
    ('Kenapa radar tetap bisa memotret saat banjir sedang terjadi dan langit tertutup awan?',
     'Radar memancarkan gelombang mikro sendiri, dan gelombang mikro menembus awan serta bekerja siang dan malam.'),
    ('Di citra SAR, genangan air tampak terang atau gelap? Kenapa?',
     'Gelap, karena air tenang memantulkan gelombang menjauh dari sensor seperti cermin.'),
    ('Apa arti "apertur sintetis"?',
     'Antena raksasa buatan yang komputer bentuk dari ribuan rekaman selama satelit bergerak.'),
    ('Pita mana yang lebih cocok untuk mengukur gerak tanah di hutan tropis, C atau L?',
     'Pita L, karena gelombangnya lebih panjang dan menembus tajuk hutan sampai ke tanah.'),
    ('Apa beda polarisasi linear dan sirkular?',
     'Linear bergetar lurus pada satu arah (H atau V); sirkular berputar seperti spiral ke kanan atau ke kiri.'),
    ('Sebutkan dua keunggulan CP-SAR.',
     'Kebal rotasi Faraday di ionosfer dan tidak bergantung pada posisi antena; juga memberi ukuran baru dari elips polarisasi.'),
    ('Apakah peta banjir Aceh 2025 dari JMRSL dibuat dengan CP-SAR?',
     'Tidak. Peta itu dibuat dari satelit SAR biasa (ALOS-2 dan lainnya) lewat Sentinel Asia, lalu diolah dengan JMRSLPro.'),
    ('Apa arti "proksi kerusakan"?',
     'Petunjuk tidak langsung adanya kerusakan dari penurunan koherensi radar; bukan jumlah rumah rusak.'),
    ('Teknik apa yang dipakai untuk mengukur penurunan tanah Jakarta tiap tahun?',
     'PSInSAR, yang memakai banyak citra selama bertahun-tahun.'),
    ('Peta menyebut "± 4.000 bangunan di area terdampak". Apakah itu berarti 4.000 bangunan rusak?',
     'Tidak. Itu jumlah bangunan OpenStreetMap yang berada di dalam area terdeteksi; kerusakannya perlu dicek terpisah.'),
]
for i, (s, _) in enumerate(SOAL, 1):
    butir(s, i)
para('Kunci jawaban', 12, WD_ALIGN_PARAGRAPH.LEFT, sebelum=10, sesudah=4, tebal=True)
for i, (_, j) in enumerate(SOAL, 1):
    butir(j, i)

# glosarium
pisah_halaman()
judul_bab('Glosarium', 'bab12')
tabel(['Istilah', 'Arti'], [
    ['Amplitudo', 'Kekuatan pantulan gelombang yang kembali ke sensor'],
    ['Backscatter (hamburan balik, σ⁰)', 'Bagian gelombang yang dipantulkan kembali ke arah sensor'],
    ['CP-SAR', 'Circularly Polarized SAR, SAR yang memakai gelombang berpolarisasi sirkular'],
    ['DEM', 'Digital Elevation Model, peta ketinggian muka bumi, misalnya SRTM dan AW3D30'],
    ['DInSAR', 'Differential InSAR, InSAR yang sudah dibersihkan dari pengaruh bentuk muka bumi untuk mengukur perubahan'],
    ['Double bounce', 'Pantulan dua kali (tanah lalu dinding) yang membuat bangunan tampak sangat terang'],
    ['Fase', 'Posisi gelombang dalam satu putaran; berubah bila jarak ke sensor berubah'],
    ['HAPS', 'High Altitude Platform Station, wahana yang melayang di stratosfer pada ketinggian sekitar 20 km'],
    ['InSAR', 'Interferometric SAR, teknik membandingkan fase dua citra SAR'],
    ['Interferogram', 'Gambar pola pita warna hasil InSAR yang menunjukkan perubahan jarak'],
    ['Ionosfer', 'Lapisan atmosfer atas yang bermuatan listrik dan bisa memutar arah getaran gelombang'],
    ['Koherensi', 'Ukuran kemiripan dua pengamatan radar, dari 0 sampai 1'],
    ['Koregistrasi', 'Penumpukan dua citra agar setiap pikselnya menunjuk tempat yang sama'],
    ['Layover', 'Distorsi radar ketika puncak lereng tampak lebih dekat ke sensor daripada kakinya'],
    ['LOS', 'Line of sight, arah pandang dari sensor ke permukaan'],
    ['PolSAR', 'Polarimetric SAR, pengolahan yang memakai semua kombinasi polarisasi'],
    ['Polarisasi', 'Arah getaran gelombang: linear (H, V) atau sirkular (RHCP, LHCP)'],
    ['Proksi', 'Petunjuk tidak langsung yang dipakai bila ukuran langsung tidak tersedia'],
    ['PSInSAR', 'Persistent Scatterer InSAR, InSAR dari banyak citra untuk gerak sangat lambat'],
    ['Rotasi Faraday', 'Putaran arah getaran gelombang linear saat menembus ionosfer'],
    ['SAR', 'Synthetic Aperture Radar, radar berapertur sintetis'],
    ['Sentinel Asia', 'Jaringan Asia-Pasifik yang dipimpin JAXA untuk berbagi citra satelit saat bencana'],
    ['Speckle', 'Bintik-bintik bawaan pada citra radar'],
    ['UAV', 'Unmanned Aerial Vehicle, pesawat tanpa awak atau drone'],
], [5.0, 11.0])

judul_bab('Rujukan', 'bab13')
for i, t in enumerate([
    'Sumantyo, J.T.S., JMRSL Chiba University, dan PT Herdento Global Solusi. Paparan "Teknologi CP-SAR dan JMRSLPro" untuk BNPB, Desember 2026.',
    'JMRSL Observer, Josaphat Microwave Remote Sensing Laboratory, Chiba University (diakses 12 Desember 2026).',
    'Sentinel Asia, halaman Emergency Observation untuk erupsi Lewotobi Laki-laki (Juni 2025), banjir dan longsor Sumatra (November 2025), dan gempa Flores (Agustus 2026), serta daftar anggota Joint Project Team (diakses 12 Desember 2026).',
    'Sentinel Asia, Training on SAR Data Analysis for Disaster Mapping and Damage Assessment in Indonesia, 16–18 Juni 2025.',
    'Peraturan Pemerintah Nomor 11 Tahun 2018 tentang Tata Cara Penyelenggaraan Kegiatan Penginderaan Jauh.',
    'Moreira, A. et al. (2013). A Tutorial on Synthetic Aperture Radar. IEEE Geoscience and Remote Sensing Magazine, 1(1), 6–43.',
    'Flores-Anderson, A.I. et al. (2019). The SAR Handbook: Comprehensive Methodologies for Forest Monitoring and Biomass Estimation. SERVIR, NASA.'], 1):
    butir(t, i)

KELUAR.parent.mkdir(parents=True, exist_ok=True)
d.save(KELUAR)
print(KELUAR)
