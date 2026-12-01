"""Penggolong berlapis (KB-06, ALGORITMA 3 dan 10). Lapis 1 model utama OpenRouter, 2 model kedua (pembuat berbeda), 3 model lokal, 4 penyaring kata.
Model utama/kedua DIKOSONGKAN di daftar/model.json sampai uji balik KB-07; kunci OPENROUTER_API_KEY belum ada: lapis 1-2 dilaporkan "belum tersedia",
tidak pernah menebak golongan dan tidak pernah jatuh ke nol. Kabar tidak pernah dibuang karena model gagal. Ke model hanya: id, teks, nama wilayah
(tanpa nama akun, sidik, tautan). Penyedia dibatasi data_collection=deny. Python 3.9+ stdlib.
Pakai: python3 -I scripts/pantau_kabar/golong.py uji"""
import fcntl, json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leksikon, lib

UKURAN = 20
URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
INSTRUKSI = ("Kamu menggolongkan kabar kebencanaan berbahasa Indonesia. Untuk SETIAP kabar kembalikan tepat satu objek dengan id yang sama dalam JSON "
             '{"hasil":[{"id":str,"relevan":bool,"jenis_bencana":str|null,"laporan_langsung":bool,"kejadian_baru":"ya"|"tidak"|"tidak_jelas",'
             '"wilayah_teks":str|null,"korban_disebut":bool,"pengungsian_disebut":bool,"kebutuhan":[str]}]}. '
             "relevan = menyangkut kejadian bencana nyata (bukan doa, iklan, kabar luar negeri, kabar lama). laporan_langsung = ditulis orang di lokasi, "
             "bukan kabar ulang atau komentar. Isi hanya dari teks kabar; jangan mengarang angka atau nama; jenis_bencana hanya dari daftar: %s, selain itu null.")


class GagalModel(RuntimeError):
    pass


def bangun_permintaan(model, kabar, jenis, nalar_mati=False):
    """Badan permintaan. S5: provider.data_collection=deny. P13: hanya id, teks, wilayah."""
    isi = [{"id": k["id"], "teks": k["teks"], "wilayah": k.get("wilayah_nama")} for k in kabar]
    b = {"model": model, "temperature": 0, "response_format": {"type": "json_object"},
         "messages": [{"role": "system", "content": INSTRUKSI % ", ".join(sorted(jenis))}, {"role": "user", "content": json.dumps(isi, ensure_ascii=False)}]}
    if nalar_mati:
        b["reasoning"] = {"enabled": False}
    return b


def _post(url, body, kunci, batas):
    h = {"Content-Type": "application/json"}
    if kunci:
        h["Authorization"] = "Bearer " + kunci
    try:
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), h), timeout=batas) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    except Exception as e:
        raise GagalModel(type(e).__name__)   # tanpa isi galat: bisa memuat tautan/kunci (S6)


def periksa(teks_keluaran, kabar, jenis):
    """ALGORITMA 3.3. -> (hasil {id: dict bersih}, id_kurang). Tidak melempar bila JSON rusak: semua id jadi kurang."""
    ids = [k["id"] for k in kabar]
    asal = {k["id"]: k["teks"] for k in kabar}
    try:
        daftar = json.loads(teks_keluaran)["hasil"]
        assert isinstance(daftar, list)
    except Exception:
        return {}, ids
    per_id = {}
    for o in daftar:
        if isinstance(o, dict) and o.get("id") in asal:
            per_id.setdefault(o["id"], []).append(o)
    hasil = {}
    for i in ids:
        if len(per_id.get(i, [])) != 1:
            continue
        o, t = per_id[i][0], asal[i]
        n = leksikon.norm(t)
        j = o.get("jenis_bencana")
        wt = o.get("wilayah_teks")
        hasil[i] = {
            "relevan": bool(o.get("relevan")), "jenis_bencana": j if j in jenis else None, "ditinjau": j is not None and j not in jenis,
            "laporan_langsung": o["laporan_langsung"] if isinstance(o.get("laporan_langsung"), bool) else None,
            "kejadian_baru": o.get("kejadian_baru") if o.get("kejadian_baru") in ("ya", "tidak", "tidak_jelas") else "tidak_jelas",
            "wilayah_teks": wt if isinstance(wt, str) and leksikon.norm(wt) and leksikon.norm(wt) in n else None,
            "korban": bool(o.get("korban_disebut")) and leksikon.sebut_korban(t),             # tidak pernah dari model saja
            "pengungsian": bool(o.get("pengungsian_disebut")) and leksikon.sebut_pengungsian(t),
            "kebutuhan": [x for x in (o.get("kebutuhan") or []) if isinstance(x, str) and leksikon.norm(x) and leksikon.norm(x) in n]}
    return hasil, [i for i in ids if i not in hasil]


def lapis4(k):
    """Penyaring kata saja: golongan kasar; laporan_langsung kosong; digolongkan=0 supaya digolongkan ulang saat model kembali."""
    js = leksikon.jenis_dari_teks(k["teks"])
    return {"relevan": bool(js), "jenis_bencana": js[0] if js else None, "laporan_langsung": None, "kejadian_baru": "tidak_jelas", "wilayah_teks": None,
            "korban": leksikon.sebut_korban(k["teks"]), "pengungsian": leksikon.sebut_pengungsian(k["teks"]), "kebutuhan": [],
            "model": "penyaring_kata", "digolongkan": 0, "ditinjau": False}


def laporan_sibuk():
    """True bila pembuat laporan harian memegang kunci berkas (env PMK_KUNCI_LAPORAN): model lokal tidak jalan bersamaan."""
    p = os.environ.get("PMK_KUNCI_LAPORAN")
    if not p or not os.path.exists(p):
        return False
    with open(p) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except OSError:
            return True


def lapis_tersedia(cfg, kunci, lokal_url):
    """-> daftar [(nama lapis, model, alasan_tidak_tersedia|None)]; dilaporkan apa adanya ('belum tersedia'), bukan dilewati diam-diam."""
    def u(m):
        return None if m and kunci else ("model belum dipilih (KB-07)" if not m else "kunci OPENROUTER_API_KEY belum ada")
    return [("lapis1", cfg.get("utama"), u(cfg.get("utama"))), ("lapis2", cfg.get("kedua"), u(cfg.get("kedua"))),
            ("lapis3", os.environ.get("PMK_LOKAL_MODEL"), None if lokal_url and os.environ.get("PMK_LOKAL_MODEL") else "model lokal belum dipasang")]


def golongkan(kabar, cfg=None, kunci=None, transport=None, jenis=None):
    """kabar [{id, teks, wilayah_nama?}] -> (hasil {id: dict}, laporan {lapis: jumlah | 'belum tersedia: alasan'}).
    Tiap id selalu ada di hasil (lapis 4 menjamin). transport(url, body, kunci, batas) -> teks keluaran; bawaan urllib."""
    cfg = cfg if cfg is not None else lib.daftar("model.json")
    kunci = kunci if kunci is not None else os.environ.get("OPENROUTER_API_KEY")
    jenis = jenis or lib.jenis_sah()
    lokal_url = os.environ.get("PMK_LOKAL_URL")
    transport = transport or _post
    batas, ulang = cfg.get("batas_detik", 60), cfg.get("percobaan_ulang_per_lapis", 1)
    lap = lapis_tersedia(cfg, kunci, lokal_url)
    laporan = {n: ("belum tersedia: " + a if a else 0) for n, _, a in lap}
    laporan["lapis4"] = 0
    hasil = {}
    for i in range(0, len(kabar), UKURAN):
        sisa = kabar[i:i + UKURAN]
        for nama, model, alasan in lap:
            if alasan or not sisa:
                continue
            if nama == "lapis3" and laporan_sibuk():
                laporan[nama] = "belum tersedia: pembuat laporan harian berjalan"
                continue
            url, kn = (URL_OPENROUTER, kunci) if nama != "lapis3" else (lokal_url, None)
            for _ in range(1 + ulang):
                try:
                    b = bangun_permintaan(model, sisa, jenis, nalar_mati=bool((cfg.get("nalar_mati") or {}).get(model)))
                    if nama != "lapis3":
                        b["provider"] = {"data_collection": "deny"}
                    h, kurang = periksa(transport(url, b, kn, batas), sisa, jenis)
                except GagalModel:
                    continue
                for k_id, o in h.items():
                    hasil[k_id] = dict(o, model=model if nama != "lapis3" else "lokal", digolongkan=1)
                laporan[nama] += len(h)
                sisa = [k for k in sisa if k["id"] in kurang]
                if not kurang:
                    break
                break   # id kurang -> teruskan hanya yang kurang ke lapis berikut (ALGORITMA 3.3 setelah satu ulang)
        for k in sisa:
            hasil[k["id"]] = lapis4(k)
            laporan["lapis4"] += 1
    return hasil, laporan


def uji():
    jenis = lib.jenis_sah()
    K = lambda i, t: {"id": i, "teks": t, "wilayah_nama": "Bekasi", "akun_sidik": "RAHASIA", "tautan": "https://rahasia/x"}
    kabar = [K("a", "Banjir rendam rumah, dua warga tewas dan ratusan mengungsi di Bekasi"), K("b", "Longsor tutup jalan desa, butuh perahu")]
    cfg = {"utama": "m1", "kedua": "m2", "batas_detik": 5, "percobaan_ulang_per_lapis": 1, "nalar_mati": {"m1": True}}
    bagus = json.dumps({"hasil": [
        {"id": "a", "relevan": True, "jenis_bencana": "banjir", "laporan_langsung": True, "kejadian_baru": "ya", "wilayah_teks": "Bekasi", "korban_disebut": True,
         "pengungsian_disebut": True, "kebutuhan": ["perahu"]},
        {"id": "b", "relevan": True, "jenis_bencana": "ngawur", "laporan_langsung": False, "kejadian_baru": "mungkin", "wilayah_teks": "Mars", "korban_disebut": True,
         "pengungsian_disebut": False, "kebutuhan": ["perahu", "tenda"]}]})
    panggilan = []

    def tr(url, b, kn, batas):
        panggilan.append(b)
        return bagus
    # P9 + 3.3: validasi keluaran
    h, lap = golongkan(kabar, cfg, "kunci-uji", tr, jenis)
    assert h["a"]["model"] == "m1" and h["a"]["jenis_bencana"] == "banjir" and h["a"]["korban"] and h["a"]["pengungsian"] and h["a"]["digolongkan"] == 1
    assert h["a"]["kebutuhan"] == [] and h["b"]["kebutuhan"] == ["perahu"]           # kata di luar teks dibuang
    assert h["b"]["jenis_bencana"] is None and h["b"]["ditinjau"] and h["b"]["kejadian_baru"] == "tidak_jelas" and h["b"]["wilayah_teks"] is None
    assert h["b"]["korban"] is False                                                  # model bilang korban, teks tidak
    assert lap["lapis1"] == 2 and lap["lapis4"] == 0 and lap["lapis3"].startswith("belum tersedia")
    # P13 + S5: tanpa akun/sidik/tautan, penyedia dibatasi, nalar dimatikan hanya model yang diminta
    s = json.dumps(panggilan[0])
    assert "RAHASIA" not in s and "rahasia" not in s and panggilan[0]["provider"] == {"data_collection": "deny"} and panggilan[0]["reasoning"] == {"enabled": False}
    # P10: semua lapis gagal -> lapis 4, tidak ada yang dibuang, digolongkan=0
    def gagal(*a):
        raise GagalModel("x")
    h, lap = golongkan(kabar, cfg, "kunci-uji", gagal, jenis)
    assert set(h) == {"a", "b"} and all(o["model"] == "penyaring_kata" and o["digolongkan"] == 0 for o in h.values()) and lap["lapis4"] == 2
    assert h["a"]["jenis_bencana"] == "banjir" and h["a"]["laporan_langsung"] is None
    # P12 / Q2: tanpa kunci atau model kosong -> tidak ada panggilan ke luar, dilaporkan jujur
    n0 = len(panggilan)
    h, lap = golongkan(kabar, {"utama": None, "kedua": None}, None, tr, jenis)
    assert len(panggilan) == n0 and lap["lapis1"] == "belum tersedia: model belum dipilih (KB-07)" and lap["lapis4"] == 2
    h, lap = golongkan(kabar, cfg, None, tr, jenis)
    assert len(panggilan) == n0 and "kunci" in lap["lapis1"]
    # model utama gagal, kedua jawab -> lapis 2 (pembuat berbeda)
    h, lap = golongkan(kabar, cfg, "k", lambda u, b, k, t: bagus if b["model"] == "m2" else (_ for _ in ()).throw(GagalModel("x")), jenis)
    assert h["a"]["model"] == "m2" and lap["lapis2"] == 2
    # id kurang: model hanya mengembalikan 'a' -> 'b' turun ke lapis berikut
    sebagian = json.dumps({"hasil": [json.loads(bagus)["hasil"][0]]})
    h, lap = golongkan(kabar, cfg, "k", lambda u, b, k, t: sebagian, jenis)
    assert h["a"]["model"] == "m1" and h["b"]["model"] == "penyaring_kata"
    # JSON rusak / id ganda
    assert periksa("bukan json", kabar, jenis) == ({}, ["a", "b"]) and periksa(json.dumps({"hasil": [{"id": "a"}, {"id": "a"}]}), kabar[:1], jenis)[1] == ["a"]
    # 45 kabar -> 3 permintaan (20 per permintaan)
    n0 = len(panggilan)
    banyak = [K(str(i), "Banjir di Bekasi") for i in range(45)]
    golongkan(banyak, cfg, "k", lambda u, b, k, t: panggilan.append(b) or json.dumps({"hasil": []}), jenis)
    assert len(panggilan) - n0 == 3 * 2 and len(json.loads(panggilan[n0]["messages"][1]["content"])) == 20
    print("uji golong: ok")


if __name__ == "__main__":
    if sys.argv[1:] != ["uji"]:
        sys.exit("pakai: golong.py uji")
    uji()
