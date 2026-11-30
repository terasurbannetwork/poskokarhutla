# RISET: bahan yang sudah ada dan batas sumber untuk Pantau Kabar

Kode repo diperiksa dengan membaca berkasnya pada 26 Nov 2026. Angka biaya, harga model, dan batas platform diambil dari naskah `data/kajian-bnpb/pemantauan-medsos/naskah-mm/` dan `naskah-blueprint-mm/` (dibaca platform dan OpenRouter 20 sampai 26 Nov 2026); paket ini **tidak membacanya ulang dari laman resmi**. Tanda **[BELUM TERVERIFIKASI]** dibawa apa adanya dari naskah itu. Praktik di luar yang tertulis di naskah (misalnya cara lembaga lain mengelola sinyal media sosial) belum diriset di sini dan tidak dikarang.

## 1. Kode repo yang dipakai ulang

| Kode | Fakta yang diperiksa | Dipakai untuk | Catatan |
| --- | --- | --- | --- |
| `scripts/data/berita.py` (1408 baris) | Google News RSS khusus karhutla; hanya judul dan cuplikan RSS yang dibaca (kepala berkas); `olah` baris 923, `main` baris 1160; kelas `Geo` baris 41 mewarisi `scripts/umum/berita.py` | Penarik berita karhutla; leksikon dan olah karhutla | Dipakai ulang, tidak disalin (KEPUTUSAN D3) |
| `scripts/umum/berita.py` (659 baris) | Mesin berita lintas bencana: `panen` baris 114, `Geo` baris 188 (pencocok nama provinsi, kabupaten, kecamatan; n-gram terpanjang dulu; kunci kab `"<kode prov>\|<nama kab>"` di `Geo.pusat["kab"]`), `kunci_judul` baris 50, `jaccard` baris 54, `kelompok` baris 419 (pengelompok cerita, Jaccard judul 0,5 atau 0,3 bersama kab sama, jendela 72 jam), `gabung` baris 462 | Penarik RSS dan Google News untuk semua bencana; penentu wilayah; pembuang dobel; pengelompok | Kata khas bencana ada di `scripts/berita/<id>.py` dan disuntik ke mesin, tetapi di repo ini leksikon itu baru ada untuk tiga jenis: `banjir.py`, `karhutla.py`, dan `pesisir.py`. Jenis lain belum punya leksikon; paket ini menambah leksikon (tiket KB-03 dan KB-06), bukan mesin |
| `scripts/umum/tiktok.mjs` (61 baris) | Mengambil keterangan video per tagar publik lewat peramban lokal (CDP), tanpa login; login, captcha, atau 0 butir dicatat per tagar dan dilewati (baris 35); jeda acak 20 sampai 40 detik antar tagar (baris 53-54); hasil ke `data/raw/medsos/tiktok/<YYYY-MM-DD>.json` (tidak dilacak git); tagar bawaan hanya empat tagar karhutla (baris 10) | Penarik TikTok | **Menyimpan `akun` apa adanya** (baris 19; nama akun diambil dari tautan video di baris 16). Penarik Pantau Kabar wajib mengubahnya jadi `akun_sidik` sebelum masuk tabel `kabar` dan tidak boleh membawa nama akun ke luar proses penarik |
| `scripts/umum/tiktok.py` | Pasangan Python penarik TikTok | Rujukan | Belum dibaca isi rincinya di paket ini |
| `scripts/umum/sosmed.py` (271 baris) | Mengolah post medsos kurasi admin dari `GET {SITUS}/api/sosmed` (D1, dikurasi admin): `ambil` baris 50, `praolah` baris 78 (ga, gak, bgt, tagar dipisah), `olah` baris 92 | Hanya fungsi `praolah` (normalisasi teks gaul) | Jalur kurasi admin bukan jalur pemantauan otomatis; tidak diubah dan tidak dipakai sebagai sumber kabar |
| `scripts/umum/peringatan_berita.py` (632 baris) | Klasifikasi judul berita jadi `peringatan` atau `kejadian` dengan aturan kata (bukan model): `klasifikasi` baris 289, `olah` baris 316; hanya artikel <= 72 jam; tanpa provinsi dibuang | Rujukan leksikon dan pengecualian (imbauan pejabat bukan kejadian) untuk saringan | Keluarannya `public/banjir/data/peringatan_berita.json` tidak diubah |
| `scripts/data/dalops_kabar.py` (368 baris) | `cocok(k, a, jenis, h)` baris 68: kab sama (prov saja tidak cukup), tanggal dalam jendela (`LONGGAR` = 1 hari, baris 20), teks memuat kata jenis (`KATA_JENIS` baris 40); `BERKAS` baris 28 memetakan jenis ke berkas berita dan data alam; `muat_bahan` baris 247; arsip lokal 60 hari (`SIMPAN_HARI` baris 19) | Pembaca data alam per kab dan jenis (fungsi `alam`, baris 113); rujukan aturan pencocokan teks ke kejadian | Pencocok sinyal ke Buku Besar Kejadian bukan ini, tetapi `pasang.py` (D8) |
| `scripts/siklus/pasang.py` (715 baris) | Pencocok kejadian tunggal (AGENTS 2.15): mode `masuk` bertahap, `bertahap` baris 264 menghitung kandidat (1 menambah, 0 baru, lebih dari 1 ambigu ke antrean dan tidak ditebak); `masuk(..., kering=False, ...)` baris 406 punya mode `kering` | Menentukan apakah sinyal cocok dengan kejadian terdaftar | Cara memanggilnya tanpa menulis ke Buku Besar dikunci di tiket KB; paket ini tidak mengubah `pasang.py` |
| Antrean `wa_antre` (D1) | Pesan WhatsApp hanya lewat tabel ini; gerbang menarik baris `status = 'antre'` (`src/lapangan_wa.js` baris 42-60); jenis pesan `otp` dikecualikan dari batas percobaan | Jalur notifikasi piket (D11) | Jenis pesan baru untuk Pantau Kabar harus didaftarkan di sisi bot; pemilik `wa-bot` |
| `scripts/wa/launchd/*.plist` | Pola penjadwal launchd di Mac mini (gateway, otomatis, lapor-pdf, cutoff) | Pola jadwal penarik 15 dan 30 menit | Penarik baru memakai pola yang sama, berkas plist baru |
| `src/gerbang_halaman.js` baris 11 | `PERAN_DALOPS = ["pusdalops", "koordalops", "pimpinan"]` (diekspor ulang `src/dalops.js` baris 11-12) | Hak baca rute `/api/pmk/*` (D10) | Menu bukan penjaga hak; hak ditegakkan Worker |
| `public/bnpb/*` | `bnpb.css`, `dalops.css`, `data_bencana.css`, `menu_pusdalops.js`, `dalops.html`, `data-bencana.html`, `alun-alun.*`; token `public/inti/tema.css`, kartu `public/inti/kartu.css` | Tampilan dashboard dan prototipe (K8, D14) | Tanpa palet sendiri; literal warna baru di CSS dibatasi gerbang token warna |
| `public/bencana.json` dan `scripts/umum/bencana.py` | Registri bencana sebagai sumber tunggal daftar jenis; `bencana.py` memvalidasinya | Kode jenis bencana untuk penggolongan dan sinyal | Keluaran model hanya sah bila kodenya ada di registri |
| Paket `data/kajian-bnpb/cek-kabar/` | Cek Kabar Luar memberi label untuk kejadian yang belum dilaporkan selesai; label tidak menutup kejadian | Prinsip yang sama dipakai di sini (D8) | Arah berbeda: cek-kabar memeriksa kejadian yang sudah ada; Pantau Kabar mencari kandidat baru |
| Paket `data/kajian-bnpb/kabar-alun/` | Pita Media sosial di Alun-alun `/lapor` tertulis "Belum tersambung" sampai pemasoknya ada (kabar-alun D9) | Pemasok pita lewat tiket KA-08 (KEPUTUSAN D15) | Hanya jumlah unggahan per kejadian dan tautan |

Berkas yang disebut KEPUTUSAN dan sudah diperiksa ada: seluruh kode di atas. Belum ada (akan dibuat tiket): `scripts/pantau_kabar/**`, `src/pantau_kabar.js`, migrasi `pmk_*`, `public/bnpb/pantau_kabar*`, `tests/pantau-kabar/**`.

## 2. Sumber dan batasnya (naskah-mm Subbab 3.1 sampai 3.3)

| Sumber | Jalur | Batas utama | Biaya | Dipakai |
| --- | --- | --- | --- | --- |
| Portal berita | RSS portal, Google News RSS, GDELT DOC 2.0 | Hanya judul dan cuplikan; isi artikel di laman asli. GDELT diperbarui tiap 15 menit dalam 65 bahasa | Gratis | Ya, tulang punggung |
| Instagram dan Reels | Pencarian tagar Instagram Graph API dengan akun Business resmi | 30 tagar unik per 7 hari per akun; perlu persetujuan Meta | Gratis | Sesudah izin Meta (Q2) |
| Threads | Pencarian kata kunci Threads API | Perlu izin pencarian kata kunci dari Meta; kuota kueri per 7 hari **[BELUM TERVERIFIKASI]** | Gratis | Sesudah izin Meta (Q2) |
| TikTok | Halaman tagar publik lewat peramban di Mac mini, tanpa login | Research API hanya untuk peneliti di Amerika Serikat dan Eropa; halaman publik dapat meminta login | Gratis | Ya, penarik sudah ada (perlu diperluas) |
| Facebook | Page Public Content Access di Graph API untuk daftar halaman media lokal dan info daerah | Tanpa pencarian kata kunci; perlu tinjauan aplikasi dan verifikasi bisnis; batas laju Graph API **[BELUM TERVERIFIKASI]** | Tidak tercantum | Halaman saja, sesudah izin Meta (Q2) |
| Grup Facebook | Groups API | Dicabut Meta pada Graph API v19.0 (Jan 2024), berlaku semua versi sejak 22 Apr 2024 | Tidak ada | Tidak dipantau |
| Meta Content Library | Akses riset ke Facebook, Instagram, Threads | Peneliti lembaga akademik atau nirlaba; data tidak boleh diunduh atau diekspor dari lingkungan riset; syarat penggunaan **[BELUM TERVERIFIKASI]** | Gratis | Tidak untuk operasi; riset kampus bersifat opsional (Q7) |
| X | X API bayar per pemakaian | Ditagih per post yang dibaca; sekitar US$0,005 per post **[BELUM TERVERIFIKASI]** | Berbayar | Ditunda (K3, Q6) |
| Penarik pihak ketiga | Hasil tarikan halaman publik, sekitar US$0,25 sampai US$5 per 1.000 hasil | Wilayah abu-abu syarat layanan | Berbayar | Tidak dipakai (K2) |

Akibat bagi rancangan: (1) jalur resmi atau halaman publik tanpa login saja (D1); (2) Facebook hanya halaman yang disebut satu per satu, sehingga daftar halaman menjadi data yang dikelola (Q8); (3) grup Facebook adalah celah tetap, dan kabarnya baru tertangkap bila diberitakan portal, diunggah ulang ke platform lain, atau dilaporkan lewat kanal resmi; (4) kuota Instagram 30 tagar per 7 hari memaksa tagar dipilih hemat (ALGORITMA 11).

### 2.1 Ukuran sumber berita yang sudah berjalan

Pipeline berita karhutla menghimpun 3.987 artikel dari 1.108 sumber dalam 120 hari (dibaca naskah-mm 20 Nov 2026). Lima sumber terbanyak: detikcom 179, Kompas.com 173, RRI 160, ANTARA 115, MetroTVNews 104; sisanya tersebar di lebih dari seribu sumber, sebagian besar media daerah. Artinya daftar portal tetap tidak cukup; kueri per jenis bencana dan wilayah lewat agregator tetap diperlukan agar media daerah ikut terjaring. Angka ini hanya untuk karhutla; ukuran untuk jenis lain belum diukur.

### 2.2 Angka volume yang masih perkiraan

| Angka | Nilai di naskah | Status |
| --- | --- | --- |
| Kabar mentah per hari | sekitar 20.000 | Perkiraan, diukur pada minggu pertama |
| Kabar lolos saringan per hari | sekitar 3.000 | Perkiraan, diukur pada minggu pertama |
| Kandidat kejadian baru per hari | sekitar 5 | Perkiraan |
| Halaman Facebook | 2 sampai 5 per kabupaten, 1.000 sampai 2.500 nasional | Perkiraan |
| Arsip untuk uji balik | sekitar 200.000 kabar, contoh 50.000 | Ukuran arsip perkiraan; **keberadaan arsip sebesar itu belum diperiksa di repo**, dan arsip yang jelas ada hanya berita (media sosial belum pernah diarsipkan, jadi uji balik tidak mencakup media sosial) |

## 3. Harga model bahasa (OpenRouter, dibaca naskah-mm 26 Nov 2026)

| Model | Pembuat | Masukan per juta token (US$) | Keluaran per juta token (US$) | Per bulan untuk 3.000 kabar per hari (Rp) | Catatan |
| --- | --- | ---: | ---: | ---: | --- |
| Qwen3.7 Flash | Alibaba, Tiongkok | 0,03 | 0,13 | 24.000 | Mode nalar wajib dimatikan agar token keluaran tidak membengkak |
| gpt-oss-120b | OpenAI, bobot terbuka | 0,05 | 0,25 | 43.000 | Banyak penyedia |
| Gemma 4 26B | Google, bobot terbuka | 0,076 | 0,255 | 54.000 | Ada versi gratis dengan batas pemakaian |
| DeepSeek V4.1 Flash | DeepSeek, Tiongkok | 0,14 | 0,42 | 95.000 | Batas atas anggaran |
| GLM-5.3 Flash | Z.ai, Tiongkok | 0,15 | 0,50 | 106.000 | Versi antrean lebih murah tetapi lambat |
| Claude Haiku 5.5 (pembanding) | Anthropic | 0,10 | 0,50 | 79.000 | Dengan cache instruksi; tidak dipakai di rancangan Mac mini |
| Model lokal di Mac mini | Bobot terbuka sekitar 8 miliar parameter | 0 | 0 | 0 | Cadangan; Mac mini M4 10 inti, memori 16 GB, sudah menjalankan bot WA dan pembuat laporan harian |

Dasar hitung (naskah-mm Lampiran A): 3.000 kabar per hari, 20 kabar per permintaan, 4.500 permintaan per bulan, 5.500 token masukan dan 1.200 token keluaran per permintaan, kurs Rp16.500 per dolar. Rutin Rp113.000 per bulan (termasuk ringkasan kandidat Rp3.000, biaya isi saldo sekitar 5,5 persen atau Rp5.000 **[BELUM TERVERIFIKASI]**, cadangan 10 persen), sekali di awal Rp178.000 (uji balik lima model pada 50.000 kabar), tahun pertama Rp1.534.000. Bila uji balik memilih Qwen3.7 Flash, rutin turun sekitar Rp29.000 per bulan. Bila rata-rata naik jadi 10.000 kabar per hari, penggolongan sekitar Rp317.000 per bulan. Saldo prabayar paling banyak Rp150.000 per bulan cukup untuk rata-rata sekitar 4.700 kabar per hari.

Harga berubah cepat dan wajib dibaca ulang saat saldo diisi. Biaya isi saldo OpenRouter dan batas model gratis belum diperiksa ke laman resmi.

## 4. Praktik dunia (hanya yang disebut naskah-mm)

| Rujukan | Isi yang dipakai | Batas |
| --- | --- | --- |
| Sakaki dkk. 2010 (WWW) | Unggahan media sosial dapat mendeteksi gempa lebih cepat dari pengumuman resmi pada sebagian kasus | Gempa di Jepang, satu jenis bencana; tidak membuktikan hal yang sama untuk Indonesia atau jenis lain |
| Imran dkk. 2015 (ACM Computing Surveys) dan AIDR 2014 (WWW) | Survei cara menyaring, mengelompokkan, dan memverifikasi unggahan darurat dalam jumlah besar; alat penggolongan kabar darurat | Dasar bahwa sebagian besar kabar bukan laporan kejadian baru dan verifikasi manusia tetap perlu |
| PetaBencana.id | Memetakan laporan banjir warga yang sengaja melapor lewat bot; tiap laporan sudah menyebut lokasi dan jenis | Aktif, bukan pemantauan pasif; naskah menyarankan menjajaki berbagi data untuk banjir (naskah-mm 4.8). Belum ada kontak atau perjanjian |

Isi lengkap ketiga rujukan tidak dibaca ulang di paket ini; yang tertulis di tabel adalah klaim naskah-mm.

## 5. Risiko dan batas yang dibawa dari kajian

| Risiko | Sumber | Penanganan di rancangan |
| --- | --- | --- |
| Mac mini titik tunggal | naskah-mm 4.3 | Cadangan berita di GitHub Actions; tanda hidup; UPS bukan bagian paket (Q5) |
| Model murah keliru lebih sering | naskah-mm 4.2, 4.4 | Sinyal hanya bahan periksa; kejadian baru hanya sesudah konfirmasi resmi (D8); model kedua dan lokal |
| Bias cakupan kota besar dan Pulau Jawa | naskah-mm 4.5 | Jumlah kabar tidak dipakai menentukan prioritas bantuan; tidak adanya kabar bukan tidak adanya kejadian (D12) |
| Pelindungan data pribadi (UU 27 Tahun 2022) | naskah-mm 4.6 | Tanpa nama akun ke model, ke notifikasi, ke repo, atau ke halaman publik |
| Hak cipta | naskah-mm 4.6 | Hanya judul, cuplikan, tautan |
| Perubahan aturan atau harga platform | naskah-mm 4.7 | Satu penarik per sumber; berita sebagai tulang punggung |
| Syarat layanan | naskah-mm 4.6 | Tanpa login, tanpa mengakali verifikasi, tanpa akun samaran, tanpa penarik pihak ketiga |

## 6. Selisih dan hal yang belum jelas

1. **Pembacaan tanda hidup dari GitHub Actions.** Naskah-blueprint 9.2 menulis tanda hidup di R2 privat `pmk/hidup.json` dan pemeriksa GitHub Actions "hanya membaca". Tabel rute naskah (7.2) tidak punya rute baca berkunci untuk itu. Paket ini menetapkan bawaan di ALUR 4.3: rute baca tanda hidup diberi kunci baca terpisah dari kunci ingest; keputusan akhirnya di tiket KB-05.
2. **Peta hak staf Pusdatinkom dan admin sistem.** Naskah memisahkan tiga pengguna (piket, staf Pusdatinkom, admin sistem). KEPUTUSAN D10 hanya menyebut tiga peran Dalops. Pemetaan peran pengelola daftar tagar dan halaman Facebook ke peran Worker belum ada; bawaan di PRD.
3. **Pencocok `pasang.py` tanpa menulis.** Mode `kering` ada di `masuk` (baris 406), tetapi belum diperiksa apakah `bertahap` dapat dipanggil tanpa memasang rekaman baru ke KJ-. Diputuskan di tiket KB.
4. **Data alam gempa.** `BERKAS` di `dalops_kabar.py` menaruh gempa tanpa berkas alam (`None`); katalog gempa ada di `/gempa/data/*` (paket cek-kabar RISET 3). Radius "di sekitar lokasi" belum ditetapkan di naskah.
5. **Selisih sumber medsos.** Penarik TikTok yang ada hanya empat tagar karhutla dan manual; yang dirancang adalah semua jenis bencana dan terjadwal 30 menit.
6. **Arsip uji balik.** Lihat 2.2: arsip medsos belum ada.
