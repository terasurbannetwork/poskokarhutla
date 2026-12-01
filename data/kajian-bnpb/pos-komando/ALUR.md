# ALUR: Pos Komando Digital

Urutan mengikuti siklus perencanaan komando (RISET 3), dengan istilah SKPDB.

## 1. Buka pos

1. Staf Pusdalops atau Koordalops membuka halaman kejadian `/siklus/kejadian/<KJ>`. Kartu "Pos komando" menawarkan Buka pos bila fase kejadian terverifikasi, tanggap, atau transisi. Sistem tidak membuka pos sendiri.
2. Isi tingkat (pusat, provinsi, kab/kota, lapangan), wilayah, dan nama pos. Pos tercatat di `po_posko`.
3. Papan pos terbuka dengan jabatan kosong bertanda "belum diisi".

## 2. Isi struktur

1. Pilih jabatan dari katalog, pilih orang dari register `orang` atau ketik unit (Q9). Simpan menambah baris `po_penugasan`.
2. Serah terima: pilih jabatan yang sama lagi dengan orang baru; baris lama tetap, yang terbaru berlaku. Riwayat serah terima tampil di kartu.
3. ROP pertama tidak bisa disahkan sebelum jabatan komandan terisi.

## 3. Periode dan rencana

1. Buat periode pertama (mulai 07.00 WIB, 24 jam, Q6). Periode berikutnya diusulkan satu klik; tidak dibuat otomatis.
2. Staf mengisi ROP: sasaran, strategi, keselamatan, sumber daya, lalu menambah tugas per seksi (langkah 5). Sitrep beku periode itu ditautkan bila ada.
3. Rapat perencanaan membahas ROP (langkah 4). Koordalops atau Super Admin mengesahkan: ROP dibekukan versi n, disegel, bisa dicetak.
4. Perubahan sesudah disahkan = versi baru; versi lama tidak pernah ditimpa.
5. Periode ditutup saat akhir tiba atau ditutup manual; tugas terbuka muncul di periode berikutnya sebagai tautan.

## 4. Rapat dan notulen

1. Buat rapat: jenis (pengarahan, koordinasi, perencanaan, evaluasi, lain), jadwal, tempat (teks), peserta (orang atau unit).
2. Saat rapat berjalan, notulis menambah butir: bahasan, keputusan, tugas. Butir tugas langsung membuat tugas di langkah 5.
3. Salah catat: tambah butir koreksi yang menunjuk butir lama; yang lama tidak diubah.
4. Rapat ditandai selesai, peserta hadir diisi, notulen dibekukan versi 1. Rapat terjadwal tanpa notulen lebih dari 24 jam sesudah jadwal tampil "notulen belum".

## 5. Tugas per seksi

1. Tugas dibuat dari ROP atau butir notulen: seksi (jabatan), judul, tenggat, penanggung (orang atau unit).
2. Status Belum, Dikerjakan, Selesai diubah staf; tiap ubah menambah riwayat di `dl_tindak_log`. Selesai meminta catatan penutup 20 sampai 300 karakter.
3. Lewat tenggat ditandai otomatis di papan (dihitung, bukan status).
4. Pengingat WA: bila penanggung berupa orang dengan persetujuan WA, antrean pesan dibuat H-1 dan sesudah lewat (Q7). Pesan berisi judul tugas dan tenggat, tanpa nama orang lain, tanpa angka korban.

## 6. Tutup pos

Pos ditutup staf Koordalops atau Super Admin; syaratnya tidak ada tugas terbuka tanpa catatan penutup atau staf menegaskan tutup paksa dengan catatan. Pos tertutup tetap bisa dibaca dan dicetak. Kaji ulang membaca hasilnya.

## Keadaan salah

| Keadaan | Perilaku |
| --- | --- |
| Tabel belum dimigrasi | rute menjawab 503 berpesan migrasi; layar tampil tanpa kartu |
| Periode tumpang tindih | 409, tidak disimpan |
| Dua pembekuan bersamaan | yang kedua 409 (`etagDoesNotMatch`) |
| Kejadian digabung atau dibatalkan | pos tetap terbaca; tidak bisa menulis baru; tombol disembunyikan |
| Teks memuat nomor telepon atau surel | 400, tidak disimpan |
| Tugas untuk orang tanpa persetujuan WA | tugas dibuat, pengingat tidak dikirim, papan menandai "tanpa pengingat" |
