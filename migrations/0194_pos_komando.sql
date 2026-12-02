-- 0194: Pos Komando Digital (paket data/kajian-bnpb/pos-komando/, tiket PO-01, DESAIN-TEKNIS skema). Tanpa nama dan nomor orang, tanpa kolom dummy.
-- Hanya CREATE ... IF NOT EXISTS. Enum di CHECK HARUS sama dengan src/po_konst.js (dijaga tests/warga/pos_komando_skema.test.mjs).
-- Waktu = ms epoch UTC. po_penugasan, po_notulen, po_beku append-only: pemicu menolak UPDATE, DELETE, dan INSERT yang menimpa id atau (jenis, ref_id, versi) yang sudah ada
-- (INSERT OR REPLACE tidak memicu pemicu DELETE, jadi ada pemicu BEFORE INSERT). Status tugas tinggal di dl_tindak (kunci komando|<kejadian>|<tugas>, migrasi 0128).
-- po_tugas.ingat_n dan ingat_waktu = pencacah pengingat WA per tugas (batas 3, bawaan Q7); wa_antre dibersihkan 24 jam sesudah terkirim, jadi hitungan tidak bisa dibaca dari sana.
-- Komentar `--` sengaja di baris sendiri (pecah() di tests/warga/_bantu.mjs memotong di baris berakhir ';'). Pemilik yang menerapkan ke D1 produksi (PO-15).
CREATE TABLE IF NOT EXISTS po_posko (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  kejadian_id TEXT NOT NULL REFERENCES sk_kejadian (id),
  tingkat TEXT NOT NULL CHECK (tingkat IN ('pusat','provinsi','kabkota','lapangan')),
  prov TEXT CHECK (prov IS NULL OR (length(prov) = 2 AND prov NOT GLOB '*[^0-9]*')),
  kab4 TEXT CHECK (kab4 IS NULL OR (length(kab4) = 4 AND kab4 NOT GLOB '*[^0-9]*')),
  nama TEXT NOT NULL CHECK (length(nama) BETWEEN 3 AND 120),
  status TEXT NOT NULL DEFAULT 'buka' CHECK (status IN ('buka','tutup')),
  dibuka INTEGER NOT NULL,
  ditutup INTEGER,
  catatan_tutup TEXT CHECK (catatan_tutup IS NULL OR length(catatan_tutup) <= 300),
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  dibuat INTEGER NOT NULL,
  diubah INTEGER NOT NULL,
  CHECK ((status = 'tutup') = (ditutup IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS po_posko_kejadian ON po_posko (kejadian_id);
CREATE INDEX IF NOT EXISTS po_posko_buka ON po_posko (dibuka) WHERE status = 'buka';

CREATE TABLE IF NOT EXISTS po_penugasan (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  posko_id TEXT NOT NULL REFERENCES po_posko (id),
  jabatan TEXT NOT NULL CHECK (jabatan IN ('komandan','humas','penghubung','keselamatan','operasi','perencanaan','logistik','administrasi_keuangan')),
  orang_id TEXT REFERENCES orang (id),
  unit_teks TEXT CHECK (unit_teks IS NULL OR length(unit_teks) BETWEEN 2 AND 120),
  mulai INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  CHECK (orang_id IS NOT NULL OR unit_teks IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS po_penugasan_jabatan ON po_penugasan (posko_id, jabatan, id);

CREATE TABLE IF NOT EXISTS po_periode (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  posko_id TEXT NOT NULL REFERENCES po_posko (id),
  nomor INTEGER NOT NULL CHECK (nomor BETWEEN 1 AND 99),
  mulai INTEGER NOT NULL,
  akhir INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'draf' CHECK (status IN ('draf','disahkan','ditutup')),
  sitrep_ref TEXT CHECK (sitrep_ref IS NULL OR length(sitrep_ref) BETWEEN 1 AND 40),
  dibuat INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  CHECK (akhir > mulai),
  UNIQUE (posko_id, nomor)
);
CREATE INDEX IF NOT EXISTS po_periode_mulai ON po_periode (posko_id, mulai);

CREATE TABLE IF NOT EXISTS po_rencana (
  periode_id TEXT PRIMARY KEY REFERENCES po_periode (id),
  sasaran TEXT NOT NULL DEFAULT '' CHECK (length(sasaran) <= 1500),
  strategi TEXT NOT NULL DEFAULT '' CHECK (length(strategi) <= 1500),
  keselamatan TEXT NOT NULL DEFAULT '' CHECK (length(keselamatan) <= 1500),
  sumber_daya TEXT NOT NULL DEFAULT '' CHECK (length(sumber_daya) <= 1500),
  diubah INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40)
);

CREATE TABLE IF NOT EXISTS po_rapat (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  posko_id TEXT NOT NULL REFERENCES po_posko (id),
  periode_id TEXT REFERENCES po_periode (id),
  jenis TEXT NOT NULL CHECK (jenis IN ('pengarahan','koordinasi','perencanaan','evaluasi','lain')),
  judul TEXT NOT NULL CHECK (length(judul) BETWEEN 3 AND 120),
  jadwal INTEGER NOT NULL,
  tempat TEXT CHECK (tempat IS NULL OR length(tempat) <= 120),
  status TEXT NOT NULL DEFAULT 'terjadwal' CHECK (status IN ('terjadwal','berlangsung','selesai','batal')),
  dibuat INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40)
);
CREATE INDEX IF NOT EXISTS po_rapat_jadwal ON po_rapat (posko_id, jadwal);

CREATE TABLE IF NOT EXISTS po_peserta (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  rapat_id TEXT NOT NULL REFERENCES po_rapat (id),
  orang_id TEXT REFERENCES orang (id),
  unit_teks TEXT CHECK (unit_teks IS NULL OR length(unit_teks) BETWEEN 2 AND 120),
  hadir INTEGER CHECK (hadir IS NULL OR hadir IN (0,1)),
  CHECK (orang_id IS NOT NULL OR unit_teks IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS po_peserta_rapat ON po_peserta (rapat_id);
CREATE UNIQUE INDEX IF NOT EXISTS po_peserta_orang ON po_peserta (rapat_id, orang_id) WHERE orang_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS po_notulen (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  rapat_id TEXT NOT NULL REFERENCES po_rapat (id),
  jenis TEXT NOT NULL CHECK (jenis IN ('bahasan','keputusan','tugas','koreksi')),
  teks TEXT NOT NULL CHECK (length(teks) BETWEEN 3 AND 400),
  mengganti INTEGER,
  tugas_id TEXT CHECK (tugas_id IS NULL OR length(tugas_id) = 16),
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  waktu INTEGER NOT NULL,
  CHECK ((jenis = 'koreksi') = (mengganti IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS po_notulen_rapat ON po_notulen (rapat_id, id);

CREATE TABLE IF NOT EXISTS po_tugas (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  posko_id TEXT NOT NULL REFERENCES po_posko (id),
  kejadian_id TEXT NOT NULL REFERENCES sk_kejadian (id),
  periode_id TEXT REFERENCES po_periode (id),
  rapat_id TEXT REFERENCES po_rapat (id),
  seksi TEXT NOT NULL CHECK (seksi IN ('komandan','humas','penghubung','keselamatan','operasi','perencanaan','logistik','administrasi_keuangan')),
  judul TEXT NOT NULL CHECK (length(judul) BETWEEN 3 AND 160),
  tenggat INTEGER NOT NULL,
  orang_id TEXT REFERENCES orang (id),
  unit_teks TEXT CHECK (unit_teks IS NULL OR length(unit_teks) BETWEEN 2 AND 120),
  kunci TEXT NOT NULL UNIQUE CHECK (length(kunci) BETWEEN 10 AND 120 AND substr(kunci, 1, 8) = 'komando|'),
  ingat_n INTEGER NOT NULL DEFAULT 0 CHECK (ingat_n BETWEEN 0 AND 3),
  ingat_waktu INTEGER,
  dibuat INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  CHECK (orang_id IS NOT NULL OR unit_teks IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS po_tugas_tenggat ON po_tugas (posko_id, tenggat);
CREATE INDEX IF NOT EXISTS po_tugas_kejadian ON po_tugas (kejadian_id);
CREATE INDEX IF NOT EXISTS po_tugas_orang ON po_tugas (orang_id) WHERE orang_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS po_beku (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  jenis TEXT NOT NULL CHECK (jenis IN ('rop','notulen','struktur')),
  ref_id TEXT NOT NULL CHECK (length(ref_id) = 16),
  versi INTEGER NOT NULL CHECK (versi >= 1),
  sidik TEXT NOT NULL CHECK (length(sidik) = 64 AND sidik NOT GLOB '*[^0-9a-f]*'),
  kunci_r2 TEXT NOT NULL CHECK (length(kunci_r2) BETWEEN 10 AND 200),
  dibuat INTEGER NOT NULL,
  oleh TEXT NOT NULL CHECK (length(oleh) <= 40),
  UNIQUE (jenis, ref_id, versi)
);

CREATE TRIGGER IF NOT EXISTS po_penugasan_ubah BEFORE UPDATE ON po_penugasan BEGIN SELECT RAISE(ABORT, 'po_penugasan append-only: tidak boleh diubah'); END;
CREATE TRIGGER IF NOT EXISTS po_penugasan_hapus BEFORE DELETE ON po_penugasan BEGIN SELECT RAISE(ABORT, 'po_penugasan append-only: tidak boleh dihapus'); END;
CREATE TRIGGER IF NOT EXISTS po_penugasan_tetap BEFORE INSERT ON po_penugasan WHEN NEW.id IS NOT NULL AND EXISTS (SELECT 1 FROM po_penugasan WHERE id = NEW.id) BEGIN SELECT RAISE(ABORT, 'po_penugasan append-only: tidak boleh ditimpa'); END;
CREATE TRIGGER IF NOT EXISTS po_notulen_ubah BEFORE UPDATE ON po_notulen BEGIN SELECT RAISE(ABORT, 'po_notulen append-only: tidak boleh diubah'); END;
CREATE TRIGGER IF NOT EXISTS po_notulen_hapus BEFORE DELETE ON po_notulen BEGIN SELECT RAISE(ABORT, 'po_notulen append-only: tidak boleh dihapus'); END;
CREATE TRIGGER IF NOT EXISTS po_notulen_tetap BEFORE INSERT ON po_notulen WHEN NEW.id IS NOT NULL AND EXISTS (SELECT 1 FROM po_notulen WHERE id = NEW.id) BEGIN SELECT RAISE(ABORT, 'po_notulen append-only: tidak boleh ditimpa'); END;
CREATE TRIGGER IF NOT EXISTS po_beku_ubah BEFORE UPDATE ON po_beku BEGIN SELECT RAISE(ABORT, 'po_beku append-only: tidak boleh diubah'); END;
CREATE TRIGGER IF NOT EXISTS po_beku_hapus BEFORE DELETE ON po_beku BEGIN SELECT RAISE(ABORT, 'po_beku append-only: tidak boleh dihapus'); END;
CREATE TRIGGER IF NOT EXISTS po_beku_tetap BEFORE INSERT ON po_beku WHEN EXISTS (SELECT 1 FROM po_beku WHERE id = NEW.id OR (jenis = NEW.jenis AND ref_id = NEW.ref_id AND versi = NEW.versi)) BEGIN SELECT RAISE(ABORT, 'po_beku append-only: tidak boleh ditimpa'); END;
