"""Paparan Respon Bencana 151226: deck 091226 + lima slide tangkapan layar aplikasi dan alur kerjanya.

Halaman lama dirender dari PDF masukan (teks tanggal, tujuan, dan nomor halaman dihapus lalu ditulis ulang).
Slide baru memakai latar halaman lama yang isinya dikosongkan, jadi kepala, logo, dan kaki sama persis.
Jalankan: C:\\Python314\\python -X utf8 buat.py
"""
import os
import pymupdf
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

DI = os.path.dirname(os.path.abspath(__file__))
MASUK = os.path.join(DI, 'masukan', 'Respon Bencana - Digitalisasi dan Pelibatan Publik 091226.pdf')
BAHAN = os.path.join(DI, 'bahan')
POT = os.path.join(BAHAN, 'potong')
SHOT = os.path.join(BAHAN, 'shot')
KELUAR = os.path.join(DI, 'Revisi 1', 'Respon Bencana - Digitalisasi dan Pelibatan Publik 151226.pptx')

NAVY = RGBColor(0x0B, 0x1B, 0x2B)
ORANYE = RGBColor(0xD9, 0x60, 0x0F)
ABU = RGBColor(0x3A, 0x45, 0x54)
ABU_MUDA = RGBColor(0x5F, 0x6B, 0x7A)
KARTU = RGBColor(0xF1, 0xF4, 0xF7)
GARIS = RGBColor(0xD3, 0xDA, 0xE4)
ORANYE_MUDA = RGBColor(0xFA, 0xE7, 0xD5)
PUTIH = RGBColor(0xFF, 0xFF, 0xFF)
SKALA = 3  # piksel per pt pada render 2880 px

SUMBER = 'Tangkapan layar respon.bnpb.go.id, 14 Desember 2026'


# ---------- halaman lama ----------
def render_lama():
    d = pymupdf.open(MASUK)
    hapus = {0: ['Jakarta, 9 Desember 2026', 'Disampaikan kepada Kepala Badan Nasional Penanggulangan Bencana'], 3: ['4']}
    for pn, teks in hapus.items():
        hal = d[pn]
        for b in hal.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                for s in l['spans']:
                    if s['text'].strip() in teks and (pn != 3 or s['bbox'][1] > 505):
                        hal.add_redact_annot(pymupdf.Rect(s['bbox']), fill=False)
        hal.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    out = []
    for i, hal in enumerate(d, 1):
        pix = hal.get_pixmap(matrix=pymupdf.Matrix(SKALA, SKALA))
        p = os.path.join(BAHAN, f'lama{i}.png')
        pix.save(p)
        out.append(p)
    return out


def templat(sumber_png, nama):
    im = Image.open(sumber_png).convert('RGB')
    g = ImageDraw.Draw(im)
    s = SKALA
    g.rectangle([0, 28 * s, 750 * s, 79.4 * s], fill='white')        # judul
    g.rectangle([0, 84 * s, 960 * s, 510.4 * s], fill='white')       # isi
    g.rectangle([885 * s, 517 * s, 915 * s, 537.5 * s], fill=(0x0D, 0x1B, 0x29))  # nomor halaman
    p = os.path.join(BAHAN, nama)
    im.save(p)
    return p


# ---------- pembantu ----------
def latar(slide, png):
    slide.shapes.add_picture(png, 0, 0, Pt(960), Pt(540))


def teks(slide, x, y, w, h, isi, ukuran=9, warna=ABU, tebal=False, rata=PP_ALIGN.LEFT, jangkar=MSO_ANCHOR.TOP, spasi=1.1):
    """isi: str atau daftar paragraf; paragraf = str atau daftar run (teks, tebal, warna)."""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = jangkar
    paras = isi if isinstance(isi, list) else [isi]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = rata
        p.line_spacing = spasi
        runs = para if isinstance(para, list) else [(para, tebal, warna)]
        for r_teks, r_tebal, r_warna in runs:
            r = p.add_run()
            r.text = r_teks
            f = r.font
            f.name = 'Roboto'
            f.size = Pt(ukuran)
            f.bold = r_tebal
            f.color.rgb = r_warna
    return tb


def kotak(slide, x, y, w, h, isi=KARTU, garis=GARIS, bulat=True, tebal_garis=0.75):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if bulat else MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
    if bulat:
        sh.adjustments[0] = min(0.5, 6 / min(w, h))
    if isi is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = isi
    if garis is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = garis
        sh.line.width = Pt(tebal_garis)
    sh.shadow.inherit = False
    tanpa_gaya(sh)
    sh.text_frame.text = ''
    return sh


def tanpa_gaya(sh):
    st = sh._element.find(qn('p:style'))
    if st is not None:
        sh._element.remove(st)


def bulatan(slide, cx, cy, n, d=16, ukuran=9):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Pt(cx - d / 2), Pt(cy - d / 2), Pt(d), Pt(d))
    sh.fill.solid()
    sh.fill.fore_color.rgb = ORANYE
    sh.line.color.rgb = PUTIH
    sh.line.width = Pt(1.25)
    sh.shadow.inherit = False
    tanpa_gaya(sh)
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    r.font.name = 'Roboto'
    r.font.size = Pt(ukuran)
    r.font.bold = True
    r.font.color.rgb = PUTIH
    return sh


def gambar(slide, png, x, y, w=None, h=None, bulat=6, garis=GARIS, tebal=0.75):
    im = Image.open(png)
    rasio = im.height / im.width
    if w is None:
        w = h / rasio
    if h is None:
        h = w * rasio
    pic = slide.shapes.add_picture(png, Pt(x), Pt(y), Pt(w), Pt(h))
    spPr = pic._element.spPr
    geom = spPr.find(qn('a:prstGeom'))
    if bulat and geom is not None:
        geom.set('prst', 'roundRect')
        av = geom.find(qn('a:avLst'))
        if av is None:
            av = etree.SubElement(geom, qn('a:avLst'))
        gd = etree.SubElement(av, qn('a:gd'))
        gd.set('name', 'adj')
        gd.set('fmla', f'val {int(bulat / min(w, h) * 100000)}')
    if garis is not None:
        ln = etree.SubElement(spPr, qn('a:ln'))
        ln.set('w', str(int(Pt(tebal))))
        sf = etree.SubElement(ln, qn('a:solidFill'))
        c = etree.SubElement(sf, qn('a:srgbClr'))
        c.set('val', str(garis))
    return x, y, w, h


def judul(slide, t):
    teks(slide, 44, 30, 700, 42, t, ukuran=21.8, warna=NAVY, tebal=True, jangkar=MSO_ANCHOR.MIDDLE)


def nomor(slide, n):
    teks(slide, 880, 519.5, 40, 16, str(n), ukuran=11.2, warna=PUTIH, tebal=True, rata=PP_ALIGN.CENTER, jangkar=MSO_ANCHOR.MIDDLE)


def garis_h(slide, x, y, w, warna=NAVY, tebal=0.75):
    ln = slide.shapes.add_connector(1, Pt(x), Pt(y), Pt(x + w), Pt(y))
    ln.line.color.rgb = warna
    ln.line.width = Pt(tebal)
    return ln


def kepala_seksi(slide, x, y, w, t):
    teks(slide, x, y, w, 16, t, ukuran=12, warna=NAVY, tebal=True, jangkar=MSO_ANCHOR.BOTTOM)
    garis_h(slide, x, y + 19, w)


def sumber(slide, t=SUMBER, y=497):
    teks(slide, 44, y, 872, 10, t, ukuran=7.5, warna=ABU_MUDA, rata=PP_ALIGN.RIGHT)


def butir(slide, x, y, w, n, kepala, isi, ukuran=8.6):
    bulatan(slide, x + 8, y + 7, n)
    teks(slide, x + 22, y, w - 22, 14, kepala, ukuran=10.2, warna=NAVY, tebal=True)
    teks(slide, x + 22, y + 15, w - 22, 40, isi, ukuran=ukuran, warna=ABU)


# ---------- slide baru ----------
def s_alur(prs, bg):
    s = prs.slides.add_slide(prs.slide_layouts[6]); latar(s, bg)
    judul(s, 'Alur Status Laporan dari Diterima sampai Selesai')
    tahap = [
        ('Diterima', 'Sistem', 'Laporan mendapat nomor tiket dan langsung tampil di meja BPBD setempat dan BNPB.'),
        ('Dilihat', 'Petugas', 'Petugas membuka laporan; akun dan waktu buka tercatat di riwayat tiket.'),
        ('Ditelaah', 'Petugas', 'Petugas memeriksa isian, lokasi GPS, foto, dan tingkat konfirmasi.'),
        ('Diteruskan', 'BNPB', 'BNPB meneruskan atau memindahkan laporan ke meja BPBD kabupaten/kota yang tepat.'),
        ('Ditindaklanjuti', 'BPBD', 'BPBD mengambil laporan, mencatat tindakan, mengecek lapangan, dan memotret penanganan.'),
        ('Selesai', 'Petugas', 'Petugas menutup laporan; tanpa foto penanganan, petugas wajib menulis catatan.'),
    ]
    x0, y0, gap = 44, 94, 14
    w = (872 - gap * 5) / 6
    h = 112
    for i, (nama, pelaku, isi) in enumerate(tahap):
        x = x0 + i * (w + gap)
        kotak(s, x, y0, w, h, isi=ORANYE_MUDA if i == 5 else KARTU)
        bulatan(s, x + 16, y0 + 17, i + 1, d=18, ukuran=9.5)
        teks(s, x + 30, y0 + 9, w - 36, 16, nama, ukuran=10.8, warna=NAVY, tebal=True, jangkar=MSO_ANCHOR.MIDDLE)
        teks(s, x + 10, y0 + 32, w - 20, 12, pelaku, ukuran=8.2, warna=ORANYE, tebal=True)
        teks(s, x + 10, y0 + 46, w - 20, 62, isi, ukuran=8.4, warna=ABU)
        if i < 5:
            ch = s.shapes.add_shape(MSO_SHAPE.CHEVRON, Pt(x + w + 3), Pt(y0 + h / 2 - 6), Pt(8), Pt(12))
            ch.fill.solid(); ch.fill.fore_color.rgb = ORANYE; ch.line.fill.background(); ch.shadow.inherit = False; tanpa_gaya(ch)
    kotak(s, 44, 214, 872, 24, isi=KARTU, garis=None)
    teks(s, 56, 214, 850, 24, [[('Cabang lain:  ', True, NAVY),
                               ('laporan yang meragukan masuk Diragukan atau Sampah; laporan yang tidak bisa ditangani ditutup sebagai Tidak ditindaklanjuti dengan catatan wajib.', False, ABU)]],
         ukuran=8.6, jangkar=MSO_ANCHOR.MIDDLE)

    # kiri: riwayat tiket petugas
    kepala_seksi(s, 44, 246, 420, 'Petugas Melihat Riwayat Tiket')
    gx, gy, gw, gh = gambar(s, os.path.join(POT, 'p_riwayat.png'), 44, 274, h=218)
    kol = gx + gw + 16
    butir(s, kol, 278, 464 - kol, 1, 'Jejak lengkap', 'Setiap perubahan status tercatat dengan waktu dan akun petugas.')
    butir(s, kol, 336, 464 - kol, 2, 'Pindah meja', 'BNPB meneruskan laporan ke meja BPBD kabupaten/kota yang tepat.')
    butir(s, kol, 394, 464 - kol, 3, 'Tindakan tercatat', 'Contoh: kaji cepat dan pendataan, distribusi logistik, pengecekan lapangan.')

    # kanan: pelapor melacak
    kepala_seksi(s, 496, 246, 420, 'Pelapor Melacak Laporannya')
    gambar(s, os.path.join(POT, 'w_tiketkartu.png'), 496, 280, w=200)
    butir(s, 712, 278, 204, 4, 'Nomor tiket', 'Pelapor menerima nomor tiket begitu laporan terkirim.')
    butir(s, 712, 336, 204, 5, 'Status sama', 'Pelapor melihat status yang sama dengan di meja petugas.')
    butir(s, 712, 394, 204, 6, 'Dua arah', 'Balasan petugas tampil di halaman Laporan saya milik pelapor.')
    sumber(s, SUMBER + ', akun uji coba BPBD DKI Jakarta')
    nomor(s, 4)


def s_ponsel(prs, bg, n, jdl, isi):
    s = prs.slides.add_slide(prs.slide_layouts[6]); latar(s, bg)
    judul(s, jdl)
    kolom = 872 / 4
    hp = 326
    for i, (png, kep, ket) in enumerate(isi):
        cx = 44 + i * kolom
        x, y, w, h = gambar(s, os.path.join(POT, png), 0, 96, h=hp, bulat=14, garis=NAVY, tebal=1.5)
        s.shapes[-1].left = Pt(cx + (kolom - w) / 2)
        bulatan(s, cx + 14, 438, i + 1, d=18, ukuran=9.5)
        teks(s, cx + 28, 430, kolom - 36, 16, kep, ukuran=10.8, warna=NAVY, tebal=True, jangkar=MSO_ANCHOR.MIDDLE)
        teks(s, cx + 6, 451, kolom - 16, 44, ket, ukuran=8.6, warna=ABU)
    sumber(s)
    nomor(s, n)


def s_meja(prs, bg):
    s = prs.slides.add_slide(prs.slide_layouts[6]); latar(s, bg)
    judul(s, 'Meja Laporan Petugas BNPB dan BPBD')
    x, y, w, h = gambar(s, os.path.join(SHOT, 'desk-peta.png'), 44, 96, w=622)
    tanda = [(0.0, 0.125), (0.19, 0.0), (0.6, 0.55), (0.737, 0.36), (0.0, 0.915)]
    for i, (fx, fy) in enumerate(tanda, 1):
        bulatan(s, x + fx * w, y + fy * h, i, d=18, ukuran=9.5)
    kol = 686
    kepala_seksi(s, kol, 92, 230, 'Isi Meja Laporan')
    isi = [
        ('Status laporan', 'Jumlah laporan per status, dari Diterima sampai Selesai, termasuk Diragukan dan Sampah.'),
        ('Saring jenis bencana', 'Tombol per jenis bencana lengkap dengan jumlah laporannya.'),
        ('Peta sebaran', 'Titik laporan berwarna menurut status: belum, sedang, atau sudah ditangani.'),
        ('Ringkasan dampak', 'Laporan dengan korban, pengungsi, rumah rusak, dan foto; periode hari ini, pekan, atau bulan.'),
        ('Alarm darurat', 'Suara dan notifikasi untuk setiap laporan darurat yang baru masuk.'),
    ]
    for i, (k, t) in enumerate(isi):
        butir(s, kol, 122 + i * 66, 230, i + 1, k, t)
    teks(s, 44, y + h + 8, 622, 22, [[('Tampilan lain:  ', True, NAVY), ('Daftar (tabel laporan) dan Galeri (foto pelapor); menu Berkas data lanjutan, Orang dicari, Rawan longsor, dan Poster QR desa.', False, ABU)]], ukuran=8.6)
    sumber(s, SUMBER + ', akun uji coba BPBD DKI Jakarta')
    nomor(s, 7)


def s_rinci(prs, bg):
    s = prs.slides.add_slide(prs.slide_layouts[6]); latar(s, bg)
    judul(s, 'Rincian Laporan dan Tindak Lanjut Petugas')
    x, y, w, h = gambar(s, os.path.join(POT, 'p_rinci.png'), 44, 96, h=392)
    for i, (fx, fy) in enumerate([(0.2, 0.40), (0.3, 0.44), (0.675, 0.545)], 1):
        bulatan(s, x + fx * w, y + fy * h, i, d=18, ukuran=9.5)
    tx, ty, tw, th = gambar(s, os.path.join(POT, 'p_tindak.png'), x + w + 14, 96, h=392)
    bulatan(s, tx + tw - 4, ty + 4, 4, d=18, ukuran=9.5)
    kol = tx + tw + 16
    lebar = 916 - kol
    isi = [
        ('Ambil laporan', 'Nama dan jabatan petugas tercatat sebagai penangan laporan.'),
        ('Angka dampak', 'Isian yang kosong tertulis "belum didata", tidak pernah nol.'),
        ('Tingkat konfirmasi', 'Bukti yang mendukung dan yang belum ada: GPS, foto, pelapor lain.'),
        ('Tindak lanjut', 'Ubah status, foto penanganan, tindakan, cek lapangan, dan balas pelapor.'),
    ]
    for i, (k, t) in enumerate(isi):
        butir(s, kol, 94 + i * 62, lebar, i + 1, k, t)
    dx, dy, dw, dh = gambar(s, os.path.join(POT, 'p_dokumen.png'), kol, 352, w=lebar)
    bulatan(s, dx + dw - 4, dy + 4, 5, d=18, ukuran=9.5)
    teks(s, kol, dy + dh + 6, lebar, 30, 'Laporan terunduh sebagai PDF atau Word tanpa nama dan nomor pelapor.', ukuran=8.6, warna=ABU)
    sumber(s, SUMBER + ', akun uji coba BPBD DKI Jakarta')
    nomor(s, 8)


def potong_tambahan():
    im = Image.open(os.path.join(SHOT, 'beranda.png')).convert('RGB')
    im.crop((24, 4740, 756, 5070)).save(os.path.join(POT, 'w_tiketkartu.png'))
    im.crop((0, 3870, 780, 5370)).save(os.path.join(POT, 'w4_tiket.png'))


def main():
    potong_tambahan()
    lama = render_lama()
    tpl1 = templat(os.path.join(BAHAN, 'lama2.png'), 'templat01.png')
    tpl2 = templat(os.path.join(BAHAN, 'lama3.png'), 'templat02.png')

    prs = Presentation()
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    kosong = prs.slide_layouts[6]

    s = prs.slides.add_slide(kosong); latar(s, lama[0])
    teks(s, 44, 418, 186, 18, 'Jakarta, 15 Desember 2026', ukuran=10.9, warna=PUTIH, tebal=True, rata=PP_ALIGN.CENTER, jangkar=MSO_ANCHOR.MIDDLE)
    teks(s, 590, 494, 338, 16, 'Disampaikan kepada Pusdalops dan Pusdatin BNPB', ukuran=10.5, warna=PUTIH, tebal=True, rata=PP_ALIGN.CENTER, jangkar=MSO_ANCHOR.MIDDLE)
    for p in lama[1:3]:
        s = prs.slides.add_slide(kosong); latar(s, p)

    s_alur(prs, tpl1)
    s_ponsel(prs, tpl2, 5, 'Warga Melapor dalam Enam Langkah tanpa Membuat Akun', [
        ('w1_beranda.png', 'Beranda', 'Dua pintu utama, Lapor bencana dan Lapor darurat, serta tombol telepon 112 dan 117.'),
        ('w2_kenal.png', 'Kenalkan diri', 'Pelapor mengisi nama dan nomor HP tanpa daftar akun, lalu menyetujui kebijakan privasi.'),
        ('w3_sigap.png', 'Bercerita kepada Sigap', 'Pelapor bercerita dengan kata sendiri, bahasa daerah pun boleh; Sigap menanyakan yang belum ada.'),
        ('w4_tiket.png', 'BPBD menerima', 'Laporan masuk antrean BPBD setempat dan pelapor mendapat nomor tiket untuk melacak.'),
    ])
    s_ponsel(prs, tpl2, 6, 'Layanan Warga Selain Pelaporan Kejadian', [
        ('l1_info.png', 'Info daerah', 'Prakiraan hujan dan ancaman tiga hari ke depan per kabupaten/kota, serta nomor BPBD setempat.'),
        ('l2_feed.png', 'Situasi terkini', 'Laporan yang sudah ditangani petugas tampil di peta tanpa nama, nomor, dan titik pelapor.'),
        ('l3_hilang.png', 'Lapor orang hilang', 'Keluarga melaporkan orang yang belum ditemukan; hanya BNPB dan BPBD daerah itu yang membaca.'),
        ('l4_edukasi.png', 'Edukasi siaga', 'Hal yang perlu dilakukan sebelum, saat, dan sesudah tiap jenis bencana.'),
    ])
    s_meja(prs, tpl2)
    s_rinci(prs, tpl2)

    s = prs.slides.add_slide(kosong); latar(s, lama[3]); nomor(s, 9)
    s = prs.slides.add_slide(kosong); latar(s, lama[4])

    os.makedirs(os.path.dirname(KELUAR), exist_ok=True)
    prs.save(KELUAR)
    print(KELUAR)


if __name__ == '__main__':
    main()
