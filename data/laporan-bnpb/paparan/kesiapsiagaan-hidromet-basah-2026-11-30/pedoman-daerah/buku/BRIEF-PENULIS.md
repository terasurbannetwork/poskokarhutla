# Brief penulis naskah: Pedoman Menghadapi Bencana Hidrometeorologi Basah

Buku pedoman BNPB untuk gubernur, bupati/wali kota, BPBD, OPD, camat, dan kepala desa, untuk menghadapi banjir, banjir
bandang, tanah longsor, cuaca ekstrem, serta gelombang ekstrem dan abrasi. Gaya dan ketegasan isi meniru Pedoman
Penetapan Status Keadaan Darurat Bencana (BNPB 2016); tampilan memakai mesin Buku Praktis BNPB.
Kerangka resmi (versi 6 bab) ada di `../KERANGKA.md` bagian "Versi ringkas: 6 bab". Ikuti judul bab dan subbab itu persis.

## Sumber yang BOLEH dipakai (satu-satunya)

1. Teks peraturan JDIH BNPB, satu berkas per peraturan:
   `C:\Users\USER\AppData\Local\Temp\claude\8477dca2efc2d380\3481944b-9021-4198-a529-79acf892ca84\scratchpad\dok\<id>.txt`
   (perban-2-2023 Rencana Kontingensi, perban-9-2025 RPKB Daerah, perban-2-2024 Sistem Peringatan Dini, perban-4-2022
   Pelaksanaan Peringatan Dini BNPB/BPBD, juklak-3-2022 Pengkajian Cepat, perka-3-2016 Sistem Komando, perka-24-2010
   Rencana Operasi, perban-4-2020 Dana Siap Pakai, perpres-17-2018 Keadaan Tertentu, perban-3-2018 Pengungsi, juknis-9-2023
   Data Pengungsi, perban-3-2022 Pemulihan Prasarana Vital, juklak-3-2023 Huntara, perban-7-2025 Destana, juklak-4-2026
   Gladi, juklak-5-2026 Peralatan, juklak-6-2026 SAR, juklak-7-2026 KIE, perban-6-2022 dan juklak-16-2025 Klaster Logistik,
   juklak-3-2024 Bantuan Logistik Kesiapsiagaan, perka-24-2014 Bantuan Logistik, perban-3-2025 Rambu, juknis-7-2023
   Klasifikasi kejadian, juklak-4-2023 Penilaian awal masyarakat, perka-13-2010 SAR). Basis data penuh: `...\scratchpad\hukum.db`
   (SQLite, tabel hukum_dok dan hukum_segmen; seed asli `D:\Project\Work\BNPB\poskokarhutla\data\hukum\seed.sql`).
   PERHATIAN: label pasal di seed bisa bergeser; kutip pasal sesuai label di berkas, dan tulis nomor pasal hanya bila
   teksnya benar-benar ada di sana. Juklak 10/2023, 4/2024, 6/2024, 6/2023 hanya berisi judul: boleh disebut judulnya,
   jangan dikutip isinya.
2. Pedoman Penetapan Status Keadaan Darurat Bencana 2016 (transkrip):
   `...\scratchpad\pedoman\pedoman.txt`. Batas 24 jam dan masa berlaku status HANYA bersumber dari sini.
3. Paparan Kepala BNPB Rakor 30 Nov 2026 (deck final 28 halaman, teks per halaman bisa diekstrak dengan pymupdf):
   `D:\Project\Work\BNPB\poskokarhutla\data\laporan-bnpb\paparan\kesiapsiagaan-hidromet-basah-2026-11-30\Revisi 24\Paparan Kepala BNPB Kesiapsiagaan Hidromet Basah 301126.pdf`
   dan naskah paparannya di folder yang sama. Angka paparan (375 kejadian Desember 2025, 542 BPBD, 218 kab/kota IKD rendah,
   Rp564,57 miliar, OMC 55 menjadi 27, dll) hanya dari sini. Delapan arahan Kepala BNPB di halaman 25.
4. Tanggapan Mendagri pada rakor (dari pemilik): bahan paparan dibagikan sebagai acuan rakor daerah; OMC lebih hemat
   daripada penanganan sesudah bencana; segera tanggapi peringatan dini BMKG dengan menetapkan status siaga darurat;
   anggaran darurat hanya atas dasar penetapan status yang sah agar tidak menjadi temuan BPK.
5. Riset praktik baik (boleh dipakai sebagai "contoh praktik" atau rujukan, dengan sebutan sumbernya): `RISET-PRAKTIK.md`.
6. Pustaka hukum di repo `D:\Project\Work\BNPB\poskokarhutla\data\hukum\` bila perlu teks tambahan.
Python: `C:\Users\USER\.claude\skills\ppt-konsultan\bnpb\.venv\Scripts\python.exe` (PYTHONUTF8=1, pymupdf tersedia).

## Larangan

- Tidak mengarang angka, pasal, batas waktu, nama produk, atau kewajiban. Yang tidak diatur peraturan ditulis sebagai
  anjuran ("disarankan", "dapat") dan diberi kalimat bahwa hal itu belum diatur peraturan.
- Tidak menyebut nama orang selain jabatan; tidak menyebut perusahaan; tidak menulis "Pantau Bencana" atau "Centurisk".
- Tidak menulis "aman". Tidak ada kurung siku. Tanpa tanda titik tengah "·". Tanpa emoji.
- Istilah: "rapid assessment" (bukan "kaji cepat") kecuali saat mengutip judul peraturan; "kab/kota" boleh di tabel,
  di kalimat tulis "kabupaten/kota".
- Bahasa Indonesia resmi EYD V, kalimat utuh, lugas; istilah baru dijelaskan dengan pola "X, yaitu Y". Hindari frasa
  puitis dan klise ("garda terdepan", "sinergi", "holistik", "tidak hanya ... tetapi juga" berulang).

## Format Markdown (mesin `data/kajian-bnpb/hitung-bencana/mesin`, baca `README.md` dan `../riset/KONVENSI-NASKAH.md` di sana)

- Satu berkas per bab di `naskah/`: baris pertama `# BAB n Judul Bab` (angka arab: BAB 1 sampai BAB 6).
  Lampiran: satu berkas per lampiran, baris pertama `# Lampiran n. Judul` (n = 1 sampai 9) supaya tiap lampiran masuk
  daftar isi.
- Subbab `## n.m Judul` (n.m sesuai bab; huruf A, B, C kerangka menjadi n.1, n.2, ...), sub-subbab `### n.m.k Judul`.
- Tabel: baris `Tabel n.m. Judul` tepat di atas tabel Markdown, baris `Sumber: ...` tepat di bawahnya. Nomor tabel per bab.
- Gambar: `![Gambar n.m. Judul](gbr/<berkas>.png)` lalu baris `Sumber: ...`. Gambar tersedia di `gbr/`:
  g-kris (empat untai KRIS), g-bulan (kejadian per bulan dan delapan provinsi), g-peta (kejadian per provinsi dan
  kelengkapan data DIBI), g-matriks (paparan banjir dan IKD per provinsi), g-status (tahapan status, pemicu, fokus,
  yang menetapkan, masa berlaku), g-mekanisme (alur 5 langkah sampai dukungan pusat tiba), g-dukungan (dukungan saat
  siaga dan tanggap darurat), g-pulalur (dukungan sampai pemulihan, alur hibah RR, nilai stimulan), g-sirene (sirene dan
  kesiapsiagaan), g-komando (5 langkah komando dan 4 aspek apel), g-omcfoto (foto OMC), g-logistik (logistik dan
  peralatan pengadaan 2026), g-stok (stok penyangga gudang), g-hibah (hibah RR 2026 dan tenggat), g-peran (peran
  kementerian, lembaga, TNI, Polri, pemda), g-arahan (delapan arahan), g-lprov1 dan g-lprov2 (tabel bantuan per provinsi).
  Lihat gambarnya (Read PNG) sebelum dirujuk, dan jelaskan isinya di teks; jangan hanya menempel gambar.
- Kotak: `:::kalimat` (satu kalimat kunci), `:::kartu` (`nilai | label`), `:::metode` (catatan abu), `:::tentang`.
- Daftar bernomor dan butir biasa boleh. Tidak ada HTML mentah.
- Setiap subbab: penjelasan (apa, mengapa), lalu langkah atau ketentuan (siapa, kapan, dokumen), lalu dasar hukumnya
  dalam kalimat atau kolom "Dasar". Utamakan tabel yang bisa langsung dipakai daerah.
- Pemeriksa bahasa: `py D:\Project\Work\BNPB\poskokarhutla\data\kajian-bnpb\standar-data-bencana\alat\cek_bahasa.py`
  (baca cara pakainya di berkas itu; jalankan untuk berkasmu dan perbaiki sampai 0 galat bila alat itu mendukung path).

## Laporan

Setelah selesai, laporkan: berkas yang ditulis, jumlah kata, daftar dasar hukum yang dikutip per subbab, dan daftar
hal yang kamu tulis sebagai anjuran karena tidak diatur peraturan. Jangan commit. Jangan ubah berkas di luar `naskah/`.
