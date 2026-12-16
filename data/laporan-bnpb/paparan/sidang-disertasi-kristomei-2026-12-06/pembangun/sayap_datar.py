"""Bintang bersayap datar (rujukan pemilik 6 Des 2026): bulu lurus mendatar bertumpuk, ujung dipotong miring,
emas berfaset. Tiga varian: A cincin, B kurung + bintang kecil, C polos kokoh."""
from PIL import Image, ImageDraw
from ornamen import SS, D, hx, isi_poligon, bintang_faset, pendar, bayang, TERANG, GELAP

TEPI = "5E400A"


def batang(k, titik_atas, titik_bawah, s):
    """Pita dua nada: separuh atas terang, separuh bawah gelap, tepi gelap."""
    tengah = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(titik_atas, titik_bawah)]
    isi_poligon(k, titik_atas + tengah[::-1], TERANG)
    isi_poligon(k, tengah + titik_bawah[::-1], GELAP)
    ImageDraw.Draw(k).line(titik_atas + titik_bawah[::-1] + [titik_atas[0]], fill=hx(TEPI) + (255,),
                           width=max(2, int(1.5 * s)), joint="curve")


def sayap(k, cx, cy, sk, s, baris, potong=0.9, tangga=None, bahu=True):
    """baris: (y atas, tebal, x pangkal, x ujung) relatif pusat dalam satuan lebar 1200.
    tangga: (x tekuk, naik) membuat pangkal bulu naik serong seperti jalur (rujukan B)."""
    for sisi in (1, -1):
        X = lambda x: cx + sisi * x * sk
        Y = lambda y: cy + y * sk
        if bahu:
            y0, y1 = baris[0][0], baris[-1][0] + baris[-1][1]
            batang(k, [(X(95), Y(y0)), (X(250), Y(y0))], [(X(95), Y(y1)), (X(165), Y(y1))], s)
        for (yt, t, xi, xo) in baris[::-1]:
            c = t * potong
            if tangga:
                xk, naik = tangga
                atas = [(X(xi), Y(yt - naik)), (X(xk), Y(yt)), (X(xo), Y(yt))]
                bawah = [(X(xi), Y(yt + t - naik)), (X(xk - t * 0.4), Y(yt + t)), (X(xo - c), Y(yt + t))]
            else:
                atas = [(X(xi), Y(yt)), (X(xo), Y(yt))]
                bawah = [(X(xi), Y(yt + t)), (X(xo - c), Y(yt + t))]
            batang(k, atas, bawah, s)


def cincin(k, cx, cy, R, tebal, s):
    m = Image.new("L", k.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    d.ellipse([cx - R + tebal, cy - R + tebal, cx + R - tebal, cy + R - tebal], fill=0)
    from ornamen import gradien_v
    g = gradien_v(k.size[0], k.size[1], [(0, "FFF2C2"), (0.5, "D6A944"), (1, "7A560F")], int(cy - R), int(cy + R)).convert("RGBA")
    g.putalpha(m)
    k.alpha_composite(g)
    dr = ImageDraw.Draw(k)
    for r in (R, R - tebal):
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hx(TEPI) + (255,), width=max(2, int(1.5 * s)))


def selesai(k, w, h, nama):
    k = k.resize((w, h), Image.LANCZOS)
    k = pendar(k, 9, 0.3)
    k = bayang(k, 3, 6, 6, 0.55)
    k = k.crop(k.getbbox())
    k.save(f"{D}/img/{nama}.png")
    return k


BARIS = ((-82, 40, 128, 570), (-34, 40, 146, 520), (14, 38, 146, 466), (60, 36, 132, 410))


def varian_a(nama="sayap-a", w=1200, h=420):
    s = SS; Wk, Hk = w * s, h * s
    k = Image.new("RGBA", (Wk, Hk), (0, 0, 0, 0)); cx, cy = Wk / 2, Hk * 0.5; sk = Wk / 1200
    cincin(k, cx, cy + 6 * sk, 150 * sk, 24 * sk, s)
    sayap(k, cx, cy, sk, s, BARIS, bahu=False)
    bintang_faset(k, cx, cy - 2 * sk, 172 * sk, s, rasio=0.44)
    return selesai(k, w, h, nama)


def varian_b(nama="sayap-b", w=1200, h=460):
    s = SS; Wk, Hk = w * s, h * s
    k = Image.new("RGBA", (Wk, Hk), (0, 0, 0, 0)); cx, cy = Wk / 2, Hk * 0.56; sk = Wk / 1200
    baris = ((-46, 34, 110, 575), (-4, 34, 110, 525), (38, 32, 110, 472), (78, 30, 110, 418))
    sayap(k, cx, cy, sk, s, baris, tangga=(255, 40), bahu=False)
    # kurung di atas puncak bintang
    for sisi in (1, -1):
        X = lambda x: cx + sisi * x * sk
        Y = lambda y: cy + y * sk
        kurung = [(X(52), Y(-118)), (X(96), Y(-222)), (X(150), Y(-222)), (X(150), Y(-196)), (X(114), Y(-196)),
                  (X(84), Y(-118))]
        isi_poligon(k, kurung, TERANG)
        ImageDraw.Draw(k).line(kurung + [kurung[0]], fill=hx(TEPI) + (255,), width=max(2, int(1.5 * s)), joint="curve")
        bintang_faset(k, X(215), Y(-160), 34 * sk, s)
    bintang_faset(k, cx, cy - 8 * sk, 175 * sk, s, rasio=0.42)
    return selesai(k, w, h, nama)


def varian_c(nama="sayap-c", w=1200, h=420):
    s = SS; Wk, Hk = w * s, h * s
    k = Image.new("RGBA", (Wk, Hk), (0, 0, 0, 0)); cx, cy = Wk / 2, Hk * 0.52; sk = Wk / 1200
    baris = ((-90, 44, 0, 580), (-38, 44, 0, 525), (14, 42, 0, 468), (64, 40, 0, 410))
    for (yt, t, xi, xo) in baris[::-1]:  # bulu menerus kiri-kanan, tanpa celah dan sambungan di balik bintang
        c = t * 1.1
        batang(k, [(cx - xo * sk, cy + yt * sk), (cx + xo * sk, cy + yt * sk)],
               [(cx - (xo - c) * sk, cy + (yt + t) * sk), (cx + (xo - c) * sk, cy + (yt + t) * sk)], s)
    bintang_faset(k, cx, cy - 4 * sk, 170 * sk, s, rasio=0.45)
    return selesai(k, w, h, nama)


if __name__ == "__main__":
    ims = [varian_a(), varian_b(), varian_c()]
    lw = 1300
    lembar = Image.new("RGB", (lw * 3, 560), hx("12301F"))
    for i, im in enumerate(ims):
        lembar.paste(im, (i * lw + (lw - im.width) // 2, (560 - im.height) // 2), im)
    lembar.resize((lembar.width // 2, lembar.height // 2), Image.LANCZOS).save(f"{D}/lembar-sayap.png")
    print("sayap ok")
