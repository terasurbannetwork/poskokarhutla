"""Ukur keterlambatan entri DIBI: selisih hari antara tanggal kejadian (kolom dt) dan waktu baris
masuk basis data (kolom created_at), lewat API Superset dasbor publik dibi.bnpb.go.id (tidak resmi).

created_at hanya bermakna sejak 2025: baris 2024 ke bawah dimigrasikan massal pada Feb dan Mei 2025.
Jam created_at berpuncak 01-02 (UTC naif = 08-09 WIB); dt berpuncak 12-17 WIB. Selisih tanggal
nyaris tidak bergeser oleh zona waktu (kurang dari 1 persen baris dientri sesudah 17.00 UTC).
Bulan terakhir tersensor kanan: baris yang belum dientri belum terlihat, jadi ekor telatnya di bawah nilai sebenarnya.

Pakai: python -I telat_dibi.py  (menulis telat_dibi.json di folder ini)
"""
import collections, json, pathlib, ssl, urllib.request

URL = "https://dibi.bnpb.go.id/api/v1/chart/data"
DI = pathlib.Path(__file__).resolve().parent
LAG = "(created_at::date - dt::date)"


def q(kolom, metrik, saring, batas=50000):
    b = {"datasource": {"id": 1, "type": "table"}, "form_data": {"slice_id": 1, "dashboardId": 1},
         "queries": [{"columns": kolom, "metrics": [{"expressionType": "SQL", "sqlExpression": e, "label": l} for l, e in metrik],
                      "filters": saring, "row_limit": batas, "orderby": []}], "result_format": "json", "result_type": "full"}
    r = urllib.request.Request(URL, json.dumps(b).encode(), {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(r, timeout=300, context=ssl.create_default_context()))["result"][0]["data"]
    if len(d) >= batas:
        raise RuntimeError("batas baris tercapai, data terpotong")
    return d


def sql(label, e):
    return {"expressionType": "SQL", "label": label, "sqlExpression": e}


def ringkas(baris):
    c = collections.Counter()
    for r in baris:
        c[r["lag"]] += r["n"]
    n = sum(c.values())
    if not n:
        return None
    urut = sorted(c.items())

    def kuantil(f):
        acc = 0
        for v, k in urut:
            acc += k
            if acc >= f * n:
                return v

    def lebih(a):
        k = sum(k for v, k in urut if v > a)
        return {"n": k, "persen": round(k / n * 100, 1)}
    return {"baris": n, "median_hari": kuantil(0.5), "p90_hari": kuantil(0.9), "hari_sama": round(c[0] / n * 100, 1),
            "lebih_1": lebih(1), "lebih_3": lebih(3), "lima_atau_lebih": lebih(4), "lebih_7": lebih(7), "lebih_30": lebih(30)}


def jalan():
    kol = ["tahun", "provinsi", "jenis_bencana", "is_bencana", sql("bln", "EXTRACT(MONTH FROM dt)::int"), sql("lag", LAG)]
    d = []
    for th in (2025, 2026):
        d += q(kol, [("n", "COUNT(*)")], [{"col": "tahun", "op": "==", "val": th}])
    for r in d:
        r["provinsi"] = (r["provinsi"] or "").strip()
        r["jenis_bencana"] = (r["jenis_bencana"] or "").strip()
    th = lambda t: [r for r in d if r["tahun"] == t]
    hasil = {
        "sumber": "DIBI BNPB, API Superset dasbor publik (tidak resmi); kolom dt dan created_at",
        "catatan": __doc__.strip().splitlines()[2:5],
        "tahun": {t: ringkas(th(t)) for t in (2025, 2026)},
        "semester": {f"{t}-S{s}": ringkas([r for r in th(t) if (r["bln"] <= 6) == (s == 1)]) for t in (2025, 2026) for s in (1, 2)},
        "bulan": {f"{t}-{b:02d}": ringkas([r for r in th(t) if r["bln"] == b]) for t in (2025, 2026) for b in range(1, 13)},
        "jenis_2026": {}, "provinsi_2026": {}}
    for kunci, keluar in (("jenis_bencana", "jenis_2026"), ("provinsi", "provinsi_2026")):
        g = collections.defaultdict(list)
        for r in th(2026):
            g[r[kunci]].append(r)
        hasil[keluar] = {k: ringkas(v) for k, v in sorted(g.items(), key=lambda kv: -sum(x["n"] for x in kv[1]))}
    (DI / "telat_dibi.json").write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"tahun": hasil["tahun"], "semester": hasil["semester"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    jalan()
