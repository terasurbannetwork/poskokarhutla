# DESAIN-TEKNIS: Pengungsian Terpadu

## Berkas dan pemilik

| Berkas | Isi | Pemilik |
| --- | --- | --- |
| `src/pengungsian.js` | fungsi murni ALGORITMA: `aktif`, `pindah`, `kebutuhan`, `STANDAR`, `terbitKode`, `rekapDistribusi` | `warga-api` |
| `src/pengungsian_rute.js` | rute `/api/lapor/data/kartu*`, `/api/lapor/data/posko*`, `/api/lapor/data/distribusi*`; hak dari `lj_tim` dan sesi staf | `warga-api` |
| `src/lapor_lanjut_spek.js` | tambah isian sarana pada spek `titik` (`luas_m2`, `jamban`, `sampah`, `cuci`, `sumber_air`, `mode_pangan`) sebagai opsional; ganti `S(mengungsi, t)` agar membaca penempatan | `warga-api` |
| `src/lapor_lanjut_spek.js:235` (`titikHari`), `src/lapor_lanjut_meja.js:114` (`dorongRekap`, hanya mengimpor `titikHari`) | keduanya membaca `pg_tempat` | `warga-api` |
| `src/lapor_lanjut_mesin.js` | perintah WA `kartu`, `pindah`, `bagi` (tanpa AI, D24 induk) | `warga-api` |
| `src/hak.js` | entri `MATRIKS` untuk `pg_*`; pernyataan SQL | `warga-api` |
| `src/worker.js` | daftar rute; `/kartu/<kode>` halaman tetap tanpa data | `warga-api` |
| `migrations/0195_pengungsian_terpadu.sql` | tabel `pg_*`. Paket pos-komando juga mengklaim 0193: yang membuat migrasi lebih dulu mengambil 0193, yang lain memakai nomor bebas berikutnya (periksa `ls migrations` sebelum membuat) | `warga-api` |
| `public/lapor/data/kartu.js`, `posko.js`, `kartu.css` | tab Kartu dan Posko, blok QR, pindai | `layar-peta` |
| `public/inti/antre.js` | tidak diubah; tiga nama saluran baru dari pemanggil | `inti-layar` |
| `public/lapor/meja*` (rincian) | seksi Posko dan Distribusi untuk staf | `layar-peta` |
| `tests/lapor/pengungsian_*.test.mjs` | uji murni dan rute (Miniflare) | `warga-api` |
| `tests/agen/gerbang-kartu-tanpa-pribadi.test.mjs` | gerbang: QR dan `/kartu/<kode>` tanpa data pribadi | `penulis-gerbang` |
| `tests/warga/cakupan.json` | entri tabel dan rute baru | `warga-api` |

Folder `public/lapor/data/` sudah ada; tidak ada folder akar baru, jadi gerbang folder modul tidak terpicu.

## Skema D1 (migrasi paket ini, hanya `CREATE ... IF NOT EXISTS`, tanpa trigger, tanpa ALTER)

```sql
CREATE TABLE IF NOT EXISTS pg_tempat (            -- riwayat penempatan; bukan data pribadi
  id INTEGER PRIMARY KEY,
  berkas TEXT NOT NULL REFERENCES lj_berkas (id),
  objek TEXT NOT NULL REFERENCES lj_objek (id),   -- jenis 'jiwa'
  titik TEXT NOT NULL CHECK (titik GLOB 'TP-????????'),
  masuk TEXT NOT NULL CHECK (length(masuk) = 10),
  keluar TEXT CHECK (keluar IS NULL OR (length(keluar) = 10 AND keluar >= masuk)),
  alasan TEXT CHECK (alasan IS NULL OR alasan IN ('daftar', 'pindah', 'pulang', 'koreksi')),
  oleh TEXT NOT NULL, dibuat INTEGER NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS pg_tempat_terbuka ON pg_tempat (objek) WHERE keluar IS NULL;
CREATE INDEX IF NOT EXISTS pg_tempat_titik ON pg_tempat (berkas, titik, masuk);

CREATE TABLE IF NOT EXISTS pg_kartu (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  berkas TEXT NOT NULL REFERENCES lj_berkas (id),
  objek TEXT NOT NULL REFERENCES lj_objek (id),   -- kepala keluarga
  kode_sha TEXT NOT NULL UNIQUE CHECK (length(kode_sha) = 64),
  nomor INTEGER NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('aktif', 'dicabut', 'kedaluwarsa')),
  posko_terbit TEXT CHECK (posko_terbit IS NULL OR posko_terbit GLOB 'TP-????????'),
  oleh TEXT NOT NULL, dibuat INTEGER NOT NULL, diubah INTEGER NOT NULL,
  UNIQUE (berkas, nomor)
);
CREATE UNIQUE INDEX IF NOT EXISTS pg_kartu_aktif ON pg_kartu (objek) WHERE status = 'aktif';

CREATE TABLE IF NOT EXISTS pg_distribusi (        -- append-only; tanpa data pribadi
  id INTEGER PRIMARY KEY,
  berkas TEXT NOT NULL REFERENCES lj_berkas (id),
  titik TEXT NOT NULL CHECK (titik GLOB 'TP-????????'),
  tgl TEXT NOT NULL CHECK (length(tgl) = 10),
  jenis TEXT NOT NULL CHECK (jenis IN ('catat', 'batal')),
  rujuk INTEGER REFERENCES pg_distribusi (id),    -- untuk 'batal'
  butir TEXT NOT NULL CHECK (length(butir) BETWEEN 1 AND 40),
  jumlah REAL CHECK (jumlah IS NULL OR jumlah > 0),
  satuan TEXT CHECK (satuan IS NULL OR length(satuan) <= 30),
  pemberi TEXT CHECK (pemberi IS NULL OR length(pemberi) <= 120),
  penerima TEXT REFERENCES lj_objek (id),         -- kepala keluarga; kosong = posko
  rujukan_logpal TEXT CHECK (rujukan_logpal IS NULL OR length(rujukan_logpal) <= 80),
  alasan TEXT CHECK (alasan IS NULL OR length(alasan) <= 200),
  klien_id TEXT UNIQUE,
  oleh TEXT NOT NULL, waktu INTEGER NOT NULL,
  CHECK ((jenis = 'catat') = (jumlah IS NOT NULL)),
  CHECK ((jenis = 'batal') = (rujuk IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS pg_distribusi_posko ON pg_distribusi (berkas, titik, tgl);
CREATE INDEX IF NOT EXISTS pg_distribusi_terima ON pg_distribusi (penerima, butir, tgl) WHERE penerima IS NOT NULL;

-- isi awal riwayat dari jiwa yang sudah ada (idempoten oleh NOT EXISTS, termasuk baris tertutup)
INSERT INTO pg_tempat (berkas, objek, titik, masuk, keluar, alasan, oleh, dibuat)
SELECT berkas, id, json_extract(data, '$.titik'), json_extract(data, '$.masuk'), json_extract(data, '$.keluar'), 'daftar', oleh, dibuat
FROM lj_objek WHERE jenis = 'jiwa' AND status = 'aktif'
  AND NOT EXISTS (SELECT 1 FROM pg_tempat WHERE objek = lj_objek.id) AND json_extract(data, '$.titik') GLOB 'TP-????????' AND length(json_extract(data, '$.masuk')) = 10;
```

Isi awal idempoten lewat `NOT EXISTS (SELECT 1 FROM pg_tempat WHERE objek = lj_objek.id)`: satu baris per jiwa lama, termasuk yang sudah tertutup, dan tidak menggandakan bila migrasi dijalankan dua kali. Uji `pengungsian_migrasi.test.mjs` menjalankan migrasi dua kali dan membandingkan jumlah baris.

Hak `MATRIKS`: `pg_tempat` baca, tambah, ubah (tutup) oleh `lj_tim`; `pg_kartu` baca, tambah, ubah oleh `lj_tim`, baca oleh `lp_staf`; `pg_distribusi` baca, tambah (tanpa ubah dan hapus) oleh `lj_tim`, baca oleh `lp_staf`; `lp_cron` baca dan ubah `pg_kartu` (kedaluwarsa).

## Rute

| Metode dan jalur | Hak | Isi |
| --- | --- | --- |
| `POST /api/lapor/data/kartu/terbit` | tim berkas terbuka | `{objek}`; jawab kode terbaca sekali |
| `POST /api/lapor/data/kartu/cabut` | tim berkas | `{objek}` lalu terbit ulang |
| `POST /api/lapor/data/kartu/cari` | tim berkas, staf | `{kode}`; keluarga, anggota, penempatan; tercatat `lj_akses`; batas laju 30 per menit per orang |
| `POST /api/lapor/data/kartu/pindah` | tim berkas terbuka | `{objek[], titik, tgl, klien_id}`; idempoten; 409 bila tujuan tidak aktif atau berkas tertutup |
| `GET /api/lapor/data/posko?titik=` | tim berkas, staf | jumlah jiwa, keluarga, cacahan rentan, kebutuhan (dihitung), rekap distribusi |
| `POST /api/lapor/data/posko/sarana` | tim berkas | sarana ke `lj_objek.data` titik lewat jalur objek yang ada |
| `POST /api/lapor/data/distribusi` | tim berkas terbuka | `{titik, tgl, butir, jumlah, satuan, pemberi, penerima?, klien_id}` |
| `POST /api/lapor/data/distribusi/batal` | tim berkas terbuka | `{id, alasan}` |
| `GET /kartu/<kode>` | tanpa sesi | halaman statis satu kalimat; tidak membaca D1; `Cache-Control: no-store`; `noindex` |

Semua rute: metode dibatasi, tulis memakai header `x-pb`, validasi spek, batas laju pola `lapor`. Tulis bersyarat berkas `terbuka` di SQL (EXISTS), seperti LJ-13 induk. Rute baru ditaruh di berkas baru dan memanggil `hak.js`; `src/lapor_lanjut.js` (103 KB) tidak ditambah (pola T12 LogPal: D1 baru hanya di `hak.js`, plafon `tests/agen/fixtures/d1-sisa.json` hanya boleh turun).

## Kartu dan QR

- Kode: `buatKode()` dan `normalKode()` dari `src/segel.js`. HMAC: kunci `SESI_KUNCI` awalan `pg-kartu:` (pola `lj-beku:`).
- QR digambar di peramban oleh `public/vendor/qrcode/qrcode.min.js` (koreksi galat M); isi QR persis `https://centurisk97.id/kartu/<kode>`. Tidak ada rute server yang menggambar QR (kode tidak pernah dikirim ke server pihak ketiga).
- Pindai: `BarcodeDetector` bila ada (pola `public/pipa/layar_kit.js:444`), cadangan ketik kode. Pengambilan kamera atas izin pengguna; tidak ada gambar kamera dikirim ke server.
- Lembar cetak: halaman cetak CSS A6; pola blok QR `public/inti/segel.js`.

## Luring (D12)

Saluran antre biasa (bukan `rahasia`) untuk butir `kartu_pindai`, `distribusi`, `pindah`. Isi butir: kode kartu, butir, jumlah, tanggal, `klien_id`; tidak ada nama atau data pribadi. Kode kartu di perangkat dianggap sebanding dengan kunci kecil yang hanya berguna dengan sesi berhak; umur butir mengikuti `antre.js` (14 hari) dan layar menawarkan "Hapus antrean". Server memeriksa ulang semua (hak, status kartu, berkas terbuka).

## Sambungan

- **Meja `pengungsi`.** `dorongRekap` memakai `aktif(tp, t)`; tidak ada kolom meja baru. Tanggal di batas: `keluar = t` tidak dihitung (sama dengan induk).
- **Versi beku.** `lj_beku.isi` bertambah bagian `distribusi` dan `kartu` tanpa penerima; sidik kanonik sama.
- **Penghapusan 5 tahun (D23 induk).** `hapusPribadiLama` tidak berubah (tidak ada data pribadi di `pg_*`). `pg_kartu` hanya menyimpan HMAC, jadi baris kartu `kedaluwarsa` boleh tetap tanpa perlu dikosongkan.
- **LogPal.** Tidak ada sambungan (D8).
- **Lifeline, Jitupasna, Buku Besar.** Tidak tersentuh.
- **Tinjau lokal (AGENTS 3.8).** `http://localhost:8800/lapor/data/` lewat Miniflare yang sudah ada (`scripts/lapor/lokal_data.mjs`); berkas uji `node scripts/lapor/lokal.mjs berkas-uji`; migrasi paket ini diterapkan otomatis di D1 lokal.

## ADR

1. **Kartu per keluarga bukan per orang** (Q1): mengikuti unit bantuan dan struktur `kk` yang sudah ada.
2. **Penempatan tabel terpisah**, bukan menimpa `jiwa.titik`: riwayat benar tanpa mengubah rekap tanggal lalu.
3. **QR memuat kode acak, bukan id objek**: tidak ada hubungan terhitung antara kode dan data; HMAC di server.
4. **Distribusi tabel sendiri**, bukan `lj_objek` jenis `kebutuhan`: kebutuhan adalah permintaan; distribusi adalah kejadian append-only dengan penerima.
5. **Tanpa mutasi stok** (D8): stok milik LogPal, pertanyaannya terbuka.
6. **Tanpa peran baru**: CHECK `lj_tim.peran` tertutup dan butuh bangun ulang tabel.
