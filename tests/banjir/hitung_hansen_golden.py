"""Harness golden hitung_hansen (HH-01): Ubin palsu (lossyear dan treecover sintetis), tanpa jaringan.
Pakai:  python3 -I tests/banjir/hitung_hansen_golden.py          # cetak JSON keluaran ke stdout
Keluaran tanpa `penanda` dibekukan di tests/banjir/fixtures/hitung_hansen_golden.json SEBELUM hitung_hansen disunting;
sesudah itu keluarannya harus identik. Mode `penanda` (opsional, ditambah HH-01) dipakai uji hulu_hilir_dem."""
import json, os, sys

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(AKAR, "scripts/banjir"))
import bukti_das as B  # noqa: E402

LEBAR = B.UJUNG


def lossyear(y, x):
    """deterministik: 0 (tak hilang) di sebagian besar piksel, tahun 1..25 di sisanya"""
    return (y * 7 + x * 3) % 25 if (y // 3 + x // 5) % 3 == 0 else 0


def tutup(y, x):
    return (y * 5 + x * 11) % 100


class UbinPalsu:
    def __init__(self, lapis, atas, kiri):
        self.f = lossyear if lapis == "lossyear" else tutup

    def blok(self, y0, y1):
        return {y: bytes(self.f(y, x) for x in range(LEBAR)) for y in range(y0, y1 + 1)}


def kotak(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)]


def jalankan(**kw):
    asli = B.Ubin
    B.Ubin = UbinPalsu
    try:
        # DAS kotak 0,05 x 0,04 derajat di ubin 00N_100E (lintang -6,9..-6,86 memotong baris 27.600..27.760) dengan lubang; ubin atas=0 kiri=100
        das = B.Garis([kotak(100.2, -0.06, 100.25, -0.02), kotak(100.21, -0.05, 100.22, -0.04)])
        kons = [("K1", "sawit", B.Garis([kotak(100.22, -0.055, 100.24, -0.03)])), ("K2", "hti", B.Garis([kotak(100.2, -0.03, 100.23, -0.025)]))]
        h = B.hitung_hansen(das, kons, lambda s: None, **kw)
        d, pj, pk, titik = h[:4]
        if len(h) == 5:  # mode penanda: jumlah semua kelas harus sama dengan DAS
            kel = h[4]
            hil = {}
            for v in kel.values():
                for t, x in v.hilang.items():
                    hil[t] = hil.get(t, 0) + x
            return {"das": {"ha": d.ha, "hutan": d.hutan, "hilang": {str(t): v for t, v in d.hilang.items()}},
                    "kelas": {"n": len(kel), "ha": sum(v.ha for v in kel.values()), "hutan": sum(v.hutan for v in kel.values()),
                              "hilang": {str(t): v for t, v in hil.items()}}}
        j = lambda x: {"ha": round(x.ha, 6), "hutan": round(x.hutan, 6), "hilang": {str(t): round(v, 6) for t, v in sorted(x.hilang.items())}}
        return {"das": j(d), "jenis": {k: j(v) for k, v in sorted(pj.items())}, "konsesi": {k: j(v) for k, v in sorted(pk.items())}, "titik": titik}
    finally:
        B.Ubin = asli


if __name__ == "__main__":
    if sys.argv[1:] == ["penanda"]:  # kunci: setengah timur/barat DAS x lintang genap/ganjil, titik utara lintang -0,03 dibuang (kunci None)
        print(json.dumps(jalankan(penanda=lambda la, lo: None if la > -0.03 else f"{lo > 100.225}|{int(la * 1000) % 2}"), sort_keys=True))
    else:
        print(json.dumps(jalankan(), sort_keys=True, indent=1))
