"""Isi bagian deck Penanganan yang bersumber laporan BNPB/BMKG dari teks WA yang diurai wa_operasi.py (dipanggil penanganan.py).
- slide tabel (slide1.xml): pil PM2.5 = stasiun BMKG tertinggi per provinsi; di luar daftar = "PM2.5 < nilai ke-10". Pil cuaca dari potensi cuaca BMKG.
  Jenis pil (warna + ikon) disalin dari pustaka pil templat 211026 (slide1 dan slide2 sumber), jadi tak bergantung provinsi mana yang ada di baris.
- slide operasi (slide3.xml): armada, OMC 4 provinsi templat (Kalbar, Kalteng, Sumsel, Kalsel), semai 2 provinsi berbahan terbanyak;
  rincian personel per instansi templat dibuang (tidak ada di WA).
  Hanya dengan penanganan.py --operasi (teks WA satgas hari itu); tanpa itu halaman operasi dibuang (tambah_peta.buang_slide),
  karena WA satgas tidak diarsipkan dan hari lampau tak bisa diisi."""
import re
from kisi import lebar_teks

X_PM, X_CU = 2798064, 3767328   # x pil PM2.5 dan pil cuaca di tiap baris
T0, PB = 2316480, 518160         # y pil baris 1 tabel, jarak baris
BULAN = ('Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember')
bln = lambda d: f'{d.day} {BULAN[d.month - 1][:3]}'


def rep(s, a, b, n=1):
    assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)


def blok(s, x, y):
    """(awal, akhir) potongan XML satu pil: <p:sp> bentuk di (x, y) + <p:pic> ikon + <p:sp> teks."""
    m = re.search(rf'<p:sp>(?:(?!</p:sp>).)*?<a:off x="{x}" y="{y}"/>(?:(?!</p:sp>).)*?</p:sp>\s*<p:pic>.*?</p:pic>\s*<p:sp>.*?</p:sp>', s, re.S)
    assert m and m.group(0).count('<p:sp>') == 2, (x, y); return m.start(), m.end()


def isi_pil(s, x, y, teks, donor_y=None):
    """Ganti teks pil di (x, y). donor_y: salin jenis pil (warna, ikon, warna teks) dari pil di (x, donor_y)."""
    a, b = blok(s, x, y)
    if donor_y is not None:
        da, db = blok(s, x, donor_y)
        baru = re.sub(r'<a:off x="(\d+)" y="(\d+)"/>', lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) - donor_y + y}"/>', s[da:db])
        ids = re.findall(r'<p:cNvPr id="(\d+)"', s[a:b])   # pakai id pil lama: tetap unik
        baru = re.sub(r'<p:cNvPr id="\d+"', lambda m, it=iter(ids): f'<p:cNvPr id="{next(it)}"', baru)
        s = s[:a] + baru + s[b:]; a, b = blok(s, x, y)
    pot = s[a:b]
    lama = re.findall(r'<a:t>([^<]*)</a:t>', pot); assert len(lama) == 1, lama
    pot = pot.replace(f'<a:t>{lama[0]}</a:t>', f'<a:t>{teks}</a:t>')
    if len(teks) > 12: pot = pot.replace('wrap="square"', 'wrap="none"')   # "CERAH BERAWAN" sedikit lebih lebar dari kotak teks; muat di dalam pil
    # teks lebih lebar dari kotaknya tertutup pil sebelah ("231 SGT TDK SEH", 28 Okt 2026): huruf dikecilkan secukupnya, pil lain tetap
    tx = next(t for t in re.findall(r'<p:sp>.*?</p:sp>', pot, re.S) if '<a:t>' in t)   # kotak tulisan pil (bukan latar/ikon)
    kotak, sz = int(re.search(r'<a:ext cx="(\d+)"', tx).group(1)), int(re.search(r'sz="(\d+)"', tx).group(1))
    w = lebar_teks([(teks.replace('&lt;', '<'), sz, True)])
    if w > kotak * 1.02:   # metrik Arial sedikit lebih lebar dari Roboto: "HUJAN SEDANG" (+1,5%) tampil utuh, jangan ikut dikecilkan
        pot = pot.replace(tx, re.sub(r'sz="\d+"', f'sz="{sz * kotak // w // 10 * 10}"', tx))
    return s[:a] + pot + s[b:]


def teks(s, lama, baru, n=1):
    return rep(s, f'<a:t>{lama}</a:t>', f'<a:t>{baru}</a:t>', n)


def sp_di(s, x, y):
    """(awal, akhir) satu <p:sp> dengan offset (x, y); harus tunggal."""
    hit = [m.span() for m in re.finditer(r'<p:sp>(?:(?!</p:sp>).)*?</p:sp>', s, re.S) if f'<a:off x="{x}" y="{y}"/>' in m.group(0)]
    assert len(hit) >= 1, (x, y); return hit


def ubah_sp(s, x, y, teks_baru=None, x_baru=None, cx=None, semua=True):
    """Ubah semua <p:sp> di (x, y) (bentuk + kotak teksnya): teks, posisi x, lebar."""
    for a, b in reversed(sp_di(s, x, y)):
        p = s[a:b]
        if teks_baru is not None and '<a:t>' in p:
            lama = re.findall(r'<a:t>([^<]*)</a:t>', p)   # teks bertingkat ('10' + ' unit'): run pertama saja
            p = p.replace(f'<a:t>{lama[0]}</a:t>', f'<a:t>{teks_baru}</a:t>', 1)
        if cx is not None: p = re.sub(r'(<a:off x=")\d+(" y="\d+"/><a:ext cx=")\d+', lambda m: f'{m.group(1)}{x_baru if x_baru is not None else x}{m.group(2)}{cx}', p)
        elif x_baru is not None: p = p.replace(f'<a:off x="{x}" y="{y}"/>', f'<a:off x="{x_baru}" y="{y}"/>')
        s = s[:a] + p + s[b:]
    return s


def lebar_pil(t): return round(72000 * len(t) + 130000)   # sejalan dengan pil yang ada: 'BELUM HUJAN' 925.373, 'HUJAN RINGAN–LEBAT' 1.386.230



def pustaka(sl1, sl2):
    """Pil contoh per jenis dari slide templat sumber (slide2: rId diberi awalan S2 seperti ganti.py). -> {(x, jenis): xml}"""
    out = {}
    for s, awal in ((sl1, ''), (sl2, 'S2')):
        for x in (X_PM, X_CU):
            for m in re.finditer(rf'<p:sp>(?:(?!</p:sp>).)*?<a:off x="{x}" y="(\d+)"/>(?:(?!</p:sp>).)*?</p:sp>\s*<p:pic>.*?</p:pic>\s*<p:sp>.*?</p:sp>', s, re.S):
                b, t = m.group(0), re.findall(r'<a:t>([^<]*)</a:t>', m.group(0))[0]
                j = ('berbahaya' if 'BERBAHAYA' in t else 'tidak sehat' if 'SEHAT' in t else 'rendah') if x == X_PM else \
                    ('hujan' if 'HUJAN' in t and 'TANPA' not in t else 'angin' if 'ANGIN' in t else 'cerah')
                if awal: b = re.sub(r'r:embed="(\w+)"', rf'r:embed="{awal}\1"', b)
                out.setdefault((x, j), (int(m.group(1)), b))
    return out


def pasang(s, lib, x, y, jenis, teks_):
    """Ganti pil di (x, y) dengan pil jenis itu dari pustaka (posisi digeser, id lama dipakai), lalu isi teksnya."""
    y0, b = lib[(x, jenis)]
    a, z = blok(s, x, y)
    baru = re.sub(r'<a:off x="(\d+)" y="(\d+)"/>', lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) - y0 + y}"/>', b)
    ids = re.findall(r'<p:cNvPr id="(\d+)"', s[a:z])
    baru = re.sub(r'<p:cNvPr id="\d+"', lambda m, it=iter(ids): f'<p:cNvPr id="{next(it)}"', baru)
    s = s[:a] + baru + s[z:]
    return isi_pil(s, x, y, teks_)


def ganti_tabel(s, lib, top6, bm):
    """bm dari wa_operasi.bmkg (stasiun BMKG tertinggi; provinsi di luar daftar tak punya angka) ATAU pil_sendiri.bahan
    (rata-rata provinsi, semua provinsi punya angka). Keduanya sebentuk, jadi kedua kelas rendah ikut dilayani di sini."""
    for i, k in enumerate(top6):
        y = T0 + i * PB
        v, kat = (bm['pm'][k][0], bm['pm'][k][1]) if k in bm['pm'] else (None, '')
        if 'bahaya' in kat:
            s = pasang(s, lib, X_PM, y, 'berbahaya', f'{round(v)} BERBAHAYA')
        elif 'tidak sehat' in kat:
            s = pasang(s, lib, X_PM, y, 'tidak sehat', f'{round(v)} SGT TDK SEHAT' if 'sangat' in kat else f'{round(v)} TIDAK SEHAT')
        elif v is not None:
            s = pasang(s, lib, X_PM, y, 'rendah', f'{round(v)} {kat.upper()}' if kat else f'PM2.5 {round(v)}')
        else:
            s = pasang(s, lib, X_PM, y, 'rendah', f'PM2.5 &lt; {round(bm["pm_ke10"])}')
        h, a = k in bm['hujan'] or k in bm['lebat'], k in bm['angin']
        if 'mm' in bm:
            # 2 Nov 2026 (klarifikasi pemilik "HUJAN SEDANG"): kelas resmi BMKG dari hujan model 24 jam, angka mm ikut tampil supaya
            # gerimis model 1-3 mm tidak terbaca sebagai hujan berarti
            import pil_sendiri
            v = bm['mm'].get(k, 0.0); kl = pil_sendiri.kelas_hujan(round(v) if v >= 10 else v)   # kelas dari angka yang tampil: 19,6 dan 20,1 sama-sama 20 MM (1 Jan 2027)
            mm = f'{v:.1f}'.replace('.', ',') if v < 10 else f'{round(v)}'
            s = pasang(s, lib, X_CU, y, 'hujan' if kl else 'angin' if a else 'cerah',
                       # pil selebar "HUJAN SEDANG": ikon awan hujan sudah berkata "hujan", jadi teks = kelas + mm ("RINGAN 2,1 MM")
                       ('SGT LEBAT' if kl == 'sangat lebat' else 'EKSTREM') if kl in ('sangat lebat', 'ekstrem') else f'{kl.upper()} {mm} MM' if kl else 'ANGIN KENCANG' if a else 'TIDAK HUJAN')
        else:   # WA BMKG pagi = peringatan potensi hujan untuk beberapa hari ke depan, bukan hujan yang sudah terjadi
            s = pasang(s, lib, X_CU, y, 'hujan' if h else 'angin' if a else 'cerah',
                       ('POTENSI HUJAN LEBAT' if k in bm['lebat'] else 'POTENSI HUJAN') if h else 'ANGIN KENCANG' if a else 'CERAH BERAWAN')
    # legenda biru = pil cuaca saja (pemilik 27 Okt 2026: "bukannya prakiraan cuaca?"); tanggal PM2,5 pil_sendiri (hari sebelumnya) tak ditulis
    leg = f'hujan 24 jam {bm["periode_hujan"]}' if 'periode_hujan' in bm else f'prakiraan BMKG {bm["periode"]}'
    return rep(s, '<a:t>prakiraan cuaca 20–22 Okt</a:t>', f'<a:t>{leg}</a:t>')



def ganti_tabel_banjir(s, lib, top6, st, h3, tgl):
    """Versi banjir dari ganti_tabel: kolom pil kiri = status banjir provinsi hari laporan (wilayah_hari, tertinggi kabupaten),
    kolom pil kanan = hujan 3 hari terakhir tertinggi kecamatan (mm, None = tak ada kecamatan tercatat). Jenis pil dipinjam
    dari pustaka PM2,5/cuaca templat: Awas = merah, Siaga = oranye, lainnya = abu; hujan > 0 = pil hujan."""
    for i, k in enumerate(top6):
        y = T0 + i * PB
        v = st.get(k) or 'Normal'
        s = pasang(s, lib, X_PM, y, {'Awas': 'berbahaya', 'Siaga': 'tidak sehat'}.get(v, 'rendah'), v.upper())
        h = h3.get(k)
        s = pasang(s, lib, X_CU, y, 'hujan' if h else 'cerah', f'HUJAN {round(h)} MM' if h else 'TIDAK TERCATAT')
    s = rep(s, '<a:t>PM2.5 berbahaya</a:t>', '<a:t>status Awas</a:t>')
    s = rep(s, '<a:t>PM2.5 tidak sehat</a:t>', '<a:t>status Siaga</a:t>')
    return rep(s, '<a:t>prakiraan cuaca 20–22 Okt</a:t>', f'<a:t>hujan 3 hari s.d. {tgl}</a:t>')

def singkat(t, n=46):
    t = re.sub(r',?\s+dan\s+', ', ', t.replace('Kabupaten ', '').replace(' dan sekitarnya', ''))
    return t if len(t) <= n else t[:t.rfind(',', 0, n - 5)] + ', dll.'


def hasil_hujan(o, n=40):
    """Keterangan pil hujan OMC (pemilik 11 Nov 2026): bila semua kab/kota sasaran ada di daftar hujan WA -> "Hujan di seluruh
    kabupaten/kota sasaran"; sebagian -> berapa dari berapa sasaran; tanpa sasaran -> lokasi hujan seperti biasa. Dua nama pertama
    daftar hujan bisa bukan sasaran (Sukamara, Lamandau 10 Nov) dan terbaca seolah hasil OMC."""
    h = o.get('hujan')
    if not h: return None
    sas = [k for k in re.split(r',\s*', o.get('sasaran') or '') if k]
    lok = h['lokasi'].lower()
    kena = [k for k in sas if k.lower() in lok]
    if sas and len(kena) == len(sas): return 'Hujan di seluruh kabupaten/kota sasaran'
    if kena: return f'Hujan di {len(kena)} dari {len(sas)} kabupaten/kota sasaran'
    return 'di ' + singkat(h['lokasi'], n)


def daftar_sasaran(t):
    """Sasaran OMC ditulis semua (pemilik 11 Nov 2026: "sebutin aja semua"), nama terakhir dengan "dan"."""
    k = [x for x in re.split(r',\s*', t) if x]
    return k[0] if len(k) == 1 else ', '.join(k[:-1]) + ' dan ' + k[-1]


OMC_BARIS = [('Kalimantan Barat', 3108960, 3170682, 3294126), ('Kalimantan Tengah', 3552444, 3614166, 3737610),
             ('Sumatera Selatan', 3995928, 4057650, 4181094), ('Kalimantan Selatan', 4439412, 4501134, 4624578)]   # nama, y teks, y pil, y titik


def pasang_sp(s, x, y, proto, label):
    """Pil slide operasi = dua <p:sp> (bentuk + teks) di (x, y). Ganti dengan proto (y0, xml) digeser ke y, id lama dipakai, lalu teks + lebar."""
    y0, b = proto
    hit = sp_di(s, x, y); ids = [i for a_, z_ in hit for i in re.findall(r'<p:cNvPr id="(\d+)"', s[a_:z_])]
    baru = b.replace(f'y="{y0}"', f'y="{y}"')
    baru = re.sub(r'<p:cNvPr id="\d+"', lambda m, it=iter(ids): f'<p:cNvPr id="{next(it)}"', baru)
    a0 = hit[0][0]
    for a_, z_ in reversed(hit): s = s[:a_] + s[z_:]
    s = s[:a0] + baru + s[a0:]
    return ubah_sp(s, x, y, label, cx=lebar_pil(label))


def label_hujan(h):
    """Pil hujan slide operasi (pemilik 3 Nov, dari Bang Ghozi "Hujan = hujan ringan aja"): intensitas yang disebut laporan satgas
    ditulis apa adanya ("HUJAN LEBAT", "HUJAN RINGAN–SEDANG"); laporan yang hanya menyebut "hujan" ditulis "HUJAN RINGAN"."""
    i = (h.get('intensitas') or '').strip().upper().replace(' HINGGA ', '–')
    return f'HUJAN {i}' if i else 'HUJAN RINGAN'


def ganti_operasi(s, op):
    # judul dan pil ARMADA UDARA = tanggal laporan WA (pemilik 28 Okt 2026: "bukannya udah ada tanggal 28?"); pil OMC DAN HUJAN dan SEMAI
    # OMC = hari kegiatan WB/OMC/hujan di isinya (1 Nov 2026: "Water bombing dan OMC nya kan tanggal 31 Okt kan?")
    D = op.get('tanggal_laporan') or op['tanggal']
    K = op['tanggal']
    ARMADA = sorted(([n, p, w] for n, (p, w) in op['armada'].items()), key=lambda r: -(r[1] + r[2]))
    # Pemilik 20 Nov 2026 ("Buang panelnya"): armada kosong = panel ARMADA UDARA dibuang (tanpa_panel_armada, sesudah tanpa_kartu_personel);
    # dulu jatuh ke "max() iterable argument is empty" di armada(). Armada DAN OMC kosong = slide ini tidak dibangun (penanganan_otomatis).
    if not any(p + w for _, p, w in ARMADA): ARMADA = []
    s = s.replace('<a:t>2026</a:t>', f'<a:t>{D.year}</a:t>', 1)   # tahun judul (1 Jan 2027)
    s = teks(s, '21', 'TGL#'); s = teks(s, ' Oktober ', f' {BULAN[D.month - 1]} ')   # penanda: hari 15 atau 36 bentrok dengan angka patroli/WB templat (15 Nov 2026)   # judul templat 211026: data per tanggal D
    # personel (per provinsi dan per instansi) tidak diganti: templat sudah memuat angka WA 21 s.d. 26 Okt; WA tak memuat rincian instansi
    pendek = {'Kalimantan Tengah': 'Kalteng', 'Riau': 'Riau', 'Kalimantan Barat': 'Kalbar', 'Sumatera Selatan': 'Sumsel', 'Kalimantan Selatan': 'Kalsel', 'Jambi': 'Jambi'}
    for n, v in op['personel'].items():
        assert f'<a:t>{pendek[n]}</a:t>' in s and f'<a:t>{v:,}</a:t>'.replace(',', '.') in s, f'personel {n} {v} beda dengan templat: isi ulang halaman personel'
    pat, wb = sum(r[1] for r in ARMADA), sum(r[2] for r in ARMADA)
    omc = {n: o for n, o in op['omc'].items() if o['sortie'] or o['sasaran']}   # Kalsel 26 Okt: disasar Hercules yang terbang dari Kalteng
    # baris templat tanpa OMC dibuang (Kalbar 26 Okt; pemilik 27 Okt 2026); 15 Nov 2026: OMC nihil di semua provinsi, baris = provinsi yang hujannya dilaporkan.
    # Pemilik 16 Nov 2026 ("Ya, tambahkan"): provinsi di luar 4 baris templat (Jambi, Riau) mengisi baris templat yang kosong, namanya diganti.
    TPL = [n for n, *_ in OMC_BARIS]
    pilih = [n for n in TPL if n in omc] + [n for n in omc if n not in TPL]
    if not pilih:
        pilih = [n for n in TPL if (op['omc'].get(n) or {}).get('hujan')] + [n for n, o in op['omc'].items() if n not in TPL and o.get('hujan')]
    if len(pilih) > len(TPL): print('PERINGATAN panel OMC hanya 4 baris; tidak tampil:', pilih[len(TPL):]); pilih = pilih[:len(TPL)]
    bebas, slot = [n for n in TPL if n not in pilih], {}   # slot: nama baris templat -> provinsi yang tampil di baris itu
    for n in pilih: slot[n if n in TPL else bebas.pop(0)] = n
    ada = [t for n in pilih for t, v in slot.items() if v == n]   # nama baris templat, urut tampil
    hujan = [n for n in pilih if op['omc'][n].get('hujan')]
    hujan_wa = [n for n, o in op['omc'].items() if o.get('hujan')]   # subjudul: semua provinsi yang hujannya dilaporkan WA, bukan hanya 4 baris OMC
    s = teks(s, '51', str(pat + wb)); s = teks(s, '4 provinsi', 'OMC#'); s = teks(s, '3 provinsi', f'{len(hujan_wa)} provinsi'); s = teks(s, 'OMC#', f'{len(omc)} provinsi')   # penanda: hasil pertama bisa sama dengan teks kedua
    s = teks(s, '15', str(pat)); s = teks(s, '36', str(wb))
    s = teks(s, '51 unit', f'{pat + wb} unit'); s = teks(s, '15 ', f'{pat} '); s = teks(s, '36 ', f'{wb} ')
    s = teks(s, 'TGL#', str(D.day))
    # ---- hujan setelah OMC: 4 baris templat; pil biru (hujan) / abu (belum hujan) dari baris Kalbar / Kalsel templat
    proto = lambda y0: (y0, ''.join(s[a_:z_] for a_, z_ in sp_di(s, 3561885, y0)))
    pil = {'biru': proto(3170682), 'abu': proto(4501134)}   # Kalbar templat = biru (hujan), Kalsel templat = abu (belum hujan)
    s = teks(s, '19 Okt', bln(K)); s = teks(s, '3 dari 4 provinsi hujan', f'{len(hujan)} dari {len(ada)} provinsi hujan')
    s = teks(s, 'HUJAN SETELAH OMC', 'OMC DAN HUJAN')   # baris tanpa sortie (Kalbar 26 Okt) tetap memuat hujan yang dilaporkan WA: bukan hasil OMC
    lama_sas = ['Ketapang, Kayong Utara', 'Barito Selatan, Seruyan, Kotawaringin Timur dan Barat', 'Ogan Ilir, OKI, Banyuasin, Palembang', 'Tabalong, Banjar, Barito Kuala']
    lama_has = ['13 kab/kota, termasuk 2 sasaran', 'di 4 kabupaten sasaran', 'Ogan Ilir dan Lahat', 'radar BMKG 24 jam']
    for (nama, yt, yp, yd), ls, lh in zip(OMC_BARIS, lama_sas, lama_has):
        if slot.get(nama, nama) != nama: s = ubah_sp(s, 795528, yt, teks_baru=slot[nama])   # nama provinsi baris templat diganti
        o = op['omc'].get(slot.get(nama, nama)) or {'sortie': 0, 'hujan': None, 'sasaran': ''}
        s = teks(s, ls, daftar_sasaran(o['sasaran']) if o['sasaran'] else 'tidak ada sortie')
        h = o['hujan']
        label = label_hujan(h) if h else 'BELUM HUJAN'
        s = pasang_sp(s, 3561885, yp, pil['biru' if h else 'abu'], label)
        s = teks(s, lh, hasil_hujan(o) if h else f'belum ada laporan hujan {bln(K)}')
        for e, f in sp_di(s, 676656, yd): s = s[:e] + re.sub(r'val="(4A9BE0|C4CAD3)"', f'val="{"4A9BE0" if h else "C4CAD3"}"', s[e:f]) + s[f:]
    s = rapat_omc(s, ada)
    # ---- semai: 2 provinsi berbahan terbanyak (baris templat Kalteng, Sumsel)
    dua = sorted(((n, o) for n, o in omc.items() if o['sortie']), key=lambda kv: -(kv[1]['nacl'] + kv[1]['dryice']))   # semua, urut bahan terbanyak
    s = teks(s, 'SEMAI DRY ICE', 'SEMAI OMC'); s = teks(s, 'BAHAN SEMAI', 'DRY ICE + NaCl' if any(o['dryice'] for o in op['omc'].values()) else 'NaCl')
    s = teks(s, '20 Okt', bln(D), 2)
    # pil tanggal ARMADA UDARA (panel kanan, x >= 6164428) = tanggal rekap gelar pesawat, bisa sehari sesudah operasi (28 Okt 2026);
    # pil SEMAI OMC (panel kiri) = hari kegiatan
    s = re.sub(rf'(<p:sp>(?:(?!</p:sp>).)*?<a:off x="(\d+)"(?:(?!</p:sp>).)*?<a:t>){bln(D)}(</a:t>)',
               lambda m: m.group(1) + (bln(op.get('tanggal_armada') or D) if int(m.group(2)) >= 6164428 else bln(K)) + m.group(3), s, flags=re.S)
    # lencana = total semua provinsi ber-OMC (subjudul "OMC di N provinsi"), bukan hanya 2 baris yang tampil (Kalsel 1 sortie, 29 Okt 2026)
    tot_s, tot_kg = sum(o['sortie'] for o in omc.values()), sum(o['nacl'] + o['dryice'] for o in omc.values())
    rb = lambda v: f'{v:,.0f}'.replace(',', '.')   # ribuan bertitik
    lab = f'{tot_s} sortie, {rb(tot_kg)} kg'
    cx = lebar_pil(lab) - 60000
    s = ubah_sp(s, 4856836, 4983480, lab, x_baru=4856836 + 1042416 - cx, cx=cx)
    # 4 Nov (pemilik, sesudah pertanyaan "8 sortie atau 10 sortie?"): SEMUA provinsi ber-OMC tampil sebagai baris, supaya jumlah baris
    # sama dengan lencana total. Baris ke-3 dst disalin dari baris templat kedua; rapikan_omc menyusun jaraknya.
    if dua:
        s = baris_semai(s, len(dua))
    else:   # 15 Nov 2026: OMC nihil di semua provinsi; baris templat Kalteng/Sumsel (3.900 kg, 800 kg) tidak boleh tertinggal
        s = baris_semai(s, 1)
        ln, lkg, lso, lh = SEMAI_TEKS[0]
        ganti = {ln: 'Semua provinsi', lkg: '0 kg', lso: '0 sortie', lh: f'OMC tidak dilaksanakan {bln(K)}'}
        s = di_baris(s, SEMAI_Y[0], lambda b: re.sub(r'<a:t>([^<]*)</a:t>', lambda m: f'<a:t>{ganti.get(m.group(1), m.group(1))}</a:t>', b))
        s = pasang_sp(s, 3561885, SEMAI_Y[0] + 61722, pil['abu'], 'TIDAK ADA SORTIE')
    for k, (nama, o) in enumerate(dua):
        ln, lkg, lso, lh = SEMAI_TEKS[min(k, 1)]
        yn = SEMAI_Y[0] if k == 0 else SEMAI_Y[1] + (k - 1) * SEMAI_P
        h = o['hujan']
        kom = ', '.join(x for x in (f'NaCl {rb(o["nacl"])} kg' if o['nacl'] else '', f'dry ice {rb(o["dryice"])} kg' if o['dryice'] else '') if x)
        ganti = {ln: nama, lkg: f'{rb(o["nacl"] + o["dryice"])} kg', lso: f'{o["sortie"]} sortie',
                 lh: hasil_hujan(o) if h else kom}
        s = di_baris(s, yn, lambda b: re.sub(r'<a:t>([^<]*)</a:t>', lambda m: f'<a:t>{ganti.get(m.group(1), m.group(1))}</a:t>', b))
        label = label_hujan(h) if h else 'JARAK PANDANG NAIK' if o['jarak_pandang'] else 'BELUM HUJAN'
        s = pasang_sp(s, 3561885, yn + 61722, pil['abu' if label == 'BELUM HUJAN' else 'biru'], label)
    jumlah = op.get('pemilik') or {}
    assert not jumlah or sum(jumlah.values()) == pat + wb, f'pemilik {jumlah} tidak berjumlah {pat + wb} unit armada'
    if not ARMADA: return kepala_omc(tanpa_instansi(s))   # panel kanan dibuang utuh oleh tanpa_panel_armada
    return kepala_omc(pemilik(armada(tanpa_instansi(s), ARMADA, 5990000 if jumlah else 6300000), jumlah))


def tanpa_panel_omc(x):
    """Pemilik 17 Nov 2026 ("jadinya hapus aja panelnya"): hari tanpa sortie OMC, panel MODIFIKASI CUACA dibuang seluruhnya dan panel ARMADA UDARA
    direntang selebar slide. Kepala panel armada (ikon, judul, pil) digeser saja; kolom batang (mulai x 7.792.060) diregangkan k kali supaya
    batang tetap sebanding jumlah unitnya dan label "N unit" tetap di ujung batang. Dipanggil sesudah tanpa_kartu_personel dan omc_nihil."""
    kiri = re.search(r'<a:off x="548640" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    kanan = re.search(r'<a:off x="6164428" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    assert kiri and kanan, 'dua panel slide Operasi tidak ditemukan'
    atas, bawah = int(kiri.group(1)), int(kiri.group(1)) + int(kiri.group(2))
    dx = 548640 - 6164428; BATANG = 7792060; LEBAR = 11643068 - 548640
    ujung = max(int(m.group(1)) + int(m.group(2)) for m in re.finditer(r'<a:off x="(\d+)" y="\d+"/>\s*<a:ext cx="(\d+)" cy="\d+"/>', x)
                if 6164428 < int(m.group(1)) and int(m.group(1)) + int(m.group(2)) < 11643068 - 1000)   # ujung kanan isi panel armada
    k = (ujung - (BATANG + dx)) / (ujung - BATANG)
    def ubah(m):
        b = m.group(0); o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', b)
        if not o: return b
        x0, y, cx, cy = map(int, o.groups())
        if not atas <= y < bawah: return b
        if x0 < 6100000: return ''   # panel MODIFIKASI CUACA dan semua isinya
        if x0 == 6164428 and cx == 5478628: x1, cx1 = 548640, LEBAR   # bingkai panel armada
        elif x0 >= BATANG and y > 2000000:   # kolom batang: diregangkan; label unit (cx 640080) hanya digeser
            x1 = round(BATANG + dx + (x0 - BATANG) * k); cx1 = cx if cx == 640080 else round(cx * k)
        else: x1, cx1 = x0 + dx, cx
        return b.replace(o.group(0), f'<a:off x="{x1}" y="{y}"/><a:ext cx="{cx1}" cy="{cy}"/>', 1)
    return re.sub(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', ubah, x, flags=re.S)


def armada_ada(op):
    """Ada unit armada udara di laporan (patroli atau WB)."""
    return any(sum(v) for v in (op.get('armada') or {}).values())


def omc_ada(op):
    """Ada provinsi ber-OMC (sortie atau sasaran), ukuran yang sama dengan ganti_operasi."""
    return any(o['sortie'] or o['sasaran'] for o in (op.get('omc') or {}).values())


def tanpa_panel_armada(x):
    """Pemilik 20 Nov 2026 ("Buang panelnya"): hari tanpa armada udara di laporan Satgas, panel ARMADA UDARA dibuang dan panel MODIFIKASI CUACA
    direntang selebar slide. Bilah dan garis lebar tetap berjarak sama dari tepi panel. Di dalam tabel (dari baris kepala PROVINSI sampai garis
    kepala bagian berikutnya) isi bergeser per kolom, sehingga pil, latarnya, dan keterangan di bawahnya tetap sejajar; label kepala tabel melebar
    mengikuti kolomnya. Di baris kepala bagian (ikon, judul, pil tanggal) isi tetap, lencana di tepi kanan ikut ke tepi kanan baru.
    Subjudul: "N armada udara dan OMC di" menjadi "OMC di". Dipanggil sesudah tanpa_kartu_personel."""
    kiri = re.search(r'<a:off x="548640" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    kanan = re.search(r'<a:off x="6164428" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    assert kiri and kanan, 'dua panel slide Operasi tidak ditemukan'
    atas, bawah = int(kiri.group(1)), int(kiri.group(1)) + int(kiri.group(2))
    L0, W0 = 548640, 5478628; R0 = L0 + W0; geser = (11643068 - 548640) - W0
    blok = []
    for m in re.finditer(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', x, re.S):
        o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', m.group(0))
        if o: blok.append((tuple(map(int, o.groups())), m.group(0)))
    lebar = lambda g: atas <= g[1] < bawah and g[0] < 6100000 and g[0] + g[2] <= R0 and g[2] >= 0.6 * W0 and not (g[0] == L0 and g[2] == W0)
    garis = sorted(g[1] for g, b in blok if lebar(g) and g[3] == 0 and atas <= g[1] < bawah)
    kepala = sorted({g[1] for g, b in blok if g[0] < 6100000 and 'txBox="1"' in b and '<a:t>PROVINSI</a:t>' in b})
    assert kepala, 'kepala tabel PROVINSI panel MODIFIKASI CUACA tidak ditemukan'
    tabel = []   # (y kepala, y akhir, [tepi kiri kolom])
    for i, yh in enumerate(kepala):
        akhir = max([L for L in garis if L < kepala[i + 1]] or [bawah]) if i + 1 < len(kepala) else bawah
        kol = sorted(g[0] for g, b in blok if g[1] == yh and g[0] < 6100000 and 'txBox="1"' in b)
        tabel.append((yh, akhir, kol))
    B0 = min(kol[0] for _, _, kol in tabel); WB = max(g[0] + g[2] for g, b in blok if lebar(g)) - B0; kb = (WB + geser) / WB
    def ubah(m):
        b = m.group(0); o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', b)
        if not o: return b
        x0, y, cx, cy = map(int, o.groups())
        if y == 905256:   # subjudul
            return re.sub(r'<a:r>(?:(?!</a:r>).)*?<a:t>\d+</a:t></a:r>((?:(?!<a:r>).)*?<a:r>(?:(?!</a:r>).)*?<a:t>) armada udara dan OMC di </a:t>',
                          lambda n: n.group(1) + 'OMC di </a:t>', b, count=1, flags=re.S)
        if not atas <= y < bawah: return b
        if x0 >= 6100000: return ''   # panel ARMADA UDARA dan semua isinya
        t = next((t for t in tabel if t[0] <= y < t[1]), None)
        if x0 == L0 and cx == W0: x1, cx1 = L0, W0 + geser   # bingkai panel
        elif cx >= 0.6 * W0: x1, cx1 = x0, cx + geser   # bilah kepala tabel, garis pemisah
        elif t is None: x1, cx1 = (x0 + geser if R0 - (x0 + cx) < 0.12 * W0 else x0), cx   # baris kepala bagian
        else:
            c = max([k for k in t[2] if k <= x0 + 50000] or [t[2][0]])
            x1 = x0 + round((c - B0) * (kb - 1))
            ctr = 'algn="ctr"' in b
            cx1 = round(cx * kb) if 'txBox="1"' in b and (y == t[0] or not ctr) else cx   # label kepala dan teks rata kiri melebar; pil tetap
        return b.replace(o.group(0), f'<a:off x="{x1}" y="{y}"/><a:ext cx="{cx1}" cy="{cy}"/>', 1)
    return re.sub(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', ubah, x, flags=re.S)


def omc_nihil(x, hari):
    """Pemilik 17 Nov 2026 ("bilang aja tidak ada OMC yang dilakukan"; lalu: "2 header ini tetep ada ... cuma tulis italic dan fontnya jadi abu"):
    hari tanpa sortie OMC di semua provinsi, kepala bagian OMC DAN HUJAN dan SEMAI OMC (ikon, judul, pil tanggal, lencana) tetap, tetapi tabel
    di bawah keduanya (pita kolom dan baris "tidak ada sortie" berpil hujan, yang terbaca seolah hujan itu hasil OMC) diganti satu kalimat
    miring abu. Subjudul ikut: tanpa "OMC di 0 provinsi dengan hujan di N provinsi". Dipanggil bingkai.py SESUDAH panel direntang
    (tanpa_kartu_personel), atas XML slide Operasi; `hari` = tanggal kegiatan, mis. "16 November 2026"."""
    garis = sorted(int(m.group(1)) for m in re.finditer(r'<a:off x="676656" y="(\d+)"/>\s*<a:ext cx="5222596" cy="0"/>', x))
    panel = [tuple(map(int, m.groups())) for m in re.finditer(r'<a:off x="548640" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)]
    assert garis and panel, 'panel MODIFIKASI CUACA tidak ditemukan'
    atas, bawah = garis[0], panel[0][0] + panel[0][1]   # garis di bawah judul panel s.d. dasar panel
    KEPALA = 250000   # tinggi baris kepala bagian di bawah garisnya (ikon, judul, pil tanggal, lencana)
    blok = [(m.span(), m.group(0), re.search(r'<a:off x="(\d+)" y="(\d+)"/>', m.group(0))) for m in re.finditer(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', x, re.S)]
    teks_y = lambda t: [int(o.group(2)) for _, b, o in blok if o and f'<a:t>{t}</a:t>' in b]
    bagian = [max(L for L in garis if L <= teks_y(t)[0]) for t in ('OMC DAN HUJAN', 'SEMAI OMC')]   # garis tiap kepala bagian
    def buang(m):
        o = re.search(r'<a:off x="(\d+)" y="(\d+)"/>', m.group(0))
        if not o or int(o.group(1)) >= 6100000 or not atas < int(o.group(2)) < bawah: return m.group(0)
        return m.group(0) if any(L <= int(o.group(2)) < L + KEPALA for L in bagian) else ''
    x = re.sub(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', buang, x, flags=re.S)
    nid = max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', x)))
    rpr = ('<a:rPr lang="id-ID" sz="960" i="1" dirty="0"><a:solidFill><a:srgbClr val="6B7280"/></a:solidFill>'
           '<a:latin typeface="Roboto" pitchFamily="34" charset="0"/><a:ea typeface="Roboto" pitchFamily="34" charset="-122"/>'
           '<a:cs typeface="Roboto" pitchFamily="34" charset="-120"/></a:rPr>')
    # pemilik 17 Nov: lencana "N dari M provinsi hujan" dibuang (pil latar + teksnya berbagi xfrm yang sama)
    lencana = [re.search(r'<a:off [^>]*/>\s*<a:ext [^>]*/>', b).group(0) for _, b, _ in blok if 'provinsi hujan</a:t>' in b]
    for f in lencana:
        x = re.sub(r'<p:sp>(?:(?!</p:sp>).)*?' + re.escape(f) + r'(?:(?!</p:sp>).)*?</p:sp>', '', x, flags=re.S)
    # kalimat di tengah ruang kosong tiap bagian, mendatar dan tegak (pemilik 17 Nov: "bikin center")
    batas = bagian[1:] + [bawah]
    for k, (L, B) in enumerate(zip(bagian, batas)):
        nid += 1; y = L + KEPALA
        x = x.replace('</p:spTree>', f'<p:sp><p:nvSpPr><p:cNvPr id="{nid}" name="OMC nihil {k + 1}"></p:cNvPr><p:cNvSpPr txBox="1"/><p:nvPr></p:nvPr></p:nvSpPr>'
                      f'<p:spPr><a:xfrm><a:off x="676656" y="{y}"/><a:ext cx="5222596" cy="{B - y}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst></a:avLst></a:prstGeom>'
                      '<a:noFill/><a:ln></a:ln></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr"></a:bodyPr><a:lstStyle/>'
                      f'<a:p><a:pPr algn="ctr" indent="0" marL="0"><a:buNone/></a:pPr><a:r>{rpr}<a:t>Tidak ada OMC yang dilakukan pada {hari}.</a:t></a:r></a:p></p:txBody></p:sp></p:spTree>')
    # subjudul: "7 armada udara dan OMC di 0 provinsi dengan hujan di 3 provinsi" -> "7 armada udara tergelar, tidak ada OMC yang dilakukan"
    pp = r'(?:<a:pPr(?:(?!</a:pPr>).)*?</a:pPr>)?'
    x, n = re.subn(r'<a:t> armada udara,? dan OMC di </a:t></a:r>' + pp + r'<a:r>(?:(?!</a:r>).)*?</a:r>' + pp + r'<a:r>(?:(?!</a:r>).)*?<a:t> dengan hujan di </a:t></a:r>'
                   + pp + r'<a:r>(?:(?!</a:r>).)*?</a:r>', '<a:t> armada udara tergelar, tidak ada OMC yang dilakukan</a:t></a:r>', x, count=1, flags=re.S)
    assert n == 1, 'subjudul slide Operasi tidak berpola "armada udara dan OMC di ... dengan hujan di ..."'
    return x


SEMAI_Y, SEMAI_P = (5340096, 5783580), 443484   # y nama baris semai templat (Kalteng, Sumsel); jarak baris templat
SEMAI_TEKS = [('Kalimantan Tengah', '3.900 kg', '5 sortie', 'pagi, 1.907 ke 1.200'),
              ('Sumatera Selatan', '800 kg', '1 sortie', 'Palembang, 700 m ke 7.000 m')]   # teks templat: nama, bahan, sortie, hasil


def _blok_baris(s, yn):
    """[(awal, akhir)] <p:sp>/<p:pic> panel kiri (x < 6.100.000) milik baris bernama di y yn: nama, bahan, pil sortie, pil hasil,
    titik, keterangan (y yn s.d. yn + 400.000)."""
    hasil = []
    for m in re.finditer(r'<p:(sp|pic)>.*?</p:\1>', s, re.S):
        o = re.search(r'<a:off x="(\d+)" y="(\d+)"/>', m.group(0))
        if o and int(o.group(1)) < 6100000 and yn <= int(o.group(2)) < yn + 400000: hasil.append(m.span())
    return hasil


def di_baris(s, yn, f):
    for a, b in reversed(_blok_baris(s, yn)): s = s[:a] + f(s[a:b]) + s[b:]
    return s


def baris_semai(s, n):
    """Baris SEMAI OMC jadi n: baris templat kedua disalin (geser SEMAI_P per salinan) atau dibuang bila n == 1."""
    blok = [s[a:b] for a, b in _blok_baris(s, SEMAI_Y[1])]
    assert len(blok) >= 6, f'baris semai templat kedua: {len(blok)} bentuk'
    if n == 1:
        for a, b in reversed(_blok_baris(s, SEMAI_Y[1])): s = s[:a] + s[b:]
        return s
    nid = max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', s)))
    tambah = ''
    for k in range(1, n - 1):
        for b in blok:
            b = re.sub(r'<a:off x="(\d+)" y="(\d+)"/>', lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) + k * SEMAI_P}"/>', b)
            nid += 1; tambah += re.sub(r'<p:cNvPr id="\d+"', f'<p:cNvPr id="{nid}"', b, count=1)
    return s.replace('</p:spTree>', tambah + '</p:spTree>')


def rapat_omc(s, ada):
    """Baris OMC templat yang provinsinya tidak ada di `ada` dibuang; sisanya dibagi rata di tempat 4 baris templat."""
    A0, PB = OMC_BARIS[0][1], OMC_BARIS[1][1] - OMC_BARIS[0][1]; slot = 4 * PB // len(ada)
    dy = {}
    for nama, yt, yp, yd in OMC_BARIS:   # tiap baris: titik (yd), nama & sasaran (yt), pil (yp), keterangan hasil (yp + 164592)
        for y in (yt, yp, yp + 164592, yd):
            dy[y] = A0 + ada.index(nama) * slot + (slot - PB) // 2 - yt if nama in ada else None
    def ubah(m):
        b = m.group(0); o = re.search(r'<a:off x="(\d+)" y="(\d+)"/>', b)
        if not o or int(o.group(1)) not in (676656, 795528, 2027869, 3561885) or int(o.group(2)) not in dy: return b
        d = dy[int(o.group(2))]
        return '' if d is None else b.replace(o.group(0), f'<a:off x="{o.group(1)}" y="{int(o.group(2)) + d}"/>', 1)
    return re.sub(r'<p:(sp|pic)>.*?</p:\1>', ubah, s, flags=re.S)


PIL_PEMILIK = {'BNPB': 6895948, 'TNI': 7659472, 'Kemenhut': 8322412, 'PT Sinarmas': 9236812}   # x kotak pil templat; ikon +73152, tulisan +164592


def pemilik(s, jumlah):
    """Baris PEMILIK armada dari rekap WA (A. BERDASARKAN INSTANSI), urutan WA (pemilik 27 Okt 2026). Pil templat disalin beserta ikonnya;
    Pemda = pil Kemenhut berikon ikon/pemda.png (rIdPemda, dipasang penanganan.py); swasta lain (PT LNG, 4 Nov) = pil PT Sinarmas. Tanpa rekap: baris PEMILIK dibuang."""
    Y, YI = 6108192, 6140196
    cari = lambda tag, x, y: re.search(rf'<p:{tag}>(?:(?!</p:{tag}>).)*?<a:off x="{x}" y="{y}"/>(?:(?!</p:{tag}>).)*?</p:{tag}>', s, re.S).group(0)
    pil = {n: [cari('sp', x, Y), cari('pic', x + 73152, YI), cari('sp', x + 164592, Y)] for n, x in PIL_PEMILIK.items()}
    for b in (b for blok in pil.values() for b in blok): s = s.replace(b, '', 1)
    if not jumlah:
        return re.sub(r'<p:sp>(?:(?!</p:sp>).)*?<a:off x="\d+" y="(?:6108192|6044184)"/>(?:(?!</p:sp>).)*?</p:sp>', '', s, flags=re.S)
    nid = max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', s)))
    x, tambah = 6895948, ''
    # pil keenam (PT LNG, 4 Nov) melewati panel: bantalan tulisan dikecilkan hanya bila lebar bawaan tidak muat
    lebar = lambda pad: x - 64008 + sum(pad + 50292 * len(f'{k}  {v}') + 182880 + 64008 for k, v in jumlah.items())
    PAD = 114300 if lebar(114300) <= 11551920 else 45720
    for nama, n in jumlah.items():
        if nama not in pil and nama != 'Pemda' and not nama.startswith('PT '):
            raise SystemExit(f'pemilik armada "{nama}" belum punya pil/ikon di templat (penanganan/bnpb.py PIL_PEMILIK)')
        bg, ik, tx = pil.get(nama) or (nama.startswith('PT ') and pil['PT Sinarmas']) or [pil['Kemenhut'][0], re.sub(r'r:embed="[^"]+"', 'r:embed="rIdPemda"', pil['Kemenhut'][1]), pil['Kemenhut'][2]]
        isi = iter((f'{nama}  ', str(n)))
        tx = re.sub(r'<a:t>[^<]*</a:t>', lambda m: f'<a:t>{next(isi, "")}</a:t>', tx)
        tw = PAD + 50292 * len(f'{nama}  {n}'); bw = tw + 182880   # lebar pil templat: 'BNPB  40' 516636 / 699516
        for b, bx, by, cx in ((bg, x, Y, bw), (ik, x + 73152, YI, None), (tx, x + 164592, Y, tw)):
            b = re.sub(r'<a:off x="\d+" y="\d+"/>(\s*)<a:ext cx="(\d+)"', lambda m: f'<a:off x="{bx}" y="{by}"/>{m.group(1)}<a:ext cx="{cx or m.group(2)}"', b, count=1)
            nid += 1; tambah += re.sub(r'<p:cNvPr id="\d+"', f'<p:cNvPr id="{nid}"', b, count=1)
        x += bw + 64008
    assert x - 64008 <= 11551920, f'pil PEMILIK melewati panel (x akhir {x - 64008})'
    return s.replace('</p:spTree>', tambah + '</p:spTree>')


def tanpa_instansi(s):
    """Buang rincian personel per instansi (TNI, BPBD, ... M. Agni) dari panel PENANGANAN: WA satgas tidak memuatnya; angka templat 21 Okt
    jumlahnya 65.529, bukan total personel WA (pemilik 27 Okt 2026). Tiga angka utama (personel, heli, pesawat) disusun tiga kolom
    sama lebar berpemisah garis tipis, angka 20 pt dan label 8 pt (pemilik 6 Nov 2026: "size and spacingnya kurang proporsional";
    sebelumnya angka 14 pt dan label 6,5 pt disebar rata dengan celah lebar)."""
    X0, KANAN = 1152144, 7665415 - 228600                # kiri kolom pertama, tepi kanan isi panel (panel 548640 + 7116775)
    CW, PAD = (KANAN - X0) // 3, 137160                  # lebar kolom, jarak isi dari garis pemisah
    XS = (1152144, 2020824, 2889504)                     # x ikon/label tiga angka di templat (angka = x + 182880)
    YA, HA, YL, HL, IK = 1572768, 320040, 1892808, 137160, 228600   # angka, label, ikon (EMU)
    def ubah(m):
        b = m.group(0); o0 = re.search(r'<a:off x="(\d+)" y="(\d+)"/>', b)
        if not o0: return b
        x, y = map(int, o0.groups())
        if 3749040 <= x < 7600000 and 1390000 <= y <= 1900000: return ''   # instansi: garis pemisah, ikon, nama, angka
        o = re.search(r'<a:off x="(\d+)" y="(\d+)"/>(\s*)<a:ext cx="(\d+)" cy="(\d+)"/>', b)
        if not o: return b
        for k, xk in enumerate(XS):
            xc = X0 + k * CW + (PAD if k else 0)
            if x == xk + 182880 and y == YA:   # angka
                box = (xc + IK + 73152, YA, CW - PAD - IK - 73152, HA)
                b = re.sub(r'sz="1400"', 'sz="2000"', b)
            elif x == xk and y == 1655064:     # ikon, tengah tegak sejajar angka
                box = (xc, YA + (HA - IK) // 2, IK, IK)
            elif x == xk and y == 1847088:     # label
                box = (xc, YL, CW - PAD, HL)
                b = re.sub(r'sz="650"', 'sz="800"', b)
            else: continue
            return b.replace(o.group(0), '<a:off x="%d" y="%d"/>%s<a:ext cx="%d" cy="%d"/>' % (box[0], box[1], o.group(3), box[2], box[3]), 1)
        return b
    hasil = re.sub(r'<p:(sp|pic)>.*?</p:\1>', ubah, s, flags=re.S)
    assert 'M. Agni' not in hasil and '13.396' not in hasil, 'rincian instansi masih tersisa'
    nid = max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', hasil)))
    garis = ''.join(
        f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{nid + i}" name="Pemisah penanganan {i}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{X0 + i * CW}" y="{YA}"/><a:ext cx="0" cy="{YL + HL - YA}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
        f'<a:ln w="9525"><a:solidFill><a:srgbClr val="D5D9DE"/></a:solidFill></a:ln></p:spPr></p:cxnSp>' for i in (1, 2))
    return hasil.replace('</p:spTree>', garis + '</p:spTree>', 1)


def armada_ada(op):
    """Ada unit armada udara di laporan (patroli atau WB)."""
    return any(sum(v) for v in (op.get('armada') or {}).values())


def omc_ada(op):
    """Ada provinsi ber-OMC (sortie atau sasaran), ukuran yang sama dengan ganti_operasi."""
    return any(o['sortie'] or o['sasaran'] for o in (op.get('omc') or {}).values())


def tanpa_panel_armada(x):
    """Pemilik 20 Nov 2026 ("Buang panelnya"): hari tanpa armada udara di laporan Satgas, panel ARMADA UDARA dibuang dan panel MODIFIKASI CUACA
    direntang selebar slide. Bilah dan garis lebar tetap berjarak sama dari tepi panel. Di dalam tabel (dari baris kepala PROVINSI sampai garis
    kepala bagian berikutnya) isi bergeser per kolom, sehingga pil, latarnya, dan keterangan di bawahnya tetap sejajar; label kepala tabel melebar
    mengikuti kolomnya. Di baris kepala bagian (ikon, judul, pil tanggal) isi tetap, lencana di tepi kanan ikut ke tepi kanan baru.
    Subjudul: "N armada udara dan OMC di" menjadi "OMC di". Dipanggil sesudah tanpa_kartu_personel."""
    kiri = re.search(r'<a:off x="548640" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    kanan = re.search(r'<a:off x="6164428" y="(\d+)"/>\s*<a:ext cx="5478628" cy="(\d+)"/>', x)
    assert kiri and kanan, 'dua panel slide Operasi tidak ditemukan'
    atas, bawah = int(kiri.group(1)), int(kiri.group(1)) + int(kiri.group(2))
    L0, W0 = 548640, 5478628; R0 = L0 + W0; geser = (11643068 - 548640) - W0
    blok = []
    for m in re.finditer(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', x, re.S):
        o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', m.group(0))
        if o: blok.append((tuple(map(int, o.groups())), m.group(0)))
    lebar = lambda g: atas <= g[1] < bawah and g[0] < 6100000 and g[0] + g[2] <= R0 and g[2] >= 0.6 * W0 and not (g[0] == L0 and g[2] == W0)
    garis = sorted(g[1] for g, b in blok if lebar(g) and g[3] == 0 and atas <= g[1] < bawah)
    kepala = sorted({g[1] for g, b in blok if g[0] < 6100000 and 'txBox="1"' in b and '<a:t>PROVINSI</a:t>' in b})
    assert kepala, 'kepala tabel PROVINSI panel MODIFIKASI CUACA tidak ditemukan'
    tabel = []   # (y kepala, y akhir, [tepi kiri kolom])
    for i, yh in enumerate(kepala):
        akhir = max([L for L in garis if L < kepala[i + 1]] or [bawah]) if i + 1 < len(kepala) else bawah
        kol = sorted(g[0] for g, b in blok if g[1] == yh and g[0] < 6100000 and 'txBox="1"' in b)
        tabel.append((yh, akhir, kol))
    B0 = min(kol[0] for _, _, kol in tabel); WB = max(g[0] + g[2] for g, b in blok if lebar(g)) - B0; kb = (WB + geser) / WB
    def ubah(m):
        b = m.group(0); o = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', b)
        if not o: return b
        x0, y, cx, cy = map(int, o.groups())
        if y == 905256:   # subjudul
            return re.sub(r'<a:r>(?:(?!</a:r>).)*?<a:t>\d+</a:t></a:r>((?:(?!<a:r>).)*?<a:r>(?:(?!</a:r>).)*?<a:t>) armada udara dan OMC di </a:t>',
                          lambda n: n.group(1) + 'OMC di </a:t>', b, count=1, flags=re.S)
        if not atas <= y < bawah: return b
        if x0 >= 6100000: return ''   # panel ARMADA UDARA dan semua isinya
        t = next((t for t in tabel if t[0] <= y < t[1]), None)
        if x0 == L0 and cx == W0: x1, cx1 = L0, W0 + geser   # bingkai panel
        elif cx >= 0.6 * W0: x1, cx1 = x0, cx + geser   # bilah kepala tabel, garis pemisah
        elif t is None: x1, cx1 = (x0 + geser if R0 - (x0 + cx) < 0.12 * W0 else x0), cx   # baris kepala bagian
        else:
            c = max([k for k in t[2] if k <= x0 + 50000] or [t[2][0]])
            x1 = x0 + round((c - B0) * (kb - 1))
            ctr = 'algn="ctr"' in b
            cx1 = round(cx * kb) if 'txBox="1"' in b and (y == t[0] or not ctr) else cx   # label kepala dan teks rata kiri melebar; pil tetap
        return b.replace(o.group(0), f'<a:off x="{x1}" y="{y}"/><a:ext cx="{cx1}" cy="{cy}"/>', 1)
    return re.sub(r'<p:(sp|pic|cxnSp)>.*?</p:\1>', ubah, x, flags=re.S)


def armada(s, ARMADA, batas=6300000):
    """Batang armada per provinsi. Baris tambahan disalin dari baris Riau; jarak baris dipadatkan supaya muat di atas `batas`
    (5990000 bila baris PEMILIK dipasang pemilik())."""
    Y0, P0 = 2898648, 384048; N = len(ARMADA); Y = [Y0 + i * P0 for i in range(N)]
    X0, U = 7792060, 2863440 / max(p + w for _, p, w in ARMADA)
    nid = [max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', s)))]
    riau = [m.group(0) for m in re.finditer(r'<p:sp>(?:(?!</p:sp>).)*?</p:sp>', s, re.S)
            if re.search(r'<a:off x="(\d+)" y="(4434840|4489704)"/>', m.group(0)) and int(re.search(r'<a:off x="(\d+)"', m.group(0)).group(1)) >= 6329020]
    assert len(riau) == 6, len(riau)
    tambah = ''
    for i in range(8, N):
        dy = Y[i] - Y[4]
        for b in riau:
            nid[0] += 1
            b = re.sub(r'<a:off x="(\d+)" y="(\d+)"/>', lambda q: f'<a:off x="{q.group(1)}" y="{int(q.group(2)) + dy}"/>', b, count=1)
            tambah += re.sub(r'<p:cNvPr id="\d+"', f'<p:cNvPr id="{nid[0]}"', b, count=1)
    s = s.replace('</p:spTree>', tambah + '</p:spTree>')
    for y in [Y0 + i * P0 for i in range(N, 8)]:   # baris templat yang tak terpakai (armada < 8 provinsi) dibuang
        s = re.sub(rf'<p:sp>(?:(?!</p:sp>).)*?<a:off x="(?:\d+)" y="(?:{y}|{y + 54864})"/>(?:(?!</p:sp>).)*?</p:sp>',
                   lambda m: '' if int(re.search(r'<a:off x="(\d+)"', m.group(0)).group(1)) >= 6329020 else m.group(0), s, flags=re.S)
    for y, (nama, p, w) in zip(Y, ARMADA):
        yb = y + 54864
        s = ubah_sp(s, 6329020, y, nama)
        navy = [x for x in sp_di(s, X0, yb) if 'val="051C2C"' in s[x[0]:x[1]]]
        if p and not navy:   # baris templat tanpa patroli: salin batang oranye sebagai navy
            xo0 = int(re.search(rf'<a:off x="(\d+)" y="{yb}"/>(?:(?!</p:sp>).)*?val="D9600B"', s, re.S).group(1))
            if xo0 == X0: s = ubah_sp(s, X0, yb, x_baru=X0 + 1); xo0 = X0 + 1   # oranye minggir dulu supaya navy bisa di X0
            blk = ''.join(s[a_:b_] for a_, b_ in sp_di(s, xo0, yb)).replace(f'<a:off x="{xo0}" y="{yb}"/>', f'<a:off x="{X0}" y="{yb}"/>').replace('val="D9600B"', 'val="051C2C"')
            blk = re.sub(r'<p:cNvPr id="\d+"', lambda m: (nid.__setitem__(0, nid[0] + 1), f'<p:cNvPr id="{nid[0]}"')[1], blk)
            s = s.replace('</p:spTree>', blk + '</p:spTree>'); navy = [x for x in sp_di(s, X0, yb) if 'val="051C2C"' in s[x[0]:x[1]]]
        if p:
            wn = round(p * U); s = ubah_sp(s, X0, yb, str(p), cx=wn)
            xo = int(re.search(rf'<a:off x="(\d+)" y="{yb}"/>(?:(?!</p:sp>).)*?val="D9600B"', s, re.S).group(1))
        else:
            for a_, b_ in reversed(navy): s = s[:a_] + s[b_:]
            wn = 0; xo = int(re.search(rf'<a:off x="(\d+)" y="{yb}"/>(?:(?!</p:sp>).)*?val="D9600B"', s, re.S).group(1))
        if w: s = ubah_sp(s, xo, yb, str(w), x_baru=X0 + wn, cx=round(w * U))
        else:
            for a_, b_ in reversed(sp_di(s, xo, yb)): s = s[:a_] + s[b_:]
        xt = int(re.search(rf'<a:off x="(\d+)" y="{y}"/>(?:(?!</p:sp>).)*?<a:t> unit</a:t>', s, re.S).group(1))
        s = ubah_sp(s, xt, y, str(p + w), x_baru=X0 + wn + round(w * U) + 91443)
    # padatkan: baris i pindah ke Y0 + i*P, tinggi kotak diskala P/P0
    P = min(P0, (batas - Y0) // N); k = P / P0
    def geser(m):
        x, y, cx, cy = map(int, m.groups())
        if x < 6329020 or y in (6510528, 6044184, 6108192, 6140196) or not (Y0 <= y < Y0 + N * P0): return m.group(0)   # nomor halaman, baris PEMILIK tetap
        i, off = divmod(y - Y0, P0)
        return f'<a:off x="{x}" y="{Y0 + i * P + round(off * k)}"/><a:ext cx="{cx}" cy="{round(cy * k)}"/>'
    return re.sub(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', geser, s)


# Kepala kolom panel MODIFIKASI CUACA (SASARAN OMC, bahan semai, HASIL): kapital polos rata tengah tanpa jarak huruf (pemilik 26 Okt
# "Catat agar semua header rata tengah"; 28 Okt charSpacing 0; 3 Nov "header tabel2 untuk section modifikasi cuaca ikuti panduan").
# 3 Nov (contoh pemilik: tabel LANGKAH | RINCIAN | PENANGGUNG JAWAB, "ada bar hitamnya"): kepala = pita navy 14 pt bersudut 3 pt
# selebar panel, tulisan putih tebal rata tengah per kolom (sama dengan 'Pita kepala tabel' deck.py), plus kepala PROVINSI di kolom
# pertama. Kolom: provinsi [676.656, 2.027.869), sasaran/bahan [2.027.869, 3.561.885), hasil [3.561.885, 5.899.252).
KOLOM_OMC = {2027869: (2027869, 3561885 - 2027869), 3561885: (3561885, 5899252 - 3561885)}   # x kotak kepala templat: (x, lebar) baru
PITA_OMC = {2962656: 2944368, 5193792: 5175504}   # y kepala templat: y pita (di antara judul baris OMC/SEMAI dan baris pertama)
X_PANEL, W_PANEL, H_PITA = 676656, 5899252 - 676656, 177800   # 14 pt


def kepala_omc(s):
    nid = [max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', s)))]
    def baru_id(b):
        nid[0] += 1
        return re.sub(r'<p:cNvPr id="\d+"', f'<p:cNvPr id="{nid[0]}"', b, count=1)
    def ubah(m):
        sp = m.group(0)
        o = re.search(r'<a:off x="(\d+)" y="(\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', sp)
        if not o or int(o.group(1)) not in KOLOM_OMC or int(o.group(2)) not in PITA_OMC:
            return sp
        yp = PITA_OMC[int(o.group(2))]
        def kotak(b, x, cx):
            b = b.replace(o.group(0), f'<a:off x="{x}" y="{yp}"/><a:ext cx="{cx}" cy="{H_PITA}"/>', 1)
            b = re.sub(r'(<a:rPr [^>]*?)spc="-?\d+"', r'\1spc="0"', b).replace('<a:srgbClr val="6B7280"/>', '<a:srgbClr val="FFFFFF"/>')
            b = re.sub(r'anchor="\w+"', 'anchor="ctr"', b)
            return re.sub(r'<a:pPr(?! algn)', '<a:pPr algn="ctr"', b)
        n[0] += 1
        x, cx = KOLOM_OMC[int(o.group(1))]
        if int(o.group(1)) != 2027869:
            return kotak(sp, x, cx)
        pita = baru_id(f'<p:sp><p:nvSpPr><p:cNvPr id="0" name="Pita kepala tabel"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
                       f'<a:xfrm><a:off x="{X_PANEL}" y="{yp}"/><a:ext cx="{W_PANEL}" cy="{H_PITA}"/></a:xfrm>'
                       f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 21429"/></a:avLst></a:prstGeom>'
                       f'<a:solidFill><a:srgbClr val="051C2C"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
                       f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US" dirty="0"/></a:p></p:txBody></p:sp>')
        prov = baru_id(re.sub(r'<a:t>[^<]*</a:t>', '<a:t>PROVINSI</a:t>', kotak(sp, X_PANEL, 2027869 - X_PANEL), count=1))
        return pita + prov + kotak(sp, x, cx)
    n = [0]
    s2 = re.sub(r'<p:sp>(?:(?!</p:sp>).)*?</p:sp>', ubah, s, flags=re.S)
    assert n[0] == 4, f'kepala panel OMC: {n[0]} dari 4 ditemukan'
    return rapikan_omc(s2)


def rapikan_omc(s):
    """3 Nov (pemilik: "spacingnya masih berantakan yang di tabel omc, ga proporsional"): bagian OMC DAN HUJAN dan SEMAI OMC disusun
    ulang dengan satu irama: garis bagian, celah G, baris judul, celah G, pita kepala, baris berjarak sama P di kedua bagian (baris
    OMC sebelumnya 591.312, SEMAI 443.484), garis pemisah tipis antarbaris seperti tabel contoh pemilik."""
    # 4 Nov: G 5 pt -> 3,6 pt dan sisa dasar panel 7,2 pt -> 3,6 pt, supaya 6 baris (OMC 3 + SEMAI 3) tetap lega antara pil hasil
    # dan garis pemisah
    G, HT, HB, HN, BAWAH = 45720, 201168, H_PITA, 443484, 2212848 + 4142232 - 45720
    blok = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r'<p:(sp|pic)>.*?</p:\1>', s, re.S)]   # pic: ikon judul bagian
    pos = lambda b: tuple(map(int, re.search(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"', b).groups()))
    def di_panel(b):
        o = re.search(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"', b)
        # isi panel kiri mulai x 676.656 (kaki slide di x 548.640); y tanpa batas bawah: salinan baris semai bisa di bawah slide dulu
        return o and 600000 <= int(o.group(1)) < 6100000 and int(o.group(2)) > 2600000
    garis = sorted(pos(b)[1] for *_, b in blok if di_panel(b) and pos(b)[0] == 676656 and pos(b)[2] == 5222596 and pos(b)[3] == 0)
    assert len(garis) == 2, f'garis bagian panel OMC: {garis}'
    nama = sorted(pos(b)[1] for *_, b in blok if di_panel(b) and pos(b)[0] == 795528 and pos(b)[3] == HN)
    bag = [[y for y in nama if y < garis[1]], [y for y in nama if y > garis[1]]]
    assert bag[0] and bag[1], f'baris OMC/SEMAI: {bag}'
    P = min(548640, (BAWAH - garis[0] - 2 * (G + HT + G + HB)) // len(nama))
    geser, sekat, y = {}, [], garis[0]   # geser: (y_lama_awal, y_lama_akhir) -> dy
    for i, rows in enumerate(bag):
        if i: geser[(garis[1], garis[1] + 1)] = y - garis[1]
        judul_lama = garis[i] + 45720   # lingkaran ikon judul bagian (templat: garis + 45.720)
        geser[(judul_lama, judul_lama + 100000)] = y + G - judul_lama
        pita_lama = PITA_OMC[(2962656, 5193792)[i]]
        y_pita = y + G + HT + G
        geser[(pita_lama, pita_lama + 1)] = y_pita - pita_lama
        y = y_pita + HB
        for k, yn in enumerate(rows):
            if k: sekat.append(y)
            geser[(yn, yn + 400000)] = y + (P - HN) // 2 - yn   # nama, sasaran, pil, titik, keterangan, pil sortie satu baris
            y += P
    def ubah(b):
        if not di_panel(b): return b
        x, y0, cx, cy = pos(b)
        d = next((dy for (a, z), dy in geser.items() if a <= y0 < z), None)
        if d is None: return b
        if x == 676656 and cx == cy == 73152 and 'prst="ellipse"' in b:
            # titik baris 5,76 pt dibesarkan ke 6,12 pt (pusat tetap): deck.py salin_slide membuang bentuk kosong selebar <= 6 pt
            # dalam 36 pt di atas garis kaki sebagai "bilah penanda catatan lama" (titik baris SEMAI ketiga hilang, 4 Nov)
            return re.sub(r'<a:off x="676656" y="\d+"/>(\s*)<a:ext cx="73152" cy="73152"/>',
                          lambda m: f'<a:off x="{676656 - 2286}" y="{y0 + d - 2286}"/>{m.group(1)}<a:ext cx="77724" cy="77724"/>', b, count=1)
        return b.replace(f'<a:off x="{x}" y="{y0}"/>', f'<a:off x="{x}" y="{y0 + d}"/>', 1)
    hasil, akhir = [], 0
    for a, z, b in blok:
        hasil += [s[akhir:a], ubah(b)]; akhir = z
    s = ''.join(hasil) + s[akhir:]
    # garis pemisah antarbaris: salinan garis bagian, 0,5 pt warna garis (BFC5CC)
    contoh = next(b for *_, b in blok if di_panel(b) and pos(b)[1] == garis[1] and pos(b)[3] == 0)
    contoh = re.sub(r'<a:ln\b[^>]*?(/>|>.*?</a:ln>)', '<a:ln w="6350"><a:solidFill><a:srgbClr val="BFC5CC"/></a:solidFill></a:ln>', contoh, count=1, flags=re.S)
    nid = max(map(int, re.findall(r'<p:cNvPr id="(\d+)"', s)))
    tambah = ''
    for k, ys in enumerate(sekat, 1):
        b = contoh.replace(f'y="{garis[1]}"', f'y="{ys}"', 1)
        tambah += re.sub(r'<p:cNvPr id="\d+"', f'<p:cNvPr id="{nid + k}"', b, count=1)
    assert y <= BAWAH, f'panel OMC meluap: {y} > {BAWAH}'
    return s.replace('</p:spTree>', tambah + '</p:spTree>')
