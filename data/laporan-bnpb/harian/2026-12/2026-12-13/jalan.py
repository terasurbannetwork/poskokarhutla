"""Laporan harian 131226 (3 slide: Ringkasan, Rincian lokasi, Status siaga; pemilik 13 Des: "slide omc gausah"), data WA Koordalops 12-13 Des
07.00 WIB, BMKG 13 Des 06.00 WIB, PVMBG data 12 Des 2026. Disalin dari 101226; saringan kejadian sama: semua kejadian baru, dan pengkinian yang
bencananya masih berlangsung. Tanggal mulai: laporan lama, data GIS BNPB, dan berita (laporan 11 dan 12 Des tidak ada di repo)."""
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

harian.JENIS_LAIN['lainnya'] = ('Konflik sosial', 'api', '7A2E3B', 'F3E0E3')   # kunci ikon 'api' supaya kamus ikon generator tidak KeyError; kartu, tabel, rincian memakai ikon awas   # 4 Des: \"Bencana Non Alam Konflik Sosial\" (wa_harian -> 'lainnya')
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
T = dt.date(2026, 12, 13)
harian.angka_karhutla = lambda kej, web, tanggal, jam: (T, '07:00', set(), lambda k: {})


def wa_normal(t):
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
    t = _re.sub(r'(?<! di),?\s*(?<! di )Prov\.\s*[A-Za-z. ]+?(?=\s+\((?:Kejadian Baru|Pengkinian Data)\))', '', t)
    t = t.replace('Bencana Alam Angin Kencang', 'Bencana Alam Cuaca Ekstrem')
    t = t.replace('Bencana Alam Cuaca Ekstrim', 'Bencana Alam Cuaca Ekstrem')
    t = _re.sub(r'Bencana Alam\s+Cuaca Ekstrem\s+\(Angin [Kk]encang\)', 'Bencana Alam Cuaca Ekstrem', t)
    t = t.replace('Bencana Alam Longsor ', 'Bencana Alam Tanah Longsor ')
    t = t.replace('Kab. Kab. ', 'Kab. ').replace('Kejadain Baru', 'Kejadian Baru').replace('Pengkinan Data', 'Pengkinian Data').replace('Pengkinia Data', 'Pengkinian Data')
    t = t.replace('Kejadian Alam Tanah Longsor', 'Bencana Alam Tanah Longsor')
    t = t.replace('Kejadian Alam Banjir', 'Bencana Alam Banjir').replace('Bencana Alam di Kab. Sijunjung', 'Bencana Alam Banjir di Kab. Sijunjung')
    t = t.replace('Bencana Alam Pergerakan Tanah', 'Bencana Alam Tanah Longsor')   # pergerakan tanah Bogor: kelompok tanah longsor
    t = _re.sub(r'- Pendampingan BNPB: -\s+Kondisi Mutakhir', '- Pendampingan BNPB: -\n- Kondisi Mutakhir', t)
    t = _re.sub(r'  +', ' ', t)
    n_ = len(_re.findall(r'\n\d+\.\s', t))
    print('WA: kejadian dirinci', n_)
    return _re.sub(r'(sejumlah\s+)\d+', lambda m: m[1] + str(n_), t)


BMKG_TEKS = open(f'{S}/wa-bmkg.txt', encoding='utf-8').read().replace('Sumatra ', 'Sumatera ')
_WA_TEKS = wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read())
wa = wa_harian.koordalops(_WA_TEKS, pagi=True)
w = wa_harian.bmkg(BMKG_TEKS)

ke = os.path.join(OUT, 'kerja-131226')
harian.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla')
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh
D = harian.susun(wa, web, T, None)
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))

# Kejadian baru + kejadian yang bencananya masih berlangsung. Kejadian lama: pil MULAI navy dengan tanggal awalnya; kejadian baru oranye, 12 Des.
import harian_ringkas as HR
SUDAH = {   # tanggal awal kejadian lama: laporan harian 14 Nov s.d. 10 Des; Aceh Utara dan Gayo Lues dari GIS BNPB; Mamasa dari berita Kompas
    ('banjir', 'Aceh Singkil'): '2026-11-14',
    ('banjir', 'Gayo Lues'): '2026-12-04',
    ('banjir', 'Aceh Utara'): '2026-12-06',
    ('banjir', 'Bener Meriah'): '2026-12-06',
    ('banjir', 'Labuhanbatu Selatan'): '2026-11-23',
    ('banjir', 'Rokan Hilir'): '2026-11-15',
    ('banjir', 'Siak'): '2026-12-01',
    ('banjir', 'Pelalawan'): '2026-12-04',
    ('banjir', 'Mamasa'): '2026-12-11',
    # 13 Des (Revisi 2): dua kejadian bertanda baru di WA yang sudah ada di laporan BNPB per 11 Des
    ('longsor', 'Tapanuli Utara'): '2026-12-10',   # Garoga, 10 Des 17.00; WA: "telah selesai ditangani"
    ('banjir', 'Dompu'): '2026-12-10',             # Kempo, 10 Des; BPBD NTB: sudah surut; WA 13 Des tinggal pemeriksaan badan jalan
}
# Kejadian baru (belum pernah dilaporkan) yang terjadi sebelum 12 Des: tanggal kejadian dari berita 11 Des, dicocokkan ke rincian WA.
# Baru tanpa entri di sini: tanggal laporan (12 Des). Bima (116 KK / 422 jiwa di empat desa Madapangga) dan Jeneponto (Desa Tuju) pasti 12 Des.
MULAI_BARU = {
    ('banjir', 'Kota Malang'): '2026-12-11',
    ('cuaca', 'Kota Cimahi'): '2026-12-11',
    ('cuaca', 'Karanganyar'): '2026-12-11',
    ('kebakaran_permukiman', 'DKI Jakarta'): '2026-12-11',
}
TETAP = set()   # pemilik 10 Des: "kalau yang berlangsung hanya penanganan, gausah" (Bener Meriah tetap dibuang 13 Des: kondisinya penanganan)
KJ = lambda x: ('cuaca' if x['jenis'] == 'angin' else x['jenis'], x.get('lokasi'))
for x in D['kejadian'] + wa['kejadian']:
    if x['jenis'] == 'angin': x['jenis'] = 'cuaca'
    if _re.match(r'(?i)kebakaran', x.get('label') or ''): x['jenis'] = 'kebakaran_permukiman'
    if x['jenis'] == 'kebakaran_permukiman' and not x['angka'].get('kk'):   # wa_harian tidak mengurai KK kebakaran
        _m = _re.search(r'([\d.]+)\s*KK', x['teks']['dampak'])
        if _m: x['angka']['kk'] = int(_m[1].replace('.', ''))
# konflik sosial (pemilik 4 Des: "gausa masuk") dan kegagalan teknologi tetap 'lainnya': tidak tampil
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'lainnya']
wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'lainnya']
# pemilik 10 Des: hanya bencana yang masih berlangsung. Cuaca ekstrem yang tersisa hanya penanganan ("kan penanganan yang lanjut di cuaca
# ekstrem"), banjir yang sudah surut ("yang udah surut juga gausah masuk"), dan pengkinian yang tinggal penanganan tidak tampil.
_SURUT = _re.compile(r'(?i)\b(?:telah|sudah)\s+surut')
# pemilik 10 Des: "yang sudah surut tapi kejadian baru tetep masukin" -> saringan surut hanya untuk pengkinian
# pemilik 10 Des (sesudahnya): cuaca ekstrem kejadian baru "Masukkan juga" -> semua kejadian baru masuk
# pemilik 10 Des ("cuaca ekstrem pacitan kenapa masuk?"): cuaca ekstrem pengkinian (Pacitan sudah di laphar 9 Des, WA salah tanda baru) tidak tampil
tampil = lambda x: ((x.get('baru') and KJ(x) not in SUDAH) or (x['jenis'] != 'cuaca' and HR.masih_berlangsung(x) and not _SURUT.search(x['teks']['kondisi'] or '')) or KJ(x) in TETAP)
lama = [f"{x['jenis']} {x['lokasi']}" for x in D['kejadian'] if not tampil(x)]
D['kejadian'] = [x for x in D['kejadian'] if tampil(x)]
wa['kejadian'] = [x for x in wa['kejadian'] if tampil(x)]
wa['laporan'] = len(D['kejadian'])
for x in D['kejadian']:
    x['baru'] = KJ(x) not in SUDAH
    if x['prov'] == '31' and not x['lokasi']: x['lokasi'] = x['lokasi_asli'] = x['lok_teks'] = 'DKI Jakarta'   # WA tanpa nama kota
    x['mulai'] = SUDAH.get(KJ(x)) or MULAI_BARU.get(KJ(x), '2026-12-12')
    if x['lokasi'] == 'DKI Jakarta': continue
    try:
        import harian_rincian as _HRC
        x['lokasi_asli'] = _HRC.nama_geo(x['prov'], x['lokasi'])   # ejaan batas wilayah peta ("Kota Padang Sidempuan")
    except Exception as e_: print('PERINGATAN nama geo', x['lokasi'], e_)
_bt = set(MULAI_BARU) - {KJ(x) for x in D['kejadian']}
assert not _bt, f'MULAI_BARU tidak cocok dengan kejadian: {_bt}'
print('dibuang (sudah selesai):', lama, '| tampil:', len(D['kejadian']), [(x['jenis'], x['lokasi'], x['mulai'], x['baru']) for x in D['kejadian']])

json.dump({**D, 'kejadian': [{**x, 'perhatian': False} for x in D['kejadian']]}, open(os.path.join(ke, 'data.json'), 'w'), ensure_ascii=False, indent=1)
if os.environ.get('UNGGAH_DALOPS') == '1':
    subprocess.run([sys.executable, 'scripts/data/dalops_banjir.py', '--unggah'], cwd=os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..')))

tpl = os.path.join(G, 'cache', 'templat', 'harian-221026.pptx')
if os.path.isdir(os.path.join(ke, 'tpl')):
    shutil.rmtree(os.path.join(ke, 'tpl'))
Z.ZipFile(tpl).extractall(os.path.join(ke, 'tpl'))
subprocess.run(['node', os.path.join(G, 'harian_peta.mjs'), ke], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['node', os.path.join(G, 'harian_ikon.mjs'), ke], check=True, stdout=subprocess.DEVNULL)

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 131226.pptx')
dk = harian.Deck(ke, D, wa, w, T, None)
dk.BJ = None
dk.TANPA_BARU = False
dk.V3 = dk.KRIS_ISI = True
dk.ALT_RINCI = False
dk.CD_PIL = 960120
dk.JENIS_AKHIR = ('lainnya',)
dk.INFO_PIL = True
dk.LAMPIRAN = False
dk.SIAGA = True
dk.GA_GAYAS = ['lingkaran']


def pvmbg_normal(t):
    t = t.replace('Level *III (Awas)*', 'Level *III (Siaga)*')   # 10 Des: salah ketik WA, tiga gunung pada Level III Siaga
    t = t.replace('*1. Gunung Api Awu (', '*1. Gn. Awu (')
    t = _re.sub(r'(\d+)\s*kilometer\b', r'\1 km', t)   # Awu: 'radius 4 kilometer'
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
dk.awal_ga = lambda g_: None   # laporan 9 Des tanpa pil laporan pertama gunung api (arsip laphar mesin ini berhenti, hasilnya 'sebelum 2026')

if AWAL and ALT2:
    dk.TANPA_KONDISI = True
    dk.KARTU_ALT = dk.SIAGA_INFO = dk.TINDAK_INFO = True
    dk.KOLOM_MULAI = False
    dk.INFO_Y = (1280160, 5010912)
    # peringatan dini dan penanda peta dari WA BMKG, aturan sama dengan bot (harian_ringkas.peringatan)
    try: _jp = harian.unduh_json('https://centurisk97.id/udara/data/jarak_pandang.json', os.path.join(ke, 'web', 'jarak_pandang.json'))
    except Exception as e_: _jp = None; print('jarak pandang tidak terunduh:', e_)
    _pusat = json.load(open(os.path.join(harian.AKAR, 'public', 'banjir', 'data', 'pusat_kec.json'), encoding='utf-8'))
    _baris, _peta, _pmb = HR.peringatan(w, harian, _jp, _pusat, T, {x['prov'] for x in D['kejadian']})
    _baris = [b_ for b_ in _baris if b_[1] != 'Kualitas udara']   # PM2,5 hari ini semua kategori Sedang
    print('peringatan dini:', [(b_[1], b_[2].replace('\n', ' '), b_[3], b_[5]) for b_ in _baris], '| PM dibuang', _pmb)
    _SINGKAT = {'Kalimantan Timur': 'Kaltim', 'Sulawesi Tengah': 'Sulteng', 'Sulawesi Utara': 'Sulut', 'Sumatera Selatan': 'Sumsel', 'Kep. Bangka Belitung': 'Kep. Babel', 'Kalimantan Utara': 'Kaltara',
                'Kalimantan Tengah': 'Kalteng', 'Nusa Tenggara Timur': 'NTT'}   # label peta panjang menabrak label tetangga (laporan 9 Des memakai singkatan)
    _TEMPAT = {'94': (137.6, -3.0, 'kiri'), '95': (139.2, -4.6, 'kiri'), '75': (122.6, 0.6, 'kiri')}   # Papua Tengah dan Pegunungan bertumpuk
    # pemilik 10 Des: "jangan terlalu numpuk sampe menghalangi, tapi jgn ditaro di laut". 13 Des: 15 provinsi hujan lebat, jadi peringatan di provinsi
    # yang punya kejadian digambar sebagai lencana kecil menempel di lingkaran kejadiannya; Banten dan DIY (tanpa kejadian, daratan sempit) digambar kecil
    _KECIL = {'36': (105.92, -6.68), '34': (111.02, -8.02)}; _LENCANA = {}
    _prov_kej = {x['prov'] for x in D['kejadian']}
    _kode = {v_: k_ for k_, v_ in harian.NAMA.items()}
    _peta2 = []
    for lo_, la_, lb_, wr_, sisi_ in _peta:
        nm_, jn_ = lb_.split('|', 1)
        k_ = _kode.get(nm_) or next((kk_ for kk_, v_ in HR.TITIK_PROV.items() if abs(v_[0] - lo_) < 1e-6 and abs(v_[1] - la_) < 1e-6), None)   # provinsi berkejadian berlabel kosong: cocokkan lewat titik
        if k_ in _prov_kej or k_ in _KECIL: _LENCANA[k_] = jn_; continue
        if k_ in _TEMPAT: lo_, la_, sisi_ = _TEMPAT[k_]
        _peta2.append((lo_, la_, f"{_SINGKAT.get(nm_, nm_)}|{jn_}", wr_, sisi_))
    _peta = _peta2
    dk.PERINGATAN_PETA = _peta
    dk.PERINGATAN_BARIS = _baris
    dk.PERINGATAN_KET = True
    dk.RES_T = 1520000
    _xs = lambda *j: [x for x in D['kejadian'] if x['jenis'] in j]
    _bj = _xs('banjir'); _cu = _xs('cuaca'); _ls = _xs('longsor'); _kb = _xs('kebakaran_permukiman')
    _rm = sum(int(x['angka'].get('rumah_dampak') or x['angka'].get('rumah') or 0) for x in _cu)
    _kata = HR.ANGKA_KATA
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', f"Memantau banjir di {len(_bj)} kab/kota di {_kata.get(len({x['prov'] for x in _bj}))} provinsi."),
        ('angin_putih', 'Cuaca ekstrem', f"Mengkaji cepat ±{harian.f0(_rm)} rumah terdampak cuaca ekstrem di {len(_cu)} kab/kota."),
        ('api_putih', 'Kebakaran permukiman', f"Mendampingi {harian.f0(sum(x['angka']['kk'] for x in _kb))} KK korban kebakaran di DKI Jakarta."),
    ]
    print('rencana aksi:', [k_[2] for k_ in dk.STRIP_KARTU])

    judul_asli = dk.judul

    def _judul_jenis(a):
        nm_ = lambda j: 'kekeringan' if j == 'kekeringan' else (lambda v: v[0][0].lower() + v[0][1:])(harian.JENIS_LAIN[j])
        urut_ = ['banjir', 'cuaca', 'kekeringan'] + [j for j in harian.JENIS_LAIN if j not in ('banjir', 'cuaca', 'lainnya')] + ['lainnya']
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

sys.path.insert(0, S)
import info3
info3.pasang(harian, lambda j: 'awas_putih' if j == 'lainnya' else harian.JENIS_LAIN[j][1] + '_putih')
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
import rincian

_TIMPA = {}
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
_npv = len({x['prov'] for x in D['kejadian']})
dk.HAL_TAMBAH = [
    (
        [
            ('Rincian lokasi: ', harian.INK, True),
            (f'{_nk} kejadian', harian.ORG, True),
            (' di ', harian.INK, True),
            (f'{_npv} provinsi', harian.ORG, True),
        ],
        lambda: rincian.gambar(dk, harian, _isi_r),
    ),
]

dk.SKALA_LINGKARAN = {'31': 0.6, '32': 0.72, '33': 0.72, '35': 0.72}
dk.POSISI_DARAT = {   # titik lingkaran kejadian (lon, lat), semua di darat
    '31': (107.05, -6.10),
    '32': (107.45, -7.12),
    '33': (108.98, -7.14),
    '35': (112.32, -7.20),
}
dk.LABEL_TITIK = {   # pusat nama di peta (lon, lat)
    '31': (105.25, -5.40),
    '32': (107.35, -8.16),
    '33': (109.15, -5.62),
    '35': (112.05, -5.88),
    'Merapi': (109.72, -8.60),
}


def _lencana_peringatan(s_, MX, MY, MW, MH):
    """Peringatan dini di provinsi berkejadian: lencana kecil berikon bahaya di kanan atas lingkaran kejadian; Banten dan DIY lencana kecil sendiri."""
    E = lambda lo_, la_: (MX + (lo_ - 95.0) / 45.9 * MW, MY + (6.2 - la_) / 17.2 * MH)
    GES = {'19': (40, 25), '32': (0, 10), '33': (0, -15), '35': (40, 0), '96': (-30, 0), '73': (0, 30), '72': (-20, 0)}   # sama dengan peta_blok
    per = {}
    for x in s_.KJ: per.setdefault(x['prov'], []).append(x)
    o = ''
    for k_, jn_ in _LENCANA.items():
        ik_ = ('anginsolid' if 'ngin' in jn_ else 'hujansolid') + '_oranye'
        if k_ in per:
            if k_ in dk.POSISI_DARAT: cx, cy = E(*dk.POSISI_DARAT[k_])
            else:
                px, py = s_.TT['pusat'][k_]; dx, dy = GES.get(k_, (0, 0)); cx, cy = MX + (px + dx) / s_.TT['PW'] * MW, MY + (py + dy) / s_.TT['PH'] * MH
            n_ = len(per[k_]); d = dk.SKALA_LINGKARAN.get(k_, 1) * (219456 if n_ <= 1 else 265176 if n_ <= 3 else 310896)
            ge_ = .56 if k_ == '31' else .5 if k_ in dk.SKALA_LINGKARAN else .44; cx, cy = cx + d * ge_, cy - d * ge_; q = 128016 if k_ in dk.SKALA_LINGKARAN else 146304
        else:
            cx, cy = E(*_KECIL[k_]); q = 155448 if k_ == '36' else 128016
            nm = {'36': 'Banten', '34': 'DIY'}[k_]
            if k_ == '36': o += s_.tx(cx - q / 2 - 27432 - 731520, cy - 73152, 731520, 146304, [nm], sz=680, b=True, al='r', an='ctr', wrap='none')
            else: o += s_.tx(cx + q / 2 + 18288, cy - 73152 + 9144, 731520, 146304, [nm], sz=680, b=True, an='ctr', wrap='none')
        o += s_.kotak(cx - q / 2, cy - q / 2, q, q, 'FFFFFF', 'ellipse', ln=harian.ORG, lw=12700) + s_.gambar(cx - q * .31, cy - q * .31, q * .62, q * .62, ik_)
    return o


dk.KOTAK_PETA = _lencana_peringatan

dk.lbl_kolom, dk.lbl_hot, dk.lbl_kum = 'HOTSPOT DAN SISA', 'hotspot', 'TERBAKAR'
dk.bangun(tpl, nama)
print('ok', nama, '| kejadian', dk.N_TOT, '| tampil', len(D['kejadian']))

import lewat_deck, pdf
from pptx import Presentation as _P

_hal = {i + 1: ' '.join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame) for i, sl in enumerate(_P(nama).slides)}
H_RING = next(i for i, t in _hal.items() if 'INFORMASI BENCANA' in t)
H_RINC = next(i for i, t in _hal.items() if 'RINCIAN LOKASI KEJADIAN' in t)
H_SIAGA = next(i for i, t in _hal.items() if 'Status siaga bencana' in t)
print('halaman generator: ringkasan', H_RING, 'rincian', H_RINC, 'status siaga', H_SIAGA)

SK = 'Laporan Harian Dit. Koordalops BNPB, 12 Des 2026 07.00 s.d. 13 Des 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG, 13 Des 2026 06.00 WIB; PVMBG, data 12 Des 2026'}
SV = {'sumber': 'PVMBG Badan Geologi, data 12 Des 2026; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [3]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 12 Des 2026, 07.00 s.d. 13 Des 2026, 07.00 WIB',
    T,
    pdf=False,
    tanpa_kepada='pemilik 2 Nov 2026: pil Disampaikan kepada dihapus, laporan harian dipresentasikan Kepala BNPB sendiri',
    bagian=[B_R, B_D, B_S],
    spek_tambah={'panel_sisi': 'gelap'},
    susun=[
        dict(SR, halaman=H_RING, bagian=1),
        dict({'sumber': SK}, halaman=H_RINC, bagian=2),
        dict(SV, halaman=H_SIAGA, bagian=3),
    ],
)
print('mesin ok', nama)
pdf_ = pdf.ke_pdf(nama)
rev = lewat_deck.serah_revisi(nama, pdf_)
print('folder', rev)
