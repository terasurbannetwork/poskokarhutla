"""Diagram berurutan PERSIS INPUT; data yang salah dibetulkan lewat BETUL (pemilik 22 Des 2026: "urutannya aja yang disesuain, kalau ada data yang ga bener, benerin"). Sel tabel dan kalimat disalin dari data/nt/asal.txt, tanpa hitung ulang.
Hanya format angka (titik ribuan) dan salah ketik huruf yang dirapikan."""
import json
import re
from PIL import ImageFont
from pathlib import Path
DI = Path(__file__).resolve().parent
SL = [''] + re.split(r'## Slide \d+\n', (DI.parent / 'data/nt/asal.txt').read_text(encoding='utf-8'))[1:]
FB = ImageFont.truetype(str(DI.parents[1] / 'fonts/Roboto-Bold.ttf'), 15)
ik = lambda n: f'<svg class="ik"><use href="#i-{n}"/></svg>'
KETIK = {'Kota Lhoukseumawe': 'Kota Lhokseumawe', 'masih masih': 'masih', 'diprroses': 'diproses', 'mengakibatkan berpengaruh': 'berpengaruh'}


def rapi(s):
    for a, b in KETIK.items():
        s = s.replace(a, b)
    return s


def ang(x):
    x = x.strip()
    if re.fullmatch(r'\d+\.00', x):
        return x[:-3] + ',00'
    return f'{int(re.sub("[.,]", "", x)):,}'.replace(',', '.') if re.fullmatch(r'[\d.,]+', x) else x


# (slide input, daerah, kolom ke-): (nilai input, nilai betul)
BETUL = {(3, 'Sumatera Barat', 4): ('23.940.000.000', '25.350.000.000'), (3, 'Sumatera Barat', 8): ('23.940.000.000', '25.350.000.000'),
         (8, 'Aceh Tengah', 2): ('2.100.000.000', '5.600.000.000'), (8, 'Aceh Timur', 2): ('32.900.000.000', '29.400.000.000'),
         (9, 'Aceh Timur', 5): ('390', '346'), (9, 'Pidie Jaya', 5): ('11', '76'), (12, 'Langsa', 3): ('49', '-49'),
         (12, 'Tapanuli Utara', 2): ('81', '86'), (12, 'Tapanuli Utara', 3): ('11', '6'), (12, 'Tapanuli Tengah', 2): ('86', '81'), (12, 'Tapanuli Tengah', 3): ('872', '877')}


def betul(i, r):
    for (a, b, k), (lama, baru) in BETUL.items():
        if a == i and r[0] == b and not (i == 3 and len(r) < 9):
            assert r[k] == lama, (i, r)
            r[k] = baru
    return r


nama = lambda x: rapi(x).title() if x.isupper() else rapi(x)


def tabel(i):
    """Daftar tabel di slide i: [(baris, total)], sel apa adanya."""
    kel, o = [], []
    for l in SL[i].splitlines():
        c = [x.strip() for x in l.split('\t')]
        if re.fullmatch(r'\d+', c[0]) and len(c) >= 4:
            o.append(betul(i, [nama(c[1])] + [ang(x) for x in c[2:]]))
        elif c[0] in ('TOTAL', 'JUMLAH') and o:
            kel.append((o, [c[0].capitalize()] + [ang(x) for x in c[2 if c[1] == '' else 1:]])); o = []
        elif c[0].startswith('TOTAL 3'):
            kel[-1] += (['Total 3 Provinsi'] + [ang(x) for x in c[2 if c[1] == '' else 1:]],)
    return kel


def teks(i, awal):
    r = [x.strip() for x in SL[i].splitlines() if x.strip().startswith(awal)]
    assert len(r) == 1, (i, awal, len(r))
    return rapi(r[0]).rstrip(';.') + '.'


def tb(t, kepala, lebar=None, tebal=(), batang=None, pecah=None):
    if lebar:
        lebar = (4, lebar[0] - 4) + tuple(lebar[1:])
    kepala = kepala.replace('<tr>', '<tr><th rowspan="2">No</th>' if 'rowspan' in kepala else '<tr><th>No</th>', 1)
    w = f'<colgroup>{"".join(f"<col style=width:{x}%>" for x in lebar)}</colgroup>' if lebar else ''
    n = len(t[0][0])
    num = lambda x: 0 if x == '-' else int(x.replace('.', '').replace(',', ''))
    mx = max(num(r[batang]) for r in t[0]) if batang else 1

    def sel(r, isi=True):
        o = ''
        for j, x in enumerate(r[1:], 1):
            k = ' z' if x in ('0', '-') else ''
            y = f'<b>{x}</b>' if j in tebal else x
            if isi and j == batang:
                v = max(num(x), 0) / mx * 100
                if pecah:
                    a, b = (num(r[q]) / mx * 100 for q in pecah)
                    bl = f'<i class="p" style="width:{a:.1f}%"></i><i style="width:{b:.1f}%"></i>'
                else:
                    bl = f'<i style="width:{max(v, 1.5 if v else 0):.1f}%"></i>'
                y = f'<div class="bl4">{"<u>" + bl + "</u>" if v else ""}{y}</div>'
            o += f'<td class="r{k}">{y}</td>'
        return o
    for r in t[0]:
        assert len(r) == n, r
    b = ''.join(f'<tr><td class="no">{k}</td><td class="lk"><b>{r[0]}</b></td>{sel(r)}</tr>' for k, r in enumerate(t[0], 1))
    for r in t[1:]:
        assert len(r) == n, r
        b += f'<tr class="tot"><td colspan="2">{r[0]}</td>{sel(r, False)}</tr>'
    return f'<table class="tb pd2">{w}<thead>{kepala}</thead><tbody>{b}</tbody></table>'


F = {}


def fig(id_, isi):
    F[id_] = f'<div class="fig" id="{id_}" style="width:1500px;height:620px">{isi}</div>'


def foto(f, k):
    return f'<figure><img src="{{IMG:{f}}}"><figcaption>{k}</figcaption></figure>'


GEO = json.loads(Path('D:/Project/Work/BNPB/poskokarhutla/public/data/inarisk/kab.geojson').read_text(encoding='utf-8'))['features']
BAKU = {'Batubara': 'Batu Bara', 'Langsa': 'Kota Langsa'}
RAMP = ['#FBE3CF', '#F7C79E', '#EE9A55', '#D9600F', '#9A3D00']


def peta(kode, d, W, H, n=6):
    d = {BAKU.get(k.replace('Kab. ', ''), k.replace('Kab. ', '')): v for k, v in d.items()}
    ring = lambda f: [p[0] for p in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']])]
    nm = lambda f: f['properties']['nama'].strip()
    ada = {nm(f) for f in GEO if f['properties']['pcode'][:2] == kode}
    assert not set(d) - ada, (set(d) - ada, ada)
    pt = [p for f in GEO if f['properties']['pcode'][:2] == kode and nm(f) in d for r in ring(f) for p in r]
    L0, L1, B0, B1 = min(p[0] for p in pt), max(p[0] for p in pt), min(p[1] for p in pt), max(p[1] for p in pt)
    s = min((W - 150) / (L1 - L0), (H - 30) / (B1 - B0))
    X = lambda x: (W - s * (L1 - L0)) / 2 + (x - L0) * s
    Y = lambda y: (H - s * (B1 - B0)) / 2 + (B1 - y) * s
    urut = sorted(d.values())
    wr = lambda v: RAMP[min(4, sum(v >= max(urut) * q for q in (.02, .08, .25, .6)))]
    jl = lambda f: ''.join('M' + 'L'.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in r) + 'Z' for r in ring(f) if len(r) > 3)
    o, lab = [], []
    top = sorted(d, key=d.get)[-n:]
    for f in GEO:
        k, a = f['properties']['pcode'][:2], nm(f)
        if k not in ('11', '12', '13', '14', '15', '17'):
            continue
        w = '#DDE3EA' if k != kode else wr(d[a]) if a in d else '#C6CED7'
        o.append(f'<path d="{jl(f)}" fill="{w}" stroke="#fff" stroke-width="{1.4 if k == kode else .6}"/>')
        if k == kode and a in top:
            r = max(ring(f), key=lambda q: abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))))
            lab.append([(min(p[0] for p in r) + max(p[0] for p in r)) / 2, (min(p[1] for p in r) + max(p[1] for p in r)) / 2, a, wr(d[a])])
    # label berjajar di dua sisi peta
    lab = sorted(((X(x), Y(y), a, w) for x, y, a, w in lab), key=lambda q: q[0])
    for sisi, gr in (('ki', lab[:len(lab) // 2]), ('ka', lab[len(lab) // 2:])):
        gr = sorted(gr, key=lambda q: q[1])
        ys = []
        for q in gr:
            ys.append(max(q[1], ys[-1] + 36 if ys else 18))
        geser = max(0, ys[-1] - (H - 18)) if ys else 0
        for q, y in zip(gr, ys):
            y -= geser
            lb = FB.getlength(q[2]) + 40
            lx = 4 if sisi == 'ki' else W - lb - 4
            ax = lx + lb if sisi == 'ki' else lx
            o.append(f'<path d="M{ax:.0f},{y:.0f}L{q[0]:.0f},{q[1]:.0f}" stroke="#4A5866" stroke-width="1.2" fill="none"/><circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="4" fill="#fff" stroke="#051C2C" stroke-width="1.6"/>'
                     f'<rect x="{lx:.0f}" y="{y-14:.0f}" width="{lb:.0f}" height="28" rx="14" fill="#fff" stroke="{q[3]}" stroke-width="2"/><circle cx="{lx+15:.0f}" cy="{y:.0f}" r="7" fill="{q[3]}"/>'
                     f'<text x="{lx+28:.0f}" y="{y+5:.0f}" font-family="Roboto" font-weight="700" font-size="15" fill="#051C2C">{q[2]}</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(o)}</svg>'


# slide 2: realisasi anggaran
T2 = SL[2]
for x in ('Rp 2,850 T', '126.638 Unit (Rp 2.850.845.000.000)', '126.638 Unit • 100,00%', '0 Unit • 0,00%', '5.000 Unit • Rp 350 M', '45.085 Unit • Rp 1,352 T', '76.553 Unit • Rp 1,148 T', '0 Unit • Rp 0'):
    assert x in T2, x
KAT = [('Rusak Berat (RB)', 'c1', '5.000 unit', 'Rp350 M'), ('Rusak Sedang (RS)', 'c2', '45.085 unit', 'Rp1,353 T'), ('Rusak Ringan (RR)', 'c3', '76.553 unit', 'Rp1,148 T')]
cc = 2 * 3.14159265 * 52
cin = lambda w: f'<svg width="128" height="128" viewBox="0 0 128 128"><circle cx="64" cy="64" r="52" fill="none" stroke="{w}" stroke-width="15"/><text x="64" y="71" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="20" fill="#051C2C">100,00%</text></svg>'
WK = {'c1': '#051C2C', 'c2': '#1D5FAE', 'c3': '#D9600F'}
fig('p-real', f'''<div class="h4"><div class="hr"><img src="{{IMG:huntap-bireuen.jpg}}"><div class="gl"></div><div class="hi">
   <div><span>Total anggaran</span><b>Rp2,851 T</b><em>126.638 unit (Rp2.850.845.000.000)</em></div>
   <div class="o"><span>Total realisasi</span><b>Rp2,851 T</b><em>126.638 unit, 100,00%</em></div>
   <div class="k"><span>Sisa anggaran</span><b>Rp0 M</b><em>0 unit, 0,00%</em></div></div></div>
 <div class="hk4">{''.join(f'<div class="kb"><div class="cn">{cin(WK[c])}</div><div class="nm4"><i class="{c}">{ik("rumah")}</i><b>{a}</b></div><div class="g4"><div><span>Anggaran</span><b>{n}</b><em>{u}</em></div><div class="r4"><span>Realisasi</span><b>{n}</b><em>{u}</em></div><div><span>Sisa</span><b>Rp0</b><em>0 unit</em></div></div></div>' for a, c, u, n in KAT)}
  <div class="srp">{ik('centang')}<span>Total serapan anggaran</span><b>100,00%</b></div></div></div>''')

# slide 3: rekap rencana dan realisasi
a3, b3 = tabel(3)
PRS = 'Persentase realisasi transfer ke daerah (%)'
h1 = f'<tr><th rowspan="2">Provinsi</th><th colspan="4">Rencana pagu anggaran</th><th colspan="4" class="hrz">Realisasi transfer BNPB ke daerah</th><th rowspan="2">{PRS}</th></tr><tr>' + '<th>RS (unit)</th><th>RR (unit)</th><th>Total (unit)</th><th>Total nominal RS + RR (Rp)</th>' * 2 + '</tr>'
h2 = f'<tr><th rowspan="2">Provinsi</th><th colspan="2">Rencana pagu anggaran</th><th colspan="2" class="hrz">Realisasi transfer BNPB ke daerah</th><th rowspan="2">{PRS}</th></tr><tr>' + '<th>RB (unit)</th><th>Total nominal RB (Rp)</th>' * 2 + '</tr>'
kt3 = []
for awal, lab in [('Total Pagu Anggaran', 'Total pagu anggaran stimulan rumah rusak 3 provinsi (RR+RS+RB)'), ('Pagu Anggaran Stimulan Rumah kategori RR', 'Pagu anggaran stimulan rumah kategori RR dan RS'), ('Pagu Anggaran Stimulan Rumah kategori RB', 'Pagu anggaran stimulan rumah kategori RB'),
                  ('Realisasi transfer Stimulan Rumah kategori RR', 'Realisasi transfer stimulan rumah kategori RR dan RS'), ('Realisasi transfer Stimulan Rumah kategori RB', 'Realisasi transfer stimulan rumah kategori RB')]:
    v = teks(3, awal).split(': ')[1]
    n = 'Rp' + re.search(r'Rp\.([\d,]+)\.00', v).group(1).replace(',', '.') + (' (100,00%)' if '100,00%' in v else '')
    kt3.append(f'<div><span>{lab}</span><b>{n}</b></div>')
fig('p-rekap3', f'''<div class="v3"><div class="kt pt0"><div class="hb o">{ik('rumah')}<b>Rusak Ringan (RR) dan Rusak Sedang (RS)</b></div>{tb(a3, h1, (16, 6.5, 6.5, 7, 15, 6.5, 6.5, 7, 15, 14), (4, 8))}</div>
 <div class="kt pt0"><div class="hb">{ik('rumah')}<b>Rusak Berat (RB)</b></div>{tb(b3, h2, (24, 10, 21, 10, 21, 14), (2, 4))}</div>
 <div class="kk"><div class="jd">{ik('dok')}<b>Keterangan</b></div>{''.join(kt3)}</div></div>''')

# slide 4-6: RS dan RR per kabupaten/kota
h5 = '<tr><th rowspan="2">Provinsi/kabupaten/kota</th><th colspan="5">Transfer ke daerah</th></tr><tr><th>RS (unit)</th><th>Nominal RS (Rp)</th><th>RR (unit)</th><th>Nominal RR (Rp)</th><th>Total nominal RS + RR (Rp)</th></tr>'
for i, n, p, c in [(4, 'aceh', 'Provinsi Aceh', ''), (5, 'sumut', 'Provinsi Sumatera Utara', ' o'), (6, 'sumbar', 'Provinsi Sumatera Barat', ' b')]:
    t = tabel(i)[0]
    z = t[1]
    num = lambda x: int(x.replace('.', ''))
    kd = {'aceh': '11', 'sumut': '12', 'sumbar': '13'}[n]
    fig(f'p-{n}', f'''<div class="mp6"><div class="pt6"><div class="jp">{ik('pin')}<b>{p}</b><span>Kecil ke besar</span><i class="rm">{''.join(f'<u style="background:{w}"></u>' for w in RAMP)}</i></div>
  {peta(kd, {r[0]: num(r[5]) for r in t[0]}, 500, 396)}
  <div class="t6"><div class="o"><span>Total nominal RS + RR</span><b>Rp{z[5]}</b></div><div><span>Rusak sedang (RS)</span><b>{z[1]} unit</b><em>Rp{z[2]}</em></div><div><span>Rusak ringan (RR)</span><b>{z[3]} unit</b><em>Rp{z[4]}</em></div></div></div>
 <div class="kt pt0 st">{tb(t, h5, (26, 10, 18, 10, 17, 19), (5,))}</div></div>''')

# slide 7: rekapitulasi huntap
h7 = '<tr><th rowspan="2">Provinsi</th><th colspan="3">Target huntap</th><th rowspan="2">Proses pelaksanaan (unit)</th><th rowspan="2">Selesai (unit)</th></tr><tr><th>Jumlah usulan (unit)</th><th>Usulan sudah reviu (unit)</th><th>Usulan proses reviu (unit)</th></tr>'
P7 = [('cek', teks(7, 'Dari 38.086')), ('rumah', teks(7, 'Saat ini huntap')), ('cari', teks(7, 'Target huntap masih')), ('dok', teks(7, 'Data huntap yang'))]
butir = lambda xs, k='': f'<div class="bt {k}">' + ''.join(f'<div><u>{ik(c)}</u><p>{t}</p></div>' for c, t in xs) + '</div>'
fig('p-rkp', f'''<div class="rk7"><div class="kt pt0">{'<div class="lgx"><span><i></i>Usulan proses reviu</span><span><i class="p"></i>Usulan sudah reviu</span></div>' + tb(tabel(7)[0], h7, (15, 33, 14, 14, 13, 11), (1, 4, 5), 1, (2, 3))}{butir(P7, 'd2')}</div>
 <div class="ft2">{foto('huntap-langkat.jpg', 'Langkat, Sumatera Utara')}{foto('huntap-bireuen.jpg', 'Bireuen, Aceh')}</div></div>''')

# slide 8: penyaluran RB
h8 = '<tr><th rowspan="2">Kabupaten/kota</th><th colspan="2">Realisasi penyaluran</th></tr><tr><th>Jumlah (unit)</th><th>Nominal (Rp)</th></tr>'
R8 = tabel(8); L8 = (42, 28, 30)
teks(8, 'Realisasi Pencairan'); assert all(x in SL[8] for x in ('3.700 unit', '600 unit', '700 unit', 'Rp.259.000.000.000', 'Rp.42.000.000.000', 'Rp.49.000.000.000'))
fig('p-salur', f'''<div class="tig"><div class="kt pt0"><div class="hb">{ik('rumah')}<b>Provinsi Aceh</b></div>{tb(R8[0], h8, L8, (1,), 1)}</div>
 <div class="kt pt0"><div class="hb o">{ik('rumah')}<b>Provinsi Sumatera Utara</b></div>{tb(R8[1], h8, L8, (1,), 1)}
  <div class="kl"><span>Realisasi pencairan huntap sampai dengan Kamis, 17 Desember 2026</span><b style="font-size:28px;margin:3px 0 6px">Rp350.000.000.000</b>
   <div class="rc"><span>Provinsi Aceh</span><u>3.700 unit</u><b>Rp259.000.000.000</b><span>Provinsi Sumatera Utara</span><u>600 unit</u><b>Rp42.000.000.000</b><span>Provinsi Sumatera Barat</span><u>700 unit</u><b>Rp49.000.000.000</b></div></div></div>
 <div class="kt pt0"><div class="hb b">{ik('rumah')}<b>Provinsi Sumatera Barat</b></div>{tb(R8[2], h8, L8, (1,), 1)}
  <div class="hk"><div class="wl" style="text-transform:none">Pelaksanaan bantuan stimulan rumah rusak berat (RB) mengacu pada regulasi:</div><div>{ik('buku')}<span>{teks(8, 'Keputusan Menteri')[:-1]}</span></div><div>{ik('buku')}<span>{teks(8, 'Keputusan Kepala')[:-1]}</span></div></div></div></div>''')

# slide 9-11: pelaksanaan huntap
for i, n, p, c, akhir, ft in [(9, 'pa', 'Provinsi Aceh', '', 'Total', ('huntap-aceh-timur.jpg', 'Aceh Timur')), (10, 'psu', 'Provinsi Sumatera Utara', ' o', 'Jumlah', ('huntap-langkat.jpg', 'Langkat')), (11, 'psb', 'Provinsi Sumatera Barat', ' b', 'Jumlah', ('huntap-agam.jpg', 'Agam'))]:
    t = tabel(i)[0]
    s = t[1]
    h9 = f'<tr><th rowspan="2">Daerah</th><th colspan="2">Target huntap</th><th colspan="3">Progres pelaksanaan huntap</th></tr><tr><th>Sudah reviu (unit)</th><th>Proses reviu (unit)</th><th>Proses pelaksanaan (unit)</th><th>Selesai (unit)</th><th>{akhir} (unit)</th></tr>'
    fig(f'p-{n}', f'''<div class="pf"><div class="fb"><img src="{{IMG:{ft[0]}}}"><div class="gl"></div><div class="lp">{ik('pin')}{ft[1]}</div><div class="an">
  <div><i>{ik('cek')}</i><b>{s[1]}</b><span>sudah reviu (unit)</span></div><div><i>{ik('cari')}</i><b>{s[2]}</b><span>proses reviu (unit)</span></div>
  <div><i>{ik('palu')}</i><b>{s[3]}</b><span>proses pelaksanaan (unit)</span></div><div class="o"><i>{ik('rumah')}</i><b>{s[4]}</b><span>selesai (unit)</span></div></div></div>
  <div class="kt pt0"><div class="lgx"><span><i class="p"></i>Proses pelaksanaan</span><span><i></i>Selesai</span></div>{tb(t, h9, (23, 11, 11, 13, 10, 32), (4, 5), 5, (3, 4))}</div></div>''')
    assert 'laporan dari penyedia dan belum dilengkapi oleh dokumen pendukung' in SL[i]

# slide 12: target 2027
h12 = '<tr><th>Kabupaten/kota</th><th>Jumlah huntap (unit)</th><th>Sudah disalurkan di 2026 (unit)</th><th>Rencana penyaluran di 2027 (unit)</th></tr>'
R12 = tabel(12)
assert 'Rp.1,863,260,000 (@Rp.70,000,000)' in SL[12] and '23,607 unit di Provinsi Aceh, 1,482 unit di Provinsi Sumatera Utara, & 1,529 unit' in SL[12]
fig('p-2027', f'''<div class="tig t27">''' + ''.join(f'''<div class="kt pt0"><div class="hb{c}">{ik('kal')}<b>{p}</b></div>{tb(R12[j], h12, (41, 14, 17, 28), (3,), 3)}{x}</div>''' for j, (p, c, x) in enumerate([
    ('Provinsi Aceh', '', ''), ('Provinsi Sumatera Utara', ' o', ''),
    ('Provinsi Sumatera Barat', ' b', '<div class="kl"><span>Kebutuhan pendanaan untuk penyaluran Hunian Tetap (Huntap) Tahun Anggaran 2027</span><b style="font-size:26px;margin:3px 0 6px">Rp1.863.260.000.000 <small>(@Rp70.000.000)</small></b><div class="rc"><span>Provinsi Aceh</span><u></u><b>23.607 unit</b><span>Provinsi Sumatera Utara</span><u></u><b>1.482 unit</b><span>Provinsi Sumatera Barat</span><u></u><b>1.529 unit</b></div></div>')])) + '</div>')

# slide 13-14: catatan dan kendala
def tebal(t, x):
    assert x in t, x
    return t.replace(x, f'<b>{x}</b>')


P13 = [('dok', tebal(teks(13, 'Masih terdapat Pemerintah'), 'belum menyelesaikan pertanggungjawaban')), ('buku', tebal(teks(13, 'Masih terdapat catatan'), 'catatan perbaikan untuk usulan tahap selanjutnya')),
       ('grafik', tebal(teks(13, 'Rata-rata realisasi'), 'masih sebesar 85,72%')), ('paket', tebal(teks(13, 'Terdapat kendala'), 'kendala kelangkaan material')),
       ('tim', tebal(teks(13, 'Keterbatasan tenaga'), 'Keterbatasan tenaga tukang')), ('panah', tebal(teks(13, 'Catatan: sampai'), 'Catatan:'))]
kartu = lambda xs, gelap, k='': f'<div class="g6{k}">' + ''.join(f'<div class="{"g" if n == gelap else ""}"><u>{ik(c)}</u><p>{t}</p></div>' for n, (c, t) in enumerate(xs)) + '</div>'
fig('p-k1', kartu(P13, 2))
P14 = [('grafik', teks(14, 'Terjadinya')), ('uang', teks(14, 'Anggaran Belanja')), ('cek', teks(14, 'Perubahan besaran nominal')), ('buku', teks(14, 'Perubahan besaran huntap')), ('uang', teks(14, 'Anggaran sudah')), ('tim', teks(14, 'Ditunjuk PIC'))]
KN = ['naiknya harga material', 'baru disetujui untuk 5.000 unit rumah', 'dari 60 juta menjadi 70 juta', 'Kepmendagri no.300.2.8-3444 tahun 2026', '5.000 unit (350.000.000.000)', 'Ditunjuk PIC masing-masing Provinsi']
fig('p-k2', kartu([(c, tebal(t, k).replace('B-160', 'B&#8209;160')) for (c, t), k in zip(P14, KN)], 4, ' lb'))

CSS2 = '''
.st{height:100%;box-sizing:border-box}.st table.pd2 td,.st table.pd2 td.lk b,.st table.tb.pd2 tr.tot td{font-size:18px}.st table.pd2 td{padding:1px 22px}
.srp{display:flex;align-items:center;gap:14px;background:#2E7D5B;color:#fff;border-radius:12px;padding:10px 22px;font-size:21px;font-weight:700}.srp b{margin-left:auto;font-size:28px}.srp svg{font-size:26px}
.kr3 .kp2 em{white-space:nowrap}
.ka3{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.kx{background:var(--tint);border-radius:14px;padding:14px 18px;display:flex;flex-direction:column;gap:9px}.kh{display:flex;align-items:center;gap:10px;border-radius:9px;color:#fff;padding:9px 14px;font-size:20px}.kh em{margin-left:auto;font-style:normal;font-weight:700;font-size:21px}.kh svg{font-size:24px}
.pg{height:12px;border-radius:6px;overflow:hidden}.pg i{display:block;height:100%}.br{flex:1;display:grid;grid-template-columns:1fr 1.1fr 1fr;align-items:center;background:#fff;border-radius:9px;padding:0 16px;font-size:17px;color:var(--teks2)}.br b{text-align:right;font-size:21px;color:var(--navy)}
.v3{display:flex;flex-direction:column;gap:10px;height:100%}.v3>.kt{flex:1}.v3 .pt0{padding:8px 12px}.v3 .hb{padding:3px 14px;margin-bottom:5px}.v3 table.pd2 th{font-size:13.5px;padding:2px 5px}
.kk{display:grid;grid-template-columns:1fr 1fr;gap:6px 10px}.kk div{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--tint);border-radius:8px;padding:6px 16px;font-size:16px;color:var(--teks2)}.kk b{font-size:17px;color:var(--navy);white-space:nowrap}.kk{grid-auto-flow:column;grid-template-rows:repeat(3,1fr)}.kk .jd{background:#1D5FAE;justify-content:flex-start;color:#fff}.kk .jd b{color:#fff}
td.no{text-align:center;color:var(--teks2)}.tig table.pd2 td{padding:1px 6px}
.rk7{display:grid;grid-template-columns:1fr 290px;gap:14px;height:100%}.rk7 table.pd2{flex:1}.rk7 table.pd2 td,.rk7 table.pd2 td.lk b,.rk7 table.tb.pd2 tr.tot td{font-size:20px}.rk7 table.pd2 td{padding:4px 22px}.rk7 table.pd2 th{font-size:16px}
.bt{display:grid;gap:10px}.bt>div{background:#fff;border-radius:11px;padding:10px 18px;display:flex;gap:16px;align-items:center}.bt svg{font-size:32px;color:var(--oranye);flex:none}.bt p{margin:0;font-size:17px;line-height:1.32;color:var(--navy);text-align:justify}
.bt.d2{grid-template-columns:1fr 1fr;margin-top:10px}.b13>div,.b14>div{background:var(--tint)}.b13{height:100%;grid-template-rows:1.25fr 1.25fr 1.25fr .8fr .8fr 1.1fr}.b13 p,.b14 p{font-size:20px}.b13>div:last-child{background:var(--oranye-muda)}.b13 p b{color:#C25200}
.b14{height:100%;grid-template-rows:1fr 1fr 1fr 1.35fr 1fr 1fr}.b13>div,.b14>div{padding:6px 26px;gap:24px}.b13 svg,.b14 svg{font-size:38px}
.rc{display:grid;grid-template-columns:1fr auto auto;gap:4px 14px;border-top:1px solid #2B4256;padding-top:7px}.kl .rc span,.kl .rc u,.kl .rc b{font-size:15px;color:#fff;text-decoration:none;font-weight:500;text-align:right}.kl .rc span{text-align:left}.kl .rc b{font-weight:700}.kl small{font-size:17px}
.pa .kt table.pd2 td{padding:1px 24px}.pa .kol .kp2{height:104px}

/* poles R3 */
table.pd2 td{background-repeat:no-repeat;background-clip:padding-box;border-bottom:1px solid #E6EAEF}table.pd2 tbody tr:nth-child(even) td{background-color:#F7F9FB}
td.r.bg{background-size:100% 78%;background-position:0 50%}td.z,td.z b{color:#A9B2BC!important;font-weight:400}
table.tb.pd2 tr.tot td{background:var(--navy)!important;color:#fff!important;font-weight:700;border:0}table.tb.pd2 tr.tot td b{color:#fff}table.tb.pd2 tr.tot+tr.tot td{background:var(--oranye)!important}
table.pd2 td.lk{white-space:nowrap}.tig table.pd2 td.lk b,.tig table.pd2 td{font-size:16.4px}.tig table.pd2 td{padding:1px 7px}
.sp{display:grid;grid-template-columns:330px 1fr;gap:14px;height:100%}.sp .st table.pd2 td,.sp .st table.pd2 td.lk b,.sp .st table.tb.pd2 tr.tot td{font-size:17.6px}.sp .st table.pd2 td{padding:1px 14px}
.pn{background:var(--navy);border-radius:14px;padding:20px 20px;display:flex;flex-direction:column;gap:14px;color:#fff}.pj{display:flex;align-items:center;gap:10px;font-size:21px}.pj svg{font-size:27px;color:#F39A4E}
.ptot{background:var(--oranye);border-radius:12px;padding:18px 18px}.ptot span{display:block;font-size:16.5px;font-weight:500}.pk .bl svg{font-size:28px!important;width:28px;height:28px}.ptot{padding:18px 14px}.ptot b{font-size:27px;line-height:1.2;letter-spacing:-.3px;white-space:nowrap}
.pk{flex:1;background:#16324A;border-radius:12px;padding:14px 16px;display:flex;align-items:center;gap:16px}.pk .bl{width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:27px;flex:none;background:#1D5FAE}.pk.r .bl{background:var(--oranye)}
.pk span{display:block;font-size:16px;color:#D5DCE4}.pk b{display:block;font-size:29px;line-height:1.25}.pk em{font-style:normal;font-size:17px;color:#F8C9A4;font-weight:700}
.kr3 .kp2 b,.kr3 .kp2.pr b{font-size:46px;line-height:1.1}.kr3 .kp2 span{font-size:18px}.kr3 .kp2 em,.kr3 .kp2.pr em{font-size:17.5px}.kr3 .ki2{width:70px;height:70px;font-size:35px}
.br{font-size:18px}.br b{font-size:24px;white-space:nowrap}.br:nth-of-type(4) b{color:#2E7D5B}
.bt u{width:52px;height:52px;border-radius:50%;background:var(--navy);display:flex;align-items:center;justify-content:center;flex:none;text-decoration:none}.bt>div:nth-child(even) u{background:var(--oranye)}.bt u svg,.b13 u svg,.b14 u svg{color:#fff;font-size:27px}
.bt.d2 u{width:42px;height:42px}.bt.d2 u svg{font-size:22px}.b13 p,.b14 p{font-size:20.5px}.b13 p b,.b14 p b{color:#C25200}.b13>div,.b14>div{padding:6px 24px;gap:22px}
.pa .kol .kp2{height:88px}.pa .kp2 b,.pa .kp2.pr b{font-size:33px}

/* poles R4 */
.rk7 table.pd2 tr.tot td{height:44px}.rk7 .bl4 u{height:22px}.rk7 .bl4 b{min-width:76px}.rk7 .lgx{order:0}
.bl4{display:flex;align-items:center;gap:8px;justify-content:flex-end}.bl4 u{flex:1;display:flex;height:13px;text-decoration:none;background:#EDF0F4;border-radius:7px;overflow:hidden}.bl4 i{display:block;height:100%;background:var(--oranye)}.bl4 i.p{background:#8DB9E4}.bl4 b{min-width:46px}
.tig .bl4 b{min-width:42px}
th.hrz{background:#B34E05!important}
.h4{display:grid;grid-template-columns:430px 1fr;gap:16px;height:100%}.hr,.fb{position:relative;border-radius:16px;overflow:hidden;background:var(--navy)}.hr img,.fb img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.fb img{height:54%}.hr .gl{position:absolute;inset:0;background:rgba(5,28,44,.86)}
.hi{position:absolute;inset:0;padding:26px 28px;display:flex;flex-direction:column;justify-content:space-between;color:#fff}.hi>div{flex:1;display:flex;flex-direction:column;justify-content:center;border-bottom:1px solid rgba(255,255,255,.25)}.hi>div:last-child{border:0}.hi span{font-size:20px;font-weight:500;color:#D5DCE4}.hi b{font-size:62px;line-height:1.1;letter-spacing:-1px}.hi em{font-style:normal;font-size:19px;color:#D5DCE4}.hi .o b{color:#F59A4C}.hi .k b{font-size:44px}
.hk4{display:grid;grid-template-rows:1fr 1fr 1fr auto;gap:12px}.kb{background:var(--tint);border-radius:16px;display:grid;grid-template-columns:140px 215px 1fr;align-items:center;gap:14px;padding:6px 20px}.nm4{display:flex;flex-direction:column;gap:8px}.nm4 i{width:46px;height:46px;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;font-size:25px}.nm4 b{font-size:22px;color:var(--navy)}
.g4{display:grid;grid-template-columns:1fr 1fr .8fr;gap:10px}.g4>div{background:#fff;border-radius:12px;padding:13px 16px}.g4 span{display:block;font-size:16px;color:var(--teks2)}.g4 b{display:block;font-size:31px;line-height:1.2;color:var(--navy)}.g4 em{font-style:normal;font-size:18px;font-weight:500;color:var(--teks2)}.g4 .r4{background:#E3F1EA}.g4 .r4 b{color:#1F6B4A}
.mp6{display:grid;grid-template-columns:520px 1fr;gap:14px;height:100%}.pt6{background:#EAF1F8;border-radius:16px;padding:12px 10px 10px;display:flex;flex-direction:column;align-items:center;overflow:hidden}.pt6>svg{flex:none;margin:4px 0}.jp{white-space:nowrap;display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;padding:0 8px;font-size:19px;color:var(--navy)}.jp svg{font-size:25px;color:var(--oranye)}.jp span{margin-left:auto;font-size:14px;color:var(--teks2)}.rm{display:flex;border-radius:5px;overflow:hidden}.rm u{width:19px;height:12px}
.t6{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:100%;flex:1}.t6>div{background:var(--navy);color:#fff;border-radius:12px;padding:7px 16px;display:flex;flex-direction:column;justify-content:center;line-height:1.2}.t6 .o{grid-column:1/3;background:var(--oranye);flex-direction:row;align-items:center;justify-content:space-between;padding:5px 16px}.t6 span{font-size:15px}.t6 b{font-size:24px}.t6 em{font-style:normal;font-size:16px;color:#F8C9A4}
.mp6 .st table.pd2 td,.mp6 .st table.pd2 td.lk b,.mp6 .st table.tb.pd2 tr.tot td{font-size:16.6px}.mp6 .st table.pd2 td{padding:1px 10px}
.pf{display:grid;grid-template-columns:400px 1fr;gap:14px;height:100%}.fb .gl{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,28,44,0) 0%,rgba(5,28,44,0) 34%,rgba(5,28,44,1) 53%,rgba(5,28,44,1) 100%)}.lp{position:absolute;left:14px;top:14px;background:#fff;color:var(--navy);border-radius:99px;padding:6px 16px 6px 12px;font-weight:700;font-size:16px;display:flex;align-items:center;gap:7px}.lp svg{color:var(--oranye);font-size:20px}
.an{position:absolute;left:18px;right:18px;bottom:16px;color:#fff;display:flex;flex-direction:column;gap:7px}.an>div{display:grid;grid-template-columns:44px 116px 1fr;gap:12px;align-items:center;padding:7px 12px}.an i{width:42px;height:42px;border-radius:50%;background:rgba(255,255,255,.16);display:flex;align-items:center;justify-content:center;font-size:23px}.an b{font-size:34px;line-height:1}.an span{font-size:17px}.an .o{background:var(--oranye);border-radius:12px;padding:12px}.an .o b{font-size:40px}
.pf .kt table.pd2 td{padding:1px 14px}.lgx{display:flex;gap:18px;justify-content:flex-end;font-size:14.5px;color:var(--teks2);margin:0 4px 6px}.lgx span{display:flex;align-items:center;gap:6px}.lgx i{width:14px;height:14px;border-radius:4px;background:var(--oranye)}.lgx i.p{background:#8DB9E4}
.g6{display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:1.3fr 1fr;gap:14px;height:100%}.g6.lb{grid-template-rows:.72fr 1fr}.g6.lb p{font-size:19.5px}.g6>div{background:var(--tint);border-radius:16px;padding:22px 24px;display:flex;flex-direction:column;gap:14px;min-height:0}.g6 u{width:60px;height:60px;border-radius:16px;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:center;font-size:32px;flex:none;text-decoration:none}.g6>div:nth-child(even) u{background:var(--oranye)}.g6 p{margin:0;font-size:20px;line-height:1.34;color:var(--navy)}.g6 p b{color:#C25200}.g6 .g{background:var(--navy)}.g6 .g p{color:#fff}.g6 .g p b{color:#F59A4C}.g6 .g u{background:var(--oranye)}
'''
html = (DI / 'gambar.html').read_text(encoding='utf-8')
kepala, sisa_ = html.split('</style>', 1)
simbol = sisa_.split('</symbol></svg>\n', 1)[0] + '</symbol>'
CSS = ''.join((DI / f).read_text(encoding='utf-8') for f in ('linsek.css', 'kt.css', 'huntap.css')) + CSS2
isi = '\n'.join(F.values())
(DI / 'gambar.html').write_text(kepala.split('/*KT-CSS*/')[0] + '/*KT-CSS*/' + CSS + '</style>' + simbol + '</svg>\n' + isi + '\n</body></html>', encoding='utf-8')
ada = set(re.findall(r'id="i-([a-z0-9-]+)"', html + (DI / '_ikon.html').read_text(encoding='utf-8')))
print('ikon hilang', set(re.findall(r'href="#i-([a-z0-9-]+)"', isi)) - ada)

# pemeriksaan: tiap baris tabel asal harus muncul urut dan utuh di gambar; tiap angka gambar harus ada di asal
baris = [[re.sub('<[^>]+>', '', x) for x in re.findall(r'<td.*?</td>', b)] for b in re.findall(r'<tr.*?</tr>', isi) if '<td' in b]
harap = []
for i in range(3, 13):
    for l in SL[i].splitlines():
        c = [x.strip() for x in l.split('\t')]
        if re.fullmatch(r'\d+|TOTAL.*|JUMLAH', c[0]) and len(c) >= 4:
            harap.append([c[0]] + betul(i, [nama(c[1])] + [ang(x) for x in c[2:]]) if c[0].isdigit() else [{'TOTAL 3 PROVINSI': 'Total 3 Provinsi'}.get(c[0], c[0].capitalize())] + [ang(x) for x in c[2 if c[1] == '' else 1:]])
assert baris == harap, next((x, y) for x, y in zip(baris, harap) if x != y)
n = len(harap)
norm = lambda s: {re.sub('[.,]', '', x) for x in re.findall(r'\d[\d.,]*\d|\d', s)}
asal = norm(re.sub(r'\.00\b', '', '\n'.join(SL[1:15]))) | norm('\n'.join(SL[1:15]))
teksisi = re.sub(r'<style.*?</style>|<svg.*?</svg>|<[^>]+>', ' ', isi, flags=re.S)
print('baris tabel sama persis isi dan urutan', n, '| angka di gambar yang tidak ada di input:', norm(teksisi) - asal)

# semua jumlah harus menutup
b_ = lambda x: 0 if x == '-' else int(x.replace('.', '').replace(',00', ''))
for i in range(3, 13):
    for t in tabel(i):
        for k in range(1, len(t[1])):
            if ',00' not in t[1][k]:
                assert sum(b_(r[k]) for r in t[0]) == b_(t[1][k]), (i, k, sum(b_(r[k]) for r in t[0]), t[1][k])
        for r in t[0] + [t[1]]:
            v = [b_(x) for x in r[1:]]
            if i == 3: assert v[:len(v)//2] == v[len(v)//2:-1] and (len(v) < 9 or v[0] + v[1] == v[2] and v[0]*30000000 + v[1]*15000000 == v[3]) and (len(v) > 5 or v[0]*70000000 == v[1]), r
            if i in (4, 5, 6): assert v[1] == v[0]*30000000 and v[3] == v[2]*15000000 and v[4] == v[1] + v[3], r
            if i == 7: assert v[0] == v[1] + v[2], r
            if i == 8: assert v[1] == v[0]*70000000, r
            if i in (9, 10, 11): assert v[4] == v[2] + v[3], r
            if i == 12: assert v[2] == v[0] - v[1], r
sl = lambda i: {r[0].replace('Kota ', '').replace('Kab. ', ''): r[1:] for t in tabel(i) for r in t[0]}
a8, a12 = sl(8), sl(12)
assert all(a8.get(k, ['0'])[0].replace('-', '0') == v[1].replace('-', '0') for k, v in a12.items())
for i in (9, 10, 11):
    assert all(a12[k][0] == v[0] for k, v in sl(i).items())
assert 26618 * 70000000 == 1863260000000
print('semua jumlah, perkalian, dan silang antarslide menutup; koreksi', len(BETUL))
