"""Alat gambar dan cangkang paparan provinsi, dipakai buat.py Papua dan NTT.

Bagian "alat gambar" disalin apa adanya dari sumber/buat.py Paparan Kebencanaan Bengkulu 141226 (rupa yang dipakai pemilik);
Peta dibuat umum (batas dan provinsi bebas), cangkang dibungkus kelas Deck supaya dua paparan memakai mesin yang sama.
"""
import copy, io, json, os, subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

PAPARAN = Path(__file__).resolve().parents[2]
AKAR = PAPARAN.parents[2]
CANGKANG = PAPARAN / 'kebencanaan-aceh-2026-12-10' / 'Revisi 3' / 'Paparan Kebencanaan Aceh 101226.pptx'
IKON = PAPARAN / 'kebencanaan-bengkulu-2026-12-14' / 'sumber' / 'ikon'
GEO = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/proyek-bnpb/geo/kabupaten'
FONT = AKAR / 'data/laporan-bnpb/generator/font'
E = 12700
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
NAVY, INK, TEKS2, ORANYE, MERAH, BIRU = '051C2C', '1A1A1A', '2E3440', 'D9600B', 'C8102E', '1B5A93'
MUDA, GARIS, ABU, LAUT, DARAT = 'EEF5FC', 'BFC5CC', '6B7280', 'F3F5F8', 'DDE3EA'
AIR = ['DCEBF8', '9CC3E6', '4F86C6', '1B5A93', '051C2C']
BULAN = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
BULAN_P = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
LEVEL = {3: ('F8DDE0', '8F3F07', 'Awas'), 2: ('FBE7D6', 'E8894A', 'Siaga'), 1: ('FDF3E7', 'C98A4B', 'Waspada')}

rb = lambda n: '–' if n is None else f'{round(n):,}'.replace(',', '.')
koma = lambda x: f'{x:.1f}'.replace('.', ',')

# ======================================================================= alat gambar
pt = lambda x: Emu(int(round(x * E)))
hexw = RGBColor.from_string
_F = {}


def lebar(t, sz, b=True):
    k = (round(sz * 20), b)
    if k not in _F: _F[k] = ImageFont.truetype(str(FONT / ('Roboto-Bold.ttf' if b else 'Roboto-Regular.ttf')), k[0])
    return _F[k].getlength(t) / 20


def bentuk(s, jenis, x, y, w, h, isi=None, garis=None, tebal=.9, sudut=None, bayang=False):
    sh = s.shapes.add_shape(jenis, pt(x), pt(y), pt(w), pt(h))
    if isi: sh.fill.solid(); sh.fill.fore_color.rgb = hexw(isi)
    else: sh.fill.background()
    if garis: sh.line.color.rgb = hexw(garis); sh.line.width = Pt(tebal)
    else: sh.line.fill.background()
    if sudut is not None: sh.adjustments[0] = min(.5, sudut / min(w, h))
    st = sh._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
    if st is not None: sh._element.remove(st)
    if bayang:
        from lxml import etree
        sh._element.spPr.append(etree.fromstring(f'<a:effectLst xmlns:a="{A[1:-1]}"><a:outerShdw blurRad="63500" dist="19050" dir="5400000" algn="t" rotWithShape="0"><a:srgbClr val="1A1A1A"><a:alpha val="14000"/></a:srgbClr></a:outerShdw></a:effectLst>'))
    return sh


kotak = lambda s, x, y, w, h, isi, **k: bentuk(s, MSO_SHAPE.RECTANGLE, x, y, w, h, isi, **k)
bulat = lambda s, x, y, w, h, isi, r=3, **k: bentuk(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, isi, sudut=r, **k)
elips = lambda s, x, y, d, isi, **k: bentuk(s, MSO_SHAPE.OVAL, x, y, d, d, isi, **k)


def garis(s, x1, y1, x2, y2, w=GARIS, tebal=.6):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, pt(x1), pt(y1), pt(x2), pt(y2)); c.line.color.rgb = hexw(w); c.line.width = Pt(tebal)
    st = c._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
    if st is not None: c._element.remove(st)
    return c


RATA = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT, 'j': PP_ALIGN.JUSTIFY}


def teks(s, x, y, w, h, isi, sz=9.19, warna=INK, b=False, al='l', an='m', bungkus=False, spc=None, sp=None, it=False):
    """isi: teks atau [(teks, warna, tebal)]."""
    t = s.shapes.add_textbox(pt(x), pt(y), pt(w), pt(h)); f = t.text_frame; f.word_wrap = bungkus
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = {'m': MSO_ANCHOR.MIDDLE, 't': MSO_ANCHOR.TOP, 'b': MSO_ANCHOR.BOTTOM}[an]
    p = f.paragraphs[0]; p.alignment = RATA[al]
    if sp: p.line_spacing = sp
    for u in ([(isi, warna, b)] if isinstance(isi, str) else isi):
        r = p.add_run(); r.text = u[0]; r.font.name = 'Roboto'; r.font.size = Pt(sz); r.font.bold = u[2]; r.font.italic = it; r.font.color.rgb = hexw(u[1])
        r._r.get_or_add_rPr().set('lang', 'id-ID')
        if spc: r._r.get_or_add_rPr().set('spc', str(spc))
    return t


def baris_teks(t, w, sz, b=False):
    n, isi = 1, ''
    for k in t.split(' '):
        if lebar((isi + ' ' + k).strip(), sz, b) > w: n += 1; isi = k
        else: isi = (isi + ' ' + k).strip()
    return n


ikon_p = lambda n: str(IKON / (n if n.endswith('.png') else n + '.png'))


def ikon(s, n, x, y, d, isi=NAVY, rasio=.64):
    """Lingkaran berikon; n tanpa akhiran warna -> ikon putih (navy bila lingkaran abu muda)."""
    elips(s, x, y, d, isi)
    if not n.endswith(('-putih', '-FFFFFF', '-051C2C')): n += '-051C2C' if isi == 'E6EAF0' else '-FFFFFF'
    k = d * rasio; s.shapes.add_picture(ikon_p(n), pt(x + (d - k) / 2), pt(y + (d - k) / 2), pt(k), pt(k))


def panel(s, x, w, judul, ik, y=101):
    garis(s, x, y + 36, x + w, y + 36, NAVY, .9); ikon(s, ik, x + 10, y + 6.5, 23)
    teks(s, x + 40, y, w - 50, 36, judul, 12.6, INK, True)


def pil(s, cx, cy, t, isi, tegas, ik=None, sz=8, h=14.8, w=None):
    lt = lebar(t, sz); w = w or lt + (25 if ik else 14); x = cx - w / 2
    bulat(s, x, cy - h / 2, w, h, isi, h / 2)
    if ik:
        elips(s, x + 1.6, cy - 5.8, 11.6, tegas); s.shapes.add_picture(ikon_p(ik), pt(x + 1.6 + 2.3), pt(cy - 3.45), pt(6.9), pt(6.9))
        teks(s, x + 15, cy - h / 2, w - 19, h, t, sz, tegas, True, 'c')
    else: teks(s, x, cy - h / 2, w, h, t, sz, tegas, True, 'c')


def tabel(s, x, y, w, kol, br, tinggi, total=None, kepala=16.6, nomor=False, pita=True, grup=None):
    """kol: [(kepala, bobot, rata)]; sel: teks | (teks, warna, tebal) | callable(s, x, y, w, h). Kepala selalu rata tengah.
    grup: [(label, jumlah kolom)] kepala kelompok di atas kepala kolom; label kosong = kepala kolomnya setinggi dua baris (pemilik 15 Des 2026)."""
    tb = sum(k[1] for k in kol); ls = [w * k[1] / tb for k in kol]; xs = [x + sum(ls[:i]) for i in range(len(ls))]
    th = tinggi if isinstance(tinggi, list) else [tinggi] * len(br)
    tinggi2 = set()
    if grup:
        assert sum(n for _, n in grup) == len(kol), grup
        gk = 15; y0 = y; y += gk + 1.5; i = 0
        for lb, n in grup:
            gx, gw = xs[i], sum(ls[i:i + n])
            if lb:
                bulat(s, gx + .75, y0, gw - 1.5, gk, NAVY, 3); teks(s, gx + 2, y0, gw - 4, gk, lb.upper(), 7.5, 'FFFFFF', True, 'c', spc=40)
                if i + n < len(kol): garis(s, gx + gw, y, gx + gw, y + kepala, 'FFFFFF', 1.2)
            else:
                tinggi2.update(range(i, i + n))
                if i + n < len(kol): garis(s, gx + gw, y, gx + gw, y + kepala, 'FFFFFF', 1.2)
            i += n
    if pita: kotak(s, x, y + kepala, ls[0], sum(th), MUDA)
    bulat(s, x, y, w, kepala, NAVY, 3)
    for j in sorted(tinggi2): bulat(s, xs[j], y - gk - 1.5, ls[j] - .75, gk + 1.5 + kepala, NAVY, 3)
    for j, (k, cx, lw) in enumerate(zip(kol, xs, ls)):
        if j in tinggi2: teks(s, cx + 2, y - gk - 1.5, lw - 4, kepala + gk + 1.5, k[0].upper(), 7.5, 'FFFFFF', True, 'c', spc=40)
        else: teks(s, cx + 2, y, lw - 4, kepala, k[0].upper(), 7.5, 'FFFFFF', True, 'c', spc=40)

    def sel(v, cx, cy, lw, hh, al, tebal, warna=INK):
        if callable(v): v(s, cx, cy, lw, hh); return
        if isinstance(v, tuple): v, warna, tebal = v
        m = 8
        if v == '–': teks(s, cx, cy, lw, hh, v, 9.19, ABU if warna == INK else warna, False, 'c'); return
        n = baris_teks(v, lw - 2 * m, 9.19, tebal)
        teks(s, cx + m, cy, lw - 2 * m, hh, v, 9.19, warna, tebal, 'j' if n >= 3 else al, bungkus=n > 1)
    cy = y + kepala
    for i, (b, hh) in enumerate(zip(br, th)):
        for j, (v, cx, lw, k) in enumerate(zip(b, xs, ls, kol)):
            if j == 0 and nomor:
                elips(s, cx + 8, cy + hh / 2 - 6.85, 13.7, NAVY); teks(s, cx + 8, cy + hh / 2 - 6.85, 13.7, 13.7, str(i + 1), 7.5, 'FFFFFF', True, 'c')
                teks(s, cx + 28, cy, lw - 30, hh, v, 9.19, INK, True)
            else: sel(v, cx, cy, lw, hh, k[2], j == 0)
        cy += hh
        garis(s, x, cy, x + w, cy)
    if total:
        cy += 3; bulat(s, x, cy, w, 21, NAVY, 3)
        for j, (v, cx, lw, k) in enumerate(zip(total, xs, ls, kol)):
            if v: teks(s, cx + (10 if j == 0 else 2), cy, lw - 4, 21, v, 9.19, 'FFFFFF', True, 'l' if j == 0 else ('c' if k[2] != 'l' else 'l'))
        cy += 21
    return cy


def strip(s, label, butir, y=429.5, warna=NAVY):
    garis(s, 43.2, y, 916.8, y, NAVY, .9); teks(s, 54.7, y + 6, 500, 14.4, label.upper(), 8.6, NAVY, True, spc=100, an='t')
    n = len(butir); lw = (916.8 - 54.7) / n
    for i, (ik, j, k) in enumerate(butir):
        x = 54.7 + i * lw
        if i: garis(s, x - 9, y + 26, x - 9, y + 64)
        ikon(s, ik, x, y + 29, 28)
        teks(s, x + 36, y + 25, lw - 54, 16, j, 11.5, INK, True, an='m')
        n_ = baris_teks(k, lw - 54, 8.7)
        teks(s, x + 36, y + 42, lw - 54, 27, k, 8.7, TEKS2, False, 'j' if n_ >= 3 else 'l', 't', True)


def kolom(s, x, y, w, h, kat, seri, warna, maks, sumbu=0, jumlah=None, celah=45):
    """Grafik kolom native (bisa disunting lewat Edit Data); bidang gambar selebar bingkai supaya tahun sejajar antargrafik.
    sumbu: tinggi label tahun di bawah bidang; jumlah: deret total transparan yang hanya membawa label angka di puncak tumpukan."""
    cd = CategoryChartData(); cd.categories = kat
    for n, v in seri: cd.add_series(n, v)
    if jumlah: cd.add_series('Jumlah', jumlah)
    tump = len(seri) > 1
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED if tump else XL_CHART_TYPE.COLUMN_CLUSTERED, pt(x), pt(y), pt(w), pt(h), cd).chart
    ch.has_legend = False; ch.has_title = False; ch.font.name = 'Roboto'; ch.font.size = Pt(8.2); ch.font.color.rgb = hexw(TEKS2)
    pl = ch.plots[0]; pl.gap_width = celah
    if tump: pl.overlap = 100
    va, ca = ch.value_axis, ch.category_axis
    va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = maks
    ca.format.line.color.rgb = hexw(GARIS); ca.has_major_gridlines = False; ca.major_tick_mark = XL_TICK_MARK.NONE
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW if sumbu else XL_TICK_LABEL_POSITION.NONE
    FMT = '[>=1000]#"."##0;[>0]0;""'
    for i, sr in enumerate(pl.series):
        if jumlah and i == len(seri):
            sr.format.fill.background(); sr.format.line.fill.background(); dl = sr.data_labels; dl.position = XL_LABEL_POSITION.INSIDE_BASE
        else:
            sr.format.fill.solid(); sr.format.fill.fore_color.rgb = hexw(warna[i]); sr.invert_if_negative = False
            if tump: continue
            dl = sr.data_labels; dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.show_value = True; dl.number_format = FMT; dl.number_format_is_linked = False; dl.font.size = Pt(8.2); dl.font.bold = True; dl.font.name = 'Roboto'; dl.font.color.rgb = hexw(NAVY)
    from lxml import etree
    C_ = 'http://schemas.openxmlformats.org/drawingml/2006/chart'; pa = ch._chartSpace.find(f'.//{{{C_}}}plotArea'); lama_ = pa.find(f'{{{C_}}}layout')
    if lama_ is not None: pa.remove(lama_)
    pa.insert(0, etree.fromstring(f'<c:layout xmlns:c="{C_}"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/><c:x val="0"/><c:y val="0"/><c:w val="1"/><c:h val="{(h - sumbu) / h:.5f}"/></c:manualLayout></c:layout>'))
    return ch


# ----------------------------------------------------------------------- peta
LUAS = lambda r: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2


def geo(kode):
    G = {}
    for kd in kode:
        for f in json.loads((GEO / f'{kd}.json').read_text(encoding='utf-8'))['features']:
            g = f['geometry']; G[(kd, f['properties']['kab'])] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    return G


class Peta:
    """batas: (lon0, lon1, lat0, lat1); sorot: kode provinsi yang digambar penuh, sisanya latar; warna: {nama kab: hex}."""
    def __init__(self, s, x, y, w, h, G, batas, sorot, warna, prov=None, garis_prov=False):
        """garis_prov: batas antarprovinsi yang disorot digambar tebal."""
        self.s, self.x, self.y, self.w, self.h, self.G, self.sorot = s, x, y, w, h, G, sorot
        lon0, lon1, lat0, lat1 = batas
        self.sk = min(w / (lon1 - lon0), h / (lat1 - lat0)); self.cx, self.cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2
        Z = 5; im = Image.new('RGB', (int(w * Z), int(h * Z)), '#' + LAUT); d = ImageDraw.Draw(im)
        for tahap in (0, 1):
            for (kd, n), P in G.items():
                if (kd in sorot) != bool(tahap): continue
                for p in P:
                    q = [((self.X(a) - x) * Z, (self.Y(b) - y) * Z) for a, b in p[0]]
                    if len(q) > 2: d.polygon(q, fill='#' + (warna.get(n, DARAT) if tahap else 'E9EDF2'), outline='#FFFFFF', width=3)
        if garis_prov:
            M = {}
            for (kd, n), P in G.items():
                if kd not in sorot: continue
                m = M.setdefault(kd, Image.new('L', im.size, 0)); dm = ImageDraw.Draw(m)
                for p in P:
                    q = [((self.X(a) - x) * Z, (self.Y(b) - y) * Z) for a, b in p[0]]
                    if len(q) > 2: dm.polygon(q, fill=255, outline=255, width=3)
            for kd, m in M.items():
                lain = Image.new('L', im.size, 0)
                for k2, m2 in M.items():
                    if k2 != kd: lain = ImageChops.lighter(lain, m2)
                tepi = ImageChops.multiply(ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(7))), lain.filter(ImageFilter.MaxFilter(9)))
                im.paste((40, 55, 75), mask=tepi)
        b = io.BytesIO(); im.resize((int(w * Z / 1.5), int(h * Z / 1.5)), Image.LANCZOS).save(b, 'PNG'); b.seek(0)
        s.shapes.add_picture(b, pt(x), pt(y), pt(w), pt(h))

    def X(self, lon): return self.x + self.w / 2 + (lon - self.cx) * self.sk
    def Y(self, lat): return self.y + self.h / 2 - (lat - self.cy) * self.sk

    def pusat(self, n):
        r = max((p[0] for (kd, k), P in self.G.items() if k == n and kd in self.sorot for p in P), key=LUAS); a2 = cx = cy = 0
        for p, q in zip(r, r[1:] + r[:1]):
            c = p[0] * q[1] - q[0] * p[1]; a2 += c; cx += (p[0] + q[0]) * c; cy += (p[1] + q[1]) * c
        return cx / (3 * a2), cy / (3 * a2)

    def label(self, L, h=21.2):
        """L: [(kab, nilai, warna, ikon, fx, fy)]; fx, fy = pojok kiri atas label sebagai pecahan bidang peta."""
        for n, v, wn, ik, fx, fy in L:
            w = 21.2 + lebar(n, 9.19) + (lebar('  ' + v, 9.19) if v else 0) + 10; x, y = self.x + fx * self.w, self.y + fy * self.h
            x = min(x, self.x + self.w - w - 4); lo, la = self.pusat(n); ax, ay = self.X(lo), self.Y(la)
            tx = x if ax < x else (x + w if ax > x + w else ax); ty = y + h / 2 if tx != ax else (y if ay < y else y + h)
            garis(self.s, tx, ty, ax, ay, TEKS2, .6); elips(self.s, ax - 2.2, ay - 2.2, 4.4, 'FFFFFF', garis=NAVY, tebal=.9)
            bulat(self.s, x, y, w, h, 'FFFFFF', h / 2, garis=wn, tebal=.9, bayang=True); ikon(self.s, ik, x + 2.8, y + 2.8, 15.6, wn)
            teks(self.s, x + 21.2, y, w - 24, h, [(n, INK, True)] + ([('  ' + v, NAVY, True)] if v else []), 9.19)


def legenda(s, x, w, y, judul, kelas):
    """Legenda kelas warna, rata tengah (pemilik 1 Des 2026)."""
    lw = max(lebar(t, 7.5, False) for _, t in kelas) + 10; x0 = x + (w - lw * len(kelas)) / 2
    teks(s, x, y, w, 12, judul, 8.6, NAVY, True, 'c')
    for i, (c, t) in enumerate(kelas):
        kotak(s, x0 + i * lw, y + 15, lw - 1.2, 5, c); teks(s, x0 + i * lw, y + 21, lw - 1.2, 10.5, t, 7.5, TEKS2, False, 'c')


kelas = lambda v, amb: sum(v >= a for a in amb)
nm_kelas = lambda amb: [f'kurang dari {rb(amb[0])}'] + [f'{rb(a)} sampai {rb(b - 1)}' for a, b in zip(amb, amb[1:])] + [f'{rb(amb[-1])} atau lebih']


# ----------------------------------------------------------------------- sel tabel
def sel_pil(t, isi, tg, ik=None): return lambda s, x, y, w, h: pil(s, x + w / 2, y + h / 2, t, isi, tg, ik)


def sel_ikon(nama, ik, sub=None):
    def f(s, x, y, w, h):
        ikon(s, ik, x + 8, y + h / 2 - 10, 20)
        if sub: teks(s, x + 35, y + h / 2 - 13, w - 37, 13, nama, 9.19, INK, True); teks(s, x + 35, y + h / 2 + .5, w - 37, 11, sub, 7.8, TEKS2)
        else: teks(s, x + 35, y, w - 37, h, nama, 9.19, INK, True, bungkus=lebar(nama, 9.19) > w - 39)
    return f


def sel_isi(t, sz=9.4, tebal=False, warna=INK):
    # **teks** dicetak tebal untuk informasi kunci
    polos = t.replace('**', ''); isi = [(k, warna, tebal or i % 2 == 1) for i, k in enumerate(t.split('**')) if k] if '**' in t else polos
    def f(s, x, y, w, h): n = baris_teks(polos, w - 16, sz, tebal); teks(s, x + 8, y, w - 16, h, isi, sz, warna, tebal, 'j' if n >= 3 else 'l', bungkus=True, sp=1.06)
    return f


def sel_batang(v, maks, warna=BIRU, lw=44):
    def f(s, x, y, w, h):
        p = max(1.5, (w - lw - 12) * v / maks); kotak(s, x + 6, y + h / 2 - 4.5, p, 9, warna); teks(s, x + 6 + p + 5, y, lw, h, rb(v), 9.19, NAVY, True)
    return f


def ubin(s, B, y=104.4, per=4, h=43.2, jarak=47.5):
    """B: [(angka, keterangan, isi, tegas, ikon)]"""
    lw = (873.6 - 5 * (per - 1)) / per
    for i, (n, k, isi, tg, ik) in enumerate(B):
        x, yy = 43.2 + (i % per) * (lw + 5), y + (i // per) * jarak
        bulat(s, x, yy, lw, h, isi, 4); ikon(s, ik, x + 8.6, yy + 7.3, 28.5, tg, .6)
        teks(s, x + 45.8, yy + 2.9, lw - 50, 24.2, n, 17, tg, True); teks(s, x + 45.8, yy + 25.1, lw - 48, 14.7, k, 8, INK)


# ======================================================================= cangkang
def ganti(sh, t):
    p = sh.text_frame.paragraphs[0]; p.runs[0].text = t
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    for br in p._p.findall(A + 'br'): p._p.remove(br)
    for q in sh.text_frame.paragraphs[1:]: q._p.getparent().remove(q._p)


class Deck:
    """judul: baris judul sampul; bagian: tiga nama bagian; isi: jumlah halaman isi tiap bagian; foto: {aspek: PIL}."""
    def __init__(self, nama, judul, judul_daftar, bagian, isi, foto_sampul, foto_sisi, kredit, rekat=(), bersih=(), skala=1, pembatas=True, daftar=True):
        self.nama, self.bag, self.isi, self.rekat, self.bersih, self.judul = nama, bagian, isi, rekat, bersih, ' '.join(judul)
        self.P = Presentation(str(CANGKANG)); L = self.L = list(self.P.slides); self.ISI = L[3]; self.HAL = []
        a = 3 if daftar else 2; self.rent = []; self.pembatas = pembatas; self.daftar = daftar  # daftar=False: tanpa daftar isi (pemilik 16 Desember 2026: "daftar isi yang ga penting-penting")
        # tanpa pembatas bab (pemilik 15 Desember 2026: "pembatas bab ilangin aja"): rentang halaman mulai dari halaman isi pertama
        for n in isi:
            if pembatas: self.rent.append(f'{a}–{a + n}'); a += n + 1
            else: self.rent.append(f'{a}–{a + n - 1}' if n > 1 else f'{a}'); a += n
        # sampul
        nm = {sh.name: sh for sh in L[0].shapes}; jd = nm['TextBox 7']
        p0 = jd.text_frame.paragraphs[0]; r0 = copy.deepcopy(p0.runs[0]._r)
        for el in list(p0._p):
            if el.tag in (A + 'r', A + 'br'): p0._p.remove(el)
        for q in jd.text_frame.paragraphs[1:]: q._p.getparent().remove(q._p)
        ujung = p0._p.find(A + 'endParaRPr')
        for i, k in enumerate(judul):
            r = copy.deepcopy(r0); r.find(A + 't').text = k
            if skala != 1:
                rp = r.find(A + 'rPr'); rp.set('sz', str(round(int(rp.get('sz', '4400')) * skala)))
            for el in ([p0._p.makeelement(A + 'br', {})] if i else []) + [r]: (ujung.addprevious(el) if ujung is not None else p0._p.append(el))
        # blok judul, garis, dan penyaji berpusat di titik tengah sampul asli (283 pt), jadi judul kecil turun ke tengah
        tb = 53.8 * skala; y0 = 283.3 - (tb * len(judul) + 84) / 2; jd.top, jd.height = pt(y0), pt(tb * len(judul))
        geser = y0 + tb * len(judul) + 18 - 313.8
        for sh in L[0].shapes:
            if sh.name in ('Connector 8', 'Penyaji'): sh.top = Emu(sh.top + pt(geser))
        for s in (L[0], L[13]):
            for sh in s.shapes:
                if sh.name == 'TextBox 3': ganti(sh, kredit)
        self.div4 = None
        if len(bagian) == 4: self._bab_empat(L)
        DIV = [L[1], L[2], L[4], L[10]] + ([self.div4] if self.div4 else [])
        self._foto((L[0], L[13]), foto_sampul); self._foto(DIV, foto_sisi)
        # daftar isi dan pembatas
        lama = {'Banjir 2025': bagian[0], 'Situasi Banjir Terkini': bagian[1], 'Bencana Lain': bagian[2], '3–4': self.rent[0], '5–10': self.rent[1], '11–13': self.rent[2], 'Paparan Kebencanaan Aceh': judul_daftar}
        if len(bagian) == 4: lama.update({'BAB-EMPAT': bagian[3], 'RENTANG-EMPAT': self.rent[3]})
        for s in DIV:
            for sh in s.shapes:
                if sh.has_text_frame and sh.text_frame.text in lama:
                    ganti(sh, lama[sh.text_frame.text])
                    if sh.name in ('TextBox 11', 'Judul dokumen'): sh.text_frame.word_wrap = True
        K = {sh.name: sh for sh in self.ISI.shapes}
        self.logo = [(sh.image.blob, sh.left, sh.top, sh.width, sh.height) for sh in (K['Picture 7'], K['Picture 8'])]

    def _bab_empat(self, L):
        """Cangkang Aceh hanya punya tiga bab: tambah baris 04 di daftar isi dan pembatas, geser keempat baris ke tengah, lalu salin pembatas ketiga jadi pembatas keempat."""
        baris = lambda sh: sh.left / E >= 323 and 150 < sh.top / E < 460
        for s in (L[1], L[2], L[4], L[10]):
            sp = s.shapes._spTree; B3 = [sh for sh in s.shapes if baris(sh) and 300 <= sh.top / E < 390 and not (sh.left / E < 330 and sh.width / E > 500 or sh.width / E < 5)]
            for sh in B3:
                el = copy.deepcopy(sh._element); sp.append(el)
            for sh in list(s.shapes)[-len(B3):]:
                sh.top = Emu(sh.top + pt(74)); t = sh.text_frame.text if sh.has_text_frame else None
                if t == '03': ganti(sh, '04')
                elif t == '11–13': ganti(sh, 'RENTANG-EMPAT')
                elif t == 'Bencana Lain': ganti(sh, 'BAB-EMPAT')
            for sh in s.shapes:
                if baris(sh): sh.top = Emu(sh.top - pt(37))
        if not self.pembatas: return
        src = L[10]; s = self.P.slides.add_slide(src.slide_layout)
        for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
        if src._element.cSld.bg is not None: s._element.cSld.insert(0, copy.deepcopy(src._element.cSld.bg))
        R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
        for el in list(src.shapes._spTree)[2:]:
            el = copy.deepcopy(el)
            for h in el.iter(A + 'hlinkClick'): h.getparent().remove(h)
            for bl in el.iter(A + 'blip'):
                bl.set(R + 'embed', s.part.relate_to(src.part.related_part(bl.get(R + 'embed')), 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'))
            s.shapes._spTree.append(el)
        for sh in s.shapes:
            t = sh.text_frame.text if sh.has_text_frame else None
            if sh.name == 'TextBox 9' and t == '03': ganti(sh, '04')
            elif sh.name == 'TextBox 11' and t == 'Bencana Lain': ganti(sh, 'BAB-EMPAT')
            elif sh.shape_type == 1 and sh.left / E >= 323 and abs(sh.top / E - 274) < 2: sh.top = Emu(sh.top + pt(74))
        self.div4 = s

    def _foto(self, slides, foto):
        """Ganti foto latar cangkang; alpha gradien foto lama dipertahankan."""
        for s in slides:
            sh = next(x for x in s.shapes if x.name == 'Picture 2'); lama = Image.open(io.BytesIO(sh.image.blob)); W, H = lama.size
            w, h = foto.size; r = W / H
            f = foto.crop(((w - h * r) / 2, 0, (w + h * r) / 2, h)) if w / h > r else foto.crop((0, (h - w / r) / 2, w, (h + w / r) / 2))
            f = f.convert('RGB').resize((W, H), Image.LANCZOS); b = io.BytesIO()
            if lama.mode == 'RGBA': f.putalpha(lama.getchannel('A')); f.save(b, 'PNG')
            else: f.save(b, 'JPEG', quality=90)
            b.seek(0); _, rid = s.part.get_or_add_image_part(b); sh._element.blipFill.find(A + 'blip').set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', rid)

    def halaman(self, bagian, judul, ik, sumber):
        s = self.P.slides.add_slide(self.ISI.slide_layout)
        for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
        bg = self.ISI._element.cSld.bg
        if bg is not None: s._element.cSld.insert(0, copy.deepcopy(bg))
        ikj = getattr(self, 'ikon_judul', True); xj = 81.2 if ikj else 43.2   # ikon_judul=False: tanpa ikon di judul (pemilik 17 Des 2026, paparan NTT)
        if ikj: ikon(s, ik, 43.2, 41, 30)

        def rapat(t):
            for k in self.rekat: t = t.replace(k, k.replace(' ', '\u00a0'))
            return t
        judul = [((' ' if t[:1] == ' ' else '') + t.strip().replace(' ', '\u00a0') if o else rapat(t), o) for t, o in judul]
        n = baris_teks(''.join(t for t, _ in judul), 668 + 81.2 - xj, 22, True); assert n <= 2, ('judul lebih dari 2 baris', n, judul)
        teks(s, xj, 23.5, 668.1 + 81.2 - xj, 65, [(t, ORANYE if o else INK, True) for t, o in judul], 22, bungkus=True, sp=.95)
        garis(s, 43.2, 95, 916.8, 95, INK, .9); garis(s, 43.2, 507.6, 916.8, 507.6, INK, .9)
        for b, *k in self.logo: s.shapes.add_picture(io.BytesIO(b), *k)
        bulat(s, 43.2, 512.6, 873.6, 23.4, NAVY, 4); kotak(s, 51.2, 519.1, 3, 10.4, '4F9BE0')
        t = teks(s, 59.2, 512.6, 575, 23.4, [('Sumber: ', 'FFFFFF', True), (sumber, 'FFFFFF', False)], 8.6); t.text_frame.paragraphs[0].runs[1].font.italic = True
        assert lebar('Sumber: ', 8.6) + lebar(sumber, 8.6, False) < 572, ('sumber terlalu panjang', sumber)
        teks(s, 640, 512.6, 213.6, 23.4, '© 2026 Badan Nasional Penanggulangan Bencana', 9.2, 'B8C2CF', al='r')
        s._no = teks(s, 873.6, 512.6, 35.2, 23.4, '0', 9.5, 'FFFFFF', True, 'r')
        garis(s, 43.2, 17, 916.8, 17); tab = []
        lt = 873.6 / len(self.bag)
        for i, b in enumerate(self.bag):
            x = 43.2 + i * lt; on = i == bagian
            tab.append(teks(s, x, 2, lt, 14, [(f'0{i + 1}  ', ORANYE if on else ABU, True), (b, INK if on else ABU, on)], 8.6, al='c'))
            if on: kotak(s, x + 6, 15.8, lt - 12, 2.5, ORANYE)
        self.HAL.append((s, tab)); return s

    def simpan(self, ke, subjek, kunci, pdf=True):
        P = self.P; lst = P.slides._sldIdLst; ids = list(lst); asal, baru = ids[:14], ids[14:]
        DV = [asal[2], asal[4], asal[10]]
        if self.div4: d4 = next(x for x in baru if int(x.get('id')) == self.div4.slide_id); baru.remove(d4); DV.append(d4)
        assert len(baru) == sum(self.isi), (len(baru), self.isi)
        urut = [asal[0]] + ([asal[1]] if self.daftar else []); k = 0
        for dv, n in zip(DV + [None] * (len(self.isi) - len(DV)), self.isi): urut += ([dv] if self.pembatas else []) + baru[k:k + n]; k += n
        urut.append(asal[13])
        for el in asal:
            if el not in urut: P.part.drop_rel(el.rId)
        for el in ids: lst.remove(el)
        for el in urut: lst.append(el)
        SL = list(P.slides); no = {x.slide_id: i for i, x in enumerate(SL)}; pb = [int(r.split('–')[0]) - 1 for r in self.rent]
        for s, _ in self.HAL: s._no.text_frame.paragraphs[0].runs[0].text = str(no[s.slide_id] + 1)
        for i in (((1,) if self.daftar else ()) + (tuple(pb) if self.pembatas else ())):
            for sh in SL[i].shapes:
                if sh.has_text_frame and abs(sh.left / E - 873.6) < 1 and sh.top / E > 505: ganti(sh, str(i + 1))
                if sh.has_text_frame and sh.left / E > 330 and sh.text_frame.text in self.bag:
                    tj = SL[pb[self.bag.index(sh.text_frame.text)]]
                    if SL[i] is not tj: sh.click_action.target_slide = tj
        for s, tab in self.HAL:
            for t, g in zip(tab, pb): t.click_action.target_slide = SL[g]
        for s in SL:  # gelar Kepala BNPB terbaru (pemilik 15 Des 2026)
            for sh in s.shapes:
                if sh.has_text_frame:
                    for q in sh.text_frame.paragraphs:
                        for r in q.runs:
                            if 'TNI Kristomei' in r.text: r.text = r.text.replace('TNI Kristomei', 'TNI Dr. Kristomei')
        P.core_properties.title = self.judul; P.core_properties.subject = subjek; P.core_properties.keywords = kunci; P.core_properties.author = 'BNPB'
        isi = ' '.join(sh.text_frame.text for s in SL for sh in s.shapes if sh.has_text_frame)
        for x in ('Aceh', 'Simeulue', 'Banjir 2025', 'LindungiHutan', '—', '·', *self.bersih): assert x not in isi, ('teks terlarang atau sisa cangkang', x)
        ke = Path(ke).resolve(); ke.mkdir(parents=True, exist_ok=True); f = ke / f'{self.nama}.pptx'; P.save(str(f)); print(f)
        if pdf:
            ps = "$ErrorActionPreference='Stop'; $a=New-Object -ComObject PowerPoint.Application; $p=$a.Presentations.Open($env:PPTX_IN,$true,$false,$false); $p.SaveAs($env:PDF_OUT,32); $p.Close(); if ($a.Presentations.Count -eq 0) { $a.Quit() }"
            subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, env={**os.environ, 'PPTX_IN': str(f), 'PDF_OUT': str(f.with_suffix('.pdf'))}); print(f.with_suffix('.pdf'))
