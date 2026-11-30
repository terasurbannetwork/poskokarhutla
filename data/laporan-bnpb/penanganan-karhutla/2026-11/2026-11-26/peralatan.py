"""Slide Peralatan Operasi Darat (pemilik 25 Nov 2026: Satgas "perlu harus" dimasukkan; versi daftar ditolak "jelek banget"; "tampilin semua";
"coba buat 3 desain slide, nanti saya pilih"). Isi dari peralatan_data.py (semua butir WA Satgas 25 Nov, tanpa penjumlahan).

    python peralatan.py            -> tiga desain (slide 3, 4, 5) untuk dipilih
    VARIAN=2 python peralatan.py   -> hanya desain terpilih sebagai slide 3
Menulis (generator).pptx dari salinan (generator tanpa peralatan).pptx, jadi jalan ulang selalu bersih.
"""
import copy, io, math, os, shutil
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from peralatan_data import UMUM, PROV, PEMBERI, NAMA_PEMBERI, CATATAN_PEMBERI, JENIS, ITEM

S = os.path.dirname(os.path.abspath(__file__))
LAMBANG = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..', 'public', 'lambang', 'provinsi'))
GEN = os.path.join(S, 'Laporan Penanganan Pengendalian Karhutla 261126 (generator).pptx')
DASAR = os.path.join(S, 'Laporan Penanganan Pengendalian Karhutla 261126 (generator tanpa peralatan).pptx')
JUDUL = 'Peralatan Operasi Darat Penanganan Karhutla per Provinsi'

NAVY, TEKS, ABU, GARIS, MUDA, BELANG = '051C2C', '1A1A1A', '6B7280', 'DCE1E7', 'E6ECF3', 'F3F6F9'
WARNA = {'BNPB': 'D9600B', 'Kemhan': '3F5F80', 'Kementan': '4A9BE0', 'Korem': '7F2704', 'Presiden': '051C2C', 'Lapangan': '6B7280'}
IN = 914400
X0, X1, Y0, YB = 548640, 548640 + 11094415, 1325880, 5852160   # bidang isi; legenda dan alat umum di bawah YB
rgb = lambda h: RGBColor.from_string(h)
NS_P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'


# ---------- unsur dasar ----------
def kotak(sl, x, y, w, h, isi=None, garis=None, bentuk=MSO_SHAPE.RECTANGLE, sudut=None, tebal=0.75):
    b = sl.shapes.add_shape(bentuk, Emu(round(x)), Emu(round(y)), Emu(round(w)), Emu(round(h)))
    if sudut is not None: b.adjustments[0] = sudut
    if isi: b.fill.solid(); b.fill.fore_color.rgb = rgb(isi)
    else: b.fill.background()
    if garis: b.line.color.rgb = rgb(garis); b.line.width = Pt(tebal)
    else: b.line.fill.background()
    st = b._element.find(NS_P + 'style')
    if st is not None: b._element.remove(st)   # gerbang D-9: tanpa schemeClr bawaan python-pptx
    return b


def tulis(sl, x, y, w, h, paragraf, kiri=PP_ALIGN.LEFT, tengah=MSO_ANCHOR.TOP, ruang=1.0, kolom=1):
    """paragraf = [[(teks, pt, tebal, warna, miring), ...], ...]; kolom > 1 = kotak teks berdampingan, dibagi per paragraf (butir tidak terpotong)."""
    if kolom > 1:
        pt = paragraf[0][-1][1]; wk = (w - (kolom - 1) * 91440) / kolom
        for j, (bag, _) in enumerate(bagi(paragraf, wk, pt, kolom)):
            if bag: tulis(sl, x + j * (wk + 91440), y, wk, h, bag, kiri, MSO_ANCHOR.TOP, ruang)
        return None
    tb = sl.shapes.add_textbox(Emu(round(x)), Emu(round(y)), Emu(round(w)), Emu(round(h)))
    t = tb.text_frame; t.word_wrap = True; t.vertical_anchor = tengah
    t.margin_left = t.margin_right = t.margin_top = t.margin_bottom = 0
    for i, runs in enumerate(paragraf):
        p = t.paragraphs[0] if i == 0 else t.add_paragraph()
        p.alignment = kiri; p.line_spacing = ruang
        for s, pt, b, w_, it in runs:
            r = p.add_run(); r.text = s; f = r.font; f.name = 'Roboto'; f.size = Pt(pt); f.bold = b; f.italic = it; f.color.rgb = rgb(w_)
    return tb


def baris(s, lebar, pt, faktor=0.46):   # perkiraan jumlah baris (lebar EMU)
    per = max(1, int(lebar / IN * 72 / (pt * faktor)))
    n, kini = 1, 0
    for k in s.split(' '):
        if kini and kini + 1 + len(k) > per: n += 1; kini = len(k)
        else: kini += (1 if kini else 0) + len(k)
    return n


def bagi(paragraf, wk, pt, kolom, faktor=0.48):
    """bagi paragraf ke kolom berdampingan dengan baris paling seimbang; kembalikan [(paragraf, jumlah baris)]"""
    n = [baris(''.join(r[0] for r in p), wk, pt, faktor) for p in paragraf]
    if kolom == 1: return [(paragraf, sum(n))]
    terbaik = min(range(1, len(n)), key=lambda c: max(sum(n[:c]), sum(n[c:])))   # dua kolom
    return [(paragraf[:terbaik], sum(n[:terbaik])), (paragraf[terbaik:], sum(n[terbaik:]))]


LH = lambda pt: pt * 1.2 / 72 * IN        # tinggi satu baris
lebar_teks = lambda s, pt, f=0.45: len(s) * pt * f / 72 * IN


def par_butir(items, pt):
    """butir berangka satu paragraf masing-masing; butir tanpa angka digabung satu paragraf abu miring."""
    par, kosong = [], []
    for pem, _, a, t in items:
        if a: par.append([(a + ' ', pt + 1, True, WARNA[pem], False), (t, pt, False, TEKS, False)])
        else: kosong.append(t)
    if kosong:
        s = ', '.join(kosong); par.append([(s[0].upper() + s[1:], pt, False, ABU, True)])
    return par


def par_alir(items, pt):
    """satu paragraf mengalir: angka tebal berwarna, butir dipisah koma; butir tanpa angka di ujung, abu miring."""
    runs, kosong = [], []
    for pem, _, a, t in items:
        if not a: kosong.append(t); continue
        if runs: runs.append((',  ', pt, False, ABU, False))
        runs += [(a + ' ', pt + 1, True, WARNA[pem], False), (t, pt, False, TEKS, False)]
    par = [runs] if runs else []
    if kosong:
        s = ', '.join(kosong); par.append([(s[0].upper() + s[1:], pt, False, ABU, True)])
    return par


def tinggi_par(par, lebar, pt, kolom=1, faktor=0.46):
    n = sum(baris(''.join(r[0] for r in p), (lebar - (kolom - 1) * 91440) / kolom, pt, faktor) for p in par)
    return math.ceil(n / kolom) * LH(pt)


# ---------- kepala slide (salinan slide 2) ----------
def slide_baru(prs, nomor):
    acuan = prs.slides[1]
    sl = prs.slides.add_slide(acuan.slide_layout)
    for ph in list(sl.placeholders): ph._element.getparent().remove(ph._element)
    for sh in acuan.shapes:
        if sh.shape_type == 13 and sh.top < 1200000:
            sl.shapes.add_picture(io.BytesIO(sh.image.blob), sh.left, sh.top, sh.width, sh.height); continue
        if sh.top in (274320, 905256, 1207008, 6446520, 6510528, 896112):
            sl.shapes._spTree.append(copy.deepcopy(sh._element))
    for sh in sl.shapes:
        if not sh.has_text_frame: continue
        tf = sh.text_frame
        if sh.top == 274320:
            r = [r for p in tf.paragraphs for r in p.runs]; r[0].text = JUDUL + (f' ({nomor})' if nomor else '')
            for q in r[1:]: q.text = ''
        elif sh.top == 905256:
            p = tf.paragraphs[0]; r = p.runs; biasa = copy.deepcopy(r[0]._r); tebal = copy.deepcopy(next(q for q in r if q.font.bold)._r)
            for q in r: q._r.getparent().remove(q._r)
            for s, b in (('Dukungan ', 0), ('BNPB', 1), (', ', 0), ('Kemhan', 1), (', ', 0), ('Kementan', 1), (', ', 0), ('Korem', 1),
                         (', dan ', 0), ('Bantuan Presiden', 1), (' untuk Satgas Darat, serta alat di lokasi pemadaman', 0)):
                e = copy.deepcopy(tebal if b else biasa); e.find('.//{*}t').text = s; p._p.append(e)
        elif sh.top == 896112 and tf.text.strip() and os.environ.get('PISAH', '1') != '1':
            # PISAH=1 (berkas Peralatan terpisah, pemilik 26 Nov): pil CUT OFF DATA slide 2 dibiarkan, gerbang cek_ada_pil menagihnya di slide pertama
            r = [r for p in tf.paragraphs for r in p.runs]; r[0].text = 'LAPORAN SATGAS   26 Nov 2026'
            for q in r[1:]: q.text = ''
    return sl


def kaki(sl, y):
    """legenda pemberi dan alat umum enam provinsi (semua butir WA ikut tampil)"""
    # legenda rata tengah (pemilik 25 Nov), jarak antarbutir seragam
    lab = [NAMA_PEMBERI[k] + (' (abu miring: tanpa jumlah)' if k == 'Lapangan' else '') for k in PEMBERI]
    lw = [lebar_teks(t, 7, 0.5) for t in lab]
    JARAK, KOTAK = 228600, 164592
    lx = X0 + (X1 - X0 - (sum(lw) + len(lab) * KOTAK + (len(lab) - 1) * JARAK)) / 2
    for k, t, w in zip(PEMBERI, lab, lw):
        kotak(sl, lx, y + 27432, 118872, 118872, isi=WARNA[k], bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, sudut=0.25)
        tulis(sl, lx + KOTAK, y, w + 91440, 173736, [[(t, 7, False, TEKS, False)]], tengah=MSO_ANCHOR.MIDDLE)
        lx += KOTAK + w + JARAK
    tulis(sl, X0, y + 201168, X1 - X0, 173736, [[('Alat umum di enam provinsi: ', 7, True, NAVY, False), (UMUM, 7, False, TEKS, False)]],
          tengah=MSO_ANCHOR.MIDDLE)


def lambang(sl, kode, x, y, tinggi):
    return sl.shapes.add_picture(os.path.join(LAMBANG, f'{kode}.png'), Emu(round(x)), Emu(round(y)), height=Emu(round(tinggi)))


# ---------- desain 1 (terpilih pemilik 25 Nov: "slide 3" deck pilihan): matriks jenis alat x provinsi ----------
def desain1(prs, nomor):
    sl = slide_baru(prs, nomor)
    KIRI, KEP, PAD, PV, AKSEN = 1060704, 338328, 54864, 18288, 27432
    IK = 201168                                   # diameter lingkaran ikon jenis alat
    IKON = dict(zip(JENIS, ['engine', 'pipe', 'drop', 'hard-hat', 'face-mask', 'truck', 'drone', 'fire-extinguisher', 'tent']))
    TX = PAD + IK + 64008                         # awal teks nama jenis
    kode = [k for k, _ in PROV]
    jenis = [j for j in JENIS if any(i[1] == j for v in ITEM.values() for i in v)]
    LB = X1 - X0 - KIRI
    BAWAH = YB + 27432

    def isi(k, j, PT):
        par, kosong = [], []
        for pem, _, a, t in [i for i in ITEM[k] if i[1] == j]:
            if a: par.append([(a + '  ', PT + 0.75, True, WARNA[pem], False), (t, PT, False, TEKS, False)])
            else: kosong.append(t)
        if kosong:
            s = ', '.join(kosong); par.append([(s[0].upper() + s[1:], PT, False, ABU, True)])
        return par

    def tata(PT, lebar):
        rows = []
        for j in jenis:
            sel, kol, h = {}, {}, LH(PT + 1.5)
            for k in kode:
                sel[k] = isi(k, j, PT)
                kol[k] = 2 if len(sel[k]) > 4 and lebar[k] > 1.9 * IN else 1
                wk = (lebar[k] - 2 * PAD - 18288 - (kol[k] - 1) * 91440) / kol[k]
                h = max(h, max(m for _, m in bagi(sel[k], wk, PT, kol[k])) * LH(PT + 0.75) * 1.04) if sel[k] else h
            h = max(h, LH(7) * baris(j, KIRI - TX - PAD / 2, 7), IK + 27432) + 2 * PV
            rows.append((j, sel, kol, h))
        return rows, KEP + AKSEN + sum(r[3] for r in rows)

    # ukuran huruf terbesar yang muat; lebar kolom provinsi dicari dengan penurunan koordinat
    hasil = None
    for PT in (7.5, 7.25, 7, 6.75, 6.5, 6.25, 6):
        bobot = {'61': 0.95, '62': 1.75, '63': 1.4, '16': 1.05, '14': 0.7, '15': 0.72}
        lebar_dari = lambda b: {k: LB * b[k] / sum(b.values()) for k in kode}
        _, tinggi = tata(PT, lebar_dari(bobot))
        for _ in range(40):
            maju = False
            for a in kode:
                for b in kode:
                    if a == b or bobot[b] < 0.5: continue
                    uji = dict(bobot); uji[a] += 0.05; uji[b] -= 0.05
                    _, t2 = tata(PT, lebar_dari(uji))
                    if t2 < tinggi - 1000: bobot, tinggi, maju = uji, t2, True
            if not maju: break
        if Y0 + tinggi <= BAWAH: hasil = (PT, lebar_dari(bobot)); break
    if not hasil: print('tinggi minimum 6 pt', round((Y0 + tinggi) / IN, 2), 'batas', round(BAWAH / IN, 2))
    assert hasil, 'matriks tidak muat pada 6 pt'
    PT, lebar = hasil
    rows, tinggi = tata(PT, lebar)
    # sisa ruang dibagi rata ke baris supaya tabel mengisi bidang dan tidak sesak
    sisa = BAWAH - Y0 - tinggi
    tambah = max(0, sisa) / len(rows)
    print('desain 1: huruf', PT, 'pt, lebar kolom (in)', {dict(PROV)[k]: round(lebar[k] / IN, 2) for k in kode}, 'tambahan baris', round(tambah / IN, 3), 'in')
    xs, x = {}, X0 + KIRI
    for k in kode: xs[k] = x; x += lebar[k]

    # kepala tabel
    kotak(sl, X0, Y0, X1 - X0, KEP, isi=NAVY)
    kotak(sl, X0, Y0 + KEP, X1 - X0, AKSEN, isi='D9600B')
    tulis(sl, X0 + PAD + AKSEN, Y0, KIRI - PAD, KEP, [[('JENIS ALAT', 8, True, 'FFFFFF', False)]], tengah=MSO_ANCHOR.MIDDLE)
    for k, nama in PROV:
        if k != kode[0]: kotak(sl, xs[k], Y0 + 91440, 0, KEP - 182880, garis='3F5F80', tebal=0.5)
        # lambang dan nama rata tengah di kolomnya (pemilik 25 Nov)
        tl = KEP - 128016
        wl = tl * 0.8                                            # perkiraan lebar lambang
        wt = min(lebar_teks(nama, 9.5, 0.55), lebar[k] - wl - 2 * PAD - 54864)
        x0 = xs[k] + (lebar[k] - (wl + 54864 + wt)) / 2
        pic = lambang(sl, k, x0, Y0 + 64008, tl)
        x0 += (wl - pic.width) / 2
        tulis(sl, x0 + pic.width + 54864, Y0, wt + 45720, KEP, [[(nama, 9.5, True, 'FFFFFF', False)]], tengah=MSO_ANCHOR.MIDDLE, ruang=0.9)
    y = Y0 + KEP + AKSEN
    atas = y
    for r, (j, sel, kol, h) in enumerate(rows):
        h += tambah
        if r % 2: kotak(sl, X0 + KIRI, y, LB, h, isi=BELANG)
        kotak(sl, X0, y, KIRI, h, isi=MUDA)                           # kolom jenis alat berlatar biru muda
        kotak(sl, X0 + PAD, y + (h - IK) / 2, IK, IK, isi='D9600B', bentuk=MSO_SHAPE.OVAL)       # ikon jenis alat (Phosphor, MIT)
        m = IK * 0.2
        sl.shapes.add_picture(os.path.join(S, 'ikon', IKON[j] + '.png'), Emu(round(X0 + PAD + m)), Emu(round(y + (h - IK) / 2 + m)), Emu(round(IK - 2 * m)), Emu(round(IK - 2 * m)))
        tulis(sl, X0 + TX, y, KIRI - TX - PAD / 2, h, [[(j, 7, True, NAVY, False)]], tengah=MSO_ANCHOR.MIDDLE, ruang=0.92)
        for k in kode:
            if sel[k]:
                tulis(sl, xs[k] + PAD + 18288, y + PV, lebar[k] - 2 * PAD - 18288, h - 2 * PV, sel[k], tengah=MSO_ANCHOR.MIDDLE, ruang=1.0, kolom=kol[k])
            else:
                tulis(sl, xs[k], y, lebar[k], h, [[('–', 8, False, 'BFC5CC', False)]], kiri=PP_ALIGN.CENTER, tengah=MSO_ANCHOR.MIDDLE)
        y += h
        kotak(sl, X0, y, X1 - X0, 1, garis=GARIS, tebal=0.5)   # tinggi 1 EMU: garis setinggi 0 selebar slide di bawah 85% dibaca deck.py sebagai garis kaki lama
    for k in kode: kotak(sl, xs[k], atas, 0, y - atas, garis=GARIS, tebal=0.5)
    kotak(sl, X0, Y0, X1 - X0, y - Y0, garis=GARIS, tebal=0.5)             # bingkai luar tabel
    kaki(sl, y + 64008)
    return y


# ---------- desain 2: matriks provinsi x pemberi ----------
def desain2(prs, nomor):
    sl = slide_baru(prs, nomor)
    PT, KIRI, KEP, PAD, PV = 6, 1188720, 338328, 64008, 41148
    KOLOM = [('BNPB', ['BNPB'], 1.75), ('Kemhan', ['Kemhan'], 2.3), ('Kementan, Korem, Bantuan Presiden', ['Kementan', 'Korem', 'Presiden'], 1.25),
             ('Di lokasi pemadaman', ['Lapangan'], 1.5)]
    tot = sum(b for *_, b in KOLOM)
    lebar = [(X1 - X0 - KIRI) * b / tot for *_, b in KOLOM]
    xs = [X0 + KIRI + sum(lebar[:i]) for i in range(len(KOLOM))]
    kotak(sl, X0, Y0, X1 - X0, KEP, isi=NAVY)
    tulis(sl, X0 + PAD, Y0, KIRI, KEP, [[('PROVINSI', 7.5, True, 'FFFFFF', False)]], tengah=MSO_ANCHOR.MIDDLE)
    for i, (judul, pem, _) in enumerate(KOLOM):
        for d, p_ in enumerate(pem):
            kotak(sl, xs[i] + PAD + d * 118872, Y0 + KEP / 2 - 45720, 91440, 91440, isi=WARNA[p_] if p_ != 'Presiden' else 'FFFFFF', bentuk=MSO_SHAPE.OVAL)
        dx = 137160 + (len(pem) - 1) * 118872
        tulis(sl, xs[i] + PAD + dx, Y0, lebar[i] - PAD - dx, KEP, [[(judul.upper(), 7, True, 'FFFFFF', False)]], tengah=MSO_ANCHOR.MIDDLE)
    y = Y0 + KEP
    for r, (k, nama) in enumerate(PROV):
        sel, kol = [], []
        for i, (_, pem, _) in enumerate(KOLOM):
            its = [it for it in ITEM[k] if it[0] in pem]
            par = [[(CATATAN_PEMBERI[(k, p)], 6, False, ABU, True)] for p in pem if (k, p) in CATATAN_PEMBERI and any(it[0] == p for it in its)]
            par += par_alir([it for p in pem for it in its if it[0] == p], PT)
            sel.append(par); kol.append(1)
        h = max(max(tinggi_par(sel[i], lebar[i] - 2 * PAD, PT, kol[i], 0.53) for i in range(len(KOLOM))), 420624) + 2 * PV
        if r % 2: kotak(sl, X0, y, X1 - X0, h, isi=BELANG)
        pic = lambang(sl, k, X0 + PAD, y + (h - 320040) / 2, 320040)
        tulis(sl, X0 + PAD + pic.width + 54864, y, KIRI - pic.width - 2 * PAD, h, [[(nama, 8.5, True, NAVY, False)]], tengah=MSO_ANCHOR.MIDDLE, ruang=0.9)
        for i in range(len(KOLOM)):
            if sel[i]: tulis(sl, xs[i] + PAD, y + PV, lebar[i] - 2 * PAD, h - 2 * PV, sel[i], ruang=1.05, kolom=kol[i], tengah=MSO_ANCHOR.MIDDLE)
            else: tulis(sl, xs[i] + PAD, y, lebar[i], h, [[('–', 7, False, 'BFC5CC', False)]], tengah=MSO_ANCHOR.MIDDLE)
        y += h
        kotak(sl, X0, y, X1 - X0, 0, garis=GARIS, tebal=0.5)
    for x in xs: kotak(sl, x, Y0 + KEP, 0, y - Y0 - KEP, garis=GARIS, tebal=0.5)
    kaki(sl, max(y, YB - 91440) + 64008)
    return y


# ---------- desain 3 (terpilih pemilik 25 Nov): kartu provinsi berisi chip, tiga kolom bertumpuk ----------
TINT = {'BNPB': 'FFE6D5', 'Kemhan': 'E6ECF3', 'Kementan': 'DDEBF7', 'Korem': 'F3E3D8', 'Presiden': 'DCE1E7'}


def desain3(prs, nomor):
    import itertools
    sl = slide_baru(prs, nomor)
    JR, KEP, PAD = 91440, 329184, 73152
    nama = dict(PROV)
    BAWAH = YB - 18288                               # dasar kartu

    def ukuran(PT):
        CH = round(PT * 1.85 / 72 * IN); return CH, 32004, 32004

    def susun_chip(k, w, PT, gambar=None, x0=0, y0=0):
        """tata chip per pemberi dalam lebar w; kembalikan tinggi. gambar=slide: sekalian menggambar."""
        CH, CG, CV = ukuran(PT)
        PL = round((PT - 0.3) * 1.9 / 72 * IN)
        y = 0
        for pem in PEMBERI:
            its = [it for it in ITEM[k] if it[0] == pem]
            if not its: continue
            # chip tanpa angka berisi beberapa alat dipecah per alat (isinya sama, tidak terlipat)
            its = [(a_, b_, c_, t_) for a_, b_, c_, t0 in its for t_ in ([t0] if c_ or lebar_teks(t0, PT, 0.5) + 109728 < w else t0.split(', '))]
            lab = NAMA_PEMBERI[pem].upper(); wl = lebar_teks(lab, max(6, PT - 0.5), 0.66) + 146304
            if gambar:
                kotak(gambar, x0, y0 + y, wl, PL, isi=WARNA[pem], bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, sudut=0.5)
                tulis(gambar, x0, y0 + y, wl, PL, [[(lab, max(6, PT - 0.5), True, 'FFFFFF', False)]], kiri=PP_ALIGN.CENTER, tengah=MSO_ANCHOR.MIDDLE)
                if (k, pem) in CATATAN_PEMBERI:
                    tulis(gambar, x0 + wl + 64008, y0 + y, w - wl - 64008, PL, [[(CATATAN_PEMBERI[(k, pem)], max(6, PT - 0.5), False, ABU, True)]],
                          tengah=MSO_ANCHOR.MIDDLE)
            y += PL + 36576
            cx = 0
            for _, _, a, t in its:
                wc = min(lebar_teks((a + ' ' if a else '') + t, PT, 0.5) + (lebar_teks(a, 1.5) if a else 0) + 128016, w)
                if cx and cx + wc > w: cx = 0; y += CH + CV
                if gambar:
                    if a:
                        kotak(gambar, x0 + cx, y0 + y, wc, CH, isi=TINT[pem], bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, sudut=0.5)
                        runs = [(a + ' ', PT + 1.5, True, WARNA[pem], False), (t, PT, False, TEKS, False)]
                    else:
                        kotak(gambar, x0 + cx, y0 + y, wc, CH, isi='FFFFFF', garis='BFC5CC', bentuk=MSO_SHAPE.ROUNDED_RECTANGLE, sudut=0.5, tebal=0.5)
                        runs = [(t, PT, False, ABU, True)]
                    tulis(gambar, x0 + cx, y0 + y, wc, CH, [runs], kiri=PP_ALIGN.CENTER, tengah=MSO_ANCHOR.MIDDLE)
                cx += wc + CG
            y += CH + 73152
        return y - 73152

    tinggi_kartu = lambda k, w, PT: KEP + 2 * PAD + susun_chip(k, w - 2 * PAD, PT)
    # cari pasangan kolom (atas, bawah) dan ukuran huruf terbesar yang muat
    kode = [k for k, _ in PROV]
    LB = X1 - X0 - 2 * JR
    terbaik = None
    pasangan = set()
    for urut in itertools.permutations(kode):
        pasangan.add(tuple(sorted(tuple(sorted(urut[i:i + 2])) for i in (0, 2, 4))))
    for PT in (7, 6.5, 6.25, 6):
        cache = {}
        th = lambda k, w: cache.setdefault((k, round(w / 9144)), tinggi_kartu(k, w, PT))
        for kol in pasangan:
            for b1 in range(26, 46):
                for b2 in range(26, 46):
                    b3 = 100 - b1 - b2
                    if not 20 <= b3 <= 46: continue
                    ws = [LB * b1 / 100, LB * b2 / 100, LB * b3 / 100]
                    tinggi = max(th(a, w_) + JR + th(c, w_) for (a, c), w_ in zip(kol, ws))
                    if tinggi <= BAWAH - Y0 and (terbaik is None or tinggi < terbaik[0]): terbaik = (tinggi, kol, ws)
        if terbaik: break
    if not terbaik:
        print('ruang', round((BAWAH - Y0) / IN, 2), 'in')
    assert terbaik, 'kartu tidak muat pada 6 pt'
    _, kol, ws = terbaik
    # kartu besar di atas; urutan kolom mengikuti urutan provinsi baku
    kw = sorted(zip(kol, ws), key=lambda c: min(kode.index(q) for q in c[0]))
    print('desain 3: huruf', PT, 'pt, kolom', [([nama[q] for q in c], round(w_ / IN, 2)) for c, w_ in kw])
    x = X0
    for (pas, w) in kw:
        a, b = sorted(pas, key=lambda q: -tinggi_kartu(q, w, PT))
        ha = tinggi_kartu(a, w, PT)
        for k, y, h in ((a, Y0, ha), (b, Y0 + ha + JR, BAWAH - Y0 - ha - JR)):
            kotak(sl, x, y, w, h, isi='FFFFFF', garis=GARIS)
            kotak(sl, x, y, w, KEP, isi=NAVY)
            kotak(sl, x, y + KEP - 27432, w, 27432, isi='D9600B')     # garis aksen di bawah kepala kartu
            pic = lambang(sl, k, x + PAD, y + 45720, KEP - 100584)
            tulis(sl, x + PAD + pic.width + 64008, y, w - pic.width - 2 * PAD, KEP - 27432, [[(nama[k], 9.5, True, 'FFFFFF', False)]], tengah=MSO_ANCHOR.MIDDLE)
            susun_chip(k, w - 2 * PAD, PT, sl, x + PAD, y + KEP + PAD)
        x += w + JR
    kaki(sl, BAWAH + 82296)
    return BAWAH


DESAIN = {1: desain1, 2: desain2, 3: desain3}


def bangun(varian):
    shutil.copyfile(DASAR, GEN)
    prs = Presentation(GEN)
    for v in varian:
        y = DESAIN[v](prs, f'desain {v}' if len(varian) > 1 else None)
        print(f'desain {v}: dasar isi {y / IN:.2f} in (batas {YB / IN:.2f})', 'LEWAT' if y > YB else 'ok')
    prs.save(GEN)
    print('ok', GEN, len(prs.slides), 'slide')


if __name__ == '__main__':
    v = os.environ.get('VARIAN')
    bangun([int(v)] if v else [1, 2, 3])
