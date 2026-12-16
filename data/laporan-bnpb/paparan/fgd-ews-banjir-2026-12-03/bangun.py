#!/usr/bin/env python3
"""Catatan bicara satu halaman untuk FGD Konsolidasi Penguatan Alur Koordinasi Operasional Peringatan Dini Bencana Banjir (3 Des 2026).

Sumber isi: undangan Und-136/BNPB/D-II/BP.03.02/11/2026 beserta KAK-nya (tidak disalin ke repo karena memuat nomor HP narahubung
dan kode masuk rapat daring), ditambah keadaan sistem di repo ini per 2 Des 2026.
Pakai: C:/Python314/python bangun.py   -> Revisi 1/Catatan Bicara FGD EWS Banjir.docx dan .pdf (PDF lewat Word)
"""
import os, subprocess, sys
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
LOGO_KRIS = AKAR / "data/laporan-bnpb/generator/sampul/media/kris-logo.png"   # pemilik 9 Nov 2026: semua dokumen wajib memuat logo KRIS
KELUAR = SINI / "Revisi 2"
NAMA = "Catatan Bicara FGD EWS Banjir"
NAVY = RGBColor(0x0B, 0x2A, 0x4A)
HURUF = "Roboto"
UK = 9.2

d = docx.Document()
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.left_margin = s.right_margin = Cm(1.6)
s.top_margin, s.bottom_margin, s.header_distance = Cm(1.5), Cm(1.1), Cm(0.6)
gaya = d.styles["Normal"]
gaya.font.name, gaya.font.size = HURUF, Pt(UK)
gaya.element.rPr.rFonts.set(qn("w:eastAsia"), HURUF)
gaya.paragraph_format.space_after, gaya.paragraph_format.space_before = Pt(1.5), Pt(0)
gaya.paragraph_format.line_spacing = 1.05

kp = s.header.paragraphs[0]
kp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
kp.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.75))


def teks(p, isi, tebal=False, warna=None, uk=UK):
    """isi boleh memuat **tebal** sederhana."""
    for i, bag in enumerate(isi.split("**")):
        if not bag: continue
        r = p.add_run(bag)
        r.bold = tebal or i % 2 == 1
        r.font.size = Pt(uk)
        if warna: r.font.color.rgb = warna
    return p


def para(isi, rata=True, **kw):
    p = teks(d.add_paragraph(), isi, **kw)
    if rata: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY   # pemilik: teks 3 baris atau lebih rata kanan-kiri
    return p


def judul_bagian(isi):
    p = teks(d.add_paragraph(), isi, tebal=True, warna=NAVY, uk=UK + 1)
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(5), Pt(1.5)
    return p


def butir(isi):
    p = para(isi)
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.45), Cm(-0.3)
    p.runs[0].text = "\u2022 " + p.runs[0].text if p.runs else p.add_run("\u2022 ")
    return p


def arsir(sel, hex_):
    t = OxmlElement("w:shd"); t.set(qn("w:val"), "clear"); t.set(qn("w:color"), "auto"); t.set(qn("w:fill"), hex_)
    sel._tc.get_or_add_tcPr().append(t)


# Kepala
p = teks(d.add_paragraph(), "CATATAN BICARA TIM IT KEPALA BNPB", tebal=True, warna=NAVY, uk=12)
p.paragraph_format.space_after = Pt(0)
para("FGD Konsolidasi Penguatan Alur Koordinasi Operasional Peringatan Dini Bencana Banjir", rata=False, tebal=True, uk=10)
para("Kamis, 3 Desember 2026, pukul 09.00 sampai 11.00 WIB, Ruang Rapat Deputi Bidang Pencegahan Lt. 6 Graha BNPB dan daring. "
     "Undangan Deputi Bidang Pencegahan Nomor Und-136/BNPB/D-II/BP.03.02/11/2026. Paparan oleh Direktur Peringatan Dini BNPB, "
     "Direktur Meteorologi Publik BMKG, serta Direktur Bina Teknik dan Direktur Bina Operasi dan Pemeliharaan Kementerian PU; "
     "diskusi pukul 10.15 sampai 10.45 WIB.", rata=False, uk=UK - 0.5)

judul_bagian("1. Inti acara")
para("Rapat ini menyatukan tiga sumber peringatan dini banjir menjadi satu alur kerja dengan **SOP bersama** sebagai keluaran. "
     "Ketiga sumber itu adalah peringatan cuaca ekstrem harian dan nowcast 0 sampai 6 jam dari BMKG, pantauan hidrologi Kementerian PU "
     "(menurut KAK, 3.477 pos dengan 5.418 alat, dan baru 34,6% alat yang memakai telemetri), serta penyebaran peringatan oleh BNPB dan BPBD. "
     "Tim IT kemungkinan besar diminta pendapat di sesi diskusi tentang integrasi data dan penyebaran otomatis.")

judul_bagian("2. Pertanyaan KAK yang menyentuh Tim IT")
butir("**No. 8**: cara membangun integrasi nowcast dengan pantauan hidrologi supaya penyebaran ke daerah bisa otomatis.")
butir("**No. 5 dan 6**: cara menetapkan ambang tinggi muka air per pos, menerjemahkannya ke Waspada, Siaga, dan Awas, "
      "serta aturan menaikkan, menurunkan, dan mengakhiri peringatan.")
butir("**No. 7**: prosedur bila sumber tidak sejalan, misalnya nowcast aktif tetapi tinggi muka air normal, atau telemetri terputus saat warga melaporkan luapan.")
butir("**No. 9 dan 11**: pemicu pemberitahuan ke BPBD dan masyarakat, serta kanal penyampaiannya.")

judul_bagian("3. Pesan yang disampaikan")
POIN = [
    ("Integrasi PU ke BNPB sudah berjalan",
     "Sistem Centurisk97 sudah menarik bacaan tinggi muka air pos SIHKA, menyimpannya, mengarsipkannya harian sejak 19 Oktober 2026, "
     "dan menampilkannya di peta banjir. Kendalanya, data masih dibaca dari dasbor dan belum lewat jalur data resmi, "
     "dan kuota baca basis data kami pernah habis karena tarikan ini."),
    ("Padanan level harus disepakati",
     "Di SIHKA, Siaga 1 adalah level tertinggi, sedangkan urutan BNPB naik dari Waspada ke Siaga lalu Awas. Tanpa tabel padanan resmi, "
     "angka yang sama bisa dibaca terbalik. Tabel padanan PU, BMKG, dan BNPB sebaiknya masuk SOP."),
    ("Alat terputus tidak boleh dibaca nol",
     "Pos yang tidak mengirim data ditampilkan sebagai \u201ctidak ada data terkini\u201d dengan waktu kirim terakhirnya. "
     "Kami mengusulkan PU juga membagikan status alat (waktu kirim terakhir dan baterai), bukan hanya nilai bacaan."),
    ("Status resmi tetap dari BMKG dan PU",
     "Verifikasi nowcast banjir Jakarta buatan kami untuk tenggang 1 sampai 6 jam belum memenuhi syarat, dan data hujan satelit IMERG terlambat "
     "sekitar 4,5 jam. Karena itu peran sistem kami adalah menggabungkan dan menyebarkan status resmi, bukan menerbitkan status sendiri."),
    ("Kanal sebar sudah tersedia",
     "Notifikasi aplikasi Lapor per kecamatan, bot WhatsApp, dan peta dapat menjadi jalur otomatis ke BPBD setelah ambang dan padanan level disepakati."),
]
tb = d.add_table(rows=1, cols=2)
tb.alignment = WD_TABLE_ALIGNMENT.CENTER
tb.style = "Table Grid"
for sel, isi in zip(tb.rows[0].cells, ("Pokok", "Uraian")):
    arsir(sel, "0B2A4A")
    q = teks(sel.paragraphs[0], isi, tebal=True, warna=RGBColor(0xFF, 0xFF, 0xFF))
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER   # pemilik: kepala tabel rata tengah
for pokok, uraian in POIN:
    a, b = tb.add_row().cells
    teks(a.paragraphs[0], pokok, tebal=True)
    teks(b.paragraphs[0], uraian).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for baris in tb.rows:
    baris.cells[0].width, baris.cells[1].width = Cm(4.3), Cm(13.5)

judul_bagian("4. Permintaan data")
butir("**Kementerian PU**: jalur data telemetri SIHKA (944 alat hujan dan 784 alat duga air), ambang resmi per pos, "
      "daftar DAS dan ruas sungai prioritas 2026/2027, serta status kesehatan alat.")
butir("**BMKG**: nowcast dalam format yang bisa dibaca mesin, misalnya CAP atau poligon GeoJSON dengan waktu terbit dan masa berlaku, "
      "beserta arsip peringatan untuk verifikasi bersama.")
butir("**Internal BNPB**: akses data MHEWS melalui Pusat Data, Informasi, dan Komunikasi Kebencanaan.")

judul_bagian("5. Usulan isi SOP bersama")
butir("Tabel padanan level PU, BMKG, dan BNPB, beserta pemicu yang menaikkan pemantauan dan pemberitahuan teknis ke BPBD.")
butir("Aturan menaikkan, menurunkan, dan mengakhiri peringatan yang tertulis per pos atau per ruas sungai.")
butir("Aturan data terputus: siapa memeriksa ke lapangan, dalam berapa lama, dan bagaimana laporan warga dipakai sementara.")
butir("Satu pintu penyebaran ke BPBD supaya daerah tidak menerima pesan berbeda dari tiga lembaga.")
butir("Verifikasi peringatan bersama tiap akhir musim hujan untuk menilai ambang yang dipakai.")

judul_bagian("6. Hindari")
butir("Menjanjikan peringatan banjir otomatis dari model kami sendiri, karena verifikasinya belum memenuhi syarat.")
butir("Menyamakan Siaga 1 PU dengan Waspada atau menerjemahkan status resmi lembaga lain tanpa tabel padanan yang disepakati.")
butir("Menyebut suatu wilayah \u201caman\u201d; tidak ada data berarti belum terukur, bukan aman.")

KELUAR.mkdir(exist_ok=True)
f = KELUAR / f"{NAMA}.docx"
d.save(f)
pdf = f.with_suffix(".pdf")
ps = ("$ErrorActionPreference='Stop'; $w=New-Object -ComObject Word.Application; $w.Visible=$false; try { $d=$w.Documents.Open($env:DOC_IN,$false,$true); "
      "$d.ExportAsFixedFormat($env:PDF_OUT,17); $d.Close(0) } finally { $w.Quit() }")
if "--tanpa-pdf" not in sys.argv:
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, timeout=300, env={**os.environ, "DOC_IN": str(f), "PDF_OUT": str(pdf)}, capture_output=True)
print(f)
