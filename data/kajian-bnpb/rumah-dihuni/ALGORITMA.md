# ALGORITMA: aturan murni dan hitungan

Semua fungsi di bawah murni (tanpa DB) di `src/rumah_dihuni_hitung.js`; SQL hanya di bagian hak. Setiap ambang bukan hasil kutipan peraturan diberi label **asumsi**.

## 1. Mesin tahap

```
URUT = [terverifikasi, bersk, danacair, dibangun, selesai_bangun, serah_terima, dihuni]
maju(dari, ke): ke == URUT[idx(dari)+1], dan bukti(ke) lengkap
keluar(dari, ke): ke == ditolak hanya jika dari in {terverifikasi, bersk}; ke == mundur jika dari < serah_terima
balik(dari, ke): ke < dari, hanya peran staf Deputi RR, alasan wajib, data tidak dihapus
bukti(ke) per ALUR bagian 2; fungsi mengembalikan "" bila lengkap atau teks galat Indonesia
```

Hasil di luar tabel transisi ditolak 409 dengan teks yang menyebut tahap sekarang.

## 2. Impor CSV

Kolom tetap (urutan bebas, nama kolom dicek): `desa`, `kec`, `tingkat` (rb, rs, rr atau berat, sedang, ringan), `lat`, `lon` (kosong boleh), `kk`, `pemilik` (kosong boleh), `nik_kk` (kosong boleh), `tgl_verifikasi`, `sk_nomor` (kosong boleh), `sk_tanggal` (kosong boleh).
- Batas 500 baris per impor, 1 MB.
- Nilai `tingkat` di luar himpunan: baris galat.
- `lat`, `lon` di luar bbox Indonesia (`src/rumah_rusak.js` memakai -11.5..6.5, 94.5..141.5): baris galat.
- `nik_kk` hanya dicek 16 digit (validasi spek `NIK`); tidak dicocokkan ke apa pun.
- Tidak ada pencocokan nama ke rumah yang sudah ada. Impor ulang berkas sama menghasilkan tanda `dobel_titik` bila titik ada, bukan penggabungan.
- Pratinjau tidak menyimpan; konfirmasi mengirim ulang isi yang sama dengan sidik berkas (sha256) agar pratinjau dan simpan identik.

## 3. Tanda (bukan penolakan)

| Tanda | Aturan | Sumber ambang |
| --- | --- | --- |
| `dobel_titik` | dua rumah satu kejadian, `jarakM` kurang dari atau sama dengan 10 m | `AMBANG.dobel_titik_m` (`src/lapor_lanjut_spek.js:19`) |
| `tanpa_titik` | lat atau lon kosong | - |
| `foto_jauh` | jarak foto ke titik rumah lebih dari 500 m | `AMBANG.foto_jauh_m`, asumsi (Q8) |
| `foto_lama` | foto diambil lebih dari 72 jam sebelum diunggah | `AMBANG.foto_lama_jam`, asumsi (Q8) |
| `foto_dobel` | sidik foto sama dengan foto lain pada kejadian yang sama | sha256 byte JPEG setelah buang EXIF |
| `macet` | hari sejak perubahan tahap terakhir lebih dari 60 | `rehab_macet_hari`, asumsi (Q9) |
| `di_atas_acuan` | jumlah `rd_dana` aktif lebih dari acuan tingkat (60, 30, 15 juta) | `tarif_stimulan_juta`, `asumsi-kebijakan` (Q1) |
| `tanpa_foto` | tahap `dibangun` atau lebih tanpa foto diterima untuk titik yang disyaratkan | - |
| `serah_tak_dihuni` | kunjungan menyatakan tidak dihuni | - |
| `mundur_berdana` | `mundur` dan jumlah dana aktif lebih dari 0 | - |
| `sumber_batal` | objek tahap 2 asal berstatus batal | - |

Tanda dihitung saat dibaca dari kolom yang ada; tidak disimpan (satu sumber kebenaran), kecuali `foto_*` yang dihitung sekali saat unggah karena butuh titik rumah saat itu dan disimpan di baris foto.

## 4. Dana

- `rd_dana` append-only; satu baris = satu pencairan tahap; kolom `nomor_tahap` 1 sampai 5, `nilai` bilangan bulat rupiah 1 sampai 1.000.000.000.
- Koreksi: baris baru `batal_dari = id` yang menetralkan baris asal; jumlah aktif = jumlah baris tidak dibatalkan.
- Tidak ada konversi, bunga, atau pembagian. Sistem tidak menghitung "sisa hak".

## 5. Jarak foto ke rumah

Hitungan jarak datar yang sudah ada (`jarakM` di `src/lapor_lanjut_spek.js:110`, `src/foto.js:46`), diimpor, bukan ditulis ulang. Koordinat foto dari GPS peramban saat jepret (bukan EXIF, EXIF dibuang); bila GPS tidak ada, `foto_jauh` bernilai tidak diketahui dan foto ditandai `tanpa_koordinat` (bukan 0 m).

## 6. Hitungan papan

Per kab dan kejadian: `n[tahap][tingkat]` dari satu kueri `GROUP BY`. Aturan:
- Kab tanpa baris: nilai `null` ("belum didata"), tidak 0.
- Persen tahap = rumah di tahap itu atau lebih lanjut dibagi total rumah non `ditolak` non `mundur`; hanya dihitung bila penyebut lebih dari 0, bila tidak `null`.
- Total tingkat RB, RS, RR dari jejak ditampilkan berdampingan dengan `rumah_rb`, `rumah_rs`, `rumah_rr` meja `rehab` dan unit Jitupasna; selisih = jejak dikurangi meja, tertulis dengan tanda dan label sumber; tidak ada yang dijumlah.
- Uang agregat (jumlah `rd_dana` aktif per kab) hanya dihitung untuk peran berhak dan tidak masuk keluaran peran lain, bahkan sebagai null.

## 7. Titik beku dan sidik

Isi beku (JSON kanonik, kunci diurut, tanpa kolom pribadi dan tanpa rupiah): `{rumah, kejadian, kab4, desa, tingkat, tgl_verifikasi, sk_ada, jumlah_tahap_dana, tgl_serah, no_ba_ada, foto: [{titik, sidik, waktu_server}], versi}`. Sidik = sha256 isi kanonik. Teks sumber segel jenis `rd` = isi kanonik versi itu; rujukan segel `<id rumah>#<versi>`. Halaman verifikasi menghitung ulang sidik dari `rd_serah` dan membandingkan, seperti `isiSumber` di `src/segel.js:62`.

## 8. Waktu

Semua waktu ms epoch UTC; tanggal tampil WIB. Tanggal isian petugas (verifikasi, SK, berita acara) berformat YYYY-MM-DD, tidak boleh di masa depan, dan urutannya (verifikasi, SK, dana pertama, serah terima) tidak boleh mundur kecuali ditandai koreksi staf.
