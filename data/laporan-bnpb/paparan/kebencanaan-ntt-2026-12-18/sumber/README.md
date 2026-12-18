# Paparan Kebencanaan Nusa Tenggara Timur, 18 Desember 2026

- Bangun: `PYTHONUTF8=1 python buat.py "../Revisi 1"` dari folder ini. Keluaran di `../Revisi 1/`. Butuh `alat.py` di folder `bencana-sosial-papua-2026-12-16/sumber/`.
- `data/kejadian_bnpb_2005_2026.json`: Data Bencana Indonesia BNPB, ditarik 14 Desember 2026.
- `data/zom.json`: Prediksi Musim Hujan 2026/2027 BMKG, 28 zona musim.
- `data/prakiraan.json`: prakiraan sistem 15 sampai 17 Desember; segarkan sebelum 18 Desember.
- `data/foto-sampul.jpg`: BNPB, 16 Agustus 2026, Wikimedia Commons, domain publik.
- Progres huntara berasal dari media dengan tanggal berbeda per kabupaten (tertulis di slide). Ganti bila ada data Kedeputian Rehabilitasi dan Rekonstruksi.
- Kebutuhan stimulan Rp917 miliar dihitung: 15.346 x Rp30 juta + 30.423 x Rp15 juta.

## Revisi 2 (16 Desember 2026)

Pemilik: "bikin yang general ... gausah personalized kayak pemulihan gempa flores ... ini paparan kebencanaan". Susunan umum tanpa pembatas bab: 01 Kondisi Umum Kebencanaan (ringkasan, kejadian per tahun dan per kabupaten/kota sejak 2016, dampak per jenis sejak 2005), 02 Ancaman Musim Hujan (awal musim per kabupaten/kota, prakiraan dan gunung api), 03 Penanganan Bencana 2026 (gempa Flores, rumah rusak dan huntara), 04 Langkah Penanganan (5 langkah). Slide Sikka dan bahan laporan per unsur dibuang. `buat.py` membangun Revisi 2; `buat_rev1.py` membangun Revisi 1.

## Revisi 5 (17 Desember 2026)

Pemilik: "Masukin paparan ntt ... Pervarui data ... Besok digunakan". Slide 10 baru di bagian 03: penyaluran logistik Pos Pendukung Logistik Nasional Gudang BNPB Jatiasih per 16 Desember 2026 (bahan asli di `data/logistik-161226/`: teks WA dan dua infografis). Langkah jadi slide 11, penutup slide 12; naskah ikut (`naskah/`, 12 slide).
- Poslog Maumere memakai 31.605 kg dari teks WA. Infografis rekapitulasi menulis 11.605 kg, tetapi hanya 31.605 yang cocok dengan jumlah truk 189.571 kg dan tujuan Maumere 672.256 kg (diperiksa `assert` di `buat.py`).
- Persentase tersalurkan dihitung 2.219.053 / 2.220.042 = 99,96%; infografis menulis 99,97%.

## Revisi 6 (17 Desember 2026)

Pemilik: "segarin prakiraan slide 7 buat 18-20 des". `data/prakiraan_171226.json` = status.json centurisk97.id 17 Des 2026 07.49 WIB (kecamatan NTT). Berkas itu baru memuat 16 sampai 19 Desember; `buat.py` memakai 18, 19, dan 20 Desember yang tersedia, jadi 20 Desember otomatis masuk bila berkasnya ditarik ulang. Hasil 18 sampai 19 Desember: longsor Awas di 7 kecamatan (Ende 6, Sikka 1), longsor Siaga 6, banjir Siaga 6. Status gunung api dicek ulang lewat /api/gunungapi/terbaru 17 Desember: tetap empat Level II. `prakiraan.json` lama (15 sampai 17 Desember) tetap untuk `buat_rev1.py`.

## Revisi 7 (17 Desember 2026)

Pemilik (lewat WA tim, 17 Des): paparan "Kseluruhan, termasuk yg akan datang". Susunan: 01 Kondisi Umum (3-5), 02 Ancaman ke Depan (6-8; slide 8 kalender ancaman per bulan semua jenis 2005-2026, dimulai Desember), 03 Penanganan Kejadian 2026 (9 kejadian lain 2026, 10 gempa Flores, 11 rumah dan huntara, 12 logistik), 04 Langkah (13). Ringkasan ditutup ancaman ke depan.
- `data/laphar_ntt_2026.json`: Laporan Harian BNPB. Gempa Flores 12 Nov (156 meninggal, 26.672 mengungsi, 54.239 rumah, 528 huntara, status transisi s.d. 27 Des) dan per kabupaten 9 Nov (meninggal langsung dan tidak langsung, pengungsi, kebutuhan R3P sementara). Entri NTT terakhir di WA Koordalops adalah 12 Nov. Kejadian lain 2026 dari arsip laphar terurai (kekeringan Sabu Raijua 95.082 jiwa, laphar 22 Sep).
- Prakiraan bulanan BMKG tidak bisa ditarik (Cloudflare memblokir Playwright 17 Des; skala bulan di /prediksi basi), jadi slide ancaman memakai pola kejadian per bulan. `alat/tarik_bmkg_kec.mjs` tetap ada untuk dicoba lagi.

## Revisi 8 (17 Desember 2026)

- Langkah keenam: kemarau 2027 (pemilik: "tambahin langkah kemarau 2027"); judul slide 3 dan 13 jadi enam langkah, kalimatnya netral tanpa "perlu menyepakati".
- Kalender ancaman (slide 8) diperbesar supaya ruang kosong di bawahnya hilang.
- Slide 9 jadi "Kejadian bencana 2026": gempa Flores ikut dihitung sebagai satu kejadian dengan angka Laporan Harian BNPB 12 November (31 kejadian).
- Nama kabupaten/kota di peta slide 4 dan 6, ditaruh di laut dengan garis tipis (`LETAK`, `nama_kab`). Slide 7 tanpa nama karena sudah ada label gunung api.
- Catatan teks polos jadi kotak abu berikon dengan kata kunci tebal (`catatan`).
- Ikon di samping judul slide dihapus (`K.ikon_judul = False`; opsi baru di `alat.py` Papua, bawaannya tetap berikon).

## Revisi 9 (17 Desember 2026)

Bahan: laporan WA Tim Pendampingan BNPB per kabupaten 16 Desember, infografis huntara Manggarai Timur, Nagekeo, Ende, dan rencana distribusi bantuan logistik dan peralatan TA 2026 untuk BPBD se-NTT (`data/tim-pendampingan-161226/`, `data/logpal_bpbd_2026.json`).

- Slide 10: pengungsi per 16 Desember (23.383 jiwa, enam kabupaten; Ende tidak melapor) dan kolom akhir status transisi per kabupaten. Nagekeo 26 Des, Manggarai dan Manggarai Timur 27 Des, Ngada 16 Des, Sikka dan Manggarai Barat 10 Mar 2027.
- Slide 11: progres huntara tujuh kabupaten per 16 Desember (1.366 dari 4.623 selesai). Tanggalnya sudah sama, jadi angkanya dijumlah.
- Slide 13 baru: rencana bantuan 15 kendaraan, 3 perahu, tenda, lampu, dan barang untuk BPBD provinsi dan 22 kabupaten/kota. Lembata dan Rote Ndao tanpa jumlah kendaraan dihitung satu unit.
- Langkah 5 dan ringkasan mengikuti status transisi per kabupaten.
- Meninggal dan R3P tetap Laporan Harian BNPB 9 November. Laporan Manggarai 16 Des mengunci 46 MD dan mencatat 21 kematian lain yang tidak masuk kategori (jumlah 67, sama dengan yang tampil).
