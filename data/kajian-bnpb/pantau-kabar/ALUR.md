# ALUR: Pantau Kabar ujung ke ujung

Angka dan nama berkas mengikuti KEPUTUSAN-PANTAU-KABAR.md. Angka yang belum diukur ditandai perkiraan. Rumus ada di ALGORITMA.md.

## 1. Satu siklus 15 menit (TikTok 30 menit)

Penarik per sumber dijadwalkan launchd di Mac mini, terpisah, dengan kunci berkas supaya dua putaran sumber yang sama tidak tumpang tindih (D2). Urutan satu putaran:

1. **Tarik.** Penarik sumber meminta kabar sesudah waktu tarik terakhir sumber itu. Hasil mentah masuk tabel `kabar`; satu baris `status_sumber` ditulis (berhasil atau gagal, jumlah, galat singkat).
2. **Seragamkan.** Semua kabar diubah ke bentuk kabar seragam (ALGORITMA 1); nama akun diganti `akun_sidik` saat itu juga.
3. **Saring.** Buang dobel, kabar tanpa kata bencana atau dengan kata pengecualian, dan kabar lebih tua dari 48 jam; tentukan wilayah (ALGORITMA 2). Sekitar 20.000 kabar mentah per hari diperkirakan menjadi sekitar 3.000 (perkiraan).
4. **Golongkan.** Kabar yang lolos dikirim 20 per permintaan ke model utama; turun lapis bila gagal (ALUR 4.1). Kolom `model` mencatat penggolong.
5. **Kelompokkan.** Kabar bergabung ke sinyal berdasarkan jenis bencana dan kabupaten dalam jendela 3 jam; sumber berdiri sendiri dihitung ulang (ALGORITMA 4, 5).
6. **Tentukan status.** Terapkan ambang (ALGORITMA 6) dan data alam (ALGORITMA 12).
7. **Cocokkan.** Sinyal yang masuk "perlu dicek segera" atau "pantau" dicocokkan ke Buku Besar Kejadian lewat `scripts/siklus/pasang.py` (ALGORITMA 7): satu kandidat menjadi pendukung, nol menjadi kandidat kejadian baru, lebih dari satu masuk antrean tanpa ditebak.
8. **Ringkas.** Kalimat baku disusun program dari angka sinyal; model hanya meringkas kandidat kejadian baru (D6).
9. **Kirim.** Sinyal, ringkasan status sumber, dan tanda hidup dikirim ke Worker lewat `POST /api/pmk/ingest` (token mesin). Teks kabar per butir tidak dikirim ke D1.
10. **Notifikasi.** Bila aturan terpenuhi (ALGORITMA 8), satu baris masuk antrean bot WA dan dicatat di `pmk_notif`.
11. **Tanda hidup.** Putaran selesai: `pmk/hidup.json` ditimpa (waktu putaran selesai, jumlah sumber berhasil).
12. **Salinan jam.** Sekali tiap jam, kabar bersih jam itu (tanpa nama akun dan tanpa `akun_sidik`) disalin ke R2 privat `pmk/kabar/<tanggal>/<jam>.json` lewat rute terpisah `POST /api/pmk/arsip` (token mesin); rute yang sama menulis `pmk/sinyal/<id>.json`.

Jeda dari kabar terbit sampai layar piket diperkirakan 15 sampai 30 menit untuk berita, GDELT, Instagram, dan Threads; 30 sampai 45 menit untuk TikTok; 15 menit sampai 2 jam untuk halaman Facebook; 45 sampai 90 menit untuk berita lewat cadangan GitHub Actions. Semua perkiraan rancangan, belum diukur.

## 2. Piket memeriksa sinyal sampai konfirmasi BPBD

```
sinyal baru (pantau / perlu dicek segera)
   |
   v
dashboard: antrean periksa  (kandidat kejadian baru di atas)
   |
   v
piket membuka rincian: ringkasan, kabar asli (tautan), peta, data alam
   |
   +-- masuk akal --> piket menekan Hubungi BPBD (membuka kontak BPBD kab terkait,
   |                  tidak menulis keputusan) dan menghubungi BPBD setempat --> keputusan BENAR
   |                      |
   |                      +-- BPBD atau sumber resmi mengonfirmasi --> TERKONFIRMASI
   |                              (piket mencatat kejadian di Buku Besar lewat jalur yang sudah ada)
   |                      +-- BPBD membantah --> piket menambah keputusan SALAH
   +-- keliru --------> keputusan SALAH
   +-- sama dengan sinyal lain --> keputusan GANDA
```

Aturan alur:

1. Tidak ada kabar yang langsung menjadi kejadian resmi. Kejadian baru hanya dicatat sesudah BPBD atau sumber resmi lain mengonfirmasi (D8).
2. Tiap keputusan menambah satu baris `pmk_keputusan` (sinyal, keputusan, catatan, staf, waktu). Baris tidak pernah diubah atau dihapus. Mengoreksi keputusan berarti menambah baris baru; status sinyal mengikuti baris terakhir.
3. "Terkonfirmasi" tidak ditulis mesin. Piket menandainya sesudah kejadian tercatat di Buku Besar; modul ini tidak membuat kejadian itu.
4. Pesan notifikasi yang belum diputuskan dalam 30 menit diingatkan sekali ke piket yang sama.
5. Sinyal "pendukung" cukup dibaca sebagai kabar tambahan pada kejadian yang sudah ada; piket tidak wajib memutuskan.
6. Sinyal berstatus salah atau ganda menjadi bahan perbaikan ambang dan daftar tagar (ALGORITMA 14).

## 3. Alur notifikasi

```
sinyal berpindah ke "perlu dicek segera"
   |
   +-- cocok dengan kejadian di Buku Besar? 
   |        ya  --> tidak ada notifikasi baru; tampil sebagai pendukung
   |                (kecuali ada kabar korban jiwa atau pengungsian yang belum tercatat
   |                 dan belum ada notifikasi untuk kejadian itu dalam 6 jam --> notifikasi "pembaruan")
   |        tidak --> kandidat kejadian baru
   |
   +-- sudah pernah dikirim untuk sinyal ini?  ya --> tidak dikirim lagi
   |
   +-- sudah 10 notifikasi dalam jam ini?      ya --> digabung jadi satu pesan ringkasan
   |
   +-- ada penerima piket (Q1)?                tidak --> tampil di dashboard sebagai "akan dikirim", tidak ke WA
   |
   v
baris masuk antrean bot WA (wa_antre), id baris dicatat di pmk_notif
   |
   v
30 menit tanpa keputusan --> pengingat sekali
```

Isi pesan: jenis bencana, kabupaten, jumlah sumber berdiri sendiri, waktu kabar pertama, ada tidaknya data alam yang cocok, tautan ke rincian sinyal. Tanpa nama akun dan tanpa isi kabar asli (D11).

## 4. Alur kegagalan

### 4.1 Model gagal atau saldo habis

| Keadaan | Yang terjadi | Tampilan |
| --- | --- | --- |
| Model utama lambat, galat HTTP, JSON tidak sah dua kali, atau saldo habis | Kabar dialihkan ke model kedua (pembuat lain, lewat OpenRouter) | Rapor sumber: persen kabar digolongkan model kedua naik |
| Model kedua ikut gagal | Model lokal sekitar 8 miliar parameter di Mac mini | Banner peringatan kesehatan |
| Model lokal tidak dapat berjalan (Mac mini sedang membuat laporan harian) | Penyaring kata saja; kabar tampil dengan golongan kasar dan tanda "belum digolongkan model" | Tanda per kabar; digolongkan ulang saat model kembali |
| Saldo OpenRouter habis | Pindah ke model lokal; tidak pernah pindah otomatis ke layanan berbayar lain | Pemakaian saldo di rapor (F-18) |
| Belum ada akun OpenRouter (Q2 terbuka) | Mulai dari model lokal, lalu penyaring kata | Rapor sumber: "model utama belum tersambung" |

Kabar tidak pernah dibuang karena model gagal. Paling buruk, piket melihat kabar dengan golongan kasar.

### 4.2 Mac mini mati atau internet kantor putus

1. Penarik media sosial, pengolah, dan notifikasi berhenti; sinyal baru dari sumber itu tidak ada.
2. GitHub Actions menarik berita tiap jam (gratis untuk repo publik), menyaring dengan penyaring kata, mengelompokkan, dan membentuk sinyal sederhana tanpa model bahasa; jadwal GitHub dapat tertunda sekitar 35 menit median dan sekitar 59 menit persentil 90 (pengamatan sistem, Okt 2026). Sinyal dari cadangan ditandai "berita saja, tanpa model" supaya piket tahu Instagram, Threads, Facebook, dan TikTok belum terbaca.
3. Tanda hidup basi lebih dari 30 menit membuat pemeriksa gagal; GitHub mengirim surel ke pemilik repo; dashboard menampilkan banner yang sama.
4. Sesudah Mac mini menyala, penarik melanjutkan dari waktu tarik terakhir dan menggolongkan ulang kabar yang belum digolongkan model. Kabar yang terbit saat mati dan sudah hilang dari umpan sumber tidak dapat dikejar; ini dicatat di rapor sebagai jeda cakupan, bukan nol kabar.
5. Bila Mac mini rusak atau hilang: arsip kabar mentah ikut hilang; kabar bersih tersisa sebagai salinan jam di R2 privat (30 hari); sinyal dan keputusan piket sudah di D1. UPS tidak diadakan (Q5).

### 4.3 Tanda hidup basi dan pemeriksa

Pemeriksa terjadwal di GitHub Actions membaca tanda hidup dan gagal bila lebih tua dari 30 menit. Tanda hidup disimpan di R2 privat, sedangkan naskah tidak menyebut rute baca untuknya. **[BAWAAN SEMENTARA]** rute baca tanda hidup berkunci baca terpisah dari kunci ingest (pemeriksa tidak membawa kunci tulis); keputusan akhir di tiket KB-05.

### 4.4 Izin Meta belum turun

Penarik Instagram, Threads, dan Facebook tidak berjalan. Rapor sumber menulis "menunggu izin" atau "belum tersambung", bukan 0 kabar. Sinyal tetap lahir dari berita dan TikTok. Ambang "tiga sumber berdiri sendiri" lebih sulit terpenuhi tanpa sumber media sosial; efeknya dicatat di rapor, bukan disembunyikan.

### 4.5 Halaman tagar TikTok meminta login atau 0 butir

Tarikan tagar itu dicatat gagal dan dilewati. Tidak ada upaya mengakali login atau verifikasi, tidak ada akun samaran. Bila tagar yang sama gagal berturut-turut, rapor sumber menampilkan jumlah kegagalan.

### 4.6 Worker atau rute ingest tidak menjawab [BAWAAN SEMENTARA, usulan paket]

Mac mini menyimpan sinyal yang belum terkirim dalam antrean lokal dan mengirim ulang pada putaran berikutnya; tanda hidup tidak ditulis selama ingest gagal, sehingga pemeriksa tetap memberi tanda. Notifikasi tidak dikirim dari Mac mini tanpa baris `pmk_notif` yang tercatat (jaminan sekali per kejadian).

### 4.7 Batas laju atau kuota platform tercapai

Instagram: tagar baru ditolak sampai jatah 7 hari pulih; tagar yang sudah terpakai tetap boleh. Threads: berhenti sampai kuota pulih. Facebook: halaman dilewati dan dicatat. Semua dicatat per sumber di `status_sumber`; tidak ada percobaan ulang beruntun yang menekan platform.

## 5. Pemilihan model lewat uji balik

1. Prasyarat: akun OpenRouter dan saldo terpisah sebesar biaya uji (Q2), arsip berita, logbook Pusdalops, dan kriteria yang sudah dikunci (ALGORITMA 13).
2. Lima kandidat dijalankan dengan susunan permintaan yang sama pada contoh arsip (perkiraan 50.000 kabar): Qwen3.7 Flash, gpt-oss-120b, Gemma 4 26B, DeepSeek V4.1 Flash, GLM-5.3 Flash. Biaya sekali sekitar Rp178.000 untuk lima model.
3. Hasil dihitung: kejadian logbook yang tertangkap, sinyal yang bukan kejadian, jam lebih awal, kegagalan JSON, biaya per 1.000 kabar.
4. Model dengan hasil terbaik menjadi model utama; model terbaik kedua dari pembuat berbeda menjadi model kedua. Mengganti model cukup mengganti satu nama di pengaturan.
5. Hasil uji ditulis di dokumen hasil terpisah (bukan di paket ini) dan dikaitkan ke keputusan pemilik.
6. Diulang tiap tiga bulan karena harga dan model berganti cepat. Sebelum uji pertama selesai, pilihan model hanya bawaan sementara dan semua keluaran penggolongan berstatus hipotesis.

## 6. Alur daftar tagar, kueri, dan halaman Facebook

1. Staf Pusdatinkom menyusun atau mengubah berkas daftar (tagar umum per jenis bencana, kueri wilayah aktif, halaman Facebook media lokal dan info daerah per kabupaten); daftar awal halaman disusun Tim Sus IT dan ditinjau Pusdalops (Q8).
2. Penarik membaca daftar tiap siklus; daftar tidak ditulis tetap di kode.
3. Halaman tidak aktif dibuang tiap bulan.
4. Perubahan daftar tidak mengubah sinyal yang sudah ada.
