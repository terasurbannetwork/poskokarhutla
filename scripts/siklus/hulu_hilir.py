"""HH-05 dan HH-07 (paket data/kajian-bnpb/hulu-hilir): perakit hulu ke hilir per kejadian, bentuk JSON `hulu_hilir/1` (DESAIN-TEKNIS 7 dan 9).

Perakit TIDAK menghitung Hansen, DEM, hujan, atau GFM sendiri: ia memanggil modul banjir (hulu_hilir_dem, hulu_hilir_sempadan, hulu_hilir_hujan,
hulu_hilir_resmi) atau membaca masukan kering dari fixture, lalu menyusun label waktu (K6), turunan lereng dan zona, genangan per zona (HH-07),
`validasi`, dan ringkasan 1.500 byte. Tanpa jaringan kecuali `jalan` tanpa --kering DAN dengan --izinkan-jaringan (izin pemilik, aturan unduh).
Sub-DAS "?" = titik di luar sub-DAS (geometri DAS tersederhanakan): tampil terpisah, tidak dibuang dan tidak digabung ke sub-DAS mana pun.
Bagian bekas longsor (K11) tidak dirakit di sini: HH-19 menaruhnya lewat `longsor=` bila ada; bila tidak, `kosong` mencatat alasannya.
Pakai: python3 -I scripts/siklus/hulu_hilir.py uji
       python3 -I scripts/siklus/hulu_hilir.py jalan --kj KJ --kering [--masukan BERKAS] [--keluar DIR]
       python3 -I scripts/siklus/hulu_hilir.py jalan --kj KJ --mulai TGL --kab "11|Aceh Tamiang" --izinkan-jaringan   (nyata; belum dijalankan, menunggu izin pemilik)
"""
import argparse, collections, datetime as dt, importlib.util, json, math, os, re, sys, tempfile

AB = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(AB, "../.."))
FIXTURE = os.path.join(AKAR, "tests/siklus/fixtures/hulu_hilir_kering.json")
KELUAR = os.path.join(AKAR, "data/raw/siklus/hulu_hilir")
KRITERIA = os.path.join(AB, "hulu_hilir_kriteria.json")
TAHUN_AKHIR_HANSEN = 2025   # v1.13
MAKS_DAS = 3   # ALGORITMA 1
BATAS_R2, BATAS_RINGKAS = 100_000, 1500
KELAS, ZONA = ("<25", "25-40", ">40", "tak"), ("hulu", "tengah", "hilir", "tak")
_K = json.load(open(KRITERIA, encoding="utf-8"))["ambang"]   # satu sumber ambang: hulu_hilir_kriteria.json (HIPOTESIS Q18)
CAKUPAN_DEM_MIN, DERAU_HA = _K["cakupan_dem_min"], float(_K["derau_ha"])
MIN_KM2, PLAFON_KM2 = float(_K["das_min_km2"]), float(_K["das_plafon_km2"])
TERLARANG_KUNCI = {"total", "jumlah_gabungan", "rata"}
# ALGORITMA 9: kata terlarang (satu-satunya daftar). "membuktikan" lolos hanya bila didahului "tidak" atau "belum".
KATA = re.compile(r"\b(menyebabkan|akibat|gara-gara|pemicu|aman|tidak banjir|surut|terdampak|memperparah|melindungi|karena penebangan|akibat deforestasi)\b", re.I)
MEMBUKTIKAN = re.compile(r"(?<!tidak )(?<!belum )\bmembuktikan\b", re.I)
KUNCI_KOORDINAT = {"lat", "lon", "koordinat", "titik"}


def _muat(rel, nama):
    s = importlib.util.spec_from_file_location(nama, os.path.join(AKAR, rel))
    m = importlib.util.module_from_spec(s)
    sys.modules.setdefault(nama, m)
    s.loader.exec_module(m)
    return m


def _banjir(nama):   # modul banjir hanya dibaca; sys.path ke scripts/banjir agar `import umum, wilayah, bukti_das` di dalamnya jalan
    p = os.path.join(AKAR, "scripts/banjir")
    if p not in sys.path:
        sys.path.insert(0, p)
    return _muat(f"scripts/banjir/{nama}.py", "hh_" + nama)


def _ha(v):
    return None if v is None else round(v, 1)


# ---------------------------------------------------------------- 1. memilih DAS (ALGORITMA 1, Q7)
def pilih_das(urutan, milik, attr, hulu, min_km2=MIN_KM2, plafon=PLAFON_KM2, maks=MAKS_DAS):
    """urutan [kunci kecamatan 'prov|kab|kec'] menurut genangan (atau Siaga/Awas, atau semua anggota); milik {kecamatan: id sub-DAS};
    attr {id: (next_down, sub_km2, up_km2)}; hulu(attr, id) -> set id. -> {"status": "ok"|"tanpa_das", "das": [id]}.
    Tiap kab: sub-DAS terbesar bertangkapan min..plafon yang memuat pusat kecamatan kab itu. Yang sudah tercakup dilewati; yang memuat pilihan lama menggantikannya."""
    per_kab = collections.defaultdict(list)
    for k, i in milik.items():
        if i in attr:
            per_kab[k.rsplit("|", 1)[0]].append((attr[i][2], i))
    pilih = []
    for kec in urutan:
        ok = [x for x in per_kab.get(kec.rsplit("|", 1)[0], ()) if min_km2 <= x[0] <= plafon]
        if not ok:
            continue
        i = max(ok)[1]
        if any(i in hulu(attr, o) for o in pilih):
            continue
        h = hulu(attr, i)
        ganti = [o for o in pilih if o in h]
        if ganti:
            pilih = [o for o in pilih if o not in ganti]
            pilih.insert(0, i)
        else:
            pilih.append(i)
        if len(pilih) >= maks:
            break
    return {"status": "ok", "das": pilih} if pilih else {"status": "tanpa_das", "das": [], "alasan": "tidak ada kecamatan yang terpetakan ke sub-DAS bertangkapan 300 sampai 25.000 km2"}


# ---------------------------------------------------------------- 3. label waktu (K6, D9)
def label_waktu(t, Y, tahun_akhir=TAHUN_AKHIR_HANSEN):
    if Y > tahun_akhir:
        return "sebelum" if t <= tahun_akhir else "belum_tercakup"
    return "sebelum" if t < Y else "tahun_kejadian" if t == Y else "sesudah"


def tabel_label(tahun, Y, tahun_akhir=TAHUN_AKHIR_HANSEN):
    """tahun {"2001": {kelas: ha}} -> {"sebelum": {kelas: ha}, "tahun_kejadian": {...}|None, "sesudah": {...}|None, "belum_tercakup": bool}.
    Y di luar rilis Hansen: tahun_kejadian dan sesudah None (belum tercakup, bukan 0); semua tahun yang ada tetap 'sebelum'."""
    out = {"sebelum": {}, "tahun_kejadian": {}, "sesudah": {}}
    for t, d in tahun.items():
        lb = label_waktu(int(t), Y, tahun_akhir)
        if lb in out:
            for c, v in d.items():
                out[lb][c] = round(out[lb].get(c, 0.0) + v, 1)
    belum = Y > tahun_akhir
    if belum:
        out["tahun_kejadian"] = out["sesudah"] = None
    return {**out, "belum_tercakup": belum}


def kali_median(tahun_total, Y, n=5):
    """hilang(Y) / median hilang(Y-n..Y-1); tanpa kesimpulan. None bila Y tak tercakup atau pembanding kurang dari n tahun atau median 0."""
    if Y > TAHUN_AKHIR_HANSEN:
        return None
    pb = sorted(tahun_total.get(str(y)) for y in range(Y - n, Y) if tahun_total.get(str(y)) is not None)
    if len(pb) < n or pb[n // 2] <= 0 or tahun_total.get(str(Y)) is None:
        return None
    return {"nilai": round(tahun_total[str(Y)] / pb[n // 2], 2), "tahun_pembanding": n}


# ---------------------------------------------------------------- 2. turunan lereng dan zona (ALGORITMA 2)
def turunan(awal, hilang, kelas):
    """awal {c: {luas_ha, hutan_awal_ha}}, hilang {c: ha} (satu label waktu) -> per kelas porsi_hutan, porsi_hilang, laju, selisih_porsi (poin persen).
    Kelas 'tak' di luar pembilang dan penyebut, hilangnya ditulis terpisah. Hutan awal 0: tanpa laju (None)."""
    pk = [c for c in kelas if c != "tak"]
    hut = sum(awal.get(c, {}).get("hutan_awal_ha", 0.0) for c in pk)
    hl = sum((hilang or {}).get(c, 0.0) for c in pk)
    out = {}
    for c in pk:
        h0, v = awal.get(c, {}).get("hutan_awal_ha", 0.0), (hilang or {}).get(c)
        ph = None if hut <= 0 else h0 / hut * 100
        pv = None if (v is None or hl <= 0) else v / hl * 100
        out[c] = {"hutan_awal_ha": _ha(h0), "hilang_ha": _ha(v), "porsi_hutan": _ha(ph), "porsi_hilang": _ha(pv),
                  "laju": None if (v is None or h0 <= 0) else round(v / h0 * 100, 2),
                  "selisih_porsi": None if (ph is None or pv is None) else _ha(pv - ph)}
    out["tak"] = {"hilang_ha": _ha((hilang or {}).get("tak"))}
    return out


def blok_dem(r, Y, kelas, cakupan_min=CAKUPAN_DEM_MIN):
    """r = hulu_hilir_dem.ringkas()[sasaran]: tabel lereng/zona beserta label dan turunan. cakupan_dem di bawah batas -> angka kelas tidak tampil."""
    cak = r.get("cakupan_dem")
    if cak is None or cak < cakupan_min:
        return {"cakupan_dem": cak, "status": "dem_tidak_cukup", "alasan": "DEM tidak cukup untuk DAS ini"}
    out = {"cakupan_dem": cak, "status": "ok"}
    for nama, ks in (("lereng", KELAS), ("zona", ZONA)):
        t = r[nama]
        lab = tabel_label(t["tahun"], Y)
        out[nama] = {"awal": t["awal"], "tahun": t["tahun"], "label": lab,
                     "turunan": {lb: turunan(t["awal"], lab[lb], ks) for lb in ("sebelum", "tahun_kejadian", "sesudah") if lab[lb] is not None}}
    out["lereng"]["kepekaan"] = r["lereng"]["kepekaan"]
    return out


# ---------------------------------------------------------------- HH-07: genangan per zona (ALGORITMA 5)
def zona_genangan(titik, kec_sah=None):
    """titik [(ha, zona, di_das)] genangan baru dari banjir_gfm (kab sah saja; pemanggil menyaringnya). Zona 'tak' dan 'luar_das' tampil terpisah dan tidak masuk penyebut.
    -> {"ha": {zona: ha}, "porsi": {hulu, tengah, hilir} persen, "luar_das_ha", "tak_ha"}; tanpa area di satu zona = None di porsi, bukan 0."""
    ha = collections.defaultdict(float)
    luar = 0.0
    for h, z, di in titik:
        if not di:
            luar += h
        else:
            ha[z] += h
    pembagi = sum(ha[z] for z in ("hulu", "tengah", "hilir"))
    return {"ha": {z: _ha(ha[z]) for z in ("hulu", "tengah", "hilir")}, "tak_ha": _ha(ha["tak"]), "luar_das_ha": _ha(luar),
            "porsi": {z: (None if pembagi <= 0 else round(ha[z] / pembagi * 100, 1)) for z in ("hulu", "tengah", "hilir")}}


def blok_genangan(gfm, titik_zona, resmi=None, kesepakatan=None):
    """gfm = berkas banjir_gfm (atau None); titik_zona = hasil zona_genangan atau None. Bila GFM belum ada: bagian 'belum ada', bagian lain tetap jalan."""
    if not gfm:
        g = {"status": "belum_ada", "alasan": "genangan radar (banjir_gfm) belum dihitung untuk kejadian ini"}
    else:
        kab = gfm.get("kab", [])
        sah = [k for k in kab if k.get("sah")]
        g = {"status": "ok" if sah else "tanpa_kab_sah", "kab_sah": len(sah), "kab_semua": len(kab),
             "kab_dikeluarkan": [{"kab4": k.get("kab4"), "alasan": k.get("alasan") or k.get("status")} for k in kab if not k.get("sah")],
             "zona": titik_zona, "sumber": "Copernicus GFM", "ringkas_gfm": gfm.get("ringkas")}
    return {"gfm": g, "resmi": list(resmi or []), "kesepakatan": kesepakatan}


# ---------------------------------------------------------------- hujan (ALGORITMA 6)
def blok_hujan(imerg, chirps):
    """IMERG dan CHIRPS berdampingan; tidak dirata-rata. imerg/chirps boleh None atau berstatus tidak_tersedia (token Earthdata tidak ada): ditulis alasan, bukan 0."""
    def ok(x):
        return isinstance(x, dict) and x.get("status") == "ok"
    out = {"imerg": imerg if ok(imerg) else {"status": "tidak_tersedia", "alasan": (imerg or {}).get("alasan", "tidak dibaca")},
           "chirps": chirps if ok(chirps) else {"status": "tidak_tersedia", "alasan": (chirps or {}).get("alasan", "tidak dibaca")}, "rasio": None}
    if ok(imerg) and ok(chirps) and imerg.get("curah_jendela_mm") and chirps.get("t3_mm"):
        r = round(imerg["curah_jendela_mm"] / chirps["t3_mm"], 2)
        out["rasio"] = {"nilai": r, "catatan": "jendela IMERG enam hari lawan tiga hari berurutan terbesar CHIRPS; dua produk, tidak dirata-rata" + ("; dua produk berbeda jauh" if not 0.5 <= r <= 2 else "")}
    return out


# ---------------------------------------------------------------- perakit
def rakit(m, kriteria_sidik=None, versi=1):
    """m: masukan {"kejadian": {id, mulai, jenis}, "das": [{hybas_id, luas_km2, bbox, n_subdas, hutan_hilang_tahun {th: ha}, ringkas (dem.ringkas()['das'] atau ['subdas'][i]),
    subdas {id: ringkas}, sempadan (atau None), zona_genangan (atau None)}], "hujan" {imerg, chirps}, "gfm" (banjir_gfm atau None), "resmi", "longsor", "bahaya"}.
    Bagian yang tidak ada masuk `kosong` dengan alasan; angkanya None, tidak pernah 0."""
    kej = m["kejadian"]
    Y = int(kej["mulai"][:4])
    kosong = []
    das = []
    for d in m["das"]:
        r = d["ringkas"]
        e = {"hybas_id": d["hybas_id"], "luas_km2": d["luas_km2"], "bbox": d.get("bbox"), "n_subdas": d.get("n_subdas"), "hutan_hilang_tahun": d["hutan_hilang_tahun"],
             "kali_median": kali_median(d["hutan_hilang_tahun"], Y)}
        e.update(blok_dem(r, Y, KELAS))
        e["subdas"] = [{"id": i, "luas_km2": s.get("luas_km2"), **blok_dem(s["ringkas"], Y, KELAS)} for i, s in sorted(d.get("subdas", {}).items(), key=lambda x: str(x[0]))]
        if d.get("sempadan"):
            e["sempadan"] = d["sempadan"]
        else:
            e["sempadan"] = None
            kosong.append({"bagian": f"sempadan:{d['hybas_id']}", "alasan": "garis sungai HydroRIVERS belum dibaca untuk DAS ini"})
        if e["status"] != "ok":
            kosong.append({"bagian": f"dem:{d['hybas_id']}", "alasan": e["alasan"]})
        e["zona_genangan"] = d.get("zona_genangan")
        das.append(e)
    gfm_ada = m.get("gfm") is not None
    if not gfm_ada:
        kosong.append({"bagian": "genangan_gfm", "alasan": "banjir_gfm belum ada untuk kejadian ini"})
    if not m.get("longsor"):
        kosong.append({"bagian": "longsor", "alasan": "detektor bekas longsor (LT-15) belum dikalibrasi; tidak ada angka"})
    hj = blok_hujan((m.get("hujan") or {}).get("imerg"), (m.get("hujan") or {}).get("chirps"))
    for k in ("imerg", "chirps"):
        if hj[k]["status"] != "ok":
            kosong.append({"bagian": f"hujan_{k}", "alasan": hj[k].get("alasan", "tidak dibaca")})
    zg = das[0].get("zona_genangan") if das else None
    doc = {"skema": "hulu_hilir/1",
           "kejadian": {"id": kej["id"], "mulai": kej["mulai"], "jenis": kej.get("jenis"), "tahun": Y, "tahun_akhir_hansen": TAHUN_AKHIR_HANSEN},
           "das": das, "longsor": m.get("longsor"), "hujan": hj,
           "genangan": blok_genangan(m.get("gfm"), zg, m.get("resmi"), m.get("kesepakatan")),
           "bahaya": m.get("bahaya") or {"status": "belum_dinilai"},
           "metode": {"sumber": {"hutan": "Hansen/UMD/Google/USGS/NASA GFC v1.13 (2001 sampai 2025)", "dem": "Copernicus GLO-30", "das": "HydroBASINS lev 9",
                                 "genangan": "Copernicus GFM", "hujan": "IMERG 30 menit dan CHIRPS v3"},
                      "ambang": {"cakupan_dem_min": CAKUPAN_DEM_MIN, "derau_ha": DERAU_HA, "das_min_km2": MIN_KM2, "das_plafon_km2": PLAFON_KM2, "status": "HIPOTESIS (Q18)"},
                      "sidik_kriteria": kriteria_sidik, "versi": versi, "pil": "hipotesis"},
           "kosong": kosong}
    validasi(doc)
    return doc


def _teks(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _teks(v)
    elif isinstance(x, list):
        for v in x:
            yield from _teks(v)


def _kunci(x, jalur=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield f"{jalur}/{k}", k
            yield from _kunci(v, f"{jalur}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _kunci(v, f"{jalur}[{i}]")


def masalah(doc):
    """-> daftar masalah (DESAIN-TEKNIS 9): kata terlarang, kunci terlarang, koordinat, ukuran, nol di bagian kosong, tahun kejadian menyusup ke 'sebelum', jumlah kelas lawan hilang DAS."""
    m = []
    if doc.get("skema") != "hulu_hilir/1":
        m.append("skema bukan hulu_hilir/1")
    for t in _teks(doc):
        if KATA.search(t) or MEMBUKTIKAN.search(t):
            m.append(f"kata terlarang di teks: {t[:60]}")
    for j, k in _kunci(doc):
        if k in TERLARANG_KUNCI:
            m.append(f"kunci terlarang {j}")
        if k in KUNCI_KOORDINAT:
            m.append(f"koordinat tidak boleh di berkas ini: {j}")
    if len(json.dumps(doc, ensure_ascii=False, separators=(",", ":"))) > BATAS_R2:
        m.append(f"ukuran melebihi {BATAS_R2} B")
    Y = doc["kejadian"]["tahun"]
    for d in doc["das"]:
        if d.get("status") != "ok":
            if any(d.get(k) for k in ("lereng", "zona")):
                m.append(f"DAS {d['hybas_id']}: angka kelas tampil padahal DEM tidak cukup")
            continue
        for nama in ("lereng", "zona"):
            t = d[nama]["tahun"]
            sebelum = {}
            for th, kl in t.items():
                if int(th) >= Y and Y <= TAHUN_AKHIR_HANSEN:
                    continue
                for c, v in kl.items():
                    sebelum[c] = sebelum.get(c, 0.0) + v
            lb = d[nama]["label"]["sebelum"]
            for c in set(sebelum) | set(lb):
                if abs(sebelum.get(c, 0.0) - lb.get(c, 0.0)) > 0.15:
                    m.append(f"DAS {d['hybas_id']}: label 'sebelum' {nama}/{c} tidak sama dengan tahun < {Y} (tahun kejadian tercampur)")
        for th, ha in d["hutan_hilang_tahun"].items():
            jml = sum(d["lereng"]["tahun"].get(th, {}).values())
            if abs(jml - ha) > 1.0 * len(KELAS):
                m.append(f"DAS {d['hybas_id']}: jumlah kelas lereng {th} ({jml:.1f}) tidak sama dengan hutan hilang DAS ({ha})")
    for k in doc.get("kosong", []):
        b = k["bagian"]
        if b == "longsor" and doc.get("longsor"):
            m.append("bagian kosong 'longsor' tetapi berisi")
        if b == "genangan_gfm" and (doc["genangan"]["gfm"].get("zona") or doc["genangan"]["gfm"].get("status") == "ok"):
            m.append("genangan_gfm tertulis kosong tetapi berisi")
    return m


def validasi(doc):
    x = masalah(doc)
    if x:
        raise ValueError("hulu_hilir tidak sah: " + "; ".join(x))


def ringkas(doc, kriteria_sidik=None, status="dihitung"):
    """Enam angka DAS pertama (DESAIN-TEKNIS 8, paling banyak 1.500 B); satu sumber tiap angka, tidak dijumlah antar DAS. None = tidak ada (bukan 0)."""
    d = doc["das"][0] if doc["das"] else {}
    sb = ((d.get("lereng") or {}).get("turunan") or {}).get("sebelum") or {}
    zg = (d.get("zona_genangan") or {}).get("porsi") or {}
    im = (doc["hujan"]["imerg"] or {})
    r = {"skema": "hulu_hilir/1", "status": status, "versi": doc["metode"]["versi"], "sidik_kriteria": kriteria_sidik or doc["metode"].get("sidik_kriteria"),
         "pil": "hipotesis", "n_das": len(doc["das"]),
         "angka": {"luas_das_km2": d.get("luas_km2"), "hutan_awal_ha": None if not (d.get("lereng") or {}).get("awal") else _ha(sum(v["hutan_awal_ha"] for v in d["lereng"]["awal"].values())),
                   "porsi_hilang_lereng_curam": (sb.get(">40") or {}).get("porsi_hilang"), "porsi_hutan_lereng_curam": (sb.get(">40") or {}).get("porsi_hutan"),
                   "porsi_genangan_hilir": zg.get("hilir"), "hujan_puncak_mm_jam": im.get("puncak_mm_jam")}}
    if len(json.dumps(r, ensure_ascii=False)) > BATAS_RINGKAS:
        raise ValueError(f"ringkas melebihi {BATAS_RINGKAS} karakter")
    return r


def sidik_kriteria():
    """sidik terkunci dari hulu_hilir_sidik.json (HH-11); None bila belum dikunci"""
    j = os.path.join(AB, "hulu_hilir_sidik.json")
    return json.load(open(j)).get("sidik") if os.path.exists(j) else None


# ---------------------------------------------------------------- masukan kering (fixture) dan nyata
def masukan_kering(f):
    """fixture -> masukan perakit. kelas mentah dibentuk jadi Jumlah supaya kontrak hulu_hilir_dem.ringkas ikut diuji."""
    B, D = _banjir("bukti_das"), _banjir("hulu_hilir_dem")

    def kelas(raw):
        out = {}
        for k, v in raw.items():
            j = B.Jumlah()
            j.ha, j.hutan = v["ha"], v["hutan"]
            for y, h in v["hilang"].items():
                j.hilang[int(y)] = h
            out[k] = j
        return out
    m = {k: f[k] for k in ("kejadian", "hujan", "gfm", "resmi", "longsor", "bahaya") if k in f}
    m["das"] = []
    for d in f["das"]:
        rr = D.ringkas(kelas(d["kelas"]))
        zt = d.get("genangan_titik")
        e = {"hybas_id": d["hybas_id"], "luas_km2": d["luas_km2"], "bbox": d.get("bbox"), "n_subdas": d.get("n_subdas"),
             "hutan_hilang_tahun": rr["das"]["lereng"]["tahun"] and {y: round(sum(c.values()), 1) for y, c in rr["das"]["lereng"]["tahun"].items()},
             "ringkas": rr["das"], "subdas": {i: {"luas_km2": d.get("luas_subdas", {}).get(i), "ringkas": s} for i, s in rr["subdas"].items()},
             "sempadan": d.get("sempadan"), "zona_genangan": None if zt is None else zona_genangan([tuple(x) for x in zt])}
        m["das"].append(e)
    return m


def jalan_nyata(a):
    """Jalur nyata: butuh --izinkan-jaringan (izin pemilik atas unduhan). Belum dijalankan; HH-06 menjalankannya sekali untuk pilot dan mencatat MB dan jumlah permintaan."""
    if not a.izinkan_jaringan:
        sys.exit("jalan nyata membaca Hansen lewat jaringan (Range), ubin GLO-30, dan IMERG/CHIRPS: butuh izin pemilik. Pakai --kering untuk uji, atau --izinkan-jaringan sesudah izin dicatat di tiket HH-06.")
    if not (a.mulai and a.kab):
        sys.exit("--mulai dan --kab wajib untuk jalan nyata")
    B, D, S, H = _banjir("bukti_das"), _banjir("hulu_hilir_dem"), _banjir("hulu_hilir_sempadan"), _banjir("hulu_hilir_hujan")
    titik = B.baca_json("public/banjir/data/pusat_kec.json")
    attr, milik = B.indeks_basin(titik)
    anggota = [k for k in titik if any(k.startswith(kb + "|") for kb in a.kab)]
    pilihan = pilih_das(anggota, milik, attr, B.hulu)
    if pilihan["status"] != "ok":
        sys.exit(pilihan["alasan"])
    mulai = dt.datetime.fromisoformat(a.mulai)
    medan = D.Medan(unduh=a.unduh_dem)
    masukan = {"kejadian": {"id": a.kj, "mulai": a.mulai, "jenis": a.jenis}, "das": [], "gfm": None, "resmi": [], "hujan": {}}
    token = os.environ.get("EARTHDATA_TOKEN")
    for keluar in pilihan["das"]:
        ids = B.hulu(attr, keluar)
        cincin = collections.defaultdict(list)
        for pp, rr in B.lintas_zip():
            if rr and int(pp["hybas_id"]) in ids:
                cincin[int(pp["hybas_id"])] += rr
        luar, lubang = B.larutkan([r for rr in cincin.values() for r in rr])
        garis = B.Garis([s for s in (B.sederhana(r) for r in luar + lubang) if s and B.km2(s) > 0.5])
        sub = {i: B.Garis(rr) for i, rr in cincin.items()}
        hasil = B.hitung_hansen(garis, [], lambda s: print(s, file=sys.stderr, end="\r"), penanda=D.penanda_medan(medan, sub))
        rr = D.ringkas(hasil[4])
        das_j = hasil[0]
        e = {"hybas_id": keluar, "luas_km2": round(attr[keluar][2]), "bbox": [round(v, 3) for v in garis.bbox], "n_subdas": len(ids),
             "hutan_hilang_tahun": {str(y): round(v, 1) for y, v in sorted(das_j.hilang.items())}, "ringkas": rr["das"],
             "subdas": {i: {"luas_km2": round(attr[i][1], 1), "ringkas": s} for i, s in rr["subdas"].items() if i != "?" or True}, "sempadan": None, "zona_genangan": None}
        zip_s = [z for z in S.ZIP_SUNGAI if os.path.exists(z)]
        if zip_s:
            kor = S.Koridor(S.ruas_dalam(zip_s, garis.bbox), a.lebar)
            kj = B.hitung_hansen(garis, [], lambda s: None, penanda=lambda la, lo: "k", langkah=a.langkah_sempadan, koridor=kor)
            j = kj[4].get("k") or B.Jumlah()
            e["sempadan"] = {"lebar_m": a.lebar, "s": a.langkah_sempadan, **S.kelas_sempadan(j, mulai.year), **S.porsi(j, das_j)}
        w01, w005 = B.iris_sel(garis, sel=0.1), B.iris_sel(garis, sel=0.05)
        masukan["hujan"] = {"imerg": H.imerg_das(w01, garis.bbox, mulai, token), "chirps": H.chirps_das(w005, garis.bbox, mulai)}
        masukan["das"].append(e)
    return masukan


def jalan(a):
    m = masukan_kering(json.load(open(a.masukan or FIXTURE))) if a.kering else jalan_nyata(a)
    if a.kj:
        m["kejadian"]["id"] = a.kj
    sid = sidik_kriteria()
    doc = rakit(m, sid)
    rg = ringkas(doc, sid)
    os.makedirs(a.keluar, exist_ok=True)
    kj = doc["kejadian"]["id"]
    jalur = os.path.join(a.keluar, f"{kj}_hulu_hilir_v1.json")
    with open(jalur, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(a.keluar, f"{kj}_hulu_hilir_ringkas.json"), "w", encoding="utf-8") as f:
        json.dump(rg, f, ensure_ascii=False, separators=(",", ":"))
    print(jalur, os.path.getsize(jalur), "B")
    return doc, rg


# ---------------------------------------------------------------- uji
def uji():
    # T4 label waktu: Y 2024 -> <2024 sebelum, 2024 tahun_kejadian, >2024 sesudah; Y 2026 -> belum_tercakup (bukan 0)
    assert [label_waktu(t, 2024) for t in (2023, 2024, 2025)] == ["sebelum", "tahun_kejadian", "sesudah"]
    th = {"2023": {">40": 5.0}, "2024": {">40": 8.0, "<25": 1.0}, "2025": {">40": 2.0}}
    lb = tabel_label(th, 2024)
    assert lb["sebelum"] == {">40": 5.0} and lb["tahun_kejadian"] == {">40": 8.0, "<25": 1.0} and lb["sesudah"] == {">40": 2.0} and not lb["belum_tercakup"]
    lb = tabel_label(th, 2026)
    assert lb["belum_tercakup"] and lb["tahun_kejadian"] is None and lb["sesudah"] is None and lb["sebelum"][">40"] == 15.0, "Y 2026 tidak boleh memakai 2025 sebagai tahun kejadian"
    assert tabel_label(th, 2025)["sebelum"] == {">40": 13.0, "<25": 1.0} or tabel_label(th, 2025)["sebelum"][">40"] == 13.0
    assert "2025" not in {t for t in th if label_waktu(int(t), 2025) == "sebelum"}, "tahun kejadian masuk 'sebelum'"
    # turunan: porsi hilang lawan porsi hutan; 'tak' di luar penyebut; hutan awal 0 -> laju None
    aw = {"<25": {"luas_ha": 100, "hutan_awal_ha": 50}, "25-40": {"luas_ha": 50, "hutan_awal_ha": 0}, ">40": {"luas_ha": 100, "hutan_awal_ha": 50}, "tak": {"luas_ha": 9, "hutan_awal_ha": 9}}
    t = turunan(aw, {"<25": 1.0, ">40": 3.0, "tak": 5.0}, KELAS)
    assert t[">40"]["porsi_hilang"] == 75.0 and t[">40"]["porsi_hutan"] == 50.0 and t[">40"]["selisih_porsi"] == 25.0 and t["tak"]["hilang_ha"] == 5.0
    assert t["25-40"]["laju"] is None and t[">40"]["laju"] == 6.0
    # T7 pilih DAS: bersarang digabung ke yang terbesar, maksimal tiga, tanpa kecamatan terpetakan -> tanpa_das
    attr = {1: (2, 100, 400.0), 2: (3, 100, 900.0), 3: (0, 100, 5000.0), 4: (0, 50, 8000.0), 5: (0, 50, 9000.0), 6: (0, 50, 9500.0), 7: (0, 1, 50.0)}
    def hulu(at, k):
        out, tumpuk = {k}, [k]
        while tumpuk:
            x = tumpuk.pop()
            for i, (nd, _, _) in at.items():
                if nd == x and i not in out:
                    out.add(i)
                    tumpuk.append(i)
        return out
    milik = {"11|A|k1": 1, "11|B|k2": 3, "11|C|k3": 4, "11|D|k4": 5, "11|E|k5": 6, "11|F|k6": 7}
    p = pilih_das(["11|A|k1", "11|B|k2", "11|C|k3", "11|D|k4", "11|E|k5"], milik, attr, hulu)
    assert p["das"] == [3, 4, 5], p   # 1 (400) lalu 3 (5000) memuat 1 -> diganti; maksimal tiga
    assert pilih_das(["11|F|k6"], milik, attr, hulu)["status"] == "tanpa_das", "tangkapan di bawah 300 km2 tidak dipilih"
    assert pilih_das(["99|X|k"], milik, attr, hulu)["status"] == "tanpa_das"
    assert pilih_das(["11|B|k2", "11|A|k1"], milik, attr, hulu)["das"] == [3], "DAS yang sudah tercakup dilewati"
    # HH-07 zona genangan: luar_das dan 'tak' terpisah, penyebut tanpa keduanya, zona tanpa area = None
    z = zona_genangan([(10.0, "hilir", True), (30.0, "tengah", True), (5.0, "luar", False), (2.0, "tak", True)])
    assert z["ha"] == {"hulu": 0.0, "tengah": 30.0, "hilir": 10.0} and z["porsi"] == {"hulu": 0.0, "tengah": 75.0, "hilir": 25.0} and z["luar_das_ha"] == 5.0 and z["tak_ha"] == 2.0
    z0 = zona_genangan([(5.0, "luar", False)])
    assert z0["porsi"] == {"hulu": None, "tengah": None, "hilir": None}, "tanpa genangan di DAS: porsi None, bukan 0"
    assert blok_genangan(None, None)["gfm"]["status"] == "belum_ada"
    # hujan: tanpa token -> alasan; rasio hanya bila keduanya ada
    h = blok_hujan({"status": "tidak_tersedia", "alasan": "EARTHDATA_TOKEN tidak ada"}, {"status": "ok", "t3_mm": 100.0})
    assert h["imerg"]["status"] == "tidak_tersedia" and h["rasio"] is None
    # kata terlarang dan kunci terlarang
    for s in ("hutan menyebabkan banjir", "akibat deforestasi", "wilayah aman", "tergenang surut", "membuktikan", "penduduk terdampak"):
        assert KATA.search(s) or MEMBUKTIKAN.search(s), s
    assert not MEMBUKTIKAN.search("belum membuktikan") and not MEMBUKTIKAN.search("tidak membuktikan") and not KATA.search("area genangan teramati radar")
    # fixture kering penuh
    f = json.load(open(FIXTURE))
    m = masukan_kering(f)
    doc = rakit(m, "sidik-uji")
    rg = ringkas(doc)
    assert rg["angka"]["porsi_hilang_lereng_curam"] is not None and rg["angka"]["hujan_puncak_mm_jam"] is None, "tanpa token IMERG: None, bukan 0"
    assert {k["bagian"] for k in doc["kosong"]} >= {"longsor", "hujan_imerg"}
    # T9 validasi menolak: kunci total, koordinat, kata sebab, tahun kejadian di 'sebelum', nol di bagian kosong
    bad = json.loads(json.dumps(doc))
    bad["hujan"]["total"] = 1
    bad["das"][0]["lat"] = -1
    bad["genangan"]["gfm"]["alasan"] = "hutan gundul menyebabkan banjir"
    bad["das"][0]["lereng"]["label"]["sebelum"][">40"] += 50
    x = " ".join(masalah(bad))
    for kunci in ("kunci terlarang /hujan/total", "koordinat", "kata terlarang", "tahun kejadian tercampur"):
        assert kunci in x, (kunci, x)
    dem = json.loads(json.dumps(doc))
    dem["das"][0]["status"] = "dem_tidak_cukup"
    assert any("DEM tidak cukup" in s for s in masalah(dem)), "angka kelas tampil padahal DEM tidak cukup"
    # DEM kurang dari 90 persen: kartu menutup angka kelas
    assert blok_dem({"cakupan_dem": 0.5}, 2024, KELAS)["status"] == "dem_tidak_cukup" and "lereng" not in blok_dem({"cakupan_dem": 0.5}, 2024, KELAS)
    # Y 2026: tidak memakai 2025 sebagai tahun kejadian
    f26 = json.loads(json.dumps(f))
    f26["kejadian"]["mulai"] = "2026-03-01T00:00"
    d26 = rakit(masukan_kering(f26), "sidik-uji")
    assert d26["das"][0]["lereng"]["label"]["belum_tercakup"] and d26["das"][0]["lereng"]["label"]["tahun_kejadian"] is None
    # ukuran ringkas
    assert len(json.dumps(rg)) <= BATAS_RINGKAS
    # jalan --kering menulis berkas
    with tempfile.TemporaryDirectory() as d:
        a = argparse.Namespace(kering=True, masukan=None, kj=None, keluar=d)
        doc2, _ = jalan(a)
        assert doc2["kejadian"]["id"] == f["kejadian"]["id"] and os.path.exists(os.path.join(d, f["kejadian"]["id"] + "_hulu_hilir_v1.json"))
    print("hulu_hilir uji ok")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("uji", "jalan"))
    p.add_argument("--kj")
    p.add_argument("--mulai")
    p.add_argument("--jenis", default="banjir")
    p.add_argument("--kab", nargs="*")
    p.add_argument("--kering", action="store_true")
    p.add_argument("--masukan")
    p.add_argument("--keluar", default=KELUAR)
    p.add_argument("--izinkan-jaringan", dest="izinkan_jaringan", action="store_true")
    p.add_argument("--unduh-dem", dest="unduh_dem", action="store_true")
    p.add_argument("--lebar", type=float, default=100.0)
    p.add_argument("--langkah-sempadan", dest="langkah_sempadan", type=int, default=2)
    a = p.parse_args()
    uji() if a.mode == "uji" else jalan(a)


if __name__ == "__main__":
    main()
