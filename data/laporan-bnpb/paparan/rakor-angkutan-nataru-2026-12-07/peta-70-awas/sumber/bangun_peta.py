"""Peta satu lembar 70 kab/kota berlevel Awas, Peringatan Dini Curah Hujan Bulanan BMKG Desember 2026.
Permintaan Bang Ghozi (8 Des 2026): peta ke-70 kab/kota dari slide 7 paparan Rakor Angkutan Nataru 071226, satu lembar, untuk difoto dan ditayangkan TV.
Data sama dengan slide 7: bmkg_pdch_des26.txt (salinan dari proyek-nataru-angkutan-071226/data/nt).
Jalankan: python bangun_peta.py  lalu  node render.mjs
"""
import base64, json
from pathlib import Path

DI = Path(__file__).resolve().parent
REPO = DI.parents[5]
PROV = {'11': 'Aceh', '12': 'Sumatera Utara', '13': 'Sumatera Barat', '14': 'Riau', '15': 'Jambi', '16': 'Sumatera Selatan', '17': 'Bengkulu',
        '18': 'Lampung', '19': 'Kepulauan Bangka Belitung', '21': 'Kepulauan Riau', '31': 'DKI Jakarta', '32': 'Jawa Barat', '33': 'Jawa Tengah',
        '34': 'Daerah Istimewa Yogyakarta', '35': 'Jawa Timur', '36': 'Banten', '51': 'Bali', '52': 'Nusa Tenggara Barat', '53': 'Nusa Tenggara Timur',
        '61': 'Kalimantan Barat', '62': 'Kalimantan Tengah', '63': 'Kalimantan Selatan', '64': 'Kalimantan Timur', '65': 'Kalimantan Utara',
        '71': 'Sulawesi Utara', '72': 'Sulawesi Tengah', '73': 'Sulawesi Selatan', '74': 'Sulawesi Tenggara', '75': 'Gorontalo', '76': 'Sulawesi Barat',
        '81': 'Maluku', '82': 'Maluku Utara', '91': 'Papua', '92': 'Papua Barat', '93': 'Papua Selatan', '94': 'Papua Tengah', '95': 'Papua Pegunungan',
        '96': 'Papua Barat Daya'}
KODE = {v: k for k, v in PROV.items()}
JB = ('31', '32', '33', '34', '35', '36', '51')
TAMPIL = {'Fak Fak': 'Fakfak', 'Pangkajene Dan Kepulauan': 'Pangkajene dan Kep.'}

# ---------------------------------------------------------------- data BMKG
baris = [l for l in (DI / 'bmkg_pdch_des26.txt').read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')]
AW = []   # (kodeprov, nama peta, jumlah kecamatan Awas)
N_KAB = 0
for it in ''.join(baris).split(';'):
    p, k, n = it.split('|')
    N_KAB += 1
    nm = k.replace('Kabupaten ', '')
    nm = {'Mukomuko': 'Muko Muko', 'Kota Padangsidimpuan': 'Kota Padang Sidempuan', 'Kota Tanjungbalai': 'Kota Tanjung Balai'}.get(nm, nm)
    a = int(n.split(',')[2])
    if a:
        AW.append((KODE[p], nm, a))
assert len(AW) == 70, len(AW)
N_KEC = sum(a for *_, a in AW)
# urut barat ke timur: kode provinsi, lalu kabupaten sebelum kota, lalu abjad
AW.sort(key=lambda r: (r[0], r[1].startswith('Kota '), r[1]))
NO = {(p, nm): i + 1 for i, (p, nm, _) in enumerate(AW)}
AKC = {(p, nm): a for p, nm, a in AW}

geo = json.loads((REPO / 'public/data/inarisk/kab.geojson').read_text(encoding='utf-8'))
cocok = {(f['properties']['pcode'][:2], f['properties']['nama'].strip()) for f in geo['features']}
hilang = [k for k in NO if k not in cocok]
assert not hilang, hilang

MERAH, ABU, NAVY = '#C8102E', '#DCE0E6', '#051C2C'


def peta(L0, L1, B0, B1, W, H, nomor, tebal, r):
    X = lambda lon: (lon - L0) / (L1 - L0) * W
    Y = lambda lat: (B1 - lat) / (B1 - B0) * H
    bawah, atas, label = [], [], []
    for f in geo['features']:
        pc, nm = f['properties']['pcode'], f['properties']['nama'].strip()
        kunci = (pc[:2], nm)
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        d, best = '', (0, None)
        for poly in polys:
            ring = poly[0]
            if len(ring) < 4:
                continue
            xs = [X(p[0]) for p in ring]; ys = [Y(p[1]) for p in ring]
            if max(xs) < -5 or min(xs) > W + 5 or max(ys) < -5 or min(ys) > H + 5:
                continue
            luas = (max(xs) - min(xs)) * (max(ys) - min(ys))
            if luas > best[0]:
                # pusat berbobot luas (rumus poligon), jatuh di dalam daratan untuk bentuk biasa
                A = cx = cy = 0
                for i in range(len(xs) - 1):
                    c = xs[i] * ys[i + 1] - xs[i + 1] * ys[i]
                    A += c; cx += (xs[i] + xs[i + 1]) * c; cy += (ys[i] + ys[i + 1]) * c
                best = (luas, (cx / (3 * A), cy / (3 * A)) if abs(A) > 1e-6 else (sum(xs) / len(xs), sum(ys) / len(ys)))
            d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in zip(xs, ys)) + 'Z'
        if not d:
            continue
        if kunci in NO:
            atas.append(f'<path d="{d}" fill="{MERAH}" stroke="#fff" stroke-width="{tebal}"/>')
            if nomor(pc) and best[1]:
                label.append((NO[kunci], best[1]))
        else:
            bawah.append(f'<path d="{d}" fill="{ABU}" stroke="#fff" stroke-width="{tebal}"/>')
    sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">'] + bawah + atas
    return sv, X, Y, label


def pin(sv, label, r, geser=None):
    """Nomor di pusat kab; yang bertumpuk didorong menjauh satu sama lain, dengan garis penunjuk ke pusat asal."""
    geser = geser or {}
    asal = {no: (x, y) for no, (x, y) in label}
    pos = {no: [x + geser.get(no, (0, 0))[0], y + geser.get(no, (0, 0))[1]] for no, (x, y) in label}
    jarak = 2 * r + 3
    for _ in range(400):
        gerak = False
        ks = list(pos)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
                d = (dx * dx + dy * dy) ** .5
                if d < jarak:
                    if d < 1e-3:
                        dx, dy, d = 1.0, 0.3, 1.04
                    t = (jarak - d) / 2 / d
                    pos[a][0] -= dx * t; pos[a][1] -= dy * t; pos[b][0] += dx * t; pos[b][1] += dy * t
                    gerak = True
        if not gerak:
            break
    for no in pos:
        x0, y0 = asal[no]; x, y = pos[no]
        if abs(x - x0) + abs(y - y0) > r * .8:
            sv.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{NAVY}" stroke-width="1.3"/>')
            sv.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.4" fill="{NAVY}"/>')
    for no, (x, y) in pos.items():
        sv.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{NAVY}" stroke-width="1.6"/>')
        sv.append(f'<text x="{x:.1f}" y="{y + r * .38:.1f}" text-anchor="middle" class="no" style="font-size:{r * 1.05:.1f}px">{no}</text>')


# geser pin agar tidak bertumpuk (px peta); diisi sesudah dilihat
GESER_NAS = json.loads((DI / 'geser_nas.json').read_text()) if (DI / 'geser_nas.json').exists() else {}
GESER_JB = json.loads((DI / 'geser_jb.json').read_text()) if (DI / 'geser_jb.json').exists() else {}
GESER_NAS = {int(k): v for k, v in GESER_NAS.items()}
GESER_JB = {int(k): v for k, v in GESER_JB.items()}

# peta nasional (luar Jawa-Bali bernomor)
WN, HN = 1100, 420
sv, X, Y, lb = peta(94.6, 141.2, -11.0, 6.2, WN, HN, lambda pc: pc[:2] not in JB, .45, 11)
sv.append(f'<rect x="{X(105.0):.1f}" y="{Y(-5.7):.1f}" width="{X(115.8) - X(105.0):.1f}" height="{Y(-8.9) - Y(-5.7):.1f}" fill="none" stroke="{NAVY}" stroke-width="1.6" stroke-dasharray="5 4"/>')
sv.append(f'<text x="{X(110.4):.1f}" y="{Y(-8.9) + 18:.1f}" text-anchor="middle" class="kt">Diperbesar di bawah</text>')
pin(sv, lb, 11, GESER_NAS)
sv.append('</svg>')
PETA_NAS = ''.join(sv)

# sisipan Jawa-Bali (bernomor)
WJ, HJ = 1100, 360
sv, X, Y, lb = peta(105.0, 115.8, -9.05, -5.52, WJ, HJ, lambda pc: pc[:2] in JB, .9, 12.5)
pin(sv, lb, 12.5, GESER_JB)
sv.append('</svg>')
PETA_JB = ''.join(sv)
(DI / '_pusat.json').write_text(json.dumps({'nas': [], 'jb': [(n, [round(c) for c in p]) for n, p in lb]}), encoding='utf-8')

# daftar per provinsi
blok = []
for p in dict.fromkeys(r[0] for r in AW):
    isi = ''.join(f'<li><i>{NO[(q, nm)]}</i><span>{TAMPIL.get(nm, nm)}</span><em>{a}</em></li>' for q, nm, a in AW if q == p)
    n = sum(1 for r in AW if r[0] == p)
    blok.append(f'<div class="pv"><h4>{PROV[p].replace("Kepulauan ", "Kep. ")}<b>{n}</b></h4><ul>{isi}</ul></div>')

b64 = lambda f: 'data:image/png;base64,' + base64.b64encode((DI / f).read_bytes()).decode()
FONT = REPO.parent / 'x'
html = f'''<!doctype html><html lang="id"><head><meta charset="utf-8"><title>70 kab/kota berlevel Awas, BMKG Desember 2026</title><style>
@font-face{{font-family:Roboto;src:url({{FR}});font-weight:400}}
@font-face{{font-family:Roboto;src:url({{FM}});font-weight:500}}
@font-face{{font-family:Roboto;src:url({{FB}});font-weight:700}}
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{width:1920px;height:1080px;font-family:Roboto,sans-serif;color:#1A1A1A;background:#fff;overflow:hidden}}
.kp{{height:118px;display:flex;align-items:center;gap:26px;padding:0 44px;border-bottom:4px solid {NAVY}}}
.kp img.b{{height:84px}}.kp img.k{{height:58px;margin-left:auto}}
.kp h1{{margin:0;font-size:38px;line-height:1.1;color:{NAVY}}}.kp h1 span{{color:{MERAH}}}
.kp p{{margin:6px 0 0;font-size:19px;color:#2E3440}}
.isi{{display:grid;grid-template-columns:1100px 1fr;gap:28px;padding:16px 44px 0}}
.pt{{position:relative}}.pt .lbl{{position:absolute;left:0;font-size:15px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:{NAVY}}}
.pt svg{{display:block}}.no{{font-weight:700;fill:{NAVY}}}.kt{{font-size:13px;fill:{NAVY};font-weight:500}}
.jb{{margin-top:6px;border-top:1.5px solid #C9CED4;padding-top:8px}}
.lg{{display:flex;justify-content:center;align-items:center;gap:30px;font-size:17px;color:#2E3440;margin-top:8px}}
.lg span{{display:inline-flex;align-items:center;gap:9px}}.lg i{{width:26px;height:18px;border-radius:4px;display:inline-block}}
.lg .pn{{width:24px;height:24px;border-radius:50%;border:1.6px solid {NAVY};font-style:normal;font-weight:700;font-size:12px;display:inline-flex;align-items:center;justify-content:center;color:{NAVY}}}
.dt{{column-count:3;column-gap:16px;column-fill:auto;height:880px}}
.pv{{break-inside:avoid;margin-bottom:10px}}
.pv h4{{margin:0 0 3px;font-size:14.5px;color:#fff;background:{NAVY};border-radius:7px;padding:4px 10px;display:flex;justify-content:space-between}}
.pv h4 b{{background:{MERAH};border-radius:99px;padding:0 9px;font-size:14px;line-height:20px}}
.pv ul{{list-style:none;margin:0;padding:0}}
.pv li{{display:flex;align-items:center;gap:8px;font-size:14.5px;line-height:21px;padding:0 4px;border-bottom:1px solid #E6E9EE}}
.pv li i{{font-style:normal;font-weight:700;color:{MERAH};width:22px;text-align:right;font-size:14px}}
.pv li span{{flex:1}}.pv li em{{font-style:normal;color:#6B7280;font-size:13.5px}}
.kk{{position:absolute;left:44px;right:44px;bottom:14px;display:flex;justify-content:space-between;font-size:14px;color:#6B7280}}
</style></head><body>
<div class="kp"><img class="b" src="{b64('logo-bnpb.png')}" alt="Logo BNPB"><div><h1><span>70 kab/kota</span> berlevel Awas pada Peringatan Dini Curah Hujan BMKG, Desember 2026</h1>
<p>Dari {N_KAB} kab/kota yang menerima peringatan curah hujan tinggi, 70 kab/kota memiliki sedikitnya satu kecamatan berlevel Awas ({N_KEC} kecamatan)</p></div>
<img class="k" src="{b64('kris-logo.png')}" alt="Logo KRIS"></div>
<div class="isi"><div>
 <div class="pt">{PETA_NAS}</div>
 <div class="pt jb"><div class="lbl" style="top:10px">Jawa dan Bali</div>{PETA_JB}</div>
 <div class="lg"><span><i style="background:{MERAH}"></i>Kab/kota berlevel Awas</span><span><i style="background:{ABU}"></i>Kab/kota lain</span><span><em class="pn">12</em>Nomor sesuai daftar di kanan</span></div>
</div>
<div class="dt">{''.join(blok)}</div></div>
<div class="kk"><span>Sumber: BMKG, Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026. Angka abu-abu di daftar menunjukkan jumlah kecamatan berlevel Awas. Level Awas bukan status darurat.</span><span>Grafis: BNPB</span></div>
</body></html>'''
(DI / 'peta.html').write_text(html, encoding='utf-8')
print('kab peringatan', N_KAB, 'awas', len(AW), 'kec awas', N_KEC)
