"""Rencana waktu penerbangan Hercules C-130J Halim ke Aceh (SIM Banda Aceh atau Rembele Bener Meriah), Kamis 10 Des 2026.

Permintaan grup 8 Des 2026 malam: jam mendarat terbaik antara 06.00 dan 18.00 WIB beserta alasannya.
Revisi 2 memuat dua opsi mendarat pukul 15.00; Revisi 3 (pemilik 8 Des 2026) kembali ke isi Revisi 1 tanpa opsi,
kop tanpa baris unit, tanpa baris Penyusun, dan kalimat netral tanpa "Tim menyarankan".
Masukan: prakiraan per jam Open-Meteo tiga model (ECMWF IFS 0,25, GFS, ICON) di masukan/, ditarik 8 Des 2026 malam.
Batas kab/kota dari public/data/inarisk/kab.geojson.

    py -3.14 data/laporan-bnpb/insidental/penerbangan-aceh-2026-12-10/buat_dokumen.py
"""
import json
import statistics
import subprocess
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import docx
import matplotlib
matplotlib.use('Agg')
import matplotlib.patches as mp
import matplotlib.pyplot as plt
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import uji_metar

SINI = Path(__file__).resolve().parent
REPO = SINI.parents[3]
MASUKAN = SINI / 'masukan'
KELUAR = SINI / 'Revisi 6'
NAMA = 'Rencana Waktu Penerbangan C-130J Halim ke Aceh 101226'
LOGO_BNPB = SINI.parent / 'konflik-mimika-2026-12-05' / 'laporan-penanganan' / 'bahan' / 'logo-bnpb.png'
LOGO_KRIS = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/logo-bersama/kris-logo.png'
KAB = REPO / 'public' / 'data' / 'inarisk' / 'kab.geojson'

# gaya formulir dinas (lihat konflik-mimika format-pendataan): Arial, hitam, kepala tabel abu, isi 9, tabel 8, judul 12
F, HITAM, KEPALA, SUB = 'Arial', '000000', 'D9D9D9', 'F2F2F2'
PT_ISI, PT_TABEL = 9, 8
LEBAR = 17.4
WARNA = {'sim': '#1f3864', 'rembele': '#b45309'}   # garis rute di peta
GARIS = {'sim': '-', 'rembele': '--'}

MODEL = (('ecmwf_ifs025', 'ECMWF'), ('gfs_seamless', 'GFS'), ('icon_seamless', 'ICON'))
BANDARA = {
    'sim': dict(nama='Sultan Iskandar Muda, Banda Aceh', pendek='SIM Banda Aceh', ll=(5.5236, 95.4206), elev='± 20 m'),
    'rembele': dict(nama='Rembele, Bener Meriah', pendek='Rembele Bener Meriah', ll=(4.7211, 96.8494),
                    elev='± 1.250 m'),
}
HALIM = (-6.2666, 106.891)
JAM = range(6, 19)

# asumsi waktu terbang C-130J: jelajah ± 590 km/jam (± 320 knot), rute 8% lebih panjang dari garis lurus, 20 menit taksi dan pendekatan
JELAJAH, FAKTOR_RUTE, TAMBAH_MENIT = 590, 1.08, 20
TIBA_TERBAIK = {'sim': (9, 0), 'rembele': (9, 30)}


def muat_model(kode, hari=''):
    hasil = {}
    for m, label in MODEL:
        h = json.loads((MASUKAN / f'{kode}_{m}{hari}.json').read_text())['hourly']
        hasil[label] = {int(t[11:13]): {k: h[k][i] for k in h if k != 'time'} for i, t in enumerate(h['time'])}
    return hasil


def nilai_jam(data, j):
    """Satu baris per jam: awan rendah rata-rata tiga model, peluang hujan terbesar ECMWF dan GFS
    (ICON di sini hampir selalu 0%), embusan terbesar, kabut bila ada model berkode 45/48."""
    rendah = statistics.mean(data[m][j]['cloud_cover_low'] for _, m in MODEL)
    hujan = max(data[m][j]['precipitation_probability'] for m in ('ECMWF', 'GFS'))
    embus = max(data[m][j]['wind_gusts_10m'] for _, m in MODEL)
    kabut = any(data[m][j]['weather_code'] in (45, 48) for _, m in MODEL)
    if hujan >= 60 or rendah >= 70 or embus >= 40:
        kelas = 'Hindari'
    elif hujan >= 30 or rendah >= 40 or kabut:
        kelas = 'Waspada'
    else:
        kelas = 'Baik'
    return dict(rendah=rendah, hujan=hujan, embus=embus, kabut=kabut, kelas=kelas,
                **{f'h_{m}': data[m][j]['precipitation_probability'] for _, m in MODEL},
                **{f'r_{m}': data[m][j]['cloud_cover_low'] for _, m in MODEL},
                **{f'p_{m}': data[m][j]['precipitation'] for _, m in MODEL})


def jarak_km(a, b):
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    return 6371 * 2 * asin(sqrt(sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2))


def jam_teks(menit):
    return f'{menit // 60:02d}.{menit % 60:02d}'


def lama_teks(menit):
    return f'{menit // 60} jam {menit % 60} menit'


def angka(x, d=1):
    return f'{x:.{d}f}'.replace('.', ',')


# ---------- Word
def huruf(run, pt=PT_ISI, tebal=False):
    run.font.name = F; run.font.size = Pt(pt); run.font.bold = tebal
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), F)
    run.font.color.rgb = RGBColor.from_string(HITAM)
    return run


def para(d, teks='', pt=PT_ISI, tebal=False, rata=WD_ALIGN_PARAGRAPH.JUSTIFY, sebelum=0, sesudah=4, kiri=0):
    p = d.add_paragraph(); p.alignment = rata
    pf = p.paragraph_format; pf.space_before = Pt(sebelum); pf.space_after = Pt(sesudah); pf.left_indent = Cm(kiri)
    if teks:
        huruf(p.add_run(teks), pt, tebal)
    return p


def butir(d, nomor, teks, kiri=0.6):
    p = para(d, sesudah=3, kiri=kiri)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    potong = [(teks, False)] if isinstance(teks, str) else teks   # teks polos atau daftar (potongan, tebal)
    huruf(p.add_run(f'{nomor}\t'))
    for isi, tebal in potong:
        huruf(p.add_run(isi), tebal=tebal)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(kiri))
    return p


def ganti_halaman(d):
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def arsir(sel, hexa):
    tc = sel._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexa)
    tc.append(sh)


def isi_sel(sel, teks, tebal=False, rata=WD_ALIGN_PARAGRAPH.CENTER, pt=PT_TABEL):
    p = sel.paragraphs[0]; p.alignment = rata; p.paragraph_format.space_after = Pt(0)
    huruf(p.add_run(str(teks)), pt, tebal)
    sel.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def garis_tabel(t):
    tblPr = t._tbl.tblPr; b = OxmlElement('w:tblBorders')
    for sisi in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{sisi}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), HITAM)
        b.append(e)
    tblPr.append(b)


def lebar_kolom(t, lebar):
    t.autofit = False
    tblPr = t._tbl.tblPr; lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), lebar):
        gc.set(qn('w:w'), str(int(w * 567)))
    for r in t.rows:
        for c, w in zip(r.cells, lebar):
            c.width = Cm(w)


def muat(teks, cm, pt=PT_TABEL):
    # judul kolom tidak boleh terpotong di tengah kata (pemilik 5 Des 2026)
    import pymupdf
    for kata in teks.split():
        perlu = pymupdf.get_text_length(kata, 'hebo', pt) / 28.35 + 0.25
        assert perlu <= cm, f'kata "{kata}" di "{teks}" butuh {perlu:.2f} cm, sel cuma {cm:.2f} cm'


def tabel(d, kepala, baris, lebar, rata_isi=None, tebal_baris=()):
    assert abs(sum(lebar) - LEBAR) < 0.05, sum(lebar)
    t = d.add_table(rows=1 + len(baris), cols=len(kepala)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    garis_tabel(t); lebar_kolom(t, lebar)
    for c, k, w in zip(t.rows[0].cells, kepala, lebar):
        muat(k, w); isi_sel(c, k, True); arsir(c, KEPALA)   # kepala tabel selalu rata tengah
    for n, (r, isi) in enumerate(zip(t.rows[1:], baris)):
        for i, (c, v) in enumerate(zip(r.cells, isi)):
            isi_sel(c, v, tebal=n in tebal_baris, rata=(rata_isi or {}).get(i, WD_ALIGN_PARAGRAPH.CENTER))
            if str(v) == 'Hindari':
                arsir(c, KEPALA)
            elif str(v) == 'Waspada':
                arsir(c, SUB)
    return t


def kepala_halaman(sek):
    k = sek.header
    t = k.add_table(rows=1, cols=3, width=Cm(LEBAR))
    t.rows[0].cells[0].paragraphs[0].add_run().add_picture(str(LOGO_BNPB), height=Cm(1.3))
    m = t.rows[0].cells[1].paragraphs[0]; m.alignment = WD_ALIGN_PARAGRAPH.CENTER
    huruf(m.add_run('BADAN NASIONAL PENANGGULANGAN BENCANA'), 11, True)   # tanpa baris unit (pemilik 8 Des 2026)
    muat('BADAN NASIONAL PENANGGULANGAN BENCANA', 11.2, 11)
    b = t.rows[0].cells[2].paragraphs[0]; b.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    b.add_run().add_picture(str(LOGO_KRIS), height=Cm(0.55))   # logo KRIS di tiap dokumen (pemilik 9 Nov 2026)
    lebar_kolom(t, (3.1, 11.2, 3.1))
    for c in t.rows[0].cells:
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    k.paragraphs[0]._element.getparent().remove(k.paragraphs[0]._element)
    g = k.add_paragraph(); g.paragraph_format.space_after = Pt(0)
    pPr = g._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr'); e = OxmlElement('w:bottom')
    for a, v in (('val', 'single'), ('sz', '12'), ('space', '1'), ('color', HITAM)):
        e.set(qn(f'w:{a}'), v)
    bdr.append(e); pPr.append(bdr)
    p = sek.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    huruf(p.add_run('Halaman '), PT_TABEL)
    for jenis, isi in (('begin', None), ('instr', ' PAGE '), ('separate', None), ('hasil', '1'), ('end', None)):
        r = p.add_run('1' if jenis == 'hasil' else ''); huruf(r, PT_TABEL)
        if jenis == 'instr':
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = isi; r._r.append(e)
        elif jenis != 'hasil':
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), jenis); r._r.append(e)


# ---------- grafik dan peta
def grafik(data, berkas):
    plt.rcParams['font.family'] = 'Arial'
    fig, sumbu = plt.subplots(1, 2, figsize=(7.2, 2.6), sharey=True)
    gaya = {'ECMWF': ('#1f3864', '-'), 'GFS': ('#7f7f7f', '--'), 'ICON': ('#000000', ':')}
    for ax, kode in zip(sumbu, ('sim', 'rembele')):
        jendela = [j for j in JAM if nilai_jam(data[kode], j)['kelas'] == 'Baik']
        if jendela:
            ax.axvspan(min(jendela) - 0.5, max(jendela) + 0.5, color='#d9d9d9', lw=0)
        for _, m in MODEL:
            ax.plot(list(JAM), [data[kode][m][j]['precipitation_probability'] for j in JAM],
                    color=gaya[m][0], ls=gaya[m][1], lw=1.4, label=m)
        ax.set_title(BANDARA[kode]['pendek'], fontsize=9, fontweight='bold')
        ax.set_xticks(list(JAM)[::2]); ax.set_xticklabels([f'{j:02d}' for j in list(JAM)[::2]], fontsize=7)
        ax.set_xlim(5.5, 18.5); ax.set_ylim(0, 105); ax.tick_params(labelsize=7)
        ax.set_xlabel('Jam (WIB)', fontsize=7); ax.grid(axis='y', color='#e5e5e5', lw=0.6)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    sumbu[0].set_ylabel('Peluang hujan (%)', fontsize=7)
    h, l = sumbu[0].get_legend_handles_labels()
    h.append(mp.Patch(color='#d9d9d9')); l.append('Jam kelas Baik')
    fig.legend(h, l, loc='lower center', ncol=4, fontsize=7, frameon=False)   # legenda rata tengah
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(berkas, dpi=220); plt.close(fig)


def gambar_kab(ax, fitur, sorot=()):
    for f in fitur:
        g = f['geometry']
        polis = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        warna = '#d9d9d9' if f['properties']['pcode'] in sorot else '#f2f2f2'
        for poli in polis:
            xs, ys = zip(*poli[0])
            ax.fill(xs, ys, facecolor=warna, edgecolor='#a6a6a6', lw=0.25, zorder=1)


def titik(ax, ll, teks, dx=0.0, dy=0.0, ha='left', tebal=False, simbol='o', ukuran=4):
    ax.plot(ll[1], ll[0], simbol, color='#000000', ms=ukuran, zorder=5)
    ax.text(ll[1] + dx, ll[0] + dy, teks, fontsize=7, ha=ha, va='center', zorder=6,
            fontweight='bold' if tebal else 'normal')


def peta(rencana, berkas):
    plt.rcParams['font.family'] = 'Arial'
    fitur = json.loads(KAB.read_text(encoding='utf-8'))['features']
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.5), gridspec_kw=dict(width_ratios=(0.85, 1.25)))
    sorot = ('1106', '1117')   # SIM di Aceh Besar, Rembele di Bener Meriah
    sim, rem = rencana['sim'], rencana['rembele']
    s, r = BANDARA['sim']['ll'], BANDARA['rembele']['ll']

    # kiri: Halim ke Aceh
    gambar_kab(a1, fitur, sorot)
    for kode in BANDARA:
        ll = BANDARA[kode]['ll']
        a1.plot([HALIM[1], ll[1]], [HALIM[0], ll[0]], color=WARNA[kode], lw=1.6, zorder=3, ls=GARIS[kode])
    titik(a1, HALIM, 'Halim Perdanakusuma', -0.5, -0.1, 'right', True, '^', 6)
    titik(a1, s, 'SIM', -0.25, 0.25, 'right', True)
    titik(a1, r, 'Rembele', 0.3, -0.15, 'left', True)
    a1.text(99.3, -1.2, f'± {sim["km"]:,.0f} km\n{lama_teks(sim["lama"])}'.replace(',', '.'),
            fontsize=7, color=WARNA['sim'], ha='right', va='center')
    a1.text(103.2, 1.0, f'± {rem["km"]:,.0f} km\n{lama_teks(rem["lama"])}'.replace(',', '.'),
            fontsize=7, color=WARNA['rembele'], ha='left', va='center')
    a1.set_xlim(94.5, 108.5); a1.set_ylim(-7.5, 6.6)
    a1.set_title('Rute udara dari Halim', fontsize=9, fontweight='bold')

    # kanan: dua bandara tujuan di Aceh
    gambar_kab(a2, fitur, sorot)
    titik(a2, s, f'Sultan Iskandar Muda\nketinggian {BANDARA["sim"]["elev"]}', 0.06, 0.15, 'left', True)
    titik(a2, r, f'Rembele\nketinggian {BANDARA["rembele"]["elev"]}', 0.08, 0.13, 'left', True)
    for nama, ll in (('Kota Banda Aceh', (5.42, 95.3)), ('Bener Meriah', (4.95, 96.95)),
                     ('Aceh Tengah', (4.42, 96.55)), ('Aceh Besar', (5.2, 95.7))):
        a2.text(ll[1], ll[0], nama, fontsize=6.5, color='#595959', ha='center', style='italic', zorder=2)
    a2.set_xlim(95.1, 97.6); a2.set_ylim(4.3, 5.85)
    a2.set_title('Bandara tujuan di Aceh', fontsize=9, fontweight='bold')

    for ax in (a1, a2):
        ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color('#7f7f7f'); sp.set_linewidth(0.6)
    h = [plt.Line2D([], [], color=WARNA['sim'], lw=1.6), plt.Line2D([], [], color=WARNA['rembele'], lw=1.6, ls='--'),
         mp.Patch(facecolor='#d9d9d9', edgecolor='#a6a6a6')]
    l = ['Halim ke Sultan Iskandar Muda', 'Halim ke Rembele', 'Kab/kota bandara tujuan']
    fig.legend(h, l, loc='lower center', ncol=3, fontsize=7, frameon=False)   # legenda rata tengah
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(berkas, dpi=220); plt.close(fig)


def main():
    KELUAR.mkdir(parents=True, exist_ok=True)
    data = {k: muat_model(k) for k in BANDARA}
    rencana = {}
    for kode, b in BANDARA.items():
        km = jarak_km(HALIM, b['ll'])
        lama = int(5 * round(((km * FAKTOR_RUTE / JELAJAH) * 60 + TAMBAH_MENIT) / 5))
        tiba = TIBA_TERBAIK[kode][0] * 60 + TIBA_TERBAIK[kode][1]
        e = uji_metar.era5(kode)
        klim = {j for j in JAM if e[j]['rendah'] / e[j]['n'] < 50 and e[j]['hujan'] / e[j]['n'] < 0.30}
        # jendela: jam berkelas Baik di prakiraan yang juga cerah menurut ERA5 Desember 2015-2025 (Revisi 5)
        baik = [j for j in JAM if nilai_jam(data[kode], j)['kelas'] == 'Baik' and j in klim]
        assert baik and baik == list(range(baik[0], baik[-1] + 1)), (kode, baik)
        assert baik[0] * 60 <= tiba < (baik[-1] + 1) * 60, (kode, baik, tiba)
        rencana[kode] = dict(km=round(km, -1), lama=lama, tiba=tiba, berangkat=tiba - lama, baik=baik)
    print({k: (v['km'], v['lama'], jam_teks(v['berangkat']), v['baik']) for k, v in rencana.items()})
    assert rencana['sim']['baik'] and rencana['rembele']['baik']
    sim, rem = rencana['sim'], rencana['rembele']

    d = docx.Document()
    sek = d.sections[0]
    sek.page_width, sek.page_height = Cm(21), Cm(29.7)
    sek.left_margin = sek.right_margin = Cm(1.8); sek.top_margin = Cm(2.8); sek.bottom_margin = Cm(1.5)
    sek.header_distance = Cm(0.8); sek.footer_distance = Cm(0.7)
    st = d.styles['Normal']; st.font.name = F; st.font.size = Pt(PT_ISI)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), F); st.paragraph_format.space_after = Pt(0)
    kepala_halaman(sek)

    para(d, 'RENCANA WAKTU PENERBANGAN', 12, True, WD_ALIGN_PARAGRAPH.CENTER, sebelum=4, sesudah=0)
    para(d, 'HALIM PERDANAKUSUMA KE ACEH', 12, True, WD_ALIGN_PARAGRAPH.CENTER, sesudah=10)

    ident = [('Hari, tanggal terbang', 'Kamis, 10 Desember 2026'), ('Pesawat', 'Hercules C-130J'),
             ('Bandara asal', 'Halim Perdanakusuma, Jakarta'),
             ('Bandara tujuan', 'Sultan Iskandar Muda, Banda Aceh, atau Rembele, Bener Meriah'),
             ('Rentang kajian', '06.00 sampai 18.00 WIB'),
             ('Sumber prakiraan', 'Model cuaca global ECMWF, GFS, dan ICON, keluaran 8 Desember 2026 malam'),
             ('Pembanding', 'Laporan cuaca bandara (METAR) Sultan Iskandar Muda dan reanalisis ERA5')]
    t = d.add_table(rows=len(ident), cols=3); lebar_kolom(t, (4.0, 0.4, 13.0))
    for r, (k, v) in zip(t.rows, ident):
        isi_sel(r.cells[0], k, rata=WD_ALIGN_PARAGRAPH.LEFT, pt=PT_ISI)
        isi_sel(r.cells[1], ':', pt=PT_ISI)
        isi_sel(r.cells[2], v, rata=WD_ALIGN_PARAGRAPH.LEFT, pt=PT_ISI)
    para(d, sesudah=6)

    # A. Kesimpulan
    jendela = lambda r, s=' sampai ': f'{min(r["baik"]):02d}.00{s}{max(r["baik"]) + 1:02d}.00'
    para(d, 'A. KESIMPULAN', 10, True, WD_ALIGN_PARAGRAPH.LEFT, sebelum=4, sesudah=4)
    # kesimpulan mudah dipindai: kata kunci dan jam tebal (pemilik 8 Des 2026)
    butir(d, '1.', [('Sultan Iskandar Muda, Banda Aceh: ', True), ('waktu mendarat terbaik jatuh pada pukul ', False),
                    (f'{jendela(sim)} WIB', True), ('. Pesawat berangkat dari Halim pukul ', False),
                    (f'{jam_teks(sim["berangkat"])} WIB', True), (' dan mendarat sekitar pukul ', False),
                    (f'{jam_teks(sim["tiba"])} WIB', True), ('.', False)])
    butir(d, '2.', [('Rembele, Bener Meriah: ', True), ('waktu mendarat terbaik jatuh pada pukul ', False),
                    (f'{jendela(rem)} WIB', True), ('. Pesawat berangkat dari Halim pukul ', False),
                    (f'{jam_teks(rem["berangkat"])} WIB', True), (' dan mendarat sekitar pukul ', False),
                    (f'{jam_teks(rem["tiba"])} WIB', True), ('.', False)])
    butir(d, '3.', [('Risiko naik mulai siang. ', True),
                    ('Di SIM, petir atau awan CB muncul ', False), ('tiga kali lebih sering', True),
                    (' pada sore hari daripada pagi, sehingga pendaratan sore ', False),
                    ('masih mungkin tetapi berisiko lebih tinggi', True),
                    ('. Di Rembele, hujan sore jauh lebih sering dan awan rendah menutup bandara pegunungan, sehingga '
                     'pesawat ', False), ('sebaiknya tidak mendarat sesudah pukul 12.00 WIB', True), ('.', False)])
    para(d, sesudah=4)
    tabel(d, ['Bandara tujuan', 'Jarak dari Halim', 'Lama terbang', 'Jam mendarat terbaik', 'Saran berangkat',
              'Perkiraan mendarat'],
          [[BANDARA[k]['pendek'], f'± {r["km"]:,.0f} km'.replace(',', '.'), lama_teks(r['lama']),
            f'{jendela(r, "–")} WIB', f'{jam_teks(r["berangkat"])} WIB', f'{jam_teks(r["tiba"])} WIB']
           for k, r in rencana.items()],
          [3.4, 2.6, 2.8, 3.4, 2.6, 2.6], {0: WD_ALIGN_PARAGRAPH.LEFT})

    # B. Prakiraan per jam
    para(d, 'B. PRAKIRAAN CUACA PER JAM', 10, True, WD_ALIGN_PARAGRAPH.LEFT, sebelum=10, sesudah=4)
    para(d, 'Prakiraan per jam berasal dari tiga model cuaca global untuk titik tiap bandara. Grafik berikut '
            'menampilkan peluang hujan tiap model. Arsir abu menandai jam berkelas Baik.', sesudah=4)
    png = SINI / 'grafik_peluang_hujan.png'
    grafik(data, png)
    pg = d.add_paragraph(); pg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pg.add_run().add_picture(str(png), width=Cm(LEBAR))
    kepala = ['Jam (WIB)', 'Awan rendah ECMWF (%)', 'Awan rendah GFS (%)', 'Awan rendah ICON (%)',
              'Peluang hujan ECMWF (%)', 'Peluang hujan GFS (%)', 'Peluang hujan ICON (%)',
              'Embusan angin (km/jam)', 'Kelas']
    lebar = [1.6, 1.9, 1.9, 1.9, 2.0, 2.0, 2.0, 2.1, 2.0]
    for nomor, kode in (('1', 'sim'), ('2', 'rembele')):
        b = BANDARA[kode]
        if nomor == '1':   # dua tabel per jam utuh di satu halaman
            ganti_halaman(d)
        para(d, f'B.{nomor} {b["nama"]} (ketinggian {b["elev"]})', PT_ISI, True, WD_ALIGN_PARAGRAPH.LEFT,
             sebelum=8, sesudah=3)
        baris = []
        for j in JAM:
            v = nilai_jam(data[kode], j)
            baris.append([f'{j:02d}.00', v['r_ECMWF'], v['r_GFS'], v['r_ICON'], v['h_ECMWF'], v['h_GFS'], v['h_ICON'],
                          f'{v["embus"]:.0f}', v['kelas']])
        tabel(d, kepala, baris, lebar)
    para(d, 'Keterangan:', PT_TABEL, True, WD_ALIGN_PARAGRAPH.LEFT, sebelum=4, sesudah=1)
    for teks in ('Baik: peluang hujan ECMWF dan GFS di bawah 30%, awan rendah (rata-rata tiga model) di bawah 40%, dan '
                 'tidak ada model yang memprakirakan kabut.',
                 'Waspada: peluang hujan 30% sampai 59%, awan rendah 40% sampai 69%, atau ada model yang memprakirakan kabut.',
                 'Hindari: peluang hujan 60% ke atas, awan rendah 70% ke atas, atau embusan angin 40 km/jam ke atas.',
                 'Awan rendah: tutupan awan di bawah ketinggian sekitar 2 km yang paling mengganggu jarak pandang saat '
                 'pendekatan. Embusan angin: nilai terbesar dari tiga model.',
                 'Jam mendarat terbaik di bagian A menggabungkan kelas prakiraan ini dengan catatan cuaca masa lalu di '
                 'bagian C.'):
        para(d, teks, PT_TABEL, sesudah=1)

    # C. Pembanding catatan cuaca masa lalu (Revisi 5, uji_metar.py)
    ganti_halaman(d)
    mt, er = uji_metar.metar(), uji_metar.era5('rembele')
    hari = min(mt[j]['n'] for j in JAM)
    blok = ((6, 8), (9, 11), (12, 14), (15, 17))
    m = lambda a, b, k: round(100 * sum(mt[j][k] for j in range(a, b + 1)) / sum(mt[j]['n'] for j in range(a, b + 1)))
    e = lambda a, b, k, x=1: round(x * sum(er[j][k] for j in range(a, b + 1)) / sum(er[j]['n'] for j in range(a, b + 1)))
    para(d, 'C. PEMBANDING CATATAN CUACA MASA LALU', 10, True, WD_ALIGN_PARAGRAPH.LEFT, sesudah=4)
    para(d, 'Bagian ini menguji pola prakiraan dengan dua catatan cuaca bulan basah (November sampai Januari):', sesudah=3)
    butir(d, '1.', f'Laporan cuaca resmi bandara (METAR) Sultan Iskandar Muda per jam, November 2025 sampai awal '
                   f'Desember 2026, sekitar {hari} hari pada bulan basah.')
    butir(d, '2.', 'Reanalisis ERA5, yaitu rekonstruksi cuaca masa lalu dari model yang dikoreksi dengan pengamatan, '
                   'untuk Desember 2015 sampai 2025. Rembele tidak memiliki METAR di arsip internasional, sehingga ERA5 '
                   'menjadi satu-satunya pembanding untuk Rembele. Di SIM, pola harian ERA5 sejalan dengan METAR.')
    para(d, sesudah=3)
    tabel(d, ['Jam (WIB)', 'Hujan di SIM, METAR (%)', 'Petir atau awan CB di SIM, METAR (%)',
              'Awan rendah Rembele, ERA5 (%)', 'Jam berhujan Rembele, ERA5 (%)'],
          [[f'{a:02d}.00–{b:02d}.00', m(a, b, 'hujan'), m(a, b, 'badai'), e(a, b, 'rendah'), e(a, b, 'hujan', 100)]
           for a, b in blok],
          [3.0, 3.6, 3.6, 3.6, 3.6])
    para(d, 'Keterangan: persen menyatakan bagian jam pengamatan dengan kejadian tersebut. Jam berhujan ERA5: hujan '
            '0,5 mm per jam atau lebih. Awan rendah ERA5: rata-rata tutupan.', PT_TABEL, sebelum=3, sesudah=6)
    butir(d, '3.', f'Di SIM, petir atau awan CB muncul pada {m(15, 17, "badai")}% jam pukul 15.00 sampai 17.00 WIB, tiga '
                   f'kali lebih sering daripada pukul 09.00 sampai 11.00 WIB ({m(9, 11, "badai")}%). Hujan di landasan '
                   f'sendiri tetap jarang, sekitar {m(15, 17, "hujan")}% jam pada sore hari. Peluang hujan 80% sampai 90% '
                   'pada prakiraan menggambarkan hujan di kawasan sekitar, bukan hujan yang pasti menimpa landasan.')
    butir(d, '4.', f'Di Rembele, awan rendah rata-rata {e(6, 8, "rendah")}% pada pukul 06.00 sampai 08.00 WIB dan baru '
                   f'turun ke {e(9, 11, "rendah")}% pada pukul 09.00 sampai 11.00 WIB. Hujan sore jauh lebih sering '
                   f'daripada di SIM ({e(15, 17, "hujan", 100)}% jam pada pukul 15.00 sampai 17.00 WIB). Jendela Rembele '
                   'karena itu baru terbuka pukul 09.00 WIB.')
    butir(d, '5.', 'Catatan METAR SIM baru mencakup sekitar 13 bulan. ERA5 memakai kotak data sekitar 25 km, sehingga '
                   'kabut lembah yang sempit di sekitar Rembele bisa luput dari catatannya.')
    assert m(15, 17, 'badai') >= 2.5 * m(9, 11, 'badai') and e(6, 8, 'rendah') > e(9, 11, 'rendah')

    # D. Alasan
    para(d, 'D. ALASAN', 10, True, WD_ALIGN_PARAGRAPH.LEFT, sebelum=10, sesudah=4)
    butir(d, '1.', 'Awan hujan tumbuh mulai siang. ECMWF dan GFS sepakat peluang hujan naik sejak pukul 11.00 sampai '
                   '12.00 WIB dan mencapai 90% sampai 100% di Rembele pada pukul 13.00 sampai 18.00 WIB. Pola ini lazim '
                   'pada musim hujan, ketika pemanasan siang mengangkat uap air menjadi awan hujan.')
    butir(d, '2.', 'Rembele perlu menunggu awan rendah pagi menipis. Bandara ini berada di dataran tinggi sekitar 1.250 m. '
                   'ECMWF memprakirakan awan rendah 83% sampai 86% pada pukul 06.00 sampai 07.00 WIB, lalu turun ke 33% '
                   'pada pukul 10.00 WIB. Catatan masa lalu menunjukkan awan rendah pagi di Rembele baru menipis sekitar '
                   'pukul 09.00 WIB, sehingga jendelanya berlangsung pukul 09.00 sampai 11.00 WIB sebelum hujan siang.')
    butir(d, '3.', 'Banda Aceh paling cerah pada pagi hari. ECMWF dan GFS memberi tutupan awan 16% sampai 33% pada '
                   'pukul 07.00 sampai 09.00 WIB. ICON memprakirakan kabut tipis pada pukul 06.00 sampai 07.00 WIB yang '
                   'hilang pada pukul 08.00 WIB. Catatan METAR menunjukkan kabut pagi di SIM jarang terjadi.')
    butir(d, '4.', 'Angin permukaan pagi di kedua bandara lemah. Embusan terbesar pada jam berkelas Baik tetap di bawah '
                   '30 km/jam.')
    butir(d, '5.', 'Halim cerah pada pagi hari. ECMWF memberi peluang hujan di bawah 15% pada pukul 05.00 sampai '
                   '09.00 WIB, sehingga jam berangkat subuh tidak terganggu hujan.')

    # E. Asumsi dan tindak lanjut
    para(d, 'E. ASUMSI DAN TINDAK LANJUT', 10, True, WD_ALIGN_PARAGRAPH.LEFT, sebelum=8, sesudah=4)
    butir(d, '1.', f'Lama terbang memakai kecepatan jelajah C-130J sekitar {JELAJAH} km/jam (± 320 knot), rute '
                   f'{round((FAKTOR_RUTE - 1) * 100)}% lebih panjang dari garis lurus, dan tambahan {TAMBAH_MENIT} menit '
                   'untuk taksi dan pendekatan. Angin di ketinggian jelajah dapat menggeser waktu tiba.')
    butir(d, '2.', 'Saran berangkat memberi cadangan waktu. Bila keberangkatan mundur 30 sampai 60 menit karena muat '
                   'barang atau antrean, pesawat masih mendarat sebelum hujan siang.')
    butir(d, '3.', 'Untuk Rembele, operator pesawat perlu memeriksa berat muatan terhadap ketinggian bandara dan '
                   'panjang landasan, karena udara tipis di ketinggian 1.250 m menurunkan daya angkat.')
    butir(d, '4.', 'Prakiraan ini berjarak dua hari dari hari terbang. Prakiraan baru keluar pada Rabu malam, '
                   '9 Desember 2026, dan METAR serta TAF BMKG pada Kamis pagi menjadi pembanding akhirnya.')
    butir(d, '5.', 'Tim Operasi Modifikasi Cuaca memantau pergerakan awan di Banda Aceh dan Bener Meriah pada jam yang sama.')
    butir(d, '6.', 'Dokumen ini merupakan bahan perencanaan. Keputusan terbang tetap berada pada penerbang dan pengatur '
                   'lalu lintas udara.')

    docx_path = KELUAR / f'{NAMA}.docx'
    d.save(docx_path)
    pdf_path = KELUAR / f'{NAMA}.pdf'
    ps = (f"$w=New-Object -ComObject Word.Application; $w.Visible=$false; "
          f"$d=$w.Documents.Open('{docx_path}'); $d.ExportAsFixedFormat('{pdf_path}',17); $d.Close(0); $w.Quit()")
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
    print(docx_path); print(pdf_path)


if __name__ == '__main__':
    main()
