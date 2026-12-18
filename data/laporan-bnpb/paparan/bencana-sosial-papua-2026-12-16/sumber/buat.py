"""Paparan Penanganan Bencana Sosial di Tanah Papua 161226, bahan Kepala BNPB untuk dua rapat koordinasi 16 Desember 2026.

  python buat.py "<folder keluaran>" [--per-topik] [--tanpa-pdf]

Susunan bawaan per rapat: 01 Situasi (4-5), 02 Papua Tengah untuk Rakor Mimika 08.00 WIT (7-9), 03 Papua dan Papua Pegunungan untuk Rakor Jayapura 19.20 WIT (11-14).
--per-topik: 01 Situasi dan Dampak (4-5), 02 Kebutuhan dan Bantuan Pengungsi (7-12, dibuka rekap lima provinsi), 03 Tindak Lanjut (14-15).
Angka per wilayah dibaca dari insidental/konflik-mimika-2026-12-05/laporan-penanganan/data_harian; untuk memperbarui, tambahkan JSON hari berikutnya lalu ubah HARI.
Rincian posko, barang tiba, dan permohonan disalin dari laporan Tim BNPB 14 Desember 2026 dan surat permohonan daerah.
"""
import json, math, sys
from pathlib import Path

from PIL import Image

from alat import *

SINI = Path(__file__).resolve().parent
HARIAN = AKAR / 'data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/laporan-penanganan/data_harian'
HARI = '2026-12-15'
baca = lambda h: json.loads((HARIAN / f'{h}.json').read_text(encoding='utf-8'))
D = baca(HARI); W = D['wilayah']; n0 = lambda v: v or 0
PROV = ['Papua Pegunungan', 'Papua Barat Daya', 'Papua', 'Papua Tengah', 'Papua Barat']
KOL = ('md', 'luka', 'pengungsi', 'bangunan', 'kendaraan')
# rapat Jayapura (pemilik 16 Desember 2026: "bandingkan dengan data kita dan medsos, jangan diambil blek dari yang dikasih"):
# bangunan rusak Kota Jayapura memakai Laporan Harian BNPB 3 Desember 2026 (4 rumah rusak berat dan 22 ruko), bukan 7 bangunan dari Kogabwilhan III;
# meninggal dunia memakai jumlah Kogabwilhan III dan Polri, 62 orang (59 akibat kerusuhan, 3 akibat penembakan); 2 orang belum terpilah per provinsi
RJ = '--rapat' in sys.argv and sys.argv[sys.argv.index('--rapat') + 1] == 'jayapura'
if RJ: next(w for w in W if w['nama'].startswith('Kota dan'))['bangunan'] = 4 + 22
PV = {p: {k: sum(n0(w[k]) for w in W if w['prov'] == p) for k in KOL} for p in PROV}
TOT = {k: sum(PV[p][k] for p in PROV) for k in KOL}
KAB = {k for w in W for k in w['kab']}; assert len(KAB) == 14 and TOT['pengungsi'] == 7975 and TOT['md'] == 60, (KAB, TOT)
assert D['sebab_md'].startswith('62 orang meninggal dunia terdiri atas 59 orang akibat kerusuhan dan 3 orang akibat penembakan')
MD_T = 62 if RJ else TOT['md']; MD_KET = ' (59 akibat kerusuhan dan 3 akibat penembakan)' if RJ else ''
SERI = {h: {p: sum(n0(w['pengungsi']) for w in baca(h)['wilayah'] if w['prov'] == p) for p in PROV} for h in ('2026-12-11', '2026-12-12', '2026-12-13', '2026-12-14', '2026-12-15')}
wil = lambda nama: next(w for w in W if w['nama'].startswith(nama))
NAB, MIM, JPR, JWY, NDG, PBT = (wil(x) for x in ('Nabire', 'Mimika', 'Kota dan', 'Jayawijaya', 'Nduga', 'Pegunungan Bintang'))

PR = json.loads((SINI / 'data' / 'prakiraan.json').read_text(encoding='utf-8')); i16 = PR['hari'].index('2026-12-16')


def cuaca(kunci):
    """Tingkat prakiraan banjir dan longsor serta hujan tiga hari tertinggi, 16 dan 17 Desember, di distrik tempat pengungsian."""
    v = PR['kec'][kunci]; return max(v['b'][i16:]), max(v['l'][i16:]), max(v['h3d'][i16:])


# kebutuhan minimum, Peraturan Kepala BNPB 7/2008 Bab IV: beras 400 g dan air bersih 15 liter (sesudah hari ketiga) per orang per hari, 1 jamban per 20 orang
beras = lambda j: rb(j * .4); air = lambda j: rb(j * 15); jamban = lambda j: rb(math.ceil(j / 20))

# Kodam XXIX/Mambruk 15 Desember 2026 pukul 17.00 WIT; jumlah KK tidak tercantum
NABIRE = [('Mapolres Nabire', None, None, 144, False), ('Makorem 173', None, None, 12, False)]
JAYAPURA = [('Posko Tongkonan', 'Kotaraja, Kota Jayapura', 156, 315, True), ('Posko Tabita', 'Sentani', 98, 202, True), ('Posko Masjid Al-Aqsa', 'Sentani', 35, 82, False),
            ('Posko AURI', 'Sentani', 28, 62, True), ('Posko Walewangko', 'Entrop, Kota Jayapura', 10, 29, False)]
# posko paguyuban (mandiri) di Wamena yang masih diverifikasi Tim BNPB, laporan 14 Desember 2026
PAGUYUBAN = [('Ikatan Keluarga Minang, 3 posko', 511), ('GPDI Jemaat Honailama', 260), ('Pasar Baru Jibama', 100), ('Bengkel Tia Kama', 60), ('Aspol 2', 50), ('Perwakilan Tolikara, Jalan Irian', 50), ('Posko Luwu Raya', 46), ('Aspol 1', 40)]
assert sum(x[3] for x in NABIRE) == NAB['pengungsi'] == 156 and sum(x[3] for x in JAYAPURA) == JPR['pengungsi'] == 690 and sum(x[2] for x in JAYAPURA) == 327
assert JWY['pengungsi'] == 4253 and sum(v for _, v in PAGUYUBAN) == 1117
assert PV['Papua Pegunungan']['pengungsi'] == 5662 and PV['Papua Tengah']['pengungsi'] == 156 and PV['Papua']['pengungsi'] == 690

foto = Image.open(SINI / 'data' / 'foto-sampul.jpg')
PER_TOPIK = '--per-topik' in sys.argv
RAPAT = sys.argv[sys.argv.index('--rapat') + 1] if '--rapat' in sys.argv else None
# --rapat: satu paparan per rapat, dibuka kondisi umum Tanah Papua lalu daerah yang dibahas
SATU = {'mimika': ('Provinsi Papua Tengah', ['Paparan Kebencanaan', 'Provinsi Papua Tengah'], ['Kondisi Umum Tanah Papua', 'Bencana Alam di Papua Tengah', 'Konflik Sosial di Papua Tengah', 'Langkah Penanganan'], [4, 5, 3, 1], 'Provinsi Papua Tengah', 'BNPB, Papua Tengah, Mimika'),
        'jayapura': ('Provinsi Papua', ['Paparan Kebencanaan', 'Provinsi Papua'], ['Kondisi Umum Tanah Papua', 'Bencana Alam di Provinsi Papua', 'Konflik Sosial di Provinsi Papua', 'Langkah Penanganan'], [4, 5, 3, 1], 'Provinsi Papua', 'BNPB, Papua, Jayapura')}
if RAPAT: J_R, J_S, B_R, N_R, SUBJ, KUNCI = SATU[RAPAT]
# --foto: versi opsi dengan satu halaman foto kegiatan Tim BNPB (pemilik 15 Desember 2026: "jadikan opsi aja"); Mimika: Nabire; Jayapura: posko Tabita dan AURI (pemilik 16 Desember 2026: "yang prov papua juga pake foto")
FOTO = '--foto' in sys.argv and RAPAT in ('mimika', 'jayapura')
if FOTO: N_R = [n + (i == 2) for i, n in enumerate(N_R)]
# --ringkas: tanpa daftar isi dan tanpa slide 7, 8, 11, 13, 15 deck foto Revisi 12 (pemilik 16 Desember 2026: "daftar isi yang ga penting-penting",
# "slide 7, 8, 11, 13, 15 tidak usah"; nomor dari deck foto 17 slide): riwayat bencana, banjir dan longsor per kabupaten, gempa, posko, dan foto dibuang
RINGKAS = '--ringkas' in sys.argv and RAPAT == 'jayapura'
if RINGKAS: FOTO = False; N_R = [4, 2, 2, 1]
K = Deck(f'Paparan Kebencanaan {J_R} 161226' + (' (opsi foto)' if FOTO else '') if RAPAT else 'Paparan Penanganan Bencana Sosial Papua 161226' + (' per Topik' if PER_TOPIK else ''), J_S if RAPAT else ['Penanganan', 'Bencana Sosial', 'di Tanah Papua'], f'Paparan Kebencanaan {J_R}' if RAPAT else 'Penanganan Bencana Sosial di Tanah Papua',
         B_R if RAPAT else ['Situasi dan Dampak', 'Kebutuhan dan Bantuan Pengungsi', 'Tindak Lanjut'] if PER_TOPIK else ['Situasi dan Dampak', 'Papua Tengah', 'Papua dan Papua Pegunungan'], N_R if RAPAT else [2, 6, 2] if PER_TOPIK else [2, 3, 4], foto, foto.crop((0, 0, 360, foto.size[1])), 'Foto: Tim BNPB, Desember 2026',
         rekat=('16 Desember', '14 Desember', '13 Desember', '12 Desember', '15 Desember', '9 Desember', 'Papua Tengah', 'Papua Pegunungan', '17 Desember', '11 Desember', 'alas tidur'), skala=.86 if RAPAT else 1, pembatas=not RAPAT, daftar=not RINGKAS)
OR = ['FDE5D2', 'F9B98A', 'F0853F', 'C9520F', '7A2E0B']  # palet peta pengungsi, oranye ke merah bata
MM, OO, BB, HH = ('F8DDE0', MERAH), ('FBE7D6', 'B84E08'), ('EEF3F9', NAVY), ('DCEBF8', BIRU)
TIBA, CEK = sel_pil('Sudah tiba', *HH, 'cek-putih'), sel_pil('Belum tercatat tiba', *MM, 'awas-putih')
S_T = 'Laporan Tim BNPB, 14 Desember 2026'; S_D = 'Kodam XXIX/Mambruk, 15 Desember 2026'; S_K = 'Kogabwilhan III, 5 Desember 2026'; S_P = 'ECMWF IFS dan InaRISK BNPB, 14 Desember 2026'

KET_BUTUH = 'Perhitungan memakai beras 400 gram dan air bersih 15 liter per orang per hari serta satu jamban untuk 20 orang, sesuai Peraturan Kepala BNPB Nomor 7 Tahun 2008.'


def kebutuhan(s, x, w, y, B, tinggi, tinjau=False, kk=True):
    """B: [(lokasi, keterangan, KK, jiwa, ditinjau)]"""
    kol = [('Lokasi', 2.0 if tinjau else 1.6, 'l'), ('KK', .5, 'c'), ('Jiwa', .6, 'c'), ('Beras, kg', .9, 'c'), ('Air bersih, liter', 1.25, 'c'), ('Jamban', .75, 'c')] + ([('Tinjauan 17 Des', 1.25, 'c')] if tinjau else [])
    R = [[sel_ikon(a, 'tenda-putih', b), rb(kk), rb(j), beras(j), air(j), jamban(j)] + ([sel_pil('Ditinjau', *HH, 'cek-putih') if t else '–'] if tinjau else []) for a, b, kk, j, t in B]
    j = sum(b[3] for b in B); T = ['Jumlah', rb(sum(n0(b[2]) for b in B) or None), rb(j), beras(j), air(j), rb(sum(math.ceil(b[3] / 20) for b in B))] + ([''] if tinjau else [])
    if not kk: kol, R, T = kol[:1] + kol[2:], [r[:1] + r[2:] for r in R], T[:1] + T[2:]
    return tabel(s, x, y, w, kol, R, tinggi, T)


def blok_cuaca(s, x, w, y, judul, L, tinggi=24):
    """Prakiraan 16-17 Desember di distrik tempat pengungsian."""
    br = []; lv = lambda v: sel_pil(LEVEL[v][2], LEVEL[v][0], {3: '8F3F07', 2: 'B84E08', 1: '9A5B1E'}[v], 'awas-putih') if v else sel_pil('Normal', *HH, 'cek-putih')
    for nama, k in L: b, l, h = cuaca(k); br.append([nama, lv(b), lv(l), f'{rb(h)} mm'])
    panel(s, x, w, judul, 'cuaca-ekstrem', y=y)
    return tabel(s, x + 10, y + 43, w - 20, [('Distrik', 1.5, 'l'), ('Banjir', .85, 'c'), ('Longsor', .85, 'c'), ('Hujan 3 hari', 1.0, 'c')], br, tinggi)


def sel_pokok(nama, ik):
    def f(s, x, y, w, h): ikon(s, ik, x + 8, y + h / 2 - 13, 26); teks(s, x + 42, y, w - 46, h, nama, 10, INK, True, bungkus=True)
    return f


def sel_tengah(t): return lambda s, x, y, w, h: teks(s, x + 6, y, w - 12, h, t, 9.4, INK, True, 'c', bungkus=True)


def kaya(t, warna=TEKS2, kuat=INK):
    """**teks** jadi tebal berwarna kuat."""
    return [(k, kuat if i % 2 else warna, bool(i % 2)) for i, k in enumerate(t.split('**')) if k]


def keputusan(s, judul, B, tinggi=None):
    """Baris bernomor gaya paparan Hidromet Basah 301126: nomor, pokok bahasan, keadaan, langkah, pil penanggung jawab, batas waktu."""
    panel(s, 43.2, 873.6, judul, 'peringatan')
    K_ = [('', 34), ('Pokok bahasan', 140), ('Keadaan terkini', 232), ('Langkah yang perlu disepakati', 246), ('Penanggung jawab', 146), ('Batas waktu', 75.6)]
    bulat(s, 43.2, 145, 873.6, 18, NAVY, 3); x = 43.2
    for n, w in K_: teks(s, x, 145, w, 18, n.upper(), 7.6, 'FFFFFF', True, 'c', spc=60); x += w
    h = (500 - 167 - 3 * 3) / len(B)
    for i, (ik, a, kd, lg, pj, bt) in enumerate(B):
        y = 167 + i * (h + 3); utama = i == 0
        bulat(s, 43.2, y, 873.6, h, 'FDF1E7' if utama else 'F3F5F8', 4); bulat(s, 43.2, y, 34, h, ORANYE if utama else NAVY, 4)
        teks(s, 43.2, y, 34, h, str(i + 1), 16, 'FFFFFF', True, 'c'); x = 77.2
        ikon(s, ik, x + 6, y + h / 2 - 11, 22, 'FFFFFF' if False else 'E6EAF0', .6); teks(s, x + 34, y, 102, h, a, 10, INK, True, bungkus=True)
        x += 140
        for isi, w in ((kd, 232), (lg, 246)):
            n = baris_teks(isi.replace('**', ''), w - 16, 8.8); teks(s, x + 8, y, w - 16, h, kaya(isi, '3A4656'), 8.8, al='j' if n >= 3 else 'l', bungkus=True, sp=1.05); x += w
        P = pj.split('|'); ph = 15; y0 = y + h / 2 - (len(P) * (ph + 3) - 3) / 2
        for k, q in enumerate(P): pil(s, x + 73, y0 + k * (ph + 3) + ph / 2, q, NAVY, 'FFFFFF', sz=7.4, h=ph)
        x += 146; pil(s, x + 37.8, y + h / 2, bt, *OO, sz=7.6)


def ringkasan(b, judul, inti, inti_teks, fakta, B):
    """Ringkasan gaya executive summary paparan Hidromet Basah 301126."""
    s = K.halaman(b, judul, 'ringkasan', f'Tim BNPB, 14 Desember 2026; {S_D}; Data Bencana Indonesia BNPB; ECMWF dan InaRISK')
    bulat(s, 43.2, 101, 548, 78, NAVY, 5); pil(s, 43.2 + 18 + lebar('RINGKASAN', 7.6) / 2 + 7, 117, 'RINGKASAN', ORANYE, 'FFFFFF', sz=7.6, h=14)
    teks(s, 61.2, 128, 515, 20, inti, 13.5, 'FFFFFF', True); teks(s, 61.2, 148, 515, 28, inti_teks, 8.8, 'C9D3E0', False, 'l', 't', True)
    h = (500 - 187 - 4 * (len(fakta) - 1)) / len(fakta)
    for i, (ik, j, k) in enumerate(fakta):
        y = 187 + i * (h + 4); bulat(s, 43.2, y, 548, h, 'FDF1E7' if i == 0 else 'F3F5F8', 4)
        ikon(s, ik, 53.2, y + h / 2 - 14, 28, ORANYE if i == 0 else NAVY, .58)
        n = baris_teks(k.replace('**', ''), 490, 9.2); tb = 15 + n * 12.4; y1 = y + (h - tb) / 2
        teks(s, 91, y1, 490, 15, j, 10.6, ORANYE if i == 0 else INK, True, an='t')
        teks(s, 91, y1 + 15, 490, n * 12.4 + 2, kaya(k, '3A4656'), 9.2, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.04)
    bulat(s, 603.2, 101, 313.6, 399, 'FFF6EF', 5, garis='F6C9A6', tebal=.75)
    teks(s, 617.2, 109, 290, 20, 'LANGKAH YANG PERLU DISEPAKATI', 8.6, ORANYE, True, spc=80)
    hc = (500 - 137 - 10 - 6 * (len(B) - 1)) / len(B)
    for i, (ik, a, kd, lg, pj, bt) in enumerate(B):
        y = 137 + i * (hc + 6); bulat(s, 613.2, y, 293.6, hc, 'FFFFFF', 4)
        ikon(s, ik, 623.2, y + hc / 2 - 14, 28, ORANYE if i % 2 == 0 else NAVY, .58)
        teks(s, 659, y + 6, 170, 15, a, 10.2, INK, True, an='t'); pil(s, 899 - lebar(bt, 7.4) / 2 - 7, y + 13.5, bt, *OO, sz=7.4, h=14)
        n = baris_teks(lg.replace('**', ''), 238, 8.2)
        teks(s, 659, y + 22, 238, hc - 26, kaya(lg, '3A4656'), 8.2, al='j' if n >= 3 else 'l', an='t', bungkus=True, sp=1.02)


def hr_pt(b):
    ringkasan(b, [('Rapat Papua Tengah perlu memastikan kebutuhan', 0), (' 156 pengungsi', 1), (' di Nabire dan menyepakati', 0), (' 5 langkah', 1)],
              'Fokus rapat: pengungsi, bantuan, dan kesiapsiagaan musim hujan', 'Rapat memastikan kebutuhan dasar pengungsi terpenuhi, memeriksa bantuan yang sudah diterima, menetapkan dukungan tambahan, dan menyiapkan diri menghadapi banjir dan longsor.',
              [('wilayah', 'Kondisi umum Tanah Papua', f'Tanah Papua mencatat **{len(ALAM)} bencana alam** pada 2026. Bencana sosial di **{len(KAB)} kabupaten/kota** menyebabkan **{TOT["md"]} orang meninggal**; **{rb(TOT["pengungsi"])} orang** masih mengungsi.'),
               ('cuaca-ekstrem', 'Bencana alam di Papua Tengah', f'Banjir dan longsor sejak 2016 menyebabkan **{PT_A["md"]} orang meninggal dan hilang**; dua gempa Nabire pada 2004 menelan **50 jiwa**. Pada 16–17 Desember, **{len(PT_A["kb"])} dari {PT_A["nkec"]} kecamatan** berprakiraan banjir Waspada atau lebih tinggi.'),
               ('peringatan', 'Konflik sosial di Papua Tengah', f'Kerusuhan di **Nabire dan Mimika** menyebabkan **{NAB["md"] + MIM["md"]} orang meninggal**, **{NAB["luka"] + MIM["luka"]} orang luka**, dan **{NAB["bangunan"] + MIM["bangunan"]} bangunan rusak**.'),
               ('pengungsi', 'Pengungsi di Nabire', f'Sebanyak **156 jiwa** di Mapolres Nabire dan Makorem 173 membutuhkan **{beras(156)} kg beras** dan **{air(156)} liter air bersih** per hari; **43 jiwa** sudah pulang.'),
               ('data', 'Bantuan', 'BNPB mengirim **21 tenda**, **1.921 alas tidur**, dan **2.535 pakaian**; daerah menambah **dana Rp400 juta** dan **200 paket pakaian dan selimut**.'),
               ('kalender', 'Status tanggap darurat', 'Status Provinsi Papua Tengah berakhir **9 Desember** dan status Kabupaten Nabire berakhir **15 Desember 2026**.')], KEP_PT)


def hr_jp(b):
    ringkasan(b, [('Rapat Jayapura perlu memastikan kebutuhan', 0), (' 6.352 pengungsi', 1), (' dan menyepakati', 0), (' 4 langkah', 1)],
              'Fokus rapat: kebutuhan dasar, distribusi bantuan, dan evakuasi', 'Rapat membahas pemenuhan kebutuhan dasar dan layanan kesehatan, progres distribusi bantuan, serta evakuasi pengungsi lintas provinsi melalui Jayapura.',
              [('wilayah', 'Kondisi umum Tanah Papua', f'Bencana sosial di **{len(KAB)} kabupaten/kota** menyebabkan **{TOT["md"]} orang meninggal**; **{rb(TOT["pengungsi"])} orang** masih mengungsi per 14–15 Desember 2026.'),
               ('peringatan', 'Kejadian di Papua dan Papua Pegunungan', 'Bencana sosial di **Jayawijaya, Nduga, Pegunungan Bintang, dan Jayapura** menyebabkan **49 orang meninggal** dan **243 bangunan rusak**.'),
               ('pengungsi', 'Pengungsi', f'Sebanyak **6.352 jiwa** mengungsi, **5.662** di Papua Pegunungan dan **690** di Jayapura, dan membutuhkan **{beras(6352)} kg beras** per hari.'),
               ('data', 'Bantuan BNPB', 'Papua Pegunungan menerima **4.201 alas tidur** untuk 5.662 pengungsi; kasur, selimut, dan matras untuk Papua **belum tercatat tiba**.'),
               ('kalender', 'Status darurat dan data', 'Status Pegunungan Bintang berakhir **15 Desember**; **8 posko paguyuban** di Wamena berisi **1.117 jiwa** masih diverifikasi.')], KEP_JP)


# ======================================================================= 4. dampak
JB_N = sum(math.ceil(b[3] / 20) for b in NABIRE)


def h4(b):
    s = K.halaman(b, [('Bencana sosial di', 0), (f' {len(KAB)} kabupaten/kota', 1), (' menyebabkan', 0), (f' {MD_T} orang meninggal', 1), (';', 0), (f' {rb(TOT["pengungsi"])} orang', 1), (' masih mengungsi', 0)], 'ringkasan', 'Laporan Tim BNPB, 14 Des 2026; Kodam XXIX/Mambruk, 15 Des 2026; Kogabwilhan III, 5 Des 2026; Laporan Harian BNPB, 3 Des 2026' if RJ else f'{S_T}; {S_D}; {S_K}')
    ubin(s, [(rb(TOT['pengungsi']), 'Jiwa mengungsi', *OO, 'tenda-putih'), (rb(MD_T), 'Orang meninggal dunia', *MM, 'hati-putih'), (rb(TOT['luka']), 'Orang luka', *MM, 'orang-putih'),
             (rb(TOT['bangunan']), 'Bangunan rusak', *BB, 'rumah-putih'), (rb(TOT['kendaraan']), 'Kendaraan rusak', *BB, 'jalan-putih')], per=5)
    panel(s, 43.2, 470, 'Pengungsi per kabupaten/kota, 14–15 Desember 2026', 'wilayah', y=152)
    PAPUA = ('91', '92', '93', '94', '95', '96'); G = geo(PAPUA); AB = [100, 500, 1000, 5000]
    PK = JPR['rinci']['per_kab']; KP = {'Jayawijaya': JWY['pengungsi'], 'Nduga': NDG['pengungsi'], 'Pegunungan Bintang': PBT['pengungsi'], 'Kota Jayapura': PK['Kota Jayapura']['pengungsi'], 'Jayapura': PK['Jayapura']['pengungsi'], 'Kaimana': 23, 'Kota Sorong': 577, 'Sorong Selatan': 867, 'Nabire': 156}
    assert sum(KP.values()) == TOT['pengungsi']
    m = Peta(s, 53.2, 195, 450, 264, G, (129.2, 141.3, -8.2, -.1), PAPUA, {k: OR[kelas(v, AB)] for k, v in KP.items()}, garis_prov=True)
    for nm, lon, lat, w in (('PAPUA BARAT DAYA', 132.15, -.9, 48), ('PAPUA BARAT', 133.67, -2.6, 40), ('PAPUA TENGAH', 136.66, -3.9, 46), ('PAPUA PEGUNUNGAN', 139.45, -3.62, 50), ('PAPUA', 138.55, -2.62, 40), ('PAPUA SELATAN', 139.55, -6.67, 50)):
        teks(s, m.X(lon) - w / 2, m.Y(lat) - 11, w, 22, nm, 5.8, '7D8A9C', True, 'c', bungkus=True, spc=60, sp=.9)
    wl = lambda v: {0: 'F0853F', 1: 'F0853F'}.get(kelas(v, AB), OR[kelas(v, AB)])
    POS = {'Kota Sorong': (.02, .22), 'Sorong Selatan': (.02, .42), 'Kaimana': (.02, .60), 'Nabire': (.14, .78), 'Jayawijaya': (.36, .90), 'Nduga': (.36, .74), 'Kota Jayapura': (.70, .03), 'Jayapura': (.46, .03), 'Pegunungan Bintang': (.62, .90)}
    m.label([(k, rb(v), wl(v), 'tenda-putih', *POS[k]) for k, v in KP.items()])
    legenda(s, 53.2, 450, 464, 'Jiwa mengungsi', list(zip([DARAT] + OR, ['tidak ada laporan'] + nm_kelas(AB))))
    panel(s, 530, 386.8, 'Dampak per provinsi', 'data', y=152)
    tabel(s, 540, 196, 366.8, [('Provinsi', 1.6, 'l'), ('Meninggal', .95, 'c'), ('Luka', .6, 'c'), ('Mengungsi', 1.0, 'c'), ('Bangunan', .95, 'c'), ('Kendaraan', 1.0, 'c')],
          [[p] + [rb(PV[p][k] or None) for k in KOL] for p in PROV] + ([['Belum terpilah per provinsi', rb(MD_T - TOT['md'])] + ['–'] * 4] if RJ else []), 31 if RJ else 42,
          ['Jumlah'] + [rb(MD_T if k == 'md' else TOT[k]) for k in KOL])
    if RJ: teks(s, 540, 426, 366.8, 76, 'Kogabwilhan III dan Polri mencatat 62 orang meninggal: 59 akibat kerusuhan dan 3 akibat penembakan. Bangunan rusak Kota Jayapura dari Laporan Harian BNPB, 3 Desember 2026: 4 rumah rusak berat dan 22 ruko. Data lain per 5 Desember 2026; Papua Tengah per 15 Desember 2026; pengungsi per 14 Desember 2026. Papua Selatan melaporkan tidak ada korban, pengungsi, dan kerusakan.', 8.4, TEKS2, False, 'j', 't', True)
    else: teks(s, 540, 452, 366.8, 46, 'Korban serta bangunan dan kendaraan rusak dicatat per 5 Desember 2026, Papua Tengah per 15 Desember 2026. Pengungsi per 14 Desember 2026, Papua Tengah per 15 Desember 2026. Papua Selatan melaporkan tidak ada korban, pengungsi, dan kerusakan.', 8.8, TEKS2, False, 'j', 'm', True)


# ======================================================================= 5. pengungsi dan status darurat
def h5(b):
    JML = {h: sum(v.values()) for h, v in SERI.items()}; assert list(JML.values()) == [16391, 14632, 9855, 8432, 7975]
    s = K.halaman(b, [('Pengungsi berkurang dari', 0), (' 16.391', 1), (' menjadi', 0), (' 7.975 jiwa', 1), ('; masa tanggap darurat', 0), (' 4 wilayah', 1), (' berakhir sebelum 16 Desember', 0)], 'kalender', f'{S_T}; {S_D}; SK status darurat provinsi dan kabupaten/kota')
    panel(s, 43.2, 380, 'Pengungsi per provinsi (Jiwa)', 'pengungsi')
    WP = {'Papua Pegunungan': BIRU, 'Papua Barat Daya': 'E88B4B', 'Papua': '9CC3E6', 'Papua Tengah': NAVY, 'Papua Barat': '8A94A3'}
    ttl = sum(lebar(p, 8.2, False) + 24 for p in PROV) - 10; x = 43.2 + (380 - ttl) / 2
    for p in PROV: kotak(s, x, 147.5, 9, 9, WP[p]); teks(s, x + 12, 145, lebar(p, 8.2, False) + 4, 14, p, 8.2, TEKS2); x += lebar(p, 8.2, False) + 24
    kolom(s, 60, 164, 346, 192, ['11 Des', '12 Des', '13 Des', '14 Des', '15 Des'], [(p, [SERI[h][p] for h in SERI]) for p in PROV], [WP[p] for p in PROV], 16391 * 1.12, sumbu=16, jumlah=list(JML.values()), celah=40)
    tabel(s, 53.2, 366, 360, [('Provinsi', 1.9, 'l'), ('11 Des', .85, 'c'), ('12 Des', .85, 'c'), ('13 Des', .85, 'c'), ('14 Des', .85, 'c'), ('15 Des', .85, 'c')], [[p] + [rb(SERI[h][p]) for h in list(SERI)[:4]] + [rb(SERI['2026-12-15'][p]) if p == 'Papua Tengah' else (rb(SERI['2026-12-15'][p]), '9AA5B4', False)] for p in PROV], 20)
    teks(s, 53.2, 485, 360, 14, 'Pada 15 Desember hanya Papua Tengah yang memperbarui jumlah pengungsi.', 8.2, TEKS2)
    panel(s, 443.2, 473.6, 'Status darurat dan masa berlaku', 'tanggap-darurat')
    BH = {'Papua Tengah': '9 Desember', 'Kabupaten Nabire': '15 Desember', 'Kabupaten Pegunungan Bintang': '15 Desember', 'Papua Barat Daya': '14 Desember'}
    br = []
    for nm, anak, jenis, masa, sk in D['status_td']:
        if jenis == 'nihil': continue
        mulai = masa.split('–')[0] + ' Desember' if '–' in masa else masa.replace('mulai ', ''); ber = BH.get(nm); assert bool(ber) == ('–' in masa), (nm, masa)
        br.append([nm if not nm.startswith('Kabupaten') else nm.replace('Kabupaten ', 'Kab. '), sel_pil('Konflik sosial', *OO, 'peringatan-FFFFFF') if jenis == 'konflik' else sel_pil('Tanggap darurat', *BB, 'tanggap-darurat-FFFFFF'), mulai, (ber, MERAH, True) if ber else 'belum tercatat',
                   sel_pil('Perlu kepastian', *MM, 'awas-putih') if ber else sel_pil('Periksa SK', *OO, 'ringkasan-FFFFFF')])
    assert len(br) == 11 and len(BH) == 4
    tabel(s, 453.2, 145, 453.6, [('Wilayah', 1.6, 'l'), ('Status', 1.15, 'c'), ('Mulai', .9, 'c'), ('Berakhir', 1.1, 'c'), ('Keterangan', 1.25, 'c')], br, 27.2)
    for i, (ik, c, t) in enumerate((('awas-putih', MERAH, 'Papua Tengah, Nabire, Pegunungan Bintang, dan Papua Barat Daya perlu memastikan perpanjangan status.'), ('ringkasan-FFFFFF', 'B84E08', 'Wilayah lain perlu memeriksa tanggal akhir dalam surat keputusannya.'))):
        y = 464 + i * 19; ikon(s, ik, 453.2, y + 2, 14, c); teks(s, 472, y, 434.8, 18, t, 9.2, INK)


# ======================================================================= bencana alam di Tanah Papua (Data Bencana Indonesia BNPB)
GIS = AKAR / 'data/gis-bnpb'
papua = lambda k: 'papua' in (k['prov'] or '').lower()
ALAM = [k for k in json.loads((GIS / 'kejadian_2026.json').read_text(encoding='utf-8'))['kejadian'] if papua(k)]
LALU = [k for y in range(2016, 2026) for k in json.loads((GIS / f'kejadian_{y}.json').read_text(encoding='utf-8'))['kejadian'] if papua(k)]
BL = [k for k in LALU if k['jenis'] in ('BANJIR', 'TANAH LONGSOR')]; HUJAN = [k for k in BL if int(k['tanggal'][5:7]) in (12, 1, 2, 3)]
assert len(ALAM) == 51 and len(BL) == 214 and len(HUJAN) == 90


def halam(b):
    NJ = [('KEBAKARAN HUTAN DAN LAHAN', 'Kebakaran hutan dan lahan', 'karhutla'), ('BANJIR', 'Banjir', 'banjir'), ('TANAH LONGSOR', 'Tanah longsor', 'longsor'), ('KEKERINGAN', 'Kekeringan', 'kekeringan'),
          ('GEMPABUMI', 'Gempa bumi', 'gempa'), ('GELOMBANG PASANG DAN ABRASI', 'Gelombang pasang dan abrasi', 'gelombang-abrasi')]
    sm = lambda L, f: sum(n0(k[f]) for k in L)
    R = []; 
    for j, n, ik in NJ:
        L = [k for k in ALAM if k['jenis'] == j]; R.append([sel_ikon(n, ik + "-FFFFFF"), rb(len(L)), rb(sm(L, 'meninggal') + sm(L, 'hilang') or None), rb(sm(L, 'luka') or None), rb(sm(L, 'rumah_rusak') or None), rb(sm(L, 'terendam') or None)])
    assert sum(1 for k in ALAM if k['jenis'] in [x[0] for x in NJ]) == len(ALAM)
    s = K.halaman(b, [('Tanah Papua mencatat', 0), (f' {len(ALAM)} kejadian bencana alam', 1), (' pada 2026; banjir dan longsor perlu diwaspadai pada', 0), (' Desember–Maret', 1)], 'cuaca-ekstrem',
                  'Data Bencana Indonesia BNPB, 15 Desember 2026; BMKG, 13 Desember 2026')
    panel(s, 43.2, 520, 'Bencana alam di Tanah Papua, Januari–13 Desember 2026', 'data')
    tabel(s, 53.2, 145, 500, [('Jenis', 1.85, 'l'), ('Kejadian', .8, 'c'), ('Meninggal, hilang', 1.15, 'c'), ('Luka', .55, 'c'), ('Rumah rusak', .9, 'c'), ('Terendam', .8, 'c')], R, 34,
          ['Jumlah', rb(len(ALAM)), rb(sm(ALAM, 'meninggal') + sm(ALAM, 'hilang')), rb(sm(ALAM, 'luka')), rb(sm(ALAM, 'rumah_rusak')), rb(sm(ALAM, 'terendam'))])
    BES = sorted([k for k in BL if n0(k['meninggal']) >= 7], key=lambda k: -k['meninggal']); assert len(BES) == 6
    BLN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
    tg = lambda d: f'{int(d[8:])} {BLN[int(d[5:7]) - 1]} {d[:4]}'
    kab = lambda k: ' '.join(w if w in ('dan',) else w.capitalize() for w in k['kab'].lower().split())
    panel(s, 583.2, 333.6, 'Banjir dan longsor terparah, 2016–2025', 'banjir')
    tabel(s, 593.2, 145, 313.6, [('Tanggal', 1.3, 'l'), ('Kab/Kota', 1.35, 'l'), ('Jenis', .8, 'c'), ('Meninggal', .9, 'c')],
          [[tg(k['tanggal']), kab(k), k['jenis'].capitalize().replace('Tanah longsor', 'Longsor'), (rb(k['meninggal']), MERAH, True)] for k in BES], 38)
    strip(s, 'Yang perlu diwaspadai', [('cuaca-ekstrem', 'Hujan lebat tingkat Siaga', 'BMKG memperingatkan hujan lebat tingkat Siaga di Papua Tengah dan Papua Pegunungan pada 13 Desember 2026.'),
                                       ('kalender', f'{len(HUJAN)} dari {len(BL)} banjir dan longsor', 'Selama 2016–2025, kejadian banjir dan longsor di Tanah Papua paling sering terjadi pada Desember–Maret.'),
                                       ('pengungsi', 'Pengungsi di tenda dan markas', 'Hujan lebat berisiko bagi pengungsi di tenda dan markas; prakiraan per lokasi pengungsian tercantum pada bagian berikutnya.')], y=418)


# ======================================================================= 7. Papua Tengah: keadaan
def h7(b):
    s = K.halaman(b, [('Nabire masih menampung', 0), (' 613 pengungsi', 1), (' di tiga lokasi; bencana sosial di Nabire dan Mimika menyebabkan', 0), (f' {NAB["md"] + MIM["md"]} orang meninggal', 1)], 'pengungsi', f'{S_T}; {S_K}; {S_P}')
    panel(s, 43.2, 500, 'Pengungsi dan kebutuhan dasar per hari di Nabire, 14 Desember 2026', 'tanggap-darurat')
    kebutuhan(s, 53.2, 480, 145, NABIRE, 40)
    teks(s, 53.2, 309, 480, 26, KET_BUTUH, 8.6, TEKS2, False, 'l', 't', True)
    panel(s, 43.2, 500, 'Perkembangan pengungsi di Nabire (Jiwa)', 'kalender', y=338)
    for i, (t, v) in enumerate((('11 Desember', 1663), ('12 Desember', 1170), ('13 Desember', 613), ('14 Desember', 613))):
        y = 383 + i * 28; teks(s, 53.2, y, 90, 26, t, 10.5, INK, True); kotak(s, 150, y + 5, 310 * v / 1663, 16, ORANYE if i == 3 else BIRU); teks(s, 150 + 310 * v / 1663 + 7, y, 60, 26, rb(v), 12, NAVY, True)
    garis(s, 150, 383, 150, 491, GARIS, .75)
    assert [SERI[h]['Papua Tengah'] for h in SERI] == [1663, 1170, 613, 613, 156]
    panel(s, 563.2, 353.6, 'Dampak di Nabire dan Mimika', 'data')
    tabel(s, 573.2, 145, 333.6, [('Dampak', 1.7, 'l'), ('Nabire', 1, 'c'), ('Mimika', 1, 'c')],
          [[sel_ikon(n, i), rb(NAB[k]), rb(MIM[k])] for n, k, i in (('Meninggal dunia', 'md', 'hati-putih'), ('Luka', 'luka', 'orang-putih'), ('Bangunan rusak', 'bangunan', 'rumah-putih'), ('Kendaraan rusak', 'kendaraan', 'jalan-putih'))] +
          [[sel_ikon('Status darurat', 'peringatan-FFFFFF'), ('sampai 15 Des', MERAH, True), ('sampai 9 Des', MERAH, True)]], 31)
    teks(s, 573.2, 320, 333.6, 14, 'Mimika mengikuti status tanggap darurat Provinsi Papua Tengah.', 8.6, TEKS2)
    blok_cuaca(s, 563.2, 353.6, 338, 'Prakiraan 16–17 Desember 2026', [('Nabire, Nabire', '94|Nabire|Nabire'), ('Teluk Kimi, Nabire', '94|Nabire|Teluk Kimi'), ('Wania, Mimika', '94|Mimika|Wania'), ('Kwamki Narama, Mimika', '94|Mimika|Kwamki Narama')])


# ======================================================================= versi per rapat: kejadian dan dampak per kabupaten
def kejadian(b, judul, sumber, kode, batas, LBL, BR, butir, tinggi):
    """LBL: [(kab, lokasi, fx, fy)]; BR: [(kabupaten, uraian, wilayah)]."""
    s = K.halaman(b, judul, 'wilayah', sumber)
    panel(s, 43.2, 330, 'Lokasi kejadian', 'wilayah')
    PAPUA = ('91', '92', '93', '94', '95', '96'); m = Peta(s, 53.2, 145, 310, 262, geo(PAPUA), batas, kode, {k: 'E8743B' for k, *_ in LBL})
    m.label([(k, '', 'C9520F', 'peringatan-FFFFFF', fx, fy) for k, l, fx, fy in LBL])
    panel(s, 393.2, 523.6, 'Kejadian dan dampak per kabupaten/kota', 'data')
    jm = lambda k: rb(sum(n0(w[k]) for *_, w in BR) or None)
    tabel(s, 403.2, 145, 503.6, [('Kab/Kota', 1.1, 'l'), ('Sorotan Kejadian', 2.3, 'l'), ('Meninggal', .9, 'c'), ('Luka', .6, 'c'), ('Bangunan rusak', 1.05, 'c'), ('Mengungsi', .95, 'c')],
          [[n, sel_isi(u, 8.8)] + [rb(w[k] or None) for k in ('md', 'luka', 'bangunan', 'pengungsi')] for n, u, w in BR], tinggi, ['Jumlah', ''] + [jm(k) for k in ('md', 'luka', 'bangunan', 'pengungsi')])
    strip(s, 'Penanganan awal', butir, y=418)


def hk_pt(b):
    assert NAB['md'] + MIM['md'] == 5
    kejadian(b, [('Bencana sosial di Papua Tengah terjadi di', 0), (' Nabire dan Mimika', 1), (';', 0), (' 5 orang meninggal', 1), (' dan', 0), (' 156 orang', 1), (' masih mengungsi di Nabire', 0)], f'{S_D}; {S_K}',
             ('94',), (134.3, 138.7, -5.4, -2.6), [('Nabire', 'Pasar Karang dan sekitarnya', .03, .06), ('Mimika', 'KM 10 dan SP 2', .40, .86)],
             [('Nabire', 'Kerusuhan di **Bumi Wonorejo, Jayanti, Wadio, Kalibobo, dan Karang** merusak **26 rumah, 55 kios, dan 1 masjid** serta membakar **97 kendaraan**.', NAB), ('Mimika', 'Kerusuhan di **KM 10, SP 2, dan SP 5–9** merusak **7 rumah dan 7 kios** serta **11 kendaraan**. Pengungsi sudah **kembali ke rumah**.', MIM)],
             [('kalender', 'Status tanggap darurat', 'Nabire menetapkan status 2–15 Desember. Mimika mengikuti status Provinsi Papua Tengah 3–9 Desember.'),
              ('peringatan', '6 langkah keamanan di Nabire', 'Forkopimda menghentikan sementara penjualan BBM eceran dan minuman keras, melarang mobilisasi massa, dan membatasi aktivitas mulai 20.00 WIT.'),
              ('pengungsi', '156 orang masih mengungsi di Nabire', 'Warga menempati Mapolres Nabire (144 orang) dan Makorem 173 (12 orang); 43 orang sudah kembali ke rumah atau keluarga.')], 104)


def hk_jp(b):
    BR = [('Jayawijaya', 'Penyerangan dengan senjata tajam dan benda tumpul di Wamena, korban termasuk balita. Rumah dan kios di 5 lokasi serta gereja rusak.', JWY),
          ('Nduga', 'Pembacokan oleh orang tak dikenal di Bundaran Salib Kenyam.', NDG),
          ('Pegunungan Bintang', 'Pembakaran dan perusakan kios dan ruko di Jalan Balusu dan Pasar Baru, Oksibil, 2 Desember.', PBT),
          ('Kota dan Kab. Jayapura', 'Perusakan 7 bangunan di Waena, USTJ, dan Angkasapura. Jayapura menjadi tujuan evakuasi warga dari Wamena dan Oksibil.', JPR)]
    md = sum(n0(w['md']) for *_, w in BR); assert md == 49
    kejadian(b, [('Bencana sosial di Papua dan Papua Pegunungan menyebabkan', 0), (f' {md} orang meninggal', 1), (' dan', 0), (' 6.352 orang', 1), (' mengungsi', 0)], f'{S_K}; {S_T}',
             ('91', '95'), (137.6, 141.1, -5.5, -2.3), [('Jayawijaya', 'Wamena', .02, .30), ('Nduga', 'Kenyam', .02, .62), ('Pegunungan Bintang', 'Oksibil', .40, .90), ('Kota Jayapura', 'Waena', .52, .40), ('Jayapura', 'tempat pengungsian', .02, .03)],
             BR, [('kalender', 'Status tanggap darurat', 'Papua Pegunungan menetapkan status sejak 4 Desember dan Papua sejak 3 Desember. Status Pegunungan Bintang berakhir 15 Desember.'),
                  ('pengungsi', 'Evakuasi udara 3 dan 4 Desember', 'Pesawat TNI AU dan maskapai mengangkut 534 warga dan 20 jenazah dari Wamena serta 30 warga dari Oksibil.'),
                  ('kesehatan', '4 dapur lapangan di Wamena', 'Dapur lapangan melayani 5.138 pengungsi. Tim kesehatan bersiaga di RSUD Wamena dan RS Jayapura.')], 52)


def h7_rapat(b):
    s = K.halaman(b, [('Nabire menampung', 0), (' 156 pengungsi', 1), (' di dua lokasi yang membutuhkan', 0), (f' {beras(156)} kg beras', 1), (' dan', 0), (f' {air(156)} liter air bersih', 1), (' per hari', 0)], 'pengungsi', f'{S_D}; {S_T}; {S_P}')
    panel(s, 43.2, 873.6, 'Pengungsi dan kebutuhan dasar per hari di Nabire, 15 Desember 2026', 'tanggap-darurat')
    kebutuhan(s, 53.2, 853.6, 145, NABIRE, 50, kk=False)
    teks(s, 53.2, 292, 853.6, 16, KET_BUTUH, 8.6, TEKS2)
    panel(s, 43.2, 420, 'Perkembangan pengungsi di Nabire (Jiwa)', 'kalender', y=322)
    for i, (t, v) in enumerate((('11 Desember', 1663), ('12 Desember', 1170), ('13 Desember', 613), ('14 Desember', 613), ('15 Desember', 156))):
        y = 364 + i * 26; teks(s, 53.2, y, 90, 24, t, 10.5, INK, True); kotak(s, 150, y + 4.5, 250 * v / 1663, 15, ORANYE if i == 4 else BIRU); teks(s, 150 + 250 * v / 1663 + 7, y, 60, 24, rb(v), 12, NAVY, True)
    garis(s, 150, 364, 150, 492, GARIS, .75)
    blok_cuaca(s, 483.2, 433.6, 322, 'Prakiraan banjir dan longsor di lokasi pengungsian', [('Nabire, Nabire', '94|Nabire|Nabire')], 44)
    teks(s, 493.2, 432, 413.6, 50, 'Prakiraan berlaku 16–17 Desember 2026. BMKG juga memperingatkan hujan lebat tingkat Siaga di Papua Tengah pada 13 Desember 2026, sehingga pengungsi di markas perlu dipantau saat hujan lebat.', 9.2, TEKS2, False, 'j', 't', True)


# ======================================================================= 8. bantuan Papua Tengah
# Bahan Rakor Logistik dan Peralatan BNPB, progres pengiriman 14 Desember 2026, status sudah sampai Papua Tengah
PAKAIAN = 336 + 466 + 400 + 30 + 112 + 400 + 30


def h8(b):
    BPT = [('Tenda pengungsi', '21 set', '25 tenda atau terpal', TIBA), ('Matras', '1.600 lembar', '50 tikar', TIBA), ('Velbed', '246 unit', '–', TIBA), ('Kasur', '75 lembar', '–', TIBA), ('Obat-obatan', '250 paket', '–', TIBA),
           ('Pakaian, celana, dan kaos', f'{rb(PAKAIAN)} pcs', '–', TIBA), ('Pakaian dalam', '761 pcs', '–', TIBA), ('Handuk', '610 lembar', '–', TIBA), ('Kelambu', '146 lembar', '–', TIBA),
           ('Pembalut wanita', '664 pak', '350 pak', TIBA), ('Susu bubuk', '109 pak', '150 dus', TIBA), ('Selimut', '–', '1.500 buah', CEK), ('Beras', '–', '200 karung isi 10 kg', CEK), ('Popok bayi dan dewasa', '–', '350 pak', CEK)]
    assert 1600 + 246 + 75 == 1921 and PAKAIAN == 1774
    s = K.halaman(b, [('Nabire sudah menerima', 0), (' 21 tenda', 1), (',', 0), (' 1.921 alas tidur', 1), (', dan', 0), (f' {rb(PAKAIAN + 761)} pakaian', 1), ('; selimut, beras, dan popok belum tercatat tiba', 0)], 'tanggap-darurat', f'Logistik dan Peralatan BNPB, 14 Desember 2026; {S_D}; surat BPBD Papua Tengah, 7 Desember 2026')
    panel(s, 43.2, 540, 'Bantuan BNPB yang tiba dan permohonan BPBD Papua Tengah', 'data')
    tabel(s, 53.2, 145, 520, [('Barang', 1.3, 'l'), ('Permohonan 7 Desember', 1.6, 'c'), ('Tiba per 14 Desember', 1.2, 'c'), ('Keterangan', 1.35, 'c')], [[a, c, b, d] for a, b, c, d in BPT], 22.6)
    panel(s, 603.2, 313.6, 'Permohonan yang dibahas dalam rapat', 'ringkasan')
    ISI_P = [('kesehatan', 'BPBD Papua Tengah, 7 Desember 2026', 'Meminta bahan makanan, peralatan dapur umum, peralatan makan, perlengkapan pengungsi, dan perlengkapan sanitasi untuk posko Yonif 753/AVT dan Polres Nabire.'),
             ('pengungsi', 'Jumlah pengungsi sudah berubah', 'Permohonan disusun saat Nabire menampung 1.663 jiwa. Per 15 Desember jumlahnya 156 jiwa, sehingga daerah perlu menghitung ulang kebutuhannya.'),
             ('tanggap-darurat', 'Dukungan daerah per 15 Desember', 'Pemerintah Kabupaten Nabire memberi dana Rp400 juta, Pemerintah Provinsi Papua Tengah 200 paket pakaian dan selimut, dan MBG Nabire 400 paket makanan.'),
             ('data', 'Penyerahan bantuan BNPB', 'BNPB menyerahkan bantuan kepada Pemerintah Provinsi Papua Tengah pada 11 Desember 2026. Provinsi perlu menyampaikan catatan pembagian ke tiap posko.')]
    for i, (ik, j, t) in enumerate(ISI_P):
        y = 143 + i * 90; ikon(s, ik, 613.2, y + 10, 34, 'E6EAF0', .56); teks(s, 659, y + 4, 248, 18, j, 11, INK, True); teks(s, 659, y + 23, 248, 60, t, 9.4, TEKS2, False, 'j', 't', True, sp=1.05)
        if i < 3: garis(s, 613.2, y + 86, 906.8, y + 86)


# ======================================================================= 9. keputusan Rakor Papua Tengah
KEP_PT = [
        ('kalender', 'Status tanggap darurat', 'Status Provinsi Papua Tengah berlaku **sampai 9 Desember** dan status Kabupaten Nabire berlaku **sampai 15 Desember 2026**.', 'Gubernur dan Bupati Nabire **memperpanjang status** atau **menetapkan transisi darurat ke pemulihan**, lalu mengirim keputusannya ke BNPB.', 'Gubernur Papua Tengah|Bupati Nabire', '16 Desember'),
        ('pengungsi', 'Kebutuhan dasar pengungsi', f'Sebanyak **156 jiwa** membutuhkan **{beras(156)} kg beras** dan **{air(156)} liter air bersih** per hari serta **{JB_N} jamban**.', 'BPBD Nabire **memeriksa pangan, air bersih, jamban, dan layanan kesehatan** di dua lokasi, lalu **melaporkan butir yang masih kurang**.', 'BPBD Nabire|Dinas Kesehatan Nabire', '17 Desember'),
        ('data', 'Bantuan yang sudah diterima', 'Nabire menerima **21 tenda, 1.921 alas tidur, 2.535 pakaian, 610 handuk, 146 kelambu, dan 250 paket obat** dari BNPB.', 'BPBD Papua Tengah menyerahkan **berita acara penerimaan** dan **daftar pembagian ke tiap posko**, termasuk sisa barang di gudang.', 'BPBD Provinsi Papua Tengah', '18 Desember'),
        ('tanggap-darurat', 'Dukungan tambahan', 'BPBD meminta **1.500 selimut, 200 karung beras, dan 350 pak popok** saat Nabire menampung **1.663 jiwa**. Daerah menambah **200 paket pakaian dan selimut** per 15 Desember.', 'BPBD **menghitung ulang permohonan untuk 156 jiwa**, kemudian BNPB **menetapkan jumlah dan jadwal pengiriman** tambahan.', 'BPBD Papua Tengah|Deputi Logistik dan Peralatan BNPB', '18 Desember')]
KEP_PT.append(('cuaca-ekstrem', 'Kesiapsiagaan musim hujan', f'Distrik Nabire berprakiraan **banjir {LEVEL.get(cuaca("94|Nabire|Nabire")[0], (0, 0, "Normal"))[2]} dan longsor {LEVEL.get(cuaca("94|Nabire|Nabire")[1], (0, 0, "Normal"))[2]}** pada 16–17 Desember. Pengungsi tinggal di **markas dan tenda**.', 'BPBD Nabire **memantau peringatan dini BMKG**, menyiapkan **tempat pengungsian cadangan**, dan **menyampaikan peringatan** kepada pengungsi.', 'BPBD Nabire|BPBD Papua Tengah', '17 Desember'))


def h9(b):
    s = K.halaman(b, [('Rapat Papua Tengah perlu menyepakati', 0), (' 5 langkah', 1), (', dimulai dari kepastian status tanggap darurat yang berakhir', 0), (' 9 dan 15 Desember', 1)], 'peringatan', f'{S_D}; Tim BNPB, 14 Desember 2026; SK Gubernur Papua Tengah 315/2026; SK Bupati Nabire 356')
    keputusan(s, 'Rapat Koordinasi Provinsi Papua Tengah di Mimika, Rabu, 16 Desember 2026, pukul 08.00 WIT', KEP_PT, 83)


# ======================================================================= 11. Jayapura
def h11(b):
    s = K.halaman(b, [('Jayapura menampung', 0), (' 690 pengungsi', 1), (' dari Papua Pegunungan di lima posko; Kepala BNPB meninjau', 0), (' tiga posko', 1), (' pada 17 Desember', 0)], 'pengungsi', f'{S_T}; {S_P}; TNI AU dan Antara, 14 Des 2026')
    panel(s, 43.2, 540, 'Pengungsi dan kebutuhan dasar per hari, 14 Desember 2026', 'tanggap-darurat')
    kebutuhan(s, 53.2, 520, 145, JAYAPURA, 36, True)
    teks(s, 53.2, 371, 520, 26, KET_BUTUH, 8.6, TEKS2, False, 'l', 't', True)
    panel(s, 603.2, 313.6, 'Perkembangan pengungsi (Jiwa)', 'kalender')
    T = [('11 Desember', 1934), ('12 Desember', 872), ('13 Desember', 967), ('14 Desember', 690)]; assert [v for _, v in T] == [SERI[h]['Papua'] for h in list(SERI)[:4]]
    for i, (t, v) in enumerate(T):
        y = 144 + i * 25; teks(s, 613.2, y, 70, 25, t, 9.4, INK, True); kotak(s, 688, y + 5.5, 170 * v / 1934, 14, ORANYE if i == 3 else BIRU); teks(s, 688 + 170 * v / 1934 + 6, y, 50, 25, rb(v), 10.5, NAVY, True)
    garis(s, 688, 144, 688, 244, GARIS, .75)
    blok_cuaca(s, 603.2, 313.6, 254, 'Prakiraan banjir dan longsor di posko', [('Sentani', '91|Jayapura|Sentani'), ('Abepura', '91|Kota Jayapura|Abepura'), ('Jayapura Selatan', '91|Kota Jayapura|Jayapura Selatan')], 26)
    strip(s, 'Pergerakan pengungsi lintas provinsi', [('pengungsi', '4.681 orang tiba di Jayapura', 'Berangkat dari Wamena dan Oksibil dengan pesawat TNI AU sampai 10 Desember 2026.'), ('wilayah', '1.115 orang pulang ke Sumatera Utara', 'Berangkat dalam lima gelombang sampai 14 Desember 2026.'),
                                                        ('data', 'Posko AURI turun menjadi 62 jiwa', 'Pengungsi di Posko AURI Sentani berkurang dari 289 jiwa pada 13 Desember menjadi 62 jiwa pada 14 Desember.')], y=418)


# ======================================================================= 12. Papua Pegunungan
def h12_rapat(b):
    KB = [('Jayawijaya', 'Wamena, 851 KK menurut posko kabupaten', JWY), ('Nduga', 'Makodim 1706/Nduga dan Polres Nduga', NDG), ('Pegunungan Bintang', '7 titik di Distrik Oksibil', PBT)]
    J = sum(w['pengungsi'] for *_, w in KB); assert J == 5662
    s = K.halaman(b, [('Papua Pegunungan menampung', 0), (' 5.662 pengungsi', 1), (' yang membutuhkan', 0), (f' {beras(J)} kg beras', 1), (' dan', 0), (f' {air(J)} liter air bersih', 1), (' per hari', 0)], 'pengungsi', f'{S_T}; {S_P}')
    panel(s, 43.2, 873.6, 'Pengungsi dan kebutuhan dasar per hari di Papua Pegunungan, 14 Desember 2026', 'tanggap-darurat')
    tabel(s, 53.2, 145, 853.6, [('Kabupaten', 2.3, 'l'), ('Jiwa', .7, 'c'), ('Beras, kg', .9, 'c'), ('Air bersih, liter', 1.2, 'c'), ('Jamban', .75, 'c')],
          [[sel_ikon(n, 'tenda-putih', l), rb(w['pengungsi']), beras(w['pengungsi']), air(w['pengungsi']), jamban(w['pengungsi'])] for n, l, w in KB], 34,
          ['Jumlah', rb(J), beras(J), air(J), rb(sum(math.ceil(w['pengungsi'] / 20) for *_, w in KB))])
    teks(s, 53.2, 300, 853.6, 16, KET_BUTUH, 8.6, TEKS2)
    panel(s, 43.2, 420, 'Perkembangan pengungsi di Papua Pegunungan (Jiwa)', 'kalender', y=322)
    T = [(h, SERI[h]['Papua Pegunungan']) for h in list(SERI)[:4]]; assert [v for _, v in T] == [10295, 10295, 6808, 5662]
    for i, (h, v) in enumerate(T):
        y = 366 + i * 24; teks(s, 53.2, y, 90, 22, f'{int(h[-2:])} Desember', 10, INK, True); kotak(s, 150, y + 4, 230 * v / 10295, 14, ORANYE if i == 3 else BIRU); teks(s, 150 + 230 * v / 10295 + 7, y, 60, 22, rb(v), 11, NAVY, True)
    garis(s, 150, 366, 150, 462, GARIS, .75)
    teks(s, 53.2, 465, 410, 36, 'Sebanyak 10.992 warga keluar dari Wamena, 8.111 orang di antaranya lewat bandara. Tim BNPB masih memverifikasi 8 posko paguyuban di Wamena berisi 1.117 jiwa.', 8.6, TEKS2, False, 'j', 't', True)
    blok_cuaca(s, 483.2, 433.6, 322, 'Prakiraan banjir dan longsor di lokasi pengungsian', [('Wamena, Jayawijaya', '95|Jayawijaya|Wamena'), ('Oksibil, Pegunungan Bintang', '95|Pegunungan Bintang|Oksibil')], 38)
    teks(s, 493.2, 462, 413.6, 16, 'Prakiraan berlaku 16–17 Desember 2026.', 8.6, TEKS2)


def h12(b):
    if RAPAT: return h12_rapat(b)
    s = K.halaman(b, [('Papua Pegunungan menampung', 0), (' 5.662 pengungsi', 1), ('; data', 0), (' 8 posko paguyuban', 1), (' di Wamena masih diverifikasi', 0)], 'tanggap-darurat', f'{S_T}; {S_K}; {S_P}')
    panel(s, 43.2, 440, 'Pengungsi di Wamena, Kabupaten Jayawijaya', 'pengungsi')
    for i, (n, k) in enumerate((('4.253', 'Jiwa mengungsi, 851 KK, data posko kabupaten 12 Desember'), ('10.992', 'Warga keluar dari Wamena, 8.111 orang lewat bandara'))):
        x = 53.2 + i * 212; ikon(s, 'tenda-putih' if i == 0 else 'jalan-putih', x, 147, 30, ORANYE if i == 0 else BIRU, .6); teks(s, x + 38, 142, 170, 22, n, 16, NAVY, True); teks(s, x + 38, 163, 170, 26, k, 8.4, TEKS2, False, 'l', 't', True)
    teks(s, 53.2, 196, 420, 18, 'Posko paguyuban yang masih diverifikasi (Jiwa)', 10, INK, True)
    for i, (n, v) in enumerate(PAGUYUBAN):
        y = 218 + i * 29; teks(s, 53.2, y, 175, 29, n, 9.4, INK, True)
        kotak(s, 232, y + 7, 195 * v / 511, 15, NAVY if v >= 500 else BIRU); teks(s, 232 + 195 * v / 511 + 6, y, 50, 29, rb(v), 10, NAVY, True)
    garis(s, 232, 218, 232, 450, GARIS, .75)
    teks(s, 53.2, 456, 420, 44, 'Jumlah pengungsi di Wamena turun 75,1 persen dari 15.245 jiwa pada 9 Desember. Tim BNPB memverifikasi posko paguyuban untuk mencegah data ganda.', 8.8, TEKS2, False, 'j', 't', True)
    KB = [('Jayawijaya', JWY), ('Nduga', NDG), ('Pegunungan Bintang', PBT)]
    if RAPAT:
        panel(s, 503.2, 413.6, 'Kebutuhan dasar per hari', 'kesehatan')
        J = sum(w['pengungsi'] for _, w in KB)
        tabel(s, 513.2, 145, 393.6, [('Kabupaten', 1.6, 'l'), ('Jiwa', .8, 'c'), ('Beras, kg', 1, 'c'), ('Air bersih, liter', 1.3, 'c'), ('Jamban', .9, 'c')], [[n, rb(w['pengungsi']), beras(w['pengungsi']), air(w['pengungsi']), jamban(w['pengungsi'])] for n, w in KB], 34,
              ['Jumlah', rb(J), beras(J), air(J), rb(sum(math.ceil(w['pengungsi'] / 20) for _, w in KB))])
        teks(s, 513.2, 300, 393.6, 16, 'Standar Peraturan Kepala BNPB Nomor 7 Tahun 2008.', 8.6, TEKS2)
        blok_cuaca(s, 503.2, 413.6, 322, 'Prakiraan banjir dan longsor di lokasi pengungsian', [('Wamena, Jayawijaya', '95|Jayawijaya|Wamena'), ('Oksibil, Pegunungan Bintang', '95|Pegunungan Bintang|Oksibil')], 38)
        teks(s, 513.2, 462, 393.6, 16, 'Prakiraan berlaku 16–17 Desember 2026.', 8.6, TEKS2)
        return
    panel(s, 503.2, 413.6, 'Dampak per kabupaten', 'data')
    jm = lambda k: rb(sum(n0(w[k]) for _, w in KB)); tx = lambda v: rb(v or None)
    tabel(s, 513.2, 145, 393.6, [('Kabupaten', 1.6, 'l'), ('Mengungsi', 1.0, 'c'), ('Meninggal', .95, 'c'), ('Luka', .6, 'c'), ('Bangunan rusak', 1.3, 'c')], [[n] + [tx(w[k]) for k in ('pengungsi', 'md', 'luka', 'bangunan')] for n, w in KB], 30, ['Jumlah', jm('pengungsi'), jm('md'), jm('luka'), jm('bangunan')])
    panel(s, 503.2, 413.6, 'Kebutuhan dasar per hari', 'kesehatan', y=284)
    tabel(s, 513.2, 328, 393.6, [('Kabupaten', 1.6, 'l'), ('Beras, kg', 1, 'c'), ('Air bersih, liter', 1.3, 'c'), ('Jamban', .9, 'c')], [[n, beras(w['pengungsi']), air(w['pengungsi']), jamban(w['pengungsi'])] for n, w in KB], 27)
    bw, lw_, hw = cuaca('95|Jayawijaya|Wamena'); bo, lo_, ho = cuaca('95|Pegunungan Bintang|Oksibil'); assert bo == lo_ == bw == 1 and lw_ == 0, (bo, lo_, bw, lw_)
    garis(s, 503.2, 438, 916.8, 438, NAVY, .9)
    for i, (ik, j, t) in enumerate((('cuaca-ekstrem', f'Hujan 3 hari di Wamena {rb(hw)} mm', 'Prakiraan banjir Waspada pada 16–17 Desember 2026.'), ('longsor', f'Hujan 3 hari di Oksibil {rb(ho)} mm', 'Prakiraan banjir dan longsor Waspada pada 16–17 Desember 2026.'))):
        x = 513.2 + i * 204; ikon(s, ik, x, 455, 28); teks(s, x + 36, 447, 162, 16, j, 9.8, INK, True); teks(s, x + 36, 464, 156, 34, t, 8.7, TEKS2, False, 'l', 't', True)


# ======================================================================= 13. bantuan Papua dan Papua Pegunungan
def h13(b):
    assert 2500 + 1245 + 456 == 4201 and 780 + 465 == 1245 and PV['Papua Pegunungan']['pengungsi'] - 4201 == 1461
    s = K.halaman(b, [('Papua Pegunungan menerima', 0), (' 4.201 alas tidur', 1), (' untuk', 0), (' 5.662 pengungsi', 1), ('; Papua menerima 15 tenda sesuai permohonan', 0)], 'tanggap-darurat', 'Tim BNPB dan Logistik BNPB, 14 Des 2026; surat Gubernur Papua, Bupati Jayawijaya, dan Bupati Pegunungan Bintang')
    panel(s, 43.2, 426, 'Bantuan BNPB yang tiba di Papua Pegunungan', 'data')
    GAB = [('Matras, 2.500 lembar', 2500, BIRU), ('Kasur, 1.245 lembar', 1245, '4F86C6'), ('Velbed, 456 unit', 456, '9CC3E6'), ('Selisih, 1.461', 1461, 'F5C39E')]
    teks(s, 53.2, 143, 406, 16, 'Alas tidur yang tiba dibandingkan 5.662 pengungsi (Unit)', 10, INK, True); x = 53.2
    for n, v, c in GAB: lw = 406 * v / 5662; kotak(s, x, 163, lw - 1, 22, c); teks(s, x, 163, lw - 1, 22, rb(v), 9.6, 'FFFFFF' if c in (BIRU, '4F86C6') else INK, True, 'c'); x += lw
    for i, (n, v, c) in enumerate(GAB): x = 53.2 + i * 103; kotak(s, x, 193.5, 8, 8, c); teks(s, x + 11, 190.5, 92, 14, n, 8, TEKS2)
    tabel(s, 53.2, 213, 406, [('Barang lain', 1.5, 'l'), ('Tiba per 14 Desember', 1.35, 'c'), ('Keterangan', 1.5, 'c')],
          [['Tenda pengungsi', '27 set', TIBA], ['Obat-obatan', '400 paket', TIBA], ['Kelambu', '237 lembar', TIBA], ['Pakaian, celana, dan kaos', f'{rb(540 + 757 + 650 + 50 + 200 + 600 + 180)} pcs', TIBA], ['Pakaian dalam, handuk', '850 pcs, 1.000 lembar', TIBA], ['Pembalut wanita', '8.323 pak', TIBA], ['Susu bubuk', '1.702 pak', TIBA], ['Selimut dan sembako', '–', CEK]], 22.5)
    panel(s, 489.2, 427.6, 'Bantuan BNPB yang tiba di Papua dan permohonan gubernur', 'data')
    tabel(s, 499.2, 145, 407.6, [('Barang', 1.15, 'l'), ('Permohonan', 1.1, 'c'), ('Tiba', .7, 'c'), ('Kebutuhan 690 jiwa', 1.35, 'c')],
          [['Tenda pengungsi', '15 buah', '15 set', TIBA], ['Kasur lipat', '4.000 buah', '–', ('690 buah', NAVY, True)], ['Selimut', '4.000 buah', '–', ('690 buah', NAVY, True)], ['Matras gulung', '4.000 buah', '–', ('690 buah', NAVY, True)], ['Velbed', '2.000 buah', '–', 'menyesuaikan kasur'],
           ['Biaya operasional', 'Rp2,5 miliar', '–', 'perlu dihitung ulang']], 29)
    teks(s, 499.2, 339, 407.6, 48, 'Gubernur Papua menyusun permohonan saat jumlah pengungsi masih bertambah. Kebutuhan dihitung satu barang untuk satu orang. Tanda – berarti barang belum tercatat tiba dalam laporan 14 Desember 2026.', 8.8, TEKS2, False, 'j', 'm', True)
    strip(s, 'Permohonan lain yang perlu dijawab', [('tanggap-darurat', 'Bupati Jayawijaya, 3 Desember', 'Meminta tenda, selimut, matras, makanan siap saji, sembako, perlengkapan kebersihan, pakaian, dan velbed.'),
           ('wilayah', 'Bupati Pegunungan Bintang, 8 Desember', 'Meminta Dana Siap Pakai, bahan makanan, tenda, matras, selimut, dan peralatan dapur umum untuk 776 pengungsi.'),
           ('kesehatan', 'Tim BNPB di Jayapura, 9 Desember', 'Meminta toilet portabel serta tenda di Bandara Wamena dan Bandara Sentani.')], y=412)


# ======================================================================= 14. keputusan Rakor Jayapura
KEP_JP = [
        ('kesehatan', 'Kebutuhan dasar dan layanan kesehatan', f'Sebanyak **6.352 jiwa** membutuhkan **{beras(6352)} kg beras** dan **{air(6352)} liter air bersih** per hari.', 'Pemerintah provinsi **menetapkan penanggung jawab** pangan, air bersih, jamban, dan pos kesehatan **di tiap titik pengungsian**.', 'Sekretaris Daerah Papua|Sekretaris Daerah Papua Pegunungan', '17 Desember'),
        ('tanggap-darurat', 'Distribusi bantuan', 'Papua Pegunungan menerima **4.201 alas tidur**. Kiriman ke Nduga **masih dalam perjalanan** dari Timika, sedangkan kiriman ke Pegunungan Bintang **belum tercatat**.', 'BNPB **menambah alas tidur dan selimut** serta **menetapkan jadwal kirim** ke Nduga dan Pegunungan Bintang. BPBD melaporkan pembagian ke tiap titik.', 'Deputi Logistik dan Peralatan BNPB|BPBD', '18 Desember'),
        ('wilayah', 'Evakuasi lintas provinsi melalui Jayapura', 'Sebanyak **4.681 orang** tiba di Jayapura sampai 10 Desember. Warga yang akan pulang **menunggu penerbangan** di posko dan bandara.', 'Kedua provinsi memakai **satu daftar pengungsi dan satu jadwal keberangkatan** serta menyediakan **ruang tunggu beratap dan toilet portabel** di Sentani.', 'BPBD Papua|Lanud Silas Papare|Daerah tujuan', '17 Desember'),
        ('kalender', 'Status darurat dan data pengungsi', 'Status Pegunungan Bintang berlaku **sampai 15 Desember**. Tim BNPB masih memverifikasi **8 posko paguyuban** di Wamena berisi **1.117 jiwa**.', 'Bupati Pegunungan Bintang **memastikan perpanjangan status**. Tim gabungan **menyelesaikan pendataan per nama dan per titik**.', 'Bupati Pegunungan Bintang|BPBD|Tim BNPB', '18 Desember')]


def h14(b):
    assert PV['Papua Pegunungan']['pengungsi'] + PV['Papua']['pengungsi'] == 6352
    s = K.halaman(b, [('Rapat Jayapura perlu menyepakati', 0), (' 4 langkah', 1), (' untuk menangani', 0), (' 6.352 pengungsi', 1), (' di Papua dan Papua Pegunungan', 0)], 'peringatan', 'Laporan Tim BNPB, 14 Desember 2026; SK Bupati Pegunungan Bintang 322; TNI AU, Desember 2026')
    keputusan(s, 'Rapat Koordinasi Papua dan Papua Pegunungan di Kantor Gubernur Papua, Rabu, 16 Desember 2026, pukul 19.20 WIT', KEP_JP, 84)


# ======================================================================= rekap lima provinsi, hanya versi per topik
def hrekap(b):
    JB = {'Papua Pegunungan': sum(math.ceil(w['pengungsi'] / 20) for w in (JWY, NDG, PBT)), 'Papua Barat Daya': sum(math.ceil(v / 20) for v in (256, 244, 77, 867)), 'Papua': sum(math.ceil(x[3] / 20) for x in JAYAPURA),
          'Papua Tengah': sum(math.ceil(x[3] / 20) for x in NABIRE), 'Papua Barat': math.ceil(23 / 20)}
    AT = {p: {k: sum(br[3].get(k, 0) for br in D['logistik']['progres']['baris'] if br[0] == 'tiba' and br[2] == p) for k in ('matras', 'kasur', 'velbed')} for p in PROV}
    TB = {p: sum(AT[p].values()) for p in PROV}; KR = {p: max(0, PV[p]['pengungsi'] - TB[p]) for p in PROV}
    assert TB == {'Papua Pegunungan': 4201, 'Papua Barat Daya': 352, 'Papua': 0, 'Papua Tengah': 1921, 'Papua Barat': 434} and sum(v > 0 for v in KR.values()) == 3 and sum(KR.values()) == 3243 and not any('selimut' in br[3] for br in D['logistik']['progres']['baris']), (TB, KR)
    s = K.halaman(b, [(f'{rb(TOT["pengungsi"])} pengungsi', 1), (' membutuhkan', 0), (f' {beras(TOT["pengungsi"])} kg beras per hari', 1), ('; tiga provinsi masih memerlukan', 0), (f' {rb(sum(KR.values()))} alas tidur', 1)], 'pengungsi', 'Laporan Tim BNPB, 14 Desember 2026')
    panel(s, 43.2, 400, 'Kebutuhan dasar per hari, 14 Desember 2026', 'tanggap-darurat')
    tabel(s, 53.2, 145, 380, [('Provinsi', 1.5, 'l'), ('Jiwa', .65, 'c'), ('Beras, kg', .85, 'c'), ('Air bersih, liter', 1.15, 'c'), ('Jamban', .7, 'c')],
          [[p, rb(PV[p]['pengungsi']), beras(PV[p]['pengungsi']), air(PV[p]['pengungsi']), rb(JB[p])] for p in PROV], 36, ['Jumlah', rb(TOT['pengungsi']), beras(TOT['pengungsi']), air(TOT['pengungsi']), rb(sum(JB.values()))])
    teks(s, 53.2, 371, 380, 38, KET_BUTUH, 8.6, TEKS2, False, 'j', 't', True)
    panel(s, 463.2, 453.6, 'Alas tidur dari BNPB yang tiba di tiap provinsi (Unit)', 'data')
    tabel(s, 473.2, 145, 433.6, [('Provinsi', 1.5, 'l'), ('Matras', .7, 'c'), ('Kasur', .7, 'c'), ('Velbed', .7, 'c'), ('Jumlah tiba', 1.0, 'c'), ('Masih diperlukan', 1.45, 'c')],
          [[p] + [rb(AT[p][k] or None) for k in ('matras', 'kasur', 'velbed')] + [rb(TB[p] or None), (rb(KR[p]), MERAH, True) if KR[p] else sel_pil('Mencukupi', *HH, 'cek-putih')] for p in PROV], 36,
          ['Jumlah'] + [rb(sum(AT[p][k] for p in PROV)) for k in ('matras', 'kasur', 'velbed')] + [rb(sum(TB.values())), rb(sum(KR.values()))])
    teks(s, 473.2, 371, 433.6, 38, 'Perhitungan memakai satu alas tidur untuk satu pengungsi. Tanda – berarti barang belum tercatat tiba dalam laporan 14 Desember 2026.', 8.6, TEKS2, False, 'l', 't', True)
    strip(s, 'Bantuan yang perlu dipastikan', [('tanggap-darurat', '4 tenda untuk Papua Barat Daya', 'Tenda untuk Kota Sorong dan Sorong Selatan masih di Jayapura. Kapal laut mengangkutnya pada 16 Desember.'),
                                                  ('wilayah', 'Bantuan untuk Nduga dan Kaimana', 'Barang untuk kedua kabupaten masih dalam perjalanan per 14 Desember 2026.'),
                                                  ('data', 'Penerimaan selimut', 'Laporan 14 Desember belum mencatat selimut yang tiba di lima provinsi.')], y=418)


# ======================================================================= bencana alam per provinsi (pemilik 15 Desember 2026: bab Bencana Alam dan Konflik Sosial)
BLN_P = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
tgl = lambda d: f'{int(d[8:])} {BLN_P[int(d[5:7]) - 1]} {d[:4]}'
NAMA_KAB = lambda k: ' '.join(w if w == 'dan' else w.capitalize() for w in k.lower().split())
ALAM_P = {
    'pt': dict(nama='Papua Tengah', kode='94', kab=['NABIRE', 'MIMIKA', 'PANIAI', 'DEIYAI', 'DOGIYAI', 'INTAN JAYA', 'PUNCAK JAYA', 'PUNCAK'],
               pengungsi=([('Nabire', '94|Nabire|Nabire')], 'Distrik Nabire, lokasi Mapolres Nabire dan Makorem 173,'),
               # Katalog Gempabumi Signifikan dan Merusak 1821-2025 BMKG; tanggal dan magnitudo diperiksa ke katalog
               gempa=[('2025-09-19', 6.6, 'Nabire', '**13 orang luka**; bandara, kantor bupati, dan 1 jembatan rusak; listrik dan telekomunikasi terputus'),
                      ('2004-11-26', 7.1, 'Nabire', '**13 orang meninggal**; **107 rumah rusak parah**, 17 gedung pemerintahan dan sekolah rusak'),
                      ('2004-02-06', 7.0, 'Nabire', '**37 orang meninggal**, **682 orang luka**, dan **2.678 bangunan** rusak; landas pacu bandara rusak'),
                      ('1994-04-25', 6.5, 'Paniai', 'Beberapa bangunan rusak di Paniai')],
               tahun=[('karhutla', 'Kebakaran hutan dan lahan, Nabire', '**3 kejadian** pada 20 Agustus, 19 September, dan 7 Oktober 2026; kejadian 20 Agustus merusak **4 rumah**.'),
                      ('kekeringan', 'Kekeringan, Puncak', 'Kekeringan tercatat pada **18 Agustus 2026**.')]),
    'pa': dict(nama='Provinsi Papua', kode='91', kab=['JAYAPURA', 'KOTA JAYAPURA', 'KEEROM', 'SARMI', 'MAMBERAMO RAYA', 'WAROPEN', 'KEPULAUAN YAPEN', 'BIAK NUMFOR', 'SUPIORI'],
               pengungsi=([('Sentani', '91|Jayapura|Sentani'), ('Abepura', '91|Kota Jayapura|Abepura'), ('Jayapura Selatan', '91|Kota Jayapura|Jayapura Selatan')], 'Distrik Sentani, Abepura, dan Jayapura Selatan, lokasi lima posko,'),
               gempa=[('2025-10-16', 6.4, 'Sarmi', '**20 rumah** dan **8 kantor** rusak berat; **30 rumah** rusak ringan'),
                      ('2025-08-12', 6.3, 'Sarmi', '1 gereja rusak berat, 1 jembatan retak, dan 2 rumah rusak'),
                      ('2023-02-09', 5.2, 'Kota Jayapura', '**4 orang meninggal**; kafe di Dok II roboh ke laut'),
                      ('2019-06-20', 6.3, 'Mamberamo Raya', '**33 rumah** rusak berat di Sarmi'),
                      ('2010-06-16', 7.1, 'Kepulauan Yapen', '**16 orang meninggal** dan **75 orang luka**'),
                      ('1996-02-17', 8.1, 'Biak Numfor', 'Gempa dan tsunami: **108 orang meninggal**, **58 orang hilang**, **5.043 rumah** rusak')],
               tahun=[('banjir', 'Banjir, Kabupaten Jayapura', 'Banjir pada **28 Maret 2026** merendam **321 rumah**.'),
                      ('gelombang-abrasi', 'Gelombang pasang, Waropen', 'Gelombang pasang pada **18 Maret 2026** merusak **5 rumah**.'),
                      ('gempa', 'Gempa bumi, Sarmi', 'Gempa pada **24 Juli 2026** merusak **8 rumah**.'),
                      ('karhutla', 'Kebakaran hutan dan lahan, Kota Jayapura', 'Kebakaran tercatat pada **30 November 2026**.')])}
_KM = {(b['tanggal'], b['magnitudo']) for b in json.loads((AKAR / 'public/gempa/data/katalog_merusak.json').read_text(encoding='utf-8'))['baris']}
for _p in ALAM_P.values():
    for _g in _p['gempa']: assert (_g[0], _g[1]) in _KM, _g
    _R = [k for k in LALU + ALAM if (k['kab'] or '').upper() in _p['kab']]
    _p['bl'] = [k for k in _R if k['jenis'] in ('BANJIR', 'TANAH LONGSOR')]
    _p['md'] = sum(n0(k['meninggal']) + n0(k['hilang']) for k in _p['bl'])
    _KC = [k for k in PR['kec'] if k.startswith(_p['kode'] + '|')]; _p['nkec'] = len(_KC)
    _p['kb'] = [k for k in _KC if max(PR['kec'][k]['b'][i16:]) >= 1]; _p['kl'] = [k for k in _KC if max(PR['kec'][k]['l'][i16:]) >= 1]
    _bln = [int(k['tanggal'][5:7]) for k in _p['bl']]
    _p['musim'] = max(((sum(1 for m in _bln if (m - a) % 12 < 3), a) for a in range(1, 13)))
PT_A, PA_A = ALAM_P['pt'], ALAM_P['pa']
assert len(PT_A['bl']) == 24 and PT_A['md'] == 26 and len(PA_A['bl']) == 62 and PA_A['md'] == 207, (len(PT_A['bl']), PT_A['md'], len(PA_A['bl']), PA_A['md'])
WASPADA_G = {
    'pt': [('gempa', 'Gempa kuat berulang', 'Katalog BMKG mencatat 4 gempa merusak di Nabire dan Paniai sejak 1994; semuanya bermagnitudo 6,5 atau lebih.'),
           ('rumah', 'Bangunan tempat pengungsian', 'Pengungsi tinggal di Mapolres Nabire dan Makorem 173 serta di tenda; jalur keluar bangunan perlu tetap terbuka.'),
           ('karhutla', 'Kebakaran pada Agustus–Oktober', 'Tiga kebakaran hutan dan lahan di Nabire pada 2026 terjadi pada Agustus–Oktober.')],
    'pa': [('gempa', 'Gempa merusak di Sarmi', 'Gempa merusak terjadi di Sarmi pada Agustus dan Oktober 2025, kemudian pada Juli 2026.'),
           ('tsunami', 'Tsunami di pantai utara', 'Gempa Biak 1996 bermagnitudo 8,1 disertai tsunami; 108 orang meninggal dan 58 orang hilang.'),
           ('rumah', 'Posko di Kota Jayapura', 'Gempa Kota Jayapura 9 Februari 2023 menelan 4 jiwa; dua posko pengungsian berada di kota ini.')]}
NM_LV = lambda v: LEVEL[v][2] if v else 'Normal'
TERPARAH = {'pt': 'terbanyak di Nabire dan Mimika', 'pa': '187 di antaranya di Sentani 2019'}
JUDUL_G = {'pt': [('Dua gempa Nabire pada 2004 menelan', 0), (' 50 jiwa', 1), ('; gempa M6,6 pada September 2025 melukai', 0), (' 13 orang', 1)],
           'pa': [('Gempa dan tsunami Biak 1996 menelan', 0), (' 108 jiwa', 1), (' dan 58 orang hilang; dua gempa Sarmi 2025 merusak', 0), (' 50 rumah', 1)]}


def alam_bl(b, kunci):
    P = ALAM_P[kunci]; BL_ = P['bl']; nm = P['nama']
    s = K.halaman(b, [(f'Banjir dan longsor di {nm} sejak 2016 menyebabkan', 0), (f' {P["md"]} orang meninggal dan hilang', 1), (f'; {TERPARAH[kunci]}', 0)], 'banjir',
                  f'Data Bencana Indonesia BNPB, 15 Desember 2026; {S_P}')
    br = []; sm = lambda L, f: sum(n0(k[f]) for k in L)
    for kb in sorted({k['kab'].upper() for k in BL_}, key=lambda x: (-sum(1 for k in BL_ if k['kab'].upper() == x), x)):
        L = [k for k in BL_ if k['kab'].upper() == kb]; KC = [k for k in PR['kec'] if k.startswith(P['kode'] + '|' + NAMA_KAB(kb) + '|')]
        nb = sum(1 for k in KC if k in P['kb'])
        br.append([NAMA_KAB(kb).replace('Kota Jayapura', 'Kota Jayapura').replace('Kepulauan', 'Kep.'), rb(sum(1 for k in L if k['jenis'] == 'BANJIR')), rb(sum(1 for k in L if k['jenis'] == 'TANAH LONGSOR')),
                   (rb(sm(L, 'meninggal') + sm(L, 'hilang')), MERAH, True) if sm(L, 'meninggal') + sm(L, 'hilang') else '–', rb(sm(L, 'rumah_rusak')) if sm(L, 'rumah_rusak') else '–', rb(sm(L, 'terendam')) if sm(L, 'terendam') else '–',
                   (f'{nb} dari {len(KC)}', NAVY, True) if nb else f'0 dari {len(KC)}'])
    assert sum(int(r[1]) + int(r[2]) for r in br) == len(BL_)
    panel(s, 43.2, 520, f'Banjir dan longsor per kabupaten/kota, 2016–13 Desember 2026', 'data')
    hb = min(28, (240 - 33.1) / (len(br) + 1))
    tabel(s, 53.2, 145, 500, [('Kabupaten/kota', 102, 'l'), ('Banjir', 48, 'c'), ('Longsor', 50, 'c'), ('Korban jiwa', 66, 'c'), ('Rumah rusak', 70, 'c'), ('Terendam', 60, 'c'), ('Kecamatan Waspada', 104, 'c')],
          br, hb, grup=[('', 1), ('Jumlah kejadian', 2), ('Dampak', 3), ('Prakiraan banjir', 1)], total= ['Jumlah', rb(sum(int(r[1]) for r in br)), rb(sum(int(r[2]) for r in br)), rb(P['md']), rb(sm(BL_, 'rumah_rusak')), rb(sm(BL_, 'terendam')), f'{len(P["kb"])} dari {P["nkec"]}'])
    teks(s, 53.2, 145 + 16.5 + 16.6 + hb * (len(br) + 1) + 4, 500, 24, 'Korban jiwa: orang meninggal dan hilang. Kecamatan Waspada: kecamatan berprakiraan banjir Waspada atau lebih tinggi pada 16–17 Desember dari seluruh kecamatan di kabupaten/kota itu.', 8.4, TEKS2, False, 'l', 't', True)
    BES = sorted([k for k in BL_ if n0(k['meninggal']) + n0(k['hilang']) >= 2], key=lambda k: -(n0(k['meninggal']) + n0(k['hilang'])))
    panel(s, 583.2, 333.6, 'Kejadian dengan 2 korban jiwa atau lebih', 'peringatan')
    tabel(s, 593.2, 145, 313.6, [('Tanggal', 1.45, 'l'), ('Kab/kota', 1.25, 'l'), ('Jenis', .8, 'c'), ('Korban jiwa', .9, 'c')],
          [[tgl(k['tanggal']), NAMA_KAB(k['kab']), 'Banjir' if k['jenis'] == 'BANJIR' else 'Longsor', (rb(n0(k['meninggal']) + n0(k['hilang'])), MERAH, True)] for k in BES], min(34, (240 - 16.6) / len(BES)))
    n, a = P['musim']; bl3 = f'{BLN_P[a - 1]}–{BLN_P[(a + 1) % 12]}'
    LK, ket = P['pengungsi']; vb = max(cuaca(k)[0] for _, k in LK); vl = max(cuaca(k)[1] for _, k in LK)
    strip(s, 'Yang perlu diwaspadai', [('kalender', f'{n} dari {len(BL_)} kejadian', f'Banjir dan longsor di {nm} paling sering terjadi pada {bl3}.'),
                                       ('cuaca-ekstrem', 'Prakiraan 16–17 Desember', f'{len(P["kb"])} dari {P["nkec"]} kecamatan berprakiraan banjir Waspada atau lebih tinggi; {len(P["kl"])} kecamatan berprakiraan longsor Waspada atau lebih tinggi.'),
                                       ('pengungsi', 'Lokasi pengungsian', f'{ket} berprakiraan banjir {NM_LV(vb)} dan longsor {NM_LV(vl)} pada 16–17 Desember.')], y=418)


def alam_gempa(b, kunci):
    P = ALAM_P[kunci]; nm = P['nama']
    s = K.halaman(b, JUDUL_G[kunci], 'gempa', 'Katalog Gempabumi Signifikan dan Merusak BMKG, 2025; Data Bencana Indonesia BNPB, 15 Desember 2026')
    panel(s, 43.2, 560, f'Gempa merusak di {nm}, 1990–2025', 'gempa')
    G = P['gempa']; h = min(62, (410 - 145 - 16.6) / len(G))
    tabel(s, 53.2, 145, 540, [('Tanggal', 1.05, 'l'), ('Wilayah', 1.05, 'l'), ('Magnitudo', .72, 'c'), ('Korban dan kerusakan', 3.0, 'l')],
          [[tgl(d), w, (f'{m:.1f}'.replace('.', ','), NAVY, True), sel_isi(t, 9.2)] for d, m, w, t in G], h)
    panel(s, 623.2, 293.6, f'Bencana alam lain pada 2026', 'cuaca-ekstrem')
    T = P['tahun']; hh = min(66, (410 - 145) / len(T))
    for i, (ik, j, t) in enumerate(T):
        y = 145 + i * hh; ikon(s, ik, 633.2, y + 6, 30, 'E6EAF0', .6); teks(s, 671, y + 2, 236, 18, j, 10.4, INK, True, bungkus=True)
        teks(s, 671, y + 21, 236, hh - 28, kaya(t, '3A4656'), 9.2, al='l', an='t', bungkus=True, sp=1.05)
        if i < len(T) - 1: garis(s, 633.2, y + hh - 4, 906.8, y + hh - 4)
    strip(s, 'Yang perlu diwaspadai', WASPADA_G[kunci], y=418)



# ======================================================================= Rakor malam: fokus Provinsi Papua (pemilik 15 Desember 2026)
J_PA = PV['Papua']['pengungsi']; assert J_PA == 690
KEP_PA = [
        ('kesehatan', 'Kebutuhan dasar pengungsi', f'Sebanyak **690 jiwa** di 5 posko membutuhkan **{beras(690)} kg beras** dan **{air(690)} liter air bersih** per hari serta **{sum(int(jamban(j)) for j in (315, 202, 82, 62, 29))} jamban**.', 'Pemerintah Provinsi Papua **menetapkan penanggung jawab** pangan, air bersih, jamban, dan pos kesehatan **di tiap posko**.', 'Sekretaris Daerah Papua|BPBD Papua', '17 Desember'),
        ('tanggap-darurat', 'Bantuan yang belum tiba', 'Papua baru menerima **15 tenda**. Kasur lipat, selimut, matras, dan velbed dari permohonan gubernur **belum tercatat tiba**.', 'Gubernur **menghitung ulang permohonan untuk 690 jiwa**, kemudian BNPB **menetapkan jumlah dan jadwal pengiriman**.', 'BPBD Papua|Deputi Logistik dan Peralatan BNPB', '18 Desember'),
        ('wilayah', 'Pemulangan warga melalui Jayapura', 'Sebanyak **4.681 orang** tiba di Jayapura sampai 10 Desember. Warga yang akan pulang **menunggu penerbangan** di posko dan bandara.', 'Pemerintah Provinsi Papua memakai **satu daftar pengungsi dan satu jadwal keberangkatan**, serta menyediakan **ruang tunggu beratap dan toilet portabel** di Sentani.', 'BPBD Papua|Lanud Silas Papare|Daerah tujuan', '17 Desember'),
        ('kalender', 'Status darurat dan data pengungsi', 'Status tanggap darurat Papua berlaku **sejak 3 Desember**; tanggal berakhirnya **belum tercatat**. Jumlah pengungsi berubah setiap hari.', 'Gubernur **memastikan masa berlaku status**, dan BPBD **mendata pengungsi per nama di tiap posko**.', 'Gubernur Papua|BPBD Papua', '17 Desember'),
        ('cuaca-ekstrem', 'Kesiapsiagaan musim hujan', f'Distrik Sentani, Abepura, dan Jayapura Selatan berprakiraan **banjir {NM_LV(max(cuaca(k)[0] for _, k in PA_A["pengungsi"][0]))} dan longsor {NM_LV(max(cuaca(k)[1] for _, k in PA_A["pengungsi"][0]))}** pada 16–17 Desember. Banjir bandang Sentani 2019 menyebabkan **105 orang meninggal dan 82 orang hilang**.', 'BPBD Papua dan BPBD Kabupaten Jayapura **memantau peringatan dini BMKG** dan **menyiapkan jalur evakuasi** dari lima posko.', 'BPBD Papua|BPBD Kab. Jayapura', '17 Desember')]


def hr_pa(b):
    # versi --ringkas: kalimat dipadatkan (pemilik 16 Desember 2026: "lebih to the point dan ga bertele-tele")
    F_R = [('wilayah', 'Kondisi umum Tanah Papua', f'Tanah Papua mencatat **{len(ALAM)} bencana alam** pada 2026. Bencana sosial menyebabkan **{MD_T} orang meninggal**{MD_KET}; **{rb(TOT["pengungsi"])} orang** masih mengungsi.'),
           ('cuaca-ekstrem', 'Bencana alam', f'Pada 16–17 Desember, **{len(PA_A["kb"])} dari {PA_A["nkec"]} kecamatan** berprakiraan banjir Waspada atau lebih tinggi. Sejak 2016, banjir dan longsor menyebabkan **{PA_A["md"]} orang meninggal dan hilang**.'),
           ('peringatan', 'Konflik sosial', f'Kerusuhan di **Kota Jayapura** menyebabkan **{JPR["md"]} orang meninggal** dan merusak **4 rumah** serta **22 ruko**.'),
           ('pengungsi', 'Pengungsi', '**690 jiwa** dari Papua Pegunungan tinggal di **5 posko** di Kota dan Kabupaten Jayapura.'),
           ('data', 'Bantuan BNPB', 'Papua baru menerima **15 tenda**; kasur, selimut, dan matras **belum tiba**.'),
           ('kalender', 'Status darurat', 'Tanggap darurat berlaku **sejak 3 Desember**; tanggal berakhirnya **belum tercatat**.')]
    F = [('wilayah', 'Kondisi umum Tanah Papua', f'Tanah Papua mencatat **{len(ALAM)} bencana alam** pada 2026. Bencana sosial di **{len(KAB)} kabupaten/kota** menyebabkan **{MD_T} orang meninggal**{MD_KET}; **{rb(TOT["pengungsi"])} orang** masih mengungsi.'),
               ('cuaca-ekstrem', 'Bencana alam di Provinsi Papua', f'Banjir dan longsor sejak 2016 menyebabkan **{PA_A["md"]} orang meninggal dan hilang**. Pada 16–17 Desember, **{len(PA_A["kb"])} dari {PA_A["nkec"]} kecamatan** berprakiraan banjir Waspada atau lebih tinggi.'),
               ('peringatan', 'Konflik sosial di Provinsi Papua', f'Kerusuhan di **Kota Jayapura** menyebabkan **{JPR["md"]} orang meninggal** serta merusak **4 rumah** dan **22 ruko** di Waena, USTJ, dan Angkasapura.'),
               ('pengungsi', 'Pengungsi di Jayapura', f'Sebanyak **690 jiwa** dari Papua Pegunungan tinggal di **5 posko** dan membutuhkan **{beras(690)} kg beras** dan **{air(690)} liter air bersih** per hari.'),
               ('data', 'Bantuan BNPB', 'Papua menerima **15 tenda**; kasur lipat, selimut, matras, dan velbed dari permohonan gubernur **belum tercatat tiba**.'),
               ('kalender', 'Status darurat', 'Status tanggap darurat Provinsi Papua berlaku **sejak 3 Desember**; tanggal berakhirnya **belum tercatat**.')]
    ringkasan(b, [('Rapat Jayapura perlu memastikan kebutuhan', 0), (' 690 pengungsi', 1), (' di Provinsi Papua dan menyepakati', 0), (' 5 langkah', 1)],
              'Fokus rapat: pengungsi, bantuan, pemulangan, dan musim hujan', 'Rapat membahas kebutuhan dasar di lima posko, bantuan yang belum tiba, pemulangan warga melalui Jayapura, serta kesiapsiagaan banjir dan longsor.',
              F_R if RINGKAS else F, KEP_PA)


def hk_pa(b):
    kejadian(b, [('Kerusuhan di Kota Jayapura menyebabkan', 0), (f' {JPR["md"]} orang meninggal', 1), ('; Jayapura menampung', 0), (' 690 pengungsi', 1), (' dari Papua Pegunungan', 0)], f'{S_K}; Laporan Harian BNPB, 3 Desember 2026; {S_T}',
             ('91',), (138.9, 141.1, -3.4, -2.2), [('Kota Jayapura', '', .55, .06), ('Jayapura', '', .03, .70)],
             [('Kota dan Kab. Jayapura', 'Kerusuhan di Kota Jayapura merusak **4 rumah** dan **22 ruko** di **Waena, USTJ, dan Angkasapura**. Seorang anggota Polri meninggal karena **serangan jantung** saat mengevakuasi korban. Jayapura menjadi **tujuan evakuasi** warga dari Wamena dan Oksibil.', JPR)],
             [('kalender', 'Status tanggap darurat', 'Gubernur Papua menetapkan status tanggap darurat bencana sosial sejak 3 Desember 2026.'),
              ('pengungsi', '4.681 orang tiba di Jayapura', 'Pesawat TNI AU mengangkut warga dari Wamena dan Oksibil sampai 10 Desember 2026.'),
              ('wilayah', '690 orang di 5 posko', 'Kota Jayapura menampung 344 orang di 2 posko dan Kabupaten Jayapura 346 orang di 3 posko di Sentani.')], 150)


def h13_pa(b):
    s = K.halaman(b, [('Papua baru menerima', 0), (' 15 tenda', 1), ('; kasur, selimut, dan matras untuk', 0), (' 690 pengungsi', 1), (' belum tercatat tiba', 0)], 'tanggap-darurat', f'{S_T}; surat Gubernur Papua Nomor 300.2.1/15301/SET')
    panel(s, 43.2, 540, 'Bantuan BNPB yang tiba di Papua dan permohonan gubernur', 'data')
    tabel(s, 53.2, 145, 520, [('Barang', 1.2, 'l'), ('Permohonan', 1.1, 'c'), ('Tiba per 14 Desember', 1.1, 'c'), ('Kebutuhan 690 jiwa', 1.3, 'c')],
          [['Tenda pengungsi', '15 buah', '15 set', TIBA], ['Kasur lipat', '4.000 buah', '–', ('690 buah', NAVY, True)], ['Selimut', '4.000 buah', '–', ('690 buah', NAVY, True)], ['Matras gulung', '4.000 buah', '–', ('690 buah', NAVY, True)],
           ['Velbed', '2.000 buah', '–', 'menyesuaikan kasur'], ['Biaya operasional', 'Rp2,5 miliar', '–', 'perlu dihitung ulang']], 40)
    teks(s, 53.2, 420, 520, 40, 'Kebutuhan dihitung satu barang untuk satu orang. Tanda – berarti barang belum tercatat tiba dalam laporan Tim BNPB 14 Desember 2026.', 8.8, TEKS2, False, 'l', 't', True)
    panel(s, 603.2, 313.6, 'Hal yang perlu dijawab dalam rapat', 'ringkasan')
    ISI = [('pengungsi', 'Jumlah pengungsi sudah berubah', 'Gubernur menyusun permohonan saat pengungsi masih bertambah. Pengungsi di Jayapura turun dari 1.934 jiwa pada 11 Desember menjadi 690 jiwa pada 14 Desember.'),
           ('data', 'Keterbatasan APBD', 'Pemerintah Provinsi Papua menyampaikan keterbatasan dana APBD untuk memenuhi kebutuhan dasar pengungsi dan meminta biaya operasional Rp2,5 miliar.'),
           ('kesehatan', 'Tim BNPB di Jayapura, 9 Desember', 'Meminta toilet portabel serta tenda di Bandara Sentani untuk warga yang menunggu penerbangan.')]
    for i, (ik, j, tx) in enumerate(ISI):
        y = 143 + i * 118; ikon(s, ik, 613.2, y + 10, 34, 'E6EAF0', .56); teks(s, 659, y + 4, 248, 18, j, 11, INK, True); teks(s, 659, y + 25, 248, 84, tx, 9.6, TEKS2, False, 'j', 't', True, sp=1.06)
        if i < 2: garis(s, 613.2, y + 112, 906.8, y + 112)


def h14_pa(b):
    s = K.halaman(b, [('Rapat Jayapura perlu menyepakati', 0), (' 5 langkah', 1), (' untuk menangani', 0), (' 690 pengungsi', 1), (' di Provinsi Papua', 0)], 'peringatan', f'{S_T}; SK Gubernur Papua 100.3.3.1/KEP.265; TNI AU, Desember 2026')
    keputusan(s, 'Rapat Koordinasi Penanganan Bencana Sosial Provinsi Papua di Kantor Gubernur Papua, Rabu, 16 Desember 2026, pukul 19.20 WIT', KEP_PA)



def hfoto(b):
    s = K.halaman(b, [('Tim BNPB menyerahkan', 0), (' bantuan logistik', 1), (' kepada Pemerintah Provinsi Papua Tengah dan meninjau', 0), (' posko Polres Nabire', 1)], 'tanggap-darurat', 'Dokumentasi Tim BNPB, Desember 2026')
    F = AKAR / 'data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/masukan/foto-151226'
    for i, n in enumerate(('penyerahan', 'tinjau-posko')):
        s.shapes.add_picture(str(F / f'{n}.png'), pt(480 - 10 - 394 + i * 414), pt(106), pt(394), pt(394))


def hfoto_pa(b):
    s = K.halaman(b, [('Tim BNPB meninjau pengungsi di', 0), (' Posko Tabita', 1), (' dan', 0), (' Posko AURI', 1), (' di Kabupaten Jayapura', 0)], 'tanggap-darurat', 'Dokumentasi Tim BNPB, 9 Desember 2026')
    F = AKAR / 'data/laporan-bnpb/insidental/konflik-mimika-2026-12-05/masukan/foto-161226'
    for i, n in enumerate(('foto-pos-tabita', 'foto-pos-auri')):
        s.shapes.add_picture(str(F / f'{n}.jpg'), pt(480 - 10 - 394 + i * 414), pt(106), pt(394), pt(394))


# ======================================================================= bab bencana alam lengkap (pemilik 15 Desember 2026: "bikin yang lengkap, ada peta hotspot")
KH_P = json.loads((SINI / 'data' / 'karhutla_papua.json').read_text(encoding='utf-8'))
ALAM_P['pt'].update(batas=(134.45, 138.5, -5.3, -2.55), geser=3)
ALAM_P['pa'].update(batas=(134.2, 141.1, -4.2, 1.05), geser=0)
KEL_J = [('Banjir', ('BANJIR',), '1F5FA8'), ('Tanah longsor', ('TANAH LONGSOR',), '8A5A2B'), ('Karhutla', ('KEBAKARAN HUTAN DAN LAHAN',), 'E8743B'),
         ('Gempa bumi', ('GEMPABUMI',), '6B4FA0'), ('Lainnya', ('KEKERINGAN', 'CUACA EKSTREM', 'GELOMBANG PASANG DAN ABRASI', 'ERUPSI GUNUNG API'), '9AA5B4')]
for _p in ALAM_P.values():
    _p['semua'] = [k for k in LALU + ALAM if (k['kab'] or '').upper() in _p['kab']]
    assert all(any(k['jenis'] in j for _, j, _ in KEL_J) for k in _p['semua']), {k['jenis'] for k in _p['semua']}
LV_W = {0: ('EEF3F9', 'Normal'), 1: ('F6D9B5', 'Waspada'), 2: ('E8894A', 'Siaga'), 3: ('B84E08', 'Awas')}
pil_lv = lambda v: sel_pil(LV_W[v][1], LEVEL[v][0], {3: '8F3F07', 2: 'B84E08', 1: '9A5B1E'}[v], 'awas-putih') if v else sel_pil('Normal', *HH, 'cek-putih')


POS_LBL = {'pt': {'Nabire': (.02, .05), 'Intan Jaya': (.40, .02), 'Puncak Jaya': (.70, .12), 'Puncak': (.70, .58), 'Paniai': (.02, .40),
                  'Dogiyai': (.02, .64), 'Deiyai': (.05, .80), 'Mimika': (.42, .90)},
           'pa': {'Supiori': (.02, .04), 'Biak Numfor': (.30, .04), 'Kepulauan Yapen': (.02, .36), 'Waropen': (.06, .62), 'Mamberamo Raya': (.30, .84),
                  'Sarmi': (.52, .22), 'Jayapura': (.56, .60), 'Kota Jayapura': (.70, .42), 'Keerom': (.70, .84)}}


def alam_tahun(b, kunci):
    P = ALAM_P[kunci]; R = P['semua']; nm = P['nama']; TH = list(range(2016, 2027))
    hit = lambda j, y: sum(1 for k in R if k['jenis'] in j and int(k['tanggal'][:4]) == y)
    seri = [(n, [hit(j, y) for y in TH]) for n, j, _ in KEL_J]; jml = [sum(v[i] for _, v in seri) for i in range(len(TH))]
    nb = sum(1 for k in R if k['jenis'] == 'BANJIR'); ym = TH[jml.index(max(jml))]
    s = K.halaman(b, [(f'{nm} mencatat', 0), (f' {len(R)} kejadian bencana alam', 1), (' sejak 2016; banjir paling sering terjadi dengan', 0), (f' {nb} kejadian', 1)], 'data',
                  'Data Bencana Indonesia BNPB, 15 Desember 2026')
    panel(s, 43.2, 520, 'Kejadian bencana alam per tahun, 2016–13 Desember 2026', 'kalender')
    kolom(s, 53.2, 152, 500, 238, [str(y) for y in TH], seri, [w for *_, w in KEL_J], max(jml) * 1.18, sumbu=18, jumlah=jml)
    lw = 500 / len(KEL_J)
    for i, (n, _, w) in enumerate(KEL_J):
        x = 53.2 + i * lw + (lw - lebar(n, 8.2, False) - 14) / 2; kotak(s, x, 400, 9, 9, w); teks(s, x + 13, 396, lw, 16, n, 8.2, TEKS2)
    sm = lambda L, f: sum(n0(k[f]) for k in L)
    panel(s, 583.2, 333.6, 'Jumlah per jenis bencana', 'data')
    br = []
    for n, j, _ in KEL_J:
        L = [k for k in R if k['jenis'] in j]
        if L: br.append([n, rb(len(L)), (rb(sm(L, 'meninggal') + sm(L, 'hilang')), MERAH, True) if sm(L, 'meninggal') + sm(L, 'hilang') else '–', rb(sm(L, 'rumah_rusak')) if sm(L, 'rumah_rusak') else '–', rb(sm(L, 'terendam')) if sm(L, 'terendam') else '–'])
    tabel(s, 593.2, 145, 313.6, [('Jenis', 1.3, 'l'), ('Kejadian', .9, 'c'), ('Korban jiwa', 1.0, 'c'), ('Rumah rusak', 1.05, 'c'), ('Terendam', .95, 'c')], br, 34, grup=[('', 2), ('Dampak', 3)], total=
          ['Jumlah', rb(len(R)), rb(sm(R, 'meninggal') + sm(R, 'hilang')), rb(sm(R, 'rumah_rusak')), rb(sm(R, 'terendam'))])
    n26 = jml[-1]; NJ = {'KEBAKARAN HUTAN DAN LAHAN': 'kebakaran hutan dan lahan', 'GEMPABUMI': 'gempa bumi', 'TANAH LONGSOR': 'tanah longsor', 'CUACA EKSTREM': 'cuaca ekstrem', 'GELOMBANG PASANG DAN ABRASI': 'gelombang pasang'}
    J26 = {}
    for k in R:
        if k['tanggal'][:4] == '2026': J26[k['jenis']] = J26.get(k['jenis'], 0) + 1
    j26 = ', '.join(f'{v} {NJ.get(j, j.lower())}' for j, v in sorted(J26.items(), key=lambda x: -x[1]))
    teks(s, 593.2, 145 + 33.1 + 34 * len(br) + 30, 313.6, 14, 'Korban jiwa: orang meninggal dan hilang.', 8.2, TEKS2)
    strip(s, 'Yang perlu diketahui', [('kalender', f'Terbanyak pada {ym}', f'{nm} mencatat {max(jml)} kejadian bencana alam pada {ym}.'),
                                      ('peringatan', 'Tahun 2026', f'Tercatat {n26} kejadian sampai 13 Desember: {j26}.'),
                                      ('data', 'Satu baris per kabupaten/kota', 'Kejadian yang melanda beberapa kabupaten/kota dihitung satu kali di tiap kabupaten/kota.')], y=418)


def alam_prakiraan(b, kunci):
    P = ALAM_P[kunci]; nm = P['nama']; br = []; W = {}
    nkab = lambda kb: NAMA_KAB(kb)
    for kb in sorted(P['kab'], key=lambda x: NAMA_KAB(x)):
        KC = [k for k in PR['kec'] if k.startswith(P['kode'] + '|' + nkab(kb) + '|')]
        if not KC: continue
        vb = max(max(PR['kec'][k]['b'][i16:]) for k in KC); vl = max(max(PR['kec'][k]['l'][i16:]) for k in KC); h3 = max(max(PR['kec'][k]['h3d'][i16:]) for k in KC)
        nb = sum(1 for k in KC if k in P['kb']); W[nkab(kb)] = LV_W[vb][0]
        br.append((vb, vl, h3, [nkab(kb).replace('Kepulauan', 'Kep.'), pil_lv(vb), pil_lv(vl), f'{rb(h3)} mm', f'{nb} dari {len(KC)}']))
    br.sort(key=lambda r: (-r[0], -r[1], -r[2])); KS = [k for k in PR['kec'] if k.startswith(P['kode'] + '|') and max(PR['kec'][k]['b'][i16:]) >= 2]
    s = K.halaman(b, [('Pada 16–17 Desember,', 0), (f' {len(P["kb"])} dari {P["nkec"]} kecamatan', 1), (' berprakiraan banjir Waspada atau lebih tinggi', 0)] + ([('; ', 0), (f'{len(KS)} di antaranya Siaga atau Awas', 1)] if KS else []),
                  'cuaca-ekstrem', S_P)
    panel(s, 43.2, 410, 'Prakiraan banjir tertinggi per kabupaten/kota', 'banjir')
    PAPUA = ('91', '92', '93', '94', '95', '96'); bt = P['batas']; mw = 390; mh = min(300, mw * (bt[3] - bt[2]) / (bt[1] - bt[0]))
    m = Peta(s, 53.2, 145 + (300 - mh) / 2, mw, mh, geo(PAPUA), bt, (P['kode'],), W)
    if kunci in POS_LBL:
        LVB = {r[3][0].replace('Kep.', 'Kepulauan'): r[0] for r in br}
        m.label([(n, NM_LV(LVB[n]) if LVB.get(n) else 'Normal', {3: '8F3F07', 2: 'B84E08', 1: 'C98A4B'}.get(LVB.get(n), NAVY), 'banjir', fx, fy) for n, (fx, fy) in POS_LBL[kunci].items()])
    legenda(s, 53.2, 390, 452, 'Prakiraan banjir 16–17 Desember', [(LV_W[v][0], LV_W[v][1]) for v in (0, 1, 2, 3)])
    panel(s, 473.2, 443.6, 'Prakiraan per kabupaten/kota', 'cuaca-ekstrem')
    tabel(s, 483.2, 145, 423.6, [('Kabupaten/kota', 1.15, 'l'), ('Banjir', .95, 'c'), ('Longsor', .95, 'c'), ('3 hari', .85, 'c'), ('Kecamatan Waspada', 1.4, 'c')],
          [r[3] for r in br], min(36, (320 - 33.1) / len(br)), grup=[('', 1), ('Tingkat tertinggi', 2), ('Curah hujan', 1), ('Sebaran', 1)])
    teks(s, 483.2, 470, 423.6, 30, 'Tingkat tertinggi di kecamatan mana pun dalam kabupaten/kota pada 16–17 Desember. Kecamatan Waspada: jumlah kecamatan berprakiraan banjir Waspada atau lebih tinggi.', 8.2, TEKS2, False, 'l', 't', True)


def alam_karhutla(b, kunci):
    P = ALAM_P[kunci]; nm = P['nama']; D = KH_P[P['kode']]; KB = sorted(D['kab'].items(), key=lambda x: -x[1]['luas'])
    s = K.halaman(b, [('Satelit mendeteksi', 0), (f' {rb(D["hot"])} titik panas', 1), (f' di {nm} sepanjang 2026; perkiraan luas terbakar', 0), (f' {rb(D["luas"])} hektare', 1)], 'karhutla',
                  'Centurisk97 BNPB dari NASA FIRMS (MODIS dan VIIRS), 14 Desember 2026')
    panel(s, 43.2, 410, 'Sebaran titik panas, Januari–14 Desember 2026', 'karhutla')
    PAPUA = ('91', '92', '93', '94', '95', '96'); bt = P['batas']; mw = 390; mh = min(290, mw * (bt[3] - bt[2]) / (bt[1] - bt[0])); y0 = 145 + (290 - mh) / 2
    # peta dari titik panas sistem sendiri (pemilik 15 Des 2026: "pakai titik panas dari sistem kita sendiri"): lokasi unik per hari per kecamatan, sama dengan angka tabel
    GK = geo(PAPUA); KEC = {}
    for f in json.loads((AKAR / 'public/geo/kecamatan' / f'{P["kode"]}.json').read_text(encoding='utf-8'))['features']:
        g = f['geometry']; KEC[(P['kode'] + 'k', f['properties']['kab'] + '|' + f['properties']['kec'])] = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    AMB = [1, 50, 100, 250, 500]; WK = {n: ([DARAT] + OR)[kelas(D['kec'].get(n, 0), AMB)] for _, n in KEC}
    assert sum(D['kec'].get(n, 0) for _, n in KEC) == D['hot'], 'titik panas kecamatan tidak cocok dengan peta'
    m = Peta(s, 53.2, y0, mw, mh, {**GK, **KEC}, bt, (P['kode'] + 'k',), WK)
    Z = 4; im = Image.new('RGBA', (int(mw * Z), int(mh * Z)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (kd, n), PP in GK.items():
        if kd != P['kode']: continue
        for q in PP:
            d.line([((m.X(a) - 53.2) * Z, (m.Y(c) - y0) * Z) for a, c in q[0] + q[0][:1]], fill=(5, 28, 44, 230), width=5)
    bb = io.BytesIO(); im.save(bb, 'PNG'); bb.seek(0); s.shapes.add_picture(bb, pt(53.2), pt(y0), pt(mw), pt(mh))
    m.sorot = (P['kode'],)
    if kunci in POS_LBL: m.label([(n, rb(D['kab'][n]['hot']), 'C9520F', 'karhutla', fx, fy) for n, (fx, fy) in POS_LBL[kunci].items()])
    legenda(s, 53.2, 390, 430, 'Titik panas per kecamatan, 1 Januari–14 Desember 2026', list(zip([DARAT] + OR, ['tidak ada', '1–49', '50–99', '100–249', '250–499', '500 atau lebih'])))
    panel(s, 473.2, 443.6, 'Titik panas dan perkiraan luas terbakar per kabupaten/kota', 'data')
    BR = [[n.replace('Kepulauan', 'Kep.'), rb(v['hot']), (rb(v['luas']), NAVY, True) if v['luas'] else '–'] for n, v in KB if v['hot']]
    th = min(22, (200 - 16.6) / (len(BR) + 1))
    tabel(s, 483.2, 145, 423.6, [('Kabupaten/kota', 1.5, 'l'), ('Titik panas', 1, 'c'), ('Perkiraan luas (ha)', 1.2, 'c')], BR, th, ['Jumlah', rb(D['hot']), rb(D['luas'])])
    yb = 145 + 16.6 + th * (len(BR) + 1) + 12
    teks(s, 483.2, yb, 423.6, 14, 'Titik panas per bulan, 2026', 9.4, INK, True, 'c')
    BL = 'Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des'.split()
    kolom(s, 483.2, yb + 16, 423.6, 495 - yb - 16, BL, [('Titik panas', D['bulan'])], ['E8743B'], max(D['bulan']) * 1.2, sumbu=16)


# ======================================================================= susunan
if RAPAT == 'mimika': URUT = [(hr_pt, halam, h4, h5), tuple((lambda f: lambda b: f(b, 'pt'))(f) for f in (alam_tahun, alam_bl, alam_prakiraan, alam_karhutla, alam_gempa)), (hk_pt, h7_rapat, h8) + ((hfoto,) if FOTO else ()), (h9,)]
elif RINGKAS: A = (lambda f: lambda b: f(b, 'pa')); URUT = [(hr_pa, halam, h4, h5), (A(alam_prakiraan), A(alam_karhutla)), (hk_pa, h13_pa), (h14_pa,)]
elif RAPAT == 'jayapura': URUT = [(hr_pa, halam, h4, h5), tuple((lambda f: lambda b: f(b, 'pa'))(f) for f in (alam_tahun, alam_bl, alam_prakiraan, alam_karhutla, alam_gempa)), (hk_pa, h11, h13_pa) + ((hfoto_pa,) if FOTO else ()), (h14_pa,)]
elif PER_TOPIK: URUT = [(h4, h5), (hrekap, h7, h11, h12, h8, h13), (h9, h14)]
else: URUT = [(h4, h5), (h7, h8, h9), (h11, h12, h13, h14)]
for b, H in enumerate(URUT):
    for h in H: h(b)

K.simpan(sys.argv[1], f'Rapat Koordinasi Penanganan Bencana Sosial {SUBJ}, 16 Desember 2026' if RAPAT else 'Rapat Koordinasi Penanganan Bencana Sosial, 16 Desember 2026', KUNCI if RAPAT else 'BNPB, Papua', '--tanpa-pdf' not in sys.argv)
