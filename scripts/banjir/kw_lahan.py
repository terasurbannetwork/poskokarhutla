"""Fitur lahan dan tanah per kecamatan (7.270) untuk model kerawanan banjir -> data/raw/banjir/kerawanan/fitur_lahan.json

Riset lokal: butuh venv dengan numpy, rasterio, shapely, pyproj (bukan Actions). Hanya menghasilkan FITUR; berkas ini
tidak membaca label atau kejadian banjir apa pun.

Tutupan lahan: ESA WorldCover 10 m v100 tahun 2020 (CC-BY 4.0), ubin COG 3x3 derajat di S3 publik. Tahun 2020 dipilih
karena berada di tengah periode latih 2016-2021. Ubin penuh (36.000^2 piksel) tidak diunduh: dibaca lewat /vsicurl/
pada overview faktor 4 (OVR_RESAMPLING_ALG = MODE), piksel 1/3000 derajat = ~37 m di khatulistiwa. Tiap ubin
dibaca utuh sekali, poligon kecamatan dirasterisasi ke kisi ubin (aturan pusat piksel), lalu piksel per kelas
dijumlah per kecamatan lintas ubin. Porsi = piksel kelas / piksel sah (nodata 0 dan ubin laut yang tidak ada TIDAK
masuk penyebut); kecamatan tanpa piksel sah sama sekali -> null. Kecamatan yang terlalu kecil untuk memuat satu pusat
piksel memakai kelas di titik berat (porsi 1 untuk kelas itu).

Tanah: SoilGrids 2.0 (ISRIC, CC-BY 4.0) versi agregat 1000 m, proyeksi Interrupted Goode Homolosine. Poligon
kecamatan ditransformasikan ke Homolosine dengan pyproj (Indonesia berada di satu lobus, tanpa putus), dirasterisasi ke
kisi 1 km, lalu dirata-rata. Satuan g/kg dibagi 10 -> persen. Rata 0-30 cm ditimbang tebal lapisan:
(5 x [0-5] + 10 x [5-15] + 15 x [15-30]) / 30; lapisan 5-15 cm ikut supaya rata 0-30 cm tidak berat sebelah.

Pakai (venv):  python scripts/banjir/kw_lahan.py ambil   |   susun   |   uji
  ambil : baca ubin WorldCover (<= 4 bersamaan, mundur eksponensial), simpan hitungan per ubin ke cache; unduh
          jendela Indonesia SoilGrids ke cache. Bisa dilanjutkan: ubin yang sudah ada di cache dilewati.
  susun : cache -> fitur_lahan.json (semua kunci poligon_kec(); hilang = null, bukan 0).
  uji   : swauji luring dengan raster mainan.
"""
import importlib.util, json, math, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

# PROJ milik PostGIS di PATH/PROJ_LIB merusak rasterio: tunjuk ke data PROJ bawaan rasterio sebelum diimpor.
_rio = importlib.util.find_spec("rasterio")
if _rio and _rio.origin:
    _pd = os.path.join(os.path.dirname(_rio.origin), "proj_data")
    if os.path.isdir(_pd):
        os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = _pd
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "5")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "3")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")

import numpy as np
import rasterio
from rasterio import features
from rasterio.transform import Affine
from rasterio.windows import Window
from shapely.geometry import MultiPolygon, Polygon, box, mapping
import shapely
from pyproj import CRS, Transformer

sys.path.insert(0, os.path.dirname(__file__))
from wilayah import AKAR, PROVINSI

KELUAR_DIR = os.path.join(AKAR, "data/raw/banjir/kerawanan")
KELUAR = os.path.join(KELUAR_DIR, "fitur_lahan.json")
CACHE = os.path.join(KELUAR_DIR, "cache_lahan")

WC_URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/map/ESA_WorldCover_10m_2020_v100_{}_Map.tif"
WC_OVR = 1             # indeks overview rasterio: [2, 4, 8, ...] -> faktor 4, ~37 m
WC_KELAS = (10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100)
FITUR_LAHAN = {        # nama -> kelas WorldCover yang dijumlah
    "lahan_bangun": (50,), "lahan_tani": (40,), "lahan_pohon": (10,), "lahan_semak_rumput": (20, 30),
    "lahan_basah": (90, 95), "lahan_air": (80,), "lahan_terbuka": (60,), "tutup_kedap": (50, 60),
}
SG_URL = "https://files.isric.org/soilgrids/latest/data_aggregated/1000m/{v}/{v}_{d}_mean_1000.tif"
SG_LAPIS = (("0-5cm", 5), ("5-15cm", 10), ("15-30cm", 15))
SG_FITUR = {"tanah_lempung": "clay", "tanah_pasir": "sand"}
SG_NODATA = -32768
KOTAK_ID = (94.0, -12.0, 142.0, 7.0)  # lon0, lat0, lon1, lat1 untuk jendela SoilGrids
PARALEL = 4
PITA = 1500           # baris overview per bacaan (9000 x 1500 piksel)


# ---------- poligon ----------

def poligon():
    """-> {"prov|kab|kec": MultiPolygon lon/lat}; kunci dan penggabungan sama dengan bahaya.poligon_kec()."""
    out = {}
    for kode in PROVINSI:
        for f in json.load(open(os.path.join(AKAR, "public/geo/kecamatan", f"{kode}.json"), encoding="utf-8"))["features"]:
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            k = f"{kode}|{f['properties']['kab']}|{f['properties']['kec']}"
            out.setdefault(k, []).extend(Polygon(p[0], p[1:]) for p in polys if len(p[0]) >= 4)
    return {k: MultiPolygon(v) for k, v in out.items()}


def titik_berat(g):
    c = g.centroid
    return c if g.contains(c) else g.representative_point()


def nama_ubin(lat0, lon0):
    return f"{'N' if lat0 >= 0 else 'S'}{abs(lat0):02d}{'E' if lon0 >= 0 else 'W'}{abs(lon0):03d}"


def daftar_ubin(geom):
    """Ubin 3x3 derajat (pojok kiri bawah) yang beririsan dengan kecamatan mana pun -> {nama: (lat0, lon0)}."""
    out = {}
    for g in geom.values():
        x0, y0, x1, y1 = g.bounds
        for la in range(math.floor(y0 / 3) * 3, math.floor(y1 / 3) * 3 + 1, 3):
            for lo in range(math.floor(x0 / 3) * 3, math.floor(x1 / 3) * 3 + 1, 3):
                n = nama_ubin(la, lo)
                if n not in out and g.intersects(box(lo, la, lo + 3, la + 3)):
                    out[n] = (la, lo)
    return out


# ---------- hitung (dipakai juga oleh swauji) ----------

def hitung_kelas(arr, tf, geom, kunci):
    """arr uint8 kelas (0 = nodata), tf Affine, geom {kunci: shapely} -> ({kunci: {kelas: n}}, {kunci: kelas di titik berat}).

    Titik berat hanya dicatat untuk kecamatan yang titik beratnya jatuh di ubin ini, dipakai bila total piksel sah 0."""
    h, w = arr.shape
    x0, y1 = tf * (0, 0)
    x1, y0 = tf * (w, h)
    kotak = box(x0, y0, x1, y1)
    pilih = [k for k in kunci if geom[k].intersects(kotak)]
    hit, titik = {}, {}
    if not pilih:
        return hit, titik
    idx = {k: i + 1 for i, k in enumerate(pilih)}
    lab = features.rasterize(((mapping(geom[k]), idx[k]) for k in pilih), out_shape=arr.shape, transform=tf,
                             fill=0, dtype="uint16" if len(pilih) < 65535 else "uint32")
    sah = (lab > 0) & (arr > 0)
    if sah.any():
        kode = lab[sah].astype(np.int64) * 256 + arr[sah]
        u, n = np.unique(kode, return_counts=True)
        for c, m in zip(u.tolist(), n.tolist()):
            hit.setdefault(pilih[c // 256 - 1], {})[str(c % 256)] = m
    inv = ~tf
    for k in pilih:
        p = titik_berat(geom[k])
        if kotak.contains(p):
            col, row = inv * (p.x, p.y)
            r, c = int(row), int(col)
            if 0 <= r < h and 0 <= c < w and arr[r, c] > 0:
                titik[k] = int(arr[r, c])
    return hit, titik


def porsi(hit, titik_kelas=None):
    """{kelas: n} (gabungan ubin) -> {fitur: porsi 0..1 | None}. Tanpa piksel sah: kelas titik berat, atau semua None."""
    tot = sum(hit.values())
    if tot == 0:
        if titik_kelas is None:
            return {f: None for f in FITUR_LAHAN}
        return {f: float(titik_kelas in ks) for f, ks in FITUR_LAHAN.items()}
    return {f: round(sum(hit.get(str(c), 0) for c in ks) / tot, 4) for f, ks in FITUR_LAHAN.items()}


def rata_zonal(arr, tf, geom_proj, kunci, nodata=SG_NODATA):
    """Rata nilai piksel sah di dalam poligon (sudah di CRS raster). Tanpa pusat piksel di dalam: piksel titik berat.
    -> {kunci: rata (satuan raster) | None}."""
    h, w = arr.shape
    out = {}
    lab = features.rasterize(((mapping(geom_proj[k]), i + 1) for i, k in enumerate(kunci)), out_shape=arr.shape,
                             transform=tf, fill=0, dtype="uint32")
    sah = (lab > 0) & (arr != nodata)
    s = np.bincount(lab[sah], weights=arr[sah].astype(np.float64), minlength=len(kunci) + 1)
    n = np.bincount(lab[sah], minlength=len(kunci) + 1)
    inv = ~tf
    for i, k in enumerate(kunci):
        if n[i + 1] > 0:
            out[k] = float(s[i + 1] / n[i + 1])
            continue
        p = titik_berat(geom_proj[k])
        col, row = inv * (p.x, p.y)
        r, c = int(row), int(col)
        out[k] = float(arr[r, c]) if 0 <= r < h and 0 <= c < w and arr[r, c] != nodata else None
    return out


def rata_0_30(lapis):
    """lapis [(nilai g/kg | None, tebal cm)] -> persen rata ditimbang tebal; None bila ada lapisan hilang."""
    if any(v is None for v, _ in lapis):
        return None
    return round(sum(v * t for v, t in lapis) / sum(t for _, t in lapis) / 10, 2)


# ---------- ambil ----------

def mundur(fungsi, label, coba=6):
    for i in range(coba):
        try:
            return fungsi()
        except Exception as e:
            if i == coba - 1:
                raise
            t = 5 * 2 ** i
            print(f"  {label}: {type(e).__name__} {str(e)[:140]}; ulang {t} dtk", file=sys.stderr, flush=True)
            time.sleep(t)


def ada_ubin(url):
    """HEAD: True ada, False 404 (ubin laut), galat lain dilempar supaya diulang."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60):
            return True
    except urllib.error.HTTPError as e:
        if e.code in (403, 404):  # S3 publik menjawab 403/404 untuk kunci yang tidak ada
            return False
        raise


def ambil_ubin(nama, geom, kunci):
    jalur = os.path.join(CACHE, "wc", f"{nama}.json")
    if os.path.exists(jalur):
        return "cache"
    url = WC_URL.format(nama)
    if not mundur(lambda: ada_ubin(url), nama):
        hasil = {"ubin": nama, "ada": False}
    else:
        t = time.time()
        with rasterio.open("/vsicurl/" + url, overview_level=WC_OVR) as d:
            bentuk, tf0 = d.shape, d.transform
        hit, titik = {}, {}
        for r0 in range(0, bentuk[0], PITA):  # pita baris supaya memori per utas kecil
            win = Window(0, r0, bentuk[1], min(PITA, bentuk[0] - r0))

            def baca():
                with rasterio.open("/vsicurl/" + url, overview_level=WC_OVR) as d:
                    return d.read(1, window=win), d.window_transform(win)
            arr, tf = mundur(baca, f"{nama}@{r0}")
            h, ti = hitung_kelas(arr, tf, geom, kunci)
            del arr
            for k, hk in h.items():
                tk = hit.setdefault(k, {})
                for c, m in hk.items():
                    tk[c] = tk.get(c, 0) + m
            titik.update(ti)
        hasil = {"ubin": nama, "ada": True, "bentuk": list(bentuk), "res_derajat": tf0.a, "hit": hit, "titik": titik}
        print(f"  {nama}: {len(hit)} kec, {time.time() - t:.0f} dtk", file=sys.stderr, flush=True)
    tmp = jalur + ".tmp"
    json.dump(hasil, open(tmp, "w", encoding="utf-8"), separators=(",", ":"))
    os.replace(tmp, jalur)
    return "ada" if hasil["ada"] else "laut"


def ambil_tanah():
    os.makedirs(os.path.join(CACHE, "sg"), exist_ok=True)
    for v in SG_FITUR.values():
        for d, _ in SG_LAPIS:
            jalur = os.path.join(CACHE, "sg", f"{v}_{d}.tif")
            if os.path.exists(jalur):
                continue

            def baca():
                with rasterio.open("/vsicurl/" + SG_URL.format(v=v, d=d)) as src:
                    tr = Transformer.from_crs(CRS.from_epsg(4326), CRS.from_wkt(src.crs.to_wkt()), always_xy=True)
                    lon = np.linspace(KOTAK_ID[0], KOTAK_ID[2], 200)
                    lat = np.linspace(KOTAK_ID[1], KOTAK_ID[3], 200)
                    X, Y = tr.transform(*np.meshgrid(lon, lat))
                    win = src.window(X.min(), Y.min(), X.max(), Y.max()).round_offsets().round_lengths()
                    a = src.read(1, window=win)
                    return a, src.window_transform(win), src.crs, src.nodata
            t = time.time()
            a, tf, crs, nd = mundur(baca, f"{v}_{d}")
            prof = {"driver": "GTiff", "dtype": "int16", "width": a.shape[1], "height": a.shape[0], "count": 1,
                    "crs": crs, "transform": tf, "nodata": nd, "compress": "deflate", "tiled": True}
            with rasterio.open(jalur + ".tmp.tif", "w", **prof) as o:
                o.write(a, 1)
            os.replace(jalur + ".tmp.tif", jalur)
            print(f"  SoilGrids {v} {d}: {a.shape}, {time.time() - t:.0f} dtk", file=sys.stderr, flush=True)


def main_ambil():
    os.makedirs(os.path.join(CACHE, "wc"), exist_ok=True)
    mulai = time.time()
    ambil_tanah()
    geom = poligon()
    kunci = sorted(geom)
    ubin = daftar_ubin(geom)
    print(f"{len(geom)} kecamatan, {len(ubin)} ubin WorldCover", file=sys.stderr, flush=True)
    with ThreadPoolExecutor(PARALEL) as ex:
        hasil = list(ex.map(lambda n: (n, ambil_ubin(n, geom, kunci)), sorted(ubin)))
    gagal = [n for n, h in hasil if h not in ("cache", "ada", "laut")]
    print(f"ambil selesai {time.time() - mulai:.0f} dtk; laut/tidak ada: {sum(h == 'laut' for _, h in hasil)}; gagal {gagal}",
          file=sys.stderr)


# ---------- susun ----------

def ringkas(vs):
    vs = sorted(v for v in vs if v is not None)
    if not vs:
        return None
    return {"n": len(vs), "min": vs[0], "median": vs[len(vs) // 2], "maks": vs[-1]}


def main_susun():
    geom = poligon()
    kunci = sorted(geom)
    try:
        from bahaya import poligon_kec
        acuan = set(poligon_kec())
        assert acuan == set(kunci), f"kunci beda dengan poligon_kec(): {len(acuan ^ set(kunci))}"
    except ImportError:
        pass
    ubin = daftar_ubin(geom)
    hit, titik, res, laut, belum = {}, {}, set(), [], []
    for n in sorted(ubin):
        j = os.path.join(CACHE, "wc", f"{n}.json")
        if not os.path.exists(j):
            belum.append(n)
            continue
        u = json.load(open(j, encoding="utf-8"))
        if not u["ada"]:
            laut.append(n)
            continue
        res.add(u["res_derajat"])
        for k, h in u["hit"].items():
            t = hit.setdefault(k, {})
            for c, m in h.items():
                t[c] = t.get(c, 0) + m
        titik.update(u["titik"])
    if belum:
        print(f"PERINGATAN: {len(belum)} ubin belum diambil: {belum}", file=sys.stderr)
    data, pakai_titik = {}, 0
    for k in kunci:
        h = hit.get(k, {})
        if not sum(h.values()) and k in titik:
            pakai_titik += 1
        data[k] = porsi(h, titik.get(k))

    tanah_ok = True
    for f, v in SG_FITUR.items():
        lapis = []
        for d, tebal in SG_LAPIS:
            jalur = os.path.join(CACHE, "sg", f"{v}_{d}.tif")
            if not os.path.exists(jalur):
                tanah_ok = False
                break
            with rasterio.open(jalur) as src:
                arr, tf = src.read(1), src.transform
                tr = Transformer.from_crs(CRS.from_epsg(4326), CRS.from_wkt(src.crs.to_wkt()), always_xy=True)
            gp = {k: shapely.transform(geom[k], lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1]))) for k in kunci}
            lapis.append((rata_zonal(arr, tf, gp, kunci), tebal))
        for k in kunci:
            data[k][f] = rata_0_30([(z[k], t) for z, t in lapis]) if len(lapis) == len(SG_LAPIS) else None
    sebaran = {f: ringkas([data[k][f] for k in kunci]) for f in list(FITUR_LAHAN) + list(SG_FITUR)}
    res_m = sorted(round(r * 111320) for r in res)
    meta = {
        "sumber": {
            "lahan": "ESA WorldCover 10 m v100 tahun 2020 (CC-BY 4.0), " + WC_URL.format("<ubin>"),
            "tanah": "SoilGrids 2.0 ISRIC agregat 1000 m (CC-BY 4.0), " + SG_URL.format(v="<clay|sand>", d="<lapis>"),
        },
        "tahun": {"lahan": 2020, "alasan": "tengah periode latih 2016-2021", "tanah": "SoilGrids 2.0 (statis, rilis 2020)"},
        "resolusi": {"lahan": f"overview faktor 4 (resampling MODE), {res_m} m di khatulistiwa",
                     "tanah": "1000 m Homolosine (Interrupted Goode)"},
        "fitur": {**{f: f"porsi luas kecamatan kelas WorldCover {list(ks)} (0..1)" for f, ks in FITUR_LAHAN.items()},
                  "tanah_lempung": "lempung (clay) rata 0-30 cm ditimbang tebal lapisan 0-5/5-15/15-30, persen",
                  "tanah_pasir": "pasir (sand) rata 0-30 cm ditimbang tebal lapisan 0-5/5-15/15-30, persen"},
        "catatan": [
            "Porsi = piksel kelas / piksel sah di dalam poligon (pusat piksel); nodata dan ubin laut tidak dihitung, bukan 0.",
            "Air (80) mencakup laut pesisir yang masuk batas poligon kecamatan.",
            "Kecamatan tanpa pusat piksel di dalamnya memakai nilai di titik berat (centroid; representative_point bila centroid di luar).",
            "SoilGrids memberi nodata untuk badan air dan sebagian area terbangun; rata hanya atas piksel sah, tanpa sah -> null.",
            "Hilang = null, bukan 0.",
        ],
        "jumlah": {"kecamatan": len(kunci), "ubin_wc": len(ubin), "ubin_laut": len(laut), "ubin_belum": belum,
                   "lahan_pakai_titik_berat": pakai_titik,
                   "lahan_null": sum(data[k]["lahan_pohon"] is None for k in kunci),
                   "tanah_null": {f: sum(data[k][f] is None for k in kunci) for f in SG_FITUR},
                   "tanah_lengkap": tanah_ok},
        "sebaran": sebaran,
        "dibuat": time.strftime("%Y-%m-%d %H:%M"),
    }
    os.makedirs(KELUAR_DIR, exist_ok=True)
    json.dump({"meta": meta, "data": data}, open(KELUAR, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(meta["jumlah"], ensure_ascii=False), file=sys.stderr)
    for f, s in sebaran.items():
        print(f"  {f}: {s}", file=sys.stderr)
    print(f"-> {KELUAR}", file=sys.stderr)


# ---------- swauji ----------

def uji():
    # 1. raster mainan 100x100, 0,01 derajat/piksel, pojok kiri atas (100, 1)
    tf = Affine(0.01, 0, 100.0, 0, -0.01, 1.0)
    arr = np.zeros((100, 100), np.uint8)
    arr[:, :50] = 10           # kiri: pohon
    arr[:, 50:75] = 50         # tengah kanan: bangun
    arr[:, 75:] = 40           # kanan: tani
    arr[:50, 90:] = 0          # nodata di pojok kanan atas
    geom = {
        "A": MultiPolygon([box(100.0, 0.0, 101.0, 1.0)]),          # seluruh raster
        "B": MultiPolygon([box(100.40, 0.20, 100.60, 0.40)]),      # 20 kolom: 10 pohon + 10 bangun
        "C": MultiPolygon([box(100.90, 0.50, 101.0, 1.0)]),        # seluruhnya nodata
        "D": MultiPolygon([box(100.301, 0.301, 100.304, 0.304)]),  # lebih kecil dari satu piksel -> titik berat
        "E": MultiPolygon([box(105, 5, 106, 6)]),                  # di luar raster
    }
    hit, titik = hitung_kelas(arr, tf, {k: geom[k] for k in "BCDE"}, list("BCDE"))
    hA, _ = hitung_kelas(arr, tf, {"A": geom["A"]}, ["A"])
    pA = porsi(hA["A"])
    sah = 10000 - 500
    assert sum(hA["A"].values()) == sah, hA
    assert abs(pA["lahan_pohon"] - 5000 / sah) < 1e-4 and abs(pA["lahan_bangun"] - 2500 / sah) < 1e-4, pA
    assert abs(pA["lahan_tani"] - 2000 / sah) < 1e-4, pA
    assert pA["lahan_air"] == 0 and abs(pA["tutup_kedap"] - pA["lahan_bangun"]) < 1e-9
    pB = porsi(hit["B"])
    assert pB["lahan_pohon"] == 0.5 and pB["lahan_bangun"] == 0.5 and pB["tutup_kedap"] == 0.5, pB
    pC = porsi(hit.get("C", {}), titik.get("C"))
    assert all(v is None for v in pC.values()), ("nodata harus null, bukan 0", pC)
    assert "D" not in hit and titik.get("D") == 10, (hit.get("D"), titik)
    pD = porsi({}, titik["D"])
    assert pD["lahan_pohon"] == 1.0 and pD["lahan_bangun"] == 0.0
    pE = porsi(hit.get("E", {}), titik.get("E"))
    assert all(v is None for v in pE.values())
    # gabungan dua ubin: kecamatan terbelah dijumlah piksel, bukan rata porsi
    gab = {}
    for h in ({"10": 30}, {"50": 10}):
        for c, m in h.items():
            gab[c] = gab.get(c, 0) + m
    assert porsi(gab)["lahan_pohon"] == 0.75
    # semua kelas WorldCover yang ada masuk tepat satu fitur selain tutup_kedap (kecuali 70, 100)
    satu = [c for f, ks in FITUR_LAHAN.items() if f != "tutup_kedap" for c in ks]
    assert len(satu) == len(set(satu))

    # 2. rata zonal tanah: nodata tidak dihitung, satuan g/kg -> persen
    t2 = Affine(1000, 0, 0, 0, -1000, 10000)
    a2 = np.full((10, 10), 300, np.int16)
    a2[:, 5:] = 100
    a2[0:5, 0:5] = SG_NODATA
    g2 = {"P": box(0, 0, 10000, 10000), "Q": box(0, 5000, 5000, 10000), "R": box(2100, 2100, 2200, 2200)}
    z = rata_zonal(a2, t2, g2, list(g2))
    assert abs(z["P"] - (25 * 300 + 50 * 100) / 75) < 1e-9, z
    assert z["Q"] is None, ("semua nodata harus null", z)
    assert z["R"] == 300.0, z
    assert rata_0_30([(300, 5), (300, 10), (300, 15)]) == 30.0
    assert rata_0_30([(100, 5), (400, 10), (100, 15)]) == round((500 + 4000 + 1500) / 30 / 10, 2)
    assert rata_0_30([(100, 5), (None, 10), (100, 15)]) is None

    # 3. Homolosine: bolak-balik titik Indonesia, dan sisi selatan/utara tidak terputus
    igh = CRS.from_proj4("+proj=igh +datum=WGS84 +units=m +no_defs")
    tr = Transformer.from_crs(CRS.from_epsg(4326), igh, always_xy=True)
    for lo, la in ((106.8, -6.2), (117.0, 0.5), (140.7, -2.5), (95.3, 5.5)):
        x, y = tr.transform(lo, la)
        lo2, la2 = tr.transform(x, y, direction="INVERSE")
        assert abs(lo2 - lo) < 1e-6 and abs(la2 - la) < 1e-6, (lo, la, lo2, la2)
    xa, _ = tr.transform(110, -0.01)
    xb, _ = tr.transform(110, 0.01)
    assert abs(xa - xb) < 5000, "lobus terputus di khatulistiwa"

    # 4. nama ubin
    assert nama_ubin(0, 99) == "N00E099" and nama_ubin(-3, 105) == "S03E105" and nama_ubin(-12, 141) == "S12E141"
    g = {"x": MultiPolygon([box(98.5, -0.5, 99.5, 0.5)])}
    assert set(daftar_ubin(g)) == {"S03E096", "S03E099", "N00E096", "N00E099"}
    print("uji kw_lahan: LULUS")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    {"ambil": main_ambil, "susun": main_susun, "uji": uji}.get(mode, lambda: sys.exit(__doc__))()
