"""Bangun potongan HTML berdata (frag/*.html) untuk gambar.html: grafik bulanan, komposisi provinsi, matriks, arahan.
Data dari repo (DIBI, InaRISK) dan CSV turunan deck; dijalankan sebelum gambar.mjs."""
import csv, json, collections
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
F = DI / 'frag'
F.mkdir(exist_ok=True)
WARNA = {'banjir': '#1D5FAE', 'cuaca': '#6CB7D8', 'longsor': '#D9600B'}
NAMA = {'banjir': 'Banjir', 'cuaca': 'Cuaca ekstrem', 'longsor': 'Tanah longsor'}


def fmt(x):
    return f'{x:,}'.replace(',', '.')


def ruas(j):
    return 'banjir' if 'Banjir' in j else 'longsor' if ('Longsor' in j or 'Gerakan' in j) else 'cuaca'


BASAH = ('Banjir', 'Longsor', 'Cuaca', 'Gelombang', 'Angin', 'Gerakan Tanah')
dk = json.loads((REPO / 'public/data/dibi_kejadian.json').read_text(encoding='utf-8'))
BLN = collections.defaultdict(collections.Counter)
PRV = collections.defaultdict(collections.Counter)
for x in dk['kejadian']:
    if x.get('bencana', 1) == 0 or not any(s in x['jenis'] for s in BASAH):
        continue
    n = x.get('kejadian', 1)
    BLN[x['tanggal'][:7]][ruas(x['jenis'])] += n
    if x['tanggal'] >= '2026-01-01':
        PRV[x['prov']][ruas(x['jenis'])] += n

# ---------- grafik bulanan (kolom tumpuk) ----------
NB = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
bulan = [(2025, 12)] + [(2026, m) for m in range(1, 12)]
maks = max(sum(BLN[f'{y}-{m:02d}'].values()) for y, m in bulan)
H, W = 290, 56
kol = []
for y, m in bulan:
    c = BLN[f'{y}-{m:02d}']
    tot = sum(c.values())
    hujan = m in (11, 12, 1, 2, 3)
    a1 = c['banjir'] / tot * 100 if tot else 0; a2 = a1 + (c['cuaca'] / tot * 100 if tot else 0)
    seg = f'<div class="st" style="height:{tot / maks * H:.1f}px;background:linear-gradient(to top,{WARNA["banjir"]} 0 {a1:.1f}%,{WARNA["cuaca"]} {a1:.1f}% {a2:.1f}%,{WARNA["longsor"]} {a2:.1f}% 100%)"></div>'
    lab = f'{NB[m - 1]} {str(y)[2:]}' + ('*' if (y, m) == (2026, 11) else '')
    kls = ' puncak' if (y, m) == (2025, 12) else ' kini' if (y, m) == (2026, 11) else ''
    kol.append(f'<div class="k{kls}{" hj" if hujan else ""}"><span class="t">{fmt(tot)}</span>{seg}<span class="b">{lab}</span></div>')
(F / 'bulan.html').write_text(''.join(kol), encoding='utf-8')

# ---------- komposisi provinsi (batang horizontal tumpuk) ----------
SK = {'Jawa Barat': 'Jawa Barat', 'Jawa Tengah': 'Jawa Tengah', 'Jawa Timur': 'Jawa Timur', 'Sumatera Utara': 'Sumatera Utara',
      'Nusa Tenggara Barat': 'NTB', 'Aceh': 'Aceh', 'Sulawesi Selatan': 'Sulawesi Selatan', 'Sulawesi Tengah': 'Sulawesi Tengah'}
top = sorted(PRV, key=lambda k: -sum(PRV[k].values()))[:8]
mp = max(sum(PRV[k].values()) for k in top)
br = []
for k in top:
    c = PRV[k]
    tot = sum(c.values())
    seg = ''.join(f'<i style="width:{c[r] / mp * 100:.1f}%;background:{WARNA[r]}">{c[r] if c[r] / mp > 0.1 else ""}</i>' for r in ('banjir', 'cuaca', 'longsor'))
    br.append(f'<div class="p"><span class="n">{SK.get(k, k)}</span><div class="bar">{seg}<b>{tot}</b></div></div>')
(F / 'prov.html').write_text(''.join(br), encoding='utf-8')
tot_all = sum(sum(v.values()) for v in PRV.values())
banjir_p = sum(v['banjir'] for v in PRV.values()) / tot_all * 100
(F / 'banjir_persen.html').write_text(f'{banjir_p:.1f}'.replace('.', ','), encoding='utf-8')
(F / 'legenda.html').write_text(''.join(f'<span><i style="background:{WARNA[r]}"></i>{NAMA[r]}</span>' for r in ('banjir', 'cuaca', 'longsor')), encoding='utf-8')

# ---------- matriks kapasitas lawan paparan ----------
rows = [(r['provinsi'], float(r['ikd']), float(r['terpapar'])) for r in csv.DictReader(open(AKAR / 'data/hb/matriks.csv', encoding='utf-8'))]
mx = sum(r[1] for r in rows) / len(rows)
my = sum(r[2] for r in rows) / len(rows)
X0, X1 = min(r[1] for r in rows) - 0.04, max(r[1] for r in rows) + 0.05
Y0, Y1 = -1.6, max(r[2] for r in rows) * 1.12
PW, PH = 1040, 470
px = lambda v: (v - X0) / (X1 - X0) * PW
py = lambda v: PH - (v - Y0) / (Y1 - Y0) * PH
sv = [f'<svg viewBox="0 0 {PW} {PH}" width="{PW}" height="{PH}" class="mxs">']
sv.append(f'<rect x="0" y="0" width="{px(mx):.1f}" height="{py(my):.1f}" fill="#FBE7D6"/>')
sv.append(f'<rect x="{px(mx):.1f}" y="0" width="{PW - px(mx):.1f}" height="{py(my):.1f}" fill="#DCEBF8"/>')
sv.append(f'<rect x="0" y="{py(my):.1f}" width="{px(mx):.1f}" height="{PH - py(my):.1f}" fill="#F1F3F6"/>')
sv.append(f'<rect x="{px(mx):.1f}" y="{py(my):.1f}" width="{PW - px(mx):.1f}" height="{PH - py(my):.1f}" fill="#EEF5EF"/>')
sv.append(f'<line x1="{px(mx):.1f}" y1="0" x2="{px(mx):.1f}" y2="{PH}" stroke="#6B7280" stroke-dasharray="6 5" stroke-width="1.5"/>')
sv.append(f'<line x1="0" y1="{py(my):.1f}" x2="{PW}" y2="{py(my):.1f}" stroke="#6B7280" stroke-dasharray="6 5" stroke-width="1.5"/>')
q = [('Paparan tinggi, kapasitas di bawah rerata', 14, 26, 'start', '#B4500A'), ('Paparan tinggi, kapasitas di atas rerata', px(mx) + 14, 26, 'start', '#1D5FAE'),
     ('Paparan rendah, kapasitas di bawah rerata', 14, PH - 14, 'start', '#6B7280'), ('Paparan rendah, kapasitas di atas rerata', PW - 14, PH - 14, 'end', '#2E7D5B')]
for t, x, y, a, c in q:
    sv.append(f'<text x="{x}" y="{y}" text-anchor="{a}" class="qd" fill="{c}">{t.upper()}</text>')
rawan = [r for r in rows if r[1] < mx and r[2] > my]
kuat_tinggi = [r for r in rows if r[1] >= mx and r[2] > my]
for nm, x, y in sorted(rows, key=lambda r: -r[2]):
    rr = 6 + (y ** 0.5) * 4.2
    c = '#D9600B' if (nm, x, y) in rawan else '#1D5FAE' if (nm, x, y) in kuat_tinggi else '#9AA4B2'
    sv.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="{rr:.1f}" fill="{c}" fill-opacity=".85" stroke="#fff" stroke-width="2"/>')
for nm, x, y in rows:
    rr = 6 + (y ** 0.5) * 4.2
    besar = (nm, x, y) in rawan or (nm, x, y) in kuat_tinggi
    if besar:
        kiri = (nm, x, y) in rawan
        dy = {'Sumsel': -6, 'Sulsel': 16, 'Aceh': 10, 'Riau': -2}.get(nm, 6)
        if kiri and nm == 'Sulsel':
            kiri = False
        tx = px(x) - rr - 6 if kiri else px(x) + rr + 6
        sv.append(f'<text x="{tx:.1f}" y="{py(y) + dy:.1f}" text-anchor="{"end" if kiri else "start"}" class="lb b" fill="{"#B4500A" if (nm, x, y) in rawan else "#0F3D73"}">{nm} <tspan class="v">{fmt(round(y, 1)).replace(".", ",")} jt</tspan></text>')
ikd_t = f'{mx:.2f}'.replace('.', ','); pap_t = f'{my:.1f}'.replace('.', ',')
sv.append(f'<text x="{px(mx) + 8:.1f}" y="{py(my) + 22:.1f}" class="rr">rerata IKD {ikd_t}</text>')
sv.append(f'<text x="{PW - 14}" y="{py(my) - 10:.1f}" text-anchor="end" class="rr">rerata terpapar {pap_t} juta jiwa</text>')
sv.append('</svg>')
(F / 'matriks.html').write_text(''.join(sv), encoding='utf-8')
(F / 'rawan.html').write_text(''.join(f'<li><b>{r[0]}</b><span>{fmt(round(r[2], 1)).replace(".", ",")} juta jiwa terpapar, IKD {r[1]:.2f}</span></li>'.replace('IKD 0.', 'IKD 0,') for r in sorted(rawan, key=lambda r: -r[2])), encoding='utf-8')
print('frag ok', len(rows), 'rawan', [r[0] for r in rawan], 'banjir%', round(banjir_p, 1))
