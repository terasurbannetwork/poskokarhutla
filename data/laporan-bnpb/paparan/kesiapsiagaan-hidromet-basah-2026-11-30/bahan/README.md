# Bahan masukan Paparan Kepala BNPB Kesiapsiagaan Hidromet Basah 301126

Semua berkas yang menjadi masukan paparan, naskah, rangkuman tindak lanjut, dan dua buku pedoman (Lengkap dan Praktis) untuk Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah bersama Menteri Dalam Negeri, 30 November 2026.

| Folder | Isi |
| --- | --- |
| `masukan/` | Berkas dari pemilik dan unit kerja: paparan Deputi 2, bahan awal 301126, daftar daerah penerima bantuan, buffer stock, progres penanganan, dan deck "fix banget" yang disunting pemilik sendiri (acuan Revisi 24) |
| `peraturan/` | Teks peraturan BNPB, Perka, Juklak, Juknis, dan Perpres 17/2018 hasil ekstraksi dari JDIH, dipakai untuk memeriksa pasal di deck dan buku |
| `olahan/` | Hasil olahan antara, misalnya peralatan per kabupaten/kota dari daftar penerima bantuan |
| `proyek-deck/` | Salinan proyek deck dari skill ppt-konsultan (`assets/proyek-hidromet-basah-301126`): spek `spek/bangun_spek.py`, data `data/hb/*.csv` dan `data/angka.json`, diagram `gambar/`, foto, peta, geo, logo, kredit foto, pustaka, dan tema. Folder `keluaran/` dan berkas cadangan `.bak` tidak disalin |

Keluaran ada di folder saudara:

- `Revisi 1` sampai `Revisi 24`: deck dan naskah paparan.
- `tindak-lanjut/`: rangkuman arahan Kepala BNPB dan tanggapan Mendagri.
- `pedoman-daerah/`: buku pedoman. Naskah Lengkap ada di `buku/naskah`, naskah Praktis di `praktis/naskah`, sampul di `sampul/`, dan hasil akhir di `final/`.

Bangun ulang buku:

```
cd pedoman-daerah/buku
PYTHONUTF8=1 py bangun_buku.py lengkap
PYTHONUTF8=1 py bangun_buku.py praktis
```

Catatan lisensi foto ada di `proyek-deck/kredit.json`. Foto puting beliung pada sampul buku berasal dari ruber.id dan tidak berlisensi bebas.
