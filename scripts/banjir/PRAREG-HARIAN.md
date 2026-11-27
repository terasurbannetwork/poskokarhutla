# Pra-registrasi: peluang banjir harian per kecamatan dari curah hujan dan kondisi medan

Tanggal: 26 November 2026. Ditulis SEBELUM tabel harian dirakit dan sebelum model mana pun dilatih. Sha berkas ini dan
kode dicatat di `kw_harian.sidik` sebelum `buka`. Asal: pemilik dan atasannya minta sistem yang, begitu data curah hujan
ada, langsung memberi peluang banjir (persen) dan status per wilayah, dengan bobot parameter medan (elevasi, jarak sungai,
TWI, dan lain-lain) yang disetel dari riwayat "hujan sekian, banjir atau tidak".

## 1. Pertanyaan

1. Apakah model yang menggabungkan hujan harian dengan kondisi tetap kecamatan memberi peluang banjir harian yang lebih
   tepat daripada (a) hujan saja dan (b) pola musiman kecamatan (klimatologi)?
2. Faktor apa yang paling menentukan, dan bagaimana pengaruh hujan berubah menurut medan?
3. Bila peluang diterjemahkan ke Waspada, Siaga, Awas dengan laju alarm setara status sistem sekarang, berapa kejadian
   tertangkap dan berapa alarm tanpa kejadian tercatat?

## 2. Status data uji (jujur)

Label Groundsource per kecamatan 2022-2025 sudah dibuka dalam bentuk jumlah per jendela (uji kerawanan, 26 Nov 2026) dan
oleh uji sebelumnya di tingkat kabupaten. Label harian per kecamatan dengan hujan harian belum pernah dipakai di repo ini,
tetapi periode uji tetap dianggap "uji pakai ulang". Semua keluaran berlabel hipotesis. Uji murni hanya dengan kejadian
2026 ke atas dan prakiraan hujan yang benar-benar diarsipkan, di luar pra-registrasi ini.

Hujan pada uji ini adalah hujan TERAMATI (CHIRPS), bukan prakiraan. Hasilnya batas atas ketepatan bila prakiraan hujan
sempurna. Penurunan karena galat prakiraan tidak diukur di sini.

## 3. Unit, periode, label

- Unit: kecamatan-hari; 7.270 kecamatan (`bahaya.poligon_kec()`), hari 1 Jan 2016 sampai 31 Des 2025 (WIB, tanggal
  kalender).
- Label Y(k,d) = 1 bila kecamatan k punya kejadian Groundsource bertanggal d di `label_kec.json` (`tanggal`), selain itu 0.
  Kepekaan tanpa vonis: Y±1 = 1 bila ada kejadian di d-1, d, atau d+1.
- Latih: hari 2016-2021. Uji: hari 2022-2025. Ditambah pemisahan provinsi 5 lipatan (benih 20261126, sama dengan
  PRAREG-KERAWANAN): model dilatih pada provinsi latih tahun latih, dinilai pada provinsi uji tahun uji.

## 4. Fitur (dibekukan)

Hujan, dari CHIRPS v2.0 harian 0,25 derajat, rata-rata berbobot luas per kecamatan (bobot sama dengan `kw_hujan.agregasi`):
- `r1` hujan hari d; `r3` jumlah d-2..d; `r7` jumlah d-6..d; `r30` jumlah d-29..d (mm);
- `r1_rel` = r1 / hujan_rp10 kecamatan; `r3_rel` = r3 / hujan_maks3_rata kecamatan (dari `fitur_hujan.json`, 1991-2021);
- `bulan_sin`, `bulan_cos` dari bulan hari d.
Kondisi tetap: 41 fitur kelompok F dari PRAREG-KERAWANAN, dengan medan GLO-90 (`fitur_medan.json`, bukan FABDEM: tidak
terbukti lebih baik dan lisensinya tidak bisa diterbitkan).
Hari dengan hujan kecamatan null (sel tidak sah) dibuang dari latih dan uji, dicatat jumlahnya; tidak diisi 0.

## 5. Metode (setelan dikunci)

| Kode | Metode | Fitur | Setelan |
| --- | --- | --- | --- |
| LR_H | Regresi logistik L2 | hujan + tetap | distandarkan pada lipatan latih, C = 1, max_iter 5000 |
| XGB_H | XGBoost | hujan + tetap | 400 pohon, max_depth 5, learning_rate 0,05, subsample 0,8, colsample_bytree 0,8, min_child_weight 20, reg_lambda 1, benih 20261126 |

Contoh latih: semua kecamatan-hari positif ditambah 3% kecamatan-hari negatif yang diambil acak (benih 20261126), negatif
diberi bobot 1/0,03 sehingga peluang tetap terkalibrasi. Penilaian memakai SEMUA kecamatan-hari uji.

Pembanding:
- B_hujan = r3 (hujan tiga hari saja, tanpa medan);
- B_klim = frekuensi kejadian kecamatan k di bulan kalender m pada tahun latih (2016-2021), ditambah 1 kejadian per
  10.000 hari agar tidak ada nol;
- B_klim_hujan (tanpa vonis) = regresi logistik pada log(B_klim) dan r3.

## 6. Ukuran dan vonis

- Ukuran utama: average precision (AUC-PR) atas semua kecamatan-hari uji. Tambahan: AUC, skor Brier dan Brier skill
  terhadap B_klim, reliabilitas 10 kotak, dan tangkapan pada laju alarm tetap.
- Status: ambang peluang ditetapkan pada skor latih (di luar lipatan) agar laju alarm latih = 30% (Waspada), 2,5% (Siaga),
  0,15% (Awas), setara laju status kecamatan sistem sekarang (26 Nov 2026: 38%, 2,5%, 0,1%). Di uji dilaporkan per
  tingkat: jumlah alarm, kejadian tertangkap, porsi alarm tanpa kejadian tercatat.
- Selang: bootstrap 1.000 ulangan atas provinsi (blok), berpasangan, benih 20261126.
- Keluarga uji: 4 perbandingan (XGB_H dan LR_H masing-masing lawan B_hujan dan B_klim); selang dua sisi 1 - 0,05/4 = 98,75%.
- Vonis VH(m): batas bawah selang [AP(m) - AP(B_hujan)] > 0 DAN batas bawah selang [AP(m) - AP(B_klim)] > 0. Model disebut
  "lebih tepat dari hujan saja dan dari pola musiman" hanya bila VH lolos. Bila tidak, semua model berlabel "Hipotesis,
  belum lolos uji".
- Penjelas tanpa vonis: rata-rata |SHAP| XGB_H; kurva peluang menurut r3 untuk kuartil HAND dan elevasi; kurva empiris
  per kecamatan P(Y | kelas r3) pada tahun latih.

## 7. Yang tidak boleh sesudah `buka`

Mengubah label, periode, fitur, setelan, laju sampel, ambang status, atau pemisahan; mengulang dengan benih lain; memilih
hasil terbaik. Perubahan apa pun = amandemen di bagian 8 dan hasilnya disebut eksplorasi.

## 8. Amandemen

(belum ada)

## 9. Catatan pemeriksa sesudah `buka` (26 Nov 2026, bukan amandemen; tidak mengubah vonis)

Pemeriksa bersih menghitung ulang label, r3, dan AP pembanding dari awal (identik) serta sidik (cocok). Pilihan pembangun
yang tidak disebut di bagian 1-7, dicatat di sini:
- C1. B_klim_hujan dilatih dengan log(B_klim) yang memuat label tahun latih baris itu sendiri; angkanya (AP 0,0495) tidak
  bersih dan tanpa vonis. XGB_H, LR_H, B_klim, B_hujan tidak terkena.
- C2. Regresi logistik mengisi null fitur tetap dengan median negatif sampel; standarisasi berbobot bobot sampel.
- C3. Sampel negatif 3% ditarik sekali dan dipakai bersama oleh lima lipatan.
- C4. Bobot sel dinormalkan ulang atas sel bernilai pada hari itu (sama dengan `kw_hujan.agregasi`).
- C5. Ambang status juga diterapkan ke pembanding. Untuk B_klim, ambang Waspada jatuh ke lantai 0,0001 sehingga semua baris
  menjadi alarm: baris itu ditulis "tidak berlaku".
- C6. Skor per baris dan model XGB tidak disimpan; hasil model tidak bisa dihitung ulang pihak ketiga tanpa melatih ulang.
- C7. `kw_model.py` yang diimpor tidak ikut disidik; berkas belum di-commit sebelum `buka`.
- C8. Kurva `harian_kurva.json` memakai median hujan Desember 2016-2025 (hujan saja, tanpa label).
