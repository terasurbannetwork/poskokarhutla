"""Render konten slide OMC 1 Jan 2027 (penerbangan 31 Des 2026): Aceh (PK-SNM Bandara SIM, PK-SNG Bandara Kualanamu) dan Sumatera Barat (PK-ALA
Bandara Internasional Minangkabau), 1456x640 HTML -> PNG x3. Tabel hujan per jam tidak dibuat: Open-Meteo tidak terjangkau dari mesin pembuat."""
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
        f'<div style="width:{[92, 228, 150][i]}px;flex:none;box-sizing:border-box;display:flex;align-items:center;gap:8px;{"border-left:1px solid #E5E7EB;padding-left:12px" if i else ""}">'
        f'{bulat(n, T_ORG, ORG, 36, 20)}'
        f'<div><div style="font-size:{22 if i != 1 else 20}px;font-weight:700;color:{ORG};line-height:1.05;white-space:nowrap">{v}</div>'
        f'<div style="font-size:12.5px;color:{ABU}">{l}</div></div></div>'
        for i, (n, v, l) in enumerate(st)
    )
    return (
        f'<div class="panel" style="padding:{pad};display:flex;align-items:center;gap:16px">'
        f'{bulat("pesawat", NAVY, "#fff", 42, 24)}'
        f'<div style="flex:1;min-width:0;margin-right:10px">'
        f'<div style="font-size:16px;line-height:1.2;font-weight:700;color:{NAVY};white-space:nowrap">{a["pes"]} <span style="color:{ABU};font-weight:500">{a["reg"]}</span></div>'
        f'<div style="font-size:13px;color:{TEKS};margin-top:1px;white-space:nowrap">{a["op"]}</div>'
        f'<div style="display:flex;gap:14px;margin-top:3px;font-size:11.5px;font-weight:700;color:{NAVY};white-space:nowrap">'
        f'<span style="display:flex;align-items:center;gap:5px">{ik("pin", NAVY, 13)}{a["base"]}</span>'
        f'<span style="display:flex;align-items:center;gap:5px">{ik("kalender", NAVY, 13)}{a["per"]}</span>'
        f'</div></div>'
        f'<div style="display:flex;flex:none;margin-left:20px">{sel}</div></div>'
    )


def peta_geo(W, H, bbox, provs, posko, titik, label_teks):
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

    for lo, la, no in titik:
        x, y = P(lo, la)
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{ORG}" fill-opacity=".13" stroke="{ORG}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{ORG}"/><text x="{x:.1f}" y="{y + 4:.1f}" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">{no}</text>'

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


def tabel_penerbangan(sorti, total_sorti, total_bahan, judul='PENERBANGAN 31 DESEMBER 2026', jumlah='Jumlah 31 Desember', pad='10px 6px'):
    kol = ['SORTI', 'ENGINE ON/OFF (WIB)', 'WILAYAH SEMAI', 'KETINGGIAN (KAKI)', 'BAHAN SEMAI']
    lb = ['11%', '19%', '38%', '17%', '15%']
    th = ''.join(f'<th style="width:{w};font-size:11.5px;letter-spacing:.8px;padding:8px 6px;font-weight:700;text-align:{"left" if i == 2 else "center"}">{k}</th>' for i, (k, w) in enumerate(zip(kol, lb)))
    no_b = lambda n: f'<span style="display:inline-flex;width:19px;height:19px;border-radius:50%;background:{ORG};color:#fff;font-size:11px;font-weight:700;align-items:center;justify-content:center;margin-right:7px;flex:none">{n}</span>'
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
    return f"""<div class="panel" style="flex:1;padding:11px 18px 10px;display:flex;flex-direction:column;justify-content:space-between;min-height:0">
      <div style="flex:1;display:flex;flex-direction:column;min-height:0;margin-bottom:8px">
        <div class="kp" style="margin-bottom:7px">{judul}</div>
        <table style="width:100%;height:100%;border-collapse:collapse">
          <thead><tr style="background:{NAVY};color:#fff;height:30px">{th}</tr></thead>
          <tbody>{tr}</tbody>
        </table>
      </div>
      <div style="background:{T_ORG};border-radius:10px;padding:6px 16px;display:flex;align-items:center">
        <div style="width:11%;text-align:center;font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">{total_sorti}</div>
        <div style="flex:1;padding-left:16px;font-size:13.5px;font-weight:700;color:{ORG}">{jumlah}</div>
        <div style="width:32%;text-align:right;font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">{total_bahan}</div>
      </div>
    </div>"""


def bangun():
    SCA = 'PT Smart Cakrawala Aviation'
    armada = [
        dict(op=SCA, pes='Cessna Caravan 208B', reg='PK-SNK, PK-SNM', per='18 Nov–31 Des', jam='276 jam 7 menit', sorti='117', kg='112.400', base='Bandara Sultan Iskandar Muda'),
        dict(op=SCA, pes='Cessna Caravan 208B', reg='PK-SNG', per='17–31 Des', jam='129 jam 24 menit', sorti='56', kg='56.000', base='Bandara Kualanamu'),
        dict(op='PT Alkonost Aviasi Indonesia', pes='Cessna Caravan 208B', reg='PK-ALA', per='s.d. 31 Des', jam='37 jam 8 menit', sorti='19', kg='19.000', base='Bandara Internasional Minangkabau'),
    ]
    so = lambda n, r: f'<span style="white-space:nowrap">{r} <span style="font-weight:500;color:{ABU}">sorti {n}</span></span>'
    N, C = '1.000 kg NaCl', '1.000 kg CaO'
    sorti = [
        (so(1, 'PK-SNM'), '06.47–09.14', 1, 'Perairan Utara Aceh', '10.000', N),
        (so(2, 'PK-SNM'), '12.01–14.31', 1, 'Perairan Utara Aceh', '9.000', N),
        (so(3, 'PK-SNM'), '18.13–20.52', 2, 'Aceh Barat dan Nagan Raya', '8.500', C),
        (so(4, 'PK-SNM'), '22.49–00.57', 3, 'Pidie Jaya, Bireuen, dan Aceh Tengah', '9.500', C),
        (so(1, 'PK-SNG'), '02.35–04.48', 4, 'Perairan Timur Aceh', '10.000', N),
        (so(2, 'PK-SNG'), '08.28–10.59', 4, 'Perairan Timur Aceh', '10.000', N),
        (so(3, 'PK-SNG'), '11.56–14.38', 5, 'Aceh Selatan', '9.500', C),
        (so(4, 'PK-SNG'), '15.04–17.05', 6, 'Aceh Tenggara dan Subulussalam', '8.000', C),
        (so(5, 'PK-SNG'), '19.54–22.27', 7, 'Aceh Tenggara dan Gayo Lues', '12.000', C),
        (so(1, 'PK-ALA'), '07.04–09.07', 8, 'Perairan Barat Sumatera Barat', '7.000–10.000', N),
    ]
    assert len(sorti) == 10 and sum(x[5] == N for x in sorti) == 5
    kiri = f"""<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:7px">
      <div class="kp" style="padding-left:2px">ARMADA, KUMULATIF SELAMA OPERASI</div>
      {''.join(kartu_armada(a, '5px 20px 5px 18px') for a in armada)}
      {tabel_penerbangan(sorti, '10 sorti', '5.000 kg NaCl dan 5.000 kg CaO', pad='3px 6px')}
    </div>"""
    abu, pt = ('#F3F4F6', '#DADDE2', 0.6), ('#FFFFFF', '#C4CAD2', 0.9)
    LW, LH = 243, 262
    aceh = peta_geo(LW, LH, (94.75, 99.35, 1.75, 6.7), [('12.json', *abu), ('11.json', *pt)],
                    [(95.42, 5.52), (98.88, 3.64)],
                    [(96.15, 6.05, 1), (96.2, 4.35, 2), (96.75, 4.95, 3), (98.55, 4.85, 4), (97.1, 3.3, 5), (97.95, 2.85, 6), (97.5, 3.95, 7)],
                    [(98.85, 2.35, 'SUMUT', 10, '#9AA3AE', False, 1.5), (95.75, 3.0, 'Samudra Hindia', 10.5, '#8FA9C4', True, 0), (98.3, 5.65, 'Selat Malaka', 10.5, '#8FA9C4', True, 0)])
    sumbar = peta_geo(LW, LH, (98.15, 102.15, -3.55, 1.05), [('12.json', *abu), ('14.json', *abu), ('15.json', *abu), ('17.json', *abu), ('13.json', *pt)],
                      [(100.28, -0.79)], [(99.5, -0.75, 8)],
                      [(101.1, -1.35, 'SUMBAR', 10, '#9AA3AE', False, 1.5), (101.45, 0.35, 'RIAU', 10, '#B0B7C0', False, 1.5), (99.05, -2.95, 'Samudra Hindia', 10.5, '#8FA9C4', True, 0)])
    kolom = lambda nm, ket, svg: (f'<div style="width:{LW}px"><div style="background:{T_NAVY};border-radius:8px;padding:5px 9px;margin-bottom:6px"><div style="font-size:12.5px;font-weight:700;color:{NAVY}">{nm}</div>'
                                  f'<div style="font-size:10.5px;color:{TEKS};white-space:nowrap">{ket}</div></div>{svg}</div>')
    th = lambda s, al='center': f'<th style="padding:6px 8px;font-size:11px;font-weight:700;text-align:{al}">{s}</th>'
    td = lambda s, x='': f'<td style="padding:6px 8px;text-align:center;font-size:12.5px;border-top:1px solid #E5E7EB;{x}">{s}</td>'
    br = ''.join('<tr>' + td(a, f'font-weight:700;color:{NAVY}') + td(b) + td(c) + td(d, f'font-weight:700;color:{ORG}') + '</tr>'
                 for a, b, c, d in (('29 Desember', '9,53', '1,06', '−88,91%'), ('30 Desember', '11,73', '0,83', '−92,91%')))
    poin = lambda ic, j, s: (f'<div style="display:flex;gap:9px;align-items:center">{bulat(ic, T_NAVY, NAVY, 28, 16)}<div style="font-size:11.5px;line-height:1.35;color:{TEKS}">'
                             f'<b style="color:{NAVY}">{j}</b><br>{s}</div></div>')
    kanan = f"""<div class="panel" style="flex:1;padding:11px 17px 11px;display:flex;flex-direction:column;justify-content:space-between;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI</div>
      <div style="display:flex;justify-content:space-between">{kolom('Aceh', '2 posko, 9 sorti, 9.000 kg', aceh)}{kolom('Sumatera Barat', '1 posko, 1 sorti, 1.000 kg', sumbar)}</div>
      <div style="display:flex;align-items:center;justify-content:center;gap:16px;font-size:11px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:6px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>nomor wilayah semai di tabel kiri</span>
      </div>
      <div style="border-top:1px solid #E5E7EB;padding-top:9px">
        <div class="kp" style="margin-bottom:6px">CURAH HUJAN SUMATERA BARAT, GSMAP (MM/HARI)</div>
        <table style="width:100%;border-collapse:collapse;color:{TEKS}"><thead><tr style="background:{NAVY};color:#fff">{th('TANGGAL')}{th('PREDIKSI')}{th('AKTUAL')}{th('SELISIH')}</tr></thead><tbody>{br}</tbody></table>
      </div>
      <div style="border-top:1px solid #E5E7EB;padding-top:9px;display:flex;flex-direction:column;gap:8px">
        {poin('hujan', 'Radar cuaca Aceh, 31 Desember', 'Berawan, hujan ringan hingga sedang di sebagian wilayah.')}
        {poin('pesawat', 'Armada Aceh', 'PK-SNM menggantikan PK-SNK yang belum dapat terbang (AOG).')}
        {poin('kalender', 'OMC Sumatera Barat berakhir 31 Desember', 'Sisa bahan semai 9.000 kg NaCl dan 4.000 kg CaO.')}
      </div>
    </div>"""
    return render_html(bungkus(kiri, kanan), 'omc.html', 'omc_isi.png')


if __name__ == '__main__':
    print('ok', bangun())
