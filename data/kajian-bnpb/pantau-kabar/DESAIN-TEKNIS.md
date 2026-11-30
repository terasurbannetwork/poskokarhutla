# DESAIN-TEKNIS: Pantau Kabar

Kontrak teknis modul. Bila berbeda dengan naskah `data/kajian-bnpb/pemantauan-medsos/naskah-blueprint-mm/`, dokumen ini yang berlaku (KEPUTUSAN). Rujukan kode ke `berkas:baris` hanya untuk berkas yang sudah dibaca; sisanya ditulis sebagai berkas baru.

## Prinsip

1. Pekerjaan berat di Mac mini kantor yang menyala 24 jam; Cloudflare hanya menyimpan hasil kecil (K2).
2. Satu penarik per sumber, terpisah. Satu sumber gagal tidak menghentikan yang lain (D2).
3. Memakai ulang kode yang ada, tanpa salinan: `scripts/data/berita.py`, `scripts/umum/berita.py`, `scripts/umum/tiktok.mjs`, `scripts/umum/sosmed.py` (D3). Pencocok kejadian tetap satu, `scripts/siklus/pasang.py` (D8).
4. Kabar per butir tidak pernah di D1 dan tidak pernah di repo (K5).
5. Kosong bukan nol; sumber gagal atau belum tersambung tampil sebagai itu (D12).

## Berkas dan pemilik (D16)

| Berkas | Pemilik | Isi |
| --- | --- | --- |
| `scripts/pantau_kabar/**` (folder baru, didaftarkan di KB-00) | `pipa-data` | penarik per sumber, pengolah, penggolong, pengelompok sinyal, pengirim ke Worker, tanda hidup |
| `scripts/pantau_kabar/tarik_<sumber>.py` atau `.mjs` | `pipa-data` | satu penarik per sumber: `rss`, `gnews`, `gdelt`, `instagram`, `threads`, `facebook`, `tiktok` |
| `scripts/pantau_kabar/basis.py` | `pipa-data` | pembuka SQLite, skema `kabar` dan `status_sumber`, pemangkasan 30 hari |
| `scripts/pantau_kabar/saring.py` | `pipa-data` | dedupe, bahasa, saring relevan, penentu wilayah (memanggil mesin yang ada) |
| `scripts/pantau_kabar/golong.py` | `pipa-data` | pemanggil model berlapis dan keluaran JSON terstruktur |
| `scripts/pantau_kabar/sinyal.py` | `pipa-data` | pengelompok sinyal, skor, status, pemanggil `pasang.py` |
| `scripts/pantau_kabar/kirim.py` | `pipa-data` | `POST /api/pmk/ingest` (sinyal ke D1), `POST /api/pmk/arsip` (berkas jam dan sinyal ke R2), tanda hidup |
| `scripts/pantau_kabar/daftar/*.json` | `pipa-data` | daftar tagar, kueri, halaman Facebook; berkas di repo tanpa data pribadi, dikelola staf Pusdatinkom (perubahan lewat commit); tanpa kunci |
| `scripts/pantau_kabar/launchd/*.plist` | `mekanik-mesin` | pekerjaan terjadwal Mac mini (templat tanpa kunci) |
| `scripts/pantau_kabar/uji_balik.py` | `pipa-data` | uji balik pemilihan model dan ambang terhadap logbook (tidak terjadwal) |
| `src/pantau_kabar.js` | `warga-api` | rute `/api/pmk/*`, hitung rapor |
| `migrations/0186_pmk_sinyal.sql` dan seterusnya | `warga-api` | tabel `pmk_*` (nomor mengikuti migrasi terakhir saat tiket dikerjakan; terakhir diperiksa 0185) |
| bagian `pmk` di `src/hak.js` | `warga-api` | predikat hak |
| `public/bnpb/pantau_kabar.html`, `.css`, `.js`, `pantau_kabar_contoh.js` | `ruang-bnpb` | layar dan prototipe (DESIGN-SYSTEM) |
| jenis pesan `pmk_notif` di `scripts/wa/**` | `wa-bot` | pembaca antrean dan format pesan |
| `tests/pantau-kabar/**` | `penulis-gerbang` | uji (RENCANA-UJI) |
| `.github/workflows/pantau-kabar-cadangan.yml`, `pantau-kabar-hidup.yml` | `mekanik-mesin` | cadangan tarik berita dan pemeriksa tanda hidup |
| entri `/bnpb/pantau-kabar` di `src/peta_situs.js` dan `src/gerbang_halaman.js` | `warga-api` | registri halaman dan `HTML_RUTE` |

Tidak ada agent baru (D16).

## Basis data berkas di Mac mini

SQLite, satu berkas di luar repo (jalurnya dari berkas lingkungan, bukan kode). Mode WAL. Kunci berkas per sumber mencegah dua putaran sumber yang sama tumpang tindih.

Tabel `kabar` (kolom sesuai blueprint Tabel 4.1): `id` (sidik sumber dan id asli), `sumber` (`rss`, `gnews`, `gdelt`, `threads`, `instagram`, `facebook`, `tiktok`; `x` ditambah bila Q6 dijawab), `waktu` (UTC), `teks` (paling panjang 1.000 huruf), `tautan`, `media`, `jenis_sumber` (media, instansi, akun umum), `akun_sidik`, `jenis_bencana` (kode registri bencana), `laporan_langsung`, `kab` (kode kab), `model`, `sinyal_id`. Tambahan teknis: `dibuat` (waktu masuk), `digolongkan` (0 atau 1), `kuat_ulang` (cacah percobaan golong). Indeks pada `(waktu)`, `(sinyal_id)`, `(digolongkan, waktu)`.

Tabel `status_sumber`: `sumber`, `waktu`, `berhasil` (0 atau 1), `jumlah`, `galat` (singkat, tanpa kunci atau tautan bertoken). Satu baris per sumber per siklus.

Kabar mentah dan bersih dipangkas pada 30 hari; baris `status_sumber` dipangkas pada jangka yang sama. `akun_sidik` = sidik satu arah dengan garam rahasia yang hanya ada di berkas lingkungan Mac mini; garam tidak pernah dikirim ke luar.

Pemangkasan dijalankan sekali sehari oleh pekerjaan pengolah, di luar jam siklus puncak.

## Migrasi D1 (`warga-api`)

Idempoten (`CREATE TABLE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`), tanpa trigger, tanpa `ALTER` pada tabel yang sudah ada, diperiksa `migrasi-idempoten`. Penerapan ke produksi oleh pemilik (kuota dan urutan; lihat memori "Ruang BNPB").

| Tabel | Kolom | Aturan |
| --- | --- | --- |
| `pmk_sinyal` | `id` TEXT PK, `jenis_bencana` TEXT, `kab` TEXT, `waktu_awal` TEXT, `waktu_akhir` TEXT, `n_sumber` INTEGER, `skor` REAL, `status` TEXT, `kejadian_id` TEXT NULL, `ringkas` TEXT NULL, `ada_alam` INTEGER, `n_kandidat` INTEGER (jumlah kejadian Buku Besar yang cocok dari `pasang.py`: 0 = kandidat kejadian baru, 1 = pendukung, lebih dari 1 = ambigu dan tampil "perlu dipilih piket", tanpa ditebak), `korban` INTEGER, `pengungsian` INTEGER, `dari_cadangan` INTEGER, `dibuat` TEXT, `diubah` TEXT | satu baris per sinyal; `status` hanya salah satu dari `pantau`, `perlu`, `pendukung`, `benar`, `salah`, `ganda`, `terkonfirmasi`; indeks `(status, waktu_awal)` dan `(jenis_bencana, kab, waktu_awal)` |
| `pmk_keputusan` | `id` INTEGER PK, `sinyal_id` TEXT, `keputusan` TEXT, `catatan` TEXT NULL (paling panjang 300 huruf), `staf` TEXT, `waktu` TEXT | hanya menambah; tanpa `UPDATE` dan `DELETE` di kode; `keputusan` hanya dari `benar`, `salah`, `ganda`, `terkonfirmasi` (tombol "Hubungi BPBD" di layar membuka kontak BPBD kabupaten terkait dan tidak menulis baris keputusan); `staf` berisi id akun, bukan nama; indeks `(sinyal_id, waktu)` |
| `pmk_notif` | `id` INTEGER PK, `sinyal_id` TEXT, `jenis` TEXT, `waktu` TEXT, `status` TEXT (`terkirim`, `tertahan` bila belum ada penerima Q1 atau batas 10 per jam tercapai, `gagal`), `wa_antre_id` TEXT NULL | satu baris per pengiriman; `jenis` dari `baru`, `pembaruan_korban`, `ringkasan`, `pengingat`; indeks unik parsial `CREATE UNIQUE INDEX IF NOT EXISTS ... ON pmk_notif (sinyal_id) WHERE jenis = 'baru'` menjaga "sekali per kejadian" hanya untuk jenis `baru`; `pembaruan_korban` dibatasi sekali per 6 jam per kejadian lewat pemeriksaan jendela 6 jam di kode (membaca baris `pmk_notif` terakhir), bukan lewat indeks unik; `pengingat` dan `ringkasan` tidak dibatasi indeks |
| `pmk_sumber` | `sumber` TEXT PK, `waktu_terakhir` TEXT, `berhasil` INTEGER, `jumlah_24_jam` INTEGER, `catatan` TEXT NULL, `diubah` TEXT | satu baris per sumber, ditimpa tiap putaran; ringkasan, bukan riwayat |

Perkiraan beban: puluhan baris per hari pada `pmk_sinyal`, jumlah keputusan sebanding, `pmk_sumber` tetap tujuh baris. Jauh di bawah kuota D1 paket gratis; kuota baca dipakai bersama seluruh situs (memori "Kuota baca D1"), jadi rute daftar wajib berindeks dan berbatas `LIMIT`.

## Berkas R2 privat (`MEDIA`, awalan `pmk/`)

Bucket yang ada (`wrangler.jsonc`, binding `MEDIA`, `poskokarhutla-foto`); tidak ada bucket baru.

| Jalur | Isi | Siklus |
| --- | --- | --- |
| `pmk/sinyal/<id>.json` | ringkasan sinyal, daftar kabar (teks pendek, media, jam, tautan, tanpa nama akun dan tanpa `akun_sidik`), data alam sekitar | daftar kabar di dalam berkas mengikuti 30 hari (K5): sesudah 30 hari daftar kabar dibuang dari berkas sinyal. Ringkasan dan angka tetap sampai 90 hari (Q3 bawaan), kecuali sinyal berstatus `terkonfirmasi` disimpan selama kejadiannya terbuka |
| `pmk/kabar/<tanggal>/<jam>.json` | salinan kabar bersih satu jam, tanpa nama akun dan tanpa `akun_sidik`, dengan golongan dan id sinyal | 30 hari lewat aturan siklus hidup R2 |
| `pmk/hidup.json` | `{selesai, sumber_berhasil, sumber_total, model_dipakai}` | ditimpa tiap putaran |

Hanya Worker yang membaca jalur ini, untuk sesi staf. Tidak ada jalur di bawah `public/`.

## Rute Worker `/api/pmk/*` (`src/pantau_kabar.js`)

Didaftarkan di tabel `RUTE` seperti modul lain; tiap rute menjaga hak sebelum menyentuh D1 atau R2. Peran baca: `PERAN_DALOPS` (`src/gerbang_halaman.js:11`, yaitu `pusdalops`, `koordalops`, `pimpinan`). Tulis keputusan: hanya `pusdalops` (piket).

| Rute | Gunanya | Hak | Catatan |
| --- | --- | --- | --- |
| `GET /api/pmk/sinyal?jenis=&status=&dari=&sampai=&halaman=` | daftar sinyal | sesi staf `PERAN_DALOPS` (termasuk pemirsa baca saja) | `LIMIT` 50, urut `perlu` dulu lalu waktu; indeks dipakai |
| `GET /api/pmk/sinyal/:id` | rincian satu sinyal (baris D1 ditambah berkas R2 dan riwayat keputusan) | sesi staf `PERAN_DALOPS` | 404 bila tidak ada; berkas R2 hilang menghasilkan rincian tanpa daftar kabar plus catatan "rincian belum tersedia", bukan galat |
| `POST /api/pmk/sinyal/:id/keputusan` | tambah keputusan piket | sesi staf `pusdalops`, bukan pemirsa | badan `{keputusan, catatan?}`; menambah `pmk_keputusan` dan memperbarui `pmk_sinyal.status` dalam satu `batch`; tanpa tombol batal; ulang pada sinyal yang sama menambah baris baru |
| `GET /api/pmk/sumber` | rapor sumber, tanda hidup, pemakaian saldo (peran Pusdatinkom saja) | sesi staf `PERAN_DALOPS`; kolom biaya hanya untuk peran yang ditetapkan | baca `pmk_sumber` dan `pmk/hidup.json` |
| `GET /api/pmk/ketepatan` | persen sinyal benar per sumber, jenis, model | sesi staf `PERAN_DALOPS` | dihitung dari `pmk_keputusan` dan `pmk_sinyal`; "belum cukup keputusan" bila kurang dari ambang jumlah (angka ambang ditetapkan di ALGORITMA saat tiket KB-13) |
| `POST /api/pmk/ingest` | menerima sinyal, ringkasan sumber, dan tanda hidup dari Mac mini ke D1 | Bearer token mesin; bukan cookie | menolak bila ada cookie sesi (pola `src/siklus_kejadian.js:335`); menerima hanya sinyal dan ringkasan, tidak menerima teks kabar per butir (kabar per butir tidak pernah masuk D1, K5); batas ukuran badan; idempoten per `id` sinyal |
| `POST /api/pmk/arsip` | menulis berkas arsip ke R2: `pmk/kabar/<tanggal>/<jam>.json` (salinan kabar bersih satu jam) dan `pmk/sinyal/<id>.json` (ringkasan sinyal dengan daftar kabar) | Bearer token mesin (`PMK_TOKEN`); bukan cookie | rute terpisah dari ingest karena tujuannya R2, bukan D1; menolak bila ada cookie sesi; hanya jalur berawalan `pmk/kabar/` dan `pmk/sinyal/` yang boleh ditulis, tanpa nama akun dan tanpa `akun_sidik` di badan (ditolak 400); batas ukuran badan; idempoten per jalur berkas; tidak menyentuh D1 |
| `GET /api/pmk/hidup` | tanda hidup untuk pemeriksa GitHub Actions | Bearer token baca tanda hidup (hanya baca) | mengembalikan `{selesai}` saja |

Token: pola yang sudah ada ialah `Bearer PIPA_TOKEN` untuk pipeline (`src/siklus_kejadian.js:3`, `:332`). Rancangan ini memakai nama rahasia terpisah `PMK_TOKEN` untuk ingest agar dapat diganti tanpa menyentuh pipeline lain (blueprint 10.2), dan `PMK_BACA_TOKEN` untuk pemeriksa yang hanya membaca. **[BAWAAN SEMENTARA]** bila pemilik lebih suka satu `PIPA_TOKEN`, rute memeriksa keduanya; keputusan dicatat di KB-05.

Semua rute: respons `Cache-Control: no-store`; kesalahan bentuk 400, hak 401 atau 403, tidak ada 500 yang membocorkan isi; pembatas laju seperti rute staf lain.

## Notifikasi WhatsApp (D11)

Antrean yang ada: tabel `wa_antre` (migrasi `0095_lapangan_orang.sql:50`; kolom `id, tujuan, pesan, jenis, rujukan, status, percobaan, dibuat, dummy`). Pengisinya Worker pada saat `perlu` pertama kali terjadi atau pengecualian korban dan pengungsian terpenuhi, dalam satu `batch` dengan `pmk_notif`. Jenis pesan baru `pmk` ditambahkan oleh `wa-bot` di pembaca antrean dan format pesan. Isi tanpa nama akun dan tanpa isi kabar asli (D11). Batas 10 notifikasi per jam; sisanya digabung menjadi satu pesan `ringkasan`. Pengingat sekali bila belum diputuskan dalam 30 menit.

Penerima ditentukan Q1. **[BAWAAN SEMENTARA]** selama Q1 terbuka, kolom `tujuan` tidak terisi, tidak ada baris `wa_antre`, dan dashboard menampilkan notifikasi sebagai "akan dikirim" saja. Tidak ada router WA bersama (AGENTS 2.15).

## Jadwal di Mac mini (launchd)

| Pekerjaan | Selang | Catatan |
| --- | --- | --- |
| `tarik_rss`, `tarik_gnews`, `tarik_gdelt` | 15 menit | satu permintaan per portal per siklus; kueri per jenis bencana tetap |
| `tarik_instagram`, `tarik_threads` | 15 menit | menunggu Q2; berhenti bila jatah 7 hari habis dan menulis galat jatah |
| `tarik_facebook` | 15 menit di kabupaten dengan peringatan, sinyal, atau kejadian aktif; 1 sampai 2 jam lainnya | menunggu Q2; daftar halaman dari `daftar/facebook.json` |
| `tarik_tiktok` | 30 menit | tanpa login; halaman yang meminta login dicatat gagal dan dilewati |
| `olah` (saring, golong, kelompok, cocokkan, kirim, tanda hidup) | 15 menit, sesudah penarik | satu proses berkunci berkas |
| `pangkas` | harian | hapus lebih dari 30 hari |
| `arsip_jam` | tiap jam | salin kabar bersih jam itu ke `pmk/kabar/` lewat `POST /api/pmk/arsip` |

Templat `.plist` disimpan di repo tanpa kunci dan jalur pribadi; pemasangan dilakukan pemilik atau Tim Sus IT (pola `scripts/agents/tinjau_lokal.plist`). Model lokal dan pembuat laporan harian tidak berjalan bersamaan; `golong.py` memeriksa kunci berkas pembuat laporan sebelum memanggil model lokal.

## Penggolongan berlapis (D4, D5)

Urutan lapis: model utama OpenRouter, model kedua (pembuat berbeda), model lokal sekitar 8 miliar parameter, penyaring kata saja dengan tanda "belum digolongkan model". Kolom `model` mencatat penggolong tiap kabar. Kabar tidak pernah dibuang karena model gagal; yang `digolongkan = 0` digolongkan ulang saat model kembali. Permintaan: 20 kabar per panggilan, keluaran JSON terstruktur (skema di blueprint Tabel 5.2), teks kabar dan nama wilayah saja, tanpa nama akun dan tanpa tautan. Penyedia dibatasi pada yang tidak memakai data untuk pelatihan lewat pengaturan permintaan OpenRouter. **[BAWAAN SEMENTARA]** sampai Q2 dijawab, tidak ada panggilan OpenRouter; lapis 1 dan 2 dilewati dan sistem berjalan pada lapis 3 atau 4. Pemilihan model utama dan kedua lewat uji balik lima kandidat (D5); hasilnya dicatat di dokumen ini saat KB-07 selesai.

## Sinyal dan pencocok (D7, D8)

`sinyal.py` mengelompokkan kabar dengan jenis bencana dan kabupaten sama dalam jendela 3 jam; sumber berdiri sendiri dihitung dari `akun_sidik` berbeda. Ambang "perlu dicek segera" (tiga sumber, atau satu media berita plus data alam yang cocok) disimpan sebagai konstanta tunggal berlabel hipotesis (Q4). Pencocokan ke Buku Besar Kejadian memanggil `scripts/siklus/pasang.py` apa adanya; modul ini tidak membuat, menggabung, mengubah fase, atau menutup kejadian. Data alam diambil dari berkas yang sudah ada (gempa BMKG, hotspot, peringatan cuaca), tidak ditarik ulang.

## Ketahanan (blueprint Bab 9)

| Bagian | Bila gagal | Cadangan |
| --- | --- | --- |
| Model utama | lambat, galat, saldo habis | model kedua |
| Model kedua | ikut gagal | model lokal |
| Model lokal | Mac mini sibuk laporan harian | penyaring kata saja |
| Mac mini mati atau internet putus | tidak ada tarikan | `pantau-kabar-cadangan.yml` di GitHub Actions menarik berita tiap jam (jadwal GitHub dapat tertunda; jeda perkiraan 45 sampai 90 menit); sinyal dari cadangan ditandai `dari_cadangan = 1` dan dashboard menulis bahwa media sosial belum terbaca |
| Mac mini rusak | arsip lokal hilang | salinan jam di R2 (30 hari); sinyal dan keputusan sudah di D1 |
| Penarik berhenti tanpa galat | tidak ada kabar baru, tanpa pesan | tanda hidup `pmk/hidup.json` tiap putaran; `pantau-kabar-hidup.yml` gagal bila lebih tua dari 30 menit sehingga GitHub mengirim surel ke pemilik repo |

Cadangan Actions memakai penarik berita yang sama dengan Mac mini (satu kode), tidak menulis ke D1 langsung; ia mengirim lewat `POST /api/pmk/ingest` dengan token mesin sebagai rahasia Actions. Cakupannya sengaja sempit: ia menarik berita saja, menyaring dengan penyaring kata, mengelompokkan dengan pengelompok yang sudah ada, dan membentuk sinyal sederhana tanpa model bahasa (tanpa kunci OpenRouter, tanpa model lokal). Sinyalnya ditandai `dari_cadangan = 1` dan layar menulis "berita saja, tanpa model", sehingga piket tahu media sosial belum terbaca dan golongan hanya kasar. Pemeriksa hanya membaca `GET /api/pmk/hidup` dengan token baca. Q5 (UPS) belum diadakan, jadi mati listrik menjadi risiko yang diterima dan dicakup cadangan di atas.

## Kunci dan rahasia

| Rahasia | Tempat | Dipakai |
| --- | --- | --- |
| kunci OpenRouter | berkas lingkungan Mac mini | `golong.py` |
| token aplikasi Meta (Instagram, Threads, Facebook) | berkas lingkungan Mac mini | penarik Meta |
| `PMK_TOKEN` | berkas lingkungan Mac mini, rahasia Worker, rahasia GitHub Actions | `kirim.py`, Worker, cadangan |
| `PMK_BACA_TOKEN` | rahasia Worker, rahasia GitHub Actions | pemeriksa tanda hidup |
| garam sidik akun | berkas lingkungan Mac mini saja | `akun_sidik` |

Berkas lingkungan hanya dapat dibaca akun pengguna yang menjalankan penarik, tidak dilacak git, tidak masuk log, tidak dikirim ke model. Gerbang rahasia repo yang ada tetap berlaku.

## Registri halaman dan gerbang halaman

`/bnpb/pantau-kabar` wajib punya entri di commit yang sama dengan halamannya (AGENTS 2.49): baris di `src/peta_situs.js` pada kelompok `T("staf", [...])` sebagai halaman berdiri sendiri seperti `/bnpb/data-bencana` (K10: bukan tab atau seksi `/bnpb/dalops`), dengan grup `pantau` dan ikon dari kunci `IKON` `menu_pusdalops.js`; dan baris di `HTML_RUTE` (`src/gerbang_halaman.js:35`) supaya host terkunci dan arah pemirsa memperlakukannya sebagai halaman staf. Peta situs publik dibangun ulang oleh `scripts/agents/peta_situs_publik.mjs`; halaman staf tidak pernah masuk berkas statis publik. Sampai KB-05 selesai, halaman tidak didaftarkan untuk menu (prototipe ditahan lewat `public/.assetsignore`), dan entri registri ditambahkan bersama pelepasan prototipe dari `.assetsignore`. Gerbang `tests/agen/gerbang-peta-situs.test.mjs` yang memeriksanya.

## Hubungan dengan modul lain

| Modul | Hubungan |
| --- | --- |
| Alun-alun `/lapor` (paket `kabar-alun`) | pemasok pita Media sosial: jumlah unggahan per kejadian dan tautan, tanpa nama akun; tiket KA-08 (D15) |
| Cek Kabar Luar (paket `cek-kabar`) | tidak diubah; `cocok()` dan arsip berita lokal tetap milik `scripts/data/dalops_kabar.py` |
| Buku Besar Kejadian (paket `siklus`) | hanya baca lewat `pasang.py`; tidak menulis |
| Lapor Bencana (paket `lapor-ai`) | tidak berhubungan langsung; laporan warga tidak diambil modul ini |
| Peta Situs | satu entri registri |

## Pengerja dan pemeriksa

`pipa-data`, `warga-api`, `wa-bot`, `penulis-gerbang`, `mekanik-mesin`, `ruang-bnpb` sesuai tabel berkas. Pemeriksa: `security-reviewer` dan `guard-api` untuk rute dan token, `migrasi-idempoten` untuk migrasi, `inp-reviewer` dan `selera-angka` untuk layar, `validasi-model` untuk ambang dan uji balik, `higiene-repo` sebelum commit besar.
