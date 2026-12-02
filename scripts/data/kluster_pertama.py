#!/usr/bin/env python3
"""UD-05a (data/kajian-bnpb/operasi-udara DESAIN-TEKNIS §5): jam deteksi pertama tiap kompleks api, dipertahankan antarputaran.

`awal` di kluster.json = titik tertua dalam jendela 7 hari, jadi bergeser maju saat api bertahan lebih lama; id K#### tak stabil
antarputaran. Di sini tiap kompleks level >= 2 dicocokkan dengan catatan putaran lalu (pusat <= COCOK_KM) dan `pertama_utc` = yang
tertua dari catatan dan `awal`. Catatan: public/data/kluster_pertama.json (ikut cache public/data; hilang = mulai lagi dari `awal`).
COCOK_KM = 3 [HIPOTESIS, pusat bergeser sebagian km antarputaran; belum di-backtest]. Kompleks lahir sebelum berkas ini ada
berpertama_utc = awal jendela (batas atas jam deteksi sebenarnya); UD-05b menghitung respons hanya untuk yang lahir sesudahnya.
Satu pusat cocok ke banyak catatan: ambil yang tertua (gabungan dua api = api yang lebih dulu).

  python3 -I scripts/data/kluster_pertama.py uji
"""
import datetime as dt
import math
import sys

COCOK_KM = 3.0
SIMPAN_HARI = 14   # kompleks aktif <= 168 jam; dua kali lipat sebagai pengaman


def km(a, b, c, d):
    return math.hypot((a - c) * 111.19, (b - d) * 111.19 * math.cos(math.radians((a + c) / 2)))


def lekatkan(fitur, lama, kini):
    """Menulis properties['pertama_utc'] (ISO UTC) pada fitur level >= 2; -> catatan baru {'dibuat', 'catatan': [{lat, lon, p, t}]}.
    `lama` = catatan putaran lalu (dict) atau None; `kini` aware datetime."""
    cat = [c for c in (lama or {}).get("catatan", []) if (kini - dt.datetime.fromisoformat(c["t"])).days < SIMPAN_HARI]
    baru, dipakai = [], set()
    for f in fitur:
        q = f["properties"]
        if q["level"] < 2:
            continue
        awal = dt.datetime.fromisoformat(q["awal"]).astimezone(dt.timezone.utc)
        cocok = [i for i, c in enumerate(cat) if km(q["lat"], q["lon"], c["lat"], c["lon"]) <= COCOK_KM]
        p = min([awal] + [dt.datetime.fromisoformat(cat[i]["p"]) for i in cocok])
        dipakai.update(cocok)
        q["pertama_utc"] = p.isoformat()
        baru.append({"lat": q["lat"], "lon": q["lon"], "p": p.isoformat(), "t": kini.isoformat()})
    sisa = [c for i, c in enumerate(cat) if i not in dipakai]   # tak terlihat putaran ini: simpan sampai kedaluwarsa
    return {"dibuat": kini.isoformat(), "cocok_km": COCOK_KM, "catatan_cocok": {"status": "hipotesis", "ket": "3 km tidak ada di dokumen"}, "catatan": baru + sisa}


def uji():
    U = dt.timezone.utc
    t0 = dt.datetime(2026, 12, 1, 0, 0, tzinfo=U)
    F = lambda lat, lon, awal, lv=3: {"properties": {"lat": lat, "lon": lon, "awal": awal.isoformat(), "level": lv}}
    f1 = [F(-1.0, 110.0, t0), F(-2.0, 111.0, t0, lv=1)]
    c1 = lekatkan(f1, None, t0)
    assert f1[0]["properties"]["pertama_utc"] == t0.isoformat() and "pertama_utc" not in f1[1]["properties"], "level 1 tak ikut"
    # putaran 3 jam lalu 2 hari kemudian: awal jendela bergeser maju, pusat bergeser 1 km -> pertama tetap yang lama
    t2 = t0 + dt.timedelta(days=2)
    f2 = [F(-1.009, 110.0, t0 + dt.timedelta(days=1))]
    c2 = lekatkan(f2, c1, t2)
    assert f2[0]["properties"]["pertama_utc"] == t0.isoformat(), "pertama harus bertahan"
    # pusat 30 km jauhnya = kompleks lain: pertama = awalnya sendiri
    f3 = [F(-1.3, 110.0, t2)]
    c3 = lekatkan(f3, c2, t2 + dt.timedelta(hours=3))
    assert f3[0]["properties"]["pertama_utc"] == t2.isoformat()
    assert len(c3["catatan"]) == 2, "catatan lama yang tak terlihat tetap disimpan"
    # dua catatan lama bergabung ke satu kompleks: yang tertua diambil
    ca = {"dibuat": t0.isoformat(), "catatan": [{"lat": -5.0, "lon": 105.0, "p": (t0 + dt.timedelta(hours=5)).isoformat(), "t": t0.isoformat()},
                                               {"lat": -5.02, "lon": 105.0, "p": t0.isoformat(), "t": t0.isoformat()}]}
    fg = [F(-5.01, 105.0, t0 + dt.timedelta(hours=9))]
    lekatkan(fg, ca, t0 + dt.timedelta(hours=10))
    assert fg[0]["properties"]["pertama_utc"] == t0.isoformat()
    # kedaluwarsa
    c4 = lekatkan([], c3, t2 + dt.timedelta(days=SIMPAN_HARI + 1))
    assert c4["catatan"] == [], c4
    print("uji kluster_pertama: ok")


if __name__ == "__main__":
    uji() if sys.argv[1:] == ["uji"] else sys.exit("pakai: kluster_pertama.py uji")
