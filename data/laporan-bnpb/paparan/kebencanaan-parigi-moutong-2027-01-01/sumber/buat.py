"""Paparan Kebencanaan Kabupaten Parigi Moutong, bahan Rapat Koordinasi di Palu. Pakai: python buat.py "../Revisi 2"
Mesin: alat.py paparan Papua 161226 (sama dengan paparan NTT 181226). Semua hitungan riwayat berasal dari data/*.json.
"""
import datetime as dt, json, os, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

SINI = Path(__file__).resolve().parent
sys.path.insert(0, str(SINI.parents[1] / 'bencana-sosial-papua-2026-12-16' / 'sumber'))
from alat import *
from pptx import Presentation

J = lambda n: json.loads((SINI / 'data' / n).read_text(encoding='utf-8')); i0 = lambda v: int(float(v or 0))
MM, OO, BB, HH = ('F8DDE0', MERAH), ('FBE7D6', 'B84E08'), ('EEF3F9', NAVY), ('DCEBF8', BIRU)
NAMA = 'Paparan Kebencanaan Parigi Moutong 020127'
KREDIT = 'Foto ilustrasi: banjir Aceh Tenggara, BNPB, 29 November 2025'
kaya = lambda t, w='3A4656', k=INK: [(x, k if i % 2 else w, bool(i % 2)) for i, x in enumerate(t.split('**')) if x]


def catatan(s, x, y, w, h, isi, ik='data'):
    bulat(s, x, y, w, h, 'F3F5F8', 4); ikon(s, ik, x + 8, y + (h - 20) / 2, 20, NAVY, .58)
    n = baris_teks(isi.replace('**', ''), w - 48, 8.6)
    teks(s, x + 36, y + 4, w - 44, h - 8, kaya(isi), 8.6, al='j' if n >= 3 else 'l', bungkus=True, sp=1.04)


def label_status(m, L, h=21.2):
    """Label peta: nama di pil putih, status di pil warna di dalamnya, tanpa ikon. L: [(nama, status, isi, teks, fx, fy)]"""
    s = m.s
    for n, st, isi, tg, fx, fy in L:
        a, b = lebar(n, 9.19), lebar(st, 8) + 14; w = a + b + 19; x, y = min(m.x + fx * m.w, m.x + m.w - w - 4), m.y + fy * m.h
        lo, la = m.pusat(n); ax, ay = m.X(lo), m.Y(la); tx = x if ax < x else (x + w if ax > x + w else ax); ty = y + h / 2 if tx != ax else (y if ay < y else y + h)
        garis(s, tx, ty, ax, ay, TEKS2, .6); elips(s, ax - 2.2, ay - 2.2, 4.4, 'FFFFFF', garis=NAVY, tebal=.9)
        bulat(s, x, y, w, h, 'FFFFFF', h / 2, garis='9AA5B4', tebal=.9, bayang=True); teks(s, x + 10, y, a + 4, h, n, 9.19, INK, True); pil(s, x + w - 4 - b / 2, y + h / 2, st, isi, tg, w=b)


# ======================================================================= data
WITA = dt.timezone(dt.timedelta(hours=8)); D = J('dibi_sulteng.json')
KEJ = [dict(r, t=dt.datetime.fromtimestamp(r['dt'] / 1000, WITA).date().isoformat(), n=i0(r['kejadian'])) for r in D['kab'] if r['is_bencana']]
BJ = ('Banjir', 'Banjir Bandang', 'Banjir Rob')
KEL = [('Banjir', BJ, BIRU), ('Kekeringan dan karhutla', ('Kekeringan', 'Kebakaran Hutan dan Lahan', 'Kebakaran Lahan'), 'E8743B'),
       ('Cuaca ekstrem', ('Cuaca Ekstrem', 'Puting Beliung', 'Angin Kencang'), '9CC3E6'), ('Tanah longsor', ('Tanah Longsor',), '8A5A2B'),
       ('Lainnya', ('Gempabumi', 'Gempa Bumi dan Tsunami', 'Gelombang Pasang / Abrasi', 'Lainnya', 'Kecelakaan Industri'), '9AA5B4')]
assert {j for _, js, _ in KEL for j in js} == {r['jenis_bencana'] for r in KEJ}
TOT = sum(r['n'] for r in KEJ); NB = sum(r['n'] for r in KEJ if r['jenis_bencana'] in BJ)
TH = list(range(2017, 2027)); hit = lambda js, y: sum(r['n'] for r in KEJ if r['jenis_bencana'] in js and r['t'][:4] == str(y))
SERI = [(n, [hit(js, y) for y in TH]) for n, js, _ in KEL]; JML = [sum(v[i] for _, v in SERI) for i in range(len(TH))]
BT = dict(zip(TH, SERI[0][1])); BLN = [sum(r['n'] for r in KEJ if r['jenis_bencana'] in BJ and int(r['t'][5:7]) == m) for m in range(1, 13)]
P = defaultdict(lambda: [0, 0])
for r in D['prov']: P[r['kabupaten']][0] += i0(r['kejadian']); P[r['kabupaten']][1] += i0(r['kejadian']) * (r['jenis_bencana'] in BJ)
TOP = sorted(P.items(), key=lambda x: -x[1][0])
assert (TOT, NB) == (209, 144) and TOP[0] == ('Parigi Moutong', [TOT, NB]) and sum(BLN) == NB and max(P.values(), key=lambda v: v[1])[1] == NB
mg = sum(BLN[4:9]); pers = round(100 * mg / NB)
BK = sorted([(i0(r['meninggal']) + i0(r['hilang']), r['t']) for r in KEJ if r['jenis_bencana'] in BJ and r['t'] < '2026-12-31'], reverse=True); assert BK[0] == (11, '2022-07-29')

MD, HL = 4, 14   # ralat Kantor SAR Palu dan BPBD, 1 Januari 2027 malam (sebelumnya 5 dan 12)
JB, RM = 9, 14   # BPBD Parigi Moutong, 1 Januari 2027 malam: sekitar 9 jembatan (8 Pebounang, 1 Bobalo), sekitar 14 rumah di Dusun IV Pebounang
LOG = [('Mobil tangki air', 1, 'unit'), ('Terpal', 60, 'lembar'), ('Selimut', 80, 'lembar'), ('Matras', 90, 'lembar'), ('Kasur lipat', 30, 'lembar'), ('Makanan siap saji', 80, 'paket'), ('Family kit', 30, 'paket')]
L = {n: v for n, v, _ in LOG}; KK, JW = 32, 110

foto = Image.open(SINI / 'data' / 'foto-sampul.jpg')
K = Deck(NAMA, ['Paparan Kebencanaan', 'Parigi Moutong'], 'Paparan Kebencanaan Parigi Moutong', ['Situasi Banjir Bandang', 'Riwayat Bencana', 'Prakiraan Cuaca', 'Bantuan dan Langkah Penanganan'], [2, 3, 1, 2],
         foto, foto.crop((250, 0, 570, foto.size[1])), 'KREDIT-FOTO', rekat=('31 Desember', '1 Januari', 'Parigi Moutong', 'Sulawesi Tengah', '2 Januari', '3 Januari'), skala=.86, pembatas=False)
K.ikon_judul = False
S_D = 'Data Informasi Bencana Indonesia (DIBI) BNPB, 2 Januari 2027'

# ======================================================================= 3. situasi
s = K.halaman(0, [('Banjir bandang 31 Desember 2026 menyebabkan', 0), (f' {MD} orang meninggal', 1), (' dan', 0), (f' {HL} orang hilang', 1), (' di Parigi Moutong', 0)], 'banjir',
              'Kantor SAR Palu, 1 Januari 2027; BNPB, 1 Januari 2027; BPBD Kabupaten Parigi Moutong')
ubin(s, [(f'{MD} orang', 'Meninggal', *MM, 'hati-putih'), (f'{HL} orang', 'Hilang, tim SAR masih mencari', *MM, 'orang-putih'), (f'{KK} KK, {JW} jiwa', 'Warga terdampak', *BB, 'jiwa'),
         (f'{JB} unit', 'Jembatan putus', *OO, 'jembatan-putih'), ('1 desa', 'Terisolir: Desa Pebounang', *OO, 'jalan-putih')], per=5)
panel(s, 43.2, 541.6, 'Desa terdampak di Kecamatan Palasa dan Tomini', 'wilayah', y=152)
G = {}
for f in J('desa_parimo.json'):
    g = f['g']; G[(f['kec'] if f['kec'] in ('Palasa', 'Tomini') else 'luar', f['desa'])] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
KENA = ('Pebounang', 'Bobalo', 'Ogoansam', 'Biga')
W_ = {n: 'C9D6E4' for k, n in G if k != 'luar'}; W_.update({n: ORANYE for n in KENA})
m = Peta(s, 53.2, 196, 521.6, 268, G, (120.17, 120.67, .395, .695), ('Palasa', 'Tomini'), W_, garis_prov=True)
for n, cx, cy in (('Kecamatan Palasa', 283, 296), ('Kecamatan Tomini', 459, 292)):   # pil navy = kecamatan, pil putih = desa
    w = lebar(n, 9.19) + 22; bulat(s, cx - w / 2, cy - 10.6, w, 21.2, NAVY, 10.6, garis='FFFFFF', tebal=1.1, bayang=True); teks(s, cx - w / 2, cy - 10.6, w, 21.2, n, 9.19, 'FFFFFF', True, 'c')
label_status(m, [('Pebounang', 'Terisolir', MERAH, 'FFFFFF', .02, .30)]); m.label([('Bobalo', '', ORANYE, 'banjir', .10, .88), ('Ogoansam', '', ORANYE, 'banjir', .40, .88), ('Biga', '', ORANYE, 'banjir', .80, .88)])
LG = [(ORANYE, 'Desa terdampak'), ('C9D6E4', 'Desa lain')]; lg = [lebar(n, 9, False) + 16 for _, n in LG]; x = 53.2 + (521.6 - sum(lg) - 26) / 2
for (w, n), q in zip(LG, lg): kotak(s, x, 477, 10, 10, w); teks(s, x + 15, 474, q, 16, n, 9, TEKS2); x += q + 26
panel(s, 595.6, 321.2, 'Keadaan per 1 Januari 2027 malam', 'ringkasan', y=152)
B = [('kalender', 'Waktu kejadian', 'Kamis, 31 Desember 2026, sekitar **pukul 14.20 WITA**, setelah hujan berintensitas tinggi.'),
     ('banjir', 'Genangan', 'Banjir **sudah surut**, tetapi arus sungai masih deras. Desa Pebounang masih terisolir.'),
     ('jiwa', 'Warga terdampak', 'Palasa **22 KK, 76 jiwa**; Tomini **10 KK, 34 jiwa**.'),
     ('pengungsi', 'Pengungsi', 'Sekitar **12 KK** dari Dusun IV Desa Pebounang mengungsi ke rumah kerabat.'),
     ('tanggap-darurat', 'Status', 'Tanggap darurat berlaku **1–14 Januari 2027** selama 14 hari.')]
for i, (ik, j, k) in enumerate(B):
    y = 194 + i * 61.4; bulat(s, 595.6, y, 321.2, 57.4, 'F3F5F8', 4); ikon(s, ik, 604, y + 15, 27, NAVY, .58); n = baris_teks(k.replace('**', ''), 268, 9)
    y1 = y + (57.4 - 14 - n * 12) / 2; teks(s, 640, y1, 268, 14, j, 10.2, INK, True); teks(s, 640, y1 + 14, 268, n * 12 + 2, kaya(k), 9, al='j' if n >= 3 else 'l', an='t', bungkus=True)

# ======================================================================= 4. korban dan kerusakan
s = K.halaman(0, [('Banjir bandang berdampak pada', 0), (f' {JW} jiwa', 1), (', memutus', 0), (f' {JB} jembatan', 1), (', dan merusak', 0), (f' {RM} rumah', 1)], 'data', 'BNPB; BPBD Kabupaten Parigi Moutong; Polda Sulawesi Tengah, 1 Januari 2027')
panel(s, 43.2, 541.6, 'Warga terdampak per kecamatan', 'jiwa')
tabel(s, 53.2, 145, 521.6, [('Kecamatan', 1, 'l'), ('Desa terdampak', 2, 'l'), ('Keluarga (KK)', .9, 'c'), ('Warga (jiwa)', .9, 'c')],
      [['Palasa', 'Pebounang, Bobalo, dan Ogoansam', '22', '76'], ['Tomini', 'Biga', '10', '34']], 40, ['Jumlah', '4 desa', str(KK), str(JW)])
panel(s, 43.2, 541.6, 'Penanganan darurat', 'tanggap-darurat', y=276)
PN = [('orang-putih', 'Pencarian korban', f'Sekitar **188 personel** mencari {HL} orang yang masih hilang.'), ('data', 'Distribusi logistik', 'Bobalo **sudah menerima** makanan, Pebounang menunggu akses.'),
      ('rumah-putih', 'Pembersihan rumah', 'Petugas membersihkan rumah warga dari **sisa banjir**.'), ('jembatan-putih', 'Jembatan darurat', 'Pemerintah daerah menyiapkan **jembatan darurat** ke Pebounang.')]
for i, (ik, j, k) in enumerate(PN):
    x, y = 53.2 + (i % 2) * 264.8, 322 + (i // 2) * 87; bulat(s, x, y, 256.8, 81, 'F3F5F8', 4); ikon(s, ik, x + 11, y + 26, 29, NAVY, .58)
    teks(s, x + 51, y + 16, 196, 16, j, 11, INK, True); teks(s, x + 51, y + 34, 196, 32, kaya(k), 9.4, an='t', bungkus=True, sp=1.04)
panel(s, 595.6, 321.2, 'Kerusakan', 'infrastruktur')
KR = [('jembatan-putih', 'Jembatan putus', '8 di Pebounang dan 1 di Bobalo', str(JB), 'unit'), ('rumah-putih', 'Rumah rusak dan hanyut', 'Dusun IV, Desa Pebounang', str(RM), 'unit'),
      ('kesehatan-FFFFFF', 'Fasilitas kesehatan', 'Puskesmas pembantu di Pebounang', '1', 'unit'), ('jalan-putih', 'Jalan terputus', 'Akses menuju Desa Pebounang', '1', 'ruas')]
for i, (ik, j, k, n, u) in enumerate(KR):
    y = 145 + i * 88; ikon(s, ik, 605.6, y + 25, 36, NAVY, .58); teks(s, 654, y + 25, 180, 17, j, 11.4, INK, True); teks(s, 654, y + 44, 190, 15, k, 9.4, TEKS2)
    teks(s, 832, y + 28, 50, 30, n, 21, ORANYE, True, 'r'); teks(s, 886, y + 33, 24, 24, u, 8.8, TEKS2)
    if i < len(KR) - 1: garis(s, 605.6, y + 87, 906.8, y + 87)

# ======================================================================= 5. perulangan per tahun
s = K.halaman(1, [('Parigi Moutong mencatat', 0), (f' {TOT} bencana sejak 2008', 1), (', terbanyak di Sulawesi Tengah;', 0), (f' {NB} di antaranya banjir', 1)], 'data', S_D)
panel(s, 43.2, 520, 'Kejadian bencana per tahun, 2017 sampai 2026 (Kejadian)', 'kalender')
kolom(s, 53.2, 148, 500, 238, [str(y) for y in TH], SERI, [w for *_, w in KEL], max(JML) * 1.15, sumbu=18, jumlah=JML)
lbr = [lebar(n, 8.2, False) + 13 for n, *_ in KEL]; x = 53.2 + (500 - sum(lbr) - 22 * 4) / 2
for (n, _, w), q in zip(KEL, lbr): kotak(s, x, 396, 9, 9, w); teks(s, x + 13, 392.5, q, 16, n, 8.2, TEKS2); x += q + 22
panel(s, 583.2, 333.6, 'Banjir per bulan, 2008 sampai 2026 (Kejadian)', 'banjir')
kolom(s, 593.2, 142, 313.6, 118, BULAN, [('Banjir', BLN)], [BIRU], max(BLN) * 1.2, sumbu=16, celah=35)
tabel(s, 593.2, 268, 313.6, [('Kabupaten/kota terbanyak', 1.9, 'l'), ('Bencana', .9, 'c'), ('Banjir', .8, 'c')], [[n.replace('Toli Toli', 'Tolitoli'), (rb(a), NAVY, True), rb(b)] for n, (a, b) in TOP[:5]], 24.5, nomor=True)
KK26 = hit(KEL[1][1], 2026)
strip(s, 'Pola kejadian', [('banjir', f'{BT[2025]} banjir pada 2025, {BT[2026]} pada 2026', f'Parigi Moutong mencatat {BT[2024]} banjir pada 2024 dan {BT[2023]} banjir pada 2023.'),
                           ('kalender', f'{pers} persen banjir pada Mei–September', f'Banjir juga terjadi pada Desember, {BLN[11]} kejadian sejak 2008.'),
                           ('kekeringan', f'{KK26} kekeringan dan karhutla pada 2026', 'Jumlah ini melampaui banjir pada tahun yang sama.')], y=418)
assert KK26 > BT[2026]

# ======================================================================= dampak per jenis dan kejadian terbesar
JN = [('Banjir', 'banjir', BJ), ('Tanah longsor', 'longsor', ('Tanah Longsor',)), ('Gempa bumi dan tsunami', 'gempa', ('Gempabumi', 'Gempa Bumi dan Tsunami')), ('Cuaca ekstrem', 'cuaca-ekstrem', KEL[2][1]),
      ('Kekeringan dan karhutla', 'karhutla', KEL[1][1]), ('Lainnya', 'gelombang-abrasi', ('Gelombang Pasang / Abrasi', 'Lainnya', 'Kecelakaan Industri'))]
RK = [r for r in KEJ if r['t'] == '2026-12-31' and r['jenis_bencana'] in BJ]; assert [(i0(r['meninggal']), i0(r['hilang'])) for r in RK] == [(1, 16)], RK
RK[0].update(meninggal=MD, hilang=HL)   # DIBI masih memuat laporan awal 31 Des; korban memakai Kantor SAR Palu 1 Jan, sama dengan halaman situasi
FD = [('n',), ('meninggal',), ('hilang',), ('luka_sakit',), ('rumah_rusak_berat', 'rumah_rusak_sedang', 'rumah_rusak_ringan'), ('rumah_terendam',)]
DJ = [[sum(i0(r[c]) for r in KEJ if r['jenis_bencana'] in js for c in f) for f in FD] for _, _, js in JN]; TJ = [sum(v) for v in zip(*DJ)]; assert TJ[0] == TOT
s = K.halaman(1, [('Bencana sejak 2008 menyebabkan', 0), (f' {TJ[1] + TJ[2]} orang', 1), (' meninggal dan hilang;', 0), (f' {DJ[0][1] + DJ[0][2]} orang', 1), (' di antaranya akibat banjir', 0)], 'ringkasan', f'{S_D}; Kantor SAR Palu, 1 Januari 2027')
panel(s, 43.2, 541.6, 'Dampak per jenis bencana, 2008 sampai 2026', 'data')
tabel(s, 53.2, 145, 521.6, [('Jenis bencana', 1.9, 'l'), ('Kejadian', .85, 'c'), ('Meninggal', .9, 'c'), ('Hilang', .7, 'c'), ('Luka', .7, 'c'), ('Rumah rusak', 1.05, 'c'), ('Rumah terendam', 1.2, 'c')],
      [[sel_ikon(n, ik)] + [rb(x or None) for x in v] for (n, ik, _), v in zip(JN, DJ)], 50, ['Jumlah'] + [rb(x) for x in TJ])
panel(s, 595.6, 321.2, 'Kejadian dengan korban terbanyak', 'ringkasan')
BS = [('banjir', 'Banjir bandang, 31 Desember 2026', 'Kecamatan Palasa dan Tomini', MD + HL), ('gempa', 'Gempa dan tsunami, 28 September 2018', 'Gempa Palu, dampak di Parigi Moutong', 15), ('banjir', 'Banjir, Juli 2022', 'Kecamatan Torue', 11),
      ('longsor', 'Tanah longsor, 24 Februari 2021', 'Kecamatan Ampibabo', 7), ('longsor', 'Tanah longsor, 21 Juni 2025', 'Kecamatan Bolano Lambunu', 7)]
for i, (ik, j, k, n) in enumerate(BS):
    y = 147 + i * 70; ikon(s, ik, 605.6, y + 11, 38, NAVY if i else ORANYE, .58); teks(s, 653, y + 11, 200, 18, j, 10.2, INK, True); teks(s, 653, y + 30, 200, 16, k, 9.2, TEKS2)
    teks(s, 838, y + 14, 46, 30, rb(n), 18, NAVY if i else ORANYE, True, 'r'); teks(s, 888, y + 19.5, 22, 24, 'jiwa', 8.5, TEKS2)
    if i < 4: garis(s, 605.6, y + 65, 906.8, y + 65)

# ======================================================================= 6. riwayat Palasa dan Tomini
R = defaultdict(list)
for r in J('kejadian_gis_parimo.json'):
    if r['jenis'] != 'BANJIR': continue
    for kc in ('Palasa', 'Tomini'):
        if re.search(rf'\b{kc}\b', (r['lokasi_mentah'] or '').replace('\\n', ' '), re.I): R[(kc, r['tanggal'])].append(r)
mx = lambda v, f: max(i0(x[f]) for x in v)
PA = [(t, mx(v, 'terendam'), mx(v, 'rumah_rusak')) for (k, t), v in sorted(R.items()) if k == 'Palasa']; TO = [(t, mx(v, 'terendam'), mx(v, 'rumah_rusak')) for (k, t), v in sorted(R.items()) if k == 'Tomini']
ep = [x for x in TO if '2021-09-12' <= x[0] <= '2021-09-14']; TO = [x for x in TO if x not in ep] + [('2021-09-12', max(a[1] for a in ep), max(a[2] for a in ep))]; TO.sort()
assert len(PA) == 8 and len(TO) == 9, (PA, TO)
LP = {'2021-12-06': 'Kecamatan Palasa', '2023-03-30': 'Ogoansam', '2023-07-08': 'Bambasiang', '2024-06-04': 'Eeya', '2025-03-13': 'Bersama Tomini', '2025-04-14': 'Bersama Taopa dan Moutong', '2025-08-20': 'Kecamatan Palasa', '2025-12-07': 'Palasa Tengah'}
LT = {'2020-09-15': 'Biga', '2021-07-12': 'Ogotumubu dan 3 desa lain', '2021-09-12': 'Tomini', '2021-11-08': 'Kecamatan Tomini', '2022-07-27': 'Tomini Utara, Tomini Barat', '2023-03-26': 'Bersama Moutong', '2024-06-23': 'Bersama Toribulu', '2025-03-13': 'Bersama Palasa', '2025-12-06': 'Kecamatan Tomini'}
tg = lambda t: ('12–14' if t == '2021-09-12' else str(int(t[8:]))) + f' {BULAN[int(t[5:7]) - 1]} {t[:4]}'
s = K.halaman(1, [('Banjir sudah melanda', 0), (f' Palasa {len(PA)} kali', 1), (' dan', 0), (f' Tomini {len(TO)} kali', 1), (' sejak 2020, sebelum banjir bandang 31 Desember 2026', 0)], 'kalender', 'Data Bencana Indonesia BNPB (gis.bnpb.go.id), 17 Desember 2026')
for x, kc, X, Lk in ((43.2, 'Palasa', PA, LP), (486.8, 'Tomini', TO, LT)):
    panel(s, x, 430, f'Kecamatan {kc}', 'banjir'); hh = 246 / len(X)
    br = [[tg(t), Lk[t], rb(a or None), rb(b or None)] for t, a, b in X]
    tabel(s, x, 145, 430, [('Tanggal', 1.05, 'l'), ('Lokasi', 1.75, 'l'), ('Rumah terendam', 1.05, 'c'), ('Rumah rusak', .9, 'c')], br, hh)
strip(s, 'Riwayat banjir', [('banjir', '574 rumah terendam', 'Banjir 14 April 2025 di Palasa, Taopa, dan Moutong.'),
                                  ('rumah', '79 rumah rusak', 'Banjir 23 Juni 2024 di Tomini dan Toribulu.'),
                                  ('peringatan', 'Banjir kembali melanda 2 desa', 'Banjir pernah melanda Biga pada 2020 dan Ogoansam pada 2023.')], y=424)

# ======================================================================= prakiraan cuaca
PR = J('prakiraan_kec.json'); HR = ['2027-01-02', '2027-01-03', '2027-01-04']; IX = [PR['hari'].index(h) for h in HR]
PK = {k: dict(hari=[max(v['b'][i], v['l'][i]) for i in IX], b=max(v['b'][i] for i in IX), l=max(v['l'][i] for i in IX), mm=max(v['h3d'][i] for i in IX)) for k, v in PR['kec'].items()}
SIA = [k for k, v in PK.items() if max(v['hari']) == 2]; assert len(PK) == 23 and all(max(PK[k]['hari']) == 0 for k in ('Palasa', 'Tomini')) and all(PK[k]['hari'][0] == 2 for k in SIA); assert max(max(v['hari']) for v in PK.values()) == 2 and sum(max(v['hari']) == 2 for v in PK.values()) == len(SIA) == 2 and set(SIA) == {'Ongka Malino', 'Bolano Lambunu'} and not any(v['hari'][2] for v in PK.values())
CU = {x['local_datetime'][:16]: x['weather_desc'] for h in J('bmkg_bobalo.json')['data'][0]['cuaca'] for x in h}
s = K.halaman(2, [('Prakiraan banjir dan longsor 2–4 Januari:', 0), (f' Siaga di {len(SIA)} kecamatan', 1), (' pada 2 Januari dan', 0), (' Normal di semua kecamatan', 1), (' pada 4 Januari', 0)], 'cuaca-ekstrem', 'ECMWF IFS, GloFAS, dan InaRISK BNPB, 2 Januari 2027; BMKG, 1 Januari 2027')
panel(s, 43.2, 360, 'Tingkat tertinggi selama 2–4 Januari', 'wilayah')
GK = {}
for f in json.loads((SINI.parents[4] / 'public/geo/kecamatan/72.json').read_text(encoding='utf-8'))['features']:
    q = f['geometry']; kb = 'Parigi' in str(f['properties'].get('kab')); GK[('pm' if kb else 'luar', f['properties']['kec'] if kb else f"{f['properties'].get('kab')}|{f['properties']['kec']}")] = [q['coordinates']] if q['type'] == 'Polygon' else q['coordinates']
assert sum(k == 'pm' for k, _ in GK) == 23
pts = [p for (k, _), P_ in GK.items() if k == 'pm' for po in P_ for p in po[0]]; lo = [p[0] for p in pts]; la = [p[1] for p in pts]
WL = {2: 'E8894A', 1: 'F3C9A0', 0: 'BFD7EE'}; NL = {2: ('Siaga', 'FFFFFF'), 1: ('Waspada', INK), 0: ('Normal', NAVY)}
MX, MY, MW, MH = 53.2, 145, 340, 312; sk = (MH - 42) / (max(la) - min(la)); b0, b3 = min(lo) - 109 / sk, max(la) + 37 / sk   # ruang label di kiri dan atas
m = Peta(s, MX, MY, MW, MH, GK, (b0, b0 + MW / sk, b3 - MH / sk, b3), ('pm',), {n: WL[max(PK[n]['hari'])] for k, n in GK if k == 'pm'})
AK = {n: (m.X(m.pusat(n)[0]), m.Y(m.pusat(n)[1])) for n in PK}; lbl = lambda n: lebar(n, 8) + lebar(NL[max(PK[n]['hari'])][0], 7) + 25
LT_ = {}   # nama: (x, y, titik sambung)
KI = sorted(('Tinombo', 'Sidoan', 'Tinombo Selatan', 'Kasimbar', 'Toribulu', 'Ampibabo', 'Siniu', 'Parigi Utara', 'Parigi Tengah', 'Parigi Barat', 'Parigi'), key=lambda n: AK[n][1])
for i, n in enumerate(KI): LT_[n] = (MX + 4, MY + 46 + i * 23.6, 'kanan')
for n, y in (('Bolano Lambunu', 3), ('Ongka Malino', 19)): LT_[n] = (AK[n][0] + 8 - lbl(n), MY + y, 'tegak')
LT_['Taopa'] = (AK['Taopa'][0] - 8, MY + 19, 'tegak'); LT_['Moutong'] = (MX + MW - 3 - lbl('Moutong'), MY + 94, 'tegak')
for n, y in (('Bolano', 113), ('Mepanga', 132), ('Tomini', 151), ('Palasa', 170)): LT_[n] = (AK[n][0] - 8, MY + y, 'tegak')
for i, n in enumerate(sorted(('Parigi Selatan', 'Torue', 'Balinggi', 'Sausu'), key=lambda n: AK[n][1])): LT_[n] = (MX + MW - 4 - 104, MY + 212 + i * 19, 'kiri')
assert len(LT_) == 23
for n, (x, y, a) in LT_.items():
    ax, ay = AK[n]; w = lbl(n)
    if a == 'tegak': garis(s, ax, ay, ax, y if y > ay else y + 15, TEKS2, .5)
    else: garis(s, ax, ay, x + w if a == 'kanan' else x, y + 7.5, TEKS2, .5)
for n, (x, y, a) in LT_.items():
    ax, ay = AK[n]; lv = max(PK[n]['hari']); w = lbl(n); ws = lebar(NL[lv][0], 7) + 11; elips(s, ax - 1.6, ay - 1.6, 3.2, 'FFFFFF', garis=NAVY, tebal=.7)
    bulat(s, x, y, w, 15, 'FFFFFF', 7.5, garis='9AA5B4', tebal=.7); teks(s, x + 7, y, w - ws - 6, 15, n, 8, INK, True); pil(s, x + w - 2.5 - ws / 2, y + 7.5, NL[lv][0], WL[lv], NL[lv][1], sz=7, w=ws, h=10.6)
legenda(s, 53.2, 340, 463, 'Tingkat prakiraan', [('BFD7EE', 'Normal'), ('F3C9A0', 'Waspada'), ('E8894A', 'Siaga')])
panel(s, 423.2, 493.6, 'Prakiraan banjir dan longsor serta hujan tiga hari', 'longsor')
UR = sorted(PK, key=lambda k: (-max(PK[k]['hari']), -sum(PK[k]['hari']), -PK[k]['mm'], k)); KT = [('Kecamatan', 73), ('2 Jan', 37.5), ('3 Jan', 37.5), ('4 Jan', 37.5), ('Hujan (mm)', 46.5)]
for c, B_ in enumerate((UR[:12], UR[12:])):   # 23 kecamatan dalam dua kolom
    x0 = 433.2 + c * 241.6; bulat(s, x0, 145, 232, 16, NAVY, 3); x = x0
    for n, w in KT: teks(s, x, 145, w, 16, n.upper(), 6.6, 'FFFFFF', True, 'c'); x += w
    for i, k in enumerate(B_):
        y = 163 + i * 16; kotak(s, x0, y, 73, 15.4, 'EEF4FB'); teks(s, x0 + 5, y, 68, 15.4, k, 8, INK, True)
        for d, lv in enumerate(PK[k]['hari']): pil(s, x0 + 73 + d * 37.5 + 18.75, y + 7.7, NL[lv][0], WL[lv], NL[lv][1], sz=7, w=35, h=12)
        teks(s, x0 + 185.5, y, 46.5, 15.4, rb(round(PK[k]['mm'])), 8, NAVY, True, 'c'); garis(s, x0, y + 15.7, x0 + 232, y + 15.7)
panel(s, 423.2, 493.6, 'Prakiraan cuaca di lokasi banjir, Desa Bobalo', 'cuaca-ekstrem', y=364)
PB = {'Cerah': HH, 'Cerah Berawan': HH, 'Berawan': HH, 'Udara Kabur': BB, 'Hujan Ringan': OO, 'Hujan Sedang': MM}
cu = lambda d, j: (lambda w: sel_pil(w, *PB[w], 'hujan-putih' if 'Hujan' in w else 'cek-putih'))(CU[f'{d} {j:02d}:00'])
JM = [(9, 'Pagi'), (12, 'Siang'), (15, 'Sore'), (18, 'Petang'), (21, 'Malam')]
tabel(s, 433.2, 407, 473.6, [('Tanggal', .75, 'l'), *[(f'{n}, {q:02d}.00', 1.1, 'c') for q, n in JM]], [[f'{int(d[8:])} Januari'] + [cu(d, q) for q, _ in JM] for d in HR], 24.6)

# ======================================================================= bantuan
s = K.halaman(3, [('BNPB mengirim', 0), (f' {len(LOG)} jenis bantuan', 1), (' untuk BPBD Parigi Moutong dan membawa', 0), (' 250 paket sembako', 1)], 'tanggap-darurat', 'Kedeputian Bidang Logistik dan Peralatan BNPB, 1 Januari 2027')
ubin(s, [('1 unit', 'Mobil tangki air', *BB, 'banjir-putih'), (f'{L["Terpal"]} lembar', 'Terpal', *BB, 'tenda-putih'), (f'{L["Selimut"] + L["Matras"] + L["Kasur lipat"]} lembar', 'Selimut, matras, dan kasur lipat', *BB, 'pengungsi'),
         (f'{L["Makanan siap saji"]} paket', 'Makanan siap saji', *OO, 'data'), ('250 paket', 'Sembako', *OO, 'data')], per=5)
panel(s, 43.2, 541.6, 'Bantuan untuk BPBD Kabupaten Parigi Moutong', 'tanggap-darurat', y=152)
GU = {'Mobil tangki air': ('banjir-putih', 'Penyaluran air bersih'), 'Terpal': ('tenda-putih', 'Pelindung sementara dari hujan'), 'Selimut': ('pengungsi', 'Perlengkapan tidur warga'), 'Matras': ('pengungsi', 'Alas tidur warga'), 'Kasur lipat': ('pengungsi', 'Alas tidur warga'),
      'Makanan siap saji': ('data', 'Makanan pada masa darurat'), 'Family kit': ('jiwa', 'Perlengkapan kebutuhan keluarga')}
tabel(s, 53.2, 196, 521.6, [('Barang', 1.3, 'l'), ('Kegunaan', 1.6, 'l'), ('Jumlah', .8, 'c')], [[sel_ikon(n, GU[n][0]), GU[n][1], (f'{v} {u}', NAVY, True)] for n, v, u in LOG], 40)
panel(s, 595.6, 321.2, 'Bantuan tambahan untuk warga', 'jiwa', y=152)
for i, (ik, j, k) in enumerate([('data', '250 paket sembako', 'Kebutuhan pangan warga terdampak'), ('orang-putih', 'Perlengkapan wanita', 'Kebutuhan kebersihan perempuan'), ('jiwa', 'Susu', 'Tambahan gizi bagi warga terdampak')]):
    y = 196 + i * 54; bulat(s, 595.6, y, 321.2, 49, 'F3F5F8', 4); ikon(s, ik, 606, y + 10, 29, NAVY, .58); teks(s, 646, y + 8, 262, 16, j, 11, INK, True); teks(s, 646, y + 25, 262, 15, k, 9.4, TEKS2)
panel(s, 595.6, 321.2, 'Jadwal pengiriman', 'kalender', y=358)
for i, (j, k) in enumerate([('16 Desember 2026', 'BNPB mulai mengirim bantuan ke seluruh Indonesia.'), ('Januari 2027', 'BNPB membawa bantuan tambahan ke Parigi Moutong.')]):
    y = 402 + i * 47; bulat(s, 595.6, y, 321.2, 43, 'F3F5F8', 4); ikon(s, 'kalender', 606, y + 7, 29, ORANYE, .58); teks(s, 646, y + 6, 262, 15, j, 10.6, INK, True); teks(s, 646, y + 21, 262, 15, k, 9.2, TEKS2)

# ======================================================================= 8. langkah
s = K.halaman(3, [('Enam', 0), (' langkah penanganan', 1), (' untuk pencarian korban, pembukaan akses, dan', 0), (' pencegahan banjir', 1)], 'peringatan', 'Kantor SAR Palu; BNPB; BPBD Kabupaten Parigi Moutong, 1 Januari 2027')
panel(s, 43.2, 873.6, 'Rapat Koordinasi Penanganan Banjir Bandang Parigi Moutong di Palu', 'peringatan')
KP = [('orang-putih', 'Pencarian korban', f'Tim SAR masih mencari **{HL} orang hilang**. Tumpukan kayu menyulitkan penggalian manual.', 'Dinas PU **mengerahkan alat berat** untuk mengangkat tumpukan kayu di lokasi pencarian tim SAR.', 'Kantor SAR Palu|Dinas PU', 'Segera'),
      ('pengungsi', 'Pengungsi', f'Banjir berdampak pada **{JW} jiwa**. Sekitar 12 KK di Pebounang mengungsi ke rumah kerabat.', 'BPBD **menyelesaikan data pengungsi** menurut umur dan kebutuhan, lalu memperbaruinya dua kali sehari.', 'BPBD Parigi Moutong|Pusdalops BNPB', 'Segera'),
      ('jembatan-putih', 'Akses ke Pebounang', '**Sembilan jembatan putus** dan Desa Pebounang terisolir.', 'Dinas PU dan TNI **memasang jembatan darurat** serta membuka jalur logistik ke Pebounang.', 'Dinas PU|TNI', 'Segera'),
      ('tanggap-darurat', 'Logistik', f'BNPB mengirim **{len(LOG)} jenis bantuan**. Bobalo sudah menerima makanan, Pebounang belum.', 'BNPB dan BPBD **menyalurkan bantuan** sesuai data pengungsi, termasuk ke Pebounang yang terisolir.', 'BNPB|BPBD Sulawesi Tengah', 'Segera'),
      ('peringatan', 'Status darurat', 'Tanggap darurat berlaku **1–14 Januari 2027**.', 'Bupati **memperpanjang tanggap darurat** bila pencarian korban dan pembukaan akses belum selesai.', 'Bupati Parigi Moutong', 'Sebelum 14 Jan'),
      ('banjir', 'Banjir berulang', f'Parigi Moutong mengalami **{BT[2025] + BT[2026]} banjir** pada 2025 dan 2026.', 'Pemerintah daerah **memeriksa alur sungai di hulu**, memasang peringatan dini, dan menata hunian di bantaran.', 'Pemkab Parigi Moutong|Balai sungai', 'Setelah darurat')]
K_ = [('', 34), ('Pokok bahasan', 140), ('Keadaan terkini', 232), ('Langkah penanganan', 246), ('Penanggung jawab', 138), ('Waktu', 83.6)]
bulat(s, 43.2, 145, 873.6, 18, NAVY, 3); x = 43.2
for n, w in K_: teks(s, x, 145, w, 18, n.upper(), 7.6, 'FFFFFF', True, 'c', spc=60); x += w
h = (500 - 167 - 3 * (len(KP) - 1)) / len(KP)
for i, (ik, a, kd, lg, pj, bt) in enumerate(KP):
    y = 167 + i * (h + 3); u = i == 0; bulat(s, 43.2, y, 873.6, h, 'FDF1E7' if u else 'F3F5F8', 4); bulat(s, 43.2, y, 34, h, ORANYE if u else NAVY, 4)
    teks(s, 43.2, y, 34, h, str(i + 1), 16, 'FFFFFF', True, 'c'); x = 77.2; ikon(s, ik, x + 6, y + h / 2 - 11, 22, NAVY, .6); teks(s, x + 34, y, 102, h, a, 10, INK, True, bungkus=True); x += 140
    for isi, w in ((kd, 232), (lg, 246)):
        n = baris_teks(isi.replace('**', ''), w - 16, 9); teks(s, x + 8, y, w - 16, h, kaya(isi), 9, al='j' if n >= 3 else 'l', bungkus=True, sp=1.05); x += w
    Q = pj.split('|'); y0 = y + h / 2 - (len(Q) * 18 - 3) / 2
    for k, q in enumerate(Q): pil(s, x + 69, y0 + k * 18 + 7.5, q, NAVY, 'FFFFFF', sz=7.4, h=15)
    x += 138; pil(s, x + 41.8, y + h / 2, bt, *OO, sz=7.6)

K.simpan(sys.argv[1], 'Rapat Koordinasi Penanganan Banjir Bandang Parigi Moutong di Palu', 'BNPB, Parigi Moutong', False)
f = Path(sys.argv[1]).resolve() / f'{NAMA}.pptx'; p = Presentation(str(f))
for sl in p.slides:   # cangkang bertahun 2026
    for sh in sl.shapes:
        if sh.has_text_frame:
            for q in sh.text_frame.paragraphs:
                for r in q.runs:
                    r.text = r.text.replace('© 2026', '© 2027').replace('KREDIT-FOTO', KREDIT)
p.save(str(f))
ps = "$ErrorActionPreference='Stop'; $a=New-Object -ComObject PowerPoint.Application; $p=$a.Presentations.Open($env:PPTX_IN,$true,$false,$false); $p.SaveAs($env:PDF_OUT,32); $p.Close(); if ($a.Presentations.Count -eq 0) { $a.Quit() }"
subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, env={**os.environ, 'PPTX_IN': str(f), 'PDF_OUT': str(f.with_suffix('.pdf'))}, timeout=100)
print(dict(tot=TOT, banjir=NB, tahun=dict(zip(TH, JML)), bt=BT, bulan=BLN, mei_sep=pers, PA=PA, TO=TO))
