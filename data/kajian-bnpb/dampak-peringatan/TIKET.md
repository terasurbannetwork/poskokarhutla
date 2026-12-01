# TIKET: Dampak peringatan dini (DP-*)

Kerjakan urut menurut kolom Menunggu. Tiap tiket hanya cakupannya. Bukti siap = perintah di RENCANA-UJI yang disebut. Pertanyaan terbuka tidak dijawab dengan karangan. Mesin lebih dulu (DP-01 sampai DP-09 beserta DP-02b, DP-26, DP-27), lalu tiap layar sebagai tiket sendiri dengan pemilik berkasnya (`ilmu.mjs pemilik`). Pemeriksa bersih tiap tiket: lihat DESAIN-TEKNIS, bagian Pengerja dan pemeriksa.

| Tiket | Cakupan | Pengerja | Bukti siap | Menunggu |
| --- | --- | --- | --- | --- |
| DP-00 | Daftarkan pemilik berkas di `scripts/agents/roster.json`: `scripts/siklus/dampak_peringatan.py`, `scripts/siklus/kelas_kab.py`, `public/data/kelas_bahaya_kab.json` ke `siklus`; `scripts/prediksi/status_prakiraan*` dan `public/prediksi/data/status_arsip/**` ke `prediksi`; `public/inti/dampak_peringatan.*` ke `inti-layar`; `src/dampak_peringatan.js` ke `warga-api`; `tests/dampak-peringatan/**` ke `penulis-gerbang`; `npm run agents:build`; bagian "baca dulu, baru bangun" di AGENTS.md §2 untuk `data/kajian-bnpb/dampak-peringatan/` | mekanik-mesin | `npm run uji:agen` (termasuk `gerbang-paket-modul` dan `gerbang-ilmu-agent`) | |
| DP-01 | Periksa umpan nyata: bentuk `GET /api/cuaca/nowcast`, kumpulkan semua nama `event` dan nilai `severity` dari arsip, tulis temuan di ALGORITMA 2 (kunci pemetaan Q4); periksa baca-saja layanan ArcGIS `nowcasting_public` sublayer 2 untuk Q11, tanpa memakainya | cuaca-udara | catatan temuan di ALGORITMA 2; daftar nama peristiwa terbukti | DP-00 |
| DP-02 | `dampak_peringatan.py` bagian pembaca: umpan CAP dari Worker (bukan `peringatan.py`, D2), kesegaran 3 jam, pemetaan bahaya, `tak_dipetakan`, kab tersentuh = poligon berpotongan dengan geometri kab `public/geo/kabupaten/` (D35), sidik himpunan poligon dan lewati hitung keterpaparan (status tetap dihitung), konstanta `KATA_DILARANG` (D32) | siklus | `--cek` P1, P2, P7, P9, P13, P23 | DP-01 |
| DP-02b | Tabel kelas bahaya nasional K (D34): `scripts/siklus/kelas_kab.py` mengelaskan sampel bangunan 514 kab lewat `bahaya_kelas.sampel` untuk banjir dan longsor (jeda 2 detik sesuai registri, bisa dilanjutkan seperti `risiko_bnpb.py --bangun`, ukuran sampel tertulis di berkasnya), dibangun bulanan, keluaran `public/data/kelas_bahaya_kab.json` di-commit; langkah bulanan workflow diputuskan `mekanik-mesin` di DP-08; tak terliput tidak pernah rendah | siklus | `--cek` P26; jumlah kab 514 di keluaran | DP-00; prasyarat DP-05 |
| DP-03 | Penduduk dan kelas bahaya: perluas `scripts/siklus/paparan.py` (tetap satu mesin) supaya keluarannya memuat jiwa per desa, per kelas bahaya per desa, balita dan lansia per desa, dan laki-laki dan perempuan per desa (dari DP-27); panggil `zona_dari_bagian` dan `hitung_kab`; `bulat`; daftar izin publik; label "penduduk di area peringatan BMKG" (D31). Uji emas membuktikan keluaran lama kab, kecamatan, dan zona tidak berubah | siklus | `--cek` P3, P5, P6, P8, P14, P16, P18, P21, P22, P24; uji integrasi nyata 1 (RENCANA-UJI) | DP-02, DP-27; Q1 |
| DP-04 | Fasilitas per sumber, tidak pernah dijumlah: `fasilitas.py` F2.4 dengan zona yang sama; skema `sekolah_dapodik`, `faskes_osm` dan seterusnya, null bila tanpa sumber; nama dan titik hanya berkas staf; nama desa dari `public/data/desa_cari.json` | siklus | `--cek` P15, P27 | DP-03; DP-26 untuk cakupan nasional |
| DP-05 | `status_prakiraan.py` untuk banjir, longsor, cuaca ekstrem per tanggal sasaran 0 sampai 3: P dari `prediksi.json` dan `lalu.json`, R hanya hari 0, K dari tabel DP-02b, tabel terkunci, kesegaran, `pemicu`, `sebagian`; status selalu dihitung ulang; `status_prakiraan_kriteria.json` dan sidik ditulis sebelum uji dibuka; uji kesetaraan Python-JS dengan `scripts/umum/setara.mjs` terhadap `besok_inti.js` | prediksi | `--cek` P10, P11, P12; `validasi-model` | DP-02b, DP-03; Q6 |
| DP-06 | Status karhutla (kode KHT): tentukan SATU berkas sumber status per kluster atau per kab dari pipeline karhutla yang sudah terbit dan catat di ALGORITMA 5.1; maksimum kluster aktif per kab; nama tingkat dari registri; kab tanpa kluster = tingkat 0 hanya bila segar; pil hipotesis tetap sampai `ujibalik_status.json` memberi vonis "lulus" (periksa ulang vonis, per 26 Nov 2026 semua "tidak lulus") | prediksi | `--cek` P17; `validasi-model` | DP-05 |
| DP-07 | Uji balik status banjir, longsor, cuaca per tanggal sasaran lewat gerbang: label DIBI dan logbook terpisah, pembanding persistensi dan klimatologi pada jumlah alarm sama, selang 95 persen, `public/data/gerbang/status_prakiraan.json`; arsip harian `status_arsip/` append-only dari putaran pertama sesudah 07.00 WIB (D36) | prediksi | `--cek` P19, P20; `validasi-model` memeriksa tidak ada kebocoran waktu | DP-05; arsip prospektif butuh waktu |
| DP-08 | Workflow `.github/workflows/dampak_peringatan.yml` (menit 20 tiap jam) dan langkah bulanan untuk `kelas_kab.py`; unggah ke R2 `dampak_peringatan/` dengan `CLOUDFLARE_API_TOKEN` dan `CLOUDFLARE_ACCOUNT_ID` (sudah ada di GitHub); arsip harian ke repo; tanpa commit per jam | mekanik-mesin | `workflow_dispatch` sekali di `main`; berkas R2 ada | DP-04, DP-05; Q3 |
| DP-09 | Rute Worker: `GET /api/dampak-peringatan/ringkas` dan `/status` (publik, cache tepi, batas laju), `/desa?kab=` (sesi staf) di `src/dampak_peringatan.js`; pendaftaran rute di `src/worker.js` (blok `...RUTE_*`) dan entri hak di `src/hak.js`; `tests/warga/dampak_peringatan.test.mjs` | warga-api | N15; `npm run uji:warga`; `guard-api` dan `security-reviewer` | DP-08; Q2 |
| DP-10 | Modul bersama `public/inti/dampak_peringatan.js` dan `.css`: lapisan peta status, poligon BMKG, kartu kab; fungsi murni dan penggambar terpisah; warna hijau dan abu khusus modul (D33), token dipilih di sini; skema registri: tambah `status_dampak` ke `LAYAR_LIST` di `scripts/umum/bencana.py` (pemilik `pipa-umum`), `status_dampak: []` di semua entri `public/bencana.json`, bangkitkan `src/bencana.generated.js`; teks lewat `bahasa-indonesia-plain`; panduan `modern-web-guidance` dirujuk dulu | inti-layar (bersama pipa-umum untuk `bencana.py`) | N1, N2, N3, N10, N11, N13, N14, N19; `python3 -I scripts/umum/bencana.py uji`; golden registri PB-03; `inp-reviewer`, `selera-angka` | DP-09 |
| DP-11 | Alun-alun `/lapor`: saklar dua arah Kejadian dan Peringatan (bawaan Kejadian), tampilan Peringatan memakai modul DP-10, baris kecil "Status prakiraan" di kartu kejadian; paket `kabar-alun` tidak berubah selain itu; tangkapan layar desktop dan HP | layar-peta | N8, N9; tinjau `http://localhost:8800/lapor/`; `inp-reviewer` | DP-10; KA-06 |
| DP-12 | `/prediksi` tab Besok: status per kab per bahaya, "penduduk di area peringatan BMKG" per kab di blok terpisah (tidak menggantikan kolom Jiwa dan jiwa terpapar aturan dampak, D31), jumlah fasilitas per sumber; tanpa tabel per desa | prediksi | N12, N17; tinjau `http://localhost:8800/prediksi`; `selera-angka` | DP-10 |
| DP-13 | Notifikasi: migrasi D1 baru idempoten (nomor bebas berikutnya, saat ini 0180) untuk `pw_kendali_status` dan `pw_kirim_harian` (D30; `pw_kendali.kunci` tidak bisa diubah); `status.json` sebagai pemicu tambahan di `jalankanPeringatan` berbagi `pw_status` dengan pemicu `prediksi.json`; paling banyak satu notifikasi per perangkat per kab per jenis per hari WIB lintas kedua pemicu; teks dengan nama wilayah, label hipotesis, tanpa angka; tidak ada kanal baru; uji `tests/lapor/peringatan.test.mjs` diperluas | warga-api | N4, N5, N18; `migrasi-idempoten`; `npm run uji:warga`; uji perangkat dengan `PW_UJI` (pwa Q17) | DP-09; pwa-peringatan PW-07; Q13, Q18 |
| DP-14 | Hanya menyalakan registri: isi `kemampuan.layar.status_dampak` di `public/bencana.json` untuk karhutla `["kht"]`, banjir `["bnj","lsr"]`, cuaca `["cex"]`; entri `longsor` tetap `[]` (status mati, layar induk banjir); bangkitkan ulang `src/bencana.generated.js` | inti-layar | N10; `python3 -I scripts/umum/bencana.py uji`; golden registri | DP-06, DP-10 |
| DP-15 | Dalops `/bnpb/dalops`: membangun seksi Dampak peringatan sendiri (peta status dan poligon, tabel per desa, fasilitas bernama per sumber, laki-laki dan perempuan perkiraan, CSV); tanpa data laporan warga; tidak bergantung pada seksi "Prakiraan dan kejadian" (paket `prediksi-kejadian`, PK-* belum tentu terbangun), hanya diletakkan dan ditautkan di dekatnya bila seksi itu ada | ruang-bnpb | N6; tinjau `http://localhost:8800/bnpb/dalops`; `selera-angka`, `inp-reviewer`; tidak melanggar `prediksi-kejadian` D1 dan D2 | DP-09 |
| DP-16 | Layar Pimpinan: satu kartu ringkas dan tautan ke Dalops | ruang-bnpb | N7; tinjau `http://localhost:8800/admin/pimpinan` | DP-15 |
| DP-17 | Aktifkan di peta karhutla `public/index.html`: satu baris pemasangan modul DP-10, bahaya `kht`, nama tingkat dari registri | layar-peta | N11; tinjau `http://localhost:8800/`; `inp-reviewer` | DP-14 |
| DP-18 | Aktifkan di `/banjir`: peta utama (bahaya `bnj`) dan tab Longsor (`public/banjir/longsor.js`, bahaya `lsr`); `/longsor` bukan halaman. Menggabung DP-19 lama | banjir | N11; tinjau `http://localhost:8800/banjir` dan `http://localhost:8800/banjir/#longsor` | DP-14 |
| DP-19 | Digabung ke DP-18 (tidak dipakai) | | | |
| DP-20 | Aktifkan di `/cuaca`: bahaya `cex` | cuaca-udara | N11; tinjau `http://localhost:8800/cuaca` | DP-14 |
| DP-21 | Halaman metode di `/docs`: cara hitung, batas ketelitian (poligon dan batas kab, anggapan merata, rasio jenis kelamin, arsip kasar), tabel status, arti Normal; rujukan berkas dan baris | docs-situs | `python3 -I scripts/docs/bangun.py --cek` | DP-07 |
| DP-22 | Gerbang `tests/agen/gerbang-dampak-peringatan.test.mjs`: `KATA_DILARANG` Python dan JS sama (D32), tanpa kunci desa di publik, satu modul bersama, kunci registri, pembulatan, tanpa literal warna baru | penulis-gerbang | P25; `npm run uji:agen` | DP-10 |
| DP-23 | Status kekeringan dan gelombang (K15): pemicu dari status kekeringan wilayah kita (`public/data/kekeringan_wilayah.json`) dan prakiraan gelombang `/prediksi` (GEL), tabel dikunci dan disidik sebelum uji, berpil hipotesis; nyalakan di halaman kekeringan dan pesisir lewat registri | prediksi | `--cek` P baru; `validasi-model` | DP-07 |
| DP-24 | Ditutup (K16): hanya CAP BMKG | | | |
| DP-25 | Penduduk terpapar karhutla (K17): zona kluster aktif `public/data/kluster.json` ditambah radius tertulis, dihitung lewat `paparan.py` yang sama, berlabel perkiraan | siklus | `--cek` P baru | DP-03, DP-06 |
| DP-26 | Fasilitas OSM semua provinsi (K12): perluas penarik `scripts/scrape/fasilitas.py` atau `osm_nasional.py` ke 38 provinsi, pisahkan rumah sakit dan puskesmas bila tag OSM memungkinkan, keluaran tetap satu berkas | pipa-data | jumlah provinsi di keluaran 38; `--cek` penarik | DP-00 |
| DP-27 | Laki-laki dan perempuan (K13, D29): tambahkan `pria` dan `wanita` ke `FIELD` dan baris desa di `scripts/bnpb/terpapar.py` tanpa mengubah keluaran yang ada (uji emas); pemeriksaan silang per kab terhadap HDX COD-PS adm2 2020 (`M_TL`, `F_TL`), selisih besar dicatat; catat tahun dan lisensi yang tidak tertulis; dikonsumsi `paparan.py` di DP-03 | ruang-bnpb | `python3 -I scripts/bnpb/terpapar.py --cek`; P22; uji emas keluaran lama sama | DP-00 |
| DP-28 | Status prakiraan ikut sinyal Tangga (K14): `scripts/prediksi/tangga.py` membaca status sebagai masukan terpisah, sinyal berpil hipotesis sampai DP-07 lulus; catat penggantian di `data/kajian-bnpb/tangga/KEPUTUSAN-TANGGA.md` | prediksi | uji `tests/prediksi/**`; `validasi-model` | DP-05 |

## Catatan

- DP-02 sampai DP-04 boleh satu commit bila semua `--cek` hijau.
- Kandidat paket berikutnya, bukan tiket di sini: kartu ONI dan IOD, debit GloFAS, rekomendasi per audiens (Q7), status asap dan gelombang, Laporan Berkala (Q14).
- Selama DP-07 belum lulus (n kurang dari 30 atau selang menyentuh nol), semua layar tampil dengan pil hipotesis; layar tidak dihambat menunggu uji. Karhutla tetap hipotesis sampai `ujibalik_status.json` lulus.
- Subagen tidak commit dan tidak push; sesi induk yang melakukannya.

## Status 1 Des 2026

Diperiksa dari commit; semua tiket yang tidak digabung atau ditutup sudah ada commit-nya.

| Tiket | Status | Bukti |
| --- | --- | --- |
| DP-00, DP-01 | selesai | 5a4f2930a |
| DP-02, DP-02b | selesai | 13b04f88e, eadf83cfd, 70c89b5c2 |
| DP-03, DP-04, DP-25 | selesai | 81b3ad2f0, 107c77aba |
| DP-05 | selesai | ec9ae9a72 |
| DP-06 | selesai | 7705bffc8 |
| DP-07 | selesai (tetap hipotesis) | daa895c73; uji balik jalan, pil hipotesis berlaku sampai lulus |
| DP-08 | selesai | 19c17289b, 52bc98fda |
| DP-09 | selesai | 0f8791fdd, 184fdea2b |
| DP-10, DP-23 | selesai | fbe9af232 |
| DP-11 | selesai | c0b73319a |
| DP-12, DP-15, DP-16 | selesai | a68e40806 |
| DP-13 | selesai di kode | 89f51cea7; migrasi 0184 menunggu diterapkan pemilik di D1 produksi (pemicu lama tetap jalan tanpa migrasi) |
| DP-14 | selesai | af2b6041d |
| DP-17 | selesai | 7de19f468, 9f988ee95 |
| DP-18 | selesai | 9290867d4 |
| DP-19 | digabung ke DP-18 | |
| DP-20 | selesai | 2b964d440 |
| DP-21 | selesai | 366d7a755 |
| DP-22 | selesai | 117c1698a |
| DP-24 | ditutup (K16) | hanya CAP BMKG |
| DP-26 | selesai | 8295322c0, 1d09bf453 |
| DP-27 | selesai | 84793f0c5 |
| DP-28 | selesai | ef0a48f4e |
