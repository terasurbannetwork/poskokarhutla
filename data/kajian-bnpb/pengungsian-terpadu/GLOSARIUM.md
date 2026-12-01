# GLOSARIUM: Pengungsian Terpadu

| Istilah | Arti |
| --- | --- |
| Pengungsian Terpadu | Perluasan tahap 2 Lapor Bencana: kartu keluarga, kebutuhan per posko, distribusi tercatat, pindah posko dalam satu data |
| Posko, titik, `TP-` | Tempat pengungsian bernomor tetap di register `titik_pengungsian`; satu titik satu posko dalam dokumen ini |
| Kartu | Lembar berQR per keluarga; QR hanya memuat kode acak, tidak ada data pribadi |
| Kode kartu | 10 huruf Crockford (tanpa I, L, O, U) tampil `ABCDE-FGHJK`; tidak disimpan terbaca di server |
| `kode_sha` | HMAC kode kartu yang disimpan server untuk mencari kartu |
| Kepala keluarga | Objek `jiwa` dengan `kk = diri`; pemegang kartu keluarga |
| Anggota | Objek `jiwa` yang merujuk kepala keluarga; ikut kartu itu |
| Penempatan (`pg_tempat`) | Satu periode tinggal satu orang di satu titik; pindah menutup satu periode dan membuka yang baru |
| Pindah posko | Memindahkan keluarga atau sebagian anggota ke titik lain di berkas yang sama; tetap satu objek orang |
| Jiwa aktif | Orang yang masuk pada atau sebelum tanggal itu dan belum keluar, di titik itu |
| `bayi_baduta` | Umur 0 atau 1 tahun (di bawah dua tahun); dasar popok dan selimut bayi |
| Standar minimal | Angka kebutuhan dasar per orang dari Perka BNPB 7/2008 Bab IV; tidak ada angka di luar yang dikutip |
| `STANDAR` | Satu tabel di `src/pengungsian.js` memuat butir, rumus, dan letak sumbernya |
| Kebutuhan hitung | Hasil rumus dari jiwa aktif; tidak pernah diketik |
| Tersedia | Sarana atau bantuan yang tercatat di posko; kosong berarti "belum didata", bukan nol |
| Selisih | Tersedia dikurangi kebutuhan; bukan status "terpenuhi" |
| Distribusi | Catatan satu kejadian pemberian bantuan: butir, jumlah, pemberi, penerima keluarga atau posko, tanggal |
| Catatan pembatal | Baris `batal` yang merujuk satu catatan distribusi; baris asli tidak dihapus |
| Pemberi bantuan | Instansi atau lembaga yang memberi; teks bebas, opsional kode organisasi |
| Galat seragam | Jawaban sama persis untuk kartu tidak dikenal, dicabut, kedaluwarsa, atau berkas lain |
| Kedaluwarsa | Status kartu saat berkas ditutup |
| Mode pangan | `bahan` (beras 400 g per orang per hari) atau `dapur_umum` (2 kali makan), dipilih per posko |
| Tahap 2, berkas, tim | Istilah paket induk `lapor-lanjutan/GLOSARIUM.md` |
