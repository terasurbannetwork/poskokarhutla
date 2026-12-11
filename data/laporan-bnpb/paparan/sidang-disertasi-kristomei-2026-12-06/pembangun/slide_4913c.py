"""Slide 4.9.1.3 diperkaya (pemilik 7 Des 2026: "bisa diperkaya lagi ga informasinya").
Kiri: Gambar 4.21 + strip tiga kesenjangan. Kanan: empat simpul model (peran dan fakta dari naskah) + empat faktor penentu."""
import os, sys, tempfile
from deck_isi import *  # noqa: F401,F403
import deck_isi as DI
from slide_4913 import NASKAH

DI.HAL[0] = 0
IMG_MODEL = os.path.join(os.environ.get("SCRATCH", os.path.join(tempfile.gettempdir(), "claude/s/424744915949/scratchpad")), "bangun/img/model_421.png")
Y0, YB = 2.3, 6.87


def s_kaya():
    s = DI.slide(4, "Kolaborasi Yonif TP dengan Multikomponen dalam Kerangka Sishankamrata",
                 DI.hl(("Yonif TP, Komcad, Korps Kadet RI, dan industri pertahanan ", False), ("saling menopang", True),
                       (" dalam pertahanan pulau besar", False)),
                 "Disertasi, Subbab 4.9.1.3 dan Gambar 4.21 (2026); UU 23/2019")
    # --- kiri: model
    mx, mw = 0.5, 6.2
    iw = mw - 0.2
    ih = iw * 608 / 1079
    mh = ih + 0.2
    panel(s, mx, Y0, mw, mh)
    gambar(s, IMG_MODEL, mx + 0.1, Y0 + 0.1, w=iw, h=ih)
    # strip tiga kesenjangan di bawah model
    sy = Y0 + mh + 0.15
    sh = YB - sy
    panel(s, mx, sy, mw, sh)
    # label merah di kiri, tiga kolom sama lebar dipisah garis emas
    lw_ = 1.1
    lb = kotak(s, mx + 0.045, sy + 0.045, lw_, sh - 0.09, isi=MRN1)
    gradien(lb, [(0, MRN2), (1, MRN0)], 90)
    tb = teks(s, mx + 0.045, sy + 0.045, lw_, sh - 0.09, [[("TIGA", {})], [("KESENJANGAN", {})], [("STRUKTURAL", {})]], uk=10, tebal=True,
              warna=EM_T, rata="c", tengah="m", spasi=1.0)
    gap = (("Daya tempur", "latihan, alutsista"), ("Cakupan Komcad", "per pulau besar"),
           ("Logistik amunisi", "bergantung Jawa"))
    x0 = mx + 0.045 + lw_
    cw = (mx + mw - 0.045 - x0) / 3
    for i, (jd, isi) in enumerate(gap):
        x = x0 + i * cw
        if i:
            emas(s, x, sy + 0.16, 0.015, sh - 0.32, sudut=0, stops=KILAP_D)
        DI.lencana_no(s, x + 0.08, sy + (sh - 0.28) / 2, i + 1, d=0.28)
        teks(s, x + 0.42, sy, cw - 0.44, sh, [[(jd, {"tebal": True, "warna": MRN1})], [(isi, {})]],
             uk=10.5, warna=TEKS2, tengah="m", spasi=1.0)
    # --- kanan: empat simpul model
    rx = mx + mw + 0.2
    rw = W - 0.5 - rx
    simpul = (("Yonif TP", "lucide:shield-check", "hijau",
               "Satuan tetap yang hadir di setiap kabupaten/kota. Selain unsur tempur, ada kompi pertanian, peternakan, dan konstruksi. Kehadirannya sendiri menimbulkan efek penangkalan."),
              ("Komponen Cadangan", "lucide:users", "emas",
               "UU 23/2019 menjadi dasarnya. Saat bencana, Komcad menambah tenaga, membawa keahlian sipil (insinyur, medis, pertanian), dan menjembatani Yonif TP dengan warga setempat."),
              ("Korps Kadet RI", "lucide:graduation-cap", "biru",
               "Aktif sejak 5 Juli 2026. Menyiapkan generasi muda sadar bela negara sebagai calon anggota Komcad dan pemimpin masyarakat. Kadet magang dan berlatih bersama Yonif TP."),
              ("Industri pertahanan", "lucide:hammer", "merah",
               "Industri pertahanan kini menumpuk di Jawa. Penelitian ini mengusulkan depot munisi dan bengkel alutsista di Batam, Palembang, IKN, Bontang, Makassar, Jayapura, dan Merauke."))
    gx = 0.16
    kw = (rw - gx) / 2
    kh = 1.52
    for i, (jd, ik, wr, isi) in enumerate(simpul):
        x = rx + (i % 2) * (kw + gx)
        y = Y0 + (i // 2) * (kh + 0.1)
        yy = DI.kartu(s, x, y, kw, kh, jd, ik=ik, warna=wr, hk=0.36, uk=12)
        teks(s, x + 0.14, yy, kw - 0.28, y + kh - yy - 0.05, isi, uk=10.5, warna=TEKS2, tengah="m", spasi=0.95)
    # --- kanan bawah: empat faktor penentu
    fy = Y0 + 2 * kh + 0.1 + 0.12
    fh = YB - fy
    y2 = DI.kartu(s, rx, fy, rw, fh, "Empat faktor penentu efektivitas", ik="lucide:target", warna="merah", hk=0.38, uk=12.5)
    faktor = ("Kejelasan mandat dan koordinasi komando", "Kompetensi multidisiplin personel",
              "Kecukupan sumber daya dan logistik", "Modal sosial dan kepercayaan")
    fw2 = (rw - 0.2) / 2
    rh = (fy + fh - y2 - 0.04) / 2
    for i, t in enumerate(faktor):
        x = rx + 0.12 + (i % 2) * fw2
        yy = y2 + (i // 2) * rh
        DI.lencana_no(s, x, yy + (rh - 0.32) / 2, i + 1, d=0.32)
        teks(s, x + 0.4, yy, fw2 - 0.46, rh, t, uk=11, warna=TEKS2, tengah="m", spasi=0.95)
    s.notes_slide.notes_text_frame.text = (
        "[Tunjuk Gambar 4.21.] Model ini menggambarkan kolaborasi Yonif TP dengan multikomponen dalam sistem pertahanan "
        "pulau besar. Yonif TP adalah kekuatan teritorial organik di pulau besar. Hubungannya dengan Komponen Cadangan "
        "berupa pembinaan dan rekrutmen; dengan Korps Kadet Republik Indonesia berupa mentor dan lapangan praktik; "
        "Komponen Cadangan menyumbang perwira cadangan; industri pertahanan yang didesentralisasi memasok alutsista "
        "lokal dan terhubung dengan KKRI lewat inovasi teknologi. Keempatnya bertemu di pertahanan pulau besar "
        "Sumatera, Kalimantan, Sulawesi, dan Papua.\n\n"
        "[Tunjuk empat kartu simpul.] Yonif TP hadir permanen di tiap kabupaten/kota dengan kompi pertanian, "
        "peternakan, dan konstruksi, dan menimbulkan penangkalan berbasis kehadiran. Komponen Cadangan diatur UU "
        "23/2019; dalam OMSP perannya tiga: menambah tenaga saat bencana besar, membawa keahlian sipil yang tidak ada "
        "di Yonif TP, dan menjadi jembatan budaya dengan masyarakat setempat. Korps Kadet RI aktif sejak 5 Juli 2026 "
        "sebagai jalur pembentukan kesadaran bela negara yang kelak menjadi sumber Komcad dan pemimpin masyarakat; "
        "kadet mendapat magang dan latihan gabungan di Yonif TP. Industri pertahanan perlu didesentralisasi: depot "
        "munisi dan fasilitas perawatan alutsista di Batam dan Karimun, Palembang dan Dumai, IKN dan Bontang, Makassar, "
        "serta Jayapura dan Merauke.\n\n"
        "[Tunjuk strip kesenjangan.] Tanpa menutup kesenjangan logistik amunisi, Yonif TP yang terlatih dan Komcad yang "
        "terkonsolidasi berisiko terhenti di tengah konflik bila jalur pasokan dari Jawa terputus.\n\n" + NASKAH)
    return s


if __name__ == "__main__":
    s_kaya()
    prs.save(sys.argv[1])
    print(sys.argv[1], len(prs.slides._sldIdLst), "slide")
