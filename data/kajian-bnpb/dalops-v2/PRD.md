# PRD: Dalops v2

## Yang berlaku (K4-K7)

| F | Fitur | Bukti selesai |
| --- | --- | --- |
| F-10 | `/bnpb/dalops-v2` menampilkan halaman Pantau Dalops yang sama persis dengan `/bnpb/dalops` | HTML yang disajikan = `public/bnpb/dalops.html`; `git diff -- public/bnpb/dalops*` kosong |
| F-11 | Panel kiri mode v2: paling banyak 12 butir bernama pendek, per grup registri | `npm run uji:agen` (gerbang peta situs) |
| F-12 | "Halaman lain (n)" terlipat berisi semua halaman lain yang boleh untuk sesi itu, plus "Kembali ke menu lama" | tinjau `http://localhost:8800/bnpb/dalops-v2` |
| F-13 | Mode v2 bertahan saat pindah ke halaman Pusdalops lain; `/bnpb/dalops` mengembalikan menu lengkap | tinjau lokal: buka Logbook dari panel v2 |
| F-14 | Layar sempit: menu atas memakai grup ringkas dan "Halaman lain" ke pintu `/bnpb` | tinjau lokal lebar 820 px |

Di luar lingkup: isi halaman Pantau Dalops (K4), urutan dan nama menu lama, pintu `/bnpb`, hak akses halaman.

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


## Tujuan

Satu layar bagi piket Pusdalops untuk tiga pertanyaan, berurutan: apa yang sedang berlangsung di seluruh Indonesia, siapa yang harus ditanya hari ini, dan kab/kota mana yang diprakirakan Siaga atau Awas tiga hari ke depan.

## Pengguna

Staf berperan pusdalops, koordalops, atau pimpinan (`PERAN_DALOPS`), sama dengan Dalops sekarang. Akun BPBD tidak termasuk (KEPUTUSAN Q4).

## Fitur

| F | Fitur | Ukuran selesai |
| --- | --- | --- |
| F-1 | Bilah kontrol tetap: Periode, Jenis (chip banyak pilihan), Provinsi, Cari kab/kota | satu pilihan mengubah peta, ubin, dan ketiga tab sekaligus |
| F-2 | Peta tunggal: kab/kota berwarna jenis bencana, kab selesai pudar, gunung api sebagai penanda | satu `maplibregl.Map` di halaman |
| F-3 | Bilah ubin tetap enam: Kab/kota berlangsung, Jiwa terdampak, Jiwa mengungsi, Meninggal dan hilang, Karhutla belum padam (satelit), Perlu ditanya | angka kosong tertulis "belum dilaporkan" |
| F-4 | Tab Berlangsung: daftar lintas jenis urut kegentingan, 6 kolom | semua jenis tampil tanpa pindah tab |
| F-5 | Tab Perlu ditanya: satu antrean, alasan sebagai chip, WA per baris, satu pesan WA gabungan | menggantikan empat tampilan lama |
| F-6 | Tab Prakiraan: kab/kota Siaga dan Awas H+1 sampai H+3 per jenis berprakiraan, tanda "sudah ada kejadian" | satu tempat prakiraan |
| F-7 | Rincian kab: angka, kecamatan dan desa, upaya, pihak terlibat, kebutuhan, kendala, kabar luar, histori, kontak Pusdalops BPBD, WA, tautan keluar | klik baris atau wilayah membuka rincian di panel |
| F-8 | Unduh Excel daftar yang tampil | satu tombol |
| F-9 | Panel bisa ditarik lebarnya, lebar diingat per peramban | pola peta utama |

## Bukan lingkup

Tulisan apa pun (status tindak lanjut, terima ke logbook), Data Bencana DIBI, tren, Laporan Masuk, Usulan langkah, Dampak per desa, mode BPBD. Semuanya tetap di `/bnpb/dalops`.

## Larangan

Tidak pernah menulis "aman"; kosong tidak pernah jadi 0; angka satelit tidak dijumlah dengan logbook; label kabar luar tidak pernah menutup kejadian; tanpa rute API baru.
