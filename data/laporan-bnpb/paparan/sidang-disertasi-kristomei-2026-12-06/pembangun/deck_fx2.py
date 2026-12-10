"""Revisi 20: baseline fx (Bang Ghozi 7 Des 2026) ditambah enam hal dari Revisi 15 atas permintaan pemilik:
slide Novelty Penelitian, Peta Tema NVivo 15, Interpretasi Data, Temuan dan Implikasi,
serta Kesimpulan dan Saran di dua slide terpisah."""
import sys
import deck_fx as X
import deck_tertutup as T
import deck_isi as DI

DI.HAL[0] = 0
DI.BAB_ISI = (("Pendahuluan", "Latar belakang; das sein, das sollen, research gap; novelty; rumusan masalah dan tujuan", "4–7"),
              ("Landasan Teori", "Grand, middle, dan applied theory; kerangka berpikir", "8–9"),
              ("Metodologi", "Pendekatan dan desain, populasi dan sampel, teknik pengumpulan dan analisis data", "10"),
              ("Hasil Penelitian", "NVivo, PLS-SEM, integrasi, temuan, model, pentahapan, rasio personel, penangkalan, hambatan, kolaborasi", "11–29"),
              ("Kesimpulan dan Saran", "Kesimpulan penelitian; saran untuk kebijakan nasional, pelaksanaan di wilayah, pendidikan dan penelitian", "30–31"))

URUTAN = (
    X.sampul_fx, DI.s_komisi, DI.s_daftar,
    X.s_latar_fx, DI.s_dassein, T.s_novelty, DI.s_rumusan,
    DI.s_teori, DI.s_kerangka,
    DI.s_metode,
    DI.s_profil, DI.s_nvivo, T.s_pohon, DI.s_dimensi, DI.s_pls, DI.s_orde,
    DI.s_integrasi, T.s_interpretasi, T.s_pembahasan,
    DI.s_model, DI.s_pengembangan, DI.s_siklus, DI.s_pentahapan, DI.s_arsitektur,
    DI.s_asean, DI.s_proyeksi, DI.s_tangkal, DI.s_hambatan, T.K.s_kaya,
    T.s_kesimpulan2, T.s_saran, DI.s_terima,
)

if __name__ == "__main__":
    for f in URUTAN:
        f()
    DI.prs.save(sys.argv[1])
    print(sys.argv[1], len(DI.prs.slides._sldIdLst), "slide")
