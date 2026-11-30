"""Laporan harian 301126 (5 slide: Ringkasan, Rincian lokasi, OMC Aceh, OMC Sumut, Status siaga),
data WA Koordalops 29-30 Nov 07.00 WIB, BMKG & PVMBG 30 Nov 06.00 WIB, OMC Aceh & Sumut 28 Nov 2026."""
import datetime as dt, json, os, re as _re, shutil, subprocess, sys, zipfile as Z

S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator'))
sys.path.insert(0, G)
os.chdir(G)

import harian, wa_harian

AWAL = os.environ.get('VERSI_AWAL', '1') == '1'
ALT2 = os.environ.get('ALT', '2') == '2'
if AWAL:
    sys.path.insert(0, S)
    import desain_kemarin
    desain_kemarin.pasang(('judul', 's2') if ALT2 else desain_kemarin.NAMA)

for _j, _w in (
    ('banjir', ('2F86D1', 'DCEBF8')),
    ('cuaca', ('3D6B5A', 'E3EDE8')),
    ('angin', ('3D6B5A', 'E3EDE8')),
    ('longsor', ('A07A32', 'F4ECDC')),
    ('gempabumi', ('4B4F58', 'E6EAF0')),
):
    harian.JENIS_LAIN[_j] = harian.JENIS_LAIN[_j][:2] + _w
harian.JENIS_LAIN['kegagalan_teknologi'] = ('Kegagalan teknologi', 'api', '4B4F58', 'E6EAF0')

OUT = S
os.makedirs(OUT, exist_ok=True)
T = dt.date(2026, 11, 30)
harian.angka_karhutla = lambda kej, web, tanggal, jam: (T, '07:00', set(), lambda k: {})


def wa_normal(t):
    t = _re.sub(r'\n(\d+) ?\.(?=Bencana)', r'\n\1. ', t)
    t = _re.sub(r'\n(Bencana Alam Tanah Longsor di Kab\. Kebumen)', r'\n1. \1', t)
    t = t.replace('- ⁠', '- ')
    t = _re.sub(r'\bKab (?=[A-Z])', 'Kab. ', t).replace('*(Pengkinian data)*', '(Pengkinian Data)').replace('*(Pengkinian Data*)', '(Pengkinian Data)')
    t = _re.sub(r'\bKota\. (?=[A-Z])', 'Kota ', t)
    t = _re.sub(r'\*([A-Z])\. Prov\.\s+', r'*\1. Prov. ', t)
    t = _re.sub(r'\n\* ', '\n- ', t)
    t = _re.sub(r'\nDetail:', '\n- Detail:', t)
    t = t.replace('*(Kejadian Baru)*', ' (Kejadian Baru)').replace('*(Pengkinian Data)*', ' (Pengkinian Data)')
    t = _re.sub(r',?\s*Prov\.\s*[A-Za-z ]+?(?=\s+\((?:Kejadian Baru|Pengkinian Data)\))', '', t)
    t = t.replace('Bencana Alam Angin Kencang', 'Bencana Alam Cuaca Ekstrem')
    t = t.replace('Bencana Alam Cuaca Ekstrim', 'Bencana Alam Cuaca Ekstrem')
    t = _re.sub(r'Bencana Alam Cuaca Ekstrem\s+\(Angin Kencang\)', 'Bencana Alam Cuaca Ekstrem', t)
    t = t.replace('Bencana Alam Longsor ', 'Bencana Alam Tanah Longsor ')
    t = _re.sub(r'  +', ' ', t)
    n_ = len(_re.findall(r'\n\d+\.\s', t))
    print('WA: kejadian dirinci', n_)
    return _re.sub(r'(sejumlah\s+)\d+', lambda m: m[1] + str(n_), t)


BMKG_TEKS = open(f'{S}/wa-bmkg.txt', encoding='utf-8').read().replace('Sumatra ', 'Sumatera ')
_WA_TEKS = wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read())
wa = wa_harian.koordalops(_WA_TEKS, pagi=True)
for x in wa['kejadian']:
    if x['lokasi'] == 'Bangkalan' and x['jenis'] == 'lainnya':
        x['jenis'] = 'kegagalan_teknologi'
w = wa_harian.bmkg(BMKG_TEKS)

ke = os.path.join(OUT, 'kerja-301126')
harian.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla')
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh
D = harian.susun(wa, web, T, None)
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))

# Tanggal MULAI diverifikasi dari arsip harian (Subulussalam 19 Nov, Aceh Singkil 14 Nov, Cianjur 26 Nov,
# Cilacap 27 Nov, Tapanuli Tengah / Banyumas banjir / Banjarnegara longsor 28 Nov).
# Kota Tangerang Selatan (Pengkinian Data, kondisi sudah aman dan kondusif) dibuang sesuai aturan ongoing 11 Nov.
BERLANGSUNG = {
    ('banjir', 'Kota Subulussalam'): '2026-11-19',
    ('banjir', 'Aceh Singkil'): '2026-11-14',
    ('banjir', 'Tapanuli Tengah'): '2026-11-28',
    ('cuaca', 'Kota Tangerang Selatan'): '2026-11-28',
    ('longsor', 'Cianjur'): '2026-11-26',
    ('banjir', 'Banyumas'): '2026-11-28',
    ('longsor', 'Banjarnegara'): '2026-11-28',
    ('banjir', 'Cilacap'): '2026-11-27',
}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
MULAI_BARU = {KJ(x): '2026-11-29' for x in D['kejadian'] if x.get('baru')}

lama = [f"{x['jenis']} {x['lokasi'] or x['prov']}" for x in D['kejadian'] if not x.get('baru') and KJ(x) not in BERLANGSUNG]
D['kejadian'] = [x for x in D['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['kejadian'] = [x for x in wa['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['laporan'] = len(D['kejadian'])
for x in D['kejadian']:
    x['baru'] = KJ(x) in MULAI_BARU
    x['mulai'] = MULAI_BARU.get(KJ(x)) or BERLANGSUNG[KJ(x)]
    # Samakan dengan Slide 2: angka KK dari baris Pengungsi (bukan Dampak) tidak dijumlah ke kolom DAMPAK.
    if (x['jenis'], x['lokasi']) in (('longsor', 'Banjarnegara'), ('banjir', 'Aceh Selatan')):
        x['angka'].pop('kk', None)
    elif x['lokasi'] == 'Bangkalan':
        x['dampak_pil'] = '1 KK'
    elif x['lokasi'] == 'Kota Tangerang Selatan':
        x['lok_teks'] = 'Kota Tangsel'
    elif x['lokasi'] == 'Ogan Komering Ulu':
        x['lok_teks'] = 'Kab. OKU'
print('dibuang:', lama, '| tampil:', len(D['kejadian']))

json.dump({**D, 'kejadian': [{**x, 'perhatian': False} for x in D['kejadian']]}, open(os.path.join(ke, 'data.json'), 'w'), ensure_ascii=False, indent=1)
if os.environ.get('UNGGAH_DALOPS') == '1':
    subprocess.run([sys.executable, 'scripts/data/dalops_banjir.py', '--unggah'], cwd=os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..')))

tpl = os.path.join(G, 'cache', 'templat', 'harian-221026.pptx')
if os.path.isdir(os.path.join(ke, 'tpl')):
    shutil.rmtree(os.path.join(ke, 'tpl'))
Z.ZipFile(tpl).extractall(os.path.join(ke, 'tpl'))
subprocess.run(['node', os.path.join(G, 'harian_peta.mjs'), ke], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['node', os.path.join(G, 'harian_ikon.mjs'), ke], check=True, stdout=subprocess.DEVNULL)

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 301126.pptx')
dk = harian.Deck(ke, D, wa, w, T, None)
dk.BJ = None
dk.TANPA_BARU = False
dk.V3 = dk.KRIS_ISI = True
dk.ALT_RINCI = False
dk.CD_PIL = 960120
dk.INFO_PIL = True
dk.LAMPIRAN = False
dk.SIAGA = True
dk.GA_GAYAS = ['lingkaran']


def pvmbg_normal(t):
    t = _re.sub(r'Level \*([IV]+ \(\w+\))\*', r'Level \1', t)
    t = _re.sub(r'(?m)^> LAPORAN KHUSUS GUNUNG API PADA LEVEL (\w+) \((\w+)\)\s*$', lambda m: f'*Laporan khusus gunung api pada Level {m[1]} ({m[2]})*', t)
    t = _re.sub(r'(?m)^\*\d+\. (Gn\. )', r'*\1', t)
    t = t.replace('*Laporan Khusus Gunung Api pada', '*Laporan khusus gunung api pada')
    t = _re.sub(r'(?m)^\*(Visual|Kegempaan|Rekomendasi):\*[ \t]*$', r'\1:', t)
    return _re.sub(r'(\*Gn\. [^(*\n]+?) \([^)]*\)\*', r'\1*', t)


_pvmbg_asli = wa_harian.pvmbg
wa_harian.pvmbg = lambda t: _pvmbg_asli(pvmbg_normal(t))
dk.GA = wa_harian.pvmbg(open(f'{S}/wa-pvmbg.txt', encoding='utf-8').read())
print('PVMBG', dk.GA['jam'], dk.GA['level'], [(g_['nama'], g_['level'], len(g_['visual']), len(g_['gempa']), len(g_['rekom']), g_['radius'], g_['sektor']) for g_ in dk.GA['gunung']])
dk.LAMP_TAMBAH = []

if AWAL and ALT2:
    dk.TANPA_KONDISI = True
    dk.KARTU_ALT = dk.SIAGA_INFO = dk.TINDAK_INFO = True
    dk.KOLOM_MULAI = False
    dk.INFO_Y = (1280160, 5010912)
    dk.PERINGATAN_PETA = [
        (95.75, 5.10, '|Hujan lebat', 'oranye', 'kiri'),
        (100.30, -0.70, 'Sumbar|Hujan lebat', 'oranye', 'kiri'),
        (106.30, -2.00, 'Kep. Babel|Hujan lebat', 'oranye', 'kanan'),
        (105.00, -4.70, 'Lampung|Hujan lebat', 'oranye', 'kanan'),
        (106.85, -5.92, 'Jakarta|Hujan lebat', 'oranye', 'kiri'),
        (115.30, -8.45, 'Bali|Hujan lebat', 'oranye', 'kanan'),
        (121.00, -9.70, 'NTT|Hujan lebat', 'oranye', 'kanan'),
        (122.30, 0.70, 'Gorontalo|Hujan lebat', 'oranye', 'kiri'),
        (124.70, 1.30, 'Sulut|Angin kencang', 'oranye', 'kanan'),
        (127.90, 0.70, 'Malut|Hujan lebat', 'oranye', 'kanan'),
        (135.80, -3.30, 'Papua Tengah|Hujan lebat', 'oranye', 'kiri'),
        (139.60, -4.50, 'Papua Pegunungan|Hujan lebat', 'oranye', 'kiri'),
    ]
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', 'Memantau banjir di lima provinsi berdampak pada ±9.635 KK serta OMC Aceh dan Sumut.'),
        ('longsor_putih', 'Tanah longsor', 'Mencari dua korban tertimbun di Banjarnegara (5 MD) dan memantau Cianjur.'),
        ('angin_putih', 'Cuaca ekstrem', 'Mengkaji cepat ±33 rumah terdampak di Banten, Jawa Barat, dan Jawa Timur.'),
    ]
    dk.PERINGATAN_KET = True
    dk.RES_T = 1520000
    dk.PERINGATAN_BARIS = [
        (
            'hujansolid_oranye',
            'Hujan lebat',
            'Aceh, Sumut, Sumbar, Sumsel,\nKep. Babel, Bengkulu, Lampung,\nBanten, DKI Jakarta, Jabar,\nJatim, Bali, NTT, Gorontalo,\nMalut, Papua Tengah,\nPapua Pegunungan',
            'Siaga',
            'oranye',
            '27–30 November',
        ),
        (
            'anginsolid_oranye',
            'Angin kencang',
            'Sulawesi Utara',
            'Berpotensi',
            'oranye',
            '27–30 November',
        ),
    ]
    dk.tindak = lambda: [
        ('awas_putih', 'Peringatan dini', [
            '•  Hujan lebat Siaga berlaku di 17 provinsi (27–30 Nov)',
            '•  Potensi angin kencang di Sulawesi Utara (27–30 Nov)',
        ])
    ]

    judul_asli = dk.judul

    def _judul_jenis(a):
        nm_ = lambda j: 'kekeringan' if j == 'kekeringan' else (lambda v: v[0][0].lower() + v[0][1:])(harian.JENIS_LAIN[j])
        urut_ = ['banjir', 'cuaca', 'kekeringan'] + [j for j in harian.JENIS_LAIN if j not in ('banjir', 'cuaca')]
        hit_ = [(n_, nm_(j)) for j in urut_ for n_ in [sum(1 for x in D['kejadian'] if x['jenis'] == j)] if n_]
        o_ = [(a[0][0].rstrip(': ') + ': Terdapat ', *a[0][1:]), a[1], (' kejadian bencana dengan rincian ', *a[0][1:])]
        for i_, (n_, l_) in enumerate(hit_):
            if i_:
                o_.append((', dan ' if i_ == len(hit_) - 1 and len(hit_) > 2 else ' dan ' if i_ == len(hit_) - 1 else ', ', *a[0][1:]))
            o_ += [(harian.f0(n_), *a[1][1:]), (' ' + l_, *a[0][1:])]
        return o_

    dk.judul = lambda: (lambda a, b: (_judul_jenis(a), b))(*judul_asli())
    _jx = dk.judul_xml
    dk.judul_xml = lambda j_, sz_: _jx(j_, min(sz_, 1800))

_ib = harian.Deck.info_bencana


def _info_gabung(s_, *a_, **k_):
    asli_ = s_.LN
    grup_ = {}
    for x in asli_:
        grup_.setdefault((x['jenis'], x['prov']), []).append(x)

    def satu(xs):
        if len(xs) == 1:
            return xs[0]
        kk_ = sum(x['angka'].get('kk') or 0 for x in xs)
        md_ = sum(x['angka'].get('meninggal') or 0 for x in xs)
        dp_ = None if kk_ or md_ else 'Pendataan'
        return {**xs[0], 'lok_teks': f'{len(xs)} kab/kota', 'dampak_pil': dp_, 'angka': {'kk': kk_, 'meninggal': md_}}

    s_.LN = [satu(v) for v in grup_.values()]
    print('tabel info: baris', len(asli_), '->', len(s_.LN))
    try:
        return _ib(s_, *a_, **k_)
    finally:
        s_.LN = asli_


harian.Deck.info_bencana = _info_gabung

sys.path.insert(0, S)
import rincian, omc_buat

_TIMPA = {
    ('banjir', 'Kota Subulussalam'): {'kerusakan': '±2.010 rumah, jalan, lahan, fasilitas'},
    ('banjir', 'Aceh Singkil'): {'kerusakan': '±3.585 rumah, 15 jalan, 5 jembatan, 5 tiang listrik'},
    ('banjir', 'Nagan Raya'): {'kerusakan': 'Pendataan'},
    ('banjir', 'Aceh Barat Daya'): {'kerusakan': '2 warung'},
    ('banjir', 'Aceh Selatan'): {'dampak': 'Pendataan', 'kerusakan': '5 rumah'},
    ('banjir', 'Tapanuli Tengah'): {'kerusakan': '±726 rumah'},
    ('banjir', 'Labuhanbatu'): {'kerusakan': 'Pendataan'},
    ('banjir', 'Labuhanbatu Utara'): {'kerusakan': '±61 rumah'},
    ('banjir', 'Ogan Komering Ulu'): {'kerusakan': '±12 rumah'},
    ('banjir', 'Banyumas'): {'kerusakan': '±36 rumah, 2 sekolah, 1 faskes, 1 ibadah'},
    ('banjir', 'Cilacap'): {'kerusakan': '±832 rumah, 4 tanggul, 1 sekolah, jalan'},
    ('banjir', 'Pemalang'): {'kerusakan': '6 rumah, 1 jembatan'},
    ('banjir', 'Bima'): {'kerusakan': '±30 rumah'},
    ('cuaca', 'Kota Tangerang Selatan'): {'kerusakan': '1 rumah, 4 kios, 1 sekolah, 11 pohon'},
    ('cuaca', 'Sukabumi'): {'kerusakan': '±10 rumah, 5 jalan, 3 jembatan, 1 sekolah'},
    ('cuaca', 'Magetan'): {'kerusakan': '22 rumah, 5 jalan'},
    ('longsor', 'Bengkulu Selatan'): {'kerusakan': '1 jalan'},
    ('longsor', 'Sukabumi'): {'kerusakan': '±8 rumah, 3 TPT'},
    ('longsor', 'Cianjur'): {'kerusakan': '6 rumah, 3 sekolah, 1 jembatan, 1 jalan'},
    ('longsor', 'Kebumen'): {'kerusakan': '1 jalan'},
    ('longsor', 'Banjarnegara'): {'dampak': '5 MD', 'kerusakan': '16 rumah, 3 jalan'},
    ('longsor', 'Banyumas'): {'kerusakan': '5 rumah, 3 jalan, 1 ibadah, 1 TPU'},
    ('kegagalan_teknologi', 'Bangkalan'): {'kerusakan': '1 rumah'},
}
_isi_r = rincian.siapkan(_WA_TEKS, _TIMPA)
for x in D['kejadian']:
    a_ = x.get('angka') or {}
    if not a_.get('kk') and not a_.get('meninggal') and not x.get('dampak_pil'):
        x['dampak_pil'] = 'Pendataan'
dk.I.setdefault('jam_navy', os.path.join(ke, 'ik', 'jam-navy.png'))
dk.I.setdefault('awas', os.path.join(ke, 'ik', 'awas-slate.png'))
dk.I.setdefault('awas_putih', os.path.join(ke, 'ik', 'awas-putih.png'))
dk.I.setdefault('api_slate', os.path.join(ke, 'ik', 'api-slate.png'))
_kartu_asli = dk.kartu


def _kartu(x_, y_, ikon, tint, nilai, lab, warna, w=2021373):
    if ikon == 'api_merah' and lab == 'kegagalan teknologi':
        ikon = 'api_slate'
    if len(lab) <= 16:
        return _kartu_asli(x_, y_, ikon, tint, nilai, lab, warna, w=w)
    bag = lab.split(' ', 1)
    return (
        dk.kotak(x_, y_, w, 512064, 'FFFFFF', 'roundRect', ln='BFC5CC', adj=14286)
        + dk.kotak(x_ + 109728, y_ + 91440, 329184, 329184, tint, 'ellipse')
        + dk.gambar(x_ + 182880, y_ + 164592, 182880, 182880, ikon)
        + dk.tx(x_ + 512064, y_ + 18288, w - 548640, 228600, [nilai], sz=1600, b=True, c=warna, an='ctr')
        + dk.tx(x_ + 512064, y_ + 246888, w - 548640, 237744, bag, sz=700, c=harian.TEKS)
    )


dk.kartu = _kartu
_pil_asli = dk.pil


def _pil(x_, y_, t_, fill, warna, ikon, **k_):
    if t_ != 'Pendataan':
        return _pil_asli(x_, y_, t_, fill, warna, ikon, **k_)
    k_['b'] = False
    p_, w_ = _pil_asli(x_, y_, t_, 'E6EAF0', harian.TEKS, 'jam_navy', **k_)
    return p_.replace('<a:rPr lang="id-ID"', '<a:rPr lang="id-ID" i="1"'), w_


dk.pil = _pil
_nk = len(D['kejadian'])
_nkab = len({x['lokasi'] for x in D['kejadian']})
_npv = len({x['prov'] for x in D['kejadian']})
dk.I['omc_aceh'] = omc_buat.bangun_aceh()
dk.I['omc_sumut'] = omc_buat.bangun_sumut()
dk.HAL_TAMBAH = [
    (
        [
            ('Rincian lokasi: ', harian.INK, True),
            (f'{_nk} kejadian', harian.ORG, True),
            (' di ', harian.INK, True),
            (f'{_nkab} kab/kota', harian.ORG, True),
            (' dan ', harian.INK, True),
            (f'{_npv} provinsi', harian.ORG, True),
        ],
        lambda: rincian.gambar(dk, harian, _isi_r),
    ),
    (
        [
            ('Operasi modifikasi cuaca pengurangan curah hujan Aceh: ', harian.INK, True),
            ('5 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('4.400 kg NaCl', harian.ORG, True),
            (' pada 28 November untuk mengurangi curah hujan di wilayah terdampak banjir', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_aceh'),
    ),
    (
        [
            ('Operasi modifikasi cuaca pengurangan curah hujan Sumut: ', harian.INK, True),
            ('3 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('3.000 kg NaCl', harian.ORG, True),
            (' pada 28 November untuk meredistribusi curah hujan di wilayah banjir dan longsor', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_sumut'),
    ),
]

dk.SKALA_LINGKARAN = {p_: 0.72 for p_ in ('36', '32', '33', '35')}
dk.GUNUNG_LABEL = {'Merapi': 'kanan', 'Semeru': 'kanan'}
dk.POSISI_DARAT = {
    '36': (106.05, -6.62),
    '32': (107.60, -7.20),
    '33': (109.55, -7.08),
    '35': (112.45, -7.50),
}
dk.LABEL_URUT = {'36': ['kiri'], '32': ['bawah'], '33': ['atas'], '35': ['atas']}

dk.lbl_kolom, dk.lbl_hot, dk.lbl_kum = 'HOTSPOT DAN SISA', 'hotspot', 'TERBAKAR'
dk.bangun(tpl, nama)
print('ok', nama, '| kejadian', dk.N_TOT, '| tampil', len(D['kejadian']))

import lewat_deck, pdf
from pptx import Presentation as _P

_hal = {i + 1: ' '.join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame) for i, sl in enumerate(_P(nama).slides)}
H_RING = next(i for i, t in _hal.items() if 'INFORMASI BENCANA' in t)
H_RINC = next(i for i, t in _hal.items() if 'RINCIAN LOKASI KEJADIAN' in t)
H_OMCA = next(i for i, t in _hal.items() if 'curah hujan Aceh' in t)
H_OMCS = next(i for i, t in _hal.items() if 'curah hujan Sumut' in t)
H_SIAGA = next(i for i, t in _hal.items() if 'Status siaga bencana' in t)
print('halaman generator: ringkasan', H_RING, 'rincian', H_RINC, 'omc aceh', H_OMCA, 'omc sumut', H_OMCS, 'status siaga', H_SIAGA)

SK = 'Laporan Harian Dit. Koordalops BNPB, 29 Nov 2026 07.00 s.d. 30 Nov 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG & PVMBG, 30 Nov 2026 06.00 WIB'}
SOMCA = {'sumber': 'Tim Pendampingan OMC Aceh (Posko Bandara SIM & Lanud Soewondo), 28 Nov 2026; infografis OMC Aceh, 28 Nov 2026'}
SOMCS = {'sumber': 'Tim Pendampingan OMC Sumatera Utara (Posko Silangit & Kualanamu), 28 Nov 2026; Radar PAC 24 jam, 28 Nov 23.45 WIB'}
SV = {'sumber': 'PVMBG Badan Geologi, 30 Nov 2026 06.00 WIB; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_OA = {'judul': 'OMC Pengurangan Curah Hujan Aceh', 'label': 'OMC Aceh', 'halaman_tetap': [3]}
B_OS = {'judul': 'OMC Pengurangan Curah Hujan Sumut', 'label': 'OMC Sumut', 'halaman_tetap': [4]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [5]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 29 Nov 2026, 07.00 s.d. 30 Nov 2026, 07.00 WIB',
    T,
    pdf=False,
    tanpa_kepada='pemilik 2 Nov 2026: pil Disampaikan kepada dihapus, laporan harian dipresentasikan Kepala BNPB sendiri',
    bagian=[B_R, B_D, B_OA, B_OS, B_S],
    spek_tambah={'panel_sisi': 'gelap'},
    susun=[
        dict(SR, halaman=H_RING, bagian=1),
        dict({'sumber': SK}, halaman=H_RINC, bagian=2),
        dict(SOMCA, halaman=H_OMCA, bagian=3),
        dict(SOMCS, halaman=H_OMCS, bagian=4),
        dict(SV, halaman=H_SIAGA, bagian=5),
    ],
)
print('mesin ok', nama)
pdf_ = pdf.ke_pdf(nama)
rev = lewat_deck.serah_revisi(nama, pdf_)
print('folder', rev)
