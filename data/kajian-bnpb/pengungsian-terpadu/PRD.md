# PRD: Pengungsian Terpadu

## Tujuan

Petugas BPBD dan timnya mendaftarkan keluarga pengungsi sekali, memberi kartu QR tanpa data pribadi, lalu memakai kartu itu untuk memindahkan posko dan mencatat bantuan yang diterima. Kebutuhan dasar tiap posko dihitung dari jumlah jiwa dan kelompok rentan menurut standar yang dikutip. Satu orang tetap satu data walau berpindah posko. Paket ini melanjutkan Lapor tahap 2 (`lapor-lanjutan`), tidak membuat sistem pendataan kedua.

## Peran

| Peran | Bisa | Tidak bisa |
| --- | --- | --- |
| Ketua berkas dan anggota tim (`lj_tim`) | Terbitkan, cabut, cetak kartu; pindai; pindah posko; catat distribusi; isi sarana posko; lihat kebutuhan posko | Melihat berkas kab lain |
| Staf BNPB Pusdalops | Baca kebutuhan, distribusi, riwayat penempatan (data pribadi tersamar, Tampilkan tercatat) | Mengubah isian atau mencatat distribusi |
| Akun lembaga kab dan provinsi | Sesuai Q15 induk: kab melihat berkasnya dengan pribadi tersamar; provinsi rekap saja | Mengubah isian |
| Warga, pemegang kartu, orang tanpa sesi | Tidak ada. Memindai QR hanya menghasilkan satu kalimat tetap | Melihat data apa pun |

## Fitur

| No | Fitur | Keputusan |
| --- | --- | --- |
| F-1 | Terbit kartu per keluarga dari objek jiwa kepala keluarga yang sudah ada; lembar cetak (QR, kode, nomor urut, nama posko) dan tampilan di HP | D2, D3, D4 |
| F-2 | Cabut dan terbit ulang kartu hilang | D13 |
| F-3 | Pindai kartu (kamera atau ketik kode): tampil keluarga, anggota, posko kini, bantuan terakhir | D3, Q12 |
| F-4 | Pindah posko satu keluarga atau sebagian anggota, di dalam satu berkas | D9 |
| F-5 | Riwayat penempatan per orang (posko, masuk, keluar), terbaca staf berhak | D1 |
| F-6 | Isian sarana posko: luas hunian, jumlah jamban, sumber air, mode pangan, tempat cuci, tempat sampah | D5, D6 |
| F-7 | Kebutuhan harian per posko dari jiwa aktif: hunian, pangan, air, sanitasi, sabun, popok, selimut bayi; rincian jumlah kelompok rentan | D5 |
| F-8 | Selisih kebutuhan lawan tersedia, "belum didata" bila tersedia kosong | D6 |
| F-9 | Catat distribusi: butir, jumlah, satuan, pemberi, penerima keluarga atau posko, tanggal | D7 |
| F-10 | Peringatan penerimaan ganda butir sama hari yang sama, tanpa menolak | Q9 |
| F-11 | Batalkan catatan distribusi dengan alasan | D7 |
| F-12 | Rekap distribusi per posko per butir, masuk meja `pengungsi` dan versi beku penutupan, tanpa penerima | D14 |
| F-13 | Luring: pindai, distribusi, pindah antre dan terkirim saat ada sinyal | D12 |
| F-14 | Tab Posko dan tab Kartu di `/lapor/data/`; rincian staf di `/lapor/meja` | D15 |
| F-15 | Perintah WA tanpa AI: `kartu <kode>`, `pindah <kode> <TP>`, `bagi <kode> <butir> <jumlah>` | D24 induk |

## Larangan

- Tidak ada nama, NIK, HP, umur, atau posko di QR, URL kartu, atau halaman tanpa sesi (D3).
- Tidak ada pencocokan orang dari nama, termasuk saat pindah atau terbit ulang kartu (K8, keterpaduan K6).
- Tidak ada pindah antarkab (D10, Q8).
- Tidak ada tulis ke stok LogPal (D8).
- Tidak ada angka standar tanpa sumber yang dikutip; butir tanpa angka "angka standar belum ada" (D5).
- Kosong tidak pernah jadi nol; mesin tidak pernah menulis "terpenuhi" atau "aman" (D6).
- Tidak ada versi publik dan tidak ada pencarian orang (D16).
- Tidak ada pemindaian wajah dan tidak ada vektor wajah (Q12).

## Di luar lingkup

Penyaluran bantuan tunai, verifikasi penerima bantuan stimulan rumah, integrasi Dukcapil, pencarian orang hilang (`orang-hilang-publik`), stok gudang (LogPal), tawaran bantuan organisasi (`tiga-w`), dan kamp resmi lintas kabupaten.
