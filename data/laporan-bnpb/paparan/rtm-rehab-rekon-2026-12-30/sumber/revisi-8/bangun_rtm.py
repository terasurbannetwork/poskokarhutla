"""Diagram paparan RTM rehabilitasi dan rekonstruksi 30 Desember 2026. Isi = bahan Deputi Bidang RR yang sudah dikoreksi (Revisi 1); desain BNPB."""
import json
import re
from pathlib import Path
DI = Path(__file__).resolve().parent
REPO = Path('D:/Project/Work/BNPB/poskokarhutla')
F = {}
ik = lambda n: f'<svg class="ik"><use href="#i-{n}"/></svg>'
rb = lambda v: f'{v:,}'.replace(',', '.')
km = lambda v, d=2: f'{v:,.{d}f}'.replace(',', '_').replace('.', ',').replace('_', '.')
NV, OR, BI = '#051C2C', '#D9600B', '#1D5FAE'


def fig(i, isi):
    F[i] = f'<div class="fig" id="{i}">{isi}</div>'


# ---------- peta ----------
GEO = {}
for kd in (11, 12, 13, 14, 15, 17, 53):
    GEO[kd] = [(f['properties']['kab'], [q[0] for q in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']])])
               for f in json.loads((REPO / f'public/geo/kabupaten/{kd}.json').read_text(encoding='utf-8'))['features']]


def luas(r):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) / 2)


def pusat(r):
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) * 3
    return [sum((a[i] + b[i]) * (a[0] * b[1] - b[0] * a[1]) for a, b in zip(r, r[1:])) / s for i in (0, 1)]


def peta(W, H, x0, y0, k, kode, warna, garis='#fff', tebal=.8, label=(), dasar=''):
    """x0,y0 = bujur kiri, lintang atas; k = px per derajat."""
    X, Y = (lambda lo: (lo - x0) * k), (lambda la: (y0 - la) * k)
    o = [dasar]
    pos = {}
    for kd in kode:
        for nm, rr in GEO[kd]:
            w = warna(kd, nm)
            d = ''
            for r in rr:
                if luas(r) * k * k < 2:
                    continue
                t, p0 = [], None
                for q in r:
                    q = (X(q[0]), Y(q[1]))
                    if p0 is None or abs(q[0] - p0[0]) + abs(q[1] - p0[1]) > .9:
                        t.append(q)
                        p0 = q
                if len(t) > 2 and max(a[0] for a in t) > -20 and min(a[0] for a in t) < W + 20:
                    d += 'M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in t) + 'Z'
            if d:
                o.append(f'<path d="{d}" fill="{w}" stroke="{garis}" stroke-width="{tebal}" stroke-linejoin="round"/>')
            c = pusat(max(rr, key=luas))
            pos[nm] = (X(c[0]), Y(c[1]))
    o += [f(pos, X, Y) for f in label]
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(o)}</svg>'


def pil(x, y, t, w, isi=None, uk=17, lebar=None):
    n = lebar or len(t) * uk * .56 + 26
    return (f'<rect x="{x - n / 2:.0f}" y="{y - uk * .85:.0f}" width="{n:.0f}" height="{uk * 1.7:.0f}" rx="{uk * .85:.0f}" fill="{isi or "#fff"}" stroke="{w}" stroke-width="2"/>'
            f'<text x="{x:.0f}" y="{y + uk * .35:.0f}" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="{uk}" fill="{"#fff" if isi else NV}">{t}</text>')


PRV = {11: NV, 12: OR, 13: BI}
W3 = lambda kd, nm: PRV.get(kd, '#D3DAE2')
SUM = (11, 12, 13, 14, 15, 17)

# ---------- 3 kebutuhan ----------
KB = [('Aceh', 153.25, '74,7%', 'c1', NV), ('Sumatera Utara', 30.56, '14,9%', 'c3', OR), ('Sumatera Barat', 21.45, '10,4%', 'c2', BI)]
tot = sum(k[1] for k in KB)
assert all(abs(k[1] / tot * 100 - float(k[2][:-1].replace(',', '.'))) < .051 for k in KB)   # 10,45 ditulis 10,4 supaya jumlahnya 100, sama dengan bahan
fig('g-butuh', f'''<div class="s3"><div class="dokm"><img src="{{IMG:renduk-v2.png}}"></div>
 <div class="kt b3">{''.join(f'<div class="br"><div class="bh"><b>{n}</b><span>{p} dari total kebutuhan tiga provinsi</span></div><div class="bt"><i style="width:{v / 153.25 * 70:.1f}%;background:{w}"></i><b>Rp{km(v)} triliun</b></div></div>' for n, v, p, c, w in KB)}
  <div class="pagu">{ik('perisai')}<p><b>Pagu maksimal indikatif.</b> Angka ini bersumber dari Pengkajian Kebutuhan Pascabencana (Jitupasna) provinsi dan merupakan pagu maksimal. Setiap usulan program turunan mutlak memerlukan pendalaman teknis (DED/KAK) dan verifikasi kegiatan sebelum dieksekusi.</p></div></div>
 <div class="pt">{peta(400, 442, 94.7, 6.1, 50, SUM, W3, label=[lambda p, X, Y: pil(X(97.2), Y(4.35), 'Aceh', NV), lambda p, X, Y: pil(X(99.15), Y(2.3), 'Sumatera Utara', OR), lambda p, X, Y: pil(X(100.4), Y(-.75), 'Sumatera Barat', BI)])}</div>
 <div class="strip"><div class="jl">Cakupan Rencana Induk PRRP Sumatera 2026–2028</div>
  <div class="sel o"><i>{ik('grafik')}</i><p><span>Kebutuhan RR (Jitupasna)</span><b>&gt; Rp205 triliun</b><em>kerusakan dan kerugian &gt; Rp195 triliun</em></p></div>
  <div class="sel"><i>{ik('uang')}</i><p><span>Nilai Rencana Induk</span><b>Rp100,16 triliun</b><em>11.520 kegiatan strategis</em></p></div>
  <div class="sel"><i>{ik('gedung')}</i><p><span>K/L pelaksana</span><b>33 K/L</b><em>23 K/L utama, 10 K/L pendukung</em></p></div>
  <div class="sel"><i>{ik('pin')}</i><p><span>Wilayah terdampak</span><b>53 kab/kota</b><em>Aceh 18, Sumut 19, Sumbar 16</em></p></div></div></div>''')
assert 18 + 19 + 16 == 53 and 23 + 10 == 33

# ---------- 4 gambaran umum ----------
fig('g-umum', f'''<div class="s4"><div class="pt pd"><div class="jp">{ik('pin')}<b>Ruang lingkup geografis</b></div>
 {peta(500, 548, 94.6, 6.2, 60, SUM, W3, label=[lambda p, X, Y: pil(X(97.2), Y(4.35), 'Provinsi Aceh', NV, uk=19), lambda p, X, Y: pil(X(99.2), Y(2.3), 'Provinsi Sumatera Utara', OR, uk=19), lambda p, X, Y: pil(X(100.5), Y(-.75), 'Provinsi Sumatera Barat', BI, uk=19)])}</div>
 <div class="k4"><div class="jdh">Penanganan rehabilitasi dan rekonstruksi pascabencana Sumatera</div>
  <div class="q nv"><i>{ik('rumah')}</i><p><span>Total penyaluran bantuan stimulan rumah</span><b>126.638 <small>unit rumah</small></b><em>Tersalur 100% (Rp2.850.845.000.000)</em></p></div>
  <div class="q or"><i>{ik('uang')}</i><p><span>Hibah RR pascabencana</span><b>22 <small>daerah</small></b><em>Proses usulan</em></p></div>
  <div class="q"><i>{ik('cari')}</i><p><span>Evaluasi Rencana Rehabilitasi dan Rekonstruksi Pascabencana (R3P) kabupaten/kota di tiga provinsi</span><b>3 <small>kab/kota</small></b><em>Di Sumatera Barat</em></p></div></div>
 <div class="ft"><figure><img src="{{IMG:huntap-aceh-timur.jpg}}"><figcaption>Aceh Timur, Aceh</figcaption></figure><figure><img src="{{IMG:huntap-agam.jpg}}"><figcaption>Agam, Sumatera Barat</figcaption></figure></div></div>''')

# ---------- 5 anggaran ----------
IDX = (70, 30, 15)
A26, A27 = (5000, 45085, 76553), (32987, 17309, 125212)
R26, R27 = [a * b for a, b in zip(A26, IDX)], [a * b for a, b in zip(A27, IDX)]
assert sum(A26) == 126638 and sum(R26) == 2850845 and sum(A27) == 175508 and sum(R27) == 4706540
NM = [('Rusak berat', 'c1', NV), ('Rusak sedang', 'c2', BI), ('Rusak ringan', 'c3', OR)]
T26, T27 = ('Rp350 miliar', 'Rp1,353 triliun', 'Rp1,148 triliun'), ('Rp2,309 triliun', 'Rp519,27 miliar', 'Rp1,878 triliun')
cin = lambda w: f'<svg width="104" height="104" viewBox="0 0 104 104"><circle cx="52" cy="52" r="43" fill="none" stroke="{w}" stroke-width="13"/><text x="52" y="59" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="21" fill="{NV}">100%</text></svg>'
fig('g-anggaran', f'''<div class="s5 satu"><div class="hr f5"><img src="{{IMG:huntap-bireuen.jpg}}"><div class="gl"></div><div class="hi">
  <div class="th">Anggaran 2026</div>
  <div class="k5"><i>{ik("uang")}</i><p><span>Total anggaran</span><b>Rp2,85 triliun</b><em>126.638 unit (Rp2.850.845.000.000)</em></p></div>
  <div class="k5 ok"><i>{ik("centang")}</i><p><span>Total realisasi penyaluran</span><b>Rp2,85 triliun</b><em>126.638 unit, 100% tersalur ke daerah</em></p></div>
  <div class="k5"><i>{ik("grafik")}</i><p><span>Sisa anggaran</span><b>Rp0</b><em>0 unit, 0,0%</em></p></div></div></div>
 <div class="g26">{''.join(f'<div class="kb"><div>{cin(w)}</div><div class="nm"><i class="{c}">{ik("rumah")}</i><b>{n}</b></div><div class="g4"><div><span>Anggaran</span><b>{t}</b><em>{rb(u)} unit</em></div><div class="r4"><span>Realisasi</span><b>{t}</b><em>{rb(u)} unit</em></div><div><span>Sisa</span><b>Rp0</b><em>0 unit</em></div></div></div>' for (n, c, w), u, t in zip(NM, A26, T26))}
  <div class="srp">{ik('centang')}<span>Penyaluran ke daerah tahun anggaran 2026</span><b>100%</b></div></div></div>''')

JB26 = 5000
assert 37987 - JB26 == A27[0] and A27[0] * 70 == R27[0]
fig('g-anggaran27', f'''<div class="s5 satu"><div class="hr f5"><img src="{{IMG:huntap-aceh-timur.jpg}}"><div class="gl"></div><div class="hi">
  <div class="th">Tahun anggaran 2027</div>
  <div class="k5 ok"><i>{ik("uang")}</i><p><span>Total kebutuhan anggaran</span><b>Rp4,707 triliun</b><em>Rp4.706.540.000.000</em></p></div>
  <div class="k5"><i>{ik("rumah")}</i><p><span>Jumlah rumah</span><b>175.508</b><em>unit di tiga provinsi</em></p></div></div></div>
 <div class="g26">{''.join(f'<div class="kb k27"><div class="nm"><i class="{c}">{ik("rumah")}</i><b>{n}</b></div><div class="g4 g27"><div><span>Kebutuhan</span><b>{rb(u)}</b><em>unit</em></div><s>×</s><div><span>Bantuan per unit</span><b>Rp{x} juta</b><em>indeks bantuan</em></div><s>=</s><div class="r4"><span>Kebutuhan anggaran</span><b>{t_}</b><em>{km(r / sum(R27) * 100, 1)}% dari total</em></div></div></div>' for (n, c, w), u, t_, r, x in zip(NM, A27, T27, R27, IDX))}
  <div class="tpk p27">{''.join(f'<div style="flex:{r};background:{w}"><b>{n.split()[1].capitalize()}</b><span>{km(r / sum(R27) * 100, 1)}%</span></div>' for (n, c, w), r in zip(NM, R27))}</div>
  <div class="srp nv27">{ik('rumah')}<span>Rusak berat: 37.987 usulan huntap dikurangi 5.000 unit yang disalurkan pada 2026</span><b>32.987 unit</b></div></div></div>''')

# ---------- 6 penyaluran rusak berat ----------
D6 = {'Aceh': [('Aceh Tamiang', 1146), ('Bireuen', 650), ('Aceh Timur', 420), ('Pidie Jaya', 316), ('Aceh Utara', 300), ('Aceh Tenggara', 200), ('Nagan Raya', 150), ('Bener Meriah', 100), ('Gayo Lues', 81), ('Aceh Tengah', 80), ('Kota Lhokseumawe', 74), ('Kota Langsa', 49), ('Aceh Barat', 48), ('Aceh Singkil', 41), ('Pidie', 24), ('Aceh Selatan', 13), ('Kota Subulussalam', 8)],
      'Sumatera Utara': [('Langkat', 213), ('Tapanuli Selatan', 158), ('Tapanuli Utara', 86), ('Tapanuli Tengah', 81), ('Humbang Hasundutan', 40), ('Kota Binjai', 22)],
      'Sumatera Barat': [('Agam', 346), ('Tanah Datar', 88), ('Solok', 80), ('Padang Pariaman', 66), ('Lima Puluh Kota', 47), ('Pasaman Barat', 28), ('Kota Padang', 27), ('Kota Padang Panjang', 7), ('Kota Pariaman', 7), ('Pasaman', 4)]}
assert [sum(u for _, u in v) for v in D6.values()] == [3700, 600, 700]
U6 = {n: u for v in D6.values() for n, u in v}
RAMP = ['#FBDCC2', '#F5B27F', '#EA8640', '#C25200', '#7A3403']
BTS = (25, 80, 200, 400)
wr = lambda u: RAMP[sum(u > b for b in BTS)]


def t6(p, h, w):
    v = D6[p]
    mx = v[0][1]
    return (f'<div class="kt pt0"><div class="hb {h}">{ik("rumah")}<b>{p}</b><em>{rb(sum(u for _, u in v))} unit, Rp{sum(u for _, u in v) * 70 // 1000} miliar</em></div><table class="tb"><thead><tr><th>Kabupaten/kota</th><th>Unit</th><th>Nilai (Rp miliar)</th></tr></thead><tbody>'
            + ''.join(f'<tr><td class="lk">{n}</td><td><div class="bl"><u><i style="width:{max(u / mx * 100, 2):.0f}%;background:{w}"></i></u><b>{rb(u)}</b></div></td><td class="r">{km(u * .07)}</td></tr>' for n, u in v) + '</tbody></table>')


fig('g-salur', f'''<div class="s6"><div class="kl6"><div class="dn nv"><p><span>Total penyaluran</span><b>Rp350 miliar</b></p><p><span>Total target</span><b>5.000 unit</b></p></div>
  <div class="pt pd"><div class="jp">{ik('pin')}<b>Unit per kabupaten/kota</b></div>{peta(330, 318, 94.8, 5.9, 40.5, SUM, lambda k, n: wr(U6[n]) if k in PRV and n in U6 else '#C6CED7' if k in PRV else '#E3E8EE', tebal=.6)}
   <div class="lg">{''.join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in zip(RAMP, ('1–25', '26–80', '81–200', '201–400', '> 400')))}</div></div>
  <div class="dn2"><p class="hj"><span>Rumah selesai</span><b>1.168</b><em>unit</em></p><p class="og"><span>Proses pembangunan</span><b>3.052</b><em>unit</em></p></div></div>
 {t6('Aceh', '', NV)}</div><div class="kol2">{t6('Sumatera Utara', 'o', OR)}</div>{t6('Sumatera Barat', 'b', BI)}</div></div></div></div>''')
assert all(n in {a for k in PRV for a, _ in GEO[k]} for n in U6)

# ---------- 7 progres ----------
P7 = [('Aceh', 33599, 27951, 5648, 2968, 1044), ('Sumatera Utara', 2137, 2137, 0, 3, 54), ('Sumatera Barat', 2251, 2229, 22, 81, 70)]
J7 = [sum(r[i] for r in P7) for i in range(1, 6)]
assert J7 == [37987, 32317, 5670, 3052, 1168] and all(r[1] == r[2] + r[3] for r in P7)
fig('g-progres', f'''<div class="s7"><div class="rt">{''.join(f'<div class="cv" style="background:{w}"><i>{ik(i)}</i><p><span>{a}</span><b>{rb(v)}</b><em>unit</em></p></div>' for a, v, i, w in (('Jumlah usulan', J7[0], 'dok', NV), ('Usulan sudah reviu', J7[1], 'centang', BI), ('Usulan proses reviu', J7[2], 'cari', BI), ('Proses pelaksanaan', J7[3], 'palu', '#8A3E06'), ('Selesai', J7[4], 'rumah', '#2E7D5B')))}</div>
 <div class="kt pt0"><div class="lgx"><span><i style="background:#8DB9E4"></i>Usulan sudah reviu</span><span><i style="background:{OR}"></i>Usulan proses reviu</span></div>
 <table class="tb bs"><thead><tr><th rowspan="2">No</th><th rowspan="2">Provinsi</th><th colspan="3">Target huntap</th><th rowspan="2">Proses pelaksanaan (unit)</th><th rowspan="2">Selesai (unit)</th></tr><tr><th>Jumlah usulan (unit)</th><th>Usulan sudah reviu (unit)</th><th>Usulan proses reviu (unit)</th></tr></thead><tbody>
 {''.join(f'<tr><td class="c">{i}</td><td class="lk">{r[0]}</td><td style="width:430px"><div class="bl"><u><i style="width:{r[2] / 33599 * 100:.1f}%;background:#8DB9E4"></i><i style="width:{r[3] / 33599 * 100:.1f}%;background:{OR}"></i></u><b>{rb(r[1])}</b></div></td>' + ''.join(f'<td class="r">{rb(x)}</td>' for x in r[2:6]) + '</tr>' for i, r in enumerate(P7, 1))}
 <tr class="tot"><td></td><td class="lk">Total</td>{''.join(f'<td class="r">{rb(x)}</td>' for x in J7)}</tr></tbody></table></div>
 <div class="nt3"><div><i class="c1">{ik('centang')}</i><p>Dari total 37.987 usulan huntap, 32.317 usulan telah melalui proses reviu, sedangkan 5.670 usulan masih dalam proses reviu atau telaah tim administrasi/APIP.</p></div>
 <div><i class="c2">{ik('cari')}</i><p>Target pembangunan huntap masih dinamis dan dapat berubah seiring penyelesaian proses reviu terhadap 5.670 usulan.</p></div>
 <div><i class="c3">{ik('uang')}</i><p>BNPB sudah menyalurkan Rp350 miliar pada 2026 untuk 5.000 unit, sehingga kebutuhan tahun 2027 sebesar <b>Rp2,309 triliun untuk 32.987 unit</b>.</p></div></div></div>''')

# ---------- 8 tantangan ----------
K8 = [('dok', 'Masih terdapat pemerintah kabupaten/kota yang <b>belum menyelesaikan pertanggungjawaban</b> usulan tahap\u00a01.'), ('buku', 'Masih terdapat <b>catatan perbaikan untuk usulan tahap selanjutnya</b>, seperti SK transisi yang sudah tidak berlaku.'),
      ('paket', 'Terdapat kendala <b>kelangkaan material</b> di daerah yang menghambat progres pelaksanaan.'), ('tim', '<b>Keterbatasan tenaga tukang</b> berpengaruh terhadap pelaksanaan perbaikan rumah.')]
H8 = [('surat', '25 September 2026', 'Presiden menyetujui perubahan besaran nominal bantuan huntap <b>dari Rp60 juta menjadi Rp70 juta</b> melalui surat Mensesneg Nomor B-160/M/S/SA.01/09/2026.'),
      ('uang', '22 Oktober 2026', 'Anggaran Belanja Tambahan (ABT) yang diajukan oleh BNPB ke Kementerian Keuangan <b>baru disetujui untuk 5.000 unit rumah</b>.'),
      ('buku', '13 November 2026', 'Perubahan besaran huntap ditindaklanjuti dengan merevisi Keputusan Menteri Dalam Negeri Nomor 300.2.8-168 menjadi <b>Kepmendagri Nomor 300.2.8-3444 Tahun 2026</b>.'),
      ('centang', 'Tersalur', 'Anggaran sudah tersalur ke daerah di tiga provinsi untuk <b>5.000 unit (Rp350.000.000.000)</b>.'),
      ('orang', 'Pengawasan', 'BNPB <b>menunjuk PIC di tiap provinsi</b> untuk memantau dan mengawasi pembangunan huntap agar percepatannya terukur.')]
c = 2 * 3.14159265 * 62
fig('g-tantangan', f'''<div class="s8"><div class="kt"><div class="hb o">{ik('sirena')}<b>Bantuan stimulan rumah rusak ringan dan sedang</b></div>
  <div class="dnt"><svg width="160" height="160" viewBox="0 0 160 160"><circle cx="80" cy="80" r="62" fill="none" stroke="#2B4256" stroke-width="20"/><circle cx="80" cy="80" r="62" fill="none" stroke="#E8731E" stroke-width="20" stroke-dasharray="{c * .8572:.1f} {c:.1f}" transform="rotate(-90 80 80)"/><text x="80" y="89" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="28" fill="#fff">85,72%</text></svg><p>Rata-rata realisasi serapan untuk usulan tahap 1 di tiga provinsi <b>masih sebesar 85,72%</b>.</p></div>
  <div class="g22">{''.join(f'<div><i>{ik(i)}</i><p>{t}</p></div>' for i, t in K8)}</div></div>
 <div class="kt"><div class="hb">{ik('rumah')}<b>Huntap serta tindak lanjut pelaksanaan</b></div><div class="tl8">{''.join(f'<div><i>{ik(i)}</i><p><span>{w}</span>{t}</p></div>' for i, w, t in H8)}</div></div></div>''')

# ---------- 9 sinergi CSR ----------
S = 'ST'
T9 = {'Aceh': [('Aceh Utara', 240, 500, [(100, 'Tahap 1', S, '30 Juni 2026'), (80, 'Tahap 2 Fase A', S, '31 Oktober 2026'), (50, 'Tahap 3', 'Pematangan lahan', '31 Maret 2027'), (60, 'Tahap 2 Fase B', S, '31 Oktober 2026'), (48, 'Tahap 2 Fase B', '72%', '31 Desember 2026'), (72, 'Tahap 3', 'Pematangan lahan', '31 Maret 2027'), (90, 'Tahap 3', '2%', '28 Februari 2027')]),
               ('Aceh Tamiang', 500, 500, [(108, 'Tahap 1 Fase A', S, '30 Juni 2026'), (75, 'Tahap 1 Fase B', S, '31 Agustus 2026'), (317, 'Tahap 2', S, '22 November 2026')])],
      'Sumatera Utara': [('Tapanuli Selatan', 345, 441, [(120, 'Tahap 1 Fase A', S, '27 Maret 2026'), (107, 'Tahap 1 Fase B', S, '26 April 2026'), (118, 'Tahap 2 Fase A', S, '24 Oktober 2026'), (96, 'Tahap 2 Fase B', '28%', '31 Desember 2026')]),
                         ('Tapanuli Utara', 103, 103, [(68, 'Tahap 1 Fase A', S, '22 Mei 2026'), (35, 'Tahap 1 Fase B', S, '30 Juni 2026')]),
                         ('Sibolga', 200, 200, [(114, 'Tahap 1 Fase A', S, '30 Mei 2026'), (86, 'Tahap 1 Fase B', S, '29 November 2026')]),
                         ('Tapanuli Tengah', 118, 118, [(118, 'Tahap 1', S, '30 Juni 2026')]),
                         ('Padang Sidempuan', 0, 241, [(38, 'Tahap 1 Fase A', '56%', '31 Desember 2026'), (203, 'Tahap 1 Fase B', 'Pembersihan lahan dan persiapan konstruksi', 'Februari 2027')])],
      'Sumatera Barat': [('Padang', 81, 340, [(39, 'Tahap 1 Fase 1A-I', S, '8 September 2026'), (42, 'Tahap 1 Fase 1A-II', '100%', '13 Desember 2026'), (57, 'Tahap 1 Fase 1B', '38%', '31 Desember 2026'), (202, 'Tahap 2', 'Pematangan lahan', 'Bertahap s.d. 31\u00a0Maret\u00a02027')]),
                         ('Agam', 0, 160, [(160, 'Tahap 1', 'Proses pengadaan lahan', 'Bertahap s.d. 31\u00a0Maret\u00a02027')])]}
ok = lambda r: r[2] in (S, '100%')
sel = 0
for v in T9.values():
    for l, s, t, rr in v:
        assert sum(r[0] for r in rr) == t and sum(r[0] for r in rr if ok(r)) == s, l
        sel += s
des = sum(r[0] for v in T9.values() for l in v for r in l[3] if not ok(r) and r[3] == '31 Desember 2026')
assert (sel, des) == (1587, 239) and sum(l[2] for v in T9.values() for l in v) == 2603


def pg(x):
    if x == S:
        return f'<div class="pg h"><u><i style="width:100%"></i></u><b>100%</b><em>{ik("kunci")}</em></div>'
    if x.endswith('%'):
        return f'<div class="pg{" h" if x == "100%" else ""}"><u><i style="width:{x}"></i></u><b>{x}</b><em></em></div>'
    return f'<span class="lh">{x}</span>'


KEP9 = lambda *l: '<colgroup>' + ''.join(f'<col style="width:{x}px">' for x in l) + '<col></colgroup><thead><tr><th>Lokasi (selesai/total)</th><th>Unit</th><th>Tahap</th><th>Progres rata-rata</th><th>Target selesai konstruksi</th></tr></thead>'


def t9(p, w):
    """Baris provinsi berwarna, lalu satu tbody per lokasi; fase diurutkan menurut tahap."""
    v = T9[p]
    o = f'<tbody class="pr9"><tr><td colspan="5" style="background:{w}!important"><div>{ik("rumah")}<b>{p}</b><em>selesai {rb(sum(l[1] for l in v))} dari {rb(sum(l[2] for l in v))} unit</em></div></td></tr></tbody>'
    for l, s, t, rr in v:
        rr = sorted(rr, key=lambda r: r[1])
        o += '<tbody class="lo9">' + ''.join('<tr>' + (f'<td class="lk vt" rowspan="{len(rr)}"><div><b>{l}</b><span>{s}/{t}</span></div></td>' if i == 0 else '') + f'<td class="r">{r[0]}</td><td>{r[1]}</td><td>{pg(r[2])}</td><td class="{"th7" if r[3].endswith("2027") else ""}">{r[3]}</td></tr>' for i, r in enumerate(rr)) + '</tbody>'
    return o


W9 = ('#2E7D5B', OR, '#D9A39B')
K9 = {}
for p_, v_ in T9.items():
    x_ = [sum(r[0] for l in v_ for r in l[3] if ok(r)), sum(r[0] for l in v_ for r in l[3] if not ok(r) and r[3] == '31 Desember 2026')]
    K9[p_] = x_ + [sum(l[2] for l in v_) - sum(x_)]
assert [sum(c) for c in zip(*K9.values())] == [1587, 239, 777]
k9 = '<table class="tb t9 km9"><colgroup><col style="width:132px"><col><col style="width:88px"><col style="width:158px"><col style="width:112px"></colgroup><thead><tr><th>Provinsi</th><th>Komposisi unit</th>' + ''.join(f'<th><i style="background:{w}"></i>{n}</th>' for w, n in zip(W9, ('Selesai', 'Target 31 Des 2026', 'Target 2027'))) + '</tr></thead><tbody>' + ''.join(
    f'<tr><td class="lk">{p}</td><td><div class="sb9">' + ''.join(f'<i style="width:{x / sum(v) * 100:.2f}%;background:{w}"></i>' for x, w in zip(v, W9)) + '</div></td>' + ''.join(f'<td class="c"><b>{rb(x)}</b></td>' for x in v) + '</tr>' for p, v in K9.items()) + '</tbody></table>'

fig('g-csr', f'''<div class="s9"><div class="kr9"><div class="tn9"><span>Total unit huntap skema CSR</span><b>2.603</b><em>unit</em></div>
  <div class="th9 a"><b>1.587<small>unit</small></b><p><span>s.d. 20 Desember 2026</span>Selesai: Aceh 740, Sumatera Utara 766, Sumatera Barat 81</p></div>
  <div class="th9 b"><b>239<small>unit</small></b><p><span>s.d. 31 Desember 2026</span>Saat ini masih dalam proses pembangunan</p></div>
  <div class="th9 c"><b>777<small>unit</small></b><p><span>s.d. 31 Maret 2027</span>Pengadaan dan penyiapan lahan serta konstruksi awal</p></div></div>
 <div class="kt pt0"><table class="tb t9">{KEP9(176, 40, 134, 176)}{t9('Aceh', '#16324A')}{t9('Sumatera Barat', BI)}</table><div class="lg9"><span>{ik('kunci')}Sudah serah terima</span><span><i style="background:#2E7D5B"></i>Selesai</span><span><i style="background:{OR}"></i>Dalam pembangunan</span><span class="lh">Penyiapan lahan</span></div></div>
 <div class="kt pt0"><table class="tb t9">{KEP9(194, 40, 118, 192)}{t9('Sumatera Utara', OR)}</table>{k9}</div></div>''')

# ---------- 10 hibah ----------
TH = [('Masuk e-Konsul', NV), ('Telaah e-Konsul', '#1D5FAE'), ('e-Prop', '#8A3E06'), ('Verifikasi<br>lapangan', OR)]
H10 = {'Aceh': (['Kab. Aceh Utara', 'Kab. Aceh Singkil', 'Kab. Bener Meriah', 'Kab. Gayo Lues'], ['Kab. Aceh Tenggara', 'Kab. Aceh Timur', 'Kab. Aceh Tengah'], ['Kota Lhokseumawe', 'Kab. Aceh Tamiang'], []),
       'Sumatera Utara': (['Kab. Pakpak Bharat', 'Kota Padang Sidempuan'], ['Kab. Tapanuli Utara'], [], ['Kota Tebing Tinggi']),
       'Sumatera Barat': (['Kota Pariaman', 'Kab. Solok', 'Kab. Agam', 'Kota Padang Panjang'], ['Kota Padang', 'Prov. Sumatera Barat'], ['Kab. Padang Pariaman', 'Kab. Pasaman'], ['Kab. Lima Puluh Kota'])}
JK, JB = [sum(len(v[i]) for v in H10.values()) for i in range(4)], [sum(map(len, v)) for v in H10.values()]
assert JK == [10, 6, 4, 2] and JB == [9, 4, 9]


def bulat(x, y, n, w):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="31" fill="#fff" stroke="{w}" stroke-width="4"/><text x="{x:.0f}" y="{y + 11:.0f}" text-anchor="middle" font-family="Roboto" font-weight="700" font-size="31" fill="{NV}">{n}</text>'


fig('g-hibah', f'''<div class="s10"><div class="kl10"><div class="dn nv"><p><span>Total pengusul</span><b>22 daerah</b></p></div>
  <div class="pt pd">{peta(340, 420, 94.8, 6, 45, SUM, W3, tebal=.6, label=[lambda p, X, Y: bulat(X(96.9), Y(4.4), 9, NV), lambda p, X, Y: bulat(X(99.2), Y(2.3), 4, OR), lambda p, X, Y: bulat(X(100.6), Y(-.7), 9, BI)])}
  <div class="lg"><span><i style="background:{NV}"></i>Aceh</span><span><i style="background:{OR}"></i>Sumatera Utara</span><span><i style="background:{BI}"></i>Sumatera Barat</span></div></div></div>
 <div class="mt"><div class="th10">Tahapan proses usulan</div>{''.join(f'<div class="cv t" style="background:{w}"><p><span>{n}</span><b>{j}</b></p></div>' for (n, w), j in zip(TH, JK))}
 {''.join(f'<div class="pv" style="background:{w}"><b>{p}</b><span>{j} daerah</span></div>' + ''.join('<div class="sl">' + (''.join(f'<span>{x}</span>' for x in c_) or '<em>Tidak ada</em>') + '</div>' for c_ in H10[p]) for (p, w), j in zip((('Aceh', NV), ('Sumatera Utara', OR), ('Sumatera Barat', BI)), JB))}</div></div>''')

# ---------- 11 evaluasi hibah ----------
E11 = [('Aceh', '', ['Kabupaten Aceh Barat Daya', 'Kabupaten Aceh Singkil', 'Kabupaten Aceh Tenggara', 'Kabupaten Bireuen', 'Kabupaten Gayo Lues', 'Kabupaten Pidie', 'Kabupaten Pidie Jaya', 'Kota Langsa', 'Kota Subulussalam']),
       ('Sumatera Utara', 'o', ['Kabupaten Labuhanbatu', 'Kabupaten Samosir', 'Kabupaten Simalungun', 'Kota Binjai', 'Kota Gunungsitoli']),
       ('Sumatera Barat', 'b', ['Kabupaten Dharmasraya', 'Kabupaten Padang Pariaman', 'Kabupaten Sijunjung', 'Kota Padang', 'Kota Sawahlunto'])]
assert sum(len(x[2]) for x in E11) == 19
no = 0
kol = ''
for p, h, v in E11:
    kol += f'<div class="kt pt0 {"lb" if len(v) > 5 else ""}"><div class="hb {h}">{ik("pin")}<b>{p}</b><em>{len(v)} daerah</em></div><div class="dfr">'
    for x in v:
        no += 1
        kol += f'<div><i>{no}</i>{x}</div>'
    kol += '</div></div>'
fig('g-evaluasi', f'''<div class="s11"><div class="lb11"><div class="ang"><b>19</b><span>pemerintah daerah</span></div><p><strong>Latar belakang</strong>Alokasi Hibah RR tahun anggaran 2026 untuk 19 pemerintah daerah tertunda atau batal.</p></div>
 <div class="alr"><div class="lk1"><i>{ik('surat')}</i><p><span>24 November 2026</span><b>BNPB mengirim surat penjelasan</b>Nomor B-374/BNPB/D-IV/RR.01.02/11/2026, perihal Penjelasan atas Alokasi Pendanaan Hibah Rehabilitasi dan Rekonstruksi Pascabencana Tahun Anggaran 2026.</p></div>
  <u>{ik('panah')}</u><div class="lk1"><i>{ik('gedung')}</i><p><span>7 Desember 2026</span><b>Menteri Dalam Negeri merespons</b>Nomor 900.1.1/9971/SJ mendorong BNPB mengusulkan kembali daerah-daerah ini ke Kemenkeu karena kebutuhan layanan dasar masyarakat yang mendesak dan kejadian bencana yang berbeda.</p></div>
  <u>{ik('panah')}</u><div class="lk1 or"><i>{ik('kal')}</i><p><span>Rencana tindak lanjut 2027</span><b>BNPB mengusulkan kembali</b>BNPB akan mengusulkan kembali pendanaan 19 daerah pada tahun anggaran 2027 setelah Kementerian Keuangan mengonfirmasi kemungkinannya.</p></div></div>
 <div class="kl11">{kol}</div></div>''')

# ---------- 12 dan 17 isu strategis ----------
I12 = [('buku', 'Sinkronisasi Regulasi dan Kebijakan', ['Identifikasi kebutuhan penyesuaian regulasi untuk mendukung percepatan rehabilitasi dan rekonstruksi.', 'Sinkronisasi ketentuan antar-K/L terkait mekanisme pembangunan huntap, bantuan stimulan rumah, dan pendanaan pemulihan.', 'Identifikasi kebutuhan pembentukan regulasi baru atau optimalisasi melalui harmonisasi dan penegasan aturan yang telah berlaku.'], 'Kepastian mekanisme harmonisasi regulasi dan penugasan K/L dalam penyelesaian hambatan implementasi di lapangan.'),
       ('rumah', 'Percepatan Huntap dan Skema Stimulan Rumah 2027', ['Kepastian target, tahapan, dan pembagian kewenangan pembangunan huntap tahun 2027.', 'Penjajakan pembangunan huntap dengan metode modular sebagai alternatif percepatan penyediaan hunian tetap.', 'Kepastian skema stimulan rehabilitasi rumah rusak sedang (kriteria penerima, mekanisme penyaluran, sumber pendanaan).', 'Sinkronisasi kebutuhan dan dukungan penganggaran tahun 2027.'], 'Penetapan <i>roadmap</i> pembangunan huntap, penggunaan kajian huntap modular, serta kepastian skema dan dukungan anggaran stimulan tahun 2027.'),
       ('lapis', 'Sinkronisasi Implementasi R3P dan Renduk', ['Kepastian status finalisasi dan penetapan dokumen Renduk PRRP Sumatera.', 'Sinkronisasi substansi Rencana Rehabilitasi dan Rekonstruksi Pascabencana (R3P) dengan Renduk: kebutuhan, sasaran, lokasi prioritas, target, dan indikasi pendanaan.', 'Pemastian keselarasan program dan kegiatan seluruh K/L dengan dokumen perencanaan pemulihan.', 'Penegasan Renduk sebagai rujukan bersama dalam perencanaan, penganggaran, dan pelaksanaan RR.'], 'Penegasan satu kerangka rujukan perencanaan RR serta komitmen K/L dan pemerintah daerah dalam menyelaraskan program dan pendanaan tahun 2027.'),
       ('uang', 'Kesiapan Pemda dalam Pengusulan Hibah RR', ['Identifikasi kesiapan daerah dalam pengusulan Hibah RR, termasuk kelengkapan dokumen dan kesiapan rencana kegiatan.', 'Pemastian kesiapan penganggaran daerah sebagai bagian pemenuhan persyaratan pelaksanaan Hibah RR.', 'Percepatan asistensi dan verifikasi terhadap usulan pemerintah daerah.', 'Kepastian dukungan alokasi anggaran Hibah RR tahun 2027.'], 'Percepatan proses pengusulan dan verifikasi Hibah RR serta komitmen dukungan penganggaran pemerintah pusat dan daerah.')]
# frasa kunci tiap butir ditebalkan (pemilik 29 Des 2026: "yang padat teks dihighlight, dibold atau pakai warna")
KUNCI = """penyesuaian regulasi|Sinkronisasi ketentuan antar-K/L|regulasi baru atau optimalisasi|harmonisasi regulasi dan penugasan K/L
target, tahapan, dan pembagian kewenangan|metode modular|skema stimulan rehabilitasi rumah rusak sedang|dukungan penganggaran tahun 2027|<i>roadmap</i> pembangunan huntap|skema dan dukungan anggaran stimulan
finalisasi dan penetapan dokumen Renduk|substansi Rencana Rehabilitasi dan Rekonstruksi Pascabencana (R3P) dengan Renduk|keselarasan program dan kegiatan seluruh K/L|Renduk sebagai rujukan bersama|satu kerangka rujukan perencanaan RR|komitmen K/L dan pemerintah daerah
kesiapan daerah|kesiapan penganggaran daerah|asistensi dan verifikasi|dukungan alokasi anggaran|Percepatan proses pengusulan dan verifikasi|dukungan penganggaran
skema pembiayaan (DSP, Hibah RR, atau APBN K/L)|kegiatan yang siap|Penyederhanaan tahapan|skema pendanaan
kendala pemda|ruang fleksibilitas|asistensi dan pendampingan BNPB
Kejelasan peran|<i>lead sector</i>/koordinator|kerangka perencanaan terpadu|koordinator, pembagian kewenangan
mekanisme koordinasi|Penyelarasan target, indikator capaian|monev bersama
target waktu|tahapan transisi|kriteria penghentian atau pengalihan fungsi
strategi komunikasi|koordinasi pusat, daerah, dan masyarakat|Pelibatan masyarakat""".replace('\n', '|').split('|')


def tandai(x):
    """Tebalkan frasa kunci; yang lebih panjang didahulukan, tidak bertumpuk."""
    kena = 0
    for k_ in sorted(KUNCI, key=len, reverse=True):
        a_ = x.find(k_)
        if a_ >= 0 and x[:a_].count('<b>') == x[:a_].count('</b>'):
            x = x[:a_] + '<b>' + k_ + '</b>' + x[a_ + len(k_):]
            kena += 1
    assert 1 <= kena <= 2, (kena, x)
    return x


fig('g-isu1', '<div class="s12">' + ''.join(f'<div class="is"><div class="ks"><i>{ik(i)}</i><b>{j}</b></div><ul>{"".join(f"<li>{tandai(x)}</li>" for x in b)}</ul><div class="hs"><span>{ik("sasaran")}Hasil yang diharapkan</span>{tandai(h)}</div></div>' for i, j, b, h in I12) + '</div>')
I17 = [('uang', 'Skema Pendanaan dan Strategi Percepatan RR', ['Penetapan skema pembiayaan (DSP, Hibah RR, atau APBN K/L) sesuai karakteristik kebutuhan dan ketentuan berlaku.', 'Pengutamaan kegiatan yang siap secara teknis, administratif, dan kelembagaan.', 'Penyederhanaan tahapan koordinasi dan pengusulan guna mempercepat realisasi pemulihan.'], 'Kepastian skema pendanaan, pembagian sumber pembiayaan, dan mekanisme percepatan RR NTT.'),
       ('dok', 'Fleksibilitas Mekanisme Pengusulan Hibah RR', ['Identifikasi kendala pemda dalam pemenuhan syarat administratif dan teknis Hibah RR.', 'Penjajakan ruang fleksibilitas pengusulan dan verifikasi yang tetap akuntabel serta sesuai regulasi.', 'Penguatan asistensi dan pendampingan BNPB dalam penyiapan dokumen usulan daerah.'], 'Kepastian ruang fleksibilitas percepatan Hibah RR, termasuk harmonisasi ketentuan bila diperlukan.'),
       ('gedung', 'Pembagian Kewenangan dan <i>Lead</i> Koordinasi', ['Kejelasan peran BNPB, Kementerian PKP (huntap), Kementerian PU, K/L teknis, dan pemda.', 'Penetapan K/L sebagai <i>lead sector</i>/koordinator percepatan RR wilayah NTT.', 'Penyepakatan kerangka perencanaan terpadu sebagai rujukan bersama (mengingat belum ada Renduk).'], 'Penetapan koordinator, pembagian kewenangan, dan dokumen rujukan bersama RR NTT.'),
       ('grafik', 'Koordinasi, Monitoring, dan Evaluasi Terpadu', ['Pembentukan mekanisme koordinasi lintas K/L dan pemda untuk pengendalian pelaksanaan.', 'Penyelarasan target, indikator capaian, lokasi prioritas, dan jadwal antarsektor.', 'Pengembangan monev bersama (perencanaan, fisik, pendanaan), pelaporan berkala, dan eskalasi hambatan.'], 'Penetapan mekanisme koordinasi, pembagian tanggung jawab monev, dan sistem pelaporan terpadu.'),
       ('rumah', 'Target Penyelesaian Huntap dan Keberlanjutan Huntara', ['Penetapan target waktu selesai huntap berbasis kesiapan lokasi, lahan, dana, dan PSU.', 'Penyusunan tahapan transisi dari hunian sementara (huntara) ke huntap serta jaminan keberlanjutan huntara.', 'Penetapan kriteria penghentian atau pengalihan fungsi huntara pascapemenuhan huntap.'], 'Kepastian target waktu huntap, penanggung jawab pelaksanaan, dan kebijakan keberlanjutan huntara.'),
       ('tim', 'Komunikasi, Sosialisasi, dan Pelibatan Masyarakat', ['Penyusunan strategi komunikasi terpadu terkait skema bantuan, kriteria, mekanisme, dan hak-kewajiban.', 'Penguatan koordinasi pusat, daerah, dan masyarakat guna mencegah perbedaan ekspektasi program.', 'Pelibatan masyarakat dalam perencanaan, pembangunan, dan pengawasan berbasis kearifan lokal.'], 'Penetapan strategi komunikasi publik dan mekanisme sosialisasi terpadu yang konsisten.')]
fig('g-isu2', '<div class="s17"><div class="kp17"><b>Isu strategis</b><b>Pokok pembahasan</b><b>Hasil yang diharapkan</b></div>' + ''.join(f'<div class="b17"><div class="j17"><i>{ik(i)}</i><b>{j}</b></div>{"".join(f"<p>{tandai(x)}</p>" for x in b)}<div class="h17"><p>{tandai(h)}</p></div></div>' for i, j, b, h in I17) + '</div>')

# ---------- 14 kebutuhan NTT ----------
SK = [('Sosial', 5.17, '40,5%'), ('Perumahan', 4.34, '34,0%'), ('Infrastruktur', 2.16, '16,9%'), ('Lintas sektor', .62, '4,9%'), ('Ekonomi', .46, '3,6%')]
KN = [('Manggarai', 5.12), ('Manggarai Timur', 2.20), ('Manggarai Barat', 2.19), ('Sikka', 1.07), ('Ende', .91), ('Ngada', .66), ('Nagekeo', .59)]
assert all(km(v / 12.76 * 100, 1) + '%' == p for _, v, p in SK)
sb = lambda i, w, ikon, st='': f'<div class="tm" style="background:{w};{st}">{ik(ikon)}<b>{SK[i][0]}</b><strong>Rp{km(SK[i][1])} triliun</strong><span>{SK[i][2]}</span></div>'
fig('g-jitupasna', f'''<div class="s14"><div class="h14"><i>{ik('uang')}</i><p><span>Total kebutuhan pemulihan</span><b>Rp12,76 triliun</b></p><em>Data per 29 Desember 2026. Angka bersifat fluktuatif selama proses Rencana Rehabilitasi dan Rekonstruksi Pascabencana (R3P) berlangsung.</em></div>
 <div class="kt"><div class="sj"><b>Proporsi kebutuhan per sektor</b><span>Berdasarkan sektor Jitupasna</span></div><div class="tr14">{sb(0, OR, 'orang', 'flex:5.17')}{sb(1, NV, 'rumah', 'flex:4.34')}<div class="kc" style="flex:3.24">{sb(2, BI, 'jalan', 'flex:2.16')}<div class="kd2" style="flex:1.08">{sb(3, '#8A3E06', 'lapis', 'flex:.54')}{sb(4, '#5B6B7B', 'grafik', 'flex:.46')}</div></div></div></div>
 <div class="kt"><div class="sj"><b>Kebutuhan pendanaan per kabupaten</b><span>Distribusi alokasi berdasarkan wilayah (Rp triliun)</span></div><div class="bk">{''.join(f'<span>{n}</span><div><i style="width:{v / 5.12 * 100:.1f}%;background:{OR if i == 0 else NV}"></i></div><b>{km(v)}</b>' for i, (n, v) in enumerate(KN))}</div></div></div>''')

# ---------- 15 kerusakan ----------
R15 = {'Manggarai': (2423, 6431, 8362), 'Manggarai Timur': (2648, 4173, 7921), 'Ngada': (268, 1665, 6960), 'Manggarai Barat': (488, 1589, 4580), 'Nagekeo': (319, 939, 2392), 'Ende': (55, 643, 1328), 'Sikka': (152, 372, 531)}
assert [sum(x) for x in zip(*R15.values())] == [6353, 15812, 32074]
w15 = lambda u: '#7A3403' if u > 10000 else '#EA8640' if u >= 7000 else '#F7C79C'
OFS = {'Manggarai Barat': (-36, 80), 'Manggarai': (-4, -74), 'Manggarai Timur': (0, 88), 'Ngada': (0, -84), 'Nagekeo': (26, 58), 'Ende': (4, -66), 'Sikka': (4, 66)}


def lb15(n):
    def f(p, X, Y):
        x, y = p[n]
        dx, dy = OFS[n]
        return f'<path d="M{x:.0f},{y:.0f}L{x + dx:.0f},{y + dy:.0f}" stroke="{NV}" stroke-width="1.5"/><circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff" stroke="{NV}" stroke-width="2"/>' + pil(x + dx, y + dy, n, w15(sum(R15[n])), uk=16)
    return f


kt4 = lambda w: f'<span style="display:inline-block;width:13px;height:13px;border-radius:4px;border:1.5px solid #fff;background:{w};margin-right:6px;vertical-align:-1px"></span>'
SIS = ('Sumba Barat Daya', 'Sumba Barat', 'Sumba Tengah', 'Sumba Timur')
flores = lambda W, H, x0, y0, k, wf, lab: peta(W, H, x0, y0, k, (53,), wf, label=lab)
fig('g-rusak', f'''<div class="s15"><div class="kl15"><div class="dn nv"><p><span>Total rumah rusak tervalidasi</span><b>54.239 unit</b></p></div>
  {''.join(f'<div class="kg" style="background:{b}"><i style="background:{w}">{ik("rumah")}</i><p><span>{n}</span><b>{rb(v)}</b></p></div>' for n, v, w, b in (('Rusak berat', 6353, NV, '#F1F3F6'), ('Rusak sedang', 15812, BI, '#F1F3F6'), ('Rusak ringan', 32074, OR, '#FBE7D6')))}
  <div class="fs">{''.join(f'<div><i>{ik(i)}</i><b>{v}</b><span>{n}</span></div>' for i, v, n in (('buku', '3.331', 'fasilitas pendidikan'), ('ibadah', '631', 'fasilitas ibadah'), ('amb', '729', 'fasilitas kesehatan'), ('jalan', '128', 'titik jalan')))}</div></div>
 <div class="ka15"><div class="pt pd"><div class="jp">{ik('gempa')}<b>Sebaran rumah rusak di tujuh kabupaten</b><div class="lg"><span><i style="background:#7A3403"></i>di atas 10.000 unit</span><span><i style="background:#EA8640"></i>7.000–10.000 unit</span><span><i style="background:#F7C79C"></i>di bawah 7.000 unit</span></div></div>
  {flores(1090, 250, 118.62, -7.93, 218, lambda k, n: w15(sum(R15[n])) if n in R15 else '#D3DAE2', [lb15(n) for n in R15])}</div>
  <div class="kt pt0"><table class="tb bs15"><thead><tr><th>No</th><th>Kabupaten</th><th>Sebaran kerusakan</th><th>{kt4(NV)}Rusak berat (unit)</th><th>{kt4(BI)}Rusak sedang (unit)</th><th>{kt4(OR)}Rusak ringan (unit)</th><th>Jumlah (unit)</th></tr></thead><tbody>{''.join(f'<tr><td class="c">{i}</td><td class="lk">{n}</td><td style="width:330px"><div class="bl"><u>' + ''.join(f'<i style="width:{x / 17216 * 100:.2f}%;background:{w}"></i>' for x, w in zip(v, (NV, BI, OR))) + '</u></div></td>' + ''.join(f'<td class="r">{rb(x)}</td>' for x in v) + f'<td class="r tb7">{rb(sum(v))}</td></tr>' for i, (n, v) in enumerate(R15.items(), 1))}</tbody></table></div></div></div>''')

# ---------- 16 usulan stimulan ----------
U16 = [('Nagekeo', 319, 939, 2392), ('Ende', 50, 558, 1163), ('Manggarai', 366, 900, 931), ('Manggarai Timur', 1305, 1714, 2465), ('Manggarai Barat', 488, 1589, 4580), ('Ngada', 268, 1663, 5924), ('Sikka', 152, 372, 531)]
rp = lambda r: sum(a * b for a, b in zip(r[1:], IDX)) / 1000
# bahan memotong (bukan membulatkan) angka setengah: 17,445 ditulis 17,44; dipertahankan sama dengan bahan
import decimal
km2 = lambda v: km(float(decimal.Decimal(str(round(v, 3))).quantize(decimal.Decimal('.01'), decimal.ROUND_HALF_DOWN)))
J16 = [sum(r[i] for r in U16) for i in (1, 2, 3)]
assert J16 == [2948, 7735, 17986] and sum(J16) == 28669 and abs(sum(map(rp, U16)) - 708.2) < .001 and km(28669 / 54239 * 100, 1) == '52,9'
V16 = {r[0]: rp(r) for r in U16}
w16 = lambda v: '#7A3403' if v > 150 else '#D9600B' if v > 80 else '#F0A366'
c16 = lambda u, i: f'<td class="r"><b>{rb(u)}</b></td><td class="r a">{km2(u * IDX[i] / 1000)}</td>'
fig('g-usulan', f'''<div class="s16"><div class="kr16"><div class="kp nv"><i>{ik('uang')}</i><p><span>Total nilai usulan</span><b>Rp708,2 miliar</b></p></div>
  <div class="kp"><i>{ik('rumah')}</i><p><span>Total rumah diusulkan</span><b>28.669 unit</b><em>52,9% dari 54.239 rumah rusak</em></p></div>
  <div class="kp or"><i>{ik('centang')}</i><p><span>Kabupaten yang sudah mengusulkan</span><b>7 dari 7</b><em>Dokumen usulan sudah masuk ke Direktorat RR Perumahan</em></p></div>
  <div class="kp ix"><p><span>Indeks bantuan per unit</span></p><div><u>Rusak berat<b>Rp70 juta</b></u><u>Rusak sedang<b>Rp30 juta</b></u><u>Rusak ringan<b>Rp15 juta</b></u></div></div></div>
 <div class="kt pt0"><table class="tb t16"><thead><tr><th rowspan="2">Kabupaten</th><th colspan="2" style="background:{NV}">Rusak berat</th><th colspan="2" style="background:{BI}">Rusak sedang</th><th colspan="2" style="background:{OR}">Rusak ringan</th><th rowspan="2">Total (unit)</th><th rowspan="2">Total nilai usulan<br>(Rp miliar)</th></tr><tr>{'<th>Unit</th><th>Rp miliar</th>' * 3}</tr></thead><tbody>
  {''.join(f'<tr><td class="lk">{r[0]}</td>' + ''.join(c16(r[i + 1], i) for i in range(3)) + f'<td class="r"><b>{rb(sum(r[1:]))}</b></td><td style="width:210px"><div class="bl"><u><i style="width:{rp(r) / 179.74 * 100:.0f}%;background:{w16(rp(r))}"></i></u><b>{km2(rp(r))}</b></div></td></tr>' for r in U16)}
  <tr class="tot"><td class="lk">Total</td>{''.join(f'<td class="r">{rb(j)}</td><td class="r"></td>' for j in J16)}<td class="r">28.669</td><td class="r">708,20</td></tr></tbody></table></div>
 <div class="pt pd"><div class="jp">{ik('pin')}<b>Sebaran tujuh kabupaten usulan</b></div>{flores(410, 330, 119.35, -7.55, 118, lambda k, n: w16(V16[n]) if n in V16 else '#D3DAE2', [(lambda n, dx, dy: lambda p, X, Y: f'<path d="M{p[n][0]:.0f},{p[n][1]:.0f}l{dx},{dy}" stroke="{NV}" stroke-width="1.3"/><circle cx="{p[n][0]:.0f}" cy="{p[n][1]:.0f}" r="4" fill="#fff" stroke="{NV}" stroke-width="1.6"/>' + pil(p[n][0] + dx, p[n][1] + dy, n, w16(V16[n]), uk=15))(*a) for a in (('Manggarai Barat', 0, 66), ('Manggarai', 6, -62), ('Manggarai Timur', 40, 98), ('Ngada', 16, -100), ('Nagekeo', 10, 52), ('Ende', 18, -58), ('Sikka', -16, 78))])}
  <div class="lg kj"><b>Nilai usulan (Rp miliar)</b><span><i style="background:#F0A366"></i>sampai 80</span><span><i style="background:#D9600B"></i>81–150</span><span><i style="background:#7A3403"></i>di atas 150</span></div></div></div>''')

# ---------- 19 Lewotobi ----------
fig('g-lewotobi', f'''<div class="s19"><div class="kt st19"><div class="hb">{ik('gunung')}<b>Status pelaksanaan dan kebutuhan biaya</b></div>
  <div class="a19"><i>{ik('rumah')}</i><div><span>Status</span><p>Pembangunan huntap bagi penyintas erupsi Gunung Lewotobi Laki-laki di Kabupaten Flores Timur <b>memerlukan keputusan RTM mengenai sumber pembiayaan</b> sampai&nbsp;selesai.</p></div></div>
  <div class="b19"><span>Data yang dilengkapi</span><div>{''.join(f'<p><i>{ik(i)}</i><b>{n}</b></p>' for i, n in (('rumah', 'Jumlah unit'), ('pin', 'Lokasi'), ('dok', 'Status kontrak'), ('uang', 'Sisa kebutuhan biaya')))}</div></div>
  <div class="b19 c19"><span>Tindak lanjut</span><div><em>BNPB</em><em>Kementerian PKP</em><em>Pemkab Flores Timur</em></div><p><b>Melengkapi data tersebut</b> sebelum pembayaran.</p></div></div>
 <div class="kt ri"><div class="hb m">{ik('sirena')}<b>Risiko jika kepastian pendanaan terlambat</b></div><div class="g3r">{''.join(f'<div><i>{ik(i)}</i><b>{j}</b><p>{t}</p></div>' for i, j, t in (('palu', 'Risiko konstruksi', 'Pekerjaan fisik huntap yang sudah berjalan <strong>berpotensi terhenti dan menurunkan kualitas struktur</strong>.'), ('dok', 'Risiko hukum dan kontrak', 'Potensi <strong>sengketa kontrak, denda keterlambatan, atau tunggakan</strong> kewajiban pembayaran kepada pelaksana/penyedia.'), ('tim', 'Risiko sosial kemanusiaan', 'Pengungsi terdampak erupsi Gunung Lewotobi Laki-laki <strong>tertahan lebih lama</strong> di hunian sementara atau lokasi pengungsian.')))}</div></div>
 <div class="kt op"><div class="hb">{ik('uang')}<b>Opsi penyelesaian pembiayaan</b></div><div class="g3r">{''.join(f'<div><u class="{c}">{h}</u><b>{j}</b><p>{t}</p></div>' for h, c, j, t in (('A', 'c1', 'Dukungan APBN K/L (Kementerian PKP/PU)', '<strong>Pengalihan atau penajaman alokasi DIPA</strong> K/L teknis terkait untuk menuntaskan unit huntap dan PSU yang sedang berjalan.'), ('B', 'c2', 'Skema Hibah RR/DSP (BNPB dan Kemenkeu)', 'Penggunaan Hibah RR atau DSP <strong>hanya apabila seluruh syarat hukum, jenis kegiatan, dan fase penanganan terverifikasi</strong> sah oleh Kemenkeu.'), ('C', 'c3', 'Skema berbagi beban <span style="white-space:nowrap">(<i>cost-sharing</i>)</span>', 'Pembagian porsi <strong>konstruksi utama oleh pusat</strong> dan dukungan lahan/PSU/operasional oleh APBD pemda.')))}</div></div>
 <div class="is19"><h4>{ik('sasaran')}Isu strategis</h4><div><b>Sumber pembiayaan final</b><p>Menetapkan <strong>sumber pendanaan pasti</strong> untuk menutup kebutuhan biaya tersisa huntap Lewotobi Laki-laki.</p></div><div><b>Target penyelesaian</b><p>Mengunci <strong>target tanggal penyelesaian konstruksi</strong> dan mekanisme pengendalian mingguan.</p></div></div></div>''')

CSS = '''
.nt3.n4{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px 14px!important}
.fig{width:1500px;height:620px;background:#fff;position:relative;overflow:hidden;margin-bottom:40px}.fig>div{height:100%}
*{box-sizing:border-box}body{margin:0;background:#fff;font-family:Roboto,sans-serif;font-size:18px;line-height:1.3;color:#2E3440}
:root{--n:#051C2C;--o:#D9600B;--om:#FBE7D6;--b:#1D5FAE;--t:#F1F3F6}p{margin:0}em,.fig i{font-style:normal}.fig p i,.fig b i,.hs i{font-style:italic!important}
svg.ik{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}
.c1{background:var(--n)}.c2{background:var(--b)}.c3{background:var(--o)}
.kt{background:var(--t);border-radius:14px;padding:14px;display:flex;flex-direction:column;min-height:0}.pt0{padding:10px 12px 12px}
.pt{background:#EAF1F8;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden}.pt.pd{padding:12px;justify-content:space-between}
.jp{align-self:stretch;display:flex;align-items:center;gap:8px;font-size:19px;color:var(--n)}.jp>svg{font-size:25px;color:var(--o)}
.hb{background:var(--n);color:#fff;border-radius:10px;padding:8px 14px;display:flex;align-items:center;gap:10px;font-size:19px;margin-bottom:8px;flex:none}.hb svg{font-size:24px}.hb em{margin-left:auto;font-weight:700;font-size:15.5px;background:rgba(255,255,255,.2);border-radius:99px;padding:2px 12px;white-space:nowrap}.hb.o{background:var(--o)}.hb.b{background:var(--b)}.hb.m{background:#A3271B}
.lg{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;font-size:15.5px}.lg span,.lgx span,.lg9 span{display:flex;align-items:center;gap:6px}.lg i,.lgx i,.lg9 i{width:14px;height:14px;border-radius:4px}
.lgx{display:flex;gap:20px;justify-content:center;font-size:16px;margin-bottom:7px}
table.tb{width:100%;border-collapse:separate;border-spacing:0;flex:1;font-size:17px}.tb th{background:var(--n);color:#fff;font-weight:700;font-size:15.5px;line-height:1.15;padding:5px 8px;text-align:center}.tb thead tr:first-child th:first-child{border-radius:8px 0 0 0}.tb thead tr:first-child th:last-child{border-radius:0 8px 0 0}.tb thead tr:nth-child(2) th{background:#16324A}
.tb td{background:#fff;border-bottom:1px solid #DDE2E8;padding:1px 10px;line-height:1.15}.tb tbody tr:nth-child(even) td{background:#F7F8FA}.tb td.lk{font-weight:700;color:var(--n)}.tb td.c{text-align:center}.tb td.r{text-align:right;font-variant-numeric:tabular-nums}.tb tr.tot td{background:var(--n)!important;color:#fff;font-weight:700;border:0}.tb td.or{color:#1F6B4A;font-weight:700}
.bl{display:flex;align-items:center;gap:8px}.bl u{flex:1;display:flex;height:13px;background:#E6EAEF;border-radius:7px;overflow:hidden;text-decoration:none}.bl u i{height:100%;display:block}.bl b{min-width:46px;text-align:right;color:var(--n)}
.dn{border-radius:14px;padding:12px 18px;display:flex;flex-direction:column;gap:8px}.nv{background:var(--n);color:#fff}.dn span{display:block;font-size:16.5px;color:#F8C9A4;font-weight:700}.dn b{font-size:33px;line-height:1.12}
figure{margin:0;position:relative;border-radius:14px;overflow:hidden;flex:1}figure img{position:absolute;width:100%;height:100%;object-fit:cover}figcaption{position:absolute;left:0;right:0;bottom:0;background:rgba(5,28,44,.86);color:#fff;font-size:16px;padding:7px;text-align:center}
.s3{display:grid;grid-template-columns:300px 1fr 400px;grid-template-rows:1fr 152px;gap:14px}.dokm{border-radius:14px;overflow:hidden;background:var(--t);display:flex;align-items:center;justify-content:center}.dokm img{height:100%;width:100%;object-fit:cover;object-position:top}
.b3{padding:18px 24px;justify-content:space-between}.bh{display:flex;align-items:baseline;gap:12px}.bh b{font-size:23px;color:var(--n)}.bh span{font-size:17.5px}.bt{display:flex;align-items:center;gap:14px;margin-top:6px}.bt i{height:44px;border-radius:0 10px 10px 0}.bt b{font-size:28px;color:var(--n);white-space:nowrap}
.pagu{background:#fff;border-radius:12px;padding:12px 16px;display:flex;gap:14px;align-items:center}.pagu svg{font-size:38px;color:var(--o)}.pagu p{font-size:17px;text-align:justify}.pagu b{color:var(--n)}
.strip{grid-column:1/4;background:var(--n);border-radius:14px;color:#fff;display:grid;grid-template-columns:repeat(4,auto);justify-content:space-between;padding:12px 28px;align-items:center}.strip .jl{grid-column:1/5;font-weight:700;font-size:18px;color:#F8C9A4}.sel{display:flex;gap:14px;align-items:center}.sel i{width:54px;height:54px;border-radius:50%;background:rgba(255,255,255,.14);display:flex;align-items:center;justify-content:center;font-size:28px}.sel.o i{background:var(--o)}.sel span,.sel em{display:block;font-size:16px;color:#D5DCE4}.sel b{font-size:29px;line-height:1.1}
.s4{display:grid;grid-template-columns:524px 1fr 300px;gap:14px}.k4{display:flex;flex-direction:column;gap:12px}.jdh{font-size:20px;font-weight:700;color:var(--n);line-height:1.2;padding:2px 4px}.q{flex:1;background:var(--t);border-radius:14px;padding:12px 24px;display:flex;align-items:center;gap:22px}.q i{width:76px;height:76px;border-radius:50%;background:var(--n);color:#fff;font-size:40px;display:flex;align-items:center;justify-content:center;flex:none}.q span{display:block;font-size:19px;font-weight:500}.q b{font-size:52px;line-height:1.1;color:var(--n)}.q small{font-size:25px}.q em{display:block;font-size:19px}.q.nv{background:var(--n)}.q.nv *{color:#fff}.q.nv i,.q.or i{background:var(--o)}.q.nv em{color:#F8C9A4;font-weight:700}.q.or{background:var(--om)}.q.or b{color:#C25200}.ft{display:flex;flex-direction:column;gap:12px}
.s5{display:grid;grid-template-columns:400px 1fr;grid-template-rows:1fr 158px;gap:14px}.hr{position:relative;border-radius:14px;overflow:hidden}.hr img{position:absolute;width:100%;height:100%;object-fit:cover}.gl{position:absolute;inset:0;background:rgba(5,28,44,.88)}.hi{position:absolute;inset:0;padding:16px 26px;color:#fff;display:flex;flex-direction:column;justify-content:space-between}.hi>div:not(.th){flex:1;display:flex;flex-direction:column;justify-content:center;border-top:1px solid rgba(255,255,255,.25)}.th{font-weight:700;font-size:22px;padding-bottom:12px}.hi span{font-size:18px;color:#D5DCE4}.hi b{font-size:43px;line-height:1.12}.hi em{font-size:17.5px;color:#D5DCE4}.hi .o b{color:#F59A4C}
.g26{display:flex;flex-direction:column;gap:10px}.kb{flex:1;background:var(--t);border-radius:14px;display:grid;grid-template-columns:112px 178px 1fr;gap:12px;align-items:center;padding:4px 14px}.kb>div:first-child{display:flex}.nm{display:flex;align-items:center;gap:10px;font-size:20px;color:var(--n)}.nm i{width:42px;height:42px;border-radius:50%;color:#fff;font-size:23px;display:flex;align-items:center;justify-content:center;flex:none}.nm b{line-height:1.15}
.g4{display:grid;grid-template-columns:1.2fr 1.2fr .6fr;gap:10px}.g4>div{background:#fff;border-radius:10px;padding:9px 16px}.g4 span{display:block;font-size:16px}.g4 b{display:block;font-size:26px;line-height:1.15;color:var(--n)}.g4 em{font-size:17.5px}.g4 .r4{background:#E3F1EA}.g4 .r4 b{color:#1F6B4A}.srp{background:#2E7D5B;border-radius:12px;color:#fff;display:flex;align-items:center;gap:12px;padding:8px 22px;font-size:20px;font-weight:700}.srp svg{font-size:26px}.srp b{margin-left:auto;font-size:27px}
.s5.satu{grid-template-rows:1fr}
.f5{background:var(--n)}.f5 img{height:52%}.f5 .gl{background:linear-gradient(180deg,rgba(5,28,44,.12) 0,rgba(5,28,44,.35) 22%,#051C2C 51%)}.f5 .hi{padding:14px;justify-content:flex-end;gap:10px}.f5 .th{font-size:27px;padding:0 6px 4px;text-shadow:0 1px 8px rgba(5,28,44,.9)}
.f5 .hi>div.k5{flex:none;flex-direction:row;justify-content:flex-start;align-items:center;gap:12px;border:0;border-radius:12px;background:#16324A;padding:13px 14px}.f5 .hi>div.k5.ok{background:#C25200}.k5 i{width:48px;height:48px;border-radius:50%;background:#fff;color:var(--n);font-size:29px;display:flex;align-items:center;justify-content:center;flex:none}.k5.ok i{color:#C25200}.k5 p{display:flex;flex-direction:column}.satu .f5 .k5 b{font-size:38px;white-space:nowrap}.f5 .k5 span,.f5 .k5 em{font-size:17px;color:#fff;white-space:nowrap}.satu .kb{grid-template-columns:112px 200px 1fr}.satu .g4>div{padding:18px 18px}.satu .g4 b{font-size:29px}.satu .hi b{font-size:46px}.satu .k27{grid-template-columns:200px 1fr;padding:4px 14px 4px 20px}.g27{grid-template-columns:1fr 24px 1fr 24px 1.35fr!important;align-items:center}.g27 s{text-decoration:none;font-size:32px;font-weight:700;color:#5B6B7A;text-align:center}.p27{height:62px!important;flex:none}.p27>div{flex-direction:row!important;align-items:center;justify-content:space-between!important;gap:8px}.p27 b,.p27 span{font-size:18px;font-weight:700;white-space:nowrap}.nv27{background:var(--n)}
.r27{grid-column:1/3;background:var(--om);border-radius:14px;display:grid;grid-template-columns:374px 1fr;gap:14px;padding:14px 14px 14px 26px;align-items:center}.tt span{display:block;font-weight:700;font-size:20px;color:#C25200}.tt b{font-size:42px;line-height:1.1;color:var(--n)}.tt em{display:block;font-size:17.5px}.tpk{display:flex;gap:4px;height:100%;border-radius:12px;overflow:hidden}.tpk>div{color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 14px;min-width:158px}.tpk b{font-size:18px}.tpk strong{letter-spacing:0;font-size:25px;line-height:1.15;white-space:nowrap}.tpk>div:nth-child(2) strong{font-size:19px}.tpk span{font-size:17.5px}
.s6{display:grid;grid-template-columns:330px 1fr 1fr;gap:12px}.kl6{display:flex;flex-direction:column;gap:10px}.kl6 .dn{flex-direction:row;justify-content:space-between;padding:10px 16px}.kl6 .dn b{font-size:25px;white-space:nowrap}.kl6 .pt{flex:1;padding:10px 0}.kl6 .jp{padding:0 12px;font-size:18px}.dn2{display:grid;grid-template-columns:1fr 1fr;gap:10px}.dn2 p{border-radius:12px;padding:10px 8px;text-align:center}.dn2 span{display:block;font-size:15.5px;font-weight:500;white-space:nowrap}.dn2 b{font-size:33px;line-height:1.1;color:var(--n)}.dn2 em{font-size:16px;margin-left:5px}.hj{background:#E3F1EA}.hj b{color:#1F6B4A!important}.og{background:var(--om)}.og b{color:#C25200!important}.s6 .tb{font-size:16.5px}.s6 .tb th{font-size:15px}.s6 td.lk{white-space:nowrap}.s6 .bl{min-width:104px}.s6 .hb{padding:7px 12px;font-size:17.5px}.s6 .hb em{font-size:14.5px;padding:2px 9px}.s6 .lg{font-size:13.5px;gap:4px 6px}.s6 .lg span{gap:3px;white-space:nowrap}.s6 .kol2{display:flex;flex-direction:column;gap:10px;min-height:0}.kol2 .kt:first-child{flex:6 1 0}.kol2 .kt:last-child{flex:9.2 1 0}.s6 .bl u{height:14px}.s6 .tb td{padding:0 12px}.kol2 .hb{padding:4px 12px;margin-bottom:5px}.kol2 .pt0{padding:7px 12px 8px}.kol2 .tb th{padding:3px 8px}.pt>svg{overflow:visible;clip-path:inset(0 -40px)}
.rt .cv{clip-path:none!important;margin:0!important;border-radius:14px!important;padding:0 14px 0 22px!important}.s7 .rt{gap:10px}.s7{display:flex;flex-direction:column;gap:12px}.rt{display:grid;grid-template-columns:repeat(5,1fr);height:126px;flex:none}.cv{color:#fff;clip-path:polygon(0 0,calc(100% - 22px) 0,100% 50%,calc(100% - 22px) 100%,0 100%,22px 50%);display:flex;align-items:center;gap:14px;padding:0 26px 0 40px;margin-right:-10px}.cv:first-child{clip-path:polygon(0 0,calc(100% - 22px) 0,100% 50%,calc(100% - 22px) 100%,0 100%);padding-left:22px;border-radius:14px 0 0 14px}.cv:last-child{margin-right:0}.cv i{width:52px;height:52px;border-radius:50%;background:rgba(255,255,255,.17);display:flex;align-items:center;justify-content:center;font-size:28px;flex:none}.cv span{display:block;font-size:17px;font-weight:700;white-space:nowrap}.cv b{font-size:38px;line-height:1.1}.cv em{font-size:17px;margin-left:6px}
.s7 .kt{flex:1}.bs td{font-size:22px;padding:4px 18px}.bs th{font-size:17px}.bs .bl u{height:22px;border-radius:6px}.bs .bl b{min-width:78px}.nt3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;flex:none}.nt3>div{background:var(--t);border-radius:12px;padding:12px 16px;display:flex;gap:14px;align-items:center}.nt3 i,.g22 i,.tl8 i{width:48px;height:48px;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;font-size:25px;flex:none}.nt3 p{font-size:17px}
.s8{display:grid;grid-template-columns:1fr 1.12fr;gap:14px}.s8 .hb{margin-bottom:12px;font-size:20px;padding:10px 16px}.dnt{background:var(--n);border-radius:12px;color:#fff;display:flex;align-items:center;gap:28px;padding:12px 28px;margin-bottom:12px}.dnt p{font-size:23px;line-height:1.35}.dnt b{color:#F59A4C}.dnt svg{flex:none}.g22{display:flex;flex-direction:column;gap:10px;flex:1}.g22>div{flex:1;background:#fff;border-radius:12px;padding:6px 18px;display:flex;align-items:center;gap:18px}.g22 i{background:var(--o)}.g22 p{font-size:18.5px}.s8 .kt p b{color:#C25200}.s8 .dnt p b{color:#F59A4C}
.tl8{flex:1;display:flex;flex-direction:column;gap:10px}.tl8>div{flex:1;background:#fff;border-radius:12px;padding:8px 18px;display:flex;align-items:center;gap:18px}.tl8 i{background:var(--n)}.tl8 span{display:block;font-weight:700;font-size:16px;color:var(--b)}.tl8 p{font-size:18px}
.s9{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:88px 1fr;gap:10px 12px}.kr9{grid-column:1/3;display:grid;grid-template-columns:310px 1.12fr 1fr 1.1fr;gap:10px}.tn9{background:var(--n);border-radius:12px;color:#fff;display:grid;grid-template-columns:1fr auto auto;align-items:center;gap:8px;padding:0 18px}.tn9 span{font-size:16.5px;font-weight:700;color:#F8C9A4;line-height:1.2}.tn9 b{font-size:42px}.th9{border-radius:12px;display:flex;align-items:center;gap:14px;padding:0 16px;background:var(--t)}.th9 b{font-size:36px;line-height:1;color:var(--n);white-space:nowrap}.th9 small{font-size:16px;margin-left:4px}.th9 p{font-size:16px;line-height:1.22}.th9 span{display:block;font-weight:700;color:var(--n)}.th9.a{background:#E3F1EA}.th9.a b{color:#1F6B4A}.th9.b{background:var(--om)}.th9.b b{color:#C25200}
.s9 .kt{padding:8px 10px}.s9 .hb{padding:4px 12px;font-size:17px;margin-bottom:5px}.s9 .hb svg{font-size:20px}.t9{font-size:15px!important}.t9 th{font-size:14px!important;padding:4px 5px!important}.t9 td{padding:0 7px!important;background:#fff!important}.t9 td.vt{vertical-align:middle;line-height:1.1}.t9 td.vt span{display:block;font-weight:500;font-size:14px;color:#55606E}.t9 td.vt small{font-weight:500;font-size:14px;color:#55606E;white-space:nowrap;display:block}.t9 tbody tr:last-child td,.t9 td.vt{border-bottom:2px solid #AEB6C0}.th7{color:#A3271B;font-weight:500}.pg{display:flex;align-items:center;gap:6px}.pg u{flex:1;height:10px;border-radius:5px;background:#E6EAEF;overflow:hidden;text-decoration:none}.pg u i{display:block;height:100%;background:var(--o)}.pg b{min-width:40px;text-align:right;color:#C25200}.pg em{width:17px;display:flex;color:#1F6B4A;font-size:16px}.pg.h u i{background:#2E7D5B}.pg.h b{color:#1F6B4A}.lh{background:#F8DDD9;color:#8A1F14;border-radius:6px;padding:0 8px;font-weight:500;display:inline-block;line-height:1.2;font-size:14.5px}.s9 .t9{flex:none;table-layout:fixed;font-size:15.5px!important}.s9 .t9 th{height:26px;padding:0 4px!important;white-space:nowrap}.s9 .t9 td{height:26px;padding:0 6px!important;white-space:nowrap;border-bottom:1px solid #E6EAEF}.s9 .t9 tbody.lo9 tr:last-child td,.s9 .t9 td.vt{border-bottom:1.5px solid #AEB6C0}
.s9 .pr9 td{height:32px;border:0!important;color:#fff;padding:0 12px!important}.pr9 div{display:flex;align-items:center;gap:9px;font-size:17px}.pr9 svg{font-size:20px}.pr9 em{margin-left:auto;font-weight:700;font-size:14.5px}
.vt div{display:flex;justify-content:space-between;align-items:baseline;gap:6px;white-space:nowrap}.s9 .t9 td.vt span{display:inline;font-size:14px;font-variant-numeric:tabular-nums}
.s9 .km9{margin-top:auto}.s9 .km9 td{height:32px}.s9 .t9 .lh{font-size:13.5px;padding:2px 7px;line-height:1.15;white-space:normal;display:inline-block}.s9 .t9 td.th7{font-size:14.5px}.s9 .t9 td.lk{padding:0 8px!important}.s9 .lg9{margin-top:auto;padding-top:0}.km9 th i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px}.sb9{display:flex;height:14px;border-radius:7px;overflow:hidden;gap:2px}.sb9 i{height:100%}.km9 td b{color:var(--n)}
.lg9{display:flex;gap:18px;justify-content:center;font-size:15px;padding-top:8px;flex:none}.lg9 svg{color:#1F6B4A;font-size:18px}
.s10{display:grid;grid-template-columns:352px 1fr;gap:14px}.kl10{display:flex;flex-direction:column;gap:12px}.kl10 .dn b{font-size:46px}.kl10 .pt{flex:1}.mt{display:grid;grid-template-columns:150px repeat(4,1fr);grid-template-rows:96px 1.25fr .8fr 1.25fr;gap:10px}.cv.t{margin-right:-14px;padding:0 24px 0 34px;border-radius:0!important}.cv.t:nth-child(5){margin-right:0}.cv.t p{display:flex;align-items:center;justify-content:space-between;width:100%}.cv.t span{font-size:18px}.cv.t b{font-size:40px}.cv.t{padding:0 26px 0 32px!important}.th10{display:flex;align-items:center;font-weight:700;font-size:18px;line-height:1.25;color:var(--n);padding-left:4px}.pv{border-radius:12px;color:#fff;padding:12px 14px;display:flex;flex-direction:column;justify-content:center}.pv b{font-size:21px;line-height:1.15}.pv span{font-size:17px;margin-top:5px}.sl{background:var(--t);border-radius:12px;padding:8px 10px;display:flex;flex-direction:column;justify-content:center;gap:6px}.sl span{background:#fff;border-radius:8px;padding:5px 12px;font-size:17.5px;font-weight:500;color:var(--n)}.sl em{text-align:center;color:#6B7280;font-size:17px}
.s11{display:grid;grid-template-columns:262px 1fr;grid-template-rows:240px 1fr;gap:14px}.lb11{grid-row:1/3;background:var(--n);border-radius:14px;color:#fff;padding:24px;display:flex;flex-direction:column;justify-content:center;gap:26px}.ang b{display:block;font-size:128px;line-height:.95;color:#F59A4C}.ang span{font-size:24px;font-weight:700}.lb11 p{font-size:20px;border-top:1px solid rgba(255,255,255,.3);padding-top:20px}.lb11 strong{display:block;color:#F8C9A4;margin-bottom:6px}
.alr{display:grid;grid-template-columns:1.15fr 30px 1.15fr 30px 1fr;gap:6px;align-items:stretch}.alr u{display:flex;align-items:center;justify-content:center;font-size:32px;color:var(--o);text-decoration:none}.lk1{background:var(--t);border-radius:14px;padding:14px 18px;display:flex;flex-direction:column;gap:8px}.lk1 i{width:44px;height:44px;border-radius:50%;background:var(--n);color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;flex:none}.lk1 p{font-size:17px;line-height:1.28}.lk1 span{display:block;font-weight:700;font-size:16px;color:#C25200}.lk1 b{display:block;font-size:19px;color:var(--n);margin:1px 0 3px}.lk1.or{background:var(--o)}.lk1.or p,.lk1.or b,.lk1.or span{color:#fff}.lk1.or i{background:#fff;color:var(--o)}
.kl11{display:grid;grid-template-columns:1.75fr 1fr 1fr;gap:14px}.dfr{display:grid;gap:8px;flex:1;grid-template-rows:repeat(5,1fr)}.lb .dfr{grid-template-columns:1fr 1fr;grid-auto-flow:column}.dfr>div{background:#fff;border-radius:9px;padding:0 12px;display:flex;align-items:center;gap:12px;font-size:18px;font-weight:500;color:var(--n)}.dfr i{width:30px;height:30px;border-radius:50%;background:var(--n);color:#fff;font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center;flex:none}
.is li b,.b17>p b{color:var(--n)}.hs>b,.h17 b{color:#B34700}.b17 .h17 p{background:none;height:auto;padding:0;font-size:16.5px;line-height:1.24;color:var(--n);font-weight:400}
.g3r strong{color:var(--n)}.is19 strong{color:#B34700}
.s12{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.is{background:var(--t);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}.ks{background:var(--n);color:#fff;padding:12px 16px;display:flex;align-items:center;gap:14px;height:92px;flex:none}.is:nth-child(even) .ks{background:var(--b)}.ks i{width:50px;height:50px;border-radius:50%;background:var(--o);display:flex;align-items:center;justify-content:center;font-size:27px;flex:none}.ks b{font-size:19.5px;line-height:1.2}.is ul{margin:0;padding:12px 14px 6px 32px;flex:1;display:flex;flex-direction:column;gap:8px}.is li{font-size:17.3px;line-height:1.27}.is li::marker{color:var(--o)}.hs{background:var(--om);margin:0 12px 12px;border-radius:10px;padding:10px 14px;font-size:17px;line-height:1.27;color:var(--n);height:150px;flex:none}.hs span{display:flex;align-items:center;gap:7px;font-weight:700;color:#C25200;margin-bottom:3px}.hs svg{font-size:20px}
.s17{display:flex;flex-direction:column;gap:6px}.kp17,.b17{display:grid;grid-template-columns:270px 1fr 1fr 1fr 300px;gap:0 8px}.kp17 b{background:var(--n);color:#fff;text-align:center;border-radius:8px;padding:6px;font-size:17px}.kp17 b:nth-child(2){grid-column:2/5}.kp17 b:last-child{background:var(--o)}.b17{flex:1;background:var(--t);border-radius:12px;align-items:center;overflow:hidden}.j17{display:flex;align-items:center;gap:12px;padding-left:14px;color:var(--n)}.j17>i{width:46px;height:46px;border-radius:50%;background:var(--n);color:#fff;display:flex;align-items:center;justify-content:center;font-size:25px;flex:none}.b17:nth-child(odd) .j17>i{background:var(--b)}.j17 b{font-size:17.5px;line-height:1.2}.b17 p{font-size:16px;line-height:1.22;background:#fff;border-radius:8px;height:83px;align-content:center;padding:0 10px}.h17{background:var(--om);height:100%;display:flex;align-items:center;padding:0 14px;font-size:16.5px;line-height:1.24;color:var(--n);font-weight:500}
.s14{display:grid;grid-template-columns:1.12fr 1fr;grid-template-rows:112px 1fr;gap:14px}.h14{grid-column:1/3;background:var(--n);color:#fff;border-radius:14px;display:flex;align-items:center;gap:22px;padding:0 28px}.h14 i{width:68px;height:68px;border-radius:50%;background:var(--o);display:flex;align-items:center;justify-content:center;font-size:36px}.h14 span{display:block;font-size:19px;color:#F8C9A4;font-weight:700}.h14 b{font-size:52px;line-height:1.05}.h14 em{margin-left:auto;max-width:640px;font-size:18px;color:#D5DCE4;text-align:right}.sj{margin-bottom:10px;padding:0 4px}.sj b{font-size:22px;color:var(--n);display:block}.sj span{font-size:17px}.tr14{flex:1;display:flex;gap:5px}.kc{display:flex;flex-direction:column;gap:5px}.kd2{display:flex;gap:5px}.tm{border-radius:10px;color:#fff;padding:14px;display:flex;flex-direction:column;justify-content:center;gap:2px;min-width:0;flex-basis:0}.tm svg{font-size:40px;margin-bottom:6px}.tm b{font-size:22px;line-height:1.15}.tm strong{font-size:27px;line-height:1.15}.tm span{font-size:22px}.kd2 .tm{padding:8px}.kd2 svg{display:none}.kd2 b{font-size:15px}.kd2 strong{font-size:15px}.kd2 span{font-size:16px}.kc>.tm strong{font-size:24px}
.bk{flex:1;display:grid;grid-template-columns:160px 1fr 62px;grid-auto-rows:1fr;align-items:center;gap:0 14px;background:#fff;border-radius:12px;padding:6px 18px}.bk span{font-size:19px;font-weight:500;color:var(--n)}.bk div{height:30px;background:#EDF0F4;border-radius:6px;overflow:hidden}.bk i{display:block;height:100%}.bk b{font-size:22px;text-align:right;color:var(--n)}
.s15{display:grid;grid-template-columns:352px 1fr;gap:14px}.kl15{display:flex;flex-direction:column;gap:10px}.kl15 .dn b{font-size:43px}.kg{flex:1;border-radius:14px;display:flex;align-items:center;gap:18px;padding:0 20px}.kg i{width:52px;height:52px;border-radius:50%;color:#fff;font-size:28px;display:flex;align-items:center;justify-content:center}.kg span{display:block;font-size:18px;font-weight:500}.kg b{font-size:37px;line-height:1.05;color:var(--n)}.fs{display:grid;grid-template-columns:1fr 1fr;gap:10px}.fs>div{background:#EAF1F8;border-radius:12px;padding:9px 12px;display:grid;grid-template-columns:34px 1fr;align-items:center;gap:0 8px}.fs i{font-size:30px;color:var(--b);display:flex}.fs b{font-size:26px;line-height:1.1;color:var(--n)}.fs span{grid-column:1/3;font-size:15.5px}
.ka15{display:flex;flex-direction:column;gap:12px;min-height:0}.ka15 .pt{flex:none;height:304px;padding:10px 14px}.ka15 .jp .lg{margin-left:auto}.ka15 .kt{flex:1}.bs15 td{font-size:18px}.bs15 td.lk{white-space:nowrap}.bs15 td:nth-child(3){width:280px!important}.bs15 .bl u{height:17px;border-radius:5px}.tb7{font-weight:700;color:var(--n)}
.s16{display:grid;grid-template-columns:1fr 436px;grid-template-rows:118px 1fr;gap:14px}.kr16{grid-column:1/3;display:grid;grid-template-columns:.95fr 1fr 1.25fr 1.2fr;gap:12px}.kp{background:var(--t);border-radius:14px;display:flex;align-items:center;gap:14px;padding:0 18px}.kp i{width:52px;height:52px;border-radius:50%;background:var(--n);color:#fff;font-size:28px;display:flex;align-items:center;justify-content:center;flex:none}.kp span{display:block;font-size:16.5px;font-weight:500}.kp b{font-size:32px;line-height:1.1;color:var(--n);white-space:nowrap}.kp em{display:block;font-size:16px;line-height:1.2}.kp.nv{background:var(--n)}.kp.nv span{color:#F8C9A4}.kp.nv b{color:#fff}.kp.nv i,.kp.or i{background:var(--o)}.kp.or{background:var(--om)}.kp.or b{color:#C25200}.kp.ix{flex-direction:column;align-items:stretch;justify-content:center;gap:7px}.ix>div{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.ix u{text-decoration:none;background:#fff;border-radius:9px;padding:7px 9px;font-size:15px;white-space:nowrap}.ix u b{display:block;font-size:20px}.t16 td{font-size:18px}.t16 td.a{color:#55606E}.t16 .bl b{min-width:62px}.s16 .lg.kj b{width:100%;text-align:center;color:var(--n);font-size:16px}
.s19{display:grid;grid-template-columns:490px 1fr;grid-template-rows:250px 1fr 104px;gap:12px}.st19{grid-row:1/3;gap:8px;padding:12px}.st19 .hb{margin:0}.st19 span{display:block;font-weight:700;font-size:17px;color:#C25200}.st19 p{font-size:18px;line-height:1.28}
.a19{flex:1;background:#fff;border-radius:12px;padding:8px 14px;display:flex;gap:12px;align-items:center}.a19>i{width:46px;height:46px;border-radius:50%;background:var(--o);color:#fff;font-size:29px;display:flex;align-items:center;justify-content:center;flex:none}.a19 p b{color:#B34700}
.b19{background:#fff;border-radius:12px;padding:10px 16px}.b19>div{display:grid;grid-template-columns:1fr 1.25fr;gap:8px;margin-top:8px}.b19>div p{background:var(--t);border-radius:9px;padding:6px 10px;display:flex;align-items:center;gap:10px;font-size:17px;color:var(--n)}.b19>div p i{width:32px;height:32px;border-radius:50%;background:var(--b);color:#fff;font-size:18px;display:flex;align-items:center;justify-content:center;flex:none}
.c19{background:var(--om)}.c19>div{display:flex;flex-wrap:wrap;gap:6px}.c19 em{background:var(--n);color:#fff;font-weight:700;font-size:15.5px;border-radius:99px;padding:4px 12px;white-space:nowrap}.c19>p{margin-top:9px}.c19>p b{color:#B34700}
.g3r{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.g3r>div{background:#fff;border-radius:10px;padding:12px 16px;display:grid;grid-template-columns:44px 1fr;gap:6px 12px;align-content:start;align-items:center}.g3r>div>i,.g3r u{width:44px;height:44px;border-radius:50%;background:#A3271B;color:#fff;font-size:24px;display:flex;align-items:center;justify-content:center;text-decoration:none;font-weight:700}.g3r u.c1{background:var(--n)}.g3r u.c2{background:var(--b)}.g3r u.c3{background:var(--o)}.g3r b{font-size:18px;line-height:1.2;color:var(--n)}.g3r p{grid-column:1/3;font-size:17px;line-height:1.3}.ri{background:#F8DDD9;padding:12px}.op{padding:12px}
.is19{grid-column:1/3;background:var(--om);border-radius:14px;display:grid;grid-template-columns:230px 1.15fr 1fr;gap:26px;align-items:center;padding:0 24px}.is19 h4{margin:0;display:flex;align-items:center;gap:12px;font-size:23px;color:#C25200}.is19 h4 svg{font-size:36px}.is19 b{font-size:19px;color:var(--n)}.is19 p{font-size:17.5px}
'''
html = (DI / 'gambar.html').read_text(encoding='utf-8')
sim = '\n'.join(dict((m.group(1), m.group(0)) for m in re.finditer(r'<symbol[^>]*id="i-([a-z0-9-]+)".*?</symbol>', html, re.S) if m.group(1) != 'ibadah').values())
sim += '<symbol id="i-ibadah" viewBox="0 0 24 24"><path d="M12 2v3M5 21v-8c0-3 3-4 7-8 4 4 7 5 7 8v8M3 21h18M10 21v-4a2 2 0 0 1 4 0v4"/></symbol>'
FONT = ''.join(f"@font-face{{font-family:Roboto;src:url({{{k}}});font-weight:{w}}}" for k, w in (('FR', 400), ('FM', 500), ('FB', 700)))
isi = '\n'.join(F.values())
(DI / 'gambar.html').write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Diagram paparan RTM</title><style>{FONT}{CSS}</style></head><body><svg width="0" height="0" style="position:absolute">{sim}{{IKON}}</svg>\n{isi}\n</body></html>', encoding='utf-8')
ada = set(re.findall(r'id="i-([a-z0-9-]+)"', sim + (DI / '_ikon.html').read_text(encoding='utf-8')))
print('ikon hilang', set(re.findall(r'href="#i-([a-z0-9-]+)"', isi)) - ada, '| diagram', len(F))
