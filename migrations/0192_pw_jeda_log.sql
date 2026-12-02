-- Jejak jeda global peringatan dini warga (paket data/kajian-bnpb/pwa-peringatan, sisa PW-07; pemilik 1 Des 2026). Idempoten.
-- Jeda global menghentikan semua peringatan dini warga, jadi tiap nyala dan mati dicatat: siapa (penanda sesi admin 12 huruf dari
-- adminOK, bukan token dan bukan nama), kapan, dan arahnya. Hanya bisa ditambah: tanpa UPDATE dan tanpa DELETE, selamanya.
-- pw_kendali (0163) tidak diubah: CHECK-nya hanya mengizinkan dua kunci, dan cron membandingkan nilai 'jeda' persis dengan '1'.
CREATE TABLE IF NOT EXISTS pw_jeda_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  waktu INTEGER NOT NULL CHECK (waktu > 0),
  nyala INTEGER NOT NULL CHECK (nyala IN (0,1)),
  oleh TEXT NOT NULL CHECK (length(oleh) BETWEEN 3 AND 40)
);
CREATE TRIGGER IF NOT EXISTS pw_jeda_log_tetap_ubah BEFORE UPDATE ON pw_jeda_log
BEGIN
  SELECT RAISE(ABORT, 'jejak jeda hanya bisa ditambah');
END;
CREATE TRIGGER IF NOT EXISTS pw_jeda_log_tetap_hapus BEFORE DELETE ON pw_jeda_log
BEGIN
  SELECT RAISE(ABORT, 'jejak jeda hanya bisa ditambah');
END;
