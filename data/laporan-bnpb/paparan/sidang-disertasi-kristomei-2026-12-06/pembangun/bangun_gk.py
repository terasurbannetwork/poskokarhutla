"""Eksplorasi arah Gading Komando (hijau, emas, aksen merah): 3 sampul berornamen militer
(bintang bersayap, laurel, garis tiga bintang), halaman isi bertab bab (2 gaya), dan contoh slide diagram.
Dua logo: Universitas Pertahanan dan Pascasarjana S3 Ilmu Pertahanan."""
import math, sys
from bangun_c import *  # noqa: F401,F403
from bangun_c import (prs, KOSONG, I, Pt, MSO_SHAPE, qn, etree, kisi, kotak, teks, gambar, garis, latar, poligon, busur,
                      gradien, bayangan, isi_alpha, kilap, emas, panel, kepala_merah, pil_emas, pil_nilai, latar_malam,
                      batang, legenda, kaki, catatan, judul_isi, BARIS, LEG, CATATAN, PULAU, campur)
import bangun_c as C

W, H = 13.333, 7.5
IMG, IK = C.IMG, C.IK
HJ0, HJ1, HJ2, HJ3 = C.HJ0, C.HJ1, C.HJ2, C.HJ3
GADING, KRM, KRM2 = C.GADING, C.KRM, C.KRM2
MRN0, MRN1, MRN2, MERAH = C.MRN0, C.MRN1, C.MRN2, C.MERAH
EM_T, EM_GLP, EM_TUA = C.EM_T, C.EM_GLP, C.EM_TUA
TEKS, TEKS2, TEKS3 = C.TEKS, C.TEKS2, C.TEKS3
KILAP, KILAP_D = C.KILAP, C.KILAP_D
JUDUL, NAMA, PRODI, UNHAN, WAKTU = C.JUDUL, C.NAMA, C.PRODI, C.UNHAN, C.WAKTU
BAB = ("Pendahuluan", "Landasan Teori", "Metodologi", "Hasil Penelitian", "Kesimpulan dan Saran")


# ------------------------------------------------------------------ tipografi berjarak
def jarak_huruf(tb, pt):
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r._r.get_or_add_rPr().set("spc", str(int(pt * 100)))
    return tb


def logo2(s, x, y, d=0.8, jarak=0.18, gelap=False):
    """Unhan lalu Pascasarjana, berdampingan."""
    gambar(s, IMG + "logo-unhan.png", x, y, w=d, h=d * 206 / 207)
    p = gambar(s, IMG + "logo-pasca.png", x + d + jarak, y, w=d, h=d)
    return p


# ------------------------------------------------------------------ ornamen militer (bentuk asli, bisa disunting)
def bintang5(s, cx, cy, R, rasio=0.4, bay=True):
    t = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = R if i % 2 == 0 else R * rasio
        t.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    sh = poligon(s, t, EM_GLP)
    gradien(sh, [(0, "FFF4CF"), (0.45, "E3C25E"), (0.75, "C9A227"), (1, "8A6A12")], 90)
    sh.line.color.rgb = C.rgb("7A5C0E"); sh.line.width = Pt(0.5)
    if bay: bayangan(sh, 0.06, 0.025, 0.45)
    return sh


def bulu(s, rx, ry, L, w, sudut, sisi, lengkung=0.08):
    """Satu bulu sayap: pangkal (rx, ry), panjang L, lebar w, sudut naik (derajat), sisi +1 kanan / -1 kiri."""
    a = math.radians(sudut)
    dx, dy = sisi * math.cos(a), -math.sin(a)
    nx, ny = -dy * sisi, dx * sisi  # normal ke atas
    nx, ny = (nx, ny) if ny < 0 else (-nx, -ny)
    atas, bawah = [], []
    N = 14
    for i in range(N + 1):
        t = i / N
        lebar = w / 2 * (0.55 + 0.45 * t)
        b = lengkung * L * t * t
        px, py = rx + dx * L * t + nx * b, ry + dy * L * t + ny * b
        atas.append((px + nx * lebar, py + ny * lebar)); bawah.append((px - nx * lebar, py - ny * lebar))
    # ujung membulat
    ex, ey = atas[-1][0] - nx * w / 2, atas[-1][1] - ny * w / 2
    ujung = []
    for k in range(1, 8):
        th = math.pi * k / 8
        ux = ex + (nx * math.cos(th) + dx * math.sin(th)) * w / 2
        uy = ey + (ny * math.cos(th) + dy * math.sin(th)) * w / 2
        ujung.append((ux, uy))
    sh = poligon(s, atas + ujung + bawah[::-1], EM_GLP)
    gradien(sh, [(0, "F6E7A9"), (0.5, "D9B44A"), (1, "8A6A12")], 90)
    sh.line.color.rgb = C.rgb("6E540C"); sh.line.width = Pt(0.6)
    return sh


def sayap(s, cx, cy, lebar=1.6, sisi=1, n=5):
    for k in range(n - 1, -1, -1):
        L = lebar * (1 - 0.14 * k)
        bulu(s, cx + sisi * 0.12, cy - 0.05 + k * 0.075, L, 0.17 - 0.012 * k, 16 - 6 * k, sisi)


def bintang_bersayap(s, cx, cy, w=3.2):
    """Lencana bintang bersayap (raster timbul dari ornamen.py), dipusatkan di (cx, cy)."""
    from PIL import Image as _I
    iw, ih = _I.open(IMG + "sayap-bintang.png").size
    h = w * ih / iw
    return gambar(s, IMG + "sayap-bintang.png", cx - w / 2, cy - h / 2, w=w, h=h)


def bintang_gbr(s, cx, cy, d):
    return gambar(s, IMG + "bintang-faset.png", cx - d / 2, cy - d * 0.53, w=d, h=d)


def daun(s, x, y, L, w, sudut):
    a = math.radians(sudut); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    t = []
    for i in range(13):
        u = i / 12; lw = w / 2 * math.sin(math.pi * u) ** 0.8
        t.append((x + dx * L * u + nx * lw, y + dy * L * u + ny * lw))
    for i in range(11, 0, -1):
        u = i / 12; lw = w / 2 * math.sin(math.pi * u) ** 0.8
        t.append((x + dx * L * u - nx * lw, y + dy * L * u - ny * lw))
    sh = poligon(s, t, EM_GLP)
    gradien(sh, [(0, "F3DE95"), (0.5, "D4AE45"), (1, "8A6A12")], 90)
    sh.line.color.rgb = C.rgb("6E540C"); sh.line.width = Pt(0.4)
    return sh


def laurel(s, cx, cy, R, a0, a1, n=8, L=0.3, w=0.12, sisi=-1):
    """Ranting laurel melengkung pada lingkaran (cx, cy, R) dari sudut a0 ke a1 (0 = atas, searah jarum jam)."""
    tangkai = busur(s, cx, cy, R - 0.012, R + 0.012, min(a0, a1), max(a0, a1), EM_GLP)
    gradien(tangkai, KILAP, 90)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        t = math.radians(a - 90)
        x, y = cx + R * math.cos(t), cy + R * math.sin(t)
        arah = 1 if a1 > a0 else -1
        sud_tan = a - 90 + 90 * arah  # arah tangen menuju ujung ranting
        skala = 1 - 0.35 * i / n
        for kel in (-1, 1):
            daun(s, x, y, L * skala * (1.0 if kel == 1 else 0.92), w * skala, sud_tan + kel * 38)
    # daun ujung
    t = math.radians(a1 - 90)
    daun(s, cx + R * math.cos(t), cy + R * math.sin(t), L * 0.6, w * 0.6, a1 - 90 + 90 * (1 if a1 > a0 else -1))


def pembatas(s, cx, y, lebar=6.0, d=0.24, jarak=0.33, nyala=True):
    sisi = lebar / 2 - 0.65
    for arah in (-1, 1):
        x0 = cx - 0.65 - sisi if arah < 0 else cx + 0.65
        for dy, h, kuat in ((0, 0.03, 1.0), (0.07, 0.012, 0.6)):
            r = kotak(s, x0, y - 0.015 + dy - 0.035, sisi, h, isi=EM_GLP)
            st = [(0, "E3C25E", 0.0), (1, "F6E7A9", kuat)]
            gradien(r, st if arah < 0 else st[::-1], 0)
            if nyala and dy == 0: bayangan(r, 0.1, 0, 0.55, "F6D365")
    for i in (-1, 0, 1):
        bintang_gbr(s, cx + i * jarak, y - 0.02, d * (1.25 if i == 0 else 1.05))


def pita_merah(s, cx, y, w, h, teks_, uk=14):
    ekor = 0.55
    for arah in (-1, 1):
        x = cx + arah * (w / 2 - 0.1)
        xx = x + arah * ekor
        t = [(x, y + 0.12), (xx, y + 0.12), (xx - arah * 0.18, y + 0.12 + h / 2), (xx, y + 0.12 + h), (x, y + 0.12 + h)]
        e = poligon(s, t, MRN0); gradien(e, [(0, MRN1), (1, "4E0B0E")], 90)
    r = kotak(s, cx - w / 2, y, w, h, isi=MRN1); gradien(r, [(0, MRN2), (1, MRN0)], 90); bayangan(r, 0.12, 0.04, 0.4)
    emas(s, cx - w / 2, y, w, 0.03, sudut=0, stops=KILAP_D); emas(s, cx - w / 2, y + h - 0.03, w, 0.03, sudut=0, stops=KILAP_D)
    teks(s, cx - w / 2, y, w, h, teks_, uk=uk, tebal=True, warna="FFFFFF", rata="c", tengah="m")


# ================================================================== SAMPUL 1: Gerbang Kehormatan (simetris)
def sampul_1():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.45))
    g = gambar(s, IMG + "peta-samar.png", 0.9, 1.6, w=11.5)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai = kotak(s, 0.25, 0.25, W - 0.5, H - 0.5, garis=EM_GLP, tebal=0.75)
    kotak(s, 0.33, 0.33, W - 0.66, H - 0.66, garis="6E540C", tebal=0.5)
    # logo di dua sudut
    gambar(s, IMG + "logo-unhan.png", 0.62, 0.55, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.62, 0.55, w=1.0, h=1.0)
    bintang_bersayap(s, W / 2, 0.92, w=3.3)
    tb = teks(s, 2.5, 1.48, W - 5, 0.34, "SIDANG PROMOSI DOKTOR TERBUKA", uk=14, tebal=True, warna=EM_T, rata="c", tengah="m")
    jarak_huruf(tb, 3)
    laurel(s, 2.75, 2.9, 1.2, 208, 332, n=8, L=0.34, w=0.13)
    laurel(s, W - 2.75, 2.9, 1.2, 152, 28, n=8, L=0.34, w=0.13)
    teks(s, 2.3, 1.95, W - 4.6, 1.85, JUDUL, uk=31, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 4.12, lebar=6.4)
    tb = teks(s, 3, 4.38, W - 6, 0.3, "PROMOVENDUS", uk=12, tebal=True, warna=EM_T, rata="c"); jarak_huruf(tb, 2.5)
    teks(s, 1.5, 4.7, W - 3, 0.45, NAMA, uk=21, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 1.5, 5.2, W - 3, 0.32, "NIM 220240101018", uk=13, warna="D6DFD2", rata="c", tengah="m")
    teks(s, 1.5, 5.5, W - 3, 0.32, PRODI, uk=13, warna="D6DFD2", rata="c", tengah="m")
    pita_merah(s, W / 2, 6.12, 6.6, 0.56, UNHAN, uk=15)
    teks(s, 3, 6.78, W - 6, 0.3, WAKTU, uk=12, tebal=True, warna=EM_T, rata="c", tengah="m")
    return s


# ================================================================== SAMPUL 2: Lambang Pemisah (hijau atas, gading bawah)
def sampul_2():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    YB = 4.75
    r = kotak(s, 0, 0, W, YB, isi=HJ1); gradien(r, [(0, "1F5537"), (0.6, "123522"), (1, "0A1D13")], radial=(0.72, 0.45))
    kisi(s, 0, 0, W, YB, 0.5, "18402A")
    kisi(s, 0, YB, W, H, 0.5, "EEE8D7")
    gambar(s, IMG + "peta-h4.png", 6.35, 1.05, w=6.55)
    MX, MY, MW = 6.35, 1.05, 6.55
    MH = MW * 17 / 46
    for nm, lon, lat, dx, dy in PULAU:
        x, y = MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
        kotak(s, x - 0.055, y - 0.055, 0.11, 0.11, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
    logo2(s, 0.7, 0.5, d=0.82)
    tb = teks(s, 0.7, 1.55, 5.5, 0.32, "SIDANG PROMOSI DOKTOR TERBUKA", uk=13, tebal=True, warna=EM_T, tengah="m")
    jarak_huruf(tb, 2.5)
    emas(s, 0.7, 1.95, 0.9, 0.04, sudut=0)
    kotak(s, 1.62, 1.95, 0.25, 0.04, isi=MERAH)
    teks(s, 0.7, 2.12, 5.75, 2.4, JUDUL, uk=27, tebal=True, warna="FFFFFF", spasi=1.03)
    # garis pemisah emas + lambang
    gs = emas(s, 0, YB - 0.025, W, 0.05, sudut=90, stops=KILAP_D); bayangan(gs, 0.1, 0.03, 0.35)
    m = kotak(s, W / 2 - 2.25, YB - 0.5, 4.5, 1.0, isi=HJ1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    gradien(m, [(0, "1F5537"), (1, HJ0)], 90); bayangan(m, 0.14, 0.05, 0.4)
    o = kotak(s, W / 2 - 2.25, YB - 0.5, 4.5, 1.0, garis=EM_GLP, tebal=1.25, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    bintang_bersayap(s, W / 2, YB, w=2.75)
    # tiga kolom identitas
    kol = (("Promovendus", [NAMA], True), ("Program studi", ["Ilmu Pertahanan", "Konsentrasi Manajemen Pertahanan"], False),
           ("Tempat dan waktu", [UNHAN, WAKTU], False))
    xs = (0.7, 5.3, 9.2); ws = (4.2, 3.6, 3.5)
    for i, (lab, isi, tebal) in enumerate(kol):
        x = xs[i]
        tb = teks(s, x, 5.55, ws[i], 0.28, lab.upper(), uk=11, tebal=True, warna=MRN1); jarak_huruf(tb, 2)
        teks(s, x, 5.88, ws[i], 0.9, isi, uk=15 if tebal else 13, tebal=tebal, warna=HJ1 if tebal else TEKS2, spasi=1.0)
        if i: emas(s, x - 0.3, 5.55, 0.02, 1.15, sudut=0, stops=KILAP)
    teks(s, 0.7, 6.42, 4.2, 0.3, "NIM 220240101018", uk=12, warna=TEKS2)
    p = kotak(s, 0, 7.2, W, 0.3, isi=HJ1); gradien(p, [(0, HJ2), (1, HJ0)], 0)
    emas(s, 0, 7.17, W, 0.03, sudut=0, stops=KILAP_D)
    return s


# ================================================================== SAMPUL 3: Peta Emas Upacara (pusat, peta timbul)
def sampul_3():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.62))
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    MX, MW = 2.85, 7.65
    MH = MW * 17 / 46; MY = 6.4 - MH
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    for nm, lon, lat, dx, dy in PULAU:
        x, y = MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
        kotak(s, x - 0.06, y - 0.06, 0.12, 0.12, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
    gambar(s, IMG + "logo-unhan.png", 0.55, 0.45, w=0.95, h=0.95 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.5, 0.45, w=0.95, h=0.95)
    bintang_bersayap(s, W / 2, 0.78, w=3.0)
    tb = teks(s, 2.5, 1.3, W - 5, 0.32, "SIDANG PROMOSI DOKTOR TERBUKA", uk=13, tebal=True, warna=EM_T, rata="c", tengah="m")
    jarak_huruf(tb, 3)
    teks(s, 1.6, 1.52, W - 3.2, 1.6, JUDUL, uk=30, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 3.38, lebar=5.2)
    # pita bawah penuh
    p = kotak(s, 0, 6.42, W, 1.08, isi=MRN1); gradien(p, [(0, MRN2), (1, MRN0)], 90)
    emas(s, 0, 6.38, W, 0.05, sudut=0, stops=KILAP_D)
    laurel(s, 0.95, 6.98, 0.42, 200, 340, n=4, L=0.17, w=0.07)
    laurel(s, W - 0.95, 6.98, 0.42, 160, 20, n=4, L=0.17, w=0.07)
    tb = teks(s, 1.6, 6.5, 5, 0.26, "PROMOVENDUS", uk=10, tebal=True, warna=EM_T); jarak_huruf(tb, 2)
    teks(s, 1.6, 6.75, 6.5, 0.36, NAMA, uk=16, tebal=True, warna="FFFFFF", tengah="m")
    teks(s, 1.6, 7.1, 6.5, 0.3, "NIM 220240101018, " + PRODI, uk=11, warna="F1E6C8", tengah="m")
    teks(s, 7.6, 6.68, 4.13, 0.4, UNHAN, uk=13, tebal=True, warna=EM_T, rata="r", tengah="m")
    teks(s, 7.6, 7.05, 4.13, 0.3, WAKTU, uk=12, warna="F1E6C8", rata="r", tengah="m")
    return s


# ================================================================== tab indikator
def tab_segmen(s, aktif, x0=0.6, x1=10.6, y=0.2, h=0.4):
    wadah = kotak(s, x0, y, x1 - x0, h, isi="FFFFFF", bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    isi_alpha(wadah, "FFFFFF", 0.07)
    kotak(s, x0, y, x1 - x0, h, garis="3C6B4C", tebal=0.75, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    lebar = (x1 - x0) / len(BAB)
    for i, nm in enumerate(BAB):
        x = x0 + i * lebar
        if i == aktif:
            pil_emas(s, x + 0.03, y + 0.03, lebar - 0.06, h - 0.06, "", uk=11)
            warna, tebal, wn = HJ0, True, MRN1
        else:
            warna, tebal, wn = ("D6DFD2" if i < aktif else "8FA593"), False, ("D6DFD2" if i < aktif else "8FA593")
        teks(s, x, y, lebar, h, [[(f"{i + 1}  ", {"tebal": True, "warna": wn}), (nm, {})]], uk=11, tebal=tebal, warna=warna,
             rata="c", tengah="m")


def tab_garis(s, aktif, x0=0.6, x1=10.6, y=0.18):
    lebar = (x1 - x0) / len(BAB)
    garis(s, x0, y + 0.44, x1, y + 0.44, "3C6B4C", 1)
    for i, nm in enumerate(BAB):
        x = x0 + i * lebar
        if i == aktif:
            warna = EM_T
            b = emas(s, x + 0.08, y + 0.41, lebar - 0.16, 0.06, sudut=90); bayangan(b, 0.08, 0, 0.6, "F6D365")
            kotak(s, x + 0.12, y + 0.13, 0.13, 0.13, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
        else:
            warna = "D6DFD2" if i < aktif else "7F977F"
        teks(s, x + (0.32 if i == aktif else 0.08), y, lebar - 0.3, 0.4,
             [[(f"{i + 1}  ", {"tebal": True}), (nm, {"tebal": i == aktif})]], uk=11, warna=warna, tengah="m")


def kepala_gk(s, gaya_tab, kicker, runs, aktif=3, hl=EM_T):
    """Kepala isi tanpa indikator tab: pil emas Bab N, kicker emas, lalu tiga bintang (pemilik 6 Des 2026)."""
    r = kotak(s, 0, 0, W, 1.98, isi=HJ1); gradien(r, [(0, "1F5537"), (1, HJ0)], 0)
    kisi(s, 0, 0, W, 1.98, 0.5, "1A4330")
    emas(s, 0, 1.98, W, 0.06, sudut=90, stops=KILAP_D)
    from PIL import ImageFont
    _f = ImageFont.truetype(C.dasar_c.D + "/../lo/user/fonts/Roboto-Bold.ttf", 140)
    polos = runs if isinstance(runs, str) else "".join(r[0] for par in runs for r in par)
    satu_baris = _f.getlength(polos) / 140 * 24 / 72 < 10.1
    y = 0.53 if satu_baris else 0.34
    xk = 0.6
    if aktif is not None:
        pil_emas(s, 0.6, y, 1.05, 0.4, "", uk=12)
        teks(s, 0.6, y, 1.05, 0.4, f"Bab {aktif + 1}", uk=13, tebal=True, warna=HJ0, rata="c", tengah="m")
        xk = 1.85
    teks(s, xk, y, 7, 0.4, kicker, uk=14, tebal=True, warna=EM_T, tengah="m")
    xb = xk + _f.getlength(kicker) / 140 * 14 / 72 + 0.28
    for i in range(3):
        bintang_gbr(s, xb + i * 0.24, y + 0.21, 0.2)
    teks(s, 0.6, y + 0.5, 10.3, 0.9, runs, uk=24, tebal=True, warna="FFFFFF", spasi=0.98)
    logo2(s, 11.0, 0.5, d=0.85, jarak=0.16)


def isi_profil(s, gaya_tab):
    latar(s, GADING)
    kepala_gk(s, gaya_tab, "Profil Responden Penelitian", judul_isi(EM_T))
    panel(s, 0.5, 2.28, 5.15, 0.85, stops_isi=[(0, MRN2), (1, MRN0)])
    gambar(s, IK + "pangkat-E3C25E.png", 0.8, 2.52, w=0.38)
    teks(s, 1.35, 2.28, 2.1, 0.85, "11.204", uk=31, tebal=True, warna=EM_T, tengah="m")
    teks(s, 3.4, 2.28, 2.1, 0.85, "responden", uk=16, tebal=True, warna="FFFFFF", tengah="m")
    gambar(s, IK + "gunung-1C4A2E.png", 0.6, 3.31, w=0.27)
    teks(s, 1.0, 3.27, 4, 0.34, "Tipologi wilayah", uk=13, tebal=True, warna=HJ1, tengah="m")
    gambar(s, IMG + "peta-ti-terang.png", 0.6, 3.68, w=4.1)
    legenda(s, 0.6, 5.25, langkah=0.42, w_label=3.0, pil_w=0.82, pil_h=0.32, uk_v=13, sw=0.26)
    panel(s, 5.9, 2.28, 6.93, 4.6)
    y = 2.43
    for ik, jd, seg in BARIS:
        batang(s, 6.15, y, 6.43, ik, jd, seg, h=0.48); y += 1.25
    catatan(s, 6.15, 6.18, 6.43, 0.55)
    kaki(s, 9, gelap=False)
    return s


def isi_9a():
    return isi_profil(prs.slides.add_slide(KOSONG), tab_segmen)


def isi_9b():
    return isi_profil(prs.slides.add_slide(KOSONG), tab_garis)


# ================================================================== contoh slide diagram (slide 12)
def isi_12():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    kepala_gk(s, tab_segmen, "Hasil Analisis Kuantitatif PLS-SEM",
              [[("Persepsi berpengaruh signifikan terhadap literasi dan dukungan, tetapi ", {}),
                ("literasi tidak berpengaruh signifikan terhadap dukungan", {"warna": EM_T})]])

    def simpul(x, y, kode, nama, gelap):
        if gelap:
            d = panel(s, x, y, 2.5, 1.32, stops_isi=[(0, "1F5537"), (1, HJ0)])
        else:
            d = panel(s, x, y, 2.5, 1.32)
        teks(s, x + 0.3, y + 0.14, 2.0, 0.45, kode, uk=24, tebal=True, warna=EM_T if gelap else HJ1)
        teks(s, x + 0.3, y + 0.6, 2.1, 0.6, nama, uk=13, warna="FFFFFF" if gelap else TEKS2, spasi=0.95)
    simpul(0.6, 3.95, "PTP", "Persepsi terhadap Peran TNI", True)
    simpul(3.55, 2.35, "LHR", "Literasi Hukum dan Regulasi", False)
    simpul(6.5, 3.95, "DHP", "Dukungan dan Harapan terhadap Peran TNI", True)
    garis(s, 2.3, 3.95, 3.55, 3.25, HJ1, 3, panah=True)
    garis(s, 3.1, 4.61, 6.5, 4.61, HJ1, 3, panah=True)
    garis(s, 6.05, 3.25, 7.3, 3.95, TEKS3, 2, panah=True, dash=True)

    def label(x, y, b, p, sig):
        r = kotak(s, x, y, 1.75, 0.82, isi="FFFFFF", garis=EM_GLP if sig else "B9B3A2", tebal=1.25); bayangan(r, 0.08, 0.03, 0.2)
        teks(s, x, y + 0.06, 1.75, 0.36, f"β = {b}", uk=16, tebal=True, warna=HJ1 if sig else TEKS3, rata="c")
        teks(s, x, y + 0.42, 1.75, 0.32, f"p {p}, {'signifikan' if sig else 'tidak signifikan'}", uk=12,
             warna=EM_TUA if sig else MRN1, tebal=True, rata="c")
    label(0.85, 2.7, "0,677", "< 0,001", True)
    label(4.0, 4.82, "0,489", "< 0,001", True)
    label(7.05, 2.6, "0,175", "= 0,060", False)
    d = panel(s, 0.6, 5.98, 8.4, 0.88)
    teks(s, 0.85, 5.98, 1.5, 0.88, "Mediasi", uk=14, tebal=True, warna=HJ1, tengah="m")
    for i, k in enumerate(("PTP", "LHR", "DHP")):
        xx = 2.2 + i * 1.15
        pil_nilai(s, xx, 6.22, 0.8, 0.4, k, uk=13, warna_isi=HJ2)
        if i < 2: garis(s, xx + 0.82, 6.42, xx + 1.13, 6.42, HJ1, 1.5, panah=True)
    teks(s, 5.75, 5.98, 3.15, 0.88, [[("β = 0,119, p = 0,063", {"tebal": True, "uk": 16, "warna": HJ1})],
                                     [("tidak signifikan", {"warna": MRN1, "tebal": True})]], uk=13, tengah="m")
    PX, PW = 9.3, 3.53
    panel(s, PX, 2.35, PW, 4.51, stops_isi=[(0, "1F5537"), (1, HJ0)])
    kepala_merah(s, PX + 0.045, 2.395, PW - 0.09, 0.42, "Daya jelas model (R²)", uk=13)
    for i, (v, lab) in enumerate(((0.459, "variasi literasi hukum dijelaskan oleh persepsi"),
                                  (0.386, "variasi dukungan dijelaskan oleh persepsi dan literasi"))):
        yy = 2.98 + i * 1.22
        teks(s, PX + 0.3, yy, 2.8, 0.5, f"{v * 100:.1f}%".replace(".", ","), uk=28, tebal=True, warna=EM_T)
        kotak(s, PX + 0.3, yy + 0.55, 2.9, 0.09, isi="2A5A3E")
        emas(s, PX + 0.3, yy + 0.55, 2.9 * v, 0.09, sudut=90)
        teks(s, PX + 0.3, yy + 0.7, 2.95, 0.45, lab, uk=12, warna="D6DFD2")
    emas(s, PX + 0.3, 5.48, PW - 0.6, 0.015, sudut=0, stops=KILAP_D)
    teks(s, PX + 0.3, 5.58, 2.95, 1.05, [[("Ukuran efek (f²)", {"tebal": True, "warna": EM_T})],
                                         [("PTP ke DHP sedang, 0,211", {})], [("LHR ke DHP kecil, 0,027", {})]], uk=13, warna="FFFFFF")
    C.SUMBER = "Data primer diolah peneliti (2026), Tabel 5"
    kaki(s, 12, gelap=False)
    C.SUMBER = "Data primer diolah peneliti (2026)"
    return s


if __name__ == "__main__":
    for f in (sampul_1, sampul_2, sampul_3, isi_9a, isi_9b, isi_12):
        f()
    out = sys.argv[1] if len(sys.argv) > 1 else C.dasar_c.D + "/gk.pptx"
    prs.save(out)
    print(out)
