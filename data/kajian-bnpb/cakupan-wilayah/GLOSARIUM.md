# GLOSARIUM: Akun BPBD hanya melihat daerahnya

| Istilah | Arti di paket ini |
| --- | --- |
| Akun lembaga | Satu baris `instansi_akun` per BPBD provinsi atau kab/kota (jenis `pemprov`, `pemkab`, `pemkot`), satu username dan sandi bersama. |
| Profil PIC | Orang di akun lembaga (paling banyak 4) yang masuk dengan memilih fotonya dan mengetik PIN (paket profil-bpbd). |
| Sesi profil | Sesi sesudah PIN benar, berlaku 12 jam, kuki berjalur `/` (K7). Syarat semua layar kerja dan halaman peta BPBD. |
| Cakupan | Wilayah yang boleh dilihat akun: satu kab/kota untuk BPBD kab/kota, satu provinsi untuk BPBD provinsi. Dihitung `cakupanMeja` dari baris akun. |
| Batas akses | Data di luar cakupan tidak pernah dikirim Worker (Dalops, meja, LogPal). |
| Batas tampilan | Layar mulai dan menyaring ke daerah BPBD, tetapi datanya aset publik (isi peta, Data Bencana, `/lapor`). |
| Atribut wilayah | `data-bpbd-wilayah` dan `data-bpbd-tab` yang ditulis Worker di tag `<html>` halaman peta untuk PIC BPBD bersesi profil: tingkat, kode provinsi, nama kab/kota, label, dan daftar tab. |
| Halaman BPBD | Daftar halaman terkunci yang dibuka untuk sesi profil BPBD (`HALAMAN_BPBD`): peta utama dan tab yang diizinkan, peta bencana, `/prediksi`, `/monitor`. |
| Pola pemirsa | Cara akun pemirsa membuka halaman terkunci: gerbang server meloloskan halaman yang diizinkan dan menulis daftar tab ke halaman. Ditiru untuk BPBD (K7). |
| Pil wilayah | Elemen kecil "BPBD <nama>" dengan tombol "Seluruh Indonesia". |
| Mode BPBD Dalops | Halaman Dalops yang dibuka di `/instansi/dalops`: data dari rute tersaring, baca saja, tanpa bagian khusus staf. |
| Kejadian tingkat provinsi | Baris Dalops berkunci `PP|(provinsi)`, tanpa kab/kota tertentu (misalnya gempa). |
| Daftar izin kolom | Kolom baris Dalops yang boleh dikirim ke BPBD; kolom lain dibuang Worker. |
