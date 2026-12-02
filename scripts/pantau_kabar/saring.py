"""Saringan sebelum model (KB-06, ALGORITMA 2): dobel, bahasa, kata bencana + pengecualian, wilayah (Geo.cari yang ada), umur 48 jam.
Kabar yang dibuang tidak disimpan teksnya; hanya hitungan {sumber: {alasan: n}}. Kabar tanpa wilayah tetap lolos (saringan longgar).
Python 3.9+ stdlib. Pakai: python3 -I scripts/pantau_kabar/saring.py uji"""
import datetime as dt, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import basis, leksikon, lib

UMUR_JAM = 48
JENDELA_DOBEL_JAM = 72
# ponytail: pengenal bahasa = aksara + kata fungsi asing; id/ms/en diterima, bawaan id. Daftar kata fungsi id TIDAK dipakai membuang (pada pengamatan awal salah-membuang berita
# nyata dalam satu uji integrasi; angka itu tidak disimpan sebagai sampel). Laju salah-buang kini diukur pada sampel sintetis kecil di uji.py (HIPOTESIS). Ganti n-gram bila salah-kenal terukur.
_EN = set("the and of in to for with at is are was were has have after from flood floods people rain houses village district killed missing hit".split())
_ID = set("yang dan di ke dari untuk dengan pada akan telah sudah warga desa kabupaten korban hujan banjir ini itu oleh karena dalam tidak ada saat".split())
_ASING = set("le la les des une est und der die das nicht el los las una por que et du au sur dans pour ist ein eine mit".split())
_GEO = {}


def bahasa(teks):
    huruf = [c for c in teks if c.isalpha()]
    if huruf and sum(ord(c) > 0x24F for c in huruf) / len(huruf) > 0.3:
        return "lain"   # aksara non-Latin
    tok = lib.umum().token(teks)
    i, e, f = sum(t in _ID for t in tok), sum(t in _EN for t in tok), sum(t in _ASING for t in tok)
    if f >= 2 and f > i:
        return "lain"
    return "en" if e > i else "id"


def geo_bawaan():
    """Geo.cari milik umum/berita.py; pusat dari cache data/raw/berita/pusat.json bila ada (seperti sosmed.py), kalau tidak dihitung dari public/geo/kecamatan."""
    if "g" not in _GEO:
        U = lib.umum()
        prov = lib.muat("scripts/banjir/wilayah.py", "banjir_wilayah").PROVINSI
        p = os.path.join(lib.AKAR, "data/raw/berita/pusat.json")
        _GEO["g"] = U.Geo(prov, json.load(open(p)) if os.path.exists(p) else None)
    return _GEO["g"]


def saring(db, kabar, kini=None, geo=None):
    """kabar [dict seragam] -> (lolos [dict dengan jenis_bencana (dugaan kata) dan kab], hitung {sumber: {alasan: n}}). Menulis pencacah ke tabel buangan."""
    kini = lib.kini_utc(kini)
    jam = kini.strftime("%Y-%m-%dT%H")
    geo = geo or geo_bawaan()
    U = lib.umum()
    hitung, lolos = {}, []
    batas_dobel = lib.iso(kini - dt.timedelta(hours=JENDELA_DOBEL_JAM))
    kunci_lama = [U.kunci_judul(r["teks"]) for r in db.execute("SELECT teks FROM kabar WHERE COALESCE(waktu, dibuat) >= ?", (batas_dobel,))]
    kunci_batch = []

    def buang(k, alasan):
        h = hitung.setdefault(k["sumber"], {})
        h[alasan] = h.get(alasan, 0) + 1
        basis.hitung_buang(db, jam, k["sumber"], alasan)

    for k in kabar:
        if basis.ada(db, k["id"]):                       # 1a dobel id (pencacah naik lewat hitung_buang)
            buang(k, "duplikat_id")
            continue
        kj = U.kunci_judul(k["teks"])
        if kj and (kj in kunci_lama or kj in kunci_batch):   # 1b judul sama setelah normalisasi (P1)
            buang(k, "duplikat_judul")
            continue
        if bahasa(k["teks"]) == "lain":                  # 2
            buang(k, "bahasa")
            continue
        js = leksikon.jenis_dari_teks(k["teks"])         # 3
        if not js:
            buang(k, "bukan_bencana")
            continue
        if leksikon.pengecualian(k["teks"]):
            buang(k, "pengecualian")
            continue
        t = lib.urai_iso(k.get("waktu"))                 # 5 umur (waktu kosong tidak dibuang; tidak ikut sinyal)
        if t and kini - t > dt.timedelta(hours=UMUR_JAM):
            buang(k, "terlalu_lama")
            continue
        g = geo.cari(geo.potong_media(k["teks"]) if hasattr(geo, "potong_media") else k["teks"])   # 4 wilayah
        kab = g["kab"][0] if g["kab"] else None
        if kj:
            kunci_batch.append(kj)
        lolos.append(dict(k, jenis_bencana=js[0], kab=kab, wilayah_prov=(g["prov"] or [None])[0]))
    db.commit()
    return lolos, hitung


class _GeoUji:
    def potong_media(self, t):
        return t

    def cari(self, t):
        n = lib.umum().norm(t)
        return {"prov": ["32"], "kab": ["32|Kabupaten Bekasi"]} if "bekasi" in n else {"prov": [], "kab": []}


def uji():
    kini = dt.datetime(2026, 12, 1, 12, tzinfo=lib.UTC)
    db = basis.buka(":memory:")
    K = lambda i, teks, sumber="rss", waktu=kini - dt.timedelta(hours=1): {"id": i, "sumber": sumber, "waktu": lib.iso(waktu), "teks": teks, "tautan": "https://x/" + i,
                                                                      "media": None, "jenis_sumber": "media_berita", "akun_sidik": "s" + i}
    kabar = [K("1", "Banjir rendam rumah warga di Bekasi"),
             K("2", "Banjir Rendam Rumah Warga di Bekasi", "gnews"),                                 # P1 judul sama, sumber beda
             K("3", "Banjir diskon besar akhir tahun"),                                              # P3 pengecualian
             K("4", "Banjir rendam Bekasi", waktu=kini - dt.timedelta(hours=60)),                    # P3 umur
             K("5", "Longsor tutup jalan di sebuah desa"),                                           # tanpa kabupaten tetap lolos
             K("6", "Harga beras naik"),
             K("7", "Banjir besar landa Pakistan, ribuan warga mengungsi"),                                   # luar negeri
             K("8", "Gempa guncang warga di Bekasi", waktu=None)]                                    # tanpa waktu: lolos, waktu kosong
    kabar[-1]["waktu"] = None
    lolos, h = saring(db, kabar, kini, _GeoUji())
    ids = [k["id"] for k in lolos]
    assert ids == ["1", "5", "8"], ids
    assert lolos[0]["kab"] == "32|Kabupaten Bekasi" and lolos[1]["kab"] is None and lolos[2]["waktu"] is None
    assert h["gnews"] == {"duplikat_judul": 1} and h["rss"] == {"pengecualian": 2, "terlalu_lama": 1, "bukan_bencana": 1}, h
    # P2 id sudah di basis -> dobel_id; teks bahasa asing dibuang
    basis.simpan(db, dict(K("1", "Banjir rendam rumah warga di Bekasi"), jenis_sumber="media_berita"), kini)
    lolos, h = saring(db, [K("1", "apa saja banjir"), K("9", "les inondations ont frappe la ville hier soir")], kini, _GeoUji())
    assert lolos == [] and h["rss"] == {"duplikat_id": 1, "bahasa": 1}, h
    assert bahasa("warga mengungsi akibat banjir di desa") == "id" and bahasa("floods hit the village after rain") == "en" and bahasa("Наводнение в городе") == "lain"
    assert bahasa("MPR: Penentuan musyawarah atau voting cawapres tunggu hasil Ad Hoc") == "id"
    print("uji saring: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: saring.py uji")
    uji()
