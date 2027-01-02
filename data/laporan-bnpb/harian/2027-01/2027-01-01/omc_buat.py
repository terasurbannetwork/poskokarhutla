"""Render konten slide OMC Aceh dan Sumatera Barat 1 Jan 2027 (penerbangan 31 Des), pola laporan 251226."""
import json, math, os, subprocess

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
GEO = os.path.join(AKAR, 'public', 'geo', 'kabupaten')
KE = os.path.join(S, 'kerja-010127')

NAVY, ORG, TEKS, ABU, INK, T_NAVY, T_ORG, BRD = (
    '#051C2C', '#D9600B', '#2E3440', '#6B7280', '#1A1A1A', '#E6EAF0', '#FBE7D6', '#BFC5CC',
)
BIRU, T_BIRU = '#1E5B88', '#DCEBF8'

IK = {
    'turun': '<path d="M12 4v16"/><path d="m5 13 7 7 7-7"/>',
    'pesawat': '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    'jam': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    'bahan': '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="M3.3 7 12 12l8.7-5"/><path d="M12 22V12"/>',
    'pin': '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    'kalender': '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    'hujan': '<path d="M20 16.2A4.5 4.5 0 0 0 17.5 8h-1.8A7 7 0 1 0 4 14.9"/><path d="M8 19v1M8 14v1M16 19v1M16 14v1M12 21v1M12 16v1"/>',
    'penakar': '<path d="M6 3h12l-3 6v10a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2V9z"/><path d="M9 14h6"/>',
    'satelit': '<path d="M13 7 9 3 5 7l4 4"/><path d="m17 11 4 4-4 4-4-4"/><path d="m8 12 4 4 6-6-4-4Z"/><path d="m16 8 3-3"/><path d="M9 21a6 6 0 0 0-6-6"/>',
    'info': '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
}


def ik(n, c, s=18, w=2):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{IK[n]}</svg>'


def bulat(n, bg, c, d=36, s=None):
    return f'<div style="width:{d}px;height:{d}px;border-radius:50%;background:{bg};display:flex;align-items:center;justify-content:center;flex:none">{ik(n, c, s or int(d * .55))}</div>'


def kartu_armada(a, pad='15px 24px 15px 20px'):
    st = [('pesawat', a['sorti'], 'sorti'), ('jam', a['jam'], 'jam terbang'), ('bahan', a['kg'], a.get('satuan', 'kg bahan semai'))]
    sel = ''.join(
        f'<div style="width:{[94, 218, 150][i]}px;flex:none;box-sizing:border-box;display:flex;align-items:center;gap:8px;{"border-left:1px solid #E5E7EB;padding-left:12px" if i else ""}">'
        f'{bulat(n, T_ORG, ORG, 36, 20)}'
        f'<div><div style="font-size:{22 if i != 1 else 19}px;font-weight:700;color:{ORG};line-height:1.05;white-space:nowrap">{v}</div>'
        f'<div style="font-size:12.5px;color:{ABU}">{l}</div></div></div>'
        for i, (n, v, l) in enumerate(st)
    )
    return (
        f'<div class="panel" style="padding:{pad};display:flex;align-items:center;gap:12px">'
        f'{bulat("pesawat", NAVY, "#fff", 40, 23)}'
        f'<div style="flex:1;min-width:0;margin-right:4px">'
        f'<div style="font-size:17px;font-weight:700;color:{NAVY};white-space:nowrap">{a["pes"]} <span style="color:{ABU};font-weight:500">{a["reg"]}</span></div>'
        f'<div style="font-size:13px;color:{TEKS};margin-top:1px;white-space:nowrap">{a["op"]}</div>'
        f'<div style="display:flex;gap:6px;margin-top:8px">'
        f'<span style="display:flex;align-items:center;gap:6px;background:{T_NAVY};border-radius:14px;padding:4px 8px;font-size:10.5px;font-weight:700;color:{NAVY};white-space:nowrap">{ik("pin", NAVY, 14)}{a["base"]}</span>'
        f'<span style="display:flex;align-items:center;gap:6px;background:{T_NAVY};border-radius:14px;padding:4px 8px;font-size:10.5px;font-weight:700;color:{NAVY};white-space:nowrap">{ik("kalender", NAVY, 14)}{a["per"]}</span>'
        f'</div></div>'
        f'<div style="display:flex;flex:none;margin-left:12px">{sel}</div></div>'
    )


def pil_hujan(mm):
    if mm >= 5.0:
        return f'<span style="display:inline-flex;align-items:center;justify-content:center;gap:4px;background:{ORG};color:#fff;border-radius:12px;padding:4px 0;width:66px;font-size:10.5px;font-weight:700">{ik("hujan", "#fff", 11, 2)}Sedang</span>'
    if mm >= 1.0:
        return f'<span style="display:inline-flex;align-items:center;justify-content:center;gap:4px;background:{T_BIRU};color:{BIRU};border-radius:12px;padding:4px 0;width:66px;font-size:10.5px;font-weight:700">{ik("hujan", BIRU, 11, 2)}Ringan</span>'
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;background:#EEF1F5;color:{TEKS};border-radius:12px;padding:4px 0;width:66px;font-size:9.2px;font-weight:600;white-space:nowrap">Sangat ringan</span>'


def peta_geo(W, H, bbox, provs, posko, titik, label_teks, jalur_semai=()):
    lon0, lon1, lat0, lat1 = bbox
    k = math.cos(math.radians((lat0 + lat1) / 2))
    sx = W / ((lon1 - lon0) * k)
    sy = H / (lat1 - lat0)
    s = min(sx, sy)
    ox = (W - (lon1 - lon0) * k * s) / 2
    oy = (H - (lat1 - lat0) * s) / 2
    P = lambda lo, la: (ox + (lo - lon0) * k * s, oy + (lat1 - la) * s)

    def jalur(g):
        polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        return ''.join('M' + 'L'.join(f'{P(*c)[0]:.1f},{P(*c)[1]:.1f}' for c in ring) + 'Z' for poly in polys for ring in poly[:1])

    o = f'<rect width="{W}" height="{H}" fill="#EEF4FA"/>'
    for f, fill, st, sw in provs:
        for ft in json.load(open(os.path.join(GEO, f), encoding='utf-8'))['features']:
            o += f'<path d="{jalur(ft["geometry"])}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'

    for w_, pts in jalur_semai:
        o += f'<polyline points="{" ".join(f"{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for p in pts)}" fill="none" stroke="{w_}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'

    for lo, la, no, *w_ in titik:
        x, y = P(lo, la); ORG = w_[0] if w_ else globals()['ORG']   # warna nomor = warna jalurnya
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{ORG}" fill-opacity=".13" stroke="{ORG}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{ORG}"/><text x="{x:.1f}" y="{y + 4:.1f}" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">{no}</text>'

    for lo, la in posko:
        x, y = P(lo, la)
        o += f'<rect x="{x - 10:.1f}" y="{y - 10:.1f}" width="20" height="20" rx="4" fill="{NAVY}" transform="rotate(45 {x:.1f} {y:.1f})"/>'
        o += f'<g transform="translate({x - 6.5:.1f},{y - 6.5:.1f}) scale(.54)" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{IK["pesawat"]}</g>'

    for lo, la, txt, sz, col, italic, ls in label_teks:
        x, y = P(lo, la)
        sty = 'font-style="italic"' if italic else f'font-weight="700" letter-spacing="{ls}"'
        o += f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" {sty} fill="{col}" text-anchor="middle">{txt}</text>'

    return f'<svg width="{W}" height="{H}" style="display:block;border-radius:8px;flex:none">{o}</svg>'


def render_html(html, nama_html, nama_png):
    os.makedirs(KE, exist_ok=True)
    html_p = os.path.join(KE, nama_html)
    png_p = os.path.join(KE, nama_png)
    open(html_p, 'w', encoding='utf-8').write(html)
    subprocess.run(['node', os.path.join(S, 'omc_shot.mjs'), html_p, png_p], check=True)
    return png_p


def bungkus(kiri, kanan):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
body{{margin:0;width:1456px;height:640px;font-family:Roboto,Arial,sans-serif;color:{TEKS};background:#fff;overflow:hidden}}
.panel{{background:#fff;border:1px solid {BRD};border-radius:12px}}
.kp{{font-size:12px;font-weight:700;letter-spacing:1.4px;color:{NAVY}}}
</style></head><body>
<div style="display:flex;gap:14px;width:1456px;height:640px">{kiri}{kanan}</div>
</body></html>'''


def tabel_penerbangan(sorti, total_sorti, total_bahan, judul='PENERBANGAN 23 DESEMBER 2026, CESSNA CARAVAN PK-SNM DAN PK-SNG', jumlah='Jumlah 23 Desember', pad='10px 6px'):
    kol = ['SORTI', 'ENGINE ON/OFF (WIB)', 'WILAYAH SEMAI', 'KETINGGIAN (KAKI)', 'BAHAN SEMAI']
    lb = ['11%', '19%', '38%', '17%', '15%']
    th = ''.join(f'<th style="width:{w};font-size:11.5px;letter-spacing:.8px;padding:8px 6px;font-weight:700;text-align:center">{k}</th>' for i, (k, w) in enumerate(zip(kol, lb)))
    no_b = lambda n: f'<span style="display:inline-flex;width:19px;height:19px;border-radius:50%;background:{n[1] if isinstance(n, tuple) else ORG};color:#fff;font-size:11px;font-weight:700;align-items:center;justify-content:center;margin-right:7px;flex:none">{n[0] if isinstance(n, tuple) else n}</span>'
    tr = ''
    for k_, (so, jam, no, wil, tg, kg) in enumerate(sorti):
        bt = 'border-top:1px solid #E5E7EB;' if k_ else ''
        tr += (
            f'<tr><td style="{bt}padding:{pad};text-align:center;font-size:12.5px;font-weight:700;color:{NAVY}">{so}</td>'
            f'<td style="{bt}padding:{pad};text-align:center;font-size:12.5px;color:{TEKS}">{jam}</td>'
            f'<td style="{bt}padding:{pad};font-size:12.5px;color:{INK}"><div style="display:flex;align-items:center">{no_b(no)}<span>{wil}</span></div></td>'
            f'<td style="{bt}padding:{pad};text-align:center;font-size:12.5px;color:{TEKS}">{tg}</td>'
            f'<td style="{bt}padding:{pad};text-align:center;font-size:12.5px;font-weight:700;color:{INK};white-space:nowrap">{kg}</td></tr>'
        )
    return f"""<div class="panel" style="flex:1;padding:10px 20px 10px;display:flex;flex-direction:column;justify-content:space-between;min-height:0">
      <div style="flex:1;display:flex;flex-direction:column;min-height:0;margin-bottom:8px">
        <div class="kp" style="margin-bottom:6px">{judul}</div>
        <table style="width:100%;height:100%;border-collapse:collapse">
          <thead><tr style="background:{NAVY};color:#fff;height:32px">{th}</tr></thead>
          <tbody>{tr}</tbody>
        </table>
      </div>
      <div style="background:{T_ORG};border-radius:10px;padding:7px 16px;display:flex;align-items:center">
        <div style="width:11%;text-align:center;font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">{total_sorti}</div>
        <div style="flex:1;padding-left:16px;font-size:13.5px;font-weight:700;color:{ORG}">{jumlah}</div>
        <div style="flex:none;text-align:right;font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">{total_bahan}</div>
      </div>
    </div>"""


def bar(nm, ket, a, b, maks, h):
    """Satu baris batang bertumpuk bahan semai: a (biru) + b (oranye); b = 0 tidak digambar."""
    f = lambda v: f'{v:,.0f}'.replace(',', '.')
    sel = lambda v, c, r: f'<div style="width:{v / maks * 100}%;background:{c};color:#fff;border-radius:{r};font-size:{11 if v / maks < .12 else 13}px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap">{f(v)} kg</div>'
    return (f'<div style="display:flex;align-items:center;gap:12px">'
            f'<div style="width:150px;line-height:1.2"><div style="font-size:15px;font-weight:700;color:{NAVY}">{nm}</div><div style="font-size:11px;color:{ABU}">{ket}</div></div>'
            f'<div style="flex:1;display:flex;height:{h}px;gap:3px">{sel(a, BIRU, "6px 0 0 6px" if b else "6px")}{sel(b, ORG, "0 6px 6px 0") if b else ""}</div>'
            f'<div style="width:112px;text-align:right;font-size:13px;color:{TEKS};white-space:nowrap"><b>{f(a + b)} kg</b> total</div></div>')


def leg(c, l):
    return f'<span style="display:inline-flex;align-items:center;gap:5px"><span style="width:12px;height:12px;border-radius:3px;background:{c};display:inline-block"></span>{l}</span>'


def pil(bg, c, ikon, isi):
    return (f'<div style="flex:1;background:{bg};border-radius:8px;padding:5px 10px;display:flex;align-items:center;gap:8px">'
            f'{bulat(ikon, "#fff", c, 24, 13)}<div style="font-size:11.5px;color:{INK};line-height:1.25">{isi}</div></div>')


def tabel_per_pesawat(grup, total, judul, jumlah):
    """Tabel sorti dikelompokkan per pesawat (9 sorti tidak muat bila registrasi ditulis di tiap baris)."""
    kol = [('PESAWAT', 10), ('SORTI', 8), ('ENGINE ON/OFF (WIB)', 19), ('WILAYAH SEMAI', 34), ('KETINGGIAN (KAKI)', 16), ('BAHAN SEMAI', 13)]
    th = ''.join(f'<th style="width:{w}%;font-size:11px;letter-spacing:.7px;padding:0 6px;font-weight:700;text-align:center">{k}</th>' for k, w in kol)
    tr = ''
    for g_, (reg, baris) in enumerate(grup):
        for i, (jam, no, wil, tg, kg) in enumerate(baris):
            bt = f'border-top:1px solid {"#9AA5B1" if g_ and not i else "#E5E7EB"};' if g_ or i else ''
            td = lambda isi, x='': f'<td style="{bt}padding:0 6px;text-align:center;font-size:12px;color:{TEKS};{x}">{isi}</td>'
            tr += '<tr>' + (f'<td rowspan="{len(baris)}" style="{bt}text-align:center;font-size:12.5px;font-weight:700;color:{NAVY}">{reg}</td>' if not i else '')
            tr += td(i + 1, f'font-weight:700;color:{NAVY}') + td(jam)
            tr += td(f'<div style="display:flex;align-items:center"><span style="display:inline-flex;width:15px;height:15px;border-radius:50%;background:{ORG};color:#fff;font-size:10px;font-weight:700;align-items:center;justify-content:center;margin-right:7px;flex:none">{no}</span>{wil}</div>', f'color:{INK}')
            tr += td(tg) + td(kg, f'font-weight:700;color:{INK};white-space:nowrap') + '</tr>'
    return f"""<div class="panel" style="flex:1;padding:9px 20px 9px;display:flex;flex-direction:column;min-height:0">
      <div class="kp" style="margin-bottom:5px">{judul}</div>
      <table style="width:100%;flex:1;border-collapse:collapse"><thead><tr style="background:{NAVY};color:#fff;height:25px">{th}</tr></thead><tbody>{tr}</tbody></table>
      <div style="background:{T_ORG};border-radius:8px;padding:5px 16px;margin-top:5px;display:flex;align-items:center;font-size:13px;font-weight:700;color:{ORG}">
        <div style="flex:1">{jumlah}</div><div>{total}</div></div>
    </div>"""


def legenda_peta(posko, nomor):
    return f"""<div style="display:flex;align-items:center;justify-content:center;gap:14px;font-size:11.5px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:6px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>{posko}</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>{nomor}</span>
      </div>"""


def bahan_padat(judul, legenda, baris, maks, h=24):
    """Bahan semai ringkas: satu panel, satu baris per bahan. baris = [(nama, ket, [(nilai, latar, warna huruf)], teks kanan)]."""
    f = lambda v: f'{v:,.0f}'.replace(',', '.')
    br = ''
    for nm, ket, seg, kanan in baris:
        sg = ''.join(f'<div style="width:{v / maks * 100}%;background:{c};color:{w};font-size:{10.5 if v / maks < .08 else 12.5}px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap;border-radius:{"6px 0 0 6px" if not n_ else "0 6px 6px 0" if n_ == len(seg) - 1 else "0"}">{f(v)}</div>' for n_, (v, c, w) in enumerate(seg))
        br += (f'<div style="display:flex;align-items:center;gap:12px"><div style="width:170px;white-space:nowrap"><b style="font-size:14px;color:{NAVY}">{nm}</b> <span style="font-size:11px;color:{ABU}">{ket}</span></div>'
               f'<div style="flex:1;display:flex;height:{h}px;gap:2px;border-radius:6px;overflow:hidden">{sg}</div><div style="width:130px;text-align:right;font-size:12.5px;color:{TEKS};white-space:nowrap">{kanan}</div></div>')
    return (f'<div class="panel" style="padding:8px 20px 10px;display:flex;flex-direction:column;gap:6px"><div style="display:flex;align-items:center;justify-content:space-between"><div class="kp">{judul}</div>'
            f'<div style="display:flex;gap:14px;font-size:11.5px;color:{TEKS}">{"".join(leg(c, l) for c, l in legenda)}</div></div>{br}</div>')


def evaluasi_baku(persen, ket, baris, hujan=None):
    """Pita evaluasi pola laporan 18-21 Des: ikon, baris pil dan kalimat, kartu persen oranye di kanan. Tinggi tetap 100 px, sama di semua slide OMC.
    Baris pertama (pil oranye) = asal angka persen: alat lapangan atau satelit (pemilik 1 Jan: "biar orang ga bingung").
    hujan = (prediksi, aktual) dalam mm, wajib bila evaluasinya dari satelit."""
    br = ''
    for k, (n, pil_, isi) in enumerate(baris):
        bg, c = (T_NAVY, NAVY) if k else (T_ORG, ORG)
        br += (f'<div style="display:flex;align-items:center;font-size:12.5px;color:{TEKS};line-height:1.25;white-space:nowrap"><span style="display:inline-flex;align-items:center;gap:5px;background:{bg};border-radius:12px;padding:2px 9px;'
               f'font-size:11px;font-weight:700;color:{c};margin-right:8px;width:142px;flex:none">{ik(n, c, 12)}{pil_}</span>{isi}</div>')
    mm = ''.join(f'<div style="border-left:2px solid #D5DAE1;padding-left:10px;flex:none"><div style="font-size:12px;color:{ABU};line-height:1.2">{l}</div>'
                 f'<div style="font-size:21px;font-weight:700;color:{NAVY};line-height:1.2;white-space:nowrap">{v} <span style="font-size:12px">mm</span></div></div>' for l, v in zip(('Prediksi', 'Aktual'), hujan or ()))
    return (f'<div class="panel" style="height:100px;flex:none;padding:0 10px 0 20px;display:flex;align-items:center;gap:14px">{bulat("hujan", T_ORG, ORG, 46, 26)}'
            f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px"><div class="kp">CUACA DAN EVALUASI OMC</div>{br}</div>{mm}'
            f'<div style="flex:none;width:196px;height:80px;background:{ORG};border-radius:10px;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="display:flex;align-items:center;gap:5px;font-size:27px;font-weight:700;line-height:1">{ik("turun", "#fff", 23, 2.8)}{persen}</div>'
            f'<div style="font-size:11.5px;font-weight:500;margin-top:4px;line-height:1.25;text-align:center">{ket}</div></div></div>')


def matriks_hujan(judul, sub, jendela, baris_kab, pad):
    """Hujan model per kab/kota di tiap waktu semai (pemilik 1 Jan: tabel ini tetap ada di bawah peta). jendela = [(nama, jam, h0, h1, sorot)]; h = jam akhir."""
    hujan = json.load(open(os.path.join(KE, 'omc_hujan31.json'), encoding='utf-8'))['kab']
    pil_ = lambda mm: pil_hujan(mm).replace('padding:4px 0', 'padding:2px 0').replace('font-size:9.2px', 'font-size:10px').replace('width:66px', 'width:72px')
    head = ''.join(f'<th style="width:78px;padding:3px 0 4px;text-align:center;{"background:#FFF3E8;" if so else ""}"><div style="font-size:10.5px;font-weight:700;color:{ORG if so else NAVY};line-height:1.15">{nm}</div>'
                   f'<div style="font-size:10px;font-weight:500;color:{ORG if so else ABU}">{jam}</div></th>' for nm, jam, _, _, so in jendela)
    tr = ''
    for i, (kab, ket) in enumerate(baris_kab):
        bt = 'border-top:1px solid #EEF1F4;' if i else ''
        sel = ''.join(f'<td style="{bt}text-align:center;padding:{pad}px 0;{"background:#FFF3E8;" if so else ""}">{pil_(max(hujan[kab][a:b + 1]))}</td>' for _, _, a, b, so in jendela)
        nm = kab.replace('Kepulauan ', '').replace('Kota Subulussalam', 'Subulussalam')
        tr += f'<tr><td style="{bt}white-space:nowrap;line-height:1.1"><b style="font-size:11.5px;color:{NAVY}">{nm}</b>{f"<span style=\'font-size:10px;color:{ABU}\'> #{ket}</span>" if ket else ""}</td>{sel}</tr>'
    lg = lambda bg, c, t, k: f'<span><span style="background:{bg};color:{c};border-radius:8px;padding:1px 7px;font-weight:700">{t}</span> {k}</span>'
    return (f'<div style="border-top:1px solid #E5E7EB;padding-top:7px;flex:1;display:flex;flex-direction:column;justify-content:space-between;min-height:0"><div><div class="kp">{judul}</div>'
            f'<div style="font-size:11px;color:{TEKS};margin:2px 0 3px">{sub}</div></div>'
            f'<table style="width:100%;border-collapse:collapse"><thead><tr><th></th>{head}</tr></thead><tbody>{tr}</tbody></table>'
            f'<div style="display:flex;justify-content:center;gap:12px;font-size:10px;color:{TEKS}">{lg("#EEF1F5", TEKS, "Sangat ringan", "&lt; 1 mm/jam")}{lg(T_BIRU, BIRU, "Ringan", "1–5 mm/jam")}{lg(ORG, "#fff", "Sedang", "5–10 mm/jam")}</div>'
            f'<div style="background:#F3F5F8;border-radius:8px;padding:5px 10px;font-size:10.5px;color:{TEKS};display:flex;align-items:center;gap:6px">{ik("info", NAVY, 13)}<span><b>Hujan</b> perkiraan model ECMWF IFS (Open-Meteo), nilai tertinggi per jam dalam tiap waktu</span></div></div>')


def bangun_aceh():
    """OMC Aceh 31 Des, dua posko. Data: WA dan infografis Laporan OMC Aceh 31 Des. Jam terbang harian = jumlah engine on/off
    (PK-SNM 9.44, PK-SNG 12.00). WA tidak memuat persen pengurangan hujan, jadi kotak oranye berisi pengamatan radar."""
    SNK = dict(op='PT Smart Cakrawala Aviation', pes='Cessna Caravan 208B', reg='PK-SNK, PK-SNM', per='18 November–31 Desember', jam='276 jam 7 menit', sorti='117',
               kg='112.400', satuan='kg bahan semai', base='Bandara Sultan Iskandar Muda')
    SNG = dict(op='PT Smart Cakrawala Aviation', pes='Cessna Caravan 208B', reg='PK-SNG', per='17–31 Desember', jam='129 jam 24 menit', sorti='56',
               kg='56.000', satuan='kg bahan semai', base='Bandara Kualanamu')
    N, C = '1.000 kg NaCl', '1.000 kg CaO'
    grup = [
        ('PK-SNM', [('06.47–09.14', 1, 'Perairan utara Aceh', '10.000', N), ('12.01–14.31', 1, 'Perairan utara Aceh', '9.000', N),
                    ('18.13–20.52', 2, 'Aceh Barat dan Nagan Raya', '8.500', C), ('22.49–00.57', 3, 'Pidie Jaya, Bireuen, dan Aceh Tengah', '9.500', C)]),
        ('PK-SNG', [('02.35–04.48', 4, 'Perairan timur Aceh', '10.000', N), ('08.28–10.59', 4, 'Perairan timur Aceh', '10.000', N),
                    ('11.56–14.38', 5, 'Aceh Selatan', '9.500', C), ('15.04–17.05', 6, 'Aceh Tenggara dan Subulussalam', '8.000', C),
                    ('19.54–22.27', 7, 'Aceh Tenggara dan Gayo Lues', '12.000', C)]),
    ]
    bahan = bahan_padat('BAHAN SEMAI TERPAKAI SAMPAI 31 DESEMBER (KG)', [(BIRU, 'Posko Sultan Iskandar Muda'), (ORG, 'Posko Kualanamu')], [
        ('NaCl', 'garam', [(50200, BIRU, '#fff'), (17000, ORG, '#fff')], '<b>67.200 kg</b> terpakai'),
        ('CaO', 'kapur tohor', [(62200, BIRU, '#fff'), (39000, ORG, '#fff')], '<b>101.200 kg</b> terpakai')], 101200, 19)
    # persen: WA dan infografis 31 Des tidak memuatnya; angka terakhir dari tim OMC Aceh = WA 25 Des (17,17% sampai 24 Des), ditulis dengan tanggalnya
    evaluasi = evaluasi_baku('17,17%', 'pengurangan curah hujan<br>sampai 24 Desember', [
        ('penakar', 'Alat lapangan', 'Penakar hujan ARG dan AWS mengukur langsung di titik alat.'),
        ('kalender', 'Radar 31 Desember', 'Hujan ringan hingga sedang di sebagian wilayah Aceh.'),
        ('info', 'Kondisi lapangan', 'Banjir belum sepenuhnya surut. PK-SNM menggantikan PK-SNK.')])
    kiri = f"""<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:7px">
      <div class="kp" style="padding-left:2px">PENYEMAIAN, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(SNK, '5px 24px 5px 20px')}
      {kartu_armada(SNG, '5px 24px 5px 20px')}
      {bahan}
      {evaluasi}
      {tabel_per_pesawat(grup, '21 jam 44 menit, 4.000 kg NaCl dan 5.000 kg CaO', 'PENERBANGAN 31 DESEMBER 2026, CESSNA CARAVAN PK-SNM DAN PK-SNG', '9 sorti pada 31 Desember')}
    </div>"""
    peta_svg = peta_geo(
        486, 232,
        (94.6, 99.6, 2.1, 6.2),
        [('12.json', '#F3F4F6', '#DADDE2', 0.6), ('11.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(95.42, 5.52), (98.88, 3.64)],
        [(96.3, 5.85, 1), (96.35, 4.3, 2), (96.55, 4.95, 3), (98.5, 4.95, 4), (97.2, 3.2, 5), (97.95, 2.85, 6), (97.6, 3.72, 7)],
        [
            (97.35, 4.45, 'ACEH', 13, '#9AA3AE', False, 3),
            (99.35, 2.75, 'SUMATERA UTARA', 10, '#B0B7C0', False, 1),
            (94.6, 3.4, 'Samudra Hindia', 11, '#8FA9C4', True, 0),
            (99.5, 5.5, 'Selat Malaka', 11, '#8FA9C4', True, 0),
        ],
    )
    jendela = [('Sorti 3 SNG', '11.00–15.00', 12, 15, True), ('Sorti 4 SNG', '15.00–18.00', 16, 18, True), ('Sorti 3 SNM', '18.00–21.00', 19, 21, True),
               ('Sorti 5 SNG', '19.00–23.00', 20, 23, True), ('Sorti 4 SNM', '22.00–01.00', 23, 25, True)]   # lima sorti di atas daratan; empat sorti lain di perairan
    baris_kab = [('Aceh Barat', '2'), ('Nagan Raya', '2'), ('Pidie Jaya', '3'), ('Bireuen', '3'), ('Aceh Tengah', '3'), ('Aceh Selatan', '5'), ('Aceh Tenggara', '6, 7'), ('Kota Subulussalam', '6'), ('Gayo Lues', '7')]
    kanan = f"""<div class="panel" style="flex:1;padding:11px 18px 11px;display:flex;flex-direction:column;gap:7px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI 31 DESEMBER</div>
      {peta_svg}
      {legenda_peta('posko OMC', 'nomor wilayah semai di tabel, letak perkiraan')}
      {matriks_hujan('HUJAN DI DAERAH SASARAN OMC, 31 DESEMBER', 'Pesawat menabur CaO di zona awan hujan untuk menekan curah hujan di daratan terdampak.', jendela, baris_kab, 1)}
    </div>"""
    return render_html(bungkus(kiri, kanan), 'omc_aceh.html', 'omc_aceh_isi.png')


def bangun_sumbar():
    """OMC Sumatera Barat 31 Des, hari terakhir. Data: WA dan infografis Laporan OMC 31 Des (WA salah tulis "28 Des" di dua judul; angkanya sama dengan
    infografis 31 Des). Persen GSMaP = selisih hujan aktual terhadap prediksi, ditulis apa adanya sebagai perbandingan, bukan sebab-akibat."""
    ALA = dict(op='PT Alkonost Aviasi Indonesia', pes='Cessna Grand Caravan 208B', reg='PK-ALA', per='Sampai 31 Desember', jam='37 jam 8 menit', sorti='19',
               kg='19.000', satuan='kg bahan semai', base='Bandara Minangkabau')
    bahan = bahan_padat('BAHAN SEMAI TERPAKAI SAMPAI 31 DESEMBER (KG)', [(BIRU, 'Posko Minangkabau'), ('#CBD5E1', 'persediaan')], [
        ('NaCl', 'garam', [(8000, BIRU, '#fff'), (9000, '#CBD5E1', NAVY)], '<b>8.000 kg</b> terpakai'),
        ('CaO', 'kapur tohor', [(11000, BIRU, '#fff'), (4000, '#CBD5E1', NAVY)], '<b>11.000 kg</b> terpakai')], 17000, 32)
    evaluasi = evaluasi_baku('92,91%', 'hujan aktual di bawah prediksi<br>pada 30 Desember', [
        ('satelit', 'Satelit GSMaP', 'Perkiraan satelit, bukan alat lapangan.'),
        ('kalender', 'Radar 31 Desember', 'Hujan sedang hingga lebat di lima daerah.'),
        ('info', 'Kondisi lapangan', 'OMC selesai, tetapi posko tetap aktif.')], ('11,73', '0,83'))
    kiri = f"""<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:9px">
      <div class="kp" style="padding-left:2px">PENYEMAIAN, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(ALA, '22px 24px 22px 20px')}
      {bahan}
      {evaluasi}
      {tabel_per_pesawat([('PK-ALA', [('07.04–09.07', 1, 'Perairan barat Sumatera Barat', '7.000–10.000', '1.000 kg NaCl')])], '2 jam 3 menit, 1.000 kg NaCl', 'PENERBANGAN 31 DESEMBER 2026, CESSNA GRAND CARAVAN PK-ALA', '1 sorti pada 31 Desember')}
    </div>"""
    peta_svg = peta_geo(
        486, 236,
        (97.6, 102.4, -3.45, 1.0),
        [('12.json', '#F3F4F6', '#DADDE2', 0.6), ('14.json', '#F3F4F6', '#DADDE2', 0.6), ('15.json', '#F3F4F6', '#DADDE2', 0.6), ('17.json', '#F3F4F6', '#DADDE2', 0.6), ('13.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(100.28, -0.79)],
        [(99.55, -0.75, 1)],
        [
            (100.85, -0.35, 'SUMATERA BARAT', 10, '#7B8592', False, 1),
            (98.35, -2.6, 'Samudra Hindia', 11, '#8FA9C4', True, 0),
        ],
    )
    jendela = [('Sebelum', '04.00–07.00', 5, 7, False), ('Sorti 1 ALA', '07.00–10.00', 8, 10, True), ('Sesudah', '10.00–13.00', 11, 13, False), ('Sesudah', '13.00–16.00', 14, 16, False), ('Sesudah', '16.00–19.00', 17, 19, False)]
    baris_kab = [(k, '') for k in ('Agam', 'Kota Padang', 'Padang Pariaman', 'Pasaman Barat', 'Kepulauan Mentawai', 'Tanah Datar')]   # lima daerah hujan di radar + penakar tertinggi
    kanan = f"""<div class="panel" style="flex:1;padding:12px 18px 12px;display:flex;flex-direction:column;gap:8px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI 31 DESEMBER</div>
      {peta_svg}
      {legenda_peta('posko OMC', 'nomor wilayah semai di tabel, letak perkiraan')}
      {matriks_hujan('HUJAN DI DAERAH SASARAN OMC, 31 DESEMBER', 'Pesawat menabur NaCl di atas laut untuk menekan curah hujan di daratan.', jendela, baris_kab, 3)}
    </div>"""
    return render_html(bungkus(kiri, kanan), 'omc_sumbar.html', 'omc_sumbar_isi.png')


if __name__ == '__main__':
    import sys
    print('ok', {'aceh': bangun_aceh, 'sumbar': bangun_sumbar}[sys.argv[1]]())
