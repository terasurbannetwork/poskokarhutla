"""Aset peta untuk varian hijau-emas arah C: bayangan, kilau emas, dan pendar dipanggang ke PNG
(lebih andal daripada efek gambar di LibreOffice). Kanvas selalu tepat lon 95-141, lat -11..6."""
import io
import numpy as np
from PIL import Image, ImageFilter, ImageChops
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from aset import GEO, pulau, D, ikon

B = (95.0, 141.0, -11.0, 6.0)
LIMA = ["Sumatra", "Jawa", "Kalimantan", "Sulawesi", "Papua"]


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lukis(isi, garis=None, lebar=12.0, dpi=300):
    """isi: pulau -> hex; garis: pulau -> (hex, lw). Kembali PIL RGBA."""
    garis = garis or {}
    fig = plt.figure(figsize=(lebar, lebar * (B[3] - B[2]) / (B[1] - B[0])), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(B[0], B[1]); ax.set_ylim(B[2], B[3]); ax.set_aspect("equal"); ax.axis("off")
    for ft in GEO["features"]:
        p = pulau(ft["properties"]["kode"])
        c = isi.get(p)
        if c is None:
            continue
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        patches = [Polygon(r[0], closed=True) for r in polys if len(r[0]) > 2]
        e = garis.get(p)
        ax.add_collection(PatchCollection(patches, facecolor="#" + c if c != "none" else "none",
                                          edgecolor="#" + e[0] if e else "none", linewidth=e[1] if e else 0))
    buf = io.BytesIO(); fig.savefig(buf, transparent=True, dpi=dpi, format="png"); plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def warnai(alpha, hexc, kali=1.0):
    im = Image.new("RGBA", alpha.size, hx(hexc) + (0,))
    im.putalpha(alpha.point(lambda v: int(v * kali)))
    return im


def geser(im, dx, dy):
    out = Image.new(im.mode, im.size, (0, 0, 0, 0) if im.mode == "RGBA" else 0)
    out.paste(im, (dx, dy))
    return out


def bayang(im, dx=10, dy=16, blur=14, kali=0.35, hexc="1A1A10"):
    a = geser(im.split()[3], dx, dy).filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(warnai(a, hexc, kali), im)


def gradien_emas(ukuran):
    w, h = ukuran
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = (0.75 * yy / h + 0.25 * xx / w)
    v = (np.sin(t * 2 * np.pi * 1.6 - 0.6) + 1) / 2  # pita kilau berulang
    stops = [(0.0, hx("7A5C0E")), (0.35, hx("B8901F")), (0.62, hx("DDB955")), (0.85, hx("F4E3A1")), (1.0, hx("FFF4CF"))]
    out = np.zeros((h, w, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (v >= p0) & (v <= p1)
        f = ((v - p0) / (p1 - p0))[m][:, None]
        out[m] = np.array(c0) * (1 - f) + np.array(c1) * f
    return Image.fromarray(out.astype("uint8"), "RGB")


def simpan(im, nama):
    f = f"{D}/img/{nama}.png"; im.save(f); return f


def bangun():
    # C1/C3: pulau hijau tua di atas gading, bayangan lembut
    lain = lukis({"lain": "D9D5C3"}, {"lain": ("F7F4EA", 0.3)})
    lima = lukis({p: "1C4A2E" for p in LIMA}, {p: ("2E6B42", 0.3) for p in LIMA})
    simpan(Image.alpha_composite(lain, bayang(lima, 8, 14, 12, 0.32)), "peta-h1")
    # C2: pulau hijau, tepi emas berpendar, di atas hijau malam
    lain = lukis({"lain": "1F4430"})
    isi = lukis({p: "1A4029" for p in LIMA})
    tepi = lukis({p: "none" for p in LIMA}, {p: ("E3C25E", 0.55) for p in LIMA})
    pendar = warnai(tepi.split()[3].filter(ImageFilter.GaussianBlur(9)), "E3C25E", 1.6)
    im = Image.alpha_composite(lain, pendar); im = Image.alpha_composite(im, isi); im = Image.alpha_composite(im, tepi)
    simpan(im, "peta-h2")
    # C4: pulau emas berkilau, ditimbulkan (ekstrusi) + bayangan
    lain = lukis({"lain": "234A33"}, {"lain": ("163522", 0.3)})
    topeng = lukis({p: "FFFFFF" for p in LIMA}).split()[3]
    tepi = lukis({p: "none" for p in LIMA}, {p: ("5A440A", 0.35) for p in LIMA}).split()[3]
    dasar = Image.new("RGBA", topeng.size, (0, 0, 0, 0))
    a_bay = geser(topeng, 6, 30).filter(ImageFilter.GaussianBlur(16))
    dasar = Image.alpha_composite(dasar, warnai(a_bay, "000000", 0.55))
    for k in range(14, 0, -1):  # sisi timbul
        dasar = Image.alpha_composite(dasar, warnai(geser(topeng, 0, k), "5E470B"))
    emas = gradien_emas(topeng.size).convert("RGBA"); emas.putalpha(topeng)
    dasar = Image.alpha_composite(dasar, emas)
    dasar = Image.alpha_composite(dasar, warnai(tepi, "5A440A", 0.9))
    simpan(Image.alpha_composite(lain, dasar), "peta-h4")
    # tipologi: terang dan gelap (urutan: Papua > Sumatra > Kalimantan > lain)
    simpan(bayang(lukis({"Papua": "12301F", "Sumatra": "2E6B42", "Kalimantan": "C9A227", "Jawa": "E1DFD3",
                          "Sulawesi": "E1DFD3", "lain": "E1DFD3"}, {p: ("FFFFFF", 0.3) for p in LIMA + ["lain"]}, lebar=10),
                     6, 10, 9, 0.22), "peta-ti-terang")
    simpan(lukis({"Papua": "E3C25E", "Sumatra": "8DB580", "Kalimantan": "4E7F5A", "Jawa": "2A4A36",
                  "Sulawesi": "2A4A36", "lain": "2A4A36"}, {p: ("12301F", 0.3) for p in LIMA + ["lain"]}, lebar=10),
           "peta-ti-gelap")
    for n in ("gunung", "pangkat", "kalender", "keahlian", "awas"):
        for c in ("1C4A2E", "9C7A12", "E3C25E", "F2EFE4", "12301F", "B3122B", "FFFFFF"):
            ikon(n, c)
    print("aset ok")


if __name__ == "__main__":
    bangun()
