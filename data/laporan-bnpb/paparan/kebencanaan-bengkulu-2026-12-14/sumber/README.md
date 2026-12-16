# Paparan Kebencanaan Bengkulu, 14 Des 2026: cara bangun ulang (Windows)

Rupa sama dengan Paparan Kebencanaan Aceh 101226 Revisi 3: sampul, daftar isi, pembatas, dan penutup disalin dari deck itu,
halaman isi digambar ulang oleh `buat.py` dengan ukuran huruf dan warna yang sama.

```bash
cd data/laporan-bnpb/paparan/kebencanaan-bengkulu-2026-12-14/sumber
PYTHONUTF8=1 /c/Python314/python.exe buat.py "../Revisi 2"
PYTHONUTF8=1 ~/.claude/skills/ppt-konsultan/bnpb/.venv/Scripts/python.exe ~/.claude/skills/ppt-konsultan/bnpb/scripts/aturan_slide.py "../Revisi 2/Paparan Kebencanaan Bengkulu 141226.pptx"
```

| Berkas di `data/` | Asal |
| --- | --- |
| `kejadian_bnpb_2005_2026.json` | `data/gis-bnpb/kejadian_<tahun>.json` (gis.bnpb.go.id, diambil 13 Des 2026), baris Bengkulu |
| `status_prakiraan.json` | centurisk97.id `banjir/data/status.json`, 13 Des 2026 08.25 WIB |
| `risiko_gempa.json`, `gempa_merusak_bmkg.json`, `tsunami_katalog_bmkg.json`, `tsunami_runup.json` | `public/gempa/data/` |
| `karhutla.json` | centurisk97.id `data/peta_karhutla*.json`, hari terakhir 12 Des 2026 |
| `gunungapi.json` | centurisk97.id `banjir/data/gunungapi_status.json` (MAGMA), 13 Des 2026 |

## Yang perlu diketahui

- Bagian pertama berisi riwayat sejak 2005 dan banjir 2026, bukan "Banjir 2025" seperti deck Aceh: di Bengkulu banjir 2025 hanya menelan 1 jiwa.
- Generator `situasi_banjir.py` tidak dipakai langsung: ia memakai tanggal laporan sebagai tanggal kejadian dan membaca 300 KK terisolir di Seluma
  sebagai KK terdampak. Angka situasi di `KABUPATEN` disalin dari WA Koordalops 6 dan 7 Des 2026; WA 8 sampai 13 Des tidak memuat Bengkulu lagi.
  Rumah terendam dan rumah rusak diperiksa sama dengan tabel kejadian BNPB (assert di `buat.py`).
- Laporan ganda di tabel kejadian BNPB dihitung satu: banjir Kota Bengkulu 4 dan 6 Apr 2026, banjir Bengkulu Tengah 5 Apr 2026 (dua baris),
  longsor Bengkulu Utara 2 dan 6 Des 2015.
- Ruas Lais–Gunung Selan terputus sekitar 100 meter: keterangan BPBD Provinsi Bengkulu di beberapa media, 6 dan 7 Des 2026; tidak ada di WA Koordalops.
- Gempa 12 September 2007 memakai magnitudo 7,9 (Katalog Gempa Merusak BMKG); Katalog Tsunami BMKG menulis 8,1 dan NOAA 8,4.
- Luas karhutla provinsi 4.164 ha; jumlah per kabupaten/kota 4.093 ha karena pembulatan harian, jadi tabelnya tanpa baris Jumlah.

## Revisi 2 (13 Des 2026)

Pemilik minta satu halaman lagi di bab riwayat dengan dua grafik: kejadian semua bencana per tahun dan dampaknya per tahun (halaman 5; deck jadi 16 halaman).

- Grafiknya native (bisa disunting lewat Edit Data). Dampak dipecah tiga baris bersumbu tahun sama karena skalanya jauh berbeda.
- Batang rumah rusak 2007 (59.246, gempa) dipotong dengan tanda putus supaya tahun lain tetap terbaca.
- Kejadian = baris tabel kejadian BNPB, satu per kabupaten/kota terdampak. Jumlah 2008 sampai 2024 sama dengan DIBI. Untuk 2025 tabel ini memuat 20,
  sedangkan DIBI 81, karena DIBI memuat lebih banyak kejadian kecil dan jenis "Lainnya"; deck memakai tabel yang sama di semua halaman.
