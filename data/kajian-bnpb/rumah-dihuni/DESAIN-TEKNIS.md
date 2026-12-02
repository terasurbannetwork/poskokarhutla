# DESAIN-TEKNIS: Rumah Dihuni

Ruang lingkup: Cloudflare Worker + D1 + R2, layar vanilla JS tanpa build, pola seperti Siklus F4 (`src/siklus_pulih.js`). Nomor migrasi diambil saat tiket (0193 sudah diklaim paket pos-komando dan pengungsian-terpadu; nomor diambil saat tiket, cek ulang folder `migrations/` saat itu). Pemilik menerapkan migrasi di D1 produksi (batas mati AGENTS.md bagian 9).

## 1. Berkas

| Berkas | Isi | Pemilik |
| --- | --- | --- |
| `migrations/NNNN_rumah_dihuni.sql` | tabel `rd_*`, indeks, pemicu | warga-api (+ migrasi-idempoten) |
| `migrations/NNNN_segel_rd.sql` | bangun ulang `segel` dengan `jenis` tambah `rd`, mengikuti `0179_segel_berkala.sql` | warga-api |
| `src/rumah_dihuni.js` | rute (tanpa SQL), tabel rute gaya `src/siklus_pulih.js:273`, didaftarkan di gabungan rute `src/siklus.js` | warga-api |
| `src/rumah_dihuni_hitung.js` | fungsi murni ALGORITMA: mesin tahap, impor CSV, tanda, papan, isi beku | warga-api |
| bagian "Rumah Dihuni" di `src/hak.js` | `MATRIKS_RD`, semua SQL `rd_*` | warga-api |
| `src/segel.js` (sambungan kecil) | `isiSumber` jenis `rd`, `batchBersegel` untuk serah terima | warga-api |
| `public/siklus/rumah.js`, `rumah.css` | tab Rumah, papan, laci riwayat | siklus |
| `public/siklus/rumah_foto.html`, `rumah_foto.js` | layar fasilitator seluler, memakai `public/petugas/stempel.js` dan `public/inti/antre.js` lewat impor | siklus (hanya mengimpor milik lapangan dan inti-layar) |
| `tests/warga/rd_*.test.mjs`, `tests/siklus/rumah_*.test.mjs` | uji integrasi dan murni | penulis-gerbang, warga-api, siklus |
| `data/kajian-bnpb/rumah-dihuni/**` | paket ini | pemilik repo |

Tidak ada folder baru di `public/` atau `scripts/`, sehingga gerbang folder modul baru tidak terpicu; bagian "baca dulu, baru bangun" di AGENTS.md tetap ditambahkan (sebagai tugas pemilik sesi induk).

## 2. Skema D1 (rancangan, nama kolom bisa disempurnakan di RD-01)

Konvensi mengikuti `lj_*`: id 16 karakter, waktu ms epoch UTC, JSON dengan `json_valid`, CHECK panjang, `IF NOT EXISTS`, tanpa data contoh.

```sql
rd_rumah(
  id TEXT PK CHECK(length(id)=16),
  kejadian_id TEXT NOT NULL REFERENCES sk_kejadian(id),   -- KJ-...
  kab4 TEXT NOT NULL CHECK(length(kab4)=4 AND kab4 NOT GLOB '*[^0-9]*'),
  desa TEXT, kec TEXT,
  lat REAL, lon REAL,                                     -- bbox seperti lj_objek; keduanya null atau keduanya ada
  tingkat TEXT NOT NULL CHECK(tingkat IN ('rb','rs','rr')),
  tahap TEXT NOT NULL CHECK(tahap IN ('terverifikasi','bersk','danacair','dibangun','selesai_bangun','serah_terima','dihuni','ditolak','mundur')),
  sumber TEXT NOT NULL CHECK(sumber IN ('lj','impor','manual')),
  lj_objek TEXT UNIQUE REFERENCES lj_objek(id),
  pribadi TEXT CHECK(pribadi IS NULL OR (json_valid(pribadi) AND length(pribadi)<=2000)),  -- kk, pemilik, nik_kk, alamat, hp
  sk_nomor TEXT, sk_tanggal TEXT, sk_penerbit TEXT,
  tahap_sejak INTEGER NOT NULL,                           -- untuk macet
  ditutup INTEGER,                                        -- awal hitungan 5 tahun
  dibuat INTEGER NOT NULL, diubah INTEGER NOT NULL, rev INTEGER NOT NULL DEFAULT 0,
  oleh TEXT NOT NULL CHECK(length(oleh) BETWEEN 1 AND 64) )
rd_jejak(                                                 -- append-only
  id TEXT PK, rumah TEXT NOT NULL REFERENCES rd_rumah(id),
  aksi TEXT NOT NULL,                                      -- masuk, maju, tolak, mundur, balik, sk, dana, foto, sanggah, serah, kunjung, koreksi
  dari TEXT, ke TEXT, catatan TEXT CHECK(catatan IS NULL OR length(catatan)<=300),
  oleh TEXT NOT NULL, waktu INTEGER NOT NULL )
rd_dana(                                                  -- append-only; terkunci peran
  id TEXT PK, rumah TEXT NOT NULL REFERENCES rd_rumah(id),
  nomor_tahap INTEGER CHECK(nomor_tahap BETWEEN 1 AND 5),
  nilai INTEGER NOT NULL CHECK(nilai BETWEEN 1 AND 1000000000),
  tgl TEXT NOT NULL, rujukan TEXT CHECK(length(rujukan)<=120),
  batal_dari TEXT REFERENCES rd_dana(id), oleh TEXT NOT NULL, waktu INTEGER NOT NULL )
rd_foto(
  id TEXT PK, rumah TEXT NOT NULL REFERENCES rd_rumah(id),
  titik TEXT CHECK(titik IN ('mulai','tengah','selesai','serah','kunjungan','berita_acara')),
  r2 TEXT NOT NULL, sidik TEXT NOT NULL,                   -- sha256 byte JPEG tanpa EXIF
  lat REAL, lon REAL, jarak_m REAL, waktu_ambil INTEGER, waktu_server INTEGER NOT NULL,
  tanda TEXT,                                              -- foto_jauh, foto_lama, foto_dobel, tanpa_koordinat
  status TEXT NOT NULL DEFAULT 'menunggu' CHECK(status IN ('menunggu','diterima','ditolak')),
  alasan TEXT, klien_id TEXT UNIQUE, oleh TEXT NOT NULL )
rd_serah(                                                 -- versi beku; tidak pernah ditimpa
  rumah TEXT NOT NULL REFERENCES rd_rumah(id), versi INTEGER NOT NULL,
  isi TEXT NOT NULL CHECK(json_valid(isi)), sidik TEXT NOT NULL,
  no_ba TEXT, tgl_ba TEXT, oleh TEXT NOT NULL, waktu INTEGER NOT NULL, PRIMARY KEY(rumah, versi) )
rd_tugas( rumah TEXT REFERENCES rd_rumah(id), petugas TEXT, oleh TEXT, waktu INTEGER )   -- penunjukan fasilitator; id petugas, bukan nama
```

Pemicu: `rd_jejak`, `rd_dana`, `rd_serah` menolak `UPDATE` dan `DELETE` (sidik migrasi beku di `tests/agen/fixtures`, pola migrasi lain; `migrasi-idempoten` memeriksa). `rd_rumah.tahap` hanya berubah dalam batch yang juga menyisipkan baris `rd_jejak`. Indeks: `(kejadian_id, kab4, tahap)`, `(rumah)` pada anak, `(sidik)` pada `rd_foto` untuk `foto_dobel`.

## 3. Rute (semua di bawah sesi; tidak ada rute publik kecuali verifikasi segel yang sudah ada)

| Rute | Peran | Isi |
| --- | --- | --- |
| `GET /api/siklus/rumah?kejadian=&kab4=&tahap=&tanda=&hal=` | STAF, BP, BPBD wilayah | daftar 50 per halaman, tanpa `pribadi` kecuali peran berhak |
| `GET /api/siklus/rumah/papan?kejadian=` | STAF, BP, BPBD wilayah | hitungan per kab, selisih terhadap `rehab` dan Jitupasna |
| `GET /api/siklus/rumah/:id` | idem | rumah, jejak, foto (tautan bertanda tangan), tanpa uang bagi peran tak berhak |
| `POST /api/siklus/rumah/angkat` | BPBD, staf | dari `lj_objek` (pratinjau atau simpan) |
| `POST /api/siklus/rumah/impor` | BPBD, staf | CSV, pratinjau lalu simpan dengan sidik berkas |
| `POST /api/siklus/rumah` | BPBD, staf | rumah manual |
| `POST /api/siklus/rumah/:id/tahap` | menurut tahap | maju, tolak, mundur, balik |
| `POST /api/siklus/rumah/:id/sk` | BPBD, staf | nomor, tanggal, penerbit |
| `POST /api/siklus/rumah/:id/dana` | BPBD, staf Deputi RR | baris dana atau pembatal |
| `POST /api/siklus/rumah/:id/foto` | fasilitator, BPBD | unggah JPEG kamera `{titik, data, gps, waktu_ambil, klien_id}`; EXIF dibuang |
| `POST /api/siklus/rumah/foto/:fid/putus` | BPBD | terima atau tolak foto |
| `POST /api/siklus/rumah/:id/serah` | BPBD | titik beku plus segel |
| `POST /api/siklus/rumah/:id/kunjungan` | fasilitator | isian dihuni |
| `POST /api/siklus/rumah/:id/tugas` | BPBD | tunjuk fasilitator |

Pola penulis: `ujiLaju` seperti `src/siklus_pulih.js:207`, `bacaBody` dengan batas ukuran, validasi spek, jawaban galat berbahasa Indonesia, dan batas laju per pelaku. Wilayah: `dalamWilayah` untuk setiap rute id (rumah di luar wilayah dijawab sama dengan tidak ada, 404).

## 4. Hak (bagian Rumah Dihuni di `src/hak.js`)

`MATRIKS_RD` berbentuk tabel kali pelaku seperti `MATRIKS_SK` (`src/hak.js:117`: pelaku `sistem`, `sk_staf`, `sk_instansi`, `admin`, dengan aksi `baca`, `tambah`, `ubah`, `hapus`); `rd_jejak`, `rd_dana`, `rd_serah` tidak punya aksi `ubah` atau `hapus` untuk siapa pun. Tidak ada peran baru. Tiga tingkat baca di rute: `lihat` (hitungan dan tanda; daftar kolom tetap tanpa `lat`, `lon`, `pribadi`, dan uang), `lihatPribadi` (BPBD wilayah dan staf Deputi RR), `lihatUang` (staf Deputi RR, peran fiskal, BPBD wilayah). Fungsi `rd*` mengembalikan `oleh` apa adanya; rute membuangnya untuk Pimpinan dan BP (pelajaran Kaji Ulang). Pemetaan peran final di RD-02 (Q16).

## 5. R2

Kunci `rumah-dihuni/<kejadian>/<rumah>/<titik>-<id foto>.jpg` di bucket `MEDIA`, privat; dibaca lewat rute berizin yang membuat respons dengan `Cache-Control: private, no-store`. Tidak ada tautan terbuka dan tidak ada daftar R2 di `public/`. Pembersihan 5 tahun mengikuti jalur retensi yang ada (`src/lapor_lanjut.js:978`) dengan fungsi tambahan, tanpa jadwal cron baru (satu cron `* * * * *` sudah penuh batas lima jadwal akun gratis).

## 6. Kinerja dan kuota D1

Jumlah baris per kejadian besar bisa puluhan ribu. Aturan: papan dihitung dengan satu `GROUP BY` per kab dari indeks `(kejadian_id, kab4, tahap)`; daftar selalu berhalaman; tidak ada pemindaian cron; tidak ada kueri per baris dalam loop (hindari kuota baca D1, memori kuota baca D1 28 Okt). Impor memakai `batch` berukuran paling banyak 100 pernyataan.

## 7. Segel jenis `rd`

- `rujukan` = `<id rumah>#<versi>`; `dasar` = nomor berita acara dipotong (tanpa nama).
- `isiSumber` tambah cabang `rd`: baca `rd_serah.isi`, sidik dihitung ulang.
- Sampul (`judul`, `wilayah`, `periode`, `penerbit`): judul "Serah terima rumah", wilayah = nama kab, periode = tanggal berita acara, penerbit = nama lembaga BPBD. Tanpa nama KK, tanpa nama jalan, tanpa rupiah.
- Migrasi membangun ulang `segel` dan `segel_cabut` (anak ber-FK) tanpa RENAME, persis pola `0179_segel_berkala.sql` (header baris 1 sampai 6: salin induk dan anak, buang anak, buang induk, buat ulang dengan `rd` ditambahkan, isi, buang salinan). CHECK `jenis` tertutup, tidak bisa `ALTER`.

## 8. Layar

Memakai `public/inti/kartu.css`, `tema.css`, `public/inti/antre.js` (`PbAntre`), `public/petugas/stempel.js` (diimpor sebagai modul, bukan disalin). Kamera: `<input type="file" accept="image/*" capture="environment">` ditambah pemeriksaan sumber; skill `modern-web-guidance` dirujuk sebelum menulis kode klien (lihat DESIGN-SYSTEM). Tidak ada pustaka baru.

## 9. Tinjau lokal

Server tinjau `http://localhost:8800/siklus/kejadian` (tab Rumah) dan `http://localhost:8800/siklus/rumah-foto` memakai kode folder kerja dan data produksi; tulisan lewat server ini mengenai produksi, jadi uji tulis memakai basis data uji lokal, bukan kejadian nyata (AGENTS 3.8).

## 10. ADR singkat

| Keputusan | Alternatif ditolak | Alasan |
| --- | --- | --- |
| Tabel `rd_*` sendiri | menambah kolom ke `lj_objek` atau memakai `meja_*` | CHECK `meja_*` tidak bisa diubah; `lj_objek` memiliki siklus retensi dan beku sendiri; tidak semua kejadian memakai tahap 2 |
| Status tersimpan plus jejak dalam satu batch | status hanya dari jejak (event sourcing) | kueri papan murah; jejak tetap sumber audit; pemeriksa memeriksa keselarasan (uji T4) |
| Tanda dihitung saat dibaca | tabel tanda | satu sumber kebenaran, tanpa sinkronisasi |
| Uang di tabel terpisah | kolom di `rd_rumah` | pembatasan peran dan pembersihan ekspor lebih mudah dijaga |
