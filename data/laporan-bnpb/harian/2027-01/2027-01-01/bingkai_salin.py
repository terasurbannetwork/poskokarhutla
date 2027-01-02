"""Bingkai slide laporan harian tanpa deck.py (mesin ppt-konsultan tidak ada di kontainer awan). Bentuk bingkai (pita kaki, hak cipta, nomor halaman,
Sumber, navigasi bagian) disalin dari laporan rujukan yang sudah disetujui pemilik, isi slide dari generator harian. Pemeriksa aturan deck.py TIDAK ikut jalan."""
import copy, re
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
BUANG = ('Shape 2', 'Text 3', 'Text 4')   # garis, teks, dan nomor kaki bawaan templat: diganti bingkai


def awal_bingkai(sl):
    """Bingkai = semua bentuk sejak garis kaki y=6446520 yang bukan milik templat."""
    sh = list(sl.shapes)
    return next(i for i, s in enumerate(sh) if s.top == 6446520 and s.name not in BUANG)


def pasang(nama, rujukan, urut, sumber, tahun):
    """urut = nomor halaman generator per slide akhir; sumber = teks baris Sumber per slide akhir."""
    a, r = Presentation(nama), Presentation(rujukan)
    ids = a.slides._sldIdLst; semua = list(ids); pakai = [semua[i - 1] for i in urut]
    for e in semua:
        ids.remove(e)
        if e not in pakai: a.part.drop_rel(e.get(R + 'id'))
    for e in pakai: ids.append(e)
    S = list(a.slides); assert len(S) == len(r.slides) == len(sumber)
    for n, (sl, rj) in enumerate(zip(S, r.slides)):
        for s in list(sl.shapes):
            if s.name in BUANG and s.top > 6300000: s._element.getparent().remove(s._element)
        kena = 0
        for s in list(rj.shapes)[awal_bingkai(rj):]:
            e = copy.deepcopy(s._element)
            for h in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}hlinkClick', '{http://schemas.openxmlformats.org/drawingml/2006/main}hlinkHover'):
                rel = rj.part.rels[h.get(R + 'id')]; assert rel.reltype == RT.SLIDE, rel.reltype
                tuju = next(i for i, x in enumerate(r.slides) if x.part is rel.target_part)
                h.set(R + 'id', sl.part.relate_to(S[tuju].part, RT.SLIDE))
            assert not [x for x in e.iter() if x.get(R + 'embed')], 'gambar di bingkai belum didukung'
            sl.shapes._spTree.append(e)
            if s.has_text_frame:
                b = sl.shapes[-1]; t = b.text_frame.text
                if t.startswith('Sumber: '):
                    ru = [x for p in b.text_frame.paragraphs for x in p.runs]; ru[-1].text = sumber[n] if ru[0].text.strip() == 'Sumber:' else 'Sumber: ' + sumber[n]
                    for x in ru[1:-1]: x.text = ''
                    kena += 1
                elif t.startswith('©'):
                    for p in b.text_frame.paragraphs:
                        for x in p.runs: x.text = re.sub(r'20\d\d', str(tahun), x.text)
                    kena += 1
        assert kena == 2, ('bingkai tidak lengkap', n + 1, kena)
        k = [int(x.get('id')) for x in sl.shapes._spTree.iter(P + 'cNvPr')]; m = max(k); lihat = set()
        for x in sl.shapes._spTree.iter(P + 'cNvPr'):   # id bentuk unik per slide
            if x.get('id') in lihat: m += 1; x.set('id', str(m))
            lihat.add(x.get('id'))
    a.core_properties.title = 'Laporan Kejadian Bencana Harian'; a.core_properties.subject = ''
    a.save(nama)
