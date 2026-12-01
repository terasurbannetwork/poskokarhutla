"""Basis data berkas Mac mini (KB-02): SQLite WAL, tabel kabar dan status_sumber, kunci berkas per sumber, sidik akun, pangkas 30 hari.
Jalur basis dari env PMK_BASIS (bawaan ~/.pantau-kabar/kabar.sqlite, di luar repo). Garam sidik dari env PMK_GARAM, tidak pernah dikirim keluar.
Kabar per butir TIDAK pernah masuk D1 atau repo (K5). Pakai: python3 -I scripts/pantau_kabar/basis.py pangkas | hapus <id> | uji"""
import contextlib, datetime as dt, fcntl, hashlib, hmac, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

SIMPAN_HARI = 30
KOLOM = ("id", "sumber", "waktu", "teks", "tautan", "media", "jenis_sumber", "akun_sidik", "jenis_bencana", "laporan_langsung", "kab",
         "model", "sinyal_id", "dibuat", "digolongkan", "kuat_ulang", "relevan", "korban", "pengungsian", "kejadian_baru")
SKEMA = """
CREATE TABLE IF NOT EXISTS kabar (
  id TEXT PRIMARY KEY, sumber TEXT NOT NULL, waktu TEXT, teks TEXT NOT NULL, tautan TEXT, media TEXT, jenis_sumber TEXT NOT NULL,
  akun_sidik TEXT NOT NULL, jenis_bencana TEXT, laporan_langsung INTEGER, kab TEXT, model TEXT, sinyal_id TEXT,
  dibuat TEXT NOT NULL, digolongkan INTEGER NOT NULL DEFAULT 0, kuat_ulang INTEGER NOT NULL DEFAULT 0,
  relevan INTEGER, korban INTEGER, pengungsian INTEGER, kejadian_baru TEXT);
CREATE INDEX IF NOT EXISTS kabar_waktu ON kabar (waktu);
CREATE INDEX IF NOT EXISTS kabar_sinyal ON kabar (sinyal_id);
CREATE INDEX IF NOT EXISTS kabar_golong ON kabar (digolongkan, waktu);
CREATE TABLE IF NOT EXISTS status_sumber (
  sumber TEXT NOT NULL, waktu TEXT NOT NULL, berhasil INTEGER NOT NULL, jumlah INTEGER, galat TEXT);
CREATE INDEX IF NOT EXISTS status_sumber_waktu ON status_sumber (sumber, waktu);
CREATE TABLE IF NOT EXISTS buangan (
  jam TEXT NOT NULL, sumber TEXT NOT NULL, alasan TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (jam, sumber, alasan));
"""   # buangan: hanya hitungan dan alasan per sumber per jam, tanpa teks (ALGORITMA 2)


class Terkunci(RuntimeError):
    pass


class GaramHilang(RuntimeError):
    pass


def jalur_basis():
    return os.environ.get("PMK_BASIS") or os.path.join(os.path.expanduser("~"), ".pantau-kabar", "kabar.sqlite")


def buka(jalur=None):
    jalur = jalur or jalur_basis()
    if jalur != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(jalur)), exist_ok=True)
    db = sqlite3.connect(jalur, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript(SKEMA)
    return db


@contextlib.contextmanager
def kunci(sumber, jalur=None):
    """Satu putaran per sumber (P8): putaran kedua berhenti dengan Terkunci."""
    dasar = jalur or jalur_basis()
    if dasar == ":memory:":
        yield
        return
    f = open("%s.%s.kunci" % (dasar, re.sub(r"\W", "", sumber)), "w")
    try:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Terkunci(sumber)
        yield
    finally:
        f.close()


def sidik_akun(nama, garam=None):
    """HMAC-SHA-256 nama akun (atau domain), 16 heksadesimal. Satu arah; nama akun tidak dikembalikan dan tidak disimpan."""
    garam = garam or os.environ.get("PMK_GARAM")
    if not garam:
        raise GaramHilang("PMK_GARAM belum diisi di berkas lingkungan Mac mini")
    return hmac.new(garam.encode(), (nama or "").strip().lower().encode(), hashlib.sha256).hexdigest()[:16]


def id_kabar(sumber, id_asli, tautan):
    """Sidik sumber + id asli; tanpa id asli (RSS tanpa guid) dipakai tautan."""
    return hashlib.sha1(("%s|%s" % (sumber, id_asli or tautan or "")).encode()).hexdigest()[:16]


def ada(db, id_):
    return db.execute("SELECT 1 FROM kabar WHERE id=?", (id_,)).fetchone() is not None


def hitung_buang(db, jam, sumber, alasan, n=1):
    db.execute("INSERT INTO buangan (jam,sumber,alasan,n) VALUES (?,?,?,?) ON CONFLICT(jam,sumber,alasan) DO UPDATE SET n=n+excluded.n",
               (jam, sumber, alasan, n))


def simpan(db, k, kini=None):
    """-> True bila baris baru; False bila id sama (pencacah duplikat_id naik, P2)."""
    kini = lib.kini_utc(kini)
    sudah = dict(k)
    sudah.setdefault("dibuat", lib.iso(kini))
    sudah["digolongkan"] = sudah.get("digolongkan") or 0
    sudah["kuat_ulang"] = sudah.get("kuat_ulang") or 0
    isi = [sudah.get(c) for c in KOLOM]
    cur = db.execute("INSERT OR IGNORE INTO kabar (%s) VALUES (%s)" % (",".join(KOLOM), ",".join("?" * len(KOLOM))), isi)
    if cur.rowcount == 0:
        hitung_buang(db, kini.strftime("%Y-%m-%dT%H"), k["sumber"], "duplikat_id")
        return False
    return True


def bersihkan_galat(g):
    """Galat singkat tanpa kunci atau tautan bertoken (S6)."""
    g = re.sub(r"https?://[^\s]+", "[tautan]", str(g or ""))
    g = re.sub(r"(?i)(bearer|key|token|apikey|api_key)[=: ]+\S+", r"\1 [dihapus]", g)
    return g[:160] or None


def catat_status(db, sumber, berhasil, jumlah, galat=None, kini=None):
    """Satu baris per sumber per siklus. Gagal -> jumlah NULL (kosong bukan nol)."""
    db.execute("INSERT INTO status_sumber (sumber,waktu,berhasil,jumlah,galat) VALUES (?,?,?,?,?)",
               (sumber, lib.iso(lib.kini_utc(kini)), 1 if berhasil else 0, jumlah if berhasil else None, bersihkan_galat(galat)))
    db.commit()


def pangkas(db, kini=None, hari=SIMPAN_HARI):
    """Hapus kabar, status_sumber, dan buangan lebih tua dari `hari` (P6, S10). waktu kosong memakai `dibuat`."""
    batas = lib.iso(lib.kini_utc(kini) - dt.timedelta(days=hari))
    a = db.execute("DELETE FROM kabar WHERE COALESCE(waktu, dibuat) < ?", (batas,)).rowcount
    b = db.execute("DELETE FROM status_sumber WHERE waktu < ?", (batas,)).rowcount
    c = db.execute("DELETE FROM buangan WHERE jam < ?", (batas[:13],)).rowcount
    db.commit()
    return {"kabar": a, "status_sumber": b, "buangan": c}


def hapus_unggahan(db, id_):
    """Permintaan penghapusan satu unggahan (PDP): hapus baris di Mac mini. -> jam arsip R2 yang memuatnya (YYYY-MM-DD/HH) atau None.
    Berkas jam itu ditulis ulang oleh kirim.arsip_jam (idempoten per jalur) sehingga salinan R2 tidak lagi memuat id ini."""
    r = db.execute("SELECT waktu, dibuat FROM kabar WHERE id=?", (id_,)).fetchone()
    if not r:
        return None
    db.execute("DELETE FROM kabar WHERE id=?", (id_,))
    db.commit()
    t = lib.urai_iso(r["dibuat"])
    return t.strftime("%Y-%m-%d/%H")


def uji():
    kini = dt.datetime(2026, 12, 1, 12, 0, tzinfo=lib.UTC)
    db = buka(":memory:")
    # P5 sidik: dua nama sama -> sama, nama lain -> beda; nama tidak muncul di kolom mana pun
    a, b, c = sidik_akun("Akun_A", "g"), sidik_akun(" akun_a ", "g"), sidik_akun("akun_b", "g")
    assert a == b and a != c and len(a) == 16 and sidik_akun("akun_a", "g2") != a
    try:
        os.environ.pop("PMK_GARAM", None); sidik_akun("x"); assert False
    except GaramHilang:
        pass
    # P2 id sama dua kali -> satu baris, pencacah naik
    k = dict(id=id_kabar("rss", "g1", None), sumber="rss", waktu=lib.iso(kini), teks="banjir", tautan="https://x/1", media=None,
             jenis_sumber="media_berita", akun_sidik=a)
    assert simpan(db, k, kini) and not simpan(db, k, kini)
    assert db.execute("SELECT COUNT(*) FROM kabar").fetchone()[0] == 1
    assert db.execute("SELECT n FROM buangan WHERE alasan='duplikat_id'").fetchone()[0] == 1
    assert id_kabar("rss", None, "https://x/1") == id_kabar("rss", "", "https://x/1") != id_kabar("gnews", None, "https://x/1")
    assert "akun_a" not in " ".join(str(x) for r in db.execute("SELECT * FROM kabar") for x in tuple(r))
    # P6 pangkas 29 vs 31 hari, status_sumber pada jangka sama
    for h, i in ((29, "a"), (31, "b")):
        t = kini - dt.timedelta(days=h)
        simpan(db, dict(k, id=i, waktu=lib.iso(t), dibuat=lib.iso(t)), kini)
        db.execute("INSERT INTO status_sumber VALUES ('rss',?,1,3,NULL)", (lib.iso(t),))
    assert pangkas(db, kini)["kabar"] == 1 and {r[0] for r in db.execute("SELECT id FROM kabar")} == {k["id"], "a"}
    assert db.execute("SELECT COUNT(*) FROM status_sumber").fetchone()[0] == 1
    # status gagal: jumlah NULL, galat tanpa tautan atau token
    catat_status(db, "rss", False, 7, "HTTP 500 https://x.id/f?key=RAHASIA Bearer abc123", kini)
    r = db.execute("SELECT berhasil, jumlah, galat FROM status_sumber WHERE berhasil=0").fetchone()
    assert r["jumlah"] is None and "RAHASIA" not in r["galat"] and "abc123" not in r["galat"] and "x.id" not in r["galat"]
    # hapus unggahan -> jam arsip, baris hilang
    assert hapus_unggahan(db, "a") == (kini - dt.timedelta(days=29)).strftime("%Y-%m-%d/%H")
    assert hapus_unggahan(db, "tidak-ada") is None
    # P8 kunci berkas
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        j = os.path.join(d, "k.sqlite")
        with kunci("rss", j):
            try:
                with kunci("rss", j):
                    assert False
            except Terkunci:
                pass
            with kunci("gdelt", j):   # sumber lain tidak terhalang
                pass
        with kunci("rss", j):
            pass
    print("uji basis: ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["uji"]:
        uji()
    elif a == ["pangkas"]:
        print(pangkas(buka()))
    elif len(a) == 2 and a[0] == "hapus":
        print(hapus_unggahan(buka(), a[1]))
    else:
        sys.exit("pakai: basis.py pangkas | hapus <id> | uji")
