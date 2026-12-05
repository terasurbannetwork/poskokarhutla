"""Revisi 8 (Bang Ghozi, 1 Des 2026): sheet Peringkat Bencana jadi berkas sendiri, Excel utama hanya Kebutuhan Peralatan.
Pakai: py -3.14 pisah_peringkat.py "Revisi 8"   lalu ekspor_pdf.ps1 untuk PDF."""
import os, re, sys, zipfile, shutil, tempfile
from openpyxl import load_workbook

def tambal_spasi(path):
    tmp = tempfile.mktemp(suffix='.xlsx')
    with zipfile.ZipFile(path) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename.startswith('xl/worksheets/sheet') and it.filename.endswith('.xml'):
                d = re.sub(r'<t>(\s[^<]*|[^<]*\s)</t>', r'<t xml:space="preserve">\1</t>', d.decode('utf8')).encode('utf8')
            zo.writestr(it, d)
    shutil.move(tmp, path)

def cetak(ws, a3=False):
    ps = ws.page_setup
    ps.orientation = 'landscape'
    if a3: ps.paperSize = ws.PAPERSIZE_A3
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ps.fitToWidth, ps.fitToHeight = 1, 0
    ws.print_options.horizontalCentered = True

d = sys.argv[1]
pr = os.path.join(d, 'Peringkat Bencana per Provinsi.xlsx')
for i, nama in enumerate(['Lampiran Rendis Kemhan (Colored)', 'Lampiran Rendis Kemhan (Uncolored)']):
    p = os.path.join(d, nama + '.xlsx')
    if i == 0 and 'Peringkat Bencana' in load_workbook(p, read_only=True).sheetnames:
        wb = load_workbook(p, rich_text=True)
        del wb['Kebutuhan Peralatan']
        if 'Sheet2' in wb.sheetnames: del wb['Sheet2']   # sheet kosong bawaan berkas asli
        cetak(wb['Peringkat Bencana'], a3=True)
        wb.save(pr); tambal_spasi(pr); print('ok', pr)
    wb = load_workbook(p, rich_text=True)
    for s in ('Peringkat Bencana', 'Sheet2'):
        if s in wb.sheetnames: del wb[s]
    cetak(wb['Kebutuhan Peralatan'])
    wb.save(p); tambal_spasi(p); print('ok', p, wb.sheetnames)
