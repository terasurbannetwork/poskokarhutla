"""Fitur medan per kecamatan dari DEM -> data/raw/banjir/kerawanan/fitur_medan[_fabdem].json

Riset kerawanan banjir per kecamatan (7.270 kunci "prov|kab|kec" dari bahaya.poligon_kec()). Skrip ini HANYA
menghasilkan fitur; tidak membaca label atau kejadian dan tidak menghitung hubungan apa pun dengan banjir.

Dua sumber, nama fitur dan definisi sama persis, cache dan keluaran terpisah (--sumber, bawaan glo90):
- glo90: Copernicus DEM GLO-90 (DSM 3 detik busur, ~90 m), COG publik AWS tanpa login, ubin 1 derajat. Ubin yang
  tidak ada (404) = laut penuh; di dalam ubin laut bernilai tepat 0 dan dianggap bukan data.
  -> data/raw/banjir/kerawanan/fitur_medan.json
- fabdem: FABDEM V1-2 (Hawker dkk. 2022, Univ. Bristol; GLO-30 dengan gedung dan pohon dibuang, 1 detik busur ~30 m),
  zip 10x10 derajat berisi ubin 1 derajat. Lisensi CC BY-NC-SA: HANYA LAB, tidak pernah disalin ke public/.
  Laut: diperiksa 26 Nov 2026, ubin V1-2 TIDAK memakai nodata (-9999) di laut; laut bernilai tepat 0 seperti GLO
  (N00E097: 86,6% sel = 0, sama dengan GLO-90; 0% nodata). Jadi nodata DAN nilai tepat 0 dianggap laut.
  -> data/raw/banjir/kerawanan/fitur_medan_fabdem.json

Turunan dihitung per ubin di atas mosaik ubin + penyangga (glo90 0,25 derajat, fabdem 0,15 derajat demi memori)
dari 8 ubin tetangga:
- Isi cekungan: Priority-Flood+epsilon (Barnes dkk. 2014) sendiri (numba). Benih = tepi mosaik DAN sel darat yang
  bertetangga dengan laut/bukan data, jadi pantai menjadi muara. pysheds 0.5 tidak dipakai untuk langkah ini karena
  priority flood-nya hanya menanam benih di tepi mosaik: dataran pantai akan dibanjiri sampai titik luap tepi.
  Epsilon menghilangkan dataran datar sekaligus (tanpa resolve_flats terpisah).
- Arah aliran D8: tetangga dengan penurunan per jarak terbesar pada DEM terisi; jarak sel dikoreksi lintang per baris.
- Luas hulu: akumulasi berbobot luas sel (km2) menurut urutan tinggi DEM terisi; alur = luas hulu >= AMBANG_ALUR_KM2.
- HAND: tinggi DEM asli sel dikurangi tinggi DEM asli sel penguras tempat jalur D8-nya pertama bermuara. Penguras =
  sel alur, atau muara (sel pantai / tepi mosaik tanpa tetangga lebih rendah). Nilai negatif (sel di cekungan yang
  terisi) dijepit 0.
- Lereng: metode Horn 3x3 pada DEM asli, dx = R cos(lintang) dlon per baris, dy = R dlat; tetangga laut diganti sel
  pusat. TWI = ln(a / tan(beta)), a = luas hulu (m2) / lebar sel sqrt(dx dy), beta minimal LERENG_MIN_RAD.
- Lengkung: kelengkungan TOTAL konvensi ArcGIS, -100 (z_xx + z_yy), satuan 1/100 m; positif cembung (punggung),
  negatif cekung (lembah). Bukan kelengkungan profil.
- Jarak alur: jarak lurus (EDT, sampling dy, dx lintang tengah mosaik) ke sel alur terdekat di mosaik; null untuk
  sel di pulau (komponen darat 8-tetangga di mosaik) yang tidak punya sel alur sama sekali.
- Kerapatan alur: panjang alur (tiap sel alur: dx, dy, atau diagonal menurut arah D8) per luas sel darat kecamatan.

Ringkasan per kecamatan memakai semua sel inti ubin yang titik pusatnya di dalam poligon (aturan genap-ganjil atas
semua cincin). Persentil dari histogram halus (lebar wadah di BIN), interpolasi linear di dalam wadah. Kecamatan
dengan < 3 sel darat memakai satu sel darat terdekat titik berat (ditandai titik_berat=true): relief dan
kerapatan_alur null. Data hilang = null, tidak pernah 0; 0 hanya bila memang terhitung 0.

Pakai (venv riset; numpy, scipy, rasterio, numba):
  python scripts/banjir/kw_medan.py ambil [--sumber glo90|fabdem]           # unduh, bisa dilanjut
  python scripts/banjir/kw_medan.py susun [--sumber glo90|fabdem] [-j 4]    # hitung per ubin (cache), lalu ringkas
  python scripts/banjir/kw_medan.py banding                                 # beda median per fitur glo90 vs fabdem
  python scripts/banjir/kw_medan.py uji                                     # swauji luring dengan DEM mainan
"""
import json, math, os, pickle, re, sys, time, urllib.request, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

AKAR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DIR = os.path.join(AKAR, "data/raw/banjir/kerawanan")

SUMBER = {
    "glo90": {"N": 1200, "penyangga": 300, "dem": os.path.join(DIR, "dem"), "ubin": os.path.join(DIR, "medan_ubin"),
              "keluar": os.path.join(DIR, "fitur_medan.json"), "laut_nol": True,
              "nama": "Copernicus DEM GLO-90 (DSM, 3 detik busur, EGM2008), COG AWS copernicus-dem-90m"},
    "fabdem": {"N": 3600, "penyangga": 540, "dem": os.path.join(DIR, "fabdem"),
               "ubin": os.path.join(DIR, "medan_ubin_fabdem"), "keluar": os.path.join(DIR, "fitur_medan_fabdem.json"),
               "laut_nol": True,
               "nama": "FABDEM V1-2 (Hawker dkk. 2022, Univ. Bristol, CC BY-NC-SA; GLO-30 tanpa gedung dan pohon, "
                       "1 detik busur, EGM2008), data.bris.ac.uk s5hqmjcdj8yo2ibzi9b4ew3sn; hanya lab"},
}
URL_GLO = "https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif"
URL_FAB = "https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/{n}"

AMBANG_ALUR_KM2 = 5.0
LERENG_MIN_RAD = 0.001
LANDAI_DERAJAT = 2.0
EPS_ISI = 1e-6                # m, kenaikan Priority-Flood+epsilon
R_BUMI = 6371008.8            # m, jari-jari rata-rata
MIN_SEL = 3
VERSI = 2


def _wadah(*potong):
    return np.unique(np.concatenate([np.arange(a, b, s) for a, b, s in potong] + [[potong[-1][1]]]))


BIN = {
    "elev": _wadah((-100, 6000, 0.5)),
    "lereng": _wadah((0, 90, 0.05)),
    "twi": _wadah((-10, 40, 0.02)),
    "hand": _wadah((0, 20, 0.05), (20, 200, 0.25), (200, 4000, 2)),
    "jarak": _wadah((0, 3000, 5), (3000, 30000, 50), (30000, 400000, 500)),
}


def _ns(lat):
    return f"N{lat:02d}" if lat >= 0 else f"S{-lat:02d}"


def _ew(lon):
    return f"E{lon:03d}" if lon >= 0 else f"W{-lon:03d}"


def nama_ubin(lat, lon):
    """Nama ubin GLO-90; lat, lon = sudut barat daya (bulat). Ubin S01 mencakup -1..0."""
    return f"Copernicus_DSM_COG_30_{_ns(lat)}_00_{_ew(lon)}_00_DEM"


def kode_ubin(lat, lon):
    return f"{_ns(lat)}{_ew(lon)}"


def jalur_ubin(sumber, lat, lon):
    S = SUMBER[sumber]
    if sumber == "glo90":
        return os.path.join(S["dem"], nama_ubin(lat, lon) + ".tif")
    return os.path.join(S["dem"], kode_ubin(lat, lon) + ".tif")


def _kosong_path(sumber):
    return os.path.join(SUMBER[sumber]["dem"], "kosong.json")


# ---------------------------------------------------------------- kecamatan

def kecamatan():
    """-> kunci terurut, {kunci: {"rings", "bbox", "pusat": (lon, lat)}}"""
    import bahaya
    p = bahaya.poligon_kec()
    out = {}
    for k, v in p.items():
        xs = [c[0] for r in v["rings"] for c in r]
        ys = [c[1] for r in v["rings"] for c in r]
        la, lo = bahaya.sentroid(max(v["rings"], key=len))
        out[k] = {"rings": v["rings"], "bbox": (min(xs), min(ys), max(xs), max(ys)), "pusat": (lo, la)}
    return sorted(out), out


def ubin_inti(kec):
    s = set()
    for v in kec.values():
        x0, y0, x1, y1 = v["bbox"]
        for la in range(math.floor(y0), math.floor(y1) + 1):
            for lo in range(math.floor(x0), math.floor(x1) + 1):
                s.add((la, lo))
    return s


def ubin_perlu(kec):
    inti = ubin_inti(kec)
    return inti, {(la + a, lo + b) for la, lo in inti for a in (-1, 0, 1) for b in (-1, 0, 1)}


# ---------------------------------------------------------------- ambil

def _unduh_glo(t):
    la, lo = t
    j = jalur_ubin("glo90", la, lo)
    if os.path.exists(j):
        return t, "ada"
    n = nama_ubin(la, lo)
    for coba in range(5):
        try:
            with urllib.request.urlopen(URL_GLO.format(n=n), timeout=120) as r:
                data = r.read()
            with open(j + ".part", "wb") as f:
                f.write(data)
            os.replace(j + ".part", j)
            return t, "unduh"
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return t, "kosong"
            time.sleep(2 ** coba)
        except Exception:
            time.sleep(2 ** coba)
    return t, "gagal"


def ambil_glo():
    S = SUMBER["glo90"]
    os.makedirs(S["dem"], exist_ok=True)
    _, kec = kecamatan()
    inti, semua = ubin_perlu(kec)
    kp = _kosong_path("glo90")
    kosong = set(map(tuple, json.load(open(kp)))) if os.path.exists(kp) else set()
    sisa = sorted(t for t in semua if t not in kosong and not os.path.exists(jalur_ubin("glo90", *t)))
    print(f"ubin inti {len(inti)}, dengan tetangga {len(semua)}, sisa unduh {len(sisa)}", flush=True)
    hit = {"unduh": 0, "kosong": 0, "gagal": 0, "ada": 0}
    t0 = time.time()
    with ThreadPoolExecutor(8) as ex:
        for i, (t, s) in enumerate(ex.map(_unduh_glo, sisa), 1):
            hit[s] += 1
            if s == "kosong":
                kosong.add(t)
            if i % 25 == 0 or i == len(sisa):
                json.dump(sorted(kosong), open(kp, "w"))
                print(f"  {i}/{len(sisa)} {hit} {time.time() - t0:.0f} dtk", flush=True)
    json.dump(sorted(kosong), open(kp, "w"))
    ada = sum(os.path.exists(jalur_ubin("glo90", *t)) for t in semua)
    print(f"selesai: {ada} ubin ada, {len(kosong)} laut/404, {hit['gagal']} gagal")
    return 1 if hit["gagal"] else 0


def _kotak_fab(la, lo):
    """Nama zip 10x10 derajat FABDEM yang memuat ubin (la, lo)."""
    a, b = (la // 10) * 10, (lo // 10) * 10
    return f"{_ns(a)}{_ew(b)}-{_ns(a + 10)}{_ew(b + 10)}_FABDEM_V1-2.zip"


POTONG = 16 << 20       # bita per potongan unduh paralel FABDEM
ARUS = 24               # sambungan bersamaan; server Bristol ~50-250 KB/dtk per sambungan


def _potong(url, part_dir, i, a, b):
    j = os.path.join(part_dir, f"{i:05d}")
    if os.path.exists(j) and os.path.getsize(j) == b - a + 1:
        return 0
    for coba in range(10):
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"})
            with urllib.request.urlopen(req, timeout=120) as r:
                if r.status != 206:
                    raise RuntimeError(f"status {r.status}")
                data = r.read()
            if len(data) != b - a + 1:
                raise RuntimeError("potongan pendek")
            with open(j + ".tmp", "wb") as f:
                f.write(data)
            os.replace(j + ".tmp", j)
            return len(data)
        except Exception:
            time.sleep(min(60, 2 ** coba))
    raise RuntimeError(f"gagal potongan {i} {url}")


def _unduh_lanjut(url, tujuan):
    """Unduh paralel per potongan Range (bisa dilanjut per potongan). -> True / False (404)."""
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=120)
        total = int(r.headers["Content-Length"])
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    part_dir = tujuan + ".potong"
    os.makedirs(part_dir, exist_ok=True)
    rentang = [(i, a, min(a + POTONG, total) - 1) for i, a in enumerate(range(0, total, POTONG))]
    t0, got = time.time(), 0
    with ThreadPoolExecutor(ARUS) as ex:
        for n, x in enumerate(ex.map(lambda r: _potong(url, part_dir, *r), rentang), 1):
            got += x
            if n % 10 == 0:
                print(f"    {os.path.basename(tujuan)} {n}/{len(rentang)} potongan, "
                      f"{got / max(1, time.time() - t0) / 2 ** 20:.2f} MB/dtk", flush=True)
    with open(tujuan + ".part", "wb") as out:
        for i, _, _ in rentang:
            with open(os.path.join(part_dir, f"{i:05d}"), "rb") as f:
                out.write(f.read())
    if os.path.getsize(tujuan + ".part") != total:
        raise RuntimeError(f"ukuran gabungan salah {tujuan}")
    os.replace(tujuan + ".part", tujuan)
    for i, _, _ in rentang:
        os.remove(os.path.join(part_dir, f"{i:05d}"))
    os.rmdir(part_dir)
    return True


def ambil_fab():
    S = SUMBER["fabdem"]
    os.makedirs(S["dem"], exist_ok=True)
    _, kec = kecamatan()
    inti, semua = ubin_perlu(kec)
    kotak = {}
    for t in semua:
        kotak.setdefault(_kotak_fab(*t), set()).add(t)
    kp = _kosong_path("fabdem")
    kosong = set(map(tuple, json.load(open(kp)))) if os.path.exists(kp) else set()
    print(f"ubin perlu {len(semua)} dalam {len(kotak)} zip", flush=True)
    t0 = time.time()
    for i, (z, perlu) in enumerate(sorted(kotak.items()), 1):
        tanda = os.path.join(S["dem"], z + ".selesai")
        if os.path.exists(tanda):
            continue
        jz = os.path.join(S["dem"], z)
        if not os.path.exists(jz):
            print(f"  [{i}/{len(kotak)}] unduh {z}", flush=True)
            if not _unduh_lanjut(URL_FAB.format(n=z), jz):
                print(f"    404 {z}: semua ubinnya dianggap laut", flush=True)
                kosong |= perlu
                json.dump(sorted(kosong), open(kp, "w"))
                open(tanda, "w").write("404\n")
                continue
        with zipfile.ZipFile(jz) as zf:
            ada = {}
            for nm in zf.namelist():
                m = re.search(r"([NS])(\d{2})([EW])(\d{3})_FABDEM", os.path.basename(nm))
                if m and nm.lower().endswith(".tif"):
                    la = int(m.group(2)) * (1 if m.group(1) == "N" else -1)
                    lo = int(m.group(4)) * (1 if m.group(3) == "E" else -1)
                    ada[(la, lo)] = nm
            for t in perlu:
                if t in ada:
                    j = jalur_ubin("fabdem", *t)
                    if not os.path.exists(j):
                        with zf.open(ada[t]) as src, open(j + ".part", "wb") as dst:
                            while True:
                                b = src.read(1 << 22)
                                if not b:
                                    break
                                dst.write(b)
                        os.replace(j + ".part", j)
                else:
                    kosong.add(t)
        json.dump(sorted(kosong), open(kp, "w"))
        open(tanda, "w").write(f"{len(perlu)} perlu, {sum(1 for t in perlu if t not in kosong)} diekstrak\n")
        os.remove(jz)
        print(f"  [{i}/{len(kotak)}] {z} diekstrak, zip dihapus, {time.time() - t0:.0f} dtk", flush=True)
    ada = sum(os.path.exists(jalur_ubin("fabdem", *t)) for t in semua)
    print(f"selesai: {ada} ubin ada, {len(kosong)} laut (tak ada di zip)")
    return 0


# ---------------------------------------------------------------- inti numerik (numba)

def _numba():
    from numba import njit

    @njit(cache=False)
    def heap_push(k, v, n, key, val):
        i = n
        k[i] = key; v[i] = val
        while i > 0:
            p = (i - 1) >> 1
            if k[p] > k[i] or (k[p] == k[i] and v[p] > v[i]):
                k[p], k[i] = k[i], k[p]
                v[p], v[i] = v[i], v[p]
                i = p
            else:
                break
        return n + 1

    @njit(cache=False)
    def heap_pop(k, v, n):
        key = k[0]; val = v[0]
        n -= 1
        k[0] = k[n]; v[0] = v[n]
        i = 0
        while True:
            l = 2 * i + 1; r = l + 1; m = i
            if l < n and (k[l] < k[m] or (k[l] == k[m] and v[l] < v[m])):
                m = l
            if r < n and (k[r] < k[m] or (k[r] == k[m] and v[r] < v[m])):
                m = r
            if m == i:
                break
            k[m], k[i] = k[i], k[m]
            v[m], v[i] = v[i], v[m]
            i = m
        return key, val, n

    @njit(cache=False)
    def isi_eps(z, eps):
        """z float32 (nan = bukan data) -> DEM terisi float64."""
        ny, nx = z.shape
        f = z.astype(np.float64)
        tutup = np.isnan(f)
        nsah = ny * nx - tutup.sum()
        k = np.empty(nsah, np.float64)
        v = np.empty(nsah, np.int32)
        n = 0
        for i in range(ny):
            for j in range(nx):
                if tutup[i, j]:
                    continue
                benih = i == 0 or j == 0 or i == ny - 1 or j == nx - 1
                if not benih:
                    for di in range(-1, 2):
                        for dj in range(-1, 2):
                            if np.isnan(f[i + di, j + dj]):
                                benih = True
                if benih:
                    tutup[i, j] = True
                    n = heap_push(k, v, n, f[i, j], i * nx + j)
        while n > 0:
            e, c, n = heap_pop(k, v, n)
            i = c // nx; j = c % nx
            for di in range(-1, 2):
                for dj in range(-1, 2):
                    a = i + di; b = j + dj
                    if a < 0 or b < 0 or a >= ny or b >= nx or tutup[a, b]:
                        continue
                    tutup[a, b] = True
                    if f[a, b] <= e:
                        f[a, b] = e + eps
                    n = heap_push(k, v, n, f[a, b], a * nx + b)
        return f

    @njit(cache=False)
    def d8(f, dx, dy):
        """-> indeks hilir (-1 muara/bukan data) dan panjang langkah (m)."""
        ny, nx = f.shape
        hilir = np.full(ny * nx, -1, np.int32)
        lang = np.zeros(ny * nx, np.float32)
        for i in range(ny):
            for j in range(nx):
                if np.isnan(f[i, j]):
                    continue
                best = 0.0; bi = -1; bl = 0.0
                for di in range(-1, 2):
                    for dj in range(-1, 2):
                        if di == 0 and dj == 0:
                            continue
                        a = i + di; b = j + dj
                        if a < 0 or b < 0 or a >= ny or b >= nx or np.isnan(f[a, b]):
                            continue
                        if di == 0:
                            d = dx[i]
                        elif dj == 0:
                            d = dy
                        else:
                            d = math.sqrt(dx[i] * dx[i] + dy * dy)
                        s = (f[i, j] - f[a, b]) / d
                        if s > best:
                            best = s; bi = a * nx + b; bl = d
                hilir[i * nx + j] = bi
                lang[i * nx + j] = bl if bi >= 0 else 0.5 * (dx[i] + dy)
        return hilir, lang

    @njit(cache=False)
    def medan_lokal(z, dx, dy):
        """Horn 3x3 -> tan(beta), lengkung total -100(zxx+zyy); tetangga nan/di luar diganti sel pusat."""
        ny, nx = z.shape
        tanb = np.full((ny, nx), np.nan, np.float32)
        lk = np.full((ny, nx), np.nan, np.float32)
        w = np.empty((3, 3), np.float64)
        for i in range(ny):
            for j in range(nx):
                c = z[i, j]
                if np.isnan(c):
                    continue
                for di in range(-1, 2):
                    for dj in range(-1, 2):
                        a = i + di; b = j + dj
                        if a < 0 or b < 0 or a >= ny or b >= nx or np.isnan(z[a, b]):
                            w[di + 1, dj + 1] = c
                        else:
                            w[di + 1, dj + 1] = z[a, b]
                gx = ((w[0, 2] + 2 * w[1, 2] + w[2, 2]) - (w[0, 0] + 2 * w[1, 0] + w[2, 0])) / (8 * dx[i])
                gy = ((w[0, 0] + 2 * w[0, 1] + w[0, 2]) - (w[2, 0] + 2 * w[2, 1] + w[2, 2])) / (8 * dy)
                tanb[i, j] = math.sqrt(gx * gx + gy * gy)
                zxx = (w[1, 0] - 2 * c + w[1, 2]) / (dx[i] * dx[i])
                zyy = (w[0, 1] - 2 * c + w[2, 1]) / (dy * dy)
                lk[i, j] = -100.0 * (zxx + zyy)
        return tanb, lk

    @njit(cache=False)
    def akumulasi(urut_turun, hilir, w):
        acc = w.copy()
        for c in urut_turun:
            d = hilir[c]
            if d >= 0:
                acc[d] += acc[c]
        return acc

    @njit(cache=False)
    def tinggi_penguras(urut_naik, hilir, kuras, z):
        out = np.full(z.size, np.nan, np.float32)
        for c in urut_naik:
            if kuras[c] or hilir[c] < 0:
                out[c] = z[c]
            else:
                out[c] = out[hilir[c]]
        return out

    return isi_eps, d8, medan_lokal, akumulasi, tinggi_penguras


_NB = None


def nb():
    global _NB
    if _NB is None:
        _NB = _numba()
    return _NB


def turunan(z, lat_baris, dlat, dlon, ambang_km2=AMBANG_ALUR_KM2):
    """z: DEM (m), nan = laut/bukan data. lat_baris: lintang pusat tiap baris. dlat, dlon: ukuran sel (derajat)."""
    isi_eps, d8, medan_lokal, akumulasi, tinggi_penguras = nb()
    ny, nx = z.shape
    z = np.ascontiguousarray(z, dtype=np.float32)
    sah = ~np.isnan(z)
    dy = R_BUMI * math.radians(dlat)
    dx = R_BUMI * np.cos(np.radians(lat_baris)) * math.radians(dlon)
    luas_baris = (dx * dy / 1e6).astype(np.float32)
    luas_km2 = np.broadcast_to(luas_baris[:, None], (ny, nx))

    tanb, lengkung = medan_lokal(z, dx, dy)
    lereng = np.degrees(np.arctan(tanb)).astype(np.float32)

    f = isi_eps(z, EPS_ISI)
    hilir, lang = d8(f, dx, dy)
    idx = np.flatnonzero(sah.ravel()).astype(np.int32)
    urut = idx[np.argsort(f.ravel()[idx], kind="stable")]
    del f, idx
    w = np.where(sah, luas_km2, 0.0).ravel().astype(np.float64)
    acc = akumulasi(urut[::-1].copy(), hilir, w)
    del w
    alur = (acc >= ambang_km2) & sah.ravel()
    zk = tinggi_penguras(urut, hilir, alur, z.ravel())
    del urut
    hand = np.maximum(z.ravel() - zk, 0.0).astype(np.float32).reshape(ny, nx)
    del zk
    lebar = np.sqrt(dx * dy)[:, None]
    twi = np.log(acc.reshape(ny, nx) * 1e6 / lebar / np.maximum(tanb, math.tan(LERENG_MIN_RAD))).astype(np.float32)
    del tanb
    alur2 = alur.reshape(ny, nx)
    if alur2.any():
        from scipy.ndimage import distance_transform_edt
        jarak = distance_transform_edt(~alur2, sampling=(dy, float(dx[ny // 2]))).astype(np.float32)
        # pulau (komponen darat 8-tetangga) tanpa sel alur: jarak lurus menyeberang laut tak bermakna -> nan
        from scipy.ndimage import label
        lab, nlab = label(sah, structure=np.ones((3, 3), bool))
        punya = np.zeros(nlab + 1, bool)
        punya[np.unique(lab[alur2])] = True
        punya[0] = False
        jarak[~punya[lab]] = np.nan
        del lab
    else:
        jarak = np.full((ny, nx), np.nan, np.float32)
    panjang = np.where(alur, lang, np.float32(0)).reshape(ny, nx)
    muara = ((hilir < 0) & sah.ravel()).reshape(ny, nx)
    del lang, hilir
    nan = ~sah
    for arr in (lereng, lengkung, hand, twi, jarak):
        arr[nan] = np.nan
    return {"z": z, "lereng": lereng, "lengkung": lengkung, "hand": hand, "twi": twi, "jarak": jarak,
            "alur": alur2, "muara": muara, "panjang_m": panjang, "luas_km2": luas_km2,
            "acc_km2": acc.reshape(ny, nx)}


# ---------------------------------------------------------------- per ubin

def topeng_poligon(rings, shape, transform):
    """Sel yang titik pusatnya di dalam poligon, aturan genap-ganjil atas semua cincin."""
    from rasterio.features import rasterize
    m = np.zeros(shape, bool)
    for r in rings:
        if len(r) < 3:
            continue
        g = {"type": "Polygon", "coordinates": [r]}
        m ^= rasterize([(g, 1)], out_shape=shape, transform=transform, fill=0, dtype="uint8").astype(bool)
    return m


def _sparse(nama, vals):
    e = BIN[nama]
    b = np.clip(np.searchsorted(e, vals, side="right") - 1, 0, len(e) - 2)
    u, c = np.unique(b, return_counts=True)
    return u.astype(np.int32), c.astype(np.int64)


def ringkas_sel(d, sel):
    """Statistik parsial dari sel terpilih (boolean, bentuk sama dengan larik d)."""
    z = d["z"][sel].astype(np.float64)
    out = {"n": int(z.size), "luas_km2": float(d["luas_km2"][sel].sum(dtype=np.float64)),
           "panjang_m": float(d["panjang_m"][sel].sum(dtype=np.float64)), "hist": {}}
    if not z.size:
        return out
    le, tw, ha, lk, ja = (d[k][sel].astype(np.float64) for k in ("lereng", "twi", "hand", "lengkung", "jarak"))
    ok_j = np.isfinite(ja)
    out.update({
        "s_lereng": float(le.sum()), "n_landai": int((le < LANDAI_DERAJAT).sum()),
        "s_twi": float(tw.sum()), "s_hand": float(ha.sum()),
        "n_hand2": int((ha < 2).sum()), "n_hand5": int((ha < 5).sum()),
        "s_lengkung": float(lk.sum()), "n_jarak": int(ok_j.sum()),
    })
    for nama, v in (("elev", z), ("lereng", le), ("twi", tw), ("hand", ha), ("jarak", ja[ok_j])):
        if v.size:
            out["hist"][nama] = _sparse(nama, v)
    return out


def _baca_mosaik(sumber, la, lo):
    """-> z (float32, nan = laut/bukan data), o = pusat sel 0 dari tepi barat ubin dalam sel (GLO 0, FABDEM 0,5)."""
    import rasterio
    from rasterio.windows import Window
    S = SUMBER[sumber]
    Nn, P = S["N"], S["penyangga"]
    M = Nn + 2 * P
    z = np.full((M, M), np.nan, np.float32)
    geser = None
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            j = jalur_ubin(sumber, la + a, lo + b)
            if not os.path.exists(j):
                continue
            # baris/kolom mosaik untuk sel (0, 0) ubin tetangga; a=+1 di utara, b=+1 di timur
            R0, C0 = -a * Nn + P, b * Nn + P
            r_a, r_b = max(0, -R0), min(Nn, M - R0)
            c_a, c_b = max(0, -C0), min(Nn, M - C0)
            if r_a >= r_b or c_a >= c_b:
                continue
            with rasterio.open(j) as src:
                if src.width != Nn or src.height != Nn:
                    raise RuntimeError(f"ukuran ubin tak terduga {j}: {src.width}x{src.height}")
                g = round((src.transform.c - (lo + b)) * Nn * 2) / 2   # -0,5 (GLO) atau 0 (FABDEM)
                if geser is None:
                    geser = g
                elif geser != g:
                    raise RuntimeError(f"registrasi piksel beda antarubin di {j}")
                arr = src.read(1, window=Window(c_a, r_a, c_b - c_a, r_b - r_a), masked=True)
            arr = arr.astype(np.float32).filled(np.nan)
            z[R0 + r_a:R0 + r_b, C0 + c_a:C0 + c_b] = arr
    z[~np.isfinite(z)] = np.nan
    if S["laut_nol"]:
        z[z == 0] = np.nan
    z[z < -1000] = np.nan
    return z, (0.5 if geser is None else geser + 0.5)


def kerja_ubin(arg):
    sumber, la, lo, daftar = arg   # daftar: [(kidx, rings, pusat, bbox)]
    S = SUMBER[sumber]
    Nn, P = S["N"], S["penyangga"]
    keluar = os.path.join(S["ubin"], kode_ubin(la, lo) + ".pkl")
    if os.path.exists(keluar):
        return la, lo, "ada", 0.0
    t0 = time.time()
    from rasterio.transform import from_origin
    z, o = _baca_mosaik(sumber, la, lo)
    # o = posisi pusat sel 0 dari tepi barat/utara ubin, dalam sel (GLO 0: pusat tepat di derajat; FABDEM 0,5)
    M = z.shape[0]
    lat_baris = la + 1 - (np.arange(M) - P + o) / Nn
    d = turunan(z, lat_baris, 1 / Nn, 1 / Nn)
    del z
    inti = slice(P, P + Nn)
    d = {k: v[inti, inti] for k, v in d.items() if k != "acc_km2"}
    sah = ~np.isnan(d["z"])
    x_barat, y_utara = lo + (o - 0.5) / Nn, la + 1 - (o - 0.5) / Nn   # tepi sel 0 inti
    hasil, pusat = {}, {}
    for kidx, rings, (px, py), (x0, y0, x1, y1) in daftar:
        c0 = max(0, int(math.floor((x0 - x_barat) * Nn))); c1 = min(Nn, int(math.ceil((x1 - x_barat) * Nn)) + 1)
        r0 = max(0, int(math.floor((y_utara - y1) * Nn))); r1 = min(Nn, int(math.ceil((y_utara - y0) * Nn)) + 1)
        if c0 < c1 and r0 < r1:
            Tw = from_origin(x_barat + c0 / Nn, y_utara - r0 / Nn, 1 / Nn, 1 / Nn)
            m = topeng_poligon(rings, (r1 - r0, c1 - c0), Tw)
            m &= sah[r0:r1, c0:c1]
            if m.any():
                sub = {k: v[r0:r1, c0:c1] for k, v in d.items()}
                hasil[kidx] = ringkas_sel(sub, m)
        # titik berat: sel darat terdekat (radius 20 sel) bila titik berat jatuh di inti ubin ini
        if x_barat <= px < x_barat + 1 and y_utara - 1 < py <= y_utara:
            ci = int((px - x_barat) * Nn); ri = int((y_utara - py) * Nn)
            best = None
            for rad in range(0, 21):
                ra, rb = max(0, ri - rad), min(Nn, ri + rad + 1)
                ca, cb = max(0, ci - rad), min(Nn, ci + rad + 1)
                w = sah[ra:rb, ca:cb]
                if w.any():
                    ii, jj = np.nonzero(w)
                    k = np.argmin((ii + ra - ri) ** 2 + (jj + ca - ci) ** 2)
                    best = (ii[k] + ra, jj[k] + ca, rad)
                    break
            if best:
                r, c, rad = best
                pusat[kidx] = {"jarak_sel": rad, **{k: float(d[k][r, c]) for k in
                               ("z", "lereng", "twi", "hand", "lengkung", "jarak")}}
    info = {"n_darat": int(sah.sum()), "n_alur": int(d["alur"][sah].sum()), "dtk": time.time() - t0}
    tmp = keluar + ".part"
    with open(tmp, "wb") as fh:
        pickle.dump({"versi": VERSI, "hasil": hasil, "pusat": pusat, "info": info}, fh, protocol=4)
    os.replace(tmp, keluar)
    return la, lo, "hitung", info["dtk"]


# ---------------------------------------------------------------- gabung

def persentil(h, e, q):
    tot = h.sum()
    if tot <= 0:
        return None
    cum = np.cumsum(h)
    t = q * tot
    i = int(np.searchsorted(cum, t, side="left"))
    i = min(i, len(h) - 1)
    sebelum = cum[i - 1] if i > 0 else 0
    fr = (t - sebelum) / h[i] if h[i] else 0.0
    return float(e[i] + min(max(fr, 0.0), 1.0) * (e[i + 1] - e[i]))


def _bulat(x, n):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


FITUR = ["elev_p10", "elev_p50", "elev_p90", "relief", "lereng_rata", "lereng_p90", "porsi_landai", "twi_rata",
         "twi_p90", "hand_rata", "hand_p50", "porsi_hand2", "porsi_hand5", "lengkung_rata", "jarak_alur_p50",
         "kerapatan_alur"]


def gabung(parsial):
    """parsial: daftar ringkas_sel untuk satu kecamatan -> fitur."""
    n = sum(p["n"] for p in parsial)
    if n == 0:
        return None
    s = lambda k: sum(p.get(k, 0) for p in parsial)
    h = {}
    for nama, e in BIN.items():
        us = [p["hist"][nama] for p in parsial if nama in p["hist"]]
        if us:
            h[nama] = np.bincount(np.concatenate([u for u, _ in us]), weights=np.concatenate([c for _, c in us]),
                                  minlength=len(e) - 1)
    P = lambda nama, q: persentil(h[nama], BIN[nama], q) if nama in h else None
    p10, p50, p90 = P("elev", .1), P("elev", .5), P("elev", .9)
    nj = s("n_jarak")
    luas = s("luas_km2")
    return {
        "elev_p10": _bulat(p10, 1), "elev_p50": _bulat(p50, 1), "elev_p90": _bulat(p90, 1),
        "relief": _bulat(p90 - p10, 1) if p10 is not None and p90 is not None else None,
        "lereng_rata": _bulat(s("s_lereng") / n, 2), "lereng_p90": _bulat(P("lereng", .9), 2),
        "porsi_landai": _bulat(s("n_landai") / n, 4),
        "twi_rata": _bulat(s("s_twi") / n, 2), "twi_p90": _bulat(P("twi", .9), 2),
        "hand_rata": _bulat(s("s_hand") / n, 2), "hand_p50": _bulat(P("hand", .5), 2),
        "porsi_hand2": _bulat(s("n_hand2") / n, 4), "porsi_hand5": _bulat(s("n_hand5") / n, 4),
        "lengkung_rata": _bulat(s("s_lengkung") / n, 4),
        "jarak_alur_p50": _bulat(P("jarak", .5), 0) if nj else None,
        "kerapatan_alur": _bulat(s("panjang_m") / 1000 / luas, 3) if luas > 0 else None,
        "n_sel": n, "titik_berat": False,
    }


def dari_pusat(c):
    z = c["z"]
    ok = lambda v: v if v is not None and np.isfinite(v) else None
    return {
        "elev_p10": _bulat(z, 1), "elev_p50": _bulat(z, 1), "elev_p90": _bulat(z, 1), "relief": None,
        "lereng_rata": _bulat(c["lereng"], 2), "lereng_p90": _bulat(c["lereng"], 2),
        "porsi_landai": float(c["lereng"] < LANDAI_DERAJAT),
        "twi_rata": _bulat(c["twi"], 2), "twi_p90": _bulat(c["twi"], 2),
        "hand_rata": _bulat(c["hand"], 2), "hand_p50": _bulat(c["hand"], 2),
        "porsi_hand2": float(c["hand"] < 2), "porsi_hand5": float(c["hand"] < 5),
        "lengkung_rata": _bulat(c["lengkung"], 4),
        "jarak_alur_p50": _bulat(ok(c["jarak"]), 0) if ok(c["jarak"]) is not None else None,
        "kerapatan_alur": None, "n_sel": 0, "titik_berat": True, "titik_berat_jarak_sel": c["jarak_sel"],
    }


def main_susun(sumber, jobs):
    from multiprocessing import Pool
    S = SUMBER[sumber]
    Nn = S["N"]
    os.makedirs(S["ubin"], exist_ok=True)
    kunci, kec = kecamatan()
    kid = {k: i for i, k in enumerate(kunci)}
    kp = _kosong_path(sumber)
    kosong = set(map(tuple, json.load(open(kp)))) if os.path.exists(kp) else set()
    _, semua = ubin_perlu(kec)
    belum = [t for t in semua if not os.path.exists(jalur_ubin(sumber, *t)) and t not in kosong]
    if belum:
        print(f"PERINGATAN: {len(belum)} ubin belum diunduh dan bukan laut; jalankan ambil dulu")
        return 1
    inti = sorted(t for t in ubin_inti(kec) if os.path.exists(jalur_ubin(sumber, *t)))
    tugas = []
    for la, lo in inti:
        dl = [(kid[k], v["rings"], v["pusat"], v["bbox"]) for k, v in kec.items()
              if v["bbox"][0] < lo + 1 + 1 / Nn and v["bbox"][2] >= lo - 1 / Nn and v["bbox"][1] < la + 1 + 1 / Nn
              and v["bbox"][3] >= la - 1 / Nn]
        if dl:
            tugas.append((sumber, la, lo, dl))
    print(f"[{sumber}] {len(tugas)} ubin inti berisi kecamatan, {jobs} proses", flush=True)
    t0 = time.time()
    nb()  # kompilasi sekali di induk supaya cache numba siap
    with Pool(jobs, maxtasksperchild=25) as pool:
        for i, (la, lo, st, dt) in enumerate(pool.imap_unordered(kerja_ubin, tugas), 1):
            print(f"  {i}/{len(tugas)} {kode_ubin(la, lo)} {st} {dt:.0f} dtk, total {time.time() - t0:.0f} dtk",
                  flush=True)
    t_hitung = time.time() - t0
    parsial, pusat, info = {}, {}, []
    for _, la, lo, _ in tugas:
        with open(os.path.join(S["ubin"], kode_ubin(la, lo) + ".pkl"), "rb") as fh:
            r = pickle.load(fh)
        for k, v in r["hasil"].items():
            parsial.setdefault(k, []).append(v)
        pusat.update(r["pusat"])
        info.append(r["info"])
    data, n_pusat = {}, 0
    for k in kunci:
        i = kid[k]
        g = gabung(parsial.get(i, []))
        if g is not None and g["n_sel"] >= MIN_SEL:
            data[k] = g
        elif i in pusat and np.isfinite(pusat[i]["z"]):
            data[k] = dari_pusat(pusat[i]); n_pusat += 1
        else:
            data[k] = {f: None for f in FITUR} | {"n_sel": g["n_sel"] if g else 0, "titik_berat": False}
    lengkap = {f: sum(data[k][f] is not None for k in kunci) for f in FITUR}
    ukuran = "90 m" if sumber == "glo90" else "30 m"
    meta = {
        "sumber": S["nama"] + f"; turunan dihitung kw_medan.py dari ubin 1 derajat + penyangga "
                              f"{S['penyangga'] / Nn:.2f} derajat",
        "id_sumber": sumber, "tanggal": time.strftime("%Y-%m-%d"),
        "kecamatan": len(kunci), "ubin_inti": len(tugas), "ubin_laut": len(kosong),
        "sel_darat_inti": int(sum(x["n_darat"] for x in info)), "dtk_hitung_ubin": round(sum(x["dtk"] for x in info)),
        "dtk_jalan": round(t_hitung), "kecamatan_titik_berat": n_pusat, "lengkap": lengkap,
        "konstanta": {"ambang_alur_km2": AMBANG_ALUR_KM2, "lereng_min_rad_twi": LERENG_MIN_RAD,
                      "landai_derajat": LANDAI_DERAJAT, "hand_porsi_m": [2, 5], "eps_isi_m": EPS_ISI,
                      "penyangga_derajat": round(S["penyangga"] / Nn, 3), "sel_per_derajat": Nn,
                      "min_sel": MIN_SEL, "r_bumi_m": R_BUMI},
        "definisi": {
            "elev_p10/p50/p90": f"m dpl (EGM2008), persentil elevasi sel {ukuran} di dalam poligon",
            "relief": "m, elev_p90 - elev_p10",
            "lereng_rata/lereng_p90": "derajat, Horn 3x3, ukuran sel dikoreksi lintang",
            "porsi_landai": "pecahan 0-1 sel dengan lereng < 2 derajat",
            "twi_rata/twi_p90": "ln(a / tan beta), a = luas hulu D8 (m2) / sqrt(dx dy), beta >= 0,001 rad",
            "hand_rata/hand_p50": "m, tinggi di atas sel penguras D8 (alur >= 5 km2 atau muara pantai), dijepit >= 0",
            "porsi_hand2/porsi_hand5": "pecahan 0-1 sel dengan HAND < 2 m / < 5 m",
            "lengkung_rata": "kelengkungan total -100 (z_xx + z_yy), 1/100 m, konvensi ArcGIS: + cembung, - cekung",
            "jarak_alur_p50": "m, median jarak lurus tiap sel ke sel alur (>= 5 km2) terdekat di pulau yang sama; "
                              "null bila pulau tanpa alur",
            "kerapatan_alur": "km panjang alur per km2 luas sel darat kecamatan; 0 = terhitung tanpa alur",
            "n_sel": f"jumlah sel darat {ukuran} di dalam poligon",
            "titik_berat": "true bila < 3 sel: semua fitur dari satu sel darat terdekat titik berat; relief dan "
                           "kerapatan_alur null",
        },
        "catatan": ([
            "GLO-90 adalah DSM: memuat tinggi gedung dan tajuk pohon. Elevasi, lereng, HAND, dan lengkung di kota "
            "dan hutan lebat ikut naik-turun karenanya; tidak dikoreksi.",
            "Laut = nilai tepat 0 di ubin dan ubin 404; sel darat bernilai 0 m ikut terbuang.",
        ] if sumber == "glo90" else [
            "FABDEM membuang gedung dan pohon dari GLO-30 dengan model pembelajaran mesin; galat sisa terbesar di "
            "hutan lebat dan kota padat. Lisensi CC BY-NC-SA: hanya lab, tidak untuk public/.",
            "Laut = nodata berkas, nilai tepat 0, dan ubin yang tidak ada di zip. Ubin V1-2 ternyata tidak memakai "
            "nodata di laut (laut = 0 seperti GLO); bila 0 dipertahankan, laut jadi dataran raksasa yang dihitung "
            "sebagai alur. Sel darat bernilai tepat 0 m ikut terbuang.",
            "Penyangga 0,15 derajat (bukan 0,25) demi memori pada 30 m.",
            "Ambang alur 5 km2 sama dengan glo90, jadi jaringan alur sebanding; kerapatan dan jarak alur pada 30 m "
            "tetap sedikit berbeda karena jalur D8 lebih berliku.",
        ]) + [
            "Danau dan badan air darat tidak disaring (datar, lereng 0, HAND kecil).",
            f"Arah aliran D8 tunggal pada {ukuran}: alur kecil (< 5 km2) dan saluran buatan tidak terwakili; dataran "
            "rata diarahkan oleh Priority-Flood+epsilon, bukan pengamatan.",
            "HAND dihitung per mosaik ubin + penyangga; jalur aliran yang keluar mosaik tanpa bertemu alur memakai "
            "tepi mosaik sebagai penguras.",
            "Persentil dari histogram berwadah (elev 0,5 m, lereng 0,05 derajat, TWI 0,02, HAND 0,05-2 m, jarak "
            "5-500 m), interpolasi linear di dalam wadah.",
            "Sel dihitung bila titik pusatnya di dalam poligon kecamatan; poligon yang tumpang tindih menghitung sel "
            "yang sama di keduanya.",
            "Kecamatan yang seluruh selnya laut/bukan data dan titik beratnya tanpa sel darat dalam 20 sel: semua "
            "fitur null.",
        ],
    }
    os.makedirs(DIR, exist_ok=True)
    with open(S["keluar"], "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "data": data}, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"tulis {S['keluar']}: {len(data)} kecamatan, titik berat {n_pusat}, {time.time() - t0:.0f} dtk")
    print("lengkap per fitur:", lengkap)
    for f in FITUR:
        v = np.array([data[k][f] for k in kunci if data[k][f] is not None], float)
        if v.size:
            print(f"  {f:16s} min {v.min():10.3f}  median {np.median(v):10.3f}  maks {v.max():10.3f}")
    return 0


def main_banding():
    a = json.load(open(SUMBER["glo90"]["keluar"], encoding="utf-8"))["data"]
    b = json.load(open(SUMBER["fabdem"]["keluar"], encoding="utf-8"))["data"]
    print(f"{'fitur':16s} {'n_pasang':>8s} {'med_glo90':>10s} {'med_fabdem':>10s} {'med_beda(f-g)':>13s} {'spearman':>8s}")
    from scipy.stats import spearmanr
    for f in FITUR:
        p = [(a[k][f], b[k][f]) for k in a if k in b and a[k][f] is not None and b[k][f] is not None]
        if not p:
            continue
        g, h = np.array(p, float).T
        print(f"{f:16s} {len(p):8d} {np.median(g):10.3f} {np.median(h):10.3f} {np.median(h - g):13.3f} "
              f"{spearmanr(g, h).statistic:8.3f}")
    return 0


# ---------------------------------------------------------------- uji

def main_uji():
    gagal = []

    def cek(nama, syarat, info=""):
        print(("ok    " if syarat else "GAGAL ") + nama + (f"  [{info}]" if info else ""))
        if not syarat:
            gagal.append(nama)

    for Nn in (1200, 3600):
        d_ = 1 / Nn
        print(f"-- sel {Nn} per derajat")
        # 1. bidang miring 10 derajat ke timur di khatulistiwa
        ny = nx = 60
        lat = np.zeros(ny)
        dx = R_BUMI * math.radians(d_)
        z = np.tile(1000 - np.arange(nx) * dx * math.tan(math.radians(10)), (ny, 1))
        d = turunan(z, lat, d_, d_)
        le = d["lereng"][5:-5, 5:-5]
        cek("lereng bidang miring 10 derajat", np.allclose(le, 10, atol=0.05), f"{le.min():.3f}-{le.max():.3f}")
        lat60 = np.full(ny, 60.0)
        dx60 = R_BUMI * math.cos(math.radians(60)) * math.radians(d_)
        z60 = np.tile(1000 - np.arange(nx) * dx60 * math.tan(math.radians(10)), (ny, 1))
        le60 = turunan(z60, lat60, d_, d_)["lereng"][5:-5, 5:-5]
        cek("lereng dikoreksi lintang (60 derajat)", np.allclose(le60, 10, atol=0.1), f"{le60.mean():.3f}")
        cek("lengkung bidang = 0", np.allclose(d["lengkung"][5:-5, 5:-5], 0, atol=1e-3))

        # 2. lembah V: alur di tengah, mengalir ke selatan; ukuran fisik sama untuk kedua resolusi
        k = Nn // 1200
        ny, nx = 240 * k, 120 * k + 1
        lat = np.zeros(ny)
        dy = R_BUMI * math.radians(d_)
        c = nx // 2
        jj = np.abs(np.arange(nx) - c)[None, :] * dx
        ii = np.arange(ny)[:, None] * dy
        z = 500 + 0.05 * jj - 0.01 * ii
        d = turunan(z, lat, d_, d_)
        tengah = slice(80 * k, 220 * k)
        cek("alur terbentuk di dasar lembah", d["alur"][tengah, c].all(), f"acc dasar {d['acc_km2'][200 * k, c]:.1f} km2")
        cek("HAND 0 di alur", np.all(d["hand"][d["alur"]] == 0))
        h = d["hand"][tengah].mean(axis=0)
        naik = np.all(np.diff(h[c:]) > 0) and np.all(np.diff(h[:c + 1]) < 0)
        cek("HAND naik ke tepi lembah", naik, f"tengah {h[c]:.2f}, tepi {h[0]:.1f} m")
        tepi_harap = 0.05 * c * dx
        cek("HAND tepi ~ beda tinggi lateral", abs(h[0] - tepi_harap) / tepi_harap < 0.05, f"{h[0]:.1f} vs {tepi_harap:.1f}")
        tw = d["twi"][tengah]
        cek("TWI lembah > punggung", tw[:, c].mean() > tw[:, 0].mean() + 3,
            f"lembah {tw[:, c].mean():.2f}, punggung {tw[:, 0].mean():.2f}")
        cek("lengkung lembah negatif (cekung)", d["lengkung"][tengah, c].mean() < 0)
        cek("jarak alur 0 di alur, naik ke tepi",
            d["jarak"][150 * k, c] == 0 and abs(d["jarak"][150 * k, 0] - c * dx) < 1, f"{d['jarak'][150 * k, 0]:.0f} m")

        # 3. cekungan diisi dan tetap mengalir (tidak ada sel terjebak)
        z2 = z.copy()
        z2[150 * k:156 * k, 20 * k:26 * k] -= 30
        d2 = turunan(z2, lat, d_, d_)
        cek("cekungan: HAND dijepit >= 0", np.nanmin(d2["hand"]) >= 0)
        acc_muara = d2["acc_km2"][d2["muara"]].sum()
        total = d2["luas_km2"].sum(dtype=np.float64)
        dalam = d2["muara"][1:-1, 1:-1].sum()
        cek("semua luas bermuara di tepi (tanpa sel buntu)", abs(acc_muara - total) < 1e-4 * total and dalam == 0,
            f"{acc_muara:.3f}/{total:.3f} km2, muara dalam {dalam}")

        # 4. pantai: laut nan di selatan; dataran rendah menguras ke laut, bukan dibanjiri ke tepi
        z3 = 3.0 + (99 - np.arange(100))[:, None] * 0.02 * np.ones((1, 100))
        z3[90:, :] = np.nan
        z3[40:50, 40:50] = 1.0
        d3 = turunan(z3, np.zeros(100), d_, d_)
        cek("laut tetap nan", np.isnan(d3["hand"][95, 50]))
        cek("dataran pantai HAND kecil (laut sebagai penguras)", np.nanmax(d3["hand"][80:90]) < 1.0,
            f"{np.nanmax(d3['hand'][80:90]):.2f}")

    # 4b. dua pulau: pulau kecil tanpa alur -> jarak nan, bukan jarak menyeberang laut
    d_ = 1 / 1200
    z4 = np.full((240, 200), np.nan)
    z4[:, :121] = 500 + 0.05 * np.abs(np.arange(121) - 60)[None, :] * 92.66 - 0.01 * np.arange(240)[:, None] * 92.66
    z4[100:110, 180:190] = 5.0
    d4 = turunan(z4, np.zeros(240), d_, d_)
    cek("pulau tanpa alur: jarak alur nan", np.isnan(d4["jarak"][105, 185]) and np.isfinite(d4["jarak"][150, 10]))

    # 5. topeng poligon genap-ganjil (lubang) dan persentil histogram
    from rasterio.transform import from_origin
    T = from_origin(0, 10, 1, 1)
    luar = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
    lubang = [[3, 3], [7, 3], [7, 7], [3, 7], [3, 3]]
    m = topeng_poligon([luar, lubang], (10, 10), T)
    cek("topeng poligon berlubang", m.sum() == 100 - 16, f"{m.sum()}")
    v = np.linspace(0, 100, 10001)
    u, c = _sparse("elev", v)
    h = np.bincount(u, weights=c, minlength=len(BIN["elev"]) - 1)
    p = persentil(h, BIN["elev"], 0.5)
    cek("persentil histogram ~ median", abs(p - 50) < 0.6, f"{p:.2f}")

    # 6. ringkasan: null bukan 0
    cek("kecamatan tanpa sel -> None", gabung([]) is None)
    d = turunan(500 + 0.05 * np.abs(np.arange(121) - 60)[None, :] * 92.66 - 0.01 * np.arange(240)[:, None] * 92.66,
                np.zeros(240), 1 / 1200, 1 / 1200)
    sel = np.zeros_like(d["alur"]); sel[100:110, 50:70] = True
    g = gabung([ringkas_sel(d, sel)])
    cek("ringkas lembah: kerapatan_alur > 0, porsi_hand2 > 0", g["kerapatan_alur"] > 0 and g["porsi_hand2"] > 0,
        f"kerapatan {g['kerapatan_alur']}, porsi_hand2 {g['porsi_hand2']}")
    cek("relief = p90 - p10", abs(g["relief"] - (g["elev_p90"] - g["elev_p10"])) < 0.11)

    # 7. nama ubin dan zip
    cek("nama ubin", nama_ubin(-1, 100) == "Copernicus_DSM_COG_30_S01_00_E100_00_DEM"
        and nama_ubin(0, 100) == "Copernicus_DSM_COG_30_N00_00_E100_00_DEM" and kode_ubin(-1, 100) == "S01E100")
    cek("zip FABDEM", _kotak_fab(-1, 105) == "S10E100-N00E110_FABDEM_V1-2.zip"
        and _kotak_fab(-11, 95) == "S20E090-S10E100_FABDEM_V1-2.zip"
        and _kotak_fab(5, 140) == "N00E140-N10E150_FABDEM_V1-2.zip")

    print(f"\n{'SEMUA LULUS' if not gagal else 'GAGAL: ' + ', '.join(gagal)}")
    return 1 if gagal else 0


if __name__ == "__main__":
    a = sys.argv[1:] or ["uji"]
    sumber = a[a.index("--sumber") + 1] if "--sumber" in a else "glo90"
    if sumber not in SUMBER:
        print(f"sumber tidak dikenal: {sumber}"); sys.exit(2)
    if a[0] == "ambil":
        sys.exit(ambil_glo() if sumber == "glo90" else ambil_fab())
    if a[0] == "susun":
        j = int(a[a.index("-j") + 1]) if "-j" in a else 4
        sys.exit(main_susun(sumber, j))
    if a[0] == "banding":
        sys.exit(main_banding())
    if a[0] == "uji":
        sys.exit(main_uji())
    print(__doc__)
    sys.exit(2)
