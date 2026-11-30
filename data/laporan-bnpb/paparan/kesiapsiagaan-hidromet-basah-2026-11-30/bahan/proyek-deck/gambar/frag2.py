"""Potongan data tambahan: peta kejadian per provinsi (SVG) dan daftar celah data DIBI."""
import csv, json
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
F = DI / 'frag'
fmt = lambda x: f'{x:,}'.replace(',', '.')
import sys
sys.path.insert(0, str(AKAR.parents[1] / 'scripts' / 'visual'))
sys.path.insert(0, str(AKAR.parents[1] / 'scripts'))
from peta import PROV

inf = {r['provinsi']: int(r['kejadian']) for r in csv.DictReader(open(AKAR / 'data/hb/peta_inf.csv', encoding='utf-8'))}
geo = json.loads((AKAR / 'geo/provinsi.json').read_text(encoding='utf-8'))
W, H = 1000, 400
L0, L1, B0, B1 = 94.8, 141.2, -11.2, 6.2
X = lambda lon: (lon - L0) / (L1 - L0) * W
Y = lambda lat: (B1 - lat) / (B1 - B0) * H
AMB = [30, 60, 120, 200]
WARNA = ['#DCEBF8', '#A9CBEC', '#6FA6DA', '#2F78C4', '#0F3D73']
kelas = lambda v: sum(v >= a for a in AMB)
SING = {'Sumatera Utara': 'Sumut', 'Jawa Barat': 'Jabar', 'Jawa Tengah': 'Jateng', 'Jawa Timur': 'Jatim', 'Sulawesi Selatan': 'Sulsel',
        'Sulawesi Tengah': 'Sulteng', 'Aceh': 'Aceh', 'Nusa Tenggara Barat': 'NTB', 'Kalimantan Tengah': 'Kalteng', 'Kalimantan Timur': 'Kaltim'}
POS = {'Aceh': (95, -12), 'Sumatera Utara': (105, 34), 'Jawa Barat': (-62, 34), 'Jawa Tengah': (-6, 46), 'Jawa Timur': (70, 42),
       'Sulawesi Selatan': (-8, 58), 'Sulawesi Tengah': (60, -40), 'Nusa Tenggara Barat': (40, 46), 'Kalimantan Tengah': (-30, -62), 'Kalimantan Timur': (70, -54)}
sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" class="pts">']
pusat = {}
for f in geo['features']:
    nm = PROV[f['properties']['kode']]
    v = inf.get(nm, 0)
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    d = ''
    best = (0, None)
    for poly in polys:
        ring = poly[0]
        if len(ring) < 4:
            continue
        xs = [X(p[0]) for p in ring]; ys = [Y(p[1]) for p in ring]
        luas = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if luas > best[0]:
            best = (luas, (sum(xs) / len(xs), sum(ys) / len(ys)))
        d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in zip(xs[::2] or xs, ys[::2] or ys)) + 'Z'
    pusat[nm] = best[1]
    sv.append(f'<path d="{d}" fill="{WARNA[kelas(v)]}" stroke="#fff" stroke-width=".8"/>')
URUT = sorted(POS, key=lambda n: -inf[n])
for nm in URUT:
    dx, dy = POS[nm]
    no = URUT.index(nm) + 1
    cx, cy = pusat[nm]
    tx, ty = cx + dx, cy + dy
    t = f'{SING[nm]} {fmt(inf[nm])}'
    w = len(t) * 8.2 + 16 + 26
    sv.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="#051C2C" stroke-width="1.2"/>')
    sv.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="#051C2C" stroke="#fff" stroke-width="1.2"/>')
    sv.append(f'<rect x="{tx - w / 2:.1f}" y="{ty - 13:.1f}" width="{w:.1f}" height="26" rx="13" fill="#051C2C"/>')
    sv.append(f'<circle cx="{tx - w / 2 + 14:.1f}" cy="{ty:.1f}" r="10" fill="#D9600B"/>')
    sv.append(f'<text x="{tx - w / 2 + 14:.1f}" y="{ty + 4.5:.1f}" text-anchor="middle" class="pno">{no}</text>')
    sv.append(f'<text x="{tx + 13:.1f}" y="{ty + 5.5:.1f}" text-anchor="middle" class="pl"><tspan class="pn">{SING[nm]}</tspan> {fmt(inf[nm])}</text>')
sv.append('</svg>')
(F / 'peta.html').write_text(''.join(sv), encoding='utf-8')
lab = ['&lt; 30', '30&ndash;59', '60&ndash;119', '120&ndash;199', '&ge; 200']
(F / 'peta_lgd.html').write_text(''.join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in zip(WARNA, lab)), encoding='utf-8')

# celah data DIBI
d = json.loads((REPO / 'public/data/dibi_kejadian.json').read_text(encoding='utf-8'))
jw = json.loads((REPO / 'public/data/inarisk/jiwa.json').read_text(encoding='utf-8'))
ikd = json.loads((REPO / 'public/data/inarisk/ikd.json').read_text(encoding='utf-8'))
nm = {r[0]: (r[1] or '').strip() for r in ikd['daftar'] if r[1]}
nm.update({'6208': 'Sukamara', '6209': 'Lamandau'})  # nama kosong di ikd.json; urutan kode BPS Kalteng
import re
def nn(x):
    # kode DIBI (Kemendagri) dan InaRISK (BPS) berbeda sistem, jadi dicocokkan lewat nama
    x = x.lower().replace('administrasi ', '').replace('adm. ', '').replace('kep. ', 'kepulauan ').replace('kabupaten ', '')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z ]', '', x)).strip()
B = ('Banjir', 'Longsor', 'Cuaca', 'Gelombang', 'Angin', 'Gerakan Tanah')
ada = {nn(x['kab']) for x in d['kejadian'] if x['tanggal'] >= '2026-01-01' and any(b in x['jenis'] for b in B)}
assert all(k in nm for k in jw['kab']), 'nama kab hilang'
nol = sorted([k for k in jw['kab'] if nn(nm[k]) not in ada], key=lambda k: -jw['kab'][k]['terpapar'][2])
tinggi = [k for k in nol if jw['kab'][k]['terpapar'][2] >= 100000]
out = {'nol': len(nol), 'n': len(jw['kab']), 'tinggi': len(tinggi), 'jiwa': round(sum(jw['kab'][k]['terpapar'][2] for k in tinggi) / 1e6, 1)}
(F / 'gap_nol.html').write_text(str(out['nol']), encoding='utf-8')
(F / 'gap_tinggi.html').write_text(str(out['tinggi']), encoding='utf-8')
(F / 'gap_jiwa.html').write_text(str(out['jiwa']).replace('.', ','), encoding='utf-8')
(F / 'gap_contoh.html').write_text(''.join(f'<li><b>{nm.get(k, k)}</b><span>{(str(round(jw["kab"][k]["terpapar"][2] / 1e6, 2)).replace(".", ",") + " juta") if jw["kab"][k]["terpapar"][2] >= 1e6 else fmt(round(jw["kab"][k]["terpapar"][2] / 1000)) + " ribu"} jiwa terpapar banjir</span></li>' for k in nol[:3]), encoding='utf-8')
json.dump(out, open(F / 'gap.json', 'w'))
print('frag2 ok', out)
