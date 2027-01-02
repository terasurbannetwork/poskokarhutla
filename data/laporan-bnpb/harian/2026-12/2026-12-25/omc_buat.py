"""Render konten slide OMC Aceh dan Jawa Barat 25 Des 2026 (penerbangan 24 Des), pola laporan 241226."""
import json, math, os, subprocess

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
GEO = os.path.join(AKAR, 'public', 'geo', 'kabupaten')
KE = os.path.join(S, 'kerja-251226')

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
    'info': '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
}


def ik(n, c, s=18, w=2):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{IK[n]}</svg>'


def bulat(n, bg, c, d=36, s=None):
    return f'<div style="width:{d}px;height:{d}px;border-radius:50%;background:{bg};display:flex;align-items:center;justify-content:center;flex:none">{ik(n, c, s or int(d * .55))}</div>'


def kartu_armada(a, pad='15px 24px 15px 20px'):
    st = [('pesawat', a['sorti'], 'sorti'), ('jam', a['jam'], 'jam terbang'), ('bahan', a['kg'], a.get('satuan', 'kg bahan semai'))]
    sel = ''.join(
        f'<div style="width:{[80, 222, 150][i]}px;flex:none;box-sizing:border-box;display:flex;align-items:center;gap:8px;{"border-left:1px solid #E5E7EB;padding-left:12px" if i else ""}">'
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


def bangun_aceh():
    """OMC Aceh 24 Des, dua posko. Data: WA dan infografis Laporan OMC Aceh 24 Des. Jam 24 Des = jumlah engine on/off (2.37 + 6.29 = 9.06),
    cocok dengan selisih kumulatif dari laporan 23 Des. Matriks hujan model tidak dipakai: di tiga kab semai semuanya di bawah 1 mm/jam."""
    SNK = dict(op='PT Smart Cakrawala Aviation', pes='Cessna Caravan 208B', reg='PK-SNK, PK-SNM', per='18 November–24 Desember', jam='226 jam 51 menit', sorti='95',
               kg='90.400', satuan='kg bahan semai', base='Bandara Sultan Iskandar Muda')
    SNG = dict(op='PT Smart Cakrawala Aviation', pes='Cessna Caravan 208B', reg='PK-SNG', per='17–24 Desember', jam='66 jam 51 menit', sorti='29',
               kg='29.000', satuan='kg bahan semai', base='Bandara Kualanamu')
    so = lambda n, r: f'Sorti {n}<div style="font-size:10.5px;font-weight:500;color:{ABU}">{r}</div>'
    # nomor = wilayah semai; sorti 2 dan 3 PK-SNG menyemai wilayah yang sama
    W3 = 'Subulussalam, Aceh Singkil, dan Pakpak Bharat'
    sorti = [
        (so(1, 'PK-SNM'), '00.42–03.19', 1, 'Perairan utara Aceh', '10.000', '1.000 kg NaCl'),
        (so(1, 'PK-SNG'), '01.55–03.46', 2, 'Perairan timur Aceh', '10.500–11.000', '1.000 kg NaCl'),
        (so(2, 'PK-SNG'), '13.56–16.18', 3, W3, '9.000', '1.000 kg CaO'),
        (so(3, 'PK-SNG'), '19.16–21.32', 3, W3, '8.500–9.500', '1.000 kg CaO'),
    ]
    MAKS = 68200
    f = lambda v: f'{v:,.0f}'.replace(',', '.')

    def bar(nm, ket, sim, kno):
        return (f'<div style="display:flex;align-items:center;gap:12px">'
                f'<div style="width:150px;line-height:1.2"><div style="font-size:15px;font-weight:700;color:{NAVY}">{nm}</div><div style="font-size:11px;color:{ABU}">{ket}</div></div>'
                f'<div style="flex:1;display:flex;height:30px;gap:3px">'
                f'<div style="width:{sim / MAKS * 100}%;background:{BIRU};color:#fff;border-radius:6px 0 0 6px;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap">{f(sim)} kg</div>'
                f'<div style="width:{kno / MAKS * 100}%;background:{ORG};color:#fff;border-radius:0 6px 6px 0;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap">{f(kno)} kg</div></div>'
                f'<div style="width:104px;text-align:right;font-size:13px;color:{TEKS}"><b>{f(sim + kno)} kg</b> total</div></div>')
    leg = lambda c, l: f'<span style="display:inline-flex;align-items:center;gap:5px"><span style="width:12px;height:12px;border-radius:3px;background:{c};display:inline-block"></span>{l}</span>'
    bahan = f"""<div class="panel" style="padding:9px 20px 11px;display:flex;flex-direction:column;gap:8px">
      <div style="display:flex;align-items:center;justify-content:space-between"><div class="kp">BAHAN SEMAI TERPAKAI SAMPAI 24 DESEMBER</div>
      <div style="display:flex;gap:14px;font-size:11.5px;color:{TEKS}">{leg(BIRU, 'Posko Sultan Iskandar Muda')}{leg(ORG, 'Posko Kualanamu')}</div></div>
      {bar('NaCl', 'garam (natrium klorida)', 42200, 9000)}{bar('CaO', 'kapur tohor (kalsium oksida)', 48200, 20000)}
    </div>"""
    kiri = f"""<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:9px">
      <div class="kp" style="padding-left:2px">PENYEMAIAN, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(SNK, '8px 24px 8px 20px')}
      {kartu_armada(SNG, '8px 24px 8px 20px')}
      {bahan}
      {tabel_penerbangan(sorti, '4 sorti', '9 jam 6 menit, 2.000 kg NaCl dan 2.000 kg CaO', judul='PENERBANGAN 24 DESEMBER 2026, CESSNA CARAVAN PK-SNM DAN PK-SNG', jumlah='Jumlah 24 Desember', pad='2px 6px')}
    </div>"""
    peta_svg = peta_geo(
        486, 300,
        (94.6, 99.6, 1.95, 6.3),
        [('12.json', '#F3F4F6', '#DADDE2', 0.6), ('11.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(95.42, 5.52), (98.88, 3.64)],
        [(96.3, 5.85, 1), (98.5, 4.95, 2), (98.0, 2.6, 3)],
        [
            (96.95, 4.2, 'ACEH', 13, '#9AA3AE', False, 3),
            (99.0, 2.85, 'SUMATERA UTARA', 10, '#B0B7C0', False, 1),
            (95.5, 3.0, 'Samudra Hindia', 11, '#8FA9C4', True, 0),
            (98.5, 5.75, 'Selat Malaka', 11, '#8FA9C4', True, 0),
        ],
    )
    posko = lambda nm, ket: (f'<div style="flex:1;background:{T_NAVY};border-radius:8px;padding:7px 9px;display:flex;align-items:center;gap:7px">'
                             f'{bulat("pesawat", NAVY, "#fff", 24, 13)}<div><div style="font-size:11.5px;font-weight:700;color:{NAVY};white-space:nowrap">{nm}</div>'
                             f'<div style="font-size:10.5px;color:{TEKS};white-space:nowrap">{ket}</div></div></div>')
    pil = lambda bg, c, ikon, isi: (f'<div style="flex:1;background:{bg};border-radius:8px;padding:5px 10px;display:flex;align-items:center;gap:8px">'
                                    f'{bulat(ikon, "#fff", c, 24, 13)}<div style="font-size:11.5px;color:{INK};line-height:1.25">{isi}</div></div>')
    kanan = f"""<div class="panel" style="flex:1;padding:14px 18px 14px;display:flex;flex-direction:column;gap:9px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI 24 DESEMBER</div>
      <div style="display:flex;gap:8px">{posko('Bandara Sultan Iskandar Muda', 'Aceh bagian utara hingga tengah')}{posko('Bandara Kualanamu', 'Aceh bagian tengah hingga selatan')}</div>
      {peta_svg}
      <div style="display:flex;align-items:center;justify-content:center;gap:14px;font-size:11.5px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:6px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>nomor wilayah semai di tabel, letak perkiraan</span>
      </div>
      <div style="border-top:1px solid #E5E7EB;padding-top:9px;flex:1;display:flex;flex-direction:column;gap:7px;min-height:0">
        <div class="kp">CUACA DAN EVALUASI OMC 24 DESEMBER</div>
        <div style="display:flex;gap:9px;align-items:stretch;flex:1">
          <div style="flex:none;width:162px;background:{ORG};border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;padding:8px">
            <div style="display:flex;align-items:center;gap:5px">{ik("turun", "#fff", 20, 2.8)}<span style="font-size:25px;font-weight:700;line-height:1">17,17%</span></div>
            <div style="font-size:11px;font-weight:600;margin-top:5px;text-align:center;line-height:1.3">pengurangan curah hujan<br>sampai 24 Desember,<br>penakar ARG dan AWS</div></div>
          <div style="flex:1;display:flex;flex-direction:column;gap:6px">
            {pil(T_NAVY, NAVY, 'hujan', 'Radar cuaca: <b>berawan hingga hujan lebat</b> di sebagian Aceh')}
            {pil(T_ORG, ORG, 'bahan', 'Sampel CaO <b>reaktif, kondisi bagus</b>')}
            {pil('#EEF1F5', NAVY, 'pesawat', '<b>PK-SNK belum laik terbang</b>, diganti PK-SNM')}
          </div>
        </div>
      </div>
    </div>"""
    return render_html(bungkus(kiri, kanan), 'omc_aceh.html', 'omc_aceh_isi.png')


def bangun_jabar():
    """OMC Jawa Barat 24 Des, hari terakhir. Data: WA dan infografis Laporan OMC 24 Des. Tidak ada peta track seeding, jadi peta hanya
    menandai perkiraan letak wilayah semai. Jam terbang harian 8 jam 14 menit menurut laporan (jumlah engine on/off 7 jam 54 menit)."""
    SCJ = dict(op='PT Makson Sukses Pratama', pes='PAC P-750 XSTOL', reg='PK-SCJ', per='20–24 Desember', jam='25 jam 55 menit', sorti='13',
               kg='13.000', satuan='kg bahan semai', base='Bandara Halim Perdanakusuma')
    so = lambda n, r: f'Sorti {n}<div style="font-size:10.5px;font-weight:500;color:{ABU}">{r}</div>'
    sorti = [
        (so(1, 'PK-SCJ'), '05.53–07.45', 1, 'Perairan Selat Sunda (sisi barat Jawa Barat)', '12.000', '1.000 kg NaCl'),
        (so(2, 'PK-SCJ'), '08.55–10.55', 2, 'Perairan Selat Sunda (sisi barat Jawa Barat)', '11.000', '1.000 kg NaCl'),
        (so(3, 'PK-SCJ'), '12.06–14.01', 3, 'Sisi barat Jawa Barat', '7.500', '1.000 kg CaO'),
        (so(4, 'PK-SCJ'), '19.46–21.53', 4, 'Sisi perairan barat laut Jawa Barat', '10.000', '1.000 kg NaCl'),
    ]
    MAKS = 9000
    f = lambda v: f'{v:,.0f}'.replace(',', '.')

    def bar(nm, ket, lalu, kini):
        return (f'<div style="display:flex;align-items:center;gap:12px">'
                f'<div style="width:150px;line-height:1.2"><div style="font-size:15px;font-weight:700;color:{NAVY}">{nm}</div><div style="font-size:11px;color:{ABU}">{ket}</div></div>'
                f'<div style="flex:1;display:flex;height:38px;gap:3px">'
                f'<div style="width:{lalu / MAKS * 100}%;background:{BIRU};color:#fff;border-radius:6px 0 0 6px;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap">{f(lalu)} kg</div>'
                f'<div style="width:{kini / MAKS * 100}%;background:{ORG};color:#fff;border-radius:0 6px 6px 0;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap">{f(kini)} kg</div></div>'
                f'<div style="width:104px;text-align:right;font-size:13px;color:{TEKS}"><b>{f(lalu + kini)} kg</b> total</div></div>')
    leg = lambda c, l: f'<span style="display:inline-flex;align-items:center;gap:5px"><span style="width:12px;height:12px;border-radius:3px;background:{c};display:inline-block"></span>{l}</span>'
    bahan = f"""<div class="panel" style="padding:13px 20px 15px;display:flex;flex-direction:column;gap:12px">
      <div style="display:flex;align-items:center;justify-content:space-between"><div class="kp">BAHAN SEMAI TERPAKAI SAMPAI 24 DESEMBER</div>
      <div style="display:flex;gap:14px;font-size:11.5px;color:{TEKS}">{leg(BIRU, '20–23 Desember')}{leg(ORG, '24 Desember')}</div></div>
      {bar('NaCl', 'garam (natrium klorida)', 6000, 3000)}{bar('CaO', 'kapur tohor (kalsium oksida)', 3000, 1000)}
    </div>"""
    kiri = f"""<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:9px">
      <div class="kp" style="padding-left:2px">PENYEMAIAN, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(SCJ, '18px 24px 18px 20px')}
      {bahan}
      {tabel_penerbangan(sorti, '4 sorti', '8 jam 14 menit, 3.000 kg NaCl dan 1.000 kg CaO', judul='PENERBANGAN 24 DESEMBER 2026, PAC P-750 XSTOL PK-SCJ', jumlah='Jumlah 24 Desember', pad='6px 6px')}
    </div>"""
    peta_svg = peta_geo(
        486, 258,
        (105.0, 108.9, -8.0, -5.7),
        [('36.json', '#F3F4F6', '#DADDE2', 0.6), ('31.json', '#F3F4F6', '#DADDE2', 0.6), ('33.json', '#F3F4F6', '#DADDE2', 0.6), ('32.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(106.89, -6.27)],
        [(105.62, -6.12, 1), (105.42, -6.42, 2), (106.62, -6.88, 3), (106.25, -5.86, 4)],
        [
            (107.65, -6.95, 'JAWA BARAT', 13, '#9AA3AE', False, 3),
            (106.05, -6.5, 'BANTEN', 11, '#B0B7C0', False, 2),
            (107.6, -5.9, 'Laut Jawa', 11, '#8FA9C4', True, 0),
            (107.1, -7.8, 'Samudra Hindia', 11, '#8FA9C4', True, 0),
        ],
    )
    fase = [('07.00', 'Ringan', 'Jabodetabek dan Jawa Barat', T_BIRU, BIRU), ('10.00', 'Sedang', 'Jawa Barat bagian timur, tengah, dan selatan', ORG, '#fff'), ('16.00–01.00', 'Menurun', 'Berawan di sebagian Jawa Barat', '#EEF1F5', TEKS)]
    sel = ''.join(f'<div style="flex:1;display:flex;flex-direction:column"><div style="font-size:11.5px;font-weight:700;color:{NAVY};margin-bottom:4px;text-align:center">{j}</div>'
                  f'<div style="flex:1;background:{bg};color:{c};border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:7px 8px;text-align:center">'
                  f'<div style="display:flex;align-items:center;gap:5px;font-size:14px;font-weight:700">{ik("hujan", c, 16, 2)}{l}</div><div style="font-size:11px;line-height:1.25">{k}</div></div></div>' for j, l, k, bg, c in fase)
    kanan = f"""<div class="panel" style="flex:1;padding:12px 18px 14px;display:flex;flex-direction:column;gap:8px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI 24 DESEMBER</div>
      {peta_svg}
      <div style="display:flex;align-items:center;justify-content:center;gap:12px;font-size:11px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:5px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC Halim</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>nomor sorti di perkiraan letak wilayah semai</span>
      </div>
      <div style="border-top:1px solid #E5E7EB;padding-top:9px;display:flex;flex-direction:column;flex:1;gap:9px">
        <div class="kp">CUACA DAN EVALUASI OMC 24 DESEMBER</div>
        <div style="display:flex;align-items:stretch;gap:8px">
          <div style="flex:none;width:150px;background:{ORG};border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;padding:9px 8px">
            <div style="display:flex;align-items:center;gap:5px">{ik("turun", "#fff", 20, 2.8)}<span style="font-size:25px;font-weight:700;line-height:1">19,65%</span></div>
            <div style="font-size:11px;font-weight:600;margin-top:4px;text-align:center;line-height:1.3">pengurangan curah hujan<br>20–24 Desember</div></div>
          <div style="flex:1;display:flex;flex-direction:column;gap:6px">
            <div style="flex:1;background:{T_ORG};border-radius:8px;padding:5px 10px;display:flex;align-items:center;gap:8px">{bulat("pin", "#fff", ORG, 24, 13)}
              <div style="font-size:11.5px;color:{INK};line-height:1.25">Potensi awan hujan <b>tinggi (&gt;70%)</b> di sebagian besar Jawa Barat</div></div>
            <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:5px 10px;display:flex;align-items:center;gap:8px">{bulat("pin", "#fff", NAVY, 24, 13)}
              <div style="font-size:11.5px;color:{INK};line-height:1.25">Potensi awan hujan <b>sedang (0–70%)</b> di timur laut Jawa Barat</div></div>
          </div>
        </div>
        <div style="background:{NAVY};color:#fff;border-radius:8px;padding:7px 12px;display:flex;align-items:center;gap:9px;font-size:11.5px;line-height:1.3">{ik("kalender", "#fff", 18)}
          <div><b>OMC Jawa Barat selesai pada 24 Desember.</b> Rapat evaluasi memprediksi hujan 24–27 Desember hanya sedang, lalu menurun sampai 30 Desember.</div></div>
        <div style="flex:1;display:flex;flex-direction:column"><div style="font-size:12px;font-weight:700;color:{NAVY};margin-bottom:5px">Prediksi hujan BMKG (WIB)</div>
          <div style="display:flex;gap:7px;flex:1">{sel}</div></div>
      </div>
    </div>"""
    return render_html(bungkus(kiri, kanan), 'omc_jabar.html', 'omc_jabar_isi.png')


if __name__ == '__main__':
    import sys
    print('ok', {'aceh': bangun_aceh, 'jabar': bangun_jabar}[sys.argv[1]]())
