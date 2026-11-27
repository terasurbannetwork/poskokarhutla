# KEAMANAN-PRIVASI: Pantau Kabar

## Fakta awal

Repo ini publik. Apa pun yang dilacak git terbaca siapa saja. Karena itu kabar per butir, nama akun, isi unggahan, kunci, dan nomor tidak pernah masuk repo. Modul ini membaca kabar yang sudah publik di sumbernya, tetapi mengumpulkan dan menyusunnya menjadi daftar sinyal per kabupaten menciptakan sebuah data baru yang hanya untuk staf.

## Jenis data dan tempatnya

| Data | Sifat | Tempat | Lama simpan |
| --- | --- | --- | --- |
| Kabar mentah per butir (teks sampai 1.000 huruf, tautan, waktu, `akun_sidik`) | publik di sumber; terkumpul jadi data pribadi bila memuat nama atau foto | basis data berkas Mac mini saja | 30 hari |
| Kabar bersih per butir | sama, tanpa nama akun | Mac mini; salinan per jam di R2 privat `pmk/kabar/` tanpa `akun_sidik` | 30 hari (aturan siklus hidup R2) |
| `akun_sidik` | sidik satu arah nama akun | Mac mini saja; tidak dikirim ke R2, D1, atau model | 30 hari |
| Sinyal (jenis, kabupaten, jumlah sumber, status) | turunan, bukan data pribadi | D1 `pmk_sinyal`; ringkasan lengkap di R2 `pmk/sinyal/` | D1 selama dibutuhkan untuk rapor ketepatan; R2 90 hari (Q3 bawaan), terkonfirmasi selama kejadiannya terbuka |
| Keputusan piket | data kerja staf | D1 `pmk_keputusan`, hanya menambah; menyimpan id akun staf, bukan nama | selama dibutuhkan untuk uji ambang; ditinjau tahunan |
| Notifikasi terkirim | data kerja | D1 `pmk_notif` | selama sinyalnya disimpan |
| Ringkasan status sumber | teknis | D1 `pmk_sumber` | satu baris per sumber, ditimpa |
| Tanda hidup | teknis | R2 `pmk/hidup.json` | ditimpa |
| Kunci akses | rahasia | berkas lingkungan Mac mini dan rahasia sistem | sampai diganti |
| Data contoh prototipe | rekaan | `public/bnpb/pantau_kabar_contoh.js`, ditahan `.assetsignore` | sampai prototipe diganti |

Tidak ada data kabar di `public/`, di repo, atau di D1 per butir. Rekap yang keluar dari sistem hanya berisi angka per kabupaten.

## Dasar hukum dan prinsip PDP (UU 27/2022)

1. **Pembatasan tujuan.** Kabar dikumpulkan hanya untuk mendeteksi kejadian bencana yang butuh pemeriksaan piket. Tidak untuk menganalisis opini publik, menilai lembaga, atau memantau orang (di luar lingkup blueprint 1.2).
2. **Minimisasi.** Hanya teks kabar (paling panjang 1.000 huruf), tautan, waktu, dan sidik akun. Nama akun, foto, dan identitas tidak disimpan. Sidik dipakai hanya untuk menghitung sumber yang berdiri sendiri.
3. **Pembatasan penyimpanan.** 30 hari untuk kabar; sinyal sesuai tabel di atas. Pemangkasan harian otomatis, diuji.
4. **Keamanan.** Hak per peran, token mesin, R2 privat, tanpa bocor ke repo publik (bagian di bawah).
5. **Transparansi.** Halaman Docs `/docs` (paket `docs-situs`) menjelaskan metode secara umum tanpa angka pengaman penyalahgunaan; belum ada halaman publik khusus sampai pemilik memutuskan.
6. **Hak pemilik data.** Permintaan penghapusan satu unggahan dilayani dengan menghapus baris di Mac mini dan berkas jam terkait di R2; prosedur dicatat di KB-02. Karena kabar dihapus otomatis 30 hari, paparan terbatas.
7. **Data anak dan korban.** Teks yang menyebut korban dan pengungsi hanya diproses sebagai tanda `korban_disebut` dan `pengungsian_disebut`; identitas korban tidak diekstrak dan tidak ditulis di notifikasi atau dashboard.

Penilaian dampak pelindungan data pribadi (DPIA) singkat ditulis sebelum penarik Meta dinyalakan (tiket KB-11); itu syarat tambahan di luar Q2.

## Matriks hak

| Peran | Dashboard dan rute baca | Tulis keputusan | Lihat biaya dan saldo | Kelola daftar tagar, kueri, halaman Facebook | Kelola kunci dan jadwal |
| --- | --- | --- | --- | --- | --- |
| `pusdalops` (piket) | ya | ya | tidak | tidak | tidak |
| `koordalops` | ya | tidak | tidak | tidak | tidak |
| `pimpinan` | ya | tidak | tidak | tidak | tidak |
| Pemirsa baca saja bertab `pusdalops` | ya, tombol tulis disembunyikan (`html[data-baca-saja]`) dan Worker menolak tulis | tidak | tidak | tidak | tidak |
| Staf Pusdatinkom (peran ditetapkan di KB-05) | ya | tidak (D10: tulis keputusan hanya piket) | ya | ya, lewat berkas daftar di repo (bukan layar) | tidak |
| Admin sistem | lewat Mac mini dan konsol | tidak lewat layar | ya, di konsol penyedia | ya | ya |
| BPBD, akun instansi, tamu, publik | tidak | tidak | tidak | tidak | tidak |
| Mesin (Mac mini, Actions) | tidak | tidak | tidak | tidak | hanya `POST /api/pmk/ingest` dan `POST /api/pmk/arsip` (token mesin) dan `GET /api/pmk/hidup` (token baca) |

Rujukan: `PERAN_DALOPS = ["pusdalops", "koordalops", "pimpinan"]` (`src/gerbang_halaman.js:11`). Menu bukan penjaga hak; semua rute menjaga dirinya sendiri di Worker (AGENTS 2.49). Halaman tidak mengungkap keberadaan sinyal kepada akun tanpa hak (respons 401 atau 403 tanpa isi).

## Yang dikirim ke penyedia model

| Dikirim | Tidak dikirim |
| --- | --- |
| teks kabar (sampai 1.000 huruf) dan nama wilayah dari penentu wilayah, 20 kabar per permintaan | nama akun, `akun_sidik`, tautan, foto, waktu persisnya selain jam, kunci |

Penyedia dibatasi pada yang tidak memakai data untuk pelatihan lewat pengaturan permintaan, dan pengaturan itu diperiksa uji (`RENCANA-UJI` S5). Kunci OpenRouter tidak tampil di log. Bila pimpinan melarang teks kabar keluar sama sekali, model lokal menjadi lapis utama dengan akibat penggolongan lebih lambat dan lebih sering keliru (blueprint 10.1). **[BAWAAN SEMENTARA]** sampai Q2 dijawab, tidak ada teks kabar yang dikirim ke penyedia luar; lapis lokal dan penyaring kata yang berjalan.

## Penarik: batas yang dijaga

1. Hanya jalur resmi atau halaman publik: RSS, Google News RSS, GDELT, API Meta dengan izin, halaman tagar TikTok publik (D1).
2. Tanpa login, tanpa akun samaran, tanpa mengakali verifikasi atau CAPTCHA. Halaman yang meminta login dicatat gagal dan dilewati.
3. Tanpa grup Facebook, tanpa akun privat, tanpa pesan pribadi. Halaman BPBD dan pemerintah daerah tidak dipantau (K4).
4. Tanpa layanan penarik pihak ketiga (K2).
5. Instagram, Threads, dan Facebook tidak berjalan sebelum izin Meta ada (Q2). Syarat dan jatah platform dibaca ulang saat tiket dikerjakan; angka jatah di blueprint bertanda belum terverifikasi.
6. Hak cipta berita: hanya judul, cuplikan pendek, media, jam, tautan. Tanpa gambar dan tanpa salinan artikel.

## Keamanan teknis

| Permukaan | Aturan |
| --- | --- |
| Rute `/api/pmk/*` | hak dicek sebelum D1 dan R2 disentuh; respons `Cache-Control: no-store`; tanpa cookie pada ingest; badan dibatasi ukuran; bentuk divalidasi |
| Token mesin | `PMK_TOKEN` bukan kunci penyedia; dapat diganti tanpa mengubah kode; dibandingkan dengan perbandingan waktu konstan; percobaan salah dibatasi laju |
| Token baca | `PMK_BACA_TOKEN` hanya membaca `GET /api/pmk/hidup`, tidak menulis apa pun |
| Ingest | hanya sinyal, ringkasan sumber, dan tanda hidup; tolak badan yang memuat bidang `teks` per butir atau `akun_sidik` |
| Keluaran layar | teks dari data lewat `textContent`; tautan hanya `http:` atau `https:` dengan `rel="noopener noreferrer"`; tanpa `innerHTML` dari data |
| CSP | tanpa gaya inline dan tanpa skrip inline (aturan layar `bnpb`) |
| Berkas lingkungan Mac mini | izin baca hanya akun penjalan; tidak dilacak git; contoh `.env.contoh` tanpa nilai |
| R2 | privat; tidak ada URL publik; Worker satu-satunya pembaca |
| Log | tanpa kunci, tanpa teks kabar, tanpa nama akun; hanya hitungan dan galat singkat |
| Prototipe | `public/bnpb/pantau_kabar.*` ditahan lewat `public/.assetsignore` sampai rute dan hak siap (KB-05); data contoh tanpa nama orang atau akun |
| Pemeriksa Actions | tanpa kunci tulis; hanya baca tanda hidup |
| Model lokal | tidak membuka port keluar; hanya dipanggil proses penggolong lokal |

## Pemakaian yang dilarang

Tidak membuat daftar akun, tidak melacak orang, tidak menganalisis sentimen, tidak menilai kinerja lembaga dari jumlah kabar, tidak mengirim notifikasi ke BPBD, pimpinan, atau publik dari sinyal yang belum diperiksa (blueprint 1.2). Jumlah kabar tidak dipakai menentukan prioritas bantuan (D12). Mesin tidak pernah menulis "padam", "terkendali", atau kata larangan status yang dijaga gerbang repo. Sinyal tidak membuat, mengubah fase, atau menutup kejadian (D8).

## Risiko dan penahan

| Risiko | Penahan |
| --- | --- |
| Kabar warga tersimpan lebih lama dari perlu | pemangkasan harian 30 hari; uji pemangkasan |
| Nama akun bocor ke D1, R2, layar, atau model | tidak pernah disimpan di luar `akun_sidik` Mac mini; ingest dan arsip menolak bidang itu; uji skema keluaran |
| Kabar palsu atau rekayasa memicu notifikasi | status "perlu dicek segera" butuh tiga sumber berdiri sendiri atau media berita plus data alam; notifikasi hanya ke piket; keputusan manusia; kejadian resmi hanya dari konfirmasi BPBD |
| Piket kebanjiran notifikasi | batas 10 per jam, sekali per kejadian, penggabungan |
| Kunci tercecer | berkas lingkungan di luar repo; pemindai rahasia repo; token dapat diganti |
| Mac mini mati diam-diam | tanda hidup 30 menit dan pemeriksa Actions; banner di dashboard |
| Kabar dari cadangan dianggap lengkap | sinyal berpenanda `dari_cadangan`; banner "media sosial belum terbaca" |
| Penyedia model memakai data untuk pelatihan | pengaturan permintaan dibatasi, diuji; teks tanpa identitas; lapis lokal tersedia |
| Pelanggaran syarat platform | jalur resmi saja; tidak ada penarik berlogin; DPIA dan izin Meta sebelum menyalakan (KB-11) |
| Prototipe terbit tanpa penjaga hak | `.assetsignore` dan gerbang uji N10; entri registri hanya sesudah KB-05 |
| Angka sinyal dibaca sebagai angka kejadian resmi | label "sinyal belum diperiksa", pil status, kejadian resmi hanya dari Buku Besar |
| Keputusan piket dihapus atau diubah | tabel hanya menambah; tanpa `UPDATE` dan `DELETE` di kode; diuji |
| Jumlah kabar dibaca sebagai ukuran tingkat bencana | tidak ada penjumlahan lintas sumber yang tampak setara; label per sumber; tidak dipakai untuk prioritas |

## Repo publik dan sebutan data

Berkas paket ini, prototipe, dan uji tidak memuat nama orang, nomor, surel, kunci, atau akun nyata. Contoh kabupaten dan jenis bencana rekaan. Berkas daftar tagar dan halaman Facebook (`scripts/pantau_kabar/daftar/`) memuat nama halaman publik media; sebelum di-commit diperiksa bahwa tidak memuat akun pribadi atau kontak. Bila daftar halaman dianggap sensitif, ia disimpan di luar repo dan hanya templat kosong yang dilacak (keputusan saat KB-11).
