"""Deck sidang terbuka disusun ulang mengikuti urutan PPT sidang tertutup (arahan tim 7 Des 2026):
Bab 1 Pendahuluan lalu sub, Bab 2 Tinjauan Pustaka lalu sub, novelty konseptual dan praktis, landasan teori,
Bab 4 dibagi Hasil dan Pembahasan (urutan tertutup hal. 18 ke bawah), kesimpulan dan saran beda halaman.
Gaya Gading Komando, tanpa KRIS. Angka hanya dari sinopsis 05122026 dan naskah 7122026."""
import sys
from deck_isi import *  # noqa: F401,F403
import deck_isi as DI
import slide_4913c as K

DI.HAL[0] = 0
SUB = [None]          # label kedua di kepala Bab 4: "Hasil" atau "Pembahasan"
_kepala_asli = G.kepala_gk


def kepala_sub(s, gaya_tab, kicker, runs, aktif=3, hl=EM_T):
    _kepala_asli(s, gaya_tab, kicker, runs, aktif=aktif, hl=hl)
    if aktif == 3 and SUB[0]:
        # pil kedua di bawah kepala, kanan atas garis emas
        lw = len(SUB[0]) * 0.1 + 0.45
        r = kotak(s, W - 0.6 - lw, 2.06, lw, 0.18, isi=MRN1)
        gradien(r, [(0, MRN2), (1, MRN0)], 90)
        tb = teks(s, W - 0.6 - lw, 2.04, lw, 0.22, SUB[0].upper(), uk=9, tebal=True, warna=EM_T, rata="c", tengah="m")
        jarak_huruf(tb, 1.2)


G.kepala_gk = kepala_sub


# ------------------------------------------------------------------ pembatas bab (gaya sampul)
def s_bab(n, judul, subs):
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.42))
    DI.HAL[0] += 1
    MW = 11.8; MX = (W - MW) / 2
    gambar(s, IMG + "peta-h2.png", MX, 1.55, w=MW)
    tirai(s, 0, 0, W, H, HJ0, 0.66)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    gambar(s, IMG + "logo-unhan.png", 0.72, 0.62, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.72, 0.62, w=1.0, h=1.0)
    cahaya(s, W / 2, 0.95, 5.2, 1.7, alpha=0.32)
    bintang_bersayap(s, W / 2, 0.9, w=3.7)
    tb = teks(s, 2.5, 1.62, W - 5, 0.7, f"BAB {n}", uk=34, tebal=True, warna=EM_T, rata="c", tengah="m")
    jarak_huruf(tb, 6)
    laurel(s, 2.6, 3.0, 1.2, 206, 334, n=8, L=0.34, w=0.13)
    laurel(s, W - 2.6, 3.0, 1.2, 154, 26, n=8, L=0.34, w=0.13)
    teks(s, 2.3, 2.3, W - 4.6, 1.3, judul.upper(), uk=46, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=0.95)
    pembatas(s, W / 2, 3.95, lebar=6.8)
    # deretan sub-bagian
    y, h = 5.35, 0.9
    n_ = len(subs)
    x0, x1 = 1.0, W - 1.0
    lw = (x1 - x0) / n_
    panel(s, x0, y, x1 - x0, h, stops_isi=[(0, "1F5537"), (1, HJ0)])
    for i, (ik, lb) in enumerate(subs):
        x = x0 + i * lw
        if i:
            emas(s, x, y + 0.18, 0.02, h - 0.36, sudut=0, stops=KILAP)
        DI.bulat_ikon(s, ik, x + 0.25, y + (h - 0.5) / 2, 0.5)
        teks(s, x + 0.85, y, lw - 0.95, h, lb, uk=14, tebal=True, warna="FFFFFF", tengah="m", spasi=1.0)
    emas(s, 0.6, 7.0, 12.13, 0.025, sudut=0, stops=KILAP_D)
    pil_emas(s, 12.73 - 0.55, 7.07, 0.55, 0.32, str(DI.HAL[0]), uk=11)
    return s


# ------------------------------------------------------------------ daftar isi
DI.BAB_ISI = (("Pendahuluan", "Latar belakang; das sein, das sollen, dan novelty; novelty konseptual dan praktis; rumusan masalah dan tujuan", "5–8"),
              ("Tinjauan Pustaka", "Landasan teori: grand, middle, dan applied theory; kerangka berpikir", "10–11"),
              ("Metodologi Penelitian", "Desain mixed methods, populasi dan sampel, teknik pengumpulan dan analisis data", "13"),
              ("Hasil dan Pembahasan", "Hasil NVivo dan PLS-SEM, integrasi, interpretasi; pembahasan model, kolaborasi, rasio personel, penangkalan, hambatan", "15–33"),
              ("Kesimpulan dan Saran", "Kesimpulan penelitian; saran untuk kebijakan nasional, pelaksanaan di wilayah, pendidikan dan penelitian", "35–36"))


# ------------------------------------------------------------------ Bab 1
def s_dassein3():
    s = DI.slide(1, "Das Sein, Das Sollen, dan Novelty Penelitian",
                 DI.hl(("Kesiapan Yonif TP belum optimal, sehingga penelitian ini menawarkan ", False),
                       ("model kesiapan yang kontekstual dan adaptif", True)),
                 "Sinopsis disertasi (2026); bahan sidang tertutup (2026)")
    kol = (("Das sein", "Kondisi faktual saat ini", "merah", "lucide:microscope",
            [(None, "Indonesia sebagai negara kepulauan menghadapi ancaman yang makin kompleks: militer, nonmiliter, "
                    "hibrida, dan gray zone threats."),
             (None, "TNI AD merancang Yonif TP sebagai satuan tempur, teritorial, dan pembangunan, namun kesiapan "
                    "aktualnya belum optimal."),
             (None, "Kesenjangan masih ada pada doktrin dan regulasi, struktur organisasi, SDM, alutsista dan sarana "
                    "prasarana, pembinaan dan latihan, serta interoperabilitas."),
             (None, "Karakter ancaman dan kondisi operasional di Sumatra, Kalimantan, Sulawesi, Papua, dan Jawa "
                    "berbeda-beda, sehingga pendekatan kesiapan yang seragam berisiko kurang efektif.")]),
           ("Das sollen", "Kondisi ideal yang diharapkan", "hijau", "lucide:target",
            [(None, "Yonif TP membutuhkan model pengembangan kesiapan yang kontekstual, adaptif, terukur, dan aplikatif "
                    "untuk mendukung strategi pertahanan pulau besar."),
             (None, "Model kesiapan mengintegrasikan fungsi tempur, teritorial, dan pembangunan sesuai dinamika ancaman "
                    "dan karakteristik wilayah."),
             (None, "Pembinaan kesiapan mencakup doktrin, organisasi, SDM, alutsista, sarana prasarana, pola pembinaan "
                    "dan latihan, serta interoperabilitas lintas sektor."),
             (None, "Model ini menjadi rujukan pembinaan satuan TNI AD dan instrumen kebijakan pertahanan wilayah "
                    "berbasis pertahanan semesta.")]),
           ("Novelty penelitian", "Kebaruan utama disertasi", "emas", "lucide:lightbulb",
            [("A  Novelty konseptual", "Penelitian ini merumuskan model pengembangan kesiapan Yonif TP berbasis strategi "
                                       "pertahanan pulau besar, dengan mempertimbangkan karakter ancaman dan konteks wilayah."),
             ("B  Novelty metodologis", "Penelitian ini memakai mixed methods sequential exploratory untuk memadukan "
                                        "temuan kualitatif dan kuantitatif dalam pengembangan model kesiapan satuan."),
             ("C  Novelty praktis", "Model ini menjadi policy tool dan acuan pembinaan Yonif TP yang adaptif, integratif, "
                                    "dan implementatif bagi TNI AD serta pemangku kepentingan pertahanan.")]))
    gap = 0.3
    cw = (W - 1.0 - 2 * gap) / 3
    ch = 3.97
    for i, (jd, sub, wr, ik, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, 2.3, cw, ch, "", warna=wr, hk=0.66)
        DI.ikon_gbr(s, ik, x + 0.2, 2.47, 0.34, "E3C25E")
        teks(s, x + 0.65, 2.37, cw - 0.75, 0.33, jd, uk=16, tebal=True, warna="FFFFFF", tengah="m")
        teks(s, x + 0.65, 2.68, cw - 0.75, 0.26, sub, uk=11, warna="F1E6C8", tengah="m")
        yy = y0 + 0.02
        bobot = [len(b) + (40 if a else 25) for a, b in butir]
        tot = sum(bobot)
        for j, (a, b) in enumerate(butir):
            hb = (2.3 + ch - y0 - 0.06) * bobot[j] / tot
            if a:
                teks(s, x + 0.2, yy, cw - 0.4, hb, [[(a, {"tebal": True, "warna": MRN1})], [(b, {})]], uk=10.5,
                     warna=TEKS2, tengah="m", spasi=1.0)
            else:
                DI.lencana_no(s, x + 0.17, yy + (hb - 0.3) / 2, j + 1, d=0.3)
                teks(s, x + 0.55, yy, cw - 0.68, hb, b, uk=10.5, warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.17, yy + hb - 0.01, cw - 0.34)
            yy += hb
        if i < 2:
            DI.panah_emas(s, x + cw + 0.04, 4.1, w=0.22, h=0.38)
    DI.strip(s, 0.5, 6.37, W - 1.0, 0.5, "Benang merah",
             "Model yang kontekstual, adaptif, dan implementatif menjembatani kondisi faktual dan kondisi ideal Yonif TP.",
             uk=12, label_w=2.2)
    return s


def s_novelty():
    s = DI.slide(1, "Novelty Penelitian",
                 DI.hl(("Kebaruan penelitian hadir di dua sisi: ", False), ("konseptual dan praktis", True)),
                 "Sinopsis disertasi, hlm. 6 (2026); naskah disertasi, hlm. 87 (2026)")
    kol = (("Novelty konseptual", "lucide:lightbulb", "emas",
            ["Model kesiapan Yonif TP menyatukan delapan dimensi dalam kerangka hierarkis: delapan konstruk orde pertama "
             "membentuk kesiapan sebagai konstruk orde kedua.",
             "Penelitian ini menyusun model berdasarkan dimensi readiness dan capability development (DOTMLPF-P).",
             "Model menempatkan Yonif TP dalam arsitektur strategi pertahanan pulau besar lewat pertahanan teritorial dan "
             "pertahanan berlapis, serta menyesuaikannya dengan ancaman hibrida dan kebutuhan OMSP."]),
           ("Novelty praktis", "lucide:shield-check", "hijau",
            ["Model menjadi alat kebijakan dan acuan pembinaan Yonif TP bagi TNI AD serta pemangku kepentingan pertahanan.",
             "Model memberi standar dasar nasional dengan ruang kalibrasi menurut wilayah; penilaiannya menunjukkan dimensi "
             "kuat, dimensi lemah, dan intervensi yang dibutuhkan.",
             "Instrumen 45 butir dan delapan dimensi siap dipakai untuk penilaian kesiapan berkala, latihan, dan simulasi "
             "di lembaga pendidikan."]))
    gap = 0.3
    cw = (W - 1.0 - gap) / 2
    ch = 3.62
    for i, (jd, ik, wr, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, 2.3, cw, ch, jd, ik=ik, warna=wr, hk=0.52, uk=16)
        hb = (2.3 + ch - y0 - 0.08) / len(butir)
        for j, b in enumerate(butir):
            yy = y0 + 0.02 + j * hb
            DI.lencana_no(s, x + 0.25, yy + (hb - 0.46) / 2, j + 1, d=0.46)
            teks(s, x + 0.9, yy, cw - 1.1, hb, b, uk=13, warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.25, yy + hb - 0.01, cw - 0.5)
    DI.strip(s, 0.5, 6.07, W - 1.0, 0.8, "Dasar empiris",
             "Mixed methods sequential exploratory: NVivo 15, survei 11.204 responden dengan PLS-SEM, dan integrasi "
             "Soft Systems Methodology.", uk=13.5, label_w=2.6)
    return s


# ------------------------------------------------------------------ Bab 4 Hasil
def s_pohon():
    s = DI.slide(4, "Peta Tema NVivo 15",
                 DI.hl(("Analisis NVivo menghasilkan ", False), ("tiga cabang tema", True),
                       (": faktor kritis, model integratif, dan hambatan implementasi", False)),
                 "Naskah disertasi, hasil pengolahan NVivo 15, Bab 4 (2026)")
    # akar
    rw, rh = 7.2, 0.62
    rx = (W - rw) / 2
    r = kotak(s, rx, 2.3, rw, rh, isi=HJ1, bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4)
    gradien(r, [(0, "1F5537"), (1, HJ0)], 90); bayangan(r, 0.1, 0.03, 0.35)
    teks(s, rx, 2.3, rw, rh, "Model Kesiapan Yonif TP dalam Strategi Pertahanan Pulau Besar Indonesia", uk=14,
         tebal=True, warna=EM_T, rata="c", tengah="m")
    cab = (("Faktor kritis penentu kesiapan", "merah",
            ("Koordinasi lintas sektor", "Pemahaman karakter wilayah", "Komunikasi sosial dan penerimaan masyarakat",
             "Respons bencana dan darurat", "Deteksi dini dan stabilitas sosial")),
           ("Model integratif kesiapan", "hijau",
            ("Model berbasis kebutuhan wilayah", "Model berbasis data daerah", "Model sinergi Forkopimda dan OPD",
             "Model berbasis partisipasi masyarakat", "Model respons cepat dan berkelanjutan")),
           ("Hambatan implementasi kesiapan", "biru",
            ("Kerentanan geografis dan bencana", "Keterbatasan akses dan logistik", "Potensi konflik sosial dan lahan",
             "Risiko tumpang tindih peran", "Mitigasi koordinatif dan evaluatif")))
    gap = 0.3
    cw = (W - 1.0 - 2 * gap) / 3
    by = 3.27
    garis_emas(s, W / 2, 2.3 + rh, W / 2, by - 0.17, 2.25)
    garis_emas(s, 0.5 + cw / 2, by - 0.17, 0.5 + 2 * (cw + gap) + cw / 2, by - 0.17, 2.25)
    for i, (jd, wr, daun) in enumerate(cab):
        x = 0.5 + i * (cw + gap)
        garis_emas(s, x + cw / 2, by - 0.17, x + cw / 2, by, 2.25)
        y0 = DI.kartu(s, x, by, cw, 6.87 - by, jd, warna=wr, hk=0.5, uk=14)
        hb = (6.87 - y0 - 0.06) / len(daun)
        for j, t in enumerate(daun):
            yy = y0 + 0.02 + j * hb
            DI.lencana_no(s, x + 0.22, yy + (hb - 0.4) / 2, j + 1, d=0.4)
            teks(s, x + 0.8, yy, cw - 0.95, hb, t, uk=13, warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(daun) - 1:
                DI.pemisah(s, x + 0.22, yy + hb - 0.01, cw - 0.44)
    return s


def s_interpretasi():
    s = DI.slide(4, "Interpretasi Data",
                 DI.hl(("Kesiapan Yonif TP merupakan ", False), ("sistem multidimensi", True),
                       (" yang menuntut pembinaan kontekstual dan adaptif", False)),
                 "Sinopsis disertasi, hlm. 26–27 dan 37 (2026)")
    kol = (("Data kualitatif", "lucide:microscope", "merah",
            ["Wawancara, FGD, dan telaah dokumen menunjukkan ancaman di pulau besar bersifat multidimensi dan kontekstual.",
             "Informan memandang kesiapan secara utuh: personel, latihan, materiil, logistik, doktrin, kendali, dan interoperabilitas.",
             "Satuan membutuhkan model kesiapan yang menyesuaikan karakter wilayah."]),
           ("Data kuantitatif", "lucide:list-checks", "biru",
            ["Delapan konstruk memenuhi reliabilitas dan validitas konvergen.",
             "HTMT 0,88 sampai 0,98 menunjukkan kedelapan dimensi bekerja sebagai satu sistem.",
             "Model orde kedua menjadi dasar pengukuran kesiapan yang terstruktur."]),
           ("Integrasi temuan", "lucide:layers", "hijau",
            ["Kedua data menegaskan kesiapan Yonif TP harus integratif, adaptif, dan implementatif.",
             "Yonif TP menjalankan misi ganda: fungsi tempur, teritorial, dan pembangunan.",
             "Kesiapan tidak seragam; pembinaan menyesuaikan konteks tiap pulau besar."]),
           ("Makna strategis", "lucide:target", "emas",
            ["Model memperkuat strategi pertahanan pulau besar.",
             "Model mendukung pengendalian wilayah, stabilisasi keamanan, perlindungan objek strategis, dan ketahanan wilayah.",
             "Temuan menjadi dasar perumusan model pengembangan kesiapan."]))
    gap = 0.2
    cw = (W - 1.0 - 3 * gap) / 4
    ch = 3.62
    for i, (jd, ik, wr, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, 2.3, cw, ch, jd, ik=ik, warna=wr, hk=0.48, uk=13.5)
        hb = (2.3 + ch - y0 - 0.06) / len(butir)
        for j, b in enumerate(butir):
            yy = y0 + 0.02 + j * hb
            DI.ikon_gbr(s, "circle-check", x + 0.15, yy + 0.1, 0.24, EM_TUA)
            teks(s, x + 0.47, yy + 0.04, cw - 0.58, hb - 0.06, b, uk=11.5, warna=TEKS2, spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.15, yy + hb - 0.01, cw - 0.3)
    DI.strip(s, 0.5, 6.07, W - 1.0, 0.8, "Benang merah",
             "Temuan kualitatif, konfirmasi kuantitatif, dan integrasi sistemik bermuara pada satu model kesiapan Yonif TP.",
             uk=13.5, label_w=2.6)
    return s


# ------------------------------------------------------------------ Bab 4 Pembahasan
def s_pembahasan():
    s = DI.slide(4, "Temuan dan Implikasi",
                 DI.hl(("Kesiapan Yonif TP menuntut model yang ", False),
                       ("integratif, kontekstual, adaptif, dan berkelanjutan", True)),
                 "Sinopsis disertasi, hlm. 37–41 (2026); naskah disertasi, Bab 4 (2026)")
    # kiri: ringkasan temuan
    lw = 5.6
    y0 = DI.kartu(s, 0.5, 2.3, lw, 3.72, "Ringkasan temuan utama", ik="lucide:target", warna="merah", hk=0.46, uk=14)
    tem = (("Kesiapan operasional", "bervariasi antarsatuan dan antarwilayah."),
           ("Faktor penentu", "delapan dimensi internal ditambah adaptasi kewilayahan; tidak ada satu dimensi yang paling dominan."),
           ("Model integratif", "kapabilitas internal, kesesuaian konteks wilayah, dan dukungan institusional."),
           ("Konteks pulau besar", "karakter geografis, sosial, dan ancaman menuntut pendekatan adaptif."),
           ("Kebutuhan implementasi", "peta jalan, penguatan kelembagaan, dan sinergi lintas sektor."))
    hb = (2.3 + 3.72 - y0 - 0.06) / len(tem)
    for j, (jd, isi) in enumerate(tem):
        yy = y0 + 0.02 + j * hb
        DI.lencana_no(s, 0.7, yy + (hb - 0.36) / 2, j + 1, d=0.36)
        teks(s, 1.18, yy, lw - 0.85, hb, [[(jd + ": ", {"tebal": True, "warna": MRN1}), (isi, {})]], uk=11.5,
             warna=TEKS2, tengah="m", spasi=1.0)
        if j < len(tem) - 1:
            DI.pemisah(s, 0.7, yy + hb - 0.01, lw - 0.4)
    # kanan: dua kartu implikasi
    rx = 0.5 + lw + 0.2
    rw = (W - 0.5 - rx - 0.2) / 2
    imp = (("Implikasi teoretis", "lucide:book-open", "biru",
            ("Memperluas teori kesiapan militer dengan konteks strategis pulau besar.",
             "Menegaskan peran sumber daya internal dan kapabilitas organisasi.",
             "Memperkuat teori sistem terbuka: lingkungan eksternal memengaruhi organisasi militer.",
             "Menyumbang model kesiapan dari integrasi data kualitatif dan kuantitatif.")),
           ("Implikasi praktis", "lucide:shield-check", "hijau",
            ("Latihan berkelanjutan, kualitas dan kuantitas.",
             "Rekrutmen, pendidikan, dan pelatihan personel.",
             "Sistem logistik dan infrastruktur pendukung.",
             "Doktrin yang mengikuti dinamika ancaman dan teknologi.",
             "Sinergi TNI, Pemda, K/L, dan masyarakat.")))
    for i, (jd, ik, wr, butir) in enumerate(imp):
        x = rx + i * (rw + 0.2)
        y1 = DI.kartu(s, x, 2.3, rw, 3.72, jd, ik=ik, warna=wr, hk=0.46, uk=14)
        hb = (2.3 + 3.72 - y1 - 0.06) / len(butir)
        for j, b in enumerate(butir):
            yy = y1 + 0.02 + j * hb
            DI.ikon_gbr(s, "circle-check", x + 0.15, yy + (hb - 0.24) / 2, 0.24, EM_TUA)
            teks(s, x + 0.47, yy, rw - 0.58, hb, b, uk=11.5, warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.15, yy + hb - 0.01, rw - 0.3)
    # bawah: keberlanjutan model
    sy, sh = 6.17, 0.7
    panel(s, 0.5, sy, W - 1.0, sh)
    lb = kotak(s, 0.545, sy + 0.045, 2.2, sh - 0.09, isi=MRN1)
    gradien(lb, [(0, MRN2), (1, MRN0)], 90)
    tb = teks(s, 0.545, sy + 0.045, 2.2, sh - 0.09, [[("KEBERLANJUTAN", {})], [("MODEL", {})]], uk=11, tebal=True,
              warna=EM_T, rata="c", tengah="m", spasi=1.0)
    jarak_huruf(tb, 1)
    kb = (("lucide:list-checks", "Monitoring dan evaluasi"), ("lucide:users", "Kapasitas SDM"),
          ("lucide:lightbulb", "Inovasi teknologi"), ("lucide:network", "Kolaborasi lintas sektor"),
          ("lucide:landmark", "Kebijakan dan anggaran"))
    x0 = 0.545 + 2.2
    cw = (W - 0.545 - x0) / len(kb)
    for i, (ik, t) in enumerate(kb):
        x = x0 + i * cw
        if i:
            emas(s, x, sy + 0.14, 0.015, sh - 0.28, sudut=0, stops=KILAP_D)
        DI.bulat_ikon(s, ik, x + 0.12, sy + (sh - 0.4) / 2, 0.4)
        teks(s, x + 0.58, sy, cw - 0.62, sh, t, uk=11.5, tebal=True, warna=HJ1, tengah="m", spasi=1.0)
    return s


# ------------------------------------------------------------------ Bab 5
def s_kesimpulan2():
    s = DI.slide(5, "Kesimpulan", DI.hl(("Kualitas kesiapan lebih penting daripada ", False), ("sekadar jumlah satuan", True)),
                 "Sinopsis disertasi, hlm. 39–40 (2026)")
    kol = (("Faktor kritis kesiapan", "lucide:list-checks", "merah",
            ["Delapan dimensi internal yang saling berhubungan: doktrin dan SOP, organisasi dan struktur, latihan dan "
             "kesiapan, materiil dan alutsista, kepemimpinan, SDM dan personel, fasilitas dan infrastruktur, serta "
             "kebijakan dan institusional.",
             "Satu lapisan adaptasi kewilayahan melengkapi delapan dimensi.",
             "Kesiapan lahir dari satu rantai kapabilitas: satu dimensi lemah membatasi dimensi lain."]),
           ("Model pengembangan kesiapan", "lucide:target", "hijau",
            ["Model bersifat hierarkis, integratif, kontekstual, adaptif, terukur, dan berkelanjutan.",
             "Delapan dimensi orde pertama membentuk kesiapan sebagai konstruk orde kedua.",
             "Model memberi standar dasar nasional dengan ruang kalibrasi menurut wilayah, dan evaluasinya berjalan "
             "sebagai siklus manajemen."]),
           ("Hambatan dan strategi mitigasi", "lucide:triangle-alert", "biru",
            ["Hambatan bersifat struktural, kapabilitas, geografis dan logistik, sosial, kelembagaan, dan operasional.",
             "Mitigasi berjalan lewat empat orientasi: antisipatif, koordinatif, adaptif, dan evaluatif.",
             "Strategi mitigasi menjadi bagian desain model sejak awal, bukan tindakan korektif."]))
    gap = 0.3
    cw = (W - 1.0 - 2 * gap) / 3
    ch = 3.62
    for i, (jd, ik, wr, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, 2.3, cw, ch, f"{i + 1}  {jd}", ik=ik, warna=wr, hk=0.5, uk=14)
        bobot = [len(b) + 60 for b in butir]
        tot = sum(bobot)
        yy = y0 + 0.02
        for j, b in enumerate(butir):
            hb = (2.3 + ch - y0 - 0.06) * bobot[j] / tot
            DI.ikon_gbr(s, "circle-check", x + 0.17, yy + (hb - 0.26) / 2, 0.26, EM_TUA)
            teks(s, x + 0.52, yy, cw - 0.65, hb, b, uk=12, warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.17, yy + hb - 0.01, cw - 0.34)
            yy += hb
    DI.strip(s, 0.5, 6.07, W - 1.0, 0.8, None,
             "Keberhasilan Yonif TP terlihat dari kemampuan satuan mempertahankan daya tempur, menjalankan fungsi "
             "teritorial dan pembangunan secara proporsional, dan menyesuaikan diri dengan karakter tiap pulau besar.",
             uk=14)
    return s


def s_saran():
    s = DI.slide(5, "Saran", DI.hl(("Saran mengarah ke ", False), ("kebijakan nasional, pelaksanaan di wilayah", True),
                                  (", serta pendidikan dan penelitian", False)),
                 "Sinopsis disertasi, hlm. 40–42 (2026)")
    kol = (("Kebijakan nasional", "lucide:landmark", "merah",
            (("Kemhan", "menempatkan Yonif TP dalam desain pembangunan kekuatan darat; menetapkan kedudukan, lingkup "
              "fungsi pembangunan, batas kewenangan, dan indikator; menganggarkan siklus hidup kapabilitas."),
             ("Mabes TNI dan TNI AD", "menyusun standar kesiapan delapan dimensi dua tingkat (minimum dan khusus tipologi "
              "wilayah), doktrin dan SOP terpadu, latihan terpadu dengan after action review, serta manajemen talenta."))),
           ("Pelaksanaan di wilayah", "lucide:map-pin", "hijau",
            (("Komando kewilayahan dan Yonif TP", "menyusun profil kesiapan wilayah, menilai kesiapan berkala dengan "
              "instrumen delapan dimensi, dan menjaga proporsi latihan tempur dan pembangunan."),
             ("Pemda dan lembaga sipil", "membangun forum koordinasi formal bersama Forkopimda, Polri, BPBD, OPD, "
              "kecamatan, dan desa; kewenangan pembangunan tetap pada lembaga sipil."),
             ("Akuntabilitas publik", "menjalankan monev bersama dan komunikasi publik tentang tujuan, dasar hukum, "
              "dan batas kewenangan."))),
           ("Pendidikan dan penelitian", "lucide:graduation-cap", "biru",
            (("Lemdik TNI dan Unhan", "mengembangkan kurikulum kesiapan tempur, manajemen pertahanan, ketahanan "
              "wilayah, koordinasi sipil-militer, respons bencana, dan ancaman multidomain."),
             ("Penelitian selanjutnya", "menyelesaikan estimasi orde kedua dua tahap, menguji ulang Q5, Q9, Q15, Q25, "
              "dan Q43, menambah konstruk adaptasi wilayah dan ancaman hibrida, serta menjalankan analisis "
              "multikelompok dan longitudinal."))))
    gap = 0.3
    cw = (W - 1.0 - 2 * gap) / 3
    ch = 4.57
    for i, (jd, ik, wr, butir) in enumerate(kol):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, 2.3, cw, ch, f"{'ABC'[i]}  {jd}", ik=ik, warna=wr, hk=0.5, uk=14)
        bobot = [len(a) + len(b) + 50 for a, b in butir]
        tot = sum(bobot)
        yy = y0 + 0.02
        for j, (pihak, isi) in enumerate(butir):
            hb = (2.3 + ch - y0 - 0.06) * bobot[j] / tot
            teks(s, x + 0.2, yy, cw - 0.4, hb, [[(pihak, {"tebal": True, "warna": MRN1})], [(isi, {})]], uk=11.5,
                 warna=TEKS2, tengah="m", spasi=1.0)
            if j < len(butir) - 1:
                DI.pemisah(s, x + 0.2, yy + hb - 0.01, cw - 0.4)
            yy += hb
    return s


# ------------------------------------------------------------------ urutan
def hasil(f):
    def g():
        SUB[0] = "Hasil"
        return f()
    return g


def bahas(f):
    def g():
        SUB[0] = "Pembahasan"
        return f()
    return g


def bab(n, judul, subs):
    def g():
        SUB[0] = None
        return s_bab(n, judul, subs)
    return g


URUTAN = (
    DI.sampul, DI.s_komisi, DI.s_daftar,
    bab(1, "Pendahuluan", (("lucide:file-text", "Latar belakang"), ("lucide:microscope", "Das sein, das sollen, dan novelty"),
                           ("lucide:lightbulb", "Novelty"), ("lucide:target", "Rumusan masalah dan tujuan"))),
    DI.s_latar, s_dassein3, s_novelty, DI.s_rumusan,
    bab(2, "Tinjauan Pustaka", (("lucide:book-open", "Landasan teori"), ("lucide:network", "Kerangka berpikir"))),
    DI.s_teori, DI.s_kerangka,
    bab(3, "Metodologi Penelitian", (("lucide:layers", "Desain mixed methods"), ("lucide:users", "Populasi dan sampel"),
                                     ("lucide:list-checks", "Pengumpulan dan analisis data"))),
    DI.s_metode,
    bab(4, "Hasil dan Pembahasan", (("lucide:microscope", "Hasil kualitatif"), ("lucide:list-checks", "Hasil kuantitatif"),
                                    ("lucide:layers", "Integrasi dan interpretasi"), ("lucide:target", "Pembahasan"))),
    hasil(DI.s_profil), hasil(DI.s_nvivo), hasil(s_pohon), hasil(DI.s_dimensi), hasil(DI.s_pls), hasil(DI.s_orde),
    hasil(DI.s_integrasi), hasil(s_interpretasi),
    bahas(s_pembahasan), bahas(DI.s_model), bahas(DI.s_pengembangan), bahas(DI.s_siklus), bahas(DI.s_pentahapan),
    bahas(DI.s_arsitektur), bahas(K.s_kaya), bahas(DI.s_asean), bahas(DI.s_proyeksi), bahas(DI.s_tangkal),
    bahas(DI.s_hambatan),
    bab(5, "Kesimpulan dan Saran", (("lucide:list-checks", "Kesimpulan"), ("lucide:lightbulb", "Saran"))),
    s_kesimpulan2, s_saran, DI.s_terima,
)

if __name__ == "__main__":
    for f in URUTAN:
        f()
    prs.save(sys.argv[1])
    print(sys.argv[1], len(prs.slides._sldIdLst), "slide")
