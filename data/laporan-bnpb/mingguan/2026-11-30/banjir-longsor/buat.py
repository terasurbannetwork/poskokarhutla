"""Paparan Situasi Banjir Sepekan 23 s.d. 29 Nov 2026 (dibuat 30 Nov 2026).

Mesin dan desain = deck 221126 (../../2026-11-23/banjir-longsor/buat.py, panel peta per provinsi). Baris diisi otomatis oleh
../../../generator/banjir_sepekan.py dari laphar Dit. Koordalops 23 s.d. 29 Nov (WA pagi 24 s.d. 30 Nov). WA 25 s.d. 29 Nov dari
harian/2026-11/2026-11-*/wa-koordalops.txt; WA 24 Nov dari arsip bot di Drive (Bahan WA, Selasa 24 November 2026, 0700) disalin ke
bahan/wa-koordalops-241126.txt; WA 30 Nov ditempel pemilik 30 Nov, disimpan di bahan/wa-koordalops-301126.txt. Lalu dikoreksi tangan
di KOREKSI setelah dicek silang ke teks WA. Probabilitas dan mitigasi dari data prakiraan sistem banjir (centurisk97.id/banjir/data,
diunduh 30 Nov 2026) di bahan/gis.

    python buat.py          # keluaran ke Revisi N di folder ini
"""
import os, sys
from datetime import date

SINI = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.abspath(os.path.join(SINI, '..', '..', '..', 'generator'))
sys.path.insert(0, GEN)
import banjir_sepekan as BS

GIS = os.path.join(SINI, 'bahan', 'gis')
WA = tuple(os.path.join(SINI, 'bahan', f) for f in ('wa-koordalops-241126.txt', 'wa-koordalops-301126.txt'))
if not os.path.exists(os.path.join(GIS, 'status.json')):
    BS.unduh_gis(GIS)
M = BS.muat_mesin(SINI)
BS.isi_mesin(M, date(2026, 11, 23), date(2026, 11, 29), WA, GIS, SINI)
M.MINGGU.update(paparan=date(2026, 11, 30), catatan_sumber='')
D = None
M.KODE['Sumatera Utara'] = '12'

# ---------------------------------------------------------------- koreksi hasil generator (cek silang WA, 30 Nov)
# kolom: (prov, kab, kecamatan, mulai, selesai|None, kk, jiwa, ungsi_kk, ungsi_jiwa, tinggi, kabar, kondisi)
KOREKSI = {
    'Aceh Singkil': dict(mulai='23 Nov', kondisi='Singkil 15 gampong, Simpang Kanan 4 gampong belum surut; 1 jembatan putus total'),
    'Kota Subulussalam': dict(tinggi='10-40 cm', kondisi='Sultan Daulat, Rundeng, Longkib masih tergenang; jalan nasional sudah surut'),
    'Aceh Tenggara': dict(kondisi='Mulai berangsur surut'),
    'Aceh Tengah': dict(kondisi='Genangan belum surut; jalan Desa Berawang Dewal dan jalan provinsi Kec. Bintang terputus'),
    # kejadian baru laphar 29 Nov (dampak pendataan); 2.788 jiwa milik kejadian 23 Nov yang sudah surut 24 Nov, 5 = rumah rusak
    'Aceh Selatan': dict(kk=D, jiwa=D, tinggi='5-40 cm', kondisi='Genangan di Trumon Tengah, Labuhanhaji Barat, Trumon Timur; 5 rumah rusak'),
    'Aceh Barat Daya': dict(kondisi='TRC dan damkar memantau titik terdampak; 2 warung rusak berat'),
    'Pidie Jaya': dict(kondisi='Sebagian wilayah mulai surut; tanggul sungai jebol di beberapa titik'),
    'Nagan Raya': dict(kondisi='Banjir masih menggenangi permukiman; dampak dalam pendataan'),
    'Gayo Lues': dict(kk=D, kondisi='Surut 27 Nov'),
    # laporan 28 Nov: 1.893 KK (pendataan); 162 jiwa milik laporan lama 446 KK
    'Labuhanbatu Selatan': dict(mulai='23 Nov', jiwa=D, kondisi='Sungai Barumun meluap; 1.893 rumah terdampak (pendataan)'),
    'Tapanuli Tengah': dict(kondisi='Berangsur surut; tanggul jebol mengalirkan air ke permukiman; pengungsi di huntara Bonalumban'),
    'Labuhanbatu Utara': dict(kondisi='Berangsur surut; 61 rumah terdampak'),
    'Labuhanbatu': dict(kondisi='BPBD membantu warga melintas di jalan Aek Nabara - Negeri Lama'),
    'Mandailing Natal': dict(kondisi='BPBD masih melakukan asesmen'),
    'Nias Selatan': dict(kondisi='Dalam penanganan pemerintah setempat'),
    'Tapanuli Utara': dict(kondisi='Dalam penanganan pemerintah setempat'),
    'Padang Lawas Utara': dict(kondisi='Warga sudah beraktivitas normal kembali'),
    'Kota Medan': dict(kondisi='24 jiwa yang mengungsi sudah kembali ke rumah'),
    'Lima Puluh Kota': dict(kondisi='Mulai surut; 9 jiwa mengungsi'),
    'Dharmasraya': dict(kondisi='BPBD memantau dan mendata'),
    'Padang Pariaman': dict(kondisi='Mulai surut; warga membersihkan sisa material banjir'),
    'Pesisir Selatan': dict(kondisi='Jalan ke Bengkulu sudah dapat dilalui; akses ke Sungai Penuh masih terputus'),
    'Rokan Hilir': dict(tinggi='10-35 cm', kondisi='Tinggi muka air 10-35 cm'),
    'Rokan Hulu': dict(kondisi='Berangsur surut'),
    'Kota Pekanbaru': dict(kondisi='Berangsur surut; akses jalan masih dapat dilalui'),
    'Ogan Komering Ulu': dict(kondisi='Berangsur surut; beberapa titik jalan sudah dapat dilalui'),
    'Kota Palembang': dict(kondisi='Genangan dalam pemantauan dan pendataan petugas'),
    'Bengkulu Selatan': dict(kondisi='Dalam penanganan; masih pendataan'),
    'Bandung': dict(kondisi='Berangsur surut; 56 jiwa mengungsi'),
    'Sukabumi': dict(kondisi='Area persawahan masih tergenang'),
    'Bogor': dict(kondisi='Warga membersihkan lumpur sisa banjir'),
    # kejadian baru laphar 26 Nov "dampak masih dalam pendataan"; 4 KK / 16 jiwa milik kejadian 20 Nov
    'Kota Cimahi': dict(selesai='26 Nov', kk=D, jiwa=D, kondisi='1 fasilitas umum sempat terendam'),
    'Cilacap': dict(jiwa=5055, tinggi='5-100 cm', kondisi='Bantarsari masih 0,5-1 m; 4 titik tanggul jebol; 832 rumah terdampak'),
    # laphar 29 Nov: hanya Kec. Kebasen yang surut, pendataan masih berlangsung dan 5 jiwa masih mengungsi
    'Banyumas': dict(selesai=D, jiwa=126, kondisi='Kebasen sudah surut; 1 rumah hanyut, 15 rumah rusak ringan'),
    'Pemalang': dict(kondisi='Debit sungai normal; 6 rumah, 1 jembatan terdampak'),
    'Trenggalek': dict(kondisi='Warga membersihkan lumpur di badan jalan akibat luapan Sungai Karang'),
    'Pamekasan': dict(selesai='23 Nov', kondisi='Jembatan belum dapat dilalui'),
    'Pasuruan': dict(kondisi='Akses jalan sudah dapat dilalui; sisa material dibersihkan kerja bakti'),
    'Blitar': dict(kondisi='Hulu sudah normal; hilir masih meluap, akses ke Pantai Serang belum dapat dilalui'),
    'Jember': dict(kondisi='Surut total'),
    'Klungkung': dict(kondisi='Dalam penanganan BPBD'),
    'Kota Denpasar': dict(kondisi='Berangsur surut'),
    'Bima': dict(kondisi='Air belum surut; 30 rumah terdampak (pendataan)'),
    'Kapuas Hulu': dict(tinggi='30 cm', kondisi='Berangsur surut; genangan masih di beberapa titik'),
    'Sintang': dict(kondisi='BPBD masih mendata di lokasi kejadian'),
    'Melawi': dict(kondisi='Debit air kembali naik 26 Nov sore'),
    'Landak': dict(kondisi='Berangsur surut'),
    'Sambas': dict(kondisi='Sebagian warga terisolasi; akses jalan tidak dapat dilalui; air berpotensi naik'),
    'Mahakam Ulu': dict(kondisi='Dalam penanganan'),
    'Nunukan': dict(kondisi='Tim gabungan membersihkan sisa endapan lumpur'),
}
URUT = ['prov', 'kab', 'kec', 'mulai', 'selesai', 'kk', 'jiwa', 'ungsi_kk', 'ungsi_jiwa', 'tinggi', 'kabar', 'kondisi']
baru, sudah = [], set()
for r in M.BANJIR:
    if r[1] in sudah:   # kejadian yang dilaporkan dua kali (pengkinian dan entri baru): baris laporan terbaru dipakai
        continue
    sudah.add(r[1])
    o = dict(zip(URUT, r)); o.update(KOREKSI.get(r[1], {}))
    baru.append(tuple(o[k] for k in URUT))
# tidak terbaca peta: laphar 25 Nov menulis "Kab. Singkawang" (geo "Kota Singkawang"); kejadian mulai laphar 20 Nov
baru += [('Kalimantan Barat', 'Kota Singkawang', '', '20 Nov', D, 85, D, D, D, '5-30 cm', '25 Nov',
          'Genangan 5-30 cm; 85 rumah terdampak; 1 tanggul jebol')]
M.BANJIR = sorted(baru, key=lambda r: (M.KODE[r[0]], r[4] is not None, -(r[5] or 0)))
BS.multipeta(M)

# pengungsian: Subulussalam dicatat dua kali (laporan 29 Nov dipakai); keterangan lokasi yang terpotong dirapikan
_u, _s = [], set()
for u in M.UNGSI:
    if u[1] in _s:
        continue
    _s.add(u[1])
    ket = {'Aceh Tengah': 'Lokasi belum disebut', 'Lima Puluh Kota': 'Nagari Kurai',
           'Tapanuli Tengah': 'Huntara Kelurahan Bonalumban'}.get(u[1], u[6])
    if u[1] == 'Banyumas':   # banjir belum dinyatakan surut seluruhnya; 1 KK / 5 jiwa masih di rumah saudara (laphar 29 Nov)
        u = (u[0], u[1], u[2], True, 1, 5, u[6], u[7]); ket = 'Rumah saudara'
    _u.append(u[:6] + (ket, u[7]))
M.UNGSI = _u
M.UNGSI_HARI['catatan'] = '"–" = laporan hari itu tidak memuat angka pengungsi'

# mitigasi: kab/kota belum surut dengan dampak terbesar atau genangan yang masih dilaporkan (panel kiri muat 18 baris)
M.MITIGASI = {   # 30 Nov: 12 baris satu baris supaya 2 Awas di bawahnya tidak terpotong
    'Kapuas Hulu': 'Pantau genangan 30 cm; tuntaskan pendataan 11.494 KK',
    'Cilacap': 'Layani 471 jiwa pengungsi; tutup 4 titik tanggul jebol',
    'Rokan Hilir': 'Pantau genangan 10-35 cm; siapkan evakuasi bila air naik',
    'Aceh Singkil': 'Pantau 20 gampong belum surut; pulihkan jembatan putus',
    'Kota Subulussalam': 'Layani 18 jiwa pengungsi; pantau genangan di 3 kecamatan',
    'Labuhanbatu Selatan': 'Pantau luapan Sungai Barumun; data 1.893 rumah',
    'Tapanuli Tengah': 'Layani 238 jiwa pengungsi di huntara; tutup tanggul jebol',
    'Bandung': 'Layani 56 jiwa pengungsi; pantau wilayah belum surut',
    'Aceh Selatan': 'Layani 35 jiwa pengungsi di Kompi Brimob',
    'Aceh Tengah': 'Layani 36 jiwa pengungsi; buka akses jalan terputus',
    'Sambas': 'Buka akses ke warga terisolasi; pantau kenaikan air',
    'Melawi': 'Pantau debit air yang kembali naik; siapkan evakuasi',
}

M.N_SIAGA_MITIGASI = 9


# ---------------------------------------------------------------- tata letak panel per provinsi (pola deck 221126)
# Pemilik 23 Nov 2026 ("coba bikin semuanya ada di peta"): semua 46 kab/kota berlabel, merah belum surut, biru sudah surut.
# Supaya muat: peta dilebarkan 418 -> 560 pt, pil hanya nama (8 pt, warna = status), tabel per kab/kota diganti rekap per provinsi
# yang ramping di kanan (rincian per kab/kota di L1).
# Pemilik 23 Nov 2026 (Revisi 4 berkolom ditolak, "lebih suka yang sebelumnya"): Sumatera dipecah per provinsi supaya tidak padat;
# label tetap dicari di dekat titiknya seperti Revisi 3. Panel Sumatera berbagi satu skala (lebih besar), panel Jawa dan Nusa Tenggara
# Barat serta Kalimantan Barat berbagi skala lain; tiap panel memuat skala 100 km sendiri.
PETA = BS.PETA = (43.2, 102.0, 560.0, 338.0)
KANAN_PETA = PETA[0] + PETA[2]
T_PIL = 13.0
_y1, _y2, _h = 102.0, 274.0, 166.0
SUSUN = [   # (judul panel, kode provinsi, x, y, w, h, kelompok skala)
    ('Aceh', ['11'], 43.2, _y1, 196.0, _h, 'sum'),
    ('Sumatera Utara', ['12'], 245.2, _y1, 194.0, _h, 'sum'),
    # 30 Nov 2026 (pemilik: panel Jawa "kepenuhan", lalu "untuk jawa bikin panel sendiri aja"): panel Sumatera baris bawah
    # dirampingkan (5, 3, dan 3 kab/kota, skala sendiri supaya Aceh dan Sumatera Utara tidak ikut mengecil), Jawa dapat panel
    # sendiri, Bali dan NTB panel kecil di sebelahnya; Kalimantan pindah ke kanan atas.
    # Sumatera Barat dan Riau bertetangga (8 kab/kota) digabung satu panel supaya Jawa (17 kab/kota) dapat 220 pt.
    ('Sumatera Barat dan Riau', ['13', '14'], 43.2, _y2, 140.0, _h, 'sbr'),
    ('Bengkulu dan Sumsel', ['16', '17'], 189.2, _y2, 100.0, _h, 'bks'),
    ('Jawa', ['31', '32', '33', '34', '35', '36'], 295.2, _y2, 220.0, _h, 'jawa'),
    ('Bali dan NTB', ['51', '52', '53'], 521.2, _y2, 82.0, _h, 'bali'),
    ('Kalimantan', ['61', '64', '65'], 445.2, _y1, 158.0, _h, 'lain'),
]
_pts = {r[1]: M.pusat(M.KODE[r[0]], r[1]) for r in M.BANJIR}
_isi = {nm: [r for r in M.BANJIR if M.KODE[r[0]] in kode] for nm, kode, *_ in SUSUN}
assert sum(len(v) for v in _isi.values()) == len(M.BANJIR), 'ada kab/kota di luar panel'
_PAD = 0.35
_batas = {}
for nm, kode, x, y, w, h, g in SUSUN:
    xs, ys = [_pts[r[1]][0] for r in _isi[nm]], [_pts[r[1]][1] for r in _isi[nm]]
    bw, bh = max(max(xs) - min(xs) + 2 * _PAD, 1.2), max(max(ys) - min(ys) + 2 * _PAD, 1.2)
    _batas[nm] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(w / bw, (h - 14 - 16) / bh))   # 16 pt bawah: skala 100 km
SKALA = {g: min(60.0, *[_batas[nm][2] for nm, *_, g_ in SUSUN if g_ == g]) for g in dict.fromkeys(g_ for *_, g_ in SUSUN)}
KODE_PANEL = {nm: set(kode) for nm, kode, *_ in SUSUN}   # pemilik 23 Nov 2026: panel provinsi hanya mewarnai kab/kota provinsinya sendiri
SEMUA = sorted(M.SEMUA_PROV)
M.PANEL_BANJIR, SKALA_PANEL, _titik = [], {}, {}
for nm, kode, x, y, w, h, g in SUSUN:
    s = SKALA[g]; cx, cy, _ = _batas[nm]
    lon0, la1 = cx - w / s / 2, cy + (h - 30) / s / 2 + 14 / s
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
                skor = 1.5 * dx + 1.2 * abs(y + T_PIL / 2 - ty) + (40 if tutup else 0) + 120 * sum(tumbuk(kt, b) for b in titik_kotak)
                g = ruas(kab, x, y)
                if g:   # garis sendiri menyilang garis lain atau menembus pil lain
                    skor += 70 * sum(silang(*g, *h) for h in ruas_lain) + 50 * sum(tembus(*g, k) for k in kotak_lain)
                skor += 50 * sum(tembus(*h, kt) for h in ruas_lain)   # pil sendiri menutup garis label lain
                if terbaik is None or skor < terbaik[0]:
                    terbaik = (skor, x, y)
        if terbaik is None:
            raise SystemExit(f'label {kab} tidak mendapat tempat di panel {p[0]}')
        return round(terbaik[1], 1), round(terbaik[2], 1)

    urut = sorted(rows, key=lambda r: (r[4] is not None, titik[r[1]][1]))   # belum surut dulu
    pos = {}
    for r in urut:
        pos[r[1]] = taruh_satu(r, pos)
    for _ in range(6):   # perbaikan: tiap label ditaruh ulang dengan label lain tetap, sampai tidak berubah
        ubah = False
        for r in urut:
            baru = taruh_satu(r, pos)
            if baru != pos[r[1]]:
                pos[r[1]], ubah = baru, True
        if not ubah:
            break
    g_ = {k: ruas(k, *v) for k, v in pos.items()}
    n = sum(silang(*g_[a], *g_[b]) for i, a in enumerate(pos) for b in list(pos)[i + 1:] if g_[a] and g_[b])
    if n:
        print(f'PERINGATAN {n} garis penunjuk peta banjir masih menyilang', file=sys.stderr)
    return pos


M.POS_BANJIR = tata_label(M.BANJIR, M.PANEL_BANJIR, _titik)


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
    kol = [('PROVINSI', w - 206, 'l'), ('KAB/KOTA', 46, 'c'), ('BELUM SURUT', 50, 'c'), ('KK', 56, 'c'), ('MENGUNGSI', 54, 'c')]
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


BARIS_L1 = 20.0   # tinggi baris data L1 (pt): pil 16 pt terbaca, semua baris setinggi sama


def s_rincian_banjir(Dk):
    """30 Nov 2026 (60 kab/kota): L1 dipecah per baris, bukan per batas provinsi, supaya tiap halaman sama penuh (pecah per provinsi
    menyisakan halaman Aceh yang 30% kosong, gerbang D-39). Jumlah halaman paling sedikit yang muat di ruang 340 pt; provinsi yang
    tersambung ke halaman berikutnya diberi kepala "(lanjutan)"."""
    import math
    rows = list(M.BANJIR)
    for n in range(1, len(rows) + 1):
        per = math.ceil(len(rows) / n)
        bagi = [rows[i:i + per] for i in range(0, len(rows), per)]
        if all(len(b) * BARIS_L1 + 14.4 * len({r[0] for r in b}) <= 340 for b in bagi):
            break
    for i, b in enumerate(bagi, 1):
        _rincian_banjir(Dk, b, f' ({i}/{len(bagi)})')
    return len(bagi)


def s_lampiran_ungsi(Dk, no='L2', jenis=None):
    """Pola mesin, dirapatkan: tanpa baris provinsi dan baris jenis (semua banjir), supaya tabel perkembangan muat di bawahnya."""
    U = [r for r in M.UNGSI if r[2] == 'banjir']
    t_j, t_k = sum(r[5] or 0 for r in U), sum(r[4] or 0 for r in U)
    s, k = Dk.slide(M.judul(f'{no}. Pengungsian sepekan di [{len(U)}] kab/kota'))
    M.kepala_panel(k, 43.2, 102, 873.6, 'Pengungsi per kab/kota', 'pengungsi',
                   'Angka dari laporan terakhir yang memuatnya; pengungsi yang sudah kembali tetap dicatat')
    kol = [('KAB/KOTA', 150, 'l'), ('PROVINSI', 112, 'l'), ('KONDISI', 100, 'c'), ('KK', 50, 'c'), ('JIWA', 56, 'c'),
           ('LOKASI PENGUNGSIAN DAN KETERANGAN', 345.6, 'l'), ('KABAR', 60, 'c')]
    baris = [('data', [('runs', [M.R(r[1], 8.5, M.TEKS, True)]), r[0], ('pil', 'Belum surut' if r[3] else 'Sudah surut', r[3], 8.6),
                       M.f0(r[4]), M.f0(r[5]), M.rt(r[6], 8), r[7]], 13.0) for r in U]   # 30 Nov: 9 kab/kota, baris tetap 13 pt
    baris.append(('total', ['Jumlah', '', '', M.f0(t_k), M.f0(t_j), ('runs', [M.R('KK dan jiwa dijumlah terpisah: tidak semua kab/kota melaporkan keduanya',
                                                                                  7.5, M.PUTIH, False)]), '']))
    y2 = M.tabel(k, 43.2, 136, kol, baris, bawah=330, pt=8) + 8
    hari = M.UNGSI_HARI
    tgl = hari['tanggal']
    # Aceh Selatan 24 Nov (245 jiwa) milik kejadian 23 Nov yang sudah surut; kejadian baru 29 Nov (35 jiwa) tidak dibandingkan dengannya.
    # Nol di laporan harian = laporan tidak memuat angka pengungsi, bukan nol pengungsi: ditulis "–".
    hari['kab'] = {kab: [None if (x == 0 or (kab == 'Aceh Selatan' and t < '29')) else x for t, x in zip(tgl, v)]
                   for kab, v in hari['kab'].items()}
    M.kepala_panel(k, 43.2, y2, 873.6, 'Perkembangan jiwa mengungsi per laporan harian', 'pengungsi', hari.get('catatan'))
    lebar = (873.6 - 150 - 110) / len(tgl)
    kol2 = [('KAB/KOTA', 150, 'l')] + [(t.upper(), lebar, 'c') for t in tgl] + [('PERUBAHAN', 110, 'c')]
    b2, tot = [], [0] * len(tgl)
    for kab, v in hari['kab'].items():
        ada = [x for x in v if x is not None]
        d = ada[-1] - ada[0] if len(ada) > 1 else None
        ubah = '–' if d is None else ('tetap' if d == 0 else f'{"+" if d > 0 else "−"}{M.f0(abs(d))} jiwa')
        b2.append(('data', [kab] + [M.f0(x) for x in v] + [ubah], 13.5))
        tot = [a + (x or 0) for a, x in zip(tot, v)]
    ada_h = [any(v[i] is not None for v in hari['kab'].values()) for i in range(len(tgl))]   # hari tanpa angka: "–", bukan 0
    b2.append(('total', ['Jumlah'] + [M.f0(x) if a else '–' for x, a in zip(tot, ada_h)] + ['']))
    M.tabel(k, 43.2, y2 + 34, kol2, b2, bawah=500, pt=8, maks=13, minh=11)


M.peta_banjir_panel, M.tabel_peta_banjir, M.s_rincian_banjir, M.s_lampiran_ungsi = peta_banjir_panel, tabel_peta_banjir, s_rincian_banjir, s_lampiran_ungsi
M.s_peta_banjir = s_peta_banjir
M._rincian_banjir = _rincian_banjir

if __name__ == '__main__':
    M.main()
