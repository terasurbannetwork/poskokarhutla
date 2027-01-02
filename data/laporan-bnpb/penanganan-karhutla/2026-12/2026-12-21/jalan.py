"""Laporan Penanganan Pengendalian Karhutla 211226 Revisi 1: penanganan_otomatis.py --sumber firms (semua kolom dari FIRMS langsung), cut-off 18.00 WIB.

Kenapa bukan situs: NOAA-20 NRT tidak ada di FIRMS sejak 20 Des 2026 (data_availability berhenti 19 Des), jadi peta_karhutla.json situs menolak hari UTC
20 Des ("hari UTC tidak utuh") dan berhenti di 19 Des. Hotspot, luas, belum padam, padam, firespot dihitung dari NOAA-21 + MODIS. Luas memakai
bobot satu satelit penuh (peta_karhutla.bobot, aturan hilang satu Indonesia 21 Des 2026). Kawah gunung api keluar (satelit.hitung).

    PYTHONUTF8=1 python -X utf8 jalan.py
"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import penanganan_otomatis as po

sys.argv = ['penanganan_otomatis.py', '--tanggal', '2026-12-21', '--jam', '18:00', '--sumber', 'firms', '--out', os.path.join(S, 'Revisi 1')]
po.utama()
