# RISET: apa yang sudah ada, apa yang baru, apa yang bukan wewenang kita

Tanggal: 1 Des 2026. Bahan: kode repo (berkas:baris disebut di tiap butir), `data/kajian-bnpb/kedeputian/riset/5-rehab-rekon.md`, paket Siklus, Lapor Lanjutan, Kerusakan Satelit, Segel Dokumen, Rantai, Lapangan, Pembiayaan Risiko. Pencarian korpus `qmd search "dana stimulan rumah rusak" -c induk -n 5` tidak menghasilkan butir, jadi tidak ada angka dari buku pegangan induk yang dipakai di sini.

## 1. Yang SUDAH ada (tidak dibangun ulang)

| Kemampuan | Letak | Cakupan | Celah untuk tujuan ini |
| --- | --- | --- | --- |
| Rekap rumah rusak per tingkat dari laporan sah | `src/rumah_rusak.js:185` (`rekapTingkat`), layar `public/rumah_rusak.js` | Hitungan RB, RS, RR per kab dan rentang tanggal; koordinat ~11 m; tanpa nama | Laporan awal, bukan hasil verifikasi; tanpa KK; tanpa tahap penanganan |
| Rumah per rumah tahap 2 | `src/lapor_lanjut_spek.js:28` (spek `rumah`: `kk`, `pemilik`, `nik_kk` bertanda pribadi, `tingkat`, `huni`, foto 2), `migrations/0161_lapor_data.sql:44` (`lj_objek`) | Data per objek, foto bergeotag, kolom `pribadi`, retensi 5 tahun, versi beku `lj_beku`, segel jenis `lj` | Berhenti di pendataan; tidak ada SK, dana, progres bangun, serah terima |
| Jitupasna dan R3P | `src/siklus_pulih.js`, `src/siklus_hitung.js:152` (stimulan 60/30/15, `asumsi-kebijakan`), `migrations/0123_sk_pulih.sql` (`sk_jitupasna`, `sk_jitupasna_baris`, `sk_r3p`, `sk_r3p_kegiatan`), `public/siklus/pulih.js` | Nilai kerusakan, kebutuhan, kegiatan lima sektor, jam 90 hari | Tingkat kab; baris Jitupasna adalah unit, bukan KK |
| Meja Rehab-rekon | `src/meja_spek.js:206` (`rehab`: status `jitupasna`, `usulan`, `disetujui`, `cair`, `dibangun`, `selesai`, `ditolak`; jumlah rumah RB, RS, RR; nilai usulan, disetujui, cair) | Satu baris per usulan kab; ambang macet 60 hari (`public/inti/jam_aturan.json:12`) | Agregat; tidak tahu rumah mana |
| Tarif dan acuan | `public/inti/jam_aturan.json:53` (`tarif_stimulan_juta`, `asumsi: true`); `public/bnpb/unit/rrp3.js:33` (huntap tidak boleh ganda dengan stimulan RB, Perka 15/2011 hlm. 41) | Label asumsi sudah ada | Teks Juklak 5/2024 tidak ada di repo |
| Foto bergeotag dan stempel | `public/petugas/stempel.js` (empat baris), `src/lapor_lanjut_spek.js:19` (`AMBANG`), EXIF dibuang di `src/rumah_rusak.js` (impor `buangExif`) | Foto kamera, waktu server, koordinat | Dipakai untuk absen dan pendataan, belum untuk progres bangun |
| Antrean luring | `public/inti/antre.js` (saluran `rahasia` hanya memori) | IndexedDB, kirim ulang saat ada sinyal | Dipakai ulang apa adanya |
| Segel | `src/segel.js:39` (`batchBersegel`), `migrations/0171_segel.sql:8` dan `0179_segel_berkala.sql:15` (daftar `jenis` ditutup oleh CHECK), halaman `public/verifikasi.*` | Segel menempel titik beku; hanya sampul | Jenis `rd` belum ada; perlu migrasi pembangunan ulang seperti 0179 |
| Cakupan wilayah BPBD | `src/lapor_meja_hak.js:24` (`cakupanMeja`), `:39` (`dalamWilayah`) | Satu aturan wilayah | Dipakai ulang |
| Buku Besar Kejadian | `src/siklus_kejadian.js`, `migrations/0120_sk_kejadian.sql` (`sk_kejadian`, `sk_kejadian_kab`, `sk_jejak`) | Satu nomor `KJ-` per kejadian | Dipakai sebagai kunci tautan |
| Log tindak lanjut | `src/dalops_tindak.js`, `migrations/0128_dl_tindak.sql` | Status plus riwayat append-only | Pola dipakai; mesin ini tidak dicampur karena kuncinya per usulan langkah |

## 2. Yang BARU (hanya ini)

1. Satu baris per rumah per KK untuk penanganan (`rd_rumah`), dengan tautan opsional ke `lj_objek`.
2. Riwayat tahap append-only per rumah (`rd_jejak`).
3. Dana per tahap pencairan per rumah, terpisah dan terkunci peran (`rd_dana`).
4. Foto progres bertitik (`rd_foto`) berikut penanda jarak dan umur.
5. Titik beku serah terima (`rd_serah`) dan segel jenis `rd`.
6. Papan per kab dan nasional (hitungan), daftar macet, dan tanda selisih terhadap meja `rehab` dan Jitupasna.
7. Impor CSV hasil verifikasi atau SK penerima.

## 3. Yang bukan wewenang atau bukan tujuan

| Hal | Alasan |
| --- | --- |
| Menentukan siapa berhak atau berapa haknya | Hanya SK dan dokumen resmi; sistem mencatat, tidak memutuskan (D10). |
| Menggantikan E-Proposal, E-Pelaporan, atau Aplikasi Mapping Aset BNPB | Sistem resmi tertutup (`riset/5` bagian 2); modul ini pelengkap internal dan tidak mengklaim berstatus resmi. |
| Hibah RR ke pemda (Perban 4/2024) | Level kab, bukan per KK; pertanyaan terbuka Rantai Q4 dan Q5 tidak dijawab di sini (D19). |
| Memeriksa penerima ganda antarkejadian dari nama atau NIK | Larangan pencocokan orang (D9). |
| Foto wajah, vektor wajah, penilaian struktur | Di luar keputusan. |
| Dana tunggu hunian, huntara, huntap | Jalur lain (Q13). |

## 4. Temuan acuan peraturan (sumber yang sudah dikutip di repo)

- Perban BNPB 5/2017 Pasal 2 ayat (2) dan (3): R3P paling lama 90 hari, dimulai saat tanggap darurat (`kedeputian/riset/5-rehab-rekon.md` bagian 1). Dipakai sebagai konteks jam, bukan aturan jejak.
- Perka BNPB 15/2011 hlm. 40 (nilai kerusakan = unit x tingkat x harga satuan) dan hlm. 41 (pemeriksaan ganda). Dipakai sebagai konteks.
- Juklak 5/2024 tentang Bantuan DSP Stimulan Perbaikan atau Pembangunan Kembali Rumah: judul ada di `public/data/bnpb/hukum/katalog.json`, **teks tidak ada di korpus**. Tidak ada angka dari teks ini yang dikutip di paket ini.
- Juklak 9/2024 (hibah RR) mengatur foto geotag 0, 50, 100 persen untuk hibah RR; dipakai hanya sebagai usulan pola, bukan sebagai aturan DSP rumah (Q4).
- Perban 4/2024 Pasal 5 huruf e: hibah RR tidak membiayai aset rusak milik pemerintah desa; relevan untuk menjaga batas D19.
- Juklak 1/2023 dan 15/2025 (dana tunggu hunian Rp600.000 per bulan, 3 bulan): jalur terpisah (Q13).

## 5. Pelajaran dari kasus nyata di repo

- Layer BNPB gempa NTT 2026 memberi kolom verifikasi `verif_rb`, `verif_rs`, `verif_rr` per kab, di samping angka laporan: artinya lembaga sendiri memisahkan laporan dari verifikasi. Paket ini memakai pemisahan yang sama (D1).
- Layanan survei publik "perangkat penilaian awal" terbuka dengan nama dan kontak responden (`riset/5` bagian 2): pelajaran negatif; data KK tidak boleh terbuka dan tidak dipanen (D7, D15).
- Rumah rusak Cianjur 2022 (24.427 titik) menunjukkan skala satu kejadian besar: desain harus tahan puluhan ribu baris per kejadian, daftar berhalaman, hitungan di sisi server per kab (DESAIN-TEKNIS bagian 6, ranjau kuota baca D1).
