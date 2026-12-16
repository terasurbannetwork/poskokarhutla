"""Deck lengkap Sidang Promosi Doktor Terbuka, gaya Gading Komando (pemilik 6 Des 2026).
Isi dan wording dari slide tim lama; semua teks, tabel, dan diagram berupa objek PPT yang bisa disunting.
Sampul = 1A (Gerbang Bertahta). Nama promovendus tanpa gelar."""
import os, sys, tempfile
import aset
import bangun_c as C
import bangun_gk as G
import sampul_gk as SG
from sampul_gk import *  # noqa: F401,F403
from sampul_gk import (sampul_1a, bingkai_ganda, cahaya, tirai, kicker as kicker_sampul, laurel, pembatas, pita_merah,
                       bintang_bersayap, bintang_gbr, jarak_huruf, W, H, IMG)
from pptx.util import Pt as _Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

NAMA_P = "Kristomei Sianturi"
SG.NAMA = NAMA_P
BIRU0, BIRU1 = C.BIRU0, C.BIRU1
WARNA = {"merah": (MRN2, MRN0), "hijau": ("2E6B42", "12301F"), "biru": (BIRU1, BIRU0), "emas": ("B8901F", "6E540C")}
HAL = [0]


def IKP(kunci, hexc="E3C25E"):
    """Ikon dari pustaka glif; kembali nama yang bisa dipakai kepala_merah (warna E3C25E) dan path berwarna."""
    nama = kunci.replace(":", "_").replace("-", "_")
    aset.IKON[nama] = kunci
    aset.ikon(nama, "E3C25E")
    return nama, aset.ikon(nama, hexc)


def ikon_gbr(s, kunci, x, y, d, hexc=HJ1):
    return gambar(s, IKP(kunci, hexc)[1], x, y, w=d, h=d)


# ------------------------------------------------------------------ kerangka slide isi
def slide(bab, kick, runs, sumber):
    s = prs.slides.add_slide(KOSONG); latar(s, GADING)
    HAL[0] += 1
    G.kepala_gk(s, None, kick, runs, aktif=None if bab is None else bab - 1)
    C.SUMBER = sumber
    if sumber:
        C.kaki(s, HAL[0], gelap=False)
    else:
        emas(s, 0.6, 7.0, 12.13, 0.025, sudut=0, stops=KILAP_D)
        pil_emas(s, 12.73 - 0.55, 7.07, 0.55, 0.32, str(HAL[0]), uk=11)
    return s


def hl(*bagian):
    """('teks biasa', True=sorot emas, ...) -> runs satu paragraf."""
    return [[(t, {"warna": EM_T} if sorot else {}) for t, sorot in bagian]]


def kartu(s, x, y, w, h, judul, ik=None, warna="merah", hk=0.5, uk=14, isi=None):
    stops = [(0, "1F5537"), (1, HJ0)] if isi == "gelap" else None
    panel(s, x, y, w, h, stops_isi=stops)
    nama = IKP(ik)[0] if ik else None
    kepala_merah(s, x + 0.045, y + 0.045, w - 0.09, hk, judul, ik=nama, warna=WARNA[warna], uk=uk)
    return y + 0.045 + hk + 0.03


def lencana_no(s, x, y, n, d=0.42, warna=HJ2):
    o = kotak(s, x, y, d, d, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45)
    i = kotak(s, x + 0.035, y + 0.035, d - 0.07, d - 0.07, isi=warna, bentuk=MSO_SHAPE.OVAL)
    gradien(i, [(0, "2E6B42"), (1, HJ0)], 90)
    teks(s, x, y, d, d, str(n), uk=13 if d < 0.5 else 16, tebal=True, warna="FFFFFF", rata="c", tengah="m")


def bulat_ikon(s, kunci, x, y, d=0.46):
    o = kotak(s, x, y, d, d, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45)
    i = kotak(s, x + 0.03, y + 0.03, d - 0.06, d - 0.06, isi=HJ1, bentuk=MSO_SHAPE.OVAL)
    gradien(i, [(0, "2E6B42"), (1, HJ0)], 90)
    ikon_gbr(s, kunci, x + d * 0.24, y + d * 0.24, d * 0.52, "E3C25E")


def pemisah(s, x, y, w):
    emas(s, x, y, w, 0.012, sudut=0, stops=KILAP_D)


def strip(s, x, y, w, h, label, isi, uk=14, label_w=2.6, radius=0.18):
    luar = kotak(s, x, y, w, h, isi=EM_GLP, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)
    gradien(luar, KILAP_D, 45); bayangan(luar, 0.16, 0.05, 0.4)
    d = kotak(s, x + 0.045, y + 0.045, w - 0.09, h - 0.09, isi=MRN1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)
    gradien(d, [(0, MRN2), (1, MRN0)], 90)
    if label:
        tb = teks(s, x + 0.3, y, label_w, h, label.upper(), uk=12, tebal=True, warna=EM_T, tengah="m"); jarak_huruf(tb, 1.5)
        emas(s, x + 0.3 + label_w, y + 0.18, 0.02, h - 0.36, sudut=0, stops=KILAP)
        teks(s, x + 0.55 + label_w, y, w - label_w - 0.8, h, isi, uk=uk, warna="FFFFFF", tengah="m", spasi=1.0)
    else:
        teks(s, x + 0.3, y, w - 0.6, h, isi, uk=uk, tebal=True, warna="FFFFFF", rata="c", tengah="m")


def panah_emas(s, x, y, w=0.28, h=0.42, arah=1):
    if arah == 1:
        t = [(x, y), (x + w, y + h / 2), (x, y + h), (x + w * 0.35, y + h / 2)]
    else:
        t = [(x + w, y), (x, y + h / 2), (x + w, y + h), (x + w * 0.65, y + h / 2)]
    p = poligon(s, t, EM_GLP); gradien(p, KILAP_D, 90); bayangan(p, 0.06, 0.02, 0.35)


def panah_bawah(s, cx, y, w=0.42, h=0.26):
    p = poligon(s, [(cx - w / 2, y), (cx, y + h), (cx + w / 2, y), (cx, y + h * 0.35)], EM_GLP)
    gradien(p, KILAP_D, 0); bayangan(p, 0.06, 0.02, 0.35)


def garis_emas(s, x1, y1, x2, y2, tebal=2.25, panah=False):
    return garis(s, x1, y1, x2, y2, EM_TUA, tebal, panah=panah)


# ================================================================== 2 Komisi promotor dan dewan penguji
def s_komisi():
    s = slide(None, "Sidang Promosi Doktor Terbuka", "Komisi Promotor dan Dewan Penguji", "")
    y0 = kartu(s, 0.5, 2.3, 5.6, 4.55, "Komisi Promotor", ik="lucide:graduation-cap", warna="merah")
    data = (("lucide:book-open", "Promotor", "Mayjen TNI (Purn) Dr. Susilo Adi Purwantoro, S.E., M.Eng.Sc., IPU., CIPA., ASEAN Eng., ACPE"),
            ("lucide:presentation", "Ketua Sidang / Co-Promotor I", "Letjen TNI (Purn) Dr. Anton Nugroho, M.M.D.S., M.A."),
            ("lucide:layers", "Co-Promotor II", "Mayjen TNI (Purn) Dr. Joni Widjayanto, S.Sos., M.M., CIPA"))
    y = y0 + 0.2
    for i, (ik, peran, nama) in enumerate(data):
        bulat_ikon(s, ik, 0.8, y + 0.12, 0.58)
        teks(s, 1.6, y, 4.25, 0.32, peran, uk=13, tebal=True, warna=MRN1, tengah="m")
        teks(s, 1.6, y + 0.34, 4.25, 0.8, nama, uk=14, warna=HJ1, spasi=1.0)
        if i < 2: pemisah(s, 0.8, y + 1.2, 5.0)
        y += 1.32
    y0 = kartu(s, 6.35, 2.3, 6.48, 4.55, "Dewan Penguji", ik="lucide:shield-check", warna="hijau")
    data = (("lucide:file-text", "Sekretaris Sidang / Penguji Internal I", "Mayjen TNI Dr. Mitro Prihantoro, S.AP., M.Sc."),
            ("lucide:users", "Penguji Internal II", "Prof. Dr. S. Pantja Djati, M.Si., M.A."),
            ("lucide:user-check", "Penguji Internal III", "Mayjen TNI Dr. Totok Imam Santoso, S.I.P., S.Sos., M.Tr (Han)"),
            ("lucide:award", "Penguji Internal IV", "Dr. Herlina Juni Risma Saragih, M.Si."),
            ("lucide:globe", "Penguji Eksternal I", "Prof. Dr. Achmad Tjachja N, MP., PIA., CFrA."),
            ("lucide:graduation-cap", "Penguji Eksternal II", "Denik Iswardani Witarti, Ph.D"))
    y = y0 + 0.02
    for i, (ik, peran, nama) in enumerate(data):
        bulat_ikon(s, ik, 6.6, y + 0.1, 0.46)
        teks(s, 7.25, y + 0.02, 5.4, 0.3, peran, uk=12, tebal=True, warna=MRN1, tengah="m")
        teks(s, 7.25, y + 0.31, 5.4, 0.32, nama, uk=13, warna=HJ1, tengah="m")
        if i < 5: pemisah(s, 6.6, y + 0.645, 6.0)
        y += 0.655
    return s


# ================================================================== 3 Daftar isi
BAB_ISI = (("Pendahuluan", "Latar belakang; das sein, das sollen, research gap, dan novelty; rumusan masalah dan tujuan", "4–6"),
           ("Landasan Teori", "Grand, middle, dan applied theory; kerangka berpikir", "7–8"),
           ("Metodologi", "Pendekatan dan desain, populasi dan sampel, teknik pengumpulan dan analisis data", "9"),
           ("Hasil Penelitian", "NVivo, PLS-SEM, integrasi temuan, model dan pentahapan, rasio personel, penangkalan, hambatan dan mitigasi", "10–24"),
           ("Kesimpulan dan Saran", "Kesimpulan penelitian dan saran untuk Kemhan, TNI, komando kewilayahan, Pemda, dan Lemdik", "25"))


def s_daftar():
    s = slide(None, "Sidang Promosi Doktor Terbuka", "Daftar Isi", "")
    panel(s, 0.5, 2.3, W - 1.0, 4.55)
    y = 2.3 + (4.55 - (5 * 0.82 - 0.02)) / 2
    for i, (nm, isi, hal) in enumerate(BAB_ISI):
        pil_emas(s, 0.85, y + 0.17, 1.15, 0.44, f"Bab {i + 1}", uk=14)
        teks(s, 2.3, y + 0.04, 7.8, 0.4, nm, uk=19, tebal=True, warna=HJ1, tengah="m")
        teks(s, 2.3, y + 0.44, 8.4, 0.34, isi, uk=12, warna=TEKS2, tengah="m")
        teks(s, 10.9, y, 1.6, 0.8, hal, uk=20, tebal=True, warna=EM_TUA, rata="r", tengah="m")
        if i < 4: pemisah(s, 0.85, y + 0.8, W - 2.35)
        y += 0.82
    return s


# ================================================================== 4 Latar belakang
def s_latar():
    s = slide(1, "Latar Belakang", hl(("Pembentukan Yonif TP belum otomatis menghasilkan ", False),
                                      ("kesiapan operasional yang optimal", True)), "Sinopsis disertasi (2026)")
    panel(s, 0.5, 2.3, 3.9, 3.46, stops_isi=[(0, "1F5537"), (1, HJ0)])
    teks(s, 0.8, 2.68, 3.4, 0.45, "Yonif Teritorial Pembangunan", uk=18, tebal=True, warna=EM_T, tengah="m")
    for i, (ik, nm) in enumerate((("lucide:shield-check", "Fungsi Tempur"),
                                  ("lucide:construction", "Fungsi Teritorial dan Pembangunan"))):
        yy = 3.5 + i * 1.08
        r = kotak(s, 0.8, yy, 3.3, 0.82, isi="FFFFFF", bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        isi_alpha(r, "FFFFFF", 0.08)
        kotak(s, 0.8, yy, 3.3, 0.82, garis="6E8F70", tebal=0.75, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        bulat_ikon(s, ik, 0.9, yy + 0.13, 0.56)
        teks(s, 1.62, yy, 2.4, 0.82, nm, uk=14, tebal=True, warna="FFFFFF", tengah="m")
    data = (("lucide:scale", "Kebijakan dan kebutuhan strategis", "10 Agustus 2025: Presiden meresmikan 6 Kodam, 20 Brigif TP, dan 100 Yonif TP; sasaran 750 batalyon pada 2029 (Renstra TNI AD 2025–2029)."),
            ("lucide:target", "Tuntutan kesiapan", "Sampai Oktober 2026 terbentuk 256 Yonif TP, tetapi pembentukan organisasi belum otomatis menghasilkan kesiapan operasional."),
            ("lucide:mountain", "Karakteristik pulau besar", "Memiliki tantangan geografis, demografis, sumber daya, dan ancaman yang beragam dan kompleks."),
            ("lucide:handshake", "Pentingnya sinergi multikomponen", "Doktrin TNI Perisai Trisula Nusantara (2026) menuntut koordinasi lintas sektor serta dukungan regulasi, sumber daya, dan masyarakat."))
    for i, (ik, jd, isi) in enumerate(data):
        yy = 2.3 + i * 0.88
        panel(s, 4.65, yy, 8.18, 0.82)
        bulat_ikon(s, ik, 4.85, yy + 0.16, 0.5)
        teks(s, 5.55, yy + 0.06, 7.1, 0.3, jd, uk=14, tebal=True, warna=MRN1, tengah="m")
        teks(s, 5.55, yy + 0.35, 7.1, 0.42, isi, uk=11.5, warna=TEKS2, tengah="m", spasi=0.95)
    strip(s, 0.5, 5.95, W - 1.0, 0.9, "Intisari permasalahan",
          "Diperlukan model pengembangan kesiapan Yonif TP yang kontekstual, integratif, dan adaptif dalam mendukung "
          "strategi pertahanan pulau besar di Indonesia.", uk=14, label_w=2.9)
    return s


# ================================================================== 5 Das sein, das sollen, research gap, novelty
def s_dassein():
    s = slide(1, "Das Sein, Das Sollen, Research Gap, dan Novelty",
              hl(("Kajian kesiapan Yonif TP masih parsial, sehingga dibutuhkan model yang ", False),
                 ("hierarkis, integratif, dan terukur", True)), "Sinopsis disertasi (2026)")
    kol = (("Das sein", "Kondisi empiris", "merah", "lucide:microscope", False,
            ["Pembentukan Yonif TP belum otomatis menghasilkan kesiapan operasional.",
             "Kesiapan belum terstandar, bervariasi antarwilayah.",
             "Koordinasi lintas sektor masih terbatas.",
             "Tantangan wilayah pulau besar (geografis, logistik, sosial) kompleks dan dinamis."]),
           ("Das sollen", "Kondisi ideal", "hijau", "lucide:target", False,
            ["Yonif TP siap operasional multifungsi (tempur, teritorial, pembangunan).",
             "Standar kesiapan yang terukur, terintegrasi, dan adaptif wilayah.",
             "Sinergi dan koordinasi multikomponen (TNI, K/L, Pemda, dan masyarakat).",
             "Mendukung strategi pertahanan pulau besar secara efektif, berkelanjutan, dan berdaya tangkal."]),
           ("Research gap", "Kesenjangan penelitian", "biru", "lucide:list-checks", True,
            ["Kajian kesiapan Yonif TP masih parsial, belum multidimensional dan kontekstual wilayah.",
             "Belum ada model integratif yang menghubungkan kesiapan dengan strategi pertahanan pulau besar.",
             "Minim kajian empiris berbasis mixed methods dengan pendekatan kuantitatif berskala besar."]),
           ("Novelty", "Kebaruan penelitian", "emas", "lucide:lightbulb", False,
            ["Model pengembangan kesiapan Yonif TP yang hierarkis, integratif, kontekstual, adaptif, terukur, dan berkelanjutan.",
             "Pengukuran kesiapan melalui 8 dimensi dengan pendekatan mixed methods (NVivo 15 dan PLS-SEM, 11.204 responden).",
             "Integrasi kapabilitas internal Yonif TP dengan adaptasi kewilayahan dalam kerangka strategi pertahanan pulau besar."]))
    cw, gap = 2.88, 0.27
    for i, (jd, sub, wr, ik, nomor, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = kartu(s, x, 2.3, cw, 3.6, "", warna=wr, hk=0.66)
        ikon_gbr(s, ik, x + 0.2, 2.47, 0.34, "E3C25E")
        teks(s, x + 0.65, 2.37, cw - 0.75, 0.33, jd, uk=15, tebal=True, warna="FFFFFF", tengah="m")
        teks(s, x + 0.65, 2.68, cw - 0.75, 0.26, sub, uk=11, warna="F1E6C8", tengah="m")
        yy = y0 + 0.08
        tot = sum(len(b) + 40 for b in butir)
        for j, b in enumerate(butir):
            hb = (3.6 - 0.75 - 0.1) * (len(b) + 40) / tot
            if nomor:
                lencana_no(s, x + 0.15, yy + 0.04, j + 1, d=0.34, warna=BIRU1)
            else:
                ikon_gbr(s, "circle-check" if wr != "merah" else "circle-alert", x + 0.17, yy + 0.05, 0.26,
                         EM_TUA if wr != "merah" else MRN1)
            teks(s, x + 0.58, yy, cw - 0.72, hb - 0.05, b, uk=10.5, warna=TEKS2, spasi=0.95)
            if j < len(butir) - 1: pemisah(s, x + 0.15, yy + hb - 0.05, cw - 0.3)
            yy += hb
        if i < 3: panah_emas(s, x + cw + 0.02, 3.9, w=0.22, h=0.38)
    strip(s, 0.5, 6.08, W - 1.0, 0.8, "Value added penelitian",
          "Menghasilkan model kesiapan Yonif TP yang relevan, aplikatif, dan strategis untuk memperkuat pertahanan pulau besar di Indonesia.",
          uk=14, label_w=2.9)
    return s


# ================================================================== 6 Rumusan masalah dan tujuan
def s_rumusan():
    s = slide(1, "Rumusan Masalah dan Tujuan Penelitian",
              hl(("Tiga rumusan masalah dijawab oleh ", False), ("tiga tujuan penelitian yang berpasangan", True)),
              "Sinopsis disertasi (2026)")
    rm = ("Apa saja faktor-faktor kritis yang memengaruhi kesiapan Yonif Teritorial Pembangunan (Yonif TP)?",
          "Bagaimana model pengembangan kesiapan Yonif TP yang kontekstual dan adaptif dalam strategi pertahanan pulau besar di Indonesia?",
          "Apa saja hambatan implementasi model tersebut dan bagaimana strategi mitigasinya?")
    tj = ("Menganalisis faktor-faktor kritis yang memengaruhi kesiapan Yonif TP.",
          "Merumuskan model pengembangan kesiapan Yonif TP yang kontekstual dan adaptif dalam strategi pertahanan pulau besar di Indonesia.",
          "Mengidentifikasi hambatan implementasi model dan merumuskan strategi mitigasinya.")
    for k, (x, jd, ik, wr, isi) in enumerate(((0.5, "Rumusan masalah", "lucide:file-text", "merah", rm),
                                              (6.88, "Tujuan penelitian", "lucide:target", "hijau", tj))):
        y0 = kartu(s, x, 2.3, 5.95, 4.55, jd, ik=ik, warna=wr, hk=0.52, uk=15)
        for i, t in enumerate(isi):
            yy = y0 + 0.12 + i * 1.3
            lencana_no(s, x + 0.25, yy + 0.25, i + 1, d=0.56)
            teks(s, x + 1.05, yy, 4.7, 1.1, t, uk=14, warna=TEKS2, tengah="m", spasi=1.0)
            if i < 2: pemisah(s, x + 0.25, yy + 1.2, 5.45)
            if k == 0: panah_emas(s, 6.53, yy + 0.33, w=0.24, h=0.42)
    return s


# ================================================================== 7 Landasan teori
def s_teori():
    s = slide(2, "Landasan Teori", hl(("Kesiapan Yonif TP dibangun dari ", False),
                                      ("teori pertahanan, manajemen pertahanan, dan kesiapan militer", True)),
              "Sinopsis disertasi (2026)")
    kol = (("Grand theory", "Teori umum", "merah", "lucide:landmark",
            [("Teori Pertahanan", "Hakikat, tujuan, dan sistem pertahanan negara; komponen, strategi, dan doktrin pertahanan; keterpaduan OMP dan OMSP dalam menjaga kedaulatan dan kepentingan nasional.")]),
           ("Middle theory", "Teori menengah", "hijau", "lucide:layers",
            [("Keamanan Nasional", "Ancaman, stabilitas, dan ketahanan nasional."),
             ("Manajemen Pertahanan", "Perencanaan, pengorganisasian, pelaksanaan, dan evaluasi kesiapan."),
             ("Strategi Pertahanan Pulau Besar", "Karakteristik wilayah, postur, dan diferensiasi strategi.")]),
           ("Applied theory", "Teori terapan", "biru", "lucide:target",
            [("Teori Kesiapan Militer", "Dimensi dan indikator kesiapan."),
             ("Teori Pengembangan Kapabilitas", "Penguatan kemampuan organisasi."),
             ("Teori Model", "Perumusan dan validasi model."),
             ("Teori Kolaborasi/Multikomponen", "Sinergi TNI, K/L, Pemda, dan masyarakat.")]))
    cw, gap = 3.95, 0.24
    for i, (jd, sub, wr, ik, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = kartu(s, x, 2.3, cw, 2.62, "", warna=wr, hk=0.5)
        ikon_gbr(s, ik, x + 0.2, 2.43, 0.3, "E3C25E")
        teks(s, x + 0.6, 2.345, cw - 0.7, 0.5, [[(jd, {"tebal": True}), (f"  ({sub})", {"uk": 11, "warna": "F1E6C8"})]],
             uk=15, warna="FFFFFF", tengah="m")
        yy = y0 + 0.1
        hb = (2.62 - 0.6 - 0.15) / len(butir)
        for nm, ket in butir:
            if len(butir) == 1:
                teks(s, x + 0.25, yy, cw - 0.5, 0.36, nm, uk=15, tebal=True, warna=HJ1)
                teks(s, x + 0.25, yy + 0.4, cw - 0.5, 1.4, ket, uk=12, warna=TEKS2, spasi=1.02)
            else:
                kotak(s, x + 0.25, yy + 0.1, 0.09, 0.09, isi=EM_TUA)
                teks(s, x + 0.45, yy, cw - 0.65, 0.28, nm, uk=12, tebal=True, warna=HJ1)
                teks(s, x + 0.45, yy + 0.25, cw - 0.65, 0.3, ket, uk=11, warna=TEKS3)
            yy += hb
        cx = x + cw / 2
        garis_emas(s, cx, 4.92, cx, 5.12, 2.25)
    garis_emas(s, 0.5 + cw / 2, 5.12, 0.5 + 2 * (cw + gap) + cw / 2, 5.12, 2.25)
    panah_bawah(s, W / 2, 5.1, 0.36, 0.2)
    panel(s, 0.5, 5.32, W - 1.0, 0.72, stops_isi=[(0, "1F5537"), (1, HJ0)])
    tb = teks(s, 0.8, 5.32, 2.6, 0.72, "INTEGRASI TEORI", uk=12, tebal=True, warna=EM_T, tengah="m"); jarak_huruf(tb, 1.5)
    emas(s, 3.4, 5.47, 0.02, 0.42, sudut=0, stops=KILAP)
    teks(s, 3.65, 5.32, 8.9, 0.72, "Menjelaskan keterkaitan antara pertahanan negara, manajemen pertahanan, keamanan nasional, "
         "strategi pertahanan pulau besar, dan pengembangan kesiapan Yonif TP.", uk=13, warna="FFFFFF", tengah="m")
    strip(s, 0.5, 6.12, W - 1.0, 0.75, "Konstruksi teoretis",
          "Kesiapan Yonif Teritorial Pembangunan merupakan kesiapan multidimensional, kontekstual, dan adaptif dalam "
          "mendukung strategi pertahanan pulau besar di Indonesia.", uk=13, label_w=2.6)
    return s


# ================================================================== 8 Kerangka berpikir
def s_kerangka():
    s = slide(2, "Kerangka Berpikir", hl(("Delapan faktor kritis dan konteks pulau besar membentuk ", False),
                                         ("model pengembangan kesiapan Yonif TP", True)), "Sinopsis disertasi (2026)")
    # kiri: delapan dimensi
    y0 = kartu(s, 0.5, 2.3, 2.95, 4.57, "Faktor kritis (8 dimensi)", ik="lucide:list-checks", warna="merah", hk=0.48, uk=13)
    dim = ("Doktrin dan SOP", "Organisasi dan struktur", "Latihan dan kesiapan", "Materiil dan alutsista", "Kepemimpinan",
           "SDM dan personel", "Fasilitas dan infrastruktur", "Kebijakan dan institusional")
    for i, d in enumerate(dim):
        yy = y0 + 0.06 + i * 0.49
        lencana_no(s, 0.68, yy + 0.06, i + 1, d=0.34)
        teks(s, 1.12, yy, 2.2, 0.46, d, uk=12, tebal=True, warna=HJ1, tengah="m", spasi=0.95)
        if i < 7: pemisah(s, 0.68, yy + 0.47, 2.6)
    # kanan: strategi pulau besar
    y0 = kartu(s, 10.38, 2.3, 2.45, 4.57, "Strategi pertahanan pulau besar", ik="lucide:mountain", warna="hijau", hk=0.66, uk=13)
    for i, t in enumerate(("Karakteristik kewilayahan (pulau besar).", "Ancaman multidimensi.", "Kebutuhan OMP dan OMSP.",
                           "Sinergi multikomponen (TNI, K/L, Pemda, dan masyarakat).")):
        yy = y0 + 0.12 + i * 0.92
        ikon_gbr(s, "circle-check", 10.56, yy + 0.04, 0.28, EM_TUA)
        teks(s, 10.92, yy, 1.78, 0.85, t, uk=12, warna=TEKS2, spasi=1.0)
    # tengah atas: tiga teori
    X0, X1 = 3.7, 10.13
    tw = (X1 - X0 - 0.3) / 3
    for i, (nm, sub, wr) in enumerate((("Teori Pertahanan", "Grand theory", "merah"),
                                       ("Manajemen Pertahanan dan Keamanan Nasional", "Middle theory", "hijau"),
                                       ("Kesiapan Militer, Pengembangan Kapabilitas, Kolaborasi", "Applied theory", "biru"))):
        x = X0 + i * (tw + 0.15)
        r = kotak(s, x, 2.3, tw, 0.78, isi=WARNA[wr][0]); gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90)
        bayangan(r, 0.1, 0.03, 0.3)
        emas(s, x, 3.05, tw, 0.03, sudut=0, stops=KILAP_D)
        teks(s, x + 0.1, 2.33, tw - 0.2, 0.5, nm, uk=11, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=0.95)
        teks(s, x + 0.1, 2.8, tw - 0.2, 0.24, sub, uk=10, warna=EM_T, rata="c", tengah="m")
        garis_emas(s, x + tw / 2, 3.08, x + tw / 2, 3.2, 2)
    garis_emas(s, X0 + tw / 2, 3.2, X1 - tw / 2, 3.2, 2)
    panah_bawah(s, (X0 + X1) / 2, 3.19, 0.32, 0.17)
    # model
    MY, MH = 3.42, 1.55
    panel(s, X0, MY, X1 - X0, MH, stops_isi=[(0, "1F5537"), (1, HJ0)])
    teks(s, X0, MY + 0.08, X1 - X0, 0.36, "Model Pengembangan Kesiapan Yonif TP", uk=15, tebal=True, warna=EM_T, rata="c", tengah="m")
    sifat = ("Kontekstual", "Integratif", "Adaptif", "Terukur", "Berkelanjutan", "Hierarkis")
    pw = (X1 - X0 - 0.6 - 0.3) / 3
    for i, nm in enumerate(sifat):
        x = X0 + 0.3 + (i % 3) * (pw + 0.15); yy = MY + 0.55 + (i // 3) * 0.47
        r = kotak(s, x, yy, pw, 0.38, isi="FFFFFF", bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5); isi_alpha(r, "FFFFFF", 0.08)
        kotak(s, x, yy, pw, 0.38, garis=EM_GLP, tebal=0.75, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        teks(s, x, yy, pw, 0.38, nm, uk=12, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    panah_emas(s, 3.47, MY + 0.55, w=0.2, h=0.4)
    panah_emas(s, X1 + 0.03, MY + 0.55, w=0.2, h=0.4, arah=-1)
    # input-proses-output-impact
    iy, ih = 5.12, 0.72
    rantai = (("Input", "Faktor kritis dan konteks wilayah", "biru"), ("Proses", "Pengembangan kesiapan", "hijau"),
              ("Output", "Model kesiapan Yonif TP", "emas"), ("Impact", "Dukungan strategi pertahanan", "merah"))
    rw = (X1 - X0 + 0.3) / 4
    for i, (nm, ket, wr) in enumerate(rantai):
        x = X0 + i * (rw - 0.1)
        r = kotak(s, x, iy, rw, ih, isi=WARNA[wr][0], bentuk=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
        r.adjustments[0] = 0.28
        gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90); bayangan(r, 0.1, 0.03, 0.3)
        tx = x + (0.2 if i == 0 else 0.32)
        teks(s, tx, iy + 0.06, rw - 0.6, 0.28, nm, uk=13, tebal=True, warna=EM_T if wr != "emas" else "FFFFFF", tengah="m")
        teks(s, tx, iy + 0.33, rw - 0.6, 0.36, ket, uk=9, warna="FFFFFF", spasi=0.92)
    # pendekatan
    py, ph = 5.98, 0.89
    panel(s, X0, py, X1 - X0, ph)
    teks(s, X0 + 0.2, py, 2.2, ph, [[("Pendekatan mixed methods", {"tebal": True, "warna": HJ1})],
                                     [("(sequential exploratory)", {"uk": 11, "warna": TEKS3})]], uk=12, tengah="m", spasi=1.0)
    emas(s, X0 + 2.45, py + 0.16, 0.02, ph - 0.32, sudut=0, stops=KILAP)
    teks(s, X0 + 2.6, py, 1.85, ph, [[("Kualitatif", {"tebal": True, "warna": MRN1})], [("Analisis tematik (NVivo 15)", {})]],
         uk=10, warna=TEKS2, tengah="m", spasi=1.0)
    emas(s, X0 + 4.5, py + 0.16, 0.02, ph - 0.32, sudut=0, stops=KILAP)
    teks(s, X0 + 4.62, py, X1 - X0 - 4.72, ph, [[("Kuantitatif", {"tebal": True, "warna": MRN1})],
                                       [("Survei dan PLS-SEM (11.204 responden)", {})]], uk=10, warna=TEKS2, tengah="m", spasi=1.0)
    return s


# ================================================================== 9 Metodologi
def s_metode():
    s = slide(3, "Metodologi Penelitian", hl(("Penelitian memakai metode campuran dengan ", False),
                                             ("11.204 responden survei dan enam kategori informan", True)), "Sinopsis disertasi (2026)")
    cw, gap, ch = 3.95, 0.24, 2.18
    kartu_ = (("Pendekatan dan desain", "lucide:target", "merah"), ("Populasi dan sampel", "lucide:users", "hijau"),
              ("Teknik pengumpulan data", "lucide:database", "biru"), ("Teknik analisis data", "lucide:presentation", "hijau"),
              ("Uji kualitas data", "lucide:shield-check", "merah"), ("Lokasi dan waktu", "lucide:map-pin", "biru"))
    for i, (jd, ik, wr) in enumerate(kartu_):
        x = 0.5 + (i % 3) * (cw + gap); y = 2.3 + (i // 3) * (ch + 0.2)
        y0 = kartu(s, x, y, cw, ch, jd, ik=ik, warna=wr, hk=0.48, uk=14)
        ix, iw, ih = x + 0.3, cw - 0.6, ch - 0.65
        if i == 0:
            teks(s, ix, y0, iw, ih, [[("Mixed methods", {"tebal": True, "uk": 20, "warna": HJ1})],
                                     [("sequential exploratory", {"warna": TEKS2})],
                                     [("Tahap kualitatif, kuantitatif, integratif (SSM)", {"uk": 12, "tebal": True, "warna": MRN1})]],
                 uk=14, tengah="m", spasi=1.1)
        elif i == 1:
            hb = 0.46 + 0.08 + 0.56 + 0.3
            yb = y0 + (ih - hb) / 2
            for j, (v, l, ik2) in enumerate((("11.204", "Responden survei", "lucide:clipboard-check"),
                                             ("6", "Kategori informan", "lucide:user-check"))):
                ww = (cw - 0.3) / 2; xx = x + 0.15 + j * ww
                bulat_ikon(s, ik2, xx + ww / 2 - 0.23, yb, 0.46)
                teks(s, xx, yb + 0.54, ww, 0.56, v, uk=30, tebal=True, warna=HJ1, rata="c", tengah="m")
                teks(s, xx, yb + 1.1, ww, 0.3, l, uk=12, warna=TEKS2, rata="c", tengah="m")
            emas(s, x + cw / 2 - 0.01, yb + 0.05, 0.02, hb - 0.1, sudut=0, stops=KILAP)
        else:
            butir = {2: ["Kuesioner 45 butir", "Wawancara mendalam dan FGD", "Studi dokumen", "Observasi terbatas"],
                     3: ["NVivo 15 (kualitatif)", "PLS-SEM (kuantitatif)", "Soft Systems Methodology"],
                     4: ["Validitas dan reliabilitas", "Triangulasi", "Kelayakan model (PLS-SEM)"],
                     5: ["Lokasi: wilayah strategis Indonesia", "Waktu: semester 4–5 (TA 2026)"]}[i]
            st = min(0.42, (ih - 0.04) / len(butir))
            yy = y0 + (ih - len(butir) * st) / 2
            for b in butir:
                ikon_gbr(s, "circle-check", ix, yy + (st - 0.26) / 2, 0.26, EM_TUA)
                teks(s, ix + 0.4, yy, iw - 0.4, st, b, uk=14 if len(butir) < 4 else 13, warna=TEKS2, tengah="m")
                yy += st
    return s


# ================================================================== 10 Profil responden (pakai slide terpilih)
def s_profil():
    HAL[0] += 1
    s = G.isi_profil(prs.slides.add_slide(KOSONG), None)
    return s


# ================================================================== 11 NVivo
def s_nvivo():
    s = slide(4, "Hasil Analisis Kualitatif NVivo 15",
              hl(("Koordinasi lintas sektor menjadi ", False), ("benang merah", True),
                 (" faktor kritis, model integratif, dan hambatan implementasi", False)),
              "Hasil pengolahan NVivo 15, diolah peneliti (2026)")
    kol = (("Faktor kritis kesiapan", "lucide:target", "merah",
            [("lucide:mountain", "Pemahaman karakter wilayah."), ("lucide:users", "Komunikasi sosial dan penerimaan masyarakat."),
             ("lucide:siren", "Respons bencana dan darurat."), ("lucide:radio-tower", "Deteksi dini dan stabilitas sosial.")]),
           ("Model integratif", "lucide:layers", "hijau",
            [("lucide:database", "Berbasis data dan kebutuhan wilayah."), ("lucide:handshake", "Sinergi Forkopimda dan OPD."),
             ("lucide:users", "Partisipasi masyarakat."), ("lucide:zap", "Respons cepat dan berkelanjutan.")]),
           ("Hambatan implementasi", "lucide:triangle-alert", "biru",
            [("lucide:waves", "Kerentanan geografis dan bencana."), ("lucide:truck", "Keterbatasan akses dan logistik."),
             ("khusus:konflik", "Konflik sosial dan lahan."), ("lucide:network", "Risiko tumpang tindih peran.")]))
    cw, gap = 3.95, 0.24
    for i, (jd, ik, wr, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = kartu(s, x, 2.3, cw, 3.5, jd, ik=ik, warna=wr, hk=0.52, uk=15)
        for j, (bik, t) in enumerate(butir):
            yy = y0 + 0.1 + j * 0.7
            bulat_ikon(s, bik, x + 0.25, yy + 0.08, 0.5)
            teks(s, x + 0.95, yy, cw - 1.15, 0.66, t, uk=13, warna=TEKS2, tengah="m", spasi=1.0)
            if j < 3: pemisah(s, x + 0.25, yy + 0.68, cw - 0.5)
    strip(s, 0.5, 6.0, W - 1.0, 0.85, "Koordinasi lintas sektor",
          "Benang merah ketiga tema; mitigasi koordinatif dan evaluatif.", uk=15, label_w=3.0)
    return s


# ================================================================== 12 Delapan dimensi (tabel asli)
def sel(cell, isi, uk=12, tebal=False, warna=TEKS, latar_=None, rata="l"):
    cell.text = ""
    tf = cell.text_frame
    p = tf.paragraphs[0]; r = p.add_run(); r.text = isi
    r.font.size = _Pt(uk); r.font.bold = tebal; r.font.name = "Roboto"; r.font.color.rgb = RGBColor.from_string(warna)
    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[rata]
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = I(0.12); cell.margin_top = cell.margin_bottom = I(0.02)
    if latar_:
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor.from_string(latar_)
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = etree.SubElement(tcPr, qn(tag)); ln.set("w", str(int(0.75 * 12700)))
        if tag == "a:lnB":
            sf = etree.SubElement(ln, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr")).set("val", "E3D9BC")
        else:
            etree.SubElement(ln, qn("a:noFill"))


def s_dimensi():
    s = slide(4, "Hasil Pengukuran Delapan Dimensi Kesiapan Yonif TP",
              hl(("Seluruh dimensi memenuhi reliabilitas dan validitas konvergen, tetapi ", False),
                 ("validitas diskriminan belum terpenuhi", True)), "Data primer diolah peneliti (2026)")
    TX, TY, TW = 0.5, 2.3, 7.75
    panel(s, TX, TY, TW, 4.57)
    rows = (("Doktrin dan SOP", "0,8602", "0,9119", "0,6444", "lucide:book-open"),
            ("Organisasi dan Struktur", "0,8088", "0,8940", "0,6412", "lucide:network"),
            ("Latihan dan Kesiapan", "0,8806", "0,9255", "0,6829", "lucide:target"),
            ("Materiil dan Alutsista", "0,8764", "0,9168", "0,6933", "wrench"),
            ("Kepemimpinan", "0,8563", "0,9166", "0,6586", "chevrons-up"),
            ("SDM dan Personel", "0,8230", "0,8900", "0,6254", "lucide:users"),
            ("Fasilitas dan Infrastruktur", "0,9092", "0,9335", "0,7046", "building"),
            ("Kebijakan dan Institusional", "0,8685", "0,9201", "0,6659", "lucide:landmark"))
    gx, gy, gw, gh = TX + 0.045, TY + 0.045, TW - 0.09, 4.57 - 0.09
    tbl_sh = s.shapes.add_table(9, 4, I(gx), I(gy), I(gw), I(gh))
    tbl = tbl_sh.table
    tblPr = tbl._tbl.tblPr
    for e in tblPr.findall(qn("a:tableStyleId")): tblPr.remove(e)
    tbl.first_row = False; tbl.horz_banding = False
    lebar = (gw - 3 * 1.25, 1.25, 1.25, 1.25)
    for j, w in enumerate(lebar): tbl.columns[j].width = I(w)
    tbl.rows[0].height = I(0.52)
    for i in range(1, 9): tbl.rows[i].height = I((gh - 0.52) / 8)
    for j, h in enumerate(("Dimensi", "Alpha", "CR", "AVE")):
        sel(tbl.cell(0, j), h, uk=13, tebal=True, warna="FFFFFF", latar_=MRN1, rata="c")
    for i, (nm, a, cr, ave, ik) in enumerate(rows, start=1):
        lt = "FFFBEF" if i % 2 else "F6EEDA"
        sel(tbl.cell(i, 0), nm, uk=13, tebal=True, warna=HJ1, latar_=lt)
        tbl.cell(i, 0).margin_left = I(0.62)
        for j, v in enumerate((a, cr, ave), start=1):
            sel(tbl.cell(i, j), v, uk=13, warna=TEKS2, latar_=lt, rata="c")
    rh = (gh - 0.52) / 8
    for i, r in enumerate(rows):
        bulat_ikon(s, r[4], gx + 0.12, gy + 0.52 + i * rh + (rh - 0.36) / 2, 0.36)
    # kanan
    RX, RW = 8.5, 4.33
    for i, (lab, v, ik) in enumerate((("Alpha keseluruhan", "0,9773", "lucide:shield-check"),
                                      ("KMO keseluruhan", "0,9849", "lucide:layers"),
                                      ("Bartlett (p-value)", "p < 0,001", "lucide:presentation"))):
        yy = TY + i * 0.92
        panel(s, RX, yy, RW, 0.82, stops_isi=[(0, "1F5537"), (1, HJ0)])
        bulat_ikon(s, ik, RX + 0.2, yy + 0.17, 0.48)
        teks(s, RX + 0.82, yy, 1.6, 0.82, lab, uk=13, tebal=True, warna="FFFFFF", tengah="m", spasi=0.95)
        teks(s, RX + 2.3, yy, RW - 2.5, 0.82, v, uk=24, tebal=True, warna=EM_T, rata="r", tengah="m")
    y0 = kartu(s, RX, 5.08, RW, 1.79, "Kesimpulan", ik="lucide:target", warna="merah", hk=0.45, uk=14)
    ikon_gbr(s, "circle-check", RX + 0.22, y0 + 0.14, 0.3, HJ2)
    teks(s, RX + 0.65, y0 + 0.05, RW - 0.85, 0.55, "Seluruh konstruk memenuhi reliabilitas dan validitas konvergen.",
         uk=12, warna=TEKS2, tengah="m", spasi=1.0)
    ikon_gbr(s, "circle-alert", RX + 0.22, y0 + 0.74, 0.3, MRN1)
    teks(s, RX + 0.65, y0 + 0.65, RW - 0.85, 0.55, "Validitas diskriminan belum terpenuhi.", uk=12, tebal=True,
         warna=MRN1, tengah="m")
    return s


# ================================================================== 13 PLS-SEM (pakai slide terpilih)
def s_pls():
    HAL[0] += 1
    return G.isi_12()


# ================================================================== 14 Model hierarkis orde kedua
def s_orde():
    s = slide(4, "Model Hierarkis Orde Kedua",
              hl(("Estimasi model orde kedua belum dilakukan, sehingga ", False), ("belum ada dimensi dominan", True),
                 (" yang dapat disimpulkan", False)), "Sinopsis disertasi, Gambar 2 dan Tabel 6 (2026)")
    LX, LW = 0.5, 8.2
    cx = LX + LW / 2
    r = kotak(s, cx - 2.0, 2.3, 4.0, 0.58, isi=MRN1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    gradien(r, [(0, MRN2), (1, MRN0)], 90); bayangan(r, 0.12, 0.04, 0.35)
    kotak(s, cx - 2.0, 2.3, 4.0, 0.58, garis=EM_GLP, tebal=1.25, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    ikon_gbr(s, "lucide:clipboard-check", cx - 1.7, 2.43, 0.32, "E3C25E")
    teks(s, cx - 1.25, 2.3, 3.1, 0.58, [[("45", {"uk": 22, "warna": EM_T}), ("  butir instrumen", {})]], uk=15, tebal=True,
         warna="FFFFFF", tengah="m")
    panah_bawah(s, cx, 2.92, 0.34, 0.2)
    PY, PH = 3.18, 2.18
    panel(s, LX, PY, LW, PH, stops_isi=[(0, "1F5537"), (1, HJ0)])
    teks(s, LX, PY + 0.06, LW, 0.38, [[("8 dimensi", {"tebal": True, "warna": EM_T, "uk": 15}),
                                       ("  (orde pertama, reflektif)", {"warna": "D6DFD2"})]], uk=12, rata="c", tengah="m")
    dim = (("Doktrin dan SOP", "lucide:book-open"), ("Organisasi dan Struktur", "lucide:network"), ("Latihan dan Kesiapan", "lucide:target"),
           ("Materiil dan Alutsista", "wrench"), ("Kepemimpinan", "chevrons-up"), ("SDM dan Personel", "lucide:users"),
           ("Fasilitas dan Infrastruktur", "building"), ("Kebijakan dan Institusional", "lucide:landmark"))
    bw = (LW - 0.4 - 0.45) / 4
    for i, (nm, ik) in enumerate(dim):
        x = LX + 0.2 + (i % 4) * (bw + 0.15); yy = PY + 0.52 + (i // 4) * 0.8
        r = kotak(s, x, yy, bw, 0.7, isi=KRM, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
        gradien(r, [(0, "FFFBEF"), (1, "F1E8CF")], 90)
        kotak(s, x, yy, bw, 0.7, garis=EM_GLP, tebal=1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
        ikon_gbr(s, ik, x + 0.12, yy + 0.2, 0.3, HJ1)
        teks(s, x + 0.5, yy, bw - 0.58, 0.7, nm, uk=12, tebal=True, warna=HJ1, tengah="m", spasi=0.95)
    for i in range(4):
        xx = LX + 0.2 + i * (bw + 0.15) + bw / 2
        garis_emas(s, xx, PY + PH, xx, PY + PH + 0.14, 2)
    garis_emas(s, LX + 0.2 + bw / 2, PY + PH + 0.14, LX + LW - 0.2 - bw / 2, PY + PH + 0.14, 2)
    panah_bawah(s, cx, PY + PH + 0.13, 0.34, 0.2)
    r = kotak(s, cx - 3.0, 5.78, 6.0, 1.05, isi=MRN1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
    gradien(r, [(0, MRN2), (1, MRN0)], 90); bayangan(r, 0.14, 0.05, 0.4)
    kotak(s, cx - 3.0, 5.78, 6.0, 1.05, garis=EM_GLP, tebal=1.5, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
    teks(s, cx - 3.0, 5.82, 6.0, 0.55, "Kesiapan Yonif TP", uk=22, tebal=True, warna=EM_T, rata="c", tengah="m")
    teks(s, cx - 3.0, 6.33, 6.0, 0.4, "(orde kedua, formatif)", uk=13, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    RX, RW = 8.95, 3.88
    y0 = kartu(s, RX, 2.3, RW, 4.53, "Status hipotesis", ik="lucide:target", warna="merah", hk=0.52, uk=15)
    for i, (h, t, ik) in enumerate((("H1–H8", "Belum dapat diterima atau ditolak; perlu outer weight dan bootstrapping.", "lucide:clipboard-check"),
                                    ("H9–H11", "Belum dapat diuji; konstruk dan indikator tersendiri belum tersedia.", "calendar"))):
        yy = y0 + 0.2 + i * 1.95
        bulat_ikon(s, ik, RX + 0.25, yy + 0.05, 0.62)
        teks(s, RX + 1.05, yy, RW - 1.25, 0.4, h, uk=18, tebal=True, warna=MRN1)
        teks(s, RX + 1.05, yy + 0.42, RW - 1.25, 1.3, t, uk=13, warna=TEKS2, spasi=1.02)
        if i == 0: pemisah(s, RX + 0.25, yy + 1.8, RW - 0.5)
    return s


# ================================================================== 15 Model kesiapan Yonif TP
def s_model():
    import math
    s = slide(4, "Model Kesiapan Yonif TP",
              hl(("Model mengintegrasikan delapan dimensi kesiapan dalam ", False), ("tata kelola berjenjang dan adaptif", True)),
              "Hasil integrasi temuan penelitian (2026)")
    cx, cy = W / 2, 4.58
    D = 4.3
    o = kotak(s, cx - D / 2, cy - D / 2, D, D, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45); bayangan(o, 0.2, 0.06, 0.4)
    i_ = kotak(s, cx - D / 2 + 0.08, cy - D / 2 + 0.08, D - 0.16, D - 0.16, isi=HJ1, bentuk=MSO_SHAPE.OVAL)
    gradien(i_, [(0, "2E6B42"), (0.6, "163A27"), (1, HJ0)], radial=(0.5, 0.5))
    dim = (("Doktrin dan SOP", "lucide:book-open"), ("Organisasi dan Struktur", "lucide:network"), ("SDM dan Personel", "lucide:users"),
           ("Fasilitas dan Infrastruktur", "building"), ("Kebijakan dan Institusional", "lucide:landmark"), ("Kepemimpinan", "chevrons-up"),
           ("Materiil dan Alutsista", "wrench"), ("Latihan dan Kesiapan", "lucide:target"))
    R, d = 1.58, 0.98
    for k, (nm, ik) in enumerate(dim):
        a = math.radians(-90 + k * 45)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        garis(s, cx, cy, x, y, "8C6D14", 1.25)
    for k, (nm, ik) in enumerate(dim):
        a = math.radians(-90 + k * 45)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        n = kotak(s, x - d / 2, y - d / 2, d, d, isi=KRM, bentuk=MSO_SHAPE.OVAL); gradien(n, [(0, "FFFBEF"), (1, "EADFC0")], 90)
        bayangan(n, 0.08, 0.03, 0.35)
        kotak(s, x - d / 2, y - d / 2, d, d, garis=EM_GLP, tebal=1.25, bentuk=MSO_SHAPE.OVAL)
        ikon_gbr(s, ik, x - 0.13, y - 0.38, 0.26, HJ1)
        teks(s, x - d / 2 + 0.04, y - 0.1, d - 0.08, 0.45, nm, uk=9, tebal=True, warna=HJ1, rata="c", tengah="t", spasi=0.9)
    dc = 1.45
    c = kotak(s, cx - dc / 2, cy - dc / 2, dc, dc, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(c, KILAP_D, 45)
    c2 = kotak(s, cx - dc / 2 + 0.06, cy - dc / 2 + 0.06, dc - 0.12, dc - 0.12, isi=MRN1, bentuk=MSO_SHAPE.OVAL)
    gradien(c2, [(0, MRN2), (1, MRN0)], 90)
    teks(s, cx - dc / 2, cy - dc / 2, dc, dc, "Kesiapan Yonif TP", uk=13, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=0.95)
    # kiri
    y0 = kartu(s, 0.5, 2.3, 3.85, 2.0, "Inti model", ik="lucide:target", warna="merah", hk=0.48)
    teks(s, 0.75, y0, 3.35, 1.45, "Integrasi 8 dimensi kesiapan dalam tata kelola berjenjang dan adaptif.", uk=15, tebal=True,
         warna=HJ1, rata="c", tengah="m", spasi=1.02)
    y0 = kartu(s, 0.5, 4.5, 3.85, 2.37, "Keluaran", ik="lucide:presentation", warna="hijau", hk=0.48)
    for j, t in enumerate(("Model pengembangan kesiapan Yonif TP.", "Pedoman implementasi lintas sektor.", "Instrumen evaluasi kesiapan.")):
        yy = y0 + 0.12 + j * 0.58
        ikon_gbr(s, "circle-check", 0.72, yy + 0.07, 0.3, HJ2)
        teks(s, 1.15, yy, 3.05, 0.52, t, uk=13, warna=TEKS2, tengah="m", spasi=1.0)
    # kanan
    y0 = kartu(s, W - 0.5 - 3.85, 2.3, 3.85, 4.57, "Kontribusi", ik="lucide:award", warna="merah", hk=0.48)
    for j, (ik, t) in enumerate((("lucide:shield-check", "Penguatan pertahanan pulau besar."),
                                 ("lucide:users", "Peningkatan kesiapsiagaan TNI."),
                                 ("lucide:sprout", "Mendukung pertahanan berkelanjutan."))):
        yy = y0 + 0.2 + j * 1.25
        bulat_ikon(s, ik, W - 0.5 - 3.6, yy + 0.12, 0.66)
        teks(s, W - 0.5 - 2.75, yy, 2.4, 0.9, t, uk=14, tebal=True, warna=HJ1, tengah="m", spasi=1.0)
        if j < 2: pemisah(s, W - 0.5 - 3.6, yy + 1.1, 3.35)
    return s


# ================================================================== 16 Model pengembangan kesiapan
def s_pengembangan():
    s = slide(4, "Model Pengembangan Kesiapan Yonif TP",
              hl(("Kesiapan kontekstual dan adaptif ditopang ", False), ("lima unsur", True),
                 (", dari keseimbangan fungsi sampai legitimasi sosial", False)), "Sinopsis disertasi, hlm. 30–32 (2026)")
    cx, cy, D = W / 2, 4.45, 2.15
    o = kotak(s, cx - D / 2, cy - D / 2, D, D, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45); bayangan(o, 0.2, 0.06, 0.45)
    i_ = kotak(s, cx - D / 2 + 0.08, cy - D / 2 + 0.08, D - 0.16, D - 0.16, isi=HJ1, bentuk=MSO_SHAPE.OVAL)
    gradien(i_, [(0, "2E6B42"), (1, HJ0)], radial=(0.5, 0.4))
    teks(s, cx - D / 2 + 0.15, cy - D / 2, D - 0.3, D, "Kesiapan kontekstual dan adaptif", uk=17, tebal=True, warna=EM_T,
         rata="c", tengah="m", spasi=0.95)
    unsur = ((1, "Keseimbangan fungsi", "Tempur, teritorial, pembangunan", "lucide:scale", 0.6, 4.3, (cx - D / 2, cy + 0.2)),
             (2, "Kesiapan DOTMLPF-P", "Delapan dimensi kapabilitas", "lucide:layers", 1.2, 2.55, (cx - 0.85, cy - 0.85)),
             (3, "Adaptasi ancaman", "Multidomain dan hibrida", "lucide:shield-check", cx - 1.65, 2.25, (cx, cy - D / 2)),
             (4, "Interoperabilitas lintas sektor", "TNI, Pemda, Polri, masyarakat", "lucide:handshake", W - 1.2 - 3.3, 2.55, (cx + 0.85, cy - 0.85)),
             (5, "Legitimasi sosial", "Penerimaan masyarakat", "lucide:users", W - 0.6 - 3.3, 4.3, (cx + D / 2, cy + 0.2)))
    for n, jd, ket, ik, x, y, tuju in unsur:
        w, h = 3.3, 1.0
        asal = (x + w, y + h / 2) if tuju[0] < cx - 0.1 else ((x, y + h / 2) if tuju[0] > cx + 0.1 else (x + w / 2, y + h))
        garis(s, asal[0], asal[1], tuju[0], tuju[1], EM_TUA, 2.25, panah=True)
        panel(s, x, y, w, h)
        lencana_no(s, x + 0.18, y + 0.27, n, d=0.46)
        teks(s, x + 0.8, y + 0.08, w - 0.95, 0.5, jd, uk=14, tebal=True, warna=HJ1, tengah="m", spasi=0.95)
        teks(s, x + 0.8, y + 0.55, w - 0.95, 0.38, ket, uk=11, warna=TEKS2, tengah="m")
    y = 6.08
    luar = kotak(s, 0.5, y, W - 1.0, 0.78, isi=EM_GLP, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    gradien(luar, KILAP_D, 45); bayangan(luar, 0.14, 0.05, 0.4)
    d = kotak(s, 0.545, y + 0.045, W - 1.09, 0.69, isi=MRN1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
    gradien(d, [(0, MRN2), (1, MRN0)], 90)
    sw = (W - 1.0) / 3
    for i, t in enumerate(("Standar nasional", "Kalibrasi kewilayahan", "Evaluasi berkelanjutan")):
        x = 0.5 + i * sw
        ikon_gbr(s, "circle-check", x + sw / 2 - 1.35, y + 0.23, 0.32, "E3C25E")
        teks(s, x + sw / 2 - 0.9, y, 2.6, 0.78, t, uk=16, tebal=True, warna="FFFFFF", tengah="m")
        if i: emas(s, x, y + 0.2, 0.02, 0.38, sudut=0, stops=KILAP)
    return s


# ================================================================== 18 Hambatan dan mitigasi
def s_hambatan():
    s = slide(4, "Hambatan Implementasi dan Strategi Mitigasi",
              hl(("Lima hambatan implementasi dijawab dengan ", False), ("lima strategi mitigasi yang berpasangan", True)),
              "Sinopsis disertasi, Tabel 7 (2026)")
    hb = (("lucide:triangle-alert", "Kerentanan geografis dan bencana"), ("lucide:truck", "Keterbatasan akses dan logistik"),
          ("khusus:konflik", "Potensi konflik sosial dan lahan"), ("lucide:network", "Risiko tumpang tindih peran"),
          ("lucide:list-checks", "Belum optimalnya koordinasi dan evaluasi"))
    mt = (("lucide:map-pin", "Peta risiko dan basis data wilayah."), ("lucide:package", "Sistem logistik berbasis wilayah."),
          ("lucide:share-2", "Komunikasi sosial, konsultasi lokal, deteksi dini."),
          ("lucide:file-text", "Pedoman koordinasi dan batas kewenangan."), ("calendar", "Perencanaan bersama, monitoring dan evaluasi."))
    for k, (x, jd, ik, wr, isi) in enumerate(((0.5, "Hambatan", "lucide:triangle-alert", "merah", hb),
                                              (7.08, "Strategi mitigasi", "lucide:shield-check", "hijau", mt))):
        y0 = kartu(s, x, 2.3, 5.75, 3.78, jd, ik=ik, warna=wr, hk=0.5, uk=15)
        for i, (bik, t) in enumerate(isi):
            yy = y0 + 0.05 + i * 0.63
            bulat_ikon(s, bik, x + 0.22, yy + 0.07, 0.46)
            teks(s, x + 0.85, yy, 4.75, 0.6, (f"{i + 1}.  " if k == 0 else "") + t, uk=14, warna=TEKS2 if k else HJ1,
                 tebal=(k == 0), tengah="m")
            if i < 4: pemisah(s, x + 0.22, yy + 0.61, 5.3)
            if k == 0: panah_emas(s, 6.42, yy + 0.12, w=0.22, h=0.36)
    strip(s, 0.5, 6.22, W - 1.0, 0.65, "", "Yonif TP sebagai unsur pendukung, bukan pengganti pemerintah daerah.", uk=16)
    return s


# ================================================================== 19 Kesimpulan dan saran
def s_kesimpulan():
    s = slide(5, "Kesimpulan dan Saran", hl(("Kualitas kesiapan lebih penting daripada ", False), ("sekadar jumlah satuan", True)),
              "Sinopsis disertasi, hlm. 39–41 (2026)")
    y0 = kartu(s, 0.5, 2.3, 5.95, 4.57, "Kesimpulan", ik="lucide:target", warna="merah", hk=0.52, uk=16)
    for i, t in enumerate(("Kesiapan dibentuk oleh 8 dimensi internal dan adaptasi kewilayahan.",
                           "Model hierarkis, integratif, kontekstual, adaptif, terukur, dan berkelanjutan.",
                           "Mitigasi antisipatif, koordinatif, adaptif, dan evaluatif.")):
        yy = y0 + 0.15 + i * 1.3
        lencana_no(s, 0.75, yy + 0.27, i + 1, d=0.56)
        teks(s, 1.55, yy, 4.7, 1.1, t, uk=15, warna=TEKS2, tengah="m", spasi=1.02)
        if i < 2: pemisah(s, 0.75, yy + 1.22, 5.45)
    y0 = kartu(s, 6.88, 2.3, 5.95, 4.57, "Saran", ik="lucide:lightbulb", warna="hijau", hk=0.52, uk=16)
    saran = (("lucide:landmark", "Kemhan", "kebijakan nasional, batas kewenangan, anggaran siklus hidup kapabilitas."),
             ("lucide:shield-check", "Mabes TNI dan TNI AD", "standar kesiapan dua tingkat, doktrin dan latihan terpadu."),
             ("lucide:map-pin", "Komando kewilayahan", "profil dan penilaian kesiapan berkala delapan dimensi."),
             ("lucide:users", "Pemda dan lembaga sipil", "forum koordinasi formal; pembangunan tetap kewenangan sipil."),
             ("lucide:presentation", "Komunikasi publik", "monev bersama, tujuan dan batas tugas yang jelas."),
             ("lucide:graduation-cap", "Lemdik TNI dan Unhan", "kurikulum kesiapan multifungsi dan ancaman multidomain."))
    rh = (2.3 + 4.57 - y0 - 0.08) / len(saran)
    for i, (ik, sub, t) in enumerate(saran):
        yy = y0 + 0.02 + i * rh
        bulat_ikon(s, ik, 7.12, yy + (rh - 0.46) / 2, 0.46)
        teks(s, 7.75, yy, 4.95, rh, [[(sub + ": ", {"tebal": True, "warna": MRN1}), (t, {})]], uk=12.5, warna=TEKS2,
             tengah="m", spasi=1.0)
        if i < len(saran) - 1: pemisah(s, 7.12, yy + rh - 0.01, 5.45)
    return s


# ================================================================== 20 Terima kasih (gaya sampul 1A)
def s_terima():
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.42))
    MW = 11.8; MX = (W - MW) / 2
    gambar(s, IMG + "peta-h2.png", MX, 1.55, w=MW)
    tirai(s, 0, 0, W, H, HJ0, 0.62)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    gambar(s, IMG + "logo-unhan.png", 0.72, 0.62, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.72, 0.62, w=1.0, h=1.0)
    cahaya(s, W / 2, 0.95, 5.2, 1.7, alpha=0.32)
    bintang_bersayap(s, W / 2, 0.9, w=3.7)
    kicker_sampul(s, 2.5, 1.55, W - 5, rata="c", uk=14, jarak=3)
    laurel(s, 2.9, 3.0, 1.15, 206, 334, n=8, L=0.34, w=0.13)
    laurel(s, W - 2.9, 3.0, 1.15, 154, 26, n=8, L=0.34, w=0.13)
    teks(s, 2.5, 2.05, W - 5, 1.1, "Terima Kasih", uk=58, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 2.5, 3.15, W - 5, 0.45, "Atas perhatian dan partisipasinya", uk=20, warna=EM_T, rata="c", tengah="m")
    pembatas(s, W / 2, 4.15, lebar=6.8)
    tb = teks(s, 3, 4.4, W - 6, 0.3, "PROMOVENDUS", uk=12, tebal=True, warna=EM_T, rata="c"); jarak_huruf(tb, 2.5)
    teks(s, 1.5, 4.72, W - 3, 0.45, NAMA_P, uk=22, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 1.5, 5.22, W - 3, 0.32, "NIM 220240101018", uk=13, warna="D6DFD2", rata="c", tengah="m")
    teks(s, 1.5, 5.52, W - 3, 0.32, PRODI, uk=13, warna="D6DFD2", rata="c", tengah="m")
    pita_merah(s, W / 2, 6.1, 7.4, 0.58, UNHAN, uk=16)
    teks(s, 3, 6.78, W - 6, 0.3, WAKTU, uk=12, tebal=True, warna=EM_T, rata="c", tengah="m")
    return s


# ================================================================== tabel umum (kepala merah, baris gading berselang)
def tabel_std(s, x, y, w, h, kepala, baris, lebar, rata, kepala_h=0.5, uk=12, sorot=(), tebal_kol=(0,), ikon=None):
    panel(s, x, y, w, h)
    gx, gy, gw, gh = x + 0.045, y + 0.045, w - 0.09, h - 0.09
    tb = s.shapes.add_table(len(baris) + 1, len(kepala), I(gx), I(gy), I(gw), I(gh)).table
    tblPr = tb._tbl.tblPr
    for e in tblPr.findall(qn("a:tableStyleId")): tblPr.remove(e)
    tb.first_row = False; tb.horz_banding = False
    tot = sum(lebar)
    for j, lw in enumerate(lebar): tb.columns[j].width = I(gw * lw / tot)
    rh = (gh - kepala_h) / len(baris)
    tb.rows[0].height = I(kepala_h)
    for i in range(1, len(baris) + 1): tb.rows[i].height = I(rh)
    for j, k in enumerate(kepala):
        sel(tb.cell(0, j), k, uk=uk, tebal=True, warna="FFFFFF", latar_=MRN1, rata="c")
    for i, r in enumerate(baris, start=1):
        so = (i - 1) in sorot
        lt = "F3E2A9" if so else ("FFFBEF" if i % 2 else "F6EEDA")
        for j, v in enumerate(r):
            sel(tb.cell(i, j), v, uk=uk, tebal=so or j in tebal_kol, warna=HJ1 if (j in tebal_kol or so) else TEKS2,
                latar_=lt, rata=rata[j])
    if ikon:
        for i, ik in enumerate(ikon):
            tb.cell(i + 1, 0).margin_left = I(0.66)
            bulat_ikon(s, ik, gx + 0.12, gy + kepala_h + i * rh + (rh - 0.4) / 2, 0.4)
    return tb


def kotak_isi(s, x, y, w, h, isi, warna, uk=11, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, teks_warna="FFFFFF", radius=0.25):
    r = kotak(s, x, y, w, h, isi=warna[0], bentuk=bentuk, radius=radius if bentuk == MSO_SHAPE.ROUNDED_RECTANGLE else None)
    gradien(r, [(0, warna[0]), (1, warna[1])], 90); bayangan(r, 0.08, 0.03, 0.3)
    teks(s, x, y, w, h, isi.split("\n"), uk=uk, tebal=True, warna=teks_warna, rata="c", tengah="m", spasi=0.95)
    return r


# ================================================================== 17 Siklus tiga pilar dan mekanisme rekrutmen
def s_siklus():
    s = slide(4, "Model Siklus Tiga Pilar",
              hl(("Rekrutmen, latihan, dan siap tugas ", False), ("saling menguatkan", True),
                 (", dan penyiapan Yonif TP ditempuh lewat dua jalur", False)),
              "Sinopsis disertasi, Gambar 3 dan 4, hlm. 30 (2026)")
    # --- kiri: segitiga tiga pilar
    KX, KW = 0.5, 6.55
    y0 = kartu(s, KX, 2.3, KW, 4.57, "Siklus tiga pilar pengembangan kesiapan", ik="lucide:target", warna="merah", hk=0.5)
    # gambar siklus resmi kiriman tim (logo Siklus Tiga Pilar, 6 Des 2026)
    gh = 2.3 + 4.57 - y0 - 0.34; gw = gh * 1253 / 1018
    gambar(s, os.path.join(os.environ.get("SCRATCH", os.path.join(tempfile.gettempdir(), "claude/s/424744915949/scratchpad")), "bangun/siklus_tp.png"),
           KX + (KW - gw) / 2, y0 + 0.14, w=gw, h=gh)
    # --- kanan: mekanisme rekrutmen dan penyiapan
    RX, RW = 7.3, 5.53
    y0 = kartu(s, RX, 2.3, RW, 4.57, "Mekanisme rekrutmen dan penyiapan", ik="lucide:user-check", warna="hijau", hk=0.5)
    c2 = RX + RW / 2
    kotak_isi(s, c2 - 1.3, 3.15, 2.6, 0.55, "REKRUTMEN", WARNA["hijau"], uk=14, bentuk=MSO_SHAPE.RECTANGLE)
    garis_emas(s, c2, 3.7, c2, 3.95, tebal=2)
    garis_emas(s, c2 - 1.35, 3.95, c2 + 1.35, 3.95, tebal=2)
    for dx in (-1.35, 1.35):
        garis_emas(s, c2 + dx, 3.95, c2 + dx, 4.3, tebal=2, panah=True)
    for dx, t in ((-1.35, "15 Rindam +\nLemdik TNI AD"), (1.35, "Yonif\nexisting")):
        kotak_isi(s, c2 + dx - 1.1, 4.32, 2.2, 0.95, t, WARNA["merah"], uk=13, bentuk=MSO_SHAPE.OVAL)
    for dx in (-1.35, 1.35):
        garis_emas(s, c2 + dx, 5.27, c2 + dx, 5.5, tebal=2)
    garis_emas(s, c2 - 1.35, 5.5, c2 + 1.35, 5.5, tebal=2)
    garis_emas(s, c2, 5.5, c2, 5.73, tebal=2, panah=True)
    kotak_isi(s, c2 - 1.3, 5.75, 2.6, 0.55, "YON TP SIAP", WARNA["biru"], uk=14, bentuk=MSO_SHAPE.RECTANGLE)
    teks(s, RX + 0.3, 6.36, RW - 0.6, 0.42, "Calon prajurit disiapkan lewat lembaga pendidikan TNI AD atau diperkuat "
         "dari Yonif yang sudah ada.", uk=11, warna=TEKS2, rata="c", tengah="m", spasi=1.0)
    return s


# ================================================================== 18 Arsitektur fungsi OMP dan OMSP
def s_arsitektur():
    s = slide(4, "Arsitektur Fungsi OMP dan OMSP Yonif TP",
              hl(("Satu Yonif TP memikul ", False), ("dua jalur fungsi, OMP dan OMSP", True),
                 (", yang bermuara pada pertahanan pulau besar dan nasional", False)),
              "Sinopsis disertasi, Gambar 5, hlm. 31 (2026)")
    panel(s, 0.5, 2.3, W - 1.0, 4.57)
    yt, yb = 3.42, 5.72
    ym = (yt + yb) / 2
    # Yon TP
    D = 1.05
    o = kotak(s, 0.78, ym - D / 2, D, D, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45); bayangan(o, 0.12, 0.04, 0.4)
    i_ = kotak(s, 0.85, ym - D / 2 + 0.07, D - 0.14, D - 0.14, isi=HJ1, bentuk=MSO_SHAPE.OVAL)
    gradien(i_, [(0, "2E6B42"), (1, HJ0)], 90)
    teks(s, 0.78, ym - D / 2, D, D, ["YON", "TP"], uk=14, tebal=True, warna=EM_T, rata="c", tengah="m", spasi=0.9)
    xs = 1.305
    garis_emas(s, xs, ym - D / 2, xs, yt, tebal=2); garis_emas(s, xs, ym + D / 2, xs, yb, tebal=2)
    jalur = ((yt, "OMP", "Fungsi\npertempuran", ("Kompi Senapan Infanteri", "Kompi Bantuan Tempur", "Kompi Zeni Tempur",
                                                 "Kompi Kesehatan Lapangan")),
             (yb, "OMSP", "Fungsi\nteritorial", ("Kompi Pertanian", "Kompi Peternakan", "Kompi Zeni", "Kompi Kesehatan")))
    for y, om, fn, kompi in jalur:
        garis_emas(s, xs, y, 1.75, y, tebal=2, panah=True)
        kotak_isi(s, 1.78, y - 0.22, 1.05, 0.44, om, (HJ2, HJ0), uk=13)
        garis_emas(s, 2.83, y, 3.1, y, tebal=2, panah=True)
        kotak_isi(s, 3.12, y - 0.32, 1.5, 0.64, fn, WARNA["merah"], uk=12, bentuk=MSO_SHAPE.RECTANGLE)
        garis_emas(s, 4.62, y, 4.95, y, tebal=2)
        ys = [y - 0.705 + k * 0.47 for k in range(4)]
        garis_emas(s, 4.95, ys[0], 4.95, ys[-1], tebal=2)
        for k, (yy, km) in enumerate(zip(ys, kompi)):
            garis_emas(s, 4.95, yy, 5.22, yy, tebal=2, panah=True)
            wr = WARNA["hijau"] if k < 2 else WARNA["biru"]
            kotak_isi(s, 5.25, yy - 0.19, 2.35, 0.38, km, wr, uk=11, radius=0.5)
        p = poligon(s, [(7.78, ys[0] - 0.2), (8.25, y), (7.78, ys[-1] + 0.2)], EM_GLP); gradien(p, KILAP_D, 90)
    # keluaran
    kotak_isi(s, 8.5, yt - 0.33, 1.95, 0.66, "Pertahanan\npulau besar", WARNA["hijau"], uk=12, bentuk=MSO_SHAPE.RECTANGLE)
    kotak_isi(s, 8.5, yb - 0.5, 1.95, 0.44, "Logistik pertempuran", WARNA["hijau"], uk=11, bentuk=MSO_SHAPE.RECTANGLE)
    kotak_isi(s, 8.5, yb + 0.06, 1.95, 0.44, "Pertahanan pangan", WARNA["hijau"], uk=11, bentuk=MSO_SHAPE.RECTANGLE)
    p = poligon(s, [(10.52, yb - 0.5), (10.78, yb), (10.52, yb + 0.5)], EM_GLP); gradien(p, KILAP_D, 90)
    garis_emas(s, 9.475, yb - 0.5, 9.475, yt + 0.36, tebal=2, panah=True)
    xn = 11.05
    garis_emas(s, 10.45, yt, xn, yt, tebal=2); garis_emas(s, 10.8, yb, xn, yb, tebal=2)
    garis_emas(s, xn, yt, xn, yb, tebal=2)
    garis_emas(s, xn, ym, 11.3, ym, tebal=2, panah=True)
    kotak_isi(s, 11.33, ym - 0.45, 1.3, 0.9, "Pertahanan\nnasional", (HJ2, HJ0), uk=13, bentuk=MSO_SHAPE.RECTANGLE)
    teks(s, 5.25, 4.4, 2.35, 0.32, "Zeni dan Kesehatan berperan ganda", uk=9.5, warna=EM_TUA, tebal=True, rata="c", tengah="m")
    return s


# ================================================================== 19 Rasio personel militer ASEAN
def s_asean():
    s = slide(4, "Perbandingan Rasio Personel Militer ASEAN",
              hl(("Personel militer aktif Indonesia ", False), ("0,20% dari penduduk", True),
                 (", separuh median negara ASEAN lain yang 0,40%", False)),
              "Kompilasi IISS, The Military Balance 2024–2026; Mabes TNI (2026); Tabel 4.13 disertasi")
    baris = (("1", "Brunei Darussalam", "7.200", "14,8", "1,48%", "2024"),
             ("2", "Singapura", "51.000", "8,4", "0,84%", "2026"),
             ("3", "Kamboja", "124.300", "7,4", "0,74%", "2024"),
             ("4", "Thailand", "360.850", "5,2", "0,52%", "2026"),
             ("5", "Vietnam", "450.000", "4,2", "0,42%", "2026"),
             ("6", "Laos", "29.100", "3,7", "0,37%", "2024"),
             ("7", "Malaysia", "113.000", "3,2", "0,32%", "2026"),
             ("8", "Myanmar", "134.000", "2,3", "0,23%", "2025"),
             ("9", "Indonesia (Mabes TNI, 2026)", "582.136", "2,03", "0,20%", "–"),
             ("–", "Indonesia (estimasi IISS)", "433.700", "1,5", "0,15%", "2026"),
             ("10", "Timor-Leste", "2.250", "1,5", "0,15%", "2025"),
             ("11", "Filipina", "162.450", "1,4", "0,14%", "2026"),
             ("–", "Median ASEAN selain Indonesia", "–", "4,0", "0,40%", "–"),
             ("–", "Korea Selatan (pembanding)", "450.000", "8,6", "0,86%", "2026"))
    tabel_std(s, 0.5, 2.3, 8.25, 4.57, ("No", "Negara", "Personel aktif", "Per 1.000 penduduk", "Persen penduduk", "Edisi IISS"),
              baris, (0.55, 2.75, 1.35, 1.35, 1.3, 0.95), ("c", "l", "r", "r", "r", "c"), kepala_h=0.42, uk=10.5,
              sorot=(8,), tebal_kol=(1,))
    RX, RW = 9.0, 3.83
    kartu_ = (("lucide:map-pin", "Indonesia", "0,20%", "urutan 9 dari 11 negara ASEAN"),
              ("lucide:globe", "Median ASEAN lain", "0,40%", "dua kali rasio Indonesia"),
              ("lucide:scale", "Per 1.000 penduduk", "2,03", "personel aktif Indonesia, median ASEAN 4,0"))
    for i, (ik, lab, v, ket) in enumerate(kartu_):
        yy = 2.3 + i * 1.55
        panel(s, RX, yy, RW, 1.45, stops_isi=[(0, "1F5537"), (1, HJ0)])
        bulat_ikon(s, ik, RX + 0.25, yy + 0.25, 0.5)
        teks(s, RX + 0.9, yy + 0.22, RW - 1.1, 0.4, lab, uk=13, tebal=True, warna="FFFFFF", tengah="m")
        teks(s, RX + 0.25, yy + 0.7, 1.6, 0.6, v, uk=28, tebal=True, warna=EM_T, tengah="m")
        teks(s, RX + 1.85, yy + 0.7, RW - 2.05, 0.6, ket, uk=11, warna="E8EEE6", tengah="m", spasi=1.0)
    return s


# ================================================================== 20 Proyeksi 750 batalyon
def s_proyeksi():
    s = slide(4, "Proyeksi Kekuatan Sasaran 750 Batalyon",
              hl(("Sasaran 750 batalyon menaikkan rasio personel TNI dari 0,203% menjadi ", False),
                 ("paling tinggi 0,441%", True), (", setara Vietnam", False)),
              "Sinopsis disertasi, Tabel 8 dan Gambar 6, hlm. 35–36; BPS (2023)")
    baris = (("Kondisi 2026", "256 Yonif TP terbentuk", "582.136", "0,203%"),
             ("A", "Pola realisasi sebelumnya untuk 494 batalyon baru", "710.858", "0,248%"),
             ("B", "1.000 prajurit per batalyon baru", "1.076.136", "0,375%"),
             ("C", "Seluruh 750 batalyon berkekuatan penuh", "1.265.430", "0,441%"))
    tabel_std(s, 0.5, 2.3, 6.2, 3.3, ("Skenario", "Asumsi", "Kekuatan TNI", "Rasio"), baris,
              (1.25, 2.7, 1.25, 0.9), ("c", "l", "r", "r"), kepala_h=0.5, uk=12)
    cr = kotak(s, 0.5, 5.75, 6.2, 1.12, isi="FFFFFF", garis="E3D9BC", tebal=0.75)
    gradien(cr, [(0, "FFFFFF"), (1, "F7EFDB")], 90)
    ikon_gbr(s, "circle-alert", 0.72, 6.16, 0.3, MRN1)
    teks(s, 1.15, 5.75, 5.4, 1.12, "Skenario C melampaui jumlah personel TNI AD saat ini, sehingga ditempatkan sebagai gambaran "
         "kebutuhan maksimum, bukan kepastian pencapaian pada akhir 2029.", uk=11.5, warna=TEKS2, tengah="m", spasi=1.0)
    # grafik batang (bentuk asli PPT)
    GX, GW = 6.95, 5.88
    y0 = kartu(s, GX, 2.3, GW, 4.57, "Rasio personel terhadap penduduk (%)", ik="lucide:layers", warna="hijau", hk=0.45, uk=13)
    seri = (("TNI, penduduk 2026", HJ1), ("TNI AD, penduduk 2026", "6F9BC4"), ("TNI, penduduk 2029", "B7AE98"))
    lx = GX + 0.35
    for nm, wr in seri:
        kotak(s, lx, y0 + 0.14, 0.18, 0.18, isi=wr)
        teks(s, lx + 0.22, y0 + 0.07, 1.6, 0.3, nm, uk=9.5, warna=TEKS2, tengah="m")
        lx += 1.8
    px0, px1, py0, py1 = GX + 0.75, GX + GW - 0.2, y0 + 0.55, 6.18
    sk = (py1 - py0) / 0.5
    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        yy = py1 - v * sk
        garis(s, px0, yy, px1, yy, "E3D9BC" if v else "8C8268", 0.75)
        teks(s, px0 - 0.55, yy - 0.12, 0.48, 0.24, f"{v:.1f}".replace(".", ","), uk=9, warna=TEKS3, rata="r", tengah="m")
    nilai = (("Saat ini", (0.203, 0.159, 0.197)), ("Skenario A", (0.248, 0.204, 0.241)),
             ("Skenario B", (0.375, 0.331, 0.365)), ("Skenario C", (0.441, 0.397, 0.429)))
    gw = (px1 - px0) / 4; bw = 0.3
    for g, (kat, vals) in enumerate(nilai):
        gx = px0 + g * gw + (gw - 3 * bw - 0.08) / 2
        for k, v in enumerate(vals):
            bx = gx + k * (bw + 0.04)
            kotak(s, bx, py1 - v * sk, bw, v * sk, isi=seri[k][1])
            teks(s, bx - 0.15, py1 - v * sk - 0.24, bw + 0.3, 0.22, f"{v:.3f}".replace(".", ","), uk=8, warna=TEKS2,
                 rata="c", tengah="m")
        teks(s, px0 + g * gw, py1 + 0.05, gw, 0.3, kat, uk=10.5, tebal=True, warna=HJ1, rata="c", tengah="m")
    for v, nm, atas in ((0.42, "Vietnam 0,42%", True), (0.40, "Median ASEAN 0,40%", False), (0.32, "Malaysia 0,32%", True)):
        yy = py1 - v * sk
        garis(s, px0, yy, px1, yy, MRN1, 1, dash=True)
        teks(s, px0 + 0.05, yy - (0.21 if atas else 0.01), 1.6, 0.2, nm, uk=8.5, tebal=True, warna=MRN1, tengah="m")
    return s


# ================================================================== 21 Mekanisme efek penangkalan
def s_tangkal():
    s = slide(4, "Pengembangan Yonif TP dan Efek Penangkalan",
              hl(("Pengembangan Yonif TP menimbulkan ", False), ("efek penangkalan", True),
                 (" lewat lima mekanisme yang saling menguatkan", False)),
              "Sintesis penulis berdasarkan kerangka teori dan data, Tabel 4.17 disertasi (2026)")
    baris = (("Force density dan kehadiran", "Satu batalyon per kabupaten/kota; force density TNI naik dari 2,03 menjadi "
              "hingga 4,41 per 1.000 penduduk.", "Andrzejewski; Quinlivan"),
             ("Denial atas quick victory", "Calon agresor harus menghadapi satuan terorganisasi yang tersebar di setiap "
              "wilayah pulau besar.", "Snyder; Mearsheimer; Mazarr"),
             ("Cost imposition terhadap agresi", "Penguasaan wilayah menuntut pasukan, waktu, dan logistik yang jauh "
              "lebih besar.", "Lupovici; Mahnken; Quinlivan"),
             ("Credibility kehadiran", "Satuan tetap yang terlihat dan dikenal di setiap wilayah menunjukkan capability "
              "dan resolve untuk bertahan sebelum krisis terjadi.", "Schelling; Mazarr"),
             ("Force multiplier Sishankamrata", "Yonif TP menjadi simpul integrasi masyarakat, komponen cadangan, dan "
              "komponen pendukung.", "UU 3/2002; UU 23/2019"))
    tabel_std(s, 0.5, 2.3, W - 1.0, 3.42, ("Mekanisme", "Wujud pada pengembangan Yonif TP", "Dasar teoretis"), baris,
              (3.3, 6.2, 2.6), ("l", "l", "l"), kepala_h=0.44, uk=12,
              ikon=("lucide:users", "lucide:shield-check", "lucide:scale", "lucide:award", "lucide:network"))
    sy, sh = 5.86, 1.01
    panel(s, 0.5, sy, W - 1.0, sh)
    teks(s, 0.75, sy, 2.55, sh, [[("Rasio naik belum", {})], [("tentu penangkalan naik", {})]], uk=13, tebal=True,
         warna=MRN1, tengah="m", spasi=1.0)
    emas(s, 3.3, sy + 0.18, 0.02, sh - 0.36, sudut=0, stops=KILAP)
    sw = (W - 1.0 - 3.05 - 0.2) / 3
    for i, t in enumerate(("Kualitas mengikuti kuantitas: pendidikan, latihan, kepemimpinan, peralatan.",
                           "Pembiayaan dan keberlanjutan pengembangan organisasi.",
                           "Keterpaduan kekuatan darat dengan laut dan udara di wilayah kepulauan.")):
        x = 3.5 + i * sw
        lencana_no(s, x, sy + (sh - 0.42) / 2, i + 1, d=0.42)
        teks(s, x + 0.52, sy, sw - 0.65, sh, t, uk=12, warna=TEKS2, tengah="m", spasi=1.0)
    return s


# ================================================================== Integrasi temuan dan sintesis
def s_integrasi():
    s = slide(4, "Integrasi Temuan Kualitatif dan Kuantitatif",
              hl(("Kesiapan Yonif TP punya dua lapisan: ", False), ("kapabilitas internal dan adaptasi kontekstual", True)),
              "Sinopsis disertasi, hlm. 26–27 dan 37 (2026)")
    pola = (("Konvergensi", "circle-check", "hijau",
             "Tema doktrin sampai kebijakan dari NVivo didukung reliabilitas dan validitas konvergen delapan konstruk."),
            ("Komplementaritas", "lucide:layers", "biru",
             "Survei menunjukkan korelasi kuat antarkonstruk; wawancara menjelaskan mengapa hubungan itu terjadi."),
            ("Perluasan", "lucide:globe", "merah",
             "Deteksi dini, ancaman hibrida, penerimaan masyarakat, dan respons bencana muncul di wawancara, belum diukur survei."))
    cw = (W - 1.0 - 0.48) / 3
    for i, (jd, ik, wr, isi) in enumerate(pola):
        x = 0.5 + i * (cw + 0.24)
        y0 = kartu(s, x, 2.3, cw, 1.72, jd, ik=ik, warna=wr, hk=0.48, uk=14)
        teks(s, x + 0.25, y0, cw - 0.5, 2.3 + 1.72 - y0 - 0.06, isi, uk=12, warna=TEKS2, tengah="m", spasi=1.0)
    # meta-inferensi: dua lapisan
    ly, lh = 4.18, 1.18
    lw = (W - 1.0 - 0.24) / 2
    for i, (no, jd, isi) in enumerate((("1", "Kapabilitas internal", "Delapan konstruk DOTMLPF-P: doktrin, organisasi, latihan, "
                                         "materiil, kepemimpinan, SDM, fasilitas, kebijakan."),
                                        ("2", "Adaptasi kontekstual", "Karakter geografis, ancaman wilayah, akses logistik, "
                                         "hubungan dengan pemda, komunikasi sosial, penerimaan masyarakat."))):
        x = 0.5 + i * (lw + 0.24)
        panel(s, x, ly, lw, lh, stops_isi=[(0, "1F5537"), (1, HJ0)])
        lencana_no(s, x + 0.25, ly + (lh - 0.56) / 2, no, d=0.56)
        teks(s, x + 1.0, ly + 0.1, lw - 1.2, 0.36, "Lapisan " + no + ": " + jd, uk=15, tebal=True, warna=EM_T, tengah="m")
        teks(s, x + 1.0, ly + 0.46, lw - 1.2, lh - 0.56, isi, uk=12, warna="FFFFFF", tengah="m", spasi=1.0)
    # rumus konseptual
    ry, rh = 5.52, 1.35
    panel(s, 0.5, ry, W - 1.0, rh)
    teks(s, 0.75, ry, 2.2, rh, [[("Kesiapan", {})], [("Yonif TP", {})]], uk=17, tebal=True, warna=MRN1, tengah="m", spasi=1.0)
    teks(s, 2.75, ry, 0.4, rh, "=", uk=26, tebal=True, warna=EM_TUA, rata="c", tengah="m")
    bw = (W - 0.75 - 3.15 - 2 * 0.45) / 3
    x = 3.15
    for i, (t, wr) in enumerate((("Keterpaduan\nkapabilitas internal", "hijau"), ("Kesesuaian\nkonteks wilayah", "biru"),
                                 ("Efektivitas\ndukungan institusional", "merah"))):
        kotak_isi(s, x, ry + 0.22, bw, rh - 0.6, t, WARNA[wr], uk=13)
        x += bw
        if i < 2:
            teks(s, x, ry + 0.22, 0.45, rh - 0.6, "×", uk=26, tebal=True, warna=EM_TUA, rata="c", tengah="m")
            x += 0.45
    teks(s, 3.15, ry + rh - 0.36, W - 1.0 - 2.9, 0.3, "Sintesis konseptual, bukan persamaan statistik: satu unsur lemah "
         "menurunkan kesiapan keseluruhan.", uk=10.5, warna=TEKS3, rata="c", tengah="m")
    return s


# ================================================================== Pentahapan pembentukan
def s_pentahapan():
    s = slide(4, "Pentahapan Pembentukan Yonif TP",
              hl(("Dari 100 batalyon pada 2025 menuju ", False), ("750 batalyon pada 2029", True),
                 (", dibentuk bertahap menurut prioritas wilayah", False)),
              "Sinopsis disertasi, hlm. 4, 29–30 dan 35 (2026); TNI AD (2026)")
    # garis waktu
    tl = (("10 Agustus 2025", "Peresmian", ["6 Kodam baru", "20 Brigif TP", "100 Yonif TP"], "hijau"),
          ("Oktober 2026", "Realisasi", ["50 Brigif TP", "256 Yonif TP", "66.706 prajurit tambahan"], "biru"),
          ("Sasaran 2029", "Satu kabupaten satu batalyon", ["750 Yonif TP", "100 Brigade TP", "514 kabupaten/kota"], "merah"))
    tw = (W - 1.0 - 2 * 0.5) / 3
    for i, (tgl, jd, butir, wr) in enumerate(tl):
        x = 0.5 + i * (tw + 0.5)
        r = kotak(s, x, 2.3, tw, 0.5, isi=WARNA[wr][0], bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.3)
        gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90); bayangan(r, 0.08, 0.03, 0.3)
        teks(s, x, 2.3, tw, 0.5, [[(tgl + "  ", {"warna": EM_T}), (jd, {"warna": "FFFFFF"})]], uk=13, tebal=True, rata="c", tengah="m")
        panel(s, x, 2.86, tw, 1.3)
        bw = (tw - 0.3) / 3
        for j, b in enumerate(butir):
            v, _, l = b.partition(" ")
            xx = x + 0.15 + j * bw
            teks(s, xx, 2.98, bw, 0.55, v, uk=22, tebal=True, warna=HJ1, rata="c", tengah="m")
            teks(s, xx, 3.5, bw, 0.55, l, uk=11, warna=TEKS2, rata="c", tengah="m", spasi=0.95)
            if j < 2: emas(s, xx + bw - 0.01, 3.08, 0.02, 0.9, sudut=0, stops=KILAP)
        if i < 2: panah_emas(s, x + tw + 0.13, 3.3, w=0.24, h=0.42)
    # tiga tier
    teks(s, 0.5, 4.3, W - 1.0, 0.36, "Prioritas pembentukan", uk=15, tebal=True, warna=MRN1, tengah="m")
    tier = (("Tier 1", "Kabupaten perbatasan dan strategis", "Berbatasan langsung dengan negara lain atau kaya sumber daya "
             "strategis; urgensi keamanan langsung, siklus anggaran pertama 2025–2027.", "lucide:map-pin", "merah"),
            ("Tier 2", "Kabupaten rawan bencana dan konflik", "Riwayat bencana tinggi di jalur cincin api atau potensi "
             "gangguan keamanan nontradisional; diprioritaskan untuk kapasitas OMSP.", "circle-alert", "emas"),
            ("Tier 3", "Kabupaten interior strategis", "Berfungsi sebagai kedalaman strategis pertahanan pulau besar.",
             "lucide:mountain", "hijau"))
    cw = (W - 1.0 - 0.48) / 3
    for i, (no, jd, isi, ik, wr) in enumerate(tier):
        x = 0.5 + i * (cw + 0.24)
        y0 = kartu(s, x, 4.7, cw, 2.17, no + ": " + jd, ik=ik, warna=wr, hk=0.5, uk=13)
        teks(s, x + 0.25, y0, cw - 0.5, 4.7 + 2.17 - y0 - 0.06, isi, uk=12, warna=TEKS2, tengah="m", spasi=1.0)
    return s


# ================================================================== Keterbatasan penelitian
def s_keterbatasan():
    s = slide(4, "Keterbatasan Penelitian",
              hl(("Kontribusi tiap dimensi ", False), ("belum dapat ditetapkan", True),
                 (" karena estimasi model orde kedua belum dilakukan", False)),
              "Sinopsis disertasi, hlm. 38 dan 41–42 (2026)")
    kb = (("lucide:users", "Data kualitatif mewakili pandangan aktor tertentu; perlu observasi lapangan di lebih banyak Yonif TP."),
          ("lucide:shield-check", "Data regulasi internal, alutsista, logistik, dan kesiapan operasional terbatas aksesnya karena sensitif."),
          ("lucide:user-check", "Hasil persepsi dan dukungan belum sepenuhnya menggambarkan kesiapan teknis-operasional."),
          ("lucide:layers", "Estimasi model orde kedua belum dilakukan; kontribusi relatif tiap dimensi belum diketahui."),
          ("lucide:scale", "Analisis rasio personel dan penangkalan bersifat konseptual dan bergantung asumsi skenario."))
    lj = (("Estimasi model hierarkis orde kedua dengan pendekatan dua tahap.", "lucide:layers"),
          ("Uji ulang butir Q5, Q9, Q15, Q25, dan Q43.", "lucide:list-checks"),
          ("Konstruk khusus: adaptasi wilayah, interoperabilitas, komunikasi publik, respons bencana, ancaman hibrida.", "lucide:target"),
          ("Analisis multikelompok menurut pulau, tipologi wilayah, pangkat, jabatan, dan masa tugas.", "lucide:globe"),
          ("Penelitian longitudinal dan uji pada Yonif TP serta wilayah lain.", "lucide:microscope"))
    for k, (x, w, jd, ik, wr, isi) in enumerate(((0.5, 6.0, "Keterbatasan", "circle-alert", "merah", [(t, i_) for i_, t in kb]),
                                                (6.74, 6.09, "Arah penelitian lanjutan", "lucide:microscope", "hijau", lj))):
        y0 = kartu(s, x, 2.3, w, 4.57, jd, ik=ik, warna=wr, hk=0.5, uk=15)
        rh = (2.3 + 4.57 - y0 - 0.1) / 5
        for i, (t, bik) in enumerate(isi):
            yy = y0 + 0.05 + i * rh
            if k == 0:
                bulat_ikon(s, bik, x + 0.22, yy + (rh - 0.46) / 2, 0.46)
            else:
                lencana_no(s, x + 0.22, yy + (rh - 0.46) / 2, i + 1, d=0.46)
            teks(s, x + 0.85, yy, w - 1.05, rh, t, uk=13, warna=TEKS2, tengah="m", spasi=1.0)
            if i < 4: pemisah(s, x + 0.22, yy + rh - 0.01, w - 0.44)
    return s


def sampul():
    HAL[0] += 1
    return sampul_1a()


URUTAN = (sampul, s_komisi, s_daftar, s_latar, s_dassein, s_rumusan, s_teori, s_kerangka, s_metode, s_profil, s_nvivo,
          s_dimensi, s_pls, s_orde, s_integrasi, s_model, s_pengembangan, s_siklus, s_pentahapan, s_arsitektur, s_asean, s_proyeksi, s_tangkal, s_hambatan, s_kesimpulan, s_terima)

# nomor halaman di dua slide warisan mengikuti urutan baru
G.kaki = lambda s, hal, gelap=True: C.kaki(s, HAL[0], gelap)

if __name__ == "__main__":
    for f in URUTAN:
        f()
    out = sys.argv[1] if len(sys.argv) > 1 else C.dasar_c.D + "/deck.pptx"
    prs.save(out)
    print(out, len(prs.slides._sldIdLst), "slide")
