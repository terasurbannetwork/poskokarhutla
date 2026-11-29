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
# 8. Bangun CSV untuk visual utama & 5 Lampiran (38 provinsi)
# ======================================================================

# CSV 1: Peta 38 provinsi kejadian hidromet 2026
peta_rows = [[PROV[c], hidromet_prov[c]['total']] for c in KODE_URUT]
tulis_csv('peta_kejadian_2026.csv', ['provinsi', 'kejadian'], peta_rows)

# CSV 1b: Ringkas dampak nasional 2026 (untuk panel angka_besar di slide peta)
tulis_csv('dampak_nasional_2026.csv', ['label', 'nilai', 'satuan'], [
    ['Meninggal dan hilang', tot_hid['md_hilang'], 'jiwa'],
    ['Terdampak (juta jiwa)', round(tot_hid['terdampak'] / 1e6, 2), 'juta jiwa'],
    ['Rumah rusak total', tot_hid['rtot'], 'unit'],
])

# CSV 2: Komposisi 8 provinsi terbanyak 2026 (kolom_tumpuk)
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

# CSV 5: Matriks Deputi 1 (IKD vs Jiwa Terpapar Banjir+Longsor, 38 provinsi)
matriks_rows = []
for c in KODE_URUT:
    avg_ikd = round(sum(ikd_scores[c]) / len(ikd_scores[c]), 3) if ikd_scores[c] else 0.0
    papar_jt = round((tp_prov[c]['banjir'] + tp_prov[c]['longsor']) / 1e6, 2)
    matriks_rows.append([PROV[c], avg_ikd, papar_jt])
tulis_csv('deputi1_ikd_paparan.csv', ['provinsi', 'ikd', 'terpapar_juta'], matriks_rows)

# CSV 6: Lollipop Deputi 2 (Desa berpotensi terisolir per provinsi, 12 tertinggi)
top12_isolir = sorted([c for c in KODE_URUT if sg_prov[c]['desa_terisolir'] > 0],
                      key=lambda c: -sg_prov[c]['desa_terisolir'])[:12]
tulis_csv('deputi2_desa_terisolir.csv', ['provinsi', 'desa'], [
    [PROV[c], sg_prov[c]['desa_terisolir']] for c in top12_isolir
])

# CSV 7: Kolom tumpuk Deputi 3 (SK Status Darurat Aktif 30 Nov 2026, 10 provinsi tertinggi)
top10_sd = sorted([c for c in KODE_URUT if sd_prov[c]['total'] > 0],
                  key=lambda c: -sd_prov[c]['total'])[:10]
tulis_csv('deputi3_sk_darurat_aktif.csv', ['provinsi', 'siaga', 'tanggap', 'transisi'], [
    [SHORT.get(PROV[c], PROV[c]),
     sd_prov[c]['siaga'], sd_prov[c]['tanggap'], sd_prov[c]['transisi']]
    for c in top10_sd
])

# CSV 8: Lollipop Deputi 3 (OMC Pengurangan CH & BNPB 2026 per provinsi, 12 tertinggi)
top12_omc = sorted([c for c in KODE_URUT if omc_prov[c]['total'] > 0],
                   key=lambda c: -(omc_prov[c]['kurang_ch'] * 10 + omc_prov[c]['bnpb']))[:12]
tulis_csv('deputi3_omc_2026.csv', ['provinsi', 'operasi'], [
    [PROV[c], omc_prov[c]['kurang_ch'] if omc_prov[c]['kurang_ch'] > 0 else omc_prov[c]['bnpb']]
    for c in top12_omc
])

# CSV 9: Tabel Deputi 4 (Persediaan peralatan & logistik BPBD/Poslog per provinsi terdata)
lg_order = sorted(lg_rows.keys(), key=lambda c: -(lg_rows[c]['perahu'] + lg_rows[c]['pompa'] + lg_rows[c]['tenda']))
tulis_csv('deputi4_logpal_prov.csv', ['provinsi', 'perahu', 'pompa', 'genset', 'tenda', 'matras', 'selimut'], [
    [lg_rows[c]['label'], lg_rows[c]['perahu'], lg_rows[c]['pompa'], lg_rows[c]['genset'],
     lg_rows[c]['tenda'], lg_rows[c]['matras'], lg_rows[c]['selimut']]
    for c in lg_order
])

# CSV 10: Kolom tumpuk Deputi 5 (Rumah rusak RB/RS/RR 2026 di 8 provinsi tertinggi)
top8_rr = sorted(KODE_URUT, key=lambda c: -hidromet_prov[c]['rtot'])[:8]
tulis_csv('deputi5_rumah_rusak_2026.csv', ['provinsi', 'rb', 'rs', 'rr'], [
    [SHORT.get(PROV[c], PROV[c]),
     hidromet_prov[c]['rb'], hidromet_prov[c]['rs'], hidromet_prov[c]['rr']]
    for c in top8_rr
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
        nm, h['total'], h['banjir'], h['longsor'], h['cuaca'],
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
          ['provinsi', 'kejadian', 'banjir', 'longsor', 'cuaca', 'korban', 'terdampak_rb', 'prak72', 'kec_siaga', 'bmkg'],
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
SUMBER_DIBI = 'DIBI BNPB, 1 Januari s.d. 23 November 2026'
SUMBER_PRAK = 'Sistem pemantauan banjir BNPB, 27 November 2026'
SUMBER_BMKG = 'BMKG Prakiraan Cuaca Sepekan, 27 November s.d. 3 Desember 2026'
SUMBER_DEP1 = 'InaRISK BNPB dan Dukcapil Kemendagri'
SUMBER_DEP2 = 'Logbook Pusdalops BNPB dan peta BPBD BNPB'
SUMBER_DEP3 = 'Kompilasi SK Darurat BNPB dan BMKG Modifikasi Cuaca'
SUMBER_DEP4 = 'Sistem BNPB pra-pemusim bersama persediaan BPBD dan rekap LogPal'

angka = {}


def reg(kunci, nilai, satuan, sumber, keyakinan='resmi', tgl='2026-11-27', pustaka='bnpb-dibi'):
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
reg('nas.deputi', 5, 'kedeputian', 'Peraturan BNPB Nomor 6 Tahun 2025', 'resmi')
reg('hid.total', tot_hid['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.banjir', tot_hid['banjir'], 'kejadian banjir', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.cuaca', tot_hid['cuaca'], 'kejadian cuaca ekstrem', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.longsor', tot_hid['longsor'], 'kejadian tanah longsor', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.md_hilang', tot_hid['md_hilang'], 'jiwa', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.terdampak_jt', round(tot_hid['terdampak'] / 1e6, 2), 'juta jiwa', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.rumah_rusak', tot_hid['rtot'], 'unit rumah', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.jabar', hidromet_prov['32']['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.jateng', hidromet_prov['33']['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.jatim', hidromet_prov['35']['total'], 'kejadian', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.top3_pct', round((hidromet_prov['32']['total'] + hidromet_prov['33']['total'] + hidromet_prov['35']['total']) * 100 / tot_hid['total'], 1), '%', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('hid.top10_n', 8, 'provinsi', SUMBER_DIBI, 'resmi', '2026-11-23')

# BMKG & Iklim
reg('bmkg.siaga_prov', len(BMKG_SIAGA), 'provinsi', SUMBER_BMKG, 'resmi', '2026-11-27')
reg('bmkg.waspada_prov', len(BMKG_WASPADA), 'provinsi', SUMBER_BMKG, 'resmi', '2026-11-27')
reg('bmkg.bali_mm', 253.0, 'mm per hari', SUMBER_BMKG, 'resmi', '2026-11-26')
reg('bmkg.sulteng_mm', 221.0, 'mm per hari', SUMBER_BMKG, 'resmi', '2026-11-26')
reg('bmkg.jatim_mm', 215.6, 'mm per hari', SUMBER_BMKG, 'resmi', '2026-11-26')
reg('iklim.enso', round(iklim['keadaan_sekarang']['roni']['nilai'], 2), 'indeks RONI', 'NOAA dan sistem iklim BNPB', 'resmi', '2026-11-09')
reg('iklim.iod', round(iklim['keadaan_sekarang']['dmi'], 2), 'indeks DMI', 'NOAA dan sistem iklim BNPB', 'resmi', '2026-11-09')

# Prakiraan 72 jam
n_awas_prov = sum(1 for c in KODE_URUT if prak_prov[c]['status'] == 'Awas')
n_siaga_prov = sum(1 for c in KODE_URUT if prak_prov[c]['status'] == 'Siaga')
reg('prak.jam', 72, 'jam', SUMBER_PRAK, 'resmi')
reg('prak.awas_prov', n_awas_prov, 'provinsi', SUMBER_PRAK, 'resmi')
reg('prak.siaga_prov', n_siaga_prov, 'provinsi', SUMBER_PRAK, 'resmi')
reg('prak.awas_kec', prak_tot['per_status']['Awas'], 'kecamatan', SUMBER_PRAK, 'resmi')
reg('prak.siaga_kec', prak_tot['per_status']['Siaga'], 'kecamatan', SUMBER_PRAK, 'resmi')
reg('prak.kec_tot', prak_tot['terpapar_kec'], 'kecamatan', SUMBER_PRAK, 'resmi')
reg('prak.jiwa_jt', round(prak_tot['terpapar_jiwa'] / 1e6, 2), 'juta jiwa', SUMBER_PRAK, 'resmi')
reg('prak.kej_aktif', prak_tot['kejadian_aktif'], 'kejadian aktif', SUMBER_PRAK, 'resmi')

# Deputi 1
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

# Deputi 2
tot_kab_siaga = len(siaga['kab'])
tot_desa_isolir = sum(v['desa_terisolir'] for v in sg_prov.values())
tot_bpbd = len(bpbd_raw['kantor'])
reg('dep2.kab_siaga', tot_kab_siaga, 'kabupaten dan kota', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.desa_isolir', tot_desa_isolir, 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.bpbd', tot_bpbd, 'kantor BPBD', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.aceh_isolir', sg_prov['11']['desa_terisolir'], 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')
reg('dep2.jateng_isolir', sg_prov['33']['desa_terisolir'], 'desa', SUMBER_DEP2, 'resmi', '2026-11-01')

# Deputi 3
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
reg('dep3.omc_ch', tot_omc_ch, 'operasi pengurangan hujan', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.omc_bnpb', tot_omc_bnpb, 'operasi OMC BNPB', SUMBER_DEP3, 'resmi', '2026-11-23')
reg('dep3.omc_prov', omc_provs, 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-23')

# Deputi 4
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

# Deputi 5
reg('dep5.rb', tot_hid['rb'], 'rumah rusak berat', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.rs', tot_hid['rs'], 'rumah rusak sedang', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.rr', tot_hid['rr'], 'rumah rusak ringan', SUMBER_DIBI, 'resmi', '2026-11-23')
reg('dep5.trans_prov', sum(1 for c in KODE_URUT if sd_prov[c]['transisi'] > 0), 'provinsi', SUMBER_DEP3, 'resmi', '2026-11-23')

# Rekomendasi / Arahan
reg('rek.jumlah', 5, 'keputusan prioritas', 'Rakor Antisipasi Hidrometeorologi Basah 2026', 'asumsi-kebijakan', '2026-11-30')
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
    '_catatan': 'Dibangun oleh bangun_bahan.py dari data nyata repo poskokarhutla untuk Rakor Kepala BNPB di Kemendagri, Senin 30 November 2026 pukul 08.00 WIB.',
    'pesan_kunci': 'Puncak musim hujan menuntut penetapan status siaga darurat lebih dini, penyelarasan stok logpal dan OMC per provinsi, serta pengawalan 5 provinsi berstatus Awas.',
    'judul_dokumen': 'Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah',
    'subjek_dokumen': 'Kesiapsiagaan BNPB dan Pemerintah Daerah Menghadapi Puncak Musim Hujan 2026/2027',
    'format': 'kajian',
    'kajian': 'rakor-hidromet',
    'tanggal': '2026-11-30',
    'cut_off': '27 Nov 2026, 22.32 WIB',
    'elemen': 'setengah',
    'bagian': [
        {'judul': 'Kondisi Hidrometeorologi dan Kejadian', 'label': 'Hidrometeorologi'},
        {'judul': 'Kesiapsiagaan Sistem Strategi dan Pencegahan', 'label': 'Deputi I dan II'},
        {'judul': 'Operasi Darurat serta Logistik dan Pemulihan', 'label': 'Deputi III–V'},
        {'judul': 'Pembagian Peran dan Keputusan Rakor', 'label': 'Keputusan'},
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
            'subjudul': 'Kesiapsiagaan BNPB dan Pemerintah Daerah Menghadapi Puncak Musim Hujan 2026/2027',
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
            'pesan': 'Ringkasan eksekutif kondisi hidrometeorologi dan kesiapsiagaan lima kedeputian BNPB.',
            'cut_off': False,
            'sumber': 'DIBI BNPB dan BMKG serta kompilasi data kedeputian BNPB (27 November 2026)',
            'judul': 'Puncak hujan akhir November mengaktifkan kesiapsiagaan lima kedeputian BNPB di seluruh provinsi',
            'skala_isi': 1.05,
            'kartu': [
                {
                    'label': 'Kejadian 2026',
                    'ikon': 'banjir',
                    'warna': 'merah',
                    'judul': '{{angka:hid.total}} kejadian basah',
                    'isi': 'Sepanjang tahun berjalan tercatat banjir bersama cuaca ekstrem dan longsor yang menewaskan {{angka:hid.md_hilang}} jiwa.',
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
                    'isi': 'BMKG menetapkan Siaga hujan lebat hingga 3 Desember 2026 meski indeks El Nino dan IOD positif masih aktif.',
                },
                {
                    'label': 'Kesiapsiagaan BNPB',
                    'ikon': 'lembaga',
                    'warna': 'navy',
                    'judul': '{{angka:nas.deputi}} kedeputian siap gerak',
                    'isi': 'Data per provinsi dari lima kedeputian dipadukan untuk mendukung aksi dini gubernur dan bupati/walikota.',
                },
                {
                    'label': 'Deputi I dan II',
                    'ikon': 'kapasitas',
                    'warna': 'navy',
                    'judul': '{{angka:dep1.ikd_rendah_pct|fmt=1}}% kab/kota ber-IKD rendah',
                    'isi': 'Dari {{angka:dep1.kab_ikd}} kab/kota, {{angka:dep2.desa_isolir}} desa teridentifikasi rawan terisolir saat puncak hujan.',
                },
                {
                    'label': 'Deputi III (Darurat)',
                    'ikon': 'tanggap-darurat',
                    'warna': 'oranye',
                    'judul': '{{angka:dep3.sk_aktif}} SK darurat aktif',
                    'isi': 'Berlaku di {{angka:dep3.sk_prov}} provinsi; BNPB juga mendukung {{angka:dep3.omc_bnpb}} operasi OMC sepanjang 2026.',
                },
                {
                    'label': 'Deputi IV (LogPal)',
                    'ikon': 'infrastruktur',
                    'warna': 'navy',
                    'judul': '{{angka:dep4.pra_prov}} provinsi terpetakan',
                    'isi': 'Stok penyangga gudang pusat dan BPBD mencakup {{angka:dep4.perahu}} perahu serta {{angka:dep4.pompa}} pompa air.',
                },
                {
                    'label': 'Deputi V (RR)',
                    'ikon': 'rumah',
                    'warna': 'navy',
                    'judul': '{{angka:hid.rumah_rusak}} rumah terdampak rusak',
                    'isi': 'Sebanyak {{angka:dep5.trans_prov}} provinsi berada pada status Transisi Darurat ke Pemulihan.',
                },
            ],
            'arahan': {
                'label': 'Keputusan yang diminta dalam Rakor',
                'ikon': 'peringatan',
                'teks': 'Penetapan status Siaga Darurat dini di provinsi rawan beserta pembaruan stok LogPal dan kesiapan jalur evakuasi',
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'peta',
            'judul_bentuk': 'temuan',
            'rasio': 0.68,
            'pesan': 'Sebaran kejadian hidrometeorologi basah 2026 per provinsi terpusat di Jawa dan Sumatera bagian utara.',
            'cut_off': False,
            'sumber': SUMBER_DIBI,
            'judul': 'Sebanyak {{angka:hid.total}} kejadian hidrometeorologi basah tercatat pada 2026; tiga provinsi di Jawa menyumbang {{angka:hid.top3_pct|fmt=1}}% total kejadian',
            'utama': {
                'judul': 'Sebaran kejadian hidrometeorologi basah per provinsi 2026',
                'ikon': 'wilayah',
                'gambar': True,
                'peta': {
                    'mode': 'koroplet',
                    'tingkat': 'provinsi',
                    'skala': 'air',
                    'ambang': [20, 50, 100, 200],
                    'satuan': 'Kejadian hidrometeorologi basah 2026',
                    'label': 6,
                    'label_juga': ['Aceh', 'Sulawesi Selatan'],
                    'data': {
                        'csv': 'data/csv/peta_kejadian_2026.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'kejadian', 'kepala': 'Kejadian', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DIBI,
                    },
                },
            },
            'panel': {
                'judul': 'Dampak nasional 2026',
                'ikon': 'data',
                'nada': 'netral',
                'angka_besar': {
                    'mode': 'kartu',
                    'tata': 'kisi',
                    'kolom': 1,
                    'latar': 'tint',
                    'kartu': [
                        {'nilai': '{{angka:hid.md_hilang}}', 'satuan': 'jiwa', 'label': 'Meninggal dan hilang', 'ikon': 'jiwa'},
                        {'nilai': '{{angka:hid.terdampak_jt|fmt=2}}', 'satuan': 'juta jiwa', 'label': 'Penduduk terdampak', 'ikon': 'pengungsi'},
                        {'nilai': '{{angka:hid.rumah_rusak}}', 'satuan': 'unit', 'label': 'Rumah rusak terdampak', 'ikon': 'rumah'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.64,
            'pesan': 'Komposisi banjir, cuaca ekstrem, dan tanah longsor berbeda antarprovinsi.',
            'cut_off': False,
            'sumber': 'DIBI BNPB s.d. 23 November 2026 dan Rekap Harian Pusdalops BNPB (27 November 2026)',
            'judul': 'Jawa Barat mencatat {{angka:hid.jabar}} kejadian dan Jawa Tengah {{angka:hid.jateng}}, sedangkan banjir mendominasi Sumatera Utara dan Aceh',
            'utama': {
                'judul': 'Komposisi jenis kejadian di {{angka:hid.top10_n}} provinsi terbanyak 2026',
                'ikon': 'banjir',
                'gambar': True,
                'subjudul_grafik': 'Jumlah kejadian per jenis bencana hidrometeorologi basah',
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
                'judul': 'Kejadian aktif 27 November 2026',
                'ikon': 'tanggap-darurat',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'banjir', 'judul': 'Aceh', 'isi': 'Tiga wilayah (Subulussalam hingga Gayo Lues) masih mengalami genangan dan jalan rusak.'},
                        {'ikon': 'longsor', 'judul': 'Jawa Barat', 'isi': 'Banjir di Kab. Bandung serta longsor di Cianjur dan Garut dalam penanganan BPBD.'},
                        {'ikon': 'banjir', 'judul': 'Jawa Tengah dan Timur', 'isi': 'Banjir baru dilaporkan di Kab. Cilacap dan Kab. Nganjuk; genangan mulai surut.'},
                        {'ikon': 'wilayah', 'judul': 'Kalimantan Utara', 'isi': 'Pembersihan lumpur pascabanjir berlangsung di Kab. Nunukan.'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'panel',
            'judul_bentuk': 'temuan',
            'rasio': 0.52,
            'pesan': 'Pengamatan hujan ekstrem dan dinamika atmosfer BMKG menuntut kewaspadaan di 17 provinsi Siaga.',
            'cut_off': False,
            'sumber': SUMBER_BMKG,
            'judul': 'BMKG menetapkan {{angka:bmkg.siaga_prov}} provinsi Siaga hujan lebat hingga awal Desember 2026; curah hujan pengamatan menembus {{angka:bmkg.bali_mm|fmt=1}} mm di Bali',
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
                'judul': 'Dinamika atmosfer dan peringatan',
                'ikon': 'peringatan',
                'nada': 'kendala',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'cuaca-ekstrem', 'judul': 'Global dan regional', 'isi': 'El Nino (+{{angka:iklim.enso|fmt=2}}) serta IOD (+{{angka:iklim.iod|fmt=2}}) aktif; gelombang MJO dan Rossby tetap memicu hujan.'},
                        {'ikon': 'peringatan', 'judul': 'Sirkulasi siklonik', 'isi': 'Terpantau di barat Aceh serta Samudra Hindia barat Bengkulu bersama Laut Jawa dan Laut Maluku.'},
                        {'ikon': 'banjir', 'judul': '{{angka:bmkg.siaga_prov}} provinsi Siaga', 'isi': 'Tujuh provinsi di Sumatera, enam di Jawa hingga NTT, Gorontalo, Malut, dan dua di Papua.'},
                        {'ikon': 'cuaca-ekstrem', 'judul': '{{angka:bmkg.waspada_prov}} provinsi Waspada', 'isi': 'Jateng, DIY, NTB, Kalimantan, Sulawesi, dan Papua Barat Daya; Sulut waspada angin kencang.'},
                    ],
                },
            },
        },
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.66,
            'pesan': 'Prakiraan 72 jam menempatkan lima provinsi pada status Awas banjir.',
            'cut_off': True,
            'sumber': SUMBER_PRAK,
            'judul': 'Prakiraan {{angka:prak.jam}} jam menandai {{angka:prak.awas_prov}} provinsi berstatus Awas dan {{angka:prak.siaga_prov}} provinsi Siaga dengan {{angka:prak.kej_aktif}} kejadian aktif',
            'tabel': {
                'judul_panel': 'Dua belas provinsi terpapar prakiraan tertinggi (27 Nov 2026)',
                'ikon': 'banjir',
                'peringkat': True,
                'skala_huruf': 1.0,
                'sorot_baris': ['Sumatera Utara', 'Sumatera Barat', 'Bengkulu', 'Aceh', 'Sumatera Selatan'],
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
                        {'ikon': 'banjir', 'judul': 'Sumut dan Sumbar', 'isi': 'Hujan tiga hari melebihi seratus lima puluh mm dengan kejadian aktif tertinggi.'},
                        {'ikon': 'banjir', 'judul': 'Bengkulu dan Sumsel', 'isi': 'Puncak hujan tiga hari mencapai seratus sembilan puluh empat mm di hulu.'},
                        {'ikon': 'banjir', 'judul': 'Aceh', 'isi': 'Empat kejadian aktif berjalan dengan curah hujan mencapai seratus lima puluh mm.'},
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
            'pesan': 'Deputi 1 memetakan ketimpangan antara paparan penduduk dan Indeks Kapasitas Daerah per provinsi.',
            'cut_off': False,
            'sumber': SUMBER_DEP1,
            'judul': 'Deputi Sistem dan Strategi mencatat {{angka:dep1.ikd_rendah}} dari {{angka:dep1.kab_ikd}} kab/kota masih berkapasitas rendah di tengah {{angka:dep1.papar_bjr_jt|fmt=1}} juta jiwa terpapar banjir',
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
                'judul': 'Tindak lanjut Deputi I per provinsi',
                'ikon': 'regulasi',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'peringatan', 'judul': 'Paparan longsor', 'isi': 'Sebanyak {{angka:dep1.papar_lng_jt|fmt=1}} juta jiwa berada di zona longsor sedang hingga tinggi.'},
                        {'ikon': 'wilayah', 'judul': 'Kesenjangan luar Jawa', 'isi': 'Mayoritas kab/kota luar Jawa masih berada pada kelas IKD rendah.'},
                        {'ikon': 'regulasi', 'judul': 'Kawal RPBD dan IKD', 'isi': 'Dit. PERB dan Dit. PSPB mengawal penguatan kapasitas pemda (lihat Lampiran).'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.62,
            'pesan': 'Deputi 2 memetakan kabupaten rawan puncak musim dan desa terisolir yang memerlukan rute alternatif.',
            'cut_off': False,
            'sumber': SUMBER_DEP2,
            'judul': 'Deputi Pencegahan memetakan {{angka:dep2.kab_siaga}} kab/kota rawan puncak musim hujan dan {{angka:dep2.desa_isolir}} desa rawan terisolir dengan dukungan {{angka:dep2.bpbd}} kantor BPBD',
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
                'judul': 'Kesiapan peringatan dini dan BPBD',
                'ikon': 'peringatan',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'peringatan', 'judul': 'Aceh dan Jateng', 'isi': 'Aceh mencatat {{angka:dep2.aceh_isolir}} desa dan Jawa Tengah {{angka:dep2.jateng_isolir}} desa rawan terisolir.'},
                        {'ikon': 'prabencana', 'judul': 'Gladi pra-musim', 'isi': 'Puncak hujan memicu persiapan jalur evakuasi bersama posko serta sirine peringatan dini.'},
                        {'ikon': 'lembaga', 'judul': 'Jaringan BPBD', 'isi': 'Sebanyak {{angka:dep2.bpbd}} kantor BPBD provinsi dan kab/kota terpetakan di sistem.'},
                        {'ikon': 'data', 'judul': 'Dokumen siaga', 'isi': 'Pembaruan rencana kontingensi dan Destana terus disinkronkan bersama pemda.'},
                    ],
                },
            },
        },

        # ---------------- BAGIAN 3 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 3},
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.64,
            'pesan': 'Deputi 3 memantau 115 SK status darurat hidrometeorologi basah aktif per 30 November 2026.',
            'cut_off': False,
            'sumber': 'Data Status Keadaan Darurat BNPB (CKAN, Drive Pusdalops, DIBI) dan Peraturan BNPB Nomor 11 Tahun 2025',
            'judul': 'Deputi Penanganan Darurat mencatat {{angka:dep3.sk_aktif}} SK status darurat hidrometeorologi aktif di {{angka:dep3.sk_prov}} provinsi per 30 November 2026',
            'utama': {
                'judul': 'Sepuluh provinsi SK status darurat aktif terbanyak 30 Nov 2026',
                'ikon': 'tanggap-darurat',
                'gambar': True,
                'kolom_tumpuk': {
                    'warna': ['skala.air.4', 'merah', 'oranye'],
                    'data': {
                        'csv': 'data/csv/deputi3_sk_darurat_aktif.csv',
                        'kolom': [
                            {'nama': 'provinsi', 'kepala': 'Provinsi'},
                            {'nama': 'siaga', 'kepala': 'Siaga Darurat', 'fmt': '0'},
                            {'nama': 'tanggap', 'kepala': 'Tanggap Darurat', 'fmt': '0'},
                            {'nama': 'transisi', 'kepala': 'Transisi Darurat', 'fmt': '0'},
                        ],
                        'keyakinan': 'resmi',
                        'sumber': SUMBER_DEP3,
                    },
                },
            },
            'panel': {
                'judul': 'Komposisi status dan pembagian wilayah',
                'ikon': 'lembaga',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'prabencana', 'judul': 'Siaga Darurat', 'isi': 'Berlaku {{angka:dep3.sk_siaga}} SK pemda sebagai dasar mobilisasi siaga awal.'},
                        {'ikon': 'tanggap-darurat', 'judul': 'Tanggap Darurat', 'isi': 'Berlaku {{angka:dep3.sk_tanggap}} SK di daerah yang masih mengalami banjir dan longsor aktif.'},
                        {'ikon': 'rumah', 'judul': 'Transisi Pemulihan', 'isi': 'Berlaku {{angka:dep3.sk_transisi}} SK, terbanyak di Sumatera Barat dan Sumatera Utara.'},
                        {'ikon': 'wilayah', 'judul': 'Pendampingan wilayah', 'isi': 'Tiga direktorat wilayah (Dit. Wilayah I–III) mengawal seluruh {{angka:nas.prov}} provinsi (lihat Lampiran).'},
                    ],
                },
            },
        },
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'grafik',
            'judul_bentuk': 'temuan',
            'rasio': 0.62,
            'pesan': 'BNPB menggerakkan Operasi Modifikasi Cuaca untuk pengurangan curah hujan di provinsi rawan banjir.',
            'cut_off': False,
            'sumber': 'BMKG Modifikasi Cuaca dan Laporan Operasi Udara Pusdalops BNPB (27 November 2026)',
            'judul': 'BNPB dan BMKG melaksanakan {{angka:dep3.omc_ch}} operasi modifikasi cuaca pengurangan hujan serta {{angka:dep3.omc_bnpb}} dukungan OMC di {{angka:dep3.omc_prov}} provinsi',
            'utama': {
                'judul': 'Dua belas provinsi operasi modifikasi cuaca terbanyak 2026',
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
                'judul': 'Operasi aktif dan kesiagaan OMC',
                'ikon': 'data',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'cuaca-ekstrem', 'judul': 'Operasi aktif Aceh', 'isi': 'Tim OMC BNPB dan BMKG mengurangi curah hujan di Aceh sejak 21 November 2026.'},
                        {'ikon': 'banjir', 'judul': 'Sumatera dan Jawa', 'isi': 'Operasi terbanyak mencakup Sumut bersama Aceh dan Sumbar serta DKI Jakarta dan Jabar.'},
                        {'ikon': 'regulasi', 'judul': 'Aktivasi cepat OMC', 'isi': 'Permohonan OMC BNPB memerlukan surat penetapan status darurat kepala daerah.'},
                    ],
                },
            },
        },
        {
            'jenis': 'tabel-peringkat',
            'jenis_slide': 'tabel',
            'judul_bentuk': 'temuan',
            'rasio': 0.65,
            'pesan': 'Deputi 4 memetakan stok penyangga logistik dan peralatan serta kebutuhan pra-pemusim per provinsi.',
            'cut_off': False,
            'sumber': SUMBER_DEP4,
            'judul': 'Deputi Logistik dan Peralatan menyiagakan {{angka:dep4.perahu}} perahu dan {{angka:dep4.pompa}} pompa di {{angka:dep4.lg_prov}} provinsi serta memetakan kebutuhan di {{angka:dep4.pra_prov}} provinsi',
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
            'pesan': 'Deputi 5 mengawal pemulihan kerusakan rumah akibat banjir dan longsor 2026 serta transisi darurat.',
            'cut_off': False,
            'sumber': 'DIBI BNPB s.d. 23 November 2026 dan Status Darurat BNPB',
            'judul': 'Deputi Rehabilitasi dan Rekonstruksi menghadapi beban {{angka:dep5.rb}} rumah rusak berat, {{angka:dep5.rs}} rusak sedang, dan {{angka:dep5.rr}} rusak ringan sepanjang 2026',
            'utama': {
                'judul': 'Delapan provinsi kerusakan rumah hidrometeorologi terbanyak 2026',
                'ikon': 'rumah',
                'gambar': True,
                'subjudul_grafik': 'Unit rumah menurut tingkat kerusakan (DIBI 1 Januari s.d. 23 November 2026)',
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
                'judul': 'Kesiapan transisi dan pemulihan awal',
                'ikon': 'kapasitas',
                'nada': 'netral',
                'daftar_ikon': {
                    'mode': 'baris',
                    'baris': [
                        {'ikon': 'regulasi', 'judul': 'Transisi Pemulihan', 'isi': 'Sebanyak {{angka:dep5.trans_prov}} provinsi memiliki SK Transisi Darurat aktif.'},
                        {'ikon': 'rumah', 'judul': 'Jitupasna pascabencana', 'isi': 'Pemda menyusun Jitupasna saat tanggap darurat agar pemulihan tepat waktu.'},
                        {'ikon': 'pembiayaan', 'judul': 'Kesiapan hibah RR', 'isi': 'Verifikasi kerusakan by name by address menjadi syarat bantuan stimulan.'},
                    ],
                },
            },
        },

        # ---------------- BAGIAN 4 ----------------
        {'jenis': 'pembatas-seksi', 'bagian': 4},
        {
            'jenis': 'temuan-visual',
            'jenis_slide': 'panel',
            'judul_bentuk': 'temuan',
            'rasio': 1.0,
            'pesan': 'Pembagian peran yang jelas antara pemerintah pusat dan daerah mencegah tumpang tindih saat puncak hujan.',
            'cut_off': False,
            'sumber': 'UU Nomor 24 Tahun 2007 dan Perban BNPB 6/2025',
            'judul': 'Kesiapsiagaan hidrometeorologi basah memadukan peran {{angka:nas.prov}} provinsi, K/L, dan {{angka:nas.deputi}} kedeputian BNPB',
            'foto_sisi': {
                'foto': 'foto/kepala-arahan.jpg',
                'sisi': 'kiri',
                'lebar': 0.34,
                'keterangan': 'Kepala BNPB memberi arahan kesiapsiagaan operasi darurat.',
                'kredit': 'Foto: Komunikasi Kebencanaan BNPB, Danung Arifin, Lanud Halim Perdanakusuma, 18 Oktober 2026',
            },
            'utama': {
                'judul': 'Pembagian peran lintas tingkat pemerintahan',
                'ikon': 'lembaga',
                'kolom_teks': {
                    'mode': 'kartu',
                    'kolom': [
                        {
                            'judul': 'Gubernur',
                            'isi': 'Menetapkan SK Siaga Darurat tingkat provinsi lebih awal guna mengoordinasikan kab/kota serta mengaktifkan posko siaga penuh.',
                        },
                        {
                            'judul': 'Bupati dan Walikota',
                            'isi': 'Memastikan drainase dan tanggul kritis diperiksa, menyiapkan tempat evakuasi aman, dan memperbarui data stok BPBD serta desa terisolir.',
                        },
                        {
                            'judul': 'Kemendagri dan K/L',
                            'isi': 'Kemendagri mendorong surat edaran kesiapsiagaan pemda dan belanja tak terduga; BMKG serta Kementerian PU memasok peringatan dini dan operasi sungai.',
                        },
                        {
                            'judul': 'Lima Kedeputian BNPB',
                            'isi': 'Menyediakan analisis risiko dan IKD (Deputi I), peringatan dan gladi (Deputi II), OMC dan komando (Deputi III), logpal (Deputi IV), serta pemulihan (Deputi V).',
                        },
                    ],
                },
            },
        },
        {
            'jenis': 'rekomendasi',
            'jenis_slide': 'rekomendasi',
            'judul_bentuk': 'temuan',
            'seri': 'keputusan',
            'keputusan': True,
            'pesan': 'Lima keputusan operasional yang diminta dari peserta Rapat Koordinasi.',
            'cut_off': False,
            'skala_huruf': 1.05,
            'sumber': 'Sintesis kondisi hidrometeorologi dan kesiapsiagaan kedeputian BNPB, November 2026',
            'judul': 'Sebanyak {{angka:rek.jumlah}} langkah kesiapsiagaan disepakati Kemendagri bersama kementerian terkait serta seluruh gubernur dan bupati/walikota',
            'rekomendasi': [
                {
                    'kode': 'R-1',
                    'jenis': 'regulasi',
                    'ikon': 'regulasi',
                    'langkah': 'Tetapkan status Siaga Darurat dini',
                    'rincian': 'Lima provinsi berstatus Awas dan tujuh belas provinsi Siaga hujan lebat menetapkan atau memperpanjang SK Siaga Darurat agar OMC dan dukungan pusat dapat digerakkan cepat.',
                    'lembaga': ['Gubernur dan Bupati/Walikota', 'Kemendagri'],
                    'waktu': '100-hari',
                    'tenggat': 'Paling lambat {{angka:rek.hari_siaga}} hari pascarakor',
                    'dasar': 'slide 8',
                    'risiko': 'Penetapan terlambat menghambat aktivasi OMC dan pencairan dana siap pakai.',
                },
                {
                    'kode': 'R-2',
                    'jenis': 'data',
                    'ikon': 'data',
                    'langkah': 'Lengkapi stok logpal dan posko provinsi',
                    'rincian': 'Seluruh BPBD provinsi memperbarui posisi perahu, pompa, tenda, dan kebutuhan logistik pada sistem INALOGPAL serta menunjuk satu narahubung siaga.',
                    'lembaga': ['BPBD Provinsi/Kab/Kota', 'Deputi Logistik dan Peralatan'],
                    'waktu': '100-hari',
                    'tenggat': 'Paling lambat {{angka:rek.hari_posko}} hari pascarakor',
                    'dasar': 'slide 15',
                    'risiko': 'Kekosongan data stok BPBD memperlambat penempatan barang penyangga sebelum banjir.',
                },
                {
                    'kode': 'R-3',
                    'jenis': 'infrastruktur',
                    'ikon': 'peringatan',
                    'langkah': 'Amankan {{angka:dep2.desa_isolir}} desa rawan terisolir',
                    'rincian': 'Daerah dengan desa terisolir terbanyak seperti Aceh dan Jawa Tengah menyiapkan perahu bersama komunikasi darurat serta cadangan pangan di kecamatan.',
                    'lembaga': ['Bupati/Walikota', 'Deputi Pencegahan'],
                    'waktu': '100-hari',
                    'tenggat': 'Sebelum puncak hujan Desember 2026',
                    'dasar': 'slide 11',
                    'risiko': 'Desa terputus akses menghambat distribusi bantuan dan evakuasi warga rentan.',
                },
                {
                    'kode': 'R-4',
                    'jenis': 'kapasitas',
                    'ikon': 'cuaca-ekstrem',
                    'langkah': 'Arahkan OMC berbasis prakiraan hujan',
                    'rincian': 'Operasi pengurangan curah hujan diarahkan ke wilayah Awas banjir dan DAS kritis berdasarkan evaluasi BMKG serta permintaan resmi pemerintah daerah.',
                    'lembaga': ['Deputi Penanganan Darurat', 'BMKG'],
                    'waktu': '100-hari',
                    'tenggat': 'Berjalan {{angka:rek.hari_omc}} hari selama puncak musim',
                    'dasar': 'slide 14',
                    'risiko': 'Tanpa prioritas DAS kritis, sortie pesawat tidak tepat sasaran saat awan konvektif padat.',
                },
                {
                    'kode': 'R-5',
                    'jenis': 'kapasitas',
                    'ikon': 'kapasitas',
                    'langkah': 'Naikkan IKD dan percepat Jitupasna',
                    'rincian': 'Provinsi dengan dominasi IKD rendah dan daerah berstatus Transisi Darurat mempercepat pembaruan RPBD serta pendataan kerusakan rumah untuk dukungan pemulihan.',
                    'lembaga': ['Deputi Sistem dan Strategi', 'Deputi RR', 'Pemda'],
                    'waktu': '2026-2027',
                    'tenggat': 'Triwulan I tahun 2027',
                    'dasar': 'slide 10',
                    'risiko': 'Kapasitas daerah yang rendah membuat kejadian berulang menimbulkan kerugian lebih besar.',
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
            'pesan': 'Lampiran kondisi hidrometeorologi dan prakiraan per provinsi (seluruh 38 provinsi).',
            'kode': 'L1',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'DIBI BNPB s.d. 23 Nov 2026, Sistem Banjir BNPB 27 Nov 2026, dan BMKG',
            'judul': 'Lampiran data kejadian hidrometeorologi basah 2026 dan prakiraan {{angka:prak.jam}} jam seluruh {{angka:nas.prov}} provinsi',
            'judul_daftar': 'Hidrometeorologi dan prakiraan per provinsi',
            'data': {
                'csv': 'data/csv/L1_hidromet_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 1.8},
                    {'nama': 'kejadian', 'kepala': 'Kejadian', 'fmt': '0', 'bobot': 0.7},
                    {'nama': 'banjir', 'kepala': 'Banjir', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'longsor', 'kepala': 'Longsor', 'fmt': '0', 'bobot': 0.7},
                    {'nama': 'cuaca', 'kepala': 'Cuaca', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'korban', 'kepala': 'MD/Hlg', 'fmt': '0', 'bobot': 0.65},
                    {'nama': 'terdampak_rb', 'kepala': 'Terdampak (rb)', 'fmt': '1', 'bobot': 0.9},
                    {'nama': 'prak72', 'kepala': 'Prakiraan', 'rata': 'c', 'bobot': 0.8},
                    {'nama': 'kec_siaga', 'kepala': 'Kec.', 'fmt': '0', 'bobot': 0.55},
                    {'nama': 'bmkg', 'kepala': 'BMKG Sepekan', 'rata': 'l', 'bobot': 1.1},
                ],
                'keyakinan': 'resmi',
                'sumber': 'DIBI BNPB s.d. 23 Nov 2026, Sistem Banjir BNPB 27 Nov 2026, BMKG 27 Nov s.d. 3 Des 2026',
            },
        },
        {
            'jenis': 'lampiran-tabel',
            'jenis_slide': 'lampiran',
            'judul_bentuk': 'deskriptif',
            'pesan': 'Lampiran data kesiapsiagaan Deputi 1 dan Deputi 2 seluruh 38 provinsi.',
            'kode': 'L2',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'InaRISK BNPB, Dukcapil Kemendagri, Logbook Pusdalops, Peta BPBD BNPB',
            'judul': 'Lampiran data Deputi Sistem dan Strategi serta Deputi Pencegahan seluruh {{angka:nas.prov}} provinsi',
            'judul_daftar': 'Data Deputi I dan Deputi II per provinsi',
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
            'pesan': 'Lampiran data kesiapsiagaan Deputi 3 seluruh 38 provinsi.',
            'kode': 'L3',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'Status Darurat BNPB, BMKG Modifikasi Cuaca 2026, Perban BNPB 11/2025',
            'judul': 'Lampiran data Deputi Penanganan Darurat seluruh {{angka:nas.prov}} provinsi akhir November 2026',
            'judul_daftar': 'Data Deputi III per provinsi',
            'data': {
                'csv': 'data/csv/L3_deputi3_38prov.csv',
                'kolom': [
                    {'nama': 'provinsi', 'kepala': 'Provinsi', 'rata': 'l', 'bobot': 2.0},
                    {'nama': 'dit_wil', 'kepala': 'Dit. Wilayah', 'rata': 'c', 'bobot': 0.9},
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
            'pesan': 'Lampiran data kesiapsiagaan Deputi 4 seluruh 38 provinsi.',
            'kode': 'L4',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'Sistem BNPB pra-pemusim bersama persediaan BPBD dan rekap LogPal',
            'judul': 'Lampiran data Deputi Logistik dan Peralatan seluruh {{angka:nas.prov}} provinsi',
            'judul_daftar': 'Data Deputi IV per provinsi',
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
            'pesan': 'Lampiran beban pemulihan Deputi 5 seluruh 38 provinsi.',
            'kode': 'L5',
            'judul_tanpa_kode': True,
            'maks_baris': 19,
            'sumber': 'DIBI BNPB 1 Jan s.d. 23 Nov 2026 dan Status Darurat BNPB',
            'judul': 'Lampiran data Deputi Rehabilitasi dan Rekonstruksi seluruh {{angka:nas.prov}} provinsi tahun 2026',
            'judul_daftar': 'Data Deputi V per provinsi',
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
