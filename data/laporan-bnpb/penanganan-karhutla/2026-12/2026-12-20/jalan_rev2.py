"""Laporan Penanganan Pengendalian Karhutla 201226 Revisi 2: penanganan_otomatis.py apa adanya (situs, cut-off 18.00 WIB).

Revisi 1 menyaring CSV FIRMS sendiri (salinan pola 191226), sehingga koreksi kawah generator untuk kolom website 16-19 Des jadi nol.
Saringan kawah sudah ada di generator (satelit.hitung + selisih_kawah), jadi di sini tidak ada tambalan apa pun.

    PYTHONUTF8=1 python -X utf8 jalan_rev2.py
"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import penanganan_otomatis as po

sys.argv = ['penanganan_otomatis.py', '--tanggal', '2026-12-20', '--jam', '18:00', '--out', os.path.join(S, 'Revisi 2')]
po.utama()
