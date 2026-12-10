"""Paparan Kebencanaan Aceh 101226 di cangkang deck 161126 Revisi 1 (pemilik 9 Des 2026: harus sama dengan deck 161126).

Halaman 1 sampai 5, 11, 12, 14 tetap dari cangkang (data DIBI 2025 dan risiko gempa tidak berubah); tanggal sampul diganti.
Halaman 6 sampai 10 diganti slide situasi banjir 10 Des (generator situasi_banjir.py --lengkap, diimpor deck.py: IMPOR).
Halaman 13 karhutla: angka teks diganti dari data situs 9 Des 2026 (peta_karhutla*.json); gambar peta dipakai ulang karena
tidak ada kab/kota yang berpindah kelas warna (Lainnya naik 14 ha, kab terdekat ambang 300 dan 100 masih di atasnya).

  python buat_cangkang.py <impor.pptx hasil deck.py, 14 halaman> <keluar.pptx>
"""
import copy, csv, json, re, sys
from pathlib import Path

from pptx import Presentation
from pptx.opc.packuri import PackURI

SINI = Path(__file__).resolve().parent
CANGKANG = SINI.parents[1] / 'kebencanaan-aceh-2026-11-16' / 'Revisi 1' / 'Paparan Kebencanaan Aceh 161126.pptx'
DATA = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/proyek-wilayah/data/sumut-aceh'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def rb(n):
    return f'{round(n):,}'.replace(',', '.')


def ganti_teks(sh, lama, baru):
    """Ganti teks di dalam run tanpa mengubah format; lama harus utuh di satu run."""
    n = 0
    for p in sh.text_frame.paragraphs:
        for r in p.runs:
            if lama in r.text:
                n += r.text.count(lama); r.text = r.text.replace(lama, baru)
    return n


def isi_sel(sh, baru):
    """Kotak teks satu run: ganti seluruh isinya."""
    rs = [r for p in sh.text_frame.paragraphs for r in p.runs]
    rs[0].text = baru
    for r in rs[1:]:
        r.text = ''


def salin_slide(src, dst, src_prs):
    """Salin slide src (presentasi lain) ke akhir dst, beserta gambar dan grafiknya (nama part dibuat baru)."""
    lay = dst.slides[5].slide_layout
    baru = dst.slides.add_slide(lay)
    for ph in list(baru.placeholders):
        ph._element.getparent().remove(ph._element)
    peta = {}
    pkg = dst.part.package
    for rid, rel in src.part.rels.items():
        if rel.is_external or rel.reltype.endswith(('/slideLayout', '/notesSlide')):
            continue
        if rel.reltype.endswith('/slide'):   # tautan pita bagian dan daftar isi (tautan.py): ke slide bernomor sama di cangkang
            i = [s.part for s in src_prs.slides].index(rel.target_part)
            assert i < 5 or i >= 10, f'tautan ke halaman impor {i + 1}'
            peta[rid] = baru.part.relate_to(dst.slides[i].part, rel.reltype)
            continue
        part = rel.target_part
        if True:
            pola = re.sub(r'\d*(\.\w+)$', r'%d\1', str(part.partname))
            part.partname = pkg.next_partname(pola)
            for _, r2 in part.rels.items():   # xlsx tertanam di grafik
                if not r2.is_external:
                    pola2 = re.sub(r'\d*(\.\w+)$', r'%d\1', str(r2.target_part.partname))
                    r2.target_part.partname = pkg.next_partname(pola2)
        peta[rid] = baru.part.relate_to(part, rel.reltype)
    sp = baru.shapes._spTree
    for el in list(sp)[2:]:
        sp.remove(el)
    for el in list(src.shapes._spTree)[2:]:
        sp.append(copy.deepcopy(el))
    bg = src._element.cSld.bg
    if bg is not None:
        baru._element.cSld.insert(0, copy.deepcopy(bg))
    for el in baru._element.iter():
        for at in ('embed', 'id', 'link'):
            k = f'{{{R_NS}}}{at}'
            if el.get(k) in peta:
                el.set(k, peta[el.get(k)])
    return baru


def pindah(prs, dari, ke):
    lst = prs.slides._sldIdLst
    el = list(lst)[dari]
    lst.remove(el); lst.insert(ke, el)


def hapus(prs, i):
    lst = prs.slides._sldIdLst
    el = list(lst)[i]
    prs.part.drop_rel(el.rId); lst.remove(el)


def main(impor, keluar):
    P = Presentation(str(CANGKANG))
    I = Presentation(str(impor))
    assert len(P.slides) == 14 and len(I.slides) == 14, (len(P.slides), len(I.slides))

    # 1. sampul: tanggal
    # pil "Jakarta, tanggal" dibuang (pemilik 22 Nov 2026: "pill jakarta 22nov hapus")
    for s in P.slides:
        for sh in list(s.shapes):
            if sh.has_text_frame and sh.text_frame.text.strip().startswith('Jakarta,'):
                sh._element.getparent().remove(sh._element)

    # 2. halaman 6 sampai 10: situasi banjir 10 Des
    for k in range(5, 10):
        salin_slide(I.slides[k], P, I)
    for k in range(5):
        pindah(P, len(P.slides) - 5 + k, 5 + k)
    for _ in range(5):
        hapus(P, 10)
    assert len(P.slides) == 14

    # 3. halaman 13: karhutla dari data situs 9 Des 2026
    PV = json.load(open(DATA / 'peta_karhutla.json', encoding='utf-8'))['prov']['11']
    luas_prov = sum(PV['luas'])
    K = [r for r in csv.DictReader(open(DATA / 'ac' / 'karhutla.csv', encoding='utf-8')) if not r['kab'].startswith('Lainnya')]
    assert len(K) == 12
    top = sum(int(r['luas']) for r in K)
    n_kab = len(list(csv.DictReader(open(DATA / 'ac' / 'luas_kab.csv', encoding='utf-8'))))
    s13 = P.slides[12]
    T = [sh for sh in s13.shapes if sh.has_text_frame]
    teks = lambda sh: sh.text_frame.text
    judul = [sh for sh in T if teks(sh).startswith('Karhutla dan Gunung Api')][0]
    assert ganti_teks(judul, '11.914', rb(luas_prov)) == 1
    sm = [sh for sh in T if teks(sh).startswith('Sumber: NASA FIRMS')][0]
    assert ganti_teks(sm, '16 Nov 2026', '9 Des 2026') == 2
    # baris tabel: kotak teks berkolom x 635 (kab), 739 (hotspot), 823 (luas), urut y
    kol = lambda x: sorted([sh for sh in T if abs(sh.left / 12700 - x) < 2 and 160 < sh.top / 12700 < 425], key=lambda s: s.top)
    kab, hot, ls = kol(635), kol(739), kol(823)
    assert len(kab) == len(hot) == len(ls) == 14, (len(kab), len(hot), len(ls))
    lama = {teks(kab[i]): teks(ls[i]) for i in range(12)}
    for i, r in enumerate(K):
        isi_sel(kab[i], r['kab']); isi_sel(hot[i], rb(int(r['hotspot']))); isi_sel(ls[i], rb(int(r['luas'])))
    isi_sel(kab[12], f'Lainnya ({n_kab - 12} kab/kota)'); isi_sel(ls[12], rb(luas_prov - top))
    isi_sel(ls[13], rb(luas_prov))
    # label peta "Nama  angka": angka baru dari tabel
    baru = {r['kab']: rb(int(r['luas'])) for r in K}
    for sh in T:
        m = re.fullmatch(r'(.+?)\s{2}([\d.]+)', teks(sh))
        if m and m[1] in baru:
            assert ganti_teks(sh, m[2], baru[m[1]]) == 1
    # gunung api: tiga gunung api Aceh, semuanya Normal (MAGMA 9 Des 2026)
    GA = json.load(open(DATA / 'gunungapi_status.json', encoding='utf-8'))['gunung']
    ga = [g for g in GA if g['prov'].replace('Daerah Istimewa ', '') == 'Aceh']
    assert ga and all(g['level'] == 1 for g in ga), ga
    nm = [g['nama'].replace('Bur Ni Telong', 'Burni Telong') for g in ga]
    bt = [sh for sh in T if teks(sh) == 'Burni Telong'][0]
    isi_sel(bt, ', '.join(nm[:-1]) + ', dan ' + nm[-1] if len(nm) > 2 else ' dan '.join(nm))
    # subjudul di bawah judul dibuang (pemilik 23 Nov 2026: "ini hapus, heading cukup ini aja"; 9 Des 2026 ditegaskan ulang)
    for s in P.slides:
        for sh in list(s.shapes):
            if sh.has_text_frame and 60 < sh.top / 12700 < 85 and sh.left / 12700 < 50 and sh.height / 12700 < 25 and sh.text_frame.text.strip():
                sh._element.getparent().remove(sh._element)
    # tanpa subjudul: judul, ikon, dan logo ditengahkan di pita kepala seperti halaman situasi banjir (pemilik 9 Des 2026: "rapihin spacing headernya")
    from pptx.enum.text import MSO_ANCHOR
    E = 12700
    for s in P.slides:
        sh = {x.name: x for x in s.shapes}
        t, o = sh.get('TextBox 3'), sh.get('Oval 1')
        if not (t and o and abs(t.top / E - 21.6) < 1 and abs(t.left / E - 81.2) < 1):
            continue
        t.top, t.height = int(23.5 * E), int(65 * E); t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        c = 23.5 + 65 / 2
        o.top = int((c - 15) * E); sh['Picture 2'].top = int((c - 9.6) * E)
        sh['Picture 7'].top = int((c - 25.95) * E); sh['Picture 8'].top = int((c - 12.6) * E)
    print('luas', luas_prov, 'top12', top, 'lainnya', luas_prov - top, 'label lama', lama)
    P.save(str(keluar))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
