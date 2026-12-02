"""HH-01 (paket hulu-hilir): medan GLO-30 per titik cuplik Hansen -> kelas lereng dan zona ketinggian per sub-DAS.

`Medan`   : ubin Copernicus GLO-30 (1 derajat, COG) dibaca dengan scripts/banjir/genangan/tiff_mini.py lewat scripts/longsor/lereng_dem.py
            (milik `longsor`, hanya dibaca). `sampel(lat, lon)` -> (tinggi m, lereng persen), NaN bila nodata/di luar ubin/tetangga NaN.
            Lereng dihitung per titik dari jendela 3x3 piksel (Horn, lereng_dem.lereng_persen), BUKAN per ubin penuh: pilihan cadangan
            DESAIN-TEKNIS 3 (satu ubin penuh ~8 detik baca, ~100 MB; per-titik hanya menyentuh sekitar titik cuplik 111 m).
            Ubin dicari di data/raw/banjir/dem/ lalu data/raw/lereng/dem/ (keduanya gitignored). Tanpa unduh kecuali unduh=True (izin pemilik).
`penanda_medan(medan, subdas)` -> fungsi untuk bukti_das.hitung_hansen(penanda=): kunci "<id sub-DAS>|<bin lereng>|<zona>".
`ringkas(kelas)` -> tabel T-lereng, T-zona, cakupan_dem, kepekaan batas lereng (ALGORITMA 2).
Mode lokal:  python3 scripts/banjir/hulu_hilir_dem.py lereng "32|Bandung" [--unduh]    -> data/raw/banjir/hulu_hilir/bukti_<slug>.json
             python3 scripts/banjir/hulu_hilir_dem.py uji

Batas kelas (ALGORITMA 2; 40 persen = 21,8 derajat, dasar peraturan dicari di HH-03, jadi tetap HIPOTESIS sampai Q3):
  lereng: "<25" bila < 25; "25-40" bila 25..40 (40 termasuk); ">40" bila > 40; "tak" bila NaN.
  zona  : "hulu" bila z > 500; "tengah" 50..500; "hilir" < 50; "tak" bila NaN.
Bin halus untuk kepekaan (batas 30, 45, 60 sebagai pengganti 40; selalu disimpan, hanya masuk Metode): a <25, b 25..30, c >30..40, d >40..45, e >45..60, f >60, x NaN."""
import array, collections, importlib.util, math, os, sys, time, urllib.request

AWAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AWAL)
from umum import MENTAH, simpan  # noqa: E402
from wilayah import AKAR  # noqa: E402

NAN = float("nan")
DIR_DEM = [os.path.join(MENTAH, "dem"), os.path.join(AKAR, "data/raw/lereng/dem")]
KELUAR = os.path.join(MENTAH, "hulu_hilir")
GLO = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{n}_00_{b}_00_DEM/Copernicus_DSM_COG_10_{n}_00_{b}_00_DEM.tif"
BIN_KE_KELAS = {"a": "<25", "b": "25-40", "c": "25-40", "d": ">40", "e": ">40", "f": ">40", "x": "tak"}
KELAS = ("<25", "25-40", ">40", "tak")
ZONA = ("hulu", "tengah", "hilir", "tak")
KEPEKAAN = {30: "bcdef", 40: "def", 45: "ef", 60: "f"}   # batas lereng -> bin yang "di atas" batas
MAKS_UBIN_MEMORI = 3
TAHUN_AKHIR = 2025   # v1.13


def _lereng_dem():
    s = importlib.util.spec_from_file_location("lereng_dem_hh", os.path.join(AWAL, "../longsor/lereng_dem.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


LD = _lereng_dem()


def bin_lereng(l):
    if l != l:
        return "x"
    return "a" if l < 25 else "b" if l <= 30 else "c" if l <= 40 else "d" if l <= 45 else "e" if l <= 60 else "f"


def zona(z):
    if z != z:
        return "tak"
    return "hulu" if z > 500 else "hilir" if z < 50 else "tengah"


def nama_ubin(lat, lon):
    la, lo = math.floor(lat), math.floor(lon)
    return f"Copernicus_DSM_COG_10_{'N' if la >= 0 else 'S'}{abs(la):02d}_00_{'E' if lo >= 0 else 'W'}{abs(lo):03d}_00_DEM.tif"


class Ubin30:
    """satu ubin GLO-30 dalam memori: baris (array float32, NaN = nodata) dan georeferensi"""

    def __init__(self, jalur=None, baris=None, lon0=None, lat0=None, dlon=None, dlat=None):
        if jalur:
            t, lon0, lat0, dlon, dlat = LD.buka(jalur)
            baris = LD.jendela(t, 0, t.tinggi, 0, t.lebar)
        self.z, self.lon0, self.lat0, self.dlon, self.dlat = baris, lon0, lat0, dlon, dlat
        self.h, self.w = len(baris), len(baris[0])


class Medan:
    def __init__(self, dirs=None, unduh=False, jeda=2.0):
        self.dirs, self.unduh, self.jeda = DIR_DEM if dirs is None else dirs, unduh, jeda
        self.cache = collections.OrderedDict()   # nama -> Ubin30 atau None (tidak ada)
        self.hilang = set()                      # ubin yang dibutuhkan tetapi tak ada
        self.dipakai = {}                        # nama -> ukuran byte berkas (untuk laporan)

    def pasang(self, nama, ubin):
        """untuk uji: pasang Ubin30 sintetis"""
        self.cache[nama] = ubin

    def _cari(self, nama):
        for d in self.dirs:
            p = os.path.join(d, nama)
            if os.path.exists(p):
                return p
        if self.unduh:
            p = os.path.join(self.dirs[0], nama)
            os.makedirs(self.dirs[0], exist_ok=True)
            b = nama.split("_")
            url = GLO.format(n=b[4], b=b[6])
            print(f"  unduh {nama} (izin pemilik, satu berkas)", file=sys.stderr)
            req = urllib.request.Request(url, headers={"User-Agent": "poskobanjir/1.0 (+github.com/pangantara/poskokarhutla)"})
            with urllib.request.urlopen(req, timeout=300) as r, open(p + ".tmp", "wb") as f:
                while True:
                    c = r.read(1 << 20)
                    if not c:
                        break
                    f.write(c)
            os.replace(p + ".tmp", p)
            time.sleep(self.jeda)
            return p
        return None

    def _ubin(self, lat, lon):
        nama = nama_ubin(lat, lon)
        if nama in self.cache:
            self.cache.move_to_end(nama)
            return self.cache[nama]
        p = self._cari(nama)
        if p is None:
            self.hilang.add(nama)
            self.cache[nama] = None
            return None
        self.dipakai[nama] = os.path.getsize(p)
        u = Ubin30(p)
        self.cache[nama] = u
        sah = [k for k, v in self.cache.items() if v is not None]
        while len(sah) > MAKS_UBIN_MEMORI:   # lepas yang tertua dari memori (dibaca ulang bila perlu); entri None (tak ada) tetap
            self.cache.pop(sah.pop(0))
        return u

    def tinggi(self, lat, lon):
        u = self._ubin(lat, lon)
        if u is None:
            return NAN
        r, c = int((u.lat0 - lat) / u.dlat), int((lon - u.lon0) / u.dlon)
        return u.z[r][c] if 0 <= r < u.h and 0 <= c < u.w else NAN

    def sampel(self, lat, lon):
        """(tinggi m, lereng persen) di titik; lereng dari 3x3 piksel di sekitar piksel yang memuat titik"""
        u = self._ubin(lat, lon)
        if u is None:
            return NAN, NAN
        r, c = int((u.lat0 - lat) / u.dlat), int((lon - u.lon0) / u.dlon)
        if not (0 <= r < u.h and 0 <= c < u.w):
            return NAN, NAN
        z0 = u.z[r][c]
        lat_atas = u.lat0 - (r - 1 + .5) * u.dlat
        if 1 <= r < u.h - 1 and 1 <= c < u.w - 1:
            z3 = [u.z[r - 1][c - 1:c + 2], u.z[r][c - 1:c + 2], u.z[r + 1][c - 1:c + 2]]
        else:   # tepi ubin: ambil tetangga lewat ubin sebelah (NaN bila tak ada)
            pl, pb = u.lat0 - (r + .5) * u.dlat, u.lon0 + (c + .5) * u.dlon
            z3 = [[self.tinggi(pl - i * u.dlat, pb + j * u.dlon) for j in (-1, 0, 1)] for i in (-1, 0, 1)]
        return z0, LD.lereng_persen(z3, lat_atas, u.dlon, u.dlat)[1][1]


def penanda_medan(medan, subdas=None):
    """subdas: {id: bukti_das.Garis} sub-DAS penyusun DAS (boleh None -> id '-'). -> penanda(lat, lon) untuk hitung_hansen.
    Pencarian sub-DAS: indeks kisi 0,01 derajat atas bbox, lalu scanline per (sub-DAS, lintang) yang di-cache (satu baris cuplik = satu lintang)."""
    kisi = collections.defaultdict(list)
    for i, g in (subdas or {}).items():
        for gx in range(int(g.bbox[0] * 100 // 1), int(g.bbox[2] * 100 // 1) + 1):
            for gy in range(int(g.bbox[1] * 100 // 1), int(g.bbox[3] * 100 // 1) + 1):
                kisi[(gx, gy)].append(i)
    rentang = {}

    def milik(lat, lon):
        if not subdas:
            return "-"
        cand = kisi.get((int(lon * 100 // 1), int(lat * 100 // 1)), ())
        if len(cand) == 1:
            return cand[0]
        for i in cand:
            k = (i, lat)
            if k not in rentang:
                rentang[k] = subdas[i].rentang(lat)
            if any(a <= lon <= b for a, b in rentang[k]):
                return i
        return "?"   # di luar semua sub-DAS (geometri DAS tersederhanakan lebih lebar dari sub-DAS)

    def penanda(lat, lon):
        z, l = medan.sampel(lat, lon)
        return f"{milik(lat, lon)}|{bin_lereng(l)}|{zona(z)}"
    return penanda


# ---------------------------------------------------------------- tabel
def _ha(x):
    return round(x, 1)


def ringkas(kelas):
    """kelas {kunci: Jumlah} dari hitung_hansen(penanda=) -> tabel (ha). Tiap tabel berisi per DAS ("das") dan per sub-DAS ("subdas").
    T-lereng: awal {kelas: {luas_ha, hutan_awal_ha}}, tahun {t: {kelas: hilang_ha}}. T-zona sama. Kepekaan: hilang total dan hutan awal di atas batas 30/40/45/60.
    cakupan_dem = hutan awal ber-tinggi / hutan awal (zona 'tak' = tanpa tinggi)."""
    def kosong():
        return {"awal": {}, "tahun": collections.defaultdict(dict), "kepekaan": {str(b): {"hutan_awal_ha": 0.0, "hilang_ha": 0.0} for b in KEPEKAAN}}
    per = collections.defaultdict(lambda: {"lereng": kosong(), "zona": kosong(), "hutan_ha": 0.0, "hutan_dem_ha": 0.0, "luas_ha": 0.0})
    for kunci, j in kelas.items():
        sub, b, z = kunci.split("|")
        k = BIN_KE_KELAS[b]
        for sasaran in ("das", sub):
            t = per[sasaran]
            t["luas_ha"] += j.ha
            t["hutan_ha"] += j.hutan
            if z != "tak":
                t["hutan_dem_ha"] += j.hutan
            for nama, c in (("lereng", k), ("zona", z)):
                a = t[nama]["awal"].setdefault(c, {"luas_ha": 0.0, "hutan_awal_ha": 0.0})
                a["luas_ha"] += j.ha
                a["hutan_awal_ha"] += j.hutan
                for y, v in j.hilang.items():
                    d = t[nama]["tahun"][str(y)]
                    d[c] = d.get(c, 0.0) + v
            for batas, bins in KEPEKAAN.items():
                if b in bins:
                    s = t["lereng"]["kepekaan"][str(batas)]
                    s["hutan_awal_ha"] += j.hutan
                    s["hilang_ha"] += sum(j.hilang.values())

    def bulat(t):
        for nama in ("lereng", "zona"):
            t[nama]["awal"] = {c: {k: _ha(v) for k, v in a.items()} for c, a in sorted(t[nama]["awal"].items())}
            t[nama]["tahun"] = {y: {c: _ha(v) for c, v in sorted(d.items())} for y, d in sorted(t[nama]["tahun"].items())}
        t["lereng"]["kepekaan"] = {b: {k: _ha(v) for k, v in s.items()} for b, s in t["lereng"]["kepekaan"].items()}
        t["cakupan_dem"] = None if t["hutan_ha"] <= 0 else round(t["hutan_dem_ha"] / t["hutan_ha"], 4)
        for k in ("luas_ha", "hutan_ha", "hutan_dem_ha"):
            t[k] = _ha(t[k])
        del t["zona"]["kepekaan"]
        return t
    das = bulat(per.pop("das"))
    return {"das": das, "subdas": {i: bulat(t) for i, t in sorted(per.items())}}


# ---------------------------------------------------------------- mode lokal
class Hitung:
    """pencatat permintaan dan byte Range Hansen lewat jaringan (izin pemilik dicatat per bacaan)"""

    def __init__(self, B, batas_mb):
        self.B, self.n, self.byte, self.batas = B, 0, 0, batas_mb * 1e6
        self.asli = B.rentang
        B.rentang = self

    def __call__(self, url, a, b, coba=4):
        if self.byte + (b - a) > self.batas:
            raise RuntimeError(f"anggaran Range Hansen {self.batas / 1e6:.0f} MB habis; naikkan --batas-mb dengan izin pemilik")
        d = self.asli(url, a, b, coba)
        self.n += 1
        self.byte += len(d)
        return d

    def tutup(self):
        self.B.rentang = self.asli


def laporan_lokal(kunci, unduh=False, batas_mb=150):
    import json
    import bukti_das as B
    slug = B.slug(kunci)
    d = json.load(open(os.path.join(B.KELUAR, slug + ".json")))
    luar = [p[0] for p in d["das"]["geom"]["coordinates"]]
    lubang = [h for p in d["das"]["geom"]["coordinates"] for h in p[1:]]
    garis = B.Garis(luar + lubang)
    attr, _ = B.indeks_basin({})
    ids = B.hulu(attr, d["keluaran"]["id"])
    sub = {}
    for p, rings in B.lintas_zip():
        if rings and int(p["hybas_id"]) in ids:
            s = [x for x in (B.sederhana(r, 0.0005) for r in rings) if x]
            sub[int(p["hybas_id"])] = B.Garis(s)
    medan = Medan(unduh=unduh)
    h = Hitung(B, batas_mb)
    t0 = time.time()
    try:
        das, _, _, titik, kelas = B.hitung_hansen(garis, [], lambda s: print(s, file=sys.stderr, end="\r"), penanda=penanda_medan(medan, sub))
    finally:
        h.tutup()
    r = ringkas(kelas)
    keluar = {"skema": "hulu_hilir_lereng/1", "kunci": kunci, "slug": slug, "dibuat": time.strftime("%Y-%m-%d"),
              "langkah": B.S, "tahun_akhir_hansen": TAHUN_AKHIR,
              "das": {"luas_ha_cuplik": round(das.ha, 1), "hutan_awal_ha": round(das.hutan, 1), "hilang_ha": round(das.total(), 1), "n_subdas": len(ids)},
              "cakupan_dem": r["das"]["cakupan_dem"], "ubin_dem_hilang": sorted(medan.hilang),
              "unduhan": {"hansen_permintaan_range": h.n, "hansen_mb": round(h.byte / 1e6, 1),
                          "dem_berkas": len(medan.dipakai), "dem_mb": round(sum(medan.dipakai.values()) / 1e6, 1), "detik": round(time.time() - t0)},
              "lereng": r["das"]["lereng"], "zona": r["das"]["zona"], "subdas": {str(i): v for i, v in r["subdas"].items()},
              "metode": {"lereng_batas_persen": 40, "zona_m": [50, 500], "sumber_dem": "Copernicus GLO-30 (DSM, bukan tanah gundul)",
                         "catatan": "kelas dan zona hipotesis sampai Q3 (HH-03); tabel disimpan untuk audit; cakupan_dem < 0,9 berarti kartu tak boleh menampilkan angka kelas"}}
    os.makedirs(KELUAR, exist_ok=True)
    simpan(os.path.join(KELUAR, f"bukti_{slug}.json"), keluar)
    print(json.dumps({k: keluar[k] for k in ("das", "cakupan_dem", "ubin_dem_hilang", "unduhan")}, indent=1), file=sys.stderr)
    return keluar


# ---------------------------------------------------------------- uji (luring, sintetis)
def _bidang(lat0, lon0, dlon, dlat, h, w, kemiringan_x=0.0, kemiringan_y=0.0, z0=100.0):
    """bidang miring: kemiringan = persen/100 (meter per meter) naik ke timur (x) dan ke utara (y)"""
    mx, my = LD.meter_per_derajat(lat0 - h / 2 * dlat)
    return Ubin30(baris=[array.array("f", [z0 + kemiringan_x * mx * dlon * k + kemiringan_y * my * dlat * (h - r) for k in range(w)]) for r in range(h)],
                  lon0=lon0, lat0=lat0, dlon=dlon, dlat=dlat)


def uji():
    # batas kelas dan zona
    assert [bin_lereng(v) for v in (0, 24.99, 25, 30, 30.01, 40, 40.01, 45, 45.01, 60, 60.01, NAN)] == list("aabbccddeefx"), "bin_lereng"
    assert [BIN_KE_KELAS[bin_lereng(v)] for v in (24.9, 25, 40, 40.1, NAN)] == ["<25", "25-40", "25-40", ">40", "tak"], "kelas baku: 40 masuk 25-40"
    assert [zona(v) for v in (500.1, 500, 50, 49.9, NAN)] == ["hulu", "tengah", "tengah", "hilir", "tak"], "zona"
    assert nama_ubin(-6.9, 107.5) == "Copernicus_DSM_COG_10_S07_00_E107_00_DEM.tif" and nama_ubin(0.5, 99.9) == "Copernicus_DSM_COG_10_N00_00_E099_00_DEM.tif"
    # Medan sintetis: lereng 43 persen ke timur, tinggi, dan tepi ubin (tetangga dari ubin sebelah)
    d = 1 / 3600
    m = Medan(dirs=[])
    m.pasang(nama_ubin(-6.5, 107.5), _bidang(-6.0, 107.0, d, d, 3600, 3600, 0.43, 0, 600.0))
    z, l = m.sampel(-6.5, 107.5)
    assert abs(l - 43) < 0.05 and z > 600, (z, l)
    m.pasang(nama_ubin(-7.5, 107.5), _bidang(-7.0, 107.0, d, d, 3600, 3600, 0.43, 0, 600.0))   # ubin selatan: bidang terpisah (tak menyambung tinggi)
    z, l = m.sampel(-6.9999, 107.5)   # baris terbawah ubin utara: tetangga selatan dari ubin selatan
    assert l == l, "tepi ubin: tetangga ada di ubin sebelah, lereng harus terhitung"
    m2 = Medan(dirs=[])
    m2.pasang(nama_ubin(-6.5, 107.5), _bidang(-6.0, 107.0, d, d, 3600, 3600, 0.20, 0, 30.0))
    z, l = m2.sampel(-6.9999, 107.5)
    assert z != z or l != l, "tepi ubin tanpa tetangga -> lereng NaN"
    assert m2.sampel(-8.5, 107.5)[0] != m2.sampel(-8.5, 107.5)[0] and nama_ubin(-8.5, 107.5) in m2.hilang, "ubin tak ada -> NaN dan tercatat"
    # penanda + hitung_hansen dengan Ubin palsu: jumlah kelas = DAS, tabel sah
    import bukti_das as B
    kot = lambda x0, y0, x1, y1: [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]
    das_g = B.Garis([kot(100.2, -0.06, 100.25, -0.02)])
    sub = {111: B.Garis([kot(100.2, -0.06, 100.225, -0.02)]), 222: B.Garis([kot(100.225, -0.06, 100.25, -0.02)])}
    mm = Medan(dirs=[])
    mm.pasang(nama_ubin(-0.04, 100.22), _bidang(0.0, 100.0, d, d, 3600, 3600, 0.27, 0.0, 700.0))   # 27 persen, zona hulu
    asli = B.Ubin
    class Palsu:
        def __init__(self, lapis, atas, kiri):
            self.f = (lambda y, x: (y * 7 + x * 3) % 25 if (y // 3 + x // 5) % 3 == 0 else 0) if lapis == "lossyear" else (lambda y, x: (y * 5 + x * 11) % 100)
        def blok(self, y0, y1):
            return {y: bytes(self.f(y, x) for x in range(B.UJUNG)) for y in range(y0, y1 + 1)}
    B.Ubin = Palsu
    try:
        das, _, _, _, kel = B.hitung_hansen(das_g, [], lambda s: None, penanda=penanda_medan(mm, sub))
    finally:
        B.Ubin = asli
    assert abs(sum(j.ha for j in kel.values()) - das.ha) < 1e-6 and abs(sum(j.hutan for j in kel.values()) - das.hutan) < 1e-6, "kelas harus menjumlah ke DAS"
    r = ringkas(kel)
    assert set(r["subdas"]) == {"111", "222"} or set(r["subdas"]) == {111, 222}, r["subdas"].keys()
    assert r["das"]["cakupan_dem"] is not None and r["das"]["zona"]["awal"].keys() <= {"hulu", "tak"}, r["das"]["zona"]["awal"]
    assert set(r["das"]["lereng"]["awal"]) <= {"25-40", "tak"}, "27 persen -> 25-40 (atau tak di tepi)"
    for y, dct in r["das"]["lereng"]["tahun"].items():
        tot_das = sum(dct.values())
        tot_sub = sum(sum(t["lereng"]["tahun"].get(y, {}).values()) for t in r["subdas"].values())
        assert abs(tot_das - tot_sub) < 0.3, (y, tot_das, tot_sub)   # pembulatan 0,1 ha per sel tabel
        assert abs(tot_das - sum(r["das"]["zona"]["tahun"][y].values())) < 0.3, "lereng x tahun dan zona x tahun harus menjumlah sama"
    ks = r["das"]["lereng"]["kepekaan"]
    assert ks["30"]["hutan_awal_ha"] <= r["das"]["hutan_ha"] and ks["60"]["hilang_ha"] <= ks["45"]["hilang_ha"] <= ks["40"]["hilang_ha"] <= ks["30"]["hilang_ha"], "kepekaan menurun menurut batas"
    # sub-DAS tak ketemu -> '?'
    p = penanda_medan(mm, {333: B.Garis([kot(0, 0, 1, 1)]), 444: B.Garis([kot(0, 0, 1, 1)])})
    assert p(-0.03, 100.22).startswith("?|"), "titik di luar semua sub-DAS harus '?'"
    print("ok")


def utama(a):
    if a[:1] == ["uji"]:
        uji()
    elif a[:1] == ["lereng"] and len(a) >= 2:
        b = int(a[a.index("--batas-mb") + 1]) if "--batas-mb" in a else 150
        laporan_lokal(a[1], unduh="--unduh" in a, batas_mb=b)
    else:
        print(__doc__)


if __name__ == "__main__":
    utama(sys.argv[1:])
