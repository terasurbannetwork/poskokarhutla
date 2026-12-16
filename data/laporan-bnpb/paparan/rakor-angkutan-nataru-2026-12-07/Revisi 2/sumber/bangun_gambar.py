"""Bangun gambar.html (semua diagram) untuk paparan Kepala BNPB, Rakor Persiapan Penyelenggaraan Angkutan Nataru 2026/2027 (Kemenhub), 7 Desember 2026.

Data hanya dari sistem dan sumber resmi yang ditarik 30 Nov 2026:
- BMKG, Peringatan Dini Curah Hujan Bulanan Desember 2026 (data/nt/bmkg_pdch_des26.txt, diakses 30 Nov 12.40 WIB)
- Laphar Dit. Koordalops 29 Nov sampai 5 Des 2026 (WA 30 Nov sampai 6 Des), diurai banjir_sepekan.isi_mesin (data/nt/banjir_sepekan_051226.json)
- DIBI BNPB, kejadian 20 Des 2025 sampai 5 Jan 2026 (public/data/dibi_kejadian.json)
- Status siaga darurat: baris Penetapan Status laphar 29 Nov sampai 5 Des yang masih berlaku 6 Des; data logistik BNPB 29 Nov (deck Hidromet Basah 301126)
Yang tidak ada di sistem ditulis "Perlu verifikasi", tidak dikarang.
Jalankan: python bangun_gambar.py lalu node gambar.mjs
"""
import json, collections, re
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
HB = AKAR.parent / 'proyek-hidromet-basah-301126'
fmt = lambda x: f'{x:,}'.replace(',', '.')

# ---------------------------------------------------------------- data BMKG Desember
PROV = {'11': 'Aceh', '12': 'Sumatera Utara', '13': 'Sumatera Barat', '14': 'Riau', '15': 'Jambi', '16': 'Sumatera Selatan', '17': 'Bengkulu',
        '18': 'Lampung', '19': 'Kepulauan Bangka Belitung', '21': 'Kepulauan Riau', '31': 'DKI Jakarta', '32': 'Jawa Barat', '33': 'Jawa Tengah',
        '34': 'Daerah Istimewa Yogyakarta', '35': 'Jawa Timur', '36': 'Banten', '51': 'Bali', '52': 'Nusa Tenggara Barat', '53': 'Nusa Tenggara Timur',
        '61': 'Kalimantan Barat', '62': 'Kalimantan Tengah', '63': 'Kalimantan Selatan', '64': 'Kalimantan Timur', '65': 'Kalimantan Utara',
        '71': 'Sulawesi Utara', '72': 'Sulawesi Tengah', '73': 'Sulawesi Selatan', '74': 'Sulawesi Tenggara', '75': 'Gorontalo', '76': 'Sulawesi Barat',
        '81': 'Maluku', '82': 'Maluku Utara', '91': 'Papua', '92': 'Papua Barat', '93': 'Papua Selatan', '94': 'Papua Tengah', '95': 'Papua Pegunungan',
        '96': 'Papua Barat Daya'}
KODE = {v: k for k, v in PROV.items()}
REG = {'Sumatra': '11 12 13 14 15 16 17 18 19 21', 'Jawa': '31 32 33 34 35 36', 'Bali dan Nusa Tenggara': '51 52 53',
       'Kalimantan': '61 62 63 64 65', 'Sulawesi': '71 72 73 74 75 76', 'Maluku dan Papua': '81 82 91 92 93 94 95 96'}
REG = {k: v.split() for k, v in REG.items()}

baris = [l for l in (AKAR / 'data/nt/bmkg_pdch_des26.txt').read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')]
BM = {}   # (kodeprov, nama kab peta) -> [W,S,A]
for it in ''.join(baris).split(';'):
    p, k, n = it.split('|')
    nm = k.replace('Kabupaten ', '')
    nm = {'Mukomuko': 'Muko Muko', 'Kota Padangsidimpuan': 'Kota Padang Sidempuan', 'Kota Tanjungbalai': 'Kota Tanjung Balai'}.get(nm, nm)
    BM[(KODE[p], nm)] = [int(x) for x in n.split(',')]
lvl = lambda v: 3 if v[2] else 2 if v[1] else 1 if v[0] else 0
N_KAB = len(BM)
N_LV = collections.Counter(lvl(v) for v in BM.values())
N_KEC = [sum(v[i] for v in BM.values()) for i in range(3)]
N_PROV = len({p for p, _ in BM})
reg_lv = {r: collections.Counter(lvl(v) for (p, _), v in BM.items() if p in ps) for r, ps in REG.items()}
reg_keca = {r: sum(v[2] for (p, _), v in BM.items() if p in ps) for r, ps in REG.items()}
prov_awas = collections.Counter(PROV[p] for (p, _), v in BM.items() if v[2])

# ---------------------------------------------------------------- kejadian berlangsung (laphar 29 Nov sampai 5 Des)
bs = json.loads((AKAR / 'data/nt/banjir_sepekan_051226.json').read_text(encoding='utf-8'))
BANJIR = bs['banjir']
BELUM = [r for r in BANJIR if not r[4]]
N_BELUM = len(BELUM)
KK_BELUM = sum(r[5] or 0 for r in BELUM)
UNGSI = {u[1]: u[5] for u in bs['ungsi'] if u[3]}
N_UNGSI = sum(UNGSI.values())
reg_belum = {r: sum(1 for x in BELUM if KODE.get(x[0], KODE.get('Daerah Istimewa Yogyakarta')) in ps) for r, ps in REG.items()}

# ---------------------------------------------------------------- Nataru lalu (DIBI)
dk = json.loads((REPO / 'public/data/dibi_kejadian.json').read_text(encoding='utf-8'))
BASAH = ('Banjir', 'Longsor', 'Cuaca', 'Gelombang', 'Angin', 'Gerakan Tanah')
NL = [x for x in dk['kejadian'] if '2025-12-20' <= x['tanggal'] <= '2026-01-05' and x.get('bencana', 1) != 0
      and any(s in x['jenis'] for s in BASAH)]
nl_n = lambda xs: sum(x.get('kejadian', 1) for x in xs)
NL_TOT = nl_n(NL)
NL_KAB = len({(x['prov'], x['kab']) for x in NL})
NL_MD = sum(x.get('meninggal', 0) for x in NL)
NL_UNG = sum(x.get('mengungsi', 0) for x in NL)
NL_HARI = collections.Counter()
for x in NL:
    NL_HARI[x['tanggal']] += x.get('kejadian', 1)
NL_PROV = collections.Counter()
for x in NL:
    NL_PROV[x['prov']] += x.get('kejadian', 1)
def jenis3(j):
    return 'Banjir' if 'Banjir' in j else 'Tanah longsor' if ('Longsor' in j or 'Gerakan' in j) else 'Cuaca ekstrem'
NL_JN = collections.Counter()
for x in NL:
    NL_JN[jenis3(x['jenis'])] += x.get('kejadian', 1)
NL_KABC = collections.Counter()
for x in NL:
    NL_KABC[x['kab']] += x.get('kejadian', 1)
NL_KABP = {x['kab']: x['prov'] for x in NL}

# status siaga darurat bencana alam yang masih berlaku 6 Des menurut laphar 29 Nov sampai 5 Des (sedikitnya; hanya kab/kota yang melapor)
SIAGA_KAB, SIAGA_PROV = 26, 7

ANGKA = dict(N_KAB=N_KAB, N_AWAS=N_LV[3], N_SIAGA=N_LV[2], N_WASPADA=N_LV[1], N_PROV=N_PROV, KEC_AWAS=N_KEC[2], KEC_SIAGA=N_KEC[1],
             KEC_WASPADA=N_KEC[0], N_BANJIR=len(BANJIR), N_BELUM=N_BELUM, KK_BELUM=KK_BELUM, N_UNGSI=N_UNGSI, NL_TOT=NL_TOT, NL_KAB=NL_KAB,
             NL_MD=NL_MD, NL_UNG=NL_UNG, reg_awas={r: c[3] for r, c in reg_lv.items()}, reg_siaga={r: c[2] for r, c in reg_lv.items()},
             reg_keca=reg_keca, reg_belum=reg_belum, prov_awas=dict(prov_awas.most_common()), nl_prov=dict(NL_PROV.most_common(8)),
             nl_jenis=dict(NL_JN), nl_kab=dict(NL_KABC.most_common(10)))
(AKAR / 'data/nt/angka_gambar.json').write_text(json.dumps(ANGKA, ensure_ascii=False, indent=1), encoding='utf-8')

# ---------------------------------------------------------------- peta kab/kota
geo = json.loads((REPO / 'public/data/inarisk/kab.geojson').read_text(encoding='utf-8'))
WL = {0: '#E6E9EE', 1: '#F3D37A', 2: '#E8892F', 3: '#C8102E'}


def nilai_kab(pc, nm):
    return BM.get((pc[:2], nm))


PUSAT = {}


def peta(L0, L1, B0, B1, W, H, cls='pts', tebal=.5):
    X = lambda lon: (lon - L0) / (L1 - L0) * W
    Y = lambda lat: (B1 - lat) / (B1 - B0) * H
    sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" class="{cls}">']
    for f in geo['features']:
        pc, nm = f['properties']['pcode'], f['properties']['nama'].strip()
        v = nilai_kab(pc, nm)
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        d = ''
        best = (0, None)
        for poly in polys:
            ring = poly[0]
            if len(ring) < 4:
                continue
            xs = [X(p[0]) for p in ring]; ys = [Y(p[1]) for p in ring]
            if max(xs) < -5 or min(xs) > W + 5 or max(ys) < -5 or min(ys) > H + 5:
                continue
            luas = (max(xs) - min(xs)) * (max(ys) - min(ys))
            if luas > best[0]:
                best = (luas, (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)))
            d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in zip(xs, ys)) + 'Z'
        if not d:
            continue
        if best[1] and pc not in PUSAT:
            PUSAT[pc] = best[1]
        sv.append(f'<path d="{d}" fill="{WL[lvl(v) if v else 0]}" stroke="#fff" stroke-width="{tebal}"/>')
    return sv, X, Y


NAMA_PC = {f['properties']['pcode']: f['properties']['nama'].strip() for f in geo['features']}
PC = {(pc[:2], nm): pc for pc, nm in NAMA_PC.items()}
# kab/kota belum surut (lingkaran navy)
BELUM_PC = []
for r in BELUM:
    p = KODE.get(r[0], '34')
    pc = PC.get((p, r[1])) or PC.get((p, 'Kota ' + r[1].replace('Kota ', '')))
    if pc:
        BELUM_PC.append(pc)

# lokasi bernomor (urutan sama dengan daftar di kanan peta)
LOK = [  # no, label peta, pcode utama, kategori, judul, dasar
    (1, '1', '11|Aceh Singkil', 'segera', 'Aceh Singkil dan Subulussalam', 'Awas dan Siaga; 16 desa belum surut, jembatan putus'),
    (2, '2', '12|Tapanuli Tengah', 'segera', 'Tapanuli Tengah', 'Awas 5 kecamatan; 238 jiwa di huntara'),
    (3, '3', '13|Kota Padang', 'tuntas', 'Kota Padang dan Padang Pariaman', 'Awas 25 kecamatan; bandara dan jalan nasional'),
    (4, '4', '14|Rokan Hilir', 'segera', 'Rokan Hilir, Siak, Pekanbaru', 'Banjir belum surut; 885 jiwa mengungsi'),
    (5, '5', '17|Seluma', 'segera', 'Seluma dan Bengkulu Tengah', 'Awas dan Siaga; jalan Bengkulu ke Manna terganggu'),
    (6, '6', '32|Bogor', 'tuntas', 'Koridor Puncak, Kab. Bogor', 'Awas di Cisarua; Siaga di Ciawi, Megamendung'),
    (7, '7', '32|Sukabumi', 'tuntas', 'Sukabumi dan Cianjur selatan', 'Awas 46 kecamatan; pantai dan jalan selatan'),
    (8, '8', '33|Wonosobo', 'segera', 'Dieng, Wonosobo dan Banjarnegara', 'Awas; longsor Banjarnegara, 5 jiwa meninggal'),
    (9, '9', '33|Cilacap', 'segera', 'Cilacap', 'Tanggul jebol baru 60% ditangani'),
    (10, '10', '35|Kota Batu', 'tuntas', 'Batu, Pacet, Prigen', 'Awas di kawasan wisata pegunungan'),
    (11, '11', '51|Buleleng', 'tuntas', 'Sukasada dan Baturiti, Bali', 'Awas di Sukasada; Siaga di Baturiti'),
    (12, '12', '61|Sambas', 'segera', 'Sambas dan Kalbar utara', 'Awas 17 kecamatan; banjir 30 sampai 136 cm'),
    (13, '13', '63|Banjar', 'pantau', 'Banjar dan Banjarbaru', 'Siaga; termasuk kecamatan bandara'),
    (14, '14', '73|Maros', 'tuntas', 'Maros, Pangkep, Makassar, Gowa', 'Awas 35 kecamatan; bandara dan Malino'),
    (15, '15', '71|Kepulauan Sangihe', 'verif', 'Kepulauan Sangihe', 'Waspada 13 kecamatan; pemulihan pascagempa'),
    (16, '16', '36|Kota Cilegon', 'tuntas', 'Merak, Bakauheni, Ketapang, Gilimanuk', 'Kepadatan penyeberangan'),
    (17, '17', '92|Kaimana', 'verif', 'Maluku dan Papua', 'Awas di Kaimana dan Fakfak; akses udara'),
]
LOK = [(n, l, PC[(k.split('|')[0], k.split('|')[1])], kt, j, d, k) for n, l, k, kt, j, d in LOK]
KAT = {'segera': ('Tindak lanjut segera', '#C8102E'), 'tuntas': ('Tuntaskan sebelum Nataru', '#D9600B'),
       'pantau': ('Pantau dan perbarui', '#2F86D1'), 'verif': ('Perlu verifikasi', '#6B7280')}


NAMA_PENDEK = {'1': 'Aceh Singkil', '2': 'Tapanuli Tengah', '3': 'Padang', '4': 'Rokan Hilir', '5': 'Seluma', '6': 'Puncak, Bogor',
               '7': 'Sukabumi', '8': 'Dieng', '9': 'Cilacap', '10': 'Batu', '11': 'Sukasada', '12': 'Sambas', '13': 'Banjar',
               '14': 'Maros', '15': 'Sangihe', '16': 'Merak', '17': 'Kaimana'}
# posisi kiri-tengah pil label (px peta), ditaruh di laut supaya tidak menutup daratan
POS_NAS = {'1': (4, 118), '2': (4, 152), '3': (4, 204), '4': (150, 34), '5': (262, 262), '12': (330, 44), '13': (466, 258),
           '14': (566, 300), '15': (686, 40), '17': (760, 318)}
POS_JW = {'16': (18, 12), '6': (150, 12), '8': (262, 22), '11': (418, 70), '7': (30, 152), '9': (150, 152), '10': (300, 152)}


def label_peta(sv, x, y, lx, ly, no, kat, kecil=False):
    fs = 12 if kecil else 13
    t = NAMA_PENDEK[no]
    w = len(t) * fs * 0.56 + 36
    h = 22 if kecil else 24
    ax = lx if abs(lx - x) < abs(lx + w - x) else lx + w   # garis ke sisi pil yang terdekat
    sv.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ax:.1f}" y2="{ly:.1f}" stroke="#051C2C" stroke-width="1.2"/>')
    sv.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#051C2C" stroke="#fff" stroke-width="1.3"/>')
    sv.append(f'<rect x="{lx:.1f}" y="{ly - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="#fff" stroke="#051C2C" stroke-width="1.3"/>')
    sv.append(f'<circle cx="{lx + h / 2:.1f}" cy="{ly:.1f}" r="{h / 2 - 2.5}" fill="{KAT[kat][1]}"/>')
    sv.append(f'<text x="{lx + h / 2:.1f}" y="{ly + 4.2:.1f}" text-anchor="middle" class="pno" style="font-size:{fs - 1}px">{no}</text>')
    sv.append(f'<text x="{lx + h + 4:.1f}" y="{ly + 4.5:.1f}" class="plb" style="font-size:{fs}px">{t}</text>')


def peta_nasional():
    W, H = 960, 380
    sv, X, Y = peta(92.0, 141.2, -11.2, 6.2, W, H)
    for pc in BELUM_PC:
        if pc in PUSAT:
            lo, la = PUSAT[pc]
            sv.append(f'<circle cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="4.2" fill="none" stroke="#051C2C" stroke-width="2"/>')
    # kotak Jawa-Bali (sisipan)
    sv.append(f'<rect x="{X(105.0):.1f}" y="{Y(-5.6):.1f}" width="{X(116.0) - X(105.0):.1f}" height="{Y(-9.0) - Y(-5.6):.1f}" fill="none" stroke="#051C2C" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for no, lab, pc, kat, *_ in LOK:
        if pc[:2] in ('31', '32', '33', '34', '35', '36', '51') or pc not in PUSAT:
            continue
        lo, la = PUSAT[pc]
        label_peta(sv, X(lo), Y(la), *POS_NAS[lab], lab, kat)
    sv.append('</svg>')
    return ''.join(sv)


def peta_jawa():
    W, H = 560, 170
    sv, X, Y = peta(105.0, 116.0, -9.0, -5.6, W, H, tebal=.7)
    for pc in BELUM_PC:
        if pc in PUSAT and pc[:2] in ('31', '32', '33', '34', '35', '36', '51'):
            lo, la = PUSAT[pc]
            sv.append(f'<circle cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="5" fill="none" stroke="#051C2C" stroke-width="2.2"/>')
    GES = {'32|Bogor': (-6, -14), '32|Sukabumi': (0, 14), '36|Kota Cilegon': (-4, -4), '33|Wonosobo': (0, -12), '33|Cilacap': (0, 14), '35|Kota Batu': (0, -12), '51|Buleleng': (0, -12)}
    for no, lab, pc, kat, j_, d_, kunci in LOK:
        if pc[:2] not in ('31', '32', '33', '34', '35', '36', '51') or pc not in PUSAT:
            continue
        lo, la = PUSAT[pc]
        label_peta(sv, X(lo), Y(la), *POS_JW[lab], lab, kat, True)
    sv.append('</svg>')
    return ''.join(sv)


# ---------------------------------------------------------------- komponen HTML
def ik(n):
    return f'<svg class="ik"><use href="#i-{n}"/></svg>'


IK_KAT = {'segera': 'sirena', 'tuntas': 'jam', 'pantau': 'radar', 'verif': 'cari'}
IK_LV = {3: 'sinyal', 2: 'awan', 1: 'awan', 0: 'awan'}


def pil(kat):
    t, c = KAT[kat]
    return f'<span class="pk" style="background:{c}">{ik(IK_KAT[kat])}{t}</span>'


def lv(teks, n):
    c = {3: 'aw', 2: 'sg', 1: 'ws', 0: 'nl'}[n]
    return f'<span class="lv {c}">{ik(IK_LV[n])}{teks}</span>'


def kpi(nilai, label, kls='', ikon=None):
    if ikon:
        return f'<div class="kpi ik {kls}"><div class="ki2">{ik(ikon)}</div><div><b>{nilai}</b><span>{label}</span></div></div>'
    return f'<div class="kpi {kls}"><b>{nilai}</b><span>{label}</span></div>'


V = 'Perlu verifikasi BPBD'
IRBI = json.loads((REPO / 'public/data/inarisk/irbi.json').read_text(encoding='utf-8'))
JIWA = json.loads((REPO / 'public/data/inarisk/jiwa.json').read_text(encoding='utf-8'))
ROWKAB = {
 'Aceh Singkil dan Kota Subulussalam': ['11|Aceh Singkil', '11|Kota Subulussalam'], 'Tapanuli Tengah dan Mandailing Natal': ['12|Tapanuli Tengah', '12|Mandailing Natal'],
 'Kota Padang dan Padang Pariaman': ['13|Kota Padang', '13|Padang Pariaman'], 'Rokan Hilir': ['14|Rokan Hilir'],
 'Langkat dan Labuhanbatu Utara': ['12|Langkat', '12|Labuhanbatu Utara'], 'Rokan Hilir, Siak, Pekanbaru': ['14|Rokan Hilir', '14|Siak', '14|Kota Pekanbaru'],
 'Seluma dan Bengkulu Tengah': ['17|Seluma', '17|Bengkulu Tengah'], 'Kapuas dan Barito Utara': ['62|Kapuas', '62|Barito Utara'],
 'Parigi Moutong': ['72|Parigi Moutong'],
 'Palembang, Banyuasin, Ogan Ilir': ['16|Kota Palembang', '16|Banyuasin', '16|Ogan Ilir'],
 'Kepulauan Riau': ['21|Kota Batam', '21|Kota Tanjung Pinang', '21|Bintan', '21|Kepulauan Anambas', '21|Lingga', '21|Karimun', '21|Natuna'],
 'Koridor Puncak, Kab. Bogor': ['32|Bogor'], 'Sukabumi dan Cianjur selatan': ['32|Sukabumi', '32|Cianjur'],
 'Dieng, Wonosobo dan Banjarnegara': ['33|Wonosobo', '33|Banjarnegara'], 'Cilacap dan Banyumas': ['33|Cilacap', '33|Banyumas'],
 'Batu, Pacet, Prigen': ['35|Kota Batu', '35|Mojokerto', '35|Pasuruan'], 'Sukasada, Kab. Buleleng': ['51|Buleleng'],
 'Baturiti dan Penebel, Kab. Tabanan': ['51|Tabanan'], 'Klungkung dan Kota Denpasar': ['51|Klungkung', '51|Kota Denpasar'],
 'Lombok dan Bima': ['52|Lombok Barat', '52|Lombok Tengah', '52|Lombok Timur', '52|Lombok Utara', '52|Bima'],
 'Manggarai Raya': ['53|Manggarai', '53|Manggarai Timur', '53|Manggarai Barat'], 'Kapuas Hulu': ['61|Kapuas Hulu'],
 'Sambas, Bengkayang, Singkawang': ['61|Sambas', '61|Bengkayang', '61|Kota Singkawang'], 'Sintang, Melawi, Ketapang': ['61|Sintang', '61|Melawi', '61|Ketapang'],
 'Banjar dan Banjarbaru': ['63|Banjar', '63|Kota Banjarbaru'], 'Lamandau dan Mahakam Ulu': ['62|Lamandau', '64|Mahakam Ulu'],
 'Maros, Pangkep, Makassar': ['73|Maros', '73|Pangkajene Dan Kepulauan', '73|Kota Makassar'], 'Gowa, termasuk Malino': ['73|Gowa'],
 'Mamasa dan Mamuju': ['76|Mamasa', '76|Mamuju'], 'Kepulauan Sangihe': ['71|Kepulauan Sangihe'], 'Kaimana dan Fakfak': ['92|Kaimana', '92|Fak Fak'],
 'Tolikara dan Puncak Jaya': ['95|Tolikara', '94|Puncak Jaya'], 'Asmat dan Boven Digoel': ['93|Asmat', '93|Boven Digoel'],
 'Kepulauan Aru dan Kei Besar': ['81|Kepulauan Aru', '81|Maluku Tenggara']}


def juta(x):
    if x >= 1e5:
        return f'{x / 1e6:.1f}'.replace('.', ',') + ' juta'
    return fmt(int(round(x, -2))) if x >= 1000 else fmt(int(x))


def risiko(nama):
    pcs = [PC[tuple(k.split('|'))] for k in ROWKAB[nama]]
    kls = 'Tinggi' if any(IRBI['status'].get(pc) == 'Tinggi' for pc in pcs) else 'Sedang'
    bj = sum(JIWA['kab'][pc]['terpapar'][2] for pc in pcs if pc in JIWA['kab'])
    ls = sum(JIWA['kab'][pc]['terpapar'][4] for pc in pcs if pc in JIWA['kab'])
    return kls, bj, ls


# ---------------------------------------------------------------- peta wilayah per kecamatan (pemilik 30 Nov 2026)
import difflib, re as _re
_n = lambda x: _re.sub(r'[^a-z0-9]', '', (x or '').lower().replace('kota administrasi', 'kota'))
KAB_ALIAS = {'kotapadangsidimpuan': 'kotapadangsidempuan', 'kotatanjungbalai': 'kotatanjungbalai'}
KEC = {}   # (prov, kab norm, kec norm) -> level 1..3
for _l in (AKAR / 'data/nt/bmkg_pdch_kec.txt').read_text(encoding='utf-8').splitlines():
    if not _l or _l.startswith('#'):
        continue
    _p, _lv, _kb, _kc = _l.split('|')
    for _k in _kc.split(','):
        KEC[(KODE[_p], _n(_kb), _n(_k))] = {'W': 1, 'S': 2, 'A': 3}[_lv]
GEO_KEC = {}


def geo_kec(pv):
    if pv not in GEO_KEC:
        f = REPO / f'public/geo/kecamatan/{pv}.json'
        GEO_KEC[pv] = json.loads(f.read_text(encoding='utf-8'))['features'] if f.exists() else []
    return GEO_KEC[pv]


def level_kec(pv, kab, kec):
    kb, kc = _n(kab), _n(kec)
    kunci = [k for k in KEC if k[0] == pv]
    kabs = {k[1] for k in kunci}
    if kb not in kabs:
        kb = KAB_ALIAS.get(kb, kb)
        if kb not in kabs:
            m = difflib.get_close_matches(kb, kabs, 1, 0.85)
            kb = m[0] if m else kb
    v = KEC.get((pv, kb, kc))
    if v is None:
        cand = [k[2] for k in kunci if k[1] == kb]
        m = difflib.get_close_matches(kc, cand, 1, 0.84)
        v = KEC.get((pv, kb, m[0])) if m else None
    return v or 0


def _rings(g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return [poly[0] for poly in polys if len(poly[0]) > 3]


def peta_wilayah(provs, bbox, W, H, nomor):
    L0, L1, B0, B1 = bbox
    X = lambda lon: (lon - L0) / (L1 - L0) * W
    Y = lambda lat: (B1 - lat) / (B1 - B0) * H

    def jalur(rings, minpx=0.9):
        d = ''
        for ring in rings:
            pts, lx, ly = [], None, None
            xs = [X(q[0]) for q in ring]; ys = [Y(q[1]) for q in ring]
            if max(xs) < -2 or min(xs) > W + 2 or max(ys) < -2 or min(ys) > H + 2:
                continue
            for x, y in zip(xs, ys):
                if lx is None or abs(x - lx) + abs(y - ly) >= minpx:
                    pts.append(f'{x:.1f},{y:.1f}'); lx, ly = x, y
            if len(pts) >= 3:
                d += 'M' + 'L'.join(pts) + 'Z'
        return d
    sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" class="pw">',
          f'<rect width="{W}" height="{H}" fill="#F4F7FA"/>']
    prov_geo = json.loads((AKAR / 'geo/provinsi.json').read_text(encoding='utf-8'))
    for f in prov_geo['features']:   # daratan di luar wilayah: abu muda
        if str(f['properties'].get('kode', ''))[:2] in provs:
            continue
        d = jalur(_rings(f['geometry']), 1.5)
        if d:
            sv.append(f'<path d="{d}" fill="#E1E5EA" stroke="#fff" stroke-width=".6"/>')
    tak = 0
    for pv in provs:
        for f in geo_kec(pv):
            pr = f['properties']
            v = level_kec(pv, pr.get('kab'), pr.get('kec'))
            d = jalur(_rings(f['geometry']))
            if d:
                sv.append(f'<path d="{d}" fill="{WL[v]}" stroke="#fff" stroke-width=".35"/>')
    for f in geo['features']:   # batas kab/kota tegas
        pc = f['properties']['pcode']
        if pc[:2] not in provs:
            continue
        d = jalur(_rings(f['geometry']), 0.7)
        if d:
            sv.append(f'<path d="{d}" fill="none" stroke="#051C2C" stroke-width="1.1" stroke-linejoin="round"/>')
    for no, pc, kat in nomor:
        if pc not in PUSAT:
            continue
        lo, la = PUSAT[pc]
        x, y = X(lo), Y(la)
        sv.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{KAT[kat][1]}" stroke="#fff" stroke-width="2"/>'
                  f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" class="pno2">{no}</text>')
    sv.append('</svg>')
    return ''.join(sv)


WIL_CFG = {   # provinsi, kotak peta (lon0, lon1, lat0, lat1), tata letak
    'Sumatra': ('11 12 13 14 15 16 17 18 19 21', (94.9, 109.0, -6.3, 6.1), 'kiri'),
    'Jawa': ('31 32 33 34 35 36', (105.1, 114.7, -8.9, -5.8), 'atas'),
    'Bali dan Nusa Tenggara': ('51 52 53', (114.4, 125.3, -11.1, -7.9), 'atas'),
    'Kalimantan': ('61 62 63 64 65', (108.5, 119.4, -4.3, 4.5), 'kiri'),
    'Sulawesi': ('71 72 73 74 75 76', (118.6, 126.0, -6.6, 4.9), 'kiri'),
    'Maluku dan Papua': ('81 82 91 92 93 94 95 96', (124.0, 141.1, -9.3, 3.0), 'kiri'),
}


WARNA_LV = {'aw': '#C8102E', 'sg': '#D9600B', 'ws': '#B98500', 'nl': '#6B7280'}


def kata_lv(t):
    return re.sub(r'<span class="lv (\w+)"><svg[^>]*>.*?</svg>([^<]*)</span>', lambda m: f'<b style="color:{WARNA_LV[m.group(1)]}">{m.group(2)}</b>', t)


def hitung_kec(nama):
    v = [0, 0, 0]
    for k in ROWKAB.get(nama, []):
        p, nm = k.split('|')
        for i, x in enumerate(BM.get((p, nm), [0, 0, 0])):
            v[i] += x
    return v


def dasar(t, nama=None):
    i = t.find('. ')
    ada_lv = 'class="lv' in t[:i if i > 0 else len(t)] and i > 0
    sisa = t[i + 2:] if ada_lv else t
    chip = ''
    if nama:
        w, s_, a = hitung_kec(nama)
        chip = '<div class="kc3">' + ''.join(f'<span class="{c}"><b>{n}</b>kec {l}</span>' for c, n, l in (("aw", a, "Awas"), ("sg", s_, "Siaga"), ("ws", w, "Waspada")) if n) + '</div>'
    return f'{chip}<div class="kd">{kata_lv(sisa)}</div>'


# lebar kanvas per wilayah: rasio gambar = kotak slide (12,13 x 5,07 in = 2,39) supaya penuh kiri-kanan, tidak menyusut mengikuti tinggi (pemilik 6 Des 2026)
LEBAR_WIL = {'Sumatra': 1655, 'Jawa': 1921, 'Bali dan Nusa Tenggara': 1701, 'Kalimantan': 1574, 'Maluku dan Papua': 1624}
def tabel_wilayah(id_, r, baris_, tinggi=None, ket_kiri=None):
    provs, bb, tata = WIL_CFG[r]
    provs = provs.split()
    kpis = [kpi(fmt(reg_lv[r][3]), 'kab/kota Awas BMKG, Desember', 'aw', 'sinyal'), kpi(fmt(reg_keca[r]), 'kecamatan Awas', 'aw2', 'pin'),
            kpi(fmt(reg_lv[r][2]), 'kab/kota Siaga tertinggi', 'sg', 'awan'), kpi(fmt(reg_belum[r]), 'kab/kota banjir belum surut, 5 Des', 'nv', 'banjir')]
    nomor = [(i + 1, PC[tuple(ROWKAB[b[0]][0].split('|'))], b[5]) for i, b in enumerate(baris_)]
    lgd = (f'<div class="lg3"><span><i style="background:{WL[3]}"></i>Awas</span><span><i style="background:{WL[2]}"></i>Siaga</span>'
           f'<span><i style="background:{WL[1]}"></i>Waspada</span><span><i style="background:{WL[0]}"></i>Tanpa peringatan</span>'
           f'<span><i class="gk"></i>Batas kab/kota</span>'
           + ''.join(f'<span><i class="kt" style="background:{c}"></i>{t}</span>' for t, c in KAT.values()) + '</div>')
    rows = []
    for i, b in enumerate(baris_):
        k_, bj_, ls_ = risiko(b[0])
        lok = (f'<td class="lk"><div class="nr"><i style="background:{KAT[b[5]][1]}">{i + 1}</i><div><b>{b[0]}</b>'
               f'<div class="l3"><span>{b[1]}</span><em class="ri {k_[0]}">IRBI&nbsp;{k_}</em></div>'
               f'<div class="z1">Zona banjir <i>{juta(bj_)}</i>, longsor <i>{juta(ls_)}</i> jiwa</div></div></div></td>')
        rows.append(f'<tr>{lok}<td>{dasar(b[2], b[0])}</td><td>{b[3]}</td><td>{b[4]}</td></tr>')
    th = ('<thead><tr><th style="width:27%">Lokasi</th><th style="width:28%">Dasar data dan kondisi</th><th style="width:20%">Keterpaparan Nataru</th>'
          '<th style="width:25%">Usulan antisipasi</th></tr></thead>')
    tabel = f'<table class="tb kc">{th}<tbody>{"".join(rows)}</tbody></table>'
    if tata == 'kiri':
        rasio = (bb[3] - bb[2]) / (bb[1] - bb[0])
        W = 600 if rasio < 0.75 else 470
        H = int(W * rasio)
        if H > 430:
            H = 430
            W = int(H / rasio)
        return f'''<div class="fig" id="{id_}" style="width:{LEBAR_WIL.get(r, 1500)}px"><div class="wk" style="--wpeta:{max(W, 360)}px">
  <div class="ki"><div class="pt"><div class="wl2">{r}: peringatan curah hujan BMKG per kecamatan, Desember</div>{peta_wilayah(provs, bb, W, H, nomor)}{lgd}</div>
  {'' if rasio > 1.2 else '<div class="kr4">' + "".join(kpis) + '</div>'}</div>
  <div class="ka">{'<div class="kr4 baris">' + "".join(kpis) + '</div>' if rasio > 1.2 else ''}{tabel}</div></div></div>'''
    W = 870 if r == 'Jawa' else 760
    H = int(W * (bb[3] - bb[2]) / (bb[1] - bb[0]))
    return f'''<div class="fig" id="{id_}" style="width:{LEBAR_WIL.get(r, 1450)}px"><div class="wa wb" style="--wpeta:{W}px">
  <div class="at"><div class="pt"><div class="wl2">{r}: peringatan curah hujan BMKG per kecamatan, Desember</div>{peta_wilayah(provs, bb, W, H, nomor)}{lgd}</div>
  <div class="kr4">{"".join(kpis)}</div></div>
  <div class="ka">{tabel}</div></div></div>'''
SUMATRA = [
    ('Aceh Singkil dan Kota Subulussalam', 'Aceh', f'{lv("Awas", 3)} Singkil Utara; {lv("Siaga", 2)} 13 kecamatan. Per 5 Des, 16 dari 31 desa terdampak di Aceh Singkil belum surut; 2 badan jalan dan 1 jembatan putus, 14 titik jalan terdampak. Subulussalam masih tergenang 10 sampai 40 cm.',
     'Permukiman dan akses jalan antarkecamatan; jalan nasional Subulussalam sudah surut.',
     'Pulihkan jembatan dan akses alternatif; siapkan perahu, tempat pengungsian, dan rujukan kesehatan.', 'segera'),
    ('Tapanuli Tengah dan Mandailing Natal', 'Sumatera Utara', f'{lv("Awas", 3)} 9 kecamatan, termasuk Pandan dan Natal. Banjir Barus berangsur surut per 1 Des; 238 jiwa masih di huntara Bonalumban; 4 akses jalan terdampak.',
     'Jalur lintas barat Sumatra dan permukiman pesisir.',
     'Tutup tanggul jebol; layani pengungsi huntara; periksa lereng ruas lintas barat.', 'segera'),
    ('Langkat dan Labuhanbatu Utara', 'Sumatera Utara', f'{lv("Waspada", 1)} 10 kecamatan. Langkat: 498 jiwa mengungsi, longsor menutup jembatan sehingga 3 dusun terisolasi; Labuhanbatu Utara 30 rumah terisolasi, akses jalan warga putus.',
     'Jalan lintas timur Sumatra Medan ke Rantauprapat.', 'Buka akses dusun terisolasi; layani pengungsi; siapkan perahu dan logistik.', 'segera'),
    ('Kota Padang dan Padang Pariaman', 'Sumatera Barat', f'{lv("Awas", 3)} 25 kecamatan, termasuk Batang Anai dan Lubuk Kilangan. Sumatera Barat berstatus siaga darurat provinsi.',
     'Bandara Internasional Minangkabau (Batang Anai); jalan nasional Padang ke Solok dan Bukittinggi.',
     'Periksa lereng dan drainase jalan nasional; siapkan alat dan operator; pengalihan arus bila tertutup.', 'tuntas'),
    ('Rokan Hilir, Siak, Pekanbaru', 'Riau', f'{lv("Siaga", 2)} 1 kecamatan, {lv("Waspada", 1)} 35. Rokan Hilir hari ke-21 belum surut, 17.612 jiwa terdampak; Pekanbaru, Siak, dan Pelalawan masih tergenang, 885 jiwa mengungsi; 8 kab/kota di Riau berstatus siaga darurat.',
     'Jalan kota Pekanbaru 2,9 km dan jalan Rokan Hilir 5,5 km tergenang.', 'Pantau tinggi muka air; layani pengungsi; siapkan pengalihan arus bila jalan tergenang.', 'segera'),
    ('Kepulauan Riau', 'Kepulauan Riau', f'{lv("Siaga", 2)} 50 kecamatan di 7 kab/kota, termasuk Kota Batam dan Tanjung Pinang; tanpa kecamatan Awas.',
     'Pelabuhan Batam dan Tanjung Pinang; penyeberangan antarpulau.', 'Pantau peringatan gelombang harian; tempat tunggu di pelabuhan.', 'pantau'),
    ('Seluma dan Bengkulu Tengah', 'Bengkulu', f'{lv("Awas", 3)} 4 kecamatan; {lv("Siaga", 2)} 20 kecamatan. Banjir 5 Des: jalan Bengkulu ke Manna di Seluma terdampak dan dilayani jembatan sementara; 113 rumah terendam di Bengkulu Tengah.',
     'Jalan lintas barat Sumatra Bengkulu ke Manna.', 'Tuntaskan jembatan sementara; tandai jalur alternatif; tempatkan alat di dua sisi ruas.', 'segera'),
]
JAWA = [
    ('Koridor Puncak, Kab. Bogor', 'Jawa Barat', f'{lv("Awas", 3)} Cisarua, Caringin, dan 4 kecamatan lain; {lv("Siaga", 2)} Ciawi dan Megamendung. Angin kencang 30 Nov dan 1 Des menumbangkan pohon dan menutup 3 akses jalan, sudah dibuka.',
     'Arus wisata Jakarta ke Puncak; jalur alternatif terbatas.', 'Periksa lereng, saluran, dan dinding penahan ruas utama dan alternatif; tempatkan alat dan operator.', 'tuntas'),
    ('Sukabumi dan Cianjur selatan', 'Jawa Barat', f'{lv("Awas", 3)} 46 kecamatan, termasuk Cisolok, Ciracap, Cidaun. Sepekan terakhir 10 akses jalan dan 3 jembatan terdampak di Sukabumi; jembatan 30 m di Cianjur putus, jembatan sementara dibangun.',
     'Wisata pantai selatan (Ujung Genteng, Cisolok); jalan pegunungan.', 'Periksa ruas rawan longsor; imbauan pengunjung pantai; titik kumpul dan rujukan kesehatan.', 'tuntas'),
    ('Dieng, Wonosobo dan Banjarnegara', 'Jawa Tengah', f'{lv("Awas", 3)} seluruh 15 kecamatan Wonosobo, termasuk Kejajar, dan 17 kecamatan Banjarnegara. Longsor Banjarnegara 28 Nov: 5 jiwa meninggal, 2 jiwa masih dicari, 3 akses jalan rusak berat; pencarian ditutup 5 Des.',
     'Wisata dataran tinggi Dieng; jalan tunggal ke kawasan wisata.', 'Periksa lereng dan drainase terkini; pengaturan pengunjung, tempat tunggu, dan pembukaan akses.', 'segera'),
    ('Cilacap dan Banyumas', 'Jawa Tengah', f'Cilacap: penanganan 4 titik tanggul jebol baru 60% per 30 Nov, pengungsi sudah pulang, jalan provinsi Cilacap ke Jeruklegi terdampak. Banyumas {lv("Awas", 3)} 8 kecamatan, termasuk Baturraden.',
     'Jalan provinsi Cilacap ke Jeruklegi; wisata Baturraden.', 'Tuntaskan tanggul jebol sebelum libur; periksa lereng jalur Baturraden.', 'segera'),
    ('Batu, Pacet, Prigen', 'Jawa Timur', f'{lv("Awas", 3)} Bumiaji (Kota Batu), Pacet dan Trawas (Mojokerto), Prigen (Pasuruan).',
     'Wisata pegunungan Malang Raya dan jalur Batu ke Mojokerto.', 'Periksa lereng jalur pegunungan; batasi kegiatan di sungai dan air terjun bila hujan lebat.', 'tuntas'),
]
BALINUSRA = [
    ('Sukasada, Kab. Buleleng', 'Bali', f'{lv("Awas", 3)} Sukasada, satu-satunya kecamatan Awas di Bali. Longsor Wanagiri ditangani Januari 2026; kondisi terkini belum diperiksa.',
     'Jalur wisata Buleleng ke Bedugul.', 'Periksa lereng dan gorong-gorong; pastikan rute keluar, titik aman, alat, dan layanan kesehatan.', 'tuntas'),
    ('Baturiti dan Penebel, Kab. Tabanan', 'Bali', f'{lv("Siaga", 2)} Baturiti, Penebel, Pupuan, Selemadeg Barat.', 'Kawasan wisata Bedugul dan Jatiluwih.',
     'Periksa akses wisata dan tebing jalan; imbauan pengelola wisata.', 'tuntas'),
    ('Klungkung dan Kota Denpasar', 'Bali', 'Banjir akhir November; tidak ada laporan baru pada 29 Nov sampai 5 Des.', 'Kawasan kota padat pengunjung.',
     'Bersihkan saluran; pantau titik genangan di jalur wisata.', 'pantau'),
    ('Lombok dan Bima', 'Nusa Tenggara Barat', f'{lv("Waspada", 1)} 13 kecamatan di Lombok, termasuk Sembalun. Bima belum surut per 29 Nov, 30 rumah terdampak; Kota Bima dan Dompu sudah surut.', 'Pendakian dan wisata Sembalun.',
     'Koordinasi penutupan jalur pendakian bila hujan lebat; layani warga terdampak Bima.', 'pantau'),
    ('Manggarai Raya', 'Nusa Tenggara Timur', f'{lv("Siaga", 2)} 7 kecamatan Manggarai dan Manggarai Timur; {lv("Waspada", 1)} 53 kecamatan di NTT. Manggarai Barat masih transisi darurat pascagempa.',
     'Ibadah Natal di banyak paroki dan jemaat; Labuan Bajo.', 'Periksa bangunan ibadah dan tempat aman pascagempa; siapkan komunikasi cadangan.', 'verif'),
]
KALIMANTAN = [
    ('Sambas, Bengkayang, Singkawang', 'Kalimantan Barat', f'{lv("Awas", 3)} 17 kecamatan. Sambas: banjir 30 sampai 136 cm belum surut per 3 Des, 1.547 rumah dan 1 jembatan terdampak; berstatus siaga darurat.',
     'Jalan lintas Pontianak ke Sambas dan perbatasan Aruk.', 'Buka akses ke warga terisolasi; siapkan jalur alternatif dan logistik terdekat.', 'segera'),
    ('Kapuas Hulu', 'Kalimantan Barat', f'{lv("Awas", 3)} 19 kecamatan. Tidak ada laporan banjir baru pada 29 Nov sampai 5 Des; pemulihan pascabanjir dipastikan BPBD.',
     'Jalur sungai Kapuas dan jalan lintas utara.', 'Pastikan pemulihan akses; siapkan perahu, logistik, dan komunikasi cadangan.', 'pantau'),
    ('Sintang, Melawi, Ketapang', 'Kalimantan Barat', f'{lv("Awas", 3)} 21 kecamatan. Tidak ada laporan banjir baru pada 29 Nov sampai 5 Des.',
     'Permukiman tepi sungai; akses logistik bergantung jalur sungai.', 'Tempatkan perahu dan logistik di luar area banjir; uji komunikasi desa.', 'segera'),
    ('Banjar dan Banjarbaru', 'Kalimantan Selatan', f'{lv("Siaga", 2)} Aranio, Karang Intan, Banjarbaru Selatan, Cempaka, Landasan Ulin. Kalsel 15 kejadian pada Nataru lalu.',
     'Bandara Syamsudin Noor (Landasan Ulin); jalan Banjarmasin ke Martapura.', 'Siapkan akses alternatif; periksa kebutuhan perahu dan distribusi logistik.', 'pantau'),
    ('Kapuas dan Barito Utara', 'Kalimantan Tengah', f'{lv("Siaga", 2)} 7 kecamatan; {lv("Waspada", 1)} 19 kecamatan. Kapuas: 10.742 jiwa terdampak, 40 titik jalan terdampak, Timpah dan Mantangai masih tergenang 50 sampai 70 cm; Barito Utara air naik 60 cm dan masuk badan jalan.',
     'Jalan dan jalur sungai antarkecamatan.', 'Pantau tinggi muka air; siapkan perahu dan logistik di luar area genangan.', 'segera'),
]
SULAWESI = [
    ('Maros, Pangkep, Makassar', 'Sulawesi Selatan', f'{lv("Awas", 3)} 27 kecamatan, termasuk Mandai (Maros) dan Biringkanaya (Makassar).',
     'Bandara Sultan Hasanuddin (Mandai); Pelabuhan Makassar; wisata Bantimurung.', 'Periksa drainase akses bandara dan pelabuhan; siapkan pompa, operator, dan tempat tunggu.', 'tuntas'),
    ('Gowa, termasuk Malino', 'Sulawesi Selatan', f'{lv("Awas", 3)} 8 kecamatan, termasuk Tinggimoncong (Malino) dan Somba Opu.', 'Wisata pegunungan Malino; jalan Makassar ke Malino.',
     'Periksa lereng jalan Malino; pengaturan pengunjung saat hujan lebat.', 'tuntas'),
    ('Mamasa dan Mamuju', 'Sulawesi Barat', f'{lv("Siaga", 2)} 20 kecamatan.', 'Jalan poros pegunungan Mamasa; peribadatan.',
     'Periksa ruas rawan longsor; siapkan alat dan logistik di dua sisi ruas.', 'pantau'),
    ('Parigi Moutong', 'Sulawesi Tengah', f'{lv("Waspada", 1)} 1 kecamatan. Banjir 2 Des belum surut, 166 rumah dan 502 jiwa terdampak; tanggul jebol ditangani alat berat.',
     'Jalan Trans Sulawesi di pesisir Teluk Tomini.', 'Tutup tanggul jebol; siapkan pengalihan arus bila jalan tergenang.', 'segera'),
    ('Kepulauan Sangihe', 'Sulawesi Utara', f'{lv("Waspada", 1)} 13 kecamatan. Masih transisi darurat ke pemulihan pascagempa sampai 17 Januari 2027.',
     'Ibadah Natal, Pelabuhan Tahuna, dan akses antarpulau.', 'Periksa jalur evakuasi dan komunikasi cadangan; siapkan logistik di pulau yang sulit dijangkau.', 'verif'),
]
MALPAP = [
    ('Kaimana dan Fakfak', 'Papua Barat', f'{lv("Awas", 3)} Buruway, Teluk Etna, Yamor, dan Karas.', 'Kampung pesisir yang bergantung kapal.',
     'Siapkan logistik cadangan dan komunikasi; dukungan antarpulau.', 'verif'),
    ('Tolikara dan Puncak Jaya', 'Papua Pegunungan dan Papua Tengah', f'{lv("Waspada", 1)} 66 kecamatan.', 'Peribadatan Natal; wilayah yang hanya terjangkau pesawat.',
     'Pastikan cadangan logistik dan bahan bakar; komunikasi satelit; penghubung bandara perintis.', 'verif'),
    ('Asmat dan Boven Digoel', 'Papua Selatan', f'{lv("Siaga", 2)} 11 kecamatan; {lv("Waspada", 1)} 24 kecamatan.', 'Kampung tepi sungai; jalur sungai.',
     'Siapkan perahu dan logistik di kampung yang mudah terisolasi.', 'verif'),
    ('Kepulauan Aru dan Kei Besar', 'Maluku', f'{lv("Waspada", 1)} 12 kecamatan.', 'Perjalanan laut antarpulau; peribadatan.',
     'Pantau peringatan gelombang harian BMKG; tempat tunggu di pelabuhan.', 'verif'),
]

SIMPUL = [  # simpul, kab/kec, level, keterangan level, gangguan, layanan, pengampu
    ('Merak', 'Kota Cilegon, Kec. Pulomerak', 0, 'Tanpa peringatan', 'Kepadatan penyeberangan; gelombang tinggi harian', 'Tempat tunggu, air, pangan, sanitasi, kesehatan', 'Kemenhub, ASDP, Korlantas, BPBD Banten'),
    ('Bakauheni', 'Lampung Selatan, Kec. Bakauheni', 0, 'Tanpa peringatan', 'Kepadatan arus balik; gelombang tinggi harian', 'Tempat tunggu dan layanan dasar', 'Kemenhub, ASDP, Polda Lampung, BPBD Lampung'),
    ('Ketapang', 'Banyuwangi, Kec. Kalipuro', 0, 'Tanpa peringatan', 'Kepadatan penyeberangan ke Bali', 'Tempat tunggu dan layanan kesehatan', 'Kemenhub, ASDP, BPBD Jawa Timur'),
    ('Gilimanuk', 'Jembrana, Kec. Melaya', 0, 'Tanpa peringatan', 'Kepadatan penyeberangan ke Jawa', 'Tempat tunggu dan layanan kesehatan', 'Kemenhub, ASDP, BPBD Bali'),
    ('Bandara Sultan Hasanuddin', 'Maros, Kec. Mandai', 3, 'Awas', 'Penundaan dan pengalihan penerbangan saat hujan lebat dan petir; genangan akses bandara dan jalan tol', 'Ruang tunggu penumpang tertunda; pompa dan jalur alternatif', 'Kemenhub, pengelola bandara, BPBD Sulsel'),
    ('Bandara Internasional Minangkabau', 'Padang Pariaman, Kec. Batang Anai', 3, 'Awas', 'Penundaan penerbangan saat hujan lebat dan jarak pandang rendah; genangan dan longsor jalan akses', 'Ruang tunggu penumpang tertunda; jalur alternatif ke Padang dan Bukittinggi', 'Kemenhub, pengelola bandara, BPBD Sumbar'),
    ('Bandara Syamsudin Noor', 'Kota Banjarbaru, Kec. Landasan Ulin', 2, 'Siaga', 'Penundaan penerbangan saat hujan lebat; genangan jalan akses', 'Ruang tunggu penumpang tertunda; jalur alternatif dan pompa', 'Kemenhub, pengelola bandara, BPBD Kalsel'),
    ('Bandara Supadio', 'Kubu Raya, Kec. Sungai Raya', 2, 'Siaga', 'Penundaan penerbangan saat hujan lebat; genangan jalan akses', 'Ruang tunggu penumpang tertunda; jalur alternatif dan pompa', 'Kemenhub, pengelola bandara, BPBD Kalbar'),
]

WISATA = [  # destinasi, lokasi, level, bahaya
    ('Puncak', 'Cisarua, Kab. Bogor', 3, 'longsor, pohon tumbang'), ('Dieng', 'Kejajar, Wonosobo; Batur, Banjarnegara', 3, 'longsor, jalan tunggal'),
    ('Pangalengan dan Kawah Putih', 'Pangalengan, Rancabali, Kab. Bandung', 3, 'longsor'), ('Ujung Genteng dan Cisolok', 'Ciracap, Cisolok, Sukabumi', 3, 'gelombang, longsor'),
    ('Baturraden', 'Baturraden, Banyumas', 3, 'longsor, air terjun'), ('Tawangmangu', 'Tawangmangu, Karanganyar', 3, 'longsor, air terjun'),
    ('Kota Batu', 'Bumiaji, Kota Batu', 3, 'longsor, banjir bandang'), ('Pacet dan Trawas', 'Pacet, Trawas, Mojokerto', 3, 'longsor, sungai'),
    ('Prigen dan Tretes', 'Prigen, Pasuruan', 3, 'longsor, air terjun'), ('Wanagiri', 'Sukasada, Buleleng', 3, 'longsor'),
    ('Malino', 'Tinggimoncong, Gowa', 3, 'longsor'), ('Bantimurung', 'Bantimurung, Maros', 3, 'banjir, sungai'),
    ('Bedugul', 'Baturiti, Tabanan', 2, 'longsor, tebing jalan'), ('Lembang', 'Lembang, Bandung Barat', 2, 'longsor, pohon tumbang'),
    ('Kaliurang', 'Pakem, Sleman', 2, 'banjir lahar dingin, longsor'), ('Pelabuhanratu', 'Palabuhanratu, Sukabumi', 2, 'gelombang, banjir'),
]

# ---------------------------------------------------------------- figur
F = {}
F['g-ringkas'] = f'''<div class="fig" id="g-ringkas" style="width:1500px;height:610px"><div class="rk">
 <div class="ki">
  <div class="hero"><div><span class="es">Executive Summary</span><h3>Nataru 2026/2027 jatuh tepat pada puncak musim hujan</h3><p>Lokasi prioritas ditentukan dari pertemuan peringatan BMKG, dampak yang masih berlangsung, dan kegiatan masyarakat selama Nataru.</p></div></div>
  <div class="ls">
   <div class="l o"><div class="ic">{ik('awan')}</div><div class="t"><i>Ancaman Desember</i><p>BMKG memperingatkan curah hujan tinggi di <b>{fmt(N_KAB)} kab/kota</b>; <b>{fmt(N_LV[3])} kab/kota berlevel Awas</b> di {fmt(N_KEC[2])} kecamatan, terbanyak di Jawa Tengah, Jawa Timur, dan Kalimantan Barat.</p></div><span class="rj">slide 8</span></div>
   <div class="l"><div class="ic">{ik('banjir')}</div><div class="t"><i>Dampak berlangsung</i><p><b>{N_BELUM} dari {len(BANJIR)} kab/kota</b> yang banjir sepekan terakhir belum dilaporkan surut, dengan {fmt(KK_BELUM)} KK terdampak dan {fmt(N_UNGSI)} jiwa masih mengungsi; jalan Bengkulu ke Manna dan jalan nasional Takengon ke Gayo Lues sempat terganggu.</p></div><span class="rj">slide 10</span></div>
   <div class="l"><div class="ic">{ik('buku')}</div><div class="t"><i>Pelajaran Nataru lalu</i><p>Pada 20 Desember 2025 sampai 5 Januari 2026 tercatat <b>{fmt(NL_TOT)} kejadian hidrometeorologi basah</b> di {NL_KAB} kab/kota; {NL_MD} jiwa meninggal dan {fmt(NL_UNG)} jiwa mengungsi.</p></div><span class="rj">slide 7</span></div>
   <div class="l o"><div class="ic">{ik('jalan')}</div><div class="t"><i>Keterpaparan Nataru</i><p><b>Dua belas kawasan wisata pegunungan dan pantai</b> serta dua bandara berada di kecamatan Awas; empat pelabuhan penyeberangan utama tanpa peringatan hujan, tetapi menghadapi kepadatan.</p></div><span class="rj">slide 17</span></div>
   <div class="l"><div class="ic">{ik('truk')}</div><div class="t"><i>Kesiapan</i><p>Pengiriman logistik BNPB ke BPBD pada <b>10 sampai 16 Desember</b>; sedikitnya {SIAGA_KAB} kab/kota di {SIAGA_PROV} provinsi berstatus siaga darurat; kekuatan per lokasi <b>masih perlu dikonfirmasi</b>.</p></div><span class="rj">slide 20</span></div>
  </div>
 </div>
 <div class="ka"><h4>Usulan tindak lanjut</h4>
  <div class="ar s"><div class="no">{ik('pin')}</div><div><b>Sepakati lokasi prioritas</b><span>Diverifikasi BPBD dan instansi teknis</span></div></div>
  <div class="ar"><div class="no">{ik('bendera')}</div><div><b>Tetapkan status siaga darurat</b><span>Di kab/kota berperingatan Awas</span></div></div>
  <div class="ar"><div class="no">{ik('jalan')}</div><div><b>Periksa ruas dan lereng</b><span>Koridor wisata dan jalur alternatif</span></div></div>
  <div class="ar"><div class="no">{ik('tim')}</div><div><b>Layani warga tertahan</b><span>Di pelabuhan, bandara, dan ruas jalan</span></div></div>
  <div class="ar s"><div class="no">{ik('db')}</div><div><b>Satu laporan harian posko</b><span>Sampai arus balik selesai</span></div></div>
 </div>
</div></div>'''

# garis waktu Nataru
hari = [f'2025-12-{d:02d}' for d in range(20, 32)] + [f'2026-01-{d:02d}' for d in range(1, 6)]
mh = max(NL_HARI.values())
HARI_KHUSUS = {'2025-12-25': 'Natal', '2026-01-01': 'Tahun Baru'}


def batang(h):
    n = NL_HARI.get(h, 0)
    k = HARI_KHUSUS.get(h)
    pita = f'<em>{k}</em>' if k else ''
    return (f'<div class="b{" k" if k else ""}{" jan" if h[5:7] == "01" else ""}">{pita}<span class="t">{n}</span>'
            f'<div class="st" style="height:{n / mh * 96:.1f}px"></div><span class="d">{int(h[-2:])}</span></div>')


bar = ''.join(batang(h) for h in hari)
n_des = sum(1 for h in hari if h[5:7] == '12')
F['g-waktu'] = f'''<div class="fig" id="g-waktu" style="width:1500px;height:560px"><div class="gw">
 <div class="jdl">Tahap kegiatan masyarakat dan pekerjaan yang harus selesai sebelumnya</div>
 <div class="th">
  <div class="tp p1"><div class="hd">{ik('cari')}<b>Persiapan</b><span>1 sampai 19 Desember</span></div><ul><li>Pastikan lokasi prioritas bersama BPBD</li><li>Periksa jalan, tebing, saluran air, dan tempat aman</li><li>Pengiriman logistik BNPB ke BPBD 10 sampai 16 Desember</li></ul></div>
  <div class="tp p2"><div class="hd">{ik('jalan')}<b>Perjalanan Natal</b><span>Mengikuti jadwal Kemenhub dan Polri</span></div><ul><li>Aktifkan posko dan tunjuk petugas penghubung</li><li>Uji radio cadangan dan jalan pengganti</li><li>Siagakan petugas di pelabuhan dan jalan yang ramai</li></ul></div>
  <div class="tp p3"><div class="hd">{ik('bintang')}<b>Natal</b><span>24 dan 25 Desember</span></div><ul><li>Periksa bangunan dan jalan masuk gereja</li><li>Amankan gereja yang ramai</li><li>Siagakan ambulans dan rumah sakit rujukan</li></ul></div>
  <div class="tp p2"><div class="hd">{ik('pin')}<b>Libur dan wisata</b><span>26 sampai 30 Desember</span></div><ul><li>Atur pengunjung di kawasan berlevel Awas</li><li>Imbau pengunjung menjauhi sungai, pantai, dan air terjun saat hujan lebat</li><li>Tempatkan alat berat dan operator di titik rawan</li></ul></div>
  <div class="tp p3"><div class="hd">{ik('jam')}<b>Tahun Baru</b><span>31 Desember dan 1 Januari</span></div><ul><li>Jaga keramaian malam di kota dan pantai</li><li>Pantau peringatan cuaca BMKG per jam</li><li>Perbarui data dengan peringatan BMKG Januari 2027</li></ul></div>
  <div class="tp p4"><div class="hd">{ik('panah')}<b>Arus balik</b><span>Mengikuti jadwal Kemenhub dan Polri</span></div><ul><li>Bantu warga yang tertahan di pelabuhan, bandara, dan terminal</li><li>Kirim laporan harian sampai operasi selesai</li><li>Evaluasi bersama setelah operasi</li></ul></div>
 </div>
 <div class="lalu"><div class="ll"><i>Nataru lalu</i><b>{fmt(NL_TOT)}</b><span>kejadian hidrometeorologi basah dalam {len(hari)} hari</span><em>20 Desember 2025 sampai 5 Januari 2026</em></div>
  <div class="gr"><div class="bln" style="grid-template-columns:{n_des}fr {len(hari) - n_des}fr"><div>Desember 2025</div><div class="j">Januari 2026</div></div><div class="bars">{bar}</div></div></div>
</div></div>'''

AMB_PROV, AMB_KAB = 10, 4
top_p = [(k, v) for k, v in NL_PROV.most_common() if v >= AMB_PROV]
mp = top_p[0][1]
prov_bar = ''.join(f'<div class="pb"><span class="n">{p}</span><div class="br"><i style="width:{v / mp * 100:.1f}%"></i></div><b>{v}</b></div>' for p, v in top_p)
top_k = [(k, v) for k, v in NL_KABC.most_common() if v >= AMB_KAB]
SING_P = {'Daerah Istimewa Yogyakarta': 'DI Yogyakarta'}
kab_html = ''.join(f'<div class="kb"><div><b>{k}</b><span>{SING_P.get(NL_KABP[k], NL_KABP[k])}</span></div><em>{v} kejadian</em></div>' for k, v in top_k)
JAWA_P = {'Jawa Barat', 'Jawa Tengah', 'Jawa Timur', 'Banten', 'Daerah Istimewa Yogyakarta', 'DKI Jakarta'}
nl_jawa = sum(v for k, v in NL_PROV.items() if k in JAWA_P)
nl_hari = sum(1 for h in hari if NL_HARI.get(h, 0) > 0)
hmax = max(hari, key=lambda h: NL_HARI.get(h, 0))
BLN_ID = {'12': 'Desember', '01': 'Januari'}
pel = [('jam', f'{round(NL_TOT / len(hari))} kejadian per hari', 'Tidak ada hari tanpa kejadian' if nl_hari == len(hari) else f'Kejadian pada {nl_hari} dari {len(hari)} hari',
        f'Terbanyak {NL_HARI[hmax]} kejadian pada {int(hmax[-2:])} {BLN_ID[hmax[5:7]]}; kesiagaan tidak berhenti saat libur Natal dan tahun baru.'),
       ('pin', f'{round(100 * nl_jawa / NL_TOT)}%', 'Kejadian ada di Jawa',
        f'{nl_jawa} dari {NL_TOT} kejadian, sejalan dengan arus perjalanan dan wisata terbesar.'),
       ('banjir', f'{round(100 * NL_JN["Banjir"] / NL_TOT)}%', 'Kejadian berupa banjir',
        'Disusul cuaca ekstrem yang menumbangkan pohon di jalur perjalanan.')]
pel_html = ''.join(f'<div class="pp"><div class="ic">{ik(i)}</div><div class="tx"><b>{a}</b><i>{t}</i><p>{d}</p></div></div>' for i, a, t, d in pel)
F['g-lalu'] = f'''<div class="fig" id="g-lalu" style="width:1500px;height:600px"><div class="nl">
 <div class="kr">{kpi(fmt(NL_TOT), 'kejadian hidrometeorologi basah', 'nv', 'banjir')}{kpi(fmt(NL_KAB), 'kab/kota terdampak', '', 'pin')}{kpi(fmt(NL_MD), 'jiwa meninggal dunia', 'aw', 'orang')}{kpi(fmt(NL_UNG), 'jiwa mengungsi', 'sg', 'tenda')}</div>
 <div class="bw">
  <div class="kt"><div class="wl">Provinsi dengan {AMB_PROV} kejadian atau lebih</div>{prov_bar}</div>
  <div class="kt"><div class="wl">Jenis kejadian</div>
   <div class="jn"><div class="j b1">{ik('banjir')}<b>{NL_JN['Banjir']}</b><span>banjir</span></div><div class="j b2">{ik('angin')}<b>{NL_JN['Cuaca ekstrem']}</b><span>cuaca ekstrem</span></div><div class="j b3">{ik('longsor')}<b>{NL_JN['Tanah longsor']}</b><span>tanah longsor</span></div></div>
   <div class="wl" style="margin-top:14px">Kab/kota dengan {AMB_KAB} kejadian atau lebih</div>
   <div class="kk">{kab_html}</div></div>
  <div class="kt pel"><div class="wl">Yang dipelajari</div>
   {pel_html}</div>
 </div>
</div></div>'''

lok_html = ''.join(f'<div class="lo"><i style="background:{KAT[k][1]}">{lab}</i><div><b>{j}<em class="ri {IRBI["status"].get(pc, "Sedang")[0]}">IRBI {IRBI["status"].get(pc, "Sedang")}</em></b><span>{d}</span></div></div>' for no, lab, pc, k, j, d, _ in LOK)
F['g-peta'] = f'''<div class="fig" id="g-peta" style="width:1800px;height:780px"><div class="pnw"><div class="pn">
 <div class="kiri"><div class="peta">{peta_nasional()}</div><div class="bawah"><div class="sis"><div class="sj">Jawa dan Bali</div>{peta_jawa()}</div><div class="lgs">
  <div class="lgd"><b>Peringatan curah hujan BMKG, Desember</b><span><i style="background:{WL[3]}"></i>Awas ({N_LV[3]} kab/kota)</span><span><i style="background:{WL[2]}"></i>Siaga ({N_LV[2]})</span><span><i style="background:{WL[1]}"></i>Waspada ({N_LV[1]})</span><span><i style="background:{WL[0]}"></i>Tanpa peringatan</span><span><i class="o"></i>Banjir belum surut ({N_BELUM})</span></div>
  <div class="lgd k"><b>Kategori tindakan</b>{''.join(f'<span><i style="background:{c}"></i>{t}</span>' for t, c in KAT.values())}</div></div></div></div>
 <div class="kanan"><div class="wl">Lokasi prioritas awal, untuk diverifikasi</div><div class="lol">{lok_html}</div></div>
</div>
 <div class="dsr">
  <div class="dp"><div class="dh">{ik('cari')}<b>Dasar pemilihan 17 lokasi</b><span class="st1">Lokasi dipilih bila memenuhi salah satu kriteria berikut</span></div>
   <div class="d3"><div><i>1</i><span><b>Peringatan BMKG level Awas atau Siaga</b> di kecamatan yang ramai saat Nataru: wisata, bandara, jalan utama</span></div>
   <div><i>2</i><span><b>Banjir belum surut</b> atau warga masih mengungsi per 5 Desember</span></div>
   <div><i>3</i><span><b>Pelabuhan dan bandara padat</b> yang menentukan kelancaran perjalanan</span></div></div></div>
  <div class="ir"><div class="dh">{ik('perisai')}<b>Apa itu IRBI?</b></div>
   <p>Indeks Risiko Bencana Indonesia dari InaRISK BNPB: kelas risiko dasar tiap kab/kota, gabungan bahaya, penduduk terpapar, dan kemampuan daerah. Berbeda dengan peringatan cuaca bulan ini.</p>
</div>
 </div>
</div></div>'''

F['g-sumatra'] = tabel_wilayah('g-sumatra', 'Sumatra', SUMATRA, 660)
F['g-jawa'] = tabel_wilayah('g-jawa', 'Jawa', JAWA)
F['g-balinusra'] = tabel_wilayah('g-balinusra', 'Bali dan Nusa Tenggara', BALINUSRA)
F['g-kalimantan'] = tabel_wilayah('g-kalimantan', 'Kalimantan', KALIMANTAN)
F['g-sulawesi'] = tabel_wilayah('g-sulawesi', 'Sulawesi', SULAWESI, 560)
F['g-malpap'] = tabel_wilayah('g-malpap', 'Maluku dan Papua', MALPAP, 560)

LV0 = '<span class="lv0">Tidak ada</span>'
rs = ''.join(f'<tr><td class="lk"><b>{s[0]}</b><span>{s[1]}</span></td><td class="c">{lv(s[3], s[2]) if s[2] else LV0}</td><td>{s[4]}</td><td>{s[5]}</td><td>{s[6]}</td></tr>' for s in SIMPUL)
F['g-simpul'] = f'''<div class="fig" id="g-simpul" style="width:1500px;height:600px"><div class="sp">
 <table class="tb"><thead><tr><th style="width:24%">Pelabuhan atau bandara</th><th style="width:13%">Peringatan hujan BMKG, Desember</th><th style="width:21%">Kemungkinan gangguan</th><th style="width:20%">Layanan bila perjalanan tertahan</th><th style="width:22%">Pengampu layanan</th></tr></thead><tbody>{rs}</tbody></table>
 <div class="ct">{ik('sinyal')}<span><b>Risiko bencana dan kepadatan dicatat terpisah.</b> Kecamatan empat pelabuhan penyeberangan tidak masuk peringatan curah hujan bulanan; gangguan utamanya kepadatan dan cuaca laut harian. Penerbangan juga dapat terganggu abu vulkanik Lewotobi, Semeru, dan Merapi; jadwal mengikuti AirNav dan maskapai.</span></div>
</div></div>'''

FOTO_W = {'Puncak': 'puncak', 'Dieng': 'dieng', 'Pangalengan dan Kawah Putih': 'pangalengan', 'Ujung Genteng dan Cisolok': 'ujunggenteng', 'Baturraden': 'baturraden', 'Tawangmangu': 'tawangmangu', 'Kota Batu': 'batu', 'Pacet dan Trawas': 'pacet', 'Prigen dan Tretes': 'prigen', 'Wanagiri': 'wanagiri', 'Malino': 'malino', 'Bantimurung': 'bantimurung', 'Bedugul': 'bedugul', 'Lembang': 'lembang', 'Kaliurang': 'kaliurang', 'Pelabuhanratu': 'pelabuhanratu'}
ws = ''.join(f'<div class="w" style="--bg:url({{IMG:wis-{FOTO_W[w[0]]}.jpg}})"><div class="h"><b>{w[0]}</b>{lv("Awas" if w[2] == 3 else "Siaga", w[2])}</div><span>{w[1]}</span><em>{w[3]}</em></div>' for w in WISATA)
F['g-wisata'] = f'''<div class="fig" id="g-wisata" style="width:1500px;height:610px"><div class="wi">
 <div class="ki"><div class="wl">Destinasi di kecamatan berperingatan Awas atau Siaga BMKG, Desember</div><div class="gr">{ws}</div></div>
 <div class="ka"><div class="wl">Tindakan pengelola sebelum kegiatan</div>
  <div class="t">{ik('cari')}<div><b>Periksa lereng, pohon, dan bangunan</b><span>Termasuk tebing jalan masuk dan pohon rawan tumbang</span></div></div>
  <div class="t">{ik('jalan')}<div><b>Jalur evakuasi dan akses ambulans</b><span>Rute keluar kedua dan titik kumpul yang sudah diperiksa</span></div></div>
  <div class="t">{ik('sinyal')}<div><b>Batasi kegiatan saat hujan lebat</b><span>Sungai, air terjun, pantai, dan pendakian mengikuti rekomendasi teknis</span></div></div>
  <div class="t">{ik('chat')}<div><b>Sampaikan peringatan ke pengunjung</b><span>Pengelola menerima peringatan BMKG dan BPBD setiap hari</span></div></div>
  <div class="ib">{ik('tugu')}<div><b>Lokasi ibadah Natal skala besar</b><span>Daftar lokasi, jadwal, dan pemeriksaan bangunan dilengkapi bersama Kemenag dan pemerintah daerah.</span></div></div>
 </div>
</div></div>'''

KERJA = [
    ('Penetapan status siaga darurat', 'Kepala daerah', 'BNPB, Kemendagri', 'Keputusan kepala daerah', '10 Des', 'b', f'Sedikitnya {SIAGA_KAB} kab/kota di {SIAGA_PROV} provinsi per 5 Desember'),
    ('Distribusi logistik dan peralatan ke BPBD', 'BNPB', 'BPBD provinsi', 'Berita acara serah terima', '16 Des', 'b', 'Terjadwal 10 sampai 16 Desember'),
    ('Pemeriksaan lereng, drainase, dan dinding penahan', 'Kementerian PU, pemda', 'BPBD', 'Laporan pemeriksaan per ruas', '18 Des', 'v', 'Dilaporkan BPBD per lokasi'),
    ('Perbaikan hambatan akses dan jalur alternatif', 'Pemilik jalan', 'Korlantas, BPBD', 'Ruas dibuka, rute alternatif ditandai', '18 Des', 'v', 'Dilaporkan BPBD per lokasi'),
    ('Penyiapan evakuasi dan tempat aman', 'BPBD, pemda', 'TNI, Polri, Basarnas', 'Tempat aman diperiksa, petugas pendamping', '20 Des', 'v', 'Dilaporkan BPBD per lokasi'),
    ('Uji komunikasi posko dan cadangan', 'BNPB, BPBD', 'Kominfo, operator seluler', 'Hasil uji tercatat', '20 Des', 'v', 'Dilaporkan BPBD per lokasi'),
    ('Layanan warga tertahan di pelabuhan dan bandara', 'Kemenhub, operator', 'BPBD, Kemenkes, Kemensos', 'Rencana layanan dan lokasi tunggu', '18 Des', 'k', 'Memerlukan keputusan Rakor'),
]
STK = {'s': ('Selesai', '#2E7D5B', 'centang'), 'b': ('Sedang berjalan', '#2F86D1', 'panah'), 'm': ('Belum dimulai', '#8C96A3', 'jam'), 'k': ('Perlu keputusan', '#D9600B', 'palu'), 'v': ('Perlu tindak lanjut', '#16324A', 'panah')}
rk = ''.join(f'<tr><td class="lk"><b>{k[0]}</b></td><td>{k[1]}</td><td>{k[2]}</td><td>{k[3]}</td><td class="c"><span class="tg2">{ik("kal")}{k[4]}</span></td><td class="c"><span class="pk" style="background:{STK[k[5]][1]}">{ik(STK[k[5]][2])}{STK[k[5]][0]}</span></td><td>{k[6]}</td></tr>' for k in KERJA)
F['g-kerja'] = f'''<div class="fig" id="g-kerja" style="width:1500px;height:600px"><div class="kj">
 <table class="tb"><thead><tr><th style="width:22%">Pekerjaan antisipasi</th><th style="width:13%">Pengampu</th><th style="width:14%">Pendukung</th><th style="width:16%">Bukti penyelesaian</th><th style="width:9%">Tenggat usulan</th><th style="width:11%">Status</th><th style="width:15%">Keterangan</th></tr></thead><tbody>{rk}</tbody></table>
 <div class="ct">{ik('db')}<span><b>Status per lokasi diisi BPBD dalam satu lembar data lokasi</b>, memuat identitas lokasi, bahaya, keterpaparan, kondisi lapangan, perlindungan warga, kapasitas, tindakan, serta sumber dan waktu data.</span></div>
</div></div>'''

pr = json.loads((REPO / 'public/prediksi/data/prediksi.json').read_text(encoding='utf-8'))['sphere']
ADA_P = [('amb', 56, 'mobil rescue'), ('truk', 105, 'truk tangki air'), ('truk', 47, 'mobil pickup'), ('truk', 50, 'truk serbaguna'),
         ('panci', 40, 'mobil dapur umum'), ('jalan', 70, 'motor trail'), ('tenda', 360, 'set tenda pengungsi'), ('tenda', 500, 'set tenda keluarga'),
         ('perahu', 75, 'perahu polyethylene'), ('bolt', 75, 'mesin perahu'), ('lampu', 2500, 'lampu tenaga surya')]
ADA_L = [('sendok', 55000, 'paket makanan siap saji'), ('lapis', 65000, 'paket selimut'), ('terpal', 45000, 'lembar terpal'),
         ('matras', 65000, 'lembar matras'), ('paket', 30000, 'family kit'), ('matras', 30879, 'lembar kasur lipat')]
STOK_J = [('tenda', 129, 'set tenda pengungsi'), ('tenda', 19, 'unit tenda keluarga'), ('matras', 53100, 'lembar matras'), ('lapis', 34620, 'lembar selimut'),
          ('matras', 9880, 'kasur lipat'), ('terpal', 30913, 'lembar terpal'), ('paket', 20040, 'family kit'), ('sendok', 22500, 'paket makanan siap saji'),
          ('amb', 17, 'mobil rescue'), ('truk', 25, 'mobil pickup')]
STOK_U = [('tenda', 316, 'set tenda keluarga dan pengungsi'), ('matras', 5347, 'lembar matras'), ('matras', 6871, 'kasur lipat dan busa'),
          ('perahu', 24, 'perahu karet, fiber, katamaran'), ('bolt', 16, 'mesin perahu'), ('aliran', 39, 'pompa alkon')]
kotak = lambda xs, kls='': ''.join(f'<div class="g {kls}">{ik(i)}<div><b>{fmt(n)}</b><span>{t}</span></div></div>' for i, n, t in xs)
F['g-kekuatan'] = f"""<div class="fig" id="g-kekuatan" style="width:1500px;height:660px"><div class="kk3">
 <div class="kol"><div class="wl">Pengadaan peralatan 2026</div><div class="gp p4">{kotak(ADA_P)}</div>
  <div class="wl">Pengadaan logistik 2026</div><div class="gp p3">{kotak(ADA_L, 'l')}</div></div>
 <div class="kol st"><div class="wl">Stok penyangga, kondisi baik</div>
  <div class="sub2">Gudang BNPB Jatiasih</div><div class="gp p2">{kotak(STOK_J, 's')}</div>
  <div class="sub2">Gudang UPT BNPB Sumatera Barat</div><div class="gp p2">{kotak(STOK_U, 's')}</div></div>
 <div class="kol sy"><div class="wl">Syarat sebelum lokasi disebut siap</div>
  {''.join(f'<div class="y">{ik(i)}<div><b>{a_}</b><span>{b_}</span><em>{ik("jam")}Perlu konfirmasi: {o}</em></div></div>' for i, a_, b_, o in [('truk', 'Alat, kondisi, dan operator', 'Lokasi penempatan, bahan bakar, sarana angkut', 'Penanganan Darurat, BPBD'), ('tim', 'Personel dan penugasan', 'Kemampuan sesuai bahaya di lokasi', 'BPBD, TNI, Polri'), ('paket', 'Logistik per jenis dan lokasi', 'Kelayakan dan jalur distribusi', 'Logistik dan Peralatan'), ('telp', 'Hasil uji komunikasi', 'Saluran utama dan cadangan', 'Pusdalops, BPBD'), ('jam', 'Waktu mobilisasi', 'Cadangan bila terjadi lebih dari satu bencana', 'Pusdalops, BPBD')])}</div>
</div></div>"""

DP = [('Papua', '10 Des', '6 / 35 / 2', 6, 8, 3, 18, None, 9, 4, 40, 40, 240),
      ('Maluku dan Maluku Utara', '11 Des', '2 / 16 / 4', 4, 4, 4, 1, 1, 1, 1, 28, 15, 168),
      ('Sulawesi', '12 Des', '6 / 56 / 10', 13, 11, 9, 10, 9, 3, 9, 56, 60, 336),
      ('Kalimantan', '13 Des', '5 / 42 / 8', 1, 26, 2, 5, 1, 9, 11, 24, 40, 144),
      ('Bali, NTB, NTT', '14 Des', '3 / 34 / 4', 3, 5, 8, 4, 6, 1, 9, 32, 55, 192),
      ('Sumatera', '15 Des', '10 / 96 / 24', 8, 33, 13, 15, 10, 11, 25, 104, 125, 624),
      ('Jawa', '16 Des', '6 / 74 / 27', 16, 13, 7, 13, 7, 29, 14, 48, 60, 288)]
DL = [('Papua', '10 Des', '6 / 38 / 2', 5840, 6000, 2190, 4020, 5080, 2760),
      ('Maluku dan Maluku Utara', '11 Des', '2 / 17 / 4', 2760, 2820, 1035, 1880, 2380, 1320),
      ('Sulawesi', '12 Des', '6 / 70 / 11', 9080, 9450, 3345, 6200, 8020, 4110),
      ('Kalimantan', '13 Des', '5 / 47 / 12', 5320, 5970, 1995, 3980, 5300, 2010),
      ('Bali, NTB, NTT', '14 Des', '3 / 37 / 4', 4680, 4920, 1755, 3280, 4220, 2100),
      ('Sumatera', '15 Des', '10 / 119 / 35', 16240, 17430, 6090, 11620, 15120, 6930),
      ('Jawa', '16 Des', '5 / 82 / 28', 10480, 11670, 3825, 7640, 10180, 3945)]
sel = lambda v: '-' if v is None else fmt(v)


def tb_dist(rows, kepala, n0):
    tot = [sum(r[i] or 0 for r in rows) for i in range(n0, len(rows[0]))]
    th = ''.join(f'<th>{k}</th>' for k in kepala)
    body = ''.join(f'<tr><td class="lk"><b>{r[0]}</b></td><td class="c"><span class="tg4">{ik("kal")}{r[1]}</span></td><td class="c">{r[2]}</td>'
                   + ''.join(f'<td class="c">{sel(v)}</td>' for v in r[n0:]) + '</tr>' for r in rows)
    body += '<tr class="tot"><td class="lk"><b>Jumlah dikirim</b></td><td></td><td></td>' + ''.join(f'<td class="c">{fmt(v)}</td>' for v in tot) + '</tr>'
    return f'<table class="tb dist"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


F['g-logistik'] = f"""<div class="fig" id="g-logistik" style="width:1500px;height:700px"><div class="lg3x">
 <div class="wl">Distribusi peralatan ke BPBD</div>
 {tb_dist(DP, ['Regional', 'Tiba', 'Prov / kab / kota', 'Mobil rescue', 'Tangki air', 'Truk', 'Pickup', 'Dapur umum', 'Motor trail', 'Perahu', 'Tenda pengungsi', 'Tenda keluarga', 'Lampu surya'], 3)}
 <div class="wl">Distribusi logistik ke BPBD</div>
 {tb_dist(DL, ['Regional', 'Tiba', 'Prov / kab / kota', 'Selimut', 'Matras', 'Kasur lipat', 'Terpal', 'Makanan siap saji', 'Family kit'], 3)}
</div></div>"""

SKN = [('jalan', 'Jalan atau jembatan tidak dapat dilalui', 'Laporan BPBD atau Polri; pemeriksaan pemilik jalan', 'Rute alternatif yang sudah diperiksa; alat dan operator terdekat', 'Pembatasan dan pembukaan oleh pemilik jalan dan Korlantas'),
       ('tugu', 'Tempat ibadah, wisata, atau permukiman terdampak', 'Peringatan BMKG dan BPBD diterima pengelola', 'Jalur evakuasi, pendamping kelompok rentan, tempat aman', 'Pengelola atau pejabat setempat membatasi kegiatan'),
       ('perahu', 'Penyeberangan atau perjalanan tertahan', 'Informasi operator dan otoritas transportasi', 'Tempat tunggu, air, pangan, sanitasi, kesehatan', 'Otoritas transportasi; layanan warga oleh pengampu yang disepakati'),
       ('radar', 'Wilayah terisolasi atau komunikasi terputus', 'Penghubung desa dan radio cadangan', 'Logistik cadangan, transportasi dukungan, cara memeriksa warga', 'Kepala daerah mengaktifkan dukungan; BNPB mendampingi')]
F['g-skenario'] = f'''<div class="fig" id="g-skenario" style="width:1500px;height:600px"><div class="sk">
 <div class="alur">{''.join(f'<div class="a">{ik(i)}<b>{t}</b></div>' for i, t in [('chat', 'Terima informasi'), ('cari', 'Periksa lapangan'), ('palu', 'Putuskan tindakan'), ('truk', 'Kerahkan dukungan'), ('dok', 'Laporkan hasil')])}</div>
 <div class="kol">{''.join(f'<div class="s"><div class="hd">{ik(s[0])}<b>{s[1]}</b></div><dl><div><dt>Pemicu</dt><dd>{s[2]}</dd></div><div><dt>Kesiapan</dt><dd>{s[3]}</dd></div><div><dt>Keputusan</dt><dd>{s[4]}</dd></div></dl></div>' for s in SKN)}</div>
 <div class="ct">{ik('sinyal')}<span><b>Pemicu mengikuti rencana kontinjensi daerah dan rekomendasi teknis.</b> Bila jalur atau komunikasi utama gagal, posko memakai rute kedua yang sudah diperiksa dan radio atau telepon satelit cadangan.</span></div>
</div></div>'''

LG = lambda n: f'<img class="logo" src="{{LOGO:{n}}}">'
F['g-posko'] = f'''<div class="fig" id="g-posko" style="width:1500px;height:610px"><div class="ps2">
 <div class="esk"><div class="jd">{ik('panah')}<b>Jalur laporan dan eskalasi</b><span>naik satu tingkat bila kebutuhan melebihi kemampuan tingkat di bawahnya</span></div>
  <div class="ch">
   <div class="c c1"><i>1</i><div><b>Posko kab/kota</b><span>BPBD kab/kota: laporan harian lokasi prioritas</span></div></div>
   <div class="c c2"><i>2</i><div><b>BPBD provinsi</b><span>Rekap provinsi dan dukungan antarkabupaten</span></div></div>
   <div class="c c3"><i>3</i><div><b>Pusdalops BNPB</b><span>Rekap nasional, logistik, peralatan, pendampingan</span></div></div>
   <div class="c c4"><i>4</i><div><b>Rakor lintas kementerian</b><span>Keputusan lintas kementerian bila diperlukan</span></div></div>
  </div></div>
 <div class="tg3">
  <div class="gr2 in"><div class="gh">{ik('chat')}<b>Memberi informasi ke posko</b></div>
   <div class="k"><div class="lg">{LG('bmkg')}</div><div><b>BMKG</b><span>Peringatan cuaca, hujan, dan gelombang</span></div></div>
   <div class="k"><div class="lg">{LG('kemenhub')}</div><div><b>Kemenhub dan operator</b><span>Kondisi penyeberangan, bandara, kereta, dan jalan</span></div></div>
   <div class="k"><div class="lg">{LG('kemenpu')}</div><div><b>Kementerian PU</b><span>Kondisi ruas jalan dan jembatan</span></div></div></div>
  <div class="ar2">{ik('panah')}</div>
  <div class="hub2"><div class="ic">{ik('gedung')}</div><b>Posko daerah</b><span>BPBD menjadi penghubung tunggal di setiap lokasi prioritas: menerima informasi, memeriksa lapangan, lalu meminta dukungan</span></div>
  <div class="ar2">{ik('panah')}</div>
  <div class="gr2 out"><div class="gh">{ik('tim')}<b>Bergerak bersama posko di lapangan</b></div>
   <div class="k"><div class="lg">{LG('polri')}</div><div><b>Polri dan Korlantas</b><span>Pengaturan lalu lintas dan pengamanan</span></div></div>
   <div class="k"><div class="lg">{LG('basarnas')}</div><div><b>Basarnas dan TNI</b><span>Pencarian, pertolongan, dan pengerahan</span></div></div>
   <div class="k"><div class="lg">{LG('kemenkes')}</div><div><b>Kemenkes dan Kemensos</b><span>Layanan kesehatan dan kebutuhan dasar</span></div></div></div>
 </div>
 <div class="bw3">
  <div>{ik('dok')}<span><b>Format laporan</b>Satu lembar data per lokasi, setiap hari</span></div>
  <div>{ik('radar')}<span><b>Komunikasi cadangan</b>Radio dan telepon satelit di posko prioritas</span></div>
  <div>{ik('chat')}<span><b>Informasi publik</b>Akses dan keselamatan dari satu sumber per wilayah</span></div>
 </div>
</div></div>'''

KEP = [('pin', 'Sepakati daftar lokasi prioritas Nataru yang telah diverifikasi', 'BNPB bersama BPBD', 'BMKG, Kementerian PU, Kemenhub', '10 Des 2026', 'Lembar data per lokasi'),
       ('bendera', 'Kab/kota berperingatan Awas menetapkan status siaga darurat', 'Kepala daerah', 'Kemendagri, BNPB', '10 Des 2026', 'Keputusan kepala daerah'),
       ('jalan', 'Periksa ruas dan lereng koridor wisata beserta jalur alternatif', 'Kementerian PU dan pemda', 'Korlantas, BPBD', '18 Des 2026', 'Laporan pemeriksaan per ruas'),
       ('tim', 'Siapkan layanan warga tertahan di pelabuhan, bandara, dan ruas padat', 'Kemenhub dan operator', 'BPBD, Kemenkes, Kemensos, Basarnas', '18 Des 2026', 'Rencana layanan dan lokasi tunggu'),
       ('truk', 'Tempatkan alat, operator, dan logistik di lokasi prioritas', 'BPBD dan BNPB', 'TNI, Polri', '20 Des 2026', 'Daftar kekuatan terkonfirmasi'),
       ('db', 'Satukan laporan harian posko sampai arus balik', 'BNPB (Pusdalops)', 'Seluruh posko daerah dan instansi', 'Mulai 20 Des', 'Laporan harian dan pembaruan Januari')]
rkp = ''.join(f'<tr><td class="no"><div class="ic">{ik(k[0])}</div></td><td class="lk"><b>{k[1]}</b></td><td>{k[2]}</td><td>{k[3]}</td><td class="c"><span class="tg3">{ik("kal")}{k[4]}</span></td><td>{k[5]}</td></tr>' for k in KEP)
F['g-keputusan'] = f'''<div class="fig" id="g-keputusan" style="width:1500px;height:600px"><div class="kp">
 <table class="tb"><thead><tr><th style="width:5%"></th><th style="width:33%">Usulan keputusan</th><th style="width:15%">Pengampu</th><th style="width:19%">Pihak pendukung</th><th style="width:13%">Tenggat usulan</th><th style="width:15%">Cara memeriksa hasil</th></tr></thead><tbody>{rkp}</tbody></table>
 <div class="ct">{ik('lapis')}<span><b>Dukungan BNPB yang sudah tersedia</b> (logistik dan peralatan 2026, stok penyangga) dipisahkan dari bantuan yang masih berupa kebutuhan atau memerlukan persetujuan; pembiayaan mengikuti sumber dan mekanisme yang berlaku.</span></div>
</div></div>'''

F['g-ringkas-s'] = re.sub(r'<span class="rj">slide \d+</span>', '', F['g-ringkas']).replace('id="g-ringkas"', 'id="g-ringkas-s"').replace('.rk .l{', '.rk .l{')


# ---------------------------------------------------------------- bahaya teknis: longsor (resmi PVMBG + nowcast kita, hipotesis)
PVM = json.loads((REPO / 'public/longsor/data/pvmbg.json').read_text(encoding='utf-8'))
PVM_K = dict(zip(PVM['kec'], PVM['k']))
NOW = json.loads((REPO / 'public/longsor/data/nowcast.json').read_text(encoding='utf-8'))
KRT = json.loads((REPO / 'public/longsor/data/kerentanan.json').read_text(encoding='utf-8'))['kec']
NOW_T = [KRT[i] for i, *_ in NOW['tinggi']]
NOW_S = [KRT[i] for i, *_ in NOW['sedang']]
NOW_PROV = collections.Counter(PROV[k.split('|')[0]] for k in NOW_T)
WIS_LS = [('Lubuk Kilangan, Kota Padang', '13|Kota Padang|Lubuk Kilangan', 'jalan Padang ke Solok'),
          ('Tawangmangu, Karanganyar', '33|Karanganyar|Tawangmangu', 'wisata Tawangmangu'),
          ('Tinggimoncong, Gowa', '73|Gowa|Tinggimoncong', 'wisata Malino'),
          ('Kejajar, Wonosobo', '33|Wonosobo|Kejajar', 'wisata Dieng'),
          ('Batur, Banjarnegara', '33|Banjarnegara|Batur', 'wisata Dieng'),
          ('Cisarua, Kab. Bogor', '32|Bogor|Cisarua', 'koridor Puncak'),
          ('Prigen, Pasuruan', '35|Pasuruan|Prigen', 'wisata Tretes'),
          ('Megamendung, Kab. Bogor', '32|Bogor|Megamendung', 'koridor Puncak')]
WIS_LS = sorted(WIS_LS, key=lambda w: -PVM_K[w[1]][3])
mx = max(PVM_K[w[1]][3] for w in WIS_LS)
ls_bar = ''.join(f'<div class="pb"><span class="n"><b>{w[0]}</b><em>{w[2]}</em></span><div class="br"><i style="width:{PVM_K[w[1]][3] / mx * 100:.0f}%"></i></div><b>{round(PVM_K[w[1]][3] * 100)}%</b></div>' for w in WIS_LS)
NOW_NATARU = [('Cisolok, Cikakak, Kadudampit', 'Sukabumi', 'pantai selatan dan Pelabuhanratu', ['32|Sukabumi|Cisolok', '32|Sukabumi|Cikakak', '32|Sukabumi|Kadudampit']),
              ('Garung', 'Wonosobo', 'jalan menuju Dieng', ['33|Wonosobo|Garung']),
              ('Cisewu, Talegong, Bungbulang', 'Garut', 'jalan selatan Garut', ['32|Garut|Cisewu', '32|Garut|Talegong', '32|Garut|Bungbulang']),
              ('Petungkriyono', 'Pekalongan', 'wisata hutan dan air terjun', ['33|Pekalongan|Petungkriyono']),
              ('Selo', 'Boyolali', 'jalur Merapi dan Merbabu', ['33|Boyolali|Selo']),
              ('Mappak', 'Tana Toraja', 'ibadah Natal di Toraja', ['73|Tana Toraja|Mappak']),
              ('Tanjung Raya', 'Agam', 'Danau Maninjau', ['13|Agam|Tanjung Raya'])]
# figur g-longsor tidak dipakai di deck Revisi 11; nowcast harian berubah, jadi baris yang tidak lagi tinggi disaring, bukan dihentikan
NOW_NATARU = [_nn for _nn in NOW_NATARU if all(k in NOW_T for k in _nn[3])]
now_rows = ''.join(f'<tr><td class="lk"><b>{a}</b><span>{b}</span></td><td>{c}</td></tr>' for a, b, c, _ in NOW_NATARU)
now_prov = ''.join(f'<span><b>{v}</b>{p}</span>' for p, v in NOW_PROV.most_common(6))
F['g-longsor'] = f"""<div class="fig" id="g-longsor" style="width:1500px;height:600px"><div class="lsx">
 <div class="kt"><div class="hd2"><b>Zona kerentanan gerakan tanah PVMBG di kecamatan wisata</b></div>
  <p class="sub">Porsi wilayah kecamatan yang masuk zona tinggi</p>{ls_bar}</div>
 <div class="kt nw"><div class="hd2"><b>Prakiraan cepat longsor sistem BNPB, hujan 7 hari sampai {int(NOW['jendela_akhir'][-2:])} November</b></div>
  <div class="ang"><div><b>{NOW['ringkas']['tinggi']}</b><span>kecamatan bahaya tinggi</span></div><div class="s"><b>{NOW['ringkas']['sedang']}</b><span>kecamatan bahaya sedang</span></div></div>
  <div class="pv2">{now_prov}</div>
  <table class="tb sm"><thead><tr><th>Kecamatan bahaya tinggi di lokasi Nataru</th><th>Kaitan Nataru</th></tr></thead><tbody>{now_rows}</tbody></table></div>
</div></div>"""

# ---------------------------------------------------------------- bahaya teknis: gunung api, gempa, tsunami
RLV = json.loads((REPO / 'public/gunungapi/data/riwayat_level.json').read_text(encoding='utf-8'))
_akhir = {}
for _b in sorted(RLV['baris'], key=lambda x: x['tanggal']):
    _akhir[_b['gunung']] = _b
KAIT = {'Merapi': 'Wisata Kaliurang, Sleman', 'Semeru': 'Pendakian dan wisata Lumajang', 'Lewotobi Laki-laki': 'Ibadah Natal di Flores Timur',
        'Lokon': 'Ibadah Natal di Tomohon', 'Ibu': 'Permukiman Halmahera Barat', 'Anak Krakatau': 'Selat Sunda, lintasan Merak',
        'Awu': 'Sangihe, pemulihan pascagempa', 'Bur Ni Telong': 'Bener Meriah, Aceh', 'Ili Lewotolok': 'Lembata, NTT'}
LVL = {4: ('Awas', 3), 3: ('Siaga', 2), 2: ('Waspada', 1), 1: ('Normal', 0)}
ga = sorted(_akhir.values(), key=lambda b: (-(b['ke'] or 0), b['gunung']))
ga_rows = ''.join(f'<tr><td class="lk"><b>{b["gunung"]}</b></td><td class="c">{lv(LVL[b["ke"]][0], LVL[b["ke"]][1])}</td><td class="c">{(str(b["radius_km"]).replace(".0", "").replace(".", ",") + " km") if b.get("radius_km") else "-"}</td><td>{KAIT[b["gunung"]]}</td></tr>' for b in ga)
RSK = json.loads((REPO / 'public/gempa/data/risiko.json').read_text(encoding='utf-8'))
PANTAI = [('Pandeglang', '36'), ('Lebak', '36'), ('Sukabumi', '32'), ('Kota Padang', '13'), ('Kepulauan Sangihe', '71'), ('Kota Cilegon', '36'),
          ('Lampung Selatan', '18'), ('Banyuwangi', '35'), ('Badung', '51'), ('Buleleng', '51')]
KLS_G = {0: ('Rendah', 0), 1: ('Sedang', 1), 2: ('Tinggi', 2), 3: ('Sangat tinggi', 3)}
def _ts(nm, pv):
    pc = PC[(pv, nm)]
    return JIWA['kab'][pc]['terpapar'][1]
gt_rows = ''.join(f'<tr><td class="lk"><b>{nm}</b></td><td class="c">{lv(KLS_G[RSK["kab"][pv + "|" + nm][6]][0], KLS_G[RSK["kab"][pv + "|" + nm][6]][1])}</td><td class="c">M {str(RSK["kab"][pv + "|" + nm][4]).replace(".", ",")}</td><td class="r">{fmt(int(round(_ts(nm, pv), -2)))}</td></tr>' for nm, pv in PANTAI)
F['g-geologi'] = f"""<div class="fig" id="g-geologi" style="width:1500px;height:600px"><div class="geo">
 <div class="kt"><div class="hd2"><b>Gunung api berstatus di atas Normal</b></div>
  <table class="tb sm"><thead><tr><th>Gunung</th><th>Level</th><th>Radius bahaya</th><th>Kaitan Nataru</th></tr></thead><tbody>{ga_rows}</tbody></table></div>
 <div class="kt"><div class="hd2"><b>Gempa dan tsunami di kab/kota pantai yang ramai saat Nataru</b></div>
  <table class="tb sm"><thead><tr><th>Kab/kota</th><th>Kelas risiko gempa</th><th>Gempa terbesar sejak 2000</th><th>Penduduk di zona tsunami</th></tr></thead><tbody>{gt_rows}</tbody></table>
  <div class="ct s">{ik('sinyal')}<span><b>Waktu gempa tidak dapat diprakirakan.</b> Peringatan tsunami hanya dari BMKG dan berbeda dengan peringatan gelombang tinggi.</span></div></div>
</div></div>"""




def peta_isi(warna, W, H, bb=(94.8, 141.2, -11.2, 6.2), dasar='#E6E9EE'):
    L0, L1, B0, B1 = bb
    X = lambda lon: (lon - L0) / (L1 - L0) * W
    Y = lambda lat: (B1 - lat) / (B1 - B0) * H
    sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" class="pw">']
    for f in geo['features']:
        pc = f['properties']['pcode']
        d = ''
        for ring in _rings(f['geometry']):
            pts, lx, ly = [], None, None
            for q in ring:
                x, y = X(q[0]), Y(q[1])
                if lx is None or abs(x - lx) + abs(y - ly) >= 1.2:
                    pts.append(f'{x:.1f},{y:.1f}'); lx, ly = x, y
            if len(pts) >= 3:
                d += 'M' + 'L'.join(pts) + 'Z'
        if d:
            sv.append(f'<path d="{d}" fill="{warna.get(pc, dasar)}" stroke="#fff" stroke-width=".4"/>')
    return sv, X, Y


def callout(sv, x, y, lx, ly, teks, warna, ikon_seg=False, fs=12.5):
    k_ = fs / 12.5
    w = len(teks) * 7.3 * k_ + 34 * k_
    ax = lx if abs(lx - x) <= abs(lx + w - x) else lx + w
    sv.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ax:.1f}" y2="{ly:.1f}" stroke="#051C2C" stroke-width="1.1"/>')
    if ikon_seg:
        sv.append(f'<path d="M{x:.1f},{y - 8:.1f}L{x + 7:.1f},{y + 5:.1f}L{x - 7:.1f},{y + 5:.1f}Z" fill="{warna}" stroke="#fff" stroke-width="1.3"/>')
    else:
        sv.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#051C2C" stroke="#fff" stroke-width="1.2"/>')
    h_ = 22 * k_
    sv.append(f'<rect x="{lx:.1f}" y="{ly - h_ / 2:.1f}" width="{w:.1f}" height="{h_:.1f}" rx="{h_ / 2:.1f}" fill="#fff" stroke="#051C2C" stroke-width="1.3"/>')
    sv.append(f'<circle cx="{lx + 11 * k_:.1f}" cy="{ly:.1f}" r="{7 * k_:.1f}" fill="{warna}"/>')
    sv.append(f'<text x="{lx + 24 * k_:.1f}" y="{ly + 4.3 * k_:.1f}" class="plb" style="font-size:{fs}px">{teks}</text>')


WG = {3: '#C8102E', 2: '#E8892F', 1: '#F3D37A'}
_wg = {PC[(pv, nm)]: WG[RSK['kab'][pv + '|' + nm][6]] for nm, pv in PANTAI if RSK['kab'][pv + '|' + nm][6] in WG}
_sv, _X, _Y = peta_isi(_wg, 820, 307, (94.8, 141.2, -11.2, 6.2), '#D5DAE0')
GA_LB = {'Bur Ni Telong': (70, 14), 'Anak Krakatau': (30, 272), 'Merapi': (170, 293), 'Semeru': (316, 293), 'Lewotobi Laki-laki': (462, 293),
         'Ili Lewotolok': (575, 232), 'Lokon': (360, 110), 'Awu': (585, 22), 'Ibu': (625, 82)}
GA_POS = json.loads((REPO / 'public/gunungapi/data/gunung.json').read_text(encoding='utf-8'))
for _b in ga:
    _p = GA_POS[_b['gunung']]
    callout(_sv, _X(_p['lon']), _Y(_p['lat']), *GA_LB[_b['gunung']], f'{_b["gunung"]}, {LVL[_b["ke"]][0]}', '#E8892F' if _b['ke'] == 3 else '#E9B949', True)
_sv.append('</svg>')
PETA_GEO = ''.join(_sv)
F['g-geologi'] = F['g-geologi'].replace('style="width:1500px;height:600px"><div class="geo">',
    'style="width:1500px;height:830px"><div class="geo2"><div class="pg"><div class="lg3"><span><i class="tr"></i>Gunung api Siaga</span><span><i class="tr w"></i>Gunung api Waspada</span>'
    '<span><i style="background:#C8102E"></i>Risiko gempa sangat tinggi</span><span><i style="background:#E8892F"></i>Tinggi</span><span><i style="background:#F3D37A"></i>Sedang</span></div>'
    + PETA_GEO + '</div><div class="geo">').replace('</div></div>"""', '</div></div></div>"""') if False else F['g-geologi']
_g = F['g-geologi']
_g = _g.replace('style="width:1500px;height:600px"><div class="geo">', 'style="width:1500px;height:830px"><div class="geo2"><div class="pg"><div class="pm">' + PETA_GEO + '</div><div class="pk2">'
     '<div class="lg3"><span><i class="tr"></i>Gunung api Siaga</span><span><i class="tr w"></i>Gunung api Waspada</span>'
     '<span><i style="background:#C8102E"></i>Risiko gempa sangat tinggi</span><span><i style="background:#E8892F"></i>Tinggi</span>'
     '<span><i style="background:#F3D37A"></i>Sedang</span></div><p>Segitiga menandai gunung api berstatus di atas Normal menurut PVMBG. Warna kab/kota menunjukkan kelas risiko gempa di kab/kota pantai yang ramai saat Nataru.</p></div></div><div class="geo">', 1)
F['g-geologi'] = _g[:-len('</div></div>')] + '</div></div></div>'

# longsor: peta kab/kota berdasarkan prakiraan cepat
_lt = collections.Counter(); _ls = collections.Counter()
for k in NOW_T:
    p, kb, _ = k.split('|'); pc = PC.get((p, kb)); _lt[pc] += 1
for k in NOW_S:
    p, kb, _ = k.split('|'); pc = PC.get((p, kb)); _ls[pc] += 1
_wl = {pc: '#7A4A1F' for pc in _lt if pc}
_wl.update({pc: '#D9A05B' for pc in _ls if pc and pc not in _wl})
_sv2, _X2, _Y2 = peta_isi(_wl, 760, 285)
_sv2.append('</svg>')
F['g-longsor'] = F['g-longsor'].replace('<div class="pv2">', '<div class="mpl">' + ''.join(_sv2) +
    '<div class="lg3"><span><i style="background:#7A4A1F"></i>Kab/kota dengan kecamatan bahaya tinggi</span><span><i style="background:#D9A05B"></i>bahaya sedang</span></div></div><div class="pv2">', 1)
F['g-longsor'] = F['g-longsor'].replace('style="width:1500px;height:600px"><div class="lsx">', 'style="width:1500px;height:880px"><div class="lsx">')


# ================================================================ rancang ulang proporsi slide (1250 px, sekitar 2,3 : 1)
# --- gunung api, gempa, tsunami
_sv, _X, _Y = peta_isi(_wg, 600, 225, (94.8, 141.2, -11.2, 6.2), '#D5DAE0')
GA_LB2 = {'Bur Ni Telong': (50, 12), 'Anak Krakatau': (14, 210), 'Merapi': (156, 212), 'Semeru': (246, 212), 'Lewotobi Laki-laki': (342, 212),
          'Ili Lewotolok': (430, 168), 'Lokon': (282, 84), 'Awu': (430, 18), 'Ibu': (466, 64)}
for _b in ga:
    _p = GA_POS[_b['gunung']]
    callout(_sv, _X(_p['lon']), _Y(_p['lat']), *GA_LB2[_b['gunung']], _b['gunung'], '#E8892F' if _b['ke'] == 3 else '#E9B949', True)
_sv.append('</svg>')
F['g-geologi'] = f"""<div class="fig" id="g-geologi" style="width:1250px"><div class="gx">
 <div class="kt"><div class="hd2"><b>Gunung api di atas Normal dan risiko gempa kab/kota pantai</b></div>
  <div class="mp2">{''.join(_sv)}</div>
  <div class="lg3"><span><i class="tr"></i>Siaga</span><span><i class="tr w"></i>Waspada</span><span><i style="background:#C8102E"></i>Gempa sangat tinggi</span><span><i style="background:#E8892F"></i>Tinggi</span><span><i style="background:#F3D37A"></i>Sedang</span></div>
  <table class="tb sm2"><thead><tr><th>Gunung</th><th>Level</th><th>Radius</th><th>Kaitan Nataru</th></tr></thead><tbody>{ga_rows}</tbody></table></div>
 <div class="kt"><div class="hd2"><b>Gempa dan tsunami di kab/kota pantai yang ramai saat Nataru</b></div>
  <table class="tb sm2"><thead><tr><th>Kab/kota</th><th>Risiko gempa</th><th>Gempa terbesar sejak 2000</th><th>Penduduk zona tsunami</th></tr></thead><tbody>{gt_rows}</tbody></table>
  <div class="ct s">{ik('sinyal')}<span><b>Waktu gempa tidak dapat diprakirakan.</b> Peringatan tsunami hanya dari BMKG dan berbeda dengan peringatan gelombang tinggi.</span></div></div>
</div></div>"""

# --- longsor
_sv2, _X2, _Y2 = peta_isi(_wl, 600, 225)
_sv2.append('</svg>')
F['g-longsor'] = f"""<div class="fig" id="g-longsor" style="width:1250px"><div class="lsy">
 <div class="kt"><div class="hd2"><b>Zona kerentanan gerakan tanah PVMBG di kecamatan wisata</b></div>
  <p class="sub">Porsi wilayah kecamatan yang masuk zona tinggi</p>{ls_bar}</div>
 <div class="kt"><div class="hd2"><b>Prakiraan cepat longsor sistem BNPB, hujan sepekan sampai {int(NOW['jendela_akhir'][-2:])} November</b></div>
  <div class="ang2"><div><b>{NOW['ringkas']['tinggi']}</b><span>kecamatan bahaya tinggi</span></div><div class="s"><b>{NOW['ringkas']['sedang']}</b><span>kecamatan bahaya sedang</span></div>
   <div class="lgv"><span><i style="background:#7A4A1F"></i>Kab/kota berkecamatan bahaya tinggi</span><span><i style="background:#D9A05B"></i>Bahaya sedang</span></div></div>
  <div class="mp2">{''.join(_sv2)}</div>
  <table class="tb sm2"><thead><tr><th>Kecamatan bahaya tinggi di lokasi Nataru</th><th>Kaitan Nataru</th></tr></thead><tbody>{now_rows}</tbody></table></div>
</div></div>"""

# --- kekuatan
F['g-kekuatan'] = f"""<div class="fig" id="g-kekuatan" style="width:1250px"><div class="kk4">
 <div class="kol"><div class="wl">Pengadaan peralatan 2026</div><div class="gp p3 f4">{kotak(ADA_P)}</div>
  <div class="wl">Pengadaan logistik 2026</div><div class="gp p3 f2">{kotak(ADA_L, 'l')}</div></div>
 <div class="kol"><div class="wl">Stok penyangga, kondisi baik</div>
  <div class="sub2">Gudang BNPB Jatiasih</div><div class="gp p2 f4">{kotak(STOK_J, 's')}</div>
  <div class="sub2">Gudang UPT BNPB Sumatera Barat</div><div class="gp p2 f3">{kotak(STOK_U, 's')}</div></div>
 <div class="kol sy"><div class="wl">Syarat sebelum lokasi disebut siap</div>
  {''.join(f'<div class="y">{ik(i)}<div><b>{a_}</b><em>{ik("jam")}{o}</em></div></div>' for i, a_, o in [('truk', 'Alat, kondisi, dan operator', 'Penanganan Darurat, BPBD'), ('tim', 'Personel dan penugasan', 'BPBD, TNI, Polri'), ('paket', 'Logistik per jenis dan lokasi', 'Logistik dan Peralatan'), ('telp', 'Hasil uji komunikasi', 'Pusdalops, BPBD'), ('jam', 'Waktu mobilisasi', 'Pusdalops, BPBD')])}
  <div class="ket2">Setiap syarat dikonfirmasi oleh unit di bawahnya.</div></div>
</div></div>"""

# --- logistik
F['g-logistik'] = f"""<div class="fig" id="g-logistik" style="width:1250px"><div class="lg4">
 <div class="hb">{ik('truk')}<b>Distribusi peralatan ke BPBD</b></div>
 {tb_dist(DP, ['Regional', 'Tiba', 'Prov/kab/kota', 'Rescue', 'Tangki air', 'Truk', 'Pickup', 'Dapur umum', 'Trail', 'Perahu', 'Tenda pengungsi', 'Tenda keluarga', 'Lampu surya'], 3)}
 <div class="hb">{ik('paket')}<b>Distribusi logistik ke BPBD</b></div>
 {tb_dist(DL, ['Regional', 'Tiba', 'Prov/kab/kota', 'Selimut', 'Matras', 'Kasur lipat', 'Terpal', 'Makanan siap saji', 'Family kit'], 3)}
</div></div>""".replace('Maluku dan Maluku Utara', 'Maluku, Maluku Utara')


# ================================================================ putaran 9: gunung api saja, kekuatan sebagai tabel kemampuan, logistik selebar slide
_sv, _X, _Y = peta_isi({}, 1000, 375, (94.8, 141.2, -11.2, 6.2), '#D5DAE0')
GA_LB3 = {'Bur Ni Telong': (78, 20), 'Anak Krakatau': (22, 354), 'Merapi': (240, 354), 'Semeru': (385, 354), 'Lewotobi Laki-laki': (556, 354),
          'Ili Lewotolok': (712, 280), 'Lokon': (445, 142), 'Awu': (712, 31), 'Ibu': (778, 109)}
for _b in ga:
    _p = GA_POS[_b['gunung']]
    callout(_sv, _X(_p['lon']), _Y(_p['lat']), *GA_LB3[_b['gunung']], _b['gunung'], '#E8892F' if _b['ke'] == 3 else '#E9B949', True, 15)
_sv.append('</svg>')
ga_rows2 = ''.join(f'<div class="gr"><div class="n"><b>{b["gunung"]}</b><span>{KAIT[b["gunung"]]}</span></div><div class="lr">{lv(LVL[b["ke"]][0], LVL[b["ke"]][1])}'
                   f'<div class="rd">{("radius " + str(b["radius_km"]).replace(".0", "").replace(".", ",") + " km") if b.get("radius_km") else ""}</div></div></div>' for b in ga)
F['g-geologi'] = f"""<div class="fig" id="g-geologi" style="width:1450px"><div class="gv">
 <div class="kt"><div class="hd2"><b>Gunung api berstatus di atas Normal menurut PVMBG</b></div>
  <div class="mp2">{''.join(_sv)}</div>
  <div class="lg3"><span><i class="tr"></i>Siaga (Level III)</span><span><i class="tr w"></i>Waspada (Level II)</span></div></div>
 <div class="kt"><div class="gh2"><span>Gunung dan kaitan Nataru</span><span>Level dan radius</span></div>{ga_rows2}</div>
</div></div>"""

ITEM_P = [('amb', 'Mobil rescue', 56, 51, 17, None), ('truk', 'Truk tangki air', 105, 100, 4, None), ('truk', 'Truk serbaguna', 50, 46, None, None),
          ('panci', 'Mobil dapur umum', 40, 34, None, None), ('jalan', 'Motor trail', 70, 63, None, 13), ('perahu', 'Perahu', 75, 73, 1, 24),
          ('tenda', 'Tenda pengungsi', 360, 332, 129, 1), ('tenda', 'Tenda keluarga', 500, 395, 19, 315), ('lampu', 'Lampu tenaga surya', 2500, 1992, None, None)]
ITEM_L = [('sendok', 'Makanan siap saji', 55000, 50300, 22500, None), ('lapis', 'Selimut', 65000, 54400, 34620, 28), ('matras', 'Matras', 65000, 58260, 53100, 5347),
          ('matras', 'Kasur lipat', 30879, 20235, 9880, 1401), ('terpal', 'Terpal', 45000, 38620, 30913, 130), ('paket', 'Family kit', 30000, 23175, 20040, None)]


def baris_k(xs):
    out = ''
    for i, nm, a, d, j, u in xs:
        p = round(100 * d / a)
        out += (f'<div class="rk"><div class="nm">{ik(i)}<b>{nm}</b></div><div class="c">{fmt(a)}</div>'
                f'<div class="br"><span><b>{fmt(d)}</b> ({p}%)</span></div>'
                f'<div class="c">{fmt(j) if j else "-"}</div><div class="c">{fmt(u) if u else "-"}</div></div>')
    return out


KEP_K = '<div class="kh"><span>Barang</span><span>Pengadaan 2026</span><span>Dikirim ke BPBD (persen dari pengadaan)</span><span>Gudang Jatiasih</span><span>Gudang UPT Sumbar</span></div>'
F['g-kekuatan'] = f"""<div class="fig" id="g-kekuatan" style="width:1350px"><div class="kk5">
 <div class="kt"><div class="hb">{ik('truk')}<b>Peralatan</b></div>{KEP_K}{baris_k(ITEM_P)}</div>
 <div class="kol"><div class="kt"><div class="hb">{ik('paket')}<b>Logistik</b></div>{KEP_K}{baris_k(ITEM_L)}</div>
  <div class="kt sy2"><div class="hb">{ik('cari')}<b>Pemeriksaan sebelum lokasi disebut siap</b><span class="us">usulan pengampu</span></div><div class="sy5">
  {''.join(f'<div>{ik(i)}<b>{a_}</b><em>{o}</em></div>' for i, a_, o in [('truk', 'Alat dan operator', 'Penanganan Darurat, BPBD'), ('tim', 'Personel dan penugasan', 'BPBD, TNI, Polri'), ('paket', 'Logistik per lokasi', 'Logistik dan Peralatan'), ('telp', 'Uji komunikasi', 'Pusdalops, BPBD'), ('jam', 'Waktu mobilisasi', 'Pusdalops, BPBD')])}</div></div></div>
</div></div>"""
F['g-logistik'] = F['g-logistik'].replace('style="width:1250px"><div class="lg4">', 'style="width:1650px"><div class="lg4">')

# ---------------------------------------------------------------- lampiran: satu lembar data per lokasi prioritas (8 unsur guideline)
import csv as _csv
ROWKAB['Merak, Bakauheni, Ketapang, Gilimanuk'] = ['36|Kota Cilegon', '18|Lampung Selatan', '35|Banyuwangi', '51|Jembrana']
SEMUA_BARIS = {b[0]: b for b in SUMATRA + JAWA + BALINUSRA + KALIMANTAN + SULAWESI + MALPAP}
SEMUA_BARIS['Merak, Bakauheni, Ketapang, Gilimanuk'] = (
    'Merak, Bakauheni, Ketapang, Gilimanuk', 'Banten, Lampung, Jawa Timur, Bali',
    'Kecamatan keempat pelabuhan tanpa peringatan hujan BMKG; gangguan utama kepadatan dan cuaca laut harian.',
    'Kepadatan penyeberangan Nataru menurut Kementerian Perhubungan.',
    'Tempat tunggu, air, pangan, sanitasi, dan layanan kesehatan bila perjalanan tertahan.', 'tuntas')
LOK_BARIS = {1: 'Aceh Singkil dan Kota Subulussalam', 2: 'Tapanuli Tengah dan Mandailing Natal', 3: 'Kota Padang dan Padang Pariaman',
             4: 'Rokan Hilir, Siak, Pekanbaru', 5: 'Seluma dan Bengkulu Tengah', 6: 'Koridor Puncak, Kab. Bogor', 7: 'Sukabumi dan Cianjur selatan',
             8: 'Dieng, Wonosobo dan Banjarnegara', 9: 'Cilacap dan Banyumas', 10: 'Batu, Pacet, Prigen', 11: 'Sukasada, Kab. Buleleng',
             12: 'Sambas, Bengkayang, Singkawang', 13: 'Banjar dan Banjarbaru', 14: 'Maros, Pangkep, Makassar', 15: 'Kepulauan Sangihe',
             16: 'Merak, Bakauheni, Ketapang, Gilimanuk', 17: 'Kaimana dan Fakfak'}
REGIONAL = {'Papua': '91 92 93 94 95 96', 'Maluku': '81 82', 'Sulawesi': '71 72 73 74 75 76', 'Kalimantan': '61 62 63 64 65',
            'Bali Nusa Tenggara': '51 52 53', 'Sumatera': '11 12 13 14 15 16 17 18 19 21', 'Jawa': '31 32 33 34 35 36'}
TIBA = {'Papua': '10 Desember', 'Maluku': '11 Desember', 'Sulawesi': '12 Desember', 'Kalimantan': '13 Desember', 'Bali Nusa Tenggara': '14 Desember', 'Sumatera': '15 Desember', 'Jawa': '16 Desember'}
STOK = {}
for _r in _csv.DictReader(open(HB / 'data/hb/stok_bpbd.csv', encoding='utf-8')):
    STOK[_r['provinsi'].split(' (')[0]] = _r
TENGGAT = {'segera': '10 Desember 2026', 'tuntas': '18 Desember 2026', 'pantau': '20 Desember 2026', 'verif': '10 Desember 2026'}
NAMA_PROV_STOK = {'Daerah Istimewa Yogyakarta': 'DI Yogyakarta'}


def kotak_kab(keys):
    xs, ys = [], []
    for f in geo['features']:
        if f['properties']['pcode'] in [PC[tuple(k.split('|'))] for k in keys]:
            for ring in _rings(f['geometry']):
                xs += [q[0] for q in ring]; ys += [q[1] for q in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    m = max(x1 - x0, y1 - y0) * 0.18 + 0.05
    return x0 - m, x1 + m, y0 - m, y1 + m


def kec_level_kab(keys):
    hasil = {3: [], 2: [], 1: []}
    for k in keys:
        pv, nm = k.split('|')
        for (p, kb, kc), v in KEC.items():
            if p == pv and kb == _n(nm if not nm.startswith('Kota ') else nm):
                hasil[v].append(kc)
    return hasil


def lembar(no):
    nama = LOK_BARIS[no]
    b = SEMUA_BARIS[nama]
    keys = ROWKAB[nama]
    pvs = sorted({k.split('|')[0] for k in keys})
    kls, bj, ls = risiko(nama)
    ts = sum(JIWA['kab'][PC[tuple(k.split('|'))]]['terpapar'][1] for k in keys)
    x0, x1, y0, y1 = kotak_kab(keys)
    W = 470; H = int(W * (y1 - y0) / (x1 - x0)); H = min(max(H, 220), 470)
    W = int(H * (x1 - x0) / (y1 - y0)) if H == 470 else W
    kat = next(l[3] for l in LOK if l[0] == no)
    peta_ = peta_wilayah(pvs, (x0, x1, y0, y1), W, H, [(no, PC[tuple(keys[0].split('|'))], kat)])
    kab_txt = ', '.join(k.split('|')[1] for k in keys)
    prov_txt = ', '.join(dict.fromkeys(PROV[p] for p in pvs))
    lap = [r for r in BANJIR if r[1] in [k.split('|')[1] for k in keys]]
    kondisi = ('; '.join(f'{r[1]}: {r[11]}' + ('' if not r[4] else f' (surut {r[4]})') for r in lap) + '. Laporan harian 29 November sampai 5 Desember 2026.') if lap else \
        'Tidak ada laporan banjir sepekan terakhir; hasil pemeriksaan lapangan BPBD belum diterima.'
    nl_n = sum(NL_KABC.get(k.split('|')[1], 0) for k in keys)
    regs = sorted({r for r, ps in REGIONAL.items() for p in pvs if p in ps.split()})
    stok = [STOK.get(NAMA_PROV_STOK.get(PROV[p], PROV[p])) for p in pvs]
    stok_txt = '; '.join(f'{PROV[p]}: {s["perahu"]} perahu, {s["pompa"]} pompa, {s["tenda"]} tenda' for p, s in zip(pvs, stok) if s) or 'belum dilaporkan.'
    unsur = [
        ('pin', 'Identitas lokasi', f'{prov_txt}. Kab/kota: {kab_txt}.'),
        ('sinyal', 'Bahaya dan akibat', dasar(b[2], nama)),
        ('tim', 'Keterpaparan Nataru', f'{b[3]} Penduduk di zona bahaya InaRISK: banjir {juta(bj)} jiwa, longsor {juta(ls)} jiwa' + (f', tsunami {juta(ts)} jiwa.' if ts else '.')),
        ('cari', 'Kondisi lapangan', kondisi),
        ('perisai', 'Perlindungan warga', f'Nataru lalu: {nl_n} kejadian di kab/kota ini. Jalur evakuasi, tempat aman, dan kelompok rentan diisi BPBD.'),
        ('truk', 'Kapasitas dan kekurangan', f'Logistik BNPB tiba {", ".join(TIBA[r] for r in regs)}. Stok BPBD provinsi: {stok_txt}'),
        ('palu', 'Tindakan dan keputusan', f'{b[4]} Tenggat usulan {TENGGAT[b[5]]}. Penghubung: Kepala Pelaksana BPBD setempat dan Pusdalops BNPB.'),
        ('dok', 'Sumber dan validitas', 'BMKG Desember 2026 (30 Nov); laporan harian BNPB (5 Des); InaRISK 2025; DIBI. Belum dikonfirmasi lapangan.'),
    ]
    kartu = ''.join(f'<div class="u"><div class="uh">{ik(i)}<b>{t}</b></div><p>{x}</p></div>' for i, t, x in unsur)
    return f"""<div class="fig" id="g-lb{no:02d}" style="width:1500px;height:640px"><div class="lb">
 <div class="ki"><div class="hdr"><i style="background:{KAT[kat][1]}">{no}</i><div><b>{nama}</b><span>{prov_txt}</span></div></div>
  <div class="tg">{pil(kat)}<em class="ri {kls[0]}">IRBI {kls}</em></div>
  <div class="mp">{peta_}</div>
  <div class="lg3"><span><i style="background:{WL[3]}"></i>Awas</span><span><i style="background:{WL[2]}"></i>Siaga</span><span><i style="background:{WL[1]}"></i>Waspada</span><span><i class="gk"></i>Batas kab/kota</span></div></div>
 <div class="gr8">{kartu}</div>
</div></div>"""


for _no in range(1, 18):
    F[f'g-lb{_no:02d}'] = lembar(_no)

# ---------------------------------------------------------------- CSS dan tulis
CSS = '''
@font-face{font-family:Roboto;src:url({FR});font-weight:400}
@font-face{font-family:Roboto;src:url({FM});font-weight:500}
@font-face{font-family:Roboto;src:url({FB});font-weight:700}
:root{--navy:#051C2C;--navy2:#16324A;--oranye:#D9600B;--oranye-muda:#FBE7D6;--biru:#2F86D1;--biru-muda:#DCEBF8;--hijau:#2E7D5B;
 --merah:#C8102E;--merah-muda:#F8DDE1;--teks:#1A1A1A;--teks2:#2E3440;--teks3:#6B7280;--garis:#C9CED4;--tint:#F1F3F6}
*{box-sizing:border-box}
body{margin:0;background:#fff;font-family:Roboto,sans-serif;color:var(--teks);font-size:18px;line-height:1.3}
.fig{background:#fff;margin-bottom:40px;position:relative;overflow:hidden}
svg.ik{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}
.wl{font-size:15px;font-weight:700;color:var(--navy);text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px}
.pk{display:inline-flex;align-items:center;gap:5px;white-space:nowrap;color:#fff;border-radius:99px;padding:4px 10px;font-weight:700;font-size:13.5px;line-height:1.15;text-align:left}.pk svg{font-size:14px;flex:none}.lv svg{font-size:12px;flex:none}
.lv{display:inline-flex;align-items:center;gap:3px;border-radius:99px;padding:1px 9px;font-weight:700;font-size:14px;color:#fff;white-space:nowrap;line-height:1.35}
.lv0{display:inline-block;border-radius:99px;padding:1px 10px;font-weight:700;font-size:14px;color:#fff;background:#8C96A3;white-space:nowrap}.lv.aw{background:#C8102E}.lv.sg{background:#E8892F}.lv.ws{background:#E9B949;color:#3A2A00}.lv.nl{background:#8C96A3}
.kpi{border-radius:14px;padding:14px 18px;background:var(--tint);display:flex;flex-direction:column;justify-content:center}
.kpi b{font-size:44px;line-height:1;color:var(--navy)}
.kpi span{font-size:15.5px;color:var(--teks2);margin-top:4px;line-height:1.2}
.kpi.aw{background:#C8102E}.kpi.aw b,.kpi.aw span{color:#fff}
.kpi.aw2{background:var(--merah-muda)}.kpi.aw2 b{color:#C8102E}
.kpi.sg{background:var(--oranye-muda)}.kpi.sg b{color:var(--oranye)}
.kpi.nv{background:var(--navy)}.kpi.nv b,.kpi.nv span{color:#fff}.kpi.ik{flex-direction:row;align-items:center;justify-content:flex-start;gap:14px}.kpi.ik>div:last-child{display:flex;flex-direction:column}.kpi .ki2{width:54px;height:54px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px;flex:none}.kpi.aw .ki2,.kpi.nv .ki2{background:rgba(255,255,255,.18)}.kpi.aw2 .ki2{background:#C8102E}.kpi.sg .ki2{background:var(--oranye)}.kr4 .kpi .ki2{width:42px;height:42px;font-size:22px}
table.tb{width:100%;border-collapse:separate;border-spacing:0;font-size:15.5px;color:var(--teks2)}
table.tb th{background:var(--navy);color:#fff;font-weight:700;font-size:15px;padding:9px 10px;text-align:center;line-height:1.15}
table.tb th:first-child{border-radius:10px 0 0 0}table.tb th:last-child{border-radius:0 10px 0 0}
table.tb td{padding:6px 10px;border-bottom:1.5px solid #E1E5EA;vertical-align:middle;line-height:1.25}
table.tb tbody tr:nth-child(even) td{background:#F7F8FA}
table.tb td.lk b{display:block;color:var(--navy);font-size:16.5px;line-height:1.15}
table.tb td.lk span{display:block;font-size:13.5px;color:var(--teks3);margin-top:2px}table.tb td.lk em.ri{display:inline-block;margin-right:6px;font-style:normal;font-weight:700;font-size:12.5px;border-radius:99px;padding:1px 8px;margin-top:4px;color:#fff;background:#6B7280}table.tb td.lk em.ri.T{background:#16324A}table.tb td.lk span.zj{display:inline!important;font-size:12.5px;color:var(--teks2)}
table.tb td.c{text-align:center}table.tb td.r{text-align:right;font-variant-numeric:tabular-nums}
table.tb td i{color:var(--teks3)}
table.tb tr.tot td{background:var(--biru-muda)!important;font-weight:700;color:var(--navy)}
.ct{display:flex;align-items:center;gap:14px;background:var(--oranye-muda);border-radius:12px;padding:12px 18px;font-size:16px;color:var(--teks2)}
.ct svg{font-size:28px;color:var(--oranye)}.ct b{color:var(--navy)}
/* ringkasan */
.rk{display:grid;grid-template-columns:1fr 400px;gap:18px;height:100%}
.rk .ki{display:flex;flex-direction:column;gap:10px}
.rk .hero{background:var(--navy);border-radius:16px;padding:16px 22px;color:#fff}
.rk .es{display:inline-block;background:var(--oranye);border-radius:99px;padding:3px 14px;font-size:14px;font-weight:700;letter-spacing:.04em}
.rk .hero h3{margin:8px 0 4px;font-size:28px}.rk .hero p{margin:0;font-size:16px;opacity:.88}
.rk .ls{flex:1;display:grid;grid-template-rows:repeat(5,1fr);gap:8px}
.rk .l{display:grid;grid-template-columns:50px 1fr 80px;align-items:center;gap:12px;background:var(--tint);border-radius:12px;padding:6px 14px}
.rk .l.o{background:#FFF4EB}
.rk .l .ic{width:46px;height:46px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px}
.rk .l.o .ic{background:var(--oranye)}
.rk .l i{font-style:normal;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--teks3)}
.rk .l p{margin:1px 0 0;font-size:16px;line-height:1.25;color:var(--teks2)}.rk .l b{color:var(--navy)}
.rk .rj{font-size:13px;font-weight:700;color:var(--navy);background:#fff;border:1.5px solid var(--garis);border-radius:99px;padding:3px 0;text-align:center}
.rk .ka{background:var(--tint);border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:9px}
.rk .ka h4{margin:0 0 2px;font-size:22px;color:var(--navy)}
.rk .ar{flex:1;display:flex;align-items:center;gap:12px;background:#fff;border-radius:12px;padding:8px 12px}
.rk .ar .no{width:44px;height:44px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;flex:none}
.rk .ar.s .no{background:var(--oranye)}
.rk .ar b{display:block;font-size:18px;color:var(--navy)}.rk .ar span{font-size:14.5px;color:var(--teks2)}
/* garis waktu */
.gw{display:flex;flex-direction:column;height:100%;gap:12px}
.gw .jdl{font-size:15px;font-weight:700;color:var(--navy);text-transform:uppercase;letter-spacing:.05em}
.gw .th{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;flex:1}
.gw .tp{border-radius:14px;background:var(--tint);padding:0 0 10px;display:flex;flex-direction:column;overflow:hidden;position:relative}
.gw .tp .hd{padding:10px 14px;height:78px;color:#fff;display:grid;grid-template-columns:34px 1fr;grid-template-rows:auto auto;align-content:center;column-gap:8px;align-items:center}
.gw .tp .hd svg{grid-row:1/3;font-size:30px}.gw .tp .hd b{font-size:20px;line-height:1.1}.gw .tp .hd span{font-size:13.5px;opacity:.9}
.gw .p1 .hd{background:var(--navy)}.gw .p2 .hd{background:var(--biru)}.gw .p3 .hd{background:var(--oranye)}.gw .p4 .hd{background:var(--navy2)}
.gw ul{margin:12px 0 0;padding:0 12px 0 30px;font-size:17px;color:var(--teks2)}.gw li{margin-bottom:9px}
.gw .lalu{display:grid;grid-template-columns:240px 1fr;gap:18px;height:200px;background:#fff;border:2px solid #E1E5EA;border-radius:14px;padding:10px 16px}
.gw .ll{display:flex;flex-direction:column;justify-content:center}.gw .ll i{font-style:normal;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--teks3)}
.gw .ll b{font-size:48px;color:var(--oranye);line-height:1}.gw .ll span{font-size:15.5px;color:var(--teks2);margin-top:4px}.gw .ll em{font-size:13.5px;color:var(--teks3);font-style:normal;margin-top:4px}
.gw .gr{display:flex;flex-direction:column;gap:4px}
.gw .bln{display:grid;gap:6px}.gw .bln div{background:var(--biru-muda);color:var(--navy);font-weight:700;font-size:13.5px;text-align:center;border-radius:6px;padding:2px 0}
.gw .bln div.j{background:var(--navy);color:#fff}
.gw .bars{flex:1;display:grid;grid-template-columns:repeat(17,1fr);gap:6px;align-items:end;border-bottom:2px solid #C9CED4;margin-bottom:22px}
.gw .b{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;position:relative}
.gw .b .st{width:100%;background:#8DB9E4;border-radius:5px 5px 0 0}.gw .b.jan .st{background:var(--biru)}
.gw .b .t{font-size:14px;font-weight:700;color:var(--navy)}.gw .b .d{position:absolute;bottom:-20px;font-size:13.5px;color:var(--teks3)}
.gw .b.k .st{background:var(--oranye)}.gw .b.k .t{color:var(--oranye)}.gw .b.k .d{color:var(--oranye);font-weight:700}
.gw .b em{font-style:normal;font-size:12px;font-weight:700;color:#fff;background:var(--oranye);border-radius:99px;padding:1px 7px;margin-bottom:3px;white-space:nowrap}
/* nataru lalu */
.nl{display:flex;flex-direction:column;gap:14px;height:100%}
.nl .kr{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;height:110px}
.nl .bw{flex:1;display:grid;grid-template-columns:1.05fr 1fr .95fr;gap:14px}
.nl .kt{background:var(--tint);border-radius:14px;padding:14px 16px;display:flex;flex-direction:column}
.nl .pb{display:grid;grid-template-columns:150px 1fr 40px;align-items:center;gap:10px;flex:1;font-size:15.5px}
.nl .pb .br{height:20px;background:#fff;border-radius:6px;overflow:hidden}.nl .pb i{display:block;height:100%;background:var(--biru);border-radius:6px}
.nl .pb b{color:var(--navy);text-align:right}
.nl .jn{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.nl .j{border-radius:12px;color:#fff;padding:10px;display:flex;flex-direction:column;align-items:flex-start}
.nl .j svg{font-size:26px}.nl .j b{font-size:34px;line-height:1.05}.nl .j span{font-size:14.5px}
.nl .j.b1{background:#1D5FAE}.nl .j.b2{background:#4A9CC9}.nl .j.b3{background:var(--oranye)}
.nl .kk{display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:6px;flex:1}
.nl .kb{background:#fff;border-radius:8px;padding:4px 10px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.nl .kb b{display:block;font-size:15px;color:var(--navy);line-height:1.1}.nl .kb span{display:block;font-size:12.5px;color:var(--teks3);line-height:1.1}
.nl .kb em{font-style:normal;font-weight:700;font-size:13px;color:#fff;background:var(--biru);border-radius:99px;padding:3px 10px;white-space:nowrap}
.nl .pel{background:#FFF4EB;gap:8px}.nl .pp{flex:1;display:grid;grid-template-columns:52px 1fr;gap:12px;align-items:center;background:#fff;border-radius:12px;padding:10px 14px}
.nl .pp .ic{width:52px;height:52px;border-radius:50%;background:var(--oranye);color:#fff;display:flex;align-items:center;justify-content:center;font-size:26px}
.nl .pp .tx b{display:block;font-size:26px;line-height:1;color:var(--oranye)}.nl .pp .tx i{display:block;font-style:normal;font-weight:700;font-size:16px;color:var(--navy);margin:3px 0 2px}
.nl .pp .tx p{margin:0;font-size:14px;color:var(--teks2);line-height:1.25}
/* peta */
.pn{display:grid;grid-template-columns:960px 1fr;gap:16px;height:100%}
.pn .kiri{display:flex;flex-direction:column;gap:8px}
.pn .peta{position:relative;height:390px}
.pn .pts{position:absolute;left:0;top:0}
.pn .bawah{display:grid;grid-template-columns:564px 1fr;gap:14px;flex:1}.pn .sis{position:relative;background:#fff;border:1.5px solid var(--navy);border-radius:10px;overflow:hidden;width:564px;height:174px}.pn .lgs{display:grid;grid-template-columns:1fr 1fr;gap:8px;align-content:center;min-width:0}
.pn .sis .pts{position:static;display:block}
.pn .sj{position:absolute;right:8px;top:6px;font-size:13px;font-weight:700;color:var(--navy);background:#fff;border-radius:99px;padding:1px 8px}
.pno{font:700 13px Roboto;fill:#fff}.plb{font-family:Roboto;font-weight:700;fill:#051C2C}
.pn .lgd{display:flex;flex-direction:column;gap:5px;align-items:stretch;font-size:12.5px;min-width:0;overflow:hidden;color:var(--teks2);background:var(--tint);border-radius:10px;padding:10px 12px}.pn .lgd span{display:grid;grid-template-columns:20px 1fr;align-items:center;white-space:nowrap}
.pn .lgd b{color:var(--navy);font-size:12px;text-transform:uppercase;letter-spacing:.04em;line-height:1.2;margin-bottom:2px}
.pn .lgd i{display:block;width:14px;height:14px;border-radius:3px}
.pn .lgd i.o{border:2.5px solid var(--navy);border-radius:50%;background:#fff}
.pn .lgd.k i{border-radius:50%}
.pn .kanan{background:var(--tint);border-radius:14px;padding:10px 10px 8px;overflow:hidden;display:flex;flex-direction:column}
.pn .lol{flex:1;display:grid;grid-template-rows:repeat(17,1fr);gap:2px}
.pn .lo{display:grid;grid-template-columns:28px 1fr;gap:8px;align-items:center;background:#fff;border-radius:8px;padding:0 8px;line-height:1.05}
.pn .lo i{width:26px;height:26px;border-radius:50%;color:#fff;font:700 13px Roboto;font-style:normal;display:flex;align-items:center;justify-content:center}
.pn .lo em.ri{font-style:normal;font-size:11px;font-weight:700;color:#fff;background:#6B7280;border-radius:99px;padding:0 6px;margin-left:6px;vertical-align:1px}.pn .lo em.ri.T{background:#16324A}.pn .lo b{font-size:13.5px;color:var(--navy);display:block;line-height:1.1}.pn .lo span{font-size:12px;color:var(--teks3);line-height:1.1;display:block}
/* wilayah */

.wk{display:grid;grid-template-columns:var(--wpeta) 1fr;gap:16px;align-items:stretch}.wk .ka{display:flex!important;flex-direction:column}.wk .ka .kr4.baris{flex:none}.wk .ka table.tb.kc{flex:1}
.wk .ki,.wa .at .pt,.wk .pt{display:flex;flex-direction:column;gap:6px}
.wk .ki{gap:10px}
.wl2{font-size:14px;font-weight:700;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.pw{display:block;border-radius:10px}
.pno2{font:700 15px Roboto;fill:#fff}
.lg3{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13.5px;color:var(--teks2)}
.lg3 i{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:5px}
.lg3 i.gk{background:none;border:2px solid #051C2C;border-radius:2px}.lg3 i.kt{border-radius:50%}
.kr4{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.kr4 .kpi{padding:8px 12px;min-height:0}.kr4 .kpi b{font-size:26px}.kr4 .kpi span{font-size:12.5px}
.wk .ka,.wa .ka{display:block;overflow:visible}.kr4.baris{grid-template-columns:repeat(4,1fr);margin-bottom:10px}
.wa{display:flex;flex-direction:column;gap:12px}
.wa .at{display:grid;grid-template-columns:var(--wpeta) 1fr;gap:16px}
.wa .at .kr4{grid-template-columns:1fr 1fr;align-content:stretch}.wa table.tb.kc{font-size:17.5px}.wa table.tb.kc th{font-size:17px}.wa table.tb.kc td.lk b{font-size:19px}.wa table.tb.kc td.lk span.pv2{font-size:14.5px!important}.wa table.tb.kc td.lk em.ri{font-size:14px}.wa .kc3 span{font-size:14px}.wa .kc3 b{font-size:17px}.wa table.tb.kc td.lk .zb{grid-template-columns:auto auto;justify-content:start;font-size:15px}.wa table.tb.kc .kd{font-size:16.5px}.wa .kr4 .kpi b{font-size:38px}.wa .kr4 .kpi span{font-size:16.5px}.wa .kr4 .kpi .ki2{width:50px;height:50px;font-size:26px}.wa .lg3{font-size:15px}.wa .wl2{font-size:16px}
table.tb.kc{font-size:14.5px}
table.tb.kc td{padding:5px 8px}
table.tb.kc td.lk .nr{display:grid;grid-template-columns:28px 1fr;gap:8px;align-items:start}
table.tb.kc td.lk .nr>i{width:26px;height:26px;border-radius:50%;color:#fff;font:700 14px Roboto;font-style:normal;display:flex;align-items:center;justify-content:center;margin-top:2px}
.kc3{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:4px}.kc3 span{display:inline-flex;align-items:baseline;gap:4px;border-radius:6px;padding:2px 8px;font-size:12.5px;color:#fff;white-space:nowrap}.kc3 b{font-size:15px}.kc3 .aw{background:#C8102E}.kc3 .sg{background:#D9600B}.kc3 .ws{background:#E9B949;color:#3A2A00}table.tb.kc .lvb{line-height:1.85;font-weight:500;color:var(--navy)}table.tb.kc .lvb .lv{vertical-align:middle;margin-right:2px}table.tb.kc .kd{margin-top:3px;font-size:13.5px;line-height:1.3;color:var(--teks2)}table.tb.kc td.lk b{font-size:15.5px}table.tb.kc td.lk .l2{display:flex;flex-wrap:wrap;align-items:center;gap:2px 6px;margin:3px 0 2px}table.tb.kc td.lk em.ri{white-space:nowrap;flex:none}table.tb.kc td.lk span.pv2{display:block!important;font-size:12.5px;color:var(--teks3);margin-top:1px}table.tb.kc td.lk .l2 em.ri{margin:0}table.tb.kc td.lk .zb{display:grid;grid-template-columns:auto 1fr;column-gap:8px;font-size:12.5px;line-height:1.3}table.tb.kc td.lk .zb span{color:var(--teks3)}table.tb.kc td.lk .zb i{font-style:normal;font-weight:700;color:var(--teks2);white-space:nowrap}table.tb.kc td.lk .zb span{white-space:nowrap}table.tb.kc td.lk span.pv{display:inline!important;font-size:13px;color:var(--teks3)}table.tb.kc td.lk span.zj{display:block!important}
.wy{display:grid;grid-template-columns:230px 1fr;gap:16px;height:100%}
.wy .ki{display:flex;flex-direction:column;gap:9px}.wy .ki .kpi{flex:1}
.wy .ki .wl{background:var(--navy);color:#fff;border-radius:10px;padding:8px 12px;margin:0;font-size:17px;text-align:center}
.wy .ka{overflow:hidden;display:flex}.wy .ka table.tb{height:100%}
/* simpul, kerja, keputusan */
.sp,.kj,.kp{display:flex;flex-direction:column;gap:12px;height:100%}
.sp table.tb,.kj table.tb,.kp table.tb{flex:1}
.kp td.no .ic{width:42px;height:42px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;margin:auto}
.kp .tg3{display:inline-flex;align-items:center;justify-content:center;gap:6px;width:150px;background:var(--oranye);color:#fff;font-weight:700;border-radius:99px;padding:5px 0;font-size:14px}.kp .tg3 svg{font-size:15px}.kj .tg2 svg{font-size:14px;margin-right:4px;vertical-align:-2px}.kj .tg2,.kp .tg2{display:inline-block;background:var(--oranye);color:#fff;font-weight:700;border-radius:99px;padding:4px 10px;font-size:14px}
/* wisata */
.wi{display:grid;grid-template-columns:1fr 430px;gap:16px;height:100%}
.wi .ki{display:flex;flex-direction:column}
.wi .gr{flex:1;display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:1fr;gap:8px}
.wi .w{position:relative;overflow:hidden;border-radius:12px;padding:8px 12px;display:flex;flex-direction:column;justify-content:flex-end;background:linear-gradient(90deg,rgba(5,28,44,.92) 0%,rgba(5,28,44,.72) 55%,rgba(5,28,44,.25) 100%),var(--bg) center/cover}.wi .w .h b{color:#fff!important}.wi .w>span{color:#E6EBF0!important}.wi .w em{color:#FDC48F!important}
.wi .w .h{display:flex;justify-content:space-between;align-items:center;gap:6px}.wi .w .h b{font-size:17px;color:var(--navy);line-height:1.1}
.wi .w .h .lv{color:#fff;margin:0;font-size:13.5px}.wi .w .h .lv.ws{color:#3A2A00}.wi .w>span{font-size:14px;color:var(--teks2);margin-top:3px;line-height:1.2}.wi .w em{font-size:13.5px;color:var(--oranye);font-style:normal;font-weight:700;margin-top:2px}
.wi .ka{background:var(--tint);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:8px}
.wi .t,.wi .ib{flex:1;display:flex;gap:12px;align-items:center;background:#fff;border-radius:10px;padding:8px 12px}
.wi .t svg,.wi .ib svg{font-size:30px;color:var(--navy)}.wi .t b,.wi .ib b{display:block;font-size:17px;color:var(--navy)}
.wi .t span,.wi .ib span{font-size:14.5px;color:var(--teks2)}
.wi .ib{background:var(--oranye-muda)}.wi .ib svg{color:var(--oranye)}
/* kekuatan */
.kk2{display:grid;grid-template-columns:1fr 600px;gap:16px;height:100%}
.kk2 .ki{display:flex;flex-direction:column}
.kk2 .gk{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;flex:1}.kk2 .gk.s{grid-template-columns:repeat(4,1fr);flex:.7}
.kk2 .g{background:var(--tint);border-radius:12px;padding:10px 14px;display:flex;flex-direction:column;justify-content:center}
.kk2 .g svg{font-size:28px;color:var(--oranye)}.kk2 .g b{font-size:34px;color:var(--navy);line-height:1.05}.kk2 .g span{font-size:14.5px;color:var(--teks2)}
.kk2 .gk.s .g{background:var(--biru-muda)}.kk2 .gk.s .g svg{color:var(--biru)}
.kk2 .ka{background:var(--tint);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:8px}
.kk2 .sy .st{border-left:2px solid #E1E5EA;padding-left:12px;display:flex;flex-direction:column;gap:3px}.kk2 .sy .st em{font-style:normal;font-weight:700;font-size:14px;color:var(--oranye);display:flex;align-items:center;gap:6px}.kk2 .sy .st em svg{font-size:16px;color:var(--oranye)}.kk2 .sy .st span{font-size:13px;color:var(--teks2)}.kk2 .sy{flex:1;display:grid;grid-template-columns:34px 1fr 190px;gap:12px;align-items:center;background:#fff;border-radius:10px;padding:6px 12px}
.kk2 .sy svg{font-size:28px;color:var(--navy)}.kk2 .sy b{display:block;font-size:16.5px;color:var(--navy)}.kk2 .sy span{font-size:14px;color:var(--teks2)}
/* logistik */
.lg2{display:grid;grid-template-columns:1fr 400px;gap:16px;height:100%}
.lg2 .ki table.tb{height:100%}.lg2 td.r{text-align:center!important}
.lg2 .ka{background:var(--tint);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:8px}
.lg2 .sf{flex:1;display:grid;grid-template-columns:40px 1fr;column-gap:12px;align-items:center;background:#fff;border-radius:10px;padding:6px 14px}
.lg2 .sf svg{grid-row:1/3;font-size:32px;color:var(--biru)}.lg2 .sf b{font-size:26px;color:var(--navy);line-height:1.05}.lg2 .sf span{font-size:14.5px;color:var(--teks2)}
.ct.s{font-size:14.5px;padding:10px 14px}
/* skenario */
.sk{display:flex;flex-direction:column;gap:12px;height:100%}
.sk .alur{display:grid;grid-template-columns:repeat(5,1fr);gap:22px}
.sk .a{position:relative;background:var(--navy);color:#fff;border-radius:99px;padding:10px 14px;display:flex;align-items:center;gap:10px;justify-content:center}
.sk .a svg{font-size:24px}.sk .a b{font-size:17px}
.sk .a:not(:last-child)::after{content:"";position:absolute;right:-18px;top:50%;transform:translateY(-50%);border-left:13px solid var(--oranye);border-top:9px solid transparent;border-bottom:9px solid transparent}
.sk .kol{flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.sk .s{background:var(--tint);border-radius:14px;padding:10px;display:flex;flex-direction:column;gap:8px}
.sk .s .hd{display:flex;gap:10px;align-items:center;background:var(--oranye);color:#fff;border-radius:10px;padding:10px 12px}
.sk .s .hd svg{font-size:28px}.sk .s .hd b{font-size:17px;line-height:1.15}
.sk dl{margin:0;flex:1;display:grid;grid-template-rows:repeat(3,1fr);gap:6px}
.sk dl>div{background:#fff;border-radius:10px;padding:6px 12px;display:flex;flex-direction:column;justify-content:center}
.sk dt{font-size:12.5px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--teks3)}.sk dd{margin:2px 0 0;font-size:15.5px;color:var(--teks2);line-height:1.22}

.ps2{display:flex;flex-direction:column;gap:12px;height:100%}
.ps2 .esk{background:var(--tint);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:8px}
.ps2 .jd{display:flex;align-items:center;gap:10px}.ps2 .jd svg{font-size:22px;color:var(--oranye)}.ps2 .jd b{font-size:17px;color:var(--navy)}.ps2 .jd span{font-size:14.5px;color:var(--teks2)}
.ps2 .ch{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}
.ps2 .c{position:relative;display:flex;gap:10px;align-items:center;border-radius:12px;padding:10px 14px;color:#fff}
.ps2 .c i{font-style:normal;font-weight:700;width:32px;height:32px;border-radius:50%;background:rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center;flex:none;font-size:16px}
.ps2 .c b{display:block;font-size:17px}.ps2 .c span{font-size:13.5px;opacity:.92;line-height:1.2}
.ps2 .c1{background:var(--oranye)}.ps2 .c2{background:#B4530A}.ps2 .c3{background:var(--navy2)}.ps2 .c4{background:var(--navy)}
.ps2 .c:not(:last-child)::after{content:"";position:absolute;right:-19px;top:50%;transform:translateY(-50%);border-left:14px solid var(--oranye);border-top:10px solid transparent;border-bottom:10px solid transparent}
.ps2 .tg3{flex:1;display:grid;grid-template-columns:1fr 40px 360px 40px 1fr;align-items:stretch}
.ps2 .gr2{border-radius:14px;padding:10px;display:flex;flex-direction:column;gap:8px}
.ps2 .gr2.in{background:var(--biru-muda)}.ps2 .gr2.out{background:#E5F2EA}
.ps2 .gh{display:flex;align-items:center;gap:8px}.ps2 .gh svg{font-size:20px;color:var(--navy)}.ps2 .gh b{font-size:15px;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.ps2 .k{flex:1;display:flex;gap:12px;align-items:center;background:#fff;border-radius:10px;padding:6px 12px}
.ps2 .lg{width:48px;height:48px;display:flex;align-items:center;justify-content:center;flex:none}
.ps2 .lg img{max-width:46px;max-height:46px;object-fit:contain}
.ps2 .lg.ik2,.ps2 .lg.tanpa{background:var(--navy2);border-radius:50%;color:#fff;font-size:26px}
.ps2 .k b{display:block;font-size:16px;color:var(--navy)}.ps2 .k span{font-size:13.5px;color:var(--teks2)}
.ps2 .ar2{display:flex;align-items:center;justify-content:center;font-size:30px;color:var(--oranye)}
.ps2 .hub2{background:var(--oranye);color:#fff;border-radius:18px;padding:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:6px;box-shadow:0 0 0 6px var(--oranye-muda)}
.ps2 .hub2 .ic{font-size:44px}.ps2 .hub2 b{font-size:28px}.ps2 .hub2 span{font-size:15.5px;line-height:1.3}
.ps2 .bw3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.ps2 .bw3 div{display:flex;gap:10px;align-items:center;background:var(--tint);border-radius:12px;padding:8px 14px}
.ps2 .bw3 svg{font-size:24px;color:var(--biru)}.ps2 .bw3 span{font-size:14px;color:var(--teks2)}.ps2 .bw3 b{display:block;font-size:15.5px;color:var(--navy)}

.lsx{display:grid;grid-template-columns:1fr 1.1fr;gap:16px;height:100%}
.lsx .kt,.geo .kt{background:var(--tint);border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:8px}
.hd2{display:flex;align-items:center;gap:10px}.hd2 b{font-size:17px;color:var(--navy);line-height:1.2}
.hd2 span{font-size:12.5px;font-weight:700;color:#fff;border-radius:99px;padding:3px 10px;white-space:nowrap}
.hd2 .rs{background:var(--navy)}.hd2 .hp{background:#8C96A3}.hd2 .an{background:var(--biru)}
.lsx .sub{margin:0;font-size:13.5px;color:var(--teks3)}
.lsx .pb{display:grid;grid-template-columns:250px 1fr 50px;align-items:center;gap:10px;flex:1;background:#fff;border-radius:8px;padding:2px 10px}
.lsx .pb .n b{display:block;font-size:14.5px;color:var(--navy)}.lsx .pb .n em{font-style:normal;font-size:12.5px;color:var(--teks3)}
.lsx .pb .br{height:16px;background:var(--tint);border-radius:5px;overflow:hidden}.lsx .pb i{display:block;height:100%;background:#8B5A2B;border-radius:5px}
.lsx .pb>b{color:var(--navy);text-align:right;font-size:15px}
.lsx .ang{display:grid;grid-template-columns:1fr 1fr;gap:8px}.lsx .ang div{background:#fff;border-radius:10px;padding:6px 12px;display:flex;align-items:baseline;gap:8px}
.lsx .ang b{font-size:30px;color:#8B5A2B}.lsx .ang .s b{color:var(--oranye)}.lsx .ang span{font-size:13.5px;color:var(--teks2)}
.lsx .pv2{display:flex;flex-wrap:wrap;gap:6px}.lsx .pv2 span{background:#fff;border-radius:99px;padding:2px 10px;font-size:12.5px;color:var(--teks2)}.lsx .pv2 b{color:#8B5A2B;margin-right:4px}
table.tb.sm{font-size:13.5px}table.tb.sm th{font-size:13px;padding:6px 8px}table.tb.sm td{padding:4px 8px;background:#fff}table.tb.sm td.lk b{font-size:14px}table.tb.sm td.lk span{font-size:12px}
.geo{display:grid;grid-template-columns:1fr 1fr;gap:16px;height:100%}

.lb{display:grid;grid-template-columns:480px 1fr;gap:16px;height:100%}
.lb .ki{display:flex;flex-direction:column;gap:8px}
.lb .hdr{display:flex;align-items:center;gap:12px}.lb .hdr i{width:44px;height:44px;border-radius:50%;color:#fff;font:700 20px Roboto;font-style:normal;display:flex;align-items:center;justify-content:center;flex:none}
.lb .hdr b{display:block;font-size:21px;color:var(--navy);line-height:1.15}.lb .hdr span{font-size:14px;color:var(--teks3)}
.lb .tg{display:flex;gap:8px;align-items:center}.lb .tg em.ri{font-style:normal;font-weight:700;font-size:13px;border-radius:99px;padding:4px 10px;color:#fff;background:#6B7280}.lb .tg em.ri.T{background:#16324A}
.lb .mp{flex:1;display:flex;align-items:center;justify-content:center;background:#F4F7FA;border-radius:10px;overflow:hidden}
.lb .gr8{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(4,1fr);gap:8px}
.lb .u{background:var(--tint);border-radius:12px;padding:8px 12px;display:flex;flex-direction:column;gap:3px;overflow:hidden}
.lb .uh{display:flex;align-items:center;gap:8px}.lb .uh svg{font-size:18px;color:var(--oranye)}.lb .uh b{font-size:14px;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.lb .u p .kd{margin:0}.lb .u p{margin:0;font-size:13.5px;line-height:1.3;color:var(--teks2)}

.pnw{display:flex;flex-direction:column;gap:12px;height:100%}.pnw .pn{height:640px;grid-template-columns:960px 1fr}.pnw .lo b{font-size:16px!important}.pnw .lo span{font-size:13.5px!important}.pnw .lo i{width:30px;height:30px;font-size:15px}.pnw .lo em.ri{font-size:12.5px!important}.dsr .dh .st1{font-size:14px;color:var(--teks3);margin-left:8px}.dsr .d3 span,.dsr .ir p{font-size:15px!important}.dsr .dh b{font-size:17px!important}
.dsr{flex:1;display:grid;grid-template-columns:1.7fr 1fr;gap:12px}
.dsr .dp,.dsr .ir{background:var(--tint);border-radius:14px;padding:10px 14px;display:flex;flex-direction:column;gap:8px}
.dsr .ir{background:#E8EDF3}
.dsr .dh{display:flex;align-items:center;gap:8px}.dsr .dh svg{font-size:20px;color:var(--oranye)}.dsr .dh b{font-size:16px;color:var(--navy)}
.dsr .d3{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.dsr .d3 div{background:#fff;border-radius:10px;padding:8px 10px;display:flex;gap:10px;align-items:flex-start}
.dsr .d3 i{font-style:normal;font-weight:700;width:26px;height:26px;border-radius:50%;background:var(--oranye);color:#fff;display:flex;align-items:center;justify-content:center;flex:none;font-size:14px}
.dsr .d3 span{font-size:13.5px;color:var(--teks2);line-height:1.3}.dsr .d3 b{color:var(--navy)}
.dsr .ir p{margin:0;font-size:13.5px;line-height:1.35;color:var(--teks2)}
.dsr .ik3{display:flex;gap:8px}.dsr .ik3 span{font-size:12.5px;font-weight:700;color:#fff;border-radius:99px;padding:3px 10px}.dsr .ik3 .T{background:#16324A}.dsr .ik3 .S{background:#6B7280}

.kk3{display:grid;grid-template-columns:560px 1fr 400px;gap:14px;height:100%}
.kk3 .kol{display:flex;flex-direction:column;gap:6px}
.kk3 .gp{display:grid;gap:6px}.kk3 .p4{grid-template-columns:repeat(3,1fr)}.kk3 .p3{grid-template-columns:repeat(3,1fr)}.kk3 .p2{grid-template-columns:repeat(2,1fr)}
.kk3 .g{display:flex;gap:8px;align-items:center;background:var(--tint);border-radius:10px;padding:6px 10px}
.kk3 .g svg{font-size:22px;color:var(--oranye);flex:none}.kk3 .g b{display:block;font-size:20px;color:var(--navy);line-height:1.05}.kk3 .g span{font-size:12.5px;color:var(--teks2);line-height:1.15}
.kk3 .g.l svg{color:var(--biru)}.kk3 .g.s{background:var(--biru-muda);padding:5px 9px}.kk3 .g.s svg{color:var(--biru);font-size:20px}.kk3 .g.s b{font-size:18px}
.kk3 .sub2{font-size:13.5px;font-weight:700;color:var(--biru);margin-top:2px}
.kk3 .sy{background:var(--tint);border-radius:14px;padding:12px}
.kk3 .y{flex:1;display:grid;grid-template-columns:30px 1fr;gap:10px;align-items:center;background:#fff;border-radius:10px;padding:4px 12px;min-height:0}.kk3 .sy{gap:6px}
.kk3 .y>svg{font-size:24px;color:var(--navy)}.kk3 .y b{display:block;font-size:15px;color:var(--navy)}.kk3 .y span{display:block;font-size:12.5px;color:var(--teks2)}
.kk3 .y em{display:flex;align-items:center;gap:5px;font-style:normal;font-weight:700;font-size:12.5px;color:var(--oranye);margin-top:2px}.kk3 .y em svg{font-size:13px}
.lg3x{display:flex;flex-direction:column;gap:6px;height:100%}
table.tb.dist{font-size:14.5px}table.tb.dist th{font-size:13.5px;padding:6px 6px}table.tb.dist td{padding:4px 6px}
table.tb.dist td.lk b{font-size:14.5px}.tg4{display:inline-flex;align-items:center;gap:4px;background:var(--oranye);color:#fff;font-weight:700;border-radius:99px;padding:2px 9px;font-size:13px;white-space:nowrap}.tg4 svg{font-size:13px}

.geo2{display:flex;flex-direction:column;gap:10px;height:100%}.geo2 .pg{display:grid;grid-template-columns:820px 1fr;gap:16px;align-items:center}.geo2 .pk2{background:var(--tint);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:10px}.geo2 .pk2 .lg3{flex-direction:column;font-size:14.5px}.geo2 .pk2 p{margin:0;font-size:14px;color:var(--teks2);line-height:1.35}.geo2 .geo{flex:1}
.lg3 i.tr{width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-bottom:12px solid #E8892F;border-radius:0}.lg3 i.tr.w{border-bottom-color:#E9B949}
.lsx .mpl{display:flex;flex-direction:column;gap:4px}

.gx{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.gx .kt,.lsy .kt{background:var(--tint);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:6px}
.gx .hd2 b,.lsy .hd2 b{font-size:17px}
.mp2{display:flex;justify-content:center}.mp2 svg{border-radius:8px}
table.tb.sm2{font-size:15px}table.tb.sm2 th{font-size:14px;padding:6px 8px}table.tb.sm2 td{padding:3px 8px;background:#fff}
table.tb.sm2 td.lk b{font-size:15px;white-space:nowrap}table.tb.sm2 td{white-space:nowrap}table.tb.sm2 td.lk span{font-size:12.5px}table.tb.sm2 .lv{font-size:13px}
.gx .kt:last-child table.tb.sm2 td{padding:6px 8px}
.lsy{display:grid;grid-template-columns:520px 1fr;gap:14px}.lsy .pb{flex:none!important;padding:7px 12px!important}
.lsy .sub{margin:0;font-size:14px;color:var(--teks3)}
.lsy .pb{display:grid;grid-template-columns:210px 1fr 48px;align-items:center;gap:10px;flex:1;background:#fff;border-radius:8px;padding:2px 12px}
.lsy .pb .n b{display:block;font-size:15.5px;color:var(--navy)}.lsy .pb .n em{font-style:normal;font-size:13px;color:var(--teks3)}
.lsy .pb .br{height:18px;background:var(--tint);border-radius:5px;overflow:hidden}.lsy .pb i{display:block;height:100%;background:#8B5A2B;border-radius:5px}
.lsy .pb>b{color:var(--navy);text-align:right;font-size:16px}
.ang2{display:grid;grid-template-columns:auto auto 1fr;gap:8px;align-items:center}
.ang2>div:not(.lgv){background:#fff;border-radius:10px;padding:4px 12px;display:flex;align-items:baseline;gap:8px}
.ang2 b{font-size:28px;color:#8B5A2B}.ang2 .s b{color:var(--oranye)}.ang2 span{font-size:13.5px;color:var(--teks2)}
.lgv{display:flex;flex-direction:column;gap:3px;font-size:13px;color:var(--teks2)}.lgv i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.lsy table.tb.sm2 td{padding:2px 8px}
.kk4{display:grid;grid-template-columns:480px minmax(0,1fr) 300px;gap:12px}.kk4 .gp{grid-auto-rows:auto!important}.kk4 .g{padding:7px 10px!important}.kk4 .y{flex:none!important;padding:10px 12px!important}
.kk4 .kol{display:flex;flex-direction:column;gap:6px}
.kk4 .gp{display:grid;gap:6px;grid-auto-rows:1fr}.kk4 .p3{grid-template-columns:repeat(3,1fr)}.kk4 .p2{grid-template-columns:repeat(2,1fr)}
.kk4 .f4{flex:4}.kk4 .f3{flex:3}.kk4 .f2{flex:2}
.kk4 .g{display:flex;gap:8px;align-items:center;background:var(--tint);border-radius:10px;padding:4px 10px}
.kk4 .g svg{font-size:24px;color:var(--oranye);flex:none}.kk4 .g b{display:block;font-size:23px;color:var(--navy);line-height:1.05}.kk4 .g span{font-size:13px;color:var(--teks2);line-height:1.15}
.kk4 .g.l svg{color:var(--biru)}.kk4 .g.s{background:var(--biru-muda)}.kk4 .g.s svg{color:var(--biru)}
.kk4 .sub2{font-size:14.5px;font-weight:700;color:var(--biru)}
.kk4 .sy{background:var(--tint);border-radius:14px;padding:10px}
.kk4 .y{flex:1;display:grid;grid-template-columns:30px 1fr;gap:10px;align-items:center;background:#fff;border-radius:10px;padding:4px 12px}
.kk4 .y>svg{font-size:26px;color:var(--navy)}.kk4 .y b{display:block;font-size:16px;color:var(--navy);line-height:1.2}
.kk4 .y em{display:flex;align-items:center;gap:5px;font-style:normal;font-weight:700;font-size:13.5px;color:var(--oranye);margin-top:3px}.kk4 .y em svg{font-size:14px}
.kk4 .ket2{font-size:12.5px;color:var(--teks3)}
.lg4{display:flex;flex-direction:column;gap:6px}.lg4 table.tb.dist td{padding:4px 6px!important}.lg4 table.tb.dist{font-size:17px!important}.lg4 table.tb.dist th{font-size:15.5px!important}.lg4 table.tb.dist td.lk b{font-size:17px!important}
.lg4 .hb{display:flex;align-items:center;gap:8px}.lg4 .hb svg{font-size:22px;color:var(--oranye)}.lg4 .hb b{font-size:16px;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.lg4 table.tb.dist{flex:1;font-size:15.5px}.lg4 table.tb.dist th{font-size:14px;padding:6px 5px}.lg4 table.tb.dist td{padding:3px 5px}.lg4 table.tb.dist td.lk b{font-size:15.5px}
table.tb.kc td.lk .l3{display:flex;align-items:center;gap:6px;margin:2px 0}table.tb.kc td.lk .l3 span{font-size:13px;color:var(--teks3)}table.tb.kc td.lk .l3 em.ri{margin:0}
table.tb.kc td.lk .z1{font-size:13px;color:var(--teks3);white-space:nowrap}table.tb.kc td.lk .z1 i{font-style:normal;font-weight:700;color:var(--teks2)}
.wa.wb table.tb.kc{font-size:16px}.wa.wb table.tb.kc td{padding:4px 8px}.wa.wb table.tb.kc td.lk b{font-size:17px}.wa.wb table.tb.kc .kd{font-size:15px}
.wa.wb table.tb.kc td.lk .z1,.wa.wb table.tb.kc td.lk .l3 span{font-size:14px}.wa.wb .kr4 .kpi b{font-size:32px}.wa.wb .kr4 .kpi span{font-size:15px}
.wa.wb .at{align-items:stretch}

.gv{display:grid;grid-template-columns:1030px 1fr;gap:14px;align-items:stretch}.gv .kt:first-child{justify-content:center}
.gv .kt{background:var(--tint);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:6px}
.gv .hd2 b{font-size:18px}.gv .lg3{font-size:15px}
.gv .gh2,.gv .gr{display:grid;grid-template-columns:1fr 104px;align-items:center;gap:8px}
.gv .gh2{background:var(--navy);color:#fff;border-radius:8px;padding:8px 12px;font-size:14px;font-weight:700}.gv .gh2 span:not(:first-child){text-align:center}
.gv .gr{flex:1;background:#fff;border-radius:8px;padding:3px 12px}.gv .gr .lr{display:flex;flex-direction:column;align-items:center;gap:2px}
.gv .gr .n b{display:block;font-size:16px;color:var(--navy);line-height:1.2}.gv .gr .n span{display:block;font-size:13px;color:var(--teks2);line-height:1.2}
.gv .gr .lv{font-size:13.5px}.gv .gr .rd{font-size:13px;font-weight:700;color:var(--navy);white-space:nowrap}
.kk5{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.kk5 .kol{display:flex;flex-direction:column;gap:14px}
.kk5 .kt{background:var(--tint);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:5px}
.kk5 .hb{display:flex;align-items:center;gap:8px}.kk5 .hb svg{font-size:22px;color:var(--oranye)}.kk5 .hb b{font-size:17px;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.kk5 .kh,.kk5 .rk{display:grid;grid-template-columns:200px 90px 1fr 90px 90px;gap:8px;align-items:center}
.kk5 .kh{background:var(--navy);color:#fff;border-radius:8px;padding:6px 10px;font-size:13px;font-weight:700;line-height:1.15}.kk5 .kh span:not(:first-child){text-align:center}
.kk5 .rk{background:#fff;border-radius:8px;padding:6px 10px}
.kk5 .nm{display:flex;align-items:center;gap:8px}.kk5 .nm svg{font-size:22px;color:var(--oranye);flex:none}.kk5 .nm b{font-size:15.5px;color:var(--navy)}
.kk5 .c{text-align:center;font-size:15.5px;color:var(--navy);font-weight:500}
.kk5 .br{text-align:center}.kk5 .bt{height:12px;background:var(--tint);border-radius:6px;overflow:hidden}.kk5 .bt i{display:block;height:100%;background:var(--biru);border-radius:6px}
.kk5 .br span{font-size:13.5px;color:var(--teks2);white-space:nowrap}.kk5 .br span b{font-size:15.5px;color:var(--navy)}
.kk5 .sy2{flex:1}.kk5 .hb .us{font-size:13px;color:var(--teks3);margin-left:6px}.kk5 .sy5{flex:1;display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.kk5 .sy5 div{background:#fff;border-radius:10px;padding:8px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:4px;justify-content:center}
.kk5 .sy5 svg{font-size:26px;color:var(--navy)}.kk5 .sy5 b{font-size:14px;color:var(--navy);line-height:1.15}.kk5 .sy5 em{font-style:normal;font-size:12px;font-weight:700;color:var(--oranye)}
/* posko */
.ps{display:grid;grid-template-columns:1fr 470px 1fr;grid-template-rows:1fr auto;gap:14px;height:100%}
.ps .kol{display:flex;flex-direction:column;gap:8px}
.ps .k{flex:1;display:flex;gap:12px;align-items:center;background:var(--tint);border-radius:12px;padding:8px 14px}
.ps .k.nv{background:var(--navy)}.ps .k.nv b,.ps .k.nv span{color:#fff}
.ps .lg{width:58px;height:58px;display:flex;align-items:center;justify-content:center;flex:none}
.ps .lg img{max-width:56px;max-height:56px;object-fit:contain}
.ps .lg.ik2{background:var(--navy2);border-radius:50%;color:#fff;font-size:30px}
.ps .lg.tanpa{background:var(--navy2);border-radius:50%}
.ps .k b{display:block;font-size:17.5px;color:var(--navy)}.ps .k span{font-size:14.5px;color:var(--teks2)}
.ps .tg{display:flex;flex-direction:column;gap:10px}.ps .tg .hub{flex:1.3;justify-content:center}.ps .tg .es{flex:1}
.ps .hub{background:var(--oranye);color:#fff;border-radius:20px;padding:22px;text-align:center;display:flex;flex-direction:column;align-items:center;box-shadow:0 0 0 8px var(--oranye-muda)}
.ps .hub svg{font-size:44px}.ps .hub b{font-size:28px;margin-top:6px}.ps .hub span{font-size:16px;opacity:.95}
.ps .es{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.ps .es div{background:var(--tint);border-radius:10px;padding:8px;display:flex;flex-direction:column;justify-content:center;font-size:15.5px!important;text-align:center;font-size:14.5px;color:var(--navy);font-weight:700;line-height:1.15}
.ps .es i{display:block;font-style:normal;width:26px;height:26px;border-radius:50%;background:var(--navy);color:#fff;margin:0 auto 4px;line-height:26px}
.ps .bw2{grid-column:1/4;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.ps .bw2 div{display:flex;gap:10px;align-items:center;background:var(--biru-muda);border-radius:12px;padding:10px 14px}
.ps .bw2 svg{font-size:28px;color:var(--biru)}.ps .bw2 span{font-size:14.5px;color:var(--teks2)}.ps .bw2 b{display:block;font-size:16.5px;color:var(--navy)}
'''
html_hb = (HB / 'gambar/gambar.html').read_text(encoding='utf-8')
sym = html_hb.split('{IKON}', 1)[1].split('</svg>', 1)[0]
out = ('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Diagram paparan Kepala BNPB, Rakor Angkutan Nataru 2026/2027</title>'
       f'<style>{CSS}</style></head><body><svg width="0" height="0" style="position:absolute">{{IKON}}{sym}'
       '<symbol id="i-kal" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></symbol></svg>\n'
       + '\n'.join(F.values()) + '\n</body></html>')
(DI / 'gambar.html').write_text(out, encoding='utf-8')
print('figur', len(F), 'kab peringatan', N_KAB, 'awas', N_LV[3], 'siaga', N_LV[2], 'waspada', N_LV[1], 'kec awas', N_KEC[2],
      'belum surut', N_BELUM, 'peta belum', len(BELUM_PC), 'nataru lalu', NL_TOT, NL_KAB, NL_MD, NL_UNG, 'pusat lok', [p for _, _, p, *_ in LOK if p not in PUSAT])
print('reg awas', {r: c[3] for r, c in reg_lv.items()}, 'kec', reg_keca, 'belum', reg_belum)
_tak = [k for k in BM if k not in PC]
print('BMKG tak cocok peta', len(_tak), _tak)
