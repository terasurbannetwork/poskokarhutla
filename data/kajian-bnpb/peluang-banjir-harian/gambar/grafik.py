"""Gambar dokumen Sistem Peluang Banjir Harian, dari hasil_harian.json (angka tidak diketik tangan).

    python grafik.py   -> alur.html, tangkap.html, hand.html, faktor.html   lalu: node render.mjs alur tangkap hand faktor
"""
import json
import pathlib

DI = pathlib.Path(__file__).resolve().parent
H = json.loads((DI.parents[3] / "data/raw/banjir/kerawanan/hasil_harian.json").read_text(encoding="utf-8"))

KEPALA = """<!doctype html><html lang="id"><meta charset="utf-8"><style>
@font-face{font-family:Roboto;src:url(FONT/Roboto-Regular.ttf);font-weight:400}
@font-face{font-family:Roboto;src:url(FONT/Roboto-Medium.ttf);font-weight:500}
@font-face{font-family:Roboto;src:url(FONT/Roboto-Bold.ttf);font-weight:700}
body{margin:0;background:#fff;font-family:Roboto}#w{width:1140px;padding:10px 0}text{font-family:Roboto}
.k{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;height:100%;padding:0 10px;box-sizing:border-box}
.k b{font-size:17px;color:#051C2C}.k span{font-size:13px;color:#4B5563;margin-top:4px;line-height:1.3}.k.p b{color:#fff}.k.p span{color:#DCE6F2}
</style><body><div id="w">"""
NAVY, OR, AB, BIRU = "#051C2C", "#D95F0E", "#9CA3AF", "#1F4E79"
koma = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")


def simpan(nama, isi):
    (DI / f"{nama}.html").write_text(KEPALA + isi + "</div>", encoding="utf-8")


# 1. Alur sistem
kotak = [("in", "Curah hujan", "hari ini, 3, 7, 30 hari"), ("in", "Kondisi tetap kecamatan", "medan, sungai, lahan, tanah"),
         ("p", "Model peluang", "bobot dipelajari dari kejadian 2016-2021"), ("p", "Peluang banjir", "persen per kecamatan per hari"),
         ("out", "Status", "Normal, Waspada, Siaga, Awas"), ("out", "Dashboard dan peringatan", "7.270 kecamatan")]
x, isi = 10, []
for i, (j, a, b) in enumerate(kotak):
    w = 166
    warna = {"in": ("#EEF3F9", "#C9D6E6"), "p": (BIRU, BIRU), "out": ("#FFF4EC", "#F4C9A8")}[j]
    isi.append(f'<rect x="{x}" y="20" width="{w}" height="96" rx="12" fill="{warna[0]}" stroke="{warna[1]}" stroke-width="2"/>'
               f'<foreignObject x="{x}" y="20" width="{w}" height="96"><div xmlns="http://www.w3.org/1999/xhtml" class="k {"p" if j == "p" else ""}"><b>{a}</b><span>{b}</span></div></foreignObject>')
    if i < len(kotak) - 1:
        isi.append(f'<path d="M{x + w + 4} 68 h14" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#p)"/>')
    x += w + 22
simpan("alur", f'<svg viewBox="0 0 1140 136" width="1140" height="136"><defs><marker id="p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker></defs>{"".join(isi)}</svg>')


# 2. Kejadian tertangkap pada tingkat Siaga
def batang(baris, cat, maks, satuan="%", langkah=5, des=1):
    lw, lebar = 330, 1140
    px = lambda v: lw + v / maks * (lebar - lw - 110)
    y, s = 10, []
    for t in range(0, int(maks) + 1, langkah):
        s.append(f'<line x1="{px(t)}" y1="0" x2="{px(t)}" y2="{len(baris) * 44 + 6}" stroke="#E5E7EB"/><text x="{px(t)}" y="{len(baris) * 44 + 24}" font-size="14" fill="#4B5563" text-anchor="middle">{t}{"" if satuan.startswith(" ") else satuan}</text>')
    for lab, v, w in baris:
        s.append(f'<text x="{lw - 12}" y="{y + 22}" font-size="16" fill="#111827" text-anchor="end">{lab}</text>'
                 f'<rect x="{lw}" y="{y + 6}" width="{px(v) - lw}" height="26" fill="{w}"/>'
                 f'<text x="{px(v) + 8}" y="{y + 25}" font-size="16" font-weight="700" fill="{NAVY}">{koma(v, des)}{satuan}</text>')
        y += 44
    tinggi = len(baris) * 44 + 54
    s.append(f'<text x="8" y="{tinggi - 4}" font-size="14" fill="#4B5563">{cat}</text>')
    return f'<svg viewBox="0 0 {lebar} {tinggi}" width="{lebar}" height="{tinggi}">{"".join(s)}</svg>'


a = H["alarm_uji"]
simpan("tangkap", batang([("Sistem ini (hujan dan kondisi daerah)", 100 * a["XGB_H"]["Siaga"]["recall"], OR),
                          ("Kebiasaan banjir bulanan", 100 * a["B_klim"]["Siaga"]["recall"], AB),
                          ("Hujan tiga hari saja", 100 * a["B_hujan"]["Siaga"]["recall"], AB)],
                         "Dari 100 banjir 2022-2025, berapa yang terjadi di kecamatan yang hari itu berstatus Siaga. Tiap cara memberi Siaga ke sekitar 180 kecamatan per hari.", 25, " dari 100", 5, 0))

# 3. Hujan sama, risiko beda: HAND
K = H["kurva_r3_uji"]
bt = [0] + K["bin_r3_batas_dalam"]
lbl = [f"{bt[i]}-{bt[i + 1]}" for i in range(7)] + [f"{bt[7]}+"]
P = [[(v or 0) * 100 for v in r[:8]] for r in K["hand"]["p_empiris_uji"][:4]]
mx = 35
x0, y0, w, h = 70, 14, 1000, 300
s = []
for t in range(0, mx + 1, 5):
    yy = y0 + h - h * t / mx
    s.append(f'<line x1="{x0}" x2="{x0 + w}" y1="{yy}" y2="{yy}" stroke="#E5E7EB"/><text x="{x0 - 10}" y="{yy + 5}" font-size="14" fill="#4B5563" text-anchor="end">{t}</text>')
for i, l in enumerate(lbl):
    s.append(f'<text x="{x0 + i * w / 7}" y="{y0 + h + 22}" font-size="14" fill="#4B5563" text-anchor="middle">{l}</text>')
warna = [NAVY, BIRU, "#5B9BD5", "#B8C7D9"]
nama = ["Tanah hampir sejajar sungai", "Tanah sedikit di atas sungai", "Tanah cukup tinggi dari sungai", "Tanah jauh lebih tinggi dari sungai"]
for j, r in enumerate(P):
    d = "".join(f"{'L' if i else 'M'}{x0 + i * w / 7:.1f},{y0 + h - h * v / mx:.1f}" for i, v in enumerate(r))
    s.append(f'<path d="{d}" fill="none" stroke="{warna[j]}" stroke-width="{4 if j == 0 else 3}"/>')
    s.append(f'<text x="{x0 + w + 8}" y="{y0 + h - h * r[-1] / mx + 5}" font-size="15" font-weight="700" fill="{warna[j] if j < 3 else "#6B7280"}">{koma(r[-1], 0)}</text>')
s.append(f'<text x="{x0 + w / 2}" y="{y0 + h + 46}" font-size="15" fill="#374151" text-anchor="middle">Hujan tiga hari (mm)</text>')
s.append(f'<text transform="translate(18,{y0 + h / 2}) rotate(-90)" font-size="15" fill="#374151" text-anchor="middle">Banjir per 100 kali hujan</text>')
for j, n in enumerate(nama):
    s.append(f'<rect x="{x0 + (j % 2) * 520}" y="{y0 + h + 62 + (j // 2) * 24}" width="22" height="5" fill="{warna[j]}"/><text x="{x0 + 30 + (j % 2) * 520}" y="{y0 + h + 70 + (j // 2) * 24}" font-size="15" fill="#111827">{n}</text>')
tinggi = y0 + h + 120
simpan("hand", f'<svg viewBox="0 0 1140 {tinggi}" width="1140" height="{tinggi}">{"".join(s)}</svg>')

# 4. Faktor paling berpengaruh
NM = {"lahan_bangun": "Lahan terbangun", "r30": "Hujan sebulan terakhir", "r3_rel": "Hujan 3 hari dibanding biasanya", "r7": "Hujan seminggu terakhir",
      "tutup_kedap": "Permukaan tak menyerap air", "lahan_tani": "Sawah dan ladang", "log_luas": "Luas kecamatan", "r1_rel": "Hujan sehari dibanding biasanya",
      "glo:elev_p10": "Elevasi bagian terendah", "bulan_cos": "Musim", "hujan_tahunan": "Hujan tahunan", "r1": "Hujan hari ini"}
sh = list(H["shap_XGB_H"].items())[:12]
m0 = sh[0][1]
simpan("faktor", batang([(NM.get(k, k), 100 * v / m0, OR if k.startswith(("r", "bulan")) else BIRU) for k, v in sh],
                        "Seberapa menentukan, dibanding yang paling menentukan (= 100). Oranye: hujan dan musim. Biru: kondisi daerah.", 100, "", 20, 0))
print("ok")
