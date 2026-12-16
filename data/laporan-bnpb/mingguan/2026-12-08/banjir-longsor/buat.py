"""Paparan Situasi Banjir Sepekan 1 s.d. 7 Des 2026 (dibuat 8 Des 2026).

Mesin dan desain = deck 291126 (../../2026-11-30/banjir-longsor/buat.py, panel peta per provinsi). Baris diisi otomatis oleh
../../../generator/banjir_sepekan.py dari laphar Dit. Koordalops 1 s.d. 7 Des (WA pagi 2 s.d. 8 Des). WA 2 dan 4 Des dari
harian/2026-12/2026-12-0*/wa-koordalops.txt; WA 1, 3, 5, 6, 7, 8 Des dari arsip bot di Drive (Bot WA Centurisk97/Bahan WA, berkas
Koordalops sekitar pukul 07.00) disalin ke bahan/wa-koordalops-ddmmyy.txt; WA 24 Nov (riwayat tanggal mulai) dari bahan deck 291126.
Lalu dikoreksi tangan di KOREKSI setelah dicek silang ke teks WA. Probabilitas dan mitigasi dari data prakiraan sistem banjir
(centurisk97.id/banjir/data, diunduh 8 Des 2026) di bahan/gis.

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
M = BS.muat_mesin(SINI)
BS.isi_mesin(M, date(2026, 12, 1), date(2026, 12, 7), WA, GIS, SINI)
M.MINGGU.update(paparan=date(2026, 12, 8), catatan_sumber='')
D = None

# ---------------------------------------------------------------- koreksi hasil generator (cek silang WA, 8 Des)
# kolom: (prov, kab, kecamatan, mulai, selesai|None, kk, jiwa, ungsi_kk, ungsi_jiwa, tinggi, kabar, kondisi)
KOREKSI = {
    # laphar 4 Des: kejadian baru, dampak pendataan; 8.608 KK / 32.272 jiwa dan 40 pengungsi milik kejadian 11 Nov
    'Pidie Jaya': dict(kk=D, jiwa=D, ungsi_jiwa=D, kondisi='Hujan sudah reda, air perlahan surut; dampak masih didata'),
    'Bener Meriah': dict(ungsi_kk=54, kondisi='Banjir dan longsor; 5 jiwa luka; 54 KK mengungsi mandiri di Timang Gajah'),
    'Aceh Tengah': dict(kondisi='Sebagian akses jalan sudah tertangani; Kp. Gewat belum tertangani'),
    'Gayo Lues': dict(kondisi='Air berangsur surut; longsor masih ditangani'),
    'Aceh Singkil': dict(mulai='23 Nov', kondisi='Beberapa kecamatan sudah surut'),
    # laphar 7 Des: surut kecuali Kec. Langkahan, jadi belum dinyatakan surut seluruhnya
    'Aceh Utara': dict(selesai=D, tinggi='30-50 cm', kondisi='Surut kecuali Kec. Langkahan; warga membersihkan rumah'),
    'Bireuen': dict(selesai='4 Des', kondisi='Air surut dari permukiman; aliran sungai sudah normal'),
    'Aceh Selatan': dict(kondisi='Pengungsi sudah kembali ke rumah'),
    # laphar 4 Des: 2.229 KK; 162 jiwa milik laporan 25 Nov
    'Labuhanbatu Selatan': dict(jiwa=D, ungsi_kk=6, kondisi='2.229 rumah terdampak; 6 KK mengungsi mandiri ke PAUD dan balai dusun'),
    'Asahan': dict(kondisi='Genangan berangsur surut bila hujan tidak turun lagi'),
    'Tapanuli Tengah': dict(kondisi='Kec. Barus berangsur surut; pengungsi di huntara Bonalumban'),
    'Langkat': dict(kondisi='Air turun ke 30-80 cm; dalam penanganan pemerintah setempat'),
    # dua kejadian: 28 Nov (pengkinian 1 Des, 285 KK) dan kejadian baru laphar 3 Des (71 KK); baris laporan terbaru dipakai
    'Labuhanbatu Utara': dict(mulai='28 Nov', kk=285, tinggi='50-100 cm', kabar='3 Des',
                              kondisi='Aek Natas masih 50-100 cm; kejadian baru 3 Des 71 rumah terdampak'),
    'Padang Lawas': dict(kondisi='Sebagian besar rumah yang terendam mulai surut'),
    'Deli Serdang': dict(kondisi='Dalam penanganan pemerintah setempat'),
    'Simalungun': dict(kondisi='Dalam penanganan pemerintah setempat dan masyarakat'),
    'Mandailing Natal': dict(kondisi='Berangsur surut; hujan mulai reda'),
    'Labuhanbatu': dict(kondisi='8 rumah masih terendam; sebagian mulai surut'),
    'Kota Binjai': dict(kondisi='Warga sudah beraktivitas normal'),
    'Kota Medan': dict(kondisi='55 jiwa yang mengungsi sudah kembali ke rumah'),
    'Kota Tebing Tinggi': dict(kondisi='Surut total'),
    'Serdang Bedagai': dict(kondisi='Surut total'),
    'Padang Lawas Utara': dict(kondisi='Dalam penanganan pemerintah setempat'),
    'Samosir': dict(kondisi='Surut di lokasi terdampak'),
    'Dharmasraya': dict(kondisi='Sungai Dareh berangsur surut; Taratak Tinggi masih 50-80 cm'),
    'Rokan Hilir': dict(kondisi='Genangan stabil 20-45 cm; MCK dan listrik pengungsi diperiksa'),
    'Siak': dict(kondisi='Genangan stabil 30 cm'),
    # laphar 6 Des: 716 KK (pendataan), 1 KK mengungsi; 40 jiwa tidak ada di laporan
    'Indragiri Hulu': dict(jiwa=D, ungsi_kk=1, kondisi='Genangan stabil 20-60 cm, air masih bisa naik; 573 rumah terdampak'),
    'Kampar': dict(kondisi='Air berangsur surut; material longsor dibersihkan'),
    'Pelalawan': dict(kondisi='Hari ketiga belum surut'),
    'Rokan Hulu': dict(kondisi='Berangsur surut; jalan amblas di Ds. Silang Jaya belum ditangani'),
    'Kota Pekanbaru': dict(kondisi='Berangsur surut perlahan'),
    'Kuantan Singingi': dict(kondisi='Berangsur surut'),
    'Kerinci': dict(kondisi='Material sisa banjir dibersihkan'),
    'Kota Jambi': dict(kondisi='Surut'),
    'Kota Palembang': dict(kondisi='Genangan di sejumlah titik dalam pemantauan dan pendataan'),
    'Bengkulu Tengah': dict(kondisi='Berangsur surut; material longsor dibersihkan, jalan normal'),
    'Kepahiang': dict(kondisi='Dalam penanganan; 6 jiwa mengungsi'),
    'Lebong': dict(kondisi='5 jiwa yang mengungsi sudah kembali ke rumah'),
    'Bengkulu Utara': dict(kondisi='Surut'),
    'Seluma': dict(kondisi='Jembatan dan jalan masih diperbaiki'),
    'Subang': dict(kondisi='Surut'),
    # laphar 2 Des: kejadian baru, dampak pendataan; 4 KK / 16 jiwa milik kejadian 20 Nov
    'Kota Cimahi': dict(selesai='2 Des', kk=D, jiwa=D, kondisi='1 fasilitas pendidikan sempat terendam'),
    'Kota Malang': dict(selesai='2 Des', kondisi='Genangan surut total'),
    'Dompu': dict(kondisi='Surut'),
    'Sambas': dict(kondisi='Hujan masih turun; genangan 30-136 cm'),
    'Kapuas': dict(tinggi='40-220 cm', kondisi='Debit naik sejak 6 Des di 5 kecamatan (hingga 220 cm); Timpah berangsur surut'),
    'Murung Raya': dict(kondisi='Berangsur surut; air tidak lagi merendam rumah'),
    'Barito Utara': dict(kondisi='Muka air naik sekitar 60 cm; air masuk badan jalan'),
    'Kotabaru': dict(kondisi='Hujan berhenti; genangan mulai surut'),
    'Parigi Moutong': dict(kondisi='Belum surut; tanggul jebol sudah ditangani 4 ekskavator'),
}
URUT = ['prov', 'kab', 'kec', 'mulai', 'selesai', 'kk', 'jiwa', 'ungsi_kk', 'ungsi_jiwa', 'tinggi', 'kabar', 'kondisi']
baru, sudah = [], set()
for r in sorted(M.BANJIR, key=lambda r: -int(r[10].split()[0])):   # kejadian dua baris: baris laporan terbaru dipakai
    if r[1] in sudah:
        continue
    sudah.add(r[1])
    o = dict(zip(URUT, r)); o.update(KOREKSI.get(r[1], {}))
    baru.append(tuple(o[k] for k in URUT))
assert sudah >= set(KOREKSI), set(KOREKSI) - sudah
# tidak terbaca peta: laphar 3 Des menulis "Kabupaten Meranti" (geo "Kepulauan Meranti")
baru += [('Riau', 'Kepulauan Meranti', '', '3 Des', D, D, D, D, D, D, '3 Des',
          'Genangan turun sekitar 5 cm; 1 kantor desa dan 1 km jalan terdampak')]
M.BANJIR = sorted(baru, key=lambda r: (M.KODE[r[0]], r[4] is not None, -(r[5] or 0)))
BS.multipeta(M)

# pengungsian: keterangan lokasi yang terpotong dirapikan; Pidie Jaya (40 jiwa milik kejadian 11 Nov) dibuang
_LOK = {'Aceh Selatan': 'Rumah masing-masing', 'Kota Pekanbaru': 'Lokasi belum disebut', 'Aceh Singkil': 'Rumah saudara',
        'Lebong': 'Rumah saudara', 'Tapanuli Tengah': 'Huntara Kelurahan Bonalumban', 'Bener Meriah': 'Mandiri di Kec. Timang Gajah'}
_u = []
for u in M.UNGSI:
    if u[1] == 'Pidie Jaya':
        continue
    ket = _LOK.get(u[1])
    if ket:
        ket += '' if u[3] else '; sudah kembali ke rumah'
    _u.append(u[:6] + (ket or u[6], u[7]))
# pengungsi yang dilaporkan hanya dalam KK (tanpa seri jiwa harian)
_u += [('Aceh', 'Bener Meriah', 'banjir', True, 54, None, 'Mandiri di Kec. Timang Gajah', '7 Des'),
       ('Sumatera Utara', 'Labuhanbatu Selatan', 'banjir', True, 6, None, 'Mandiri ke PAUD, balai dusun, rumah kerabat', '4 Des'),
       ('Riau', 'Indragiri Hulu', 'banjir', True, 1, None, 'Lokasi belum disebut', '6 Des')]
M.UNGSI = sorted(_u, key=lambda r: (M.KODE[r[0]], -(r[5] or 0)))
M.UNGSI_HARI['kab'].pop('Pidie Jaya', None)
M.UNGSI_HARI['catatan'] = '"–" = laporan hari itu tidak memuat angka pengungsi'

# mitigasi: kab/kota belum surut dengan dampak terbesar atau genangan yang masih dilaporkan
M.MITIGASI = {
    'Bener Meriah': 'Layani 54 KK pengungsi mandiri; tangani longsor dan 5 korban luka',
    'Kapuas': 'Pantau kenaikan debit di 5 kecamatan; siapkan evakuasi',
    'Rokan Hilir': 'Layani 160 jiwa pengungsi; pantau genangan 20-45 cm',
    'Siak': 'Layani 238 jiwa pengungsi; pantau genangan 30 cm',
    'Kota Pekanbaru': 'Layani 560 jiwa pengungsi; pantau genangan sisa',
    'Langkat': 'Layani 498 jiwa pengungsi; pantau genangan 30-80 cm',
    'Labuhanbatu Selatan': 'Tuntaskan pendataan 2.229 rumah; layani 6 KK pengungsi',
    'Sambas': 'Pantau genangan 30-136 cm; siapkan evakuasi bila air naik',
    'Indragiri Hulu': 'Pantau genangan 20-60 cm; siapkan evakuasi bila air naik',
    'Aceh Utara': 'Pantau genangan di Kec. Langkahan; bantu pembersihan rumah',
    'Labuhanbatu Utara': 'Pantau genangan di Aek Natas; buka akses jalan terputus',
    'Tapanuli Tengah': 'Layani 238 jiwa pengungsi di huntara',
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
# 8 Des 2026 (pemilik: garis penunjuk Sumut "jangan saling menyilang"): 16 kab/kota Sumut tidak muat di panel 166 pt tanpa silang,
# jadi Sumut dapat panel setinggi peta di tengah; Aceh dan Sumbar-Riau bertumpuk di kiri, panel lain bertumpuk di kanan.
SUSUN = [   # (judul panel, kode provinsi, x, y, w, h, kelompok skala)
    ('Aceh', ['11'], 43.2, _y1, 166.0, _h, 'sum'),
    ('Sumatera Barat dan Riau', ['13', '14'], 43.2, _y2, 166.0, _h, 'sbr'),
    ('Sumatera Utara', ['12'], 215.2, _y1, 210.0, 338.0, 'sum'),
    ('Kalimantan', ['61', '62', '63'], 431.2, _y1, 172.0, 90.0, 'kal'),
    ('Jambi, Bengkulu, Sumsel', ['15', '16', '17'], 431.2, 198.0, 172.0, 150.0, 'bks'),
    ('Jawa, NTB, Sulawesi Tengah', ['32', '35', '52', '72'], 431.2, 354.0, 172.0, 86.0, 'jawa'),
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
    for _ in range(40):
        u = list(rows); acak.shuffle(u); urutan.append(u)
    terbaik = None
    for u in urutan:
        try:
            pos = susun(u)
        except SystemExit:   # urutan ini menyisakan label tanpa tempat
            continue
        pas = langgar(pos)
        if terbaik is None or len(pas) < len(terbaik[1]):
            terbaik = (pos, pas)
        if not pas:
            break
    if terbaik is None:
        raise SystemExit('label peta banjir tidak mendapat tempat di semua urutan')
    pos, pas = terbaik
    if pas:
        raise SystemExit(', '.join(pas) + ': garis penunjuk peta banjir menyilang atau menembus label lain (pemilik 8 Des 2026: tidak boleh)')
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
    return len(bagi) + UNGSI_DUA   # halaman kedua pengungsian ikut dihitung (mesin menambah 1 untuk L2)


# 8 Des 2026: 17 kab/kota mengungsi + 7 kolom harian tidak muat satu halaman; tabel perkembangan pindah ke halaman L2 (2/2)
UNGSI_DUA = int(sum(1 for r in M.UNGSI if r[2] == 'banjir') + len((M.UNGSI_HARI or {}).get('kab', {})) > 18)
T_UNGSI = 13.0                          # tabel pengungsi per kab/kota
T_HARI = 20.0 if UNGSI_DUA else 13.0    # tabel perkembangan; di halaman sendiri setinggi baris L1 (ruang mati D-39 <= 25%)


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
    y2 = M.tabel(k, 43.2, 136, kol, baris, bawah=500 if UNGSI_DUA else 330, pt=8) + 8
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

if __name__ == '__main__':
    M.main()
