"""Eksplorasi sampul lanjutan Gading Komando. Baseline pemilik (6 Des 2026): sampul 1 (Gerbang Kehormatan)
dan sampul 2 (Lambang Pemisah). Isi: baseline 1, dua turunan 1, baseline 2, dua turunan 2, tiga fusion 1+2."""
import sys
from bangun_gk import *  # noqa: F401,F403
from bangun_gk import (isi_9a, isi_12, sampul_1, sampul_2, bintang_bersayap, bintang_gbr, laurel, pembatas, pita_merah, jarak_huruf,
                       logo2, W, H, IMG)
import bangun_c as C

PETA_R = 17 / 46


# ------------------------------------------------------------------ elemen bersama
def judul_kecil(s, tb_teks, nomor):
    """Label kecil di pojok kiri bawah hanya untuk lembar eksplorasi (dibuang di deck final)."""
    return None


def pita_identitas(s, x, y, w, h=1.12, radius=0.22):
    """Pita merah identitas (dari sampul 3) dalam wadah membulat berbingkai emas, laurel di kedua ujung."""
    luar = kotak(s, x, y, w, h, isi=EM_GLP, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)
    gradien(luar, KILAP_D, 45); bayangan(luar, 0.18, 0.06, 0.45)
    t = 0.05
    d = kotak(s, x + t, y + t, w - 2 * t, h - 2 * t, isi=MRN1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)
    gradien(d, [(0, MRN2), (1, MRN0)], 90)
    cy = y + h / 2
    laurel(s, x + 0.55, cy + 0.02, 0.4, 200, 340, n=4, L=0.17, w=0.07)
    laurel(s, x + w - 0.55, cy + 0.02, 0.4, 160, 20, n=4, L=0.17, w=0.07)
    xl = x + 1.05
    tb = teks(s, xl, y + 0.1, 5, 0.26, "PROMOVENDUS", uk=10, tebal=True, warna=EM_T); jarak_huruf(tb, 2)
    teks(s, xl, y + 0.36, 6.6, 0.36, NAMA, uk=16, tebal=True, warna="FFFFFF", tengah="m")
    teks(s, xl, y + 0.72, 6.8, 0.3, "NIM 220240101018, " + PRODI, uk=11, warna="F1E6C8", tengah="m")
    xr = x + w - 1.05 - 3.9
    teks(s, xr, y + 0.24, 3.9, 0.4, UNHAN, uk=13, tebal=True, warna=EM_T, rata="r", tengah="m")
    teks(s, xr, y + 0.62, 3.9, 0.3, WAKTU, uk=12, warna="F1E6C8", rata="r", tengah="m")


def cahaya(s, cx, cy, w, h, warna="F6D365", alpha=0.4):
    r = kotak(s, cx - w / 2, cy - h / 2, w, h, isi=warna, bentuk=MSO_SHAPE.OVAL)
    gradien(r, [(0, warna, alpha), (0.55, warna, alpha * 0.35), (1, warna, 0)], radial=(0.5, 0.5))
    return r


def tirai(s, x, y, w, h, warna=HJ0, alpha=0.5):
    r = kotak(s, x, y, w, h, isi=warna)
    isi_alpha(r, warna, alpha)
    return r


def sudut(s, x, y, ax, ay, L=0.75, t=0.05):
    """Siku emas di pojok bingkai; ax, ay = arah lengan (+1/-1)."""
    x0 = x if ax > 0 else x - L
    y0 = y if ay > 0 else y - L
    emas(s, x0, y if ay > 0 else y - t, L, t, sudut=0, stops=KILAP_D)
    emas(s, x if ax > 0 else x - t, y0, t, L, sudut=90, stops=KILAP_D)
    xi, yi = x + ax * 0.12, y + ay * 0.12
    emas(s, xi if ax > 0 else xi - L * 0.55, yi if ay > 0 else yi - 0.02, L * 0.55, 0.02, sudut=0, stops=KILAP_D)
    emas(s, xi if ax > 0 else xi - 0.02, yi if ay > 0 else yi - L * 0.55, 0.02, L * 0.55, sudut=90, stops=KILAP_D)
    bintang_gbr(s, x + ax * 0.02, y + ay * 0.02, 0.26)


def bingkai_ganda(s, x, y, w, h, siku=True):
    kotak(s, x, y, w, h, garis=EM_GLP, tebal=1.0)
    kotak(s, x + 0.08, y + 0.08, w - 0.16, h - 0.16, garis="6E540C", tebal=0.5)
    if siku:
        for (px, ax) in ((x, 1), (x + w, -1)):
            for (py, ay) in ((y, 1), (y + h, -1)):
                sudut(s, px, py, ax, ay)


def peta_titik(s, MX, MY, MW, denyut=True, r=0.06):
    MH = MW * PETA_R
    for nm, lon, lat, dx, dy in PULAU:
        x, y = MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
        if denyut:
            for k, a in ((3.4, 0.16), (2.3, 0.3)):
                c = kotak(s, x - r * k, y - r * k, 2 * r * k, 2 * r * k, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
                isi_alpha(c, MERAH, a)
        o = kotak(s, x - r, y - r, 2 * r, 2 * r, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
        o.line.color.rgb = C.dasar_c.rgb("F6E7A9"); o.line.width = Pt(0.75)


def lencana(s, cx, cy, w, h, isi_atas="1F5537", isi_bawah=HJ0, tepi=0.07):
    """Lencana segi enam memanjang: bingkai emas berkilau, isi hijau."""
    def heks(cx, cy, w, h):
        k = h / 2
        return [(cx - w / 2 + k, cy - h / 2), (cx + w / 2 - k, cy - h / 2), (cx + w / 2, cy), (cx + w / 2 - k, cy + h / 2),
                (cx - w / 2 + k, cy + h / 2), (cx - w / 2, cy)]
    luar = poligon(s, heks(cx, cy, w, h), EM_GLP); gradien(luar, KILAP_D, 45); bayangan(luar, 0.16, 0.06, 0.45)
    dalam = poligon(s, heks(cx, cy, w - 2 * tepi * 1.6, h - 2 * tepi), HJ1)
    gradien(dalam, [(0, isi_atas), (1, isi_bawah)], 90)
    garis_dalam = poligon(s, heks(cx, cy, w - 2 * tepi * 3.2, h - 4 * tepi), HJ1)
    garis_dalam.fill.background(); garis_dalam.line.color.rgb = C.dasar_c.rgb("8C6D14"); garis_dalam.line.width = Pt(0.75)
    return dalam


def kicker(s, x, y, w, rata="l", uk=13, jarak=2.5, isi="SIDANG PROMOSI DOKTOR TERBUKA"):
    tb = teks(s, x, y, w, 0.32, isi, uk=uk, tebal=True, warna=EM_T, rata=rata, tengah="m")
    return jarak_huruf(tb, jarak)


def kolom_identitas(s, y0, xs=(0.7, 5.3, 9.2), ws=(4.2, 3.6, 3.5), label=MRN1, nilai=HJ1, garis_emas=True):
    kol = (("Promovendus", [NAMA], True), ("Program studi", ["Ilmu Pertahanan", "Konsentrasi Manajemen Pertahanan"], False),
           ("Tempat dan waktu", [UNHAN, WAKTU], False))
    for i, (lab, isi, tebal) in enumerate(kol):
        x = xs[i]
        tb = teks(s, x, y0, ws[i], 0.28, lab.upper(), uk=11, tebal=True, warna=label); jarak_huruf(tb, 2)
        teks(s, x, y0 + 0.33, ws[i], 0.9, isi, uk=15 if tebal else 13, tebal=tebal, warna=nilai if tebal else TEKS2, spasi=1.0)
        if i and garis_emas: emas(s, x - 0.3, y0, 0.02, 1.15, sudut=0, stops=KILAP)
    teks(s, xs[0], y0 + 0.87, ws[0], 0.3, "NIM 220240101018", uk=12, warna=TEKS2)


def strip_bawah(s, teks_=None):
    p = kotak(s, 0, 7.2, W, 0.3, isi=HJ1); gradien(p, [(0, HJ2), (1, HJ0)], 0)
    emas(s, 0, 7.17, W, 0.03, sudut=0, stops=KILAP_D)
    if teks_:
        tb = teks(s, 0, 7.2, W, 0.3, teks_, uk=9, tebal=True, warna=EM_T, rata="c", tengah="m"); jarak_huruf(tb, 3)


def latar_hijau_atas(s, YB, pusat=(0.72, 0.45)):
    latar(s, GADING)
    r = kotak(s, 0, 0, W, YB, isi=HJ1); gradien(r, [(0, "1F5537"), (0.6, "123522"), (1, "0A1D13")], radial=pusat)
    kisi(s, 0, 0, W, YB, 0.5, "18402A")
    kisi(s, 0, YB, W, H, 0.5, "EEE8D7")


# ================================================================== 1A: Gerbang Bertahta
def sampul_1a():
    """Baseline 1 dipertegas: peta emas berpendar di belakang, cahaya di balik lambang, bingkai bersiku,
    laurel lebih penuh, pita merah lebih lebar."""
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.42))
    MW = 11.8; MX = (W - MW) / 2; MY = 1.55
    gambar(s, IMG + "peta-h2.png", MX, MY, w=MW)
    tirai(s, 0, 0, W, H, HJ0, 0.62)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    gambar(s, IMG + "logo-unhan.png", 0.72, 0.62, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.72, 0.62, w=1.0, h=1.0)
    cahaya(s, W / 2, 0.95, 5.2, 1.7, alpha=0.32)
    bintang_bersayap(s, W / 2, 0.9, w=3.7)
    kicker(s, 2.5, 1.55, W - 5, rata="c", uk=14, jarak=3)
    laurel(s, 2.6, 2.95, 1.32, 206, 334, n=9, L=0.36, w=0.14)
    laurel(s, W - 2.6, 2.95, 1.32, 154, 26, n=9, L=0.36, w=0.14)
    teks(s, 2.3, 2.0, W - 4.6, 1.85, JUDUL, uk=31, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 4.15, lebar=6.8)
    tb = teks(s, 3, 4.4, W - 6, 0.3, "PROMOVENDUS", uk=12, tebal=True, warna=EM_T, rata="c"); jarak_huruf(tb, 2.5)
    teks(s, 1.5, 4.72, W - 3, 0.45, NAMA, uk=22, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 1.5, 5.22, W - 3, 0.32, "NIM 220240101018", uk=13, warna="D6DFD2", rata="c", tengah="m")
    teks(s, 1.5, 5.52, W - 3, 0.32, PRODI, uk=13, warna="D6DFD2", rata="c", tengah="m")
    pita_merah(s, W / 2, 6.1, 7.4, 0.58, UNHAN, uk=16)
    teks(s, 3, 6.78, W - 6, 0.3, WAKTU, uk=12, tebal=True, warna=EM_T, rata="c", tengah="m")
    return s


# ================================================================== 1B: Gerbang Berpita
def sampul_1b():
    """Baseline 1 (lambang, laurel, judul tengah) dengan identitas di pita merah membulat sampul 3."""
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.4))
    MW = 11.4; MX = (W - MW) / 2
    gambar(s, IMG + "peta-samar.png", MX, 1.3, w=MW)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    gambar(s, IMG + "logo-unhan.png", 0.72, 0.62, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.72, 0.62, w=1.0, h=1.0)
    cahaya(s, W / 2, 1.0, 5.0, 1.6, alpha=0.3)
    bintang_bersayap(s, W / 2, 0.98, w=3.5)
    kicker(s, 2.5, 1.72, W - 5, rata="c", uk=14, jarak=3)
    laurel(s, 2.6, 3.2, 1.3, 206, 334, n=9, L=0.36, w=0.14)
    laurel(s, W - 2.6, 3.2, 1.3, 154, 26, n=9, L=0.36, w=0.14)
    teks(s, 2.3, 2.2, W - 4.6, 2.0, JUDUL, uk=32, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 4.6, lebar=6.6)
    pita_identitas(s, 0.85, 5.55, W - 1.7, 1.15)
    return s


# ================================================================== 2A: Lambang Perisai
def sampul_2a():
    """Baseline 2 dengan lencana segi enam bersudut (lebih tegas daripada kapsul), titik merah berdenyut,
    garis ganda emas di pemisah, strip bawah bertulisan."""
    s = prs.slides.add_slide(KOSONG)
    YB = 4.75
    latar_hijau_atas(s, YB)
    MX, MY, MW = 6.2, 0.95, 6.75
    cahaya(s, MX + MW * 0.55, MY + MW * PETA_R * 0.5, MW * 0.95, MW * PETA_R * 1.3, alpha=0.18)
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    peta_titik(s, MX, MY, MW)
    logo2(s, 0.7, 0.5, d=0.85)
    kicker(s, 0.7, 1.58, 5.5)
    pembatas_kiri = emas(s, 0.7, 1.98, 1.1, 0.045, sudut=0); bayangan(pembatas_kiri, 0.08, 0, 0.5, "F6D365")
    bintang_gbr(s, 1.98, 2.0, 0.22)
    emas(s, 2.16, 1.98, 0.3, 0.045, sudut=0)
    teks(s, 0.7, 2.18, 5.75, 2.4, JUDUL, uk=27, tebal=True, warna="FFFFFF", spasi=1.03)
    gs = emas(s, 0, YB - 0.04, W, 0.05, sudut=90, stops=KILAP_D); bayangan(gs, 0.1, 0.03, 0.35)
    emas(s, 0, YB + 0.05, W, 0.015, sudut=0, stops=KILAP_D)
    lencana(s, W / 2, YB, 4.7, 1.12)
    bintang_bersayap(s, W / 2, YB - 0.01, w=2.8)
    kolom_identitas(s, 5.6)
    strip_bawah(s, "UNIVERSITAS PERTAHANAN REPUBLIK INDONESIA")
    return s


# ================================================================== 2B: Lambang Berpita
def sampul_2b():
    """Baseline 2 (judul kiri, peta emas kanan, gading bawah) dengan identitas di pita merah membulat."""
    s = prs.slides.add_slide(KOSONG)
    YB = 4.75
    latar_hijau_atas(s, YB)
    MX, MY, MW = 6.35, 1.05, 6.55
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    peta_titik(s, MX, MY, MW)
    logo2(s, 0.7, 0.5, d=0.85)
    kicker(s, 0.7, 1.55, 5.5)
    emas(s, 0.7, 1.95, 0.9, 0.04, sudut=0)
    kotak(s, 1.62, 1.95, 0.25, 0.04, isi=MERAH)
    teks(s, 0.7, 2.12, 5.75, 2.4, JUDUL, uk=27, tebal=True, warna="FFFFFF", spasi=1.03)
    gs = emas(s, 0, YB - 0.025, W, 0.05, sudut=90, stops=KILAP_D); bayangan(gs, 0.1, 0.03, 0.35)
    m = kotak(s, W / 2 - 2.25, YB - 0.5, 4.5, 1.0, isi=HJ1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    gradien(m, [(0, "1F5537"), (1, HJ0)], 90); bayangan(m, 0.14, 0.05, 0.4)
    kotak(s, W / 2 - 2.25, YB - 0.5, 4.5, 1.0, garis=EM_GLP, tebal=1.25, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    bintang_bersayap(s, W / 2, YB, w=2.7)
    pita_identitas(s, 0.85, 5.6, W - 1.7, 1.15)
    strip_bawah(s)
    return s


# ================================================================== F1: Fusion Tengah
def sampul_f1():
    """Atas = komposisi simetris sampul 1 (lambang, laurel, judul tengah) di atas peta emas samar;
    pemisah = pita merah Unhan; bawah = tiga kolom identitas gading sampul 2."""
    s = prs.slides.add_slide(KOSONG)
    YB = 4.85
    latar_hijau_atas(s, YB, pusat=(0.5, 0.4))
    MW = 10.6; MX = (W - MW) / 2
    gambar(s, IMG + "peta-h4.png", MX, 0.75, w=MW)
    tirai(s, 0, 0, W, YB, HJ0, 0.72)
    gambar(s, IMG + "logo-unhan.png", 0.6, 0.45, w=0.92, h=0.92 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.52, 0.45, w=0.92, h=0.92)
    cahaya(s, W / 2, 0.82, 5.0, 1.5, alpha=0.3)
    bintang_bersayap(s, W / 2, 0.8, w=3.3)
    kicker(s, 2.5, 1.38, W - 5, rata="c", uk=14, jarak=3)
    laurel(s, 2.6, 2.75, 1.2, 208, 332, n=8, L=0.34, w=0.13)
    laurel(s, W - 2.6, 2.75, 1.2, 152, 28, n=8, L=0.34, w=0.13)
    teks(s, 2.3, 1.8, W - 4.6, 1.75, JUDUL, uk=30, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 3.85, lebar=6.2)
    gs = emas(s, 0, YB - 0.025, W, 0.05, sudut=90, stops=KILAP_D); bayangan(gs, 0.1, 0.03, 0.35)
    pita_merah(s, W / 2, YB - 0.29, 6.8, 0.58, UNHAN, uk=15)
    kolom_identitas(s, 5.6)
    strip_bawah(s)
    return s


# ================================================================== F2: Fusion Peta Berbingkai
def sampul_f2():
    """Kerangka sampul 2 (judul kiri, peta emas kanan, gading bawah) diberi bingkai bersiku dan laurel sampul 1;
    lencana bersayap diapit laurel; tempat dan waktu di pita merah."""
    s = prs.slides.add_slide(KOSONG)
    YB = 4.75
    latar_hijau_atas(s, YB)
    MX, MY, MW = 6.35, 1.0, 6.45
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    peta_titik(s, MX, MY, MW, denyut=False)
    kotak(s, 0.28, 0.28, W - 0.56, YB - 0.28 - 0.25, garis=EM_GLP, tebal=0.75)
    for (px, ax) in ((0.28, 1), (W - 0.28, -1)):
        sudut(s, px, 0.28, ax, 1)
    logo2(s, 0.7, 0.58, d=0.82)
    kicker(s, 0.7, 1.6, 5.5)
    pembatas(s, 2.05, 2.08, lebar=2.7, d=0.18, jarak=0.25)
    teks(s, 0.7, 2.22, 5.7, 2.0, JUDUL, uk=26, tebal=True, warna="FFFFFF", spasi=1.03)
    gs = emas(s, 0, YB - 0.025, W, 0.05, sudut=90, stops=KILAP_D); bayangan(gs, 0.1, 0.03, 0.35)
    laurel(s, W / 2 - 2.75, YB + 0.12, 0.62, 215, 325, n=5, L=0.22, w=0.085)
    laurel(s, W / 2 + 2.75, YB + 0.12, 0.62, 145, 35, n=5, L=0.22, w=0.085)
    lencana(s, W / 2, YB, 4.5, 1.08)
    bintang_bersayap(s, W / 2, YB - 0.01, w=2.7)
    kol = (("Promovendus", [NAMA], True), ("Program studi", ["Ilmu Pertahanan", "Konsentrasi Manajemen Pertahanan"], False))
    for i, (x, w) in enumerate(((0.7, 4.3), (5.4, 3.4))):
        lab, isi, tebal = kol[i]
        tb = teks(s, x, 5.6, w, 0.28, lab.upper(), uk=11, tebal=True, warna=MRN1); jarak_huruf(tb, 2)
        teks(s, x, 5.93, w, 0.9, isi, uk=15 if tebal else 13, tebal=tebal, warna=HJ1 if tebal else TEKS2, spasi=1.0)
        if i: emas(s, x - 0.3, 5.6, 0.02, 1.15, sudut=0, stops=KILAP)
    teks(s, 0.7, 6.47, 4.3, 0.3, "NIM 220240101018", uk=12, warna=TEKS2)
    # pita merah tempat dan waktu
    RX, RY, RW, RH = 8.85, 5.62, 3.85, 1.08
    r = kotak(s, RX, RY, RW, RH, isi=MRN1); gradien(r, [(0, MRN2), (1, MRN0)], 90); bayangan(r, 0.14, 0.05, 0.4)
    emas(s, RX, RY, RW, 0.035, sudut=0, stops=KILAP_D); emas(s, RX, RY + RH - 0.035, RW, 0.035, sudut=0, stops=KILAP_D)
    tb = teks(s, RX + 0.25, RY + 0.14, RW - 0.4, 0.26, "TEMPAT DAN WAKTU", uk=10, tebal=True, warna=EM_T); jarak_huruf(tb, 2)
    teks(s, RX + 0.25, RY + 0.42, RW - 0.4, 0.6, [UNHAN, WAKTU], uk=11, warna="FFFFFF", spasi=1.0)
    strip_bawah(s)
    return s


# ================================================================== F3: Fusion Berpita
def sampul_f3():
    """Hijau malam penuh berbingkai bersiku (sampul 1), judul kiri dan peta emas kanan (sampul 2),
    lambang bersayap di atas judul, identitas di pita merah membulat (sampul 3)."""
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.72, 0.38))
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    MX, MY, MW = 6.35, 1.15, 6.4
    cahaya(s, MX + MW * 0.5, MY + MW * PETA_R * 0.55, MW, MW * PETA_R * 1.4, alpha=0.16)
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    peta_titik(s, MX, MY, MW)
    logo2(s, 0.75, 0.62, d=0.85)
    kicker(s, 0.75, 1.72, 5.5)
    emas(s, 0.75, 2.12, 0.9, 0.04, sudut=0)
    kotak(s, 1.67, 2.12, 0.25, 0.04, isi=MERAH)
    teks(s, 0.75, 2.28, 5.6, 2.3, JUDUL, uk=27, tebal=True, warna="FFFFFF", spasi=1.03)
    for x0, x1 in ((1.2, W / 2 - 1.45), (W / 2 + 1.45, W - 1.2)):
        g = emas(s, x0, 4.97, x1 - x0, 0.03, sudut=0, stops=KILAP_D); bayangan(g, 0.08, 0, 0.5, "F6D365")
    bintang_bersayap(s, W / 2, 4.98, w=2.5)
    pita_identitas(s, 0.85, 5.5, W - 1.7, 1.15)
    return s


if __name__ == "__main__":
    for f in (sampul_1, sampul_1a, sampul_1b, sampul_2, sampul_2a, sampul_2b, sampul_f1, sampul_f2, sampul_f3, isi_9a, isi_12):
        f()
    out = sys.argv[1] if len(sys.argv) > 1 else C.dasar_c.D + "/sg.pptx"
    prs.save(out)
    print(out)
