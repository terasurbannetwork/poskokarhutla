"""Laporan Penanganan Pengendalian Karhutla 221226 Revisi 1: penanganan_otomatis.py --sumber firms, cut-off 18.00 WIB.

Kenapa FIRMS langsung, bukan situs: NOAA-20 kembali di FIRMS 22 Des 2026 dan terisi mundur untuk 20-21 Des. Situs sudah menghitung ulang
hotspot dan luas 20-21 Des (sama dengan hitungan ini), tetapi firespot 20 Des di arsipnya dibekukan sebelum NOAA-20 masuk (15, seharusnya 29)
dan titik hari ini di situs belum lengkap (47 dari 106 lokasi unik).
Firespot hari lampau dihitung hari utuh (23.59), sama dengan arsip situs dan kolom hotspot; hanya hari laporan yang s.d. 18.00.
CSV mentah 9-22 Des ditarik ulang 22 Des malam (cache lama 20-21 Des kosong untuk NOAA-20): cache/raw-lama-221226 menyimpan yang lama.
Penunggu lintasan dipotong jadi satu tarikan: NOAA-21 14.12 WIB sudah terbit (data sedunia 07.11-07.20 UTC berisi titik di Thailand, Myanmar, India),
hanya nol titik di Indonesia barat, sehingga penunggu akan menunggu 12 menit sia-sia.

    PYTHONUTF8=1 python -X utf8 jalan.py
"""
import datetime as dt, os, sys
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import firespot_hari
import penanganan_otomatis as po
import segar_situs

tunggu_asli = segar_situs.tunggu_lintasan
segar_situs.tunggu_lintasan = lambda D, jam, tarik: tunggu_asli(D, jam, tarik, maks=0)

seri_asli = firespot_hari.seri


def seri(hari_akhir, n, jam='17:00', kunci=None):
    lampau, h1 = seri_asli(hari_akhir - dt.timedelta(days=1), n - 1, '23:59', kunci)
    kini, h2 = seri_asli(hari_akhir, 1, jam, kunci)
    return {k: lampau.get(k, [0] * (n - 1)) + kini.get(k, [0]) for k in {*lampau, *kini}}, h1 + h2


firespot_hari.seri = seri
sys.argv = ['penanganan_otomatis.py', '--tanggal', '2026-12-22', '--jam', '18:00', '--sumber', 'firms', '--out', os.path.join(S, 'Revisi 1')]
po.utama()
