#!/usr/bin/env python3
"""Prakiraan 12 jam per base udara (UD-09, F-3) dan asap CAMS di base dan target renlap (F-5).
data/kajian-bnpb/operasi-udara ALGORITMA §8, DESAIN-TEKNIS §5.

Jarak pandang Open-Meteo adalah keluaran MODEL, bukan amatan, dan cenderung terlalu optimis saat asap: berlabel "model".
Kelas jam (kelasPrakiraan, ambang sama dengan kelayakan METAR layar): layak = vis >= 5 km dan angin <= 20 kt;
tidak_layak = vis < 1,5 km atau angin > 30 kt; selain itu terbatas. Hujan tidak mengubah kelas (ALGORITMA §8 tak menyebut ambang).
BEDA DENGAN LAYAR: public/operasi_peta.js:85 menurunkan kelas METAR saat ada asap (FU/HZ -> terbatas) dan badai petir (TS -> tidak_layak).
Prakiraan tak punya keduanya: kelasnya hanya dari jarak pandang dan angin, jadi bisa LEBIH LONGGAR dari kelas METAR di layar.
Asap: PM2,5 CAMS (public/udara/data/prakiraan.json, kab terdekat <= 150 km) maks 12 jam; "berasap" bila > 150 ug/m3 [SEMENTARA].
Gagal jaringan: berkas lama TIDAK ditimpa, keluar kode 1.

  python3 -I scripts/operasi/prakiraan_base.py        -> public/data/operasi/prakiraan_base.json
  python3 -I scripts/operasi/prakiraan_base.py uji
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts/umum"))
sys.path.insert(0, str(AKAR / "scripts/operasi"))   # terakhir = didahulukan: scripts/umum juga punya renlap.py
import renlap as R  # muat_base, baca_json, jarak_nm, NM_KM, waktu
from jaring import ambil

KELUAR = AKAR / "public/data/operasi/prakiraan_base.json"
JAM = 12
VIS_LAYAK, VIS_BATAS, ANGIN_LAYAK, ANGIN_BATAS = 5000, 1500, 20, 30   # m, m, kt, kt
PM_BERASAP = 150        # ug/m3 [SEMENTARA, ALGORITMA §8]
# ponytail: 150 km tidak bersumber di dokumen mana pun, menunggu keputusan pemilik; tampil di keluaran sebagai hipotesis
PM_MAKS_KM = 150        # kab CAMS terdekat harus sedekat ini, kalau tidak: asap tak ada (bukan 0)


def kelas(vis, angin, gust):
    """layak / terbatas / tidak_layak / None bila vis dan angin sama-sama kosong. Embusan dihitung sebagai angin terburuk."""
    a = max((x for x in (angin, gust) if x is not None), default=None)
    if vis is None and a is None:
        return None
    if (vis is not None and vis < VIS_BATAS) or (a is not None and a > ANGIN_BATAS):
        return "tidak_layak"
    if (vis is not None and vis >= VIS_LAYAK or vis is None) and (a is not None and a <= ANGIN_LAYAK or a is None) and not (vis is None or a is None):
        return "layak"
    return "terbatas"


def tarik(base, kini):
    """Satu panggilan Open-Meteo untuk semua base -> {id: [{t, vis_m, angin_kt, embus_kt, hujan_mm, kelas}]}, 12 jam sejak jam penuh berikut."""
    ids = list(base)
    q = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(base[i]["lat"]) for i in ids)
         + "&longitude=" + ",".join(str(base[i]["lon"]) for i in ids)
         + "&hourly=visibility,wind_speed_10m,wind_gusts_10m,precipitation&wind_speed_unit=kn&timezone=GMT&forecast_days=2")
    d = ambil(q)
    d = d if isinstance(d, list) else [d]
    if len(d) != len(ids):
        raise RuntimeError("Open-Meteo: %d lokasi dari %d diminta" % (len(d), len(ids)))
    mulai = kini.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    out = {}
    for i, r in zip(ids, d):
        h, baris = r["hourly"], []
        for n, t in enumerate(h["time"]):
            w = datetime.fromisoformat(t + ":00+00:00") if len(t) == 16 else datetime.fromisoformat(t)
            if not mulai <= w < mulai + timedelta(hours=JAM):
                continue
            v, a, g, p = (h[k][n] for k in ("visibility", "wind_speed_10m", "wind_gusts_10m", "precipitation"))
            baris.append({"t": w.strftime("%Y-%m-%dT%H:%MZ"), "vis_m": None if v is None else round(v), "angin_kt": None if a is None else round(a),
                          "embus_kt": None if g is None else round(g), "hujan_mm": p, "kelas": kelas(v, a, g)})
        out[i] = baris
    return out


def muat_asap(kini):
    """-> fungsi (lat, lon) -> {pm25_maks, kab, berasap} atau None (tak ada data / kab terlalu jauh), jendela 12 jam sejak jam penuh berikut."""
    jalur = AKAR / "public/udara/data/prakiraan.json"
    if not jalur.exists():
        return (lambda la, lo: None), "prakiraan.json tidak ada"
    d = R.baca_json(jalur)
    mulai = kini.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    idx = [i for i, j in enumerate(d["jam"]) if mulai <= R.waktu(j) < mulai + timedelta(hours=JAM)]

    def cari(la, lo):
        if not idx:
            return None
        k = min(d["kota"], key=lambda c: R.jarak_nm(la, lo, c["lat"], c["lon"]))
        if R.jarak_nm(la, lo, k["lat"], k["lon"]) * R.NM_KM > PM_MAKS_KM:
            return None
        pm = maks_pm([k["pm"][i] for i in idx])
        if pm is None:
            return None
        return {"pm25_maks": pm, "kab": k["nama"], "berasap": pm > PM_BERASAP}
    return cari, "prakiraan.json dibuat %s" % d.get("dibuat")


def maks_pm(v):
    """Maks nilai angka; kosong / bukan angka diabaikan; tak ada satu pun -> None (bukan 0, bukan error)."""
    a = [x for x in v if isinstance(x, (int, float)) and not isinstance(x, bool)]
    return max(a) if a else None


def renlap_terbaru():
    f = sorted((AKAR / "public/data/operasi").glob("renlap_*.json"))
    return R.baca_json(f[-1]) if f else None


def susun(kini, base, cuaca, asap, ket_asap, renlap):
    tgt = {b["id"]: b.get("patroli", []) for b in (renlap or {}).get("base", [])}
    rows = []
    for i, b in base.items():
        rows.append({"id": i, "nama": b["nama"], "icao": b["icao"], "jam": cuaca[i], "asap": asap(b["lat"], b["lon"]),
                     "target": [{"lat": t["lat"], "lon": t["lon"], "asap": asap(t["lat"], t["lon"])} for t in tgt.get(i, [])]})
    return {"dibuat": kini.strftime("%Y-%m-%dT%H:%MZ"), "label": "model",
            "sumber": "Open-Meteo (model); asap: CAMS via " + ket_asap,
            "ambang_berasap": {"nilai": PM_BERASAP, "satuan": "ug/m3", "status": "sementara", "sumber": "ALGORITMA.md:88"},
            "jarak_kab_maks_km": {"nilai": PM_MAKS_KM, "status": "hipotesis", "sumber": "tidak ada di dokumen, menunggu keputusan"},
            "catatan": "Jarak pandang adalah keluaran model, bukan amatan METAR; cenderung terlalu optimis saat asap. Asap tak terhitung = null, bukan 0. "
                       "Kelas prakiraan hanya dari jarak pandang dan angin, tanpa asap (FU/HZ) dan tanpa badai petir (TS) seperti kelas METAR di layar, "
                       "sehingga bisa lebih longgar. Ambang berasap 150 ug/m3 berstatus sementara; jarak kab maks 150 km berstatus hipotesis.",
            "renlap": None if not renlap else "%s %s" % (renlap["tanggal"], renlap["versi"]), "base": rows}


def uji():
    assert kelas(8000, 10, 15) == "layak" and kelas(8000, 10, 35) == "tidak_layak" and kelas(1000, 5, 5) == "tidak_layak"
    assert kelas(3000, 10, 10) == "terbatas" and kelas(8000, 22, 25) == "terbatas" and kelas(None, None, None) is None
    assert kelas(None, 10, 10) == "terbatas", "vis kosong tidak boleh dinilai layak"
    kini = datetime(2026, 12, 1, 3, 20, tzinfo=timezone.utc)
    # tarik() dengan jawaban palsu pada ambil(): 2 base, jendela 04..15Z
    global ambil
    asli = ambil
    t = [(datetime(2026, 12, 1, 0) + timedelta(hours=n)).strftime("%Y-%m-%dT%H:%M") for n in range(48)]
    mk = lambda v: {"hourly": {"time": t, "visibility": [v] * 48, "wind_speed_10m": [5] * 48, "wind_gusts_10m": [9] * 48, "precipitation": [0.0] * 48}}
    base = {"A": {"lat": 0.0, "lon": 100.0}, "B": {"lat": 1.0, "lon": 101.0}}
    ambil = lambda u: [mk(9000), mk(800)]
    try:
        o = tarik(base, kini)
        assert len(o["A"]) == JAM and o["A"][0]["t"] == "2026-12-01T04:00Z" and o["A"][-1]["t"] == "2026-12-01T15:00Z"
        assert o["A"][0]["kelas"] == "layak" and o["B"][0]["kelas"] == "tidak_layak"
        ambil = lambda u: [mk(9000)]
        try:
            tarik(base, kini); raise SystemExit("jumlah lokasi salah harus ditolak")
        except RuntimeError:
            pass
    finally:
        ambil = asli
    cari, _ = muat_asap(kini)
    assert cari(-90.0, 0.0) is None, "kab terlalu jauh = None, bukan 0"
    # ambang berasap lewat muat_asap dengan prakiraan.json palsu
    global R
    asliR = R.baca_json
    jam = [(kini.replace(minute=0, second=0, microsecond=0) + timedelta(hours=n)).strftime("%Y-%m-%dT%H:%MZ") for n in range(1, 4)]
    for pm, ber in (([149, 10, 20], False), ([150, 10, 20], False), ([151, 10, 20], True)):
        R.baca_json = lambda j, pm=pm: {"jam": jam, "dibuat": "x", "kota": [{"nama": "K", "lat": 0.0, "lon": 100.0, "pm": pm}]}
        try:
            h = muat_asap(kini)[0](0.0, 100.0)
        finally:
            R.baca_json = asliR
        assert h["berasap"] is ber and h["pm25_maks"] == max(pm), (pm, h)
    R.baca_json = lambda j: {"jam": jam, "dibuat": "x", "kota": [{"nama": "K", "lat": 0.0, "lon": 100.0, "pm": [None, "x", None]}]}
    try:
        assert muat_asap(kini)[0](0.0, 100.0) is None, "PM kosong = None"
    finally:
        R.baca_json = asliR
    assert maks_pm([None, 3, "a", True]) == 3 and maks_pm([]) is None
    s = susun(kini, {"A": {"nama": "n", "icao": "X", "lat": 0.0, "lon": 100.0}}, {"A": []}, lambda la, lo: None, "k", None)
    assert s["ambang_berasap"]["status"] == "sementara" and s["jarak_kab_maks_km"]["status"] == "hipotesis"
    assert s["base"][0]["asap"] is None and s["renlap"] is None and "tanpa badai petir" in s["catatan"]
    print("uji prakiraan_base: ok")


def main():
    kini = datetime.now(timezone.utc)
    base = {i: b for i, b in R.muat_base().items() if b.get("aktif", 1)}
    try:
        cuaca = tarik(base, kini)
    except Exception as e:
        print("::warning title=prakiraan_base gagal::%s; berkas lama dipertahankan" % e, file=sys.stderr)
        sys.exit(1)
    asap, ket = muat_asap(kini)
    KELUAR.write_text(json.dumps(susun(kini, base, cuaca, asap, ket, renlap_terbaru()), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("prakiraan_base: %d base, %d jam" % (len(base), JAM))


if __name__ == "__main__":
    uji() if sys.argv[1:] == ["uji"] else main()
