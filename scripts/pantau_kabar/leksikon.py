"""Leksikon kata bencana per jenis (kode registri public/bencana.json) dan pengecualian, untuk saringan dan lapis 4 penggolong.
Berkas baru di folder modul; mesin scripts/umum/berita.py tidak diubah. Teks dinormalisasi lewat umum.norm (ascii, huruf kecil).
Awalan kata diperiksa dengan (?<![a-z]) saja supaya tagar ("#banjirbekasi") tetap terbaca. Jenis di luar registri (kebakaran permukiman) tidak ada."""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

P = lambda s: re.compile(r"(?<![a-z])(?:%s)" % s)
JENIS = {
    "banjir": P(r"flood|flash flood|banjir|bandang|genangan|tergenang|terendam|meluap|tanggul jebol|air bah"),
    "longsor": P(r"landslide|mudslide|longsor|tanah bergerak|pergerakan tanah|tertimbun tanah|tebing ambrol"),
    "karhutla": P(r"wildfire|forest fire|peatland fire|karhutla|kebakaran (?:hutan|lahan|gambut)|(?:hutan|lahan|gambut) (?:terbakar|dibakar)|titik panas|hotspot"),
    "gempa": P(r"earthquake|gempa|guncangan|tsunami"),
    "gunungapi": P(r"volcanic eruption|volcano erupt|erupsi|gunung api|gunungapi|letusan gunung|awan panas|abu vulkanik|lahar"),
    "cuaca": P(r"puting beliung|angin kencang|angin puting|cuaca ekstrem|badai|hujan es|petir menyambar|pohon tumbang"),
    "pesisir": P(r"banjir rob|(?<![a-z])rob(?![a-z])|gelombang tinggi|abrasi|air pasang|kapal tenggelam|perahu terbalik"),
    "kekeringan": P(r"drought|kekeringan|krisis air bersih|kemarau panjang|sumur kering|gagal panen"),
    "udara": P(r"kabut asap|asap tebal|ispu|kualitas udara|polusi udara|jerebu"),
}
# pengecualian (ALGORITMA 2.3): kiasan, hiburan, keuangan, luar negeri tanpa penanda Indonesia
KIASAN = P(r"(?:banjir|longsor|gempa|badai|bandang|meledak) (?:diskon|promo|bonus|pujian|ucapan|dukungan|kritik|komentar|order|pesanan|hadiah|doa|"
           r"penonton|likes|followers|notifikasi|gol|poin|suara|kemenangan|dividen)|(?:lagu|album|film|drama|novel|konser|lirik|"
           r"klip|serial|game|gim) (?:\w+ ){0,2}(?:banjir|gempa|badai|longsor)|(?:banjir|gempa|badai) (?:lagu|album|film|konser)|"
           r"(?:harga|nilai) \w+ longsor|(?:ihsg|saham|rupiah|harga) \w* ?(?:longsor|anjlok)")   # hanya frasa kiasan; kata uang/diskon sendirian TIDAK membuang kabar bernada bencana
ASING = P(r"pakistan|india|bangladesh|china|tiongkok|jepang|korea|filipina|vietnam|thailand|myanmar|nepal|afghanistan|turki|suriah|"
          r"amerika|eropa|brasil|meksiko|italia|spanyol|jerman|prancis|inggris|texas|florida|california|kanada|australia|selandia baru|"
          r"pakistan|iran|irak|yaman|nigeria|kenya|afrika")
INDONESIA = P(r"indonesia|bnpb|bpbd|basarnas|tagana|pemkab|pemkot|pemprov|polres|kabupaten|kota |kecamatan|desa|kelurahan|jawa|sumatra|sumatera|"
              r"kalimantan|sulawesi|papua|bali|nusa tenggara|maluku")
KORBAN = P(r"korban|meninggal|tewas|ewas|jenazah|hilang|luka|terluka|tertimbun|menewaskan|ditemukan tak bernyawa|jiwa")
PENGUNGSIAN = P(r"ungsi|pengungsi|mengungsi|pengungsian|evakuasi|dievakuasi|posko")


def norm(teks):
    return lib.umum().norm(teks)


def jenis_dari_teks(teks):
    """-> daftar jenis yang kata kuncinya muncul, terbanyak dulu (stabil menurut urutan JENIS). [] bila tak ada."""
    n = norm(teks)
    sk = [(len(p.findall(n)), -i, j) for i, (j, p) in enumerate(JENIS.items())]
    return [j for c, _, j in sorted(sk, reverse=True) if c]


_KAB = {}


def nama_kab():
    """Nama kabupaten/kota Indonesia dari data wilayah repo (scripts/bnpb/hvc_dasar.kab_kode), dinormalisasi tanpa awalan kabupaten/kota; hanya >= 5 huruf."""
    if not _KAB:
        for k in lib.muat("scripts/bnpb/hvc_dasar.py", "bnpb_hvc_dasar").kab_kode():
            n = re.sub(r"^(kota administrasi|kabupaten|kota|kab) ", "", norm(k.split("|", 1)[1]))
            if len(n) >= 5:
                _KAB[n] = 1
        _KAB["_re"] = re.compile(r"(?<![a-z])(?:%s)(?![a-z])" % "|".join(sorted((x for x in _KAB if x != "_re"), key=len, reverse=True)))
    return _KAB["_re"]


def pengecualian(teks):
    """-> alasan (str) atau None. Luar negeri hanya bila TIDAK ada penanda Indonesia dan TIDAK ada nama kabupaten/kota Indonesia."""
    n = norm(teks)
    if KIASAN.search(n):
        return "kiasan"
    if ASING.search(n) and not INDONESIA.search(n) and not nama_kab().search(n):
        return "luar_negeri"
    return None


def sebut_korban(teks):
    return bool(KORBAN.search(norm(teks)))


def sebut_pengungsian(teks):
    return bool(PENGUNGSIAN.search(norm(teks)))


if __name__ == "__main__":
    assert set(JENIS) <= lib.jenis_sah(), "jenis leksikon harus ada di registri"
    assert jenis_dari_teks("Banjir rendam 200 rumah di Bekasi")[0] == "banjir"
    assert jenis_dari_teks("#banjirbekasi warga mengungsi") == ["banjir"]
    assert jenis_dari_teks("Kebakaran lahan gambut meluas") == ["karhutla"]
    assert jenis_dari_teks("Banjir rob terjang pesisir Semarang")[0] in ("pesisir", "banjir")
    assert jenis_dari_teks("Harga beras naik") == []
    assert pengecualian("Banjir diskon besar akhir tahun") == "kiasan" and pengecualian("IHSG longsor 8 persen") == "kiasan"
    assert pengecualian("Banjir besar landa Pakistan") == "luar_negeri" and pengecualian("Banjir landa Kabupaten Bekasi") is None
    # tidak salah-buang: kata uang/diskon bersama bencana, dan negara asing bersama kabupaten Indonesia
    assert pengecualian("Banjir rendam Bekasi, bantuan Rp100 juta dari rupiah donasi warga") is None and pengecualian("Longsor di Bandung, toko beri diskon untuk korban") is None
    assert pengecualian("Gempa dirasakan di Cianjur, tim dari Jepang dan Turki bantu evakuasi") is None and pengecualian("Banjir besar landa Pakistan") == "luar_negeri"
    assert not sebut_korban("Warga dievakuasi ke posko") and sebut_pengungsian("Warga dievakuasi ke posko")
    assert sebut_korban("Dua warga tewas tertimbun") and not sebut_korban("Air naik setinggi lutut")
    assert sebut_pengungsian("Ratusan warga mengungsi") and not sebut_pengungsian("Jalan terputus")
    print("uji leksikon: ok")
