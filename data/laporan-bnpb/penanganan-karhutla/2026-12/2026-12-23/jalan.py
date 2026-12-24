"""Laporan Penanganan Pengendalian Karhutla 231226 Revisi 1: penanganan_otomatis.py --sumber firms, cut-off 18.00 WIB (pola 221226).

- FIRMS langsung untuk semua kolom, sama dengan deck 22 Des, supaya kolom antarhari sebanding.
- Cache mentah 16-23 Des tertimpa berkas kosong (hanya kepala kolom, 83 byte) pukul 08.11 oleh pembuatan laporan harian. csv_hari menganggap
  berkas itu sah, jadi berkas kosong dan tiga hari terakhir ditarik ulang di sini sebelum menghitung.
- Firespot hari lampau dihitung hari utuh (23.59), hanya hari laporan yang s.d. 18.00.

    PYTHONUTF8=1 python -X utf8 jalan.py
"""
import datetime as dt, os, sys
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import firespot_hari
import penanganan_otomatis as po
import satelit

D = dt.date(2026, 12, 23)
KOSONG = 90   # byte; kepala kolom FIRMS asli 122 byte
cutoff = dt.datetime.combine(D, dt.time(18), satelit.WIB); kunci = satelit.kunci_firms()


def segarkan(x):
    src, u = x
    f = os.path.join(satelit.CACHE, f'{src}-{u}.csv')
    if u >= D - dt.timedelta(days=2) or not os.path.exists(f) or os.path.getsize(f) < KOSONG:
        t = satelit.csv_hari(src, u, cutoff, kunci, segar=True); return f'{src} {u}: {len(t.splitlines()) - 1}'


with ThreadPoolExecutor(4) as ex:
    print('tarik ulang:', [h for h in ex.map(segarkan, [(s, D - dt.timedelta(days=i)) for i in range(17) for s in firespot_hari.SUMBER]) if h])

seri_asli = firespot_hari.seri


def seri(hari_akhir, n, jam='17:00', kunci=None):
    lampau, h1 = seri_asli(hari_akhir - dt.timedelta(days=1), n - 1, '23:59', kunci)
    kini, h2 = seri_asli(hari_akhir, 1, jam, kunci)
    return {k: lampau.get(k, [0] * (n - 1)) + kini.get(k, [0]) for k in {*lampau, *kini}}, h1 + h2


firespot_hari.seri = seri
sys.argv = ['penanganan_otomatis.py', '--tanggal', D.isoformat(), '--jam', '18:00', '--sumber', 'firms', '--out', os.path.join(S, 'Revisi 1')]
po.utama()
