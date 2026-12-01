# PRD: Surveilans penyakit pascabencana

## Tujuan

Staf Pusdalops dan Koordalops (dan BPBD untuk wilayahnya) melihat satu tempat: berapa kasus diare, ISPA, DBD, dan leptospirosis dilaporkan di pos pengungsian dan faskes sekitar tiap kab terdampak, apakah angkanya meningkat dibanding hari-hari sebelumnya, seberapa lengkap pelaporannya, dan bagaimana kondisi faskes di kab itu menurut Lifeline. Hasilnya bahan untuk menghubungi dinas kesehatan, bukan penetapan apa pun.

## Peran

| Peran | Lihat | Tulis |
| --- | --- | --- |
| Super Admin, Pusdalops, Koordalops | semua kab, angka asli, rincian pos | angka pos dan faskes, catatan diteruskan |
| Akun BPBD | kab wilayahnya saja, sel kecil (1 sampai 4) tersamar | angka pos dan faskes di kab wilayahnya (Q1) |
| Pimpinan | ringkasan kab, sel kecil tersamar | tidak |
| Publik, mitra, pemirsa | tidak ada | tidak |

## Fitur

| Kode | Fitur | Catatan |
| --- | --- | --- |
| F-1 | Formulir lapor harian pos: pos, tanggal, empat penyakit, dua kelompok umur, tombol "lapor nihil" | luring lewat antrean; satu layar |
| F-2 | Formulir rekap faskes sekitar (puskesmas, rumah sakit): sama bentuknya, sumber `faskes` | terpisah dari pos |
| F-3 | Koreksi angka lewat baris baru, riwayat terbaca | D12 |
| F-4 | Kisi kab x penyakit per sumber, dengan cakupan pelaporan (pos lapor dari pos terbuka) | tanpa menjumlah sumber |
| F-5 | Sinyal per kab per penyakit per sumber, empat label | HIPOTESIS sampai gerbang lolos |
| F-6 | Laci kab: deret harian tujuh sampai 28 hari, pos mana yang belum melapor, laju per 1.000 jiwa bila jiwa pengungsi ada | rincian pos hanya peran staf |
| F-7 | Tautan Lifeline faskes: status resmi dan usulan faskes kab itu tampil di kartu, tombol buka laci Lifeline | tidak menulis ke Lifeline |
| F-8 | Catatan "sudah diteruskan ke dinas kesehatan" (tanggal, catatan bebas tanpa nomor) | bukan notifikasi |
| F-9 | Ringkasan per kejadian di `/bnpb/dalops` | menunggu Q8 |
| F-10 | Satu tabel hitungan per kejadian di Laporan Berkala | menunggu Q9 |
| F-11 | Impor SKDR sebagai sumber `skdr` | menunggu Q2; modul jalan tanpanya |
| F-12 | Uji balik sinyal dan gerbang tampil | menunggu label Q12 |
| F-13 | Halaman metode di Docs Centurisk97 (apa yang dihitung, apa yang tidak) | `docs-situs` |

## Larangan

1. Tidak ada nama, NIK, nomor HP, alamat, atau diagnosis per orang, di kolom mana pun, termasuk catatan bebas.
2. Tidak pernah menulis "aman", "bebas penyakit", "tidak ada wabah", atau "KLB" sebagai keluaran mesin.
3. Tidak menjumlahkan atau merata-ratakan `pos`, `faskes`, dan `skdr`.
4. Kosong tidak pernah menjadi nol; belum lapor tampil "belum lapor".
5. Tidak mengubah usulan, warna, atau riwayat Lifeline.
6. Tidak ada tampilan publik, tidak ada berkas di `public/data`, tidak ada ekspor CSV hitungan per pos.
7. Tidak ada notifikasi otomatis (Q10) dan tidak ada router WA.
8. Ambang tanpa sumber tidak tampil tanpa pil hipotesis.
9. Tidak membuat kejadian atau mengubah fase kejadian di Buku Besar.
10. Tidak ada akun, tabel, atau sesi baru untuk dinas kesehatan sebelum Q1 dijawab.

## Di luar lingkup

Rekam medis, pencatatan pasien, logistik obat (milik klaster kesehatan di 3W dan meja logistik), penetapan KLB, prakiraan penyakit dari iklim.
