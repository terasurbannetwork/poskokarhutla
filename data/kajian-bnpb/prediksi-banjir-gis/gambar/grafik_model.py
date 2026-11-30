"""Bangun HTML grafik hasil uji model kerawanan dari hasil.json (angka tidak diketik tangan).

    python grafik_model.py   -> auc-model.html, faktor.html  (lalu: node render.mjs auc-model faktor)
"""
import json
import pathlib

DI = pathlib.Path(__file__).resolve().parent
HASIL = DI.parents[3] / "data/raw/banjir/kerawanan/hasil.json"
H = json.loads(HASIL.read_text(encoding="utf-8"))["n_th"]
N = H["nilai"]

KEPALA = """<!doctype html><html lang="id"><meta charset="utf-8"><style>
@font-face{font-family:Roboto;src:url(FONT/Roboto-Regular.ttf);font-weight:400}
@font-face{font-family:Roboto;src:url(FONT/Roboto-Bold.ttf);font-weight:700}
body{margin:0;background:#fff;font-family:Roboto}#w{width:1140px;padding:8px 0}
text{font-family:Roboto}</style><body><div id="w">"""

def koma(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")

def batang(baris, x0, x1, judul_cat, lebar=1140, label_w=330, skala=(0, 1), nt=5):
    """baris: (label, nilai, bawah, atas, warna) atau ('#', judul_kelompok)."""
    y, isi = 10, []
    a, b = skala
    px = lambda v: label_w + (v - a) / (b - a) * (lebar - label_w - 90)
    tinggi = sum(34 if r[0] == "#" else 40 for r in baris) + 70
    for t in [a + i * (b - a) / nt for i in range(nt + 1)]:
        isi.append(f'<line x1="{px(t):.1f}" y1="0" x2="{px(t):.1f}" y2="{tinggi-50}" stroke="#E5E7EB"/>'
                   f'<text x="{px(t):.1f}" y="{tinggi-30}" font-size="15" fill="#4B5563" text-anchor="middle">{koma(t,1) if t else "0"}</text>')
    for r in baris:
        if r[0] == "#":
            isi.append(f'<text x="8" y="{y+22}" font-size="15" font-weight="700" fill="#051C2C">{r[1]}</text>')
            y += 34
            continue
        lab, v, lo, hi, w = r
        isi.append(f'<text x="{label_w-12}" y="{y+24}" font-size="16" fill="#111827" text-anchor="end">{lab}</text>'
                   f'<rect x="{px(a):.1f}" y="{y+8}" width="{px(v)-px(a):.1f}" height="24" fill="{w}"/>')
        if lo is not None:
            isi.append(f'<line x1="{px(lo):.1f}" y1="{y+20}" x2="{px(hi):.1f}" y2="{y+20}" stroke="#051C2C" stroke-width="1.6"/>'
                       f'<line x1="{px(lo):.1f}" y1="{y+13}" x2="{px(lo):.1f}" y2="{y+27}" stroke="#051C2C" stroke-width="1.6"/>'
                       f'<line x1="{px(hi):.1f}" y1="{y+13}" x2="{px(hi):.1f}" y2="{y+27}" stroke="#051C2C" stroke-width="1.6"/>')
        ujung = px(hi if hi is not None else v)
        isi.append(f'<text x="{ujung+8:.1f}" y="{y+25}" font-size="16" font-weight="700" fill="#051C2C">{koma(v)}</text>')
        y += 40
    isi.append(f'<text x="8" y="{tinggi-6}" font-size="14" fill="#4B5563">{judul_cat}</text>')
    return f'<svg width="{lebar}" height="{tinggi}" xmlns="http://www.w3.org/2000/svg">{"".join(isi)}</svg>'

OR, AB, NV = "#D95F0E", "#9CA3AF", "#1F4E79"
def b(kode, lab, w):
    lo_hi = N[kode]["auc"]
    return (lab, lo_hi[0], lo_hi[1], lo_hi[2], w)

baris = [("#", "Model faktor fisik (medan FABDEM, hujan, lahan, tanah, sungai)"),
         b("XGB_F", "XGBoost", OR), b("RF_F", "Random forest", OR), b("LR_F", "Regresi logistik", OR),
         b("FR_F", "Frequency ratio", OR), b("AHP_F", "AHP bobot pustaka", OR),
         ("#", "Model gabungan (faktor fisik + penduduk + riwayat)"),
         b("XGB_G", "XGBoost", NV), b("RF_G", "Random forest", NV), b("LR_G", "Regresi logistik", NV),
         b("FR_G", "Frequency ratio", NV),
         ("#", "Pembanding"),
         b("B_riw3", "Riwayat kejadian 2019-2021", AB), b("B_pend", "Kepadatan penduduk", AB),
         b("B_ina", "Peta bahaya InaRISK", AB)]
cat = ("7.270 kecamatan; dinilai pada provinsi dan tahun 2022-2025 yang tidak dipakai melatih; "
       "garis = selang 99,55% bootstrap per provinsi (koreksi Bonferroni 11 perbandingan).")
(DI / "auc-model.html").write_text(KEPALA + batang(baris, 0, 1, cat) + "</div>", encoding="utf-8")

# Faktor paling berpengaruh: rata-rata |SHAP| XGBoost model fisik, 12 teratas
NAMA = {"lahan_bangun": "Porsi lahan terbangun", "tutup_kedap": "Porsi tutupan kedap air", "lahan_tani": "Porsi lahan pertanian",
        "log_luas": "Luas kecamatan", "elev_p10": "Elevasi rendah (persentil 10)", "tanah_lempung": "Kadar lempung tanah",
        "porsi_hand2": "Porsi lahan < 2 m di atas alur (HAND)", "hujan_tahunan": "Hujan tahunan rata-rata",
        "tanah_pasir": "Kadar pasir tanah", "debit_maks_log": "Debit sungai terbesar terdekat",
        "kerapatan_alur": "Kerapatan alur", "jarak_pantai_p50": "Jarak ke pantai", "lereng_p90": "Lereng curam (persentil 90)",
        "lahan_semak_rumput": "Porsi semak dan rumput", "jarak_sungai100_p50": "Jarak ke sungai besar",
        "porsi_landai": "Porsi lahan landai", "hujan_maks3_rata": "Hujan 3 hari maksimum"}
shap = sorted(H["shap_XGB_F"].items(), key=lambda kv: -kv[1])[:12]
mx = shap[0][1]
baris2 = [(NAMA.get(k, k), v, None, None, OR) for k, v in shap]
cat2 = "Rata-rata nilai mutlak SHAP model XGBoost faktor fisik; menjelaskan isi model, bukan sebab fisik banjir."
lebar_skala = 0.8 if mx < 0.7 else 1.0
(DI / "faktor.html").write_text(KEPALA + batang(baris2, 0, lebar_skala, cat2, label_w=380, skala=(0, lebar_skala), nt=4) + "</div>",
                                encoding="utf-8")
print("ok", HASIL)
