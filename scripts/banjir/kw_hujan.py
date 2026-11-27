"""Fitur hujan ekstrem CHIRPS v2.0 per kecamatan untuk model kerawanan banjir -> data/raw/banjir/kerawanan/fitur_hujan.json

Sumber: CHIRPS v2.0 harian 0,25 derajat (UCSB CHC), berkas tahunan NetCDF. Periode 1991-2021 SAJA: sengaja berhenti
2021 supaya tahun periode uji 2022-2025 tidak ikut membentuk fitur. Tiap berkas global (~65 MB) dipotong ke kotak
Indonesia (lat -12..7, lon 94..142) segera sesudah unduh; yang disimpan hanya potongannya (npz), berkas global dihapus.

Fitur per sel (mm atau hari per tahun):
  hujan_maks1_rata   rata-rata maksimum harian tahunan
  hujan_maks3_rata   rata-rata maksimum jumlah 3 hari bergulir tahunan (jendela dihitung menerus lintas tahun,
                     dimiliki tahun hari terakhirnya)
  hujan_p99          persentil 99 hari basah (>= 1 mm) sepanjang periode
  hujan_rp10         hujan harian periode ulang 10 tahun, Gumbel metode momen dari maksimum tahunan
  hari_lebat         rata-rata hari per tahun dengan hujan >= 50 mm
  hari_sangat_lebat  rata-rata hari per tahun dengan hujan >= 100 mm
  hujan_tahunan      rata-rata jumlah hujan tahunan (pembanding AHP)
Sel sah = minimal 90% hari bernilai; sel laut CHIRPS kosong.

Ke kecamatan: rata-rata berbobot luas irisan sel sah dengan poligon (shapely, luas derajat x cos lintang sel).
Kecamatan yang lebih kecil dari sel otomatis memakai sel yang memuatnya. Kecamatan yang tak menyentuh sel sah
(pulau kecil di sel laut) memakai sel sah terdekat yang pusatnya berjarak <= 0,25 derajat dari poligon; selain itu
semua fitur null. Tanda per kecamatan: sel_tanda irisan|tetangga|kosong, sel_cakupan = porsi luas di sel sah.

Pakai (venv riset, bukan Actions: butuh numpy, netCDF4, shapely):
  python scripts/banjir/kw_hujan.py ambil   # unduh + potong, bisa dilanjut, maks 2 unduhan bersamaan
  python scripts/banjir/kw_hujan.py susun   # fitur sel -> kecamatan -> fitur_hujan.json
  python scripts/banjir/kw_hujan.py uji     # swauji luring dengan deret mainan
"""
import json, math, os, random, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

AKAR = os.path.normpath(os.path.join(os.path.dirname(__file__), "../.."))
CACHE = os.path.join(AKAR, "data/raw/banjir/kerawanan/chirps")
KELUAR = os.path.join(AKAR, "data/raw/banjir/kerawanan/fitur_hujan.json")
URL = "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/global_daily/netcdf/p25/chirps-v2.0.{y}.days_p25.nc"
TAHUN = list(range(1991, 2022))
KOTAK = {"lat": (-12.0, 7.0), "lon": (94.0, 142.0)}
RES = 0.25
SAH_MIN = 0.9
FITUR = ["hujan_maks1_rata", "hujan_maks3_rata", "hujan_p99", "hujan_rp10", "hari_lebat", "hari_sangat_lebat", "hujan_tahunan"]
BULAT = {"hari_lebat": 2, "hari_sangat_lebat": 3}


# ---------- ambil ----------

def _potong(nc_path, out_path):
    import numpy as np
    from netCDF4 import Dataset
    with Dataset(nc_path) as d:
        lat = d.variables["latitude"][:].astype(float)
        lon = d.variables["longitude"][:].astype(float)
        il = np.where((lat > KOTAK["lat"][0]) & (lat < KOTAK["lat"][1]))[0]
        jl = np.where((lon > KOTAK["lon"][0]) & (lon < KOTAK["lon"][1]))[0]
        v = d.variables["precip"]
        x = v[:, il.min():il.max() + 1, jl.min():jl.max() + 1]
        x = np.ma.filled(x.astype("float32"), np.nan)
        x[x < 0] = np.nan  # nilai isi -9999
        n = x.shape[0]
    np.savez_compressed(out_path + ".tmp.npz", p=x, lat=lat[il.min():il.max() + 1], lon=lon[jl.min():jl.max() + 1],
                        hari=np.array([n]))
    os.replace(out_path + ".tmp.npz", out_path)
    return n


def _unduh(y):
    out = os.path.join(CACHE, f"chirps_{y}_idn.npz")
    if os.path.exists(out):
        return y, "ada"
    part = os.path.join(CACHE, f"chirps-v2.0.{y}.days_p25.nc.part")
    tunggu = 20
    for coba in range(8):
        try:
            sudah = os.path.getsize(part) if os.path.exists(part) else 0
            req = urllib.request.Request(URL.format(y=y), headers={"User-Agent": "riset-banjir/1.0"})
            if sudah:
                req.add_header("Range", f"bytes={sudah}-")
            with urllib.request.urlopen(req, timeout=180) as r:
                total = sudah + int(r.headers.get("Content-Length") or 0)
                mode = "ab" if (sudah and r.status == 206) else "wb"
                with open(part, mode) as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        f.write(b)
            if total and os.path.getsize(part) < total:
                raise IOError("unduhan terpotong")
            n = _potong(part, out)
            os.remove(part)
            return y, f"ok {n} hari"
        except urllib.error.HTTPError as e:
            if e.code == 416 and os.path.exists(part):  # sudah utuh
                try:
                    n = _potong(part, out); os.remove(part); return y, f"ok {n} hari"
                except Exception:
                    os.remove(part)
            pesan = f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            pesan = repr(e)[:120]
        jeda = tunggu * (2 ** coba) + random.uniform(0, 10)
        print(f"  {y}: {pesan}; coba lagi {jeda:.0f} dtk", flush=True)
        time.sleep(min(jeda, 900))
    return y, "GAGAL"


def ambil():
    os.makedirs(CACHE, exist_ok=True)
    sisa = [y for y in TAHUN if not os.path.exists(os.path.join(CACHE, f"chirps_{y}_idn.npz"))]
    print(f"{len(TAHUN) - len(sisa)} tahun sudah di cache, {len(sisa)} diunduh", flush=True)

    def kerja(y):
        r = _unduh(y)
        time.sleep(3)  # jeda sopan antarunduhan
        print(f"  {r[0]}: {r[1]}", flush=True)
        return r

    with ThreadPoolExecutor(2) as ex:  # CHC 429 bila lebih dari 2 bersamaan
        hasil = list(ex.map(kerja, sisa))
    gagal = [y for y, s in hasil if s == "GAGAL"]
    print("gagal:", gagal or "tidak ada")
    return not gagal


# ---------- fitur sel ----------

def fitur_sel(p, tahun_hari, wajib_sah=SAH_MIN):
    """p: (hari, sel) mm; tahun_hari: tahun tiap hari. -> {fitur: array(sel)} dengan NaN untuk sel tak sah."""
    import numpy as np
    p = np.asarray(p, dtype="float64")
    th = np.asarray(tahun_hari)
    ns = p.shape[1]
    sah = np.mean(~np.isnan(p), axis=0) >= wajib_sah
    thn = np.unique(th)
    # jumlah 3 hari bergulir menerus; jendela milik tahun hari terakhirnya; dua hari pertama deret tak punya jendela
    r3 = np.full_like(p, np.nan)
    r3[2:] = p[2:] + p[1:-1] + p[:-2]
    mx1 = np.full((len(thn), ns), np.nan); mx3 = mx1.copy(); jml = mx1.copy(); h50 = mx1.copy(); h100 = mx1.copy()
    with np.errstate(all="ignore"):
        import warnings
        warnings.simplefilter("ignore", RuntimeWarning)
        for i, y in enumerate(thn):
            m = th == y
            blok = p[m]
            mx1[i] = np.nanmax(blok, axis=0)
            mx3[i] = np.nanmax(r3[m], axis=0)
            nhari = np.sum(~np.isnan(blok), axis=0)
            # jumlah tahunan diskalakan ke hari penuh bila ada hari kosong (sel sah >= 90%)
            jml[i] = np.nansum(blok, axis=0) * np.where(nhari > 0, m.sum() / np.maximum(nhari, 1), np.nan)
            h50[i] = np.sum(blok >= 50, axis=0)
            h100[i] = np.sum(blok >= 100, axis=0)
        mu, sd = np.nanmean(mx1, axis=0), np.nanstd(mx1, axis=0, ddof=1)
    beta = math.sqrt(6) * sd / math.pi
    loc = mu - 0.5772156649 * beta
    rp10 = loc - beta * math.log(-math.log(1 - 1 / 10))
    p99 = np.full(ns, np.nan)
    for j in np.where(sah)[0]:
        b = p[:, j]
        b = b[b >= 1.0]
        if b.size:
            p99[j] = np.percentile(b, 99)
    out = {
        "hujan_maks1_rata": mu, "hujan_maks3_rata": np.nanmean(mx3, axis=0), "hujan_p99": p99, "hujan_rp10": rp10,
        "hari_lebat": np.mean(h50, axis=0), "hari_sangat_lebat": np.mean(h100, axis=0), "hujan_tahunan": np.nanmean(jml, axis=0),
    }
    for k in out:
        out[k] = np.where(sah, out[k], np.nan)
    return out


# ---------- agregasi ----------

def geom_kec():
    """-> {"prov|kab|kec": shapely geometry}; bagian terbelah digabung. Kunci sama dengan bahaya.poligon_kec()."""
    from shapely.geometry import shape
    from shapely.ops import unary_union
    sys.path.insert(0, os.path.dirname(__file__))
    from wilayah import PROVINSI
    bag = {}
    for kode in PROVINSI:
        for f in json.load(open(os.path.join(AKAR, "public/geo/kecamatan", f"{kode}.json"), encoding="utf-8"))["features"]:
            k = f"{kode}|{f['properties']['kab']}|{f['properties']['kec']}"
            g = shape(f["geometry"])
            if not g.is_valid:
                g = g.buffer(0)
            bag.setdefault(k, []).append(g)
    return {k: (v[0] if len(v) == 1 else unary_union(v)) for k, v in bag.items()}


def agregasi(geoms, lat, lon, nilai, res=RES, tetangga=RES):
    """geoms {kunci: geom}; lat/lon pusat sel (1D); nilai {fitur: (nlat, nlon)} NaN = sel tak sah.
    -> {kunci: {fitur..., sel_tanda, sel_cakupan}}"""
    import numpy as np
    from shapely.geometry import box, Point
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    nama = list(nilai)
    sah = ~np.isnan(nilai[nama[0]])  # sah ditentukan fitur pertama; fitur lain yang kosong sendiri dilewati per fitur
    h = res / 2
    out = {}
    for kunci, g in geoms.items():
        x0, y0, x1, y1 = g.bounds
        ii = np.where((lat + h > y0) & (lat - h < y1))[0]
        jj = np.where((lon + h > x0) & (lon - h < x1))[0]
        bobot, sel, luas_semua = [], [], 0.0
        for i in ii:
            c = math.cos(math.radians(lat[i]))
            for j in jj:
                a = g.intersection(box(lon[j] - h, lat[i] - h, lon[j] + h, lat[i] + h)).area * c
                if a <= 0:
                    continue
                luas_semua += a
                if sah[i, j]:
                    bobot.append(a); sel.append((i, j))
        tanda = "irisan"
        cak = (sum(bobot) / luas_semua) if luas_semua > 0 else 0.0
        if not sel:
            # sel sah terdekat dalam radius tetangga dari poligon
            i2 = np.where((lat > y0 - tetangga - h) & (lat < y1 + tetangga + h))[0]
            j2 = np.where((lon > x0 - tetangga - h) & (lon < x1 + tetangga + h))[0]
            calon = []
            for i in i2:
                for j in j2:
                    if sah[i, j]:
                        d = g.distance(Point(lon[j], lat[i]))
                        if d <= tetangga + 1e-9:
                            calon.append((d, i, j))
            if calon:
                _, i, j = min(calon)
                sel, bobot, tanda = [(i, j)], [1.0], "tetangga"
            else:
                tanda = "kosong"
        r = {}
        for f in nama:
            if not sel:
                r[f] = None; continue
            v = [(nilai[f][i, j], w) for (i, j), w in zip(sel, bobot) if not math.isnan(nilai[f][i, j])]
            if not v:
                r[f] = None; continue
            x = sum(a * w for a, w in v) / sum(w for _, w in v)
            r[f] = round(float(x), BULAT.get(f, 1))
        r["sel_tanda"] = tanda
        r["sel_cakupan"] = round(cak, 3)
        out[kunci] = r
    return out


def susun():
    import numpy as np
    ada = [y for y in TAHUN if os.path.exists(os.path.join(CACHE, f"chirps_{y}_idn.npz"))]
    hilang = sorted(set(TAHUN) - set(ada))
    if not ada:
        sys.exit("cache kosong: jalankan ambil dulu")
    ps, th, lat, lon = [], [], None, None
    for y in ada:
        z = np.load(os.path.join(CACHE, f"chirps_{y}_idn.npz"))
        if lat is None:
            lat, lon = z["lat"], z["lon"]
        ps.append(z["p"]); th += [y] * z["p"].shape[0]
    p = np.concatenate(ps, axis=0)
    nlat, nlon = p.shape[1], p.shape[2]
    print(f"{len(ada)} tahun, {p.shape[0]} hari, kisi {nlat}x{nlon}", flush=True)
    flat = p.reshape(p.shape[0], -1)
    darat = np.where(np.mean(~np.isnan(flat), axis=0) > 0)[0]
    fs = fitur_sel(flat[:, darat], th)
    nilai = {}
    for k, v in fs.items():
        a = np.full(nlat * nlon, np.nan); a[darat] = v
        nilai[k] = a.reshape(nlat, nlon)
    print(f"sel darat {len(darat)}, sel sah {int(np.sum(~np.isnan(nilai['hujan_maks1_rata'])))}", flush=True)
    geoms = geom_kec()
    sys.path.insert(0, os.path.dirname(__file__))
    from bahaya import poligon_kec
    kunci = set(poligon_kec())
    assert set(geoms) == kunci, f"kunci beda dengan poligon_kec: {len(set(geoms) ^ kunci)}"
    data = agregasi(geoms, lat, lon, nilai)
    data = {k: data[k] for k in sorted(data)}
    meta = {
        "sumber": "CHIRPS v2.0 harian 0,25 derajat (UCSB Climate Hazards Center), " + URL.format(y="YYYY"),
        "periode": f"{min(ada)}-{max(ada)} ({len(ada)} tahun" + (f"; hilang {hilang})" if hilang else ")"),
        "tahun_hilang": hilang,
        "metode": ("Fitur dihitung per sel 0,25 derajat lalu dirata-rata berbobot luas irisan sel sah dengan poligon "
                   "kecamatan (shapely; luas derajat x cos lintang). Sel sah = >= 90% hari bernilai. Kecamatan tanpa "
                   "irisan sel sah memakai sel sah terdekat yang pusatnya <= 0,25 derajat dari poligon (sel_tanda=tetangga); "
                   "selain itu null (sel_tanda=kosong). maks3: jumlah 3 hari bergulir menerus lintas tahun, milik tahun hari "
                   "terakhir. p99: persentil 99 hari >= 1 mm sepanjang periode. rp10: Gumbel metode momen, "
                   "x = mu - 0,5772 beta - beta ln(-ln 0,9), beta = sqrt(6) s / pi, s simpangan baku sampel maks tahunan."),
        "fitur": {"hujan_maks1_rata": "mm", "hujan_maks3_rata": "mm", "hujan_p99": "mm", "hujan_rp10": "mm",
                  "hari_lebat": "hari/tahun >= 50 mm", "hari_sangat_lebat": "hari/tahun >= 100 mm", "hujan_tahunan": "mm/tahun"},
        "catatan": [
            "Periode sengaja berhenti 2021 agar tahun uji 2022-2025 tidak ikut membentuk fitur.",
            "CHIRPS diketahui meremehkan hujan ekstrem harian dibanding stasiun (produk satelit+stasiun yang dihaluskan; "
            "bandingkan catatan ERA5 di scripts/banjir/RISET-KAJIAN-LUAR.md 4.3): pakai sebagai peringkat relatif, bukan angka mutlak.",
            "Resolusi 0,25 derajat (~28 km) kasar untuk kecamatan: kecamatan kecil di satu sel mendapat nilai sel yang sama.",
            "Hilang = null, bukan 0. sel_cakupan = porsi luas kecamatan yang jatuh di sel sah.",
        ],
        "dibuat": time.strftime("%Y-%m-%d"),
    }
    os.makedirs(os.path.dirname(KELUAR), exist_ok=True)
    with open(KELUAR, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "data": data}, f, ensure_ascii=False, separators=(",", ":"))
    tanda = {}
    for r in data.values():
        tanda[r["sel_tanda"]] = tanda.get(r["sel_tanda"], 0) + 1
    print(f"tulis {KELUAR}: {len(data)} kecamatan, tanda {tanda}")
    for f in FITUR:
        v = sorted(r[f] for r in data.values() if r[f] is not None)
        if v:
            print(f"  {f}: terisi {len(v)}/{len(data)}  min {v[0]}  median {v[len(v)//2]}  maks {v[-1]}")


# ---------- uji ----------

def uji():
    import numpy as np
    from shapely.geometry import box
    # deret mainan: 2 tahun x 365 hari, 3 sel
    th = [2001] * 365 + [2002] * 365
    p = np.zeros((730, 3))
    p[10, 0] = 120; p[11, 0] = 30; p[12, 0] = 10        # 2001: maks1 120, maks3 160, 1 hari >=100, 1 hari >=50
    p[400, 0] = 60; p[401, 0] = 60; p[402, 0] = 60     # 2002: maks1 60, maks3 180, 3 hari >=50
    p[363:367, 1] = 40                                  # jendela lintas tahun: 2002 memiliki 3 hari yang berakhir 1 Jan + ...
    p[:, 2] = np.nan                                    # sel laut
    f = fitur_sel(p, th)
    ok = lambda a, b: abs(a - b) < 1e-6  # noqa: E731
    assert ok(f["hujan_maks1_rata"][0], 90), f["hujan_maks1_rata"]
    assert ok(f["hujan_maks3_rata"][0], 170), f["hujan_maks3_rata"]
    assert ok(f["hari_lebat"][0], 2.0) and ok(f["hari_sangat_lebat"][0], 0.5)
    assert ok(f["hujan_tahunan"][0], (160 + 180) / 2)
    # sel 1: 2001 hari 363,364 (=80 di ujung); 2002 hari 365,366 -> jendela berakhir 365: 40+40+40=120, 366: 120
    assert ok(f["hujan_maks3_rata"][1], (80 + 120) / 2), f["hujan_maks3_rata"][1]
    # p99 hari basah: sel 0 hari basah = [120,30,10,60,60,60]
    assert ok(f["hujan_p99"][0], np.percentile([120, 30, 10, 60, 60, 60], 99))
    # Gumbel momen: maks [120,60] mu 90 s 42.426
    s = np.std([120, 60], ddof=1); b = math.sqrt(6) * s / math.pi
    assert ok(f["hujan_rp10"][0], 90 - 0.5772156649 * b - b * math.log(-math.log(0.9)))
    for k in FITUR:
        assert np.isnan(f[k][2]), k                     # sel laut = NaN, bukan 0
    # sel dengan 50% hari kosong tidak sah
    q = np.ones((730, 1)); q[:365] = np.nan
    assert np.isnan(fitur_sel(q, th)["hujan_maks1_rata"][0])
    # agregasi: kisi 2x2 sel 0,25 deg; sel (1,1) laut
    lat = np.array([0.125, 0.375]); lon = np.array([100.125, 100.375])
    nil = {k: np.array([[10.0, 20.0], [30.0, np.nan]]) for k in FITUR}
    g = {
        "a|b|seperempat": box(100.0, 0.0, 100.25, 0.25),             # tepat sel (0,0)
        "a|b|dua": box(100.125, 0.0, 100.375, 0.25),                 # separuh sel (0,0) separuh (0,1)
        "a|b|kecil": box(100.05, 0.3, 100.06, 0.31),                 # lebih kecil dari sel, di sel (1,0)
        "a|b|pulau": box(100.26, 0.26, 100.27, 0.27),                # hanya di sel laut (1,1) -> tetangga
        "a|b|jauh": box(101.5, 1.5, 101.51, 1.51),                   # tak ada sel sah dalam 0,25 deg -> null
        "a|b|setengah_laut": box(100.25, 0.25, 100.5, 0.5),          # cuma sel laut, sel sah berbatasan -> tetangga
    }
    a = agregasi(g, lat, lon, nil)
    assert a["a|b|seperempat"]["hujan_p99"] == 10.0 and a["a|b|seperempat"]["sel_tanda"] == "irisan"
    assert abs(a["a|b|dua"]["hujan_p99"] - 15.0) < 0.06, a["a|b|dua"]
    assert a["a|b|kecil"]["hujan_p99"] == 30.0
    assert a["a|b|pulau"]["sel_tanda"] == "tetangga" and a["a|b|pulau"]["hujan_p99"] in (20.0, 30.0)
    assert a["a|b|jauh"]["sel_tanda"] == "kosong" and all(a["a|b|jauh"][k] is None for k in FITUR)
    assert a["a|b|setengah_laut"]["sel_tanda"] == "tetangga"
    # campuran sah dan laut: cakupan < 1, nilai dari sel sah saja
    a2 = agregasi({"x|y|z": box(100.25, 0.0, 100.5, 0.5)}, lat, lon, nil)["x|y|z"]
    assert a2["hujan_p99"] == 20.0 and 0.45 < a2["sel_cakupan"] < 0.55, a2
    print("uji kw_hujan: lulus")


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else ""
    if m == "ambil":
        sys.exit(0 if ambil() else 1)
    elif m == "susun":
        susun()
    elif m == "uji":
        uji()
    else:
        sys.exit(__doc__)
