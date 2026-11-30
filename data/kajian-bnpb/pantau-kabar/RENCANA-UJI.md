# RENCANA-UJI: Pantau Kabar

Tiga kelompok uji. Kelompok P menguji pipeline Mac mini tanpa jaringan dan tanpa kunci; fixture dibuat di dalam uji. Kelompok W menguji rute Worker dan migrasi. Kelompok N menguji layar dengan `node:test`, hanya mengimpor fungsi murni dari `public/bnpb/pantau_kabar.js` (tanpa DOM). Kelompok S menguji keamanan dan privasi. Uji balik model (kelompok U) bukan uji otomatis harian; ia dijalankan sekali per pemilihan model dan diulang tiap tiga bulan.

Kriteria lulus di dokumen ini dikunci sebelum uji dijalankan dan tidak diubah sesudah melihat hasil (aturan repo untuk model berpil hipotesis).

## Perintah bukti

| Perintah | Menguji |
| --- | --- |
| `node --test tests/pantau-kabar/*.test.mjs` | uji layar N, uji skema dan keamanan S yang berupa berkas, uji kontrak P yang berupa keluaran JSON |
| `python3 -I scripts/pantau_kabar/uji.py` | uji pipeline P (stdlib, tanpa jaringan) |
| `node --test tests/warga/pantau_kabar*.test.mjs` atau `npm run uji:warga` | uji Worker dan migrasi W |
| `npm run uji:agen` | gerbang paket modul, ilmu agent, peta situs, token warna, tanpa kesimpulan, kartu standar |
| `node --test tests/agen/gerbang-token-warna.test.mjs` | tidak ada literal warna baru di `pantau_kabar.css` |
| `python3 -I scripts/pantau_kabar/uji_balik.py --model <nama>` | kelompok U (manual, butuh kunci dan arsip) |

Gerbang yang wajib hijau sebelum push: `node --test tests/pantau-kabar/*.test.mjs`, `python3 -I scripts/pantau_kabar/uji.py`, `npm run uji:agen`, `npm run uji:warga` (untuk tiket yang menyentuh Worker).

## Uji pipeline (P)

| No | Kasus | Harapan |
| --- | --- | --- |
| P1 | Dua kabar dari portal berbeda dengan judul sama setelah normalisasi (ALGORITMA 2.1) | satu baris di `kabar`; kabar kedua dibuang sebagai dobel dan `n_sumber` tidak bertambah |
| P2 | Kabar dengan `id` sama dimasukkan dua kali | satu baris; pencacah duplikat naik |
| P3 | Kabar "banjir diskon besar" dan kabar lebih tua dari 48 jam | dibuang saringan; pencacah buangan naik |
| P4 | Kabar menyebut kabupaten dan provinsi | `kab` terisi lewat penentu wilayah yang ada; tanpa kabupaten tetap disimpan tanpa `kab` |
| P5 | `akun_sidik` untuk dua nama akun sama dan satu berbeda | dua sidik sama, satu beda; nama akun tidak muncul di kolom mana pun |
| P6 | Pemangkasan dengan kabar 29 dan 31 hari | hanya yang 31 hari dihapus; `status_sumber` dipangkas pada jangka sama |
| P7 | Penarik sumber gagal (galat jaringan buatan) | baris `status_sumber` `berhasil = 0` dengan galat singkat; sumber lain tetap berjalan; tidak ada 0 palsu di jumlah |
| P8 | Dua putaran sumber yang sama berjalan bersamaan | yang kedua berhenti karena kunci berkas |
| P9 | Penggolong menerima 20 kabar dan mengembalikan JSON valid | kolom Tabel 5.2 blueprint terisi; `model` berisi nama model |
| P10 | Model utama galat, model kedua galat, model lokal tidak tersedia | kabar tetap tersimpan, `model = "penyaring_kata"`, `digolongkan = 0`, tanda "belum digolongkan model"; tidak ada kabar dibuang |
| P11 | Model kembali sesudah P10 | kabar `digolongkan = 0` digolongkan ulang pada putaran berikutnya |
| P12 | Saldo model habis (respons buatan) | pindah ke model lokal; tidak ada panggilan ke layanan berbayar lain |
| P13 | Permintaan ke model | badan permintaan tidak memuat nama akun, `akun_sidik`, tautan; berisi teks dan wilayah saja |
| P14 | Tiga kabar jenis dan kabupaten sama dalam 3 jam dari tiga `akun_sidik` berbeda | satu sinyal, `n_sumber = 3`, status `perlu` |
| P15 | Tiga kabar dari satu `akun_sidik`, atau dua kabar dengan satu hanya membagikan ulang | `n_sumber` menghitung sumber berdiri sendiri; tidak `perlu` |
| P16 | Satu kabar media berita plus data alam cocok (gempa, hotspot, hujan lebat) | status `perlu` lewat syarat kedua |
| P17 | Kabar berjarak lebih dari 3 jam dan sinyal lama masih menunggu piket | kabar menambah sinyal lama (bukan sinyal baru) |
| P18 | Sinyal cocok dengan kejadian di Buku Besar (keluaran `pasang.py` buatan) | status `pendukung`; tidak ada notifikasi `baru` |
| P19 | Sinyal baru tanpa kejadian cocok | `kejadian_id = null`; notifikasi `baru` dibuat sekali |
| P20 | Sinyal `pendukung` menyebut korban jiwa yang belum ada di Buku Besar, dua kali dalam 6 jam | satu notifikasi `pembaruan_korban` |
| P21 | 15 sinyal baru dalam satu jam | 10 notifikasi terkirim, sisanya satu pesan `ringkasan` |
| P22 | Sinyal `perlu` belum diputuskan 31 menit | satu pengingat; tidak dua |
| P23 | Isi pesan notifikasi | memuat jenis, kabupaten, jumlah sumber, waktu pertama, ada tidaknya data alam, tautan rincian; tidak memuat nama akun atau isi kabar asli; tidak memuat kata larangan status atau "padam" |
| P24 | Q1 belum dijawab (daftar penerima kosong) | tidak ada baris `wa_antre`; notifikasi tampil di keluaran dashboard sebagai "akan dikirim" |
| P25 | Pengirim ke Worker | badan hanya sinyal, ringkasan sumber, dan tanda hidup; tidak ada bidang `teks` per butir atau `akun_sidik` |
| P26 | Tanda hidup | ditulis tiap putaran; berisi waktu selesai dan jumlah sumber berhasil dan total |
| P27 | Keluaran deterministik | dua kali jalan dengan `--kini` dan masukan sama menghasilkan byte sama |
| P28 | Penarik Meta tanpa token | berhenti dengan status "menunggu izin", bukan galat dan bukan 0 |
| P29 | Penarik Instagram melebihi jatah 30 tagar unik per 7 hari | tagar ke-31 tidak diminta; galat jatah tercatat |
| P30 | Penarik TikTok bertemu halaman login | tagar itu dicatat gagal dan dilewati; tidak ada percobaan mengakali |
| P31 | Daftar halaman Facebook memuat halaman BPBD atau pemerintah daerah | ditolak pemeriksa daftar (K4) |
| P32 | Pemeriksa daftar tagar dan halaman | tidak ada akun pribadi atau kontak di berkas daftar |
| P33 | Kabar `x` tidak ada penarik | sumber `x` tidak ada di rapor sampai Q6 dijawab |
| P34 | Ringkasan kandidat kejadian baru | hanya merangkum kabar yang ada di sinyal; tidak ada angka dari luar |

## Uji Worker dan migrasi (W)

| No | Kasus | Harapan |
| --- | --- | --- |
| W1 | Migrasi dijalankan dua kali | tidak gagal, tidak ada duplikat (idempoten) |
| W2 | Migrasi memuat `ALTER`, `DROP`, atau trigger | tidak ada (diperiksa `migrasi-idempoten`) |
| W3 | `GET /api/pmk/sinyal` tanpa sesi | 401, tanpa isi |
| W4 | Sesi `pusdalops`, `koordalops`, `pimpinan` | 200 untuk ketiganya; 401 atau 403 untuk sesi instansi, BPBD, dan tamu |
| W5 | Daftar sinyal dengan filter | `LIMIT` berlaku; urutan `perlu` dulu; memakai indeks (rencana kueri diperiksa) |
| W6 | `GET /api/pmk/sinyal/:id` dengan berkas R2 hilang | 200 dengan catatan "rincian belum tersedia", bukan 500 |
| W7 | `POST .../keputusan` oleh `pusdalops` | baris `pmk_keputusan` bertambah dan `pmk_sinyal.status` berubah dalam satu `batch` |
| W8 | `POST .../keputusan` oleh `koordalops`, `pimpinan`, dan pemirsa baca saja | 403; tidak ada baris baru |
| W9 | Dua keputusan pada sinyal sama | dua baris; tidak ada yang tertimpa |
| W10 | Kode memuat `UPDATE` atau `DELETE` pada `pmk_keputusan` | tidak ada (uji pindai kode) |
| W11 | Badan keputusan tidak valid (nilai di luar daftar, catatan lebih dari 300 huruf) | 400 |
| W12 | `POST /api/pmk/ingest` tanpa token, token salah, token benar, token benar dengan cookie sesi | 401, 401, 200, 400 |
| W13 | Ingest sinyal ke D1 memuat bidang `teks` per butir atau `akun_sidik` | ditolak 400 (aturan ini hanya untuk ingest ke D1) |
| W14 | Ingest sinyal yang sama dua kali | idempoten; satu baris |
| W15 | Ingest badan melebihi batas ukuran | 413 |
| W16 | `GET /api/pmk/hidup` dengan token baca | hanya `{selesai}`; token tulis atau tanpa token ditolak 401 |
| W17 | Kolom biaya di `GET /api/pmk/sumber` | hanya untuk peran yang ditetapkan; lainnya tidak memuat kolom itu |
| W18 | Semua respons rute | header `Cache-Control: no-store` |
| W19 | Entri registri `/bnpb/pantau-kabar` di `src/peta_situs.js` dan `HTML_RUTE` | ada sesudah KB-05 dan tidak ada sebelumnya; gerbang `tests/agen/gerbang-peta-situs.test.mjs` hijau |
| W20 | Sinyal `terkonfirmasi` dan siklus hidup R2 | berkas sinyal terkonfirmasi tidak ikut penghapusan 90 hari selama kejadiannya terbuka |
| W21 | `POST /api/pmk/arsip` tanpa token, token salah, token benar, token benar dengan cookie sesi | 401, 401, 200, 400 |
| W22 | `POST /api/pmk/arsip` dengan jalur di luar `pmk/kabar/` dan `pmk/sinyal/`, atau badan memuat nama akun atau `akun_sidik` | ditolak 400; tidak ada tulisan ke R2 |
| W23 | Arsip berkas yang sama dua kali; badan melebihi batas | idempoten per jalur; 413 untuk badan berlebih; tidak ada baris D1 yang tertulis |
| W24 | Daftar kabar di `pmk/sinyal/<id>.json` sesudah 30 hari | daftar kabar dibuang dari berkas; ringkasan dan angka tetap sampai 90 hari (Q3) atau selama kejadian terbuka bagi sinyal terkonfirmasi |

## Uji layar (N)

| No | Kasus | Harapan |
| --- | --- | --- |
| N1 | `susunAntrean(sinyal)` dengan status campuran | kandidat kejadian baru dulu, lalu `perlu`, lalu `pantau`; urutan waktu menurun dalam kelompok |
| N2 | Saring jenis, status, rentang | hanya mengganti `hidden`; jumlah baris sesuai; tidak merender ulang daftar |
| N3 | `angkaRingkas(sinyal, sumber)` dengan sumber belum tersambung | angka itu bernilai `null` dan tampil "belum tersambung"; bukan 0 |
| N4 | `angkaRingkas` dengan nol sinyal pada rentang | 0 hanya untuk jumlah yang sungguh nol; keterangan "Belum ada sinyal pada rentang ini" |
| N5 | Status ke pil | tiap status memetakan ke token warna `.pk-pil` pada tabel DESIGN-SYSTEM (kandidat baru `--bad`, benar `--warn`, pantau `--kat-lain`, pendukung `--info`, terkonfirmasi `--ok`, salah dan ganda `--ink2`); status tak dikenal jatuh ke `.dt-pil-netral` dengan teks "tidak dikenal", bukan galat |
| N6 | Tautan `javascript:` pada kabar | tampil sebagai teks, bukan `<a>` |
| N7 | Teks kabar berisi HTML | tampil sebagai teks (lewat `textContent`) |
| N8 | `teksRincian(sinyal)` | tanpa titik tengah, tanpa tanda pisah panjang, tanpa kata larangan status, tanpa "padam" atau "terkendali" |
| N9 | Banner kesehatan | muncul bila tanda hidup lebih tua dari 30 menit atau `dari_cadangan` atau ada kabar `penyaring_kata`; tidak muncul bila sehat |
| N10 | Prototipe dan `public/.assetsignore` | selama KB-05 belum selesai, `.assetsignore` memuat `bnpb/pantau_kabar.*` dan `bnpb/pantau_kabar_contoh.js`; sesudahnya uji ini diganti uji W19 |
| N11 | Prototipe | tidak memanggil `fetch` ke `/api/` (pindai berkas); label "Pratinjau, data contoh" ada di HTML atau JS |
| N12 | Data contoh | tanpa nama orang, nomor, surel, `@akun`, atau kunci (pola pindai) |
| N13 | `pantau_kabar.css` | tidak ada literal warna (`#`, `rgb(`, `hsl(`, `oklch(` di luar fungsi `color-mix` yang memakai `var()`) dan tidak ada deklarasi properti kustom bernada baru; gerbang token warna hijau |
| N14 | Kepala kartu | berupa nama seksi; tanpa `.hl`; tanpa kaki Sumber (gerbang `gerbang-tanpa-kesimpulan` dan `gerbang-kartu-std`) |
| N15 | Rapor ketepatan dengan keputusan kurang dari ambang | menampilkan "belum cukup keputusan"; pil `Hipotesis` pada ambang |
| N16 | Akun baca saja | tombol keputusan tidak tampil (`data-baca-saja`) |
| N17 | Rincian dengan daftar kabar kosong | "Belum ada kabar pada sinyal ini" dan tidak ada angka 0 |
| N18 | Tampilan 360 px dan 1280 px | tanpa geser horizontal halaman; tangkapan layar dilampirkan di tiket |
| N19 | Tema gelap | teks terbaca (kontras diperiksa pada tangkapan layar dua tema) |
| N20 | Klik baris antrean | tanda terpilih tampil sebelum rincian dirender; tinjau INP lewat `inp-reviewer` |

## Uji keamanan dan privasi (S)

| No | Kasus | Harapan |
| --- | --- | --- |
| S1 | Pindai repo untuk `OPENROUTER`, `PMK_TOKEN`, `PMK_BACA_TOKEN`, garam sidik, dan pola kunci | tidak ada nilai; hanya nama variabel di dokumentasi dan kode pembaca lingkungan |
| S2 | `public/` dan repo | tidak ada berkas `kabar*.json`, `pmk*` data, atau basis `.sqlite` yang dilacak |
| S3 | `.gitignore` | memuat jalur basis data dan berkas lingkungan Mac mini |
| S4 | Keluaran pengirim ke R2 | tanpa nama akun dan tanpa `akun_sidik` |
| S5 | Permintaan ke penyedia model | berisi pengaturan yang membatasi penyedia pada yang tidak memakai data untuk pelatihan |
| S6 | Log pipeline | tidak memuat kunci, teks kabar, atau nama akun |
| S7 | Notifikasi dan layar | tidak memuat nama akun, foto, atau isi kabar asli (notifikasi) |
| S8 | Penarik | tidak ada kode yang memakai kredensial login pengguna atau menyetel agen peramban untuk menyamar; berhenti bila diminta login |
| S9 | Daftar halaman Facebook | tidak memuat BPBD atau pemerintah daerah; tidak memuat grup |
| S10 | Pemangkasan | basis dan salinan R2 tidak memuat kabar lebih lama dari 30 hari pada hari uji |
| S11 | `pmk_keputusan.staf` | berisi id akun, bukan nama |
| S12 | Tidak ada rute publik | semua `/api/pmk/*` menolak tamu; `/bnpb/pantau-kabar` terkunci di `HTML_RUTE` |

## Uji balik model (U)

Dikerjakan di KB-07 (pemilihan model) dan KB-08 (ambang). Bahan: contoh 50.000 kabar arsip dan logbook Pusdalops. Kriteria dikunci di berkas `tests/pantau-kabar/kriteria_balik.json` sebelum dijalankan.

| No | Kasus | Ukuran | Kriteria lulus (ditetapkan sebelum uji, **[BAWAAN SEMENTARA]** menunggu penetapan pemilik di Q4) |
| --- | --- | --- | --- |
| U1 | Bandingkan lima kandidat model pada contoh yang sama | kejadian logbook yang muncul sebagai sinyal; sinyal yang bukan kejadian | model utama = terbaik, model kedua = terbaik dari pembuat berbeda; hasil dicatat di DESAIN-TEKNIS |
| U2 | Pembanding wajib | persistensi dan klimatologi pada jumlah alarm sama (`scripts/umum/pembanding.py`) | model tanpa unggul atas pembanding tampil sebagai hipotesis dan tidak dikirim keluar |
| U3 | Ambang "perlu dicek segera" | rasio tangkapan kejadian dan beban notifikasi per hari | ambang tetap berlabel hipotesis sampai hasil U3 dan jumlah keputusan piket cukup |
| U4 | Wilayah dan jenis | hasil dipecah per jenis bencana dan per provinsi besar | jenis yang tidak teruji tampil "belum teruji" |
| U5 | Pengulangan | diulang tiap tiga bulan | catatan ulang di DESAIN-TEKNIS |

Pembanding dan kriteria mengikuti paket `kemampuan-inti` bila berlaku untuk modul ini; bila tidak, uji balik berdiri sendiri dan tidak mengubah `scripts/umum/*`.

## Uji integrasi nyata

1. Jalankan penarik berita sekali di Mac mini terhadap satu jenis bencana dan satu kabupaten aktif; hitung kabar mentah, kabar lolos saringan, dan kabar yang berhasil diberi wilayah; catat angka di laporan KB-03.
2. Jalankan satu putaran lengkap (tarik, olah, kirim) dengan `PMK_TOKEN` uji; periksa baris di `pmk_sinyal` (lingkungan lokal atau D1 uji) dan berkas R2 uji.
3. Matikan penarik selama 31 menit; periksa pemeriksa tanda hidup menyatakan gagal dan banner dashboard muncul.
4. Putuskan satu sinyal uji lewat layar tersambung; periksa `pmk_keputusan` dan status.
5. Tinjau `http://localhost:8800/bnpb/pantau-kabar` (prototipe dan, sesudah KB-09, tersambung). Pemilik masuk sendiri lewat `/admin/masuk`; tulisan lewat server tinjau mengenai produksi, jadi uji tulis memakai sinyal uji berlabel.

## Kriteria terima per tiket

Ada di kolom "Bukti siap" TIKET. Tiket tidak ditutup bila salah satu uji yang disebut merah, bila `npm run uji:agen` merah, atau bila pemeriksa yang ditunjuk melaporkan temuan yang belum dibetulkan pengerja pemiliknya.
