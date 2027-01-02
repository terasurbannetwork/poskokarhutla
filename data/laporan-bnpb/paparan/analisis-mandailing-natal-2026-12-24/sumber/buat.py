"""Analisis Bencana Mandailing Natal 241226: satu slide, memakai alat gambar dan cangkang paparan Papua 161226.

  python buat.py "<folder keluaran>"

Dampak: WA Koordalops 19 dan 24 Des 2026. Kecamatan terdampak: BPBD Sumatera Utara 19 Des 2026 (dikutip ANTARA dan CNN Indonesia).
Hujan: data/hujan_open_meteo_241226.json, rata-rata 9 titik; 17-23 Des juga keluaran model, bukan pengamatan pos hujan.
"""
import json, os, subprocess, sys
from pathlib import Path
SINI = Path(__file__).resolve().parent
sys.path.insert(0, str(SINI.parents[1] / 'bencana-sosial-papua-2026-12-16' / 'sumber'))
from alat import *

NAMA = 'Analisis Bencana Mandailing Natal 241226'
OO, BB, HH, MM = ('FBE7D6', 'B84E08'), ('EEF3F9', NAVY), ('DCEBF8', BIRU), ('F8DDE0', MERAH)
kaya = lambda t, w='3A4656': [(k, INK if i % 2 else w, bool(i % 2)) for i, k in enumerate(t.split('**')) if k]
H = json.loads((SINI / 'data/hujan_open_meteo_241226.json').read_text(encoding='utf-8'))
i0 = H['hari'].index('2026-12-17'); HR = H['hari'][i0:i0 + 12]; assert HR[-1] == '2026-12-28'
rata = [sum(v[i0 + k] for v in H['harian'].values()) / len(H['harian']) for k in range(12)]
lalu, depan = sum(rata[:7]), sum(rata[7:]); med = [v['median'] for v in H['ansambel_24_28'].values()]
puncak = max(range(7, 12), key=lambda k: rata[k]); assert HR[puncak] == '2026-12-27'
print('hujan', [round(x, 1) for x in rata], round(lalu), round(depan), min(med), max(med))

foto = Image.open(SINI.parents[1] / 'kebencanaan-ntt-2026-12-18/sumber/data/foto-sampul.jpg')
K = Deck(NAMA, ['Analisis'], 'Analisis', ['A', 'B', 'C'], [1, 0, 0], foto, foto, '-', pembatas=False, rekat=('Mandailing Natal', '24–28 Desember'))
K.ikon_judul = False
s = K.halaman(0, [('Banjir Mandailing Natal belum surut; hujan 24–28 Desember dapat memicu', 0), (' banjir susulan dan longsor', 1)], 'banjir',
              'Laporan Koordalops BNPB, 19 dan 24 Des 2026; BPBD Sumatera Utara, 19 Des 2026; BMKG; Open-Meteo dan ECMWF, 24 Des 2026')
for sh in list(s.shapes):
    if sh.top / E < 19: sh._element.getparent().remove(sh._element)   # satu slide: tanpa pita bagian

ubin(s, [('787 KK', 'Terdampak banjir 23 Des', *MM, 'banjir'), ('1.035 KK', 'Terdampak banjir 17–18 Des', *OO, 'banjir'),
         ('28 KK', 'Mengungsi, banjir 17–18 Des', *BB, 'tenda-putih'), ('5 rumah', 'Hanyut, banjir 17–18 Des', *BB, 'rumah'),
         ('31 Desember', 'Status transisi darurat berakhir', *HH, 'kalender')], per=5)

# ---- kiri: kecamatan terdampak
Y = 152
panel(s, 43.2, 284, 'Kecamatan terdampak, 17–18 Desember', 'wilayah', y=Y)
BJ = ['Batahan', 'Natal', 'Sinunukan', 'Ranto Baek', 'Lingga Bayu', 'Siabu']; DUA = ['Panyabungan', 'Ulu Pungkut']; LS = ['Batang Natal']
CB, CD, CL = '4F86C6', NAVY, 'D9600B'
G = {}
for f in json.loads((AKAR / 'public/geo/kecamatan/12.json').read_text(encoding='utf-8'))['features']:
    p, g = f['properties'], f['geometry']; G[('m' if p['kab'] == 'Mandailing Natal' else 'x', p['kec'] if p['kab'] == 'Mandailing Natal' else f'{p["kab"]}|{p["kec"]}')] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
W = {**{n: CB for n in BJ}, **{n: CD for n in DUA}, **{n: CL for n in LS}}; assert set(W) <= {n for k, n in G if k == 'm'}
m = Peta(s, 43.2, 194, 284, 268, G, (98.78, 100.0, .2, 1.37), ('m',), W)
# nama kecamatan: di dalam wilayah (putih) atau di laut dengan garis
LET = {'Siabu': (99.62, 1.24), 'Panyabungan': (99.83, .98), 'Batang Natal': None, 'Natal': (98.93, .62), 'Lingga Bayu': (99.03, .47), 'Ranto Baek': (99.62, .33), 'Sinunukan': (98.93, .36), 'Batahan': (99.05, .26), 'Ulu Pungkut': (99.87, .45)}
for n, q in LET.items():
    ax, ay = m.pusat(n); ax, ay = m.X(ax), m.Y(ay); w = lebar(n, 8.2) + 12
    if q is None: teks(s, ax - 40, ay - 7, 80, 14, n, 8.2, 'FFFFFF', True, 'c'); continue
    x, y = min(max(m.X(q[0]) - w / 2, 46), 324 - w), m.Y(q[1]) - 7
    tx = x if ax < x else x + w if ax > x + w else ax; ty = y + 7 if tx != ax else (y if ay < y else y + 14)
    garis(s, tx, ty, ax, ay, '33404F', .6); elips(s, ax - 1.8, ay - 1.8, 3.6, 'FFFFFF', garis=NAVY, tebal=.7)
    bulat(s, x, y, w, 14, 'FFFFFF', 7, garis=W[n], tebal=.8); teks(s, x, y, w, 14, n, 8.2, INK, True, 'c')
legenda(s, 43.2, 284, 467, 'Jenis bencana', [(CB, 'Banjir'), (CD, 'Banjir dan longsor'), (CL, 'Longsor')])

# ---- tengah: hujan
xt, wt = 341, 276
panel(s, xt, wt, 'Curah hujan harian (mm)', 'cuaca-ekstrem', y=Y)
gx, gw, gy = xt + 4, wt - 8, 208; lb = gw / 12
bulat(s, gx + 7 * lb, 192, 5 * lb, 138, 'FDF1E7', 4)
teks(s, gx, 193, 7 * lb, 13, 'Perkiraan hujan turun', 8.6, BIRU, True, 'c'); teks(s, gx + 7 * lb, 193, 5 * lb, 13, 'Prakiraan', 8.6, 'B84E08', True, 'c')
ch = kolom(s, gx, gy, gw, 120, [str(int(d[8:])) for d in HR], [('Hujan rata-rata (mm)', [round(x) for x in rata])], [BIRU], 66, sumbu=16, celah=40)
for k in range(7, 12):
    p = ch.plots[0].series[0].points[k]; p.format.fill.solid(); p.format.fill.fore_color.rgb = hexw('E8743B')
teks(s, gx, 331, gw, 12, 'Tanggal pada Desember 2026, rata-rata sembilan titik menurut model cuaca', 8, TEKS2, al='c')
FK = [('banjir', 'Tanah sudah basah', f'Hujan 17–23 Desember mencapai sekitar **{round(lalu, -1):.0f} mm**, sehingga hujan sedang pun dapat menaikkan air sungai.'),
      ('kalender', 'Hujan masih berlanjut', f'Jumlah hujan 24–28 Desember sekitar **50 sampai 100 mm**, terutama **siang sampai malam**.'),
      ('peringatan', 'Peringatan BMKG', 'Sumatera Utara berpotensi mengalami hujan **sedang sampai sangat lebat** pada 21–28 Desember.')]
assert 50 <= round(min(med)) and max(med) <= 100, med
for i, (ik, a, b) in enumerate(FK):
    y = 350 + i * 50.5; bulat(s, xt, y, wt, 46.5, 'F3F5F8', 4); ikon(s, ik, xt + 8, y + 11.7, 23, NAVY)
    teks(s, xt + 39, y + 4, wt - 47, 13, a, 10, INK, True); teks(s, xt + 39, y + 17.5, wt - 47, 25, kaya(b), 8.6, bungkus=True, an='t')

# ---- kanan: langkah
xk, wk = 630.8, 286
panel(s, xk, wk, 'Langkah penanganan', 'tanggap-darurat', y=Y)
LK = [('tenda-putih', 'Pantai barat', '**Perahu, logistik, dan dapur umum** tetap siaga di Batahan, Natal, Sinunukan, Ranto Baek, dan Lingga Bayu.', 'BPBD Mandailing Natal', 'Sampai 28 Des'),
      ('jalan-putih', 'Akses jalan', '**Alat berat** siaga di Ulu Pungkut dan Batang Natal agar jalan yang tertutup longsor segera terbuka.', 'Dinas PU Sumatera Utara', 'Sampai 28 Des'),
      ('peringatan', 'Evakuasi dini', 'Petugas meneruskan peringatan BMKG ke desa dan **memindahkan warga** saat air sungai naik cepat.', 'BPBD dan pemerintah desa', 'Sampai 28 Des'),
      ('kalender', 'Status darurat', 'Pemerintah daerah **memutuskan kelanjutan status** transisi darurat ke pemulihan sebelum masa berlakunya habis.', 'Gubernur Sumatera Utara dan Bupati', 'Sebelum 31 Des')]
h = 72.5
for i, (ik, a, b, pj, bt) in enumerate(LK):
    y = 194 + i * (h + 5); bulat(s, xk, y, wk, h, 'FDF1E7', 4); ikon(s, ik, xk + 9, y + (h - 28) / 2, 28, ORANYE)
    teks(s, xk + 47, y + 5, 130, 14, a, 10.5, INK, True)
    lw = lebar(bt, 7.6) + 14; pil(s, xk + wk - 8 - lw / 2, y + 12, bt, *OO, sz=7.6)
    teks(s, xk + 47, y + 21, wk - 57, 27, kaya(b), 8.8, bungkus=True, an='t')
    lw = lebar(pj, 7.6) + 14; pil(s, xk + 47 + lw / 2, y + h - 13, pj, NAVY, 'FFFFFF', sz=7.6)

# ---- simpan hanya halaman ini
P = K.P; L = P.slides._sldIdLst
for el in list(L):
    if int(el.get('id')) != s.slide_id: P.part.drop_rel(el.rId); L.remove(el)
s._no.text_frame.paragraphs[0].runs[0].text = '1'
c = P.core_properties; c.title, c.subject, c.author, c.keywords = 'Analisis Bencana Kabupaten Mandailing Natal, 24 Desember 2026', 'Kondisi, prakiraan 24–28 Desember 2026, dan langkah', 'BNPB', 'BNPB, Mandailing Natal'
ke = Path(sys.argv[1]).resolve(); ke.mkdir(parents=True, exist_ok=True); f = ke / f'{NAMA}.pptx'; P.save(str(f))
ps = "$ErrorActionPreference='Stop'; $a=New-Object -ComObject PowerPoint.Application; $p=$a.Presentations.Open($env:PPTX_IN,$true,$false,$false); $p.SaveAs($env:PDF_OUT,32); $p.Close(); if ($a.Presentations.Count -eq 0) { $a.Quit() }"
subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, env={**os.environ, 'PPTX_IN': str(f), 'PDF_OUT': str(f.with_suffix('.pdf'))}); print(f)
