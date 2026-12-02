#!/usr/bin/env python3
"""Zona terbang Misi Udara (paket data/kajian-bnpb/misi-udara/, tiket MU-05, MU-07, MU-08, MU-15).

Bagian 1 (MU-15), catatan InaRISK: indeks bahaya letusan gunung api dan tsunami (raster ImageServer BNPB) per titik lewat `identify`.
Keputusan pemilik K8 (24 Nov 2026, "Sebagai catatan"): hanya tingkat `perhatian`; tidak pernah larangan, tidak pernah membelokkan rute.
Legenda layanan bertipe "Stretched" (ramp 0..1 tanpa batas kelas), jadi nilai mentah dicatat dan kelas ditulis "belum ada dari legenda";
ambang tidak dikarang. Gagal atau timeout = catatan "InaRISK tidak menjawab", bukan nol. Tidak pernah menulis "aman". Stdlib saja.

  python3 -I scripts/umum/zona_terbang.py uji
  python3 -I scripts/umum/zona_terbang.py cek LAT LON      # butuh jaringan
"""
import json
import math
import re
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
TEMBOLOK = AKAR / "data/raw/misi_udara/inarisk_identify.json"  # data/raw digitignore; tidak pernah ke public/ (D7)
DASAR = "https://gis.bnpb.go.id/server/rest/services/inarisk"
LAYANAN = {"gunung api": "INDEKS_BAHAYA_GUNUNGAPI", "tsunami": "INDEKS_BAHAYA_TSUNAMI"}
KELAS_KET = "kelas belum ada dari legenda"
GAGAL = "InaRISK tidak menjawab"


def url_layanan(bencana):
    return f"{DASAR}/{LAYANAN[bencana]}/ImageServer"


def _identify(bencana, lat, lon, batas=15):
    q = urllib.parse.urlencode({"geometry": json.dumps({"x": lon, "y": lat, "spatialReference": {"wkid": 4326}}),
                                "geometryType": "esriGeometryPoint", "returnGeometry": "false", "f": "json"})
    req = urllib.request.Request(f"{url_layanan(bencana)}/identify?{q}", headers={"User-Agent": "pantau-bencana/1.0"})
    with urllib.request.urlopen(req, timeout=batas) as r:
        return json.loads(r.read())


def sah_baris(b):
    """Baris tanpa sumber atau tanggal ambil ditolak; tingkat selain perhatian ditolak (K8)."""
    return (b.get("tingkat") == "perhatian" and str(b.get("sumber", "")).startswith("https://")
            and len(str(b.get("tanggal_ambil", ""))) == 10 and b.get("bencana") in LAYANAN)


def catatan_titik(lat, lon, nama="", ambil=_identify, hari=None, tembolok=None):
    """-> daftar baris perhatian (satu per bencana). `tembolok` dict kunci 'bencana|lat|lon|tanggal' -> baris; bebas jaringan bila ada."""
    hari = hari or date.today().isoformat()
    keluar = []
    for bencana in LAYANAN:
        kunci = f"{bencana}|{lat:.4f}|{lon:.4f}|{hari}"
        if tembolok is not None and kunci in tembolok:
            keluar.append(tembolok[kunci])
            continue
        b = {"bencana": bencana, "tingkat": "perhatian", "titik": nama, "lat": round(lat, 4), "lon": round(lon, 4),
             "sumber": url_layanan(bencana), "tanggal_ambil": hari, "nilai": None, "kelas": None}
        try:
            v = ambil(bencana, lat, lon).get("value")
            n = float(v)  # 'NoData' -> ValueError
            b["nilai"] = round(n, 3)
            b["catatan"] = f"indeks bahaya InaRISK {bencana} {b['nilai']} (skala 0 sampai 1); {KELAS_KET}"
        except (ValueError, TypeError):
            b["catatan"] = f"InaRISK {bencana}: tidak ada nilai di titik ini (di luar cakupan raster); bukan berarti nol"
        except Exception:  # jaringan, timeout, JSON rusak, token: semuanya bukan galat fatal
            b["catatan"] = f"{GAGAL} untuk {bencana}"
            keluar.append(b)  # kegagalan tidak ditembolok
            continue
        if tembolok is not None:
            tembolok[kunci] = b
        keluar.append(b)
    return keluar


def catatan_rute(titik, **kw):
    """titik: [(nama, lat, lon)] (titik darat dan simpul rute). -> baris sah saja; rute tidak disentuh."""
    tb = kw.pop("tembolok", None)
    if tb is None and kw.get("ambil") is None:
        try:
            tb = json.loads(TEMBOLOK.read_text())
        except Exception:
            tb = {}
    baris = [b for n, la, lo in titik for b in catatan_titik(la, lo, n, tembolok=tb, **kw)]
    if kw.get("ambil") is None and tb:
        try:
            TEMBOLOK.parent.mkdir(parents=True, exist_ok=True)
            TEMBOLOK.write_text(json.dumps(tb, ensure_ascii=False))
        except OSError:
            pass
    return [b for b in baris if sah_baris(b)]


# ---------------------------------------------------------------- MU-05, MU-07: zona per bencana, belokan, kelayakan terbang
# Pekerjaan pemeriksa zona (ALGORITMA 3, 4, 7). Semua angka batas lewat `nilai(id)` dari batas_terbang.json; tidak ada angka di sini
# kecuali geometri (derajat ke km). Zona dari semua bencana diperiksa di tiap flight plan (aturan umum 1).
class Galat(ValueError):
    """Titik darat di zona larangan, atau zona manual cacat; pesan berbahasa Indonesia."""


STATUS_BELUM = "zona belum diperiksa"
STATUS_TIDAK = "tidak memotong zona yang diketahui"
STATUS_BELOK = "dibelokkan"
STATUS_ORANG = "perlu diputuskan orang"
WIB = timedelta(hours=7)
K_DERAJAT = math.pi * 6371.0088 / 180  # km per derajat
SUMBER = {
    "gunungapi": "public/banjir/data/gunungapi_status.json", "abu": "public/banjir/data/abu_gunungapi.json",
    "tsunami": "public/gempa/data/inatews_tsunami.json", "tsunami_kab": "public/gempa/data/tsunami_zona.json",
    "peringatan": "public/data/peringatan.json", "siklon": "public/banjir/data/cuaca_siklon.json",
    "metar": "public/banjir/data/cuaca_metar.json", "banjir": "public/banjir/data/status.json",
    "longsor": "public/longsor/data/nowcast.json", "longsor_kec": "public/longsor/data/kerentanan.json",
}
SIAGA_BANJIR = 2  # tingkat Siaga di status.json banjir, sama dengan SIAGA di scripts/banjir/dampak.py


def baca_berkas(nama):
    """Isi JSON sumber `nama` (kunci SUMBER) atau None bila tidak terbaca. Pemanggil mencetak "tidak ada data", bukan lolos."""
    try:
        return json.loads((AKAR / SUMBER[nama]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def waktu(s):
    if not isinstance(s, str):
        return None
    try:
        d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone(WIB))


def jam_wib(d):
    return d.astimezone(timezone(WIB)).strftime("%Y-%m-%d %H.%M WIB")


def _hav(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def _proj(lat0, lon0):
    c = math.cos(math.radians(lat0))
    return (lambda lat, lon: ((lon - lon0) * c * K_DERAJAT, (lat - lat0) * K_DERAJAT),
            lambda x, y: (lat0 + y / K_DERAJAT, lon0 + x / (K_DERAJAT * c)))


def _jarak_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _dalam(p, ring):
    c, j = False, len(ring) - 1
    for i in range(len(ring)):
        if (ring[i][1] > p[1]) != (ring[j][1] > p[1]) and p[0] < (ring[j][0] - ring[i][0]) * (p[1] - ring[i][1]) / (ring[j][1] - ring[i][1]) + ring[i][0]:
            c = not c
        j = i
    return c


def _silang(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def _ring_xy(ring):
    """cincin GeoJSON [[lon, lat]...] -> bidang km."""
    f, _ = _proj(ring[0][1], ring[0][0])
    return f, [f(la, lo) for lo, la in ring]


def _titik_di_poligon(lat, lon, ring):
    f, r = _ring_xy(ring)
    return _dalam(f(lat, lon), r)


def _seg_poligon(a, b, ring):
    f, r = _ring_xy(ring)
    pa, pb = f(*a), f(*b)
    return _dalam(pa, r) or _dalam(pb, r) or any(_silang(pa, pb, r[i], r[(i + 1) % len(r)]) for i in range(len(r)))


def _jarak_rute_titik(nodes, lat, lon):
    f, _ = _proj(lat, lon)
    p = [f(n["lat"], n["lon"]) for n in nodes]
    return min(_jarak_seg((0, 0), p[i - 1], p[i]) for i in range(1, len(p))) if len(p) > 1 else math.hypot(*p[0])


def _jarak_seg_pusat(z, a, b):
    f, _ = _proj(z["lat"], z["lon"])
    return _jarak_seg((0, 0), f(a["lat"], a["lon"]), f(b["lat"], b["lon"]))


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def _norm_kab(s):
    return re.sub(r"^(kab\.|kabupaten)\s+", "", str(s).strip().lower())


def _zona(id_, bencana, tingkat, bentuk, nama, sumber, waktu_data, alasan, **geo):
    return dict(id=id_, bencana=bencana, tingkat=tingkat, bentuk=bentuk, nama=nama, sumber=sumber, waktu_data=waktu_data, alasan=alasan, **geo)


def _segar(baca, kunci, label, wkt, batas_id, kini, nilai, baris):
    """Data sumber bila ada dan tidak basi; selain itu satu baris 'tidak diperiksa' (aturan umum 2 dan 3) dan None."""
    d = baca(kunci)
    if d is None:
        baris.append({"sumber": label, "hasil": "tidak diperiksa", "keterangan": "tidak ada data", "waktu_data": None})
        return None, None
    w = wkt(d)
    if w is None:
        baris.append({"sumber": label, "hasil": "tidak diperiksa", "keterangan": "waktu data tidak terbaca, dianggap tidak ada", "waktu_data": None})
        return None, None
    if batas_id and (kini - w) > timedelta(hours=nilai(batas_id)):
        baris.append({"sumber": label, "hasil": "tidak diperiksa", "keterangan": "data %s basi sejak %s, tidak diperiksa" % (label, jam_wib(w + timedelta(hours=nilai(batas_id)))), "waktu_data": w.isoformat()})
        return None, None
    return d, w


def zona_manual(daftar):
    """Zona isian staf (Q14): wajib nama, alasan, sumber; lingkaran (lat, lon, radius_km) atau poligon ([[lon, lat]...])."""
    keluar = []
    for i, m in enumerate(daftar or [], 1):
        if not isinstance(m, dict):
            raise Galat("zona manual %d bukan objek" % i)
        for k in ("nama", "alasan", "sumber"):
            if not str(m.get(k) or "").strip():
                raise Galat("zona manual %d: %s wajib diisi" % (i, k))
        tg = m.get("tingkat", "larangan")
        if tg not in ("larangan", "perhatian"):
            raise Galat("zona manual %d: tingkat hanya larangan atau perhatian" % i)
        base = (m.get("bencana") or "manual", tg)
        try:
            if m.get("poligon"):
                ring = [(float(a), float(b)) for a, b in m["poligon"]]
                if len(ring) < 3:
                    raise ValueError
                geo = dict(poligon=ring)
                bentuk = "poligon"
            else:
                geo = dict(lat=float(m["lat"]), lon=float(m["lon"]), r_km=float(m["radius_km"]))
                bentuk = "lingkaran"
                if not (0 < geo["r_km"] < 1000 and all(map(math.isfinite, (geo["lat"], geo["lon"])))):
                    raise ValueError
        except (KeyError, TypeError, ValueError):
            raise Galat("zona manual %d: bentuk cacat (lingkaran butuh lat, lon, radius_km; poligon butuh minimal 3 titik [lon, lat])" % i)
        keluar.append(_zona("manual-%d" % i, base[0], tg, bentuk, str(m["nama"])[:80], str(m["sumber"])[:120], "isian staf", str(m["alasan"])[:160], **geo))
    return keluar


def bentuk_zona(baca, kini, nilai, terbang=None, manual=()):
    """-> (zona, pemeriksaan). `baca(kunci)` mengembalikan JSON sumber atau None; `terbang` = datetime jam terbang (bawaan kini).
    Tiap sumber yang tidak terbaca atau basi menjadi satu baris 'tidak diperiksa'; zona tidak pernah dibuat dari data basi."""
    terbang = terbang or kini
    Z, baris = [], []
    wd = lambda d: waktu(d.get("dibuat"))
    # gunung api
    d, w = _segar(baca, "gunungapi", "gunungapi_status.json", wd, "basi_gunungapi_jam", kini, nilai, baris)
    if d:
        pen, j0, j1 = nilai("penyangga_gunungapi_km"), nilai("jarak_gunung_tanpa_radius_km"), nilai("jarak_gunung_level1_km")
        src = "PVMBG lewat MAGMA (gunungapi_status.json)"
        for g in d.get("gunung") or []:
            lv, r = g.get("level"), g.get("radius_km")
            if not isinstance(lv, int) or g.get("lat") is None or g.get("lon") is None:
                continue
            ket = "%s, Level %s" % (g["nama"], lv)
            if isinstance(r, (int, float)) and r > 0:
                Z.append(_zona("ga-" + _slug(g["nama"]), "gunung api", "larangan", "lingkaran", "Gunung %s, radius %s km + penyangga %s km" % (g["nama"], r, pen), src, w.isoformat(),
                               "radius larangan rekomendasi PVMBG %s km ditambah penyangga %s km (sementara)" % (r, pen), lat=g["lat"], lon=g["lon"], r_km=r + pen, r_dasar_km=r))
            elif lv >= 2:
                Z.append(_zona("ga-" + _slug(g["nama"]), "gunung api", "larangan", "tanpa_bentuk", "Gunung %s Level %s tanpa radius rekomendasi" % (g["nama"], lv), src, w.isoformat(),
                               "radius tidak ada di data; rute dalam %s km perlu diputuskan orang (sementara)" % j0, lat=g["lat"], lon=g["lon"], periksa_km=j0))
            else:
                Z.append(_zona("ga-" + _slug(g["nama"]), "gunung api", "perhatian", "titik", "Gunung %s Level I" % g["nama"], src, w.isoformat(),
                               "Level I dicatat bila rute dalam %s km (sementara)" % j1, lat=g["lat"], lon=g["lon"], periksa_km=j1))
        baris.append({"sumber": "gunungapi_status.json", "hasil": "diperiksa", "keterangan": "%d gunung" % len(d.get("gunung") or []), "waktu_data": w.isoformat()})
    # abu (model)
    d, w = _segar(baca, "abu", "abu_gunungapi.json", wd, "basi_abu_jam", kini, nilai, baris)
    if d:
        n = 0
        for g in d.get("gunung") or []:
            for j in g.get("jejak") or []:
                if j.get("poligon") and not j.get("di_bawah_ambang"):
                    n += 1
                    Z.append(_zona("abu-%s-%sj" % (g.get("id"), j.get("jam")), "gunung api", "larangan", "poligon", "Jejak abu %s %s jam" % (g.get("nama"), j.get("jam")), "abu_gunungapi.json (model, bukan pengamatan)",
                                   w.isoformat(), "jejak abu model di atas ambang penerbangan; model, bukan pengamatan", poligon=[tuple(p) for p in j["poligon"]]))
        baris.append({"sumber": "abu_gunungapi.json", "hasil": "diperiksa", "keterangan": "%d jejak di atas ambang (model, bukan pengamatan)" % n, "waktu_data": w.isoformat()})
    # tsunami (titik darat saja, Q8)
    t, w = _segar(baca, "tsunami", "inatews_tsunami.json", wd, "basi_tsunami_jam", kini, nilai, baris)
    if t:
        tk, aktif = baca("tsunami_kab") or {}, 0
        for kunci, kej in (t.get("kejadian") or {}).items():
            bl = (kej.get("buletin") or [None])[-1]
            if not bl or bl.get("berakhir"):
                continue
            aktif += 1
            kab = ((tk.get("kejadian") or {}).get(kunci) or {}).get("kab")
            if not kab:
                baris.append({"sumber": "tsunami_zona.json", "hasil": "tidak diperiksa", "keterangan": "peringatan aktif %s belum dipetakan ke kabupaten" % kunci, "waktu_data": w.isoformat()})
                continue
            for kode, k in kab.items():
                Z.append(_zona("ts-%s-%s" % (kunci, kode), "tsunami", "larangan", "wilayah", "%s, peringatan tsunami %s" % (k["nama"], k.get("tingkat_tertinggi")), "BMKG InaTEWS (inatews_tsunami.json, tsunami_zona.json)",
                               w.isoformat(), "kabupaten dalam peringatan aktif; titik darat ditolak, lintasan di atasnya boleh", prov=kode[:2], kab=_norm_kab(k["nama"]), darat_saja=True))
        baris.append({"sumber": "inatews_tsunami.json", "hasil": "diperiksa", "keterangan": "%d peringatan aktif" % aktif, "waktu_data": w.isoformat()})
    # peringatan cuaca BMKG pada jam terbang
    d, w = _segar(baca, "peringatan", "peringatan.json", wd, None, kini, nilai, baris)
    if d:
        n = 0
        for p in d.get("nowcast") or []:
            m, s = waktu(p.get("mulai")), waktu(p.get("selesai"))
            if not (m and s and m <= terbang <= s):
                continue
            for k, ring in enumerate(p.get("polygon") or []):
                if len(ring) >= 3:
                    n += 1
                    Z.append(_zona("cu-%s-%d" % (p.get("id"), k), "cuaca", "perhatian", "poligon", "%s, %s" % (p.get("event"), p.get("wilayah")), "BMKG nowcast (peringatan.json)", w.isoformat(),
                                   "peringatan dini berlaku %s sampai %s" % (jam_wib(m), jam_wib(s)), poligon=[tuple(x) for x in ring]))
        baris.append({"sumber": "peringatan.json", "hasil": "diperiksa", "keterangan": "%d poligon berlaku pada jam terbang" % n, "waktu_data": w.isoformat()})
    # siklon
    d, w = _segar(baca, "siklon", "cuaca_siklon.json", wd, "basi_siklon_jam", kini, nilai, baris)
    if d:
        js = nilai("jarak_siklon_km")
        for k in d.get("aktif") or []:
            if k.get("lat") is None or k.get("lon") is None:
                baris.append({"sumber": "cuaca_siklon.json", "hasil": "tidak diperiksa", "keterangan": "posisi siklon %s tidak terbaca" % k.get("nama"), "waktu_data": w.isoformat()})
                continue
            Z.append(_zona("sk-" + _slug(k.get("nama")), "cuaca", "perhatian", "titik", "Siklon %s" % k.get("nama"), "cuaca_siklon.json (JTWC)", w.isoformat(),
                           "siklon aktif dicatat bila rute dalam %s km (sementara)" % js, lat=k["lat"], lon=k["lon"], periksa_km=js))
        baris.append({"sumber": "cuaca_siklon.json", "hasil": "diperiksa", "keterangan": "%d siklon aktif" % len(d.get("aktif") or []), "waktu_data": w.isoformat()})
    # banjir (kecamatan Siaga atau Awas pada tanggal terbang)
    d = baca("banjir")
    tgl = terbang.astimezone(timezone(WIB)).date().isoformat()
    if not d or tgl not in (d.get("hari") or []):
        # ponytail: status.json tanpa jam terbit; kesegaran dinilai dari cakupan tanggal terbang. Pakai basi_banjir_jam bila berkas diberi stempel.
        baris.append({"sumber": "status.json (banjir)", "hasil": "tidak diperiksa", "keterangan": "tidak ada data" if not d else "tanggal %s di luar rentang data %s sampai %s, tidak diperiksa" % (tgl, d["hari"][0], d["hari"][-1]), "waktu_data": None})
    else:
        i = d["hari"].index(tgl)
        kec = {k for k, v in (d.get("kec") or {}).items() if isinstance(v.get("b"), list) and len(v["b"]) > i and v["b"][i] >= SIAGA_BANJIR}
        Z.append(_zona("banjir-siaga", "banjir", "perhatian", "wilayah", "Kecamatan Siaga atau Awas banjir", "status.json banjir (Siaga atau Awas, hari %s)" % tgl, tgl, "titik darat di kecamatan Siaga atau Awas dicatat", kec=kec))
        baris.append({"sumber": "status.json (banjir)", "hasil": "diperiksa", "keterangan": "%d kecamatan Siaga atau Awas pada %s" % (len(kec), tgl), "waktu_data": tgl})
    # longsor
    d, w = _segar(baca, "longsor", "nowcast.json (longsor)", wd, "basi_longsor_jam", kini, nilai, baris)
    if d:
        nama = (baca("longsor_kec") or {}).get("kec")
        if not nama:
            baris.append({"sumber": "kerentanan.json", "hasil": "tidak diperiksa", "keterangan": "daftar kecamatan tidak terbaca", "waktu_data": w.isoformat()})
        else:
            kec = {nama[r[0]] for r in d.get("tinggi") or [] if r[0] < len(nama)}
            Z.append(_zona("longsor-tinggi", "longsor", "perhatian", "wilayah", "Kecamatan berpeluang tinggi longsor", "nowcast.json longsor", w.isoformat(), "titik darat di kecamatan berpeluang tinggi dicatat", kec=kec))
            baris.append({"sumber": "nowcast.json (longsor)", "hasil": "diperiksa", "keterangan": "%d kecamatan berpeluang tinggi" % len(kec), "waktu_data": w.isoformat()})
    for b in baris:
        b.setdefault("jenis", "zona")   # sumber zona resmi; METAR "cuaca" dan zona isian staf "manual" diberi jenis oleh pemanggil
    return Z + list(manual or []), baris


def _wilayah_bawaan():
    import importlib.util
    spec = importlib.util.spec_from_file_location("data_wilayah", str(AKAR / "scripts/data/wilayah.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.Wilayah().cari


def _di_wilayah(z, ident):
    if not ident:
        return False
    if "kec" in z:
        return "|".join(ident) in z["kec"]
    return ident[0] == z["prov"] and _norm_kab(ident[1]) == z["kab"]


def _jalur_aman(z_lin, z_pol, nodes):
    """Tak ada ruas yang memotong lingkaran larangan atau poligon larangan."""
    for i in range(1, len(nodes)):
        a, b = nodes[i - 1], nodes[i]
        if any(_jarak_seg_pusat(z, a, b) < z["r_km"] for z in z_lin):
            return False
        if any(_seg_poligon((a["lat"], a["lon"]), (b["lat"], b["lon"]), z["poligon"]) for z in z_pol):
            return False
    return True


def _belok(a, b, z, z_lin, z_pol, nilai):
    """Titik belokan untuk ruas a-b yang memotong lingkaran z (ALGORITMA 4). Satu titik di jari-jari R x kelonggaran, kiri atau kanan, yang
    tambahan jaraknya terkecil; bila ruas barunya masih memotong, dua titik pada +-45 derajat dari titik terdekat (jari-jari dibagi cos 45
    supaya ruas penghubungnya menyinggung R x kelonggaran, tidak memotong lingkaran). None bila tak ada jalur: pemanggil menulis 'perlu diputuskan orang'."""
    f, g = _proj(z["lat"], z["lon"])
    A, B = f(a["lat"], a["lon"]), f(b["lat"], b["lon"])
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    if L < 1e-9:
        return None
    d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    n = (-d[1], d[0])
    R = z["r_km"] * nilai("kelonggaran_belokan")
    def node(p):
        lat, lon = g(*p)
        return {"lat": lat, "lon": lon, "darat": False}
    kand = []
    for s in (1, -1):
        kand.append([(s * n[0] * R, s * n[1] * R)])
    for s in (1, -1):
        u, r2, c45 = (s * n[0], s * n[1]), R / math.cos(math.pi / 4), math.cos(math.pi / 4)
        kand.append([(r2 * (u[0] * c45 - d[0] * c45), r2 * (u[1] * c45 - d[1] * c45)), (r2 * (u[0] * c45 + d[0] * c45), r2 * (u[1] * c45 + d[1] * c45))])
    for tahap in (kand[:2], kand[2:]):
        ok = []
        for pts in tahap:
            nodes = [a] + [node(p) for p in pts] + [b]
            if _jalur_aman(z_lin, z_pol, nodes):
                ok.append((sum(_hav((nodes[i - 1]["lat"], nodes[i - 1]["lon"]), (nodes[i]["lat"], nodes[i]["lon"])) for i in range(1, len(nodes))), nodes[1:-1]))
        if ok:
            return min(ok, key=lambda x: x[0])[1]
    return None


def periksa_rute(nodes, zona, nilai, cari=None, maks_belokan=6):
    """nodes: [{kode, nama, lat, lon, darat}] berurutan base ... base. -> dict(nodes (dengan BL disisipkan), status, zona (baris hasil), perhatian, belokan, perlu).
    Titik darat di zona larangan: Galat (flight plan tidak dibuat). Zona perhatian tidak pernah mengubah rute."""
    nodes = [dict(n) for n in nodes]
    lar = [z for z in zona if z["tingkat"] == "larangan"]
    z_lin = [z for z in lar if z["bentuk"] == "lingkaran"]
    z_pol = [z for z in lar if z["bentuk"] == "poligon"]
    if any(z["bentuk"] == "wilayah" for z in zona) and cari is None:
        cari = _wilayah_bawaan()
    perlu, perhatian, belok_oleh, _id = [], [], {}, {}
    ident = lambda n: _id.setdefault((n["lat"], n["lon"]), cari(n["lon"], n["lat"]))
    # 1. titik di dalam zona larangan
    for n in nodes:
        for z in lar:
            if z["bentuk"] == "lingkaran":
                dd = _hav((n["lat"], n["lon"]), (z["lat"], z["lon"]))
                dalam, sisa = dd < z["r_km"], z["r_km"] - dd
            elif z["bentuk"] == "poligon":
                dalam, sisa = _titik_di_poligon(n["lat"], n["lon"], z["poligon"]), None
            elif z["bentuk"] == "wilayah" and n.get("darat"):
                dalam, sisa = _di_wilayah(z, ident(n)), None
            else:
                continue
            if not dalam:
                continue
            if n.get("darat"):
                raise Galat("titik %s ada di dalam zona larangan %s (sumber %s, data %s)%s; flight plan tidak dibuat" % (
                    n.get("nama") or n["kode"], z["nama"], z["sumber"], z["waktu_data"], (", %.1f km dari tepi zona" % sisa) if sisa is not None else ""))
            perlu.append("titik %s ada di dalam zona larangan %s" % (n.get("nama") or n["kode"], z["nama"]))
    # 2. belokan lingkaran
    i, nbl = 1, 0
    while i < len(nodes):
        a, b = nodes[i - 1], nodes[i]
        kena = [z for z in z_lin if _jarak_seg_pusat(z, a, b) < z["r_km"]]
        if not kena:
            i += 1
            continue
        z = min(kena, key=lambda q: _jarak_seg_pusat(q, a, b) / q["r_km"])
        wp = _belok(a, b, z, z_lin, z_pol, nilai) if nbl + 2 <= maks_belokan else None
        if wp is None:
            perlu.append("leg %s ke %s memotong zona larangan %s dan belokan tidak ketemu" % (a["kode"], b["kode"], z["nama"]))
            i += 1
            continue
        for p in wp:
            nbl += 1
            p.update(kode="BL%d" % nbl, nama="belokan menghindari %s" % z["nama"], belokan=z["nama"])
            belok_oleh.setdefault(z["id"], []).append(p["kode"])
        nodes[i:i] = wp
        i += len(wp) + 1
    # 3. hasil per zona pada rute akhir
    rows = []
    for z in zona:
        hasil, jarak = "tidak terpotong", None
        if z["bentuk"] == "lingkaran":
            jarak = round(min(_jarak_seg_pusat(z, nodes[k - 1], nodes[k]) for k in range(1, len(nodes))) - z["r_km"], 1)
            if z["tingkat"] == "larangan":
                hasil = ("dibelokkan di %s" % ", ".join(belok_oleh[z["id"]])) if z["id"] in belok_oleh else ("terpotong, perlu diputuskan orang" if jarak < 0 else "tidak terpotong")
                if jarak < 0 and z["id"] not in belok_oleh and not any(z["nama"] in p for p in perlu):
                    perlu.append("rute memotong zona larangan %s" % z["nama"])
            elif jarak < 0:
                hasil = "perhatian: rute memotong zona"
        elif z["bentuk"] == "poligon":
            kena = any(_seg_poligon((nodes[k - 1]["lat"], nodes[k - 1]["lon"]), (nodes[k]["lat"], nodes[k]["lon"]), z["poligon"]) for k in range(1, len(nodes)))
            if kena and z["tingkat"] == "larangan":
                hasil = "terpotong, perlu diputuskan orang"
                if not any(z["nama"] in p for p in perlu):
                    perlu.append("rute memotong zona larangan %s (%s); belokan poligon belum dibuat" % (z["nama"], z["sumber"]))
            elif kena:
                hasil = "perhatian: rute melewati area peringatan"
        elif z["bentuk"] in ("tanpa_bentuk", "titik"):
            jarak = round(_jarak_rute_titik(nodes, z["lat"], z["lon"]), 1)
            if jarak <= z["periksa_km"]:
                if z["bentuk"] == "tanpa_bentuk":
                    hasil = "rute lewat %.0f km dari pusat gunung tanpa radius rekomendasi, perlu diputuskan orang" % jarak
                    perlu.append("rute %.0f km dari %s, radius tidak ada di data" % (jarak, z["nama"]))
                else:
                    hasil = "perhatian: rute lewat %.0f km" % jarak
            else:
                hasil = "tidak terkena (%.0f km)" % jarak
        elif z["bentuk"] == "wilayah":
            kena = [n for n in nodes if n.get("darat") and _di_wilayah(z, ident(n))]
            hasil = "tidak ada titik darat di wilayah ini" if not kena else ("perhatian: " + ", ".join(n.get("nama") or n["kode"] for n in kena))
        if hasil.startswith("perhatian"):
            perhatian.append("%s: %s (%s, data %s)" % (z["nama"], hasil[len("perhatian: "):], z["sumber"], z["waktu_data"]))
        rows.append({k: z[k] for k in ("id", "bencana", "tingkat", "bentuk", "nama", "sumber", "waktu_data", "alasan")} | {"hasil": hasil, "jarak_km": jarak}
                    | ({"lat": z["lat"], "lon": z["lon"], "r_km": z["r_km"]} if z["bentuk"] == "lingkaran" else {}))
    status = STATUS_ORANG if perlu else (STATUS_BELOK if belok_oleh else STATUS_TIDAK)
    return {"nodes": nodes, "status": status, "zona": rows, "perhatian": perhatian, "belokan": [{"kode": n["kode"], "lat": round(n["lat"], 4), "lon": round(n["lon"], 4), "menghindari": n["belokan"]} for n in nodes if n.get("belokan")], "perlu": perlu}


# kelayakan terbang (ALGORITMA 7): satu rumus dengan kelayakan(b) di public/operasi_peta.js; kasus uji bersama di tests/agen/fixtures/misi_kelayakan.json
KT_KMJ = 1.852


def kelayakan(lat, lon, stasiun, kini, nilai):
    """-> {kelas: layak|terbatas|tidak|tidak ada data, ket, ...}. stasiun = baris `stasiun` dari cuaca_metar.json (jarak_pandang_m, angin_kmj, embusan_kmj, cuaca[], waktu)."""
    dek = [s for s in stasiun or [] if s.get("lat") is not None and _hav((lat, lon), (s["lat"], s["lon"])) <= nilai("kelayakan_stasiun_km")]
    dek = [s for s in dek if waktu(s.get("waktu"))]
    if not dek:
        return {"kelas": "tidak ada data", "ket": "tidak ada stasiun METAR dalam %.0f km" % nilai("kelayakan_stasiun_km")}
    s = max(dek, key=lambda x: waktu(x["waktu"]))
    w = waktu(s["waktu"])
    if not ((kini - w).total_seconds() / 3600 <= nilai("basi_metar_jam")):
        return {"kelas": "tidak ada data", "ket": "METAR %s basi: laporan terakhir %s" % (s.get("icao"), jam_wib(w)), "waktu_data": w.isoformat()}
    v = s.get("jarak_pandang_m")
    if v is None:
        return {"kelas": "tidak ada data", "ket": "METAR %s tanpa jarak pandang" % s.get("icao"), "waktu_data": w.isoformat()}
    angin = [x for x in (s.get("angin_kmj"), s.get("embusan_kmj")) if x is not None]
    kt = round(max(angin) / KT_KMJ, 2) if angin else None
    wx = " ".join(s.get("cuaca") or [])
    ts, asap = "TS" in wx, bool(re.search(r"FU|HZ", wx))
    kelas = "tidak" if (v < nilai("kelayakan_vis_tidak_layak_m") or ts or (kt is not None and kt > nilai("kelayakan_angin_tidak_layak_kt"))) else \
            "terbatas" if (v < nilai("kelayakan_vis_terbatas_m") or asap or (kt is not None and kt > nilai("kelayakan_angin_terbatas_kt"))) else "layak"
    ket = "%s: jarak pandang %s km%s%s%s (%s)" % (s.get("icao"), str(round(v / 1000, 1)).replace(".", ","), (", angin %s kt" % round(kt)) if kt is not None else "", ", asap" if asap else "", ", badai petir" if ts else "", jam_wib(w))
    return {"kelas": kelas, "ket": ket + ", perkiraan", "stasiun": s.get("icao"), "waktu_data": w.isoformat()}


# pola pencarian (ALGORITMA 8)
def _tujuan(lat, lon, brg, km):
    d, b, p1, l1 = km / 6371.0088, math.radians(brg), math.radians(lat), math.radians(lon)
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return math.degrees(p2), (math.degrees(l2) + 540) % 360 - 180


def pola_kotak_melebar(lat, lon, arah, s_km, ruas):
    """Ruas 1 dan 2 sepanjang s, 3 dan 4 sepanjang 2s, dst; belok 90 derajat kanan tiap ruas. -> titik ujung tiap ruas [(lat, lon)]."""
    if not (s_km and s_km > 0) or not (1 <= ruas <= 40):
        raise Galat("pola kotak: jarak lintasan s wajib diketik (km, lebih dari 0) dan ruas 1 sampai 40")
    out, brg = [], float(arah)
    for k in range(ruas):
        lat, lon = _tujuan(lat, lon, brg, s_km * (k // 2 + 1))
        out.append((lat, lon))
        brg = (brg + 90) % 360
    return out


def pola_sejajar(lat, lon, arah, p_km, l_km, s_km):
    """Lintasan sejajar: lintasan sepanjang p searah `arah`, pindah s ke kanan, balik, sampai lebar l tertutup. -> titik sudut [(lat, lon)]."""
    if not (s_km and s_km > 0 and p_km and p_km > 0 and l_km is not None and l_km >= 0):
        raise Galat("pola sejajar: p, l, dan jarak lintasan s wajib diketik (km)")
    n = int(l_km // s_km) + 1
    if n > 40:
        raise Galat("pola sejajar: lebih dari 40 lintasan")
    out, la, lo, brg = [], lat, lon, float(arah)
    for k in range(n):
        la, lo = _tujuan(la, lo, brg, p_km)
        out.append((la, lo))
        if k < n - 1:
            la, lo = _tujuan(la, lo, (float(arah) + 90) % 360, s_km)
            out.append((la, lo))
            brg = (brg + 180) % 360
    return out


def kelayakan_kasus(berkas):
    """Kelas hasil Python untuk tiap kasus di berkas kasus bersama (dipanggil gerbang JS lawan Python)."""
    kb = json.loads(Path(berkas).read_text(encoding="utf-8"))
    bd = {b["id"]: b["nilai"] for b in json.loads((Path(__file__).parent / "batas_terbang.json").read_text(encoding="utf-8"))["baris"]}
    kini = waktu(kb["kini"])
    out = []
    for c in kb["kasus"]:
        st = [{"icao": m["icao"], "lat": m["lat"], "lon": m["lon"], "waktu": m["waktu"], "angin_kmj": m["kt"] * KT_KMJ, "embusan_kmj": None, "jarak_pandang_m": m["vis_m"], "cuaca": m["wx"].split()} for m in c["stasiun"]]
        out.append(kelayakan(kb["base"]["lat"], kb["base"]["lon"], st, kini, bd.__getitem__)["kelas"])
    return out


def uji_zona():
    """MU-05, MU-07, MU-08: tanpa jaringan; data sumber dari fixture dalam kode dan tests/agen/fixtures/."""
    fx = AKAR / "tests/agen/fixtures"
    bd = {b["id"]: b["nilai"] for b in json.loads((Path(__file__).parent / "batas_terbang.json").read_text(encoding="utf-8"))["baris"]}
    N = lambda i: bd[i]
    kini = datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc)
    D = lambda **k: (lambda kunci: k.get(kunci))
    nd = lambda kode, lat, lon, darat=True: {"kode": kode, "nama": kode, "lat": lat, "lon": lon, "darat": darat}
    semeru = json.loads((fx / "misi_semeru.json").read_text(encoding="utf-8"))
    pusat = (-8.108, 112.92)

    def tolak(f, *a, **k):
        try:
            f(*a, **k)
        except Galat as e:
            return str(e)
        raise AssertionError("seharusnya ditolak")

    # ALGORITMA 9.2: rute lewat tengah lingkaran Semeru (8 km + penyangga 5 km = 13 km) dibelokkan, tidak ada ruas atau titik belokan di dalamnya
    Z, baris = bentuk_zona(D(gunungapi=semeru["gunungapi_status"]), kini, N)
    assert [z["r_km"] for z in Z] == [13.0] and Z[0]["tingkat"] == "larangan" and baris[0]["hasil"] == "diperiksa"
    rute = [nd("A", -8.108, 112.2), nd("T1", -8.108, 113.6), nd("A2", -8.108, 112.2)]
    h = periksa_rute(rute, Z, N)
    assert h["status"] == STATUS_BELOK and h["belokan"] and h["zona"][0]["hasil"].startswith("dibelokkan")
    ns = h["nodes"]
    for k in range(1, len(ns)):
        assert _jarak_seg_pusat(Z[0], ns[k - 1], ns[k]) >= 13 - 1e-6, k
    assert all(_hav((n["lat"], n["lon"]), pusat) >= 13 for n in ns if n.get("belokan"))
    assert [n["kode"] for n in ns if not n.get("belokan")] == ["A", "T1", "A2"] and h["zona"][0]["jarak_km"] >= 0
    # mode gagal: tanpa fungsi belokan rute tetap memotong dan statusnya perlu diputuskan orang, bukan 'tidak memotong'
    asli = globals()["_belok"]
    globals()["_belok"] = lambda *a, **k: None
    try:
        g = periksa_rute(rute, Z, N)
    finally:
        globals()["_belok"] = asli
    assert g["status"] == STATUS_ORANG and g["perlu"]
    # titik darat di dalam zona: ditolak, pesan menyebut zona, sumber, dan jarak ke tepi
    m = tolak(periksa_rute, [nd("A", -8.1, 112.93), nd("T1", -8.0, 113.6)], Z, N)
    assert "Semeru" in m and "PVMBG" in m and "km dari tepi" in m
    # titik di udara (orbit) di dalam zona larangan: perlu diputuskan orang, tidak ditolak
    assert periksa_rute([nd("A", -8.5, 112.2), nd("O", -8.1, 112.93, False), nd("A2", -8.5, 112.2)], Z, N)["status"] == STATUS_ORANG
    # rute jauh dari gunung: tidak memotong, jarak tercatat
    j = periksa_rute([nd("A", -6.0, 106.0), nd("T1", -6.0, 107.0)], Z, N)
    assert j["status"] == STATUS_TIDAK and j["zona"][0]["jarak_km"] > 100
    # ALGORITMA 9.3: data basi dan data hilang tidak pernah lolos diam-diam
    Zb, bb = bentuk_zona(D(gunungapi=semeru["gunungapi_status"]), kini + timedelta(hours=60), N)
    assert Zb == [] and any(x["hasil"] == "tidak diperiksa" and "basi sejak" in x["keterangan"] and x["sumber"] == "gunungapi_status.json" for x in bb)
    Zk, bk = bentuk_zona(D(), kini, N)
    assert Zk == [] and all(x["hasil"] == "tidak diperiksa" and x["keterangan"] for x in bk) and any(x["keterangan"] == "tidak ada data" for x in bk)
    # gunung Level II ke atas tanpa radius: perlu diputuskan orang bila rute dalam 30 km; Level I hanya perhatian (Q5)
    hantu = {"dibuat": "2026-11-19T10:00:00+07:00", "gunung": [{"nama": "Hantu", "level": 3, "lat": -1.0, "lon": 100.0, "radius_km": None},
                                                          {"nama": "Tenang", "level": 1, "lat": -3.0, "lon": 100.0, "radius_km": None}]}
    Zh, _ = bentuk_zona(D(gunungapi=hantu), kini, N)
    dekat = periksa_rute([nd("A", -1.0, 99.8), nd("T1", -1.0, 99.85)], Zh, N)
    assert dekat["status"] == STATUS_ORANG and "radius tidak ada" in dekat["perlu"][0]
    jauh = periksa_rute([nd("A", -1.0, 99.0), nd("T1", -1.0, 99.1)], Zh, N)
    assert jauh["status"] == STATUS_TIDAK
    tenang = periksa_rute([nd("A", -3.0, 99.95), nd("T1", -3.0, 99.9)], Zh, N)
    assert tenang["status"] == STATUS_TIDAK and len(tenang["nodes"]) == 2 and any("Tenang" in x for x in tenang["perhatian"])
    # jejak abu (model): hanya jejak di atas ambang; leg yang memotong poligon tidak dibelokkan
    abu = {"dibuat": "2026-11-19T20:00:00+07:00", "gunung": [{"id": "x", "nama": "X", "jejak": [
        {"jam": 6, "poligon": [[100, -1], [101, -1], [101, 0], [100, 0]], "di_bawah_ambang": False},
        {"jam": 12, "poligon": [[102, -1], [103, -1], [103, 0]], "di_bawah_ambang": True}, {"jam": 24, "poligon": []}]}]}
    Za, ba = bentuk_zona(D(abu=abu), kini, N)
    assert len(Za) == 1 and "model, bukan pengamatan" in Za[0]["sumber"] and "model, bukan pengamatan" in Za[0]["alasan"]
    pa = periksa_rute([nd("A", -0.5, 99.0), nd("T1", -0.5, 102.0)], Za, N)
    assert pa["status"] == STATUS_ORANG and len(pa["nodes"]) == 2 and pa["zona"][0]["hasil"].startswith("terpotong")
    # zona manual (Q14): sektor tenggara; alasan dan sumber wajib
    sek = semeru["sektor_tenggara"]
    pol = [(pusat[1], pusat[0])] + [tuple(reversed(_tujuan(pusat[0], pusat[1], br, sek["jarak_km"]))) for br in (sek["arah_dari"], sek["arah_ke"])]
    Zm = zona_manual([{"nama": sek["nama"], "alasan": sek["alasan"], "sumber": sek["sumber"], "poligon": [list(p) for p in pol], "bencana": "gunung api"}])
    pm = periksa_rute([nd("A", -8.4, 112.7), nd("T1", -8.0, 113.4)], Zm, N)
    assert pm["status"] == STATUS_ORANG and pm["zona"][0]["sumber"] == sek["sumber"] and pm["zona"][0]["waktu_data"] == "isian staf"
    for cacat in ({"nama": "x", "alasan": "", "sumber": "s", "lat": 1, "lon": 100, "radius_km": 2}, {"nama": "x", "alasan": "a", "sumber": " ", "lat": 1, "lon": 100, "radius_km": 2},
                  {"nama": "x", "alasan": "a", "sumber": "s", "lat": 1, "lon": 100, "radius_km": -1}, {"nama": "x", "alasan": "a", "sumber": "s", "poligon": [[1, 2], [3, 4]]},
                  {"nama": "x", "alasan": "a", "sumber": "s", "lat": 1, "lon": 100, "radius_km": 2, "tingkat": "aman"}):
        tolak(zona_manual, [cacat])
    # tsunami: titik darat di kabupaten berperingatan ditolak, lintasan di atasnya boleh (Q8); peringatan yang berakhir diabaikan
    ts = {"dibuat": "2026-11-19T22:00:00Z", "kejadian": {"k1": {"buletin": [{"berakhir": False}]}, "k0": {"buletin": [{"berakhir": True}]}}}
    tk = {"kejadian": {"k1": {"kab": {"5310": {"nama": "Kab. Manggarai", "tingkat_tertinggi": "SIAGA"}}}}}
    Zt, bt = bentuk_zona(D(tsunami=ts, tsunami_kab=tk), kini, N)
    assert len(Zt) == 1 and Zt[0]["bentuk"] == "wilayah"
    cari = lambda lon, lat: ("53", "Manggarai", "Ruteng")
    assert "Manggarai" in tolak(periksa_rute, [nd("A", -8.6, 120.4), nd("T1", -8.6, 120.5)], Zt, N, cari)
    ok = periksa_rute([nd("A", -8.6, 120.4, False), nd("T1", -8.6, 120.5, False)], Zt, N, cari)
    assert ok["status"] == STATUS_TIDAK and ok["zona"][0]["hasil"] == "tidak ada titik darat di wilayah ini"
    Zx, bx = bentuk_zona(D(tsunami=ts, tsunami_kab={}), kini, N)
    assert Zx == [] and any("belum dipetakan" in x["keterangan"] for x in bx)
    # banjir dan longsor: titik darat di kecamatan Siaga atau berpeluang tinggi dicatat sebagai perhatian, rute tidak berubah
    bj = {"hari": ["2026-11-20", "2026-11-21"], "kec": {"53|Manggarai|Ruteng": {"b": [2, 0]}, "53|Lain|Kec": {"b": [1, 1]}}}
    ls = {"dibuat": "2026-11-19T10:00:00+07:00", "tinggi": [[0, 0.8, 2]]}
    Zw, bw = bentuk_zona(D(banjir=bj, longsor=ls, longsor_kec={"kec": ["53|Manggarai|Ruteng"]}), kini, N)
    assert [z["id"] for z in Zw] == ["banjir-siaga", "longsor-tinggi"]
    pw = periksa_rute([nd("A", -8.6, 120.4), nd("T1", -8.6, 120.5)], Zw, N, cari)
    assert pw["status"] == STATUS_TIDAK and len(pw["perhatian"]) == 2 and len(pw["nodes"]) == 2
    _, b25 = bentuk_zona(D(banjir=bj), kini + timedelta(days=5), N)
    assert any("di luar rentang" in x["keterangan"] for x in b25)
    # peringatan cuaca BMKG: hanya yang berlaku pada jam terbang
    pr = {"dibuat": "2026-11-19T20:00:00+07:00", "nowcast": [{"id": "n1", "event": "Hujan Lebat", "wilayah": "X", "mulai": "2026-11-20T06:00:00+07:00", "selesai": "2026-11-20T10:00:00+07:00",
                                                         "polygon": [[[100, -1], [101, -1], [101, 0], [100, 0]]]}]}
    assert len(bentuk_zona(D(peringatan=pr), kini, N, terbang=datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc))[0]) == 1   # 07.00 WIB
    assert bentuk_zona(D(peringatan=pr), kini, N, terbang=datetime(2026, 11, 20, 8, 0, tzinfo=timezone.utc))[0] == []
    # siklon aktif dicatat dalam 300 km; tanpa posisi menjadi baris 'tidak diperiksa'
    sk = {"dibuat": "2026-11-19T20:00:00+07:00", "aktif": [{"nama": "Tes", "lat": 0.0, "lon": 100.0}, {"nama": "Tanpa posisi"}]}
    Zs, bs = bentuk_zona(D(siklon=sk), kini, N)
    assert len(Zs) == 1 and any("posisi siklon Tanpa posisi tidak terbaca" in x["keterangan"] for x in bs)
    assert any("Siklon Tes" in x for x in periksa_rute([nd("A", 1.0, 100.0), nd("T1", 1.5, 100.0)], Zs, N)["perhatian"])
    # MU-07: kelayakan terbang, kasus bersama dengan JS (tests/agen/gerbang-misi-udara.test.mjs menjalankan JS atas berkas yang sama)
    kb = json.loads((fx / "misi_kelayakan.json").read_text(encoding="utf-8"))
    assert kelayakan_kasus(fx / "misi_kelayakan.json") == [c["harapan"] for c in kb["kasus"]]
    assert kelayakan(0, 0, None, kini, N)["kelas"] == "tidak ada data" and "perkiraan" in kelayakan(-6.0, 106.0, [{"icao": "A", "lat": -6.1, "lon": 106.0, "waktu": "2026-11-19T23:30:00Z", "angin_kmj": 5, "embusan_kmj": None, "jarak_pandang_m": 9000, "cuaca": []}], kini, N)["ket"]
    # MU-08: pola pencarian cocok hitungan tangan
    k4 = pola_kotak_melebar(0.0, 100.0, 90, 2.0, 4)   # timur 2, selatan 2, barat 4, utara 4 -> (-2 timur, +2 utara)
    assert abs(_hav((0.0, 100.0), k4[3]) - math.hypot(2, 2)) < 0.05 and k4[3][0] > 0 and k4[3][1] < 100.0 and len(k4) == 4
    pj = pola_sejajar(0.0, 100.0, 90, 10.0, 6.0, 2.0)    # 4 lintasan: 4 x 10 + 3 x 2 = 46 km
    tur = [(0.0, 100.0)] + pj
    assert len(pj) == 7 and abs(sum(_hav(tur[i], tur[i + 1]) for i in range(len(tur) - 1)) - 46.0) < 0.3
    for f, a in ((pola_kotak_melebar, (0, 100, 90, None, 4)), (pola_kotak_melebar, (0, 100, 90, 0, 4)), (pola_sejajar, (0, 100, 90, 10, 6, None)), (pola_sejajar, (0, 100, 90, 10, 6, 0))):
        tolak(f, *a)
    # tidak ada kata 'aman' di keluaran zona
    teks = json.dumps([h, g, dekat, tenang, pa, pm, ok, pw], ensure_ascii=False, default=str)
    assert not re.search(r"\baman\b", teks, re.I)


def uji():
    # fixture dalam berkas: tanpa jaringan
    def palsu(bencana, lat, lon):
        if bencana == "tsunami":
            return {"value": "NoData"}
        return {"value": "0.85"}
    r = catatan_titik(-7.54, 110.44, "Merapi", ambil=palsu, hari="2026-11-24")
    g = {b["bencana"]: b for b in r}
    assert g["gunung api"]["nilai"] == 0.85 and g["gunung api"]["kelas"] is None and KELAS_KET in g["gunung api"]["catatan"]
    assert g["tsunami"]["nilai"] is None and g["tsunami"]["nilai"] != 0 and "bukan berarti nol" in g["tsunami"]["catatan"]
    assert all(sah_baris(b) and b["tingkat"] == "perhatian" for b in r)

    def mati(*a):
        raise TimeoutError("x")
    r = catatan_titik(0, 100, ambil=mati, hari="2026-11-24")
    assert len(r) == 2 and all(GAGAL in b["catatan"] and b["nilai"] is None for b in r) and all(sah_baris(b) for b in r)

    # tembolok: panggilan kedua tanpa jaringan; kegagalan tidak ditembolok
    tb, n = {}, []
    def hitung(*a):
        n.append(1); return {"value": "0.3"}
    catatan_titik(1, 2, ambil=hitung, hari="2026-11-24", tembolok=tb)
    catatan_titik(1, 2, ambil=hitung, hari="2026-11-24", tembolok=tb)
    assert len(n) == 2  # dua bencana, satu putaran
    tb2 = {}
    catatan_titik(1, 2, ambil=mati, hari="2026-11-24", tembolok=tb2)
    assert not tb2

    # baris tanpa sumber, tanpa tanggal, atau bertingkat larangan ditolak
    ok = dict(g["gunung api"])
    assert sah_baris(ok)
    for k, v in (("sumber", ""), ("tanggal_ambil", ""), ("tingkat", "larangan")):
        assert not sah_baris({**ok, k: v}), k

    # hasil tidak mengubah rute: masukan titik tak berubah, keluaran hanya catatan perhatian
    titik = [("A", -7.54, 110.44), ("B", 1.0, 100.0)]
    salinan = list(titik)
    out = catatan_rute(titik, ambil=palsu, hari="2026-11-24", tembolok={})
    assert titik == salinan and len(out) == 4 and {b["tingkat"] for b in out} == {"perhatian"}
    assert not any("aman" in b["catatan"].lower() for b in out)
    uji_zona()
    print("zona_terbang uji: hijau")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["uji"]:
        uji()
    elif a[:1] == ["kelayakan-kasus"] and len(a) == 2:
        print(json.dumps(kelayakan_kasus(a[1])))
    elif a[:1] == ["cek"] and len(a) == 3:
        for b in catatan_titik(float(a[1]), float(a[2])):
            print(json.dumps(b, ensure_ascii=False))
    else:
        sys.exit(__doc__)
