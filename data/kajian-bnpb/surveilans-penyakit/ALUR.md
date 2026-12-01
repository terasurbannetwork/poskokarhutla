# ALUR: Surveilans penyakit pascabencana

## A1. Lapor harian pos

1. Penginput (Q1) membuka kartu Surveilans di halaman kejadian, pilih "Lapor kasus".
2. Pilih pos (daftar titik pengungsian terbuka di kab kejadian dari meja pengungsi, atau ketik nama pos) dan tanggal (bawaan hari ini, tidak boleh lewat tanggal mulai kejadian atau melebihi hari ini).
3. Isi empat penyakit x dua kelompok umur. Sel kosong tetap kosong. Tombol "Lapor nihil" mengisi semua sel dengan 0 sekaligus dan menandainya nihil.
4. Kirim. Tanpa sinyal, butir masuk antrean luring di perangkat dan terkirim otomatis saat ada sinyal; layar menunjukkan "menunggu kirim".
5. Server memeriksa hak, kab, tanggal, angka (bilangan bulat 0 sampai 9.999), lalu menambah baris baru. Jawaban memuat hitungan baris, tanpa isi sel lain.

Kegagalan: kab di luar wilayah BPBD dijawab 404 seragam; tabel belum ada dijawab 503 berpesan "belum diaktifkan", bukan 500.

## A2. Rekap faskes

Sama dengan A1 tetapi sumber `faskes` dan "pos" diganti nama faskes (teks, dibatasi 80 karakter, tanpa nomor telepon). Tidak digabung dengan A1.

## A3. Koreksi

Penginput membuka laci pos, memilih hari, mengubah angka. Server menambah baris baru bertanda menggantikan baris lama. Riwayat tampil sebagai daftar perubahan berwaktu dan peran penginput (tanpa identitas bagi Pimpinan dan BPBD, pola `src/lifeline.js` `tanpaOleh`).

## A4. Baca sinyal

1. Staf membuka halaman kejadian. Kartu memuat kisi kab x empat penyakit per sumber.
2. Tiap sel menampilkan: angka tiga hari terakhir, cakupan (pos lapor dari pos terbuka), label sinyal dengan huruf (bukan hanya warna), dan pil hipotesis bila belum lolos gerbang.
3. Sel yang datanya belum cukup tampil abu dengan alasan ("baru 3 hari data", "cakupan 30 persen").
4. Klik sel membuka laci seketika (INP: isi berat dimuat sesudahnya): deret harian, pos yang belum melapor, laju per 1.000 jiwa, riwayat koreksi.

## A5. Tautan Lifeline faskes

Di laci kab, baris "Faskes di kab ini" menampilkan warna status resmi Lifeline untuk layanan faskes (atau "belum diketahui") dan usulan mesin, ditambah tombol "Buka status faskes" yang membuka laci sel Lifeline kab itu. Tidak ada tulisan balik. Bila kab punya sinyal "meningkat" dan status faskes kuning atau merah, laci menulis fakta berdampingan tersebut tanpa menyimpulkan.

## A6. Teruskan ke dinas kesehatan

Staf menghubungi dinas kesehatan di luar sistem (telepon, surat). Di laci kab, tombol "Catat sudah diteruskan" meminta tanggal dan catatan 20 sampai 300 karakter tanpa nomor telepon. Sistem hanya menyimpan catatan itu; tidak mengirim apa pun. Catatan tampil di laci dan di riwayat.

## A7. Kejadian ditutup atau jendela habis

Setelah jendela pantau (Q4) lewat atau kejadian ditutup, formulir menolak tanggal baru; staf boleh memperpanjang jendela dengan catatan. Data lama tetap terbaca.

## A8. Berhenti dan bertanya

Penginput tidak yakin dengan kode penyakit: layar menampilkan definisi singkat per penyakit (GLOSARIUM) dan tidak menebak. Penyakit di luar empat tidak bisa diketik; permintaan penambahan jalur Q5.
