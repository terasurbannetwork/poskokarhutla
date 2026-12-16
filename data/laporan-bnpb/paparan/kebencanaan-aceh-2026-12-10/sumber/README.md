# Paparan Kebencanaan Aceh, 10 Des 2026: cara bangun ulang (Windows)

Pola sama dengan Paparan Kebencanaan Aceh 161126 dan Sumatera Barat 231126, ditambah revisi pemilik 22 Nov 2026
(sampul tanpa pil kota-tanggal, kolom Mulai banjir dan Surut, prakiraan satu halaman, halaman hujan BMKG dan sungai dibuang).

| Berkas | Isi |
| --- | --- |
| `bangun_spek_banjir_prov.py` | pembangun spek, hanya Aceh (salinan `assets/proyek-wilayah/spek/` di skill) |
| `banjir-aceh.json` | spek deck |
| `data/*.csv` | tabel turunan Aceh (DIBI 2025, risiko gempa, karhutla) |
| `impor-situasi-banjir-aceh.pptx` | slide situasi banjir dari generator, diimpor ke halaman 6 sampai 9 |

Teks WA Koordalops tidak disimpan di repo (repo publik). WA 5 sampai 9 Des dibaca dari Drive Bot WA
(`Bahan WA/2026/12. Desember 2026/...`, pesan berawalan "Yth. Bapak Kepala BNPB"), disalin ke folder di luar repo.

Di Windows, `assets/proyek-wilayah` disusun ulang 9 Des 2026 dari `proyek-bnpb` (tema, kredit, pustaka, angka, skenario-hidromet,
geo, logo, foto `bencana-rob.jpg`) ditambah entri pustaka `bnpb-dibi-2026-11-01`, karena folder aslinya hanya ada di Mac.

## Urutan

```bash
# 1. slide situasi banjir
cd data/laporan-bnpb/generator
PYTHONUTF8=1 /c/Python314/python.exe situasi_banjir.py --prov Aceh --lengkap --hari 4 --tanggal 2026-12-10 \
  --wa <wa-koordalops 5-9 Des di luar repo> --keluar <folder-sementara>
cp "<folder-sementara>/Situasi Banjir Aceh 101226.pptx" ~/.claude/skills/ppt-konsultan/bnpb/assets/proyek-wilayah/data/sumut-aceh/impor/aceh.pptx

# 2. data situs ke assets/proyek-wilayah/data/sumut-aceh/ (centurisk97.id)
#    data/peta_karhutla.json, data/peta_karhutla_kab.json, data/peta_karhutla_wil.json, gempa/data/risiko.json, banjir/data/gunungapi_status.json

# 3. spek lalu deck
cd ~/.claude/skills/ppt-konsultan/bnpb
export PYTHONUTF8=1 PATH=".venv/Scripts:$PATH" SOFFICE="/c/Program Files/LibreOffice/program/soffice.exe"
.venv/Scripts/python.exe assets/proyek-wilayah/spek/bangun_spek_banjir_prov.py
.venv/Scripts/python.exe scripts/winshim.py scripts/deck.py assets/proyek-wilayah/spek/banjir-aceh.json "<repo>/.../Revisi N/Paparan Kebencanaan Aceh 101226.pptx" --pdf --akar assets/proyek-wilayah
.venv/Scripts/python.exe scripts/aturan_slide.py "<pptx>"
```

## Perubahan 9 Des 2026

- Generator `situasi_banjir.py`: titik koma ikut memecah butir kerusakan (WA Aceh Singkil dan Gayo Lues saling menimpa),
  keterangan ukuran di ekor butir panjang dibuang, sumbu grafik bertitik ribuan tanpa bergantung locale (D-16 di Windows).
- Pembangun spek: gunung api berprovinsi "Daerah Istimewa Aceh" ikut terbaca (Peut Sague, Seulawah Agam); bila semua Normal, satu kolom gabungan.
- Mesin `deck.py` di Windows: kunci sampul `tanpa_tanggal` dipasang (sudah ada di Mac).

Sisa QA (D-17 perkiraan judul 3 baris, T-7 kartu Siaga) ada di slide impor generator, sama dengan deck Sumbar 23 Nov.
T-8 halaman 7: kalimat kondisi Bener Meriah dikutip apa adanya dari laporan Koordalops.

## Revisi 2 (9 Des 2026): cangkang deck 161126 Revisi 1

Pemilik minta rupa sama persis dengan Paparan Kebencanaan Aceh 161126 Revisi 1. Revisi 1 101226 ditolak.

1. `SB_TANPA_MULAI=1 python situasi_banjir.py --prov Aceh --lengkap --hari 4 --tanggal 2026-12-10 --wa <WA Koordalops 5-9 Des> --keluar <tmp>`. Kolom Mulai Siaga dan Hujan 3 Hari dibuang, mengikuti pola 161126.
2. `bangun_spek_banjir_prov.py`, lalu `deck.py banjir-aceh.json`. Hasilnya deck 14 halaman, dipakai sebagai bahan impor saja.
3. `python buat_cangkang.py <deck langkah 2> "Revisi 2/Paparan Kebencanaan Aceh 101226.pptx"`. Skrip ini memasang halaman 6-10 (situasi banjir 10 Des) dan mengganti angka karhutla halaman 13 ke data 9 Des di cangkang 161126. PDF diekspor lewat PowerPoint.
