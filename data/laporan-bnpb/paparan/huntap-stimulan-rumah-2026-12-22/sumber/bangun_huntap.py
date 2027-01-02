"""Diagram paparan Progres Bantuan Stimulan Rumah Rusak dan Hunian Tetap di Tiga Provinsi, 22 Desember 2026.

Data: data/nt/asal.txt (teks PPTX "HUNTAP PROGRESS BANTUAN STIMULAN RUMAH 3 PROVINSI (UPDATE KABAN)", 15 slide tampil; 3 slide tersembunyi tidak dipakai).
Pembetulan terhadap bahan asal ditulis di fungsi betul() dan dilaporkan ke pemilik.
Jalankan: python bangun_huntap.py lalu node gambar.mjs
"""
import json
from PIL import ImageFont
import re
from pathlib import Path

DI = Path(__file__).resolve().parent
AKAR = DI.parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
fmt = lambda n: f'{n:,}'.replace(',', '.')
nol = lambda n: fmt(n) if n else '–'
des = lambda x, d=2: f'{x:,.{d}f}'.replace(',', '#').replace('.', ',').replace('#', '.')
ik = lambda n: f'<svg class="ik"><use href="#i-{n}"/></svg>'

# ---------------------------------------------------------------- baca bahan asal
SL = re.split(r'## Slide \d+\n', (AKAR / 'data/nt/asal.txt').read_text(encoding='utf-8'))[1:]
BAKU = {'Batubara': 'Batu Bara', 'Langsa': 'Kota Langsa', 'Lhokseumawe': 'Kota Lhokseumawe', 'Kota Lhoukseumawe': 'Kota Lhokseumawe',
        'Subulussalam': 'Kota Subulussalam', 'Binjai': 'Kota Binjai', 'Padang': 'Kota Padang', 'Padang Panjang': 'Kota Padang Panjang', 'Pariaman': 'Kota Pariaman'}


def baca(i):
    """Kelompok baris bernomor per provinsi: [{kab: [angka]}], dipisah baris TOTAL/JUMLAH."""
    kel, o = [], {}
    for l in SL[i - 1].splitlines():
        c = [x.strip() for x in l.split('\t')]
        if re.fullmatch(r'\d+', c[0]) and len(c) >= 4:
            n = re.sub(r'^Kab\. ', '', c[1])
            o[BAKU.get(n, n)] = [0 if x in ('-', '') else int(re.sub(r'[.,]', '', x)) for x in c[2:]]
        elif c[0] in ('TOTAL', 'JUMLAH') and o:
            kel.append(o); o = {}
    return kel


PV = ['Aceh', 'Sumatera Utara', 'Sumatera Barat']
RSR = [baca(i)[0] for i in (4, 5, 6)]        # kab: RS unit, Rp RS, RR unit, Rp RR, total Rp
RB = baca(8)                                 # kab: unit, Rp
PRG = [baca(i)[0] for i in (9, 10, 11)]      # kab: sudah reviu, proses reviu, proses pelaksanaan, selesai, jumlah
T27 = baca(12)                               # kab: target direviu, disalurkan 2026, rencana 2027
assert len(RB) == len(T27) == 3

# pembetulan bahan asal (dilaporkan ke pemilik)
RB[0]['Aceh Tengah'][1] = 80 * 70_000_000    # asal Rp2,1 miliar untuk 80 unit
RB[0]['Aceh Timur'][1] = 420 * 70_000_000    # asal Rp32,9 miliar untuk 420 unit
for k in ('Aceh Timur', 'Pidie Jaya'):       # asal 390 dan 11
    PRG[0][k][4] = PRG[0][k][2] + PRG[0][k][3]
for g, t in zip(RB, T27):                    # penyaluran 2026 mengikuti rincian slide 8 (Tapanuli Utara dan Tapanuli Tengah tertukar di slide 12)
    for k, v in t.items():
        v[1] = g.get(k, [0])[0]
        v[2] = max(v[0] - v[1], 0)
jml = lambda d, j: sum(v[j] for v in d.values())
for d in RSR:
    for v in d.values():
        assert v[1] == v[0] * 30_000_000 and v[3] == v[2] * 15_000_000 and v[4] == v[1] + v[3]
for d in RB:
    assert all(v[1] == v[0] * 70_000_000 for v in d.values())
for d in PRG:
    assert all(v[2] + v[3] == v[4] for v in d.values())
RS, RR = [jml(d, 0) for d in RSR], [jml(d, 2) for d in RSR]
NRR = [jml(d, 4) for d in RSR]
U, N = [jml(d, 0) for d in RB], [jml(d, 1) for d in RB]
assert (sum(RS), sum(RR), sum(NRR), sum(U), sum(N)) == (45085, 76553, 2500845000000, 5000, 350000000000)
SR, PR, PP, SE = [[jml(d, j) for d in PRG] for j in range(4)]
assert (sum(SR), sum(PR), sum(PP), sum(SE)) == (31618, 6468, 3082, 1119)
R27 = [a - b for a, b in zip(SR, U)]
assert sum(R27) == 26618 and R27 == [23607, 1482, 1529]
TOT_U, TOT_N = sum(RS) + sum(RR) + sum(U), sum(NRR) + sum(N)
assert (TOT_U, TOT_N) == (126638, 2850845000000)
KABS = sum(map(len, RSR))
for t, p in zip(T27, PRG):
    for k in t:
        assert t[k][0] == p[k][0], k
ANGKA = dict(tot_unit=TOT_U, tot_t=TOT_N / 1e12, rsrr_unit=sum(RS) + sum(RR), rsrr_t=sum(NRR) / 1e12, rb_unit=sum(U), rb_m=sum(N) / 1e9, usulan=sum(SR) + sum(PR), sudah=sum(SR),
             belum=sum(PR), proses=sum(PP), selesai=sum(SE), butuh=sum(R27), butuh_t=sum(R27) * 70e6 / 1e12, kab=KABS, kab_rb=sum(map(len, RB)),
             selesai_aceh=SE[0], proses_aceh=PP[0], selesai_su=SE[1], selesai_sb=SE[2], unit_su=RS[1] + RR[1], unit_sb=RS[2] + RR[2],
             persen2=round(100 * (RSR[0]['Aceh Tamiang'][4] + RSR[0]['Aceh Utara'][4]) / NRR[0]))
(AKAR / 'data/nt/angka_huntap.json').write_text(json.dumps(ANGKA, ensure_ascii=False, indent=1), encoding='utf-8')
jt = lambda n: fmt(n // 1_000_000)
F = {}


def fig(id_, isi, w=1500, h=620):
    F[id_] = f'<div class="fig" id="{id_}" style="width:{w}px;height:{h}px">{isi}</div>'


# ---------------------------------------------------------------- ringkasan
RK = [('uang', 'Penyaluran anggaran', f'BNPB mentransfer <b>Rp{des(TOT_N/1e12)} triliun untuk {fmt(TOT_U)} rumah</b> ke pemerintah daerah, atau 100 persen dari pagu.', 'slide 5'),
      ('palu', 'Rusak sedang dan ringan', f'Bantuan Rp{des(sum(NRR)/1e12)} triliun menjangkau <b>{fmt(sum(RS)+sum(RR))} rumah</b> di {KABS} kabupaten/kota.', 'slide 6–7'),
      ('rumah', 'Rusak berat', f'BNPB menyalurkan <b>Rp350 miliar untuk {fmt(sum(U))} hunian tetap</b> sampai 17 Desember 2026.', 'slide 10'),
      ('grafik', 'Progres hunian tetap', f'Penyedia menyelesaikan <b>{fmt(sum(SE))} unit</b> dan sedang membangun {fmt(sum(PP))} unit lainnya.', 'slide 9–12'),
      ('kal', 'Kebutuhan 2027', f'BNPB membutuhkan <b>Rp{des(sum(R27)*70e6/1e12)} triliun</b> untuk {fmt(sum(R27))} hunian tetap berikutnya.', 'slide 14'),
      ('sinyal', 'Kendala lapangan', 'Harga dan pasokan material, tenaga tukang, serta kelengkapan dokumen daerah <b>memperlambat pembangunan</b>.', 'slide 16–17')]
TL = [('tim', 'Pantau setiap provinsi', 'PIC BNPB mengawasi pembangunan di tiap provinsi'), ('uang', 'Bayar penyedia', 'Daerah membayar sesuai pedoman teknis'),
      ('dok', 'Lengkapi dokumen', 'Daerah memperbaiki usulan tahap berikutnya'), ('cek', 'Selesaikan laporan tahap I', 'Syarat mengajukan tahap berikutnya'),
      ('cari', 'Tuntaskan reviu usulan', f'{fmt(sum(PR))} usulan masih dalam reviu')]
fig('g-ringkas', f'''<div class="rk rk6"><div class="ki">
  <div class="hero"><div><span class="es">Executive Summary</span><h3>Dana 2026 sudah tersalur, pembangunan berjalan</h3><p>Bantuan rumah rusak pascabencana Siklon Senyar di Aceh, Sumatera Utara, dan Sumatera Barat.</p></div></div>
  <div class="ls">{''.join(f'<div class="l{" o" if n % 2 == 0 else ""}"><div class="ic">{ik(c)}</div><div class="t"><i>{j}</i><p>{t}</p></div><span class="rj">{s}</span></div>' for n, (c, j, t, s) in enumerate(RK))}</div></div>
 <div class="ka"><h4>Tindak lanjut</h4>{''.join(f'<div class="ar{" s" if n % 2 == 0 else ""}"><div class="no">{ik(c)}</div><div><b>{a}</b><span>{b}</span></div></div>' for n, (c, a, b) in enumerate(TL))}</div></div>''')

# ---------------------------------------------------------------- realisasi anggaran
KT = [('Rusak berat', 'RB', 'c1', sum(U), sum(N), 70), ('Rusak sedang', 'RS', 'c2', sum(RS), sum(RS) * 30_000_000, 30), ('Rusak ringan', 'RR', 'c3', sum(RR), sum(RR) * 15_000_000, 15)]
trp = lambda n: f'Rp{des(n/1e12)} triliun' if n >= 1e12 else f'Rp{fmt(n//10**9)} miliar'
bar = ''.join(f'<div class="{c}" style="flex:{n/1e9:.1f}"><b>{a[6:].capitalize()}</b><span>{des(100*n/TOT_N,1)}%</span></div>' for a, s, c, _, n, _ in KT)
tr = ''
for i, p in enumerate(PV):
    tr += (f'<tr><td class="lk"><b>{p}</b></td><td class="r">{fmt(U[i])}</td><td class="r">{fmt(RS[i])}</td><td class="r">{fmt(RR[i])}</td><td class="r"><b>{fmt(U[i]+RS[i]+RR[i])}</b></td>'
           f'<td class="r">{jt(N[i])}</td><td class="r">{jt(NRR[i])}</td><td class="r"><b>{jt(N[i]+NRR[i])}</b></td><td class="c"><span class="pl100">{ik("centang")}100%</span></td></tr>')
tr += (f'<tr class="tot"><td>Jumlah</td><td class="r">{fmt(sum(U))}</td><td class="r">{fmt(sum(RS))}</td><td class="r">{fmt(sum(RR))}</td><td class="r">{fmt(TOT_U)}</td><td class="r">{jt(sum(N))}</td>'
       f'<td class="r">{jt(sum(NRR))}</td><td class="r">{jt(TOT_N)}</td><td class="c"><span class="pl100">{ik("centang")}100%</span></td></tr>')
fig('g-real', f'''<div class="re">
 <div class="kr3">
  <div class="kp2 pr"><div class="ki2">{ik('uang')}</div><div><span>Pagu anggaran</span><b>Rp{des(TOT_N/1e12,3)} triliun</b><em>{fmt(TOT_U)} rumah</em></div></div>
  <div class="kp2 or"><div class="ki2">{ik('cek')}</div><div><span>Realisasi transfer ke daerah</span><b>Rp{des(TOT_N/1e12,3)} triliun</b><em>{fmt(TOT_U)} rumah, 100 persen dari pagu</em></div></div>
  <div class="kp2"><div class="ki2 x2">{ik('grafik')}</div><div><span>Sisa anggaran</span><b>Rp0</b><em>0 rumah, 0 persen dari pagu</em></div></div>
 </div>
 <div class="ktg">
  <div class="kiri3">{''.join(f'<div class="kg3"><div class="tn {c}">{ik("rumah")}</div><div class="nm"><b>{a}</b><span>Rp{h} juta per rumah</span></div><div class="nl2"><b>{fmt(u)}</b><span>rumah</span></div><div class="nl2"><b>{trp(n)}</b><span>pagu dan realisasi</span></div></div>' for a, s, c, u, n, h in KT)}</div>
  <div class="prs"><div class="wl">Porsi nilai bantuan menurut kategori</div><div class="tpk">{bar}</div><p>Kategori rusak sedang dan ringan menyerap <b>{des(100*sum(NRR)/TOT_N,1)} persen</b> nilai bantuan. Rumah rusak berat dibangun kembali sebagai hunian tetap.</p></div>
 </div>
 <table class="tb hv"><thead><tr><th rowspan="2" style="width:17%">Provinsi</th><th colspan="4">Rumah (unit)</th><th colspan="3">Nilai bantuan (Rp juta)</th><th rowspan="2" style="width:12%">Realisasi transfer</th></tr>
  <tr><th>Rusak berat</th><th>Rusak sedang</th><th>Rusak ringan</th><th>Jumlah</th><th>Rusak berat</th><th>Rusak sedang dan ringan</th><th>Jumlah</th></tr></thead><tbody>{tr}</tbody></table>
</div>''')

# ---------------------------------------------------------------- peta Aceh + tabel
GEO = json.loads((REPO / 'public/data/inarisk/kab.geojson').read_text(encoding='utf-8'))['features']
KLS = [(500e9, '#A84300', 'Rp500 miliar atau lebih'), (90e9, '#E8892F', 'Rp90–499 miliar'), (15e9, '#F6C08A', 'Rp15–89 miliar'), (1, '#FBDDBF', 'Di bawah Rp15 miliar')]
warna = lambda v: next((c for a, c, _ in KLS if v >= a), '#C3CBD4')


LBR = ImageFont.truetype(str(AKAR.parent / 'fonts/Roboto-Bold.ttf'), 15)
TIN = {'#F6C08A': '#051C2C', '#FBDDBF': '#051C2C'}


def peta_prov(kode, data, box, W, H, label):
    L0, L1, B0, B1 = box
    s = min(W / (L1 - L0), H / (B1 - B0))
    dx, dy = (W - s * (L1 - L0)) / 2, (H - s * (B1 - B0)) / 2
    X, Y = (lambda x: dx + (x - L0) * s), (lambda y: dy + (B1 - y) * s)
    sv, lab, ada = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">'], [], set()
    for f in GEO:
        pc, nm = f['properties']['pcode'], f['properties']['nama'].strip()
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        if pc[:2] != kode:
            if pc[:2] == '12':
                sv.append('<path d="' + ''.join('M' + 'L'.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in p[0]) + 'Z' for p in polys if len(p[0]) > 3) + '" fill="#E3E7EC" stroke="#fff" stroke-width="1"/>')
            continue
        ada.add(nm)
        d = ''.join('M' + 'L'.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in p[0]) + 'Z' for p in polys if len(p[0]) > 3)
        sv.append(f'<path d="{d}" fill="{warna(data.get(nm, [0]*5)[4])}" stroke="#fff" stroke-width="1.2"/>')
        if nm in label:
            r = max((p[0] for p in polys), key=lambda q: abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))))
            x, y = X((min(a for a, _ in r) + max(a for a, _ in r)) / 2), Y((min(b for _, b in r) + max(b for _, b in r)) / 2)
            # pola label paparan wilayah kita: pil putih satu baris, garis tepi dan ikon berwarna kelas, berjajar di sisi peta
            sisi, ly = label[nm]
            ket, wn = f'{nm} <tspan fill="#A84300">{des(data[nm][4]/1e9,1)}</tspan>', warna(data[nm][4])
            w = LBR.getlength(f'{nm} {des(data[nm][4]/1e9,1)}') + 46
            lx = 2 if sisi == 'ki' else W - w - 2 if sisi == 'ka' else sisi
            ax = lx + w if sisi == 'ki' else lx
            bx = ax + (7 if sisi == 'ki' else -16)
            jalur = f'M{ax:.0f},{ly}H{bx:.0f}L{x:.0f},{y:.0f}' if isinstance(sisi, str) else f'M{x:.0f},{ly+15}V{y:.0f}'
            lab.append(f'<path d="{jalur}" fill="none" stroke="#4A5866" stroke-width="1.1"/><circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#fff" stroke="#051C2C" stroke-width="1.6"/>'
                       f'<rect x="{lx:.1f}" y="{ly-15}" width="{w:.1f}" height="30" rx="15" fill="#fff" stroke="{wn}" stroke-width="1.8"/><circle cx="{lx+16:.1f}" cy="{ly}" r="10.5" fill="{wn}"/>'
                       f'<svg class="ik" x="{lx+9.5:.1f}" y="{ly-6.5}" width="13" height="13" style="width:13px;height:13px;color:{TIN.get(wn, "#fff")}"><use href="#i-rumah"/></svg>'
                       f'<text x="{lx+33:.1f}" y="{ly+5.3}" class="plb" style="font-size:15px">{ket}</text>')
    assert not set(data) - ada, set(data) - ada
    return ''.join(sv + lab) + '</svg>'


KEP5 = ('<thead><tr><th rowspan="2" style="width:{w}">Kabupaten/kota</th><th colspan="2">Rusak sedang</th><th colspan="2">Rusak ringan</th><th rowspan="2" style="width:{t}">Jumlah (Rp juta)</th></tr>'
        '<tr><th>Unit</th><th>Rp juta</th><th>Unit</th><th>Rp juta</th></tr></thead>')


dbar = lambda v, mx: f' style="background:linear-gradient(90deg,#FBDDBF {100*v/mx:.1f}%,#fff {100*v/mx:.1f}%)"' if v > 0 else ''


def tb5(d, w, t, batang=False, lb=105):
    mx = max(v[4] for v in d.values())
    o = ''
    for k, v in d.items():
        bt = f'<div class="bt3"><i style="width:{max(v[4]/mx*lb,1.5):.0f}px"></i><b>{jt(v[4])}</b></div>' if batang else f'<b>{jt(v[4])}</b>'
        o += f'<tr><td class="lk"><b>{k}</b></td><td class="r">{nol(v[0])}</td><td class="r">{jt(v[1]) if v[1] else "–"}</td><td class="r">{nol(v[2])}</td><td class="r">{jt(v[3]) if v[3] else "–"}</td><td class="r">{bt}</td></tr>'
    o += f'<tr class="tot"><td>Jumlah</td><td class="r">{fmt(jml(d,0))}</td><td class="r">{jt(jml(d,1))}</td><td class="r">{fmt(jml(d,2))}</td><td class="r">{jt(jml(d,3))}</td><td class="r">{jt(jml(d,4))}</td></tr>'
    return f'<table class="tb pd2">{KEP5.format(w=w, t=t)}<tbody>{o}</tbody></table>'


_c3 = [k for k, v in RSR[0].items() if v[4] >= 15e9]
print('label peta', {k: round(RSR[0][k][4] / 1e9, 1) for k in _c3})
LB = {'Pidie Jaya': ('ki', 18), 'Aceh Tengah': ('ki', 292), 'Bireuen': (180, 18), 'Kota Lhokseumawe': ('ka', 18), 'Aceh Utara': ('ka', 58), 'Aceh Timur': ('ka', 112), 'Kota Langsa': ('ka', 171), 'Aceh Tamiang': ('ka', 217), 'Kota Subulussalam': ('ka', 368), 'Aceh Singkil': ('ka', 404)}
assert set(LB) == set(_c3)
fig('g-aceh', f'''<div class="ac"><div class="kt"><div class="wl">Nilai bantuan rusak sedang dan ringan <span style="text-transform:none">(Rp miliar)</span></div>
  <div class="mp">{peta_prov('11', RSR[0], (94.85, 100.15, 1.95, 6.3), 548, 450, LB)}</div>
  <div class="lgt gd">{''.join(f'<span><i style="background:{c}"></i>{t}</span>' for _, c, t in KLS)}<span><i style="background:#C3CBD4"></i>Tidak menerima</span></div>
  <div class="ct">{ik('pin')}<span><b>Aceh Tamiang dan Aceh Utara</b> menerima {ANGKA['persen2']} persen dari nilai bantuan untuk {fmt(RS[0]+RR[0])} rumah di Aceh.</span></div></div>
 {tb5(RSR[0], '23%', '25%', True)}</div>''')

fig('g-ss', f'''<div class="dua">
 <div class="kt pt0"><div class="hb o">{ik('rumah')}<b>Sumatera Utara: {len(RSR[1])} kabupaten/kota</b></div>{tb5(RSR[1], '30%', '18%')}</div>
 <div class="kt pt0"><div class="hb b">{ik('rumah')}<b>Sumatera Barat: {len(RSR[2])} kabupaten/kota</b></div>{tb5(RSR[2], '30%', '18%')}
  <div class="t3p"><div class="ki2">{ik('uang')}</div><div><span>Jumlah tiga provinsi</span><b>{fmt(sum(RS)+sum(RR))} rumah</b></div><div><span>Nilai bantuan</span><b>Rp{des(sum(NRR)/1e12,3)} triliun</b></div></div></div></div>''')

# ---------------------------------------------------------------- rekap huntap
CV = [('dok', 'Usulan', sum(SR) + sum(PR), 'unit diusulkan daerah', 'b1'), ('cek', 'Sudah direviu', sum(SR), 'unit selesai direviu', 'b2'),
      ('uang', 'Dana tersalur', sum(U), 'unit, Rp70 juta per unit', 'b0'), ('palu', 'Sedang dibangun', sum(PP), 'unit dalam pelaksanaan', 'b4'), ('rumah', 'Selesai', sum(SE), 'unit selesai dibangun', 'b3')]
tr = ''.join(f'<tr><td class="lk"><b>{p}</b></td><td class="r">{fmt(SR[i]+PR[i])}</td><td class="r">{fmt(SR[i])}</td><td class="r">{fmt(PR[i])}</td><td class="r">{fmt(U[i])}</td><td class="r">{fmt(PP[i])}</td><td class="r"><b class="or">{fmt(SE[i])}</b></td></tr>' for i, p in enumerate(PV))
tr += f'<tr class="tot"><td>Jumlah</td>' + ''.join(f'<td class="r">{fmt(x)}</td>' for x in (sum(SR) + sum(PR), sum(SR), sum(PR), sum(U), sum(PP), sum(SE))) + '</tr>'
CT = [('cari', 'Target masih dapat berubah', f'Aparat pengawasan intern pemerintah belum selesai mereviu {fmt(sum(PR))} usulan.'),
      ('dok', 'Progres menunggu dokumen pendukung', 'Angka pembangunan dan unit selesai berasal dari laporan penyedia.')]
fig('g-rekap', f'''<div class="rkp">
 <div class="rantai r5">{''.join(f'<div class="cv {c}"><div class="ic">{ik(i_)}</div><div><span>{a}</span><b>{fmt(n)}</b><span>{b}</span></div></div>' for i_, a, n, b, c in CV)}</div>
 <div class="bwh"><div class="kt"><div class="hb">{ik('grafik')}<b>Rekapitulasi hunian tetap in situ dan relokasi mandiri (unit)</b></div>
   <table class="tb gd2"><thead><tr><th rowspan="2" style="width:22%">Provinsi</th><th colspan="3">Usulan</th><th rowspan="2">Dana tersalur 2026</th><th colspan="2">Pelaksanaan</th></tr><tr><th>Jumlah usulan</th><th>Sudah direviu</th><th>Proses reviu</th><th>Sedang dibangun</th><th>Selesai</th></tr></thead><tbody>{tr}</tbody></table>
   <div class="ct2">{''.join(f'<div>{ik(c)}<div><b>{a}</b><span>{b}</span></div></div>' for c, a, b in CT)}</div></div>
  <div class="ft2"><figure><img src="{{IMG:huntap-langkat.jpg}}"><figcaption>Hunian tetap di Langkat, Sumatera Utara</figcaption></figure><figure><img src="{{IMG:huntap-bireuen.jpg}}"><figcaption>Hunian tetap di Bireuen, Aceh</figcaption></figure></div></div></div>''')


# ---------------------------------------------------------------- penyaluran RB per kab/kota
def tb2(d):
    mx = 1146
    o = ''.join(f'<tr><td class="lk"><b>{k}{"*" if k in ("Aceh Tengah", "Aceh Timur") else ""}</b></td><td><div class="bt3 kr"><i style="width:{max(v[0]/mx*110,2):.0f}px"></i><b>{fmt(v[0])}</b></div></td><td class="r">{jt(v[1])}</td></tr>' for k, v in d.items())
    return f'<table class="tb pd2"><thead><tr><th style="width:42%">Kabupaten/kota</th><th style="width:36%">Unit</th><th>Rp juta</th></tr></thead><tbody>{o}<tr class="tot"><td>Jumlah</td><td>{fmt(jml(d,0))}</td><td class="r">{jt(jml(d,1))}</td></tr></tbody></table>'


fig('g-salur', f'''<div class="tig">
 <div class="kt pt0"><div class="hb">{ik('rumah')}<b>Aceh</b></div>{tb2(RB[0])}</div>
 <div class="kt pt0"><div class="hb o">{ik('rumah')}<b>Sumatera Utara</b></div>{tb2(RB[1])}
  <div class="kl"><span>Penyaluran sampai 17 Desember 2026</span><b>Rp350 miliar</b><em>untuk {fmt(sum(U))} hunian tetap di {sum(map(len, RB))} kabupaten/kota</em></div>
  <div class="hk"><div class="wl">Dasar pelaksanaan</div><div>{ik('buku')}<span>Keputusan Menteri Dalam Negeri Nomor 300.2.8-3444 Tahun 2026</span></div><div>{ik('buku')}<span>Keputusan Kepala BNPB Nomor 393 Tahun 2026</span></div></div></div>
 <div class="kt pt0"><div class="hb b">{ik('rumah')}<b>Sumatera Barat</b></div>{tb2(RB[2])}
  <div class="kl or"><span>Nilai bantuan rumah rusak berat</span><b>Rp70 juta</b><em>per rumah, naik dari Rp60 juta</em></div></div></div>''')

# ---------------------------------------------------------------- progres Aceh
mxp = max(v[4] for v in PRG[0].values())
o = ''.join(f'<tr><td class="lk"><b>{k}</b></td><td class="r">{nol(v[0])}</td><td class="r">{nol(v[1])}</td><td><div class="bt4"><i class="s" style="width:{max(v[3]/mxp*330, 3 if v[3] else 0):.0f}px"></i><i class="p" style="width:{max(v[2]/mxp*330, 3 if v[2] else 0):.0f}px"></i></div></td>'
            f'<td class="r">{nol(v[2])}</td><td class="r"><b class="or">{nol(v[3])}</b></td><td class="r"><b>{nol(v[4])}</b></td></tr>' for k, v in PRG[0].items())
o += f'<tr class="tot"><td>Jumlah</td><td class="r">{fmt(SR[0])}</td><td class="r">{fmt(PR[0])}</td><td></td><td class="r">{fmt(PP[0])}</td><td class="r">{fmt(SE[0])}</td><td class="r">{fmt(PP[0]+SE[0])}</td></tr>'
KOL = [('cek', '', fmt(SR[0]), 'unit sudah direviu', f'{fmt(PR[0])} unit dalam proses reviu'), ('palu', ' x2', fmt(PP[0]), 'unit sedang dibangun', f'{round(100*PRG[0]["Aceh Tamiang"][2]/PP[0])} persen di Aceh Tamiang')]
fig('g-pa', f'''<div class="pa"><div class="kol">
  <div class="kp2 pr"><div class="ki2">{ik('rumah')}</div><div><b>{fmt(SE[0])}</b><span>unit selesai</span><em>Aceh Tamiang {PRG[0]['Aceh Tamiang'][3]}, Bireuen {PRG[0]['Bireuen'][3]}, dan Aceh Timur {PRG[0]['Aceh Timur'][3]} unit</em></div></div>
  {''.join(f'<div class="kp2"><div class="ki2{x}">{ik(i_)}</div><div><b>{n}</b><span>{a}</span><em>{b}</em></div></div>' for i_, x, n, a, b in KOL)}
  <figure class="ff"><img src="{{IMG:huntap-aceh-timur.jpg}}"><figcaption>Pembangunan di Aceh Timur, Juni 2026</figcaption></figure></div>
 <div class="tbl"><table class="tb pd2"><thead><tr><th rowspan="2" style="width:19%">Kabupaten/kota</th><th colspan="2">Target (unit)</th><th colspan="4">Pelaksanaan (unit)</th></tr>
  <tr><th style="width:10%">Sudah direviu</th><th style="width:10%">Proses reviu</th><th><span class="kt4"><i class="s"></i>Selesai<i class="p"></i>Sedang dibangun</span></th><th style="width:10%">Sedang dibangun</th><th style="width:9%">Selesai</th><th style="width:9%">Jumlah</th></tr></thead><tbody>{o}</tbody></table></div></div>''')


def tb4(d):
    ada = {k: v for k, v in d.items() if any(v)}
    o = ''.join(f'<tr><td class="lk"><b>{k}</b></td><td class="r">{nol(v[0])}</td><td class="r">{nol(v[1])}</td><td class="r">{nol(v[2])}</td><td class="r"><b class="or">{nol(v[3])}</b></td><td class="r"{dbar(v[4], max(x[4] for x in ada.values()))}><b>{nol(v[4])}</b></td></tr>' for k, v in ada.items())
    o += '<tr class="tot"><td>Jumlah</td>' + ''.join(f'<td class="r">{fmt(jml(d,j))}</td>' for j in range(5)) + '</tr>'
    return (f'<table class="tb pd2"><thead><tr><th rowspan="2" style="width:32%">Kabupaten/kota</th><th colspan="2">Target (unit)</th><th colspan="3">Pelaksanaan (unit)</th></tr>'
            f'<tr><th>Sudah direviu</th><th>Proses reviu</th><th>Sedang dibangun</th><th>Selesai</th><th>Jumlah</th></tr></thead><tbody>{o}</tbody></table>'), [k for k in d if k not in ada]


def rangkai(x):
    return x[0] if len(x) == 1 else ', '.join(x[:-1]) + ', dan ' + x[-1]


(ta, ka_), (tb, kb_) = tb4(PRG[1]), tb4(PRG[2])
fig('g-ps', f'''<div class="dua">
 <div class="kt pt0"><div class="hb o">{ik('rumah')}<b>Sumatera Utara</b><em>{SE[1]} unit selesai</em></div>{ta}<div class="nb">{ik('dok')}<span><b>Tanpa usulan:</b> {rangkai(ka_)}.</span></div></div>
 <div class="kt pt0"><div class="hb b">{ik('rumah')}<b>Sumatera Barat</b><em>{SE[2]} unit selesai</em></div>{tb}<div class="nb">{ik('dok')}<span><b>Tanpa usulan:</b> {rangkai(kb_)}.</span></div></div></div>''')

# ---------------------------------------------------------------- 2027
def tb3(d, i):
    ada = {k: v for k, v in d.items() if v[0] or v[1]}
    o = ''
    for k, v in ada.items():
        bin_ = '*' if not v[0] else ''
        o += f'<tr><td class="lk"><b>{k}{bin_}</b></td><td class="r">{nol(v[0])}</td><td class="r">{nol(v[1])}</td><td class="r"{dbar(v[2], max(x[2] for x in ada.values()))}><b class="or">{nol(v[2]) if v[0] else f"–{v[1]}"}</b></td></tr>'
    o += f'<tr class="tot"><td>Jumlah</td><td class="r">{fmt(SR[i])}</td><td class="r">{fmt(U[i])}</td><td class="r">{fmt(R27[i])}</td></tr>'
    return f'<table class="tb pd2"><thead><tr><th style="width:42%">Kabupaten/kota</th><th style="width:21%">Sudah direviu (unit)</th><th>Disalurkan 2026 (unit)</th><th>Rencana 2027 (unit)</th></tr></thead><tbody>{o}</tbody></table>'


fig('g-2027', f'''<div class="tig t27">
 <div class="kt pt0"><div class="hb">{ik('kal')}<b>Aceh</b><em>{fmt(R27[0])} unit</em></div>{tb3(T27[0], 0)}</div>
 <div class="kt pt0"><div class="hb o">{ik('kal')}<b>Sumatera Utara</b><em>{fmt(R27[1])} unit</em></div>{tb3(T27[1], 1)}</div>
 <div class="kt pt0"><div class="hb b">{ik('kal')}<b>Sumatera Barat</b><em>{fmt(R27[2])} unit</em></div>{tb3(T27[2], 2)}
  <div class="kl"><span>Kebutuhan dana 2027</span><b>Rp{des(sum(R27)*70e6/1e12,3)} triliun</b><em>{fmt(sum(R27))} unit dengan Rp70 juta per unit</em>
   <div class="bp">{''.join(f'<span>{p}</span><u><i style="width:{100*n/max(R27):.1f}%"></i></u><b>{des(100*n/sum(R27),1)}%</b>' for p, n in zip(PV, R27))}</div></div></div></div>''')

# ---------------------------------------------------------------- kendala RS dan RR
KD = 85.72
R_, C_ = 84, 2 * 3.14159265 * 84
donat = f'<svg width="216" height="216" viewBox="0 0 216 216"><circle cx="108" cy="108" r="{R_}" fill="none" stroke="#2B4256" stroke-width="26"/><circle cx="108" cy="108" r="{R_}" fill="none" stroke="#E8731E" stroke-width="26" stroke-dasharray="{C_*KD/100:.1f} {C_:.1f}" transform="rotate(-90 108 108)"/><text x="108" y="119" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="35" fill="#fff">85,72%</text></svg>'
cip = lambda xs: '<div class="cip">' + ''.join(f'<span>{ik("dok")}{x}</span>' for x in xs) + '</div>'
fig('g-k1', f'''<div class="k1">
 <div class="nv"><span class="es">Usulan tahap I</span>{donat}<h4>Serapan rata-rata di tiga provinsi</h4><p>Pemerintah daerah melaporkan serapan ini kepada PIC BNPB. Sebagian laporan masih menunggu dokumen pendukung, yaitu laporan per&shy;kem&shy;bangan dan laporan per&shy;tang&shy;gung&shy;jawaban.</p></div>
 <div class="kn1">
  <div class="kt"><div class="hb o">{ik('dok')}<b>Kendala administrasi</b></div><div class="g12">
   <div class="kd"><b>Pertanggungjawaban tahap I</b><p>Sebagian kabupaten/kota masih menyelesaikan pertanggungjawaban tahap I. Dokumen ini menjadi syarat pengajuan tahap berikutnya.</p>{cip(['Laporan bulanan keuangan dan fisik', 'Bukti pengembalian ke kas negara, bila ada', 'SK penerima final sesuai realisasi', 'Rekening koran'])}</div>
   <div class="kd"><b>Perbaikan usulan tahap berikutnya</b><p>PIC BNPB meminta daerah memperbaiki usulan sebelum BNPB memprosesnya.</p>{cip(['SK transisi yang sudah tidak berlaku', 'Perbedaan NIK dan KK antara SK dan berkas data', 'Kajian kelayakan lahan relokasi mandiri belum tersedia'])}</div></div></div>
  <div class="kt"><div class="hb b">{ik('palu')}<b>Kendala lapangan</b></div><div class="g12 lp">
   <div class="kd h"><div class="ki2">{ik('paket')}</div><div><b>Material langka</b><p>Kelangkaan material di daerah menghambat perbaikan rumah.</p></div></div>
   <div class="kd h"><div class="ki2">{ik('tim')}</div><div><b>Tenaga tukang terbatas</b><p>Kekurangan tukang memperlambat perbaikan rumah.</p></div></div></div></div>
  <div class="ct">{ik('panah')}<span><b>Usulan tahap berikutnya terus masuk.</b> BNPB memproses usulan kabupaten/kota berdasarkan catatan perbaikan dari PIC.</span></div>
 </div></div>''')

# ---------------------------------------------------------------- kendala huntap
GW = [('25 September 2026', 'Presiden menyetujui kenaikan bantuan', 'Nilai bantuan naik dari Rp60 juta menjadi Rp70 juta per rumah.', 'Surat Mensesneg Nomor<br>B&#8209;160/M/S/SA.01/09/2026'),
      ('22 Oktober 2026', 'Kementerian Keuangan menyetujui anggaran', 'BNPB mengajukan Anggaran Belanja Tambahan untuk membiayai hunian tetap.', 'Anggaran Belanja Tambahan<br>untuk 5.000 rumah'),
      ('13 November 2026', 'Mendagri menetapkan pedoman teknis baru', 'Keputusan ini merevisi Nomor 300.2.8-168 dan menyesuaikan beberapa mekanisme.', 'Kepmendagri Nomor<br>300.2.8&#8209;3444 Tahun 2026'),
      ('Sampai 17 Desember 2026', 'BNPB menyalurkan Rp350 miliar ke daerah', 'Dana ini membiayai 5.000 rumah di tiga provinsi.', 'Dasar: Kepka BNPB<br>Nomor 393 Tahun 2026')]
K2 = [('grafik', 'Harga material naik', 'Harga semen dan besi naik, sementara material utama sulit diperoleh.'),
      ('uang', 'Pembayaran upah belum lancar', 'Anggaran tambahan disetujui pada 22 Oktober 2026, sehingga pembayaran upah kerja penyedia belum berjalan normal.')]
T2 = [('uang', 'Daerah membayar penyedia', 'Pembayaran memakai dana yang sudah tersalur dan mengikuti pedoman teknis.'),
      ('tim', 'PIC mengawasi tiap provinsi', 'BNPB menunjuk PIC di setiap provinsi agar percepatan pembangunan terukur.'),
      ('perisai', 'Tim pusat dan daerah bekerja bersama', 'Kedua tim menjaga pengawasan teknis dan akuntabilitas penyaluran bantuan.')]
T2 = T2[:2]
fig('g-k2', f'''<div class="k2"><div class="wl">Perjalanan kebijakan dan anggaran hunian tetap 2026</div>
 <div class="tl">{''.join(f'<div class="tp{" a" if n == 3 else ""}"><div class="bl"><u></u></div><i>{a}</i><b>{b}</b><p>{c}</p><span>{ik("buku" if n != 1 else "uang")}<em>{d}</em></span></div>' for n, (a, b, c, d) in enumerate(GW))}</div>
 <div class="bwk"><div class="kt"><div class="hb o">{ik('sinyal')}<b>Kendala pelaksanaan</b></div><div class="pp5">{''.join(f'<div class="p">{ik(c)}<div><b>{a}</b><span>{b}</span></div></div>' for c, a, b in K2)}</div></div>
  <div class="pnh">{ik('panah')}</div>
  <div class="kt"><div class="hb b">{ik('cek')}<b>Tindak lanjut</b></div><div class="pp5 bi">{''.join(f'<div class="p">{ik(c)}<div><b>{a}</b><span>{b}</span></div></div>' for c, a, b in T2)}</div></div></div></div>''')

# ---------------------------------------------------------------- pesan
fig('g-pesan', f'''<div class="pd"><img class="bg" src="{{IMG:huntap-aceh-timur.jpg}}"><div class="gr"></div><div class="isi">
  <span class="pil">FOKUS BERIKUTNYA</span><div class="ln">
   <div><i>1</i><span><b>Dana 2026 sudah berada di daerah</b> untuk {fmt(TOT_U)} rumah.</span></div>
   <div><i>2</i><span><b>{fmt(sum(PP))} hunian tetap sedang dibangun</b> dan perlu segera selesai.</span></div>
   <div><i>3</i><span><b>Kelengkapan dokumen daerah</b> membuka penyaluran tahap berikutnya.</span></div></div>
  <p class="q">Dana sudah tersalur, <em>rumah warga harus segera berdiri.</em></p>
  <div class="ak">{ik('tim')}<span><b>BNPB mengawal pembangunan di setiap provinsi</b> bersama pemerintah daerah dan penyedia.</span></div></div>
 <span class="kr">Foto: Kedeputian Bidang RR BNPB, pembangunan hunian tetap di Aceh Timur, Juni 2026</span></div>''', 1600, 900)

html = (DI / 'gambar.html').read_text(encoding='utf-8')
kepala, sisa_ = html.split('</style>', 1)
kepala = kepala.split('/*KT-CSS*/')[0]
simbol = sisa_.split('</symbol></svg>\n', 1)[0] + '</symbol>'
CSS = ''.join((DI / f).read_text(encoding='utf-8') for f in ('linsek.css', 'kt.css', 'huntap.css'))
(DI / 'gambar.html').write_text(kepala + '/*KT-CSS*/' + CSS + '</style>' + simbol + '</svg>\n' + '\n'.join(F.values()) + '\n</body></html>', encoding='utf-8')
pakai = set(re.findall(r'href="#i-([a-z0-9-]+)"', '\n'.join(F.values())))
ada = set(re.findall(r'id="i-([a-z0-9-]+)"', html + (DI / '_ikon.html').read_text(encoding='utf-8')))
print(ANGKA, 'ikon hilang', pakai - ada)
