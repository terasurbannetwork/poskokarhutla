"""Pemetaan usulan deck "FF untuk BNPB Wantimpres" terhadap sistem Centurisk97 -> Word.

Isi sama dengan Claude Doc https://claude.ai/artifact/KuPsZKX22LrnTJNTZZ2HAJ (1 Des 2026).
Deck masukan tidak disalin ke repo (repo publik; deck bahan Wantimpres).

Pakai:  python data/laporan-bnpb/kajian/sistem-gambut-wantimpres-2026-12-01/bangun.py
"""
import re, sys
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
sys.path.insert(0, str(AKAR / "scripts/bnpb"))
from templat_dokumen import kris_word  # noqa: E402  logo KRIS wajib (pemilik 9 Nov 2026)

KELUAR = SINI / "Revisi 3" / "Pemetaan Usulan Deck Wantimpres Karhutla Gambut dan Sistem Centurisk97.docx"
NAVY = RGBColor(0x0B, 0x2A, 0x4A)
HURUF = "Roboto"

JUDUL = "Pemetaan Usulan Deck Wantimpres Karhutla Gambut terhadap Sistem Centurisk97"
TANGGAL = "1 Desember 2026"

RINGKAS = [
    'Dari 21 butir saran di deck "FF untuk BNPB Wantimpres", 3 butir sudah berjalan di sistem Centurisk97, '
    '11 butir sebagian, dan 2 butir belum. Sisanya, 5 butir, adalah keputusan kebijakan di luar sistem. '
    'Celah terbesar adalah data tinggi muka air tanah (TMAT) gambut: kriteria utama kerawanan di deck bergantung '
    'pada data ini, sedangkan pengambil data TMAT kita masih menerima 0 stasiun.',
]
ARTI = [
    ("Sudah jalan", "sistem sudah menghasilkan keluaran yang setara dengan saran."),
    ("Sebagian", "sebagian komponen ada, tetapi ada data atau definisi yang belum sama."),
    ("Belum", "pengambil data atau kodenya sudah ada, tetapi belum ada data yang masuk."),
    ("Di luar sistem", "keputusan kebijakan atau kelembagaan yang tidak dikerjakan sistem pemantauan."),
]
SUMBER = ('Sumber deck: berkas "FF untuk BNPB Wantimpres.pptx", 42 slide. '
          'Sumber sistem: data sistem Centurisk97 per 1 Desember 2026.')

KOLOM = ["Isi deck (slide)", "Yang disarankan", "Yang kita punya", "Perbedaan dan ketercapaian"]

USULAN = [
    ("Usulan A: Satu tata kelola nasional",
     "Sistem sudah memakai KHG sebagai satuan hitung titik panas, tetapi belum menghitung tata air per KHG atau menetapkan penanggung jawab lahan.",
     [
         ["Fragmentasi kewenangan antar-K/L (4, 9)",
          "Perpres Gugus Tugas Nasional dipimpin Menko Pangan, Kepala BPGMN ketua pelaksana, lapor berkala ke Presiden",
          "Modul Laporan Berkala Kepala BNPB untuk laporan harian sampai tahunan ke Presiden; jadwal otomatisnya belum ada",
          "**Di luar sistem.** Pembentukan gugus tugas adalah keputusan kebijakan. Sistem bisa menyediakan angka untuk laporan berkalanya"],
         ["Satu KHG banyak pemangku (9, 21)",
          "KHG jadi satuan tata air; neraca air dihitung per KHG; BPGMN merencanakan dan memantau",
          "Daftar prioritas KHG: 332 KHG yang terbakar musim ini, masing-masing dengan titik panas 7 hari, 30 hari, dan semusim, kompleks api aktif, panjang kanal, dan kab/kota yang dilintasi",
          "**Sebagian.** Satuan KHG sudah dipakai untuk api dan kanal. Neraca air per KHG belum ada, karena data muka air dan pintu air tidak tersedia"],
         ["Penanggung jawab lahan terlantar yang berulang terbakar (4, 9)",
          "ATR/BPN dan Mendagri mengidentifikasi pemilik lahan terlantar",
          "Rencana pencegahan per kecamatan: kecamatan langganan api dari arsip 25 tahun, termasuk titik yang berulang di petak yang sama",
          "**Sebagian.** Kita bisa menunjuk lokasi yang berulang terbakar, tetapi tidak punya data kepemilikan lahan. Silang dengan data ATR/BPN belum mungkin"],
         ["Konsesi menjaga zona penyangga minimal 5 km (9)",
          "KLH memastikan zona penyangga konsesi",
          "Analisa konsesi: porsi titik panas di areal konsesi per jenis (sawit, HTI, HPH, tambang), tanpa nama perusahaan. Analisa per grup perusahaan hanya untuk staf",
          "**Sebagian.** Titik di dalam konsesi sudah dihitung. Titik di zona 5 km di luar batas konsesi belum dihitung, padahal bisa dari poligon konsesi yang sama. Batas konsesi kita berumur, bukan data izin terbaru"],
         ["127 izin PBPH di fungsi ekosistem gambut, 3,58 juta ha (23)",
          "Pemegang izin jadi mitra kunci menjaga gambut basah",
          "Peta batas konsesi HTI dan HPH, peta gambut, dan peta KHG dari BRGM PRIMS",
          "**Sebagian.** Lapisan fungsi ekosistem gambut (lindung atau budidaya) belum ada di sistem, jadi angka 127 izin belum bisa dicocokkan"],
     ]),
    ("Usulan B: Satu data dan peringatan dini",
     "Ini usulan yang paling dekat dengan sistem: pemantauan api, peringatan dini, portal data, dan saluran pengaduan sudah berjalan. Yang belum ada adalah ukuran muka air gambut.",
     [
         ["Data tersebar di lima K/L, dibagi lewat MoU (5, 10)",
          "BPGMN wali data gambut dan mangrove; K/L wajib berbagi tanpa MoU",
          "Sistem menarik data terbuka setiap hari: titik panas FIRMS, cuaca, BMKG, kanal OpenStreetMap, dan peta KHG PRIMS",
          "**Di luar sistem.** Penetapan wali data adalah keputusan kebijakan. Sistem bisa menjadi pemasok data bagi BPGMN"],
         ["178 sensor TMAT dan Sipalaga tidak dikelola sejak Desember 2024 (5, 10, 28)",
          "Semua KHG dilengkapi sensor TMAT; Sipalaga diaktifkan",
          "Penarik data muka air gambut sudah dibuat untuk Sipalaga dan bisa membaca data resmi yang diserahkan",
          "**Belum.** Situs Sipalaga tertutup tantangan Cloudflare (dicek 30 Okt 2026) dan tidak kita tembus, jadi belum ada satu pun stasiun yang masuk. Data mengalir begitu ada ekspor resmi atau izin"],
         ["Kriteria kerawanan per KHG: muka air di bawah -0,4 m, hujan di bawah 75 mm, minimal 8 hotspot berkeyakinan 51-100% (28)",
          "Kriteria jadi dasar pembasahan prediktif",
          "Titik panas per KHG: 84 KHG memiliki 8 titik atau lebih dalam 7 hari (data 18-24 Okt 2026)",
          "**Sebagian.** Hitungan kita memakai semua tingkat keyakinan, berbeda dengan kriteria 51-100%. Hujan per KHG belum digabung, meski data cuacanya ada. Kriteria muka air belum bisa diisi tanpa TMAT"],
         ["Pencegahan masih reaktif (5, 10)",
          "Pembasahan prediktif: tutup kanal serentak per KHG menjelang kemarau berdasarkan prakiraan BMKG",
          "Indeks kerawanan api gambut yang memakai perkiraan muka air, bukan hasil ukur; menambah AUC sekitar 0,02 sampai 0,03 di atas FWI. Ada juga prediksi peluang api per kab/kota dan kelembapan tanah bulanan per provinsi gambut",
          "**Sebagian.** Prakiraan kerawanan sudah ada, tetapi muka airnya hasil model. Kelembapan tanah ERA5-Land adalah model tanah mineral, bukan muka air gambut"],
         ["Modifikasi cuaca terjadwal menjelang kemarau (10, 29)",
          "TMC terjadwal berdasarkan prakiraan BMKG",
          "Seksi Peluang semai di halaman Operasi: zona usulan semai awan dan target renlap OMC",
          "**Sebagian.** Zona semai adalah usulan berlabel hipotesis, belum ada penjadwalan per KHG menjelang kemarau"],
         ["Peringatan dini ke masyarakat, TNI/Polri, pusat, dan pemda (37)",
          "Keluaran SAGARA: EWS kebakaran gambut",
          "Alarm titik panas Himawari tiap 10 menit, Desa Waspada, notifikasi bot WA, Pantau Kabar untuk piket Pusdalops",
          "**Sudah jalan** untuk karhutla secara umum. Belum dibedakan khusus kebakaran gambut atau kerusakan mangrove"],
         ["Portal data, peta interaktif, dasbor untuk publik (37)",
          "Portal Data BPGMN",
          "Situs centurisk97.id: peta titik panas, insiden, prediksi, dan dasbor per bencana",
          "**Sudah jalan.** Isinya karhutla dan bencana lain; data gambut dan mangrove khusus belum ada"],
         ["Saluran pengaduan masyarakat (37)",
          "Akuntabilitas publik dan pengaduan",
          "Lapor Bencana lewat WA dan web, dengan foto bergeotag",
          "**Sudah jalan.** Laporan warga tidak tampil publik sebelum diverifikasi"],
     ]),
    ("Usulan C: Masyarakat garda terdepan",
     "Sistem bisa menunjuk desa sasaran dan mencatat relawan, tetapi edukasi dan penegakan hukum berada di luar sistem.",
     [
         ["Membakar masih jadi cara buka lahan (6, 11)",
          "Edukasi masif lewat kurikulum, simulasi, dan ceramah keagamaan",
          "Tidak ada",
          "**Di luar sistem.** Sistem hanya bisa menunjuk desa yang perlu didahulukan"],
         ["1.192 dari 5.445 desa gambut sudah diintervensi DMPG; 4.253 desa belum (30)",
          "Perluasan DMPG ke desa yang belum tersentuh",
          "Desa Waspada: desa dengan titik panas 7 hari, desa tanpa titik minggu ini yang terbakar 3 tahun atau lebih (2012-2025), dan porsi gambut tiap desa",
          "**Sebagian.** Daftar desa DMPG tidak ada di sistem. Bila daftar itu didapat, kita bisa menyilangkan desa rawan yang belum tersentuh program"],
         ["Kelompok tani pemadam pertama belum punya sarana dan biaya (6, 11)",
          "Masyarakat Peduli Api diperkuat dengan sarana dan biaya operasional",
          "Data induk pegawai dan relawan, absen, dan logbook lapangan; inventori gudang LogPal",
          "**Sebagian.** MPA belum didaftarkan sebagai kelompok tersendiri, dan sarana MPA belum tercatat di inventori"],
         ["Penindakan belum sampai ke pemodal dan penyuruh (6, 11)",
          "Penegakan hukum konsisten hingga pemodal dan pengguna lahan hasil pembakaran",
          "Titik panas di konsesi per grup perusahaan, dipetakan ke emiten tercatat, hanya untuk staf",
          "**Sebagian.** Ini bahan analisa, bukan bukti pelanggaran atau penyebab kebakaran. Cakupan grup terbatas pada data GFW 2019, Trase, dan kurasi"],
     ]),
    ("Usulan D: Ekonomi gambut basah",
     "Usulan ini hampir seluruhnya kebijakan ekonomi. Sumbangan sistem ada pada indikator kinerja daerah, dan saat ini indikator itu hanya bisa berbasis titik panas karena data muka air belum ada.",
     [
         ["Sawit dan akasia menuntut muka air rendah (7, 12, 33)",
          "Mentan, Menhut, dan BRIN mengembangkan sagu, jelutung rawa, dan bambu",
          "Tidak ada", "**Di luar sistem**"],
         ["Nilai tambah belum dinikmati di dalam negeri (7, 12)",
          "Hilirisasi: budidaya ikan rawa dan bambu, offtake, albumin, furnitur",
          "Tidak ada", "**Di luar sistem**"],
         ["Desa dan perusahaan yang berhasil belum diberi penghargaan; transfer fiskal belum memperhitungkan kinerja (7, 12)",
          "TMA gambut jadi indikator kinerja Kepala Daerah dan dasar DAU/DAK; penghargaan bagi yang berhasil",
          "Titik panas per kab/kota, desa, KHG, dan konsesi, dengan arsip tahunan",
          "**Sebagian.** Kita bisa menyusun indikator berbasis titik panas tahun ke tahun. Indikator TMA seperti yang diusulkan belum bisa dihitung"],
         ["Pemegang izin dengan TMA di bawah 40 cm dikenai sanksi (12)",
          "Sanksi berbasis TMA",
          "Penarik data muka air gambut memakai baku yang sama (TMAT paling dalam 40 cm, PP 57/2016 jo. PP 71/2014), tetapi tanpa data stasiun",
          "**Belum.** Perlu data TMAT pemegang izin, misalnya 6.031 titik PBPH-HT di slide 24"],
     ]),
]

ANGKA_JUDUL = "Angka lampiran yang bisa diuji ulang"
ANGKA_LEAD = "Baru satu angka yang sudah dicocokkan: panjang kanal. Angka lain bisa diuji dengan data sistem, tetapi belum dihitung."
ANGKA_KOLOM = ["Angka deck (slide)", "Data sistem untuk mengujinya", "Hasil"]
ANGKA = [
    ["281 ribu km kanal yang mengeringkan gambut (20)", "Panjang kanal per KHG dari OpenStreetMap",
     "Sekitar 230.684 km kanal di 332 KHG yang terbakar musim ini. Kedua angka belum sebanding: data kita hanya mencakup kanal yang tergambar di peta OpenStreetMap dan KHG yang terbakar"],
    ["Kepadatan hotspot 13 kali lebih tinggi di gambut berkanal (20, 35)", "Kepadatan kanal per kotak sekitar 2 km, arsip titik panas, peta gambut", "Belum dihitung"],
    ["875.000 ha gambut terbakar 2015-2023 (16)", "Arsip MODIS dan VIIRS dengan peta gambut", "Belum dihitung. Hasil satelit harus berlabel perkiraan"],
    ["84 KHG dengan 8 titik atau lebih dalam 7 hari", "Daftar prioritas KHG, 18-24 Okt 2026",
     "Angka sistem, bukan angka deck. Bisa dipakai sebagai pembanding kriteria kerawanan slide 28"],
    ["6.031 titik TMAT di PBPH-HT (24)", "Tidak ada", "Tidak bisa diuji tanpa data dari Kemenhut atau pemegang izin"],
    ["5.445 desa gambut, 1.192 sudah DMPG (30)", "Porsi gambut per desa dari Desa Waspada",
     "Jumlah desa bergambut bisa dihitung; jumlah desa DMPG tidak bisa diuji tanpa daftar program"],
]

CELAH_JUDUL = "Celah dan langkah lanjut"
CELAH_LEAD = ("Langkah pertama adalah meminta data TMAT, karena empat butir bergantung padanya: kriteria kerawanan, "
              "neraca air per KHG, indikator kinerja daerah, dan sanksi pemegang izin.")
CELAH = [
    "Minta ekspor TMAT resmi, misalnya 6.031 titik PBPH-HT dari Ditjen PHL Kemenhut atau data Sipalaga dari BPGMN. Datanya langsung bisa dibaca sistem.",
    "Samakan definisi kriteria kerawanan: titik panas berkeyakinan 51-100% per KHG, digabung dengan hujan per KHG, lalu diterbitkan sebagai status Rawan atau Cukup Rawan berlabel hipotesis sampai diuji balik.",
    "Hitung titik panas di zona penyangga 5 km di luar batas konsesi.",
    "Uji ulang angka 13 kali dan 875.000 ha dengan arsip sistem.",
    "Cari lapisan fungsi ekosistem gambut dan daftar desa DMPG untuk mencocokkan 127 izin PBPH dan desa yang belum tersentuh program.",
    "Tawarkan sistem sebagai pemasok data bagi SAGARA, karena sebagian besar isinya sudah berjalan di sistem kita.",
]


def tulis(p, teks, ukuran=10, warna=None, tebal_semua=False):
    """**tebal** dan `kode` dalam teks jadi run tebal / huruf kode."""
    for bagian in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", teks):
        if not bagian: continue
        if bagian.startswith("**"): r = p.add_run(bagian[2:-2]); r.bold = True
        elif bagian.startswith("`"): r = p.add_run(bagian[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(ukuran - 1)
        else: r = p.add_run(bagian)
        if tebal_semua: r.bold = True
        if r.font.size is None: r.font.size = Pt(ukuran)
        if warna: r.font.color.rgb = warna
    return p


def arsir(sel, hex_):
    tc = sel._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hex_); tc.append(s)


def ulang_kepala(baris):
    tr = baris._tr.get_or_add_trPr(); e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); tr.append(e)


def tabel(d, kolom, isi, lebar):
    t = d.add_table(rows=1, cols=len(kolom)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, k in enumerate(kolom):
        c = t.rows[0].cells[i]; arsir(c, "0B2A4A"); c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER   # kepala tabel rata tengah
        tulis(c.paragraphs[0], k, 9.5, RGBColor(0xFF, 0xFF, 0xFF), True)
    ulang_kepala(t.rows[0])
    for n, baris in enumerate(isi):
        sel = t.add_row().cells
        for i, v in enumerate(baris):
            if n % 2: arsir(sel[i], "EEF3F8")
            tulis(sel[i].paragraphs[0], v, 9.5)
    for r in t.rows:
        e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); r._tr.get_or_add_trPr().append(e)   # baris tidak terbelah antarhalaman
        for i, w in enumerate(lebar): r.cells[i].width = Cm(w)
    d.add_paragraph()
    return t


def paragraf(d, teks, ukuran=10.5):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; return tulis(p, teks, ukuran)


def judul_bagian(d, teks):
    h = d.add_heading(level=1); r = h.add_run(teks); r.font.name = HURUF; r.font.size = Pt(14); r.font.color.rgb = NAVY


def main():
    d = Document()
    gaya = d.styles["Normal"]; gaya.font.name = HURUF; gaya.font.size = Pt(10.5)
    gaya.element.rPr.rFonts.set(qn("w:eastAsia"), HURUF)
    s = d.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin"): setattr(s, m, Cm(2))
    s.top_margin, s.bottom_margin = Cm(2), Cm(1.8)

    p = d.add_paragraph(); r = p.add_run(JUDUL); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = NAVY
    p = d.add_paragraph(); tulis(p, TANGGAL, 10, RGBColor(0x55, 0x60, 0x6E))

    judul_bagian(d, "Ringkasan")
    for t in RINGKAS: paragraf(d, t)
    paragraf(d, "Arti kolom **Ketercapaian** di tabel:")
    for k, v in ARTI:
        b = d.add_paragraph(style="List Bullet"); tulis(b, f"**{k}**: {v}", 10.5)
    paragraf(d, SUMBER, 9.5)

    lebar = [5.2, 6.0, 7.5, 7.0]
    for judul, lead, isi in USULAN:
        judul_bagian(d, judul); paragraf(d, lead); tabel(d, KOLOM, isi, lebar)

    judul_bagian(d, ANGKA_JUDUL); paragraf(d, ANGKA_LEAD); tabel(d, ANGKA_KOLOM, ANGKA, [7.0, 8.0, 10.7])

    judul_bagian(d, CELAH_JUDUL); paragraf(d, CELAH_LEAD)
    for t in CELAH:
        b = d.add_paragraph(style="List Number"); b.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; tulis(b, t, 10.5)

    kris_word(d)
    KELUAR.parent.mkdir(exist_ok=True); d.save(KELUAR)
    print(KELUAR)


if __name__ == "__main__":
    main()
