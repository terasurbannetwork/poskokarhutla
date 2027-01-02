"""Sesudah deck.py: slide pesan jadi foto tepi ke tepi, lencana KRIS berlatar putih diperbesar 30 persen (pemilik 2 Des 2026), lalu PDF dibuat ulang.

Pakai: .venv/Scripts/python.exe assets/proyek-inpres11-nasional-041226/spek/rapikan.py "<keluaran>.pptx"
"""
import sys
from pathlib import Path
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
import deck  # noqa: E402

f = Path(sys.argv[1])
p = Presentation(str(f))
W, H = p.slide_width, p.slide_height
SKALA = 1.3
for s in p.slides:
    sh = list(s.shapes)
    for k, x in enumerate(sh):
        # lencana KRIS: kotak putih membulat di kanan atas, diikuti gambar logo di dalamnya
        if x.shape_type == 1 and x.name.startswith('Rounded Rectangle') and x.top < 600000 and x.left > W * 0.75 and k + 1 < len(sh) and sh[k + 1].shape_type == 13:
            logo, kanan, atas = sh[k + 1], x.left + x.width, x.top
            dx, dy = logo.left - x.left, logo.top - x.top
            x.width, x.height = int(x.width * SKALA), int(x.height * SKALA)
            x.left = kanan - x.width
            logo.width, logo.height = int(logo.width * SKALA), int(logo.height * SKALA)
            logo.left, logo.top = x.left + int(dx * SKALA), atas + int(dy * SKALA)
    # slide pesan: satu gambar besar tanpa judul -> tepi ke tepi
    for x in sh:
        if x.shape_type == 13 and x.width > W * 0.9 and x.height > H * 0.9:
            x.left, x.top, x.width, x.height = 0, 0, W, H
from pptx.util import Pt  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR  # noqa: E402
ACARA = ('Rapat Koordinasi Tingkat Menteri Penetapan Rencana Induk PRRP Sumatera Hasil Pemutakhiran Tahap Pertama '
         'dan Percepatan Pemulihan Pascabencana Gempa\u00a0Flores\u00a0Provinsi\u00a0NTT')
# subjudul di bawah judul (pemilik 29 Des 2026: "kok di atas sih, jadiin subtitle"); unsur di bawahnya turun
CM = 360000
TURUN = int(1.74 * CM)
for x in p.slides[0].shapes:
    if x.name != 'Acara' and x.left < 2 * CM and 9.6 * CM < x.top < 14 * CM:
        x.top = x.top + TURUN
    if x.shape_type == 13 and x.left < 3 * CM and x.top < 3 * CM:
        x.left = int(1.52 * CM)   # logo sejajar tepi kiri teks
t = p.slides[0].shapes.add_textbox(int(1.52 * CM), int(10.0 * CM), int(14.2 * CM), int(2.4 * CM))
t.name = 'Acara'
tf = t.text_frame
tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.TOP
tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
r = tf.paragraphs[0].add_run()
r.text, r.font.name, r.font.size, r.font.bold = ACARA, 'Roboto', Pt(13), False
r.font.color.rgb = RGBColor.from_string('051C2C')
# patah baris judul: "In Situ" dan "Laki-laki" tidak terbelah
import copy  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402


def patah(no, frasa, lebar_maks):
    """Sisip pindah baris sebelum frasa di slide no (satu kotak teks saja)."""
    for x in p.slides[no - 1].shapes:
        if not x.has_text_frame or x.width > W * lebar_maks:
            continue
        for q in x.text_frame.paragraphs:
            for r_ in q.runs:
                k_ = r_.text.replace('\u00a0', ' ').find(frasa)
                if k_ > 0 or (k_ == 0 and r_ is not q.runs[0] and r_._r.getprevious() is not None):
                    t_ = r_.text
                    baru = copy.deepcopy(r_._r)
                    baru.find(qn('a:t')).text = t_[k_:]
                    r_.text = t_[:k_].rstrip()
                    br = q._p.makeelement(qn('a:br'), {})
                    if r_._r.find(qn('a:rPr')) is not None:
                        br.append(copy.deepcopy(r_._r.find(qn('a:rPr'))))
                    r_._r.addnext(br)
                    br.addnext(baru)
                    return
    raise SystemExit(f'patah: frasa {frasa!r} tidak ada di slide {no}')


# deck.py sudah menaruh pindah baris di antara "In" dan "Situ": geser ke depan "In"
r_ = next(r_ for x in p.slides[5].shapes if x.has_text_frame for q in x.text_frame.paragraphs for r_ in q.runs if r_.text == 'In')
br = r_._r.getnext()
assert br.tag == qn('a:br'), br.tag
r_.text = 'In '
r_._r.addprevious(br)
patah(17, 'Laki-laki', .33)
p.save(str(f))
print(deck.ke_pdf(str(f)))
