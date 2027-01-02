# Rekonstruksi Banjir Bandang Lampahan, 6 Desember 2026

Simulasi aliran dua dimensi dari data terbuka, paper IMRaD (Word dan PDF), peta 3D interaktif, dan video. Keluaran di `keluaran/Revisi 1/`.

- Bangun paper: dari `../hitung-bencana/mesin/`, jalankan `py bangun.py --urutan ../../rekonstruksi-banjir-lampahan/urutan.json --tanpa-gambar --word`.
- Hitung ulang (`kode/`, dijalankan dari satu folder kerja di luar repo): `dem.py`, `dtm.py`, `fab.py`, `imerg.py`, `sar.py` menarik data; `das.py` menyusun sub-DAS; `uji_swe.py` memeriksa mesin; `model.py utama k=4 simpan=1` menjalankan skenario utama; `analisis.py`, `gambar.py`, `ekspor.py`, `web/rakit.py` menyusun hasil. `imerg.py` membaca EARTHDATA_TOKEN dari lingkungan.
- Data mentah tidak disimpan. Bangunan dan jalan OpenStreetMap ditarik lewat Overpass API ke `osm.json`.
- Lisensi: FABDEM V1-2 CC BY-NC-SA 4.0, sehingga hasil genangan ini hanya untuk kajian nonkomersial dan tidak dipasang di layar publik. OpenStreetMap ODbL.
- Status: hipotesis kerja. Pengali hujan dipilih dari jam kejadian, belum diuji dengan pos hujan atau jejak muka air.
