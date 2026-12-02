# KEAMANAN-PRIVASI: Pos Komando Digital

Repo ini publik: tidak ada nama orang, nomor telepon, surel, atau data nyata di dokumen, fixture, atau uji.

| Data | Aturan |
| --- | --- |
| Pos, periode, ROP, rapat, notulen, tugas | Data operasi, tidak publik. Tidak ada berkas atau JSON di `public/`. Jawaban `private, no-store`. Tidak ada versi publik, mitra, atau pemirsa. |
| Hak | Matriks per tabel di `MATRIKS_PO` (`src/hak.js`). Tulis: moderator atau staf Pusdalops dan Koordalops, wilayah staf dicek (`dalamWilayahStaf`). Sahkan dan tutup pos: Koordalops atau Super Admin (Q4). Baca: itu ditambah Pimpinan. Akun BPBD baca-saja untuk pos di wilayahnya dan hanya lewat rute `/api/instansi/...` (Q14). Tamu, pemirsa, instansi lain: 403. Tamu ditolak sebelum body dibaca. |
| Identitas pelaku | `oleh` dari sesi (`staf:<id>` atau `admin:<kode>`), tidak pernah dari body. Untuk Pimpinan dan BPBD jawaban membuang `oleh` dan hanya memuat peran. |
| Pemegang jabatan | Disimpan sebagai `orang_id` atau teks unit. Nama dibaca dari register `orang` saat tampil untuk staf berhak. Tidak ada pencocokan orang dari nama. Tidak ada nama di `sk_jejak`, `dl_tindak_log`, atau WA. |
| Versi beku dan cetak | Memuat nama pemegang jabatan hanya bila Q5 dijawab ya (bawaan); disimpan di R2 privat `posko/`, tidak di repo. Halaman verifikasi `/verifikasi/<kode>` hanya sampul: judul, wilayah, periode, versi, tanpa isi dan tanpa nama. Segel bukan tanda tangan elektronik. |
| Teks bebas | Dibersihkan karakter kontrol dan spasi ganda; ditolak bila memuat nomor telepon atau surel (`teks()`); batas panjang per kolom di skema. Panduan isian: tulis keputusan dan tugas, bukan menyalahkan orang. Tanpa HTML; layar memakai `textContent`. |
| Nomor WA penanggung | Hanya dibaca server saat membuat antrean `wa_antre`, dari `orang.wa` dengan persetujuan terakhir `setuju = 1`. Tidak masuk jawaban API, log, atau uji. Pesan hanya berisi judul tugas dan tenggat. Sistem tidak membaca WA masuk dan tidak punya router WA bersama. |
| Korban dan warga | ROP dan notulen tidak menerima kolom angka korban atau data warga; angka situasi hanya tautan ke sitrep beku. Tanpa nama korban, foto, atau koordinat tepat. |
| Penyalahgunaan | Batas 120 tulis per 10 menit per pengisi. Batas pengingat 3 per tugas dan satu pesan per orang per jam. Pembekuan memakai tulis-sekali, jadi tidak bisa ditimpa. |
| Append-only | `po_penugasan`, `po_notulen`, `po_beku` ber-pemicu tolak UPDATE dan DELETE; riwayat status di `dl_tindak_log` yang sudah append-only. Pengecualian tersendiri: tidak ada rute hapus. |
| Retensi | Tidak ada penghapusan otomatis (Q11). |
| Kejadian digabung atau dibatalkan | Pos tidak bisa ditulis lagi; tetap terbaca staf. |
| Klaim | Tidak pernah menulis "aman". Susunan jabatan berpil hipotesis sampai Q2 dijawab. |
| Review | `guard-api` dan `security-reviewer` untuk semua rute; `migrasi-idempoten` untuk migrasi; `selera-angka` dan `inp-reviewer` untuk layar. |
