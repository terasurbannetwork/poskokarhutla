"""Laporan Penanganan Bencana Sosial Tanah Papua (desk bencana non alam Papua), dua halaman: Dampak dan Penanganan.

Arahan Direktur di grup WA, 5 Des 2026: pelaporannya sama seperti karhutla, data digabung dan dilaporkan harian. Mulai 5 Des
pemilik memperluas cakupan dari Kabupaten Mimika ke seluruh Tanah Papua dengan laporan harian Kogabwilhan III. Angka tiap hari
ada di data_harian/<tanggal>.json; berkas sumber disimpan lokal di ../masukan/<tanggal>/ (di-gitignore, tidak pernah ke repo
publik). Versi Mimika saja (Revisi 1 sampai 18) diarsipkan di arsip/buat_deck_mimika_r18.py.

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/buat_deck.py [YYYY-MM-DD] [Revisi N]
"""
import json, math, os, sys
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

SINI = Path(__file__).resolve().parent
REPO = SINI.parents[4]
SKILL = Path(os.environ.get('DECK_BNPB', Path.home() / '.claude/skills/ppt-konsultan/bnpb'))
sys.path.insert(0, str(SKILL / 'scripts'))
import ikon as IK   # noqa: E402
from tema import muat   # noqa: E402

TEMA = muat(str(SKILL / 'assets/proyek-bnpb/tema.json'))
KRIS = SKILL / 'assets/logo-bersama/kris-logo.png'
BNPB = SINI / 'bahan/logo-bnpb.png'
GEO = REPO / 'public/geo'


TANGGAL = sys.argv[1] if len(sys.argv) > 1 else sorted(p.stem for p in (SINI / 'data_harian').glob('*.json'))[-1]
DATA = json.load(open(SINI / 'data_harian' / f'{TANGGAL}.json', encoding='utf-8'))
REVISI = sys.argv[2] if len(sys.argv) > 2 else 'Revisi 25'

# daftar kebutuhan prioritas dari BPBD Provinsi Papua Tengah (pesan Yosia, 4 Des 2026); jumlahnya menunggu angka resmi
KEBUTUHAN = [('Bahan makanan dan air bersih', 'Jiwa mengungsi dan hari layanan', 'lucide:utensils'),
             ('Selimut dan alas tidur', 'Jiwa mengungsi', 'lucide:bed-double'),
             ('Pakaian layak pakai', 'Jiwa mengungsi', 'baju'),
             ('Obat-obatan dan layanan kesehatan', 'Korban luka dan jiwa mengungsi', 'kesehatan'),
             ('Kebutuhan bayi dan balita', 'Jumlah bayi dan balita', 'bayi'),
             ('Kebutuhan ibu hamil dan lansia', 'Jumlah ibu hamil dan lansia', 'lucide:hand-heart'),
             ('Tenda atau tempat pengungsian', 'KK mengungsi per titik', 'deck:tenda'),
             ('Perlengkapan sanitasi dan kebersihan', 'Jiwa per titik pengungsian', 'lucide:droplet')]


def ribu(n):
    return f'{n:,}'.replace(',', '.')


def jumlah(kunci):
    return sum(w[kunci] for w in DATA['wilayah'] if w[kunci] is not None)

# ======================================================================== warna (tema proyek-bnpb, sama dengan deck karhutla)
NAVY, MERAH, SLATE, ORANYE = '051C2C', 'C8102E', '3E5A78', 'D9600B'
TEKS, TEKS3, GARIS, PUTIH = '1A1A1A', '6B7280', 'CBD3DE', 'FFFFFF'
ABU_PIL, BARIS = 'E5E9EF', 'F3F5F8'
F = 'Roboto'
BAGIAN = ['Dampak', 'Penanganan']   # lampiran tidak masuk navigasi (pemilik 5 Des)   # urutan bagian deck untuk navigasi atas
BARU = chr(10)   # pemisah paragraf di runs


def ikon(konsep, token='kertas'):
    return str(IK.png(TEMA, konsep, token, str(SINI / 'bahan/ikon')))


class K:
    def __init__(self, s):
        self.s = s

    def kotak(self, x, y, w, h, isi=None, garis=None, tebal=0.75, bentuk=MSO_SHAPE.RECTANGLE, radius=None):
        sh = self.s.shapes.add_shape(bentuk, Pt(x), Pt(y), Pt(w), Pt(h))
        if isi:
            sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(isi)
        else:
            sh.fill.background()
        if garis:
            sh.line.color.rgb = RGBColor.from_string(garis); sh.line.width = Pt(tebal)
        else:
            sh.line.fill.background()
        if bentuk == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = min(0.5, (radius if radius is not None else min(w, h) / 2) / max(1, min(w, h)))
        st = sh._element.find(qn('p:style'))
        if st is not None:
            sh._element.remove(st)
        return sh

    def bulat(self, x, y, w, h, isi=None, garis=None, radius=None, tebal=0.75):
        return self.kotak(x, y, w, h, isi, garis, tebal, MSO_SHAPE.ROUNDED_RECTANGLE, radius)

    def garis(self, x0, y0, x1, y1, warna=TEKS, tebal=0.75):
        ln = self.s.shapes.add_connector(1, Pt(x0), Pt(y0), Pt(x1), Pt(y1))
        ln.line.color.rgb = RGBColor.from_string(warna); ln.line.width = Pt(tebal)
        st = ln._element.find(qn('p:style'))
        if st is not None:
            ln._element.remove(st)

    def gambar(self, p, x, y, w=None, h=None):
        return self.s.shapes.add_picture(str(p), Pt(x), Pt(y), Pt(w) if w else None, Pt(h) if h else None)

    def teks(self, x, y, w, h, runs, rata='l', jangkar='m', bungkus=True, kiri=0, kanan=0, spasi=None):
        tb = self.s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        tf = tb.text_frame; tf.word_wrap = bungkus
        tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom = Pt(kiri), Pt(kanan), 0, 0
        tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[jangkar]
        p = tf.paragraphs[0]
        for r in runs:
            if r == '\n':
                p = tf.add_paragraph(); continue
            t, pt, w_, b = (list(r) + [None] * 4)[:4]
            run = p.add_run(); run.text = t
            run.font.name = F; run.font.size = Pt(pt); run.font.bold = bool(b)
            run.font.color.rgb = RGBColor.from_string(w_ or TEKS)
        for p in tf.paragraphs:
            p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[rata]
            if spasi:
                p.line_spacing = spasi
        return tb


def judul_runs(teks, pt, dasar=TEKS):
    """'Status [Tanggap Darurat] ...': bagian dalam [..] oranye tebal."""
    import re
    out = []
    for i, bag in enumerate(re.split(r'\[([^\]]+)\]', teks)):
        if bag:
            out.append((bag, pt, ORANYE if i % 2 else dasar, bool(i % 2)))
    return out


def bingkai(prs, no, bagian, judul, sub, sumber):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    k = K(s)
    # navigasi bagian: semua bagian deck tampil, yang aktif oranye bergaris tebal, lainnya abu; halaman lampiran tanpa navigasi
    lebar = 873.6 / len(BAGIAN)
    if bagian in BAGIAN:
        k.garis(43.2, 17, 916.8, 17, 'BFC5CC', 0.5)
    for i, nama in enumerate(BAGIAN if bagian in BAGIAN else [], 1):
        x = 43.2 + (i - 1) * lebar
        aktif = nama == bagian
        if aktif:
            k.kotak(x + 6, 16, lebar - 12, 2, ORANYE)
        k.teks(x, 2, lebar, 14, [(f'{i:02d}', 8, ORANYE if aktif else 'A9B4C2', True),
                                 (f'  {nama}', 8, TEKS if aktif else TEKS3, aktif)], rata='c', bungkus=False)
    # judul + subjudul satu blok, rata tengah atas-bawah di antara garis bagian (y 18) dan garis kepala (y 95), sejajar logo;
    # pil cut off dibuang (pemilik 5 Des 2026)
    k.teks(43.2, 18, 700, 77, [(judul, 22, TEKS, True), BARU] + judul_runs(sub, 12), jangkar='m', spasi=1.0)
    tengah = (18 + 95) / 2
    k.gambar(KRIS, 770.25, tengah - 12.6, 108.4, 25.2)
    k.gambar(BNPB, 889.4, tengah - 17.3, 27.4, 34.6)
    k.garis(43.2, 95, 916.8, 95, TEKS, 0.75)
    k.garis(43.2, 508, 916.8, 508, TEKS, 0.75)
    k.kotak(43.2, 513, 873.6, 23, NAVY)
    k.kotak(51, 519.5, 3, 10, '68A8E0')
    lab, isi = sumber.split(':', 1)
    k.teks(59, 513, 600, 23, [(lab + ':', 7.5, PUTIH, True), (isi, 7.5, PUTIH, False)], bungkus=False)
    k.teks(662, 513, 192, 23, [('© 2026 Badan Nasional Penanggulangan Bencana', 8, PUTIH)], rata='r', bungkus=False)
    k.teks(874, 513, 43, 23, [(str(no), 8, PUTIH, True)], rata='c', bungkus=False)
    k.bulat(43.2, 106.6, 873.6, 351.4, PUTIH, GARIS, radius=6)
    return s, k


def ubin(k, x, y, w, warna, konsep, label, nilai, satuan):
    k.bulat(x, y, w, 40, warna, radius=4)
    k.gambar(ikon(konsep), x + 10, y + 10.5, 19, 19)
    bar = label.split('|')
    runs = [(bar[0], 8.5, PUTIH, True)] + ([BARU, (bar[1], 7.5, 'DCE3EB', False)] if len(bar) > 1 else [])
    k.teks(x + 35, y, w - 40, 40, runs, bungkus=False)
    isi = [(nilai, 20, PUTIH, True)] if nilai[:1].isdigit() else [(nilai, 10, PUTIH, True)]   # pemilik 5 Des: kanan ubin angka saja
    k.teks(x + 35, y, w - 46, 40, isi, rata='r', bungkus=False)


def kepala_seksi(k, x, y, w, teks, kanan=''):
    k.teks(x, y, w, 16, [(teks, 8.5, TEKS3, True)] + ([(f'   {kanan}', 8.5, TEKS, True)] if kanan else []), bungkus=False)
    k.garis(x, y + 19, x + w, y + 19, GARIS, 0.75)
    return y + 25


def pil_kosong(k, x, y, w, teks='Dalam pendataan'):
    k.bulat(x, y, w, 15, ABU_PIL)
    k.teks(x, y, w, 15, [(teks, 7.5, TEKS3, True)], rata='c', bungkus=False)


# ======================================================================== bantu peta
def geo(path):
    return json.load(open(path, encoding='utf-8'))['features']


def cincin(f):
    g = f['geometry']
    return g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]


def pusat(f):
    best = max((p[0] for p in cincin(f)), key=lambda r: abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]))))
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(best, best[1:] + best[:1])) / 2
    cx = cy = 0
    for (x0, y0), (x1, y1) in zip(best, best[1:] + best[:1]):
        c = x0 * y1 - x1 * y0; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return cx / (6 * a), cy / (6 * a)


# glif gaya Lucide yang belum ada di registri skill; dipakai lokal deck ini saja (registri skill tidak diubah)
GLIF_LOKAL = {
    'baju': '<path d="M20.38 3.46 16 2a4 4 0 0 1-8 0L3.62 3.46a2 2 0 0 0-1.34 2.23l.58 3.47a1 1 0 0 0 .99.84H6v10c0 1.1.9 2 2 2h8a2 2 0 0 0 2-2V10h2.15a1 1 0 0 0 .99-.84l.58-3.47a2 2 0 0 0-1.34-2.23z"/>',
    'bayi': '<path d="M9 12h.01"/><path d="M15 12h.01"/><path d="M10 16c.5.3 1.2.5 2 .5s1.5-.2 2-.5"/>'
            '<path d="M19 6.3a9 9 0 0 1 1.8 3.9 2 2 0 0 1 0 3.6 9 9 0 0 1-17.6 0 2 2 0 0 1 0-3.6A9 9 0 0 1 12 3c2 0 3.5 1.1 3.5 2.5s-.9 2.5-2 2.5c-.8 0-1.5-.4-1.5-1"/>',
}


def ikon_bebas(nama, hx=NAVY):
    import hashlib
    import pymupdf
    isi = GLIF_LOKAL[nama] if nama in GLIF_LOKAL else (IK.svg_glif(TEMA['ikon'][nama]) if nama in TEMA['ikon'] else IK.svg_glif(nama))
    isi = isi.replace('currentColor', '#' + hx)
    f = SINI / 'bahan/ikon' / f'bebas-{hashlib.sha1((nama + hx + isi).encode()).hexdigest()[:10]}.png'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 24 24" fill="none" '
               f'stroke="#{hx}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{isi}</svg>')
        pymupdf.open('svg', svg.encode())[0].get_pixmap(alpha=True).save(f)
    return str(f)


def kartu(k, x, y, w, h, konsep, judul, meta=''):
    """Wadah satu topik: bingkai tipis, kepala biru muda berikon dan bernama seksi (AGENTS 3.5, kepala terang)."""
    k.bulat(x, y, w, h, PUTIH, GARIS, radius=4)
    k.bulat(x, y, w, 24, 'DCEBF8', radius=4)
    k.kotak(x, y + 12, w, 12, 'DCEBF8')
    k.garis(x, y + 24, x + w, y + 24, GARIS, 0.5)
    k.gambar(ikon_bebas(konsep), x + 10, y + 6, 12, 12)
    k.teks(x + 28, y, w - 36, 24, [(judul, 9, NAVY, True)], bungkus=False)
    if meta:
        k.teks(x, y, w - 10, 24, [(meta, 8, SLATE, True)], rata='r', bungkus=False)
    return y + 24




# ======================================================================== peta Tanah Papua
PROV = {'91': 'Papua', '92': 'Papua Barat', '93': 'Papua Selatan', '94': 'Papua Tengah', '95': 'Papua Pegunungan', '96': 'Papua Barat Daya'}


def peta(png, ext, wpt, hpt, kena, skala=4):
    """Kab/kota bercatat dampak oranye, lainnya biru muda; garis provinsi abu tua. Kembalikan titik tengah tiap kab."""
    lon0, lon1, la1, la0 = ext
    W, H = int(wpt * skala), int(hpt * skala)
    pr = lambda x, y: ((x - lon0) / (lon1 - lon0) * W, (la1 - y) / (la1 - la0) * H)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    pusat_kab = {}
    for kp in PROV:
        fs = geo(GEO / f'kabupaten/{kp}.json')
        for f in fs:
            nm = f['properties']['kab']
            pusat_kab[nm] = pusat(f)
            isi = rgb(ORANYE) if nm in kena else rgb('D6E2EE')
            for poly in cincin(f):
                pts = [pr(x, y) for x, y in poly[0]]
                dr.polygon(pts, fill=isi); dr.line(pts + pts[:1], fill=(255, 255, 255, 255), width=skala)
    for kp in PROV:   # garis provinsi: tepi luar gabungan kab digambar ulang tipis abu tua
        for f in geo(GEO / f'kabupaten/{kp}.json'):
            for poly in cincin(f):
                pts = [pr(x, y) for x, y in poly[0]]
                dr.line(pts + pts[:1], fill=rgb('B4C0CF'), width=max(1, skala // 2))
    im.save(png)
    return pusat_kab


def pita_prov(k, x, y, w, h, prov):
    """Pita kelompok provinsi: nama kapital rata kiri, tanpa lambang (pemilik 5 Des: lambang dan rata tengah dibatalkan)."""
    k.kotak(x, y, w, h, 'DCEBF8')
    k.teks(x + 8, y, w - 16, h, [(prov.upper(), 7, NAVY, True)], bungkus=False)


def halaman1(prs):
    d = DATA
    W = d['wilayah']
    n_kab = sum(len(w['kab']) for w in W)
    n_prov = len({w['prov'] for w in W})
    s, k = bingkai(prs, 1, 'Dampak', f'Dampak Bencana Sosial di Tanah Papua per {d["tanggal_panjang"]}',
                   f'Kerusuhan di [{n_kab} kabupaten/kota] pada [{n_prov} provinsi] menyebabkan [{jumlah("md")} orang] meninggal dunia dan [{ribu(jumlah("pengungsi"))} orang] mengungsi',
                   f'Sumber: Kogabwilhan III, pembaruan {d["tanggal_panjang"]} pukul {d["jam_update"]}; batas wilayah BIG')
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v) in enumerate([(NAVY, 'jiwa', f'MENINGGAL DUNIA|termasuk {d["korban_aparat"]["md"]}', str(jumlah('md'))),
                                          (MERAH, 'kesehatan', f'LUKA-LUKA|termasuk {d["korban_aparat"]["luka"]}', str(jumlah('luka'))),
                                          (SLATE, 'pengungsi', 'MENGUNGSI|jiwa di posko TNI dan Polri', ribu(jumlah('pengungsi'))),
                                          (ORANYE, 'rumah', f'BANGUNAN RUSAK|dan {jumlah("kendaraan")} kendaraan rusak', str(jumlah('bangunan')))]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, '')

    # ---- peta kiri: kab/kota bercatat dampak oranye, nomor sama dengan nomor baris tabel
    PX0, PY0, PW, PH = 50, 162, 415, 272
    lon0, lon1, latc = 128.4, 141.4, -4.5
    span_lat = (lon1 - lon0) * PH / PW
    ext = (lon0, lon1, latc + span_lat / 2, latc - span_lat / 2)
    png = SINI / 'bahan/peta-papua.png'
    kena = {kb for w in W for kb in w['kab']}
    pk = peta(png, ext, PW, PH, kena)
    k.gambar(png, PX0, PY0, PW, PH)
    pt = lambda lon, lat: (PX0 + (lon - ext[0]) / (ext[1] - ext[0]) * PW, PY0 + (ext[2] - lat) / (ext[2] - ext[3]) * PH)
    # penanda bernomor; geser untuk kab yang berdempetan, dengan garis ke titik tengah
    geser = {'Kota Sorong': (-16, -12), 'Sorong': (-4, -14), 'Tambrauw': (8, -12), 'Maybrat': (12, 6), 'Sorong Selatan': (-10, 12),
             'Manokwari': (6, -12), 'Teluk Bintuni': (0, 8), 'Kota Jayapura': (8, -10), 'Jayawijaya': (-6, -8), 'Nduga': (-12, 8),
             'Pegunungan Bintang': (6, 6), 'Nabire': (0, -6), 'Mimika': (0, 6), 'Kaimana': (0, 4)}
    for i, w in enumerate(W, 1):
        for kb in w['kab']:
            tx, ty = pt(*pk[kb])
            dx, dy = geser.get(kb, (0, 0))
            mx, my = tx + dx, ty + dy
            if (dx, dy) != (0, 0):
                k.garis(tx, ty, mx, my, NAVY, 0.5)
            k.kotak(mx - 6, my - 6, 12, 12, NAVY, PUTIH, 0.75, MSO_SHAPE.OVAL)
            k.teks(mx - 6, my - 6, 12, 12, [(str(i), 6.5, PUTIH, True)], rata='c', bungkus=False)
    km = PW / ((ext[1] - ext[0]) * 111.32 * math.cos(math.radians(latc)))
    k.kotak(PX0 + 8, PY0 + PH - 40, 8.6, 12.2, NAVY, bentuk=MSO_SHAPE.ISOSCELES_TRIANGLE)
    k.teks(PX0 + 1, PY0 + PH - 27, 23, 10, [('U', 8, NAVY, True)], rata='c', bungkus=False)
    k.garis(PX0 + 32, PY0 + PH - 20, PX0 + 32 + 200 * km, PY0 + PH - 20, NAVY, 1)
    k.teks(PX0 + 32, PY0 + PH - 33, 200 * km, 11, [('200 km', 8, NAVY, True)], rata='c', bungkus=False)
    lg = [(ORANYE, 'Kab/kota dengan korban, pengungsi, atau kerusakan'), ('D6E2EE', 'Kab/kota lain di Tanah Papua')]
    lebar_i = [22 + len(t) * 4.1 for _, t in lg]
    LY = PY0 + PH + 2
    lx = PX0 + (PW - sum(lebar_i) - 14 * (len(lg) - 1)) / 2
    for (w, t), li in zip(lg, lebar_i):
        k.kotak(lx, LY + 4, 8, 8, w)
        k.teks(lx + 12, LY, li - 12, 16, [(t, 7.5, TEKS)], bungkus=False)
        lx += li + 14

    # ---- kanan: tabel per kab/kota dikelompokkan per provinsi, angka total ada di ubin (tanpa baris total)
    X, Wk, Y = 478, 431, 163
    CN = 151
    CW = (Wk - CN) / 5
    kol = ['MENINGGAL', 'LUKA', 'MENGUNGSI', 'BANGUNAN|RUSAK', 'KENDARAAN|RUSAK']
    k.bulat(X, Y, Wk, 24, NAVY, radius=3)
    k.teks(X, Y, CN, 24, [('KABUPATEN/KOTA', 7.5, PUTIH, True)], rata='c', bungkus=False)
    for j, t in enumerate(kol):
        a = t.split('|')
        k.teks(X + CN + j * CW, Y, CW, 24, [(a[0], 7, PUTIH, True)] + ([BARU, (a[1], 7, PUTIH, True)] if len(a) > 1 else []),
               rata='c', spasi=0.9)
    prov_urut = list(dict.fromkeys(w['prov'] for w in W))
    HB = 16
    catatan_h = 16
    h = (452 - catatan_h - Y - 26 - HB * len(prov_urut)) / len(W)
    y = Y + 26
    no = 0
    for pv in prov_urut:
        pita_prov(k, X, y, Wk, HB, pv)
        y += HB
        baris = [w for w in W if w['prov'] == pv]
        for n, w in enumerate(baris):
            no += 1
            k.kotak(X + 8, y + (h - 11) / 2, 11, 11, NAVY, bentuk=MSO_SHAPE.OVAL)
            k.teks(X + 8, y + (h - 11) / 2, 11, 11, [(str(no), 6, PUTIH, True)], rata='c', bungkus=False)
            k.teks(X + 24, y, CN - 24, h, [(w['nama'], 8.5, TEKS)], bungkus=False)
            for j, kunci in enumerate(['md', 'luka', 'pengungsi', 'bangunan', 'kendaraan']):
                v = w[kunci]
                run = [('–', 9, 'A9B4C2', True)] if v is None else [(ribu(v), 9.5, NAVY, True)]
                k.teks(X + CN + j * CW, y, CW, h, run, rata='c', bungkus=False)
            y += h
            if n < len(baris) - 1:
                k.garis(X + 24, y, X + Wk, y, 'E5E9EF', 0.5)
    # catatan: tiga keterangan pendek berpenanda, dua baris rapi (pemilik 5 Des: bagusin)
    y1, y2 = y + 3, y + 15
    k.bulat(X, y1 + 1, 16, 10, ABU_PIL, radius=5)
    k.teks(X, y1 + 1, 16, 10, [('–', 7, TEKS3, True)], rata='c', bungkus=False)
    k.teks(X + 20, y1, 170, 12, [('Tidak tercantum di laporan sumber', 7.5, TEKS3)], bungkus=False)
    gab = [str(i) for i, w in enumerate(W, 1) if len(w['kab']) > 1]
    xx = X + 170   # satu baris dengan catatan tanda pisah (catatan Papua Selatan dihapus pemilik 5 Des)
    y2 = y1
    for g in gab:
        k.kotak(xx + 2, y2 + 1, 10, 10, NAVY, bentuk=MSO_SHAPE.OVAL)
        k.teks(xx + 2, y2 + 1, 10, 10, [(g, 5.5, PUTIH, True)], rata='c', bungkus=False)
        xx += 13
    k.teks(xx + 5, y2, Wk, 12, [('Satu baris memuat dua kab/kota, digabung oleh sumber', 7.5, TEKS3)], bungkus=False)
    return s


def halaman2(prs):
    d = DATA
    warga = sum(e['warga'] or 0 for e in d['evakuasi'])
    jenazah = sum(e['jenazah'] or 0 for e in d['evakuasi'])
    s, k = bingkai(prs, 2, 'Penanganan', f'Penanganan Bencana Sosial di Tanah Papua per {d["tanggal_panjang"]}',
                   f'Sebanyak [{warga} warga] dan [{jenazah} jenazah] dievakuasi lewat udara, sementara [{d["dapur"]} dapur lapangan] di Wamena melayani [{ribu(d["dilayani_dapur"])} pengungsi]',
                   f'Sumber: Kogabwilhan III, pembaruan {d["tanggal_panjang"]} pukul {d["jam_update"]}; jenis kebutuhan prioritas dari {d["kebutuhan_sumber"]}')
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v) in enumerate([(NAVY, 'wilayah', f'LOKASI PENAMPUNGAN|posko TNI dan Polri di {sum(1 for w in d["wilayah"] for kb in w["kab"] if (w["rinci"].get("per_kab", {}).get(kb, {"pengungsi": w["pengungsi"]})["pengungsi"]))} kab/kota', str(d['lokasi_penampungan'])),
                                          (SLATE, 'pengungsi', 'WARGA DIEVAKUASI|lewat udara, 2 sampai 4 Des', str(warga)),
                                          (MERAH, 'jiwa', 'JENAZAH DIEVAKUASI|lewat udara, 2 sampai 4 Des', str(jenazah)),
                                          (ORANYE, 'lembaga', 'PERSONEL TNI|pengamanan di 4 Kodam', ribu(d['personel_tni']))]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, '')

    # ---- kiri: kebutuhan prioritas warga Tanah Papua (jenis kebutuhan dari daftar BPBD Provinsi Papua Tengah)
    X2, W2, Y = 50, 435, 161
    y = kartu(k, X2, Y, W2, 452 - Y, 'pengungsi', 'Kebutuhan prioritas warga')
    k.bulat(X2 + 8, y + 6, W2 - 16, 20, NAVY, radius=3)
    k.teks(X2 + 8, y + 6, 214, 20, [('JENIS KEBUTUHAN', 7.5, PUTIH, True)], rata='c', bungkus=False)
    k.teks(X2 + 222, y + 6, 138, 20, [('DIHITUNG DARI', 7.5, PUTIH, True)], rata='c', bungkus=False)
    k.teks(X2 + 360, y + 6, 70, 20, [('JUMLAH', 7.5, PUTIH, True)], rata='c', bungkus=False)
    y += 28
    h2 = (452 - y - 4) / len(KEBUTUHAN)
    for n, (butir, dasar, kon) in enumerate(KEBUTUHAN):
        k.kotak(X2 + 12, y + (h2 - 22) / 2, 22, 22, 'FCE6D4', bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon_bebas(kon, ORANYE), X2 + 17, y + (h2 - 12) / 2, 12, 12)
        k.teks(X2 + 44, y, 178, h2, [(butir, 9.5, TEKS, True)])
        k.teks(X2 + 222, y, 138, h2, [(dasar, 8.5, TEKS3)])
        pil_kosong(k, X2 + 360 + 2, y + (h2 - 15) / 2, 66, 'Menunggu data')
        y += h2
        if n < len(KEBUTUHAN) - 1:
            k.garis(X2 + 12, y, X2 + W2 - 12, y, 'E5E9EF', 0.5)

    # ---- kanan atas: evakuasi udara per asal
    X, Wk = 497, 412
    HE = 24 + 28 + 22 * len(d['evakuasi']) + 4
    y = kartu(k, X, Y, Wk, HE, 'lucide:truck', 'Evakuasi korban terdampak')
    kol = [('ASAL', 134, 'l'), ('TANGGAL', 70, 'l'), ('ANGKUTAN', 108, 'l'), ('WARGA', 42, 'c'), ('JENAZAH', 42, 'c')]
    k.bulat(X + 8, y + 6, Wk - 16, 20, NAVY, radius=3)
    xx = X + 8
    for t, w, r in kol:
        k.teks(xx, y + 6, w, 20, [(t, 7.5, PUTIH, True)], rata='c', bungkus=False)
        xx += w
    y += 28
    for n, e in enumerate(d['evakuasi']):
        xx = X + 8
        sel = [[(e['asal'], 8.5, TEKS, True)], [(e['tanggal'], 8.5, TEKS)], [(e['angkutan'], 8.5, TEKS)]]
        sel += [[('–', 9, 'A9B4C2', True)] if e[kk] is None else [(ribu(e[kk]), 9.5, NAVY, True)] for kk in ('warga', 'jenazah')]
        for (t, w, r), run in zip(kol, sel):
            k.teks(xx, y, w, 22, run, rata=r, kiri=6 if r == 'l' else 0, bungkus=False)
            xx += w
        y += 22
        if n < len(d['evakuasi']) - 1:
            k.garis(X + 12, y, X + Wk - 12, y, 'E5E9EF', 0.5)

    # ---- kanan bawah: layanan dan bantuan untuk pengungsi
    YL = Y + HE + 8
    HL = 452 - YL
    y = kartu(k, X, YL, Wk, HL, 'lucide:hand-helping', 'Layanan dan bantuan untuk pengungsi')
    hu = (HL - 24 - 4) / len(d['layanan'])
    for n, (kon, judul, isi) in enumerate(d['layanan']):
        yy = y + 2 + n * hu
        k.kotak(X + 12, yy + (hu - 20) / 2, 20, 20, 'DCEBF8', bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon_bebas(kon), X + 16.5, yy + (hu - 11) / 2, 11, 11)
        k.teks(X + 40, yy, 108, hu, [(judul, 8.5, TEKS, True)], spasi=0.95)
        k.teks(X + 150, yy, Wk - 160, hu, [(isi, 8, TEKS)], spasi=0.95)
        if n < len(d['layanan']) - 1:
            k.garis(X + 12, yy + hu, X + Wk - 12, yy + hu, 'E5E9EF', 0.5)
    return s


# ======================================================================== lampiran: data lengkap per provinsi
def bungkus_baris(teks, lebar_pt, pt=7.5):
    """Perkiraan jumlah baris teks Roboto pada lebar tertentu (rata-rata 0,5 em per huruf)."""
    return max(1, math.ceil(len(teks) * pt * 0.5 / lebar_pt))


# kolom tabel lampiran: (kunci, lebar, rata, kelompok kepala, label)
KOL_LAMP = [('kab', 96, 'l', '', 'KABUPATEN/KOTA'), ('md', 42, 'c', 'KORBAN', 'MENINGGAL'), ('luka', 34, 'c', 'KORBAN', 'LUKA'),
            ('pg', 48, 'c', 'PENGUNGSIAN', 'JUMLAH'), ('lok', 128, 'l', 'PENGUNGSIAN', 'LOKASI PENAMPUNGAN'),
            ('b', 46, 'c', 'KERUSAKAN', 'BANGUNAN'), ('r4', 36, 'c', 'KERUSAKAN', 'MOBIL'), ('r2', 36, 'c', 'KERUSAKAN', 'MOTOR'),
            ('ket', 112, 'l', 'KERUSAKAN', 'RINCIAN'), ('kej', 138, 'l', '', 'KEJADIAN UTAMA'), ('pen', 144, 'l', '', 'PENANGANAN')]
GABUNG_KOL = {'md', 'luka', 'kej', 'pen'}   # sel yang dilaporkan sumber per gabungan kab, digambar satu sel menurun
LH_L, PAD_L = 9.4, 7


def baris_lampiran():
    """Satu baris per kab/kota, dikelompokkan per provinsi; wilayah gabungan sumber jadi beberapa baris dengan sel korban menurun."""
    d = DATA
    out = []
    for no, w in enumerate(d['wilayah'], 1):
        r = w['rinci']
        rusak = {x[0]: x for x in r['rusak']}
        kej = r['kejadian'] + (f', korban termasuk {r["aparat"]}' if r['kejadian'] and r['aparat'] else '') if r['kejadian'] else \
            (f'Korban termasuk {r["aparat"]}' if r['aparat'] else '')
        for i, kb in enumerate(w['kab']):
            pk = r.get('per_kab', {}).get(kb, {'pengungsi': w['pengungsi'], 'penampungan': r['penampungan']})
            _, bg, r4, r2, ket = rusak[kb]
            out.append({'prov': w['prov'], 'no': no, 'kab': kb, 'grup': w['nama'], 'awal': i == 0, 'n_grup': len(w['kab']),
                        'md': w['md'], 'luka': w['luka'], 'pg': pk['pengungsi'], 'lok': pk['penampungan'],
                        'b': bg, 'r4': r4, 'r2': r2, 'ket': ket[0].upper() + ket[1:], 'kej': kej, 'pen': r.get('penanganan', '')})
    # tinggi baris dari isi terpanjang; sel menurun dibagi ke baris kelompoknya
    for b in out:
        b['n'] = max(bungkus_baris(str(b[kk] or ''), w - PAD_L * 2) for kk, w, rt, _, _ in KOL_LAMP if rt == 'l' and kk not in GABUNG_KOL)
    for b in out:
        if b['awal']:
            grup = [x for x in out if x['grup'] == b['grup']]
            perlu = max(bungkus_baris(str(b[kk] or ''), w - PAD_L * 2) for kk, w, rt, _, _ in KOL_LAMP if kk in GABUNG_KOL and rt == 'l')
            kurang = perlu - sum(x['n'] for x in grup)
            if kurang > 0:
                for x in grup:
                    x['n'] += math.ceil(kurang / len(grup))
    for b in out:
        b['h'] = max(18, b['n'] * LH_L + PAD_L)
    return out


def lampiran_semua(prs, hal_awal):
    """Tabel data lengkap per provinsi, dipecah ke beberapa halaman tanpa memotong satu provinsi."""
    d = DATA
    rows = baris_lampiran()
    prov_urut = list(dict.fromkeys(b['prov'] for b in rows))
    HB, HK, Y0, BAWAH = 17, 30, 113, 452
    blok = [(pv, [b for b in rows if b['prov'] == pv]) for pv in prov_urut]
    nihil = list(d.get('nihil_ket', {}).items())
    halaman, cur, tinggi = [], [], HK
    for pv, bs in blok:
        t = HB + sum(b['h'] for b in bs)
        if cur and tinggi + t > BAWAH - Y0 - 16:
            halaman.append(cur); cur, tinggi = [], HK
        cur.append((pv, bs)); tinggi += t
    halaman.append(cur)
    n_hal = len(halaman)
    for ih, isi in enumerate(halaman):
        nama = [pv for pv, _ in isi] + ([nm for nm, _ in nihil] if ih == n_hal - 1 else [])
        daftar = nama[0] if len(nama) == 1 else ', '.join(nama[:-1]) + (',' if len(nama) > 2 else '') + ' dan ' + nama[-1]
        s, k = bingkai(prs, hal_awal + ih, 'Lampiran', f'Lampiran: Data Lengkap Dampak per Provinsi ({ih + 1} dari {n_hal})',
                       f'Rincian korban, pengungsian, kerusakan, kejadian utama, dan penanganan di [{daftar}]',
                       f'Sumber: Kogabwilhan III, pembaruan {d["tanggal_panjang"]} pukul {d["jam_update"]}')
        X = 50
        WT = sum(w for _, w, _, _, _ in KOL_LAMP)
        xs, xx = {}, X
        for kk, w, _, _, _ in KOL_LAMP:
            xs[kk] = xx; xx += w
        # kepala dua tingkat: kelompok di atas, kolom di bawah; kolom tanpa kelompok menurun dua tingkat
        y = Y0
        k.bulat(X, y, WT, HK, NAVY, radius=3)
        kel = {}
        for kk, w, _, g, _ in KOL_LAMP:
            if g:
                kel.setdefault(g, [xs[kk], 0]); kel[g][1] += w
        for g, (gx, gw) in kel.items():
            k.teks(gx, y, gw, 14, [(g, 7, PUTIH, True)], rata='c', bungkus=False)
            k.garis(gx + 6, y + 14, gx + gw - 6, y + 14, '3E5A78', 0.75)
        for kk, w, rt, g, lab in KOL_LAMP:
            if g:
                k.teks(xs[kk], y + 14, w, 15, [(lab, 6.5, 'DCE3EB', True)], rata='c', bungkus=False)
            else:
                k.teks(xs[kk], y, w, HK, [(lab, 7, PUTIH, True)], rata='c', bungkus=False)
        y += HK
        for pv, bs in isi:
            pita_prov(k, X, y, WT, HB, pv)
            y += HB
            for ib, b in enumerate(bs):
                h = b['h']
                # sel menurun untuk wilayah gabungan: tinggi seluruh kelompok, digambar di baris pertama
                hg = sum(x['h'] for x in bs if x['grup'] == b['grup'])
                for kk, w, rt, _, _ in KOL_LAMP:
                    menurun = kk in GABUNG_KOL and b['n_grup'] > 1
                    if menurun and not b['awal']:
                        continue
                    tinggi_sel = hg if menurun else h
                    v = b[kk]
                    if kk == 'kab':
                        k.kotak(X + PAD_L, y + (h - 11) / 2, 11, 11, NAVY, bentuk=MSO_SHAPE.OVAL)
                        k.teks(X + PAD_L, y + (h - 11) / 2, 11, 11, [(str(b['no']), 6, PUTIH, True)], rata='c', bungkus=False)
                        k.teks(X + PAD_L + 15, y, w - PAD_L - 15, h, [(v, 8, TEKS, True)], spasi=0.95)
                    elif rt == 'c':
                        run = [('–', 8.5, 'A9B4C2', True)] if v is None else [(ribu(v), 8.5, NAVY, True)]
                        k.teks(xs[kk], y, w, tinggi_sel, run, rata='c', bungkus=False)
                    else:
                        run = [('–', 8.5, 'A9B4C2', True)] if not v else [(v, 7.5, TEKS)]
                        k.teks(xs[kk], y, w, tinggi_sel, run, kiri=PAD_L, kanan=PAD_L - 2, spasi=0.95,
                               rata='c' if not v else 'l')
                y += h
                # garis antarbaris: di dalam kelompok gabungan, kolom menurun tidak digaris
                if ib < len(bs) - 1:
                    sama = bs[ib + 1]['grup'] == b['grup']
                    for kk, w, _, _, _ in KOL_LAMP:
                        if not (sama and kk in GABUNG_KOL):
                            k.garis(xs[kk], y, xs[kk] + w, y, 'E5E9EF', 0.5)
        if ih == n_hal - 1:
            for nm, t in nihil:
                pita_prov(k, X, y, WT, HB, nm)
                y += HB
                k.teks(X, y, WT, 18, [(t, 7.5, TEKS)], kiri=PAD_L, bungkus=False)
                y += 18
        k.teks(X, y + 3, WT, 12, [('–', 8, 'A9B4C2', True), (' tidak tercantum di laporan Kogabwilhan III. Sel korban, kejadian, dan penanganan yang menurun dua baris dilaporkan sumber sebagai gabungan dua kab/kota.', 7, TEKS3)],
               bungkus=False)
    return hal_awal + n_hal


def cek_kepala_tengah(prs):
    """Pemilik berulang kali (5 Des 2026): kepala tabel SELALU rata tengah. Gagal keras bila ada kepala tabel tidak di tengah."""
    from pptx.enum.text import PP_ALIGN as PA
    salah = []
    for i, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            for par in sh.text_frame.paragraphs:
                runs = [r for r in par.runs if r.text.strip()]
                if not runs or not par.text.isupper() or len(par.text.strip()) < 3:
                    continue
                kepala = all(r.font.size is not None and r.font.size.pt <= 7.5 and r.font.color and r.font.color.type is not None
                             and str(r.font.color.rgb) in ('FFFFFF', 'DCE3EB') for r in runs)
                if kepala and par.alignment != PA.CENTER:
                    salah.append(f'hal {i}: {par.text}')
    assert not salah, 'kepala tabel harus rata tengah: ' + '; '.join(salah)


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    halaman1(prs)
    halaman2(prs)
    lampiran_semua(prs, 3)
    keluar = SINI / REVISI
    keluar.mkdir(exist_ok=True)
    p = keluar / f'Laporan Penanganan Bencana Sosial Tanah Papua {DATA["kode"]}.pptx'
    prs.core_properties.title = p.stem; prs.core_properties.author = 'BNPB'
    cek_kepala_tengah(prs)
    prs.save(p)
    print(p)


if __name__ == '__main__':
    main()
