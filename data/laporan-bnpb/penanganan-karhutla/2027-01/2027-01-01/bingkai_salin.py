"""Pengganti lewat_deck.bingkai untuk mesin tanpa deck.py (ppt-konsultan): garis kaki, pita kaki, hak cipta, nomor halaman, Sumber, dan navigasi
bagian disalin dari deck 241226 yang sudah disetujui; isi slide tetap dari generator. Pemeriksa aturan deck.py TIDAK ikut jalan."""
import copy, io, os, re, shutil
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

S = os.path.dirname(os.path.abspath(__file__))
RUJUKAN = os.path.join(S, '..', '..', '2026-12', '2026-12-24', 'Revisi 1', 'Laporan Penanganan Pengendalian Karhutla 241226.pptx')
Y = 6446520   # garis kaki
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def bingkai(nama, fmt, judul, subjudul, tanggal, susun=(), **_):
    shutil.copyfile(nama, nama[:-5] + ' (isi).pptx')
    a, r = Presentation(nama), Presentation(RUJUKAN); SA, SR = list(a.slides), list(r.slides)
    assert len(SA) == len(SR) == len(susun) == 2, ('bingkai rujukan hanya dua slide Situasi', len(SA), len(susun))
    for n, (sl, rj, b) in enumerate(zip(SA, SR, susun)):
        for s in list(sl.shapes):
            if s.top >= Y: s._element.getparent().remove(s._element)
        kr = next(s for s in rj.shapes if s.name.startswith('KRIS'))   # logo KRIS ditempel deck.py, jadi ikut disalin
        sl.shapes.add_picture(io.BytesIO(kr.image.blob), kr.left, kr.top, kr.width, kr.height).name = kr.name
        jd = lambda x: [u for s in x.shapes if s.has_text_frame and (s.left, s.top) == (548640, 274320) for g in s.text_frame.paragraphs for u in g.runs]
        sz = min(u.font.size for u in jd(rj))   # deck.py mengecilkan judul supaya tidak menabrak logo KRIS
        for u in jd(sl): u.font.size = sz
        sh = list(rj.shapes); awal = next(i for i, s in enumerate(sh) if s.top == Y); kena = 0
        for s in sh[awal:]:
            e = copy.deepcopy(s._element); assert not [x for x in e.iter() if x.get(R + 'embed')], 'gambar di bingkai'
            for h in e.iter(A + 'hlinkClick', A + 'hlinkHover'):
                rel = rj.part.rels[h.get(R + 'id')]; assert rel.reltype == RT.SLIDE, rel.reltype
                h.set(R + 'id', sl.part.relate_to(SA[next(i for i, x in enumerate(SR) if x.part is rel.target_part)].part, RT.SLIDE))
            sl.shapes._spTree.append(e)
            if not s.has_text_frame: continue
            t = sl.shapes[-1].text_frame; ru = [x for p in t.paragraphs for x in p.runs]
            if t.text.startswith('Sumber:'):
                satu = ru[0].text.strip() != 'Sumber:'; ru[-1].text = ('Sumber: ' if satu else '') + b['sumber']
                for x in ru[:-1] if satu else ru[1:-1]: x.text = ''
                kena += 1
            elif t.text.startswith('©'):
                for x in ru: x.text = re.sub(r'20\d\d', str(tanggal.year), x.text)
                kena += 1
        assert kena == 2, ('bingkai tidak lengkap', n + 1, kena)
        el = list(sl.shapes._spTree.iter(P + 'cNvPr')); m = max(int(x.get('id')) for x in el); lihat = set()
        for x in el:
            if x.get('id') in lihat: m += 1; x.set('id', str(m))
            lihat.add(x.get('id'))
    a.core_properties.title, a.core_properties.subject = judul, ''
    a.save(nama); return nama
