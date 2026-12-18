"""Paparan Kebencanaan Nusa Tenggara Timur 181226, bahan Kepala BNPB untuk Rapat Koordinasi di Lanud El Tari, Kupang, 18 Desember 2026.

  python buat.py "<folder keluaran>" [--tanpa-pdf]

Revisi 2: 01 Kondisi Umum Kebencanaan (3-5), 02 Ancaman Musim Hujan (6-7), 03 Penanganan Bencana 2026 (8-9), 04 Langkah Penanganan (10). Revisi 1 di buat_rev1.py.
Revisi 5: slide 10 logistik Posduklognas Jatiasih per 16 Desember masuk bagian 03; langkah jadi slide 11.
Revisi 6: prakiraan 18 sampai 19 Desember (status.json 17 Desember; 20 Desember dipakai otomatis begitu terbit), longsor Awas di slide 7.
Revisi 7: 02 Ancaman ke Depan (6-8, slide 8 kalender ancaman setahun), 03 Penanganan Kejadian 2026 (9-12: kejadian lain 2026, gempa Flores per Laporan Harian BNPB 9 dan 12 Nov, rumah dan huntara, logistik), 04 Langkah (13).
Revisi 9: laporan Tim Pendampingan BNPB 16 Des (pengungsi, status transisi, huntara per kabupaten) dan slide 13 rencana bantuan peralatan dan logistik BPBD 2026; langkah jadi slide 14.
Revisi 10: deretan kartu angka di slide 11 (rumah rusak dan huntara).
Revisi 8: langkah keenam kemarau 2027 (pemilik 17 Des 2026: "tambahin langkah kemarau 2027").
Alat gambar dan cangkang diimpor dari sumber paparan Papua 161226. Progres huntara (HUNTARA di bawah) berasal dari media dan BNPB dengan tanggal berbeda;
kolom tanggal data wajib ikut tampil dan angkanya tidak dijumlahkan. Ganti isinya begitu data Deputi Rehabilitasi dan Rekonstruksi diterima.
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

SINI = Path(__file__).resolve().parent
sys.path.insert(0, str(SINI.parents[1] / 'bencana-sosial-papua-2026-12-16' / 'sumber'))
from alat import *

J = lambda n: json.loads((SINI / 'data' / n).read_text(encoding='utf-8')); n0 = lambda v: v or 0
MM, OO, BB, HH = ('F8DDE0', MERAH), ('FBE7D6', 'B84E08'), ('EEF3F9', NAVY), ('DCEBF8', BIRU)

# letak nama kabupaten di laut (lon, lat), digaris ke pusat poligon: Flores, Sumba, dan Timor terlalu sempit untuk nama di dalam
LETAK = {'Manggarai Barat': (119.55, -8.55), 'Manggarai': (120.3, -8.0), 'Manggarai Timur': (120.86, -8.02), 'Ngada': (121.0, -9.15), 'Nagekeo': (121.42, -8.17),
         'Ende': (121.72, -9.15), 'Sikka': (122.3, -8.2), 'Flores Timur': (122.85, -8.92), 'Lembata': (123.55, -8.85), 'Alor': (124.75, -7.98),
         'Sumba Barat Daya': (118.98, -9.98), 'Sumba Barat': (119.3, -9.13), 'Sumba Tengah': (119.85, -9.1), 'Sumba Timur': (120.45, -10.48),
         'Timor Tengah Utara': (124.2, -8.82), 'Belu': (125.3, -9.05), 'Malaka': (125.22, -9.95), 'Timor Tengah Selatan': (124.45, -10.38),
         'Kupang': (123.75, -9.15), 'Kota Kupang': (123.12, -10.25), 'Rote Ndao': (122.45, -10.65), 'Sabu Raijua': (121.85, -10.85)}



def catatan(s, x, y, w, h, isi, ik='data'):
    """Catatan dalam kotak abu muda berikon, kata kunci tebal (pemilik 17 Des 2026: "pusing kalau liat plain text unformatted")."""
    bulat(s, x, y, w, h, 'F3F5F8', 4); ikon(s, ik, x + 8, y + (h - 20) / 2, 20, NAVY, .58)
    teks(s, x + 36, y + 4, w - 44, h - 8, kaya(isi, '3A4656'), 8.6, al='l', an='m', bungkus=True, sp=1.04)

def nama_kab(m, sz=5.6):
    """Nama kabupaten/kota kecil di laut dengan garis tipis ke wilayahnya (pemilik 17 Des 2026: "tambahin nama daerahnya tapi tetep clean dan ga crowded")."""
    for kd, n in m.G:
        if kd not in m.sorot: continue
        k = n.split(); dua = len(n) > 11 and len(k) > 1
        bar = [n]
        if dua: i = min(range(1, len(k)), key=lambda i: abs(len(' '.join(k[:i])) - len(' '.join(k[i:])))); bar = [' '.join(k[:i]), ' '.join(k[i:])]
        w = max(lebar(b_, sz) for b_ in bar) + 2; h = sz * 1.2 * len(bar); lo, la = LETAK[n]; x, y = m.X(lo) - w / 2, m.Y(la) - h / 2
        ax, ay = m.pusat(n); ax, ay = m.X(ax), m.Y(ay)
        tx, ty = min(max(ax, x), x + w), min(max(ay, y), y + h)
        garis(m.s, tx, ty, ax, ay, '8A96A6', .4); elips(m.s, ax - 1.3, ay - 1.3, 2.6, '33404F', garis='FFFFFF', tebal=.4)
        teks(m.s, x, y, w, h, n, sz, '33404F', True, 'c', 'm', dua, sp=.88 if dua else None)



# ======================================================================= data
G7 = [('Manggarai', 62, 641, 980), ('Manggarai Timur', 53, 511, 1032), ('Nagekeo', 20, 170, 1343), ('Ngada', 6, 119, 907), ('Sikka', 6, 50, 618), ('Ende', 3, 88, 750), ('Manggarai Barat', 1, 206, 818)]
KEJ = J('kejadian_bnpb_2005_2026.json')['kejadian']; g = defaultdict(list)
for r in KEJ: r['kab'] = r['kab'].title(); g[(r['tanggal'], r['kab'], r['jenis'])].append(r)
for n, md, lk, fs in G7: q = g[('2026-08-15', n, 'GEMPABUMI')][0]; assert (q['meninggal'], q['luka'], q['fasum_rusak']) == (md, lk, fs), n
GMD, GLK, GFS = (sum(x[i] for x in G7) for i in (1, 2, 3)); assert (GMD, GLK, GFS) == (151, 1785, 6448)
KF = ('meninggal', 'hilang', 'luka', 'rumah_rusak', 'terendam')
SEMUA = [dict(tanggal=t, kab=k, jenis=j, **{f: max(n0(x[f]) for x in v) for f in KF}) for (t, k, j), v in g.items()]   # laporan ganda (tanggal, kabupaten, jenis sama): nilai terbesar
# Revisi 7 (pemilik 17 Des 2026: paparan "Kseluruhan, termasuk yg akan datang"): gempa Flores memakai pengkinian Laporan Harian BNPB 9 dan 12 Nov 2026 (data/laphar_ntt_2026.json)
LH = J('laphar_ntt_2026.json'); L12, L9 = LH['gempa_12nov'], LH['gempa_9nov']
RB, RS, RR = L12['rb'], L12['rs'], L12['rr']; RT = RB + RS + RR; assert RT == 54239
GK = [(n, a + b, pg, r3) for n, a, b, pg, r3 in L9['kab']]; GMD = sum(x[1] for x in GK); assert GMD == L12['meninggal'] == 156
R3P = L9['kebutuhan_r3p']; assert abs(sum(x[3] for x in GK) - R3P) < 1e9
# Revisi 9 (pemilik 17 Des 2026: "Update lagi"): laporan Tim Pendampingan BNPB per kabupaten 16 Des 2026 (data/tim-pendampingan-161226/).
# Pengungsi mandiri; Ende tidak melaporkan pengungsi. Status transisi menurut SK bupati yang dikutip tiap laporan; Ende tidak melaporkan status.
PG16 = {'Manggarai': 8244, 'Manggarai Timur': 7814, 'Sikka': 3340, 'Nagekeo': 2992, 'Ngada': 515, 'Manggarai Barat': 478}; PGT = sum(PG16.values()); assert PGT == 23383
TR16 = {'Manggarai': '27 Des 2026', 'Manggarai Timur': '27 Des 2026', 'Nagekeo': '26 Des 2026', 'Ngada': '16 Des 2026', 'Sikka': '10 Mar 2027', 'Manggarai Barat': '10 Mar 2027'}
# huntara: (kabupaten, target, selesai, lebih dari 50%, kurang dari 50%); sisanya penyiapan lahan dan material.
# Ngada 80% masuk >50%, 0-25% masuk <50%; Manggarai Barat dijumlah dari rincian per kecamatan; Ende tahap 1 + tahap 2 (infografis 16 Des).
HT = [('Manggarai Timur', 2648, 652, 550, 918), ('Manggarai', 615, 383, 55, 56), ('Ngada', 268, 162, 52, 54), ('Nagekeo', 393, 104, 66, 223),
      ('Ende', 59, 27, 0, 5), ('Manggarai Barat', 488, 21, 44, 76), ('Sikka', 152, 17, 11, 29)]
HTT, HTS = sum(x[1] for x in HT), sum(x[2] for x in HT); assert (HTT, HTS) == (4623, 1366)
RIW = defaultdict(Counter)
for r in SEMUA:
    RIW[r['jenis']]['n'] += 1
    for f in KF: RIW[r['jenis']][f] += r[f]
RIW['GEMPABUMI']['meninggal'] += GMD - sum(r['meninggal'] for r in SEMUA if r['tanggal'] == '2026-08-15' and r['jenis'] == 'GEMPABUMI')
RIW['GEMPABUMI']['rumah_rusak'] += RT - sum(r['rumah_rusak'] for r in SEMUA if r['tanggal'] == '2026-08-15' and r['jenis'] == 'GEMPABUMI')   # data awal gempa Flores diganti pengkinian Laporan Harian BNPB 12 Nov 2026
ZOM = J('zom.json')['zom']; assert len(ZOM) == 28
AKHIR_DES = [z for z in ZOM if z['awal'] in ('DES II', 'DES III')]; assert len(AKHIR_DES) == 26 and {z['puncak'] for z in ZOM} == {'JAN', 'FEB'}
URUT = ['NOV II', 'DES I', 'DES II', 'DES III']; NMA = {'NOV II': '11–20 Nov', 'DES I': '1–10 Des', 'DES II': '11–20 Des', 'DES III': '21–31 Des'}


def musim(kab):
    """Rentang awal musim hujan dan bulan puncak semua zona musim yang memuat kabupaten itu."""
    Z = [z for z in ZOM if re.search(re.escape(kab.lower()) + r'(?! (barat|timur))', z['wilayah'].lower())]; assert Z, kab
    a = sorted({z['awal'] for z in Z}, key=URUT.index); p = sorted({z['puncak'] for z in Z}, key=('JAN', 'FEB').index)
    aw, ak = NMA[a[0]].split('–'), NMA[a[-1]].split('–')[1]
    return f'{aw[0]}{"" if aw[1][-3:] == ak[-3:] else aw[1][-4:]} sampai {ak}', ' dan '.join({'JAN': 'Januari', 'FEB': 'Februari'}[x] for x in p), len(Z)


# Revisi 6 (pemilik 17 Des 2026: "segarin prakiraan slide 7 buat 18-20 des"): status.json 17 Des memuat hari 16 sampai 19 Des; 20 Des terpakai begitu terbit
PR = J('prakiraan_171226.json'); HR = [d for d in (18, 19, 20) if f'2026-12-{d}' in PR['hari']]; H = [PR['hari'].index(f'2026-12-{d}') for d in HR]
RENTANG = f'{HR[0]} sampai {HR[-1]} Desember'
PK = defaultdict(lambda: dict(b=Counter(), l=Counter(), mm=0, hari=[0] * len(H)))
for k, v in PR['kec'].items():
    o = PK[k.split('|')[1]]; b, l = max(v['b'][i] for i in H), max(v['l'][i] for i in H); o['b'][b] += 1; o['l'][l] += 1; o['mm'] = max(o['mm'], *(v['h3d'][i] for i in H))
    for j, i in enumerate(H): o['hari'][j] = max(o['hari'][j], v['b'][i], v['l'][i])
TB = {lv: sum(o['b'][lv] for o in PK.values()) for lv in (1, 2, 3)}; TL = {lv: sum(o['l'][lv] for o in PK.values()) for lv in (1, 2, 3)}


foto = Image.open(SINI / 'data' / 'foto-sampul.jpg')
# Revisi 2 (pemilik 16 Desember 2026: "bikin yang general ... gausah personalized kayak pemulihan gempa flores ... ini paparan kebencanaan"):
# susunan umum gaya paparan Papua: kondisi umum, ancaman musim hujan, penanganan bencana 2026 (gempa Flores salah satu isinya), langkah; tanpa pembatas bab
# sampul dua baris skala 0,86 seperti paparan Papua 161226 (pemilik 16 Desember 2026: judul empat baris "spacing dan sizingnya jelek")
K = Deck('Paparan Kebencanaan Nusa Tenggara Timur 181226', ['Paparan Kebencanaan', 'Nusa Tenggara Timur'], 'Paparan Kebencanaan Nusa Tenggara Timur',
         ['Kondisi Umum Kebencanaan', 'Ancaman ke Depan', 'Penanganan Kejadian 2026', 'Langkah Penanganan'], [3, 3, 5, 1], foto, foto.crop((250, 0, 766, foto.size[1])), 'Foto: BNPB, 16 Agustus 2026, Wikimedia Commons',
         rekat=('15 Agustus', '1 Desember', 'Nusa Tenggara Timur', '16 Desember', 'tahap I', '31 Desember', 'musim hujan'), skala=.86, pembatas=False)
K.ikon_judul = False   # pemilik 17 Des 2026: "icon di judul hapus"

S_B = 'Data Bencana Indonesia BNPB, 14 Desember 2026'
G = geo(('53', '52', '51')); BATAS = (118.6, 125.4, -11.2, -7.9)


def kaya(t, warna=TEKS2, kuat=INK):
    """**teks** jadi tebal berwarna kuat."""
    return [(k, kuat if i % 2 else warna, bool(i % 2)) for i, k in enumerate(t.split('**')) if k]


# ----------------------------------------------------------------------- angka bersama
R16 = [r for r in SEMUA if r['tanggal'] >= '2016']; TH = list(range(2016, 2027)); AKHIR = max(r['tanggal'] for r in R16)
KEL = [('Cuaca ekstrem', ('CUACA EKSTREM',), '9CC3E6'), ('Banjir', ('BANJIR',), BIRU), ('Tanah longsor', ('TANAH LONGSOR',), '8A5A2B'),
       ('Kekeringan dan karhutla', ('KEKERINGAN', 'KEBAKARAN HUTAN DAN LAHAN'), 'E8743B'), ('Lainnya', ('GEMPABUMI', 'ERUPSI GUNUNG API', 'GELOMBANG PASANG DAN ABRASI'), '9AA5B4')]
assert {j for _, js, _ in KEL for j in js} >= {r['jenis'] for r in R16}
PER_KAB = Counter(r['kab'] for r in R16)
SER = [r for r in SEMUA if '2021-04-01' <= r['tanggal'] <= '2021-04-05']; sj = sum(r['meninggal'] + r['hilang'] for r in SER); bj = RIW['BANJIR']['meninggal'] + RIW['BANJIR']['hilang']
mundur = sum('MUNDUR' in z['banding_awal'] for z in ZOM); assert mundur == 26
GA_N = ['Lewotobi Laki-laki', 'Ili Lewotolok', 'Iya', 'Anak Ranakah']
st = lambda n, j: n * j / 1000; A_RR, A_RS = st(RR, 15), st(RS, 30)

KEP = [('cuaca-ekstrem', 'Siaga darurat musim hujan', f'Musim hujan mulai pada **11 sampai 31 Desember** di **{len(AKHIR_DES)} dari 28 zona** dan mencapai puncak pada **Januari dan Februari**.',
        'Gubernur **menetapkan status siaga darurat** banjir, longsor, dan cuaca ekstrem, serta **membuka posko gabungan** provinsi.', 'Gubernur NTT|BPBD NTT', '23 Desember'),
       ('tanggap-darurat', 'Personel, peralatan, dan logistik', 'Banjir, longsor, dan gelombang tinggi dapat memutus angkutan antarpulau ke **Flores, Sumba, Timor, dan pulau kecil**.',
        'Tiap unsur **melaporkan jumlah personel, peralatan, dan logistik**, lalu **menempatkannya di tiap pulau** sebelum puncak hujan.', 'BPBD NTT|TNI dan Polri|Basarnas', '23 Desember'),
       ('peringatan', 'Peringatan dini dan evakuasi', f'Prakiraan {RENTANG} menunjukkan **longsor Awas di {TL[3]} dan Siaga di {TL[2]} kecamatan** serta banjir Waspada di **{TB[1] + TB[2]} kecamatan**.',
        'BPBD kabupaten/kota **meneruskan peringatan dini BMKG sampai ke desa** dan **menetapkan jalur serta tempat evakuasi**.', 'BPBD kabupaten/kota|BMKG', '23 Desember'),
       ('gunungapi', 'Gunung api dan banjir lahar', '**Empat gunung api** berstatus Waspada. Hujan lebat dapat memicu **banjir lahar** di sungai yang berhulu di Lewotobi Laki-laki.',
        'Pemerintah daerah **menjaga radius larangan** dan **memantau sungai berhulu di gunung api** saat hujan lebat.', 'BPBD Flores Timur|PVMBG', '18 Desember'),
       ('rumah', 'Pemulihan gempa Flores', f'Transisi Nagekeo, Manggarai, dan Manggarai Timur **berakhir 26 sampai 27 Desember**; Sikka dan Manggarai Barat sampai **10 Maret 2027**. **{rb(HTS)} dari {rb(HTT)} huntara** selesai.',
        'Bupati Nagekeo, Manggarai, dan Manggarai Timur **memutuskan perpanjangan status atau peralihan ke pemulihan** sebelum 26 Desember serta **menetapkan tanggal selesai huntara**.', 'Gubernur NTT|Bupati terdampak|BNPB', '23 Desember'),
       ('kekeringan', 'Kemarau 2027', '**78 persen** kekeringan dan karhutla terjadi pada **Juli sampai September**. Kekeringan Sabu Raijua 2026 berdampak pada **95.082 jiwa**.',
        'Gubernur dan bupati **menyusun rencana kontinjensi kekeringan dan karhutla** serta **menyiapkan sumber dan distribusi air bersih** sebelum kemarau.', 'Gubernur NTT|BPBD kabupaten/kota', 'Mei 2027')]

# ======================================================================= 1. ringkasan
s = K.halaman(0, [('Nusa Tenggara Timur memasuki', 0), (' puncak musim hujan', 1), (' pada Januari dan Februari; penanganan mencakup', 0), (' 6 langkah', 1)], 'ringkasan',
              'Data Bencana Indonesia BNPB, 14 Des 2026; BMKG; ECMWF; Laporan Harian BNPB, 12 Nov 2026; Tim Pendampingan BNPB, 16 Des 2026')
bulat(s, 43.2, 101, 548, 78, NAVY, 5); pil(s, 43.2 + 18 + lebar('RINGKASAN', 7.6) / 2 + 7, 117, 'RINGKASAN', ORANYE, 'FFFFFF', sz=7.6, h=14)
teks(s, 61.2, 128, 515, 20, 'Fokus rapat: kesiapsiagaan musim hujan dan pemulihan bencana', 13.5, 'FFFFFF', True)
teks(s, 61.2, 148, 515, 28, 'Rapat memastikan kesiapan tiap unsur menghadapi banjir, longsor, cuaca ekstrem, dan gunung api, serta menuntaskan hunian warga terdampak gempa.', 8.8, 'C9D3E0', False, 'l', 't', True)
FAKTA = [('data', 'Riwayat bencana', f'Nusa Tenggara Timur mencatat **{rb(len(R16))} kejadian bencana** sejak 2016. **Cuaca ekstrem dan banjir** paling sering terjadi.'),
         ('banjir', 'Korban banjir', f'Sejak 2005, banjir menyebabkan **{rb(bj)} orang meninggal dan hilang**. **Siklon Seroja** pada April 2021 menjadi kejadian terbesar.'),
         ('gempa', 'Penanganan 2026', f'Gempa Flores menyebabkan **{GMD} orang meninggal** dan merusak **{rb(RT)} rumah**; **{rb(HTS)} dari {rb(HTT)} huntara** selesai per 16 Desember. Kekeringan melanda **Sabu Raijua**.'),
         ('cuaca-ekstrem', 'Musim hujan', f'Musim hujan mulai pada **11 sampai 31 Desember** di **{len(AKHIR_DES)} dari 28 zona**; puncaknya pada **Januari dan Februari**.'),
         ('longsor', f'Ancaman ke depan', f'Prakiraan {RENTANG}: **longsor Awas di {TL[3]} kecamatan**. Kemarau membawa **kekeringan dan karhutla** pada **Juli sampai September**.')]
h = (500 - 187 - 4 * (len(FAKTA) - 1)) / len(FAKTA)
for i, (ik, j, k) in enumerate(FAKTA):
    y = 187 + i * (h + 4); bulat(s, 43.2, y, 548, h, 'FDF1E7' if i == 0 else 'F3F5F8', 4)
    ikon(s, ik, 53.2, y + h / 2 - 14, 28, ORANYE if i == 0 else NAVY, .58)
    n = baris_teks(k.replace('**', ''), 490, 9.2); tb = 15 + n * 12.4; y1 = y + (h - tb) / 2
    teks(s, 91, y1, 490, 15, j, 10.6, ORANYE if i == 0 else INK, True, an='t')
    teks(s, 91, y1 + 15, 490, n * 12.4 + 2, kaya(k, '3A4656'), 9.2, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.04)
bulat(s, 603.2, 101, 313.6, 399, 'FFF6EF', 5, garis='F6C9A6', tebal=.75)
teks(s, 617.2, 109, 290, 20, 'LANGKAH PENANGANAN', 8.6, ORANYE, True, spc=80)
hc = (500 - 137 - 10 - 6 * (len(KEP) - 1)) / len(KEP)
for i, (ik, a, kd, lg, pj, bt) in enumerate(KEP):
    y = 137 + i * (hc + 6); bulat(s, 613.2, y, 293.6, hc, 'FFFFFF', 4)
    ikon(s, ik, 623.2, y + hc / 2 - 14, 28, ORANYE if i % 2 == 0 else NAVY, .58)
    teks(s, 659, y + 6, 170, 15, a, 10.2, INK, True, an='t'); pil(s, 899 - lebar(bt, 7.4) / 2 - 7, y + 13.5, bt, *OO, sz=7.4, h=14)
    n = baris_teks(lg.replace('**', ''), 238, 8.2)
    teks(s, 659, y + 22, 238, hc - 26, kaya(lg, '3A4656'), 8.2, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.02)

# ======================================================================= 2. kejadian per tahun dan per kabupaten
hit = lambda js, y: sum(1 for r in R16 if r['jenis'] in js and int(r['tanggal'][:4]) == y)
seri = [(n, [hit(js, y) for y in TH]) for n, js, _ in KEL]; jml = [sum(v[i] for _, v in seri) for i in range(len(TH))]; ym = TH[jml.index(max(jml))]
n_ce, n_bj = (sum(1 for r in R16 if r['jenis'] == j) for j in ('CUACA EKSTREM', 'BANJIR'))
s = K.halaman(0, [('Nusa Tenggara Timur mencatat', 0), (f' {rb(len(R16))} kejadian bencana', 1), (' sejak 2016;', 0), (' cuaca ekstrem dan banjir', 1), (' paling sering terjadi', 0)], 'data', S_B)
panel(s, 43.2, 520, 'Kejadian bencana per tahun, 2016 sampai 2026 (Kejadian)', 'kalender')
kolom(s, 53.2, 152, 500, 238, [str(y) for y in TH], seri, [w for *_, w in KEL], max(jml) * 1.18, sumbu=18, jumlah=jml)
lw = 500 / len(KEL)
for i, (n, _, w) in enumerate(KEL):
    x = 53.2 + i * lw + (lw - lebar(n, 8.2, False) - 14) / 2; kotak(s, x, 400, 9, 9, w); teks(s, x + 13, 396, lw, 16, n, 8.2, TEKS2)
panel(s, 583.2, 333.6, 'Kejadian per kabupaten/kota sejak 2016', 'wilayah')
AK = [15, 30, 50]; WK = ['DCEBF8', '9CC3E6', '4F86C6', BIRU]
mh = 313.6 * (BATAS[3] - BATAS[2]) / (BATAS[1] - BATAS[0])
WP = {n: WK[kelas(v, AK)] for n, v in PER_KAB.items()}; nama_kab(Peta(s, 593.2, 147, 313.6, mh, G, BATAS, ('53',), WP), 5)
legenda(s, 593.2, 313.6, 147 + mh + 6, 'Jumlah kejadian', list(zip(WK, nm_kelas(AK))))
TOP = PER_KAB.most_common(3)
tabel(s, 593.2, 147 + mh + 42, 313.6, [('Kabupaten/kota terbanyak', 2.2, 'l'), ('Kejadian', 1, 'c')], [[n, (rb(v), NAVY, True)] for n, v in TOP], 17.5, nomor=True)
n26 = jml[-1]
strip(s, 'Yang perlu diketahui', [('kalender', f'Terbanyak pada {ym}', f'Tercatat {jml[TH.index(ym)]} kejadian pada {ym}; {max(seri, key=lambda x: x[1][TH.index(ym)])[0].lower()} paling banyak dengan {max(v[TH.index(ym)] for _, v in seri)} kejadian.'),
                                  ('peringatan', 'Tahun 2026', f'Tercatat {n26} kejadian sampai {int(AKHIR[8:])} {BULAN_P[int(AKHIR[5:7]) - 1]} 2026, termasuk gempa Flores 15 Agustus.'),
                                  ('data', 'Satu baris per kabupaten/kota', 'Kejadian yang melanda beberapa kabupaten/kota dihitung satu kali di tiap kabupaten/kota.')], y=418)

# ======================================================================= 3. dampak per jenis dan kejadian terbesar
JN = [('BANJIR', 'Banjir', 'banjir'), ('CUACA EKSTREM', 'Cuaca ekstrem', 'cuaca-ekstrem'), ('TANAH LONGSOR', 'Longsor', 'longsor'), ('GEMPABUMI', 'Gempa bumi', 'gempa'), ('ERUPSI GUNUNG API', 'Erupsi gunung api', 'gunungapi'), ('GELOMBANG PASANG DAN ABRASI', 'Gelombang pasang', 'gelombang-abrasi')]
tj = lambda t, j: sum(r['meninggal'] + r['hilang'] for r in SEMUA if r['tanggal'] in t and r['jenis'] == j)
s = K.halaman(0, [('Banjir sejak 2005 menyebabkan', 0), (f' {rb(bj)} orang', 1), (' meninggal dan hilang; Siklon Seroja pada April 2021 menjadi', 0), (' kejadian terbesar', 1)], 'ringkasan', f'{S_B}; Laporan Harian BNPB, 12 November 2026')
panel(s, 43.2, 541.6, 'Dampak per jenis bencana, 2005 sampai 2026', 'data')
JML = lambda f: sum(RIW[j][f] for j, *_ in JN)
tabel(s, 53.2, 145, 521.6, [('Jenis bencana', 1.6, 'l'), ('Kejadian', .85, 'c'), ('Meninggal', .9, 'c'), ('Hilang', .7, 'c'), ('Luka', .7, 'c'), ('Rumah rusak', 1.0, 'c'), ('Rumah terendam', 1.2, 'c')],
      [[sel_ikon(n, i), rb(RIW[j]['n'])] + [rb(RIW[j][f] or None) for f in KF] for j, n, i in JN], 46, ['Jumlah', rb(JML('n'))] + [rb(JML(f)) for f in KF])
catatan(s, 53.2, 470, 521.6, 28, 'Korban dan rumah rusak **gempa Flores** memakai pengkinian **Laporan Harian BNPB, 12 November 2026**.')
panel(s, 595.6, 321.2, 'Meninggal dan hilang 20 jiwa atau lebih', 'ringkasan')
BS = [('banjir', 'Siklon Seroja, 1 sampai 5 April 2021', f'{len({r["kab"] for r in SER})} kabupaten/kota', sj), ('gempa', 'Gempa Flores, 15 Agustus 2026', '7 kabupaten', GMD), ('banjir', 'Banjir 2 Maret 2007', 'Kabupaten Manggarai', tj(('2007-03-02',), 'BANJIR')),
      ('banjir', 'Banjir 2 sampai 3 November 2010', 'Kabupaten Timor Tengah Selatan', tj(('2010-11-02', '2010-11-03'), 'BANJIR')), ('cuaca-ekstrem', 'Cuaca ekstrem 14 Desember 2009', 'Kabupaten Timor Tengah Utara', tj(('2009-12-14',), 'CUACA EKSTREM'))]
for i, (ik, j, k, n) in enumerate(BS):
    y = 147 + i * 69; ikon(s, ik, 605.6, y + 8.8, 41.4, 'E6EAF0', .55); teks(s, 657, y + 8, 190, 20, j, 10.6, INK, True); teks(s, 657, y + 29, 185, 18, k, 9.8, TEKS2)
    teks(s, 838, y + 12, 46, 30, rb(n), 18, NAVY, True, 'r'); teks(s, 888, y + 17.5, 22, 24, 'jiwa', 8.5, TEKS2)
    if i < 4: garis(s, 605.6, y + 64, 906.8, y + 64)

# ======================================================================= 4. musim hujan
AWAL = {}
for n in {n for k, n in G if k == '53'}:
    Z = [z for z in ZOM if re.search(re.escape(n.lower()) + r'(?! (barat|timur|tengah|daya))', z['wilayah'].lower())]; assert Z, n
    AWAL[n] = min(URUT.index(z['awal']) for z in Z)
WA = ['0E3A66', '1B5A93', '4F86C6', '9CC3E6']
s = K.halaman(1, [('Musim hujan mulai pada', 0), (' 11 sampai 31 Desember', 1), (' di', 0), (f' {len(AKHIR_DES)} dari 28 zona', 1), ('; puncaknya pada', 0), (' Januari dan Februari', 1)], 'cuaca-ekstrem', f'BMKG, Prediksi Musim Hujan 2026/2027; {S_B}')
panel(s, 43.2, 430, 'Awal musim hujan paling cepat di tiap kabupaten/kota', 'kalender')
mh = 380 * (BATAS[3] - BATAS[2]) / (BATAS[1] - BATAS[0])
WP = {n: WA[v] for n, v in AWAL.items()}; nama_kab(Peta(s, 68.2, 150, 380, mh, G, BATAS, ('53',), WP), 5.8)
legenda(s, 53.2, 410, 150 + mh + 6, 'Awal musim hujan', list(zip(WA, [NMA[u] for u in URUT])))
catatan(s, 53.2, 150 + mh + 38, 410, 32, 'Kabupaten/kota dengan beberapa zona musim berwarna menurut **zona yang paling cepat** memasuki musim hujan.', 'kalender')
panel(s, 503.2, 413.6, 'Kejadian per bulan, 2005 sampai 2026 (Kejadian)', 'data')
JB = [('BANJIR', 'Banjir', BIRU), ('CUACA EKSTREM', 'Cuaca ekstrem', '9CC3E6'), ('TANAH LONGSOR', 'Longsor', '8F3F07')]; URB_ = [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]
BL = {j: [sum(1 for r in SEMUA if r['jenis'] == j and int(r['tanggal'][5:7]) == b) for b in URB_] for j, _, _ in JB}; JT = [sum(BL[j][i] for j in BL) for i in range(12)]
x = 503.2 + (413.6 - 230) / 2
for _, n, c in JB: kotak(s, x, 147.5, 9, 9, c); teks(s, x + 13, 145, 80, 14, n, 8.6, TEKS2); x += lebar(n, 8.6, False) + 36
kolom(s, 513.2, 165, 393.6, 232, [BULAN[b - 1] for b in URB_], [(n, BL[j]) for j, n, _ in JB], [c for *_, c in JB], max(JT) * 1.12, sumbu=16, jumlah=JT, celah=40)
atas = sum(z['sifat'] == 'AN' for z in ZOM); bawah = sum(z['sifat'] == 'BN' for z in ZOM); djf = sum(JT[5:9])
strip(s, 'Prediksi BMKG dan riwayat kejadian', [('kalender', f'{mundur} zona lebih lambat', 'Awal musim hujan mundur dibandingkan dengan normalnya.'), ('cuaca-ekstrem', f'{28 - atas - bawah} zona normal, {atas} zona di atas normal', 'Sifat hujan selama musim hujan 2026/2027.'),
                                        ('banjir', f'{round(100 * djf / sum(JT))} persen kejadian', 'Terjadi pada Desember sampai Maret sejak 2005.')], y=412)

# ======================================================================= 5. prakiraan dan gunung api
assert TB[3] == 0 and TL[3]   # prakiraan 18 sampai 19 Des: longsor Awas di Ende dan Sikka, banjir tertinggi Siaga
s = K.halaman(1, [(f'Prakiraan {RENTANG}: longsor', 0), (f' Awas di {TL[3]} kecamatan', 1), (f' dan Siaga di {TL[2]} kecamatan; empat gunung api berstatus', 0), (' Waspada', 1)], 'longsor', 'ECMWF IFS dan InaRISK BNPB, 17 Desember 2026; MAGMA Indonesia, PVMBG, 17 Desember 2026')
panel(s, 43.2, 500, 'Prakiraan banjir dan longsor tertinggi per kabupaten', 'wilayah')
WL = {3: '8F3F07', 2: 'E8894A', 1: 'F3C9A0', 0: DARAT}
m = Peta(s, 53.2, 145, 480, 182, G, BATAS, ('53',), {k: WL[max(v['hari'])] for k, v in PK.items()})   # tanpa nama kabupaten: label gunung api sudah mengisi peta, nama ada di tabel
GA = [('Anak Ranakah', -8.62, 120.52), ('Iya', -8.897, 121.645), ('Lewotobi Laki-laki', -8.5389, 122.7682), ('Ili Lewotolok', -8.272, 123.505)]
for (n, la, lo), (fx, fy) in zip(GA, ((.12, .04), (.36, .42), (.44, .04), (.76, .16))):
    w = 21.2 + lebar(n, 9.19) + 8; x, y = m.x + fx * m.w, m.y + fy * m.h; ax, ay = m.X(lo), m.Y(la); garis(s, min(max(ax, x), x + w), y + 21.2 if ay > y else y, ax, ay, TEKS2, .6)
    elips(s, ax - 2.6, ay - 2.6, 5.2, MERAH, garis='FFFFFF', tebal=.7); bulat(s, x, y, w, 21.2, 'FFFFFF', 10.6, garis='C98A4B', tebal=.9, bayang=True); ikon(s, 'gunungapi', x + 2.8, y + 2.8, 15.6, 'C98A4B'); teks(s, x + 21.2, y, w - 24, 21.2, n, 9.19, INK, True)
legenda(s, 53.2, 480, 331, 'Tingkat prakiraan tertinggi', [(DARAT, 'Normal'), ('F3C9A0', 'Waspada'), ('E8894A', 'Siaga'), ('8F3F07', 'Awas')])
SG = sorted([k for k, v in PK.items() if v['b'][2] + v['l'][2] + v['l'][3]], key=lambda k: (-PK[k]['l'][3], -(PK[k]['l'][2] + PK[k]['b'][2]), -PK[k]['mm']))
hr = lambda lv: sel_pil(LEVEL[lv][2], {3: '8F3F07'}.get(lv, LEVEL[lv][0]), {3: 'FFFFFF', 2: 'B84E08', 1: '9A5B1E'}[lv]) if lv else 'Normal'
tabel(s, 53.2, 364, 480, [('Kabupaten', 1.6, 'l'), ('Banjir Siaga', .95, 'c'), ('Longsor Awas', 1.0, 'c'), ('Longsor Siaga', 1.0, 'c'), *[(f'{d} Des', .75, 'c') for d in HR], ('Hujan 3 hari', .9, 'c')],
      [[k, rb(PK[k]['b'][2] or None), (rb(PK[k]['l'][3]), '8F3F07', True) if PK[k]['l'][3] else '–', rb(PK[k]['l'][2] or None)] + [hr(x) for x in PK[k]['hari']] + [f'{rb(round(PK[k]["mm"]))} mm'] for k in SG], 114 / len(SG))
panel(s, 563.2, 353.6, 'Gunung api berstatus Waspada (Level II)', 'gunungapi')
tabel(s, 573.2, 145, 333.6, [('Gunung api', 1.35, 'l'), ('Kabupaten', 1.0, 'c'), ('Larangan beraktivitas', 2.1, 'l')],
      [['Lewotobi Laki-laki', 'Flores Timur', sel_isi('Radius 4 km dari pusat erupsi', 9.4)], ['Ili Lewotolok', 'Lembata', sel_isi('Radius 2 km, serta 3 km di sektor selatan dan tenggara', 9.4)], ['Iya', 'Ende', sel_isi('Radius 2 km dari kawah aktif', 9.4)], ['Anak Ranakah', 'Manggarai', sel_isi('Radius 1 km dari pusat aktivitas', 9.4)]], 46)
bulat(s, 573.2, 360, 333.6, 118, 'FBE7D6', 4); ikon(s, 'banjir-putih', 583.2, 372, 28.5, 'B84E08', .6); teks(s, 620, 370, 280, 32, 'Banjir lahar hujan Lewotobi Laki-laki', 12, 'B84E08', True)
teks(s, 583.2, 408, 313.6, 82, 'PVMBG meminta warga mewaspadai banjir lahar pada sungai yang berhulu di puncak gunung saat hujan lebat, terutama di Dulipali, Padang Pasir, Nobo, Nurabelen, Klatanlo, Hokeng Jaya, Boru, dan Nawakote.', 10.2, INK, False, 'j', 't', True, sp=1.1)

# ======================================================================= 5b. kalender ancaman setahun (Revisi 7: "termasuk yg akan datang")
BLN = [12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
KJ = [('Banjir', ('BANJIR',), 'banjir'), ('Tanah longsor', ('TANAH LONGSOR',), 'longsor'), ('Cuaca ekstrem', ('CUACA EKSTREM',), 'cuaca-ekstrem'), ('Gelombang pasang', ('GELOMBANG PASANG DAN ABRASI',), 'gelombang-abrasi'),
      ('Kekeringan', ('KEKERINGAN',), 'kekeringan'), ('Karhutla', ('KEBAKARAN HUTAN DAN LAHAN',), 'karhutla'), ('Gempa bumi', ('GEMPABUMI',), 'gempa'), ('Erupsi gunung api', ('ERUPSI GUNUNG API',), 'gunungapi')]
KM = {n: [sum(1 for r in SEMUA if r['jenis'] in js and int(r['tanggal'][5:7]) == b) for b in BLN] for n, js, _ in KJ}
basah = sum(KM[n][i] for n in ('Banjir', 'Tanah longsor', 'Cuaca ekstrem') for i in range(4)); semua_basah = sum(sum(KM[n]) for n in ('Banjir', 'Tanah longsor', 'Cuaca ekstrem'))
kering = sum(KM[n][i] for n in ('Kekeringan', 'Karhutla') for i in (7, 8, 9)); semua_kering = sum(sum(KM[n]) for n in ('Kekeringan', 'Karhutla'))
s = K.halaman(1, [('Banjir dan longsor memuncak pada', 0), (' Desember sampai Maret', 1), ('; kekeringan dan karhutla pada', 0), (' Juli sampai September', 1)], 'kalender', f'{S_B}; Laporan Harian BNPB, 22 September dan 9 November 2026; PVMBG, 17 Desember 2026')
panel(s, 43.2, 560, 'Kejadian per bulan menurut jenis, 2005 sampai 2026 (Kejadian)', 'kalender')
X0, Y0, WN, WB, HB = 53.2, 147, 128, 35, 38.5   # pemilik 17 Des: perbesar supaya bawah tidak banyak ruang kosong
bulat(s, X0 + WN, Y0, 12 * WB, 17, NAVY, 3)
for i, b in enumerate(BLN): teks(s, X0 + WN + i * WB, Y0, WB, 17, BULAN[b - 1].upper(), 7.4, 'FFFFFF', True, 'c')
bulat(s, X0 + WN + .8, Y0 + 19, 4 * WB - 1.6, len(KJ) * HB + 2, 'FFFFFF', 3, garis=BIRU, tebal=1.2)
bulat(s, X0 + WN + 7 * WB + .8, Y0 + 19, 3 * WB - 1.6, len(KJ) * HB + 2, 'FFFFFF', 3, garis='E8743B', tebal=1.2)
PAL = ['F3F5F8', 'DCEBF8', '9CC3E6', '4F86C6', NAVY]
for r, (n, _, ik) in enumerate(KJ):
    y = Y0 + 20 + r * HB; mx = max(KM[n]); ikon(s, ik, X0, y + (HB - 25) / 2, 25, 'E6EAF0', .6); teks(s, X0 + 30, y, WN - 32, HB, n, 9.8, INK, True)
    for i, v in enumerate(KM[n]):
        k = 0 if not v else min(4, 1 + int(3.999 * v / mx)); kotak(s, X0 + WN + i * WB + 3, y + 3, WB - 6, HB - 6, PAL[k])
        if v: teks(s, X0 + WN + i * WB, y, WB, HB, rb(v), 9.6, 'FFFFFF' if k >= 3 else INK, k >= 3, 'c')
yl = Y0 + 24 + len(KJ) * HB
pil(s, X0 + WN + 2 * WB, yl + 8, 'Musim hujan', BIRU, 'FFFFFF', sz=7.6); pil(s, X0 + WN + 8.5 * WB, yl + 8, 'Kemarau', 'E8743B', 'FFFFFF', sz=7.6)
teks(s, X0 + WN + 10 * WB - 10, yl, 2 * WB + 10, 16, 'Warna: banyak kejadian', 7.6, TEKS2, al='r')
panel(s, 623.2, 293.6, 'Ancaman berikutnya', 'peringatan')
AN = [('cuaca-ekstrem', 'Desember sampai Maret', f'**{round(100 * basah / semua_basah)} persen** kejadian banjir, longsor, dan cuaca ekstrem terjadi pada empat bulan ini. Gelombang pasang memuncak pada Januari dan Februari.'),
      ('kekeringan', 'Juli sampai September', f'**{round(100 * kering / semua_kering)} persen** kekeringan dan karhutla terjadi pada tiga bulan ini. Kekeringan Sabu Raijua 2026 berdampak pada **95.082 jiwa**.'),
      ('gempa', 'Sepanjang tahun', f'Gempa Flores diikuti **{rb(L9["susulan"])} gempa susulan** sampai 9 November. **Empat gunung api** berstatus Waspada.')]
for i, (ik, j_, k_) in enumerate(AN):
    y = 147 + i * 116; bulat(s, 633.2, y, 273.6, 108, 'FDF1E7' if i == 0 else 'F3F5F8', 4)
    n = baris_teks(k_.replace('**', ''), 253.6, 9); y1 = y + (108 - 34 - n * 12.2) / 2
    ikon(s, ik, 643.2, y1, 26, ORANYE if i == 0 else NAVY, .58); teks(s, 677, y1, 220, 26, j_, 10.8, ORANYE if i == 0 else INK, True)
    teks(s, 643.2, y1 + 32, 253.6, n * 12.2 + 4, kaya(k_, '3A4656'), 9, al='j', an='t', bungkus=True, sp=1.06)

# ======================================================================= 5c. kejadian bencana 2026 (pemilik 17 Des 2026: judul langsung "kejadian bencana", tanpa "selain gempa Flores")
R26 = [r for r in SEMUA if r['tanggal'] >= '2026']; FL = [r for r in R26 if r['tanggal'] == '2026-08-15' and r['jenis'] == 'GEMPABUMI']; LAIN = [r for r in R26 if r not in FL]
JN26 = [('BANJIR', 'Banjir', 'banjir'), ('TANAH LONGSOR', 'Tanah longsor', 'longsor'), ('GEMPABUMI', 'Gempa bumi', 'gempa'), ('KEBAKARAN HUTAN DAN LAHAN', 'Karhutla', 'karhutla'), ('CUACA EKSTREM', 'Cuaca ekstrem', 'cuaca-ekstrem'), ('GELOMBANG PASANG DAN ABRASI', 'Gelombang pasang', 'gelombang-abrasi')]
assert {r['jenis'] for r in LAIN} <= {j for j, *_ in JN26}
FLV = {'meninggal': GMD, 'rumah_rusak': RT}   # gempa Flores = satu kejadian, angka Laporan Harian BNPB 12 Nov
h26 = lambda j, f=None: sum((r[f] if f else 1) for r in LAIN if r['jenis'] == j) + ((FLV.get(f, 0) if f else 1) if j == 'GEMPABUMI' else 0)
N26, MD26, RR26 = len(LAIN) + 1, sum(r['meninggal'] for r in LAIN) + GMD, sum(r['rumah_rusak'] for r in LAIN) + RT
s = K.halaman(2, [('NTT mencatat', 0), (f' {N26} kejadian bencana', 1), (' pada 2026; gempa Flores menyebabkan', 0), (f' {GMD} orang meninggal', 1)], 'data',
              f'{S_B}; Laporan Harian BNPB, 1 Januari sampai 30 Oktober 2026')
panel(s, 43.2, 340, f'Kejadian bencana 2026 (sampai {int(AKHIR[8:])} {BULAN_P[int(AKHIR[5:7]) - 1]})', 'data')
tabel(s, 53.2, 145, 320, [('Jenis', 1.75, 'l'), ('Kejadian', .85, 'c'), ('Meninggal', .9, 'c'), ('Rumah rusak', 1.0, 'c')],
      [[sel_ikon(n, i), rb(h26(j)), rb(h26(j, 'meninggal') or None), rb(h26(j, 'rumah_rusak') or None)] for j, n, i in JN26], 42,
      ['Jumlah', rb(N26), rb(MD26), rb(RR26)])
catatan(s, 53.2, 444, 320, 48, '**Gempa Flores** memakai angka Laporan Harian BNPB 12 November. **Kekeringan Sabu Raijua** belum masuk Data Bencana Indonesia; Laporan Harian BNPB mencatatnya sejak 6 Juli 2026.')
panel(s, 413.2, 503.6, 'Kejadian dengan dampak terbesar', 'peringatan')
JNI = {'Kekeringan': 'kekeringan', 'Banjir': 'banjir', 'Gempa bumi': 'gempa', 'Tanah longsor': 'longsor'}
tg = lambda d: f'{int(d[8:])} {BULAN[int(d[5:7]) - 1]}'
tabel(s, 423.2, 145, 483.6, [('Tanggal', .7, 'c'), ('Jenis', 1.15, 'l'), ('Kabupaten', 1.25, 'l'), ('Dampak', 2.2, 'l')],
      [[tg(d), sel_ikon(j, JNI[j]), k, sel_isi(x, 9)] for d, j, k, x in [('2026-08-15', 'Gempa bumi', 'Tujuh kabupaten di Flores', f'{GMD} orang meninggal, {rb(RT)} rumah rusak')] + LH['kejadian_lain']], 36)

# ======================================================================= 6. gempa Flores (Revisi 7: pengkinian Laporan Harian BNPB 9 dan 12 Nov 2026)
s = K.halaman(2, [('Gempa Flores 15 Agustus menyebabkan', 0), (f' {GMD} orang meninggal', 1), ('; status transisi tiga kabupaten berakhir', 0), (' 26 sampai 27 Desember', 1)], 'gempa',
              'Laporan Harian BNPB, 9 dan 12 November 2026; Tim Pendampingan BNPB, 16 Desember 2026; BMKG, 15 Agustus 2026')
ubin(s, [(rb(GMD), 'Orang meninggal dunia', *MM, 'hati-putih'), (rb(PGT), 'Mengungsi per 16 Desember', *OO, 'pengungsi-FFFFFF'), (rb(RT), 'Rumah rusak per 12 November', *OO, 'rumah-putih'),
         (f'Rp{koma(R3P / 1e12)} triliun', 'Kebutuhan pemulihan (R3P)', *BB, 'infrastruktur-FFFFFF'), ('26-27 Des', 'Akhir transisi di tiga kabupaten', *BB, 'kalender-FFFFFF')], per=5)
panel(s, 43.2, 500, 'Orang meninggal per kabupaten', 'wilayah', y=152); AB = [5, 20, 50]; WM = ['F9D7DA', 'E88A95', 'C8102E', '7E0A1D']
m = Peta(s, 53.2, 195, 480, 252, G, (119.4, 123.4, -9.65, -7.95), ('53',), {n: WM[kelas(v, AB)] for n, v, *_ in GK})
PS = {'Manggarai Barat': (.02, .80), 'Manggarai': (.10, .07), 'Manggarai Timur': (.285, .22), 'Ngada': (.40, .07), 'Nagekeo': (.53, .18), 'Ende': (.50, .80), 'Sikka': (.74, .07)}
m.label([(n, rb(v), {0: 'E88A95'}.get(kelas(v, AB), WM[kelas(v, AB)]), 'hati-putih', *PS[n]) for n, v, *_ in GK])
legenda(s, 53.2, 480, 464, 'Orang meninggal', list(zip([DARAT] + WM, ['tidak ada korban'] + nm_kelas(AB))))
panel(s, 560, 356.8, 'Dampak dan status per kabupaten', 'data', y=152)
GKU = sorted(GK, key=lambda x: (-x[1], -PG16.get(x[0], 0)))
def sel_tr(n):
    """Akhir status transisi: merah tebal bila berakhir dalam sepekan sesudah rapat (26 dan 27 Des), tahun ditulis hanya untuk 2027."""
    if n not in TR16: return '–'
    t = TR16[n]; dekat = t in ('26 Des 2026', '27 Des 2026')
    return (t.replace(' 2026', ''), MERAH if dekat else INK, dekat)
tabel(s, 570, 196, 336.8, [('Kabupaten', 1.42, 'l'), ('Meninggal', .85, 'c'), ('Pengungsi', .85, 'c'), ('R3P', .62, 'c'), ('Transisi sampai', 1.1, 'c')],
      [[n, rb(a), rb(PG16[n]) if n in PG16 else '–', koma(c / 1e12), sel_tr(n)] for n, a, b, c in GKU],
      33, ['Jumlah', rb(GMD), rb(PGT), koma(R3P / 1e12), ''], nomor=True)
catatan(s, 570, 472, 336.8, 30, 'R3P dalam **Rp triliun**. Meninggal dan R3P per **9 November**; pengungsi dan status per **16 Desember**. Ende tidak melaporkan pengungsi dan status.', 'gempa')

# ======================================================================= 7. rumah rusak dan huntara
# Revisi 9: progres huntara per 16 Desember dari Tim Pendampingan BNPB (HT di bagian data) menggantikan data media berbeda tanggal.
s = K.halaman(2, [('Gempa Flores merusak', 0), (f' {rb(RT)} rumah', 1), ('; per 16 Desember,', 0), (f' {rb(HTS)} dari {rb(HTT)} huntara', 1), (' selesai di tujuh kabupaten', 0)], 'rumah',
              'Laporan Harian BNPB, 12 November 2026; Tim Pendampingan BNPB di tujuh kabupaten, 16 Desember 2026')
# Revisi 10 (pemilik 17 Des 2026: "agar ada card2 persegi"): deretan kartu angka seperti slide dampak gempa
ubin(s, [(rb(RT), 'Rumah rusak di tujuh kabupaten', *OO, 'rumah-putih'), (rb(RB), 'Rumah rusak berat', *MM, 'peringatan-FFFFFF'),
         (rb(HTT), 'Target huntara per 16 Desember', *BB, 'tenda-putih'), (rb(HTS), 'Huntara selesai per 16 Desember', *HH, 'cek-putih'),
         (f'{100 * HTS / HTT:.1f}%'.replace('.', ','), 'Huntara selesai dari target', *HH, 'kalender-FFFFFF')], per=5)
panel(s, 43.2, 340, 'Rumah rusak dan bantuannya (Unit)', 'rumah', y=152)
BANT = ['huntara atau dana tunggu hunian', f'Rp30 juta per rumah, sekitar Rp{koma(A_RS)} miliar', f'Rp15 juta per rumah, sekitar Rp{koma(A_RR)} miliar']
for i, (n, v, c) in enumerate((('Rusak berat', RB, MERAH), ('Rusak sedang', RS, 'E88B4B'), ('Rusak ringan', RR, 'F0CFA0'))):
    y = 198 + i * 52; teks(s, 53.2, y, 84, 34, n, 10.6, INK, True); kotak(s, 140, y + 7, 150 * v / RR, 22, c); teks(s, 140 + 150 * v / RR + 7, y, 64, 36, rb(v), 12.5, NAVY, True)
    teks(s, 140, y + 33, 230, 18, BANT[i], 8.8, TEKS2)
garis(s, 140, 194, 140, 354, GARIS, .75)
bulat(s, 53.2, 360, 320, 24, NAVY, 3); teks(s, 63.2, 360, 90, 24, 'Jumlah', 10, 'FFFFFF', True); teks(s, 140, 360, 230, 24, f'{rb(RT)} rumah di tujuh kabupaten', 10, 'FFFFFF', True)
catatan(s, 53.2, 394, 320, 48, 'Data awal mencatat **102.384 unit** sebelum tim verifikasi memeriksa setiap rumah pada **Oktober 2026**.', 'cek-putih')
catatan(s, 53.2, 448, 320, 48, 'Warga rumah rusak berat menempati **huntara 4 x 6 meter** atau menerima **dana tunggu hunian Rp600 ribu** per bulan selama tiga bulan.', 'rumah')
panel(s, 403.2, 513.6, 'Progres hunian sementara per kabupaten, 16 Desember (Unit)', 'data', y=152)
pr = lambda a, t: f'{100 * a / t:.1f}%'.replace('.', ',')
tabel(s, 413.2, 196, 493.6, [('Kabupaten', 1.3, 'l'), ('Target', .7, 'c'), ('Selesai', .72, 'c'), ('Di atas 50%', .95, 'c'), ('Di bawah 50%', .98, 'c'), ('Belum dibangun', 1.08, 'c'), ('Persen', .72, 'c')],
      [[n, rb(t), (rb(a), NAVY, True), rb(l) if l else '–', rb(k) if k else '–', rb(t - a - l - k) if t - a - l - k else '–', (pr(a, t), NAVY, True)]
       for n, t, a, l, k in HT], 29, nomor=True,
      total=['Jumlah', rb(HTT), rb(HTS), rb(sum(x[3] for x in HT)), rb(sum(x[4] for x in HT)), rb(HTT - HTS - sum(x[3] + x[4] for x in HT)), pr(HTS, HTT)])
catatan(s, 413.2, 450, 493.6, 44, 'Persen berarti persen selesai dari target. Belum dibangun berarti **penyiapan lahan dan material**. Target Manggarai Timur mencakup **SK tahap 1 dan 2**; target Sikka masih **tahap 1**.', 'kalender')

# ======================================================================= 8. logistik Posduklognas (Revisi 5, pemilik 17 Des 2026: "Masukin paparan ntt ... Pervarui data")
# Laporan WA Pos Pendukung Logistik Nasional Gudang BNPB Jatiasih per 16 Desember 2026 (data/logistik-161226/laporan-wa.txt).
# Poslog Maumere 31.605 kg dari teks WA; infografis menulis 11.605 kg, tetapi hanya 31.605 yang cocok dengan jumlah truk 189.571 kg dan tujuan Maumere 672.256 kg.
MODA = [('Pesawat TNI AU', 'Donasi', '47 sortie', 425528, 244872, 0), ('Pesawat kargo komersial', 'DSP', '71 sortie', 705000, 360000, 0),
        ('Kapal TNI AL', 'Donasi', '3 trip, 2 kapal', 258303, 35779, 0), ('Truk', 'Donasi', '26 truk', 15307, 31605, 142659)]
TRUK = [('Manggarai Barat', 2, 16417), ('Manggarai', 5, 33304), ('Manggarai Timur', 3, 29824), ('Ngada', 1, 8392), ('Nagekeo', 2, 20174), ('Ende', 2, 16891), ('Sikka', 2, 17657)]
MASUK, DONASI, DSP, SISA = 2220042, 1155042, 1065000, 989
assert MASUK == DONASI + DSP and sum(n for *_, n in TRUK) == MODA[3][5]
mj = [a + b + c for *_, a, b, c in MODA]; KELUAR = sum(mj); assert mj == [670400, 1065000, 294082, 189571] and KELUAR == 2219053 and MASUK - KELUAR == SISA
LB, MU = sum(m[3] for m in MODA), sum(m[4] for m in MODA); assert (LB, MU) == (1404138, 672256)
ton = lambda kg: rb(round(kg / 1000))
s = K.halaman(2, [('Gudang BNPB Jatiasih menyalurkan', 0), (f' {ton(KELUAR)} dari {ton(MASUK)} ton', 1), (' bantuan ke NTT sejak 15 Agustus; sisa di gudang', 0), (f' {rb(SISA)} kg', 1)], 'tanggap-darurat',
              'Pos Pendukung Logistik Nasional, Gudang Logistik dan Peralatan BNPB Jatiasih, 16 Desember 2026')
ubin(s, [(f'{ton(MASUK)} ton', 'Bantuan masuk dari 208 donatur dan DSP', *BB, 'data'), (f'{ton(KELUAR)} ton', 'Bantuan tersalurkan ke NTT', *HH, 'tanggap-darurat'),
         (f'{100 * KELUAR / MASUK:.2f}%'.replace('.', ','), 'Bantuan tersalurkan dari total masuk', *HH, 'cek-putih'), (f'{rb(SISA)} kg', 'Sisa di gudang Jatiasih per 16 Desember', *OO, 'rumah')], per=4)
panel(s, 43.2, 480, 'Penyaluran per moda angkutan (Ton)', 'tanggap-darurat', y=152)
tabel(s, 53.2, 196, 460, [('Moda angkutan', 1.55, 'l'), ('Asal bantuan', .85, 'c'), ('Angkutan', 1.05, 'c'), ('Labuan Bajo', .85, 'c'), ('Maumere', .8, 'c'), ('Kabupaten', .8, 'c'), ('Jumlah', .75, 'c')],
      [[n, a, k, ton(lb) if lb else '–', ton(mu) if mu else '–', ton(kb) if kb else '–', (ton(lb + mu + kb), NAVY, True)] for n, a, k, lb, mu, kb in MODA], 30,
      ['Jumlah', '', '', ton(LB), ton(MU), ton(MODA[3][5]), ton(KELUAR)])
bulat(s, 53.2, 368, 460, 98, 'F3F5F8', 4); ikon(s, 'rumah', 63.2, 404, 26, NAVY, .58)
teks(s, 97, 384, 406, 18, f'Sisa {rb(SISA)} kg di gudang Jatiasih', 10.6, INK, True, an='t')
teks(s, 97, 403, 406, 50, kaya('Barang sisa terdiri atas **1 tenda 5 x 10 meter** dari KemenPPPA serta **selimut, sarung, makanan, obat, dan perlengkapan bayi** dari BPBD Kabupaten Magelang. '
     f'Bantuan masuk terdiri atas **donasi {ton(DONASI)} ton** dari kementerian, BUMN, dunia usaha, PMI, dan Baznas serta **dana siap pakai (DSP) {ton(DSP)} ton**.', '3A4656'), 9, al='j', an='t', bungkus=True, sp=1.06)
panel(s, 553.2, 363.6, 'Penyaluran per tujuan (Ton)', 'wilayah', y=152)
TUJ = [('Labuan Bajo', LB, '75 sortie, 2 trip kapal, 5 truk'), ('Maumere', MU, '43 sortie, 1 trip kapal, 4 truk')] + [(n, kg, f'{t} truk') for n, t, kg in TRUK]
tabel(s, 563.2, 196, 343.6, [('Tujuan', 1.25, 'l'), ('Berat', 1.25, 'l'), ('Angkutan', 1.5, 'c')], [[n, sel_batang(round(kg / 1000), round(LB / 1000), lw=34), k] for n, kg, k in TUJ], 25.5,
      ['Jumlah', ton(KELUAR), ''], nomor=True)

# ======================================================================= 8b. rencana bantuan peralatan dan logistik BPBD 2026 (Revisi 9, pemilik 17 Des 2026: "Logpal")
# Laporan rencana distribusi bantuan logistik dan peralatan TA 2026 untuk BPBD se-NTT (data/logpal_bpbd_2026.json, diurai dari data/tim-pendampingan-161226/laporan-wa.txt).
# Lembata (mobil tangki air) dan Rote Ndao (truk serbaguna) tanpa jumlah di laporan: dihitung satu unit, sama dengan penerima lain.
LP = J('logpal_bpbd_2026.json')['penerima']; assert len(LP) == 23
BRG = ['Selimut', 'Matras', 'Kasur Lipat', 'Terpal', 'Makanan Siap Saji', 'Family Kit']
NM_P = {'Mobil Tangki Air': 'mobil tangki air', 'Perahu dan Mesin': 'perahu dan mesin', 'Mobil Truk Serbaguna': 'truk serbaguna', 'Truk Serbaguna': 'truk serbaguna',
        'Mobil Dapur Umum Lapangan': 'mobil dapur umum lapangan', 'Mobil Pick Up': 'mobil pick up', 'Mobil Rescue': 'mobil rescue'}
JUM = Counter(); ALAT = {}
for q in LP:
    al = []
    for n, v, _ in q['barang']:
        v = v or 1; JUM[n] += v
        if n in NM_P: al.append(NM_P[n])
        elif n == 'Tenda Pengungsi': al.append(f'{v} set tenda pengungsi')
        elif n == 'Tenda Keluarga': al.append(f'{v} set tenda keluarga')
        elif n == 'Lampu Solar Cell': al.append(f'{v} lampu tenaga surya')
        else: assert n in BRG, n
    ALAT[q['penerima']] = ', '.join(al)[:1].upper() + ', '.join(al)[1:]
KEND = sum(JUM[n] for n in NM_P if n != 'Perahu dan Mesin'); assert (KEND, JUM['Perahu dan Mesin']) == (15, 3)
PAKET = defaultdict(list)
for q in LP: PAKET[tuple(dict((n, v) for n, v, _ in q['barang'])[b] for b in BRG)].append(q['penerima'])
assert len(PAKET) == 3 and len(PAKET[(120, 120, 45, 80, 100, 60)]) == 19
s = K.halaman(2, [('BNPB merencanakan', 0), (f' {KEND} kendaraan dan {JUM["Perahu dan Mesin"]} perahu', 1), (' serta logistik 2026 untuk BPBD Provinsi NTT dan', 0), (' 22 kabupaten/kota', 1)], 'tanggap-darurat',
              'Kedeputian Bidang Logistik dan Peralatan BNPB, 17 Desember 2026')
ubin(s, [(f'{KEND} unit', 'Kendaraan untuk 15 BPBD', *BB, 'tanggap-darurat'), (f'{JUM["Perahu dan Mesin"]} set', 'Perahu dan mesin', *BB, 'banjir'),
         (f'{JUM["Tenda Pengungsi"] + JUM["Tenda Keluarga"]} set', 'Tenda pengungsi dan keluarga', *HH, 'tenda-putih'), (f'{JUM["Lampu Solar Cell"]} unit', 'Lampu tenaga surya', *HH, 'luas'),
         (f'{rb(JUM["Makanan Siap Saji"])} paket', 'Makanan siap saji', *OO, 'data')], per=5)
panel(s, 43.2, 580, 'Peralatan per penerima', 'tanggap-darurat', y=152)
URUT_P = ['Provinsi NTT'] + sorted(n for n in ALAT if n != 'Provinsi NTT')
for k, bag in enumerate((URUT_P[:12], URUT_P[12:])):
    tabel(s, 53.2 + k * 285, 196, 275, [('Penerima', 1.05, 'l'), ('Peralatan', 1.75, 'l')],
          [[(n, INK, True), sel_isi(ALAT[n], 8.2) if ALAT[n] else '–'] for n in bag], 23.5)
panel(s, 633.2, 283.6, 'Barang per penerima', 'data', y=152)
PP, P19, P3 = (next(k for k, v in PAKET.items() if f(v)) for f in (lambda v: v == ['Provinsi NTT'], lambda v: len(v) == 19, lambda v: len(v) == 3))
assert sorted(PAKET[P3]) == ['Manggarai Timur', 'Sumba Timur', 'Timor Tengah Selatan']
tabel(s, 643.2, 196, 263.6, [('Barang', 1.4, 'l'), ('Provinsi', .8, 'c'), ('19 daerah', .8, 'c'), ('3 daerah', .78, 'c'), ('Jumlah', .82, 'c')],
      [[b.replace('Kasur Lipat', 'Kasur lipat').replace('Makanan Siap Saji', 'Makanan siap saji').replace('Family Kit', 'Family kit'), rb(PP[i]), rb(P19[i]), rb(P3[i]), (rb(JUM[b]), NAVY, True)]
       for i, b in enumerate(BRG)], 30)
catatan(s, 643.2, 412, 263.6, 40, 'Tiga daerah: **Manggarai Timur, Sumba Timur, dan Timor Tengah Selatan**. Sembilan belas daerah: kabupaten/kota lainnya.', 'wilayah')
catatan(s, 643.2, 458, 263.6, 36, '**Sikka dan Ende** hanya menerima barang, tanpa peralatan.', 'data')

s = K.halaman(3, [('Enam', 0), (' langkah penanganan', 1), (' untuk', 0), (' musim hujan', 1), (', pemulihan gempa, dan', 0), (' kemarau 2027', 1)], 'peringatan',
              'BMKG; ECMWF dan InaRISK BNPB; PVMBG; Laporan Harian BNPB, 12 November 2026; Tim Pendampingan BNPB, 16 Desember 2026')
panel(s, 43.2, 873.6, 'Rapat Koordinasi Provinsi Nusa Tenggara Timur di Lanud El Tari, Jumat, 18 Desember 2026, pukul 08.00 WITA', 'peringatan')
K_ = [('', 34), ('Pokok bahasan', 140), ('Keadaan terkini', 232), ('Langkah penanganan', 246), ('Penanggung jawab', 146), ('Batas waktu', 75.6)]
bulat(s, 43.2, 145, 873.6, 18, NAVY, 3); x = 43.2
for n, w in K_: teks(s, x, 145, w, 18, n.upper(), 7.6, 'FFFFFF', True, 'c', spc=60); x += w
h = (500 - 167 - 3 * (len(KEP) - 1)) / len(KEP)
for i, (ik, a, kd, lg, pj, bt) in enumerate(KEP):
    y = 167 + i * (h + 3); utama = i == 0
    bulat(s, 43.2, y, 873.6, h, 'FDF1E7' if utama else 'F3F5F8', 4); bulat(s, 43.2, y, 34, h, ORANYE if utama else NAVY, 4)
    teks(s, 43.2, y, 34, h, str(i + 1), 16, 'FFFFFF', True, 'c'); x = 77.2
    ikon(s, ik, x + 6, y + h / 2 - 11, 22, 'E6EAF0', .6); teks(s, x + 34, y, 102, h, a, 10, INK, True, bungkus=True)
    x += 140
    for isi, w in ((kd, 232), (lg, 246)):
        n = baris_teks(isi.replace('**', ''), w - 16, 8.8); teks(s, x + 8, y, w - 16, h, kaya(isi, '3A4656'), 8.8, al='j' if n >= 3 else 'l', bungkus=True, sp=1.05); x += w
    P = pj.split('|'); ph = 15; y0 = y + h / 2 - (len(P) * (ph + 3) - 3) / 2
    for k, q in enumerate(P): pil(s, x + 73, y0 + k * (ph + 3) + ph / 2, q, NAVY, 'FFFFFF', sz=7.4, h=ph)
    x += 146; pil(s, x + 37.8, y + h / 2, bt, *OO, sz=7.6)

print(dict(n16=len(R16), akhir=AKHIR, per_tahun=dict(zip(TH, jml)), banjir=bj, TB=TB, TL=TL, awal={n: URUT[v] for n, v in sorted(AWAL.items())}, top=TOP))
K.simpan(sys.argv[1], 'Rapat Koordinasi Penanganan Bencana Provinsi Nusa Tenggara Timur, 18 Desember 2026', 'BNPB, Nusa Tenggara Timur', '--tanpa-pdf' not in sys.argv)
