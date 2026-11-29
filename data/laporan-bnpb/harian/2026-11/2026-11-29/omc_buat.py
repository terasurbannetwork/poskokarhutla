"""Render konten slide OMC Aceh 29 Nov 2026 (1456x640 HTML -> PNG x3), format persis slide 3 laporan 26-27 Nov 2026."""
import json, math, os, subprocess

S = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(S, '..', '..', '..', '..', '..'))
GEO = os.path.join(AKAR, 'public', 'geo', 'kabupaten')
KE = os.path.join(S, 'kerja-291126')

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


ARMADA = [
    dict(
        op='PT Smart Cakrawala Aviation',
        pes='Cessna Caravan 208B',
        reg='PK-SNK',
        per='18–28 Nov',
        jam='61 jam 13 menit',
        sorti='25',
        kg='23.200',
        base='Bandara Sultan Iskandar Muda',
    ),
    dict(
        op='BMKG dan TNI AU',
        pes='CASA 212-200',
        reg='A-2103',
        per='21–28 Nov',
        jam='21 jam 15 menit',
        sorti='10',
        kg='8.000',
        base='Lanud Soewondo, Medan',
    ),
]


def kartu_armada(a):
    st = [('pesawat', a['sorti'], 'sorti'), ('jam', a['jam'], 'jam terbang'), ('bahan', a['kg'], 'kg bahan semai')]
    sel = ''.join(
        f'<div style="width:{[86, 224, 152][i]}px;flex:none;box-sizing:border-box;display:flex;align-items:center;gap:8px;{"border-left:1px solid #E5E7EB;padding-left:12px" if i else ""}">'
        f'{bulat(n, T_ORG, ORG, 36, 20)}'
        f'<div><div style="font-size:{22 if i != 1 else 20}px;font-weight:700;color:{ORG};line-height:1.05;white-space:nowrap">{v}</div>'
        f'<div style="font-size:12.5px;color:{ABU}">{l}</div></div></div>'
        for i, (n, v, l) in enumerate(st)
    )
    return (
        f'<div class="panel" style="padding:16px 24px 16px 20px;display:flex;align-items:center;gap:16px">'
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


def peta(W, H):
    lon0, lon1, lat0, lat1 = 94.7, 100.1, 1.3, 6.05
    k = math.cos(math.radians(3.7))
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
    for f, fill, st, sw in (('12.json', '#F3F4F6', '#DADDE2', 0.6), ('11.json', '#FFFFFF', '#C4CAD2', 0.9)):
        for ft in json.load(open(os.path.join(GEO, f), encoding='utf-8'))['features']:
            o += f'<path d="{jalur(ft["geometry"])}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'

    # 3 wilayah cakupan bernomor seperti 26-27 Nov (1: Aceh Utara-Tengah, 2: Aceh Tengah-Selatan, 3: usulan perluasan Sumut)
    for lo, la, no in ((96.55, 5.05, 1), (97.35, 3.35, 2), (98.95, 2.35, 3)):
        x, y = P(lo, la)
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="25" fill="{ORG}" fill-opacity=".13" stroke="{ORG}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{ORG}"/><text x="{x:.1f}" y="{y + 4:.1f}" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">{no}</text>'

    for lo, la in ((95.42, 5.52), (98.67, 3.56)):
        x, y = P(lo, la)
        o += f'<rect x="{x - 10:.1f}" y="{y - 10:.1f}" width="20" height="20" rx="4" fill="{NAVY}" transform="rotate(45 {x:.1f} {y:.1f})"/>'
        o += f'<g transform="translate({x - 6.5:.1f},{y - 6.5:.1f}) scale(.54)" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{IK["pesawat"]}</g>'

    x, y = P(97.0, 4.35)
    o += f'<text x="{x:.1f}" y="{y:.1f}" font-size="14" font-weight="700" letter-spacing="3" fill="#9AA3AE" text-anchor="middle">ACEH</text>'
    x, y = P(98.55, 1.85)
    o += f'<text x="{x:.1f}" y="{y:.1f}" font-size="11.5" letter-spacing="2" fill="#B0B7C0" text-anchor="middle">SUMUT</text>'
    x, y = P(95.45, 2.8)
    o += f'<text x="{x:.1f}" y="{y:.1f}" font-size="11.5" font-style="italic" fill="#8FA9C4" text-anchor="middle">Samudra Hindia</text>'
    x, y = P(98.95, 5.45)
    o += f'<text x="{x:.1f}" y="{y:.1f}" font-size="11.5" font-style="italic" fill="#8FA9C4" text-anchor="middle">Selat Malaka</text>'
    return f'<svg width="{W}" height="{H}" style="display:block;border-radius:8px;flex:none">{o}</svg>'


def pil_badge(teks, bg, fg, pakai_hujan=False):
    ic = ik('hujan', fg, 13, 2) if pakai_hujan else ''
    return (
        f'<span style="display:inline-flex;align-items:center;justify-content:center;gap:5px;'
        f'background:{bg};color:{fg};border-radius:14px;padding:5px 12px;font-size:12px;font-weight:700;'
        f'white-space:nowrap;min-width:128px">{ic}{teks}</span>'
    )


def bangun():
    os.makedirs(KE, exist_ok=True)

    kol = ['ARMADA', 'PERIODE', 'SORTI', 'BAHAN SEMAI', 'CAKUPAN & USULAN']
    lb = ['22%', '14%', '10%', '22%', '32%']
    th = ''.join(f'<th style="width:{w};font-size:11.5px;letter-spacing:.8px;padding:9px 8px;font-weight:700;text-align:{"left" if i in (0, 4) else "center"}">{k}</th>' for i, (k, w) in enumerate(zip(kol, lb)))

    no_badge = lambda n: f'<span style="display:inline-flex;width:19px;height:19px;border-radius:50%;background:{ORG};color:#fff;font-size:11px;font-weight:700;align-items:center;justify-content:center;margin-right:6px;flex:none">{n}</span>'

    baris_tbl = [
        (
            'Cessna Caravan PK-SNK',
            '18–26 Nov<br><span style="color:#6B7280;font-size:11.5px">9 hari</span>',
            '17 sorti',
            '<b>14.600 kg</b> NaCl<br><b>1.000 kg</b> CaO',
            f'<div style="display:flex;align-items:center">{no_badge(1)}<span>Utara–Tengah Aceh</span></div>'
            f'<div style="color:{NAVY};font-weight:700;font-size:12px;margin-top:3px">Usul: lanjut hingga 3 Des 2026</div>',
        ),
        (
            'CASA 212-200 A-2103',
            '21–26 Nov<br><span style="color:#6B7280;font-size:11.5px">6 hari</span>',
            '6 sorti',
            '<b>4.800 kg</b> NaCl',
            f'<div style="display:flex;align-items:center">{no_badge(2)}<span>Tengah–Selatan Aceh</span></div>'
            f'<div style="display:flex;align-items:center;margin-top:3px">{no_badge(3)}<span style="color:{NAVY};font-weight:700;font-size:12px">Usul: lanjut &amp; perluas ke Sumut</span></div>',
        ),
    ]

    tr = ''
    for i, (arm, per, so, kg, cak) in enumerate(baris_tbl):
        bt = 'border-top:1px solid #E5E7EB;' if i else ''
        tr += (
            f'<tr>'
            f'<td style="{bt}padding:16px 10px;font-weight:700;color:{NAVY};font-size:13.5px">{arm}</td>'
            f'<td style="{bt}padding:16px 8px;text-align:center;font-size:13px;color:{TEKS}">{per}</td>'
            f'<td style="{bt}padding:16px 8px;text-align:center;font-size:13.5px;font-weight:700;color:{INK}">{so}</td>'
            f'<td style="{bt}padding:16px 8px;text-align:center;font-size:13px;color:{INK}">{kg}</td>'
            f'<td style="{bt}padding:16px 10px;font-size:13px;color:{TEKS}">{cak}</td>'
            f'</tr>'
        )

    kiri = f'''<div style="width:918px;flex:none;display:flex;flex-direction:column;gap:12px">
      <div class="kp" style="padding-left:2px">ARMADA, KUMULATIF SELAMA OPERASI</div>
      {kartu_armada(ARMADA[0])}
      {kartu_armada(ARMADA[1])}
      <div class="panel" style="flex:1;padding:18px 20px 16px;display:flex;flex-direction:column;justify-content:space-between;min-height:0">
        <div>
          <div class="kp" style="margin-bottom:12px">EVALUASI 18–26 NOVEMBER 2026 &amp; USULAN PERPANJANGAN</div>
          <table style="width:100%;border-collapse:collapse">
            <thead><tr style="background:{NAVY};color:#fff">{th}</tr></thead>
            <tbody>{tr}</tbody>
          </table>
        </div>
        <div style="background:{T_ORG};border-radius:10px;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:16px">
          <div style="font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">Hasil Evaluasi 18–26 Nov</div>
          <div style="font-size:13.5px;font-weight:700;color:{ORG};white-space:nowrap">23 sorti (20.400 kg)</div>
          <div style="font-size:13px;color:{NAVY};font-weight:700;text-align:right">Curah hujan harian turun <span style="color:{ORG}">26,97%</span>; bencana turun <span style="color:{ORG}">50,91%</span> (55 menjadi 27 kejadian)</div>
        </div>
      </div>
    </div>'''

    baris_kanan = [
        ('Pengurangan hujan', 'Rata-rata harian, 18–26 Nov', pil_badge('Turun 26,97%', T_BIRU, BIRU)),
        ('Penurunan bencana', '55 kejadian menjadi 27 kejadian', pil_badge('Turun 50,91%', T_BIRU, BIRU)),
        ('Prospek 28 Nov–2 Des', 'Pertumbuhan awan sedang–tinggi', pil_badge('Sedang–lebat', ORG, '#fff', True)),
        ('Prospek 3–5 Des', 'Tren hujan mulai menurun', pil_badge('Ringan–sedang', T_BIRU, BIRU, True)),
    ]
    rows_k = ''.join(
        f'<div style="display:flex;align-items:center;justify-content:space-between;padding:8px 0;{"border-top:1px solid #EEF1F4" if i else ""}">'
        f'<div><div style="font-size:13px;font-weight:700;color:{NAVY}">{j}</div><div style="font-size:11.5px;color:{ABU}">{sub}</div></div>'
        f'{p}</div>'
        for i, (j, sub, p) in enumerate(baris_kanan)
    )

    kanan = f'''<div class="panel" style="flex:1;padding:16px 18px 14px;display:flex;flex-direction:column;gap:10px;min-width:0">
      <div class="kp">POSKO DAN WILAYAH SEMAI</div>
      <div style="display:flex;gap:8px">
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:8px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Bandara Sultan Iskandar Muda</div><div style="font-size:11px;color:{ABU}">Kabupaten Aceh Besar, Aceh</div></div>
        </div>
        <div style="flex:1;background:{T_NAVY};border-radius:8px;padding:8px 10px;display:flex;align-items:center;gap:8px">
          {bulat('pesawat', NAVY, '#fff', 26, 14)}
          <div><div style="font-size:12px;font-weight:700;color:{NAVY}">Lanud Soewondo</div><div style="font-size:11px;color:{ABU}">Kota Medan, Sumatera Utara</div></div>
        </div>
      </div>
      {peta(486, 176)}
      <div style="display:flex;align-items:center;gap:12px;font-size:11.5px;color:{TEKS}">
        <span style="display:flex;align-items:center;gap:5px"><span style="width:10px;height:10px;background:{NAVY};border-radius:2px;transform:rotate(45deg);display:inline-block"></span>posko OMC</span>
        <span style="display:flex;align-items:center;gap:5px"><span style="width:16px;height:16px;border-radius:50%;background:{ORG};color:#fff;font-size:10px;font-weight:700;display:inline-flex;align-items:center;justify-content:center">1</span>wilayah cakupan &amp; usulan perluasan</span>
      </div>
      <div style="border-top:1px solid #E5E7EB;padding-top:10px;flex:1;display:flex;flex-direction:column;justify-content:space-between;min-height:0">
        <div>
          <div class="kp" style="margin-bottom:4px">DAMPAK OMC &amp; PROSPEK CUACA ACEH (BMKG)</div>
          <div style="font-size:11.5px;color:{TEKS};margin-bottom:6px">OMC pengurangan curah hujan menekan intensitas hujan sebelum mencapai wilayah terdampak banjir.</div>
          {rows_k}
        </div>
        <div style="background:#F3F5F8;border-radius:8px;padding:8px 12px;font-size:11px;color:{TEKS};line-height:1.45">
          <div style="display:flex;align-items:center;gap:5px;font-weight:700;color:{NAVY};margin-bottom:3px;letter-spacing:.6px">{ik('info', NAVY, 13)}KETERANGAN</div>
          <div><b>Kumulatif</b>&nbsp;&nbsp;&nbsp;&nbsp;Infografis OMC Aceh, pembaruan 28 Nov 2026 (35 sorti, 31.200 kg)</div>
          <div><b>Prospek</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;BMKG &amp; Tim OMC Aceh, evaluasi 18–26 Nov; prospek 28 Nov–5 Des 2026</div>
        </div>
      </div>
    </div>'''

    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
body{{margin:0;width:1456px;height:640px;font-family:Roboto,Arial,sans-serif;color:{TEKS};background:#fff;overflow:hidden}}
.panel{{background:#fff;border:1px solid {BRD};border-radius:12px}}
.kp{{font-size:12px;font-weight:700;letter-spacing:1.4px;color:{NAVY}}}
</style></head><body>
<div style="display:flex;gap:14px;width:1456px;height:640px">{kiri}{kanan}</div>
</body></html>'''

    html_p = os.path.join(KE, 'omc_aceh_konten.html')
    png_p = os.path.join(KE, 'omc_aceh_isi.png')
    open(html_p, 'w', encoding='utf-8').write(html)
    subprocess.run(['node', os.path.join(S, 'omc_shot.mjs'), html_p, png_p], check=True)
    return png_p


if __name__ == '__main__':
    print('omc png ok:', bangun())
