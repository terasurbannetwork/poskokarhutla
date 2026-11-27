# ALGORITMA: Pantau Kabar

Fungsi murni diuji tanpa jaringan (`--cek`, pola repo). Angka bertanda **[BAWAAN SEMENTARA]** atau "hipotesis" belum diputuskan pemilik atau belum diuji balik. Angka yang diambil dari naskah-mm atau naskah-blueprint-mm ditandai (naskah). Tidak ada ambang di sini yang lulus uji; semuanya hipotesis sampai ALGORITMA 13 dijalankan (D7, Q4).

## 1. Bentuk kabar seragam

Semua sumber diubah ke satu bentuk dan disimpan di tabel `kabar` basis data berkas SQLite di Mac mini.

| Kolom | Isi | Aturan |
| --- | --- | --- |
| `id` | sidik dari `sumber` dan id asli kabar | kunci duplikat; id asli tidak tersedia (RSS tanpa guid) dipakai sidik dari `tautan` |
| `sumber` | `rss`, `gnews`, `gdelt`, `threads`, `instagram`, `facebook`, `tiktok` | `x` hanya bila penarik X dipasang (K3); sampai itu tidak ada nilai `x` |
| `waktu` | waktu terbit kabar, UTC | bukan waktu tarik; bila sumber tidak memberi waktu terbit, `waktu` kosong dan kabar tidak ikut sinyal (kosong bukan waktu tarik) |
| `teks` | judul dan cuplikan, atau keterangan post | paling panjang 1.000 huruf (naskah); dipotong, bukan ditolak |
| `tautan` | alamat kabar asli | tidak dikirim ke model |
| `media` | ada tidaknya foto atau video | ya, tidak, atau kosong bila sumber tidak memberi tahu |
| `jenis_sumber` | `media_berita`, `instansi`, atau `akun_umum` | berita dan halaman media lokal Facebook = `media_berita`; akun lembaga resmi = `instansi`; sisanya `akun_umum`. Halaman BPBD dan pemerintah daerah Facebook tidak ditarik (K4), tetapi berita yang mengutipnya tetap `media_berita` |
| `akun_sidik` | sidik satu arah dari nama akun | HMAC-SHA-256 dengan garam rahasia di berkas lingkungan Mac mini, dipotong 16 heksadesimal; untuk berita = sidik domain sumber. Tidak dapat dikembalikan menjadi nama akun. Nama akun mentah dihapus dari memori penarik sebelum baris disimpan |
| `jenis_bencana` | kode dari registri bencana (`public/bencana.json`) | kosong bila belum digolongkan atau tidak relevan |
| `laporan_langsung` | ya, tidak, atau kosong | hasil penggolongan |
| `kab` | kode kabupaten hasil penentu wilayah | kunci `"<kode prov>\|<nama kab>"` seperti `Geo.pusat["kab"]` (`scripts/umum/berita.py`); kosong bila tidak terpasang |
| `model` | nama model, `lokal`, atau `penyaring_kata` | mencatat lapis yang menggolongkan kabar ini |
| `sinyal_id` | id sinyal | kosong sampai dikelompokkan |

Kabar mentah dan kabar bersih dihapus sesudah 30 hari; baris `status_sumber` dipangkas pada jangka yang sama. Tidak satu pun dari tabel ini dikirim ke D1, repo, atau `public/`.

## 2. Saringan

Urutan langkah 1 sampai 4 sebelum model (naskah Tabel 5.1); tiap langkah mencatat jumlah yang lolos dan dibuang per sumber (untuk rapor).

1. **Dobel.** Dibuang bila `id` sama, atau `kunci_judul` (`scripts/umum/berita.py:50`) sama dari sumber berbeda dalam jendela 72 jam. Yang dibuang tidak ikut hitungan sumber berdiri sendiri; kabar ulang mirip tetapi tidak identik ditangani di ALGORITMA 4.
2. **Bahasa dan teks gaul.** Mengenali Indonesia, Inggris, dan Melayu; normalisasi singkatan dan tagar dengan `praolah` (`scripts/umum/sosmed.py:78`). Bahasa di luar tiga itu dibuang dan dicatat.
3. **Kata bencana dan pengecualian.** Kabar wajib memuat kata dari leksikon sedikitnya satu jenis bencana di registri; kabar yang memuat kata pengecualian dibuang (contoh naskah: "banjir diskon", "gempa" sebagai judul lagu). Leksikon per jenis memakai leksikon `scripts/berita/<id>.py` yang sudah ada, tetapi hanya `banjir`, `karhutla`, dan `pesisir` yang ada di repo; jenis bencana lain belum punya leksikon dan dibuat sebagai bagian cakupan tiket KB-03 dan KB-06 (sampai itu selesai, kabar jenis tanpa leksikon hanya lolos lewat penggolongan model, atau tersimpan sebagai belum digolongkan jenis); imbauan pejabat yang bukan kejadian mengikuti pola `peringatan_berita.py` (`klasifikasi`, baris 289) tetapi tetap lolos ke model sebagai kabar, bukan dibuang (keputusan "peringatan atau kejadian" milik model).
4. **Wilayah.** `Geo.cari` (`scripts/umum/berita.py:188`) mencari provinsi, kabupaten, kecamatan dari teks dan tagar. **Saringan longgar (naskah 3.4):** kabar tanpa wilayah tetapi dengan kata bencana tetap lolos ke model; model mengembalikan `wilayah_teks` dan `Geo.cari` dijalankan sekali lagi pada nilai itu. Kabar yang tetap tanpa kabupaten tidak masuk sinyal (sinyal butuh kabupaten) tetapi tersimpan dan dihitung di rapor sebagai "tanpa wilayah". Efek saringan longgar pada biaya diukur pada minggu pertama (perkiraan naskah: 3.000 per hari lolos dengan saringan lebih ketat; angka ini bisa naik).
5. **Umur.** Kabar dengan `waktu` lebih tua dari 48 jam saat tarik dibuang. Kabar dari sumber yang baru tersambung tidak ditarik mundur lebih dari 48 jam.

Kabar yang dibuang tidak disimpan teksnya; hanya jumlah dan alasan per sumber per jam (supaya kejadian terlewat dapat dilacak pada uji balik tanpa menyimpan data pribadi).

## 3. Penggolongan oleh model bahasa

### 3.1 Permintaan

- Kabar dikirim berkelompok **20 per permintaan** (D4), hanya berisi: `id`, `teks`, dan nama wilayah dari penentu wilayah (bila ada). Tanpa nama akun, tanpa `akun_sidik`, tanpa tautan.
- Instruksi tetap sekitar 1.500 token, kabar sekitar 4.000 token, keluaran sekitar 1.200 token per permintaan (asumsi biaya naskah).
- Permintaan memakai keluaran JSON terstruktur; Qwen3.7 Flash dipanggil dengan mode nalar dimatikan.
- Penyedia di OpenRouter dibatasi pada yang tidak memakai data untuk pelatihan (D5).

### 3.2 Skema keluaran

Satu objek per kabar, `id` sama dengan masukan:

```json
{
  "hasil": [
    {
      "id": "a41f09",
      "relevan": true,
      "jenis_bencana": "banjir",
      "laporan_langsung": true,
      "kejadian_baru": "ya",
      "wilayah_teks": "Kabupaten Bekasi",
      "korban_disebut": false,
      "pengungsian_disebut": false,
      "kebutuhan": ["perahu"]
    }
  ]
}
```

Contoh hanya bentuk kolom, bukan data nyata.

| Kolom | Nilai sah | Dipakai untuk |
| --- | --- | --- |
| `relevan` | benar atau salah: menyangkut kejadian bencana nyata | membuang doa, iklan, kabar luar negeri, kabar lama |
| `jenis_bencana` | kode di registri atau `null` | kolom `jenis_bencana` |
| `laporan_langsung` | benar bila dari orang di lokasi; salah bila kabar ulang, doa, komentar | skor (ALGORITMA 5) dan kabar ulang |
| `kejadian_baru` | `ya`, `tidak`, `tidak_jelas` dari petunjuk waktu di teks | ringkasan dan urutan antrean |
| `wilayah_teks` | nama tempat yang disebut, atau `null` | membantu penentu wilayah |
| `korban_disebut` | benar bila menyebut korban jiwa, hilang, atau luka | pengecualian notifikasi |
| `pengungsian_disebut` | benar bila menyebut pengungsian | pengecualian notifikasi |
| `kebutuhan` | daftar kata kebutuhan yang disebut (makanan, air bersih, perahu, tenda, dan seterusnya) | rincian sinyal |

### 3.3 Pemeriksaan keluaran sebelum disimpan

| Pemeriksaan | Bila gagal |
| --- | --- |
| Tiap id masukan punya tepat satu objek keluaran | Permintaan diulang sekali; bila tetap gagal, kabar yang kurang diteruskan ke lapis berikutnya |
| `jenis_bencana` ada di registri atau `null` | Nilai dikosongkan dan kabar ditandai untuk ditinjau |
| `kejadian_baru` salah satu dari `ya`, `tidak`, `tidak_jelas` | Diganti `tidak_jelas` |
| Kolom angka atau daftar tidak diisi dari luar teks kabar | Nilai dibuang; kolom kosong tidak pernah menjadi nol |
| `korban_disebut` atau `pengungsian_disebut` benar tanpa kata terkait di teks kabar | Diganti salah dan ditandai; penyebutan korban tidak pernah diterima hanya dari model **[BAWAAN SEMENTARA, usulan paket: dicek dengan daftar kata korban dan pengungsi]** |

Ringkasan kandidat kejadian baru (sekitar 5 per hari, perkiraan) hanya merangkum kabar yang ada di sinyal itu dan tidak menambah angka dari luar. Kalimat rutin lain disusun program dari angka sinyal dengan kalimat baku (D6).

## 4. Sumber berdiri sendiri dan kabar ulang

Tujuan: satu video yang dibagikan seratus akun tetap satu sumber; tiga akun yang tidak saling menyalin adalah tiga sumber.

1. **Satuan sumber** = nilai `akun_sidik` yang berbeda dalam satu sinyal. Berita dari domain berbeda dengan judul berbeda = sumber berbeda (judul sama setelah normalisasi sudah dibuang sebagai dobel di ALGORITMA 2.1 dan tidak menambah `n_sumber`); beberapa artikel dari domain yang sama = satu sumber.
2. **Kabar ulang.** Kabar `laporan_langsung` salah yang mirip kabar lain dalam sinyal (kemiripan kata judul `jaccard` memakai fungsi `scripts/umum/berita.py:54`, ambang 0,5 mengikuti `kelompok` baris 419; **hipotesis**, diuji pada uji balik) dihitung satu sumber bersama kabar yang ditiru, yaitu sumber tertua dalam gugus kemiripan itu. Akun yang menyalin tidak menambah `n_sumber`.
3. **Kabar dari media yang mengutip akun.** Berita yang menyebut kabar media sosial dihitung sumber sendiri (domain) dan tidak menggabung dengan akun yang dikutip, karena redaksi menyunting dan menyebut lokasi; ini membuat "satu media berita" dapat berdiri bersama data alam (D7).
4. **Satu sinyal lahir dari kabar bukan kabar ulang.** Sinyal yang seluruh kabarnya `laporan_langsung` salah dan satu gugus kemiripan memiliki `n_sumber = 1`.
5. Kolom `jenis_sumber` dipakai untuk syarat "media berita atau akun instansi di antara sumbernya" (ALGORITMA 5).

Batas yang diakui: `akun_sidik` tidak mengenali satu orang dengan dua akun. Hal ini tidak dikejar; tidak ada upaya menautkan akun.

## 5. Sinyal, jendela, dan skor

### 5.1 Pengelompokan

Sinyal = kumpulan kabar dengan `jenis_bencana` dan `kab` yang sama dalam jendela 3 jam. Kunci sinyal: `jenis_bencana|kab|<waktu_awal>`.

- `waktu_awal` = `waktu` kabar paling awal dalam sinyal; `waktu_akhir` = kabar terbaru.
- Kabar baru yang `waktu`-nya kurang dari 3 jam sesudah `waktu_awal` sinyal berjalan menambah sinyal itu. Kabar sesudah jendela berakhir membuka sinyal baru, **kecuali** sinyal lama masih berstatus "perlu dicek segera" yang menunggu piket: kabar baru tetap menambah sinyal itu (naskah 6.1).
- Kabar tanpa `jenis_bencana`, tanpa `kab`, atau dengan `relevan` salah tidak membentuk atau menambah sinyal.
- Sinyal tidak digabung lintas kabupaten dan tidak digabung lintas jenis. Banjir yang meluas ke kabupaten tetangga menjadi dua sinyal; keputusan pembacaan ada di piket.

### 5.2 Hitungan

| Nilai | Cara menghitung |
| --- | --- |
| `n_sumber` | jumlah `akun_sidik` berdiri sendiri (ALGORITMA 4) |
| langsung | ada kabar `laporan_langsung` benar (foto atau video dari lokasi) |
| berwibawa | ada `jenis_sumber` = `media_berita` atau `instansi` |
| alam | data alam cocok (ALGORITMA 12) |

### 5.3 Skor

Kolom `skor` di `pmk_sinyal` hanya untuk mengurutkan antrean periksa; ia **tidak** menentukan status (status dari ALGORITMA 6) dan bukan peluang. **[BAWAAN SEMENTARA, usulan paket]** `skor` = jumlah syarat terpenuhi dari empat butir: (a) `n_sumber` >= 3, (b) langsung, (c) berwibawa, (d) alam; nilai 0 sampai 4. Urutan antrean: kandidat kejadian baru dahulu, lalu `skor` turun, lalu `waktu_akhir` terbaru. Tidak ada rumus berbobot sebelum uji balik; bobot yang diusulkan dari data keputusan piket baru dibahas sesudah ada keputusan cukup.

## 6. Status dan peralihannya

Ambang "perlu dicek segera" (D7, hipotesis): terpenuhi bila

1. `n_sumber` >= 3 (sumber berdiri sendiri), **atau**
2. sedikitnya satu sumber `media_berita` ditambah data alam yang cocok (ALGORITMA 12).

Ambang ini hanya dipakai sebagai aturan sesudah diuji balik terhadap logbook dan diperbaiki dari keputusan piket (Q4).

| Status | Syarat masuk | Berpindah ke |
| --- | --- | --- |
| Pantau | sinyal ada tetapi belum memenuhi ambang; diperbarui tiap kabar masuk | Perlu dicek segera, bila ambang terpenuhi |
| Pendukung | sinyal cocok dengan kejadian di Buku Besar (ALGORITMA 7), apa pun skornya | Tetap; dapat memicu notifikasi pembaruan korban (ALGORITMA 8) |
| Perlu dicek segera | ambang terpenuhi dan tidak cocok dengan kejadian tercatat; notifikasi dikirim | Benar, Salah, atau Ganda, hanya oleh keputusan piket |
| Benar | piket menilai sinyal masuk akal dan menghubungi BPBD | Terkonfirmasi, bila BPBD atau sumber resmi mengonfirmasi |
| Salah | piket menilai keliru | Selesai; bahan perbaikan ambang |
| Ganda | piket menilai sama dengan sinyal lain | Selesai; tidak dihitung kejadian terlewat |
| Terkonfirmasi | BPBD atau sumber resmi mengonfirmasi dan piket mencatat kejadian di Buku Besar lewat jalur yang ada | Selesai |

Aturan:

- Mesin hanya menetapkan Pantau, Pendukung, dan Perlu dicek segera. Benar, Salah, Ganda, dan Terkonfirmasi hanya dari keputusan piket.
- Sinyal yang sudah Benar, Salah, atau Ganda tidak turun kembali ke Pantau oleh kabar baru; kabar baru yang berasal dari sinyal itu ditambahkan ke rincian, dan piket dapat menambah keputusan baru.
- Status tidak pernah diterjemahkan menjadi pernyataan keadaan lapangan ("terkendali", "selesai", "tanpa bahaya").
- Sinyal berstatus Pantau yang tidak mendapat kabar baru dan `waktu_akhir`-nya lebih tua dari 48 jam dianggap kedaluwarsa dan keluar dari antrean; barisnya tetap tersimpan (umur kabar 48 jam, ALGORITMA 2). **[BAWAAN SEMENTARA, usulan paket]**.

## 7. Pencocokan ke Buku Besar Kejadian

Pencocok tetap satu: `scripts/siklus/pasang.py` (D8; AGENTS 2.15). Aturan modul ini:

1. Rekaman sinyal yang diserahkan memuat: sumber (`pmk`), kode (`id` sinyal), jenis (tuple kunci), `kab` (daftar kab4 Kemendagri terurut, mengikuti bentuk rekaman `pasang.py`), tanggal ISO (`waktu_awal`), dan tanpa nilai angka (angka dampak dari kabar tidak dikirim).
2. Hasil hitung kandidat (`bertahap`, `scripts/siklus/pasang.py:264`): **satu** kandidat berarti pendukung dan `kejadian_id` terisi; **nol** berarti kandidat kejadian baru; **lebih dari satu** berarti ambigu (jumlah kandidat disimpan di `pmk_sinyal.n_kandidat`: 0 kandidat baru, 1 pendukung, lebih dari 1 tampil "perlu dipilih piket"): sinyal tetap "perlu dicek segera", `kejadian_id` kosong, dan piket diberi tahu ada lebih dari satu kejadian cocok (tidak ditebak).
3. **Modul tidak menulis ke Buku Besar.** Pemanggilan memakai hitung kandidat saja (mode `kering`, `pasang.py:406`, atau fungsi hitung tanpa menambah rekaman); cara pastinya diputuskan di tiket KB. Bila pemanggilan tidak dapat dijamin tanpa tulis, pencocokan dikerjakan pembaca di sisi Worker atas daftar kejadian dari rute yang sudah ada dan `pasang.py` tidak dipanggil dari modul ini; hal itu dicatat sebagai selisih.
4. Karhutla: kode sumber memakai sel dan bukan `K####` (kepala `pasang.py`); sinyal karhutla dicocokkan per kabupaten, bukan per sel, karena media sosial tidak memberi titik. Pencocokan karhutla dengan kejadian yang dimulai lebih dari `JENDELA` hari sebelum sinyal mengikuti nilai `JENDELA` di `pasang.py`, bukan nilai baru.

## 8. Aturan notifikasi

| Aturan | Nilai | Dasar |
| --- | --- | --- |
| Kapan | sinyal berpindah ke "perlu dicek segera" dan tidak cocok dengan kejadian tercatat | K7 |
| Penerima | piket Pusdalops bertugas dari daftar piket yang dikelola staf; belum ada daftar sampai Q1 dijawab | Q1 |
| Sekali per kejadian | satu sinyal hanya satu notifikasi "baru"; kabar baru hanya menambah isi dashboard | K7 |
| Pengecualian | sinyal Pendukung yang `korban_disebut` atau `pengungsian_disebut` benar pada sedikitnya dua sumber berdiri sendiri [BAWAAN SEMENTARA, usulan paket: satu sumber tidak cukup] dikirim sebagai "pembaruan", paling banyak sekali per 6 jam per kejadian | K7, naskah 3.13.2 |
| Batas | paling banyak 10 notifikasi per jam; sisanya digabung jadi satu pesan ringkasan | D11 |
| Pengingat | sekali, sesudah 30 menit tanpa keputusan, ke piket yang sama | naskah 8.1 |
| Isi | jenis bencana, kabupaten, jumlah sumber berdiri sendiri, waktu kabar pertama, ada tidaknya data alam, tautan ke rincian sinyal | D11 |
| Tidak boleh ada | nama akun, isi kabar asli, tautan kabar asli | D11 |
| Pencatatan | satu baris `pmk_notif` (id sinyal, jenis `baru` atau `pembaruan_korban`, waktu, id baris antrean) sebelum baris `wa_antre` dibuat | D9 |

Urutan pengecekan: cari baris `pmk_notif` untuk sinyal (atau kejadian untuk jenis pembaruan, dalam 6 jam); bila ada, tidak kirim; hitung baris `pmk_notif` jam berjalan; bila sudah 10, masukkan ke pesan ringkasan jam itu. Bila daftar penerima kosong (Q1), baris `pmk_notif` ditulis dengan penanda "tertahan" dan dashboard menulis "akan dikirim"; tidak ada baris `wa_antre`.

Contoh isi (rekaan): "Kandidat kejadian baru: banjir, Kabupaten Bekasi, Jawa Barat. Empat sumber berdiri sendiri sejak 14.20 WIB, dua di antaranya video dari lokasi. Data alam: hujan lebat menurut BMKG. Belum ada di Buku Besar Kejadian. Periksa di dashboard: tautan rincian sinyal."

## 9. Selang penarik, termasuk Facebook bertingkat

| Sumber | Selang | Pembatas |
| --- | --- | --- |
| RSS portal, Google News RSS, GDELT, Instagram, Threads | 15 menit | satu permintaan per portal per siklus; satu kueri GDELT per jenis bencana; kuota platform |
| TikTok | 30 menit | jeda acak antar tagar dan tanpa upaya melewati verifikasi (`tiktok.mjs`) |
| Facebook, kabupaten **aktif** | 15 menit | batas laju Graph API **[BELUM TERVERIFIKASI]** |
| Facebook, kabupaten lain | 1 sampai 2 jam | sama; nilai pasti dipilih setelah batas laju diukur |
| Berita lewat GitHub Actions | 1 jam | hanya saat tanda hidup Mac mini basi |

Kabupaten **aktif** (untuk Facebook) bila salah satu: ada peringatan cuaca BMKG untuk kabupaten itu, ada sinyal berstatus Pantau atau lebih tinggi, atau ada kejadian aktif di Buku Besar (belum selesai). Status aktif dihitung ulang tiap siklus. Daftar peringatan cuaca dibaca dari berkas yang sudah ada (`cuaca_bmkg_kab10.json`, paket cek-kabar RISET 3); nama pembaca pastinya diputuskan di tiket.

Penarik menyimpan waktu tarik terakhir per sumber dan hanya meminta kabar sesudahnya. Satu penarik yang gagal tidak menghentikan penarik lain.

## 10. Lapis cadangan penggolongan

| Lapis | Dipakai bila |
| --- | --- |
| 1. Model utama (OpenRouter) | normal |
| 2. Model kedua dari pembuat berbeda (OpenRouter) | lapis 1 melewati batas waktu, galat HTTP, JSON tidak sah dua kali, atau saldo habis |
| 3. Model lokal sekitar 8 miliar parameter | lapis 2 gagal; tidak dijalankan bersamaan dengan pembuat laporan harian |
| 4. Penyaring kata saja | lapis 3 tidak dapat berjalan; kabar tampil dengan golongan kasar dan tanda "belum digolongkan model" |

Batas waktu per permintaan dan banyak percobaan sebelum turun lapis **belum ditetapkan** di naskah; **[BAWAAN SEMENTARA]** satu percobaan ulang per lapis, lalu turun. Nilai batas waktu diukur pada minggu pertama. Tiap kabar mencatat `model` yang menggolongkannya. Kabar yang digolongkan lapis 4 digolongkan ulang saat lapis lebih tinggi kembali; sinyal yang sudah terbentuk dihitung ulang dan dapat berubah status (naik atau turun) sebelum piket memutuskan. Penurunan lapis tidak pernah memicu layanan berbayar lain.

Dengan penggolongan lapis 4, hanya kata pada saringan yang menentukan jenis; sinyal dari kabar seperti itu ditandai dan tidak menjadi dasar notifikasi sampai digolongkan ulang **[BAWAAN SEMENTARA, usulan paket]**.

## 11. Daftar tagar, kueri, dan halaman

- **Instagram:** 30 tagar unik per 7 hari per akun. Jatah dibagi dua: sekitar 12 tagar tetap per jenis bencana dipakai terus, sisanya digilir untuk wilayah aktif (nama kabupaten digabung jenis bencana). Penarik mencatat jumlah tagar unik 7 hari terakhir dan berhenti menambah tagar baru bila jatah habis (naskah 3.9).
- **TikTok:** tagar umum per jenis bencana; tarikan yang meminta login dilewati.
- **Google News dan GDELT:** satu kueri per jenis bencana, ditambah kueri per kabupaten aktif dengan jumlah kueri tetap per siklus.
- **Facebook:** berkas daftar berisi id halaman, nama, kode kabupaten, dan jenis (`media_lokal` atau `info_daerah`); 2 sampai 5 halaman per kabupaten (perkiraan); dibuang yang tidak aktif tiap bulan. Halaman BPBD dan pemerintah daerah tidak masuk (K4).
- Daftar dikelola staf, bukan ditulis tetap di kode.

## 12. Data alam yang cocok

"Cocok" untuk syarat ambang berarti data alam yang sudah ada di repo untuk kabupaten dan jenis yang sama, dalam jendela waktu sinyal. Pembaca memakai pola `alam` di `scripts/data/dalops_kabar.py:113` dan peta `BERKAS` (baris 28), bukan salinan.

| Jenis | Sinyal alam | Berkas yang sudah ada |
| --- | --- | --- |
| Banjir, longsor | hujan lebat menurut BMKG di kabupaten itu; level model kita bukan pengamatan | `/banjir/data/cuaca_bmkg_kab10.json`, `/banjir/data/status.json` |
| Cuaca | peringatan BMKG kabupaten | `/banjir/data/cuaca_bmkg_kab10.json` |
| Karhutla | titik panas di kabupaten itu | `/data/peta_karhutla_kab.json` |
| Gempa | gempa BMKG di sekitar lokasi | katalog `/gempa/data/*`; **radius "sekitar" belum ditetapkan** |
| Erupsi | status MAGMA Indonesia | `/banjir/data/gunungapi_status.json` |
| Kekeringan, gelombang, kebakaran permukiman | tidak ada sinyal alam harian | alam tidak pernah "cocok"; hanya syarat 3 sumber yang berlaku |

**[BAWAAN SEMENTARA]** radius gempa: sampai ditetapkan, data alam gempa tidak dihitung cocok dan ambang gempa hanya lewat syarat tiga sumber. Data alam yang basis datanya gagal dimuat tidak dihitung cocok dan sumber alam itu ditulis "tidak terjangkau", bukan "tidak cocok". Data alam kita untuk banjir adalah prakiraan, bukan pengamatan genangan; ia tidak dipakai membenarkan kabar.

## 13. Uji balik pemilihan model

Mengikuti pola repo: kriteria dikunci tertulis sebelum model dijalankan pada data uji; hasil tidak dipakai menyetel kriteria. Aturan di bawah dikunci di dokumen hasil uji sebelum lari pertama (RENCANA-UJI paket ini).

**Data.** Contoh arsip kabar (naskah: sekitar 50.000 dari sekitar 200.000, **ukuran arsip belum diperiksa di repo**) dan logbook Pusdalops untuk periode yang sama. Hanya berita yang memiliki arsip; kabar media sosial tidak dapat diuji balik, sehingga ketepatan sumber media sosial hanya terukur dari keputusan piket (ALGORITMA 14).

**Jalur yang dibandingkan.** Lima model (Qwen3.7 Flash, gpt-oss-120b, Gemma 4 26B, DeepSeek V4.1 Flash, GLM-5.3 Flash) dengan susunan permintaan yang sama (20 kabar per permintaan, instruksi sama, keluaran JSON sama). **[BAWAAN SEMENTARA, usulan paket]** pembanding wajib: penyaring kata saja (lapis 4), supaya terlihat apa yang ditambah model.

**Metrik** (per model, per jenis bencana, seluruhnya diukur terhadap logbook):

| Metrik | Cara menghitung |
| --- | --- |
| Tertangkap | kejadian di logbook yang punya sinyal berstatus "perlu dicek segera" pada kabupaten dan jenis sama dalam jendela waktu terkunci, dibagi semua kejadian di logbook |
| Sinyal bukan kejadian | sinyal "perlu dicek segera" yang tidak cocok dengan kejadian logbook mana pun, per hari |
| Jam lebih awal | selisih waktu kabar pertama sinyal tertangkap dan waktu kejadian masuk logbook; dilaporkan median dan sebarannya |
| Kegagalan format | persen permintaan dengan JSON tidak sah atau id kurang, sebelum ulang |
| Biaya | rupiah per 1.000 kabar, dari pemakaian token nyata |
| Kecepatan | median waktu per permintaan |

Logbook memuat hanya kejadian yang masuk Pusdalops; sinyal benar tetapi tidak ada di logbook dihitung "sinyal bukan kejadian" pada uji ini (batas yang diakui, bukan kesalahan model). Karena itu "sinyal bukan kejadian" dibaca sebagai batas atas salah alarm.

**Pemilihan.** Kriteria urutan pemilihan (tertangkap, sinyal bukan kejadian, biaya) dan ambang minimal **belum diputuskan pemilik**. Bawaan: model utama = model dengan "tertangkap" tertinggi pada sinyal bukan kejadian tidak lebih buruk dari pembanding; model kedua = terbaik dari **pembuat berbeda**. Bila tidak ada model yang melampaui pembanding penyaring kata, model tidak dipakai dan dilaporkan ke pemilik. Qwen3.7 Flash dan gpt-oss-120b tidak otomatis menang karena murah.

**Setelah lulus.** Ambang D7 (tiga sumber, satu media ditambah alam) dinilai pada keluaran model terpilih dengan metrik yang sama; ambang hanya diubah lewat keputusan terdokumentasi (Q4). Uji diulang tiap tiga bulan dengan biaya sekitar Rp178.000 per putaran lima model (perkiraan naskah).

## 14. Rapor ketepatan dari keputusan piket

Dari `pmk_keputusan` dan `pmk_sinyal` (K6), tanpa pelabelan terpisah.

- `persen_benar` = jumlah sinyal dengan keputusan terakhir Benar atau Terkonfirmasi, dibagi jumlah sinyal yang punya keputusan (Benar, Terkonfirmasi, Salah, Ganda). Ganda juga dilaporkan sendiri; ganda bukan kejadian terlewat.
- Dihitung per sumber (sinyal multi-sumber dihitung untuk tiap sumber yang ikut di dalamnya, sehingga jumlah antar-baris tidak dijumlahkan), per jenis bencana, per model (`model` kabar mayoritas sinyal), dan per bulan.
- **Selalu ditampilkan bersama jumlah keputusan.** Sumber yang belum punya keputusan menulis "belum ada keputusan", bukan 0 persen. Jumlah minimum keputusan agar persen layak tampil **belum ditetapkan**; bawaan: tampil persis dengan jumlahnya dan pill "sedikit" bila di bawah batas yang ditetapkan nanti.
- Bila satu sumber atau satu jenis memperlihatkan banyak Salah, perbaikan diterapkan minggu berikutnya pada ambang, daftar tagar, atau perintah penggolongan (naskah 3.12), dengan catatan di dokumen hasil.
- Persen benar tidak dipakai mengukur kualitas piket dan tidak dipakai mengukur akurasi seluruh kejadian; ia hanya mengukur sinyal yang sampai ke piket.
- Ketepatan kejadian tertangkap dan jam lebih awal hanya dari uji balik berita (ALGORITMA 13), bukan dari keputusan piket.

## 15. Hal yang belum pasti di algoritma

| Hal | Keadaan |
| --- | --- |
| Radius data alam gempa | belum ditetapkan (ALGORITMA 12) |
| Ambang kemiripan kabar ulang 0,5 | hipotesis, diambil dari `kelompok`; diuji pada uji balik |
| Batas waktu dan percobaan ulang per lapis model | belum ditetapkan (ALGORITMA 10) |
| Jumlah keputusan minimum untuk persen benar | belum ditetapkan (ALGORITMA 14) |
| Pemanggilan `pasang.py` tanpa menulis | diputuskan di tiket KB (ALGORITMA 7) |
| Selang Facebook "1 sampai 2 jam" | nilai pasti menunggu batas laju terukur (**[BELUM TERVERIFIKASI]**) |
| Kuota kueri Threads per 7 hari | **[BELUM TERVERIFIKASI]** |
| Jumlah kabar sesudah saringan longgar | perkiraan naskah 3.000 per hari; diukur minggu pertama |
| Kriteria pemilihan model dan ambang minimal | belum diputuskan pemilik (ALGORITMA 13) |
| Sebagian aturan bertanda "usulan paket" (skor 0 sampai 4, pengecekan kata korban, kedaluwarsa 48 jam, dua sumber untuk pembaruan korban, tidak ada notifikasi dari lapis 4) | usulan penulis paket, bukan keputusan pemilik; dapat diganti pemilik |
