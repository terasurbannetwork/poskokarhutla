"""Riwayat titik panas harian bergulir 100 hari (pilihan tren 3 hari s.d. 3 bulan) per provinsi dan kab/kota -> public/data/harian30.json

Dipanggil dari harian.py sesudah hotspot 7 hari diunduh. Hitungan sama dengan angka utama (titik_unik.py): LOKASI UNIK ~375 m per hari
kalender WIB dari MODIS + VIIRS S-NPP + NOAA-20 + NOAA-21, semua keyakinan (titik_unik.KEYAKINAN_MIN; rendah ikut sejak 28 Okt 2026, dulu sedang/tinggi saja).
Hari yang sudah tertutup jendela 7 hari diperbarui tiap jalan; hari yang lebih tua dibawa dari berkas lama
(public/data ikut cache Actions). Hari yang belum ada (jalan pertama, atau cache hilang) diisi mundur dari
FIRMS area API, maksimal 5 hari per permintaan.

S-NPP berhenti (FS.SNPP_AKHIR, 1 Nov 2026 13:00 UTC): hari yang dihitung dari hotspot 7 hari ikut apa adanya (lokasi unik tetap, N20/N21 menutup cakupan);
isi mundur tidak lagi meminta VIIRS_SNPP_NRT dan tidak menuntutnya (firms_sumber.wajib), serta TIDAK PERNAH menghentikan penulisan harian30.json bila
isi mundur gagal (galat = ::warning, hari yang kurang dicoba lagi jalan berikutnya).

Uji tanpa jaringan:  python3 scripts/data/harian30.py uji
"""
import csv, datetime as dt, io, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firms_sumber as FS  # noqa: E402
from firms_sumber import FAMILI, SENSOR, kelas_yakin, muat_ketersediaan, nasional_harian, penuh, unduh  # noqa: E402
import titik_unik as TU  # noqa: E402

SIMPAN = 100
FAM4 = FAMILI + ("VIIRS_NOAA21",)   # isi mundur ikut NOAA-21 (titik_unik.SENSOR)
SENSOR4 = {**SENSOR, "VIIRS_NOAA21": "N21"}
# sumber unduhan (SP atau NRT) dipilih per sensor per hari oleh firms_sumber.py dari /api/data_availability, BUKAN dari umur hari
VERSI = 6   # v6 (1 Jan 2027): titik kawah gunung api dibuang (titik_palsu.disaring), SEMUA hari diisi ulang; generator deck membaca versi ini. v5 (28 Okt 2026): keyakinan rendah ikut, SEMUA hari diisi ulang. v4 (25 Okt 2026): lokasi unik 4 satelit (titik_unik.py), SEMUA hari diisi ulang. v3: hanya keyakinan sedang/tinggi. v1 memilih sumber dari umur hari (SP kosong dianggap nol, VIIRS hilang Jul-Agu 2026); berkas v1 diisi ulang dari MIGRASI_DARI
MIGRASI_DARI = "2000-01-01"   # hari >= ini dibuang saat versi berkas lama < VERSI (kini semua hari)
CURIGA_NAS = 300   # hari kosong padahal titik nasional (musim_harian.json) >= ini = unduhan gagal, diunduh ulang
WIB = dt.timezone(dt.timedelta(hours=7))


def per_hari(titik):
    """{tanggal WIB: {"p": {prov: n}, "k": {"prov|kab": n}}} dari titik ber-adm (lat, lon, t, s, c): lokasi unik per hari (titik_unik.unik)."""
    out = {}
    hari = lambda p: p["t"].astimezone(WIB).date().isoformat()
    for p in TU.unik(sorted(titik, key=lambda p: p["t"]), hari):
        d = hari(p)
        h = out.setdefault(d, {"p": {}, "k": {}})
        h["p"][p["adm"][0]] = h["p"].get(p["adm"][0], 0) + 1
        kb = p["adm"][0] + "|" + p["adm"][1]
        h["k"][kb] = h["k"].get(kb, 0) + 1
    return out


def baca(jalur):
    """Berkas kolom -> {tanggal: {"p":..., "k":...}}."""
    if not os.path.exists(jalur):
        return {}
    d = json.load(open(jalur))
    out = {t: {"p": {}, "k": {}} for t in d["hari"]}
    for kel, isi in (("p", d["prov"]), ("k", d["kab"])):
        for kunci, v in isi.items():
            for t, n in zip(d["hari"], v):
                if n:
                    out[t][kel][kunci] = n
    return out


def tulis(jalur, data, hari_ini):
    hari = sorted(t for t in data if t <= hari_ini)[-SIMPAN:]
    kunci = lambda kel: sorted({k for t in hari for k in data[t][kel]})
    isi = {"versi": VERSI, "dibuat": dt.datetime.now(WIB).isoformat(timespec="minutes"), "hari_ini": hari_ini,
           "catatan": "Titik panas = lokasi unik ~375 m per hari WIB dari MODIS + VIIRS S-NPP (sampai 1 Nov 2026) + NOAA-20 + NOAA-21, semua keyakinan, tanpa sumber panas tetap dan kawah gunung api. Hari ini belum lengkap.",
           "hari": hari,
           "prov": {k: [data[t]["p"].get(k, 0) for t in hari] for k in kunci("p")},
           "kab": {k: [data[t]["k"].get(k, 0) for t in hari] for k in kunci("k")}}
    with open(jalur, "w") as f:
        json.dump(isi, f, ensure_ascii=False, separators=(",", ":"))
    return isi


def gabung(lama, baru, batas_lengkap):
    """Hari >= batas_lengkap diambil dari unduhan baru (jendela 7 hari menutupnya penuh); sisanya dari berkas lama."""
    out = {t: v for t, v in lama.items() if t < batas_lengkap}
    out.update({t: v for t, v in baru.items() if t >= batas_lengkap})
    return out


SARING = None  # callable (lat, lon) -> True bila titik dibuang (sumber statis/industri); dipasang harian.main bila TITIK_PALSU aktif


def isi_mundur(kosong, k, w, ambil, bbox, ket=None):
    """Unduh FIRMS untuk tanggal WIB yang belum ada/curiga. Tanggal WIB d = UTC d-1 17:00 s.d. d 17:00.
    Hanya tanggal yang SEMUA sensornya sukses diunduh yang dikembalikan; sisanya dibiarkan (dicoba lagi jalan berikutnya)."""
    if not kosong:
        return {}
    ket = ket or muat_ketersediaan(k, ambil, FAM4)
    tgl = sorted(dt.date.fromisoformat(t) for t in kosong)
    baris, ok = unduh(tgl[0] - dt.timedelta(days=1), tgl[-1], k, ambil, bbox, ket, famili=FAM4)
    titik, lihat = [], set()
    for s, r in baris:
        jam = r["acq_time"].zfill(4)
        t = dt.datetime.fromisoformat(f"{r['acq_date']}T{jam[:2]}:{jam[2:]}:00+00:00")
        lat, lon = round(float(r["latitude"]), 4), round(float(r["longitude"]), 4)
        if (lat, lon, t, s) in lihat:
            continue
        lihat.add((lat, lon, t, s))
        adm = w.cari(lon, lat)
        if adm and not (SARING and SARING(lat, lon)):
            titik.append({"t": t, "lat": lat, "lon": lon, "s": SENSOR4[s.rsplit("_", 1)[0]], "adm": adm, "c": kelas_yakin(r.get("confidence", ""), s.startswith("MODIS"))})
    hasil = per_hari(titik)
    return {d.isoformat(): hasil.get(d.isoformat(), {"p": {}, "k": {}}) for d in tgl if penuh(ok, d, FAM4)}


def curiga(data, hari_ini, nasional):
    """Tanggal 1..SIMPAN-1 hari lalu yang belum ada, atau kosong padahal nasional >= CURIGA_NAS."""
    h0 = dt.date.fromisoformat(hari_ini)
    out = []
    for i in range(1, SIMPAN):
        t = (h0 - dt.timedelta(days=i)).isoformat()
        if t not in data or (not data[t]["p"] and nasional.get(t, 0) >= CURIGA_NAS):
            out.append(t)
    return sorted(out)


def perbarui(keluar, titik, k, w, ambil, bbox, hari_ini, batas):
    """batas = awal jendela 7 x 24 jam (datetime); hari WIB sesudah tanggal batas tertutup penuh oleh unduhan."""
    jalur = os.path.join(keluar, "harian30.json")
    batas_lengkap = (batas.astimezone(WIB).date() + dt.timedelta(days=1)).isoformat()
    lama, cadangan = baca(jalur), {}
    if lama and json.load(open(jalur)).get("versi", 1) < VERSI:
        cadangan, lama = lama, {t: v for t, v in lama.items() if t < MIGRASI_DARI}   # 1 Jan 2027: FIRMS menolak S-NPP NRT lama (HTTP 400), hari itu tak bisa diisi ulang
        print(f"harian30: migrasi v1 -> v{VERSI}: hari >= {MIGRASI_DARI} diisi ulang")
    data = gabung(lama, per_hari(titik), batas_lengkap)
    kosong = curiga(data, hari_ini, nasional_harian(os.path.join(keluar, "musim_harian.json")))
    if kosong:
        print(f"harian30: isi mundur {len(kosong)} hari ({kosong[0]} s.d. {kosong[-1]})")
        try:   # FIRMS/data_availability bermasalah (mis. VIIRS_SNPP_NRT hilang sebelum jadwal): jendela 7 hari yang sudah dihitung tetap ditulis
            data.update(isi_mundur(kosong, k, w, ambil, bbox))
        except Exception as e:
            print(f"::warning title=harian30 isi mundur::{type(e).__name__}: {FS.sensor_url(e)}; {len(kosong)} hari dicoba lagi jalan berikutnya", file=sys.stderr)
    sisa = [t for t in kosong if t not in data and t in cadangan]
    data.update({t: cadangan[t] for t in sisa})   # hitungan lama lebih baik daripada hari bolong
    if sisa:
        print(f"harian30: {len(sisa)} hari tak bisa diisi ulang, memakai hitungan versi lama ({sisa[0]} s.d. {sisa[-1]})")
    isi = tulis(jalur, data, hari_ini)
    print(f"harian30: {len(isi['hari'])} hari, {len(isi['prov'])} provinsi, {len(isi['kab'])} kab/kota")


def uji_snpp_berhenti():
    """S-NPP berhenti (a: CSV kepala saja, b: galat, c: baris hilang dari data_availability) sebelum dan sesudah FS.SNPP_AKHIR; jam FS dibekukan."""
    import contextlib, tempfile
    D = dt.date.fromisoformat
    PRA, SESUDAH = FS.PRA, FS.SESUDAH
    class W:
        def cari(self, lon, lat):
            return ["62", "Kapuas", "X"]
    HDR = "latitude,longitude,acq_date,acq_time,confidence\n"
    avail = "data_id,min_date,max_date\n" + "".join(f"{f}_SP,2012-01-01,2026-06-30\n{f}_NRT,2026-07-01,2026-12-31\n" for f in ("VIIRS_SNPP", "VIIRS_NOAA20", "VIIRS_NOAA21", "MODIS"))
    avail_c = avail.replace("VIIRS_SNPP_NRT", "X")
    def pabrik(mode, a=avail):
        urls = []
        def ambil(u):
            if "data_availability" in u:
                return a
            urls.append(u)
            if "VIIRS_SNPP" in u:
                if mode == "a":
                    return HDR
                if mode == "b":
                    raise RuntimeError("HTTP Error 400: Bad Request")
            tg = D(u.split("/")[-1])   # satu deteksi tiap hari UTC dalam blok 5 hari, 01.00 UTC = 08.00 WIB hari yang sama
            return HDR + "".join(f"-2.5,100.5,{tg + dt.timedelta(days=n)},0100,h\n" for n in range(int(u.split("/")[-2])))
        return ambil, urls
    snpp = lambda urls: [u for u in urls if "VIIRS_SNPP" in u]
    err = io.StringIO()
    try:
        FS._SEKARANG = SESUDAH
        # sesudah batas aturan menurut TANGGAL DATA: hari UTC <= 1 Nov tetap diminta NRT S-NPP (hari WIB 2 Nov butuh UTC 1 Nov), hari sesudahnya tidak
        for mode, a in (("0", avail), ("a", avail), ("b", avail), ("0", avail_c), ("b", avail_c)):
            ambil, urls = pabrik(mode, a)
            with contextlib.redirect_stderr(err):
                r = isi_mundur(["2026-11-02", "2026-11-03", "2026-11-04"], "K", W(), ambil, "b")
            gagal = mode == "b" and a is avail   # S-NPP NRT galat: WIB 2 Nov (butuh UTC 1 Nov) belum penuh; 3-4 Nov tak menunggu S-NPP
            assert sorted(r) == (["2026-11-03", "2026-11-04"] if gagal else ["2026-11-02", "2026-11-03", "2026-11-04"]) and all(r[d]["p"] == {"62": 1} for d in r), (mode, r)
            assert [u.split("/")[-4:] for u in snpp(urls)] == ([] if a is avail_c else [["VIIRS_SNPP_NRT", "b", "1", "2026-11-01"]]), (mode, snpp(urls))
        # hari WIB 1 Nov (UTC 31 Okt + 1 Nov): S-NPP NRT diminta; galat = belum penuh (dicoba lagi), tanpa pengecualian
        for mode, harap in (("0", ["2026-11-01"]), ("b", [])):
            ambil, urls = pabrik(mode)
            with contextlib.redirect_stderr(err):
                r = isi_mundur(["2026-11-01"], "K", W(), ambil, "b")
            assert list(r) == harap and len(snpp(urls)) == 1, (mode, r, snpp(urls))
        # SEBELUM batas: (b) S-NPP galat = hari belum penuh (dicoba lagi), tanpa pengecualian; sensor lain tidak terpengaruh; (a) kosong = penuh
        FS._SEKARANG = PRA
        ambil, urls = pabrik("b")
        with contextlib.redirect_stderr(err):
            r = isi_mundur(["2026-10-28", "2026-10-29"], "K", W(), ambil, "b")
        assert r == {} and any("NOAA20" in u for u in urls), (r, urls)
        ambil, urls = pabrik("a")
        with contextlib.redirect_stderr(err):
            r = isi_mundur(["2026-10-28", "2026-10-29"], "K", W(), ambil, "b")
        assert sorted(r) == ["2026-10-28", "2026-10-29"] and len(snpp(urls)) >= 1, r
        # (c) sebelum batas: muat_ketersediaan RuntimeError (hari bolong = gagal keras) TETAPI perbarui() tetap menulis harian30.json
        ambil, urls = pabrik("0", avail_c)
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                perbarui(d, [{"t": dt.datetime(2026, 10, 28, 5, 0, tzinfo=dt.timezone.utc), "lat": -2.0, "lon": 113.0, "s": "N20", "c": 1, "adm": ["62", "Kapuas", "X"]}],
                         "K", W(), ambil, "b", "2026-10-29", dt.datetime(2026, 10, 22, tzinfo=dt.timezone.utc))
            h = json.load(open(os.path.join(d, "harian30.json")))
            assert h["hari"][-1] == "2026-10-28" and h["prov"]["62"][-1] == 1, "isi mundur gagal tidak boleh menahan penulisan"
        assert "::warning title=harian30 isi mundur" in err.getvalue() and "data_availability tak lengkap" in err.getvalue()
    finally:
        FS._SEKARANG = None


def uji():
    import tempfile
    FS._SEKARANG = FS.PRA   # hermetis: jam dibekukan sebelum SNPP_AKHIR (sesudahnya VIIRS_SNPP_NRT tak diminta lagi; lihat uji_snpp_berhenti)
    t = lambda s: dt.datetime.fromisoformat(s)
    a = lambda **x: {"lat": -2.0, "lon": 113.0, "adm": ["62", "Kapuas", "X"], **x}
    titik = [a(t=t("2026-10-12T18:00:00+00:00"), s="N", c=1),                  # 13 Okt WIB
             a(t=t("2026-10-12T16:00:00+00:00"), s="M", c=1),                  # 12 Okt WIB
             a(t=t("2026-10-12T16:50:00+00:00"), s="N21", c=1),                # 12 Okt WIB, sel sama: lokasi yang sama, tidak menambah
             a(t=t("2026-10-12T19:00:00+00:00"), s="N21", c=2, lon=113.02)]    # 13 Okt WIB, sel lain (~2,2 km): NOAA-21 dihitung
    h = per_hari(titik + [a(t=t("2026-10-12T18:00:00+00:00"), s="N", c=0, lat=-3.0)])   # keyakinan rendah IKUT dihitung (28 Okt 2026)
    assert h["2026-10-13"]["p"]["62"] == 3 and h["2026-10-12"]["k"]["62|Kapuas"] == 1, h
    lama = {"2026-10-01": {"p": {"62": 9}, "k": {}}, "2026-10-12": {"p": {"62": 99}, "k": {}}}
    g = gabung(lama, h, "2026-10-07")
    assert g["2026-10-01"]["p"]["62"] == 9 and g["2026-10-12"]["p"]["62"] == 1, g
    with tempfile.TemporaryDirectory() as d:
        j = os.path.join(d, "harian30.json")
        tulis(j, g, "2026-10-13")
        assert baca(j)["2026-10-01"]["p"]["62"] == 9
        assert json.load(open(j))["hari"][-1] == "2026-10-13"
    with tempfile.TemporaryDirectory() as d:   # migrasi versi dengan FIRMS mati: hari lama tidak hilang
        j = os.path.join(d, "harian30.json")
        tulis(j, {"2026-10-08": {"p": {"62": 7}, "k": {}}}, "2026-10-13")
        x = json.load(open(j)); x["versi"] = VERSI - 1; json.dump(x, open(j, "w"))
        def mati(u): raise RuntimeError("HTTP 400")
        perbarui(d, [], "K", None, mati, "b", "2026-10-13", dt.datetime(2026, 10, 9, tzinfo=dt.timezone.utc))
        assert baca(j)["2026-10-08"]["p"] == {"62": 7} and json.load(open(j))["versi"] == VERSI
    # hari kosong padahal nasional besar = curiga; kosong dengan nasional kecil = nol sungguhan; tak ada = curiga
    ds = {"2026-10-10": {"p": {}, "k": {}}, "2026-10-11": {"p": {}, "k": {}}, "2026-10-12": {"p": {"62": 1}, "k": {}}}
    c = curiga(ds, "2026-10-13", {"2026-10-10": 5000, "2026-10-11": 40})
    assert "2026-10-10" in c and "2026-10-11" not in c and "2026-10-12" not in c and "2026-10-09" in c, c
    # isi_mundur memakai sumber dari ketersediaan: SP kosong untuk hari NRT tidak boleh jadi nol; balasan galat = hari tidak dikembalikan
    class W:
        def cari(self, lon, lat):
            return ["62", "Kapuas", "X"]
    avail = "data_id,min_date,max_date\n" + "".join(f"{f}_SP,2012-01-01,2026-10-10\n{f}_NRT,2026-10-11,2026-12-31\n" for f in ("VIIRS_SNPP", "VIIRS_NOAA20", "VIIRS_NOAA21", "MODIS"))
    pakai = []
    def ambil(u):
        if "data_availability" in u:
            return avail
        pakai.append(u.split("/")[-4])
        return "latitude,longitude,acq_date,acq_time,confidence\n-2.5,100.5,2026-10-11,0100,90\n-2.6,100.5,2026-10-11,0100,l\n"
    r = isi_mundur(["2026-10-11", "2026-10-12"], "K", W(), ambil, "b")
    assert r["2026-10-12"]["p"] == {} and r["2026-10-11"]["p"]["62"] == 2, r   # 4 famili x (SP + NRT) menjawab titik yang sama = SATU lokasi per sel (baris "l" di sel kedua ikut sejak 28 Okt 2026); 12 Okt WIB kosong
    assert any(x.endswith("_NRT") for x in pakai) and any(x.endswith("_SP") for x in pakai), pakai
    assert isi_mundur(["2026-10-11"], "K", W(), lambda u: avail if "data_av" in u else "Invalid MAP_KEY", "b") == {}
    assert [kelas_yakin(x, False) for x in "lnh"] == [0, 1, 2] and [kelas_yakin(x, True) for x in ("29", "30", "79", "80", "")] == [0, 1, 1, 2, 0]
    uji_snpp_berhenti()
    print("harian30: uji lolos")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["uji"]:
        uji()
