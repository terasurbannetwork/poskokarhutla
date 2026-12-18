"""Laporan harian 151226 (4 slide: Ringkasan, Rincian lokasi, OMC Aceh, Status siaga),
data WA Koordalops 14-15 Des 07.00 WIB (pembanding), BMKG & PVMBG 15 Des 06.00 WIB, OMC Aceh 14 Des 2026.
Pemilik 9 Des: tiap kejadian dicek dulu ke semua sumber; WA hanya pembanding. Sudah surut tidak masuk."""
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
    ('gelombang_pasang', ('1C8C8C', 'DDF0F0')),   # 15 Des: abrasi Indragiri Hilir, beda warna dengan banjir
):
    harian.JENIS_LAIN[_j] = harian.JENIS_LAIN[_j][:2] + _w

OUT = S
os.makedirs(OUT, exist_ok=True)
T = dt.date(2026, 12, 15)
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
    # 9 Des: salah ketik WA ('Kab. Kab.', 'Kab. Kota Padang', 'Kejadian Alam', kurung ganda)
    t = t.replace('Kab. Kab. ', 'Kab. ').replace('Kab. Kota Padang', 'Kota Padang').replace('Kejadian Alam ', 'Bencana Alam ').replace('(Kejadian Baru))*', '(Kejadian Baru)*')
    t = t.replace('Bencana Alam Banjir dan Tanah Longsor', 'Bencana Alam Banjir').replace('\n- - Pendampingan', '\n- Pendampingan')
    # 11 Des: Purbalingga di WA 11 Des tertulis banjir, WA 8 Des dan entri sama (50 KK/168 jiwa, tanggap darurat 28 Nov-12 Des) = tanah longsor
    t = t.replace('Bencana Alam Banjir di Kab. Purbalingga', 'Bencana Alam Tanah Longsor di Kab. Purbalingga')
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
    t = t.replace('Bencana Alam Angin Kencang', 'Bencana Alam Cuaca Ekstrem').replace('Bencana Alam Cuaca Ekstrem (Angin Puting Beliung)', 'Bencana Alam Cuaca Ekstrem')   # 12 Des: Karimun puting beliung satu kelompok cuaca ekstrem (judul dan rincian sama)
    t = t.replace('Bencana Alam Cuaca Ekstrim', 'Bencana Alam Cuaca Ekstrem')
    t = _re.sub(r'Bencana Alam\s+Cuaca Ekstrem\s+\(Angin [Kk]encang\)', 'Bencana Alam Cuaca Ekstrem', t)
    t = t.replace('Bencana Alam Longsor ', 'Bencana Alam Tanah Longsor ')
    t = _re.sub(r'\s*\(Kejadian \d+/\d+/\d+\)', '', t)   # 15 Des: tanggal kejadian Kab. Tangerang (13/12) dicatat di MULAI_BARU, bukan di nama lokasi
    t = _re.sub(r'  +', ' ', t)
    n_ = len(_re.findall(r'\n\d+\.\s', t))
    print('WA: kejadian dirinci', n_)
    return _re.sub(r'(sejumlah\s+)\d+', lambda m: m[1] + str(n_), t)


BMKG_TEKS = open(f'{S}/wa-bmkg.txt', encoding='utf-8').read().replace('Sumatra ', 'Sumatera ')


def _sisip_kemarin(t):
    """11 Des: banjir yang masih berlangsung tapi tidak dilaporkan di WA 11 Des diambil dari WA terakhir yang memuatnya
    (Gayo Lues, Riau, Kapuas: WA 8 Des; Pelalawan: WA 9 Des) dan disisipkan sebagai pengkinian. Status per 10 Des dicek ke
    BPBD Riau (5.826 KK di 8 kab/kota, 10 Des), Riau Pos 10 Des (Pelalawan), kunjungan Menhut ke Gayo Lues 10 Des."""
    k8_ = open(f'{S}/../2026-12-08/wa-koordalops.txt', encoding='utf-8').read()
    k9_ = open(f'{S}/../2026-12-09/wa-koordalops.txt', encoding='utf-8').read()

    def ambil(pola_, no_, k_=k8_):
        m_ = _re.search(r'\n\d+\. (Bencana Alam Banjir[^\n]*' + pola_ + r'.*?)(?=\n\d+\. |\n\*[A-Z]\. |\nDemikian|\Z)', k_, flags=_re.S)
        assert m_, pola_
        return f'\n{no_}. ' + m_[1].replace('*(Kejadian Baru)*', '*(Pengkinian Data)*').rstrip() + '\n'
    aceh_ = ambil(r'Gayo Lues', 7)
    riau_ = ('\n\n*R. Prov. Riau*' + ambil('Pelalawan', 1, k9_)
             + ''.join(ambil(p_, n_) for n_, p_ in enumerate(('Kampar', 'Rokan Hulu', 'Rokan Hilir', 'Siak', 'Pekanbaru'), 2)))
    kalteng_ = '\n*M. Prov. Kalimantan Tengah*' + ambil('Kapuas', 1)
    t = t.replace('\n\n*B. Prov. Sumatera Utara*', aceh_ + '\n\n*B. Prov. Sumatera Utara*', 1)
    t = t.replace('\n\n*C. Prov. DKI Jakarta*', riau_ + '\n\n*C. Prov. DKI Jakarta*', 1)
    return t.replace('\nDemikian disampaikan', kalteng_ + '\n\nDemikian disampaikan', 1)


# pemilik 11 Des: "hapus kejadian lama, fokus pada yang terbaru": hanya kejadian di WA 11 Des, tanpa sisipan WA lama
_WA_TEKS = wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read())
wa = wa_harian.koordalops(_WA_TEKS, pagi=True)
w = wa_harian.bmkg(BMKG_TEKS)

ke = os.path.join(OUT, 'kerja-151226')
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
# 9 Des: pengkinian yang masih berlangsung: Aceh Tengah (banjir dan longsor, laphar 3 Des kejadian baru = 2 Des; tanggap darurat SK 8 Des),
# Aceh Utara (Pirak Timur naik lagi), Bener Meriah (tanggap darurat 6-19 Des), Pelalawan (belum surut, "Hari 1" laphar 5 Des = 4 Des).
# Simalungun (sudah surut) dan Indragiri Hulu (surut total) dibuang otomatis. Konflik sosial Sorong dan Jayapura di luar daftar.
# 11 Des (cek semua sumber sebelum bangun, pemilik 9 Des): Aceh Utara berangsur surut; Aceh Tengah mulai surut, longsor lagi, 12 desa
# terisolir (Antara/CNN 10 Des); Bener Meriah 17 desa terisolir (Antara 10 Des); Gayo Lues ditinjau Menhut 10 Des; Riau 8 kab/kota masih
# banjir 5.826 KK (BPBD Riau 10 Des), Pelalawan akses darat putus (Riau Pos 10 Des); Labura masih tergenang; Labusel belum surut (WA saja);
# Kapuas tanpa berita, kondisi terakhir WA 8 Des tinggi air sampai 220 cm; Purbalingga longsor, warga masih mengungsi; Pasuruan kekeringan,
# distribusi air bersih berjalan. Keluar karena sudah surut: Nagan Raya, Mandailing Natal, Padangsidimpuan, Majalengka.
# pemilik 12 Des: "hanya isi kejadian bencana terbaru saja": hanya Kejadian Baru WA 12 Des, pengkinian tidak masuk
# 14 Des (pemilik: "fokus pada bencana terbaru"): hanya Kejadian Baru WA 14 Des; banjir Tapanuli Tengah sudah surut (WA), tidak masuk.
# Cek berita 14 Des: tidak ada berita Des 2026 untuk 11 kejadian baru (Aceh Selatan, Dairi, Kab. Tangerang, Tangsel, Bogor, Magelang,
# Karanganyar, Jember); WA satu-satunya sumber.
# 15 Des (pemilik: "data ini hanya sebagai pembanding ... fokus pada kejadian bencana terbaru"): hanya Kejadian Baru WA 15 Des.
# Kejadian baru yang sudah surut tidak masuk: banjir Jakarta Selatan, Bima, Landak, Jeneponto. Banjir Kab. Bandung berangsur surut (masih masuk).
# Cek berita 15 Des: tidak ada berita Des 2026 untuk Bangli, Cicalengka (Kab. Bandung), Indragiri Hilir, Kab. Bogor, Kota Bogor, Kab. Tangerang;
# WA satu-satunya sumber. Banjir Kab. Tangerang entri 12 laphar 14 Des mulai 13 Des (WA).
BERLANGSUNG = {}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
MULAI_BARU = {KJ(x): '2026-12-13' if KJ(x) == ('banjir', 'Tangerang') else '2026-12-14' for x in D['kejadian'] if x.get('baru') and KJ(x) not in BERLANGSUNG}
print('MULAI_BARU', MULAI_BARU)

# 6 Des pemilik: Aceh Singkil dan Labuhanbatu dihapus dari laporan
HAPUS = {('banjir', 'Jakarta Selatan'), ('banjir', 'Kota Jakarta Selatan'), ('banjir', 'Kota Administrasi Jakarta Selatan'), ('banjir', 'Bima'), ('banjir', 'Landak'), ('banjir', 'Jeneponto'), ('banjir', 'Tapanuli Tengah'), ('banjir', 'Aceh Singkil'), ('banjir', 'Nagan Raya'), ('banjir', 'Majalengka'), ('banjir', 'Mandailing Natal'), ('banjir', 'Kota Padangsidimpuan')}   # pemilik 9 Des: sudah surut tidak dimasukkan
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

nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 151226.pptx')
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
        (103.30, -1.70, 'Jambi|Hujan lebat', 'oranye', 'kanan'),
        (104.20, -3.40, 'Sumsel|Hujan lebat', 'oranye', 'kanan'),
        (105.10, -5.00, 'Lampung|Hujan lebat', 'oranye', 'kanan'),
        (101.70, -4.20, 'Bengkulu|Hujan lebat', 'oranye', 'kiri'),
        # 14 Des pemilik ("rapikan saja", ikon tetap di daratan provinsinya): digeser sedikit agar tidak menumpuk nomor kejadian
        (103.90, -7.30, '|Hujan lebat', 'oranye', 'kiri'),
        (108.07, -5.95, '|Hujan lebat', 'oranye', 'kiri'),
        (109.40, -7.00, '|Hujan lebat', 'oranye', 'kanan'),
        (113.80, -7.30, '|Hujan lebat', 'oranye', 'kanan'),
        (116.25, -8.15, '|Hujan lebat', 'oranye', 'kanan'),   # 15 Des: Bali juga ada kejadian, label provinsi cukup satu
        (113.40, -1.60, 'Kalteng|Hujan lebat', 'oranye', 'kanan'),
        (120.00, -4.00, 'Sulsel|Hujan lebat', 'oranye', 'kiri'),
        (136.20, -3.00, 'Papua Tengah|Hujan lebat', 'oranye', 'kiri'),
        (124.60, 0.90, 'Sulut|Angin kencang', 'oranye', 'kanan'),
    ]
    dk.JUDUL_STRIP = 'RENCANA AKSI'
    dk.STRIP_KARTU = [
        ('banjir_putih', 'Banjir', 'Memantau banjir di 4 kab/kota, pencarian 1 warga di Bangli, dan OMC Aceh.'),
        ('longsor_putih', 'Tanah longsor', 'Menangani rumah terancam longsor di Kota Bogor bersama OPD.'),
        ('banjir_putih', 'Gelombang pasang', 'Menangani rumah terdampak abrasi di Indragiri Hilir bersama BPBD.'),
    ]
    dk.PERINGATAN_KET = True
    dk.RES_T = 1380000
    dk.PERINGATAN_BARIS = [
        (
            'hujansolid_oranye',
            'Hujan lebat',
            'Jambi, Sumsel, Bengkulu,\nLampung, Banten, Jabar,\nJateng, DIY, Jatim, Bali,\nKalteng, Sulsel,\nPapua Tengah',
            'Siaga',
            'oranye',
            '14–17 Desember',
        ),
        (
            'anginsolid_oranye',
            'Angin kencang',
            'Sulut',
            'Berpotensi',
            'oranye',
            '14–17 Desember',
        ),
    ]
    dk.tindak = lambda: [
        ('awas_putih', 'Peringatan dini', [
            '•  Hujan lebat Siaga berlaku di 13 provinsi (14–17 Des)',
            '•  Angin kencang berpotensi di Sulut',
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
            ('3 sorti', harian.ORG, True),
            (' dan ', harian.INK, True),
            ('3.000 kg bahan semai', harian.ORG, True),
            (' pada 14 Desember untuk mengurangi curah hujan di wilayah terdampak banjir', harian.INK, True),
        ],
        lambda: dk.gambar(548640, 1280160, 11094415, 4876800, 'omc_aceh'),
    ),
]

dk.SKALA_LINGKARAN = {p_: 0.72 for p_ in ('32', '33', '34', '35', '36')}
dk.GUNUNG_LABEL = {'Merapi': 'bawah', 'Semeru': 'bawah', 'Awu': 'kanan'}
dk.POSISI_DARAT = {   # 15 Des: '51' Bali di barat pulau agar tidak tertutup ikon peringatan; 14 Des pemilik ("rapikan saja"): jarak dihitung dari bentuk PPTX (160.400 EMU per derajat), tanpa tumpang tindih
    '51': (114.90, -8.30),
    '36': (105.60, -6.35),
    '32': (107.30, -6.95),
    '33': (110.95, -6.60),
    '34': (109.15, -8.35),
    '35': (112.60, -7.00),
}
dk.LABEL_URUT = {'36': ['bawah'], '51': ['bawah'], '32': ['bawah', 'kiri'], '33': ['atas'], '34': ['bawah'], '35': ['atas']}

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

SK = 'Dit. Koordalops BNPB 14-15 Des 2026 07.00 WIB'
SR = {'sumber': SK + '; BMKG & PVMBG, 15 Des 2026 06.00 WIB'}
SOMCA = {'sumber': 'Tim Pendampingan OMC Aceh (Posko Bandara SIM & Lanud Soewondo), laporan 14 Des 2026; hujan model ECMWF IFS (Open-Meteo), 14-15 Des 2026'}
SV = {'sumber': 'PVMBG Badan Geologi, 15 Des 2026 06.00 WIB; definisi status Permen ESDM 15/2011'}
B_R = {'judul': 'Ringkasan Situasi', 'label': 'Ringkasan', 'halaman_tetap': [1]}
B_D = {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi', 'halaman_tetap': [2]}
B_OA = {'judul': 'Operasi Modifikasi Cuaca', 'label': 'OMC', 'halaman_tetap': [3]}
B_S = {'judul': 'Status Siaga Bencana', 'label': 'Status siaga', 'halaman_tetap': [4]}

lewat_deck.bingkai(
    nama,
    'harian',
    'Laporan Kejadian Bencana Harian',
    'Periode 14 Des 2026, 07.00 s.d. 15 Des 2026, 07.00 WIB',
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
