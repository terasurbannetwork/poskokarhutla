"""Arah C dan empat varian hijau-emas-merah: helper bersama + arah C asli."""
import math, os, sys
from pptx import Presentation
from pptx.util import Inches as I, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

D = os.path.dirname(os.path.abspath(__file__))
IK = D + "/ik/"; IMG = D + "/img/"

NAVY, ORG, ABU, NET, PITA = "051C2C", "D9600B", "AEBBCB", "F3F5F8", "E6EAF0"
TEKS, TEKS2, TEKS3, BIRU = "1A1A1A", "2E3440", "6B7280", "00499D"
EMAS, EMAS_TUA = "C9A227", "8A6A12"
ZAITUN, ZAITUN2, ZAITUN3, KHAKI, KHAKI2 = "4E5B31", "7D8A55", "B5BE92", "F5F4EE", "E4E2D6"
NAVY2 = "0E2C44"
MERAH = "C8102E"

JUDUL = "Model Pengembangan Kesiapan Yonif Teritorial Pembangunan dalam Strategi Pertahanan Pulau Besar di Indonesia"
NAMA = "Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)"
NIM = "NIM 220240101018"
PRODI = "Program Studi Ilmu Pertahanan, Konsentrasi Manajemen Pertahanan"
UNHAN = "Universitas Pertahanan Republik Indonesia"
WAKTU = "Jakarta, 8 Desember 2026"

prs = Presentation()
prs.slide_width, prs.slide_height = I(13.333), I(7.5)
KOSONG = prs.slide_layouts[6]


def rgb(h): return RGBColor.from_string(h)


def kotak(s, x, y, w, h, isi=None, garis=None, tebal=0.75, bentuk=MSO_SHAPE.RECTANGLE, radius=None, dash=None):
    sh = s.shapes.add_shape(bentuk, I(x), I(y), I(w), I(h))
    if isi: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(isi)
    else: sh.fill.background()
    if garis:
        sh.line.color.rgb = rgb(garis); sh.line.width = Pt(tebal)
        if dash: sh.line.dash_style = dash
    else: sh.line.fill.background()
    if radius is not None and bentuk == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    tanpa_gaya(sh)
    sh.text_frame.text = ""
    return sh


def tanpa_gaya(sh):
    """Buang p:style bawaan (sumber bayangan di LibreOffice/PowerPoint) dan pasang effectLst kosong."""
    st = sh._element.find(qn("p:style"))
    if st is not None: sh._element.remove(st)
    sh.shadow.inherit = False


def kotak_kecil(s, x, y, d, warna):
    return kotak(s, x, y, d, d, isi=warna)


def butir(s, x, y, w, daftar, warna_tanda, uk=13, warna=TEKS2, jarak=0.3):
    for i, b in enumerate(daftar):
        kotak_kecil(s, x, y + i * jarak + 0.1, 0.09, warna_tanda)
        teks(s, x + 0.22, y + i * jarak, w - 0.22, jarak, b, uk=uk, warna=warna)


def teks(s, x, y, w, h, isi, uk=14, tebal=False, warna=TEKS, rata="l", tengah="t", spasi=None, wrap=True, jarak_par=0, miring=False):
    """isi: str, atau daftar paragraf; tiap paragraf str atau daftar run (teks, {opsi})."""
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame; tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[tengah]
    pars = isi if isinstance(isi, list) else [isi]
    for i, par in enumerate(pars):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT, "j": PP_ALIGN.JUSTIFY}[rata]
        if spasi: p.line_spacing = spasi
        if jarak_par and i: p.space_before = Pt(jarak_par)
        runs = par if isinstance(par, list) else [(par, {})]
        for t, o in runs:
            r = p.add_run(); r.text = t
            f = r.font; f.name = "Roboto"; f.size = Pt(o.get("uk", uk)); f.bold = o.get("tebal", tebal)
            f.italic = o.get("miring", miring)
            f.color.rgb = rgb(o.get("warna", warna))
            rPr = r._r.get_or_add_rPr()
            for tag in ("a:ea", "a:cs"):
                e = rPr.find(qn(tag))
                if e is None: e = etree.SubElement(rPr, qn(tag))
                e.set("typeface", "Roboto")
    return tb


def gambar(s, f, x, y, w=None, h=None):
    return s.shapes.add_picture(f, I(x), I(y), I(w) if w else None, I(h) if h else None)


def garis(s, x1, y1, x2, y2, warna=NAVY, tebal=1.5, panah=False, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2))
    c.line.color.rgb = rgb(warna); c.line.width = Pt(tebal)
    st = c._element.find(qn("p:style"))
    if st is not None: c._element.remove(st)
    ln = c.line._get_or_add_ln()
    if dash:
        pd = etree.SubElement(ln, qn("a:prstDash")); pd.set("val", "dash")
    if panah:
        te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle"); te.set("w", "med"); te.set("len", "med")
    return c


def poligon(s, titik, isi, garis_=None):
    """titik dalam inci."""
    fb = s.shapes.build_freeform(I(titik[0][0]), I(titik[0][1]), scale=1.0)
    fb.add_line_segments([(I(x), I(y)) for x, y in titik[1:]], close=True)
    sh = fb.convert_to_shape()
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(isi)
    if garis_: sh.line.color.rgb = rgb(garis_); sh.line.width = Pt(1)
    else: sh.line.fill.background()
    tanpa_gaya(sh)
    return sh


def busur(s, cx, cy, r1, r2, a0, a1, isi, n=40):
    """segmen cincin; sudut derajat searah jarum jam dari jam 12."""
    def pt(r, a):
        t = math.radians(a - 90)
        return (cx + r * math.cos(t), cy + r * math.sin(t))
    luar = [pt(r2, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    dalam = [pt(r1, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return poligon(s, luar + dalam, isi)


def bintang(s, x, y, d, warna):
    return kotak(s, x, y, d, d, isi=warna, bentuk=MSO_SHAPE.STAR_5_POINT)


def kris(s, x=11.15, y=0.32, w=1.75, pil=False):
    """Pemilik 6 Des 2026: tanpa KRIS, ganti logo Universitas Pertahanan di pojok kanan atas."""
    d = 1.0 if pil else 0.88
    x0, y0 = 12.73 - d, 0.28
    gambar(s, IMG + "logo-unhan.png", x0, y0, w=d, h=d * 206 / 207)


def latar(s, warna):
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = rgb(warna)


def kaki_sumber(s, sumber, hal, gaya="navy"):
    if gaya == "navy":
        kotak(s, 0, 7.12, 13.333, 0.38, isi=NAVY)
        kotak(s, 0, 7.12, 0.18, 0.38, isi=ORG)
        teks(s, 0.45, 7.12, 10, 0.38, [[("Sumber: ", {"tebal": True}), (sumber, {})]], uk=11, warna="FFFFFF", tengah="m")
        teks(s, 12.2, 7.12, 0.8, 0.38, str(hal), uk=11, tebal=True, warna="FFFFFF", rata="r", tengah="m")
    elif gaya == "emas":
        garis(s, 0.6, 7.0, 12.73, 7.0, EMAS, 1.0)
        teks(s, 0.6, 7.07, 10, 0.3, [[("Sumber: ", {"tebal": True}), (sumber, {})]], uk=11, warna=TEKS3, tengah="m")
        kotak(s, 12.33, 7.05, 0.4, 0.34, isi=NAVY)
        teks(s, 12.33, 7.05, 0.4, 0.34, str(hal), uk=11, tebal=True, warna=EMAS, rata="c", tengah="m")
    elif gaya == "zaitun":
        kotak(s, 0, 7.14, 13.333, 0.36, isi=ZAITUN)
        teks(s, 0.6, 7.14, 10, 0.36, [[("Sumber: ", {"tebal": True}), (sumber, {})]], uk=11, warna="FFFFFF", tengah="m")
        teks(s, 11.7, 7.14, 1.03, 0.36, f"Hal. {hal}", uk=11, tebal=True, warna="FFFFFF", rata="r", tengah="m")
    elif gaya == "garis":
        garis(s, 0.6, 7.02, 12.73, 7.02, ABU, 0.75)
        teks(s, 0.6, 7.08, 10, 0.3, [[("Sumber: ", {"tebal": True}), (sumber, {})]], uk=11, warna=TEKS3, tengah="m")
        teks(s, 12.0, 7.08, 0.73, 0.3, str(hal), uk=11, tebal=True, warna=ORG, rata="r", tengah="m")


def kisi(s, x0, y0, x1, y1, langkah=0.5, warna="EAE8DE"):
    x = x0
    while x <= x1 + 1e-6:
        garis(s, x, y0, x, y1, warna, 0.5); x += langkah
    y = y0
    while y <= y1 + 1e-6:
        garis(s, x0, y, x1, y, warna, 0.5); y += langkah


def c_sampul():
    s = prs.slides.add_slide(KOSONG); latar(s, KHAKI)
    kisi(s, 0, 0, 13.333, 7.5)
    MX, MY, MW = 4.85, 3.35, 8.2
    MH = MW * 17.0 / 46.0
    gambar(s, IMG + "peta-c.png", MX, MY, w=MW)
    def ll(lon, lat): return MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
    for nm, lon, lat, dx, dy in (("Sumatra", 101.5, 0.2, 0.15, -0.55), ("Kalimantan", 114.0, 0.2, -0.3, -0.75),
                                 ("Sulawesi", 121.0, -2.0, 0.55, -0.8), ("Jawa", 110.0, -7.3, -0.4, 0.3),
                                 ("Papua", 138.5, -4.2, -0.6, 0.35)):
        x, y = ll(lon, lat)
        kotak(s, x - 0.07, y - 0.07, 0.14, 0.14, isi=ORG, bentuk=MSO_SHAPE.OVAL)
        garis(s, x, y, x + dx, y + dy, NAVY, 0.75)
        teks(s, x + dx - (0 if dx >= 0 else 1.2), y + dy - 0.16, 1.2, 0.3, nm, uk=12, tebal=True, warna=NAVY,
             rata="l" if dx >= 0 else "r", tengah="m")
    for lon in range(95, 145, 5):
        x = MX + (lon - 95.0) / 46.0 * MW
        garis(s, x, MY + MH + 0.05, x, MY + MH + 0.15, TEKS3, 0.75)
        teks(s, x - 0.35, MY + MH + 0.17, 0.7, 0.22, f"{lon}° BT", uk=10, warna=TEKS3, rata="c")
    kotak(s, 0.6, 0.55, 0.1, 2.25, isi=ZAITUN)
    teks(s, 0.9, 0.5, 7, 0.3, "Sidang Promosi Doktor Terbuka", uk=15, tebal=True, warna=ZAITUN)
    teks(s, 0.9, 0.85, 8.3, 2.0, JUDUL, uk=30, tebal=True, warna=NAVY, spasi=1.02)
    kris(s, 11.05, 0.45, pil=True)
    KX, KY, KW = 0.6, 3.45, 3.9
    kotak(s, KX, KY, KW, 3.45, isi="FFFFFF", garis=ZAITUN, tebal=1)
    kotak(s, KX, KY, KW, 0.45, isi=ZAITUN)
    teks(s, KX + 0.2, KY, KW, 0.45, UNHAN, uk=12, tebal=True, warna="FFFFFF", tengah="m")
    rows = (("Promovendus", NAMA, 0.8), ("Nomor induk mahasiswa", "220240101018", 0.62),
            ("Program studi", "Ilmu Pertahanan, Konsentrasi Manajemen Pertahanan", 0.8), ("Tempat dan waktu", WAKTU, 0.6))
    y = KY + 0.6
    for lab, v, t in rows:
        teks(s, KX + 0.22, y, KW - 0.44, 0.22, lab, uk=10, tebal=True, warna=ZAITUN2)
        teks(s, KX + 0.22, y + 0.22, KW - 0.44, 0.5, v, uk=12, tebal=lab == "Promovendus", warna=TEKS, spasi=0.95)
        y += t
    return s


def c_isi():
    s = prs.slides.add_slide(KOSONG); latar(s, "FFFFFF")
    kotak(s, 0, 0, 13.333, 1.68, isi=KHAKI)
    kisi(s, 0, 0, 13.333, 1.68)
    kotak(s, 0.6, 0.4, 0.1, 1.05, isi=ZAITUN)
    teks(s, 0.9, 0.36, 8, 0.3, [[("Bab 4", {"tebal": True, "warna": ZAITUN}), ("   Profil Responden Penelitian", {"warna": TEKS3})]], uk=13)
    teks(s, 0.9, 0.68, 10.0, 0.95, [[("Responden didominasi bintara dan tamtama, dan ", {}),
                                     ("80,2%", {"warna": ORG}), (" baru bertugas 12 bulan atau kurang di Yonif TP", {})]],
         uk=24, tebal=True, warna=NAVY, spasi=1.0)
    kris(s, 11.05, 0.45, pil=True)
    # peta tipologi wilayah (kiri)
    gambar(s, IK + "gunung-4E5B31.png", 0.6, 1.98, w=0.28)
    teks(s, 1.0, 1.95, 4.5, 0.34, "Tipologi wilayah", uk=13, tebal=True, warna=NAVY, tengah="m")
    kotak(s, 3.75, 1.92, 1.75, 0.4, isi=ZAITUN, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    teks(s, 3.75, 1.92, 1.75, 0.4, "n = 11.204", uk=13, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    MW = 5.1
    gambar(s, IMG + "peta-c-isi.png", 0.5, 2.45, w=MW)
    leg = (("3A4524", "47,9%", "Pegunungan/Papua"), ("7D8A55", "31,4%", "Dataran rendah/Sumatera"),
           ("B5BE92", "13,3%", "Hutan tropis/Kalimantan"), ("E9EAE2", "7,4%", "Wilayah lain (sisa)"))
    y = 4.55
    for c, v, t in leg:
        kotak(s, 0.6, y + 0.1, 0.34, 0.3, isi=c)
        teks(s, 1.1, y, 1.0, 0.5, v, uk=18, tebal=True, warna=NAVY, tengah="m")
        teks(s, 2.1, y, 3.2, 0.5, t, uk=13, warna=TEKS2, tengah="m")
        y += 0.52
    garis(s, 5.75, 1.98, 5.75, 6.85, KHAKI2, 1)
    # batang 100 persen (kanan)
    BX, BW = 6.1, 6.63
    baris = (("pangkat", "Golongan pangkat", [("Bintara", 56.1), ("Tamtama", 36.3), ("Perwira pertama", 7.0)]),
             ("kalender", "Masa tugas di Yonif TP", [("< 6 bulan", 41.2), ("6–12 bulan", 39.0), ("1–2 tahun", 17.0)]),
             ("keahlian", "Bidang keahlian", [("Infanteri", 69.6), ("Teknik sipil", 9.1), ("Kesehatan", 8.8)]))
    warna = [ZAITUN, ZAITUN2, ZAITUN3]
    y = 1.95
    for ik, judul, seg in baris:
        gambar(s, IK + f"{ik}-4E5B31.png", BX, y + 0.02, w=0.28)
        teks(s, BX + 0.4, y, 5, 0.32, judul, uk=13, tebal=True, warna=NAVY, tengah="m")
        by = y + 0.45; x = BX; kecil = []
        sisa = 100 - sum(v for _, v in seg)
        for i, (nm, v) in enumerate(seg):
            w = BW * v / 100
            kotak(s, x, by, w - 0.03, 0.6, isi=warna[i])
            if w > 1.3:
                teks(s, x + 0.12, by, w - 0.2, 0.6, f"{v:.1f}%".replace(".", ","), uk=16, tebal=True,
                     warna="FFFFFF" if i < 2 else NAVY, tengah="m")
                teks(s, x, by + 0.66, w, 0.28, nm, uk=12, warna=TEKS2)
            else:
                kecil.append(f"{nm} {v:.1f}%".replace(".", ","))
            x += w
        if sisa > 0.05:
            kotak(s, x, by, BW * sisa / 100, 0.6, isi=KHAKI2)
            kecil.append(f"lainnya (sisa) {sisa:.1f}%".replace(".", ","))
        if kecil:
            teks(s, BX + BW - 4.6, y, 4.6, 0.32, ", ".join(kecil), uk=12, warna=TEKS2, rata="r", tengah="m")
        y += 1.42
    kotak(s, BX, 6.3, BW, 0.6, isi=KHAKI)
    gambar(s, IK + "awas-D9600B.png", BX + 0.15, 6.45, w=0.3)
    teks(s, BX + 0.6, 6.3, BW - 0.75, 0.6, "Data menggambarkan persepsi personel tingkat pelaksana dan terkonsentrasi pada tipologi wilayah tertentu.",
         uk=12, warna=TEKS, tengah="m")
    kaki_sumber(s, "Data primer diolah peneliti (2026)", 9, "zaitun")
    return s

