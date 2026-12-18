"""Hujan per jam 30 Nov 2026 di kabupaten sasaran OMC Aceh, model ECMWF IFS lewat Open-Meteo (sama dengan omc_hujan28.json laporan 30 Nov):
titik tengah poligon kabupaten (public/geo/kabupaten/11.json), WIB. Keluaran kerja-011226/omc_hujan30.json {kab: {"YYYY-MM-DDTHH:00": mm}}."""
import json, os, urllib.request

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
KAB = ['Aceh Singkil', 'Kota Subulussalam', 'Aceh Tengah', 'Bireuen', 'Aceh Utara']
HARI = '2026-11-30'


def titik_tengah(g):
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    luas = lambda r: abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r))))
    ring = max((p[0] for p in polys), key=luas)   # daratan, bukan pulau (Aceh Singkil: Kep. Banyak)
    return sum(c[1] for c in ring) / len(ring), sum(c[0] for c in ring) / len(ring)


geo = {f['properties']['kab']: f['geometry'] for f in json.load(open(os.path.join(AKAR, 'public', 'geo', 'kabupaten', '11.json'), encoding='utf-8'))['features']}
out = {}
for k in KAB:
    g = geo.get(k) or geo.get(k.replace('Kota ', ''))
    lat, lon = titik_tengah(g)
    url = (f'https://historical-forecast-api.open-meteo.com/v1/forecast?latitude={lat:.4f}&longitude={lon:.4f}&hourly=precipitation'
           f'&models=ecmwf_ifs025&start_date={HARI}&end_date={HARI}&timezone=Asia%2FJakarta')
    d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    out[k] = {t: (v or 0.0) for t, v in zip(d['hourly']['time'], d['hourly']['precipitation'])}
    print(k, f'{lat:.3f},{lon:.3f}', 'maks', max(out[k].values()), 'mm/jam')
os.makedirs(os.path.join(S, 'kerja-011226'), exist_ok=True)
json.dump(out, open(os.path.join(S, 'kerja-011226', 'omc_hujan30.json'), 'w', encoding='utf-8'), ensure_ascii=False)
