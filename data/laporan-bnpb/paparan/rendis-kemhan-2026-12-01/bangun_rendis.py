"""Atur ulang Lampiran Rendis Kemhan per provinsi sesuai keseringan bencana DIBI.

Total tiap barang per provinsi (baris kab/kota) tetap; baris Provinsi tidak diubah; HT tidak diubah.
Velbed, Genset, Tenda Pleton: semua jenis bencana. Perahu: banjir, banjir bandang, banjir+longsor,
rob, gelombang. Pompa: karhutla. Tiap kab/kota tetap dapat jatah minimum, sisanya sebanding kejadian.

Jalankan: py -3.14 bangun_rendis.py   (masukan/ -> Revisi 7/ ... (Colored).xlsx); tambah --tanpa-warna untuk (Uncolored)
"""
import csv, re, sys, collections, copy, json
import openpyxl
from openpyxl.styles import Alignment
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

import os
SINI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(SINI, "..", "..", "..", "kajian-bnpb", "data", "skenario-hidromet"))
WARNA = '--tanpa-warna' not in sys.argv
ARG = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARG[0] if len(ARG) > 0 else os.path.join(SINI, "masukan", "Lampiran Rendis Kemhan Ori.xlsx")
DST = ARG[1] if len(ARG) > 1 else os.path.join(
    SINI, "Revisi 7", "Lampiran Rendis Kemhan (Colored).xlsx" if WARNA else "Lampiran Rendis Kemhan (Uncolored).xlsx")
TH0, TH1 = 2016, 2026  # 2016 s.d. 23 Okt 2026
NTH = 10.8

JENIS = {'banjir': 'Banjir', 'banjir_bandang': 'Banjir bandang', 'banjir_longsor': 'Banjir disertai longsor',
         'longsor': 'Tanah longsor', 'cuaca_ekstrem': 'Cuaca ekstrem', 'gelombang_abrasi': 'Gelombang ekstrem dan abrasi',
         'rob': 'Rob', 'kekeringan': 'Kekeringan', 'karhutla': 'Karhutla', 'gempa': 'Gempa bumi',
         'tsunami': 'Tsunami', 'gunungapi': 'Erupsi gunung api', 'gempa_tsunami': 'Gempa dan tsunami'}
AIR = {'banjir', 'banjir_bandang', 'banjir_longsor', 'rob', 'gelombang_abrasi'}


def kunci(s):
    s = s.lower().replace('kep.', 'kepulauan ').replace('kabupaten', '').replace('kab.', '').replace('kota adm.', '').replace('kota', 'kota ')
    s = re.sub(r'[^a-z]', '', s)
    return s


frek = collections.defaultdict(lambda: collections.defaultdict(float))
nama_dibi = {}
for f in ('dibi_kab_tahun.csv', 'dibi_geologi_kab_tahun.csv'):
    for r in csv.DictReader(open(os.path.join(REPO, f), encoding='utf8')):
        if TH0 <= int(r['tahun']) <= TH1:
            frek[r['kode']][r['jenis']] += float(r['kejadian'])
for r in csv.DictReader(open(os.path.join(REPO, "dibi_kab.csv"), encoding='utf8')):
    nama_dibi[r['kode']] = (r['nama'], r['prov'])
# indeks nama: kota vs kab dibedakan
idx = {}
for kode, (nm, prov) in nama_dibi.items():
    k = ('kota' if nm.lower().startswith('kota') else 'kab') + kunci(nm.replace('Kota', '', 1) if nm.lower().startswith('kota') else nm)
    idx[(prov, k)] = kode
    idx.setdefault(('*', k), kode)

ALIAS = {'tanjungbalai': 'tanjungbalai', 'gunungsitoli': 'gunungsitoli'}

wb = openpyxl.load_workbook(SRC)
ws = wb.worksheets[0]
ws.title = 'Kebutuhan Peralatan'
# kelompok provinsi
grup = collections.OrderedDict()
for r in range(16, ws.max_row + 1):
    prov, kab = ws.cell(r, 2).value, ws.cell(r, 3).value
    if prov and kab and not str(kab).startswith('Provinsi'):
        grup.setdefault(prov, []).append(r)

prov_kode = {}
for kode, (nm, p) in nama_dibi.items():
    pass

tak_cocok = []
def cari(prov_rows, nama):
    jenis = 'kota' if nama.lower().startswith('kota') else 'kab'
    k = jenis + kunci(re.sub(r'^(Kabupaten|Kota)\s+', '', nama))
    # tebak kode provinsi dari kab lain yang cocok
    hit = [v for (p, kk), v in idx.items() if kk == k and p != '*']
    return hit


# cocokkan dengan memakai mayoritas kode provinsi
cocok = {}
for prov, rows in grup.items():
    cand = {r: cari(rows, ws.cell(r, 3).value) for r in rows}
    pk = collections.Counter(nama_dibi[c][1] for v in cand.values() for c in v).most_common(1)
    pk = pk[0][0] if pk else None
    for r, v in cand.items():
        pil = [c for c in v if nama_dibi[c][1] == pk] or v
        if len(pil) == 1:
            cocok[r] = pil[0]
        else:
            tak_cocok.append((prov, ws.cell(r, 3).value, pil))

if tak_cocok:
    for t in tak_cocok:
        print('TAK COCOK', t)

KOL = {'Velbed': 4, 'Genset': 5, 'Perahu': 6, 'Tenda Pleton': 7, 'Pompa Karhutla': 8}
MIN = {'Velbed': 5, 'Genset': 1, 'Perahu': 2, 'Tenda Pleton': 2, 'Pompa Karhutla': 1}


def bobot(kode, barang):
    f = frek.get(kode, {})
    if barang == 'Perahu':
        return sum(v for j, v in f.items() if j in AIR)
    if barang == 'Pompa Karhutla':
        return f.get('karhutla', 0.0)
    return sum(f.values())


def bagi(total, rows, w, mn, cap):
    """Minimum per baris, sisa sebanding bobot, paling banyak cap per baris; kelebihan dibagi ke yang lain."""
    n = len(rows)
    if total < mn * n:
        mn = total // n
    if sum(w) <= 0:
        return None
    cap = max(cap, -(-total // n))
    hasil = [mn] * n
    sisa = total - mn * n
    bebas = set(range(n))
    while sisa > 0 and bebas:
        sw = sum(w[i] for i in bebas)
        if sw <= 0:
            sw, wl = len(bebas), {i: 1 for i in bebas}
        else:
            wl = {i: w[i] for i in bebas}
        raw = {i: sisa * wl[i] / sw for i in bebas}
        tambah = {i: int(raw[i]) for i in bebas}
        kurang = sisa - sum(tambah.values())
        for i in sorted(bebas, key=lambda i: (raw[i] - tambah[i], w[i]), reverse=True)[:kurang]:
            tambah[i] += 1
        sisa = 0
        for i in list(bebas):
            v = hasil[i] + tambah[i]
            if v >= cap:
                sisa += v - cap
                hasil[i] = cap
                bebas.discard(i)
            else:
                hasil[i] = v
    assert sum(hasil) == total
    return hasil


lama = {r: {b: ws.cell(r, c).value for b, c in KOL.items()} for rows in grup.values() for r in rows}
baru = {r: dict(v) for r, v in lama.items()}
for prov, rows in grup.items():
    rs = [r for r in rows if r in cocok]
    for b, c in KOL.items():
        tot = sum(lama[r][b] for r in rs)
        hasil = bagi(tot, rs, [bobot(cocok[r], b) for r in rs], MIN[b], 2 * max(lama[r][b] for r in rs))
        if hasil:
            for r, v in zip(rs, hasil):
                baru[r][b] = v


def fmt(x):
    """Kejadian per tahun dibulatkan; di bawah 1 ditulis '< 1' (pemilik 1 Des 2026)."""
    x = x / NTH
    if x < 1:
        return "< 1"  # spasi tak terputus: "<" dan "1" tidak pisah baris
    return str(int(x + 0.5))


NAMA_PENDEK = {'Velbed': 'velbed', 'Genset': 'genset', 'Tenda Pleton': 'tenda', 'Perahu': 'perahu', 'Pompa Karhutla': 'pompa'}
URUT = ['Velbed', 'Genset', 'Tenda Pleton', 'Perahu', 'Pompa Karhutla']
ADA = 0.05  # kejadian per tahun minimal agar disebut


def tingkat(r, rs):
    """Tinggi, sedang, rendah: sepertiga kab/kota per provinsi menurut total kejadian."""
    urut = sorted(rs, key=lambda x: bobot(cocok[x], 'Velbed'), reverse=True)
    i, n = urut.index(r), len(urut)
    return 'tinggi' if i < n / 3 else ('sedang' if i < 2 * n / 3 else 'rendah')


def ket(r):
    """Daftar potongan (teks, gaya); gaya: '' biasa, 'b' tebal, 'i' miring."""
    if r not in cocok:
        return [('Tidak tercocokkan dengan DIBI, angka tetap.', '')]
    f = frek[cocok[r]]
    prov = ws.cell(r, 2).value
    rs = [x for x in grup[prov] if x in cocok]
    tot = sum(f.values())
    out = []
    if tot / NTH < ADA:
        out += [('Tidak ada kejadian bencana tercatat', 'b'), (' (DIBI 2016 sampai Oktober 2026).', 'i')]
    else:
        out += [('Keseringan bencana ', ''), (tingkat(r, rs), 'b'), (f' ({fmt(tot)} kejadian per tahun).', 'i')]
        jenis = sorted(((v, j) for j, v in f.items() if v / NTH >= ADA), reverse=True)

        def pk(j):
            v = f.get(j, 0.0)
            return 1 + sum(1 for x in rs if frek[cocok[x]].get(j, 0.0) > v)

        v0, j0 = jenis[0]
        out += [('\nBencana utama ', ''), (JENIS.get(j0, j0).lower(), 'b'),
                (f', peringkat {pk(j0)} di {prov} dengan {fmt(v0)} kejadian per tahun.', '')]
        sisa = jenis[1:5]
        if sisa:
            out.append((' Disusul ', ''))
            for i, (v, j) in enumerate(sisa):
                if i:
                    out.append((', ' if i < len(sisa) - 1 else ', dan ', ''))
                out += [(JENIS.get(j, j).lower(), ''), (f' ({fmt(v)} kejadian, peringkat {pk(j)})', 'i')]
            out.append(('.', ''))
    naik = [f"{NAMA_PENDEK[b]} +{baru[r][b] - lama[r][b]}" for b in URUT if baru[r][b] > lama[r][b]]
    turun = [f"{NAMA_PENDEK[b]} {baru[r][b] - lama[r][b]}" for b in URUT if baru[r][b] < lama[r][b]]
    if naik or turun:
        out.append(('\n', ''))
    if naik:
        out += [('\nDitambah: ', 'b'), (', '.join(naik) + '.', '')]
    if turun:
        out += [('\nDikurangi: ', 'b'), (', '.join(turun) + '.', '')]
    if not naik and not turun:
        out += [('\n\nAngka tetap.', 'b')]
    return out



# ---------- Pecah baris Keterangan sendiri, supaya teks tidak menempel ke garis kanan sel ----------
from PIL import ImageFont

LEBAR_BARIS_PT = 600   # kolom J 675 pt; dikurangi indent kiri dan jarak kanan
_FONT = {g: ImageFont.truetype(os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', f), 14)
         for g, f in (('', 'arial.ttf'), ('b', 'arialbd.ttf'), ('i', 'ariali.ttf'))}


def bungkus(bag):
    """bag: [(teks, gaya)]. Sisipkan ganti baris di batas kata bila satu baris melewati LEBAR_BARIS_PT."""
    out, x = [], 0.0
    for teks, g in bag:
        for n, bagian in enumerate(teks.split('\n')):
            if n > 0:
                out.append(('\n', g))
                x = 0.0
            for tok in re.findall(r' *[^ ]+| +$', bagian):
                w = _FONT[g].getlength(tok)
                if x > 0 and x + w > LEBAR_BARIS_PT and tok.strip():
                    out.append(('\n', g))
                    tok = tok.lstrip()
                    x = 0.0
                    w = _FONT[g].getlength(tok)
                out.append((tok, g))
                x += w
    gab = []
    for t, g in out:
        if gab and gab[-1][1] == g:
            gab[-1] = (gab[-1][0] + t, g)
        else:
            gab.append((t, g))
    return gab


# tulis
from openpyxl.styles import PatternFill
ISI_TAMBAH = PatternFill('solid', fgColor='FFDDEBF7')   # biru muda: ditambah (pemilik 1 Des 2026)
ISI_KURANG = PatternFill('solid', fgColor='FFFFD7D7')   # merah muda: dikurangi
for r, v in baru.items():
    for b, c in KOL.items():
        ws.cell(r, c).value = v[b]
        if not WARNA:
            continue
        if v[b] > lama[r][b]:
            ws.cell(r, c).fill = ISI_TAMBAH
        elif v[b] < lama[r][b]:
            ws.cell(r, c).fill = ISI_KURANG
hdr = ws.cell(15, 9)
h = ws.cell(15, 10)
h.value = 'Keterangan'
h._style = copy.copy(hdr._style)
from openpyxl.comments import Comment
h.comment = Comment('Dasar: DIBI BNPB 2016 s.d. 23 Okt 2026, rata-rata kejadian per tahun per kab/kota. '
    'Total tiap barang per provinsi tetap, hanya dibagi ulang antar kab/kota. Baris Provinsi dan HT daerah tidak diubah; HT 8 hanya untuk baris BNPB. '
    'Velbed, Genset, Tenda Pleton menurut semua jenis bencana; Perahu menurut banjir, banjir bandang, banjir dan longsor, rob, gelombang; '
    'Pompa menurut karhutla. Tiap kab/kota tetap dapat minimum (Velbed 5, Genset 1, Perahu 2, Tenda 2, Pompa 1), sisanya sebanding jumlah kejadian, paling banyak dua kali angka terbesar semula di provinsi itu.' + (' Warna sel: biru muda = ditambah, merah muda = dikurangi.' if WARNA else ''), 'BNPB')
h.comment.width, h.comment.height = 420, 200
for r in range(16, ws.max_row + 1):
    kab = ws.cell(r, 3).value
    if not kab:
        continue
    src = ws.cell(r, 9)
    c = ws.cell(r, 10)
    c._style = copy.copy(src._style)
    if str(kab).startswith('Provinsi'):
        c.value = 'Stok BPBD provinsi, angka tetap.'
    elif kab == 'Total':
        c.value = None
    else:
        bag = bungkus(ket(r))
        fn = src.font
        def ifont(g):
            return InlineFont(rFont=fn.name, sz=fn.sz, b=(g == 'b') or None, i=(g == 'i') or None)
        c.value = CellRichText(*[TextBlock(ifont(g), t) for t, g in bag])
        teks = ''.join(t for t, _ in bag)
        baris = sum(max(1, -(-len(p) // 80)) for p in teks.split(chr(10)))
        ws.row_dimensions[r].height = max(ws.row_dimensions[r].height or 15, 18 * baris + 6)
    c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='left', indent=1)
ws.column_dimensions['J'].width = 125
for m in list(ws.merged_cells.ranges):
    s = str(m)
    if re.fullmatch(r'A\d+:I\d+', s):
        rr = m.min_row
        ws.unmerge_cells(s)
        ws.merge_cells(f'A{rr}:J{rr}')

# ---------- Sheet "Peringkat Bencana": peringkat kab/kota per jenis bencana di dalam provinsinya ----------
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font

KOLOM_PR = [('_total', 'Semua bencana'), ('_air', 'Banjir dan perairan'), ('karhutla', 'Karhutla'),
            ('banjir', 'Banjir'), ('banjir_bandang', 'Banjir bandang'), ('banjir_longsor', 'Banjir disertai longsor'),
            ('longsor', 'Tanah longsor'), ('cuaca_ekstrem', 'Cuaca ekstrem'),
            ('gelombang_abrasi', 'Gelombang ekstrem dan abrasi'), ('rob', 'Rob'), ('kekeringan', 'Kekeringan'),
            ('gempa', 'Gempa bumi'), ('tsunami', 'Tsunami'), ('gempa_tsunami', 'Gempa dan tsunami'),
            ('gunungapi', 'Erupsi gunung api')]


def nilai_pr(kode, k):
    f = frek.get(kode, {})
    if k == '_total':
        v = sum(f.values())
    elif k == '_air':
        v = sum(x for j, x in f.items() if j in AIR)
    else:
        v = f.get(k, 0.0)
    return v / NTH


gaya_kepala = ws.cell(15, 4)._style
gaya_isi_teks = ws.cell(17, 3)._style
gaya_isi_angka = ws.cell(17, 4)._style
gaya_judul = ws.cell(13, 1)._style

wp = wb.create_sheet('Peringkat Bencana', 1)
akhir = 3 + 2 * len(KOLOM_PR)
wp.cell(1, 1, 'PERINGKAT KABUPATEN/KOTA PER JENIS BENCANA DI DALAM PROVINSI')._style = copy.copy(gaya_judul)
wp.merge_cells(start_row=1, start_column=1, end_row=1, end_column=akhir)
wp.cell(2, 1, 'Sumber: DIBI BNPB 2016 sampai 23 Oktober 2026. Angka = rata-rata kejadian per tahun, dibulatkan; "< 1" = kurang dari satu kali per tahun. '
              'Peringkat 1 = paling sering di provinsi itu; kab/kota dengan angka sama mendapat peringkat sama. '
              'Tanda "-" = tidak ada kejadian tercatat. Urutan baris menurut peringkat semua bencana.')
wp.merge_cells(start_row=2, start_column=1, end_row=2, end_column=akhir)
wp.cell(2, 1).alignment = Alignment(wrap_text=True, vertical='center')
wp.cell(2, 1).font = Font(name='Arial', sz=11, i=True)
wp.row_dimensions[2].height = 32

K1, K2 = 4, 5
for i, judul in enumerate(['No', 'Provinsi', 'Kabupaten/kota'], 1):
    for rr in (K1, K2):
        wp.cell(rr, i)._style = copy.copy(gaya_kepala)
    wp.cell(K1, i, judul)
    wp.merge_cells(start_row=K1, start_column=i, end_row=K2, end_column=i)
for n, (k, judul) in enumerate(KOLOM_PR):
    c0 = 4 + 2 * n
    for cc in (c0, c0 + 1):
        for rr in (K1, K2):
            wp.cell(rr, cc)._style = copy.copy(gaya_kepala)
    wp.cell(K1, c0, judul)
    wp.merge_cells(start_row=K1, start_column=c0, end_row=K1, end_column=c0 + 1)
    wp.cell(K2, c0, 'Kejadian per tahun')
    wp.cell(K2, c0 + 1, 'Peringkat')
for rr in (K1, K2):
    for cc in range(1, akhir + 1):
        wp.cell(rr, cc).alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
        wp.cell(rr, cc).font = Font(name='Arial', sz=11, b=True)
wp.row_dimensions[K1].height = 44
wp.row_dimensions[K2].height = 36

baris = K2 + 1
no = 0
for prov, rows in grup.items():
    rs = [r for r in rows if r in cocok]
    nil = {r: {k: nilai_pr(cocok[r], k) for k, _ in KOLOM_PR} for r in rs}
    urut = sorted(rs, key=lambda r: -nil[r]['_total'])
    for r in urut:
        no += 1
        wp.cell(baris, 1, no)._style = copy.copy(gaya_isi_angka)
        wp.cell(baris, 2, prov)._style = copy.copy(gaya_isi_teks)
        wp.cell(baris, 3, ws.cell(r, 3).value)._style = copy.copy(gaya_isi_teks)
        for n, (k, _) in enumerate(KOLOM_PR):
            c0 = 4 + 2 * n
            v = nil[r][k]
            ca, cp = wp.cell(baris, c0), wp.cell(baris, c0 + 1)
            ca._style = copy.copy(gaya_isi_angka)
            cp._style = copy.copy(gaya_isi_angka)
            if v < 0.05:
                ca.value, cp.value = '-', '-'
            else:
                pk = 1 + sum(1 for x in rs if nil[x][k] > v)
                ca.value = '< 1' if v < 1 else int(v + 0.5)
                cp.value = pk
                if pk <= 3:
                    cp.font = Font(name=cp.font.name, sz=cp.font.sz, b=True)
        baris += 1
    baris += 1  # baris kosong antarprovinsi

wp.column_dimensions['A'].width = 6
wp.column_dimensions['B'].width = 24
wp.column_dimensions['C'].width = 40
for cc in range(4, akhir + 1):
    wp.column_dimensions[get_column_letter(cc)].width = 13
wp.freeze_panes = wp.cell(K2 + 1, 4)
wp.print_area = f'A1:{get_column_letter(akhir)}{baris}'
wp.page_setup.orientation = 'landscape'
wp.sheet_properties.pageSetUpPr.fitToPage = True
wp.page_setup.fitToWidth, wp.page_setup.fitToHeight = 1, 0
wp.print_title_rows = f'{K1}:{K2}'


ws.print_area = 'A2:J633'
ws.page_setup.orientation = 'landscape'
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
ws.print_title_rows = '15:15'
os.makedirs(os.path.dirname(DST), exist_ok=True)
wb.save(DST)


def tambal_spasi(path):
    """openpyxl menulis <t> berisi ganti baris tanpa xml:space="preserve"; Excel lalu minta perbaiki berkas."""
    import zipfile, shutil, tempfile
    tmp = tempfile.mktemp(suffix='.xlsx')
    with zipfile.ZipFile(path) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename.startswith('xl/worksheets/sheet') and it.filename.endswith('.xml'):
                d = re.sub(r'<t>(\s[^<]*|[^<]*\s)</t>', r'<t xml:space="preserve">\1</t>', d.decode('utf8')).encode('utf8')
            zo.writestr(it, d)
    shutil.move(tmp, path)


tambal_spasi(DST)

# laporan cek
for prov, rows in grup.items():
    for b in KOL:
        a = sum(lama[r][b] for r in rows); z = sum(baru[r][b] for r in rows)
        assert a == z, (prov, b, a, z)
ubah = sum(1 for r in baru if baru[r] != lama[r])
print('kab/kota', len(baru), 'cocok', len(cocok), 'berubah', ubah)

# ---------- data untuk deck visualisasi (deck/bangun_deck.py membaca ini) ----------
if WARNA:
    prov_baris = {}
    for r in range(16, ws.max_row + 1):
        kab = ws.cell(r, 3).value
        if kab and str(kab).startswith('Provinsi'):
            def nilai(v):   # sel provinsi bisa berupa rumus penjumlahan sederhana, mis. "=40+5"
                if isinstance(v, str) and re.fullmatch(r'=\d+(\+\d+)*', v.replace(' ', '')):
                    return sum(int(x) for x in v[1:].replace(' ', '').split('+'))
                return v
            prov_baris[ws.cell(r, 2).value] = {b: nilai(ws.cell(r, c).value) for b, c in KOL.items()} | {'HT': nilai(ws.cell(r, 9).value)}
    keluar = {'periode': '2016 sampai 23 Oktober 2026', 'n_tahun': NTH, 'jenis': JENIS, 'air': sorted(AIR), 'provinsi': {}}
    keluar['stok_provinsi_semua'] = prov_baris   # termasuk DKI Jakarta dan BNPB bila ada barisnya
    for prov, rows in grup.items():
        rs = [r for r in rows if r in cocok]
        keluar['provinsi'][prov] = {'stok_provinsi': prov_baris.get(prov), 'kab': [{
            'nama': ws.cell(r, 3).value, 'kode': cocok[r], 'tingkat': tingkat(r, rs),
            'kejadian': {j: round(v / NTH, 3) for j, v in frek[cocok[r]].items() if v > 0},
            'lama': lama[r], 'baru': baru[r], 'ht': ws.cell(r, 9).value} for r in rs]}
    with open(os.path.join(SINI, 'deck', 'data_deck.json'), 'w', encoding='utf8') as f:
        json.dump(keluar, f, ensure_ascii=False, indent=1)
    print('data deck ditulis')
