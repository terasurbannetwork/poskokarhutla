"""Angka satelit karhutla untuk deck, dengan jam cut-off pada hari laporan (hari terakhir = angka sementara s.d. jam itu).

Mesin hitungnya mesin website (scripts/data/peta_karhutla.py: rekam, hari_data, pasang_ya, hitung, hitung_wil; luas per titik F20/F21 per satelit, belum padam = lokasi unik x F_LOK), jadi untuk hari yang sudah
lengkap hasilnya sama dengan public/data/peta_karhutla*.json. Yang ditambah di sini hanya: tarikan FIRMS mentah per hari UTC (cache CSV),
pemotongan di jam cut-off WIB. hot = LOKASI UNIK per hari WIB (titik_unik.py: M, N, N20, N21, sedang/tinggi, tanpa sel industri; keputusan pemilik 25 Okt 2026), jadi hot_bersih == hot
(kunci dipertahankan untuk pembaca lama) dan 'hot_mandiri' = hitungan ulang terpisah dari baris mentah (pembanding uji).

API:
    hitung(tanggal: date, jam='17:00', hari_n=4, kunci=None) -> {
        'hari': ['YYYY-MM-DD', ...]            # hari_n hari WIB, berakhir di tanggal
        'cutoff': 'YYYY-MM-DDTHH:MM+07:00',
        'faktor': PK.FAKTOR,
        'prov': {'62': {'hot': [..], 'hot_bersih': [..], 'luas': [..], 'belum': [..], 'padam': [..]}},   # firespot tidak di sini: firespot_hari.py
        'kab':  {'62|Kotawaringin Barat': {... sama ...}},       # kunci persis properties.kunci layar
        'kec':  {'62|Kotawaringin Barat|Kumai': {... sama ...}},
    }   # luas/belum/padam float belum dibulatkan (bulatkan sekali di deck), hot int
CLI:
    python3 satelit.py --tanggal 2026-10-25 [--jam 17:00] [--hari 4] [--keluar angka.json]
    python3 satelit.py --uji      # hari lengkap 23 Okt (jam 23:59) harus sama dengan public/data/peta_karhutla.json lokal (bangun --penuh dengan rumus F20/F21)
Butuh FIRMS_MAP_KEY (env atau .env repo). CSV mentah di cache/raw/ (di-ignore git).

Kawah gunung api KELUAR dari semua angka deck (pemilik 19 Des 2026: "keluarin semua kawah"; 18 Des baru Semeru): deteksi dalam
aturan.RADIUS_GUNUNG_API (3 km) dari puncak aturan.GUNUNG_API dibuang sebelum dihitung (hot, luas, belum, padam). Website ikut membuangnya sejak
1 Jan 2027; hanya hari website yang masih memuat kawah (bersih_dari) dikoreksi dengan selisih_kawah() + kurangi_kawah(). hitung(..., kawah=True) = perilaku lama
(dipakai uji() terhadap berkas website)."""
import csv, datetime as dt, io, json, os, re, sys, urllib.request
from collections import defaultdict

AKAR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(AKAR, 'scripts', 'data'))
import peta_karhutla as PK   # noqa: E402
import titik_palsu as TP      # noqa: E402
import titik_unik as TU       # noqa: E402
import aturan                 # noqa: E402
from wilayah import Wilayah   # noqa: E402

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', 'raw')
SUMBER = ('MODIS_NRT', 'VIIRS_SNPP_NRT', 'VIIRS_NOAA20_NRT', 'VIIRS_NOAA21_NRT')
WIB = PK.WIB


def kunci_firms(kunci=None):
    if kunci or os.environ.get('FIRMS_MAP_KEY'):
        return kunci or os.environ['FIRMS_MAP_KEY']
    m = re.search(r'^FIRMS_MAP_KEY=(\S+)', open(os.path.join(AKAR, '.env')).read(), re.M)
    if not m:
        sys.exit('FIRMS_MAP_KEY tidak ada (env atau .env)')
    return m.group(1)


TELAT = dt.timedelta(hours=5)   # FIRMS NRT bisa terbit > 4 jam sesudah lintasan (30 Nov 2026: NOAA-20 13.37 WIB belum ada pukul 18.00)
_DITARIK = set()                 # berkas yang sudah ditarik ulang di proses ini: sah tanpa syarat (tidak diunduh dua kali dalam satu jalan)


def csv_hari(src, u, cutoff, kunci, segar=False):
    """CSV FIRMS satu sumber satu hari UTC. Cache sah bila ditarik >= TELAT sesudah cut-off (lintasan sebelum cut-off sudah terbit) atau
    >= 12 jam sesudah hari UTC-nya berakhir. Dulu cukup 'sesudah cut-off': cache 18.01 tanpa lintasan siang yang belum terbit dipakai terus
    (deck 30 Nov 2026 kurang 84 titik). segar=True selalu menarik ulang (penunggu lintasan)."""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f'{src}-{u.isoformat()}.csv')
    akhir = dt.datetime.combine(u + PK.HARI, dt.time(), PK.UTC)
    if os.path.exists(f) and not segar:
        t = dt.datetime.fromtimestamp(os.path.getmtime(f), PK.UTC)
        if f in _DITARIK or t >= akhir + PK.TRUST or t >= cutoff + TELAT:
            return open(f).read()
    if kunci == 'publik':   # jalan.py harian: cache/raw diisi dari unduhan publik; mesin tanpa cache itu menarik dengan kunci .env
        kunci = kunci_firms()
    url = f'https://firms.modaps.eosdis.nasa.gov/api/area/csv/{kunci}/{src}/{PK.BBOX}/1/{u.isoformat()}'
    for coba in range(4):   # FIRMS kadang macet di tengah unduhan; coba ulang lebih cepat daripada menunggu satu sambungan lama
        try: teks = urllib.request.urlopen(url, timeout=120).read().decode(); break
        except (TimeoutError, OSError):
            if coba == 3: raise
    if not teks.startswith('latitude'):
        sys.exit(f'FIRMS {src} {u}: jawaban bukan CSV ({teks[:60]!r})')
    open(f, 'w').write(teks)
    _DITARIK.add(f)
    return teks


def _kawah(r):
    """True bila baris FIRMS jatuh dalam radius kawah gunung api aktif (aturan.gunung_api)."""
    return bool(aturan.gunung_api(float(r['latitude']), float(r['longitude'])))


def hitung(tanggal, jam='17:00', hari_n=4, kunci=None, kawah=False):
    cutoff = dt.datetime.combine(tanggal, dt.time.fromisoformat(jam), WIB)
    hari = [tanggal - (hari_n - 1 - i) * PK.HARI for i in range(hari_n)]
    utc = [hari[0] - (PK.WARM + 1 - i) * PK.HARI for i in range((tanggal - hari[0]).days + PK.WARM + 2)]   # hari_data(d) butuh UTC d-1, d; hitung(d) butuh d-2; cluster firespot (belum padam "baru") butuh UTC d-7
    kunci = kunci_firms(kunci)
    sel_ind, _ = TP.sel_industri()
    semua = []
    for u in utc:
        for src in SUMBER:
            for r in csv.DictReader(io.StringIO(csv_hari(src, u, cutoff, kunci))):
                t = dt.datetime.strptime(r['acq_date'] + r['acq_time'].zfill(4), '%Y-%m-%d%H%M').replace(tzinfo=PK.UTC)
                if t >= cutoff or (not kawah and _kawah(r)):
                    continue
                semua.append((src, r))
    w = Wilayah()
    rek = PK.rekam(semua, w, '', sel_ind, kawah=True)   # kawah sudah disaring di atas menurut argumen kawah
    for u in utc:
        rek.setdefault(u.isoformat(), PK.baru_rekaman(''))
    hd = {d: PK.hari_data(rek, d) for d in utc if d >= hari[0] - 2 * PK.HARI}
    for d in hari:
        PK.pasang_ya(rek, hd[d], d)   # belum padam = lokasi unik bertahan ATAU baru di cluster firespot "ya" (PK.fs_hari)
    # pembanding mandiri: titik_unik.unik langsung atas baris mentah (tanpa rekam/hari_data), berurut waktu, hari WIB
    pts = []
    for _, r in semua:
        sen = {'Terra': 'M', 'Aqua': 'M'}.get(r['satellite'], r['satellite'])
        la, lo = float(r['latitude']), float(r['longitude'])
        if sen in TU.SENSOR and PK.sedang(r) and not TP.palsu(la, lo, sel_ind):
            t = dt.datetime.strptime(r['acq_date'] + r['acq_time'].zfill(4), '%Y-%m-%d%H%M').replace(tzinfo=PK.UTC)
            pts.append({'s': sen, 'c': 1, 'lat': la, 'lon': lo, 't': t, 'wib': t.astimezone(WIB).date().isoformat()})
    pts.sort(key=lambda x: x['t'])
    mandiri, mentah = defaultdict(int), defaultdict(int)
    for x in pts:
        a_ = w.cari(x['lon'], x['lat'])
        x['p'] = a_[0] if a_ else ''
        mentah[(x['wib'], x['p'])] += 1
    for x in TU.unik(pts, lambda x: x['wib']):
        mandiri[(x['wib'], x['p'])] += 1
    out = {'prov': {}, 'kab': {}, 'kec': {}}
    def isi(tingkat, k, i, hot, luas, belum, padam):
        o = out[tingkat].setdefault(k, {m: [0] * hari_n for m in ('hot', 'hot_bersih', 'luas', 'belum', 'padam')})
        o['hot'][i], o['luas'][i], o['belum'][i], o['padam'][i] = hot, luas, belum, padam
        o['hot_bersih'][i] = hot   # hot sudah bersih
    for i, d in enumerate(hari):
        for k, (h, l, b, p) in PK.hitung(hd, d).items():
            isi('prov', k, i, h, l, b, p)
        for k, (h, l, b, p) in PK.hitung_wil(hd, d).items():
            isi('kec' if k.count('|') == 2 else 'kab', k, i, h, l, b, p)
    mand = {k: [mandiri.get((d.isoformat(), k), 0) for d in hari] for k in PK.PROVINSI}
    mentah_p = {k: [mentah.get((d.isoformat(), k), 0) for d in hari] for k in PK.PROVINSI}
    return {'hari': [d.isoformat() for d in hari], 'cutoff': cutoff.isoformat(timespec='minutes'), 'faktor': PK.FAKTOR, 'hot_mandiri': mand, 'hot_mentah': mentah_p, **out}


M4 = ('hot', 'luas', 'belum', 'padam')


def selisih_kawah(tanggal, jam='18:00', hari_n=5, kunci=None):
    """Sumbangan kawah per hari per provinsi: hitung(kawah=True) - hitung(). -> {'YYYY-MM-DD': {prov: {hot|luas|belum|padam: v > 0}}}.
    Selisih negatif (membuang titik kawah menaikkan angka lain: padam lewat tetangga 3x3, atau bobot pita bujur lewat anjlok()) jarang;
    dicatat ke stderr dan diabaikan, bukan menghentikan laporan (pemeriksa 19 Des 2026)."""
    a, b = hitung(tanggal, jam, hari_n, kunci, kawah=True), hitung(tanggal, jam, hari_n, kunci)
    nol, out = {m: [0] * hari_n for m in M4}, {}
    for k, o in a['prov'].items():
        for i, d in enumerate(a['hari']):
            for m in M4:
                v = o[m][i] - b['prov'].get(k, nol)[m][i]
                if v < -1e-9: print(f'PERINGATAN saring kawah menaikkan {m} {k} {d}: {v:+.2f} (diabaikan)', file=sys.stderr)
                if v > 1e-9: out.setdefault(d, {}).setdefault(k, {})[m] = v
    return out


def bersih_dari(js):
    """Hari pertama berkas website yang sudah bebas kawah: harian30.json versi >= 6 = semua hari; peta_karhutla.json = kunci tanpa_kawah_dari. None = belum ada."""
    return js.get('tanpa_kawah_dari') or ('' if 'faktor' not in js and js.get('versi', 1) >= 6 else None)


def kurangi_kawah(js, sel):
    """Salinan berkas website provinsi (harian30.json: prov {kode: [hot per hari]}; peta_karhutla.json: prov {kode: {luas, belum, padam: [..]}})
    dikurangi sel = selisih_kawah(); tak pernah di bawah 0, None tetap None. Hari di luar sel, dan hari yang websitenya sudah bebas kawah (bersih_dari), tidak berubah."""
    import copy
    x, bersih = copy.deepcopy(js), bersih_dari(js)
    for i, d in enumerate(x['hari']):
        if bersih is not None and d >= bersih: continue
        for k, s in sel.get(d, {}).items():
            o = x['prov'].get(k)
            if o is None: continue
            if isinstance(o, list): o[i] = _kurang(o[i], s.get('hot', 0), (k, 'hot', d))
            else:
                for m in ('luas', 'belum', 'padam'):
                    if o[m][i] is not None: o[m][i] = _kurang(o[m][i], s.get(m, 0), (k, m, d))
    return x


def _kurang(v, s, ket):
    """v - s, tak di bawah 0. Selisih jauh di atas nilai website (> 1 titik atau 2,5 ha) = FIRMS sekarang beda dengan yang dilihat website: dicatat."""
    if s - v > (1 if isinstance(v, int) else 2.5): print(f'PERINGATAN kawah {ket}: selisih {s:.2f} > website {v}; dipotong ke 0', file=sys.stderr)
    return max(0, v - s)


def uji():
    """Hari lengkap 23 Okt 2026: luas/belum/padam = berkas website lokal (public/data/peta_karhutla.json, rumus F20/F21 yang sama); hot (lokasi unik) = hitungan ulang mandiri
    titik_unik.unik atas baris mentah, harus sama persis, <= deteksi mentah, dan nasional lebih kecil (sel yang dilihat dua satelit = satu).
    Berkas lokal harus dibangun ulang penuh dengan peta_karhutla.py bila F20/F21 berubah."""
    a = hitung(dt.date(2026, 10, 23), '23:59', 3, kawah=True)   # website ikut menghitung kawah
    P = json.load(open(os.path.join(AKAR, 'public/data/peta_karhutla.json')))
    assert P['faktor'] == PK.FAKTOR, f"berkas lokal memakai faktor {P['faktor']}, mesin {PK.FAKTOR}: bangun ulang penuh"
    ip = P['hari'].index('2026-10-23')
    beda = [(k, m, PK.bul(o[m][-1]), P['prov'][k][m][ip]) for k, o in a['prov'].items() if k in P['prov']
            for m in ('luas', 'belum', 'padam') if abs(PK.bul(o[m][-1]) - (P['prov'][k][m][ip] or 0)) > 1]
    assert not beda, f'luas/belum/padam beda dengan berkas website: {beda[:8]}'
    hm = [(k, o['hot'][-1], a['hot_mandiri'][k][-1]) for k, o in a['prov'].items() if o['hot'][-1] != a['hot_mandiri'][k][-1]]
    assert not hm, f'hot (lokasi unik) beda dengan hitungan mandiri titik_unik: {hm[:8]}'
    assert all(a['hot_mandiri'][k][-1] <= a['hot_mentah'][k][-1] for k in a['hot_mandiri']), 'lokasi unik > deteksi mentah'
    nu, nm = sum(v[-1] for v in a['hot_mandiri'].values()), sum(v[-1] for v in a['hot_mentah'].values())
    assert nu < nm, f'lokasi unik nasional {nu} harus lebih kecil dari deteksi mentah {nm}'
    hp = [(k, o['hot'][-1], P['prov'][k]['hot'][ip]) for k, o in a['prov'].items() if k in P['prov'] and o['hot'][-1] != P['prov'][k]['hot'][ip]]
    assert not hp, f'hot beda dengan peta_karhutla.json lokal: {hp[:8]}'
    print(f'uji lolos: 23 Okt sama dengan berkas website lokal untuk {len(a["prov"])} provinsi; hot = lokasi unik mandiri {nu} dari {nm} deteksi mentah')


if __name__ == '__main__':
    arg = sys.argv[1:]
    if '--uji' in arg:
        uji()
    else:
        nilai = lambda o, b: arg[arg.index(o) + 1] if o in arg else b
        a = hitung(dt.date.fromisoformat(nilai('--tanggal', '')), nilai('--jam', '17:00'), int(nilai('--hari', '4')))
        json.dump(a, open(nilai('--keluar', 'angka_satelit.json'), 'w'), ensure_ascii=False)
        print('ok', a['cutoff'], 'nasional hot', sum(o['hot'][-1] for o in a['prov'].values()),
              'luas', PK.bul(sum(o['luas'][-1] for o in a['prov'].values())), 'belum', PK.bul(sum(o['belum'][-1] for o in a['prov'].values())))
