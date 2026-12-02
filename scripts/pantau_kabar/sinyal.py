"""Sinyal kejadian (KB-08, ALGORITMA 4-8, 12): kelompok jendela 3 jam per (jenis, kab), sumber berdiri sendiri, skor 0-4, status mesin
(pantau / perlu / pendukung), data alam dari berkas yang ada, pencocokan ke Buku Besar lewat scripts/siklus/pasang.py (HITUNG saja, tidak menulis).
Benar/Salah/Ganda/Terkonfirmasi hanya dari keputusan piket di Worker; modul ini tidak pernah membuat, menggabung, atau menutup kejadian (D8).
AMBANG adalah satu konstanta berlabel HIPOTESIS (D7, Q4). Python 3.9+ stdlib. Pakai: python3 -I scripts/pantau_kabar/sinyal.py uji"""
import datetime as dt, hashlib, json, os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

AMBANG = {"label": "hipotesis", "jendela_jam": 3, "sumber_min": 3, "kemiripan": 0.5, "kedaluwarsa_jam": 48, "pembaruan_korban_sumber": 2,
          "pembaruan_korban_jam": 6, "usia_alam_hari": 3}
KUNCI_JENIS = {"pesisir": "gelombang"}   # registri -> kunci Buku Besar; "udara" tidak dibandingkan (tak ada kunci) -> pencocokan kosong
TAK_DIBANDINGKAN = {"udara"}
JENIS_MEDIA_WIBAWA = ("media_berita", "instansi")
JENIS_CUACA = ("banjir", "longsor", "cuaca")


def id_sinyal(jenis, kab, waktu_awal):
    return hashlib.sha1(("%s|%s|%s" % (jenis, kab, waktu_awal)).encode()).hexdigest()[:12]


def _sumber_mandiri(rows):
    """ALGORITMA 4: n_sumber = akun_sidik berbeda. Kabar akun_umum bertanda laporan_langsung=0 yang mirip kabar lebih tua (jaccard >= 0,5)
    memakai sumber kabar yang ditiru. Media/instansi tidak pernah digabung (4.3)."""
    U = lib.umum()
    kunci = {r["id"]: U.kunci_judul(r["teks"]) for r in rows}
    wakil, sumber = {}, set()
    for r in sorted(rows, key=lambda r: (r["waktu"], r["id"])):
        a = r["akun_sidik"]
        if r["jenis_sumber"] == "akun_umum" and r["laporan_langsung"] == 0:
            for e in rows:
                if e is not r and (e["waktu"], e["id"]) < (r["waktu"], r["id"]) and U.jaccard(kunci[r["id"]], kunci[e["id"]]) >= AMBANG["kemiripan"]:
                    a = wakil.get(e["id"], e["akun_sidik"])
                    break
        wakil[r["id"]] = a
        sumber.add(a)
    return sumber


def kelompok(rows):
    """rows: kabar (dict) berjenis_bencana, kab, waktu (iso) terisi dan relevan != 0. -> [daftar kabar per sinyal] deterministik.
    Kabar sesudah jendela membuka sinyal baru, kecuali sinyal berjalan sudah memenuhi ambang `perlu` (menunggu piket) -> menambah sinyal itu."""
    J = dt.timedelta(hours=AMBANG["jendela_jam"])
    per = {}
    for r in sorted((r for r in rows if r["jenis_bencana"] and r["kab"] and r["waktu"] and r["relevan"] != 0), key=lambda r: (r["waktu"], r["id"])):
        daftar = per.setdefault((r["jenis_bencana"], r["kab"]), [])
        t = lib.urai_iso(r["waktu"])
        if daftar and (t - lib.urai_iso(daftar[-1][0]["waktu"]) < J or _ambang(daftar[-1], None)):
            daftar[-1].append(r)
        else:
            daftar.append([r])
    return [g for k in sorted(per) for g in per[k]]


def _ambang(g, alam):
    return len(_sumber_mandiri(g)) >= AMBANG["sumber_min"] or (any(r["jenis_sumber"] == "media_berita" for r in g) and alam is True)


# ---------------------------------------------------------------- data alam (ALGORITMA 12)
def muat_alam(akar=None, kini=None):
    """Baca berkas alam yang sudah ada. Berkas hilang/basi -> None (ditulis 'tidak terjangkau', bukan 'tidak cocok')."""
    akar = akar or lib.AKAR
    kini = lib.kini_utc(kini)

    def b(rel):
        try:
            with open(os.path.join(akar, "public", rel), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None
    cu = b("banjir/data/cuaca_bmkg_kab10.json")
    if cu:
        t = lib.urai_iso(cu.get("dibuat"))
        if not t or kini - t > dt.timedelta(days=AMBANG["usia_alam_hari"]):
            cu = None   # prakiraan basi: tidak dipakai
    return {"cuaca": cu, "karhutla": b("data/peta_karhutla_kab.json"), "gunungapi": b("banjir/data/gunungapi_status.json")}


def alam_cocok(jenis, kab, waktu_akhir, alam, kab4=None, teks=""):
    """True (sinyal alam cocok), False (ada data, tidak cocok), None (tidak ada sinyal alam / tidak terjangkau). Gempa: radius belum ditetapkan -> None."""
    if not alam:
        return None
    hari = (lib.urai_iso(waktu_akhir) + dt.timedelta(hours=7)).strftime("%Y-%m-%d")
    if jenis in JENIS_CUACA:
        cu = alam.get("cuaca")
        k = ((cu or {}).get("kab") or {}).get((kab4 or "")[:2] + "." + (kab4 or "")[2:])
        if not k:
            return None
        h2 = (lib.urai_iso(waktu_akhir) + dt.timedelta(hours=31)).strftime("%Y-%m-%d")   # hari kabar dan hari berikutnya
        kond = [x.get("kondisi") or "" for x in k.get("hari") or [] if x.get("tgl") in (hari, h2)]
        return None if not kond else any(("lebat" in c.lower() or "petir" in c.lower()) for c in kond)
    if jenis in ("karhutla", "gunungapi", "kekeringan"):
        d = {"karhutla": alam.get("karhutla"), "gunungapi": alam.get("gunungapi"), "kekeringan": None}[jenis]
        s = lib.muat("scripts/data/dalops_kabar.py", "data_dalops_kabar").alam(jenis, {"kab_kode": [kab], "judul": teks, "lokasi": teks}, d, hari)
        return {"aktif": True, "normal": False}.get(s)
    return None


# ---------------------------------------------------------------- pencocok (hanya hitung)
def cocokkan(jenis, kab, waktu_awal, sid, kj):
    """-> (n_kandidat|None, kejadian_id|None). kj = daftar kejadian Buku Besar [{id, jenis, kab4, mulai, fase}] atau None (tak terjangkau -> None).
    Memakai pasang.bertahap APA ADANYA tanpa tulis: 'baru' = 0, 'tambah' = 1, 'ambigu' = jumlah kandidat. Jenis tanpa kunci / kab tak terpetakan -> None."""
    if kj is None or jenis in TAK_DIBANDINGKAN:
        return None, None
    P = lib.muat("scripts/siklus/pasang.py", "siklus_pasang")
    k4 = P.KN.kab4(kab)
    if not k4:
        return None, None
    rek = {"sumber": "pmk", "kode": sid, "jenis": (KUNCI_JENIS.get(jenis, jenis),), "kab": [k4], "tgl": (waktu_awal or "")[:10], "nilai": {}, "akhir": None}
    kep, _, _ = P.bertahap([rek], kj, [], 0)
    if not kep:
        return None, None
    a = kep[0]
    return {"baru": (0, None), "tambah": (1, a.get("kejadian_id")), "ambigu": (len(a.get("kandidat", [])), None)}.get(a["aksi"], (None, None))


NAMA_JENIS = {"banjir": "Banjir", "longsor": "Longsor", "karhutla": "Kebakaran hutan dan lahan", "gempa": "Gempa", "gunungapi": "Erupsi gunung api",
              "cuaca": "Cuaca ekstrem", "pesisir": "Gelombang tinggi dan rob", "kekeringan": "Kekeringan", "udara": "Kabut asap"}


def ringkas_baku(s, nama_kab):
    """Kalimat baku dari angka sinyal (D6, P34): tidak ada angka dari luar sinyal, tidak ada kata 'padam' atau 'aman'."""
    w = (lib.urai_iso(s["waktu_awal"]) + dt.timedelta(hours=7)).strftime("%H.%M")
    t = "%s, %s: %d sumber berdiri sendiri sejak %s WIB" % (NAMA_JENIS.get(s["jenis_bencana"], s["jenis_bencana"]), nama_kab, s["n_sumber"], w)
    t += ", ada foto atau video dari lokasi" if s["langsung"] else ""
    t += ". Data alam: " + ("cocok" if s["ada_alam"] else "belum cocok atau belum terjangkau") + ". Belum diperiksa piket."
    return t


def bangun(rows, kini=None, alam=None, kj=None, dari_cadangan=False, diputuskan=()):
    """rows -> daftar sinyal (dict siap ingest: tanpa teks per butir, tanpa akun_sidik) ditambah kunci 'kabar_id' (id kabar penyusun, hanya untuk basis lokal).
    Status mesin saja: pantau | perlu | pendukung. `diputuskan` = id sinyal yang sudah diputuskan piket (kabar baru menambah sinyal itu, status tak diubah mesin)."""
    kini = lib.kini_utc(kini)
    hasil = []
    for g in kelompok(rows):
        a = g[0]
        akhir = max(r["waktu"] for r in g)
        awal = a["waktu"]
        sid = id_sinyal(a["jenis_bencana"], a["kab"], awal)
        sumber = _sumber_mandiri(g)
        teks_gabung = " ".join(r["teks"] for r in g)
        P = lib.muat("scripts/siklus/pasang.py", "siklus_pasang") if alam else None
        k4 = P.KN.kab4(a["kab"]) if P else None
        alm = alam_cocok(a["jenis_bencana"], a["kab"], akhir, alam, k4, teks_gabung)
        langsung = any(r["laporan_langsung"] == 1 for r in g)
        wibawa = any(r["jenis_sumber"] in JENIS_MEDIA_WIBAWA for r in g)
        ambang = _ambang(g, alm)
        skor = int(len(sumber) >= AMBANG["sumber_min"]) + int(langsung) + int(wibawa) + int(alm is True)
        n_kand, kid = cocokkan(a["jenis_bencana"], a["kab"], awal, sid, kj)
        status = "pendukung" if n_kand == 1 else ("perlu" if ambang else "pantau")
        kor = _sumber_mandiri([r for r in g if r.get("korban")])          # ALGORITMA 4: sumber berdiri sendiri, bukan akun mentah
        ung = _sumber_mandiri([r for r in g if r.get("pengungsian")])
        hasil.append({"id": sid, "jenis_bencana": a["jenis_bencana"], "kab": a["kab"], "waktu_awal": awal, "waktu_akhir": akhir, "n_sumber": len(sumber),
                      "skor": skor, "status": status, "kejadian_id": kid, "n_kandidat": n_kand, "ada_alam": int(alm is True), "alam_terjangkau": alm is not None,
                      "langsung": langsung, "berwibawa": wibawa, "korban": int(len(kor) >= AMBANG["pembaruan_korban_sumber"]),
                      "pengungsian": int(len(ung) >= AMBANG["pembaruan_korban_sumber"]), "dari_cadangan": int(dari_cadangan),
                      "belum_digolongkan_model": all(r.get("model") == "penyaring_kata" for r in g), "diputuskan": sid in set(diputuskan),
                      "kedaluwarsa": status == "pantau" and kini - lib.urai_iso(akhir) > dt.timedelta(hours=AMBANG["kedaluwarsa_jam"]),
                      "ambigu_perlu_dipilih": bool(n_kand and n_kand > 1), "kabar_id": [r["id"] for r in g],
                      "sumber_kabar": sorted({r["sumber"] for r in g}), "ambang": AMBANG["label"]})
    return hasil


def antrean(sinyal):
    """Urutan antrean periksa (ALGORITMA 5.3): kandidat baru dulu (perlu, n_kandidat 0), lalu skor turun, lalu waktu_akhir terbaru."""
    return sorted(sinyal, key=lambda s: (0 if s["status"] == "perlu" and s["n_kandidat"] == 0 else 1, -s["skor"], _neg(s["waktu_akhir"])))


def _neg(iso):
    return -lib.urai_iso(iso).timestamp()


def rencana_notif(s, riwayat=(), kini=None):
    """Notifikasi yang SEHARUSNYA dibuat (ALGORITMA 8; pembuat nyata = Worker). riwayat [{sinyal_id, kejadian_id|None, jenis, waktu iso}]. -> daftar jenis ('baru', 'pembaruan_korban').
    Tidak ada notifikasi dari sinyal yang seluruhnya digolongkan lapis 4 (menunggu golongan ulang) maupun sinyal yang sudah diputuskan piket."""
    kini = lib.kini_utc(kini)
    if s["belum_digolongkan_model"] or s.get("diputuskan"):
        return []
    out = []
    if s["status"] == "perlu" and s["n_kandidat"] == 0 and not any(r["sinyal_id"] == s["id"] and r["jenis"] == "baru" for r in riwayat):
        out.append("baru")
    if s["status"] == "pendukung" and (s["korban"] or s["pengungsian"]):
        # sekali per 6 jam PER KEJADIAN (ALGORITMA 8); sinyal tanpa kejadian_id: per sinyal
        if not any(r["jenis"] == "pembaruan_korban" and (r.get("sinyal_id") == s["id"] or (s.get("kejadian_id") and r.get("kejadian_id") == s["kejadian_id"])) and kini - lib.urai_iso(r["waktu"]) < dt.timedelta(hours=AMBANG["pembaruan_korban_jam"])
                   for r in riwayat):
            out.append("pembaruan_korban")
    return out


# ---------------------------------------------------------------- pita Media sosial Alun-alun (KB-14): jumlah dan tautan pencarian, tanpa akun dan isi
MEDSOS = ("tiktok", "instagram", "threads", "facebook")


def pita_per_kejadian(sinyal, rows_per_id):
    """-> {kejadian_id: {"jumlah": {sumber: n}, "tautan_pencarian": {sumber: url}}} hanya untuk sinyal yang cocok satu kejadian. Tanpa nama akun, isi, atau tautan unggahan.
    rows_per_id {id kabar: sumber}. Sumber tanpa unggahan tidak ditulis (kosong bukan nol)."""
    out = {}
    for s in sinyal:
        if not s["kejadian_id"]:
            continue
        n = {}
        for i in s["kabar_id"]:
            sm = rows_per_id.get(i)
            if sm in MEDSOS:
                n[sm] = n.get(sm, 0) + 1
        if n:
            d = out.setdefault(s["kejadian_id"], {"jumlah": {}, "tautan_pencarian": {}})
            for sm, c in n.items():
                d["jumlah"][sm] = d["jumlah"].get(sm, 0) + c
                q = urllib.parse.quote("%s %s" % (NAMA_JENIS.get(s["jenis_bencana"], s["jenis_bencana"]), s["kab"].split("|")[-1]))
                d["tautan_pencarian"][sm] = {"tiktok": "https://www.tiktok.com/search?q=" + q, "instagram": "https://www.instagram.com/explore/search/keyword/?q=" + q,
                                             "threads": "https://www.threads.net/search?q=" + q, "facebook": "https://www.facebook.com/search/top?q=" + q}[sm]
    return out


def uji():
    t0 = dt.datetime(2026, 12, 1, 3, 0, tzinfo=lib.UTC)
    kini = t0 + dt.timedelta(hours=4)
    R = lambda i, menit, akun, js="media_berita", jenis="banjir", kab="32|Kabupaten Bekasi", teks=None, **kw: dict(
        {"id": i, "sumber": "rss", "waktu": lib.iso(t0 + dt.timedelta(minutes=menit)), "teks": teks or ("Banjir %s di Bekasi" % i), "jenis_sumber": js, "akun_sidik": akun,
         "jenis_bencana": jenis, "kab": kab, "laporan_langsung": None, "relevan": 1, "korban": 0, "pengungsian": 0, "model": "m1"}, **kw)
    # P14: tiga akun berbeda dalam 3 jam -> satu sinyal, n_sumber 3, perlu
    s = bangun([R("a", 0, "s1", teks="satu kabar banjir rendam permukiman Bekasi"), R("b", 20, "s2", "akun_umum", teks="dua laporan genangan setinggi lutut kampung"),
                R("c", 60, "s3", "akun_umum", teks="tiga video air meluap jalan raya utama")], kini)
    assert len(s) == 1 and s[0]["n_sumber"] == 3 and s[0]["status"] == "perlu" and s[0]["n_kandidat"] is None and s[0]["skor"] == 2   # >=3 sumber + berwibawa
    assert "kabar_id" in s[0] and not any(k in s[0] for k in ("teks", "akun_sidik"))
    # P15: satu akun tiga kabar, atau dua akun dengan satu salinan: bukan perlu
    s = bangun([R("a", 0, "s1", teks="banjir rendam desa Bekasi parah"), R("b", 10, "s1", teks="genangan naik kampung lain sore"), R("c", 20, "s1", teks="air meluap sungai")], kini)
    assert s[0]["n_sumber"] == 1 and s[0]["status"] == "pantau"
    s = bangun([R("a", 0, "s1", "akun_umum", teks="video banjir bandang besar rendam jalan raya Bekasi kota", laporan_langsung=1),
                R("b", 5, "s2", "akun_umum", teks="video banjir bandang besar rendam jalan raya Bekasi kota lagi", laporan_langsung=0),
                R("c", 8, "s3", "akun_umum", teks="warga mengungsi dekat sungai", laporan_langsung=1)], kini)
    assert s[0]["n_sumber"] == 2 and s[0]["status"] == "pantau" and s[0]["langsung"]
    # P16: satu media + alam cocok -> perlu (jalur kedua); alam tidak terjangkau -> tetap pantau
    alam = {"cuaca": {"dibuat": "2026-12-01T00:00+07:00", "kab": {"32.16": {"hari": [{"tgl": "2026-12-01", "kondisi": "Hujan Lebat"}]}}}}
    P = lib.muat("scripts/siklus/pasang.py", "siklus_pasang")
    kab_uji = next(k for k, v in P.KN._KODE.items() if v == "3216")
    s = bangun([R("a", 0, "s1", kab=kab_uji)], kini, alam)
    assert s[0]["status"] == "perlu" and s[0]["ada_alam"] == 1 and s[0]["skor"] == 2
    s = bangun([R("a", 0, "s1", kab=kab_uji)], kini, {"cuaca": None})
    assert s[0]["status"] == "pantau" and not s[0]["alam_terjangkau"]
    # P17: kabar >3 jam sesudah, sinyal lama menunggu piket -> menambah sinyal lama; kalau lama masih pantau -> sinyal baru
    tiga = [R("a", 0, "s1", teks="a banjir x"), R("b", 5, "s2", "akun_umum", teks="b banjir y"), R("c", 9, "s3", "akun_umum", teks="c banjir z")]
    s = bangun(tiga + [R("d", 300, "s4", teks="d banjir baru jauh")], kini + dt.timedelta(hours=5))
    assert len(s) == 1 and s[0]["n_sumber"] == 4
    s = bangun([R("a", 0, "s1", teks="a banjir x"), R("d", 300, "s4", teks="d banjir baru jauh")], kini + dt.timedelta(hours=5))
    assert len(s) == 2 and s[0]["id"] != s[1]["id"]
    # lintas kab/jenis tidak digabung; tanpa kab / relevan=0 tidak membentuk sinyal
    s = bangun([R("a", 0, "s1"), R("b", 1, "s2", kab="32|Kabupaten Bogor"), R("c", 2, "s3", jenis="longsor"), R("d", 3, "s4", kab=None), R("e", 4, "s5", relevan=0)], kini)
    assert len(s) == 3
    # P18/P19: pencocok hanya hitung. kj fiktif untuk uji: satu kandidat -> pendukung, nol -> perlu + baru, dua -> ambigu perlu
    k4 = P.KN.kab4(kab_uji)
    kj = lambda *ids: [{"id": i, "jenis": "banjir", "kab4": k4, "mulai": "2026-12-01", "fase": "terdeteksi"} for i in ids]
    tiga = [R("a", 0, "s1", kab=kab_uji, teks="a banjir x"), R("b", 5, "s2", "akun_umum", kab=kab_uji, teks="b banjir y"), R("c", 9, "s3", "akun_umum", kab=kab_uji, teks="c banjir z")]
    s = bangun(tiga, kini, kj=kj("KJ-2026-AAAAAAAA"))[0]
    assert s["status"] == "pendukung" and s["n_kandidat"] == 1 and s["kejadian_id"] == "KJ-2026-AAAAAAAA" and rencana_notif(s) == []
    s = bangun(tiga, kini, kj=kj())[0]
    assert s["status"] == "perlu" and s["n_kandidat"] == 0 and s["kejadian_id"] is None and rencana_notif(s) == ["baru"]
    assert rencana_notif(s, [{"sinyal_id": s["id"], "jenis": "baru", "waktu": lib.iso(kini)}]) == []          # sekali per sinyal
    s = bangun(tiga, kini, kj=kj("KJ-2026-AAAAAAAA", "KJ-2026-BBBBBBBB"))[0]
    assert s["status"] == "perlu" and s["n_kandidat"] == 2 and s["kejadian_id"] is None and s["ambigu_perlu_dipilih"]
    # P20: pendukung + korban dari >= 2 sumber -> satu pembaruan per 6 jam
    kor = [dict(r, korban=1, teks=r["teks"] + " korban") for r in tiga]
    s = bangun(kor, kini, kj=kj("KJ-2026-AAAAAAAA"))[0]
    assert s["korban"] == 1 and rencana_notif(s, [], kini) == ["pembaruan_korban"]
    assert rencana_notif(s, [{"sinyal_id": s["id"], "jenis": "pembaruan_korban", "waktu": lib.iso(kini - dt.timedelta(hours=2))}], kini) == []
    assert rencana_notif(s, [{"sinyal_id": s["id"], "jenis": "pembaruan_korban", "waktu": lib.iso(kini - dt.timedelta(hours=7))}], kini) == ["pembaruan_korban"]
    # per kejadian: sinyal LAIN pada kejadian sama yang baru memberi pembaruan menahan notifikasi ini
    assert rencana_notif(s, [{"sinyal_id": "lain", "kejadian_id": "KJ-2026-AAAAAAAA", "jenis": "pembaruan_korban", "waktu": lib.iso(kini - dt.timedelta(hours=1))}], kini) == []
    assert rencana_notif(s, [{"sinyal_id": "lain", "kejadian_id": "KJ-2026-ZZZZZZZZ", "jenis": "pembaruan_korban", "waktu": lib.iso(kini - dt.timedelta(hours=1))}], kini) == ["pembaruan_korban"]
    # korban dari dua akun yang satu menyalin yang lain = satu sumber
    dua = [dict(kor[0], id="x1", jenis_sumber="akun_umum", akun_sidik="u1", laporan_langsung=1, teks="warga tewas tertimbun longsor kampung Bekasi besar sekali"),
           dict(kor[0], id="x2", jenis_sumber="akun_umum", akun_sidik="u2", laporan_langsung=0, teks="warga tewas tertimbun longsor kampung Bekasi besar sekali lagi")]
    assert bangun(dua, kini, kj=kj("KJ-2026-AAAAAAAA"))[0]["korban"] == 0
    assert bangun([dict(kor[0], teks=kor[0]["teks"])], kini, kj=kj("KJ-2026-AAAAAAAA"))[0]["korban"] == 0   # satu sumber tidak cukup
    # lapis 4 tidak memicu notifikasi
    s = bangun([dict(r, model="penyaring_kata") for r in tiga], kini, kj=kj())[0]
    assert s["belum_digolongkan_model"] and rencana_notif(s) == []
    # kj tidak terjangkau -> n_kandidat None, jujur; jenis tanpa kunci (udara) None
    assert bangun(tiga, kini)[0]["n_kandidat"] is None and bangun([dict(r, jenis_bencana="udara") for r in tiga], kini, kj=kj())[0]["n_kandidat"] is None
    # antrean + ringkas baku (P34)
    s = bangun(tiga + [R("z", 0, "z1", jenis="longsor", kab=kab_uji, teks="z longsor jalan")], kini, kj=kj())
    a = antrean(s)
    assert a[0]["status"] == "perlu" and a[-1]["status"] == "pantau"
    r = ringkas_baku(a[0], "Kabupaten Bekasi")
    assert "3 sumber berdiri sendiri sejak 10.00 WIB" in r and "padam" not in r and "aman" not in r.lower() and "http" not in r
    # P27 deterministik
    assert json.dumps(bangun(tiga, kini, kj=kj()), sort_keys=True) == json.dumps(bangun(list(reversed(tiga)), kini, kj=kj()), sort_keys=True)
    # KB-14 pita: hanya medsos, tanpa akun/isi
    pm = [R("t1", 0, "s1", "akun_umum", sumber="tiktok", kab=kab_uji, teks="t1 banjir"), R("t2", 3, "s2", "akun_umum", sumber="tiktok", kab=kab_uji, teks="t2 banjir"),
          R("n1", 6, "s3", kab=kab_uji, teks="n1 banjir")]
    sp = bangun(pm, kini, kj=kj("KJ-2026-AAAAAAAA"))
    pita = pita_per_kejadian(sp, {r["id"]: r["sumber"] for r in pm})
    assert pita["KJ-2026-AAAAAAAA"]["jumlah"] == {"tiktok": 2} and "s1" not in json.dumps(pita) and "tiktok.com/search" in json.dumps(pita)
    print("uji sinyal: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: sinyal.py uji")
    uji()
