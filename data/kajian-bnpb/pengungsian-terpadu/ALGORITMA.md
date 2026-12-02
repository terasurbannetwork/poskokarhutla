# ALGORITMA: Pengungsian Terpadu

Semua fungsi di sini murni (masukan data, keluaran data) dan diuji tanpa DB, kecuali yang ditandai rute. Letaknya `src/pengungsian.js` (murni) dan `src/pengungsian_rute.js` (rute).

## 1. Penempatan dan jiwa aktif

`pg_tempat(objek, titik, masuk, keluar)` menyimpan satu baris per periode tinggal di satu titik. Invarian: per objek paling banyak satu baris terbuka (`keluar` kosong); periode tidak tumpang tindih; `masuk <= keluar`.

```
aktif(tp, t) = { objek jiwa tidak batal : ada baris pg_tempat dengan titik = tp,
                 masuk <= t, dan (keluar kosong atau keluar > t) }
```

Mengganti definisi `S(mengungsi, t)` di `lapor-lanjutan/ALGORITMA.md` bagian 4 dari "satu titik per jiwa" menjadi "gabungan semua titik"; untuk berkas lama tanpa riwayat, migrasi mengisi satu baris dari `data.titik`, `data.masuk`, `data.keluar`. Jumlah berkas keseluruhan pada tanggal t tidak berubah karena pindah (jiwa pindah tetap satu hitungan).

```
pindah(objek, tujuan, tgl):
  syarat: tujuan titik aktif berkas ini; baris terbuka objek ada; tgl >= masuk baris terbuka
  tutup baris terbuka: keluar = tgl
  buka baris baru: titik = tujuan, masuk = tgl
  jiwa.data.titik = tujuan           (salinan tempat kini)
  tolak bila tujuan = titik kini     (tanpa efek)
```

Pindah dan jiwa keluar (pulang) dapat dibedakan: pulang menutup baris tanpa membuka baris baru dan mengisi `jiwa.keluar`.

## 2. Kelompok untuk kebutuhan

Dari `aktif(tp, t)` dan data umur tahun bulat:

| Kelompok | Aturan |
| --- | --- |
| `jiwa` | jumlah objek |
| `kk` | jumlah kepala keluarga berbeda (`kk = diri` atau rujukan) |
| `bayi_baduta` | umur 0 atau 1 tahun (di bawah 2 tahun, sama dengan batas Perka 7/2008 untuk popok dan selimut) |
| rentan lain | pemilahan `rentan` spek (`balita`, `hamil_t1..t3`, `menyusui`, `lansia`, `disabilitas_*`, `sakit`): hanya dicacah, tidak dikalikan angka standar (Q6) |
| `tanpa_umur` | objek tanpa umur dihitung di `jiwa`, tidak di kelompok umur |

Isian `rentan` dan `kebutuhan` adalah data pribadi; di layar kebutuhan hanya tampil cacahan, tidak identitas.

## 3. Kebutuhan harian per posko

Tabel `STANDAR` (satu tempat, bisa diganti per Q3). Sumber: Perka BNPB 7/2008 Bab IV.

| Butir | Rumus | Satuan | Letak sumber (halaman tercetak) |
| --- | --- | --- | --- |
| `hunian_m2` | 3 x jiwa | m2 | hal. 7, huruf A |
| `beras_kg` (mode `bahan`) | 0,4 x jiwa | kg per hari | hal. 7, huruf B a |
| `makan_porsi` (mode `dapur_umum`) | 2 x jiwa | porsi per hari | hal. 7, huruf B b |
| `energi_kcal` | 2.100 x jiwa (acuan, tidak diukur) | kcal per hari | hal. 7, huruf B c |
| `air_bersih_l` | 7 x jiwa_hari123 + 15 x (jiwa - jiwa_hari123) | liter per hari | hal. 10, huruf E.1 a |
| `air_minum_l` | 2,5 x jiwa | liter per hari | hal. 10, huruf E.2 a |
| `jamban_unit` | ceil(jiwa / 20) | unit | hal. 11, huruf E.3 c |
| `sampah_unit` | ceil(kk / 10) | tempat 100 liter | hal. 11, huruf E.3 a |
| `cuci_unit` | ceil(jiwa / 100) | tempat | hal. 11, huruf E.3 f |
| `sabun_mandi_g` | 250 x jiwa / 30 | g per hari, turunan dari 250 g per orang per bulan | hal. 10 |
| `sabun_cuci_g` | 200 x jiwa / 30 | g per hari, turunan dari 200 g per orang per bulan | hal. 10 |
| `popok_cuci` | 12 x bayi_baduta | buah (sekali) | hal. 10, huruf D.2 d |
| `selimut_bayi` | 1 x bayi_baduta | lembar 100 x 70 cm (sekali) | hal. 9, huruf D.1 h |

`jiwa_hari123` = jumlah jiwa aktif pada t yang masuk pertama ke pengungsian di berkas ini dalam tiga hari terakhir sampai t (hari ke-1 sampai ke-3 sejak `masuk` pertama, Q7). Pindah posko tidak mengulang hitungan: tanggal masuk pertama = `min(masuk)` semua baris `pg_tempat` objek.

Pembulatan: unit dibulatkan ke atas (ceil); kuantitas bahan ditampilkan satu desimal. Butir sekali (popok, selimut) dilaporkan sebagai total yang dibutuhkan untuk bayi aktif, bukan per hari.

Butir sandang non-pangan lain di Perka 7/2008 (pakaian, alas tidur, perlengkapan memasak) bergantung pada kelompok yang angkanya tidak seragam; tidak dihitung otomatis, hanya tampil sebagai daftar periksa tanpa angka. Berlaku "pada pasca tanggap darurat" menurut huruf C; layar menulis catatan itu dan tidak menutupnya.

### Tersedia dan selisih

```
tersedia(butir) = isian sarana posko untuk butir itu (luas_m2, jamban, sampah, cuci), atau
                  hasil rekap pg_distribusi hari ini untuk butir bahan (beras_kg, air_bersih_l, dst.)
selisih = tersedia - kebutuhan       bila tersedia terisi
        = null ("belum didata")      bila tidak
```

Distribusi hari ini = jumlah baris distribusi tanggal t, butir itu, tidak dibatalkan. Tidak ada penjumlahan lintas hari. Penanda tambahan: `melebihi_kapasitas` bila `luas_m2 / 3 < jiwa` (Q14), berupa angka dan kata, tanpa warna status "penuh".

## 4. Kartu

```
terbit(kk_objek): syarat: berkas terbuka, objek jiwa dengan kk = diri, tidak batal
  kode = buatKode()                         (10 huruf Crockford)
  kode_sha = HMAC(SESI_KUNCI, "pg-kartu:" + normalKode(kode))
  nomor_urut = max(nomor_urut berkas) + 1
  simpan; kartu terbit sebelumnya untuk objek itu menjadi 'dicabut'
  kembalikan kode SEKALI

cari(kode): kode_sha dari normalKode(kode); cari di berkas yang hak-nya dimiliki pemanggil; status 'aktif' saja
            normalKode null atau tidak ketemu -> galat seragam "tidak dikenal" (waktu respons tak beda)
```

Kode 50 bit dengan batas laju pindai per anggota (30 per menit, 600 per hari) membuat tebak acak tidak berguna; hasil pindai hanya terbuka bagi sesi berhak berkas itu.

## 5. Distribusi

```
catat(berkas, titik, tgl, butir, jumlah, satuan, pemberi, penerima_kk?, klien_id):
  jumlah > 0; tgl <= hari ini (WIB); titik aktif di berkas; penerima_kk objek kepala keluarga di berkas
  peringatan = ada baris tidak dibatalkan (penerima_kk, butir, tgl) sebelumnya
  tulis baris (append-only), idempoten klien_id
batal(id, alasan): tulis baris jenis 'batal' merujuk id; baris asli tetap
rekap(titik, tgl, butir) = sum(jumlah) baris 'catat' tidak dibatalkan
```

Rekap tidak pernah mengandung penerima. Catatan tanpa penerima (ke posko) dan dengan penerima dijumlah ke angka posko yang sama.

## 6. Ke meja dan versi beku

Rekap harian titik ke meja `pengungsi` memakai `aktif(tp, t)` (bagian 1). Kolom baru di meja tidak ditambah; distribusi dan kebutuhan hanya di layar tahap 2 dan versi beku. Versi beku menambah `distribusi: [{titik, butir, satuan, total}]` tanpa penerima dan `kartu: {terbit, dicabut}` angka saja; sidik versi memakai kanonik yang sama (ALGORITMA 7 induk).
