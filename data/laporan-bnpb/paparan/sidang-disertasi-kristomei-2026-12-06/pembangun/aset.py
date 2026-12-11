"""Aset gambar untuk 4 arah visual: ikon Lucide PNG, peta lima pulau besar, foto pudar."""
import json, os
import pymupdf
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

D = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser("~/.claude/skills/ppt-konsultan/bnpb")
GLIF = json.load(open(SK + "/scripts/glif.json", encoding="utf8"))
TAMBAH = {
    "circle-check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "circle-alert": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
    "chevrons-up": '<path d="m17 11-5-5-5 5"/><path d="m17 18-5-5-5 5"/>',
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/><path d="M3 10h18"/>',
    "crosshair": '<circle cx="12" cy="12" r="10"/><line x1="22" x2="18" y1="12" y2="12"/><line x1="6" x2="2" y1="12" y2="12"/><line x1="12" x2="12" y1="6" y2="2"/><line x1="12" x2="12" y1="22" y2="18"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "building": '<rect width="16" height="20" x="4" y="2" rx="2" ry="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/>',
}
IKON = {
    "doktrin": "lucide:book-open", "organisasi": "lucide:network", "latihan": "lucide:target",
    "materiil": "wrench", "pimpin": "chevrons-up", "sdm": "lucide:users", "fasilitas": "building",
    "kebijakan": "lucide:landmark", "cek": "circle-check", "awas": "circle-alert", "kalender": "calendar",
    "rekrut": "lucide:user-check", "didik": "lucide:graduation-cap", "tugas": "lucide:shield-check",
    "gunung": "lucide:mountain", "pangkat": "chevrons-up", "keahlian": "crosshair", "skala": "lucide:scale",
    "tangan": "lucide:hand-heart", "jaring": "lucide:network", "lapis": "lucide:layers",
}


def ikon(nama, hexw):
    f = f"{D}/ik/{nama}-{hexw}.png"
    if os.path.exists(f):
        return f
    k = IKON[nama]
    isi = TAMBAH.get(k) or GLIF[k]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 24 24" fill="none" '
           f'stroke="#{hexw}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{isi}</svg>')
    doc = pymupdf.open("svg", svg.encode())
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=True)
    pix.save(f)
    return f


# Kelompok pulau dari kode provinsi
def pulau(kode):
    k = int(kode[:2])
    if 11 <= k <= 21: return "Sumatra"
    if 31 <= k <= 36: return "Jawa"
    if 61 <= k <= 65: return "Kalimantan"
    if 71 <= k <= 76: return "Sulawesi"
    if 91 <= k <= 99: return "Papua"
    return "lain"


GEO = json.load(open(SK + "/assets/proyek-bnpb/geo/provinsi.json", encoding="utf8"))


def peta(nama, warna, garis=None, lebar_garis=0.0, latar=None, dpi=300, ukuran=(12, 4.6), batas=(95.0, 141.0, -11.0, 6.0), pangkas=True):
    """warna: dict pulau -> hex (atau None untuk tak digambar); garis: hex tepi."""
    f = f"{D}/img/{nama}.png"
    if not pangkas:
        ukuran = (ukuran[0], ukuran[0] * (batas[3] - batas[2]) / (batas[1] - batas[0]))
    fig = plt.figure(figsize=ukuran, dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(batas[0], batas[1]); ax.set_ylim(batas[2], batas[3]); ax.set_aspect("equal"); ax.axis("off")
    for ft in GEO["features"]:
        p = pulau(ft["properties"]["kode"])
        c = warna.get(p)
        if c is None:
            continue
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        patches = [Polygon(ring[0], closed=True) for ring in polys if len(ring[0]) > 2]
        col = PatchCollection(patches, facecolor="#" + c if c != "none" else "none",
                              edgecolor=("#" + garis) if garis else "none", linewidth=lebar_garis)
        ax.add_collection(col)
    fig.savefig(f, transparent=True, dpi=dpi)
    plt.close(fig)
    # pangkas bening
    if pangkas:
        im = Image.open(f); bb = im.getbbox(); im.crop(bb).save(f)
    return f


def foto_pudar():
    im = Image.open(f"{D}/img/foto-ka.png").convert("RGBA")
    w, h = im.size
    a = im.split()[3]
    import numpy as np
    arr = np.array(a, dtype=float)
    ramp = np.clip((np.arange(w) - 0.02 * w) / (0.42 * w), 0, 1) ** 1.4
    arr = arr * ramp[None, :]
    im.putalpha(Image.fromarray(arr.astype("uint8")))
    im.save(f"{D}/img/foto-pudar.png")


if __name__ == "__main__":
    for n in IKON:
        for c in ["FFFFFF", "051C2C", "D9600B", "4E5B31", "C9A227", "6B7280"]:
            ikon(n, c)
    # Arah B: peta latar navy, lima pulau besar bertepi emas
    peta("peta-b", {p: "0E2C44" for p in ["Sumatra", "Jawa", "Kalimantan", "Sulawesi", "Papua"]} | {"lain": "0A2438"},
         garis="C9A227", lebar_garis=0.35)
    # Arah C sampul: lima pulau zaitun, lainnya abu-biru
    peta("peta-c", {"Sumatra": "4E5B31", "Jawa": "4E5B31", "Kalimantan": "4E5B31", "Sulawesi": "4E5B31",
                    "Papua": "4E5B31", "lain": "C9CFB8"}, garis="F5F4EE", lebar_garis=0.25, pangkas=False)
    # Arah C isi: tipologi wilayah responden
    peta("peta-c-isi", {"Papua": "3A4524", "Sumatra": "7D8A55", "Kalimantan": "B5BE92", "Jawa": "DADDCF",
                        "Sulawesi": "DADDCF", "lain": "DADDCF"}, garis="FFFFFF", lebar_garis=0.25, ukuran=(10, 4.2), pangkas=False)
    foto_pudar()
    print("ok")
