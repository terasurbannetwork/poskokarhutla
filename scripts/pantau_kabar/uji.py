"""Uji pipeline Pantau Kabar (RENCANA-UJI kelompok P dan S yang berupa berkas): semua modul + alur ujung ke ujung dari fixture, tanpa jaringan dan tanpa kunci.
Pakai: python3 -I scripts/pantau_kabar/uji.py"""
import datetime as dt, json, os, re, subprocess, sys, tempfile

AB = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AB)
import basis, golong, kirim, leksikon, lib, olah, saring, sinyal, tarik, tarik_tiktok


def alur():
    kini = dt.datetime(2026, 12, 1, 12, 0, tzinfo=lib.UTC)
    os.environ["PMK_GARAM"] = "garam-uji"
    for v in ("PMK_URL", "PMK_TOKEN", "OPENROUTER_API_KEY", "PMK_LOKAL_URL", "PMK_LOKAL_MODEL", "PIPA_TOKEN"):
        os.environ.pop(v, None)
    geo = saring._GeoUji()
    with tempfile.TemporaryDirectory() as d:
        os.environ["PMK_BASIS"] = os.path.join(d, "k.sqlite")
        db = basis.buka()
        item = lambda i, judul, menit: "<item><title>%s</title><link>https://%s.id/%s</link><guid>%s</guid><pubDate>%s</pubDate></item>" % (
            judul, i, i, i, (kini - dt.timedelta(minutes=menit)).strftime("%a, %d %b %Y %H:%M:%S +0000"))
        xml = ("<rss><channel>" + item("p1", "Banjir rendam rumah warga Bekasi", 100) + item("p2", "Banjir bandang terjang Bekasi, warga mengungsi", 80)
               + item("p3", "Genangan air meluap di kawasan Bekasi, dua tewas", 60) + item("p1x", "Harga cabai naik", 30) + "</channel></rss>").encode()
        ambil = lambda u: xml
        portal = [{"domain": "p1.id", "url": "u1"}, {"domain": "p2.id", "url": "u2"}, {"domain": "p3.id", "url": "u3"}]

        def pen():
            out = []
            for p in portal:
                for it in tarik.urai_rss(ambil(p["url"])):
                    if p["domain"].split(".")[0] in it["tautan"]:
                        out.append(tarik.ke_kabar("rss", it, p["domain"], "garam-uji"))
            return out, {"berhasil": True, "jumlah": len(out), "galat": None}
        r = olah.siklus_tarik("rss", db, kini, pen, geo)
        assert r["berhasil"] and r["mentah"] == 4 and r["lolos_saringan"] == 3 and r["berwilayah"] == 3 and r["baru"] == 3, r
        # P8: putaran sumber sama bersamaan berhenti; sumber lain jalan
        with basis.kunci("rss"):
            try:
                olah.siklus_tarik("rss", db, kini, pen, geo); assert False
            except basis.Terkunci:
                pass
        # P7: sumber gagal tidak menghentikan lain, tanpa nol palsu
        r = olah.siklus_tarik("gdelt", db, kini, lambda: (_ for _ in ()).throw(OSError("putus https://api/x?key=RAHASIA")), geo)
        assert r == {"sumber": "gdelt", "berhasil": False}
        g = db.execute("SELECT berhasil, jumlah, galat FROM status_sumber WHERE sumber='gdelt'").fetchone()
        assert g["berhasil"] == 0 and g["jumlah"] is None and "RAHASIA" not in g["galat"]
        # tarikan kedua: semua duplikat, tidak ada baris baru (P2)
        r = olah.siklus_tarik("rss", db, kini, pen, geo)
        assert r["baru"] == 0 and db.execute("SELECT COUNT(*) FROM kabar").fetchone()[0] == 3
        # P10 + P24: tanpa kunci/model -> lapis 4, tidak ada yang dibuang, tidak ada panggilan keluar, tidak ada notifikasi
        h = olah.olah(db, kini, alam=None, kj=None, geo=geo)
        assert h["golong"]["lapis4"] == 3 and h["golong"]["lapis1"].startswith("belum tersedia") and h["ingest"]["terkirim"] is False
        assert db.execute("SELECT COUNT(*) FROM kabar WHERE model='penyaring_kata' AND digolongkan=0").fetchone()[0] == 3
        assert h["sinyal"] == 1 and h["perlu"] == 1   # tiga domain berbeda -> 3 sumber berdiri sendiri (jalur penyaring kata)
        assert all(sinyal.rencana_notif(s) == [] for s in sinyal.bangun([dict(x) for x in db.execute("SELECT * FROM kabar")], kini))   # lapis 4 tak memicu notifikasi
        # P11: model kembali -> digolongkan ulang pada putaran berikutnya
        ok = json.dumps({"hasil": [{"id": r_["id"], "relevan": True, "jenis_bencana": "banjir", "laporan_langsung": False, "kejadian_baru": "ya", "wilayah_teks": None,
                                    "korban_disebut": False, "pengungsian_disebut": False, "kebutuhan": []} for r_ in db.execute("SELECT id FROM kabar")]})
        olah.golongkan_antrean(db, kini, geo, cfg={"utama": "m1", "kedua": None}, kunci="k", transport=lambda *a: ok)
        assert db.execute("SELECT COUNT(*) FROM kabar WHERE model='m1' AND digolongkan=1 AND kuat_ulang=2").fetchone()[0] == 3
        # P27 deterministik
        rows = [dict(x) for x in db.execute("SELECT * FROM kabar")]
        assert json.dumps(sinyal.bangun(rows, kini), sort_keys=True) == json.dumps(sinyal.bangun(rows[::-1], kini), sort_keys=True)
        # arsip jam: tanpa akun_sidik, hapus unggahan -> berkas jam ditulis ulang tanpa kabar itu
        jam = kini.strftime("%Y-%m-%d/%H")
        j, isi = kirim.arsip_jam(db, jam)
        assert len(isi["kabar"]) == 3 and "akun_sidik" not in json.dumps(isi)
        assert basis.hapus_unggahan(db, isi["kabar"][0]["id"]) == jam and len(kirim.arsip_jam(db, jam)[1]["kabar"]) == 2
        db.close()
    os.environ.pop("PMK_BASIS", None)


# Sampel berlabel SINTETIS (judul karangan, tanpa teks asli dan tanpa akun; repo publik). (judul, bencana_nyata_indonesia, bahasa)
SAMPEL = [
    ("Banjir rendam seribu rumah di Kabupaten Bekasi, warga mengungsi", 1, "id"), ("Longsor tutup jalan penghubung dua kecamatan di Bandung Barat", 1, "id"),
    ("Kebakaran lahan gambut meluas di Ogan Komering Ilir, kabut asap tebal", 1, "id"), ("Gempa magnitudo 5,2 guncang Cianjur, sejumlah rumah rusak", 1, "id"),
    ("Erupsi gunung api semburkan abu setinggi dua kilometer", 1, "id"), ("Puting beliung terjang permukiman di Sragen, belasan atap terbang", 1, "id"),
    ("Gelombang tinggi hantam pesisir Pangandaran, perahu nelayan rusak", 1, "id"), ("Kekeringan landa tiga kecamatan di Gunungkidul, warga antre air bersih", 1, "id"),
    ("Tanggul jebol, air meluap ke jalan raya Demak", 1, "id"), ("Tim SAR cari warga hilang tertimbun tanah longsor di Tapanuli Tengah", 1, "id"),
    ("Bantuan Rp500 juta disalurkan untuk korban banjir bandang di Garut", 1, "id"), ("Toko beri diskon sembako bagi warga terdampak banjir di Semarang", 1, "id"),
    ("Tim dari Jepang bantu evakuasi korban gempa di Lombok Utara", 1, "id"), ("Warga dievakuasi ke posko saat banjir rob rendam Pekalongan", 1, "id"),
    ("Flood waters submerge hundreds of homes in Bekasi regency, villagers evacuated", 1, "en"), ("Banjir bandang terjang desa, rumah warga hanyut", 1, "id"),
    ("Harga cabai naik jelang akhir tahun di pasar tradisional", 0, "id"), ("IHSG longsor tujuh persen, investor panik", 0, "id"),
    ("Banjir diskon akhir tahun di pusat belanja", 0, "id"), ("Film bencana terbaru tayang di bioskop pekan ini", 0, "id"),
    ("Banjir besar landa Pakistan, ratusan ribu warga mengungsi", 0, "id"), ("Debat calon wakil presiden digelar malam ini", 0, "id"),
    ("Tim nasional menang tipis atas lawan dalam laga persahabatan", 0, "id"), ("Konser musik amal digelar di Jakarta", 0, "id"),
    ("Les inondations ont frappe la ville hier soir", 0, "lain"), ("Наводнение затопило город", 0, "lain"),
    ("Harga emas menguat, rupiah stabil terhadap dolar", 0, "id"), ("Polisi tangkap pelaku pencurian sepeda motor di Malang", 0, "id"),
]


def ukur_saringan():
    """Laju salah-buang dan salah-lolos saringan (bahasa + kata + pengecualian) pada SAMPEL. HIPOTESIS: sampel kecil dan karangan, bukan ukuran produksi."""
    def lolos(t):
        return saring.bahasa(t) != "lain" and bool(leksikon.jenis_dari_teks(t)) and leksikon.pengecualian(t) is None
    rel = [t for t, y, _ in SAMPEL if y]
    non = [t for t, y, _ in SAMPEL if not y]
    salah_buang = [t for t in rel if not lolos(t)]
    salah_lolos = [t for t in non if lolos(t)]
    salah_bhs = [t for t, _, b in SAMPEL if saring.bahasa(t) != b]
    print("ukur saringan (HIPOTESIS, sampel sintetis n=%d): salah-buang %d/%d, salah-lolos %d/%d, salah bahasa %d/%d" % (
        len(SAMPEL), len(salah_buang), len(rel), len(salah_lolos), len(non), len(salah_bhs), len(SAMPEL)))
    for t in salah_buang:
        print("  salah-buang:", t[:60])
    for t in salah_lolos:
        print("  salah-lolos:", t[:60])
    return salah_buang, salah_lolos, salah_bhs


def berkas():
    """Uji S dan P31/P32 yang berupa pemindaian berkas."""
    kode = {f: open(os.path.join(AB, f), encoding="utf-8").read() for f in os.listdir(AB) if f.endswith(".py")}
    kode["env.contoh"] = open(os.path.join(AB, "env.contoh")).read()
    for f, s in kode.items():   # S1: tidak ada nilai rahasia; hanya nama variabel
        assert not re.search(r"sk-or-[A-Za-z0-9]{10,}|Bearer [A-Za-z0-9]{20,}", s), f
        if f == "env.contoh":
            assert not re.search(r"^(PMK_GARAM|PMK_TOKEN|OPENROUTER_API_KEY)=\S", s, re.M)
    for f, s in kode.items():   # S8: tidak ada kredensial login atau penyamaran peramban
        if f != "uji.py":
            assert not re.search(r"(?i)\bpassword\b|cookie|undetected|stealth|webdriver|captcha.*(selesai|bypass)", s), f
    for f in ("tagar.json", "rss.json", "kueri.json"):   # P32, S9
        s = open(os.path.join(AB, "daftar", f), encoding="utf-8").read()
        assert not re.search(r"@\w|\b0\d{9,}|\+62|\w@\w+\.\w", s) and not re.search(r"(?i)bpbd|pemda|pemkab|pemprov|/groups/", s), f
    m = json.load(open(os.path.join(AB, "daftar/model.json")))
    assert m["utama"] is None and m["kedua"] is None   # model dipilih KB-07, bukan ditebak
    assert set(json.load(open(os.path.join(AB, "daftar/kueri.json")))["jenis"]) <= lib.jenis_sah()
    assert set(json.load(open(os.path.join(AB, "daftar/tagar.json")))["jenis"]) <= lib.jenis_sah()
    assert "x" not in {p for p in olah.PENARIK}   # P33: tidak ada penarik X sampai Q6
    # kata larangan status di keluaran buatan program
    for k in ("padam", "terkendali", "aman"):
        assert not re.search(r"(?i)\b%s\b" % k, sinyal.ringkas_baku({"jenis_bencana": "banjir", "waktu_awal": "2026-12-01T03:00:00Z", "n_sumber": 3, "langsung": True, "ada_alam": 0}, "Bekasi"))


if __name__ == "__main__":
    for mod in (basis, leksikon, tarik, tarik_tiktok, saring, golong, sinyal, kirim):
        if hasattr(mod, "uji"):
            mod.uji()
    p = subprocess.run([sys.executable, "-I", os.path.join(AB, "leksikon.py")], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    alur()
    berkas()
    ukur_saringan()
    print("uji pantau_kabar: ok")
