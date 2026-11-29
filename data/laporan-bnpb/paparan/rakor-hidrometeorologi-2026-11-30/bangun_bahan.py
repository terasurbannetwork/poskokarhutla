"""Ekstrak data hidrometeorologi dan kesiapsiagaan per kedeputian BNPB (seluruh 38 provinsi)
dari berkas nyata repo poskokarhutla, lalu susun angka.json, CSV, dan spek deck.py.

Jalankan dari akar repo:
  C:/Users/USER/.claude/skills/ppt-konsultan/bnpb/.venv/Scripts/python.exe \
    data/laporan-bnpb/paparan/rakor-hidrometeorologi-2026-11-30/bangun_bahan.py
"""
import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

AKAR_PROYEK = Path(__file__).resolve().parent
REPO = AKAR_PROYEK.parents[3]
SKILL_BANJIR_LG = Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/proyek-banjir0811/data/lap/lg.csv'
CSV_DIR = AKAR_PROYEK / 'data' / 'csv'
CSV_DIR.mkdir(parents=True, exist_ok=True)
(AKAR_PROYEK / 'spek').mkdir(parents=True, exist_ok=True)


def muat_json(rel):
    return json.loads((REPO / rel).read_text(encoding='utf-8'))


def tulis_csv(nama, header, rows):
    p = CSV_DIR / nama
    with p.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return f'data/csv/{nama}'


# ======================================================================
# 1. Master 38 provinsi + pembagian Dit. Wilayah I/II/III
# ======================================================================
wil_hari = muat_json('public/banjir/data/wilayah_hari.json')
PROV = {p['kode']: p['nama'] for p in wil_hari['provinsi']}
KODE_URUT = sorted(PROV.keys())

ALIASES = {v.lower(): k for k, v in PROV.items()}
ALIASES.update({
    'aceh': '11', 'nad': '11', 'sumatera utara': '12', 'sumut': '12',
    'sumatera barat': '13', 'sumbar': '13', 'riau': '14', 'jambi': '15',
    'sumatera selatan': '16', 'sumsel': '16', 'bengkulu': '17', 'lampung': '18',
    'kepulauan bangka belitung': '19', 'kep. bangka belitung': '19', 'bangka belitung': '19', 'babel': '19',
    'kepulauan riau': '21', 'kep. riau': '21', 'kepri': '21',
    'dki jakarta': '31', 'jakarta': '31', 'jawa barat': '32', 'jabar': '32',
    'jawa tengah': '33', 'jateng': '33', 'di yogyakarta': '34', 'd.i. yogyakarta': '34', 'd.i yogyakarta': '34', 'diy': '34',
    'jawa timur': '35', 'jatim': '35', 'banten': '36', 'bali': '51',
    'nusa tenggara barat': '52', 'ntb': '52', 'nusa tenggara timur': '53', 'ntt': '53',
    'kalimantan barat': '61', 'kalbar': '61', 'kalimantan tengah': '62', 'kalteng': '62',
    'kalimantan selatan': '63', 'kalsel': '63', 'kalimantan timur': '64', 'kaltim': '64',
    'kalimantan utara': '65', 'kaltara': '65', 'sulawesi utara': '71', 'sulut': '71',
    'sulawesi tengah': '72', 'sulteng': '72', 'sulawesi selatan': '73', 'sulsel': '73',
    'sulawesi tenggara': '74', 'sultra': '74', 'gorontalo': '75', 'sulawesi barat': '76', 'sulbar': '76',
    'maluku': '81', 'maluku utara': '82', 'malut': '82',
    'papua': '91', 'papua barat': '92', 'papua selatan': '93', 'papsel': '93',
    'papua tengah': '94', 'papua pegunungan': '95', 'papua barat daya': '96',
})


def kode_prov(nama):
    if not nama:
        return None
    s = nama.strip().lower()
    if s in ALIASES:
        return ALIASES[s]
    for k, v in ALIASES.items():
        if k in s:
            return v
    return None


dit_wil_raw = muat_json('public/data/bnpb/dit_wilayah.json')
DIT_WIL = {}
for d in dit_wil_raw['direktorat']:
    rom = d['id'].replace('wil', '')
    label = {'1': 'Wilayah I', '2': 'Wilayah II', '3': 'Wilayah III'}[rom]
    for pr in d['provinsi']:
        if pr.get('kode'):
            DIT_WIL[pr['kode']] = label

# ======================================================================
# 2. Kejadian Hidrometeorologi Basah 2026 (DIBI 1 Jan - 23 Nov 2026)
# ======================================================================
dibi = muat_json('public/data/dibi_kejadian.json')
hidromet_prov = defaultdict(Counter)
for r in dibi['kejadian']:
    if not str(r.get('tanggal', '')).startswith('2026'):
        continue
    j = (r.get('jenis') or '').lower()
    if not any(w in j for w in ('banjir', 'longsor', 'gerakan tanah', 'cuaca', 'angin', 'puting', 'abrasi', 'gelombang')):
        continue
    c = r.get('prov_kode') or kode_prov(r.get('prov'))
    if c not in PROV:
        continue
    hidromet_prov[c]['total'] += 1
    if 'banjir' in j:
        hidromet_prov[c]['banjir'] += 1
    elif 'longsor' in j or 'gerakan tanah' in j:
        hidromet_prov[c]['longsor'] += 1
    else:
        hidromet_prov[c]['cuaca'] += 1
    hidromet_prov[c]['md_hilang'] += (r.get('meninggal', 0) or 0) + (r.get('hilang', 0) or 0)
    hidromet_prov[c]['mengungsi'] += (r.get('mengungsi', 0) or 0)
    hidromet_prov[c]['terdampak'] += (r.get('terdampak', 0) or 0)
    hidromet_prov[c]['rb'] += (r.get('rr_berat', 0) or 0)
    hidromet_prov[c]['rs'] += (r.get('rr_sedang', 0) or 0)
    hidromet_prov[c]['rr'] += (r.get('rr_ringan', 0) or 0)
    hidromet_prov[c]['rtot'] += (r.get('rr_berat', 0) or 0) + (r.get('rr_sedang', 0) or 0) + (r.get('rr_ringan', 0) or 0)

tot_hid = Counter()
for c in KODE_URUT:
    for k, v in hidromet_prov[c].items():
        tot_hid[k] += v

# ======================================================================
# 3. Prakiraan Banjir 72 jam (27 Nov 2026) & BMKG 27 Nov - 3 Des 2026
# ======================================================================
prak_prov = {p['kode']: p for p in wil_hari['provinsi']}
prak_tot = wil_hari['total']

cs = muat_json('public/banjir/data/cuaca_sepekan_arsip.json')
art = cs['artikel']['prakiraan-cuaca-indonesia-sepekan-periode-27-november-03-desember-2026-musim-hujan-mulai-mendominasi-sejumlah-wilayah-kondisi-kering-masih-bertahan-di-sebagian-wilayah-indonesia-timur']
bmkg_hujan = art['pengamatan_mm_hari']  # list of {kode_prov, prov, mm}

# BMKG 27-29 Nov 2026 dari wa-bmkg.txt (28 Nov)
BMKG_SIAGA = {
    '11', '12', '13', '16', '19', '17', '18', '36', '31', '32', '35', '51', '53', '75', '82', '94', '95'
}
BMKG_WASPADA = {
    '14', '21', '15', '33', '34', '52', '62', '64', '65', '63', '71', '72', '76', '73', '74', '96'
}
BMKG_ANGIN = {'71'}

iklim = muat_json('public/data/iklim_outlook.json')

# ======================================================================
# 4. Deputi 1 (Sistem & Strategi): Terpapar InaRISK & IKD
# ======================================================================
ikd = muat_json('public/data/bnpb/ikd.json')
ikd_scores = defaultdict(list)
ikd_kelas = defaultdict(Counter)
for k, v in ikd['kab'].items():
    p = k[:2]
    ikd_scores[p].append(v['c'])
    ikd_kelas[p][v['kelas']] += 1

terpapar = muat_json('public/data/bnpb/terpapar.json')
tp_prov = defaultdict(Counter)
for k, v in terpapar['kab'].items():
    p = k[:2]
    tp_prov[p]['penduduk'] += v.get('n', 0)
    tp_prov[p]['banjir'] += v['h']['banjir'][0]
    tp_prov[p]['longsor'] += v['h']['longsor'][0]

# ======================================================================
# 5. Deputi 2 (Pencegahan): Siaga musim, desa terisolir, kantor BPBD
# ======================================================================
siaga = muat_json('public/data/bnpb/siaga.json')
sg_prov = defaultdict(Counter)
for k, v in siaga['kab'].items():
    p = k[:2]
    sg_prov[p]['kab_siaga'] += 1
    desas = v.get('desa', [])
    if desas:
        sg_prov[p]['kab_terisolir'] += 1
    sg_prov[p]['desa_terisolir'] += len(desas)

bpbd_raw = muat_json('public/data/bpbd.json')
bpbd_prov = Counter()
for k in bpbd_raw['kantor']:
    c = k.get('prov')
    if c in PROV:
        bpbd_prov[c] += 1

# ======================================================================
# 6. Deputi 3 (Penanganan Darurat): SK Darurat aktif 30 Nov + OMC 2026
# ======================================================================
sd_raw = muat_json('public/data/status_darurat.json')
sd_prov = defaultdict(Counter)
for r in sd_raw['sk']:
    if r.get('tanggal_janggal'):
        continue
    m = str(r.get('mulai', ''))
    b = str(r.get('berakhir') or '')
    if not (m <= '2026-11-30' and (not b or b >= '2026-11-30')):
        continue
    txt = (r.get('jenis', '') + ' ' + r.get('klasifikasi', '')).lower()
    if not any(w in txt for w in ('banjir', 'longsor', 'hidro', 'cuaca', 'angin', 'basah', 'abrasi')):
        continue
    c = r.get('prov_kode') or kode_prov(r.get('prov'))
    if c not in PROV:
        continue
    sd_prov[c]['total'] += 1
    st = r.get('status', '')
    if 'Siaga' in st:
        sd_prov[c]['siaga'] += 1
    elif 'Tanggap' in st:
        sd_prov[c]['tanggap'] += 1
    elif 'Transisi' in st:
        sd_prov[c]['transisi'] += 1

omc_raw = muat_json('public/udara/data/omc_bmkg.json')
omc_prov = defaultdict(Counter)
for r in omc_raw['baris']:
    if r.get('tahun') != 2026:
        continue
    c = r.get('kode_prov') or kode_prov(r.get('provinsi'))
    if c not in PROV:
        continue
    jk = r.get('jenis_kegiatan') or ''
    if 'Pengurangan CH' in jk:
        omc_prov[c]['kurang_ch'] += 1
    if 'BNPB' in (r.get('user') or '').upper():
        omc_prov[c]['bnpb'] += 1
    omc_prov[c]['total'] += 1

# ======================================================================
# 7. Deputi 4 (Logistik & Peralatan): stok_prapemusim + lg.csv + bantuan.txt
# ======================================================================
stok_pra = muat_json('public/data/bnpb/stok_prapemusim.json')['provinsi']
pra_prov = {}
for c, v in stok_pra.items():
    bj = v.get('jenis', {}).get('banjir', {}).get('kebutuhan', {})
    kat = {x['kode']: x['kejadian_per_tahun_teramati'] for x in bj.get('kategori', [])}
    pra_prov[c] = {
        'n_dasar': bj.get('n_berisi_tahun_dasar', 0),
        'makanan': round(kat.get('makanan', 0), 1),
        'tenda_terpal': round(kat.get('tenda_terpal', 0), 1),
        'selimut': round(kat.get('selimut_tikar_kasur', 0), 1),
        'air': round(kat.get('air_bersih', 0), 1),
    }

lg_rows = {}
if SKILL_BANJIR_LG.exists():
    for r in csv.DictReader(SKILL_BANJIR_LG.open(encoding='utf-8')):
        c = kode_prov(r['prov'])
        if c:
            lg_rows[c] = {
                'label': r['prov'],
                'perahu': int(r['perahu']) if r['perahu'] else 0,
                'pompa': int(r['pompa']) if r['pompa'] else 0,
                'genset': int(r['genset']) if r['genset'] else 0,
                'tenda': int(r['tenda']) if r['tenda'] else 0,
                'matras': int(r['matras']) if r['matras'] else 0,
                'selimut': int(r['selimut']) if r['selimut'] else 0,
            }

bantuan_prov = defaultdict(Counter)
bantuan_p = REPO / 'data/laporan-bnpb/paparan/inventaris-logpal-2026-11-09/bantuan.txt'
for l in bantuan_p.read_text(encoding='utf-8').splitlines():
    if not l.strip() or l.startswith('#'):
        continue
    p, u, b, a25, a26, k = l.strip().split('|')
    c = kode_prov(p)
    if c:
        bantuan_prov[c]['unit'] += 1
        if a25 != '-':
            bantuan_prov[c]['alat25'] += len(a25.split(';'))
        if a26 != '-':
            bantuan_prov[c]['alat26'] += len(a26.split(';'))

# ======================================================================
# 7b. Data resmi tambahan: Infografis BNPB 28 Nov 2026, BMKG Dasarian III,
#     Pusdalops Siaga Darurat, EWS Sirene, & Update OMC 28-29 Nov 2026
# ======================================================================
# Sumber: Infografis Bencana Indonesia 2026 update 28 November 2026
# (No: 9/U271/099/Ben-Indonesia/BNPB/28112026) - total nasional 2.498 kejadian
BNPB_28NOV_PROV = {
    '11': 119, '12': 129, '13': 30, '14': 64, '15': 11, '16': 50, '17': 16, '18': 64, '19': 42, '21': 20,
    '31': 20, '32': 261, '33': 414, '34': 14, '35': 301, '36': 48,
    '51': 13, '52': 73, '53': 30,
    '61': 42, '62': 68, '63': 47, '64': 68, '65': 33,
    '71': 49, '72': 119, '73': 168, '74': 34, '75': 12, '76': 28,
    '81': 28, '82': 33,
    '91': 3, '92': 8, '93': 4, '94': 4, '95': 7, '96': 24,
}
assert sum(BNPB_28NOV_PROV.values()) == 2498

# ======================================================================
# 8. Bangun CSV untuk visual utama & 5 Lampiran (38 provinsi)
# ======================================================================

# CSV 1: Peta 38 provinsi kejadian bencana Indonesia 2026 s.d. 28 Nov 2026
peta_rows = [[PROV[c], BNPB_28NOV_PROV[c]] for c in KODE_URUT]
tulis_csv('peta_kejadian_28nov.csv', ['provinsi', 'kejadian'], peta_rows)

# CSV 2: Komposisi 8 provinsi terbanyak hidrometeorologi basah DIBI (kolom_tumpuk)
SHORT = {
    'Sumatera Utara': 'Sumut', 'Sumatera Barat': 'Sumbar', 'Sumatera Selatan': 'Sumsel',
    'Kalimantan Barat': 'Kalbar', 'Kalimantan Timur': 'Kaltim', 'Kalimantan Selatan': 'Kalsel',
    'Kalimantan Tengah': 'Kalteng', 'Kalimantan Utara': 'Kaltara',
    'Sulawesi Selatan': 'Sulsel', 'Sulawesi Tengah': 'Sulteng',
    'Nusa Tenggara Barat': 'NTB', 'Nusa Tenggara Timur': 'NTT',
    'Jawa Barat': 'Jabar', 'Jawa Tengah': 'Jateng', 'Jawa Timur': 'Jatim',
}
top8_hid = sorted(KODE_URUT, key=lambda c: -hidromet_prov[c]['total'])[:8]
tulis_csv('top10_komposisi_2026.csv', ['provinsi', 'banjir', 'cuaca', 'longsor'], [
    [SHORT.get(PROV[c], PROV[c]),
     hidromet_prov[c]['banjir'], hidromet_prov[c]['cuaca'], hidromet_prov[c]['longsor']]
    for c in top8_hid
])

# CSV 3: Curah hujan pengamatan BMKG tertinggi 22-25 Nov 2026 (lollipop)
tulis_csv('bmkg_hujan_pengamatan.csv', ['provinsi', 'mm'], [
    [r['prov'], round(r['mm'], 1)] for r in bmkg_hujan
])

# CSV 4: Prakiraan bahaya banjir 72 jam 12 provinsi teratas (tabel-peringkat)
top12_prak = sorted(KODE_URUT, key=lambda c: -(prak_prov[c].get('terpapar_jiwa', 0) or 0))[:12]
tulis_csv('prakiraan_72jam_top12.csv', ['provinsi', 'status', 'aktif', 'hujan', 'kec', 'jiwa_juta'], [
    [PROV[c], prak_prov[c]['status'], prak_prov[c]['kejadian_aktif'],
     round(prak_prov[c]['hujan3_mm'] or 0, 1), prak_prov[c]['terpapar_kec'],
     round((prak_prov[c]['terpapar_jiwa'] or 0) / 1e6, 2)]
    for c in top12_prak
])

# CSV 5: Matriks Risiko & Kapasitas (IKD vs Jiwa Terpapar Banjir+Longsor, 38 provinsi)
matriks_rows = []
for c in KODE_URUT:
    avg_ikd = round(sum(ikd_scores[c]) / len(ikd_scores[c]), 3) if ikd_scores[c] else 0.0
    papar_jt = round((tp_prov[c]['banjir'] + tp_prov[c]['longsor']) / 1e6, 2)
    matriks_rows.append([PROV[c], avg_ikd, papar_jt])
tulis_csv('deputi1_ikd_paparan.csv', ['provinsi', 'ikd', 'terpapar_juta'], matriks_rows)

# CSV 6: Lollipop Desa berpotensi terisolir per provinsi, 12 tertinggi
top12_isolir = sorted([c for c in KODE_URUT if sg_prov[c]['desa_terisolir'] > 0],
                      key=lambda c: -sg_prov[c]['desa_terisolir'])[:12]
tulis_csv('deputi2_desa_terisolir.csv', ['provinsi', 'desa'], [
    [PROV[c], sg_prov[c]['desa_terisolir']] for c in top12_isolir
])

# CSV 7: Tabel 12 provinsi dengan SK Status Darurat Aktif terbanyak per 30 Nov 2026
top12_sd = sorted([c for c in KODE_URUT if sd_prov[c]['total'] > 0],
                  key=lambda c: (-sd_prov[c]['total'], -sd_prov[c]['tanggap']))[:12]
tulis_csv('sk_darurat_top12.csv', ['provinsi', 'wilayah', 'siaga', 'tanggap', 'transisi', 'total', 'omc'], [
    [PROV[c], DIT_WIL.get(c, '-'),
     sd_prov[c]['siaga'], sd_prov[c]['tanggap'], sd_prov[c]['transisi'], sd_prov[c]['total'],
     omc_prov[c]['total']]
    for c in top12_sd
])

# CSV 8: Lollipop OMC Pengurangan CH & BNPB 2026 per provinsi, 12 tertinggi
top12_omc = sorted([c for c in KODE_URUT if omc_prov[c]['total'] > 0],
                   key=lambda c: -(omc_prov[c]['kurang_ch'] * 10 + omc_prov[c]['bnpb']))[:12]
tulis_csv('deputi3_omc_2026.csv', ['provinsi', 'operasi'], [
    [PROV[c], omc_prov[c]['kurang_ch'] if omc_prov[c]['kurang_ch'] > 0 else omc_prov[c]['bnpb']]
    for c in top12_omc
])

# CSV 9: Tabel LogPal BPBD/Poslog per provinsi terdata
lg_order = sorted(lg_rows.keys(), key=lambda c: -(lg_rows[c]['perahu'] + lg_rows[c]['pompa'] + lg_rows[c]['tenda']))
tulis_csv('deputi4_logpal_prov.csv', ['provinsi', 'perahu', 'pompa', 'genset', 'tenda', 'matras', 'selimut'], [
    [lg_rows[c]['label'], lg_rows[c]['perahu'], lg_rows[c]['pompa'], lg_rows[c]['genset'],
     lg_rows[c]['tenda'], lg_rows[c]['matras'], lg_rows[c]['selimut']]
    for c in lg_order
])

# CSV 10: Kolom tumpuk Rumah rusak RB/RS/RR 2026 di 8 provinsi tertinggi (DIBI)
top8_rr = sorted(KODE_URUT, key=lambda c: -hidromet_prov[c]['rtot'])[:8]
tulis_csv('deputi5_rumah_rusak_2026.csv', ['provinsi', 'rb', 'rs', 'rr'], [
    [SHORT.get(PROV[c], PROV[c]),
     hidromet_prov[c]['rb'], hidromet_prov[c]['rs'], hidromet_prov[c]['rr']]
    for c in top8_rr
])

# CSV 11: Perbandingan Mekanisme Status Siaga Darurat (Bridging) vs Tanggap Darurat
tulis_csv('perbandingan_status_darurat.csv', ['aspek', 'siaga', 'tanggap'], [
    ['Kondisi pemicu', 'Ancaman pasti sesuai EWS resmi', 'Bencana terjadi & mengganggu hidup'],
    ['Fungsi fase', 'Jembatan (bridging) ke darurat', 'Operasi SAR & kebutuhan dasar'],
    ['Komando posko', 'Aktivasi Posko & rencana operasi', 'SKPDB penuh & pos lapangan aktif'],
    ['Dukungan pusat', 'OMC bersama peralatan logpal & TRC', 'SAR beserta kebutuhan dasar & DSP'],
    ['Belanja daerah', 'BTT APBD berdasar SK Kepala Daerah', 'BTT penuh & akses UU Kebencanaan'],
    ['Syarat ajuan DSP', 'Lap. ancaman & SK Siaga plus RAB', 'SK Tanggap & Posko plus kaji cepat'],
])

# ======================================================================
# 9. Lampiran Lengkap 38 Provinsi (L1 - L5)
# ======================================================================
l1_rows = []
l2_rows = []
l3_rows = []
l4_rows = []
l5_rows = []

for c in KODE_URUT:
    nm = PROV[c]
    h = hidromet_prov[c]
    pr = prak_prov[c]
    bmkg_st = 'Siaga lebat' if c in BMKG_SIAGA else ('Angin kencang' if c in BMKG_ANGIN else ('Waspada sedang' if c in BMKG_WASPADA else 'Terpantau'))
    l1_rows.append([
        nm, BNPB_28NOV_PROV[c], h['banjir'], h['longsor'], h['cuaca'],
        h['md_hilang'], round(h['terdampak'] / 1000, 1),
        pr['status'], pr['terpapar_kec'], bmkg_st
    ])

    ikd_avg = round(sum(ikd_scores[c]) / len(ikd_scores[c]), 2) if ikd_scores[c] else 0.0
    n_ren = ikd_kelas[c]['rendah']
    n_sed = ikd_kelas[c]['sedang'] + ikd_kelas[c]['tinggi']
    l2_rows.append([
        nm, round(tp_prov[c]['banjir'] / 1000, 0), round(tp_prov[c]['longsor'] / 1000, 0),
        ikd_avg, n_ren, n_sed,
        sg_prov[c]['kab_siaga'], sg_prov[c]['desa_terisolir'], bpbd_prov[c]
    ])

    sd = sd_prov[c]
    om = omc_prov[c]
    l3_rows.append([
        nm, DIT_WIL.get(c, '–'),
        sd['siaga'], sd['tanggap'], sd['transisi'], sd['total'],
        om['kurang_ch'], om['bnpb']
    ])

    pp = pra_prov.get(c, {})
    lg = lg_rows.get(c)
    bn = bantuan_prov.get(c)
    l4_rows.append([
        nm,
        pp.get('n_dasar', 0), pp.get('makanan', 0.0), pp.get('tenda_terpal', 0.0),
        lg['perahu'] if lg else 0, lg['pompa'] if lg else 0, lg['tenda'] if lg else 0,
        bn['unit'] if bn else 0
    ])

    l5_rows.append([
        nm, h['rb'], h['rs'], h['rr'], h['rtot'], sd['transisi']
    ])

tulis_csv('L1_hidromet_38prov.csv',
          ['provinsi', 'kejadian_28nov', 'banjir', 'longsor', 'cuaca', 'korban', 'terdampak_rb', 'prak72', 'kec_siaga', 'bmkg'],
          l1_rows)
tulis_csv('L2_deputi12_38prov.csv',
          ['provinsi', 'papar_bjr_rb', 'papar_lng_rb', 'ikd', 'ikd_ren', 'ikd_sed_tgg', 'kab_rawan', 'desa_isolir', 'bpbd'],
          l2_rows)
tulis_csv('L3_deputi3_38prov.csv',
          ['provinsi', 'dit_wil', 'sk_siaga', 'sk_tanggap', 'sk_transisi', 'sk_total', 'omc_ch', 'omc_bnpb'],
          l3_rows)
tulis_csv('L4_deputi4_38prov.csv',
          ['provinsi', 'pra_n', 'pra_makan', 'pra_tenda', 'lg_perahu', 'lg_pompa', 'lg_tenda', 'hibah_unit'],
          l4_rows)
tulis_csv('L5_deputi5_38prov.csv',
          ['provinsi', 'rb', 'rs', 'rr', 'rtot', 'sk_transisi'],
          l5_rows)

# ======================================================================
# 10. Registri angka bertoken (data/angka.json)
# ======================================================================
SUMBER_28NOV = 'Infografis Bencana Indonesia BNPB update 28 November 2026'
SUMBER_DIBI = 'DIBI BNPB, 1 Januari s.d. 23 November 2026'
SUMBER_PRAK = 'Sistem pemantauan banjir BNPB, 29 November 2026'
SUMBER_BMKG = 'BMKG Prakiraan Sepekan (27 Nov-3 Des 2026) dan Dasarian III (21-30 Nov 2026)'
SUMBER_DEP1 = 'InaRISK BNPB dan Dukcapil Kemendagri'
SUMBER_DEP2 = 'Pusdalops bersama Peta BPBD dan Direktorat Peringatan Dini BNPB'
SUMBER_DEP3 = 'Status Keadaan Darurat BNPB, Pusdalops, dan Update OMC 28 November 2026'
SUMBER_DEP4 = 'Sistem BNPB pra-pemusim bersama persediaan BPBD dan rekap LogPal'
SUMBER_HUKUM = 'UU 24/2007, PP 21/2008, Perban BNPB 4/2020, Pedoman Status Darurat BNPB'

angka = {}


def reg(kunci, nilai, satuan, sumber, keyakinan='resmi', tgl='2026-11-28', pustaka='bnpb-dibi'):
    angka[kunci] = {
        'nilai': nilai,
        'satuan': satuan,
        'sumber': sumber,
        'pustaka': pustaka,
        'keyakinan': keyakinan,
        'tanggal_data': tgl,
        'utama': True,
    }


reg('nas.prov', 38, 'provinsi', 'Kemendagri dan sistem BNPB', 'resmi')
# Update 28 Nov 2026 (Infografis Pusdatinkom BNPB No: 9/U271/099/Ben-Indonesia/BNPB/28112026)
reg('bnpb28.total', 2498, 'kejadian bencana', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.hidro_pct', 99.27, '%', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.meninggal', 452, 'jiwa meninggal', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.hilang', 37, 'jiwa hilang', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.korban', 489, 'jiwa meninggal dan hilang', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.luka', 3306, 'jiwa luka', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.mengungsi_jt', 6.29, 'juta jiwa', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.rb', 32893, 'rumah rusak berat', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.rs', 38910, 'rumah rusak sedang', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.rr', 90361, 'rumah rusak ringan', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.rtot', 162164, 'unit rumah rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.pendidikan', 2428, 'satuan pendidikan rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.ibadat', 940, 'rumah ibadat rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.yankes', 249, 'fasilitas kesehatan rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.kantor', 782, 'kantor rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.jembatan', 134, 'jembatan rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.fasum', 4533, 'unit fasilitas umum rusak', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.jateng', 414, 'kejadian', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.jatim', 301, 'kejadian', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.jabar', 261, 'kejadian', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.aceh', 119, 'kejadian', SUMBER_28NOV, 'resmi', '2026-11-28')
reg('bnpb28.sumut', 129, 'kejadian', SUMBER_28NOV, 'resmi', '2026-11-28')

# DIBI basah 23 Nov 2026 & Koordalops 29 Nov 2026
reg('hid.total', tot_hid['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.banjir', tot_hid['banjir'], 'kejadian banjir', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.cuaca', tot_hid['cuaca'], 'kejadian cuaca ekstrem', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.longsor', tot_hid['longsor'], 'kejadian tanah longsor', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.jabar', hidromet_prov['32']['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.jateng', hidromet_prov['33']['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.top10_n', 8, 'provinsi', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('koord29.kej', 25, 'kejadian baru/mutakhir', 'Laporan Harian Pusdalops BNPB 29 November 2026', 'resmi', '2026-11-29')
reg('koord29.aceh_singkil', 14004, 'jiwa terdampak', 'Laporan Harian Pusdalops BNPB 29 November 2026', 'resmi', '2026-11-29')
reg('koord29.labusel', 1893, 'KK terdampak', 'Laporan Harian Pusdalops BNPB 29 November 2026', 'resmi', '2026-11-29')

# BMKG & Iklim
reg('bmkg.siaga_prov', len(BMKG_SIAGA), 'provinsi', SUMBER_BMKG, 'resmi', '2026-11-27')
reg('bmkg.waspada_prov', len(BMKG_WASPADA), 'provinsi', SUMBER_BMKG, 'resmi', '2026-11-27')
reg('bmkg.das3_awas', 2, 'kabupaten', SUMBER_BMKG, 'resmi', '2026-11-20')
reg('bmkg.das3_siaga', 8, 'provinsi', SUMBER_BMKG, 'resmi', '2026-11-20')
reg('bmkg.bali_mm', 253.0, 'mm per hari', SUMBER_BMKG, 'resmi', '2026-11-26')
reg('iklim.enso', round(iklim['keadaan_sekarang']['roni']['nilai'], 2), 'indeks RONI', 'NOAA dan sistem iklim BNPB', 'resmi', '2026-11-09')
reg('iklim.iod', round(iklim['keadaan_sekarang']['dmi'], 2), 'indeks DMI', 'NOAA dan sistem iklim BNPB', 'resmi', '2026-11-09')

# Prakiraan 72 jam
n_awas_prov = sum(1 for c in KODE_URUT if prak_prov[c]['status'] == 'Awas')
n_siaga_prov = sum(1 for c in KODE_URUT if prak_prov[c]['status'] == 'Siaga')
reg('prak.jam', 72, 'jam', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.awas_prov', n_awas_prov, 'provinsi', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.siaga_prov', n_siaga_prov, 'provinsi', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.awas_kec', prak_tot['per_status']['Awas'], 'kecamatan', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.siaga_kec', prak_tot['per_status']['Siaga'], 'kecamatan', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.kec_tot', prak_tot['terpapar_kec'], 'kecamatan', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.jiwa_jt', round(prak_tot['terpapar_jiwa'] / 1e6, 2), 'juta jiwa', SUMBER_PRAK, 'resmi', '2026-11-27')
reg('prak.kej_aktif', prak_tot['kejadian_aktif'], 'kejadian aktif', SUMBER_PRAK, 'resmi', '2026-11-27')

# Risiko & IKD (InaRISK)
papar_bjr_jt = round(sum(v['banjir'] for v in tp_prov.values()) / 1e6, 1)
papar_lng_jt = round(sum(v['longsor'] for v in tp_prov.values()) / 1e6, 1)
tot_kab_ikd = len(ikd['kab'])
kab_ikd_rendah = sum(v['rendah'] for v in ikd_kelas.values())
pct_ikd_rendah = round(kab_ikd_rendah * 100 / tot_kab_ikd, 1)
reg('dep1.papar_bjr_jt', papar_bjr_jt, 'juta jiwa', SUMBER_DEP1, 'resmi', '2026-10-29')
reg('dep1.papar_lng_jt', papar_lng_jt, 'juta jiwa', SUMBER_DEP1, 'resmi', '2026-10-29')
reg('dep1.kab_ikd', tot_kab_ikd, 'kabupaten dan kota', SUMBER_DEP1, 'resmi', '2026-11-15')
reg('dep1.ikd_rendah', kab_ikd_rendah, 'kabupaten dan kota', SUMBER_DEP1, 'resmi', '2026-11-15')
reg('dep1.ikd_rendah_pct', pct_ikd_rendah, '%', SUMBER_DEP1, 'resmi', '2026-11-15')
reg('mit.rpjmn', 32, 'kabupaten dan kota prioritas', 'Program Prioritas Nasional RPJMN BNPB 2026', 'resmi', '2026-11-28')

# Pencegahan, Desa Terisolir, Renkon, ULD-PB & EWS
tot_kab_siaga = len(siaga['kab'])
tot_desa_isolir = sum(v['desa_terisolir'] for v in sg_prov.values())
tot_bpbd = len(bpbd_raw['kantor'])
reg('dep2.kab_siaga', tot_kab_siaga, 'kabupaten dan kota', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.desa_isolir', tot_desa_isolir, 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.bpbd', tot_bpbd, 'kantor BPBD', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.aceh_isolir', sg_prov['11']['desa_terisolir'], 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.jateng_isolir', sg_prov['33']['desa_terisolir'], 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('mit.renkon', 7, 'kabupaten dan kota', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('mit.uld', 58, 'ULD-PB', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('mit.uld_prov', 5, 'provinsi', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('mit.uld_kab', 53, 'kabupaten dan kota', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('ews.sirene', 99, 'unit sirene EWS', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('ews.kab', 47, 'kabupaten dan kota', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('ews.prov', 15, 'provinsi', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('ews.banjir', 25, 'lokasi sirene banjir', SUMBER_DEP2, 'resmi', '2026-11-28')
reg('ews.tsunami', 65, 'lokasi sirene tsunami', SUMBER_DEP2, 'resmi', '2026-11-28')

# Status Darurat & OMC
tot_sk = sum(v['total'] for v in sd_prov.values())
tot_sk_prov = sum(1 for c in KODE_URUT if sd_prov[c]['total'] > 0)
tot_sk_siaga = sum(v['siaga'] for v in sd_prov.values())
tot_sk_tanggap = sum(v['tanggap'] for v in sd_prov.values())
tot_sk_trans = sum(v['transisi'] for v in sd_prov.values())
tot_omc_ch = sum(v['kurang_ch'] for v in omc_prov.values())
tot_omc_bnpb = sum(v['bnpb'] for v in omc_prov.values())
omc_provs = sum(1 for c in KODE_URUT if omc_prov[c]['total'] > 0)
reg('dep3.sk_aktif', tot_sk, 'SK status darurat', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.sk_prov', tot_sk_prov, 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.sk_siaga', tot_sk_siaga, 'SK Siaga Darurat', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.sk_tanggap', tot_sk_tanggap, 'SK Tanggap Darurat', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.sk_transisi', tot_sk_trans, 'SK Transisi Darurat', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.pusd_prov', 5, 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-28')
reg('dep3.pusd_kab', 21, 'kabupaten dan kota', SUMBER_DEP3, 'resmi', '2026-11-28')
reg('dep3.omc_ch', tot_omc_ch, 'operasi pengurangan hujan', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.omc_bnpb', tot_omc_bnpb, 'operasi OMC BNPB', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.omc_prov', omc_provs, 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-23')

# Update OMC Aceh-Sumut-Sumbar 28 Nov 2026
reg('omc28.sorti', 23, 'sorti Aceh', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.ton', 20.4, 'ton bahan semai', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.hujan_turun', 26.97, '%', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.kej_turun', 50.91, '%', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.kej_awal', 55, 'kejadian', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.kej_akhir', 27, 'kejadian', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.sim_sorti', 17, 'sorti Posko SIM', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.soewondo_sorti', 6, 'sorti Lanud Soewondo', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')
reg('omc28.sumut_sorti', 3, 'sorti Sumut 28 Nov', 'Laporan Pelaksanaan OMC BNPB-BMKG-TNI AU 28 November 2026', 'resmi', '2026-11-28')

# Logistik & Peralatan
tot_perahu_lg = sum(v['perahu'] for v in lg_rows.values())
tot_pompa_lg = sum(v['pompa'] for v in lg_rows.values())
tot_tenda_lg = sum(v['tenda'] for v in lg_rows.values())
tot_pra_prov = len(pra_prov)
tot_hibah_unit = sum(v['unit'] for v in bantuan_prov.values())
tot_hibah_prov = len(bantuan_prov)
reg('dep4.pra_prov', tot_pra_prov, 'provinsi', SUMBER_DEP4, 'resmi', '2026-11-01')
reg('dep4.lg_prov', len(lg_rows), 'provinsi dan poslog', SUMBER_DEP4, 'resmi', '2026-11-08')
reg('dep4.perahu', tot_perahu_lg, 'unit perahu', SUMBER_DEP4, 'resmi', '2026-11-08')
reg('dep4.pompa', tot_pompa_lg, 'unit pompa', SUMBER_DEP4, 'resmi', '2026-11-08')
reg('dep4.tenda', tot_tenda_lg, 'unit tenda', SUMBER_DEP4, 'resmi', '2026-11-08')
reg('dep4.hibah_unit', tot_hibah_unit, 'unit pemda', SUMBER_DEP4, 'resmi', '2026-11-09')
reg('dep4.hibah_prov', tot_hibah_prov, 'provinsi', SUMBER_DEP4, 'resmi', '2026-11-09')

# Pemulihan / RR
reg('dep5.rb', tot_hid['rb'], 'rumah rusak berat DIBI 23 Nov', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.rs', tot_hid['rs'], 'rumah rusak sedang DIBI 23 Nov', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.rr', tot_hid['rr'], 'rumah rusak ringan DIBI 23 Nov', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.trans_prov', sum(1 for c in KODE_URUT if sd_prov[c]['transisi'] > 0), 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-23')

# Mekanisme Status Darurat & Arahan Kepala Daerah
reg('dar.jam_rakor', 24, 'jam', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('dar.hari_dsp', 3, 'hari', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('dar.kab_min', 7, 'hari', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('dar.kab_maks', 14, 'hari', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('dar.prov_min', 14, 'hari', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('dar.prov_maks', 30, 'hari', SUMBER_HUKUM, 'resmi', '2026-11-30')
reg('rek.jumlah', 5, 'arahan prioritas', 'Rakor Antisipasi Hidrometeorologi Basah 2026', 'asumsi-kebijakan', '2026-11-30')
reg('rek.hari_siaga', 7, 'hari', 'Rakor Antisipasi Hidrometeorologi Basah 2026', 'asumsi-kebijakan', '2026-11-30')
reg('rek.hari_posko', 14, 'hari', 'Rakor Antisipasi Hidrometeorologi Basah 2026', 'asumsi-kebijakan', '2026-11-30')
reg('rek.hari_omc', 30, 'hari', 'Rakor Antisipasi Hidrometeorologi Basah 2026', 'asumsi-kebijakan', '2026-11-30')

(AKAR_PROYEK / 'data' / 'angka.json').write_text(
    json.dumps({'angka': angka}, ensure_ascii=False, indent=1), encoding='utf-8'
)

# ======================================================================
# 11. Susun spek JSON lengkap untuk deck.py
# ======================================================================
spek = {
    '_catatan': 'Dibangun oleh bangun_bahan.py dari data repo poskokarhutla + bahan Rakor BNPB 28-29 Nov 2026 untuk Rakor Kepala BNPB di Kemendagri, Senin 30 November 2026 pukul 08.00 WIB.',
    'pesan_kunci': 'Puncak musim hujan menuntut penetapan status Siaga Darurat dini sebagai jembatan dukungan pusat ke daerah, kesiapsiagaan 259 desa terisolir, serta pengawalan 4 provinsi status Awas.',
    'judul_dokumen': 'Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah',
    'subjek_dokumen': 'Arahan Kepala BNPB dan Kesiapsiagaan Menghadapi Puncak Musim Hujan 2026/2027',
    'format': 'kajian',
    'kajian': 'rakor-hidromet',
    'tanggal': '2026-11-30',
    'cut_off': '29 Nov 2026, 15.08 WIB',
    'elemen': 'setengah',
    'bagian': [
        {'judul': 'Kondisi Terkini dan Prakiraan Hidrometeorologi', 'label': 'Kondisi & Prakiraan'},
        {'judul': 'Kesiapsiagaan Wilayah dan Operasi Terpadu', 'label': 'Kesiapsiagaan'},
        {'judul': 'Mekanisme Status Darurat dan Dukungan Pusat', 'label': 'Siaga & Tanggap'},
        {'judul': 'Arahan Kepala BNPB kepada Kepala Daerah', 'label': 'Arahan Daerah'},
    ],
    'slide': [
        {
            'jenis': 'sampul',
            'layout': 'putih',
            'judul_penuh': True,
            'skala_subjudul': 0.88,
            'foto': 'foto/kepala-rakor.jpg',
            'kredit': 'Foto: Komunikasi Kebencanaan BNPB, Ratna Riadhini Darmawan, Medan, 16 November 2026',
            'kota': 'Jakarta',
            'subjudul': 'Arahan Kepala BNPB dan Kesiapsiagaan Menghadapi Puncak Musim Hujan 2026/2027',
            'penyaji': {
                'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)',
                'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana',
            },
            'kepada': 'Disampaikan kepada Mendagri dan Pimpinan K/L serta Kepala Daerah',
        },
        {'jenis': 'daftar-isi'},

        # ---------------- BAGIAN 1 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 1},
        {
            'jenis': 'kesimpulan',
            'jenis_slide': 'navigasi',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Ringkasan kondisi hidrometeorologi s.d. 29 November 2026 serta kesiapsiagaan per provinsi.',
            'cut_off': False,
            'sumber': 'Pusdatinkom, DIBI, BMKG, dan Pusdalops BNPB s.d. 29 November 2026',
            'judul': 'Puncak hujan akhir November menuntut aksi dini kepala daerah dan penetapan status Siaga Darurat',
            'skala_isi': 1.05,
            'kartu': [
                {
                    'label': 'Bencana 2026',
                    'ikon': 'banjir',
                    'warna': 'merah',
                    'judul': '{{angka:bnpb28.total}} kejadian tercatat',
                    'isi': 'Hingga 28 November dominan hidrometeorologi ({{angka:bnpb28.hidro_pct|fmt=2}}%); korban meninggal dan hilang {{angka:bnpb28.korban}} jiwa.',
                },
                {
                    'label': 'Prakiraan tiga hari',
                    'ikon': 'peringatan',
                    'warna': 'oranye',
                    'judul': '{{angka:prak.awas_prov}} provinsi status Awas',
                    'isi': 'Sebanyak {{angka:prak.jiwa_jt|fmt=2}} juta jiwa bermukim di {{angka:prak.kec_tot}} kecamatan berstatus Awas dan Siaga banjir.',
                },
                {
                    'label': 'Peringatan BMKG',
                    'ikon': 'cuaca-ekstrem',
                    'warna': 'navy',
                    'judul': '{{angka:bmkg.siaga_prov}} provinsi Siaga lebat',
                    'isi': 'Sepekan hingga 3 Desember plus Dasarian III ({{angka:bmkg.das3_awas}} kabupaten Awas dan {{angka:bmkg.das3_siaga}} provinsi Siaga).',
                },
                {
                    'label': 'Kapasitas & desa',
                    'ikon': 'kapasitas',
                    'warna': 'navy',
                    'judul': '{{angka:dep1.ikd_rendah_pct|fmt=1}}% kab/kota IKD rendah',
                    'isi': 'Dari {{angka:dep1.kab_ikd}} kab/kota, terpetakan {{angka:dep2.desa_isolir}} desa rawan terisolir serta {{angka:dep2.bpbd}} kantor BPBD.',
                },
                {
                    'label': 'Peringatan & apel',
                    'ikon': 'prabencana',
                    'warna': 'navy',
                    'judul': '{{angka:ews.sirene}} sirene EWS terpasang',
                    'isi': 'Menjangkau {{angka:ews.prov}} provinsi disertai Apel Kesiapsiagaan dan {{angka:mit.uld}} layanan disabilitas.',
                },
                {
                    'label': 'Status & OMC Aceh',
                    'ikon': 'tanggap-darurat',
                    'warna': 'oranye',
                    'judul': '{{angka:dep3.sk_aktif}} SK darurat aktif',
                    'isi': 'Operasi {{angka:omc28.sorti}} sorti OMC Aceh menurunkan hujan {{angka:omc28.hujan_turun|fmt=2}}% dan kejadian {{angka:omc28.kej_turun|fmt=2}}%.',
                },
                {
                    'label': 'Logistik penyangga',
                    'ikon': 'infrastruktur',
                    'warna': 'navy',
                    'judul': '{{angka:dep4.pra_prov}} provinsi terpetakan',
                    'isi': 'Stok BPBD dan Poslog terdata mencakup {{angka:dep4.perahu}} perahu serta {{angka:dep4.pompa}} pompa air.',
                },
                {
                    'label': 'Beban pemulihan',
                    'ikon': 'rumah',
                    'warna': 'navy',
                    'judul': '{{angka:bnpb28.rtot}} rumah rusak',
                    'isi': 'Ditambah {{angka:bnpb28.fasum}} fasilitas umum rusak; {{angka:dep5.trans_prov}} provinsi berstatus Transisi Pemulihan.',
                },
            ],
            'arahan': {
                'label': 'Penekanan arahan Rakor',
                'ikon': 'regulasi',
                'teks': 'Penetapan SK Siaga Darurat sebagai jembatan dukungan pusat ke daerah beserta pemutakhiran LogPal dan pengamanan desa terisolir',
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'peta',
            'judul_bentuk': 'temuan',
            'rasio': 0.68,
            'pesan': 'Hingga 28 November 2026 tercatat 2.498 kejadian bencana di seluruh Indonesia dengan dominasi hidrometeorologi.',
            'cut_off': False,
            'sumber': 'Infografis Bencana Indonesia BNPB, 1 Januari s.d. 28 November 2026',
            'judul': 'Sebanyak {{angka:bnpb28.total}} kejadian bencana tercatat hingga 28 November 2026 dengan dominasi {{angka:bnpb28.hidro_pct|fmt=2}}% hidrometeorologi',
            'utama': {
                'judul': 'Sebaran kejadian bencana seluruh {{angka:nas.prov}} provinsi s.d. 28 November 2026',
                'ikon': 'wilayah',
                'gambar': True,
                'peta': {
                    'mode': 'koroplet',
                    'tingkat': 'provinsi',
                    'skala': 'air',
                    'ambang': [30, 60, 120, 200],
                    'satuan': 'Total kejadian bencana 1 Jan s.d. 28 Nov 2026',
                    'label': 6,
                    'label_juga': ['Aceh', 'Sulawesi Selatan'],
                    'data': {
                        'csv': 'data/csv/peta_kejadian_28nov.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'kejadian', 'kepala': 'Kejadian', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_28NOV,
                    },
                },
            },
            'panel': {
                'judul': 'Dampak nasional s.d. 28 Nov 2026',
                'ikon': 'data',
                'nada': 'netral',
                'angka_besar': {
                    'mode': 'kartu',
                    'tata': 'kisi',
                    'kolom': 1,
                    'latar': 'tint',
                    'kartu': [
                        {'nilai': '{{angka:bnpb28.korban}}', 'satuan': 'jiwa', 'label': 'Meninggal ({{angka:bnpb28.meninggal}}) & hilang ({{angka:bnpb28.hilang}})', 'ikon': 'jiwa'},
                        {'nilai': '{{angka:bnpb28.mengungsi_jt|fmt=2}}', 'satuan': 'juta jiwa', 'label': 'Menderita dan mengungsi', 'ikon': 'pengungsi'},
                        {'nilai': '{{angka:bnpb28.rtot}}', 'satuan': 'rumah', 'label': 'Rusak beserta {{angka:bnpb28.fasum}} fasum', 'ikon': 'rumah'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.64,
            'pesan': 'Komposisi banjir, cuaca ekstrem, dan longsor berbeda antarprovinsi disertai 25 kejadian baru hingga 29 November.',
            'cut_off': False,
            'sumber': 'DIBI BNPB s.d. 23 November 2026 dan Laporan Harian Pusdalops BNPB (29 November 2026)',
            'judul': 'Jawa Barat mencatat {{angka:hid.jabar}} kejadian dan Jawa Tengah {{angka:hid.jateng}} kejadian basah, disertai {{angka:koord29.kej}} kejadian hingga 29 November',
            'utama': {
                'judul': 'Komposisi hidrometeorologi basah {{angka:hid.top10_n}} provinsi terbanyak (DIBI 23 Nov)',
                'ikon': 'banjir',
                'gambar': True,
                'subjudul_grafik': 'Total {{angka:hid.total}} kejadian basah ({{angka:hid.banjir}} banjir, {{angka:hid.cuaca}} cuaca ekstrem, {{angka:hid.longsor}} longsor)',
                'kolom_tumpuk': {
                    'warna': ['skala.air.5', 'oranye', 'kategori.geologi'],
                    'data': {
                        'csv': 'data/csv/top10_komposisi_2026.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'banjir', 'kepala': 'Banjir', 'fmt': '0'},
                            {'nama': 'cuaca', 'kepala': 'Cuaca ekstrem', 'fmt': '0'},
                            {'nama': 'longsor', 'kepala': 'Tanah longsor', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DIBI,
                    },
                },
            },
            'panel': {
                'judul': 'Kejadian aktif 28-29 November 2026',
                'ikon': 'tanggap-darurat',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'banjir', 'judul': 'Aceh', 'isi': 'Banjir Aceh Singkil ({{angka:koord29.aceh_singkil}} jiwa terdampak) serta Aceh Tenggara; OMC aktif mendampingi.'},
                        {'ikon': 'banjir', 'judul': 'Sumatera Utara', 'isi': 'Banjir Labuhanbatu Selatan ({{angka:koord29.labusel}} KK) serta kejadian di Tapanuli dan Nias.'},
                        {'ikon': 'longsor', 'judul': 'Jawa Tengah', 'isi': 'Longsor Kab. Banjarnegara berstatus Tanggap Darurat dengan pencarian korban tertimbun.'},
                        {'ikon': 'wilayah', 'judul': 'Jabar dan Jatim–Kalbar', 'isi': 'Longsor dan banjir di Sukabumi (Siaga Prov) serta Landak dan Trenggalek dalam penanganan.'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'panel',
            'judul_bentuk': 'temuan',
            'rasio': 0.52,
            'pesan': 'Pengamatan hujan ekstrem dan peringatan sepekan serta Dasarian III BMKG menuntut kewaspadaan pemda.',
            'cut_off': False,
            'sumber': SUMBER_BMKG,
            'judul': 'BMKG menetapkan {{angka:bmkg.siaga_prov}} provinsi Siaga sepekan dan {{angka:bmkg.das3_awas}} kabupaten Awas Dasarian III dengan hujan mencapai {{angka:bmkg.bali_mm|fmt=1}} mm',
            'utama': {
                'judul': 'Curah hujan harian tertinggi akhir November 2026',
                'ikon': 'cuaca-ekstrem',
                'gambar': True,
                'lollipop': {
                    'satuan': 'Milimeter per hari (stasiun pengamatan BMKG)',
                    'data': {
                        'csv': 'data/csv/bmkg_hujan_pengamatan.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'mm', 'kepala': 'Curah hujan (mm)', 'fmt': '1'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_BMKG,
                    },
                },
            },
            'panel': {
                'judul': 'Dinamika atmosfer dan peringatan BMKG',
                'ikon': 'peringatan',
                'nada': 'kendala',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'cuaca-ekstrem', 'judul': 'Global dan regional', 'isi': 'El Nino (+{{angka:iklim.enso|fmt=2}}) serta IOD (+{{angka:iklim.iod|fmt=2}}) aktif; gelombang MJO dan Rossby memicu hujan.'},
                        {'ikon': 'peringatan', 'judul': 'Sirkulasi siklonik', 'isi': 'Terpantau di barat Aceh serta Samudra Hindia barat Bengkulu bersama Laut Jawa dan Laut Maluku.'},
                        {'ikon': 'banjir', 'judul': 'Sepekan {{angka:bmkg.siaga_prov}} Siaga', 'isi': 'Berlaku s.d. 3 Desember 2026 disertai {{angka:bmkg.waspada_prov}} provinsi Waspada hujan sedang.'},
                        {'ikon': 'cuaca-ekstrem', 'judul': 'Dasarian III ({{angka:bmkg.das3_awas}} Awas)', 'isi': 'Hujan sangat tinggi akhir November di Kab. Lebak dan Sukabumi serta Siaga di {{angka:bmkg.das3_siaga}} provinsi.'},
                    ],
                },
            },
        },
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.66,
            'pesan': 'Prakiraan 72 jam menempatkan empat provinsi pada status Awas banjir.',
            'cut_off': True,
            'sumber': SUMBER_PRAK,
            'judul': 'Prakiraan {{angka:prak.jam}} jam menandai {{angka:prak.awas_prov}} provinsi berstatus Awas dan {{angka:prak.siaga_prov}} provinsi Siaga dengan {{angka:prak.kej_aktif}} kejadian aktif',
            'tabel': {
                'judul_panel': 'Dua belas provinsi terpapar prakiraan tertinggi (29 Nov 2026)',
                'ikon': 'banjir',
                'peringkat': True,
                'skala_huruf': 1.0,
                'sorot_baris': ['Sumatera Utara', 'Sumatera Selatan', 'Aceh', 'Bengkulu'],
                'data': {
                    'csv': 'data/csv/prakiraan_72jam_top12.csv',
                    'kolom': [
                        {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 1.8},
                        {'nama': 'status', 'kepala': 'Status', 'rata': 'c', 'bobot': 0.8},
                        {'nama': 'aktif', 'kepala': 'Aktif', 'fmt': '0', 'bobot': 0.6},
                        {'nama': 'hujan', 'kepala': 'Hujan (mm)', 'fmt': '1', 'bobot': 0.9},
                        {'nama': 'kec', 'kepala': 'Kec.', 'fmt': '0', 'bobot': 0.6},
                        {'nama': 'jiwa_juta', 'kepala': 'Terpapar (jt)', 'fmt': '2', 'bobot': 0.9},
                    ],
                    'keyakinan': 'resmi',
                    'sumber': SUMBER_PRAK,
                },
            },
            'panel': {
                'judul': 'Fokus {{angka:prak.awas_prov}} provinsi status Awas',
                'ikon': 'peringatan',
                'nada': 'bahaya',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'banjir', 'judul': 'Sumut dan Sumsel', 'isi': 'Dua puluh kejadian aktif dengan hujan tiga hari melebihi seratus empat puluh mm.'},
                        {'ikon': 'banjir', 'judul': 'Aceh dan Bengkulu', 'isi': 'Curah hujan prakiraan menembus seratus delapan puluh mm di wilayah hulu.'},
                        {'ikon': 'banjir', 'judul': 'Kalbar dan Riau', 'isi': 'Status Siaga menandai perluasan potensi banjir ke Kalimantan serta pesisir timur Sumatera.'},
                        {'ikon': 'peringatan', 'judul': 'Sebaran nasional', 'isi': 'Tercatat {{angka:prak.awas_kec}} kecamatan Awas dan {{angka:prak.siaga_kec}} kecamatan Siaga banjir.'},
                    ],
                },
            },
        },

        # ---------------- BAGIAN 2 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 2},
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'matriks',
            'judul_bentuk': 'temuan',
            'rasio': 0.66,
            'pesan': 'Pemetaan InaRISK menunjukkan ketimpangan paparan penduduk terhadap Indeks Kapasitas Daerah per provinsi.',
            'cut_off': False,
            'sumber': SUMBER_DEP1,
            'judul': 'Sebanyak {{angka:dep1.ikd_rendah}} dari {{angka:dep1.kab_ikd}} kab/kota masih berkapasitas rendah di tengah {{angka:dep1.papar_bjr_jt|fmt=1}} juta jiwa terpapar banjir',
            'utama': {
                'judul': 'Posisi {{angka:nas.prov}} provinsi: IKD terhadap paparan penduduk',
                'ikon': 'peringatan',
                'gambar': True,
                'matriks': {
                    'sumbu_x': 'Rerata Indeks Kapasitas Daerah (IKD)',
                    'sumbu_y': 'Penduduk terpapar risiko sedang hingga tinggi banjir dan longsor (juta jiwa)',
                    'batas_x': 'rerata',
                    'batas_y': 'rerata',
                    'kuadran': ['Paparan tinggi, kapasitas rendah', 'Paparan tinggi, kapasitas kuat', 'Paparan rendah, kapasitas rendah', 'Paparan rendah, kapasitas kuat'],
                    'sorot': ['Sumatera Utara', 'Jawa Timur', 'Jawa Barat', 'Jawa Tengah', 'Aceh', 'Sulawesi Selatan'],
                    'data': {
                        'csv': 'data/csv/deputi1_ikd_paparan.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'ikd', 'kepala': 'IKD', 'fmt': '3'},
                            {'nama': 'terpapar_juta', 'kepala': 'Terpapar (juta)', 'fmt': '2'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DEP1,
                    },
                },
            },
            'panel': {
                'judul': 'Risiko dan RPBD serta mitigasi prioritas',
                'ikon': 'regulasi',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'peringatan', 'judul': 'Paparan longsor', 'isi': 'Sebanyak {{angka:dep1.papar_lng_jt|fmt=1}} juta jiwa bermukim di zona longsor sedang hingga tinggi.'},
                        {'ikon': 'wilayah', 'judul': 'Kesenjangan luar Jawa', 'isi': 'Mayoritas kab/kota luar Jawa masih berada pada kelas IKD rendah (lihat Lampiran).'},
                        {'ikon': 'infrastruktur', 'judul': '{{angka:mit.rpjmn}} lokasi RPJMN', 'isi': 'Rekomendasi mitigasi infrastruktur berketahanan berjalan bersama pembinaan RPBD.'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.62,
            'pesan': 'Kabupaten rawan puncak musim dan 259 desa terisolir diperkuat dengan Apel Kesiapsiagaan dan 99 sirene EWS.',
            'cut_off': False,
            'sumber': SUMBER_DEP2,
            'judul': 'Sebanyak {{angka:dep2.kab_siaga}} kab/kota rawan dan {{angka:dep2.desa_isolir}} desa terisolir diperkuat {{angka:ews.sirene}} sirene EWS di {{angka:ews.prov}} provinsi serta Apel Kesiapsiagaan',
            'utama': {
                'judul': 'Dua belas provinsi dengan desa rawan terisolir terbanyak',
                'ikon': 'wilayah',
                'gambar': True,
                'lollipop': {
                    'satuan': 'Jumlah desa berpotensi terisolir yang terpetakan dari logbook Pusdalops',
                    'sorot': 'Aceh',
                    'data': {
                        'csv': 'data/csv/deputi2_desa_terisolir.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'desa', 'kepala': 'Desa terisolir', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DEP2,
                    },
                },
            },
            'panel': {
                'judul': 'Pencegahan beserta apel dan EWS terpadu',
                'ikon': 'peringatan',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'peringatan', 'judul': 'Desa isolir & BPBD', 'isi': 'Aceh ({{angka:dep2.aceh_isolir}} desa) dan Jateng ({{angka:dep2.jateng_isolir}} desa) dikawal {{angka:dep2.bpbd}} BPBD serta {{angka:mit.uld}} ULD-PB.'},
                        {'ikon': 'prabencana', 'judul': 'Apel & {{angka:mit.renkon}} Renkon', 'isi': 'Gelar pasukan TRC dan uji perahu/pompa disertai RPKB serta Destana.'},
                        {'ikon': 'data', 'judul': 'SOP EWS terpadu', 'isi': 'BMKG (cuaca) bersama KemPU (TMA sungai) terhubung ke komando BNPB/BPBD.'},
                        {'ikon': 'lembaga', 'judul': '{{angka:ews.sirene}} sirene ({{angka:ews.kab}} kab)', 'isi': 'Sebanyak {{angka:ews.banjir}} lokasi banjir dan {{angka:ews.tsunami}} tsunami serta gunung api dihibahkan ke BPBD.'},
                    ],
                },
            },
        },
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.64,
            'pesan': 'Sebanyak 115 SK darurat aktif di 25 provinsi dan 5 provinsi/21 kab/kota terpetakan Siaga Darurat Pusdalops.',
            'cut_off': False,
            'sumber': 'Status Keadaan Darurat BNPB beserta Pusdalops dan Perban BNPB Nomor 11 Tahun 2025',
            'judul': 'Sebanyak {{angka:dep3.sk_aktif}} SK keadaan darurat aktif di {{angka:dep3.sk_prov}} provinsi dengan penguatan sistem komando Pusdalops',
            'tabel': {
                'judul_panel': 'Dua belas provinsi dengan SK darurat aktif terbanyak 30 Nov 2026',
                'ikon': 'tanggap-darurat',
                'peringkat': True,
                'skala_huruf': 1.0,
                'data': {
                    'csv': 'data/csv/sk_darurat_top12.csv',
                    'kolom': [
                        {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 1.9},
                        {'nama': 'wilayah', 'kepala': 'Wilayah', 'rata': 'c', 'bobot': 0.85},
                        {'nama': 'siaga', 'kepala': 'Siaga', 'fmt': '0', 'bobot': 0.6},
                        {'nama': 'tanggap', 'kepala': 'Tanggap', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'transisi', 'kepala': 'Transisi', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'total', 'kepala': 'Total SK', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'omc', 'kepala': 'OMC', 'fmt': '0', 'bobot': 0.55},
                    ],
                    'keyakinan': 'resmi',
                    'sumber': SUMBER_DEP3,
                },
            },
            'panel': {
                'judul': 'Komando Pusdalops dan komposisi SK',
                'ikon': 'lembaga',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'prabencana', 'judul': '{{angka:dep3.sk_siaga}} SK Siaga Darurat', 'isi': 'Peta Pusdalops menandai {{angka:dep3.pusd_prov}} provinsi dan {{angka:dep3.pusd_kab}} kab/kota bersiaga awal.'},
                        {'ikon': 'tanggap-darurat', 'judul': '{{angka:dep3.sk_tanggap}} Tanggap & {{angka:dep3.sk_transisi}} Transisi', 'isi': 'Penanganan darurat aktif berjalan di daerah banjir serta longsor berlanjut.'},
                        {'ikon': 'data', 'judul': 'Komando Pusdalops', 'isi': 'SKPDB satu pintu mengintegrasikan sensor BMKG-TMA lewat lima tahap respon.'},
                        {'ikon': 'wilayah', 'judul': 'Kawal {{angka:nas.prov}} provinsi', 'isi': 'Pengendalian operasi wilayah mengawal seluruh daerah (lihat Lampiran).'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.62,
            'pesan': 'Operasi Modifikasi Cuaca di Aceh menurunkan curah hujan 26,97% dan kejadian bencana 50,91% hingga 28 November.',
            'cut_off': False,
            'sumber': 'BMKG Modifikasi Cuaca, Laporan OMC BNPB-TNI AU 28 Nov 2026, dan Pusdalops',
            'judul': 'Operasi modifikasi cuaca Aceh mencatat {{angka:omc28.sorti}} sorti dan memangkas curah hujan {{angka:omc28.hujan_turun|fmt=2}}% serta kejadian {{angka:omc28.kej_turun|fmt=2}}%',
            'utama': {
                'judul': 'Sebanyak {{angka:dep3.omc_ch}} OMC hujan & {{angka:dep3.omc_bnpb}} dukungan BNPB di {{angka:dep3.omc_prov}} provinsi (2026)',
                'ikon': 'cuaca-ekstrem',
                'gambar': True,
                'lollipop': {
                    'satuan': 'Jumlah periode operasi modifikasi cuaca tercatat sepanjang 2026',
                    'data': {
                        'csv': 'data/csv/deputi3_omc_2026.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'operasi', 'kepala': 'Operasi', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DEP3,
                    },
                },
            },
            'panel': {
                'judul': 'Capaian OMC 28-29 November 2026',
                'ikon': 'data',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'cuaca-ekstrem', 'judul': 'Aceh ({{angka:omc28.ton|fmt=1}} ton semai)', 'isi': 'Posko SIM {{angka:omc28.sim_sorti}} sorti (PK-SNK) serta Soewondo {{angka:omc28.soewondo_sorti}} sorti menurunkan kejadian dari {{angka:omc28.kej_awal}} ke {{angka:omc28.kej_akhir}}.'},
                        {'ikon': 'banjir', 'judul': 'Sumut ({{angka:omc28.sumut_sorti}} sorti 28 Nov)', 'isi': 'Posko Silangit dan Kualanamu memprioritaskan Tapanuli; CASA Soewondo aktif s.d. 30 Nov.'},
                        {'ikon': 'regulasi', 'judul': 'Perluasan & tambah CASA', 'isi': 'Usulan lanjut PK-SNK s.d. 3 Desember di Aceh dan rencana tambah satu CASA TNI AU di Sumbar.'},
                    ],
                },
            },
        },
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.65,
            'pesan': 'Persediaan logistik dan peralatan BPBD/Poslog mencakup 65 perahu dan 266 pompa di 10 provinsi serta 27 provinsi pra-pemusim.',
            'cut_off': False,
            'sumber': SUMBER_DEP4,
            'judul': 'Penyiagaan logistik dan peralatan mencapai {{angka:dep4.perahu}} perahu serta {{angka:dep4.pompa}} pompa di {{angka:dep4.lg_prov}} provinsi dengan {{angka:dep4.pra_prov}} profil pra-pemusim',
            'tabel': {
                'judul_panel': 'Persediaan peralatan dan logistik BPBD dan Poslog per provinsi',
                'ikon': 'infrastruktur',
                'peringkat': False,
                'skala_huruf': 1.0,
                'data': {
                    'csv': 'data/csv/deputi4_logpal_prov.csv',
                    'kolom': [
                        {'nama': 'provinsi', 'kepala': 'Provinsi / Poslog', 'rata': 'l', 'bobot': 2.0},
                        {'nama': 'perahu', 'kepala': 'Perahu', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'pompa', 'kepala': 'Pompa', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'genset', 'kepala': 'Genset', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'tenda', 'kepala': 'Tenda', 'fmt': '0', 'bobot': 0.7},
                        {'nama': 'matras', 'kepala': 'Matras', 'fmt': '0', 'bobot': 0.8},
                        {'nama': 'selimut', 'kepala': 'Selimut', 'fmt': '0', 'bobot': 0.8},
                    ],
                    'keyakinan': 'resmi',
                    'sumber': SUMBER_DEP4,
                },
            },
            'panel': {
                'judul': 'Penyangga gudang dan hibah daerah',
                'ikon': 'tanggap-darurat',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'infrastruktur', 'judul': 'Gudang penyangga', 'isi': 'UPT Padang bersama Kualanamu memasok ulang Aceh beserta Sumut dan Sumbar.'},
                        {'ikon': 'tanggap-darurat', 'judul': 'Bantuan LogPal', 'isi': 'Disalurkan ke {{angka:dep4.hibah_unit}} unit pemda di {{angka:dep4.hibah_prov}} provinsi.'},
                        {'ikon': 'data', 'judul': 'Profil pra-pemusim', 'isi': 'Sebanyak {{angka:dep4.pra_prov}} provinsi memiliki profil kebutuhan logpal tahunan.'},
                        {'ikon': 'peringatan', 'judul': 'Pembaruan stok BPBD', 'isi': 'BPBD provinsi memperbarui stok melalui INALOGPAL sebelum Desember.'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.64,
            'pesan': 'Kerusakan rumah hingga 28 November mencapai 162.164 unit disertai 4.533 fasilitas umum dengan 8 provinsi berstatus Transisi.',
            'cut_off': False,
            'sumber': 'Infografis BNPB 28 Nov 2026, DIBI 23 Nov 2026, dan Status Darurat BNPB',
            'judul': 'Kerusakan 2026 menembus {{angka:bnpb28.rtot}} unit rumah dan {{angka:bnpb28.fasum}} fasilitas umum dengan {{angka:dep5.trans_prov}} provinsi berstatus Transisi Pemulihan',
            'utama': {
                'judul': 'Delapan provinsi kerusakan rumah terbanyak (rinci DIBI s.d. 23 Nov)',
                'ikon': 'rumah',
                'gambar': True,
                'subjudul_grafik': 'Rinci DIBI {{angka:dep5.rb}} RB, {{angka:dep5.rs}} RS, {{angka:dep5.rr}} RR (update nasional 28 Nov di panel)',
                'kolom_tumpuk': {
                    'warna': ['merah', 'oranye', 'skala.air.3'],
                    'data': {
                        'csv': 'data/csv/deputi5_rumah_rusak_2026.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'rb', 'kepala': 'Rusak berat', 'fmt': '0'},
                            {'nama': 'rs', 'kepala': 'Rusak sedang', 'fmt': '0'},
                            {'nama': 'rr', 'kepala': 'Rusak ringan', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DIBI,
                    },
                },
            },
            'panel': {
                'judul': 'Update kerusakan 28 Nov & pemulihan',
                'ikon': 'kapasitas',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'rumah', 'judul': 'Rumah rusak (28 Nov)', 'isi': 'Tercatat {{angka:bnpb28.rb}} RB dan {{angka:bnpb28.rs}} RS beserta {{angka:bnpb28.rr}} RR.'},
                        {'ikon': 'infrastruktur', 'judul': 'Fasilitas umum rusak', 'isi': 'Meliputi {{angka:bnpb28.pendidikan}} sekolah serta {{angka:bnpb28.ibadat}} rumah ibadat plus {{angka:bnpb28.kantor}} kantor dan {{angka:bnpb28.jembatan}} jembatan.'},
                        {'ikon': 'pembiayaan', 'judul': 'Jitupasna & verifikasi', 'isi': 'Pendataan by name by address menjadi syarat hibah stimulan pemulihan.'},
                    ],
                },
            },
        },

        # ---------------- BAGIAN 3 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 3},
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.65,
            'pesan': 'Status Siaga Darurat menjembatani fase kesiapsiagaan dan tanggap darurat agar dukungan pusat masuk lebih awal.',
            'cut_off': False,
            'sumber': SUMBER_HUKUM,
            'judul': 'Status Siaga Darurat menjembatani kesiapsiagaan dan tanggap darurat dengan penetapan berjenjang dalam {{angka:dar.jam_rakor}} jam',
            'tabel': {
                'judul_panel': 'Perbedaan Status Siaga Darurat (bridging) dengan Tanggap Darurat',
                'ikon': 'regulasi',
                'peringkat': False,
                'skala_huruf': 0.96,
                'data': {
                    'csv': 'data/csv/perbandingan_status_darurat.csv',
                    'kolom': [
                        {'nama': 'aspek', 'kepala': 'Aspek', 'rata': 'l', 'bobot': 1.25},
                        {'nama': 'siaga', 'kepala': 'Siaga Darurat (Bridging)', 'rata': 'l', 'bobot': 2.25},
                        {'nama': 'tanggap', 'kepala': 'Tanggap Darurat', 'rata': 'l', 'bobot': 2.25},
                    ],
                    'keyakinan': 'resmi',
                    'sumber': SUMBER_HUKUM,
                },
            },
            'panel': {
                'judul': 'Prosedur penetapan & syarat dukungan',
                'ikon': 'lembaga',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'prabencana', 'judul': 'Kab/kota ({{angka:dar.jam_rakor}} jam)', 'isi': 'Kaji cepat dan rakor maksimal {{angka:dar.jam_rakor}} jam; SK berlaku {{angka:dar.kab_min}}–{{angka:dar.kab_maks}} hari.'},
                        {'ikon': 'wilayah', 'judul': 'Naik ke provinsi', 'isi': 'Surat ketidakmampuan bupati dijawab SK Gubernur ({{angka:dar.prov_min}}–{{angka:dar.prov_maks}} hari).'},
                        {'ikon': 'pembiayaan', 'judul': 'Syarat DSP pusat', 'isi': 'Laporan maksimal {{angka:dar.hari_dsp}} hari berisi SK status bersama RAB dan kajian.'},
                        {'ikon': 'regulasi', 'judul': 'BTT APBD & kemudahan', 'isi': 'SK Kepala Daerah membuka pencairan BTT serta kemudahan akses darurat.'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'panel',
            'judul_bentuk': 'temuan',
            'rasio': 1.0,
            'pesan': 'Bentuk dukungan pusat dan daerah dipadukan lintas K/L untuk daerah yang menetapkan status darurat.',
            'cut_off': False,
            'sumber': 'UU Nomor 24/2007 & Perban DSP BNPB',
            'judul': 'Dukungan pusat bagi {{angka:nas.prov}} provinsi dipadukan lintas kementerian dan lembaga saat Siaga hingga Tanggap Darurat',
            'foto_sisi': {
                'foto': 'foto/kepala-arahan.jpg',
                'sisi': 'kiri',
                'lebar': 0.34,
                'keterangan': 'Kepala BNPB memberi arahan kesiapsiagaan operasi darurat.',
                'kredit': 'Foto: Komunikasi Kebencanaan BNPB, Danung Arifin, Lanud Halim Perdanakusuma, 18 Oktober 2026',
            },
            'utama': {
                'judul': 'Bentuk dukungan terpadu lintas tingkat dan kementerian',
                'ikon': 'lembaga',
                'kolom_teks': {
                    'mode': 'kartu',
                    'kolom': [
                        {
                            'judul': 'Dukungan BNPB',
                            'isi': 'Pengerahan TRC dan komando satu pintu (SKPDB) bersama OMC berdasar SK status serta pasokan perahu/pompa dan dukungan Dana Siap Pakai.',
                        },
                        {
                            'judul': 'BMKG & KemPU–BRIN',
                            'isi': 'BMKG memasok peringatan dini real-time dan bersama BRIN mendukung OMC; Kementerian PU menyiagakan sensor TMA sungai serta pompa dan tanggul kritis.',
                        },
                        {
                            'judul': 'TNI–POLRI & Basarnas',
                            'isi': 'Mobilisasi personel dan armada rescue bersama pengamanan lokasi terdampak serta operasi pencarian dan pertolongan maupun dapur umum lapangan.',
                        },
                        {
                            'judul': 'Kemendagri & K/L',
                            'isi': 'Kemendagri mengawal edaran kesiapsiagaan pemda serta BTT APBD; Kemensos dan Kemenkes membuka logistik pengungsi serta layanan medis darurat.',
                        },
                    ],
                },
            },
        },

        # ---------------- BAGIAN 4 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 4},
        {
            'jenis': 'rekomendasi',
            'jenis_slide': 'rekomendasi',
            'judul_bentuk': 'temuan',
            'seri': 'keputusan',
            'keputusan': True,
            'pesan': 'Lima penekanan arahan Kepala BNPB dan tindak lanjut konkret bagi seluruh Kepala Daerah.',
            'cut_off': False,
            'skala_huruf': 1.04,
            'sumber': 'Arahan Kepala BNPB mengacu SE Kepala BNPB Nomor 4 Tahun 2026 dan Perban Nomor 4 Tahun 2020',
            'judul': 'Sebanyak {{angka:rek.jumlah}} arahan operasional Kepala BNPB kepada Gubernur serta Bupati dan Walikota menghadapi puncak musim hujan 2026/2027',
            'rekomendasi': [
                {
                    'kode': 'R-1',
                    'jenis': 'regulasi',
                    'ikon': 'regulasi',
                    'langkah': 'Tetapkan status Siaga Darurat dini',
                    'rincian': 'Daerah di {{angka:prak.awas_prov}} provinsi Awas dan {{angka:bmkg.siaga_prov}} provinsi Siaga lebat menetapkan SK Siaga Darurat (mengacu SE Kepala BNPB Nomor 4 Tahun 2026) sebagai jembatan masuknya dukungan pusat dan BTT.',
                    'lembaga': ['Gubernur dan Bupati/Walikota', 'Kemendagri'],
                    'waktu': '100-hari',
                    'tenggat': 'Maksimal {{angka:rek.hari_siaga}} hari pascarakor',
                    'dasar': 'slide 17',
                    'risiko': 'Keterlambatan penetapan SK menghambat aktivasi OMC serta pencairan DSP dan BTT daerah.',
                },
                {
                    'kode': 'R-2',
                    'jenis': 'infrastruktur',
                    'ikon': 'peringatan',
                    'langkah': 'Uji kesiapan & aktifkan Pusdalops {{angka:dar.jam_rakor}} jam',
                    'rincian': 'Sambungkan pemantauan BMKG dan TMA sungai ke Posko Daerah dengan ambang batas evakuasi beserta uji gelar alat rescue dan {{angka:ews.sirene}} sirene EWS menindaklanjuti hasil evaluasi.',
                    'lembaga': ['BPBD Provinsi/Kab/Kota', 'BNPB & KemPU'],
                    'waktu': '100-hari',
                    'tenggat': 'Maksimal {{angka:rek.hari_posko}} hari pascarakor',
                    'dasar': 'slide 11',
                    'risiko': 'Komando pasif dan sirene tidak terawat menunda evakuasi dini saat debit sungai naik cepat.',
                },
                {
                    'kode': 'R-3',
                    'jenis': 'data',
                    'ikon': 'data',
                    'langkah': 'Tutup gap LogPal & amankan {{angka:dep2.desa_isolir}} desa',
                    'rincian': 'Lengkapi kesenjangan SDM serta perbarui posisi perahu/pompa/tenda di INALOGPAL; siapkan alat angkut air dan komunikasi darurat plus cadangan pangan di {{angka:dep2.desa_isolir}} desa terisolir.',
                    'lembaga': ['Bupati/Walikota & BPBD', 'BNPB'],
                    'waktu': '100-hari',
                    'tenggat': 'Sebelum puncak hujan Desember 2026',
                    'dasar': 'slide 14',
                    'risiko': 'Kekosongan data stok BPBD serta desa terputus menghambat distribusi bantuan darurat.',
                },
                {
                    'kode': 'R-4',
                    'jenis': 'kapasitas',
                    'ikon': 'cuaca-ekstrem',
                    'langkah': 'Ajukan OMC berbasis SK dan evaluasi BMKG',
                    'rincian': 'Perluas pengurangan hujan berbasis SK Siaga Darurat ke daerah rawan banjir dan longsor (termasuk kelanjutan posko Aceh serta perluasan Sumut dan rencana tambahan Sumbar) bersama K/L.',
                    'lembaga': ['Pemda Rawan', 'BNPB & BMKG'],
                    'waktu': '100-hari',
                    'tenggat': 'Berjalan {{angka:rek.hari_omc}} hari selama puncak musim',
                    'dasar': 'slide 13',
                    'risiko': 'Tanpa permohonan berbasis SK status, dukungan armada OMC tidak dapat segera diarahkan.',
                },
                {
                    'kode': 'R-5',
                    'jenis': 'kapasitas',
                    'ikon': 'kapasitas',
                    'langkah': 'Naikkan IKD dan percepat Jitupasna daerah',
                    'rincian': 'Sebanyak {{angka:dep1.ikd_rendah}} kab/kota ber-IKD rendah memutakhirkan RPBD/Renkon; daerah terdampak menuntaskan verifikasi kerusakan by name by address untuk stimulan pemulihan awal.',
                    'lembaga': ['Pemda & BPBD', 'BNPB'],
                    'waktu': '2026-2027',
                    'tenggat': 'Triwulan I tahun 2027',
                    'dasar': 'slide 10',
                    'risiko': 'Kapasitas daerah rendah dan data kerusakan lambat memperpanjang masa pemulihan warga.',
                },
            ],
        },

        # ---------------- PENUTUP ----------------
        {
            'jenis': 'penutup',
            'foto': 'foto/air-penutup-sermo.jpg',
            'kredit': 'Foto: Wikimedia Commons, Waduk Sermo, Kulon Progo, DI Yogyakarta',
            'teks': 'Terima Kasih',
            'laporan': 'Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah',
        },

        # ---------------- LAMPIRAN 38 PROVINSI ----------------
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran kejadian 28 November 2026, rincian DIBI, dan prakiraan per 38 provinsi.',
            'kode': 'L1',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'Infografis BNPB 28 Nov 2026, DIBI 23 Nov 2026, Sistem Banjir 29 Nov 2026, BMKG',
            'judul': 'Lampiran bencana 2026 dan prakiraan {{angka:prak.jam}} jam ({{angka:nas.prov}} provinsi)',
            'judul_daftar': 'Kejadian bencana dan prakiraan per provinsi',
            'data': {
                'csv': 'data/csv/L1_hidromet_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 1.8},
                    {'nama': 'kejadian_28nov', 'kepala': 'Total 28 Nov', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'banjir', 'kepala': 'Banjir (DIBI)', 'fmt': '0', 'bobot': 0.75},
                    {'nama': 'longsor', 'kepala': 'Longsor', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'cuaca', 'kepala': 'Cuaca', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'korban', 'kepala': 'MD/Hlg', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'terdampak_rb', 'kepala': 'Terdampak (rb)', 'fmt': '1', 'bobot': 0.9},
                    {'nama': 'prak72', 'kepala': 'Prakiraan', 'rata': 'c', 'bobot': 0.75},
                    {'nama': 'kec_siaga', 'kepala': 'Kec.', 'fmt': '0', 'bobot': 0.5},
                    {'nama': 'bmkg', 'kepala': 'BMKG Sepekan', 'rata': 'l', 'bobot': 1.05},
                ],
                'keyakinan': 'resmi',
                'sumber': 'Infografis BNPB 28 Nov 2026, DIBI s.d. 23 Nov 2026, Sistem Banjir 29 Nov 2026, BMKG',
            },
        },
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran paparan risiko, IKD, desa terisolir, dan BPBD seluruh 38 provinsi.',
            'kode': 'L2',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'InaRISK BNPB, Dukcapil Kemendagri, Logbook Pusdalops, Peta BPBD BNPB',
            'judul': 'Lampiran risiko dan kapasitas serta desa terisolir ({{angka:nas.prov}} provinsi)',
            'judul_daftar': 'Paparan risiko beserta IKD dan desa terisolir per provinsi',
            'data': {
                'csv': 'data/csv/L2_deputi12_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 1.9},
                    {'nama': 'papar_bjr_rb', 'kepala': 'Papar Bjr (rb)', 'fmt': '0', 'bobot': 0.95},
                    {'nama': 'papar_lng_rb', 'kepala': 'Papar Lng (rb)', 'fmt': '0', 'bobot': 0.95},
                    {'nama': 'ikd', 'kepala': 'IKD Rerata', 'fmt': '2', 'bobot': 0.75},
                    {'nama': 'ikd_ren', 'kepala': 'IKD Rnd', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'ikd_sed_tgg', 'kepala': 'IKD S/T', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'kab_rawan', 'kepala': 'Kab Rawan', 'fmt': '0', 'bobot': 0.75},
                    {'nama': 'desa_isolir', 'kepala': 'Desa Isolir', 'fmt': '0', 'bobot': 0.75},
                    {'nama': 'bpbd', 'kepala': 'BPBD', 'fmt': '0', 'bobot': 0.55},
                ],
                'keyakinan': 'resmi',
                'sumber': 'InaRISK BNPB, Dukcapil Kemendagri, Logbook Pusdalops, dan Peta BPBD BNPB',
            },
        },
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran SK status darurat aktif dan operasi modifikasi cuaca seluruh 38 provinsi.',
            'kode': 'L3',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'Status Darurat BNPB dan BMKG Modifikasi Cuaca serta Perban BNPB Nomor 11 Tahun 2025',
            'judul': 'Lampiran status darurat aktif dan OMC ({{angka:nas.prov}} provinsi)',
            'judul_daftar': 'Status darurat dan OMC per provinsi',
            'data': {
                'csv': 'data/csv/L3_deputi3_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 2.0},
                    {'nama': 'dit_wil', 'kepala': 'Wilayah Kerja', 'rata': 'c', 'bobot': 0.9},
                    {'nama': 'sk_siaga', 'kepala': 'SK Siaga', 'fmt': '0', 'bobot': 0.75},
                    {'nama': 'sk_tanggap', 'kepala': 'SK Tanggap', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'sk_transisi', 'kepala': 'SK Transisi', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'sk_total', 'kepala': 'Total SK', 'fmt': '0', 'bobot': 0.75},
                    {'nama': 'omc_ch', 'kepala': 'OMC Hujan', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'omc_bnpb', 'kepala': 'OMC BNPB', 'fmt': '0', 'bobot': 0.8},
                ],
                'keyakinan': 'resmi',
                'sumber': 'Status Keadaan Darurat BNPB, BMKG Modifikasi Cuaca 2026, Perban BNPB Nomor 11 Tahun 2025',
            },
        },
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran stok logistik BPBD dan profil pra-pemusim seluruh 38 provinsi.',
            'kode': 'L4',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'Sistem BNPB pra-pemusim bersama persediaan BPBD dan rekap LogPal',
            'judul': 'Lampiran stok logistik BPBD dan pra-pemusim ({{angka:nas.prov}} provinsi)',
            'judul_daftar': 'Logistik BPBD beserta peralatan dan pra-pemusim per provinsi',
            'data': {
                'csv': 'data/csv/L4_deputi4_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 2.0},
                    {'nama': 'pra_n', 'kepala': 'Kej. Pra-Musim', 'fmt': '0', 'bobot': 0.9},
                    {'nama': 'pra_makan', 'kepala': 'Keb. Makan/thn', 'fmt': '1', 'bobot': 0.9},
                    {'nama': 'pra_tenda', 'kepala': 'Keb. Tenda/thn', 'fmt': '1', 'bobot': 0.9},
                    {'nama': 'lg_perahu', 'kepala': 'Perahu BPBD', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'lg_pompa', 'kepala': 'Pompa BPBD', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'lg_tenda', 'kepala': 'Tenda BPBD', 'fmt': '0', 'bobot': 0.8},
                    {'nama': 'hibah_unit', 'kepala': 'Unit Hibah', 'fmt': '0', 'bobot': 0.75},
                ],
                'keyakinan': 'resmi',
                'sumber': 'Sistem BNPB pra-pemusim bersama persediaan BPBD dan rekap bantuan LogPal 2025–2026',
            },
        },
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran kerusakan rumah dan SK Transisi Darurat ke Pemulihan seluruh 38 provinsi.',
            'kode': 'L5',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'DIBI BNPB 1 Jan s.d. 23 Nov 2026 dan Status Darurat BNPB',
            'judul': 'Lampiran kerusakan rumah dan transisi pemulihan ({{angka:nas.prov}} provinsi)',
            'judul_daftar': 'Kerusakan rumah dan transisi pemulihan per provinsi',
            'data': {
                'csv': 'data/csv/L5_deputi5_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 2.4},
                    {'nama': 'rb', 'kepala': 'Rusak Berat', 'fmt': '0', 'bobot': 0.9},
                    {'nama': 'rs', 'kepala': 'Rusak Sedang', 'fmt': '0', 'bobot': 0.9},
                    {'nama': 'rr', 'kepala': 'Rusak Ringan', 'fmt': '0', 'bobot': 0.9},
                    {'nama': 'rtot', 'kepala': 'Total Rusak', 'fmt': '0', 'bobot': 0.9},
                    {'nama': 'sk_transisi', 'kepala': 'SK Transisi Aktif', 'fmt': '0', 'bobot': 0.9},
                ],
                'keyakinan': 'resmi',
                'sumber': 'DIBI BNPB 1 Januari s.d. 23 November 2026 dan Status Darurat BNPB',
            },
        },
    ],
}

(AKAR_PROYEK / 'spek' / 'rakor-hidromet-301126.json').write_text(
    json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8'
)
print('Sukses menulis angka.json, CSV, dan spek/rakor-hidromet-301126.json')
print('Total kejadian hidromet 2026:', tot_hid['total'], '| SK aktif:', tot_sk, '| OMC CH:', tot_omc_ch)
