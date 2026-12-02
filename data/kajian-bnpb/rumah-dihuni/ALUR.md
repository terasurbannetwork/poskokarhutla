# ALUR: dari rumah terverifikasi sampai dihuni

## 1. Masuk ke jejak (F-1 sampai F-3)

1. BPBD membuka kejadian di `/siklus`, tab Rumah.
2. Tiga cara memasukkan rumah:
   - Angkat dari tahap 2: daftar objek `rumah` berkas Lapor Lanjutan kejadian itu yang tingkatnya RB, RS, atau RR. Pratinjau menampilkan jumlah yang masuk, yang sudah terangkat (dilewati), yang tanpa titik (masuk dengan tanda `tanpa_titik`).
   - Impor CSV: kolom tetap (ALGORITMA bagian 2). Baris galat ditampilkan beserta nomor barisnya; baris sah tetap bisa diimpor, galat tidak menggagalkan semuanya.
   - Isi satu rumah.
3. Rumah masuk dengan tahap `terverifikasi`. Jejak pertama mencatat sumber (`lj`, `impor`, atau `manual`), pelaku (peran, bukan nama), dan tanggal verifikasi yang diisi petugas.
4. Rumah dengan titik dalam 10 m dari rumah lain pada kejadian yang sama mendapat tanda `dobel_titik`, tidak ditolak.

## 2. Daur hidup tiap rumah

| Tahap | Syarat masuk (bukti) | Siapa menekan | Kegiatan berikutnya |
| --- | --- | --- | --- |
| `terverifikasi` | tingkat RB, RS, atau RR, kab, desa, titik atau tanda `tanpa_titik` | BPBD | memasukkan ke SK |
| `bersk` | nomor SK, tanggal SK, penerbit (teks); rumah ada di SK | BPBD (Q3) | pencairan |
| `danacair` | minimal satu baris `rd_dana` tahap pertama: nilai, tanggal, rujukan dokumen | BPBD atau staf Deputi RR | mulai membangun |
| `dibangun` | foto progres titik `mulai` diterima (kamera, bertitik) | fasilitator mengunggah, BPBD menerima | pembangunan |
| `selesai_bangun` | foto titik `selesai` diterima | fasilitator mengunggah, BPBD menerima | serah terima |
| `serah_terima` | nomor berita acara, tanggal, foto berita acara, foto rumah dari kamera; titik beku dan segel | BPBD (menerima serah terima) | masa tunggu lalu kunjungan |
| `dihuni` | satu kunjungan fasilitator sesudah masa tunggu (Q7) dengan foto kamera dan isian dihuni = ya | BPBD menerima | selesai |

Sisi keluar:
- `ditolak`: dari `terverifikasi` atau `bersk`, alasan 20 sampai 300 karakter wajib.
- `mundur`: dari tahap mana pun sebelum `serah_terima`, alasan wajib (penerima mengundurkan diri, tidak ditemukan, pindah). Dana yang sudah tercatat tetap tercatat dan rumah ditandai `mundur_berdana` agar staf menindaklanjuti.
- Kunjungan menyatakan "tidak dihuni": rumah tetap `serah_terima` dan mendapat tanda `serah_tak_dihuni`; tidak ada tahap mundur otomatis.

Tahap tidak boleh dilompati. Mundur tahap (koreksi) hanya oleh staf Deputi RR, alasan wajib, menghasilkan baris jejak `balik` (tidak menghapus apa pun).

Dana tahap kedua dan seterusnya dicatat kapan saja sesudah `danacair` tanpa mengubah tahap; tiap baris dana punya nomor tahap pencairan.

## 3. Foto progres (F-7)

1. Fasilitator membuka daftar rumah tugasnya (cakupan wilayah).
2. Memilih rumah lalu titik foto (`mulai`, `tengah`, `selesai`, `serah`, `kunjungan`).
3. Kamera terbuka; tidak ada pilihan galeri. Stempel empat baris digambar di foto.
4. Kirim lewat antrean; tanpa sinyal tersimpan di perangkat (hanya foto dan isian nonpribadi).
5. Server mencatat waktu server, koordinat, jarak ke titik rumah, dan menandai `foto_jauh`, `foto_lama`, `foto_dobel` (hash sama dengan foto lain).
6. BPBD meninjau foto dan menekan Terima atau Tolak (alasan wajib untuk tolak). Foto ditolak tetap tercatat; tidak dihapus.

## 4. Serah terima dan segel (F-8)

1. BPBD mengisi nomor berita acara, tanggal, dan mengunggah foto berita acara dan foto rumah.
2. Tombol Terima serah terima membuat satu batch: baris jejak `serah_terima`, baris `rd_serah` versi 1 (isi beku), baris segel (`batchBersegel`).
3. Kode segel tampil dan masuk lembar cetak (RD-11). Halaman `/verifikasi/<kode>` memeriksa sidik dan hanya menampilkan sampul.
4. Koreksi sesudah beku: baris `rd_serah` versi baru (versi lama tidak pernah ditimpa) dengan segel baru; segel lama dicabut dengan baris baru (`segelCabut`).

## 5. Dihuni (F-9)

Setelah masa tunggu (Q7), rumah muncul di daftar kunjungan. Fasilitator memotret dari kamera, mengisi dihuni ya atau tidak, dan jumlah jiwa (angka, bukan nama). BPBD menerima; bila ya, tahap menjadi `dihuni`.

## 6. Papan (F-10 sampai F-12)

- Papan kab: hitungan rumah per tahap dan tingkat, daftar tanda, daftar macet (lebih dari 60 hari di tahap yang sama, Q9), selisih terhadap meja `rehab` dan Jitupasna.
- Papan nasional per kejadian: per provinsi lalu kab; kab tanpa baris tertulis "belum didata".
- Pembaruan papan terjadi saat dibuka (dihitung dari tabel, satu kueri teragregasi per kab), tanpa cron.

## 7. Penutupan dan pembersihan

Hitungan 5 tahun mengikuti penutupan berkas Lapor Lanjutan (D17, `src/lapor_lanjut.js:978`); rumah tanpa berkas itu menunggu Q6. Saat lewat, kolom `pribadi` dikosongkan dan foto di R2 dibuang; baris jejak, tanggal, dan segel tetap.

## 8. Kasus pinggir

| Kasus | Perlakuan |
| --- | --- |
| Rumah terangkat lalu objek tahap 2 dibatalkan (`lj_objek.status = batal`) | Rumah jejak tetap; tanda `sumber_batal` untuk ditinjau staf. |
| Kejadian digabung di Buku Besar | `kejadian_id` ikut pengalihan alias yang sudah ada (`sk_kejadian_alias`); tidak ada penyalinan baris. |
| Berkas Lapor Lanjutan ditutup dan dihapus pribadinya | Kolom pribadi jejak terpisah; kebijakan 5 tahun berjalan sendiri. |
| KK pindah rumah | Dicatat sebagai `mundur` dengan alasan; tidak ada pencocokan ke rumah lain. |
| Dua KK satu rumah | Dua baris, titik sama; tanda `dobel_titik` ditinjau manusia. |
