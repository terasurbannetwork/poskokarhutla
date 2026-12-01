"""Rekap Alun-alun Terpadu untuk pimpinan (AT-09b; data/kajian-bnpb/alun-terpadu/ALGORITMA.md bagian 9 dan 10).
Tarik GET /api/siklus/ingest/alun_rekap (Bearer PIPA_TOKEN), hitung, tulis siklus/saji/alun/rekap_ringkas.json (nasional + provinsi)
dan rekap_rinci.json (+ kabupaten) di bawah --keluar; gudang.py sinkron yang mengunggah ke R2. Tanpa judul, isi, nama, nomor, mk_id.
Kosong bukan nol: median kurang dari 5 utas = "belum cukup data"; penyebut kurang dari 5 = pecahan teks. Tanpa skor, peringkat, atau angka gabungan.
Angka utama hanya kiriman terverifikasi; kiriman tamu dihitung dengan definisi sama di kunci `tamu`.
Pakai: python3 -I scripts/siklus/alun_rekap.py kirim --basis URL --keluar AKAR_SAJI [--sampai YYYY-MM-DD] | uji   (env PIPA_TOKEN)"""
import datetime as dt, importlib.util, json, os, re, statistics, sys, tempfile

AB = os.path.dirname(os.path.abspath(__file__))
# Kembaran src/alun_konst.js (uji memastikan sama, P-7)
REKAP_HARI, REKAP_PEKAN, MIN_MEDIAN, MIN_PECAHAN, LAMA_TAK_TERJAWAB_JAM = 90, 7, 5, 5, 24
JAM, HARI = 3600e3, 86400e3
BELUM = "belum cukup data"
UKURAN = ("kebutuhan_terbuka", "lama_tak_terjawab", "respons_median_jam", "terjawab", "dibuka_lagi", "belum_di_buku_besar", "tanpa_kabupaten", "topik")


def _resmi(r):
    """(waktu, jenis) balasan resmi pertama; seri jatuh ke lembaga."""
    a, b = r.get("balas_lembaga"), r.get("balas_petugas")
    if a is None and b is None:
        return None, None
    if b is None or (a is not None and a <= b):
        return a, "lembaga"
    return b, "petugas_pusat"


def ukuran(baris, kini):
    """Satu unit (nasional, provinsi, atau kabupaten) dari baris rekap -> ukuran ALGORITMA 9. kini = ms."""
    pekan = kini - REKAP_PEKAN * HARI
    bb = [r for r in baris if r["jenis"] == "butuh_bantuan"]
    terbuka = [r for r in bb if r["bantuan"] == "terbuka"]
    sepekan = [r for r in bb if r["dibuat"] >= pekan]
    jawab = [(r, _resmi(r)) for r in sepekan]
    jawab = [(r, w, j) for r, (w, j) in jawab if w is not None]
    selisih = sorted((w - r["dibuat"]) / JAM for r, w, _ in jawab)
    n = len(sepekan)
    terjawab = {"n": len(jawab), "dari": n, "lembaga": sum(1 for *_, j in jawab if j == "lembaga"), "petugas_pusat": sum(1 for *_, j in jawab if j == "petugas_pusat")}
    if n == 0:
        terjawab["bagian"] = None            # tidak ada utas = tidak terukur, bukan 0
    elif n < MIN_PECAHAN:
        terjawab["bagian"] = "%d dari %d" % (len(jawab), n)
    else:
        terjawab["bagian"] = round(100.0 * len(jawab) / n, 1)
    topik = {}
    for r in baris:
        k = "%s|%s" % (r["bencana"], r["jenis"])
        topik[k] = topik.get(k, 0) + 1
    return {
        "kebutuhan_terbuka": len(terbuka),
        "lama_tak_terjawab": sum(1 for r in terbuka if _resmi(r)[0] is None and kini - r["dibuat"] > LAMA_TAK_TERJAWAB_JAM * JAM),
        "respons_median_jam": round(statistics.median(selisih), 1) if len(selisih) >= MIN_MEDIAN else BELUM,
        "terjawab": terjawab,
        "dibuka_lagi": sum(1 for r in bb if r.get("dibuka_lagi") and (r.get("dibuka_lagi_waktu") or 0) >= pekan),
        "belum_di_buku_besar": sum(1 for r in baris if r["jenis"] in ("butuh_bantuan", "info_lapangan") and r["dibuat"] >= pekan and r.get("kab4") and not r.get("tautan")),
        "tanpa_kabupaten": sum(1 for r in baris if not r.get("kab4")),
        "topik": dict(sorted(topik.items())),
    }


def _unit(baris, kini):
    u = ukuran([r for r in baris if r["terverifikasi"]], kini)
    u["tamu"] = ukuran([r for r in baris if not r["terverifikasi"]], kini)
    return u


def hitung(baris, kini, sampai):
    """-> (ringkas, rinci). Utas tanpa kab4 ikut nasional dan provinsi, bukan kabupaten."""
    dasar = {"dihitung": dt.datetime.fromtimestamp(kini / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "rentang": {"dari": (dt.date.fromisoformat(sampai) - dt.timedelta(days=REKAP_HARI)).isoformat(), "sampai": sampai}, "sumber": "alun"}
    prov, kab = {}, {}
    for r in baris:
        prov.setdefault(r["prov"], []).append(r)
        if r.get("kab4"):
            kab.setdefault(r["kab4"], []).append(r)
    ringkas = dict(dasar, nasional=_unit(baris, kini), prov={k: _unit(v, kini) for k, v in sorted(prov.items())})
    return ringkas, dict(ringkas, kab={k: _unit(v, kini) for k, v in sorted(kab.items())})


def tulis(keluar, ringkas, rinci):
    d = os.path.join(keluar, "siklus", "saji", "alun")
    os.makedirs(d, exist_ok=True)
    for nama, isi in (("rekap_ringkas", ringkas), ("rekap_rinci", rinci)):
        with open(os.path.join(d, nama + ".json"), "w", encoding="utf-8") as f:
            json.dump(isi, f, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _pasang():
    s = importlib.util.spec_from_file_location("sk_pasang", os.path.join(AB, "pasang.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def kirim(basis, keluar, sampai, kini=None, http=None):
    P = _pasang()
    kini = kini or int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    dari = (dt.date.fromisoformat(sampai) - dt.timedelta(days=REKAP_HARI)).isoformat()
    baris = P._tarik(http or P._http(os.environ.get("PIPA_TOKEN") or sys.exit("butuh env PIPA_TOKEN")), basis.rstrip("/"), "alun_rekap", dari, sampai)
    ringkas, rinci = hitung(baris, kini, sampai)
    tulis(keluar, ringkas, rinci)
    return len(baris), ringkas


def _uji():
    kini = int(dt.datetime(2026, 12, 1, 12, tzinfo=dt.timezone.utc).timestamp() * 1000)
    J = lambda jam: kini - int(jam * JAM)
    def B(i, jam, jenis="butuh_bantuan", kab="3201", prov="32", bantuan="terbuka", ver=True, **k):
        return dict(dict(id=i, dibuat=J(jam), jenis=jenis, bencana="banjir", prov=prov, kab4=kab, bantuan=bantuan, balas_lembaga=None, balas_petugas=None,
                         terverifikasi=ver, tautan=None, dibuka_lagi=0, dibuka_lagi_waktu=None), **k)
    baris = [
        B("a", 30), B("b", 30, balas_petugas=J(29)), B("c", 5), B("d", 48, bantuan="selesai", balas_lembaga=J(46), dibuka_lagi=1, dibuka_lagi_waktu=J(10)),
        B("e", 10, jenis="info_lapangan", kab=None), B("f", 10, jenis="tanya", tautan="terpasang"), B("g", 30, ver=False), B("h", 6, kab="3202", tautan="ambigu"),
        B("i", 24 * 20, bantuan="selesai", kab="3301", prov="33"),   # di luar sepekan
    ]
    r, rinci = hitung(baris, kini, "2026-12-01")
    n = r["nasional"]
    # hitungan mandiri (P-4): terverifikasi butuh_bantuan terbuka = a, b, c, h; lama tak terjawab = a (b dijawab, c baru, h baru)
    assert n["kebutuhan_terbuka"] == 4 and n["lama_tak_terjawab"] == 1, n
    assert n["tamu"]["kebutuhan_terbuka"] == 1 and n["tamu"]["lama_tak_terjawab"] == 1
    assert n["terjawab"] == {"n": 2, "dari": 5, "lembaga": 1, "petugas_pusat": 1, "bagian": 40.0}, n["terjawab"]   # penyebut 5 = persen
    assert n["respons_median_jam"] == BELUM, "2 utas terjawab: belum cukup data (P-5)"
    assert n["dibuka_lagi"] == 1
    assert n["belum_di_buku_besar"] == 4, n   # a, b, c, d berkab4 tanpa tautan; h ambigu punya status tautan, e tanpa kab4
    assert n["tanpa_kabupaten"] == 1 and n["topik"] == {"banjir|butuh_bantuan": 6, "banjir|info_lapangan": 1, "banjir|tanya": 1}
    # penyebut kecil jadi pecahan, nol utas = tidak terukur
    k = ukuran([B("x", 3), B("y", 4, balas_lembaga=J(1))], kini)
    assert k["terjawab"]["bagian"] == "1 dari 2" and k["respons_median_jam"] == BELUM
    assert ukuran([], kini)["terjawab"]["bagian"] is None
    # median dari 5 utas
    m = ukuran([B(str(i), 20, balas_petugas=J(20 - i)) for i in range(1, 6)], kini)
    assert m["respons_median_jam"] == 3.0 and m["terjawab"]["bagian"] == 100.0 and m["terjawab"]["petugas_pusat"] == 5
    # pemecahan: kabupaten hanya di rinci; utas tanpa kab4 tidak jadi kabupaten
    assert "kab" not in r and set(rinci["kab"]) == {"3201", "3202", "3301"} and set(r["prov"]) == {"32", "33"}
    assert rinci["kab"]["3202"]["terjawab"]["bagian"] == "0 dari 1"
    # P-6/G-5: tanpa kunci privat dan tanpa kata aman
    teks = json.dumps(rinci, ensure_ascii=False)
    assert not re.search(r'"(judul|nama|wa|mk_id|teks|id)":', teks)   # larangan kata di keluaran dijaga gerbang G-4 (tests/agen/gerbang-alun-terpadu.test.mjs)
    # P-7: ambang sama dengan src/alun_konst.js
    ks = open(os.path.join(AB, "../../src/alun_konst.js"), encoding="utf-8").read()
    for nama, nilai in (("REKAP_HARI", REKAP_HARI), ("REKAP_PEKAN", REKAP_PEKAN), ("MIN_MEDIAN", MIN_MEDIAN), ("MIN_PECAHAN", MIN_PECAHAN), ("LAMA_TAK_TERJAWAB_JAM", LAMA_TAK_TERJAWAB_JAM)):
        assert re.search(r"\b%s = (\d+)" % nama, ks) and int(re.search(r"\b%s = (\d+)" % nama, ks).group(1)) == nilai, nama
    # jalan penuh dengan HTTP palsu: kursor, tulis dua berkas
    hal = [{"baris": baris[:4], "lanjut": "1|x"}, {"baris": baris[4:], "lanjut": None}]
    sudah = []

    def palsu(metode, url, isi=None):
        sudah.append(url)
        return hal[len([u for u in sudah if "lanjut=" in u])] if "alun_rekap" in url else {}
    with tempfile.TemporaryDirectory() as t:
        jml, _ = kirim("http://x", t, "2026-12-01", kini, palsu)
        assert jml == len(baris) and "lanjut=1%7Cx" in sudah[1] and "ingest/alun_rekap" in sudah[0]
        d = os.path.join(t, "siklus/saji/alun")
        assert json.load(open(d + "/rekap_ringkas.json"))["nasional"]["kebutuhan_terbuka"] == 4 and "kab" in json.load(open(d + "/rekap_rinci.json"))
    print("alun_rekap: uji hijau")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["uji"]:
        _uji()
    elif a[:1] == ["kirim"] and "--basis" in a and "--keluar" in a:
        op = lambda n, b=None: a[a.index(n) + 1] if n in a else b
        j, rk = kirim(op("--basis"), op("--keluar"), op("--sampai", dt.date.today().isoformat()))
        print("alun_rekap: %d baris, nasional %s" % (j, json.dumps(rk["nasional"]["kebutuhan_terbuka"])))
    else:
        sys.exit(__doc__)
