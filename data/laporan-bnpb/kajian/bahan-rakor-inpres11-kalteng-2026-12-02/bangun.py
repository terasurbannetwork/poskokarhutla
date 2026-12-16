"""Bahan masukan BNPB untuk Rapat Koordinasi Implementasi Inpres 11/2026 di Kalimantan Tengah -> Word + PDF.

Diminta D2 lewat grup WA (2 Des 2026): pimpinan hadir mewakili Kepala BNPB, perlu bahan kebijakan dan arahan Kepala
serta masukan BNPB untuk implementasinya. Isi Inpres diambil dari pemberitaan; naskah resmi belum diperoleh.
Angka satelit dari peta_karhutla.json situs tayang per 2 Des 2026 14.27 WIB.

Pakai:  python data/laporan-bnpb/kajian/bahan-rakor-inpres11-kalteng-2026-12-02/bangun.py
"""
import sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
sys.path.insert(0, str(AKAR / "scripts/bnpb"))
sys.path.insert(0, str(AKAR / "data/laporan-bnpb/kajian/sistem-gambut-wantimpres-2026-12-01"))
from templat_dokumen import kris_word, ke_pdf_word  # noqa: E402  logo KRIS wajib (pemilik 9 Nov 2026)
from bangun import tulis, tabel, paragraf, judul_bagian, NAVY, HURUF  # noqa: E402  gaya sama dengan dokumen Wantimpres

KELUAR = SINI / "Revisi 1" / "Bahan Masukan BNPB Rakor Implementasi Inpres 11 Tahun 2026 Kalimantan Tengah.docx"
JUDUL = "Bahan Masukan BNPB untuk Rapat Koordinasi Implementasi Instruksi Presiden Nomor 11 Tahun 2026 di Kalimantan Tengah"
SUB = "Disiapkan oleh Tim Ahli dan Tim Sus IT BNPB, 2 Desember 2026"

RINGKAS = [
    "Inpres Nomor 11 Tahun 2026 tentang Penguatan Penegakan Larangan Pembukaan Lahan dengan Cara Membakar dan "
    "Pengendalian Kebakaran Hutan dan Lahan ditetapkan 31 Agustus 2026. Rapat ini jatuh pada masa jeda musim hujan, "
    "sehingga pokok bahasan yang paling berguna bagi BNPB adalah persiapan musim kemarau 2027, bukan pemadaman.",
    "Kalimantan Tengah melewati puncak karhutla pada September dan Oktober 2026. Titik panas November 2026 turun "
    "**96 persen** dibanding Oktober 2026, dan sepekan terakhir (25 November sampai 1 Desember 2026) tercatat **90 titik**.",
    "Masukan utama BNPB ada enam: tetapkan status siaga 2027 lebih awal berdasarkan prakiraan BMKG, kerjakan "
    "pembasahan gambut sebelum kemarau, atur pengecualian kearifan lokal dengan syarat yang bisa diawasi, tuntaskan "
    "penyesuaian peraturan daerah, satukan definisi data, dan lakukan evaluasi efektivitas personel dan armada musim 2026.",
]

INPRES = [
    "Seluruh kementerian, lembaga, dan kepala daerah menegakkan larangan membuka lahan dengan cara membakar dan "
    "larangan membakar hutan atau lahan.",
    "Mencegah munculnya titik panas, titik api, dan kebakaran, termasuk dari kegiatan penyiapan dan pengolahan lahan.",
    "Penerapan sanksi pidana, perdata, dan administratif bagi pihak yang melakukan, menyuruh, memfasilitasi, atau "
    "membiarkan pembakaran (Diktum KESATU angka 6).",
    "Pemerintah daerah dilarang menerbitkan peraturan yang memberi ruang membuka lahan dengan membakar.",
    "Pengecualian kearifan lokal dijalankan ketat dan proporsional, dan hanya boleh berlaku sesudah status darurat "
    "karhutla daerah dicabut resmi oleh kepala daerah (Diktum KESATU angka 4 dan 5).",
    "Syarat pengecualian bersifat kumulatif: paling luas 2 hektare per kepala keluarga, wajib sekat bakar, dilarang "
    "mutlak di ekosistem gambut dan zona penyangga 500 meter, dan tidak berlaku bagi korporasi, perkebunan komersial, "
    "pertambangan, atau pemegang izin konsesi (Diktum KEDUA angka 1).",
    "Menteri Koordinator Bidang Politik dan Keamanan melaporkan hasil pelaksanaan kepada Presiden dalam 90 hari sejak "
    "ditetapkan, lalu setiap enam bulan. Batas 90 hari jatuh sekitar 29 November 2026.",
]
INPRES_CATATAN = ("Catatan: pokok di atas diambil dari pemberitaan media dan siaran pers, karena naskah resmi Inpres "
                  "belum kami peroleh. Nomor diktum dan rumusan perlu dicocokkan dengan naskah dari JDIH Sekretariat Negara "
                  "sebelum dikutip di forum.")

ARAHAN_BARU = [
    "**Penanganan terpadu dan sinkron.** Kolaborasi lintas kementerian dan lembaga serta sinkronisasi program pusat dan "
    "daerah sesuai arahan Presiden. Pemadaman yang tidak sinkron membuat kerja keras di lapangan sia-sia.",
    "**Evaluasi berkala.** Efektivitas personel dan alutsista, termasuk helikopter, diukur terhadap penurunan luas "
    "kebakaran dan titik panas.",
    "**Posko kolaboratif per klaster titik panas.** Tiap klaster punya penanggung jawab wilayah, peta tugas, dan data "
    "jumlah personel serta alutsista yang sesuai dengan kondisi lapangan.",
    "**Penegakan hukum tuntas.** Aparat penegak hukum diminta mengusut pembakar lahan, baik perorangan maupun korporasi.",
    "**Teknologi yang terukur.** Water bombing, operasi modifikasi cuaca berbahan NaCl, dan dry ice diuji dan diukur hasilnya.",
    "**Pembasahan gambut.** Pembuatan dan optimalisasi kanal untuk membasahi lapisan dalam gambut di Sumatera dan Kalimantan.",
    "**Status bencana berdasarkan indikator.** Status nasional atau daerah ditetapkan dari indikator yang jelas, supaya "
    "status tidak lebih besar daripada responsnya.",
    "**Bantuan luar negeri selektif.** Aset pusat dan daerah dipetakan lebih dulu; bantuan asing diutamakan untuk peralatan "
    "dan teknologi yang belum kita miliki.",
]
ARAHAN_LAMA = [
    "Tidak ada celah hukum yang membenarkan pembakaran lahan gambut, terutama saat kemarau. Inpres 11/2026 berlaku di "
    "seluruh Indonesia, dan hasil koordinasi dengan Pemerintah Provinsi menyatakan Inpres selaras dengan Perda Kalimantan "
    "Tengah (Palangka Raya, 11 September 2026).",
    "Masyarakat tidak boleh berlindung di balik kearifan lokal atau peraturan daerah untuk membuka lahan dengan membakar. "
    "Pembakaran terbatas hanya di tanah mineral dan sesudah musim hujan tiba.",
    "Data dibakukan: titik panas (hotspot) dipisahkan dari titik api (firespot), dan yang diacu adalah titik api berkeyakinan "
    "tinggi yang sudah diverifikasi di lapangan (Banjarbaru, 10 September 2026).",
    "Pemadaman gambut sampai pendinginan menyeluruh oleh Satgas Darat; peralatan dikeluarkan dari gudang BPBD ke lapangan; "
    "BPBD kabupaten/kota memperkuat integrasi data spasial dan pelaporan harian sampai tingkat tapak.",
    "Rapat kabinet 12 Oktober 2026: tambah pompa dan titik bor air, dan perkuat polisi hutan bertahap menuju 70.000 personel "
    "yang dibekali pompa dan bor air.",
]

DATA_KOLOM = ["Ukuran", "Angka Kalimantan Tengah", "Sumber dan definisi"]
DATA = [
    ["Status", "Siaga Darurat Bencana Karhutla Provinsi, 26 Mei sampai 31 Oktober 2026. Tanggap darurat ditetapkan "
     "Kotawaringin Timur, Kotawaringin Barat, Palangka Raya, dan Barito Selatan", "Keputusan Gubernur Nomor 100.3.3.1/142/2026; laporan Gubernur kepada Presiden, 23 Agustus 2026"],
    ["Rapat koordinasi Presiden", "22 Agustus 2026 di Posko Aju Bandara Tjilik Riwut; diputuskan tambahan helikopter, peralatan, dan mesin bor",
     "Pemerintah Provinsi Kalimantan Tengah"],
    ["Data posko provinsi per 21 Agustus 2026", "19.992 titik panas, 1.639 kejadian, 4.499 ha ditangani tim darat, 10.700 personel disiagakan termasuk 5.303 relawan",
     "Posko PDB Karhutla Provinsi Kalimantan Tengah"],
    ["Luas dipadamkan", "22.780 ha sampai 12 Oktober 2026", "Rekap operasi BNPB; ini luas yang dipadamkan, bukan luas terbakar"],
    ["Luas terbakar resmi", "7.634 ha sampai 1 Agustus 2026, sebelum puncak musim", "SiPongi Kementerian Kehutanan, citra Landsat; angka sesudah Agustus belum kami peroleh"],
    ["Titik panas satelit per bulan", "Juli 3.617, Agustus 58.492, September 134.060, Oktober 138.512, November 6.160",
     "Pemantauan satelit Tim Ahli dan Tim Sus IT BNPB: lokasi unik per hari dari MODIS dan VIIRS, semua tingkat keyakinan; tidak sama dengan cara hitung SiPongi"],
    ["Titik panas sepekan terakhir", "90 titik, 25 November sampai 1 Desember 2026", "Pemantauan satelit, definisi sama dengan baris di atas"],
    ["Pemulihan gambut", "10.378 ha disiapkan lewat perbaikan tata air; diusulkan 80 sumur bor untuk pembasahan", "Kemenko Pangan bersama Pemerintah Provinsi"],
]
DATA_CATATAN = ("Angka dari sumber berbeda memakai definisi berbeda dan tidak boleh dijumlah atau dibandingkan langsung. "
                "Perkiraan luas terbakar dari satelit jauh lebih besar daripada luas dipadamkan; perkiraan itu berlabel perkiraan "
                "dan sebaiknya tidak disebut sebagai angka resmi di forum.")

USUL = [
    ("Status siaga 2027 ditetapkan lebih awal",
     "Status siaga darurat dan anggaran belanja tak terduga disiapkan berdasarkan prakiraan musim kemarau BMKG, sebelum "
     "titik panas naik pada Juli, tidak menunggu kebakaran terjadi. Musim 2026 menunjukkan lonjakan dari 3.617 titik di "
     "Juli ke 58.492 titik di Agustus."),
    ("Pembasahan gambut dikerjakan pada musim hujan dan sebelum kemarau",
     "Sekat kanal, sumur bor, dan embung dibangun dan diperiksa selama Desember sampai Mei, dengan sasaran kesatuan "
     "hidrologis gambut yang terbakar pada 2026. Pemetaan kesatuan hidrologis gambut kritis dikerjakan bersama Badan "
     "Pemulihan Gambut dan Mangrove, supaya rencana pemulihan 10.378 ha dan 80 sumur bor jatuh di lokasi yang paling sering terbakar."),
    ("Pengecualian kearifan lokal diatur dengan syarat yang bisa diawasi",
     "Sesudah status darurat dicabut, pengecualian kearifan lokal dapat berlaku kembali. Pemerintah daerah perlu menetapkan "
     "tata caranya: pelaporan ke kepala desa, batas 2 hektare per kepala keluarga, sekat bakar, penjagaan sampai api mati, "
     "dan larangan mutlak di gambut serta zona penyangga 500 meter. Desa yang berulang terbakar didahulukan untuk pendampingan "
     "pembukaan lahan tanpa bakar."),
    ("Penyesuaian peraturan daerah dituntaskan",
     "Kementerian Dalam Negeri mencatat delapan daerah yang peraturannya perlu disesuaikan dengan Inpres. Kalimantan "
     "Tengah diminta memastikan peraturan gubernur dan peraturan bupati/wali kota tentang pembakaran terbatas sudah "
     "memuat syarat Diktum KEDUA sebelum musim kemarau 2027."),
    ("Satu definisi data untuk semua pihak",
     "Titik panas, titik api terverifikasi, luas terbakar, dan luas dipadamkan disajikan terpisah dengan definisinya. "
     "BPBD kabupaten/kota melapor harian sampai tingkat tapak. BNPB dapat menyediakan data titik panas di areal konsesi "
     "sebagai petunjuk awal bagi penegak hukum, bukan sebagai bukti pelanggaran."),
    ("Evaluasi musim 2026 sebelum perencanaan 2027",
     "Sesuai arahan Kepala BNPB, efektivitas personel, helikopter, dan operasi modifikasi cuaca per klaster dievaluasi "
     "terhadap penurunan titik panas dan luas, termasuk kesiapan sarana Masyarakat Peduli Api dan dukungan bahan bakar. "
     "Hasilnya menjadi dasar kebutuhan armada dan peralatan 2027."),
]

POIN = [
    "BNPB mendukung penuh Inpres Nomor 11 Tahun 2026: tidak ada celah untuk membuka lahan dengan membakar, terutama di gambut.",
    "Musim hujan adalah waktu bekerja: pembasahan gambut, sekat kanal, sumur bor, dan kesiapan peralatan diselesaikan sebelum kemarau 2027.",
    "Status siaga 2027 sebaiknya ditetapkan berdasarkan prakiraan BMKG, sebelum titik panas naik.",
    "Pengecualian kearifan lokal hanya sesudah status darurat dicabut, dengan syarat yang diawasi desa, dan tidak pernah di gambut.",
    "Penegakan hukum menjangkau perorangan dan korporasi; BNPB siap berbagi data pemantauan satelit sebagai petunjuk awal.",
    "BNPB akan mengevaluasi efektivitas personel dan armada musim 2026 bersama daerah sebagai dasar rencana 2027.",
]

SUMBER = [
    "Pemberitaan Inpres 11/2026: SustainLife Today (9 September 2026), Prokalteng (4 September 2026), dan liputan rapat koordinasi Menko Polkam 7 September 2026.",
    "Siaran pers BNPB: rapat koordinasi Banjarbaru (10 September 2026) dan konferensi pers Palangka Raya (11 September 2026).",
    "Arahan Kepala BNPB Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han): InfoPublik dan RCTI+ (18 dan 19 Oktober 2026), Katadata (15 Oktober 2026).",
    "Pemerintah Provinsi Kalimantan Tengah: laporan Gubernur kepada Presiden (24 Agustus 2026) dan rilis MMC Kalteng (24 Agustus 2026).",
    "Pemantauan satelit Tim Ahli dan Tim Sus IT BNPB, data per 2 Desember 2026 pukul 14.27 WIB.",
]


def daftar(d, isi, gaya="List Bullet"):
    for t in isi:
        b = d.add_paragraph(style=gaya); b.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; tulis(b, t, 10.5)


def main():
    d = Document()
    gaya = d.styles["Normal"]; gaya.font.name = HURUF; gaya.font.size = Pt(10.5)
    gaya.element.rPr.rFonts.set(qn("w:eastAsia"), HURUF)
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin, s.bottom_margin = Cm(2), Cm(1.8)

    p = d.add_paragraph(); r = p.add_run(JUDUL); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = NAVY
    tulis(d.add_paragraph(), SUB, 10, RGBColor(0x55, 0x60, 0x6E))

    judul_bagian(d, "Ringkasan")
    for t in RINGKAS: paragraf(d, t)

    judul_bagian(d, "Pokok Inpres Nomor 11 Tahun 2026")
    daftar(d, INPRES); paragraf(d, INPRES_CATATAN, 9.5)

    judul_bagian(d, "Kebijakan dan arahan Kepala BNPB")
    paragraf(d, "Arahan Kepala BNPB Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han) sejak dilantik 15 Oktober 2026, "
                "terutama pada rapat koordinasi karhutla di Palembang, 18 Oktober 2026:")
    daftar(d, ARAHAN_BARU)
    paragraf(d, "Arahan BNPB sebelumnya pada musim yang sama yang masih berlaku:")
    daftar(d, ARAHAN_LAMA)

    judul_bagian(d, "Situasi karhutla Kalimantan Tengah 2026")
    tabel(d, DATA_KOLOM, DATA, [3.6, 6.6, 6.4]); paragraf(d, DATA_CATATAN, 9.5)

    judul_bagian(d, "Masukan BNPB untuk implementasi Inpres")
    for i, (k, v) in enumerate(USUL, 1):
        b = d.add_paragraph(style="List Number"); b.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; tulis(b, f"**{k}.** {v}", 10.5)

    judul_bagian(d, "Poin bicara untuk pimpinan")
    daftar(d, POIN)

    judul_bagian(d, "Sumber")
    for t in SUMBER:
        b = d.add_paragraph(style="List Bullet"); tulis(b, t, 9.5)

    kris_word(d)
    KELUAR.parent.mkdir(parents=True, exist_ok=True); d.save(KELUAR)
    print(KELUAR); print(ke_pdf_word(KELUAR))


if __name__ == "__main__":
    main()
