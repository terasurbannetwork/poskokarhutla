# KEPUTUSAN: Pengungsian Terpadu (kartu QR, kebutuhan per posko, distribusi tercatat, pindah posko)

Dokumen ini menang atas semua dokumen lain di folder ini. Paket induk: `data/kajian-bnpb/lapor-lanjutan/` (Lapor Bencana tahap 2). Keputusan K1 sampai K11 dan D1 sampai D24 di sana tetap berlaku kecuali yang diganti secara tertulis di sini. Pertanyaan yang belum dijawab pemilik tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

## Apa yang sudah ada dan apa yang baru

Sebagian besar fondasi sudah dibangun di tahap 2 (tiket `LJ-*` semua selesai, status 1 Des 2026). Paket ini **perluasan**, bukan sistem kedua.

| Kebutuhan | Sudah ada (dipakai ulang) | Baru di paket ini |
| --- | --- | --- |
| Register tempat pengungsian bernomor `TP-` | `titik_pengungsian` (`migrations/0134_titik_pengungsian.sql`), objek `titik` di `lj_objek` | isian sarana fisik titik (luas, jamban, sumber air) |
| Pengungsi per orang berinduk kepala keluarga, umur, L/P, rentan, tanggal masuk dan keluar | objek `jiwa`, spek di `src/lapor_lanjut_spek.js:41` | kartu per keluarga, riwayat penempatan |
| Data pribadi terpisah, jejak append-only, akses tercatat | `lj_objek.pribadi`, `lj_jejak`, `lj_akses` (`migrations/0161_lapor_data.sql`) | tidak berubah |
| Rekap harian per titik ke meja `pengungsi` | `titikHari` (`src/lapor_lanjut_spek.js:235`) dan `dorongRekap` (`src/lapor_lanjut_meja.js:114`) | dihitung dari riwayat penempatan, bukan dari satu kolom titik |
| Tim berkas, token per orang, kuki | `lj_tim` (D11, D20) | tidak berubah |
| Antrean luring dengan saluran `rahasia` | `public/inti/antre.js` (D21) | jenis butir baru: pindai, distribusi, pindah |
| Pembuat kode Crockford dan QR vendor | `src/segel.js:11-24`, `public/vendor/qrcode/` | kode kartu memakai pola yang sama |
| Standar kebutuhan dasar | belum ada di kode | hitung kebutuhan per posko (ALGORITMA 3) |
| Catatan distribusi bantuan per penerima | belum ada | `pg_distribusi` |

## Keputusan pemilik (K)

| No | Tanggal | Keputusan |
| --- | --- | --- |
| K1 | 1 Des 2026 | "Pengungsian Terpadu: registrasi pengungsi berkartu QR, kebutuhan per posko dihitung dari jumlah jiwa, distribusi tercatat, pengungsi pindah posko tetap satu data." |
| K2 | 1 Des 2026 | "Melanjutkan Lapor tahap 2." Paket ini melanjutkan, tidak menggantikan, `lapor-lanjutan`. |

Keputusan induk yang mengikat paket ini: K4 (data pribadi di D1 dan R2 di balik sesi, tidak pernah di `public/`, NIK opsional, foto wajah anak tidak wajib), K5 (isian bisa dikerjakan luring), K6 (tim BPBD ikut mengisi), K8 (tidak ada pencocokan orang antarkab/kab), K9 (data pribadi dihapus 5 tahun sesudah kejadian selesai), K10 (kriteria RB, RS, RR). Dari paket keterpaduan: orang tidak pernah dicocokkan dari nama (`keterpaduan/KEPUTUSAN-KETERPADUAN.md` K6, D10).

## Keputusan rancangan (D, agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Satu orang tetap **satu objek `jiwa`** sepanjang hidupnya di berkas. Pindah posko tidak membuat objek baru, tidak menyalin, dan tidak mencocokkan nama; yang bertambah hanya satu baris riwayat penempatan `pg_tempat`. `jiwa.titik` tetap ada sebagai tempat kini (salinan dari penempatan terbuka) supaya `dorongRekap` yang ada tidak berubah. | K1 "tetap satu data"; K8 dan keterpaduan melarang pencocokan nama. |
| D2 | Kartu QR **per keluarga (kepala keluarga)**, bukan per orang. Anggota ikut lewat `jiwa.kk`. Anak terpisah dari wali dan orang tanpa keluarga memegang kartu sendiri (kepala keluarga "diri"). Tabel `pg_kartu`. | Unit bantuan dan pendataan Juklak adalah keluarga; satu kartu mengurangi risiko hilang. Q1. |
| D3 | **QR hanya memuat kode acak 10 huruf** (Crockford, pola `buatKode` di `src/segel.js`) dalam bentuk `https://centurisk97.id/kartu/<kode>`. Tidak ada nama, NIK, HP, umur, posko, atau nomor berkas di QR atau di URL. Halaman `/kartu/<kode>` tanpa sesi hanya menjawab satu kalimat tetap ("Kartu pengungsi. Hanya dapat dibaca petugas posko.") dan nol data. Server menyimpan hanya HMAC kode (`kode_sha`), bukan kode terbaca. | K4; kartu hilang atau terfoto tidak membuka data siapa pun. |
| D4 | Isi lembar kartu cetak: QR, kode terbaca (`ABCDE-FGHJK`), nomor urut kartu di berkas, nama posko saat terbit. **Tanpa nama orang** (Q2). | Kartu tidak boleh jadi dokumen identitas yang bocor. |
| D5 | Kebutuhan per posko **dihitung, tidak diketik**, dari jiwa aktif pada tanggal itu di titik itu, dengan standar minimal Perka BNPB 7/2008 Bab IV (`data/raw/hukum/teks/perka-nomor-7-tahun-2008.json`, halaman tercetak 7 sampai 11). Angka standar hanya yang tertulis di sana; butir yang tidak punya angka sumber tidak dihitung dan ditulis "angka standar belum ada" (Q6). | Aturan repo: angka hanya dari sumber yang dikutip. |
| D6 | Perbandingan kebutuhan dengan yang tersedia hanya bila **tersedia didata**. Tersedia kosong tampil "belum didata", tidak pernah 0 (D15 induk). Mesin tidak pernah menulis "terpenuhi" atau "aman"; ia menulis selisih angka. | Kosong bukan nol. |
| D7 | Distribusi tercatat per kejadian pemberian: `pg_distribusi` append-only. Penerima bisa satu keluarga (lewat kartu) atau posko secara keseluruhan. Pemberi bantuan ditulis sebagai teks (instansi atau lembaga), sesuai Perban BNPB 3/2018 Pasal 13 ayat 3 dan 4 (pemberi bantuan wajib tercatat di pos komando atau pos lapangan). Salah catat dibatalkan dengan baris pembatal, tidak dihapus. | Akuntabilitas bantuan; pola append-only `lj_jejak`. |
| D8 | **Tidak ada tulis ke stok LogPal** (`logpal_barang`, `logpal_mutasi`). Distribusi di sini adalah catatan penerimaan di posko, bukan mutasi gudang. Kolom `rujukan_logpal` hanya teks bebas opsional. Pertanyaan terbuka LogPal (Q2, Q5, Q6, Q9 di `logpal/KEPUTUSAN-LOGPAL.md`) tidak dijawab di sini. | Tidak ada mesin stok kedua; tidak melangkahi keputusan pemilik di LogPal. |
| D9 | Pindah posko di dalam satu berkas (satu kab/kota): petugas memindai kartu, memilih posko tujuan; `pg_tempat` menutup baris lama (`keluar` = tanggal pindah) dan membuka baris baru di titik tujuan. Seluruh anggota keluarga ikut, kecuali yang dipilih tinggal. Jejak di `lj_jejak` aksi `pindah`. | K1. |
| D10 | **Pindah antarkab atau antarberkas tidak didukung** (Q8). Kartu yang dipindai di berkas lain menjawab "tidak dikenal di berkas ini", tanpa petunjuk berkas mana. | K8. |
| D11 | Tidak ada peran baru. Pemindai kartu, pencatat distribusi, dan pemindah posko adalah anggota tim berkas (`lj_tim`, `bpbd_tim`) atau ketua. Petugas posko non-BPBD ditambah ketua sebagai anggota seperti biasa (Q4). | Tanpa akun baru dan tanpa mengubah CHECK `lj_tim.peran`. |
| D12 | Luring: pindai, distribusi, dan pindah masuk antrean `public/inti/antre.js` biasa. Data pribadi tidak pernah dimuat ke perangkat untuk dikenali luring (D21 induk): saat luring layar menulis "Kartu ABCDE tercatat, nama tampil setelah terkirim", bukan nama. | D21; K5. |
| D13 | Kartu dicabut oleh ketua atau anggota (hilang, ganti); kode baru terbit, kode lama berstatus `dicabut` dan menolak pindai. Berkas ditutup: semua kartu otomatis `kedaluwarsa`. | Kartu hilang tidak jadi celah. |
| D14 | Rekap distribusi masuk versi beku `lj_beku` saat penutupan sebagai angka per butir per posko, tanpa penerima. Segel dokumen tidak ditambah di paket ini (Q13). | D14 induk: versi beku tanpa data pribadi. |
| D15 | Layar baru berada di bawah `public/lapor/data/` (tab Posko dan tab Kartu). Tidak ada folder akar baru di `public/` atau `scripts/`. | Tidak memicu gerbang folder modul baru. |
| D16 | Tidak ada versi publik, tidak ada angka pengungsian di alun-alun, dan tidak ada tombol cari orang. Pencarian orang hilang tetap milik paket `orang-hilang-publik`. | D17 induk. |

## Pertanyaan terbuka (Q) dengan bawaan sementara

| No | Pertanyaan | Bawaan sementara | Tiket |
| --- | --- | --- | --- |
| Q1 | Kartu per keluarga atau per orang? | **[BAWAAN SEMENTARA]** Per keluarga; orang terpisah dari wali memegang kartu sendiri. | PG-04 |
| Q2 | Nama kepala keluarga dicetak di kartu? | **[BAWAAN SEMENTARA]** Tidak. Kode, nomor urut, nama posko saja. | PG-05 |
| Q3 | Perka BNPB 7/2008 masih berlaku sebagai standar atau sudah diganti? Statusnya belum diperiksa di JDIH. | **[BAWAAN SEMENTARA]** Dipakai sebagai satu-satunya sumber angka, ditandai "Perka BNPB 7/2008" di layar; angka mudah diganti di satu tabel (`STANDAR`). | PG-02 |
| Q4 | Perlu peran posko terbatas (hanya pindai dan distribusi)? | **[BAWAAN SEMENTARA]** Tidak; anggota tim. | PG-07 |
| Q5 | Standar pangan: bahan makanan 400 g beras per orang per hari atau dapur umum 2 kali makan? | **[BAWAAN SEMENTARA]** Posko memilih modenya (`bahan` atau `dapur_umum`), bawaan `bahan`. | PG-03 |
| Q6 | Kebutuhan kelompok rentan (makanan bayi, pembalut, makanan lansia): angka dari mana? Perka 7/2008 menyebut "bentuk khusus" tanpa angka. | **[BAWAAN SEMENTARA]** Tidak dihitung. Layar hanya menampilkan jumlah orangnya per kelompok. Satu-satunya angka rentan yang dihitung: popok cuci dan selimut bayi di bawah 2 tahun (tertulis di sumber). | PG-03 |
| Q7 | Hari ke berapa untuk air 7 liter (tiga hari pertama) lalu 15 liter? | **[BAWAAN SEMENTARA]** Dihitung per orang sejak tanggal masuk pertamanya ke pengungsian di berkas; pindah posko tidak mengulang hitungan. | PG-03 |
| Q8 | Pindah antarkab: boleh dengan kartu yang sama? | **[BAWAAN SEMENTARA]** Tidak didukung (K8). Pemilik perlu memutuskan bila kebutuhan ini nyata. | PG-08 |
| Q9 | Ada jatah per keluarga per hari yang ditetapkan? | **[BAWAAN SEMENTARA]** Tidak ada jatah; mesin hanya memberi peringatan "butir ini sudah tercatat untuk keluarga ini hari ini", tidak menolak. | PG-09 |
| Q10 | Distribusi disambung ke stok LogPal? | **[BAWAAN SEMENTARA]** Tidak (D8). | PG-09 |
| Q11 | Pemberi bantuan wajib dari daftar organisasi 3W (`tiga-w/`)? | **[BAWAAN SEMENTARA]** Teks bebas, opsional kode organisasi; tidak ada tautan paksa. | PG-09 |
| Q12 | Cara memeriksa pemegang kartu benar pemiliknya? | **[BAWAAN SEMENTARA]** Petugas mencocokkan nama di layarnya dengan orang di hadapan; tidak ada pencocokan wajah. | PG-06 |
| Q13 | Berita acara distribusi per posko perlu disegel (`segel-dokumen/`)? | **[BAWAAN SEMENTARA]** Tidak di tahap ini; rekap hanya masuk versi beku penutupan. | PG-12 |
| Q14 | Ambang peringatan kapasitas: luas tersedia dibagi 3 m2 per orang kurang dari jumlah jiwa? | **[BAWAAN SEMENTARA]** Peringatan angka saja, tidak ada status warna "penuh". | PG-03 |

| Q15 | Perlu penanda "lindungi lokasi" untuk keluarga berisiko jika posko diketahui? (rincian di KEAMANAN-PRIVASI) | **[BAWAAN SEMENTARA]** Belum ada; ketua mendata tanpa kartu atas pertimbangannya. Perlu jawaban sebelum F1. | PG-04 |

## Fase

| Fase | Isi | Syarat lanjut |
| --- | --- | --- |
| F0 Uji | Nomor uji dan PEMILIK; satu berkas, dua posko, satu kartu, pindah, distribusi, luring | RENCANA-UJI bagian 3 hijau; migrasi paket ini diterapkan pemilik di D1 produksi |
| F1 Rintisan | Beberapa BPBD dari F1 paket induk | Q1, Q2, Q3, Q5 dijawab |
