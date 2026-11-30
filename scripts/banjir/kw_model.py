"""Perbandingan metode peta kerawanan banjir per kecamatan (lab). Protokol: scripts/banjir/PRAREG-KERAWANAN.md.

Hanya untuk riset lokal, memakai venv berpustaka (numpy, scikit-learn, xgboost); bukan untuk Actions.
Pakai (dengan PYTHONUTF8=1):
  <venv>/python scripts/banjir/kw_model.py uji      # swauji luring, data mainan, tanpa label nyata
  <venv>/python scripts/banjir/kw_model.py gabung   # gabung fitur TANPA label -> fitur_gabung.json, buang null > 20%
  <venv>/python scripts/banjir/kw_model.py sidik    # catat sha PRAREG, kode, fitur, label -> kw_model.sidik
  <venv>/python scripts/banjir/kw_model.py buka     # SEKALI: latih, nilai, vonis -> hasil + ringkasan lab
Keluaran buka: data/raw/banjir/kerawanan/hasil.json (skor per kecamatan, tidak di-commit) dan
public/banjir/data/lab/kerawanan_ringkas.json + .md (angka agregat saja).
"""
import hashlib, json, math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

AKAR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIR = os.path.join(AKAR, "data/raw/banjir/kerawanan")
LABEL = os.path.join(AKAR, "data/raw/banjir/label_kec/label_kec.json")
PRAREG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PRAREG-KERAWANAN.md")
SIDIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kw_model.sidik")
MULAI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kw_model.mulai")
GABUNG = os.path.join(DIR, "fitur_gabung.json")
HASIL = os.path.join(DIR, "hasil.json")
LAB = os.path.join(AKAR, "public/banjir/data/lab")

BENIH = 20261126
LIPAT = 5
ULANG = 1000
MAKS_NULL = 0.20
N_BANDING = 11                    # 9 + 2 sumber DEM (amandemen A-1)
ALFA = 0.05 / N_BANDING          # selang dua sisi 99,55%

F_MEDAN = ["elev_p10", "elev_p50", "elev_p90", "relief", "lereng_rata", "lereng_p90", "porsi_landai", "twi_rata",
           "twi_p90", "hand_rata", "hand_p50", "porsi_hand2", "porsi_hand5", "lengkung_rata", "jarak_alur_p50",
           "kerapatan_alur"]
F_HUJAN = ["hujan_maks1_rata", "hujan_maks3_rata", "hujan_p99", "hujan_rp10", "hari_lebat", "hari_sangat_lebat",
           "hujan_tahunan"]
F_LAHAN = ["lahan_bangun", "lahan_tani", "lahan_pohon", "lahan_semak_rumput", "lahan_basah", "lahan_air",
           "lahan_terbuka", "tutup_kedap", "tanah_lempung", "tanah_pasir"]
F_SUNGAI = ["jarak_sungai100_p50", "jarak_sungai1000_p50", "hulu_maks_log", "debit_maks_log", "dilintasi_sungai100",
            "jarak_pantai_p50", "pesisir"]
BERKAS = {"medan_fabdem": F_MEDAN, "hujan": F_HUJAN, "lahan": F_LAHAN, "sungai": F_SUNGAI}
GLO = "medan"                     # GLO-90, pembanding sumber DEM (A-1); kolom berawalan "glo:"
R_STATIS = ["log_padat", "log_pend", "dibi_kab_100rb", "ina_sedang_tinggi", "ina_tinggi"]
RIWAYAT = "riwayat3"              # diisi per jendela saat buka, tidak pernah di fitur_gabung

# AHP pustaka (Geodemy, RISET-KAJIAN-LUAR.md 2.1): (fitur, bobot, arah +1 = makin besar makin rawan)
AHP = [("hujan_tahunan", 25, 1), ("elev_p50", 20, -1), ("lereng_rata", 15, -1), ("kerapatan_alur", 15, 1),
       ("tutup_kedap", 10, 1), ("tanah_lempung", 8, 1), ("jarak_sungai100_p50", 4, -1)]

PULAU = {"Sumatra": "11 12 13 14 15 16 17 18 19 21", "Jawa-Bali": "31 32 33 34 35 36 51",
         "Kalimantan": "61 62 63 64 65", "Sulawesi": "71 72 73 74 75 76",
         "Nusa Tenggara-Maluku-Papua": "52 53 81 82 91 92 93 94 95 96"}
PULAU_DARI = {p: n for n, ps in PULAU.items() for p in ps.split()}


# ======================================================================== statistik (diuji di `uji`)
def auc(s, y):
    s, y = np.asarray(s, float), np.asarray(y, int)
    n1, n0 = y.sum(), len(y) - y.sum()
    if not n1 or not n0:
        return float("nan")
    urut = np.argsort(s, kind="mergesort")
    r = np.empty(len(s))
    ss = s[urut]
    i = 0
    while i < len(ss):
        j = i
        while j + 1 < len(ss) and ss[j + 1] == ss[i]:
            j += 1
        r[urut[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def auc_pr(s, y):
    """Average precision (langkah), seri diurut stabil."""
    s, y = np.asarray(s, float), np.asarray(y, int)
    o = np.argsort(-s, kind="mergesort")
    yy = y[o]
    tp = np.cumsum(yy)
    prec = tp / np.arange(1, len(yy) + 1)
    return float((prec * yy).sum() / max(1, yy.sum()))


def atas(s, y, porsi=.25):
    s, y = np.asarray(s, float), np.asarray(y, int)
    k = max(1, int(round(porsi * len(s))))
    o = np.argsort(-s, kind="mergesort")[:k]
    tp = y[o].sum()
    return float(tp / k), float(tp / max(1, y.sum()))


def kuartil_atas(nilai):
    """Sama dengan model_bahaya.kuartil_atas: batas = nilai terurut di indeks int(0,75 n)."""
    v = np.asarray(nilai, float)
    batas = np.sort(v)[int(.75 * len(v))]
    return (v >= batas).astype(int), float(batas)


def lipatan(provinsi, k=LIPAT, benih=BENIH):
    pv = sorted(set(provinsi))
    np.random.default_rng(benih).shuffle(pv)
    return {p: i % k for i, p in enumerate(pv)}


def bootstrap(fungsi, blok, ulang=ULANG, benih=BENIH, alfa=ALFA):
    """fungsi(indeks np) -> angka; resampel provinsi. -> [titik, bawah, atas]."""
    blok = np.asarray(blok)
    grup = {g: np.where(blok == g)[0] for g in sorted(set(blok.tolist()))}
    kunci = list(grup)
    rng = np.random.default_rng(benih)
    titik = fungsi(np.arange(len(blok)))
    vs = []
    for _ in range(ulang):
        pilih = rng.integers(0, len(kunci), len(kunci))
        idx = np.concatenate([grup[kunci[i]] for i in pilih])
        v = fungsi(idx)
        if v == v:
            vs.append(v)
    vs = np.sort(vs)
    return [round(float(titik), 4), round(float(np.quantile(vs, alfa / 2)), 4), round(float(np.quantile(vs, 1 - alfa / 2)), 4)]


def isi_median(Xl, Xu):
    med = np.nanmedian(Xl, axis=0)
    med = np.where(np.isnan(med), 0.0, med)
    f = lambda X: np.where(np.isnan(X), med, X)
    return f(Xl), f(Xu)


def skor_ahp(X, nama, latih, uji):
    """Skor AHP: tiap faktor -> 1..5 menurut kuintil lipatan latih (arah dibalik bila -1); jumlah berbobot."""
    tot = np.zeros(len(uji))
    wsum = 0
    for f, w, arah in AHP:
        if f not in nama:
            continue
        j = nama.index(f)
        xl = X[latih, j]
        b = np.nanquantile(xl, [.2, .4, .6, .8])
        x = X[uji, j]
        k = np.searchsorted(b, np.where(np.isnan(x), np.nanmedian(xl), x), side="right") + 1  # 1..5
        tot += w * (k if arah > 0 else 6 - k)
        wsum += w
    return tot / wsum


def skor_fr(X, y, latih, uji, desil=10):
    """Frequency ratio: tiap fitur dibagi desil (batas latih); FR kelas = porsi positif / porsi baris; dijumlah."""
    tot = np.zeros(len(uji))
    yl = y[latih]
    for j in range(X.shape[1]):
        xl = X[latih, j]
        med = np.nanmedian(xl)
        xl = np.where(np.isnan(xl), med, xl)
        b = np.unique(np.quantile(xl, np.linspace(.1, .9, desil - 1)))
        kl = np.searchsorted(b, xl, side="right")
        ku = np.searchsorted(b, np.where(np.isnan(X[uji, j]), med, X[uji, j]), side="right")
        fr = np.ones(len(b) + 1)
        for c in range(len(b) + 1):
            m = kl == c
            if m.sum() and yl.sum():
                fr[c] = (yl[m].sum() / yl.sum()) / (m.sum() / len(yl))
        tot += fr[ku]
    return tot


def latih_ml(kode, Xl, yl, Xu):
    if kode == "LR":
        from sklearn.linear_model import LogisticRegression
        a, b = isi_median(Xl, Xu)
        m, s = a.mean(0), a.std(0)
        s = np.where(s < 1e-9, 1.0, s)
        lr = LogisticRegression(C=1.0, max_iter=5000).fit((a - m) / s, yl)
        return lr.predict_proba((b - m) / s)[:, 1], lr
    if kode == "RF":
        from sklearn.ensemble import RandomForestClassifier
        a, b = isi_median(Xl, Xu)
        rf = RandomForestClassifier(n_estimators=500, min_samples_leaf=10, max_features="sqrt", random_state=BENIH,
                                    n_jobs=-1).fit(a, yl)
        return rf.predict_proba(b)[:, 1], rf
    if kode == "XGB":
        import xgboost as xgb
        m = xgb.XGBClassifier(n_estimators=500, max_depth=4, learning_rate=0.03, subsample=0.8, colsample_bytree=0.8,
                              min_child_weight=5, reg_lambda=1.0, random_state=BENIH, n_jobs=-1, tree_method="hist",
                              eval_metric="logloss").fit(Xl, yl)
        return m.predict_proba(Xu)[:, 1], m
    raise ValueError(kode)


def oof(kode, X, nama, y_latih, lip):
    """Skor di luar lipatan: latih pada provinsi lipatan lain (label jendela latih), skor provinsi lipatan ini."""
    s = np.full(len(y_latih), np.nan)
    for f in range(LIPAT):
        u = np.where(lip == f)[0]
        l = np.where(lip != f)[0]
        if kode == "AHP":
            s[u] = skor_ahp(X, nama, l, u)
        elif kode == "FR":
            s[u] = skor_fr(X, y_latih, l, u)
        else:
            s[u], _ = latih_ml(kode, X[l], y_latih[l], X[u])
    return s


def oof_kelompok(kode, X, nama, y_latih, grup):
    """Kepekaan E2: tinggalkan satu grup (pulau)."""
    s = np.full(len(y_latih), np.nan)
    for g in sorted(set(grup.tolist())):
        u = np.where(grup == g)[0]
        l = np.where(grup != g)[0]
        if kode == "AHP":
            s[u] = skor_ahp(X, nama, l, u)
        elif kode == "FR":
            s[u] = skor_fr(X, y_latih, l, u)
        else:
            s[u], _ = latih_ml(kode, X[l], y_latih[l], X[u])
    return s


def permutasi(kode, X, nama, y_latih, y_uji, lip, s_dasar, ulang=20):
    """Penurunan AUC uji bila satu fitur diacak DI DATA UJI tiap lipatan (model dilatih sekali per lipatan)."""
    rng = np.random.default_rng(BENIH)
    model = {}
    for f in range(LIPAT):
        l = np.where(lip != f)[0]
        _, model[f] = latih_ml(kode, X[l], y_latih[l], X[l][:1])
    dasar = auc(s_dasar, y_uji)
    out = {}
    for j, n in enumerate(nama):
        turun = []
        for _ in range(ulang):
            Xp = X.copy()
            Xp[:, j] = Xp[rng.permutation(len(Xp)), j]
            s = np.full(len(y_uji), np.nan)
            for f in range(LIPAT):
                u = np.where(lip == f)[0]
                l = np.where(lip != f)[0]
                if kode == "XGB":
                    s[u] = model[f].predict_proba(Xp[u])[:, 1]
                else:
                    _, b = isi_median(X[l], Xp[u])
                    if kode == "LR":
                        a, _ = isi_median(X[l], X[l])
                        m, sd = a.mean(0), a.std(0)
                        sd = np.where(sd < 1e-9, 1.0, sd)
                        s[u] = model[f].predict_proba((b - m) / sd)[:, 1]
                    else:
                        s[u] = model[f].predict_proba(b)[:, 1]
            turun.append(dasar - auc(s, y_uji))
        out[n] = round(float(np.mean(turun)), 4)
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def shap_xgb(X, y_latih, lip, nama):
    import xgboost as xgb
    tot = np.zeros(len(nama))
    for f in range(LIPAT):
        u = np.where(lip == f)[0]
        l = np.where(lip != f)[0]
        _, m = latih_ml("XGB", X[l], y_latih[l], X[u][:1])
        c = m.get_booster().predict(xgb.DMatrix(X[u]), pred_contribs=True)[:, :-1]
        tot += np.abs(c).sum(0)
    tot /= len(X)
    return dict(sorted({n: round(float(v), 4) for n, v in zip(nama, tot)}.items(), key=lambda kv: -kv[1]))


# ======================================================================== data
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def gabung():
    """Gabung fitur F dan R statis per kecamatan TANPA label; buang fitur null > 20%."""
    from bahaya import poligon_kec
    kec = poligon_kec()
    kunci = sorted(kec)
    kol, nama, sumber = {}, [], {}
    for b, fs in BERKAS.items():
        p = os.path.join(DIR, f"fitur_{b}.json")
        d = json.load(open(p, encoding="utf-8"))
        sumber[b] = {"sha": sha(p), "meta": d.get("meta")}
        for f in fs:
            kol[f] = [(d["data"].get(k) or {}).get(f) for k in kunci]
            nama.append(f)
    p = os.path.join(DIR, f"fitur_{GLO}.json")
    d = json.load(open(p, encoding="utf-8"))
    sumber[GLO] = {"sha": sha(p), "meta": d.get("meta")}
    for f in F_MEDAN:
        kol["glo:" + f] = [(d["data"].get(k) or {}).get(f) for k in kunci]
    kol["log_luas"] = [math.log10(max(kec[k]["km2"], 1e-3)) for k in kunci]
    nama.append("log_luas")
    fk = json.load(open(os.path.join(AKAR, "public/banjir/data/faktor_kec.json"), encoding="utf-8"))
    ix = {c: i for i, c in enumerate(fk["kolom"])}
    baris = {b[0]: b for b in fk["baris"]}
    g = lambda k, c: (baris.get(k) or [None] * len(ix))[ix[c]]
    padat = [g(k, "padat") for k in kunci]
    kol["log_padat"] = [None if p is None else math.log10(1 + p) for p in padat]
    kol["log_pend"] = [None if p is None else math.log10(1 + p * kec[k]["km2"]) for p, k in zip(padat, kunci)]
    kol["dibi_kab_100rb"] = [g(k, "kej_100rb_latih") for k in kunci]
    zt, zs = [g(k, "zona_tinggi") for k in kunci], [g(k, "zona_sedang") for k in kunci]
    kol["ina_sedang_tinggi"] = [None if a is None or b is None else a + b for a, b in zip(zt, zs)]
    kol["ina_tinggi"] = zt
    n = len(kunci)
    glo = ["glo:" + f for f in F_MEDAN]
    nullp = {f: sum(v is None for v in kol[f]) / n for f in nama + R_STATIS + glo}
    buang = [f for f, p in nullp.items() if p > MAKS_NULL]
    out = {"dibuat": "2026-11-26", "kunci": kunci, "fitur_F": [f for f in nama if f not in buang],
           "fitur_R": [f for f in R_STATIS if f not in buang], "dibuang_null": buang,
           "fitur_F_glo": [("glo:" + f if f in F_MEDAN else f) for f in nama
                           if ("glo:" + f if f in F_MEDAN else f) not in buang],
           "porsi_null": {f: round(p, 4) for f, p in nullp.items()}, "sumber": sumber,
           "kolom": {f: kol[f] for f in nama + R_STATIS + glo if f not in buang}}
    json.dump(out, open(GABUNG, "w", encoding="utf-8"))
    print(f"gabung: {n} kecamatan, F {len(out['fitur_F'])}, R {len(out['fitur_R'])}, dibuang {buang}")


def tulis_sidik():
    rec = {"prareg": sha(PRAREG), "kode": sha(os.path.abspath(__file__)), "fitur_gabung": sha(GABUNG),
           "label": sha(LABEL)}
    if any(v is None for v in rec.values()):
        sys.exit(f"sidik: berkas belum lengkap {rec}")
    json.dump(rec, open(SIDIK, "w", encoding="utf-8"), indent=1)
    print("sidik", rec)


def matriks(G, nama):
    return np.array([[np.nan if v is None else float(v) for v in G["kolom"][f]] for f in nama], float).T


def jumlah(lab, kunci, a, b, kolom="n_th"):
    return np.array([sum(c for t, c in (lab.get(k) or {}).get(kolom, {}).items() if a <= int(t) <= b)
                     for k in kunci], float)


def nilai_semua(skor, y, prov, pembanding_vonis):
    """AUC, AUC-PR, presisi/recall atas 25%, dan selisih AUC berpasangan dengan selang Bonferroni."""
    out = {}
    for n, s in skor.items():
        p, r = atas(s, y)
        out[n] = {"auc": bootstrap(lambda i: auc(s[i], y[i]), prov),
                  "auc_pr": round(auc_pr(s, y), 4), "presisi_atas25": round(p, 4), "recall_atas25": round(r, 4)}
    for n, b in pembanding_vonis.items():
        s, sb = skor[n], skor[b]
        out[n]["selisih_vs_" + b] = bootstrap(lambda i: auc(s[i], y[i]) - auc(sb[i], y[i]), prov)
    return out


def buka():
    if not os.path.exists(SIDIK):
        sys.exit("buka: jalankan sidik dulu")
    rec = json.load(open(SIDIK, encoding="utf-8"))
    kini = {"prareg": sha(PRAREG), "kode": sha(os.path.abspath(__file__)), "fitur_gabung": sha(GABUNG), "label": sha(LABEL)}
    if rec != kini:
        sys.exit(f"buka: sidik beda\n{rec}\n{kini}")
    fd = os.open(MULAI, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # sekali saja
    os.write(fd, b"buka 2026-11-26\n"); os.close(fd)

    G = json.load(open(GABUNG, encoding="utf-8"))
    kunci = G["kunci"]
    prov = np.array([k.split("|")[0] for k in kunci])
    pulau = np.array([PULAU_DARI.get(p, "lain") for p in prov])
    lmap = lipatan(prov.tolist())
    lip = np.array([lmap[p] for p in prov])
    lab = json.load(open(LABEL, encoding="utf-8"))["kec"]
    hasil = {"sidik": rec, "fitur_F": G["fitur_F"], "fitur_R": G["fitur_R"], "dibuang_null": G["dibuang_null"]}

    for kolom in ("n_th", "n_th_tunggal"):
        c1621, c1618, c1921, c2225 = (jumlah(lab, kunci, a, b, kolom) for a, b in
                                      ((2016, 2021), (2016, 2018), (2019, 2021), (2022, 2025)))
        yF, bF = kuartil_atas(c1621)
        yG, bG = kuartil_atas(c1921)
        yU, bU = kuartil_atas(c2225)
        XF = matriks(G, G["fitur_F"])
        XR = matriks(G, G["fitur_R"])
        XG_latih = np.column_stack([XF, XR, np.log1p(c1618)])
        XG_uji = np.column_stack([XF, XR, np.log1p(c1921)])
        namaG = G["fitur_F"] + G["fitur_R"] + [RIWAYAT]
        skor = {}
        for m in ("AHP", "FR", "LR", "RF", "XGB"):
            skor[f"{m}_F"] = oof(m, XF, G["fitur_F"], yF, lip)
        for m in ("FR", "LR", "RF", "XGB"):
            skor[f"{m}_G"] = oof_G(m, XG_latih, XG_uji, yG, lip)
        if kolom == "n_th":
            XFg = matriks(G, G["fitur_F_glo"])
            skor["XGB_F_glo"] = oof("XGB", XFg, G["fitur_F_glo"], yF, lip)
            skor["XGB_G_glo"] = oof_G("XGB", np.column_stack([XFg, XR, np.log1p(c1618)]),
                                      np.column_stack([XFg, XR, np.log1p(c1921)]), yG, lip)
        lp = G["fitur_R"].index("log_padat")
        skor["B_pend"] = np.nan_to_num(XR[:, lp], nan=np.nanmedian(XR[:, lp]))
        skor["B_riw3"] = c1921
        skor["B_riw6"] = c1621
        ii = G["fitur_R"].index("ina_sedang_tinggi")
        skor["B_ina"] = np.nan_to_num(XR[:, ii], nan=0.0)
        vonis_pair = {**{f"{m}_F": "B_pend" for m in ("AHP", "FR", "LR", "RF", "XGB")},
                      **{f"{m}_G": "B_riw3" for m in ("FR", "LR", "RF", "XGB")}}
        if kolom != "n_th":
            vonis_pair = {}
        else:
            vonis_pair_dem = {"XGB_F": "XGB_F_glo", "XGB_G": "XGB_G_glo"}
        nilai = nilai_semua(skor, yU, prov, vonis_pair)
        if kolom == "n_th":
            for n, bb in vonis_pair_dem.items():
                sa, sb = skor[n], skor[bb]
                nilai[n]["selisih_vs_" + bb] = bootstrap(lambda i: auc(sa[i], yU[i]) - auc(sb[i], yU[i]), prov)
        blok = {"label": {"batas_latih_F": bF, "batas_latih_G": bG, "batas_uji": bU, "positif_uji": int(yU.sum()),
                          "n": len(yU)}, "nilai": nilai}
        if kolom == "n_th":
            blok["vonis"] = {n: ("LOLOS" if nilai[n][f"selisih_vs_{b}"][1] > 0 else "TIDAK LOLOS")
                             for n, b in vonis_pair.items()}
            blok["vonis_dem"] = {n: ("LOLOS" if nilai[n][f"selisih_vs_{b}"][1] > 0 else "TIDAK LOLOS")
                                 for n, b in vonis_pair_dem.items()}
            # kepekaan E2 tinggalkan satu pulau (tanpa vonis)
            e2 = {}
            for m in ("AHP", "LR", "RF", "XGB"):
                e2[f"{m}_F"] = round(auc(oof_kelompok(m, XF, G["fitur_F"], yF, pulau), yU), 4)
            for m in ("LR", "RF", "XGB"):
                e2[f"{m}_G"] = round(auc(oof_kelompok_G(m, XG_latih, XG_uji, yG, pulau), yU), 4)
            e2["B_riw3"] = round(auc(c1921, yU), 4)
            e2["B_pend"] = round(auc(skor["B_pend"], yU), 4)
            blok["e2_tinggal_pulau"] = e2
            blok["auc_per_pulau"] = {n: {p: round(auc(skor[n][pulau == p], yU[pulau == p]), 4) for p in PULAU}
                                     for n in ("XGB_F", "XGB_G", "LR_G", "B_riw3", "B_pend", "B_ina", "AHP_F")}
            blok["permutasi_XGB_F"] = permutasi("XGB", XF, G["fitur_F"], yF, yU, lip, skor["XGB_F"])
            blok["permutasi_LR_F"] = permutasi("LR", XF, G["fitur_F"], yF, yU, lip, skor["LR_F"])
            blok["shap_XGB_F"] = shap_xgb(XF, yF, lip, G["fitur_F"])
            blok["shap_XGB_G"] = shap_xgb(XG_latih, yG, lip, namaG)
            blok["reliabilitas"] = {n: reliabilitas(skor[n], yU) for n in ("LR_G", "RF_G", "XGB_G", "XGB_F")}
            hasil["skor_kec"] = {n: [None if v != v else round(float(v), 5) for v in s] for n, s in skor.items()}
            hasil["kunci"] = kunci
        hasil[kolom] = blok
    json.dump(hasil, open(HASIL, "w", encoding="utf-8"))
    ringkas = {k: v for k, v in hasil.items() if k not in ("skor_kec", "kunci")}
    os.makedirs(LAB, exist_ok=True)
    json.dump(ringkas, open(os.path.join(LAB, "kerawanan_ringkas.json"), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)
    print(json.dumps(ringkas["n_th"]["vonis"], indent=1))


def oof_G(kode, XL, XU, y_latih, lip):
    """Desain G: latih pada XL (riwayat 2016-2018) label 2019-2021, skor XU (riwayat 2019-2021) di lipatan uji."""
    s = np.full(len(y_latih), np.nan)
    for f in range(LIPAT):
        u = np.where(lip == f)[0]
        l = np.where(lip != f)[0]
        if kode == "FR":
            Xc = XL.copy(); Xc[u] = XU[u]
            s[u] = skor_fr(Xc, y_latih, l, u)
        else:
            s[u], _ = latih_ml(kode, XL[l], y_latih[l], XU[u])
    return s


def oof_kelompok_G(kode, XL, XU, y_latih, grup):
    s = np.full(len(y_latih), np.nan)
    for g in sorted(set(grup.tolist())):
        u = np.where(grup == g)[0]
        l = np.where(grup != g)[0]
        s[u], _ = latih_ml(kode, XL[l], y_latih[l], XU[u])
    return s


def reliabilitas(s, y, kotak=10):
    o = np.argsort(s, kind="mergesort")
    out = []
    for b in np.array_split(o, kotak):
        out.append([round(float(np.mean(s[b])), 3), round(float(np.mean(y[b])), 3)])
    brier = float(np.mean((s - y) ** 2))
    return {"kotak": out, "brier": round(brier, 4), "brier_iklim": round(float(np.mean((y.mean() - y) ** 2)), 4)}


# ======================================================================== swauji luring
def uji():
    rng = np.random.default_rng(1)
    assert abs(auc([1, 2, 3, 4], [0, 0, 1, 1]) - 1) < 1e-12
    assert abs(auc([1, 1, 1, 1], [0, 1, 0, 1]) - .5) < 1e-12
    assert abs(auc([4, 3, 2, 1], [0, 0, 1, 1])) < 1e-12
    assert abs(auc_pr([4, 3, 2, 1], [1, 1, 0, 0]) - 1) < 1e-12
    y, b = kuartil_atas([0, 0, 0, 0, 1, 2, 3, 9])
    assert b == 3 and y.tolist() == [0, 0, 0, 0, 0, 0, 1, 1]
    # lipatan: provinsi tidak pernah di dua lipatan
    prov = np.repeat([f"{i:02d}" for i in range(20)], 30)
    lm = lipatan(prov.tolist())
    assert len(set(lm.values())) == LIPAT and all(len({lm[p]}) == 1 for p in prov)
    # data mainan: y bergantung x0 (rendah = rawan); x1 derau
    n = len(prov)
    X = rng.normal(size=(n, 3))
    X[rng.random(n) < .05, 2] = np.nan
    p = 1 / (1 + np.exp(3 * X[:, 0]))
    yl = (rng.random(n) < p).astype(int)
    yu = (rng.random(n) < p).astype(int)
    lip = np.array([lm[q] for q in prov])
    nama = ["elev_p50", "x1", "x2"]
    for m in ("LR", "RF", "XGB", "FR"):
        a = auc(oof(m, X, nama, yl, lip), yu)
        assert a > .7, (m, a)
    # AHP: arah -1 pada elev_p50 -> AUC tinggi; arah dibalik -> rendah
    s = oof("AHP", X, nama, yl, lip)
    assert auc(s, yu) > .7
    # mutasi: label acak -> model tidak boleh tampak bagus di uji
    ya = rng.permutation(yl)
    assert auc(oof("XGB", X, nama, ya, lip), yu) < .65
    # FR memakai batas dari lipatan latih saja: mengubah nilai baris uji tidak mengubah skor baris uji lain
    l, u = np.where(lip != 0)[0], np.where(lip == 0)[0]
    s1 = skor_fr(X, yl, l, u)
    X2 = X.copy(); X2[u[0], 0] = 99.0
    s2 = skor_fr(X2, yl, l, u)
    assert np.allclose(s1[1:], s2[1:])
    # desain G: riwayat jendela latih dan uji tidak tumpang tindih
    lab = {"a": {"n_th": {"2016": 1, "2018": 2, "2019": 4, "2021": 1, "2022": 7}}}
    assert jumlah(lab, ["a", "b"], 2016, 2018).tolist() == [3, 0]
    assert jumlah(lab, ["a"], 2019, 2021).tolist() == [5]
    assert jumlah(lab, ["a"], 2022, 2025).tolist() == [7]
    # bootstrap: deterministik dan selang memuat titik
    r1 = bootstrap(lambda i: auc(p[i], yu[i]), prov, ulang=50)
    r2 = bootstrap(lambda i: auc(p[i], yu[i]), prov, ulang=50)
    assert r1 == r2 and r1[1] <= r1[0] <= r1[2]
    print("uji kw_model: hijau")


if __name__ == "__main__":
    perintah = sys.argv[1] if len(sys.argv) > 1 else "uji"
    {"uji": uji, "gabung": gabung, "sidik": tulis_sidik, "buka": buka}[perintah]()
