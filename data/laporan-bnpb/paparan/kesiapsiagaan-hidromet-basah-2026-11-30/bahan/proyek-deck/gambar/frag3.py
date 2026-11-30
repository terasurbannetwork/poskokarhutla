"""Tabel bantuan logistik dan peralatan per provinsi (2 slide x 19 provinsi).

Logistik: data/hb/penerima_prov.csv (urai PDF Daftar Penerima V2, hlm 26-64; total provinsi termasuk baris pemerintah provinsi).
Peralatan: peralatan_kab.csv (transkrip hlm 7-25), dihitung per provinsi. Daftar Renduk PRR (mobil rescue pemulihan
Aceh, Sumut, Sumbar) tidak dihitung karena tidak masuk jadwal kirim regional. Tenda pengungsi 4 set, tenda keluarga 5 set,
dan lampu tenaga surya 24 unit per penerima, sesuai jadwal kirim regional (hlm 4) dan keterangan Logpal.
"""
import csv, collections
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
F = DI / 'frag'
PER = Path(r'C:\Users\USER\AppData\Local\Temp\claude\8477dca2efc2d380\3481944b-9021-4198-a529-79acf892ca84\scratchpad\pn\peralatan_kab.csv')
fmt = lambda x: f'{x:,}'.replace(',', '.') if x else '&ndash;'

URUT = [  # provinsi, singkat tampil, tanggal kirim
    ('Aceh', 'Aceh', 15), ('Sumatera Utara', 'Sumatera Utara', 15), ('Sumatera Barat', 'Sumatera Barat', 15), ('Riau', 'Riau', 15),
    ('Jambi', 'Jambi', 15), ('Sumatera Selatan', 'Sumatera Selatan', 15), ('Bengkulu', 'Bengkulu', 15), ('Lampung', 'Lampung', 15),
    ('Kepulauan Bangka Belitung', 'Kep. Bangka Belitung', 15), ('Kepulauan Riau', 'Kepulauan Riau', 15),
    ('DKI Jakarta', 'DKI Jakarta', 16), ('Jawa Barat', 'Jawa Barat', 16), ('Jawa Tengah', 'Jawa Tengah', 16), ('DIY', 'DI Yogyakarta', 16),
    ('Jawa Timur', 'Jawa Timur', 16), ('Banten', 'Banten', 16), ('Bali', 'Bali', 14), ('Nusa Tenggara Barat', 'Nusa Tenggara Barat', 14),
    ('Nusa Tenggara Timur', 'Nusa Tenggara Timur', 14),
    ('Kalimantan Barat', 'Kalimantan Barat', 13), ('Kalimantan Tengah', 'Kalimantan Tengah', 13), ('Kalimantan Selatan', 'Kalimantan Selatan', 13),
    ('Kalimantan Timur', 'Kalimantan Timur', 13), ('Kalimantan Utara', 'Kalimantan Utara', 13),
    ('Sulawesi Utara', 'Sulawesi Utara', 12), ('Sulawesi Tengah', 'Sulawesi Tengah', 12), ('Sulawesi Selatan', 'Sulawesi Selatan', 12),
    ('Sulawesi Tenggara', 'Sulawesi Tenggara', 12), ('Gorontalo', 'Gorontalo', 12), ('Sulawesi Barat', 'Sulawesi Barat', 12),
    ('Maluku', 'Maluku', 11), ('Maluku Utara', 'Maluku Utara', 11),
    ('Papua', 'Papua', 10), ('Papua Barat', 'Papua Barat', 10), ('Papua Selatan', 'Papua Selatan', 10), ('Papua Tengah', 'Papua Tengah', 10),
    ('Papua Pegunungan', 'Papua Pegunungan', 10), ('Papua Barat Daya', 'Papua Barat Daya', 10)]
assert len(URUT) == 38

log = {r['provinsi']: r for r in csv.DictReader(open(AKAR / 'data/hb/penerima_prov.csv', encoding='utf-8'))}
alat = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(PER, encoding='utf-8')):
    if r['jenis'] == 'mesin_perahu':
        continue
    p = 'DIY' if r['provinsi'] == 'D.I. Yogyakarta' else r['provinsi']
    alat[p][r['jenis']] += {'tenda_pengungsi': 4, 'tenda_keluarga': 5, 'lampu_solar': 24}.get(r['jenis'], 1)
LK = ['selimut', 'matras', 'kasur', 'terpal', 'mss', 'family']
AK = ['mobil_rescue', 'tangki_air', 'pickup', 'truk_serbaguna', 'dapur_umum', 'motor_trail', 'perahu', 'tenda_pengungsi', 'tenda_keluarga', 'lampu_solar']
RENDUK = {'Aceh', 'Sumatera Utara', 'Sumatera Barat'}
baris, tot = [], collections.Counter()
for p, nm, tg in URUT:
    L = log[p]
    v = [int(L[k]) for k in LK] + [alat[p][k] for k in AK]
    baris.append((nm, tg, int(L['kabkota']), v))
    for i, x in enumerate(v):
        tot[i] += x
    tot['kk'] += int(L['kabkota'])
with open(AKAR / 'data/hb/bantuan_prov.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['provinsi', 'kirim_des', 'kabkota'] + LK + AK)
    for nm, tg, kk, v in baris:
        w.writerow([nm, tg, kk] + v)


def html(rows, akhir):
    o = []
    for nm, tg, kk, v in rows:
        sel = ''.join(f'<td>{fmt(x)}</td>' for x in v[:6]) + ''.join((f'<td class="a rsc">{fmt(x)}<i class="bt">*</i></td>' if k == 0 and nm in RENDUK else f'<td class="a">{fmt(x)}</td>') for k, x in enumerate(v[6:]))
        o.append(f'<tr><th>{nm}</th><td class="tg"><span>{tg} Des</span></td><td>{"1 + " + str(kk) if kk else "1"}</td>{sel}</tr>')
    if akhir:
        sel = ''.join(f'<td>{fmt(tot[i])}</td>' for i in range(16))
        o.append(f'<tr class="tot"><th>38 provinsi</th><td></td><td>38 + {tot["kk"]}</td>{sel}</tr>')
    return ''.join(o)


(F / 'lpa.html').write_text(html(baris[:19], False), encoding='utf-8')
(F / 'lpb.html').write_text(html(baris[19:], True), encoding='utf-8')
print('frag3 ok; kab/kota', tot['kk'], 'total', [tot[i] for i in range(16)])
