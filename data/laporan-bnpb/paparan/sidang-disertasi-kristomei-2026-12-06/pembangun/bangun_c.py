"""Arah C asli + empat varian hijau-emas-merah (aturan warna slide referensi tim):
latar hijau hutan, bingkai emas berkilau, panel krem, kepala merah marun (aksen utama), biru tua (aksen kedua).
Kedalaman dari gradien, bayangan, dan kilau emas. Isi tetap wording slide lama."""
import sys
from dasar_c import *  # noqa: F401,F403
from dasar_c import prs, KOSONG, I, Pt, MSO_SHAPE, qn, etree, kisi, c_sampul, c_isi, kotak, teks, gambar, garis, bintang, kris, latar, rgb

W, H = 13.333, 7.5
HJ0, HJ1, HJ2, HJ3 = "0B2016", "12301F", "1C4A2E", "2E6B42"
GADING, GADING2, KRM, KRM2 = "F7F2E6", "ECE5D2", "FBF5E4", "E3D9BC"
MRN0, MRN1, MRN2, MERAH = "6E1014", "8E1A1F", "B3262B", "B3122B"
BIRU0, BIRU1 = "0B2447", "163F73"
EM_T, EM_GLP, EM_TUA = "EBCB6B", "C9A227", "9C7A12"
TEKS, TEKS2, TEKS3 = "1A1A1A", "2E3440", "6B7280"
KILAP = [(0, "F6E7A9"), (0.42, "DDB955"), (0.58, "C9A227"), (1, "8A6A12")]
KILAP_D = [(0, "8A6A12"), (0.3, "DDB955"), (0.5, "F6E7A9"), (0.7, "DDB955"), (1, "8A6A12")]

JUDUL = "Model Pengembangan Kesiapan Yonif Teritorial Pembangunan dalam Strategi Pertahanan Pulau Besar di Indonesia"
NAMA = "Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)"
PRODI = "Program Studi Ilmu Pertahanan, Konsentrasi Manajemen Pertahanan"
UNHAN = "Universitas Pertahanan Republik Indonesia"
WAKTU = "Jakarta, 8 Desember 2026"
import dasar_c
IK, IMG = dasar_c.IK, dasar_c.IMG

BARIS = (("pangkat", "Golongan pangkat", [("Bintara", 56.1), ("Tamtama", 36.3), ("Perwira pertama", 7.0)]),
         ("kalender", "Masa tugas di Yonif TP", [("< 6 bulan", 41.2), ("6–12 bulan", 39.0), ("1–2 tahun", 17.0)]),
         ("keahlian", "Bidang keahlian", [("Infanteri", 69.6), ("Teknik sipil", 9.1), ("Kesehatan", 8.8)]))
LEG = (("12301F", "47,9%", "Pegunungan/Papua"), ("2E6B42", "31,4%", "Dataran rendah/Sumatera"),
       ("EMAS", "13,3%", "Hutan tropis/Kalimantan"), ("E1DFD3", "7,4%", "Wilayah lain (sisa)"))
CATATAN = "Data menggambarkan persepsi personel tingkat pelaksana dan terkonsentrasi pada tipologi wilayah tertentu."
SUMBER = "Data primer diolah peneliti (2026)"
PULAU = (("Sumatra", 101.5, 0.2, 0.15, -0.55), ("Kalimantan", 114.0, 0.2, -0.3, -0.75), ("Sulawesi", 121.0, -2.0, 0.55, -0.8),
         ("Jawa", 110.0, -7.3, -0.4, 0.3), ("Papua", 138.5, -4.2, -0.6, 0.35))


def judul_isi(hl):
    return [[("Responden didominasi bintara dan tamtama, dan ", {}), ("80,2%", {"warna": hl}),
             (" baru bertugas 12 bulan atau kurang di Yonif TP", {})]]


# ------------------------------------------------------------------ efek kedalaman
def campur(a, b, f):
    pa, pb = [int(a[i:i + 2], 16) for i in (0, 2, 4)], [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(x * (1 - f) + y * f):02X}" for x, y in zip(pa, pb))


def gradien(sh, stops, sudut=90, radial=None):
    spPr = sh._element.spPr
    for tag in ("a:solidFill", "a:noFill", "a:gradFill"):
        for e in spPr.findall(qn(tag)): spPr.remove(e)
    g = etree.Element(qn("a:gradFill")); g.set("rotWithShape", "1")
    gl = etree.SubElement(g, qn("a:gsLst"))
    for st in stops:
        gs = etree.SubElement(gl, qn("a:gs")); gs.set("pos", str(int(st[0] * 100000)))
        c = etree.SubElement(gs, qn("a:srgbClr")); c.set("val", st[1])
        if len(st) > 2: etree.SubElement(c, qn("a:alpha")).set("val", str(int(st[2] * 100000)))
    if radial:
        p = etree.SubElement(g, qn("a:path")); p.set("path", "circle")
        f = etree.SubElement(p, qn("a:fillToRect")); cx, cy = radial
        for k, v in (("l", cx), ("t", cy), ("r", 1 - cx), ("b", 1 - cy)): f.set(k, str(int(v * 100000)))
    else:
        l = etree.SubElement(g, qn("a:lin")); l.set("ang", str(int(sudut * 60000))); l.set("scaled", "0")
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None: geom = spPr.find(qn("a:custGeom"))
    geom.addnext(g)
    return sh


def bayangan(sh, blur=0.14, jarak=0.05, alpha=0.28, warna="000000", arah=90):
    spPr = sh._element.spPr
    for e in spPr.findall(qn("a:effectLst")): spPr.remove(e)
    el = etree.SubElement(spPr, qn("a:effectLst"))
    o = etree.SubElement(el, qn("a:outerShdw"))
    o.set("blurRad", str(int(blur * 914400))); o.set("dist", str(int(jarak * 914400))); o.set("dir", str(arah * 60000))
    o.set("algn", "t"); o.set("rotWithShape", "0")
    c = etree.SubElement(o, qn("a:srgbClr")); c.set("val", warna)
    etree.SubElement(c, qn("a:alpha")).set("val", str(int(alpha * 100000)))
    return sh


def isi_alpha(sh, hexc, alpha):
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(hexc)
    c = sh._element.spPr.find(qn("a:solidFill"))[0]
    etree.SubElement(c, qn("a:alpha")).set("val", str(int(alpha * 100000)))
    return sh


def kilap(sh, hexc):
    if hexc == "EMAS": return gradien(sh, KILAP, 90)
    return gradien(sh, [(0, campur(hexc, "FFFFFF", 0.22)), (0.5, hexc), (1, campur(hexc, "000000", 0.15))], 90)


def emas(s, x, y, w, h, bentuk=MSO_SHAPE.RECTANGLE, sudut=90, stops=None, radius=None):
    r = kotak(s, x, y, w, h, isi=EM_GLP, bentuk=bentuk, radius=radius)
    return gradien(r, stops or KILAP, sudut)


def panel(s, x, y, w, h, isi=KRM, tepi=0.045, bay=True, stops_isi=None):
    """Panel berbingkai emas berkilau (gradien diagonal) dengan bayangan."""
    luar = emas(s, x, y, w, h, sudut=45, stops=KILAP_D)
    if bay: bayangan(luar, 0.16, 0.06, 0.35)
    dalam = kotak(s, x + tepi, y + tepi, w - 2 * tepi, h - 2 * tepi, isi=isi)
    if stops_isi: gradien(dalam, stops_isi, 90)
    return dalam


def kepala_merah(s, x, y, w, h, judul, ik=None, kanan=None, warna=(MRN2, MRN0), uk=14):
    r = kotak(s, x, y, w, h, isi=warna[0]); gradien(r, [(0, warna[0]), (1, warna[1])], 90)
    emas(s, x, y + h, w, 0.03, sudut=0, stops=KILAP_D)
    tx = x + 0.18
    if ik:
        gambar(s, IK + f"{ik}-E3C25E.png", x + 0.16, y + (h - 0.26) / 2, w=0.26); tx = x + 0.55
    teks(s, tx, y, w - (tx - x) - 0.15, h, judul, uk=uk, tebal=True, warna="FFFFFF", tengah="m")
    if kanan: teks(s, x + w - 4.2, y, 4.05, h, kanan, uk=11, warna="F1E6C8", rata="r", tengah="m")
    return r


def pil_emas(s, x, y, w, h, isi, uk=13, warna=HJ0):
    r = emas(s, x, y, w, h, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    bayangan(r, 0.08, 0.03, 0.3)
    teks(s, x, y, w, h, isi, uk=uk, tebal=True, warna=warna, rata="c", tengah="m")
    return r


def pil_nilai(s, x, y, w, h, isi, uk=14, warna_isi=HJ2, warna=None):
    r = kotak(s, x, y, w, h, isi=warna_isi, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5); kilap(r, warna_isi)
    teks(s, x, y, w, h, isi, uk=uk, tebal=True, warna=warna or "FFFFFF", rata="c", tengah="m")


def bintang3(s, x, y, d=0.2, jarak=0.27):
    for i in range(3):
        b = bintang(s, x + i * jarak, y, d, EM_GLP); gradien(b, KILAP, 90)


def latar_malam(s, pusat=(0.62, 0.45)):
    latar(s, HJ0)
    r = kotak(s, 0, 0, W, H, isi=HJ1)
    gradien(r, [(0, "21573A"), (0.55, "143723"), (1, "081A11")], radial=pusat)


def penanda(s, MX, MY, MW, warna_garis, warna_teks, cincin=EM_GLP, titik=MERAH):
    MH = MW * 17.0 / 46.0
    for nm, lon, lat, dx, dy in PULAU:
        x, y = MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
        r = kotak(s, x - 0.11, y - 0.11, 0.22, 0.22, isi=cincin, bentuk=MSO_SHAPE.OVAL); gradien(r, KILAP, 90)
        bayangan(r, 0.06, 0.02, 0.4)
        kotak(s, x - 0.065, y - 0.065, 0.13, 0.13, isi=titik, bentuk=MSO_SHAPE.OVAL)
        garis(s, x + (0.1 if dx > 0 else -0.1 if dx < 0 else 0), y + (0.1 if dy > 0 else -0.1), x + dx, y + dy, warna_garis, 0.75)
        teks(s, x + dx - (0 if dx >= 0 else 1.2), y + dy - 0.16, 1.2, 0.3, nm, uk=12, tebal=True, warna=warna_teks,
             rata="l" if dx >= 0 else "r", tengah="m")


def tik_bujur(s, MX, MY, MW, warna):
    MH = MW * 17.0 / 46.0
    for lon in range(95, 145, 5):
        x = MX + (lon - 95.0) / 46.0 * MW
        garis(s, x, MY + MH + 0.05, x, MY + MH + 0.15, warna, 0.75)
        teks(s, x - 0.35, MY + MH + 0.17, 0.7, 0.22, f"{lon}° BT", uk=10, warna=warna, rata="c")


def batang(s, BX, y, BW, ik, judul, seg, warna=(HJ1, HJ3, "EMAS"), h=0.55, label_dalam=False, ik_hex=EM_TUA,
           warna_judul=HJ1, warna_label=TEKS2, sisa_warna=KRM2, judul_on=True, kanan_y=None):
    if judul_on:
        gambar(s, IK + f"{ik}-{ik_hex}.png", BX, y + 0.03, w=0.27)
        teks(s, BX + 0.4, y, 5, 0.32, judul, uk=13, tebal=True, warna=warna_judul, tengah="m")
    by = y + (0.42 if judul_on else 0)
    trek = kotak(s, BX, by, BW, h, isi=sisa_warna); bayangan(trek, 0.07, 0.025, 0.25)
    x = BX; kecil = []
    for i, (nm, v) in enumerate(seg):
        w = BW * v / 100
        r = kotak(s, x, by, w - 0.03, h, isi=warna[i] if warna[i] != "EMAS" else EM_GLP); kilap(r, warna[i])
        tw = HJ0 if warna[i] == "EMAS" else "FFFFFF"
        nilai = f"{v:.1f}%".replace(".", ",")
        if label_dalam and w > 2.0:
            teks(s, x + 0.14, by, w - 0.25, h, [[(nm + "  ", {"tebal": False}), (nilai, {})]], uk=14, tebal=True, warna=tw, tengah="m")
        elif not label_dalam and w > 1.3:
            teks(s, x + 0.12, by, w - 0.2, h, nilai, uk=16, tebal=True, warna=tw, tengah="m")
            teks(s, x, by + h + 0.05, w, 0.28, nm, uk=12, warna=warna_label)
        else:
            kecil.append(f"{nm} {nilai}")
        x += w
    sisa = 100 - sum(v for _, v in seg)
    if sisa > 0.05: kecil.append(f"lainnya (sisa) {sisa:.1f}%".replace(".", ","))
    if kecil:
        ky = y if kanan_y is None else kanan_y
        teks(s, BX + BW - 4.6, ky, 4.6, 0.32, ", ".join(kecil), uk=12, warna=warna_label, rata="r", tengah="m")


def legenda(s, x, y, langkah=0.52, w_label=3.0, warna_label=TEKS2, pil=HJ2, pil_w=0.92, pil_h=0.36, uk_v=14, uk_l=13, sw=0.3):
    for i, (c, v, t) in enumerate(LEG):
        yy = y + i * langkah
        k = kotak(s, x, yy + 0.06 + (pil_h - sw) / 2, sw * 1.07, sw, isi=EM_GLP if c == "EMAS" else c); kilap(k, c)
        pil_nilai(s, x + 0.45, yy + 0.06, pil_w, pil_h, v, uk=uk_v, warna_isi=pil)
        teks(s, x + 0.58 + pil_w, yy, w_label, pil_h + 0.12, t, uk=uk_l, warna=warna_label, tengah="m", spasi=0.92)


def kaki(s, hal, gelap=True, x0=0.6, x1=12.73):
    emas(s, x0, 7.0, x1 - x0, 0.025, sudut=0, stops=KILAP_D)
    teks(s, x0, 7.07, 9, 0.32, [[("Sumber: ", {"tebal": True}), (SUMBER, {})]], uk=11,
         warna="C3CEBE" if gelap else TEKS3, tengah="m")
    pil_emas(s, x1 - 0.55, 7.07, 0.55, 0.32, str(hal), uk=11)


def catatan(s, x, y, w, h, gelap=False):
    r = kotak(s, x, y, w, h, isi="FFFFFF" if not gelap else HJ2)
    if gelap: isi_alpha(r, "FFFFFF", 0.07)
    else: gradien(r, [(0, "FFFFFF"), (1, "F7EFDB")], 90)
    if not gelap: kotak(s, x, y, w, h, garis="E3D9BC", tebal=0.75)
    gambar(s, IK + ("awas-B3122B.png" if not gelap else "awas-E3C25E.png"), x + 0.2, y + (h - 0.28) / 2, w=0.28)
    teks(s, x + 0.62, y, w - 0.75, h, CATATAN, uk=12, warna=TEKS if not gelap else "E8EDE4", tengah="m")


def kartu_identitas(s, KX, KY, KW, KH, kepala=(MRN2, MRN0), label=MRN1):
    d = panel(s, KX, KY, KW, KH)
    kepala_merah(s, KX + 0.045, KY + 0.045, KW - 0.09, 0.45, UNHAN, uk=12, warna=kepala)
    rows = (("Promovendus", NAMA, 0.8), ("Nomor induk mahasiswa", "220240101018", 0.62),
            ("Program studi", "Ilmu Pertahanan, Konsentrasi Manajemen Pertahanan", 0.8), ("Tempat dan waktu", WAKTU, 0.6))
    y = KY + 0.68
    for lab, v, t in rows:
        teks(s, KX + 0.25, y, KW - 0.5, 0.22, lab, uk=10, tebal=True, warna=label)
        teks(s, KX + 0.25, y + 0.22, KW - 0.5, 0.5, v, uk=12, tebal=lab == "Promovendus", warna=TEKS, spasi=0.95)
        y += t


# ============================================================ V1: Malam Berbingkai (gelap, berbingkai emas)
def v1_sampul():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.68, 0.62))
    kisi(s, 0, 0, W, H, 0.5, "18402A")
    MX, MY, MW = 4.85, 3.35, 8.2
    gambar(s, IMG + "peta-h2.png", MX, MY, w=MW)
    penanda(s, MX, MY, MW, "C9A227", "F3EAD0")
    tik_bujur(s, MX, MY, MW, "8E9C86")
    pil_emas(s, 0.6, 0.5, 3.75, 0.42, "Sidang Promosi Doktor Terbuka", uk=13)
    bintang3(s, 4.55, 0.61)
    teks(s, 0.6, 1.1, 9.4, 2.0, JUDUL, uk=30, tebal=True, warna=EM_T, spasi=1.02)
    kris(s)
    kartu_identitas(s, 0.6, 3.45, 3.9, 3.5)
    return s


def v1_isi():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.3))
    pil_emas(s, 0.6, 0.42, 1.0, 0.36, "Bab 4", uk=12)
    teks(s, 1.75, 0.42, 6, 0.36, "Profil Responden Penelitian", uk=13, warna="C3CEBE", tengah="m")
    teks(s, 0.6, 0.88, 10.6, 0.95, judul_isi("FFFFFF"), uk=24, tebal=True, warna=EM_T, spasi=1.0)
    kris(s)
    # panel kiri: tipologi
    panel(s, 0.5, 1.95, 5.15, 4.9)
    kepala_merah(s, 0.545, 1.995, 5.06, 0.45, "Tipologi wilayah", ik="gunung")
    pil_nilai(s, 3.85, 2.06, 1.6, 0.33, "n = 11.204", uk=12, warna_isi=HJ2)
    gambar(s, IMG + "peta-ti-terang.png", 0.75, 2.6, w=4.7)
    legenda(s, 0.75, 4.45, langkah=0.55, w_label=3.0)
    # panel kanan: komposisi
    panel(s, 5.9, 1.95, 6.93, 4.9)
    y = 2.12
    for ik, jd, seg in BARIS:
        batang(s, 6.15, y, 6.43, ik, jd, seg, h=0.5); y += 1.3
    catatan(s, 6.15, 6.1, 6.43, 0.55)
    kaki(s, 9, gelap=True)
    return s


# ============================================================ V2: Gading Komando (terang, kepala hijau)
def v2_sampul():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    kisi(s, 0, 0, W, H, 0.5, "EEE8D7")
    MX, MY, MW = 4.85, 3.35, 8.2
    gambar(s, IMG + "peta-h1.png", MX, MY, w=MW)
    penanda(s, MX, MY, MW, HJ1, HJ1)
    tik_bujur(s, MX, MY, MW, TEKS3)
    a = kotak(s, 0.6, 0.55, 0.1, 2.3, isi=MERAH); gradien(a, [(0, MRN2), (1, MRN0)], 90)
    bintang3(s, 0.9, 0.56, 0.2)
    teks(s, 1.75, 0.5, 6, 0.32, "Sidang Promosi Doktor Terbuka", uk=15, tebal=True, warna=MRN1, tengah="m")
    teks(s, 0.9, 0.92, 8.6, 2.0, JUDUL, uk=30, tebal=True, warna=HJ1, spasi=1.02)
    kris(s)
    kartu_identitas(s, 0.6, 3.45, 3.9, 3.5, kepala=(HJ2, HJ0), label=MRN1)
    # pita bawah
    r = kotak(s, 0, 7.22, W, 0.28, isi=HJ1); gradien(r, [(0, HJ2), (1, HJ0)], 0)
    emas(s, 0, 7.19, W, 0.03, sudut=0, stops=KILAP_D)
    return s


def v2_isi():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    r = kotak(s, 0, 0, W, 1.72, isi=HJ1); gradien(r, [(0, HJ2), (1, HJ0)], 0)
    kisi(s, 0, 0, W, 1.72, 0.5, "1D4430")
    emas(s, 0, 1.72, W, 0.06, sudut=90, stops=KILAP_D)
    pil_emas(s, 0.6, 0.32, 1.0, 0.36, "Bab 4", uk=12)
    teks(s, 1.75, 0.32, 6, 0.36, "Profil Responden Penelitian", uk=13, warna="C3CEBE", tengah="m")
    teks(s, 0.6, 0.76, 10.6, 0.95, judul_isi(EM_T), uk=24, tebal=True, warna="FFFFFF", spasi=1.0)
    kris(s)
    # KPI merah
    d = panel(s, 0.5, 2.05, 5.15, 0.92, stops_isi=[(0, MRN2), (1, MRN0)])
    gambar(s, IK + "pangkat-E3C25E.png", 0.8, 2.31, w=0.4)
    teks(s, 1.4, 2.05, 2.1, 0.92, "11.204", uk=32, tebal=True, warna=EM_T, tengah="m")
    teks(s, 3.45, 2.05, 2.0, 0.92, "responden", uk=16, tebal=True, warna="FFFFFF", tengah="m")
    # peta + legenda (tanpa panel, di atas gading)
    gambar(s, IK + "gunung-1C4A2E.png", 0.6, 3.17, w=0.27)
    teks(s, 1.0, 3.13, 4, 0.34, "Tipologi wilayah", uk=13, tebal=True, warna=HJ1, tengah="m")
    gambar(s, IMG + "peta-ti-terang.png", 0.6, 3.55, w=4.6)
    legenda(s, 0.6, 5.3, langkah=0.42, w_label=3.0, pil_w=0.82, pil_h=0.32, uk_v=13, sw=0.26)
    # kanan: tiga baris dalam panel
    panel(s, 5.9, 2.05, 6.93, 4.8)
    y = 2.25
    for ik, jd, seg in BARIS:
        batang(s, 6.15, y, 6.43, ik, jd, seg); y += 1.25
    catatan(s, 6.15, 6.03, 6.43, 0.6)
    kaki(s, 9, gelap=False)
    return s


# ============================================================ V3: Panel Upacara (belah: panel hijau berbingkai + gading)
def v3_sampul():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    kisi(s, 5.6, 0, W, H, 0.5, "EEE8D7")
    r = kotak(s, 0, 0, 5.6, H, isi=HJ1); gradien(r, [(0, "21573A"), (1, HJ0)], 90)
    emas(s, 5.6, 0, 0.07, H, sudut=0, stops=KILAP_D)
    # bingkai ganda emas
    for ins, t in ((0.3, 1.5), (0.4, 0.5)):
        b = kotak(s, ins, ins, 5.6 - 2 * ins, H - 2 * ins, garis=EM_GLP, tebal=t)
    bintang3(s, 0.8, 0.82)
    teks(s, 0.8, 1.15, 4.3, 0.32, "Sidang Promosi Doktor Terbuka", uk=14, tebal=True, warna=EM_T, tengah="m")
    teks(s, 0.8, 1.6, 4.2, 3.0, JUDUL, uk=25, tebal=True, warna="FFFFFF", spasi=1.03)
    emas(s, 0.8, 4.55, 1.2, 0.05, sudut=0)
    teks(s, 0.8, 4.75, 4.2, 0.3, "Promovendus", uk=11, tebal=True, warna=EM_T)
    teks(s, 0.8, 5.02, 4.2, 0.6, NAMA, uk=13, tebal=True, warna="FFFFFF", spasi=0.95)
    teks(s, 0.8, 5.6, 4.2, 0.6, ["NIM 220240101018", PRODI], uk=11, warna="C3CEBE", spasi=0.95)
    teks(s, 0.8, 6.45, 4.2, 0.3, WAKTU, uk=12, tebal=True, warna=EM_T)
    kris(s)
    teks(s, 6.1, 1.5, 5.5, 0.34, "Lima pulau besar", uk=15, tebal=True, warna=MRN1)
    teks(s, 6.1, 1.85, 6.0, 0.3, "Sumatra, Jawa, Kalimantan, Sulawesi, Papua", uk=13, warna=TEKS2)
    MX, MY, MW = 6.0, 2.75, 6.85
    gambar(s, IMG + "peta-h1.png", MX, MY, w=MW)
    penanda(s, MX, MY, MW, HJ1, HJ1)
    tik_bujur(s, MX, MY, MW, TEKS3)
    teks(s, 6.1, 6.85, 6.7, 0.3, UNHAN, uk=12, tebal=True, warna=HJ1, rata="r")
    return s


def v3_isi():
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    SW = 4.25
    r = kotak(s, 0, 0, SW, H, isi=HJ1); gradien(r, [(0, "21573A"), (1, HJ0)], 90)
    emas(s, SW, 0, 0.06, H, sudut=0, stops=KILAP_D)
    pil_emas(s, 0.5, 0.5, 1.0, 0.36, "Bab 4", uk=12)
    teks(s, 0.5, 0.98, 3.5, 0.3, "Profil Responden Penelitian", uk=13, warna="C3CEBE")
    teks(s, 0.5, 1.4, 3.45, 2.6, judul_isi("FFFFFF"), uk=22, tebal=True, warna=EM_T, spasi=1.02)
    # medali KPI
    cx, cy, d = 2.12, 4.85, 1.75
    o = emas(s, cx - d / 2, cy - d / 2, d, d, bentuk=MSO_SHAPE.OVAL, sudut=45, stops=KILAP_D); bayangan(o, 0.2, 0.07, 0.45)
    i = kotak(s, cx - d / 2 + 0.1, cy - d / 2 + 0.1, d - 0.2, d - 0.2, isi=MRN1, bentuk=MSO_SHAPE.OVAL)
    gradien(i, [(0, MRN2), (1, MRN0)], 90)
    teks(s, cx - 0.8, cy - 0.42, 1.6, 0.5, "11.204", uk=26, tebal=True, warna=EM_T, rata="c", tengah="m")
    teks(s, cx - 0.8, cy + 0.08, 1.6, 0.3, "responden", uk=13, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 0.5, 6.0, 3.45, 0.9, CATATAN, uk=12, warna="D6DFD2", spasi=1.0)
    gambar(s, IMG + "logo-unhan.png", SW - 1.05, 0.32, w=0.78, h=0.78)
    # kanan atas: tipologi
    X0, X1 = 4.65, 12.83
    panel(s, X0, 0.45, X1 - X0, 3.1)
    kepala_merah(s, X0 + 0.045, 0.495, X1 - X0 - 0.09, 0.42, "Tipologi wilayah", ik="gunung")
    gambar(s, IMG + "peta-ti-terang.png", X0 + 0.2, 1.15, w=4.25)
    legenda(s, X0 + 4.6, 1.12, langkah=0.55, w_label=2.0, uk_l=12)
    # kanan bawah: komposisi (label di dalam batang)
    panel(s, X0, 3.78, X1 - X0, 3.1)
    y = 3.98
    for ik, jd, seg in BARIS:
        batang(s, X0 + 0.25, y, X1 - X0 - 0.5, ik, jd, seg, h=0.46, label_dalam=True); y += 0.95
    emas(s, X0, 7.08, X1 - X0, 0.02, sudut=0, stops=KILAP_D)
    teks(s, X0, 7.13, 6, 0.3, [[("Sumber: ", {"tebal": True}), (SUMBER, {})]], uk=11, warna=TEKS3, tengah="m")
    pil_emas(s, X1 - 0.55, 7.12, 0.55, 0.3, "9", uk=11)
    return s


# ============================================================ V4: Peta Emas (pita merah, peta timbul berkilau)
def v4_sampul():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.6, 0.55))
    MX, MY, MW = 2.9, 2.82, 9.6
    gambar(s, IMG + "peta-h4.png", MX, MY, w=MW)
    MH = MW * 17 / 46
    for nm, lon, lat, dx, dy in PULAU:
        x, y = MX + (lon - 95.0) / 46.0 * MW, MY + (6.0 - lat) / 17.0 * MH
        garis(s, x, y, x + dx, y + dy, "F3EAD0", 0.75)
        kotak(s, x - 0.06, y - 0.06, 0.12, 0.12, isi=MERAH, bentuk=MSO_SHAPE.OVAL)
        teks(s, x + dx - (0 if dx >= 0 else 1.2), y + dy - 0.16, 1.2, 0.3, nm, uk=12, tebal=True, warna="F3EAD0",
             rata="l" if dx >= 0 else "r", tengah="m")
    pil_emas(s, 0.6, 0.5, 3.75, 0.42, "Sidang Promosi Doktor Terbuka", uk=13)
    bintang3(s, 4.55, 0.61)
    teks(s, 0.6, 1.08, 10.4, 1.6, JUDUL, uk=30, tebal=True, warna="FFFFFF", spasi=1.02)
    kris(s)
    # pita merah bawah
    p = kotak(s, 0, 6.42, W, 1.08, isi=MRN1); gradien(p, [(0, MRN2), (1, MRN0)], 90)
    emas(s, 0, 6.38, W, 0.05, sudut=0, stops=KILAP_D)
    teks(s, 0.6, 6.52, 7.5, 0.4, NAMA, uk=16, tebal=True, warna="FFFFFF", tengah="m")
    teks(s, 0.6, 6.92, 7.5, 0.4, "NIM 220240101018, " + PRODI, uk=12, warna="F1E6C8", tengah="m")
    teks(s, 7.9, 6.52, 4.83, 0.4, UNHAN, uk=13, tebal=True, warna=EM_T, rata="r", tengah="m")
    teks(s, 7.9, 6.92, 4.83, 0.4, WAKTU, uk=12, warna="F1E6C8", rata="r", tengah="m")
    return s


def v4_isi():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.3, 0.6))
    pil_emas(s, 0.6, 0.42, 1.0, 0.36, "Bab 4", uk=12)
    teks(s, 1.75, 0.42, 6, 0.36, "Profil Responden Penelitian", uk=13, warna="C3CEBE", tengah="m")
    teks(s, 0.6, 0.88, 10.6, 0.95, judul_isi("FFFFFF"), uk=24, tebal=True, warna=EM_T, spasi=1.0)
    kris(s)
    # pita KPI
    panel(s, 0.6, 1.95, 5.0, 0.82, stops_isi=[(0, MRN2), (1, MRN0)])
    gambar(s, IK + "pangkat-E3C25E.png", 0.85, 2.18, w=0.36)
    teks(s, 1.35, 1.95, 2.0, 0.82, "11.204", uk=30, tebal=True, warna=EM_T, tengah="m")
    teks(s, 3.3, 1.95, 2.1, 0.82, "responden", uk=15, tebal=True, warna="FFFFFF", tengah="m")
    panel(s, 0.6, 2.95, 5.0, 3.9)
    kepala_merah(s, 0.645, 2.995, 4.91, 0.42, "Tipologi wilayah", ik="gunung", warna=(BIRU1, BIRU0))
    gambar(s, IMG + "peta-ti-terang.png", 0.9, 3.55, w=4.2)
    legenda(s, 0.85, 5.15, langkah=0.42, w_label=3.0, pil_w=0.82, pil_h=0.32, uk_v=13, sw=0.26)
    # tiga ubin
    y = 1.95
    for ik, jd, seg in BARIS:
        panel(s, 5.85, y, 6.98, 1.3)
        kepala_merah(s, 5.895, y + 0.045, 6.89, 0.4, jd, ik=ik, uk=13)
        batang(s, 6.1, y + 0.6, 6.48, ik, jd, seg, h=0.5, label_dalam=True, judul_on=False, kanan_y=y + 0.09, warna_label="F1E6C8")
        y += 1.42
    catatan(s, 5.85, 6.25, 6.98, 0.6, gelap=True)
    kaki(s, 9, gelap=True)
    return s


if __name__ == "__main__":
    for f in (c_sampul, c_isi, v1_sampul, v1_isi, v2_sampul, v2_isi, v3_sampul, v3_isi, v4_sampul, v4_isi):
        f()
    out = sys.argv[1] if len(sys.argv) > 1 else dasar_c.D + "/hijau.pptx"
    prs.save(out)
    print(out)
