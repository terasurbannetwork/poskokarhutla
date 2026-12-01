# DESIGN-SYSTEM: Pengungsian Terpadu

Tidak ada gaya baru. Layar memakai token `public/inti/tema.css` dan komponen `public/lapor/data/data.css` (tahap 2). Urutan bangun mengikuti AGENTS 3.9: token, element, blocks, layar. Literal warna baru di CSS ditolak gerbang `tests/agen/gerbang-token-warna.test.mjs`.

## Aturan pemilik yang berlaku

- Kepala kartu = nama seksi berikon ("Kartu", "Kebutuhan posko", "Distribusi"), tanpa kalimat kesimpulan (AGENTS 3.5).
- Tanpa teks kapital semua, tanpa titik tengah sebagai pemisah.
- Kartu tidak menempel, jarak 20 px.
- Deretan pilihan (tab, mode pangan) ujung ke ujung, terbagi rata, berikon.
- Ikon tombol polos tanpa garis luar.
- Klik tidak membekukan layar: chrome tab urgent; tabel kebutuhan dan daftar distribusi deferred.
- Angka format Indonesia, satuan selalu tertulis, tanpa presisi palsu (`selera-angka`).

## Layar `/lapor/data/` (ponsel dulu, dua tab baru)

```
+--------------------------------------+
| [Rumah][Prasarana][Ungsi]...[Posko][Kartu] |  tab yang ada + dua baru
+--------------------------------------+
| Tab Posko                            |
| Pilih posko: [TP-0001 Balai Desa v]  |
| Kartu: Isi sarana (lipat)            |
| Kartu: Kebutuhan hari ini            |
|   jiwa 214, keluarga 61, bayi 9      |
|   tabel: butir | standar | kebutuhan | tersedia | selisih |
| Kartu: Distribusi hari ini           |
|   tabel butir | jumlah | pemberi     |
|   [+ Catat ke posko]                 |
+--------------------------------------+
| Tab Kartu                            |
| [ Pindai kartu ]  atau ketik kode    |
| Hasil: keluarga, anggota, posko kini |
| [Pindah posko] [Catat penerimaan]    |
| [Cabut dan terbitkan ulang]          |
+--------------------------------------+
```

## Element

| Element | Keadaan |
| --- | --- |
| Pil status kartu | Aktif, Dicabut, Kedaluwarsa; warna dari token status |
| Pil penanda distribusi | "Sudah menerima hari ini" (kuning peringatan, `title` menjelaskan aturan Q9) |
| Pil penanda posko | "Melebihi kapasitas luas" sebagai angka (luas dibagi 3 m2 per orang), bukan warna status penuh |
| Sel "belum didata" | teks abu miring, tidak pernah 0 |
| Pita "Belum terkirim" | antrean luring; hilang sesudah terkirim |
| Kotak pindai | kamera `BarcodeDetector` bila ada; cadangan isian kode selalu ada |
| Lembar kartu A6 | QR 30 mm koreksi galat M, kode terbaca `ABCDE-FGHJK`, nomor urut, nama posko, kalimat "Simpan kartu ini. Tunjukkan ke petugas posko."; tanpa nama orang |
| Pembatas kode di layar | tampil sekali sesudah terbit; tombol Salin tidak ada (kode tidak masuk papan klip) |

## Blocks

- Tabel kebutuhan: `.ex-tabel` kepala navy, kolom Butir, Standar (rumus pendek), Kebutuhan, Tersedia, Selisih; baris tanpa angka standar: "angka standar belum ada" (Q6).
- Daftar penempatan per orang: baris posko, masuk, keluar, tanpa nama di tampilan staf tersamar.
- Formulir distribusi: satu kolom, butir dulu, penerima otomatis dari hasil pindai.

## Teks layar (bahasa polos, trauma-informed)

Nada tenang dan hormat; tidak menyebut "korban" untuk pengungsi di judul kartu, memakai "keluarga" dan "orang". Pesan galat menyebut apa yang bisa dilakukan ("Kartu tidak dikenal di berkas ini. Periksa kode atau cari keluarga dari daftar."). Tulis lewat skill `bahasa-indonesia-plain` dan nilai RASA sebelum rilis. Kode klien web dirujukkan ke skill `modern-web-guidance` sebelum ditulis (AGENTS rujukan global 8).
