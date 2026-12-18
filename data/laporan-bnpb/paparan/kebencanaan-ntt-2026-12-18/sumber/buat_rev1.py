"""Paparan Kebencanaan Nusa Tenggara Timur 181226, bahan Kepala BNPB untuk Rapat Koordinasi di Lanud El Tari, Kupang, 18 Desember 2026.

  python buat.py "<folder keluaran>" [--tanpa-pdf]

01 Pemulihan Gempa Flores (4-7), 02 Ancaman Musim Hujan (9-11), 03 Kesiapsiagaan dan Tindak Lanjut (13-14).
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

# ======================================================================= data
G7 = [('Manggarai', 62, 641, 980), ('Manggarai Timur', 53, 511, 1032), ('Nagekeo', 20, 170, 1343), ('Ngada', 6, 119, 907), ('Sikka', 6, 50, 618), ('Ende', 3, 88, 750), ('Manggarai Barat', 1, 206, 818)]
KEJ = J('kejadian_bnpb_2005_2026.json')['kejadian']; g = defaultdict(list)
for r in KEJ: r['kab'] = r['kab'].title(); g[(r['tanggal'], r['kab'], r['jenis'])].append(r)
for n, md, lk, fs in G7: q = g[('2026-08-15', n, 'GEMPABUMI')][0]; assert (q['meninggal'], q['luka'], q['fasum_rusak']) == (md, lk, fs), n
GMD, GLK, GFS = (sum(x[i] for x in G7) for i in (1, 2, 3)); assert (GMD, GLK, GFS) == (151, 1785, 6448)
KF = ('meninggal', 'hilang', 'luka', 'rumah_rusak', 'terendam')
SEMUA = [dict(tanggal=t, kab=k, jenis=j, **{f: max(n0(x[f]) for x in v) for f in KF}) for (t, k, j), v in g.items()]   # laporan ganda (tanggal, kabupaten, jenis sama): nilai terbesar
RB, RS, RR = 5964, 15346, 30423; RT = RB + RS + RR; assert RT == 51733
RIW = defaultdict(Counter)
for r in SEMUA:
    RIW[r['jenis']]['n'] += 1
    for f in KF: RIW[r['jenis']][f] += r[f]
RIW['GEMPABUMI']['rumah_rusak'] += RT - sum(r['rumah_rusak'] for r in SEMUA if r['tanggal'] == '2026-08-15' and r['jenis'] == 'GEMPABUMI')   # data awal gempa Flores diganti hasil verifikasi
ZOM = J('zom.json')['zom']; assert len(ZOM) == 28
AKHIR_DES = [z for z in ZOM if z['awal'] in ('DES II', 'DES III')]; assert len(AKHIR_DES) == 26 and {z['puncak'] for z in ZOM} == {'JAN', 'FEB'}
URUT = ['NOV II', 'DES I', 'DES II', 'DES III']; NMA = {'NOV II': '11–20 Nov', 'DES I': '1–10 Des', 'DES II': '11–20 Des', 'DES III': '21–31 Des'}


def musim(kab):
    """Rentang awal musim hujan dan bulan puncak semua zona musim yang memuat kabupaten itu."""
    Z = [z for z in ZOM if re.search(re.escape(kab.lower()) + r'(?! (barat|timur))', z['wilayah'].lower())]; assert Z, kab
    a = sorted({z['awal'] for z in Z}, key=URUT.index); p = sorted({z['puncak'] for z in Z}, key=('JAN', 'FEB').index)
    aw, ak = NMA[a[0]].split('–'), NMA[a[-1]].split('–')[1]
    return f'{aw[0]}{"" if aw[1][-3:] == ak[-3:] else aw[1][-4:]} sampai {ak}', ' dan '.join({'JAN': 'Januari', 'FEB': 'Februari'}[x] for x in p), len(Z)


PR = J('prakiraan.json'); H = [PR['hari'].index(f'2026-12-{d}') for d in (15, 16, 17)]
PK = defaultdict(lambda: dict(b=Counter(), l=Counter(), mm=0, hari=[0, 0, 0]))
for k, v in PR['kec'].items():
    o = PK[k.split('|')[1]]; b, l = max(v['b'][i] for i in H), max(v['l'][i] for i in H); o['b'][b] += 1; o['l'][l] += 1; o['mm'] = max(o['mm'], *(v['h3d'][i] for i in H))
    for j, i in enumerate(H): o['hari'][j] = max(o['hari'][j], v['b'][i], v['l'][i])
TB = {lv: sum(o['b'][lv] for o in PK.values()) for lv in (1, 2, 3)}; TL = {lv: sum(o['l'][lv] for o in PK.values()) for lv in (1, 2, 3)}

foto = Image.open(SINI / 'data' / 'foto-sampul.jpg')
K = Deck('Paparan Kebencanaan Nusa Tenggara Timur 181226', ['Paparan', 'Kebencanaan', 'Nusa Tenggara', 'Timur'], 'Paparan Kebencanaan Nusa Tenggara Timur',
         ['Pemulihan Gempa Flores', 'Ancaman Musim Hujan', 'Kesiapsiagaan dan Tindak Lanjut'], [4, 3, 2], foto, foto.crop((250, 0, 766, foto.size[1])), 'Foto: BNPB, 16 Agustus 2026, Wikimedia Commons',
         rekat=('15 Agustus', '1 Desember', 'Nusa Tenggara Timur', '16 Desember', 'tahap I', '31 Desember', 'musim hujan'))
S_B = 'Data Bencana Indonesia BNPB, 14 Desember 2026'
G = geo(('53', '52', '51')); BATAS = (118.6, 125.4, -11.2, -7.9)

# ======================================================================= 4. dampak gempa
s = K.halaman(0, [('Gempa Flores M7,7 pada 15 Agustus menyebabkan', 0), (f' {GMD} orang meninggal', 1), (' dan merusak', 0), (f' {rb(RT)} rumah', 1)], 'gempa', f'{S_B}; BMKG, 15 Agustus 2026; verifikasi BNPB, 21 Oktober 2026')
ubin(s, [(rb(GMD), 'Orang meninggal dunia', *MM, 'hati-putih'), (rb(GLK), 'Orang luka', *MM, 'orang-putih'), (rb(RT), 'Rumah rusak terverifikasi', *OO, 'rumah-putih'), (rb(GFS), 'Fasilitas umum rusak', *BB, 'infrastruktur-FFFFFF'), ('1,61 m', 'Tinggi tsunami tertinggi', *BB, 'banjir-putih')], per=5)
panel(s, 43.2, 500, 'Orang meninggal per kabupaten', 'wilayah', y=152); AB = [5, 20, 50]; WM = ['F9D7DA', 'E88A95', 'C8102E', '7E0A1D']
m = Peta(s, 53.2, 195, 480, 252, G, (119.4, 123.4, -9.65, -7.95), ('53',), {n: WM[kelas(v, AB)] for n, v, *_ in G7})
PS = {'Manggarai Barat': (.02, .80), 'Manggarai': (.10, .07), 'Manggarai Timur': (.285, .22), 'Ngada': (.40, .07), 'Nagekeo': (.53, .18), 'Ende': (.50, .80), 'Sikka': (.74, .07)}
m.label([(n, rb(v), {0: 'E88A95'}.get(kelas(v, AB), WM[kelas(v, AB)]), 'hati-putih', *PS[n]) for n, v, *_ in G7])
legenda(s, 53.2, 480, 464, 'Orang meninggal', list(zip([DARAT] + WM, ['tidak ada korban'] + nm_kelas(AB))))
panel(s, 560, 356.8, 'Dampak per kabupaten', 'data', y=152)
tabel(s, 570, 196, 336.8, [('Kabupaten', 1.6, 'l'), ('Meninggal', .95, 'c'), ('Luka', .8, 'c'), ('Fasilitas rusak', 1.15, 'c')], [[n, rb(a), rb(b), rb(c)] for n, a, b, c in G7], 33, ['Jumlah', rb(GMD), rb(GLK), rb(GFS)], nomor=True)
teks(s, 570, 474, 336.8, 26, 'BMKG mencatat guncangan terkuat pada skala VIII MMI di Manggarai.', 8.8, TEKS2, False, 'l', 'm', True)

# ======================================================================= 5. rumah rusak dan bantuan
st = lambda n, j: n * j / 1000; A_RR, A_RS = st(RR, 15), st(RS, 30)
s = K.halaman(0, [('Verifikasi menetapkan', 0), (f' {rb(RB)} rumah rusak berat', 1), ('; kebutuhan bantuan rumah rusak sedang dan ringan sekitar', 0), (f' Rp{rb(A_RR + A_RS)} miliar', 1)], 'rumah', 'Verifikasi BNPB dikutip Antara, 21 Oktober 2026; BNPB, 28 September dan 1 Oktober 2026')
panel(s, 43.2, 360, 'Rumah rusak hasil verifikasi (Unit)', 'rumah')
for i, (n, v, c) in enumerate((('Rusak berat', RB, MERAH), ('Rusak sedang', RS, 'E88B4B'), ('Rusak ringan', RR, 'F0CFA0'))):
    y = 154 + i * 56; teks(s, 53.2, y, 90, 46, n, 11, INK, True); kotak(s, 146, y + 9, 190 * v / RR, 28, c); teks(s, 146 + 190 * v / RR + 7, y, 64, 46, rb(v), 13, NAVY, True)
garis(s, 146, 150, 146, 318, GARIS, .75)
bulat(s, 53.2, 330, 340, 24, NAVY, 3); teks(s, 63.2, 330, 90, 24, 'Jumlah', 10, 'FFFFFF', True); teks(s, 146, 330, 240, 24, f'{rb(RT)} rumah di tujuh kabupaten', 10, 'FFFFFF', True)
teks(s, 53.2, 364, 340, 40, 'Data awal mencatat 102.384 unit. Tim verifikasi memeriksa setiap rumah dan menyelesaikan pemeriksaan pada Oktober 2026.', 9.4, TEKS2, False, 'l', 't', True)
panel(s, 423.2, 493.6, 'Bentuk bantuan menurut tingkat kerusakan', 'tanggap-darurat')
tabel(s, 433.2, 145, 473.6, [('Kerusakan', 1.0, 'l'), ('Bentuk bantuan', 2.5, 'l'), ('Rumah', .7, 'c'), ('Perkiraan kebutuhan', 1.25, 'c')],
      [[sel_pil('Rusak berat', *MM), sel_isi('Warga menempati hunian sementara ukuran 4 x 6 meter atau menerima dana tunggu hunian Rp600 ribu per bulan selama tiga bulan, sebelum pindah ke hunian tetap.', 9.8), rb(RB), 'sesuai pilihan warga'],
       [sel_pil('Rusak sedang', *OO), sel_isi('Pemerintah memberikan bantuan perbaikan Rp30 juta per rumah.', 9.8), rb(RS), (f'Rp{koma(A_RS)} miliar', NAVY, True)],
       [sel_pil('Rusak ringan', 'FDF3E7', '9A5B1E'), sel_isi('Pemerintah memberikan bantuan perbaikan Rp15 juta per rumah.', 9.8), rb(RR), (f'Rp{koma(A_RR)} miliar', NAVY, True)]], [82, 56, 56])
teks(s, 433.2, 362, 473.6, 40, 'Perkiraan kebutuhan adalah jumlah rumah dikalikan besar bantuan per rumah.', 9, TEKS2, False, 'l', 't', True)
strip(s, 'Hal yang perlu dipastikan', [('data', 'Target penerima huntara', f'Target 4.008 penerima disusun pada 28 September, sebelum verifikasi menetapkan {rb(RB)} rumah rusak berat.'), ('kalender', 'Dana tunggu hunian', 'Warga menerima dana selama tiga bulan. Daerah perlu memeriksa tanggal berakhirnya.'),
                                        ('satu-data', 'Rencana rehabilitasi', 'Daerah menyusun rencana rehabilitasi dan rekonstruksi untuk lima sektor selama tiga tahun.')], y=416)

# ======================================================================= 6. huntara
HUNTARA = [('Manggarai', 270, 205, 592, '1 Des 2026'), ('Sikka', 11, 23, None, '16 Nov 2026'), ('Manggarai Barat', 5, None, 458, '15 Nov 2026'), ('Manggarai Timur', 17, 743, 1305, '2 Okt 2026'), ('Ngada', 11, 272, None, '28 Sep 2026'), ('Nagekeo', 9, 173, None, '28 Sep 2026'), ('Ende', 7, 7, None, '28 Sep 2026')]
M = [('Selesai', 270, BIRU), ('Pengerjaan di atas 50%', 107, '4F86C6'), ('Pengerjaan di bawah 50%', 98, '9CC3E6'), ('Belum mulai', 117, 'E88B4B')]; assert sum(v for _, v, _ in M) == 592 and 107 + 98 == 205
s = K.halaman(0, [('Manggarai menyelesaikan', 0), (' 270 dari 592 huntara', 1), (' tahap I per 1 Desember; enam kabupaten lain perlu', 0), (' memperbarui data', 1)], 'rumah', 'Pemkab Manggarai dikutip Viva NTT; Floresa; Tirto; BNPB, 28 September sampai 1 Desember 2026')
panel(s, 43.2, 500, 'Progres hunian sementara per kabupaten (Unit)', 'data')
BARU, LAMA = sel_pil('Terbaru', *HH, 'cek-putih'), sel_pil('Perbarui', *MM, 'awas-putih')
tabel(s, 53.2, 145, 480, [('Kabupaten', 1.5, 'l'), ('Selesai', .75, 'c'), ('Dikerjakan', .9, 'c'), ('Target tahap I', 1.1, 'c'), ('Tanggal data', 1.05, 'c'), ('Keterangan', 1.0, 'c')],
      [[n, (rb(a), NAVY, True), rb(b), rb(t) if t else 'belum ada data', d, BARU if 'Des' in d else LAMA] for n, a, b, t, d in HUNTARA], 41, nomor=True)
teks(s, 53.2, 455, 480, 44, 'Tanggal data tiap kabupaten berbeda, sehingga angkanya tidak dijumlahkan. Tanda – berarti laporan tidak mencantumkan jumlah. Secara keseluruhan, BNPB mencatat 124 unit selesai per 29 September 2026.', 8.8, TEKS2, False, 'j', 'm', True)
panel(s, 563.2, 353.6, 'Huntara tahap I di Manggarai, 1 Desember 2026', 'rumah')
for i, (n, v, c) in enumerate(M):
    y = 146 + i * 41; teks(s, 573.2, y, 130, 36, n, 9.6, INK, True); kotak(s, 706, y + 8, 150 * v / 270, 20, c); teks(s, 706 + 150 * v / 270 + 6, y, 40, 36, rb(v), 12, NAVY, True)
garis(s, 706, 146, 706, 308, GARIS, .75)
panel(s, 563.2, 353.6, 'Hal yang memengaruhi pembangunan', 'peringatan', y=316)
for i, (ik, t, k) in enumerate((('infrastruktur', 'Pengiriman bahan bangunan', 'Pulau Palue di Sikka bergantung pada angkutan laut.'), ('orang-putih', 'Tenaga tukang dan penyedia', 'Jumlah tukang dan penyedia di daerah terbatas.'), ('wilayah', 'Kepastian lahan', 'Warga membangun di lahan sendiri atau pindah ke lahan pemerintah.'))):
    y = 361 + i * 46; ikon(s, ik, 573.2, y + 5, 28); teks(s, 611, y + 2, 290, 16, t, 10.4, INK, True); teks(s, 611, y + 19, 296, 14, k, 9, TEKS2)
    if i < 2: garis(s, 573.2, y + 42, 906.8, y + 42)

# ======================================================================= 7. Sikka
assert 153 + 371 + 531 == 1055
s = K.halaman(0, [('Sikka menetapkan', 0), (' 1.055 keluarga penerima bantuan', 1), ('; Kepala BNPB meninjau', 0), (' lima unit contoh huntara', 1), (' di Maumere', 0)], 'wilayah', 'SK Bupati Sikka 441/HK/2026; BNPB, 1 Oktober 2026; Tirto, 16 November 2026; jadwal kerja Kepala BNPB')
panel(s, 43.2, 420, 'Keluarga penerima bantuan di Sikka', 'pengungsi')
tabel(s, 53.2, 145, 400, [('Kerusakan rumah', 1.2, 'l'), ('Keluarga', .7, 'c'), ('Bantuan', 1.9, 'c')], [['Rusak berat', '153', 'huntara atau dana tunggu hunian'], ['Rusak sedang', '371', 'Rp30 juta per rumah'], ['Rusak ringan', '531', 'Rp15 juta per rumah']], 32, ['Jumlah', '1.055', ''])
panel(s, 43.2, 420, 'Pembangunan huntara di Sikka, 16 November 2026 (Unit)', 'rumah', y=292)
for i, (n, v, c) in enumerate((('Selesai', 11, BIRU), ('Pengerjaan di atas 50%', 1, '4F86C6'), ('Pengerjaan di bawah 50%', 22, '9CC3E6'))):
    y = 336 + i * 34; teks(s, 53.2, y, 130, 30, n, 9.6, INK, True); kotak(s, 190, y + 5, 210 * v / 22, 19, c); teks(s, 190 + 210 * v / 22 + 7, y, 40, 30, str(v), 12, NAVY, True)
garis(s, 190, 336, 190, 436, GARIS, .75)
teks(s, 53.2, 444, 400, 52, 'Di Pulau Palue, warga dapat memilih dana tunggu hunian atau membangun huntara sendiri dengan penggantian biaya dari BNPB karena bahan bangunan dan tukang sulit didatangkan.', 9.4, TEKS2, False, 'j', 'm', True)
panel(s, 493.2, 423.6, 'Peninjauan 18 Desember 2026, pukul 10.45 WITA', 'kalender')
tabel(s, 503.2, 145, 403.6, [('Pokok', 1.0, 'l'), ('Keterangan', 2.7, 'l')],
      [['Lokasi', sel_isi('Pusat Jajanan dan Cenderamata Kota Uneng, Kecamatan Alok, Maumere', 9.6)], ['Jumlah', sel_isi('Lima unit contoh hunian sementara', 9.6)], ['Ukuran', sel_isi('4 x 6 meter dengan satu kamar tidur', 9.6)], ['Fasilitas', sel_isi('Listrik, air bersih, dan kamar mandi', 9.6)]], 30)
panel(s, 493.2, 423.6, 'Hal yang perlu ditanyakan saat peninjauan', 'ringkasan', y=292)
for i, (t, k) in enumerate((('Jumlah huntara', 'Berapa unit yang sudah dihuni dan kapan seluruh 153 keluarga menempati hunian?'), ('Ketahanan terhadap hujan', 'Apakah atap, lantai, dan saluran air sudah siap sebelum puncak hujan?'),
                            ('Dana tunggu hunian', 'Siapa yang sudah menerima dan kapan masa bantuannya berakhir?'), ('Pulau Palue', 'Kapan bahan bangunan dan tukang tiba di pulau?'))):
    y = 333 + i * 42; elips(s, 503.2, y + 10, 20, NAVY); teks(s, 503.2, y + 10, 20, 20, str(i + 1), 9.6, 'FFFFFF', True, 'c'); teks(s, 533, y + 4, 370, 16, t, 10.4, INK, True); teks(s, 533, y + 20, 374, 16, k, 9.4, TEKS2)
    if i < 3: garis(s, 503.2, y + 41, 906.8, y + 41)

# ======================================================================= 9. musim hujan
s = K.halaman(1, [('Musim hujan mulai pada', 0), (' 11 sampai 31 Desember', 1), (' di', 0), (f' {len(AKHIR_DES)} dari 28 zona', 1), ('; puncaknya pada', 0), (' Januari dan Februari', 1)], 'cuaca-ekstrem', f'BMKG, Prediksi Musim Hujan 2026/2027; {S_B}')
panel(s, 43.2, 430, 'Awal dan puncak musim hujan di kabupaten terdampak gempa', 'kalender')
tabel(s, 53.2, 145, 410, [('Kabupaten', 1.4, 'l'), ('Zona', .5, 'c'), ('Awal musim hujan', 1.55, 'c'), ('Puncak', 1.25, 'c')], [[n, str(musim(n)[2]), musim(n)[0], musim(n)[1]] for n, *_ in G7], 31.5, nomor=True)
mundur = sum('MUNDUR' in z['banding_awal'] for z in ZOM); atas = sum(z['sifat'] == 'AN' for z in ZOM); bawah = sum(z['sifat'] == 'BN' for z in ZOM); assert mundur == 26
panel(s, 503.2, 413.6, 'Kejadian per bulan, 2005 sampai 2026 (Kejadian)', 'data')
JB = [('BANJIR', 'Banjir', BIRU), ('CUACA EKSTREM', 'Cuaca ekstrem', '9CC3E6'), ('TANAH LONGSOR', 'Longsor', '8F3F07')]; URB_ = [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]
BL = {j: [sum(1 for r in SEMUA if r['jenis'] == j and int(r['tanggal'][5:7]) == b) for b in URB_] for j, _, _ in JB}; JT = [sum(BL[j][i] for j in BL) for i in range(12)]
x = 503.2 + (413.6 - 230) / 2
for _, n, c in JB: kotak(s, x, 147.5, 9, 9, c); teks(s, x + 13, 145, 80, 14, n, 8.6, TEKS2); x += lebar(n, 8.6, False) + 36
kolom(s, 513.2, 165, 393.6, 232, [BULAN[b - 1] for b in URB_], [(n, BL[j]) for j, n, _ in JB], [c for *_, c in JB], max(JT) * 1.12, sumbu=16, jumlah=JT, celah=40)
djf = sum(JT[5:9]); strip(s, 'Prediksi BMKG dan riwayat kejadian', [('kalender', f'{mundur} zona lebih lambat', 'Awal musim hujan mundur dibandingkan dengan normalnya.'), ('cuaca-ekstrem', f'{28 - atas - bawah} zona normal, {atas} zona di atas normal', 'Sifat hujan selama musim hujan 2026/2027.'),
                                        ('banjir', f'{round(100 * djf / sum(JT))} persen kejadian', 'Terjadi pada Desember sampai Maret sejak 2005.')], y=412)

# ======================================================================= 10. riwayat
JN = [('BANJIR', 'Banjir', 'banjir'), ('CUACA EKSTREM', 'Cuaca ekstrem', 'cuaca-ekstrem'), ('TANAH LONGSOR', 'Longsor', 'longsor'), ('GEMPABUMI', 'Gempa bumi', 'gempa'), ('ERUPSI GUNUNG API', 'Erupsi gunung api', 'gunungapi'), ('GELOMBANG PASANG DAN ABRASI', 'Gelombang pasang', 'gelombang-abrasi')]
SER = [r for r in SEMUA if '2021-04-01' <= r['tanggal'] <= '2021-04-05']; sj = sum(r['meninggal'] + r['hilang'] for r in SER); bj = RIW['BANJIR']['meninggal'] + RIW['BANJIR']['hilang']
tj = lambda t, j: sum(r['meninggal'] + r['hilang'] for r in SEMUA if r['tanggal'] in t and r['jenis'] == j)
s = K.halaman(1, [('Banjir sejak 2005 menyebabkan', 0), (f' {rb(bj)} orang', 1), (' meninggal dan hilang; Siklon Seroja pada April 2021 menjadi', 0), (' kejadian terbesar', 1)], 'ringkasan', f'{S_B}; rumah rusak gempa Flores memakai verifikasi 21 Okt 2026')
panel(s, 43.2, 541.6, 'Dampak per jenis bencana, 2005 sampai 2026', 'data')
JML = lambda f: sum(RIW[j][f] for j, *_ in JN)
tabel(s, 53.2, 145, 521.6, [('Jenis bencana', 1.6, 'l'), ('Kejadian', .85, 'c'), ('Meninggal', .9, 'c'), ('Hilang', .7, 'c'), ('Luka', .7, 'c'), ('Rumah rusak', 1.0, 'c'), ('Rumah terendam', 1.2, 'c')],
      [[sel_ikon(n, i), rb(RIW[j]['n'])] + [rb(RIW[j][f] or None) for f in KF] for j, n, i in JN], 50, ['Jumlah', rb(JML('n'))] + [rb(JML(f)) for f in KF])
panel(s, 595.6, 321.2, 'Meninggal dan hilang 20 jiwa atau lebih', 'ringkasan')
BS = [('banjir', 'Siklon Seroja, 1 sampai 5 April 2021', f'{len({r["kab"] for r in SER})} kabupaten/kota', sj), ('gempa', 'Gempa Flores, 15 Agustus 2026', '7 kabupaten', GMD), ('banjir', 'Banjir 2 Maret 2007', 'Kabupaten Manggarai', tj(('2007-03-02',), 'BANJIR')),
      ('banjir', 'Banjir 2 sampai 3 November 2010', 'Kabupaten Timor Tengah Selatan', tj(('2010-11-02', '2010-11-03'), 'BANJIR')), ('cuaca-ekstrem', 'Cuaca ekstrem 14 Desember 2009', 'Kabupaten Timor Tengah Utara', tj(('2009-12-14',), 'CUACA EKSTREM'))]
for i, (ik, j, k, n) in enumerate(BS):
    y = 147 + i * 69; ikon(s, ik, 605.6, y + 8.8, 41.4, 'E6EAF0', .55); teks(s, 657, y + 8, 190, 20, j, 10.6, INK, True); teks(s, 657, y + 29, 185, 18, k, 9.8, TEKS2)
    teks(s, 838, y + 12, 46, 30, rb(n), 18, NAVY, True, 'r'); teks(s, 888, y + 17.5, 22, 24, 'jiwa', 8.5, TEKS2)
    if i < 4: garis(s, 605.6, y + 64, 906.8, y + 64)

# ======================================================================= 11. prakiraan dan gunung api
assert TB[3] == TL[3] == 0
s = K.halaman(1, [('Prakiraan 15 sampai 17 Desember: longsor Siaga di', 0), (f' {TL[2]} kecamatan', 1), ('; empat gunung api berstatus', 0), (' Waspada', 1)], 'longsor', 'ECMWF IFS dan InaRISK BNPB, 14 Desember 2026; MAGMA Indonesia, PVMBG, 11 sampai 13 Desember 2026')
panel(s, 43.2, 500, 'Prakiraan banjir dan longsor tertinggi per kabupaten', 'wilayah')
WL = {2: 'E8894A', 1: 'F3C9A0', 0: DARAT}
m = Peta(s, 53.2, 145, 480, 226, G, BATAS, ('53',), {k: WL[max(v['hari'])] for k, v in PK.items()})
GA = [('Anak Ranakah', -8.62, 120.52), ('Iya', -8.897, 121.645), ('Lewotobi Laki-laki', -8.5389, 122.7682), ('Ili Lewotolok', -8.272, 123.505)]
for (n, la, lo), (fx, fy) in zip(GA, ((.12, .04), (.36, .42), (.44, .04), (.76, .16))):
    w = 21.2 + lebar(n, 9.19) + 8; x, y = m.x + fx * m.w, m.y + fy * m.h; ax, ay = m.X(lo), m.Y(la); garis(s, min(max(ax, x), x + w), y + 21.2 if ay > y else y, ax, ay, TEKS2, .6)
    elips(s, ax - 2.6, ay - 2.6, 5.2, MERAH, garis='FFFFFF', tebal=.7); bulat(s, x, y, w, 21.2, 'FFFFFF', 10.6, garis='C98A4B', tebal=.9, bayang=True); ikon(s, 'gunungapi', x + 2.8, y + 2.8, 15.6, 'C98A4B'); teks(s, x + 21.2, y, w - 24, 21.2, n, 9.19, INK, True)
legenda(s, 53.2, 480, 376, 'Tingkat prakiraan tertinggi', [(DARAT, 'Normal'), ('F3C9A0', 'Waspada'), ('E8894A', 'Siaga')])
SG = sorted([k for k, v in PK.items() if v['b'][2] + v['l'][2]], key=lambda k: -(PK[k]['l'][2] + PK[k]['b'][2]))
hr = lambda lv: sel_pil(LEVEL[lv][2], LEVEL[lv][0], {2: 'B84E08', 1: '9A5B1E'}[lv]) if lv else 'Normal'
tabel(s, 53.2, 412, 480, [('Kabupaten', 1.3, 'l'), ('Banjir Siaga', .95, 'c'), ('Longsor Siaga', 1.0, 'c'), ('15 Des', .85, 'c'), ('16 Des', .85, 'c'), ('17 Des', .85, 'c'), ('Hujan 3 hari', .95, 'c')],
      [[k, rb(PK[k]['b'][2] or None), rb(PK[k]['l'][2] or None)] + [hr(x) for x in PK[k]['hari']] + [f'{rb(PK[k]["mm"])} mm'] for k in SG], 72 / len(SG))
panel(s, 563.2, 353.6, 'Gunung api berstatus Waspada (Level II)', 'gunungapi')
tabel(s, 573.2, 145, 333.6, [('Gunung api', 1.35, 'l'), ('Kabupaten', 1.0, 'c'), ('Larangan beraktivitas', 2.1, 'l')],
      [['Lewotobi Laki-laki', 'Flores Timur', sel_isi('Radius 4 km dari pusat erupsi', 9.4)], ['Ili Lewotolok', 'Lembata', sel_isi('Radius 2 km, serta 3 km di sektor selatan dan tenggara', 9.4)], ['Iya', 'Ende', sel_isi('Radius 2 km dari kawah aktif', 9.4)], ['Anak Ranakah', 'Manggarai', sel_isi('Radius 1 km dari pusat aktivitas', 9.4)]], 46)
bulat(s, 573.2, 360, 333.6, 118, 'FBE7D6', 4); ikon(s, 'banjir-putih', 583.2, 372, 28.5, 'B84E08', .6); teks(s, 620, 370, 280, 32, 'Banjir lahar hujan Lewotobi Laki-laki', 12, 'B84E08', True)
teks(s, 583.2, 408, 313.6, 82, 'PVMBG meminta warga mewaspadai banjir lahar pada sungai yang berhulu di puncak gunung saat hujan lebat, terutama di Dulipali, Padang Pasir, Nobo, Nurabelen, Klatanlo, Hokeng Jaya, Boru, dan Nawakote.', 10.2, INK, False, 'j', 't', True, sp=1.1)


# ======================================================================= 13. kesiapsiagaan
def sel_pokok(nama, ik):
    def f(s, x, y, w, h): ikon(s, ik, x + 8, y + h / 2 - 13, 26); teks(s, x + 42, y, w - 46, h, nama, 10, INK, True, bungkus=True)
    return f


sel_tengah = lambda t: lambda s, x, y, w, h: teks(s, x + 6, y, w - 12, h, t, 9.4, INK, True, 'c', bungkus=True)
s = K.halaman(2, [('Tujuh kabupaten terdampak gempa menghadapi', 0), (' musim hujan', 1), ('; tiap unsur melaporkan', 0), (' kesiapan personel, peralatan, dan logistik', 1)], 'tanggap-darurat', 'Jadwal kerja Kepala BNPB, 18 Desember 2026; BMKG, Prediksi Musim Hujan 2026/2027')
panel(s, 43.2, 873.6, 'Bahan laporan kesiapsiagaan daerah dalam rapat koordinasi', 'ringkasan')
UN = [('cuaca-ekstrem', 'BMKG', 'Prakiraan hujan, angin, gelombang, dan siklon tropis sampai Februari 2027.', 'Wilayah dan tanggal hujan lebat sudah diterima tiap BPBD.'),
      ('tanggap-darurat', 'BPBD provinsi', 'Status darurat, persediaan logistik, dan jumlah peralatan di gudang.', 'Persediaan cukup untuk kabupaten terdampak gempa dan pulau terluar.'),
      ('wilayah', 'BPBD kabupaten/kota', 'Jumlah warga di tenda dan huntara, titik rawan banjir dan longsor, serta tempat evakuasi.', 'Warga di lokasi rawan mengetahui jalur dan tempat evakuasi.'),
      ('pengungsi', 'Basarnas', 'Jumlah personel, perahu, dan kendaraan penyelamat di tiap pos.', 'Tim dapat mencapai Flores, Sumba, Timor, dan pulau kecil.'),
      ('peringatan', 'TNI dan Polri', 'Jumlah personel, alat angkut, dan alat berat yang siap membantu BPBD.', 'Pembagian wilayah tugas sudah ditetapkan bersama.'),
      ('infrastruktur', 'Dinas pekerjaan umum', 'Kondisi jalan, jembatan, bendungan, dan saluran air sesudah gempa.', 'Alat berat berada di dekat ruas rawan longsor.')]
tabel(s, 53.2, 145, 853.6, [('Unsur', 1.15, 'l'), ('Yang dilaporkan', 2.6, 'l'), ('Ukuran kesiapan', 2.4, 'l')], [[sel_pokok(a, ik), sel_isi(b, 10.2), sel_isi(c, 10.2)] for ik, a, b, c in UN], 55.5)

# ======================================================================= 14. keputusan
s = K.halaman(2, [('Rapat Kupang perlu menyepakati', 0), (' 4 langkah', 1), (' agar warga menempati hunian layak sebelum', 0), (' puncak hujan', 1)], 'peringatan', 'BNPB, 1 dan 21 Oktober 2026; BMKG, Prediksi Musim Hujan 2026/2027; SK Bupati Ngada 480/2026')
panel(s, 43.2, 873.6, 'Rapat Koordinasi Provinsi Nusa Tenggara Timur di Lanud El Tari, Jumat, 18 Desember 2026, pukul 08.00 WITA', 'peringatan')
KP = [('kalender', 'Status transisi darurat', 'Transisi darurat Kabupaten Ngada berlaku sampai 16 Desember 2026. Masa berlaku di kabupaten lain perlu diperiksa.', 'Bupati memastikan perpanjangan status supaya pembangunan huntara dan penyaluran bantuan terus berjalan.', 'Bupati Ngada dan bupati terdampak', '18 Desember'),
      ('rumah', 'Penyelesaian huntara', 'Manggarai menyelesaikan 270 dari 592 unit. Data enam kabupaten lain berasal dari September sampai November.', 'Setiap kabupaten menyerahkan data huntara per nama dan alamat, lalu menetapkan tanggal selesai sebelum puncak hujan.', 'Bupati dan Deputi Rehabilitasi dan Rekonstruksi BNPB', '23 Desember'),
      ('tanggap-darurat', 'Penyaluran bantuan rumah', f'Verifikasi menetapkan {rb(RS)} rumah rusak sedang dan {rb(RR)} rumah rusak ringan.', 'BPBD melaporkan jumlah penerima yang sudah menerima dana, yang sedang diproses, dan kendala di tiap kabupaten.', 'BPBD kabupaten dan provinsi', '23 Desember'),
      ('cuaca-ekstrem', 'Siaga musim hujan', 'Musim hujan mulai pada 11 sampai 31 Desember di 26 zona dan mencapai puncak pada Januari dan Februari.', 'Gubernur menetapkan siaga darurat hidrometeorologi, posko gabungan, dan penempatan logistik di Flores, Sumba, dan Timor.', 'Gubernur dan BPBD Provinsi', '31 Desember')]
tabel(s, 53.2, 145, 853.6, [('Pokok bahasan', 1.35, 'l'), ('Keadaan', 2.3, 'l'), ('Langkah yang perlu disepakati', 2.75, 'l'), ('Penanggung jawab', 1.45, 'c'), ('Batas waktu', .85, 'c')], [[sel_pokok(a, ik), sel_isi(b, 9.8), sel_isi(c, 9.8), sel_tengah(d), sel_pil(e, *OO)] for ik, a, b, c, d, e in KP], 84)

print(dict(seroja=sj, banjir=bj, TB=TB, TL=TL, siaga=SG, musim={n: musim(n) for n, *_ in G7}, bulan=JT, djf=djf / sum(JT)))
K.simpan(sys.argv[1], 'Rapat Koordinasi Penanganan Bencana Provinsi Nusa Tenggara Timur, 18 Desember 2026', 'BNPB, Nusa Tenggara Timur', '--tanpa-pdf' not in sys.argv)
