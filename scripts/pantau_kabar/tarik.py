"""Penarik berita (KB-03): RSS portal, Google News RSS, GDELT -> bentuk kabar seragam (ALGORITMA 1). Memakai ulang scripts/umum/berita.py (rss, urai)
dan jaring.py (unduh berjeda). Tanpa login. Kegagalan satu sumber -> status berhasil=0, jumlah None (bukan 0). Python 3.9+ stdlib.
Pakai: python3 -I scripts/pantau_kabar/tarik.py uji"""
import datetime as dt, email.utils, json, os, re, sys, urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basis, lib

MAKS_TEKS = 1000


def _ambil_bawaan(url, mentah=True):
    return lib.jaring().ambil(url, mentah=mentah, coba=2, jeda_host=1.0, batas=45)


def _waktu_rss(s):
    try:
        return email.utils.parsedate_to_datetime(s).astimezone(lib.UTC)
    except (TypeError, ValueError):
        try:
            return lib.urai_iso(s)
        except (TypeError, ValueError):
            return None


def urai_rss(xml):
    """RSS 2.0 portal -> [{id_asli, judul, ringkas, tautan, waktu (UTC|None), media (ya|None)}]. Atom tidak didukung (belum perlu)."""
    hasil = []
    for it in ET.fromstring(xml).iter("item"):
        tautan, judul = (it.findtext("link") or "").strip(), (it.findtext("title") or "").strip()
        if not tautan or not judul:
            continue
        ada_media = any(e.tag.endswith(("enclosure", "content", "thumbnail")) for e in it)
        hasil.append({"id_asli": (it.findtext("guid") or "").strip() or None, "judul": judul,
                      "ringkas": lib.umum().bersih_html(it.findtext("description")), "tautan": tautan,
                      "waktu": _waktu_rss(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date")), "media": "ya" if ada_media else None})
    return hasil


def ke_kabar(sumber, item, domain, garam=None, jenis_sumber="media_berita"):
    """Item mentah -> baris kabar. Nama akun/domain hanya jadi sidik; waktu = waktu terbit, bukan waktu tarik (kosong bila tak diberi)."""
    teks = item["judul"] if not item.get("ringkas") or item["ringkas"].startswith(item["judul"][:30]) else item["judul"] + ". " + item["ringkas"]
    return {"id": basis.id_kabar(sumber, item.get("id_asli"), item["tautan"]), "sumber": sumber, "waktu": lib.iso(item.get("waktu")),
            "teks": teks[:MAKS_TEKS], "tautan": item["tautan"], "media": item.get("media"), "jenis_sumber": jenis_sumber,
            "akun_sidik": basis.sidik_akun(domain, garam)}


def tarik_rss(portal=None, ambil=None, garam=None):
    """-> (kabar, status{berhasil, jumlah, galat}). berhasil bila sedikitnya satu portal menjawab."""
    portal = portal if portal is not None else lib.daftar("rss.json")["portal"]
    ambil = ambil or _ambil_bawaan
    kabar, ok, galat = [], 0, []
    for p in portal:
        try:
            for it in urai_rss(ambil(p["url"])):
                kabar.append(ke_kabar("rss", it, p["domain"], garam))
            ok += 1
        except Exception as e:
            galat.append("%s: %s" % (p["domain"], basis.bersihkan_galat(e)[:60]))
    return kabar, {"berhasil": ok > 0, "jumlah": len(kabar) if ok else None, "galat": "; ".join(galat) or None}


def tarik_gnews(kueri=None, ambil=None, garam=None):
    """Google News RSS lewat umum.rss dan umum.urai (satu kueri per jenis; tambahan kueri kabupaten aktif lewat argumen `kueri`)."""
    U = lib.umum()
    kueri = kueri if kueri is not None else [q for qs in lib.daftar("kueri.json")["jenis"].values() for q in qs]
    ambil = ambil or _ambil_bawaan
    kabar, ok, galat = [], 0, []
    for q in kueri:
        try:
            for a in U.urai(ambil(U.rss(q))):
                dom = a.get("domain") or U.norm(a["sumber"]).replace(" ", "") or "gnews"
                item = {"id_asli": a["id"], "judul": a["judul"], "ringkas": a.get("ringkas", ""), "tautan": a["url"],
                        "waktu": lib.urai_iso(a["tgl"]), "media": None}
                kabar.append(ke_kabar("gnews", item, dom, garam))
            ok += 1
        except Exception as e:
            galat.append(basis.bersihkan_galat(e)[:60])
    return kabar, {"berhasil": ok > 0, "jumlah": len(kabar) if ok else None, "galat": "; ".join(galat[:3]) or None}


def tarik_gdelt(kueri=None, ambil=None, garam=None, jam=3):
    """GDELT DOC 2.0 artlist, bahasa Indonesia. Jawaban kosong {} sah (nol artikel); 429 -> gagal. Jeda 5 detik antar kueri (aturan GDELT)."""
    kueri = kueri if kueri is not None else [qs[0] for qs in lib.daftar("kueri.json")["jenis"].values()]
    ambil = ambil or (lambda u: lib.jaring().ambil(u, mentah=True, coba=2, jeda_host=5.0, batas=45))
    kabar, ok, galat = [], 0, []
    for q in kueri:
        url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(
            {"query": q + " sourcelang:ind", "mode": "artlist", "format": "json", "maxrecords": 75, "timespan": "%dh" % jam})
        try:
            d = json.loads(ambil(url) or b"{}")
            for a in d.get("articles") or []:
                try:
                    t = dt.datetime.strptime(a["seendate"], "%Y%m%dT%H%M%SZ").replace(tzinfo=lib.UTC)
                except (KeyError, ValueError):
                    t = None   # seendate = waktu GDELT melihat, bukan terbit; dipakai hanya bila ada (kosong bila tidak)
                kabar.append(ke_kabar("gdelt", {"id_asli": None, "judul": a.get("title") or "", "ringkas": "", "tautan": a["url"], "waktu": t, "media": None},
                                      a.get("domain") or "gdelt", garam))
            ok += 1
        except Exception as e:
            galat.append(basis.bersihkan_galat(e)[:60])
    return kabar, {"berhasil": ok > 0, "jumlah": len(kabar) if ok else None, "galat": "; ".join(galat[:3]) or None}


def uji():
    RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel>
    <item><title>Banjir rendam Bekasi</title><link>https://a.id/1</link><guid>g1</guid><pubDate>Tue, 01 Dec 2026 03:00:00 +0700</pubDate>
      <description>&lt;p&gt;Ratusan rumah&lt;/p&gt;</description><enclosure url="https://a.id/f.jpg"/></item>
    <item><title>Tanpa tautan</title></item>
    <item><title>Tanpa waktu</title><link>https://a.id/3</link></item></channel></rss>"""
    its = urai_rss(RSS)
    assert len(its) == 2 and its[0]["media"] == "ya" and its[0]["ringkas"] == "Ratusan rumah" and its[1]["waktu"] is None
    assert its[0]["waktu"] == dt.datetime(2026, 11, 30, 20, 0, tzinfo=lib.UTC)
    k, st = tarik_rss([{"domain": "a.id", "url": "u1"}, {"domain": "b.id", "url": "u2"}], lambda u: RSS if u == "u1" else (_ for _ in ()).throw(OSError("mati https://b.id/x?key=RAHASIA")), garam="g")
    assert st["berhasil"] and st["jumlah"] == 2 and "RAHASIA" not in st["galat"] and k[1]["waktu"] is None and k[0]["akun_sidik"] == basis.sidik_akun("a.id", "g")
    assert "banjir" in k[0]["teks"].lower() and k[0]["tautan"] == "https://a.id/1"
    # P7: semua gagal -> berhasil 0, jumlah None (bukan 0)
    _, st = tarik_rss([{"domain": "b.id", "url": "u2"}], lambda u: (_ for _ in ()).throw(OSError("putus")), garam="g")
    assert st == {"berhasil": False, "jumlah": None, "galat": "b.id: putus"}
    GN = b"""<rss><channel><item><title>Longsor tutup jalan - Media X</title><link>https://news.google.com/rss/articles/zz</link>
      <pubDate>Tue, 01 Dec 2026 10:00:00 GMT</pubDate><source url="https://www.mediax.id">Media X</source><description>x</description></item></channel></rss>"""
    k, st = tarik_gnews(["longsor"], lambda u: GN, garam="g")
    assert st["jumlah"] == 1 and k[0]["akun_sidik"] == basis.sidik_akun("mediax.id", "g") and k[0]["teks"].startswith("Longsor tutup jalan")
    GD = json.dumps({"articles": [{"url": "https://c.id/z", "title": "Banjir bandang", "seendate": "20261201T100000Z", "domain": "c.id"}]}).encode()
    k, st = tarik_gdelt(["banjir"], lambda u: GD, garam="g")
    assert st["jumlah"] == 1 and k[0]["waktu"] == "2026-12-01T10:00:00Z"
    k, st = tarik_gdelt(["banjir"], lambda u: b"{}", garam="g")
    assert st == {"berhasil": True, "jumlah": 0, "galat": None}
    print("uji tarik: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: tarik.py uji")
    uji()
