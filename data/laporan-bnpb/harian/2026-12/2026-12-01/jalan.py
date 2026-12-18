"""Laporan harian 011226 (4 slide: Ringkasan, Rincian lokasi, OMC Aceh, Status siaga), turunan 1-ke-1 harian/2026-11/2026-11-30/jalan.py
(pemilik 1 Des: "buat seperti biasanya saja jangan ada yang dirubah"); data WA Koordalops 30 Nov-1 Des 07.00 WIB, BMKG & PVMBG 1 Des 06.00 WIB,
OMC Aceh penerbangan 30 Nov. OMC Sumut tidak ada (tidak ada laporan Tim OMC Sumut)."""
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
harian.JENIS_LAIN['kebakaran_permukiman'] = ('Kebakaran gedung',) + harian.JENIS_LAIN['kebakaran_permukiman'][1:]   # 1 Des: pabrik Serang (pola 22 Nov)

OUT = S
os.makedirs(OUT, exist_ok=True)
T = dt.date(2026, 12, 1)
harian.angka_karhutla = lambda kej, web, tanggal, jam: (T, '07:00', set(), lambda k: {})


def wa_normal(t):
    t = _re.sub(r'\n(\d+) ?\.(?=Bencana)', r'\n\1. ', t)
    t = t.replace('Kab. Jember. Prov.', 'Kab. Jember, Prov.')
    t = t.replace(', Prov. D.I Yogyakarta *(', ' *(')   # 1 Des: titik di nama provinsi tidak terbuang pola Prov. di bawah   # 1 Des: titik setelah nama kab
    t = t.replace('Bencana Alam Pergerakan Tanah', 'Bencana Alam Tanah Longsor')   # 1 Des: Cilacap; gerakan tanah masuk kelompok tanah longsor
    t = t.replace('Cuaca Ekstrem (Banjir dan Angin Kencang)', 'Cuaca Ekstrem')   # 1 Des: Kota Yogyakarta, Sleman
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

ke = os.path.join(OUT, 'kerja-011226')
harian.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla')
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh
D = harian.susun(wa, web, T, None)
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))

# Tanggal MULAI kejadian Pengkinian Data dari arsip harian (kerja-*/data.json): Aceh Tengah dan Aceh Singkil 14 Nov, Rokan Hilir 15 Nov,
# Subulussalam 19 Nov, kebakaran Serang 21 Nov, Cilacap dan Nunukan 27 Nov, Banjarnegara dan Banyumas 28 Nov, Nagan Raya, Sukabumi, Pemalang 29 Nov.
# Kota Bima tidak ada di arsip; arsip 30 Nov mencatat banjir Kab. Bima mulai 29 Nov, dipakai 29 Nov.
BERLANGSUNG = {
    ('banjir', 'Aceh Tengah'): '2026-11-14',
    ('banjir', 'Aceh Singkil'): '2026-11-14',
    ('banjir', 'Rokan Hilir'): '2026-11-15',
    ('banjir', 'Kota Subulussalam'): '2026-11-19',
    ('kebakaran_permukiman', 'Serang'): '2026-11-21',
    ('banjir', 'Cilacap'): '2026-11-27',
    ('banjir', 'Nunukan'): '2026-11-27',
    ('longsor', 'Banjarnegara'): '2026-11-28',
    ('banjir', 'Banyumas'): '2026-11-28',
    ('banjir', 'Nagan Raya'): '2026-11-29',
    ('longsor', 'Sukabumi'): '2026-11-29',
    ('banjir', 'Pemalang'): '2026-11-29',
    ('banjir', 'Kota Bima'): '2026-11-29',
}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
MULAI_BARU = {KJ(x): '2026-11-30' for x in D['kejadian'] if x.get('baru')}

lama = [f"{x['jenis']} {x['lokasi'] or x['prov']}" for x in D['kejadian'] if not x.get('baru') and KJ(x) not in BERLANGSUNG]
D['kejadian'] = [x for x in D['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['kejadian'] = [x for x in wa['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['laporan'] = len(D['kejadian'])
for x in D['kejadian']:
    x['baru'] = KJ(x) in MULAI_BARU
    x['mulai'] = MULAI_BARU.get(KJ(x)) or BERLANGSUNG[KJ(x)]
    # Samakan dengan Slide 2: angka KK dari baris Pengungsi (bukan Dampak) tidak dijumlah ke kolom DAMPAK.
    if (x['jenis'], x['lokasi']) in (('longsor', 'Banjarnegara'),):
        x['angka'].pop('kk', None)   # 79 KK di WA hanya di baris Pengungsi
    elif KJ(x) == ('kebakaran_permukiman', 'Serang'):
        x['angka']['meninggal'] = 27   # WA '27 (dua puluh tujuh) jiwa MD' tidak terbaca pengurai
    elif KJ(x) == ('banjir', 'Kampar'):
        x['dampak_pil'] = '2.930 jiwa'   # WA hanya jiwa, tanpa KK
    elif KJ(x) == ('cuaca', 'Sleman'):
        x['angka']['kk'] = 8   # WA: banjir 2 KK + angin kencang 6 KK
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

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 011226.pptx')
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
    dk.PERINGATAN_PETA = [   # BMKG 1-3 Des
        (95.75, 5.10, '|Hujan lebat', 'oranye', 'kiri'),
        (100.20, 3.70, '|Hujan lebat', 'oranye', 'kanan'),
        (102.30, -3.70, 'Bengkulu|Hujan lebat', 'oranye', 'kiri'),
        (106.30, -2.00, 'Kep. Babel|Hujan lebat', 'oranye', 'kanan'),
        (110.40, 0.20, 'Kalbar|Hujan lebat', 'oranye', 'kiri'),
        (116.30, 0.70, 'Kaltim|Hujan lebat', 'oranye', 'kanan'),
        (107.90, -5.35, '|Hujan lebat', 'oranye', 'kiri'),
        (113.30, -5.75, '|Hujan lebat, angin', 'oranye', 'kanan'),
        (116.30, -9.45, '|Angin kencang', 'oranye', 'kanan'),
        (131.80, -1.00, 'Papua Barat Daya|Angin kencang', 'oranye', 'kiri'),
        (133.60, -1.60, 'Papua Barat|Angin kencang', 'oranye', 'kanan'),
    ]
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', 'Memantau banjir di lima provinsi berdampak pada ±15.315 KK serta OMC Aceh.'),
        ('longsor_putih', 'Tanah longsor', 'Mencari dua korban tertimbun di Banjarnegara (5 MD).'),
        ('angin_putih', 'Cuaca ekstrem', 'Mengkaji cepat ±98 rumah terdampak di lima provinsi.'),
    ]
    dk.PERINGATAN_KET = True
    dk.RES_T = 1520000
    dk.PERINGATAN_BARIS = [
        (
            'hujansolid_oranye',
            'Hujan lebat',
            'Aceh, Sumut, Kep. Babel,\nBengkulu, Jateng, Jatim,\nKalbar, Kaltim',
            'Siaga',
            'oranye',
            '1–3 Desember',
        ),
        (
            'anginsolid_oranye',
            'Angin kencang',
            'Jatim, Papua Barat Daya,\nPapua Barat, NTB',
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

_TIMPA = {
    ('banjir', 'Nagan Raya'): {'kerusakan': 'Pendataan'},
    ('banjir', 'Aceh Singkil'): {'kerusakan': '±5.063 rumah, 15 jalan, 5 jembatan, 5 tiang listrik'},
    ('banjir', 'Kota Subulussalam'): {'kerusakan': '±2.010 rumah, jalan, lahan, fasilitas'},
    ('banjir', 'Aceh Tengah'): {'kerusakan': '±9 rumah, 2 jembatan, 3 jalan'},
    ('cuaca', 'Batu Bara'): {'kerusakan': '6 rumah'},
    ('banjir', 'Kampar'): {'kerusakan': 'Pendataan'},
    ('banjir', 'Rokan Hilir'): {'kerusakan': '±4.403 rumah, ±5,5 km jalan'},
    ('kebakaran_permukiman', 'Serang'): {'dampak': '27 MD', 'kerusakan': '1 pabrik'},
    ('longsor', 'Sukabumi'): {'kerusakan': '±8 rumah, 3 TPT, 5 jalan'},
    ('cuaca', 'Bogor'): {'kerusakan': '9 rumah, 1 jalan'},
    ('longsor', 'Cilacap'): {'kerusakan': '7 rumah'},
    ('banjir', 'Cilacap'): {'kerusakan': '1 sekolah, 3 ruko, jalan'},
    ('longsor', 'Banjarnegara'): {'dampak': '5 MD', 'kerusakan': '21 rumah, 3 jalan'},
    ('cuaca', 'Pekalongan'): {'kerusakan': '1 jalan, 1 pohon, kabel PLN'},
    ('cuaca', 'Karanganyar'): {'kerusakan': '2 rumah'},
    ('banjir', 'Pemalang'): {'kerusakan': '6 rumah, 1 jembatan'},
    ('banjir', 'Banyumas'): {'kerusakan': '±36 rumah, 2 sekolah, 1 faskes, 1 ibadah'},
    ('cuaca', 'Kota Yogyakarta'): {'kerusakan': '26 rumah, 5 pohon, 4 jalan'},
    ('cuaca', 'Sleman'): {'dampak': '±8 KK', 'kerusakan': '8 rumah, 4 pohon, 4 jalan'},
    ('cuaca', 'Jember'): {'kerusakan': '47 rumah, 1 warung, 1 SPBU'},
    ('banjir', 'Nunukan'): {'kerusakan': '±42 rumah, 8 sekolah, 2 faskes'},
    ('banjir', 'Kota Bima'): {'kerusakan': '±877 rumah'},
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
            ('4 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('3.600 kg bahan semai', harian.ORG, True),
            (' pada 30 November untuk mengurangi curah hujan di wilayah terdampak banjir', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_aceh'),
    ),
]

dk.SKALA_LINGKARAN = {p_: 0.72 for p_ in ('36', '32', '33', '34', '35')}
dk.GUNUNG_LABEL = {'Merapi': 'kanan', 'Semeru': 'kanan'}
dk.POSISI_DARAT = {
    '36': (106.05, -6.62),
    '32': (107.60, -7.20),
    '33': (109.20, -7.10),
    '34': (110.60, -8.25),
    '35': (113.30, -7.70),
}
dk.LABEL_URUT = {'36': ['kiri'], '32': ['bawah'], '33': ['atas'], '34': ['bawah'], '35': ['kanan']}

dk.lbl_kolom, dk.lbl_hot, dk.lbl_kum = 'HOTSPOT DAN SISA', 'hotspot', 'TERBAKAR'
dk.bangun(tpl, nama)
print('ok', nama, '| kejadian', dk.N_TOT, '| tampil', len(D['kejadian']))

import lewat_deck, pdf
from pptx import Presentation as _P

_hal = {i + 1: ' '.join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame) for i, sl in enumerate(_P(nama).slides)}
H_RING = next(i for i, t in _hal.items() if 'INFORMASI BENCANA' in t)
H_RINC = next(i for i, t in _hal.items() if 'RINCIAN LOKASI KEJADIAN' in t)
H_OMCA = next(i for i, t in _hal.items() if 'curah hujan Aceh' in t)
H_SIAGA = next(i for i, t in _hal.items() if 'Status siaga bencana' in t)
print('halaman generator: ringkasan', H_RING, 'rincian', H_RINC, 'omc aceh', H_OMCA, 'status siaga', H_SIAGA)

SK = 'Laporan Harian Dit. Koordalops BNPB, 30 Nov 2026 07.00 s.d. 1 Des 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG & PVMBG, 1 Des 2026 06.00 WIB'}
SOMCA = {'sumber': 'Tim Pendampingan OMC Aceh (Posko Bandara SIM & Lanud Soewondo), 30 Nov 2026; hujan model ECMWF IFS (Open-Meteo)'}
SV = {'sumber': 'PVMBG Badan Geologi, 1 Des 2026 06.00 WIB; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_OA = {'judul': 'OMC Pengurangan Curah Hujan Aceh', 'label': 'OMC Aceh', 'halaman_tetap': [3]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [4]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 30 Nov 2026, 07.00 s.d. 1 Des 2026, 07.00 WIB',
    T,
    pdf=False,
    tanpa_kepada='pemilik 2 Nov 2026: pil Disampaikan kepada dihapus, laporan harian dipresentasikan Kepala BNPB sendiri',
    bagian=[B_R, B_D, B_OA, B_S],
    spek_tambah={'panel_sisi': 'gelap'},
    susun=[
        dict(SR, halaman=H_RING, bagian=1),
        dict({'sumber': SK}, halaman=H_RINC, bagian=2),
        dict(SOMCA, halaman=H_OMCA, bagian=3),
        dict(SV, halaman=H_SIAGA, bagian=4),
    ],
)
print('mesin ok', nama)
pdf_ = pdf.ke_pdf(nama)
rev = lewat_deck.serah_revisi(nama, pdf_)
print('folder', rev)
