"""Paparan Situasi Banjir Sepekan 7 s.d. 13 Des 2026 (dibuat 14 Des 2026).

Mesin dan desain = deck 071226 (../../2026-12-08/banjir-longsor/buat.py). Baris diisi otomatis oleh ../../../generator/banjir_sepekan.py
dari laphar Dit. Koordalops 7 s.d. 13 Des (WA pagi 8 s.d. 14 Des), lalu dikoreksi tangan di KOREKSI setelah dicek silang ke teks WA.
WA 10 dan 13 Des dari harian/2026-12/*/wa-koordalops.txt; WA 8 Des dari bahan deck 071226; WA 9 Des dari arsip bot di Drive;
WA 11, 12, 14 Des ditempel pemilik 14 Des 2026 (disimpan utuh di bahan/). Revisi 1 = periode 6 s.d. 12 Des tanpa laphar 10 dan 11 Des.
Probabilitas dan mitigasi dari data prakiraan sistem banjir (centurisk97.id/banjir/data, diunduh 14 Des 2026) di bahan/gis.

    python buat.py          # keluaran ke Revisi N di folder ini
"""
import glob, os, sys
from datetime import date

SINI = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.abspath(os.path.join(SINI, '..', '..', '..', 'generator'))
sys.path.insert(0, GEN)
import banjir_sepekan as BS

GIS = os.path.join(SINI, 'bahan', 'gis')
WA = tuple(sorted(glob.glob(os.path.join(SINI, 'bahan', 'wa-koordalops-*.txt'))))
if not os.path.exists(os.path.join(GIS, 'status.json')):
    BS.unduh_gis(GIS)
AWAL, AKHIR = date(2026, 12, 7), date(2026, 12, 13)
M = BS.muat_mesin(SINI)
BS.isi_mesin(M, AWAL, AKHIR, WA, GIS, SINI)
M.MINGGU.update(paparan=date(2026, 12, 14), catatan_sumber='')
D = None

# ---------------------------------------------------------------- koreksi hasil generator (cek silang WA, 14 Des)
# kolom: (prov, kab, kecamatan, mulai, selesai|None, kk, jiwa, ungsi_kk, ungsi_jiwa, tinggi, kabar, kondisi)
# mulai = tanggal laphar yang pertama menulis "Kejadian Baru" untuk rangkaian itu, atau hitungan hari BPBD bila disebut di WA.
KOREKSI = {
    'Bener Meriah': dict(mulai='6 Des', ungsi_kk=27, kondisi='3 kampung masih terisolir; 5 jiwa luka ringan; ± 39 jembatan rusak berat'),
    'Aceh Singkil': dict(mulai='14 Nov', kondisi='Kec. Singkil berangsur surut, genangan 10-50 cm'),
    # 2.666 KK / 11.035 jiwa dan 18 jiwa mengungsi milik laphar 30 Nov; kejadian baru 10 Des masih pendataan
    'Kota Subulussalam': dict(kk=D, jiwa=D, ungsi_jiwa=D, kondisi='Air kembali naik; warga diimbau waspada banjir susulan'),
    'Aceh Utara': dict(mulai='6 Des', kondisi='± 1.142 rumah terendam; 619 ha sawah dan lahan pertanian terdampak'),
    # 36 jiwa mengungsi milik laporan 25 s.d. 30 Nov; WA 9 s.d. 12 Des menulis "Pengungsi: -"
    'Aceh Tengah': dict(mulai='2 Des', ungsi_jiwa=D, kondisi='Mulai surut; jalan Mendale-Bintang sudah bisa dilalui'),
    # 147 KK / 645 jiwa milik kejadian 14 Nov; kejadian baru laphar 9 Des masih pendataan
    'Aceh Barat': dict(kk=D, jiwa=D, kondisi='Air di Gp. Seumantok masih tinggi; kantor kecamatan terendam'),
    'Gayo Lues': dict(mulai='4 Des', kondisi='Berangsur surut; 6 rumah rusak berat dan 13 rusak ringan'),
    'Aceh Selatan': dict(kondisi='Mulai surut; pengungsi di Kompi Brimob Jeureuneh, Trumon Tengah'),
    'Aceh Tenggara': dict(kondisi='90 rumah terdampak; 2 jembatan dan 1 tanggul sungai rusak'),
    'Nagan Raya': dict(kondisi='Dampak masih didata'),
    # laphar 13 Des "telah surut di beberapa lokasi terdampak": belum seluruhnya surut. 162 jiwa milik laporan 24 Nov
    'Labuhanbatu Selatan': dict(mulai='4 Des', selesai=D, jiwa=D, ungsi_kk=9, kondisi='Surut di beberapa lokasi; ± 2.229 rumah terdampak'),
    'Labuhanbatu Utara': dict(mulai='3 Des', kondisi='Sebagian rumah warga masih tergenang'),
    'Mandailing Natal': dict(kondisi='± 200 rumah terdampak'),
    'Simalungun': dict(kondisi='Lokasi terdampak masih dalam penanganan'),
    'Tapanuli Tengah': dict(kondisi='14 rumah terdampak; warga mengungsi di huntara Kel. Bonalumban'),
    'Padang Pariaman': dict(kondisi='Cuaca mulai membaik; 2 rumah rusak'),
    'Kota Padang': dict(selesai='8 Des', jiwa=32, kondisi='Kerusakan masih didata'),
    # BPBD menghitung hari sejak 15 Nov (WA 1 Des "hari 16", WA 5 Des "Hari 21")
    'Rokan Hilir': dict(mulai='15 Nov', kondisi='9.113 rumah, 9 km jalan, 1.229 ha kebun terdampak'),
    # laphar 12 Des "belum surut, TMA 50-120 cm"; laphar 13 Des hanya "masih dilakukan pemantauan"
    'Pelalawan': dict(mulai='4 Des', kondisi='Masih dipantau BPBD; 2.563 rumah dan 7,4 km jalan terdampak'),
    'Siak': dict(mulai='1 Des', kondisi='Kec. Siak, Tualang, Sungai Mandau masih tergenang'),
    'Kampar': dict(kondisi='Berangsur surut; material longsor dibersihkan'),
    'Rokan Hulu': dict(mulai='6 Des', kondisi='Berangsur surut; jalan amblas di Ds. Silang Jaya belum ditangani'),
    'Kota Pekanbaru': dict(mulai='7 Des', tinggi=D, kondisi='Muka air naik 10-35 cm; ± 410 rumah terdampak'),
    'Kuantan Singingi': dict(mulai='3 Des', kondisi='Berangsur surut'),
    'Indragiri Hulu': dict(mulai='4 Des', jiwa=D, ungsi_kk=1, kondisi='Surut total; 573 rumah terdampak'),
    'Bogor': dict(mulai='10 Des', kondisi='731 rumah sempat terendam; warga sudah kembali ke rumah'),
    'Majalengka': dict(kondisi='60 rumah terdampak'),
    'Pati': dict(kondisi='Dalam penanganan dan pendataan BPBD'),
    'Kota Malang': dict(kondisi='38 rumah dan 39 titik ruas jalan terdampak'),
    'Lamongan': dict(kondisi='1 ruas jalan terdampak; tidak ada KK terdampak'),
    # dua entri terpisah di laphar 13 Des: nomor 5 (90 KK, semuanya mengungsi) dan nomor 18 (100 KK, 40-50 cm); laphar menghitungnya dua kejadian
    'Tangerang': dict(kk=190, ungsi_kk=90, kondisi='Dua kejadian: 90 KK dan 100 KK; keduanya masih tergenang'),
    'Kota Bima': dict(kondisi='Berangsur surut; ± 1.542 rumah terdampak'),
    # dua "Kejadian Baru": laphar 10 Des (115 KK, berangsur surut) dan laphar 12 Des (23 KK); baris = yang terbaru
    'Dompu': dict(mulai='12 Des', kondisi='1 jembatan dan pipa air bersih rusak; kejadian 10 Des (115 KK) berangsur surut'),
    'Bima': dict(kondisi='49 rumah dan 3 fasilitas pendidikan terdampak'),
    'Kapuas': dict(mulai='1 Des', tinggi='40-220 cm', kondisi='Debit naik sejak 6 Des di 5 kecamatan; Kec. Timpah berangsur surut'),
    # dua kejadian: laphar 8 Des (20 KK, surut) dan kejadian baru laphar 9 Des (belum surut, pendataan); baris = yang terbaru
    'Parigi Moutong': dict(mulai='9 Des', selesai=D, kk=D, jiwa=D, kabar='9 Des',
                           kondisi='Dampak masih didata; kejadian 8 Des (20 KK / 66 jiwa) sudah surut'),
    'Kota Kendari': dict(kondisi='7 ruas jalan terdampak; KK terdampak masih didata'),
    'Mamasa': dict(kondisi='15 rumah terdampak; 1 akses jalan terputus'),
}
# Purbalingga: laphar 10 Des menulis "Banjir", tetapi 50 KK / 168 jiwa, rumah rusak 3-3-6, dan status daruratnya sama dengan entri
# "Tanah Longsor" laphar 2 dan 7 Des; salah jenis di WA, jadi tidak masuk laporan banjir
BUKAN_BANJIR = {'Purbalingga'}
M.BANJIR = [r for r in M.BANJIR if r[1] not in BUKAN_BANJIR]
URUT = ['prov', 'kab', 'kec', 'mulai', 'selesai', 'kk', 'jiwa', 'ungsi_kk', 'ungsi_jiwa', 'tinggi', 'kabar', 'kondisi']
baru, sudah = [], set()
for r in sorted(M.BANJIR, key=lambda r: -int(r[10].split()[0])):   # kejadian dua baris: baris laporan terbaru dipakai
    if r[1] in sudah:
        continue
    sudah.add(r[1])
    o = dict(zip(URUT, r)); o.update(KOREKSI.get(r[1], {}))
    baru.append(tuple(o[k] for k in URUT))
assert sudah == set(KOREKSI), (set(KOREKSI) ^ sudah)
# tidak terbaca generator: nama ditulis "Padangsidumpuan" dan "Padangsidimpuan" (geo: Padang Sidempuan), dan Sijunjung ditulis "Bencana Alam"
# tanpa jenis dengan kondisi "Banjir telah surut"
baru += [('Sumatera Utara', 'Kota Padang Sidempuan', '', '9 Des', '10 Des', 50, D, D, D, D, '10 Des', '± 50 rumah terdampak'),
         ('Sumatera Barat', 'Sijunjung', '', '9 Des', '9 Des', 43, 215, D, D, D, '9 Des', '± 39 rumah terdampak')]
M.BANJIR = sorted(baru, key=lambda r: (M.KODE[r[0]], r[4] is not None, -(r[5] or 0)))
BS.multipeta(M)

# pengungsian: hanya angka yang tertulis di WA periode ini
M.UNGSI = [   # prov, kab, jenis, belum surut, KK, jiwa, keterangan, kabar
    ('Aceh', 'Aceh Utara', 'banjir', True, 30, 100, 'Lokasi belum disebut', '13 Des'),
    ('Aceh', 'Aceh Selatan', 'banjir', True, 16, 45, 'Kompi Brimob Jeureuneh, Kec. Trumon Tengah', '13 Des'),
    ('Aceh', 'Aceh Singkil', 'banjir', True, 1, 2, 'Ds. Kuta Simboling', '12 Des'),
    ('Aceh', 'Bener Meriah', 'banjir', True, 27, None, 'Lokasi belum disebut; turun dari 67 KK pada 10 Des', '13 Des'),
    ('Sumatera Utara', 'Tapanuli Tengah', 'banjir', False, 14, 35, 'Huntara Kel. Bonalumban', '13 Des'),
    ('Sumatera Utara', 'Labuhanbatu Selatan', 'banjir', True, 9, None, 'Lokasi belum disebut; naik dari 3 KK pada 10 Des', '13 Des'),
    ('Sumatera Barat', 'Padang Pariaman', 'banjir', True, 2, 5, 'Rumah kerabat', '13 Des'),
    ('Riau', 'Siak', 'banjir', True, 117, 404, 'Lokasi belum disebut', '13 Des'),
    ('Riau', 'Kota Pekanbaru', 'banjir', True, 55, 220, 'Lokasi belum disebut', '13 Des'),
    ('Riau', 'Rokan Hilir', 'banjir', True, 44, 176, 'Lokasi belum disebut', '13 Des'),
    ('Riau', 'Rokan Hulu', 'banjir', True, 14, 56, 'Lokasi belum disebut; masih didata', '7 Des'),
    ('Riau', 'Pelalawan', 'banjir', True, 14, 48, 'Lokasi belum disebut', '13 Des'),
    ('Riau', 'Indragiri Hulu', 'banjir', False, 1, None, 'Lokasi belum disebut; banjir surut total', '8 Des'),
    ('Jawa Barat', 'Bogor', 'banjir', False, 119, 140, 'Warga sudah kembali ke rumah', '13 Des'),
    ('Banten', 'Tangerang', 'banjir', True, 90, None, 'Rumah kerabat dan musala', '13 Des'),
    ('Sulawesi Barat', 'Mamasa', 'banjir', False, 20, 95, 'Lokasi belum disebut; banjir sudah surut', '13 Des'),
]
# seri harian ditulis ulang dari teks WA (seri generator membawa angka hari sebelumnya bila WA menulis "-")
M.UNGSI_HARI = {'tanggal': ['7 Des', '8 Des', '9 Des', '10 Des', '11 Des', '12 Des', '13 Des'], 'kab': {
    'Aceh Utara': [D, D, D, 100, 100, 100, 100], 'Aceh Selatan': [D, D, D, D, D, D, 45], 'Aceh Singkil': [D, D, D, D, 2, 2, D],
    'Tapanuli Tengah': [D, D, D, D, D, D, 35], 'Padang Pariaman': [D, D, D, D, D, 5, 5],
    'Siak': [238, D, 45, D, 311, 401, 404], 'Kota Pekanbaru': [D, D, D, D, 60, D, 220], 'Rokan Hilir': [160, D, D, D, 160, 176, 176],
    'Rokan Hulu': [56, D, D, D, D, D, D], 'Pelalawan': [D, 17, 26, D, 48, 48, 48], 'Bogor': [D, D, D, D, D, D, 140],
    'Mamasa': [D, D, D, D, 68, 68, 95]},
    'catatan': '"–" = laporan hari itu tidak memuat angka jiwa; Siak 9 Des tertulis 80 KK / 45 jiwa di laporan'}

# mitigasi: kab/kota belum surut dengan dampak terbesar atau genangan yang masih dilaporkan
M.MITIGASI = {
    'Bener Meriah': 'Buka akses 3 kampung terisolir; layani 27 KK pengungsi',
    'Aceh Utara': 'Layani 100 jiwa pengungsi; pantau 619 ha lahan terdampak',
    'Aceh Singkil': 'Pantau genangan 10-50 cm di Kec. Singkil',
    'Kota Subulussalam': 'Siapkan warga menghadapi banjir susulan; tuntaskan pendataan',
    'Labuhanbatu Selatan': 'Layani 9 KK pengungsi; tuntaskan pendataan 2.229 rumah',
    'Rokan Hilir': 'Layani 176 jiwa pengungsi; pantau genangan 20-40 cm',
    'Pelalawan': 'Layani 48 jiwa pengungsi; pantau muka air',
    'Siak': 'Layani 404 jiwa pengungsi di 3 kecamatan tergenang',
    'Kota Pekanbaru': 'Layani 220 jiwa pengungsi; muka air masih naik',
    'Tangerang': 'Layani 90 KK pengungsi; pantau genangan 40-50 cm',
    'Kota Bima': 'Percepat pembersihan 1.542 rumah terdampak',
    'Kapuas': 'Minta kabar terbaru 5 kecamatan; siapkan evakuasi',
}

M.N_SIAGA_MITIGASI = 9

# Distrik Kamu, Kamu Timur, Kamu Selatan, Kamu Utara (Dogiyai) ditolak gerbang kosakata deck D-10 ("kamu" = kata ganti). Gerbang tidak
# dilonggarkan: nama itu diganti "N distrik (lain)" di daftar nama kecamatan; jumlah kecamatan dan hujan tetap dihitung.
import re as _re
_muat_gis = M.muat_gis
def _muat_gis_saring():
    rows, hari, x = _muat_gis()
    for o in rows:
        for kunci in ('ka', 'ks'):
            kec = o.get(kunci) or []
            buang = [k for k in kec if _re.search(r'(?<!\w)kamu(?!\w)', k[0], _re.I)]
            if buang:
                sisa = [k for k in kec if k not in buang]
                o[kunci] = sisa + [(f'{len(buang)} distrik' + (' lain' if sisa else ''),) + tuple(buang[0][1:])]
    return rows, hari, x
M.muat_gis = _muat_gis_saring


# ---------------------------------------------------------------- tata letak panel per provinsi (pola deck 291126)
# Semua kab/kota berlabel, merah belum surut, biru sudah surut. Peta 560 pt, dua baris panel.
PETA = BS.PETA = (43.2, 102.0, 560.0, 338.0)
KANAN_PETA = PETA[0] + PETA[2]
T_PIL = 13.0
_y1, _y2, _h = 102.0, 274.0, 166.0
# 14 Des 2026: 40 kab/kota di 14 provinsi; panel terlebar untuk Sumatera Barat dan Riau (11 kab/kota). Garis penunjuk tetap tidak boleh menyilang.
SUSUN = [   # (judul panel, kode provinsi, x, y, w, h, kelompok skala)
    ('Aceh', ['11'], 43.2, _y1, 184.0, _h, 'ac'),
    ('Sumatera Utara', ['12'], 233.2, _y1, 176.0, _h, 'su'),
    ('Kalimantan Tengah dan Sulawesi', ['62', '72', '74', '76'], 415.2, _y1, 188.0, _h, 'ks'),
    ('Sumatera Barat dan Riau', ['13', '14'], 43.2, _y2, 232.0, _h, 'sr'),
    ('Jawa dan Banten', ['32', '33', '35', '36'], 281.2, _y2, 206.0, _h, 'jb'),
    ('Nusa Tenggara Barat', ['52'], 493.2, _y2, 110.0, _h, 'nt'),
]
_pts = {r[1]: M.pusat(M.KODE[r[0]], r[1]) for r in M.BANJIR}
_isi = {nm: [r for r in M.BANJIR if M.KODE[r[0]] in kode] for nm, kode, *_ in SUSUN}
assert sum(len(v) for v in _isi.values()) == len(M.BANJIR), 'ada kab/kota di luar panel'
_PAD, _PAD_KS = 0.35, 0.9   # Kalteng dan Sulawesi: titik Kendari dan Kapuas tidak mepet tepi panel
_batas = {}
for nm, kode, x, y, w, h, g in SUSUN:
    xs, ys = [_pts[r[1]][0] for r in _isi[nm]], [_pts[r[1]][1] for r in _isi[nm]]
    pad = _PAD_KS if g == 'ks' else _PAD
    bw, bh = max(max(xs) - min(xs) + 2 * pad, 1.2), max(max(ys) - min(ys) + 2 * pad, 1.2)
    _batas[nm] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(w / bw, (h - 14 - 16) / bh))   # 16 pt bawah: skala 100 km
SKALA = {g: min(60.0, *[_batas[nm][2] for nm, *_, g_ in SUSUN if g_ == g]) for g in dict.fromkeys(g_ for *_, g_ in SUSUN)}
KODE_PANEL = {nm: set(kode) for nm, kode, *_ in SUSUN}   # pemilik 23 Nov 2026: panel provinsi hanya mewarnai kab/kota provinsinya sendiri
SEMUA = sorted(M.SEMUA_PROV)
M.PANEL_BANJIR, SKALA_PANEL, _titik = [], {}, {}
GESER = {'Sumatera Utara': 16.0}   # pt, daratan digeser ke kanan supaya label pantai barat muat di laut
for nm, kode, x, y, w, h, g in SUSUN:
    s = SKALA[g]; cx, cy, _ = _batas[nm]
    lon0, la1 = cx - (w / 2 + GESER.get(nm, 0)) / s, cy + (h - 30) / s / 2 + 14 / s
    M.PANEL_BANJIR.append((nm, x, y, w, h, (lon0, la1), SEMUA)); SKALA_PANEL[nm] = s
    for r in _isi[nm]:
        lon, lat = _pts[r[1]]
        _titik[r[1]] = (x + (lon - lon0) * s, y + (la1 - lat) * s)


def lebar(kab):
    return len(kab) * 8 * 0.53 + 20


def km_skala(s):
    """Panjang batang skala: 100 km, atau 50 km bila 100 km lebih dari 70 pt."""
    km = 100 if 100 / 111 * s <= 70 else 50
    return km, km / 111 * s


def tata_label(rows, panel, titik):
    """Pola BS.tata_label_panel (Revisi 3): pil di panelnya sendiri, di celah terdekat titiknya; wilayah berwarna dihindari bila bisa."""
    from PIL import Image, ImageDraw
    x0, y0, W, H = PETA
    masker = Image.new('1', (int(W) + 1, int(H) + 1), 0); dm = ImageDraw.Draw(masker)
    larang = []
    for nm, px, py, pw, ph, (lon0, la1), _ in panel:
        s = SKALA_PANEL[nm]
        for r in [r for r in M.BANJIR if M.KODE[r[0]] in KODE_PANEL[nm]]:
            f = next((f for f in M.geo(M.KODE[r[0]]) if f['properties']['kab'] == r[1]), None)
            for poly in (M.cincin(f) if f else []):
                q = [(min(max(px + (lo - lon0) * s, px), px + pw) - x0, min(max(py + (la1 - la) * s, py), py + ph) - y0) for lo, la in poly[0]]
                if len(q) > 2:
                    dm.polygon(q, fill=1)
        larang.append((px, py, px + min(pw, len(nm) * 4.6 + 12), py + 14))                  # judul panel
        larang.append((px + pw - km_skala(s)[1] - 12, py + ph - 18, px + pw, py + ph))       # skala
    larang.append((PETA[0], _y1 + _h - 30, PETA[0] + 16, _y1 + _h))                         # panah utara (panel Aceh)
    titik_kotak = [(tx - 3, ty - 3, tx + 3, ty + 3) for tx, ty in titik.values()]   # menutup titik kab/kota lain: dihindari, tidak dilarang
    tumbuk = lambda a, b: a[0] < b[2] + 1.5 and b[0] < a[2] + 1.5 and a[1] < b[3] + 1.5 and b[1] < a[3] + 1.5
    def jangkar(x, y, lw, tx, ty):   # titik pangkal garis penunjuk, sama dengan pil()
        if x <= tx <= x + lw and y <= ty <= y + T_PIL:
            return None
        if tx < x or tx > x + lw:
            return (x if tx < x else x + lw), y + T_PIL / 2
        return tx, (y if ty < y else y + T_PIL)

    def silang(a, b, c, d):   # ruas ab dan cd berpotongan (ujung bersama tidak dihitung)
        o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0

    def tembus(a, b, k):   # ruas ab melewati kotak k (diperkecil 1 pt)
        x1, y1, x2, y2 = k[0] + 1, k[1] + 1, k[2] - 1, k[3] - 1
        if x1 <= a[0] <= x2 and y1 <= a[1] <= y2:
            return True
        tepi = [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))]
        return any(silang(a, b, c, d) for c, d in tepi)

    def ruas(kab, x, y):
        tx, ty = titik[kab]
        j = jangkar(x, y, lebar(kab), tx, ty)
        return (j, (tx, ty)) if j and abs(j[0] - tx) + abs(j[1] - ty) > 4 else None

    def taruh_satu(r, pos):
        kab, (tx, ty) = r[1], titik[r[1]]
        lw = lebar(kab)
        p = next(p for p in panel if p[1] <= tx <= p[1] + p[3] and p[2] <= ty <= p[2] + p[4])
        lain = [(k, *v) for k, v in pos.items() if k != kab]
        kotak_lain = [(x, y, x + lebar(k), y + T_PIL) for k, x, y in lain]
        ruas_lain = [g for g in (ruas(k, x, y) for k, x, y in lain) if g]
        terbaik = None
        # baris tetap berjarak seragam (bukan sembarang y): celah sempit di antara label tidak terbuang, label rapi sebaris
        for y in [p[2] + 15 + i * (T_PIL + 2.5) for i in range(int((p[4] - 15 - 4 - T_PIL) // (T_PIL + 2.5)) + 1)]:
            for x in range(int(p[1] + 3), int(p[1] + p[3] - lw - 3) + 1, 3):
                kt = (x, y, x + lw, y + T_PIL)
                if any(tumbuk(kt, b) for b in kotak_lain + larang):
                    continue
                tutup = masker.crop((int(x - x0), int(y - y0), int(kt[2] - x0), int(kt[3] - y0))).getbbox() is not None
                dx = 0 if x <= tx <= kt[2] else min(abs(x - tx), abs(kt[2] - tx))
                skor = 1.5 * dx + 1.2 * abs(y + T_PIL / 2 - ty) + (40 if tutup else 0) + 600 * sum(tumbuk(kt, b) for b in titik_kotak)
                g = ruas(kab, x, y)
                if g:   # garis sendiri menyilang garis lain atau menembus pil lain
                    skor += 5000 * sum(silang(*g, *h) for h in ruas_lain) + 3000 * sum(tembus(*g, k) for k in kotak_lain)
                skor += 3000 * sum(tembus(*h, kt) for h in ruas_lain)   # pil sendiri menutup garis label lain
                # 8 Des 2026 (pemilik: "ini jangan saling menyilang"): silang dan garis menembus pil praktis terlarang
                if terbaik is None or skor < terbaik[0]:
                    terbaik = (skor, x, y)
        if terbaik is None:
            raise SystemExit(f'label {kab} tidak mendapat tempat di panel {p[0]}')
        return round(terbaik[1], 1), round(terbaik[2], 1)

    def susun(urut):
        pos = {}
        for r in urut:
            pos[r[1]] = taruh_satu(r, pos)
        for _ in range(30):   # perbaikan: tiap label ditaruh ulang dengan label lain tetap, sampai tidak berubah
            ubah = False
            for r in urut:
                baru = taruh_satu(r, pos)
                if baru != pos[r[1]]:
                    pos[r[1]], ubah = baru, True
            if not ubah:
                break
        return pos

    def langgar(pos):
        g_ = {k: ruas(k, *v) for k, v in pos.items()}
        kotak = {k: (x, y, x + lebar(k), y + T_PIL) for k, (x, y) in pos.items()}
        pas = [f'{a} x {b}' for i, a in enumerate(pos) for b in list(pos)[i + 1:] if g_[a] and g_[b] and silang(*g_[a], *g_[b])]
        pas += [f'{a} > pil {b}' for a in pos for b in pos if a != b and g_[a] and tembus(*g_[a], kotak[b])]
        return pas

    # 8 Des 2026 (pemilik: "ini jangan saling menyilang"): garis penunjuk tidak boleh menyilang garis lain atau menembus pil lain.
    # Penempatan rakus bergantung urutan, jadi dicoba beberapa urutan (lalu acak berbenih) sampai ada yang bersih.
    import random
    acak = random.Random(8122026)
    urutan = [sorted(rows, key=lambda r: (r[4] is not None, titik[r[1]][1])), sorted(rows, key=lambda r: titik[r[1]][1]),
              sorted(rows, key=lambda r: -titik[r[1]][1]), sorted(rows, key=lambda r: titik[r[1]][0]), sorted(rows, key=lambda r: -titik[r[1]][0])]
    for _ in range(150):
        u = list(rows); acak.shuffle(u); urutan.append(u)
    terbaik = None
    for u in urutan:
        try:
            pos = susun(u)
        except SystemExit:   # urutan ini menyisakan label tanpa tempat
            continue
        pas = langgar(pos)
        # 14 Des 2026: pil yang menutup titik kab/kota (miliknya atau tetangganya) ikut dihitung, bukan hanya garis yang menyilang
        tutup = sum(tumbuk((x, y, x + lebar(k), y + T_PIL), b) for k, (x, y) in pos.items() for b in titik_kotak)
        # dari semua urutan dipilih yang garis penunjuknya paling pendek: label jauh dari kab/kotanya menyesatkan (Siak dekat Kuantan Singingi)
        garis = [ruas(k, *v) for k, v in pos.items()]
        jarak = sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) for a, b in filter(None, garis))   # kuadrat: satu garis sangat panjang dihukum
        if terbaik is None or (len(pas), tutup, jarak) < terbaik[2]:
            terbaik = (pos, pas, (len(pas), tutup, jarak))
    if terbaik is None:
        raise SystemExit('label peta banjir tidak mendapat tempat di semua urutan')
    pos, pas, nilai = terbaik
    print('label peta', M.KODE[rows[0][0]], ': silang atau tembus', nilai[0], ', titik tertutup', nilai[1])
    if pas:
        raise SystemExit(', '.join(pas) + ': garis penunjuk peta banjir menyilang atau menembus label lain (pemilik 8 Des 2026: tidak boleh)')
    return pos


# 14 Des 2026: dicari per panel (label hanya berinteraksi di panelnya sendiri), jadi tiap panel mendapat seluruh percobaan urutan
M.POS_BANJIR = {}
for _nm, *_ in SUSUN:
    M.POS_BANJIR.update(tata_label(_isi[_nm], M.PANEL_BANJIR, _titik))


def pil(k, x, y, nama, merah, titik):
    """label_peta mesin, dikecilkan (nama 8 pt, tanpa teks status; warna = status)."""
    lw, T = lebar(nama), T_PIL
    tx, ty = titik
    if x <= tx <= x + lw and y <= ty <= y + T:
        ax, ay = tx, ty
    elif tx < x or tx > x + lw:
        ax, ay = (x if tx < x else x + lw), y + T / 2
    else:
        ax, ay = tx, (y if ty < y else y + T)
    if abs(ax - tx) + abs(ay - ty) > 4:
        k.garis(ax, ay, tx, ty, M.GARIS_PANAH, 0.6)
    k.bulat(x, y, lw, T, M.PITA_MERAH if merah else M.PITA_BIRU)
    k.kotak(x + 1.8, y + 1.8, 9.4, 9.4, M.MERAH if merah else M.BIRU, bentuk=M.MSO_SHAPE.OVAL)
    k.gambar(M.ikon('peringatan' if merah else 'rumah'), x + 3.3, y + 3.3, 6.4, 6.4)
    k.teks(x + 13.5, y, lw - 14, T, [M.R(nama, 8, M.TEKS, True)], bungkus=False)
    k.kotak(tx - 2.2, ty - 2.2, 4.4, 4.4, M.PUTIH, M.TEKS, bentuk=M.MSO_SHAPE.OVAL)


def peta_banjir_panel(k, warna):
    for i, (nama, x, y, w, h, (lon0, la1), provs) in enumerate(M.PANEL_BANJIR):
        s = SKALA_PANEL[nama]
        ext = (lon0, lon0 + w / s, la1, la1 - h / s)
        png = os.path.join(SINI, 'bahan', f'peta-banjir-{i + 1}.png')
        M.gambar_peta(png, ext, (int(w * 5), int(h * 5)), {kk: v for kk, v in warna.items() if kk[0] in KODE_PANEL[nama]}, provs)
        k.bulat(x, y, w, h, M.PUTIH, M.GARIS_INSET, radius=3)
        k.gambar(png, x, y, w, h)
        # judul di pita putih: peta provinsi yang diperbesar berwarna sampai tepi atas panel
        k.bulat(x + 2, y + 2, min(w - 4, len(nama) * 4.4 + 10), 12, M.PUTIH, radius=2)
        k.teks(x + 5, y + 2, w - 10, 12, [M.R(nama, 8, M.TEKS3, True)], bungkus=False)
        km, pt = km_skala(s)   # skala per panel, kanan bawah
        k.garis(x + w - 6 - pt, y + h - 6, x + w - 6, y + h - 6, M.NAVY, 1.0)
        k.teks(x + w - 6 - max(pt, 40), y + h - 17, max(pt, 40), 10, [M.R(f'{km} km', 7, M.NAVY, True)], rata='r', bungkus=False)
    for r in M.BANJIR:
        pil(k, *M.POS_BANJIR[r[1]], r[1], not r[4], _titik[r[1]])
    x, y = PETA[0] + 5, _y1 + _h - 26   # panah utara satu kali, panel Aceh kiri bawah
    k.kotak(x + 1, y, 7, 10, M.NAVY, bentuk=M.MSO_SHAPE.ISOSCELES_TRIANGLE)
    k.teks(x - 4, y + 10, 17, 9, [M.R('U', 7, M.NAVY, True)], rata='c', bungkus=False)



def s_peta_banjir(Dk):
    """Pola mesin; kartu jumlah di bawah peta dilebarkan selebar peta baru (560 pt)."""
    belum = [r for r in M.BANJIR if not r[4]]
    s, k = Dk.slide(M.judul(f'Terdapat [{len(M.BANJIR)}] kab/kota terdampak banjir pada periode {M.periode()}; '
                            f'[{len(belum)}] kab/kota ([{M.f0(sum(r[5] or 0 for r in belum))}] KK) belum dilaporkan surut'))
    warna = {(M.KODE[r[0]], r[1]): (M.MERAH if not r[4] else M.BIRU) for r in M.BANJIR}
    peta_banjir_panel(k, warna)
    lk = (BS.PETA[2] - 5) / 2
    M.kartu(k, 43.2, 446.4, lk, len(belum), 'Belum dilaporkan surut (kab/kota)', True)
    M.kartu(k, 43.2 + lk + 5, 446.4, lk, len(M.BANJIR) - len(belum), 'Sudah dilaporkan surut (kab/kota)', False)
    return tabel_peta_banjir(k)


def tabel_peta_banjir(k):
    x, w = KANAN_PETA + 10, 916.8 - KANAN_PETA - 10
    kol = [('PROVINSI', w - 206, 'l'), ('KAB/KOTA', 46, 'c'), ('BELUM SURUT', 50, 'c'), ('KK', 48, 'c'), ('MENGUNGSI', 62, 'c')]
    baris, tot = [], [0, 0, 0, 0, 0]
    for prov in dict.fromkeys(r[0] for r in M.BANJIR):
        rs = [r for r in M.BANJIR if r[0] == prov]
        b = sum(1 for r in rs if not r[4])
        kk, uj, uk = sum(r[5] or 0 for r in rs), sum(r[8] or 0 for r in rs), sum(r[7] or 0 for r in rs if not r[8])
        tot = [tot[0] + len(rs), tot[1] + b, tot[2] + kk, tot[3] + uj, tot[4] + uk]
        baris.append(('data', [prov, len(rs), ('runs', [M.R(str(b) if b else '–', 9, M.MERAH if b else M.TEKS, True)]), M.f0(kk) if kk else '–',
                               M.ungsi_jml(uj, uk, M.TEKS) if uj or uk else '–']))
    baris.append(('total', ['Total', tot[0], tot[1], M.f0(tot[2]), M.ungsi_jml(tot[3], tot[4], M.PUTIH)]))
    M.tabel(k, x, 101, kol, baris, kepala=26, minh=22)   # kepala 2 baris: "BELUM SURUT" terbungkus, 16,6 pt terlalu sesak
    # pemilik 23 Nov 2026: catatan kaki di bawah tabel dihilangkan


def _rincian_banjir(Dk, rows, hal):
    """Pola mesin, dirapikan (pemilik 23 Nov 2026: "bagusin", "surut belum surut bisa dibikin pill"): status jadi kolom pil sendiri
    (merah Belum surut, biru Surut tanggal), kolom KECAMATAN TERDAMPAK dibuang (minggu ini tidak ada laporan yang menyebut kecamatan),
    kalimat kondisi hanya fakta tanpa mengulang status, semua baris satu baris dan setinggi sama."""
    import re
    s, k = Dk.slide(M.judul(f'L1. Rincian [{len(M.BANJIR)}] kab/kota terdampak banjir{hal}'))
    M.kepala_panel(k, 43.2, 102, 873.6, 'Banjir sepekan per kab/kota', 'banjir',
                   f'Lama = hari sejak banjir mulai sampai surut, atau sampai {M.tgl_l(M.MINGGU["akhir"])} bila belum surut')
    kol = [('KAB/KOTA', 128, 'l'), ('STATUS', 82, 'c'), ('MULAI', 40, 'c'), ('LAMA', 32, 'c'), ('KK', 46, 'c'), ('JIWA', 46, 'c'),
           ('MENGUNGSI', 72, 'c'), ('TINGGI AIR', 52, 'c'), ('KONDISI TERAKHIR', 331.6, 'l'), ('KABAR', 44, 'c')]
    ulang = re.compile(r'^(?:banjir|air)\s+(?:sudah|telah)\s+surut(?:\s+total)?\s*[;,.]?\s*|^(?:banjir|air)\s+belum\s+surut\s*[;,.]?\s*', re.I)
    baris = []
    for prov in dict.fromkeys(r[0] for r in rows):
        lanjut = any(r[0] == prov for r in M.BANJIR[:M.BANJIR.index(rows[0])])
        baris.append(('prov', prov + (' (lanjutan)' if lanjut else '')))
        for r in (r for r in rows if r[0] == prov):
            ung = ' / '.join(x for x in (f'{M.f0(r[7])} KK' if r[7] else '', f'{M.f0(r[8])} jiwa' if r[8] else '') if x) or '–'
            isi = ulang.sub('', r[11]).strip()
            isi = re.sub(r'^(?:banjir|air)\s+(?=(?:sudah\s+)?(?:mulai|berangsur))', '', isi, flags=re.I)   # "Banjir mulai surut" -> "Mulai surut"
            isi = (isi[:1].upper() + isi[1:]) if isi else '–'
            pil = ('pil', 'Belum surut' if not r[4] else f'Surut {r[4]}', not r[4], 8)
            baris.append(('data', [('runs', [M.R(r[1], 8.5, M.TEKS, True)]), pil, r[3] or '–', M.f0(M.lama(r[3], r[4])), M.f0(r[5]),
                                   M.f0(r[6]), ung, r[9] or '–', ('runs', [M.R(isi, 8, M.TEKS)]), r[10]]))
    M.tabel(k, 43.2, 140, kol, baris, bawah=500, pt=8, maks=BARIS_L1, minh=BARIS_L1)


BARIS_L1 = 18.5   # tinggi baris data L1 (pt): pil 16 pt muat, 40 kab/kota cukup tiga halaman


def s_rincian_banjir(Dk):
    """30 Nov 2026 (60 kab/kota): L1 dipecah per baris, bukan per batas provinsi, supaya tiap halaman sama penuh (pecah per provinsi
    menyisakan halaman Aceh yang 30% kosong, gerbang D-39). Jumlah halaman paling sedikit yang muat di ruang 340 pt; provinsi yang
    tersambung ke halaman berikutnya diberi kepala "(lanjutan)"."""
    import itertools
    rows = list(M.BANJIR)
    prov = [[r for r in rows if r[0] == p] for p in dict.fromkeys(r[0] for r in rows)]
    tinggi = lambda b: len(b) * BARIS_L1 + 14.4 * len({r[0] for r in b})
    bagi = None
    for n in range(1, len(prov) + 1):   # 14 Des: potong di batas provinsi, halaman paling tinggi sependek mungkin
        calon = []
        for c in itertools.combinations(range(1, len(prov)), n - 1):
            b_ = [sum(prov[a:z], []) for a, z in zip((0,) + c, c + (len(prov),))]
            if all(tinggi(b) <= 340 for b in b_):
                calon.append((max(map(tinggi, b_)), b_))
        if calon:
            bagi = min(calon, key=lambda c: c[0])[1]
            break
    for i, b in enumerate(bagi, 1):
        _rincian_banjir(Dk, b, f' ({i}/{len(bagi)})')
    return len(bagi) + UNGSI_DUA   # halaman kedua pengungsian ikut dihitung (mesin menambah 1 untuk L2)


# 8 Des 2026: 17 kab/kota mengungsi + 7 kolom harian tidak muat satu halaman; tabel perkembangan pindah ke halaman L2 (2/2)
UNGSI_DUA = int(sum(1 for r in M.UNGSI if r[2] == 'banjir') + len((M.UNGSI_HARI or {}).get('kab', {})) > 18)
T_UNGSI = 19.0 if UNGSI_DUA else 13.0   # tabel pengungsi per kab/kota
T_HARI = 25.0 if UNGSI_DUA else 13.0    # tabel perkembangan; di halaman sendiri setinggi baris L1 (ruang mati D-39 <= 25%)


def s_lampiran_ungsi(Dk, no='L2', jenis=None):
    """Pola mesin, dirapatkan: tanpa baris provinsi dan baris jenis (semua banjir), supaya tabel perkembangan muat di bawahnya."""
    U = [r for r in M.UNGSI if r[2] == 'banjir']
    t_j, t_k = sum(r[5] or 0 for r in U), sum(r[4] or 0 for r in U)
    hal = ' (1/2)' if UNGSI_DUA else ''
    s, k = Dk.slide(M.judul(f'{no}. Pengungsian sepekan di [{len(U)}] kab/kota{hal}'))
    M.kepala_panel(k, 43.2, 102, 873.6, 'Pengungsi per kab/kota', 'pengungsi',
                   'Angka dari laporan terakhir yang memuatnya; pengungsi yang sudah kembali tetap dicatat')
    kol = [('KAB/KOTA', 150, 'l'), ('PROVINSI', 112, 'l'), ('KONDISI', 100, 'c'), ('KK', 50, 'c'), ('JIWA', 56, 'c'),
           ('LOKASI PENGUNGSIAN DAN KETERANGAN', 345.6, 'l'), ('KABAR', 60, 'c')]
    baris = [('data', [('runs', [M.R(r[1], 8.5, M.TEKS, True)]), r[0], ('pil', 'Belum surut' if r[3] else 'Sudah surut', r[3], 8.6),
                       M.f0(r[4]), M.f0(r[5]), M.rt(r[6], 8), r[7]], T_UNGSI) for r in U]   # 30 Nov: 9 kab/kota, baris tetap 13 pt
    baris.append(('total', ['Jumlah', '', '', M.f0(t_k), M.f0(t_j), ('runs', [M.R('KK dan jiwa dijumlah terpisah: tidak semua kab/kota melaporkan keduanya',
                                                                                  7.5, M.PUTIH, False)]), '']))
    y2 = M.tabel(k, 43.2, 136, kol, baris, bawah=500 if UNGSI_DUA else 330, pt=8, maks=max(T_UNGSI, 18)) + 8
    if UNGSI_DUA:
        s, k = Dk.slide(M.judul(f'{no}. Pengungsian sepekan di [{len(U)}] kab/kota (2/2)'))
        y2 = 102
    hari = M.UNGSI_HARI
    tgl = hari['tanggal']
    # Nol di laporan harian = laporan tidak memuat angka pengungsi, bukan nol pengungsi: ditulis "–".
    hari['kab'] = {kab: [None if x == 0 else x for t, x in zip(tgl, v)]
                   for kab, v in hari['kab'].items()}
    M.kepala_panel(k, 43.2, y2, 873.6, 'Perkembangan jiwa mengungsi per laporan harian', 'pengungsi', hari.get('catatan'))
    lebar = (873.6 - 150 - 110) / len(tgl)
    kol2 = [('KAB/KOTA', 150, 'l')] + [(t.upper(), lebar, 'c') for t in tgl] + [('PERUBAHAN', 110, 'c')]
    b2, tot = [], [0] * len(tgl)
    for kab, v in hari['kab'].items():
        ada = [x for x in v if x is not None]
        d = ada[-1] - ada[0] if len(ada) > 1 else None
        ubah = '–' if d is None else ('tetap' if d == 0 else f'{"+" if d > 0 else "−"}{M.f0(abs(d))} jiwa')
        b2.append(('data', [kab] + [M.f0(x) for x in v] + [ubah], T_HARI))
        tot = [a + (x or 0) for a, x in zip(tot, v)]
    ada_h = [any(v[i] is not None for v in hari['kab'].values()) for i in range(len(tgl))]   # hari tanpa angka: "–", bukan 0
    b2.append(('total', ['Jumlah'] + [M.f0(x) if a else '–' for x, a in zip(tot, ada_h)] + ['']))
    M.tabel(k, 43.2, y2 + 34, kol2, b2, bawah=500, pt=8, maks=T_HARI, minh=T_HARI)


M.peta_banjir_panel, M.tabel_peta_banjir, M.s_rincian_banjir, M.s_lampiran_ungsi = peta_banjir_panel, tabel_peta_banjir, s_rincian_banjir, s_lampiran_ungsi
M.s_peta_banjir = s_peta_banjir
M._rincian_banjir = _rincian_banjir

# ---------------------------------------------------------------- slide 2: judul kolom hujan tidak terpotong, kartu tanpa garis aksen samping
_tabel, _prob = M.tabel, M.s_probabilitas
LEBAR_PROV = [118, 48, 54, 56, 98, 71.5]


def _tabel_prob(k, x, y, kol, *a, **kw):
    if kol[0][0] == 'PROVINSI' and len(kol) == 6:
        assert abs(sum(LEBAR_PROV) - sum(c[1] for c in kol)) < 0.1, 'lebar tabel provinsi berubah di mesin'
        kol = [(c[0], w, c[2]) for c, w in zip(kol, LEBAR_PROV)]
    return _tabel(k, x, y, kol, *a, **kw)


def s_probabilitas(Dk):
    slide = Dk.slide

    def slide_tanpa_aksen(*a, **kw):
        s, k = slide(*a, **kw)
        kotak = k.kotak
        k.kotak = lambda x, y, w, h, *b, **c: None if (w, h) == (3.6, 54) else kotak(x, y, w, h, *b, **c)
        return s, k
    Dk.slide, M.tabel = slide_tanpa_aksen, _tabel_prob
    try:
        return _prob(Dk)
    finally:
        Dk.slide, M.tabel = slide, _tabel


M.s_probabilitas = s_probabilitas
_rt, _mitigasi = M.rt, M.s_mitigasi


def s_mitigasi(Dk):   # keterangan Siaga dipendekkan supaya satu baris ("puncak hujan 16 Des" -> "puncak 16 Des")
    M.rt = lambda t, *a, **kw: _rt(t.replace(', puncak hujan ', ', puncak '), *a, **kw)
    try:
        return _mitigasi(Dk)
    finally:
        M.rt = _rt


M.s_mitigasi = s_mitigasi

if __name__ == '__main__':
    M.main()
