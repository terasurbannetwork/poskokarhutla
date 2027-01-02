# Naskah paparan BNPB, Rapat Tingkat Menteri rehabilitasi dan rekonstruksi, 30 Desember 2026.
# Isi ada di isi_naskah.py; tata letak mengikuti standar naskah AMMDM.
import math, re, shutil, subprocess, sys, tempfile
from pathlib import Path

AKAR = Path(r"D:\Project\Work\BNPB\poskokarhutla")
sys.path.insert(0, str(AKAR / "data/kegiatan-bnpb/ammdm-14-251126/sumber"))
import bangun_desain as BD                     # noqa: E402
from bangun_desain import (Naskah, huruf, shade, p_border, tbl_borders, tetap, margin_sel, tautan,  # noqa: E402
                           NAVY, ORANYE, BIRU, TEKS2, TEKS3, GARIS, LEBAR, SOFFICE, RE_POT)
from docx.enum.section import WD_SECTION       # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.oxml import OxmlElement               # noqa: E402
from docx.oxml.ns import qn                     # noqa: E402
from docx.shared import Pt, Cm                  # noqa: E402
from docx.enum.section import WD_ORIENT        # noqa: E402
LEBAR = 29.7 - BD.KIRI - BD.KANAN
BD.LEBAR = LEBAR
KOL1 = 10.8

_atur_asli = Naskah.atur_isi


def _atur_isi(self, sec, mulai_satu=True):
    """Logo KRIS dan BNPB sejajar di kanan (sel sendiri-sendiri), nomor halaman menempel margin kanan."""
    _atur_asli(self, sec, mulai_satu)
    hd = sec.header
    lama = hd.tables[0]
    lama._element.getparent().remove(lama._element)
    t = hd.add_table(rows=1, cols=3, width=Cm(LEBAR)); tbl_borders(t, sisi=("bottom",), ukur=4)
    hd._element.insert(0, t._element)
    margin_sel(t, atas=40, kiri=0)
    a, k, b = t.rows[0].cells
    for c in (a, k, b):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
    q = a.paragraphs[0]
    huruf(q.add_run(self.judul_kaki), 8, True, color=NAVY); q.add_run().add_break()
    huruf(q.add_run("Badan Nasional Penanggulangan Bencana"), 7.5, color=TEKS2)
    for c, g, h in ((k, BD.LOGO_KRIS, 0.75), (b, BD.LOGO_BNPB, 1.05)):
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        c.paragraphs[0].add_run().add_picture(g, height=Cm(h))
    tetap(t, [LEBAR - 5.4, 4.0, 1.4])
    f = sec.footer.paragraphs[0].paragraph_format.tab_stops
    for x in list(sec.footer.paragraphs[0].style.paragraph_format.tab_stops):
        f.add_tab_stop(x.position, WD_TAB_ALIGNMENT.CLEAR)


Naskah.atur_isi = _atur_isi
KELUAR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
NAMA = "Naskah Paparan Kepala BNPB RTM Desember 301226"
JUDUL_DOK = "Naskah Paparan Kepala BNPB, Progres Rehabilitasi dan Rekonstruksi Pascabencana"
KATA_MENIT = 120
DECK_PDF = Path(sys.argv[2])
SS = Path(__file__).parent / "ss"


def siapkan_ss():
    import pymupdf
    SS.mkdir(exist_ok=True)
    d = pymupdf.open(DECK_PDF)
    for i, pg in enumerate(d, 1):
        pg.get_pixmap(dpi=130).save(str(SS / f"slide-{i:02d}.png"))
    return len(d)


JUMLAH_SLIDE = 19
ACARA = "RAPAT KOORDINASI TINGKAT MENTERI"
SUB = "Progres Rehabilitasi dan Rekonstruksi Pascabencana Sumatera dan Nusa Tenggara Timur"
TANGGAL = "Jakarta, 30 Desember 2026"

KUNCI = [r"Rp[0-9][0-9,.]* (?:triliun|miliar|juta)", r"[0-9][0-9.]* unit", r"85,72 persen", r"100 persen",
    r"22 daerah", r"19 pemerintah daerah", r"19 daerah", r"128 titik", r"tiga bagian", r"empat hasil", r"enam hasil", r"tiga opsi pembiayaan",
    r"sumber pendanaan yang pasti", r"target tanggal penyelesaian konstruksi", r"Opsi [ABC]", r"(?:Pertama|Kedua|Ketiga|Keempat|Kelima|Keenam)(?=,)"]
BD.RE_KUNCI["id"] = re.compile(
    "(" + "|".join(f"(?<![\\w-]){x}" if not x.startswith("(?<=^)") else "^" + x[6:]
                   for x in sorted(KUNCI, key=len, reverse=True)) + r")(?![\w-])")

sys.path.insert(0, str(Path(__file__).parent))
from isi_naskah import BAGIAN  # noqa: E402


# ---------------------------------------------------------------- hitung durasi
def kata(baris):
    return sum(len(re.findall(r"[A-Za-z0-9][\w'\-.,%/]*", RE_POT.sub("", t))) for t in baris)


def durasi(baris, pendek=False):
    d = max(10, round(kata(baris) / KATA_MENIT * 6) * 10)          # dibulatkan ke 10 detik
    m, s = divmod(d, 60)
    t = " ".join(x for x in (f"{m} menit" if m else "", f"{s} detik" if s else "") if x)
    return f"± {t}" if pendek else f"sekitar {t}"


def total_menit():
    return sum(kata(s[3]) for b in BAGIAN for s in b["slide"]) / KATA_MENIT


# ---------------------------------------------------------------- tata letak (tiru AMMDM)
def sampul(N):
    s = N.d.sections[0]
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin, s.bottom_margin = Cm(2.0), Cm(1.5)
    t = N.d.add_table(rows=1, cols=3); tbl_borders(t, sisi=()); margin_sel(t, atas=0, kiri=0)
    c0, c1, c2 = t.rows[0].cells
    for c in (c0, c1, c2):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
    c0.paragraphs[0].add_run().add_picture(BD.LOGO_BNPB, height=Cm(2.2))
    c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    tcb = OxmlElement("w:tcBorders"); e = OxmlElement("w:left")
    for k, v in (("w:val", "single"), ("w:sz", "8"), ("w:color", GARIS)): e.set(qn(k), v)
    tcb.append(e); c1._element.get_or_add_tcPr().append(tcb)
    huruf(c1.paragraphs[0].add_run(" "), 30)
    c2.paragraphs[0].add_run().add_picture(BD.LOGO_KRIS, width=Cm(4.6))
    tetap(t, [2.2, 0.9, 5.2]); t.alignment = WD_TABLE_ALIGNMENT.LEFT
    N.p(ACARA, size=9.5, sebelum=50, sesudah=6, bold=True, color=ORANYE)
    N.p("Naskah Paparan Kepala BNPB", size=28, sesudah=10, spasi=1.05, bold=True, color=NAVY)
    N.p(SUB, size=11.5, sesudah=14, color=TEKS2)
    q = N.p(sesudah=14); p_border(q, "bottom", GARIS, 8, 1)
    N.p("Dipresentasikan oleh", size=9.5, sesudah=2, color=TEKS2)
    N.p("Letnan Jenderal TNI Dr. Kristomei Sianturi, S.Sos., M.Si. (Han)", size=12, sesudah=0, bold=True, color=NAVY)
    N.p("Kepala Badan Nasional Penanggulangan Bencana", size=10.5, sesudah=16, color=TEKS2)
    t = N.d.add_table(rows=1, cols=1); tbl_borders(t, sisi=()); margin_sel(t, atas=90, kiri=200)
    c = t.cell(0, 0); shade(c._element.get_or_add_tcPr(), NAVY)
    tcb = OxmlElement("w:tcBorders"); e = OxmlElement("w:left")
    for k, v in (("w:val", "single"), ("w:sz", "36"), ("w:color", ORANYE)): e.set(qn(k), v)
    tcb.append(e); c._element.get_or_add_tcPr().append(tcb)
    par = c.paragraphs[0]; par.paragraph_format.space_after = Pt(0)
    huruf(par.add_run(TANGGAL), 10.5, True, color="FFFFFF")
    tetap(t, [6.0]); t.alignment = WD_TABLE_ALIGNMENT.LEFT
    ind = OxmlElement("w:tblInd"); ind.set(qn("w:w"), "200"); ind.set(qn("w:type"), "dxa"); t._element.tblPr.append(ind)
    q = N.p(sebelum=30, sesudah=0, size=8)
    huruf(q.add_run(f"Naskah mengikuti urutan {JUMLAH_SLIDE} slide paparan, sekitar {round(total_menit())} menit bicara. "
                    "Teks dalam kurung siku miring adalah petunjuk dan tidak dibacakan; teks tebal adalah penekanan."), 8, color=TEKS3)
    q.add_run().add_break()
    huruf(q.add_run("© 2026 Badan Nasional Penanggulangan Bencana"), 8, color=BIRU)
    sec = N.d.add_section(WD_SECTION.NEW_PAGE); N.atur_isi(sec)


def judul_slide(no, judul):
    return f"Slide {no}  {judul}"


def daftar_isi(N, hal):
    """Dua kolom supaya muat satu halaman landscape: Alur sampai Bagian 02 di kiri, sisanya di kanan."""
    N.p("Daftar Isi", size=20, sesudah=8, bold=True, color=NAVY)
    kol = [[("alur", "Alur Paparan", 1)], []]
    for i, b in enumerate(BAGIAN):
        k = kol[0 if i < 2 else 1]
        k.append((b["kunci"], b["judul"], 1))
        k += [(f"s{s[0]}", judul_slide(s[0], s[1]), 2) for s in b["slide"]]
    t = N.d.add_table(rows=1, cols=2); tbl_borders(t, sisi=()); margin_sel(t, atas=0, kiri=0)
    lebar = (LEBAR - 1.2) / 2
    asli = N.d
    for c, ent in zip(t.rows[0].cells, kol):
        N.d = c
        for ke, teks, tg in ent:
            par = N.p(sesudah=2 if tg == 1 else 0.5, sebelum=6 if tg == 1 else 0, spasi=1.05)
            f = par.paragraph_format; f.tab_stops.add_tab_stop(Cm(lebar - 0.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            if tg == 2: f.left_indent = Cm(0.6)
            kw = dict(size=10.5 if tg == 1 else 9, bold=tg == 1, color=NAVY if tg == 1 else TEKS2)
            tautan(par, teks, ke, **kw)
            tautan(par, "	", ke, size=kw["size"], bold=False, color=TEKS3)
            tautan(par, str(hal.get(ke, "")), ke, size=kw["size"], bold=tg == 1, color=ORANYE)
        if not c.paragraphs[0].text and not c.paragraphs[0].runs:
            c.paragraphs[0]._element.getparent().remove(c.paragraphs[0]._element)
    N.d = asli
    tetap(t, [lebar + 1.2, lebar])


def alur(N, hal):
    N.h1("ALUR", "Alur Paparan", "alur")
    N.p(f"Urutan bicara mengikuti {JUMLAH_SLIDE} slide deck final. Durasi dihitung dari jumlah kata pada tempo "
        f"{KATA_MENIT} kata per menit; total sekitar {round(total_menit())} menit. Kolom Hal. menunjuk halaman naskahnya.",
        size=9, sesudah=4, color=TEKS3)
    baris = []
    for b in BAGIAN:
        for j, s in enumerate(b["slide"]):
            baris.append(((b.get("pendek", b["judul"]),) if j == 0 else ("",), str(s[0]), s[2], durasi(s[3], True), str(hal.get(f"s{s[0]}", ""))))
    t = N.tabel(("Bagian", "Slide", "Pokok yang disampaikan", "Durasi", "Hal."), baris, (4.6, 1.6, 13.6, 3.8, 1.6),
                tengah=(1, 3, 4), gabung=(0,), size=8.5)
    margin_sel(t, atas=8, kiri=100)
    for r in t.rows:
        for c in r.cells:
            for q in c.paragraphs: q.paragraph_format.line_spacing = 1.0
        tp = r._tr.get_or_add_trPr(); e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); tp.append(e)


def bagian(N, b):
    """Satu halaman = satu slide: kepala bagian kecil, judul slide dan durasi sebaris, gambar slide selebar
    mungkin, naskah di bawahnya. Tinggi gambar dihitung dari panjang naskah supaya halaman terisi tanpa tumpah."""
    TINGGI = 21.0 - 2.6 - 2.0                          # tinggi bidang tulis landscape
    for k, (no, judul, pokok, teks) in enumerate(b["slide"]):
        eb = N.p(sesudah=1, lanjut=True)
        eb.paragraph_format.page_break_before = True
        huruf(eb.add_run(b["label"]), 8.5, True, color=ORANYE)
        huruf(eb.add_run(" "), 8.5)
        huruf(eb.add_run(b["judul"]), 8.5, color=TEKS3)
        if k == 0:
            N.nid += 1; BD.tanda(eb, b["kunci"], N.nid)
        h = N.p(sesudah=4, lanjut=True)
        h.paragraph_format.tab_stops.add_tab_stop(Cm(LEBAR), WD_TAB_ALIGNMENT.RIGHT)
        N.tulis(h, judul_slide(no, judul), size=13, bold=True, color=NAVY)
        huruf(h.add_run("	"), 9)
        huruf(h.add_run(f"Slide {no} dari {JUMLAH_SLIDE}, {durasi(teks)}"), 9, color=TEKS3)
        N.nid += 1; BD.tanda(h, f"s{no}", N.nid)
        par = [t for t in teks if t]
        baris = sum(math.ceil(len(BD.isi(t)) / 130) for t in par)
        tinggi_teks = baris * 0.49 + len(par) * 0.22
        img = max(6.2, min(11.6, TINGGI - 1.6 - tinggi_teks - 2.0))
        ss = SS / f"slide-{no:02d}.png"
        if ss.exists():
            q = N.p(sesudah=8, lanjut=True, rata="c")
            q.add_run().add_picture(str(ss), height=Cm(img))
        N.badan(teks, "id")


def lengkap(hal):
    N = Naskah(JUDUL_DOK)
    sampul(N)
    daftar_isi(N, hal)
    alur(N, hal)
    for b in BAGIAN: bagian(N, b)
    for sec in N.d.sections:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    return N


def ke_pdf(docx, keluar):
    tmp = Path(tempfile.mkdtemp())
    subprocess.run([SOFFICE, "-env:UserInstallation=file:///" + str(tmp / "lo").replace("\\", "/"), "--headless",
                    "--convert-to", "pdf", "--outdir", str(keluar), str(docx)], check=True, capture_output=True, timeout=300)
    shutil.rmtree(tmp, ignore_errors=True)
    return keluar / (docx.stem + ".pdf")


def halaman(docx):
    import pymupdf
    tmp = Path(tempfile.mkdtemp())
    pdf = pymupdf.open(ke_pdf(docx, tmp))
    teks = [re.sub(r"\s+", " ", pg.get_text()) for pg in pdf]
    cari = [("alur", "ALUR Alur Paparan Urutan bicara")]
    for b in BAGIAN:
        cari.append((b["kunci"], f"{b['label']} {b['judul']}"))
        cari += [(f"s{s[0]}", " ".join(judul_slide(s[0], s[1]).split()) + f" Slide {s[0]} dari") for s in b["slide"]]
    hal, mulai = {}, 2
    for ke, s in cari:
        for i in range(mulai, len(teks)):
            if s in teks[i]:
                kaki = re.search(r"www\.bnpb\.go\.id (\d+)", teks[i])
                hal[ke] = int(kaki.group(1)) if kaki else i; mulai = i; break
    n = len(pdf); pdf.close(); shutil.rmtree(tmp, ignore_errors=True)
    return hal, n


if __name__ == "__main__":
    assert siapkan_ss() == JUMLAH_SLIDE
    KELUAR.mkdir(parents=True, exist_ok=True)
    jalur = KELUAR / f"{NAMA}.docx"
    lengkap({}).simpan(jalur)
    hal, _ = halaman(jalur)
    perlu = 1 + len(BAGIAN) + sum(len(b["slide"]) for b in BAGIAN)
    assert len(hal) == perlu, (perlu, sorted(hal))
    assert sorted(s[0] for b in BAGIAN for s in b["slide"]) == list(range(1, JUMLAH_SLIDE + 1))
    for _ in range(3):                      # nomor terisi bisa menggeser tata letak: hitung ulang sampai tetap
        lengkap(hal).simpan(jalur)
        baru, _n = halaman(jalur)
        if baru == hal: break
        hal = baru
    pdf = ke_pdf(jalur, KELUAR)
    import pymupdf
    n = len(pymupdf.open(pdf))
    print(jalur); print(pdf, f"({n} halaman, sekitar {round(total_menit())} menit, {sum(kata(s[3]) for b in BAGIAN for s in b['slide'])} kata)")
