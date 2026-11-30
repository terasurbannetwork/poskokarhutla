"""Peluang banjir harian per kecamatan dari hujan CHIRPS dan kondisi medan (lab). Protokol: scripts/banjir/PRAREG-HARIAN.md.

Hanya untuk riset lokal, memakai venv berpustaka (numpy, scipy, scikit-learn, xgboost, shapely); bukan untuk Actions.
Pakai (dengan PYTHONUTF8=1, python -I):
  kw_harian.py uji      # swauji luring, data mainan, tanpa label nyata
  kw_harian.py rakit    # tabel kecamatan-hari 2016-2025 -> data/raw/banjir/kerawanan/harian/ (dapat dilanjut)
  kw_harian.py sidik    # catat sha PRAREG, kode, meta rakit, label -> kw_harian.sidik
  kw_harian.py buka     # SEKALI: latih, nilai, vonis -> hasil_harian.json + harian_kurva.json
`rakit` tidak menghitung ukuran apa pun dengan label 2022-2025 (hanya mencetak jumlah label per tahun).
"""
import hashlib, json, math, os, sys, time
from datetime import date, timedelta

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kw_model import BENIH, LIPAT, ULANG, auc, lipatan, matriks, reliabilitas, sha  # noqa: E402

AKAR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AQ = os.path.join(AKAR, "data/raw/banjir/kerawanan")
CHIRPS = os.path.join(AQ, "chirps")
HARIAN = os.path.join(AQ, "harian")
LABEL = os.path.join(AKAR, "data/raw/banjir/label_kec/label_kec.json")
GABUNG = os.path.join(AQ, "fitur_gabung.json")
FHUJAN = os.path.join(AQ, "fitur_hujan.json")
HERE = os.path.dirname(os.path.abspath(__file__))
PRAREG = os.path.join(HERE, "PRAREG-HARIAN.md")
SIDIK = os.path.join(HERE, "kw_harian.sidik")
MULAI = os.path.join(HERE, "kw_harian.mulai")
META = os.path.join(HARIAN, "meta.json")
HASIL = os.path.join(AQ, "hasil_harian.json")
KURVA = os.path.join(AQ, "harian_kurva.json")

TGL0 = date(2016, 1, 1)
TGL_UJI = date(2022, 1, 1)
TGL_AKHIR = date(2025, 12, 31)
N_HARI = (TGL_AKHIR - TGL0).days + 1              # 3653
IDX_UJI = (TGL_UJI - TGL0).days                   # 2192: kolom pertama tahun uji
TAHUN_RAKIT = list(range(2015, 2026))             # 2015 hanya untuk jendela mundur 30 hari
SAH_MIN = 0.9
FRAC_NEG = 0.03
ALFA = 0.05 / 4                                   # selang dua sisi 98,75% (Bonferroni 4 perbandingan)
LAJU = (("Waspada", 0.30), ("Siaga", 0.025), ("Awas", 0.0015))
NAMA_HUJAN = ["r1", "r3", "r7", "r30", "r1_rel", "r3_rel", "bulan_sin", "bulan_cos"]
BIN_R3 = [10, 25, 50, 75, 100, 150, 200, 300]     # batas dalam; 9 kotak
BIN_KEC = [10, 25, 50, 100, 150, 200]             # kurva per kecamatan; 7 kotak
TINGKAT_R3 = [25, 50, 100, 150, 200]
MODEL = ["XGB_H", "LR_H", "B_hujan", "B_klim", "B_klim_hujan"]
LANTAI_KLIM = 1e-4                                # 1 kejadian per 10.000 hari


# ======================================================================== hujan: bobot, deret, jendela
def bobot_kec(geoms, kunci, lat, lon, sah, res=0.25, tetangga=0.25):
    """Matriks jarang (kecamatan x sel) bobot luas irisan sel sah; logika sama dengan kw_hujan.agregasi
    (luas derajat x cos lintang; tanpa irisan sah -> sel sah terdekat <= radius tetangga; selain itu baris kosong)."""
    import scipy.sparse as sp
    from shapely.geometry import Point, box
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    h, nlon = res / 2, len(lon)
    r, c, v, tanda = [], [], [], []
    for ki, k in enumerate(kunci):
        g = geoms[k]
        x0, y0, x1, y1 = g.bounds
        ii = np.where((lat + h > y0) & (lat - h < y1))[0]
        jj = np.where((lon + h > x0) & (lon - h < x1))[0]
        sel = []
        for i in ii:
            cs = math.cos(math.radians(lat[i]))
            for j in jj:
                if not sah[i, j]:
                    continue
                a = g.intersection(box(lon[j] - h, lat[i] - h, lon[j] + h, lat[i] + h)).area * cs
                if a > 0:
                    sel.append((i * nlon + j, a))
        t = "irisan"
        if not sel:
            i2 = np.where((lat > y0 - tetangga - h) & (lat < y1 + tetangga + h))[0]
            j2 = np.where((lon > x0 - tetangga - h) & (lon < x1 + tetangga + h))[0]
            calon = [(g.distance(Point(lon[j], lat[i])), i, j) for i in i2 for j in j2 if sah[i, j]]
            calon = [x for x in calon if x[0] <= tetangga + 1e-9]
            if calon:
                _, i, j = min(calon)
                sel, t = [(i * nlon + j, 1.0)], "tetangga"
            else:
                t = "kosong"
        for cell, a in sel:
            r.append(ki); c.append(cell); v.append(a)
        tanda.append(t)
    W = sp.csr_matrix((v, (r, c)), shape=(len(kunci), len(lat) * nlon))
    return W, tanda


def kec_harian(W, P2d):
    """P2d (hari, sel) mm dengan NaN. -> (kecamatan, hari) float32: rata-rata berbobot luas atas sel yang bernilai hari itu;
    tidak ada sel bernilai -> NaN (bukan 0)."""
    valid = ~np.isnan(P2d)
    num = W @ np.where(valid, P2d, 0.0).T.astype("float64")
    den = W @ valid.T.astype("float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)
    return out.astype("float32")


def gulir(x, w, blok=1000):
    """Jumlah w hari bergulir (jendela berakhir di hari ini) per baris; NaN bila ada NaN di jendela atau < w hari."""
    n, T = x.shape
    out = np.full((n, T), np.nan, dtype="float32")
    if T < w:
        return out
    for a in range(0, n, blok):
        b = min(n, a + blok)
        z = x[a:b].astype("float64")
        bad = np.isnan(z)
        nol = np.zeros((b - a, 1))
        cs = np.concatenate([nol, np.cumsum(np.where(bad, 0.0, z), axis=1)], axis=1)
        cb = np.concatenate([nol, np.cumsum(bad, axis=1)], axis=1)
        s = cs[:, w:] - cs[:, :-w]
        s = np.where((cb[:, w:] - cb[:, :-w]) > 0, np.nan, np.maximum(s, 0.0))
        out[a:b, w - 1:] = s
    return out


def jendela_hujan(r1_tahunan):
    """r1_tahunan: daftar (kecamatan, hari) per tahun berurutan (mulai tahun jendela mundur). -> r1, r3, r7, r30 utuh."""
    r1 = np.concatenate(r1_tahunan, axis=1)
    return r1, gulir(r1, 3), gulir(r1, 7), gulir(r1, 30)


def fitur_rel(r, penyebut):
    """r / penyebut kecamatan; penyebut kosong atau <= 0 -> NaN."""
    p = np.asarray(penyebut, "float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(p > 0, np.asarray(r, "float64") / np.where(p > 0, p, 1.0), np.nan).astype("float32")


# ======================================================================== label, klimatologi, sampel
def bangun_label(kec_lab, kunci, tgl0, n_hari):
    """-> Y (kecamatan, hari) uint8, Ypm (kejadian di d-1, d, atau d+1). Tanggal di luar rentang diabaikan."""
    idx = {k: i for i, k in enumerate(kunci)}
    Y = np.zeros((len(kunci), n_hari), np.uint8)
    for k, d in kec_lab.items():
        i = idx.get(k)
        if i is None:
            continue
        for t in d.get("tanggal") or []:
            o = date.fromisoformat(t).toordinal() - tgl0.toordinal()
            if 0 <= o < n_hari:
                Y[i, o] = 1
    Ypm = Y.copy()
    Ypm[:, 1:] |= Y[:, :-1]
    Ypm[:, :-1] |= Y[:, 1:]
    return Y, Ypm


def klim(Y, bulan, kolom_latih):
    """B_klim (kecamatan, 12): frekuensi kejadian kecamatan di bulan m pada kolom latih + 1 per 10.000 hari."""
    out = np.zeros((Y.shape[0], 12))
    for m in range(1, 13):
        c = kolom_latih & (bulan == m)
        n = int(c.sum())
        out[:, m - 1] = (Y[:, c].sum(1) / n if n else 0.0) + LANTAI_KLIM
    return out


def sampel_latih(Y, valid, U, kidx, n_latih, frac=FRAC_NEG):
    """Semua kecamatan-hari positif ditambah negatif terpilih (U < frac) dari kecamatan kidx, kolom < n_latih saja.
    -> (kec, hari, y, bobot): bobot negatif 1/frac."""
    Yt, v, u = Y[kidx, :n_latih], valid[kidx, :n_latih], U[kidx, :n_latih]
    m = (v & (Yt == 1)) | (v & (Yt == 0) & (u < frac))
    i, t = np.nonzero(m)
    y = Yt[i, t].astype(int)
    return kidx[i], t, y, np.where(y == 1, 1.0, 1.0 / frac)


def ambang_dari(skor_latih, laju=LAJU):
    """Ambang peluang agar laju alarm pada skor latih = laju tiap tingkat (skor >= ambang)."""
    s = np.asarray(skor_latih)
    return {n: float(np.quantile(s, 1 - r)) for n, r in laju}


def tabel_alarm(s, y, ypm, thr):
    out = {}
    npos, npm = int(y.sum()), int(ypm.sum())
    for n, t in thr.items():
        a = s >= t
        na = int(a.sum())
        h, hp = int(y[a].sum()), int(ypm[a].sum())
        out[n] = {"ambang": float(t), "n_alarm": na, "laju_alarm": round(na / len(s), 5), "kejadian_tertangkap": h,
                  "kejadian_total": npos, "recall": round(h / npos, 4) if npos else None,
                  "porsi_alarm_tanpa_kejadian_tercatat": round(1 - h / na, 4) if na else None,
                  "kepekaan_pm1": {"tertangkap": hp, "total": npm, "recall": round(hp / npm, 4) if npm else None,
                                   "porsi_alarm_tanpa_kejadian": round(1 - hp / na, 4) if na else None}}
    return out


# ======================================================================== peringkat berbasis hitungan per provinsi
class Peringkat:
    """AP dan AUC (seri dihitung sebagai ambang sama, seperti average_precision_score) yang dapat dihitung ulang cepat
    untuk pengali provinsi m (bootstrap blok): tiap positif menyimpan jumlah positif dan negatif per provinsi yang
    skornya >= miliknya, serta jumlah negatif yang seri."""

    def __init__(self, s, y, prov, P):
        s = np.asarray(s, "float32"); y = np.asarray(y).astype(bool); prov = np.asarray(prov)
        self.P = P
        pos = np.flatnonzero(y)
        sp_, self.pp = s[pos], prov[pos]
        self.N1 = np.bincount(prov[y], minlength=P).astype("float64")
        self.N0 = np.bincount(prov[~y], minlength=P).astype("float64")
        self.ge = np.zeros((len(pos), P)); self.tie = np.zeros((len(pos), P)); self.pge = np.zeros((len(pos), P))
        for p in range(P):
            neg = np.sort(s[(~y) & (prov == p)])
            ps = np.sort(s[y & (prov == p)])
            ke = np.searchsorted(neg, sp_, "left"); kg = np.searchsorted(neg, sp_, "right")
            self.ge[:, p] = len(neg) - ke
            self.tie[:, p] = kg - ke
            self.pge[:, p] = len(ps) - np.searchsorted(ps, sp_, "left")

    def ap(self, m):
        m = np.asarray(m, "float64")
        tp, fp = self.pge @ m, self.ge @ m
        w = m[self.pp]
        if w.sum() == 0:
            return float("nan")
        return float((w * tp / np.maximum(tp + fp, 1e-12)).sum() / w.sum())

    def auc(self, m):
        m = np.asarray(m, "float64")
        n1, n0 = self.N1 @ m, self.N0 @ m
        if n1 == 0 or n0 == 0:
            return float("nan")
        w = m[self.pp]
        bawah = n0 - self.ge @ m + 0.5 * (self.tie @ m)
        return float((w * bawah).sum() / (n1 * n0))


def pengali(P, ulang=ULANG, benih=BENIH):
    """Pengali provinsi tiap ulangan (resampel P provinsi dengan pengembalian); sama untuk semua model (berpasangan)."""
    rng = np.random.default_rng(benih)
    return np.array([np.bincount(rng.integers(0, P, P), minlength=P) for _ in range(ulang)], "float64")


def selang(reps, alfa=ALFA):
    r = np.asarray(reps, float)
    r = r[~np.isnan(r)]
    return [round(float(np.quantile(r, alfa / 2)), 5), round(float(np.quantile(r, 1 - alfa / 2)), 5)]


def vonis(selisih_hujan, selisih_klim):
    """VH: batas bawah selang kedua selisih AP > 0."""
    return bool(selang(selisih_hujan)[0] > 0 and selang(selisih_klim)[0] > 0)


def brier_prov(p, y, prov, P):
    d = (np.asarray(p, "float64") - y) ** 2
    return np.bincount(prov, weights=d, minlength=P), np.bincount(prov, minlength=P).astype("float64")


# ======================================================================== model
class LRH:
    def fit(self, X, y, w):
        from sklearn.linear_model import LogisticRegression
        neg = y == 0
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore", RuntimeWarning)
            self.med = np.nanmedian(X[neg], axis=0)
        self.med = np.where(np.isnan(self.med), 0.0, self.med)
        A = np.where(np.isnan(X), self.med, X).astype("float64")
        self.m = np.average(A, axis=0, weights=w)
        self.s = np.sqrt(np.average((A - self.m) ** 2, axis=0, weights=w))
        self.s = np.where(self.s < 1e-9, 1.0, self.s)
        self.lr = LogisticRegression(C=1.0, max_iter=5000).fit((A - self.m) / self.s, y, sample_weight=w)
        return self

    def predict(self, X):
        A = np.where(np.isnan(X), self.med, X).astype("float64")
        return self.lr.predict_proba((A - self.m) / self.s)[:, 1].astype("float32")


def latih_xgb(X, y, w, n_pohon=400):
    import xgboost as xgb
    return xgb.XGBClassifier(n_estimators=n_pohon, max_depth=5, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                             min_child_weight=20, reg_lambda=1.0, random_state=BENIH, n_jobs=-1, tree_method="hist",
                             eval_metric="logloss").fit(X, y, sample_weight=w)


def pred_xgb(m, X):
    return m.predict_proba(X)[:, 1].astype("float32")


def bangun_X(D, kk, dd):
    """Matriks fitur (baris = pasangan kecamatan kk, hari dd): hujan lalu kondisi tetap."""
    r1, r3, r7, r30 = (D[n][kk, dd] for n in ("r1", "r3", "r7", "r30"))
    X = np.column_stack([r1, r3, r7, r30, fitur_rel(r1, D["rp10"][kk]), fitur_rel(r3, D["mx3"][kk]),
                         D["bsin"][dd], D["bcos"][dd], D["S"][kk]])
    return X.astype("float32")


def fitur_klim_hujan(D, Bk, kk, dd):
    return np.column_stack([np.log(Bk[kk, D["bulan"][dd] - 1]), D["r3"][kk, dd]]).astype("float32")


def kalender(tgl0=TGL0, n=N_HARI):
    tg = [tgl0 + timedelta(i) for i in range(n)]
    bulan = np.array([t.month for t in tg])
    return tg, bulan, np.sin(2 * np.pi * bulan / 12).astype("float32"), np.cos(2 * np.pi * bulan / 12).astype("float32")


# ======================================================================== rakit
def sha_berkas(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def rakit():
    import scipy.sparse as sp
    from kw_hujan import geom_kec
    from bahaya import poligon_kec
    hilang = [y for y in TAHUN_RAKIT if not os.path.exists(os.path.join(CHIRPS, f"chirps_{y}_idn.npz"))]
    if hilang:
        sys.exit(f"rakit: CHIRPS harian belum ada untuk {hilang}")
    os.makedirs(os.path.join(HARIAN, "tmp"), exist_ok=True)
    t0 = time.time()
    G = json.load(open(GABUNG, encoding="utf-8"))
    kunci = G["kunci"]
    z = np.load(os.path.join(CHIRPS, "chirps_2021_idn.npz"))
    lat, lon = z["lat"], z["lon"]
    nlat, nlon = len(lat), len(lon)

    # sel sah: >= 90% hari bernilai pada 1991-2021 (sama dengan kw_hujan.fitur_sel)
    fsah = os.path.join(HARIAN, "tmp", "sah.npy")
    if os.path.exists(fsah):
        sah = np.load(fsah)
    else:
        ok, tot = np.zeros(nlat * nlon), 0
        for y in range(1991, 2022):
            p = np.load(os.path.join(CHIRPS, f"chirps_{y}_idn.npz"))["p"]
            ok += (~np.isnan(p)).reshape(p.shape[0], -1).sum(0); tot += p.shape[0]
        sah = (ok / tot >= SAH_MIN).reshape(nlat, nlon)
        np.save(fsah, sah)
    print(f"sel sah {int(sah.sum())} dari {sah.size} ({time.time() - t0:.0f} dtk)", flush=True)

    # bobot kecamatan x sel
    fw = os.path.join(HARIAN, "tmp", "bobot.npz")
    if os.path.exists(fw):
        W = sp.load_npz(fw)
        tanda = json.load(open(os.path.join(HARIAN, "tmp", "bobot_tanda.json")))
    else:
        geoms = geom_kec()
        assert set(geoms) == set(poligon_kec()) == set(kunci), "kunci kecamatan beda"
        W, tanda = bobot_kec(geoms, kunci, lat, lon, sah)
        sp.save_npz(fw, W)
        json.dump(tanda, open(os.path.join(HARIAN, "tmp", "bobot_tanda.json"), "w"))
    tt = {t: tanda.count(t) for t in set(tanda)}
    print(f"bobot {W.shape}, tanda {tt} ({time.time() - t0:.0f} dtk)", flush=True)

    # hujan harian per kecamatan per tahun (dapat dilanjut)
    r1_th, nol_th = [], {}
    for y in TAHUN_RAKIT:
        f = os.path.join(HARIAN, "tmp", f"kec_{y}.npy")
        if not os.path.exists(f):
            p = np.load(os.path.join(CHIRPS, f"chirps_{y}_idn.npz"))["p"]
            n = 366 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 365
            assert p.shape[0] == n and p.shape[1:] == (nlat, nlon), (y, p.shape)
            np.save(f, kec_harian(W, p.reshape(n, -1)))
        a = np.load(f)
        nol_th[y] = int(np.isnan(a).sum())
        r1_th.append(a)
    print(f"hujan per kecamatan siap ({time.time() - t0:.0f} dtk)", flush=True)
    r1, r3, r7, r30 = jendela_hujan(r1_th)
    off = r1_th[0].shape[1]                      # 365 hari 2015
    assert r1.shape[1] - off == N_HARI, (r1.shape, off)
    arr = {"r1": r1[:, off:], "r3": r3[:, off:], "r7": r7[:, off:], "r30": r30[:, off:]}
    for n, a in arr.items():
        np.save(os.path.join(HARIAN, f"{n}.npy"), np.ascontiguousarray(a))

    lab = json.load(open(LABEL, encoding="utf-8"))["kec"]
    Y, Ypm = bangun_label(lab, kunci, TGL0, N_HARI)
    np.save(os.path.join(HARIAN, "y.npy"), Y)
    np.save(os.path.join(HARIAN, "ypm.npy"), Ypm)
    tg, _, _, _ = kalender()
    per_tahun = {}
    for y in range(2016, 2026):
        c = np.array([t.year == y for t in tg])
        per_tahun[str(y)] = {"hari": int(c.sum()), "kec_hari_label": int(Y[:, c].sum()),
                             "kec_hari_label_pm1": int(Ypm[:, c].sum()),
                             "kec_hari_hujan_null_r1": int(np.isnan(arr["r1"][:, c]).sum()),
                             "kec_hari_hujan_null_r30": int(np.isnan(arr["r30"][:, c]).sum())}
    valid = ~(np.isnan(arr["r1"]) | np.isnan(arr["r3"]) | np.isnan(arr["r7"]) | np.isnan(arr["r30"]))
    sama = {"label_kec": sha_berkas(LABEL), "fitur_gabung": sha_berkas(GABUNG), "fitur_hujan": sha_berkas(FHUJAN),
            "prareg": sha_berkas(PRAREG)}
    sama.update({f"chirps_{y}": sha_berkas(os.path.join(CHIRPS, f"chirps_{y}_idn.npz")) for y in TAHUN_RAKIT})
    meta = {"dibuat": time.strftime("%Y-%m-%d"), "kunci": kunci, "hari_pertama": TGL0.isoformat(),
            "hari_terakhir": TGL_AKHIR.isoformat(), "n_hari": N_HARI, "indeks_uji_pertama": IDX_UJI,
            "fitur_hujan": NAMA_HUJAN, "fitur_tetap": G["fitur_F_glo"], "bobot_tanda": tt,
            "sel_sah": int(sah.sum()), "per_tahun": per_tahun,
            "null_hujan_tahunan_2015_2025_kec_hari_r1": nol_th,
            "baris_sah_latih": int(valid[:, :IDX_UJI].sum()), "baris_sah_uji": int(valid[:, IDX_UJI:].sum()),
            "baris_dibuang_hujan_null_latih": int((~valid[:, :IDX_UJI]).sum()),
            "baris_dibuang_hujan_null_uji": int((~valid[:, IDX_UJI:]).sum()),
            "sha_masukan": sama}
    json.dump(meta, open(META, "w", encoding="utf-8"))
    print(f"rakit selesai ({time.time() - t0:.0f} dtk): sah latih {meta['baris_sah_latih']}, sah uji {meta['baris_sah_uji']}")
    for y, d in per_tahun.items():
        print(" ", y, d)


# ======================================================================== sidik, buka
def rekam():
    return {"prareg": sha(PRAREG), "kode": sha(os.path.abspath(__file__)), "meta_rakit": sha(META), "label": sha(LABEL)}


def tulis_sidik():
    rec = rekam()
    if any(v is None for v in rec.values()):
        sys.exit(f"sidik: berkas belum lengkap {rec}")
    json.dump(rec, open(SIDIK, "w", encoding="utf-8"), indent=1)
    print("sidik", rec)


def muat():
    G = json.load(open(GABUNG, encoding="utf-8"))
    kunci = G["kunci"]
    meta = json.load(open(META, encoding="utf-8"))
    assert meta["kunci"] == kunci
    tg, bulan, bs, bc = kalender()
    nama = G["fitur_F_glo"]
    S = matriks(G, nama).astype("float32")
    D = {n: np.load(os.path.join(HARIAN, f"{n}.npy")) for n in ("r1", "r3", "r7", "r30")}
    D.update({"S": S, "nama": NAMA_HUJAN + nama, "bulan": bulan, "bsin": bs, "bcos": bc, "kunci": kunci,
              "rp10": S[:, nama.index("hujan_rp10")], "mx3": S[:, nama.index("hujan_maks3_rata")]})
    return D, G, meta, tg


def kuartil_kel(v):
    v = np.asarray(v, float)
    q = np.nanquantile(v, [.25, .5, .75])
    g = np.searchsorted(q, v, side="right")
    return np.where(np.isnan(v), 4, g), [round(float(x), 3) for x in q]


def tabel_kurva(bin_i, kel, y, p_lst, nb, nk=5):
    """Akumulasi per (kelompok, kotak r3): n, jumlah y, jumlah tiap p."""
    ix = kel * nb + bin_i
    n = np.bincount(ix, minlength=nk * nb)
    sy = np.bincount(ix, weights=y, minlength=nk * nb)
    sp_ = [np.bincount(ix, weights=p, minlength=nk * nb) for p in p_lst]
    return n, sy, sp_


def jalan(D, Y, Ypm, hasil_json, kurva_json, rec=None, n_pohon=400, ulang=ULANG, n_shap=200_000):
    """Seluruh alur latih, skor, ambang, bootstrap, vonis, SHAP, kurva dari larik dalam memori; menulis dua JSON.
    D: r1,r3,r7,r30 (kec,hari), S (kec,fitur tetap), nama (hujan lalu tetap), bulan, bsin, bcos, kunci, rp10, mx3.
    Parameter kecil hanya untuk swauji; bawaan = PRAREG-HARIAN.md."""
    t0 = time.time()
    log = lambda *a: print(f"[{time.time() - t0:6.0f} dtk]", *a, flush=True)  # noqa: E731
    import xgboost as xgb

    kunci, nk = D["kunci"], len(D["kunci"])
    valid = ~(np.isnan(D["r1"]) | np.isnan(D["r3"]) | np.isnan(D["r7"]) | np.isnan(D["r30"]))
    provs = sorted({k.split("|")[0] for k in kunci})
    pidx = {p: i for i, p in enumerate(provs)}
    prov = np.array([pidx[k.split("|")[0]] for k in kunci])
    P = len(provs)
    lmap = lipatan([k.split("|")[0] for k in kunci])
    lip = np.array([lmap[k.split("|")[0]] for k in kunci])
    kolom_latih = np.arange(N_HARI) < IDX_UJI
    Bk = klim(Y, D["bulan"], kolom_latih)                    # (kec, 12)
    U = np.random.default_rng(BENIH).random((nk, IDX_UJI), dtype="float32")

    # sampel SHAP tetap: 200 rb baris uji sah
    rng = np.random.default_rng(BENIH)
    ks_all, ds_all = np.nonzero(valid[:, IDX_UJI:])
    pilih = rng.choice(len(ks_all), size=min(n_shap, len(ks_all)), replace=False)
    sh_k, sh_d = ks_all[pilih], ds_all[pilih] + IDX_UJI
    del ks_all, ds_all
    shap_jml, shap_n = np.zeros(len(D["nama"])), 0

    # kelompok HAND dan elevasi (kuartil kecamatan) untuk kurva
    nm = D["nama"][len(NAMA_HUJAN):]
    kel_hand, q_hand = kuartil_kel(D["S"][:, nm.index("glo:hand_rata")])
    kel_elev, q_elev = kuartil_kel(D["S"][:, nm.index("glo:elev_p50")])
    nb = len(BIN_R3) + 1
    akum = {g: [np.zeros(5 * nb), np.zeros(5 * nb), np.zeros(5 * nb), np.zeros(5 * nb)] for g in ("hand", "elev")}

    S = {m: np.full((nk, N_HARI), np.nan, "float32") for m in ("XGB_H", "LR_H", "B_klim_hujan")}
    modelXGB = {}
    CH = 250
    rentang = [(a, min(a + CH, IDX_UJI)) for a in range(0, IDX_UJI, CH)] + \
              [(a, min(a + CH, N_HARI)) for a in range(IDX_UJI, N_HARI, CH)]
    for f in range(LIPAT):
        ke_tes, ke_lat = np.where(lip == f)[0], np.where(lip != f)[0]
        kk, dd, y, w = sampel_latih(Y, valid, U, ke_lat, IDX_UJI)
        X = bangun_X(D, kk, dd)
        log(f"lipatan {f}: {len(ke_lat)} kec latih, {len(ke_tes)} kec tahan, sampel {len(y)} (positif {int(y.sum())})")
        mx = latih_xgb(X, y, w, n_pohon)
        ml = LRH().fit(X, y, w)
        mk = LRH().fit(fitur_klim_hujan(D, Bk, kk, dd), y, w)
        modelXGB[f] = mx
        del X
        for a, b in rentang:
            kq = np.repeat(ke_tes, b - a)
            dq = np.tile(np.arange(a, b), len(ke_tes))
            m = valid[kq, dq]
            kq, dq = kq[m], dq[m]
            if not len(kq):
                continue
            Xq = bangun_X(D, kq, dq)
            px, pl = pred_xgb(mx, Xq), ml.predict(Xq)
            pk = mk.predict(fitur_klim_hujan(D, Bk, kq, dq))
            S["XGB_H"][kq, dq], S["LR_H"][kq, dq], S["B_klim_hujan"][kq, dq] = px, pl, pk
            if a >= IDX_UJI:
                b3 = np.searchsorted(BIN_R3, D["r3"][kq, dq], side="right")
                yy = Y[kq, dq].astype("float64")
                for g, kel in (("hand", kel_hand), ("elev", kel_elev)):
                    n_, sy_, (spx, spl) = tabel_kurva(b3, kel[kq], yy, [px, pl], nb)
                    for acc, v in zip(akum[g], (n_, sy_, spx, spl)):
                        acc += v
        mm = lip[sh_k] == f
        if mm.any():
            c = mx.get_booster().predict(xgb.DMatrix(bangun_X(D, sh_k[mm], sh_d[mm])), pred_contribs=True)[:, :-1]
            shap_jml += np.abs(c).sum(0); shap_n += int(mm.sum())
        log(f"lipatan {f} selesai")

    # ---- skor latih di luar lipatan -> ambang status
    vt = valid[:, :IDX_UJI]
    flat_lat = {"XGB_H": S["XGB_H"][:, :IDX_UJI][vt], "LR_H": S["LR_H"][:, :IDX_UJI][vt],
                "B_hujan": D["r3"][:, :IDX_UJI][vt], "B_klim": Bk[:, D["bulan"][:IDX_UJI] - 1][vt],
                "B_klim_hujan": S["B_klim_hujan"][:, :IDX_UJI][vt]}
    thr = {m: ambang_dari(s) for m, s in flat_lat.items()}
    laju_latih = {m: {n: round(float((flat_lat[m] >= t).mean()), 5) for n, t in thr[m].items()} for m in thr}
    del flat_lat

    # ---- baris uji
    vu = valid[:, IDX_UJI:]
    yu, ypu = Y[:, IDX_UJI:][vu].astype(int), Ypm[:, IDX_UJI:][vu].astype(int)
    pu = np.broadcast_to(prov[:, None], vu.shape)[vu]
    sk = {"XGB_H": S["XGB_H"][:, IDX_UJI:][vu], "LR_H": S["LR_H"][:, IDX_UJI:][vu],
          "B_hujan": D["r3"][:, IDX_UJI:][vu], "B_klim": Bk[:, D["bulan"][IDX_UJI:] - 1][vu],
          "B_klim_hujan": S["B_klim_hujan"][:, IDX_UJI:][vu]}
    assert not any(np.isnan(v).any() for v in sk.values()), "skor uji NaN"
    log(f"baris uji {len(yu)}, positif {int(yu.sum())}, positif pm1 {int(ypu.sum())}")

    M = pengali(P, ulang)
    unit = np.ones(P)
    ap_r, auc_r, ap_t, auc_t, ap_pm, auc_pm = {}, {}, {}, {}, {}, {}
    for m in MODEL:
        pr = Peringkat(sk[m], yu, pu, P)
        ap_t[m], auc_t[m] = pr.ap(unit), pr.auc(unit)
        ap_r[m] = np.array([pr.ap(r) for r in M]); auc_r[m] = np.array([pr.auc(r) for r in M])
        del pr
        pm = Peringkat(sk[m], ypu, pu, P)
        ap_pm[m], auc_pm[m] = pm.ap(unit), pm.auc(unit)
        del pm
        log(f"peringkat {m}: AP {ap_t[m]:.4f} AUC {auc_t[m]:.4f}")

    ukuran = {m: {"ap": round(ap_t[m], 5), "ap_selang": selang(ap_r[m]), "auc": round(auc_t[m], 5),
                  "auc_selang": selang(auc_r[m]), "ap_pm1_tanpa_vonis": round(ap_pm[m], 5),
                  "auc_pm1_tanpa_vonis": round(auc_pm[m], 5)} for m in MODEL}
    base = float(yu.mean())
    perbandingan = {}
    for m in ("XGB_H", "LR_H"):
        for b in ("B_hujan", "B_klim"):
            d = ap_r[m] - ap_r[b]
            perbandingan[f"{m}_vs_{b}"] = {"selisih_ap": round(ap_t[m] - ap_t[b], 5), "selang": selang(d),
                                           "lolos_sisi": bool(selang(d)[0] > 0)}
    verdict = {}
    for m in ("XGB_H", "LR_H"):
        lolos = vonis(ap_r[m] - ap_r["B_hujan"], ap_r[m] - ap_r["B_klim"])
        verdict[m] = {"VH_lolos": lolos,
                      "label": ("lebih tepat dari hujan saja dan dari pola musiman" if lolos
                                else "Hipotesis, belum lolos uji")}

    # ---- Brier dan skill
    brier, bss = {}, {}
    sse = {m: brier_prov(sk[m], yu, pu, P) for m in ("XGB_H", "LR_H", "B_klim", "B_klim_hujan")}
    nn = sse["B_klim"][1]
    brier_rep = {m: (M @ sse[m][0]) / (M @ nn) for m in sse}
    for m in sse:
        brier[m] = {"brier": round(float(sse[m][0].sum() / nn.sum()), 6), "selang": selang(brier_rep[m])}
    brier["B_hujan"] = None                                 # r3 bukan peluang
    for m in ("XGB_H", "LR_H", "B_klim_hujan"):
        rep = 1 - brier_rep[m] / brier_rep["B_klim"]
        bss[m] = {"bss_vs_B_klim": round(float(1 - sse[m][0].sum() / sse["B_klim"][0].sum()), 5), "selang": selang(rep)}
    reli = {m: reliabilitas(sk[m].astype("float64"), yu.astype("float64")) for m in ("XGB_H", "LR_H", "B_klim")}
    o_idx = {}
    for m in ("XGB_H", "LR_H", "B_klim"):
        o = np.argsort(-sk[m], kind="mergesort")
        o_idx[m] = {f"atas_{fr}": [round(float(sk[m][o[:int(fr * len(o))]].mean()), 5),
                                   round(float(yu[o[:int(fr * len(o))]].mean()), 5)] for fr in (0.01, 0.001)}
    alarm = {m: tabel_alarm(sk[m], yu, ypu, thr[m]) for m in MODEL}

    # ---- penjelas
    shap = dict(sorted({n: round(float(v / max(shap_n, 1)), 5) for n, v in zip(D["nama"], shap_jml)}.items(),
                       key=lambda kv: -kv[1]))

    def kurva(g, kel):
        n, sy, sx, sl = akum[g]
        sel = lambda a: [[None if n[i * nb + j] == 0 else round(float(a[i * nb + j] / n[i * nb + j]), 5)
                          for j in range(nb)] for i in range(5)]
        return {"n": [[int(n[i * nb + j]) for j in range(nb)] for i in range(5)], "p_empiris_uji": sel(sy),
                "p_XGB_H": sel(sx), "p_LR_H": sel(sl)}
    k_nas = {"bin_r3_batas_dalam": BIN_R3, "kelompok": ["kuartil1", "kuartil2", "kuartil3", "kuartil4", "tanpa_nilai"],
             "hand": {"kolom": "glo:hand_rata", "batas_kuartil": q_hand, **kurva("hand", kel_hand)},
             "elevasi": {"kolom": "glo:elev_p50", "batas_kuartil": q_elev, **kurva("elev", kel_elev)}}

    # empiris tahun latih: nasional dan per kecamatan
    nbk = len(BIN_KEC) + 1
    bk = np.searchsorted(BIN_KEC, D["r3"][:, :IDX_UJI], side="right")
    ixk = (np.arange(nk)[:, None] * nbk + bk)[vt]
    n_kec = np.bincount(ixk, minlength=nk * nbk).reshape(nk, nbk)
    k_kec = np.bincount(ixk, weights=Y[:, :IDX_UJI][vt], minlength=nk * nbk).reshape(nk, nbk)
    b3l = np.searchsorted(BIN_R3, D["r3"][:, :IDX_UJI][vt], side="right")
    n_nas = np.bincount(b3l, minlength=nb)
    k_nas_l = np.bincount(b3l, weights=Y[:, :IDX_UJI][vt], minlength=nb)
    empiris_nas = {"bin_r3_batas_dalam": BIN_R3, "n": n_nas.tolist(),
                   "p": [None if n_nas[i] == 0 else round(float(k_nas_l[i] / n_nas[i]), 5) for i in range(nb)]}

    # kurva model per kecamatan: median Desember, model lipatan yang tidak melihat provinsi itu
    dec = D["bulan"] == 12
    def med(a):
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore", RuntimeWarning)
            return np.nanmedian(a[:, dec], axis=1)
    m1, m7, m30 = med(D["r1"]), med(D["r7"]), med(D["r30"])
    pk = np.full((nk, len(TINGKAT_R3)), np.nan)
    for f in range(LIPAT):
        ke = np.where(lip == f)[0]
        for j, L in enumerate(TINGKAT_R3):
            r1v = np.minimum(m1[ke], L)
            r7v = np.maximum(m7[ke], L); r30v = np.maximum(m30[ke], r7v)
            X = np.column_stack([r1v, np.full(len(ke), L, float), r7v, r30v, fitur_rel(r1v, D["rp10"][ke]),
                                 fitur_rel(np.full(len(ke), L, float), D["mx3"][ke]),
                                 np.full(len(ke), math.sin(2 * math.pi * 12 / 12)),
                                 np.full(len(ke), math.cos(2 * math.pi * 12 / 12)), D["S"][ke]]).astype("float32")
            ok = ~np.isnan(m1[ke]) & ~np.isnan(m7[ke]) & ~np.isnan(m30[ke])
            if ok.any():
                pk[ke[ok], j] = modelXGB[f].predict_proba(X[ok])[:, 1]
    json.dump({"dibuat": "2026-11-26", "label": "Hipotesis kecuali VH lolos; bukan peringatan", "bin_r3_batas_dalam": BIN_KEC,
               "tingkat_r3_mm": TINGKAT_R3,
               "catatan": ("p_model: XGB_H lipatan yang tidak melihat provinsi kecamatan itu; r3 = tingkat, r1 = min(median "
                           "Des, r3), r7 dan r30 = max(median Des, r3 atau r7), bulan = Desember; kosong = null, bukan 0. "
                           "n dan k = hari dan kejadian tahun latih 2016-2021 per kotak r3."),
               "kec": {k: {"n": n_kec[i].tolist(), "k": [int(x) for x in k_kec[i]],
                           "p_model": [None if np.isnan(v) else round(float(v), 5) for v in pk[i]]}
                       for i, k in enumerate(kunci)}}, open(kurva_json, "w", encoding="utf-8"), separators=(",", ":"))

    hasil = {"sidik": rec, "vonis": verdict, "keterangan": "Hujan teramati (CHIRPS), bukan prakiraan: batas atas ketepatan.",
             "data": {"n_kec": nk, "n_hari": N_HARI, "baris_uji": int(len(yu)), "positif_uji": int(yu.sum()),
                      "laju_dasar_uji": round(base, 6), "positif_uji_pm1": int(ypu.sum()),
                      "baris_sah_latih": int(vt.sum()), "baris_dibuang_hujan_null_latih": int((~vt).sum()),
                      "baris_dibuang_hujan_null_uji": int((~vu).sum()), "n_provinsi": P, "alfa_selang": ALFA},
             "ukuran": ukuran, "perbandingan_ap": perbandingan, "brier": brier, "brier_skill": bss,
             "reliabilitas": reli, "ekor": o_idx, "ambang_status_latih": thr, "laju_alarm_latih": laju_latih,
             "alarm_uji": alarm, "shap_XGB_H": shap, "n_shap": shap_n, "kurva_r3_uji": k_nas,
             "empiris_nasional_latih": empiris_nas}
    json.dump(hasil, open(hasil_json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log("selesai", json.dumps(verdict))
    return hasil


def buka():
    if not os.path.exists(SIDIK):
        sys.exit("buka: jalankan sidik dulu")
    rec = json.load(open(SIDIK, encoding="utf-8"))
    kini = rekam()
    if rec != kini:
        sys.exit("buka: sidik beda " + json.dumps(rec) + " " + json.dumps(kini))
    fd = os.open(MULAI, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, b"buka 2026-11-26 "); os.close(fd)
    D, G, meta, tg = muat()
    Y = np.load(os.path.join(HARIAN, "y.npy"))
    Ypm = np.load(os.path.join(HARIAN, "ypm.npy"))
    jalan(D, Y, Ypm, HASIL, KURVA, rec=rec)


# ======================================================================== swauji luring
def uji():
    from shapely.geometry import box
    from sklearn.metrics import average_precision_score
    rng = np.random.default_rng(3)
    nan = np.nan

    # --- jendela bergulir, batas tahun, propagasi NaN
    x = rng.random((3, 400)).astype("float32") * 20
    x[0, 100] = nan
    r3, r7, r30 = gulir(x, 3), gulir(x, 7), gulir(x, 30)
    for w, r in ((3, r3), (7, r7), (30, r30)):
        assert np.isnan(r[:, :w - 1]).all()
        for i in range(3):
            for t in range(w - 1, 400):
                jend = x[i, t - w + 1:t + 1]
                if np.isnan(jend).any():
                    assert np.isnan(r[i, t]), (w, i, t)
                else:
                    assert abs(r[i, t] - jend.sum()) < 1e-3, (w, i, t)
    assert np.isnan(r3[0, 100:103]).all() and not np.isnan(r3[0, 103]) and not np.isnan(r3[0, 99])
    assert np.isnan(r7[0, 100:107]).all() and not np.isnan(r7[0, 107])
    assert np.isnan(r30[0, 100:130]).all() and not np.isnan(r30[0, 130])
    # batas tahun: 2015 (365 hari) lalu 2016 (366): hari pertama 2016 memakai 2 hari terakhir 2015
    a15, a16 = rng.random((2, 365)).astype("float32") * 10, rng.random((2, 366)).astype("float32") * 10
    q1, q3, q7, q30 = jendela_hujan([a15, a16])
    assert abs(q3[0, 365] - (a15[0, 363] + a15[0, 364] + a16[0, 0])) < 1e-4
    assert abs(q30[1, 365 + 5] - (a15[1, -24:].sum() + a16[1, :6].sum())) < 1e-3
    assert abs(q7[0, 365 + 2] - (a15[0, -4:].sum() + a16[0, :3].sum())) < 1e-4
    a15[0, 364] = nan                                   # NaN di ujung 2015 menular ke awal 2016
    _, p3, _, _ = jendela_hujan([a15, a16])
    assert np.isnan(p3[0, 365]) and np.isnan(p3[0, 366]) and not np.isnan(p3[0, 367])

    # --- agregasi spasial: bobot cocok dengan kw_hujan.agregasi; sel NaN diabaikan; semua NaN -> NaN bukan 0
    from kw_hujan import agregasi
    lat = np.array([0.125, 0.375]); lon = np.array([100.125, 100.375])
    medan = np.array([[10.0, 20.0], [30.0, nan]])
    g = {"a|b|seperempat": box(100.0, 0.0, 100.25, 0.25), "a|b|dua": box(100.125, 0.0, 100.375, 0.25),
         "a|b|kecil": box(100.05, 0.3, 100.06, 0.31), "a|b|pulau": box(100.26, 0.26, 100.27, 0.27),
         "a|b|jauh": box(101.5, 1.5, 101.51, 1.51), "a|b|campur": box(100.0, 0.0, 100.5, 0.5)}
    kc = list(g)
    W, tanda = bobot_kec(g, kc, lat, lon, ~np.isnan(medan))
    ref = agregasi(g, lat, lon, {"f": medan})
    nilai = kec_harian(W, medan.reshape(1, -1))[:, 0]
    for i, k in enumerate(kc):
        if ref[k]["f"] is None:
            assert np.isnan(nilai[i]), k
        else:
            assert abs(nilai[i] - ref[k]["f"]) < 0.06, (k, nilai[i], ref[k])
        assert tanda[i] == ref[k]["sel_tanda"], (k, tanda[i])
    P2 = np.array([[10.0, 20.0, 30.0, 40.0], [nan, 20.0, 30.0, 40.0], [nan] * 4, [0.0, 0.0, 0.0, 0.0]])
    Wm = bobot_kec({"a|b|campur": g["a|b|campur"]}, ["a|b|campur"], lat, lon, np.ones((2, 2), bool))[0]
    o = kec_harian(Wm, P2)[0]
    assert abs(o[0] - 25) < 0.5 and abs(o[1] - 30) < 0.5 and np.isnan(o[2]) and o[3] == 0, o
    # --- fitur relatif
    rr = fitur_rel(np.array([10., 20., 5.]), np.array([5., nan, 0.]))
    assert rr[0] == 2.0 and np.isnan(rr[1]) and np.isnan(rr[2])

    # --- label, +-1 hari, tanpa lilit
    lab = {"k1": {"tanggal": ["2016-01-01", "2016-01-10", "2015-12-31", "2016-01-21"]}, "tak_ada": {"tanggal": ["2016-01-02"]}}
    Yl, Ypm = bangun_label(lab, ["k1", "k2"], date(2016, 1, 1), 20)
    assert Yl[0].tolist() == [1] + [0] * 8 + [1] + [0] * 10 and Yl[1].sum() == 0
    assert Ypm[0, 0] == 1 and Ypm[0, 1] == 1 and Ypm[0, 2] == 0 and Ypm[0, 8:11].tolist() == [1, 1, 1] and Ypm[0, 19] == 0
    assert Ypm[0].sum() == 5
    lab2 = {"k1": {"tanggal": ["2016-01-21"]}}
    Y2, P2_ = bangun_label(lab2, ["k1"], date(2016, 1, 1), 20)
    assert Y2.sum() == 0 and P2_.sum() == 0                  # di luar rentang diabaikan, ±1 tidak melompat masuk

    # --- B_klim: frekuensi kecamatan x bulan pada kolom latih + lantai 1 per 10.000 hari
    tg, bulan, _, _ = kalender(date(2016, 1, 1), 366)
    Yk = np.zeros((2, 366), np.uint8)
    Yk[0, [0, 5, 10]] = 1                                    # 3 kejadian Januari
    Yk[0, 200] = 1                                           # Juli
    Bk = klim(Yk, bulan, np.ones(366, bool))
    assert abs(Bk[0, 0] - (3 / 31 + 1e-4)) < 1e-12 and abs(Bk[0, 6] - (1 / 31 + 1e-4)) < 1e-12
    assert Bk[1].min() == Bk[1].max() == 1e-4 and (Bk > 0).all()
    Bk2 = klim(Yk, bulan, np.arange(366) < 3)               # Januari hanya 3 hari latih, 1 kejadian
    assert abs(Bk2[0, 0] - (1 / 3 + 1e-4)) < 1e-12 and abs(Bk2[0, 6] - 1e-4) < 1e-12

    # --- sampel latih: semua positif, ~3% negatif, bobot 1/0,03, hanya kolom latih dan kecamatan latih, tanpa bocor label uji
    nk_, T_, nl = 300, 400, 250
    Ys = (rng.random((nk_, T_)) < .02).astype(np.uint8)
    vs = rng.random((nk_, T_)) > .01
    Us = np.random.default_rng(BENIH).random((nk_, nl), dtype="float32")
    kid = np.arange(0, 300, 2)
    kk, dd, ys, ws = sampel_latih(Ys, vs, Us, kid, nl)
    assert dd.max() < nl and set(kk) <= set(kid) and vs[kk, dd].all()
    assert (ys == 1).sum() == (Ys[kid, :nl].astype(bool) & vs[kid, :nl]).sum()
    nneg_sah = ((Ys[kid, :nl] == 0) & vs[kid, :nl]).sum()
    assert 0.8 * 0.03 * nneg_sah < (ys == 0).sum() < 1.2 * 0.03 * nneg_sah
    assert np.allclose(ws[ys == 1], 1) and np.allclose(ws[ys == 0], 1 / 0.03)
    assert abs(ws[ys == 0].sum() / nneg_sah - 1) < 0.15
    Ys2 = Ys.copy(); Ys2[:, nl:] = 1 - Ys2[:, nl:]
    k2, d2, y2, w2 = sampel_latih(Ys2, vs, Us, kid, nl)
    assert (kk == k2).all() and (dd == d2).all() and (ys == y2).all()
    k3, d3, _, _ = sampel_latih(Ys, vs, np.random.default_rng(BENIH).random((nk_, nl), dtype="float32"), kid, nl)
    assert (k3 == kk).all() and (d3 == dd).all()             # benih tetap, hasil tetap

    # --- kalibrasi ambang ke laju alarm 30%, 2,5%, 0,15%
    sl = rng.random(400_000)
    th = ambang_dari(sl)
    for n, r in LAJU:
        assert abs((sl >= th[n]).mean() - r) < max(0.0004, 0.05 * r), (n, (sl >= th[n]).mean())
    assert th["Waspada"] < th["Siaga"] < th["Awas"]
    ta = tabel_alarm(np.array([.1, .5, .9, .95]), np.array([0, 1, 0, 1]), np.array([1, 1, 1, 1]),
                     {"Waspada": .5, "Awas": .94})
    assert ta["Waspada"]["n_alarm"] == 3 and ta["Waspada"]["kejadian_tertangkap"] == 2
    assert abs(ta["Waspada"]["porsi_alarm_tanpa_kejadian_tercatat"] - 1 / 3) < 1e-3 and ta["Awas"]["recall"] == 0.5
    assert ta["Waspada"]["kepekaan_pm1"]["tertangkap"] == 3

    # --- Peringkat: sama dengan average_precision_score dan kw_model.auc, tanpa dan dengan seri
    n = 4000
    Pn = 7
    provs_ = rng.integers(0, Pn, n)
    ys_ = (rng.random(n) < .1 + .1 * (provs_ == 2)).astype(int)
    for s_ in (rng.random(n) + 0.8 * ys_, np.round(rng.random(n) + 0.8 * ys_, 1)):
        pr = Peringkat(s_, ys_, provs_, Pn)
        assert abs(pr.ap(np.ones(Pn)) - average_precision_score(ys_, s_.astype("float32"))) < 1e-9
        assert abs(pr.auc(np.ones(Pn)) - auc(s_.astype("float32"), ys_)) < 1e-9
        # pengali acak: setara menggandakan baris provinsi
        m = rng.integers(0, 4, Pn).astype(float)
        idx = np.concatenate([np.flatnonzero(provs_ == p).repeat(int(m[p])) for p in range(Pn)])
        assert abs(pr.ap(m) - average_precision_score(ys_[idx], s_[idx].astype("float32"))) < 1e-9
        assert abs(pr.auc(m) - auc(s_[idx].astype("float32"), ys_[idx])) < 1e-9

    # --- bootstrap berpasangan: benih tetap, Bonferroni, vonis
    assert abs(ALFA - 0.0125) < 1e-15
    M1, M2 = pengali(Pn, 200), pengali(Pn, 200)
    assert (M1 == M2).all() and (M1.sum(1) == Pn).all()
    reps = np.arange(1001.0)
    lo, hi = selang(reps)
    assert abs(lo - 0.00625 * 1000) < 1e-3 and abs(hi - 0.99375 * 1000) < 1e-3
    Mb = pengali(Pn, 300)
    baik = Peringkat(ys_ + 0.3 * rng.random(n), ys_, provs_, Pn)
    acak = Peringkat(rng.random(n), ys_, provs_, Pn)
    sama = Peringkat(ys_ + 0.3 * rng.random(n), ys_, provs_, Pn)
    a_b = np.array([baik.ap(r) for r in Mb]); a_a = np.array([acak.ap(r) for r in Mb])
    assert vonis(a_b - a_a, a_b - a_a) and not vonis(a_b - a_a, np.zeros(300)) and not vonis(a_a - a_b, a_a - a_b)
    assert not vonis(a_b - a_b, a_b - a_b)                   # model sama dengan pembanding: selisih 0 tidak lolos

    # --- Brier skill
    pk = np.full(n, ys_.mean())
    sse_k, nn_ = brier_prov(pk, ys_, provs_, Pn)
    sse_p, _ = brier_prov(ys_.astype(float), ys_, provs_, Pn)
    assert abs(1 - sse_k.sum() / sse_k.sum()) < 1e-12 and abs(1 - sse_p.sum() / sse_k.sum() - 1) < 1e-12
    assert abs(sse_k.sum() / nn_.sum() - np.mean((pk - ys_) ** 2)) < 1e-12

    # --- model: LR dan XGB belajar hubungan hujan x medan di data mainan, tanpa bocor dari NaN statis
    nkm, Tm = 120, 200
    base = rng.random((nkm, Tm)) * 15
    Dm = {"r1": base.astype("float32"), "r3": (base * 2.5).astype("float32"), "r7": (base * 5).astype("float32"),
          "r30": (base * 12).astype("float32"), "S": np.column_stack([rng.normal(size=nkm), rng.normal(size=nkm)]).astype("float32"),
          "rp10": np.full(nkm, 50, "float32"), "mx3": np.full(nkm, 100, "float32"),
          "bsin": np.zeros(Tm, "float32"), "bcos": np.ones(Tm, "float32"), "bulan": np.ones(Tm, int)}
    pm = 1 / (1 + np.exp(-(0.12 * Dm["r3"] - 5 - 2.0 * Dm["S"][:, [0]])))
    Ym = (rng.random((nkm, Tm)) < pm * 0.5).astype(np.uint8)
    vm = np.ones((nkm, Tm), bool)
    kk, dd, ym, wm = sampel_latih(Ym, vm, np.random.default_rng(BENIH).random((nkm, 120), dtype="float32"), np.arange(80), 120)
    Xm = bangun_X(Dm, kk, dd)
    assert Xm.shape[1] == 8 + 2 and abs(Xm[0, 4] - Dm["r1"][kk[0], dd[0]] / 50) < 1e-6
    kt, dt = np.meshgrid(np.arange(80, 120), np.arange(120, 200), indexing="ij")
    kt, dt = kt.ravel(), dt.ravel()
    Xt, yt = bangun_X(Dm, kt, dt), Ym[kt, dt]
    Xt_nan = Xt.copy(); Xt_nan[::7, 9] = nan
    for ml in (LRH().fit(Xm, ym, wm), type("X", (), {"predict": staticmethod(lambda X, m=latih_xgb(Xm, ym, wm): pred_xgb(m, X))})):
        p = ml.predict(Xt)
        assert average_precision_score(yt, p) > 2 * yt.mean(), average_precision_score(yt, p)
        assert np.isfinite(ml.predict(Xt_nan)).all()
        if isinstance(ml, LRH):
            assert abs(p.mean() / yt.mean() - 1) < 0.6

    # --- jalan() ujung ke ujung pada data mainan (aturan logistik diketahui), keluaran ke folder sementara
    import tempfile
    tmp = tempfile.mkdtemp(prefix="kw_harian_uji_", dir=os.environ.get("KW_UJI_TMP"))
    t0 = time.time()
    nkm, Tm = 60, N_HARI
    pv = [f"{11 + i // 10}" for i in range(nkm)]                      # 6 provinsi, 10 kecamatan masing-masing
    kun = [f"{pv[i]}|kab{i // 5}|kec{i}" for i in range(nkm)]
    tg_, bln, bs_, bc_ = kalender()
    musim = 1 + 1.5 * (np.isin(bln, [11, 12, 1, 2]))
    rain = (rng.gamma(0.5, 8.0, (nkm, Tm)) * musim).astype("float32")
    rain[rng.random((nkm, Tm)) < 0.4] = 0
    rain[3, 500:520] = nan                                              # hari hujan null dibuang, bukan 0
    r1_, r3_, r7_, r30_ = jendela_hujan([rain])
    stat = np.column_stack([rng.normal(size=nkm), rng.normal(size=nkm), rng.uniform(40, 70, nkm),
                            rng.uniform(80, 140, nkm)]).astype("float32")      # glo:hand_rata, glo:elev_p50, rp10, mx3
    nama_t = ["glo:hand_rata", "glo:elev_p50", "hujan_rp10", "hujan_maks3_rata"]
    Dm2 = {"r1": r1_, "r3": r3_, "r7": r7_, "r30": r30_, "S": stat, "nama": NAMA_HUJAN + nama_t, "bulan": bln,
           "bsin": bs_, "bcos": bc_, "kunci": kun, "rp10": stat[:, 2], "mx3": stat[:, 3]}
    lg = -7.6 + 0.06 * np.nan_to_num(r3_) + 0.01 * np.nan_to_num(r7_) - 0.8 * stat[:, [0]]
    Y2 = (rng.random((nkm, Tm)) < 1 / (1 + np.exp(-lg))).astype(np.uint8)
    Y2[np.isnan(r3_)] = 0
    Yp2 = Y2.copy(); Yp2[:, 1:] |= Y2[:, :-1]; Yp2[:, :-1] |= Y2[:, 1:]
    assert Y2[:, IDX_UJI:].sum() > 300, Y2[:, IDX_UJI:].sum()
    hj, kj = os.path.join(tmp, "hasil.json"), os.path.join(tmp, "kurva.json")
    hs = jalan(Dm2, Y2, Yp2, hj, kj, rec={"uji": True}, n_pohon=60, ulang=40, n_shap=3000)
    H = json.load(open(hj, encoding="utf-8")); Kv = json.load(open(kj, encoding="utf-8"))
    for k in ("vonis", "ukuran", "perbandingan_ap", "brier", "brier_skill", "reliabilitas", "ambang_status_latih",
              "laju_alarm_latih", "alarm_uji", "shap_XGB_H", "kurva_r3_uji", "empiris_nasional_latih", "data"):
        assert k in H, k
    assert set(H["ukuran"]) == set(MODEL) and set(H["alarm_uji"]) == set(MODEL)
    assert set(H["alarm_uji"]["XGB_H"]) == {n for n, _ in LAJU} and set(H["vonis"]) == {"XGB_H", "LR_H"}
    assert len(H["reliabilitas"]["XGB_H"]["kotak"]) == 10 and H["brier"]["B_hujan"] is None
    assert list(H["shap_XGB_H"]) and len(H["shap_XGB_H"]) == len(NAMA_HUJAN) + 4
    assert len(H["kurva_r3_uji"]["hand"]["n"]) == 5 and len(H["kurva_r3_uji"]["hand"]["n"][0]) == len(BIN_R3) + 1
    assert H["data"]["n_provinsi"] == 6 and H["data"]["n_kec"] == nkm
    assert H["data"]["baris_dibuang_hujan_null_latih"] >= 20                   # r1 null 20 hari (+ jendela r3/r7/r30)
    assert set(Kv["kec"]) == set(kun) and len(Kv["kec"][kun[0]]["n"]) == len(BIN_KEC) + 1
    assert len(Kv["kec"][kun[0]]["p_model"]) == len(TINGKAT_R3)
    pm_ = [Kv["kec"][k]["p_model"] for k in kun]
    assert all(v is None or 0 <= v <= 1 for r_ in pm_ for v in r_)
    assert H["ukuran"]["XGB_H"]["ap"] > H["ukuran"]["B_klim"]["ap"], (H["ukuran"]["XGB_H"], H["ukuran"]["B_klim"])
    assert hs["ukuran"]["XGB_H"]["ap_selang"][0] <= H["ukuran"]["XGB_H"]["ap"] + 0.5
    assert "aman" not in json.dumps(H).lower().replace("kesamaan", "")
    print(f"uji jalan(): {time.time() - t0:.0f} dtk, AP XGB {H['ukuran']['XGB_H']['ap']}, B_klim {H['ukuran']['B_klim']['ap']}")
    print("uji kw_harian: hijau")


if __name__ == "__main__":
    perintah = sys.argv[1] if len(sys.argv) > 1 else "uji"
    {"uji": uji, "rakit": rakit, "sidik": tulis_sidik, "buka": buka}[perintah]()
