import sys
from pptx import Presentation
from pptx.util import Emu,Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import PP_ALIGN as A, MSO_ANCHOR as V
from pptx.oxml.ns import qn
from lxml import etree
p=Presentation(sys.argv[1])
# slide 16
n=0
for sh in p.slides[15].shapes:
    if sh.has_table:
        for r in sh.table.rows:
            for c in r.cells:
                for q in c.text_frame.paragraphs:
                    for u in q.runs:
                        if 'Nagakeo' in u.text: u.text=u.text.replace('Nagakeo','Nagekeo');n+=1
assert n==1
# slide 15: garis perbaikan Manggarai Timur tertutup panel peta, naikkan ke depan
s=p.slides[14];T=s.shapes._spTree
for i in (61,63,53,57,64):
    e=[x for x in s.shapes if x.shape_id==i][0]._element
    print(etree.tostring(e)[-700:] if i in(61,63,53) else '')
    T.remove(e);T.append(e)
x=[x for x in s.shapes if x.shape_id==39][0];x.top=x.top-75000
x=[x for x in s.shapes if x.shape_id==70][0]
assert not ''.join(c.text for r in x.table.rows for c in r.cells).strip()
T.remove(x._element)
# slide 13: tabel gambar jadi tabel asli
s=p.slides[12]
pic=[x for x in s.shapes if x.shape_id==9][0];pic._element.getparent().remove(pic._element)
D=[('Sikka',2,152,7,17,11,28,0,23),('Ende',8,59,26,26,2,0,5,0),('Nagekeo',8,393,146,146,28,219,0,0),('Ngada',4,268,181,181,36,51,0,0),('Manggarai Timur',20,2648,680,680,547,899,0,0),('Manggarai',9,2423,420,420,36,50,0,0),('Manggarai Barat',6,488,25,25,53,67,27,1)]
f=lambda v:f'{v:,}'.replace(',','.')
rows=[]
for i,d in enumerate(D,1):
    j=sum(d[4:8]);rows.append([str(i),d[0],f(d[1]),f(d[2]),f(d[2]*34000000),f(d[3]),f(d[4]),f(d[5]),f(d[6]),f(d[7]) if d[7] else '-',f(d[8]) if d[8] else '-',f(j),f(j*34000000)])
t=[sum(d[k] for d in D) for k in range(1,9)];j=sum(t[3:7])
assert (t,j)==([57,6431,1485,1495,713,1314,32,24],3554)
rows.append(['Total','',f(t[0]),f(t[1]),f(t[1]*34000000)]+[f(x) for x in t[2:]]+[f(j),f(j*34000000)])
W=[420,1500,850,1130,1430,680,680,680,680,1330,850,850,1460];k=11800000/sum(W)
g=s.shapes.add_table(10,13,Emu(196000),Emu(1400000),Emu(11800000),Emu(4300000));tb=g.table
g._element.graphic.graphicData.tbl.tblPr.find(qn('a:tableStyleId')).text='{5940675A-B579-460E-94D1-54222C63F5DA}'
for a,w in zip(tb.columns,W):a.width=Emu(int(w*k))
for r,h in zip(tb.rows,[330000,900000]+[375000]*8):r.height=Emu(h)
def put(r,c,x,b=False,al=A.CENTER,bg=None,fg='000000',z=12):
    q=tb.cell(r,c);q.text=x;q.vertical_anchor=V.MIDDLE
    q.margin_left=q.margin_right=Emu(45000);q.margin_top=q.margin_bottom=Emu(20000)
    if bg:q.fill.solid();q.fill.fore_color.rgb=C.from_string(bg)
    P=q.text_frame.paragraphs[0];P.alignment=al
    for u in P.runs:u.font.size=Pt(z);u.font.bold=b;u.font.name='Roboto';u.font.color.rgb=C.from_string(fg)
H=['No','Kabupaten','Jumlah Penyedia','Target Huntara Berdasarkan SK BNBA (Tahap 1 dan Tahap 2)','Estimasi Biaya Huntara (per unit 34 juta)','Status Pengerjaan Huntara','','','','','','Jumlah Huntara','Estimasi Biaya Huntara per Progres (per unit 34 juta)']
H2=['Dihuni','100%','>50%','<50%','Penyiapan Lahan, Dropping Material, dan Fabrikasi','Huntara Mandiri']
for c in range(13):
    put(0,c,H[c],True,bg='1F4E79',fg='FFFFFF',z=11);put(1,c,H2[c-5] if 5<=c<=10 else '',True,bg='1F4E79',fg='FFFFFF',z=11)
for c in (0,1,2,3,4,11,12):tb.cell(0,c).merge(tb.cell(1,c))
tb.cell(0,5).merge(tb.cell(0,10))
for i,r in enumerate(rows):
    L=i==7
    for c,x in enumerate(r):put(i+2,c,x,L,A.LEFT if c==1 else A.RIGHT if c in(4,12) else A.CENTER,'C5E0B3' if L else 'FFFFFF')
tb.cell(9,0).merge(tb.cell(9,1))
b=s.shapes.add_textbox(Emu(196000),Emu(5760000),Emu(11800000),Emu(560000));b.text_frame.word_wrap=True
for i,x in enumerate(['Target 6.431 unit lebih banyak 78 unit dari rumah rusak berat (6.353 unit) karena mencakup huntara untuk PNS di Nagekeo (74) dan Ende (4).','Jumlah huntara belum termasuk huntara mandiri (24 unit).']):
    P=b.text_frame.paragraphs[0] if i==0 else b.text_frame.add_paragraph()
    u=P.add_run();u.text=x;u.font.size=Pt(12);u.font.name='Roboto'
p.save(sys.argv[2])
