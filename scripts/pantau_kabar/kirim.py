"""Pengirim ke Worker (kontrak tiket KB-05): POST /api/pmk/ingest (sinyal, ringkasan sumber, tanda hidup ke D1) dan POST /api/pmk/arsip (berkas jam dan sinyal ke R2).
Hanya SINYAL dan ringkasan yang ke D1; kabar per butir (teks) hanya ke R2 privat; tidak pernah ada nama akun atau akun_sidik di badan mana pun (P25, S4).
Tanpa PMK_URL/PMK_TOKEN: mengembalikan {"terkirim": False, "alasan": "belum tersambung"}, tidak berpura-pura. Python 3.9+ stdlib.
Pakai: python3 -I scripts/pantau_kabar/kirim.py uji"""
import datetime as dt, json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basis, lib

BIDANG_SINYAL = ("id", "jenis_bencana", "kab", "waktu_awal", "waktu_akhir", "n_sumber", "skor", "status", "kejadian_id", "ringkas", "ada_alam", "n_kandidat",
                 "korban", "pengungsian", "dari_cadangan", "ambang")
LARANG = ("akun_sidik", "akun", "teks", "nama_akun", "username")


def bersih_sinyal(s):
    return {k: s.get(k) for k in BIDANG_SINYAL}


def badan_ingest(sinyal, ringkasan_sumber, hidup):
    """Badan ingest: whitelist bidang sinyal; kabar per butir tidak ikut (K5)."""
    b = {"sinyal": [bersih_sinyal(s) for s in sinyal], "sumber": ringkasan_sumber, "hidup": hidup}
    periksa_tanpa_identitas(b, larang=LARANG)
    return b


def periksa_tanpa_identitas(x, larang=("akun_sidik", "akun", "nama_akun", "username")):
    if isinstance(x, dict):
        for k, v in x.items():
            assert k not in larang, "bidang terlarang di badan kirim: " + k
            periksa_tanpa_identitas(v, larang)
    elif isinstance(x, list):
        for v in x:
            periksa_tanpa_identitas(v, larang)


def ringkasan_sumber(db, kini=None):
    """Satu baris per sumber: status terakhir + jumlah 24 jam. Sumber tak pernah tarik tidak ada barisnya (dilaporkan 'belum tersambung' oleh layar)."""
    kini = lib.kini_utc(kini)
    dari = lib.iso(kini - dt.timedelta(hours=24))
    out = []
    for r in db.execute("SELECT sumber, MAX(waktu) w FROM status_sumber GROUP BY sumber"):
        t = db.execute("SELECT berhasil, galat FROM status_sumber WHERE sumber=? AND waktu=? ORDER BY rowid DESC", (r["sumber"], r["w"])).fetchone()
        n = db.execute("SELECT COUNT(*) FROM kabar WHERE sumber=? AND dibuat>=?", (r["sumber"], dari)).fetchone()[0]
        out.append({"sumber": r["sumber"], "waktu_terakhir": r["w"], "berhasil": t["berhasil"], "jumlah_24_jam": n if t["berhasil"] or n else None, "catatan": t["galat"]})
    return out


def tanda_hidup(sumber, kini=None, model_dipakai=None):
    return {"selesai": lib.iso(lib.kini_utc(kini)), "sumber_berhasil": sum(1 for s in sumber if s["berhasil"]), "sumber_total": len(sumber),
            "model_dipakai": model_dipakai or []}


def arsip_jam(db, tanggal_jam):
    """tanggal_jam 'YYYY-MM-DD/HH' (UTC, dari kolom dibuat). -> (jalur R2, isi). Tanpa akun_sidik. Ditulis ulang tiap kali (idempoten): kabar yang dihapus hilang."""
    t, j = tanggal_jam.split("/")
    rows = db.execute("SELECT id,sumber,waktu,teks,tautan,media,jenis_sumber,jenis_bencana,laporan_langsung,kab,model,sinyal_id FROM kabar WHERE dibuat>=? AND dibuat<? ORDER BY id",
                      ("%sT%s:00:00Z" % (t, j), (dt.datetime.fromisoformat("%sT%s:00:00" % (t, j)) + dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:00:00Z"))).fetchall()
    isi = {"jam": tanggal_jam, "kabar": [dict(r) for r in rows]}
    periksa_tanpa_identitas(isi)
    return "pmk/kabar/%s/%s.json" % (t, j), isi


def arsip_sinyal(s, rows):
    """Ringkasan sinyal + daftar kabar (teks pendek, media, jam, tautan) tanpa akun_sidik. Daftar dibuang oleh Worker sesudah 30 hari (W24)."""
    isi = {"sinyal": bersih_sinyal(s), "kabar": [{"teks": r["teks"], "media": r["media"], "waktu": r["waktu"], "tautan": r["tautan"], "sumber": r["sumber"]}
                                              for r in sorted(rows, key=lambda r: (r["waktu"] or "", r["id"])) if r["id"] in s["kabar_id"]]}
    periksa_tanpa_identitas(isi)
    return "pmk/sinyal/%s.json" % s["id"], isi


def kirim(rute, badan, transport=None):
    """rute 'ingest' | 'arsip'. -> {"terkirim": bool, ...}. Token dari env; tidak pernah dicatat."""
    url, token = os.environ.get("PMK_URL"), os.environ.get("PMK_TOKEN")
    if not (url and token):
        return {"terkirim": False, "alasan": "belum tersambung (PMK_URL atau PMK_TOKEN kosong)"}
    transport = transport or _http
    try:
        return {"terkirim": True, "status": transport(url.rstrip("/") + "/api/pmk/" + rute, badan, token)}
    except Exception as e:
        return {"terkirim": False, "alasan": "gagal: " + basis.bersihkan_galat(type(e).__name__ + " " + str(getattr(e, "code", "")))}


def _http(url, badan, token):
    r = urllib.request.Request(url, json.dumps(badan, ensure_ascii=False).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + token,
                                                                                     "User-Agent": "pantau-kabar/1.0"})
    with urllib.request.urlopen(r, timeout=30) as f:
        return f.status


def uji():
    kini = dt.datetime(2026, 12, 1, 10, 30, tzinfo=lib.UTC)
    db = basis.buka(":memory:")
    k = dict(id="k1", sumber="rss", waktu=lib.iso(kini), teks="Banjir Bekasi", tautan="https://x/1", media="ya", jenis_sumber="media_berita", akun_sidik="RAHASIASIDIK",
             jenis_bencana="banjir", kab="32|Kabupaten Bekasi", model="m1")
    basis.simpan(db, k, kini)
    basis.catat_status(db, "rss", True, 1, None, kini)
    basis.catat_status(db, "gdelt", False, None, "HTTP 429", kini)
    sm = ringkasan_sumber(db, kini)
    assert {s["sumber"]: (s["berhasil"], s["jumlah_24_jam"]) for s in sm} == {"rss": (1, 1), "gdelt": (0, None)}
    h = tanda_hidup(sm, kini)
    assert h == {"selesai": "2026-12-01T10:30:00Z", "sumber_berhasil": 1, "sumber_total": 2, "model_dipakai": []}   # P26
    s = {"id": "sg1", "jenis_bencana": "banjir", "kab": "32|Kabupaten Bekasi", "waktu_awal": "a", "waktu_akhir": "b", "n_sumber": 3, "skor": 2, "status": "perlu",
         "kejadian_id": None, "ada_alam": 0, "n_kandidat": 0, "korban": 0, "pengungsian": 0, "dari_cadangan": 0, "ambang": "hipotesis", "kabar_id": ["k1"], "teks": "bocor", "akun_sidik": "bocor"}
    b = badan_ingest([s], sm, h)
    assert b["sinyal"][0]["ambang"] == "hipotesis" and "bocor" not in json.dumps(b) and "RAHASIASIDIK" not in json.dumps(b) and "kabar_id" not in b["sinyal"][0]   # P25
    try:
        badan_ingest([s], [{"sumber": "x", "akun_sidik": "z"}], h); assert False
    except AssertionError as e:
        assert "terlarang" in str(e)
    jalur, isi = arsip_jam(db, "2026-12-01/10")
    assert jalur == "pmk/kabar/2026-12-01/10.json" and len(isi["kabar"]) == 1 and "RAHASIASIDIK" not in json.dumps(isi)   # S4
    assert arsip_jam(db, "2026-12-01/11")[1]["kabar"] == []
    jalur, isi = arsip_sinyal(s, [dict(k, waktu=k["waktu"])])
    assert jalur == "pmk/sinyal/sg1.json" and isi["kabar"][0]["teks"] == "Banjir Bekasi" and "RAHASIASIDIK" not in json.dumps(isi)
    for v in ("PMK_URL", "PMK_TOKEN"):
        os.environ.pop(v, None)
    assert kirim("ingest", b)["terkirim"] is False and "belum tersambung" in kirim("ingest", b)["alasan"]
    os.environ.update(PMK_URL="https://uji.invalid", PMK_TOKEN="tok")
    diterima = []
    assert kirim("arsip", {"jalur": jalur}, lambda u, bd, t: diterima.append((u, t)) or 200) == {"terkirim": True, "status": 200} and diterima == [("https://uji.invalid/api/pmk/arsip", "tok")]
    assert "tok" not in kirim("ingest", b, lambda *a: (_ for _ in ()).throw(OSError("tok bocor")))["alasan"]
    os.environ.pop("PMK_URL"); os.environ.pop("PMK_TOKEN")
    print("uji kirim: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: kirim.py uji")
    uji()
