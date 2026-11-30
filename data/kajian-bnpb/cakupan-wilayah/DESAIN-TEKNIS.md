# DESAIN-TEKNIS: Akun BPBD hanya melihat daerahnya

## 1. Berkas dan pemilik

| Berkas | Ubah | Pemilik |
| --- | --- | --- |
| `src/lapor_meja_hak.js` | tambah `dalamCakupanDalops` (murni), alias `cakupanBpbd = cakupanMeja`; perluas `bakuKab` (ALGORITMA 2.1) | `warga-api` |
| `src/profil_konst.js`, `src/profil_sesi.js`, `src/profil.js` | `KUKI_PATH` jadi `["/"]`; `kukiProfil` dan `hapusKuki` selalu ikut mengirim penghapus untuk tiga Path lama, saat terbit (PIN, `:212`) dan saat hapus (ganti profil dan keluar, `:76`, `:233`) (D1) | `warga-api` |
| `src/instansi.js` | `akunDariProfil` (D18); `saya` menambah `wilayah_bpbd`; rute halaman `GET /instansi/dalops` | `warga-api` |
| `src/gerbang_halaman.js` | `HALAMAN_BPBD` (halaman dan tab yang diizinkan, Q12), `arahBpbd(path)` ditulis sendiri (D17), `bolehHalaman` mengenal BPBD (D19) | `warga-api` |
| `src/worker.js` | gerbang halaman terkunci memeriksa `akunDariProfil` sesudah pemirsa; `layaniHTML` menulis `data-bpbd-wilayah` dan `data-bpbd-tab` dan memasang `private, no-store`, `vary: cookie`, tanpa `ETag`, bila atribut ditulis (di host mana pun, seperti `pmTab`); `sesiMenu` mengenal sesi profil (D19) | `warga-api` |
| `src/monitor.js` | pembaca pihak (`:33`) menerima `akunDariProfil`, jadi berlaku untuk `/api/monitor`, `/api/pantau/ringkas`, media, thumb, dan `POST /api/monitor/baca` (D18, K8) | `warga-api` |
| `tests/warga/profil.test.mjs`; `data/kajian-bnpb/profil-bpbd/DESAIN-TEKNIS.md` (§4), `ALGORITMA.md` (`:106`, `:122`), `ALUR.md` (`:68`), `RENCANA-UJI.md` (UP-6, UP-25) | pernyataan tiga Path kuki (`:396` `deepEqual`, `:401` panjang 3) diganti Path `/` dan penghapus Path lama, dengan rujukan ke KEPUTUSAN-CAKUPAN K7 | `warga-api` |
| `src/dalops.js` | rute BPBD baru; `data()` dipisah jadi `bacaR2(env, jenis)` dipakai rute staf dan BPBD; konstanta `JENIS_DALOPS` **dibuat** dari daftar rute yang sekarang ditulis langsung di `:27-39` | `warga-api` |
| `src/dalops_tindak.js` | `GET` tersaring untuk BPBD, tanpa `POST` | `warga-api` |
| `src/peta_situs.js` | entri `/instansi/dalops` grup `kerja` pintu `instansi` | `warga-api` |
| `public/inti/wilayah_bpbd.js`, `.css` | baca atribut atau `saya`, `cocok()`, saring titik ke poligon, pil wilayah | `inti-layar` |
| `public/bnpb/dalops*.js` | mode BPBD: dasar API, sembunyi bagian staf, kepala BPBD | `ruang-bnpb` |
| `public/bnpb/data_bencana.js`, `public/bnpb/data_bencana_halaman.js` | wilayah dari `saya` dalam mode instansi, pil wilayah | `ruang-bnpb` |
| `public/index.html` | `BPBD_TAB` sejajar `PEMIRSA`, `bukaTab` (tab Dalops ke `/instansi/dalops`), terbang ke daerah, saring Insight, Simulasi, Berita, Dampak, Tren (Q12) | `layar-peta` |
| modul tab peta utama yang menyaring isinya (berita, dampak, tren) | saring butir lewat `cocok()` | cek `ilmu.mjs pemilik` per berkas |
| `public/lapor/alun_kabar.js`, `public/lapor/hari-ini.html` dan modulnya | saring kabar resmi, kejadian hari ini, laporan warga terverifikasi | `layar-peta` |
| halaman peta bencana: `public/banjir/**` (`banjir`), `public/pesisir/**` (`pesisir`), `public/cuaca/**` dan `public/udara/**` (`cuaca-udara`), `public/gempa/**` (`gempa`), `public/gunungapi/**` dan `public/kekeringan/**` (`gunungapi-kering`), `public/prediksi/**` (`prediksi`), `public/monitor*` (cek `ilmu.mjs pemilik`) | pasang `wilayah_bpbd.js` per halaman (tidak ada mesin peta bersama) | pemilik tiap halaman |
| `tests/warga/cakupan_dalops.test.mjs`, `tests/warga/cakupan_gerbang.test.mjs` | uji rute dan gerbang halaman | `warga-api` |
| `tests/agen/gerbang-cakupan-wilayah.test.mjs` | gerbang GC-1..GC-7 | `penulis-gerbang` |

`node scripts/agents/ilmu.mjs pemilik <berkas>` wajib dijalankan di tiap tiket; berkas baru tanpa pemilik didaftarkan di `scripts/agents/roster.json` lewat CW-00.

## 2. Tanpa migrasi

Tidak ada tabel, kolom, trigger, atau secret baru. `instansi_akun`, `instansi_profil`, `instansi_sesi_profil` dibaca apa adanya. Satu perubahan konfigurasi: Path kuki `sesi_profil` (D1).

## 3. Kuki dan gerbang halaman

| Hal | Sekarang | Sesudah |
| --- | --- | --- |
| `sesi_profil` Path | `/instansi`, `/api/instansi`, `/api/lapor` (`src/profil_konst.js:25`) | `/` saja; tiap terbit dan tiap hapus ikut mengirim penghapus untuk tiga Path lama (D1) |
| `sesi_instansi` Path | `/instansi`, `/api/instansi` | tidak berubah |
| Gerbang halaman terkunci (`src/worker.js`) | admin, `stafPeran`, lalu pemirsa (`arahPemirsa`); lainnya 303 `/masuk` | sama, lalu `akunDariProfil`: sah dan `arahBpbd` null → lolos; sah dan halaman tidak diizinkan → 303 `/instansi`; tidak sah → 303 `/masuk` |
| `layaniHTML` (`src/worker.js:782-829`) | menulis `data-pemirsa-tab` untuk pemirsa (`:812`); `private, no-store` hanya bila `pmTab`, host terkunci, atau `/uji-lapangan` | juga menulis `data-bpbd-wilayah` (semua halaman peta dan `/lapor`) dan `data-bpbd-tab` (peta utama) bila sesi profil sah; atribut BPBD memicu `private, no-store`, `vary: cookie`, dan membuang `ETag` dari ASSETS di host mana pun (HTML anonim tidak boleh membawa atribut per orang, `public/risiko7.js:3`) |
| `sesiMenu` dan `bolehHalaman` | hanya `sesi_instansi`, yang tidak sampai ke `/api/peta-situs` | mengenal sesi profil BPBD (D19) |
| `tolakOrigin` | `sesi_profil` sudah ada di regex (profil-bpbd DESAIN-TEKNIS 4) | tidak berubah; kini berlaku di semua POST yang membawa kuki itu, jadi `security-reviewer` memeriksa POST publik lintas situs yang sah (bila ada) di CW-01 |

`akunDariProfil` hanya dipanggil bila kuki `sesi_profil` ada di permintaan, jadi pengunjung tanpa kuki tidak menambah baca D1.

## 4. Rute

| Rute | Hak | Jawab |
| --- | --- | --- |
| `GET /instansi/dalops` | `akunAktif` (sesi akun dan profil); jenis pemda | halaman `dalops` lewat `halamanBnpbPublik(env, url, "dalops", {pribadi: true})` (berkas `public/bnpb/dalops.html` yang sama dengan staf); tanpa sesi 303 ke `/instansi` (pola `/instansi/data-bencana`, `src/instansi.js:1764`); sesi staf 303 ke `/bnpb/dalops` |
| `GET /api/instansi/dalops/:jenis` | `akunAktif`, `cakupanBpbd` tidak null | berkas R2 `dalops/<jenis>.json` tersaring (ALGORITMA 2); jenis di luar daftar 404; `udara` 404 (D12); `cache-control: private, no-store`, `vary: cookie` |
| `GET /api/instansi/dalops/tindak` | sama | status terkini tersaring (ALGORITMA 6) |
| `GET /api/instansi/dalops/tindak/riwayat?kunci=` | sama | riwayat; kunci di luar cakupan 403; pengisi "Pusdalops BNPB" |
| `GET /api/instansi/saya` | tidak berubah | menambah `wilayah_bpbd: {tingkat, prov, kab, label}` hanya bila sesi profil aktif |
| `GET /api/monitor`, `POST /api/monitor/baca`, media monitor | `akunAktif` atau `akunDariProfil` | tidak berubah isinya; tetap tersaring `lingkupSql` |

Daftar jenis Dalops dari satu konstanta `JENIS_DALOPS`. Rute `/api/dalops/*` staf tidak diubah perilakunya.

## 5. Biaya

Rute kerja BPBD: satu baca D1 untuk sesi (sudah ada di `akunAktif`) plus satu baca R2. Halaman peta untuk BPBD: satu baca D1 per muat halaman, hanya bila kuki ada. Saringan Dalops dikerjakan di memori Worker; berkas Dalops terbesar diukur di CW-02 (batas waktu CPU Worker Free 10 ms; bila lewat, saringan dipindah ke pipeline sebagai berkas per provinsi, keputusan pemilik).

## 6. Dalops di peramban

`public/bnpb/dalops.js` menentukan mode dari `location.pathname`: diawali `/instansi/` → mode BPBD. Mode menetapkan:

- `DASAR = "/api/instansi/dalops"` (bukan `/api/dalops`);
- identitas dari `/api/instansi/saya` (bukan `/api/meja/saya`, `/api/akademisi/saya`);
- menu dari `/api/instansi/peta-situs` (bukan `menu_pusdalops.js` dengan `/api/peta-situs`);
- bagian yang tidak dirakit dan panggilannya tidak pernah dilakukan: logbook harian (`/api/logbook/hari`), meja catatan dan Laporan Masuk staf (`/api/meja/catatan`, `POST /api/meja/catatan/<id>`, `/api/meja/saya`, `/api/akademisi/saya`), rincian dampak per desa (`/api/dampak-peringatan/desa`), Lifeline (`/api/siklus/kejadian`, `/lifeline`, Q9), semua tulisan (`POST /api/dalops/tindak`, `/api/meja/dummy`, `/api/dalops/laporan/dummy`);
- tetap diambil: `/api/lapor/meja` dan `/api/lapor/meja/rekon` (sudah tersaring `hakMeja` untuk sesi profil), `/api/dampak-peringatan/ringkas` dan `/status` (publik), berkas publik (`/data/**`, `/banjir/data/**`, `/gempa/data/**`, `/lambang/kabkota.json`), lalu yang publik disaring tampilannya dengan `wilayah_bpbd.js` `cocok()`.

Daftar ini dibekukan di gerbang GC-6; panggilan staf baru di `dalops*.js` harus masuk ke salah satu kelompok di atas. Mode bukan pengaman: Worker tetap menolak rute staf untuk sesi BPBD.

## 7. Rancangan yang ditolak

| No | Pilihan | Ditolak karena |
| --- | --- | --- |
| A1 | Satu URL `/bnpb/dalops` untuk staf dan BPBD, disaring server (pola meja lapor-ai D98) | Sesudah D1 kuki profil sampai ke `/bnpb/dalops`, tetapi Dalops adalah layar kerja yang butuh sesi akun juga (D2), dan `sesi_instansi` tidak sampai ke sana; membuka jalan ini berarti mengubah gerbang halaman staf (`PERAN_DALOPS`) dan semua rute `/api/dalops/*`. Pemilik boleh membalik pilihan ini sebelum CW-01 |
| A2 | Petunjuk wilayah di `localStorage` yang ditulis `/instansi` | Halaman peta terkunci untuk BPBD, jadi petunjuk tidak pernah terpakai; diganti atribut dari Worker (K7, D7) |
| A3 | Berkas Dalops per provinsi di R2 dari pipeline | Mengubah pipeline `pipa-data` tanpa kebutuhan terukur; dipakai hanya bila ukuran lewat batas (bagian 5) |
| A4 | Mengalihkan ke peta utama sesudah PIN | Mengubah alur profil-bpbd (K5) |
| A5 | Menulis daftar tab BPBD ke `data-pemirsa-tab` | CSS untuk pemirsa ikut menyembunyikan menu bencana di kepala, memutus navigasi ke halaman peta bencana; daftar pemirsa juga melewati `TAB_SEMBUNYI` |
| A6 | Melebarkan `sesi_instansi` ke `/` | Ditolak profil-bpbd A7; halaman peta cukup sesi profil (D2) |
