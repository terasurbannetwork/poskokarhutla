# KEPUTUSAN-PANTAU-KABAR: pemantauan kabar kebencanaan dari media sosial dan portal berita

Dokumen ini menang atas semua dokumen lain di folder ini. Keputusan pemilik dicatat apa adanya. Hal yang belum diputuskan ada di bagian Q dan tidak dijawab dengan karangan; bawaan sementaranya ditandai **[BAWAAN SEMENTARA]**.

Bahan asal paket ini: kajian, whitepaper, dan blueprint versi Mac mini di `data/kajian-bnpb/pemantauan-medsos/` (naskah `naskah-mm/`, `naskah-whitepaper-mm/`, `naskah-blueprint-mm/`; keluaran `keluaran/Mac mini/`, 26 Nov 2026). Bila paket ini dan naskah itu berbeda, paket ini yang berlaku.

## Masalah

Kabar pertama tentang bencana sering muncul di media sosial dan portal berita sebelum laporan resmi BPBD masuk ke Pusdalops. Sistem Centurisk97 sudah menarik berita karhutla (`scripts/data/berita.py`, `scripts/umum/berita.py`) dan video TikTok bertagar karhutla (`scripts/umum/tiktok.mjs`), tetapi belum mencakup semua jenis bencana, belum menarik Instagram, Threads, dan Facebook, dan belum memberi sinyal kejadian yang siap diperiksa piket.

## Keputusan pemilik

| No | Tanggal | Keputusan |
| --- | --- | --- |
| K1 | 26 Nov 2026 | Nama modul `pantau-kabar`; dashboard di `/bnpb/pantau-kabar`, khusus staf (pemilik: "ya"). |
| K2 | 26 Nov 2026 | Rancangan biaya rendah: semua penarik, pengolah, penyimpanan kabar, dan bot WhatsApp di Mac mini kantor; model bahasa murah lewat OpenRouter; tanpa server sewaan, tanpa Cloudflare berbayar, tanpa penarik pihak ketiga (pemilik: "coba bikin sistem yang simple dan cost effective tapi tetap reliable"; "ini gausah" untuk verifikator; "kita ada mac mini"). |
| K3 | 26 Nov 2026 | X ditunda sampai sistem stabil (pemilik: "X nanti dulu lah kalau sistem kita udah stabil, kita fokus ke yang murah2 dulu"). |
| K4 | 26 Nov 2026 | Facebook: yang diincar post publik di halaman media lokal dan halaman info daerah, misalnya Radar Cianjur. Halaman BPBD dan pemerintah daerah tidak dipantau karena laporan BPBD sudah masuk langsung dan sering lebih lambat (pemilik: "kalau akun bpbd dll mah sama aja boong ... ngapain dobel2, kadang BPBD juga telat"). |
| K5 | 26 Nov 2026 | Penyimpanan pilihan B: kabar mentah dan bersih di Mac mini 30 hari; kabar bersih disalin tiap jam ke R2 privat sebagai arsip cadangan; kabar per butir tidak masuk D1 (pemilik: "gas"). |
| K6 | 20 Nov 2026 | Sinyal diperiksa piket Pusdalops yang sudah bertugas 24 jam; tanpa verifikator tambahan dan tanpa pelabelan data uji; ketepatan diukur dari keputusan piket dan uji balik berita arsip terhadap logbook Pusdalops. |
| K7 | 20 Nov 2026 | Dashboard menampilkan semua sinyal; notifikasi WhatsApp hanya untuk kandidat kejadian baru, dengan satu pengecualian korban jiwa atau pengungsian baru, paling banyak sekali per 6 jam per kejadian. |
| K8 | 26 Nov 2026 | Sesudah paket dokumen ini selesai, dibuat dulu prototipe dashboard dengan data contoh. Desainnya mengikuti layar yang sudah dipoles: `/bnpb`, `/bnpb/dalops`, `/bnpb/data-bencana` (pemilik: "jangan yang polosan oneshot"). |
| K9 | 10 Nov 2026 | Paket dokumen lengkap dulu, baru kode (AGENTS.md 3.7). |
| K10 | 26 Nov 2026 | Dashboard berdiri sendiri seperti `/bnpb/data-bencana`, belum dimasukkan ke dashboard Dalops: halaman tidak memuat menu Pusdalops (`menu_pusdalops.js`), tidak menjadi tab atau seksi `/bnpb/dalops`, dan punya kepala sendiri (pemilik: "jangan masukin dlu ke dashboard dalops, buat stand alone dlu kayak /data-bencana"). |

## Keputusan rancangan (agent, bisa dibatalkan pemilik)

| No | Keputusan | Alasan |
| --- | --- | --- |
| D1 | Sumber tahap awal: RSS portal, Google News RSS, GDELT, Instagram Graph API (pencarian tagar), Threads API (kata kunci), halaman Facebook terpilih lewat Page Public Content Access (sesudah izin Meta), halaman tagar TikTok publik tanpa login. Grup Facebook, akun privat, pesan pribadi, dan apa pun yang memerlukan login tidak dipantau. | Jalur resmi atau halaman publik; Groups API dicabut Meta 22 April 2024. |
| D2 | Satu penarik per sumber, terpisah, dijadwalkan launchd di Mac mini tiap 15 menit (TikTok 30 menit). Halaman Facebook bertingkat: 15 menit di kabupaten dengan peringatan, sinyal, atau kejadian aktif, 1 sampai 2 jam lainnya. Cadangan: GitHub Actions menarik berita tiap jam bila tanda hidup Mac mini basi. | Satu sumber gagal tidak menghentikan yang lain; batas laju Graph API. |
| D3 | Penarik berita dan TikTok memakai ulang kode yang ada (`scripts/data/berita.py`, `scripts/umum/berita.py`, `scripts/umum/tiktok.mjs`, `scripts/umum/sosmed.py`); tidak ada salinan. | Satu mesin per kemampuan. |
| D4 | Penyaring kata, penentu wilayah, dan pengelompok memakai mesin yang ada; hanya kabar yang lolos saringan dikirim ke model bahasa, 20 kabar per permintaan, keluaran JSON terstruktur. | Biaya dan beban piket. |
| D5 | Model bahasa: model utama dan model kedua dari pembuat berbeda, dipilih lewat uji balik lima kandidat (Qwen3.7 Flash, gpt-oss-120b, Gemma 4 26B, DeepSeek V4.1 Flash, GLM-5.3 Flash) di OpenRouter; cadangan model lokal sekitar 8 miliar parameter di Mac mini; lapis terakhir penyaring kata saja dengan tanda "belum digolongkan model". Kabar dikirim tanpa nama akun dan tanpa tautan; penyedia dibatasi pada yang tidak memakai data untuk pelatihan. | Empat lapis cadangan; privasi. |
| D6 | Ringkasan rutin disusun program dari angka sinyal; model bahasa hanya meringkas kandidat kejadian baru. | Biaya. |
| D7 | Sinyal = kabar dengan jenis bencana dan kabupaten sama dalam jendela 3 jam. Status: pantau, perlu dicek segera, pendukung, benar, salah, ganda, terkonfirmasi. Ambang "perlu dicek segera": sedikitnya tiga sumber berdiri sendiri, atau satu media berita ditambah data alam yang cocok. Ambang ini hipotesis sampai uji balik. | Kajian Subbab 3.5. |
| D8 | Pencocok sinyal ke Buku Besar Kejadian tetap satu: `scripts/siklus/pasang.py`. Modul ini tidak pernah membuat, menggabung, mengubah fase, atau menutup kejadian; kejadian baru hanya dicatat sesudah konfirmasi resmi lewat jalur Buku Besar yang ada. | Tidak ada buku kejadian kedua (AGENTS 2.15). |
| D9 | D1: `pmk_sinyal`, `pmk_keputusan` (hanya menambah), `pmk_notif`, `pmk_sumber` (ringkasan per sumber). R2 privat: `pmk/sinyal/<id>.json`, `pmk/kabar/<tanggal>/<jam>.json` (30 hari), `pmk/hidup.json`. Basis data berkas di Mac mini: `kabar`, `status_sumber`. | K5; kuota D1 paket gratis dipakai bersama seluruh situs. |
| D10 | Rute Worker `/api/pmk/*` hanya untuk sesi staf; peran yang boleh: `pusdalops`, `koordalops`, `pimpinan` (sama dengan `PERAN_DALOPS`); tulis keputusan hanya piket. | Hak tetap di Worker, menu bukan penjaga. |
| D11 | Notifikasi lewat antrean bot WhatsApp yang ada (`wa_antre`), paling banyak 10 per jam, sisanya digabung; isi tanpa nama akun dan tanpa isi kabar asli. | K7; tanpa router WA bersama. |
| D12 | Kosong bukan nol: sumber yang gagal atau belum tersambung tampil "belum tersambung" atau "gagal ditarik", tidak pernah 0. Tidak pernah menyatakan keadaan sudah tanpa bahaya. Jumlah kabar tidak dipakai menentukan prioritas bantuan. | Aturan tetap repo. |
| D13 | Prototipe dashboard (K8): berkas `public/bnpb/pantau_kabar.html`, `.css`, `.js`, dan data contoh `public/bnpb/pantau_kabar_contoh.js`; tidak memanggil API; label "Pratinjau, data contoh" selalu tampil; nama kabupaten dan kejadian rekaan tanpa nama orang atau akun. Prototipe ditahan dari terbit lewat `public/.assetsignore` sampai rute dan hak Worker (tiket KB-05) siap. | Halaman staf tidak boleh terbuka tanpa penjaga hak. |
| D14 | Tampilan memakai komponen dan token yang sudah ada: `public/bnpb/bnpb.css`, `public/inti/kartu.css`, `public/inti/tema.css`, kerangka dasbor berdiri sendiri `public/bnpb/dibi_tren.css` dan `public/bnpb/data_bencana.css` (sama dengan `/bnpb/data-bencana`); tanpa menu Pusdalops (K10). Tanpa palet sendiri; literal warna baru di CSS tidak boleh bertambah (gerbang token warna). | AGENTS 3.5, 3.9. |
| D15 | Modul ini pemasok pita Media sosial di tab Alun-alun `/lapor` (paket `kabar-alun`, tiket KA-08), hanya jumlah unggahan per kejadian dan tautan, tanpa nama akun. Penyambungannya dikerjakan di KA-08, bukan di paket ini. | Satu sumber medsos untuk semua layar. |
| D16 | Pengerja: `pipa-data` untuk `scripts/pantau_kabar/**` (penarik dan pengolah di Mac mini); `warga-api` untuk `src/pantau_kabar.js` dan migrasi `pmk_*`; `ruang-bnpb` untuk `public/bnpb/pantau_kabar*` (pemilik `public/bnpb/**`); `wa-bot` untuk jenis pesan notifikasi; `penulis-gerbang` untuk `tests/pantau-kabar/**`. Tidak ada agent baru. | Pemilik berkas sudah ada. |

## Pertanyaan terbuka

| No | Pertanyaan | Bawaan sementara |
| --- | --- | --- |
| Q1 | Nomor atau grup piket Pusdalops penerima notifikasi WhatsApp | **[BAWAAN SEMENTARA]** belum ada penerima; notifikasi hanya tampil di dashboard sebagai "akan dikirim" sampai dijawab (pemilik: "nanti dulu") |
| Q2 | Pemegang akun lembaga: Instagram Business, aplikasi Meta, OpenRouter (Pusdatinkom atau Tim Sus IT) | **[BAWAAN SEMENTARA]** belum diajukan; penarik Meta dan model OpenRouter tidak berjalan sampai dijawab (pemilik: "nanti dulu") |
| Q3 | Lama simpan ringkasan sinyal di R2 `pmk/sinyal/` | **[BAWAAN SEMENTARA]** 90 hari, kecuali sinyal yang dikonfirmasi disimpan selama kejadiannya terbuka |
| Q4 | Ambang "perlu dicek segera" sesudah uji balik | **[BAWAAN SEMENTARA]** D7 sebagai hipotesis |
| Q5 | Catu daya cadangan (UPS) untuk Mac mini dan modem | **[BAWAAN SEMENTARA]** tidak diadakan |
| Q6 | Kapan volume X diukur (tiga hari, batas belanja US$5) | **[BAWAAN SEMENTARA]** sesudah empat minggu sistem stabil |
| Q7 | Pengajuan Meta Content Library lewat kampus mitra untuk riset grup Facebook | **[BAWAAN SEMENTARA]** tidak diajukan |
| Q8 | Siapa menyusun daftar awal halaman Facebook media lokal dan info daerah per kabupaten | **[BAWAAN SEMENTARA]** disusun Tim Sus IT dari pencarian halaman publik, ditinjau Pusdalops |
