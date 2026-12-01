"""HH-19 (paket hulu-hilir, K11): agregat bekas longsor per kejadian dan uji golongan tutupan (ALGORITMA 12).

Pembaca keluaran detektor `scripts/longsor/lereng_kejadian.py` (milik `longsor`, HH-18, BELUM ada). Modul ini tidak membuat objek dan tidak membaca citra.
KONTRAK `lereng_kejadian/1` yang diharapkan dari detektor (JSON):
  {"skema": "lereng_kejadian/1", "jendela": {"sebelum": [d0, d1], "sesudah": [d0, d1], "lebar": bool}, "tahun_kejadian": Y,
   "objek": [{"id", "lon", "lat", "luas_ha", "kelas_lereng": "<25"|"25-40"|">40"|"tak", "zona": "hulu"|"tengah"|"hilir"|"tak", "subdas": id|"?",
              "golongan": "hutan_utuh"|"terbuka"|"tak_tentu", "blok": [iy, ix]}],        # blok = sel 0,05 derajat (floor(lat/0,05), floor(lon/0,05))
   "teramati": [{"blok": [iy, ix], "kelas_lereng", "golongan", "ha_teramati"}],           # luas teramati per blok, kelas, golongan (penyebut laju)
   "luas_tak_teramati_ha": x}                                                             # piksel kurang adegan bersih: BUKAN bebas bekas longsor
Golongan per objek dan per piksel teramati ditetapkan detektor dengan `golongan()` di bawah (aturan D19) memakai Hansen (bukti_das.Ubin) dan NDVI sebelum.
Bagian yang menunggu detektor: pelebaran alur (butuh komposit sebelum dan sesudah) dan PNG lokasi (HH-20). Agregat di sini dari berkas kontrak saja.
Aturan bahasa: tidak ada kunci "total", "jumlah_gabungan", "rata"; hasil berupa angka dan selang, bukan vonis; teramati nol = "tak_teramati", bukan nol.
Pakai:  python3 scripts/banjir/hulu_hilir_longsor.py uji"""
import collections, math, os, random, sys

AWAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AWAL)

GOLONGAN = ("hutan_utuh", "terbuka", "tak_tentu")
KELAS = ("<25", "25-40", ">40", "tak")
MIN_TERAMATI_HA = 50.0
BATAS_UTUH = 0.8            # HIPOTESIS (Q18): bagian luas objek hutan awal yang belum hilang sebelum Y
BATAS_JARAK = (100, 300, 1000)
BOOT, BENIH = 1000, 20261201


def golongan(frak_hutan_utuh, ndvi_sebelum, ambang_hutan, batas=BATAS_UTUH):
    """D19: hutan_utuh bila >= batas luas adalah hutan awal Hansen yang belum hilang pada tahun < Y DAN NDVI sebelum >= ambang_hutan;
    terbuka bila sebagian besar (> 0,5) bukan hutan utuh atau NDVI sebelum < ambang; selain itu tak_tentu. Masukan None -> tak_tentu (bukan ditebak)."""
    if frak_hutan_utuh is None or ndvi_sebelum is None or ambang_hutan is None:
        return "tak_tentu"
    if frak_hutan_utuh >= batas and ndvi_sebelum >= ambang_hutan:
        return "hutan_utuh"
    if 1 - frak_hutan_utuh > 0.5 or ndvi_sebelum < ambang_hutan:
        return "terbuka"
    return "tak_tentu"


def agregat(doc, kunci):
    """doc kontrak; kunci 'kelas_lereng'|'zona'|'subdas'|'golongan' -> {nilai: {n, luas_ha, teramati_ha (hanya bila kunci ada di tabel teramati), laju_ha_per_km2}}.
    Teramati 0 atau tak ada -> laju None (tak_teramati), bukan 0."""
    out = collections.defaultdict(lambda: {"n": 0, "luas_ha": 0.0, "teramati_ha": 0.0})
    for o in doc["objek"]:
        a = out[o[kunci]]
        a["n"] += 1
        a["luas_ha"] += o["luas_ha"]
    if kunci in ("kelas_lereng", "golongan"):
        k = "kelas_lereng" if kunci == "kelas_lereng" else "golongan"
        for t in doc.get("teramati", []):
            out[t[k]]["teramati_ha"] += t["ha_teramati"]
    hasil = {}
    for nilai, a in sorted(out.items()):
        ada = a["teramati_ha"] > 0
        hasil[nilai] = {"n": a["n"], "luas_ha": round(a["luas_ha"], 2), "teramati_ha": round(a["teramati_ha"], 1) if ada else None,
                        "laju_ha_per_km2": round(a["luas_ha"] / (a["teramati_ha"] / 100), 3) if ada else None}
    return hasil


def _mh(blok_ids, per_blok, kelas_ok):
    """rasio Mantel-Haenszel laju terbuka / laju hutan_utuh; per_blok {blok: {(kelas, golongan): [luas_ha, teramati_ha]}}; blok_ids boleh berulang (bootstrap)"""
    num = den = 0.0
    for c in kelas_ok:
        a = bo = eo = eu = 0.0
        for b in blok_ids:
            t = per_blok.get(b, {})
            a += t.get((c, "terbuka"), (0.0, 0.0))[0]
            bo += t.get((c, "hutan_utuh"), (0.0, 0.0))[0]
            eo += t.get((c, "terbuka"), (0.0, 0.0))[1]
            eu += t.get((c, "hutan_utuh"), (0.0, 0.0))[1]
        T = eo + eu
        if T > 0:
            num += a * eu / T
            den += bo * eo / T
    return None if den <= 0 else num / den


def uji_rasio(doc, min_teramati_ha=MIN_TERAMATI_HA, boot=BOOT, benih=BENIH):
    """ALGORITMA 12: rasio laju terbuka / hutan_utuh, Mantel-Haenszel antar kelas lereng, selang 95 persen bootstrap berblok (blok 0,05 derajat).
    Kelas dengan teramati < min_teramati_ha pada salah satu golongan dikeluarkan dan dicatat. Selang memuat 1 -> 'tidak terbedakan pada kejadian ini'."""
    per_blok = collections.defaultdict(dict)
    tera = collections.Counter()
    for t in doc.get("teramati", []):
        if t["golongan"] in ("hutan_utuh", "terbuka"):
            tera[(t["kelas_lereng"], t["golongan"])] += t["ha_teramati"]
            x = per_blok[tuple(t["blok"])].setdefault((t["kelas_lereng"], t["golongan"]), [0.0, 0.0])
            x[1] += t["ha_teramati"]
    for o in doc["objek"]:
        if o["golongan"] in ("hutan_utuh", "terbuka"):
            per_blok[tuple(o["blok"])].setdefault((o["kelas_lereng"], o["golongan"]), [0.0, 0.0])[0] += o["luas_ha"]
    kelas_ok, dikeluarkan = [], []
    for c in ("<25", "25-40", ">40"):
        eu, eo = tera[(c, "hutan_utuh")], tera[(c, "terbuka")]
        if eu >= min_teramati_ha and eo >= min_teramati_ha:
            kelas_ok.append(c)
        else:
            dikeluarkan.append({"kelas": c, "teramati_hutan_utuh_ha": round(eu, 1), "teramati_terbuka_ha": round(eo, 1), "alasan": f"teramati di bawah {min_teramati_ha:g} ha pada salah satu golongan"})
    n_utuh = sum(1 for o in doc["objek"] if o["golongan"] == "hutan_utuh")
    luas_utuh = sum(o["luas_ha"] for o in doc["objek"] if o["golongan"] == "hutan_utuh")
    luas_semua = sum(o["luas_ha"] for o in doc["objek"])
    ringkas = {"n_objek": len(doc["objek"]), "n_hutan_utuh": n_utuh, "persen_luas_hutan_utuh": None if luas_semua <= 0 else round(100 * luas_utuh / luas_semua, 1),
               "kelas_dikeluarkan": dikeluarkan, "kelas_dipakai": kelas_ok}
    blok = sorted(per_blok)
    r = _mh(blok, per_blok, kelas_ok) if kelas_ok and blok else None
    if r is None:
        return dict(ringkas, status="tak_dapat_dinilai", rasio=None, selang=None, tidak_terbedakan=None)
    rng = random.Random(benih)
    s = sorted(x for x in (_mh([blok[rng.randrange(len(blok))] for _ in blok], per_blok, kelas_ok) for _ in range(boot)) if x is not None)
    if len(s) < boot // 2:
        return dict(ringkas, status="tak_dapat_dinilai", rasio=round(r, 3), selang=None, tidak_terbedakan=None)
    lo, hi = s[int(0.025 * (len(s) - 1))], s[int(math.ceil(0.975 * (len(s) - 1)))]
    return dict(ringkas, status="ok", rasio=round(r, 3), selang=[round(lo, 3), round(hi, 3)], tidak_terbedakan=lo <= 1.0 <= hi)


def jarak_ke_ruas(lon, lat, ruas):
    """jarak (m) titik ke ruas terdekat; ruas [(lon1, lat1, lon2, lat2)], meter lokal di lintang titik. Tanpa ruas -> None"""
    if not ruas:
        return None
    from hulu_hilir_sempadan import LD
    mx, my = LD.meter_per_derajat(lat)
    best = None
    for x1, y1, x2, y2 in ruas:
        ax, ay, bx, by = (x1 - lon) * mx, (y1 - lat) * my, (x2 - lon) * mx, (y2 - lat) * my
        dx, dy = bx - ax, by - ay
        t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
        d = math.hypot(ax + t * dx, ay + t * dy)
        best = d if best is None or d < best else best
    return best


def sebaran_jarak(doc, ruas):
    """kelas jarak 0-100, 100-300, 300-1000, >1000 m: {kelas: {n, luas_ha}}; tanpa ruas sungai -> {"status": "tanpa_sungai"} (bukan nol)"""
    if not ruas:
        return {"status": "tanpa_sungai"}
    nama = ("0-100", "100-300", "300-1000", ">1000")
    out = {k: {"n": 0, "luas_ha": 0.0} for k in nama}
    for o in doc["objek"]:
        d = jarak_ke_ruas(o["lon"], o["lat"], ruas)
        k = nama[sum(1 for b in BATAS_JARAK if d >= b)]
        out[k]["n"] += 1
        out[k]["luas_ha"] = round(out[k]["luas_ha"] + o["luas_ha"], 2)
    return {"status": "ok", "kelas": out}


# ---------------------------------------------------------------- uji
def _doc(rasio, teramati_ha=300.0, n_blok=8, laju_utuh=0.01):
    """data buatan: dua kelas lereng, tiap blok punya teramati sama; laju terbuka = rasio x laju hutan_utuh persis"""
    objek, tera = [], []
    for b in range(n_blok):
        for c in ("<25", ">40"):
            for g, lj in (("hutan_utuh", laju_utuh), ("terbuka", laju_utuh * rasio)):
                tera.append({"blok": [b, 0], "kelas_lereng": c, "golongan": g, "ha_teramati": teramati_ha})
                objek.append({"id": f"{b}{c}{g}", "lon": 107.0 + b * 0.05, "lat": -6.0, "luas_ha": lj * teramati_ha, "kelas_lereng": c, "zona": "hulu", "subdas": "1", "golongan": g, "blok": [b, 0]})
    return {"skema": "lereng_kejadian/1", "objek": objek, "teramati": tera, "luas_tak_teramati_ha": 12.0}


def uji():
    assert golongan(0.9, 0.7, 0.6) == "hutan_utuh" and golongan(0.9, 0.5, 0.6) == "terbuka" and golongan(0.2, 0.8, 0.6) == "terbuka"
    assert golongan(0.6, 0.8, 0.6) == "tak_tentu" and golongan(None, 0.8, 0.6) == "tak_tentu" and golongan(0.9, None, 0.6) == "tak_tentu", "golongan tak ditebak"
    r2 = uji_rasio(_doc(2.0))
    assert r2["status"] == "ok" and abs(r2["rasio"] - 2.0) < 1e-9 and r2["selang"][0] <= 2.0 <= r2["selang"][1] and not r2["tidak_terbedakan"], r2
    r1 = uji_rasio(_doc(1.0))
    assert r1["tidak_terbedakan"] is True and r1["selang"][0] <= 1.0 <= r1["selang"][1], r1
    # kelas dengan teramati < 50 ha dikeluarkan dan dicatat; semua kelas gugur -> tak_dapat_dinilai (bukan rasio 0)
    kecil = uji_rasio(_doc(2.0, teramati_ha=5.0))   # 8 blok x 5 ha = 40 ha < 50
    assert kecil["status"] == "tak_dapat_dinilai" and kecil["rasio"] is None and len(kecil["kelas_dikeluarkan"]) == 3, kecil
    d = _doc(2.0)
    d["teramati"] = [t for t in d["teramati"] if t["kelas_lereng"] != ">40"]
    r = uji_rasio(d)
    assert r["kelas_dipakai"] == ["<25"] and any(x["kelas"] == ">40" for x in r["kelas_dikeluarkan"]) and r["n_hutan_utuh"] == 16, r
    # selang sempit sengaja tidak melebar: blok bervariasi -> selang melebar tetapi memuat nilai sebenarnya
    d = _doc(2.0)
    for o in d["objek"]:
        if o["golongan"] == "terbuka":
            o["luas_ha"] *= 1.0 + 0.5 * ((o["blok"][0] % 3) - 1)
    rv = uji_rasio(d)
    assert rv["selang"][1] - rv["selang"][0] > 0.05, rv
    # agregat: teramati nol -> laju None
    ag = agregat(_doc(2.0), "kelas_lereng")
    assert ag["<25"]["laju_ha_per_km2"] is not None and ag["<25"]["n"] == 16
    dd = _doc(2.0)
    dd["objek"].append({"id": "x", "lon": 107.0, "lat": -6.0, "luas_ha": 3.0, "kelas_lereng": "25-40", "zona": "tengah", "subdas": "9", "golongan": "terbuka", "blok": [0, 0]})
    a2 = agregat(dd, "kelas_lereng")
    assert a2["25-40"]["laju_ha_per_km2"] is None and a2["25-40"]["teramati_ha"] is None and a2["25-40"]["luas_ha"] == 3.0, a2["25-40"]
    assert agregat(dd, "zona")["tengah"]["n"] == 1
    # jarak: sungai barat-timur di lat L; titik 150 m ke utara pada tiga lintang
    from hulu_hilir_sempadan import LD
    for lat in (0.0, -6.9, -7.5):
        my = LD.meter_per_derajat(lat)[1]
        ruas = [(106.9, lat, 107.1, lat)]
        assert abs(jarak_ke_ruas(107.0, lat + 150 / my, ruas) - 150) < 0.5, lat
    assert jarak_ke_ruas(107.0, 0.0, []) is None and sebaran_jarak(_doc(1.0), []) == {"status": "tanpa_sungai"}
    ob = {"objek": [{"lon": 107.0, "lat": 50 / LD.meter_per_derajat(0.0)[1], "luas_ha": 1.0}, {"lon": 107.0, "lat": 500 / LD.meter_per_derajat(0.0)[1], "luas_ha": 2.0}, {"lon": 107.0, "lat": 3000 / LD.meter_per_derajat(0.0)[1], "luas_ha": 4.0}]}
    sj = sebaran_jarak(ob, [(106.9, 0.0, 107.1, 0.0)])["kelas"]
    assert (sj["0-100"]["n"], sj["300-1000"]["n"], sj[">1000"]["n"], sj["100-300"]["n"]) == (1, 1, 1, 0), sj
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["uji"]:
        uji()
    else:
        print(__doc__)
