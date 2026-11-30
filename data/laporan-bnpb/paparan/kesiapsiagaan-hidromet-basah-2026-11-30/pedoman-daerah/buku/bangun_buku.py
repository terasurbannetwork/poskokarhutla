# Bangun Pedoman Menghadapi Bencana Hidrometeorologi Basah: mesin buku BNPB (data/kajian-bnpb/hitung-bencana/mesin)
# lalu ganti halaman sampul mesin dengan sampul penuh rancangan sendiri (../sampul/sampul.pdf dan sampul.png).
# Pakai (Windows): set PYTHONUTF8=1 && py bangun_buku.py
import glob, os, subprocess, sys
from pathlib import Path

# Edisi: py bangun_buku.py lengkap (bawaan) | py bangun_buku.py praktis
EDISI = sys.argv[1] if len(sys.argv) > 1 else 'lengkap'
SINI = Path(__file__).resolve().parent
MESIN = SINI.parents[4] / 'kajian-bnpb/hitung-bencana/mesin'
SAMPUL_PDF = SINI.parent / f'sampul/sampul-{EDISI}.pdf'
SAMPUL_PNG = SINI.parent / f'sampul/sampul-{EDISI}.png'
KELUAR = SINI / 'keluaran' if EDISI == 'lengkap' else SINI.parent / 'praktis/keluaran'
URUTAN = 'urutan-pedoman-hidromet.json' if EDISI == 'lengkap' else 'urutan-pedoman-hidromet-praktis.json'
LANSKAP = EDISI == 'lengkap'   # halaman mendatar Lampiran 9 hanya di edisi lengkap

r = subprocess.run([sys.executable, 'bangun.py', '--tanpa-gambar', '--urutan', URUTAN],
                   cwd=MESIN, env=dict(os.environ, PYTHONUTF8='1'), capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout[-1500:], r.stderr[-1500:])
if r.returncode:
    raise SystemExit('mesin gagal')

pdf = max(glob.glob(str(KELUAR / '*.pdf')), key=os.path.getmtime)
docx = max(glob.glob(str(KELUAR / '*.docx')), key=os.path.getmtime)

# ---------- PDF: halaman 1 diganti sampul penuh; tautan halaman lain tidak bergeser karena jumlah halaman sama
import pymupdf
d = pymupdf.open(pdf)
s = pymupdf.open(SAMPUL_PDF)
d.delete_page(0)
d.insert_pdf(s, from_page=0, to_page=0, start_at=0)
# halaman mendatar Lampiran 9 (tabel per provinsi) di akhir buku; nomor halaman melanjutkan nomor isi
n = d.page_count
if LANSKAP:
    r2 = subprocess.run(['node', 'mendatar.mjs', str(n)], cwd=SINI, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r2.stdout.strip(), r2.stderr[-800:])
    if r2.returncode:
        raise SystemExit('halaman mendatar gagal')
    m = pymupdf.open(KELUAR / '_mendatar.pdf')
    d.insert_pdf(m); m.close(); os.remove(KELUAR / '_mendatar.pdf')
tmp = pdf + '.tmp'
d.save(tmp, garbage=3, deflate=True); d.close(); os.replace(tmp, pdf)
print('PDF sampul diganti dan halaman mendatar ditambah:', Path(pdf).name)

# ---------- DOCX: isi bagian pertama (sampul mesin) diganti satu gambar penuh tanpa margin
from docx import Document
from docx.shared import Cm, Pt
from docx.oxml.ns import qn
doc = Document(docx)
body = doc.element.body
anak = list(body)
batas = next(i for i, el in enumerate(anak) if el.tag == qn('w:p') and el.find(qn('w:pPr') + '/' + qn('w:sectPr')) is not None)
p_akhir = anak[batas]
for el in anak[:batas]:
    body.remove(el)
for r_ in list(p_akhir):
    if r_.tag != qn('w:pPr'):
        p_akhir.remove(r_)
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(0)
sec.header_distance = sec.footer_distance = Cm(0)
from docx.text.paragraph import Paragraph
par = Paragraph(p_akhir, doc._body)
pf = par.paragraph_format
pf.space_before = pf.space_after = Pt(0); pf.line_spacing = 1.0
par.add_run().add_picture(str(SAMPUL_PNG), width=Cm(20.99), height=Cm(29.68))

if LANSKAP:
    # bagian mendatar Lampiran 9 di akhir DOCX: kepala dan kaki ikut bagian sebelumnya (tertaut)
    from docx.enum.section import WD_SECTION, WD_ORIENT
    from docx.shared import RGBColor
    lsec = doc.add_section(WD_SECTION.NEW_PAGE)
    lsec.orientation = WD_ORIENT.LANDSCAPE
    for pg in lsec._sectPr.findall(qn('w:pgNumType')):
        lsec._sectPr.remove(pg)   # nomor halaman melanjutkan bagian isi
    lsec.page_width, lsec.page_height = Cm(29.7), Cm(21)
    lsec.left_margin = lsec.right_margin = Cm(1.7)
    lsec.top_margin, lsec.bottom_margin = Cm(2.6), Cm(2.0)
    GB = [('g-lprov1.png', 'Gambar L9.1. Bantuan logistik dan peralatan per provinsi, wilayah barat (Aceh sampai Nusa Tenggara Timur)',
           'Sumber: BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026; Paparan Kepala BNPB, Rakor 30 November 2026, halaman 20.'),
          ('g-lprov2.png', 'Gambar L9.2. Bantuan logistik dan peralatan per provinsi, wilayah timur dan total (Kalimantan sampai Papua)',
           'Sumber: BNPB, daftar penerima bantuan logistik dan peralatan 2026, 29 November 2026; Paparan Kepala BNPB, Rakor 30 November 2026, halaman 21.')]
    for i, (g, cap, src) in enumerate(GB):
        c = doc.add_paragraph(); c.paragraph_format.page_break_before = i > 0; c.paragraph_format.space_after = Pt(4)
        rr = c.add_run(cap); rr.bold = True; rr.font.size = Pt(9.5); rr.font.color.rgb = RGBColor(0x05, 0x1C, 0x2C); rr.font.name = 'Roboto'
        doc.add_paragraph().add_run().add_picture(str(SINI / 'gbr' / g), width=Cm(26.2))
        s_ = doc.add_paragraph(); r3 = s_.add_run(src); r3.italic = True; r3.font.size = Pt(8); r3.font.color.rgb = RGBColor(0x6B, 0x72, 0x80); r3.font.name = 'Roboto'
doc.save(docx)
print('DOCX sampul diganti:', Path(docx).name)
import shutil
FINAL = SINI.parent / 'final'
FINAL.mkdir(exist_ok=True)
for f in (pdf, docx):
    shutil.copy2(f, FINAL / Path(f).name)
print('disalin ke final')
