"""Laporan Penanganan Bencana Sosial Kabupaten Mimika (desk bencana non alam Papua), dua halaman.

Arahan Direktur di grup WA, 5 Des 2026: pelaporannya sama seperti karhutla, data digabung dan dilaporkan harian, data utama dari
Pusdalops. Bentuk halaman mengikuti Laporan Penanganan Pengendalian Karhutla (peta situasi + kartu angka, lalu penanganan per
tanggal), dibangun baru di sini. Angka hari ini ada di DATA; hari berikutnya cukup memperbarui DATA lalu menjalankan ulang.

    py -3.14 data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/buat_deck.py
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

# ======================================================================== data hari ini (sumber: BPBD Kab. Mimika lewat Pusdalops)
DATA = {
    'kode': '051226',
    'cutoff': '4 Des 2026',
    'tanggal_panjang': '4 Desember 2026',
    'sumber1': 'Sumber: BPBD Kabupaten Mimika melalui Pusdalops BNPB, 4 Des 2026; batas distrik BIG',
    'sumber2': 'Sumber: BPBD Kabupaten Mimika melalui Pusdalops BNPB, 4 Des 2026; Keputusan Gubernur Papua Tengah 100.3.3.1/315 Tahun 2026',
    'distrik': {'Wania': 'Kel. Kadun Jaya', 'Mimika Baru': 'Kel. Timika Jaya'},
    'panggilan': [('09.30', 'Kilo 10 Lokalisasi dan Jl. Poros Mapurujaya (Jl. Yos Sudarso Km 10)'),
                  ('14.30', 'Jl. Cenderawasih, SP 2, samping Perumahan Pemda'),
                  ('22.20', 'Jl. Perjuangan, Timika Indah')],
    'tanggal_panggilan': 'Rabu, 2 Desember 2026',
    # (indikator, nilai atau None = dalam pendataan, keterangan)
    'pendataan': [('Meninggal dunia (jiwa)', None, ''), ('Luka-luka (jiwa)', None, ''), ('Hilang (jiwa)', None, ''),
                  ('Mengungsi (jiwa)', None, ''), ('Titik pengungsian (titik)', None, ''),
                  ('Rumah terbakar (unit)', 9, ''), ('Ruko terbakar (unit)', 5, ''),
                  ('Sepeda motor terbakar (unit)', 7, 'sepeda motor terbakar di Jl. Cenderawasih belum masuk hitungan karena situasi di lokasi riuh'),
                  ('Mobil terbakar (unit)', 4, ''), ('Mobil dirusak massa (unit)', 11, '')],
    'kebutuhan': [('Bahan makanan dan air bersih', 'Jiwa mengungsi dan hari layanan'),
                  ('Selimut dan alas tidur', 'Jiwa mengungsi'),
                  ('Pakaian layak pakai', 'Jiwa mengungsi'),
                  ('Obat-obatan dan layanan kesehatan', 'Korban luka dan jiwa mengungsi'),
                  ('Kebutuhan bayi dan balita', 'Jumlah bayi dan balita'),
                  ('Kebutuhan ibu hamil dan lansia', 'Jumlah ibu hamil dan lansia'),
                  ('Tenda atau tempat pengungsian', 'KK mengungsi per titik'),
                  ('Perlengkapan sanitasi dan kebersihan', 'Jiwa per titik pengungsian')],
    'ikon_kebutuhan': ['lucide:utensils', 'lucide:bed-double', 'baju', 'kesehatan', 'bayi', 'lucide:hand-heart', 'deck:tenda', 'lucide:droplet'],
    'upaya': [('lembaga', 'BPBD Kab. Mimika', 'Pendataan korban dan kerusakan'),
              ('tanggap-darurat', 'Pemadam Kebakaran', 'Armada dari Pos SP 2 dan Pos Kota diterjunkan ke titik panggilan'),
              ('prabencana', 'TNI dan Polri', 'Terlibat dalam penanganan di lokasi')],
    'status': 'Tanggap Darurat Bencana Sosial Provinsi Papua Tengah, 3 sampai 9 Desember 2026',
    'status_dasar': 'Keputusan Gubernur Papua Tengah Nomor 100.3.3.1/315 Tahun 2026',
    'lama_hari': '3',   # 2 sampai 4 Des, dihitung inklusif
    'pihak': 'BPBD Kabupaten Mimika, Pemadam Kebakaran (Pos SP 2 dan Pos Kota), TNI, Polri',
}

# ======================================================================== warna (tema proyek-bnpb, sama dengan deck karhutla)
NAVY, MERAH, SLATE, ORANYE = '051C2C', 'C8102E', '3E5A78', 'D9600B'
TEKS, TEKS3, GARIS, PUTIH = '1A1A1A', '6B7280', 'CBD3DE', 'FFFFFF'
ABU_PIL, BARIS = 'E5E9EF', 'F3F5F8'
F = 'Roboto'
BAGIAN = ['Dampak', 'Penanganan']   # urutan bagian deck untuk navigasi atas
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
    # navigasi bagian: semua bagian deck tampil, yang aktif oranye bergaris tebal, lainnya abu
    k.garis(43.2, 17, 916.8, 17, 'BFC5CC', 0.5)
    lebar = 873.6 / len(BAGIAN)
    for i, nama in enumerate(BAGIAN, 1):
        x = 43.2 + (i - 1) * lebar
        aktif = i == no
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


# ======================================================================== peta distrik Mimika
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


def peta(png, ext, wpt, hpt, skala=4):
    lon0, lon1, la1, la0 = ext
    W, H = int(wpt * skala), int(hpt * skala)
    pr = lambda x, y: ((x - lon0) / (lon1 - lon0) * W, (la1 - y) / (la1 - la0) * H)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    for kp in ('93', '94', '95'):
        for f in geo(GEO / f'kabupaten/{kp}.json'):
            if f['properties']['kab'] == 'Mimika':
                continue
            for poly in cincin(f):
                pts = [pr(x, y) for x, y in poly[0]]
                dr.polygon(pts, fill=rgb('EEF1F5')); dr.line(pts + pts[:1], fill=(255, 255, 255, 255), width=skala * 2)
    kec = [f for f in geo(GEO / 'kecamatan/94.json') if f['properties']['kab'] == 'Mimika']
    for f in kec:
        isi = rgb(ORANYE) if f['properties']['kec'] in DATA['distrik'] else rgb('D6E2EE')
        for poly in cincin(f):
            pts = [pr(x, y) for x, y in poly[0]]
            dr.polygon(pts, fill=isi); dr.line(pts + pts[:1], fill=(255, 255, 255, 255), width=skala)
    for f in geo(GEO / 'kabupaten/94.json'):
        if f['properties']['kab'] == 'Mimika':
            for poly in cincin(f):
                pts = [pr(x, y) for x, y in poly[0]]
                dr.line(pts + pts[:1], fill=rgb('7A8699'), width=skala)
    im.save(png)
    return {f['properties']['kec']: pusat(f) for f in kec}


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



def halaman1(prs):
    d = DATA
    nilai = {i: v for i, v, _ in d['pendataan']}
    n_rumah, n_ruko = nilai['Rumah terbakar (unit)'], nilai['Ruko terbakar (unit)']
    s, k = bingkai(prs, 1, 'Dampak', 'Dampak Bencana Sosial di Kabupaten Mimika, Papua Tengah',
                   f'Sebanyak [{n_rumah} rumah] dan [{n_ruko} ruko] terbakar di [{len(d["distrik"])} distrik], sementara jumlah korban jiwa dan pengungsi masih didata BPBD',
                   d['sumber1'])
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v, sat) in enumerate([(NAVY, 'wilayah', 'DISTRIK TERDAMPAK', str(len(d['distrik'])), 'distrik'),
                                                (SLATE, 'lembaga', 'KELURAHAN TERDAMPAK', str(len(d['distrik'])), 'kelurahan'),
                                                (MERAH, 'konflik-sosial', 'TITIK KEJADIAN|lokasi panggilan 2 Des', str(len(d['panggilan'])), 'lokasi'),
                                                (ORANYE, 'kalender', 'LAMA KEJADIAN|hari, sejak 2 Des 2026', d['lama_hari'], 'hari')]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, sat)

    # ---- peta kiri
    PX0, PY0, PW, PH = 50, 162, 415, 272   # 18 pt di bawah peta untuk legenda
    lon0, lon1, latc = 136.33, 137.57, -4.5
    span_lat = (lon1 - lon0) * PH / PW
    ext = (lon0, lon1, latc + span_lat / 2, latc - span_lat / 2)
    png = SINI / 'bahan/peta-mimika.png'
    pts = peta(png, ext, PW, PH)
    k.gambar(png, PX0, PY0, PW, PH)
    pt = lambda lon, lat: (PX0 + (lon - ext[0]) / (ext[1] - ext[0]) * PW, PY0 + (ext[2] - lat) / (ext[2] - ext[3]) * PH)
    # label distrik lain: pil kecil putih berbingkai abu, gaya label peta karhutla
    for nm in ('Kuala Kencana', 'Iwaka', 'Mimika Timur', 'Mimika Timur Jauh'):
        x, y = pt(*pts[nm])
        if PX0 + 30 < x < PX0 + PW - 30 and PY0 + 10 < y < PY0 + PH - 10:
            lw = len(nm) * 4.3 + 14
            k.bulat(x - lw / 2, y - 7, lw, 14, PUTIH, 'BFC5CC', tebal=0.5)
            k.teks(x - lw / 2, y - 7, lw, 14, [(nm, 7.5, TEKS3, True)], rata='c', bungkus=False)
    # label distrik lokasi kejadian: pil penuh berbingkai oranye, bulatan berikon, nama tebal + kelurahan; garis ke titik
    pos = {'Wania': (PX0 + 8, 330), 'Mimika Baru': (PX0 + 250, 212)}
    for nm, kel in d['distrik'].items():
        tx, ty = pt(*pts[nm])
        lx, ly = pos[nm]
        h = 20
        lw = 22 + len(nm) * 5.4 + 8 + len(kel) * 4.0 + 10
        ax = lx + lw if tx > lx + lw else lx if tx < lx else tx
        ay = ly + h / 2 if (tx > lx + lw or tx < lx) else ly + h
        k.garis(ax, ay, tx, ty, NAVY, 0.75)
        k.bulat(lx, ly, lw, h, PUTIH, ORANYE, tebal=1.25)
        k.kotak(lx + 2.5, ly + 2.5, h - 5, h - 5, ORANYE, bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon('konflik-sosial'), lx + 5.5, ly + 5.5, h - 11, h - 11)
        k.teks(lx + h + 3, ly, lw - h - 6, h, [(nm, 9.5, TEKS, True), (f'  {kel}', 7.5, ORANYE, True)], bungkus=False)
        k.kotak(tx - 3, ty - 3, 6, 6, PUTIH, NAVY, 1, MSO_SHAPE.OVAL)
    # utara dan skala 25 km
    km = PW / ((ext[1] - ext[0]) * 111.32 * math.cos(math.radians(latc)))
    k.kotak(PX0 + 8, PY0 + PH - 40, 8.6, 12.2, NAVY, bentuk=MSO_SHAPE.ISOSCELES_TRIANGLE)
    k.teks(PX0 + 1, PY0 + PH - 27, 23, 10, [('U', 8, NAVY, True)], rata='c', bungkus=False)
    k.garis(PX0 + 32, PY0 + PH - 20, PX0 + 32 + 25 * km, PY0 + PH - 20, NAVY, 1)
    k.teks(PX0 + 32, PY0 + PH - 33, 25 * km, 11, [('25 km', 8, NAVY, True)], rata='c', bungkus=False)
    # legenda di dalam peta, di bawah peta (pemilik 5 Des: legenda milik peta, bukan seluruh panel)
    lg = [(ORANYE, 'Distrik lokasi kejadian'), ('D6E2EE', 'Distrik lain di Kab. Mimika'), ('EEF1F5', 'Kabupaten sekitar')]
    # satu baris memanjang di tepi atas peta, tidak bertumpuk (pemilik 5 Des)
    lebar_i = [22 + len(t) * 4.1 for _, t in lg]
    LY = PY0 + PH + 2
    lx = PX0 + (PW - sum(lebar_i) - 14 * (len(lg) - 1)) / 2
    for (w, t), li in zip(lg, lebar_i):
        k.kotak(lx, LY + 4, 8, 8, w, 'BFC5CC' if w == 'EEF1F5' else None, 0.5)
        k.teks(lx + 12, LY, li - 12, 16, [(t, 7.5, TEKS)], bungkus=False)
        lx += li + 14

    # ---- kanan: rincian dampak lengkap per kelompok (ubin di atas memuat sebaran wilayah, bukan angka tabel ini)
    # angka + satuan kecil di kolom jumlah, status sebagai pil di tiap baris, subtotal di pita kelompok, catatan satu baris di bawah
    import re
    X, Wk, Y = 485, 424, 163
    CL, CJ, CS = 196, 96, 132
    kol = [('RINCIAN DAMPAK', CL, 'l'), ('JUMLAH UNIT', CJ, 'c'), ('STATUS DATA', CS, 'c')]
    k.bulat(X, Y, Wk, 20, NAVY, radius=3)
    xx = X
    for t, w, r in kol:
        k.teks(xx, Y, w, 20, [(t, 7.5, PUTIH, True)], rata=r, kiri=10 if r == 'l' else 0, bungkus=False)
        xx += w
    kelompok = [('Korban jiwa', 'jiwa', 0, 3), ('Pengungsian', 'pengungsi', 3, 5), ('Bangunan', 'rumah', 5, 7),
                ('Kendaraan', 'infrastruktur', 7, 10)]
    STATUS = {'kosong': ('Dalam pendataan', ABU_PIL, TEKS3), 'lengkap': ('Belum diverifikasi', 'FCE6D4', ORANYE),
              'kurang': ('Belum lengkap', 'F8DDE0', MERAH)}
    catatan = [ket for _, _, ket in d['pendataan'] if ket]
    HB, BAWAH = 18, 452 - (18 if catatan else 0)
    h = (BAWAH - Y - 22 - HB * len(kelompok)) / len(d['pendataan'])
    y = Y + 22
    for kel, kon, a, b in kelompok:
        baris = d['pendataan'][a:b]
        k.kotak(X, y, Wk, HB, 'DCEBF8')
        k.gambar(ikon(kon, 'navy'), X + 9, y + 4, 10, 10)
        k.teks(X + 25, y, 200, HB, [(kel.upper(), 7.5, NAVY, True)], bungkus=False)
        if all(v is not None for _, v, _ in baris):   # subtotal hanya bila semua baris kelompok sudah berangka
            sat = re.search(r'\((.+)\)', baris[0][0]).group(1)
            # subtotal kelompok sebagai pil navy (pemilik 5 Des), beda wujud dari angka baris supaya tidak terlihat beda ukuran huruf
            tot = f'{sum(v for _, v, _ in baris)}' + ('' if sat == 'unit' else f' {sat}')
            pw = 34
            k.bulat(X + CL + (CJ - pw) / 2, y + 2, pw, HB - 4, NAVY)
            k.teks(X + CL + (CJ - pw) / 2, y + 2, pw, HB - 4, [(tot, 8, PUTIH, True)], rata='c', bungkus=False)
        y += HB
        for n, (ind, v, ket) in enumerate(baris):
            m = re.match(r'(.+?)\s*\((.+)\)$', ind)
            label, sat = (m.group(1), m.group(2)) if m else (ind, 'titik')
            k.teks(X + 25, y, CL - 25, h, [(label, 9.5, TEKS)], bungkus=False)
            if v is None:
                k.teks(X + CL, y, CJ, h, [('–', 11, 'A9B4C2', True)], rata='c', bungkus=False)
            else:
                k.teks(X + CL, y, CJ, h, [(str(v), 12, NAVY, True)] + ([] if sat == 'unit' else [(f' {sat}', 8, TEKS3)]), rata='c', bungkus=False)
            teks, isi, warna = STATUS['kosong' if v is None else 'kurang' if ket else 'lengkap']
            k.bulat(X + CL + CJ + (CS - 96) / 2, y + (h - 14) / 2, 96, 14, isi)
            k.teks(X + CL + CJ + (CS - 96) / 2, y + (h - 14) / 2, 96, 14, [(teks, 7.5, warna, True)], rata='c', bungkus=False)
            y += h
            if n < len(baris) - 1:
                k.garis(X + 25, y, X + Wk, y, 'E5E9EF', 0.5)
    for c in catatan:
        k.teks(X, y + 3, Wk, 14, [('Belum lengkap: ', 7.5, MERAH, True), (c, 7.5, TEKS3)], bungkus=False)

    return s


def halaman2(prs):
    d = DATA
    s, k = bingkai(prs, 2, 'Penanganan', f'Penanganan Bencana Sosial Kabupaten Mimika per {d["tanggal_panjang"]}',
                   f'[Tanggap darurat] provinsi memasuki hari ke-[2] dari 7 hari dan [{len(d["kebutuhan"])} jenis] kebutuhan prioritas menunggu angka resmi',
                   d['sumber2'])
    W4 = (873.6 - 14 - 3 * 8) / 4
    for j, (w, kon, lab, v, sat) in enumerate([(NAVY, 'regulasi', 'TANGGAP DARURAT|hari, 3 sampai 9 Des', '7', 'hari'),
                                                (MERAH, 'tanggap-darurat', 'ARMADA DAMKAR|unit diterjunkan', '7', 'unit'),
                                                (SLATE, 'lembaga', 'INSTANSI TERLIBAT|di lapangan', '4', 'instansi'),
                                                (ORANYE, 'pengungsi', 'KEBUTUHAN PRIORITAS|jenis kebutuhan warga', str(len(d['kebutuhan'])), 'jenis')]):
        ubin(k, 50 + j * (W4 + 8), 113.4, W4, w, kon, lab, v, sat)

    # ---- tiga wadah terpisah per topik (pemilik 5 Des: pakai container biar tidak campur)
    #      kiri atas: kronologi respons damkar; kiri bawah: siapa mengerjakan apa; kanan: kebutuhan warga
    X, Wk, Y = 497, 412, 161   # pemilik 5 Des: respons dan upaya di kanan
    HA = 24 + 3 * 32 + 6
    y = kartu(k, X, Y, Wk, HA, 'tanggap-darurat', 'Respons panggilan pemadam kebakaran', d['tanggal_panggilan'])
    for n, (jam, lok) in enumerate(d['panggilan']):
        yy = y + 3 + n * 32
        k.bulat(X + 12, yy + 8, 58, 16, NAVY, radius=8)
        k.teks(X + 12, yy + 8, 58, 16, [(f'{jam} WIT', 8.5, PUTIH, True)], rata='c', bungkus=False)
        k.teks(X + 82, yy, Wk - 92, 32, [(lok, 9.5, TEKS)])
        if n < 2:
            k.garis(X + 12, yy + 32, X + Wk - 12, yy + 32, 'E5E9EF', 0.5)
    YB = Y + HA + 10
    HB2 = 452 - YB
    y = kartu(k, X, YB, Wk, HB2, 'lembaga', 'Upaya penanganan')
    hu = (HB2 - 24 - 6) / len(d['upaya'])
    for n, (kon, siapa, apa) in enumerate(d['upaya']):
        yy = y + 3 + n * hu
        k.kotak(X + 12, yy + (hu - 22) / 2, 22, 22, 'DCEBF8', bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon(kon, 'navy'), X + 17, yy + (hu - 12) / 2, 12, 12)
        k.teks(X + 42, yy, 128, hu, [(siapa, 9.5, TEKS, True)], bungkus=False)
        k.teks(X + 172, yy, Wk - 184, hu, [(apa, 9.5, TEKS)])
        if n < len(d['upaya']) - 1:
            k.garis(X + 12, yy + hu, X + Wk - 12, yy + hu, 'E5E9EF', 0.5)

    X2, W2 = 50, 435   # kebutuhan warga di kiri
    y = kartu(k, X2, Y, W2, 452 - Y, 'pengungsi', 'Kebutuhan prioritas warga', 'angka dari BPBD Provinsi')
    # kepala tabel navy seperti tabel biasa (pemilik 5 Des)
    k.bulat(X2 + 8, y + 6, W2 - 16, 20, NAVY, radius=3)
    k.teks(X2 + 44, y + 6, 170, 20, [('JENIS KEBUTUHAN', 7.5, PUTIH, True)], bungkus=False)
    k.teks(X2 + 222, y + 6, 140, 20, [('DIHITUNG DARI', 7.5, PUTIH, True)], bungkus=False)
    k.teks(X2 + 360, y + 6, 70, 20, [('JUMLAH', 7.5, PUTIH, True)], rata='c', bungkus=False)
    y += 28
    h2 = (452 - y - 4) / len(d['kebutuhan'])
    for n, ((butir, dasar), kon) in enumerate(zip(d['kebutuhan'], d['ikon_kebutuhan'])):
        k.kotak(X2 + 12, y + (h2 - 22) / 2, 22, 22, 'FCE6D4', bentuk=MSO_SHAPE.OVAL)
        k.gambar(ikon_bebas(kon, ORANYE), X2 + 17, y + (h2 - 12) / 2, 12, 12)
        k.teks(X2 + 44, y, 178, h2, [(butir, 9.5, TEKS, True)])
        k.teks(X2 + 222, y, 138, h2, [(dasar, 8.5, TEKS3)])
        pil_kosong(k, X2 + 360 + (70 - 66) / 2, y + (h2 - 15) / 2, 66, 'Menunggu data')   # pemilik 5 Des: pil, bukan tanda pisah
        y += h2
        if n < len(d['kebutuhan']) - 1:
            k.garis(X2 + 12, y, X2 + W2 - 12, y, 'E5E9EF', 0.5)
    k.teks(50, 466, 860, 15, [('Kebutuhan logistik dan peralatan ditangani Kedeputian Bidang Logistik dan Peralatan.', 8, TEKS3)],
           rata='c', bungkus=False)
    return s


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    halaman1(prs)
    halaman2(prs)
    keluar = SINI / 'Revisi 18'
    keluar.mkdir(exist_ok=True)
    p = keluar / f'Laporan Penanganan Bencana Sosial Kabupaten Mimika {DATA["kode"]}.pptx'
    prs.core_properties.title = p.stem; prs.core_properties.author = 'BNPB'
    prs.save(p)
    print(p)


if __name__ == '__main__':
    main()
