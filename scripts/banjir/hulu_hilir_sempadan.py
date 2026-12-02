"""HH-04 (paket hulu-hilir): koridor sungai (kapsul) untuk bukti_das.hitung_hansen(koridor=) dan kelas sempadan.

Garis sungai: HydroRIVERS v10 (data.hydrosheds.org, zip `HydroRIVERS_v10_as_shp.zip` dan `_au_shp.zip` di data/raw/banjir/das/, tidak di-commit;
~90 MB dan ~49 MB, unduhan menunggu izin pemilik, Q2). Ruas dengan UPLAND_SKM >= m0 (bawaan 10 km2; kepekaan 50 dan 100).
Lebar koridor w meter kiri dan kanan garis (bawaan 100; kepekaan 50, 200). RISET 3b: PP 38/2011 Pasal 10 memberi 100 m (DAS > 500 km2) dan 50 m
(DAS <= 500 km2) di luar kawasan perkotaan; kata "sempadan" hanya dipakai bila lebar mengikuti itu, selain itu "koridor sungai" (Q3).
Kapsul: titik yang berjarak paling jauh w dari satu ruas; perpotongannya dengan satu garis lintang berupa SATU interval cembung, dihitung analitik
dalam meter lokal (lereng_dem.meter_per_derajat). Ruas diindeks per baris lintang 0,002 derajat (~220 m).
Pakai:  python3 scripts/banjir/hulu_hilir_sempadan.py uji
        python3 scripts/banjir/hulu_hilir_sempadan.py lebar [zip ...]    # uji S=1,2,4 pada tiga jendela nyata (butuh HydroRIVERS dan Hansen lewat jaringan)"""
import collections, importlib.util, math, os, struct, sys, zipfile

AWAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AWAL)
from wilayah import AKAR  # noqa: E402
from umum import MENTAH  # noqa: E402

BIN_LAT = 0.002
ZIP_SUNGAI = [os.path.join(MENTAH, "das", f"HydroRIVERS_v10_{w}_shp.zip") for w in ("as", "au")]
KELAS = ("berhutan", "dibuka_tahun_kejadian", "dibuka_sesudah", "kritis")


def _ld():
    s = importlib.util.spec_from_file_location("lereng_dem_sempadan", os.path.join(AWAL, "../longsor/lereng_dem.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


LD = _ld()


# ---------------------------------------------------------------- pembaca garis (lahan.baca_shp hanya poligon)
def baca_garis(zp, bbox=None):
    """HydroRIVERS (shapefile PolyLine 3/13/23) -> (atribut huruf kecil, [bagian [(lon, lat)]]); bbox=(lon0, lat0, lon1, lat1) menyaring rekaman."""
    z = zipfile.ZipFile(zp)
    nm = {n.lower(): n for n in z.namelist()}
    shp_n = [n for n in nm if n.endswith(".shp")]
    assert len(shp_n) == 1, shp_n
    dasar = shp_n[0][:-4]
    dbf, shp = z.open(nm[dasar + ".dbf"]), z.open(nm[dasar + ".shp"])
    n, hlen, rlen = struct.unpack("<xxxxIHH20x", dbf.read(32))
    kepala, kolom = dbf.read(hlen - 32), []
    for i in range(0, len(kepala) - 31, 32):
        if kepala[i] == 0x0D:
            break
        kolom.append((kepala[i:i + 11].split(b"\0")[0].decode(), kepala[i + 16]))
    shp.read(100)
    for _ in range(n):
        rec = dbf.read(rlen)
        _, panjang = struct.unpack(">II", shp.read(8))
        isi = shp.read(panjang * 2)
        tipe = struct.unpack("<i", isi[:4])[0]
        if tipe not in (3, 13, 23):
            continue
        x0, y0, x1, y1 = struct.unpack("<4d", isi[4:36])
        if bbox and (x1 < bbox[0] or x0 > bbox[2] or y1 < bbox[1] or y0 > bbox[3]):
            continue
        props, i = {}, 1
        for nama, ln in kolom:
            props[nama.lower()] = rec[i:i + ln].decode("latin-1", errors="replace").strip()
            i += ln
        nb, npt = struct.unpack("<ii", isi[36:44])
        bagian = list(struct.unpack(f"<{nb}i", isi[44:44 + 4 * nb])) + [npt]
        xy = struct.unpack(f"<{2 * npt}d", isi[44 + 4 * nb:44 + 4 * nb + 16 * npt])
        yield props, [[(xy[2 * j], xy[2 * j + 1]) for j in range(bagian[k], bagian[k + 1])] for k in range(nb)]


def ruas_dalam(zips, bbox, m0=10.0):
    """ruas HydroRIVERS yang menyentuh bbox dengan UPLAND_SKM >= m0 -> [(lon1, lat1, lon2, lat2)]"""
    out = []
    for zp in zips:
        if not os.path.exists(zp):
            continue
        for p, bag in baca_garis(zp, bbox):
            try:
                up = float(p["upland_skm"])
            except (KeyError, ValueError):
                continue   # tanpa luas hulu: tak dipakai (bukan nol)
            if up >= m0:
                out += [(a[0], a[1], b[0], b[1]) for part in bag for a, b in zip(part, part[1:])]
    return out


# ---------------------------------------------------------------- kapsul
def _klip(c0, c1, lo, hi, a, b):
    """interval x yang menjaga lo <= c0 + c1*x <= hi, diiriskan dengan [a, b]; None bila kosong"""
    if abs(c1) < 1e-12:
        return (a, b) if lo <= c0 <= hi else None
    x1, x2 = (lo - c0) / c1, (hi - c0) / c1
    a, b = max(a, min(x1, x2)), min(b, max(x1, x2))
    return (a, b) if a <= b else None


def kapsul_x(ax, ay, bx, by, w):
    """interval x (meter) tempat garis y = 0 memotong kapsul ruas (ax,ay)-(bx,by) berjari-jari w; None bila tidak memotong"""
    parts = []
    for cx, cy in ((ax, ay), (bx, by)):
        if abs(cy) <= w:
            h = math.sqrt(w * w - cy * cy)
            parts.append((cx - h, cx + h))
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L > 0:
        tx, ty = dx / L, dy / L
        r = _klip(-ax * tx - ay * ty, tx, 0.0, L, -1e18, 1e18)        # sepanjang ruas
        if r:
            r = _klip(-ax * (-ty) - ay * tx, -ty, -w, w, *r)          # tebal 2w (normal = (-ty, tx))
        if r:
            parts.append(r)
    return (min(p[0] for p in parts), max(p[1] for p in parts)) if parts else None


class Koridor:
    """gabungan kapsul; rentang(lat) -> [(lon1, lon2)] terurut dan menyatu (derajat), antarmuka sama dengan bukti_das.Garis.rentang"""

    def __init__(self, ruas, w_m=100.0):
        self.ruas, self.w = list(ruas), float(w_m)
        self.kisi = collections.defaultdict(list)
        wd = self.w / 110000.0 * 1.001
        for i, (x1, y1, x2, y2) in enumerate(self.ruas):
            for b in range(int(math.floor((min(y1, y2) - wd) / BIN_LAT)), int(math.floor((max(y1, y2) + wd) / BIN_LAT)) + 1):
                self.kisi[b].append(i)
        ys = [r[1] for r in self.ruas] + [r[3] for r in self.ruas]
        self.bbox = (min(min(r[0], r[2]) for r in self.ruas) - wd, min(ys) - wd, max(max(r[0], r[2]) for r in self.ruas) + wd, max(ys) + wd) if self.ruas else (0, 0, 0, 0)

    def rentang(self, lat):
        mx, my = LD.meter_per_derajat(lat)
        iv = []
        for i in self.kisi.get(int(math.floor(lat / BIN_LAT)), ()):
            x1, y1, x2, y2 = self.ruas[i]
            r = kapsul_x(0.0, (y1 - lat) * my, (x2 - x1) * mx, (y2 - lat) * my, self.w)
            if r:
                iv.append((x1 + r[0] / mx, x1 + r[1] / mx))
        iv.sort()
        out = []
        for lo, hi in iv:
            if out and lo <= out[-1][1]:
                out[-1] = (out[-1][0], max(out[-1][1], hi))
            else:
                out.append((lo, hi))
        return out


# ---------------------------------------------------------------- kelas sempadan (ALGORITMA 4)
def kelas_sempadan(j, tahun_kejadian, tahun_akhir=2025):
    """j: Jumlah (ha, hutan, hilang{tahun: ha}) tercuplik di koridor satu sub-DAS atau DAS.
    -> {luas_ha, berhutan, dibuka_tahun_kejadian, dibuka_sesudah, kritis} (ha). Jumlah keempat kelas = luas_ha.
    tahun_kejadian > tahun_akhir: dua kelas "dibuka" tak dapat dihitung (None), hilang sampai tahun_akhir dihitung 'sebelum' (kritis)."""
    sebelum = sum(v for t, v in j.hilang.items() if t < tahun_kejadian)
    tercakup = tahun_kejadian <= tahun_akhir
    di_y = j.hilang.get(tahun_kejadian, 0.0) if tercakup else None
    sesudah = sum(v for t, v in j.hilang.items() if t > tahun_kejadian) if tercakup else None
    berhutan = j.hutan - sum(j.hilang.values())
    return {"luas_ha": j.ha, "berhutan": berhutan, "dibuka_tahun_kejadian": di_y, "dibuka_sesudah": sesudah, "kritis": (j.ha - j.hutan) + sebelum}


def porsi(kor, das):
    """porsi_hutan_sempadan = hutan awal koridor / hutan awal DAS; porsi_luas_sempadan = luas koridor / luas DAS (kedua Jumlah); None bila penyebut 0"""
    return {"porsi_hutan": kor.hutan / das.hutan if das.hutan > 0 else None, "porsi_luas": kor.ha / das.ha if das.ha > 0 else None}


def pilih_langkah(hasil, ambang=0.05, ambang_tahun_ha=100.0):
    """hasil: {S: Jumlah} untuk S=1,2,4 pada jendela yang sama. Kandidat S=2 lalu 4 (menaik); dipilih yang pertama dengan selisih luas koridor,
    hilang total, dan hilang per tahun (tahun dengan >= ambang_tahun_ha pada S=1) semuanya < ambang terhadap S=1; tak ada yang memenuhi -> 1."""
    ref = hasil[1]
    for s in (2, 4):
        if s not in hasil:
            continue
        j = hasil[s]
        rel = lambda a, b: abs(a - b) / b if b else (0.0 if a == 0 else 1.0)
        if rel(j.ha, ref.ha) < ambang and rel(j.total(), ref.total()) < ambang and all(
                rel(j.hilang.get(t, 0.0), v) < ambang for t, v in ref.hilang.items() if v >= ambang_tahun_ha):
            return s
    return 1


# ---------------------------------------------------------------- uji lebar S=1,2,4 (jaringan)
def lebar(zips, slug_daerah=("32-bandung", "11-aceh-tamiang", "14-rokan-hulu"), sisi=0.1, w_m=100.0):
    import json
    import bukti_das as B
    ada = [z for z in zips if os.path.exists(z)]
    if not ada:
        print("HydroRIVERS belum ada di data/raw/banjir/das/ (perlu izin pemilik: _as_shp.zip ~90 MB, _au_shp.zip ~49 MB); uji lebar tidak dijalankan", file=sys.stderr)
        return None
    hasil = {}
    for slug in slug_daerah:
        d = json.load(open(os.path.join(B.KELUAR, slug + ".json")))
        lo, la = d["keluaran"]["lon"], d["keluaran"]["lat"]
        kotak = [(lo - sisi / 2, la - sisi / 2), (lo - sisi / 2, la + sisi / 2), (lo + sisi / 2, la + sisi / 2), (lo + sisi / 2, la - sisi / 2), (lo - sisi / 2, la - sisi / 2)]
        jendela = B.Garis([kotak])
        kor = Koridor(ruas_dalam(ada, jendela.bbox), w_m)
        per_s = {}
        for s in (1, 2, 4):
            h = B.hitung_hansen(jendela, [], lambda x: None, penanda=lambda a, b: "k", langkah=s, koridor=kor)
            per_s[s] = h[4].get("k") or B.Jumlah()
        hasil[slug] = {"S": pilih_langkah(per_s), "luas_ha": {s: round(j.ha, 1) for s, j in per_s.items()}, "hilang_ha": {s: round(j.total(), 1) for s, j in per_s.items()}}
        print(slug, hasil[slug], file=sys.stderr)
    return hasil


# ---------------------------------------------------------------- uji (luring, sintetis)
def uji():
    import random
    import bukti_das as B
    rng = random.Random(7)
    # 1. kapsul analitik lawan jarak titik ke ruas (brute force)
    def jarak(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
        return math.hypot(px - ax - t * dx, py - ay - t * dy)
    for _ in range(300):
        ax, ay, bx, by = (rng.uniform(-500, 500) for _ in range(4))
        w = rng.uniform(20, 300)
        r = kapsul_x(ax, ay, bx, by, w)
        for x in [rng.uniform(-900, 900) for _ in range(40)]:
            d = jarak(x, 0.0, ax, ay, bx, by)
            if abs(d - w) < 1e-6:
                continue
            dalam = r is not None and r[0] <= x <= r[1]
            assert dalam == (d < w), (ax, ay, bx, by, w, x, d, r)
    assert kapsul_x(0, 200, 100, 200, 100) is None and kapsul_x(0, 0, 0, 0, 50) == (-50, 50), "kapsul: di luar dan ruas nol panjang"
    # 2. koridor: satu sungai lurus (barat-timur) 0,1 derajat: luas tercuplik = 2wL + pi w^2 (+-3 persen)
    lat0, lon0 = -6.0, 107.0
    ruas = [(lon0 + i * 0.01, lat0, lon0 + (i + 1) * 0.01, lat0 + 0.0005 * (i % 2)) for i in range(10)]
    kor = Koridor(ruas, 100.0)
    mx, my = LD.meter_per_derajat(lat0)
    dy, tot = 0.00005, 0.0
    y = lat0 - 0.002
    while y < lat0 + 0.002:
        tot += sum(b - a for a, b in kor.rentang(y)) * mx * dy * my
        y += dy
    panjang = sum(math.hypot((x2 - x1) * mx, (y2 - y1) * my) for x1, y1, x2, y2 in ruas)
    ref = 2 * 100.0 * panjang + math.pi * 100.0 ** 2
    assert abs(tot - ref) / ref < 0.03, f"luas koridor {tot} vs geometri {ref}"
    assert all(a[1] < b[0] for a, b in zip(kor.rentang(lat0), kor.rentang(lat0)[1:])), "rentang harus terurut dan menyatu"
    # 3. uji kelas: jumlah empat kelas = luas
    j = B.Jumlah()
    j.ha, j.hutan = 1000.0, 700.0
    j.hilang.update({2018: 20.0, 2020: 50.0, 2021: 30.0, 2025: 10.0})
    k = kelas_sempadan(j, 2021)
    assert abs(k["berhutan"] + k["dibuka_tahun_kejadian"] + k["dibuka_sesudah"] + k["kritis"] - 1000.0) < 1e-9, k
    assert (k["berhutan"], k["dibuka_tahun_kejadian"], k["dibuka_sesudah"], k["kritis"]) == (590.0, 30.0, 10.0, 370.0), k
    k = kelas_sempadan(j, 2026)
    assert k["dibuka_tahun_kejadian"] is None and k["dibuka_sesudah"] is None and k["kritis"] == 300.0 + 110.0, k
    # 4. pilih_langkah
    def jm(ha, tahun):
        x = B.Jumlah()
        x.ha = ha
        x.hutan = ha
        x.hilang.update(tahun)
        return x
    asli = {1: jm(100, {2020: 200.0}), 2: jm(102, {2020: 205.0}), 4: jm(120, {2020: 160.0})}
    assert pilih_langkah(asli) == 2 and pilih_langkah({1: asli[1], 2: jm(130, {2020: 200.0}), 4: asli[4]}) == 1 and pilih_langkah({1: asli[1], 2: jm(130, {2020: 200.0}), 4: jm(101, {2020: 201.0})}) == 4
    # 5. hitung_hansen(koridor=) dengan Ubin palsu: kelas koridor <= DAS, penanda dan koridor jalan bersama
    class Palsu:
        def __init__(self, lapis, atas, kiri):
            self.f = (lambda y, x: (y * 7 + x * 3) % 25 if (y // 3 + x // 5) % 3 == 0 else 0) if lapis == "lossyear" else (lambda y, x: (y * 5 + x * 11) % 100)
        def blok(self, y0, y1):
            return {yy: bytes(self.f(yy, x) for x in range(B.UJUNG)) for yy in range(y0, y1 + 1)}
    asli_u = B.Ubin
    B.Ubin = Palsu
    try:
        kot = lambda x0, y0, x1, y1: [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]
        das = B.Garis([kot(100.2, -0.06, 100.25, -0.02)])
        kr = Koridor([(100.19, -0.04, 100.26, -0.04)], 500.0)
        pen = lambda la, lo: "k"
        h_das = B.hitung_hansen(das, [], lambda s: None, penanda=pen)
        h_kor = B.hitung_hansen(das, [], lambda s: None, penanda=pen, koridor=kr)
        h_k2 = B.hitung_hansen(das, [], lambda s: None, penanda=pen, koridor=kr, langkah=2)
    finally:
        B.Ubin = asli_u
    jd, jk, jk2 = h_das[4]["k"], h_kor[4]["k"], h_k2[4]["k"]
    assert 0 < jk.ha < jd.ha and jk.hutan <= jd.hutan and all(v <= jd.hilang[t] + 1e-9 for t, v in jk.hilang.items()), "koridor harus bagian dari DAS"
    luas_g = 2 * 500.0 * 0.05 * LD.meter_per_derajat(-0.04)[0]
    assert abs(jk.ha * 1e4 - luas_g) / luas_g < 0.1 and abs(jk2.ha - jk.ha) / jk.ha < 0.1, (jk.ha * 1e4, luas_g, jk2.ha)
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["uji"]:
        uji()
    elif a[:1] == ["lebar"]:
        lebar(a[1:] or ZIP_SUNGAI)
    else:
        print(__doc__)
