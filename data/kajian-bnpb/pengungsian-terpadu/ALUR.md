# ALUR: Pengungsian Terpadu

Semua alur berjalan di dalam berkas tahap 2 yang sudah dibuka (`lapor-lanjutan/ALUR.md` bagian 1). Tanpa berkas terbuka tidak ada kartu.

## 1. Mendaftarkan keluarga dan menerbitkan kartu

1. Anggota tim mengisi objek `jiwa` seperti biasa (tahap 2): kepala keluarga dahulu (`kk = diri`, HP atau "tidak ada"), lalu anggota merujuk kepala keluarga. Tempat awal = titik `TP-`.
2. Di kartu kepala keluarga muncul tombol **Terbitkan kartu**. Server membuat kode acak 10 huruf, menyimpan HMAC-nya, dan mengembalikan kode terbaca **sekali** dalam respons itu.
3. Layar menampilkan QR dan kode; tombol Cetak membuka lembar A6 (QR, kode, nomor urut, nama posko, tanpa nama orang). Kode tidak bisa dilihat lagi sesudah layar ditutup; cetak ulang = terbit ulang (langkah 6).
4. Bila anggota keluarga ditambah belakangan, ia hanya merujuk kepala keluarga; kartu tidak berubah.

## 2. Pindai kartu

1. Petugas membuka tab Kartu di `/lapor/data/`, mengarahkan kamera ke QR (atau mengetik kode).
2. Server menormalkan kode, mencari HMAC di berkas ini. Tidak ketemu: "Kartu tidak dikenal di berkas ini." (tanpa petunjuk berkas lain). Ketemu: tampil nama kepala keluarga dan anggota (data pribadi tercatat di `lj_akses` aksi `tampil_pribadi`), posko kini, riwayat penempatan, tiga distribusi terakhir.
3. Petugas mencocokkan nama di layar dengan orang di hadapannya (Q12). Tidak ada pencocokan wajah.

## 3. Pindah posko

1. Dari hasil pindai: **Pindah posko**. Pilih titik tujuan (hanya `TP-` aktif di berkas ini), tanggal (bawaan hari ini), anggota yang ikut (bawaan semua).
2. Server menutup baris `pg_tempat` terbuka tiap anggota yang ikut (`keluar` = tanggal pindah) dan membuka baris baru di titik tujuan (`masuk` = tanggal pindah), memperbarui `jiwa.titik`, mencatat `lj_jejak` aksi `pindah`, lalu menghitung ulang rekap dua titik (`dorongRekap`).
3. Anggota yang tidak ikut tetap di titik lama. Keluarga terbelah tetap berkartu satu; layar menampilkan posko tiap anggota.
4. Kartu di berkas lain: tidak dikenal; pindah antarkab tidak ada (Q8).

## 4. Kebutuhan per posko

1. Petugas membuka tab Posko, memilih titik. Mengisi sarana fisik sekali dan memutakhirkannya saat berubah: luas hunian (m2), jumlah jamban, sumber air, tempat sampah, tempat cuci, mode pangan.
2. Layar menampilkan jumlah jiwa aktif hari ini, jumlah keluarga, jumlah per kelompok rentan, lalu tabel kebutuhan harian (ALGORITMA 3) dengan kolom Standar, Kebutuhan, Tersedia, Selisih. Tersedia kosong tampil "belum didata".
3. Kebutuhan dihitung ulang tiap kali layar dibuka dan tiap jiwa masuk, keluar, atau pindah; tidak ada angka yang diketik.

## 5. Mencatat distribusi

1. Pemberi bantuan datang ke posko (Perban 3/2018 Pasal 13): petugas memilih butir (dari katalog atau "lainnya"), jumlah, satuan, pemberi (teks).
2. Untuk keluarga: pindai kartu lalu **Catat penerimaan**; untuk seluruh posko: **Catat ke posko** tanpa kartu.
3. Bila keluarga sama sudah tercatat menerima butir sama hari ini, layar memberi peringatan; petugas boleh lanjut (Q9).
4. Salah catat: **Batalkan** dengan alasan; baris asli tetap, baris pembatal ditambah.
5. Rekap per posko per butir tampil di tab Posko di samping kebutuhan.

## 6. Kartu hilang atau ganti

Petugas memilih keluarga dari daftar (tanpa pindai), **Cabut dan terbitkan ulang**. Kode lama menolak pindai ("kartu dicabut"), kode baru tampil sekali. Riwayat penerimaan menempel pada keluarga, bukan pada kartu.

## 7. Luring

1. Pindai dan catat distribusi tanpa sinyal: butir antrean berisi kode kartu, butir, jumlah, tanggal, `klien_id`. Tidak ada nama.
2. Layar menulis "Kartu ABCDE-FGHJK tercatat, nama tampil setelah terkirim".
3. Pindah posko luring ditahan sama: antre, dikirim saat sinyal; bila hasilnya bertabrakan (misalnya kartu dicabut sementara itu) server menolak butir itu dengan alasan, dan layar menandainya.

## 8. Penutupan berkas

Penutupan tahap 2 (`lapor-lanjutan/ALUR.md` bagian 7) membekukan rekap distribusi per posko ke versi beku tanpa penerima. Semua kartu berstatus `kedaluwarsa`. Data pribadi dihapus 5 tahun sesudah penutupan diterima (D23 induk); riwayat penempatan dan distribusi tanpa pribadi tetap.

## 9. Lewat WA (tanpa AI)

`kartu ABCDEFGHJK` menampilkan ringkasan jumlah (tanpa nama), `pindah ABCDEFGHJK TP-xxxxxxxx`, `bagi ABCDEFGHJK beras 10 kg`. Balasan memuat jumlah dan status, tidak pernah nama, HP, atau NIK (pola D24 induk).
