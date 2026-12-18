"""Laporan Penanganan Bencana Sosial Tanah Papua (desk bencana non alam Papua): Dampak, Penanganan, Logistik BNPB, dan lampiran.

Arahan Direktur di grup WA, 5 Desember 2026: pelaporannya sama seperti karhutla, data digabung dan dilaporkan harian. Mulai 5 Desember
pemilik memperluas cakupan dari Kabupaten Mimika ke seluruh Tanah Papua dengan laporan harian Kogabwilhan III. Angka tiap hari
ada di data_harian/<tanggal>.json; berkas sumber disimpan lokal di ../masukan/<tanggal>/ (di-gitignore, tidak pernah ke repo
publik). Versi Mimika saja (Revisi 1 sampai 18) diarsipkan di arsip/buat_deck_mimika_r18.py.

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/buat_deck.py [YYYY-MM-DD] [Revisi N]

Keluaran: <YYYY-MM-DD>/Revisi N/ (dipisah per tanggal, nomor revisi mulai 1 tiap tanggal; tanpa argumen revisi = nomor berikutnya).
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
# keluaran dipisah per tanggal (pemilik 9 Desember 2026): <tanggal>/Revisi N, nomor revisi mulai dari 1 tiap tanggal
_ada = [int(p.name.split()[-1]) for p in (SINI / TANGGAL).glob('Revisi *') if p.name.split()[-1].isdigit()]
REVISI = sys.argv[2] if len(sys.argv) > 2 else f'Revisi {max(_ada, default=0) + 1}'

# daftar kebutuhan prioritas dari BPBD Provinsi Papua Tengah (pesan Yosia, 4 Desember 2026); jumlahnya menunggu angka resmi
def ribu(n):
    return f'{n:,}'.replace(',', '.')


def jumlah(kunci):
    return sum(w[kunci] for w in DATA['wilayah'] if w[kunci] is not None)

# ======================================================================== warna (tema proyek-bnpb, sama dengan deck karhutla)
NAVY, MERAH, SLATE, ORANYE = '051C2C', 'C8102E', '3E5A78', 'D9600B'
TEKS, TEKS3, GARIS, PUTIH = '1A1A1A', '6B7280', 'CBD3DE', 'FFFFFF'
ABU_PIL, BARIS = 'E5E9EF', 'F3F5F8'
F = 'Roboto'
BAGIAN = ['Dampak', 'Penanganan', 'Logistik']   # lampiran tidak masuk navigasi (pemilik 5 Desember)   # urutan bagian deck untuk navigasi atas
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


_LAMPIRAN = []   # judul lampiran yang sudah bernomor


def bingkai(prs, no, bagian, judul, sub, sumber):
    if judul.startswith('Lampiran: '):   # lampiran bernomor (pemilik 9 Desember 2026); halaman lanjutan "(n dari m)" memakai nomor yang sama
        inti = judul[10:].split(' (')[0]
        if inti not in _LAMPIRAN:
            _LAMPIRAN.append(inti)
        judul = f'Lampiran {_LAMPIRAN.index(inti) + 1}: ' + judul[10:]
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
    # pil cut off dibuang (pemilik 5 Desember 2026)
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
    k.bulat(43.2, 106.6, 873.6, 393.4 if bagian == 'Lampiran' else 351.4, PUTIH, GARIS, radius=6)   # lampiran memakai ruang sampai garis bawah
    return s, k


def ubin(k, x, y, w, warna, konsep, label, nilai, satuan):
    k.bulat(x, y, w, 40, warna, radius=4)
    k.gambar(ikon_bebas(konsep, PUTIH) if konsep.startswith('lucide:') else ikon(konsep), x + 10, y + 10.5, 19, 19)
    bar = label.split('|')
    runs = [(bar[0], 8.5, PUTIH, True)] + ([BARU, (bar[1], 7.5, 'DCE3EB', False)] if len(bar) > 1 else [])
    k.teks(x + 35, y, w - 40, 40, runs, bungkus=False)
    isi = [(nilai, 20, PUTIH, True)] if nilai[:1].isdigit() else [(nilai, 10, PUTIH, True)]   # pemilik 5 Desember: kanan ubin angka saja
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
    'jam': '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    'cek': '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    'verif': '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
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
    """Pita kelompok provinsi: nama kapital rata kiri, tanpa lambang (pemilik 5 Desember: lambang dan rata tengah dibatalkan)."""
    k.kotak(x, y, w, h, 'DCEBF8')
    k.teks(x + 8, y, w - 16, h, [(prov.upper(), 7, NAVY, True)], bungkus=False)


def halaman1(prs):
    d = DATA
    W = d['wilayah']
    n_kab = sum(len(w['kab']) for w in W)
    n_prov = len({w['prov'] for w in W})
    s, k = bingkai(prs, 1, 'Dampak', f'Dampak Bencana Sosial di Tanah Papua per {d["tanggal_panjang"]}',
                   f'Kerusuhan di [{n_kab} kabupaten/kota] pada [{n_prov} provinsi] menyebabkan [{jumlah("md")} orang] meninggal dunia dan [{ribu(jumlah("pengungsi"))} orang] mengungsi',
                   f'Sumber: Kogabwilhan III, ' + ('' if d.get('sumber_ringkas') else 'pembaruan ') + f'{d.get("sumber_tanggal", d["tanggal_panjang"])} pukul {d["jam_update"]}{("; " + d["tambah_sumber"]) if d.get("tambah_sumber") else ""}; batas wilayah BIG')
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v) in enumerate([(NAVY, 'jiwa', f'MENINGGAL DUNIA|termasuk {d["korban_aparat"]["md"]}', str(jumlah('md'))),
                                          (MERAH, 'kesehatan', f'LUKA-LUKA|termasuk {d["korban_aparat"]["luka"]}', str(jumlah('luka'))),
                                          (SLATE, 'pengungsi', 'MENGUNGSI|' + d.get('ket_pengungsi', 'jiwa di posko TNI dan Polri'), ribu(jumlah('pengungsi'))),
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
    # pil nama kab/kota (pemilik 7 Desember): titik di pusat kab, garis ke pil bernomor; status tanggap darurat ikut di pil
    LABEL = {'Kota Sorong': (128, 171, 'l'), 'Sorong': (128, 189, 'l'), 'Sorong Selatan': (150, 234, 'l'), 'Maybrat': (160, 252, 'r'),
             'Tambrauw': (165, 168, 'r'), 'Manokwari': (240, 176, 'r'), 'Teluk Bintuni': (248, 212, 'r'), 'Kaimana': (205, 296, 'r'),
             'Nabire': (300, 234, 'r'), 'Mimika': (268, 330, 'r'), 'Jayawijaya': (345, 258, 'r'), 'Nduga': (384, 318, 'r'),
             'Pegunungan Bintang': (456, 357, 'l'), 'Kota Jayapura': (440, 212, 'l'), 'Jayapura': (440, 195, 'l')}
    if False:   # pil bertanda tanggap darurat lebih lebar: tumpuk di tepi kiri peta (8 Desember)
        LABEL.update({'Kota Sorong': (53, 173, 'R'), 'Sorong': (53, 200, 'R'), 'Sorong Selatan': (53, 234, 'R'),
                      'Tambrauw': (182, 164, 'r'), 'Manokwari': (262, 180, 'r')})
    td = {}
    for wil, _, st, per, _ in d.get('status_td', []):
        if st == 'td':
            td[wil.replace('Kabupaten ', '').replace('Kota ', 'Kota ')] = per
    for i, w in enumerate(W, 1):
        for kb in w['kab']:
            tx, ty = pt(*pk[kb])
            lx, ly, sisi = LABEL.get(kb, (tx + 8, ty, 'r'))
            ada_td = kb in d['td_kab'] if 'td_kab' in d else bool(td.get(kb) or td.get(w['prov']))   # td_kab: daftar tegas kab/kota bertanggap darurat
            wn = len(kb) * 3.5 + (2 if i >= 10 else 0)
            WTAG = 60
            lebar = 17 + wn + 7   # tanda 'Tanggap darurat' di pil dihapus pemilik 9 Desember: cukup nomor merah
            tinggi = 14
            x0 = lx if sisi in 'rR' else lx - lebar   # R: pil mulai di lx, garis dari ujung kanan pil (pil di tepi kiri peta)
            ujung = x0 if sisi == 'r' else x0 + lebar
            k.garis(tx, ty, ujung, ly, SLATE, 0.5)
            k.kotak(tx - 1.8, ty - 1.8, 3.6, 3.6, NAVY, PUTIH, 0.5, MSO_SHAPE.OVAL)
            k.bulat(x0, ly - tinggi / 2, lebar, tinggi, PUTIH, 'B8C4D2', radius=tinggi / 2, tebal=0.5)
            k.kotak(x0 + 2, ly - 5, 10, 10, MERAH if ada_td else NAVY, bentuk=MSO_SHAPE.OVAL)   # nomor merah = tanggap darurat (pemilik 9 Desember)
            k.teks(x0 + 2, ly - 5, 10, 10, [(str(i), 5.5 if i < 10 else 5, PUTIH, True)], rata='c', bungkus=False)
            k.teks(x0 + 14, ly - tinggi / 2, wn + 4, tinggi, [(kb, 7, NAVY, True)], bungkus=False)
            if False:   # tanda tanggap darurat di dalam pil (pemilik 7 Desember: cukup "Tanggap darurat")
                xt = x0 + lebar - WTAG - 2
                k.bulat(xt, ly - 5, WTAG, 10, MERAH, radius=5)
                k.gambar(ikon_bebas('lucide:siren', PUTIH), xt + 5, ly - 3.2, 6.4, 6.4)
                k.teks(xt + 12, ly - 5, WTAG - 15, 10, [('Tanggap darurat', 5.5, PUTIH, True)], rata='c', bungkus=False)
    km = PW / ((ext[1] - ext[0]) * 111.32 * math.cos(math.radians(latc)))
    k.kotak(PX0 + 8, PY0 + PH - 40, 8.6, 12.2, NAVY, bentuk=MSO_SHAPE.ISOSCELES_TRIANGLE)
    k.teks(PX0 + 1, PY0 + PH - 27, 23, 10, [('U', 8, NAVY, True)], rata='c', bungkus=False)
    k.garis(PX0 + 32, PY0 + PH - 20, PX0 + 32 + 200 * km, PY0 + PH - 20, NAVY, 1)
    k.teks(PX0 + 32, PY0 + PH - 33, 200 * km, 11, [('200 km', 8, NAVY, True)], rata='c', bungkus=False)
    lg = [(ORANYE, 'Kab/kota dengan korban, pengungsi, atau kerusakan'), ('D6E2EE', 'Kab/kota lain'), (MERAH, 'Berstatus tanggap darurat')]
    if 'td_kab' in d and not d['td_kab']:   # semua status berakhir (15 Desember): legenda merah tidak tampil
        lg = lg[:2]
    lebar_i = [16 + len(t) * 3.45 for _, t in lg]
    LY = PY0 + PH + 2
    lx = PX0 + (PW - sum(lebar_i) - 14 * (len(lg) - 1)) / 2
    for (w, t), li in zip(lg, lebar_i):
        k.kotak(lx, LY + 4, 8, 8, w, bentuk=MSO_SHAPE.OVAL if w == MERAH else MSO_SHAPE.RECTANGLE)
        k.teks(lx + 12, LY, li + 10, 16, [(t, 7.5, TEKS)], bungkus=False)
        lx += li + 14

    # ---- kanan: tabel per kab/kota dikelompokkan per provinsi, total provinsi di pita biru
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
    catatan_h = (28 if DATA.get('sebab_md') else 16) + 12 * len(DATA.get('catatan_tambah', []))
    h = (452 - catatan_h - Y - 26 - HB * len(prov_urut)) / len(W)
    y = Y + 26
    no = 0
    for pv in prov_urut:
        pita_prov(k, X, y, Wk, HB, pv)
        baris = [w for w in W if w['prov'] == pv]
        for j, kunci in enumerate(['md', 'luka', 'pengungsi', 'bangunan', 'kendaraan']):   # total provinsi di pita, tebal (pemilik 7 Desember)
            isi = [w[kunci] for w in baris if w[kunci] is not None]
            run = [(ribu(sum(isi)), 9, NAVY, True)] if isi else [('–', 9, 'A9B4C2', True)]
            k.teks(X + CN + j * CW, y, CW, HB, run, rata='c', bungkus=False)
        y += HB
        for n, w in enumerate(baris):
            no += 1
            k.kotak(X + 8, y + (h - 11) / 2, 11, 11, MERAH if any(kb in d.get('td_kab', []) for kb in w['kab']) else NAVY, bentuk=MSO_SHAPE.OVAL)
            k.teks(X + 8, y + (h - 11) / 2, 11, 11, [(str(no), 6, PUTIH, True)], rata='c', bungkus=False)
            k.teks(X + 24, y, CN - 24, h, [(w['nama'], 8.5, TEKS)], bungkus=False)
            for j, kunci in enumerate(['md', 'luka', 'pengungsi', 'bangunan', 'kendaraan']):
                v = w[kunci]
                run = [('–', 9, 'A9B4C2', False)] if v is None else [(ribu(v), 9.5, TEKS, False)]   # isi tidak tebal (pemilik 7 Desember)
                k.teks(X + CN + j * CW, y, CW, h, run, rata='c', bungkus=False)
            y += h
            if n < len(baris) - 1:
                k.garis(X + 24, y, X + Wk, y, 'E5E9EF', 0.5)
    # catatan: tiga keterangan pendek berpenanda, dua baris rapi (pemilik 5 Desember: bagusin)
    y1, y2 = y + 3, y + 15
    k.bulat(X, y1 + 1, 16, 10, ABU_PIL, radius=5)
    k.teks(X, y1 + 1, 16, 10, [('–', 7, TEKS3, True)], rata='c', bungkus=False)
    k.teks(X + 20, y1, 170, 12, [('Tanpa angka dari Kogabwilhan III', 7.5, TEKS3)], bungkus=False)
    gab = [str(i) for i, w in enumerate(W, 1) if len(w['kab']) > 1]
    xx = X + 170   # satu baris dengan catatan tanda pisah (catatan Papua Selatan dihapus pemilik 5 Desember)
    y2 = y1
    for g in gab:
        k.kotak(xx + 2, y2 + 1, 10, 10, MERAH if any(kb in d.get('td_kab', []) for kb in W[int(g) - 1]['kab']) else NAVY, bentuk=MSO_SHAPE.OVAL)
        k.teks(xx + 2, y2 + 1, 10, 10, [(g, 5.5, PUTIH, True)], rata='c', bungkus=False)
        xx += 13
    k.teks(xx + 5, y2, Wk, 12, [('Satu baris memuat dua kab/kota, digabung oleh sumber', 7.5, TEKS3)], bungkus=False)
    if d.get('sebab_md'):
        k.bulat(X, y1 + 13, 16, 10, ABU_PIL, radius=5)
        k.teks(X, y1 + 13, 16, 10, [('i', 7, TEKS3, True)], rata='c', bungkus=False)
        k.teks(X + 20, y1 + 12, Wk - 20, 12, [(d['sebab_md'], 7.5, TEKS3)], bungkus=False)
    for j, t in enumerate(d.get('catatan_tambah', [])):   # angka di luar jumlah, misalnya pengungsi yang masih diverifikasi (9 Desember)
        yj = y1 + 12 * (j + 2)
        k.bulat(X, yj + 1, 16, 10, ABU_PIL, radius=5)
        k.teks(X, yj + 1, 16, 10, [('i', 7, TEKS3, True)], rata='c', bungkus=False)
        k.teks(X + 20, yj, Wk - 20, 12, [(t, 7.5, NAVY, True)], bungkus=False)
    return s


def halaman2_keamanan(k, X2, YS, W2, HS, d):
    y = kartu(k, X2, YS, W2, HS, 'lucide:shield-check', 'Langkah keamanan di Kabupaten Nabire')
    ls = d['keamanan_nabire']
    per = math.ceil(len(ls) / 2)
    hb = (HS - 24 - 6) / per
    wc = (W2 - 24) / 2
    for i, t in enumerate(ls):
        cx = X2 + 12 + (i // per) * wc
        cy = y + 3 + (i % per) * hb
        k.kotak(cx, cy + (hb - 14) / 2, 14, 14, NAVY, bentuk=MSO_SHAPE.OVAL)
        k.teks(cx, cy + (hb - 14) / 2, 14, 14, [(str(i + 1), 7, PUTIH, True)], rata='c', bungkus=False)
        k.teks(cx + 20, cy, wc - 26, hb, [(t, 8, TEKS)], spasi=0.95)


def halaman2(prs):
    d = DATA
    warga = sum(e['warga'] or 0 for e in d['evakuasi'])
    jenazah = sum(e['jenazah'] or 0 for e in d['evakuasi'])
    # tonase bantuan BNPB dari laporan harian Tim BNPB (11 Desember), pengganti angka evakuasi 2–4 Desember yang sudah lama
    tn = d.get('tonase')
    ton = lambda kg: f'{kg / 1000:.1f}'.replace('.', ',')
    s, k = bingkai(prs, 2, 'Penanganan', f'Penanganan Bencana Sosial di Tanah Papua per {d["tanggal_panjang"]}',
                   f'BNPB sudah mengirim [{ton(tn["tiba_kg"])} ton bantuan] ke {tn["tiba_prov"]} provinsi, sementara [{ton(tn["kirim_kg"])} ton] lagi masih dalam pengiriman' if tn else
                   f'Sebanyak [{warga} warga] dan [{jenazah} jenazah] dievakuasi lewat udara, sementara [{d["dapur"]} dapur lapangan] di Wamena melayani [{ribu(d["dilayani_dapur"])} pengungsi]',
                   d.get('sumber_penanganan') or f'Sumber: Kogabwilhan III, pembaruan {d.get("sumber_tanggal", d["tanggal_panjang"])} pukul {d["jam_update"]}; SK Gubernur Papua Tengah, SK Bupati Nabire, dan BPBD Kabupaten Nabire')
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v) in enumerate([(NAVY, 'wilayah', *d['ubin_lokasi']) if d.get('ubin_lokasi') else
                                          (NAVY, 'wilayah', f'LOKASI PENAMPUNGAN|posko TNI dan Polri di {sum(1 for w in d["wilayah"] for kb in w["kab"] if (w["rinci"].get("per_kab", {}).get(kb, {"pengungsi": w["pengungsi"]})["pengungsi"]))} kab/kota', str(d['lokasi_penampungan'])),
                                          (SLATE, 'lucide:package', f'BANTUAN BNPB TIBA|ton, di {tn["tiba_prov"]} provinsi', ton(tn['tiba_kg'])) if tn else
                                          (SLATE, 'pengungsi', 'WARGA DIEVAKUASI|lewat udara, 2–4 Desember', str(warga)),
                                          (MERAH, 'lucide:truck', f'BANTUAN DALAM PENGIRIMAN|ton, ke {tn["kirim_prov"]} provinsi', ton(tn['kirim_kg'])) if tn else
                                          (MERAH, 'jiwa', 'JENAZAH DIEVAKUASI|lewat udara, 2–4 Desember', str(jenazah)),
                                          (ORANYE, 'lembaga', 'PERSONEL TNI|pengamanan di 4 Kodam', ribu(d['personel_tni']))]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, '')

    # ---- kiri atas: status tanggap darurat per wilayah; wilayah tanpa SK tertulis "Belum ada data" (bukan garis waktu,
    # pemilik 6 Desember: data bisa bolong, garis waktu memberi kesan lengkap)
    X2, W2, Y = 50, 435, 161
    st = d['status_td']
    kt = d.get('kegiatan_tim')
    LEBAR_STATUS = len(st) > 9 and kt   # status panjang (10 Desember): kolom kiri penuh
    HK = 452 - Y if LEBAR_STATUS else 178
    y = kartu(k, X2, Y, W2, HK, 'tanggap-darurat', 'Status tanggap darurat per wilayah')
    kol = [('WILAYAH', 138), ('STATUS', 88), ('PERIODE', 72), ('DASAR', 121)]
    k.bulat(X2 + 8, y + 6, W2 - 16, 20, NAVY, radius=3)
    xx = X2 + 8
    for t, w in kol:
        k.teks(xx, y + 6, w, 20, [(t, 7.5, PUTIH, True)], rata='c', bungkus=False)
        xx += w
    y += 28
    rh = (Y + HK - 4 - y) / len(st)
    for n, (wil, tingkat, status, periode, dasar) in enumerate(st):
        xx = X2 + 8
        k.teks(xx, y, kol[0][1], rh, [(wil, 8.5 if not tingkat else (8 if len(wil) < 24 else 7.5), TEKS if not tingkat else TEKS3, not tingkat)],
               kiri=8 + 10 * tingkat, bungkus=False)
        xx += kol[0][1]
        wp = kol[1][1] - 12
        # pil status berikon (pemilik 7 Desember): sirene untuk tanggap darurat, jam untuk belum ada data, centang untuk nihil
        ikon_st, isi_st, teks_st, warna_st = {'td': ('lucide:siren', NAVY, 'Tanggap darurat', PUTIH),
                                              'belum': ('jam', ABU_PIL, 'Belum ada data', TEKS3),
                                              'verif': ('verif', ABU_PIL, 'Perlu verifikasi', TEKS3),
                                              'konflik': ('lucide:siren', SLATE, 'Keadaan konflik', PUTIH),
                                              'akhir': ('jam', ABU_PIL, 'Berakhir', TEKS3),
                                              'nihil': ('cek', ABU_PIL, 'Nihil kejadian', TEKS3)}[status]
        yp = y + (rh - 14) / 2
        k.bulat(xx + 6, yp, wp, 14, isi_st, radius=7)
        k.gambar(ikon_bebas(ikon_st, warna_st), xx + 12, yp + 3, 8, 8)
        k.teks(xx + 20, yp, wp - 16, 14, [(teks_st, 7.5, warna_st, True)], rata='c', bungkus=False)
        xx += kol[1][1]
        for v, (_, w) in zip((periode, dasar), kol[2:]):
            k.teks(xx, y, w, rh, [(v, 8 if len(v) < 30 else 7, TEKS)] if v else [('–', 9, 'A9B4C2', True)], rata='c', bungkus=False)
            xx += w
        y += rh
        if n < len(st) - 1:
            k.garis(X2 + 12, y, X2 + W2 - 12, y, 'E5E9EF', 0.5)

    # ---- kiri bawah: kegiatan Tim BNPB berfoto (8 Desember), atau langkah keamanan Nabire pada hari sebelumnya
    YS = Y + HK + 8
    HS = 452 - YS
    if LEBAR_STATUS:
        pass
    elif kt:
        y = kartu(k, X2, YS, W2, HS, 'lembaga', kt['judul'], kt['tanggal'])
        nf = len(kt['foto'])
        fw = (W2 - 16 - 8 * (nf - 1)) / nf
        fh = HS - 24 - 8 - 6 - 22
        for i, (nm, cap) in enumerate(kt['foto']):
            fx = X2 + 8 + i * (fw + 8)
            ft = foto_potong(nm, fw, fh, kt.get('foto_tanggal', '2026-12-08'))
            if ft:
                k.gambar(ft, fx, y + 8, fw, fh)
            k.teks(fx, y + 8 + fh + 2, fw, 22, [(cap, 7.5, TEKS)], rata='c', jangkar='t', spasi=0.95)
    else:
        halaman2_keamanan(k, X2, YS, W2, HS, d)

    # ---- kanan atas: evakuasi udara per asal
    X, Wk = 497, 412
    if LEBAR_STATUS:
        HE = 150
        y = kartu(k, X, Y, Wk, HE, 'lembaga', kt['judul'], kt['tanggal'])
        nf = len(kt['foto'])
        fw = (Wk - 16 - 8 * (nf - 1)) / nf
        fh = HE - 24 - 8 - 6 - 22
        for i, (nm, cap) in enumerate(kt['foto']):
            fx = X + 8 + i * (fw + 8)
            ft = foto_potong(nm, fw, fh, kt.get('foto_tanggal', '2026-12-08'))
            if ft:
                k.gambar(ft, fx, y + 8, fw, fh)
            k.teks(fx, y + 8 + fh + 2, fw, 22, [(cap, 7.5, TEKS)], rata='c', jangkar='t', spasi=0.95)
        return halaman2_layanan(k, X, Y, Wk, HE, d, s)
    HE = 24 + 28 + 19 * len(d['evakuasi']) + 4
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
            k.teks(xx, y, w, 19, run, rata=r, kiri=6 if r == 'l' else 0, bungkus=False)
            xx += w
        y += 19
        if n < len(d['evakuasi']) - 1:
            k.garis(X + 12, y, X + Wk - 12, y, 'E5E9EF', 0.5)

    return halaman2_layanan(k, X, Y, Wk, HE, d, s)


def halaman2_layanan(k, X, Y, Wk, HE, d, s):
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


# ======================================================================== logistik BNPB
def logistik_per_prov():
    """Rencana per provinsi: Gudang Padang (per provinsi) + Gudang Jatiasih (provinsi dan kab/kota) dijumlah per provinsi."""
    lg = DATA['logistik']
    pd, ja = lg['padang'], lg['jatiasih']
    urut = ['Papua Pegunungan', 'Papua', 'Papua Barat', 'Papua Barat Daya', 'Papua Tengah']
    out = {pv: dict(tenda=0, matras=0, kasur=0, velbed=0, selimut=0, terpal=0, kit=0, pakaian=0, obat=0) for pv in urut}
    pakaian = {'Celana panjang', 'Pakaian dalam pria', 'Pakaian pria', 'Pakaian wanita', 'Kaos jersey', 'Pakaian anak',
               'Pakaian dalam wanita', 'Pakaian dewasa', 'Kaos BNPB'}
    peta_p = {'Tenda keluarga': 'tenda', 'Matras': 'matras', 'Kasur busa kecil': 'kasur', 'Kasur lipat': 'kasur',
              'Velbed': 'velbed', 'Obat-obatan': 'obat'}
    for nama, _, nilai in pd['barang']:
        kunci = 'pakaian' if nama in pakaian else peta_p.get(nama)
        if kunci:
            for pv, v in zip(pd['prov'], nilai):
                out[pv][kunci] += v
    for pv, _, nilai in ja['baris']:
        for kunci, v in zip(['tenda', 'terpal', 'selimut', 'matras', 'kasur', 'kit'], nilai):
            out[pv][kunci] += v or 0
    peng = {}
    for w in DATA['wilayah']:
        peng[w['prov']] = peng.get(w['prov'], 0) + (w['pengungsi'] or 0)
    return urut, out, peng


def foto_potong(nama, w, h, tanggal=None):
    """Foto masukan (di-gitignore) dipotong ke rasio kotak, disimpan sementara; None bila berkas tak ada di mesin ini."""
    import tempfile
    sumber = SINI.parent / 'masukan' / (tanggal or DATA.get('logistik', {}).get('foto_tanggal', '2026-12-06')) / nama
    if not sumber.exists():
        return None
    im = Image.open(sumber).convert('RGB')
    r = w / h
    W0, H0 = im.size
    if W0 / H0 > r:
        nw = int(H0 * r); im = im.crop(((W0 - nw) // 2, 0, (W0 - nw) // 2 + nw, H0))
    else:
        nh = int(W0 / r); im = im.crop((0, (H0 - nh) // 2, W0, (H0 - nh) // 2 + nh))
    im = im.resize((int(w * 4), int(h * 4)))
    p = Path(tempfile.gettempdir()) / f'foto_{nama}_{int(w)}x{int(h)}.jpg'
    im.save(p, quality=85)
    return p


def halaman3(prs):
    d = DATA
    lg = d['logistik']
    urut, per, peng = logistik_per_prov()
    tot = {kk: sum(per[pv][kk] for pv in urut) for kk in per[urut[0]]}
    n_prov = sum(1 for pv in urut if any(per[pv].values()))
    ds = lg.get('distribusi')
    pr = lg.get('progres')
    if pr:   # 8 Desember: progres per tahap (tiba, menuju Wamena, di Jayapura, di Padang)
        tiba_t = sum(b[3].get('tenda_p', 0) for b in pr['baris'] if b[0] == 'tiba')
        wam_t = sum(b[3].get('tenda_p', 0) for b in pr['baris'] if b[0] == 'wamena')
        s, k = bingkai(prs, 3, 'Logistik', f'Distribusi Bantuan Logistik BNPB per {d["tanggal_panjang"]}',
                       pr.get('sub') or f'[{tiba_t} set tenda] tiba di Provinsi Papua dan [{wam_t} set tenda] menuju Wamena, bantuan lain masih di Jayapura dan Padang',
                       f'Sumber: progres pengiriman logistik BNPB, {pr["jam"]}; usulan distribusi, {lg["tanggal"]}; pengungsi dari Kogabwilhan III' + (' dan Tim BNPB' if d.get('tambah_sumber') else f', {d.get("sumber_tanggal", d["tanggal_panjang"])}'))
    elif ds:
        rc, tb, jl = (sum(b[i] for b in ds['baris']) for i in (1, 2, 3))
        pkk = lg.get('padang_kirim')
        s, k = bingkai(prs, 3, 'Logistik', f'Distribusi Bantuan Logistik BNPB per {d["tanggal_panjang"]}',
                       (f'[Matras, velbed, pakaian, dan obat] sudah didistribusikan ke [{len(pkk["per_kab"])} kabupaten] dan [{tb} set tenda] tiba di Bandara Sentani'
                        if pkk else f'[{tb} dari {rc} set {ds["barang"]}] dari Gudang Jatiasih sudah tiba di Bandara Sentani dan [{jl} set] masih dalam perjalanan'),
                       f'Sumber: laporan distribusi logistik BNPB, {d["tanggal_panjang"]}; usulan distribusi, {lg["tanggal"]}; pengungsi dari Kogabwilhan III, {d.get("sumber_tanggal", d["tanggal_panjang"])}')
    else:
        s, k = bingkai(prs, 3, 'Logistik', f'Rencana Bantuan Logistik BNPB per {d["tanggal_panjang"]}',
                       f'Bantuan dari [2 gudang BNPB] untuk [{n_prov} provinsi] di Tanah Papua mulai diberangkatkan [{len(lg["pengiriman"]["baris"])} penerbangan kargo] lewat Jayapura',
                       f'Sumber: usulan distribusi dan rencana pengiriman logistik BNPB, {lg["tanggal"]}; jumlah pengungsi dari Kogabwilhan III, pembaruan {d.get("sumber_tanggal", d["tanggal_panjang"])}')
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v) in enumerate([(NAVY, 'pengungsi', 'TENDA|set tenda keluarga dan pengungsi', ribu(tot['tenda'])),
                                          (SLATE, 'rumah', f'MATRAS DAN KASUR|lembar, ditambah {ribu(tot["velbed"])} velbed', ribu(tot['matras'] + tot['kasur'])),
                                          (MERAH, 'kesehatan', f'SELIMUT|lembar, ditambah {ribu(tot["terpal"])} terpal', ribu(tot['selimut'])),
                                          (ORANYE, 'lembaga', f'FAMILY KIT|paket, ditambah {ribu(tot["obat"])} paket obat', ribu(tot['kit']))]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, '')

    # ---- kiri: matriks provinsi lawan kelompok barang
    X, Wk, Y = 50, 575, 161
    RH = 15 if (ds or pr) else 17
    HT = 24 + 34 + RH * 5 + 6
    y = kartu(k, X, Y, Wk, HT, 'lucide:package', 'Sebaran rencana bantuan per provinsi')
    kol = [('PROVINSI', None, 110, 'l'), ('PENGUNGSI|JIWA', 'peng', 54, 'c'), ('TENDA|SET', 'tenda', 42, 'c'),
           ('MATRAS|LEMBAR', 'matras', 46, 'c'), ('KASUR|LEMBAR', 'kasur', 46, 'c'), ('VELBED|UNIT', 'velbed', 42, 'c'),
           ('SELIMUT|LEMBAR', 'selimut', 46, 'c'), ('TERPAL|LEMBAR', 'terpal', 44, 'c'), ('FAMILY KIT|PAKET', 'kit', 46, 'c'),
           ('PAKAIAN|POTONG', 'pakaian', 46, 'c'), ('OBAT|PAKET', 'obat', 37, 'c')]
    XT = X + 8
    WT = sum(c[2] for c in kol)
    k.bulat(XT, y + 6, WT, 26, NAVY, radius=3)
    xx = XT
    for t, _, w, _ in kol:
        a = t.split('|')
        k.teks(xx, y + 6, w, 26, [(a[0], 7, PUTIH, True)] + ([BARU, (f'({a[1]})', 6.5, 'DCE3EB', False)] if len(a) > 1 else []),
               rata='c', spasi=0.9)
        xx += w
    y += 34
    rh = RH
    for n, pv in enumerate(urut):
        xx = XT
        k.kotak(XT + kol[0][2], y + 1, kol[1][2], rh - 1, BARIS)   # kolom pengungsi pembanding, latar abu
        for t, kk, w, r in kol:
            if kk is None:
                run = [(pv, 8.5, TEKS, True)]
            else:
                v = peng.get(pv) if kk == 'peng' else per[pv][kk]
                run = [('–', 9, 'A9B4C2', True)] if not v else [(ribu(v), 9, SLATE if kk == 'peng' else NAVY, True)]
            k.teks(xx, y, w, rh, run, rata=r, kiri=6 if r == 'l' else 0, bungkus=False)
            xx += w
        y += rh
        if n < len(urut) - 1:
            k.garis(XT, y, XT + WT, y, 'E5E9EF', 0.5)
    # ---- kiri bawah: jadwal pengiriman (rencana penerbangan kargo, transit gudang JNE Jayapura)
    YJ = Y + HT + 8
    if pr:
        progres_tahap(k, X, YJ, Wk, 452 - YJ, XT, WT, pr, d)
    elif ds and lg.get('padang_kirim'):
        progres_semua(k, X, YJ, Wk, 452 - YJ, XT, WT, ds, lg['padang_kirim'], d)
    elif ds:
        progres_distribusi(k, X, YJ, Wk, 452 - YJ, XT, WT, ds, d)
    else:
        jadwal_kirim(k, X, YJ, Wk, XT, WT, lg['pengiriman'])
    foto_gudang(k, Y, lg)
    return s


def jadwal_kirim(k, X, YJ, Wk, XT, WT, pg):
    y = kartu(k, X, YJ, Wk, 452 - YJ, 'lucide:truck', 'Jadwal pengiriman')
    kolj = [('WAKTU', 70, 'l'), ('PESAWAT', 72, 'l'), ('RUTE', 140, 'l'), ('MUATAN', WT - 282, 'l')]
    k.bulat(XT, y + 5, WT, 18, NAVY, radius=3)
    xx = XT
    for t, w, _ in kolj:
        k.teks(xx, y + 5, w, 18, [(t, 7.5, PUTIH, True)], rata='c', bungkus=False)
        xx += w
    y += 25
    rj = 18
    for n, baris in enumerate(pg['baris']):
        xx = XT
        for (t, w, r), v in zip(kolj, baris):
            k.teks(xx, y, w, rj, [(v, 8, TEKS, t in ('WAKTU', 'PESAWAT'))], kiri=6, bungkus=False)
            xx += w
        y += rj
        k.garis(XT, y, XT + WT, y, 'E5E9EF', 0.5)
    k.teks(XT, y + 4, WT, 26, [(pg['transit'], 7.5, TEKS3), BARU, (pg['minta'], 7.5, ORANYE, True)], jangkar='t', spasi=0.95)


def progres_distribusi(k, X, YJ, Wk, H, XT, WT, ds, d):
    """Progres kiriman tenda pengungsi Gudang Jatiasih per provinsi, dari laporan distribusi Dir PLP."""
    y = kartu(k, X, YJ, Wk, H, 'lucide:truck', 'Progres pengiriman tenda pengungsi', ds['jam'])
    kol = [('PROVINSI', 118, 'l'), ('RENCANA|SET', 62, 'c'), ('TIBA DI SENTANI|SET', 86, 'c'), ('DALAM PERJALANAN|SET', 86, 'c'),
           ('BELUM DIKIRIM|SET', 76, 'c'), ('MASKAPAI', WT - 428, 'c')]
    k.bulat(XT, y + 5, WT, 22, NAVY, radius=3)
    xx = XT
    for t, w, _ in kol:
        a = t.split('|')
        k.teks(xx, y + 5, w, 22, [(a[0], 7, PUTIH, True)] + ([BARU, (f'({a[1]})', 6.5, 'DCE3EB', False)] if len(a) > 1 else []), rata='c', spasi=0.9)
        xx += w
    y += 29
    rh = 13
    for prov, rc, tb, jl, maskapai in ds['baris']:
        sisa = rc - tb - jl
        nilai = [(prov, 8, TEKS, True), (ribu(rc), 8.5, NAVY, True), (ribu(tb), 8.5, '1E7B4A' if tb else TEKS3, True),
                 (ribu(jl), 8.5, ORANYE if jl else TEKS3, True), (ribu(sisa), 8.5, MERAH if sisa else TEKS3, True), (maskapai, 7.5, TEKS, False)]
        xx = XT
        for (t, w, r), run in zip(kol, nilai):
            k.teks(xx, y, w, rh, [run], rata=r, kiri=6 if r == 'l' else 0, bungkus=False)
            xx += w
        y += rh
        k.garis(XT, y, XT + WT, y, 'E5E9EF', 0.5)
    pm = d.get('permohonan') or []
    runs = [(ds['catatan'], 7.5, TEKS3)]
    if pm:
        runs += [BARU, (f'Permohonan baru dari {" dan ".join(p["dari"] + " (" + p["tanggal"][:-5] + ")" for p in pm)}, rinciannya di lampiran.', 7.5, NAVY, True)]
    k.teks(XT, y + 3, WT, YJ + H - y - 5, runs, jangkar='t', spasi=0.95)


def progres_semua(k, X, YJ, Wk, H, XT, WT, ds, pk, d):
    """Progres distribusi per provinsi dari kedua gudang: angka = jumlah yang sudah didistribusikan; pil tanggal = dijadwalkan."""
    y = kartu(k, X, YJ, Wk, H, 'lucide:truck', 'Progres distribusi per provinsi', f'Posisi {pk["jam"]}')
    rb = pk['rencana_berikut']
    kol = [('PROVINSI', None, 118), ('TENDA PENGUNGSI|SET', 'tenda_p', 66), ('MATRAS|LEMBAR', 'matras', 50), ('VELBED|UNIT', 'velbed', 46),
           ('PAKAIAN|POTONG', 'pakaian', 52), ('OBAT|PAKET', 'obat', 44), ('KASUR|LEMBAR', 'kasur', 52), ('TENDA KELUARGA|SET', 'tenda_kel', 70),
           ('MASKER|KOTAK', 'masker', WT - 498)]
    k.bulat(XT, y + 5, WT, 24, NAVY, radius=3)
    xx = XT
    for t, _, w in kol:
        a = t.split('|')
        k.teks(xx, y + 5, w, 24, [(a[0], 6.5, PUTIH, True)] + ([BARU, (f'({a[1]})', 6, 'DCE3EB', False)] if len(a) > 1 else []), rata='c', spasi=0.9)
        xx += w
    y += 31
    rh = 14
    tiba = {b[0]: b[2] for b in ds['baris']}
    urut = ['Papua Pegunungan', 'Papua Tengah', 'Papua Barat', 'Papua Barat Daya', 'Papua']
    z = lambda v: v or 0
    for n, pv in enumerate(urut):
        kirim = [v for v in pk['per_kab'].values() if v['prov'] == pv]
        nanti = [v for v in rb['per_kab'].values() if v['prov'] == pv]
        xx = XT
        for t, kk, w in kol:
            if kk is None:
                k.teks(xx, y, w, rh, [(pv, 8, TEKS, True)], kiri=6, bungkus=False)
            else:
                v = tiba.get(pv) if kk == 'tenda_p' else sum(z(x.get(kk)) for x in kirim)
                jadwal = any(z(x.get(kk)) for x in nanti)
                if v:
                    k.teks(xx, y, w, rh, [(ribu(v), 8.5, '1E7B4A', True)], rata='c', bungkus=False)
                elif jadwal:   # belum didistribusikan, dijadwalkan pada tanggal rencana berikut
                    pw = 48
                    px = xx + (w - pw) / 2
                    k.bulat(px, y + 2, pw, rh - 4, 'FCE9DA', radius=(rh - 4) / 2)
                    k.gambar(ikon_bebas('kalender', ORANYE), px + 4, y + 4, 6, 6)
                    k.teks(px + 10, y + 2, pw - 11, rh - 4, [(rb['tanggal'], 6, ORANYE, True)], rata='c', bungkus=False)
                else:
                    k.teks(xx, y, w, rh, [('–', 8.5, 'A9B4C2', False)], rata='c', bungkus=False)
            xx += w
        y += rh
        if n < len(urut) - 1:
            k.garis(XT, y, XT + WT, y, 'E5E9EF', 0.5)
    jl = sum(b[3] for b in ds['baris'])
    pm = d.get('permohonan') or []
    runs = [(f'Angka hijau sudah didistribusikan. Kasur, tenda keluarga, dan masker Gudang UPT Padang dijadwalkan {rb["tanggal"]}, {jl} set tenda pengungsi masih dalam perjalanan.', 7, TEKS3)]
    if pm:
        runs += [BARU, (f'Permohonan baru dari {" dan ".join(p["dari"] + " (" + p["tanggal"][:-5] + ")" for p in pm)}, rinciannya di lampiran.', 7, NAVY, True)]
    k.teks(XT, y + 3, WT, YJ + H - y - 4, runs, jangkar='t', spasi=0.95)


TAHAP = [('tiba', '1E7B4A', 'Tiba di tujuan'), ('wamena', '1F6FB2', 'Menuju Wamena'), ('jpr', '7A3E9D', 'Di Jayapura'),
         ('padang', ORANYE, 'Menunggu dijemput di Padang')]


def progres_tahap(k, X, YJ, Wk, H, XT, WT, pr, d):
    """Progres pengiriman per provinsi dan barang; warna angka menurut tahap, sel campuran ditulis a + b (8 Desember)."""
    y = kartu(k, X, YJ, Wk, H, 'lucide:truck', 'Progres pengiriman per provinsi')
    # keterangan warna tahap di kanan kepala kartu
    ada = [x for x in TAHAP if any(b[0] == x[0] for b in pr['baris'])]   # tahap tanpa kiriman tidak masuk legenda
    lebar = [12 + len(pr.get('label', {}).get(kd, t)) * 3.7 for kd, _, t in ada]
    lx = X + Wk - 10 - sum(lebar) - 10 * (len(ada) - 1)
    for (kd, w, t), li in zip(ada, lebar):
        t = pr.get('label', {}).get(kd, t)
        k.kotak(lx, YJ + 8.5, 7, 7, w, bentuk=MSO_SHAPE.OVAL)
        k.teks(lx + 10, YJ, li, 24, [(t, 7, TEKS, True)], bungkus=False)
        lx += li + 10
    kol = [('PROVINSI', None, 88), ('TENDA PENGUNGSI|SET', 'tenda_p', 52), ('MATRAS|LEMBAR', 'matras', 56), ('KASUR|LEMBAR', 'kasur', 62),
           ('VELBED|UNIT', 'velbed', 40), ('PAKAIAN|POTONG', 'pakaian', 46), ('HANDUK|POTONG', 'handuk', 40), ('KELAMBU|POTONG', 'kelambu', 40),
           ('OBAT|PAKET', 'obat', 36), ('PEMBALUT|PAK', 'pembalut', 50), ('SUSU BUBUK|PAK', 'susu', WT - 510)]
    k.bulat(XT, y + 5, WT, 24, NAVY, radius=3)
    xx = XT
    for t, _, w in kol:
        a = t.split('|')
        k.teks(xx, y + 5, w, 24, [(a[0], 6.5, PUTIH, True)] + ([BARU, (f'({a[1]})', 6, 'DCE3EB', False)] if len(a) > 1 else []), rata='c', spasi=0.9)
        xx += w
    y += 31
    rh = 13
    urut = ['Papua Pegunungan', 'Papua Tengah', 'Papua Barat', 'Papua Barat Daya', 'Papua']
    warna = {kd: w for kd, w, _ in TAHAP}
    for n, pv in enumerate(urut):
        xx = XT
        for t, kk, w in kol:
            if kk is None:
                k.teks(xx, y, w, rh, [(pv, 8, TEKS, True)], kiri=6, bungkus=False)
            else:
                bag = [(kd, sum(b[3].get(kk, 0) for b in pr['baris'] if b[2] == pv and b[0] == kd)) for kd, _, _ in TAHAP]
                bag = [(kd, v) for kd, v in bag if v]
                if bag:
                    run = []
                    for m, (kd, v) in enumerate(bag):
                        if m:
                            run.append((' + ', 7.5, TEKS3, False))
                        run.append((ribu(v), 8 if len(bag) == 1 else 7.5, warna[kd], True))
                    k.teks(xx, y, w, rh, run, rata='c', bungkus=False)
                else:
                    k.teks(xx, y, w, rh, [('–', 8.5, 'A9B4C2', False)], rata='c', bungkus=False)
            xx += w
        y += rh
        if n < len(urut) - 1:
            k.garis(XT, y, XT + WT, y, 'E5E9EF', 0.5)
    y += 3
    pm = d.get('permohonan_hari') or d.get('permohonan_baru') or d.get('permohonan') or []
    runs = [(pr['belum'], 7, TEKS3)]
    if pm:
        runs += [BARU, (f'Permohonan baru dari {", ".join(p["dari"] for p in pm[:-1])}, dan {pm[-1]["dari"]}, rinciannya di lampiran.', 7, NAVY, True)]
    k.teks(XT, y, WT, YJ + H - y - 3, runs, jangkar='t', spasi=0.95)


def foto_gudang(k, Y, lg):
    # ---- kanan: foto penyiapan bantuan di gudang BNPB
    XF, WF = 633, 276
    y = kartu(k, XF, Y, WF, 452 - Y, 'lucide:package', lg.get('foto_judul', 'Penyiapan bantuan di gudang BNPB'), lg.get('foto_meta', ''))
    fw = WF - 16
    fh = fw * 9 / 16
    besar = foto_potong(lg['foto'][0], fw, fh)
    if besar:
        k.gambar(besar, XF + 8, y + 8, fw, fh)
    sw = (fw - 6) / 2
    sh = 452 - 8 - (y + 8 + fh + 6)
    for i, nm in enumerate(lg['foto'][1:3]):
        f = foto_potong(nm, sw, sh)
        if f:
            k.gambar(f, XF + 8 + i * (sw + 6), y + 8 + fh + 6, sw, sh)


def lampiran_logistik(prs, no):
    d = DATA
    lg = d['logistik']
    pd, ja = lg['padang'], lg['jatiasih']
    s, k = bingkai(prs, no, 'Lampiran', 'Lampiran: Rincian Rencana Distribusi Logistik BNPB',
                   f'Rincian per provinsi dari [{pd["nama"]}] dan per kabupaten/kota dari [{ja["nama"]}]',
                   f'Sumber: usulan distribusi logistik BNPB kepada Kepala BNPB, {lg["tanggal"]}')
    Y0, BAWAH = 114, 494
    # ---- kiri: kartu Gudang Padang, barang lawan provinsi
    kol = [('BARANG', 128)] + [(pv.upper().replace('PAPUA ', 'PAPUA|', 1) if pv != 'Papua' else 'PAPUA', 50) for pv in pd['prov']] + [('JUMLAH', 48)]
    WT = sum(w for _, w in kol)
    X = 58
    y = kartu(k, X - 8, Y0, WT + 16, BAWAH - Y0, 'lucide:package', pd['nama'], pd['angkut'][0].upper() + pd['angkut'][1:])
    yh = y + 6
    k.bulat(X, yh, WT, 26, NAVY, radius=3)
    xx = X
    for t, w in kol:
        a = t.split('|')
        k.teks(xx, yh, w, 26, [(a[0], 6.5, PUTIH, True)] + ([BARU, (a[1], 6.5, PUTIH, True)] if len(a) > 1 else []), rata='c', spasi=0.9)
        xx += w
    y = yh + 28
    rh = (BAWAH - 18 - y) / len(pd['barang'])
    k.kotak(X + WT - kol[-1][1], y - 2, kol[-1][1], rh * len(pd['barang']) + 2, 'EEF4FB')   # kolom jumlah berlatar biru muda
    for n, (nama, sat, nilai) in enumerate(pd['barang']):
        xx = X
        k.teks(xx, y, kol[0][1], rh, [(nama, 7.5, TEKS), (f' ({sat})', 7, TEKS3)], kiri=6, bungkus=False)
        xx += kol[0][1]
        for j, (v, (_, w)) in enumerate(zip(nilai + [sum(nilai)], kol[1:])):
            akhir = j == len(nilai)
            k.teks(xx, y, w, rh, [(ribu(v), 7.5, NAVY if akhir else TEKS, akhir)] if v else [('–', 7.5, 'A9B4C2', False)], rata='c', bungkus=False)
            xx += w
        y += rh
        if n < len(pd['barang']) - 1:
            k.garis(X, y, X + WT, y, 'E5E9EF', 0.5)
    k.teks(X, BAWAH - 16, WT, 12, [('Kolom jumlah dihitung dari rincian per provinsi.', 7, TEKS3)], bungkus=False)

    # ---- kanan: kartu Gudang Jatiasih, penerima lawan barang, dikelompokkan per provinsi
    XK = X - 8 + WT + 16 + 8
    WK = 910 - XK
    X = XK + 8
    kol2 = [('PENERIMA', WK - 16 - 47 * len(ja['kolom']))] + [(f'{a}|{b}', 47) for a, b in ja['kolom']]
    WT2 = sum(w for _, w in kol2)
    y = kartu(k, XK, Y0, WK, BAWAH - Y0, 'lucide:package', ja['nama'], ja['angkut'][0].upper() + ja['angkut'][1:])
    k.bulat(X, yh, WT2, 26, NAVY, radius=3)
    xx = X
    for t, w in kol2:
        a = t.split('|')
        k.teks(xx, yh, w, 26, [(a[0], 6.5, PUTIH, True)] + ([BARU, (f'({a[1]})', 6, 'DCE3EB', False)] if len(a) > 1 else []), rata='c', spasi=0.9)
        xx += w
    y = yh + 28
    prov = list(dict.fromkeys(r[0] for r in ja['baris']))
    HB = 14
    rh = (BAWAH - 18 - y - HB * len(prov)) / len(ja['baris'])
    for pv in prov:
        pita_prov(k, X, y, WT2, HB, pv)
        rws = [r for r in ja['baris'] if r[0] == pv]
        xx = X + kol2[0][1]
        for j, (_, w) in enumerate(kol2[1:]):   # total provinsi di pita, tebal (pemilik 7 Desember)
            tot = sum(r[2][j] or 0 for r in rws)
            k.teks(xx, y, w, HB, [(ribu(tot), 7.5, NAVY, True)] if tot else [('–', 7.5, 'A9B4C2', False)], rata='c', bungkus=False)
            xx += w
        y += HB
        for n, (_, pen, nilai) in enumerate(rws):
            xx = X
            k.teks(xx, y, kol2[0][1], rh, [(pen, 7.5, TEKS3 if pen == 'Tingkat provinsi' else TEKS)], kiri=10, bungkus=False)
            xx += kol2[0][1]
            for v, (_, w) in zip(nilai, kol2[1:]):
                k.teks(xx, y, w, rh, [(ribu(v), 7.5, TEKS)] if v else [('–', 7.5, 'A9B4C2', False)], rata='c', bungkus=False)
                xx += w
            y += rh
            if n < len(rws) - 1:
                k.garis(X + 8, y, X + WT2, y, 'E5E9EF', 0.4)
    k.teks(X, BAWAH - 16, WT2, 12, [('–', 8, 'A9B4C2', True), (' tidak dialokasikan', 7, TEKS3)], bungkus=False)
    return s


def N_PERMOHONAN():
    return 1 + bool(DATA.get('permohonan_baru')) + bool(DATA.get('permohonan_hari'))


def lampiran_permohonan(prs, no):
    """Surat permohonan bantuan dari daerah: satu kartu per surat, tabel kebutuhan, jumlah, satuan per kelompok."""
    pm = DATA['permohonan']
    n = sum(len(b) for p in pm for _, b in p['kelompok'])
    s, k = bingkai(prs, no, 'Lampiran', 'Lampiran: Permohonan Bantuan dari Daerah' + (f' (1 dari {N_PERMOHONAN()})' if N_PERMOHONAN() > 1 else ''),
                   f'[{len(pm)} surat permohonan] memuat [{n} jenis kebutuhan] untuk pengungsi di Nabire dan untuk kesiapsiagaan di Kabupaten Intan Jaya',
                   'Sumber: surat permohonan ' + ' dan '.join(f'{p["dari"]}, {p["tanggal"]}' for p in pm))
    # empat kolom: surat pertama dibagi tiga kolom menurut kelompok, surat kedua satu kolom (pemilik 7 Desember: bagusin)
    kel1 = pm[0]['kelompok']
    kolom = [(pm[0], kel1[:1]), (pm[0], kel1[1:3]), (pm[0], kel1[3:]), (pm[1], pm[1]['kelompok'])]
    Y0, BAWAH, HB, J = 114, 494, 14, 8
    W2 = 226   # kolom surat kedua lebih lebar supaya nama lembaga dan tanggal muat satu baris di kepala kartu
    W = (860 - 2 * J - 40 - W2) / 3
    lebar_kol = [W, W, W, W2]
    # kartu per surat
    xk = [50, 50 + 3 * W + 2 * J + 16 + 8]
    for p, x, w in ((pm[0], xk[0], 3 * W + 2 * J + 16), (pm[1], xk[1], W2 + 16)):
        y = kartu(k, x, Y0, w, BAWAH - Y0, 'lembaga', p['dari'], p['tanggal'])
        for j, t in enumerate([f'Kepada {p["kepada"]}', f'Nomor {p["nomor"]}', f'Untuk {p["untuk"]}']):
            k.teks(x + 8, y + 4 + j * 10.5, w - 16, 10.5, [(t, 7.5, TEKS3)], bungkus=False)
    yh = Y0 + 24 + 4 + 34
    tinggi = max(sum(len(b) for _, b in kl) for _, kl in kolom)
    pita_maks = max(len(kl) for _, kl in kolom)
    rh = min(15, (BAWAH - 6 - (yh + 24) - HB * pita_maks) / tinggi)
    xs = [xk[0] + 8, xk[0] + 8 + W + J, xk[0] + 8 + 2 * (W + J), xk[1] + 8]
    for i, (p, kl) in enumerate(kolom):
        x = xs[i]
        W = lebar_kol[i]
        kol = [('KEBUTUHAN', W - 88), ('JUMLAH', 44), ('SATUAN', 44)]
        k.bulat(x, yh, W, 20, NAVY, radius=3)
        xx = x
        for t, w in kol:
            k.teks(xx, yh, w, 20, [(t, 7, PUTIH, True)], rata='c', bungkus=False)
            xx += w
        y = yh + 24
        for nama_kel, barang in kl:
            pita_prov(k, x, y, W, HB, nama_kel)
            k.teks(x, y, W - 8, HB, [(f'{len(barang)} jenis', 7, NAVY, True)], rata='r', bungkus=False)
            y += HB
            for m, (nama, jml, sat) in enumerate(barang):
                k.teks(x, y, kol[0][1], rh, [(nama, 7.5, TEKS)], kiri=8, bungkus=False)
                k.teks(x + kol[0][1], y, kol[1][1], rh, [(ribu(jml), 7.5, TEKS)], rata='c', bungkus=False)
                k.teks(x + kol[0][1] + kol[1][1], y, kol[2][1], rh, [(sat, 7.5, TEKS3)], rata='c', bungkus=False)
                y += rh
                if m < len(barang) - 1:
                    k.garis(x + 6, y, x + W, y, 'E5E9EF', 0.4)
    return s


def lampiran_permohonan_baru(prs, no):
    """Permohonan 8 Desember: Gubernur Papua Barat Daya (DSP dan RAB Pos Komando), Bupati Jayawijaya, pesan BPBD Papua Barat Daya."""
    pa, pb, pc = DATA['permohonan_baru']
    total = sum(v for _, v in pa['rab'])
    s, k = bingkai(prs, no, 'Lampiran', f'Lampiran: Permohonan Bantuan dari Daerah (2 dari {N_PERMOHONAN()})',
                   f'[Papua Barat Daya] meminta [Dana Siap Pakai Rp{total // 1_000_000_000} miliar] dan [Jayawijaya] meminta [{len(pb["daftar"])} jenis bantuan] untuk pengungsi',
                   f'Sumber: surat {pa["dari"]}, {pa["tanggal"]}; surat {pb["dari"]}, {pb["tanggal"]}; ' + ('pesan' if pc['nomor'].startswith('pesan') else 'surat') + f' {pc["dari"]}, {pc["tanggal"]}')
    Y0, BAWAH = 114, 494

    def info(x, y, w, p, baris):
        for j, t in enumerate(baris):
            k.teks(x + 8, y + 4 + j * 10.5, w - 16, 10.5, [(t, 7.5, TEKS3)], bungkus=False)
        return y + 4 + len(baris) * 10.5 + 4

    def kepala(x, y, w, kol):
        k.bulat(x, y, w, 20, NAVY, radius=3)
        xx = x
        for t, ww in kol:
            k.teks(xx, y, ww, 20, [(t, 7, PUTIH, True)], rata='c', bungkus=False)
            xx += ww
        return y + 22

    # ---- kartu A: Gubernur Papua Barat Daya
    XA, WA = 50, 430
    y = kartu(k, XA, Y0, WA, BAWAH - Y0, 'lembaga', pa['dari'], pa['tanggal'])
    y = info(XA, y, WA, pa, [f'Kepada {pa["kepada"]}', f'Nomor {pa["nomor"]}', f'Untuk {pa["untuk"]}'])
    x, w = XA + 8, WA - 16
    pita_prov(k, x, y, w, 15, pa['rab_judul'])
    k.teks(x, y, w - 8, 15, [('mengacu pada RAB Pos Komando', 7, NAVY, True)], rata='r', bungkus=False)
    y += 18
    kol = [('BIDANG', w - 150), ('PORSI', 50), ('JUMLAH (RP)', 100)]
    y = kepala(x, y, w, kol)
    HL = 30   # tinggi baris bantuan lain
    rh = (BAWAH - 6 - y - 25 - 22 - HL * len(pa['lain'])) / len(pa['rab'])
    for m, (nama, v) in enumerate(pa['rab']):
        k.teks(x, y, kol[0][1], rh, [(nama, 7.5, TEKS)], kiri=8, bungkus=False)
        k.teks(x + kol[0][1], y, 50, rh, [(f'{v / total * 100:.1f}%'.replace('.', ','), 7.5, TEKS)], rata='c', bungkus=False)
        k.teks(x + kol[0][1] + 50, y, 100, rh, [(ribu(v), 7.5, TEKS)], rata='c', bungkus=False)
        y += rh
        k.garis(x + 6, y, x + w, y, 'E5E9EF', 0.4)
    pita_prov(k, x, y + 1, w, 16, 'Jumlah')
    k.teks(x + kol[0][1], y + 1, 50, 16, [('100%', 8, NAVY, True)], rata='c', bungkus=False)
    k.teks(x + kol[0][1] + 50, y + 1, 100, 16, [(ribu(total), 8, NAVY, True)], rata='c', bungkus=False)
    y += 25
    kol = [('BANTUAN LAIN', 110), ('RINCIAN', w - 110)]
    y = kepala(x, y, w, kol)
    sisa = HL
    for m, (nama, isi) in enumerate(pa['lain']):
        k.teks(x, y, 110, sisa, [(nama, 7.5, TEKS, True)], kiri=8, spasi=0.95)
        k.teks(x + 110, y, w - 116, sisa, [(isi, 7.5, TEKS)], kiri=6, spasi=0.95)
        y += sisa
        if m < len(pa['lain']) - 1:
            k.garis(x + 6, y, x + w, y, 'E5E9EF', 0.4)

    # ---- kartu B: Bupati Jayawijaya
    XB, WB = 488, 422
    HB = 252
    y = kartu(k, XB, Y0, WB, HB, 'lembaga', pb['dari'], pb['tanggal'])
    y = info(XB, y, WB, pb, [f'Kepada {pb["kepada"]}', f'Nomor {pb["nomor"]}', f'Untuk {pb["untuk"]}'])
    x, w = XB + 8, WB - 16
    kol = [('NO', 30), ('KEBUTUHAN', w - 30)]
    y = kepala(x, y, w, kol)
    rh = (Y0 + HB - 6 - 18 - y) / len(pb['daftar'])
    for m, nama in enumerate(pb['daftar']):
        k.teks(x, y, 30, rh, [(str(m + 1), 7.5, TEKS3)], rata='c', bungkus=False)
        k.teks(x + 30, y, w - 30, rh, [(nama, 7.5, TEKS)], kiri=8, bungkus=False)
        y += rh
        k.garis(x + 6, y, x + w, y, 'E5E9EF', 0.4)
    pita_prov(k, x, y + 1, w, 15, pb['tambahan'])
    k.teks(x, y + 1, w - 8, 15, [('surat tidak menyebut jumlah per barang', 7, NAVY, True)], rata='r', bungkus=False)

    # ---- kartu C: pesan BPBD Papua Barat Daya
    YC = Y0 + HB + 8
    y = kartu(k, XB, YC, WB, BAWAH - YC, 'lucide:truck', pc['dari'], pc['tanggal'])
    y = info(XB, y, WB, pc, [f'Kepada {pc["kepada"]} lewat {pc["nomor"]}' if pc['nomor'].startswith('pesan') else f'Kepada {pc["kepada"]}, nomor {pc["nomor"]}', f'Untuk {pc["untuk"]}'])
    baris = [('Kebutuhan', pc['daftar'][0]), ('Alasan', pc['alasan']), ('Tindak lanjut', pc['tindak'])]
    hb = (BAWAH - 6 - y) / len(baris)
    for m, (lab, isi) in enumerate(baris):
        k.teks(XB + 8, y, 90, hb, [(lab, 7.5, TEKS, True)], kiri=8, spasi=0.95)
        k.teks(XB + 98, y, WB - 108, hb, [(isi, 7.5, NAVY if m == 0 else TEKS, m == 0)], spasi=0.95)
        y += hb
        if m < len(baris) - 1:
            k.garis(XB + 14, y, XB + WB - 8, y, 'E5E9EF', 0.4)
    return s


def lampiran_permohonan_hari(prs, no):
    """Permohonan 9 Desember: Bupati Pegunungan Bintang, kaji cepat Tim BNPB di Jayapura, usulan BPBD Papua Barat Daya."""
    pa, pb, pc = DATA['permohonan_hari']
    nj = sum(len(b) for nm, b in pa['kelompok'] if nm != 'Dana dan permakanan')
    s, k = bingkai(prs, no, 'Lampiran', f'Lampiran: Permohonan Bantuan dari Daerah ({N_PERMOHONAN()} dari {N_PERMOHONAN()})',
                   DATA.get('permohonan_sub') or f'[Pegunungan Bintang] meminta [Dana Siap Pakai] dan [{nj} jenis bantuan] untuk [776 pengungsi] di Oksibil',
                   DATA.get('permohonan_sumber') or f'Sumber: surat {pa["dari"]}, {pa["tanggal"]}; kaji cepat Tim BNPB dan pesan {pc["dari"]}, {pc["tanggal"]}')
    Y0, BAWAH = 114, 494

    def info(x, y, baris):
        for j, t in enumerate(baris):
            k.teks(x + 8, y + 4 + j * 10.5, 400, 10.5, [(t, 7.5, TEKS3)], bungkus=False)
        return y + 4 + len(baris) * 10.5 + 4

    def kepala(x, y, w, kol):
        k.bulat(x, y, w, 20, NAVY, radius=3)
        xx = x
        for t, ww in kol:
            k.teks(xx, y, ww, 20, [(t, 7, PUTIH, True)], rata='c', bungkus=False)
            xx += ww
        return y + 22

    # ---- kartu A: Bupati Pegunungan Bintang, kebutuhan per kelompok dalam dua kolom
    XA, WA = 50, 430
    y = kartu(k, XA, Y0, WA, BAWAH - Y0, 'lembaga', pa['dari'], pa['tanggal'])
    y = info(XA, y, [f'Kepada {pa["kepada"]}', f'Nomor {pa["nomor"]}', f'Untuk {pa["untuk"]}'])
    kel = pa['kelompok']
    dana = kel[0]
    x, w = XA + 8, WA - 16
    y = kepala(x, y, w, [('NO', 30), ('KEBUTUHAN', w - 30)])
    HB = 15
    pita_prov(k, x, y, w, HB, dana[0]); y += HB
    for m, nama in enumerate(dana[1]):
        k.teks(x, y, 30, 15, [(str(m + 1), 7.5, TEKS3)], rata='c', bungkus=False)
        k.teks(x + 30, y, w - 30, 15, [(nama, 7.5, NAVY, True)], kiri=8, bungkus=False)
        y += 15
        k.garis(x + 6, y, x + w, y, 'E5E9EF', 0.4)
    y += 6
    wc = (w - 8) / 2
    tinggi = max(len(b) for _, b in kel[1:])
    rh = (BAWAH - 8 - (y + 22 + HB)) / tinggi
    no = len(dana[1])
    for c, (nm, barang) in enumerate(kel[1:]):
        xc = x + c * (wc + 8)
        yy = kepala(xc, y, wc, [('NO', 30), (nm.upper(), wc - 30)])
        pita_prov(k, xc, yy, wc, HB, f'{len(barang)} jenis')
        yy += HB
        for nama in barang:
            no += 1
            k.teks(xc, yy, 30, rh, [(str(no), 7.5, TEKS3)], rata='c', bungkus=False)
            k.teks(xc + 30, yy, wc - 30, rh, [(nama, 7.5, TEKS)], kiri=8, bungkus=False)
            yy += rh
            k.garis(xc + 6, yy, xc + wc, yy, 'E5E9EF', 0.4)

    # ---- kartu B: kaji cepat Tim BNPB di Jayapura
    XB, WB = 488, 422
    HKB = 236
    jml = isinstance(pb['daftar'][0], list)   # surat berjumlah (Gubernur Papua, 11 Desember): kolom jumlah di kanan
    y = kartu(k, XB, Y0, WB, HKB, 'lembaga' if jml else 'lucide:clipboard-check', pb['dari'], pb['tanggal'])
    y = info(XB, y, [f'Kepada {pb["kepada"]}, nomor {pb["nomor"]}' if jml else f'Kepada {pb["kepada"]} lewat {pb["nomor"]}', f'Untuk {pb["untuk"]}'])
    x, w = XB + 8, WB - 16
    WJ = 110 if jml else 0
    y = kepala(x, y, w, [('NO', 30), ('KEBUTUHAN', w - 30 - WJ), ('JUMLAH', WJ)] if jml else [('NO', 30), ('KEBUTUHAN MENDESAK', w - 30)])
    HC = 30
    rh = (Y0 + HKB - 6 - HC - 2 - y) / len(pb['daftar'])
    for m, nama in enumerate(pb['daftar']):
        k.teks(x, y, 30, rh, [(str(m + 1), 7.5, TEKS3)], rata='c', bungkus=False)
        if jml:
            nama, n = nama
            k.teks(x + w - WJ, y, WJ, rh, [(n, 7.5, TEKS)], rata='c', bungkus=False)
        k.teks(x + 30, y, w - 30 - WJ, rh, [(nama, 7.5, TEKS)], kiri=8, bungkus=False)
        y += rh
        k.garis(x + 6, y, x + w, y, 'E5E9EF', 0.4)
    k.bulat(x, y + 2, w, HC, 'EEF3F9', radius=3)
    k.teks(x + 8, y + 2, w - 16, HC, [(pb['catatan'], 7.5, NAVY)], spasi=0.95)

    # ---- kartu C: usulan BPBD Papua Barat Daya
    YC = Y0 + HKB + 8
    y = kartu(k, XB, YC, WB, BAWAH - YC, pc.get('ikon', 'lucide:truck'), pc['dari'], pc['tanggal'])
    y = info(XB, y, [f'Kepada {pc["kepada"]} lewat {pc["nomor"]}', f'{pc.get("awal", "Tentang")} {pc["untuk"]}'])
    baris = pc.get('baris') or [('Usulan', pc['usul']), ('Alasan', pc['alasan']), ('Tindak lanjut', pc['tindak'])]
    hb = (BAWAH - 6 - y) / len(baris)
    for m, (lab, isi) in enumerate(baris):
        k.teks(XB + 8, y, 90, hb, [(lab, 7.5, TEKS, True)], kiri=8, spasi=0.95)
        k.teks(XB + 98, y, WB - 108, hb, [(isi, 7.5, NAVY if m == 0 else TEKS, m == 0)], spasi=0.95)
        y += hb
        if m < len(baris) - 1:
            k.garis(XB + 14, y, XB + WB - 8, y, 'E5E9EF', 0.4)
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
                        'b': bg, 'r4': r4, 'r2': r2, 'ket': ket[:1].upper() + ket[1:], 'kej': kej, 'pen': r.get('penanganan', '')})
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
    # jumlah pengungsi di lampiran wajib sama dengan halaman 1 (9 dan 10 Desember Jayapura terhitung dua kali)
    l, h = sum(b['pg'] or 0 for b in out), sum(w['pengungsi'] or 0 for w in d['wilayah'])
    assert l == h, f'pengungsi lampiran {l} tidak sama dengan halaman 1 {h}, lengkapi rinci.per_kab'
    return out


def lampiran_semua(prs, hal_awal):
    """Tabel data lengkap per provinsi, dipecah ke beberapa halaman tanpa memotong satu provinsi."""
    d = DATA
    rows = baris_lampiran()
    prov_urut = list(dict.fromkeys(b['prov'] for b in rows))
    HB, HK, Y0, BAWAH = 17, 30, 113, 494
    blok = [(pv, [b for b in rows if b['prov'] == pv]) for pv in prov_urut]
    nihil = list(d.get('nihil_ket', {}).items())
    halaman, cur, tinggi = [], [], HK
    for pv, bs in blok:
        t = HB + sum(b['h'] for b in bs) + (len(nihil) * (HB + 18) if pv == prov_urut[-1] else 0)   # wilayah nihil menempel di halaman terakhir
        if cur and tinggi + t > BAWAH - Y0 - 16:
            halaman.append(cur); cur, tinggi = [], HK
        cur.append((pv, bs)); tinggi += t
    halaman.append(cur)
    n_hal = len(halaman)
    for ih, isi in enumerate(halaman):
        # rentangkan baris supaya tabel mengisi halaman (pemilik 7 Desember: bagusin), paling banyak 1,4 kali
        terpakai = HK + sum(HB + sum(b['h'] for b in bs) for _, bs in isi) + (sum(HB + 18 for _ in nihil) if ih == n_hal - 1 else 0)
        fak = min(1.4, max(1.0, (BAWAH - Y0 - 22 - (terpakai - sum(b['h'] for _, bs in isi for b in bs))) / sum(b['h'] for _, bs in isi for b in bs)))
        for _, bs in isi:
            for b in bs:
                b['h'] = b.get('h0', b['h']) * fak
        nama = [pv for pv, _ in isi] + ([nm for nm, _ in nihil] if ih == n_hal - 1 and len(isi) < 3 else [])
        daftar = nama[0] if len(nama) == 1 else ', '.join(nama[:-1]) + (',' if len(nama) > 2 else '') + ' dan ' + nama[-1]
        s, k = bingkai(prs, hal_awal + ih, 'Lampiran', f'Lampiran: Data Lengkap Dampak per Provinsi ({ih + 1} dari {n_hal})',
                       f'Rincian korban, pengungsian, kerusakan, {"" if len(nama) > 2 else "kejadian utama, "}dan penanganan di [{daftar}]',
                       f'Sumber: Kogabwilhan III, ' + ('' if d.get('sumber_ringkas') else 'pembaruan ') + f'{d.get("sumber_tanggal", d["tanggal_panjang"])} pukul {d["jam_update"]}{("; " + d["tambah_sumber"]) if d.get("tambah_sumber") else ""}; ' + ('SK status darurat' if d.get('sumber_ringkas') else 'SK status darurat provinsi dan kabupaten'))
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
            for kk, w, rt, _, _ in KOL_LAMP:   # total provinsi di pita, tebal (pemilik 7 Desember); kolom gabungan dihitung sekali per kelompok
                if rt != 'c':
                    continue
                isi_v = [b[kk] for b in bs if b[kk] is not None and (b['awal'] or kk not in GABUNG_KOL)]
                run = [(ribu(sum(isi_v)), 8.5, NAVY, True)] if isi_v else [('–', 8.5, 'A9B4C2', True)]
                k.teks(xs[kk], y, w, HB, run, rata='c', bungkus=False)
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
                        k.teks(X + PAD_L + 15, y, w - PAD_L - 15, h, [(v, 8, TEKS)], spasi=0.95)
                    elif rt == 'c':
                        run = [('–', 8.5, 'A9B4C2', False)] if v is None else [(ribu(v), 8.5, TEKS, False)]
                        k.teks(xs[kk], y, w, tinggi_sel, run, rata='c', bungkus=False)
                    else:
                        run = [('–', 8.5, 'A9B4C2', False)] if not v else [(v, 7.5, TEKS)]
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
        assert y + 15 <= 500, f'lampiran 1 halaman {ih + 1} melewati batas bawah ({y:.0f})'
        k.teks(X, y + 3, WT, 12, [('–', 8, 'A9B4C2', True), (' tanpa angka dari Kogabwilhan III. Sel korban, kejadian, dan penanganan yang menurun dua baris dilaporkan sumber sebagai gabungan dua kab/kota.', 7, TEKS3)],
               bungkus=False)
    return hal_awal + n_hal


def cek_kepala_tengah(prs):
    """Pemilik berulang kali (5 Desember 2026): kepala tabel SELALU rata tengah. Gagal keras bila ada kepala tabel tidak di tengah."""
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
    halaman3(prs)
    lampiran_logistik(prs, lampiran_semua(prs, 4))
    if DATA.get('permohonan'):
        lampiran_permohonan(prs, len(prs.slides) + 1)
    if DATA.get('permohonan_baru'):
        lampiran_permohonan_baru(prs, len(prs.slides) + 1)
    if DATA.get('permohonan_hari'):
        lampiran_permohonan_hari(prs, len(prs.slides) + 1)
    keluar = SINI / TANGGAL / REVISI
    keluar.mkdir(parents=True, exist_ok=True)
    p = keluar / f'Laporan Penanganan Bencana Sosial Tanah Papua {DATA["kode"]}.pptx'
    prs.core_properties.title = p.stem; prs.core_properties.author = 'BNPB'
    cek_kepala_tengah(prs)
    prs.save(p)
    print(p)


if __name__ == '__main__':
    main()
