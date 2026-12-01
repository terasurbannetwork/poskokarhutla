"""Penarik TikTok (KB-04): menjalankan scripts/umum/tiktok.mjs (tagar publik lewat peramban lokal CDP, tanpa login) lalu membaca berkas hariannya.
Tagar yang bertemu login/captcha dicatat gagal dan dilewati; tidak ada upaya mengakali (S8). Selang 30 menit (launchd).
Waktu terbit diturunkan dari id video (31 bit teratas snowflake TikTok = detik epoch); di luar rentang wajar -> kosong (tidak ikut sinyal).
Nama akun hanya jadi sidik; tautan ditulis tanpa nama akun (@/video/<id>, jalur kanonik TikTok, belum diuji di peramban) karena alamat asli memuat nama akun. Python 3.9+ stdlib. Pakai: python3 -I scripts/pantau_kabar/tarik_tiktok.py uji"""
import datetime as dt, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basis, lib

MAKS_TEKS = 1000


def waktu_dari_id(vid, kini=None):
    try:
        t = dt.datetime.fromtimestamp(int(vid) >> 32, lib.UTC)
    except (ValueError, OverflowError, OSError):
        return None
    kini = lib.kini_utc(kini)
    return t if dt.datetime(2016, 9, 1, tzinfo=lib.UTC) <= t <= kini + dt.timedelta(days=1) else None


def jalankan_mjs(tagar, batas=None):
    """-> (kode_keluar, isi berkas harian | None). Berkas data/raw/medsos/tiktok/<hari WIB>.json (tidak dilacak git)."""
    batas = batas or 60 * len(tagar) + 90
    p = subprocess.run(["node", os.path.join(lib.AKAR, "scripts/umum/tiktok.mjs")] + list(tagar), capture_output=True, text=True, timeout=batas)
    hari = (lib.kini_utc() + dt.timedelta(hours=7)).strftime("%Y-%m-%d")
    f = os.path.join(lib.AKAR, "data/raw/medsos/tiktok", hari + ".json")
    isi = None
    if p.returncode in (0, 3) and os.path.exists(f):
        with open(f, encoding="utf-8") as fh:
            isi = json.load(fh)
    return p.returncode, isi


def tarik_tiktok(tagar=None, jalankan=None, garam=None, kini=None):
    """-> (kabar, status). Peramban tak terjangkau (kode 2) -> gagal. Semua tagar login/kosong -> gagal, jumlah None."""
    tagar = tagar if tagar is not None else sorted({t for ts in lib.daftar("tagar.json")["jenis"].values() for t in ts})
    kode, isi = (jalankan or jalankan_mjs)(tagar)
    if isi is None:
        return [], {"berhasil": False, "jumlah": None, "galat": "peramban CDP tidak terjangkau" if kode == 2 else "tarikan gagal (kode %s)" % kode}
    kabar, lewat, ada = {}, [], 0
    for tg, items in (isi.get("tagar") or {}).items():
        cat = (isi.get("catatan") or {}).get(tg)
        if cat or not items:
            lewat.append("#%s dilewati" % tg)
            if cat:
                continue
        for it in items:
            ada = 1
            k = {"id": basis.id_kabar("tiktok", it["id"], it.get("url")), "sumber": "tiktok", "waktu": lib.iso(waktu_dari_id(it["id"], kini)),
                 "teks": (it.get("teks") or "")[:MAKS_TEKS], "tautan": "https://www.tiktok.com/@/video/" + str(it["id"]), "media": "ya",
                 "jenis_sumber": "akun_umum", "akun_sidik": basis.sidik_akun(it.get("akun") or "", garam)}
            if k["teks"]:
                kabar[k["id"]] = k
    ok = bool(ada) or len(lewat) < len(isi.get("tagar") or {})
    return list(kabar.values()), {"berhasil": ok, "jumlah": len(kabar) if ok else None, "galat": "; ".join(lewat[:4]) or (None if ok else "semua tagar kosong atau login")}


def uji():
    kini = dt.datetime(2026, 12, 1, 12, tzinfo=lib.UTC)
    vid = str(int(dt.datetime(2026, 12, 1, 10, tzinfo=lib.UTC).timestamp()) << 32 | 12345)
    assert waktu_dari_id(vid, kini) == dt.datetime(2026, 12, 1, 10, tzinfo=lib.UTC)
    assert waktu_dari_id("12345", kini) is None and waktu_dari_id("abc", kini) is None
    isi = {"tagar": {"banjir": [{"id": vid, "akun": "AkunRahasia", "teks": "banjir di bekasi #banjir", "url": "https://www.tiktok.com/@AkunRahasia/video/1?x=1"}],
                     "longsor": []}, "catatan": {"longsor": "0 item (login/captcha/halaman kosong), dilewati"}}
    k, st = tarik_tiktok(["banjir", "longsor"], lambda t: (0, isi), "g", kini)
    assert len(k) == 1 and st["berhasil"] and st["jumlah"] == 1 and "#longsor dilewati" in st["galat"]   # P30
    assert "AkunRahasia" not in json.dumps(k) and k[0]["akun_sidik"] == basis.sidik_akun("akunrahasia", "g") and k[0]["tautan"] == "https://www.tiktok.com/@/video/" + vid
    assert k[0]["waktu"] == "2026-12-01T10:00:00Z" and k[0]["jenis_sumber"] == "akun_umum"
    k, st = tarik_tiktok(["longsor"], lambda t: (0, {"tagar": {"longsor": []}, "catatan": {"longsor": "0 item (login/captcha)"}}), "g", kini)
    assert k == [] and not st["berhasil"] and st["jumlah"] is None
    k, st = tarik_tiktok(["x"], lambda t: (2, None), "g", kini)
    assert st["galat"] == "peramban CDP tidak terjangkau" and st["jumlah"] is None
    print("uji tarik_tiktok: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: tarik_tiktok.py uji")
    uji()
