"""Laporan harian 031226 (5 slide: Ringkasan, Rincian lokasi, OMC Aceh, OMC Sumut, Status siaga),
data WA Koordalops 02-03 Des 07.00 WIB, BMKG & PVMBG 03 Des 06.00 WIB, OMC Aceh dan Sumut 02 Des 2026."""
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

OUT = S
os.makedirs(OUT, exist_ok=True)
T = dt.date(2026, 12, 3)
harian.angka_karhutla = lambda kej, web, tanggal, jam: (T, '07:00', set(), lambda k: {})


def wa_normal(t):
    t = _re.sub(r'(?<=\S)  +(?=\S)', ' ', t)
    t = t.replace('Bencana Alam Pergerakan Tanah', 'Bencana Alam Tanah Longsor').replace('Bencana Alam Angin Puting Beliung', 'Bencana Alam Cuaca Ekstrem')
    t = t.replace('Labuhan Batu', 'Labuhanbatu')
    t = _re.sub(r'\s*\(\d+ Kecamatan/\d+ Desa\)', '', t)
    t = _re.sub(r'\n(\d+) ?\.(?=Bencana)', r'\n\1. ', t)
    t = t.replace('- ⁠', '- ')
    t = _re.sub(r'\bKab (?=[A-Z])', 'Kab. ', t).replace('*(Pengkinian data)*', '(Pengkinian Data)').replace('*(Pengkinian Data*)', '(Pengkinian Data)')
    t = _re.sub(r'\bKota\. (?=[A-Z])', 'Kota ', t)
    t = _re.sub(r'\*([A-Z])\. Prov\.\s+', r'*\1. Prov. ', t)
    t = t.replace('*H. Prov. D I. Yogyakarta*', '*H. Prov. DI Yogyakarta*')
    t = t.replace('Kab. Kulonprogo, Prov. DI. Yogyakarta', 'Kab. Kulon Progo, Prov. DI Yogyakarta')
    t = _re.sub(r'\n\* ', '\n- ', t)
    t = _re.sub(r'\nDetail:', '\n- Detail:', t)
    t = t.replace('*(Kejadian Baru)*', ' (Kejadian Baru)').replace('*(Pengkinian Data)*', ' (Pengkinian Data)')
    t = _re.sub(r',?\s*Prov\.\s*[A-Za-z. ]+?(?=\s+\((?:Kejadian Baru|Pengkinian Data)\))', '', t)
    t = t.replace('Bencana Alam Angin Kencang', 'Bencana Alam Cuaca Ekstrem')
    t = t.replace('Bencana Alam Cuaca Ekstrim', 'Bencana Alam Cuaca Ekstrem')
    t = _re.sub(r'Bencana Alam\s+Cuaca Ekstrem\s+\(Angin [Kk]encang\)', 'Bencana Alam Cuaca Ekstrem', t)
    t = t.replace('Bencana Alam Longsor ', 'Bencana Alam Tanah Longsor ')
    t = _re.sub(r'  +', ' ', t)
    n_ = len(_re.findall(r'\n\d+\.\s', t))
    print('WA: kejadian dirinci', n_)
    return _re.sub(r'(sejumlah\s+)\d+', lambda m: m[1] + str(n_), t)


BMKG_TEKS = open(f'{S}/wa-bmkg.txt', encoding='utf-8').read().replace('Sumatra ', 'Sumatera ')
_WA_TEKS = wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read())
wa = wa_harian.koordalops(_WA_TEKS, pagi=True)
w = wa_harian.bmkg(BMKG_TEKS)

ke = os.path.join(OUT, 'kerja-031226')
harian.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla')
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh
D = harian.susun(wa, web, T, None)
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))

# Tanggal MULAI diverifikasi dari arsip harian & GIS BNPB 2026.
BERLANGSUNG = {
    ('banjir', 'Aceh Singkil'): '2026-11-14',
    ('banjir', 'Aceh Selatan'): '2026-12-01',
    ('banjir', 'Padang Lawas Utara'): '2026-12-01',
    ('longsor', 'Purbalingga'): '2026-11-27',
}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
MULAI_BARU = {KJ(x): '2026-12-02' for x in D['kejadian'] if x.get('baru')}

lama = [f"{x['jenis']} {x['lokasi'] or x['prov']}" for x in D['kejadian'] if not x.get('baru') and KJ(x) not in BERLANGSUNG]
D['kejadian'] = [x for x in D['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['kejadian'] = [x for x in wa['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['laporan'] = len(D['kejadian'])
for x in D['kejadian']:
    x['baru'] = KJ(x) in MULAI_BARU
    x['mulai'] = MULAI_BARU.get(KJ(x)) or BERLANGSUNG[KJ(x)]
    # Samakan dengan Slide 2: angka KK dari baris Pengungsi (bukan Dampak) tidak dijumlah ke kolom DAMPAK.
    if (x['jenis'], x['lokasi']) in (('longsor', 'Banjarnegara'), ('banjir', 'Aceh Tengah')):
        x['angka'].pop('kk', None)
    elif x['lokasi'] == 'Kuantan Singingi':
        x['lok_teks'] = 'Kab. Kuansing'
    elif x['lokasi'] == 'Padang Lawas Utara':
        x['lok_teks'] = 'Kab. Paluta'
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

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 031226.pptx')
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
dk.TANPA_DAMPAK = True   # pemilik 3 Des 2026: fokus pada kejadian bencana saja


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
        (106.30, -2.00, 'Kep. Babel|Hujan lebat', 'oranye', 'kanan'),
        (102.25, -3.70, 'Bengkulu|Hujan lebat', 'oranye', 'kiri'),
        (110.20, 0.20, 'Kalbar|Hujan lebat', 'oranye', 'kiri'),
        (116.50, 0.70, 'Kaltim|Hujan lebat', 'oranye', 'kanan'),
        (116.05, -9.05, '|Angin kencang', 'oranye', 'kiri'),
        (131.50, -1.10, 'Papua Barat Daya|Angin kencang', 'oranye', 'kiri'),
        (133.40, -2.60, 'Papua Barat|Angin kencang', 'oranye', 'kanan'),
    ]
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', 'Memantau banjir di 14 kab/kota di enam provinsi serta OMC Aceh dan Sumut.'),
        ('angin_putih', 'Cuaca ekstrem', 'Mengkaji cepat kejadian angin kencang di enam kab/kota di empat provinsi.'),
        ('longsor_putih', 'Tanah longsor', 'Buka akses jalan tertutup longsor di Langkat dan pantau retakan di Purbalingga.'),
    ]
    dk.PERINGATAN_KET = True
    dk.RES_T = 1380000
    dk.PERINGATAN_BARIS = [
        (
            'hujansolid_oranye',
            'Hujan lebat',
            'Aceh, Sumut, Kep. Babel, Bengkulu,\nJateng, Jatim, Kalbar, Kaltim',
            'Siaga',
            'oranye',
            '1–3 Desember',
        ),
        (
            'anginsolid_oranye',
            'Angin kencang',
            'Jatim, NTB, Papua Barat,\nPapua Barat Daya',
            'Berpotensi',
            'oranye',
            '1–3 Desember',
        ),
    ]
    dk.tindak = lambda: [
        ('awas_putih', 'Peringatan dini', [
            '•  Hujan lebat Siaga berlaku di 8 provinsi (1–3 Des)',
            '•  Potensi angin kencang di 4 provinsi (1–3 Des)',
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
rincian.TANPA_DAMPAK = True

_TIMPA = {
    ('banjir', 'Aceh Singkil'): {'kerusakan': '±5.053 rumah, 14 jalan, 4 jembatan'},
    ('banjir', 'Aceh Selatan'): {'kerusakan': '21 rumah, 1 jalan'},
    ('banjir', 'Aceh Tengah'): {'dampak': 'Pendataan', 'kerusakan': '±34 rumah, jembatan, jalan nasional'},
    ('gempabumi', 'Kota Pariaman'): {'dampak': 'Pendataan', 'kerusakan': 'Pendataan'},
    ('banjir', 'Kota Medan'): {'kerusakan': '±1.359 rumah'},
    ('banjir', 'Serdang Bedagai'): {'kerusakan': '±20 rumah'},
    ('banjir', 'Kota Tebing Tinggi'): {'kerusakan': '±929 rumah, 9 fasilitas umum'},
    ('longsor', 'Langkat'): {'dampak': '3 dusun terisolasi', 'kerusakan': '1 jembatan'},
    ('banjir', 'Kota Binjai'): {'kerusakan': '±1.206 rumah'},
    ('banjir', 'Padang Lawas Utara'): {'kerusakan': '12 rumah'},
    ('banjir', 'Asahan'): {'kerusakan': '±693 rumah, 3 fasilitas, 4 jalan'},
    ('banjir', 'Labuhanbatu Utara'): {'kerusakan': '±285 rumah, 1 jalan'},
    ('banjir', 'Kerinci'): {'kerusakan': '±302 rumah'},
    ('banjir', 'Kota Cimahi'): {'dampak': 'Pendataan', 'kerusakan': '1 sekolah'},
    ('longsor', 'Purbalingga'): {'kerusakan': '12 rumah, 34 terancam, 2 jalan'},
    ('longsor', 'Banjarnegara'): {'dampak': '5 MD', 'kerusakan': '26 rumah, 3 jalan'},
    ('longsor', 'Cilacap'): {'kerusakan': '7 rumah, 2 terancam'},
    ('cuaca', 'Pati'): {'kerusakan': '±104 rumah, 1 gudang, 1 warung'},
    ('cuaca', 'Pasuruan'): {'dampak': '2 jiwa luka ringan', 'kerusakan': '7 rumah, 18 pohon'},
    ('cuaca', 'Jombang'): {'kerusakan': '18 rumah, 1 sekolah, 3 usaha'},
    ('cuaca', 'Bondowoso'): {'kerusakan': '49 rumah, 2 pohon'},
    ('cuaca', 'Malang'): {'kerusakan': '11 rumah, 1 sekolah'},
    ('banjir', 'Kota Malang'): {'dampak': 'Pendataan', 'kerusakan': 'Pendataan'},
    ('cuaca', 'Bima'): {'kerusakan': '13 rumah'},
    ('cuaca', 'Wajo'): {'kerusakan': '9 rumah'},
    ('banjir', 'Parigi Moutong'): {'kerusakan': '166 rumah, tanggul'},
}
_isi_r = rincian.siapkan(_WA_TEKS, _TIMPA)
_isi0 = _isi_r


def _isi_r(x, _f=_isi0):
    # Banyumas punya dua entri WA (nomor 27 dan 28) dengan kunci sama; kerusakan per baris dari angka rumah masing-masing (2 RB, 3 RR).
    r_ = _f(x)
    if KJ(x) == ('longsor', 'Banyumas'):
        r_['kerusakan'] = f"{int((x.get('angka') or {}).get('rumah') or 0)} rumah"
    return r_


for x in D['kejadian']:
    a_ = x.get('angka') or {}
    if not a_.get('kk') and not a_.get('meninggal') and not x.get('dampak_pil'):
        x['dampak_pil'] = 'Pendataan'
dk.I.setdefault('jam_navy', os.path.join(ke, 'ik', 'jam-navy.png'))
dk.I.setdefault('awas', os.path.join(ke, 'ik', 'awas-slate.png'))
dk.I.setdefault('awas_putih', os.path.join(ke, 'ik', 'awas-putih.png'))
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
            ('2 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('1.800 kg bahan semai', harian.ORG, True),
            (' pada 2 Desember untuk mengurangi curah hujan di wilayah terdampak banjir', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_aceh'),
    ),
    (
        [
            ('Operasi modifikasi cuaca redistribusi curah hujan Sumut: ', harian.INK, True),
            ('2 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('1.800 kg bahan semai', harian.ORG, True),
            (' pada 2 Desember untuk meredistribusi curah hujan di wilayah banjir dan longsor', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_sumut'),
    ),
]

dk.SKALA_LINGKARAN = {p_: 0.72 for p_ in ('32', '33', '34', '35')}
dk.GUNUNG_LABEL = {'Merapi': 'bawah', 'Semeru': 'bawah'}
dk.POSISI_DARAT = {
    '32': (107.40, -7.20),
    '33': (108.95, -6.95),
    '34': (109.15, -8.35),
    '35': (111.45, -7.15),
}
dk.LABEL_URUT = {'32': ['bawah'], '33': ['atas'], '34': ['bawah'], '35': ['atas']}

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

SK = 'Laporan Harian Dit. Koordalops BNPB, 2 Des 2026 07.00 s.d. 3 Des 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG & PVMBG, 3 Des 2026 06.00 WIB'}
SOMCA = {'sumber': 'Tim Pendampingan OMC Aceh (Posko Bandara SIM & Lanud Soewondo), 2 Des 2026; laporan Tim Pendampingan OMC Aceh, 2 Des 2026'}
SOMCS = {'sumber': 'Tim Pendampingan OMC Sumatera Utara (Posko Silangit & Kualanamu), 2 Des 2026; Radar PAC 24 jam, 2 Des 22.52 WIB'}
SV = {'sumber': 'PVMBG Badan Geologi, 3 Des 2026 06.00 WIB; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_OA = {'judul': 'Operasi Modifikasi Cuaca', 'label': 'OMC', 'halaman_tetap': [3, 4]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [5]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 2 Des 2026, 07.00 s.d. 3 Des 2026, 07.00 WIB',
    T,
    pdf=False,
    tanpa_kepada='pemilik 2 Nov 2026: pil Disampaikan kepada dihapus, laporan harian dipresentasikan Kepala BNPB sendiri',
    bagian=[B_R, B_D, B_OA, B_S],
    spek_tambah={'panel_sisi': 'gelap'},
    susun=[
        dict(SR, halaman=H_RING, bagian=1),
        dict({'sumber': SK}, halaman=H_RINC, bagian=2),
        dict(SOMCA, halaman=H_OMCA, bagian=3),
        dict(SOMCS, halaman=H_OMCS, bagian=3),
        dict(SV, halaman=H_SIAGA, bagian=4),
    ],
)
print('mesin ok', nama)
pdf_ = pdf.ke_pdf(nama)
rev = lewat_deck.serah_revisi(nama, pdf_)
print('folder', rev)
