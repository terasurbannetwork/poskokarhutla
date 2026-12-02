# Sisa pekerjaan semua paket (1 Des 2026)

Disusun ulang dari `PRIORITAS.md` dan semua `data/kajian-bnpb/*/TIKET.md`, lalu dicocokkan dengan kode dan riwayat commit.
Status tiap tiket sudah dirapikan di berkas TIKET masing-masing (papan status atau bagian "Status 1 Des 2026").
Paket di luar pemeriksaan 1 Des (Lapor Bencana `lapor-ai`, Tangga, InaRISK, Misi Udara, Insiden Kaya, Kerusakan satelit, Bekas longsor,
Penurunan tanah, InSAR gambut, Semai awan, Alun-alun terpadu, Pembiayaan risiko) memakai catatan 26 Nov dan ditandai "belum diperiksa ulang".

Tabel yang dulu dianggap basi dan kini sudah benar: SIPPA `/pipa` (papan SP diperbarui, perangkat lunak SP-003 sampai SP-055 dan SP-090 sampai SP-096 selesai),
Prakiraan lawan Kejadian PK-0 sampai PK-7 selesai, Laporan Berkala LB-00 sampai LB-13 selesai, Akun BPBD profil PIC PF-00 sampai PF-09 selesai,
Cakupan Wilayah CW-00 sampai CW-11 selesai, Data lanjutan BPBD LJ-00 sampai LJ-19 selesai, Lapor ke kejadian LK-00 sampai LK-12 selesai,
Potensi Hidromet PH-00 sampai PH-16 selesai, Dampak Peringatan DP-00 sampai DP-28 selesai atau digabung, Silang Sumber (kecuali SS-52) selesai.

Tanda: **[bisa]** dikerjakan Claude sekarang, **[tunggu]** tertahan pada pemilik, data, atau tiket lain.

## A. Sedang dikerjakan sekarang

Tidak ada pengerja yang tercatat jalan pada 1 Des 2026 di berkas TIKET. Pekerjaan Ruang Unit RU-047 sampai RU-065 dan PK-4, PK-7 yang dulu tercatat jalan sudah di-commit (44ae8ff8a, d448b2553, 3636f4773).

## B. Bisa dikerjakan Claude (urut PRIORITAS)

### P1
- **Ruang Unit (kedeputian)**: periksa RU-012, RU-041, RU-072, RU-086, RU-094 (belum terverifikasi); selesaikan RU-040 (kartu jam pascabencana dari `rrx1.py`).
  Tinjauan layar oleh pemilik untuk tiket "tinjau 26 Nov" di `http://localhost:8800/bnpb/unit`.
- **Lapor Bencana** (belum diperiksa ulang): LA-17, LA-18, LA-21, LA-56, LA-57.
- **Pantau Kabar**: KB-02, KB-03, KB-04 (basis Mac mini dan penarik), lalu KB-05 (migrasi `pmk_*` dan rute Worker), KB-06, KB-08, KB-09.
- **Operasi Udara**: UD-00 (skrip `uji:operasi`), lalu verifikasi atau bangun UD-01 sampai UD-11 dan UD-28 sampai UD-36 (rute armada, kontrak, personel, foto, formulir).
- **Kemitraan Kampus**: KM-C04 (tampilan Masalah), KM-C05, KM-C08 (pakar di worker), KM-C11, KM-D03, KM-D04, KM-D06, lalu KM-E sampai KM-H.
- **Kemampuan inti**: KI-73, KI-78 (verifikasi uji hijau), KI-82, KI-83, KI-84 (vonis uji lahar), KI-85 (`fwdet.py`), KI-86, KI-89 (`ahp.py`), KI-74 dan KI-77 (jalan, pengambilan bertahap).
- **Paritas Bencana**: PB-34b, PB-80 (belum terverifikasi); PB-61.n dan PB-81.n bila ada butir baru.
- **Docs Centurisk97**: DC-05 (skrip `npm run uji:docs`), DC-06 (alias host), DC-08 (langkah `bangun.py --cek` di workflow), DC-09 (tautan di kaki), DC-07, DC-11, DC-12, DC-19.
- **Silang Sumber**: SS-52 (pemakaian kalender di laporan). **Cek Kabar**: CK-09.
- **Tangga** (belum diperiksa ulang): TG-11. **Prakiraan Besok**: BS-9.
- Satu-satu: Desa Waspada DW-06, DW-11; Bot laporan BL-14 sampai BL-19 dan BV-04 sampai BV-20 (telusuri satu per satu), BL-18 setelah BL-13;
  Lapangan LP-047 dan OS-5 (rute ringkasan logbook langsung); Lifeline LF-09 (jalur data CI, pemilik memilih); Semai banjir SB-13 (HASIL-A menunggu CHIRPS);
  Juklak JK-7, JK-8, JK-9, JK-10, JK-21; Keterpaduan KP-20 (layar titik pengungsian); Kemitraan KM-H04 dan KM-H05;
  InaRISK IR-08, IR-09, Dashboard DB-01, DB-02, Misi udara MU-06, MU-11, Insiden Kaya IK-07, IK-08, IK-10, IK-12 (belum diperiksa ulang).

### P2 riset satelit (boleh gagal, tetap hipotesis)
- **Tsunami genangan**: TS-15 dan TS-16 uji balik (kriteria sudah beku), TS-17 `genangan.js`, TS-18 pasang ke tab Simulasi, TS-19 animasi, TS-20 bab metode, TS-21 bagian genangan,
  TS-22 gerbang, TS-23 prospektif, TS-24 sampai TS-29.
- **Kerusakan satelit** (belum diperiksa ulang): KS-03 uji balik banjir, KS-04 anggaran R2, KS-05 migrasi, KS-07 rute, KS-08 kartu Jitupasna, KS-09 karhutla.
- **Bekas longsor** (belum diperiksa ulang): LS-01 sampai LS-08.
- **Lereng bangunan**: LT-08 sampai LT-11, LT-13, LT-14 sesudah unduhan; layar LT-17 sampai LT-20 dan LT-22; LT-21 sebagian; fase 2 dan 3 LT-23 sampai LT-28.
- **Penurunan tanah** (belum diperiksa ulang): PT-02, PT-04, PT-05, PT-06, PT-09, PT-10, PT-12. **InSAR gambut**: IG-04, IG-05, IG-07.
- **Pembanding pantaukarhutla**: PKH-35, PKH-36, PKH-40, PKH-43 sampai PKH-45 (verifikasi), PKH-39 cek visual 5 insiden; tiket lain berstatus usulan.

### P3
- **SIPPA buku dan deck**: SP-005, SP-058 sampai SP-089 (naskah, gambar, registri angka, gerbang buku), butuh agent `penulis-kajian` (SP-085). SP-101, SP-103, SP-105 sampai SP-107, SP-111, SP-112, SP-114, SP-115 belum terverifikasi.
- **Semai awan** SA-22 sampai SA-35 (belum diperiksa ulang). **Alun-alun instansi** AT-01 sampai AT-12 (belum diperiksa ulang).
- **Pembiayaan risiko** PR-02 sampai PR-10 (belum diperiksa ulang). **Pemetaan relawan** HR-08, HR-09, HR-13 (HR-08 menunggu Q1 dan Q2).
- **Rantai Kejadian** RT-01 sampai RT-05, RT-07, RT-09 (dapat dimulai tanpa jawaban Q; pemetaan ke Buku Besar Siklus SK-112 perlu dicek lebih dulu).

## C. Tertahan pada pemilik

### Migrasi D1 produksi (belum terverifikasi sudah diterapkan, kecuali yang tertulis)
- Kemitraan Kampus: 0080 sampai 0084. SIPPA: 0057, 0058, 0059, 0070, 0072 sampai 0074.
- Lifeline 0141 dan 0142 (LF-11), 3W 0143 (TW-10), Kaji ulang 0147, Pembiayaan 0148, Pemetaan relawan 0149, tindakan operasi 0153, Dalops tindak lanjut 0128 (TL-07).
- Operasi Udara 0126 dan 0127, Keterpaduan 0138 dan 0139 (KP-25; 0132 sudah diterapkan), Paritas 0130, 0131, 0137.
- Lapor: data lanjutan 0161 dan 0165, PWA peringatan 0163, 0184, 0192, profil PIC 0166 dan 0167, Ruang Unit 0168 dan 0187 (RU-057), lapor ke kejadian 0169 dan 0170,
  segel 0171, 0172, 0179 (SG-14), Laporan Berkala 0178 dan 0179, EWS geofon 0176, genangan satelit 0174 (GS-09), semai sasaran 0181 dan 0182,
  orang hilang 0173, 0175, 0177, 0185, 0186, 0188 sampai 0191, migrasi 0163 dan 0166 dan 0167 dan 0168 dan 0170 yang disebut di catatan 26 Nov.
- Lapangan 0095, 0097, 0098, 0101 (LP-008, LP-018, LP-026: deploy 3 Nov menyiratkan sudah, tidak dicek ke produksi).
- Migrasi tiket KS-05, PR-*, HR-12 (0149), RU-057 menyusul.

### Kunci dan secret
`BPS_KEY` (IKK, rapor Ruang Unit), `PROFIL_KUNCI` (profil PIC), kunci VAPID (PWA peringatan), token Earthdata (GSMaP, kerusakan satelit, LF-10: LAADS menolak token, setujui aplikasi LAADS DAAC di akun Earthdata),
rahasia renlap SIPPA, `WA_KUNCI` dan `LAPANGAN_TOKEN` (OS-1, OS-2), kunci OpenRouter dan akun Meta (Pantau Kabar KB-07, KB-11), kunci OpenAQ (PKH-42), kunci API bot laporan (BL-13), akses MapBiomas (PKH-41).

### Izin dan isian
- Izin tertulis data dan CCTV pihak lain (EWS EW-06, EW-07, EW-08).
- Unduhan data lereng bangunan (DEMNAS lewat portal yang diketik pemilik sendiri, GLO-30, Overture, citra) untuk LT-05, LT-06, LT-07, LT-15, LT-16.
- Lembar isian HR-05 pemetaan relawan diisi pemilik sendiri, lalu `python3 -I scripts/pemetaan/uji_jujur.py --vonis`; label relevansi 60 masalah KM-C09; CSV pegawai LP-007; uji HP Android LP-017 dan LP-025 (OS-3).
- Judul Lampiran 9 LAKIP (37 judul Satu Data). Saklar `LAPOR_USUL` dan tinjauan LK-13 (migrasi 0169 dan 0170, jawaban Q4, Q5, Q6, Q10).
- Tinjauan layar di `http://localhost:8800` untuk Cakupan Wilayah, Pantau Kabar prototipe KB-01, Semai banjir SB-08, Ruang Unit.
- Gateway WA Mac mini mati sejak 4 Nov dan masih dijalankan dari salinan iCloud (RU-046, OS-6).

### Keputusan
- Rantai Kejadian: 12 pertanyaan tanpa bawaan (RT-08, RT-10 sampai RT-14 tertahan); RT-06 dummy tidak dikerjakan (aturan tanpa data dummy).
- LogPal: 14 pertanyaan tanpa bawaan (LG-06 sampai LG-22); Silang Sumber SS-30 mengikuti LG-14.
- Cek kabar Q2 (CK-08) dan Q6 (CK-07), InaRISK Q7, status `belum_mulai` Jam Aturan, ambang biaya U13, Paritas Q23 ambang aktivasi Pusdalops.
- Ruang Unit: kolom `dummy` di tabel 0187 dipertahankan atau dihapus; BAST hibah dan angkatan diklat (RU-100, RU-101, U10).
- Kerusakan satelit Q2 (gempa), Penurunan tanah Q1 (aturan izin LiCSBAS), Pembiayaan Q1 dan Q3 (saldo DSP dan PFB resmi, data Jitupasna historis).
- Lifeline LF-09 dan Kaji ulang KU-10: pilih jalur data CI. Segel SG-12 (QR di deck Python, bawaan: belum di fase 1).
- Docs DC-10 versi Inggris (Q4). Pantau Kabar Q1 (nomor atau grup piket), Q5 (UPS), Q6 (X ditunda), Q7. Kabar Alun-alun KA-08 (Q1), KA-10 (Q5), KA-11 (Q7).
- Lapangan OS-4 lingkup gabung `/relawan/saya`, `/lacak`, regu `/lapangan` ke `/petugas` (LP-048). Pemetaan relawan Q5 (HR-10).
- Semai banjir SB-20 sampai SB-25 (Q1, Q4, Q9, Q10, Q11, jawaban BMKG). Kemitraan Kampus KM-H03 (tiket dummy, dicabut oleh aturan 11 Nov).
- Juklak JK-11 (Q6) dan peran `irtama`, `ulp` (JK-7, Q1). Operasi Udara UD-12 sampai UD-17 (Q3 sampai Q9, Q11).

### Menunggu waktu atau data
- SS-03 arsip 30 hari, KU-12 sepuluh kejadian disahkan, SA-10 n >= 30, CK-07 arsip 60 hari, DP-07 uji balik status (n kurang dari 30, tetap hipotesis).
- SS-30 dan RU-036 data stok gudang (LogPal; RU-036 sudah di-commit, data nyata menunggu), SB-13 HASIL-A menunggu server CHIRPS.
