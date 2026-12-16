"""Formulir daftar personel piket posko siaga 24 jam BNPB selama Operasi Lilin-2026 (Word polos gaya dinas, kolom nama kosong)."""
import datetime as dt, sys
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as P
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
sys.path.insert(0, r"D:\Project\Work\BNPB\poskokarhutla\data\kegiatan-bnpb\ammdm-14-251126\sumber")
import bangun_desain as BD

KELUAR = Path(sys.argv[1]) / "Daftar Personel Piket Posko Siaga 24 Jam BNPB Operasi Lilin 2026.docx"
d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.PORTRAIT
s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = Cm(1.6); s.bottom_margin = Cm(1.5)
st = d.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(0)


def par(t="", b=False, u=10, rata=None, sesudah=0):
    q = d.add_paragraph(); r = q.add_run(t); r.bold = b; r.font.size = Pt(u); q.paragraph_format.space_after = Pt(sesudah)
    if rata: q.alignment = rata
    return q


q = par(sesudah=6); q.paragraph_format.tab_stops.add_tab_stop(Cm(17), 2)
q.add_run().add_picture(BD.LOGO_BNPB, height=Cm(1.7)); q.add_run("\t"); q.add_run().add_picture(BD.LOGO_KRIS, height=Cm(1.0))
par("BADAN NASIONAL PENANGGULANGAN BENCANA", True, 12, P.CENTER)
par("DAFTAR PERSONEL PIKET POSKO SIAGA 24 JAM", True, 12, P.CENTER)
par("OPERASI LILIN-2026, 23 DESEMBER 2026 SAMPAI 3 JANUARI 2027", True, 11, P.CENTER, 8)
par("Posko: Pusat Pengendalian Operasi BNPB, Graha BNPB, Jl. Pramuka Kav. 38, Jakarta Timur", sesudah=2)
par("Penanggung jawab posko: ........................................................  Jabatan: ........................................", sesudah=6)
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
W = [1.0, 4.2, 1.5, 4.6, 3.3, 2.4]
t = d.add_table(rows=1, cols=6); t.style = "Table Grid"; t.autofit = False


def sel(c, teks, b=False, rata=P.CENTER, u=9):
    c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    r = c.paragraphs[0].add_run(teks); r.bold = b; r.font.size = Pt(u); c.paragraphs[0].alignment = rata


for c, x in zip(t.rows[0].cells, ("No.", "Hari, tanggal", "Giliran", "Nama, pangkat atau golongan", "Jabatan", "Nomor HP")): sel(c, x, True)
e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); t.rows[0]._tr.get_or_add_trPr().append(e)
for i in range(12):
    h = dt.date(2026, 12, 23) + dt.timedelta(days=i)
    a, b = t.add_row(), t.add_row()
    x = a.cells[0].merge(b.cells[0]); sel(x, f"{i + 1}.")
    x = a.cells[1].merge(b.cells[1]); sel(x, f"{HARI[h.weekday()]}, {h.day} {'Desember' if h.month == 12 else 'Januari'} {h.year}", rata=P.LEFT)
    for r, g in ((a, "I"), (b, "II")): sel(r.cells[2], g)
    for r in (a, b):
        r.height = Cm(0.64)
        z = OxmlElement("w:cantSplit"); z.set(qn("w:val"), "true"); r._tr.get_or_add_trPr().append(z)
for r in t.rows:
    for c, w in zip(r.cells, W): c.width = Cm(w)
for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), W): g.set(qn("w:w"), str(int(w * 567)))
par(sesudah=2)
par("Catatan: jam giliran mengikuti jadwal Pusdalops BNPB. Tambahkan baris bila petugas dalam satu giliran lebih dari satu orang.", u=9, sesudah=8)
for x in ("Jakarta, ........ Desember 2026", "Penanggung jawab posko,", "", "", "", "........................................................"):
    q = par(x); q.paragraph_format.left_indent = Cm(9.5); q.paragraph_format.keep_with_next = True
d.save(KELUAR); print(KELUAR)
