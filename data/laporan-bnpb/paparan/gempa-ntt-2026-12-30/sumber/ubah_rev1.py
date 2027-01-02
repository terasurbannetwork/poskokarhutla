"""Sunting langsung paparan gempa NTT 29 Des 2026: slide 3 (keterangan), slide 5 (gambar), logo KRIS.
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

# total distribusi donasi: 47 + 3 + 26 kiriman sampai 11 Nov 2026
total = 670400 + 294082 + 189571; assert total == 1154053
W = (255, 255, 255)
hapus(1232, 17, 1668, 95)
tulis(1236, 40, 'Total Distribusi (s.d. 11 November 2026):', 23, 'SemiBold Condensed', W)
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

# logo KRIS di alas putih; 1920x1080 -> EMU
E = p.slide_width / 1920; lw, lh = Image.open(logo).size
def kris(i, x, y, w, h):
    s = p.slides[i - 1].shapes; e = lambda v: Emu(round(v * E))
    a = s.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, e(x), e(y), e(w), e(h)); a.name = 'Alas KRIS'
    a.fill.solid(); a.fill.fore_color.rgb = RGBColor(255, 255, 255); a.line.fill.background(); a.shadow.inherit = False
    g = min((w - 12) / lw, (h - 6) / lh); s.add_picture(logo, e(x + (w - lw * g) / 2), e(y + (h - lh * g) / 2), e(lw * g), e(lh * g)).name = 'Logo KRIS'
print('rasio KRIS', lw / lh)
for i in (1, 2, 3, 6, 7, 8): kris(i, 14, 1044, 34 * lw / lh, 33)
kris(4, 36, 30, 40 * lw / lh, 46)
kris(5, 960 - 22 * lw / lh, 1030, 44 * lw / lh, 44)
p.save(out)
