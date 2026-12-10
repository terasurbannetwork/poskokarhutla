"""Tiga gaya peta per pulau untuk 70 kab/kota berlevel Awas, Peringatan Dini Curah Hujan Bulanan BMKG Desember 2026.
Permintaan pemilik 8 Des 2026: "tampilinnya per pulau ... 3 style: pake pill, number dan tabel, 1 lagi eksplor".
Keluaran: peta_pil.html, peta_tabel.html, peta_label.html (dirender render.mjs).
"""
import base64, json, sys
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
TAMPIL = {'Fak Fak': 'Fakfak', 'Pangkajene Dan Kepulauan': 'Pangkep'}
PROV_PENDEK = {'Kepulauan Bangka Belitung': 'Kep. Bangka Belitung'}
MERAH, ABU, NAVY, GARIS = '#C8102E', '#DCE0E6', '#051C2C', '#C9CED4'
WL = {0: ABU, 1: '#F3D37A', 2: '#E8892F', 3: MERAH}   # sama dengan peta slide 7

# ---------------------------------------------------------------- data
baris = [l for l in (DI / 'bmkg_pdch_des26.txt').read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')]
AW, N_KAB, LV = [], 0, {}
GANTI = {'Mukomuko': 'Muko Muko', 'Kota Padangsidimpuan': 'Kota Padang Sidempuan', 'Kota Tanjungbalai': 'Kota Tanjung Balai'}
for it in ''.join(baris).split(';'):
    p, k, n = it.split('|')
    N_KAB += 1
    w_, s_, a = (int(x) for x in n.split(','))
    nm = k.replace('Kabupaten ', '')
    LV[(KODE[p], GANTI.get(nm, nm))] = 3 if a else 2 if s_ else 1 if w_ else 0
    if a:
        AW.append((KODE[p], nm, a))
N_LV = {l: sum(1 for v in LV.values() if v == l) for l in (1, 2, 3)}
assert len(AW) == 70
N_KEC = sum(r[2] for r in AW)
URUT_PROV = ['11', '12', '13', '17', '19', '36', '32', '33', '35', '51', '61', '62', '73', '92']   # barat ke timur, Banten sebelum Jawa Barat
AW.sort(key=lambda r: (URUT_PROV.index(r[0]), r[1].startswith('Kota '), r[1]))
NO = {(p, nm): i + 1 for i, (p, nm, _) in enumerate(AW)}
AKC = {(p, nm): a for p, nm, a in AW}
nama = lambda nm: TAMPIL.get(nm, nm)

geo = json.loads((REPO / 'public/data/inarisk/kab.geojson').read_text(encoding='utf-8'))
FIT = []
for f in geo['features']:
    pc, nm = f['properties']['pcode'], f['properties']['nama'].strip()
    g = f['geometry']
    FIT.append(((pc[:2], nm), g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]))
assert all(k in {x[0] for x in FIT} for k in NO)

# batas provinsi: tepi yang dipakai bersama kab/kota dari dua provinsi berbeda
import collections as _c
_E = _c.defaultdict(set)
for (pc_, _), polys in FIT:
    for poly in polys:
        r = poly[0]
        for a, b in zip(r, r[1:]):
            A = (round(a[0], 5), round(a[1], 5)); B = (round(b[0], 5), round(b[1], 5))
            _E[(A, B) if A < B else (B, A)].add(pc_)
BATAS_PROV = [e for e, v in _E.items() if len(v) > 1]
GARIS_PROV = False

# pulau: judul, provinsi, kotak (lon0, lon1, lat0, lat1), garis bagi kiri/kanan (lon) atau 'atas' untuk rel atas-bawah
PULAU = {
    'sum': ('Sumatra', ['11', '12', '13', '17', '19'], (95.0, 109.2, -5.9, 4.3), 104.0),
    'jaw': ('Jawa dan Bali', ['36', '32', '33', '35', '51'], (105.1, 115.75, -8.95, -5.85), 'atas'),
    'kal': ('Kalimantan', ['61', '62'], (108.5, 114.6, -3.4, 2.3), 111.2),
    'sul': ('Sulawesi', ['73'], (118.9, 120.75, -5.8, -3.95), 119.75),
    'pap': ('Papua', ['92'], (131.6, 135.4, -4.4, -2.3), 133.2),
}
ANG = {k: [r for r in AW if r[0] in v[1]] for k, v in PULAU.items()}
assert sum(len(v) for v in ANG.values()) == 70


class Proj:
    def __init__(self, bb, x0, y0, W, H):
        L0, L1, B0, B1 = bb
        s = min(W / (L1 - L0), H / (B1 - B0))
        self.s = s
        self.ox = x0 + (W - (L1 - L0) * s) / 2 - L0 * s
        self.oy = y0 + (H - (B1 - B0) * s) / 2 + B1 * s
        self.bb = (x0, y0, x0 + W, y0 + H)

    def __call__(self, lon, lat):
        return self.ox + lon * self.s, self.oy - lat * self.s


def gambar_peta(pr, pulau, tebal=.7, potong=None):
    """Kembalikan (svg path list, pusat kab Awas {kunci: (x,y)})."""
    x0, y0, x1, y1 = potong or pr.bb
    bawah, atas, pusat = [], [], {}
    global CINCIN_MERAH, CINCIN_DARAT, CINCIN_PULAU, CINCIN_PROV
    CINCIN_MERAH, CINCIN_DARAT, CINCIN_PULAU, CINCIN_PROV = [], [], [], []
    for kunci, polys in FIT:
        d, best = '', (0, None)
        for poly in polys:
            ring = poly[0]
            if len(ring) < 4:
                continue
            pts = [pr(*p) for p in ring]
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if max(xs) < x0 - 2 or min(xs) > x1 + 2 or max(ys) < y0 - 2 or min(ys) > y1 + 2:
                continue
            sl = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - sl[-1][0]) + abs(p[1] - sl[-1][1]) > .7:
                    sl.append(p)
            if len(sl) < 3:
                continue
            luas = (max(xs) - min(xs)) * (max(ys) - min(ys))
            if luas > best[0]:
                A = cx = cy = 0
                for i in range(len(pts) - 1):
                    c = pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
                    A += c; cx += (pts[i][0] + pts[i + 1][0]) * c; cy += (pts[i][1] + pts[i + 1][1]) * c
                best = (luas, (cx / (3 * A), cy / (3 * A)) if abs(A) > 1e-6 else (sum(xs) / len(xs), sum(ys) / len(ys)))
            d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in sl) + 'Z'
            CINCIN_DARAT.append(sl)
            CINCIN_PROV.append((kunci[0], sl))
            if kunci[0] in PULAU[pulau][1]:
                CINCIN_PULAU.append(sl)
            if kunci in NO and kunci[0] in PULAU[pulau][1]:
                CINCIN_MERAH.append(sl)
        if not d:
            continue
        if kunci in NO and kunci[0] in PULAU[pulau][1]:
            atas.append(f'<path d="{d}" fill="{MERAH}" stroke="#fff" stroke-width="{tebal}"/>')
            pusat[kunci] = best[1]
        else:
            bawah.append(f'<path d="{d}" fill="{ABU if HANYA_AWAS else WL[min(LV.get(kunci, 0), 2)]}" stroke="#fff" stroke-width="{tebal * .7}"/>')
    garis = batas_prov_raster(CINCIN_PROV, x1 - x0, y1 - y0, tebal) if GARIS_PROV else []
    return bawah + atas + garis, pusat


def batas_prov_raster(cincin, W, H, tebal, sel=1.0):
    """Garis batas provinsi: raster kode provinsi per piksel, lalu tepi antarpiksel yang beda provinsi."""
    gw, gh = int(W / sel) + 2, int(H / sel) + 2
    kode = {}
    grid = [[0] * gw for _ in range(gh)]
    for pc, ring in cincin:
        pid = kode.setdefault(pc, len(kode) + 1)
        silang = {}
        n = len(ring)
        for i in range(n):
            (xa, ya), (xb, yb) = ring[i], ring[(i + 1) % n]
            if ya == yb:
                continue
            lo, hi = (ya, yb) if ya < yb else (yb, ya)
            r0, r1 = max(0, int(lo / sel - .5) + 1), min(gh - 1, int(hi / sel - .5))
            for r in range(r0, r1 + 1):
                yc = (r + .5) * sel
                if lo <= yc < hi:
                    silang.setdefault(r, []).append(xa + (yc - ya) * (xb - xa) / (yb - ya))
        for r, xs in silang.items():
            xs.sort()
            row = grid[r]
            for i in range(0, len(xs) - 1, 2):
                c0, c1 = max(0, int(xs[i] / sel + .5)), min(gw, int(xs[i + 1] / sel + .5))
                if c1 > c0:
                    row[c0:c1] = [pid] * (c1 - c0)
    import math
    def ambil(x, y):
        c, r = int(x / sel), int(y / sel)
        return grid[r][c] if 0 <= r < gh and 0 <= c < gw else 0
    d = ''
    for pc, ring in cincin:
        pid = kode[pc]
        jalan = False
        n = len(ring)
        for i in range(n - 1):
            (xa, ya), (xb, yb) = ring[i], ring[i + 1]
            L = math.hypot(xb - xa, yb - ya)
            ok = False
            if L > 0:
                mx, my, nx, ny = (xa + xb) / 2, (ya + yb) / 2, -(yb - ya) / L, (xb - xa) / L
                for sgn in (1, -1):
                    for dd in (1.6, 3.2, 5, 8):
                        o = ambil(mx + sgn * nx * dd, my + sgn * ny * dd)
                        if o and o != pid:
                            ok = True
                            break
                    else:
                        continue
                    break
            if ok:
                d += (f'L{xb:.1f},{yb:.1f}' if jalan else f'M{xa:.1f},{ya:.1f}L{xb:.1f},{yb:.1f}')
            jalan = ok
    if not d:
        return []
    return [f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{tebal * 4.4:.1f}" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="{tebal * 2.0:.1f}" stroke-linecap="round" stroke-linejoin="round"/>']


def pin_svg(pusat, r):
    """Nomor di pusat kab, didorong bila bertumpuk, dengan garis penunjuk."""
    pos = {k: list(v) for k, v in pusat.items()}
    jarak = 2 * r + 2.5
    for _ in range(500):
        gerak = False
        ks = list(pos)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
                d = (dx * dx + dy * dy) ** .5
                if d < jarak:
                    if d < 1e-3:
                        dx, dy, d = 1.0, .3, 1.04
                    t = (jarak - d) / 2 / d
                    pos[a][0] -= dx * t; pos[a][1] -= dy * t; pos[b][0] += dx * t; pos[b][1] += dy * t
                    gerak = True
        if not gerak:
            break
    sv = []
    for k, (x, y) in pos.items():
        x0, y0 = pusat[k]
        if abs(x - x0) + abs(y - y0) > r * .8:
            sv.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{NAVY}" stroke-width="1.3"/><circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.3" fill="{NAVY}"/>')
    for k, (x, y) in pos.items():
        sv.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{NAVY}" stroke-width="1.6"/>'
                  f'<text x="{x:.1f}" y="{y + r * .38:.1f}" text-anchor="middle" class="no" style="font-size:{r * 1.05:.1f}px">{NO[k]}</text>')
    return sv


def lebar_teks(t, fs):
    return sum(.33 if c in ' il.,' else .62 if c.isupper() else .53 for c in t) * fs


def kemas_1d(ideal, ukuran, lo, hi, jarak):
    """Taruh pusat label sedekat mungkin ke ideal tanpa bertumpuk di rentang lo..hi."""
    urut = sorted(range(len(ideal)), key=lambda i: ideal[i])
    pos = [0.0] * len(ideal)
    cur = lo
    for i in urut:
        p = max(ideal[i], cur + ukuran[i] / 2)
        pos[i] = p
        cur = p + ukuran[i] / 2 + jarak
    over = cur - jarak - hi
    if over > 0:   # geser balik dari kanan
        cur = hi
        for i in reversed(urut):
            p = min(pos[i], cur - ukuran[i] / 2)
            pos[i] = p
            cur = p - ukuran[i] / 2 - jarak
    return pos


def label_teks(k, fs):
    return nama(k[1]), str(AKC[k])


def label_svg(x, y, k, fs, rata='tengah'):
    """Label: nama tebal + angka kecamatan dalam lingkaran merah. x,y = titik jangkar (tengah, kiri, atau kanan)."""
    t, n = label_teks(k, fs)
    wt = lebar_teks(t, fs)
    h = fs + 9
    wb = h  # badge
    w = wt + wb + 14
    lx = x - w / 2 if rata == 'tengah' else x if rata == 'kiri' else x - w
    return (f'<rect x="{lx:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="#fff" stroke="{NAVY}" stroke-width="1.2"/>'
            f'<text x="{lx + 9:.1f}" y="{y + fs * .36:.1f}" class="lt" style="font-size:{fs}px">{t}</text>'
            f'<circle cx="{lx + w - h / 2:.1f}" cy="{y:.1f}" r="{h / 2 - 2.5}" fill="{MERAH}"/>'
            f'<text x="{lx + w - h / 2:.1f}" y="{y + fs * .34:.1f}" text-anchor="middle" class="ln" style="font-size:{fs - 2}px">{n}</text>'), w


def ukuran_label(k, fs):
    t, _ = label_teks(k, fs)
    h = fs + 9
    return lebar_teks(t, fs) + h + 14, h


def rel_label(pr, pusat, pulau, fs, rel):
    """Label langsung di rel kiri/kanan (atau atas/bawah untuk Jawa) dengan garis penunjuk siku."""
    sv = []
    bagi = PULAU[pulau][3]
    if bagi == 'atas':
        (ax0, ay_top, ax1, ay_bot) = rel
        def mid(x):  # garis tengah Pulau Jawa pada bujur x
            lon = (x - pr.ox) / pr.s
            return pr(lon, -6.95 - (lon - 106.0) * 0.105)[1]
        h = fs + 9
        # empat lajur: atas luar, atas dalam, bawah dalam, bawah luar
        LAJUR = {('a', 0): ay_top + h / 2, ('a', 1): ay_top + h * 1.5 + 6, ('b', 1): ay_bot - h * 1.5 - 6, ('b', 0): ay_bot - h / 2}
        kursor = {k: ax0 for k in LAJUR}
        isi = {k: [] for k in LAJUR}
        xmin = min(p[0] for p in pusat.values()); xmax = max(p[0] for p in pusat.values())
        rentang = lambda x: ax0 + 70 + (x - xmin) / (xmax - xmin) * (ax1 - ax0 - 140)   # sebar ke selebar panel
        for k in sorted(pusat, key=lambda k: pusat[k][0]):
            xa, y0 = pusat[k]
            x0 = rentang(xa)
            w = ukuran_label(k, fs)[0]
            suka = 'a' if y0 < mid(xa) else 'b'
            calon = []
            for l in LAJUR:
                pos = max(x0, kursor[l] + w / 2)
                biaya = abs(pos - x0) + (0 if l[0] == suka else 60) + (0 if l[1] == 1 else 12)
                calon.append((biaya, l, pos))
            _, l, pos = min(calon)
            kursor[l] = pos + w / 2 + 6
            isi[l].append([k, pos, w])
        for l, xs in isi.items():   # geser balik bila melewati tepi kanan
            cur = ax1
            for it in reversed(xs):
                it[1] = min(it[1], cur - it[2] / 2)
                cur = it[1] - it[2] / 2 - 6
        for l, xs in isi.items():
            ly = LAJUR[l]
            for k, lx, w in xs:
                x0, y0 = pusat[k]
                ey = ly + (h / 2 if l[0] == 'a' else -h / 2)
                sv.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{lx:.1f}" y2="{ey:.1f}" stroke="{NAVY}" stroke-width="1.1"/>')
        for l, xs in isi.items():
            for k, lx, w in xs:
                x0, y0 = pusat[k]
                sv.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.6" fill="{NAVY}" stroke="#fff" stroke-width="1"/>')
                sv.append(label_svg(lx, LAJUR[l], k, fs)[0])
        return sv
    (kx, ky0, kx1, ky1) = rel  # rel kiri di x=kx (rata kanan), rel kanan di x=kx1 (rata kiri)
    sisi = {'k': [], 'n': []}
    for k, (x, y) in pusat.items():
        lon = (x - pr.ox) / pr.s
        sisi['k' if lon < bagi else 'n'].append(k)
    for s, ks in sisi.items():
        if not ks:
            continue
        h = fs + 9
        if MIRING.get(pulau) == s and len(ks) >= 4:
            sv += rel_miring([(k, pusat[k]) for k in ks], fs, ky0, ky1, MIRING_JARAK.get(pulau, 40))
            continue
        ys = kemas_1d([pusat[k][1] for k in ks], [h] * len(ks), ky0, ky1, 5)
        for k, ly in zip(ks, ys):
            x0, y0 = pusat[k]
            ex = kx if s == 'k' else kx1
            tekuk = ex + (14 if s == 'k' else -14)
            sv.append(f'<polyline points="{x0:.1f},{y0:.1f} {tekuk:.1f},{ly:.1f} {ex:.1f},{ly:.1f}" fill="none" stroke="{NAVY}" stroke-width="1.1"/>')
            sv.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.6" fill="{NAVY}" stroke="#fff" stroke-width="1"/>')
            sv.append(label_svg(ex, ly, k, fs, 'kanan' if s == 'k' else 'kiri')[0])
    return sv



MIRING = {'sum': 'k'}          # sisi rel yang mengikuti garis pantai
MIRING_JARAK = {'sum': 34}     # jarak rel dari titik terluar (px)


def rel_miring(item, fs, y_lo, y_hi, jarak):
    """Label berjajar di garis miring yang sejajar sebaran kab/kota (mengikuti garis pulau), di sisi luar (laut).
    Garis penunjuk lurus dari pusat kab ke ujung label; urutan terjaga sehingga tidak bersilang."""
    h = fs + 9
    xs = [p[0] for _, p in item]; ys = [p[1] for _, p in item]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs); syy = sum((y - my) ** 2 for y in ys); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    import math
    ang = .5 * math.atan2(2 * sxy, sxx - syy)
    dx, dy = math.cos(ang), math.sin(ang)
    if dy < 0:
        dx, dy = -dx, -dy
    nx, ny = -dy, dx            # normal ke kiri-bawah (sisi barat daya untuk pantai yang miring)
    if nx > 0:
        nx, ny = -nx, -ny
    off = max((x - mx) * nx + (y - my) * ny for x, y in zip(xs, ys)) + jarak
    bx, by = mx + nx * off, my + ny * off      # titik pangkal rel
    t_id = [(x - mx) * dx + (y - my) * dy for x, y in zip(xs, ys)]
    langkah = (h + 6) / dy
    t_lo = (y_lo + h / 2 - by) / dy
    t_hi = (y_hi - h / 2 - by) / dy
    ts = kemas_1d(t_id, [langkah] * len(t_id), t_lo, t_hi, 0)
    sv = []
    for (k, (x0, y0)), t in zip(item, ts):
        ax, ay = bx + dx * t, by + dy * t
        sv.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{NAVY}" stroke-width="1.1"/>')
        sv.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.6" fill="{NAVY}" stroke="#fff" stroke-width="1"/>')
        sv.append(label_svg(ax, ay, k, fs, 'kanan')[0])
    return sv


def rel_pantai(pusat, fs, W, H, tepi=22, jarak=16):
    """Label di laut, utara dan selatan pulau, mengikuti lekuk garis pantai. Urut barat ke timur agar garis tidak bersilang."""
    import math
    h = fs + 9
    st = 4
    atas, bawah = {}, {}
    for ring in CINCIN_PULAU:
        n = len(ring)
        for i in range(n):
            (xa, ya), (xb, yb) = ring[i], ring[(i + 1) % n]
            for c in range(int(min(xa, xb) / st), int(max(xa, xb) / st) + 1):
                atas[c] = min(atas.get(c, 1e9), ya, yb)
                bawah[c] = max(bawah.get(c, -1e9), ya, yb)
    def pantai(x0, x1, sisi):
        cs = range(int(x0 / st), int(x1 / st) + 1)
        if sisi == 'u':
            v = [atas[c] for c in cs if c in atas]
            return min(v) if v else None
        v = [bawah[c] for c in cs if c in bawah]
        return max(v) if v else None
    # sapuan barat ke timur: tiap kab masuk lajur (utara/selatan x dekat/jauh) yang paling sedikit menggeser labelnya
    kursor = {(sd, lj): tepi for sd in 'us' for lj in (0, 1)}
    hasil = {}
    for k in sorted(pusat, key=lambda k: pusat[k][0]):
        x, y = pusat[k]
        w = ukuran_label(k, fs)[0]
        a_ = pantai(x - 2, x + 2, 'u'); b_ = pantai(x - 2, x + 2, 's')
        terbaik = None
        for (sd, lj), cur in kursor.items():
            xc = max(x, cur + w / 2)
            jauh_pantai = (y - a_) if sd == 'u' else (b_ - y)
            biaya = (xc - x) * 1.0 + lj * 45 + jauh_pantai * 0.35
            if terbaik is None or biaya < terbaik[0]:
                terbaik = (biaya, sd, lj, xc)
        _, sd, lj, xc = terbaik
        kursor[(sd, lj)] = xc + w / 2 + 10
        hasil[k] = [xc, w, lj, sd]
    for sd in 'us':
        for lj in (0, 1):
            ks = sorted([k for k in hasil if hasil[k][3] == sd and hasil[k][2] == lj], key=lambda k: pusat[k][0])
            blok = []   # PAV: gabung label yang bertumpuk, tempatkan blok di rata-rata idealnya
            for k in ks:
                w = hasil[k][1]
                blok.append([[k], pusat[k][0] - w / 2, w + 10])   # (anggota, jumlah ideal kiri relatif, lebar)
                while True:
                    def kiri(bl):
                        off, tot = 0, 0
                        for m in bl[0]:
                            tot += pusat[m][0] - hasil[m][1] / 2 - off; off += hasil[m][1] + 10
                        x = tot / len(bl[0])
                        return min(max(x, tepi), W - tepi - (off - 10))
                    if len(blok) > 1 and kiri(blok[-2]) + blok[-2][2] > kiri(blok[-1]):
                        b2 = blok.pop(); blok[-1][0] += b2[0]; blok[-1][2] += b2[2]
                    else:
                        break
            for bl in blok:
                x = kiri(bl)
                for m in bl[0]:
                    hasil[m][0] = x + hasil[m][1] / 2; x += hasil[m][1] + 10
    # y tiap label mengikuti pantai di bawah/atas rentangnya (dihaluskan), lajur jauh lebih ke laut
    for k, (xc, w, laj, sd) in hasil.items():
        p = pantai(xc - w / 2 - 30, xc + w / 2 + 30, sd)
        if p is None:
            p = pusat[k][1]
        if sd == 'u':
            y = p - jarak - h / 2 - laj * (h + 7)
            y = max(y, tepi + h / 2 + (1 - laj) * (h + 7))
        else:
            y = p + jarak + h / 2 + laj * (h + 7)
            y = min(y, H - tepi - h / 2 - (1 - laj) * (h + 7))
        hasil[k].append(y)
    # lajur jauh tidak boleh menimpa lajur dekat: dorong ke laut
    for k, (xc, w, laj, sd, y) in list(hasil.items()):
        if laj != 1:
            continue
        for j, (xj, wj, lj, sj, yj) in hasil.items():
            if lj == 0 and sj == sd and abs(xc - xj) < (w + wj) / 2 + 6 and abs(y - yj) < h + 6:
                y = yj - h - 7 if sd == 'u' else yj + h + 7
        hasil[k][4] = y
    sv, ln = [], []
    for k, (xc, w, laj, sd, y) in hasil.items():
        cx, cy = pusat[k]
        ey = y + h / 2 if sd == 'u' else y - h / 2
        ex = min(max(cx, xc - w / 2 + h / 2), xc + w / 2 - h / 2)
        ln.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{NAVY}" stroke-width="1.2"/>')
        sv.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.6" fill="{NAVY}" stroke="#fff" stroke-width="1"/>')
        sv.append(label_svg(xc, y, k, fs, 'tengah')[0])
    return ln + sv


def label_dekat(pusat, fs, W, H, sel=3, cincin=None, tepi=6):
    """Label diletakkan sedekat mungkin ke kab/kotanya: tidak menutup area merah (Awas), tidak menimpa label lain,
    garis penunjuk tidak memotong label lain. Area oranye, kuning, abu, dan laut boleh tertutup."""
    import math
    gw, gh = int(W / sel) + 1, int(H / sel) + 1
    grid = [[0] * gw for _ in range(gh)]
    for ring in (cincin if cincin is not None else CINCIN_MERAH):   # rasterisasi scanline genap-ganjil
        ys_ = [p[1] for p in ring]
        r0, r1 = max(0, int(min(ys_) / sel)), min(gh - 1, int(max(ys_) / sel) + 1)
        n = len(ring)
        for r in range(r0, r1 + 1):
            yc = (r + .5) * sel
            xs_ = []
            for i in range(n):
                (xa, ya), (xb, yb) = ring[i], ring[(i + 1) % n]
                if (ya <= yc < yb) or (yb <= yc < ya):
                    xs_.append(xa + (yc - ya) * (xb - xa) / (yb - ya))
            xs_.sort()
            for i in range(0, len(xs_) - 1, 2):
                c0, c1 = max(0, int(xs_[i] / sel)), min(gw - 1, int(xs_[i + 1] / sel))
                for c in range(c0, c1 + 1):
                    grid[r][c] = 1
    I = [[0] * (gw + 1) for _ in range(gh + 1)]   # citra integral
    for r in range(gh):
        acc = 0
        for c in range(gw):
            acc += grid[r][c]
            I[r + 1][c + 1] = I[r][c + 1] + acc

    def merah(x0, y0, x1, y1):
        c0, r0 = max(0, int(x0 / sel)), max(0, int(y0 / sel))
        c1, r1 = min(gw, int(x1 / sel) + 1), min(gh, int(y1 / sel) + 1)
        if c1 <= c0 or r1 <= r0:
            return 0
        return (I[r1][c1] - I[r0][c1] - I[r1][c0] + I[r0][c0]) / ((c1 - c0) * (r1 - r0))

    def potong_kotak(p, q, b):   # Liang-Barsky
        x0, y0, x1, y1 = b
        t0, t1 = 0.0, 1.0
        dx, dy = q[0] - p[0], q[1] - p[1]
        for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
            if pp == 0:
                if qq < 0:
                    return False
            else:
                t = qq / pp
                if pp < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        return t0 < t1

    def silang(a, b, c, d):
        o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

    hasil = {}

    def taruh(k, izin_merah=0.01, lunak=False):
        """Syarat mutlak: tidak menimpa label lain, garis tidak memotong garis atau label lain, label tidak menutup garis lain."""
        cx, cy = pusat[k]
        w, h = ukuran_label(k, fs)
        lain = [(j, v) for j, v in hasil.items() if j != k]
        kotak = [v[0] for _, v in lain]
        garis = [(pusat[j], v[1]) for j, v in lain]
        terbaik = None
        for r in range(10, 560, 7):
            for a in range(0, 360, 10):
                t = math.radians(a)
                ux, uy = math.cos(t), math.sin(t)
                mx, my = cx + ux * (r + w / 2 * abs(ux)), cy + uy * (r + h / 2 * abs(uy))
                b = (mx - w / 2, my - h / 2, mx + w / 2, my + h / 2)
                if b[0] < tepi or b[1] < tepi or b[2] > W - tepi or b[3] > H - tepi:
                    continue
                if any(not (b[2] + 4 < o[0] or b[0] - 4 > o[2] or b[3] + 3 < o[1] or b[1] - 3 > o[3]) for o in kotak):
                    continue
                mf = merah(*b)
                if mf > izin_merah:
                    continue
                ex, ey = min(max(cx, b[0]), b[2]), min(max(cy, b[1]), b[3])
                langgar = (sum(potong_kotak((cx, cy), (ex, ey), o) for o in kotak) + sum(potong_kotak(p, q, b) for (p, q) in garis)
                           + sum(silang((cx, cy), (ex, ey), p, q) for (p, q) in garis))
                if langgar and not lunak:
                    continue
                skor = math.dist((cx, cy), (ex, ey)) + 3000 * mf + 2000 * langgar
                skor += sum(150 for j, (px, py) in pusat.items() if j != k and b[0] - 3 < px < b[2] + 3 and b[1] - 3 < py < b[3] + 3)
                if terbaik is None or skor < terbaik[0]:
                    terbaik = (skor, b, (ex, ey))
            if terbaik and terbaik[0] < r + 8:
                break
        if terbaik is None and izin_merah < 1:
            return taruh(k, 1.01, lunak)
        if terbaik is None and not lunak:
            return taruh(k, 1.01, True)
        return terbaik

    padat = lambda k: -sum(1 for j in pusat if math.dist(pusat[j], pusat[k]) < 110)
    for k in sorted(pusat, key=padat):
        t_ = taruh(k)
        hasil[k] = (t_[1], t_[2])
    for _ in range(3):   # perbaikan: cabut satu label, cari posisi terbaik dengan yang lain tetap
        for k in sorted(pusat, key=padat):
            t_ = taruh(k)
            if t_:
                hasil[k] = (t_[1], t_[2])
    sisa = sum(1 for i, (ka, (ba, ea)) in enumerate(hasil.items()) for kb, (bb, eb) in list(hasil.items())[i + 1:]
               if silang(pusat[ka], ea, pusat[kb], eb) or potong_kotak(pusat[ka], ea, bb) or potong_kotak(pusat[kb], eb, ba))
    print('silang tersisa', sisa)
    sv = []
    for k, (b, e) in hasil.items():
        cx, cy = pusat[k]
        sv.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="{NAVY}" stroke-width="1.2"/>')
    for k, (b, e) in hasil.items():
        cx, cy = pusat[k]
        sv.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.6" fill="{NAVY}" stroke="#fff" stroke-width="1"/>')
        sv.append(label_svg(b[0], (b[1] + b[3]) / 2, k, fs, 'kiri')[0])
    return sv

# ---------------------------------------------------------------- tata letak bersama
# kanvas 1920x1080: kepala 112, badan y=128..1036, kaki
TATA = {'sum': (44, 128, 690, 440), 'kal': (750, 128, 600, 440), 'sul': (1366, 128, 510, 214), 'pap': (1366, 354, 510, 214),
        'jaw': (44, 584, 1832, 452)}


def kepala_panel(pulau, w):
    nm = PULAU[pulau][0]
    n = len(ANG[pulau])
    kec = sum(r[2] for r in ANG[pulau])
    sub = ', '.join(PROV_PENDEK.get(PROV[p], PROV[p]) for p in PULAU[pulau][1])
    return (f'<div class="ph"><b>{nm}</b><span class="pp">{n} kab/kota</span><span class="ps">{kec} kecamatan Awas</span></div>')


b64 = lambda f: 'data:image/png;base64,' + base64.b64encode((DI / f).read_bytes()).decode()
CSS = '''@font-face{font-family:Roboto;src:url({FR});font-weight:400}
@font-face{font-family:Roboto;src:url({FM});font-weight:500}
@font-face{font-family:Roboto;src:url({FB});font-weight:700}
*{box-sizing:border-box}html,body{margin:0}
body{width:1920px;height:1080px;font-family:Roboto,sans-serif;color:#1A1A1A;background:#fff;overflow:hidden;position:relative}
.kp{height:112px;display:flex;align-items:center;gap:26px;padding:0 44px;border-bottom:4px solid NAVY}
.kp img.b{height:80px}.kp img.k{height:56px;margin-left:auto}
.kp h1{margin:0;font-size:36px;line-height:1.1;color:NAVY}.kp h1 span{color:MERAH}
.kp p{margin:6px 0 0;font-size:18.5px;color:#2E3440}
.pn{position:absolute;background:#F5F6F8;border-radius:14px;overflow:hidden}
.ph{height:40px;display:flex;align-items:center;gap:10px;padding:0 14px;background:NAVY;color:#fff}
.ph b{font-size:19px}.ph .pp{background:MERAH;border-radius:99px;padding:2px 11px;font-weight:700;font-size:15px}
.ph .ps{margin-left:auto;font-size:14.5px;opacity:.85}
.pn svg{position:absolute;left:0;top:40px}
.no{font-weight:700;fill:NAVY}.lt{font-weight:500;fill:NAVY}.ln{font-weight:700;fill:#fff}
.kk{position:absolute;left:44px;right:44px;bottom:12px;display:flex;justify-content:space-between;align-items:center;font-size:14px;color:#6B7280}
.lg{display:flex;gap:22px;align-items:center;color:#2E3440;font-size:14.5px}.lg span{display:inline-flex;align-items:center;gap:7px}
.lg i{width:20px;height:14px;border-radius:3px;display:inline-block}
.lg em{font-style:normal;width:20px;height:20px;border-radius:50%;background:MERAH;color:#fff;font-weight:700;font-size:11px;display:inline-flex;align-items:center;justify-content:center}
'''.replace('NAVY', NAVY).replace('MERAH', MERAH)
KEPALA = (f'<div class="kp"><img class="b" src="{b64("logo-bnpb.png")}" alt="Logo BNPB"><div><h1><span>70 kab/kota</span> berlevel Awas pada Peringatan Dini Curah Hujan BMKG, Desember 2026</h1>'
          f'<p>Dari {N_KAB} kab/kota yang menerima peringatan curah hujan tinggi, 70 kab/kota memiliki sedikitnya satu kecamatan berlevel Awas ({N_KEC} kecamatan)</p></div>'
          f'<img class="k" src="{b64("kris-logo.png")}" alt="Logo KRIS"></div>')


def kaki(legenda):
    return (f'<div class="kk"><span>Sumber: BMKG, Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026. Level Awas bukan status darurat. Grafis: BNPB</span>'
            f'<div class="lg">{legenda}</div></div>')


def halaman(judul, css_tambah, isi, legenda):
    return (f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>{judul}</title><style>{CSS}{css_tambah}</style></head>'
            f'<body>{KEPALA}{isi}{kaki(legenda)}</body></html>')


LG_DASAR = (f'<span><i style="background:{MERAH}"></i>Awas ({N_LV[3]})</span><span><i style="background:{WL[2]}"></i>Siaga ({N_LV[2]})</span>'
            f'<span><i style="background:{WL[1]}"></i>Waspada ({N_LV[1]})</span><span><i style="background:{ABU}"></i>Tanpa peringatan</span>')


# ================================================================ GAYA 1: PIL
HANYA_AWAS = False


def gaya_pil(hanya_awas=False):
    global HANYA_AWAS
    HANYA_AWAS = hanya_awas
    MAPW = {'sum': 280, 'kal': 300, 'sul': 180, 'pap': 210, 'jaw': 1060}
    isi = []
    for pk, (x, y, w, h) in TATA.items():
        mw, mh = MAPW[pk], h - 40
        pr = Proj(PULAU[pk][2], 8, 8, mw - 16, mh - 16)
        paths, _ = gambar_peta(pr, pk, 1.0 if pk == 'jaw' else .8)
        svg = f'<svg class="pt" viewBox="0 0 {mw} {mh}" width="{mw}" height="{mh}">' + ''.join(paths) + '</svg>'
        grup = ''
        for p in PULAU[pk][1]:
            rs = [r for r in ANG[pk] if r[0] == p]
            pil = ''.join(f'<span class="pl">{nama(nm)}<em>{a}</em></span>' for _, nm, a in rs)
            grup += f'<div class="gp"><div class="gl">{PROV_PENDEK.get(PROV[p], PROV[p])}</div><div class="gw">{pil}</div></div>'
        isi.append(f'<div class="pn" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{kepala_panel(pk, w)}{svg}'
                   f'<div class="ls {pk}" style="left:{mw}px">{grup}</div></div>')
    css = '''.pn svg.pt{-webkit-mask-image:linear-gradient(90deg,transparent,#000 26px,#000 calc(100% - 26px),transparent),linear-gradient(180deg,transparent,#000 20px,#000 calc(100% - 20px),transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
.ls{position:absolute;top:40px;right:0;bottom:0;padding:12px 14px 10px 6px;display:flex;flex-direction:column;gap:9px;overflow:hidden}
.ls.jaw{display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:row;column-gap:14px;align-content:start}
.ls:not(.jaw){gap:6px}.ls:not(.jaw) .pl{font-size:14px;line-height:18px}.ls:not(.jaw) .gw{gap:4px}
.gl{font-size:12.5px;font-weight:700;color:#6B7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px}
.gw{display:flex;flex-wrap:wrap;gap:5px}
.pl{display:inline-flex;align-items:center;gap:6px;background:MERAH;color:#fff;border-radius:99px;padding:3px 4px 3px 11px;font-weight:500;font-size:15px;line-height:20px;white-space:nowrap}
.pl em{font-style:normal;background:#fff;color:MERAH;border-radius:99px;min-width:22px;height:20px;font-weight:700;font-size:12.5px;display:inline-flex;align-items:center;justify-content:center;padding:0 5px}
'''.replace('MERAH', MERAH)
    HANYA_AWAS = False
    lg = (f'<span><i style="background:{MERAH}"></i>Awas ({N_LV[3]})</span><span><i style="background:{ABU}"></i>Lainnya</span>' if hanya_awas else LG_DASAR) + f'<span><em>4</em>Jumlah kecamatan Awas</span>'
    return halaman('70 kab/kota Awas, gaya pil', css, ''.join(isi), lg)


# ================================================================ GAYA 2: NOMOR DAN TABEL
def gaya_tabel():
    MAPW = {'sum': 330, 'kal': 250, 'sul': 170, 'pap': 210, 'jaw': 1000}
    isi = []
    for pk, (x, y, w, h) in TATA.items():
        mw, mh = MAPW[pk], h - 40
        pr = Proj(PULAU[pk][2], 10, 10, mw - 20, mh - 20)
        paths, pusat = gambar_peta(pr, pk, 1.0 if pk == 'jaw' else .8)
        r = 12 if pk == 'jaw' else 11
        svg = f'<svg class="pt" viewBox="0 0 {mw} {mh}" width="{mw}" height="{mh}">' + ''.join(paths) + ''.join(pin_svg(pusat, r)) + '</svg>'
        rows = ANG[pk]
        def tb(rs):
            body = ''
            for i, (p, nm, a) in enumerate(rs):
                sel = ''
                if i == 0 or rs[i - 1][0] != p:
                    n = sum(1 for _ in __import__('itertools').takewhile(lambda r_: r_[0] == p, rs[i:]))
                    sel = f'<td class="pv" rowspan="{n}">{PROV_PENDEK.get(PROV[p], PROV[p])}</td>'
                body += f'<tr><td class="c n">{NO[(p, nm)]}</td>{sel}<td>{nama(nm)}</td><td class="c">{a}</td></tr>'
            return (f'<table><thead><tr><th style="width:38px">No</th><th style="width:27%">Provinsi</th><th>Kab/kota</th>'
                    f'<th style="width:78px">Kecamatan Awas</th></tr></thead><tbody>{body}</tbody></table>')
        if pk == 'jaw':
            urut = [r_ for p_ in ('36', '32', '33', '35', '51') for r_ in rows if r_[0] == p_]
            tabel = f'<div class="t2">{tb(urut[:18])}{tb(urut[18:])}</div>'
        else:
            tabel = tb(rows)
        isi.append(f'<div class="pn" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{kepala_panel(pk, w)}{svg}'
                   f'<div class="tw {pk}" style="left:{mw}px">{tabel}</div></div>')
    css = '''.tw{position:absolute;top:40px;right:0;bottom:0;padding:10px 12px 8px 4px;overflow:hidden}
.t2{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}
table{width:100%;border-collapse:separate;border-spacing:0;font-size:14px;background:#fff;border-radius:8px;overflow:hidden}
th{background:NAVY;color:#fff;font-weight:700;font-size:12.5px;padding:5px 6px;text-align:center;line-height:1.1}
td{padding:0 7px;white-space:nowrap;height:19.5px;border-bottom:1px solid #E6E9EE;line-height:19px}
td.c{text-align:center}td.n{font-weight:700;color:MERAH}
td.pv{white-space:normal;background:#E8EBEF;font-weight:700;font-size:12px;color:#2E3440;line-height:1.2;vertical-align:middle;border-right:1px solid #fff;padding:2px 7px}
.sul td,.pap td{height:21px}
'''.replace('NAVY', NAVY).replace('MERAH', MERAH)
    lg = LG_DASAR + f'<span><svg width="22" height="22"><circle cx="11" cy="11" r="9.5" fill="#fff" stroke="{NAVY}" stroke-width="1.6"/><text x="11" y="15" text-anchor="middle" class="no" style="font-size:11px">7</text></svg>Nomor sesuai tabel</span>'
    return halaman('70 kab/kota Awas, gaya nomor dan tabel', css, ''.join(isi), lg)


# ================================================================ GAYA 3: LABEL LANGSUNG (eksplorasi)
def gaya_label(hanya_awas=False):
    global HANYA_AWAS, GARIS_PROV
    HANYA_AWAS = hanya_awas
    GARIS_PROV = True
    # tata letak sendiri: Jawa dominan di bawah, pulau lain di atas; label menempel di peta lewat garis penunjuk
    T = {'sum': (44, 128, 700, 450), 'kal': (758, 128, 620, 450), 'sul': (1392, 128, 484, 222), 'pap': (1392, 356, 484, 222),
         'jaw': (44, 592, 1832, 444)}
    REL = {'sum': (150, 128), 'kal': (150, 150), 'sul': (150, 120), 'pap': (120, 120)}   # lebar rel kiri, kanan
    isi = []
    for pk, (x, y, w, h) in T.items():
        H = h - 40
        fs = 14 if pk != 'jaw' else 13.5
        if pk == 'jaw':
            pr = Proj((105.1, 115.75, -9.5, -5.3), 20, 0, w - 40, H)
            paths, pusat = gambar_peta(pr, pk, 1.0, potong=(0, 0, w, H))
            lab = rel_pantai(pusat, fs, w, H)
        else:
            rl, rk = REL[pk]
            pr = Proj(PULAU[pk][2], rl + 6, 8, w - rl - rk - 12, H - 16)
            paths, pusat = gambar_peta(pr, pk, .8, potong=(0, 0, w, H))
            lab = rel_label(pr, pusat, pk, fs, (rl, 10, w - rk, H - 10))
        svg = f'<svg viewBox="0 0 {w} {H}" width="{w}" height="{H}">' + ''.join(paths) + ''.join(lab) + '</svg>'
        isi.append(f'<div class="pn" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{kepala_panel(pk, w)}{svg}</div>')
    HANYA_AWAS = GARIS_PROV = False
    lg = (f'<span><i style="background:{MERAH}"></i>Awas ({N_LV[3]})</span><span><i style="background:{ABU}"></i>Lainnya</span>' if hanya_awas else LG_DASAR) + f'<span><svg width="30" height="12"><line x1="1" y1="6" x2="29" y2="6" stroke="{NAVY}" stroke-width="2"/></svg>Batas provinsi</span><span><em>4</em>Jumlah kecamatan Awas</span>'
    return halaman('70 kab/kota Awas, gaya label langsung', '', ''.join(isi), lg)


for nm_, fn in (('pil', gaya_pil), ('label_awas', lambda: gaya_label(True)), ('tabel', gaya_tabel), ('label', gaya_label)):
    (DI / f'peta_{nm_}.html').write_text(fn(), encoding='utf-8')
print('ok', {k: len(v) for k, v in ANG.items()})
