"""Render konten slide OMC Aceh laporan harian 7 Des 2026 (penerbangan 6 Des), format 1-ke-1 harian/2026-12/2026-12-02/omc_buat.py
(tim, 2 Des) dan bangun_sumut laporan resmi 30 Nov. Hujan dari omc_hujan.py (ECMWF IFS lewat Open-Meteo)."""
import json, math, os, subprocess

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
GEO = os.path.join(AKAR, 'public', 'geo', 'kabupaten')
KE = os.path.join(S, 'kerja-071226')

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


def kartu_armada(a):
    st = [('pesawat', a['sorti'], 'sorti'), ('jam', a['jam'], 'jam terbang'), ('bahan', a['kg'], a.get('satuan', 'kg bahan semai'))]
    sel = ''.join(
        f'<div style="width:{[86, 224, 152][i]}px;flex:none;box-sizing:border-box;display:flex;align-items:center;gap:8px;{"border-left:1px solid #E5E7EB;padding-left:12px" if i else ""}">'
        f'{bulat(n, T_ORG, ORG, 36, 20)}'
        f'<div><div style="font-size:{22 if i != 1 else 20}px;font-weight:700;color:{ORG};line-height:1.05;white-space:nowrap">{v}</div>'
        f'<div style="font-size:12.5px;color:{ABU}">{l}</div></div></div>'
        for i, (n, v, l) in enumerate(st)
    )
    return (
        f'<div class="panel" style="padding:15px 24px 15px 20px;display:flex;align-items:center;gap:16px">'
        f'{bulat("pesawat", NAVY, "#fff", 46, 26)}'
        f'<div style="flex:1;min-width:0;margin-right:10px">'
        f'<div style="font-size:17px;font-weight:700;color:{NAVY};white-space:nowrap">{a["pes"]} <span style="color:{ABU};font-weight:500">{a["reg"]}</span></div>'
        f'<div style="font-size:13px;color:{TEKS};margin-top:1px;white-space:nowrap">{a["op"]}</div>'
        f'<div style="display:flex;gap:8px;margin-top:8px">'
        f'<span style="display:flex;align-items:center;gap:6px;background:{T_NAVY};border-radius:14px;padding:4px 11px;font-size:12.5px;font-weight:700;color:{NAVY};white-space:nowrap">{ik("pin", NAVY, 14)}{a["base"]}</span>'
        f'<span style="display:flex;align-items:center;gap:6px;background:{T_NAVY};border-radius:14px;padding:4px 11px;font-size:12.5px;font-weight:700;color:{NAVY};white-space:nowrap">{ik("kalender", NAVY, 14)}{a["per"]}</span>'
        f'</div></div>'
        f'<div style="display:flex;flex:none">{sel}</div></div>'
    )


def pil_hujan(mm):
    if mm >= 5.0:
        return f'<span style="display:inline-flex;align-items:center;justify-content:center;gap:4px;background:{ORG};color:#fff;border-radius:12px;padding:4px 0;width:78px;font-size:10.5px;font-weight:700">{ik("hujan", "#fff", 11, 2)}Sedang</span>'
    if mm >= 1.0:
        return f'<span style="display:inline-flex;align-items:center;justify-content:center;gap:4px;background:{T_BIRU};color:{BIRU};border-radius:12px;padding:4px 0;width:78px;font-size:10.5px;font-weight:700">{ik("hujan", BIRU, 11, 2)}Ringan</span>'
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;background:#EEF1F5;color:{TEKS};border-radius:12px;padding:4px 0;width:78px;font-size:10.2px;font-weight:600">Sangat ringan</span>'


def matriks_hujan(judul, sub, jendela, baris_kab, ket_baris):
    hujan = json.load(open(os.path.join(KE, 'omc_hujan06.json'), encoding='utf-8'))['kab']

    def maks(kab, h0, h1):
        arr = hujan.get(kab, [])
        return max((arr[h] for h in range(h0, h1 + 1) if h < len(arr)), default=0.0)

    head = ''.join(
        f'<th style="width:82px;text-align:center;padding:4px 2px 6px;{"background:#FFF3E8;border-radius:8px 8px 0 0;" if sorot else ""}">'
        f'<div style="font-size:10.5px;font-weight:700;color:{ORG if sorot else NAVY};line-height:1.15">{nm}</div>'
        f'<div style="font-size:9.5px;font-weight:500;color:{ORG if sorot else ABU}">{jam}</div></th>'
        for nm, jam, _, _, sorot in jendela
    )

    tr = ''
    for i, (kab, tampil, ket) in enumerate(baris_kab):
        bt = 'border-top:1px solid #EEF1F4;' if i else ''
        cells = ''.join(
            f'<td style="{bt}text-align:center;padding:5px 2px;{"background:#FFF3E8;" if sorot else ""}">{pil_hujan(maks(kab, h0, h1))}</td>'
            for _, _, h0, h1, sorot in jendela
        )
        tr += (
            f'<tr><td style="{bt}padding:5px 6px 5px 0">'
            f'<div style="font-size:11.5px;font-weight:700;color:{NAVY};line-height:1.15">{tampil}</div>'
            f'<div style="font-size:10px;color:{ABU};line-height:1.15">{ket}</div></td>{cells}</tr>'
        )

    leg = (
        f'<div style="display:flex;align-items:center;justify-content:center;gap:10px;font-size:10px;color:{TEKS};margin-top:4px">'
        f'<span style="display:inline-flex;align-items:center;gap:4px"><span style="background:#EEF1F5;border-radius:8px;padding:1px 6px;font-weight:600">Sangat ringan</span>&lt; 1 mm/jam</span>'
        f'<span style="display:inline-flex;align-items:center;gap:4px"><span style="background:{T_BIRU};color:{BIRU};border-radius:8px;padding:1px 6px;font-weight:700">Ringan</span>1–5 mm/jam</span>'
        f'<span style="display:inline-flex;align-items:center;gap:4px"><span style="background:{ORG};color:#fff;border-radius:8px;padding:1px 6px;font-weight:700">Sedang</span>5–10 mm/jam</span>'
        f'</div>'
    )
    ket_h = ''.join(f'<div><b>{k}</b>&nbsp;&nbsp;{v}</div>' for k, v in ket_baris)
    return (
        f'<div style="border-top:1px solid #E5E7EB;padding-top:9px;flex:1;display:flex;flex-direction:column;justify-content:space-between;min-height:0">'
        f'<div><div class="kp" style="margin-bottom:3px">{judul}</div>'
        f'<div style="font-size:11px;color:{TEKS};margin-bottom:6px">{sub}</div>'
        f'<table style="width:100%;border-collapse:collapse"><thead><tr><th></th>{head}</tr></thead><tbody>{tr}</tbody></table>{leg}</div>'
        f'<div style="background:#F3F5F8;border-radius:8px;padding:7px 11px;font-size:10.5px;color:{TEKS};line-height:1.4">'
        f'<div style="display:flex;align-items:center;gap:5px;font-weight:700;color:{NAVY};margin-bottom:2px;letter-spacing:.6px">{ik("info", NAVY, 12)}KETERANGAN</div>'
        f'{ket_h}</div></div>'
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
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{21 if len(titik) <= 4 else 14}" fill="{ORG}" fill-opacity=".13" stroke="{ORG}" stroke-width="1.4" stroke-dasharray="4 3"/>'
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


def tabel_penerbangan(sorti, total_sorti, total_bahan):
    kol = ['ARMADA', 'SORTI', 'WILAYAH SEMAI', 'KETINGGIAN (KAKI)', 'BAHAN SEMAI']
    lb = ['24%', '10%', '36%', '15%', '15%']
    th = ''.join(f'<th style="width:{w};font-size:11.5px;letter-spacing:.8px;padding:8px 6px;font-weight:700;text-align:{"left" if i in (0, 2) else "center"}">{k}</th>' for i, (k, w) in enumerate(zip(kol, lb)))
    no_b = lambda n: '' if n is None else f'<span style="display:inline-flex;width:19px;height:19px;border-radius:50%;background:{ORG};color:#fff;font-size:11px;font-weight:700;align-items:center;justify-content:center;margin-right:7px;flex:none">{n}</span>'

    tr = ''
    n_tot = len(sorti)
    pad = '14px' if n_tot <= 3 else '8px'
    i = 0
    while i < n_tot:
        arm = sorti[i][0]
        j = i
        while j < n_tot and sorti[j][0] == arm:
            j += 1
        span = j - i
        for k_ in range(i, j):
            _, so, no, wil, tg, kg = sorti[k_]
            bt = 'border-top:1px solid #E5E7EB;' if k_ == i and i > 0 else ''
            arm_td = f'<td rowspan="{span}" style="{bt}padding:{pad} 10px;font-weight:700;color:{NAVY};font-size:13px;vertical-align:middle">{arm}</td>' if k_ == i else ''
            tr += (
                f'<tr>{arm_td}'
                f'<td style="{bt}padding:{pad} 6px;text-align:center;font-size:12.5px;color:{TEKS}">{so}</td>'
                f'<td style="{bt}padding:{pad} 6px;font-size:12.5px;color:{INK}"><div style="display:flex;align-items:center">{no_b(no)}<span>{wil}</span></div></td>'
                f'<td style="{bt}padding:{pad} 6px;text-align:center;font-size:12.5px;color:{TEKS}">{tg}</td>'
                f'<td style="{bt}padding:{pad} 6px;text-align:center;font-size:12.5px;font-weight:700;color:{INK};white-space:nowrap">{kg}</td>'
                f'</tr>'
            )
        i = j

    return f'''<div class="panel" style="flex:1;padding:16px 20px 14px;display:flex;flex-direction:column;justify-content:space-between;min-height:0">
      <div>
        <div class="kp" style="margin-bottom:10px">PENERBANGAN 6 DESEMBER 2026</div>
        <table style="width:100%;border-collapse:collapse">
          <thead><tr style="background:{NAVY};color:#fff">{th}</tr></thead>
          <tbody>{tr}</tbody>
        </table>
      </div>
      <div style="background:{T_ORG};border-radius:10px;padding:10px 16px;display:flex;align-items:center">
        <div style="width:24%;font-size:13.5px;font-weight:700;color:{ORG}">Jumlah 6 Desember</div>
        <div style="width:10%;text-align:center;font-size:13.5px;font-weight:700;color:{ORG}">{total_sorti}</div>
        <div style="flex:1"></div>
        <div style="width:15%;text-align:center;font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">{total_bahan}</div>
      </div>
    </div>'''


def bangun_aceh():
    armada = [
        dict(op='PT Smart Cakrawala Aviation', pes='Cessna Caravan 208B', reg='PK-SNK', per='18 Nov–6 Des', jam='115 jam 42 menit', sorti='49', kg='45.800', satuan='kg bahan semai', base='Bandara Sultan Iskandar Muda'),
        dict(op='BMKG dan TNI AU', pes='CASA 212-200', reg='A-2103', per='21 Nov–6 Des', jam='41 jam 35 menit', sorti='20', kg='16.000', satuan='kg bahan semai', base='Lanud Soewondo, Medan'),
    ]
    sorti = [   # Laporan Tim Pendampingan OMC Aceh, penerbangan 6 Des 2026
        ('Cessna Caravan PK-SNK', 'Sorti 1', 1, 'Bener Meriah dan Aceh Tengah', '8.000–9.000', '1.000 kg CaO'),
        ('Cessna Caravan PK-SNK', 'Sorti 2', 2, 'Aceh Timur', '8.500', '800 kg CaO'),
        ('Cessna Caravan PK-SNK', 'Sorti 3', 3, 'Aceh Timur dan Aceh Tamiang', '8.000', '800 kg CaO'),
        ('Cessna Caravan PK-SNK', 'Sorti 4', 4, 'Nagan Raya dan Aceh Barat', '9.000', '1.000 kg CaO'),
        ('CASA 212-200 A-2103', 'Sorti 1', 5, 'Perairan timur Aceh Tamiang dan Langsa', '9.000–9.500', '800 kg NaCl'),
        ('CASA 212-200 A-2103', 'Sorti 2', 6, 'Aceh Barat, Nagan Raya, dan Aceh Barat Daya', '9.500', '800 kg NaCl'),
    ]
    kiri = f'''<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:12px">
      <div class="kp" style="padding-left:2px">ARMADA, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(armada[0])}
      {kartu_armada(armada[1])}
      {tabel_penerbangan(sorti, '6 sorti', '5.200 kg')}
    </div>'''

    peta_svg = peta_geo(
        486, 152,
        (94.7, 99.4, 2.0, 6.05),
        [('12.json', '#F3F4F6', '#DADDE2', 0.6), ('11.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(95.42, 5.52), (98.67, 3.56)],
        [(96.85, 4.60, 1), (97.70, 4.85, 2), (98.10, 4.10, 3), (96.00, 4.45, 4), (98.65, 4.95, 5), (96.75, 3.75, 6)],
        [
            (97.45, 3.80, 'ACEH', 14, '#9AA3AE', False, 3),
            (99.70, 2.15, 'SUMUT', 11.5, '#B0B7C0', False, 2),
            (95.25, 2.65, 'Samudra Hindia', 11.5, '#8FA9C4', True, 0),
            (98.78, 5.65, 'Selat Malaka', 11.5, '#8FA9C4', True, 0),
        ],
    )

    jendela = [
        ('Semai pagi', '10.00–12.00', 10, 12, True),
        ('Semai siang', '13.00–16.00', 13, 16, True),
        ('Semai sore', '17.00–20.00', 17, 20, True),
        ('Semai malam', '21.00–24.00', 21, 24, True),
    ]
    baris_kab = [
        ('Kab. Bener Meriah', 'Bener Meriah', 'Sasaran semai #1'),
        ('Kab. Aceh Tengah', 'Aceh Tengah', 'Sasaran semai #1'),
        ('Kab. Aceh Timur', 'Aceh Timur', 'Sasaran semai #2 dan #3'),
        ('Kab. Aceh Tamiang', 'Aceh Tamiang', 'Sasaran #3, pesisir #5'),
        ('Kab. Nagan Raya', 'Nagan Raya', 'Sasaran semai #4 dan #6'),
        ('Kab. Aceh Barat', 'Aceh Barat', 'Sasaran semai #4 dan #6'),
    ]
    kanan_bawah = matriks_hujan(
        'HUJAN DI KABUPATEN SASARAN OMC, 6 DESEMBER',
        'OMC menabur NaCl dan CaO di zona awan hujan untuk menekan curah hujan di daratan terdampak.',
        jendela,
        baris_kab,
        [
            ('Hujan', 'model ECMWF IFS (Open-Meteo); nilai tertinggi per jam dalam tiap waktu'),
        ],
    )

    kanan = f'''<div class="panel" style="flex:1;padding:14px 18px 12px;display:flex;flex-direction:column;gap:8px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI</div>
      <div style="display:flex;gap:8px">
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:7px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Bandara Sultan Iskandar Muda</div><div style="font-size:11px;color:{ABU}">Kabupaten Aceh Besar, Aceh</div></div>
        </div>
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:7px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Lanud Soewondo</div><div style="font-size:11px;color:{ABU}">Kota Medan, Sumatera Utara</div></div>
        </div>
      </div>
      {peta_svg}
      <div style="display:flex;align-items:center;gap:12px;font-size:11px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:5px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>nomor urutan wilayah semai di tabel kiri</span>
      </div>
      {kanan_bawah}
    </div>'''

    return render_html(bungkus(kiri, kanan), 'omc_aceh.html', 'omc_aceh_isi.png')



def bangun_sumut():
    """OMC Sumut (Tim Pendampingan OMC BNPB Prov. Sumatera Utara), penerbangan 2 Des 2026; operator PT SCA dicukupkan 2 Des (rekomendasi BMKG)."""
    armada = dict(op='PT Smart Cakrawala Aviation', pes='Cessna Grand Caravan 208B', reg='PK-SNM', per='28 Nov–2 Des', jam='27 jam 11 menit',
                  sorti='12', kg='11.800', satuan='kg bahan semai', base='Bandara Silangit, Sumut')
    sorti = [
        ('Cessna Caravan PK-SNM', 'Sorti 1', 1, 'Overhead Samosir, Humbang Hasundutan, dan Toba', '9.000', '1.000 kg CaO'),
        ('Cessna Caravan PK-SNM', 'Sorti 2', 2, 'Perairan Barat Sumatera Utara', '11.000', '800 kg NaCl'),
    ]
    kiri = f'''<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:12px">
      <div class="kp" style="padding-left:2px">ARMADA, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(armada)}
      {tabel_penerbangan(sorti, '2 sorti', '1.800 kg')}
    </div>'''

    peta_svg = peta_geo(
        486, 140,
        (96.8, 100.8, 0.9, 4.2),
        [('11.json', '#F3F4F6', '#DADDE2', 0.6), ('12.json', '#FFFFFF', '#C4CAD2', 0.9)],
        [(98.99, 2.26), (98.88, 3.64)],
        [(98.62, 2.75, 1), (97.80, 1.65, 2)],
        [
            (100.05, 2.55, 'SUMUT', 14, '#9AA3AE', False, 3),
            (97.55, 3.85, 'ACEH', 11.5, '#B0B7C0', False, 2),
            (97.25, 1.10, 'Samudra Hindia', 11.5, '#8FA9C4', True, 0),
            (100.15, 4.05, 'Selat Malaka', 11.5, '#8FA9C4', True, 0),
        ],
    )

    jendela = [
        ('Sebelum semai', '10.00–13.00', 10, 13, False),
        ('Semai siang', '14.00–17.00', 14, 17, True),
        ('Sesudah semai', '17.00–19.00', 17, 19, False),
        ('Semai malam', '20.00–23.00', 20, 23, True),
    ]
    baris_kab = [
        ('Kab. Samosir', 'Samosir', 'Sasaran semai #1'),
        ('Kab. Humbang Hasundutan', 'Humbang Hasundutan', 'Sasaran #1, radar PAC tinggi'),
        ('Kab. Toba', 'Toba', 'Sasaran semai #1'),
        ('Kab. Dairi', 'Dairi', 'Radar PAC tertinggi'),
        ('Kab. Tapanuli Utara', 'Tapanuli Utara', 'Radar PAC tertinggi'),
    ]
    kanan_bawah = matriks_hujan(
        'HUJAN DI KABUPATEN SASARAN OMC, 6 DESEMBER',
        'OMC meredistribusi curah hujan untuk memutus suplai awan potensial menuju wilayah banjir dan longsor Sumut.',
        jendela,
        baris_kab,
        [
            ('Hujan', 'model ECMWF IFS (Open-Meteo); Radar PAC 24 jam 2 Des 22.52 WIB'),
            ('Kondisi', 'OMC operator PT SCA di Sumut dicukupkan 2 Des 2026 sesuai rekomendasi BMKG'),
        ],
    )

    kanan = f'''<div class="panel" style="flex:1;padding:14px 18px 12px;display:flex;flex-direction:column;gap:8px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI</div>
      <div style="display:flex;gap:8px">
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:7px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Bandara Silangit (utama)</div><div style="font-size:11px;color:{ABU}">Kabupaten Tapanuli Utara, Sumut</div></div>
        </div>
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:7px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Bandara Kualanamu</div><div style="font-size:11px;color:{ABU}">Siaga penerbangan malam</div></div>
        </div>
      </div>
      {peta_svg}
      <div style="display:flex;align-items:center;gap:12px;font-size:11px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:5px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:14px;height:14px;border-radius:50%;background:{ORG};color:#fff;font-size:9px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>nomor urutan wilayah semai di tabel kiri</span>
      </div>
      {kanan_bawah}
    </div>'''

    return render_html(bungkus(kiri, kanan), 'omc_sumut.html', 'omc_sumut_isi.png')


if __name__ == '__main__':
    print('ok', bangun_aceh(), bangun_sumut())
