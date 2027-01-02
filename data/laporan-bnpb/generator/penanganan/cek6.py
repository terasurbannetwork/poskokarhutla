"""Cek slide tabel 6 provinsi: tiap angka, panah, dan baris jumlah cocok dengan angka.json (pembulatan sekali, panah dari angka tampil).
Geometri kolomnya diambil dari ganti.py, bukan ditulis ulang di sini, supaya cek ini tidak bisa lulus karena memakai kisi yang lain."""
import json, math, os, re, zipfile, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kisi import GRUP, LX, T0, PB, nol, tampil, teks, agregat, TANPA_PANAH   # noqa: E402  kisi yang sama dengan ganti.py (PB-58: desimal dan agregat per kelompok)
A = json.load(open('angka.json'))['prov']
bul = lambda v: int(math.floor(v + .5)); f0 = lambda v: f"{bul(v):,}".replace(',', '.')
NAS = json.load(open('angka_nasional.json'))['prov']; P6 = sorted(NAS, key=lambda k: -NAS[k]['hot'][3])[:6]
s = zipfile.ZipFile(sys.argv[1]).read('ppt/slides/slide1.xml').decode()
sh = []
for b in re.findall(r'<p:sp>.*?</p:sp>', s, re.S):
    o = re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', b)
    if o: sh.append((tuple(map(int, o.groups())), ''.join(re.findall(r'<a:t>([^<]*)</a:t>', b))))
ok = bad = 0
for i, k in enumerate(P6):
    for g in GRUP:
        for j, x in enumerate(LX[g]):
            kos = A[k][g][j + 1] is None   # banjir: tidak dipantau, ditulis "–" tanpa panah
            v, p = tampil(g, nol(A[k][g][j + 1])), tampil(g, nol(A[k][g][j]))
            lab = [t for (gx, gy, cx, cy), t in sh if gx == x and cy == 164592 and T0 + i * PB <= gy < T0 + (i + 1) * PB]
            arr = [t for (gx, gy, cx, cy), t in sh if gx == x and cy == 128016 and T0 + i * PB <= gy < T0 + (i + 1) * PB]
            q = None if not p else (1 if v > p else -1) * bul(abs(v - p) / p * 100)
            ea = '' if kos or g in TANPA_PANAH or q is None and v else '0%' if not q else (f'▲{f0(q)}%' if q > 0 else f'▼{f0(-q)}%')
            if lab == ['–' if kos else teks(g, v)] and arr == [ea]: ok += 1
            else: bad += 1; print('BEDA', k, g, j, lab, arr, teks(g, v), ea)
urut = {x: (gi, j) for gi, g in enumerate(GRUP) for j, x in enumerate(LX[g])}
tot = [t for _, t in sorted(((urut[gx], t) for (gx, gy, cx, cy), t in sh if gy == 5330952 and cy == 384048 and gx in urut))]
exp = [(lambda a: '–' if a is None else teks(g, a))(agregat(g, [A[k][g][j + 1] for k in P6])) for g in GRUP for j in range(3)]
print('sel ok', ok, 'beda', bad, '| jumlah', 'cocok' if tot == exp else f'BEDA {tot} vs {exp}')
assert bad == 0 and tot == exp, 'slide tabel tidak cocok dengan angka.json'
