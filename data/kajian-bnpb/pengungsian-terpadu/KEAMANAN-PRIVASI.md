# KEAMANAN-PRIVASI: Pengungsian Terpadu

Paket induk `lapor-lanjutan/KEAMANAN-PRIVASI.md` berlaku penuh (data spesifik UU 27/2022, matriks hak, masa simpan K9). Bagian ini hanya menambah yang baru. Dasar pemrosesan tetap pelaksanaan tugas penanggulangan bencana oleh BPBD; tujuan dibatasi untuk pendataan, perlindungan, dan penyaluran bantuan kepada pengungsi kejadian itu.

## Data baru dan tempatnya

| Data | Tempat | Pribadi? | Siapa membaca |
| --- | --- | --- | --- |
| Kode kartu terbaca | tidak disimpan di server; hanya di layar sekali dan di kartu fisik | kunci akses | pemegang kartu |
| HMAC kode kartu, status, nomor urut | D1 `pg_kartu` | tidak | tim berkas, staf |
| Penempatan (objek, titik, tanggal) | D1 `pg_tempat` | tidak langsung; objek merujuk orang | tim berkas, staf |
| Distribusi (butir, jumlah, pemberi, penerima = id kepala keluarga) | D1 `pg_distribusi` | tidak langsung | tim berkas, staf |
| Sarana posko dan kebutuhan hitung | `lj_objek.data` titik, dihitung saat dibaca | tidak | tim berkas, staf, rekap saja bagi akun provinsi |
| Nama, HP, NIK, kondisi | tetap `lj_objek.pribadi` (induk) | ya | sesuai induk |

Penerima distribusi adalah id objek, bukan nama. Nama muncul hanya lewat tampilan keluarga berhak yang tercatat `lj_akses`.

## Matriks hak tambahan

| Aksi | Ketua | Anggota | Staf Pusdalops | Admin | Akun lembaga kab | Akun provinsi | Lainnya |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Terbit, cabut kartu | ya | ya | tidak | tidak | tidak | tidak | tidak |
| Pindai (lihat keluarga) | ya | ya | tidak (lihat lewat daftar, Tampilkan tercatat) | ya | tidak | tidak | tidak |
| Pindah posko | ya | ya | tidak | tidak | tidak | tidak | tidak |
| Catat dan batalkan distribusi | ya | ya (batal hanya catatannya sendiri) | tidak | tidak | tidak | tidak | tidak |
| Lihat kebutuhan dan rekap distribusi | ya | ya | ya | ya | kabnya | rekap saja | tidak |
| Lihat penerima per keluarga | ya | ya | tersamar | ya | tersamar | tidak | tidak |

## Larangan yang diuji (gerbang mesin)

1. QR dan URL `/kartu/<kode>` tidak memuat nama, NIK, HP, umur, posko, nomor berkas, atau id objek; halaman itu tidak membaca D1 dan memberi respons identik untuk semua kode (termasuk kode sah, tidak sah, dicabut).
2. Server tidak menyimpan kode terbaca (tabel `pg_kartu` hanya `kode_sha`) dan tidak mencatatnya di log Worker atau di `lj_jejak`. Kode kartu pada jalur `/kartu/<kode>` bisa tercatat di log akses Cloudflare di luar kendali Worker; karena itu kode saja tidak membuka data apa pun tanpa sesi berhak.
3. Pindai kartu tidak dikenal, dicabut, kedaluwarsa, atau milik berkas lain memberi galat seragam dengan waktu respons tak berbeda berarti.
4. Batas laju pindai: 30 per menit dan 600 per hari per orang; lewatnya mencatat `lj_akses` aksi `ditolak`.
5. Tidak ada pencocokan orang dari nama saat terbit ulang atau pindah; terbit ulang merujuk objek, bukan teks.
6. Pindah antarberkas ditolak; tidak ada petunjuk bahwa kartu ada di berkas lain (K8).
7. Tidak ada data `pg_*` di `public/`, di respons tanpa kuki atau sesi, di log Worker, atau di pesan WA ke selain tim berkas. Balasan WA hanya jumlah dan status.
8. Antrean luring tidak menyimpan nama atau pribadi; saluran `rahasia` tetap hanya untuk isian pribadi tahap 2.
9. `pg_distribusi` tidak punya jalan ubah dan hapus; salah catat hanya dengan baris pembatal.
10. Tulis `pg_*` dan jiwa ditolak bila berkas tidak `terbuka`, di SQL, bukan hanya kode.
11. Tidak ada klaim "aman", "terpenuhi", atau "tuntas" di layar atau pesan; hanya angka dan selisih.
12. Fixture uji memakai nomor rekaan, kode kartu rekaan, dan nama rekaan yang jelas fiktif; tidak ada nomor atau nama nyata di repo.

## Ancaman khusus

| Ancaman | Penangkal |
| --- | --- |
| Kartu hilang atau difoto orang lain | QR hanya kode; tanpa sesi tidak membuka apa pun; cabut dan terbit ulang (D13) |
| Kartu dijual atau dipinjam untuk jatah ganda | petugas mencocokkan nama di layar dengan orang di hadapan (Q12); peringatan penerimaan ganda; riwayat per keluarga |
| Tebak kode | 50 bit, HMAC, batas laju, galat seragam |
| Kartu dicetak ulang secara liar | kode tidak bisa dilihat lagi; salinan fisik sama dengan kartu asli; cabut menggugurkan semua salinan |
| Pelacakan orang lewat riwayat penempatan (misalnya korban kekerasan, orang dengan perlindungan) | riwayat hanya terbaca tim berkas dan staf berhak, tersamar bagi staf; tidak ada pencarian lintas berkas; catatan "lindungi lokasi" ditunda sampai pemilik memutuskan (Q15) |
| Anak terpisah dari wali | kartu sendiri; tanpa foto wajah anak; data anak tidak masuk antrean luring pribadi |
| Distribusi fiktif oleh anggota | jejak per pengisi, batal tercatat, rekap per posko terlihat staf |
| Data pribadi bocor dari perangkat petugas | tidak dimuat ke perangkat untuk dikenali luring (D12); kuki bisa dicabut |

## Retensi

Kartu `kedaluwarsa` saat berkas ditutup. Data pribadi dihapus 5 tahun sesudah penutupan diterima (D23 induk, cron `hapusPribadiLama` tidak berubah). `pg_tempat` dan `pg_distribusi` tidak memuat data pribadi sehingga tetap ada untuk audit penyaluran dan riset, merujuk id objek yang pribadinya sudah kosong.

## Pertanyaan terbuka tambahan

Q15. Perlukah penanda "lindungi lokasi" untuk keluarga yang berisiko jika posko diketahui (misalnya korban kekerasan)? **[BAWAAN SEMENTARA]** Belum ada; keluarga seperti itu didata oleh ketua tanpa kartu atas pertimbangannya sendiri. Perlu keputusan pemilik sebelum F1.
