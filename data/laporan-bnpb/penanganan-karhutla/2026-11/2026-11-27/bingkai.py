"""Bingkai Laporan Penanganan Pengendalian Karhutla 271126 lewat mesin ppt-konsultan (deck.py, format 'penanganan'), pola sama dengan 081126
tanpa halaman perusahaan (halaman itu hanya untuk deck 081126). Slide Operasi hanya ada bila wa-satgas.txt ada.

    PYTHONUTF8=1 DECK_BNPB=~/.claude/skills/ppt-konsultan/bnpb python bingkai.py   (sesudah jalan.py)
"""
import datetime as dt, os, re, shutil, sys, zipfile
S = os.path.dirname(os.path.abspath(__file__)); G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); sys.path.insert(0, S)
import lewat_deck, pdf
T = dt.date(2026, 11, 27)
nama = os.path.join(S, 'Laporan Penanganan Pengendalian Karhutla 271126.pptx')
gen = os.path.join(S, 'Laporan Penanganan Pengendalian Karhutla 271126 (generator).pptx')
# pemilik 26 Nov 2026 20.4x: "slide 3 jadi file terpisah dlu aja sampai saya bilang gabung". PISAH=1 (bawaan): deck utama dari
# (generator tanpa peralatan), slide Peralatan dibingkai sendiri jadi 'Peralatan Operasi Darat Karhutla 271126' di folder Revisi yang sama.
PISAH = os.environ.get('PISAH', '1') == '1'
gen_peralatan = gen
if PISAH: gen = os.path.join(S, 'Laporan Penanganan Pengendalian Karhutla 271126 (generator tanpa peralatan).pptx')
ADA_OPERASI = os.path.exists(os.path.join(S, 'wa-satgas.txt'))
sys.path.insert(0, os.path.join(G, 'penanganan')); import bnpb as _b, wa_operasi as _w
if ADA_OPERASI:   # pemilik 20 Nov 2026: armada dan OMC nihil = tanpa slide Operasi
    _o = _w.operasi(open(os.path.join(S, 'wa-satgas.txt'), encoding='utf-8').read())
    ADA_OPERASI = _b.armada_ada(_o) or _b.omc_ada(_o)
sys.path.insert(0, os.path.join(G, 'penanganan')); from bnpb import omc_nihil, tanpa_panel_omc
import wa_operasi
# hari tanpa sortie OMC di semua provinsi: panel MODIFIKASI CUACA cukup satu kalimat (pemilik 17 Nov 2026)
_op = wa_operasi.operasi(open(os.path.join(S, 'wa-satgas.txt'), encoding='utf-8').read()) if ADA_OPERASI else None
_BLN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
OMC_NIHIL = (_op and not any(o['sortie'] for o in _op['omc'].values())
             and f"{_op['tanggal'].day} {_BLN[_op['tanggal'].month - 1]} {_op['tanggal'].year}")


def tanpa_kartu_personel(x):
    """Pemilik 10 Nov 2026: slide 3 tanpa kartu PENANGANAN dan PERSONEL PER PROVINSI. Personel keluar dari subjudul; dua panel di bawahnya
    direntang ke ruang bekas kartu dengan titik tengah tiap bentuk dipetakan linear, jadi bentuk yang sejajar tetap sejajar."""
    ATAS, PANEL, TINGGI, BAKU = 1325880, 2212848, 4142232, 6446520
    k = (PANEL + TINGGI - ATAS) / TINGGI
    # panel OMC berisi sedikit baris: dua bagiannya dibuat sama tinggi dan baris tiap bagian ditaruh di tengah sisa ruangnya, supaya dasar panel tidak kosong
    KIRI = [tuple(map(int, g)) for g in re.findall(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', x) if 600000 <= int(g[0]) < 6100000 and PANEL < int(g[1]) < BAKU and int(g[3]) != TINGGI]
    gb = sorted(g[1] for g in KIRI if g[0] == 676656 and g[2] == 5222596 and g[3] == 0)[1]
    pita = sorted({int(re.search(r'<a:off x="\d+" y="(\d+)"', q)[1]) for q in re.findall(r'<p:sp>(?:(?!</p:sp>).)*?<a:t>PROVINSI</a:t>(?:(?!</p:sp>).)*?</p:sp>', x, re.S)})
    lega = PANEL + TINGGI - 91440 - (max(g[1] + g[3] for g in KIRI) + ATAS - PANEL)
    kiri = lambda y: y + ATAS - PANEL + (lega // 2 if y >= gb else 0) + (lega // 4 if (pita[0] + 177800 <= y < gb or y >= pita[1] + 177800) else 0)
    def ubah(m):
        b = m.group(0); o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', b)
        if not o: return b
        x0, y, cx, cy = map(int, o.groups())
        if y == 905256:   # subjudul: dua run pertama = angka personel dan labelnya
            pp = r'(?:<a:pPr(?:(?!</a:pPr>).)*?</a:pPr>)?'   # generator mengulang pPr di antara run
            b = re.sub(rf'<a:r>(?:(?!</a:r>).)*?</a:r>{pp}<a:r>(?:(?!</a:r>).)*?<a:t>\s*personel darat,\s*</a:t></a:r>{pp}', '', b, count=1, flags=re.S)
            assert 'personel' not in b, 'subjudul slide 3 masih memuat personel'
            return re.sub(r'armada udara, dan OMC', 'armada udara dan OMC', b, count=1)
        if ATAS <= y < PANEL: return ''
        if y < PANEL or y >= BAKU: return b
        if cy == TINGGI: y1, cy1 = ATAS, TINGGI + PANEL - ATAS
        elif x0 < 6100000 and not os.environ.get('RAPAT'): y1, cy1 = kiri(y), cy   # RAPAT=1: baris panel OMC berjarak rapat, sisa ruang di bawah isi (versi kedua, pemilik 10 Nov)
        else: y1, cy1 = round(ATAS + (y + cy / 2 - PANEL) * k - cy / 2), cy
        return b.replace(o.group(0), f'<a:off x="{x0}" y="{y1}"/><a:ext cx="{cx}" cy="{cy1}"/>', 1)
    return re.sub(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', ubah, x, flags=re.S)

if not os.path.exists(gen):     # simpan hasil jalan.py sekali; bingkai ulang selalu dari berkas generator ini
    shutil.copyfile(nama, gen)
# firespot generator C9503A tidak ada di palet tema; pakai merah tema supaya firespot tetap beda warna dari belum padam (pemeriksa bersih 2 Nov)
with zipfile.ZipFile(gen) as zi, zipfile.ZipFile(nama, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        b = zi.read(it.filename)
        if it.filename.endswith('.xml'): b = b.replace(b'C9503A', b'C8102E').replace(b'FFE3DC', b'F8DDE0')
        if re.match(r'ppt/slides/slide\d+\.xml$', it.filename):
            # pemilik 2 Nov: catatan kaki sumber FIRMS dihapus beserta garis aksennya dan bintang di kepala kolom
            x = b.decode('utf-8')
            x = ''.join('' if ('Data berdasarkan Geographic' in s or '<a:off x="548640" y="6199632"/><a:ext cx="45720" cy="219456"/>' in s) else s
                        for s in re.split(r'(<p:sp>.*?</p:sp>)', x, flags=re.S))
            x = re.sub(r'<a:t>(HOTSPOT|FIRESPOT|LUAS TERBAKAR|BELUM PADAM)\*</a:t>', r'<a:t>\1</a:t>', x)
            if it.filename == 'ppt/slides/slide3.xml' and ADA_OPERASI:
                x = tanpa_kartu_personel(x)
                if OMC_NIHIL: x = tanpa_panel_omc(omc_nihil(x, OMC_NIHIL))   # pemilik 17 Nov: subjudul "tidak ada OMC yang dilakukan", panel OMC dibuang
            b = x.encode('utf-8')
        zo.writestr(it, b)
SG = 'Satelit NASA FIRMS (VIIRS dan MODIS), 27 Nov 2026 18.00 WIB; luas terbakar hari utuh 26 Nov'
bagian = [{'judul': 'Situasi Hotspot dan Firespot', 'label': 'Situasi', 'halaman_tetap': [1, 2]}]
susun = [{'halaman': 1, 'bagian': 1, 'sumber': SG},
         {'halaman': 2, 'bagian': 1, 'sumber': 'NASA FIRMS 27 Nov 18.00 WIB; luas terbakar hari utuh 26 Nov; PM2,5 CAMS 26 Nov; hujan model Open-Meteo, kelas BMKG'}]
# pemilik 25 Nov 2026: slide Peralatan Operasi Darat (peralatan.py) sebagai halaman 3, dari bagian Peralatan WA Satgas 25 Nov
_PIL = [3, 4, 5] if os.environ.get('PILIHAN') else [3]   # PILIHAN=1: deck pilihan tiga desain slide peralatan (pemilik 25 Nov)
if not PISAH: bagian.append({'judul': 'Peralatan Operasi Darat', 'label': 'Peralatan', 'halaman_tetap': _PIL})
for _h in ([] if PISAH else _PIL): susun.append({'halaman': _h, 'bagian': 2, 'sumber': 'Laporan Upaya Pemadaman Karhutla oleh Satgas, 27 Nov 2026'})
if ADA_OPERASI:
    bagian.append({'judul': 'Operasi Penanganan', 'label': 'Operasi', 'halaman_tetap': [3]})
    susun.append({'halaman': 3, 'bagian': 2, 'sumber': 'Laporan Penanganan Karhutla Satgas, 27 Nov 2026 (kegiatan 26 Nov 2026)'})
lewat_deck.bingkai(nama, 'penanganan', 'Laporan Penanganan Pengendalian Karhutla', 'Cut-off data 27 Nov 2026, 18.00 WIB', T, pdf=False,
    tanpa_kepada='sama dengan laporan harian 2 Nov 2026 (pola tetap 3-5 Nov): laporan dipresentasikan Kepala BNPB sendiri',
    bagian=bagian, spek_tambah={'panel_sisi': 'gelap', 'skala_logo_bnpb': 1.0}, susun=susun)

print('mesin ok', nama)
if os.environ.get('UJI'):   # uji coba sebelum cut-off: tidak membuat folder Revisi
    print('uji', pdf.ke_pdf(nama)); sys.exit()
ke = lewat_deck.serah_revisi(nama, pdf.ke_pdf(nama))   # pemilik 9 Nov: Revisi N/<nama>.pptx dan .pdf
print('folder', ke)
# pemilik 27 Nov 2026: "yang peralatan gausah". PERALATAN=1 untuk membuat lagi.
if PISAH and os.environ.get('PERALATAN') == '1':   # berkas Peralatan sendiri: salin generator 3 slide, buang slide 1-2, bingkai satu bagian, masuk folder Revisi yang sama
    from pptx import Presentation
    n = int(os.path.basename(ke)[7:])
    nama_p = os.path.join(S, f'Peralatan Operasi Darat Karhutla 271126 (rev{n}).pptx')
    prs = Presentation(gen_peralatan)
    sid = prs.slides._sldIdLst
    for e in list(sid)[:-1]:
        prs.part.drop_rel(e.rId); sid.remove(e)
    prs.save(nama_p)
    lewat_deck.bingkai(nama_p, 'penanganan', 'Peralatan Operasi Darat Pengendalian Karhutla', 'Laporan Satgas 27 Nov 2026', T, pdf=False,
        tanpa_kepada='sama dengan laporan harian 2 Nov 2026 (pola tetap 3-5 Nov): laporan dipresentasikan Kepala BNPB sendiri',
        bagian=[{'judul': 'Peralatan Operasi Darat', 'label': 'Peralatan', 'halaman_tetap': [1]}],
        spek_tambah={'panel_sisi': 'gelap', 'skala_logo_bnpb': 1.0},
        susun=[{'halaman': 1, 'bagian': 1, 'sumber': 'Laporan Upaya Pemadaman Karhutla oleh Satgas, 27 Nov 2026'}])
    print('folder peralatan', lewat_deck.serah_revisi(nama_p, pdf.ke_pdf(nama_p)))
