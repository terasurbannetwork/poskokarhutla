"""Laporan Penanganan Pengendalian Karhutla 181226 Revisi 2: penanganan_otomatis.py (situs, cut-off 18.00 WIB) dengan dua koreksi.

1. Belum padam 18 Des: Revisi 1 dibangun di atas cache/raw FIRMS 10-16 Des yang hanya berisi kepala kolom (ditulis 18 Des 07.51 WIB),
   jadi uji "bertahan 12-36 jam" dan cluster firespot 7 hari kosong; belum padam nasional 187 ha, seharusnya 276 ha. Berkas kosong
   dipindah ke cache/raw-kosong-181226 dan ditarik ulang dari FIRMS; hitungan ulang sama dengan belum_kini.json situs 17.57 WIB.
2. Semeru keluar (pemilik 18 Des 2026: "semeru keluarin aja"): deteksi dalam 3 km dari kawah Semeru (-8,108; 112,922) adalah panas
   gunung api, bukan karhutla. Semua deteksi 10-18 Des di sekitar Semeru ada dalam 1,5 km. Disaring dari CSV FIRMS (kolom hari laporan),
   lalu sumbangannya ke Jawa Timur (35) dikurangkan dari harian30 dan peta_karhutla situs (kolom hari lampau), selisih = hitungan
   satelit.hitung tanpa saring dikurangi dengan saring.

    PYTHONUTF8=1 C:/Python314/python.exe -X utf8 jalan_rev2.py
"""
import copy, csv, datetime as dt, io, math, os, sys
S = os.path.dirname(os.path.abspath(__file__))
G = os.path.normpath(os.path.join(S, '..', '..', '..', 'generator')); sys.path.insert(0, G); os.chdir(G)
import satelit, penanganan_otomatis as po

D, KAWAH, RADIUS = dt.date(2026, 12, 18), (-8.108, 112.922), 3.0
dekat = lambda la, lo: math.hypot(la - KAWAH[0], (lo - KAWAH[1]) * math.cos(math.radians(KAWAH[0]))) * 111.32 <= RADIUS
asli_csv = satelit.csv_hari


def saring(teks):
    r = list(csv.reader(io.StringIO(teks)))
    if len(r) < 2: return teks
    i, j = r[0].index('latitude'), r[0].index('longitude')
    b = io.StringIO(); csv.writer(b, lineterminator='\n').writerows([r[0]] + [x for x in r[1:] if not dekat(float(x[i]), float(x[j]))])
    return b.getvalue()


# selisih Semeru per hari untuk Jawa Timur, dihitung sebelum saring dipasang
mentah = satelit.hitung(D, '18:00', 4)
satelit.csv_hari = lambda *a, **k: saring(asli_csv(*a, **k))
bersih = satelit.hitung(D, '18:00', 4)
SEL = {d: {m: mentah['prov'].get('35', {}).get(m, [0] * 4)[i] - bersih['prov'].get('35', {}).get(m, [0] * 4)[i]
           for m in ('hot', 'luas', 'belum', 'padam')} for i, d in enumerate(mentah['hari'])}
lain = [k for k in mentah['prov'] if k != '35' and any(abs(a - b) > 1e-9 for m in ('hot', 'luas', 'belum', 'padam')
        for a, b in zip(mentah['prov'][k][m], bersih['prov'].get(k, {m: [0] * 4})[m]))]
assert not lain, f'saring Semeru mengubah provinsi lain: {lain}'
print('Semeru dikeluarkan dari Jawa Timur (selisih per hari):', SEL)

asli_unduh = po.unduh


def unduh(url, ke, baru=False):
    x = asli_unduh(url, ke, baru)
    if url.endswith('/harian30.json'):
        x = copy.deepcopy(x)
        for i, d in enumerate(x['hari']):
            if d in SEL and '35' in x['prov']: x['prov']['35'][i] = max(0, x['prov']['35'][i] - SEL[d]['hot'])
    elif url.endswith('/peta_karhutla.json'):
        x = copy.deepcopy(x)
        for i, d in enumerate(x['hari']):
            if d in SEL and '35' in x['prov']:
                for m in ('luas', 'belum', 'padam'):
                    v = x['prov']['35'][m][i]
                    if v is not None: x['prov']['35'][m][i] = max(0, v - SEL[d][m])
    return x


po.unduh = unduh
sys.argv = ['penanganan_otomatis.py', '--tanggal', D.isoformat(), '--jam', '18:00', '--out', os.path.join(S, 'Revisi 2')]
po.utama()
