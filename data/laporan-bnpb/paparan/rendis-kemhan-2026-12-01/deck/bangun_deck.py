"""Deck visualisasi Lampiran Rendis Kemhan per provinsi: peta keseringan bencana, peringkat, dan perubahan peralatan.

Dua slide per provinsi:
  1. Peta kab/kota menurut tingkat keseringan bencana (nomor = peringkat keseringan di provinsi) dan peringkat teratas
     menurut dasar pembagian tiap peralatan (semua bencana, banjir dan perairan, karhutla).
  2. Peralatan per kab/kota: angka baru, angka semula, dan perubahannya (biru ditambah, merah dikurangi).

Data: data_deck.json (ditulis ../bangun_rendis.py, satu sumber dengan Excel). Batas kab/kota: public/geo/kabupaten/<kode>.json.
Jalankan:  py -3.14 bangun_deck.py [Aceh "Sumatera Utara" ...]   lalu  node gambar/render.mjs   lalu deck.py (lihat b.sh).
"""
import base64, html, json, math, re, sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent
REPO = AKAR.parents[4]
SKILL = Path.home() / '.claude/skills/ppt-konsultan/bnpb'
DATA = json.loads((AKAR / 'data_deck.json').read_text(encoding='utf-8'))
# pembagian bagian deck per pulau (pemilik 1 Des 2026), urutan sesuai permintaan
PULAU = [('Sumatra', ['Aceh', 'Sumatera Utara', 'Sumatera Barat', 'Riau', 'Jambi', 'Sumatera Selatan', 'Bengkulu', 'Lampung',
                      'Kepulauan Bangka Belitung', 'Kepulauan Riau']),
         ('Jawa', ['DKI Jakarta', 'Jawa Barat', 'Jawa Tengah', 'D.I. Yogyakarta', 'Jawa Timur', 'Banten']),
         ('Kalimantan', ['Kalimantan Barat', 'Kalimantan Tengah', 'Kalimantan Selatan', 'Kalimantan Timur', 'Kalimantan Utara']),
         ('Sulawesi', ['Sulawesi Utara', 'Sulawesi Tengah', 'Sulawesi Selatan', 'Sulawesi Tenggara', 'Gorontalo', 'Sulawesi Barat']),
         ('Maluku', ['Maluku', 'Maluku Utara']),
         ('Papua', ['Papua', 'Papua Barat', 'Papua Selatan', 'Papua Tengah', 'Papua Pegunungan', 'Papua Barat Daya']),
         ('Bali dan Nusa Tenggara', ['Bali', 'Nusa Tenggara Barat', 'Nusa Tenggara Timur'])]
PILIH = set(sys.argv[1:])
# DKI Jakarta tidak punya baris kab/kota di Excel (hanya baris provinsi), jadi tidak punya slide
PULAU = [(n, [p for p in ps if p in DATA['provinsi'] and (not PILIH or p in PILIH)]) for n, ps in PULAU]
PULAU = [(n, ps) for n, ps in PULAU if ps]
PROVINSI = [p for _, ps in PULAU for p in ps]

KODE_PROV = {'Aceh': '11', 'Sumatera Utara': '12', 'Sumatera Barat': '13', 'Riau': '14', 'Jambi': '15', 'Sumatera Selatan': '16',
             'Bengkulu': '17', 'Lampung': '18', 'Kepulauan Bangka Belitung': '19', 'Kepulauan Riau': '21', 'DKI Jakarta': '31',
             'Jawa Barat': '32', 'Jawa Tengah': '33', 'D.I. Yogyakarta': '34', 'Jawa Timur': '35', 'Banten': '36', 'Bali': '51',
             'Nusa Tenggara Barat': '52', 'Nusa Tenggara Timur': '53', 'Kalimantan Barat': '61', 'Kalimantan Tengah': '62',
             'Kalimantan Selatan': '63', 'Kalimantan Timur': '64', 'Kalimantan Utara': '65', 'Sulawesi Utara': '71',
             'Sulawesi Tengah': '72', 'Sulawesi Selatan': '73', 'Sulawesi Tenggara': '74', 'Gorontalo': '75', 'Sulawesi Barat': '76',
             'Maluku': '81', 'Maluku Utara': '82', 'Papua': '91', 'Papua Barat': '92', 'Papua Selatan': '93', 'Papua Tengah': '94',
             'Papua Pegunungan': '95', 'Papua Barat Daya': '96'}

BARANG = [('Velbed', 'Velbed', 'bed'), ('Genset', 'Genset', 'zap'), ('Tenda Pleton', 'Tenda pleton', 'tent'),
          ('Perahu', 'Perahu', 'boat'), ('Pompa Karhutla', 'Pompa karhutla', 'drop')]
JENIS = DATA['jenis']
AIR = set(DATA['air'])
KEL = {'banjir': 'basah', 'banjir_bandang': 'basah', 'banjir_longsor': 'basah', 'longsor': 'basah', 'cuaca_ekstrem': 'basah',
       'gelombang_abrasi': 'basah', 'rob': 'basah', 'kekeringan': 'kering', 'karhutla': 'api', 'gempa': 'geologi',
       'tsunami': 'geologi', 'gempa_tsunami': 'geologi', 'gunungapi': 'geologi'}
IKON_JENIS = {'banjir': 'i-banjir', 'banjir_bandang': 'i-banjir', 'banjir_longsor': 'i-longsor', 'longsor': 'i-longsor',
              'cuaca_ekstrem': 'i-angin', 'gelombang_abrasi': 'i-pantai', 'rob': 'i-pantai', 'kekeringan': 'i-kering',
              'karhutla': 'i-api', 'gempa': 'i-gempa', 'tsunami': 'i-pantai', 'gempa_tsunami': 'i-gempa', 'gunungapi': 'i-gunung'}
ESC = html.escape


def uri(p, t):
    return f'data:{t};base64,' + base64.b64encode(Path(p).read_bytes()).decode()


def kej(x):
    """Kejadian per tahun dibulatkan; di bawah 1 ditulis '< 1' (pemilik 1 Des 2026)."""
    return '&lt;&nbsp;1' if x < 1 else str(int(x + 0.5))


def pendek(nama):
    return re.sub(r'^Kabupaten ', '', nama)


# ejaan nama di Excel lawan berkas batas wilayah
ALIAS_GEO = {'kotapadangsidimpuan': 'kotapadangsidempuan', 'pangkajenedankepulauan': 'pangkajenekepulauan'}


def kunci(s):
    s = s.lower().replace('kabupaten ', '')
    return re.sub(r'[^a-z]', '', s)


# ---------------- peta ----------------
def cincin(geom):
    if geom['type'] == 'Polygon':
        return [geom['coordinates']]
    return geom['coordinates']


def peta_svg(prov, kab, W, H):
    g = json.loads((REPO / f'public/geo/kabupaten/{KODE_PROV[prov]}.json').read_text(encoding='utf-8'))
    fitur = {kunci(f['properties']['kab']): f for f in g['features']}
    for a, b in ALIAS_GEO.items():
        if b in fitur:
            fitur.setdefault(a, fitur[b])
    # batas gambar dari daratan utama tiap kab/kota (poligon terbesarnya), supaya pulau kecil yang jauh (Bawean, Masalembu,
    # Kangean) tidak menciutkan peta; pulau di luar batas terpotong tepi gambar
    def luas(r):
        return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
    xs, ys = [], []
    for f in g['features']:
        utama = max((poly[0] for poly in cincin(f['geometry'])), key=luas)
        for x, y in utama:
            xs.append(x); ys.append(y)
    lat0 = (min(ys) + max(ys)) / 2
    cx = math.cos(math.radians(lat0))
    pad = 14
    sk = min((W - 2 * pad) / ((max(xs) - min(xs)) * cx), (H - 2 * pad) / (max(ys) - min(ys)))
    ox = (W - (max(xs) - min(xs)) * cx * sk) / 2
    oy = (H - (max(ys) - min(ys)) * sk) / 2
    P = lambda x, y: (ox + (x - min(xs)) * cx * sk, oy + (max(ys) - y) * sk)
    out, label = [], []
    WARNA = {'tinggi': '#4F6A88', 'sedang': '#AEBBCB', 'rendah': '#DCE3EB'}
    for k in kab:
        f = fitur.get(kunci(k['nama']))
        if not f:
            raise SystemExit(f'batas tidak ketemu: {k["nama"]}')
        d, terbesar, luas_maks = [], None, -1
        for poly in cincin(f['geometry']):
            for ring in poly:
                pts = [P(x, y) for x, y in ring]
                d.append('M' + 'L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + 'Z')
            pts = [P(x, y) for x, y in poly[0]]
            a = sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts))) / 2
            if abs(a) > luas_maks:
                luas_maks, terbesar = abs(a), (pts, a)
        pts, a = terbesar
        if abs(a) < 1e-6:
            c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        else:
            c = (sum((pts[i][0] + pts[i - 1][0]) * (pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1]) for i in range(len(pts))) / (6 * -a),
                 sum((pts[i][1] + pts[i - 1][1]) * (pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1]) for i in range(len(pts))) / (6 * -a))
        out.append(f'<path d="{"".join(d)}" fill="{WARNA[k["tingkat"]]}" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/>')
        label.append([c[0], c[1], c[0], c[1], k])
    # geser label yang bertumpuk; garis penunjuk bila bergeser jauh
    R = 13
    for _ in range(200):
        gerak = False
        for i in range(len(label)):
            for j in range(i + 1, len(label)):
                dx, dy = label[j][0] - label[i][0], label[j][1] - label[i][1]
                jarak = math.hypot(dx, dy)
                if jarak < 2 * R + 3:
                    if jarak < 1e-3:
                        dx, dy, jarak = 1, 0, 1
                    dorong = (2 * R + 3 - jarak) / 2
                    label[i][0] -= dx / jarak * dorong; label[i][1] -= dy / jarak * dorong
                    label[j][0] += dx / jarak * dorong; label[j][1] += dy / jarak * dorong
                    gerak = True
        for l in label:
            l[0] = min(max(l[0], R + 2), W - R - 2); l[1] = min(max(l[1], R + 2), H - R - 2)
        if not gerak:
            break
    for x, y, x0, y0, k in label:
        if math.hypot(x - x0, y - y0) > 6:
            out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#24384F" stroke-width="1.2"/>'
                       f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.2" fill="#24384F"/>')
        isi, tulis = '#051C2C', '#fff'  # satu warna bulatan; warna wilayah saja yang membawa arti tingkat
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="{isi}" stroke="{tulis}" stroke-width="1.6"/>'
                   f'<text x="{x:.1f}" y="{y + 4.6:.1f}" text-anchor="middle" font-size="13.5" font-weight="700" fill="{tulis}">{k["no"]}</text>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(out)}</svg>'


# ---------------- ikon barang (garis, gaya sama dengan ikon bencana) ----------------
IKON_BARANG = '''
<symbol id="i-bed" viewBox="0 0 24 24"><path d="M2 5v14M2 9h17a3 3 0 0 1 3 3v7M2 15h20M6 9v6"/><circle cx="6.5" cy="7" r="0"/></symbol>
<symbol id="i-zap" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></symbol>
<symbol id="i-tent" viewBox="0 0 24 24"><path d="M3.5 21 12 4l8.5 17M2 21h20M12 4v0M9 21l3-6 3 6"/></symbol>
<symbol id="i-boat" viewBox="0 0 24 24"><path d="M3 16h18l-2.5 4h-13z"/><path d="M12 3v13M12 4l6 9h-6"/></symbol>
<symbol id="i-drop" viewBox="0 0 24 24"><path d="M12 3c3.5 4.2 6 7.4 6 10.5a6 6 0 0 1-12 0C6 10.4 8.5 7.2 12 3z"/><path d="M9.5 14a2.5 2.5 0 0 0 2.5 2.5"/></symbol>
<symbol id="i-ht" viewBox="0 0 24 24"><rect x="7" y="7" width="10" height="15" rx="2"/><path d="M10 7V2M10 12h4M10 16h4"/></symbol>
'''


def ik(nama, cls='ik'):
    return f'<svg class="{cls}"><use href="#{nama}"/></svg>'


# ---------------- olah data per provinsi ----------------
def siapkan(prov):
    p = DATA['provinsi'][prov]
    kab = [dict(k) for k in p['kab']]
    for k in kab:
        e = k['kejadian']
        k['total'] = sum(e.values())
        k['air'] = sum(v for j, v in e.items() if j in AIR)
        k['karhutla'] = e.get('karhutla', 0.0)
    kab.sort(key=lambda k: -k['total'])
    for i, k in enumerate(kab, 1):
        k['no'] = i
    prov_jenis = {}
    for k in kab:
        for j, v in k['kejadian'].items():
            prov_jenis[j] = prov_jenis.get(j, 0) + v
    return p, kab, sorted(prov_jenis.items(), key=lambda x: -x[1])


def badge_tingkat(t):
    return f'<span class="tk {t}">{t.capitalize()}</span>'


def kartu_peringkat(judul, dasar, ikon, kelas, kab, kunci_v, n=9):
    baris = sorted(kab, key=lambda k: -k[kunci_v])[:n]
    maks = max((k[kunci_v] for k in baris), default=1) or 1
    isi = []
    for k in baris:
        v = k[kunci_v]
        if v / 1 < 0.05:
            continue
        isi.append(f'<div class="rr"><span class="no">{k["no"]}</span><span class="nm{' pjg2' if len(pendek(k['nama'])) > 22 else (' pjg' if len(pendek(k['nama'])) > 15 else '')}">{ESC(pendek(k["nama"]))}</span>'
                   f'<span class="bar"><i style="width:{max(4, 100 * v / maks):.0f}%"></i></span><span class="v">{kej(v)}</span></div>')
    if not isi:
        isi.append('<div class="kosong">Tidak ada kejadian tercatat</div>')
    return (f'<div class="kp {kelas}"><div class="kh">{ik(ikon)}<div><b>{judul}</b><span>{dasar}</span></div></div>'
            f'<div class="kl"><div class="kc"><span>Kab/kota</span><span>Kejadian per tahun</span></div>{"".join(isi)}</div></div>')


def kartu_jenis(j, v_prov, kab, n):
    """Satu kartu per jenis bencana: total provinsi dan n kab/kota teratas."""
    baris = [k for k in sorted(kab, key=lambda k: -k['j_' + j]) if k['j_' + j] >= 0.05][:n]
    isi = ''.join(f'<div class="rr rj"><span class="no">{k["no"]}</span><span class="nm{' pjg2' if len(pendek(k['nama'])) > 22 else (' pjg' if len(pendek(k['nama'])) > 15 else '')}">'
                  f'{ESC(pendek(k["nama"]))}</span><span class="v">{kej(k["j_" + j])}</span></div>' for k in baris)
    return (f'<div class="kp {KEL[j]}"><div class="kh">{ik(IKON_JENIS[j])}<div><b>{JENIS[j]}</b><span>{kej(v_prov)} kejadian per tahun</span></div></div>'
            f'<div class="kl">{isi}</div></div>')


GRUP = [('basah', 'Hidrometeorologi basah', 'i-banjir',
         ['banjir', 'banjir_bandang', 'banjir_longsor', 'longsor', 'cuaca_ekstrem', 'gelombang_abrasi', 'rob']),
        ('kering', 'Hidrometeorologi kering', 'i-kering', ['kekeringan', 'karhutla']),
        ('geologi', 'Geologi dan vulkanologi', 'i-gempa', ['gempa', 'tsunami', 'gempa_tsunami', 'gunungapi'])]


DASAR = {'basah': 'velbed, genset, tenda pleton, dan perahu (banjir, rob, gelombang ekstrem)',
         'kering': 'velbed, genset, tenda pleton, dan pompa karhutla (karhutla)',
         'geologi': 'velbed, genset, dan tenda pleton'}


def kartu_grup(g, kab, pjd, n=8):
    kunci_g, nama, ikon, anggota = g
    total = sum(pjd.get(j, 0) for j in anggota)
    pil = ''.join(f'<span class="pl">{ik(IKON_JENIS[j])}{JENIS[j]} <b>{kej(pjd[j])}</b>'
                  '</span>'
                  for j in sorted(anggota, key=lambda j: -pjd.get(j, 0)) if pjd.get(j, 0) >= 0.05)
    nilai = {id(k): sum(k['kejadian'].get(j, 0) for j in anggota) for k in kab}
    baris = [k for k in sorted(kab, key=lambda k: -nilai[id(k)]) if nilai[id(k)] >= 0.05][:n]
    if baris:
        maks = nilai[id(baris[0])]
        isi = ''.join(f'<div class="rr"><span class="no">{k["no"]}</span><span class="nm{' pjg2' if len(pendek(k['nama'])) > 22 else (' pjg' if len(pendek(k['nama'])) > 15 else '')}">'
                      f'{ESC(pendek(k["nama"]))}</span><span class="bar"><i style="width:{max(5, 100 * nilai[id(k)] / maks):.0f}%"></i></span>'
                      f'<span class="v">{kej(nilai[id(k)])}</span></div>' for k in baris)
    else:
        isi = '<div class="kosong">Tidak ada kejadian tercatat</div>'
    return (f'<div class="kp {kunci_g}"><div class="kh">{ik(ikon)}<div><b>{nama}</b><span>{kej(total)} kejadian per tahun</span></div></div>'
            f'<div class="kl"><div class="kc"><span>Kab/kota teratas</span><span>Per tahun</span></div>{isi}</div></div>')


def tabel_grup(kab, pjd, n=3):
    """Satu tabel dikelompokkan per klasifikasi BNPB: baris kepala klasifikasi, lalu satu baris per jenis bencana."""
    rows = []
    for kunci_g, nama, ikon, anggota in GRUP:
        total = sum(pjd.get(j, 0) for j in anggota)
        ada = [j for j in sorted(anggota, key=lambda j: -pjd.get(j, 0)) if pjd.get(j, 0) >= 0.05]
        rows.append(f'<tr class="gk {kunci_g}"><td colspan="2">{ik(ikon)}<b>{nama}</b></td><td class="v">{kej(total)}</td>'
                    f'<td class="kk">{"" if ada else "Tidak ada kejadian tercatat"}</td></tr>')
        for j in ada:
            atas = [k for k in sorted(kab, key=lambda k: -k['kejadian'].get(j, 0)) if k['kejadian'].get(j, 0) >= 0.05][:n]
            chip = ''.join(f'<span class="ch"><span class="no">{k["no"]}</span>{ESC(pendek(k["nama"]))}<b>{kej(k["kejadian"][j])}</b></span>' for k in atas)
            rows.append(f'<tr class="gj {kunci_g}"><td class="ij">{ik(IKON_JENIS[j])}</td><td class="nj">{JENIS[j]}</td>'
                        f'<td class="v">{kej(pjd[j])}</td><td class="kk">{chip}</td></tr>')
    return ('<div class="tg-wrap"><table class="tgp"><tr><th colspan="2">Klasifikasi dan jenis bencana</th><th>Kejadian per tahun</th>'
            f'<th class="kk">Kab/kota terbanyak (kejadian per tahun)</th></tr>{"".join(rows)}</table></div>')


def fig_peta(prov, slug):
    p, kab, pj = siapkan(prov)
    n = {t: sum(1 for k in kab if k['tingkat'] == t) for t in ('tinggi', 'sedang', 'rendah')}
    tot = sum(k['total'] for k in kab)
    j1, v1 = pj[0]
    top = kab[0]
    svg = peta_svg(prov, kab, 540, 560)
    leg = ''.join(f'<span class="lg"><i class="sw {t}"></i>{t.capitalize()} <b>{n[t]}</b></span>' for t in ('tinggi', 'sedang', 'rendah'))
    kpi = (f'<div class="kpi"><div class="kt"><span>Kejadian per tahun, semua kab/kota</span><b>{kej(tot)}</b></div>'
           f'<div class="kt"><span>Bencana terbanyak</span><b class="sm">{ik(IKON_JENIS[j1])}{JENIS[j1]}</b><em>{kej(v1)} kejadian per tahun</em></div>'
           f'<div class="kt"><span>Paling sering</span><b class="sm"><span class="no">{top["no"]}</span>{ESC(pendek(top["nama"]))}</b><em>{kej(top["total"])} kejadian per tahun</em></div></div>')
    # dikelompokkan seperti BNPB (pemilik 1 Des 2026): hidrometeorologi basah, hidrometeorologi kering, geologi dan vulkanologi
    pjd = dict(pj)
    kartu = ''.join(kartu_grup(g, kab, pjd) for g in GRUP)
    kartu = (f'<div class="kartu" style="grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:minmax(0,1fr)">{kartu}</div>'
             f'<div class="dasar2"><b>Dasar pembagian</b><span>{ik("i-bed")}Velbed, genset, tenda pleton: semua bencana</span>'
             f'<span>{ik("i-boat")}Perahu: banjir dan perairan</span><span>{ik("i-drop")}Pompa karhutla: karhutla</span></div>')
    return (f'<div class="fig" id="g-{slug}-peta" style="width:1500px;height:690px"><div class="pk">'
            f'<div class="kiri"><div class="jdl">Tingkat keseringan bencana per kab/kota<span>Nomor = peringkat keseringan di {ESC(prov)}</span></div>'
            f'<div class="mp">{svg}</div><div class="leg">{leg}<span class="lgk">Tingkat dibagi tiga kelompok sama besar di dalam provinsi</span></div></div>'
            f'<div class="kanan">{kpi}{kartu}</div></div></div>'), {
        'tot': tot, 'top': top, 'j1': j1, 'v1': v1, 'kab': kab}


def leg_tingkat(kab):
    n = {t: sum(1 for k in kab if k['tingkat'] == t) for t in ('tinggi', 'sedang', 'rendah')}
    return ''.join(f'<span class="lg"><i class="sw {t}"></i>{t.capitalize()} <b>{n[t]}</b></span>' for t in ('tinggi', 'sedang', 'rendah'))


def sel(lama, baru):
    d = baru - lama
    if d > 0:
        return f'<td class="c t"><b>{baru}</b><em>+{d}</em></td>'
    if d < 0:
        return f'<td class="c k"><b>{baru}</b><em>{d}</em></td>'
    return f'<td class="c"><b>{baru}</b></td>'


def fig_logpal(prov, slug):
    p, kab, pj = siapkan(prov)
    tot, naik, turun = {}, {}, {}
    for b, _, _ in BARANG:
        tot[b] = sum(k['baru'][b] for k in kab)
        naik[b] = sum(1 for k in kab if k['baru'][b] > k['lama'][b])
        turun[b] = sum(1 for k in kab if k['baru'][b] < k['lama'][b])
    sp = p['stok_provinsi'] or {}
    # pita barang: nama dan total saja (pemilik 1 Des 2026: pil ditambah/dikurangi dan keterangan unit "gausah")
    strip = ''.join(f'<div class="it"><div class="ih">{ik("i-" + ic)}<b>{nm}</b></div><b class="tv">{tot[b]}</b></div>' for b, nm, ic in BARANG)
    strip += f'<div class="it"><div class="ih">{ik("i-ht")}<b>HT</b></div><b class="tv">{sum(k["ht"] for k in kab)}</b></div>'
    kepala = ('<tr><th class="nomor">No</th><th class="nm">Kab/kota</th><th>Tingkat</th>'
              + ''.join(f'<th>{ik("i-" + ic, "ikk")}{nm.split()[0]}</th>' for b, nm, ic in BARANG) + '</tr>')
    dua = len(kab) > 18   # provinsi kecil: satu tabel selebar slide supaya tidak menyisakan ruang mati
    h = math.ceil(len(kab) / 2) if dua else len(kab)
    def blok(bag):
        rows = ''.join(f'<tr><td class="nomor"><span class="no">{k["no"]}</span></td><td class="nm{" pjg" if len(pendek(k["nama"])) > 20 else ""}">{ESC(pendek(k["nama"]))}</td>'
                       f'<td>{badge_tingkat(k["tingkat"])}</td>' + ''.join(sel(k['lama'][b], k['baru'][b]) for b, _, _ in BARANG) + '</tr>'
                       for k in bag)
        tinggi = min(46 if dua else (130 if len(kab) <= 10 else 72), 520 / max(1, h))   # tinggi baris ikut jumlah kab/kota (provinsi besar sampai 38)
        kls = ' rapat' if tinggi < 36 else (' longgar' if tinggi > 52 else '')
        return f'<table class="tb{kls}" style="--tr:{tinggi:.1f}px">{kepala}{rows}</table>'
    stok = ', '.join(f'{nm.lower()} {sp.get(b, "-")}' for b, nm, _ in BARANG)
    return (f'<div class="fig" id="g-{slug}-logpal" style="width:1500px;height:690px"><div class="lp">'
            f'<div class="strip">{strip}</div>'
            + (f'<div class="dua">{blok(kab[:h])}{blok(kab[h:])}</div>' if dua else
               (f'<div class="satu kecil"><div class="mpk"><div class="jdl">Lokasi kab/kota<span>Nomor sama dengan tabel</span></div>'
                f'<div class="mp">{peta_svg(prov, kab, 420, 400)}</div><div class="leg">{leg_tingkat(kab)}</div></div>{blok(kab)}</div>'
                if len(kab) <= 10 else f'<div class="satu">{blok(kab)}</div>')) +
            f'<div class="kaki"><span class="lg"><i class="sw t"></i>Ditambah</span><span class="lg"><i class="sw k"></i>Dikurangi</span>'
            f'<span class="lgk">Angka besar = jumlah baru, angka kecil = perubahan dari semula. Urutan menurut peringkat keseringan bencana.'
            f' Stok BPBD Provinsi {ESC(prov)} tetap: {stok}.</span></div></div></div>'), {'naik': naik, 'turun': turun, 'kab': kab}


CSS = '''
@font-face{font-family:Roboto;src:url({FR});font-weight:400}
@font-face{font-family:Roboto;src:url({FM});font-weight:500}
@font-face{font-family:Roboto;src:url({FB});font-weight:700}
:root{--navy:#051C2C;--oranye:#D9600B;--biru:#2F86D1;--teks:#1A1A1A;--teks2:#2E3440;--teks3:#6B7280;--garis:#DCE1E7;
 --tint:#F3F5F8;--pita:#E6EAF0;--basah:#2F86D1;--basah-t:#DCEBF8;--api:#D9600B;--api-t:#FBE7D6;--netral:#4F6A88;--netral-t:#DCE3EB;
 --tambah:#DCEBF8;--tambah-k:#1B5A93;--kurang:#F8DDE0;--kurang-k:#A50D26}
*{box-sizing:border-box}
body{margin:0;background:#fff;font-family:Roboto,sans-serif;color:var(--teks);font-size:18px;line-height:1.3}
.fig{background:#fff;margin-bottom:40px;position:relative;overflow:hidden}
svg.ik{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}
svg.ikk{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-2px;margin-right:5px}
.no{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:var(--navy);color:#fff;font-weight:700;font-size:14px;flex:none}
/* slide peta */
.pk{display:grid;grid-template-columns:560px 1fr;grid-template-rows:minmax(0,1fr);gap:22px;height:100%}
.pk .kiri{background:var(--tint);border-radius:16px;padding:14px 10px 10px;display:flex;flex-direction:column}
.jdl{font-weight:700;font-size:19px;color:var(--navy);padding:0 8px}
.jdl span{display:block;font-weight:400;font-size:14.5px;color:var(--teks3);margin-top:2px}
.mp{flex:1;display:flex;align-items:center;justify-content:center}
.mp text{font-family:Roboto}
.leg{display:flex;gap:16px;align-items:center;justify-content:center;text-align:center;padding:0 8px;font-size:15px;flex-wrap:wrap}.leg .lgk{flex-basis:100%;text-align:center}
.lg{display:inline-flex;align-items:center;gap:7px;font-size:15px;color:var(--teks2)}
.sw{width:18px;height:18px;border-radius:4px;display:inline-block}
.sw.tinggi{background:#4F6A88}.sw.sedang{background:#AEBBCB}.sw.rendah{background:#DCE3EB;border:1px solid #AEBBCB}
.sw.t{background:var(--tambah);border:1px solid #A4CAEE}.sw.k{background:var(--kurang);border:1px solid #EBB3BC}
.lgk{font-size:13.5px;color:var(--teks3)}
.kanan{display:flex;flex-direction:column;gap:16px;min-width:0;min-height:0}
.kpi{display:grid;grid-template-columns:1fr 1.15fr 1.25fr;gap:14px}
.kt{background:var(--navy);color:#fff;border-radius:14px;padding:10px 18px;display:flex;flex-direction:column;justify-content:center;min-height:96px}
.kt span{font-size:14px;opacity:.85}
.kt b{font-size:38px;line-height:1.1;margin-top:2px}
.kt b.sm{font-size:24px;display:flex;align-items:center;gap:10px;margin-top:6px}
.kt b.sm .no{background:#fff;color:var(--navy)}
.kt b.sm svg{width:28px;height:28px;color:#F2A35E}
.kt em{font-style:normal;font-size:15px;opacity:.85;margin-top:4px}
.kartu{flex:1;display:grid;gap:12px;min-height:0}
.kp{border-radius:14px;border:1.5px solid var(--garis);display:flex;flex-direction:column;overflow:hidden;min-height:0}
.kh{display:flex;align-items:center;gap:12px;padding:11px 14px;color:#fff}
.kh svg{width:30px;height:30px;flex:none}
.kh b{display:block;font-size:18px;line-height:1.15}.kh span{display:block;font-size:13.5px;opacity:.9;white-space:nowrap}
.kp.netral .kh,.kp.dasar .kh{background:var(--netral)}.kp.basah .kh{background:var(--basah)}.kp.api .kh{background:var(--api)}.kp.kering .kh{background:#A07A32}.pls{display:flex;flex-wrap:wrap;gap:5px;padding:9px 12px 4px}.pl{display:inline-flex;align-items:center;gap:5px;background:var(--tint);border-radius:99px;padding:3px 10px;font-size:13.5px;color:var(--teks2);white-space:nowrap}.pl svg{width:15px;height:15px}.pl b{color:var(--navy)}.tg2{display:inline-flex;align-items:center;justify-content:center;width:17px;height:17px;border-radius:50%;font-style:normal;font-size:10.5px;font-weight:700;color:#fff;margin-left:2px}.tg2.p{background:#2F86D1}.tg2.k{background:#D9600B}.tg2.v{background:#4F6A88}.dasar2{display:flex;gap:22px;align-items:center;justify-content:center;background:var(--tint);border-radius:12px;padding:8px 14px;font-size:14px;color:var(--teks2)}.dasar2 b{color:var(--navy);font-size:14.5px}.dasar2 span{display:inline-flex;align-items:center;gap:7px;white-space:nowrap}.dasar2 b{white-space:nowrap}.dasar2 svg{width:18px;height:18px;color:var(--navy)}.kp.basah .bar i{background:var(--basah)}.kp.geologi .kh{background:#8A4B2A}.kp.kering .bar i{background:#A07A32}.kp.geologi .bar i{background:#8A4B2A}.kh{position:relative}.kh .tg{position:absolute;right:10px;top:9px;font-style:normal;font-size:11.5px;font-weight:700;background:#fff;color:var(--navy);border-radius:99px;padding:1px 8px}.kh>div{min-width:0}.kh b{font-size:16.5px;line-height:1.12}.dl{flex:1;display:flex;flex-direction:column;justify-content:space-around;gap:6px;padding:8px 14px}.dl div{background:var(--tint);border-radius:10px;padding:6px 12px;display:grid;grid-template-columns:200px 1fr;gap:10px;align-items:center}.dl b{font-size:14.5px;color:var(--navy)}.dl span{font-size:13.5px;color:var(--teks2);line-height:1.25}
.kl{flex:1;padding:8px 14px 12px;display:flex;flex-direction:column;justify-content:space-between;min-height:0}
.kc{display:flex;justify-content:space-between;font-size:12.5px;color:var(--teks3);text-transform:uppercase;letter-spacing:.04em;padding-bottom:2px}
.rr{display:grid;grid-template-columns:26px minmax(0,1fr) 32px 30px;gap:8px;align-items:center}
.rr .nm{font-size:15px;white-space:nowrap}.rr .nm.pjg{font-size:13.5px;letter-spacing:-.01em}.rr .nm.pjg2{font-size:12.5px;white-space:normal;line-height:1.05}.tb td.nm.pjg{white-space:normal;line-height:1.05;font-size:14px}.tb.rapat{font-size:14px}.tb.longgar{font-size:19px}.tb.longgar .c b{font-size:21px}.tb.longgar th{font-size:15.5px}.tb.longgar .tk{font-size:14.5px;padding:3px 14px}.tb.longgar .no{width:30px;height:30px;font-size:15px}.satu{flex:1;min-height:0}.satu.kecil{display:grid;grid-template-columns:440px minmax(0,1fr);gap:18px}.mpk{background:var(--tint);border-radius:14px;display:flex;flex-direction:column;padding:12px 10px}.mpk .mp{flex:1}.tb.rapat .c b{font-size:15px}.tb.rapat .no{width:21px;height:21px;font-size:12px}.rr.rj{grid-template-columns:24px minmax(0,1fr) 34px}
.rr .bar{height:10px;background:var(--tint);border-radius:5px;overflow:hidden}
.rr .bar i{display:block;height:100%;border-radius:5px}
.kp.netral .bar i{background:var(--netral)}.kp.basah .bar i{background:var(--basah)}.kp.api .bar i{background:var(--api)}
.rr .v{font-weight:700;font-size:17px;text-align:right}
.kosong{color:var(--teks3);font-size:15px;padding:10px 0}
.tg-wrap{flex:1;min-height:0;display:flex}.tgp{width:100%;border-collapse:separate;border-spacing:0;font-size:15px;height:100%}.tgp th{background:var(--navy);color:#fff;font-size:13.5px;font-weight:700;padding:7px 10px;text-align:center;white-space:nowrap}.tgp th:first-child{text-align:left;border-radius:8px 0 0 8px}.tgp th:last-child{border-radius:0 8px 8px 0}.tgp th.kk{text-align:left}.tgp td{padding:0 10px;border-bottom:1px solid var(--garis)}.tgp td.v{text-align:center;font-weight:700;font-size:17px;width:120px}.tgp tr.gk td{color:#fff;font-size:16px;border-bottom:0}.tgp tr.gk td b{font-weight:700}.tgp tr.gk svg{width:20px;height:20px;vertical-align:-4px;margin-right:8px}.tgp tr.gk.basah td{background:var(--basah)}.tgp tr.gk.kering td{background:#A07A32}.tgp tr.gk.geologi td{background:#8A4B2A}.tgp tr.gk td.kk{font-size:13.5px}.tgp td.ij{width:38px;text-align:center}.tgp td.ij svg{width:20px;height:20px;vertical-align:-4px}.tgp tr.gj.basah td.ij{color:var(--basah)}.tgp tr.gj.kering td.ij{color:#A07A32}.tgp tr.gj.geologi td.ij{color:#8A4B2A}.tgp td.nj{font-weight:500;white-space:nowrap}.tgp td.kk{white-space:nowrap}.ch{display:inline-flex;align-items:center;gap:6px;margin-right:16px;font-size:14.5px}.ch .no{width:22px;height:22px;font-size:12px}.ch b{color:var(--navy)}
.dsr{padding:8px 12px 2px;font-size:13.5px;color:var(--teks2);line-height:1.3}.dsr b{color:var(--navy)}
/* slide peralatan */
.lp{display:flex;flex-direction:column;height:100%;gap:8px}
.strip{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.it{background:var(--tint);border-radius:12px;padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:8px}.it .tv{font-size:26px;color:var(--navy);line-height:1}
.ih{display:flex;align-items:center;gap:8px;color:var(--navy)}.ih svg{width:22px;height:22px}.ih b{font-size:16px}
.iv{display:flex;align-items:baseline;gap:8px}.iv b{font-size:24px;color:var(--navy)}.iv span{font-size:12.5px;color:var(--teks3);line-height:1.15}
.ip{display:flex;gap:6px}
.ip span{font-size:12.5px;font-weight:700;border-radius:99px;padding:2px 9px}
.pt{background:var(--tambah);color:var(--tambah-k)}.pk2{background:var(--kurang);color:var(--kurang-k)}.pn{background:var(--pita);color:var(--teks2)}
.dua{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:18px;min-height:0}
.tb{width:100%;border-collapse:separate;border-spacing:0;font-size:15px;align-self:start}
.tb th{background:var(--navy);color:#fff;font-size:13.5px;font-weight:700;padding:5px 6px;text-align:center;white-space:nowrap}
.tb th:first-child{border-radius:8px 0 0 8px}.tb th:last-child{border-radius:0 8px 8px 0}
.tb th.nm{text-align:left}
.tb td{padding:0 6px;height:var(--tr,46px);border-bottom:1px solid var(--garis);text-align:center}
.tb td.nm{text-align:left;white-space:nowrap;font-weight:500}
.tb td.nomor{width:36px}
.tb .c{width:74px}
.tb .c b{font-weight:700;font-size:16.5px}
.tb .c em{font-style:normal;font-size:12.5px;font-weight:500;margin-left:4px;opacity:.6}
.tb .c.t{background:var(--tambah)}.tb .c.t em{color:var(--tambah-k)}
.tb .c.k{background:var(--kurang)}.tb .c.k em{color:var(--kurang-k)}
.tk{display:inline-block;border-radius:99px;padding:1px 10px;font-size:12.5px;font-weight:700}
.tk.tinggi{background:#4F6A88;color:#fff}.tk.sedang{background:#AEBBCB;color:#051C2C}.tk.rendah{background:#DCE3EB;color:#2E3440}
.kaki{display:flex;gap:16px;align-items:center;justify-content:center;text-align:center;flex-wrap:wrap}
'''


def main():
    ikon_bencana = (SKILL / 'assets/proyek-hidromet-basah-301126/gambar/_ikon.html').read_text(encoding='utf-8')
    fon = {k: uri(SKILL / f'assets/fonts/Roboto-{v}.ttf', 'font/ttf') for k, v in (('FR', 'Regular'), ('FM', 'Medium'), ('FB', 'Bold'))}
    css = CSS
    for k, v in fon.items():
        css = css.replace('{' + k + '}', v)
    figs, slide, angka = [], [], {}

    def A(k, v, sat, sumber):
        angka[k] = {'nilai': v, 'satuan': sat, 'pustaka': 'dibi', 'sumber': sumber, 'keyakinan': 'resmi', 'tanggal_data': '2026-10-23'}
        return '{{angka:%s}}' % k

    S_DIBI = 'DIBI BNPB, 2016 sampai 23 Oktober 2026'
    S_LOG = 'BNPB, Lampiran Rendis Kemhan, 1 Desember 2026'
    KR_SAMPUL = 'Foto: BNPB, pemuatan bantuan ke pesawat TNI AU untuk Sumatera Barat, November 2025'
    slide.append({'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.9, 'foto': 'foto/logistik-sumbar.jpg',
                  'kredit': KR_SAMPUL, 'kota': 'Jakarta',
                  'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)', 'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
                  'tanpa_kepada': 'pemilik 1 Des 2026: lampiran dokumen, bukan paparan kepada pihak tertentu'})
    slide.append({'jenis': 'daftar-isi'})
    bab = {p: i for i, (_, ps) in enumerate(PULAU, 1) for p in ps}
    for prov in PROVINSI:
        if PULAU[bab[prov] - 1][1][0] == prov:
            slide.append({'jenis': 'pembatas-seksi', 'bagian': bab[prov]})
        slug = re.sub(r'[^a-z]+', '-', prov.lower()).strip('-')
        f1, m1 = fig_peta(prov, slug)
        f2, m2 = fig_logpal(prov, slug)
        figs += [f1, f2]
        top = m1['top']
        # judul langsung ke pokok (pemilik 1 Des 2026: "judul2nya langsung to the point")
        slide.append({
            'jenis': 'bebas', 'jenis_slide': 'peta', 'judul_bentuk': 'deskriptif', 'cut_off': False,
            'pesan': f'{prov}: peta keseringan bencana dan peringkat kab/kota',
            'judul': f'Peta Keseringan Bencana Kab/Kota di {{{{tempat:{prov}}}}}',
            'keterangan': f'Rata-rata {A(slug + ".tot", int(m1["tot"] + 0.5), "kejadian per tahun", S_DIBI)} kejadian bencana per tahun di '
                          f'{A(slug + ".n", len(m1["kab"]), "kab/kota", S_DIBI)} kab/kota, DIBI 2016 sampai 23 Oktober 2026.',
            'sumber': f'{S_DIBI}; batas wilayah Kemendagri',
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/g-{slug}-peta.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})
        n_naik = sum(1 for k in m2['kab'] if any(k['baru'][b] > k['lama'][b] for b, _, _ in BARANG))
        slide.append({
            'jenis': 'temuan-visual', 'jenis_slide': 'tabel', 'judul_bentuk': 'deskriptif', 'cut_off': False, 'rasio': 1.0,
            'pesan': f'{prov}: perubahan peralatan per kab/kota',
            'judul': f'Perubahan Peralatan Kab/Kota di {{{{tempat:{prov}}}}}',
            'keterangan': (f'Sebanyak {A(slug + ".naik", n_naik, "kab/kota", S_LOG)} kab/kota mendapat tambahan sedikitnya satu jenis peralatan.'
                           if n_naik else 'Tidak ada kab/kota yang angka peralatannya berubah.'),
            'sumber': f'{S_LOG}; {S_DIBI}',
            # bentuk temuan-visual (bukan bebas) supaya bentuk slide berselang dengan slide peta: gerbang ritme deck.py
            'utama': {'judul': '', 'tanpa_kepala': True, 'foto': [{'berkas': f'foto/g-{slug}-logpal.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}})

    halaman = (f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Rendis Kemhan per provinsi</title><style>{css}</style></head>'
               f'<body><svg width="0" height="0" style="position:absolute">{ikon_bencana}{IKON_BARANG}</svg>{"".join(figs)}</body></html>')
    (AKAR / 'gambar' / 'gambar.html').write_text(halaman, encoding='utf-8')
    (AKAR / 'data').mkdir(exist_ok=True)
    (AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': angka}, ensure_ascii=False, indent=1), encoding='utf-8')
    slide.append({'jenis': 'penutup', 'foto': 'foto/logistik-sumbar.jpg', 'kredit': KR_SAMPUL,
                  'laporan': 'Distribusi peralatan penanggulangan bencana per provinsi menurut keseringan bencana, lampiran Rendis Kemhan'})
    kredit = {'foto/logistik-sumbar.jpg': KR_SAMPUL}
    kredit |= {f'foto/g-{re.sub(r"[^a-z]+", "-", p.lower()).strip("-")}-{x}.png': 'Grafis: BNPB' for p in PROVINSI for x in ('peta', 'logpal')}
    (AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')
    (AKAR / 'pustaka.json').write_text(json.dumps([
        {'id': 'dibi', 'type': 'dataset', 'author': [{'literal': 'Badan Nasional Penanggulangan Bencana', 'singkatan': 'BNPB'}],
         'issued': {'date-parts': [[2026]]}, 'title': 'Data dan Informasi Bencana Indonesia', 'URL': 'https://dibi.bnpb.go.id/',
         'verifikasi': 'primer', 'note': ''}], ensure_ascii=False, indent=1), encoding='utf-8')
    tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
    tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
    tema['kajian']['rendis'] = {
        'judul': 'Pendistribusian Peralatan Penanggulangan Bencana sesuai Keseringan Bencana',
        'subjudul': 'Lampiran Rendis Kemhan per provinsi', 'judul_pendek': 'Distribusi Peralatan per Provinsi',
        'nama_berkas': 'Distribusi Peralatan Rendis Kemhan per Provinsi {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABC',
        'kata_kunci': ['BNPB', 'peralatan', 'velbed', 'genset', 'perahu', 'tenda pleton', 'pompa karhutla', 'Kemhan'],
        'cakupan_sampul': 'provinsi dan kab/kota'}
    (AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')
    spek = {'_catatan': 'Dibangun dari bangun_deck.py.', 'pesan_kunci': 'Peralatan dibagi ulang di dalam provinsi menurut keseringan bencana; total provinsi tetap.',
            'judul_dokumen': 'Distribusi Peralatan Penanggulangan Bencana per Provinsi',
            'subjek_dokumen': 'Visualisasi Lampiran Rendis Kemhan per provinsi',
            'tanpa_alur': 'pemilik 1 Des 2026: lampiran visual per provinsi, tanpa ringkasan dan rekomendasi', 'format': 'kajian', 'kajian': 'rendis',
            'tanggal': '2026-12-01', 'cut_off': False,
            'bagian': [{'judul': n, 'label': n} for n, _ in PULAU], 'slide': slide}
    (AKAR / 'spek' / 'rendis.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
    print('provinsi', PROVINSI, 'slide', len(slide))


if __name__ == '__main__':
    main()
