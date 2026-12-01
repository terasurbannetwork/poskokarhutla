# PRD: Pos Komando Digital

## Tujuan

Memberi tiap kejadian Buku Besar satu rumah koordinasi komando: siapa memegang jabatan apa, apa rencana operasi periode ini, apa hasil rapat, dan siapa wajib mengerjakan apa sebelum kapan. Semuanya berjejak, bisa dicetak, dan bisa disegel.

## Pengguna

| Peran | Kebutuhan |
| --- | --- |
| Koordalops, Pusdalops | membuka pos, mengisi jabatan, menyusun ROP, memimpin rapat, mencatat notulen, membagi tugas |
| Koordalops, Super Admin | mengesahkan ROP |
| Pimpinan | membaca struktur, ROP, notulen, tugas lewat tenggat |
| Akun BPBD (baca-saja, Q14) | melihat pos di wilayahnya |
| Moderator | seperti Pusdalops |

## Fitur

| ID | Fitur | Catatan |
| --- | --- | --- |
| F-1 | Buka dan tutup pos komando per kejadian, bertingkat pusat, provinsi, kab/kota, lapangan | D1, D3 |
| F-2 | Bagan struktur komando dengan pemegang jabatan; serah terima tercatat | D4, D5 |
| F-3 | Periode operasi: buat, usulkan periode berikutnya, tutup | D6 |
| F-4 | Rencana operasi periode: sasaran, strategi, keselamatan, sumber daya, tugas per seksi, tautan sitrep beku | D7 |
| F-5 | Sahkan dan bekukan ROP bernomor versi; segel; cetak A4 | D8, D9 |
| F-6 | Rapat: jadwal, peserta, status | D10 |
| F-7 | Notulen: butir bahasan, keputusan, tugas; koreksi dengan butir baru; bekukan | D10 |
| F-8 | Tugas per seksi dengan tenggat, penanggung (orang atau unit), status Belum, Dikerjakan, Selesai, riwayat | D11 |
| F-9 | Papan pos: hitungan tugas terbuka, lewat tenggat, selesai per seksi; rapat berikutnya; periode berjalan | |
| F-10 | Pengingat tenggat lewat WA (H-1 dan lewat) | D12 |
| F-11 | Tugas terbuka dibawa ke periode berikutnya sebagai tautan, tidak disalin | ALGORITMA 8 |
| F-12 | Daftar pos aktif lintas kejadian | |

## Di luar lingkup

- Membuat atau mengubah fase kejadian; menjadi buku kejadian kedua.
- Router WA bersama, membaca WA masuk, balasan lewat WA.
- Model, skor, AI, saran otomatis isi ROP.
- Unggah lampiran dan foto (Q10).
- Dasbor Pimpinan dan Laporan Berkala (Q13, fase 2).
- Menggantikan sitrep dan renops yang ada.
- Absen petugas dan logbook (paket lapangan), 3W, Lifeline: hanya dibaca bila perlu, tidak diubah.
- Data publik: tidak ada versi publik, tidak ada berkas di `public/data`.

## Larangan

- Tidak pernah menulis "aman".
- Kosong tidak pernah menjadi nol: pos tanpa tugas tertulis "belum ada tugas", bukan 0 persen atau 100 persen.
- Tidak ada nama atau nomor telepon di repo, log, jejak, atau teks pengingat.
- Tidak ada data dummy dan tidak ada tombol uji.
- Jabatan dan susunan berpil hipotesis sampai Q2 dijawab.

## Kriteria berhasil

Satu kejadian nyata dijalankan penuh di pos komando: struktur terisi, tiga periode dengan ROP beku, rapat dengan notulen beku, tugas dengan pengingat, dan Kaji ulang bisa menunjuk ke bahan itu. Kriteria terima per tiket ada di RENCANA-UJI.md.
