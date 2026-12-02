-- 0197: Lapor Kegiatan (paket data/kajian-bnpb/lapor-prabencana/, tiket PI-05; KEPUTUSAN D24-D28, DESAIN-TEKNIS "Skema D1").
-- Laporan warga tentang kegiatan atau kondisi yang menaikkan atau menurunkan risiko bencana. Tidak publik, tidak membuat kejadian, tidak masuk Buku Besar (D26, D7 induk).
-- Tabel terpisah dari lapor_tiket karena CHECK nomor LA- di lapor_sesi. Nomor KG-DDMMYY-NN; urut harian memakai lapor_urut dengan kunci 'KG' + YYYYMMDD (10 huruf, lolos CHECK 0155).
-- Penyesuaian dari DESAIN-TEKNIS: sesi_id TEXT (lapor_sesi.id bertipe TEXT di 0155), kolom lokasi_teks dan kab_nama untuk meja dan saring wilayah BPBD
-- (dalamWilayah membandingkan nama kab bila akun tanpa kode), dan riwayat status append-only lapor_kegiatan_riwayat untuk log meja.
-- Nomor WA pelapor tidak disimpan di sini; dibaca dari lapor_sesi lewat sesi_id (hanya staf). Nama orang di uraian sudah disamarkan mesin sebelum disimpan (D27).
-- Hanya CREATE ... IF NOT EXISTS; tanpa trigger; tanpa ALTER pada tabel lama; tanpa data contoh. Pemilik yang menerapkan ke D1 produksi.

CREATE TABLE IF NOT EXISTS lapor_kegiatan (
  id INTEGER PRIMARY KEY,
  nomor TEXT NOT NULL UNIQUE CHECK (nomor GLOB 'KG-[0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9]*' AND nomor NOT GLOB 'KG-??????-*[^0-9]*' AND length(nomor) <= 13),
  sesi_id TEXT CHECK (sesi_id IS NULL OR length(sesi_id) BETWEEN 6 AND 40),
  arah TEXT NOT NULL CHECK (arah IN ('naik', 'turun')),
  kategori TEXT NOT NULL CHECK (length(kategori) BETWEEN 1 AND 60),
  desa_kode TEXT CHECK (desa_kode IS NULL OR desa_kode GLOB '[0-9][0-9].[0-9][0-9].[0-9][0-9].[0-9][0-9][0-9][0-9]'),
  kab_kode TEXT CHECK (kab_kode IS NULL OR kab_kode GLOB '[0-9][0-9][0-9][0-9]'),
  kab_nama TEXT CHECK (kab_nama IS NULL OR length(kab_nama) <= 120),
  lokasi_teks TEXT CHECK (lokasi_teks IS NULL OR length(lokasi_teks) <= 300),
  lat REAL CHECK (lat IS NULL OR lat BETWEEN -12 AND 7),
  lon REAL CHECK (lon IS NULL OR lon BETWEEN 94 AND 142),
  waktu TEXT CHECK (waktu IS NULL OR length(waktu) <= 80),
  uraian TEXT CHECK (uraian IS NULL OR length(uraian) <= 4000),
  dihubungi TEXT CHECK (dihubungi IS NULL OR length(dihubungi) <= 200),
  foto TEXT CHECK (foto IS NULL OR length(foto) <= 2000),       -- JSON larik id foto lapor_foto (berkas di R2 lapor/foto/<id>.jpg)
  status TEXT NOT NULL DEFAULT 'baru'
    CHECK (status IN ('baru', 'dilihat', 'ditelaah', 'diteruskan', 'ditindaklanjuti', 'selesai', 'tidak_valid')),
  dibuat INTEGER NOT NULL,
  diubah INTEGER
);
CREATE INDEX IF NOT EXISTS lk_kab_dibuat ON lapor_kegiatan (kab_kode, dibuat);
CREATE INDEX IF NOT EXISTS lapor_kegiatan_dibuat ON lapor_kegiatan (dibuat);
CREATE INDEX IF NOT EXISTS lapor_kegiatan_sesi ON lapor_kegiatan (sesi_id);

CREATE TABLE IF NOT EXISTS lapor_kegiatan_riwayat (
  id INTEGER PRIMARY KEY,
  nomor TEXT NOT NULL CHECK (nomor GLOB 'KG-[0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9]*'),
  dari TEXT CHECK (dari IS NULL OR dari IN ('baru', 'dilihat', 'ditelaah', 'diteruskan', 'ditindaklanjuti', 'selesai', 'tidak_valid')),
  ke TEXT NOT NULL CHECK (ke IN ('baru', 'dilihat', 'ditelaah', 'diteruskan', 'ditindaklanjuti', 'selesai', 'tidak_valid')),
  catatan TEXT CHECK (catatan IS NULL OR length(catatan) <= 1000),
  pelaku TEXT NOT NULL CHECK (length(pelaku) BETWEEN 1 AND 160),
  waktu INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS lapor_kegiatan_riwayat_nomor ON lapor_kegiatan_riwayat (nomor, id);
