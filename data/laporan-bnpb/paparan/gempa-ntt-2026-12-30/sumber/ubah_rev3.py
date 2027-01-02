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
4|Ngada*|224,51|1.195|-|-|45|5|600|350|-|-|35|-|-
5|Nagekeo|247,49|11.542|4.267 paket|1.456|785|94|4.700|1.495|6.038|1.129|175|11|30
6|Ende|156,20|7.565|775 paket|1.925|573|45|2.350|1.400|4.224|800|300|4|30
7|Sikka|234,48|7.797|600 paket|4.434|372|55|2.068|885|3.040|635|240|10|40""".splitlines()], None,
    [('*Ngada menerima 207,3 ton dari Pos Logistik Labuan Bajo dan 17,21 ton dari Pos Logistik Maumere. Rincian barang Ngada pada tabel hanya mencakup kiriman Maumere.', True),
     ('Bantuan lain yang ikut dikirim: beras, air minum, susu, biskuit, makanan bayi, pakaian, obat-obatan, popok, perlengkapan mandi, velbed, toilet portabel, Starlink, dan motor pengolah air.', False),
     ('Tabel tidak memuat selimut dan terpal yang tercatat dalam satuan koli atau rol.', False),
     ('Sumber: Rekapitulasi Barang Bantuan Pos Logistik Labuan Bajo dan Maumere; laporan penanganan gempa NTT 12 November 2026 (kiriman Labuan Bajo ke Ngada).', False)], 4000000, 7)

RP = {'Nagekeo': (319, 645115967405, 55961967960, 594771286312), 'Ende': (55, 1176954177848, 31243371900, 917131003848), 'Manggarai': (2423, 2651348310487, 178729193882, 5121568177264),
      'Manggarai Timur': (2648, 2245928350146, 765059043581, 2200562952201), 'Manggarai Barat': (488, 1393549821149, 30139250957, 2191762286433), 'Ngada': (268, 408605746703, 29581642258, 662111519083),
      'Sikka': (152, 709001694693.33, 282762164099.23, 1072643960053.5)}
jm = [sum(v[i] for v in RP.values()) for i in range(4)]
assert jm[0] == 6353 and [round(x / 1e6) for x in jm[1:]] == [9230504, 1373477, 12760551], jm
rb = lambda x: f'{x:,}'.replace(',', '.'); ml = lambda x: f'{x / 1e9:,.1f}'.replace(',', '_').replace('.', ',').replace('_', '.')
slide_baru('KEBUTUHAN REHABILITASI DAN REKONSTRUKSI di Pulau Flores, NTT', 'Hasil sementara perhitungan Jitupasna dan R3P, 11 November 2026',
    ['No', 'Kabupaten', 'Rumah rusak berat (unit)', 'Kerusakan (Rp\u00a0miliar)', 'Kerugian (Rp\u00a0miliar)', 'Kebutuhan pemulihan (Rp\u00a0miliar)', 'Komitmen huntap dari mitra (unit)'],
    [5, 22, 17, 18, 18, 22, 22],
    [[str(i), k, rb(v[0]), ml(v[1]), ml(v[2]), ml(v[3]), '200*' if k == 'Manggarai Timur' else '-'] for i, (k, v) in enumerate(RP.items(), 1)],
    ['', '', rb(jm[0]), ml(jm[1]), ml(jm[2]), ml(jm[3]), '200'],
    [('*Yayasan Buddha Tzu Chi berkomitmen membangun 200 unit huntap di Dusun Waso, Desa Satar Kampas, Kecamatan Lamba Leda Utara (laporan 14 Oktober 2026).', True),
     ('Kebutuhan pemulihan mencakup semua sektor, bukan hanya huntap. Data ini belum memuat jumlah usulan huntap pemerintah dan anggarannya.', True),
     ('Jitupasna: Pengkajian Kebutuhan Pascabencana. R3P: Rencana Rehabilitasi dan Rekonstruksi Pascabencana. Huntap: hunian tetap. Nilai masih dapat berubah.', False),
     ('Sumber: Tim Kedeputian Rehabilitasi dan Rekonstruksi BNPB, dalam laporan penanganan gempa NTT 12 November 2026.', False)], 4000000, 8, 12)
n = 0
for sh in p.slides[9].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == '8': isi(sh.text_frame.paragraphs[0], '10'); n += 1
print('nomor penutup diganti', n)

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
