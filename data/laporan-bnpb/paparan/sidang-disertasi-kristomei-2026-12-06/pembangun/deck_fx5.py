"""Revisi 22: deck_fx4 + tujuh slide sidang tertutup (gambaran penelitian dirancang ulang, fokus dan manfaat,
penelitian terdahulu, analisis data, objek penelitian, pengumpulan data, proses NVivo 15). Pemilik 7 Des 2026."""
import sys
import deck_isi as DI
_ASLI = DI.kotak_isi
import deck_t28 as R
_PATCH = DI.kotak_isi
DI.kotak_isi = _ASLI                      # slide baseline fx tetap memakai kotak_isi asli
import deck_fx4 as F4
import deck_tertutup as T
from deck_isi import *  # noqa: F401,F403


def pakai_t28(f):
    def g():
        DI.kotak_isi = _PATCH
        try:
            return f()
        finally:
            DI.kotak_isi = _ASLI
    g.__name__ = f.__name__
    return g


def s_gambaran():
    s = DI.slide(1, "Gambaran Penelitian",
                 DI.hl(("Pembentukan ", False), ("750 Yonif TP", True),
                       (" menuntut model kesiapan yang integratif, adaptif, dan berbasis bukti", False)),
                 "Sinopsis disertasi, hlm. 4 dan 35 (2026); bahan sidang tertutup (2026)")
    # baris 1: angka kunci
    kpi = (("lucide:target", "750", "Yonif TP", "sasaran pada 2029"),
           ("lucide:shield-check", "256", "Yonif TP", "terbentuk per Oktober 2026"),
           ("lucide:layers", "8", "dimensi", "kesiapan DOTMLPF-P"),
           ("lucide:users", "11.204", "responden", "survei personel, PLS-SEM"))
    kw, kg, ky, kh = 2.97, 0.15, 2.3, 1.02
    for i, (ik, v, sat, ket) in enumerate(kpi):
        x = 0.5 + i * (kw + kg)
        panel(s, x, ky, kw, kh, stops_isi=[(0, "1F5537"), (1, HJ0)])
        bulat_ikon(s, ik, x + 0.2, ky + 0.26, 0.5)
        teks(s, x + 0.85, ky + 0.08, kw - 0.95, 0.5, [[(v, {"warna": EM_T, "tebal": True}), ("  " + sat, {"uk": 12, "warna": "FFFFFF", "tebal": True})]],
             uk=26, tengah="m")
        teks(s, x + 0.85, ky + 0.56, kw - 0.95, 0.38, ket, uk=10.5, warna="E8EEE6", tengah="m", spasi=1.0)
    # baris 2 kiri: dual-mission
    y2, h2 = 3.47, 2.57
    LX, LW = 0.5, 7.25
    y0 = DI.kartu(s, LX, y2, LW, h2, "Dual-mission Yonif TP", ik="lucide:shield-check", warna="hijau", hk=0.4, uk=13)
    sw = 2.55
    for j, (jd, wr, bt) in enumerate((
            ("Combat readiness", MRN1, ("Kesiapan tempur", "Pengamanan wilayah", "Respons ancaman", "Dukungan pertahanan negara")),
            ("Developmental readiness", HJ1, ("Ketahanan pangan", "Infrastruktur sederhana", "Kesehatan lapangan", "Pemberdayaan masyarakat")))):
        x = LX + 0.15 if j == 0 else LX + LW - 0.15 - sw
        R._kotak_isi(s, x, y0 + 0.08, sw, 0.34, jd, wr, uk=11)
        for k, b in enumerate(bt):
            yy = y0 + 0.48 + k * 0.255
            DI.ikon_gbr(s, "circle-check", x + 0.05, yy + 0.03, 0.2, EM_TUA)
            teks(s, x + 0.32, yy, sw - 0.35, 0.26, b, uk=10.5, warna=TEKS2, tengah="m")
    cx = LX + LW / 2
    DI.garis_emas(s, LX + 0.15 + sw + 0.05, y0 + 0.88, cx - 0.62, y0 + 0.88, 2.0)
    DI.garis_emas(s, cx + 0.62, y0 + 0.88, LX + LW - 0.15 - sw - 0.05, y0 + 0.88, 2.0)
    lencana(s, cx, y0 + 0.88, 1.5, 1.1)
    teks(s, cx - 0.6, y0 + 0.5, 1.2, 0.9, [[("YONIF", {})], [("TP", {})]], uk=14, tebal=True, warna=EM_T, rata="c", tengah="m", spasi=0.9)
    yk = y0 + 1.66
    DI.pemisah(s, LX + 0.15, yk - 0.09, LW - 0.3)
    teks(s, LX + 0.15, yk, 1.6, 0.3, "Kompi pendukung", uk=10.5, tebal=True, warna=MRN1, tengah="m")
    komp = ("Senapan", "Pertanian", "Peternakan", "Zeni", "Kesehatan")
    pw = (LW - 0.3 - 1.65 - 4 * 0.08) / 5
    for k, t in enumerate(komp):
        R._kotak_isi(s, LX + 0.15 + 1.65 + k * (pw + 0.08), yk, pw, 0.3, t, HJ1 if k else MRN1, uk=10)
    # baris 2 kanan: alur penelitian
    RX, RW = LX + LW + 0.15, 12.33 - LW - 0.15
    y0 = DI.kartu(s, RX, y2, RW, h2, "Alur penelitian", ik="lucide:list-checks", warna="merah", hk=0.4, uk=13)
    R.butir_isi(s, RX, RW, y0 + 0.02, y2 + h2 - 0.06,
                [("Latar", "lebih dari 17.000 pulau, ancaman multidimensi, dan Sishankamrata", "i"),
                 ("Kesenjangan", "belum ada model yang memadukan dimensi tempur dan pembangunan lintas pulau besar", "i"),
                 ("Metode", "NVivo 15, lalu survei PLS-SEM, lalu integrasi Soft Systems Methodology", "i"),
                 ("Kontribusi", "model kesiapan, kerangka penilaian, dan peta jalan per wilayah", "i")],
                uk=10.5, gaya="no")
    R.pil_baris(s, 0.5, 6.15, 12.33, 0.72, "Ruang lingkup",
                ("Jawa, Sumatra, Kalimantan, Sulawesi", "Personel Yonif TP dan TNI AD", "November 2025–November 2026",
                 "Yonif TP beroperasi minimal 12 bulan"), uk=10.5, label_w=1.75)
    return s


def s_teori12():
    s = DI.slide(2, "Landasan Teori", DI.hl(("Kesiapan Yonif TP dibangun dari ", False), ("12 teori", True),
                                          (" dalam tiga tingkat: grand, middle range, dan applied theory", False)),
                 "Naskah disertasi, Bab 2 (2026); sinopsis disertasi (2026)")
    kol = (("Grand theory", "Teori umum", "merah", "lucide:landmark",
            [("Teori Pertahanan Negara", "Pertahanan sebagai sistem negara untuk menjaga kedaulatan, keutuhan wilayah, keselamatan bangsa, dan ketahanan nasional."),
             ("Teori Strategi", "Menjelaskan hubungan ends, ways, dan means dalam mencapai tujuan pertahanan negara."),
             ("Teori Pertahanan Semesta (Total Defense)", "Melibatkan seluruh warga negara, wilayah, dan sumber daya nasional secara terpadu, terarah, dan berkelanjutan.")]),
           ("Middle range theory", "Teori menengah", "hijau", "lucide:layers",
            [("Teori Pertahanan Teritorial", "Kontrol wilayah, pembinaan teritorial, dan ketahanan wilayah sebagai basis pertahanan darat."),
             ("Teori Ancaman Hibrida", "Ancaman multidimensi: militer, nonmiliter, informasi, ekonomi, siber, dan aktor proksi."),
             ("Teori Geostrategi dan Geografi Militer", "Pulau besar, ruang, medan, dan jalur logistik memengaruhi desain strategi pertahanan."),
             ("Teori Pertahanan Berlapis (Defense in Depth)", "Pertahanan berlapis dan berkedalaman melindungi pusat gravitasi nasional.")]),
           ("Applied theory", "Teori terapan", "biru", "lucide:target",
            [("Teori Kesiapan Militer (Readiness)", "Personel, latihan, materiil, logistik, kepemimpinan, dan interoperabilitas."),
             ("Capability Development Framework (DOTMLPF-P)", "Delapan dimensi pengembangan kapabilitas satuan."),
             ("Transformasi Organisasi Militer", "Perubahan doktrin, struktur, budaya, latihan, dan tata kelola."),
             ("Kompetensi SDM Militer", "Knowledge, skills, dan attitudes sebagai fondasi kesiapan."),
             ("Command and Control (C2) dan Interoperabilitas", "Koordinasi komando, informasi, serta sinergi lintas matra dan instansi.")]))
    cw, gap, Y, H = 3.95, 0.24, 2.3, 3.0
    no = 0
    for i, (jd, sub, wr, ik, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, Y, cw, H, "", warna=wr, hk=0.46)
        DI.ikon_gbr(s, ik, x + 0.2, Y + 0.13, 0.28, "E3C25E")
        teks(s, x + 0.58, Y + 0.045, cw - 0.7, 0.46, [[(jd, {"tebal": True}), (f"  ({sub})", {"uk": 10.5, "warna": "F1E6C8"})]],
             uk=14, warna="FFFFFF", tengah="m")
        tw = cw - 0.62
        y1 = Y + H - 0.06
        u = 10.0
        while True:
            need = [R.jml_baris([[(nm, True)]], tw, u + 0.5) * (u + 0.5) * 1.18 / 72 +
                    R.jml_baris([[(kt, False)]], tw, u - 0.5) * (u - 0.5) * 1.18 / 72 + 0.07 for nm, kt in butir]
            if sum(need) <= y1 - y0 - 0.04 or u <= 8: break
            u -= 0.25
        sisa = (y1 - y0 - 0.04 - sum(need)) / len(butir)
        yy = y0 + 0.02
        for j, (nm, kt) in enumerate(butir):
            no += 1
            hb = need[j] + sisa
            DI.lencana_no(s, x + 0.1, yy + (hb - 0.3) / 2, no, d=0.3)
            teks(s, x + 0.5, yy, tw, hb, [[(nm, {"tebal": True, "warna": HJ1, "uk": u + 0.5})], [(kt, {"warna": TEKS3})]],
                 uk=u - 0.5, tengah="m", spasi=1.0)
            if j < len(butir) - 1: DI.pemisah(s, x + 0.1, yy + hb - 0.01, cw - 0.2)
            yy += hb
        if i < 2: DI.panah_emas(s, x + cw + 0.01, Y + H / 2 - 0.2, w=0.22, h=0.4)
        cx = x + cw / 2
        DI.garis_emas(s, cx, Y + H, cx, Y + H + 0.12, 2.25)
    yl = Y + H + 0.12
    DI.garis_emas(s, 0.5 + cw / 2, yl, 0.5 + 2 * (cw + gap) + cw / 2, yl, 2.25)
    DI.panah_bawah(s, DI.W / 2, yl - 0.02, 0.32, 0.16)
    yp = yl + 0.17
    panel(s, 0.5, yp, DI.W - 1.0, 0.62, stops_isi=[(0, "1F5537"), (1, HJ0)])
    tb = teks(s, 0.8, yp, 2.6, 0.62, "SINTESIS TEORETIS", uk=11.5, tebal=True, warna=EM_T, tengah="m"); jarak_huruf(tb, 1.5)
    emas(s, 3.4, yp + 0.12, 0.02, 0.38, sudut=0, stops=KILAP)
    teks(s, 3.65, yp, 8.95, 0.62, "Kedua belas teori membentuk konstruksi kesiapan Yonif TP yang multidimensional, kontekstual, "
         "dan adaptif untuk mendukung strategi pertahanan pulau besar di Indonesia.", uk=11.5, warna="FFFFFF", tengah="m", spasi=1.0)
    yn = yp + 0.71
    R.pil_baris(s, 0.5, yn, DI.W - 1.0, 6.87 - yn, "Arah model",
                ("Kedaulatan dan keutuhan wilayah", "Ketahanan nasional", "Sinergi lintas matra dan instansi",
                 "Keamanan dan kesejahteraan rakyat", "Pembangunan wilayah", "Pertahanan berlapis"), uk=9, label_w=1.45)
    return s


def s_kerangka7():
    s = DI.slide(2, "Kerangka Berpikir", DI.hl(("Fenomena, teori, dimensi kesiapan, dan konteks pulau besar mengarah ke ", False),
                                             ("model pengembangan kesiapan Yonif TP", True)),
                 "Sinopsis disertasi (2026); naskah disertasi, Bab 2 (2026)")
    YT, YB = 2.3, 6.17
    # kiri: dimensi kesiapan
    y0 = DI.kartu(s, 0.5, YT, 2.95, YB - YT, "Dimensi kesiapan (8)", ik="lucide:list-checks", warna="merah", hk=0.44, uk=12.5)
    dim = ("Doktrin dan SOP", "Organisasi dan struktur", "Latihan dan kesiapan", "Materiil dan alutsista", "Kepemimpinan",
           "SDM dan personel", "Fasilitas dan infrastruktur", "Kebijakan dan institusional")
    rh = (YB - 0.06 - y0) / 8
    for i, d in enumerate(dim):
        yy = y0 + i * rh
        DI.lencana_no(s, 0.66, yy + (rh - 0.32) / 2, i + 1, d=0.32)
        teks(s, 1.08, yy, 2.25, rh, d, uk=11.5, tebal=True, warna=HJ1, tengah="m", spasi=0.95)
        if i < 7: DI.pemisah(s, 0.66, yy + rh - 0.01, 2.63)
    # kanan: fenomena empiris dan posisi Yonif TP
    RX, RW = 10.38, 2.45
    h1 = 2.02
    y0 = DI.kartu(s, RX, YT, RW, h1, "Fenomena empiris", ik="lucide:globe", warna="hijau", hk=0.4, uk=12)
    R.butir_isi(s, RX, RW, y0 + 0.01, YT + h1 - 0.05,
                ["Ancaman makin multidimensi dan banyak berlangsung di bawah ambang perang.",
                 "Pulau besar menjadi pusat demografi, ekonomi, pemerintahan, dan logistik.",
                 "Kekuatan darat menjamin kontrol, stabilisasi, dan ketahanan wilayah."], uk=9.5)
    y2 = YT + h1 + 0.1
    y0 = DI.kartu(s, RX, y2, RW, YB - y2, "Posisi Yonif TP", ik="lucide:shield-check", warna="biru", hk=0.4, uk=12)
    R.butir_isi(s, RX, RW, y0 + 0.01, YB - 0.05,
                [("Fungsi tempur", "kesiapan dan pengamanan wilayah"), ("Fungsi teritorial", "pembinaan teritorial"),
                 ("Fungsi pembangunan", "ketahanan wilayah")], uk=10, warna_j=HJ1)
    DI.panah_emas(s, 3.47, 3.95, w=0.2, h=0.4)
    DI.panah_emas(s, 10.16, 3.95, w=0.2, h=0.4, arah=-1)
    # tengah atas: landasan teoretis
    X0, X1 = 3.7, 10.13
    tw = (X1 - X0 - 0.3) / 3
    teori = (("Grand theory", "Pertahanan Negara, Strategi, Pertahanan Semesta", "merah"),
             ("Middle range theory", "Pertahanan Teritorial, Ancaman Hibrida, Geostrategi, Pertahanan Berlapis", "hijau"),
             ("Applied theory", "Kesiapan Militer, DOTMLPF-P, Transformasi Organisasi, SDM, C2", "biru"))
    for i, (sub, nm, wr) in enumerate(teori):
        x = X0 + i * (tw + 0.15)
        r = kotak(s, x, YT, tw, 0.86, isi=WARNA[wr][0]); gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90)
        bayangan(r, 0.1, 0.03, 0.3)
        emas(s, x, YT + 0.83, tw, 0.03, sudut=0, stops=KILAP_D)
        teks(s, x + 0.1, YT + 0.04, tw - 0.2, 0.26, sub, uk=11.5, tebal=True, warna=EM_T, rata="c", tengah="m")
        teks(s, x + 0.1, YT + 0.3, tw - 0.2, 0.52, nm, uk=9.5, warna="FFFFFF", rata="c", tengah="m", spasi=0.95)
        DI.garis_emas(s, x + tw / 2, YT + 0.86, x + tw / 2, YT + 0.96, 2)
    DI.garis_emas(s, X0 + tw / 2, YT + 0.96, X1 - tw / 2, YT + 0.96, 2)
    DI.panah_bawah(s, (X0 + X1) / 2, YT + 0.95, 0.32, 0.15)
    # model
    MY, MH = 3.42, 1.2
    panel(s, X0, MY, X1 - X0, MH, stops_isi=[(0, "1F5537"), (1, HJ0)])
    teks(s, X0, MY + 0.06, X1 - X0, 0.34, "Model Pengembangan Kesiapan Yonif TP", uk=14.5, tebal=True, warna=EM_T, rata="c", tengah="m")
    sifat = ("Kontekstual", "Integratif", "Adaptif", "Terukur", "Berkelanjutan", "Implementatif")
    pw = (X1 - X0 - 0.4 - 5 * 0.08) / 6
    for i, nm in enumerate(sifat):
        x = X0 + 0.2 + i * (pw + 0.08); yy = MY + 0.46
        r = kotak(s, x, yy, pw, 0.32, isi="FFFFFF", bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5); isi_alpha(r, "FFFFFF", 0.08)
        kotak(s, x, yy, pw, 0.32, garis=EM_GLP, tebal=0.75, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        teks(s, x, yy, pw, 0.32, nm, uk=9.5, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, X0 + 0.2, MY + 0.82, X1 - X0 - 0.4, 0.34,
         "Mendukung strategi pertahanan pulau besar, ketahanan wilayah, dan pertahanan nasional.",
         uk=10, warna="E8EEE6", rata="c", tengah="m")
    # arah analisis
    iy, ih = 4.72, 0.66
    rantai = (("Identifikasi", "faktor penentu kesiapan", "biru"), ("Analisis", "kesiapan aktual dan kesenjangan", "hijau"),
              ("Rumuskan", "model kesiapan Yonif TP", "emas"), ("Dampak", "dukungan strategi pertahanan", "merah"))
    rw = (X1 - X0 + 0.3) / 4
    for i, (nm, ket, wr) in enumerate(rantai):
        x = X0 + i * (rw - 0.1)
        r = kotak(s, x, iy, rw, ih, isi=WARNA[wr][0], bentuk=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
        r.adjustments[0] = 0.28
        gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90); bayangan(r, 0.1, 0.03, 0.3)
        tx = x + (0.2 if i == 0 else 0.32)
        teks(s, tx, iy + 0.05, rw - 0.6, 0.26, nm, uk=12, tebal=True, warna=EM_T if wr != "emas" else "FFFFFF", tengah="m")
        teks(s, tx, iy + 0.3, rw - 0.6, 0.34, ket, uk=8.5, warna="FFFFFF", spasi=0.92)
    # konteks pulau besar
    py = 5.48
    ph = YB - py
    panel(s, X0, py, X1 - X0, ph)
    teks(s, X0 + 0.15, py, 1.55, ph, [[("Konteks", {})], [("pulau besar", {})]], uk=11, tebal=True, warna=HJ1, tengah="m", spasi=0.95)
    emas(s, X0 + 1.65, py + 0.12, 0.02, ph - 0.24, sudut=0, stops=KILAP)
    pul = ("Sumatra", "Jawa", "Kalimantan", "Sulawesi", "Papua")
    qw = (X1 - X0 - 1.85 - 0.12 - 4 * 0.07) / 5
    for i, nm in enumerate(pul):
        R._kotak_isi(s, X0 + 1.8 + i * (qw + 0.07), py + 0.08, qw, 0.27, nm, HJ1, uk=9.5)
    teks(s, X0 + 1.8, py + 0.36, X1 - X0 - 1.92, ph - 0.38,
         "Ancaman, medan, dan logistik tiap pulau berbeda; model harus kontekstual.",
         uk=9, warna=TEKS2, tengah="m", spasi=0.95)
    DI.strip(s, 0.5, 6.25, DI.W - 1.0, 0.62, "Benang merah",
             "Kerangka berpikir menempatkan kesiapan Yonif TP sebagai penghubung strategi pertahanan pulau besar, kebutuhan "
             "operasional pertahanan wilayah, dan model kesiapan satuan yang aplikatif.", uk=11.5, label_w=2.2)
    return s


def s_metode3():
    s = DI.slide(3, "Metodologi Penelitian",
                 DI.hl(("Penelitian berjalan dalam ", False),
                       ("tiga tahap: kualitatif, kuantitatif dengan 11.204 responden, dan integrasi sistemik", True)),
                 "Naskah disertasi, Bab 3 (2026); sinopsis disertasi (2026)")
    # pita desain
    py, ph = 2.3, 0.52
    panel(s, 0.5, py, DI.W - 1.0, ph, stops_isi=[(0, "1F5537"), (1, HJ0)])
    pita = (("lucide:lightbulb", "Paradigma", "Pragmatik"), ("lucide:target", "Pendekatan", "Mixed methods"),
            ("lucide:layers", "Desain", "Sequential exploratory"), ("lucide:users", "Responden survei", "11.204"),
            ("lucide:user-check", "Kategori informan", "6"))
    pw = (DI.W - 1.0) / 5
    for i, (ik, lab, v) in enumerate(pita):
        x = 0.5 + i * pw
        if i: emas(s, x, py + 0.1, 0.02, ph - 0.2, sudut=0, stops=KILAP)
        DI.ikon_gbr(s, ik, x + 0.18, py + 0.12, 0.28, "E3C25E")
        teks(s, x + 0.55, py, pw - 0.6, ph, [[(lab, {"warna": "E8EEE6", "tebal": False, "uk": 9})], [(v, {"warna": EM_T})]],
             uk=11.5, tebal=True, tengah="m", spasi=0.9)
    # tiga tahap
    Y, H = 2.92, 2.66
    sw, sg = 3.02, 0.22
    tahap = (("Tahap I: Kualitatif", "lucide:microscope", "merah",
              [("Sifat", "eksploratif", "i"), ("Teknik", "wawancara mendalam, FGD, dan telaah dokumen", "i"), ("Sampling", "purposive", "i"),
               ("Informan", "Kemhan, Mabes TNI, TNI AD, satuan, dan pakar", "i"),
               ("Analisis", "NVivo 15, open, axial, dan selective coding", "i"),
               ("Output", "dimensi, indikator, dan model konseptual awal", "i")]),
             ("Tahap II: Kuantitatif", "lucide:clipboard-check", "hijau",
              [("Sifat", "konfirmatif", "i"), ("Instrumen", "kuesioner 45 butir dari hasil Tahap I", "i"),
               ("Responden", "11.204 personel Yonif TP", "i"), ("Analisis", "PLS-SEM", "i"),
               ("Uji", "validitas, reliabilitas, hubungan antarvariabel, dan kelayakan model", "i")]),
             ("Tahap III: Integrasi sistemik", "lucide:network", "biru",
              [("Integrasi", "hasil kualitatif dan kuantitatif", "i"), ("Pendekatan", "systems thinking", "i"),
               ("Metode", "Soft Systems Methodology (SSM)", "i"), ("Pemodelan", "Vensim", "i"),
               ("Hasil", "model akhir yang integratif, adaptif, dan implementatif", "i")]))
    for i, (jd, ik, wr, bt) in enumerate(tahap):
        x = 0.5 + i * (sw + sg)
        R.kb(s, x, Y, sw, H, jd, ik, wr, bt, uk=10, hk=0.4, ukj=11.5)
        if i < 2: DI.panah_emas(s, x + sw + 0.01, Y + H / 2 - 0.18, w=0.2, h=0.36)
    RX = 0.5 + 3 * (sw + sg) - sg + 0.15
    RW = DI.W - 0.5 - RX
    h1 = 1.29
    R.kb(s, RX, Y, RW, h1, "Unit analisis", "lucide:target", "emas",
         [("Analisis", "model kesiapan Yonif TP"), ("Observasi", "pembina dan pelaksana kesiapan")],
         uk=9.5, hk=0.32, ukj=11)
    R.kb(s, RX, Y + h1 + 0.08, RW, H - h1 - 0.08, "Tempat dan waktu", "lucide:map-pin", "emas",
         [("Lokasi", "Jawa, Sumatra, Kalimantan, Sulawesi"), ("Waktu", "November 2025–November 2026")],
         uk=9.5, hk=0.32, ukj=11)
    # alur penelitian
    iy, ih = 5.62, 0.56
    alur_ = (("Fenomena", "biru"), ("Eksplorasi kualitatif", "merah"), ("Susun instrumen", "hijau"),
             ("Survei kuantitatif", "hijau"), ("Integrasi sistemik", "biru"), ("Model kesiapan", "emas"))
    n = len(alur_)
    rw = (DI.W - 1.0 + 0.1 * (n - 1)) / n
    for i, (nm, wr) in enumerate(alur_):
        x = 0.5 + i * (rw - 0.1)
        r = kotak(s, x, iy, rw, ih, isi=WARNA[wr][0], bentuk=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
        r.adjustments[0] = 0.3
        gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90); bayangan(r, 0.1, 0.03, 0.3)
        tx = x + (0.15 if i == 0 else 0.3)
        teks(s, tx, iy, rw - 0.5, ih, [[(f"{i + 1}  ", {"warna": EM_T if wr != "emas" else "FFFFFF"}), (nm, {})]],
             uk=10.5, tebal=True, warna="FFFFFF", tengah="m", spasi=0.95)
    DI.strip(s, 0.5, 6.26, DI.W - 1.0, 0.61, "Alasan metode",
             "Mixed methods sequential exploratory menghasilkan model kesiapan Yonif TP yang valid secara empiris, kuat secara "
             "konseptual, dan relevan untuk strategi pertahanan pulau besar di Indonesia.", uk=11.5, label_w=2.2)
    return s


def s_integrasi_fusi():
    s = DI.slide(4, "Integrasi Hasil Pengolahan Data Kualitatif dan Kuantitatif",
                 DI.hl(("Kesiapan Yonif TP punya dua lapisan: ", False), ("kapabilitas internal dan adaptasi kontekstual", True)),
                 "Sinopsis disertasi, hlm. 26–27 dan 37 (2026); naskah disertasi, Bab 3 (2026)")
    Y, H = 2.3, 2.05
    sw, cw_, g = 4.0, 12.33 - 8.0 - 0.24, 0.12
    R.kb(s, 0.5, Y, sw, H, "1  Hasil kualitatif (NVivo 15)", "lucide:microscope", "hijau",
         [("Sumber", "wawancara mendalam, FGD, dan telaah dokumen", "i"),
          ("Analisis", "open, axial, dan selective coding, lalu analisis tematik", "i"),
          ("Output", "dimensi kesiapan, indikator, variabel kunci, dan model konseptual awal", "i")], uk=10.5, hk=0.4, ukj=12)
    RX = 0.5 + sw + g + cw_ + g
    R.kb(s, RX, Y, sw, H, "2  Hasil kuantitatif (PLS-SEM)", "lucide:clipboard-check", "biru",
         [("Instrumen", "kuesioner 45 butir dari hasil tahap kualitatif", "i"), ("Responden", "11.204 personel Yonif TP", "i"),
          ("Uji", "validitas, reliabilitas, arah, dan signifikansi hubungan antarvariabel", "i"),
          ("Output", "model terkonfirmasi secara empiris", "i")], uk=10.5, hk=0.4, ukj=12)
    CX0 = 0.5 + sw + g
    y0 = DI.kartu(s, CX0, Y, cw_, H, "3  Integrasi sistemik (SSM dan Vensim)", ik="lucide:network", warna="emas", hk=0.4, uk=12)
    cx, cy = CX0 + cw_ / 2, y0 + (Y + H - y0) / 2
    d = 0.95
    for (bx, by, bw, bh, nm), (x1, y1, x2, y2) in (
            ((cx - 0.85, y0 + 0.07, 1.7, 0.3, "Personel"), (cx, y0 + 0.37, cx, cy - d / 2)),
            ((cx - 0.85, Y + H - 0.4, 1.7, 0.3, "Sarana dan prasarana"), (cx, Y + H - 0.4, cx, cy + d / 2)),
            ((CX0 + 0.12, cy - 0.27, 1.05, 0.54, "Latihan dan pembinaan"), (CX0 + 1.17, cy, cx - d / 2, cy)),
            ((CX0 + cw_ - 1.17, cy - 0.27, 1.05, 0.54, "Kebijakan dan regulasi"), (CX0 + cw_ - 1.17, cy, cx + d / 2, cy))):
        DI.garis_emas(s, x1, y1, x2, y2, 1.75, panah=True)
        R._kotak_isi(s, bx, by, bw, bh, nm, HJ1, uk=9.5)
    o = kotak(s, cx - d / 2, cy - d / 2, d, d, isi=EM_GLP, bentuk=MSO_SHAPE.OVAL); gradien(o, KILAP_D, 45); bayangan(o, 0.12, 0.04, 0.4)
    i_ = kotak(s, cx - d / 2 + 0.05, cy - d / 2 + 0.05, d - 0.1, d - 0.1, isi=HJ1, bentuk=MSO_SHAPE.OVAL)
    gradien(i_, [(0, "2E6B42"), (1, HJ0)], 90)
    teks(s, cx - d / 2, cy - d / 2, d, d, [[("Kesiapan", {})], [("Yonif TP", {})]], uk=10, tebal=True, warna=EM_T, rata="c", tengah="m", spasi=0.9)
    DI.panah_emas(s, 0.5 + sw - 0.02, Y + H / 2 + 0.05, w=0.16, h=0.32)
    DI.panah_emas(s, RX - 0.14, Y + H / 2 + 0.05, w=0.16, h=0.32, arah=-1)
    # pola integrasi
    py, ph = 4.45, 0.78
    pw = (12.33 - 0.24) / 3
    pola = (("Konvergensi", "hijau", "Tema doktrin sampai kebijakan dari NVivo didukung reliabilitas dan validitas konvergen delapan konstruk."),
            ("Komplementaritas", "biru", "Survei menunjukkan korelasi kuat antarkonstruk; wawancara menjelaskan mengapa hubungan itu terjadi."),
            ("Perluasan", "merah", "Deteksi dini, ancaman hibrida, dan respons bencana muncul di wawancara, belum diukur survei."))
    for i, (jd, wr, isi) in enumerate(pola):
        x = 0.5 + i * (pw + 0.12)
        panel(s, x, py, pw, ph)
        R._kotak_isi(s, x + 0.08, py + 0.08, 1.35, ph - 0.16, jd, WARNA[wr][0], uk=10.5)
        teks(s, x + 1.53, py, pw - 1.62, ph, isi, uk=9.5, warna=TEKS2, tengah="m", spasi=0.95)
    # dua lapisan
    ly, lh = 5.33, 0.72
    lw = (12.33 - 0.24) / 2
    for i, (no, jd, isi) in enumerate((("1", "Kapabilitas internal", "delapan konstruk DOTMLPF-P: doktrin, organisasi, latihan, materiil, kepemimpinan, SDM, fasilitas, kebijakan."),
                                        ("2", "Adaptasi kontekstual", "karakter geografis, ancaman wilayah, akses logistik, hubungan dengan pemda, komunikasi sosial, penerimaan masyarakat."))):
        x = 0.5 + i * (lw + 0.24)
        panel(s, x, ly, lw, lh, stops_isi=[(0, "1F5537"), (1, HJ0)])
        DI.lencana_no(s, x + 0.18, ly + (lh - 0.42) / 2, no, d=0.42)
        teks(s, x + 0.75, ly, lw - 0.9, lh, [[("Lapisan " + no + ": " + jd + ", ", {"tebal": True, "warna": EM_T}), (isi, {})]],
             uk=10.5, warna="FFFFFF", tengah="m", spasi=0.95)
    # rumus konseptual
    ry, rh = 6.12, 0.75
    panel(s, 0.5, ry, 12.33, rh)
    teks(s, 0.7, ry, 1.9, rh, "Kesiapan Yonif TP", uk=13, tebal=True, warna=MRN1, tengah="m")
    teks(s, 2.55, ry, 0.35, rh - 0.2, "=", uk=20, tebal=True, warna=EM_TUA, rata="c", tengah="m")
    bw = (12.83 - 0.2 - 2.95 - 2 * 0.35) / 3
    x = 2.95
    for i, (tx, wr) in enumerate((("Keterpaduan kapabilitas internal", "hijau"), ("Kesesuaian konteks wilayah", "biru"),
                                  ("Efektivitas dukungan institusional", "merah"))):
        kotak_isi(s, x, ry + 0.07, bw, 0.4, tx, WARNA[wr], uk=11)
        x += bw
        if i < 2:
            teks(s, x, ry + 0.07, 0.35, 0.4, "×", uk=20, tebal=True, warna=EM_TUA, rata="c", tengah="m")
            x += 0.35
    teks(s, 2.95, ry + 0.48, 12.83 - 0.2 - 2.95, 0.24, "Sintesis konseptual, bukan persamaan statistik: satu unsur lemah "
         "menurunkan kesiapan keseluruhan.", uk=9, warna=TEKS3, rata="c", tengah="m")
    return s


def s_kesimpulan_fusi():
    s = DI.slide(5, "Kesimpulan",
                 DI.hl(("Kesiapan tiap satuan, ", True), ("bukan jumlah satuan yang terbentuk, menentukan keberhasilan Yonif TP", False)),
                 "Naskah disertasi, Bab 5 (2026); sinopsis disertasi, hlm. 39–40 (2026); bahan sidang tertutup (2026)")
    # pita: sifat kesiapan dan bukti kuantitatif
    py, ph = 2.3, 0.7
    panel(s, 0.5, py, DI.W - 1.0, ph, stops_isi=[(0, "1F5537"), (1, HJ0)])
    tb = teks(s, 0.72, py, 1.5, ph, [[("SIFAT", {})], [("KESIAPAN", {})]], uk=10.5, tebal=True, warna=EM_T, tengah="m", spasi=0.95)
    jarak_huruf(tb, 1)
    for i, nm in enumerate(("Multidimensi", "Sistemik", "Kontekstual")):
        x = 2.15 + i * 1.32
        r = kotak(s, x, py + 0.18, 1.22, 0.34, isi="FFFFFF", bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5); isi_alpha(r, "FFFFFF", 0.08)
        kotak(s, x, py + 0.18, 1.22, 0.34, garis=EM_GLP, tebal=0.75, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        teks(s, x, py + 0.18, 1.22, 0.34, nm, uk=10.5, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    emas(s, 6.2, py + 0.12, 0.02, ph - 0.24, sudut=0, stops=KILAP)
    bukti = (("0,9773", "Cronbach's alpha 45 butir"), ("0,9849", "KMO, Bartlett p < 0,001"),
             ("0,6254–0,7046", "AVE delapan konstruk"), ("HTMT > 0,85", "dasar orde kedua"))
    bw = (DI.W - 0.5 - 6.35) / 4
    for i, (v, k) in enumerate(bukti):
        x = 6.35 + i * bw
        teks(s, x, py + 0.04, bw - 0.05, 0.36, v, uk=13, tebal=True, warna=EM_T, rata="c", tengah="m")
        teks(s, x, py + 0.38, bw - 0.05, 0.28, k, uk=8.5, warna="E8EEE6", rata="c", tengah="m")
    # tiga jawaban rumusan masalah
    Y, YB = 3.12, 6.0
    kol = R.kolom(3, gap=0.22)
    isi = (("1  Faktor kritis kesiapan", "lucide:list-checks", "merah",
            [("Delapan dimensi internal", "doktrin dan SOP, organisasi dan struktur, latihan dan kesiapan, materiil dan alutsista, "
                                          "kepemimpinan, SDM dan personel, fasilitas dan infrastruktur, kebijakan dan institusional"),
             ("Satu lapisan adaptasi kewilayahan", "karakter wilayah, deteksi dini dan stabilitas sosial, respons bencana, "
                                                    "koordinasi lintas sektor, komunikasi sosial"),
             ("Satu rantai kapabilitas", "doktrin membentuk organisasi, organisasi menentukan personel, personel membutuhkan "
                                          "latihan dan kepemimpinan, latihan membutuhkan materiil dan fasilitas")]),
           ("2  Model pengembangan kesiapan", "lucide:target", "hijau",
            [("Dua komponen", "kapabilitas internal delapan dimensi dan adaptasi konteks wilayah dalam satu kerangka evaluasi"),
             ("Lima karakter", "integratif, kontekstual, adaptif, terukur, dan berkelanjutan; standar nasional dengan kalibrasi wilayah"),
             ("Siklus model", "pemetaan wilayah, kondisi aktual, analisis kesenjangan, pembinaan, evaluasi, dan perbaikan"),
             ("Posisi satuan", "satuan tempur yang diperkuat kemampuan teritorial dan pembangunan")]),
           ("3  Hambatan dan strategi mitigasi", "lucide:triangle-alert", "biru",
            [("Enam hambatan", "struktural, kapabilitas, geografis dan logistik, sosial, kelembagaan, operasional"),
             ("Empat orientasi mitigasi", "antisipatif, koordinatif, adaptif, dan evaluatif"),
             ("Langkah bertahap", "audit kesiapan dan peta kesenjangan, lalu harmonisasi doktrin, latihan terpadu, dan standar nasional"),
             ("Prinsip", "mitigasi masuk desain model sejak awal, bukan tindakan korektif")]))
    for (x, w), (jd, ik, wr, bt) in zip(kol, isi):
        R.kb(s, x, Y, w, YB - Y, jd, ik, wr, bt, uk=10.5, gaya=None, hk=0.42, ukj=12.5, tambah=20)
    DI.strip(s, 0.5, 6.08, DI.W - 1.0, 0.79, "Inti kesimpulan",
             "Yonif TP yang siap mengubah sumber daya menjadi kapabilitas pertahanan wilayah yang relevan, berkelanjutan, "
             "dan dapat dipertanggungjawabkan.", uk=13, label_w=2.3)
    return s


def s_saran_fusi():
    s = DI.slide(5, "Saran", DI.hl(("Saran mengarah ke ", False), ("kebijakan nasional, pelaksanaan di wilayah, serta pendidikan dan penelitian", True),
                                  (", dengan peta jalan bertahap", False)),
                 "Naskah disertasi, Bab 5.2 (2026); sinopsis disertasi, hlm. 40–42 (2026); bahan sidang tertutup (2026)")
    Y, YB = 2.3, 5.42
    kol = R.kolom(3, gap=0.22)
    isi = (("A  Kebijakan nasional", "lucide:landmark", "merah",
            [("Kementerian Pertahanan", "menempatkan Yonif TP dalam desain pembangunan kekuatan darat, bukan sekadar penambahan satuan; "
                                        "menetapkan kedudukan, lingkup fungsi, batas kewenangan, dan indikator; menganggarkan siklus hidup kapabilitas"),
             ("Mabes TNI dan TNI AD", "menyusun standar kesiapan delapan dimensi dua tingkat (minimum dan khusus tipologi wilayah), "
                                      "doktrin dan SOP terpadu, latihan terpadu dengan after action review, serta manajemen talenta")]),
           ("B  Pelaksanaan di wilayah", "lucide:map-pin", "hijau",
            [("Komando kewilayahan dan Yonif TP", "menyusun profil kesiapan wilayah, menilai kesiapan berkala dengan instrumen "
                                                  "delapan dimensi, dan menjaga proporsi latihan tempur dan pembangunan"),
             ("Pemda dan lembaga sipil", "membangun forum koordinasi formal bersama Forkopimda, Polri, BPBD, OPD, kecamatan, dan desa; "
                                         "kewenangan pembangunan tetap pada lembaga sipil"),
             ("Akuntabilitas dan komunikasi publik", "menjalankan monev bersama atas hasil, manfaat, dan risiko; menjelaskan tujuan, "
                                                     "dasar hukum, dan batas kewenangan; memperkuat literasi digital")]),
           ("C  Pendidikan dan penelitian", "lucide:graduation-cap", "biru",
            [("Lemdik TNI dan Unhan", "mengembangkan kurikulum terpadu dan memakai model serta instrumen ini untuk latihan, "
                                      "simulasi, dan studi kasus lima pulau besar"),
             ("Penelitian selanjutnya", "menyelesaikan estimasi orde kedua dua tahap, menguji ulang Q5, Q9, Q15, Q25, dan Q43, "
                                        "menambah konstruk adaptasi wilayah dan ancaman hibrida, serta analisis multikelompok dan longitudinal"),
             ("Pengembangan teori", "kesiapan sebagai proses berkelanjutan berbasis wilayah dalam Manajemen Pertahanan")]))
    for (x, w), (jd, ik, wr, bt) in zip(kol, isi):
        R.kb(s, x, Y, w, YB - Y, jd, ik, wr, bt, uk=10.5, gaya=None, hk=0.42, ukj=12.5, tambah=20)
    # peta jalan
    ry, rh = 5.52, 1.35
    panel(s, 0.5, ry, DI.W - 1.0, rh, stops_isi=[(0, "1F5537"), (1, HJ0)])
    tb = teks(s, 0.68, ry, 1.3, rh, [[("PETA", {})], [("JALAN", {})]], uk=11.5, tebal=True, warna=EM_T, tengah="m", spasi=0.95)
    jarak_huruf(tb, 1.5)
    jk = (("Jangka pendek", "harmonisasi kebijakan dan doktrin, penilaian kesiapan delapan dimensi, profil wilayah, pemetaan sosial",
           "Kemhan, Mabes TNI, TNI AD, Kodam, Korem, Yonif TP, Pemda", "biru"),
          ("Jangka menengah", "diklat terpadu multifungsi, manajemen talenta, materiil menurut tipologi wilayah, latihan interoperabilitas",
           "TNI AD, lembaga pendidikan, Kodam, Pemda, Polri, BPBD", "hijau"),
          ("Jangka panjang", "pelembagaan evaluasi nasional, pembinaan kapabilitas siklus hidup, resiliensi logistik wilayah",
           "Kemhan, Mabes TNI, TNI AD, Pemda, K/L terkait", "emas"))
    x0 = 2.0
    cw = (DI.W - 0.5 - 0.1 - x0 + 0.2) / 3
    for i, (jd, isi_, akt, wr) in enumerate(jk):
        x = x0 + i * (cw - 0.1)
        r = kotak(s, x, ry + 0.1, cw, rh - 0.2, isi=WARNA[wr][0], bentuk=MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON)
        r.adjustments[0] = 0.18
        gradien(r, [(0, WARNA[wr][0]), (1, WARNA[wr][1])], 90); bayangan(r, 0.1, 0.03, 0.3)
        tx = x + (0.15 if i == 0 else 0.32)
        teks(s, tx, ry + 0.14, cw - 0.6, rh - 0.28,
             [[(jd, {"tebal": True, "uk": 11.5, "warna": EM_T if wr != "emas" else "FFFFFF"})], [(isi_, {})],
              [("Aktor: ", {"tebal": True, "warna": "F1E6C8"}), (akt, {"warna": "F1E6C8"})]],
             uk=9, warna="FFFFFF", tengah="m", spasi=0.95)
    return s


F = {f.__name__: f for f in F4.URUTAN}
DI.BAB_ISI = (("Pendahuluan", "Latar belakang, gambaran penelitian, das sein dan das sollen, novelty, fokus, rumusan masalah, tujuan, manfaat", "4–7"),
              ("Landasan Teori", "Grand, middle, dan applied theory; penelitian terdahulu; kerangka berpikir", "8–10"),
              ("Metodologi", "Pendekatan dan desain, populasi dan sampel, teknik pengumpulan data; analisis data", "11–12"),
              ("Hasil Penelitian", "Objek dan data, NVivo, PLS-SEM, integrasi, temuan, model, pentahapan, rasio personel, hambatan, kolaborasi", "13–34"),
              ("Kesimpulan dan Saran", "Kesimpulan penelitian; saran untuk kebijakan nasional, pelaksanaan di wilayah, pendidikan dan penelitian", "35–36"))
U = []
for f in F4.URUTAN:
    n = f.__name__
    if n == "s_dassein3":
        U += [s_gambaran, f, pakai_t28(R.t06_fokus)]
    elif n == "s_integrasi":
        U.append(s_integrasi_fusi)
    elif n == "s_kesimpulan2":
        U.append(s_kesimpulan_fusi)
    elif n == "s_saran":
        U.append(s_saran_fusi)
    elif n == "s_teori":
        U.append(s_teori12)
    elif n == "s_kerangka":
        U += [pakai_t28(R.t09_terdahulu), s_kerangka7]
    elif n == "s_metode":
        U += [s_metode3, pakai_t28(R.t13_analisis)]
    elif n == "s_profil":
        U += [pakai_t28(R.t15_objek), pakai_t28(R.t16_kumpul), f, pakai_t28(R.t17_nvivo)]
    elif n == "s_rumusan":
        pass                      # pemilik 7 Des: rumusan dan tujuan cukup di slide Fokus
    else:
        U.append(f)
URUTAN = tuple(U)

if __name__ == "__main__":
    DI.HAL[0] = 0
    for f in URUTAN: f()
    DI.prs.save(sys.argv[1]); print(sys.argv[1], len(DI.prs.slides._sldIdLst), "slide")
