"""Diagram paparan Kepala BNPB, Rakor Lintas Sektoral Operasi Lilin-2026 (Polri), 14 Desember 2026.

Data dan komponen (peta, ikon, gaya) diambil dari bangun_gambar.py proyek Rakor Nataru; yang baru hanya figur di sini.
- Beban layanan: DIBI BNPB, 23 Desember sampai 3 Januari pada Nataru 2024/2025 dan 2025/2026 (ambang bencana DIBI, hidrometeorologi basah)
- Banjir belum surut: Laporan Kejadian Bencana Harian BNPB, 13 Desember 2026 pukul 07.00 WIB
- Bantuan ke BPBD: data/laporan-bnpb/paparan/kesiapsiagaan-hidromet-basah-2026-11-30/bahan/proyek-deck/data/hb/bantuan_prov.csv (Daftar Daerah Penerima Bantuan V2, 29 Nov 2026)
- Stok cadangan kondisi baik: Buffer Stock.pdf (29 Nov 2026) Gudang Jatiasih (hal. 2-5, gabung Deputi Logistik & Darurat) dan Gudang UPT Sumbar (hal. 7)
Jalankan: python bangun_linsek.py lalu node gambar.mjs
"""
import collections, csv, datetime as dt, json, re
import bangun_gambar as B

REPO, fmt, ik = B.REPO, B.fmt, B.ik
BANTUAN_CSV = REPO / 'data/laporan-bnpb/paparan/kesiapsiagaan-hidromet-basah-2026-11-30/bahan/proyek-deck/data/hb/bantuan_prov.csv'
with BANTUAN_CSV.open(encoding='utf-8') as _f:
    BANTUAN_ROWS = list(csv.DictReader(_f))
LOG_PROV = len(BANTUAN_ROWS)
LOG_KAB = sum(int(r['kabkota']) for r in BANTUAN_ROWS)
TOT_BANTUAN = {k: sum(int(r[k]) for r in BANTUAN_ROWS) for k in BANTUAN_ROWS[0] if k not in ('provinsi', 'kirim_des', 'kabkota')}

# ---------------------------------------------------------------- beban layanan: 12 hari operasi pada dua Nataru terakhir
dm = json.loads((REPO / 'data/kajian-bnpb/hitung-bencana/analisis/hasil/dibi_mentah_2024_2026.json').read_text(encoding='utf-8'))
WIB = dt.timezone(dt.timedelta(hours=7))
HARI = [(12, d) for d in range(23, 32)] + [(1, d) for d in (1, 2, 3)]


def nataru(y):
    a, b = f'{y}-12-23', f'{y + 1}-01-03'
    r = dict(hari=collections.Counter(), prov=collections.Counter(), jenis=collections.Counter(), kab=set(), meninggal=0, mengungsi=0)
    for x in dm['data']:
        if x['dt'] is None or not x['is_bencana'] or not any(s in (x['jenis_bencana'] or '') for s in B.BASAH):
            continue
        t = dt.datetime.fromtimestamp(x['dt'] / 1000, WIB).date()
        if not a <= t.isoformat() <= b:
            continue
        n = int(x['jumlah_kejadian'] or 1)
        r['hari'][(t.month, t.day)] += n; r['prov'][x['provinsi']] += n; r['jenis'][B.jenis3(x['jenis_bencana'])] += n
        r['kab'].add((x['provinsi'], x['kabupaten']))
        r['meninggal'] += x['meninggal'] or 0; r['mengungsi'] += x['mengungsi'] or 0
    r['total'] = sum(r['hari'].values())
    return r


N1, N2 = nataru(2024), nataru(2025)
DUA = N1['prov'] + N2['prov']
JN = N1['jenis'] + N2['jenis']
TOT2 = N1['total'] + N2['total']
R1, R2 = round(N1['total'] / 12), round(N2['total'] / 12)

# ---------------------------------------------------------------- banjir belum surut 13 Desember
lh = json.loads((REPO / 'data/laporan-bnpb/harian/2026-12/2026-12-13/kerja-131226/data.json').read_text(encoding='utf-8'))
BL = [k for k in lh['kejadian'] if k['jenis'] == 'banjir' and k['status'] == 'belum']
KK = int(sum(k['angka'].get('kk', 0) for k in BL))
UNG = int(sum(k['angka'].get('mengungsi', 0) for k in BL))
BL_PC = [B.PC[(k['prov'], k['lokasi'])] for k in BL]

ANGKA = dict(n1=N1['total'], n2=N2['total'], r1=R1, r2=R2, kab1=len(N1['kab']), kab2=len(N2['kab']), ung1=N1['mengungsi'], ung2=N2['mengungsi'],
             md1=N1['meninggal'], md2=N2['meninggal'], belum=len(BL), kk=KK, ung=UNG, awas=B.N_LV[3], kab=B.N_KAB, awas_jawa=B.reg_lv['Jawa'][3],
             dua=dict(DUA.most_common()), min1=min(N1['hari'][h] for h in HARI), min2=min(N2['hari'][h] for h in HARI), belum_nama=[k['lokasi'] for k in BL],
             log_prov=LOG_PROV, log_kab=LOG_KAB, bantuan=TOT_BANTUAN)
(B.AKAR / 'data/nt/angka_linsek.json').write_text(json.dumps(ANGKA, ensure_ascii=False, indent=1), encoding='utf-8')

F = {}
# ---------------------------------------------------------------- slide 2: ringkasan
RK = [('banjir', 'Beban layanan', f'Pada 12 hari yang sama dengan masa Operasi Lilin, BNPB mencatat <b>{N1["total"]} kejadian</b> pada Nataru 2024/2025 dan <b>{N2["total"]} kejadian</b> pada Nataru 2025/2026. Bencana terjadi setiap hari pada kedua masa itu.', 3),
      ('awan', 'Kerawanan', f'BMKG memperingatkan hujan berlevel Awas di <b>{B.N_LV[3]} kab/kota</b> selama Desember, separuhnya di Jawa. Banjir di <b>{len(BL)} kab/kota</b> belum surut sepenuhnya per 13 Desember.', 4),
      ('truk', 'Kesiapan', f'BNPB mengirim logistik dan peralatan ke BPBD di <b>{LOG_PROV} provinsi dan {LOG_KAB} kab/kota</b> dengan jadwal 10 sampai 16 Desember. Stok cadangan tersedia di Jatiasih dan Sumatera Barat.', 5),
      ('tim', 'Langkah bersama', 'BPBD menyerahkan daftar titik rawan kepada Polda dan Polres sebelum operasi dimulai, lalu menempatkan <b>petugas di Pos Terpadu</b> yang rawan bencana.', 6),
      ('jam', 'Posko siaga', 'Pusdalops BNPB bersiaga <b>24 jam selama 12 hari operasi</b>, dan masyarakat dapat menghubungi Call Center 117.', 7)]
DK = [('jalan', 'Alihkan arus', 'Saat banjir atau longsor menutup jalan'), ('pin', 'Batasi pengunjung', 'Di destinasi yang terancam hujan lebat'),
      ('truk', 'Kawal logistik', 'Alat berat, bantuan, dan ambulans'), ('rumah', 'Amankan lokasi', 'Tempat pengungsian dan rumah warga'),
      ('chat', 'Tukar laporan', 'Posko Operasi Lilin dengan Pusdalops')]
F['g-ringkas'] = f'''<div class="fig" id="g-ringkas" style="width:1500px;height:620px"><div class="rk">
 <div class="ki">
  <div class="hero"><div><span class="es">Ringkasan</span><h3>Lima pokok paparan BNPB</h3><p>BNPB menyiapkan logistik, peralatan, dan posko. Polri membantu membuka jalan, melindungi warga, dan melaporkan keadaan lapangan.</p></div></div>
  <div class="ls">{''.join(f'<div class="l{" o" if n % 2 == 0 else ""}"><div class="ic">{ik(i)}</div><div class="t"><i>{j}</i><p>{t}</p></div><span class="rj">slide {s}</span></div>' for n, (i, j, t, s) in enumerate(RK))}</div>
 </div>
 <div class="ka"><h4>Dukungan Polri yang dibutuhkan</h4>
  {''.join(f'<div class="ar{" s" if n % 2 == 0 else ""}"><div class="no">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div></div>' for n, (i, a, b) in enumerate(DK))}
 </div></div></div>'''

# ---------------------------------------------------------------- slide 3: perkiraan beban layanan
mh = max(max(N1['hari'].values()), max(N2['hari'].values()))
KHS = {(12, 24): 'Malam Natal', (12, 25): 'Natal', (12, 31): 'Malam Tahun Baru', (1, 1): 'Tahun Baru'}


def kolom(h):
    a, b = N1['hari'][h], N2['hari'][h]
    k = KHS.get(h)
    return (f'<div class="h{" k" if k else ""}"><div class="du"><div><span>{a}</span><i class="a" style="height:{a / mh * 232:.0f}px"></i></div>'
            f'<div><span>{b}</span><i class="b" style="height:{b / mh * 232:.0f}px"></i></div></div><b>{h[1]} {"Des" if h[0] == 12 else "Jan"}</b><em>{k or ""}</em></div>')


PROVK = {'Daerah Istimewa Yogyakarta': 'DI Yogyakarta'}
AMB = 10
TB = [(p, n) for p, n in DUA.most_common() if n >= AMB]
mxp = TB[0][1]
tb = ''.join(f'<tr><td class="lk"><b>{PROVK.get(p, p)}</b></td><td><div class="bt"><i style="width:{n / mxp * 78:.0f}%"></i><b>{n}</b></div></td><td class="c{"" if B.prov_awas.get(p) else " z"}">{B.prov_awas.get(p, 0)}</td></tr>' for p, n in TB)
jn = lambda k: f'{round(100 * JN[k] / TOT2)}%'
F['g-beban'] = f'''<div class="fig" id="g-beban" style="width:1500px;height:620px"><div class="bb">
 <div class="kr">
  <div class="kp2"><div class="ki2 x1">{ik('kal')}</div><div><b>{N1['total']}</b><span>kejadian, Nataru 2024/2025</span><em>{len(N1['kab'])} kab/kota, {fmt(N1['mengungsi'])} jiwa mengungsi</em></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('kal')}</div><div><b>{N2['total']}</b><span>kejadian, Nataru 2025/2026</span><em>{len(N2['kab'])} kab/kota, {fmt(N2['mengungsi'])} jiwa mengungsi</em></div></div>
  <div class="kp2 pr"><div class="ki2">{ik('radar')}</div><div><span class="at">Perkiraan untuk Operasi Lilin 2026</span><b>{R1} sampai {R2} kejadian per hari</b><em>Rentang rata-rata harian pada dua Nataru terakhir</em></div></div>
 </div>
 <div class="bw">
  <div class="kt"><div class="wl">Kejadian hidrometeorologi basah per hari, 23 Desember sampai 3 Januari</div>
   <div class="hh">{''.join(kolom(h) for h in HARI)}</div>
   <div class="lg"><span><i class="a"></i>Nataru 2024/2025</span><span><i class="b"></i>Nataru 2025/2026</span></div>
   <div class="jj"><div>{ik('banjir')}<b>{jn('Banjir')}</b><span>banjir</span></div><div>{ik('angin')}<b>{jn('Cuaca ekstrem')}</b><span>cuaca ekstrem</span></div><div>{ik('longsor')}<b>{jn('Tanah longsor')}</b><span>tanah longsor</span></div></div></div>
  <div class="kt kn"><div class="wl">Provinsi dengan {AMB} kejadian atau lebih</div>
   <table class="tb"><thead><tr><th style="width:34%">Provinsi</th><th style="width:40%">Kejadian pada dua Nataru terakhir</th><th style="width:26%">Kab/kota berlevel Awas, Desember 2026</th></tr></thead><tbody>{tb}</tbody></table></div>
 </div></div></div>'''

# ---------------------------------------------------------------- slide 4: peta kerawanan
K4 = {'jalur': ('Jalur dan simpul perjalanan', '#1D5FAE', 'jalan'), 'wisata': ('Destinasi wisata', '#D9600B', 'pin'), 'gunung': ('Gunung api berstatus Siaga', '#6B2C91', 'gunung')}
TITIK = [  # no, kunci kab, kategori, nama di peta
    (1, '14|Pelalawan', 'jalur', 'Lintas timur Sumatra'), (2, '13|Padang Pariaman', 'jalur', 'Bandara Minangkabau'), (3, '36|Kota Cilegon', 'jalur', 'Merak'),
    (4, '32|Karawang', 'jalur', 'Pantura'), (5, '33|Banyumas', 'jalur', 'Lintas selatan'), (6, '35|Banyuwangi', 'jalur', 'Ketapang'),
    (7, '73|Maros', 'jalur', 'Bandara Hasanuddin'), (8, '32|Bogor', 'wisata', 'Puncak'), (9, '33|Wonosobo', 'wisata', 'Dieng'),
    (10, '35|Kota Batu', 'wisata', 'Malang Raya'), (11, '51|Buleleng', 'wisata', 'Wanagiri'), (12, '34|Sleman', 'gunung', 'Merapi'),
    (13, '35|Lumajang', 'gunung', 'Semeru'), (14, '71|Kepulauan Sangihe', 'gunung', 'Awu')]
POS = {1: (190, 52), 2: (6, 196), 7: (520, 290), 14: (596, 26),
       3: (4, 52), 4: (196, 18), 5: (196, 238), 6: (690, 238), 8: (6, 196), 9: (330, 48), 10: (470, 44), 11: (690, 66), 12: (350, 238), 13: (530, 238)}


EXTRA_TARGET = {1: ['14|Pelalawan', '14|Rokan Hilir', '12|Labuhanbatu Selatan']}


def label(sv, x, y, no, kat, nama, ekstra=()):
    lx, ly = POS[no]; fs = 13.5; h = 25
    w = len(nama) * fs * 0.53 + 40
    pts = [(x, y)] + list(ekstra)
    for px, py in pts:
        ax = min(max(px, lx + 12), lx + w - 12)
        ay = ly + h / 2 if py > ly else ly - h / 2
        sv.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="#051C2C" stroke-width="1.3"/><circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#051C2C" stroke="#fff" stroke-width="1.4"/>')
    sv.append(f'<rect x="{lx}" y="{ly - h / 2}" width="{w:.0f}" height="{h}" rx="{h / 2}" fill="#fff" stroke="#051C2C" stroke-width="1.3"/><circle cx="{lx + h / 2}" cy="{ly}" r="{h / 2 - 2.5}" fill="{K4[kat][1]}"/>')
    sv.append(f'<text x="{lx + h / 2}" y="{ly + 4.4}" text-anchor="middle" class="pno" style="font-size:12.5px">{no}</text><text x="{lx + h + 4}" y="{ly + 4.8}" class="plb" style="font-size:{fs}px">{nama}</text>')


JW = ('31', '32', '33', '34', '35', '36', '51')


def peta4(bb, W, H, jawa):
    sv, X, Y = B.peta(*bb, W, H, tebal=.7 if jawa else .45)
    for pc in BL_PC:
        if (pc[:2] in JW) == jawa and pc in B.PUSAT:
            lo, la = B.PUSAT[pc]
            sv.append(f'<circle cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="5.5" fill="none" stroke="#051C2C" stroke-width="2.4"/>')
    if not jawa:
        sv.append(f'<rect x="{X(105.0):.1f}" y="{Y(-5.6):.1f}" width="{X(116.0) - X(105.0):.1f}" height="{Y(-9.0) - Y(-5.6):.1f}" fill="none" stroke="#051C2C" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for no, k, kat, nama in TITIK:
        pc = B.PC[tuple(k.split('|'))]
        if (pc[:2] in JW) == jawa:
            lo, la = B.PUSAT[pc]
            ek = []
            for ek_k in EXTRA_TARGET.get(no, ())[1:]:
                epc = B.PC[tuple(ek_k.split('|'))]
                elo, ela = B.PUSAT[epc]
                ek.append((X(elo), Y(ela)))
            label(sv, X(lo), Y(la), no, kat, nama, ek)
    return ''.join(sv) + '</svg>'


n_ = lambda *xs: ''.join(f'<u>{x}</u>' for x in xs)
KW = {'jalur': [
        (n_(1), 'Lintas timur Sumatra', 'Pelalawan, Rokan Hilir, Labuhanbatu Selatan belum surut (laphar)'),
        (n_(4), 'Pantura Jawa', 'Karawang, Cirebon, dan Tegal banjir berulang saat Nataru lalu (DIBI)'),
        (n_(5), 'Lintas selatan Jawa', 'Sukabumi, Cianjur, Banyumas level Awas BMKG; rawan longsor PVMBG'),
        (n_(3, 6), 'Merak dan Ketapang', 'Tanpa peringatan hujan BMKG; waspadai kepadatan (Kemenhub)'),
        (n_(2, 7), 'Bandara di Padang dan Makassar', 'Berada di kecamatan berlevel Awas hujan (BMKG)')],
      'wisata': [
        (n_(8, 9), 'Puncak dan Dieng', 'Kec. Cisarua & Kejajar Awas BMKG; zona longsor PVMBG'),
        (n_(10), 'Kota Batu, Pacet, dan Prigen', 'Kecamatan Awas BMKG; waspadai longsor dan banjir bandang'),
        (n_(11), 'Wanagiri (Sukasada), Buleleng', 'Satu-satunya kecamatan berlevel Awas BMKG di Bali')],
      'gunung': [(n_(12, 13, 14), 'Merapi, Semeru, dan Awu', 'Status Siaga PVMBG; jauhi zona bahaya dan waspadai lahar hujan')]}
F['g-rawan'] = f'''<div class="fig" id="g-rawan" style="width:1500px;height:620px"><div class="rw">
 <div class="kiri"><div class="pt">{peta4((93.5, 141.2, -11.2, 6.2), 860, 314, False)}</div>
  <div class="pj"><b class="sj">Jawa dan Bali</b>{peta4((105.0, 116.0, -8.95, -5.65), 860, 256, True)}</div>
  <div class="lgt"><span><i style="background:{B.WL[3]}"></i>Awas ({B.N_LV[3]} kab/kota)</span><span><i style="background:{B.WL[2]}"></i>Siaga ({B.N_LV[2]})</span><span><i style="background:{B.WL[1]}"></i>Waspada ({B.N_LV[1]})</span><span><i style="background:{B.WL[0]}"></i>Tanpa peringatan</span><span><i class="o"></i>Banjir belum surut ({len(BL)})</span></div></div>
 <div class="kanan">{''.join(f'<div class="kg"><div class="hd" style="background:{K4[k][1]}">{ik(K4[k][2])}<b>{K4[k][0]}</b></div>' + ''.join(f'<div class="br2" style="--w:{K4[k][1]}"><span class="nn">{a}</span><div><b>{b}</b><span>{c}</span></div></div>' for a, b, c in v) + '</div>' for k, v in KW.items())}</div>
</div></div>'''

# ---------------------------------------------------------------- slide 5: kesiapan
# Bantuan ke BPBD dihitung dari bantuan_prov.csv (Daftar Daerah Penerima Bantuan V2, 29 Nov 2026)
PRL = [('amb', TOT_BANTUAN['mobil_rescue'], 'mobil rescue'),
       ('truk', TOT_BANTUAN['tangki_air'], 'truk tangki air'),
       ('truk', TOT_BANTUAN['truk_serbaguna'] + TOT_BANTUAN['pickup'], 'truk serbaguna dan pick up'),
       ('panci', TOT_BANTUAN['dapur_umum'], 'mobil dapur umum'),
       ('motor', TOT_BANTUAN['motor_trail'], 'motor trail'),
       ('perahu', TOT_BANTUAN['perahu'], 'perahu dan mesin'),
       ('tenda', TOT_BANTUAN['tenda_pengungsi'], 'tenda pengungsi'),
       ('tenda', TOT_BANTUAN['tenda_keluarga'], 'tenda keluarga')]
LOGI = [('sendok', TOT_BANTUAN['mss'], 'paket makanan siap saji'),
        ('lapis', TOT_BANTUAN['selimut'], 'lembar selimut'),
        ('matras', TOT_BANTUAN['matras'], 'lembar matras'),
        ('terpal', TOT_BANTUAN['terpal'], 'lembar terpal')]
# Stok cadangan kondisi baik dari Buffer Stock.pdf (29 Nov 2026):
# - Jatiasih: matras 60+29.550+23.490=53.100; selimut 60+34.560=34.620; terpal 143+24.770+6.000=30.913;
#   MSS 22.500; tenda pengungsi 2 (Hibah Swiss)+127 (Persediaan)+73 (Deputi Darurat ex-KNO)=202; mobil rescue 1 (Asset)+17 (Persediaan Triton)=18.
# - UPT Sumbar (hal. 7): tenda keluarga 315; matras 5.347; perahu 2+1+3+8+10=24; pompa air 19 (Alkon 23HP)+20 (Alkon 6HP)=39.
STJ = [('matras', 60 + 29550 + 23490, 'matras'),
       ('lapis', 60 + 34560, 'selimut'),
       ('terpal', 143 + 24770 + 6000, 'terpal'),
       ('sendok', 22500, 'makanan siap saji'),
       ('tenda', 2 + 127 + 73, 'tenda pengungsi'),
       ('amb', 1 + 17, 'mobil rescue')]
STU = [('tenda', 315, 'tenda keluarga'),
       ('matras', 5347, 'matras'),
       ('perahu', 2 + 1 + 3 + 8 + 10, 'perahu'),
       ('aliran', 19 + 20, 'pompa air')]
kt = lambda xs: ''.join(f'<div class="g">{ik(i)}<div><b>{fmt(n)}</b><span>{t}</span></div></div>' for i, n, t in xs)
SD = [('Aceh', '31 Januari 2027'), ('Riau', '31 Januari 2027'), ('Jawa Barat', '30 April 2027'), ('Jawa Timur', '2 Mei 2027')]
F['g-siap'] = f'''<div class="fig" id="g-siap" style="width:1500px;height:620px"><div class="sp5">
 <div class="kt ps5"><div class="hb">{ik('tim')}<b>Personel dan posko</b></div>
  <div class="pp5"><div class="p">{ik('gedung')}<div><b>Pusdalops BNPB</b><span>Memantau, meneruskan peringatan, dan mengatur dukungan 24 jam</span></div></div>
  <div class="p">{ik('pin')}<div><b>Pusdalops dan posko BPBD</b><span>Memeriksa lapangan, mengevakuasi warga, dan mengelola pengungsian</span></div></div>
  <div class="p">{ik('tim')}<div><b>Tim Reaksi Cepat</b><span>Mengkaji dampak dan mendampingi daerah sesudah kejadian</span></div></div></div>
  <div class="wl">Siaga darurat tingkat provinsi</div>
  <table class="tb"><thead><tr><th>Provinsi</th><th>Berlaku sampai</th></tr></thead><tbody>{''.join(f'<tr><td class="lk"><b>{a}</b></td><td class="c">{b}</td></tr>' for a, b in SD)}</tbody></table>
  <div class="ket5">Keempat status ini berlaku selama Operasi Lilin.</div></div>
 <div class="kt kb"><div class="hb o">{ik('truk')}<b>Bantuan ke BPBD, jadwal kirim 10 sampai 16 Desember</b></div>
  <div class="cap">Bantuan tahun anggaran 2026</div>
  <div class="wl">Peralatan (unit)</div><div class="g2">{kt(PRL)}</div>
  <div class="wl">Logistik</div><div class="g2 l">{kt(LOGI)}</div></div>
 <div class="kt ks"><div class="hb b">{ik('paket')}<b>Stok cadangan BNPB</b></div>
  <div class="wl">Gudang Jatiasih, Bekasi</div><div class="g2 s">{kt(STJ)}</div>
  <div class="wl">Gudang UPT Sumatera Barat</div><div class="g2 s u">{kt(STU)}</div>
  <div class="nb">{ik('panah')}<span>BNPB mengirim stok cadangan ketika kebutuhan daerah melebihi persediaan BPBD.</span></div></div>
</div></div>'''

# ---------------------------------------------------------------- slide 6: langkah dan dukungan Polri
LD = [('cari', 'Sebelum operasi', 'Sampai 22 Desember', 'BPBD menyerahkan daftar titik rawan banjir dan longsor per kab/kota kepada Polda dan Polres.', 'Masukkan titik rawan ke peta pos, lalu sediakan tempat bagi petugas BPBD di Pos Terpadu yang rawan bencana.'),
      ('awan', 'Hujan lebat', 'Peringatan dini BMKG terbit', 'Pusdalops meneruskan peringatan BMKG kepada BPBD dan Posko Operasi Lilin.', 'Siagakan petugas di ruas rawan dan sampaikan peringatan kepada pengguna jalan.'),
      ('jalan', 'Jalan tertutup', 'Banjir, longsor, pohon tumbang', 'BPBD mengevakuasi warga dan mengerahkan alat berat bersama pengelola jalan.', 'Tutup ruas, alihkan arus, dan buka jalan bagi ambulans serta alat berat.'),
      ('pin', 'Destinasi terancam', 'Hujan lebat, banjir bandang, erupsi', 'BPBD menyampaikan rekomendasi pembatasan kepada pengelola dan pemerintah daerah.', 'Batasi pengunjung, atur arus keluar, dan bantu evakuasi.'),
      ('tenda', 'Warga mengungsi', 'Sesudah kejadian', 'BNPB mengirim logistik, peralatan, dan Tim Reaksi Cepat.', 'Kawal kiriman logistik, jaga tempat pengungsian, dan amankan rumah yang ditinggalkan.')]
F['g-dukung'] = f'''<div class="fig" id="g-dukung" style="width:1500px;height:620px"><div class="dk">
 <div class="hdr"><div class="h0">Keadaan</div><div class="h1"><img src="{{LOGO:bnpb}}"><span>Langkah BNPB dan BPBD</span></div><div class="h2"><img src="{{LOGO:polri}}"><span>Dukungan yang dibutuhkan dari Polri</span></div></div>
 {''.join(f'<div class="rw6"><div class="s0"><div class="ic">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div></div><div class="s1">{c}</div><div class="ar6">{ik("panah")}</div><div class="s2">{d}</div></div>' for i, a, b, c, d in LD)}
</div></div>'''

# ---------------------------------------------------------------- slide 7: posko siaga 24 jam
HN = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
kal = ''.join(f'<div class="d{" k" if h in KHS else ""}"><i>{HN[dt.date(2026 if h[0] == 12 else 2027, *h).weekday()]}</i><b>{h[1]}</b><span>{"Desember" if h[0] == 12 else "Januari"}</span><em>{KHS.get(h, "")}</em></div>' for h in HARI)
PRN = [('perisai', 'Penanggung jawab giliran', 'Memutuskan dukungan dan melapor kepada pimpinan'), ('db', 'Petugas data dan laporan', 'Mencatat kejadian, dampak, dan perkembangannya'),
       ('telp', 'Petugas komunikasi', 'Menerima laporan Call Center 117 dan BPBD'), ('paket', 'Petugas logistik dan peralatan', 'Mengatur pengiriman stok cadangan'),
       ('chat', 'Penghubung Posko Operasi Lilin', 'Bertukar laporan dengan Polri dan instansi lain')]
F['g-piket'] = f'''<div class="fig" id="g-piket" style="width:1500px;height:620px"><div class="pk7">
 <div class="kl"><div class="wl">Masa siaga 24 jam, 23 Desember 2026 sampai 3 Januari 2027</div><div class="ds">{kal}</div></div>
 <div class="b7">
  <div class="kt"><div class="hb">{ik('tim')}<b>Personel piket di setiap giliran</b></div>
   {''.join(f'<div class="r7"><div class="ic">{ik(i)}</div><div><b>{a}</b><span>{b}</span></div></div>' for i, a, b in PRN)}</div>
  <div class="kt"><div class="hb b">{ik('panah')}<b>Alur laporan kejadian</b></div>
   <div class="al7"><div class="n"><u>1</u><div><b>Pos Operasi Lilin dan masyarakat</b><span>Melaporkan lokasi, jenis kejadian, dan akses jalan</span></div></div>
   <div class="n"><u>2</u><div><b>BPBD kab/kota dan provinsi</b><span>Memeriksa lokasi dan menangani tahap awal</span></div></div>
   <div class="n"><u>3</u><div><b>Pusdalops BNPB</b><span>Menghimpun laporan dan mengirim dukungan</span></div></div>
   <div class="n"><u>4</u><div><b>Posko Operasi Lilin tingkat pusat</b><span>Menerima perkembangan penanganan bencana setiap hari</span></div></div></div></div>
  <div class="kt kn7"><div class="hb o">{ik('telp')}<b>Kontak siaga</b></div>
   <div class="c117"><b>117</b><span>Call Center BNPB, 24 jam</span></div>
   <div class="almt">{ik('gedung')}<div><b>Pusdalops BNPB</b><span>Graha BNPB, Jl. Pramuka Kav. 38, Jakarta Timur</span></div></div>
   <div class="almt">{ik('dok')}<div><b>Daftar nama petugas piket</b><span>BNPB menyampaikannya kepada Sekretariat Panitia</span></div></div></div>
 </div></div></div>'''

CSS = (B.DI / 'linsek.css').read_text(encoding='utf-8')
html = (B.DI / 'gambar.html').read_text(encoding='utf-8')
kepala, sisa = html.split('</style>', 1)
simbol = sisa.split('</symbol></svg>\n', 1)[0] + '</symbol>'
REM = '<symbol id="i-motor" viewBox="0 0 24 24"><circle cx="5" cy="16.5" r="3.2"/><circle cx="19" cy="16.5" r="3.2"/><path d="M5 16.5l4-6h6l-3 6H5M15 10.5l4 6M15 10.5l-1.2-3.5H17M6.5 9.5H10"/></symbol><symbol id="i-rumah" viewBox="0 0 24 24"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h13V10"/><path d="M10 20v-6h4v6"/></symbol>'
(B.DI / 'gambar.html').write_text(kepala + CSS + '</style>' + simbol + REM + '</svg>\n' + '\n'.join(F.values()) + '\n</body></html>', encoding='utf-8')
print(json.dumps(ANGKA, ensure_ascii=False)[:1500]); print(dict(JN), TB)
pakai = set(re.findall(r'href="#i-([a-z0-9-]+)"', '\n'.join(F.values())))
ada = set(re.findall(r'id="i-([a-z0-9-]+)"', html + REM + (B.DI / '_ikon.html').read_text(encoding='utf-8')))
print('ikon hilang', pakai - ada)
