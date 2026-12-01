"""RRX-1 Jam pascabencana per kab: sisa 90 hari R3P sejak tanggap darurat (DESAIN-TEKNIS sec 5.8; ALGORITMA sec 10.28; tiket RU-040).

Langkah jalan.py (harian). Masukan: public/data/status_darurat.json sk[] (kab_kode, jenis, status, mulai, berakhir, nomor),
public/data/dibi_kejadian.json (365 hari), meja rehab di D1 (SATU kueri `wrangler d1 execute`, hanya centang tgl_r3p dan kejadian_ref).
  - hanya SK "Tanggap Darurat" memulai jam; SK s2 digabung ke s1 bila kab dan jenis sama dan mulai_s2 - berakhir_s1 <= 14 hari (berakhir kosong = hari ini)
  - sisa = 90 - (hari ini - hari-0); kelas: selesai (tgl_r3p tercatat di meja untuk salah satu nomor SK), hijau sisa > 30, kuning 1 sampai 30, merah sisa <= 0
  - dampak = DIBI kab itu pada rentang [hari-0, berakhir terakhir], jenis sama (RB, RS, RR, jembatan); di luar jendela DIBI = "belum ada data", bukan 0
  - layak bila RB + RS >= 100 atau jembatan >= 1; beban (juta) = RB x 60 + RS x 30 + RR x 15; urut: merah, kuning, hijau, selesai, lalu beban menurun
  - semua kejadian jadi baris; rentang yang keluar dari jendela DIBI (mulai sebelum dari, atau berakhir sesudah sampai) berdampak None, berlabel "dampak di luar jendela DIBI"
Gagal membaca D1 = galat jelas, keluaran kemarin tetap di R2.

  python3 -I scripts/bnpb/unit/rrx1.py --cek
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I tidak menaruh folder skrip
import aturan as jam  # noqa: E402
import rapor  # noqa: E402
import wil1  # noqa: E402

AKAR = rapor.AKAR
D = os.path.join(AKAR, "public", "data")
URUT = {"merah": 0, "kuning": 1, "hijau": 2, "selesai": 3}
NAMA_KELAS = {"merah": "Merah, lewat 90 hari", "kuning": "Kuning, sisa 1 sampai 30 hari", "hijau": "Hijau, sisa lebih dari 30 hari", "selesai": "Selesai, R3P tercatat"}
SQL = "SELECT prov, kab, data, status FROM meja_catatan WHERE meja = 'rehab' AND dummy = 0"
SAH_TGL = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _tgl(s):
    return date.fromisoformat(s)


def gabung(sk, hari_ini):
    """SK tanggap darurat -> kejadian (kab, jenis) dengan hari0, berakhir terakhir, nomor SK sumber."""
    gb = jam.nilai("sk_gabung_hari")
    per = {}
    for x in sk:
        if x.get("status") != "Tanggap Darurat" or not x.get("kab_kode") or not SAH_TGL.match(str(x.get("mulai") or "")):
            continue
        try:
            mulai = _tgl(x["mulai"])
            akhir = _tgl(x["berakhir"]) if SAH_TGL.match(str(x.get("berakhir") or "")) else hari_ini
        except ValueError:
            continue
        if akhir < mulai:
            continue   # tanggal janggal: tidak dipakai, tidak diperbaiki
        per.setdefault((x["kab_kode"], wil1.jenis_sk(x.get("jenis"))), []).append((mulai, akhir, str(x.get("nomor") or ""), x))
    out = []
    for (kab, jenis), daftar in per.items():
        daftar.sort(key=lambda t: (t[0], t[1], t[2]))
        cur = None
        for mulai, akhir, nomor, x in daftar:
            if cur and (mulai - cur["akhir"]).days <= gb:
                cur["akhir"] = max(cur["akhir"], akhir)
                cur["sk"].append(nomor)
            else:
                cur = {"kab": kab, "jenis": jenis, "nama_kab": x.get("kab") or kab, "prov": x.get("prov_kode"), "hari0": mulai, "akhir": akhir, "sk": [nomor]}
                out.append(cur)
    return out


def kelas(sisa, selesai):
    return "selesai" if selesai else "merah" if sisa <= 0 else "kuning" if sisa <= 30 else "hijau"


def dampak(dibi, kab, jenis, dari, sampai):
    """RB, RS, RR, jembatan dari baris DIBI resmi; None bila rentang keluar dari jendela DIBI di salah satu ujung (parsial = tidak lengkap, bukan 0)."""
    if dari < _tgl(dibi["dari"]) or sampai > _tgl(dibi["sampai"]):
        return None
    t = {"rb": 0, "rs": 0, "rr": 0, "jembatan": 0}
    for r in dibi["kejadian"]:
        if r.get("kab_kode") != kab or r.get("bencana", 1) == 0 or wil1.jenis_sk(r.get("jenis")) != jenis or not dari.isoformat() <= r.get("tanggal", "") <= sampai.isoformat():
            continue
        t["rb"] += r.get("rr_berat", 0); t["rs"] += r.get("rr_sedang", 0); t["rr"] += r.get("rr_ringan", 0); t["jembatan"] += r.get("jembatan", 0)
    return t


def bangun(sk, dibi, r3p_ref, hari_ini):
    batas, layak_rumah, tarif = jam.nilai("r3p"), jam.nilai("r3p_layak_rumah"), jam.nilai("tarif_stimulan_juta")
    rows = []
    for e in gabung(sk, hari_ini):
        sisa = batas - (hari_ini - e["hari0"]).days
        dm = dampak(dibi, e["kab"], e["jenis"], e["hari0"], e["akhir"])
        beban = layak = None
        if dm:
            beban = dm["rb"] * tarif["RB"] + dm["rs"] * tarif["RS"] + dm["rr"] * tarif["RR"]
            layak = dm["rb"] + dm["rs"] >= layak_rumah or dm["jembatan"] >= 1
        rows.append({**e, "sisa": sisa, "kelas": kelas(sisa, bool(r3p_ref & set(e["sk"]))), "dampak": dm, "beban": beban, "layak": layak})
    rows.sort(key=lambda r: (URUT[r["kelas"]], -(r["beban"] or 0), r["kab"], r["jenis"]))
    n = lambda k: sum(r["kelas"] == k for r in rows)
    jn = lambda r, k: None if r["dampak"] is None else r["dampak"][k]
    tabel = [{"kab": r["nama_kab"], "jenis": wil1.label_jenis(r["jenis"]), "hari0": r["hari0"].isoformat(), "sisa": r["sisa"], "kelas": NAMA_KELAS[r["kelas"]],
              "rb": jn(r, "rb"), "rs": jn(r, "rs"), "rr": jn(r, "rr"), "jembatan": jn(r, "jembatan"), "beban": r["beban"],
              "layak": "belum ada data" if r["layak"] is None else "ya" if r["layak"] else "tidak",
              "ket": "dampak di luar jendela DIBI" if r["dampak"] is None else "dampak dari DIBI", "sk": "; ".join(x for x in r["sk"] if x) or "nomor SK tidak tercatat"} for r in rows]
    ka = [{"k": "kejadian", "label": "Kejadian tanggap darurat tercatat", "nilai": len(rows)},
          {"k": "merah", "label": "Lewat 90 hari tanpa R3P tercatat", "nilai": n("merah")},
          {"k": "kuning", "label": "Sisa 1 sampai 30 hari", "nilai": n("kuning")},
          {"k": "selesai", "label": "R3P tercatat", "nilai": n("selesai")}]
    kolom = [{"k": "kab", "label": "Kab/kota"}, {"k": "jenis", "label": "Jenis"}, {"k": "hari0", "label": "Hari-0", "title": "mulai SK tanggap darurat pertama"},
             {"k": "sisa", "label": "Sisa hari", "angka": True, "title": "90 dikurangi hari berjalan; negatif = lewat"}, {"k": "kelas", "label": "Kelas"},
             {"k": "rb", "label": "Rusak berat", "angka": True, "title": "DIBI kab itu pada rentang SK; kosong = di luar jendela DIBI"},
             {"k": "rs", "label": "Rusak sedang", "angka": True}, {"k": "rr", "label": "Rusak ringan", "angka": True}, {"k": "jembatan", "label": "Jembatan", "angka": True},
             {"k": "beban", "label": "Beban stimulan kasar (juta Rp)", "angka": True, "title": "RB x 60 + RS x 30 + RR x 15"},
             {"k": "layak", "label": "Layak didampingi", "title": f"RB + RS minimal {layak_rumah} rumah atau minimal 1 jembatan"},
             {"k": "ket", "label": "Keterangan dampak", "title": "kosong bukan nol: rentang yang keluar dari jendela DIBI tidak dihitung"},
             {"k": "sk", "label": "Nomor SK sumber", "title": "semua SK tanggap darurat yang digabung"}]
    k1 = rapor.kartu(
        id="rrx1-jam", sistem="RRX-1", pil="Jam pascabencana", ikon="kalender", judul="Jam 90 hari R3P per kab/kota", angka=ka, kolom=kolom, baris=tabel,
        rumus="sisa = 90 - (hari ini - hari-0); hari-0 = mulai SK tanggap darurat pertama; SK sejenis berjarak paling lama 14 hari digabung; beban = RB x 60 + RS x 30 + RR x 15",
        sumber=["status_darurat", "dibi_kejadian", "meja_rehab"], label=["resmi", "hitungan_kita"], aturan=["r3p", "sk_gabung_hari", "r3p_layak_rumah", "tarif_stimulan_juta"],
        asumsi=["Asumsi: tarif stimulan menurut rilis 2023-2024"], tautan=[["/bnpb/meja", "Catat R3P di meja rehab"]], unduh="jam_pascabencana.csv")
    sumber = [{"nama": "Status keadaan darurat bencana (BNPB)", "url": "repo:public/data/status_darurat.json", "diambil": hari_ini.isoformat(), "lisensi": "data publik BNPB"},
              {"nama": "DIBI BNPB (dibi.bnpb.go.id)", "url": "repo:public/data/dibi_kejadian.json", "diambil": dibi["sampai"], "lisensi": "data publik DIBI"}]
    b = rapor.berkas([k1], sumber)
    b["data"] = {"hari": hari_ini.isoformat(), "kejadian": len(rows), "di_luar_jendela_dibi": sum(r["dampak"] is None for r in rows), "dibi_dari": dibi["dari"], "dibi_sampai": dibi["sampai"]}
    return b


def baca_meja(jalankan):
    """Nomor SK (kejadian_ref) yang catatan meja rehab-nya punya tgl_r3p sah. Gagal membaca = RuntimeError."""
    d = json.loads(jalankan(SQL))
    if not isinstance(d, list) or not d or d[0].get("success") is not True:
        raise RuntimeError("balasan wrangler d1 tak dikenal")
    out = set()
    for r in d[0].get("results") or []:
        try:
            isi = json.loads(r["data"])
        except (ValueError, TypeError, KeyError):
            continue
        if isinstance(isi, dict) and SAH_TGL.match(str(isi.get("tgl_r3p") or "")) and isi.get("kejadian_ref"):
            out.add(str(isi["kejadian_ref"]))
    return out


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jalan(sekarang=None, jalankan=None):
    import terima
    hari = wil1.hari_wib(sekarang or datetime.now(timezone.utc))
    ref = baca_meja(jalankan or terima._wrangler)
    return {"jam_pascabencana": bangun(_json(os.path.join(D, "status_darurat.json"))["sk"], _json(os.path.join(D, "dibi_kejadian.json")), ref, hari)}


def cek():
    H = date(2026, 11, 26)
    sk = lambda n, kab, mulai, akhir, st="Tanggap Darurat", jn="Banjir": {"nomor": n, "kab_kode": kab, "kab": "Kab " + kab, "prov_kode": kab[:2], "jenis": jn, "status": st, "mulai": mulai, "berakhir": akhir}
    g = lambda *s: gabung(list(s), H)
    # X1 jeda 6 hari digabung; X2 jeda 15 hari dipisah
    x1 = g(sk("A", "11.01", "2026-08-01", "2026-08-14"), sk("B", "11.01", "2026-08-20", "2026-09-02"))
    assert len(x1) == 1 and x1[0]["hari0"] == date(2026, 8, 1) and x1[0]["sk"] == ["A", "B"] and (H - x1[0]["hari0"]).days == 117
    assert len(g(sk("A", "11.01", "2026-08-01", "2026-08-14"), sk("B", "11.01", "2026-08-29", "2026-09-02"))) == 2
    assert len(g(sk("A", "11.01", "2026-08-01", "2026-08-14"), sk("B", "11.01", "2026-08-20", "2026-09-02", jn="Longsor"))) == 2, "lintas jenis tidak digabung"
    # X7 siaga saja tidak memulai jam
    assert g(sk("S", "11.01", "2026-08-01", "2026-08-14", st="Siaga Darurat")) == []
    # X3, X4, X5 (sisa dari hari ini 2026-11-26): hari-0 2026-10-22 berjalan 35? pakai tanggal tetap
    h = lambda mulai: kelas(90 - (H - _tgl(mulai)).days, False)
    assert (H - _tgl("2026-10-22")).days == 35 and h("2026-10-22") == "hijau"
    assert 90 - (H - _tgl("2026-09-10")).days == 13 and h("2026-09-10") == "kuning"
    assert 90 - (H - _tgl("2026-08-28")).days == 0 and h("2026-08-28") == "merah", "sisa 0 merah"
    assert 90 - (H - _tgl("2026-08-29")).days == 1 and h("2026-08-29") == "kuning"
    assert kelas(-6, True) == "selesai"
    # dampak: X8 layak (40 + 70 = 110, beban 7.500 juta), X9 jembatan 1 layak, bukan layak 10 + 20
    dibi = {"dari": "2025-11-23", "sampai": "2026-11-23", "kejadian": [
        {"kab_kode": "11.01", "tanggal": "2026-10-23", "jenis": "Banjir", "rr_berat": 40, "rr_sedang": 70, "rr_ringan": 200},
        {"kab_kode": "11.02", "tanggal": "2026-10-23", "jenis": "Banjir", "rr_berat": 10, "rr_sedang": 20, "jembatan": 1},
        {"kab_kode": "11.03", "tanggal": "2026-10-23", "jenis": "Banjir", "rr_berat": 10, "rr_sedang": 20},
        {"kab_kode": "11.01", "tanggal": "2026-10-23", "jenis": "Banjir", "rr_berat": 999, "bencana": 0},   # di bawah ambang DIBI: bukan angka resmi
        {"kab_kode": "11.01", "tanggal": "2026-10-23", "jenis": "Longsor", "rr_berat": 999}]}                  # jenis lain
    sks = [sk("N1", "11.01", "2026-10-22", "2026-10-30"), sk("N2", "11.02", "2026-10-22", "2026-10-30"), sk("N3", "11.03", "2026-10-22", "2026-10-30"),
           sk("TUA", "11.04", "2025-01-01", "2025-01-10"), sk("LUAR", "11.05", "2025-12-01", "2025-12-05")]
    b = bangun(sks, dibi, set(), H)
    assert b["data"]["kejadian"] == 5 and b["data"]["di_luar_jendela_dibi"] == 1, b["data"]   # TUA 2025-01 tetap baris, dampak None
    t = {r["kab"]: r for r in b["kartu"][0]["baris"]}
    assert t["Kab 11.01"]["beban"] == 40 * 60 + 70 * 30 + 200 * 15 == 7500 and t["Kab 11.01"]["layak"] == "ya" and t["Kab 11.01"]["rb"] == 40
    assert t["Kab 11.02"]["layak"] == "ya" and t["Kab 11.03"]["layak"] == "tidak" and t["Kab 11.01"]["sk"] == "N1"
    assert t["Kab 11.05"]["rb"] == 0, "di dalam jendela DIBI tanpa baris = 0 yang dihitung"
    tt = t["Kab 11.04"]
    assert tt["kelas"] == "Merah, lewat 90 hari" and tt["rb"] is None and tt["layak"] == "belum ada data" and tt["ket"] == "dampak di luar jendela DIBI", tt
    assert b["kartu"][0]["baris"][0]["kab"] in ("Kab 11.04", "Kab 11.05"), "merah tampil di atas"
    # rentang melewati dibi.sampai (berakhir sesudah 2026-11-23): parsial = None, bukan 0 dan bukan "tidak layak"
    par = bangun([sk("P", "11.06", "2026-11-20", "2026-12-05")], dibi, set(), H)["kartu"][0]["baris"][0]
    assert par["rb"] is None and par["layak"] == "belum ada data" and par["beban"] is None, par
    luar = bangun(sks, {**dibi, "dari": "2026-01-01"}, set(), H)
    tl = {r["kab"]: r for r in luar["kartu"][0]["baris"]}
    assert tl["Kab 11.05"]["rb"] is None and tl["Kab 11.05"]["layak"] == "belum ada data", "di luar jendela DIBI bukan 0"
    # R3P tercatat di meja membuat kelas selesai (X6)
    s = bangun(sks, dibi, {"N1"}, H)
    assert [r["kelas"] for r in s["kartu"][0]["baris"]].count("Selesai, R3P tercatat") == 1
    # D1: nomor SK dari kejadian_ref bertgl_r3p; tanpa tgl_r3p atau balasan salah ditolak
    ok = json.dumps([{"success": True, "results": [{"data": json.dumps({"kejadian_ref": "N1", "tgl_r3p": "2026-11-01"})}, {"data": json.dumps({"kejadian_ref": "N2"})}, {"data": "bukan json"}]}])
    assert baca_meja(lambda q: ok) == {"N1"}
    for jahat in (lambda q: "[]", lambda q: json.dumps([{"success": False}])):
        try:
            baca_meja(jahat)
            raise AssertionError("balasan D1 salah diterima")
        except RuntimeError:
            pass
    rapor.periksa_berkas({"dibuat": "2026-11-26T00:00:00Z", "basi_jam": 48, **b})
    nyata = jalan(datetime(2026, 11, 26, 3, 0, tzinfo=timezone.utc), jalankan=lambda q: ok)["jam_pascabencana"]
    rapor.periksa_berkas({"dibuat": "2026-11-26T03:00:00Z", "basi_jam": 48, **nyata})
    teks = json.dumps(nyata, ensure_ascii=False)
    assert "·" not in teks and not re.search(r"\baman\b", teks, re.I)
    print(f"rrx1.py --cek: lulus (data nyata {nyata['data']['kejadian']} kejadian, {nyata['data']['di_luar_jendela_dibi']} dampak di luar jendela DIBI)")


if __name__ == "__main__":
    if "--cek" in sys.argv:
        cek()
    else:
        print(__doc__)
