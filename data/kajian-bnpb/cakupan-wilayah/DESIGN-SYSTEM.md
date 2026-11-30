# DESIGN-SYSTEM: Akun BPBD hanya melihat daerahnya

Tidak ada token, warna, atau komponen dasar baru (AGENTS.md §3.9). Semua dari `public/inti/tema.css` dan `public/inti/kartu.css`. Satu elemen bersama baru: **pil wilayah**.

## 1. Pil wilayah (`.cw-pil`, di `public/inti/wilayah_bpbd.css`)

| Bagian | Isi | Token |
| --- | --- | --- |
| Ikon | ikon lokasi dari set ikon yang sudah dipakai kepala situs, tanpa garis luar (memori "ikon tanpa garis luar") | warna teks kepala |
| Label | "BPBD Kabupaten Bogor" atau "BPBD Provinsi Jawa Barat" | teks navy, tebal sedang |
| Tombol | "Seluruh Indonesia" (keadaan tersaring) atau "Kembali ke BPBD <nama>" (keadaan nasional) | tombol teks polos, tanpa kotak |

Keadaan: tersaring, nasional (sudah klik "Seluruh Indonesia"), batas belum ketemu (ALGORITMA 4.3, label ditambah kalimat pendek), fokus papan ketik (garis fokus dari `tema.css`). Lebar mengikuti isi; tidak menutup kontrol peta. Di peta utama pil duduk di bawah kotak cari panel kiri; di `/instansi/data-bencana` di baris pemilih wilayah, menggantikan pemilih provinsi dan kab.

## 2. Dalops mode BPBD

- Kepala halaman tetap kepala Dalops; judul kecil di bawahnya "BPBD <nama>" (kartu standar `.ex.ex-std`, aturan AGENTS.md §3.5: kepala kartu nama seksi, tanpa kalimat kesimpulan).
- Bagian yang disembunyikan (F-3) tidak meninggalkan kartu kosong atau tulisan "tidak ada akses"; kartunya tidak dibuat.
- Usulan langkah: status tampil sebagai pil status yang sudah ada; tanpa tombol ubah dan tanpa kolom catatan yang bisa diketik.
- Kab/kota tanpa kejadian: baris abu "Belum ada kejadian tercatat untuk <nama>". Tidak ada angka 0.
- Baris kejadian tingkat provinsi (Q2) berlabel pil kecil "tingkat provinsi".

## 3. Teks

Bahasa Indonesia lugas, kalimat utuh. Tidak menulis "aman", "hanya data Anda yang ditampilkan demi keamanan", atau klaim pembatas untuk data publik. Tidak memakai titik tengah sebagai pemisah. Tidak menulis "Pantau Bencana"; nama situs Centurisk97.
