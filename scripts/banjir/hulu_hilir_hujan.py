"""HH-08 (paket hulu-hilir): hujan per DAS untuk satu kejadian, IMERG 30 menit dan CHIRPS v3 harian/bulanan (ALGORITMA 6).

IMERG: OPeNDAP ASCII subset jendela sel 0,1 derajat bbox DAS; `parse` dari scripts/cuaca/imerg.py (dipakai ulang lewat importlib, tidak diubah).
  Koleksi: Final (GPM_3IMERGHH.07) bila daftar folder publik lengkap, kalau tidak Late (HHL), kalau tidak Early (HHE); satu koleksi per hitungan, dicatat.
  Diuji 1 Des 2026: Final hanya sampai 30 Sep 2025 (doy 273); 24-26 Nov 2025 hanya Late dan Early. Butuh EARTHDATA_TOKEN; tanpa token
  bagian IMERG = {"status": "tidak_tersedia"} (BUKAN 0) dan bagian lain jalan. Header Authorization hanya ke *.earthdata.nasa.gov / *.eosdis.nasa.gov.
CHIRPS v3: GeoTIFF global 0,05 derajat (7200 x 2400, lintang 60 LU sampai 60 LS), float32, LZW, satu strip per baris -> HTTP Range per baris
  (+ bukti_das.lzw), hanya baris dan kolom jendela DAS; jeda 2 detik, satu koneksi (HEAD kedua yang terlalu cepat dijawab 429).
  Peringkat: bulan kejadian terhadap bulan sama 1981..Y-1 dari berkas BULANAN (satu baca kecil per tahun). peringkat_3hari dan peringkat_ytd
  butuh berkas HARIAN semua tahun (puluhan ribu bacaan): "belum_dihitung" sampai pemilik menaikkan anggaran (Q9).
Ambang (HIPOTESIS, dikunci di HH-11 sebelum kejadian uji dihitung): bobot sel sah >= 0,8; slot sah >= 95 persen; mulai naik >= 5 mm/jam dua slot berturut-turut (Q10).
Waktu: slot IMERG UTC; keluaran WIB = UTC + 7 jam (uji menolak selisih zona waktu yang salah).
Pakai:  python3 scripts/banjir/hulu_hilir_hujan.py uji"""
import collections, datetime as dt, gzip, http.cookiejar, importlib.util, json, math, os, re, struct, sys, time, urllib.parse, urllib.request

AWAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AWAL)
from umum import MENTAH  # noqa: E402

UA = "poskobanjir/1.0 (+github.com/pangantara/poskokarhutla)"
BASE = "https://gpm1.gesdisc.eosdis.nasa.gov"
HOST_OK = (".earthdata.nasa.gov", ".eosdis.nasa.gov")
KOLEKSI = (("final", "GPM_3IMERGHH.07", "3B-HHR"), ("late", "GPM_3IMERGHHL.07", "3B-HHR-L"), ("early", "GPM_3IMERGHHE.07", "3B-HHR-E"))
LON0, LAT0, RES = -179.95, -89.95, 0.1
WIB = dt.timedelta(hours=7)
BOBOT_SAH, SLOT_SAH, NAIK_MM, NAIK_SLOT = 0.8, 0.95, 5.0, 2
CHIRPS = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/{jenis}"
CH_LON0, CH_LAT0, CH_RES, CH_W, CH_H, CH_NODATA = -180.0, 60.0, 0.05, 7200, 2400, -9999.0
JEDA = 2.0
CACHE = os.path.join(MENTAH, "chirps")


def _imerg():
    s = importlib.util.spec_from_file_location("imerg_hh", os.path.join(AWAL, "../cuaca/imerg.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- IMERG: bagian murni
def wib(utc):
    return utc + WIB


def R_slot(r, w):
    """r {(lat,lon): mm/jam atau None}, w {(lat,lon): km2} -> (R mm/jam atau None, bobot sah / bobot seluruh). Hanya sel ber-r yang masuk."""
    tot = sum(w.values())
    sah = {c: v for c, v in w.items() if r.get(c) is not None}
    bs = sum(sah.values())
    if not sah or tot <= 0:
        return None, 0.0
    return sum(v * r[c] for c, v in sah.items()) / bs, bs / tot


def ringkas_imerg(slot, w, mulai_wib, tersedia, hari=3):
    """slot {awal_utc datetime: {sel: mm/jam}}; w bobot sel; mulai_wib datetime (WIB, tanpa tz); tersedia (awal_utc, akhir_utc) rentang data koleksi.
    Jendela [mulai-3 hari, mulai+3 hari] WIB dipotong ke tersedia. -> dict ALGORITMA 6."""
    j0, j1 = mulai_wib - dt.timedelta(days=hari), mulai_wib + dt.timedelta(days=hari)
    a, b = max(j0, wib(tersedia[0])), min(j1, wib(tersedia[1]) + dt.timedelta(minutes=30))
    ada = []
    t = a
    while t < b:
        ada.append(t)
        t += dt.timedelta(minutes=30)
    seri, sah_n = {}, 0
    for t in ada:
        r = slot.get(t - WIB)
        R, c = R_slot(r, w) if r is not None else (None, 0.0)
        if R is not None and c >= BOBOT_SAH:
            seri[t] = R
            sah_n += 1
    m = len(ada)
    puncak_t = max(seri, key=seri.get) if seri else None
    naik = None
    for t in sorted(seri):
        if all(seri.get(t + dt.timedelta(minutes=30 * k), -1) >= NAIK_MM for k in range(NAIK_SLOT)):
            naik = t
            break
    curah = sum(v / 2 for v in seri.values()) if m and sah_n >= SLOT_SAH * m else None
    puncak_sel = max((v for t in ada if (r := slot.get(t - WIB)) for v in r.values() if v is not None), default=None)
    return {"slot": {"sah": sah_n, "seharusnya": m}, "puncak_mm_jam": None if puncak_t is None else round(seri[puncak_t], 2),
            "puncak_wib": None if puncak_t is None else puncak_t.strftime("%Y-%m-%dT%H:%M"),
            "puncak_sel_mm_jam": None if puncak_sel is None else round(puncak_sel, 2),
            "mulai_naik_wib": None if naik is None else naik.strftime("%Y-%m-%dT%H:%M"),
            "curah_jendela_mm": None if curah is None else round(curah, 1),
            "catatan_curah": None if curah is not None else f"tidak lengkap {sah_n} dari {m} slot",
            "jendela_wib": [a.strftime("%Y-%m-%dT%H:%M"), b.strftime("%Y-%m-%dT%H:%M")]}


# ---------------------------------------------------------------- IMERG: jaringan
def _opener(token):
    class Teruskan(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            r = super().redirect_request(req, fp, code, msg, headers, newurl)
            if r and not (urllib.parse.urlsplit(newurl).hostname or "").endswith(HOST_OK):
                r.headers.pop("Authorization", None)
            return r
    op = urllib.request.build_opener(Teruskan, urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = [("User-Agent", UA)]

    def ambil(url, coba=3):
        for n in range(coba):
            try:
                return op.open(urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"}), timeout=180).read().decode("utf-8", "replace")
            except Exception:
                if n == coba - 1:
                    raise
                time.sleep(10 * (n + 1))
    return ambil


def _publik(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "replace")


def daftar_slot(kol, awalan, hari, publik=_publik):
    """daftar folder publik satu hari UTC -> {awal_utc: nama}; folder tak ada (404) -> {}"""
    u = f"{BASE}/data/GPM_L3/{kol}/{hari:%Y}/{hari.timetuple().tm_yday:03d}/"
    try:
        html = publik(u)
    except Exception:
        return {}
    pola = re.escape(awalan) + r"\.MS\.MRG\.3IMERG\.(\d{8})-S(\d{6})-E\d{6}\.\d{4}\.V07[A-Z]\.HDF5"
    return {dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S"): m.group(0) for m in re.finditer(pola, html)}


def pilih_koleksi(hari_utc, publik=_publik):
    """hari_utc [date,...] -> (jenis, kol, {awal_utc: nama}) koleksi pertama yang lengkap (>= 95 persen slot hari penuh) atau None"""
    for jenis, kol, awalan in KOLEKSI:
        semua = {}
        for h in hari_utc:
            semua.update(daftar_slot(kol, awalan, h, publik))
        if len(semua) >= SLOT_SAH * 48 * len(hari_utc):
            return jenis, kol, semua
    return None


def imerg_das(bobot, bbox, mulai_wib, token=None, hari=3, publik=_publik):
    """bobot {(lat,lon): km2} sel 0,1 derajat (bukti_das.iris_sel(garis, sel=0.1)); bbox (lon0, lat0, lon1, lat1).
    Tanpa token -> status tidak_tersedia (bukan 0). Cache baris slot di data/raw/banjir/imerg_dap/ ditambahkan saat dipakai (HH-06)."""
    if not token:
        return {"status": "tidak_tersedia", "alasan": "EARTHDATA_TOKEN tidak ada; IMERG tidak dibaca"}
    imerg = _imerg()
    awal, akhir = mulai_wib - dt.timedelta(days=hari) - WIB, mulai_wib + dt.timedelta(days=hari) - WIB
    hari_utc = [(awal + dt.timedelta(days=k)).date() for k in range((akhir.date() - awal.date()).days + 1)]
    pil = pilih_koleksi(hari_utc, publik)
    if pil is None:
        return {"status": "tidak_tersedia", "alasan": "tidak ada koleksi IMERG 30 menit yang lengkap untuk jendela ini"}
    jenis, kol, nama = pil
    i0, i1 = int((bbox[0] - LON0) / RES + 1e-9), int((bbox[2] - LON0) / RES + 1e-9)
    j0, j1 = int((bbox[1] - LAT0) / RES + 1e-9), int((bbox[3] - LAT0) / RES + 1e-9)
    q = f"precipitation[0:0][{i0}:{i1}][{j0}:{j1}]"
    ambil = _opener(token)
    slot = {}
    for t, n in sorted(nama.items()):
        if not (awal - dt.timedelta(minutes=30) <= t <= akhir):
            continue
        u = f"{BASE}/opendap/GPM_L3/{kol}/{t:%Y}/{t.timetuple().tm_yday:03d}/{n}.ascii?" + urllib.parse.quote(q, safe=":")
        try:
            v = imerg.parse(ambil(u))
        except Exception as x:
            print(f"  {n}: {x}", file=sys.stderr)
            continue
        slot[t] = {(round(LAT0 + RES * (j0 + j), 2), round(LON0 + RES * (i0 + i), 2)): val for (i, j), val in v.items()}
    r = ringkas_imerg(slot, bobot, mulai_wib, (min(nama), max(nama)), hari)
    r.update(status="ok", koleksi=jenis, kol=kol, berkas_dibaca=len(slot))
    return r


# ---------------------------------------------------------------- CHIRPS
def _rng(url, a, b, coba=4):
    for i in range(coba):
        try:
            h = {"User-Agent": UA, "Range": f"bytes={a}-{b}"}
            return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90).read()
        except Exception:
            if i == coba - 1:
                raise
            time.sleep(JEDA * (i + 1))


class Chirps:
    """satu GeoTIFF CHIRPS (strip 1 baris, LZW, float32); `rng(url, a, b)` dapat diganti untuk uji. Pembacaan berjeda `jeda` detik."""

    def __init__(self, url, rng=None, jeda=JEDA):
        self.url, self.rng, self.jeda = url, rng or _rng, jeda
        self.byte = self.n = 0
        kepala = self._r(0, 15)
        assert kepala[:4] == b"II*\x00", f"{url}: bukan TIFF klasik little-endian"
        o = struct.unpack("<I", kepala[4:8])[0]
        b = self._r(o, o + 20000)
        tg = {}
        for j in range(struct.unpack("<H", b[:2])[0]):
            t, ty, c, v = struct.unpack("<HHII", b[2 + 12 * j:14 + 12 * j])
            tg[t] = (ty, c, v)
        assert tg[259][2] == 5 and tg[339][2] == 3 and tg[258][2] == 32 and tg[256][2] == CH_W and tg[257][2] == CH_H, f"{url}: struktur tak terduga {tg}"
        assert tg[273][1] == CH_H and tg[279][1] == CH_H and not 317 in tg, f"{url}: bukan satu strip per baris tanpa prediktor"
        for t in (273, 279):
            assert o <= tg[t][2] and tg[t][2] + 4 * CH_H <= o + len(b), f"{url}: larik strip di luar bacaan {o}+{len(b)}"
        self.off = struct.unpack(f"<{CH_H}I", b[tg[273][2] - o:tg[273][2] - o + 4 * CH_H])
        self.cnt = struct.unpack(f"<{CH_H}I", b[tg[279][2] - o:tg[279][2] - o + 4 * CH_H])

    def _r(self, a, b):
        time.sleep(self.jeda)
        d = self.rng(self.url, a, b)
        self.n += 1
        self.byte += len(d)
        return d

    def jendela(self, bbox):
        """bbox (lon0, lat0, lon1, lat1) -> {(lat_pusat, lon_pusat): mm atau None}; nodata (-9999) = None"""
        from bukti_das import lzw
        c0, c1 = int((bbox[0] - CH_LON0) / CH_RES), int((bbox[2] - CH_LON0) / CH_RES)
        r0, r1 = int((CH_LAT0 - bbox[3]) / CH_RES), int((CH_LAT0 - bbox[1]) / CH_RES)
        a, b = self.off[r0], self.off[r1] + self.cnt[r1]
        kont = all(self.off[r + 1] == self.off[r] + self.cnt[r] for r in range(r0, r1))
        if kont and b - a <= 8_000_000:
            raw = self._r(a, b - 1)
            baris = {r: lzw(raw[self.off[r] - a:self.off[r] - a + self.cnt[r]]) for r in range(r0, r1 + 1)}
        else:
            baris = {r: lzw(self._r(self.off[r], self.off[r] + self.cnt[r] - 1)) for r in range(r0, r1 + 1)}
        out = {}
        for r, d in baris.items():
            assert len(d) == 4 * CH_W, f"baris {r}: {len(d)} byte"
            v = struct.unpack(f"<{c1 - c0 + 1}f", d[4 * c0:4 * (c1 + 1)])
            for k, x in enumerate(v):
                out[(round(CH_LAT0 - (r + .5) * CH_RES, 3), round(CH_LON0 + (c0 + k + .5) * CH_RES, 3))] = None if x == CH_NODATA else x
        return out


def rata_das(nilai, w):
    """nilai {sel: mm atau None}, w {sel: km2} -> rata berbobot atas sel ber-nilai, atau None"""
    sah = {c: v for c, v in w.items() if nilai.get(c) is not None}
    return None if not sah else sum(v * nilai[c] for c, v in sah.items()) / sum(sah.values())


def tiga_hari_terbesar(harian, dari, sampai):
    """harian {date: mm}; tiga hari berurutan dengan total terbesar yang seluruhnya di [dari, sampai] -> (total, awal date) atau None"""
    best = None
    d = dari
    while d + dt.timedelta(days=2) <= sampai:
        v = [harian.get(d + dt.timedelta(days=k)) for k in range(3)]
        if None not in v and (best is None or sum(v) > best[0]):
            best = (sum(v), d)
        d += dt.timedelta(days=1)
    return best


def peringkat(nilai, lain):
    """nilai kejadian lawan daftar nilai tahun-tahun sebelumnya `lain` (None dibuang) -> {"k", "n", "teks"}; k = 1 + jumlah yang lebih besar"""
    ada = [v for v in lain if v is not None]
    if not ada or nilai is None:
        return {"status": "belum_dihitung", "n": len(ada)}
    k = 1 + sum(1 for v in ada if v > nilai)
    return {"k": k, "n": len(ada), "teks": f"tertinggi dari {len(ada)} tahun" if k == 1 else f"peringkat {k} dari {len(ada)} tahun"}


def url_harian(d):
    return CHIRPS.format(jenis=f"daily/final/sat/{d:%Y}") + f"/chirps-v3.0.sat.{d:%Y.%m.%d}.tif"


def url_bulanan(y, m):
    return CHIRPS.format(jenis="monthly/global/tifs") + f"/chirps-v3.0.{y}.{m:02d}.tif"


def chirps_das(bobot, bbox, mulai_wib, tahun_dasar=1981, bandingkan=True, buka=Chirps, hari=7, depan=3):
    """bobot {(lat,lon): km2} sel 0,05 (iris_sel(sel=0.05)). Jendela kejadian [mulai-7, mulai+3] (WIB, tanggal).
    -> t3 mm (tiga hari berurutan terbesar), tanggal awal, peringkat_bulan; peringkat_3hari dan peringkat_ytd 'belum_dihitung' (Q9)."""
    mulai = mulai_wib.date()
    harian = {}
    for k in range(-hari, depan + 1):
        d = mulai + dt.timedelta(days=k)
        harian[d] = rata_das(buka(url_harian(d)).jendela(bbox), bobot)
    t3 = tiga_hari_terbesar(harian, mulai - dt.timedelta(days=hari), mulai + dt.timedelta(days=depan))
    out = {"status": "ok" if t3 else "tidak_tersedia", "t3_mm": None if not t3 else round(t3[0], 1),
           "t3_awal": None if not t3 else t3[1].isoformat(), "harian_mm": {d.isoformat(): None if v is None else round(v, 1) for d, v in sorted(harian.items())}}
    if bandingkan:
        total = lambda y: rata_das(buka(url_bulanan(y, mulai.month)).jendela(bbox), bobot)
        sekarang = total(mulai.year)
        out["peringkat_bulan"] = peringkat(sekarang, [total(y) for y in range(tahun_dasar, mulai.year)])
        out["bulan_mm"] = None if sekarang is None else round(sekarang, 1)
    out["peringkat_3hari"] = out["peringkat_ytd"] = {"status": "belum_dihitung", "alasan": "butuh berkas harian semua tahun 1981 sampai tahun sebelum kejadian (puluhan ribu bacaan); menunggu anggaran dari pemilik (Q9)"}
    return out


# ---------------------------------------------------------------- uji (luring)
def uji():
    import bukti_das as B
    T = lambda s: dt.datetime.fromisoformat(s)
    w = {(0.0, 0.0): 3.0, (0.0, 0.1): 1.0}
    assert R_slot({(0.0, 0.0): 4.0, (0.0, 0.1): None}, w) == (4.0, 0.75) and R_slot({}, w) == (None, 0.0), "R_slot: sel kosong tak dihitung 0"
    assert abs(R_slot({(0.0, 0.0): 4.0, (0.0, 0.1): 8.0}, w)[0] - 5.0) < 1e-9, "R_slot rata berbobot"
    # kejadian sintetis: mulai 25 Nov 2025 00:00 WIB; hujan 6 mm/jam mulai 21:00 UTC (04:00 WIB 26 Nov) dua slot, puncak 35 pukul 21:30 UTC = 04:30 WIB
    mulai = T("2025-11-25T00:00")
    a, b = T("2025-11-21T17:00") - dt.timedelta(0), T("2025-11-28T17:00")
    slot, t = {}, T("2025-11-21T17:00")
    while t <= T("2025-11-28T16:30"):
        slot[t] = {(0.0, 0.0): 0.2, (0.0, 0.1): 0.2}
        t += dt.timedelta(minutes=30)
    slot[T("2025-11-25T21:00")] = {(0.0, 0.0): 6.0, (0.0, 0.1): 6.0}
    slot[T("2025-11-25T21:30")] = {(0.0, 0.0): 35.0, (0.0, 0.1): 35.0}
    slot[T("2025-11-25T22:00")] = {(0.0, 0.0): 10.0, (0.0, 0.1): 10.0}
    r = ringkas_imerg(slot, w, mulai, (T("2025-11-21T17:00"), T("2025-11-28T16:30")))
    assert r["puncak_wib"] == "2025-11-26T04:30" and r["puncak_mm_jam"] == 35.0, f"zona waktu: {r['puncak_wib']}"
    assert r["mulai_naik_wib"] == "2025-11-26T04:00", r["mulai_naik_wib"]
    assert r["slot"]["sah"] == r["slot"]["seharusnya"] == 288 and r["curah_jendela_mm"] is not None
    # tiap slot ke-11 hilang (9 persen > 5 persen) -> "tidak lengkap n dari m slot"
    bolong = {k: v for i, (k, v) in enumerate(slot.items()) if i % 11 != 0}
    r2 = ringkas_imerg(bolong, w, mulai, (T("2025-11-21T17:00"), T("2025-11-28T16:30")))
    assert r2["curah_jendela_mm"] is None and "tidak lengkap" in r2["catatan_curah"] and r2["slot"]["sah"] < r2["slot"]["seharusnya"], r2
    # bobot sel sah < 0,8 -> slot tidak sah
    sedikit = {k: {(0.0, 0.0): v[(0.0, 0.0)], (0.0, 0.1): None} for k, v in slot.items()}
    assert ringkas_imerg(sedikit, w, mulai, (T("2025-11-21T17:00"), T("2025-11-28T16:30")))["slot"]["sah"] == 0, "bobot sah 0,75 < 0,8"
    # jendela dipotong ke ketersediaan data
    assert ringkas_imerg(slot, w, mulai, (T("2025-11-24T17:00"), T("2025-11-27T16:30")))["slot"]["seharusnya"] == 144
    assert imerg_das({}, (0, 0, 1, 1), mulai, token=None)["status"] == "tidak_tersedia", "tanpa token bukan 0"
    # pilih_koleksi dengan daftar folder palsu: Final kosong -> Late
    def palsu(u):
        if "GPM_3IMERGHH.07" in u:
            raise OSError("404")
        d = re.search(r"/(\d{4})/(\d{3})/", u)
        tgl = dt.datetime.strptime(d.group(1) + d.group(2), "%Y%j")
        return "".join(f'<a href="x">3B-HHR-L.MS.MRG.3IMERG.{tgl:%Y%m%d}-S{(i * 30) // 60:02d}{(i * 30) % 60:02d}00-E000000.0000.V07B.HDF5</a>' for i in range(48))
    pk = pilih_koleksi([dt.date(2025, 11, 25), dt.date(2025, 11, 26)], palsu)
    assert pk[0] == "late" and len(pk[2]) == 96, pk[0]
    # CHIRPS: berkas sintetis 7200 x 2400 dengan strip LZW; baca jendela lewat Range palsu
    def nilai(r, c):
        return -9999.0 if (r + c) % 97 == 0 else ((r * 3 + c) % 50) / 2
    ruang, off, cnt = bytearray(), [], []
    base = 8
    ruang += b"\0" * base
    for r in range(CH_H):
        s = B.lzw_enkode(struct.pack(f"<{CH_W}f", *[nilai(r, c) for c in range(CH_W)])) if 1100 <= r <= 1115 else b"\0"
        off.append(len(ruang))
        cnt.append(len(s))
        ruang += s
    ifd_o = len(ruang)
    ent = [(256, 3, 1, CH_W), (257, 3, 1, CH_H), (258, 3, 1, 32), (259, 3, 1, 5), (273, 4, CH_H, 0), (279, 4, CH_H, 0), (339, 3, 1, 3)]
    ifd_len = 2 + 12 * len(ent) + 4
    a_off, a_cnt = ifd_o + ifd_len, ifd_o + ifd_len + 4 * CH_H
    ent = [(t, ty, c, a_off if t == 273 else a_cnt if t == 279 else v) for t, ty, c, v in ent]
    ruang += struct.pack("<H", len(ent)) + b"".join(struct.pack("<HHII", *e) for e in ent) + struct.pack("<I", 0)
    ruang += struct.pack(f"<{CH_H}I", *off) + struct.pack(f"<{CH_H}I", *cnt)
    ruang[0:8] = b"II*\x00" + struct.pack("<I", ifd_o)
    fake = lambda url, a, b: bytes(ruang[a:b + 1])
    ch = Chirps("x://y", rng=fake, jeda=0)
    lat_t, lon_t = CH_LAT0 - 1105.5 * CH_RES, CH_LON0 + 5000.5 * CH_RES    # sel pusat baris 1105 kolom 5000
    jw = ch.jendela((lon_t - 0.06, lat_t - 0.06, lon_t + 0.06, lat_t + 0.06))
    r0 = int((CH_LAT0 - (lat_t + 0.06)) / CH_RES)
    c0 = int((lon_t - 0.06 - CH_LON0) / CH_RES)
    assert abs(jw[(round(CH_LAT0 - (1105 + .5) * CH_RES, 3), round(CH_LON0 + (5000 + .5) * CH_RES, 3))] - nilai(1105, 5000)) < 1e-6 if nilai(1105, 5000) != -9999.0 else True
    kosong = [k for k, v in jw.items() if v is None]
    assert all((int(round((CH_LAT0 - k[0]) / CH_RES - .5)) + int(round((k[1] - CH_LON0) / CH_RES - .5))) % 97 == 0 for k in kosong), "nodata harus None"
    assert len(jw) >= 4 and ch.n >= 2, (len(jw), ch.n)
    # bobot dan agregasi: sel None tak dihitung
    assert rata_das({(0, 0): 10.0, (0, 1): None}, {(0, 0): 1.0, (0, 1): 9.0}) == 10.0 and rata_das({}, {(0, 0): 1.0}) is None
    h = {dt.date(2025, 11, 20 + k): v for k, v in enumerate([1, 2, 30, 40, 50, 1, 1])}
    assert tiga_hari_terbesar(h, dt.date(2025, 11, 20), dt.date(2025, 11, 26)) == (120, dt.date(2025, 11, 22))
    assert peringkat(10.0, [1.0, 20.0, None, 30.0, 5.0]) == {"k": 3, "n": 4, "teks": "peringkat 3 dari 4 tahun"} and peringkat(99.0, [1.0])["teks"] == "tertinggi dari 1 tahun"
    assert peringkat(5.0, [None])["status"] == "belum_dihitung" and peringkat(None, [1.0])["status"] == "belum_dihitung"
    assert url_harian(dt.date(2025, 11, 26)).endswith("/daily/final/sat/2025/chirps-v3.0.sat.2025.11.26.tif") and url_bulanan(2025, 11).endswith("/monthly/global/tifs/chirps-v3.0.2025.11.tif")
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["uji"]:
        uji()
    else:
        print(__doc__)
