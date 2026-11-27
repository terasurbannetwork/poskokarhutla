# PRD: Pantau Kabar, pemantauan kabar kebencanaan dari media sosial dan portal berita

## Tujuan

Piket Pusdalops mengetahui kejadian bencana yang belum dilaporkan BPBD dari kabar publik (portal berita, Instagram, Threads, Facebook halaman media lokal, TikTok) paling lambat sekitar 15 sampai 30 menit sesudah kabar terbit (perkiraan rancangan, belum diukur), lengkap dengan bukti yang bisa dibuka dan keputusan yang tersimpan. Mesin hanya memberi sinyal; manusia memutuskan (K6, D8). Seluruh pekerjaan berat berjalan di Mac mini kantor, dengan biaya rutin sekitar Rp113.000 per bulan untuk model bahasa (K2).

## Pengguna dan hak

| Pengguna | Yang dapat dilakukan | Hak di Worker |
| --- | --- | --- |
| Piket Pusdalops | Membaca dashboard, kabar asli, memutuskan benar, salah, atau ganda, menerima notifikasi WA | Sesi staf; tulis keputusan hanya peran `pusdalops` (D10) |
| Koordalops dan pimpinan | Membaca dashboard dan rapor | `koordalops`, `pimpinan` (`PERAN_DALOPS`, `src/gerbang_halaman.js:11`), baca saja |
| Staf Pusdatinkom | Semua hak baca, ditambah mengelola daftar tagar, kueri, dan halaman Facebook; melihat rapor sumber dan pemakaian saldo | **Belum dipetakan ke peran Worker.** [BAWAAN SEMENTARA] daftar dikelola lewat berkas `scripts/pantau_kabar/daftar/*.json` di repo (tanpa data pribadi) yang diubah staf Pusdatinkom lewat commit, bukan lewat layar; layar hanya menampilkannya |
| Admin sistem | Kunci akses, saldo dan batas belanja, jadwal penarik, pemeriksa tanda hidup | Di luar layar; dikerjakan di Mac mini dan konsol penyedia |
| Warga dan publik | Tidak ada akses | Tidak ada halaman publik dan tidak ada data kabar di `public/` |

Halaman di `/bnpb/pantau-kabar`, khusus staf (K1). Menu bukan penjaga hak; hak ditegakkan di Worker (D10).

## Fitur

| ID | Fitur | Terima bila | Dasar |
| --- | --- | --- | --- |
| F-1 | Penarik berita: RSS portal, Google News RSS, GDELT, untuk semua jenis bencana di registri | tiap siklus 15 menit menulis satu baris `status_sumber` per sumber (berhasil atau gagal, jumlah, galat singkat); kueri per jenis dan per kabupaten aktif | D1, D2, D3 |
| F-2 | Penarik TikTok: halaman tagar publik tanpa login, 30 menit | login, captcha, atau 0 butir dicatat gagal dan dilewati; nama akun tidak pernah keluar dari proses penarik (diganti `akun_sidik`) | D1, D2, D3 |
| F-3 | Penarik Instagram (pencarian tagar) dan Threads (kata kunci) lewat API resmi | tidak berjalan sebelum Q2 dijawab; rapor sumber menulis "belum tersambung"; jatah 30 tagar unik per 7 hari tercatat dan tidak terlampaui | D1, Q2 |
| F-4 | Penarik halaman Facebook terpilih (Page Public Content Access) | hanya halaman dalam daftar; selang bertingkat; belum izin = "menunggu izin"; halaman BPBD dan pemerintah daerah tidak masuk daftar | D1, K4, Q2, Q8 |
| F-5 | Saringan dan penyimpanan kabar bersih | dobel, kata bencana, pengecualian, wilayah, umur 48 jam (ALGORITMA 2); basis data berkas di Mac mini 30 hari; salinan jam ke R2 privat tanpa nama akun dan tanpa `akun_sidik`; tidak ada kabar per butir di D1, repo, atau `public/` | D4, K5, D9 |
| F-6 | Penggolongan kabar oleh model bahasa, 20 kabar per permintaan, keluaran JSON terstruktur | tiap kabar punya tepat satu objek keluaran; bidang yang tidak ada di teks tetap kosong, bukan nol; kolom `model` mencatat penggolong yang dipakai | D4, D5 |
| F-7 | Lapis cadangan penggolongan: model utama, model kedua, model lokal, penyaring kata | kabar tidak pernah dibuang karena model gagal; kabar tanpa model tampil dengan tanda "belum digolongkan model" lalu digolongkan ulang | D5 |
| F-8 | Sinyal: kabar dengan jenis bencana dan kabupaten sama dalam jendela 3 jam, dengan hitungan sumber berdiri sendiri | satu baris `pmk_sinyal` per sinyal; kabar ulang dihitung satu sumber bersama kabar asli | D7 |
| F-9 | Status sinyal: pantau, pendukung, perlu dicek segera, benar, salah, ganda, terkonfirmasi | peralihan hanya lewat aturan ALGORITMA 6; ambang berpil hipotesis sampai uji balik | D7, Q4 |
| F-10 | Pencocokan sinyal ke Buku Besar Kejadian lewat `scripts/siklus/pasang.py` | sinyal cocok menjadi pendukung; tidak cocok menjadi kandidat; lebih dari satu kandidat ke antrean tanpa ditebak; modul tidak membuat, menggabung, mengubah fase, atau menutup kejadian | D8 |
| F-11 | Dashboard `/bnpb/pantau-kabar` dengan pemilih (jenis bencana, status, rentang waktu) dan bagian: angka ringkas, peta sinyal, antrean periksa, rincian sinyal, rapor sumber, peringatan kesehatan | tiap bagian punya keadaan kosong ("belum ada sinyal", "belum tersambung"), tidak pernah angka 0 untuk data yang tidak ditarik | K7, D13, D14 |
| F-12 | Keputusan piket: benar, salah, ganda, dengan catatan | tersimpan hanya menambah di `pmk_keputusan`; tidak ada ubah atau hapus; sinyal berstatus benar tidak otomatis menjadi kejadian | D8, D9, D10 |
| F-13 | Notifikasi WhatsApp lewat antrean bot yang ada | hanya kandidat kejadian baru, ditambah pengecualian korban jiwa atau pengungsian baru (paling banyak sekali per 6 jam per kejadian); paling banyak 10 per jam, sisanya digabung; pengingat sekali sesudah 30 menit; isi tanpa nama akun dan tanpa isi kabar asli | K7, D11, Q1 |
| F-14 | Tanda hidup, pemeriksa, dan cadangan berita | Mac mini menulis tanda hidup tiap putaran; GitHub Actions gagal bila lebih tua dari 30 menit; berita tetap ditarik tiap jam saat Mac mini mati dan sinyalnya berlabel "berita saja" | D2 |
| F-15 | Rapor sumber | per sumber: status (berhasil, gagal, menunggu izin, belum tersambung), waktu tanda terakhir, jumlah 24 jam, persen sinyal benar dengan jumlah keputusan | K6 |
| F-16 | Rapor ketepatan dari keputusan piket | persen benar per sumber, per jenis bencana, per model; tanpa pelabelan data uji | K6 |
| F-17 | Uji balik pemilihan model bahasa | lima kandidat dijalankan dengan susunan permintaan sama pada contoh arsip, dibandingkan dengan logbook Pusdalops; kriteria dikunci sebelum dijalankan (ALGORITMA 13); diulang tiap tiga bulan | D5 |
| F-18 | Pemakaian saldo OpenRouter dan batas belanja tampil untuk staf Pusdatinkom | perkiraan pemakaian bulan berjalan; saldo habis berarti pindah ke model lokal, tidak pernah ke layanan berbayar lain | K2 |
| F-19 | Pemasok pita Media sosial di Alun-alun `/lapor` | hanya jumlah unggahan per kejadian dan tautan, tanpa nama akun; dikerjakan di tiket KA-08 paket `kabar-alun`, bukan di sini | D15 |
| F-20 | Prototipe dashboard dengan data contoh (dibuat sebelum rute Worker) | label "Pratinjau, data contoh" selalu tampil; tidak memanggil API; nama kabupaten dan kejadian rekaan tanpa nama orang atau akun; ditahan dari terbit lewat `public/.assetsignore`; desain mengikuti `/bnpb`, `/bnpb/dalops`, `/bnpb/data-bencana` | K8, D13 |

## Larangan

- Tidak membuat, menggabung, mengubah fase, atau menutup kejadian di Buku Besar Kejadian; kejadian baru hanya dicatat sesudah konfirmasi resmi lewat jalur Buku Besar yang ada (D8).
- Tidak ada buku kejadian kedua dan tidak ada pencocok kedua; pencocok tetap `scripts/siklus/pasang.py`.
- Tidak menulis kata yang menyatakan keadaan terkendali, sudah selesai, atau tanpa bahaya atas dasar kabar (D12).
- Jumlah kabar tidak dipakai menentukan prioritas bantuan, dan tidak adanya kabar bukan tidak adanya kejadian (D12, naskah-mm 4.5).
- Tidak memantau grup Facebook, grup tertutup, akun privat, pesan pribadi, atau apa pun yang memerlukan login (D1).
- Tidak memantau halaman BPBD dan pemerintah daerah di Facebook (K4).
- X tidak dipantau dan tidak ada tabel, penarik, atau tagihan khusus X (K3).
- Tidak memakai penarik pihak ketiga, akun samaran, penarik berlogin, atau upaya mengakali verifikasi (K2, D1).
- Tidak menyimpan nama akun; hanya `akun_sidik` di Mac mini. Nama akun, foto akun, dan isi kabar asli tidak masuk notifikasi, ringkasan R2, D1, `public/`, atau repo.
- Kabar per butir tidak masuk D1 (K5) dan tidak masuk `public/` atau repo.
- Kosong bukan nol: sumber yang gagal atau belum tersambung tidak pernah tampil 0 (D12).
- Tidak ada verifikator tambahan dan tidak ada pelabelan data uji terpisah (K6).
- Tidak ada analisis sentimen atau opini publik terhadap lembaga.
- Tidak ada halaman publik, notifikasi ke BPBD, ke pimpinan, atau ke publik dari sinyal yang belum diperiksa piket.
- Kabar ke model bahasa tanpa nama akun dan tanpa tautan; penyedia dibatasi pada yang tidak memakai data untuk pelatihan (D5).
- Pencocok kabar ke kejadian pada paket `cek-kabar` (`dalops_kabar.py`) tidak diubah.

## Ukuran keberhasilan

Dihitung dari data yang sudah tersimpan tanpa kerja tambahan (K6). Target angka belum ditetapkan pemilik; sampai minggu keempat ukuran hanya dibaca, tidak dinilai lulus atau gagal.

| Ukuran | Cara menghitung | Sumber data |
| --- | --- | --- |
| Persen sinyal benar | benar dibagi semua keputusan (benar, salah, ganda), per sumber, per jenis bencana, per model; selalu bersama jumlah keputusan | `pmk_keputusan`, `pmk_sinyal` |
| Kejadian tertangkap | kejadian di logbook Pusdalops yang muncul sebagai sinyal (uji balik pada berita arsip) | arsip berita, logbook |
| Jam lebih awal | selisih waktu kabar pertama dan waktu kejadian masuk logbook | `pmk_sinyal`, logbook |
| Jeda sampai diperiksa | selisih waktu notifikasi dan keputusan piket | `pmk_notif`, `pmk_keputusan` |
| Beban notifikasi | jumlah notifikasi per hari | `pmk_notif` |
| Kesehatan sumber | persen siklus berhasil per sumber; jumlah kali tanda hidup melewati 30 menit | `pmk_sumber`, `pmk/hidup.json` |
| Pemakaian lapis cadangan | persen kabar yang digolongkan model kedua, model lokal, atau penyaring kata saja | kolom `model` di `kabar`, diringkas ke `pmk_sumber` |
| Biaya | pemakaian saldo bulan berjalan lawan Rp113.000 per bulan (rancangan) | OpenRouter |

## Tahapan (urutan kerja, bukan jadwal tetap)

Naskah-mm 3.14 menyusun empat minggu; paket ini menambah urutan K8 dan K9. Ketergantungan di luar kendali BNPB: izin Meta (Q2).

1. Paket dokumen lengkap, diperiksa pemeriksa bersih (K9, AGENTS 3.7), lalu bagian "baca dulu, baru bangun" di AGENTS.md.
2. Prototipe dashboard dengan data contoh, ditinjau di `http://localhost:8800/bnpb/pantau-kabar` (K8, AGENTS 3.8).
3. Penarik berita semua jenis dan TikTok, uji balik lima model pada arsip berita.
4. Sinyal, pencocok, rute Worker dan hak, dashboard hidup, notifikasi (notifikasi menunggu Q1), lapis cadangan, tanda hidup.
5. Instagram, Threads, dan halaman Facebook sesudah Q2 dijawab dan izin Meta turun.
6. Berjalan berdampingan dengan piket; penilaian dan keputusan langkah berikutnya, termasuk apakah X diukur (Q6).

## Di luar cakupan

X (K3), halaman publik, analisis sentimen, grup Facebook, notifikasi ke BPBD atau pimpinan, penambahan UPS (Q5), pengajuan Meta Content Library (Q7).

## Pertanyaan terbuka (dari KEPUTUSAN, tidak dijawab di sini)

| No | Hal | Keadaan |
| --- | --- | --- |
| Q1 | Nomor atau grup piket penerima notifikasi WA | belum diputuskan (bawaan sementara: tidak ada penerima; notifikasi hanya tampil di dashboard sebagai "akan dikirim") |
| Q2 | Pemegang akun lembaga: Instagram Business, aplikasi Meta, OpenRouter | belum diputuskan (bawaan sementara: belum diajukan; penarik Meta dan model OpenRouter tidak berjalan; penggolongan memakai model lokal atau penyaring kata) |
| Q3 | Lama simpan ringkasan sinyal di R2 | belum diputuskan (bawaan sementara: 90 hari, kecuali sinyal terkonfirmasi disimpan selama kejadiannya terbuka) |
| Q4 | Ambang "perlu dicek segera" sesudah uji balik | belum diputuskan (bawaan sementara: D7 sebagai hipotesis) |
| Q5 | UPS untuk Mac mini dan modem | belum diputuskan (bawaan sementara: tidak diadakan) |
| Q6 | Kapan volume X diukur | belum diputuskan (bawaan sementara: sesudah empat minggu sistem stabil) |
| Q7 | Pengajuan Meta Content Library lewat kampus mitra | belum diputuskan (bawaan sementara: tidak diajukan) |
| Q8 | Siapa menyusun daftar awal halaman Facebook | belum diputuskan (bawaan sementara: Tim Sus IT dari pencarian halaman publik, ditinjau Pusdalops) |

Konsekuensi Q2 bagi tahap awal: tanpa akun OpenRouter, penggolongan jatuh ke model lokal lalu penyaring kata (ALUR 4.1), dan uji balik lima model tidak dapat dijalankan sampai ada saldo.
