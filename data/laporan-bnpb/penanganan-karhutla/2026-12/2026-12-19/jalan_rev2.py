"""Laporan Penanganan Pengendalian Karhutla 191226 Revisi 2: penanganan_otomatis.py (situs, cut-off 18.00 WIB) dengan SEMUA kawah gunung api keluar.

Pemilik 19 Des 2026 ("keluarin semua kawah"): deteksi dalam aturan.RADIUS_GUNUNG_API (3 km) dari puncak gunung api aktif mana pun
(aturan.GUNUNG_API: Semeru, Ibu, Karangetang, Lewotolok, dst.) adalah panas kawah, bukan karhutla. Memperluas Revisi 2 181226 yang hanya Semeru.
Firespot website sudah membuang gunung api (aturan cluster), jadi tidak disentuh. Hari laporan: CSV FIRMS disaring sebelum dihitung.
Hari lampau (harian30, peta_karhutla situs): sumbangan kawah per provinsi dikurangkan, selisih = satelit.hitung tanpa saring dikurangi dengan saring.

    PYTHONUTF8=1 python -X utf8 jalan_rev2.py
"""
import copy, csv, datetime as dt, io, os, sys
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import satelit, penanganan_otomatis as po
import aturan   # scripts/data, sudah di sys.path lewat satelit

D = dt.date(2026, 12, 19)
asli_csv = satelit.csv_hari
M = ('hot', 'luas', 'belum', 'padam')


def saring(teks):
    r = list(csv.reader(io.StringIO(teks)))
    if len(r) < 2: return teks
    i, j = r[0].index('latitude'), r[0].index('longitude')
    b = io.StringIO(); csv.writer(b, lineterminator='\n').writerows([r[0]] + [x for x in r[1:] if not aturan.gunung_api(float(x[i]), float(x[j]))])
    return b.getvalue()


# selisih kawah per provinsi per hari, dihitung sebelum saring dipasang
mentah = satelit.hitung(D, '18:00', 4)
satelit.csv_hari = lambda *a, **k: saring(asli_csv(*a, **k))
bersih = satelit.hitung(D, '18:00', 4)
nol = {m: [0] * 4 for m in M}
SEL = {}
for k, o in mentah['prov'].items():
    b = bersih['prov'].get(k, nol)
    for i, d in enumerate(mentah['hari']):
        for m in M:
            v = o[m][i] - b[m][i]
            assert v >= -1e-9, f'saring kawah menaikkan {m} {k} {d}: {v}'
            if v > 1e-9: SEL.setdefault(d, {}).setdefault(k, {})[m] = v
print('kawah dikeluarkan (selisih per hari per provinsi):', SEL)

asli_unduh = po.unduh


def unduh(url, ke, baru=False):
    x = asli_unduh(url, ke, baru)
    if url.endswith('/harian30.json'):
        x = copy.deepcopy(x)
        for i, d in enumerate(x['hari']):
            for k, s in SEL.get(d, {}).items():
                if k in x['prov']: x['prov'][k][i] = max(0, x['prov'][k][i] - s.get('hot', 0))
    elif url.endswith('/peta_karhutla.json'):
        x = copy.deepcopy(x)
        for i, d in enumerate(x['hari']):
            for k, s in SEL.get(d, {}).items():
                if k in x['prov']:
                    for m in ('luas', 'belum', 'padam'):
                        v = x['prov'][k][m][i]
                        if v is not None: x['prov'][k][m][i] = max(0, v - s.get(m, 0))
    return x


po.unduh = unduh
sys.argv = ['penanganan_otomatis.py', '--tanggal', D.isoformat(), '--jam', '18:00', '--out', os.path.join(S, 'Revisi 2')]
po.utama()
