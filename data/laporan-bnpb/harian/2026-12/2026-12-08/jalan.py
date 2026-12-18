"""Laporan harian 081226 (4 slide: Ringkasan, Rincian lokasi, OMC Aceh, Status siaga),
data WA Koordalops 07-08 Des 07.00 WIB, BMKG & PVMBG 08 Des 06.00 WIB, OMC Aceh 07 Des 2026."""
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
    _ka = harian.__dict__.get('kartu_alt', desain_kemarin.kartu_alt)   # pemilik 8 Des: label kartu kebakaran permukiman turun 2 baris, rapikan jadi satu baris
    harian.kartu_alt = lambda s_, T: [(t[0], t[1], t[2], 'kebakaran', t[4]) if t[3] == 'kebakaran permukiman' else t for t in _ka(s_, T)]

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
T = dt.date(2026, 12, 8)
harian.angka_karhutla = lambda kej, web, tanggal, jam: (T, '07:00', set(), lambda k: {})


def wa_normal(t):
    t = _re.sub(r'(?<=\S)  +(?=\S)', ' ', t)
    t = _re.sub(r',?\s*\n(\*\((?:Kejadian Baru|Pengkinian Data)\)\*)', r' \1', t).replace('\n - Detail', '\n- Detail').replace('- Dampak :', '- Dampak:').replace('Prov.Jawa', 'Prov. Jawa').replace('Kota Adm. Jakarta', 'Kota Administrasi Jakarta')
    t = t.replace('Banjir du Kab.', 'Banjir di Kab.').replace('Banjir Genangan di', 'Banjir di').replace('Beliiung', 'Beliung').replace('Angin kencang', 'Angin Kencang')
    t = t.replace('Bencana Alam banjir', 'Bencana Alam Banjir').replace('Bencana Alam Pohon Tumbang', 'Bencana Alam Cuaca Ekstrem').replace('Kab. Meranti', 'Kab. Kepulauan Meranti').replace('Jiwa Meninggal', 'jiwa MD')
    # 7 Des: kegagalan teknologi (pasar Singosari, Malang) di luar laporan kejadian bencana, sama dengan konflik sosial
    t = _re.sub(r'\n\d+\. (?:Bencana (?:Non )?Alam )?Kegagalan Teknologi.*?(?=\n\d+\. |\n\*[A-Z]\. |\nDemikian|\Z)', '', t, flags=_re.S)
    # 4-7 Des: konflik sosial (bencana sosial, 5 entri) di luar laporan kejadian bencana alam; pemilik 3 Des: "fokus pada kejadian bencana saja"
    t = _re.sub(r'\n\d+\. Bencana Non Alam Konflik Sosial.*?(?=\n\d+\. |\n\*[A-Z]\. |\nDemikian|\Z)', '', t, flags=_re.S)
    t = _re.sub(r'\n\*[A-Z]\. Prov\.[^*\n]*\*\s*(?=\n\*[A-Z]\. |\nDemikian|\Z)', '', t)
    t = t.replace('Kabupaten Administrasi Kepulauan Seribu', 'Kab. Adm. Kepulauan Seribu').replace('Kabupaten Meranti', 'Kab. Kepulauan Meranti')
    t = t.replace(' di Kabupaten ', ' di Kab. ').replace('Bencana Alam Banjir dan Longsor', 'Bencana Alam Banjir').replace('Siaga Sarurat', 'Siaga Darurat')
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

ke = os.path.join(OUT, 'kerja-081226')
harian.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla')
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh
D = harian.susun(wa, web, T, None)
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))

# Tanggal MULAI diverifikasi dari arsip WA harian dan berita.
# 8 Des: pengkinian yang masih tergenang/berlangsung dipertahankan: Bener Meriah (tanggap darurat 6-19 Des), Aceh Utara (Langkahan TMA 30-50 cm),
# Pelalawan (belum surut; episode baru "Hari 1" laphar 4 Des), Rokan Hilir, Siak, Kapuas (debit naik sejak 6 Des; banjir mulai 23 Nov di Pasak
# Talawang menurut berita), Banjarnegara (longsor 27 Nov, 2 jiwa masih dicari). Purbalingga (penanganan
# sementara selesai) dibuang otomatis. Kegagalan teknologi Malang dan karhutla Pekalongan di luar daftar.
BERLANGSUNG = {
    ('banjir', 'Bener Meriah'): '2026-12-06',
    ('banjir', 'Aceh Utara'): '2026-12-06',
    ('banjir', 'Gayo Lues'): '2026-12-04',   # pemilik 8 Des: masukkan; air berangsur surut, longsor masih ditangani (laphar 4 Des)
    ('banjir', 'Pelalawan'): '2026-12-04',
    ('banjir', 'Rokan Hilir'): '2026-11-15',
    ('banjir', 'Siak'): '2026-12-01',
    ('banjir', 'Rokan Hulu'): '2026-12-06',   # WA 8 Des "hari ke-2" per laphar 7 Des = mulai 6 Des (pola Indragiri Hulu 6 Des)
    ('banjir', 'Kota Pekanbaru'): '2026-12-01',   # bukan kejadian baru: laphar 1 Des kejadian baru, 3 Des TMA 10-85 cm, 7 Des 'berangsur surut perlahan'; Metro TV: Tenayan masih 80-120 cm per 1 Des
    ('banjir', 'Kapuas'): '2026-11-23',
    # ('longsor', 'Banjarnegara') dikeluarkan pemilik 8 Des: tanpa longsor baru sejak 27 Nov, pencarian ditutup, transisi ke pemulihan
}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
MULAI_BARU = {KJ(x): '2026-12-07' for x in D['kejadian'] if x.get('baru') and KJ(x) not in BERLANGSUNG}
MULAI_BARU[('banjir', 'Kampar')] = '2026-12-06'   # Riau Pos 7 Des: banjir Desa Silam Ahad 6/12 pukul 19.00, longsor Bangkinang 6/12 pukul 07.00

# 6 Des pemilik: Aceh Singkil dan Labuhanbatu dihapus dari laporan
HAPUS = {('banjir', 'Aceh Singkil')}
D['kejadian'] = [x for x in D['kejadian'] if KJ(x) not in HAPUS]
wa['kejadian'] = [x for x in wa['kejadian'] if KJ(x) not in HAPUS]
lama = [f"{x['jenis']} {x['lokasi'] or x['prov']}" for x in D['kejadian'] if not x.get('baru') and KJ(x) not in BERLANGSUNG]
D['kejadian'] = [x for x in D['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['kejadian'] = [x for x in wa['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
wa['laporan'] = len(D['kejadian'])
for x in D['kejadian']:
    x['baru'] = KJ(x) in MULAI_BARU
    x['mulai'] = MULAI_BARU.get(KJ(x)) or BERLANGSUNG[KJ(x)]
    # Samakan dengan Slide 2: angka KK dari baris Pengungsi (bukan Dampak) tidak dijumlah ke kolom DAMPAK.
    if x['lokasi'] == 'Kuantan Singingi':
        x['lok_teks'] = 'Kab. Kuansing'
    if x['lokasi'].startswith('Kota Administrasi '):
        x['lok_teks'] = x['lokasi'].replace('Kota Administrasi ', 'Kota ')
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

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 081226.pptx')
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
    t = _re.sub(r'(?m)^\*\d+\. Gunung Api ', '*Gn. ', t)
    t = _re.sub(r'radius (\d+) kilometer', r'radius \1 km', t)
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
        (95.50, 3.10, '|Hujan lebat', 'oranye', 'kiri'),
        (97.60, 1.00, '|Hujan lebat', 'oranye', 'kiri'),
        (99.80, -1.00, 'Sumbar|Hujan lebat', 'oranye', 'kiri'),
        (101.70, -4.20, 'Bengkulu|Hujan lebat', 'oranye', 'kiri'),
        (104.30, -3.40, 'Sumsel|Hujan lebat', 'oranye', 'kanan'),
        (106.40, -2.30, 'Kep. Babel|Hujan lebat', 'oranye', 'kanan'),
        (105.40, -6.70, 'Banten|Hujan lebat', 'oranye', 'kiri'),
        (107.10, -6.35, '|Hujan lebat', 'oranye', 'kiri'),
        (110.00, -7.30, '|Hujan lebat', 'oranye', 'kanan'),
        (112.20, -2.40, '|Hujan lebat', 'oranye', 'kiri'),
        (124.60, 0.90, 'Sulut|Hujan lebat', 'oranye', 'kanan'),
        (122.40, 0.70, 'Gorontalo|Hujan lebat', 'oranye', 'kiri'),
        (127.80, 0.90, 'Maluku Utara|Hujan lebat', 'oranye', 'kanan'),
        (136.20, -3.00, 'Papua Tengah|Hujan lebat', 'oranye', 'kiri'),
        (139.70, -4.70, 'Papua Pegunungan|Hujan lebat', 'oranye', 'kiri'),
        (116.50, 3.00, 'Kaltara|Angin kencang', 'oranye', 'kanan'),
        (124.80, -9.30, '|Angin kencang', 'oranye', 'kanan'),
        (139.40, -7.40, 'Papua Selatan|Angin kencang', 'oranye', 'kiri'),
    ]
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', 'Memantau banjir di 10 kab/kota di tiga provinsi serta OMC Aceh.'),
        ('longsor_putih', 'Tanah longsor', 'Mengkaji longsor di Bogor dan Sintang bersama BPBD.'),
        ('angin_putih', 'Cuaca ekstrem dan kebakaran', 'Mendata dampak angin kencang di 3 kab/kota dan kebakaran di 2 kab.'),
    ]
    dk.PERINGATAN_KET = True
    dk.RES_T = 1380000
    dk.PERINGATAN_BARIS = [
        (
            'hujansolid_oranye',
            'Hujan lebat',
            'Aceh, Sumut, Sumbar, Sumsel,\nBabel, Bengkulu, Banten,\nJabar, Jateng, Kalteng, Sulut,\nGorontalo, Malut, Papua\nTengah, Papua Pegunungan',
            'Siaga',
            'oranye',
            '8–10 Desember',
        ),
        (
            'anginsolid_oranye',
            'Angin kencang',
            'Aceh, Kaltara, NTT,\nPapua Selatan',
            'Berpotensi',
            'oranye',
            '8–10 Desember',
        ),
    ]
    dk.tindak = lambda: [
        ('awas_putih', 'Peringatan dini', [
            '•  Hujan lebat Siaga berlaku di 15 provinsi (8–10 Des)',
            '•  Angin kencang berpotensi di 4 provinsi',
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

_TIMPA = {}   # 3 Des pemilik: kolom dampak dan kerusakan dihapus (TANPA_DAMPAK)
_isi_r = rincian.siapkan(_WA_TEKS, _TIMPA)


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
            ('6 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('5.200 kg bahan semai', harian.ORG, True),
            (' pada 7 Desember untuk mengurangi curah hujan di wilayah terdampak banjir', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_aceh'),
    ),
]

dk.SKALA_LINGKARAN = {p_: 0.72 for p_ in ('32', '33', '34', '35')}
dk.GUNUNG_LABEL = {'Merapi': 'bawah', 'Semeru': 'bawah', 'Awu': 'kanan'}
dk.POSISI_DARAT = {
    '32': (107.40, -7.20),
    '33': (108.95, -6.95),
    '34': (109.15, -8.35),
    '35': (111.45, -7.15),
}
dk.LABEL_URUT = {'32': ['bawah', 'kiri'], '33': ['atas'], '34': ['bawah'], '35': ['atas']}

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

SK = 'Laporan Harian Dit. Koordalops BNPB, 7 Des 2026 07.00 s.d. 8 Des 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG & PVMBG, 8 Des 2026 06.00 WIB'}
SOMCA = {'sumber': 'Tim Pendampingan OMC Aceh (Posko Bandara SIM & Lanud Soewondo), laporan 7 Des 2026; hujan model ECMWF IFS (Open-Meteo), 7-8 Des 2026'}
SV = {'sumber': 'PVMBG Badan Geologi, 8 Des 2026 06.00 WIB; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_OA = {'judul': 'Operasi Modifikasi Cuaca', 'label': 'OMC', 'halaman_tetap': [3]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [4]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 7 Des 2026, 07.00 s.d. 8 Des 2026, 07.00 WIB',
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
