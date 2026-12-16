"""Ornamen militer raster berkualitas tinggi (dibuat dengan PIL, supersampling):
bintang bersayap ala lencana (bulu melengkung bertumpuk, dua sisi terang-gelap = timbul; bintang bersegi),
bintang bersegi tunggal. Keluaran PNG transparan di img/."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
SS = 4  # supersampling


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gradien_v(w, h, stops, y0=0, y1=None):
    y1 = h if y1 is None else y1
    t = np.clip((np.arange(h) - y0) / max(1, (y1 - y0)), 0, 1)
    out = np.zeros((h, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1)
        f = ((t[m] - p0) / (p1 - p0))[:, None]
        out[m] = np.array(hx(c0)) * (1 - f) + np.array(hx(c1)) * f
    arr = np.repeat(out[:, None, :], w, axis=1).astype("uint8")
    return Image.fromarray(arr, "RGB")


def isi_poligon(kanvas, titik, stops, garis=None, lebar_garis=0):
    """Isi poligon dengan gradien vertikal sebatas kotak pembatas poligon."""
    w, h = kanvas.size
    ys = [p[1] for p in titik]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(titik, fill=255)
    g = gradien_v(w, h, stops, int(min(ys)), int(max(ys))).convert("RGBA")
    g.putalpha(m)
    kanvas.alpha_composite(g)
    if garis:
        ImageDraw.Draw(kanvas).line(titik + [titik[0]], fill=hx(garis) + (255,), width=lebar_garis, joint="curve")


TERANG = [(0, "FFF6D0"), (0.45, "F2D27A"), (1, "C99A2E")]
GELAP = [(0, "D9AE48"), (0.55, "A9791E"), (1, "6E4C0E")]


def bulu(kanvas, s, x0, yb, x1, y1, tebal, sisi, cx):
    """Bulu melengkung: garis tengah kuadratik dari pangkal ke ujung, ujung membulat; sisi atas terang, bawah gelap."""
    def P(t):
        pcx, pcy = x0 + 0.62 * (x1 - x0), yb + 0.12 * (y1 - yb)
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * pcx + t * t * x1
        y = (1 - t) ** 2 * yb + 2 * (1 - t) * t * pcy + t * t * y1
        dx = 2 * (1 - t) * (pcx - x0) + 2 * t * (x1 - pcx)
        dy = 2 * (1 - t) * (pcy - yb) + 2 * t * (y1 - pcy)
        n = math.hypot(dx, dy)
        return x, y, dx / n, dy / n
    N = 40
    tengah, atas, bawah = [], [], []
    for i in range(N + 1):
        t = i / N
        x, y, ux, uy = P(t)
        nx, ny = uy, -ux  # normal ke atas (y layar ke bawah)
        if ny > 0: nx, ny = -nx, -ny
        lw = tebal / 2 * (0.7 + 0.3 * math.sin(math.pi * min(1, t * 1.1) / 2))
        tengah.append((x, y))
        atas.append((x + nx * lw, y + ny * lw)); bawah.append((x - nx * lw, y - ny * lw))
    # ujung membulat (setengah lingkaran)
    x, y, ux, uy = P(1)
    nx, ny = uy, -ux
    if ny > 0: nx, ny = -nx, -ny
    lw = tebal / 2
    busur_atas, busur_bawah = [], []
    for k in range(1, 10):
        th = math.pi / 2 * k / 10
        busur_atas.append((x + (nx * math.cos(th) + ux * math.sin(th)) * lw, y + (ny * math.cos(th) + uy * math.sin(th)) * lw))
    for k in range(10, 0, -1):
        th = math.pi / 2 * k / 10
        busur_bawah.append((x + (-nx * math.cos(th) + ux * math.sin(th)) * lw, y + (-ny * math.cos(th) + uy * math.sin(th)) * lw))
    ujung = (x + ux * lw, y + uy * lw)
    f = (lambda p: (cx + (p[0] - cx) * sisi, p[1]))
    poly_atas = [f(p) for p in atas + busur_atas + [ujung] + tengah[::-1]]
    poly_bawah = [f(p) for p in tengah + [ujung] + busur_bawah + bawah[::-1]]
    isi_poligon(kanvas, poly_atas, TERANG)
    isi_poligon(kanvas, poly_bawah, GELAP)
    luar = [f(p) for p in atas + busur_atas + [ujung] + busur_bawah + bawah[::-1]]
    ImageDraw.Draw(kanvas).line(luar + [luar[0]], fill=hx("5E400A") + (255,), width=max(2, int(1.6 * s)), joint="curve")
    # garis kilau tipis di sisi atas
    kil = [f(p) for p in atas[4:-2]]
    kil = [(p[0], p[1] + 2.2 * s) for p in kil]
    ImageDraw.Draw(kanvas).line(kil, fill=(255, 250, 225, 200), width=max(1, int(1.1 * s)), joint="curve")


def bintang_faset(kanvas, cx, cy, R, s, rasio=0.42):
    v = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = R if i % 2 == 0 else R * rasio
        v.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pusat = (cx, cy)
    L = (-0.6, -0.8)
    for i in range(0, 10, 2):
        f1 = [pusat, v[i - 1], v[i]]; f2 = [pusat, v[i], v[(i + 1) % 10]]
        def dot(tri):
            mx, my = (tri[1][0] + tri[2][0]) / 2 - cx, (tri[1][1] + tri[2][1]) / 2 - cy
            n = math.hypot(mx, my); return (mx * L[0] + my * L[1]) / n
        t1 = dot(f1) >= dot(f2)
        isi_poligon(kanvas, f1, TERANG if t1 else GELAP)
        isi_poligon(kanvas, f2, GELAP if t1 else TERANG)
    ImageDraw.Draw(kanvas).line(v + [v[0]], fill=hx("5E400A") + (255,), width=max(2, int(1.6 * s)), joint="curve")


def bayang(im, dx, dy, blur, alpha):
    a = im.split()[3]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sa = Image.new("L", im.size, 0); sa.paste(a, (dx, dy))
    sa = sa.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * alpha))
    sh.putalpha(sa)
    return Image.alpha_composite(sh, im)


def pendar(im, blur, alpha, warna="F6D365"):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(min(255, p * alpha)))
    g = Image.new("RGBA", im.size, hx(warna) + (0,)); g.putalpha(a)
    return Image.alpha_composite(g, im)


def bintang_bersayap(nama="sayap-bintang", w=1200, h=420):
    s = SS
    W, Hh = w * s, h * s
    k = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    cx, cy = W / 2, Hh * 0.52
    # lima bulu tiap sisi, dari bawah (pendek) ke atas (panjang) supaya yang atas menimpa
    sk = W / 1200
    GEOM = ((-35, 560, -175), (-5, 500, -108), (25, 440, -46), (55, 378, 10), (82, 316, 58))
    for sisi in (1, -1):
        for i in range(4, -1, -1):
            yr, xt, yt = GEOM[i]
            bulu(k, s, cx + 60 * sk, cy + yr * sk, cx + xt * sk, cy + yt * sk, (56 - 3 * i) * sk, sisi, cx)
    bintang_faset(k, cx, cy - 8 * sk, 135 * sk, s)
    k = k.resize((w, h), Image.LANCZOS)
    k = pendar(k, 10, 0.35)
    k = bayang(k, 3, 6, 6, 0.55)
    k = k.crop(k.getbbox())
    k.save(f"{D}/img/{nama}.png")
    return k


def bintang_tunggal(nama="bintang-faset", d=240):
    s = SS
    k = Image.new("RGBA", (d * s, d * s), (0, 0, 0, 0))
    bintang_faset(k, d * s / 2, d * s * 0.53, d * s * 0.46, s)
    k = k.resize((d, d), Image.LANCZOS)
    k = bayang(k, 2, 4, 4, 0.5)
    k.save(f"{D}/img/{nama}.png")




def bulu_lurus(kanvas, s, pin, pout, t_in, t_out, sisi, cx, t_div, potong=0.55):
    """Bulu lurus gagah: pangkal membulat, ujung dipotong miring tajam, dua sisi terang-gelap, garis pembagi miring."""
    ux, uy = pout[0] - pin[0], pout[1] - pin[1]
    L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    nx, ny = uy, -ux
    if ny > 0: nx, ny = -nx, -ny
    f = (lambda p: (cx + (p[0] - cx) * sisi, p[1]))
    ta = (pout[0] + nx * t_out / 2, pout[1] + ny * t_out / 2)                      # ujung atas (paling jauh)
    tb = (pout[0] - nx * t_out / 2 - ux * t_out * potong, pout[1] - ny * t_out / 2 - uy * t_out * potong)
    tm = ((ta[0] + tb[0]) / 2, (ta[1] + tb[1]) / 2)
    pa = (pin[0] + nx * t_in / 2, pin[1] + ny * t_in / 2)
    pb = (pin[0] - nx * t_in / 2, pin[1] - ny * t_in / 2)
    cap = []
    for k in range(1, 12):
        th = math.pi * k / 12
        cap.append((pin[0] + (nx * math.cos(th) - ux * math.sin(th)) * t_in / 2,
                    pin[1] + (ny * math.cos(th) - uy * math.sin(th)) * t_in / 2))
    cap_atas, cap_bawah = cap[:6][::-1], cap[5:]
    atas = [f(p) for p in [pin] + cap_atas + [pa, ta, tm]]
    bawah = [f(p) for p in [pin] + cap_bawah[::-1][::-1] + [pb, tb, tm]]
    bawah = [f(p) for p in [pin, *cap[5:], pb, tb, tm]]
    isi_poligon(kanvas, atas, TERANG)
    isi_poligon(kanvas, bawah, GELAP)
    luar = [f(p) for p in [pa, ta, tb, pb] + cap[::-1][:0]] + [f(p) for p in cap[::-1]]
    luar = [f(pa), f(ta), f(tb), f(pb)] + [f(p) for p in cap[::-1]]
    d = ImageDraw.Draw(kanvas)
    d.line(luar + [luar[0]], fill=hx("4E3608") + (255,), width=max(2, int(2.0 * s)), joint="curve")
    # garis pembagi miring
    c = (pin[0] + ux * L * t_div, pin[1] + uy * L * t_div)
    w = t_in + (t_out - t_in) * t_div
    g1 = (c[0] + nx * w / 2 - ux * w * 0.35, c[1] + ny * w / 2 - uy * w * 0.35)
    g2 = (c[0] - nx * w / 2 + ux * w * 0.35, c[1] - ny * w / 2 + uy * w * 0.35)
    d.line([f(g1), f(g2)], fill=hx("4E3608") + (255,), width=max(2, int(2.2 * s)))
    # kilau tipis sepanjang sisi atas
    k1 = (pa[0] + ux * 6 * s + (-nx) * 3 * s, pa[1] + uy * 6 * s + (-ny) * 3 * s)
    k2 = (ta[0] - ux * 10 * s + (-nx) * 3 * s, ta[1] - uy * 10 * s + (-ny) * 3 * s)
    d.line([f(k1), f(k2)], fill=(255, 250, 225, 210), width=max(1, int(1.2 * s)))


def bintang_bersayap_lurus(nama="sayap-bintang", w=1200, h=460):
    s = SS
    W, Hh = w * s, h * s
    k = Image.new("RGBA", (W, Hh), (0, 0, 0, 0))
    cx, cy = W / 2, Hh * 0.56
    sk = W / 1200
    # (pangkal x, pangkal y, ujung x, ujung y, tebal pangkal, tebal ujung, posisi pembagi)
    BARIS = ((78, -48, 575, -205, 40, 58, 0.36), (88, -12, 520, -142, 36, 54, 0.40), (102, 22, 462, -80, 34, 50, 0.45),
             (122, 54, 400, -20, 32, 46, 0.50), (148, 84, 336, 36, 30, 40, 0.56))
    for sisi in (1, -1):
        for i in range(4, -1, -1):
            xi, yi, xo, yo, ti, to, td = BARIS[i]
            bulu_lurus(k, s, (cx + xi * sk, cy + yi * sk), (cx + xo * sk, cy + yo * sk), ti * sk, to * sk, sisi, cx, td)
    bintang_faset(k, cx, cy - 10 * sk, 150 * sk, s)
    k = k.resize((w, h), Image.LANCZOS)
    k = pendar(k, 10, 0.35)
    k = bayang(k, 3, 6, 6, 0.55)
    k = k.crop(k.getbbox())
    k.save(f"{D}/img/{nama}.png")
    return k


if __name__ == "__main__":
    bintang_bersayap_lurus(); bintang_tunggal(); print("ornamen ok")
