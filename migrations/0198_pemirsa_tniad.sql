-- Akun TNI Angkatan Darat (paket data/kajian-bnpb/akun-tniad, K1-K14, 21 Des 2026): akun pemirsa bertab 'tniad' = lihat saja, semua bencana, masuk lewat pilih profil + PIN.
-- Tanpa ALTER pada tabel lama: trigger daftar tab dibuat ulang seperti 0116 ditambah 'tniad', profil dan sesi profil di tabel samping. Idempoten. Waktu = ms epoch UTC.
-- Daftar tab HARUS sama dengan TAB di src/pemirsa.js (tests/warga/pemirsa.test.mjs). Data profil hanya nama, pangkat, jabatan, foto (K13); foto di R2 pemirsa/profil/<id>.
DROP TRIGGER IF EXISTS pemirsa_tab_sah;
DROP TRIGGER IF EXISTS pemirsa_tab_ubah;
CREATE TRIGGER pemirsa_tab_sah BEFORE INSERT ON pemirsa
WHEN EXISTS (SELECT 1 FROM json_each(NEW.tab) WHERE value NOT IN ('peta', 'insight', 'berita', 'tren', 'dampak', 'sim', 'monitor', 'foto', 'pusdalops', 'tniad'))
  OR json_array_length(NEW.tab) != (SELECT count(DISTINCT value) FROM json_each(NEW.tab))
  OR (EXISTS (SELECT 1 FROM json_each(NEW.tab) WHERE value = 'tniad') AND json_array_length(NEW.tab) != 1)
BEGIN
  SELECT RAISE(ABORT, 'tab pemirsa tidak sah atau berulang');
END;
CREATE TRIGGER pemirsa_tab_ubah BEFORE UPDATE OF tab ON pemirsa
WHEN EXISTS (SELECT 1 FROM json_each(NEW.tab) WHERE value NOT IN ('peta', 'insight', 'berita', 'tren', 'dampak', 'sim', 'monitor', 'foto', 'pusdalops', 'tniad'))
  OR json_array_length(NEW.tab) != (SELECT count(DISTINCT value) FROM json_each(NEW.tab))
  OR (EXISTS (SELECT 1 FROM json_each(NEW.tab) WHERE value = 'tniad') AND json_array_length(NEW.tab) != 1)
BEGIN
  SELECT RAISE(ABORT, 'tab pemirsa tidak sah atau berulang');
END;

-- profil: golongan kasad atau staf, paling banyak satu aktif per golongan per akun (K7, K11). PIN = HMAC-SHA256 bergaram berkunci PROFIL_KUNCI (mesin src/profil.js).
CREATE TABLE IF NOT EXISTS pemirsa_profil (
  id TEXT PRIMARY KEY CHECK (length(id) = 16),
  pemirsa_id TEXT NOT NULL REFERENCES pemirsa (id) ON DELETE CASCADE,
  golongan TEXT NOT NULL CHECK (golongan IN ('kasad', 'staf')),
  nama TEXT NOT NULL CHECK (length(nama) BETWEEN 2 AND 100),
  pangkat TEXT NOT NULL CHECK (length(pangkat) BETWEEN 2 AND 60),
  jabatan TEXT NOT NULL CHECK (length(jabatan) BETWEEN 2 AND 100),
  foto INTEGER NOT NULL DEFAULT 0 CHECK (foto IN (0, 1)),
  pin_garam TEXT NOT NULL CHECK (length(pin_garam) = 16),
  pin_sha TEXT NOT NULL CHECK (length(pin_sha) = 64 AND pin_sha NOT GLOB '*[^0-9a-f]*'),
  salah INTEGER NOT NULL DEFAULT 0 CHECK (salah >= 0),
  kunci_sampai INTEGER,
  status TEXT NOT NULL DEFAULT 'aktif' CHECK (status IN ('aktif', 'dicabut')),
  dibuat INTEGER NOT NULL,
  dibuat_oleh TEXT CHECK (dibuat_oleh IS NULL OR length(dibuat_oleh) BETWEEN 3 AND 40)
);
CREATE UNIQUE INDEX IF NOT EXISTS pemirsa_profil_golongan ON pemirsa_profil (pemirsa_id, golongan) WHERE status = 'aktif';
CREATE INDEX IF NOT EXISTS pemirsa_profil_akun ON pemirsa_profil (pemirsa_id, status, dibuat);

-- sesi profil menempel pada satu sesi pemirsa: kolom sesi = hash sesi pemirsa yang sama. Tanpa FK ke pemirsa_sesi (gerbang token):
-- keluar akun menghapus barisnya di src/pemirsa.js; sesi pemirsa yang dicabut atau habis membuat baris ini tak terpakai (pemirsaSesi memeriksa sesi pemirsa dulu), cron menyapunya.
CREATE TABLE IF NOT EXISTS pemirsa_sesi_profil (
  sesi TEXT PRIMARY KEY CHECK (length(sesi) = 64),
  profil_id TEXT NOT NULL REFERENCES pemirsa_profil (id) ON DELETE CASCADE,
  dibuat INTEGER NOT NULL,
  kedaluwarsa INTEGER NOT NULL CHECK (kedaluwarsa > dibuat)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS pemirsa_sesi_profil_profil ON pemirsa_sesi_profil (profil_id);
CREATE INDEX IF NOT EXISTS pemirsa_sesi_profil_kedaluwarsa ON pemirsa_sesi_profil (kedaluwarsa);

-- log per profil, append-only (K6): masuk dengan PIN, PIN salah, terkunci, keluar profil, dan tindakan admin
CREATE TABLE IF NOT EXISTS pemirsa_profil_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pemirsa_id TEXT NOT NULL CHECK (length(pemirsa_id) = 16),
  profil_id TEXT CHECK (profil_id IS NULL OR length(profil_id) = 16),
  jenis TEXT NOT NULL CHECK (jenis IN ('pin_ok', 'pin_salah', 'terkunci', 'keluar', 'buat', 'ubah', 'cabut', 'reset_pin', 'buka')),
  waktu INTEGER NOT NULL,
  ip TEXT CHECK (ip IS NULL OR length(ip) = 12),
  oleh TEXT CHECK (oleh IS NULL OR length(oleh) BETWEEN 3 AND 40)
);
CREATE INDEX IF NOT EXISTS pemirsa_profil_log_akun ON pemirsa_profil_log (pemirsa_id, waktu);
CREATE INDEX IF NOT EXISTS pemirsa_profil_log_waktu ON pemirsa_profil_log (waktu);
CREATE TRIGGER IF NOT EXISTS pemirsa_profil_log_tetap_ubah BEFORE UPDATE ON pemirsa_profil_log BEGIN SELECT RAISE(ABORT, 'log profil pemirsa append-only'); END;
-- hapus hanya baris berumur lebih dari 730 hari (retensi cron, sama dengan log profil BPBD 0166)
CREATE TRIGGER IF NOT EXISTS pemirsa_profil_log_tetap_hapus BEFORE DELETE ON pemirsa_profil_log
WHEN OLD.waktu > (CAST(strftime('%s', 'now') AS INTEGER) * 1000 - 63072000000)
BEGIN SELECT RAISE(ABORT, 'log profil pemirsa disimpan 2 tahun'); END;
-- INSERT OR REPLACE pada id yang ada sama dengan menimpa: ditolak
CREATE TRIGGER IF NOT EXISTS pemirsa_profil_log_tetap_timpa BEFORE INSERT ON pemirsa_profil_log
WHEN EXISTS (SELECT 1 FROM pemirsa_profil_log WHERE id = NEW.id)
BEGIN SELECT RAISE(ABORT, 'log profil pemirsa append-only'); END;
