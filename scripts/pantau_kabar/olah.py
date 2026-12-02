"""Orkestrasi Mac mini: satu penarik per sumber (berkunci berkas), olah (golong, kelompok, cocokkan, kirim, tanda hidup), pangkas, arsip jam.
Pakai: python3 -I scripts/pantau_kabar/olah.py tarik rss|gnews|gdelt|tiktok | olah | pangkas | arsip_jam [YYYY-MM-DD/HH] | uji
Berkas lingkungan (env.contoh) dimuat oleh launchd; modul ini tidak membaca atau mencetak nilai rahasia. Selang: lihat DESAIN-TEKNIS (launchd)."""
import datetime as dt, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basis, golong, kirim, lib, saring, sinyal, tarik, tarik_tiktok

PENARIK = {"rss": tarik.tarik_rss, "gnews": tarik.tarik_gnews, "gdelt": tarik.tarik_gdelt, "tiktok": tarik_tiktok.tarik_tiktok}
BATAS_GOLONG = 200   # kabar per siklus olah; sisanya siklus berikut (biaya terukur)


def siklus_tarik(nama, db, kini=None, penarik=None, geo=None):
    """Satu putaran satu sumber. Terkunci -> berhenti (P8). Gagal -> status berhasil=0, jumlah None; sumber lain tak terganggu (P7)."""
    kini = lib.kini_utc(kini)
    with basis.kunci(nama):
        try:
            kabar, st = (penarik or PENARIK[nama])()
        except basis.GaramHilang:
            raise
        except Exception as e:
            basis.catat_status(db, nama, False, None, "%s: %s" % (type(e).__name__, e), kini)
            return {"sumber": nama, "berhasil": False}
        if not st["berhasil"]:
            basis.catat_status(db, nama, False, None, st.get("galat"), kini)
            return {"sumber": nama, "berhasil": False}
        lolos, hitung = saring.saring(db, kabar, kini, geo)
        baru = sum(1 for k in lolos if basis.simpan(db, {c: k.get(c) for c in basis.KOLOM if c in k} | {"jenis_bencana": k["jenis_bencana"], "kab": k["kab"]}, kini))
        db.commit()
        basis.catat_status(db, nama, True, len(kabar), st.get("galat"), kini)
        return {"sumber": nama, "berhasil": True, "mentah": len(kabar), "lolos_saringan": len(lolos), "berwilayah": sum(1 for k in lolos if k["kab"]), "baru": baru, "buangan": hitung}


def _nama_kab(kab):
    return kab.split("|", 1)[1] if kab and "|" in kab else None


def golongkan_antrean(db, kini=None, geo=None, **kw):
    """Golongkan kabar digolongkan=0 (termasuk golongan ulang dari lapis 4). Wilayah dari model dicari ulang lewat Geo.cari (satu kali)."""
    rows = db.execute("SELECT id, teks, kab FROM kabar WHERE digolongkan=0 ORDER BY COALESCE(waktu, dibuat) DESC LIMIT ?", (BATAS_GOLONG,)).fetchall()
    kabar = [{"id": r["id"], "teks": r["teks"], "wilayah_nama": _nama_kab(r["kab"])} for r in rows]
    if not kabar:
        return {}
    hasil, laporan = golong.golongkan(kabar, **kw)
    kab_lama = {r["id"]: r["kab"] for r in rows}
    for i, o in hasil.items():
        kab = kab_lama[i]
        if not kab and o.get("wilayah_teks"):
            g = (geo or saring.geo_bawaan()).cari(o["wilayah_teks"])
            kab = g["kab"][0] if g["kab"] else None
        db.execute("UPDATE kabar SET relevan=?, jenis_bencana=COALESCE(?, jenis_bencana), laporan_langsung=?, kab=?, model=?, digolongkan=?, korban=?, pengungsian=?, "
                   "kejadian_baru=?, kuat_ulang=kuat_ulang+1 WHERE id=?",
                   (int(o["relevan"]), o["jenis_bencana"], None if o["laporan_langsung"] is None else int(o["laporan_langsung"]), kab, o["model"], o["digolongkan"],
                    int(o["korban"]), int(o["pengungsian"]), o["kejadian_baru"], i))
    db.commit()
    return laporan


def olah(db, kini=None, alam=None, kj=None, dari_cadangan=False, **kw):
    """Golong -> kelompok -> cocokkan -> simpan sinyal_id -> bangun badan -> kirim. -> ringkasan putaran (tanpa nilai rahasia)."""
    kini = lib.kini_utc(kini)
    lap = golongkan_antrean(db, kini, **kw)
    dari = lib.iso(kini - dt.timedelta(hours=72))
    rows = [dict(r) for r in db.execute("SELECT * FROM kabar WHERE waktu >= ? AND jenis_bencana IS NOT NULL AND kab IS NOT NULL", (dari,))]
    sn = sinyal.bangun(rows, kini, alam, kj, dari_cadangan)
    for s in sn:
        s["ringkas"] = sinyal.ringkas_baku(s, _nama_kab(s["kab"])) if s["status"] == "perlu" and s["n_kandidat"] == 0 else None
        db.executemany("UPDATE kabar SET sinyal_id=? WHERE id=?", [(s["id"], i) for i in s["kabar_id"]])
    db.commit()
    sm = kirim.ringkasan_sumber(db, kini)
    modul = sorted({r["model"] for r in rows if r.get("model")})
    h = kirim.tanda_hidup(sm, kini, modul)
    hasil = {"ingest": kirim.kirim("ingest", kirim.badan_ingest(sn, sm, h)), "sinyal": len(sn), "perlu": sum(1 for s in sn if s["status"] == "perlu"),
             "golong": lap, "arsip": []}
    pita = {r["id"]: r["sumber"] for r in rows}
    for s in sn:
        j, isi = kirim.arsip_sinyal(s, [r for r in rows if r["id"] in s["kabar_id"]])
        hasil["arsip"].append(kirim.kirim("arsip", {"jalur": j, "isi": isi}))
    return hasil


def ambil_kj(kini=None, hari=7):
    """Daftar kejadian Buku Besar untuk menghitung kandidat (baca saja, token pipeline PIPA_TOKEN). Tanpa token/URL -> None (n_kandidat tak diketahui)."""
    url, tok = os.environ.get("PMK_URL"), os.environ.get("PIPA_TOKEN")
    if not (url and tok):
        return None
    P = lib.muat("scripts/siklus/pasang.py", "siklus_pasang")
    kini = lib.kini_utc(kini)
    return P._tarik(P._http(tok), url.rstrip("/"), "jendela", (kini - dt.timedelta(days=hari)).strftime("%Y-%m-%d"), kini.strftime("%Y-%m-%d"))


def cli(a):
    db = basis.buka()
    if a[:1] == ["tarik"] and len(a) == 2 and a[1] in PENARIK:
        try:
            print(json.dumps(siklus_tarik(a[1], db), ensure_ascii=False))
        except basis.Terkunci:
            print("putaran %s masih berjalan, dilewati" % a[1])
    elif a == ["olah"]:
        print(json.dumps(olah(db, alam=sinyal.muat_alam(), kj=ambil_kj()), ensure_ascii=False))
    elif a == ["pangkas"]:
        print(basis.pangkas(db))
    elif a[:1] == ["arsip_jam"]:
        jam = a[1] if len(a) > 1 else (lib.kini_utc() - dt.timedelta(hours=1)).strftime("%Y-%m-%d/%H")
        j, isi = kirim.arsip_jam(db, jam)
        print(j, kirim.kirim("arsip", {"jalur": j, "isi": isi}))
    else:
        sys.exit("pakai: olah.py tarik rss|gnews|gdelt|tiktok | olah | pangkas | arsip_jam [YYYY-MM-DD/HH]")


if __name__ == "__main__":
    cli(sys.argv[1:])
