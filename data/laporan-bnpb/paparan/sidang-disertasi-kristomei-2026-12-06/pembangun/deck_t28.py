"""Deck sidang terbuka, isi per slide disamakan dengan PPT sidang tertutup (28 halaman), gaya Gading Komando, tanpa KRIS.
Pemilik 7 Des 2026: "coba bikin dengan konten per slide yang disamain kayak yang di ppt sidang tertutup".
Kalimat pasif di bahan tertutup ditulis ulang aktif. Angka tertutup yang bertentangan dengan sinopsis final tidak dipakai."""
import os, sys, tempfile
from deck_tertutup import *  # noqa: F401,F403  (memasang kepala Hasil/Pembahasan dan s_bab)
import deck_tertutup as T

DI.HAL[0] = 0
_kotak_isi_asli = DI.kotak_isi
PASANG = {MRN1: (MRN2, MRN0), HJ1: ("2E6B42", HJ0), BIRU1: ("1F4F8C", "0B2447")}


def _kotak_isi(s, x, y, w, h, isi, warna, **kw):
    if isinstance(warna, str):
        warna = PASANG.get(warna, (warna, warna))
    return _kotak_isi_asli(s, x, y, w, h, isi, warna, **kw)


DI.kotak_isi = _kotak_isi
SUMBER = "Bahan sidang tertutup (2026); sinopsis disertasi (2026)"
X0, X1, Y0, YB = 0.5, W - 0.5, 2.3, 6.87


from PIL import ImageFont
_F = os.path.join(os.environ.get("SCRATCH", os.path.join(tempfile.gettempdir(), "claude/s/424744915949/scratchpad")), "lo/user/fonts") + "/"
_FC = {}


def _font(tebal, uk):
    k = (tebal, uk)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(_F + ("Roboto-Bold.ttf" if tebal else "Roboto-Regular.ttf"), int(uk * 20))
    return _FC[k]


def jml_baris(paragraf, w_in, uk):
    """paragraf: daftar paragraf; tiap paragraf daftar (teks, tebal). Hitung baris terbungkus."""
    lebar = w_in * 72 * 20 * 0.97
    n = 0
    for par in paragraf:
        kata = []
        for tx, tb in par:
            for k in tx.split(" "):
                if k:
                    kata.append((k, tb))
        x, n_par = 0, 1
        sp = _font(False, uk).getlength(" ")
        for k, tb in kata:
            lw = _font(tb, uk).getlength(k)
            if x and x + sp + lw > lebar:
                n_par += 1; x = lw
            else:
                x += (sp if x else 0) + lw
        n += n_par
    return n


def _paragraf(b):
    if isinstance(b, str):
        return [[(b, False)]]
    if len(b) == 3:
        return [[(b[0] + ":", True), (b[1], False)]]
    return [[(b[0], True)], [(b[1], False)]]


def butir_isi(s, x, w, y0, y1, butir, uk=10.5, gaya="cek", pisah=True, tambah=30, warna_j=MRN1):
    """Isi kartu: butir str, (judul, isi) dua baris, atau (judul, isi, 'i') sebaris.
    Huruf mengecil sendiri sampai semua butir muat (ukur dengan Roboto)."""
    tx_off = {"cek": 0.42, "no": 0.5, "abc": 0.5}.get(gaya, 0.14)
    tw = w - tx_off - 0.1
    avail = y1 - y0
    u = uk
    while True:
        need = [jml_baris(_paragraf(b), tw, u) * u * 1.24 / 72 + 0.09 for b in butir]
        if sum(need) <= avail or u <= 7.5:
            break
        u -= 0.25
    if sum(need) > avail + 0.01 or u < 8.5:
        import sys
        print(f"[SESAK] slide {DI.HAL[0]} butir '{str(butir[0])[:40]}' uk={u} perlu={sum(need):.2f} ada={avail:.2f}", file=sys.stderr)
    sisa = max(avail - sum(need), 0)
    tot = sum(need)
    yy = y0
    for j, b in enumerate(butir):
        hb = need[j] + sisa * need[j] / tot
        tx = x + tx_off
        if gaya == "cek":
            DI.ikon_gbr(s, "circle-check", x + 0.13, yy + (hb - 0.2) / 2, 0.2, EM_TUA)
        elif gaya == "no":
            DI.lencana_no(s, x + 0.12, yy + (hb - 0.3) / 2, j + 1, d=0.3)
        elif gaya == "abc":
            DI.lencana_no(s, x + 0.12, yy + (hb - 0.3) / 2, "ABCDEFGH"[j], d=0.3)
        if isinstance(b, str):
            isi = b
        elif len(b) == 3:
            isi = [[(b[0] + ": ", {"tebal": True, "warna": warna_j}), (b[1], {})]]
        else:
            isi = [[(b[0], {"tebal": True, "warna": warna_j})], [(b[1], {})]]
        teks(s, tx, yy, tw, hb, isi, uk=u, warna=TEKS2, tengah="m", spasi=1.0)
        if pisah and j < len(butir) - 1:
            DI.pemisah(s, x + 0.12, yy + hb - 0.01, w - 0.24)
        yy += hb
    return u


def kb(s, x, y, w, h, judul, ik, wr, butir, uk=10.5, gaya="cek", hk=0.38, ukj=12, tambah=30):
    y0 = DI.kartu(s, x, y, w, h, judul, ik=ik, warna=wr, hk=hk, uk=ukj)
    butir_isi(s, x, w, y0 + 0.02, y + h - 0.06, butir, uk=uk, gaya=gaya, tambah=tambah)
    return y0


def kolom(n, gap=0.18, x0=X0, x1=X1):
    w = (x1 - x0 - (n - 1) * gap) / n
    return [(x0 + i * (w + gap), w) for i in range(n)]


def alur(s, x, y, w, h, langkah, uk=10, warna=(HJ1,)):
    """Deretan kotak berpanah."""
    n = len(langkah)
    pw = 0.2
    bw = (w - (n - 1) * (pw + 0.08)) / n
    for i, t in enumerate(langkah):
        bx = x + i * (bw + pw + 0.08)
        wr = warna[i % len(warna)] if i < n - 1 else MRN1
        DI.kotak_isi(s, bx, y, bw, h, t, wr, uk=uk)
        if i < n - 1:
            DI.panah_emas(s, bx + bw + 0.04, y + (h - 0.3) / 2, w=pw, h=0.3)


def pil_baris(s, x, y, w, h, label, item, uk=10.5, label_w=2.0):
    """Panel terang: label merah di kiri, item dipisah garis emas."""
    panel(s, x, y, w, h)
    lb = kotak(s, x + 0.045, y + 0.045, label_w, h - 0.09, isi=MRN1)
    gradien(lb, [(0, MRN2), (1, MRN0)], 90)
    tb = teks(s, x + 0.045, y + 0.045, label_w, h - 0.09, label.upper(), uk=10, tebal=True, warna=EM_T, rata="c",
              tengah="m", spasi=1.0)
    jarak_huruf(tb, 1)
    x0 = x + 0.045 + label_w
    cw = (x + w - 0.045 - x0) / len(item)
    for i, t in enumerate(item):
        xx = x0 + i * cw
        if i:
            emas(s, xx, y + 0.12, 0.015, h - 0.24, sudut=0, stops=KILAP_D)
        DI.ikon_gbr(s, "circle-check", xx + 0.12, y + (h - 0.22) / 2, 0.22, EM_TUA)
        teks(s, xx + 0.4, y, cw - 0.45, h, t, uk=uk, tebal=True, warna=HJ1, tengah="m", spasi=1.0)


# =============================================================== Bab 1
def t03_latar():
    s = DI.slide(1, "Latar Belakang",
                 DI.hl(("Transformasi pertahanan dan ekspansi Yonif TP menuntut ", False),
                       ("model kesiapan yang kontekstual dan adaptif", True)), SUMBER)
    kartu6 = (("A  Negara kepulauan strategis", "lucide:globe", "hijau",
               ["Indonesia memiliki lebih dari 17.000 pulau dengan lima pulau besar: Sumatra, Kalimantan, Jawa, Sulawesi, dan Papua.",
                "Posisi di antara Samudra Hindia dan Pasifik serta Asia dan Australia menjadikan Indonesia sangat strategis.",
                "Konsekuensinya, pertahanan wilayah memerlukan postur yang adaptif dan komprehensif."]),
              ("B  Jalur strategis, SDA, dan kerentanan", "lucide:map-pin", "emas",
               ["Selat Malaka, Sunda, Lombok, dan Makassar menjadi jalur vital perdagangan maritim global.",
                "Indonesia memiliki sumber daya strategis: nikel, emas, tembaga, energi, dan hutan tropis.",
                "Kondisi ini memunculkan kerentanan terhadap rivalitas kekuatan besar, konflik sumber daya, dan infiltrasi kepentingan asing."]),
              ("C  Perubahan spektrum ancaman", "lucide:triangle-alert", "merah",
               ["Ancaman kini mencakup hibrida, gray zone, siber, disinformasi, separatisme, terorisme, dan bencana, bukan hanya konvensional.",
                "Papua menunjukkan ancaman yang memadukan dimensi keamanan, informasi, dan internasional.",
                "Kesenjangan muncul antara ancaman multidimensi dan orientasi pertahanan yang masih cenderung konvensional."]),
              ("D  Sishankamrata dan kebijakan Yonif TP", "lucide:landmark", "biru",
               ["TNI AD menjadi komponen utama pertahanan darat dalam Sistem Pertahanan dan Keamanan Rakyat Semesta.",
                "Pemerintah meluncurkan 100 Yonif TP pada 2025 dan merencanakan 750 batalyon dalam lima tahun.",
                "TNI AD merancang Yonif TP untuk memadukan fungsi tempur, teritorial, dan pembangunan."]),
              ("E  Tantangan kesiapan dan diferensiasi wilayah", "lucide:layers", "hijau",
               ["Kesiapan personel, latihan, alutsista, logistik, infrastruktur, koordinasi, dan kepemimpinan belum terintegrasi optimal.",
                "Setiap pulau besar memiliki karakter ancaman dan kondisi operasional yang berbeda.",
                "Model kesiapan yang seragam berisiko tidak relevan untuk seluruh wilayah."]),
              ("F  Urgensi dan gap penelitian", "lucide:target", "merah",
               ["Belum ada model kesiapan Yonif TP yang komprehensif, terstandar, adaptif, dan dapat dioperasionalkan.",
                "Ekspansi Yonif TP memerlukan landasan akademik berbasis bukti agar tidak mengulang ketidakoptimalan program sebelumnya.",
                "Penelitian ini menganalisis lingkungan strategis, kesiapan aktual, dan merumuskan model pengembangan kesiapan."]))
    kol = kolom(3, gap=0.16)
    kh = (5.9 - Y0 - 0.12) / 2
    for i, (jd, ik, wr, bt) in enumerate(kartu6):
        x, w = kol[i % 3]
        y = Y0 + (i // 3) * (kh + 0.12)
        kb(s, x, y, w, kh, jd, ik, wr, bt, uk=10, hk=0.36, ukj=11.5, tambah=15)
    DI.strip(s, X0, 6.02, X1 - X0, 0.85, "Kesimpulan alur",
             "Transformasi pertahanan Indonesia, ekspansi Yonif TP, dan keragaman ancaman di pulau-pulau besar menuntut model "
             "kesiapan yang kontekstual, adaptif, terstandar, dan implementatif.", uk=12.5, label_w=2.4)
    return s


def t04_ringkas():
    s = DI.slide(1, "Model Pengembangan Kesiapan Yonif TP: Gambaran Penelitian",
                 DI.hl(("Pembentukan Yonif TP menimbulkan kebutuhan ", False),
                       ("model kesiapan yang integratif, adaptif, dan berbasis bukti", True)),
                 "Bahan sidang tertutup (2026); sinopsis disertasi, hlm. 4 dan 35 (2026)")
    kol = kolom(4, gap=0.14)
    kh = (5.95 - Y0 - 0.12) / 2
    sek = (("1  Sorotan utama", "lucide:award", "merah",
            [("Sasaran", "750 Yonif TP pada 2029", "i"), ("Terbentuk", "256 Yonif TP per Oktober 2026", "i"),
             ("Misi ganda", "tempur dan pembangunan", "i"),
             ("Pendekatan", "mixed methods sequential exploratory", "i")]),
           ("2  Latar belakang strategis", "lucide:globe", "hijau",
            ["Indonesia memiliki lebih dari 17.000 pulau dan lima pulau besar.",
             "Ancaman bersifat multidimensi, sehingga strategi konvensional saja tidak cukup.",
             "Sishankamrata menempatkan TNI AD sebagai bagian pertahanan wilayah.",
             "Yonif TP hadir di tengah masyarakat dan memadukan pertahanan dengan pembangunan teritorial."]),
           ("3  Dual-mission Yonif TP", "lucide:shield-check", "biru",
            [("Combat readiness", "kesiapan tempur, pengamanan wilayah, respons ancaman, dukungan pertahanan negara", "i"),
             ("Developmental readiness", "ketahanan pangan, infrastruktur sederhana, kesehatan lapangan, pemberdayaan masyarakat", "i"),
             ("Komponen pendukung", "kompi pertanian, peternakan, zeni, kesehatan, dan senapan", "i")]),
           ("4  Rumusan masalah", "lucide:list-checks", "emas",
            ["Faktor apa yang menentukan kesiapan Yonif TP dalam strategi pertahanan pulau besar?",
             "Bagaimana merancang model pengembangan kesiapan Yonif TP yang integratif?",
             "Hambatan apa yang muncul di berbagai pulau besar, dan bagaimana mitigasinya?"]),
           ("5  Tujuan dan manfaat", "lucide:target", "hijau",
            [("Tujuan", "mengidentifikasi faktor kritis, merancang dan memvalidasi model, menganalisis hambatan dan mitigasi", "i"),
             ("Manfaat", "memperkaya kajian satuan dual-mission, panduan bagi komandan satuan, masukan bagi Kemhan dan TNI AD", "i")]),
           ("6  Metodologi penelitian", "lucide:microscope", "merah",
            ["Wawancara mendalam, FGD, dan telaah dokumen, lalu survei dengan PLS-SEM.",
             "Analisis tematik dengan NVivo 15 dan integrasi dengan Soft Systems Methodology.",
             "Fokus analisis pada dimensi DOTMLPF-P, organisasi, dan konteks implementasi."]),
           ("7  Kontribusi dan urgensi", "lucide:lightbulb", "biru",
            [("Research gap", "belum ada model yang memadukan dimensi tempur dan pembangunan, benchmark kesiapan yang tervalidasi, "
                              "dan analisis lintas pulau besar", "i"),
             ("Kontribusi", "model kesiapan dual-mission, kerangka penilaian kesiapan, dan peta jalan implementasi per wilayah", "i")]),
           ("8  Ruang lingkup", "lucide:map-pin", "emas",
            [("Lokasi", "Jawa, Sumatra, Kalimantan, Sulawesi", "i"),
             ("Subjek", "personel Yonif TP, pemangku kepentingan TNI AD", "i"),
             ("Waktu", "November 2025 sampai November 2026", "i"),
             ("Batasan", "Yonif TP yang beroperasi minimal 12 bulan", "i")]))
    for i, (jd, ik, wr, bt) in enumerate(sek):
        x, w = kol[i % 4]
        y = Y0 + (i // 4) * (kh + 0.12)
        kb(s, x, y, w, kh, jd, ik, wr, bt, uk=9.5, hk=0.34, ukj=11, tambah=12)
    DI.strip(s, X0, 6.07, X1 - X0, 0.8, "Kesimpulan alur",
             "Transformasi pertahanan dan pembentukan Yonif TP menimbulkan kebutuhan model kesiapan yang integratif, adaptif, "
             "dan berbasis bukti untuk strategi pertahanan pulau besar.", uk=12.5, label_w=2.4)
    return s


def t05_dassein():
    s = T.s_dassein3()
    return s


def t06_fokus():
    s = DI.slide(1, "Fokus Penelitian, Rumusan Masalah, Tujuan, dan Manfaat",
                 DI.hl(("Penelitian ini berfokus pada ", False), ("model kesiapan Yonif TP yang kontekstual", True),
                       (" terhadap strategi pertahanan pulau besar", False)), SUMBER)
    kol = kolom(4, gap=0.14)
    yb = 6.0
    sek = (("1  Fokus penelitian", "lucide:target", "merah", "no",
            ["Analisis lingkungan strategis pulau-pulau besar Indonesia.",
             "Identifikasi spektrum ancaman kontemporer terhadap pertahanan pulau besar.",
             "Evaluasi kesiapan aktual Yonif TP: doktrin, organisasi, SDM, alutsista, sarana prasarana, latihan, interoperabilitas.",
             "Analisis kesenjangan konsep ideal dan kesiapan aktual Yonif TP.",
             "Perumusan model pengembangan kesiapan yang realistis, kontekstual, dan aplikatif."]),
           ("2  Rumusan masalah", "lucide:list-checks", "hijau", "no",
            ["Apa saja faktor-faktor kritis yang memengaruhi kesiapan Yonif Teritorial Pembangunan (Yonif TP)?",
             "Bagaimana model pengembangan kesiapan Yonif TP yang kontekstual dan adaptif dalam strategi pertahanan pulau besar di Indonesia?",
             "Apa saja hambatan implementasi model tersebut dan bagaimana strategi mitigasinya?"]),
           ("3  Tujuan penelitian", "lucide:award", "biru", "no",
            ["Menganalisis faktor-faktor kritis yang memengaruhi kesiapan Yonif TP.",
             "Merumuskan model pengembangan kesiapan Yonif TP yang kontekstual dan adaptif dalam strategi pertahanan pulau besar di Indonesia.",
             "Mengidentifikasi hambatan implementasi model dan merumuskan strategi mitigasinya."]),
           ("4  Manfaat penelitian", "lucide:lightbulb", "emas", "cek",
            [("Teoretis", "kontribusi pada studi pertahanan dan konsep kesiapan satuan multifungsi; landasan doktrin dan pendidikan pertahanan", "i"),
             ("TNI AD", "rujukan pembinaan Yonif TP yang terukur dan adaptif", "i"),
             ("Kemhan", "bahan kebijakan dan perencanaan kekuatan darat", "i"),
             ("Pemda dan lembaga sipil", "kerangka sinergi lintas sektor", "i"),
             ("Lembaga pendidikan dan peneliti", "referensi akademik dan bahan ajar", "i")]))
    for i, (jd, ik, wr, g, bt) in enumerate(sek):
        x, w = kol[i]
        kb(s, x, Y0, w, yb - Y0, jd, ik, wr, bt, uk=10, gaya=g, hk=0.38, ukj=12, tambah=20)
    DI.strip(s, X0, 6.12, X1 - X0, 0.75, "Keluaran",
             "Model pengembangan kesiapan Yonif TP yang kontekstual, adaptif, terukur, dan implementatif untuk strategi "
             "pertahanan pulau besar di Indonesia.", uk=12.5, label_w=2.0)
    return s


# =============================================================== Bab 2
def t08_teori():
    s = DI.slide(2, "Ringkasan Landasan Teori",
                 DI.hl(("Dua belas teori, dari grand theory sampai applied theory, menjadi ", False),
                       ("dasar model kesiapan Yonif TP", True)), SUMBER)
    kol = kolom(3, gap=0.2)
    yb = 5.95
    sek = (("Grand theory", "lucide:landmark", "merah",
            [("1  Teori Pertahanan Nasional", "Pertahanan sebagai sistem negara untuk menjaga kedaulatan, keutuhan wilayah, keselamatan bangsa, dan ketahanan nasional."),
             ("2  Teori Strategi", "Hubungan ends, ways, dan means dalam mencapai tujuan pertahanan negara."),
             ("3  Teori Pertahanan Semesta", "Pertahanan melibatkan seluruh warga negara, wilayah, dan sumber daya nasional secara terpadu, terarah, dan berkelanjutan.")]),
           ("Middle range theory", "lucide:layers", "hijau",
            [("4  Teori Pertahanan Teritorial", "Kontrol wilayah, pembinaan teritorial, dan ketahanan wilayah sebagai basis pertahanan darat."),
             ("5  Teori Ancaman Hibrida", "Ancaman multidimensi: militer, nonmiliter, informasi, ekonomi, siber, dan aktor proksi."),
             ("6  Geostrategi dan Geografi Militer", "Karakter pulau besar, ruang, medan, dan jalur logistik memengaruhi desain strategi pertahanan."),
             ("7  Pertahanan Berlapis (Defense in Depth)", "Pertahanan berlapis dan berkedalaman melindungi pusat gravitasi nasional.")]),
           ("Applied theory dan konsep", "lucide:target", "biru",
            [("8  Teori Kesiapan Militer", "Personel, latihan, materiil, logistik, kepemimpinan, dan interoperabilitas menentukan kesiapan satuan."),
             ("9  DOTMLPF-P", "Doctrine, Organization, Training, Materiel, Leadership, Personnel, Facilities, dan Policy."),
             ("10  Transformasi Organisasi Militer", "Perubahan doktrin, struktur, budaya, latihan, dan tata kelola untuk menjawab ancaman baru."),
             ("11  Kompetensi SDM Militer", "Knowledge, skills, dan attitudes sebagai fondasi kesiapan operasional."),
             ("12  C2 dan Interoperabilitas", "Koordinasi komando, pengelolaan informasi, dan sinergi lintas matra serta lintas instansi.")]))
    for i, (jd, ik, wr, bt) in enumerate(sek):
        x, w = kol[i]
        kb(s, x, Y0, w, yb - Y0, jd, ik, wr, bt, uk=10, gaya=None, hk=0.42, ukj=13, tambah=25)
        if i < 2:
            DI.panah_emas(s, x + w + 0.0, 3.9, w=0.2, h=0.34)
    DI.strip(s, X0, 6.07, X1 - X0, 0.8, "Sintesis teoretis",
             "Grand theory, middle range theory, dan applied theory bermuara pada model pengembangan kesiapan Yonif TP yang "
             "kontekstual, adaptif, terukur, dan implementatif.", uk=12.5, label_w=2.4)
    return s


def t09_terdahulu():
    s = DI.slide(2, "Ringkasan Penelitian Terdahulu dan Gap Penelitian",
                 DI.hl(("Delapan kelompok literatur menunjukkan ", False),
                       ("belum ada model kesiapan Yonif TP", True), (" untuk pertahanan pulau besar", False)), SUMBER)
    lit = (("01  Pertahanan teritorial",
            "Pertahanan berbasis wilayah memperkuat daya tahan nasional.",
            "Sebagian besar studi masih normatif.", "Belum ada model kesiapan Yonif TP di pulau besar."),
           ("02  Ancaman hibrida",
            "Ancaman modern memadukan militer, informasi, siber, dan ekonomi.",
            "Kaitan dengan satuan teritorial belum operasional.", "Model kesiapan belum memuat ancaman hibrida."),
           ("03  Military readiness",
            "Personel, latihan, materiil, logistik, dan kepemimpinan memengaruhi kesiapan.",
            "Studi berfokus pada satuan tempur konvensional.", "Belum ada model yang memadukan tempur, teritorial, dan pembangunan."),
           ("04  OMSP dan stabilisasi",
            "OMSP menuntut koordinasi sipil-militer dan stabilisasi.",
            "Peran pembangunan belum terukur sistemik.", "Belum ada kerangka dual-mission Yonif TP."),
           ("05  DOTMLPF-P dan kapabilitas",
            "Kapabilitas harus terpadu dari doktrin sampai kebijakan.",
            "Penerapan pada Yonif TP masih terbatas.", "Belum ada adaptasi DOTMLPF-P untuk Yonif TP."),
           ("06  C2 dan interoperabilitas",
            "Komando dan interoperabilitas menentukan efektivitas operasi.",
            "Interoperabilitas sipil-militer jarang dibahas.", "Belum ada model kolaborasi operasional Yonif TP."),
           ("07  Binter dan Sishankamrata",
            "Pembinaan teritorial memperkuat pertahanan semesta.",
            "Penelitian nasional masih parsial dan sektoral.", "Belum ada sintesis empiris kesiapan Yonif TP."),
           ("08  Konteks pulau besar",
            "Lima pulau besar berbeda geografi, sosial, dan logistiknya.",
            "Kajian belum membandingkan konteks antarpulau.", "Belum ada model kesiapan yang adaptif per pulau."))
    kol = kolom(4, gap=0.12)
    kh = (5.64 - Y0 - 0.08) / 2
    wr = ("hijau", "merah", "biru", "emas")
    for i, (jd, tm, kl, gp) in enumerate(lit):
        x, w = kol[i % 4]
        y = Y0 + (i // 4) * (kh + 0.08)
        y0 = DI.kartu(s, x, y, w, kh, jd, warna=wr[i % 4], hk=0.34, uk=11)
        butir_isi(s, x, w, y0 + 0.01, y + kh - 0.05,
                  [("Temuan", tm, "i"), ("Kelemahan", kl, "i"), ("Gap", gp, "i")], uk=9, gaya=None, tambah=15)
    by = 5.72
    lw = 6.6
    y0 = DI.kartu(s, X0, by, lw, YB - by, "Inti research gap", ik="lucide:target", warna="merah", hk=0.3, uk=11)
    butir_isi(s, X0, lw, y0, YB - 0.03,
              ["Belum ada model pengembangan kesiapan Yonif TP yang sistemik dan integratif.",
               "Faktor kritis kesiapan Yonif TP belum teruji empiris lintas pulau besar.",
               "Strategi mitigasi implementasi yang kontekstual dan berbasis bukti belum ada."], uk=9.5, gaya="no", pisah=False, tambah=10)
    x2 = X0 + lw + 0.14
    y0 = DI.kartu(s, x2, by, X1 - x2, YB - by, "Posisi disertasi", ik="lucide:award", warna="hijau", hk=0.3, uk=11)
    butir_isi(s, x2, X1 - x2, y0, YB - 0.03,
              ["Menyusun model kesiapan Yonif TP yang kontekstual dan adaptif.",
               "Memadukan teori teritorial, hibrida, readiness, DOTMLPF-P, OMSP, dan C2.",
               "Menghasilkan policy tool, indikator kesiapan, dan rekomendasi implementasi."], uk=9.5, gaya="cek", pisah=False, tambah=10)
    return s


def t10_kerangka():
    s = DI.slide(2, "Kerangka Berpikir",
                 DI.hl(("Kesiapan Yonif TP menghubungkan ", False), ("strategi pertahanan pulau besar", True),
                       (" dengan kebutuhan operasional pertahanan wilayah", False)), SUMBER)
    yt = 5.62
    # kolom 1: fenomena + posisi
    c1w = 3.05
    fh = 1.95
    kb(s, X0, Y0, c1w, fh, "1  Fenomena empiris", "lucide:triangle-alert", "merah",
       ["Ancaman makin kompleks, multidimensi, dan banyak berlangsung di bawah ambang perang terbuka.",
        "Pulau besar menjadi pusat gravitasi pertahanan: simpul demografi, ekonomi, pemerintahan, dan logistik.",
        "Pertahanan butuh kekuatan darat yang menjamin kontrol wilayah, stabilisasi, perlindungan objek strategis, dan ketahanan wilayah."],
       uk=9, hk=0.34, ukj=11, tambah=10)
    py = Y0 + fh + 0.1
    y0 = DI.kartu(s, X0, py, c1w, yt - py, "2  Posisi Yonif TP", ik="lucide:shield-check", warna="hijau", hk=0.34, uk=11)
    teks(s, X0 + 0.14, y0 + 0.02, c1w - 0.28, yt - y0 - 0.52, "Yonif TP berada pada irisan tiga fungsi untuk ketahanan wilayah.",
         uk=9.5, warna=TEKS2, tengah="m", spasi=1.0)
    for j, t in enumerate(("Tempur", "Teritorial", "Pembangunan")):
        DI.kotak_isi(s, X0 + 0.14 + j * (c1w - 0.28) / 3, yt - 0.48, (c1w - 0.28) / 3 - 0.06, 0.36, t,
                     (MRN1, HJ1, BIRU1)[j], uk=9)
    # kolom 2: landasan teoretis
    c2x = X0 + c1w + 0.14
    c2w = 3.7
    kb(s, c2x, Y0, c2w, yt - Y0, "3  Landasan teoretis", "lucide:book-open", "biru",
       [("A  Grand theory", "Teori Pertahanan dan Keamanan Nasional: fondasi kedaulatan, keutuhan wilayah, dan kepentingan nasional."),
        ("B  Middle theory", "Pertahanan teritorial; ancaman hibrida; pertahanan berlapis; geostrategi dan geografi militer; OMSP dan stabilisasi."),
        ("C  Applied theory", "Kesiapan militer; DOTMLPF-P; transformasi organisasi militer; kompetensi SDM militer; C2 dan interoperabilitas.")],
       uk=9.5, gaya=None, hk=0.34, ukj=11, tambah=20)
    # kolom 3: dimensi kesiapan
    c3x = c2x + c2w + 0.14
    c3w = 2.75
    y0 = DI.kartu(s, c3x, Y0, c3w, yt - Y0, "4  Dimensi kesiapan", ik="lucide:list-checks", warna="emas", hk=0.34, uk=11)
    dim = ("Personel/SDM", "Latihan", "Perlengkapan/materiil", "Logistik/sustainment", "Doktrin", "Organisasi",
           "Kepemimpinan", "Fasilitas", "Kebijakan", "C2 dan interoperabilitas")
    rh = (yt - 0.5 - y0) / 10
    for j, t in enumerate(dim):
        yy = y0 + 0.02 + j * rh
        DI.ikon_gbr(s, "circle-check", c3x + 0.13, yy + (rh - 0.2) / 2, 0.2, EM_TUA)
        teks(s, c3x + 0.42, yy, c3w - 0.5, rh, t, uk=9.5, warna=TEKS2, tengah="m")
    teks(s, c3x + 0.12, yt - 0.48, c3w - 0.24, 0.42, "Kesiapan dipahami secara komprehensif dan sistemik.", uk=9,
         tebal=True, warna=MRN1, tengah="m", spasi=1.0)
    # kolom 4: konteks + output
    c4x = c3x + c3w + 0.14
    c4w = X1 - c4x
    kh4 = 1.75
    y0 = DI.kartu(s, c4x, Y0, c4w, kh4, "5  Konteks pulau besar", ik="lucide:map-pin", warna="hijau", hk=0.34, uk=11)
    teks(s, c4x + 0.12, y0, c4w - 0.24, 0.3, "Sumatra, Jawa, Kalimantan, Sulawesi, Papua", uk=9, tebal=True, warna=MRN1, tengah="m")
    teks(s, c4x + 0.12, y0 + 0.3, c4w - 0.24, Y0 + kh4 - y0 - 0.36, "Ancaman, medan, objek vital, dan jaringan logistik "
         "tiap pulau berbeda, sehingga model kesiapan harus kontekstual dan adaptif.", uk=9, warna=TEKS2, tengah="m", spasi=1.0)
    oy = Y0 + kh4 + 0.1
    kb(s, c4x, oy, c4w, yt - oy, "7  Keluaran model", "lucide:award", "merah",
       ["Model kesiapan yang integratif, adaptif, dan implementatif",
        "Mendukung pertahanan pulau besar", "Memperkuat ketahanan wilayah"],
       uk=9, hk=0.34, ukj=11, tambah=10)
    # arah analisis
    ay = yt + 0.1
    teks(s, X0, ay, 1.7, 0.42, "6  ARAH ANALISIS", uk=10.5, tebal=True, warna=MRN1, tengah="m")
    alur(s, X0 + 1.7, ay, X1 - X0 - 1.7, 0.42,
         ("Mengidentifikasi faktor penentu kesiapan", "Menganalisis kesiapan aktual dan kesenjangannya",
          "Merumuskan model pengembangan kesiapan"), uk=9.5)
    DI.strip(s, X0, 6.24, X1 - X0, 0.63, "Benang merah",
             "Kerangka ini menempatkan kesiapan Yonif TP sebagai penghubung strategi pertahanan pulau besar, kebutuhan "
             "operasional pertahanan wilayah, dan model kesiapan yang aplikatif.", uk=11.5, label_w=2.0)
    return s


# =============================================================== Bab 3
def t12_metode():
    s = DI.slide(3, "Metodologi Penelitian",
                 DI.hl(("Penelitian berjalan dalam ", False), ("tiga tahap: eksplorasi kualitatif, konfirmasi kuantitatif, ", True),
                       ("dan integrasi sistemik", True)), SUMBER)
    pil_baris(s, X0, Y0, X1 - X0, 0.42, "Desain",
              ("Paradigma: pragmatik", "Pendekatan: mixed methods", "Desain: sequential exploratory"), uk=10.5, label_w=1.4)
    kol = kolom(3, gap=0.3)
    ty, tb = Y0 + 0.54, 5.15
    tah = (("Tahap I: kualitatif (eksploratif)", "lucide:microscope", "hijau",
            [("Teknik", "wawancara mendalam, FGD, dan telaah dokumen", "i"), ("Sampling", "purposive sampling", "i"),
             ("Informan", "Kemhan; Mabes TNI dan TNI AD; Pussenif; Pusterad; komando kewilayahan; satuan; akademisi dan pakar; BNPB dan BSSN", "i"),
             ("Analisis", "NVivo 15, coding terbuka, aksial, selektif, dan analisis tematik", "i"),
             ("Keluaran", "dimensi, indikator, dan model konseptual awal", "i")]),
           ("Tahap II: kuantitatif (konfirmatif)", "lucide:list-checks", "biru",
            [("Instrumen", "kuesioner dari hasil tahap I", "i"),
             ("Responden", "perwira dan staf pembina Yonif TP; perwira perencanaan operasi dan teritorial; komandan dan staf satuan; perencana kebijakan", "i"),
             ("Analisis", "PLS-SEM", "i"),
             ("Fokus", "validitas, reliabilitas, hubungan antarvariabel, dan konfirmasi model", "i")]),
           ("Tahap III: integrasi (sistemik)", "lucide:layers", "merah",
            [("Integrasi", "hasil kualitatif dan kuantitatif", "i"), ("Pendekatan", "systems thinking", "i"),
             ("Metode", "Soft Systems Methodology (SSM)", "i"), ("Pemodelan", "Vensim", "i"),
             ("Hasil", "model akhir yang integratif, adaptif, dan implementatif", "i")]))
    for i, (jd, ik, wr, bt) in enumerate(tah):
        x, w = kol[i]
        kb(s, x, ty, w, tb - ty, jd, ik, wr, bt, uk=10, hk=0.38, ukj=12, tambah=15)
        if i < 2:
            DI.panah_emas(s, x + w + 0.04, (ty + tb) / 2 - 0.19, w=0.22, h=0.38)
    by = tb + 0.12
    uw = 4.6
    kb(s, X0, by, uw, 6.25 - by, "Unit analisis dan observasi", "lucide:target", "emas",
       [("Unit analisis", "model pengembangan kesiapan Yonif TP dalam strategi pertahanan pulau besar", "i"),
        ("Unit observasi", "pemangku kepentingan pertahanan, satuan, operasi, wilayah kerja, akademisi dan pakar", "i")],
       uk=9.5, gaya=None, hk=0.32, ukj=11, tambah=5)
    x2 = X0 + uw + 0.14
    kb(s, x2, by, X1 - x2, 6.25 - by, "Tempat dan waktu", "lucide:map-pin", "hijau",
       [("Lokasi", "Pulau Jawa, Sumatra, Kalimantan, dan Sulawesi", "i"),
        ("Waktu", "November 2025 sampai November 2026", "i")], uk=10, gaya=None, hk=0.32, ukj=11, tambah=5)
    alur(s, X0, 6.35, X1 - X0, 0.52, ("Fenomena dan kebutuhan model", "Eksplorasi kualitatif", "Penyusunan instrumen",
                                      "Survei kuantitatif", "Analisis PLS-SEM", "Integrasi sistemik",
                                      "Model pengembangan kesiapan"), uk=8.5)
    return s


def t13_analisis():
    s = DI.slide(3, "Analisis Data Penelitian",
                 DI.hl(("Analisis berjalan bertahap dan terintegrasi untuk menjawab ", False), ("tiga rumusan masalah", True)),
                 SUMBER)
    ty = Y0
    fh = 1.62
    fw = 5.3
    kb(s, X0, ty, fw, fh, "1  Fokus penelitian", "lucide:target", "merah",
       [("RQ1", "faktor kritis yang menentukan kesiapan Yonif TP dalam strategi pertahanan pulau besar", "i"),
        ("RQ2", "model pengembangan kesiapan Yonif TP yang kontekstual dan adaptif", "i"),
        ("RQ3", "hambatan implementasi di berbagai pulau besar dan strategi mitigasinya", "i")],
       uk=9.5, gaya=None, hk=0.32, ukj=11, tambah=5)
    x2 = X0 + fw + 0.14
    w2 = 3.2
    kb(s, x2, ty, w2, fh, "2  Pendekatan", "lucide:layers", "hijau",
       [("Paradigma", "pragmatis", "i"), ("Desain", "mixed methods sequential exploratory", "i"),
        ("Data", "wawancara, FGD, kuesioner, telaah dokumen", "i")], uk=9.5, gaya=None, hk=0.32, ukj=11, tambah=5)
    x3 = x2 + w2 + 0.14
    kb(s, x3, ty, X1 - x3, fh, "6  Unit, tempat, waktu", "lucide:map-pin", "biru",
       [("Unit analisis", "model kesiapan Yonif TP", "i"), ("Tempat", "Jawa, Sumatra, Kalimantan, Sulawesi", "i"),
        ("Waktu", "November 2025 sampai November 2026", "i")], uk=9.5, gaya=None, hk=0.32, ukj=11, tambah=5)
    ry = ty + fh + 0.12
    rb = 5.92
    kol = kolom(3, gap=0.3)
    tah = (("3  Tahap I: kualitatif", "lucide:microscope", "hijau",
            ["Wawancara mendalam dan FGD", "Purposive sampling",
             "Informan: Kemhan, Mabes TNI, TNI AD, satuan, dan pakar",
             "Analisis tematik NVivo 15: open, axial, selective coding",
             "Keluaran: dimensi, indikator, model konseptual awal"]),
           ("4  Tahap II: kuantitatif", "lucide:list-checks", "biru",
            ["Kuesioner dari hasil tahap I",
             "Responden: pembina Yonif TP, perwira operasi, latihan, dan teritorial, komandan dan staf, perencana kebijakan",
             "Analisis PLS-SEM", "Uji validitas, reliabilitas, dan hubungan antarvariabel",
             "Keluaran: model yang terkonfirmasi empiris"]),
           ("5  Tahap III: integrasi", "lucide:layers", "merah",
            ["Integrasi hasil kualitatif dan kuantitatif", "Pendekatan systems thinking", "Soft Systems Methodology (SSM)",
             "Vensim untuk interaksi dan feedback loops",
             "Keluaran: model akhir yang integratif dan adaptif"]))
    for i, (jd, ik, wr, bt) in enumerate(tah):
        x, w = kol[i]
        kb(s, x, ry, w, rb - ry, jd, ik, wr, bt, uk=9.5, gaya="no", hk=0.34, ukj=11.5, tambah=15)
        if i < 2:
            DI.panah_emas(s, x + w + 0.04, (ry + rb) / 2 - 0.19, w=0.22, h=0.38)
    pil_baris(s, X0, 6.04, X1 - X0, 0.83, "7  Keluaran", ("Model pengembangan kesiapan", "Jawaban RQ1, RQ2, RQ3",
                                                         "Kerangka indikator kesiapan", "Model konseptual terkonfirmasi",
                                                         "Rekomendasi kebijakan"), uk=9.5, label_w=1.5)
    return s


# =============================================================== Bab 4 Hasil
def t15_objek():
    s = DI.slide(4, "Gambaran Umum Objek Penelitian",
                 DI.hl(("Objek penelitian adalah Yonif TP, satuan ", False), ("dual-mission", True),
                       (" yang beroperasi di pulau-pulau besar", False)), SUMBER)
    kol = kolom(4, gap=0.14)
    th = 2.2
    x, w = kol[0]
    y0 = DI.kartu(s, x, Y0, w, th, "1  Objek inti", ik="lucide:shield-check", warna="merah", hk=0.34, uk=11)
    teks(s, x + 0.12, y0, w - 0.24, th - 0.95, "Yonif TP adalah satuan infanteri teritorial TNI AD yang mengemban misi ganda: "
         "kesiapan tempur untuk pertahanan dan kesiapan pembangunan untuk kesejahteraan wilayah.", uk=9.5, warna=TEKS2,
         tengah="m", spasi=1.0)
    for j, t in enumerate(("Combat readiness", "Developmental readiness")):
        DI.kotak_isi(s, x + 0.12 + j * (w - 0.24) / 2, Y0 + th - 0.5, (w - 0.24) / 2 - 0.06, 0.38, t, (MRN1, HJ1)[j], uk=8.5)
    x, w = kol[1]
    kb(s, x, Y0, w, th, "2  Karakteristik", "lucide:list-checks", "hijau",
       ["Satuan infanteri teritorial berbasis pertahanan pulau besar.", "Misi ganda: tempur dan pembangunan wilayah.",
        "Mendukung pertahanan wilayah, ketahanan nasional, dan pelayanan teritorial.",
        "Delapan dimensi DOTMLPF-P memengaruhi operasionalnya."], uk=9, hk=0.34, ukj=11, tambah=10)
    x, w = kol[2]
    kb(s, x, Y0, w, th, "3  Kriteria objek", "lucide:target", "biru",
       ["Yonif TP telah beroperasi minimal 12 bulan.", "Telah menjalankan minimal satu siklus program pembangunan teritorial.",
        "Representatif untuk analisis kesiapan dan implementasi dual-mission."], uk=9.5, gaya="no", hk=0.34, ukj=11, tambah=10)
    x, w = kol[3]
    kb(s, x, Y0, w, th, "5  Subjek dan informan", "lucide:users", "emas",
       [("Internal satuan", "Danyon, Danki, bintara senior", "i"), ("Eksternal", "Pemda, tokoh masyarakat, penerima manfaat", "i"),
        ("Kebijakan", "Kemhan, Mabes TNI AD, Kodam, Korem", "i"), ("RTD", "multipihak dan akademisi", "i")],
       uk=9, gaya=None, hk=0.34, ukj=11, tambah=5)
    by = Y0 + th + 0.12
    bh = YB - by
    tw = 6.3
    y0 = DI.kartu(s, X0, by, tw, bh, "4  Tipologi lokasi penelitian", ik="lucide:map-pin", warna="hijau", hk=0.34, uk=11)
    tip = (("Kalimantan", ("Hutan tropis, tambang, sawit", "Infrastruktur berkembang", "Tantangan akses dan konflik lahan")),
           ("Papua", ("Konflik bersenjata aktif", "Keragaman kultural", "Infrastruktur sangat terbatas", "Konteks paling menantang")),
           ("Sumatra", ("Perkebunan", "Kepadatan penduduk lebih tinggi", "Dinamika sosial kompleks", "Kapasitas pemda lebih baik")))
    sw = (tw - 0.24) / 3
    for j, (nm, it) in enumerate(tip):
        sx = X0 + 0.12 + j * sw
        DI.kotak_isi(s, sx + 0.04, y0 + 0.04, sw - 0.08, 0.32, nm, (HJ1, MRN1, BIRU1)[j], uk=10)
        butir_isi(s, sx, sw, y0 + 0.42, by + bh - 0.06, list(it), uk=9, gaya="cek", pisah=False, tambah=10)
    x2 = X0 + tw + 0.14
    w2 = 2.6
    kb(s, x2, by, w2, bh, "6  Fokus pengamatan", "lucide:microscope", "merah",
       [("RQ1", "faktor kritis kesiapan", "i"), ("RQ2", "model pengembangan yang integratif", "i"),
        ("RQ3", "hambatan dan strategi mitigasi", "i")], uk=9.5, gaya=None, hk=0.34, ukj=11, tambah=10)
    x3 = x2 + w2 + 0.14
    w3 = X1 - x3
    y0 = DI.kartu(s, x3, by, w3, bh, "7  Domain kesiapan", ik="lucide:layers", warna="biru", hk=0.34, uk=11)
    dom = ("Doctrine", "Organization", "Training", "Materiel", "Leadership", "Personnel", "Facilities", "Policy")
    gw = (w3 - 0.24) / 2
    gh = (by + bh - y0 - 0.1) / 4
    for j, t in enumerate(dom):
        DI.kotak_isi(s, x3 + 0.12 + (j % 2) * gw + 0.03, y0 + 0.03 + (j // 2) * gh, gw - 0.06, gh - 0.08, t,
                     (HJ1, MRN1)[(j // 2 + j) % 2], uk=9)
    return s


def t16_kumpul():
    s = DI.slide(4, "Hasil Pengumpulan Data Kualitatif dan Kuantitatif",
                 DI.hl(("Data kualitatif dan kuantitatif ", False), ("berpadu dalam enam langkah", True),
                       (" menuju model kesiapan", False)), SUMBER)
    kol = kolom(3, gap=0.18)
    yb = 6.0
    x, w = kol[0]
    kb(s, x, Y0, w, yb - Y0, "1  Data kualitatif", "lucide:microscope", "hijau",
       [("Teknik", "wawancara mendalam, FGD, dan telaah dokumen", "i"),
        ("Informan", "Kemhan; Mabes TNI dan TNI AD (Sopsad, Srena, Staf Teritorial, Pussenif, Pusterad); komando kewilayahan; satuan; akademisi dan pakar; BNPB dan BSSN", "i"),
        ("Fokus data", "faktor pembentuk kesiapan, tantangan implementasi, kesenjangan kesiapan aktual, kebutuhan kapabilitas", "i"),
        ("Analisis", "analisis tematik dengan NVivo 15", "i"),
        ("Keluaran", "dimensi, indikator, dan model konseptual awal", "i")], uk=10, gaya=None, hk=0.38, ukj=12, tambah=15)
    x, w = kol[1]
    kb(s, x, Y0, w, yb - Y0, "2  Data kuantitatif", "lucide:list-checks", "biru",
       [("Instrumen", "kuesioner dari hasil tahap kualitatif", "i"),
        ("Responden", "pembina Yonif TP; perwira menengah pada operasi, latihan, dan pembinaan teritorial; komandan dan staf satuan; perencana kebijakan", "i"),
        ("Fokus data", "persepsi, tingkat kesiapan, dan hubungan antarvariabel", "i"),
        ("Analisis", "PLS-SEM", "i"), ("Keluaran", "model yang terkonfirmasi empiris", "i")],
       uk=10, gaya=None, hk=0.38, ukj=12, tambah=15)
    x, w = kol[2]
    kb(s, x, Y0, w, yb - Y0, "3  Integrasi hasil", "lucide:layers", "merah",
       [("Eksplorasi kualitatif", "menggali fenomena, konteks, dan makna"),
        ("Perumusan dimensi dan indikator", "menetapkan konstruk, indikator, dan hipotesis"),
        ("Survei kuantitatif", "mengumpulkan data dengan kuesioner"),
        ("Analisis PLS-SEM", "menguji model struktural dan pengukuran"),
        ("Integrasi sistemik (SSM, Vensim)", "memodelkan sistem dan simulasi skenario"),
        ("Model pengembangan kesiapan", "model integratif, adaptif, dan implementatif")], uk=9.5, gaya="no", hk=0.38, ukj=12, tambah=10)
    DI.strip(s, X0, 6.12, X1 - X0, 0.75, "Lokasi dan waktu",
             "Jawa, Sumatra, Kalimantan, dan Sulawesi; November 2025 sampai November 2026.", uk=12.5, label_w=2.4)
    return s


def t17_nvivo():
    s = DI.slide(4, "Pengolahan Data Wawancara dengan NVivo 15",
                 DI.hl(("NVivo 15 mengubah data wawancara yang kompleks menjadi ", False), ("tema dan temuan yang sistematis", True)),
                 SUMBER)
    yb = 5.55
    w1 = 3.3
    kb(s, X0, Y0, w1, yb - Y0, "1  Fungsi NVivo 15", "lucide:layers", "hijau",
       ["Mengelola dan mengorganisasi data wawancara, FGD, RTD, observasi, dan dokumen.",
        "Mendukung coding, query, memo, dan visualisasi data.", "Membantu menemukan pola, hubungan, dan kecenderungan tema.",
        "Menjaga transparansi, keteraturan, dan ketertelusuran analisis."], uk=9.5, hk=0.36, ukj=11.5, tambah=10)
    x2 = X0 + w1 + 0.14
    w2 = 5.0
    kb(s, x2, Y0, w2, yb - Y0, "2  Tahap pengolahan data", "lucide:list-checks", "merah",
       [("Impor dan manajemen data", "transkrip wawancara, catatan lapangan, PDF, audio, video", "i"),
        ("Node dan codebook awal", "tema awal dari rumusan masalah dan temuan lapangan", "i"),
        ("Open coding", "identifikasi unit makna penting", "i"),
        ("Axial coding", "menghubungkan kategori dan subtema", "i"),
        ("Query analysis", "word frequency, text search, coding query, matrix coding", "i"),
        ("Visualisasi", "mind map, project map, hierarchy chart, cluster analysis", "i"),
        ("Interpretasi dan sintesis", "merumuskan tema akhir dan model kesiapan Yonif TP", "i")], uk=9.5, gaya="no", hk=0.36,
       ukj=11.5, tambah=10)
    x3 = x2 + w2 + 0.14
    kb(s, x3, Y0, X1 - x3, yb - Y0, "3  Contoh tema wawancara", "lucide:users", "biru",
       ["Koordinasi lintas sektor", "Karakter wilayah dan konteks pulau besar", "Komunikasi sosial", "Respons bencana",
        "Deteksi dini konflik", "Aksesibilitas dan logistik", "Sinergi Pemda dan TNI", "Model kesiapan berbasis kebutuhan daerah"],
       uk=9.5, hk=0.36, ukj=11.5, tambah=10)
    pil_baris(s, X0, 5.67, X1 - X0, 0.55, "4  Sumber data", ("Wawancara mendalam", "RTD dan FGD", "Observasi lapangan",
                                                            "Telaah dokumen", "Catatan lapangan dan memo"), uk=9.5, label_w=1.6)
    pil_baris(s, X0, 6.32, X1 - X0, 0.55, "5  Keluaran", ("Tema terstruktur dan tervalidasi", "Perbandingan antarinforman dan lokasi",
                                                         "Peta hubungan antarkonsep", "Dasar model kesiapan Yonif TP"),
              uk=9.5, label_w=1.6)
    return s


def t19_integrasi():
    s = DI.slide(4, "Integrasi Hasil Pengolahan Data Kualitatif dan Kuantitatif",
                 DI.hl(("Tiga tahap pengolahan data bermuara pada ", False), ("model kesiapan yang integratif dan adaptif", True)),
                 SUMBER)
    kol = kolom(3, gap=0.18)
    yb = 5.75
    x, w = kol[0]
    y0 = DI.kartu(s, x, Y0, w, yb - Y0, "1  Hasil data kualitatif", ik="lucide:microscope", warna="hijau", hk=0.38, uk=12)
    butir_isi(s, x, w, y0, yb - 1.25,
              [("Sumber", "wawancara mendalam, FGD, dan telaah dokumen", "i"),
               ("Analisis", "NVivo 15 dengan open, axial, dan selective coding serta analisis tematik", "i"),
               ("Keluaran", "dimensi, indikator, variabel kunci, dan model konseptual awal", "i")], uk=9.5, gaya=None, tambah=10)
    teks(s, x + 0.12, yb - 1.22, w - 0.24, 0.25, "DIMENSI UTAMA HASIL KUALITATIF", uk=8.5, tebal=True, warna=MRN1)
    dim = ("Personel/SDM", "Latihan", "Materiil", "Logistik", "Doktrin dan SOP", "C2", "Interoperabilitas", "OMSP/stabilisasi")
    gw = (w - 0.24) / 4
    for j, t in enumerate(dim):
        DI.kotak_isi(s, x + 0.12 + (j % 4) * gw + 0.02, yb - 0.95 + (j // 4) * 0.43, gw - 0.04, 0.37, t, HJ1, uk=8)
    x, w = kol[1]
    y0 = DI.kartu(s, x, Y0, w, yb - Y0, "2  Hasil data kuantitatif", ik="lucide:list-checks", warna="biru", hk=0.38, uk=12)
    butir_isi(s, x, w, y0, yb - 1.25,
              [("Instrumen", "kuesioner dari hasil tahap kualitatif", "i"),
               ("Analisis", "PLS-SEM: validitas, reliabilitas, arah dan signifikansi hubungan antarvariabel laten", "i"),
               ("Keluaran", "model yang terkonfirmasi empiris", "i")], uk=9.5, gaya=None, tambah=10)
    teks(s, x + 0.12, yb - 1.22, w - 0.24, 0.25, "MODEL STRUKTURAL", uk=8.5, tebal=True, warna=MRN1)
    DI.kotak_isi(s, x + 0.12, yb - 0.95, (w - 0.24) * 0.3, 0.8, "Personel, latihan, materiil, logistik", HJ1, uk=8)
    DI.panah_emas(s, x + 0.12 + (w - 0.24) * 0.3 + 0.03, yb - 0.7, w=0.16, h=0.3)
    DI.kotak_isi(s, x + 0.12 + (w - 0.24) * 0.36, yb - 0.95, (w - 0.24) * 0.28, 0.8, "Kesiapan Yonif TP", MRN1, uk=9)
    DI.panah_emas(s, x + 0.12 + (w - 0.24) * 0.645, yb - 0.7, w=0.16, h=0.3)
    DI.kotak_isi(s, x + 0.12 + (w - 0.24) * 0.7, yb - 0.95, (w - 0.24) * 0.3, 0.8, "Doktrin, C2, interoperabilitas, OMSP",
                 BIRU1, uk=8)
    x, w = kol[2]
    y0 = DI.kartu(s, x, Y0, w, yb - Y0, "3  Integrasi hasil (sistemik)", ik="lucide:layers", warna="merah", hk=0.38, uk=12)
    butir_isi(s, x, w, y0, yb - 1.25,
              [("Pendekatan", "systems thinking dengan Soft Systems Methodology dan Vensim", "i"),
               ("Analisis", "interaksi unsur kesiapan, aktor pembina, konteks pulau besar, feedback loops, dan mekanisme penguatan", "i"),
               ("Hasil", "model kesiapan yang integratif, adaptif, dan implementatif", "i")], uk=9.5, gaya=None, tambah=10)
    teks(s, x + 0.12, yb - 1.22, w - 0.24, 0.25, "MODEL SISTEM (VENSIM)", uk=8.5, tebal=True, warna=MRN1)
    vs = ("Personel", "Latihan dan pembinaan", "Sarana dan prasarana", "Kebijakan dan regulasi")
    gw = (w - 0.24) / 2
    for j, t in enumerate(vs):
        DI.kotak_isi(s, x + 0.12 + (j % 2) * gw + 0.02, yb - 0.95 + (j // 2) * 0.43, gw - 0.04, 0.37, t, (HJ1, BIRU1)[j % 2], uk=8.5)
    alur(s, X0, 5.9, X1 - X0, 0.55, ("Eksplorasi kualitatif", "Perumusan dimensi dan indikator", "Penyusunan instrumen",
                                     "Survei kuantitatif", "Analisis PLS-SEM", "Integrasi sistemik", "Model pengembangan kesiapan"),
         uk=8.5)
    teks(s, X0, 6.5, X1 - X0, 0.37, "Lokasi: Jawa, Sumatra, Kalimantan, dan Sulawesi.   Waktu: November 2025 sampai November 2026.",
         uk=10, tebal=True, warna=HJ1, rata="c", tengah="m")
    return s


def t20_interpretasi():
    s = DI.slide(4, "Interpretasi Data",
                 DI.hl(("Kesiapan Yonif TP merupakan ", False), ("sistem multidimensi", True),
                       (" yang harus dibina secara kontekstual dan adaptif", False)), SUMBER)
    kol = (("1  Interpretasi kualitatif", "lucide:microscope", "merah",
            ["Wawancara, FGD, dan telaah dokumen menunjukkan ancaman di pulau besar bersifat multidimensi dan kontekstual.",
             "Informan memandang kesiapan secara utuh: personel, latihan, materiil, logistik, doktrin, C2, interoperabilitas, dan OMSP.",
             "Satuan membutuhkan model kesiapan yang adaptif terhadap karakter wilayah, ancaman, dan kebutuhan pertahanan teritorial."]),
           ("2  Interpretasi kuantitatif", "lucide:list-checks", "biru",
            ["PLS-SEM menunjukkan dimensi kesiapan membentuk konstruk kesiapan Yonif TP secara empiris.",
             "Hubungan antarvariabel menunjukkan peran personel, latihan, materiil dan logistik, kebijakan, serta sarana prasarana.",
             "Model menjadi dasar pengukuran kesiapan yang terstruktur dan teruji."]),
           ("3  Integrasi temuan", "lucide:layers", "hijau",
            ["Kedua data menegaskan kesiapan Yonif TP harus integratif, adaptif, dan implementatif.",
             "Yonif TP menjalankan misi ganda: fungsi tempur, teritorial, dan pembangunan.",
             "Kesiapan tidak seragam; pembinaan menyesuaikan konteks tiap pulau besar."]),
           ("4  Makna strategis", "lucide:target", "emas",
            ["Model kesiapan Yonif TP memperkuat strategi pertahanan pulau besar.",
             "Model mendukung pengendalian wilayah, stabilisasi keamanan, perlindungan objek strategis, dan ketahanan wilayah.",
             "Temuan menjadi dasar perumusan model pengembangan kesiapan Yonif TP."]))
    cols = kolom(4, gap=0.16)
    yb = 5.45
    for i, (jd, ik, wr, bt) in enumerate(kol):
        x, w = cols[i]
        kb(s, x, Y0, w, yb - Y0, jd, ik, wr, bt, uk=10, hk=0.4, ukj=12, tambah=20)
    alur(s, X0, 5.57, X1 - X0, 0.42, ("Temuan kualitatif", "Konfirmasi kuantitatif", "Integrasi sistemik", "Model kesiapan Yonif TP"),
         uk=10)
    DI.strip(s, X0, 6.1, X1 - X0, 0.77, "Benang merah",
             "Kesiapan Yonif TP adalah sistem multidimensi yang perlu pembinaan kontekstual, adaptif, dan terintegrasi untuk "
             "strategi pertahanan pulau besar.", uk=12, label_w=2.2)
    return s


# =============================================================== Bab 4 Pembahasan
def t21_pembahasan():
    s = DI.slide(4, "Pembahasan",
                 DI.hl(("Model kesiapan Yonif TP ", False), ("valid, relevan, dan aplikatif", True),
                       (" untuk kebutuhan strategis pertahanan pulau besar", False)),
                 "Bahan sidang tertutup (2026); sinopsis disertasi, hlm. 37–41 (2026)")
    kol = kolom(3, gap=0.16)
    r1, r2 = 4.3, 6.1
    x, w = kol[0]
    kb(s, x, Y0, w, r1 - Y0, "1  Ringkasan temuan utama", "lucide:target", "merah",
       [("Kesiapan operasional", "bervariasi antarsatuan dan antarwilayah", "i"),
        ("Faktor penentu", "delapan dimensi internal ditambah adaptasi kewilayahan", "i"),
        ("Model integratif", "faktor internal dan eksternal, layak sebagai model", "i"),
        ("Konteks pulau besar", "geografi, sosial, dan ancaman menuntut pendekatan adaptif", "i"),
        ("Kebutuhan implementasi", "peta jalan, kelembagaan, dan sinergi lintas sektor", "i")],
       uk=9, gaya=None, hk=0.34, ukj=11, tambah=5)
    x, w = kol[1]
    kb(s, x, Y0, w, r1 - Y0, "2  Diskusi hasil kualitatif", "lucide:microscope", "hijau",
       [("Latihan", "belum merata; fasilitas dan anggaran masih terbatas", "i"),
        ("Personel", "kualitas dan motivasi baik; kompetensi teknologi dan operasi gabungan perlu naik", "i"),
        ("Logistik", "distribusi di wilayah kepulauan terkendala transportasi dan infrastruktur", "i"),
        ("Doktrin", "sudah ada, namun penerapan di lapangan belum optimal", "i"),
        ("Alutsista", "modernisasi berjalan, namun kebutuhan belum terpenuhi", "i")],
       uk=9, gaya=None, hk=0.34, ukj=11, tambah=5)
    x, w = kol[2]
    kb(s, x, Y0, w, r1 - Y0, "3  Integrasi hasil", "lucide:layers", "biru",
       ["Data kualitatif mendukung temuan kuantitatif.", "Faktor penting selaras dengan kendala utama di lapangan.",
        "Model relevan dengan konteks strategi pertahanan pulau besar.",
        "Integrasi menghasilkan rekomendasi yang lebih komprehensif dan aplikatif."], uk=9, hk=0.34, ukj=11, tambah=10)
    y2 = r1 + 0.12
    x, w = kol[0]
    kb(s, x, y2, w, r2 - y2, "4  Implikasi teoretis", "lucide:book-open", "biru",
       ["Memperkaya teori kesiapan militer dengan konteks strategis pulau besar.",
        "Mendukung Resource-Based View: kapabilitas internal memengaruhi kesiapan.",
        "Memperkuat teori sistem terbuka: lingkungan eksternal memengaruhi satuan.",
        "Menyumbang model kesiapan dari integrasi data kuantitatif dan kualitatif."], uk=9, hk=0.34, ukj=11, tambah=5)
    x, w = kol[1]
    kb(s, x, y2, w, r2 - y2, "5  Implikasi praktis", "lucide:shield-check", "hijau",
       ["Latihan berkelanjutan, kualitas dan kuantitas.", "Rekrutmen, pendidikan, dan pelatihan personel.",
        "Sistem logistik dan infrastruktur pendukung.", "Doktrin yang mengikuti ancaman dan teknologi.",
        "Modernisasi alutsista terencana dan bertahap; sinergi TNI, Pemda, K/L, dan masyarakat."],
       uk=9, hk=0.34, ukj=11, tambah=5)
    x, w = kol[2]
    kb(s, x, y2, w, r2 - y2, "6  Keberlanjutan model", "lucide:network", "emas",
       ["Monitoring dan evaluasi berkelanjutan", "Pengembangan kapasitas SDM", "Inovasi dan adaptasi teknologi",
        "Kolaborasi lintas sektor", "Dukungan kebijakan dan anggaran"], uk=9, hk=0.34, ukj=11, tambah=10)
    DI.strip(s, X0, 6.22, X1 - X0, 0.62, "Kesimpulan pembahasan",
             "Model memadukan faktor internal dan eksternal, menjawab kebutuhan strategis pertahanan pulau besar, dan "
             "bertumpu pada bukti empiris.", uk=11, label_w=2.6)
    return s


def t26_kesimpulan():
    s = DI.slide(5, "Kesimpulan",
                 DI.hl(("Kesiapan Yonif TP bersifat ", False), ("multidimensi, sistemik, dan kontekstual", True)),
                 "Bahan sidang tertutup (2026); sinopsis disertasi, hlm. 39–40 (2026)")
    kol = kolom(3, gap=0.22)
    yb = 6.0
    x, w = kol[0]
    kb(s, x, Y0, w, yb - Y0, "1  Faktor kritis kesiapan", "lucide:list-checks", "merah",
       [("Faktor kritis", "pemahaman karakter wilayah; deteksi dini dan stabilitas sosial; respons bencana dan darurat; "
                         "koordinasi lintas sektor dan interoperabilitas; komunikasi sosial dan penerimaan masyarakat; "
                         "kapabilitas internal satuan"),
        ("Delapan dimensi kapabilitas internal", "doktrin dan SOP, organisasi dan struktur, latihan dan kesiapan, materiil "
                                                 "dan alutsista, kepemimpinan, SDM dan personel, fasilitas dan "
                                                 "infrastruktur, kebijakan dan institusional"),
        "Kesiapan Yonif TP bersifat multidimensi, sistemik, dan kontekstual."], uk=10, gaya=None, hk=0.42, ukj=12.5, tambah=20)
    x, w = kol[1]
    kb(s, x, Y0, w, yb - Y0, "2  Model pengembangan kesiapan", "lucide:target", "hijau",
       ["Model bersifat kontekstual, adaptif, integratif, implementatif, terukur, dan berkelanjutan.",
        ("Siklus model", "pemetaan lingkungan strategis, penilaian faktor kritis dan dimensi, analisis kesenjangan "
                         "aktual dan ideal, prioritas kapabilitas, intervensi DOTMLPF-P, implementasi, evaluasi, umpan balik"),
        "Model memadukan fungsi tempur, teritorial, dan pembangunan."], uk=10, gaya=None, hk=0.42, ukj=12.5, tambah=20)
    x, w = kol[2]
    kb(s, x, Y0, w, yb - Y0, "3  Hambatan dan strategi mitigasi", "lucide:triangle-alert", "biru",
       [("Hambatan", "struktural dan regulatif; SDM dan latihan; geografis dan logistik; materiil dan fasilitas; sosial dan "
                     "penerimaan masyarakat; kelembagaan dan interoperabilitas"),
        ("Mitigasi jangka pendek", "audit kesiapan, pemetaan kesenjangan dan kompetensi, identifikasi kebutuhan logistik, "
                                   "penguatan koordinasi"),
        ("Mitigasi jangka menengah dan panjang", "harmonisasi doktrin dan SOP, latihan terpadu, logistik wilayah, "
                                                 "standardisasi kebijakan nasional, evaluasi kesiapan terintegrasi")],
       uk=10, gaya=None, hk=0.42, ukj=12.5, tambah=20)
    DI.strip(s, X0, 6.12, X1 - X0, 0.75, None,
             "Keberhasilan Yonif TP terlihat dari kemampuan satuan mempertahankan daya tempur, menjalankan fungsi teritorial "
             "dan pembangunan secara proporsional, serta menyesuaikan kapabilitas dengan ancaman tiap pulau besar.", uk=12.5)
    return s


def t27_saran():
    s = DI.slide(5, "Saran",
                 DI.hl(("Saran mencakup tiga arah: ", False), ("teoretis, praktis dan kebijakan, serta penelitian selanjutnya", True)),
                 "Bahan sidang tertutup (2026); sinopsis disertasi, hlm. 40–42 (2026)")
    kol = kolom(3, gap=0.2)
    yb = 5.75
    x, w = kol[0]
    kb(s, x, Y0, w, yb - Y0, "A  Saran teoretis", "lucide:book-open", "merah",
       ["Mengembangkan teori kesiapan militer sebagai kesiapan multidimensi berbasis wilayah dalam Manajemen Pertahanan.",
        "Memandang kesiapan sebagai proses berkelanjutan (siklus manajemen), bukan status statis.",
        "Mengkalibrasi standar nasional menurut karakter tiap pulau besar.",
        "Memakai model Yonif TP sebagai kerangka konseptual kajian Manajemen Pertahanan."], uk=10, hk=0.42, ukj=12.5, tambah=20)
    x, w = kol[1]
    y0 = DI.kartu(s, x, Y0, w, yb - Y0, "B  Saran praktis dan kebijakan", ik="lucide:landmark", warna="hijau", hk=0.42, uk=12.5)
    jk = (("Jangka pendek", "Harmonisasi kebijakan dan doktrin, penilaian kesiapan delapan dimensi, profil wilayah, pemetaan sosial, dukungan hukum.",
           "Kemhan, Mabes TNI, TNI AD, Kodam, Korem, Yonif TP, Pemda"),
          ("Jangka menengah", "Diklat terpadu multifungsi, manajemen talenta, pemenuhan materiil menurut tipologi wilayah, latihan interoperabilitas lintas sektor.",
           "TNI AD, lembaga pendidikan, Kodam, Pemda, Polri, BPBD"),
          ("Jangka panjang", "Pelembagaan evaluasi nasional, pembinaan kapabilitas siklus hidup, resiliensi logistik wilayah (pangan, air, kesehatan, energi).",
           "Kemhan, Mabes TNI, TNI AD, Pemda, K/L terkait"))
    hb = (yb - y0 - 0.06) / 3
    for j, (jd, isi, akt) in enumerate(jk):
        yy = y0 + j * hb
        DI.kotak_isi(s, x + 0.12, yy + 0.06, 1.55, 0.28, jd.upper(), (HJ1, BIRU1, MRN1)[j], uk=8.5)
        teks(s, x + 0.12, yy + 0.38, w - 0.24, hb - 0.62, isi, uk=9, warna=TEKS2, tengah="t", spasi=1.0)
        teks(s, x + 0.12, yy + hb - 0.25, w - 0.24, 0.22, [[("Aktor: ", {"tebal": True, "warna": MRN1}), (akt, {})]], uk=8.5,
             warna=TEKS2, tengah="m")
        if j < 2:
            DI.pemisah(s, x + 0.12, yy + hb - 0.01, w - 0.24)
    x, w = kol[2]
    kb(s, x, Y0, w, yb - Y0, "C  Penelitian selanjutnya", "lucide:microscope", "biru",
       ["Menguji model di Papua, Kalimantan, Sumatra, Sulawesi, dan Jawa.",
        "Mengembangkan Indeks Kesiapan Yonif TP: delapan dimensi dan faktor kontekstual wilayah.",
        "Mengkuantifikasi aspek kualitatif: adaptasi wilayah, komunikasi sosial, resiliensi logistik.",
        "Penelitian komparatif antarpulau dan longitudinal, sebelum dan sesudah intervensi.",
        "Studi hubungan kesiapan Yonif TP dengan kinerja pertahanan wilayah."], uk=10, hk=0.42, ukj=12.5, tambah=20)
    ring = (("Teoretis", "Kesiapan multidimensi berbasis wilayah sebagai paradigma Manajemen Pertahanan", MRN1),
            ("Praktis", "Harmonisasi doktrin, latihan terpadu, lalu pelembagaan nasional bertahap", HJ1),
            ("Riset", "Indeks Kesiapan Yonif TP dan penelitian komparatif lintas pulau besar", BIRU1))
    for j, (lb, isi, wr) in enumerate(ring):
        x, w = kol[j]
        panel(s, x, 5.87, w, 1.0)
        DI.kotak_isi(s, x + 0.08, 5.95, 1.1, 0.84, lb.upper(), wr, uk=9.5)
        teks(s, x + 1.28, 5.87, w - 1.38, 1.0, isi, uk=10, tebal=True, warna=HJ1, tengah="m", spasi=1.0)
    return s


# =============================================================== urutan
URUTAN = (
    DI.sampul, DI.s_komisi,
    T.bab(1, "Pendahuluan", (("lucide:file-text", "Latar belakang"), ("lucide:target", "Fokus penelitian"),
                             ("lucide:list-checks", "Rumusan masalah"), ("lucide:award", "Tujuan penelitian"),
                             ("lucide:lightbulb", "Manfaat penelitian"))),
    t03_latar, t04_ringkas, t05_dassein, t06_fokus,
    T.bab(2, "Tinjauan Pustaka", (("lucide:book-open", "Landasan teori"), ("lucide:file-text", "Penelitian terdahulu"),
                                  ("lucide:network", "Kerangka berpikir"))),
    t08_teori, t09_terdahulu, t10_kerangka,
    T.bab(3, "Metodologi Penelitian", (("lucide:layers", "Metode"), ("lucide:map-pin", "Tempat dan waktu"),
                                       ("lucide:users", "Pengumpulan data"), ("lucide:list-checks", "Analisis data"))),
    t12_metode, t13_analisis,
    T.bab(4, "Hasil dan Pembahasan", (("lucide:file-text", "Deskripsi data"), ("lucide:microscope", "Hasil kualitatif"),
                                      ("lucide:list-checks", "Hasil kuantitatif"), ("lucide:layers", "Interpretasi"),
                                      ("lucide:target", "Pembahasan"))),
    T.hasil(t15_objek), T.hasil(t16_kumpul), T.hasil(t17_nvivo), T.hasil(T.s_pohon), T.hasil(t19_integrasi),
    T.hasil(t20_interpretasi),
    T.bahas(t21_pembahasan), T.bahas(DI.s_siklus), T.bahas(DI.s_arsitektur), T.bahas(T.K.s_kaya),
    T.bab(5, "Kesimpulan dan Saran", (("lucide:list-checks", "Kesimpulan"), ("lucide:lightbulb", "Saran"),
                                      ("lucide:target", "Implikasi"))),
    t26_kesimpulan, t27_saran, DI.s_terima,
)

if __name__ == "__main__":
    for f in URUTAN:
        f()
    prs.save(sys.argv[1])
    print(sys.argv[1], len(prs.slides._sldIdLst), "slide")
