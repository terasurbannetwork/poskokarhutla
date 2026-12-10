"""Satu slide Subbab 4.9.1.3 disertasi: Kolaborasi Yonif TP dengan Multikomponen dalam Kerangka Sishankamrata.
Gaya Gading Komando seperti deck sidang, tanpa KRIS. Isi dari naskah sidang terbuka 21112026, Tabel 4.13."""
import sys
from deck_isi import *  # noqa: F401,F403
import deck_isi as DI

DI.HAL[0] = 0


def s_kolaborasi():
    s = DI.slide(4, "Kolaborasi Yonif TP dengan Multikomponen dalam Kerangka Sishankamrata",
                DI.hl(("Efektivitas Yonif TP bergantung pada ", False), ("kualitas kolaborasi", True),
                     (" dengan Komcad, Korps Kadet RI, dan masyarakat", False)),
                "Disertasi, Subbab 4.9.1.3 dan Tabel 4.13 (2026)")
    # --- matriks Tabel 4.13
    kepala = ("Dimensi", "Yonif TP", "Komponen Cadangan", "Korps Kadet RI", "Elemen masyarakat")
    baris = (("Peran utama", "Ujung tombak OMSP, pelaksana langsung", "Force multiplier, cadangan kapasitas",
              "Regenerasi kepemimpinan", "Legitimasi sosial, kecerdasan lokal"),
             ("Kehadiran", "Permanen di wilayah teritorial", "Aktif saat mobilisasi", "Pelatihan di wilayah",
              "Permanen, melekat di komunitas"),
             ("Kontribusi", "Respons cepat, logistik, disiplin", "Kompetensi teknis, augmentasi tenaga",
              "Kolaborasi sipil-militer", "Kepercayaan, jaringan informasi"),
             ("Tantangan", "Ketegangan mandat ganda", "Kesiapan mobilisasi tidak menentu",
              "Kesiapan mobilisasi tidak menentu", "Kelompok masyarakat beragam"),
             ("Kunci efektivitas", "Kompetensi multidisiplin personel", "Latihan yang selaras tujuan",
              "Latihan yang selaras tujuan", "Modal sosial dan kepercayaan"))
    tw = 8.45
    DI.tabel_std(s, 0.5, 2.3, tw, 2.95, kepala, baris, (1.45, 1.75, 1.75, 1.75, 1.75), ("l", "l", "l", "l", "l"),
                kepala_h=0.42, uk=11, sorot=(4,))
    # --- empat faktor penentu
    fx, fw = 0.5 + tw + 0.2, W - 1.0 - tw - 0.2
    y0 = DI.kartu(s, fx, 2.3, fw, 2.95, "Empat faktor penentu", ik="lucide:target", warna="merah", hk=0.46, uk=14)
    faktor = ("Kejelasan mandat dan kerangka koordinasi komando",
              "Kompetensi multidisiplin personel",
              "Kecukupan sumber daya dan dukungan logistik",
              "Modal sosial dan kepercayaan antarkomponen")
    rh = (2.3 + 2.95 - y0 - 0.08) / len(faktor)
    for i, t in enumerate(faktor):
        yy = y0 + 0.02 + i * rh
        DI.lencana_no(s, fx + 0.22, yy + (rh - 0.4) / 2, i + 1, d=0.4)
        teks(s, fx + 0.75, yy, fw - 0.9, rh, t, uk=12.5, warna=TEKS2, tengah="m", spasi=1.0)
        if i < len(faktor) - 1:
            DI.pemisah(s, fx + 0.22, yy + rh - 0.01, fw - 0.44)
    # --- baris bawah: OMP dan dua kasus OMSP
    by, bh = 5.42, 1.45
    lw = 6.1
    y1 = DI.kartu(s, 0.5, by, lw, bh, "Dalam OMP: tiga kesenjangan struktural", ik="lucide:triangle-alert", warna="biru",
                 hk=0.42, uk=13)
    gap = (("Kapabilitas tempur", "latihan dan alutsista Yonif TP"),
           ("Cakupan Komcad", "rekrutmen per pulau besar"),
           ("Logistik amunisi", "industri pertahanan terpusat di Jawa"))
    cw = (lw - 0.3) / 3
    for i, (jd, isi) in enumerate(gap):
        x = 0.65 + i * cw
        DI.lencana_no(s, x, y1 + (by + bh - y1 - 0.38) / 2, i + 1, d=0.38)
        teks(s, x + 0.46, y1, cw - 0.52, by + bh - y1 - 0.04, [[(jd, {"tebal": True, "warna": MRN1})], [(isi, {})]],
             uk=11.5, warna=TEKS2, tengah="m", spasi=1.0)
    kx, kw = 0.5 + lw + 0.2, W - 1.0 - lw - 0.2
    y2 = DI.kartu(s, kx, by, kw, bh, "Dalam OMSP: pelajaran dua Yonif TP", ik="lucide:map-pin", warna="hijau",
                 hk=0.42, uk=13)
    kasus = (("885/Belibis Putih", "kebakaran di Bojonegoro; koordinasi langsung dengan aparat desa, polisi, dan warga "
              "tanpa aktivasi Komcad."),
             ("855/Raksaka Dharma", "jembatan gotong royong; Yonif TP, Babinsa, aparat desa, dan warga bergerak bersama."))
    kh = (by + bh - y2 - 0.04) / 2
    for i, (jd, isi) in enumerate(kasus):
        yy = y2 + i * kh
        DI.bulat_ikon(s, "lucide:triangle-alert" if i == 0 else "lucide:construction", kx + 0.2, yy + (kh - 0.36) / 2, 0.36)
        teks(s, kx + 0.68, yy, kw - 0.82, kh, [[("Yonif TP " + jd + ": ", {"tebal": True, "warna": MRN1}), (isi, {})]],
             uk=11.5, warna=TEKS2, tengah="m", spasi=1.0)
    s.notes_slide.notes_text_frame.text = NASKAH
    return s


NASKAH = (
    "Subbab 4.9.1.3 membahas kolaborasi Yonif TP dengan multikomponen dalam kerangka Sishankamrata. Pertahanan negara "
    "tidak hanya bertumpu pada kekuatan militer; Yonif TP berada di simpul yang menghubungkan komponen utama dengan "
    "Komponen Cadangan, Korps Kadet Republik Indonesia, pemerintah daerah, dan masyarakat.\n\n"
    "[Tunjuk matriks.] Matriks ini merangkum Tabel 4.13. Yonif TP adalah ujung tombak OMSP yang hadir permanen di "
    "wilayah. Komponen Cadangan menjadi pengganda kekuatan saat dimobilisasi, membawa keahlian teknis sipil seperti "
    "insinyur, tenaga medis, dan ahli pertanian. Korps Kadet RI menjamin regenerasi kepemimpinan yang paham OMSP. "
    "Elemen masyarakat memberi yang tidak bisa diberikan komponen militer mana pun: legitimasi sosial dan pengetahuan "
    "lokal. Baris terakhir, kunci efektivitas, berbeda untuk tiap komponen: kompetensi multidisiplin bagi Yonif TP, "
    "latihan yang tujuan, kegiatan, dan penilaiannya selaras bagi Komcad dan kadet, serta kepercayaan timbal balik "
    "dengan masyarakat.\n\n"
    "[Tunjuk kartu empat faktor.] Sintesis analisis dan studi kasus menghasilkan empat faktor penentu: kejelasan "
    "mandat dan kerangka koordinasi komando, kompetensi multidisiplin personel, kecukupan sumber daya dan logistik, "
    "serta modal sosial dan kepercayaan antarkomponen.\n\n"
    "[Tunjuk kartu OMP.] Dalam operasi militer perang, efektivitas doktrin Perisai Trisula Nusantara di pulau besar "
    "bergantung pada tiga kesenjangan: kapabilitas tempur Yonif TP, cakupan geografis Komcad, dan kemandirian logistik "
    "amunisi karena industri pertahanan masih terpusat di Jawa. Tanpa kesenjangan ketiga diatasi, dua pilar pertama "
    "berisiko terhenti bila jalur pasokan dari Jawa terputus.\n\n"
    "[Tunjuk kartu OMSP.] Dua kasus memperlihatkan pola yang sama. Yonif TP 885/Belibis Putih merespons kebakaran di "
    "Bojonegoro bersama aparat desa, polisi, dan warga tanpa menunggu aktivasi Komponen Cadangan. Yonif TP 855/Raksaka "
    "Dharma membangun jembatan secara gotong royong bersama Babinsa, aparat desa, dan warga. Pelajarannya: kehadiran "
    "permanen dan kepercayaan yang dibangun sebelum krisis menentukan seberapa cepat kekuatan dapat digerakkan.\n\n"
    "Rekomendasi dari subbab ini: latihan gabungan multikomponen minimal dua kali setahun, standardisasi protokol "
    "koordinasi komando OMSP, investasi pembangunan kepercayaan jangka panjang, kurikulum OMSP di Korps Kadet RI, "
    "serta penyelarasan laju pembentukan menuju 750 batalyon pada 2029 dengan kapasitas dukungannya."
)

if __name__ == "__main__":
    s_kolaborasi()
    out = sys.argv[1]
    prs.save(out)
    print(out, len(prs.slides._sldIdLst), "slide")
