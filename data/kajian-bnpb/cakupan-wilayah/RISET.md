# RISET: Akun BPBD hanya melihat daerahnya

Riset ini membaca kode repo (HEAD `24b543538`, 26 Nov 2026) dan paket yang sudah ada. Tidak ada riset luar: kebutuhannya menyambung alur yang sudah dibangun (KEPUTUSAN K5).

## 1. Alur akun BPBD yang sudah ada (paket profil-bpbd, dibangun PF-00 sampai PF-09)

| Langkah | Kode | Catatan |
| --- | --- | --- |
| Masuk username dan sandi lembaga | `/masuk`, form sandi (pintu-masuk K21; `/admin/masuk` dialihkan 303, `src/worker.js:601`), `POST /api/instansi/masuk` | Menerbitkan kuki `sesi_instansi` (Path `/instansi`, `/api/instansi`). |
| Pilih profil, daftar PIC, PIN | `public/instansi_profil.js`, `src/profil.js`, `src/profil_sesi.js` | Akun aktif sesudah 3 PIC dan persetujuan admin (profil-bpbd K6, K7, D5). Inilah layar "disuruh buat user" yang dilihat pemilik. |
| Sesi profil | kuki `sesi_profil` (Path `/instansi`, `/api/instansi`, `/api/lapor`), 12 jam | Tanpa sesi profil, `akunAktif` menolak 401 `profil_perlu` (`src/instansi.js:132-134`). |
| Identitas di layar | `GET /api/instansi/saya` (`src/instansi.js:225`) | Mengirim `akun` (ringkas), `cakupan`, `kab`, `profil_mode`, dan `profil` bila sesi profil aktif. |
| Menu | `GET /api/instansi/peta-situs`, registri `src/peta_situs.js` pintu `instansi` | Grup `kerja` dan `data`; menu bukan penjaga hak. |

## 2. Data wilayah akun

`instansi_akun` (`migrations/0029_instansi.sql:7`): `tingkat` (`prov` atau `kab`), `prov` (kode 2 angka), `kab` (nama kab/kota hasil buat massal dari `kunciKec`, `src/instansi.js:83`, misalnya "Bogor" atau "Kota Bogor"), `cakupan` (larik kode provinsi), `wilayah` (nama lembaga). Satu akun per wilayah (`UNIQUE (jenis, kunci_wilayah)`). `cakupanMeja` juga menerima kode "31.75", tetapi buat massal tidak pernah menyimpan kode.

Nama kab di `kab_kode` Dalops berasal dari `public/geo/kabupaten` dan memuat bentuk seperti "Kota Administrasi Jakarta Selatan" dan "Administrasi Kepulauan Seribu"; `bakuKab` sekarang menyamakan "Kota Administrasi" tetapi belum membuang "Administrasi " di depan Kepulauan Seribu. Ada alias nama lama dan baru (misalnya Toba Samosir dan Toba, `logbook_bersih.py:40`).

## 3. Pola penyaring wilayah yang sudah teruji

| Pola | Berkas | Dipakai di |
| --- | --- | --- |
| `cakupanMeja(akun)` mengubah baris akun jadi `{tingkat, prov, kab, kabNama, label}`; `dalamWilayah(c, w)` memeriksa satu wilayah | `src/lapor_meja_hak.js:14`, `:29` | Meja Lapor Bencana |
| Saring SQL per `g.prov IN cakupan` atau `g.akun_id` | `src/logpal.js:60` | LogPal |
| `dalamWilayahStaf(req, provs)` untuk staf berwilayah, hanya aksi tulis | `src/staf.js:97` | Dalops tindak, siklus, lapangan |
| Halaman staf disajikan ulang di bawah `/instansi` agar kuki sampai | `src/instansi.js:1764` (`/instansi/data-bencana`) | Data Bencana |

Kesimpulan: penyaring kab/prov untuk BPBD sudah ada dan teruji. Paket ini cukup memakainya di dua tempat baru (Dalops dan tampilan peta), tidak membuat aturan wilayah kedua.

## 4. Dalops

- Halaman `public/bnpb/dalops.js` dan modul `dalops_*.js` (milik `ruang-bnpb`). Rute `src/dalops.js` dan `src/dalops_tindak.js` (milik `warga-api`).
- Data per jenis: R2 `dalops/<jenis>.json` (banjir, longsor, karhutla, gempa, cuaca, kekeringan, gelombang, permukiman, gunungapi, udara, laporan). Dibuat `scripts/data/dalops_banjir.py` (`baris()`, baris 353). Tiap baris kejadian membawa `prov_kode` dan `kab_kode` berbentuk `"PP|Nama Kab"`; kejadian tingkat provinsi berkunci `"PP|(provinsi)"` (baris 445, 515).
- Kolom baris dari `baris()`: angka dampak, tanggal, `kondisi` (teks dibersihkan `bersih_kondisi`). `rakit()` menambah rincian per kejadian: `kec`, `desa` (per desa), `riwayat[]` (per hari, dengan desa, upaya, kendala), `upaya`, `terlibat`, `kebutuhan`, `kendala`, `upaya_tgl` (`:382-393`), dan `pusat` (titik pusat, `:202`). Kunci tingkat atas berkas: `v`, `dibuat`, `hari`, `sumber`, `kejadian`. Teks logbook asli dan nama petugas tidak ikut di berkas keluaran, tetapi ada di masukan pipeline.
- Jenis `udara` punya rute (`src/dalops.js:37`) tetapi pembuat berkasnya tidak ada di `scripts/`.
- Rekap Laporan Masuk (`dalops/laporan.json`): entri `{jenis, prov, lokasi, tempat, sifat, status, label}` tanpa kode kab (`src/dalops_laporan.js:22`).
- Log tindak lanjut: kunci `banjir|PP|Nama Kab|langkah` (`RE_KUNCI`, `src/dalops_tindak.js:11`); riwayat diberi nama pengisi lewat `beriNama`; kolom `catatan` teks bebas staf.
- Panggilan lain dari halaman Dalops:

| Panggilan | Berkas | Untuk BPBD |
| --- | --- | --- |
| `/api/lapor/meja`, `/api/lapor/meja/rekon` | `dalops_lapor.js:36`, `dalops.js:1278` | sudah tersaring `hakMeja`, kuki sampai |
| `/api/logbook/hari` | `dalops.js` | staf saja |
| `/api/meja/catatan`, `POST /api/meja/catatan/<id>`, `/api/meja/saya`, `/api/akademisi/saya` | `dalops.js`, `dalops_laporan_masuk.js:21,134,158` | staf saja |
| `/api/dampak-peringatan/desa` | `dalops_dampak.js` | staf saja |
| `/api/dampak-peringatan/ringkas`, `/status` | `dalops_dampak.js:115` | publik |
| `/api/siklus/kejadian`, `/lifeline` | `dalops_lifeline.js:25,28` | kuki BPBD tidak sampai ke `/api/siklus` |
| `POST /api/dalops/tindak`, `POST /api/dalops/laporan/dummy`, `/api/meja/dummy` | `dalops.js:953` dan lainnya | tulis, staf saja |
| `/api/peta-situs` (menu Pusdalops) | `menu_pusdalops.js:17` | BPBD memakai `/api/instansi/peta-situs` |
| berkas publik `public/data/**`, `public/banjir/data/**`, `public/gempa/data/**`, `/lambang/kabkota.json` | beberapa | publik |

## 5. Peta utama dan gerbang halaman

- Di centurisk97.id cangkang halaman `/`, halaman bencana (`ruteBencana()`), `/prediksi`, `/monitor`, dan halaman lain di `HTML_RUTE` terkunci (`hostTerkunci`, `src/gerbang_halaman.js`; gerbang di `src/worker.js`). Yang lolos: admin, staf berperan (`stafPeran`), dan pemirsa (`pemirsaSesi`, `arahPemirsa`). Pengecualian publik tercatat di `PUBLIK_TANPA_SESI`, antara lain `/lapor`, `/lapor/hari-ini`, `/alun-alun`, `/desa-waspada`. `/data/*.json`, JS, CSS, dan gambar tetap aset statis publik.
- Akibatnya akun BPBD sekarang tidak bisa membuka peta mana pun: kukinya berjalur `/instansi`, `/api/instansi`, `/api/lapor`, dan gerbang tidak memeriksanya.
- Pola akun pemirsa (`src/pemirsa.js`): kuki `sesi_pemirsa` berjalur `/` (`:21`), gerbang mengalihkan halaman di luar tab pemirsa ke tab pertamanya, `layaniHTML` menulis `data-pemirsa-tab`, dan `public/index.html` menghitung `PEMIRSA` sekali di awal skrip sebaris lalu merakit tombol tab. Bila `PEMIRSA` ada, `TAB_SEMBUNYI` dilewati (`:1814`), dan CSS menyembunyikan menu bencana di kepala untuk pemirsa.
- `TAB_SEMBUNYI` (`public/index.html:1810`): `ringkasan`, `posko`, `informasi`, `kompleks`, `satelit`, `tentang`, `foto`, disembunyikan pemilik dari menu untuk semua orang (13 Okt, 29 Okt, 1 Nov 2026); Metode dikembalikan ke menu 29 Okt 2026.
- `public/index.html` mulai dari `BB_ID` (`:2556`) lewat `petaIndonesia()`. Batas wilayah ada di sumber `wil` (`:2015`); berkas batas di `public/data/wilayah/` dan `public/data/wilayah.json`.
- Monitor (`src/monitor.js`): akun pemda menjadi `pihak: "bpbd"` dengan data tersaring `lingkupSql` (`:39-42`), tetapi rutenya `/api/monitor` (`:123`) memanggil `akunAktif` yang membutuhkan kuki `sesi_instansi`, dan kuki itu tidak sampai ke `/api/monitor`.

## 6. Inventaris layar BPBD per kebutuhan K6

### 6.1 Tab peta utama (`TABS`, `public/index.html:1741`)

Dashboard, Peta, Operasi, Dalops (`bukaTab` mengalihkan ke `/bnpb/dalops`), Insight, Saham (bingkai `/bnpb/saham`, data emiten dan transaksi saham, layar staf), Berita (berita karhutla), Tren, Satelit (riwayat data satelit), Cluster (bagian bawah Insight), Posko (posko, sarana, operasi, keputusan), Dampak, Metode, Simulasi, Monitor (bingkai `/monitor`, monitor deteksi api staf), Informasi (berlabel "Lapor Warga", `public/informasi.js`, data `/api/warga`), Foto, Laporan (pembuat laporan dari data situs), Tentang (bingkai `/tentang.html`).

Penyembunyian tab sudah ada untuk akun pemirsa: Worker menulis `data-pemirsa-tab` di `<html>` (`src/pemirsa.js`), `bukaTab` menolak tab di luar daftar dan beralih ke tab pertama. Kuki pemirsa berjalur `/` (`src/pemirsa.js:21`); kuki BPBD tidak, jadi daftar BPBD datang dari petunjuk wilayah.

### 6.2 Kejadian bencana

| Layar | Sumber | Keadaan untuk BPBD |
| --- | --- | --- |
| Dalops | R2 `dalops/<jenis>.json` | paket ini, akses |
| `/instansi/data-bencana` | DIBI publik | paket ini, tampilan |
| `/lapor` tab Alun-alun (kabar resmi) dan `/lapor/hari-ini` | `public/data/alun/kabar.json`, laporan terverifikasi publik (paket kabar-alun, lapor-kejadian) | belum tersaring |
| Peta utama Insight, Simulasi (kompleks api dari kluster titik panas) | `public/data/kluster_*.json` | belum tersaring |
| Buku Besar `/siklus` | sudah punya hak wilayah sendiri (paket siklus) | tidak disentuh |

### 6.3 Lapor warga

| Layar | Keadaan |
| --- | --- |
| `/lapor/meja` | sudah tersaring di server |
| Tab Lapor Warga peta utama (`/api/warga`) | tab ada di `TAB_SEMBUNYI`, tidak tampil untuk siapa pun |
| Laporan warga di Alun-alun `/lapor` | publik terverifikasi, belum tersaring |

### 6.4 Halaman peta bencana

Registri `public/bencana.json`: `karhutla` (`/`), `banjir`, `pesisir`, `cuaca`, `gempa`, `udara`, `gunungapi`, `kekeringan` aktif; `longsor` mati. Di luar registri: `/prediksi` dan `/monitor` (berpeta, terkunci); `/operasi` adalah tab peta utama. Tidak ada mesin peta bersama: `public/inti/peta/` hanya berisi lapisan (`nasa.js`, `lapis.js`, `legenda.js`), tiap halaman merakit petanya sendiri. Pemilik: `banjir`, `pesisir`, `cuaca-udara` (cuaca, udara), `gempa`, `gunungapi-kering` (gunungapi, kekeringan), `prediksi`.

## 7. Layar yang sudah benar dan tidak disentuh

`/lapor/meja`, `/instansi` (tugas api), `/instansi/logpal`, `/lapor/data` (lapor-lanjutan Q15).
