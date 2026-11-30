"""Fitur SUNGAI BESAR dan PANTAI per kecamatan (7.270; kunci "prov|kab|kec" = bahaya.poligon_kec()) untuk kerawanan.

  python kw_sungai.py ambil   unduh + ekstrak HydroRIVERS v1.0 (au, as) dan Natural Earth 10 m (coastline, land),
                              saring ke kotak Indonesia -> data/raw/banjir/kerawanan/hydrorivers/ruas_indonesia.npz
  python kw_sungai.py susun   -> data/raw/banjir/kerawanan/fitur_sungai.json
  python kw_sungai.py uji     swauji luring (garis dan poligon mainan, tanpa jaringan)

Hanya FITUR: berkas ini tidak membaca label atau kejadian banjir apa pun dan tidak menghitung hubungan fitur dengan
kejadian. Riset lokal: perlu numpy, scipy, shapely (venv riset), bukan untuk Actions.

Sumber
- HydroRIVERS v1.0 (Lehner & Grill 2013, HydroSHEDS 15 detik busur): ruas sungai dengan luas hulu >= 10 km2 atau
  debit rata-rata >= 0,1 m3/s. Atribut UPLAND_SKM (luas daerah tangkapan hulu, km2), DIS_AV_CMS (debit rata-rata
  jangka panjang hasil model WaterGAP, m3/s), ORD_STRA (orde Strahler). Indonesia terbagi: Sumatra, Jawa, Kalimantan,
  Sulawesi, Nusa Tenggara, Maluku, Papua di wilayah "au" (Australasia); wilayah "as" hanya menyumbang ruas tetangga
  (Semenanjung Malaysia, Indochina) di kotak potong. Keduanya dibaca, jadi tidak ada yang terlewat.
- Garis pantai: batas luar gabungan 7.270 poligon kecamatan (sumber yang sama dengan kunci, jadi pulau kecil ikut),
  dikurangi batas darat (Malaysia, PNG, Timor Leste), tepi danau, dan celah antarpoligon. Penyaring: simpul batas
  dibuang bila berada di dalam daratan Natural Earth 10 m DAN > 3 km dari garis pantai Natural Earth. Natural Earth
  sendiri terlalu kasar untuk pulau kecil (banyak pulau tidak ada), jadi hanya dipakai sebagai penyaring.

Metode jarak: tiap garis dipadatkan menjadi simpul berjarak <= 300 m, simpul diindeks cKDTree di bola satuan, lalu
jarak titik dihitung TEPAT ke 16 ruas di sekitar 8 simpul terdekat dalam bidang ekuirektangular lokal berpusat di titik
(galat < 0,1% untuk jarak < 20 km); di atas 20 km dipakai busur besar ke simpul terdekat (galat <= 150 m).
Titik kisi: kisi teratur di dalam poligon, sasaran 64 titik (16..100), cadangan titik perwakilan untuk poligon mungil.
"""
import json, math, os, struct, sys, time, urllib.request, zipfile

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
DIR = os.path.join(AKAR, "data/raw/banjir/kerawanan")
DIR_HR = os.path.join(DIR, "hydrorivers")
DIR_PT = os.path.join(DIR, "pantai")
NPZ = os.path.join(DIR_HR, "ruas_indonesia.npz")
KELUAR = os.path.join(DIR, "fitur_sungai.json")
URL = {
    os.path.join(DIR_HR, "HydroRIVERS_v10_au_shp.zip"): "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_au_shp.zip",
    os.path.join(DIR_HR, "HydroRIVERS_v10_as_shp.zip"): "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_as_shp.zip",
    os.path.join(DIR_PT, "ne_10m_coastline.zip"): "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip",
    os.path.join(DIR_PT, "ne_10m_land.zip"): "https://naciscdn.org/naturalearth/10m/physical/ne_10m_land.zip",
}
KOTAK = (93.5, -12.0, 142.0, 7.5)       # lon0, lat0, lon1, lat1: Indonesia + tetangga untuk kecamatan perbatasan
R = 6371008.8
PADAT_M = 300.0
AMBANG_KM2 = (100, 1000)
DEKAT_M = 2000.0                         # hulu/debit: ruas yang melintasi atau < 2 km dari poligon
PESISIR_M = 1000.0
SARING_PANTAI_M = 3000.0
KISI_SASARAN, KISI_MIN, KISI_MAKS = 64, 16, 100


# ---------------- pembaca shapefile/dbf minimal (polyline 3, polygon 5) ----------------
def baca_shp(path, kotak=None):
    """-> (indeks rekaman terpilih, daftar bagian [np.array (n,2) lon/lat] per rekaman). Saring kotak lewat bbox rekaman."""
    import numpy as np
    shx = open(path[:-4] + ".shx", "rb").read()
    n = (len(shx) - 100) // 8
    off = np.frombuffer(shx, ">i4", count=2 * n, offset=100).reshape(n, 2)[:, 0].astype(np.int64) * 2
    data = open(path, "rb").read()
    buf = np.frombuffer(data, np.uint8)
    bb = buf[(off[:, None] + 12 + np.arange(32))].copy().view("<f8").reshape(n, 4)  # xmin ymin xmax ymax
    pilih = np.arange(n)
    if kotak:
        x0, y0, x1, y1 = kotak
        pilih = np.nonzero((bb[:, 2] >= x0) & (bb[:, 0] <= x1) & (bb[:, 3] >= y0) & (bb[:, 1] <= y1))[0]
    out = []
    for i in pilih:
        o = int(off[i]) + 8
        tipe = struct.unpack_from("<i", data, o)[0]
        if tipe == 0:
            out.append([]); continue
        npart, npt = struct.unpack_from("<2i", data, o + 36)
        parts = list(struct.unpack_from(f"<{npart}i", data, o + 44)) + [npt]
        pts = np.frombuffer(data, "<f8", count=2 * npt, offset=o + 44 + 4 * npart).reshape(npt, 2)
        out.append([pts[parts[j]:parts[j + 1]].copy() for j in range(npart)])
    return pilih, out


def baca_dbf(path, kolom, baris=None):
    import numpy as np
    d = open(path, "rb").read()
    nrec, hl, rl = struct.unpack_from("<IHH", d, 4)
    bidang, pos, o = {}, 1, 32
    while d[o] != 0x0D:
        nama = d[o:o + 11].split(b"\0")[0].decode()
        pj = d[o + 16]
        bidang[nama] = (pos, pj); pos += pj; o += 32
    rek = np.frombuffer(d, np.uint8, count=nrec * rl, offset=hl).reshape(nrec, rl)
    if baris is not None:
        rek = rek[baris]
    out = {}
    for k in kolom:
        p, pj = bidang[k]
        s = rek[:, p:p + pj].copy().view(f"S{pj}").ravel()
        out[k] = np.array([float(x.strip() or "nan") for x in s])
    return out


# ---------------- ambil ----------------
def _unduh(path, url):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    print(f"unduh {url}", file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "kw-sungai/1.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(path + ".part", "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(path + ".part", path)


def _ekstrak(z, tujuan):
    with zipfile.ZipFile(z) as zf:
        for m in zf.namelist():
            p = os.path.normpath(os.path.join(tujuan, m))
            if not p.startswith(os.path.normpath(tujuan)):   # zip slip
                raise RuntimeError(f"jalur zip mencurigakan: {m}")
        zf.extractall(tujuan)


def ambil():
    import numpy as np
    for p, u in URL.items():
        _unduh(p, u)
    for r in ("au", "as"):
        if not os.path.exists(os.path.join(DIR_HR, r, f"HydroRIVERS_v10_{r}_shp", f"HydroRIVERS_v10_{r}.shp")):
            _ekstrak(os.path.join(DIR_HR, f"HydroRIVERS_v10_{r}_shp.zip"), os.path.join(DIR_HR, r))
    for nm, sub in (("ne_10m_coastline", "coastline"), ("ne_10m_land", "land")):
        if not os.path.exists(os.path.join(DIR_PT, sub, nm + ".shp")):
            _ekstrak(os.path.join(DIR_PT, nm + ".zip"), os.path.join(DIR_PT, sub))
    koord, awal, atr, asal = [], [0], {k: [] for k in ("UPLAND_SKM", "DIS_AV_CMS", "ORD_STRA", "HYRIV_ID")}, []
    for r in ("au", "as"):
        shp = os.path.join(DIR_HR, r, f"HydroRIVERS_v10_{r}_shp", f"HydroRIVERS_v10_{r}.shp")
        t = time.time()
        idx, geo = baca_shp(shp, KOTAK)
        a = baca_dbf(shp[:-4] + ".dbf", list(atr), idx)
        for g in geo:
            p = np.vstack(g) if g else np.zeros((0, 2))
            koord.append(p); awal.append(awal[-1] + len(p))
        for k in atr:
            atr[k].append(a[k])
        asal.append(np.full(len(idx), 0 if r == "au" else 1, np.int8))
        print(f"  {r}: {len(idx)} ruas di kotak ({time.time() - t:.0f} dtk)", file=sys.stderr)
    np.savez_compressed(NPZ, koord=np.vstack(koord), awal=np.array(awal, np.int64), asal=np.concatenate(asal),
                        **{k: np.concatenate(v) for k, v in atr.items()})
    print(f"-> {NPZ}", file=sys.stderr)


# ---------------- geometri jarak ----------------
def _xyz(lon, lat):
    import numpy as np
    lo, la = np.radians(lon), np.radians(lat)
    c = np.cos(la)
    return np.column_stack([c * np.cos(lo), c * np.sin(lo), np.sin(la)]) * R


class Garis:
    """Kumpulan garis lon/lat -> jarak titik ke garis terdekat (meter)."""

    def __init__(self, garis, padat_m=PADAT_M):
        import numpy as np
        from scipy.spatial import cKDTree
        garis = [np.asarray(g, float) for g in garis if len(g) >= 1]
        if not garis:
            raise ValueError("Garis kosong")
        P = np.vstack(garis)
        lid = np.repeat(np.arange(len(garis)), [len(g) for g in garis])
        nxt = np.zeros(len(P), bool); nxt[:-1] = lid[:-1] == lid[1:]
        s = np.nonzero(nxt)[0]
        a, b = P[s], P[s + 1]
        la = np.radians((a[:, 1] + b[:, 1]) / 2)
        L = R * np.radians(np.hypot((b[:, 0] - a[:, 0]) * np.cos(la), b[:, 1] - a[:, 1]))
        m = np.maximum(1, np.ceil(L / padat_m).astype(np.int64))
        akhir = np.ones(len(s), bool); akhir[:-1] = s[1:] != s[:-1] + 1  # ruas terakhir sebuah rangkaian
        mx = m + akhir
        rep = np.repeat(np.arange(len(s)), mx)
        j = np.arange(mx.sum()) - np.repeat(np.cumsum(mx) - mx, mx)
        t = j / m[rep]
        V = a[rep] + t[:, None] * (b[rep] - a[rep])
        vl = lid[s][rep]
        # simpul tunggal (garis 1 titik) tetap ikut sebagai titik
        tunggal = np.nonzero(~nxt & ~np.r_[False, nxt[:-1]])[0]
        if len(tunggal):
            V = np.vstack([V, P[tunggal]]); vl = np.r_[vl, lid[tunggal] + 10**9 + np.arange(len(tunggal))]
        # rangkaian baru tiap kali ruas tidak bersambung (t=1 lalu t=0 dari ruas berikut adalah titik sama: aman)
        self.V, self.lid = V, vl
        self.tree = cKDTree(_xyz(V[:, 0], V[:, 1]))

    def jarak(self, lon, lat, k=8, potong=200_000):
        import numpy as np
        lon = np.atleast_1d(np.asarray(lon, float)); lat = np.atleast_1d(np.asarray(lat, float))
        out = np.empty(len(lon))
        k = min(k, len(self.V))
        for i0 in range(0, len(lon), potong):
            lo, la = lon[i0:i0 + potong], lat[i0:i0 + potong]
            dc, ii = self.tree.query(_xyz(lo, la), k=k)
            if k == 1:
                dc, ii = dc[:, None], ii[:, None]
            busur = 2 * R * np.arcsin(np.clip(dc[:, 0] / (2 * R), 0, 1))
            n = len(self.V)
            sk = np.radians(1.0) * R
            cx = np.cos(np.radians(la))[:, None]
            best = np.full(len(lo), np.inf)
            for d0, d1 in ((0, 1), (-1, 0)):
                i1 = np.clip(ii + d0, 0, n - 1); i2 = np.clip(ii + d1, 0, n - 1)
                ok = (self.lid[i1] == self.lid[i2])
                ax = (self.V[i1, 0] - lo[:, None]) * cx * sk; ay = (self.V[i1, 1] - la[:, None]) * sk
                bx = (self.V[i2, 0] - lo[:, None]) * cx * sk; by = (self.V[i2, 1] - la[:, None]) * sk
                ex, ey = bx - ax, by - ay
                ll = ex * ex + ey * ey
                tt = np.where(ll > 0, np.clip(-(ax * ex + ay * ey) / np.where(ll > 0, ll, 1), 0, 1), 0)
                d = np.hypot(ax + tt * ex, ay + tt * ey)
                d = np.where(ok, d, np.hypot(ax, ay))
                best = np.minimum(best, d.min(axis=1))
            out[i0:i0 + potong] = np.where(busur > 20_000, busur, best)
        return out


def kisi(geom, sasaran=KISI_SASARAN):
    """Titik kisi teratur di dalam poligon (lon, lat), 16..100 titik; cadangan titik perwakilan."""
    import numpy as np
    import shapely
    x0, y0, x1, y1 = geom.bounds
    luas = max(geom.area, 1e-12)
    st = math.sqrt(luas / sasaran)
    for _ in range(8):
        xs = np.arange(x0 + st / 2, x1, st); ys = np.arange(y0 + st / 2, y1, st)
        if len(xs) == 0: xs = np.array([(x0 + x1) / 2])
        if len(ys) == 0: ys = np.array([(y0 + y1) / 2])
        X, Y = np.meshgrid(xs, ys)
        X, Y = X.ravel(), Y.ravel()
        m = shapely.contains_xy(geom, X, Y)
        if m.sum() > KISI_MAKS:
            st *= math.sqrt(m.sum() / sasaran); continue
        if m.sum() >= KISI_MIN:
            return np.column_stack([X[m], Y[m]])
        st /= 2
    p = geom.representative_point()
    pts = np.column_stack([X[m], Y[m]]) if m.any() else np.zeros((0, 2))
    if len(pts) >= KISI_MAKS:
        return pts[::math.ceil(len(pts) / (KISI_MAKS - 1))]
    return np.vstack([pts, [[p.x, p.y]]])


def _lokal(lon0, lat0):
    """Fungsi transformasi shapely: lon/lat -> meter ekuirektangular berpusat (lon0, lat0)."""
    import numpy as np
    kx, ky = math.radians(1) * R * math.cos(math.radians(lat0)), math.radians(1) * R

    def f(c):
        return np.column_stack([(c[:, 0] - lon0) * kx, (c[:, 1] - lat0) * ky])
    return f


def titik_batas(geom, padat_m=PADAT_M):
    """Simpul batas poligon (semua cincin) dipadatkan <= padat_m -> array (n,2) lon/lat."""
    import numpy as np
    import shapely
    cincin = []
    for p in getattr(geom, "geoms", [geom]):
        cincin.append(np.asarray(p.exterior.coords)); cincin += [np.asarray(r.coords) for r in p.interiors]
    out = []
    for c in cincin:
        a, b = c[:-1], c[1:]
        la = np.radians((a[:, 1] + b[:, 1]) / 2)
        L = R * np.radians(np.hypot((b[:, 0] - a[:, 0]) * np.cos(la), b[:, 1] - a[:, 1]))
        m = np.maximum(1, np.ceil(L / padat_m).astype(int))
        rep = np.repeat(np.arange(len(a)), m)
        t = (np.arange(m.sum()) - np.repeat(np.cumsum(m) - m, m)) / m[rep]
        out.append(a[rep] + t[:, None] * (b[rep] - a[rep]))
    return np.vstack(out) if out else np.zeros((0, 2))


# ---------------- fitur ----------------
def fitur(kec, ruas, pantai):
    """kec: {kunci: shapely (Multi)Polygon lon/lat}; ruas: {"garis": [np(n,2)], "upland": np, "dis": np};
    pantai: Garis atau None. -> {kunci: {fitur: nilai|None}}."""
    import numpy as np
    import shapely
    from shapely.geometry import LineString
    up, dis = np.asarray(ruas["upland"], float), np.asarray(ruas["dis"], float)
    garis = ruas["garis"]
    kunci = list(kec)
    titik = {k: kisi(kec[k]) if not kec[k].is_empty else np.zeros((0, 2)) for k in kunci}
    semua = np.vstack([titik[k] for k in kunci if len(titik[k])])
    potong = np.cumsum([0] + [len(titik[k]) for k in kunci])
    out = {k: {"n_titik": int(len(titik[k]))} for k in kunci}

    def median_per_kec(d, nama):
        for i, k in enumerate(kunci):
            s = d[potong[i]:potong[i + 1]]
            out[k][nama] = int(round(float(np.median(s)))) if len(s) else None

    for amb in AMBANG_KM2:
        pilih = [garis[i] for i in np.nonzero(up >= amb)[0] if len(garis[i]) >= 2]
        if not pilih:
            for k in kunci: out[k][f"jarak_sungai{amb}_p50"] = None
            continue
        median_per_kec(Garis(pilih).jarak(semua[:, 0], semua[:, 1]), f"jarak_sungai{amb}_p50")

    # ruas yang melintasi / dekat: pohon STR di derajat, saring tepat dalam meter lokal
    sah = [i for i in range(len(garis)) if len(garis[i]) >= 2]
    geo = np.array([LineString(garis[i]) for i in sah], dtype=object)
    sah = np.array(sah, int)
    pohon = shapely.STRtree(geo)
    for k in kunci:
        g = kec[k]
        o = out[k]
        if g.is_empty:
            o.update(hulu_maks_log=None, debit_maks_log=None, dilintasi_sungai100=None, jarak_sungai100_min=None)
            continue
        lat0 = (g.bounds[1] + g.bounds[3]) / 2
        tol = DEKAT_M / (math.radians(1) * R * math.cos(math.radians(abs(lat0) + 1))) * 1.05
        cal = pohon.query(g, predicate="dwithin", distance=tol)
        f = _lokal((g.bounds[0] + g.bounds[2]) / 2, lat0)
        gl = shapely.transform(g, f)
        dekat, lintas100 = [], False
        if len(cal):
            dv = shapely.distance(gl, shapely.transform(geo[cal], f))
            dekat = list(sah[cal][dv < DEKAT_M])
            lintas100 = bool(((dv == 0) & (up[sah[cal]] >= AMBANG_KM2[0])).any())
        u = [up[i] for i in dekat if up[i] > 0]
        q = [dis[i] for i in dekat if dis[i] > 0]
        o["hulu_maks_log"] = round(math.log10(max(u)), 3) if u else None
        o["debit_maks_log"] = round(math.log10(max(q)), 3) if q else None
        o["dilintasi_sungai100"] = 1 if lintas100 else 0
        o["jarak_sungai100_min"] = 0 if lintas100 else None  # bukan dilintasi: diisi di bawah (batas + kisi)
    # jarak minimum poligon ke sungai >=100 (batas dipadatkan + kisi), 0 bila dilintasi
    pilih100 = [garis[i] for i in np.nonzero(up >= AMBANG_KM2[0])[0] if len(garis[i]) >= 2]
    if pilih100:
        G100 = Garis(pilih100)
        for i, k in enumerate(kunci):
            if out[k].get("jarak_sungai100_min") is None and not kec[k].is_empty:
                tb = np.vstack([titik_batas(kec[k]), titik[k]])
                out[k]["jarak_sungai100_min"] = int(round(float(G100.jarak(tb[:, 0], tb[:, 1]).min())))

    # pantai
    if pantai is None:
        for k in kunci: out[k].update(jarak_pantai_p50=None, jarak_pantai_batas=None, pesisir=None)
        return out
    median_per_kec(pantai.jarak(semua[:, 0], semua[:, 1]), "jarak_pantai_p50")
    for k in kunci:
        if kec[k].is_empty:
            out[k].update(jarak_pantai_batas=None, pesisir=None); continue
        tb = titik_batas(kec[k])
        d = float(pantai.jarak(tb[:, 0], tb[:, 1]).min())
        out[k]["jarak_pantai_batas"] = int(round(d))
        out[k]["pesisir"] = 1 if d <= PESISIR_M else 0
    return out


# ---------------- data nyata ----------------
def baca_kec():
    """-> {kunci: shapely geom}; kunci diambil dari bahaya.poligon_kec() dan dicek sama persis."""
    import shapely
    from shapely.geometry import shape
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from bahaya import poligon_kec
    from wilayah import PROVINSI
    kunci = set(poligon_kec())
    bagian = {}
    for kode in PROVINSI:
        for f in json.load(open(os.path.join(AKAR, "public/geo/kecamatan", f"{kode}.json"), encoding="utf-8"))["features"]:
            k = f"{kode}|{f['properties']['kab']}|{f['properties']['kec']}"
            g = shape(f["geometry"])
            if not g.is_valid:
                g = shapely.make_valid(g)
                g = shapely.union_all([p for p in getattr(g, "geoms", [g]) if p.geom_type in ("Polygon", "MultiPolygon")])
            bagian.setdefault(k, []).append(g)
    kec = {k: (v[0] if len(v) == 1 else shapely.union_all(v)) for k, v in bagian.items()}
    if set(kec) != kunci:
        raise RuntimeError(f"kunci beda dengan poligon_kec: {len(set(kec) ^ kunci)}")
    return kec


def garis_pantai(kec):
    """Garis pantai dari batas luar gabungan kecamatan, disaring batas darat/danau/celah lewat Natural Earth."""
    import numpy as np
    import shapely
    t = time.time()
    gab = shapely.union_all([shapely.buffer(g, 0.0005) for g in kec.values()])  # ~55 m menutup celah antarpoligon
    print(f"  gabungan kecamatan {time.time() - t:.0f} dtk", file=sys.stderr)
    cincin = []
    for p in getattr(gab, "geoms", [gab]):
        cincin.append(np.asarray(p.exterior.coords)); cincin += [np.asarray(r.coords) for r in p.interiors]
    # padatkan tiap cincin lalu tandai simpul yang dibuang
    _, ne_gar = baca_shp(os.path.join(DIR_PT, "coastline", "ne_10m_coastline.shp"), KOTAK)
    NE = Garis([q for g in ne_gar for q in g if len(q) >= 2])
    _, ne_dar = baca_shp(os.path.join(DIR_PT, "land", "ne_10m_land.shp"), KOTAK)
    from shapely.geometry import Polygon
    darat = []
    for g in ne_dar:   # rekaman poligon: cincin luar searah jarum jam, lubang berlawanan; paritas cukup di sini
        for q in g:
            if len(q) >= 4:
                darat.append(Polygon(q))
    darat = shapely.union_all([d for d in darat if d.is_valid] + [shapely.make_valid(d) for d in darat if not d.is_valid])
    darat = shapely.intersection(darat, shapely.box(*KOTAK))
    shapely.prepare(darat)
    potongan, dibuang, total = [], 0, 0
    for c in cincin:
        v = titik_batas(shapely.Polygon(c)) if len(c) >= 4 else c
        buang = shapely.contains_xy(darat, v[:, 0], v[:, 1]) & (NE.jarak(v[:, 0], v[:, 1]) > SARING_PANTAI_M)
        total += len(v); dibuang += int(buang.sum())
        jaga = ~buang
        # pecah menjadi rangkaian bersambung
        if jaga.all():
            potongan.append(np.vstack([v, v[:1]])); continue
        idx = np.nonzero(jaga)[0]
        if not len(idx):
            continue
        putus = np.nonzero(np.diff(idx) > 1)[0]
        for s in np.split(idx, putus + 1):
            potongan.append(v[s])
    print(f"  simpul pantai {total - dibuang} dari {total} (dibuang {dibuang} batas darat/danau/celah)", file=sys.stderr)
    return Garis(potongan), {"simpul_batas": total, "simpul_dibuang": dibuang}


def susun():
    import numpy as np
    t0 = time.time()
    if not os.path.exists(NPZ):
        raise SystemExit(f"{NPZ} belum ada: jalankan `ambil` dulu")
    z = np.load(NPZ)
    aw = z["awal"]
    K = z["koord"]
    garis = [K[aw[i]:aw[i + 1]] for i in range(len(aw) - 1)]
    ruas = {"garis": garis, "upland": z["UPLAND_SKM"], "dis": z["DIS_AV_CMS"]}
    print(f"{len(garis)} ruas (au {int((z['asal'] == 0).sum())}, as {int((z['asal'] == 1).sum())})", file=sys.stderr)
    kec = baca_kec()
    print(f"{len(kec)} kecamatan", file=sys.stderr)
    pantai, info_pt = garis_pantai(kec)
    data = fitur(kec, ruas, pantai)
    nama = ["jarak_sungai100_p50", "jarak_sungai1000_p50", "jarak_sungai100_min", "hulu_maks_log", "debit_maks_log",
            "dilintasi_sungai100", "jarak_pantai_p50", "jarak_pantai_batas", "pesisir", "n_titik"]
    data = {k: {n: data[k].get(n) for n in nama} for k in sorted(data)}
    lengkap = {n: sum(v[n] is not None for v in data.values()) for n in nama}
    meta = {
        "dibuat": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "sumber": {
            "sungai": "HydroRIVERS v1.0 (HydroSHEDS, Lehner & Grill 2013), wilayah au + as dipotong kotak "
                      f"{list(KOTAK)}; {len(garis)} ruas (au {int((z['asal'] == 0).sum())}, as {int((z['asal'] == 1).sum())})",
            "pantai": "batas luar gabungan poligon kecamatan public/geo/kecamatan (buffer 0,0005 derajat ~55 m menutup celah), "
                      "simpul dibuang bila di dalam daratan Natural Earth 10 m v5 dan > 3 km dari garis pantai Natural Earth 10 m",
            "poligon": "public/geo/kecamatan/*.json, kunci = scripts/banjir/bahaya.py poligon_kec()",
        },
        "ambang": {"upland_km2": list(AMBANG_KM2), "dekat_m": DEKAT_M, "pesisir_m": PESISIR_M,
                   "saring_pantai_m": SARING_PANTAI_M, "padat_m": PADAT_M},
        "metode": {
            "kisi": f"kisi teratur di dalam poligon, sasaran {KISI_SASARAN} titik ({KISI_MIN}..{KISI_MAKS}); "
                    "poligon mungil ditambah titik perwakilan",
            "jarak": "garis dipadatkan <= 300 m, cKDTree bola satuan, jarak tepat ke ruas dalam bidang ekuirektangular "
                     "lokal (< 20 km), busur besar ke simpul terdekat (>= 20 km)",
            "jarak_sungai100_p50": "median jarak titik kisi ke ruas UPLAND_SKM >= 100 km2 (m)",
            "jarak_sungai1000_p50": "median jarak titik kisi ke ruas UPLAND_SKM >= 1.000 km2 (m)",
            "jarak_sungai100_min": "0 bila ruas >= 100 km2 melintasi poligon, selain itu jarak minimum batas "
                                   "(dipadatkan) dan titik kisi ke ruas >= 100 km2 (m)",
            "hulu_maks_log": "log10 UPLAND_SKM maksimum ruas (semua ruas HydroRIVERS, >= 10 km2) yang melintasi atau "
                             "< 2 km dari poligon (jarak tepat meter lokal); null bila tidak ada ruas",
            "debit_maks_log": "log10 DIS_AV_CMS maksimum (debit rata-rata model WaterGAP, m3/s) ruas idem; null bila "
                              "tidak ada ruas atau debit 0",
            "dilintasi_sungai100": "1 bila ruas UPLAND_SKM >= 100 km2 memotong poligon, 0 bila tidak",
            "jarak_pantai_p50": "median jarak titik kisi ke garis pantai (m)",
            "jarak_pantai_batas": "jarak minimum batas poligon (dipadatkan <= 300 m) ke garis pantai (m)",
            "pesisir": "1 bila jarak_pantai_batas <= 1.000 m",
            "n_titik": "jumlah titik kisi yang dipakai",
        },
        "kelengkapan": lengkap,
        "pantai_saring": info_pt,
        "catatan": [
            "Hanya fitur; tidak ada label atau kejadian banjir yang dibaca.",
            "Null berarti tidak ada ruas dalam 2 km (hulu, debit), bukan 0.",
            "Jarak ke sungai besar diukur lurus dan bisa melintasi laut atau punggung bukit (pulau tanpa sungai >= 100 km2 "
            "mendapat jarak ke pulau lain).",
            "HydroRIVERS diturunkan dari DEM 15 detik busur (~450 m): alur di dataran sangat datar, rawa, dan kota "
            "(saluran buatan) bisa bergeser ratusan meter dari sungai nyata; debit adalah keluaran model global, bukan ukur.",
            "Garis pantai mengikuti poligon kecamatan yang sudah disederhanakan; Natural Earth 10 m hanya penyaring dan "
            "tidak memuat banyak pulau kecil, sehingga batas darat di pulau kecil yang absen di NE tetap dianggap pantai "
            "(benar untuk pulau kecil). Batas darat negara dalam 3 km dari pantai NE ikut terhitung pantai.",
        ],
    }
    os.makedirs(DIR, exist_ok=True)
    with open(KELUAR, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "data": data}, f, ensure_ascii=False, separators=(",", ":"))
    for n in nama:
        v = sorted(x[n] for x in data.values() if x[n] is not None)
        if v:
            print(f"  {n:22s} n={len(v):5d} min={v[0]} med={v[len(v) // 2]} maks={v[-1]}", file=sys.stderr)
    print(f"-> {KELUAR} ({time.time() - t0:.0f} dtk)", file=sys.stderr)


# ---------------- swauji ----------------
def uji():
    import numpy as np
    from shapely.geometry import Polygon, box
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
    m_derajat = math.radians(1) * R

    def dekat(a, b, rel=0.005, absol=2.0):
        assert abs(a - b) <= max(absol, rel * abs(b)), (a, b)

    # 1. jarak titik ke garis (meter), garis khatulistiwa lon 0..1
    G = Garis([np.array([[0.0, 0.0], [1.0, 0.0]])])
    d = G.jarak([0.5, 1.01, 0.5, 0.0, 0.5], [0.01, 0.0, 0.0, -0.005, 1.0])
    dekat(d[0], 0.01 * m_derajat)               # tegak lurus 1,11 km
    dekat(d[1], 0.01 * m_derajat)               # lewat ujung: jarak ke simpul akhir
    assert d[2] < 0.5, d[2]                     # titik di garis -> 0
    dekat(d[3], 0.005 * m_derajat)
    dekat(d[4], geod.inv(0.5, 1.0, 0.5, 0.0)[2], rel=0.01)  # 111 km, cabang busur besar
    # garis miring di lintang 5: banding geodesik WGS84 ke kaki tegak lurus
    G2 = Garis([np.array([[110.0, 5.0], [110.2, 5.2]])])
    q = (110.13, 5.07)
    dd = G2.jarak([q[0]], [q[1]])[0]
    # kaki tegak lurus dicari numerik di garis (sampel rapat) dengan Geod
    ts = np.linspace(0, 1, 20001)
    ref = min(geod.inv(q[0], q[1], 110.0 + 0.2 * t, 5.0 + 0.2 * t)[2] for t in ts[::20])
    dekat(dd, ref, rel=0.01)
    # dua garis terpisah tidak tersambung: titik di celah antara ujung keduanya
    G3 = Garis([np.array([[0.0, 0.0], [1.0, 0.0]]), np.array([[2.0, 0.0], [3.0, 0.0]])])
    dekat(G3.jarak([1.5], [0.0])[0], 0.5 * m_derajat, rel=0.01)   # bukan 0 (tidak ada ruas 1..2)

    # 2. fitur poligon: A dilintasi sungai besar, B dekat sungai kecil (1,5 km), C jauh dari semua
    kec = {
        "A": box(100.0, 0.0, 100.1, 0.1),
        "B": box(100.3, 0.0, 100.4, 0.1),
        "C": box(101.0, 0.0, 101.1, 0.1),
        "D": Polygon([(100.6, 0.0), (100.7, 0.0), (100.7, 0.1), (100.6, 0.1)]),
    }
    ruas = {
        "garis": [np.array([[100.05, -0.5], [100.05, 0.5]]),          # sungai 500 km2 memotong A
                  np.array([[100.4135, 0.0], [100.4135, 0.1]]),          # sungai 30 km2, ~1,5 km di timur B
                  np.array([[100.75, -0.5], [100.75, 0.5]]),          # sungai 5.000 km2, 5,5 km timur D
                  np.array([[100.42, 0.3], [100.42, 0.4]])],          # sungai 50 km2 jauh (> 2 km) dari B
        "upland": np.array([500.0, 30.0, 5000.0, 50.0]),
        "dis": np.array([12.0, 0.8, 150.0, 0.0]),
    }
    pantai = Garis([np.array([[99.0, 0.1], [102.0, 0.1]])])  # pantai menempel sisi utara semua kotak
    o = fitur(kec, ruas, pantai)
    a, b, c, dd_ = o["A"], o["B"], o["C"], o["D"]
    assert a["dilintasi_sungai100"] == 1 and a["jarak_sungai100_min"] == 0, a
    dekat(a["hulu_maks_log"], math.log10(500), absol=1e-3)
    dekat(a["debit_maks_log"], math.log10(12), absol=1e-3)
    assert a["jarak_sungai100_p50"] < 0.026 * m_derajat, a        # median kisi ke garis tengah ~ 1/4 lebar
    assert b["dilintasi_sungai100"] == 0, b
    dekat(b["hulu_maks_log"], math.log10(30), absol=1e-3)         # 1,5 km < 2 km: masuk
    dekat(b["debit_maks_log"], math.log10(0.8), absol=1e-3)
    assert c["hulu_maks_log"] is None and c["debit_maks_log"] is None, c   # tidak ada ruas: null, bukan 0
    assert c["dilintasi_sungai100"] == 0
    dekat(c["jarak_sungai100_min"], 0.25 * m_derajat, rel=0.01)   # 101.0 - 100.75
    assert dd_["hulu_maks_log"] is None, dd_                      # 5,5 km > 2 km
    dekat(dd_["jarak_sungai100_min"], 0.05 * m_derajat, rel=0.01)
    dekat(dd_["jarak_sungai1000_p50"], 0.10 * m_derajat, rel=0.08)  # median kisi ~0,1 derajat
    assert b["jarak_sungai1000_p50"] > dd_["jarak_sungai1000_p50"]
    for k in "ABCD":
        assert o[k]["pesisir"] == 1 and o[k]["jarak_pantai_batas"] < 1, o[k]
        dekat(o[k]["jarak_pantai_p50"], 0.05 * m_derajat, rel=0.08)
    kec2 = {"E": box(100.0, 0.2, 100.1, 0.3)}  # 11 km dari pantai
    o2 = fitur(kec2, ruas, pantai)["E"]
    assert o2["pesisir"] == 0, o2
    dekat(o2["jarak_pantai_batas"], 0.1 * m_derajat, rel=0.01)
    # mutasi: ambang dilintasi peka terhadap UPLAND
    r2 = dict(ruas, upland=np.array([99.0, 30.0, 5000.0, 50.0]))
    assert fitur({"A": kec["A"]}, r2, None)["A"]["dilintasi_sungai100"] == 0
    # kisi: jumlah titik dalam batas, semua di dalam poligon
    import shapely
    for g in list(kec.values()) + [box(0, 0, 0.0005, 0.0005), Polygon([(0, 0), (1, 0), (0, 0.01)])]:
        p = kisi(g)
        assert 1 <= len(p) <= KISI_MAKS, len(p)
        assert len(p) >= KISI_MIN or g.area < 1e-5, (len(p), g.area)
    # baca dbf/shp mainan tidak diuji di sini (berkas nyata); ambil diverifikasi lewat hitungan ruas
    print("uji kw_sungai: lulus")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "uji"
    {"ambil": ambil, "susun": susun, "uji": uji}[cmd]()
