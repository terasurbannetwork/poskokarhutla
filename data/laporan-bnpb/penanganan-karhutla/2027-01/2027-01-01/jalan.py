"""Laporan Penanganan Pengendalian Karhutla 010127 Revisi 1, cut-off 18.00 WIB: penanganan_otomatis.py mode bawaan (situs segar 1 Jan 19.00 WIB).

Dijalankan di kontainer awan tanpa kunci FIRMS dan tanpa deck.py, jadi tiga sumber diganti, rumusnya tidak:
- hari laporan: CSV publik FIRMS 7 hari (kawasan SouthEast_Asia + Australia_NewZealand, kotak dan penyaring generator), tanpa kunci.
  Hari UTC sebelum 25 Des tidak ada di berkas publik; hanya menyentuh jendela cluster firespot 7 hari untuk kolom lampau (kolom lampau dari situs).
- hujan: data/fwi.json situs (Open-Meteo yang sama, rumus harian.siang yang sama); kuota harian Open-Meteo alamat ini habis.
- bingkai: bingkai_salin.py.

    python3 jalan.py            # SEGAR=1 menarik ulang CSV publik
"""
import csv, datetime as dt, io, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path[:0] = [S, G]; os.chdir(G)
import bingkai_salin, cuaca_riwayat, lewat_deck, satelit, segar_situs
import penanganan_otomatis as po

D = dt.date(2027, 1, 1)
OUT = os.path.join(S, 'Revisi 1'); MENTAH = os.path.join(satelit.CACHE, 'publik-' + D.isoformat()); os.makedirs(MENTAH, exist_ok=True)
DASAR = 'https://firms.modaps.eosdis.nasa.gov/data/active_fire/'
BERKAS = {'MODIS_NRT': 'modis-c6.1/csv/MODIS_C6_1', 'VIIRS_SNPP_NRT': 'suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2',
          'VIIRS_NOAA20_NRT': 'noaa-20-viirs-c2/csv/J1_VIIRS_C2', 'VIIRS_NOAA21_NRT': 'noaa-21-viirs-c2/csv/J2_VIIRS_C2'}
YAKIN = {'low': 'l', 'nominal': 'n', 'high': 'h'}; SAT = {'T': 'Terra', 'A': 'Aqua'}   # sandi berkas publik -> sandi API


def ambil(url, ke, segar=False):
    if segar or not os.path.exists(ke):
        b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read(); open(ke, 'wb').write(b)
    return open(ke, encoding='utf-8').read()


def publik(x):
    src, kw = x; n = f'{BERKAS[src]}_{kw}_7d.csv'
    t = ambil(DASAR + n, os.path.join(MENTAH, os.path.basename(n)), bool(os.environ.get('SEGAR')))
    assert t.startswith('latitude'), (n, t[:60]); return src, list(csv.DictReader(io.StringIO(t))), t.splitlines()[0]


x0, y0, x1, y1 = map(float, satelit.PK.BBOX.split(','))
PER, KEPALA, lihat = {}, {}, set()
with ThreadPoolExecutor(4) as ex:
    for src, baris, kepala in ex.map(publik, [(s, k) for s in BERKAS for k in ('SouthEast_Asia', 'Australia_NewZealand')]):
        KEPALA[src] = kepala.split(',')
        for r in baris:
            k = (src, r['latitude'], r['longitude'], r['acq_date'], r['acq_time'])
            if k in lihat or not (x0 <= float(r['longitude']) <= x1 and y0 <= float(r['latitude']) <= y1): continue
            lihat.add(k); r['confidence'] = YAKIN.get(r['confidence'], r['confidence']); r['satellite'] = SAT.get(r['satellite'], r['satellite'])
            PER.setdefault((src, r['acq_date']), []).append(r)
AWAL = min(d for _, d in PER); tanpa = set()


def csv_hari(src, u, cutoff=None, kunci=None, segar=False):
    u = u.isoformat()
    if u < AWAL and u not in tanpa: tanpa.add(u); print('hari UTC di luar berkas publik FIRMS 7 hari:', u)
    f = io.StringIO(); w = csv.DictWriter(f, KEPALA[src]); w.writeheader(); w.writerows(PER.get((src, u), [])); return f.getvalue()


for (src, u) in [(s, D - dt.timedelta(days=i)) for s in BERKAS for i in range(2)]:   # pembaca lintasan membaca cache/raw
    open(os.path.join(satelit.CACHE, f'{src}-{u}.csv'), 'w').write(csv_hari(src, u))
satelit.csv_hari, satelit.kunci_firms = csv_hari, lambda kunci=None: 'publik'
_tunggu = segar_situs.tunggu_lintasan
KURANG = []


def tunggu(D_, jam, tarik, **_):   # berkas publik ditarik ulang lewat SEGAR=1, bukan ditunggu di sini
    KURANG[:] = _tunggu(D_, jam, tarik, maks=0); return list(KURANG)


def bingkai(nama, *a, susun=(), **k):
    """Lintasan siang yang belum terbit di FIRMS disebut di baris Sumber kedua halaman: hotspot hari ini belum lengkap."""
    sat = list(dict.fromkeys(next(n for n in ('NOAA-20', 'NOAA-21', 'Aqua') if n in x) for x in KURANG))
    if sat:
        for b, pola in zip(susun, ('; lintasan siang {} belum terbit', '; siang {} belum terbit')): b['sumber'] += pola.format(' dan '.join(sat))
    return bingkai_salin.bingkai(nama, *a, susun=susun, **k)


segar_situs.tunggu_lintasan = tunggu
F = json.loads(ambil('https://centurisk97.id/data/fwi.json', os.path.join(MENTAH, 'fwi.json'), bool(os.environ.get('SEGAR')))); assert F['hari_ini'] == D.isoformat()


def cuaca(awal, akhir, bn=None):
    prov = {(a, b): p for a, b, p in cuaca_riwayat.H.grid_darat(cuaca_riwayat.Wilayah())}; out = {}
    for g in F['grid']:
        for h in g['hari']:
            if str(awal) <= h['tgl'] <= str(akhir) and (g['lat'], g['lon']) in prov:
                out.setdefault(h['tgl'], {})[(g['lat'], g['lon'])] = {'prov': prov[(g['lat'], g['lon'])], 'fwi': h['fwi'], 'dc': h.get('dc'), 'hujan': h.get('hujan'), 'ws': h['ws']}
    return out


if __name__ == '__main__':
    cuaca_riwayat.hitung = cuaca; lewat_deck.bingkai = bingkai
    sys.argv = ['penanganan_otomatis.py', '--tanggal', D.isoformat(), '--jam', '18:00', '--out', OUT]
    po.utama()
