"""HH-11: uji bahaya hulu ke hilir (ALGORITMA 8): peta bahaya InaRISK lawan genangan radar teramati.
Tingkat kecamatan (Spearman g lawan b, lawan pembanding kepadatan dan riwayat DIBI) dan tingkat sel (lift, AUC kelas, bootstrap berblok 0,05 derajat).
Fungsi di sini murni (tanpa jaringan, tanpa berkas data): `vonis` menerima hasil per kejadian uji yang disiapkan pemuat data. Pemuat nyata (cuplikan kelas
ke ImageServer InaRISK, GFM per kejadian) TIDAK ada di berkas ini: ia butuh jaringan dan daftar kejadian uji yang belum dipilih, dan `jalan` menolak sampai
hulu_hilir_kriteria.py prasyarat --uji-bahaya lulus. Tanpa vonis `lulus`, bahaya.py dan bahaya.json tidak disentuh dan angka tampil berpil hipotesis.
Pakai: python3 -I scripts/siklus/hulu_hilir_bahaya.py uji | jalan
"""
import importlib.util, json, math, os, random, sys

AB = os.path.dirname(os.path.abspath(__file__))


def _kri():
    s = importlib.util.spec_from_file_location("hulu_hilir_kriteria_hh", os.path.join(AB, "hulu_hilir_kriteria.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def peringkat(x):
    """peringkat rata-rata (1 = terkecil); seri berbagi rata-rata"""
    urut = sorted(range(len(x)), key=lambda i: x[i])
    r, i = [0.0] * len(x), 0
    while i < len(urut):
        j = i
        while j + 1 < len(urut) and x[urut[j + 1]] == x[urut[i]]:
            j += 1
        for k in range(i, j + 1):
            r[urut[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    """None bila kurang dari 3 pasangan atau salah satu konstan (bukan 0)"""
    if len(x) != len(y) or len(x) < 3:
        return None
    a, b = peringkat(x), peringkat(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = sum((v - ma) ** 2 for v in a), sum((v - mb) ** 2 for v in b)
    return None if va == 0 or vb == 0 else sum((p - ma) * (q - mb) for p, q in zip(a, b)) / math.sqrt(va * vb)


def auc_kelas(genang, kering):
    """peluang kelas sel genang > kelas sel kering (seri setengah); None bila salah satu kosong"""
    if not genang or not kering:
        return None
    return sum((g > k) + 0.5 * (g == k) for g in genang for k in kering) / (len(genang) * len(kering))


def lift(genang, kering, tinggi=3):
    """P_g / P_k dengan P bagian sel kelas >= tinggi; None bila sel kosong atau P_k = 0 (bukan tak hingga, bukan 0)"""
    if not genang or not kering:
        return None
    pg, pk = sum(c >= tinggi for c in genang) / len(genang), sum(c >= tinggi for c in kering) / len(kering)
    return None if pk == 0 else pg / pk


def _blok(sel, derajat):
    return (math.floor(sel[0] / derajat), math.floor(sel[1] / derajat))


def selang(stat, unit, blok_fn, ulang, seed, ci=95):
    """bootstrap berblok: `unit` daftar unit (sel atau kecamatan) dengan blok_fn(unit) -> kunci blok; blok diresampel utuh.
    -> (bawah, atas) persentil atau None bila statistik tak terdefinisi pada terlalu banyak ulangan (kurang dari separuh)."""
    per = {}
    for u in unit:
        per.setdefault(blok_fn(u), []).append(u)
    kunci = list(per)
    rng, h = random.Random(seed), []
    for _ in range(ulang):
        s = stat([u for k in (rng.choice(kunci) for _ in kunci) for u in per[k]])
        if s is not None:
            h.append(s)
    if len(h) < ulang / 2:
        return None
    h.sort()
    a = (100 - ci) / 200
    return h[int(a * (len(h) - 1))], h[int((1 - a) * (len(h) - 1))]


def uji_sel(S_g, S_k, kri):
    """S_g, S_k: [(lat, lon, kelas 0..3)] sel genang baru lawan sel kering sah; -> lift, AUC, selang 95 persen (lift)."""
    b = kri["bahaya"]
    g, k = [c for *_, c in S_g], [c for *_, c in S_k]
    tinggi = b["sel"]["kelas_tinggi"]
    dr = b["bootstrap"]["blok_derajat"]
    L = lift(g, k, tinggi)
    # satu bootstrap atas gabungan: resampel blok, hitung ulang lift pada genang dan kering dari blok yang sama
    sel = [(la, lo, c, 1) for la, lo, c in S_g] + [(la, lo, c, 0) for la, lo, c in S_k]
    stat = lambda u: lift([x[2] for x in u if x[3]], [x[2] for x in u if not x[3]], tinggi)
    return {"n_genang": len(g), "n_kering": len(k), "lift": None if L is None else round(L, 3), "auc": None if auc_kelas(g, k) is None else round(auc_kelas(g, k), 3),
            "selang_lift": selang(stat, sel, lambda u: _blok(u, dr), b["bootstrap"]["ulang"], b["bootstrap"]["seed"], b["bootstrap"]["ci_persen"])}


def uji_kecamatan(baris, kri):
    """baris [{g, b, kepadatan, riwayat, blok}] kecamatan sah satu kejadian uji. -> rho bahaya, pembanding, dan selisih berpasangan dengan selang."""
    b = kri["bahaya"]
    rho = lambda u, kol: spearman([x["g"] for x in u], [x[kol] for x in u])
    out = {"n": len(baris), "rho_bahaya": rho(baris, "b"), "rho_kepadatan": rho(baris, "kepadatan"), "rho_riwayat": rho(baris, "riwayat")}
    for nama, kol in (("kepadatan", "kepadatan"), ("riwayat", "riwayat")):
        def sel_(u, kol=kol):
            a, c = rho(u, "b"), rho(u, kol)
            return None if a is None or c is None else a - c
        out[f"selang_selisih_{nama}"] = selang(sel_, baris, lambda x: x["blok"], b["bootstrap"]["ulang"], b["bootstrap"]["seed"], b["bootstrap"]["ci_persen"])
    ok = lambda s: s is not None and s[0] > 0
    out["mengalahkan"] = bool(ok(out["selang_selisih_kepadatan"]) and ok(out["selang_selisih_riwayat"]))
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items()}


def vonis(hasil, kri):
    """hasil: [{kejadian, sel: uji_sel(...), kecamatan: uji_kecamatan(...)}] untuk kejadian uji sah. Aturan Q13 (dikunci di kriteria).
    -> {"vonis": lulus|tidak_terbukti|tak_dapat_dinilai, "lulus_sel", "lulus_kecamatan", "dari", ...}. Tidak pernah ditulis 'aman' atau sebab."""
    l, n_min = kri["bahaya"]["lulus"], kri["bahaya"]["lulus"]["dari_kejadian_uji"]
    # sah = punya sel genang dan sel kering teramati; lift None pada kejadian sah (P_k = 0) dihitung GAGAL (kriteria lift_tak_terdefinisi, 2 Des 2026)
    sah = [h for h in hasil if h.get("sel") and h["sel"].get("n_genang", 0) > 0 and h["sel"].get("n_kering", 0) > 0]
    if len(sah) < n_min:
        return {"vonis": "tak_dapat_dinilai", "dari": len(sah), "dibutuhkan": n_min, "alasan": f"kejadian uji sah {len(sah)} dari {n_min}"}
    tanpa_tinggi = [h.get("kejadian") for h in sah if h["sel"]["lift"] is None]
    sel_ok = sum(1 for h in sah if h["sel"]["lift"] is not None and h["sel"]["lift"] >= l["lift_min"] and h["sel"]["selang_lift"] and h["sel"]["selang_lift"][0] > l["batas_bawah_selang_lift_min_eksklusif"])
    kec_ok = sum(1 for h in sah if (h.get("kecamatan") or {}).get("mengalahkan"))
    lulus = sel_ok >= l["kejadian_lulus_min"] and kec_ok >= l["kecamatan_mengalahkan_pembanding_min"]
    out = {"vonis": "lulus" if lulus else "tidak_terbukti", "lulus_sel": sel_ok, "lulus_kecamatan": kec_ok, "dari": len(sah)}
    if tanpa_tinggi:
        out["dihitung_gagal"] = {"kejadian": tanpa_tinggi, "alasan": l["lift_tak_terdefinisi"]["alasan_vonis"]}
    return out


def uji():
    kri = json.load(open(os.path.join(AB, "hulu_hilir_kriteria.json")))
    kri["bahaya"]["bootstrap"]["ulang"] = 200   # uji: cukup untuk jawaban diketahui
    # spearman dengan seri; konstan -> None
    assert abs(spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1) < 1e-9 and abs(spearman([1, 2, 3, 4], [4, 3, 2, 1]) + 1) < 1e-9
    assert spearman([1, 1, 1], [1, 2, 3]) is None and spearman([1, 2], [1, 2]) is None
    # lift dan AUC: kelas genang jelas lebih tinggi -> lift besar, AUC > 0,9; peta acak (sel genang dan kering seragam) -> lift sekitar 1, AUC sekitar 0,5
    rng = random.Random(7)
    unik = lambda n, f: [(rng.uniform(0, 1.0), rng.uniform(0, 1.0), f()) for _ in range(n)]
    tajam = uji_sel(unik(400, lambda: rng.choice([2, 3, 3, 3])), unik(400, lambda: rng.choice([0, 0, 1, 3])), kri)
    assert tajam["lift"] > 2 and tajam["auc"] > 0.7 and tajam["selang_lift"][0] > 1, tajam
    acak = uji_sel(unik(800, lambda: rng.choice([0, 1, 2, 3])), unik(800, lambda: rng.choice([0, 1, 2, 3])), kri)
    assert 0.8 < acak["lift"] < 1.25 and 0.45 < acak["auc"] < 0.55 and acak["selang_lift"][0] < 1 < acak["selang_lift"][1], acak
    # di luar zona dihitung kelas 0 (sudah di masukan); tanpa sel kering: None, bukan 0 atau tak hingga
    assert lift([3, 3], []) is None and lift([3], [0, 0]) is None and auc_kelas([], [1]) is None
    # kecamatan: bahaya mengikuti genangan, kepadatan dan riwayat acak -> mengalahkan; bahaya acak -> tidak
    gg = [rng.random() for _ in range(60)]
    baris = lambda b: [{"g": g, "b": bb, "kepadatan": rng.random(), "riwayat": rng.random(), "blok": i % 12} for i, (g, bb) in enumerate(zip(gg, b))]
    assert uji_kecamatan(baris([g + rng.gauss(0, .05) for g in gg]), kri)["mengalahkan"]
    assert not uji_kecamatan(baris([rng.random() for _ in gg]), kri)["mengalahkan"]
    # vonis: kurang dari enam -> tak_dapat_dinilai; enam kejadian ber-lift tinggi dan kecamatan menang -> lulus; sel tidak cukup -> tidak_terbukti
    ok = {"sel": {"n_genang": 50, "n_kering": 50, "lift": 2.0, "selang_lift": [1.3, 3.0]}, "kecamatan": {"mengalahkan": True}}
    buruk = {"sel": {"n_genang": 50, "n_kering": 50, "lift": 1.0, "selang_lift": [0.8, 1.2]}, "kecamatan": {"mengalahkan": False}}
    assert vonis([ok] * 5, kri)["vonis"] == "tak_dapat_dinilai"
    assert vonis([ok] * 6, kri)["vonis"] == "lulus" and vonis([ok] * 4 + [buruk] * 2, kri)["vonis"] == "lulus" and vonis([ok] * 3 + [buruk] * 3, kri)["vonis"] == "tidak_terbukti"
    assert vonis([{"sel": {"n_genang": 0, "n_kering": 0, "lift": None}}] * 6, kri)["vonis"] == "tak_dapat_dinilai", "tanpa sel teramati: tak dapat dinilai"
    nol = {"kejadian": "KJ-X", "sel": {"n_genang": 50, "n_kering": 50, "lift": None, "selang_lift": None}, "kecamatan": {"mengalahkan": True}}
    v = vonis([ok] * 3 + [nol] * 3, kri)
    assert v["vonis"] == "tidak_terbukti" and v["dihitung_gagal"]["alasan"] == "tidak ada kejadian di kelas tinggi", "P_k = 0 dihitung gagal dan dicatat"
    assert vonis([ok] * 4 + [nol] * 2, kri)["vonis"] == "lulus", "empat dari enam tetap lulus"
    print("hulu_hilir_bahaya uji ok")


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "uji"
    if m == "uji":
        uji()
    elif m == "jalan":
        K = _kri()
        try:
            K.prasyarat(uji_bahaya=True)
        except K.Tolak as e:
            sys.exit(f"DITOLAK: {e}")
        sys.exit("pemuat data uji bahaya (cuplikan InaRISK dan GFM per kejadian uji) belum ditulis: butuh daftar kejadian uji dan izin jaringan pemilik")
    else:
        sys.exit(__doc__)
