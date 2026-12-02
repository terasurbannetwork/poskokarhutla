-- Misi Udara MU-11 (data/kajian-bnpb/misi-udara/DESAIN-TEKNIS.md 6). Tabel samping, tanpa nama orang dan tanpa koordinat.
-- pb_log.tabel punya CHECK beku (0130) yang tidak memuat pb_misi, jadi pengisi dicatat di kolom oleh (staf:<id> atau admin:<hash12>), bukan di pb_log.
-- Hanya CREATE ... IF NOT EXISTS; pb_renlap dan pb_renlap_hasil tidak disentuh.
CREATE TABLE IF NOT EXISTS pb_misi (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  rencana TEXT NOT NULL CHECK (length(rencana) = 16),
  versi INTEGER NOT NULL CHECK (versi BETWEEN 1 AND 99),
  bencana TEXT NOT NULL CHECK (bencana IN ('karhutla','banjir','longsor','pesisir','cuaca','udara','kekeringan','gempa','gunungapi')),
  misi TEXT NOT NULL CHECK (misi IN ('dropping','pantau','evakuasi','angkut','cari','kunjungan')),
  tanggal TEXT NOT NULL CHECK (tanggal GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  status TEXT NOT NULL CHECK (status IN ('diminta','terbit','gagal','dibatalkan')),
  status_zona TEXT CHECK (status_zona IS NULL OR status_zona IN ('tidak_memotong','dibelokkan','perlu_diputuskan','belum_diperiksa')),
  tipe TEXT CHECK (tipe IS NULL OR length(tipe) <= 40),
  total_km REAL CHECK (total_km IS NULL OR total_km >= 0),
  terbang_mnt REAL CHECK (terbang_mnt IS NULL OR terbang_mnt >= 0),
  jml_titik INTEGER CHECK (jml_titik IS NULL OR jml_titik BETWEEN 0 AND 60),
  galat TEXT CHECK (galat IS NULL OR length(galat) <= 200),
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  dibuat INTEGER NOT NULL,
  diubah INTEGER NOT NULL,
  UNIQUE (rencana, versi)
);
CREATE INDEX IF NOT EXISTS pb_misi_tgl ON pb_misi (tanggal, misi);
CREATE INDEX IF NOT EXISTS pb_misi_oleh ON pb_misi (oleh, dibuat);
CREATE TABLE IF NOT EXISTS pb_misi_hasil (
  misi_id TEXT PRIMARY KEY REFERENCES pb_misi (id),
  hasil TEXT NOT NULL CHECK (hasil IN ('terlaksana','sebagian','batal')),
  alasan TEXT CHECK (alasan IS NULL OR length(alasan) <= 300),
  muatan_kg REAL CHECK (muatan_kg IS NULL OR (muatan_kg >= 0 AND muatan_kg <= 100000)),
  orang INTEGER CHECK (orang IS NULL OR (orang >= 0 AND orang <= 1000)),
  catatan TEXT CHECK (catatan IS NULL OR length(catatan) <= 200),
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  dicatat INTEGER NOT NULL
);
