"""Uji kewajaran angka "129.956 ha dipadamkan nasional per 12 Oktober 2026" (operasi_resmi.json) dengan data harian resmi.

Data harian resmi di repo:
  A. public/data/bnpb.json (GIS BNPB, data 11 Okt 2026): per provinsi luas terbakar harian, ditangani darat dan udara.
  B. Laporan harian Satgas karhutla enam provinsi (wa-satgas.txt, 26 Okt sampai 27 Nov 2026): padam darat per provinsi dan total udara.
Pembanding aktivitas api: hotspot sistem per provinsi per hari (peta_karhutla.json, lokasi unik per hari, tanpa sumber panas tetap).
Uji:
  1. Laju harian resmi yang diperlukan untuk mencapai angka kumulatif, dibanding laju harian yang benar-benar dilaporkan.
  2. Rasio padam per hotspot (ha per titik) dari hari berdata, lalu diintegrasikan ke seluruh hari 1 Jan sampai 11 Okt per provinsi,
     dengan selang bootstrap. Bila angka kumulatif resmi jauh di luar selang, angka itu tidak konsisten dengan laporan harian.
  3. Produktivitas personel (ha per personel per hari) dan berapa hari kerja penuh yang dibutuhkan.
Keluaran: hasil.json dan cetakan ringkas.
"""
import glob, json, random, re, statistics as st
random.seed(1)
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SINI = Path(__file__).resolve().parent
PK = json.loads((Path.home() / '.claude/skills/ppt-konsultan/bnpb/assets/proyek-inpres11-nasional-041226/data/peta_karhutla_nas.json').read_text(encoding='utf-8'))
HARI = PK['hari']
KODE = {'Kalimantan Barat': '61', 'Kalimantan Tengah': '62', 'Kalimantan Selatan': '63', 'Sumatera Selatan': '16', 'Riau': '14', 'Jambi': '15',
        'Kalbar': '61', 'Kalteng': '62', 'Kalsel': '63', 'Sumsel': '16'}
KLAIM = {'61': 51108, '62': 22780, '63': 22034, '14': 20689, '16': 8402, '15': 4245}
PERSONEL = 60177
BULAN = {m: i for i, m in enumerate('Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split(), 1)}


def hot(kd, d):
    i = HARI.index(d.isoformat()) if d.isoformat() in HARI else None
    return (PK['prov'][kd]['hot'][i] or 0) if i is not None else None


def angka(s):
    return float(s.replace('.', '').replace(',', '.'))


# ---------------- A. GIS BNPB, data 11 Oktober
bnpb = json.loads((REPO / 'public/data/bnpb.json').read_text(encoding='utf-8'))
harian = {}   # (kode, tanggal) -> padam ha (darat + udara)
for r in bnpb['rows']:
    kd = KODE[r['Provinsi']]
    harian[(kd, date(2026, 10, 11))] = float(r['luas lahan ditangani darat'] or 0) + float(r['luas lahan ditangani udara'] or 0)

# ---------------- B. laporan harian Satgas
RE_D = re.compile(r'^\* (Kalimantan Barat|Kalimantan Tengah|Kalimantan Selatan|Sumatera Selatan|Riau|Jambi): (?:[^*\n]*?Padam(?: darat)? \*±([\d.,]+) ha)?', re.M)
RE_TOT = re.compile(r'Total berhasil dipadamkan:\s*\*±([\d.,]+) ha')
RE_U = re.compile(r'Operasi udara: \*±([\d.,]+) ha')
RE_T = re.compile(r'_(\d{1,2}) (\w+) 2026_')
udara = {}
resmi_total = {}
for f in sorted(glob.glob(str(REPO / 'data/laporan-bnpb/penanganan-karhutla/2026-1*/*/wa-satgas.txt'))):
    t = Path(f).read_text(encoding='utf-8', errors='replace')
    m = RE_T.search(t)
    if not m:
        continue
    lap = date(2026, BULAN[m.group(2)], int(m.group(1)))
    d = lap - timedelta(days=1)               # laporan tanggal D memuat hasil hari D-1 ("Data: 26 Oktober" pada laporan 27 Okt)
    blok = t.split('**2. Operasi Udara**')[0]
    for prov, v in RE_D.findall(blok):
        harian[(KODE[prov], d)] = angka(v) if v else 0.0
    u = RE_U.search(t)
    udara[d] = angka(u.group(1)) if u else 0.0
    tt = RE_TOT.search(t)
    if tt:
        resmi_total[d] = angka(tt.group(1))

hari_data = sorted({d for _, d in harian})
tot = {d: resmi_total.get(d, sum(v for (k, dd), v in harian.items() if dd == d) + udara.get(d, 0)) for d in hari_data}
selisih = {d: round(resmi_total[d] - sum(v for (k, dd), v in harian.items() if dd == d) - udara.get(d, 0), 2) for d in resmi_total}
print('hari berdata', len(hari_data), hari_data[0], 'sampai', hari_data[-1])
print('padam harian 6 provinsi (ha): median', round(st.median(tot.values())), 'maks', round(max(tot.values())), 'pada', max(tot, key=tot.get))

# ---------------- uji 1: laju yang diperlukan
mulai_musim = date(2026, 7, 1)
n_musim = (date(2026, 10, 12) - mulai_musim).days
total_klaim = sum(KLAIM.values())
print(f'\nUji 1: klaim 6 provinsi {total_klaim:,} ha. Bila dikumpulkan 1 Jul sampai 11 Okt ({n_musim} hari) perlu rata-rata {total_klaim / n_musim:,.0f} ha per hari;'
      f' bila sejak 1 Jan ({(date(2026,10,12)-date(2026,1,1)).days} hari) perlu {total_klaim / 284:,.0f} ha per hari.')
print(f'        laporan 11 Okt: {tot[date(2026,10,11)]:,.0f} ha per hari; hotspot 6 provinsi 11 Okt {sum(hot(k, date(2026,10,11)) for k in KLAIM):,} titik,'
      f' rata-rata Agu sampai Okt {st.mean(sum(hot(k, date(2026,7,1)+timedelta(days=i)) for k in KLAIM) for i in range(n_musim)):,.0f} titik per hari')

# ---------------- uji 2: rasio padam per hotspot, integrasi per provinsi
rasio = {k: [] for k in KLAIM}
for (k, d), v in harian.items():
    h = hot(k, d)
    if h and h >= 50 and v > 0:               # hari api aktif dan ada operasi; rasio dari hari nyaris tanpa api tidak bermakna
        rasio[k].append(v / h)
semua = [x for v in rasio.values() for x in v]
# rasio nasional enam provinsi per hari (total resmi / hotspot enam provinsi), hari aktif saja
rasio_nas = [(d, tot[d] / sum(hot(k, d) for k in KLAIM)) for d in hari_data if sum(hot(k, d) for k in KLAIM) >= 500 and tot[d] > 0]
hs6 = sum(sum(hot(k, date(2026, 1, 1) + timedelta(days=i)) or 0 for k in KLAIM) for i in range(284))
rn = [r for _, r in rasio_nas]
boot_n = sorted(hs6 * st.median(random.choices(rn, k=len(rn))) for _ in range(4000))
print(f'\nUji 2a (nasional enam provinsi): {len(rn)} hari aktif, rasio median {st.median(rn):.3f} ha/titik (min {min(rn):.3f}, maks {max(rn):.3f});'
      f' hotspot 1 Jan sampai 11 Okt {hs6:,} titik -> estimasi {hs6 * st.median(rn):,.0f} ha [selang 95% {boot_n[100]:,.0f} - {boot_n[3899]:,.0f}];'
      f' dengan rasio maks {hs6 * max(rn):,.0f} ha; klaim {sum(KLAIM.values()):,} ha')
print('   rasio per hari:', ', '.join(f'{d.strftime("%d/%m")} {r:.3f}' for d, r in rasio_nas))
hasil = {'hari_data': [d.isoformat() for d in hari_data], 'padam_harian_6prov': {d.isoformat(): round(v, 2) for d, v in tot.items()}, 'prov': {}}
print('\nUji 2: rasio padam per hotspot dari hari berdata (hotspot >= 20), diintegrasikan 1 Jan sampai 11 Okt')
for k, klaim in KLAIM.items():
    r = rasio[k] or semua
    hs = sum(hot(k, date(2026, 1, 1) + timedelta(days=i)) or 0 for i in range(284))
    boot = sorted(hs * st.median(random.choices(r, k=len(r))) for _ in range(2000))
    est, lo, hi = hs * st.median(r), boot[50], boot[1949]
    hari_perlu = klaim / max(st.median(r), 1e-9)
    hasil['prov'][k] = {'nama': PK['prov'][k]['nama'], 'klaim_ha': klaim, 'hotspot_1jan_11okt': hs, 'n_hari_rasio': len(rasio[k]),
                        'rasio_ha_per_titik_median': round(st.median(r), 4), 'estimasi_ha': round(est), 'selang95': [round(lo), round(hi)],
                        'klaim_per_hotspot': round(klaim / hs, 4), 'kelipatan_klaim_vs_estimasi': round(klaim / est, 1) if est else None}
    print(f"  {PK['prov'][k]['nama']:<20} klaim {klaim:>7,}  hotspot {hs:>8,}  rasio harian {st.median(r):.4f} ha/titik (n={len(rasio[k])})"
          f"  estimasi {est:>8,.0f} [{lo:,.0f} - {hi:,.0f}]  klaim/titik {klaim / hs:.3f}  klaim = {klaim / est if est else float('nan'):.1f}x estimasi")
T_est = sum(v['estimasi_ha'] for v in hasil['prov'].values())
print(f'  Jumlah estimasi 6 provinsi: {T_est:,} ha lawan klaim {total_klaim:,} ha ({total_klaim / T_est:.1f}x)')

# ---------------- uji 3: produktivitas personel
prod = st.median(tot.values()) / PERSONEL
print(f'\nUji 3: produktivitas median {prod:.4f} ha per personel per hari; untuk {total_klaim:,} ha dengan {PERSONEL:,} personel penuh perlu'
      f' {total_klaim / (prod * PERSONEL):,.0f} hari kerja')
hasil.update({'klaim_total_6prov': total_klaim, 'estimasi_total_6prov': T_est, 'produktivitas_ha_per_personel_hari': round(prod, 5),
              'hari_kerja_perlu': round(total_klaim / (prod * PERSONEL))})
(SINI / 'hasil.json').write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding='utf-8')
