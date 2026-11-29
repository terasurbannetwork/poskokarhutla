"""Laporan harian 281126 (format laporan 13 Nov: VERSI_AWAL=1 ALT=2), data WA Koordalops 27 Nov 07.00 s.d. 19.00;
turunan harian/2026-11/2026-11-27/jalan.py (format sama, tanpa slide OMC Aceh). BMKG dan PVMBG 27 Nov 18.00 WIB.
16 Nov pemilik ("kalau di slide 1 ada kayak 'dan 9 lainnya', itu sebutin aja lgsg daerahnya"): kotak hujan dan panel peringatan menulis semua nama.
13 Nov pemilik ("kalau ada GIS BNPB di footer/sumber, hapus aja ya kata2nya"): kaki sumber tanpa "GIS BNPB"."""
import datetime as dt, json, os, subprocess, sys
os.environ.setdefault('VERSI_AWAL', '1')
os.environ.setdefault('ALT', '2')
S = os.path.dirname(os.path.abspath(__file__)); G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)   # S dihitung sebelum chdir
import harian, wa_harian
AWAL = os.environ.get('VERSI_AWAL') == '1'   # 10 Nov pemilik: "versi awal tuh maksudnya yang kayak kemaren dlu aja desainnya": 2 slide, desain 9 Nov, data 10 Nov
if AWAL:
    sys.path.insert(0, S); import desain_kemarin; desain_kemarin.pasang(('judul', 's2') if os.environ.get('ALT') == '2' else desain_kemarin.NAMA)   # alt 2: kolom Kondisi hilang, ikon bencana, gunung Siaga, legenda tengah
# 20 Nov pemilik ("banjir, cuaca, dan gempa warnanya mirip2 jadi susah bedain"): deck ini memakai rona berbeda: banjir biru (tetap),
# cuaca ekstrem ungu, tanah longsor cokelat (tetap), gempa bumi abu tua. Hanya deck ini; warna generator untuk hari lain tidak diubah.
# warna harus dari palet tema BNPB (proyek-bnpb/tema.json): warna di luar palet digeser mesin deck ke warna palet terdekat (ungu sempat jadi slate).
# banjir biru #2F86D1 (aksen biru), cuaca ekstrem hijau tua #3D6B5A (kategori nonalam), tanah longsor emas #A07A32 (skala emas), gempa bumi abu gelap #4B4F58 (kategori sosial)
for _j, _w in (('banjir', ('2F86D1', 'DCEBF8')), ('cuaca', ('3D6B5A', 'E3EDE8')), ('angin', ('3D6B5A', 'E3EDE8')), ('longsor', ('A07A32', 'F4ECDC')), ('gempabumi', ('4B4F58', 'E6EAF0'))):
    harian.JENIS_LAIN[_j] = harian.JENIS_LAIN[_j][:2] + _w
OUT = S; os.makedirs(OUT, exist_ok=True)   # 2 Nov pemilik: format baseline paparan Kepala 011126 lewat mesin ppt-konsultan jadi resmi
def web_repo(ke):
    os.makedirs(ke, exist_ok=True); o = {}
    import urllib.request
    for f in harian.WEB:
        if f in ('kluster_awal.json', 'harian30.json'):   # status Prioritas dan Real Time = website tayang (lebih baru dari repo)
            b = urllib.request.urlopen(urllib.request.Request(f'https://centurisk97.id/data/{f}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
        else:
            b = subprocess.run(['git', 'show', f'origin/main:public/data/{f}'], capture_output=True, check=True).stdout
        open(os.path.join(ke, f), 'wb').write(b); o[f] = json.loads(b)
    return o
asli = harian.angka_karhutla
CUTOFF = '07:00'   # pemilik 27 Okt: "jadikan waktu cutoff hari ini juga jam 7"
def angka_web(kej, web, tanggal, jam):
    hasil = asli(kej, web, tanggal, CUTOFF)
    P, K, WL = web['peta_karhutla.json'], web['peta_karhutla_kab.json'], web['peta_karhutla_wil.json']
    i, i0 = P['hari'].index(min((tanggal - dt.timedelta(days=1)).isoformat(), P['hari'][-1])), P['hari'].index(WL['hari0'])
    def sisa_web(x):
        if not x['lokasi']: return P['prov'].get(x['prov'], {'belum': [0] * 999})['belum'][i] or 0
        if x['lokasi'] in harian.KAWASAN:
            return sum(f[n + 3] for kk in harian.KAWASAN[x['lokasi']] for f in [WL['d'].get(kk, [])] for n in range(0, len(f), 5) if f[n] + i0 == i)
        return next((b for d_, l, b in K['kab'].get(f"{x['prov']}|{x['lokasi']}", {'d': []})['d'] if d_ == i), 0)
    def kum_web(x):
        if not x['lokasi']: return sum(v or 0 for v in P['prov'].get(x['prov'], {'luas': []})['luas'][:i + 1])
        if x['lokasi'] in harian.KAWASAN:
            return sum(f[n + 2] for kk in harian.KAWASAN[x['lokasi']] for f in [WL['d'].get(kk, [])] for n in range(0, len(f), 5) if f[n] + i0 <= i)
        return sum(l for d_, l, b in K['kab'].get(f"{x['prov']}|{x['lokasi']}", {'d': []})['d'] if d_ <= i)
    for x in kej:
        if x['jenis'] == 'karhutla': x['sat']['sisa'], x['sat']['kum'] = sisa_web(x), kum_web(x)
    hari, cutoff, prio, baru = hasil
    return hari, cutoff, prio, lambda k: {**baru(k), 'sisa': P['prov'].get(k, {'belum': [0] * 999})['belum'][i] or 0,
                                          'kum': sum(v or 0 for v in P['prov'].get(k, {'luas': []})['luas'][:i + 1])}
harian.angka_karhutla = angka_web
harian.satelit_kunci = None
import importlib.util as _ilu
_gen_h = sys.modules['harian']; _p_h = os.path.normpath(os.path.join(G, '..', '..', '..', 'scripts', 'data', 'harian.py'))
_sp = _ilu.spec_from_file_location('harian', _p_h); _data_h = _ilu.module_from_spec(_sp); sys.modules['harian'] = _data_h
sys.path.insert(1, os.path.dirname(_p_h)); _sp.loader.exec_module(_data_h)
import satelit; sys.modules['harian'] = _gen_h
asli_h = satelit.hitung; satelit.hitung = lambda t, j, n, kunci=None: asli_h(t, j, n, kunci='publik')   # cache/raw diisi dari FIRMS publik 7 hari
T = dt.date(2026, 11, 28)
import re as _re
def wa_normal(t):
    t = _re.sub(r'\n(\d+) ?\.(?=Bencana)', r'\n\1. ', t)   # 18 Nov: "1.Bencana Alam Banjir" tanpa spasi; 19 Nov: "1 .Bencana"; 28 Nov: "3.Bencana"
    t = t.replace('- ⁠', '- ')   # 16 Nov: "- ⁠Pengungsi" dengan word joiner
    t = _re.sub(r'\bKab (?=[A-Z])', 'Kab. ', t).replace('*(Pengkinian data)*', '(Pengkinian Data)').replace('*(Pengkinian Data*)', '(Pengkinian Data)')
    t = _re.sub(r'\bKota\. (?=[A-Z])', 'Kota ', t); t = _re.sub(r'\*([A-Z])\. Prov\.\s+', r'*\1. Prov. ', t)
    t = _re.sub(r'\n\* ', '\n- ', t); t = _re.sub(r'\nDetail:', '\n- Detail:', t)
    t = t.replace('*(Kejadian Baru)*', '(Kejadian Baru)').replace('*(Pengkinian Data)*', '(Pengkinian Data)')   # urai_wa harian_lanjut: kepala tanpa bintang
    t = t.replace('Kota. Sukabumi', 'Kota Sukabumi').replace('Kota. Bengkulu', 'Kota Bengkulu').replace('Kab. Banggai Kep.', 'Kab. Banggai Kepulauan')
    t = _re.sub(r'\*([A-Z])\. Provinsi ', r'*\1. Prov. ', t)
    t = t.replace('Cuaca Ekstrim', 'Cuaca Ekstrem').replace('Alam Banjr ', 'Alam Banjir ').replace('Kota Adm. Jakarta', 'Kota Administrasi Jakarta')
    t = t.replace('Kab. Kep. Mentawai', 'Kab. Kepulauan Mentawai').replace('Kab. Lima puluh Kota', 'Kab. Lima Puluh Kota').replace('Kab. Limapuluh Kota', 'Kab. Lima Puluh Kota')
    t = _re.sub(r'(\n\d+\. Bencana[^\n]*?),?\s+Prov\. [A-Z][^\n*(]*?(\s*\*?\()', r'\1\2', t)   # "di Kab. Aceh Singkil Prov. Aceh  *(Pengkinian Data)*" & "di Kab. Garut Prov. Jawa Barat *(Kejadian Baru)*"
    t = _re.sub(r'(\n\d+\. Bencana[^\n]*?),\s*(\*?\()', r'\1 \2', t)   # "di Kab. Bandung, *(Pengkinian Data)*"
    n_ = len(_re.findall(r'\n\d+\.\s', t)); print('WA: kejadian dirinci', n_)
    return _re.sub(r'(berdampak signifikan sejumlah\s+)\d+', lambda m: m[1] + str(n_), t)
BMKG_TEKS = open(f'{S}/wa-bmkg.txt', encoding='utf-8').read().replace('Sumatra ', 'Sumatera ')
# 28 Nov: bahan WA Koordalops sela 27/11 07.00 s.d. 19.00 WIB (pagi=False)
wa = wa_harian.koordalops(wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read()), pagi=False); w = wa_harian.bmkg(BMKG_TEKS)
w['pm'] = [r for r in w['pm'] if r[0] != 'Pekanbaru' or r[1] < 500]
ke = os.path.join(OUT, 'kerja-281126')
harian.SIMPAN = satelit.SIMPAN = os.path.isdir(os.path.join(ke, 'web')) and os.environ.get('SEGAR') != '1'
print('mode', 'simpanan' if harian.SIMPAN else 'unduh segar')
web = harian.ambil_web(os.path.join(ke, 'web'))
D = harian.susun(wa, web, T, None)
import csv, glob
import peta_karhutla as PK, titik_palsu as TP
from wilayah import Wilayah
wl = Wilayah(); ind, _ = TP.sel_industri(); deteksi = []
for f in glob.glob(os.path.join(G, 'cache', 'raw', '*.csv')):
    for r in csv.DictReader(open(f)):
        t = dt.datetime.strptime(r['acq_date'] + r['acq_time'].zfill(4), '%Y-%m-%d%H%M').replace(tzinfo=PK.UTC).astimezone(PK.WIB)
        if t.date() != T or not PK.sedang(r): continue
        la, lo = float(r['latitude']), float(r['longitude'])
        if TP.palsu(la, lo, ind): continue
        a_ = wl.cari(lo, la)
        if a_: deteksi.append(('|'.join(str(v) for v in a_[:3]), t))
import satelit
jam_akhir = (max(t for _, t in deteksi) + dt.timedelta(minutes=1)).strftime('%H:%M') if deteksi else '00:01'
a26 = satelit.hitung(T, jam_akhir, 1)
def luas_hari(x):
    ks = harian.KAWASAN[x['lokasi']] if x['lokasi'] in harian.KAWASAN else None
    if ks: return sum(a26['kec'][k]['luas'][-1] for k in ks if k in a26['kec'])
    o = a26['kab'].get(f"{x['prov']}|{x['lokasi']}"); return o['luas'][-1] if o else 0
for x in D['kejadian']:
    if x['jenis'] != 'karhutla' or x['status'] != 'belum' or round(x['sat']['sisa']) or not x['lokasi']: continue
    kunci = set(harian.KAWASAN[x['lokasi']]) if x['lokasi'] in harian.KAWASAN else None
    cocok = sorted(t for k, t in deteksi if (k in kunci if kunci else k.startswith(f"{x['prov']}|{x['lokasi']}|")))
    if cocok:
        x['sat']['api'] = f"{harian.f0(luas_hari(x))} ha baru {T.day} {harian.BULAN[T.month - 1][:3]}"
    else:
        x['status'] = 'berjalan'; x['tangani'] = x['perhatian'] = False; x['sat']['padam_sat'] = True
    print('deteksi hari laporan', x['lokasi'], len(cocok), x['sat'].get('api', '-> selesai'))
import urllib.request
H_SISA = min((T - dt.timedelta(days=1)).isoformat(), web['peta_karhutla.json']['hari'][-1])
print('hari data website', H_SISA)
HL = f"{int(H_SISA[8:])} {harian.BULAN[int(H_SISA[5:7]) - 1][:3].upper()}"
KH = harian.unduh_json(f'https://centurisk97.id/data/kluster_hari/{H_SISA}.json', os.path.join(ke, 'web', f'kluster_hari-{H_SISA}.json'))
json.dump(KH, open(os.path.join(ke, 'web', f'kluster_hari-{H_SISA}.json'), 'w'))
W_ = lambda kk: KH['w'].get(kk) or [0] * 7
P_ = web['peta_karhutla.json']; iS = P_['hari'].index(H_SISA)
ada = {x['prov'] for x in D['kejadian'] if x['jenis'] == 'karhutla'}
BESAR = lambda k: (P_['prov'].get(k, {'belum': [0] * 999})['belum'][iS] or 0) >= 50
for k in sorted(k for k, v in KH['w'].items() if '|' not in k and (v[2] == 3 or BESAR(k)) and k not in ada):
    p_ = P_['prov'].get(k, {'luas': [], 'belum': [0] * 999})
    D['kejadian'].append({'jenis': 'karhutla', 'prov': k, 'lokasi': '', 'status': 'berjalan', 'angka': {}, 'tangani': True, 'perhatian': KH['w'][k][2] == 3,
                          'sat': {'kum': sum(v or 0 for v in p_['luas'][:iS + 1]), 'sisa': p_['belum'][iS] or 0, 'hot': 0}})
    D['prioritas_baru'] = D.get('prioritas_baru', []) + [k]; print('website', H_SISA, 'ditambahkan:', harian.NAMA[k])
for x in D['kejadian']:
    if x['jenis'] == 'karhutla' and x['lokasi'] and x['lokasi'] not in harian.KAWASAN: x['lokasi_wa'], x['sat_kab'] = x['lokasi'], dict(x['sat'])
prov_ada = {x['prov'] for x in D['kejadian'] if x['jenis'] == 'karhutla' and not x['lokasi']}
for x in D['kejadian']:
    if x['jenis'] == 'karhutla' and x['lokasi'] and x['lokasi'] not in harian.KAWASAN and x['prov'] not in prov_ada and (W_(x['prov'])[2] == 3 or BESAR(x['prov'])):
        p_ = P_['prov'][x['prov']]; x['lokasi'] = ''; prov_ada.add(x['prov'])
        x['sat'].update(sisa=p_['belum'][iS] or 0, kum=sum(v or 0 for v in p_['luas'][:iS + 1]))
lebur = [x for x in D['kejadian'] if x['jenis'] == 'karhutla' and x['lokasi'] and x['lokasi'] not in harian.KAWASAN and x['prov'] in prov_ada]
for x in lebur: print('ikut baris provinsi:', x['lokasi'], '->', harian.NAMA[x['prov']])
D['kejadian'] = [x for x in D['kejadian'] if x not in lebur]
for x in D['kejadian']:
    if x['jenis'] != 'karhutla': continue
    ks = harian.KAWASAN.get(x['lokasi']) if x['lokasi'] else None
    x['sat']['hot'] = sum(W_(kk)[4] or 0 for kk in ks) if ks else W_(x['prov'] + (f"|{x['lokasi']}" if x['lokasi'] else ''))[4] or 0
    if not x['lokasi']:
        lv = W_(x['prov'])[2]
        lh = P_['prov'].get(x['prov'], {'luas': [0] * 999})['luas'][iS] or 0
        api_wa = x['status'] != 'selesai' and (x['sat']['hot'] or 0) > 0 and round(lh) > 0
        if api_wa and not round(x['sat']['sisa']): x['sat']['api'] = f"{harian.f0(lh)} ha baru {int(H_SISA[8:])} {harian.BULAN[int(H_SISA[5:7]) - 1][:3]}"
        x['tangani'] = round(x['sat']['sisa']) > 0 or lv == 3 or api_wa; x['perhatian'] = x['tangani'] and (x['perhatian'] or lv == 3 or round(x['sat']['sisa']) >= 100)
        x['status'] = 'berjalan'
        print('website', H_SISA, harian.NAMA[x['prov']], ['Aman', 'Patroli', 'Siaga', 'Prioritas'][max(lv, 0)], round(x['sat']['sisa']), 'ha', x['sat']['hot'], 'FS ->', 'ditangani' if x['tangani'] else 'selesai', 'PERHATIAN' if x['perhatian'] else '')
for x in D['kejadian']:
    if x.get('sat_kab') is not None: x['sat_kab']['hot'] = W_(f"{x['prov']}|{x['lokasi_wa']}")[4] or 0
for x in D['kejadian']:
    if x['jenis'] == 'karhutla' and x['tangani'] and not x['sat']['hot'] and round(x['sat']['sisa']) > 0: x['sat']['hot'] = None
for x in D['kejadian']:
    if x['jenis'] != 'karhutla' or x['lokasi'] or x['sat']['hot'] is not None: continue
    for mundur in range(1, 6):
        h_ = (dt.date.fromisoformat(H_SISA) - dt.timedelta(days=mundur)).isoformat()
        kh_ = harian.unduh_json(f'https://centurisk97.id/data/kluster_hari/{h_}.json', os.path.join(ke, 'web', f'kluster_hari-{h_}.json'))
        w_ = kh_['w'].get(x['prov']) or [0] * 7
        if w_[4]:
            j_, p_ = P_['hari'].index(h_), P_['prov'][x['prov']]
            x['sat'].update(hot=w_[4], sisa=p_['belum'][j_] or 0, kum=sum(v or 0 for v in p_['luas'][:j_ + 1]), dari=h_)
            print('data kosong', H_SISA, harian.NAMA[x['prov']], '-> pakai', h_, w_[4], 'FS', round(x['sat']['sisa']), 'ha'); break
for x in D['kejadian']:
    if x['jenis'] == 'karhutla' and x['tangani'] and not round(x['sat']['sisa']) and not x['sat'].get('api'):
        x['tangani'] = x['perhatian'] = False; print('sisa 0 ha -> selesai', harian.NAMA[x['prov']], x['lokasi'])
kh = [x for x in D['kejadian'] if x['jenis'] == 'karhutla']
D['kejadian'] = sorted(kh, key=lambda x: (not x['tangani'], -x['sat']['sisa'])) + [x for x in D['kejadian'] if x['jenis'] != 'karhutla']
KB_ = web['peta_karhutla_kab.json']['kab']
for x in D['kejadian']:
    if x['jenis'] == 'karhutla' and not x['lokasi']:
        j_ = P_['hari'].index(x['sat'].get('dari') or H_SISA)
        x['kab_sisa'] = [[k.split('|')[1], b] for b, k in sorted(((b, k) for k, v in KB_.items() if k.split('|')[0] == str(x['prov']) for d, l, b in v['d'] if d == j_ and round(b) > 0), reverse=True)]
        x['kab_api'] = [k for k, b in x['kab_sisa']]
wa['laporan'] += len(D.get('prioritas_baru', []))
# format tanpa karhutla: buang karhutla (Luwu + tambahan website)
n_kh = sum(1 for x in wa['kejadian'] if x['jenis'] == 'karhutla') + len(D.get('prioritas_baru', []))
D['kejadian'] = [x for x in D['kejadian'] if x['jenis'] != 'karhutla']; wa['kejadian'] = [x for x in wa['kejadian'] if x['jenis'] != 'karhutla']
wa['laporan'] -= n_kh; print('tanpa karhutla: laporan', wa['laporan'], 'menonjol', len(D['kejadian']))
# 28 Nov (WA 27 Nov 07.00 s.d. 19.00 WIB):
# Masih berlangsung: banjir Kota Subulussalam (TMA 10-40 cm; MULAI 19 Nov), Aceh Singkil (TMA 15-50 cm; MULAI 14 Nov),
#   Bandung (berangsur surut; baru di laporan 27 Nov -> MULAI 26 Nov), longsor Cianjur (akses R4 terputus; baru 27 Nov -> MULAI 26 Nov).
# Tidak masuk: angin kencang Bandung (anginnya sudah lewat, tinggal penanganan; aturan 11 Nov), karhutla Luwu (format tanpa karhutla).
# Kejadian baru (5 kejadian, laphar 27 Nov): banjir Gayo Lues, longsor Garut, banjir Cilacap, banjir Nganjuk, banjir Nunukan.
BERLANGSUNG = {('banjir', 'Kota Subulussalam'): '2026-11-19', ('banjir', 'Aceh Singkil'): '2026-11-14',
               ('longsor', 'Cianjur'): '2026-11-26', ('banjir', 'Bandung'): '2026-11-26'}
MULAI_BARU = {k: '2026-11-27' for k in (('banjir', 'Gayo Lues'), ('longsor', 'Garut'), ('banjir', 'Cilacap'), ('banjir', 'Nganjuk'), ('banjir', 'Nunukan'))}
KJ = lambda x: (x['jenis'], x.get('lokasi'))
lama = [f"{x['jenis']} {x['lokasi'] or x['prov']}" for x in D['kejadian'] if not x.get('baru') and KJ(x) not in BERLANGSUNG]
D['kejadian'] = [x for x in D['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]; wa['kejadian'] = [x for x in wa['kejadian'] if x.get('baru') or KJ(x) in BERLANGSUNG]
for x in D['kejadian']:
    x['baru'] = KJ(x) in MULAI_BARU; x['mulai'] = MULAI_BARU.get(KJ(x)) or BERLANGSUNG[KJ(x)]
print('sudah selesai, dibuang:', lama, '| tampil:', [(x['jenis'], x['lokasi'], x['mulai'], 'baru' if x['baru'] else 'berlangsung') for x in D['kejadian']])
KONDISI = {'Kota Subulussalam': ('Masih tergenang', 'waspada'), 'Gayo Lues': ('Telah surut', 'selesai'), 'Aceh Singkil': ('Sebagian surut', 'surut'),
           'Cianjur': ('Akses R4 terputus', 'waspada'), 'Bandung': ('Berangsur surut', 'surut'), 'Garut': ('Pencarian korban', 'tangani'),
           'Cilacap': ('Penanganan', 'tangani'), 'Nganjuk': ('Telah surut', 'selesai'), 'Nunukan': ('Surut, pembersihan', 'tangani')}
for x in D['kejadian']:
    if (x['jenis'], x['lokasi']) in KONDISI: x['kondisi_pil'] = KONDISI[(x['jenis'], x['lokasi'])]
    elif x['lokasi'] in KONDISI: x['kondisi_pil'] = KONDISI[x['lokasi']]
    else: print('PERINGATAN tanpa pil kondisi:', x['jenis'], x['lokasi'])
    if (x['jenis'], x['lokasi']) == ('longsor', 'Garut') and x.get('angka', {}).get('hilang'):
        x['dampak_pil'] = f"{harian.f0(x['angka']['hilang'])} hilang"
json.dump({**D, 'kejadian': [{**x, 'perhatian': False} for x in D['kejadian']]}, open(os.path.join(ke, 'data.json'), 'w'), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, 'scripts/data/dalops_banjir.py', '--unggah'], cwd=os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..')))
import shutil, zipfile
tpl = os.path.join(G, 'cache', 'templat', 'harian-221026.pptx')
if os.path.isdir(os.path.join(ke, 'tpl')): shutil.rmtree(os.path.join(ke, 'tpl'))
zipfile.ZipFile(tpl).extractall(os.path.join(ke, 'tpl'))
subprocess.run(['node', os.path.join(G, 'harian_peta.mjs'), ke], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['node', os.path.join(G, 'harian_ikon.mjs'), ke], check=True, stdout=subprocess.DEVNULL)
REV2 = False
REV3 = True
ALT2 = os.environ.get('ALT') == '2'
nama = os.path.join(OUT, 'Laporan Kejadian Bencana Harian 281126' + (' (rev2)' if REV2 else '') + (' alt 2' if ALT2 and not AWAL else '')
    + '' + (f" rev {os.environ['ALT_REV']}" if ALT2 and os.environ.get('ALT_REV') else '') + '.pptx')
dk = harian.Deck(ke, D, wa, w, T, None); dk.BJ = None; dk.TANPA_BARU = REV2; dk.V3 = dk.KRIS_ISI = REV3; dk.ALT_RINCI = False
dk.CD_PIL = 960120; dk.INFO_PIL = True; dk.LAMPIRAN = True; dk.SIAGA = True; dk.GA_GAYAS = ['lingkaran']
def pvmbg_normal(t):
    t = _re.sub(r'Level \*([IV]+ \(\w+\))\*', r'Level \1', t)
    t = _re.sub(r',?\s*Pkl\.\s*(\d\d[.:]\d\d\s*WIB)', r' pukul \1', t)
    t = _re.sub(r'(?m)^> LAPORAN KHUSUS GUNUNG API PADA LEVEL (\w+) \((\w+)\)\s*$', lambda m: f'*Laporan khusus gunung api pada Level {m[1]} ({m[2]})*', t)
    t = _re.sub(r'(?m)^\*\d+\. (Gn\. )', r'*\1', t)
    t = t.replace('*Laporan Khusus Gunung Api pada', '*Laporan khusus gunung api pada')
    t = _re.sub(r'(?m)^\*(Visual|Kegempaan|Rekomendasi):\*[ \t]*$', r'\1:', t)
    return _re.sub(r'(\*Gn\. [^(*\n]+?) \([^)]*\)\*', r'\1*', t)
_pvmbg_asli = wa_harian.pvmbg; wa_harian.pvmbg = lambda t: _pvmbg_asli(pvmbg_normal(t))
dk.GA = wa_harian.pvmbg((open(f'{S}/wa-pvmbg.txt', encoding='utf-8').read()))
print('PVMBG', dk.GA['jam'], dk.GA['level'], [(g_['nama'], g_['level'], len(g_['visual']), len(g_['gempa']), len(g_['rekom']), g_['radius'], g_['sektor']) for g_ in dk.GA['gunung']])
if REV3: dk.LAMP_TAMBAH = []
import harian_lanjut as HL2
_wa_tanpa_gempa = _re.sub(r'\n\d+\. (?:Bencana|Kejadian) Alam Gempa Bumi.*?(?=\n\n\*[A-Z]\.|\n\n\n|\Z)', '', wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read()), flags=_re.S)
B3 = HL2.siapkan(S, T, ke, web, H_SISA, KH, _wa_tanpa_gempa, BMKG_TEKS, w)
B3['bmkg_ga'] = dk.GA
dk.TANPA_KONDISI = ALT2 and (AWAL or bool(os.environ.get('ALT_REV')))
dk.HAL_TAMBAH = []
if AWAL:
    import harian_prediksi as HP
    HP.siapkan(B3, ke)
    if ALT2:
        dk.KARTU_ALT = dk.SIAGA_INFO = dk.TINDAK_INFO = True; dk.KOLOM_MULAI = False
        dk.INFO_Y = (1280160, 5010912)
        # BMKG 27 Nov 18.00 WIB (periode 27-29 Nov): PM2.5 tertinggi Kemayoran 35,7 Sedang (tanpa kualitas udara).
        # Siaga hujan lebat 17 provinsi, angin kencang Sulawesi Utara. Provinsi bertanda kejadian tanpa nama (Aceh);
        # Jabar dan Jatim (Nganjuk) tidak dipasang (aturan 20 & 23 Nov); Banten & DKI satu penanda.
        dk.PERINGATAN_PETA = [(97.5, 2.5, '|Hujan lebat', 'oranye', 'kanan'), (99.0, 1.4, 'Sumatera Utara|Hujan lebat', 'oranye', 'kanan'), (100.6, -0.7, 'Sumatera Barat|Hujan lebat', 'oranye', 'kiri'),
                              (102.3, -3.7, 'Bengkulu|Hujan lebat', 'oranye', 'kiri'), (104.2, -3.4, 'Sumatera Selatan|Hujan lebat', 'oranye', 'kanan'), (106.4, -2.4, 'Kep. Bangka Belitung|Hujan lebat', 'oranye', 'kanan'),
                              (104.6, -4.6, 'Lampung|Hujan lebat', 'oranye', 'kiri'), (106.5, -5.8, 'Banten, DKI Jakarta|Hujan lebat', 'oranye', 'kiri'),
                              (115.1, -8.4, 'Bali|Hujan lebat', 'oranye', 'kanan'), (121.0, -9.5, 'NTT|Hujan lebat', 'oranye', 'kanan'), (122.4, 0.65, 'Gorontalo|Hujan lebat', 'oranye', 'kiri'),
                              (124.8, 1.1, 'Sulawesi Utara|Angin kencang', 'oranye', 'kanan'), (127.9, -0.6, 'Maluku Utara|Hujan lebat', 'oranye', 'kanan'),
                              (135.6, -3.0, 'Papua Tengah|Hujan lebat', 'oranye', 'kiri'), (139.2, -4.6, 'Papua Pegunungan|Hujan lebat', 'oranye', 'kiri')]
        dk.JUDUL_STRIP = 'RENCANA AKSI'
        # WA Koordalops 27 Nov 07.00-19.00 (yang tampil): banjir Subulussalam 2.666 + Gayo Lues 8 + Aceh Singkil 3.585 + Bandung 5.940 + Nganjuk 12 = 12.211 KK di 5 provinsi (Aceh, Jabar, Jateng, Jatim, Kaltara);
        # longsor Cianjur 398 KK + Garut 1 hilang; pengungsi Subulussalam 4 KK (18 jiwa)
        dk.STRIP_KARTU = [('banjir_putih', 'Banjir', 'Memantau banjir berdampak pada ±12.211 KK di lima provinsi.'),
                          ('longsor_putih', 'Tanah longsor', 'Menangani longsor berdampak ±398 KK dan 1 hilang di dua kab/kota.'),
                          ('tenda_putih', 'Pengungsi', 'Memantau layanan 4 KK pengungsi di Kota Subulussalam.')]
        dk.PERINGATAN_KET = True
        dk.RES_T = 1325880
        dk.PERINGATAN_BARIS = [('hujansolid_oranye', 'Hujan lebat', 'Aceh, Sumut, Sumbar, Sumsel,\nBabel, Bengkulu, Lampung,\nBanten, DKI, Jabar, Jatim,\nBali, NTT, Gorontalo,\nMalut, Papua Tengah,\nPapua Pegunungan', 'Siaga', 'oranye', '27–29 November'),
                               ('anginsolid_oranye', 'Angin kencang', 'Sulawesi Utara', 'Berpotensi', 'oranye', '27–29 November')]
        tindak_asli = dk.tindak(); tindak_asli = [(tindak_asli[0][0], tindak_asli[0][1], [t.replace('Mengkaji cepat dampak', 'Kaji cepat') for t in tindak_asli[0][2]])] + [(tindak_asli[2][0], 'Peringatan dini', ['•  Hujan lebat berpotensi di 17 provinsi', '•  Angin kencang berpotensi di Sulawesi Utara'])]; dk.tindak = lambda: tindak_asli
        for x in D['kejadian']:
            if x['jenis'] == 'angin': x['jenis'] = 'cuaca'
        judul_asli = dk.judul
        def _judul_jenis(a):
            nm_ = lambda j: 'kekeringan' if j == 'kekeringan' else (lambda v: v[0][0].lower() + v[0][1:])(harian.JENIS_LAIN[j])
            urut_ = ['banjir', 'cuaca', 'kekeringan'] + [j for j in harian.JENIS_LAIN if j not in ('banjir', 'cuaca')]
            hit_ = [(n_, nm_(j)) for j in urut_ for n_ in [sum(1 for x in D['kejadian'] if x['jenis'] == j)] if n_]
            o_ = [(a[0][0].rstrip(': ') + ': Terdapat ', *a[0][1:]), a[1], (' kejadian bencana dengan rincian ', *a[0][1:])]
            for i_, (n_, l_) in enumerate(hit_):
                if i_: o_.append((', dan ' if i_ == len(hit_) - 1 and len(hit_) > 2 else ' dan ' if i_ == len(hit_) - 1 else ', ', *a[0][1:]))
                o_ += [(harian.f0(n_), *a[1][1:]), (' ' + l_, *a[0][1:])]
            return o_
        dk.judul = lambda: (lambda a, b: (_judul_jenis(a), b))(*judul_asli())
        _jx = dk.judul_xml; dk.judul_xml = lambda j_, sz_: _jx(j_, min(sz_, 1800))
        _ka = harian.__dict__['kartu_alt']; harian.__dict__['kartu_alt'] = lambda s_, T_: (lambda T2: [t for t in T2 if t[3] != 'laporan kejadian'] if len(T2) > 5 else T2)(_ka(s_, T_))
sys.path.insert(0, S); import rincian
_TIMPA = {
    ('banjir', 'Kota Subulussalam'): {'kerusakan': '±2.010 rumah, jalan, fasilitas'},
    ('banjir', 'Gayo Lues'): {'kerusakan': '8 rumah'},
    ('banjir', 'Aceh Singkil'): {'kerusakan': '±3.585 rumah, 15 jalan, 5 jembatan'},
    ('longsor', 'Cianjur'): {'kerusakan': '1 jembatan, 1 jalan, 3 fasdik'},
    ('banjir', 'Bandung'): {'kerusakan': '±4.568 rumah, 1 tanggul, 3 jalan'},
    ('longsor', 'Garut'): {'dampak': '1 hilang', 'kerusakan': '1 rumah terancam'},
    ('banjir', 'Cilacap'): {'dampak': '–', 'kerusakan': '3 ruko, 1 jalan, lahan'},
    ('banjir', 'Nganjuk'): {'kerusakan': '12 rumah, jalan desa'},
    ('banjir', 'Nunukan'): {'kerusakan': '4 sekolah, 2 fasum'}}
_wa_r = wa_normal(open(f'{S}/wa-koordalops.txt', encoding='utf-8').read())
_wa_r = _wa_r.replace('Bencana Alam Angin Kencang', 'Bencana Alam Cuaca Ekstrem')
_isi_r = rincian.siapkan(_wa_r, _TIMPA)
for x in D['kejadian']:
    a_ = x.get('angka') or {}
    if not a_.get('kk') and not a_.get('meninggal') and _isi_r(x)['dampak'] == 'Pendataan': x['dampak_pil'] = 'Pendataan'
dk.I.setdefault('jam_navy', os.path.join(ke, 'ik', 'jam-navy.png'))
_pil_asli = dk.pil
def _pil(x_, y_, t_, fill, warna, ikon, **k_):
    if t_ != 'Pendataan': return _pil_asli(x_, y_, t_, fill, warna, ikon, **k_)
    k_['b'] = False; p_, w_ = _pil_asli(x_, y_, t_, 'E6EAF0', harian.TEKS, 'jam_navy', **k_)
    return p_.replace('<a:rPr lang="id-ID"', '<a:rPr lang="id-ID" i="1"'), w_
dk.pil = _pil
_rk = [x for x in D['kejadian'] if x['jenis'] != 'kekeringan']
_nk = len(_rk); _nkab = len({x['lokasi'] for x in _rk}); _npv = len({x['prov'] for x in _rk})
dk.HAL_TAMBAH = list(dk.HAL_TAMBAH or []) + [([('Rincian lokasi: ', harian.INK, True), (f'{_nk} kejadian', harian.ORG, True), (' di ', harian.INK, True), (f'{_nkab} kab/kota', harian.ORG, True),
                                               (' dan ', harian.INK, True), (f'{_npv} provinsi', harian.ORG, True)], lambda: rincian.gambar(dk, harian, _isi_r))]
_ib = harian.Deck.info_bencana
def _info_gabung(s_, *a_, **k_):
    asli_ = s_.LN; grup_ = {}
    for x in asli_: grup_.setdefault((x['jenis'], x['prov']), []).append(x)
    def satu(xs):
        if len(xs) == 1: return xs[0]
        kk_ = sum(x['angka'].get('kk') or 0 for x in xs); md_ = sum(x['angka'].get('meninggal') or 0 for x in xs)
        dp_ = None if kk_ or md_ else ('Pendataan' if all(x.get('dampak_pil') == 'Pendataan' for x in xs) else None)
        return {**xs[0], 'lok_teks': f'{len(xs)} kab/kota', 'angka': {'kk': kk_, 'meninggal': md_}, 'mulai': xs[0]['mulai'], 'baru': xs[0].get('baru'), 'dampak_pil': dp_}
    s_.LN = [satu(v) for v in grup_.values()]; print('tabel info: baris', len(asli_), '->', len(s_.LN))
    try: return _ib(s_, *a_, **k_)
    finally: s_.LN = asli_
harian.Deck.info_bencana = _info_gabung
dk.SKALA_LINGKARAN = {p_: 0.75 for p_ in ('36', '31', '32', '33', '35')}
dk.GUNUNG_LABEL = {'Anak Krakatau': 'kiri'}
dk.POSISI_DARAT = {'36': (106.4, -6.75), '31': (107.55, -6.3), '32': (108.45, -7.2), '33': (111.7, -7.0), '35': (113.85, -7.92)}
dk.LABEL_URUT = {'36': ['bawah'], '31': ['atas'], '32': ['bawah'], '33': ['atas'], '35': ['atas']}
dk.lbl_kolom, dk.lbl_hot, dk.lbl_kum = f'FIRESPOT DAN SISA {HL}', 'firespot', f'TERBAKAR 1 JAN–{HL}'; dk.bangun(tpl, nama)
print('ok', nama, '| hari data', D['hari'], '| cutoff', D['cutoff'], '| kejadian', dk.N_TOT, 'karhutla', len(dk.KH), 'ditangani', len(dk.KH_T), 'perlu perhatian', len(dk.SER), 'selesai', dk.N_SEL, '| Prioritas ditambah', D['prioritas_baru'])
for x in D['kejadian']:
    print(x['jenis'], x['prov'], x['lokasi'] or '(prov)', x['status'], 'DITANGANI' if x['tangani'] else 'selesai', 'PERHATIAN' if x['perhatian'] else '', {k: (round(v) if isinstance(v, (int, float)) else v) for k, v in x.get('sat', {}).items()})
import lewat_deck, shutil, zipfile as Z, pdf
SK = 'Laporan Harian Dit. Koordalops BNPB, 27 Nov 2026 07.00 s.d. 19.00 WIB'
SR, SV = {'sumber': SK + ('; PVMBG, 27 Nov 2026 18.00 WIB' if AWAL and ALT2 else '')}, {'sumber': 'PVMBG Badan Geologi, 27 Nov 2026 18.00 WIB; definisi status Permen ESDM 15/2011'}
B_R, B_D, B_S = ({'judul': 'Ringkasan Situasi', 'label': 'Ringkasan'}, {'judul': 'Rincian Lokasi', 'label': 'Rincian lokasi'}, {'judul': 'Status Siaga Bencana', 'label': 'Status siaga'})
from pptx import Presentation as _P
_hal = {i + 1: ' '.join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame) for i, sl in enumerate(_P(nama).slides)}
H_RING = next(i for i, t in _hal.items() if 'INFORMASI BENCANA' in t)
H_SIAGA = next(i for i, t in _hal.items() if 'Status siaga bencana' in t)
H_RINC = next(i for i, t in _hal.items() if 'RINCIAN LOKASI KEJADIAN' in t)
print('halaman generator: ringkasan', H_RING, 'rincian', H_RINC, 'status siaga', H_SIAGA)
bg = lambda b, h: dict(b, halaman_tetap=[h])
VARIAN = {'utama': ([bg(B_R, 1), bg(B_D, 2), bg(B_S, 3)], [dict(SR, halaman=H_RING, bagian=1), dict({'sumber': SK}, halaman=H_RINC, bagian=2), dict(SV, halaman=H_SIAGA, bagian=3)])}
if os.environ.get('HANYA'): VARIAN = {k: v for k, v in VARIAN.items() if k in os.environ['HANYA'].split(',')}
mentah = nama[:-5] + ' (mentah).pptx'; shutil.copyfile(nama, mentah)
for akhir, (bagian, susun) in VARIAN.items():
    kel = nama.replace('utama', akhir); shutil.copyfile(mentah, kel)
    lewat_deck.bingkai(kel, 'harian', 'Laporan Kejadian Bencana Harian', 'Periode 27 Nov 2026, 07.00 sampai 27 Nov 2026, 19.00 WIB', T, pdf=False,
        tanpa_kepada='pemilik 2 Nov 2026: pil Disampaikan kepada dihapus, laporan harian dipresentasikan Kepala BNPB sendiri',
        bagian=bagian, spek_tambah={'panel_sisi': 'gelap'}, susun=susun)
    _t = kel + '.tmp'
    with Z.ZipFile(kel) as zi, Z.ZipFile(_t, 'w', Z.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            b = zi.read(it.filename)
            if it.filename.endswith('.xml'): b = b.replace('Pare Pare'.encode(), 'Parepare'.encode())
            zo.writestr(it, b)
    os.replace(_t, kel)
    print('mesin ok', kel)
    try: pdf_ = pdf.ke_pdf(kel)
    except PermissionError:
        import time; k2 = kel[:-5] + time.strftime(' %H%M') + '.pptx'; shutil.copyfile(kel, k2); pdf_ = pdf.ke_pdf(k2); os.remove(k2)
    _KE_REV = lewat_deck.serah_revisi(kel, pdf_); print('folder', _KE_REV)
os.remove(mentah)
