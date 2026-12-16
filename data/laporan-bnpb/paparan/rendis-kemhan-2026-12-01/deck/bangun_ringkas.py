"""Deck ringkas Lampiran Rendis Kemhan: satu slide nasional dan satu slide per pulau (pemilik 1 Des 2026, pilihan A).

Slide nasional: peta Indonesia (kab/kota diwarnai tingkat keseringan di dalam provinsinya), total tiap barang, tabel per pulau.
Slide pulau: peta pulau, tiga angka kunci, tabel per provinsi (kejadian, bencana utama, kab/kota paling sering, jumlah
kab/kota yang ditambah dan dikurangi per barang), dan kab/kota paling sering di pulau itu.
Rincian per kab/kota tetap di Excel lampiran dan deck per provinsi (bangun_deck.py).

Jalankan: bash b_ringkas.sh
"""
import json, math, re, sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent
sys.path.insert(0, str(AKAR))
import bangun_deck as bd  # noqa: E402  (fungsi peta, ikon, data, gaya dipakai ulang)

DATA, JENIS, ESC = bd.DATA, bd.JENIS, bd.ESC
BARANG = bd.BARANG
HT_BNPB = 8   # baris BNPB di Excel (Bang Ghozi, 1 Des 2026: "Ht nya jadi 8"), disisipkan rapikan.ps1
WARNA_TK = {'tinggi': '#4F6A88', 'sedang': '#AEBBCB', 'rendah': '#DCE3EB'}


def kej(x):
    return '&lt;&nbsp;1' if x < 1 else f'{int(x + 0.5):,}'.replace(',', '.')


def ribu(n):
    return f'{n:,}'.replace(',', '.')


# ---------------- data per pulau ----------------
def ringkas_prov(prov):
    _, kab, pj = bd.siapkan(prov)
    tot = sum(k['total'] for k in kab)
    naik = {b: sum(1 for k in kab if k['baru'][b] > k['lama'][b]) for b, _, _ in BARANG}
    turun = {b: sum(1 for k in kab if k['baru'][b] < k['lama'][b]) for b, _, _ in BARANG}
    return {'prov': prov, 'kab': kab, 'tot': tot, 'utama': pj[0] if pj else None, 'top': kab[0], 'naik': naik, 'turun': turun}


def ringkas_pulau(nama, provs):
    rp = [ringkas_prov(p) for p in provs]
    jenis = {}
    for r in rp:
        for k in r['kab']:
            for j, v in k['kejadian'].items():
                jenis[j] = jenis.get(j, 0) + v
    semua = [dict(k, prov=r['prov']) for r in rp for k in r['kab']]
    semua.sort(key=lambda k: -k['total'])
    return {'nama': nama, 'prov': rp, 'tot': sum(r['tot'] for r in rp), 'n_kab': len(semua),
            'utama': max(jenis.items(), key=lambda x: x[1]),
            'top': semua[:6 if len(rp) >= 8 else (9 if len(rp) >= 5 else 12)]}   # pulau sedikit provinsi: kotak bawah diisi lebih banyak


# ---------------- peta beberapa provinsi ----------------
def luas(r):
    return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2


def titik_berat(pts):
    a = sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts))) / 2
    if abs(a) < 1e-6:
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return (sum((pts[i][0] + pts[i - 1][0]) * (pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1]) for i in range(len(pts))) / (6 * -a),
            sum((pts[i][1] + pts[i - 1][1]) * (pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1]) for i in range(len(pts))) / (6 * -a))


PROV_GEO = {f['properties']['kode']: f for f in json.loads((bd.REPO / 'public/geo/provinsi.json').read_text(encoding='utf-8'))['features']}


def peta_banyak(provs, W, H, label=True, jarang=0.8, garis_kab=1.0):
    """Kab/kota diwarnai tingkat keseringan (dihitung di dalam provinsinya); batas provinsi navy; DKI dan wilayah tanpa
    baris kab/kota di Excel memakai warna tanpa-data."""
    lapis = []   # (kode prov, geo kab)
    for p in provs:
        g = json.loads((bd.REPO / f'public/geo/kabupaten/{bd.KODE_PROV[p]}.json').read_text(encoding='utf-8'))
        lapis.append((p, g))
    xs, ys = [], []
    for _, g in lapis:
        for f in g['features']:
            for x, y in max((poly[0] for poly in bd.cincin(f['geometry'])), key=luas):
                xs.append(x); ys.append(y)
    lat0 = (min(ys) + max(ys)) / 2
    cx = math.cos(math.radians(lat0))
    pad = 10
    sk = min((W - 2 * pad) / ((max(xs) - min(xs)) * cx), (H - 2 * pad) / (max(ys) - min(ys)))
    ox = (W - (max(xs) - min(xs)) * cx * sk) / 2
    oy = (H - (max(ys) - min(ys)) * sk) / 2
    x0_, y1_ = min(xs), max(ys)
    P = lambda x, y: (ox + (x - x0_) * cx * sk, oy + (y1_ - y) * sk)

    def jalur(geom, minluas=0.6):
        d = []
        for poly in bd.cincin(geom):
            for ring in poly:
                pts, akhir = [], None
                for x, y in ring:
                    q = P(x, y)
                    if akhir is None or abs(q[0] - akhir[0]) + abs(q[1] - akhir[1]) >= jarang:
                        pts.append(q); akhir = q
                if len(pts) < 3 or luas(pts) < minluas:
                    continue
                d.append('M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + 'Z')
        return ''.join(d)

    out, lab = [], []
    for p, _ in lapis:   # dasar provinsi = tanpa data
        f = PROV_GEO.get(bd.KODE_PROV[p])
        if f:
            out.append(f'<path d="{jalur(f["geometry"])}" fill="#F1F3F6"/>')
    for p, g in lapis:
        tk = {bd.kunci(k['nama']): k['tingkat'] for k in bd.siapkan(p)[1]}
        for a, b in bd.ALIAS_GEO.items():
            if a in tk:
                tk[b] = tk[a]
        for f in g['features']:
            t = tk.get(bd.kunci(f['properties']['kab']))
            if t:
                out.append(f'<path d="{jalur(f["geometry"])}" fill="{WARNA_TK[t]}" stroke="#fff" stroke-width="{garis_kab}" stroke-linejoin="round"/>')
    for p, _ in lapis:   # batas provinsi di atas kab/kota
        f = PROV_GEO.get(bd.KODE_PROV[p])
        if not f:
            continue
        out.append(f'<path d="{jalur(f["geometry"], 2)}" fill="none" stroke="#051C2C" stroke-width="1.3" stroke-linejoin="round"/>')
        if label:
            utama = max((poly[0] for poly in bd.cincin(f['geometry'])), key=luas)
            c = titik_berat([P(x, y) for x, y in utama])
            lebar = 7.2 * len(p)   # label tidak keluar tepi gambar
            c = (min(max(c[0], lebar / 2 + 4), W - lebar / 2 - 4), min(max(c[1], 16), H - 6))
            lab.append(f'<text x="{c[0]:.1f}" y="{c[1]:.1f}" text-anchor="middle" class="lbp">{ESC(p)}</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(out)}{"".join(lab)}</svg>'


def legenda():
    sw = ''.join(f'<span class="lg"><i class="sw {t}"></i>{t.capitalize()}</span>' for t in ('tinggi', 'sedang', 'rendah'))
    return (f'<div class="leg">{sw}<span class="lg"><i class="sw nd"></i>Tanpa rincian kab/kota</span>'
            '<span class="lgk">Tingkat keseringan dibagi tiga kelompok sama besar di dalam tiap provinsi</span></div>')


# ---------------- slide pulau ----------------
def sel_barang(r, b):
    """Jumlah unit di provinsi: kab/kota ditambah stok BPBD provinsi (pemilik 1 Des 2026: "tampilin stoknya aja")."""
    sp = DATA['provinsi'][r['prov']]['stok_provinsi'] or {}
    n = sum(k['baru'][b] for k in r['kab']) + (sp.get(b) if isinstance(sp.get(b), int) else 0)
    return f'<td class="br"><b>{ribu(n)}</b></td>'


def fig_pulau(rp, slug, W_peta):
    prov = [r['prov'] for r in rp['prov']]
    svg = peta_banyak(prov, W_peta - 20, 520)
    j, v = rp['utama']
    t0 = rp['top'][0]
    kpi = (f'<div class="kpi"><div class="kt"><span>Kejadian per tahun, {rp["n_kab"]} kab/kota</span><b>{kej(rp["tot"])}</b></div>'
           f'<div class="kt"><span>Bencana terbanyak</span><b class="sm">{bd.ik(bd.IKON_JENIS[j])}{JENIS[j]}</b><em>{kej(v)} kejadian per tahun</em></div>'
           f'<div class="kt"><span>Paling sering</span><b class="sm">{ESC(bd.pendek(t0["nama"]))}</b><em>{ESC(t0["prov"])}, {kej(t0["total"])} kejadian per tahun</em></div></div>')
    kepala = ('<tr><th class="pv">Provinsi</th><th>Kab/<br>kota</th><th>Kejadian<br>per tahun</th><th class="tx">Bencana utama</th>'
              '<th class="tx">Kab/kota paling sering</th>'
              + ''.join(f'<th class="brh">{bd.ik("i-" + ic, "ikk")}{nm.split()[0]}</th>' for b, nm, ic in BARANG) + '</tr>')
    n = len(rp['prov'])
    tinggi = min(64, 300 / n)
    rows = ''.join(
        f'<tr style="height:{tinggi:.0f}px"><td class="pv">{ESC(r["prov"])}</td><td class="c">{len(r["kab"])}</td><td class="c b">{kej(r["tot"])}</td>'
        f'<td class="tx">{bd.ik(bd.IKON_JENIS[r["utama"][0]], "ikk")}{JENIS[r["utama"][0]]}</td>'
        f'<td class="tx">{ESC(bd.pendek(r["top"]["nama"]))}</td>' + ''.join(sel_barang(r, b) for b, _, _ in BARANG) + '</tr>'
        for r in rp['prov'])
    chip = ''.join(f'<div class="cp"><span class="no">{i}</span><div><b>{ESC(bd.pendek(k["nama"]))}</b><span>{ESC(k["prov"])}</span></div>'
                   f'<em>{kej(k["total"])}</em></div>' for i, k in enumerate(rp['top'], 1))
    return (f'<div class="fig" id="g-pulau-{slug}" style="width:1500px;height:690px"><div class="pu" style="grid-template-columns:{W_peta}px minmax(0,1fr)">'
            f'<div class="kiri"><div class="jdl">Tingkat keseringan bencana per kab/kota<span>Garis tebal = batas provinsi</span></div>'
            f'<div class="mp">{svg}</div>{legenda()}</div>'
            f'<div class="kanan">{kpi}<table class="tp">{kepala}{rows}</table>'
            '<div class="kakitb"><span class="lgk">Velbed sampai pompa = jumlah unit di provinsi, termasuk stok BPBD provinsi</span></div>'
            f'<div class="tops"><div class="tph">Kab/kota paling sering dilanda bencana di {ESC(rp["nama"])}<span>kejadian per tahun</span></div>'
            f'<div class="cps">{chip}</div></div></div></div></div>')


# ---------------- slide nasional ----------------
def fig_nasional(pulau):
    provs = [r['prov'] for p in pulau for r in p['prov']]
    svg = peta_banyak(provs, 1480, 285, label=False, jarang=1.2, garis_kab=0.35)
    sp = DATA['stok_provinsi_semua']
    tot = {b: sum(k['baru'][b] for v in DATA['provinsi'].values() for k in v['kab']) + sum(x[b] for x in sp.values() if isinstance(x[b], int))
           for b, _, _ in BARANG}
    n_kab = sum(p['n_kab'] for p in pulau)
    ht = n_kab + len(sp) + HT_BNPB
    naik = {b: sum(r['naik'][b] for p in pulau for r in p['prov']) for b, _, _ in BARANG}
    turun = {b: sum(r['turun'][b] for p in pulau for r in p['prov']) for b, _, _ in BARANG}
    tile = ''.join(f'<div class="nt"><div class="ih">{bd.ik("i-" + ic)}<b>{nm}</b></div><b class="tv">{ribu(tot[b])}</b>'
                   '</div>' for b, nm, ic in BARANG)
    tile += (f'<div class="nt"><div class="ih">{bd.ik("i-ht")}<b>HT</b></div><b class="tv">{ribu(ht)}</b>'
             '</div>')
    rows = ''.join(f'<tr><td class="pv">{ESC(p["nama"])}</td><td class="c">{len(p["prov"])}</td><td class="c">{p["n_kab"]}</td>'
                   f'<td class="c b">{kej(p["tot"])}</td><td class="tx">{bd.ik(bd.IKON_JENIS[p["utama"][0]], "ikk")}{JENIS[p["utama"][0]]}</td>'
                   f'<td class="tx">{ESC(bd.pendek(p["top"][0]["nama"]))}, {ESC(p["top"][0]["prov"])}</td></tr>' for p in pulau)
    tabel = ('<table class="tp tn"><tr><th class="pv">Pulau</th><th>Provinsi</th><th>Kab/kota</th><th>Kejadian<br>per tahun</th>'
             f'<th class="tx">Bencana utama</th><th class="tx">Kab/kota paling sering</th></tr>{rows}</table>')
    return (f'<div class="fig" id="g-nasional" style="width:1500px;height:690px"><div class="na">'
            f'<div class="kiri np"><div class="mp">{svg}</div>{legenda()}</div>'
            f'<div class="bawah"><div class="nts">{tile}<div class="ntk"><span class="lgk">Jumlah unit nasional, termasuk stok BPBD provinsi; HT termasuk BNPB</span></div></div>'
            f'{tabel}</div></div></div>'), {'tot': tot, 'ht': ht, 'n_kab': n_kab}


CSS2 = '''
.pu{display:grid;grid-template-rows:minmax(0,1fr);gap:20px;height:100%}
.pu .kiri,.na .kiri{background:var(--tint);border-radius:16px;padding:14px 10px 10px;display:flex;flex-direction:column}
.lbp{font-family:Roboto;font-size:13px;font-weight:700;fill:#051C2C;paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round}
.sw.nd{background:#F1F3F6;border:1px solid #AEBBCB}
.tp{width:100%;border-collapse:separate;border-spacing:0;font-size:15px}
.tp th{background:var(--navy);color:#fff;font-size:13px;font-weight:700;padding:6px 6px;white-space:nowrap;text-align:center;line-height:1.15}
.tp th:first-child{border-radius:8px 0 0 8px;text-align:left;padding-left:12px}.tp th:last-child{border-radius:0 8px 8px 0}
.tp th.tx{text-align:left}
.tp td{border-bottom:1px solid var(--garis);padding:2px 6px}
.tp td.pv{font-weight:700;color:var(--navy);padding-left:12px;line-height:1.15;white-space:nowrap}
.tp td.c{text-align:center}.tp td.b{font-weight:700;font-size:17px}
.tp td.tx{line-height:1.2;white-space:nowrap;font-size:14.5px}.tp td.tx svg{width:16px;height:16px;vertical-align:-3px;margin-right:6px;color:var(--teks2)}
.tp td.br{text-align:center;white-space:nowrap;width:76px}.tp td.br b{font-size:17px;color:var(--navy)}
.up,.dn{display:inline-block;min-width:26px;border-radius:6px;padding:2px 5px;font-weight:700;font-size:14.5px;margin:0 2px}
.up{background:var(--tambah);color:var(--tambah-k)}.dn{background:var(--kurang);color:var(--kurang-k)}
.up.nol,.dn.nol{background:transparent;color:var(--teks3);font-weight:400}
.kakitb{display:flex;gap:18px;justify-content:center;margin-top:2px}
.tops{flex:1;display:flex;flex-direction:column;gap:6px;min-height:0;border:1.5px solid var(--garis);border-radius:14px;padding:10px 14px}
.tph{font-weight:700;color:var(--navy);font-size:15.5px;display:flex;justify-content:space-between}
.tph span{font-weight:400;font-size:13px;color:var(--teks3);text-transform:uppercase;letter-spacing:.04em}
.cps{flex:1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-rows:1fr;gap:8px 16px;align-items:center}
.cp{display:grid;grid-template-columns:26px minmax(0,1fr) auto;gap:9px;align-items:center}
.cp b{display:block;font-size:14.5px;line-height:1.1}.cp div span{display:block;font-size:12.5px;color:var(--teks3)}
.cp em{font-style:normal;font-weight:700;font-size:17px;color:var(--navy)}
.na{display:flex;flex-direction:column;gap:12px;height:100%}
.na .np{flex:none;height:355px;padding-bottom:6px}
.na .bawah{flex:1;display:grid;grid-template-columns:600px minmax(0,1fr);gap:18px;min-height:0}
.nts{display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:1fr 1fr auto;gap:8px}
.nt{background:var(--tint);border-radius:12px;padding:5px 12px;display:flex;flex-direction:column;justify-content:center;gap:2px}
.nt .tv{font-size:34px;color:var(--navy);line-height:1.05}
.nt .ud{display:flex;gap:4px}.nt .ud .up,.nt .ud .dn{font-size:13px;min-width:30px;text-align:center}
.nt .pn{font-size:12.5px;color:var(--teks3)}
.ntk{grid-column:1/-1;display:flex;gap:14px;justify-content:center;align-items:center;flex-wrap:wrap}
.tn td{height:36px}.pu .kt em{white-space:nowrap;font-size:14px}
'''


def main():
    pulau = [ringkas_pulau(n, ps) for n, ps in bd.PULAU]
    ikon_bencana = (bd.SKILL / 'assets/proyek-hidromet-basah-301126/gambar/_ikon.html').read_text(encoding='utf-8')
    css = bd.CSS + CSS2
    for k, v in (('FR', 'Regular'), ('FM', 'Medium'), ('FB', 'Bold')):
        css = css.replace('{' + k + '}', bd.uri(bd.SKILL / f'assets/fonts/Roboto-{v}.ttf', 'font/ttf'))
    fn, mn = fig_nasional(pulau)
    figs = [fn]
    W_PETA = {'Sumatra': 520, 'Jawa': 620, 'Kalimantan': 520, 'Sulawesi': 500, 'Maluku': 460, 'Papua': 560, 'Bali dan Nusa Tenggara': 500}
    for p in pulau:
        figs.append(fig_pulau(p, re.sub(r'[^a-z]+', '-', p['nama'].lower()).strip('-'), W_PETA.get(p['nama'], 540)))
    (AKAR / 'gambar' / 'ringkas.html').write_text(
        f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Rendis Kemhan per pulau</title><style>{css}</style></head>'
        f'<body><svg width="0" height="0" style="position:absolute">{ikon_bencana}{bd.IKON_BARANG}</svg>{"".join(figs)}</body></html>', encoding='utf-8')

    # angka bertoken dan kredit digabung dengan milik deck per provinsi (berkas bersama di folder ini)
    ap = AKAR / 'data' / 'angka.json'
    angka = json.loads(ap.read_text(encoding='utf-8'))['angka'] if ap.exists() else {}
    S_DIBI = 'DIBI BNPB, 2016 sampai 23 Oktober 2026'
    S_LOG = 'BNPB, Lampiran Rendis Kemhan, 1 Desember 2026'

    def A(k, v, sat, sumber):
        angka[k] = {'nilai': v, 'satuan': sat, 'pustaka': 'dibi', 'sumber': sumber, 'keyakinan': 'resmi', 'tanggal_data': '2026-10-23'}
        return '{{angka:%s}}' % k

    KR = 'Foto: BNPB, pemuatan bantuan ke pesawat TNI AU untuk Sumatera Barat, November 2025'
    slide = [{'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.9, 'foto': 'foto/logistik-sumbar.jpg', 'kredit': KR,
              'kota': 'Jakarta', 'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)',
                                             'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
              'tanpa_kepada': 'pemilik 1 Des 2026: lampiran dokumen, bukan paparan kepada pihak tertentu'},
             {'jenis': 'daftar-isi'}]
    slide.append({'jenis': 'bebas', 'jenis_slide': 'peta', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'seri': 'pulau',
                  'pesan': 'Ringkasan nasional keseringan bencana dan peralatan',
                  'judul': 'Ringkasan Nasional Keseringan Bencana dan Peralatan',
                  'keterangan': f'Velbed {A("nas.velbed", mn["tot"]["Velbed"], "unit", S_LOG)} unit dan perahu {A("nas.perahu", mn["tot"]["Perahu"], "unit", S_LOG)} '
                                f'unit dibagi ke {A("nas.kab", mn["n_kab"], "kab/kota", S_LOG)} kab/kota dan stok BPBD provinsi.',
                  'sumber': f'{S_LOG}; {S_DIBI}; batas wilayah Kemendagri',
                  'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-nasional.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})
    for p in pulau:
        slug = re.sub(r'[^a-z]+', '-', p['nama'].lower()).strip('-')
        slide.append({'jenis': 'bebas', 'jenis_slide': 'peta', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'seri': 'pulau',
                      'pesan': f'{p["nama"]}: keseringan bencana dan perubahan peralatan per provinsi',
                      'judul': f'Keseringan Bencana dan Peralatan di {{{{tempat:{p["nama"]}}}}}',
                      'keterangan': f'Rata-rata {A("pulau." + slug + ".tot", int(p["tot"] + 0.5), "kejadian per tahun", S_DIBI)} kejadian bencana per tahun di '
                                    f'{A("pulau." + slug + ".kab", p["n_kab"], "kab/kota", S_DIBI)} kab/kota, '
                                    f'{A("pulau." + slug + ".prov", len(p["prov"]), "provinsi", S_DIBI)} provinsi.',
                      'sumber': f'{S_DIBI}; {S_LOG}; batas wilayah Kemendagri',
                      'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/g-pulau-{slug}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})
    slide.append({'jenis': 'penutup', 'foto': 'foto/logistik-sumbar.jpg', 'kredit': KR,
                  'laporan': 'Distribusi peralatan penanggulangan bencana per pulau menurut keseringan bencana, lampiran Rendis Kemhan'})
    ap.parent.mkdir(exist_ok=True)
    ap.write_text(json.dumps({'angka': angka}, ensure_ascii=False, indent=1), encoding='utf-8')
    kp = AKAR / 'kredit.json'
    kredit = json.loads(kp.read_text(encoding='utf-8')) if kp.exists() else {}
    kredit['foto/logistik-sumbar.jpg'] = KR
    kredit['foto/g-nasional.png'] = 'Grafis: BNPB'
    for p in pulau:
        kredit[f'foto/g-pulau-{re.sub(r"[^a-z]+", "-", p["nama"].lower()).strip("-")}.png'] = 'Grafis: BNPB'
    kp.write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
    bagian = [{'judul': 'Ringkasan Nasional', 'label': 'Nasional', 'halaman_tetap': [3]}] + \
             [{'judul': p['nama'], 'label': p['nama'], 'halaman_tetap': [4 + i]} for i, p in enumerate(pulau)]
    spek = {'_catatan': 'Dibangun dari bangun_ringkas.py.',
            'pesan_kunci': 'Peralatan dibagi ulang di dalam provinsi menurut keseringan bencana; total provinsi tetap.',
            'judul_dokumen': 'Distribusi Peralatan Penanggulangan Bencana per Pulau',
            'subjek_dokumen': 'Ringkasan visual Lampiran Rendis Kemhan per pulau',
            'tanpa_alur': 'pemilik 1 Des 2026: lampiran visual ringkas per pulau, tanpa ringkasan dan rekomendasi',
            'format': 'kajian', 'kajian': 'rendis_pulau', 'tanggal': '2026-12-01', 'cut_off': False, 'bagian': bagian, 'slide': slide}
    tp = AKAR / 'tema.json'
    tema = json.loads(tp.read_text(encoding='utf-8'))
    tema['kajian']['rendis_pulau'] = dict(tema['kajian']['rendis'], subjudul='Lampiran Rendis Kemhan per pulau',
                                          judul_pendek='Distribusi Peralatan per Pulau',
                                          nama_berkas='Distribusi Peralatan Rendis Kemhan per Pulau {DDMMYY}')
    tp.write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')
    (AKAR / 'spek' / 'ringkas.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
    print('pulau', [p['nama'] for p in pulau], 'slide', len(slide), 'total', mn['tot'], 'HT', mn['ht'])


if __name__ == '__main__':
    main()
