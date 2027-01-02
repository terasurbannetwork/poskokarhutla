"""Bangun ulang Bahan RTM Desember (Deputi RR, 30 Des 2026) di atas desain aslinya: angka diperbaiki, gambar tabel/peta jadi objek native.
Jalankan: python buat.py  -> ../Revisi 1/Bahan RTM Desember.pptx"""
import copy, json, os, re, sys
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(H, *['..'] * 5))
P = Presentation(os.path.join(H, '..', 'masukan', 'Bahan RTM Desember.pptx')); S = [None, *P.slides]

def semua(sh):
    for x in sh:
        yield x
        if x.shape_type == 6: yield from semua(x.shapes)
def bentuk(n, i, k=0): return [x for x in semua(S[n].shapes) if x.shape_id == i][k]
def par(p, lama, baru):
    """ganti teks lintas run, format run tempat teks lama mulai dipertahankan"""
    R = p.runs; t = ''.join(r.text for r in R); a = t.find(lama)
    if a < 0: return False
    b = a + len(lama); pos = 0; taruh = False
    for r in R:
        s, e = pos, pos + len(r.text); pos = e
        if e <= a or s >= b: continue
        ki, ka = r.text[:max(0, a - s)], r.text[b - s:] if e > b else ''
        r.text = ki + ('' if taruh else baru) + ka; taruh = True
    return True
def ganti(n, lama, baru, i=None, kali=1):
    c = 0
    for x in semua(S[n].shapes):
        if i is not None and x.shape_id != i: continue
        pp = list(x.text_frame.paragraphs) if x.has_text_frame else [p for r in x.table.rows for q in r.cells for p in q.text_frame.paragraphs] if getattr(x, 'has_table', False) and x.has_table else []
        for p in pp:
            if par(p, lama, baru): c += 1
    assert c == kali, (n, lama, c)
def isi(n, i, j, *bagian):
    """isi ulang paragraf j: bagian ke-k memakai format run contoh (tebal lalu biasa)"""
    p = bentuk(n, i).text_frame.paragraphs[j]; R = p.runs
    tb = next((r for r in R if r.font.bold), R[0]); bs = next((r for r in reversed(R) if not r.font.bold), R[-1])
    c = [copy.deepcopy((tb if k == 0 and len(bagian) > 1 else bs)._r) for k in range(len(bagian))]
    if len(bagian) == 1: c = [copy.deepcopy(R[0]._r)]
    akhir = p._p.find(qn('a:endParaRPr'))
    for r in R: p._p.remove(r._r)
    for e, t in zip(c, bagian):
        e.find(qn('a:t')).text = t
        akhir.addprevious(e) if akhir is not None else p._p.append(e)
def hapus(n, *ids):
    for i in ids: x = bentuk(n, i); x._element.getparent().remove(x._element)
def judul(n, t):
    p = bentuk(n, 8).text_frame.paragraphs; R = p[0].runs; R[0].text = t
    for r in R[1:]: r._r.getparent().remove(r._r)
    for b in p[0]._p.findall(qn('a:br')): p[0]._p.remove(b)
    for q in p[1:]: q._p.getparent().remove(q._p)
W = lambda h: RGBColor.from_string(h)
def kotak(n, x, y, w, h, isi_=None, garis=None, bentuk_=MSO_SHAPE.RECTANGLE, tebal=.75):
    s = S[n].shapes.add_shape(bentuk_, Pt(x), Pt(y), Pt(w), Pt(h)); s.shadow.inherit = False
    s.fill.solid() if isi_ else s.fill.background()
    if isi_: s.fill.fore_color.rgb = W(isi_)
    if garis: s.line.color.rgb = W(garis); s.line.width = Pt(tebal)
    else: s.line.fill.background()
    return s
def tulis(tf, runs, pt, rata=PP_ALIGN.LEFT, tengah=True, baru=False):
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.word_wrap = True
    if tengah: tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.add_paragraph() if baru else tf.paragraphs[0]; p.alignment = rata
    for t, w, b in runs:
        r = p.add_run(); r.text = t; r.font.size = Pt(pt); r.font.bold = b; r.font.name = 'Roboto'; r.font.color.rgb = W(w)
def teks(n, x, y, w, h, runs, pt, rata=PP_ALIGN.LEFT):
    s = S[n].shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h)); tulis(s.text_frame, runs, pt, rata); return s
def jalur(n, titik, warna, tebal=1.5, putus=None, panah=False):
    f = S[n].shapes.build_freeform(int(titik[0][0] * 100), int(titik[0][1] * 100), scale=127.0)
    f.add_line_segments([(int(a * 100), int(b * 100)) for a, b in titik[1:]], close=False); s = f.convert_to_shape(); s.shadow.inherit = False
    s.fill.background(); s.line.color.rgb = W(warna); s.line.width = Pt(tebal); ln = s.line._get_or_add_ln()
    if putus: etree.SubElement(ln, qn('a:prstDash')).set('val', putus)
    if panah: etree.SubElement(ln, qn('a:tailEnd')).set('type', 'triangle')
    return s
def pindah_sebelum(s, acuan): acuan._element.addprevious(s._element)
ID = lambda v: f'{v:,}'.replace(',', '.')
KM = lambda v, d=2: f'{v:,.{d}f}'.replace(',', '_').replace('.', ',').replace('_', '.')

# 1 sampul
ganti(1, 'Koodinasi', 'Koordinasi'); ganti(1, 'M.Si', 'M.Si.')
# 3 kebutuhan: judul memisahkan jitupasna (Rp205 T) dari nilai Renduk (Rp100,16 T); panjang batang proporsional
PV = {'Aceh': 153.25, 'Sumut': 30.56, 'Sumbar': 21.45}
judul(3, 'KEBUTUHAN PEMULIHAN PASCABENCANA SIKLON SENYAR BERDASARKAN JITUPASNA')
for i, k in ((23, 'Sumut'), (30, 'Sumbar')): bentuk(3, i).width = int(bentuk(3, 17).width * PV[k] / PV['Aceh'])
ganti(3, 'dari total', 'dari total kebutuhan 3 provinsi', 25); ganti(3, 'dari total', 'dari total kebutuhan 3 provinsi', 32)
for i in (25, 32): bentuk(3, i).width = bentuk(3, 21).width
# 4
ganti(4, '000,-)', '000)')
# 5 anggaran stimulan
IDX = {'RB': 70, 'RS': 30, 'RR': 15}; A26 = {'RB': 5000, 'RS': 45085, 'RR': 76553}; A27 = {'RB': 32987, 'RS': 17309, 'RR': 125212}
N = lambda d: sum(d[k] * IDX[k] for k in d)   # juta rupiah
assert (sum(A26.values()), N(A26)) == (126638, 2850845) and (sum(A27.values()), N(A27)) == (175508, 4706540)
ganti(5, '75.553', '76.553'); ganti(5, '2,850 T', '2,85 T'); ganti(5, '1,352 T', '1,353 T', kali=2); ganti(5, '4,706 T', '4,707 T'); ganti(5, '519,270 M', '519,27 M')
ganti(5, '100% Fisik', '100% tersalur ke daerah'); ganti(5, 'Total Realisasi', 'Total Realisasi Penyaluran'); ganti(5, 'Total Serapan Anggaran TA 2026 : 100%', 'Penyaluran ke Daerah TA 2026: 100%')
ganti(5, 'tersalurkan', 'tersalur')
# 6 penyaluran RB per kab/kota: rupiah = unit x Rp70 juta
judul(6, 'PENYALURAN BANTUAN STIMULAN PEMBANGUNAN RUMAH RUSAK BERAT IN SITU/RELOKASI MANDIRI TA 2026')
ganti(6, '158 Unit (Rp 45,50 M)', '158 Unit (Rp 11,06 M)'); ganti(6, '300 Unit (Rp 22,10 M)', '300 Unit (Rp 21,00 M)'); ganti(6, '47 Unit (Rp 1,96 M)', '47 Unit (Rp 3,29 M)')
ganti(6, 'Aceh Barat: 48 Unit (Rp 3,36 M)', 'Kota Langsa: 49 Unit (Rp 3,43 M)', 90); ganti(6, 'Kota Langsa: 40 Unit (Rp 3,43 M)', 'Aceh Barat: 48 Unit (Rp 3,36 M)', 89)
ganti(6, 'Lokseumawe', 'Lhokseumawe'); ganti(6, 'Padang :', 'Padang:'); ganti(6, ' Aceh Tamiang', 'Aceh Tamiang'); ganti(6, ' Aceh Singkil', 'Aceh Singkil')
for i, nm in ((97, 'Padang:'), (95, 'Pariaman:'), (99, 'Binjai:'), (83, 'Padang Panjang:')): ganti(6, nm, 'Kota ' + nm, i)
for i in range(59, 69): bentuk(6, i).left += Pt(7)
for x in semua(S[6].shapes):
    if x.has_text_frame and ' Unit (Rp' in x.text_frame.text: x.text_frame.word_wrap = False
U = {}
for x in semua(S[6].shapes):
    if x.has_text_frame and (m := re.match(r'(.+): ([\d.]+) Unit \(Rp ([\d,]+) M\)$', x.text_frame.text)):
        u = int(m[2].replace('.', '')); assert abs(u * .07 - float(m[3].replace(',', '.'))) < .006, m[0]; U[m[1]] = u
assert sum(U.values()) == 5000 and len(U) == 33, (sum(U.values()), len(U))
hapus(6, 22)   # gambar panah: panah Aceh menunjuk kartu Sumatera Barat
ac = bentuk(6, 24)
for q in ([(219, 188), (333, 188), (339, 194), (339, 300), (345, 306), (670, 306)], '2FB5C4'), ([(217, 273), (306, 273), (312, 267), (312, 230), (318, 224), (388, 224)], 'E89A4B'):
    pindah_sebelum(jalur(6, q[0], q[1], 1.5, 'sysDot', True), ac)
# 7
judul(7, 'PROGRES PEMBANGUNAN RUMAH RUSAK BERAT IN SITU/RELOKASI MANDIRI')
kl = bentuk(7, 57).table.columns; kl[1].width += Pt(34); kl[2].width -= Pt(34)
ganti(7, 'Sumut', 'Sumatera Utara'); ganti(7, 'Sumbar', 'Sumatera Barat'); ganti(7, '(unit)', '(Unit)', kali=3)
# 8
ganti(8, 'KATEGORI RR & RS', 'KATEGORI RUSAK RINGAN DAN SEDANG'); ganti(8, 'tahap I .', 'tahap 1.'); ganti(8, 'mengakibatkan berpengaruh', 'berpengaruh')
ganti(8, 'baru disetujui', 'disetujui'); ganti(8, 'dari 60 juta menjadi 70 juta', 'dari Rp60 juta menjadi Rp70 juta'); ganti(8, 'nomor B-160', 'Nomor B-160')
ganti(8, 'Keputusan Menteri Dalam Negeri nomor', 'Keputusan Menteri Dalam Negeri Nomor'); ganti(8, 'Kepmendagri no.300.2.8-3444 tahun', 'Kepmendagri Nomor 300.2.8-3444 Tahun'); ganti(8, '2026 .', '2026.')
ganti(8, 'tersalurkan ke daerah di 3 Provinsi sebanyak 5.000 unit (350.000.000.000) .', 'tersalur ke daerah di 3 provinsi untuk 5.000 unit (Rp350.000.000.000).'); ganti(8, 'di 3 Provinsi masih', 'di 3 provinsi masih')
ganti(8, 'Ditunjuk PIC masing-masing Provinsi untuk memonitor dan melakukan pengawasan terkait pembangunan Huntap agar proses percepatan bisa terukur.', 'BNPB menunjuk PIC di tiap provinsi untuk memantau dan mengawasi pembangunan huntap agar percepatannya terukur.')
# 9 tabel rincian native
ganti(9, 'Pematangan, pembersihan, dan pengadaan lahan', 'Pengadaan dan penyiapan lahan serta konstruksi awal')
G, B, X = 'C6E0B4', 'DDEBF7', 'FBE5D6'; ST = '100% (Sudah Serah Terima)'
T9 = [('Aceh', 'Aceh Utara', 240, 500, [(100, 'Tahap 1', ST, '30 Juni 2026'), (80, 'Tahap 2 Fase A', ST, '31 Oktober 2026'), (50, 'Tahap 3', 'Pematangan Lahan', '31 Maret 2027'), (60, 'Tahap 2 Fase B', ST, '31 Oktober 2026'), (48, 'Tahap 2 Fase B', '72%', '31 Desember 2026'), (72, 'Tahap 3', 'Pematangan Lahan', '31 Maret 2027'), (90, 'Tahap 3', '2%', '28 Februari 2027')]),
      ('Aceh', 'Aceh Tamiang', 500, 500, [(108, 'Tahap 1 Fase A', ST, '30 Juni 2026'), (75, 'Tahap 1 Fase B', ST, '31 Agustus 2026'), (317, 'Tahap 2', ST, '22 November 2026')]),
      ('Sumatera Utara', 'Tapanuli Selatan', 345, 441, [(120, 'Tahap 1 Fase A', ST, '27 Maret 2026'), (107, 'Tahap 1 Fase B', ST, '26 April 2026'), (118, 'Tahap 2 Fase A', ST, '24 Oktober 2026'), (96, 'Tahap 2 Fase B', '28%', '31 Desember 2026')]),
      ('Sumatera Utara', 'Tapanuli Utara', 103, 103, [(68, 'Tahap 1 Fase A', ST, '22 Mei 2026'), (35, 'Tahap 1 Fase B', ST, '30 Juni 2026')]),
      ('Sumatera Utara', 'Sibolga', 200, 200, [(114, 'Tahap 1 Fase A', ST, '30 Mei 2026'), (86, 'Tahap 1 Fase B', ST, '29 November 2026')]),
      ('Sumatera Utara', 'Tapanuli Tengah', 118, 118, [(118, 'Tahap 1', ST, '30 Juni 2026')]),
      ('Sumatera Utara', 'Padangsidimpuan', 0, 241, [(38, 'Tahap 1 Fase A', '56%', '31 Desember 2026'), (203, 'Tahap 1 Fase B', 'Pembersihan Lahan dan Persiapan Konstruksi', 'Februari 2027')]),
      ('Sumatera Barat', 'Padang', 81, 340, [(39, 'Tahap 1 Fase 1A-I', ST, '8 September 2026'), (42, 'Tahap 1 Fase 1A-II', '100%', '13 Desember 2026'), (57, 'Tahap 1 Fase 1B', '38%', '31 Desember 2026'), (202, 'Tahap 2', 'Pematangan Lahan', 'Bertahap s.d. 31 Maret 2027')]),
      ('Sumatera Barat', 'Agam', 0, 160, [(160, 'Tahap 1', 'Proses Pengadaan Lahan', 'Bertahap s.d. 31 Maret 2027')])]
BR = [(p, l, *r) for p, l, s, t, rr in T9 for r in rr]
for p, l, s, t, rr in T9: assert sum(r[0] for r in rr) == t and sum(r[0] for r in rr if r[2].startswith('100%')) == s, l
sel = sum(r[2] for r in BR if r[4].startswith('100%')); des = sum(r[2] for r in BR if not r[4].startswith('100%') and r[5] == '31 Desember 2026'); assert (sel, des, sum(r[2] for r in BR) - sel - des) == (1587, 239, 777)
hapus(9, 17); KW = [76, 122, 58, 84, 170, 117]
gf = S[9].shapes.add_table(len(BR) + 1, 6, Pt(319), Pt(206), Pt(sum(KW)), Pt(9.65 * (len(BR) + 1))); tb = gf.table; gf.name = 'Tabel rincian huntap CSR'
gf._element.graphic.graphicData.tbl.tblPr.attrib.clear(); [e.getparent().remove(e) for e in list(gf._element.graphic.graphicData.tbl.tblPr)]
for i, w in enumerate(KW): tb.columns[i].width = Pt(w)
for r in tb.rows: r.height = Pt(9.65)
def sel9(r, c, runs, latar, rata, pt=7):
    q = tb.cell(r, c); q.fill.solid(); q.fill.fore_color.rgb = W(latar); q.vertical_anchor = MSO_ANCHOR.MIDDLE; tulis(q.text_frame, runs, pt, rata)
    q.margin_left = q.margin_right = Pt(3); q.margin_top = q.margin_bottom = 0
def tepi(r, c):
    pr = tb.cell(r, c)._tc.get_or_add_tcPr()
    for k, t in enumerate(('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB')):
        ln = etree.Element(qn(t)); ln.set('w', '6350'); f = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(f, qn('a:srgbClr')).set('val', '404040'); pr.insert(k, ln)
C, L = PP_ALIGN.CENTER, PP_ALIGN.LEFT
for c, t in enumerate(['PROVINSI', 'LOKASI (SELESAI/TOTAL)', 'JUMLAH UNIT', 'TAHAP', 'PROGRES RATA-RATA', 'TARGET SELESAI KONSTRUKSI']): sel9(0, c, [(t, 'FFFFFF', True)], '0B4F60', C, 6.5)
LT = {'Aceh': B, 'Sumatera Utara': 'F2F2F2', 'Sumatera Barat': X}
for i, (p, l, u, th, pg, tg) in enumerate(BR, 1):
    ok = pg.startswith('100%'); lahan = tg.endswith('2027'); w = 'C00000' if lahan else '1A1A1A'; lt = G if ok else LT[p]
    for c, t, ra in ((2, str(u), C), (3, th, L), (4, pg, L), (5, tg, C)): sel9(i, c, [(t, w, ok)], lt, ra)
i = 1; ip = {}
for p, l, s, t, rr in T9:
    a, b = tb.cell(i, 1), tb.cell(i + len(rr) - 1, 1)
    sel9(i, 1, [(f'{l} ({s}/{t} Unit)', '1A1A1A', s == t)], LT[p], L)
    if len(rr) > 1: a.merge(b)
    a.vertical_anchor = MSO_ANCHOR.TOP
    q = ip.setdefault(p, [i, i, 0, 0]); q[1] = i + len(rr) - 1; q[2] += s; q[3] += t; i += len(rr)
for p, (a, b, s, t) in ip.items():
    sel9(a, 0, [(p, '1A1A1A', True)], LT[p], L); tf = tb.cell(a, 0).text_frame
    tulis(tf, [(ID(t) + ' Unit', '1A1A1A', True)], 7, L, baru=True); tulis(tf, [(f'selesai {ID(s)} unit', 'C00000', True)], 7, L, baru=True)
    tb.cell(a, 0).merge(tb.cell(b, 0)); tb.cell(a, 0).vertical_anchor = MSO_ANCHOR.TOP; tb.cell(a, 0).margin_left = Pt(3)
for r in range(len(BR) + 1):
    for c in range(6): tepi(r, c)
# 10 hibah RR: judul kolom, lingkaran provinsi, daerah dobel, teks tersembunyi
H10 = {'Aceh': (4, 3, 2, 0), 'Sumut': (2, 1, 0, 1), 'Sumbar': (4, 2, 2, 1)}
assert [sum(c) for c in zip(*H10.values())] == [10, 6, 4, 2] and [sum(v) for v in H10.values()] == [9, 4, 9]
ganti(10, 'Telaah', 'Masuk', 70); ganti(10, 'Telaah', 'Telah', 69); ganti(10, '9', '4', 65); ganti(10, '4', '9', 66)
hapus(10, 32, 33, 54, 56, 57, 58, 59, 60, 61, 62, 39)
d = copy.deepcopy(bentuk(10, 64)._element); bentuk(10, 64)._element.addnext(d); s = [x for x in S[10].shapes if x._element is d][0]; s.left, s.top = Pt(765), Pt(311); d.nvSpPr.cNvPr.set('id', '164')
b = bentuk(10, 73); ganti(10, ' Tinggi                 ', ' Tinggi', 73); b.left, b.width = Pt(826), Pt(84); b.text_frame.paragraphs[0].alignment = C
kotak(10, 598, 471, 325, 29, 'FFFFFF')
# 11
ganti(11, 'Pengklokasian', 'Pengalokasian'); ganti(11, 'Peninggangan', 'Penanggulangan'); ganti(11, 'KEMBALI', 'kembali')
ganti(11, 'Terdapat 19 Pemda yang tertunda atau mengalami pembatalan alokasi Hibah RR TA 2026.', 'Alokasi Hibah RR TA 2026 untuk 19 pemerintah daerah tertunda atau batal.')
ganti(11, 'RTL :', 'Rencana tindak lanjut:'); ganti(11, 'mengusulkan kembali ke Kementerian Keuangan terhadap 19 daerah tersebut di tahun 2027', 'mengusulkan kembali 19 daerah tersebut ke Kementerian Keuangan pada tahun 2027')
# 12, 17
ganti(12, 'dilapangan?', 'di lapangan.'); ganti(12, ' ?', '.', kali=3); ganti(12, 'Stimulan RR 2027', 'Stimulan Rumah 2027')
ganti(17, ' ?', '.', kali=6); ganti(17, 'coordinator', 'koordinator'); ganti(17, 'Prioritisasi', 'Pengutamaan')
# 14 sektor: persen dari angka, luas kotak proporsional
judul(14, 'REKAPITULASI KEBUTUHAN JITUPASNA DAN PROPORSI PER SEKTOR'); ganti(14, ' (Treemap)', '')
SK = {'Sosial': 5.17, 'Perumahan': 4.34, 'Infrastruktur': 2.16, 'Lintas': .62, 'Ekonomi': .46}; tot = sum(SK.values()); assert abs(tot - 12.76) < .03
KB = [5.12, 2.20, 2.19, 1.07, .91, .66, .59]; assert abs(sum(KB) - 12.76) < .04
for k, l in (('Sosial', '40'), ('Perumahan', '34'), ('Infrastruktur', '17'), ('Lintas', '5'), ('Ekonomi', '4')):
    ganti(14, f'({l}%)', f'({KM(SK[k] / 12.76 * 100, 1)}%)')
x0, y0, lw, th_, g = 34, 271, 432, 224, 2; ka = SK['Infrastruktur'] + SK['Lintas'] + SK['Ekonomi']; w1 = lw * SK['Sosial'] / tot; w2 = lw * SK['Perumahan'] / tot; w3 = lw - w1 - w2; h1 = th_ * SK['Infrastruktur'] / ka; w4 = w3 * SK['Lintas'] / (SK['Lintas'] + SK['Ekonomi'])
for kt, tx, x, y, w, h, wr in ((113, 115, x0, y0, w1, th_, 'E0361E'), (117, 119, x0 + w1, y0, w2, th_, '0B2447'), (121, 123, x0 + w1 + w2, y0, w3, h1, '2C6F9B'), (125, 127, x0 + w1 + w2, y0 + h1, w4, th_ - h1, '63A9CC'), (129, 131, x0 + w1 + w2 + w4, y0 + h1, w3 - w4, th_ - h1, 'E6ECF6')):
    k, t = bentuk(14, kt), bentuk(14, tx); sp = k._element.spPr
    for e in list(sp):
        if e.tag in (qn('a:custGeom'), qn('a:blipFill'), qn('a:solidFill')): sp.remove(e)
    pg = etree.SubElement(sp, qn('a:prstGeom')); pg.set('prst', 'rect'); etree.SubElement(pg, qn('a:avLst')); sp.remove(pg); sp.find(qn('a:xfrm')).addnext(pg)
    f = etree.Element(qn('a:solidFill')); etree.SubElement(f, qn('a:srgbClr')).set('val', wr); pg.addnext(f)
    k.left, k.top, k.width, k.height = Pt(x + g / 2), Pt(y + g / 2), Pt(w - g), Pt(h - g); t.left, t.width = Pt(x + 1), Pt(w - 2); t.top = Pt(y + h / 2) - t.height // 2
    t.text_frame.margin_left = t.text_frame.margin_right = 0
    for p in t.text_frame.paragraphs: p.alignment = C
# 15 kerusakan: peta Flores dan matriks native
R15 = {'Manggarai': (2423, 6431, 8362), 'Manggarai Timur': (2648, 4173, 7921), 'Ngada': (268, 1665, 6960), 'Manggarai Barat': (488, 1589, 4580), 'Nagekeo': (319, 939, 2392), 'Ende': (55, 643, 1328), 'Sikka': (152, 372, 531)}
assert [sum(c) for c in zip(*R15.values())] == [6353, 15812, 32074]
hapus(15, 4, 36, 37, 38, 39, 40, 41, 42, 43, 44, 49, 50)
ac = bentuk(15, 14); taruh = lambda s: pindah_sebelum(s, ac)
taruh(kotak(15, 214, 115, 729, 296, 'FFFFFF'))
WR = dict(zip(R15, ('E2502A', 'E2502A', 'F7A07D', '4F8FC7', '7FB2E0', '9CC5EA', 'BBD9F2'))); K = 81.; X0, Y0 = 118.9, -7.55
px = lambda lo, la: (219 + (lo - X0) * K, 133 + (Y0 - la) * K)
def luas(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) / 2
def pusat(r):
    A = luas(r) * 6; return [sum((a[i] + b[i]) * (a[0] * b[1] - b[0] * a[1]) for a, b in zip(r, r[1:])) / A for i in (0, 1)]
def cincin(q): return [p[0] for p in (q['coordinates'] if q['type'] == 'MultiPolygon' else [q['coordinates']])]
GJ = {f['properties']['kab']: cincin(f['geometry']) for f in json.load(open(os.path.join(REPO, 'public/geo/kabupaten/53.json'), encoding='utf8'))['features']}
def peta(nm, w, g_='FFFFFF'):
    pp = [q for q in GJ[nm] if abs(luas(q)) > .0006]; f = None
    for q in pp:
        t = [tuple(int(v * 100) for v in px(*c[:2])) for c in q]
        if f is None: f = S[15].shapes.build_freeform(*t[0], scale=127.0)
        else: f.move_to(*t[0])
        f.add_line_segments(t[1:], close=True)
    s = f.convert_to_shape(); s.name = 'Peta ' + nm; s.shadow.inherit = False; s.fill.solid(); s.fill.fore_color.rgb = W(w); s.line.color.rgb = W(g_); s.line.width = Pt(.75); taruh(s)
for nm in ('Sumba Barat Daya', 'Sumba Barat', 'Sumba Tengah', 'Sumba Timur', 'Flores Timur'): peta(nm, 'E4E9F2', 'A9B4C6')
for nm in R15: peta(nm, WR[nm])
for k, (nm, v) in enumerate(R15.items(), 1):
    x, y = px(*pusat(max(GJ[nm], key=lambda z: abs(luas(z)))))
    atas = nm in ('Manggarai', 'Ngada', 'Ende'); dua = nm in ('Manggarai Barat', 'Manggarai Timur')
    yl = 158 if atas else 252; taruh(jalur(15, [(x, y), (x, yl + (13 if atas else 0))], '1F3352', .75))
    taruh(teks(15, x - (43 if nm == 'Manggarai Barat' else 34), yl, 68, 24 if dua else 12, [(nm, '1F2A3A', False)], 10, C))
    def bulat(cx, cy):
        s = kotak(15, cx - 7, cy - 7, 14, 14, '12263F', 'FFFFFF', MSO_SHAPE.OVAL); tulis(s.text_frame, [(str(k), 'FFFFFF', True)], 8, C); s.text_frame.word_wrap = False; taruh(s)
    bulat(x, y); yr = 140 + k * 34.5; bulat(577, yr)
    taruh(teks(15, 590, yr - 8, 348, 16, [(f'{nm}: {ID(sum(v))}', '111111', True), (' unit (', '111111', False), (f'RB: {ID(v[0])}', 'C0341D', False), (f' | RS: {ID(v[1])} | RR: {ID(v[2])})', '111111', False)], 11.5))
    if k < 7: taruh(jalur(15, [(570, yr + 17), (928, yr + 17)], 'C9CFE0', .75))
taruh(teks(15, 570, 130, 200, 18, [('MATRIKS SEBARAN KERUSAKAN', '111111', True)], 12.5)); taruh(jalur(15, [(765, 139), (928, 139)], 'A9B9D6', .75))
xl = 352
for w, t, lb in (('E2502A', 'di atas 10.000 unit', 0), ('F7A07D', '7.000–10.000 unit', 0), ('4F8FC7', 'di bawah 7.000 unit', 0)):
    y = 330 + [*('E2502A', 'F7A07D', '4F8FC7')].index(w) * 15; taruh(kotak(15, 420, y, 10, 10, w)); taruh(teks(15, 435, y - 2, 110, 14, [(t, '3A4656', False)], 9.5))
taruh(teks(15, 420, 312, 130, 14, [('Jumlah rumah rusak', '3A4656', True)], 9.5))
# 16 usulan stimulan NTT
judul(16, 'USULAN BANTUAN STIMULAN RUMAH RUSAK PASCABENCANA GEMPA FLORES')
ganti(16, '1.274 Unit', '1.714 Unit', 303); ganti(16, '5.487', '5.484', 307); ganti(16, '1.714 Unit (Rp 51,42 M)', '1.589 Unit (Rp 47,67 M)', 315); ganti(16, 'Rp 28,33 M', 'Rp 22,33 M', 265)
ganti(16, '28.699', '28.669', 189); ganti(16, 'Naga', 'Ngada', 215); ganti(16, '708,20 Miliar', '708,20 M', 357)
isi(16, 235, 0, f'Total Rumah Diusulkan ({KM(28669 / 54239 * 100, 1)}% dari 54.239 rumah rusak)'); bentuk(16, 235).width = Pt(298)
isi(16, 247, 0, 'Kabupaten yang Sudah Mengusulkan'); bentuk(16, 247).width = Pt(290); isi(16, 191, 0, '7 dari 7 Kabupaten'); bentuk(16, 191).width = Pt(290)
isi(16, 193, 0, 'Dokumen usulan sudah masuk ke Direktorat RR Perumahan'); ganti(16, '*Indeks', 'Indeks'); ganti(16, 'RS (Rp30 Juta', 'RS (Rp30 juta') if 'RS (Rp30 Juta' in bentuk(16, 249).text_frame.text else None
for _ in range(3): [par(p, 'Juta/unit', 'juta/unit') for p in bentuk(16, 249).text_frame.paragraphs]
bentuk(16, 8).height = Pt(60.6)
KOL = [('RB', 1), ('RS', 2), ('RR', 3)]; j = {'RB': 0, 'RS': 0, 'RR': 0}; J = 0
for a in (263, 275, 287, 299, 311, 323, 335):
    v = [bentuk(16, a + 2 * k).text_frame.text.strip() for k in range(6)]; n = 0; rp = 0
    for (kk, k) in KOL:
        m = re.match(r'([\d.]+) Unit \(Rp ([\d,]+) M\)', v[k]); u = int(m[1].replace('.', '')); assert abs(u * IDX[kk] / 1000 - float(m[2].replace(',', '.'))) <= .0051, v
        n += u; rp += u * IDX[kk] / 1000; j[kk] += u
    assert int(v[4].split()[0].replace('.', '')) == n and abs(float(v[5].split()[1].replace(',', '.')) - rp) <= .0051, (v, n, rp); J += rp
assert j == {'RB': 2948, 'RS': 7735, 'RR': 17986} and abs(J - 708.2) < .01, (j, J)
for a, c in [(263 + 2 * k, 287 + 2 * k) for k in range(6)] + [(275 + 2 * k, 287 + 2 * k) for k in range(6)]:   # dua baris pertama tebal tanpa alasan
    r = bentuk(16, c).text_frame.paragraphs[0].runs[0]._r.find(qn('a:rPr'))
    for q in bentuk(16, a).text_frame.paragraphs[0].runs:
        o = q._r.find(qn('a:rPr')); n_ = copy.deepcopy(r); q._r.replace(o, n_)
kotak(16, 671, 181, 8, 8, 'CF6355', None, MSO_SHAPE.OVAL)
# 18, 19 Lewotobi
ganti(18, 'PROGRES PEMULIHAN LEWOTOBI', 'PROGRES PEMULIHAN PASCABENCANA ERUPSI GUNUNG LEWOTOBI LAKI-LAKI')
judul(19, 'KEPASTIAN PEMBIAYAAN HUNIAN TETAP PENYINTAS ERUPSI GUNUNG LEWOTOBI LAKI-LAKI')
bentuk(19, 8).height = Pt(60.6); k = bentuk(18, 32).text_frame; k.margin_left = k.margin_right = Pt(130)
isi(19, 9, 0, '1. Status Pelaksanaan & Kebutuhan Biaya')
isi(19, 9, 1, 'Status: ', 'Pembangunan huntap bagi penyintas erupsi Gunung Lewotobi Laki-laki di Kabupaten Flores Timur memerlukan keputusan RTM mengenai sumber pembiayaan sampai selesai.')
isi(19, 9, 2, 'Data yang Dilengkapi: ', 'Jumlah unit, lokasi, status kontrak, dan sisa kebutuhan biaya.')
isi(19, 9, 3, 'Tindak Lanjut: ', 'BNPB, Kementerian PKP, dan Pemerintah Kabupaten Flores Timur melengkapi data tersebut sebelum pembayaran.')
ganti(19, ' (mangkrak)', ''); ganti(19, ' (Untuk Verifikasi)', ''); ganti(19, 'Kem. PKP / PU', 'Kementerian PKP/PU'); ganti(19, 'Lewotobi', 'Lewotobi Laki-laki', 11); ganti(19, 'Lewotobi', 'Lewotobi Laki-laki', 17); ganti(19, 'sementara / lokasi', 'sementara atau lokasi')
# rapikan umum: "Rp 350" -> "Rp350"; slide kosong di belakang penutup dibuang
for s in S[1:]:
    for x in semua(s.shapes):
        if x.has_text_frame:
            for p in x.text_frame.paragraphs:
                while par(p, 'Rp ', 'Rp'): pass
L_ = P.slides._sldIdLst
for e in list(L_)[20:]: P.part.drop_rel(e.rId); L_.remove(e)
for s in list(P.slides):   # gambar yang tidak dipakai lagi ikut dibuang (gambar slide 15 memuat cap alat AI)
    xml = etree.tostring(s._element).decode()
    for rid, r in list(s.part.rels.items()):
        if r.reltype.endswith('/image') and f'"{rid}"' not in xml: s.part.drop_rel(rid)
P.core_properties.title = 'Percepatan Rehabilitasi dan Rekonstruksi Pascabencana Sumatera dan Nusa Tenggara Timur'
P.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'Revisi 1', 'Bahan RTM Desember.pptx'))
