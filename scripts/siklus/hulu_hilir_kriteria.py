"""HH-11: kunci kriteria uji bahaya hulu ke hilir (data/kajian-bnpb/hulu-hilir/ALGORITMA.md bagian 8 dan 11).

Tidak membaca data. Menulis hulu_hilir_sidik.json (sidik sha256 atas hulu_hilir_kriteria.json; jangkar_commit KOSONG, diisi sesi induk sesudah commit
SEBELUM satu kejadian uji dihitung), dan `prasyarat` menolak uji bahaya bila sidik beda, jangkar kosong, jangkar bukan leluhur HEAD, daftar kalibrasi dan uji
beririsan, atau (dengan --uji-bahaya) kejadian uji kurang dari n_dibutuhkan. Mesin kunci dipakai ulang dari genangan_kriteria.periksa_kunci (GS-02): satu pola,
termasuk penutupan jalan bila VONIS-BAHAYA.md sudah ada di git.
Pakai: python3 -I scripts/siklus/hulu_hilir_kriteria.py uji | sidik | prasyarat [--uji-bahaya]
"""
import datetime as dt, importlib.util, json, os, sys, tempfile

AB = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(AB, "../.."))
KRI = os.path.join(AB, "hulu_hilir_kriteria.json")
SID = os.path.join(AB, "hulu_hilir_sidik.json")
VONIS = os.path.join(AKAR, "data/kajian-bnpb/hulu-hilir/VONIS-BAHAYA.md")


def _gk():
    s = importlib.util.spec_from_file_location("genangan_kriteria_hh", os.path.join(AB, "genangan_kriteria.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


GK = _gk()
Tolak = GK.Tolak


def _beririsan(a, b):
    """kejadian a dan b (dict kj, prov, mulai, selesai): KJ sama, atau rentang tanggal berpotongan dan provinsi sama"""
    if a.get("kj") and a.get("kj") == b.get("kj"):
        return True
    return a["mulai"] <= b["selesai"] and b["mulai"] <= a["selesai"] and bool(set(a["prov"]) & set(b["prov"]))


def periksa_daftar(k, uji_bahaya=False):
    """kalibrasi dan uji tidak beririsan (rentang tanggal + provinsi, atau KJ sama); uji mulai >= mulai_min dan ber-KJ; uji bahaya butuh n_dibutuhkan kejadian uji"""
    kal, uji = k["kejadian_kalibrasi"], k["kejadian_uji"]["daftar"]
    for u in uji:
        if not (u.get("kj") and str(u["kj"]).startswith("KJ-")):
            raise Tolak(f"kejadian uji {u.get('nama')} tanpa id Buku Besar KJ-")
        if u["mulai"] < k["kejadian_uji"]["mulai_min"]:
            raise Tolak(f"kejadian uji {u['nama']} mulai {u['mulai']} sebelum {k['kejadian_uji']['mulai_min']}")
        for c in kal:
            if _beririsan(u, c):
                raise Tolak(f"kejadian uji {u['nama']} beririsan dengan kalibrasi {c['nama']}")
    for i, u in enumerate(uji):
        if any(_beririsan(u, v) for v in uji[:i]):
            raise Tolak(f"kejadian uji {u['nama']} beririsan dengan kejadian uji lain")
    if uji_bahaya and len(uji) < k["kejadian_uji"]["n_dibutuhkan"]:
        raise Tolak(f"kejadian uji {len(uji)} dari {k['kejadian_uji']['n_dibutuhkan']}: daftar belum penuh, uji bahaya tidak boleh jalan")


def prasyarat(kri=KRI, sid=SID, git=True, akar=AKAR, vonis=VONIS, uji_bahaya=False):
    k = GK.periksa_kunci(kri, sid, git=git, akar=akar, vonis=vonis)
    periksa_daftar(k, uji_bahaya)
    return k


def tulis_sidik(kri=KRI, sid=SID):
    isi = open(kri, "rb").read()
    lama = json.load(open(sid)) if os.path.exists(sid) else {}
    if lama.get("jangkar_commit"):
        raise Tolak("sidik sudah berjangkar: kunci ulang hanya lewat versi baru yang disetujui pemilik (tidak ada jalan pintas di sini)")
    d = {"berkas": os.path.relpath(kri, AKAR), "sidik": GK.sidik_isi(isi), "cara": "sha256 atas isi berkas kriteria tanpa satu baris baru penutup (byte per byte)",
         "ditulis": dt.date.today().isoformat(), "versi": json.loads(isi)["versi"], "jangkar_commit": "",
         "catatan": "Isi jangkar_commit dengan hash commit yang memuat kedua berkas (sesi induk, sesudah commit), SEBELUM kejadian uji dihitung. prasyarat menolak selama kosong."}
    with open(sid, "w") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return d


def uji():
    k = json.load(open(KRI))
    assert k["bahaya"]["lulus"]["lift_min"] == 1.5 and k["kejadian_uji"]["n_dibutuhkan"] == 6
    periksa_daftar(k)                                   # daftar uji kosong boleh sampai tahap uji bahaya
    for dalam in (True,):
        try:
            periksa_daftar(k, uji_bahaya=dalam)
            assert False, "uji bahaya tanpa enam kejadian uji harus ditolak"
        except Tolak:
            pass
    def tolak(daftar, pesan):
        b = json.loads(json.dumps(k)); b["kejadian_uji"]["daftar"] = daftar
        try:
            periksa_daftar(b); assert False, pesan
        except Tolak:
            pass
    sumbar = {"kj": "KJ-2025-UJI00001", "nama": "Sumatera Barat", "prov": ["13"], "mulai": "2025-11-24", "selesai": "2025-11-24"}
    tolak([sumbar], "Sumatera Barat 2025-11-24 tumpang tindih kalibrasi, harus ditolak walau nama berbeda")
    tolak([{**sumbar, "nama": "Pesisir Selatan", "kj": None, "mulai": "2025-01-10", "selesai": "2025-01-12"}], "tanpa KJ harus ditolak")
    tolak([{**sumbar, "mulai": "2023-12-30", "selesai": "2023-12-31"}], "mulai sebelum 2024-01-01 harus ditolak")
    tolak([sumbar, {**sumbar, "kj": "KJ-2025-UJI00002"}], "kejadian uji kembar harus ditolak")
    periksa_daftar({**k, "kejadian_uji": {**k["kejadian_uji"], "daftar": [{**sumbar, "mulai": "2025-11-24", "prov": ["33"], "selesai": "2025-11-24"}]}})   # provinsi lain, tanggal sama: sah
    with tempfile.TemporaryDirectory() as d:
        kr, sd = os.path.join(d, "k.json"), os.path.join(d, "s.json")
        open(kr, "w").write(json.dumps(k, indent=1) + "\n")
        try:
            prasyarat(kr, sd, git=False); assert False, "tanpa berkas sidik harus ditolak"
        except Tolak:
            pass
        tulis_sidik(kr, sd)
        try:
            prasyarat(kr, sd, git=False); assert False, "jangkar kosong harus ditolak"
        except Tolak:
            pass
        s = json.load(open(sd)); s["jangkar_commit"] = "0" * 40; json.dump(s, open(sd, "w"))
        assert prasyarat(kr, sd, git=False)["versi"] == 1, "sidik cocok, jangkar terisi (tanpa git) harus lolos"
        open(kr, "w").write(json.dumps({**k, "versi": 9}, indent=1) + "\n")
        try:
            prasyarat(kr, sd, git=False); assert False, "kriteria berubah sesudah dikunci harus ditolak"
        except Tolak:
            pass
    print("hulu_hilir_kriteria uji ok")


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "uji"
    try:
        if m == "uji":
            uji()
        elif m == "sidik":
            print(tulis_sidik()["sidik"])
        elif m == "prasyarat":
            prasyarat(uji_bahaya="--uji-bahaya" in sys.argv)
            print("prasyarat lulus: kriteria terkunci")
        else:
            sys.exit(__doc__)
    except Tolak as e:
        sys.exit(f"DITOLAK: {e}")
