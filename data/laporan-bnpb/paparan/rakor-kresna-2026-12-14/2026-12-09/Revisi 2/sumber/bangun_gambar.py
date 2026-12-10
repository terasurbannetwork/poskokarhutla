"""Bangun gambar.html (semua diagram) untuk paparan Kepala BNPB, Rakor Tingkat Menteri KRESNA (Kemenko IPK), 14 Desember 2026.

Pola gambar = standar paparan 301126 (CSS dasar diambil dari proyek Nataru Angkutan 071226).
Data hanya dari sistem dan sumber resmi:
- DIBI BNPB, 23 Nov 2025 sampai 23 Nov 2026 (public/data/dibi_kejadian.json, ditarik 23 Nov 2026)
- InaRISK BNPB: IRBI 2025 per kab (public/data/inarisk/irbi.json) dan jiwa terpapar per bahaya (public/data/inarisk/jiwa.json), ditarik 1 Des 2026
- Registri Centurisk97: public/bencana.json, src/peta_situs.js, docs/centurisk97; nomor kejadian dan hasil pasangan arsip (docs panduan siklus)
- Tangkapan layar centurisk97.id dan inarisk.bnpb.go.id, 9 Desember 2026 (foto/ss-*.png)
Jalankan: python bangun_gambar.py lalu node gambar.mjs
"""
import json, re
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
NT = AKAR.parent / 'proyek-nataru-angkutan-071226'
HB = AKAR.parent / 'proyek-hidromet-basah-301126'
fmt = lambda x: f'{int(round(x)):,}'.replace(',', '.')


def juta(x, d=1):
    return f'{x / 1e6:.{d}f}'.replace('.', ',') + ' juta'


# ---------------------------------------------------------------- data
dk = json.loads((REPO / 'public/data/dibi_kejadian.json').read_text(encoding='utf-8'))
B = [x for x in dk['kejadian'] if x.get('bencana', 1) != 0]
S = lambda k: sum(x.get(k, 0) for x in B)
DIBI = dict(kej=sum(x.get('kejadian', 1) for x in B), kab=len({x['kab_kode'] for x in B}), md=S('meninggal'), hl=S('hilang'),
            ungsi=S('mengungsi'), rumah=S('rr_berat') + S('rr_sedang') + S('rr_ringan'), sekolah=S('f_pendidikan'), faskes=S('f_kesehatan'),
            jembatan=S('jembatan'), ibadah=S('f_ibadah'), kantor=S('f_kantor'), dari=dk['dari'], sampai=dk['sampai'])
JW = json.loads((REPO / 'public/data/inarisk/jiwa.json').read_text(encoding='utf-8'))
TP = {}
for n, b in enumerate(JW['bencana']):
    TP[b['nama']] = sum((v['terpapar'][n] or 0) for v in JW['kab'].values())
PEND = sum(v['penduduk'] for v in JW['kab'].values())
IR = json.loads((REPO / 'public/data/inarisk/irbi.json').read_text(encoding='utf-8'))
N_T = sum(1 for v in IR['status'].values() if v == 'Tinggi')
N_S = sum(1 for v in IR['status'].values() if v == 'Sedang')
BJ = json.loads((REPO / 'public/bencana.json').read_text(encoding='utf-8'))
BJL = BJ if isinstance(BJ, list) else BJ.get('bencana', [])
N_AKTIF = sum(1 for b in BJL if b.get('status', 'aktif') == 'aktif')
PS = (REPO / 'src/peta_situs.js').read_text(encoding='utf-8')
N_HAL = len(re.findall(r'^\s*\["/', PS, re.M))
ANGKA = dict(DIBI=DIBI, TP=TP, PEND=PEND, N_T=N_T, N_S=N_S, N_KAB=len(IR['status']), N_AKTIF=N_AKTIF, N_HAL=N_HAL,
             PAS_DIBI=59.8, PAS_LOG=60.4, N_KEC=7270)
(AKAR / 'data').mkdir(exist_ok=True)
(AKAR / 'data/angka_gambar.json').write_text(json.dumps(ANGKA, ensure_ascii=False, indent=1), encoding='utf-8')


# ---------------------------------------------------------------- komponen
def ik(n):
    return f'<svg class="ik"><use href="#i-{n}"/></svg>'


def kpi(nilai, label, kls='', ikon=None):
    if ikon:
        return f'<div class="kpi ik {kls}"><div class="ki2">{ik(ikon)}</div><div><b>{nilai}</b><span>{label}</span></div></div>'
    return f'<div class="kpi {kls}"><b>{nilai}</b><span>{label}</span></div>'


def layar(img, url, cls='', pos='top'):
    return (f'<div class="br {cls}"><div class="bb"><i></i><i></i><i></i><span>{url}</span></div>'
            f'<div class="bi"><img src="{{IMG:{img}}}" style="object-position:{pos}"></div></div>')


def tanda(n, x, y):
    return f'<div class="tn" style="left:{x}px;top:{y}px">{n}</div>'


F = {}

# ---------------------------------------------------------------- 1 ringkasan
RK = [('sirene', 'Bencana menimpa ruang yang direncanakan',
       f'Setahun terakhir {fmt(DIBI["kej"])} kejadian merusak {fmt(DIBI["sekolah"])} fasilitas pendidikan dan {fmt(DIBI["jembatan"])} jembatan', 'slide 5'),
      ('lapis', 'Dua sistem BNPB mengisi tahap yang berbeda',
       'InaRISK memetakan risiko untuk perencanaan; Centurisk97 memantau, memprakirakan, dan mencatat kejadian', 'slide 7 sampai 11'),
      ('cek', 'Empat prinsip KRESNA sudah berjalan',
       'Satu nomor kejadian, akses berjenjang, model diuji, dan data sampai tingkat desa', 'slide 13 dan 14'),
      ('db', 'Satu Data Bencana menyambung ke Satu Peta',
       'Nomor kejadian tunggal, kode wilayah Kemendagri, dan layanan data terbuka untuk Geoportal', 'slide 15'),
      ('sasaran', 'Usulan kepada forum',
       'Lapisan risiko bencana menjadi rujukan wajib dalam KRESNA, apa pun bentuk kebijakannya', 'slide 17 dan 18')]
_ls = ''.join(f'<div class="l"><div class="li">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div><span class="rj">{c}</span></div>'
              for i, a, b, c in RK)
F['g-ringkas'] = f'''<div class="fig" id="g-ringkas" style="width:1500px;height:610px"><div class="rk2">
<div class="ki"><div class="hero"><span class="es">EXECUTIVE SUMMARY</span>
<h3>Risiko bencana perlu menjadi lapisan rujukan dalam Kebijakan Ruang dan Ekosistem Spasial Nasional</h3>
<p>BNPB membawa dua sistem yang sudah berjalan: InaRISK untuk perencanaan ruang dan Centurisk97 untuk pantauan dan respons.</p></div>
<div class="ls">{_ls}</div></div>
<div class="ka"><div class="wl">Angka kunci</div>
{kpi(fmt(DIBI['kej']), 'kejadian bencana dalam 12 bulan terakhir', 'nv', 'sirene')}
{kpi(juta(TP['Banjir']), 'jiwa tinggal di zona bahaya banjir', 'sg', 'banjir')}
{kpi(fmt(N_T), 'kab/kota berisiko tinggi menurut IRBI 2025', 'aw2', 'grafik')}
{kpi(fmt(ANGKA['N_KEC']), 'kecamatan dipantau harian oleh Centurisk97', '', 'radar')}
</div></div></div>'''

# ---------------------------------------------------------------- 2 masalah: kerusakan dan keterpaparan
IKON_TP = {'Kekeringan': 'kering', 'Cuaca Ekstrim': 'angin', 'Gempabumi': 'gempa', 'Banjir': 'banjir', 'Likuefaksi': 'gempa',
           'Tanah Longsor': 'longsor', 'Banjir Bandang': 'banjir', 'Tsunami': 'tsunami', 'Gelombang Ekstrim dan Abrasi': 'pantai',
           'Letusan Gunungapi': 'gunung'}
TPU = sorted(((k, i) for k, i in IKON_TP.items() if TP.get(k)), key=lambda x: -TP[x[0]])  # semua bahaya berangka; karhutla 0 = belum dihitung InaRISK
NAMA_TP = {'Kekeringan': 'Kekeringan', 'Cuaca Ekstrim': 'Cuaca ekstrem', 'Gempabumi': 'Gempa bumi', 'Banjir': 'Banjir', 'Likuefaksi': 'Likuefaksi', 'Tanah Longsor': 'Tanah longsor', 'Banjir Bandang': 'Banjir bandang',
           'Tsunami': 'Tsunami', 'Gelombang Ekstrim dan Abrasi': 'Gelombang ekstrem dan abrasi', 'Letusan Gunungapi': 'Letusan gunung api'}
mx = max(TP[k] for k, _ in TPU)
_br = ''.join(f'<div class="bt2"><span class="n">{ik(i)}{NAMA_TP[k]}</span><div class="b"><i style="width:{max(TP[k] / mx * 100, 1.2):.1f}%"></i></div>'
              f'<b>{juta(TP[k]) if TP[k] >= 1e6 else fmt(TP[k])}</b></div>' for k, i in TPU)
F['g-masalah'] = f'''<div class="fig" id="g-masalah" style="width:1500px;height:610px"><div class="ms">
<div class="kt"><div class="hb">{ik('rumah')}<b>Kerusakan akibat bencana, {DIBI['dari'][8:].lstrip('0')} November 2025 sampai {DIBI['sampai'][8:].lstrip('0')} November 2026</b></div>
<div class="g6">
{kpi(fmt(DIBI['rumah']), 'rumah rusak berat, sedang, dan ringan', 'nv', 'rumah')}
{kpi(fmt(DIBI['sekolah']), 'fasilitas pendidikan rusak', 'sg', 'buku')}
{kpi(fmt(DIBI['jembatan']), 'jembatan rusak', 'sg', 'jalan')}
{kpi(fmt(DIBI['faskes']), 'fasilitas kesehatan rusak', 'sg', 'amb')}
{kpi(fmt(DIBI['ibadah']), 'rumah ibadah rusak', 'sg', 'gedung')}
{kpi(fmt(DIBI['kantor']), 'kantor pemerintah rusak', 'sg', 'gedung')}
</div>
<div class="ct">{ik('lampu')}<span>Kejadian yang sama menyebabkan <b>{fmt(DIBI['md'])} jiwa meninggal</b>.</span></div></div>
<div class="kt"><div class="hb">{ik('orang')}<b>Penduduk di zona bahaya menurut InaRISK</b></div>
<div class="sub">jiwa, dari {juta(PEND)} penduduk, per jenis bahaya</div>
<div class="bl">{_br}</div>
<div class="ket">Satu orang dapat tinggal di beberapa zona bahaya sekaligus, sehingga angka tidak dijumlahkan. Karhutla belum dihitung InaRISK.</div></div>
</div></div>'''

# ---------------------------------------------------------------- 3 peran dua sistem dalam siklus
F['g-peran'] = f'''<div class="fig" id="g-peran" style="width:1500px;height:610px"><div class="pr">
<div class="tahap t1"><div class="th">{ik('lapis')}<b>Prabencana</b><span>perencanaan ruang dan program</span></div>
<div class="sis in"><div class="sn"><b>InaRISK</b><span>Indeks risiko dan peta bahaya</span></div>
<ul><li>{ik('lapis')}Peta bahaya, kerentanan, kapasitas, risiko</li><li>{ik('kab')}IRBI per kab/kota sejak 2015</li>
<li>{ik('perisai')}Indeks Ketahanan Daerah</li><li>{ik('orang')}Penduduk di zona bahaya per jenis</li></ul></div>
<div class="gun">{ik('sasaran')}<span>Dipakai untuk RTRW, KLHS, dan pemilihan lokasi program</span></div></div>
<div class="pn">{ik('panah')}</div>
<div class="tahap t2"><div class="th">{ik('sirene')}<b>Peringatan dan tanggap darurat</b><span>keputusan harian sampai per jam</span></div>
<div class="sis cr"><div class="sn"><b>Centurisk97</b><span>Pantauan, prediksi, dan respons</span></div>
<ul><li>{ik('radar')}Pantauan otomatis {N_AKTIF} jenis bencana</li><li>{ik('grafik')}Prediksi 3 hari per kab/kota</li>
<li>{ik('chat')}Laporan warga dan BPBD berlokasi</li><li>{ik('truk')}Rencana lapangan dan operasi udara</li></ul></div>
<div class="gun">{ik('sasaran')}<span>Dipakai untuk penetapan status, pengerahan sumber daya, dan peringatan</span></div></div>
<div class="pn">{ik('panah')}</div>
<div class="tahap t3"><div class="th">{ik('pulih')}<b>Pascabencana</b><span>pemulihan dan pembelajaran</span></div>
<div class="sis cr"><div class="sn"><b>Buku Besar Kejadian</b><span>bagian Centurisk97: satu nomor untuk satu kejadian</span></div>
<ul><li>{ik('dok')}Arsip DIBI dan logbook sejak 2011</li><li>{ik('cari')}Rapid assessment dan Jitupasna</li>
<li>{ik('rumah')}Jejak rumah rusak sampai dihuni</li><li>{ik('lapis')}Pelajaran kembali ke peta risiko</li></ul></div>
<div class="gun">{ik('sasaran')}<span>Dipakai untuk rehabilitasi, rekonstruksi, dan pemutakhiran risiko</span></div></div>
<div class="umpan">{ik('pulih')}<span>Kejadian yang tercatat memperbarui peta risiko; peta risiko menajamkan prakiraan dan penempatan program berikutnya</span></div>
</div></div>'''

# ---------------------------------------------------------------- 4 InaRISK
PULAU = [('Sumatra', range(11, 22)), ('Jawa', range(31, 37)), ('Bali dan Nusa Tenggara', range(51, 54)), ('Kalimantan', range(61, 66)),
         ('Sulawesi', range(71, 77)), ('Maluku', range(81, 83)), ('Papua', range(91, 98))]
_pl = ''
for nm, rg in PULAU:
    t = sum(1 for k, v in IR['status'].items() if int(k[:2]) in rg and v == 'Tinggi')
    sd = sum(1 for k, v in IR['status'].items() if int(k[:2]) in rg and v == 'Sedang')
    n = t + sd
    _pl += (f'<div class="pb"><span class="n">{nm}</span><div class="b"><i class="t" style="width:{t / n * 100:.1f}%;min-width:{30 if t else 0}px">{t or ''}</i>'
            f'<i class="s" style="flex:1">{sd}</i></div><b>{n}</b></div>')
assert sum(int(x) for x in re.findall(r'<b>(\d+)</b>', _pl)) == len(IR['status'])
F['g-inarisk'] = f'''<div class="fig" id="g-inarisk" style="width:1500px;height:610px"><div class="sc">
<div class="kiri">{layar('ss-inarisk.png', 'inarisk.bnpb.go.id', 'besar')}</div>
<div class="kanan">
{kpi(fmt(len(IR['status'])), 'kab/kota memiliki Indeks Risiko Bencana Indonesia (IRBI) 2015 sampai 2025', 'nv', 'kab')}
<div class="dua">{kpi(fmt(N_T), 'kab/kota kelas risiko tinggi', 'aw2')}{kpi(fmt(N_S), 'kab/kota kelas risiko sedang', 'sg')}</div>
<div class="kt2"><div class="hb">{ik('grafik')}<b>Kelas risiko IRBI 2025 per pulau</b></div>
<div class="lg2"><span><i class="t"></i>Tinggi</span><span><i class="s"></i>Sedang</span><span class="r">kab/kota</span></div>
<div class="pl">{_pl}</div>
</div></div></div></div>'''

# ---------------------------------------------------------------- 5 Centurisk97 peta
BEN = [('api', 'Kebakaran hutan dan lahan'), ('banjir', 'Banjir dan longsor'), ('gempa', 'Gempa dan tsunami'), ('gunung', 'Gunung api'),
       ('kering', 'Kekeringan'), ('angin', 'Cuaca ekstrem'), ('pantai', 'Pesisir dan rob'), ('awan', 'Kualitas udara')]
_bn = ''.join(f'<div>{ik(i)}<span>{t}</span></div>' for i, t in BEN)
KLP = [('Kebakaran hutan dan lahan', 'api', ('hutan', 'kebakaran lahan')), ('Banjir dan longsor', 'banjir', ('banjir', 'longsor', 'gerakan tanah')),
       ('Cuaca ekstrem', 'angin', ('cuaca', 'angin', 'puting')), ('Kekeringan', 'kering', ('kekeringan',)), ('Gempa dan tsunami', 'gempa', ('gempa', 'tsunami')),
       ('Pesisir dan rob', 'pantai', ('gelombang', 'abrasi', 'rob')), ('Gunung api', 'gunung', ('erupsi', 'gunung'))]
_jk = {k: 0 for k, _, _ in KLP}; _lain = 0
for x in B:
    j = x['jenis'].lower(); n = x.get('kejadian', 1)
    if 'rob' in j:
        _jk['Pesisir dan rob'] += n; continue
    hit = next((k for k, _, kata in KLP if any(w in j for w in kata)), None)
    if hit: _jk[hit] += n
    else: _lain += n
assert sum(_jk.values()) + _lain == DIBI['kej']
_bl = {}
for x in B:
    m = x['tanggal'][:7]; j = x['jenis'].lower(); n = x.get('kejadian', 1)
    g = 'k' if any(w in j for w in ('hutan', 'kebakaran lahan')) else 'b' if (any(w in j for w in ('banjir', 'longsor', 'gerakan tanah')) and 'rob' not in j) else 'l'
    _bl.setdefault(m, {'k': 0, 'b': 0, 'l': 0})[g] += n
assert sum(sum(v.values()) for v in _bl.values()) == DIBI['kej']
_BLN = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
_mxb = max(sum(v.values()) for v in _bl.values())
_jb = '<div class="tr">' + ''.join(
    f'<div class="kl"><div class="tm"><b>{fmt(sum(v.values()))}</b><i class="l" style="height:{v["l"] / _mxb * 100:.1f}%"></i>'
    f'<i class="b" style="height:{v["b"] / _mxb * 100:.1f}%"></i><i class="k" style="height:{v["k"] / _mxb * 100:.1f}%"></i></div>'
    f'<span>{_BLN[int(m[5:]) - 1]}<br>{m[2:4]}</span></div>' for m, v in sorted(_bl.items())) + '</div>'
_jb += ('<div class="lgt"><span><i class="k"></i>Kebakaran hutan dan lahan</span><span><i class="b"></i>Banjir dan longsor</span>'
        '<span><i class="l"></i>Lainnya</span></div>')
F['g-peta'] = f'''<div class="fig" id="g-peta" style="width:1500px;height:610px"><div class="sc">
<div class="kiri">{layar('ss-peta-k.png', 'centurisk97.id', 'besar')}</div>
<div class="kanan">
<div class="dua">{kpi(fmt(N_AKTIF), 'jenis bencana dalam satu peta', 'nv')}{kpi('514', 'kab/kota dan 7.270 kecamatan', 'nv')}</div>
<div class="kt2"><div class="hb">{ik('grafik')}<b>Kejadian per bulan menurut DIBI: api di kemarau, banjir di musim hujan</b></div><div class="jbl">{_jb}</div></div>
<div class="kt2"><div class="hb">{ik('db')}<b>Sumber data otomatis</b></div>
<div class="sm"><span>Satelit titik panas NASA, tiap 3 jam</span><span>Himawari, tiap 10 menit</span><span>Peringatan dini BMKG</span>
<span>Gempa BMKG, status gunung api PVMBG</span><span>Peta bahaya InaRISK</span><span>Laporan harian Pusdalops</span></div></div>
</div></div></div>'''

# ---------------------------------------------------------------- 6 prediksi dan dampak per lokasi
F['g-dampak'] = f'''<div class="fig" id="g-dampak" style="width:1500px;height:610px"><div class="dp">
<div class="alur">
<div class="a">{ik('awan')}<b>Prakiraan dan peringatan</b><span>BMKG, satelit, model hujan</span></div><div class="pn">{ik('panah')}</div>
<div class="a">{ik('grafik')}<b>Level per kab/kota</b><span>0 sampai 3, untuk 3 hari ke depan</span></div><div class="pn">{ik('panah')}</div>
<div class="a">{ik('lapis')}<b>Ditumpuk dengan peta bahaya</b><span>zona bahaya InaRISK per desa</span></div><div class="pn">{ik('panah')}</div>
<div class="a or">{ik('orang')}<b>Penduduk dan fasilitas di area peringatan</b><span>daftar tindakan bagi BPBD</span></div></div>
<div class="dua2">{layar('ss-prediksi-k.png', 'centurisk97.id/prediksi', pos='left top')}{layar('ss-dalops-k.png', 'centurisk97.id/bnpb/dalops', pos='left top')}</div>
</div></div>'''

# ---------------------------------------------------------------- 7 lapor
F['g-lapor'] = f'''<div class="fig" id="g-lapor" style="width:1500px;height:610px"><div class="lp">
<div class="kiri">{layar('ss-lapor-k.png', 'centurisk97.id/lapor', 'besar')}</div>
<div class="kanan"><div class="hb">{ik('chat')}<b>Dari laporan ke data resmi</b></div>
<div class="st"><i>1</i><div><b>Warga atau petugas melapor</b><span>lewat web atau WhatsApp, dalam 24 pilihan bahasa</span></div></div>
<div class="st"><i>2</i><div><b>Asisten AI menanyakan isian yang kurang</b><span>mengikuti formulir juklak, tanpa mengarang angka</span></div></div>
<div class="st"><i>3</i><div><b>Lokasi dan foto bergeotag tercatat</b><span>titik koordinat dan kode desa Kemendagri</span></div></div>
<div class="st"><i>4</i><div><b>BPBD memverifikasi</b><span>laporan warga tidak menjadi kejadian resmi sebelum diverifikasi</span></div></div>
<div class="st or"><i>5</i><div><b>Masuk Buku Besar Kejadian</b><span>bernomor tetap, dapat ditelusuri asal dan waktunya</span></div></div>
</div></div></div>'''

# ---------------------------------------------------------------- 8 empat prinsip KRESNA
PR = [('db', 'Single source of truth', 'Sumber data yang disepakati menjadi rujukan bersama',
       ['Satu nomor untuk satu kejadian di semua modul', 'Kode wilayah Kemendagri sampai desa', 'Status resmi BMKG, PVMBG, dan PU tampil apa adanya'],
       'Perban BNPB 1/2023: Walidata menetapkan nomor induk kejadian'),
      ('kunci', 'Akses yang semakin terbuka', 'Akses sesuai kewenangan dan ketentuan',
       ['Data agregat terbuka tanpa kunci', 'Data rinci dan data pribadi hanya untuk peran berhak', 'Layanan data siap ditautkan ke portal lain'],
       'Perban BNPB 1/2023: empat kelas akses, dari terbuka sampai sangat rahasia'),
      ('sasaran', 'Akurasi fit for purpose', 'Ketepatan data sesuai tujuan pemakaian',
       ['Prakiraan diuji terhadap kejadian nyata setiap hari', 'Model yang belum lulus uji berlabel hipotesis', 'Angka antarsumber berdampingan, tidak dijumlah'],
       'IRBI untuk perencanaan; prakiraan harian untuk operasi'),
      ('pin', 'Berbasis kebutuhan lokasi', 'Data ditentukan konteks lokasi pembangunan atau wilayah terdampak',
       [f'Pantauan harian {fmt(ANGKA["N_KEC"])} kecamatan', 'Penduduk dan fasilitas di area peringatan per desa', 'Laporan lapangan bertitik koordinat'],
       'Data per lokasi menjawab pertanyaan pemda dan K/L di lapangan')]
_pr = ''.join(f'''<div class="p"><div class="ph">{ik(i)}<div><b>{a}</b><span>{b}</span></div></div>
<ul>{''.join(f'<li>{ik("centang")}{x}</li>' for x in c)}</ul><div class="pd">{ik('dok')}<span>{d}</span></div></div>''' for i, a, b, c, d in PR)
F['g-prinsip'] = f'''<div class="fig" id="g-prinsip" style="width:1500px;height:610px"><div class="pp">{_pr}</div></div>'''

# ---------------------------------------------------------------- 9 arsitektur arus data
SUMBER = [('BMKG', 'cuaca, iklim, gempa, tsunami', 'bmkg'), ('PVMBG Badan Geologi', 'gunung api, gerakan tanah', None),
          ('BIG', 'peta dasar, batas wilayah', None), ('Kementerian ATR/BPN', 'rencana tata ruang', None),
          ('Kemendagri', 'kode wilayah, kependudukan', 'kemendagri'), ('Kementerian PU', 'sungai, bendungan, jalan', 'kemenpu')]
PAKAI = [('Geoportal Kebijakan Satu Peta', 'lapisan tematik risiko bencana', 'lapis'), ('Kementerian dan lembaga', 'lokasi program dan kajian', 'gedung'),
         ('Pemerintah daerah dan BPBD', 'RTRW, RPJMD, rencana kontinjensi', 'kab'), ('Masyarakat', 'peringatan dan informasi risiko', 'orang')]


def lg(nama, logo):
    if logo:
        return f'<div class="lg"><img class="logo" src="{{LOGO:{logo}}}"></div>'
    return f'<div class="lg tanpa">{ik("gedung")}</div>'


_sb = ''.join(f'<div class="k">{lg(a, l)}<div><b>{a}</b><span>{b}</span></div></div>' for a, b, l in SUMBER)
_pk = ''.join(f'<div class="k nv2"><div class="lg tanpa">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div></div>' for a, b, i in PAKAI)
F['g-arus'] = f'''<div class="fig" id="g-arus" style="width:1500px;height:610px"><div class="ar">
<div class="kol"><div class="wl">Sumber dari K/L</div>{_sb}</div>
<div class="pa">{ik('panah')}<span>SPLP dan peta</span></div>
<div class="hub"><div class="hl"><img class="logo" src="{{LOGO:bnpb}}"></div><b>BNPB</b>
<div class="hs"><div><b>InaRISK</b><span>risiko dan bahaya</span></div><div><b>Centurisk97</b><span>pantauan dan respons</span></div>
<div><b>DIBI</b><span>data kejadian resmi</span></div></div>
<div class="hk">{ik('db')}<span>Satu nomor kejadian, satu kode wilayah, satu formulir</span></div></div>
<div class="pa">{ik('panah')}<span>layanan data terbuka dan berjenjang</span></div>
<div class="kol"><div class="wl">Pemakai</div>{_pk}</div>
</div></div>'''

# ---------------------------------------------------------------- 10 rencana Satu Data Bencana
RS = [('db', 'Satu nomor kejadian', 'Tiap kejadian bernomor tetap, dipakai BNPB, BPBD, dan K/L; selaras dengan nomor GLIDE internasional'),
      ('kab', 'Satu kode wilayah', 'Kode Kemendagri sampai desa untuk semua data, sehingga data bencana dapat ditumpuk dengan peta K/L'),
      ('dok', 'Satu formulir', 'Formulir juklak dari satu definisi untuk web, WhatsApp, dan luring'),
      ('gedung', 'Satu pintu BPBD', 'BPBD melapor sekali; rekap provinsi dan nasional tersusun otomatis'),
      ('lapis', 'Tersambung ke Satu Peta', 'Layanan peta risiko dan kejadian dibuka ke Geoportal dan portal K/L')]
_rs = ''.join(f'<div class="c">{ik(i)}<b>{a}</b><span>{b}</span></div>' for i, a, b in RS)
TH = [('1', 'Fondasi', 'Buku Besar Kejadian, kode wilayah, dan arsip DIBI serta logbook sejak 2011', 'Arsip 2011 sampai 2026 bernomor kejadian', True),
      ('2', 'Uji coba wilayah', 'BPBD di beberapa provinsi melapor hanya lewat sistem; rekap dicocokkan dengan rekap manual', 'Rekap sistem sama dengan rekap manual', False),
      ('3', 'Perluasan nasional', 'Seluruh BPBD provinsi dan kab/kota; rapid assessment dan Jitupasna dalam satu alur', 'Semua BPBD melapor lewat satu pintu', False),
      ('4', 'Tersambung ke Satu Peta', 'Layanan data ke Geoportal; risiko masa depan dan tata ruang ditumpuk bersama K/L', 'Lapisan kejadian tersedia di Geoportal', False)]
_th = ''.join(f'<div class="t"><div class="tk"><i>{a}</i><em class="{"on" if j else ""}">{"Berjalan" if j else "Tahap berikutnya"}</em></div>'
              f'<div><b>{b}</b><span>{c}</span></div><div class="kl">{ik("sasaran")}<span><b>Keluaran</b>{d}</span></div></div>'
              for a, b, c, d, j in TH)
F['g-satudata'] = f'''<div class="fig" id="g-satudata" style="width:1500px;height:610px"><div class="sd">
<div class="wl">Lima komponen Satu Data Bencana</div><div class="cv">{_rs}</div>
<div class="bw"><div class="kt"><div class="hb">{ik('centang')}<b>Hasil pemadanan awal</b></div>
{kpi(str(ANGKA['PAS_DIBI']).replace('.', ',') + '%', 'kejadian DIBI pada tahun yang tercatat di kedua sumber (2013 sampai 2026, kecuali 2022) sudah dipadankan dengan logbook Pusdalops', 'sg')}
<div class="pg"><i style="width:{ANGKA['PAS_DIBI']}%"></i></div>
<div class="bs2">{ik('db')}<span>Satu kejadian, satu nomor, dipakai DIBI, logbook Pusdalops, dan laporan BPBD</span></div>
<div class="bs2">{ik('pulih')}<span>Dengan satu nomor kejadian, pemadanan data baru berjalan otomatis sejak laporan pertama</span></div></div>
<div class="kt fl"><div class="hb">{ik('jam')}<b>Tahapan</b></div><div class="tl">{_th}</div></div></div>
</div></div>'''

# ---------------------------------------------------------------- 11 opsi kebijakan
OP = [('1', 'Penyesuaian terbatas Perpres yang berlaku', 'Paling cepat; memakai kelembagaan yang sudah ada',
       'Cakupan kebutuhan operasional kebencanaan ditegaskan', 'Lapisan risiko bencana dimasukkan dalam daftar tema rujukan'),
      ('2', 'Penanganan melalui rezim sektoral', 'Tidak menambah regulasi baru', 'Rujukan data risiko bersama antarsektor disepakati',
       'BNPB menetapkan standar lapisan risiko yang dipakai semua sektor'),
      ('3', 'KRESNA sebagai kebijakan tersendiri', 'Kedudukan, fungsi, dan hubungan antarsistem paling jelas', 'Jadwal penyusunan disepakati bersama',
       'Risiko bencana menjadi komponen wajib dalam perencanaan program')]
_op = ''.join(f'<tr><td class="c"><span class="no">{a}</span></td><td class="lk"><b>{b}</b></td><td>{c}</td><td>{d}</td><td class="sy">{ik("sasaran")}{e}</td></tr>'
              for a, b, c, d, e in OP)
F['g-opsi'] = f'''<div class="fig" id="g-opsi" style="width:1500px;height:610px"><div class="op">
<table class="tb"><thead><tr><th style="width:70px">Opsi</th><th style="width:330px">Bentuk kebijakan</th><th>Kelebihan</th><th>Yang perlu disiapkan</th>
<th style="width:390px">Syarat dari sisi kebencanaan</th></tr></thead><tbody>{_op}</tbody></table>
<div class="ps2">{ik('perisai')}<div><b>Posisi BNPB</b><span>Apa pun opsi yang dipilih, lapisan risiko bencana dari InaRISK dan data kejadian dari Satu Data Bencana
menjadi rujukan dalam perencanaan, penempatan, dan pengendalian program pembangunan.</span></div></div>
</div></div>'''

# ---------------------------------------------------------------- 12 usulan tindak lanjut
US = [('tim', 'BNPB masuk kelompok kerja teknis KRESNA untuk tema risiko bencana', 'Kemenko IPK', 'BNPB', 'Desember 2026'),
      ('lapis', 'Lapisan bahaya dan risiko InaRISK masuk Geoportal Kebijakan Satu Peta sebagai tema rujukan', 'BIG', 'BNPB, Kemenko IPK', 'Triwulan I 2027'),
      ('kab', 'Kode wilayah dan nomor kejadian bencana disepakati sebagai kunci data bersama', 'Kemendagri', 'BNPB, BPS', 'Triwulan I 2027'),
      ('dok', 'Rencana tata ruang dan rencana lokasi program K/L dibagikan ke BNPB lewat SPLP', 'Kementerian ATR/BPN', 'Bappenas, K/L', 'Triwulan II 2027'),
      ('cari', 'Uji silang lokasi program strategis terhadap zona bahaya sebelum ditetapkan', 'Bappenas', 'K/L pelaksana, BNPB', 'Penyusunan RKP 2028')]
_us = ''.join(f'<tr><td class="c"><span class="no">{n}</span></td><td class="lk"><div class="ul">{ik(i)}<b>{a}</b></div></td><td><b>{b}</b></td><td>{c}</td><td class="c">{w}</td></tr>'
              for n, (i, a, b, c, w) in enumerate(US, 1))
F['g-usulan'] = f'''<div class="fig" id="g-usulan" style="width:1500px;height:610px"><div class="op">
<table class="tb us"><thead><tr><th style="width:70px">No</th><th>Usulan tindak lanjut</th><th style="width:230px">Penanggung jawab</th><th style="width:230px">Pihak terlibat</th><th style="width:200px">Usulan waktu</th></tr></thead>
<tbody>{_us}</tbody></table>
<div class="ps2">{ik('sasaran')}<div><b>Permohonan kepada forum</b><span>BNPB memohon forum menyepakati lima tindak lanjut ini sebagai bagian rencana kerja KRESNA.</span></div></div></div></div>'''

# ---------------------------------------------------------------- penekanan layar penuh
F['g-pesan'] = f'''<div class="fig" id="g-pesan" style="width:1600px;height:900px"><div class="pz">
<img src="{{IMG:banjir-aceh-tamiang-potong.jpg}}"><div class="gr"></div>
<div class="q"><span class="qm">&ldquo;</span><p>Pembangunan yang memperhitungkan risiko bencana melindungi warga dan menjaga hasil pembangunan.</p>
<b>Peta risiko bencana adalah bagian dari peta pembangunan</b></div></div></div>'''

# ---------------------------------------------------------------- CSS
nt = (NT / 'gambar/bangun_gambar.py').read_text(encoding='utf-8')
CSS_DASAR = nt.split("CSS = '''", 1)[1].split('/* ringkasan */', 1)[0]
CSS = CSS_DASAR + '''
.tr{flex:1;display:flex;gap:6px;align-items:stretch;padding-top:4px}.tr .kl{flex:1;display:flex;flex-direction:column;align-items:center;gap:3px}
.tr .tm{flex:1;width:100%;display:flex;flex-direction:column-reverse;justify-content:flex-start;position:relative}
.tr .tm i{display:block;width:100%}.tr .tm i.k{background:var(--oranye)}.tr .tm i.b{background:var(--navy2)}.tr .tm i.l{background:#B8C2CC}
.tr .tm b{order:9;font-size:12px;color:var(--navy);text-align:center;margin-bottom:2px}.tr span{font-size:11.5px;color:var(--teks3);text-align:center;line-height:1.1}
.lgt{display:flex;gap:16px;justify-content:center;font-size:13px;color:var(--teks2);padding-top:4px}.lgt i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.lgt i.k{background:var(--oranye)}.lgt i.b{background:var(--navy2)}.lgt i.l{background:#B8C2CC}
.jbl{flex:1;display:flex;flex-direction:column;justify-content:space-around;background:#fff;border-radius:10px;padding:6px 12px}
.jb{display:grid;grid-template-columns:215px 1fr 56px;gap:10px;align-items:center}.jb .n{display:flex;align-items:center;gap:8px;font-size:14.5px;font-weight:500;color:var(--navy)}
.jb .n svg{font-size:19px;color:var(--oranye)}.jb .b{height:16px;background:var(--tint);border-radius:5px;overflow:hidden}.jb .b i{display:block;height:100%;background:var(--navy2)}
.jb:first-child .b i{background:var(--oranye)}.jb.ln .n,.jb.ln b{color:var(--teks3)}.jb.ln .b i{background:#B8C2CC}.jb>b{font-size:15px;color:var(--navy);text-align:right}

.lg2{display:flex;gap:18px;font-size:14px;color:var(--teks2);align-items:center}.lg2 i{display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:6px;vertical-align:-2px}
.lg2 i.t{background:var(--oranye)}.lg2 i.s{background:var(--navy2)}.lg2 .r{margin-left:auto}
.pl{flex:1;display:flex;flex-direction:column;justify-content:space-around}
.pb{display:grid;grid-template-columns:190px 1fr 44px;gap:10px;align-items:center}.pb .n{font-size:15px;font-weight:500;color:var(--navy)}
.pb .b{display:flex;height:24px;border-radius:6px;overflow:hidden;background:var(--tint)}
.pb .b i{font-style:normal;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;padding-left:6px;white-space:nowrap}
.pb .b i.t{background:var(--oranye)}.pb .b i.s{background:var(--navy2)}.pb>b{font-size:15px;color:var(--navy);text-align:right}
.br{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 0 0 2px #D5DAE1;display:flex;flex-direction:column;height:100%}
.br .bb{display:flex;align-items:center;gap:6px;background:var(--navy);padding:8px 12px}.br .bb i{width:11px;height:11px;border-radius:50%;background:#5B6B7C}
.br .bb i:first-child{background:var(--oranye)}.br .bb span{margin-left:10px;background:#16324A;color:#DDE6EF;border-radius:99px;padding:2px 14px;font-size:14px}
.br .bi{flex:1;position:relative;overflow:hidden}.br .bi img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.wl{margin-bottom:0}
.hb{display:flex;align-items:center;gap:8px}.hb svg{font-size:24px;color:var(--oranye)}.hb b{font-size:17px;color:var(--navy);text-transform:uppercase;letter-spacing:.04em}
.ket{font-size:14px;color:var(--teks3)}
/* ringkasan */
.rk2{display:grid;grid-template-columns:1fr 400px;gap:18px;height:100%}
.rk2 .ki{display:flex;flex-direction:column;gap:10px}
.rk2 .hero{background:var(--navy);border-radius:16px;padding:16px 22px;color:#fff}
.rk2 .es{display:inline-block;background:var(--oranye);border-radius:99px;padding:3px 14px;font-size:14px;font-weight:700;letter-spacing:.04em}
.rk2 .hero h3{margin:8px 0 4px;font-size:26px;line-height:1.2}.rk2 .hero p{margin:0;font-size:16px;opacity:.88}
.rk2 .ls{flex:1;display:grid;grid-template-rows:repeat(5,1fr);gap:7px}
.rk2 .l{display:grid;grid-template-columns:46px 1fr 150px;align-items:center;gap:12px;background:var(--tint);border-radius:12px;padding:4px 14px}
.rk2 .li{width:42px;height:42px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px}
.rk2 .l b{display:block;font-size:17px;color:var(--navy)}.rk2 .l span{font-size:15px;color:var(--teks2)}
.rk2 .l .rj{text-align:right;font-size:13.5px;font-weight:700;color:var(--oranye)}
.rk2 .ka{display:flex;flex-direction:column;gap:9px}.rk2 .ka .kpi{flex:1;padding:8px 14px}.rk2 .ka .kpi b{font-size:34px}
/* masalah */
.ms{display:grid;grid-template-columns:1fr 1fr;gap:16px;height:610px}
.ms .kt{background:var(--tint);border-radius:16px;padding:14px;display:flex;flex-direction:column;gap:10px}
.ms .g6{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,1fr);gap:9px}.ms .g6 .kpi{padding:8px 14px}
.ms .g6 .kpi b{font-size:34px}.ms .sub{font-size:15px;color:var(--teks2);margin-top:-6px}
.ms .bl{flex:1;display:flex;flex-direction:column;justify-content:space-around;background:#fff;border-radius:12px;padding:8px 14px}
.bt2{display:grid;grid-template-columns:270px 1fr 120px;align-items:center;gap:12px}
.bt2 .n{display:flex;align-items:center;gap:8px;font-size:16.5px;font-weight:500;color:var(--navy)}.bt2 .n svg{font-size:22px;color:var(--oranye)}
.bt2 .b{height:22px;background:var(--tint);border-radius:6px;overflow:hidden}.bt2 .b i{display:block;height:100%;background:var(--navy2);border-radius:6px}
.bt2:first-child .b i{background:var(--oranye)}.bt2 b{font-size:17px;color:var(--navy);text-align:right}
/* peran */
.pr{display:grid;grid-template-columns:1fr 46px 1fr 46px 1fr;grid-template-rows:1fr auto;gap:10px 6px;height:610px}
.pr .tahap{display:flex;flex-direction:column;gap:9px;background:var(--tint);border-radius:16px;padding:12px}
.pr .th{display:grid;grid-template-columns:40px 1fr;column-gap:10px;align-items:center;background:var(--navy);color:#fff;border-radius:12px;padding:8px 12px}
.pr .th svg{grid-row:1/3;font-size:32px;color:#FFB27A}.pr .th b{font-size:19px}.pr .th span{font-size:14px;opacity:.85}
.pr .sis{flex:1;background:#fff;border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:6px}
.pr .sn b{display:block;font-size:22px;color:var(--navy)}.pr .sn span{font-size:14.5px;color:var(--teks3)}
.pr ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;flex:1;justify-content:space-around}
.pr li{display:flex;align-items:center;gap:9px;font-size:16px;color:var(--teks2)}.pr li svg{font-size:20px;color:var(--biru)}
.pr .gun{display:flex;align-items:center;gap:10px;background:var(--oranye-muda);border-radius:10px;padding:8px 12px;font-size:15px;color:var(--navy);font-weight:500}
.pr .gun svg{font-size:24px;color:var(--oranye)}
.pr .pn,.dp .pn{display:flex;align-items:center;justify-content:center;color:var(--oranye);font-size:34px}
.pr .umpan{grid-column:1/6;display:flex;align-items:center;justify-content:center;gap:12px;background:var(--navy);color:#fff;border-radius:99px;padding:10px 20px;font-size:17px}
.pr .umpan svg{font-size:26px;color:#FFB27A}
/* layar + panel */
.sc,.lp{display:grid;grid-template-columns:960px 1fr;gap:16px;height:610px}
.sc .kanan{display:flex;flex-direction:column;gap:10px}.sc .kanan>.kpi{padding:10px 14px}.sc .kanan .kpi b{font-size:34px}
.dua{display:grid;grid-template-columns:1fr 1fr;gap:10px}.dua .kpi{padding:10px 14px}
.kt2{flex:1;background:var(--tint);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:8px}
.kt2 .bs{flex:1;display:flex;align-items:center;gap:10px;background:#fff;border-radius:10px;padding:4px 12px;font-size:15.5px;color:var(--teks2)}
.kt2 .bs svg{font-size:24px;color:var(--biru)}.kt2 .bs b{color:var(--navy)}
.bn{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:7px}.bn div{display:flex;align-items:center;gap:9px;background:#fff;border-radius:10px;padding:4px 10px;font-size:15px;color:var(--navy);font-weight:500}
.bn svg{font-size:22px;color:var(--oranye)}
.sm{display:flex;flex-wrap:wrap;gap:6px}.sm span{background:#fff;border-radius:99px;padding:5px 12px;font-size:14px;color:var(--teks2)}
/* dampak */
.dp{display:flex;flex-direction:column;gap:12px;height:610px}
.dp .alur{display:grid;grid-template-columns:1fr 40px 1fr 40px 1fr 40px 1fr;align-items:stretch}
.dp .a{display:grid;grid-template-columns:40px 1fr;column-gap:10px;align-items:center;background:var(--tint);border-radius:14px;padding:10px 14px}
.dp .a svg{grid-row:1/3;font-size:32px;color:var(--navy)}.dp .a b{font-size:17px;color:var(--navy);line-height:1.15}.dp .a span{font-size:14.5px;color:var(--teks2)}
.dp .a.or{background:var(--oranye)}.dp .a.or *{color:#fff!important}
.dp .dua2{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:14px}
/* lapor */
.lp .kanan{display:flex;flex-direction:column;gap:8px}
.lp .st{flex:1;display:grid;grid-template-columns:40px 1fr;gap:12px;align-items:center;background:var(--tint);border-radius:12px;padding:6px 14px}
.lp .st i{font-style:normal;width:36px;height:36px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px}
.lp .st b{display:block;font-size:17px;color:var(--navy)}.lp .st span{font-size:14.5px;color:var(--teks2)}
.lp .st.or{background:var(--oranye-muda)}.lp .st.or i{background:var(--oranye)}
/* prinsip */
.pp{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;height:610px}
.pp .p{background:var(--tint);border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:10px}
.pp .ph{display:grid;grid-template-columns:44px 1fr;gap:10px;align-items:center;background:var(--navy);border-radius:12px;padding:12px;color:#fff;min-height:118px}
.pp .ph svg{font-size:36px;color:#FFB27A}.pp .ph b{display:block;font-size:20px;line-height:1.15}.pp .ph span{font-size:14.5px;opacity:.85}
.pp ul{flex:1;list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.pp li{flex:1;display:flex;align-items:center;gap:10px;background:#fff;border-radius:10px;padding:6px 12px;font-size:16px;color:var(--teks2);line-height:1.25}
.pp li svg{font-size:22px;color:var(--hijau)}
.pp .pd{display:flex;gap:10px;align-items:center;background:var(--oranye-muda);border-radius:10px;padding:8px 12px;font-size:14.5px;color:var(--navy);font-weight:500;min-height:74px}
.pp .pd svg{font-size:24px;color:var(--oranye)}
/* arus */
.ar{display:grid;grid-template-columns:380px 110px 1fr 110px 360px;gap:6px;height:610px;align-items:stretch}
.ar .kol{display:flex;flex-direction:column;gap:7px}
.ar .k{flex:1;display:flex;gap:12px;align-items:center;background:var(--tint);border-radius:12px;padding:6px 12px}
.ar .k b{display:block;font-size:16.5px;color:var(--navy)}.ar .k span{font-size:14px;color:var(--teks2)}
.ar .k.nv2{background:var(--biru-muda)}
.ar .lg{width:48px;height:48px;display:flex;align-items:center;justify-content:center;flex:none}.ar .lg img{max-width:46px;max-height:46px;object-fit:contain}
.ar .lg.tanpa{background:var(--navy2);border-radius:50%;color:#fff;font-size:24px}
.ar .pa{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;color:var(--oranye);text-align:center}
.ar .pa svg{font-size:44px}.ar .pa span{font-size:13.5px;color:var(--teks2);font-weight:500}
.ar .hub{background:var(--navy);border-radius:22px;padding:18px;display:flex;flex-direction:column;align-items:center;gap:12px;color:#fff;box-shadow:0 0 0 8px var(--oranye-muda)}
.ar .hl{background:#fff;border-radius:50%;width:92px;height:92px;display:flex;align-items:center;justify-content:center}.ar .hl img{max-width:78px;max-height:78px}
.ar .hub>b{font-size:30px}
.ar .hs{flex:1;width:100%;display:flex;flex-direction:column;gap:8px}.ar .hs div{flex:1;background:#16324A;border-radius:12px;padding:8px 14px;display:flex;flex-direction:column;justify-content:center}
.ar .hs b{font-size:20px}.ar .hs span{font-size:14.5px;opacity:.85}
.ar .hk{display:flex;gap:10px;align-items:center;background:var(--oranye);border-radius:12px;padding:10px 14px;font-size:15.5px;font-weight:700}.ar .hk svg{font-size:26px}
/* satu data */
.sd{display:flex;flex-direction:column;gap:10px;height:610px}
.sd .cv{display:grid;grid-template-columns:repeat(5,1fr);gap:0}
.sd .c{position:relative;background:var(--navy);color:#fff;padding:12px 30px 12px 34px;display:flex;flex-direction:column;gap:4px;min-height:178px;
 clip-path:polygon(0 0,calc(100% - 22px) 0,100% 50%,calc(100% - 22px) 100%,0 100%,22px 50%);border-radius:14px}
.sd .c:nth-child(even){background:var(--navy2)}.sd .c:last-child{background:var(--oranye)}
.sd .c svg{font-size:30px;color:#FFB27A}.sd .c:last-child svg{color:#fff}.sd .c b{font-size:18px}.sd .c span{font-size:14.5px;opacity:.92;line-height:1.25}
.sd .bw{flex:1;display:grid;grid-template-columns:330px 1fr;gap:14px}
.sd .kt{background:var(--tint);border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:9px}.sd .kt .kpi b{font-size:48px}
.sd .pg{height:16px;border-radius:8px;background:#fff;overflow:hidden}.sd .pg i{display:block;height:100%;background:var(--oranye)}
.sd .bs2{flex:1;display:flex;gap:10px;align-items:center;background:#fff;border-radius:10px;padding:8px 12px;font-size:14.5px;color:var(--navy)}
.sd .bs2 svg{font-size:24px;color:var(--oranye);flex:none}
.sd .tk{display:flex;align-items:center;justify-content:space-between}.sd .tk em{font-style:normal;font-size:13px;font-weight:700;padding:3px 10px;border-radius:99px;background:var(--tint);color:var(--teks2)}
.sd .tk em.on{background:#DDF3E4;color:#1B6B3A}
.sd .kl{margin-top:auto;display:flex;gap:8px;align-items:flex-start;background:var(--tint);border-radius:10px;padding:8px 10px}
.sd .kl svg{font-size:22px;color:var(--oranye);flex:none}.sd .kl span{font-size:14px!important;color:var(--navy)!important}.sd .kl b{display:block;font-size:13px!important;color:var(--oranye)!important}
.sd .tl{flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.sd .t{background:#fff;border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px}

.sd .t i{font-style:normal;width:36px;height:36px;border-radius:50%;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px}
.sd .t b{display:block;font-size:17px;color:var(--navy)}.sd .t span{font-size:15px;color:var(--teks2);line-height:1.3}
/* opsi dan usulan */
.op{display:flex;flex-direction:column;gap:12px;height:610px}.op table.tb{flex:1;font-size:16.5px}.op table.tb th{font-size:16px}
.op table.tb td{padding:12px 12px}.op table.tb td.lk b{font-size:18px}
.op .no{display:inline-flex;width:38px;height:38px;border-radius:50%;background:var(--navy);color:#fff;align-items:center;justify-content:center;font-weight:700;font-size:18px}
.op td.sy{background:var(--oranye-muda)!important;color:var(--navy);font-weight:500}.op td.sy svg{font-size:20px;color:var(--oranye);margin-right:6px;vertical-align:-3px}
.op .ps2{display:flex;gap:16px;align-items:center;background:var(--navy);color:#fff;border-radius:14px;padding:16px 22px}
.op .ps2 svg{font-size:40px;color:#FFB27A}.op .ps2 b{display:block;font-size:20px}.op .ps2 span{font-size:16.5px;opacity:.92}
.op table.us{height:100%}.op table.us td.lk b{font-size:19px}.op .ul{display:flex;align-items:center;gap:12px}.op .ul svg{font-size:28px;color:var(--oranye)}
.op table.us td{font-size:17px}
/* penekanan */
.pz{position:relative;width:1600px;height:900px}.pz img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.pz .gr{position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,28,44,.92) 0%,rgba(5,28,44,.75) 45%,rgba(5,28,44,.1) 100%)}
.pz .q{position:absolute;left:110px;top:200px;width:900px;color:#fff}.pz .qm{font-size:160px;line-height:.6;color:#FFB27A;font-weight:700}
.pz p{font-size:50px;line-height:1.2;font-weight:700;margin:10px 0 26px}.pz .q b{font-size:24px;font-weight:500;color:#FFD5B5}
.pz .kr{position:absolute;right:24px;bottom:18px;color:#fff;font-size:15px;opacity:.9}
'''
html_hb = (HB / 'gambar/gambar.html').read_text(encoding='utf-8')
sym = html_hb.split('{IKON}', 1)[1].split('</svg>', 1)[0]
out = ('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Diagram paparan Kepala BNPB, Rakor KRESNA</title>'
       f'<style>{CSS}</style></head><body><svg width="0" height="0" style="position:absolute">{{IKON}}{sym}</svg>\n'
       + '\n'.join(F.values()) + '\n</body></html>')
(DI / 'gambar.html').write_text(out, encoding='utf-8')
print('figur', len(F), json.dumps({k: v for k, v in ANGKA.items() if k not in ('TP',)}, ensure_ascii=False))
