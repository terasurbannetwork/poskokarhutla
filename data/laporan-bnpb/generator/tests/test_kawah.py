"""Pemilik 19 Des 2026 ("keluarin semua kawah"): deteksi dalam 3 km dari kawah gunung api aktif (aturan.GUNUNG_API) tidak masuk angka deck.
- satelit.hitung bawaan membuang kawah; kawah=True = perilaku website sebelum 1 Jan 2027, dipakai uji() dan selisih_kawah();
- kurangi_kawah mengoreksi berkas website hari lampau tanpa pernah di bawah 0 dan tanpa mengubah None atau hari lain.

Tanpa jaringan: CSV FIRMS sintetis lewat satelit.csv_hari tiruan.

    py -3 -m unittest discover -s data/laporan-bnpb/generator/tests -v
"""
import datetime as dt, os, sys, unittest

GEN = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, GEN)
import satelit  # noqa: E402

KEPALA = 'latitude,longitude,bright_ti4,scan,track,acq_date,acq_time,satellite,instrument,confidence,version,bright_ti5,frp,daynight\n'
D = dt.date(2026, 12, 19)
# Kalimantan Timur (bukan kawah), Semeru (Jawa Timur) dan Ibu (Maluku Utara): NOAA-20 nominal, 19 Des 05.40 UTC = 12.40 WIB
BARIS = [(-0.5, 116.8), (-8.108, 112.925), (1.494, 127.630)]


def csv_tiruan(src, u, cutoff, kunci, segar=False):
    if src != 'VIIRS_NOAA20_NRT' or u != D:
        return KEPALA
    return KEPALA + ''.join(f'{la},{lo},340,0.4,0.4,{u.isoformat()},0540,N20,VIIRS,n,2.0NRT,290,5,D\n' for la, lo in BARIS)


class Kawah(unittest.TestCase):
    def setUp(self):
        self.asli = satelit.csv_hari
        satelit.csv_hari = csv_tiruan

    def tearDown(self):
        satelit.csv_hari = self.asli

    def test_baris_kawah(self):
        r = lambda la, lo: {'latitude': str(la), 'longitude': str(lo)}
        self.assertTrue(satelit._kawah(r(-8.108, 112.925)))       # Semeru
        self.assertTrue(satelit._kawah(r(1.494, 127.630)))        # Ibu
        self.assertTrue(satelit._kawah(r(2.781, 125.420)))        # Karangetang ~1,4 km
        self.assertFalse(satelit._kawah(r(-0.5, 116.8)))          # Kaltim
        self.assertFalse(satelit._kawah(r(-8.108, 112.922 + 0.05)))   # ~5,5 km dari Semeru

    def test_hitung_buang_kawah(self):
        bersih = satelit.hitung(D, '18:00', 1, kunci='x')
        ikut = satelit.hitung(D, '18:00', 1, kunci='x', kawah=True)
        hot = lambda a, k: a['prov'].get(k, {'hot': [0]})['hot'][-1]
        self.assertEqual((hot(bersih, '64'), hot(bersih, '35'), hot(bersih, '82')), (1, 0, 0))
        self.assertEqual((hot(ikut, '64'), hot(ikut, '35'), hot(ikut, '82')), (1, 1, 1))
        luas = lambda a, k: a['prov'].get(k, {'luas': [0]})['luas'][-1]
        self.assertEqual(luas(bersih, '35'), 0)
        self.assertGreater(luas(ikut, '35'), 0)

    def test_selisih_kawah(self):
        sel = satelit.selisih_kawah(D, '18:00', 1, kunci='x')
        self.assertEqual(set(sel[D.isoformat()]), {'35', '82'})
        self.assertEqual(sel[D.isoformat()]['35']['hot'], 1)

    def test_kurangi_kawah(self):
        H = {'hari': ['2026-12-18', '2026-12-19'], 'prov': {'82': [5, 1], '64': [9, 9]}}
        P = {'hari': ['2026-12-18', '2026-12-19'], 'prov': {'82': {'luas': [10.0, None], 'belum': [3.0, 0], 'padam': [1.0, 0]}}}
        sel = {'2026-12-18': {'82': {'hot': 4, 'luas': 8.2, 'belum': 4.5}}, '2026-12-19': {'82': {'hot': 3, 'luas': 2.0}}}
        h, p = satelit.kurangi_kawah(H, sel), satelit.kurangi_kawah(P, sel)
        self.assertEqual(h['prov'], {'82': [1, 0], '64': [9, 9]})   # tak pernah di bawah 0, provinsi lain tetap
        self.assertAlmostEqual(p['prov']['82']['luas'][0], 1.8)
        self.assertIsNone(p['prov']['82']['luas'][1])             # None tetap None
        self.assertEqual(p['prov']['82']['belum'][0], 0)
        self.assertEqual(p['prov']['82']['padam'][0], 1.0)         # metrik tanpa selisih tetap
        self.assertEqual(H['prov']['82'], [5, 1])                  # masukan tidak diubah

    def test_website_bersih_tidak_dikurangi_lagi(self):
        sel = {'2026-12-18': {'82': {'hot': 4, 'luas': 8.2}}, '2026-12-19': {'82': {'hot': 1, 'luas': 2.0}}}
        H = {'versi': 6, 'hari': ['2026-12-18', '2026-12-19'], 'prov': {'82': [5, 1]}}
        self.assertEqual(satelit.kurangi_kawah(H, sel)['prov']['82'], [5, 1])
        self.assertEqual(satelit.kurangi_kawah({**H, 'versi': 5}, sel)['prov']['82'], [1, 0])
        P = {'versi': 1, 'faktor': {}, 'tanpa_kawah_dari': '2026-12-19', 'hari': H['hari'], 'prov': {'82': {'luas': [10.0, 5.0], 'belum': [0, 0], 'padam': [0, 0]}}}
        luas = satelit.kurangi_kawah(P, sel)['prov']['82']['luas']
        self.assertAlmostEqual(luas[0], 1.8); self.assertEqual(luas[1], 5.0)   # hari bersih tidak dikoreksi dua kali


if __name__ == '__main__':
    unittest.main()
