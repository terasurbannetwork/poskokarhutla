# Pra-registrasi: perbandingan metode peta kerawanan banjir per kecamatan

Tanggal: 26 November 2026. Ditulis SEBELUM fitur baru mana pun digabung dengan label, dan sebelum skrip model
(`kw_model.py`) pernah dijalankan pada data nyata. Sha berkas ini dicatat di `kw_model.sidik` sebelum `buka`.
Asal permintaan: pemilik minta model kerawanan berakurasi tinggi, beberapa metode dibandingkan, parameter dari
kajian `data/kajian-bnpb/prediksi-banjir-gis/`.

## 1. Pertanyaan

1. Metode mana (AHP pustaka, frequency ratio, regresi logistik, random forest, XGBoost) paling tepat menunjuk
   kecamatan yang sering banjir pada periode yang belum dilihat model, di provinsi yang tidak dipakai melatih?
2. Apakah faktor fisik dari riset (medan, hujan ekstrem, tutupan lahan, tanah, sungai, pantai) menambah ketepatan
   di atas kepadatan penduduk?
3. Apakah model gabungan (fisik + paparan + riwayat) lebih tepat dari riwayat kejadian saja?

## 2. Status data uji (jujur sejak awal)

Label uji 2022-2025 Groundsource per kecamatan SUDAH PERNAH DIBUKA sekali oleh `model_bahaya.py` (1 Nov 2026,
vonis gagal). Uji ini adalah pembukaan ke-2 untuk keluarga peta kerawanan kecamatan. Karena itu:
- selang kepercayaan dikoreksi Bonferroni (bagian 7);
- hasilnya diberi label "uji pakai ulang", bukan uji murni;
- uji murni hanya mungkin dengan label 2026 ke atas (prospektif), di luar pra-registrasi ini.
Label dibangun ulang di mesin Windows dari parquet Zenodo yang sama; bila ringkasannya berbeda dari
`public/banjir/data/label_kec_ringkas.json`, perbedaan dicatat sebagai amandemen sebelum `buka`.

## 3. Unit dan label

- Unit: 7.270 kecamatan (kunci `prov|kab|kec`, `bahaya.poligon_kec()`).
- Hitungan: `n_th` per kecamatan per tahun dari `data/raw/banjir/label_kec/label_kec.json` (aturan `model_bahaya.py`).
- Label biner tiap jendela W: Y_W = 1 bila jumlah n_th dalam W >= persentil 75 jumlah itu atas seluruh 7.270
  kecamatan (kecamatan tanpa entri = 0), selain itu 0. Persentil dihitung per jendela, tanpa melihat fitur.
- Jendela:
  - Desain F (fisik saja): latih Y_1621 (2016-2021), uji Y_2225 (2022-2025).
  - Desain G (gabungan, memuat riwayat sebagai fitur): latih Y_1921 dengan riwayat dari 2016-2018; uji Y_2225
    dengan riwayat dari 2019-2021. Riwayat selalu dari tiga tahun tepat sebelum jendela sasaran, sehingga fitur
    riwayat tidak pernah tumpang tindih dengan labelnya.
- Kepekaan tanpa vonis: label dari `n_th_tunggal` (poligon kecil di satu kecamatan), aturan sama.

## 4. Fitur (dibekukan; berkas di `data/raw/banjir/kerawanan/`)

Kelompok F (fisik dan ukuran):
- medan (`fitur_medan.json`, GLO-90): elev_p10, elev_p50, elev_p90, relief, lereng_rata, lereng_p90,
  porsi_landai, twi_rata, twi_p90, hand_rata, hand_p50, porsi_hand2, porsi_hand5, lengkung_rata, jarak_alur_p50,
  kerapatan_alur;
- hujan (`fitur_hujan.json`, CHIRPS 1991-2021): hujan_maks1_rata, hujan_maks3_rata, hujan_p99, hujan_rp10,
  hari_lebat, hari_sangat_lebat, hujan_tahunan;
- lahan dan tanah (`fitur_lahan.json`, WorldCover 2020, SoilGrids): lahan_bangun, lahan_tani, lahan_pohon,
  lahan_semak_rumput, lahan_basah, lahan_air, lahan_terbuka, tutup_kedap, tanah_lempung, tanah_pasir;
- sungai dan pantai (`fitur_sungai.json`, HydroRIVERS, Natural Earth): jarak_sungai100_p50, jarak_sungai1000_p50,
  hulu_maks_log, debit_maks_log, dilintasi_sungai100, jarak_pantai_p50, pesisir;
- ukuran: log10 luas kecamatan km2 (label adalah hitungan, kecamatan luas wajar lebih sering).

Kelompok R (paparan dan riwayat), hanya untuk desain G:
- log10(1 + kepadatan penduduk) dan log10(1 + penduduk) dari `risiko_kecamatan.json` dan `bahaya_kelas.json`;
- riwayat Groundsource kecamatan: log(1 + jumlah n_th tiga tahun sebelum jendela sasaran);
- riwayat DIBI kabupaten per 100 ribu penduduk 2008-2021 (`kej_100rb_latih` di `faktor_kec.json`);
- InaRISK persen zona sedang+tinggi dan persen zona tinggi (`bahaya_kelas.json`).

Aturan data hilang: fitur yang null di > 20% kecamatan dibuang SEBELUM label dimuat (dicatat di keluaran).
Sisanya: XGBoost memakai NaN apa adanya; regresi logistik, random forest, dan frequency ratio mengisi median lipatan
latih. Tidak ada fitur baru yang boleh ditambahkan sesudah `buka`.

## 5. Metode (setelan dikunci, tanpa penyetelan pada data uji)

| Kode | Metode | Setelan |
| --- | --- | --- |
| AHP | Bobot pakar dari pustaka (Geodemy 8 faktor, `RISET-KAJIAN-LUAR.md` §2.1), tanpa belajar dari label | curah hujan 25 (hujan_tahunan, sesuai bahan aslinya), elevasi 20 (elev_p50, makin rendah makin rawan), lereng 15 (lereng_rata, makin landai makin rawan), kerapatan drainase 15 (kerapatan_alur, naik), penggunaan lahan 10 (tutup_kedap, naik), tanah 8 (tanah_lempung, naik), jarak sungai 4 (jarak_sungai100_p50, makin dekat makin rawan); geologi 3 tidak tersedia, bobot dinormalkan ke 97. Tiap faktor jadi skor 1-5 menurut kuintil nasional |
| FR | Frequency ratio | Tiap fitur F dibagi desil (batas dari lipatan latih); FR kelas = porsi positif / porsi kecamatan; skor = jumlah FR semua fitur |
| LR | Regresi logistik L2 | fitur distandarkan pada lipatan latih, C = 1,0, max_iter 5000 |
| RF | Random forest | 500 pohon, min_samples_leaf 10, max_features sqrt, benih 20261126 |
| XGB | XGBoost | 500 pohon, max_depth 4, learning_rate 0,03, subsample 0,8, colsample_bytree 0,8, min_child_weight 5, reg_lambda 1, benih 20261126 |

Desain F: AHP, FR, LR, RF, XGB memakai kelompok F. Desain G: FR, LR, RF, XGB memakai F + R.

Pembanding tanpa vonis sebagai model:
- B_pend = log kepadatan penduduk;
- B_riw3 = riwayat Groundsource tiga tahun sebelum jendela uji (2019-2021);
- B_riw6 = riwayat 2016-2021 (sama dengan pembanding `model_bahaya.py`, untuk kesinambungan);
- B_ina = InaRISK persen zona sedang+tinggi.

## 6. Pemisahan

- Utama (E1): validasi silang berkelompok per PROVINSI, 5 lipatan, provinsi diacak dengan benih 20261126.
  Model dilatih pada label jendela latih di provinsi latih, lalu memberi skor untuk kecamatan di provinsi uji.
  Skor dinilai terhadap label jendela uji. Jadi kecamatan yang dinilai tidak pernah dilihat model, baik provinsinya
  maupun periodenya. Batas kuintil AHP dan desil FR dihitung dari lipatan latih saja.
- Kepekaan (E2), tanpa vonis: tinggalkan satu pulau besar (Sumatra, Jawa-Bali, Kalimantan, Sulawesi,
  Nusa Tenggara-Maluku-Papua).

## 7. Ukuran dan vonis

- Ukuran utama: AUC dari skor di luar lipatan atas semua kecamatan bernilai. Tambahan tanpa vonis: AUC-PR,
  presisi dan recall pada 25% skor teratas, skor Brier dan reliabilitas (untuk LR, RF, XGB), AUC per pulau.
- Selang: bootstrap 1.000 ulangan atas provinsi (blok), berpasangan untuk selisih, benih 20261126.
- Keluarga uji: 5 (desain F) + 4 (desain G) = 9 perbandingan; selang dua sisi 1 - 0,05/9 = 99,44%.
- Vonis:
  - VF(m): batas bawah selang 99,44% [AUC(m, desain F) - AUC(B_pend)] > 0 -> faktor fisik menambah di atas
    penduduk.
  - VG(m): batas bawah selang 99,44% [AUC(m, desain G) - AUC(B_riw3)] > 0 -> model lebih tepat dari riwayat.
  - Model boleh disebut "lebih akurat dari riwayat" hanya bila VG lolos. Bila beberapa lolos, yang dipilih adalah
    AUC tertinggi; bila tak ada, B_riw3 tetap acuan dan semua model berlabel "Hipotesis, belum lolos uji".
- Kepentingan faktor (tanpa vonis): permutation importance pada skor di luar lipatan (penurunan AUC, 20 ulangan)
  untuk XGB dan LR, serta rata-rata |SHAP| XGB (TreeSHAP bawaan xgboost). Ini menjelaskan model, bukan sebab fisik.

## 8. Yang tidak boleh dilakukan sesudah `buka`

Mengubah label, jendela, fitur, setelan, pemisahan, atau ambang vonis; menjalankan ulang dengan benih lain lalu
memilih yang terbaik; melaporkan AUC latih sebagai akurasi. Perubahan apa pun = amandemen tertulis di bagian 9
dengan alasan, dan hasilnya dilaporkan sebagai eksplorasi.

## 9. Amandemen

A-1 (26 Nov 2026, sebelum fitur mana pun digabung dengan label dan sebelum `buka`; keputusan pemilik): sumber medan
utama diganti FABDEM 30 m (Hawker dkk. 2022, DEM tanah asli tanpa gedung dan pohon; lisensi nonkomersial, hanya lab),
berkas `fitur_medan_fabdem.json`, nama dan definisi fitur sama dengan bagian 4. Semua desain F dan G di bagian 5-7
memakai medan FABDEM. GLO-90 (`fitur_medan.json`, DSM) menjadi pembanding sumber DEM:
- dua perbandingan tambahan: AUC(XGB_F) - AUC(XGB_F_glo) dan AUC(XGB_G) - AUC(XGB_G_glo), dengan *_glo = setelan
  sama tetapi kelompok medan dari GLO-90;
- keluarga uji menjadi 11 perbandingan; selang dua sisi 1 - 0,05/11 = 99,55% untuk semua vonis;
- vonis sumber DEM: VD(d) = batas bawah selang [AUC(XGB_d) - AUC(XGB_d_glo)] > 0, d dalam {F, G}. Bila tidak lolos,
  ditulis "FABDEM tidak terbukti menambah di atas GLO-90", bukan "sama saja".
Aturan null 20% diterapkan terpisah pada tiap sumber medan.

A-2 (26 Nov 2026, sebelum fitur mana pun digabung dengan label dan sebelum `buka`): pengolahan medan. Di ubin FABDEM V1-2
laut bernilai tepat 0, bukan nodata, sama dengan GLO-90. Karena itu di kedua sumber medan, sel bernilai nodata atau tepat
0 m dianggap laut dan dibuang sebelum fitur dihitung. Sel darat yang tingginya tepat 0 m ikut terbuang. Aturan ini sama
untuk kedua sumber, ditetapkan tanpa melihat label, dan tercatat di meta `fitur_medan*.json`. `jarak_alur_p50` null di
78 kecamatan (GLO-90) dan 75 kecamatan (FABDEM), yaitu pulau kecil tanpa alur >= 5 km2. Angka itu di bawah ambang null 20%,
jadi fitur tetap dipakai dan null diisi menurut bagian 4.
