"""Revisi 22: deck_fx3 + slide Das Sein tiga kolom (Das Sein, Das Sollen, Novelty), tanpa research gap."""
import sys
import deck_fx3 as F3
import deck_isi as DI
from deck_isi import *  # noqa: F401,F403


def s_dassein3():
    s = DI.slide(1, "Das Sein, Das Sollen, dan Novelty Penelitian",
                 DI.hl(("Tiga kebaruan penelitian ", True),
                       ("menjembatani kondisi faktual dan kondisi ideal kesiapan Yonif TP", False)), "Sinopsis disertasi (2026)")
    sein = ["Indonesia sebagai negara kepulauan menghadapi ancaman militer, nonmiliter, hibrida, dan gray zone threats.",
            "Yonif TP mengemban fungsi tempur, teritorial, dan pembangunan sekaligus, tetapi kesiapan aktualnya belum sepenuhnya optimal.",
            "Kesenjangan masih ada pada doktrin, organisasi, SDM, alutsista, sarana prasarana, latihan, dan interoperabilitas.",
            "Sumatera, Kalimantan, Sulawesi, Papua, dan Jawa berbeda karakter ancamannya, sehingga kesiapan yang seragam berisiko kurang efektif."]
    sollen = ["TNI AD memerlukan model kesiapan Yonif TP yang kontekstual, adaptif, terukur, dan aplikatif untuk strategi pertahanan pulau besar.",
              "Model kesiapan memadukan fungsi tempur, teritorial, dan pembangunan sesuai dinamika ancaman dan wilayah.",
              "Pembinaan kesiapan mencakup doktrin, organisasi, SDM, alutsista, sarana prasarana, latihan, dan interoperabilitas lintas sektor.",
              "Model menjadi rujukan pembinaan satuan TNI AD dan instrumen kebijakan pertahanan wilayah berbasis pertahanan semesta."]
    nov = (("A", "Novelty konseptual", "Model kesiapan Yonif TP berbasis strategi pertahanan pulau besar, sesuai karakter ancaman dan konteks tiap pulau besar."),
           ("B", "Novelty metodologis", "Mixed methods sequential exploratory memadukan temuan kualitatif dan kuantitatif dalam satu model kesiapan satuan."),
           ("C", "Novelty praktis", "Model menjadi policy tool dan acuan pembinaan Yonif TP yang adaptif dan implementatif bagi TNI AD serta pemangku kepentingan."))
    cw, gap, y, h = 3.95, 0.24, 2.3, 3.62
    for i, (jd, sub, wr, ik, butir) in enumerate((
            ("Das sein", "Kondisi faktual saat ini", "merah", "lucide:microscope", sein),
            ("Das sollen", "Kondisi ideal yang diharapkan", "hijau", "lucide:target", sollen))):
        x = 0.5 + i * (cw + gap)
        y0 = DI.kartu(s, x, y, cw, h, "", warna=wr, hk=0.66)
        DI.ikon_gbr(s, ik, x + 0.2, y + 0.17, 0.34, "E3C25E")
        DI.teks(s, x + 0.65, y + 0.07, cw - 0.75, 0.33, jd, uk=15, tebal=True, warna="FFFFFF", tengah="m")
        DI.teks(s, x + 0.65, y + 0.38, cw - 0.75, 0.26, sub, uk=11, warna="F1E6C8", tengah="m")
        yy = y0 + 0.06
        tot = sum(len(b) + 60 for b in butir)
        for j, b in enumerate(butir):
            hb = (h - 0.75 - 0.08) * (len(b) + 60) / tot
            DI.lencana_no(s, x + 0.15, yy + (hb - 0.38) / 2, j + 1, d=0.34)
            DI.teks(s, x + 0.6, yy, cw - 0.72, hb - 0.05, b, uk=11, warna=DI.TEKS2, spasi=0.95, tengah="m")
            if j < len(butir) - 1: DI.pemisah(s, x + 0.15, yy + hb - 0.04, cw - 0.3)
            yy += hb
        DI.panah_emas(s, x + cw + 0.01, y + h / 2 - 0.2, w=0.22, h=0.4)
    x = 0.5 + 2 * (cw + gap)
    y0 = DI.kartu(s, x, y, cw, h, "", warna="emas", hk=0.66)
    DI.ikon_gbr(s, "lucide:lightbulb", x + 0.2, y + 0.17, 0.34, "E3C25E")
    DI.teks(s, x + 0.65, y + 0.07, cw - 0.75, 0.33, "Novelty penelitian", uk=15, tebal=True, warna="FFFFFF", tengah="m")
    DI.teks(s, x + 0.65, y + 0.38, cw - 0.75, 0.26, "Kebaruan utama disertasi", uk=11, warna="F1E6C8", tengah="m")
    hb = (h - 0.75 - 0.08) / 3
    yy = y0 + 0.06
    for j, (hrf, jd, isi) in enumerate(nov):
        DI.lencana_no(s, x + 0.15, yy + 0.04, hrf, d=0.34)
        DI.teks(s, x + 0.6, yy, cw - 0.72, 0.26, jd, uk=11.5, tebal=True, warna=DI.HJ1)
        DI.teks(s, x + 0.6, yy + 0.27, cw - 0.72, hb - 0.32, isi, uk=10.5, warna=DI.TEKS2, spasi=0.95)
        if j < 2: DI.pemisah(s, x + 0.15, yy + hb - 0.04, cw - 0.3)
        yy += hb
    DI.strip(s, 0.5, 6.08, DI.W - 1.0, 0.8, "Benang merah penelitian",
             "Penelitian ini menjembatani kondisi faktual dan kondisi ideal kesiapan Yonif TP lewat model yang kontekstual, adaptif, dan implementatif untuk strategi pertahanan pulau besar.",
             uk=13, label_w=2.9)
    return s


URUTAN = tuple(s_dassein3 if f is DI.s_dassein else f for f in F3.URUTAN)

if __name__ == "__main__":
    for f in URUTAN: f()
    DI.prs.save(sys.argv[1]); print(sys.argv[1], len(DI.prs.slides), "slide")
