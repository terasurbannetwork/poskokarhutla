"""Hujan per jam 23 Des 2026 (WIB) di pusat kab sasaran OMC, model ECMWF IFS 0,25 derajat (Open-Meteo historical-forecast-api), rata-rata kisi 3x3
(+-0,25 derajat) di sekitar pusat kotak kab. Perkiraan model, bukan pengukuran. Keluaran kerja-241226/omc_hujan23.json ."""
import json, os, urllib.request
S = os.path.dirname(os.path.abspath(__file__)); AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
KAB = ['Aceh Utara', 'Aceh Jaya', 'Aceh Tamiang', 'Bireuen', 'Aceh Timur', 'Bener Meriah', 'Aceh Barat', 'Nagan Raya', 'Kota Subulussalam', 'Aceh Singkil', 'Aceh Tenggara', 'Aceh Selatan', 'Aceh Tengah']
fs = {f['properties']['kab']: f['geometry'] for f in json.load(open(os.path.join(AKAR, 'public', 'geo', 'kabupaten', '11.json'), encoding='utf-8'))['features']}
def pusat(g):
    cs = [p for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']) for p in poly[0]]
    return (min(c[0] for c in cs) + max(c[0] for c in cs)) / 2, (min(c[1] for c in cs) + max(c[1] for c in cs)) / 2
pts = [(lo + dx, la + dy) for k in KAB for lo, la in [pusat(fs[k])] for dx in (-.25, 0, .25) for dy in (-.25, 0, .25)]
url = ('https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=' + ','.join(f'{la:.2f}' for _, la in pts) + '&longitude=' + ','.join(f'{lo:.2f}' for lo, _ in pts)
       + '&hourly=precipitation&models=ecmwf_ifs025&start_date=2026-12-23&end_date=2026-12-24&timezone=Asia%2FJakarta')
r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())
out = {}
for i, k in enumerate(KAB):
    b = r[i * 9:(i + 1) * 9]
    out[k if k.startswith('Kota') else f'Kab. {k}'] = [round(sum((x['hourly']['precipitation'][h] or 0) for x in b) / 9, 1) for h in range(48)]
os.makedirs(os.path.join(S, 'kerja-241226'), exist_ok=True)
json.dump({'tanggal': '2026-12-23', 'sumber': 'Open-Meteo ECMWF IFS 0.25 deg (WIB)', 'kab': out}, open(os.path.join(S, 'kerja-241226', 'omc_hujan23.json'), 'w', encoding='utf-8'), indent=1)
print({k: max(v) for k, v in out.items()})
