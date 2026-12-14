"""Paparan Kebencanaan Bengkulu 141226: 16 halaman di cangkang Paparan Kebencanaan Aceh 101226 Revisi 3 (rupa yang dipakai pemilik).

  python buat.py "<folder keluaran>"      -> Paparan Kebencanaan Bengkulu 141226.pptx + .pdf (PowerPoint)

Halaman: sampul, daftar isi, 01 Riwayat Bencana (4-6), 02 Situasi Banjir dan Longsor (8-11), 03 Gempa, Tsunami, dan Karhutla (13-15), penutup.
Sampul, daftar isi, pembatas, dan penutup disalin dari cangkang; halaman isi digambar ulang dengan ukuran huruf dan warna cangkang.
Angka situasi 30 Nov sampai 7 Des (KABUPATEN di bawah) disalin dari WA Koordalops 6 dan 7 Des 2026, WA-nya sendiri tidak disimpan di repo.
Semua jumlah dihitung di sini dari data/*.json, tidak diketik di judul.
"""
import copy, io, json, math, os, subprocess, sys, datetime as dt
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[4]
CANGKANG = SINI.parents[1] / 'kebencanaan-aceh-2026-12-10' / 'Revisi 3' / 'Paparan Kebencanaan Aceh 101226.pptx'
GEO = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/proyek-bnpb/geo/kabupaten'
FONT = AKAR / 'data/laporan-bnpb/generator/font'
NAMA = 'Paparan Kebencanaan Bengkulu 141226'
E = 12700
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
NAVY, INK, TEKS2, ORANYE, MERAH, BIRU = '051C2C', '1A1A1A', '2E3440', 'D9600B', 'C8102E', '1B5A93'
MUDA, GARIS, ABU, LAUT, DARAT = 'EEF5FC', 'BFC5CC', '6B7280', 'F3F5F8', 'DDE3EA'
AIR = ['DCEBF8', '9CC3E6', '4F86C6', '1B5A93', '051C2C']
API = ['FDE8D8', 'F5C39E', 'E88B4B', 'D9600B', '8F3F07']
KOND = {'Sudah surut': ('DCEBF8', BIRU, 'cek-putih'), 'Berangsur surut': ('FBE7D6', 'B84E08', 'banjir-putih'), 'Dalam penanganan': ('F8DDE0', MERAH, 'awas-putih')}
LEVEL = {3: ('F8DDE0', '8F3F07', 'Awas'), 2: ('FBE7D6', 'E8894A', 'Siaga'), 1: ('FDF3E7', 'C98A4B', 'Waspada')}
BULAN = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
BULAN_P = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
HARI = 'Sen Sel Rab Kam Jum Sab Min'.split()

J = lambda n: json.loads((SINI / 'data' / n).read_text(encoding='utf-8'))
rb = lambda n: '–' if n is None else f'{round(n):,}'.replace(',', '.')
koma = lambda x: f'{x:.1f}'.replace('.', ',')
nol = lambda v: v or 0
tgl = lambda s, p=False, th=False: f'{int(s[8:10])} {(BULAN_P if p else BULAN)[int(s[5:7]) - 1]}' + (f' {s[:4]}' if th else '')
baku = lambda k: {'MUKO MUKO': 'Mukomuko', 'MUKOMUKO': 'Mukomuko'}.get(k.upper(), k.title())

# ======================================================================= data
KEJ = J('kejadian_bnpb_2005_2026.json')
for r in KEJ['kejadian']: r['kab'] = baku(r['kab'])
# laporan ganda: (a) tanggal dan kecamatan sama; (b) korban, rumah, kabupaten sama persis pada dua tanggal berdekatan
GANDA = {('2026-04-04', 'Kota Bengkulu', 'BANJIR'), ('2015-12-06', 'Bengkulu Utara', 'TANAH LONGSOR')}
semua, n_ganda = [], 0
lihat = set()
for r in KEJ['kejadian']:
    if (r['tanggal'], r['kab'], r['jenis']) in GANDA: n_ganda += 1; continue
    kunci = (r['tanggal'], r['kab'], r['jenis'], tuple(sorted(r['kec'] or [])))
    if kunci in lihat and r['kec']:   # Bengkulu Tengah 5 Apr 2026 tercatat dua kali (231 dan 219 rumah): ambil yang terbesar
        lama = next(x for x in semua if (x['tanggal'], x['kab'], x['jenis'], tuple(sorted(x['kec'] or []))) == kunci)
        lama['terendam'] = max(nol(lama['terendam']), nol(r['terendam'])); n_ganda += 1; continue
    lihat.add(kunci); semua.append(r)
assert n_ganda == 3, n_ganda

JENIS = [('BANJIR', 'Banjir', 'banjir'), ('TANAH LONGSOR', 'Tanah longsor', 'longsor'), ('GEMPABUMI', 'Gempa bumi', 'gempa'), ('CUACA EKSTREM', 'Cuaca ekstrem', 'cuaca-ekstrem'),
         ('GELOMBANG PASANG DAN ABRASI', 'Gelombang pasang dan abrasi', 'gelombang-abrasi')]
KOLR = ('meninggal', 'hilang', 'luka', 'rumah_rusak', 'terendam')
RIW = {k: {c: sum(nol(r[c]) for r in semua if r['jenis'] == k) for c in KOLR} for k, _, _ in JENIS}
for k in {r['jenis'] for r in semua} - {x[0] for x in JENIS}:   # karhutla dan kekeringan: tanpa korban dan tanpa rumah rusak, tidak ditabelkan
    assert not any(nol(r[c]) for r in semua if r['jenis'] == k for c in KOLR), k
bl = sum(RIW[k][c] for k in ('BANJIR', 'TANAH LONGSOR') for c in ('meninggal', 'hilang'))
pilih = lambda j, a, b, kab=None: [r for r in semua if r['jenis'] == j and a <= r['tanggal'] <= b and (kab is None or r['kab'] == kab)]
jiwa = lambda xs: sum(nol(r['meninggal']) + nol(r['hilang']) for r in xs)
rumah = lambda xs: sum(nol(r['rumah_rusak']) for r in xs)
g07 = pilih('GEMPABUMI', '2007-09-12', '2007-09-12'); b19 = pilih('BANJIR', '2019-04-26', '2019-04-27')
BESAR = [('banjir', 'Banjir 26 sampai 27 April 2019', f'{len({r["kab"] for r in b19})} kabupaten/kota, {rb(rumah(b19))} rumah rusak', jiwa(b19)),
         ('longsor', 'Longsor 2 Desember 2015', f'Bengkulu Utara, {rb(rumah(pilih("TANAH LONGSOR", "2015-12-02", "2015-12-02")))} rumah rusak', jiwa(pilih('TANAH LONGSOR', '2015-12-02', '2015-12-02'))),
         ('gempa', 'Gempa 12 September 2007', f'{len(g07)} kabupaten/kota, {rb(rumah(g07))} rumah rusak', jiwa(g07)),
         ('banjir', 'Banjir 19 Januari 2020', 'Kabupaten Kaur', jiwa(pilih('BANJIR', '2020-01-19', '2020-01-19', 'Kaur'))),
         ('longsor', 'Longsor 28 April 2016', 'Kabupaten Lebong', jiwa(pilih('TANAH LONGSOR', '2016-04-28', '2016-04-28', 'Lebong')))]
assert [x[3] for x in BESAR] == sorted([x[3] for x in BESAR], reverse=True) and BESAR[-1][3] >= 5
per_tgl = Counter()
for r in semua: per_tgl[(r['tanggal'], r['jenis'])] += nol(r['meninggal']) + nol(r['hilang'])
assert sorted([v for v in per_tgl.values() if v >= 5 and v], reverse=True)[:1] and sum(1 for v in per_tgl.values() if v >= 5) == 5 + 1, [(k, v) for k, v in per_tgl.items() if v >= 5]   # banjir 2019 pecah dua tanggal

# per tahun, semua jenis (permintaan pemilik 13 Des 2026): kejadian = baris tabel BNPB, satu per kabupaten/kota terdampak
JT = JENIS + [('KEBAKARAN HUTAN DAN LAHAN', 'Karhutla', 'karhutla'), ('KEKERINGAN', 'Kekeringan', 'kekeringan')]
TH = [str(y) for y in range(2005, 2027)]
NT = {k: [sum(1 for r in semua if r['jenis'] == k and r['tanggal'][:4] == y) for y in TH] for k, _, _ in JT}
NTOT = [sum(v[i] for v in NT.values()) for i in range(len(TH))]
assert sum(NTOT) == len(semua), (sum(NTOT), len(semua))
DT = {c: [sum(sum(nol(r[f]) for f in fs) for r in semua if r['tanggal'][:4] == y) for y in TH] for c, fs in (('jiwa', ('meninggal', 'hilang')), ('rusak', ('rumah_rusak',)), ('rendam', ('terendam',)))}


def penyebab(y, fs):
    """Jenis bencana penyumbang lebih dari separuh dampak tahun itu."""
    c = Counter()
    for r in semua:
        if r['tanggal'][:4] == y: c[r['jenis']] += sum(nol(r[f]) for f in fs)
    k, n = c.most_common(1)[0]; assert n > .5 * sum(c.values()), (y, c); return {'BANJIR': 'banjir', 'TANAH LONGSOR': 'longsor', 'GEMPABUMI': 'gempa'}[k]


# banjir 2026 per kab/kota dan per bulan
B26 = [r for r in semua if r['jenis'] == 'BANJIR' and r['tanggal'] >= '2026']
KB = {}
for r in B26:
    o = KB.setdefault(r['kab'], dict(n=0, akhir='', td=0, rr=0)); o['n'] += 1; o['akhir'] = max(o['akhir'], r['tanggal']); o['td'] += nol(r['terendam']); o['rr'] += nol(r['rumah_rusak'])
URB = sorted(KB, key=lambda k: -KB[k]['td']); td26 = sum(v['td'] for v in KB.values())
BLN = Counter()
for r in B26: BLN[int(r['tanggal'][5:7])] += nol(r['terendam'])

# situasi 30 Nov sampai 5 Des 2026: WA Koordalops 7 Des 2026 (laporan terakhir untuk Bengkulu; laporan 8 sampai 13 Des tidak memuat Bengkulu),
# tanggal dan kecamatan dari tabel kejadian BNPB; ruas Lais-Gunung Selan dari BPBD Provinsi Bengkulu (6 Des 2026)
KABUPATEN = [
    dict(kab='Lebong', bencana='Banjir', tgl='2026-12-04', kec=['Uram Jaya'], kk=1185, ungsi=5, td=730, rr=5, kondisi='Sudah surut',
         ket='Banjir sudah surut. Satu keluarga (5 jiwa) mengungsi ke rumah saudara.',
         rinci=[('rumah-putih', '2 rumah rusak berat dan 3 rumah rusak ringan')]),
    dict(kab='Bengkulu Utara', bencana='Banjir dan longsor', tgl='2026-11-30', kec=['Air Besi', 'Batiknau', 'Air Padang', 'Arga Makmur'], kk=512, ungsi=None, td=512, rr=0,
         status='Tanggap Darurat', akhir='2026-12-16', kondisi='Sudah surut',
         ket='Banjir sudah surut. Longsor berdampak pada 3 ruas jalan provinsi dan 1 ruas jalan nasional. Ruas Lais–Gunung Selan terputus sekitar 100 meter sejak 5 Desember dan masih ditangani.',
         rinci=[('jalan-putih', '3 ruas jalan provinsi dan 1 ruas jalan nasional'), ('sekolah-FFFFFF', '5 fasilitas pendidikan'), ('kesehatan-FFFFFF', '1 fasilitas kesehatan dan 1 fasilitas umum')]),
    dict(kab='Bengkulu Tengah', bencana='Banjir dan longsor', tgl='2026-12-04', kec=['Karang Tinggi', 'Taba Penanjung', 'Pondok Kelapa'], kk=115, ungsi=None, td=113, rr=3, kondisi='Berangsur surut',
         ket='Banjir berangsur surut. Petugas sudah membersihkan material longsor dan akses jalan kembali normal.',
         rinci=[('jalan-putih', '1 akses jalan, sudah kembali normal'), ('rumah-putih', '1 rumah rusak berat dan 2 rumah rusak sedang'), ('longsor-FFFFFF', '2 rumah rawan longsor')]),
    dict(kab='Kepahiang', bencana='Banjir', tgl='2026-12-04', kec=['Seberang Musi', 'Bermani Ilir'], kk=89, ungsi=6, td=87, rr=19, kondisi='Dalam penanganan',
         ket='Petugas masih menangani dampak banjir. Enam jiwa mengungsi dan 30 hektare sawah gagal panen.',
         rinci=[('jembatan-putih', '1 jembatan terdampak'), ('rumah-putih', '2 rumah rusak sedang dan 17 rumah rusak ringan'), ('irigasi-FFFFFF', '30 hektare sawah gagal panen')]),
    dict(kab='Seluma', bencana='Banjir dan longsor', tgl='2026-12-04', kec=['Seluma', 'Lubuk Sandi'], kk=36, ungsi=None, td=36, rr=0, kondisi='Sudah surut',
         ket='Banjir sudah surut. Petugas masih memperbaiki jalan Bengkulu–Manna dan jembatan di Desa Lubuk Terantang–Talang Kebun. BPBD mencatat 300 KK terisolir.',
         rinci=[('jalan-putih', 'Jalan raya Bengkulu–Manna'), ('jembatan-putih', '1 jembatan putus di Desa Lubuk Terantang–Talang Kebun')])]
TERISOLIR = 300
S = {k: sum(nol(o.get(k)) for o in KABUPATEN) for k in ('kk', 'ungsi', 'td', 'rr')}
for o in KABUPATEN:   # rumah terendam dan rusak WA harus sama dengan tabel kejadian BNPB
    r = [x for x in B26 if x['kab'] == o['kab'] and x['tanggal'] == o['tgl']]
    assert len(r) == 1 and nol(r[0]['terendam']) == o['td'] and nol(r[0]['rumah_rusak']) == o['rr'], (o['kab'], r)
n_jalan, n_jemb = 3 + 1 + 1 + 1, 2

# prakiraan 14 sampai 16 Des 2026
ST = J('status_prakiraan.json'); i0 = ST['hari'].index('2026-12-14'); HP = ST['hari'][i0:i0 + 3]
PR = {}
for k, v in ST['kec'].items():
    kb, kc = k.split('|'); kb = baku(kb) if kb.lower() == 'muko muko' else kb
    b, l, h = v['b'][i0:i0 + 3], v['l'][i0:i0 + 3], v['h3d'][i0:i0 + 3]
    o = PR.setdefault(kb, dict(b={1: 0, 2: 0, 3: 0}, l={1: 0, 2: 0, 3: 0}, hari=[0, 0, 0], mm=0, puncak=None, nm=[]))
    if max(b): o['b'][max(b)] += 1
    if max(l): o['l'][max(l)] += 1
    o['hari'] = [max(x, y) for x, y in zip(o['hari'], b)]
    if max(h) > o['mm']: o['mm'], o['puncak'] = max(h), HP[h.index(max(h))]
    if max(b) >= 2: o['nm'].append((-max(b), kc))
TB = {lv: sum(o['b'][lv] for o in PR.values()) for lv in (1, 2, 3)}; TL = {lv: sum(o['l'][lv] for o in PR.values()) for lv in (1, 2, 3)}
URP = sorted(PR, key=lambda k: (-PR[k]['b'][3], -PR[k]['b'][2], -PR[k]['mm']))
JAM = ST['dibuat'][11:16].replace(':', '.')
assert len(PR) == 10

# gempa, tsunami, karhutla, gunung api
RG = J('risiko_gempa.json'); SK = {baku(k) if k == 'Muko Muko' else k: v for k, v in RG['kab'].items()}; URG = sorted(SK, key=lambda k: (-SK[k][0], k))
PROV_G = sorted(RG['prov'].items(), key=lambda x: -x[1][0]); assert PROV_G[0][0] == '75' and PROV_G[1][0] == '17'
KM = {b['tanggal']: b for b in J('gempa_merusak_bmkg.json')['baris']}
GM = [('2000-06-04', 'Bengkulu', 94, 1800 + 10196 + 18378), ('2007-09-12', f'{len(g07)} kabupaten/kota', jiwa(g07), rumah(g07))]
for t_ in ('2016-06-02', '2017-12-06', '2024-03-23', '2025-05-23'):
    x = [r for r in semua if r['jenis'] == 'GEMPABUMI' and r['tanggal'] == t_ and nol(r['rumah_rusak'])]; GM.append((t_, ', '.join(r['kab'] for r in x), jiwa(x), rumah(x)))
assert all(x[3] >= 100 for x in GM) and 'Sedikitnya 94 orang' in KM['2000-06-04']['korban_kerusakan']
g_th = Counter()
for r in semua:
    if r['jenis'] == 'GEMPABUMI': g_th[r['tanggal']] += nol(r['rumah_rusak'])
assert {t for t, v in g_th.items() if v >= 100} == {x[0] for x in GM[1:]}, g_th
RU = [r for r in J('tsunami_runup.json')['runup'] if r['tanggal'] == '2007-09-12' and r['tinggi_m']]
KT = J('tsunami_katalog_bmkg.json')['baris']
KH = J('karhutla.json'); KHK = {baku(k) if k == 'Muko Muko' else k: v for k, v in KH['kab'].items()}; URK = sorted(KHK, key=lambda k: -KHK[k]['luas'])
assert sum(v['hotspot'] for v in KHK.values()) == KH['hotspot_prov']
GA = J('gunungapi.json')['gunung']; assert len(GA) == 1 and GA[0]['nama'] == 'Kaba' and GA[0]['level'] == 1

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


ikon_p = lambda n: str(SINI / 'ikon' / (n if n.endswith('.png') else n + '.png'))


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


def tabel(s, x, y, w, kol, br, tinggi, total=None, kepala=16.6, nomor=False, pita=True):
    """kol: [(kepala, bobot, rata)]; sel: teks | (teks, warna, tebal) | callable(s, x, y, w, h). Kepala selalu rata tengah."""
    tb = sum(k[1] for k in kol); ls = [w * k[1] / tb for k in kol]; xs = [x + sum(ls[:i]) for i in range(len(ls))]
    th = tinggi if isinstance(tinggi, list) else [tinggi] * len(br)
    if pita: kotak(s, x, y + kepala, ls[0], sum(th), MUDA)
    bulat(s, x, y, w, kepala, NAVY, 3)
    for k, cx, lw in zip(kol, xs, ls): teks(s, cx + 2, y, lw - 4, kepala, k[0].upper(), 7.5, 'FFFFFF', True, 'c', spc=40)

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
def geo():
    G = {}
    for kd in ('13', '15', '16', '17', '18'):
        for f in json.loads((GEO / f'{kd}.json').read_text(encoding='utf-8'))['features']:
            n = f['properties']['kab']; n = 'Mukomuko' if n == 'Muko Muko' else n
            g = f['geometry']; G[(kd, n)] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    return G


GEOM = geo()
LUAS = lambda r: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2


def pusat(n):
    r = max((p[0] for p in GEOM[('17', n)]), key=LUAS); a2 = cx = cy = 0
    for p, q in zip(r, r[1:] + r[:1]):
        c = p[0] * q[1] - q[0] * p[1]; a2 += c; cx += (p[0] + q[0]) * c; cy += (p[1] + q[1]) * c
    return cx / (3 * a2), cy / (3 * a2)


class Peta:
    def __init__(self, s, x, y, w, h, warna, geser=0.0, enggano_warna=DARAT):   # Enggano diwarnai menurut datanya sendiri, bukan warna Bengkulu Utara
        self.s, self.x, self.y, self.w, self.h = s, x, y, w, h
        lon0, lon1, lat0, lat1 = 100.95, 103.85, -5.02, -2.24
        self.sk = min(w * .98 / (lon1 - lon0), h * .95 / (lat1 - lat0)); self.cx, self.cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2; self.geser = geser
        Z = 6; im = Image.new('RGB', (int(w * Z), int(h * Z)), '#' + LAUT); d = ImageDraw.Draw(im); enggano = []
        for tahap in (0, 1):
            for (kd, n), P in GEOM.items():
                if (kd == '17') != bool(tahap): continue
                for p in P:
                    if kd == '17' and max(b for _, b in p[0]) < -5.15: enggano.append(p[0]); continue
                    q = [((self.X(a) - x) * Z, (self.Y(b) - y) * Z) for a, b in p[0]]
                    if len(q) > 2: d.polygon(q, fill='#' + (warna.get(n, DARAT) if tahap else 'E9EDF2'), outline='#FFFFFF', width=Z // 2 + 1)
        iw, ih = 80, 47; ix, iy = w / 2 - 98 + geser, h - ih - 6; u = max(enggano, key=LUAS); ex, ey = (min(a for a, _ in u) + max(a for a, _ in u)) / 2, (min(b for _, b in u) + max(b for _, b in u)) / 2
        d.rectangle([ix * Z, iy * Z, (ix + iw) * Z, (iy + ih) * Z], fill='#FFFFFF', outline='#BFC5CC', width=4)
        for r in enggano:
            if len(r) > 2: d.polygon([((ix + iw / 2 + (a - ex) * self.sk) * Z, (iy + 17 - (c - ey) * self.sk) * Z) for a, c in r], fill='#' + enggano_warna, outline='#FFFFFF', width=2)
        b = io.BytesIO(); im.resize((int(w * Z / 1.5), int(h * Z / 1.5)), Image.LANCZOS).save(b, 'PNG'); b.seek(0)
        s.shapes.add_picture(b, pt(x), pt(y), pt(w), pt(h))
        teks(s, x + ix, y + iy + ih - 13, iw, 11, 'Pulau Enggano', 7.5, TEKS2, False, 'c')

    def X(self, lon): return self.x + self.w / 2 + (lon - self.cx) * self.sk + self.geser
    def Y(self, lat): return self.y + self.h / 2 - (lat - self.cy) * self.sk

    def label(self, L, h=21.2, pos=None):
        """L: [(kab, teks nilai, warna, ikon, 'l'|'r', [baris kecil])]; disebar rata di tiap sisi, urut lintang."""
        for sisi in 'lr':
            G = sorted([a for a in L if a[4] == sisi], key=lambda a: self.Y(self.titik(a)[1]))
            if not G: continue
            ext = [h + (11 if a[5] else 0) for a in G]; ys = [self.Y(self.titik(a)[1]) - h / 2 for a in G]
            if pos: G.sort(key=lambda a: pos[a[0]]); ext = [h + (11 if a[5] else 0) for a in G]; ys = [self.y + pos[a[0]] * self.h for a in G]
            for i, a in enumerate(G): ys[i] = min(max(ys[i], self.y + 6), self.y + self.h - ext[i] - 6)
            for i in range(1, len(G)): ys[i] = max(ys[i], ys[i - 1] + ext[i - 1] + 7)
            lebih = ys[-1] + ext[-1] + 6 - (self.y + self.h)
            if lebih > 0:
                ys[-1] -= lebih
                for i in range(len(G) - 2, -1, -1): ys[i] = min(ys[i], ys[i + 1] - ext[i] - 7)
            for a, y in zip(G, ys):
                n, v, wn, ik, _, kecil = a[:6]; w = 21.2 + lebar(n, 9.19) + lebar('  ' + v, 9.19) + 10
                x = self.x + 5 if sisi == 'l' else self.x + self.w - 5 - w
                lo, la = self.titik(a); ax, ay = self.X(lo), self.Y(la)
                garis(self.s, x + w if sisi == 'l' else x, y + h / 2, ax, ay, TEKS2, .6); elips(self.s, ax - 2.2, ay - 2.2, 4.4, 'FFFFFF', garis=NAVY, tebal=.9)
                bulat(self.s, x, y, w, h, 'FFFFFF', h / 2, garis=wn, tebal=.9, bayang=True); ikon(self.s, ik, x + 2.8, y + 2.8, 15.6, wn)
                teks(self.s, x + 21.2, y, w - 24, h, [(n, INK, True), ('  ' + v, NAVY, True)], 9.19)
                if kecil: teks(self.s, x + 4, y + h + 1, w - 8 if lebar(kecil, 7.6, False) < w - 8 else lebar(kecil, 7.6, False) + 2, 10, kecil, 7.6, TEKS2) if sisi == 'l' else \
                    teks(self.s, x + w - 6 - lebar(kecil, 7.6, False), y + h + 1, lebar(kecil, 7.6, False) + 2, 10, kecil, 7.6, TEKS2)

    @staticmethod
    def titik(a): return a[6] if len(a) > 6 else pusat(a[0])


def legenda(s, x, w, y, judul, kelas):
    """Legenda kelas warna, rata tengah (pemilik 1 Des 2026)."""
    lw = max(lebar(t, 7.5, False) for _, t in kelas) + 10; tot = lw * len(kelas); x0 = x + (w - tot) / 2
    teks(s, x, y, w, 12, judul, 8.6, NAVY, True, 'c')
    for i, (c, t) in enumerate(kelas):
        kotak(s, x0 + i * lw, y + 15, lw - 1.2, 5, c); teks(s, x0 + i * lw, y + 21, lw - 1.2, 10.5, t, 7.5, TEKS2, False, 'c')


kelas = lambda v, amb: sum(v >= a for a in amb)


def nm_kelas(amb, satuan=''):
    return [f'kurang dari {rb(amb[0])}'] + [f'{rb(a)} sampai {rb(b - 1)}' for a, b in zip(amb, amb[1:])] + [f'{rb(amb[-1])} atau lebih']


# ======================================================================= cangkang
P = Presentation(str(CANGKANG)); L = list(P.slides); ISI = L[3]
BAG = ['Riwayat Bencana', 'Situasi Banjir dan Longsor', 'Gempa, Tsunami, dan Karhutla']
RENT = ['3–6', '7–11', '12–15']


def ganti(sh, t):
    p = sh.text_frame.paragraphs[0]; p.runs[0].text = t
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    for br in p._p.findall(A + 'br'): p._p.remove(br)
    for q in sh.text_frame.paragraphs[1:]: q._p.getparent().remove(q._p)


# sampul: judul tiga baris seperti sampul Sumatera Barat 231126
nm = {sh.name: sh for sh in L[0].shapes}
jd = nm['TextBox 7']; assert jd.text_frame.text.split() == ['Paparan', 'Kebencanaan', 'Aceh'], jd.text_frame.text
p0 = jd.text_frame.paragraphs[0]; r0 = copy.deepcopy(p0.runs[0]._r)
for el in list(p0._p):
    if el.tag in (A + 'r', A + 'br'): p0._p.remove(el)
for q in jd.text_frame.paragraphs[1:]: q._p.getparent().remove(q._p)
ujung = p0._p.find(A + 'endParaRPr')
for i, k in enumerate(('Paparan', 'Kebencanaan', 'Bengkulu')):
    r = copy.deepcopy(r0); r.find(A + 't').text = k
    for el in ([p0._p.makeelement(A + 'br', {})] if i else []) + [r]: (ujung.addprevious(el) if ujung is not None else p0._p.append(el))
jd.top, jd.height = pt(160.2), pt(161.5)
for sh in L[0].shapes:
    if sh.name in ('Connector 8', 'Penyaji'): sh.top = Emu(sh.top + pt(26))

# daftar isi dan pembatas
lama = {'Banjir 2025': BAG[0], 'Situasi Banjir Terkini': BAG[1], 'Bencana Lain': BAG[2], '3–4': RENT[0], '5–10': RENT[1], '11–13': RENT[2], 'Paparan Kebencanaan Aceh': 'Paparan Kebencanaan Bengkulu'}
for s in (L[1], L[2], L[4], L[10]):
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text in lama:
            ganti(sh, lama[sh.text_frame.text])
            if sh.name == 'TextBox 11': sh.text_frame.word_wrap = True

KEPALA = {sh.name: sh for sh in ISI.shapes}
LOGO = [(sh.image.blob, sh.left, sh.top, sh.width, sh.height) for sh in (KEPALA['Picture 7'], KEPALA['Picture 8'])]
HAL = []


def halaman(bagian, judul, ik, sumber):
    s = P.slides.add_slide(ISI.slide_layout)
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    bg = ISI._element.cSld.bg
    if bg is not None: s._element.cSld.insert(0, copy.deepcopy(bg))
    ikon(s, ik, 43.2, 41, 30)
    judul = [((' ' if t[:1] == ' ' else '') + t.strip().replace(' ', '\u00a0') if o else t.replace('Kota Bengkulu', 'Kota\u00a0Bengkulu').replace('Bengkulu Utara', 'Bengkulu\u00a0Utara').replace('Gunung Kaba', 'Gunung\u00a0Kaba').replace('4 Juni', '4\u00a0Juni').replace('12 September', '12\u00a0September'), o) for t, o in judul]   # angka tidak terpisah dari satuannya
    n = baris_teks(''.join(t for t, _ in judul), 668, 22, True); assert n <= 2, ('judul lebih dari 2 baris', n, judul)
    teks(s, 81.2, 23.5, 668.1, 65, [(t, ORANYE if o else INK, True) for t, o in judul], 22, bungkus=True, sp=.95)
    garis(s, 43.2, 95, 916.8, 95, INK, .9); garis(s, 43.2, 507.6, 916.8, 507.6, INK, .9)
    for b, *k in LOGO: s.shapes.add_picture(io.BytesIO(b), *k)
    bulat(s, 43.2, 512.6, 873.6, 23.4, NAVY, 4); kotak(s, 51.2, 519.1, 3, 10.4, '4F9BE0')
    t = teks(s, 59.2, 512.6, 575, 23.4, [('Sumber: ', 'FFFFFF', True), (sumber, 'FFFFFF', False)], 8.6); t.text_frame.paragraphs[0].runs[1].font.italic = True
    assert lebar('Sumber: ', 8.6) + lebar(sumber, 8.6, False) < 572, ('sumber terlalu panjang', sumber)
    teks(s, 640, 512.6, 213.6, 23.4, '© 2026 Badan Nasional Penanggulangan Bencana', 9.2, 'B8C2CF', al='r')
    s._no = teks(s, 873.6, 512.6, 35.2, 23.4, '0', 9.5, 'FFFFFF', True, 'r')
    garis(s, 43.2, 17, 916.8, 17); s_tab = []
    for i, b in enumerate(BAG):
        x = 43.2 + i * 291.2; on = i == bagian
        b = b[:1] + b[1:].lower() if i else 'Riwayat bencana'
        s_tab.append(teks(s, x, 2, 291.2, 14, [(f'0{i + 1}  ', ORANYE if on else ABU, True), (b, INK if on else ABU, on)], 8.6, al='c'))
        if on: kotak(s, x + 6, 15.8, 279.2, 2.5, ORANYE)
    HAL.append((s, s_tab)); return s


# ======================================================================= 4. riwayat
S_B = 'Data Bencana Indonesia BNPB (gis.bnpb.go.id), 13 Des 2026'
s = halaman(0, [('Banjir dan longsor sejak 2005 menyebabkan', 0), (f' {rb(bl)} orang', 1), (' meninggal dan hilang; gempa 12 September 2007 merusak', 0), (f' {rb(rumah(g07))} rumah', 1)], 'ringkasan', S_B)
panel(s, 43.2, 541.6, 'Dampak per jenis bencana, 2005 sampai 2026', 'data')


def sel_jenis(nama, ik):
    def f(s, x, y, w, h): ikon(s, ik, x + 8, y + h / 2 - 11, 22); teks(s, x + 38, y, w - 40, h, nama, 9.19, INK, True, bungkus=lebar(nama, 9.19) > w - 42)
    return f


br = [[sel_jenis(n, ik)] + [rb(RIW[k][c]) if RIW[k][c] else '–' for c in KOLR] for k, n, ik in JENIS]
tabel(s, 53.2, 145, 521.6, [('Jenis bencana', 1.75, 'l'), ('Meninggal', .95, 'c'), ('Hilang', .75, 'c'), ('Luka', .75, 'c'), ('Rumah rusak', 1.05, 'c'), ('Rumah terendam', 1.2, 'c')], br, 60,
      ['Jumlah'] + [rb(sum(RIW[k][c] for k in RIW)) for c in KOLR])
panel(s, 595.6, 321.2, 'Meninggal dan hilang 5 jiwa atau lebih', 'ringkasan')
for i, (ik, j, k, n) in enumerate(BESAR):
    y = 150 + i * 69; ikon(s, ik, 605.6, y + 8.8, 41.4, 'E6EAF0', .55)
    teks(s, 661, y + 8, 180, 20, j, 12.5, INK, True); teks(s, 661, y + 30, 185, 18, k, 10, TEKS2)
    teks(s, 838, y + 12, 44, 30, rb(n), 18, NAVY, True, 'r'); teks(s, 886, y + 17.5, 22, 24, 'jiwa', 8.5, TEKS2)
    if i < 4: garis(s, 605.6, y + 64, 906.8, y + 64)

# ======================================================================= 5. kejadian dan dampak per tahun
WJ = {'BANJIR': BIRU, 'TANAH LONGSOR': '8F3F07', 'CUACA EKSTREM': '9CC3E6', 'GEMPABUMI': NAVY, 'KEBAKARAN HUTAN DAN LAHAN': 'E88B4B', 'KEKERINGAN': 'F0CFA0', 'GELOMBANG PASANG DAN ABRASI': '8A94A3'}
puncak = max(NTOT); th_p = [y for y, n in zip(TH, NTOT) if n == puncak]; assert th_p == ['2021', '2022'], th_p
ij, ir = DT['jiwa'].index(max(DT['jiwa'])), DT['rusak'].index(max(DT['rusak'])); pj, pr_ = penyebab(TH[ij], ('meninggal', 'hilang')), penyebab(TH[ir], ('rumah_rusak',))
s = halaman(0, [('Bencana terbanyak tercatat pada 2021 dan 2022,', 0), (f' {puncak} kejadian', 1), (' per tahun; dampak terbesar akibat', 0), (f' {pr_} {TH[ir]}', 1), (' dan', 0), (f' {pj} {TH[ij]}', 1)], 'kalender', S_B)
X0, XW = 163.2, 743.6; LG = XW / len(TH)
panel(s, 43.2, 873.6, 'Kejadian bencana per tahun, 2005 sampai 13 Desember 2026', 'data')
teks(s, 600, 101, 306.8, 36, 'Dihitung per kabupaten/kota terdampak', 8.6, TEKS2, al='r')
urj = sorted(JT, key=lambda j: -sum(NT[j[0]])); lbl = [(WJ[k], n) for k, n, _ in urj]; wt = sum(lebar(n, 8.4, False) + 14 + 18 for _, n in lbl) - 18; xl = 480 - wt / 2
for c, n in lbl: kotak(s, xl, 143.5, 9, 9, c); teks(s, xl + 14, 141, lebar(n, 8.4, False) + 4, 14, n, 8.4, TEKS2); xl += lebar(n, 8.4, False) + 32
teks(s, 53.2, 160, 104, 98, 'Jumlah kejadian', 9.8, INK, True, bungkus=True)
kolom(s, X0, 158, XW, 112, TH, [(n, NT[k]) for k, n, _ in urj], [WJ[k] for k, _, _ in urj], puncak * 1.17, sumbu=14, jumlah=NTOT)
panel(s, 43.2, 873.6, 'Dampak per tahun, 2005 sampai 13 Desember 2026', 'ringkasan', y=270)
YD, HD, GB = 310, 58, 5   # GB: jarak puncak bidang ke garis pemisah baris
for i, (c, j, sat, wn, mk, tanda) in enumerate((('jiwa', 'Meninggal dan hilang', 'jiwa', MERAH, 31 * 1.36, ('2007', '2015', '2019')), ('rusak', 'Rumah rusak', 'unit', ORANYE, 2056 * 1.36, ('2019',)), ('rendam', 'Rumah terendam', 'unit', BIRU, 16457 * 1.36, ()))):
    y = YD + i * HD; akhir = i == 2; v = DT[c]
    if i: garis(s, 53.2, y - .5, 906.8, y - .5)
    teks(s, 53.2, y + 12, 108, 18, j, 9.8, INK, True); teks(s, 53.2, y + 28, 100, 12, sat, 8.6, TEKS2)
    ch = kolom(s, X0, y + GB, XW, HD - GB + (14 if akhir else 0), TH, [(j, v)], [wn], mk, sumbu=14 if akhir else 0)
    assert all(a <= mk for a, t_ in zip(v, TH) if (c, t_) != ('rusak', TH[ir])), (c, v)
    for t_ in tanda:   # nama bencana penyebab di samping angka puncak
        k = TH.index(t_); ang = rb(v[k]); teks(s, X0 + (k + .5) * LG + lebar(ang, 8.2) / 2 + 3, y + GB + (HD - GB) * (1 - v[k] / mk) - 14.6, 44, 11, penyebab(t_, {'jiwa': ('meninggal', 'hilang'), 'rusak': ('rumah_rusak',)}[c]), 8.2, TEKS2)
    if c == 'rusak':   # batang 2007 melampaui skala: dipotong dengan tanda putus, angkanya ditulis di samping
        ch.plots[0].series[0].points[ir].data_label.has_text_frame = True; ch.plots[0].series[0].points[ir].data_label.text_frame.text = ' '
        xb = X0 + (ir + .5) * LG; bw = LG / 1.45
        for d in (0, 4.5): garis(s, xb - bw / 2 - 2, y + 22 + d, xb + bw / 2 + 2, y + 17 + d, 'FFFFFF', 1.8)
        teks(s, xb + bw / 2 + 5, y + 5, 110, 12, [(rb(v[ir]), NAVY, True), (f'  {pr_}', TEKS2, False)], 8.2); teks(s, xb + bw / 2 + 5, y + 16, 110, 11, 'batang dipotong', 7.5, TEKS2, it=True)
assert sum(DT['jiwa']) == sum(RIW[k][c] for k in RIW for c in ('meninggal', 'hilang')) and sum(DT['rusak']) == sum(RIW[k]['rumah_rusak'] for k in RIW) and sum(DT['rendam']) == sum(RIW[k]['terendam'] for k in RIW)

# ======================================================================= 6. banjir 2026
AB = [100, 500, 1000, 3000]
s = halaman(0, [('Banjir 2026 merendam', 0), (f' {rb(td26)} rumah', 1), (f' di {len(KB)} kabupaten/kota; {URB[0]} mencatat jumlah terbanyak,', 0), (f' {rb(KB[URB[0]]["td"])} rumah', 1)], 'banjir', S_B)
panel(s, 43.2, 541.6, 'Rumah terendam per kabupaten/kota, 2026', 'wilayah')
m = Peta(s, 53.2, 145, 521.6, 243, {k: AIR[kelas(KB[k]['td'], AB)] for k in KB})
SISI = {'Mukomuko': 'l', 'Bengkulu Utara': 'l', 'Kota Bengkulu': 'l', 'Seluma': 'l', 'Bengkulu Selatan': 'r', 'Kaur': 'r', 'Lebong': 'r', 'Rejang Lebong': 'r', 'Kepahiang': 'r', 'Bengkulu Tengah': 'r'}
m.label([(k, rb(KB[k]['td']), {0: '4F86C6', 1: '4F86C6'}.get(kelas(KB[k]['td'], AB), AIR[kelas(KB[k]['td'], AB)]), 'banjir', SISI[k], '') for k in KB])
legenda(s, 53.2, 521.6, 391, 'Rumah terendam', list(zip([DARAT] + AIR, ['tidak ada laporan'] + nm_kelas(AB))))
panel(s, 595.6, 321.2, 'Kejadian banjir 2026', 'banjir')
tabel(s, 605.6, 145, 301.2, [('Kab/kota', 1.85, 'l'), ('Kejadian', .85, 'c'), ('Terakhir', .85, 'c'), ('Terendam', .9, 'c'), ('Rusak', .62, 'c')],
      [[k, str(KB[k]['n']), tgl(KB[k]['akhir']), rb(KB[k]['td']), rb(KB[k]['rr'] or None)] for k in URB], 38, ['Jumlah', str(len(B26)), '', rb(td26), rb(sum(v['rr'] for v in KB.values()))], nomor=True)
strip(s, 'Rumah terendam per bulan', [('kalender', f'{BULAN_P[b - 1]}', f'{rb(v)} rumah') for b, v in sorted(BLN.items())])
assert sum(BLN.values()) == td26

# ======================================================================= 8. ringkasan situasi
S_K = 'Laporan Dit. Koordalops BNPB, 30 Nov s.d. 13 Des 2026'; S_P = f'ECMWF IFS, GloFAS, InaRISK BNPB, 13 Des 2026 {JAM} WIB'
s = halaman(1, [('Banjir dan longsor melanda', 0), (f' {len(KABUPATEN)} kabupaten', 1), (' (', 0), (f'{rb(S["kk"])} KK', 1), ('); tanggap darurat Bengkulu Utara berlaku sampai', 0), (' 16 Desember 2026', 1)], 'banjir', f'{S_K}; {S_P}')
UB = [(str(len(KABUPATEN)), 'Kabupaten terdampak', 'EEF3F9', NAVY, 'radius-putih'), (rb(S['kk']), 'KK terdampak', 'EEF3F9', NAVY, 'rumah-putih'),
      (rb(TERISOLIR), 'KK terisolir di Seluma', KOND['Dalam penanganan'][0], MERAH, 'jalan-putih'), (rb(S['ungsi']), 'Jiwa mengungsi', 'EEF3F9', NAVY, 'tenda-putih'),
      (rb(S['td']), 'Rumah terendam', 'EEF3F9', NAVY, 'banjir-putih'), ('–', 'Korban jiwa, belum ada laporan', KOND['Dalam penanganan'][0], MERAH, 'hati-putih'),
      (rb(TB[2] + TB[3]), 'Kecamatan prakiraan banjir Siaga dan Awas', LEVEL[2][0], LEVEL[2][1], 'awas-putih'), (rb(TB[1]), 'Kecamatan prakiraan banjir Waspada', LEVEL[1][0], LEVEL[1][1], 'hujan-putih')]
for i, (n, k, isi, tg, ik) in enumerate(UB):
    x, y = 43.2 + (i % 4) * 219.6, 104.4 + (i // 4) * 47.5
    bulat(s, x, y, 214.6, 43.2, isi, 4); ikon(s, ik, x + 8.6, y + 7.3, 28.5, tg, .6)
    teks(s, x + 45.8, y + 2.9, 164, 24.2, n, 17, tg, True); teks(s, x + 45.8, y + 25.1, 166, 14.7, k, 8, INK)


def sel_pil(t, isi, tg, ik=None): return lambda s, x, y, w, h: pil(s, x + w / 2, y + h / 2, t, isi, tg, ik)


def sel_level(lv): return sel_pil(LEVEL[lv][2], LEVEL[lv][0], {3: '8F3F07', 2: 'B84E08', 1: '9A5B1E'}[lv], {3: 'awas-putih', 2: 'banjir-putih', 1: 'hujan-putih'}[lv]) if lv else '–'


br = [[o['kab'], o['bencana'], tgl(o['tgl']), ', '.join(o['kec']), rb(o['kk']), rb(o['ungsi']), sel_pil(o['status'], 'F8DDE0', MERAH) if o.get('status') else '–', tgl(o['akhir'], th=True) if o.get('akhir') else '–',
       sel_pil(o['kondisi'], *KOND[o['kondisi']]), sel_level(max(PR[o['kab']]['hari']))] for o in KABUPATEN]
tabel(s, 43.2, 205.9, 873.6, [('Kabupaten', 1.15, 'l'), ('Bencana', 1.2, 'c'), ('Mulai', .62, 'c'), ('Kecamatan', 1.65, 'c'), ('KK', .6, 'c'), ('Mengungsi', .75, 'c'), ('Status darurat', 1.15, 'c'), ('Berakhir', .85, 'c'),
      ('Kondisi banjir, 7 Des', 1.3, 'c'), ('Prakiraan banjir', 1.0, 'c')], br, 49.5, [f'Jumlah {len(KABUPATEN)} kabupaten', '', '', f'{sum(len(o["kec"]) for o in KABUPATEN)} kecamatan', rb(S['kk']), rb(S['ungsi']), '', '', '', ''])

# ======================================================================= 9. kondisi per kabupaten
hit = Counter(o['kondisi'] for o in KABUPATEN)
s = halaman(1, [('Per 7 Desember, banjir sudah surut di', 0), (f' {hit["Sudah surut"]} kabupaten', 1), ('; longsor memutus jalan provinsi Lais–Gunung Selan sekitar', 0), (' 100 meter', 1)], 'longsor',
            f'{S_K}; BPBD Provinsi Bengkulu, 6 Des 2026')
panel(s, 43.2, 400, 'Kondisi banjir per kabupaten, 7 Desember 2026', 'wilayah')
m = Peta(s, 53.2, 145, 380, 300, {o['kab']: {'Sudah surut': BIRU, 'Berangsur surut': 'E8894A', 'Dalam penanganan': MERAH}[o['kondisi']] for o in KABUPATEN}, geser=12)
SIS8 = {'Bengkulu Utara': 'l', 'Seluma': 'l', 'Bengkulu Tengah': 'l', 'Lebong': 'r', 'Kepahiang': 'r'}
m.label([(o['kab'], o['kondisi'], KOND[o['kondisi']][1], KOND[o['kondisi']][2], SIS8[o['kab']], '') for o in KABUPATEN], pos={'Bengkulu Utara': .50, 'Bengkulu Tengah': .61, 'Seluma': .72, 'Lebong': .05, 'Kepahiang': .30})
for i, k in enumerate(KOND):
    x = 53.2 + i * 128; isi, tg, ik = KOND[k]; bulat(s, x, 453, 124, 43.2, isi, 4); ikon(s, ik, x + 8, 460.3, 28.5, tg, .6)
    teks(s, x + 43, 456, 78, 22, str(hit[k]), 17, tg, True); teks(s, x + 43, 477, 80, 14.7, k, 8, INK)
panel(s, 463.2, 453.6, 'Perkembangan penanganan, laporan 7 Desember 2026', 'tanggap-darurat')
th = [13 * max(2, baris_teks(o['ket'], 453.6 * 2.9 / 4 * .965 - 22, 9.19)) + 22 for o in KABUPATEN]; sisa = (496.2 - 145 - 16.6 - sum(th)) / len(th); th = [h + min(sisa, 14) for h in th]


def sel_ket(t):
    def f(s, x, y, w, h): n = baris_teks(t, w - 16, 9.8); teks(s, x + 8, y, w - 16, h, t, 9.8, INK, False, 'j' if n >= 3 else 'l', bungkus=True, sp=1.08)
    return f


tabel(s, 473.2, 145, 433.6, [('Kabupaten', 1.1, 'l'), ('Perkembangan', 2.9, 'l')], [[o['kab'], sel_ket(o['ket'])] for o in KABUPATEN], th)

# ======================================================================= 10. kerusakan
s = halaman(1, [('Banjir merendam', 0), (f' {rb(S["td"])} rumah', 1), (', merusak', 0), (f' {rb(S["rr"])} rumah', 1), (', dan memutus', 0), (' 1 jembatan', 1), (' di Seluma;', 0), (f' {n_jalan} ruas jalan', 1), (' ikut terdampak', 0)], 'rumah', f'{S_K}; Data Bencana Indonesia BNPB, 13 Des 2026')
panel(s, 43.2, 420, 'Rumah terendam dan rumah rusak per kabupaten', 'rumah')
mx = max(o['td'] for o in KABUPATEN); hb = 57.5
for i, o in enumerate(sorted(KABUPATEN, key=lambda o: -o['td'])):
    y = 152 + i * hb; teks(s, 53.2, y, 92, hb, o['kab'], 10.5, INK, True)
    w = 215 * o['td'] / mx; kotak(s, 150, y + 11, w, 18, BIRU); teks(s, 150 + w + 6, y + 11, 60, 18, rb(o['td']), 11, BIRU, True)
    if o['rr']: kotak(s, 150, y + 32, max(2, 215 * o['rr'] / mx), 12, ORANYE)
    teks(s, 150 + (max(2, 215 * o['rr'] / mx) + 6 if o['rr'] else 6), y + 32, 120, 12, f'{o["rr"]} rusak' if o['rr'] else 'tidak ada laporan rumah rusak', 8.6, ORANYE if o['rr'] else ABU, bool(o['rr']))
garis(s, 150, 152, 150, 152 + 5 * hb, GARIS, .75)
bulat(s, 53.2, 446, 400, 21, NAVY, 3); teks(s, 63.2, 446, 80, 21, 'Jumlah', 9.19, 'FFFFFF', True); teks(s, 150, 446, 250, 21, f'{rb(S["td"])} rumah terendam, {rb(S["rr"])} rumah rusak', 9.19, 'FFFFFF', True)
for i, (c, t) in enumerate(((BIRU, 'Rumah terendam'), (ORANYE, 'Rumah rusak'))):
    x = 253.2 - 95 + i * 105; kotak(s, x, 478.5, 9, 9, c); teks(s, x + 14, 476, 85, 14, t, 8.6, TEKS2)
panel(s, 483.2, 433.6, 'Rincian kerusakan', 'infrastruktur')
uj = [len(o['rinci']) for o in KABUPATEN]; un = min(30, (467 - 145 - 16.6 - 24) / sum(max(1.35, u) for u in uj))


def sel_rinci(d):
    def f(s, x, y, w, h):
        y0 = y + (h - len(d) * un) / 2
        for i, (ik, t) in enumerate(d):
            cw = {'jalan-putih': ORANYE, 'jembatan-putih': '8F3F07', 'rumah-putih': BIRU}.get(ik, NAVY)
            ikon(s, ik, x + 8, y0 + i * un + un / 2 - 7.5, 15, cw, .6); teks(s, x + 30, y0 + i * un, w - 34, un, t, 9.6, INK)
    return f


tabel(s, 493.2, 145, 413.6, [('Kabupaten', 1.0, 'l'), ('Kerusakan yang dilaporkan', 2.6, 'l')], [[o['kab'], sel_rinci(o['rinci'])] for o in KABUPATEN], [max(1.35, u) * un for u in uj],
      ['Jumlah', f'{n_jalan} ruas jalan dan {n_jemb} jembatan terdampak'])

# ======================================================================= 11. prakiraan
s = halaman(1, [('Prakiraan banjir 14 sampai 16 Desember:', 0), (f' {TB[3]} kecamatan Awas', 1), (' dan', 0), (f' {TB[2]} Siaga', 1), ('; prakiraan longsor Siaga di', 0), (f' {TL[2] + TL[3]} kecamatan', 1)], 'cuaca-ekstrem', S_P)
assert TL[3] == 0
panel(s, 43.2, 400, 'Prakiraan banjir per kabupaten/kota', 'wilayah')
m = Peta(s, 53.2, 145, 380, 232, {k: {3: '8F3F07', 2: 'E8894A', 1: 'F3C9A0'}[max(PR[k]['hari'])] for k in PR}, geser=-8, enggano_warna={3: '8F3F07', 2: 'E8894A', 1: 'F3C9A0'}[max(ST['kec']['Bengkulu Utara|Enggano']['b'][i0:i0 + 3])])
LB = []
for k in URP:
    o = PR[k]
    if not (o['b'][2] + o['b'][3]): continue
    lv = 3 if o['b'][3] else 2; LB.append((k, f'{o["b"][lv]} {LEVEL[lv][2]}', LEVEL[lv][1], {3: 'awas-putih', 2: 'banjir-putih'}[lv], {'Mukomuko': 'r', 'Bengkulu Utara': 'l', 'Seluma': 'l', 'Bengkulu Selatan': 'r'}[k], ', '.join(c for _, c in sorted(o['nm']))))
m.label(LB, pos={'Mukomuko': .04, 'Bengkulu Utara': .42, 'Seluma': .60, 'Bengkulu Selatan': .50})
DEF = {3: 'Hujan tiga hari 120 mm atau lebih di wilayah bahaya tinggi, atau debit sungai setara banjir 20 tahunan.',
       2: 'Hujan tiga hari 80 mm atau lebih, hujan 30 mm per jam, atau peluang hujan lebat 50% di wilayah bahaya sedang ke atas, atau debit sungai setara banjir 5 tahunan.',
       1: 'Hujan tiga hari 40 mm atau lebih, hujan 20 mm per jam, atau debit sungai setara banjir 2 tahunan.'}
for i, lv in enumerate((3, 2, 1)):
    x = 53.2 + i * 128; isi, tg, n = LEVEL[lv]; bulat(s, x, 384, 124, 114, isi, 4); ikon(s, {3: 'awas-putih', 2: 'banjir-putih', 1: 'hujan-putih'}[lv], x + 8, 390, 26, tg, .6)
    teks(s, x + 40, 388, 80, 18, str(TB[lv]), 16, tg if lv != 1 else '9A5B1E', True); teks(s, x + 40, 405, 82, 13, f'Kecamatan {n}', 8, INK)
    teks(s, x + 8, 424, 108, 72, DEF[lv], 8, TEKS2, False, 'j', 't', True, sp=1.05)
panel(s, 463.2, 453.6, 'Status harian dan hujan tiga hari tertinggi', 'kalender')


def sel_hari(lv):
    def f(s, x, y, w, h):
        bulat(s, x + w / 2 - 9, y + h / 2 - 9, 18, 18, LEVEL[lv][0] if lv < 2 else LEVEL[lv][1], 3); teks(s, x + w / 2 - 9, y + h / 2 - 9, 18, 18, LEVEL[lv][2][0], 8.6, 'FFFFFF' if lv >= 2 else '9A5B1E', True, 'c')
    return f


br = [[k, rb(PR[k]['b'][3] or None), rb(PR[k]['b'][2] or None)] + [sel_hari(x) if x else '–' for x in PR[k]['hari']] + [str(round(PR[k]['mm'])), tgl(PR[k]['puncak']), rb(PR[k]['l'][2] or None)] for k in URP]
kh = [f'{HARI[dt.date.fromisoformat(h).weekday()]} {int(h[8:])}' for h in HP]
yb = tabel(s, 473.2, 145, 433.6, [('Kab/kota', 1.5, 'l'), ('Awas', .6, 'c'), ('Siaga', .6, 'c')] + [(h, .62, 'c') for h in kh] + [('Hujan, mm', .9, 'c'), ('Puncak', .75, 'c'), ('Longsor Siaga', 1.15, 'c')], br, 29.6,
           ['Jumlah', str(TB[3]), str(TB[2]), '', '', '', '', '', str(TL[2])])
teks(s, 473.2, yb + 3, 433.6, 12, 'A = Awas, S = Siaga, W = Waspada. Kolom Awas, Siaga, dan Longsor Siaga berisi jumlah kecamatan.', 7.6, TEKS2, al='c')

# ======================================================================= 13. gempa
s = halaman(2, [('Skor risiko gempa tertinggi', 0), (f' {SK[URG[0]][0]}', 1), (f' di {URG[0]}; gempa 4 Juni 2000 menelan sedikitnya', 0), (f' {GM[0][2]} jiwa', 1), (' dan merusak', 0), (f' {rb(GM[0][3])} rumah', 1)], 'gempa',
            'USGS diolah BNPB, 2025; Katalog Gempa Merusak BMKG 1821–2025; Data Bencana Indonesia BNPB, 13 Des 2026')
panel(s, 43.2, 420, 'Skor risiko gempa per kabupaten/kota', 'gempa')
for i, k in enumerate(URG):
    y = 147 + i * 27.2; v = SK[k][0]; teks(s, 53.2, y, 92, 27.2, k, 9.8, INK if i == 0 else TEKS2, i == 0)
    kotak(s, 150, y + 5, 260 * v / SK[URG[0]][0], 17.2, NAVY if i == 0 else 'AEBACB'); teks(s, 150 + 260 * v / SK[URG[0]][0] + 5, y, 30, 27.2, str(v), 11, NAVY, True)
garis(s, 150, 147, 150, 147 + 272, GARIS, .75)
panel(s, 483.2, 433.6, 'Gempa yang merusak 100 rumah atau lebih sejak 2000', 'gempa')
tabel(s, 493.2, 145, 413.6, [('Tanggal', 1.05, 'l'), ('Magnitudo', .85, 'c'), ('Wilayah rusak', 1.35, 'c'), ('Meninggal', .85, 'c'), ('Rumah rusak', 1.0, 'c')],
      [[tgl(t, th=True), koma(KM[t]['magnitudo']), w, rb(j), rb(r)] for t, w, j, r in GM], 43.2)
n_st = sum(1 for v in SK.values() if v[6] == 3); km = max(SK, key=lambda k: SK[k][5])
strip(s, 'Sorotan', [('wilayah', f'Skor provinsi {RG["prov"]["17"][0]}', f'Urutan ke-2 nasional setelah Gorontalo ({RG["prov"]["75"][0]})'), ('peringatan', f'{n_st} dari {len(SK)} kabupaten/kota', 'Berkelas risiko gempa Sangat tinggi'),
                     ('gempa', f'{SK[km][5]} gempa M5 ke atas', f'Terjadi dalam radius 100 km dari {km}, 2000 sampai 2025')])

# ======================================================================= 14. tsunami


def di_kab(lon, lat):
    def dalam(r):
        c = False
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1: c = not c
        return c
    jr = {}
    for (kd, n), Q in GEOM.items():
        if kd != '17': continue
        if any(dalam(p[0]) for p in Q): return n
        jr[n] = min(math.hypot(a - lon, b - lat) for p in Q for a, b in p[0])
    n = min(jr, key=jr.get); assert jr[n] < .08, (lon, lat, jr[n]); return n


NMT = {'SERANGAI, SUMATRA': 'Serangai', 'SERANGAI 2, SUMATRA': 'Serangai, titik 2', 'LAIS 1, SUMATRA': 'Lais, titik 1', 'LAIS 2, SUMATRA': 'Lais, titik 2', 'PANTAI INDAH 3': 'Pantai Indah', 'KARANG PULAU, SUMATRA': 'Karang Pulau', 'PASAR BAWAH MANNA, SUMATRA': 'Pasar Bawah Manna'}
for r in RU: r['kab'] = di_kab(r['lon'], r['lat'])
TK = {}
for r in RU:
    if r['kab'] not in TK or r['tinggi_m'] > TK[r['kab']]['tinggi_m']: TK[r['kab']] = r
T3 = sorted([r for r in RU if r['tinggi_m'] >= 3], key=lambda r: -r['tinggi_m'])
AT = [1.5, 2, 3, 4]
s = halaman(2, [('Tsunami 12 September 2007 mencapai ketinggian', 0), (f' {koma(T3[0]["tinggi_m"]).replace(",0", "")} meter', 1), (f' di {NMT[T3[0]["lokasi"]]}, {T3[0]["kab"]}, dan terukur di', 0), (f' {len(TK)} kabupaten/kota', 1)], 'tsunami',
            'NOAA NCEI, Global Historical Tsunami Database; Katalog Tsunami Indonesia BMKG 416–2025')
panel(s, 43.2, 541.6, 'Ketinggian tsunami tertinggi per kabupaten/kota, 2007', 'tsunami')
m = Peta(s, 53.2, 145, 521.6, 243, {k: AIR[kelas(v['tinggi_m'], AT)] for k, v in TK.items()})
m.label([(k, f'{koma(v["tinggi_m"])} m', {0: '4F86C6', 1: '4F86C6'}.get(kelas(v['tinggi_m'], AT), AIR[kelas(v['tinggi_m'], AT)]), 'tsunami', SISI[k], '', (v['lon'], v['lat'])) for k, v in TK.items()])
legenda(s, 53.2, 521.6, 391, 'Ketinggian, meter', list(zip([DARAT] + AIR, ['tidak ada pengukuran', 'kurang dari 1,5', '1,5 sampai 1,9', '2,0 sampai 2,9', '3,0 sampai 3,9', '4,0 atau lebih'])))
panel(s, 595.6, 321.2, 'Lokasi dengan ketinggian 3 meter atau lebih', 'ringkasan')
tabel(s, 605.6, 145, 301.2, [('Lokasi', 1.45, 'l'), ('Kabupaten', 1.2, 'c'), ('Tinggi, meter', .95, 'c')], [[NMT[r['lokasi']], r['kab'], koma(r['tinggi_m'])] for r in T3], 37.6, nomor=True)
x31 = next(b for b in KT if b['tanggal'] == '1931-09-25')
strip(s, 'Riwayat dan wilayah pesisir', [('kalender', f'{len(KT)} tsunami sejak {KT[0]["tanggal"][:4]}', 'Tercatat dalam katalog BMKG dengan sumber di Bengkulu'),
                                         ('tsunami', f'Tsunami {tgl(x31["tanggal"], True, True)}', f'Ketinggian {rb(x31["tinggi_maks_m"])} meter, dipicu gempa M{koma(x31["magnitudo_gempa"])}'),
                                         ('wilayah', '7 dari 10 kabupaten/kota', 'Berada di pesisir: Mukomuko, Bengkulu Utara, Bengkulu Tengah, Kota Bengkulu, Seluma, Bengkulu Selatan, dan Kaur')])

# ======================================================================= 15. karhutla dan gunung api
AK = [100, 300, 600, 1000]
s = halaman(2, [('Perkiraan luas lahan terbakar di Bengkulu', 0), (f' {rb(KH["luas_prov"])} hektare', 1), (' sepanjang 2026; Gunung Kaba berstatus', 0), (' Normal', 1)], 'karhutla',
            f'NASA FIRMS diolah BNPB, {tgl(KH["hari_akhir"], th=True)}; MAGMA Indonesia, PVMBG, {tgl(J("gunungapi.json")["dibuat"], th=True)}')
panel(s, 43.2, 541.6, 'Perkiraan luas terbakar dari citra satelit, 2026', 'karhutla')
m = Peta(s, 53.2, 145, 521.6, 243, {k: API[kelas(v['luas'], AK)] for k, v in KHK.items()}, enggano_warna=API[kelas(KHK['Bengkulu Utara']['luas'], AK)])
m.label([(k, rb(v['luas']), {1: 'E88B4B', 0: 'E88B4B'}.get(kelas(v['luas'], AK), API[kelas(v['luas'], AK)]), 'karhutla', SISI[k], '') for k, v in KHK.items() if v['luas'] >= 300])
legenda(s, 53.2, 521.6, 391, 'Hektare, 2026', list(zip(API, nm_kelas(AK))))
panel(s, 595.6, 321.2, 'Hotspot dan luas per kabupaten/kota', 'karhutla')
tabel(s, 605.6, 145, 301.2, [('Kab/kota', 1.6, 'l'), ('Hotspot', .95, 'c'), ('Luas, ha', .95, 'c')], [[k, rb(KHK[k]['hotspot']), rb(KHK[k]['luas'])] for k in URK], 26, nomor=True)
g = GA[0]
strip(s, 'Gunung api', [('gunungapi', f'Gunung {g["nama"]}, {rb(g["tinggi"])} meter', 'Berstatus Normal (Level I), berada di perbatasan Rejang Lebong dan Kepahiang'), ('kalender', 'Riwayat erupsi sejak 2005', 'Tidak ada kejadian erupsi yang tercatat dalam data bencana BNPB')])
assert di_kab(g['lon'], g['lat']) in ('Rejang Lebong', 'Kepahiang'), di_kab(g['lon'], g['lat'])
assert not [r for r in semua if 'GUNUNG' in r['jenis'].upper() or 'ERUPSI' in r['jenis'].upper()]

# ======================================================================= susun ulang, nomor, tautan
lst = P.slides._sldIdLst; ids = list(lst); asal, baru = ids[:14], ids[14:]; assert len(baru) == 10
urut = [asal[0], asal[1], asal[2], *baru[0:3], asal[4], *baru[3:7], asal[10], *baru[7:10], asal[13]]
for el in asal:
    if el not in urut: P.part.drop_rel(el.rId)
for el in ids: lst.remove(el)
for el in urut: lst.append(el)
SL = list(P.slides); assert len(SL) == 16
for s, _ in HAL: s._no.text_frame.paragraphs[0].runs[0].text = str(SL.index(next(x for x in SL if x.slide_id == s.slide_id)) + 1)
for i in (1, 2, 6, 11):
    for sh in SL[i].shapes:
        if sh.has_text_frame and abs(sh.left / E - 873.6) < 1 and sh.top / E > 505: ganti(sh, str(i + 1))
TUJU = [SL[2], SL[6], SL[11]]   # halaman pertama tiap bagian: pembatasnya (pemilik 23 Nov 2026: daftar isi dan tab bertautan)
for s, tab in HAL:
    for t, g_ in zip(tab, TUJU): t.click_action.target_slide = g_
for i in (1, 2, 6, 11):
    for sh in SL[i].shapes:
        if sh.has_text_frame and sh.left / E > 330 and sh.text_frame.text in BAG and SL[i] is not TUJU[BAG.index(sh.text_frame.text)]: sh.click_action.target_slide = TUJU[BAG.index(sh.text_frame.text)]
P.core_properties.title = 'Paparan Kebencanaan Bengkulu'; P.core_properties.subject = 'Paparan Kepala BNPB, 14 Desember 2026'; P.core_properties.keywords = 'BNPB, Bengkulu'
isi = ' '.join(sh.text_frame.text for s in SL for sh in s.shapes if sh.has_text_frame)
for x in ('Aceh', 'Simeulue', 'Banjir 2025', '—', '·'): assert x not in isi, ('sisa cangkang', x)

ke = Path(sys.argv[1]).resolve(); ke.mkdir(parents=True, exist_ok=True); f = ke / f'{NAMA}.pptx'; P.save(str(f)); print(f)
print(dict(korban=bl, banjir26=(len(B26), td26), situasi=S, prakiraan=TB, longsor=TL, tsunami={k: v['tinggi_m'] for k, v in TK.items()}, gempa=GM))
if '--tanpa-pdf' not in sys.argv:
    ps = "$ErrorActionPreference='Stop'; $a=New-Object -ComObject PowerPoint.Application; $p=$a.Presentations.Open($env:PPTX_IN,$true,$false,$false); $p.SaveAs($env:PDF_OUT,32); $p.Close(); if ($a.Presentations.Count -eq 0) { $a.Quit() }"
    subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, env={**os.environ, 'PPTX_IN': str(f), 'PDF_OUT': str(f.with_suffix('.pdf'))}); print(f.with_suffix('.pdf'))
