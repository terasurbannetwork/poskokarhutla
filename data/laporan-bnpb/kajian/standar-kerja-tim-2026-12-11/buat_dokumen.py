"""Peta Proses Bisnis dan SOP Tim Ahli dan Tim Sus IT BNPB (draf 1, 11 Des 2026).

Pemilik 11 Des 2026: "Kan saya mau standarisasi, entah bikin SOP atau prosbis atau gimana, outputnya ya dokumen yang jelas";
"kerjaan kita tuh konsultan gitu ... tujuan utama kita identify problem -> make a solution"; paparan dan laporan = side quest.
Format mengikuti Permen PANRB 19/2018 (peta proses bisnis) dan Permen PANRB 35/2012 (SOP AP).
Angka kondisi awal dibaca dari hasil.json kajian kaizen-peta-permintaan-2026-12-11 (olah.py di sana).

    py -3.14 data/laporan-bnpb/kajian/standar-kerja-tim-2026-12-11/buat_dokumen.py
"""
import json
import os
import subprocess
import textwrap
from pathlib import Path

import docx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SINI = Path(__file__).resolve().parent
LAP = SINI.parent.parent
DATA = SINI.parent / 'kaizen-peta-permintaan-2026-12-11' / 'hasil.json'
LOGO_BNPB = LAP / 'insidental' / 'konflik-mimika-2026-12-05' / 'laporan-penanganan' / 'bahan' / 'logo-bnpb.png'
LOGO_KRIS = LAP / 'generator' / 'sampul' / 'media' / 'kris-logo.png'
NAMA = 'Peta Proses Bisnis dan SOP Tim Ahli dan Tim Sus IT BNPB 111226'
KELUAR = SINI / 'Revisi 1'
GAMBAR = SINI / 'gambar'
NAVY, ORANYE, ABU, TINTA, LATAR = '051C2C', 'D9600B', '6B7280', '1A1A1A', 'F3F5F8'
F = 'Roboto'
TANGGAL = '11 Desember 2026'

from matplotlib import font_manager as _fm
for _f in ('Roboto-Regular.ttf', 'Roboto-Bold.ttf'):   # tebal statis; versi variable tidak terbaca tebal oleh matplotlib
    if (Path('C:/Windows/Fonts') / _f).exists():
        _fm.fontManager.addfont(str(Path('C:/Windows/Fonts') / _f))
plt.rcParams['font.family'] = ['Roboto', 'DejaVu Sans']

# ---------------------------------------------------------------- angka kondisi awal
H = json.loads(DATA.read_text(encoding='utf-8'))
P = H['prompt']
KEL = {k['kelompok']: k for k in P['per_kelompok']}
P_CARI = KEL['Cari dan rumuskan masalah']['persen']
P_BANGUN = KEL['Bangun solusi']['persen']
P_SIDE = KEL['Side quest: paparan, laporan, surat']['persen']
PK = H['paket']
KAT = {k['kategori']: k for k in H['keluaran']['per_kategori']}
REV_HARIAN = KAT['Laporan harian kejadian bencana']['median_revisi']
REV_PAPARAN = KAT['Paparan pimpinan']['median_revisi']
REV_PAPARAN_MAKS = KAT['Paparan pimpinan']['maks_revisi']
LUAR_JAM = P['persen_luar_jam_kantor']
PAPARAN_LUAR = next(r for r in P['per_jenis'] if r['jenis'] == 'paparan')['persen_luar_jam']
DR = H['drive']
UNIT_KPOD = next(u for u in P['unit_internal'] if u['nama'].startswith('Penanganan Darurat'))['sesi']


def pr(x):
    return f'{x:.0f} persen'


# ---------------------------------------------------------------- bagan alir (gaya SOP AP: lajur pelaksana)
def bagan(berkas, jalur, langkah):
    """langkah: dict t (m mulai, k kegiatan, p putusan, s selesai), j indeks jalur, label,
    turun (label panah ke bawah dari putusan), cabang (label, nomor langkah tujuan atau teks keluar)."""
    n, L = len(langkah), len(jalur)
    W, NO, HEAD, RH, CH = 17.0, 0.8, 1.0, 1.28, 0.32
    loops = [(i, s['cabang'][1] - 1) for i, s in enumerate(langkah) if s.get('cabang') and isinstance(s['cabang'][1], int)]
    ada_keluar = any(s.get('cabang') and isinstance(s['cabang'][1], str) for s in langkah)
    kanal, isi = {}, []
    for a, b in sorted(loops, key=lambda x: abs(x[0] - x[1])):
        lo, hi = min(a, b), max(a, b)
        k = 0
        while any(kk == k and not (hi < l2 or lo > h2) for kk, l2, h2 in isi):
            k += 1
        kanal[(a, b)] = k
        isi.append((k, lo, hi))
    nk = (max(kanal.values()) + 1) if kanal else 0
    KANAN = 0.3 + nk * CH + (1.75 if ada_keluar else 0)
    lw = (W - NO - KANAN) / L
    Ht = HEAD + RH * n + 0.1
    sw, sh = min(lw - 0.3, 3.2), 0.84
    dw, dh = min(lw - 0.12, 3.3), 1.06
    xl = NO + L * lw

    fig = plt.figure(figsize=(W / 2.54, Ht / 2.54), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(Ht, 0); ax.axis('off')
    nv, gr = '#' + NAVY, '#B8C0CC'
    ax.add_patch(Rectangle((0, 0), xl, HEAD, fc=nv, ec=nv, lw=0.6))
    ax.text(NO / 2, HEAD / 2, 'No', ha='center', va='center', color='white', fontsize=7.5, fontweight='bold')
    for j, nm in enumerate(jalur):
        ax.text(NO + (j + .5) * lw, HEAD / 2, '\n'.join(textwrap.wrap(nm, max(8, int(lw / .15)))), ha='center', va='center',
                color='white', fontsize=7.3, fontweight='bold', linespacing=1.1)
        ax.add_patch(Rectangle((NO + j * lw, HEAD), lw, RH * n, fc='#' + LATAR if j % 2 else 'white', ec='none'))
    for x in [0, NO] + [NO + j * lw for j in range(1, L + 1)]:
        ax.plot([x, x], [HEAD, HEAD + RH * n], color=gr, lw=0.5)
    for i in range(n + 1):
        ax.plot([0, xl], [HEAD + RH * i] * 2, color=gr, lw=0.5)
    cy = [HEAD + RH * (i + .5) for i in range(n)]
    cx = [NO + (s['j'] + .5) * lw for s in langkah]

    def setw(i):
        return (dw / 2, dh / 2) if langkah[i]['t'] == 'p' else (sw / 2, sh / 2)

    for i, s in enumerate(langkah):
        ax.text(NO / 2, cy[i], str(i + 1), ha='center', va='center', fontsize=7.5, color='#' + TINTA)
        x, y = cx[i], cy[i]
        if s['t'] == 'p':
            ax.add_patch(Polygon([(x, y - dh / 2), (x + dw / 2, y), (x, y + dh / 2), (x - dw / 2, y)], closed=True,
                                 fc='white', ec=nv, lw=0.9))
            lebar = max(8, int(dw * .56 / .118))
            fs = 6.5
        else:
            gaya = f'round,pad=0,rounding_size={sh / 2}' if s['t'] in 'ms' else 'square,pad=0'
            ax.add_patch(FancyBboxPatch((x - sw / 2, y - sh / 2), sw, sh, boxstyle=gaya,
                                        fc=nv if s['t'] in 'ms' else 'white', ec=nv, lw=0.9))
            lebar = max(10, int((sw - .22) / .118))
            fs = 6.8
        ax.text(x, y, '\n'.join(textwrap.wrap(s['label'], lebar)), ha='center', va='center', fontsize=fs,
                color='white' if s['t'] in 'ms' else '#' + TINTA, linespacing=1.12,
                fontweight='bold' if s['t'] in 'ms' else 'normal')

    def panah(pts):
        for a, b in zip(pts[:-2], pts[1:-1]):
            ax.plot([a[0], b[0]], [a[1], b[1]], color=nv, lw=0.8, solid_capstyle='butt')
        ax.annotate('', xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle='-|>,head_length=0.32,head_width=0.16', lw=0.8, color=nv, shrinkA=0, shrinkB=0))

    def label(x, y, t, ha='left'):
        ax.text(x, y, t, ha=ha, va='center', fontsize=6.4, color='#' + ORANYE, fontweight='bold')

    for i, s in enumerate(langkah[:-1]):
        if s['t'] == 's':
            continue
        hw, hh = setw(i)
        hw2, hh2 = setw(i + 1)
        a, b = (cx[i], cy[i] + hh), (cx[i + 1], cy[i + 1] - hh2)
        if abs(cx[i] - cx[i + 1]) < 1e-6:
            panah([a, b])
        else:
            ym = (cy[i] + cy[i + 1]) / 2
            panah([a, (cx[i], ym), (cx[i + 1], ym), b])
        if s['t'] == 'p' and s.get('turun'):   # label di sisi yang tidak dilalui garis siku
            kanan = cx[i + 1] <= cx[i] + 1e-6
            label(cx[i] + (0.07 if kanan else -0.07), cy[i] + hh + 0.05, s['turun'], 'left' if kanan else 'right')
    for i, s in enumerate(langkah):
        if not s.get('cabang'):
            continue
        hw, hh = setw(i)
        teks, tuju = s['cabang']
        x0 = cx[i] + hw
        if isinstance(tuju, int):
            t = tuju - 1
            xc = xl + 0.25 + kanal[(i, t)] * CH
            hw2, _ = setw(t)
            panah([(x0, cy[i]), (xc, cy[i]), (xc, cy[t]), (cx[t] + hw2, cy[t])])
        else:
            xe = xl + 0.25 + nk * CH + 0.05
            panah([(x0, cy[i]), (xe, cy[i])])
            ax.add_patch(FancyBboxPatch((xe, cy[i] - 0.36), 1.6, 0.72, boxstyle='round,pad=0,rounding_size=0.12',
                                        fc='#' + LATAR, ec=nv, lw=0.8))
            ax.text(xe + 0.8, cy[i], '\n'.join(textwrap.wrap(tuju, 12)), ha='center', va='center', fontsize=6.6,
                    color='#' + TINTA, linespacing=1.1)
        label(x0 + 0.07, cy[i] - 0.14, teks)
    GAMBAR.mkdir(exist_ok=True)
    jalan = GAMBAR / berkas
    fig.savefig(jalan, dpi=220, facecolor='white')
    plt.close(fig)
    return jalan, Ht


def peta_proses():
    W, Ht = 17.0, 10.6
    fig = plt.figure(figsize=(W / 2.54, Ht / 2.54), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(Ht, 0); ax.axis('off')
    nv, lt = '#' + NAVY, '#' + LATAR

    def kotak(x, y, w, h, teks, isi='white', warna='#' + TINTA, fs=7, tebal=False, lebar=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.12', fc=isi, ec=nv, lw=0.8))
        ax.text(x + w / 2, y + h / 2, '\n'.join(textwrap.wrap(teks, lebar or max(10, int(w / .125)))), ha='center',
                va='center', fontsize=fs, color=warna, fontweight='bold' if tebal else 'normal', linespacing=1.15)

    # masukan dan keluaran
    for x, jud, isi in ((0.1, 'MASUKAN', ['Arahan Kepala BNPB', 'Permintaan unit BNPB dan BPBD', 'Temuan tim']),
                        (14.4, 'KELUARAN', ['Masalah unit yang terukur mengecil', 'Solusi yang dipegang unit',
                                            'Bahan pimpinan tepat waktu'])):
        ax.add_patch(FancyBboxPatch((x, 2.6), 2.5, 5.0, boxstyle='round,pad=0,rounding_size=0.12', fc=lt, ec=nv, lw=0.8))
        ax.text(x + 1.25, 3.1, jud, ha='center', va='center', fontsize=7.2, color=nv, fontweight='bold')
        for k, t in enumerate(isi):
            ax.text(x + 1.25, 4.15 + k * 1.2, '\n'.join(textwrap.wrap(t, 15)), ha='center', va='center', fontsize=6.6,
                    color='#' + TINTA, linespacing=1.1)
    for xa, xb in ((2.6, 3.0), (14.0, 14.4)):
        ax.annotate('', xy=(xb, 5.1), xytext=(xa, 5.1), arrowprops=dict(arrowstyle='-|>', lw=1.1, color=nv))
    # pita proses
    pita = [(0.15, 2.45, 'PROSES MANAJEMEN'), (2.75, 7.45, 'PROSES INTI'), (7.75, 10.45, 'PROSES PENDUKUNG')]
    for y0, y1, nm in pita:
        ax.add_patch(Rectangle((3.0, y0), 11.0, y1 - y0, fc=lt, ec='none'))
        ax.text(3.15, y0 + 0.28, nm, fontsize=7, color=nv, fontweight='bold', va='center')
    kotak(3.2, 0.65, 5.2, 1.6, 'PM-1  Penerimaan dan pengaturan tugas (SOP-01)')
    kotak(8.6, 0.65, 5.2, 1.6, 'PM-2  Evaluasi dan perbaikan berkelanjutan (SOP-04)')
    ax.text(8.5, 3.35, 'PI-1  Konsultansi penyelesaian masalah (SOP-02)', ha='center', va='center', fontsize=7.6,
            color=nv, fontweight='bold')
    tahap = [('Terima masalah', 'Satu pintu'), ('Amati di unit', 'Empathize'), ('Rumuskan masalah', 'Define'),
             ('Pilih langkah ESAD', 'Hapus dulu'), ('Bangun dan uji kecil', 'Kanban'), ('Serahkan dan ukur', 'Delegate, Check'),
             ('Jadikan standar', 'Kaizen')]
    x0, cw, gap, y, h = 3.15, 1.47, 0.06, 3.85, 2.0
    for i, (nm, tag) in enumerate(tahap):
        x = x0 + i * (cw + gap)
        tip = 0.28
        pts = [(x, y), (x + cw - tip, y), (x + cw, y + h / 2), (x + cw - tip, y + h), (x, y + h)]
        if i:
            pts.append((x + tip, y + h / 2))
        ax.add_patch(Polygon(pts, closed=True, fc=nv, ec='white', lw=0.8))
        ax.text(x + cw / 2 + (0.08 if i else -0.06), y + h / 2, f'{i + 1}\n' + '\n'.join(textwrap.wrap(nm, 10)),
                ha='center', va='center', fontsize=6.6, color='white', fontweight='bold', linespacing=1.12)
        ax.text(x + cw / 2, y + h + 0.32, tag, ha='center', va='center', fontsize=6.2, color='#' + ORANYE, fontweight='bold')
    for i, nm in enumerate(['PD-1  Paparan pimpinan (SOP-03)', 'PD-2  Laporan rutin', 'PD-3  Surat dan koordinasi',
                            'PD-4  Jawaban cepat']):
        kotak(3.2 + i * 2.7, 8.3, 2.55, 1.8, nm, fs=6.8)
    GAMBAR.mkdir(exist_ok=True)
    jalan = GAMBAR / 'peta-proses-bisnis.png'
    fig.savefig(jalan, dpi=220, facecolor='white')
    plt.close(fig)
    return jalan


# ---------------------------------------------------------------- pembantu Word
def huruf(run, pt=10, tebal=False, warna=None, miring=False):
    run.font.name = F; run.font.size = Pt(pt); run.font.bold = tebal; run.font.italic = miring
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    if warna:
        run.font.color.rgb = RGBColor.from_string(warna)
    return run


def para(d, teks='', pt=10, tebal=False, warna=None, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sesudah=6, sebelum=0):
    p = d.add_paragraph()
    p.alignment = rata
    p.paragraph_format.space_after = Pt(sesudah); p.paragraph_format.space_before = Pt(sebelum)
    if teks:
        huruf(p.add_run(teks), pt, tebal, warna)
    return p


def judul(d, teks, tingkat=1):
    p = d.add_heading(level=tingkat)
    huruf(p.add_run(teks), 14 if tingkat == 1 else 11.5, True, NAVY if tingkat == 1 else ORANYE)
    p.paragraph_format.space_before = Pt(14 if tingkat == 1 else 10)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    return p


def butir(d, teks, tanda='•', tebal_awal=None):
    p = para(d, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sesudah=3)
    huruf(p.add_run(tanda + '\t'), 10, True, ORANYE)
    if tebal_awal:
        huruf(p.add_run(tebal_awal + ' '), 10, True)
    huruf(p.add_run(teks), 10)
    p.paragraph_format.left_indent = Cm(0.6); p.paragraph_format.first_line_indent = Cm(-0.6)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.6))
    return p


def arsir(sel, hexa):
    tc = sel._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    tc.append(sh)


def _rapat(t, atas=40, samping=80):
    tbl = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tbl.append(lay)
    mar = OxmlElement('w:tblCellMar')
    for sisi, v in (('top', atas), ('bottom', atas), ('left', samping), ('right', samping)):
        e = OxmlElement(f'w:{sisi}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tbl.append(mar)


def _baris_utuh(row):
    trp = row._tr.get_or_add_trPr(); e = OxmlElement('w:cantSplit'); e.set(qn('w:val'), 'true'); trp.append(e)


def isi_sel(sel, nilai, pt, rata, tebal=False, warna=None):
    teks = nilai if isinstance(nilai, (list, tuple)) else str(nilai).split('\n')
    for k, t in enumerate(teks):
        p = sel.paragraphs[0] if k == 0 else sel.add_paragraph()
        p.alignment = rata
        p.paragraph_format.space_after = Pt(1)
        huruf(p.add_run(t), pt, tebal, warna)


def tabel(d, kepala, baris, lebar, pt=8.5, tengah=(), tebal0=False, zebra=True, tinggi=None):
    t = d.add_table(rows=1, cols=len(kepala))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    _rapat(t)
    for j, k in enumerate(kepala):   # kepala tabel selalu rata tengah (aturan pemilik)
        c = t.rows[0].cells[j]; arsir(c, NAVY); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        isi_sel(c, k, pt, WD_ALIGN_PARAGRAPH.CENTER, True, 'FFFFFF')
    tr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); tr.append(h)
    for i, br in enumerate(baris):
        r = t.add_row(); _baris_utuh(r)
        if tinggi:
            r.height = Cm(tinggi); r.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for j, v in enumerate(br):
            isi_sel(r.cells[j], v, pt, WD_ALIGN_PARAGRAPH.CENTER if j in tengah else WD_ALIGN_PARAGRAPH.LEFT,
                    tebal0 and j == 0)
            if zebra and i % 2:
                arsir(r.cells[j], LATAR)
    for row in t.rows:
        for j, w in enumerate(lebar):
            row.cells[j].width = Cm(w)
    para(d, sesudah=4)
    return t


def kotak_isian(d, isian, lebar=(5.0, 12.0), pt=9, tinggi=0.9):
    """Formulir gaya dinas: label di kiri berarsir, kolom isian kosong di kanan."""
    t = d.add_table(rows=0, cols=2)
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    _rapat(t, 50, 90)
    for item in isian:
        lab, h = (item, tinggi) if isinstance(item, str) else item
        r = t.add_row(); _baris_utuh(r)
        r.height = Cm(h); r.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        arsir(r.cells[0], LATAR)
        isi_sel(r.cells[0], lab, pt, WD_ALIGN_PARAGRAPH.LEFT, True)
        r.cells[0].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in t.rows:
        for j, w in enumerate(lebar):
            row.cells[j].width = Cm(w)
    para(d, sesudah=4)
    return t


def kotak_teks(d, judul_kotak, butir_list):
    t = d.add_table(rows=1, cols=1)
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    _rapat(t, 120, 160)
    c = t.rows[0].cells[0]; arsir(c, LATAR); c.width = Cm(17)
    p = c.paragraphs[0]; huruf(p.add_run(judul_kotak), 10.5, True, NAVY); p.paragraph_format.space_after = Pt(4)
    for k, (awal, teks) in enumerate(butir_list, 1):
        p = c.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0.6); p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(0.6))
        huruf(p.add_run(f'{k}.\t'), 10, True, ORANYE)
        if awal:
            huruf(p.add_run(awal + ' '), 10, True)
        huruf(p.add_run(teks), 10)
    para(d, sesudah=4)


def gambar(d, jalan, lebar_cm, keterangan):
    p = para(d, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=2)
    p.add_run().add_picture(str(jalan), width=Cm(lebar_cm))
    para(d, keterangan, 8.5, False, ABU, WD_ALIGN_PARAGRAPH.CENTER, 8)


def medan(run, instr):
    for tag, isi in (('begin', None), (None, instr), ('separate', None), (None, 'TEKS'), ('end', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag)
        elif isi == 'TEKS':
            e = OxmlElement('w:t'); e.text = 'Klik kanan lalu Update Field untuk memperbarui daftar isi.'
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = isi
        run._r.append(e)


def kepala_halaman(d):
    sek = d.sections[0]
    k = sek.header
    t = k.add_table(rows=1, cols=2, width=Cm(17))
    a = t.rows[0].cells[0].paragraphs[0]; a.add_run().add_picture(str(LOGO_BNPB), height=Cm(1.1))
    b = t.rows[0].cells[1].paragraphs[0]; b.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    b.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.8))   # logo KRIS di tiap dokumen (pemilik 9 Nov 2026)
    if k.paragraphs and not k.paragraphs[0].text:
        k.paragraphs[0]._element.getparent().remove(k.paragraphs[0]._element)
    p = sek.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(p.add_run('Peta Proses Bisnis dan SOP Tim Ahli dan Tim Sus IT BNPB, Draf 1   |   Halaman '), 8, warna=ABU)
    r = p.add_run(); huruf(r, 8, warna=ABU)
    for tag, isi in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = isi
        r._r.append(e)


# ---------------------------------------------------------------- isi SOP
LEBAR_URAIAN = [0.7, 4.3, 2.2, 2.4, 1.8, 2.6, 3.0]
KEPALA_URAIAN = ['No', 'Kegiatan', 'Pelaksana', 'Kelengkapan', 'Waktu', 'Keluaran', 'Keterangan']

SOP = [
    {
        'kode': 'SOP-01', 'judul': 'Penerimaan dan Pengaturan Tugas',
        'mengapa': (f'Tugas masuk lewat lisan, WhatsApp, rapat, dan surat, tetapi belum tercatat di satu daftar. Akibatnya tim '
                    f'mengerjakan banyak hal sekaligus (median lima jenis pekerjaan berbeda per hari) dan {pr(LUAR_JAM)} '
                    f'permintaan datang di luar jam kantor. SOP ini menjalankan cara kerja Agile dengan papan Kanban: satu '
                    f'papan, batas kerja paralel, serta kriteria siap dan kriteria selesai.'),
        'ketentuan': [
            ('Tujuan', 'Semua tugas tercatat di satu tempat, berjalan sesuai prioritas, dan selesai sesuai kriteria yang '
                       'tim sepakati sejak awal.'),
            ('Rujukan', 'Bagian 2 dokumen ini (Agile dengan papan Kanban).'),
            ('Kualifikasi pelaksana', 'Semua anggota tim dapat menerima tugas. Koordinator Tim memilah tugas dan menetapkan '
                                      'prioritas. Pemeriksa adalah anggota tim selain penyusun.'),
            ('Keterkaitan', 'SOP-02 untuk masalah proses di unit, SOP-03 untuk paparan, SOP-04 untuk evaluasi.'),
            ('Peralatan dan perlengkapan', 'Papan Tugas daring dengan kolom Masuk, Dikerjakan, Ditinjau, dan Selesai, serta '
                                           'lajur Segera, Rutin, dan Inti; arsip keluaran tim di Drive.'),
            ('Peringatan', ['Koordinator Tim tidak bisa memprioritaskan atau mengukur tugas yang tidak tercatat di Papan Tugas.',
                            'Batas kerja paralel (usulan awal): lajur Segera dua tugas, lajur Inti tiga tugas. Tim '
                            'menyesuaikan angka ini sesudah dua pekan berjalan.',
                            'Tim menyisihkan satu hari kerja per pekan untuk kerja inti tahap amati dan rumuskan (SOP-02).']),
            ('Pencatatan dan pendataan', 'Papan Tugas, arsip keluaran, dan catatan kerja ulang untuk SOP-04.'),
        ],
        'jalur': ['Pemesan', 'Anggota Tim', 'Pemeriksa', 'Koordinator Tim'],
        'langkah': [
            dict(t='m', j=0, label='Menyampaikan tugas'),
            dict(t='k', j=1, label='Mencatat tugas di Papan Tugas'),
            dict(t='p', j=3, label='Masalah proses di unit?', turun='Tidak', cabang=('Ya', 'Lanjut SOP-02')),
            dict(t='k', j=3, label='Menetapkan lajur dan penanggung jawab'),
            dict(t='k', j=1, label='Melengkapi kriteria siap bersama pemesan'),
            dict(t='p', j=3, label='Lajur belum penuh?', turun='Ya', cabang=('Tidak', 'Menunggu di kolom Masuk')),
            dict(t='k', j=1, label='Mengerjakan tugas'),
            dict(t='p', j=2, label='Lolos kriteria selesai?', turun='Ya', cabang=('Tidak', 7)),
            dict(t='k', j=1, label='Menyerahkan dan menyimpan di arsip tim'),
            dict(t='s', j=0, label='Menerima keluaran'),
        ],
        'uraian': [
            ('Menyampaikan tugas lewat lisan, WhatsApp, rapat, atau surat.', 'Pemesan', '-', '-', 'Tugas',
             'Pemesan: Kepala BNPB, pejabat, unit, BPBD, atau anggota tim yang menemukan masalah.'),
            ('Mencatat tugas di Papan Tugas: siapa meminta, apa yang diminta, untuk siapa, dan tenggatnya.', 'Anggota Tim penerima',
             'Tugas', 'Hari yang sama', 'Kartu tugas di kolom Masuk', 'Penerima tetap mencatat tugas lisan.'),
            ('Memilah tugas: apakah tugas ini masalah proses di unit?', 'Koordinator Tim', 'Kartu tugas', '1 hari kerja',
             'Keputusan pilah', 'Ya: lanjut ke SOP-02. Tidak: lanjut ke langkah 4.'),
            ('Menetapkan lajur (Segera atau Rutin) dan penanggung jawab.', 'Koordinator Tim', 'Kartu tugas',
             '1 hari kerja; Segera: saat itu juga', 'Kartu berlajur dan berpenanggung jawab',
             'Segera: perintah pimpinan bertenggat hari ini atau besok.'),
            ('Melengkapi kriteria siap bersama pemesan.', 'Anggota Tim, Pemesan', 'Daftar kriteria siap; F-06 untuk paparan',
             '15 menit', 'Kartu siap', 'Paparan berlanjut ke SOP-03.'),
            ('Memeriksa batas kerja paralel di lajur itu.', 'Koordinator Tim', 'Papan Tugas', '-', 'Kartu pindah ke Dikerjakan',
             'Bila lajur penuh, kartu menunggu di kolom Masuk, kecuali Kepala BNPB menetapkan lain.'),
            ('Mengerjakan tugas.', 'Anggota Tim', 'Bahan, templat', 'Sesuai tenggat', 'Draf keluaran', '-'),
            ('Memeriksa draf dengan kriteria selesai.', 'Pemeriksa', 'Daftar kriteria selesai', '1 hari kerja; Segera: 1 jam',
             'Draf lolos atau catatan perbaikan', 'Tidak lolos: kembali ke langkah 7.'),
            ('Menyerahkan keluaran dan menyimpannya di arsip tim.', 'Anggota Tim', 'Keluaran final', 'Hari yang sama',
             'Kartu di kolom Selesai; berkas di arsip', 'Nama berkas: judul dan tanggal (ddmmyy), tanpa v2 atau rev.'),
            ('Menerima keluaran.', 'Pemesan', '-', '-', '-', 'Penerima mencatat koreksi pemesan sebagai kerja ulang untuk SOP-04.'),
        ],
    },
    {
        'kode': 'SOP-02', 'judul': 'Konsultansi Penyelesaian Masalah',
        'mengapa': (f'Ini proses inti tim. Selama 29 Oktober sampai 11 Desember 2026 tim memakai {pr(P_BANGUN)} jam kerja '
                    f'untuk membangun solusi dan hanya {pr(P_CARI)} untuk mencari dan merumuskan masalah. Dari '
                    f'{PK["paket"]} dokumen rancangan fitur, {PK["dengan_riset_meja"]} berisi riset meja dan '
                    f'{PK["dengan_observasi_unit"]} mencatat observasi atau wawancara di unit pemakainya. SOP ini memastikan '
                    f'tim mengamati dan merumuskan masalah bersama unit sebelum membangun, memilih solusi dengan urutan '
                    f'ESAD, menyerahkan solusi ke unit, lalu mengukur hasilnya.'),
        'ketentuan': [
            ('Tujuan', 'Setiap solusi berangkat dari masalah nyata di unit, unit pemilik proses menyepakati rumusannya, unit '
                       'memegang solusinya sesudah jadi, dan ukuran menunjukkan masalahnya mengecil.'),
            ('Rujukan', 'Bagian 2 dokumen ini (Kaizen, Design Thinking, ESAD, Agile).'),
            ('Kualifikasi pelaksana', ['Analis: mampu mewawancarai, memetakan proses, dan mengolah data.',
                                       'Pengembang: mampu membangun dan menguji sistem atau otomasi.',
                                       'Koordinator Tim: menjembatani tim dengan pimpinan dan unit.']),
            ('Keterkaitan', 'SOP-01 (masuknya masalah), SOP-04 (pelajaran); dokumen rancangan fitur bila solusinya berupa '
                            'sistem.'),
            ('Peralatan dan perlengkapan', 'Register Masalah, formulir F-01 sampai F-05, lajur Inti di Papan Tugas.'),
            ('Peringatan', ['Tim tidak membangun sistem sebelum unit pemilik proses menyepakati rumusan masalah, kecuali '
                            'Kepala BNPB memerintahkannya langsung. Dalam hal itu tim tetap mengisi F-03 paling lambat '
                            'sepekan sesudahnya.',
                            'Solusi tidak harus berupa sistem. Menghapus langkah, mengubah formulir, atau menerbitkan surat '
                            'edaran sering lebih cepat dan lebih murah.',
                            'Tim datang ke unit sebagai pembelajar, bukan pemeriksa, dan tidak menawarkan solusi saat '
                            'observasi.']),
            ('Pencatatan dan pendataan', 'Register Masalah, Register Solusi (F-05), dan formulir terisi untuk tiap masalah.'),
        ],
        'jalur': ['Kepala BNPB', 'Koordinator Tim', 'Analis', 'Pengembang', 'Unit Pemilik Proses'],
        'langkah': [
            dict(t='m', j=1, label='Masalah masuk dari SOP-01'),
            dict(t='k', j=1, label='Mengisi Lembar Masalah (F-01)'),
            dict(t='k', j=2, label='Menyiapkan observasi'),
            dict(t='k', j=2, label='Mengamati proses di unit (F-02)'),
            dict(t='k', j=2, label='Merumuskan masalah dan ukuran awal (F-03)'),
            dict(t='p', j=4, label='Sepakat dengan rumusan?', turun='Ya', cabang=('Tidak', 4)),
            dict(t='k', j=2, label='Menyusun opsi ESAD dan memo (F-04)'),
            dict(t='p', j=0, label='Setuju dengan opsi?', turun='Ya', cabang=('Tidak', 7)),
            dict(t='k', j=3, label='Membangun dan menguji kecil di satu unit'),
            dict(t='k', j=3, label='Menyerahkan solusi ke unit (F-05)'),
            dict(t='k', j=4, label='Menjalankan solusi'),
            dict(t='p', j=2, label='Masalah mengecil?', turun='Ya', cabang=('Tidak', 5)),
            dict(t='k', j=4, label='Menetapkan SOP atau aturan unit'),
            dict(t='s', j=1, label='Mencatat pelajaran, menutup masalah'),
        ],
        'uraian': [
            ('Menerima masalah dari SOP-01.', 'Koordinator Tim', 'Kartu tugas', '-', '-',
             'Sumber: arahan Kepala BNPB, permintaan unit, atau temuan tim.'),
            ('Mengisi Lembar Masalah dan mencatatnya di Register Masalah.', 'Koordinator Tim', 'F-01', '1 hari kerja',
             'Lembar Masalah bernomor', '-'),
            ('Menyiapkan observasi: memilih satu proses dan satu pertanyaan, lalu meminta izin unit lewat jalur Kepala BNPB.',
             'Analis, Koordinator Tim', 'F-01', '2 hari kerja', 'Jadwal observasi',
             'Berangkat berdua: satu orang bertanya, satu orang mencatat.'),
            ('Mengamati proses di unit: mengikuti satu berkas atau laporan dari awal sampai akhir, mewawancarai pelaksana, '
             'dan mencatat waktu tiap langkah.', 'Analis, didampingi Unit', 'F-02', '1 sampai 3 hari kerja',
             'Catatan Observasi dan Peta Proses Sekarang',
             'Tandai entri ganda, salin tempel, Excel atau WhatsApp tambahan, dan tanda tangan yang ditunggu.'),
            ('Merumuskan masalah dalam satu kalimat "Bagaimana kita bisa ...", menelusuri akar masalah, dan menetapkan '
             'ukuran awal.', 'Analis', 'F-02', '2 hari kerja', 'Rumusan Masalah (F-03)', 'Tanya "kenapa" sampai lima kali.'),
            ('Menyepakati rumusan dan ukuran awal.', 'Unit Pemilik Proses', 'F-03', '2 hari kerja', 'F-03 bertanda setuju',
             'Tidak sepakat: kembali ke langkah 4.'),
            ('Menyusun dua sampai tiga opsi dengan urutan ESAD dan menuangkannya dalam Memo Rekomendasi.',
             'Analis, Pengembang', 'F-03', '3 hari kerja', 'Memo Rekomendasi (F-04)',
             'Hapus dulu, sederhanakan, baru otomatiskan, lalu serahkan.'),
            ('Memutuskan opsi.', 'Kepala BNPB', 'F-04', 'Sesuai agenda Kepala BNPB', 'Disposisi pada F-04',
             'Tidak setuju: kembali ke langkah 7 dengan arahan Kepala BNPB.'),
            ('Membangun dan menguji solusi paling sederhana di satu unit atau satu wilayah, dalam putaran dua pekan.',
             'Pengembang, bersama Unit', 'F-04; dokumen rancangan bila berupa sistem', '2 sampai 6 pekan',
             'Solusi teruji dan catatan uji', 'Unit ikut menguji di setiap putaran.'),
            ('Menyerahkan solusi beserta panduan dan penanggung jawab di unit.', 'Pengembang, Koordinator Tim',
             'Panduan singkat', '1 pekan', 'Berita acara serah terima; baris baru di F-05',
             'Delegate: unit yang memegang solusi, bukan tim.'),
            ('Menjalankan solusi.', 'Unit Pemilik Proses', 'Panduan', 'Sejak serah terima', 'Data pemakaian', '-'),
            ('Mengukur hasil terhadap ukuran awal.', 'Analis', 'F-03, F-05', 'Bulan pertama dan ketiga sesudah serah terima',
             'F-05 terisi', 'Tidak mengecil: kembali ke langkah 5.'),
            ('Menetapkan cara kerja baru sebagai SOP atau aturan unit.', 'Unit Pemilik Proses', 'Hasil ukur', '1 bulan',
             'SOP atau aturan unit', 'Tim membantu menyusun bila unit meminta.'),
            ('Mencatat pelajaran dan menutup masalah di Register Masalah.', 'Koordinator Tim', 'F-05', '1 hari kerja',
             'Register Masalah tertutup', 'Pelajaran masuk rapat Kaizen (SOP-04).'),
        ],
    },
    {
        'kode': 'SOP-03', 'judul': 'Penyusunan Paparan Pimpinan',
        'mengapa': (f'Paparan adalah tugas pendukung dengan kerja ulang terbanyak. Median paparan melewati '
                    f'{REV_PAPARAN:.0f} putaran revisi, yang terpanjang {REV_PAPARAN_MAKS} putaran, dan {pr(PAPARAN_LUAR)} '
                    f'pekerjaan paparan berlangsung di luar jam kantor. Lewat SOP ini, penyusun dan pemesan menyepakati isi '
                    f'dan batas paparan sebelum penyusun membangun slide.'),
        'ketentuan': [
            ('Tujuan', 'Paparan pimpinan selesai dengan revisi sesedikit mungkin karena penyusun dan pemesan menyepakati '
                       'isi dan batasnya sebelum penyusun membangun slide.'),
            ('Rujukan', 'Pedoman deck BNPB, mesin deck baku tim, serta aturan bahasa dan tampilan yang sudah berlaku.'),
            ('Kualifikasi pelaksana', 'Penyusun menguasai mesin deck dan templat BNPB. Pemeriksa adalah anggota tim selain '
                                      'penyusun.'),
            ('Keterkaitan', 'SOP-01 (pesanan masuk), SOP-04 (alasan revisi yang berulang).'),
            ('Peralatan dan perlengkapan', 'Lembar Pesanan Paparan (F-06), templat dan mesin deck baku, pemeriksa aturan '
                                           'slide otomatis, arsip paparan tim di Drive.'),
            ('Peringatan', ['Penyusun tidak membangun slide sebelum pemesan menyetujui kerangka, kecuali tenggat kurang dari '
                            'tiga jam. Dalam hal itu pemesan menyetujui kerangka dan slide sekaligus.',
                            'Setiap revisi masuk folder Revisi baru per tanggal, dan penyusun mencatat alasan revisinya.']),
            ('Pencatatan dan pendataan', 'F-06, catatan alasan revisi, dan arsip paparan final.'),
        ],
        'jalur': ['Pemesan', 'Penyusun', 'Pemeriksa'],
        'langkah': [
            dict(t='m', j=0, label='Meminta paparan'),
            dict(t='k', j=1, label='Mengisi Lembar Pesanan (F-06) bersama pemesan'),
            dict(t='k', j=1, label='Menyusun kerangka'),
            dict(t='p', j=0, label='Setuju dengan kerangka?', turun='Ya', cabang=('Tidak', 3)),
            dict(t='k', j=1, label='Membangun slide dengan templat baku'),
            dict(t='p', j=2, label='Lolos daftar periksa?', turun='Ya', cabang=('Tidak', 5)),
            dict(t='k', j=1, label='Menyerahkan draf'),
            dict(t='p', j=0, label='Perlu revisi?', turun='Tidak', cabang=('Ya', 5)),
            dict(t='k', j=1, label='Menyimpan final di arsip paparan'),
            dict(t='s', j=0, label='Memaparkan'),
        ],
        'uraian': [
            ('Meminta paparan.', 'Pemesan', '-', '-', 'Pesanan', 'Pemesan: Kepala BNPB, pejabat, atau unit.'),
            ('Mengisi Lembar Pesanan Paparan bersama pemesan.', 'Penyusun, Pemesan', 'F-06', '15 menit', 'F-06 terisi',
             'Wajib sebelum mulai menyusun.'),
            ('Menyusun kerangka: urutan slide dan satu kalimat temuan untuk tiap slide.', 'Penyusun', 'F-06',
             '2 jam; tenggat pendek: 30 menit', 'Kerangka', '-'),
            ('Menyetujui kerangka.', 'Pemesan', 'Kerangka', 'Sesuai tenggat', 'Persetujuan kerangka',
             'Tidak setuju: kembali ke langkah 3.'),
            ('Membangun slide dengan templat dan mesin deck baku.', 'Penyusun', 'Kerangka, data bersumber', 'Sesuai tenggat',
             'Draf PPTX', '-'),
            ('Memeriksa draf dengan daftar periksa paparan.', 'Pemeriksa', 'Daftar periksa paparan', '1 jam',
             'Draf lolos periksa', 'Tidak lolos: kembali ke langkah 5.'),
            ('Menyerahkan draf ke pemesan.', 'Penyusun', 'Draf PPTX dan PDF', 'Sesuai tenggat', 'Draf di tangan pemesan',
             'Simpan di folder Revisi 1.'),
            ('Menilai draf: perlu revisi?', 'Pemesan', 'Draf', '-', 'Catatan revisi',
             'Ya: penyusun mencatat alasan revisi, membuka folder Revisi berikutnya, lalu kembali ke langkah 5.'),
            ('Menyimpan PPTX dan PDF final di arsip paparan tim.', 'Penyusun', 'Berkas final', 'Hari yang sama',
             'Berkas di arsip', 'Nama berkas: judul dan tanggal (ddmmyy).'),
            ('Memaparkan.', 'Pemesan', '-', '-', '-', '-'),
        ],
    },
    {
        'kode': 'SOP-04', 'judul': 'Evaluasi dan Perbaikan Berkelanjutan',
        'mengapa': ('Kaizen berarti perbaikan kecil yang terus-menerus. Sekitar sepertiga permintaan ke tim berupa koreksi '
                    'atas hasil yang sudah jadi, dan sebagian koreksi itu mengulang instruksi lama. SOP ini mengubah koreksi '
                    'yang berulang menjadi standar tertulis atau pemeriksa otomatis, satu perbaikan setiap pekan.'),
        'ketentuan': [
            ('Tujuan', 'Kerja ulang dan hambatan berkurang dari pekan ke pekan, dan tim menuliskan setiap perbaikan yang '
                       'berhasil sebagai standar.'),
            ('Rujukan', 'Bagian 2 (Kaizen, ESAD) dan bagian 8 (ukuran kinerja) dokumen ini.'),
            ('Kualifikasi pelaksana', 'Semua anggota tim. Koordinator Tim memimpin rapat dan menghitung ukuran bulanan.'),
            ('Keterkaitan', 'SOP-01 sampai SOP-03 sebagai sumber catatan kerja ulang; semua SOP yang tim perbarui.'),
            ('Peralatan dan perlengkapan', 'Catatan kerja ulang bersama, Lembar Kaizen (F-07), tabel ukuran kinerja.'),
            ('Peringatan', ['Rapat Kaizen mencari perbaikan cara kerja, bukan mencari siapa yang salah.',
                            'Satu pekan, satu perbaikan.',
                            'Bila mesin bisa memeriksa suatu aturan, tim menjadikannya pemeriksa otomatis, bukan sekadar pengingat.']),
            ('Pencatatan dan pendataan', 'Catatan kerja ulang, F-07, notulen tinjauan bulanan, riwayat revisi SOP.'),
        ],
        'jalur': ['Semua Anggota Tim', 'Koordinator Tim', 'Penanggung Jawab Perbaikan', 'Kepala BNPB atau Atasan'],
        'langkah': [
            dict(t='m', j=0, label='Mencatat kerja ulang sepanjang pekan'),
            dict(t='k', j=1, label='Memimpin rapat Kaizen hari Jumat'),
            dict(t='k', j=0, label='Memilih satu kerja ulang dan perbaikannya (F-07)'),
            dict(t='k', j=2, label='Mencoba perbaikan 1 sampai 2 pekan'),
            dict(t='p', j=1, label='Kerja ulang berkurang?', turun='Ya', cabang=('Tidak', 4)),
            dict(t='k', j=2, label='Menulis perbaikan ke SOP atau daftar periksa'),
            dict(t='k', j=1, label='Menghitung ulang ukuran tiap bulan'),
            dict(t='k', j=3, label='Meninjau ukuran, register, dan SOP'),
            dict(t='s', j=1, label='Menerbitkan revisi SOP'),
        ],
        'uraian': [
            ('Mencatat setiap kerja ulang sepanjang pekan: apa yang tim ulang dan kenapa.', 'Semua Anggota Tim',
             'Catatan kerja ulang', 'Saat terjadi', 'Daftar kerja ulang pekan ini', 'Satu baris untuk tiap kejadian.'),
            ('Memimpin rapat Kaizen.', 'Koordinator Tim', 'Daftar kerja ulang', 'Jumat, 30 menit', '-',
             'Tiap orang membawa satu kerja ulang atau hambatan.'),
            ('Memilih satu kerja ulang, menelusuri akar masalahnya, dan menetapkan satu perbaikan kecil.', 'Semua Anggota Tim',
             'F-07', 'Dalam rapat', 'F-07 terisi dan penanggung jawab', 'Pilih yang paling sering atau paling menyita waktu.'),
            ('Mencoba perbaikan.', 'Penanggung Jawab Perbaikan', 'F-07', '1 sampai 2 pekan', 'Hasil percobaan', '-'),
            ('Memeriksa hasil: apakah kerja ulang jenis itu berkurang?', 'Koordinator Tim', 'F-07, catatan kerja ulang',
             'Rapat Kaizen berikutnya', 'Keputusan', 'Tidak berkurang: kembali ke langkah 4 dengan perbaikan lain.'),
            ('Menulis perbaikan ke SOP atau daftar periksa, dan menjadikannya pemeriksa otomatis bila bisa.',
             'Penanggung Jawab Perbaikan', 'F-07', '1 pekan', 'SOP atau daftar periksa terbaru', '-'),
            ('Menghitung ulang ukuran kinerja.', 'Koordinator Tim', 'Tabel ukuran (bagian 8)', 'Pekan pertama tiap bulan',
             'Tabel ukuran terbaru', 'Cara hitung sama setiap bulan.'),
            ('Meninjau ukuran, Register Masalah, Register Solusi, dan SOP.', 'Kepala BNPB atau Atasan',
             'Tabel ukuran, register', 'Pekan pertama tiap bulan, 60 menit', 'Notulen dan arahan', '-'),
            ('Menerbitkan revisi SOP bila perlu.', 'Koordinator Tim', 'Notulen', '1 pekan', 'SOP revisi bernomor', '-'),
        ],
    },
]

GLOSARIUM = [
    ('Agile', 'Cara kerja dalam putaran pendek dengan umpan balik cepat dari pengguna, satu daftar prioritas, batas '
              'kerja paralel, dan evaluasi rutin.'),
    ('Batas kerja paralel', 'Jumlah tugas paling banyak yang boleh berjalan bersamaan dalam satu lajur papan Kanban.'),
    ('Define', 'Tahap Design Thinking untuk merumuskan satu masalah yang jelas dan terukur.'),
    ('Design Thinking', 'Cara menyelesaikan masalah yang berangkat dari pemahaman atas kerja nyata pengguna.'),
    ('Empathize', 'Tahap Design Thinking untuk memahami kerja nyata pengguna lewat observasi dan wawancara di tempatnya.'),
    ('ESAD', 'Urutan memilih solusi: Eliminate (hapus), Simplify (sederhanakan), Automate (otomatiskan), Delegate '
             '(serahkan ke pihak yang tepat).'),
    ('Genba', 'Istilah Kaizen untuk tempat kerja nyata, tempat masalah terjadi.'),
    ('Kaizen', 'Perbaikan kecil yang terus-menerus: amati, perbaiki satu hal, ukur, lalu jadikan standar.'),
    ('Kanban', 'Papan tugas dengan kolom tahap kerja dan batas kerja paralel, cocok untuk kerja yang datang tak terduga.'),
    ('Kriteria selesai', 'Syarat yang harus dipenuhi keluaran sebelum penyusun menyerahkannya.'),
    ('Kriteria siap', 'Syarat yang harus jelas sebelum penyusun mulai mengerjakan tugas.'),
    ('Lajur', 'Baris pada Papan Tugas untuk satu kelas tugas: Segera, Rutin, atau Inti.'),
    ('PDCA', 'Plan, Do, Check, Act: rencanakan, kerjakan, periksa hasilnya, lalu tindak lanjuti.'),
    ('Peta proses bisnis', 'Gambaran seluruh proses kerja organisasi beserta hubungan dan keluarannya.'),
    ('Scrum', 'Cara kerja Agile yang mengunci isi pekerjaan dalam putaran tetap, biasanya dua pekan.'),
    ('SOP AP', 'Standar Operasional Prosedur Administrasi Pemerintahan, format SOP instansi pemerintah.'),
    ('Tugas inti', 'Tugas utama tim: menemukan masalah di unit dan menyelesaikannya.'),
    ('Tugas pendukung', 'Tugas yang menunjang pimpinan tetapi bukan tugas inti, misalnya paparan, laporan rutin, dan surat.'),
    ('Unit pemilik proses', 'Kedeputian, direktorat, pusat, atau biro yang menjalankan proses yang masalahnya tim tangani.'),
]


# ---------------------------------------------------------------- dokumen
def main():
    d = docx.Document()
    sek = d.sections[0]
    sek.page_width, sek.page_height = Cm(21), Cm(29.7)
    sek.left_margin = sek.right_margin = Cm(2); sek.top_margin = Cm(2.4); sek.bottom_margin = Cm(1.6)
    sek.header_distance = Cm(0.8); sek.footer_distance = Cm(0.8)
    st = d.styles['Normal']; st.font.name = F; st.font.size = Pt(10)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    for nm in ('Heading 1', 'Heading 2', 'Heading 3'):
        s = d.styles[nm]; s.font.name = F; s.font.color.rgb = RGBColor.from_string(NAVY)
        s.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    kepala_halaman(d)

    # ---- halaman 1: judul dan ringkasan
    para(d, 'DRAF 1 UNTUK DIBAHAS TIM', 9.5, True, ORANYE, WD_ALIGN_PARAGRAPH.LEFT, 2, 6)
    para(d, 'Peta Proses Bisnis dan Standar Operasional Prosedur', 20, True, NAVY, WD_ALIGN_PARAGRAPH.LEFT, 2)
    para(d, 'Tim Ahli dan Tim Sus IT Badan Nasional Penanggulangan Bencana (BNPB)', 12, True, TINTA,
         WD_ALIGN_PARAGRAPH.LEFT, 2)
    para(d, f'Jakarta, {TANGGAL}', 9.5, False, ABU, WD_ALIGN_PARAGRAPH.LEFT, 14)
    judul(d, 'Ringkasan')
    kotak_teks(d, 'Isi dokumen dalam lima butir', [
        ('Tugas inti tim adalah konsultansi:', 'menemukan masalah dalam cara kerja BNPB lalu menyelesaikannya, terutama '
                                                'dengan solusi digital. Paparan, laporan rutin, dan surat adalah tugas '
                                                'pendukung.'),
        ('Dokumen ini membakukan cara kerja tim', 'dalam satu peta proses bisnis, empat SOP (penerimaan tugas, '
                                                   'konsultansi penyelesaian masalah, penyusunan paparan, evaluasi '
                                                   'berkelanjutan), dan tujuh formulir satu halaman.'),
        ('Kondisi awal menunjukkan arah perbaikan.', f'Selama 29 Oktober sampai 11 Desember 2026 tim memakai '
                                                      f'{pr(P_BANGUN)} jam kerja untuk membangun solusi, {pr(P_SIDE)} untuk '
                                                      f'tugas pendukung, dan {pr(P_CARI)} untuk mencari dan merumuskan '
                                                      f'masalah. Belum ada rancangan yang berangkat dari observasi di unit, '
                                                      f'dan sekitar sepertiga permintaan berupa koreksi.'),
        ('Agile, Kaizen, Design Thinking, dan ESAD masuk ke dalam SOP,', 'bukan program terpisah. Agile berjalan lewat '
                                                                          'papan Kanban (SOP-01), Design Thinking dan ESAD '
                                                                          'lewat tahap amati, rumuskan, dan pilih solusi '
                                                                          '(SOP-02), Kaizen lewat rapat 30 menit setiap '
                                                                          'Jumat (SOP-04).'),
        ('Penerapan mulai 14 Desember 2026.', 'Tim menguji SOP-02 di Direktorat Koordinasi Pengendalian Operasi Darurat '
                                               'terlebih dahulu, lalu meninjau semua SOP sebulan kemudian.'),
    ])
    d.add_page_break()

    # ---- daftar isi
    para(d, 'Daftar Isi', 14, True, NAVY, WD_ALIGN_PARAGRAPH.LEFT, 6)
    medan(para(d, rata=WD_ALIGN_PARAGRAPH.LEFT).add_run(), 'TOC \\o "1-2" \\h \\z \\u')
    d.add_page_break()

    # ---- 1. pendahuluan
    judul(d, '1. Pendahuluan')
    judul(d, '1.1 Latar belakang', 2)
    para(d, 'Tim Ahli dan Tim Sus IT BNPB bekerja langsung di bawah Kepala BNPB. Tugas inti tim adalah menemukan masalah '
            'dalam cara kerja BNPB dan menyelesaikannya, terutama dengan solusi digital yang efektif dan efisien. Karena '
            'berada langsung di bawah Kepala BNPB, tim dapat bergerak cepat, dan pimpinan dapat langsung menjalankan '
            'rekomendasinya.')
    para(d, f'Selain tugas inti, tim menyusun paparan pimpinan, laporan rutin, surat, dan jawaban cepat. Tugas pendukung '
            f'ini penting, tetapi menyita jam kerja dan menanggung kerja ulang terbanyak. Catatan kerja tim, yaitu riwayat '
            f'permintaan ke asisten kecerdasan buatan dan folder hasil kerja, selama 29 Oktober sampai 11 Desember 2026 '
            f'menunjukkan tim memakai {pr(P_BANGUN)} jam kerja untuk membangun solusi, {pr(P_SIDE)} untuk tugas pendukung, '
            f'dan hanya {pr(P_CARI)} untuk mencari dan merumuskan masalah. Dari {PK["paket"]} dokumen rancangan fitur, '
            f'belum satu pun mencatat observasi atau wawancara langsung di unit pemakainya.')
    para(d, 'Sampai sekarang tim belum memiliki alur kerja baku. Dokumen ini menetapkan alur itu dalam bentuk peta proses '
            'bisnis dan standar operasional prosedur (SOP).')
    judul(d, '1.2 Tujuan', 2)
    for t in ['Menyamakan cara kerja semua anggota tim, dari tugas masuk sampai tugas selesai.',
              'Memastikan setiap solusi berangkat dari masalah nyata di unit dan terbukti mengecilkan masalah itu.',
              'Mengurangi kerja ulang pada tugas pendukung agar jam kerja kembali ke tugas inti.',
              'Memberi ukuran yang sama setiap bulan sebagai dasar perbaikan berkelanjutan.']:
        butir(d, t)
    judul(d, '1.3 Ruang lingkup', 2)
    para(d, 'Dokumen ini berlaku untuk semua anggota tim dan semua tugas yang masuk ke tim, baik dari Kepala BNPB, pejabat, '
            'unit, BPBD, maupun temuan tim sendiri. Draf ini memuat empat SOP. SOP untuk laporan rutin, surat, dan jawaban '
            'cepat menyusul sesudah empat SOP ini berjalan satu bulan, sesuai prinsip Kaizen: mulai dari yang paling '
            'berdampak, lalu perluas.')
    judul(d, '1.4 Rujukan format', 2)
    para(d, 'Susunan dokumen ini mengikuti Peraturan Menteri Pendayagunaan Aparatur Negara dan Reformasi Birokrasi (PANRB) '
            'Nomor 19 Tahun 2018 tentang Penyusunan Peta Proses Bisnis Instansi Pemerintah dan Peraturan Menteri PANRB Nomor '
            '35 Tahun 2012 tentang Pedoman Penyusunan Standar Operasional Prosedur Administrasi Pemerintahan. Setiap SOP '
            'memuat identitas, ketentuan, bagan alir dengan lajur pelaksana, serta uraian kegiatan dan mutu baku.')
    judul(d, '1.5 Peran dalam SOP', 2)
    para(d, 'SOP memakai nama peran, bukan nama orang. Satu orang dapat memegang lebih dari satu peran, kecuali pemeriksa: '
            'pemeriksa selalu orang yang berbeda dari penyusun. Koordinator Tim menetapkan pemegang tiap peran saat tim '
            'mengesahkan dokumen ini.')
    tabel(d, ['Peran', 'Tanggung jawab'], [
        ('Kepala BNPB atau atasan', 'Memberi arahan, menyetujui rekomendasi, dan meninjau kinerja tim setiap bulan.'),
        ('Koordinator Tim', 'Memilah dan memprioritaskan tugas, menjaga batas kerja paralel, memimpin rapat tim, dan '
                            'menghubungkan tim dengan pimpinan dan unit.'),
        ('Analis', 'Mengamati proses di unit, merumuskan masalah, mengolah data, menyusun opsi dan memo rekomendasi, serta '
                   'mengukur hasil.'),
        ('Pengembang', 'Membangun dan menguji solusi, termasuk sistem dan otomasi, lalu menyerahkannya ke unit.'),
        ('Penyusun', 'Mengerjakan tugas pendukung seperti paparan, laporan, dan surat.'),
        ('Pemeriksa', 'Memeriksa keluaran dengan kriteria selesai sebelum penyusun menyerahkannya.'),
        ('Unit pemilik proses', 'Menunjukkan kerja nyata saat observasi, menyepakati rumusan masalah, menguji, dan memegang '
                                'solusi sesudah serah terima.'),
        ('Pemesan', 'Pihak yang meminta tugas: Kepala BNPB, pejabat, unit, atau BPBD.'),
    ], [4.2, 12.8], 9, tebal0=True)

    # ---- 2. metode
    d.add_page_break()
    judul(d, '2. Metode Kerja yang Dibakukan')
    para(d, 'Empat metode di bawah ini bukan program terpisah. Semuanya masuk sebagai langkah di dalam SOP, sehingga anggota '
            'tim cukup mengikuti SOP untuk menjalankannya.')
    tabel(d, ['Metode', 'Artinya bagi tim', 'Masuk di'], [
        ('Kaizen', 'Perbaikan kecil yang terus-menerus. Tim mengamati proses sebelum mengubahnya, mencoba satu perbaikan, '
                   'mengukur hasilnya, lalu menjadikannya standar. Siklusnya PDCA: rencanakan, kerjakan, periksa, tindak '
                   'lanjuti.', 'SOP-02 tahap amati dan ukur; SOP-04'),
        ('Design Thinking (empathize dan define)', 'Tim memahami kerja nyata pengguna di tempatnya (empathize), lalu '
                                                   'merumuskan satu masalah yang jelas dan terukur (define) sebelum mencari '
                                                   'solusi.', 'SOP-02 langkah 3 sampai 6'),
        ('ESAD', 'Urutan memilih solusi: Eliminate (hapus langkah yang tidak perlu), Simplify (sederhanakan sisanya), '
                 'Automate (otomatiskan yang masih perlu), Delegate (serahkan ke unit atau pihak yang tepat). Tim tidak '
                 'mengotomatiskan langkah yang seharusnya hilang.', 'SOP-02 langkah 7 dan 10; SOP-04'),
        ('Agile dengan papan Kanban', 'Tim bekerja dalam putaran pendek dengan satu papan tugas, membatasi jumlah tugas '
                                      'yang berjalan bersamaan, menyepakati kriteria siap dan kriteria selesai, bekerja '
                                      'bersama pengguna, dan mengevaluasi diri secara rutin.', 'SOP-01; SOP-02 langkah 9'),
    ], [3.4, 10.0, 3.6], 9, tebal0=True)
    judul(d, '2.1 Agile di tim ini', 2)
    para(d, 'Kecepatan tim menanggapi perintah pimpinan sudah memenuhi separuh Agile. Separuh lainnya belum berjalan: satu '
            'daftar prioritas, batas kerja paralel, kriteria siap dan kriteria selesai, kerja bersama pengguna, dan evaluasi '
            'rutin. SOP-01, SOP-02, dan SOP-04 menjalankan separuh yang belum itu.')
    para(d, 'Tim memakai Kanban, bukan Scrum. Scrum mengunci isi pekerjaan selama dua pekan, sedangkan perintah pimpinan '
            'datang setiap saat dan akan terus membongkar kunci itu. Kanban menampung kerja yang datang tak terduga lewat '
            'lajur Segera tanpa mengorbankan kerja inti, karena setiap lajur punya batas kerja paralel sendiri.')
    tabel(d, ['Lajur', 'Isi', 'Batas kerja paralel (usulan awal)'], [
        ('Segera', 'Perintah pimpinan bertenggat hari ini atau besok, laporan insidental', '2 tugas'),
        ('Rutin', 'Laporan harian, mingguan, dan penanganan; tugas berjadwal', 'Sesuai jadwal; otomatiskan lebih dulu'),
        ('Inti', 'Konsultansi penyelesaian masalah unit (SOP-02)', '3 masalah'),
    ], [2.6, 9.4, 5.0], 9, tengah={2}, tebal0=True)
    para(d, 'Kolom papan untuk semua lajur: Masuk, Dikerjakan, Ditinjau, Selesai. Tim menyesuaikan batas kerja paralel '
            'sesudah dua pekan berjalan.', 9, False, ABU, sesudah=8)
    tabel(d, ['Pertemuan', 'Waktu', 'Isi'], [
        ('Rapat harian', 'Setiap pagi, 10 menit', 'Apa yang macet dan siapa yang butuh bantuan, tanpa laporan panjang.'),
        ('Rapat prioritas', 'Senin, 20 menit', 'Mengurutkan tugas pekan ini dari Papan Tugas. Kerja inti mendapat jatah '
                                               'tetap satu hari kerja per pekan.'),
        ('Rapat Kaizen', 'Jumat, 30 menit', 'Memilih satu kerja ulang pekan ini untuk tim perbaiki (SOP-04).'),
        ('Tinjauan bulanan', 'Pekan pertama tiap bulan, 60 menit', 'Ukuran kinerja, Register Masalah, Register Solusi, '
                                                                    'dan revisi SOP bersama atasan.'),
    ], [3.4, 4.2, 9.4], 9, tebal0=True)
    judul(d, '2.2 Kriteria siap dan kriteria selesai', 2)
    tabel(d, ['Kriteria siap (sebelum mulai)', 'Kriteria selesai (sebelum serah)'], [
        (['Tujuan tugas jelas dalam satu kalimat.', 'Penyusun tahu siapa pengguna keluaran.', 'Tenggat jelas.',
          'Bahan dan sumber data tersedia, atau jelas siapa yang menyediakannya.',
          'Bentuk keluaran jelas: PPTX, PDF, Word, atau sistem.'],
         ['Keluaran memenuhi tujuan dan bentuk yang disepakati.', 'Setiap angka punya sumber dan penyusun sudah mencocokkannya.',
          'Keluaran lolos daftar periksa jenisnya, termasuk pemeriksa otomatis bila ada.',
          'Anggota tim selain penyusun sudah memeriksanya.', 'Berkas tersimpan di arsip tim dengan nama baku.']),
    ], [8.5, 8.5], 9, zebra=False)

    # ---- 3. peta proses bisnis
    d.add_page_break()
    judul(d, '3. Peta Proses Bisnis Tim')
    para(d, 'Peta di bawah ini memisahkan proses tim menjadi tiga kelompok. Proses inti adalah konsultansi penyelesaian '
            'masalah dengan tujuh tahap. Proses manajemen mengatur masuknya tugas dan perbaikan cara kerja. Proses pendukung '
            'melayani kebutuhan pimpinan akan paparan, laporan, dan surat.')
    gambar(d, peta_proses(), 17, 'Gambar 1. Peta proses bisnis Tim Ahli dan Tim Sus IT BNPB')
    tabel(d, ['Kode', 'Proses', 'Kelompok', 'Keluaran', 'Pengguna keluaran', 'SOP'], [
        ('PM-1', 'Penerimaan dan pengaturan tugas', 'Manajemen', 'Papan Tugas berisi semua tugas, lajur, dan tenggat',
         'Tim, Kepala BNPB', 'SOP-01'),
        ('PM-2', 'Evaluasi dan perbaikan berkelanjutan', 'Manajemen', 'Perbaikan cara kerja, SOP terbaru, ukuran bulanan',
         'Tim, atasan', 'SOP-04'),
        ('PI-1', 'Konsultansi penyelesaian masalah', 'Inti', 'Masalah unit yang terukur mengecil dan solusi yang dipegang unit',
         'Unit BNPB, BPBD, Kepala BNPB', 'SOP-02'),
        ('PD-1', 'Penyusunan paparan pimpinan', 'Pendukung', 'Paparan PPTX dan PDF', 'Kepala BNPB, pejabat', 'SOP-03'),
        ('PD-2', 'Penyusunan laporan rutin', 'Pendukung', 'Laporan harian, mingguan, dan penanganan', 'Kepala BNPB, pimpinan',
         'Menyusul'),
        ('PD-3', 'Surat dan koordinasi', 'Pendukung', 'Surat dinas dan pesan koordinasi', 'Unit, mitra', 'Menyusul'),
        ('PD-4', 'Jawaban cepat', 'Pendukung', 'Jawaban data atau informasi singkat', 'Kepala BNPB, unit', 'Menyusul'),
    ], [1.2, 3.6, 2.0, 4.6, 3.4, 2.2], 8.5, tengah={0, 2, 5})

    # ---- 4 sampai 7. SOP
    for no, s in enumerate(SOP, 4):
        d.add_page_break()
        judul(d, f'{no}. {s["kode"]} {s["judul"]}')
        para(d, s['mengapa'])
        judul(d, f'{no}.1 Identitas dan ketentuan', 3)   # tingkat 3: tidak masuk daftar isi
        tabel(d, ['Butir', 'Isi'], [
            ('Nomor SOP', s['kode']), ('Judul', s['judul']), ('Tanggal pembuatan', TANGGAL), ('Tanggal revisi', '-'),
            ('Tanggal efektif', 'Sesudah pengesahan'), ('Status', 'Draf 1 untuk pembahasan tim'),
            ('Disahkan oleh', 'Kepala BNPB atau pejabat yang ditunjuk\n\n\n(tanda tangan dan nama)'),
        ] + [(k, v) for k, v in s['ketentuan']], [4.2, 12.8], 9, tebal0=True, zebra=False)
        judul(d, f'{no}.2 Bagan alir', 3)
        jalan, tinggi = bagan(f'{s["kode"].lower()}.png', s['jalur'], s['langkah'])
        gambar(d, jalan, 17, f'Gambar {no - 2}. Bagan alir {s["kode"]} {s["judul"]}. Persegi: kegiatan; belah ketupat: '
                             f'keputusan; lonjong: mulai dan selesai.')
        judul(d, f'{no}.3 Uraian kegiatan dan mutu baku', 3)
        tabel(d, KEPALA_URAIAN, [(str(i),) + r for i, r in enumerate(s['uraian'], 1)], LEBAR_URAIAN, 8, tengah={0, 4})
        if s['kode'] == 'SOP-03':
            judul(d, f'{no}.4 Daftar periksa paparan', 3)
            for t in ['Isi menjawab tiga pesan kunci di Lembar Pesanan, dan jumlah slide tidak melebihi batas.',
                      'Setiap angka bersumber dan sesuai data sistem.',
                      'Judul slide berupa kalimat temuan; kalimat aktif dan lengkap; setiap singkatan punya penjelasan.',
                      'Kepala tabel rata tengah, legenda peta di tengah, dan tidak ada teks yang terpotong.',
                      'Sampul dan logo KRIS sesuai pedoman.',
                      'Paparan lolos pemeriksa aturan slide otomatis.']:
                butir(d, t, '☐')
        if s['kode'] == 'SOP-01':
            para(d, 'Waktu pada uraian kegiatan semua SOP adalah usulan awal. Tim menyesuaikannya pada tinjauan bulanan '
                    'pertama.', 9, False, ABU)

    # ---- 8. ukuran kinerja
    d.add_page_break()
    judul(d, '8. Ukuran Kinerja Awal')
    para(d, 'Tabel ini menjadi pembanding setiap bulan. Koordinator Tim menghitung ulang setiap ukuran dengan cara yang sama '
            'pada tinjauan bulanan (SOP-04 langkah 7).')
    tabel(d, ['Ukuran', 'Kondisi awal', 'Arah', 'Cara hitung'], [
        ('Porsi jam kerja untuk mencari dan merumuskan masalah', pr(P_CARI), 'Naik',
         'Jam kerja percakapan kajian dan olah data dibagi total jam kerja percakapan'),
        ('Porsi jam kerja untuk tugas pendukung', pr(P_SIDE), 'Turun',
         'Jam kerja percakapan paparan, laporan, dan surat dibagi total jam kerja percakapan'),
        ('Masalah yang tim amati langsung di unit', f'{PK["dengan_observasi_unit"]} dari {PK["paket"]} dokumen rancangan',
         'Naik', 'Jumlah F-02 terisi per bulan'),
        ('Solusi yang tim serahkan ke unit dan ukur hasilnya', 'Belum tercatat', 'Naik',
         'Baris Register Solusi (F-05) yang sudah berisi ukuran bulan ketiga'),
        ('Porsi permintaan berupa koreksi', 'Sekitar sepertiga', 'Turun', 'Penanda kata koreksi pada catatan permintaan'),
        ('Median putaran revisi laporan harian', f'{REV_HARIAN:.0f} putaran', 'Turun', 'Folder Revisi per tanggal'),
        ('Median putaran revisi paparan', f'{REV_PAPARAN:.0f} putaran', 'Turun', 'Folder Revisi per paparan'),
        ('Permintaan di luar jam kantor', pr(LUAR_JAM), 'Turun',
         'Waktu permintaan di luar Senin sampai Jumat pukul 07.30 sampai 16.00'),
        ('Paparan final di arsip tim', f'{DR["paparan_repo_sesudahnya"]} paparan sesudah 25 November 2026 belum masuk arsip',
         'Semua masuk', 'Arsip paparan tim dibanding folder kerja'),
    ], [4.6, 3.6, 1.8, 7.0], 8.5, tengah={1, 2})
    para(d, 'Jam kerja percakapan adalah lama sesi kerja dengan asisten kecerdasan buatan, tanpa jeda yang lebih '
            'dari 20 menit. Kondisi awal memakai catatan 29 Oktober sampai 11 Desember 2026. Catatan itu hanya memuat pekerjaan '
            'yang lewat asisten kecerdasan buatan dan folder kerja. Perintah lisan, rapat, dan waktu menunggu tidak '
            'tercatat, sehingga angka ini berfungsi sebagai pembanding, bukan nilai mutlak. Papan Tugas dari SOP-01 akan '
            'menutup celah itu.', 9, False, ABU)

    # ---- 9. penerapan
    judul(d, '9. Langkah Penerapan')
    para(d, f'Sesuai prinsip Kaizen, tim memulai dari lingkup kecil dan memperluasnya sesudah ada hasil. Unit pertama untuk '
            f'SOP-02 adalah Direktorat Koordinasi Pengendalian Operasi Darurat, unit yang paling sering bersinggungan dengan '
            f'tim ({UNIT_KPOD} sesi kerja dalam periode data).')
    tabel(d, ['Waktu', 'Kegiatan', 'Penanggung jawab'], [
        ('Pekan 1 (14 sampai 18 Desember 2026)', 'Membahas dan menyepakati draf ini; menyiapkan Papan Tugas, Register '
                                                  'Masalah, dan Register Solusi; memulai rapat harian, rapat prioritas, dan '
                                                  'rapat Kaizen.', 'Koordinator Tim'),
        ('Pekan 2', 'Semua paparan memakai Lembar Pesanan (SOP-03).', 'Penyusun paparan'),
        ('Pekan 2 sampai 4', 'Menguji SOP-02 di Direktorat Koordinasi Pengendalian Operasi Darurat sampai langkah 8.',
         'Analis, Koordinator Tim'),
        ('Pekan pertama Januari 2027', 'Tinjauan bulanan pertama: menghitung ulang ukuran, merevisi SOP.',
         'Koordinator Tim, atasan'),
        ('Januari sampai Februari 2027', 'Memperluas SOP-02 ke Kedeputian Bidang Logistik dan Peralatan serta Kedeputian '
                                         'Bidang Rehabilitasi dan Rekonstruksi; menyusun SOP laporan rutin, surat, dan '
                                         'jawaban cepat.', 'Koordinator Tim'),
        ('Maret 2027', 'Mengajukan SOP yang sudah teruji kepada Kepala BNPB untuk pengesahan.', 'Koordinator Tim'),
    ], [4.2, 9.6, 3.2], 9, tebal0=True)

    # ---- lampiran A: formulir
    d.add_page_break()
    judul(d, 'Lampiran A. Formulir Baku')
    para(d, 'Setiap formulir muat satu halaman. Tim boleh mengisinya di Word, di lembar kerja bersama, atau di Papan Tugas, '
            'selama isiannya sama.')
    judul(d, 'F-01 Lembar Masalah', 2)
    kotak_isian(d, ['Nomor register dan tanggal masuk', 'Sumber (arahan Kepala BNPB, permintaan unit, temuan tim)',
                    'Unit pemilik proses', ('Gejala yang terlihat', 1.6), ('Bukti awal (angka, dokumen, kejadian)', 1.6),
                    'Seberapa sering terjadi', 'Dampak bila dibiarkan', 'Tenggat dari pimpinan',
                    'Keputusan pilah (konsultansi, pendukung, atau ditolak) dan alasannya', 'Penanggung jawab'])
    d.add_page_break()
    judul(d, 'F-02 Catatan Observasi dan Peta Proses Sekarang', 2)
    kotak_isian(d, ['Unit, tanggal, dan pengamat', 'Proses yang diikuti', 'Pertanyaan observasi'], tinggi=0.8)
    tabel(d, ['No', 'Langkah', 'Pelaksana', 'Alat', 'Waktu kerja', 'Waktu tunggu', 'Masalah yang terlihat'],
          [(str(i), '', '', '', '', '', '') for i in range(1, 11)], [0.8, 4.0, 2.4, 2.2, 1.8, 1.8, 4.0], 8.5, tengah={0},
          zebra=False, tinggi=0.75)
    para(d, 'Alat: kertas, Excel, WhatsApp, surel, aplikasi. Waktu tunggu: lama berkas diam sebelum langkah berikutnya.', 8.5,
         False, ABU)
    kotak_isian(d, [('Temuan utama', 1.8), ('Ucapan pelaksana yang penting (tanpa nama)', 1.8)])
    d.add_page_break()
    judul(d, 'F-03 Rumusan Masalah', 2)
    kotak_isian(d, [('Bagaimana kita bisa ...', 1.4), 'Unit pemilik proses',
                    ('Akar masalah (kenapa pertama sampai kelima)', 3.0), ('Ukuran awal: angka, sumber, dan tanggal', 1.4),
                    ('Ukuran berhasil yang disepakati', 1.4), ('Persetujuan unit: nama jabatan, tanda tangan, tanggal', 1.6)])
    d.add_page_break()
    judul(d, 'F-04 Memo Rekomendasi', 2)
    kotak_isian(d, ['Kepada', 'Dari', 'Tanggal', 'Perihal', ('Masalah (satu paragraf, dari F-03)', 1.6),
                    ('Bukti dan sumber angka', 1.4)], tinggi=0.7)
    tabel(d, ['Opsi', 'Langkah ESAD', 'Untung', 'Rugi', 'Biaya dan waktu'], [(str(i), '', '', '', '') for i in range(1, 4)],
          [1.2, 3.4, 4.2, 4.2, 4.0], 8.5, tengah={0}, zebra=False, tinggi=1.2)
    kotak_isian(d, [('Rekomendasi dan alasannya', 1.4), 'Pelaksana dan unit pemegang solusi', 'Tenggat',
                    'Ukuran berhasil', ('Keputusan Kepala BNPB: setuju, tidak setuju, atau ubah', 1.4),
                    'Paraf dan tanggal'], tinggi=0.8)
    d.add_page_break()
    judul(d, 'F-05 Register Solusi', 2)
    tabel(d, ['No', 'Nomor masalah', 'Solusi dan langkah ESAD', 'Unit pemegang', 'Tanggal serah', 'Ukuran awal',
              'Bulan pertama', 'Bulan ketiga', 'Status'],
          [(str(i), '', '', '', '', '', '', '', '') for i in range(1, 9)],
          [0.7, 1.6, 3.6, 2.1, 1.6, 2.0, 1.8, 1.8, 1.8], 8, tengah={0}, zebra=False, tinggi=1.1)
    para(d, 'Status: berjalan, berhenti, atau dicabut. Koordinator Tim mengisi kolom pelajaran pada Register Masalah saat menutup masalah.', 8.5,
         False, ABU)
    d.add_page_break()
    judul(d, 'F-06 Lembar Pesanan Paparan', 2)
    kotak_isian(d, ['Acara, tanggal, dan jam tampil', 'Penyaji', 'Audiens', 'Durasi dan jumlah slide paling banyak',
                    ('Tiga pesan kunci', 1.8), ('Data wajib dan sumbernya', 1.4), 'Yang tidak boleh dimuat',
                    'Bentuk (PPTX, PDF, cetak) dan bahasa', 'Tenggat kerangka, draf, dan final',
                    'Pemesan, penyusun, dan pemeriksa'])
    d.add_page_break()
    judul(d, 'F-07 Lembar Kaizen', 2)
    kotak_isian(d, ['Tanggal rapat', ('Kerja ulang atau hambatan yang dipilih', 1.4), 'Berapa kali terjadi pekan ini',
                    ('Akar masalah', 1.6), ('Perbaikan kecil yang dicoba', 1.4), 'Penanggung jawab dan tanggal periksa',
                    ('Hasil sesudah dicoba', 1.4),
                    'Dijadikan standar di mana (SOP, daftar periksa, atau pemeriksa otomatis)'])

    # ---- lampiran B: glosarium
    d.add_page_break()
    judul(d, 'Lampiran B. Glosarium')
    tabel(d, ['Istilah', 'Arti'], GLOSARIUM, [4.0, 13.0], 9, tebal0=True)

    cp = d.core_properties
    cp.title = 'Peta Proses Bisnis dan SOP Tim Ahli dan Tim Sus IT BNPB'; cp.author = 'BNPB'; cp.language = 'id-ID'
    KELUAR.mkdir(exist_ok=True)
    jd, jp = KELUAR / f'{NAMA}.docx', KELUAR / f'{NAMA}.pdf'
    d.save(jd)
    # perbarui daftar isi lalu ekspor PDF lewat Word; jalur lewat env, bukan disisipkan ke skrip
    ps = ("$w=New-Object -ComObject Word.Application; $w.Visible=$false; "
          "try { $d=$w.Documents.Open($env:DOC_IN); $d.TablesOfContents.Item(1).Update(); $d.Save(); "
          "$d.ExportAsFixedFormat($env:PDF_OUT,17); $d.Close(0) } finally { $w.Quit() }")
    env = dict(os.environ, DOC_IN=str(jd), PDF_OUT=str(jp))
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, env=env)
    print(jd); print(jp)


if __name__ == '__main__':
    main()
