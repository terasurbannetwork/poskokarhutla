"""Urai PDF 'Daftar Daerah Penerima Bantuan V2' (Logpal, 29 Nov 2026) jadi CSV per provinsi.

Keluaran data/hb/penerima_prov.csv: provinsi, kabkota (jumlah kab/kota penerima, tanpa baris provinsi), selimut, matras, kasur,
terpal, mss, family (total provinsi termasuk baris pemerintah provinsi). Dijalankan sekali; PDF tidak masuk repo.
"""
import csv, re, sys
from pathlib import Path
import pymupdf

PDF = Path(r'C:\Users\USER\Desktop\Daftar Daerah Penerima Bantuan V2.pdf')
OUT = Path(__file__).resolve().parents[1] / 'data' / 'hb' / 'penerima_prov.csv'
d = pymupdf.open(PDF)
hasil = {}
for p in d:
    t = p.get_text()
    m = re.search(r'Provinsi (.+?)\s+Provinsi (\d+) dari 38', t)
    if not m:
        continue
    nama = m.group(1).strip()
    tok = [x.strip() for x in t.splitlines() if x.strip()]
    tok = tok[tok.index('Keterangan') + 1:]
    isnum = lambda x: x.replace('.', '').isdigit()
    rows, j = [], 0
    while j < len(tok):
        # cari enam angka berurutan; nama = token non-angka sebelumnya sampai nomor urut
        if all(j + k < len(tok) and isnum(tok[j + k]) for k in range(6)) and j > 0 and not isnum(tok[j - 1]):
            k0 = j - 1
            while k0 > 0 and not isnum(tok[k0 - 1]):
                k0 -= 1
            nama_w = ' '.join(tok[k0:j])
            rows.append((nama_w, [int(tok[j + k].replace('.', '')) for k in range(6)]))
            j += 6
        else:
            j += 1
    h = hasil.setdefault(nama, {'kabkota': 0, 'jml': [0] * 6})
    for wil, nums in rows:
        if 'Jumlah' in wil:
            continue
        if 'Provinsi' not in wil.split(' IRBI')[-1][:30] and not wil.split('IRBI ')[-1].split(' ',1)[-1].startswith('Provinsi'):
            h['kabkota'] += 1
        h['jml'] = [a + b for a, b in zip(h['jml'], nums)]
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['provinsi', 'kabkota', 'selimut', 'matras', 'kasur', 'terpal', 'mss', 'family'])
    for k, v in hasil.items():
        w.writerow([k, v['kabkota']] + v['jml'])
print(len(hasil), 'provinsi;', sum(v['kabkota'] for v in hasil.values()), 'kab/kota;', 'MSS', sum(v['jml'][4] for v in hasil.values()))
