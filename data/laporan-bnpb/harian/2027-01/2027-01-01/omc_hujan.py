"""Hujan per jam 31 Des 2026 sampai 1 Jan 2027 (WIB) di kab/kota sasaran OMC Aceh dan di Sumatera Barat, model ECMWF IFS 0,25 derajat
(Open-Meteo historical-forecast-api), rata-rata kisi 3x3 (+-0,25 derajat) di sekitar pusat kotak kab. Perkiraan model, bukan pengukuran.
Indeks h = hujan satu jam yang berakhir pukul h WIB. Keluaran kerja-010127/omc_hujan31.json ."""
import json, os, urllib.request
S = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
KAB = {'11': ['Aceh Barat', 'Nagan Raya', 'Pidie Jaya', 'Bireuen', 'Aceh Tengah', 'Aceh Selatan', 'Aceh Tenggara', 'Kota Subulussalam', 'Gayo Lues'],
       '13': ['Agam', 'Kota Padang', 'Padang Pariaman', 'Pasaman Barat', 'Kepulauan Mentawai', 'Tanah Datar']}
def pusat(g):
    cs = [p for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']) for p in poly[0]]
    return (min(c[0] for c in cs) + max(c[0] for c in cs)) / 2, (min(c[1] for c in cs) + max(c[1] for c in cs)) / 2
out = {}
for prov, daftar in KAB.items():
    fs = {f['properties']['kab']: f['geometry'] for f in json.load(open(os.path.join(AKAR, 'public', 'geo', 'kabupaten', prov + '.json'), encoding='utf-8'))['features']}
    pts = [(lo + dx, la + dy) for k in daftar for lo, la in [pusat(fs[k])] for dx in (-.25, 0, .25) for dy in (-.25, 0, .25)]
    url = ('https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=' + ','.join(f'{la:.2f}' for _, la in pts) + '&longitude=' + ','.join(f'{lo:.2f}' for lo, _ in pts)
           + '&hourly=precipitation&models=ecmwf_ifs025&start_date=2026-12-31&end_date=2027-01-01&timezone=Asia%2FJakarta')
    r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=50).read())
    for i, k in enumerate(daftar):
        b = r[i * 9:(i + 1) * 9]
        kosong = sum(x['hourly']['precipitation'][h] is None for x in b for h in range(26)); assert not kosong, (k, kosong)   # kosong bukan nol
        out[k] = [round(sum((x['hourly']['precipitation'][h] or 0) for x in b) / 9, 2) for h in range(26)]
os.makedirs(os.path.join(S, 'kerja-010127'), exist_ok=True)
json.dump({'tanggal': '2026-12-31', 'sumber': 'Open-Meteo ECMWF IFS 0.25 deg (WIB)', 'kab': out}, open(os.path.join(S, 'kerja-010127', 'omc_hujan31.json'), 'w', encoding='utf-8'), indent=1)
for k, v in out.items(): print(f'{k:20}', ' '.join(f'{x:4.1f}' for x in v))
