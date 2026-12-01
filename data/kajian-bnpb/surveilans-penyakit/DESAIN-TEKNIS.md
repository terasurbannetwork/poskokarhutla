# DESAIN-TEKNIS: Surveilans penyakit pascabencana

Tiru Lifeline (`data/kajian-bnpb/lifeline/DESAIN-TEKNIS.md`) bagian demi bagian; yang tidak disebut di sini sama dengan Lifeline.

## Berkas

| Berkas | Isi | Pengerja |
| --- | --- | --- |
| `public/inti/surveilans_konst.js` | Konstanta tunggal: `PENYAKIT` (diare, ispa, dbd, lepto), `KELOMPOK`, `SUMBER`, `AMBANG` (HIPOTESIS, ditandai), `JENDELA_HARI`. ES module tanpa DOM, pola `public/inti/klaster.js` | inti-layar |
| `src/surveilans_sinyal.js` | Fungsi murni: agregasi per kab, data cukup, label sinyal, laju, penyamaran sel kecil (ALGORITMA 3 sampai 6). Tanpa D1, tanpa waktu sistem (waktu masuk sebagai argumen) | warga-api |
| `src/surveilans.js` | Rute baca kisi, laci, tulis lapor, koreksi, catat diteruskan. Tanpa `env.DB`. Pola `src/lifeline.js`. `NO`, `masukan`, `ujiLaju`, `dalamBP`, `bersihNama`, `polos` diimpor dari `src/siklus_kejadian.js` (sudah diekspor di sana). `aman` (`src/lifeline.js:13`) dan `adaNomor` (`:17`) lokal dan belum diekspor: SV-05 mengekspornya atau memindahkannya ke modul bersama, tidak menyalinnya | warga-api |
| `src/hak.js` bagian Surveilans | Satu-satunya tempat SQL `sv_*`; pelaku `pelakuSvBaca`, `pelakuSvTulis`; entri matriks hak. Gerbang `tests/agen/gerbang-d1.test.mjs` | warga-api |
| `public/siklus/surveilans.js`, `.css` | Kartu dan laci; model murni diuji tanpa DOM (pola `modelSel` di `public/siklus/lifeline.js`) | siklus |
| `public/inti/antre.js` (dipakai, tidak diubah bila cukup) | Antrean luring formulir | inti-layar |
| `public/bnpb/dalops*.js` | Ringkasan per kejadian | ruang-bnpb |
| `scripts/umum/surveilans_uji.py` | Uji balik sinyal memakai `pembanding.py` dan `gerbang.py`; tulis `public/data/gerbang/surveilans.json` hanya berisi hasil vonis, tanpa hitungan | pipa-umum |
| `scripts/data/skdr_impor.py` | Impor SKDR (SV-11, menunggu Q2) | pipa-data |
| `tests/warga/surveilans*.test.mjs`, `tests/agen/gerbang-surveilans.test.mjs` | Uji D1 sungguhan (`tests/warga/surveilans*`, warga-api); uji layar `tests/siklus/surveilans_model.test.mjs` (siklus); gerbang `tests/agen/gerbang-surveilans.test.mjs` (penulis-gerbang) | warga-api, siklus, penulis-gerbang |

Rute digabung ke `RUTE_SIKLUS` di `src/siklus.js` (pola `RUTE_LIFELINE`). Tidak ada berkas di `public/data/` yang memuat hitungan.

## D1

Nomor migrasi diambil saat tiket SV-01 (terakhir terpakai 0192 per 1 Des 2026; cek `migrations/` dan reservasi di `data/kajian-bnpb/*`). Idempoten (`IF NOT EXISTS`), bernomor urut, tanpa `ALTER` pada tabel orang lain.

| Tabel | Kolom dan aturan |
| --- | --- |
| `sv_laporan` | `id` INTEGER PK, `kejadian_id` NOT NULL FK `sk_kejadian`, `kab4` (CHECK panjang 4 digit), `sumber` CHECK (`pos`,`faskes`,`skdr`), `pos` TEXT (maks 80, huruf kecil, tanpa nomor), `titik_id` TEXT NULL (kode TP-), `tanggal` (CHECK format tanggal), `penyakit` CHECK (`diare`,`ispa`,`dbd`,`lepto`), `kelompok` CHECK (`balita`,`dewasa`), `kasus` INTEGER CHECK 0..9999, `nihil` INTEGER CHECK 0/1 (nihil=1 hanya bersama kasus=0), `menggantikan` INTEGER NULL FK ke `sv_laporan.id`, `oleh` TEXT (maks 40, selalu dari sesi), `dibuat` INTEGER. Tanpa UPDATE dan DELETE (append-only); uji T3 memeriksa tidak ada rute dan tidak ada pemicu yang mengubah |
| `sv_diteruskan` | `id` PK, `kejadian_id` FK, `kab4`, `catatan` (20..300 karakter, tanpa nomor), `tgl_diteruskan`, `oleh`, `dibuat`. Append-only |
| `sv_cache` | PK (`kejadian_id`, `kab4`, `sumber`, `penyakit`), `label`, `b3`, `d3`, `cakupan`, `alasan`, `dihitung`. Cache sinyal, bukan sumber kebenaran; boleh dibuang kapan saja |

Indeks: `sv_laporan (kejadian_id, kab4, sumber, tanggal)` untuk kisi dan laci; `sv_laporan (kejadian_id, kab4, sumber, pos, tanggal, penyakit, kelompok, id)` untuk mencari baris terbaru per kunci. Tiap kueri baca diuji EXPLAIN tanpa pindai penuh (pola T10 Lifeline). Kuota baca D1 (Free 5 juta baris per hari): kisi satu kejadian memuat paling banyak kab x 4 penyakit x 28 hari x pos; konstanta batas baris per permintaan ditulis di kode dan diuji; lebihnya dijawab 413 berpesan.

Pemetaan pos ke titik pengungsian: bila `titik_id` terisi dan cocok dengan meja pengungsi, jiwa dan status buka diambil dari sana (bacaan saja, lewat fungsi yang sudah ada di `src/hak.js`, tidak menulis ke meja). Pos yang tidak cocok tetap diterima sebagai teks.

Cache: hitung ulang tidak lebih sering dari 15 menit per kejadian (peta `TERAKHIR` pola `src/lifeline.js:19`), dibatasi laju per akun (`ujiLaju`). Tanpa cron. Kena batas = layani cache apa adanya.

## Rute

| Rute | Hak |
| --- | --- |
| `GET /api/siklus/kejadian/:id/surveilans?sumber=` | staf, BPBD (kab wilayahnya), Pimpinan baca (sel kecil tersamar) |
| `GET /api/siklus/kejadian/:id/surveilans/kab?kab4=&sumber=` | sama; memuat deret harian, pos belum lapor (peran staf), tautan Lifeline faskes, riwayat |
| `POST /api/siklus/kejadian/:id/surveilans` | Pusdalops, Koordalops, Super Admin; BPBD untuk kab wilayahnya (Q1). Badan: `{kab4, sumber, pos, titik_id?, tanggal, nihil?, sel: [{penyakit, kelompok, kasus}]}`, maksimal 8 sel |
| `POST /api/siklus/kejadian/:id/surveilans/koreksi` | sama; menambah baris `menggantikan` |
| `POST /api/siklus/kejadian/:id/surveilans/diteruskan` | Pusdalops, Koordalops, Super Admin |

BPBD lewat `/api/instansi/siklus/...`. Di luar wilayah BPBD, kejadian tidak ada, atau tanggal di luar jendela: 404 atau 400 seragam sesuai pola Lifeline (`NO()` dari `src/siklus_kejadian.js:22`). `oleh` tidak pernah dari badan.

## Validasi di batas kepercayaan

Badan harus objek polos (`polos`); `kab4Sah`; tanggal tidak lebih besar dari hari ini WIB dan tidak lebih kecil dari tanggal mulai kejadian; `kasus` bilangan bulat; `pos` dan catatan lewat `bersihNama` dan `adaNomor` (tolak, bukan buang); duplikat sel dalam satu badan ditolak; batas laju tulis per akun per jam. Tabel belum ada dijawab 503 berpesan "belum diaktifkan" (`aman`), bukan 500.

## Uji balik (scripts/umum)

`surveilans_uji.py uji` menjalankan swa-uji murni. `surveilans_uji.py hitung <berkas label>` membaca ekspor hitungan kejadian berlabel dari luar repo (tidak di-commit), menulis hanya vonis ke `public/data/gerbang/surveilans.json` lewat `gerbang.tulis`. Pembaca di peramban gagal-tertutup (`public/inti/gerbang.js`): berkas hilang atau rusak = pil hipotesis tetap.

## Keputusan arsitektur singkat

| ADR | Pilihan | Ditolak |
| --- | --- | --- |
| A1 | Satu tabel laporan append-only dengan `menggantikan` | Tabel terpisah per penyakit (empat tabel, empat migrasi); UPDATE di tempat (riwayat hilang) |
| A2 | Sinyal dihitung saat buka dengan cache 15 menit | Cron per jam (ranjau kuota baca) |
| A3 | Konstanta bersama di `public/inti` | Salinan daftar penyakit di Worker dan layar |
| A4 | Tautan Lifeline lewat baca, tanpa tulisan balik | Isyarat penyakit ke usulan faskes (Q11 bawaan: tidak) |
| A5 | Tanpa R2 dan tanpa berkas publik | Ekspor harian ke R2 (belum ada kebutuhan; data kesehatan lebih aman di D1 berhak) |
