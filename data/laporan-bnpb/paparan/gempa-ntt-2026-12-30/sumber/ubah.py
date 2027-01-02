"""Sunting langsung paparan gempa NTT 29 Des 2026: slide 3 (keterangan), slide 5 (gambar), slide baru 7 dan 8, logo KRIS.
Pakai: python ubah.py <masukan.pptx> <keluaran.pptx> <kris-logo.png>"""
import io, sys
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.util import Emu

src, out, logo = sys.argv[1:4]
p = Presentation(src)
pic = p.slides[4].shapes[0]
im = Image.open(io.BytesIO(pic.image.blob)).convert('RGB'); asli = im.copy()
K = im.width / 1920
B = lambda *b: tuple(round(v * K) for v in b)          # koordinat dalam skala 1920x1080

def hapus(*b):
    """Isi kotak dengan peralihan warna dari baris tepat di atas ke baris tepat di bawahnya."""
    x0, y0, x1, y1 = B(*b); px = im.load()
    for x in range(x0, x1):
        a, c = px[x, y0 - 1], px[x, y1]
        for y in range(y0, y1):
            t = (y - y0) / (y1 - y0); px[x, y] = tuple(round(a[i] + (c[i] - a[i]) * t) for i in range(3))

def salin(b, x, y, skala=1):
    g = asli.crop(B(*b))
    if skala != 1: g = g.resize((round(g.width * skala), round(g.height * skala)), Image.LANCZOS)
    im.paste(g, B(x, y)); return x + g.width / K

def tulis(x, y, s, px, gaya, warna, lebar=None):
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', round(px * K)); f.set_variation_by_name(gaya)
    ImageDraw.Draw(im).text(B(x, y), s, font=f, fill=warna, anchor='ls'); return x + f.getlength(s) / K

# total distribusi donasi: 47 + 3 + 26 kiriman sampai 29 Des 2026 (laporan Posduklognas Jatiasih)
total = 670400 + 294082 + 189571; assert total == 1154053
W = (255, 255, 255)
hapus(1232, 17, 1668, 95)
tulis(1236, 40, 'Total Distribusi (s.d. 29 Desember 2026):', 23, 'SemiBold Condensed', W)
x = tulis(1236, 84, '1.154.053', 49, 'Bold SemiCondensed', W); x = tulis(x + 9, 84, 'kg / ', 34, 'SemiBold Condensed', W)
x = tulis(x + 2, 84, '1.154', 49, 'Bold SemiCondensed', W); tulis(x + 9, 84, 'ton', 34, 'SemiBold Condensed', W)

# satuan alat kesehatan: "unit" disalin dari Mobil X-Ray dan Trolly Oksigen
unit1, unit2 = (1489.5, 718, 1520, 737), (1484.5, 781, 1515, 800)
hapus(1609, 718, 1634, 737); salin(unit1, 1609, 718)
hapus(1728.5, 718, 1753, 737); salin(unit1, 1728.5, 718)
hapus(1613.5, 781, 1638, 800); salin(unit2, 1613.5, 781)

# label Keluar dan Sisa
BIRU = (38, 78, 158)
hapus(391, 466, 467, 502); salin((391, 466, 467, 501), 391, 458)   # Masuk dan 8.447 naik 8 px
tulis(393, 505, 'Keluar', 13.5, 'SemiCondensed', BIRU)
tulis(551, 510.5, 'Keluar', 13.5, 'SemiCondensed', BIRU)
hapus(549, 534, 596, 555); hapus(549, 510.8, 624, 531)
salin((549, 511, 624, 529), 549, 513); 
tulis(551, 541.5, 'Sisa', 13.5, 'SemiCondensed', BIRU); salin((549, 535, 596, 553), 549, 543)

# selimut: "1.775 koli (sisa 80 koli)"
hapus(1303, 451, 1432, 473)
NV = (22, 44, 140)
x = tulis(1306, 467, '1.775', 15.5, 'Bold SemiCondensed', NV); x = tulis(x + 4, 467, 'koli (sisa ', 14.5, 'Condensed', BIRU)
x = tulis(x, 467, '80', 15.5, 'Bold SemiCondensed', NV); tulis(x + 4, 467, 'koli)', 14.5, 'Condensed', BIRU)

b = io.BytesIO(); im.save(b, 'PNG', optimize=True); b.seek(0)
_, rid = p.slides[4].part.get_or_add_image_part(b)
pic._element.blipFill.blip.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', rid)

# slide 3
n = 0
for sh in p.slides[2].shapes:
    if sh.has_text_frame:
        for q in sh.text_frame.paragraphs:
            for r in q.runs:
                t = r.text.replace('insitu, komunal, dan PSN.', 'insitu, komunal, dan PSN, tidak termasuk 24 unit Huntara mandiri (Manggarai Barat 1 unit, Sikka 23 unit).').replace('Estimasi biaya dihitung', 'Biaya dihitung')
                if t != r.text: r.text = t; n += 1
assert n == 1

# slide baru: distribusi per kabupaten (7) dan kebutuhan RR (8); nomor slide 1-6 tetap
import copy
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Pt
NAVY, BIRU2, HIJAU = RGBColor(13, 55, 95), RGBColor(62, 103, 140), RGBColor(112, 173, 71)
def isi(par, s):
    par.runs[0].text = s
    for r in par.runs[1:]: r._r.getparent().remove(r._r)
def slide_baru(judul, sub, kepala, lebar, baris, total, kaki, tinggi, urut, px=11):
    a = p.slides[5]; s = p.slides.add_slide(a.slide_layout)
    for q in list(s.placeholders): q._element.getparent().remove(q._element)
    for sh in list(a.shapes)[:3]: s.shapes._spTree.append(copy.deepcopy(sh._element))
    isi(s.shapes[1].text_frame.paragraphs[0], judul); isi(s.shapes[2].text_frame.paragraphs[0], sub)
    n = 1 + len(baris) + bool(total); W0 = sum(lebar); w = 11521440
    gf = s.shapes.add_table(n, len(kepala), Emu(335280), Emu(1005840), Emu(w), Emu(tinggi)); tb = gf.table; gf.name = 'Tabel'
    for c, l in zip(tb.columns, lebar): c.width = Emu(round(w * l / W0))
    h0 = 600000; hb = (tinggi - h0) // (n - 1)
    for i, r in enumerate(tb.rows): r.height = Emu(h0 if i == 0 else hb)
    for i, row in enumerate([kepala] + baris + ([total] if total else [])):
        for j, v in enumerate(row):
            c = tb.cell(i, j); c.margin_left = c.margin_right = Emu(45720); c.margin_top = c.margin_bottom = Emu(18288)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE; c.fill.solid()
            tot = total and i == n - 1
            c.fill.fore_color.rgb = (NAVY if j < 2 else BIRU2) if i == 0 else HIJAU if tot else RGBColor(255, 255, 255) if i % 2 else RGBColor(242, 242, 242)
            q = c.text_frame.paragraphs[0]; q.alignment = PP_ALIGN.LEFT if (j == 1 and i and not tot) else PP_ALIGN.CENTER
            r = q.add_run(); r.text = v; r.font.size = Pt(px); r.font.bold = i == 0 or j == 1 or bool(tot)
            r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else RGBColor(0, 0, 0)
    if total: tb.cell(n - 1, 0).merge(tb.cell(n - 1, 1)); tb.cell(n - 1, 0).text_frame.paragraphs[0].runs[0].text = 'TOTAL'
    y = 1005840 + tinggi + 110000
    k = s.shapes.add_textbox(Emu(335280), Emu(y), Emu(w), Emu(6560000 - y)); k.name = 'Keterangan'; tf = k.text_frame; tf.word_wrap = True
    for i, (teks, tebal) in enumerate(kaki):
        q = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); q.alignment = PP_ALIGN.LEFT; q.space_after = Pt(3)
        r = q.add_run(); r.text = teks; r.font.size = Pt(11); r.font.bold = tebal; r.font.color.rgb = RGBColor(64, 64, 64)
    L = p.slides._sldIdLst; e = L[-1]; L.remove(e); L.insert(urut - 1, e)

slide_baru('DISTRIBUSI BANTUAN PER KABUPATEN di Pulau Flores, NTT', 'Barang utama yang dikirim Pos Logistik Labuan Bajo dan Pos Logistik Maumere',
    ['No', 'Kabupaten', 'Total bantuan (ton)', 'Sembako (paket)', 'Makanan siap saji', 'Mi instan (dus)', 'Tenda keluarga (set)', 'Tenda pengungsi (set)', 'Matras (lembar)', 'Kasur lipat (lembar)', 'Selimut (lembar)', 'Terpal (lembar)', 'Hygiene kit (paket)', 'Genset (unit)', 'Toren air (unit)'],
    [4, 15, 9, 9, 12, 8, 9, 10, 8, 8, 8, 8, 9, 8, 8],
    [x.split('|') for x in """1|Manggarai Barat|156,4|3.061|1.909 pouch|1.080|374|59|4.732|957|5.010|533|1.310|9|14
2|Manggarai|478,6|11.970|5.646 pcs|765|2.066|179|8.370|1.365|6.450|525|2.212|18|29
3|Manggarai Timur|347,6|2.098|3.770 pcs|1.915|1.514|100|8.680|1.651|5.680|747|2.172|9|14
4|Ngada*|224,5|1.195|-|-|45|5|600|350|-|-|35|-|-
5|Nagekeo|247,5|11.542|4.267 paket|1.456|785|94|4.700|1.495|6.038|1.129|175|11|30
6|Ende|156,2|7.565|775 paket|1.925|573|45|2.350|1.400|4.224|800|300|4|30
7|Sikka|234,5|7.797|600 paket|4.434|372|55|2.068|885|3.040|635|240|10|40""".splitlines()], None,
    [('*Ngada menerima 207,3 ton dari Pos Logistik Labuan Bajo dan 17,2 ton dari Pos Logistik Maumere. Rincian barang Ngada pada tabel hanya mencakup kiriman Maumere.', True),
     ('Bantuan lain: beras, air minum, susu, biskuit, makanan bayi, pakaian, obat-obatan, popok, perlengkapan mandi, velbed, toilet portabel, Starlink, dan motor pengolah air.', False),
     ('Tabel tidak memuat selimut dan terpal yang tercatat dalam satuan koli atau rol.', False),
     ('Sumber: Rekapitulasi Barang Bantuan Pos Logistik Labuan Bajo dan Maumere; laporan penanganan gempa NTT 12 November 2026 (kiriman Labuan Bajo ke Ngada).', False)], 4000000, 7)

RP = {'Nagekeo': (319, 645115967405, 55961967960, 594771286312), 'Ende': (55, 1176954177848, 31243371900, 917131003848), 'Manggarai': (2423, 2651348310487, 178729193882, 5121568177264),
      'Manggarai Timur': (2648, 2245928350146, 765059043581, 2200562952201), 'Manggarai Barat': (488, 1393549821149, 30139250957, 2191762286433), 'Ngada': (268, 408605746703, 29581642258, 662111519083),
      'Sikka': (152, 499496814103.33, 530371995200, 719755604479.5)}
jm = [sum(v[i] for v in RP.values()) for i in range(4)]
assert jm[0] == 6353 and [round(x / 1e6) for x in jm[1:]] == [9020999, 1621086, 12407663], jm
rb = lambda x: f'{x:,}'.replace(',', '.'); ml = lambda x: f'{x / 1e9:,.1f}'.replace(',', '_').replace('.', ',').replace('_', '.')
# kebutuhan pemulihan rumah = unit hasil verifikasi slide 2 x tarif stimulan (arahan Korsmin/Deputi 4, 30 Des 2026); tarif dari pesan yang diteruskan Korsmin 30 Des 2026 08.39: RB huntap DSP 70, RS 30, RR 15
TARIF = (70, 30, 15)     # juta rupiah per unit: RB, RS, RR
UNIT = {'Nagekeo': (319, 939, 2392), 'Ende': (55, 643, 1328), 'Manggarai': (2423, 6431, 8362), 'Manggarai Timur': (2648, 4173, 7921),
        'Manggarai Barat': (488, 1589, 4580), 'Ngada': (268, 1665, 6960), 'Sikka': (152, 372, 531)}
def brs(u):
    n = [a * t * 10**6 for a, t in zip(u, TARIF)]; return [rb(x) for a, b in zip(u, n) for x in (a, b)] + [rb(sum(u)), rb(sum(n))]
JU = tuple(sum(u[k] for u in UNIT.values()) for k in range(3)); assert JU == (6353, 15812, 32074)
slide_baru('KEBUTUHAN ANGGARAN RUMAH TERVALIDASI Provinsi NTT', 'Tahap 1: huntap untuk rusak berat, stimulan perbaikan untuk rusak sedang dan rusak ringan',
    ['No', 'Kabupaten', 'RB (unit)', 'Huntap RB (Rp)', 'RS (unit)', 'Stimulan RS (Rp)', 'RR (unit)', 'Stimulan RR (Rp)', 'Total rumah terdampak (unit)', 'Total kebutuhan anggaran (Rp)'],
    [4, 15, 8, 14, 8, 14, 8, 14, 12, 16],
    [[str(i), k, *brs(u)] for i, (k, u) in enumerate(UNIT.items(), 1)], ['', '', *brs(JU)],
    [('Dana huntap (RB): Rp444,71 miliar. Dana stimulan (RS dan RR): Rp955,47 miliar. Total kebutuhan: Rp1.400,18 miliar.', True),
     ('Perhitungan: huntap RB Rp70 juta per unit melalui mekanisme DSP; stimulan RS Rp30 juta dan RR Rp15 juta per unit.', False),
     ('Yayasan Buddha Tzu Chi berkomitmen membangun 200 unit huntap di Desa Satar Kampas, Kecamatan Lamba Leda Utara, Manggarai Timur.', False),
     ('Pemerintah Kabupaten Sikka membangun kembali seluruh rumah rusak berat di lokasi semula (insitu).', False),
     ('RB: Rusak Berat; RS: Rusak Sedang; RR: Rusak Ringan; Huntap: hunian tetap; DSP: Dana Siap Pakai.', False),
     ('Sumber: Rekapitulasi Kerusakan Rumah Tervalidasi Provinsi NTT (Tahap 1), BNPB.', False)], 3850000, 8, 12)
n = 0
for sh in p.slides[9].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == '8': isi(sh.text_frame.paragraphs[0], '10'); n += 1
print('nomor penutup diganti', n)

# Sikka dari laporan Tim Pendampingan BNPB 28 Des 2026, 17.00 WITA (slide 2 dan 3). Tahap II hanya di keterangan: verifikasi baru 82%, belum ada target huntara.
def tabel(i): return next(x for x in p.slides[i - 1].shapes if x.has_table).table
def ganti(t, r, k, lama, baru):
    c = t.cell(r, k); assert c.text_frame.text.strip() == lama, (r, k, c.text_frame.text); isi(c.text_frame.paragraphs[0], baru)
def ganti_teks(i, pasangan):
    for a, b in pasangan:
        n = 0
        for sh in p.slides[i - 1].shapes:
            if sh.has_text_frame:
                for q in sh.text_frame.paragraphs:
                    for r in q.runs:
                        if a in r.text: r.text = r.text.replace(a, b); n += 1
        assert n == 1, (i, a, n)
assert 939 + 852 + 2457 == 152 + 372 + 531 + 3193 == 4248 and 54 + 315 + 696 + 4694 == 5759
t2, t3 = tabel(2), tabel(3)
for k, a, b in [(4, '2.313', '2.457'), (5, '4.104', '4.248'), (9, '3.049', '3.193'), (10, '4.104', '4.248')]: ganti(t2, 13, k, a, b)
for k, a, b in [(4, '47.792', '47.936'), (5, '120.773', '120.917'), (9, '66.534', '66.678'), (10, '120.773', '120.917')]: ganti(t2, 14, k, a, b)
for k, a, b in [(5, '3.049', '3.193'), (6, '4.104', '4.248'), (12, '29', '28'), (15, '57', '56')]: ganti(t3, 8, k, a, b)
for k, a, b in [(5, '66.534', '66.678'), (6, '120.773', '120.917'), (12, '1.315', '1.314'), (15, '3.555', '3.554')]: ganti(t3, 9, k, a, b)
au = lambda x: int(x.replace('.', '')) if x.strip() not in ('', '-') else 0
for t, brs, kol, tot in [(t2, range(2, 14), (2, 3, 4, 5, 6, 7, 8, 9, 10), 14), (t3, range(2, 9), range(2, 17), 9)]:
    for k in kol:
        j = sum(au(t.cell(r, k).text_frame.text) for r in brs if not t.cell(r, k).is_spanned); assert j == au(t.cell(tot, k).text_frame.text), (tot, k, j)
T2 = 'Sikka: data Tahap I. Tahap II (5.759 unit: RB 54, RS 315, RR 696, TMK 4.694) belum masuk tabel karena verifikasi baru 82%.'
ganti_teks(2, [('Total Data Awal (120.773)', 'Total Data Awal (120.917)'), ('tidak mencakup Data Tambahan.', 'tidak mencakup Data Tambahan. ' + T2), ('27 November 2026, pukul 17.00 WITA', '27 November 2026, pukul 17.00 WITA (Sikka: 28 Desember 2026)')])
ganti_teks(3, [('Progres Huntara (29 Des 2026).', 'Progres Huntara (29 Des 2026); Sikka dari Tim Pendampingan BNPB (28 Des 2026), Tahap I saja.')])
# slide 3: pengungsi dan status transisi Sikka; tabel dan keterangan naik supaya muat
for sh in p.slides[2].shapes:
    if sh.has_table: sh.top = Emu(sh.top - 182880)
    elif sh.has_text_frame and 'Selisih Target' in sh.text_frame.text:
        sh.top = Emu(sh.top - 182880); a = sh.text_frame.paragraphs[-1]
        assert 'Selisih Target' in a.text
        e = copy.deepcopy(a._p); a._p.addnext(e)
        isi(sh.text_frame.paragraphs[-1], 'Kondisi Sikka per 28 Desember 2026: pengungsi mandiri 892 KK (3.340 jiwa) di Kecamatan Palue, pengungsi terpusat nihil. Status transisi darurat ke pemulihan diperpanjang 90 hari, 11 Desember 2026 s.d. 10 Maret 2027.')

# perapian tanpa mengubah gaya: subjudul di tengah, keterangan tidak terpenggal, kartu slide 9 mulai sejajar
from pptx.oxml.ns import qn
for i in (2, 3):
    h = next(x for x in p.slides[i - 1].shapes if x.name == 'TextBox 16'); h.left, h.width = Emu(0), p.slide_width
    k = next(x for x in p.slides[i - 1].shapes if x.name in ('TextBox 94', 'TextBox 6')); k.left = Emu((p.slide_width - k.width) // 2)
next(x for x in p.slides[1].shapes if x.has_table).top = Emu(1005840)
def pecah(sh, awal):
    """Pindahkan teks mulai dari `awal` ke paragraf baru dengan format yang sama."""
    q = next(q for q in sh.text_frame.paragraphs if awal in q.text); a, b = q.text.split(awal)
    e = copy.deepcopy(q._p); q._p.addnext(e); isi(q, a.rstrip())
    isi(next(x for x in sh.text_frame.paragraphs if x._p is e), awal + b)
k3 = next(x for x in p.slides[2].shapes if x.name == 'TextBox 6')
ganti_teks(3, [('Status transisi darurat ke pemulihan diperpanjang', 'Status transisi darurat ke pemulihan di Sikka diperpanjang')])
pecah(k3, 'Target Huntara berdasarkan'); pecah(k3, 'Status transisi darurat')
k2 = next(x for x in p.slides[1].shapes if x.name == 'TextBox 94')
pecah(k2, 'Total Data Awal ('); pecah(k2, 'Sikka: data Tahap I.')
t6 = tabel(6)
for k in range(len(t6.columns)):
    q = t6.cell(0, k).text_frame.paragraphs[0]; q.alignment = PP_ALIGN.CENTER
    if '(1 unit)' in q.text: isi(q, q.text.replace('(1 unit)', '(1\u00a0unit)'))
s9 = {x.name: x for x in p.slides[8].shapes}
s9['Rectangle 2'].width = Emu(8129016 + 3822191 - s9['Rectangle 2'].left)
for b in range(6):
    kep, bd = s9[f'Rectangle {4 + 4 * b}'], s9[f'Rectangle {5 + 4 * b}']
    kep.height = Emu(457200); bd.top = Emu(bd.top + 91440); bd.height = Emu(bd.height - 91440)
    bd.text_frame.vertical_anchor = MSO_ANCHOR.TOP
    for q in bd.text_frame.paragraphs:
        assert q.text.startswith('\u2022 '); isi(q, q.text[2:]); pp = q._p.get_or_add_pPr()
        pp.set('marL', '137160'); pp.set('indent', '-137160'); q.space_after = Pt(2)
        bu = pp.makeelement(qn('a:buChar'), {'char': '\u2022'}); d = pp.find(qn('a:defRPr'))
        d.addprevious(bu) if d is not None else pp.append(bu)
# penutup: nomor halaman tunggal dilepas (slide lain tidak bernomor), garis di tengah
for x in list(p.slides[9].shapes):
    if x.name == 'Google Shape;235;p11': x._element.getparent().remove(x._element)
    elif x.name == 'Google Shape;238;p11': x.left = Emu((p.slide_width - x.width) // 2)

# slide 3: realisasi hanya yang selesai 100%; >50%, <50%, siap lahan dan material menjadi dalam proses (Korsmin, 30 Des 2026)
tb = t3._tbl; trs = tb.tr_lst; gc = tb.tblGrid.gridCol_lst
def kosong_gabung(tc):
    for a in ('gridSpan', 'rowSpan', 'hMerge', 'vMerge'):
        if a in tc.attrib: del tc.attrib[a]
    return tc
URUT = [7, 8, 10, 9, 11, 12, 13, 15, 14]     # penyedia, target, 100%, dihuni, >50%, <50%, siap, jumlah, mandiri
lebar = [gc[k].w for k in URUT]
for k, w in zip(range(7, 16), lebar): gc[k].w = w
for r, tr in enumerate(trs):
    lama = list(tr.tc_lst)
    baru = [kosong_gabung(copy.deepcopy(lama[7])) for _ in URUT] if r == 0 else [copy.deepcopy(lama[k]) for k in URUT]
    if r > 1:   # realisasi ditebalkan seperti kolom jumlah
        v = t3.cell(r, 10).text_frame.text; baru[2] = copy.deepcopy(lama[15])
    for k, tc in zip(range(7, 16), baru): lama[k].addprevious(tc); tr.remove(lama[k])
    if r > 1:
        isi(t3.cell(r, 9).text_frame.paragraphs[0], v)
        j = sum(au(t3.cell(r, k).text_frame.text) for k in (11, 12, 13)); isi(t3.cell(r, 14).text_frame.paragraphs[0], rb(j))
for k, x in [(7, 'Huntara (unit)'), (9, 'Realisasi (unit)'), (11, 'Dalam Proses (unit)'), (15, 'Huntara Mandiri (unit)')]: isi(t3.cell(0, k).text_frame.paragraphs[0], x)
for k in (8, 10, 12, 13, 14): isi(t3.cell(0, k).text_frame.paragraphs[0], '')
isi(t3.cell(1, 9).text_frame.paragraphs[0], 'Selesai 100%'); isi(t3.cell(1, 15).text_frame.paragraphs[0], '')
t3.cell(0, 7).merge(t3.cell(0, 8)); t3.cell(0, 9).merge(t3.cell(0, 10)); t3.cell(0, 11).merge(t3.cell(0, 14)); t3.cell(0, 15).merge(t3.cell(1, 15))
for k in (9, 14): assert sum(au(t3.cell(r, k).text_frame.text) for r in range(2, 9)) == au(t3.cell(9, k).text_frame.text)
assert (au(t3.cell(9, 9).text_frame.text), au(t3.cell(9, 14).text_frame.text)) == (1495, 2059)
q = next(q for q in k3.text_frame.paragraphs if q.text.startswith('*Jumlah pengerjaan'))
isi(q, 'Realisasi: Huntara insitu, komunal, dan PSN yang selesai 100%. Huntara mandiri (24 unit) tidak termasuk dalam realisasi dan dalam proses.')

# slide 8 wajib sama dengan kolom RB, RS, RR hasil verifikasi slide 2 (dan slide 3), per kabupaten
t8 = tabel(8); b2 = [r for r in range(2, 14) if not t2.cell(r, 6).is_spanned] + [14]; assert len(b2) == 8
for r8, r2 in enumerate(b2, 1):
    a = [t8.cell(r8, k).text_frame.text for k in (2, 4, 6)]
    assert a == [t2.cell(r2, k).text_frame.text for k in (6, 7, 8)] == [t3.cell(r8 + 1, k).text_frame.text for k in (2, 3, 4)], (r8, a)
for k in range(2, 10): assert sum(au(t8.cell(r, k).text_frame.text) for r in range(1, 8)) == au(t8.cell(8, k).text_frame.text)
assert [t8.cell(8, k).text_frame.text for k in range(2, 10)] == ['6.353', '444.710.000.000', '15.812', '474.360.000.000', '32.074', '481.110.000.000', '54.239', '1.400.180.000.000']
assert [t8.cell(7, k).text_frame.text for k in range(2, 10)] == ['152', '10.640.000.000', '372', '11.160.000.000', '531', '7.965.000.000', '1.055', '29.765.000.000'] and 474360 + 481110 == 955470
print('kebutuhan rumah', t8.cell(8, 9).text_frame.text)

# slide 8: layout tabel kiriman Korsmin; kolom RB, RS, RR dikelompokkan warna, garis biru di bawah kepala, garis oranye di atas dan bawah
from lxml import etree
WARNA = {2: 'FFE3D3', 3: 'FFE3D3', 4: 'DDEBF7', 5: 'DDEBF7', 6: 'DFF1D8', 7: 'DFF1D8'}
def garis(c, sisi, w=0, warna=None):
    tp = c._tc.get_or_add_tcPr()
    for x in tp.findall(qn('a:' + sisi)): tp.remove(x)
    e = etree.Element(qn('a:' + sisi), w=str(w), cap='flat', cmpd='sng', algn='ctr')
    if warna: etree.SubElement(etree.SubElement(e, qn('a:solidFill')), qn('a:srgbClr'), val=warna)
    else: etree.SubElement(e, qn('a:noFill'))
    return e
for r in range(9):
    for k in range(10):
        c = t8.cell(r, k); c.fill.solid(); c.fill.fore_color.rgb = RGBColor.from_string(WARNA.get(k, 'FFFFFF'))
        atas = (12700, 'ED7D31') if r == 0 else (38100, '2F5DA8') if r == 1 else (9525, '7F7F7F') if r == 8 else ()
        bawah = (38100, '2F5DA8') if r == 0 else (12700, 'ED7D31') if r == 8 else (9525, '7F7F7F') if r == 7 else ()
        L = [garis(c, 'lnL'), garis(c, 'lnR'), garis(c, 'lnT', *atas), garis(c, 'lnB', *bawah)]
        for i, e in enumerate(L): c._tc.tcPr.insert(i, e)
        if r and k >= 2: c.margin_right = Emu(130000 if k % 2 == 0 and k < 8 else 110000 if k < 8 else 230000 if k == 8 else 130000)
        for q in c.text_frame.paragraphs:
            if r and k >= 2: q.alignment = PP_ALIGN.RIGHT
            for x in q.runs:
                x.font.color.rgb = NAVY if r == 0 else RGBColor(0, 0, 0)
                if k == 9 : x.font.bold = True

# keterangan bawah tabel, satu pola untuk slide 2, 3, 6, 7, 8: dua kolom catatan, lalu sumber dan singkatan kecil di dasar
PX = 7620; ABU, ABU2 = RGBColor(64, 64, 64), RGBColor(110, 110, 110)
def kotak(s, x, y, w, h, nama, anchor=MSO_ANCHOR.TOP):
    k = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h)); k.name = nama; tf = k.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; return tf
def baris(tf, teks, pt, warna, tebal=False, butir=False, awal=False, rata=PP_ALIGN.LEFT, jarak=2):
    q = tf.paragraphs[0] if awal else tf.add_paragraph(); q.alignment = rata; q.space_after = Pt(jarak)
    r = q.add_run(); r.text = teks; r.font.size = Pt(pt); r.font.bold = tebal; r.font.color.rgb = warna
    if butir:
        pp = q._p.get_or_add_pPr(); pp.set('marL', '137160'); pp.set('indent', '-137160'); pp.append(pp.makeelement(qn('a:buChar'), {'char': '\u2022'}))
def catatan(i, lama, y, kolom, dasar):
    s = p.slides[i - 1]; g = next(x for x in s.shapes if x.has_table)
    n = [x for x in s.shapes if x.name == lama]; assert len(n) == 1; n[0]._element.getparent().remove(n[0]._element)
    x0, w = g.left, sum(c.width for c in g.table.columns); sela = 40 * PX; lk = (w - sela) // 2
    for j, (jd, isi_) in enumerate(kolom):
        tf = kotak(s, x0 + j * (lk + sela), y * PX, lk, 80 * PX, f'Catatan {j + 1}'); baris(tf, jd, 11, NAVY, True, awal=True)
        for t in isi_: baris(tf, t, 10.5, ABU, butir=True)
    tf = kotak(s, x0, 820 * PX, w, 38 * PX, 'Sumber', MSO_ANCHOR.BOTTOM)
    for j, t in enumerate(dasar): baris(tf, t, 9, ABU2, awal=j == 0, jarak=0)
RBS = 'RB: Rusak Berat; RS: Rusak Sedang; RR: Rusak Ringan'
catatan(2, 'TextBox 94', 757, [
    ('Data tambahan', ['Total data awal (120.917 unit) sudah mencakup data tambahan. Kolom RB, RS, dan RR data awal belum mencakupnya.']),
    ('Data Sikka', ['Tabel memuat Tahap I. Tahap II (5.759 unit: RB 54, RS 315, RR 696, TMK 4.694) belum masuk karena verifikasi baru 82%.'])],
    [RBS + '; TMK: Tidak Memenuhi Kriteria.'])
catatan(3, 'TextBox 6', 708, [
    ('Huntara', ['Realisasi mencakup huntara insitu, komunal, dan PSN. Huntara mandiri dihitung terpisah.',
                 'Target mengikuti SK BNBA Tahap 1 dan 2, lebih 78 unit dari RB karena huntara untuk PNS di Nagekeo (74) dan Ende (4).',
                 'Estimasi biaya: 6.353 unit RB x Rp34 juta per unit.']),
    ('Kondisi Sikka, 28 Desember 2026', ['Pengungsi mandiri 892 KK (3.340 jiwa) di Kecamatan Palue, pengungsi terpusat nihil.',
                 'Status transisi darurat ke pemulihan diperpanjang sampai 10 Maret 2027.'])],
    ['Sumber: Rekapitulasi Kerusakan Rumah NTT Tahap 1 (27 November 2026), Progres Huntara (29 Desember 2026), dan Tim Pendampingan BNPB di Sikka (28 Desember 2026).'])
catatan(7, 'Keterangan', 672, [
    ('*Ngada', ['Total 224,5 ton: 207,3 ton dari Labuan Bajo dan 17,2 ton dari Maumere.', 'Rincian barang pada tabel hanya mencakup kiriman Maumere.']),
    ('Bantuan lain di luar tabel', ['Beras, air minum, susu, biskuit, makanan bayi, pakaian, obat-obatan, popok, perlengkapan mandi, velbed, toilet portabel, Starlink, dan motor pengolah air.',
                 'Selimut dan terpal dalam satuan koli atau rol.'])],
    ['Sumber: Rekapitulasi Barang Bantuan Pos Logistik Labuan Bajo dan Maumere; laporan penanganan gempa NTT (12 November 2026).'])
catatan(8, 'Keterangan', 744, [
    ('Dukungan mitra', ['Yayasan Buddha Tzu Chi: 200 unit huntap di Desa Satar Kampas, Manggarai Timur.']),
    ('Lokasi pembangunan di Sikka', ['Seluruh rumah rusak berat dibangun kembali di lokasi semula (insitu).'])],
    [RBS + '; Huntap: hunian tetap; DSP: Dana Siap Pakai.', 'Sumber: Rekapitulasi Kerusakan Rumah Tervalidasi Provinsi NTT (Tahap 1), BNPB.'])
# slide 8: tiga kotak ringkasan sewarna kelompok kolom
s8 = p.slides[7]; g8 = next(x for x in s8.shapes if x.has_table); w8 = sum(c.width for c in g8.table.columns); sl = 16 * PX; lw8 = (w8 - 2 * sl) // 3
for j, (jd, nilai, ket, wr) in enumerate([
    ('Huntap untuk RB (DSP)', 'Rp444,71 miliar', '6.353 unit x Rp70 juta', 'FFE3D3'),
    ('Stimulan untuk RS dan RR', 'Rp955,47 miliar', 'RS x Rp30 juta, RR x Rp15 juta', 'DDEBF7'),
    ('Total kebutuhan', 'Rp1.400,18 miliar', '54.239 unit rumah', 'E7E9EE')]):
    b = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(g8.left + j * (lw8 + sl)), Emu(652 * PX), Emu(lw8), Emu(76 * PX)); b.name = f'Ringkasan {j + 1}'
    b.fill.solid(); b.fill.fore_color.rgb = RGBColor.from_string(wr); b.line.fill.background(); b.shadow.inherit = False
    tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.margin_top = tf.margin_bottom = 0
    baris(tf, jd, 10.5, NAVY, True, awal=True, rata=PP_ALIGN.CENTER, jarak=0); baris(tf, nilai, 16, NAVY, True, rata=PP_ALIGN.CENTER, jarak=0); baris(tf, ket, 10, ABU, rata=PP_ALIGN.CENTER, jarak=0)
# slide 6: catatan satu baris sejajar tepi kiri tabel, di dasar seperti slide lain
s6 = p.slides[5]; g6 = next(x for x in s6.shapes if x.has_table); k6 = next(x for x in s6.shapes if x.name == 'TextBox 94'); t = k6.text_frame.text
k6._element.getparent().remove(k6._element); baris(kotak(s6, g6.left, 820 * PX, g6.width, 38 * PX, 'Sumber', MSO_ANCHOR.BOTTOM), t, 9, ABU2, awal=True, jarak=0)

# logo KRIS di alas putih; 1920x1080 -> EMU
E = p.slide_width / 1920; lw, lh = Image.open(logo).size
def kris(i, x, y, w, h):
    s = p.slides[i - 1].shapes; e = lambda v: Emu(round(v * E))
    a = s.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, e(x), e(y), e(w), e(h)); a.name = 'Alas KRIS'
    a.fill.solid(); a.fill.fore_color.rgb = RGBColor(255, 255, 255); a.line.fill.background(); a.shadow.inherit = False
    g = min((w - 12) / lw, (h - 6) / lh); s.add_picture(logo, e(x + (w - lw * g) / 2), e(y + (h - lh * g) / 2), e(lw * g), e(lh * g)).name = 'Logo KRIS'
print('rasio KRIS', lw / lh)
for i in (1, 2, 3, 6, 7, 8, 9, 10): kris(i, 14, 1044, 34 * lw / lh, 33)
kris(4, 36, 30, 40 * lw / lh, 46)
kris(5, 960 - 22 * lw / lh, 1030, 44 * lw / lh, 44)
p.save(out)
