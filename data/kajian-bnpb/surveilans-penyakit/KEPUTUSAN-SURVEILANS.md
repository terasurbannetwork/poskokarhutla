# KEPUTUSAN-SURVEILANS: Surveilans penyakit pascabencana (diare, ISPA, DBD, leptospirosis)

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

## Masalah

Sesudah banjir, longsor, gempa, atau letusan, korban kedua sering penyakit di pengungsian: diare, infeksi saluran napas akut, demam berdarah, leptospirosis. Pimpinan bertanya "apakah ada lonjakan penyakit dan faskesnya masih bisa melayani?". Sistem hari ini hanya punya dua serpihan: kolom kebutuhan sektor `keb_kesehatan` (ya atau tidak, tanpa angka kasus) di meja pengungsi (`src/meja_spek.js:41`), dan status layanan `faskes` di Lifeline yang hanya diusulkan kuning dari laporan warga "faskes penuh" atau meja dampak faskes rusak (`src/lifeline_usulan.js:72`). Tidak ada hitungan kasus penyakit per pos dan per hari, tidak ada pembanding terhadap hari-hari sebelumnya, dan tidak ada tautan antara beban penyakit dan kondisi faskes sekitar.

## Keputusan pemilik

| No | Keputusan |
| --- | --- |
| K1 | 1 Des 2026: "Surveilans Penyakit Pascabencana: diare, ISPA, DBD, leptospirosis di pengungsian dan faskes sekitar kejadian, ambang waspada, ditautkan ke Lifeline faskes." |
| K2 | Paket dokumen dulu, baru kode (AGENTS.md 3.7). |

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Satuan data = (kejadian `KJ-`, kab4, pos, tanggal, penyakit, kelompok umur, sumber). Hanya hitungan kasus baru. Tidak ada tabel kejadian baru; tabel baru membawa `kejadian_id` FK ke `sk_kejadian`. | Gerbang keterpaduan (aturan D2 paket Keterpaduan); satu Buku Besar Kejadian. |
| D2 | Tiga sumber kasus yang terpisah selamanya: `pos` (formulir pos kesehatan pengungsian), `faskes` (rekap faskes sekitar), `skdr` (data surveilans Kemenkes, bila diizinkan). Tidak pernah dijumlah, tidak pernah dirata-rata, tidak pernah ditampilkan seolah setara. Layar menampilkan berdampingan dengan label sumber. | Definisi kasus dan cakupan tiap sumber berbeda; menjumlahkan menghitung orang yang sama dua kali. Prinsip yang sama dengan DIBI, petugas, dan radar di paket genangan satelit. |
| D3 | Data perorangan tidak ada di sistem: tanpa nama, NIK, nomor HP, alamat, atau diagnosis per orang. Hanya angka per pos per hari per penyakit per kelompok umur. | Data kesehatan adalah data spesifik menurut UU 27/2022; hitungan sudah cukup untuk sinyal. |
| D4 | Tiga keadaan per (pos, hari): belum lapor (tidak ada baris), lapor nihil (baris berangka 0 yang sengaja ditekan staf), lapor berangka. Kosong tidak pernah menjadi nol. | Aturan repo: kosong bukan nol; nol yang jujur harus dilaporkan. |
| D5 | Hasil mesin adalah sinyal, bukan status. Empat label: "belum cukup data", "tidak terdeteksi peningkatan", "meningkat, perlu dicek", "melewati ambang, perlu dicek segera". Tidak ada warna hijau dan tidak ada kata "aman", "bebas penyakit", atau "KLB". | Penetapan KLB milik dinas kesehatan; "tidak terdeteksi" bukan bukti tidak ada penyakit. |
| D6 | Ambang waspada hanya dari sumber yang dikutip. Sumber resmi (pedoman SKDR Kemenkes, kriteria KLB dalam peraturan menteri kesehatan, panduan WHO EWARN, standar Sphere) belum terverifikasi di repo (pencarian 1 Des 2026 tidak menemukan satu pun). Sampai SV-00 memverifikasi kutipannya, semua ambang di ALGORITMA.md berpil HIPOTESIS dan ditulis bawaan sementara. | Aturan pemilik: model tanpa uji balik dan ambang tanpa sumber tampil sebagai hipotesis. |
| D7 | Sistem tidak menyimpan atau menampilkan status KLB. Staf hanya mencatat "sudah diteruskan ke dinas kesehatan pada tanggal X" (tanpa mengirim apa pun otomatis). | KLB ditetapkan pejabat kesehatan; mesin tidak boleh menetapkan. Sama dengan Lifeline D3. |
| D8 | Tautan ke Lifeline faskes berupa tampilan berdampingan dan tombol buka laci sel faskes di kab yang sama. Surveilans tidak menulis ke `lf_*` dan tidak mengubah usulan atau warna Lifeline. | Beban penyakit bukan gangguan layanan; mencampur keduanya merusak kalibrasi usulan Lifeline (ALGORITMA Lifeline bagian 5). |
| D9 | Pos dikenali lewat `titik_id` (kode `TP-`) meja pengungsi bila ada, kalau tidak lewat nama tempat huruf kecil, persis cara Lifeline pengungsian (ALGORITMA Lifeline bagian 4). Tidak membuat register titik baru. | Satu daftar tempat pengungsian. |
| D10 | Sinyal dihitung saat halaman dibuka, di-cache tidak lebih sering dari sekali per 15 menit per kejadian. Tanpa cron baru. | Ranjau kuota baca D1 (Free 5 juta per hari). |
| D11 | Rute di bawah `/api/siklus/kejadian/:id/surveilans`; BPBD lewat `/api/instansi/siklus/...`, hanya kab wilayahnya, di luar wilayah dijawab 404 seragam. | Pola Lifeline, Kaji ulang, dan 3W. |
| D12 | Koreksi angka lewat baris baru yang menggantikan baris lama; baris lama tidak pernah diubah atau dihapus. Yang berlaku per kunci (pos, hari, penyakit, kelompok, sumber) adalah baris terbaru. | Riwayat append-only; angka yang pernah dibaca pimpinan bisa ditelusuri. |
| D13 | Daftar penyakit satu konstanta bersama (`public/inti/surveilans_konst.js`, ES module tanpa DOM, pola `public/inti/klaster.js`) yang diimpor Worker dan peramban. Menambah penyakit = mengubah satu tempat. | Satu sumber daftar. |
| D14 | Formulir pos memakai antrean luring yang ada (`public/inti/antre.js`), karena pos pengungsian sering tanpa sinyal. Tidak ada router WA baru. | Paket Keterpaduan: tidak ada router WA bersama (pemilik: "jangan"). |
| D15 | Sinyal "meningkat" hanya boleh tampil tanpa pil hipotesis bila lolos gerbang tampil (`scripts/umum/gerbang.py`) terhadap pembanding persistensi dan klimatologi pada jumlah alarm yang sama (`scripts/umum/pembanding.py`). Angka mentah per sumber selalu tampil, hanya label sinyalnya yang bersyarat. | Paket Kemampuan Inti D1 sampai D12. |

## Pertanyaan terbuka untuk pemilik (Q)

| Q | Pertanyaan | Bawaan sementara | Menahan |
| --- | --- | --- | --- |
| Q1 | Siapa yang memasukkan angka pos dan faskes? Hari ini tidak ada akun dinas kesehatan atau petugas pos kesehatan di sistem. | **[BAWAAN SEMENTARA]** Pusdalops dan Koordalops pusat untuk semua kab, akun BPBD untuk kab wilayahnya; mereka mengetik dari rekap yang diterima. Akun dinas kesehatan ditunda sampai pemilik memutuskan. Pimpinan hanya membaca. | SV-05 |
| Q2 | Apakah data SKDR (atau EWARS) Kemenkes boleh diakses, lewat jalur apa, dengan izin siapa? | **[BAWAAN SEMENTARA]** Tidak diasumsikan tersedia. Modul jalan penuh tanpa sumber `skdr`; kolomnya sudah ada tetapi kosong. Impor hanya sesudah izin tertulis. | SV-11 |
| Q3 | Ambang waspada tiap penyakit? | **[BAWAAN SEMENTARA, HIPOTESIS]** ALGORITMA.md bagian 4: rasio tiga hari terakhir terhadap rata-rata tiga harian pada tujuh hari sebelumnya, minimal kasus; penyakit jarang (DBD, leptospirosis) memakai hitungan mutlak. SV-00 selesai 2 Des 2026: Pedoman Algoritma SKDR 2021 memakai "naik 2 kali dari periode sebelumnya" tanpa minimal kasus (RISET bagian 3), berbeda dengan bawaan ini; perlu keputusan pemilik memilih rasio resmi atau bawaan. Sampai diputuskan, bawaan tetap dan berpil hipotesis. | tidak menahan |
| Q4 | Berapa lama sejak mulai kejadian surveilans berjalan? | **[BAWAAN SEMENTARA]** Delapan minggu sejak tanggal mulai atau sampai kejadian ditutup, mana lebih dulu; staf boleh memperpanjang. Alasan: leptospirosis dan DBD muncul berminggu sesudah banjir (rentang pastinya diverifikasi di SV-00). | SV-04 |
| Q5 | Penyakit yang dipantau? | **[BAWAAN SEMENTARA]** Empat yang disebut pemilik: diare akut, ISPA, DBD, leptospirosis. Penambahan (campak, tifoid, penyakit kulit, malaria) lewat konstanta D13 sesudah pemilik setuju. | tidak menahan |
| Q6 | Pemilahan umur? | **[BAWAAN SEMENTARA]** Dua kelompok: balita (di bawah 5 tahun) dan 5 tahun ke atas; tanpa pemilahan jenis kelamin. | SV-01 |
| Q7 | Sel kecil disamarkan? | **[BAWAAN SEMENTARA]** Ya: angka 1 sampai 4 per sel (pos, hari, penyakit, kelompok) tampil "kurang dari 5" bagi semua selain penginput baris itu, Pusdalops, Koordalops, dan Super Admin (BPBD ikut disamarkan); angka 0 tetap tampil sebagai nol yang jujur (D4); perhitungan sinyal memakai angka asli di server. | SV-06 |
| Q8 | Tampil di mana? | **[BAWAAN SEMENTARA]** Kartu "Surveilans penyakit" di halaman kejadian `/siklus` dan ringkasan di `/bnpb/dalops`; tidak publik, tidak di `public/data`. | SV-08, SV-10 |
| Q9 | Masuk Laporan Berkala ke Presiden? | **[BAWAAN SEMENTARA]** Ya, satu tabel hitungan per kejadian aktif, hanya hitungan kab (bukan per pos). Menunggu paket Laporan Berkala menerima bab baru. | SV-13 |
| Q10 | Notifikasi otomatis (WA, push) saat sinyal naik? | **[BAWAAN SEMENTARA]** Tidak ada notifikasi. Sinyal hanya tampil di layar. Alasan: sinyal masih hipotesis dan tidak ada router WA bersama. | tidak menahan |
| Q11 | Apakah sinyal penyakit boleh menjadi isyarat ke usulan Lifeline faskes? | **[BAWAAN SEMENTARA]** Tidak (D8). Tampil berdampingan saja. | tidak menahan |
| Q12 | Sumber label untuk uji balik sinyal (kejadian lonjakan yang dikonfirmasi)? | **[BAWAAN SEMENTARA]** Laporan lonjakan atau KLB yang diteruskan dinas kesehatan ke BNPB, dicatat staf sebagai label sesudah kejadian; SKDR bila Q2 dijawab ya. Tanpa label, sinyal tetap hipotesis selamanya. | SV-12 |
| Q13 | Pembanding klimatologi tanpa data SKDR historis? | **[BAWAAN SEMENTARA]** Hanya pembanding persistensi (tujuh hari sebelumnya); pembanding klimatologi menunggu Q2. Tanpa kedua pembanding gerbang tidak lolos, jadi pil hipotesis tetap. | SV-12 |
| Q14 | Retensi hitungan? | **[BAWAAN SEMENTARA]** Hitungan agregat tanpa data pribadi disimpan selama kejadian dan arsipnya; tidak ada penghapusan terjadwal. Dibuka kembali bila pemilik menilai hitungan per pos kecil bisa mengidentifikasi orang. | tidak menahan |
