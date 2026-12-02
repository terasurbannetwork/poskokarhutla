"""HH-09 (paket hulu-hilir): genangan produk resmi (UNOSAT di HDX, Charter bila ada) berdampingan dengan GFM, jalan tergenang, desa tergenang.

Tidak ada gabungan: tiap sumber genangan lengkap sendiri (luas per zona, jalan_km, desa_any, desa_10); GFM dibaca dari `banjir_gfm` (paket
genangan-satelit), tidak dihitung ulang di sini. Kesepakatan = Jaccard pada kisi 110 m; bukan akurasi salah satu produk.
Kisi 110 m = sel 0,001 derajat (sama dengan scripts/umum/bangunan.py); sel (iy, ix) berpusat di ((iy+.5)*0,001, (ix+.5)*0,001).
UNOSAT: HDX package_search; hanya paket yang punya sumber daya SHP/GDB/GeoJSON yang bisa dibaca; tautan peta web saja = status "tanpa_data".
Lisensi per paket (license_id) dicatat di keluaran (Q12; paket Aceh Nov 2025 = cc-by-sa). Zip mentah di data/raw/banjir/resmi/ (gitignored, unduhan atas izin pemilik).
Jalan: segmen jalan Overture (DuckDB lokal, Q16) dipotong 50 m, titik tengah di sel tergenang -> km, pembulatan 0,1; "potongan 50 m, perkiraan".
Desa: public/geo/desa/<kab>.json; `desa_any` = desa dengan >= 1 sel tergenang, `desa_10` = desa dengan >= 10 persen selnya tergenang (Q17); keduanya selalu bersama.
Pakai:  python3 scripts/banjir/hulu_hilir_resmi.py uji
        python3 scripts/banjir/hulu_hilir_resmi.py cari "unosat flood aceh"     # metadata HDX saja, tanpa unduhan"""
import json, math, os, sys, urllib.parse, urllib.request

AWAL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AWAL)
from umum import MENTAH  # noqa: E402

STEP = 0.001
HDX = "https://data.humdata.org/api/3/action/package_search?rows=10&q="
UA = "poskobanjir/1.0 (+github.com/pangantara/poskokarhutla)"
DIR_RESMI = os.path.join(MENTAH, "resmi")
FORMAT_DATA = ("shp", "gdb", "geodatabase", "geojson", "gpkg")
POTONGAN_M = 50.0


def ha_sel(iy):
    lat = (iy + .5) * STEP
    return STEP * 111.32 * math.cos(math.radians(lat)) * STEP * 110.574 * 100


# ---------------------------------------------------------------- kisi
def sel_dalam(rings):
    """cincin (daftar [(lon, lat)]) -> himpunan sel (iy, ix) yang pusatnya di dalam (even-odd, lubang ikut)"""
    from bukti_das import Garis
    g = Garis(rings)
    out = set()
    if not g.sisi:
        return out
    for iy in range(int(math.floor(g.bbox[1] / STEP)), int(math.floor(g.bbox[3] / STEP)) + 1):
        for a, b in g.rentang((iy + .5) * STEP):
            out.update((iy, ix) for ix in range(int(math.ceil(a / STEP - .5)), int(math.floor(b / STEP - .5)) + 1))
    return out


def luas_ha(sel):
    return sum(ha_sel(iy) for iy, _ in sel)


def per_zona(sel, tinggi, zona):
    """sel -> {zona: ha}; tinggi(lat, lon) -> m atau NaN; zona(z) -> 'hulu'|'tengah'|'hilir'|'tak'. Sel tanpa tinggi masuk 'tak' (tidak dibuang)."""
    out = {}
    for iy, ix in sel:
        z = zona(tinggi((iy + .5) * STEP, (ix + .5) * STEP))
        out[z] = out.get(z, 0.0) + ha_sel(iy)
    return {k: round(v, 1) for k, v in sorted(out.items())}


def kesepakatan(a, b):
    """|A n B| / |A u B| pada kisi yang sama; None bila gabungan kosong (bukan 0)"""
    u = len(a | b)
    return None if u == 0 else round(len(a & b) / u, 4)


def desa_tergenang(sel, desa):
    """desa {kode: set sel miliknya}; -> {"desa_any", "desa_10", "n_desa"}. desa tanpa sel (poligon terlalu kecil) tidak masuk penyebut desa_10."""
    ada = {k: s for k, s in desa.items() if s}
    kena = {k: len(s & sel) for k, s in ada.items()}
    return {"desa_any": sum(1 for v in kena.values() if v > 0), "desa_10": sum(1 for k, v in kena.items() if v >= 0.1 * len(ada[k])), "n_desa": len(ada)}


def jalan_km(sel, segmen, potongan_m=POTONGAN_M):
    """segmen [[(lon, lat), ...]] -> km (0,1 km) potongan `potongan_m` yang titik tengahnya di sel tergenang"""
    tot = 0.0
    for ruas in segmen:
        for (x1, y1), (x2, y2) in zip(ruas, ruas[1:]):
            lat = (y1 + y2) / 2
            mx, my = 111320 * math.cos(math.radians(lat)), 110574
            p = math.hypot((x2 - x1) * mx, (y2 - y1) * my)
            n = max(1, int(round(p / potongan_m)))
            for k in range(n):
                f = (k + .5) / n
                if (int(math.floor((y1 + f * (y2 - y1)) / STEP)), int(math.floor((x1 + f * (x2 - x1)) / STEP))) in sel:
                    tot += p / n
    return round(tot / 1000, 1)


def ringkas_sumber(nama, lisensi, sel, tinggi=None, zona=None, desa=None, jalan=None):
    """satu sumber genangan -> dict ALGORITMA 7; bagian tanpa masukan ditulis None (bukan 0) dan dicatat di `kosong`"""
    r = {"sumber": nama, "lisensi": lisensi, "luas_ha": round(luas_ha(sel), 1), "kosong": []}
    for kunci, ada, isi in (("zona", tinggi is not None and zona is not None, lambda: per_zona(sel, tinggi, zona)),
                            ("desa", desa is not None, lambda: desa_tergenang(sel, desa)),
                            ("jalan_km", jalan is not None, lambda: jalan_km(sel, jalan))):
        if ada:
            r[kunci] = isi()
        else:
            r[kunci] = None
            r["kosong"].append({"bagian": kunci, "alasan": "masukan belum tersedia"})
    return r


# ---------------------------------------------------------------- UNOSAT di HDX (metadata)
def _json(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60))


def cari_unosat(q, ambil=_json):
    """-> [{paket, judul, lisensi, diubah, status: 'poligon'|'tanpa_data', sumber_daya: [{format, ukuran, url}]}]; hanya paket UNOSAT (url unosat.org atau 'unosat' di nama)"""
    d = ambil(HDX + urllib.parse.quote(q))["result"]["results"]
    out = []
    for p in d:
        sd = [{"format": r.get("format", ""), "ukuran": r.get("size"), "url": r.get("url", "")} for r in p.get("resources", [])]
        if not ("unosat" in p["name"].lower() or any("unosat.org" in r["url"] for r in sd)):
            continue
        data = [r for r in sd if r["format"].lower() in FORMAT_DATA]
        out.append({"paket": p["name"], "judul": p.get("title", ""), "lisensi": p.get("license_id"), "diubah": (p.get("metadata_modified") or "")[:10],
                    "status": "poligon" if data else "tanpa_data", "sumber_daya": data or sd[:3]})
    return out


# ---------------------------------------------------------------- uji
def uji():
    kot = lambda x0, y0, x1, y1: [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]
    # kisi: kotak 0,01 x 0,01 derajat = 100 sel; lubang 0,002 x 0,002 = 4 sel dibuang
    s = sel_dalam([kot(107.0, -6.0, 107.01, -5.99)])
    assert len(s) == 100, len(s)
    assert len(sel_dalam([kot(107.0, -6.0, 107.01, -5.99), kot(107.004, -5.996, 107.006, -5.994)])) == 96, "lubang harus dibuang"
    assert abs(luas_ha(s) - 0.01 * 111.32 * math.cos(math.radians(5.995)) * 0.01 * 110.574 * 100) < 0.5, luas_ha(s)
    # zona: sel di bawah 50 m = hilir, tanpa tinggi (NaN) = tak (bukan hilang dari tabel)
    nan = float("nan")
    zon = lambda z: "tak" if z != z else "hulu" if z > 500 else "hilir" if z < 50 else "tengah"
    pz = per_zona(s, lambda la, lo: nan if lo > 107.005 else 10.0, zon)
    assert set(pz) == {"hilir", "tak"} and abs(pz["hilir"] - pz["tak"]) < 1.0, pz
    # kesepakatan
    a, b = sel_dalam([kot(107.0, -6.0, 107.01, -5.99)]), sel_dalam([kot(107.005, -6.0, 107.015, -5.99)])
    assert kesepakatan(a, b) == round(50 / 150, 4) and kesepakatan(set(), set()) is None and kesepakatan(a, set()) == 0.0, kesepakatan(a, b)
    # desa: dua desa 0,005 lebar; genangan menutup 3 dari 25 kolom? desa D1 = 5 kolom x 10 baris = 50 sel, tergenang 4 sel = 8 persen; D2 tergenang 10 sel = 20 persen
    d1, d2 = sel_dalam([kot(107.0, -6.0, 107.005, -5.99)]), sel_dalam([kot(107.005, -6.0, 107.01, -5.99)])
    gen = {(iy, ix) for iy, ix in d1 if ix == min(x for _, x in d1) and iy < min(y for y, _ in d1) + 4} | {(iy, ix) for iy, ix in d2 if iy == min(y for y, _ in d2)}
    r = desa_tergenang(gen, {"D1": d1, "D2": d2, "D3": set()})
    assert r == {"desa_any": 2, "desa_10": 1, "n_desa": 2}, r
    # jalan: ruas 1 km barat-timur sepanjang lintang -5,9955 melewati sel tergenang di separuh luasnya
    lat = -5.9955
    ruas = [[(107.0, lat), (107.009, lat)]]
    sel_gen = {c for c in s if c[1] < 107004}   # 4 kolom pertama dari 10 (0,004 derajat = sekitar 0,44 km)
    km = jalan_km(sel_gen, ruas)
    assert abs(km - 0.004 * 111.32 * math.cos(math.radians(abs(lat)))) < 0.1, km
    assert jalan_km(set(), ruas) == 0.0
    # ringkas: bagian tanpa masukan = None dan tercatat (bukan 0)
    rs = ringkas_sumber("UNOSAT_x", "cc-by-sa", s)
    assert rs["zona"] is None and rs["desa"] is None and rs["jalan_km"] is None and len(rs["kosong"]) == 3 and rs["luas_ha"] > 0
    # HDX: paket berpoligon dan paket tautan web
    palsu = lambda u: {"result": {"results": [
        {"name": "accumulated-water-extents-x", "title": "T", "license_id": "cc-by-sa", "metadata_modified": "2026-06-24T00:00:00", "resources": [
            {"format": "SHP", "size": 81074059, "url": "https://unosat.org/a.zip"}, {"format": "XLSX", "size": 1, "url": "https://unosat.org/b.xlsx"}]},
        {"name": "unosat-live-web-map-landslide-in-indonesia", "license_id": "cc-by-sa", "resources": [{"format": "Web App", "url": "https://unosat.org/x"}]},
        {"name": "eos-rs-sumatra-floods", "license_id": "cc-by", "resources": [{"format": "GeoTIFF", "url": "https://humdata.org/z"}]}]}}
    c = cari_unosat("x", palsu)
    assert [p["status"] for p in c] == ["poligon", "tanpa_data"] and c[0]["sumber_daya"][0]["format"] == "SHP" and c[0]["lisensi"] == "cc-by-sa", c
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["uji"]:
        uji()
    elif a[:1] == ["cari"] and len(a) > 1:
        print(json.dumps(cari_unosat(a[1]), indent=1, ensure_ascii=False))
    else:
        print(__doc__)
