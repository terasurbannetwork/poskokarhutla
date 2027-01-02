"""Paparan Kebencanaan Kabupaten Parigi Moutong, bahan Rapat Koordinasi di Palu. Pakai: python buat.py "../Revisi 1"
Mesin: alat.py paparan Papua 161226 (sama dengan paparan NTT 181226). Semua hitungan perulangan berasal dari data/*.json.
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
NAMA = 'Paparan Kebencanaan Parigi Moutong 010127'
KREDIT = 'Foto ilustrasi: banjir Aceh Tenggara, BNPB, 29 November 2025'
kaya = lambda t, w='3A4656', k=INK: [(x, k if i % 2 else w, bool(i % 2)) for i, x in enumerate(t.split('**')) if x]


def catatan(s, x, y, w, h, isi, ik='data'):
    bulat(s, x, y, w, h, 'F3F5F8', 4); ikon(s, ik, x + 8, y + (h - 20) / 2, 20, NAVY, .58)
    n = baris_teks(isi.replace('**', ''), w - 48, 8.6)
    teks(s, x + 36, y + 4, w - 44, h - 8, kaya(isi), 8.6, al='j' if n >= 3 else 'l', bungkus=True, sp=1.04)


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

MD, HL = 5, 12   # Kantor SAR Palu, 1 Januari 2027 siang
LOG = [('Mobil tangki air', 1, 'unit'), ('Terpal', 60, 'lembar'), ('Selimut', 80, 'lembar'), ('Matras', 90, 'lembar'), ('Kasur lipat', 30, 'lembar'), ('Makanan siap saji', 80, 'paket'), ('Family kit', 30, 'paket')]
L = {n: v for n, v, _ in LOG}; KK, JW = 32, 110

CUACA = sys.argv[2:] == ["cuaca"]
foto = Image.open(SINI / 'data' / 'foto-sampul.jpg')
K = Deck(NAMA, ['Paparan Kebencanaan', 'Parigi Moutong'], 'Paparan Kebencanaan Parigi Moutong', ['Situasi Banjir Bandang', 'Perulangan Bencana', 'Dukungan dan Langkah'], [2, 2, 2 + CUACA],
         foto, foto.crop((250, 0, 570, foto.size[1])), 'KREDIT-FOTO', rekat=('31 Desember', '1 Januari', 'Parigi Moutong', 'Sulawesi Tengah', '2 Januari', '3 Januari'), skala=.86, pembatas=False)
K.ikon_judul = False
S_D = 'Data Informasi Bencana Indonesia (DIBI) BNPB, 1 Januari 2027'

# ======================================================================= 3. situasi
s = K.halaman(0, [('Banjir bandang 31 Desember 2026 menyebabkan', 0), (f' {MD} orang meninggal', 1), (' dan', 0), (f' {HL} orang hilang', 1), (' di Parigi Moutong', 0)], 'banjir',
              'Kantor SAR Palu, 1 Januari 2027; BNPB, 1 Januari 2027; BPBD Kabupaten Parigi Moutong')
ubin(s, [(f'{MD} orang', 'Meninggal', *MM, 'hati-putih'), (f'{HL} orang', 'Hilang, tim SAR masih mencari', *MM, 'orang-putih'), (f'{KK} KK, {JW} jiwa', 'Terdampak, pendataan berlanjut', *BB, 'jiwa'),
         ('8 unit', 'Jembatan putus', *OO, 'jembatan-putih'), ('1 desa', 'Terisolir: Desa Pebounang', *OO, 'jalan-putih')], per=5)
panel(s, 43.2, 541.6, 'Desa terdampak di Kecamatan Palasa dan Tomini', 'wilayah', y=152)
G = {}
for f in J('desa_parimo.json'):
    g = f['g']; G[(f['kec'] if f['kec'] in ('Palasa', 'Tomini') else 'luar', f['desa'])] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
KENA = ('Pebounang', 'Bobalo', 'Ogoansam', 'Biga')
W_ = {n: ('BFD7EE' if k == 'Palasa' else 'DCE3EA') for k, n in G if k != 'luar'}; W_.update({n: ORANYE for n in KENA}); W_['Biga'] = 'E8A06A'
m = Peta(s, 53.2, 196, 521.6, 268, G, (120.17, 120.67, .395, .695), ('Palasa', 'Tomini'), W_)
m.label([('Pebounang', 'terisolir', MERAH, 'peringatan', .02, .30), ('Bobalo', '', ORANYE, 'banjir', .10, .88), ('Ogoansam', '', ORANYE, 'banjir', .40, .88), ('Biga', '', ORANYE, 'banjir', .80, .88)])
legenda(s, 53.2, 521.6, 469, 'Wilayah', [(ORANYE, 'Terdampak, Kec. Palasa'), ('E8A06A', 'Terdampak, Kec. Tomini'), ('BFD7EE', 'Desa lain, Kec. Palasa'), ('DCE3EA', 'Desa lain, Kec. Tomini')])
panel(s, 595.6, 321.2, 'Keadaan per 1 Januari 2027', 'ringkasan', y=152)
B = [('kalender', 'Waktu kejadian', 'Kamis, 31 Desember 2026, sekitar **pukul 14.20 WITA**, setelah hujan berintensitas tinggi.'),
     ('banjir', 'Genangan', 'Banjir **sudah surut**. Desa Pebounang masih terisolir karena jembatan penghubung putus.'),
     ('jiwa', 'Warga terdampak', 'Kecamatan Palasa **22 KK, 76 jiwa**. Kecamatan Tomini **10 KK, 34 jiwa**.'),
     ('pengungsi', 'Pengungsi', 'BPBD **masih mendata** jumlah dan lokasi pengungsian.'),
     ('tanggap-darurat', 'Status', 'Siaga darurat berlaku **17 Desember 2026 sampai 15 Januari 2027**. Keputusan tanggap darurat perlu dipastikan ke bupati.')]
for i, (ik, j, k) in enumerate(B):
    y = 194 + i * 61.4; bulat(s, 595.6, y, 321.2, 57.4, 'F3F5F8', 4); ikon(s, ik, 604, y + 15, 27, NAVY, .58); n = baris_teks(k.replace('**', ''), 268, 9)
    y1 = y + (57.4 - 14 - n * 12) / 2; teks(s, 640, y1, 268, 14, j, 10.2, INK, True); teks(s, 640, y1 + 14, 268, n * 12 + 2, kaya(k), 9, al='j' if n >= 3 else 'l', an='t', bungkus=True)

# ======================================================================= 4. korban dan kerusakan
s = K.halaman(0, [('Data korban berubah', 0), (' empat kali', 1), (' dalam sehari; BNPB dan Kantor SAR Palu', 0), (' perlu menyamakan angka', 1)], 'data', 'BPBD Kabupaten Parigi Moutong; BNPB; Kantor SAR Palu; ANTARA; CNN Indonesia, 31 Des 2026 dan 1 Jan 2027')
panel(s, 43.2, 541.6, 'Perkembangan data korban (Orang)', 'kalender')
pr = lambda t, c: (t, c, True)
tabel(s, 53.2, 145, 521.6, [('Waktu berita, WIB', 1.25, 'l'), ('Sumber angka', 1.5, 'l'), ('Meninggal', .8, 'c'), ('Hilang', .7, 'c'), ('Jumlah', .7, 'c')],
      [['31 Desember, 17.12', 'BPBD Parigi Moutong', '1', '9', '10'], ['1 Januari, 05.50', 'BPBD Parigi Moutong, Kamis malam', '1', '16', '17'], ['1 Januari, 12.56', 'BPBD Parigi Moutong', '3', '14', '17'],
       ['1 Januari, 13.32', pr('Kantor SAR Palu', ORANYE), pr('5', ORANYE), pr('12', ORANYE), pr('17', ORANYE)], ['1 Januari, 16.28', 'BNPB', '4', '12', '16']], 38)
catatan(s, 53.2, 361, 521.6, 40, 'Paparan ini memakai **5 meninggal dan 12 hilang** dari Kantor SAR Palu karena jumlahnya cocok dengan 17 korban pada data BPBD.', 'ringkasan')
catatan(s, 53.2, 407, 521.6, 40, 'DIBI masih mencatat **1 meninggal dan 16 hilang**. Pusdalops BNPB memperbarui catatan setelah BPBD dan SAR sepakat.', 'data')
catatan(s, 53.2, 453, 521.6, 40, 'Dua dari 16 orang hilang pada data awal **belum diketahui identitasnya**.', 'orang-putih')
panel(s, 595.6, 321.2, 'Kerusakan', 'infrastruktur')
KR = [('jembatan-putih', 'Jembatan putus', '6 di Pebounang dan 2 di Bobalo', '8', 'unit'), ('rumah-putih', 'Rumah hanyut', 'Kecamatan Palasa dan Tomini', '2', 'unit'), ('rumah-putih', 'Rumah rusak sedang', 'Kecamatan Palasa dan Tomini', '1', 'unit'),
      ('kesehatan-FFFFFF', 'Fasilitas kesehatan', 'Puskesmas pembantu di Pebounang', '1', 'unit')]
for i, (ik, j, k, n, u) in enumerate(KR):
    y = 145 + i * 62; ikon(s, ik, 605.6, y + 12, 34, NAVY, .58); teks(s, 652, y + 12, 180, 17, j, 11, INK, True); teks(s, 652, y + 30, 190, 15, k, 9.2, TEKS2)
    teks(s, 832, y + 14, 50, 30, n, 20, ORANYE, True, 'r'); teks(s, 886, y + 19, 24, 24, u, 8.8, TEKS2)
    garis(s, 605.6, y + 59, 906.8, y + 59)
teks(s, 605.6, 399, 300, 18, 'Perlu dipastikan di lapangan', 10.6, NAVY, True)
catatan(s, 595.6, 419, 321.2, 35, 'Satu laporan media menyebut **sekitar 14 rumah** rusak dan hanyut di Dusun IV, Desa Pebounang.', 'rumah-putih')
catatan(s, 595.6, 458, 321.2, 35, 'BPBD masih mendata kerusakan **lahan perkebunan dan pertanian**.', 'irigasi-FFFFFF')

# ======================================================================= 5. perulangan per tahun
s = K.halaman(1, [('Parigi Moutong mencatat', 0), (f' {TOT} bencana sejak 2008', 1), (', terbanyak di Sulawesi Tengah;', 0), (f' {NB} di antaranya banjir', 1)], 'data', S_D)
panel(s, 43.2, 520, 'Kejadian bencana per tahun, 2017 sampai 2026 (Kejadian)', 'kalender')
kolom(s, 53.2, 148, 500, 238, [str(y) for y in TH], SERI, [w for *_, w in KEL], max(JML) * 1.15, sumbu=18, jumlah=JML)
lbr = [lebar(n, 8.2, False) + 13 for n, *_ in KEL]; x = 53.2 + (500 - sum(lbr) - 22 * 4) / 2
for (n, _, w), q in zip(KEL, lbr): kotak(s, x, 396, 9, 9, w); teks(s, x + 13, 392.5, q, 16, n, 8.2, TEKS2); x += q + 22
panel(s, 583.2, 333.6, 'Banjir per bulan, 2008 sampai 2026 (Kejadian)', 'banjir')
kolom(s, 593.2, 142, 313.6, 118, BULAN, [('Banjir', BLN)], [BIRU], max(BLN) * 1.2, sumbu=16, celah=35)
tabel(s, 593.2, 268, 313.6, [('Kabupaten/kota terbanyak', 1.9, 'l'), ('Bencana', .9, 'c'), ('Banjir', .8, 'c')], [[n.replace('Toli Toli', 'Tolitoli'), (rb(a), NAVY, True), rb(b)] for n, (a, b) in TOP[:5]], 24.5, nomor=True)
strip(s, 'Pola perulangan', [('banjir', f'{BT[2025]} banjir pada 2025, {BT[2026]} pada 2026', f'Jumlah ini lebih tinggi daripada 2024 dengan {BT[2024]} kejadian dan 2023 dengan {BT[2023]} kejadian.'),
                             ('kalender', f'{pers} persen banjir pada Mei sampai September', f'Banjir juga terjadi pada Desember, {BLN[11]} kejadian sejak 2008.'),
                             ('peringatan', 'Korban banjir terbesar sejak 2008', f'Sebelumnya banjir Torue, Juli 2022, menyebabkan 7 orang meninggal dan 4 orang hilang.')], y=418)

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
    br = [[tg(t), (Lk[t], ORANYE, True) if Lk[t] in ('Ogoansam', 'Biga') else Lk[t], rb(a or None), rb(b or None)] for t, a, b in X]
    tabel(s, x, 145, 430, [('Tanggal', 1.05, 'l'), ('Lokasi', 1.75, 'l'), ('Rumah terendam', 1.05, 'c'), ('Rumah rusak', .9, 'c')], br, hh)
strip(s, 'Yang perlu diketahui', [('peringatan', 'Dua desa terdampak lagi', 'Ogoansam pernah banjir pada Maret 2023 dan Biga pada September 2020.'),
                                  ('rumah', 'Angka gabungan', 'Baris "Bersama" memuat jumlah rumah di semua kecamatan yang terdampak pada tanggal itu.'),
                                  ('data', 'Batas data', 'Data lokasi tersedia sampai 17 Desember 2026. Tanda strip berarti BPBD tidak melaporkan jumlahnya.')], y=424)

# ======================================================================= cuaca: berkas terpisah, hanya bila argumen kedua "cuaca"
if CUACA:
    CU = {x['local_datetime'][:16]: x for h in J('bmkg_bobalo.json')['data'][0]['cuaca'] for x in h}; OM = J('openmeteo_3_5jan.json')[0]['hourly']; UJ = dict(zip(OM['time'], OM['precipitation'])); JP = dict(zip(OM['time'], OM['visibility']))
    hujan = lambda d, j: sum(UJ[f'{d}T{k:02d}:00'] for k in range(j + 1, j + 4))
    s = K.halaman(2, [('Hujan petir berpotensi turun', 0), (' Minggu siang, 3 Januari;', 1), (' kabut berpotensi muncul', 0), (' Senin dini hari, 4 Januari', 1)], 'cuaca-ekstrem', 'BMKG, prakiraan Desa Bobalo, 1 Januari 2027 pukul 20.00 WITA; model Open-Meteo Palasa, 1 Januari 2027')
    PIL = {'Cerah': HH, 'Cerah Berawan': HH, 'Hujan Ringan': OO, 'Hujan Sedang': MM}
    for x, d, j in ((43.2, '2027-01-03', 'Minggu, 3 Januari 2027'), (486.8, '2027-01-04', 'Senin, 4 Januari 2027')):
        panel(s, x, 430, j, 'kalender'); br = []
        for jam in (5, 8, 11, 14, 17):
            c = next((CU[k] for k in CU if k.replace(' ', 'T') == f'{d}T{jam:02d}:00'), None); w = c and c['weather_desc']; jp = JP[f'{d}T{jam:02d}:00'] / 1000
            br.append([f'{jam:02d}.00', sel_pil(w, *PIL[w], 'hujan-putih' if 'Hujan' in w else 'cek-putih') if w else 'Belum terbit', koma(hujan(d, jam)), (koma(jp), MERAH, True) if jp < 1 else koma(jp)])
        tabel(s, x, 145, 430, [('Pukul, WITA', .8, 'c'), ('Prakiraan BMKG', 1.4, 'c'), ('Hujan 3 jam, mm', 1.05, 'c'), ('Jarak pandang, km', 1.15, 'c')], br, 32)
    LK = [('tanggap-darurat', 'Peninjauan udara', 'Helikopter mendarat di Palasa **sebelum pukul 11.00 WITA** pada Minggu. Pilot memutuskan penerbangan setelah menerima cuaca penerbangan BMKG.'),
          ('banjir', 'Banjir susulan', 'Petugas menempatkan posko dan tempat bermalam **di luar bantaran sungai** serta memantau muka air di hulu Pebounang dan Bobalo.'),
          ('jalan-putih', 'Jalur darat', 'Petugas menyiapkan **jalur darat cadangan** karena hujan dapat menutup jalur udara dan memutus jembatan sementara.')]
    teks(s, 43.2, 332, 600, 18, 'LANGKAH MENGHADAPI CUACA', 8.6, NAVY, True, spc=100); garis(s, 43.2, 330, 916.8, 330, NAVY, .9)
    for i, (ik, j, k) in enumerate(LK):
        x = 43.2 + i * 293.2; bulat(s, x, 353, 287.2, 92, 'F3F5F8', 4); ikon(s, ik, x + 10, 363, 27, NAVY, .58); teks(s, x + 46, 363, 232, 27, j, 11, INK, True)
        n = baris_teks(k.replace('**', ''), 265, 9.4); teks(s, x + 11, 396, 265, 44, kaya(k), 9.4, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.04)
    catatan(s, 43.2, 453, 873.6, 42, 'Jumlah hujan untuk tiga jam berikutnya dan jarak pandang berasal dari model Open-Meteo. Model menunjukkan **jarak pandang sekitar 0,2 km sampai pukul 07.00 WITA** pada Senin. Tim memeriksa prakiraan BMKG untuk Senin pada Sabtu malam dan Minggu pagi.', 'hujan-putih')

# ======================================================================= 7. logistik dan peralatan
s = K.halaman(2, [('BNPB mengirim', 0), (f' {len(LOG)} jenis bantuan', 1), (' untuk BPBD Parigi Moutong;', 0), (' barang masih dalam perjalanan', 1)], 'tanggap-darurat', 'Kedeputian Bidang Logistik dan Peralatan BNPB, 1 Januari 2027; BNPB, 1 Januari 2027')
panel(s, 43.2, 541.6, 'Bantuan kesiapsiagaan dan penguatan kelembagaan 2026', 'tanggap-darurat')
SB = {'Selimut': (f'{L["Selimut"]} untuk {JW} jiwa', f'Kurang {JW - L["Selimut"]} lembar', MM), 'Matras': (f'{L["Matras"] + L["Kasur lipat"]} bersama kasur lipat, untuk {JW} jiwa', 'Cukup', HH), 'Kasur lipat': ('Dihitung bersama matras', 'Cukup', HH),
      'Family kit': (f'{L["Family kit"]} untuk {KK} KK', f'Kurang {KK - L["Family kit"]} paket', OO), 'Terpal': (f'{L["Terpal"]} untuk {KK} KK', 'Cukup', HH)}
tabel(s, 53.2, 145, 521.6, [('Barang', 1.15, 'l'), ('Jumlah', .75, 'c'), ('Perbandingan dengan warga terdampak', 1.75, 'c'), ('Kecukupan', 1.05, 'c')],
      [[n, (f'{v} {u}', NAVY, True), SB[n][0] if n in SB else '–', sel_pil(SB[n][1], *SB[n][2]) if n in SB else '–'] for n, v, u in LOG], 38)
catatan(s, 53.2, 440, 521.6, 54, f'Perbandingan memakai data sementara **{KK} KK dan {JW} jiwa**, dengan hitungan satu selimut dan satu alas tidur per jiwa serta satu terpal dan satu family kit per KK. Jumlah pengungsi dapat mengubah kebutuhan.', 'data')
panel(s, 595.6, 321.2, 'Bantuan tambahan yang dibawa', 'data')
tabel(s, 605.6, 145, 301.2, [('Barang', 1.5, 'l'), ('Jumlah', 1, 'c')], [['Paket sembako', ('250 paket', NAVY, True)], ['Perlengkapan wanita', 'Menunggu data'], ['Susu', 'Menunggu data']], 38)
panel(s, 595.6, 321.2, 'Status pengiriman', 'kalender', y=284)
for i, (ik, j, k) in enumerate([('tanggap-darurat', 'Dalam perjalanan', 'BNPB mulai mengirim bantuan ke seluruh Indonesia pada **16 Desember 2026**. Barang untuk BPBD Parigi Moutong **belum tiba**.'),
                                ('data', '250 paket sembako', f'Jumlahnya melebihi **{KK} KK** terdampak, jadi sisa paket dapat menjadi stok bagi pengungsi dan tim lapangan.')]):
    y = 328 + i * 85; bulat(s, 595.6, y, 321.2, 81, 'FDF1E7' if i == 0 else 'F3F5F8', 4); ikon(s, ik, 605.6, y + 26, 29, ORANYE if i == 0 else NAVY, .58)
    n = baris_teks(k.replace('**', ''), 262, 9.2); y1 = y + (81 - 16 - n * 12.6) / 2; teks(s, 645, y1, 262, 15, j, 10.8, INK, True); teks(s, 645, y1 + 16, 262, n * 12.6 + 3, kaya(k), 9.2, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.04)

# ======================================================================= 8. langkah
s = K.halaman(2, [('Enam', 0), (' usulan langkah', 1), (' untuk pencarian korban, pembukaan akses, dan', 0), (' pencegahan banjir berulang', 1)], 'peringatan', f'Kantor SAR Palu; BNPB; BPBD Kabupaten Parigi Moutong; BMKG, 1 Januari 2027')
panel(s, 43.2, 873.6, 'Rapat Koordinasi Penanganan Banjir Bandang Parigi Moutong di Palu', 'peringatan')
KP = [('orang-putih', 'Pencarian korban', f'Tim SAR masih mencari **{HL} orang hilang**. Hujan diprakirakan turun siang dan sore.', 'Tim SAR gabungan **memulai pencarian sejak pagi** dan menghentikannya sementara bila hulu sungai hujan.', 'Kantor SAR Palu|TNI dan Polri', 'Segera'),
      ('data', 'Satu data korban', 'BNPB mencatat **4 meninggal**, sedangkan Kantor SAR Palu mencatat **5 meninggal**.', 'BPBD **menetapkan satu data** korban dan pengungsi, lalu memperbaruinya dua kali sehari.', 'BPBD Parigi Moutong|Pusdalops BNPB', 'Segera'),
      ('jembatan-putih', 'Akses ke Pebounang', '**Delapan jembatan putus** dan Desa Pebounang masih terisolir.', 'Dinas PU dan TNI **memasang jembatan darurat** serta membuka jalur logistik ke Pebounang.', 'Dinas PU|TNI', 'Segera'),
      ('tanggap-darurat', 'Logistik', f'Bantuan BNPB **masih dalam perjalanan**. Selimut kurang **{JW - L["Selimut"]} lembar** untuk warga terdampak.', 'BNPB **mempercepat pengiriman** dan menambah selimut serta family kit sesuai data pengungsi.', 'BNPB|BPBD Sulawesi Tengah', 'Segera'),
      ('peringatan', 'Status darurat', 'Siaga darurat berakhir **15 Januari 2027**. Keputusan tanggap darurat perlu dipastikan.', 'Bupati **menerbitkan keputusan tanggap darurat** sebagai dasar pengerahan dana dan peralatan.', 'Bupati Parigi Moutong', 'Segera'),
      ('banjir', 'Banjir berulang', f'Parigi Moutong mengalami **{BT[2025] + BT[2026]} banjir** pada 2025 dan 2026.', 'Pemerintah daerah **memeriksa alur sungai di hulu**, memasang peringatan dini, dan menata hunian di bantaran.', 'Pemkab Parigi Moutong|Balai sungai', 'Setelah darurat')]
K_ = [('', 34), ('Pokok bahasan', 140), ('Keadaan terkini', 232), ('Usulan langkah', 246), ('Penanggung jawab', 138), ('Waktu', 83.6)]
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
if CUACA:   # sisakan satu halaman cuaca, tanpa pita bagian
    ids = p.slides._sldIdLst
    for el, sl in zip(list(ids), list(p.slides)):
        if 'Hujan petir' not in ' '.join(h.text_frame.text for h in sl.shapes if h.has_text_frame): p.part.drop_rel(el.rId); ids.remove(el)
    assert len(ids) == 1
    for h in list(p.slides[0].shapes):
        if h.top + h.height <= 20 * 12700: h._element.getparent().remove(h._element)
        elif h.has_text_frame and h.text_frame.text.strip() == '7': h.text_frame.paragraphs[0].runs[0].text = '1'
    f.unlink(); f = f.with_name('Prakiraan Cuaca Palasa 3-4 Januari 2027.pptx')
p.save(str(f))
ps = "$ErrorActionPreference='Stop'; $a=New-Object -ComObject PowerPoint.Application; $p=$a.Presentations.Open($env:PPTX_IN,$true,$false,$false); $p.SaveAs($env:PDF_OUT,32); $p.Close(); if ($a.Presentations.Count -eq 0) { $a.Quit() }"
subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, env={**os.environ, 'PPTX_IN': str(f), 'PDF_OUT': str(f.with_suffix('.pdf'))}, timeout=100)
print(dict(tot=TOT, banjir=NB, tahun=dict(zip(TH, JML)), bt=BT, bulan=BLN, mei_sep=pers, PA=PA, TO=TO))
