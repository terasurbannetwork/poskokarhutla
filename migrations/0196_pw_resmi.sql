-- Notifikasi resmi pra-bencana: gempa dan tsunami BMKG, kenaikan level gunung api PVMBG, kabar harian BNPB (paket lapor-prabencana PI-08, D13, D20, D23). Idempoten.
-- CHECK pw_langganan.jenis BETWEEN 1 AND 15 (0163) tidak bisa diubah, jadi pilihan jenis resmi dan prakiraan memakai tabel samping, tanpa ALTER pada tabel lama.
-- lat dan lon = pusat kecamatan langganan (rata-rata pusat desa), bukan lokasi pengguna; GPS tidak pernah disimpan.
CREATE TABLE IF NOT EXISTS pw_langganan_resmi (
  langganan_id TEXT PRIMARY KEY REFERENCES pw_langganan(id) ON DELETE CASCADE,
  jenis_resmi INTEGER NOT NULL DEFAULT 0 CHECK (jenis_resmi BETWEEN 0 AND 7),
  prakiraan INTEGER NOT NULL DEFAULT 1 CHECK (prakiraan IN (0, 1)),
  lat REAL CHECK (lat IS NULL OR lat BETWEEN -11.5 AND 6.5),
  lon REAL CHECK (lon IS NULL OR lon BETWEEN 94 AND 142)
);
-- jenis_resmi bitmask: 1 gempa dan tsunami, 2 erupsi (kenaikan level), 4 kabar resmi harian

-- satu peristiwa = satu baris peringatan BMKG/InaTEWS, satu kenaikan level gunung api, atau satu terbitan kabar harian.
-- antre = larik JSON langganan_id urut prioritas, dihitung sekali saat lahir (D20) dan dikosongkan saat selesai.
CREATE TABLE IF NOT EXISTS pw_resmi_peristiwa (
  id TEXT PRIMARY KEY CHECK (length(id) BETWEEN 3 AND 160),
  jenis TEXT NOT NULL CHECK (jenis IN ('gempa','tsunami','erupsi','kabar')),
  dibuat INTEGER NOT NULL,
  data TEXT NOT NULL CHECK (length(data) <= 20000),
  antre TEXT NOT NULL DEFAULT '[]',
  kursor INTEGER NOT NULL DEFAULT 0 CHECK (kursor >= 0),
  selesai INTEGER NOT NULL DEFAULT 0 CHECK (selesai IN (0, 1)),
  ok INTEGER NOT NULL DEFAULT 0,
  gagal INTEGER NOT NULL DEFAULT 0,
  mati INTEGER NOT NULL DEFAULT 0,
  ditahan_sampai INTEGER,
  catatan TEXT CHECK (catatan IS NULL OR length(catatan) <= 300)
);
CREATE INDEX IF NOT EXISTS pwrp_belum ON pw_resmi_peristiwa (selesai, dibuat);

-- dedup per perangkat (hash endpoint 16 karakter, pola pw_kirim_harian) per peristiwa; kabar harian memakai kunci kabar:<tanggal WIB>
CREATE TABLE IF NOT EXISTS pw_resmi_kirim (
  perangkat TEXT NOT NULL CHECK (length(perangkat) = 16),
  peristiwa TEXT NOT NULL CHECK (length(peristiwa) BETWEEN 3 AND 160),
  waktu INTEGER NOT NULL,
  PRIMARY KEY (perangkat, peristiwa)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS pwrk_waktu ON pw_resmi_kirim (waktu);

-- jeda per jenis oleh staf; jeda global tetap pw_kendali.jeda
CREATE TABLE IF NOT EXISTS pw_resmi_jeda (
  jenis TEXT PRIMARY KEY CHECK (jenis IN ('gempa','tsunami','erupsi','kabar')),
  oleh TEXT CHECK (oleh IS NULL OR length(oleh) <= 80),
  sejak INTEGER NOT NULL
);

-- kursor sumber: waktu baris peringatan terakhir, waktu kenaikan gunung api terakhir, dibuat kabar harian terakhir
CREATE TABLE IF NOT EXISTS pw_resmi_status (
  kunci TEXT PRIMARY KEY CHECK (kunci IN ('peringatan_sejak','gunungapi_sejak','kabar_dibuat')),
  nilai TEXT NOT NULL CHECK (length(nilai) <= 80)
);
