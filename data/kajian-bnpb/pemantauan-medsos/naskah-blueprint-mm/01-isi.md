# BAB 1 Lingkup Sistem

## 1.1 Tujuan

Sistem menarik kabar kebencanaan dari portal berita dan media sosial, mengolahnya menjadi sinyal kejadian per kabupaten, menampilkannya di dashboard pemantauan, dan mengirim notifikasi WhatsApp kepada piket Pusdalops untuk kandidat kejadian baru. Versi ini dirancang berbiaya rendah: seluruh pekerjaan berat berjalan di Mac mini kantor yang sudah menyala 24 jam, dan Cloudflare hanya menyimpan hasil yang kecil.

## 1.2 Di dalam dan di luar lingkup

Tabel 1.1. Lingkup sistem

| Di dalam lingkup | Di luar lingkup |
| --- | --- |
| Kabar publik dari portal berita, Google News, GDELT, Instagram dan Reels, Threads, TikTok, dan halaman Facebook terpilih | X (ditunda; cara menambahkannya ada di Subbab 3.5) |
| Semua jenis bencana di registri bencana sistem | Grup Facebook, grup tertutup, pesan pribadi, akun privat, dan apa pun yang memerlukan login |
| Sinyal kejadian per kabupaten dan dashboard untuk staf | Analisis sentimen atau opini publik terhadap lembaga |
| Notifikasi WhatsApp kepada piket Pusdalops | Halaman publik berisi kabar warga |
| Kabar pendukung untuk kejadian di Buku Besar Kejadian | Notifikasi langsung kepada BPBD, pimpinan, atau publik dari sinyal yang belum diperiksa |
| Cadangan penarik berita di GitHub Actions bila Mac mini mati | Membuat, mengubah fase, atau menutup kejadian secara otomatis |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 1.3 Pengguna dan hak akses

Tabel 1.2. Pengguna sistem

| Pengguna | Yang dapat dilakukan |
| --- | --- |
| Piket Pusdalops | Melihat dashboard, membaca rincian sinyal dan kabar asli, memutuskan benar, salah, atau ganda, menerima notifikasi |
| Staf Pusdatinkom | Semua hak piket, ditambah mengelola daftar tagar, kueri, dan daftar halaman Facebook, serta melihat rapor sumber dan biaya |
| Admin sistem | Mengelola kunci akses, saldo dan batas belanja, jadwal penarik di Mac mini, dan pemeriksa tanda hidup |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Hak akses mengikuti sesi staf yang sudah ada.

# BAB 2 Arsitektur

## 2.1 Susunan komponen

Sistem terdiri atas empat lapis: sumber, tarik dan olah di Mac mini, simpan dan sajikan di Cloudflare, serta periksa dan pakai oleh piket. Tidak ada server virtual.

![Gambar 2.1. Arsitektur sistem pemantauan kabar kebencanaan versi Mac mini](gbr/arsitektur.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Tabel 2.1. Komponen dan tempatnya

| Komponen | Teknologi | Tempat berjalan | Status |
| --- | --- | --- | --- |
| Penarik berita (RSS, Google News RSS, GDELT) | Python 3.12 pustaka standar | Mac mini, dijadwalkan launchd tiap 15 menit | Ada untuk karhutla, diperluas ke semua bencana |
| Penarik Instagram, Threads, dan halaman Facebook | Python 3.12 pustaka standar, panggilan HTTP ke API resmi Meta | Mac mini, launchd tiap 15 menit | Baru, menunggu izin Meta |
| Penarik TikTok | Node dengan peramban lokal tanpa login | Mac mini, launchd tiap 30 menit | Ada untuk karhutla, diperluas |
| Penyimpanan kabar mentah dan kabar bersih | Basis data berkas SQLite, tabel `kabar` dan `status_sumber` | Mac mini | Baru |
| Pengolah dan pengelompok sinyal | Python 3.12, memakai penentu wilayah dan penyaring dari pipeline berita | Mac mini | Sebagian ada |
| Penggolong kabar dan peringkas | Model murah lewat OpenRouter; model lokal sekitar 8 miliar parameter sebagai cadangan | OpenRouter; Mac mini | Baru |
| Pencocok kejadian | Pencocok kejadian yang sudah ada | Mac mini | Ada, ditambah sumber baru |
| Basis data sinyal | Cloudflare D1 paket gratis: `pmk_sinyal`, `pmk_keputusan`, `pmk_notif`, `pmk_sumber` | Cloudflare | Baru |
| Penyimpanan ringkasan sinyal dan tanda hidup | Cloudflare R2 privat, awalan `pmk/` | Cloudflare | Baru |
| Rute dashboard dan keputusan | Cloudflare Worker | Cloudflare | Baru |
| Notifikasi | Antrean kirim bot WhatsApp yang sudah ada | Mac mini | Ada, jenis pesan baru |
| Cadangan penarik berita | Penarik berita yang sama, dijalankan terjadwal tiap jam | GitHub Actions | Baru |
| Pemeriksa tanda hidup | Pekerjaan terjadwal yang gagal bila tanda hidup lebih tua dari 30 menit | GitHub Actions | Baru |

Sumber: telaah repositori sistem Centurisk97.

## 2.2 Proses satu siklus

Gambar 2.2 menunjukkan satu siklus, dari pemicu terjadwal sampai keputusan piket, menurut komponen yang mengerjakannya. Satu siklus berjalan berurutan: tarik, olah, golongkan, kelompokkan menjadi sinyal, cocokkan dengan Buku Besar Kejadian, kirim sinyal ke Cloudflare, lalu tulis tanda hidup. Penarik per sumber berjalan terpisah, dan kunci berkas mencegah dua putaran sumber yang sama berjalan tumpang tindih.

![Gambar 2.2. Proses teknis satu siklus menurut komponen](gbr/proses.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 2.3 Pembagian tugas antara Mac mini dan Cloudflare

Tabel 2.2. Apa disimpan di mana

| Data | Mac mini | Cloudflare | Alasan |
| --- | --- | --- | --- |
| Kabar mentah per butir | Ya, 30 hari | Tidak | Sebagian besar tidak relevan dan dapat ditarik ulang dari sumbernya |
| Kabar bersih per butir | Ya, 30 hari | Salinan per jam di R2 privat `pmk/kabar/`, 30 hari, tanpa nama akun; tidak di D1 | Arsip tetap ada bila Mac mini rusak, tanpa menyentuh kuota D1 |
| Sinyal (ringkasan, status, kejadian terkait) | Salinan kerja | D1 `pmk_sinyal`; ringkasan lengkap di R2 | Dashboard dan keputusan piket dilayani Worker |
| Keputusan piket | Tidak | D1 `pmk_keputusan`, hanya menambah | Bahan uji ambang; tidak boleh hilang bila Mac mini rusak |
| Notifikasi terkirim | Antrean kirim bot | D1 `pmk_notif` | Menjaga aturan sekali per kejadian |
| Ringkasan status sumber | Tabel `status_sumber` | D1 `pmk_sumber` | Rapor sumber di dashboard |
| Tanda hidup | Ditulis tiap putaran | R2 | Dibaca pemeriksa GitHub Actions dan dashboard |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

# BAB 3 Sumber dan Penarik

## 3.1 Spesifikasi penarik

Tabel 3.1. Penarik per sumber

| Sumber | Jalur | Selang | Batas yang harus dijaga | Bila gagal |
| --- | --- | --- | --- | --- |
| RSS portal | RSS resmi tiap portal | 15 menit | Satu permintaan per portal per siklus | Dilewati, dicatat |
| Google News RSS | Kueri per jenis bencana dan per wilayah aktif | 15 menit | Jumlah kueri tetap per siklus | Dilewati, dicatat |
| GDELT DOC 2.0 | Kueri per jenis bencana, negara sumber Indonesia | 15 menit | Satu kueri per jenis bencana | Dilewati, dicatat |
| Instagram dan Reels | Pencarian tagar Instagram Graph API dengan akun Business resmi BNPB | 15 menit | 30 tagar unik per 7 hari per akun; perlu persetujuan Meta | Tagar baru ditolak sampai jatah pulih |
| Threads | Pencarian kata kunci Threads API | 15 menit | Izin pencarian kata kunci dari Meta; kuota kueri per 7 hari [BELUM TERVERIFIKASI] | Berhenti sampai kuota pulih |
| Halaman Facebook | Page Public Content Access di Graph API untuk daftar halaman media lokal dan info daerah | 15 menit di kabupaten aktif; 1 sampai 2 jam lainnya | Hanya halaman dalam daftar; tanpa pencarian kata kunci; perlu persetujuan Meta | Halaman dilewati, dicatat |
| TikTok | Halaman tagar publik lewat peramban lokal tanpa login | 30 menit | Tanpa login, tanpa mengakali verifikasi; halaman publik dapat meminta login | Tagar dilewati, dicatat |

Sumber: dokumentasi platform; jadwal pipeline yang sudah berjalan.

Setiap penarik menyimpan waktu tarik terakhir per sumber dan hanya meminta kabar sesudah waktu itu. Setiap penarik juga menulis satu baris ke tabel `status_sumber` di Mac mini per siklus: berhasil atau gagal, jumlah kabar, dan pesan galat singkat. Ringkasan baris itu (waktu terakhir, berhasil atau tidak, jumlah 24 jam) dikirim ke D1 `pmk_sumber`.

## 3.2 Daftar tagar dan kueri

Karena Instagram dibatasi 30 tagar unik per 7 hari per akun, jatah dibagi dua. Sekitar 12 tagar tetap per jenis bencana dipakai sepanjang waktu, misalnya banjir, gempa, longsor, karhutla, dan puting beliung. Tagar sisanya digilir untuk wilayah yang sedang punya kejadian aktif atau sinyal kuat, misalnya nama kabupaten digabung jenis bencana. Daftar tagar dan kueri dikelola staf Pusdatinkom, bukan ditulis tetap di kode, dan penarik mencatat berapa tagar unik yang sudah terpakai dalam 7 hari terakhir supaya jatah tidak terlampaui.

Penarik TikTok tidak boleh mencoba mengakali login atau verifikasi. Bila halaman meminta login, tarikan untuk tagar itu dicatat gagal dan dilewati.

## 3.3 Daftar halaman Facebook

Meta tidak menyediakan jalur resmi untuk mencari post Facebook berdasarkan kata kunci, dan isi grup tidak dapat dibaca aplikasi luar sejak Groups API dicabut. Karena itu penarik Facebook membaca hanya halaman publik yang disebut satu per satu: halaman media lokal (koran, portal, dan radio daerah, misalnya Radar Cianjur) dan halaman informasi daerah yang dikelola warga. Halaman BPBD dan pemerintah daerah tidak dimasukkan, karena laporan BPBD sudah masuk langsung ke Pusdalops dan halamannya sering lebih lambat daripada media lokal. Daftar berisi sekitar 2 sampai 5 halaman per kabupaten (perkiraan 1.000 sampai 2.500 halaman), tiap baris memuat id halaman, nama, kode kabupaten, dan jenis (media lokal atau info daerah); disimpan sebagai berkas daftar yang dikelola staf Pusdatinkom dan diperbarui tiap bulan dengan membuang halaman yang tidak aktif. Selang tarik bertingkat: tiap 15 menit untuk halaman di kabupaten yang sedang punya peringatan cuaca, sinyal, atau kejadian aktif, dan tiap 1 sampai 2 jam untuk halaman lainnya, supaya tidak menyentuh batas laju Graph API [BELUM TERVERIFIKASI]. Izin akses konten halaman publik diajukan bersamaan dengan izin Instagram dan Threads karena memakai aplikasi Meta dan verifikasi bisnis yang sama; selama izin belum turun, penarik Facebook tidak berjalan dan statusnya "menunggu izin" tampil di rapor sumber.

Celah yang tetap ada adalah grup Facebook. Kabar dari grup baru tertangkap bila diberitakan portal lokal, diunggah ulang ke Instagram atau TikTok, atau dilaporkan warga lewat kanal resmi BNPB. Celah ini tidak ditutup dengan penarik berlogin atau akun samaran.

## 3.4 Perkiraan jeda per sumber

Tabel 3.2. Perkiraan jeda dari kabar terbit sampai layar piket

| Sumber | Selang tarik | Jeda sampai layar piket | Pembatas |
| --- | --- | --- | --- |
| Google News RSS dan RSS portal | 15 menit | 15 sampai 30 menit | Jeda indeks Google News |
| GDELT | 15 menit | 15 sampai 30 menit | Pembaruan GDELT tiap 15 menit |
| Threads | 15 menit | 15 sampai 20 menit | Kuota kueri per 7 hari |
| Instagram dan Reels | 15 menit | 15 sampai 20 menit | 30 tagar unik per 7 hari |
| Halaman Facebook | 15 menit di kabupaten aktif; 1 sampai 2 jam lainnya | 15 menit sampai 2 jam | Batas laju Graph API; hanya halaman dalam daftar |
| TikTok | 30 menit | 30 sampai 45 menit | Halaman publik dapat meminta login atau verifikasi |
| Berita lewat cadangan GitHub Actions | 1 jam | 45 sampai 90 menit | Jadwal GitHub tertunda sekitar 35 menit (median) |

Sumber: dokumentasi platform; jadwal pipeline yang sudah berjalan. Jeda adalah perkiraan rancangan, belum diukur.

## 3.5 X ditunda dan cara menambahkannya nanti

X tidak dipantau pada tahap ini karena biayanya dihitung dari jumlah post yang terbaca, bukan dari berapa kali sistem menarik, dengan tarif sekitar US$0,005 per post [BELUM TERVERIFIKASI]. Jumlah post berbahasa Indonesia yang memuat kata bencana per hari belum diketahui. Sumber `x` tidak ada di bentuk kabar seragam sampai ditambahkan, dan tidak ada penarik, tagihan, atau tabel khusus untuk X.

Bila sistem sudah stabil dan pimpinan ingin menambah X, penarik baru dipasang dengan langkah berikut:

1. X ditarik tiap 3 jam, terpisah dari sumber gratis yang tetap tiap 15 menit;
2. tiap tarikan dibatasi, misalnya 10 post terbaru per jenis bencana;
3. kueri membuang unggahan ulang dan balasan dan hanya mengambil bahasa Indonesia, atau dibatasi pada daftar akun BPBD, BMKG, pemerintah daerah, dan media lokal;
4. sebelum dipakai, volume diukur selama tiga hari dengan batas belanja US$5 (sekitar Rp82 ribu);
5. batas belanja bulanan dikunci di konsol X, dan penarik berhenti bila batas tercapai.

Penarik X memakai bentuk kabar seragam yang sama (Bab 4), sehingga pengolahan, sinyal, dan dashboard tidak berubah.

# BAB 4 Bentuk Data

## 4.1 Susunan penyimpanan

Data kabar per butir hanya ada di Mac mini. Gambar 4.1 menunjukkan pembagian tabel antara basis data berkas di Mac mini dan Cloudflare.

![Gambar 4.1. Model data: kabar di Mac mini, sinyal dan keputusan di Cloudflare](gbr/model-data.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 4.2 Bentuk kabar seragam

Sebelum diolah, semua kabar diubah ke satu bentuk dan disimpan di tabel `kabar` pada basis data berkas SQLite di Mac mini.

Tabel 4.1. Kolom tabel `kabar` di Mac mini

| Kolom | Isi |
| --- | --- |
| id | Sidik dari sumber dan id asli kabar, untuk membuang duplikat |
| sumber | Salah satu dari rss, gnews, gdelt, threads, instagram, facebook, tiktok (x ditambahkan bila penarik X dipasang) |
| waktu | Waktu terbit kabar dalam UTC |
| teks | Judul dan cuplikan berita, atau keterangan post; paling panjang 1.000 huruf |
| tautan | Alamat kabar asli |
| media | Ada tidaknya foto atau video |
| jenis_sumber | Media berita, instansi, atau akun umum |
| akun_sidik | Sidik satu arah dari nama akun, untuk menghitung sumber yang berbeda tanpa menyimpan nama akun |
| jenis_bencana | Kode jenis bencana dari registri bencana sistem, hasil penggolongan; kosong bila belum digolongkan atau tidak relevan |
| laporan_langsung | Ya bila kabar berasal dari orang di lokasi |
| kab | Kode kabupaten hasil penentu wilayah |
| model | Penggolong yang dipakai: nama model, `lokal`, atau `penyaring_kata` (belum digolongkan model) |
| sinyal_id | Id sinyal tempat kabar bergabung; kosong bila belum dikelompokkan |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Tabel `status_sumber` di Mac mini menyimpan satu baris per sumber per siklus: sumber, waktu, berhasil atau gagal, jumlah kabar, dan galat singkat. Kabar mentah dan kabar bersih dihapus sesudah 30 hari, dan baris `status_sumber` dipangkas pada jangka yang sama. Keduanya tidak pernah disalin ke `public/`, tidak pernah dikirim ke repositori, dan tidak pernah dikirim ke D1.

## 4.3 Tabel D1

Empat tabel diusulkan dengan awalan `pmk_` (pemantauan kabar). Kabar per butir tidak ada di D1.

Tabel 4.2. Tabel D1 yang diusulkan

| Tabel | Kolom | Aturan |
| --- | --- | --- |
| `pmk_sinyal` | id, jenis_bencana, kab, waktu_awal, waktu_akhir, n_sumber, skor, status, kejadian_id | Satu baris per sinyal; status berubah hanya lewat aturan di Bab 6 |
| `pmk_keputusan` | id, sinyal_id, keputusan, catatan, staf, waktu | Hanya menambah, tidak pernah diubah atau dihapus |
| `pmk_notif` | id, sinyal_id, jenis, waktu, wa_antre_id | Satu baris per pengiriman; jenis: baru atau pembaruan korban |
| `pmk_sumber` | sumber, waktu_terakhir, berhasil, jumlah_24_jam | Satu baris per sumber, diperbarui tiap putaran; ringkasan, bukan riwayat per siklus |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Migrasi ditulis idempoten dan diperiksa sebelum dijalankan di produksi. Jumlah baris per hari tergolong puluhan, jauh di bawah batas paket gratis.

## 4.4 Berkas R2 privat

Tabel 4.3. Berkas di R2 privat

| Jalur | Isi | Aturan |
| --- | --- | --- |
| `pmk/sinyal/<id>.json` | Ringkasan sinyal, daftar kabar berupa teks pendek dan tautan tanpa nama akun, dan data alam di sekitar lokasi | Hanya dibaca Worker untuk sesi staf; tidak pernah di `public/`. Lama simpan ditetapkan bersama keputusan arsip sinyal, belum diputuskan |
| `pmk/kabar/<tanggal>/<jam>.json` | Salinan kabar bersih satu jam: kolom bentuk seragam tanpa nama akun dan tanpa `akun_sidik`, beserta golongan dan id sinyal | Ditulis Mac mini tiap jam, sekitar 720 berkas per bulan; dihapus otomatis sesudah 30 hari lewat aturan siklus hidup R2; arsip cadangan, tidak dicari dashboard |
| `pmk/hidup.json` | Tanda hidup: waktu putaran terakhir selesai dan jumlah sumber berhasil | Ditimpa tiap putaran; dibaca pemeriksa GitHub Actions dan dashboard |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

# BAB 5 Pengolahan dan Klasifikasi

## 5.1 Langkah pengolahan

Tabel 5.1. Langkah pengolahan

| Langkah | Isi | Asal kode |
| --- | --- | --- |
| 1. Buang duplikat | Kabar dengan id sama, atau judul sama dari portal berbeda, dihitung sekali | Kunci judul dari pipeline berita |
| 2. Bahasa dan teks gaul | Mengenali bahasa Indonesia, Inggris, dan Melayu; menormalkan singkatan dan tagar | Pengolah media sosial yang ada |
| 3. Saring relevan | Membuang kabar tanpa kata bencana atau dengan kata pengecualian, misalnya "banjir diskon", serta kabar lebih tua dari 48 jam | Leksikon per bencana, diperluas |
| 4. Tentukan wilayah | Mencari provinsi, kabupaten, dan kecamatan dari teks dan tagar | Penentu wilayah pipeline berita |
| 5. Golongkan | Model bahasa murah menggolongkan kabar (Subbab 5.2) | Baru |
| 6. Kelompokkan | Kabar dengan jenis bencana dan kabupaten sama dalam 3 jam menjadi satu sinyal | Baru |
| 7. Cocokkan | Sinyal dicocokkan dengan Buku Besar Kejadian | Pencocok kejadian yang ada, sumber baru |
| 8. Ringkas | Kalimat baku disusun program dari angka sinyal; model hanya meringkas kandidat kejadian baru | Baru |

Sumber: telaah kode pipeline berita dan media sosial.

Langkah 1 sampai 4 diperkirakan menyaring sekitar 20.000 kabar mentah per hari menjadi sekitar 3.000 kabar yang dibaca model (perkiraan, diukur pada minggu pertama). Saringan dibuat longgar dulu supaya kabar penting yang tidak menyebut wilayah tidak ikut terbuang, dan kejadian yang terlewat diukur dalam uji balik.

## 5.2 Penggolongan oleh model bahasa

Penggolongan memakai model murah lewat OpenRouter dengan keluaran JSON terstruktur, sehingga setiap kabar menghasilkan kolom yang sama. Kabar dikirim berkelompok, 20 kabar per permintaan. Kabar yang dikirim hanya berisi teks kabar dan nama wilayah, tanpa nama akun dan tanpa tautan. Penyedia di OpenRouter dibatasi pada yang tidak memakai data untuk pelatihan. Model Qwen3.7 Flash dipanggil dengan mode nalar dimatikan supaya token keluaran tidak membengkak.

Tabel 5.2. Keluaran penggolongan per kabar

| Kolom | Nilai |
| --- | --- |
| relevan | Ya atau tidak menyangkut kejadian bencana nyata |
| jenis_bencana | Kode jenis bencana dari registri bencana sistem, atau kosong |
| laporan_langsung | Ya bila kabar berasal dari orang di lokasi; tidak bila kabar ulang, doa, atau komentar |
| kejadian_baru | Ya, tidak, atau tidak jelas, berdasarkan petunjuk waktu di teks |
| wilayah_teks | Nama tempat yang disebut, untuk membantu penentu wilayah |
| korban_disebut | Ya bila menyebut korban jiwa, hilang, atau luka |
| pengungsian_disebut | Ya bila menyebut pengungsian |
| kebutuhan | Daftar kebutuhan yang disebut, misalnya makanan, air bersih, perahu, atau tenda |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Contoh keluaran ada di Lampiran A.

Ringkasan rutin untuk piket disusun program dari angka sinyal dengan kalimat baku. Model hanya meringkas kandidat kejadian baru, sekitar lima per hari (perkiraan), dan ringkasan itu hanya merangkum kabar yang ada di sinyal tersebut tanpa menambah angka dari luar.

## 5.3 Pemilihan model lewat uji balik

Model utama dan model kedua tidak dipilih dari klaim penyedia. Lima kandidat diuji dengan cara yang sama pada contoh 50.000 kabar arsip terhadap logbook Pusdalops: berapa kejadian di logbook yang muncul sebagai sinyal, dan berapa sinyal yang bukan kejadian. Model dengan hasil terbaik menjadi model utama, dan model terbaik kedua dari pembuat lain menjadi model kedua. Uji diulang tiap tiga bulan karena harga dan model berganti cepat.

Tabel 5.3. Kandidat model yang diuji

| Model | Pembuat | Catatan |
| --- | --- | --- |
| Qwen3.7 Flash | Alibaba, Tiongkok | Termurah; mode nalar harus dimatikan |
| gpt-oss-120b | OpenAI, bobot terbuka | Banyak penyedia |
| Gemma 4 26B | Google, bobot terbuka | Ada versi gratis dengan batas pemakaian |
| DeepSeek V4.1 Flash | DeepSeek, Tiongkok | Batas atas anggaran |
| GLM-5.3 Flash | Z.ai, Tiongkok | Versi antrean lebih murah tetapi lambat |

Sumber: daftar model OpenRouter, dibaca 26 November 2026. Biaya tiap model ada di Lampiran A.

## 5.4 Lapis cadangan penggolongan

Penggolongan turun lapis demi lapis, dan tiap kabar mencatat penggolong yang dipakai di kolom `model`:

1. model utama lewat OpenRouter;
2. model kedua dari pembuat lain lewat OpenRouter, bila model utama lambat, galat, atau saldo habis;
3. model lokal sekitar 8 miliar parameter di Mac mini, tidak dijalankan bersamaan dengan pembuat laporan harian;
4. penyaring kata saja, bila model lokal tidak dapat berjalan; kabar tampil dengan golongan kasar dan tanda "belum digolongkan model", lalu digolongkan ulang saat model kembali.

Saldo OpenRouter diisi prabayar Rp150 ribu per bulan. Bila saldo habis, penggolongan pindah ke model lokal dan tidak pernah pindah otomatis ke layanan berbayar lain. Kabar tidak pernah dibuang karena model gagal.

# BAB 6 Sinyal Kejadian

## 6.1 Aturan pengelompokan dan skor

Satu sinyal adalah kumpulan kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam. Kabar baru yang masuk jendela itu menambah sinyal yang ada; kabar sesudah jendela berakhir membuka sinyal baru, kecuali sinyal lama masih berstatus menunggu piket.

Sumber yang berdiri sendiri dihitung dari sidik akun yang berbeda. Kabar yang hanya membagikan ulang atau mengutip kabar lain dihitung satu sumber bersama kabar aslinya. Kuat lemahnya sinyal dinilai dari jumlah sumber yang berdiri sendiri, ada tidaknya laporan langsung, ada tidaknya media berita atau akun instansi di antara sumbernya, dan kecocokan dengan data alam.

Sinyal berstatus "perlu dicek segera" bila memenuhi salah satu syarat:

1. sedikitnya tiga sumber yang berdiri sendiri; atau
2. sedikitnya satu media berita ditambah data alam yang cocok, yaitu gempa BMKG di sekitar lokasi, *hotspot* satelit di kabupaten itu, atau hujan lebat menurut BMKG.

Ambang ini masih hipotesis. Ia baru boleh dipakai sebagai aturan tetap sesudah diuji balik terhadap logbook Pusdalops, dan diperbaiki dari keputusan piket.

## 6.2 Siklus status

![Gambar 6.1. Siklus status sinyal](gbr/status-sinyal.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Tabel 6.1. Status sinyal

| Status | Artinya | Berpindah ke |
| --- | --- | --- |
| Pantau | Sinyal belum memenuhi ambang | Perlu dicek segera, bila ambang terpenuhi |
| Pendukung | Sinyal cocok dengan kejadian di Buku Besar Kejadian | Tetap; dapat memicu notifikasi pembaruan korban |
| Perlu dicek segera | Ambang terpenuhi dan belum cocok dengan kejadian tercatat; notifikasi dikirim | Benar, Salah, atau Ganda, oleh piket |
| Benar | Piket menilai sinyal masuk akal dan menghubungi BPBD | Terkonfirmasi, bila BPBD mengonfirmasi |
| Salah atau Ganda | Piket menilai sinyal keliru atau sama dengan sinyal lain | Selesai; menjadi bahan perbaikan ambang |
| Terkonfirmasi | BPBD atau sumber resmi mengonfirmasi; piket mencatat kejadian di Buku Besar | Selesai |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 6.3 Alur verifikasi

Tidak ada kabar media sosial yang langsung menjadi kejadian resmi. Gambar 6.2 menunjukkan alur keputusan dari satu sinyal sampai tindak lanjutnya.

![Gambar 6.2. Alur keputusan untuk satu sinyal kejadian](gbr/alur-verifikasi.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Piket Pusdalops memeriksa sinyal di layar yang memuat ringkasan, tautan ke kabar aslinya, peta lokasi, dan data alam di sekitarnya. Bila sinyal masuk akal, piket menghubungi BPBD setempat. Kejadian baru hanya dicatat sesudah BPBD atau sumber resmi lain mengonfirmasi. Keputusan piket disimpan di `pmk_keputusan` dan dipakai untuk menguji dan memperbaiki ambang. Verifikasi dikerjakan piket yang sudah bertugas 24 jam, tanpa verifikator tambahan. Status tidak pernah ditulis "padam" atau menyatakan keadaan sudah terkendali oleh mesin.

# BAB 7 Dashboard

## 7.1 Susunan layar

![Gambar 7.1. Sketsa layar dashboard pemantauan](gbr/sketsa-dashboard.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Sketsa menunjukkan susunan, bukan tampilan akhir; tampilan akhir mengikuti token dan komponen sistem desain Centurisk97.

Tabel 7.1. Bagian dashboard

| Bagian | Isi | Sumber data |
| --- | --- | --- |
| Pemilih | Jenis bencana, status, dan rentang waktu | Registri bencana |
| Angka ringkas | Sinyal hari ini, kandidat kejadian baru yang menunggu, sinyal terkonfirmasi, jumlah sumber yang berhasil ditarik | `pmk_sinyal`, `pmk_keputusan`, `pmk_sumber` |
| Peta | Titik per kabupaten berwarna menurut status | `pmk_sinyal` |
| Antrean periksa | Sinyal yang perlu diputuskan, kandidat kejadian baru di atas | `pmk_sinyal` |
| Rincian sinyal | Ringkasan, kabar asli dengan tautan, data alam, tombol keputusan | R2 `pmk/sinyal/<id>.json`, data alam yang ada |
| Rapor sumber | Kabar per sumber, sumber yang gagal atau menunggu izin, waktu tanda hidup terakhir Mac mini, persen sinyal benar per sumber | `pmk_sumber`, `pmk_keputusan`, R2 `pmk/hidup.json` |
| Peringatan kesehatan | Banner bila tanda hidup lebih tua dari 30 menit atau penggolongan sedang memakai lapis cadangan | R2 `pmk/hidup.json`, `pmk_sumber` |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 7.2 Rute Worker

Tabel 7.2. Rute yang diusulkan

| Rute | Gunanya | Hak |
| --- | --- | --- |
| `GET /api/pmk/sinyal` | Daftar sinyal dengan pemilih | Sesi staf |
| `GET /api/pmk/sinyal/:id` | Rincian satu sinyal dari R2 | Sesi staf |
| `POST /api/pmk/sinyal/:id/keputusan` | Menyimpan keputusan piket | Sesi staf piket |
| `GET /api/pmk/sumber` | Rapor sumber dan status tanda hidup | Sesi staf |
| `POST /api/pmk/ingest` | Menerima sinyal, ringkasan status sumber, dan tanda hidup dari Mac mini | Kunci pipeline |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB. Semua rute ditinjau perlindungannya sebelum terbit. Rute ingest hanya menerima sinyal dan ringkasan, tidak menerima kabar per butir.

# BAB 8 Notifikasi

## 8.1 Aturan kirim

Notifikasi WhatsApp khusus untuk kandidat kejadian baru, supaya jarang dan penting. Kabar tentang kejadian yang sudah tercatat cukup tampil di dashboard sebagai kabar pendukung.

Tabel 8.1. Aturan kirim notifikasi

| Aturan | Isi |
| --- | --- |
| Kapan dikirim | Sinyal berpindah ke status "perlu dicek segera" dan tidak cocok dengan kejadian di Buku Besar Kejadian |
| Pengecualian | Sinyal "pendukung" yang menyebut korban jiwa atau pengungsian yang belum ada di Buku Besar, paling banyak sekali per 6 jam per kejadian |
| Penerima | Piket Pusdalops yang sedang bertugas, dari daftar piket yang dikelola staf. BPBD dan pimpinan tidak menerima notifikasi dari sinyal yang belum diperiksa |
| Sekali per kejadian | Kandidat yang sama tidak dikirim ulang; kabar baru hanya menambah isi dashboard |
| Batas kirim | Paling banyak 10 notifikasi per jam; sisanya digabung menjadi satu pesan ringkasan |
| Pengingat | Notifikasi yang belum diputuskan dalam 30 menit diingatkan sekali ke piket yang sama |
| Isi | Jenis bencana, kabupaten, jumlah sumber, waktu kabar pertama, ada tidaknya data alam yang cocok, dan tautan ke rincian sinyal; tanpa nama akun dan tanpa isi kabar asli |
| Jalur | Baris baru di antrean kirim bot WhatsApp yang sudah ada di Mac mini, jenis pesan baru untuk pemantauan kabar; id baris antrean dicatat di `pmk_notif` |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 8.2 Contoh pesan

> Kandidat kejadian baru: banjir, Kabupaten Bekasi, Jawa Barat. Empat sumber berdiri sendiri sejak 14.20 WIB, dua di antaranya video dari lokasi. Data alam: hujan lebat menurut BMKG. Belum ada di Buku Besar Kejadian. Periksa di dashboard: tautan rincian sinyal.

> Pembaruan kejadian tercatat: gempa, Kabupaten Nias Selatan. Kabar dari tiga sumber menyebut korban jiwa yang belum tercatat di Buku Besar Kejadian. Periksa di dashboard: tautan rincian sinyal.

Pengecualian korban jiwa dan pengungsian dibuat karena kabar itu dapat mengubah tingkat penanganan kejadian yang sudah tercatat, dan sering muncul di media sosial lebih dulu daripada pemutakhiran laporan resmi.

# BAB 9 Ketahanan dan Pemantauan Kesehatan

## 9.1 Lapis cadangan

Sistem dirancang supaya tidak ada satu kegagalan yang membuat kabar hilang atau pemantauan berhenti diam-diam.

![Gambar 9.1. Lapis cadangan penggolongan, penarik, dan pemantau](gbr/cadangan.png)

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Tabel 9.1. Lapis cadangan

| Bagian | Bila gagal | Cadangan |
| --- | --- | --- |
| Model utama | Penyedia lambat, galat, atau saldo habis | Model kedua dari pembuat lain lewat OpenRouter |
| Model kedua | Ikut gagal | Model lokal di Mac mini, sekitar 8 miliar parameter |
| Model lokal | Mac mini sedang sibuk membuat laporan harian | Kabar tampil dengan golongan dari penyaring kata saja, ditandai "belum digolongkan model", lalu digolongkan ulang saat model kembali |
| Penarik di Mac mini | Mac mini mati atau internet kantor putus | GitHub Actions menarik berita tiap jam sebagai cadangan, gratis karena repositori publik; sumber media sosial menunggu Mac mini kembali |
| Mac mini rusak atau hilang | Arsip kabar di Mac mini ikut hilang | Salinan kabar bersih per jam di R2 privat (30 hari); sinyal dan keputusan piket sudah di D1 |
| Pemantau kesehatan | Penarik berhenti tanpa galat | Tanda hidup ke R2 tiap putaran; pemeriksa di GitHub Actions gagal bila tanda hidup lebih tua dari 30 menit |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## 9.2 Tanda hidup dan pemeriksa

Tiap putaran selesai, Mac mini menulis tanda hidup ke R2 (`pmk/hidup.json`) lewat rute ingest. Pemeriksa terjadwal di GitHub Actions membaca tanda hidup itu dan menyatakan pekerjaannya gagal bila lebih tua dari 30 menit. Kegagalan pekerjaan terjadwal membuat GitHub mengirim surel ke pemilik repositori, sehingga tidak ada layanan pemantau tambahan yang dibayar. Dashboard menampilkan peringatan yang sama berdasarkan berkas tanda hidup. Pemeriksa tidak memakai kunci tulis apa pun dan hanya membaca tanda hidup.

Selama Mac mini mati, cadangan GitHub Actions tetap menarik berita tiap jam. Sinyal dari cadangan ditandai berasal dari berita saja, sehingga piket tahu bahwa Instagram, Threads, Facebook, dan TikTok belum terbaca. Sesudah Mac mini kembali, penarik melanjutkan dari waktu tarik terakhir dan menggolongkan ulang kabar yang belum digolongkan model.

# BAB 10 Perlindungan Data, Kunci Akses, dan Biaya

## 10.1 Perlindungan data

1. Kabar mentah hanya di basis data berkas di Mac mini; kabar bersih di Mac mini dan salinan per jamnya di R2 privat. Keduanya dihapus sesudah 30 hari.
2. Kabar per butir tidak pernah dikirim ke repositori publik atau D1. Cloudflare hanya menerima sinyal, keputusan piket, ringkasan status sumber, ringkasan sinyal dan salinan kabar bersih di R2 privat, serta tanda hidup.
3. Tabel olahan menyimpan sidik akun satu arah, bukan nama akun. Dashboard menampilkan tautan ke kabar asli, bukan salinan nama atau foto akun. Ringkasan di R2 memuat teks pendek dan tautan tanpa nama akun.
4. Kabar yang dikirim ke model bahasa tidak memuat nama akun dan tautan, dan penyedia dibatasi pada yang tidak memakai data untuk pelatihan. Bila pimpinan tidak mengizinkan teks kabar keluar sama sekali, model lokal di Mac mini menjadi model utama dengan akibat penggolongan lebih lambat dan lebih sering keliru.
5. Tidak ada data kabar warga di `public/`. Rekap yang keluar dari sistem hanya berisi angka per kabupaten.
6. Penarik halaman publik tidak login, tidak mengakali verifikasi, dan berhenti bila diminta login. Layanan penarik pihak ketiga tidak dipakai.
7. Notifikasi dan dashboard tidak memuat nama akun warga.

## 10.2 Kunci akses

Kunci akses Meta dan OpenRouter hanya ada di berkas lingkungan di Mac mini dan di rahasia sistem (rahasia GitHub Actions dan Worker). Kunci tidak pernah ditulis di berkas yang dilacak git, tidak masuk log, dan tidak dikirim ke model bahasa. Kunci pipeline untuk rute ingest dibedakan dari kunci penyedia dan dapat diganti tanpa mengubah kode. Berkas lingkungan di Mac mini hanya dapat dibaca akun pengguna yang menjalankan penarik.

## 10.3 Pengendalian biaya

1. Penyaring kata membuang kabar tak relevan sebelum penggolongan, sehingga model hanya membaca sekitar 3.000 kabar per hari dari sekitar 20.000 kabar mentah (perkiraan).
2. Kabar dikirim berkelompok 20 per permintaan.
3. Saldo OpenRouter diisi prabayar Rp150 ribu per bulan, sehingga tagihan tidak melampaui saldo. Bila saldo habis, penggolongan pindah ke model lokal tanpa biaya.
4. Biaya rutin sekitar Rp113 ribu per bulan, ditambah sekitar Rp178 ribu sekali di awal untuk uji balik pemilihan model; rinciannya di Lampiran A. Tidak ada server virtual, Cloudflare berbayar, penarik pihak ketiga, atau verifikator tambahan.
5. Dashboard menampilkan perkiraan pemakaian saldo bulan berjalan untuk staf Pusdatinkom.

# BAB 11 Ukuran Keberhasilan

Tabel 11.1. Ukuran keberhasilan

| Ukuran | Cara menghitung | Sumber data |
| --- | --- | --- |
| Persen sinyal benar | Keputusan benar dibagi semua keputusan, per sumber, per jenis bencana, dan per model bahasa | `pmk_keputusan`, `pmk_sinyal` |
| Kejadian yang tertangkap | Kejadian di logbook Pusdalops yang muncul sebagai sinyal | Uji balik terhadap logbook |
| Jam lebih awal | Selisih waktu kabar pertama dan waktu kejadian masuk logbook | `pmk_sinyal`, logbook |
| Jeda sampai diperiksa | Selisih waktu notifikasi dan keputusan piket | `pmk_notif`, `pmk_keputusan` |
| Beban notifikasi | Jumlah notifikasi per hari | `pmk_notif` |
| Kesehatan sumber | Persen siklus berhasil per sumber, dan jumlah kali tanda hidup melewati 30 menit | `pmk_sumber`, R2 `pmk/hidup.json` |
| Pemakaian lapis cadangan | Persen kabar yang digolongkan model kedua, model lokal, atau penyaring kata saja | Tabel `kabar` di Mac mini (kolom `model`), diringkas ke `pmk_sumber` |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

Ketepatan diukur dari keputusan piket yang tersimpan otomatis dan dari uji balik berita arsip terhadap logbook, tanpa pelabelan data terpisah. Ukuran ini tampil di rapor sumber dan dipakai untuk memperbaiki ambang sinyal, daftar tagar, perintah penggolongan, dan pilihan model.
