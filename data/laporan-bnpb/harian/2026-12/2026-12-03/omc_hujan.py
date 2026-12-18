"""Hujan per jam 2 Des 2026 (WIB) di kabupaten sasaran OMC Aceh dan Sumut, model ECMWF IFS lewat Open-Meteo, format sama dengan
harian/2026-12/2026-12-02/kerja-021226/omc_hujan01.json ({tanggal, sumber, kab: {nama: [24 nilai mm/jam]}}). Titik = titik tengah poligon
daratan terbesar kabupaten (public/geo/kabupaten/11.json dan 12.json)."""
import json, os, urllib.request

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
HARI = '2026-12-02'
KAB = {   # nama tampil di omc_buat.py -> (berkas provinsi, nama di geo)
    'Kab. Pidie': ('11', 'Pidie'), 'Kab. Pidie Jaya': ('11', 'Pidie Jaya'), 'Kab. Bireuen': ('11', 'Bireuen'),
    'Kab. Aceh Singkil': ('11', 'Aceh Singkil'), 'Kota Subulussalam': ('11', 'Kota Subulussalam'),
    'Kab. Samosir': ('12', 'Samosir'), 'Kab. Humbang Hasundutan': ('12', 'Humbang Hasundutan'), 'Kab. Toba': ('12', 'Toba'),
    'Kab. Dairi': ('12', 'Dairi'), 'Kab. Tapanuli Utara': ('12', 'Tapanuli Utara'),
}


def titik_tengah(g):
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    luas = lambda r: abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r))))
    ring = max((p[0] for p in polys), key=luas)
    return sum(c[1] for c in ring) / len(ring), sum(c[0] for c in ring) / len(ring)


geo = {}
for pv in ('11', '12'):
    for f in json.load(open(os.path.join(AKAR, 'public', 'geo', 'kabupaten', f'{pv}.json'), encoding='utf-8'))['features']:
        geo[(pv, f['properties']['kab'])] = f['geometry']
out = {}
for nama, (pv, k) in KAB.items():
    g = geo.get((pv, k)) or geo.get((pv, k.replace('Kota ', ''))) or next(v for (p, n), v in geo.items() if p == pv and n.startswith(k))
    lat, lon = titik_tengah(g)
    url = (f'https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={lat:.4f}&longitude={lon:.4f}&hourly=precipitation'
           f'&models=ecmwf_ifs025&start_date={HARI}&end_date={HARI}&timezone=Asia%2FJakarta')
    d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    out[nama] = [v or 0.0 for v in d['hourly']['precipitation']][:24]
    print(nama, f'{lat:.3f},{lon:.3f}', 'maks', max(out[nama]), 'mm/jam')
os.makedirs(os.path.join(S, 'kerja-031226'), exist_ok=True)
json.dump({'tanggal': HARI, 'sumber': 'Open-Meteo ECMWF IFS 0,25 derajat, per jam WIB', 'kab': out},
          open(os.path.join(S, 'kerja-031226', 'omc_hujan02.json'), 'w', encoding='utf-8'), ensure_ascii=False)
