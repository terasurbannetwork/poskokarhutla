"""Diagram bahan visual Kepala BNPB untuk KabineTalks Bakom RI bersama BMKG, rekaman 21 Desember 2026.

Pola dan komponen (peta, ikon, gaya) dari proyek Rakor Operasi Lilin 141226; yang baru hanya figur di sini.
Data:
- DIBI BNPB (Superset publik) ditarik 19 Desember 2026, data sampai 18 Desember 2026:
  poskokarhutla data/laporan-bnpb/paparan/kabinetalks-bnpb-bmkg-2026-12-21/sumber/dibi_agregat.json dan dibi_musim.json
- Laporan Kejadian Bencana Harian Dit. Koordalops 18 Des 07.00 sampai 19 Des 07.00 WIB, laporan BMKG dan PVMBG 19 Des,
  laporan OMC Aceh 18 Des, infografis OMC Aceh update 18 Des: data/laporan-bnpb/harian/2026-12/2026-12-19/masukan/
- Laporan OMC Lanud Soewondo (per 9 Des) dan Silangit (28 Nov sampai 2 Des): bahan data KabineTalks Revisi 1
- Beban Nataru, bantuan ke BPBD, stok cadangan: data/nt/angka_linsek.json (proyek Operasi Lilin 141226)
- Anggaran dan DSP per 30 Nov, nilai huntap mandiri: paparan Kepala BNPB Raker Komisi VIII DPR RI 3 Des 2026
Jalankan: python bangun_kabinetalks.py lalu node gambar.mjs
"""
import json
import re
from collections import defaultdict
from pathlib import Path

import bangun_gambar as B

REPO, fmt, ik = B.REPO, B.fmt, B.ik
PAP = REPO / 'data/laporan-bnpb/paparan/kabinetalks-bnpb-bmkg-2026-12-21'
L = json.loads((B.AKAR / 'data/nt/angka_linsek.json').read_text(encoding='utf-8'))

# ---------------------------------------------------------------- DIBI
GRUP = {  # jenis DIBI -> kelompok baca awam (sama dengan buat_bahan.py)
    'Banjir': ['Banjir', 'Banjir Genangan', 'Banjir Bandang', 'Banjir dan Tanah Longsor', 'Banjir Lahar (Lahar)'],
    'Cuaca ekstrem': ['Cuaca Ekstrem', 'Angin Kencang', 'Angin Topan', 'Puting Beliung'],
    'Tanah longsor': ['Tanah Longsor', 'Gerakan Tanah'],
    'Gelombang pasang dan abrasi': ['Banjir Rob', 'Abrasi Pantai', 'Gelombang Pasang / Abrasi', 'Gelombang Pasang'],
    'Kebakaran hutan dan lahan': ['Kebakaran Hutan dan Lahan', 'Kebakaran Lahan', 'Kebakaran Hutan', 'Kebakaran Lahan Gambut'],
    'Kekeringan': ['Kekeringan', 'Kekeringan Pertanian'],
    'Gempa bumi': ['Gempabumi', 'Gempabumi Reruntuhan'],
    'Erupsi gunung api': ['Erupsi Gunung Api'],
    'Kebakaran permukiman': ['Kebakaran Gedung dan Permukiman'],
    'Bencana nonalam dan sosial': ['Konflik Sosial', 'Gagal Teknologi', 'Kecelakaan Industri', 'Kegagalan Industri',
                                   'Epidemi dan Wabah Penyakit', 'Lainnya'],
}
BASAH = set(sum([GRUP[k] for k in list(GRUP)[:4]], []))
IKG = {'Banjir': 'banjir', 'Cuaca ekstrem': 'angin', 'Tanah longsor': 'longsor', 'Gelombang pasang dan abrasi': 'pantai',
       'Kebakaran hutan dan lahan': 'api', 'Kekeringan': 'kering', 'Gempa bumi': 'gempa', 'Erupsi gunung api': 'gunung',
       'Kebakaran permukiman': 'rumah', 'Bencana nonalam dan sosial': 'orang'}


def i(v):
    try:
        return int(round(float(v or 0)))
    except (TypeError, ValueError):
        return 0


def ringkas(baris):
    o = defaultdict(int)
    for r in baris:
        for k in ('kejadian', 'meninggal', 'hilang', 'mengungsi', 'rumah_terendam', 'rumah_rusak_berat', 'rumah_rusak_sedang', 'rumah_rusak_ringan'):
            o[k] += i(r.get(k))
    o['rumah_rusak'] = o['rumah_rusak_berat'] + o['rumah_rusak_sedang'] + o['rumah_rusak_ringan']
    return o


ag = json.loads((PAP / 'sumber/dibi_agregat.json').read_text(encoding='utf-8'))
mu = json.loads((PAP / 'sumber/dibi_musim.json').read_text(encoding='utf-8'))
th26 = [r for r in ag['tahun_jenis'] if r['tahun'] == 2026]
semua = set(sum(GRUP.values(), []))
assert not [r['jenis_bencana'] for r in th26 if r['jenis_bencana'].strip() not in semua], 'jenis DIBI baru belum dikelompokkan'
T26 = ringkas(th26)
G26 = {g: ringkas([r for r in th26 if r['jenis_bencana'].strip() in js]) for g, js in GRUP.items()}
B26 = ringkas([r for r in th26 if r['jenis_bencana'].strip() in BASAH])
BULAN = {(r['tahun'], i(r['bulan'])): i(r['kejadian']) for r in ag['bulan']}
MUSIM = [r for r in mu['musim'] if r['jenis_bencana'].strip() in BASAH]
TM = ringkas(MUSIM)
_p = defaultdict(list)
for r in MUSIM:
    _p[r['provinsi']].append(r)
PROVM = sorted(((p, ringkas(v)) for p, v in _p.items()), key=lambda x: -x[1]['kejadian'])
PERSEN_BASAH = round(100 * B26['kejadian'] / T26['kejadian'])

# ---------------------------------------------------------------- laporan harian 19 Des (Koordalops 18 Des 07.00 sampai 19 Des 07.00 WIB)
LAP_TOTAL = 36
LAP_BARU = 24
# (kode prov, kab/kota di peta, banjir belum surut sepenuhnya menurut kolom Kondisi Mutakhir)
LAP = [('11', 'Pidie', 1), ('11', 'Pidie Jaya', 0), ('12', 'Deli Serdang', 1), ('12', 'Mandailing Natal', 0),
       ('14', 'Pelalawan', 1), ('14', 'Kampar', 0), ('14', 'Kota Pekanbaru', 1), ('14', 'Rokan Hilir', 1),
       ('13', 'Dharmasraya', 0), ('13', 'Kota Padang', 0), ('13', 'Sijunjung', 1), ('13', 'Pasaman Barat', 0), ('13', 'Pasaman', 0),
       ('13', 'Lima Puluh Kota', 1), ('13', 'Padang Pariaman', 0), ('15', 'Sarolangun', 0), ('17', 'Seluma', 0),
       ('16', 'Musi Rawas Utara', 1), ('16', 'Ogan Komering Ulu', 1), ('32', 'Bogor', 0), ('32', 'Kota Bekasi', 0),
       ('33', 'Klaten', 0), ('33', 'Purbalingga', 0), ('33', 'Wonogiri', 0), ('33', 'Grobogan', 0),
       ('34', 'Sleman', 0), ('34', 'Gunungkidul', 0), ('34', 'Kulon Progo', 0),
       ('35', 'Bondowoso', 0), ('35', 'Mojokerto', 0), ('35', 'Jember', 0), ('35', 'Nganjuk', 0), ('35', 'Magetan', 1)]
_nama = {(pc[:2], re.sub(r'\s+', '', nm.lower())): pc for pc, nm in B.NAMA_PC.items()}


def pcode(p, k):
    pc = B.PC.get((p, k)) or _nama.get((p, re.sub(r'\s+', '', k.lower())))
    assert pc, f'kab tidak ada di peta: {p} {k}'
    return pc


LAP = [(pcode(p, k), k, b) for p, k, b in LAP]
N_LAP_KAB = len(LAP)
N_BELUM = sum(b for _, _, b in LAP)

# status keadaan darurat tingkat provinsi menurut laporan harian 19 Des
STATUS = [('11', 'Aceh', 'Siaga darurat', '31 Januari 2027'), ('12', 'Sumatera Utara', 'Transisi darurat ke pemulihan', '31 Desember 2026'),
          ('13', 'Sumatera Barat', 'Siaga darurat', '18 Januari 2027'), ('14', 'Riau', 'Siaga darurat', '31 Januari 2027'),
          ('32', 'Jawa Barat', 'Siaga darurat', '30 April 2027'), ('34', 'DI Yogyakarta', 'Siaga darurat', '28 Februari 2027'),
          ('35', 'Jawa Timur', 'Siaga darurat', '2 Mei 2027')]

# ---------------------------------------------------------------- BMKG 18 sampai 21 Des (laporan BMKG kepada Kepala BNPB, 19 Des)
SIAGA = ['Aceh', 'Sumatera Utara', 'Sumatera Barat', 'Jambi', 'Sumatera Selatan', 'Kepulauan Bangka Belitung', 'Bengkulu', 'Lampung',
         'DKI Jakarta', 'Jawa Barat', 'Jawa Tengah', 'Jawa Timur', 'Bali', 'Nusa Tenggara Timur', 'Kalimantan Barat', 'Kalimantan Tengah',
         'Kalimantan Selatan', 'Sulawesi Barat', 'Sulawesi Selatan', 'Papua Tengah', 'Papua Pegunungan', 'Papua', 'Papua Selatan']
SEDANG = ['Riau', 'Kepulauan Riau', 'Banten', 'Daerah Istimewa Yogyakarta', 'Nusa Tenggara Barat', 'Kalimantan Timur', 'Sulawesi Utara',
          'Gorontalo', 'Sulawesi Tengah', 'Sulawesi Tenggara', 'Maluku Utara', 'Maluku', 'Papua Barat Daya', 'Papua Barat']
ANGIN = ['Jawa Timur', 'Sulawesi Selatan', 'Nusa Tenggara Timur']
K_SIAGA = {B.KODE[p] for p in SIAGA}
K_SEDANG = {B.KODE[p] for p in SEDANG}
assert len(K_SIAGA) == 23 and len(K_SEDANG) == 14 and not K_SIAGA & K_SEDANG

# ---------------------------------------------------------------- OMC
OMC = [  # posko, wilayah, periode, sorti, bahan (kg), jam terbang
    ('Bandara Sultan Iskandar Muda', 'Aceh', '18 Nov–18 Des', 83, 39200 + 39200, '196 jam 50 menit'),
    ('Bandara Kualanamu', 'Aceh bagian tengah dan selatan', '17–18 Des', 5, 1000 + 4000, '11 jam 24 menit'),
    ('Lanud Soewondo, TNI AU', 'Aceh', '21 Nov–9 Des', 25, 17600 + 2400, '53 jam 15 menit'),
    ('Bandara Silangit', 'Sumatera Utara', '28 Nov–2 Des', 12, 7800 + 4000, '27 jam 11 menit')]
OMC_SORTI = sum(x[3] for x in OMC)
OMC_KG = sum(x[4] for x in OMC)
OMC_REDUKSI = '17,39'

ANGKA = dict(kej26=T26['kejadian'], md26=T26['meninggal'], hl26=T26['hilang'], ung26=T26['mengungsi'], rr26=T26['rumah_rusak'],
             basah26=B26['kejadian'], persen_basah=PERSEN_BASAH, kej_musim=TM['kejadian'], md_musim=TM['meninggal'], hl_musim=TM['hilang'],
             ung_musim=TM['mengungsi'], rt_musim=TM['rumah_terendam'], prov_musim=len(PROVM), lap_total=LAP_TOTAL, lap_baru=LAP_BARU,
             lap_kab=N_LAP_KAB, lap_belum=N_BELUM, n_siaga=len(SIAGA), n_sedang=len(SEDANG), n_status=len(STATUS),
             omc_sorti=OMC_SORTI, omc_kg=OMC_KG, omc_reduksi=OMC_REDUKSI, r1=L['r1'], r2=L['r2'], n1=L['n1'], n2=L['n2'],
             log_prov=L['log_prov'], log_kab=L['log_kab'])
(B.AKAR / 'data/nt/angka_kabinetalks.json').write_text(json.dumps(ANGKA, ensure_ascii=False, indent=1), encoding='utf-8')

F = {}
# ---------------------------------------------------------------- ringkasan
RK = [('grafik', 'Kondisi 2026', f'BNPB mencatat <b>{fmt(T26["kejadian"])} kejadian bencana</b> sampai 18 Desember. Sejak 1 November, <b>{TM["kejadian"]} kejadian</b> banjir, longsor, dan cuaca ekstrem terjadi di {len(PROVM)} provinsi.', '5–6'),
      ('awan', 'Peringatan BMKG', f'BMKG memperingatkan hujan lebat di <b>{len(SIAGA)} provinsi</b> pada 18–21 Desember. <b>{len(STATUS)} provinsi</b> sudah menetapkan status keadaan darurat.', '8'),
      ('sinyal', 'Peringatan ke warga', 'Pusdalops BNPB meneruskan peringatan BMKG kepada BPBD selama 24 jam, lalu BPBD dan desa menggerakkan <b>evakuasi warga</b>.', '9'),
      ('truk', 'Kesiapan Nataru', f'BNPB mengirim logistik dan peralatan ke <b>{L["log_prov"]} provinsi dan {L["log_kab"]} kab/kota</b> dan menyiagakan posko 24 jam pada 23 Desember–3 Januari.', '10'),
      ('sasaran', 'Modifikasi cuaca', f'BNPB menerbangkan <b>{OMC_SORTI} sorti</b> untuk Aceh dan Sumatera Utara. OMC mengurangi intensitas hujan dan tidak menghilangkan hujan.', '12'),
      ('pulih', 'Pemulihan dan DSP', 'BNPB tetap menyalurkan Dana Siap Pakai ke daerah terdampak, <b>mendukung proses hukum</b>, dan membenahi pengawasan.', '14')]
PM = [('kamera', 'Pantau peringatan BMKG', 'Laman bmkg.go.id, aplikasi InfoBMKG, @infobmkg'), ('pin', 'Kenali bahaya di sekitar rumah', 'Sungai, lereng, dan saluran air'),
      ('paket', 'Siapkan tas siaga', 'Dokumen, obat, makanan, senter'), ('tim', 'Ikuti arahan BPBD', 'Evakuasi lebih awal saat diminta'),
      ('telp', 'Hubungi Call Center 117', 'Laporkan kejadian kepada BNPB, 24 jam')]
F['g-ringkas'] = f'''<div class="fig" id="g-ringkas" style="width:1500px;height:620px"><div class="rk rk6">
 <div class="ki">
  <div class="hero"><div><span class="es">Executive Summary</span><h3>Siaga bersama menghadapi puncak musim hujan</h3><p>BMKG memberi peringatan dini; BNPB bersama BPBD menggerakkan kesiapsiagaan, penanganan darurat, dan pemulihan.</p></div></div>
  <div class="ls">{''.join(f'<div class="l{" o" if n % 2 == 0 else ""}"><div class="ic">{ik(c)}</div><div class="t"><i>{j}</i><p>{t}</p></div><span class="rj">slide {s}</span></div>' for n, (c, j, t, s) in enumerate(RK))}</div>
 </div>
 <div class="ka"><h4>Langkah warga saat peringatan berlaku</h4>
  {''.join(f'<div class="ar{" s" if n % 2 == 0 else ""}"><div class="no">{ik(c)}</div><div><b>{a}</b><span>{b}</span></div></div>' for n, (c, a, b) in enumerate(PM))}
 </div></div></div>'''

# ---------------------------------------------------------------- kejadian 2026
NB = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
mb = max(BULAN.values())


def bln(m):
    v = [BULAN.get((y, m), 0) for y in (2025, 2026)]
    return ('<div class="bk"><div class="du">' + ''.join(f'<div><span>{x}</span><i class="y{n + 1}{" par" if (m == 12 and n == 1) else ""}" style="height:{x / mb * 330:.0f}px"></i></div>' for n, x in enumerate(v))
            + f'</div><b>{NB[m - 1]}</b></div>')


gj = sorted(G26.items(), key=lambda x: -x[1]['kejadian'])
mj = gj[0][1]['kejadian']
jen = ''.join(f'<div class="jb{" bs" if g in list(GRUP)[:4] else ""}"><span class="nm">{ik(IKG[g])}{g}</span><div class="bt"><i style="width:{o["kejadian"] / mj * 100:.0f}%"></i></div><b>{fmt(o["kejadian"])}</b><em>{fmt(o["meninggal"] + o["hilang"]) if o["meninggal"] + o["hilang"] else "–"}</em></div>' for g, o in gj)
F['g-tahun'] = f'''<div class="fig" id="g-tahun" style="width:1500px;height:620px"><div class="th">
 <div class="kr4">
  <div class="kp2 pr"><div class="ki2">{ik('grafik')}</div><div><b>{fmt(T26['kejadian'])}</b><span>kejadian bencana, 1 Januari–18 Desember 2026</span></div></div>
  <div class="kp2"><div class="ki2">{ik('orang')}</div><div><b>{fmt(T26['meninggal'])}</b><span>jiwa meninggal dan {T26['hilang']} hilang</span></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('tenda')}</div><div><b>{fmt(T26['mengungsi'])}</b><span>jiwa mengungsi</span></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('rumah')}</div><div><b>{fmt(T26['rumah_rusak'])}</b><span>rumah rusak berat, sedang, dan ringan</span></div></div>
 </div>
 <div class="bw2">
  <div class="kt"><div class="wl">Kejadian menurut jenis bencana, 2026</div>
   <div class="jh"><span>Jenis</span><span></span><span>Kejadian</span><span>Meninggal dan hilang</span></div>
   <div class="jl">{jen}</div>
   <div class="ctb">{ik('awan')}<span>Banjir, cuaca ekstrem, longsor, dan gelombang pasang mencakup <b>{PERSEN_BASAH} persen</b> kejadian ({fmt(B26['kejadian'])} kejadian).</span></div></div>
  <div class="kt"><div class="wl">Kejadian per bulan, 2025 dan 2026</div>
   <div class="hb3">{''.join(bln(m) for m in range(1, 13))}</div>
   <div class="lg"><span><i class="y1"></i>2025</span><span><i class="y2"></i>2026</span><span><i class="y2 par"></i>Desember 2026, baru sampai tanggal 18</span></div></div>
 </div></div></div>'''

# ---------------------------------------------------------------- musim hujan sejak 1 November
AMB = 10
TBM = [(p, o) for p, o in PROVM if o['kejadian'] >= AMB]
mxm = TBM[0][1]['kejadian']
PK = {'Daerah Istimewa Yogyakarta': 'DI Yogyakarta'}
tbm = ''.join(f'<tr><td class="lk"><b>{PK.get(p, p)}</b></td><td><div class="bt2"><i style="width:{o["kejadian"] / mxm * 80:.0f}%"></i><b>{o["kejadian"]}</b></div></td>'
              f'<td class="c">{o["meninggal"] + o["hilang"] or "–"}</td><td class="r">{fmt(o["mengungsi"]) if o["mengungsi"] else "–"}</td><td class="r">{fmt(o["rumah_terendam"]) if o["rumah_terendam"] else "–"}</td></tr>' for p, o in TBM)
sisa = ringkas([r for p, _ in PROVM[len(TBM):] for r in _p[p]])
tbm += f'<tr class="ls2"><td class="lk"><b>{len(PROVM) - len(TBM)} provinsi lain</b></td><td><div class="bt2"><b>{sisa["kejadian"]}</b></div></td><td class="c">{sisa["meninggal"] + sisa["hilang"] or "–"}</td><td class="r">{fmt(sisa["mengungsi"]) if sisa["mengungsi"] else "–"}</td><td class="r">{fmt(sisa["rumah_terendam"])}</td></tr>'
BELUM_NAMA = [k for _, k, b in LAP if b]
F['g-musim'] = f'''<div class="fig" id="g-musim" style="width:1500px;height:620px"><div class="ms">
 <div class="kol">
  <div class="kp2 pr"><div class="ki2">{ik('banjir')}</div><div><b>{TM['kejadian']}</b><span>kejadian banjir, longsor, dan cuaca ekstrem</span><em>1 November–18 Desember 2026</em></div></div>
  <div class="kp2"><div class="ki2">{ik('orang')}</div><div><b>{TM['meninggal']}</b><span>jiwa meninggal dan {TM['hilang']} hilang</span></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('tenda')}</div><div><b>{fmt(TM['mengungsi'])}</b><span>jiwa mengungsi</span></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('rumah')}</div><div><b>{fmt(TM['rumah_terendam'])}</b><span>rumah terendam</span></div></div>
 </div>
 <div class="kt"><div class="wl">Provinsi dengan {AMB} kejadian atau lebih, 1 November–18 Desember</div>
  <table class="tb tm"><thead><tr><th style="width:26%">Provinsi</th><th style="width:30%">Kejadian</th><th style="width:14%">Meninggal dan hilang</th><th style="width:14%">Mengungsi (jiwa)</th><th style="width:16%">Rumah terendam</th></tr></thead><tbody>{tbm}</tbody></table></div>
 <div class="kt kn24"><div class="hb o">{ik('jam')}<b>24 jam terakhir</b></div>
  <div class="c24"><b>{LAP_TOTAL}</b><span>kejadian dilaporkan BPBD, 18 Desember pukul 07.00 sampai 19 Desember pukul 07.00 WIB</span></div>
  <div class="g24"><div><b>{LAP_BARU}</b><span>kejadian baru, sisanya masih berlangsung</span></div><div><b>{N_LAP_KAB}</b><span>kab/kota terdampak hujan dan angin</span></div></div>
  <div class="wl">Banjir belum surut sepenuhnya</div>
  <div class="bl24">{''.join(f'<span>{k}</span>' for k in BELUM_NAMA)}</div></div>
</div></div>'''

# ---------------------------------------------------------------- peta peringatan BMKG dan status darurat
WP = {'siaga': '#E8892F', 'sedang': '#F3D37A', 'nol': '#E6E9EE'}
geo_prov = json.loads((B.AKAR / 'geo/provinsi.json').read_text(encoding='utf-8'))
K_STATUS = {k for k, *_ in STATUS}


def peta_bmkg(L0, L1, B0, B1, W, H, inset):
    X = lambda lon: (lon - L0) / (L1 - L0) * W
    Y = lambda lat: (B1 - lat) / (B1 - B0) * H
    sv = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" class="pts">']

    def jalur(g):
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        d = ''
        for poly in polys:
            ring = poly[0]
            if len(ring) < 4:
                continue
            xs = [X(p[0]) for p in ring]; ys = [Y(p[1]) for p in ring]
            if max(xs) < -5 or min(xs) > W + 5 or max(ys) < -5 or min(ys) > H + 5:
                continue
            d += 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in zip(xs, ys)) + 'Z'
        return d
    for f in B.geo['features']:
        pc = f['properties']['pcode']
        w = WP['siaga'] if pc[:2] in K_SIAGA else WP['sedang'] if pc[:2] in K_SEDANG else WP['nol']
        d = jalur(f['geometry'])
        if d:
            sv.append(f'<path d="{d}" fill="{w}" stroke="{w}" stroke-width=".6"/>')
    for f in geo_prov['features']:
        k = f['properties']['kode']
        d = jalur(f['geometry'])
        if d:
            tebal = 3.2 if k in K_STATUS else 1.0
            sv.append(f'<path d="{d}" fill="none" stroke="#051C2C" stroke-width="{tebal}" stroke-linejoin="round"/>')
    for pc, k, b in LAP:
        if pc not in B.PUSAT:
            continue
        lo, la = B.PUSAT[pc]
        if inset and not (L0 <= lo <= L1 and B0 <= la <= B1):
            continue
        r = 7 if inset else 6.5
        sv.append(f'<circle cx="{X(lo):.1f}" cy="{Y(la):.1f}" r="{r}" fill="{"#C8102E" if b else "#1D5FAE"}" stroke="#fff" stroke-width="1.8"/>')
    return ''.join(sv) + '</svg>'


B.peta(93.5, 141.2, -11.2, 6.2, 10, 10)   # mengisi B.PUSAT (titik tengah kab/kota)
st = ''.join(f'<tr><td class="lk"><b>{n}</b></td><td>{s}</td><td class="c">{t}</td></tr>' for _, n, s, t in STATUS)
GA = [('Awu', 'Kepulauan Sangihe'), ('Merapi', 'Sleman, Magelang, Boyolali, Klaten'), ('Semeru', 'Lumajang dan Malang')]
F['g-peringatan'] = f'''<div class="fig" id="g-peringatan" style="width:1500px;height:620px"><div class="rw">
 <div class="kiri"><div class="pt">{peta_bmkg(94.0, 141.6, -11.3, 6.4, 846, 314, False)}</div>
  <div class="pj"><b class="sj">Jawa dan Bali</b>{peta_bmkg(105.0, 116.0, -8.95, -5.65, 860, 256, True)}</div>
  <div class="lgt"><span><i style="background:{WP['siaga']}"></i>Siaga hujan lebat</span><span><i style="background:{WP['sedang']}"></i>Hujan sedang</span><span><i style="background:{WP['nol']}"></i>Tanpa peringatan</span><span><i class="gt"></i>Status darurat provinsi</span><span><i class="o b"></i>Kejadian 24 jam</span><span><i class="o r"></i>Belum surut</span></div></div>
 <div class="kanan">
  <div class="kt kst"><div class="hb">{ik('bendera')}<b>Status keadaan darurat tingkat provinsi</b></div>
   <table class="tb"><thead><tr><th style="width:34%">Provinsi</th><th style="width:38%">Status</th><th>Berlaku sampai</th></tr></thead><tbody>{st}</tbody></table></div>
  <div class="kt kag"><div class="hb b">{ik('angin')}<b>Angin kencang, 18–21 Desember</b></div><div class="ag">{''.join(f'<span>{a}</span>' for a in ANGIN)}</div></div>
  <div class="kt kag"><div class="hb u">{ik('gunung')}<b>Gunung api berstatus Siaga (Level III)</b></div>
   <div class="ga">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in GA)}</div></div>
 </div></div></div>'''

# ---------------------------------------------------------------- alur peringatan dini sampai warga bertindak
AL = [('radar', 'BMKG', 'Menerbitkan prakiraan dan peringatan dini cuaca untuk wilayah yang terancam', 'b0'),
      ('gedung', 'Pusdalops BNPB', 'Meneruskan peringatan kepada BPBD dan mengatur dukungan selama 24 jam', 'b1'),
      ('sirene', 'BPBD dan pemerintah desa', 'Menyebarkan peringatan ke warga, memeriksa titik rawan, dan menyiapkan evakuasi', 'b2'),
      ('rumah', 'Keluarga dan warga', 'Menjauhi sungai dan lereng, lalu mengungsi lebih awal saat diminta', 'b3')]
LW = {'Sebelum hujan lebat': ('kal', [('Bersihkan saluran air', 'Pastikan drainase tidak tersumbat'), ('Pangkas ranting pohon', 'Kurangi risiko pohon tumbang'),
                                      ('Kenali jalur evakuasi', 'Tentukan tempat aman terdekat'), ('Siapkan tas siaga', 'Dokumen, obat, makanan, senter')]),
      'Saat peringatan berlaku': ('awan', [('Pantau kanal resmi', 'InfoBMKG dan media sosial @infobmkg'), ('Hindari sungai dan lereng', 'Terutama saat hujan lebat'),
                                           ('Kenali tanda awal', 'Debit sungai naik, lereng retak, tanah bergerak'), ('Evakuasi lebih awal', 'Ikuti arahan BPBD')]),
      'Sesudah kejadian': ('pulih', [('Laporkan kejadian', 'Call Center BNPB 117 dan BPBD setempat'), ('Tunggu arahan resmi', 'Sebelum kembali ke rumah'),
                                     ('Waspadai hujan susulan', 'Banjir dan longsor bisa berulang'), ('Ikuti pendataan', 'Agar bantuan sampai tepat sasaran')])}
F['g-alur'] = f'''<div class="fig" id="g-alur" style="width:1500px;height:620px"><div class="alr">
 <div class="rantai">{''.join(f'<div class="cv {c}"><div class="ic">{ik(i_)}</div><div><b>{a}</b><span>{b}</span></div></div>' for i_, a, b, c in AL)}</div>
 <div class="tiga">{''.join(f'<div class="kt"><div class="hb{" o" if n == 1 else " b" if n == 2 else ""}">{ik(ic)}<b>{j}</b></div>' + ''.join(f'<div class="lk3"><u>{m + 1}</u><div><b>{a}</b><span>{b}</span></div></div>' for m, (a, b) in enumerate(xs)) + '</div>' for n, (j, (ic, xs)) in enumerate(LW.items()))}</div>
</div></div>'''

# ---------------------------------------------------------------- kesiapan Nataru
BT = L['bantuan']
PRL = [('amb', BT['mobil_rescue'], 'mobil rescue'), ('truk', BT['tangki_air'], 'truk tangki air'), ('panci', BT['dapur_umum'], 'mobil dapur umum'),
       ('perahu', BT['perahu'], 'perahu dan mesin'), ('sendok', BT['mss'], 'paket makanan siap saji'), ('lapis', BT['selimut'], 'lembar selimut')]
STK = [('matras', 60 + 29550 + 23490, 'matras'), ('lapis', 60 + 34560, 'selimut'), ('tenda', 2 + 127 + 73, 'tenda pengungsi'), ('sendok', 22500, 'makanan siap saji')]
kt = lambda xs: ''.join(f'<div class="g">{ik(c)}<div><b>{fmt(n)}</b><span>{t}</span></div></div>' for c, n, t in xs)
F['g-nataru'] = f'''<div class="fig" id="g-nataru" style="width:1500px;height:620px"><div class="nt">
 <div class="kol">
  <div class="kp2 pr"><div class="ki2">{ik('radar')}</div><div><span class="at">Perkiraan beban, 23 Desember–3 Januari</span><b>{L['r1']} sampai {L['r2']} kejadian per hari</b><em>Rata-rata harian pada dua Nataru terakhir</em></div></div>
  <div class="kp2"><div class="ki2 x1">{ik('kal')}</div><div><b>{L['n1']}</b><span>kejadian, Nataru 2024/2025</span><em>{L['kab1']} kab/kota</em></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('kal')}</div><div><b>{L['n2']}</b><span>kejadian, Nataru 2025/2026</span><em>{L['kab2']} kab/kota, {fmt(L['ung2'])} jiwa mengungsi</em></div></div>
  <div class="c117"><b>117</b><span>Call Center BNPB, 24 jam</span></div>
 </div>
 <div class="kt kb"><div class="hb o">{ik('truk')}<b>Bantuan BNPB ke BPBD, dikirim 10–16 Desember</b></div>
  <div class="cap">{L['log_prov']} provinsi dan {L['log_kab']} kab/kota</div><div class="g2">{kt(PRL)}</div>
  <div class="wl">Stok cadangan Gudang Jatiasih, Bekasi</div><div class="g2 s l">{kt(STK)}</div></div>
 <div class="kt kps"><div class="hb">{ik('tim')}<b>Posko dan dukungan lintas lembaga</b></div>
  <div class="pp5"><div class="p">{ik('gedung')}<div><b>Posko siaga BNPB 24 jam</b><span>23 Desember 2026–3 Januari 2027, terhubung ke Posko Operasi Lilin Polri</span></div></div>
  <div class="p">{ik('tim')}<div><b>Tim Reaksi Cepat BNPB</b><span>Mendampingi BPBD sesudah kejadian</span></div></div>
  <div class="p">{ik('orang')}<div><b>21.000 personel Tagana</b><span>Disiagakan Kementerian Sosial bersama 800 lumbung sosial</span></div></div>
  <div class="p">{ik('perisai')}<div><b>TNI, Polri, kementerian, dan BUMN</b><span>Kementerian PU, Kementerian ESDM, PLN, dan Pertamina menyiagakan sarana</span></div></div></div></div>
</div></div>'''

# ---------------------------------------------------------------- OMC
LK = [('radar', 'BMKG membaca awan', 'BMKG memantau awan hujan yang bergerak menuju daerah rawan.'),
      ('awan', 'Pesawat menyemai awan', 'Pesawat menabur garam (NaCl) atau kapur tohor (CaO) di awan sasaran.'),
      ('banjir', 'Hujan berkurang di daerah rawan', 'Hujan turun lebih awal di laut atau intensitasnya berkurang di darat.')]
om = ''.join(f'<tr><td class="lk"><b>{a}</b><span>{b}</span></td><td class="c">{c}</td><td class="c"><b>{d}</b></td><td class="r">{fmt(e)}</td><td class="c">{f}</td></tr>' for a, b, c, d, e, f in OMC)
om += f'<tr class="tot"><td class="lk"><b>Jumlah</b></td><td></td><td class="c">{OMC_SORTI}</td><td class="r">{fmt(OMC_KG)}</td><td></td></tr>'
SY = [('dok', 'Status keadaan darurat', 'Kepala daerah menetapkan status siaga atau tanggap darurat'), ('surat', 'Surat permohonan', 'Kepala daerah memohon OMC kepada BNPB'),
      ('radar', 'Kajian kondisi cuaca', 'BMKG menilai awan dan cuaca; OMC Sumatera Utara dihentikan 2 Desember atas rekomendasi BMKG')]
F['g-omc'] = f'''<div class="fig" id="g-omc" style="width:1500px;height:620px"><div class="om">
 <div class="kt"><div class="hb">{ik('awan')}<b>Cara kerja OMC</b></div>
  {''.join(f'<div class="lk3 st"><u>{n + 1}</u><div><b>{a}</b><span>{b}</span></div></div>' for n, (c, a, b) in enumerate(LK))}
  <div class="nb2">{ik('cek')}<span><b>OMC mengurangi intensitas hujan</b> dan tidak menghilangkan hujan. Normalisasi sungai, sabo dam, dan penataan ruang tetap menjadi upaya utama.</span></div></div>
 <div class="kt"><div class="hb o">{ik('jalan')}<b>Operasi untuk Aceh dan Sumatera Utara sampai 18 Desember</b></div>
  <table class="tb to"><thead><tr><th style="width:33%">Posko dan wilayah semai</th><th style="width:21%">Periode</th><th style="width:9%">Sorti</th><th style="width:15%">Bahan semai (kg)</th><th>Jam terbang</th></tr></thead><tbody>{om}</tbody></table>
  <div class="hs"><div class="hs1"><b>{OMC_REDUKSI}%</b><span>pengurangan intensitas hujan di Aceh menurut tim OMC</span></div><p>Tim OMC menghitungnya dari penakar hujan ARG dan AWS, dengan membandingkan hujan sebelum dan selama operasi sampai 17 Desember.</p></div></div>
 <div class="kt"><div class="hb b">{ik('cek')}<b>Dasar pelaksanaan</b></div>
  <div class="pp5">{''.join(f'<div class="p">{ik(c)}<div><b>{a}</b><span>{b}</span></div></div>' for c, a, b in SY)}</div></div>
</div></div>'''

# ---------------------------------------------------------------- pemulihan dan tata kelola DSP
PL = [('rumah', 'Hunian tetap mandiri', 'Nilai bantuan naik dari Rp60 juta menjadi <b>Rp70 juta per unit</b> untuk rumah rusak berat'),
      ('palu', 'Perbaikan rumah', 'Perbaikan rumah rusak ringan dan sedang berjalan di Aceh, Sumatera Utara, dan Sumatera Barat'),
      ('kal', 'Rencana pemulihan 2026–2028', 'BNPB menyusun Rencana Rehabilitasi dan Rekonstruksi bersama Bappenas'),
      ('aliran', 'Cegah banjir berulang', 'Pemerintah mempercepat normalisasi sungai dan pembangunan sabo dam, misalnya di Tapanuli Tengah')]
TK = [('perisai', 'Mendukung proses hukum', 'BNPB menghormati dan mendukung proses hukum oleh KPK dan Puspom TNI.'),
      ('truk', 'Bantuan bagi korban tetap berjalan', 'Penyaluran Dana Siap Pakai ke daerah terdampak tidak berhenti dan diawasi.'),
      ('cek', 'Membenahi pengelolaan', 'BNPB memperketat pengawasan, keterbukaan, dan proses pengadaan.')]
F['g-pulih'] = f'''<div class="fig" id="g-pulih" style="width:1500px;height:620px"><div class="pl">
 <div class="kt"><div class="hb">{ik('pulih')}<b>Pemulihan pascabencana Sumatera 2025</b></div>
  <div class="pp5">{''.join(f'<div class="p">{ik(c)}<div><b>{a}</b><span>{b}</span></div></div>' for c, a, b in PL)}</div></div>
 <div class="kt kd"><div class="hb o">{ik('uang')}<b>Dana Siap Pakai bencana alam 2026</b></div>
  <div class="dsp"><div class="d1"><span>Tersalur ke daerah terdampak</span><b>Rp5,34 triliun</b></div><div class="d2"><span>Pagu Dana Siap Pakai</span><b>Rp8,74 triliun</b></div></div>
  <div class="ket6">Data penyaluran per 30 November 2026</div>
  <div class="wl">Komitmen tata kelola</div>
  {''.join(f'<div class="lk3"><u>{n + 1}</u><div><b>{a}</b><span>{b}</span></div></div>' for n, (c, a, b) in enumerate(TK))}</div>
</div></div>'''

# ---------------------------------------------------------------- pesan layar penuh
F['g-pesan'] = f'''<div class="fig" id="g-pesan" style="width:1600px;height:900px"><div class="pd">
 <img class="bg" src="{{IMG:kepala-arahan.jpg}}"><div class="gr"></div>
 <div class="isi">
  <span class="pil">PESAN UNTUK MASYARAKAT</span>
  <div class="ln">
   <div><i>1</i><span><b>Pantau peringatan resmi BMKG</b> lewat aplikasi InfoBMKG dan media sosial @infobmkg.</span></div>
   <div><i>2</i><span><b>Siapkan tas siaga dan kenali jalur evakuasi</b> di sekitar rumah.</span></div>
   <div><i>3</i><span><b>Ikuti arahan BPBD</b> dan laporkan kejadian ke Call Center 117.</span></div>
  </div>
  <p class="q">Siaga bersama, <em>waspada dari rumah sampai daerah.</em></p>
  <div class="ak">{ik('sirena')}<span><b>BNPB bersiaga 24 jam selama Natal dan Tahun Baru</b> bersama BMKG, BPBD, TNI, Polri, dan kementerian.</span></div>
 </div>
 <span class="kr">Foto: Komunikasi Kebencanaan BNPB, Danung Arifin, Lanud Halim Perdanakusuma, 18 Oktober 2026</span>
</div></div>'''

CSS = (B.DI / 'linsek.css').read_text(encoding='utf-8') + (B.DI / 'kt.css').read_text(encoding='utf-8')
html = (B.DI / 'gambar.html').read_text(encoding='utf-8')
kepala, sisa_ = html.split('</style>', 1)
kepala = kepala.split('/*KT-CSS*/')[0]
simbol = sisa_.split('</symbol></svg>\n', 1)[0] + '</symbol>'
REM = ('<symbol id="i-motor" viewBox="0 0 24 24"><circle cx="5" cy="16.5" r="3.2"/><circle cx="19" cy="16.5" r="3.2"/><path d="M5 16.5l4-6h6l-3 6H5M15 10.5l4 6M15 10.5l-1.2-3.5H17M6.5 9.5H10"/></symbol>'
       if 'id="i-motor"' not in simbol else '')
(B.DI / 'gambar.html').write_text(kepala + '/*KT-CSS*/' + CSS + '</style>' + simbol + REM + '</svg>\n' + '\n'.join(F.values()) + '\n</body></html>', encoding='utf-8')
print(json.dumps(ANGKA, ensure_ascii=False))
pakai = set(re.findall(r'href="#i-([a-z0-9-]+)"', '\n'.join(F.values())))
ada = set(re.findall(r'id="i-([a-z0-9-]+)"', html + REM + (B.DI / '_ikon.html').read_text(encoding='utf-8')))
print('ikon hilang', pakai - ada)
