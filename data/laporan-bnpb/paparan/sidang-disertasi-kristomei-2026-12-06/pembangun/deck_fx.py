"""Baseline fx (Bang Ghozi, 7 Des 2026 11.40): deck 26 slide deck_isi + slide Kolaborasi Multikomponen
sebelum Kesimpulan, sampul tanpa lambang bintang bersayap dengan kicker besar, dan judul Latar Belakang
berupa kutipan Thucydides dengan gambar patung."""
import sys
from deck_isi import *  # noqa: F401,F403
import deck_isi as DI
import slide_4913c as K
from pptx.util import Inches, Pt

DI.HAL[0] = 0


def sampul_fx():
    DI.HAL[0] += 1
    s = prs.slides.add_slide(KOSONG); latar_malam(s, (0.5, 0.42))
    MW = 11.8; MX = (W - MW) / 2; MY = 1.55
    gambar(s, IMG + "peta-h2.png", MX, MY, w=MW)
    tirai(s, 0, 0, W, H, HJ0, 0.62)
    kisi(s, 0, 0, W, H, 0.5, "163A27")
    bingkai_ganda(s, 0.28, 0.28, W - 0.56, H - 0.56)
    gambar(s, IMG + "logo-unhan.png", 0.72, 0.62, w=1.0, h=1.0 * 206 / 207)
    gambar(s, IMG + "logo-pasca.png", W - 1.72, 0.62, w=1.0, h=1.0)
    cahaya(s, W / 2, 0.95, 5.2, 1.7, alpha=0.32)
    kicker(s, 1.5, 0.98, W - 3, rata="c", uk=29, jarak=JARAK_KICKER)
    laurel(s, 2.6, 2.95, 1.32, 206, 334, n=9, L=0.36, w=0.14)
    laurel(s, W - 2.6, 2.95, 1.32, 154, 26, n=9, L=0.36, w=0.14)
    teks(s, 2.3, 1.75, W - 4.6, 1.85, JUDUL, uk=31, tebal=True, warna="FFFFFF", rata="c", tengah="m", spasi=1.02)
    pembatas(s, W / 2, 4.15, lebar=6.8)
    tb = teks(s, 3, 4.4, W - 6, 0.3, "PROMOVENDUS", uk=12, tebal=True, warna=EM_T, rata="c"); jarak_huruf(tb, 2.5)
    teks(s, 1.5, 4.72, W - 3, 0.45, "Kristomei Sianturi", uk=22, tebal=True, warna="FFFFFF", rata="c", tengah="m")
    teks(s, 1.5, 5.22, W - 3, 0.32, "NIM 220240101018", uk=13, warna="D6DFD2", rata="c", tengah="m")
    teks(s, 1.5, 5.52, W - 3, 0.32, PRODI, uk=13, warna="D6DFD2", rata="c", tengah="m")
    pita_merah(s, W / 2, 6.1, 7.4, 0.58, UNHAN, uk=16)
    teks(s, 3, 6.78, W - 6, 0.3, WAKTU, uk=12, tebal=True, warna=EM_T, rata="c", tengah="m")
    return s


JARAK_KICKER = 3.0
KUTIP = '"The strong do what they can and the weak suffer what they must."'
ASAL = "— Thucydides, History of the Peloponnesian War."


def s_latar_fx():
    asli = DI.slide

    def sl(bab, kick, runs, sumber):
        return asli(bab, kick, [[(KUTIP, {"miring": True})], [(ASAL, {"warna": "F79646", "tebal": False})]], sumber)
    DI.slide = sl
    try:
        s = DI.s_latar()
    finally:
        DI.slide = asli
    for sh in s.shapes:
        if sh.has_text_frame and "Thucydides" in sh.text_frame.text:
            sh.left = Inches(1.13 - 0.0); sh.width = Inches(10.0)
            sh.top = Inches(sh.top / 914400 + GESER_Y)
            for par in sh.text_frame.paragraphs:
                par.line_spacing = 1.17
    s.shapes.add_picture(IMG + "thucydides.png", Inches(-0.097), Inches(0.654), Inches(0.897), Inches(1.561))
    return s


GESER_Y = 0.03

URUTAN = list(DI.URUTAN)
URUTAN[0] = sampul_fx
URUTAN[URUTAN.index(DI.s_latar)] = s_latar_fx
URUTAN.insert(URUTAN.index(DI.s_hambatan) + 1, K.s_kaya)

if __name__ == "__main__":
    for f in URUTAN:
        f()
    prs.save(sys.argv[1])
    print(sys.argv[1], len(prs.slides._sldIdLst), "slide")
