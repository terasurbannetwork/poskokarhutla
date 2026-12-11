#!/usr/bin/env python3
"""Peta permintaan tim: langkah Observe untuk Kaizen (11 Des 2026).

Sumber:
  1. Log prompt pemilik  .claude/ilmu-agent/prompt/*.jsonl  (sejak 29 Okt 2026)
  2. Folder keluaran     data/laporan-bnpb/**  (rantai "Revisi N")
  3. Drive tim IT        I:/My Drive/TIm IT BNPB  (opsional, bila tersambung)
  4. Riwayat commit      git log pada jendela yang sama

Keluaran: hasil.json, hanya angka agregat. Teks prompt tidak pernah ditulis keluar
(repo publik). Golongan permintaan memakai kata kunci, jadi angkanya perkiraan:
cek manual 45 sesi acak memberi sekitar 75 persen golongan tepat.

Jalankan dari akar repo:  python -I data/laporan-bnpb/kajian/kaizen-peta-permintaan-2026-12-11/olah.py
"""
import collections
import datetime as dt
import glob
import json
import os
import re
import statistics
import subprocess
import sys

AKAR = os.getcwd()
DI_SINI = os.path.dirname(os.path.abspath(__file__))
DRIVE = 'I:/My Drive/TIm IT BNPB'
WIB = dt.timezone(dt.timedelta(hours=7))

# ---------------------------------------------------------------- log prompt
DERAU = re.compile(r'^\s*(<(bash-input|bash-stdout|scheduled-task|cross-session-message|'
                   r'task-notification|artifact-view-context|local-command|command-name)|\[Cross-session)')


def rx(*kata):
    return re.compile(r'(?<![a-z])(' + '|'.join(kata) + r')(?:nya)?(?![a-z])')


JENIS = {
    'laporan_rutin': rx('laphar', 'laporan harian', 'lap harian', 'laporan kejadian',
                        r'laporan (kejadian )?bencana( harian)?', 'laporan penanganan', 'penanganan karhutla',
                        'laporan karhutla', 'mingguan', 'bulanan', 'cut ?-?off', 'dirdalops', 'laporan pusdalops',
                        'kejadian baru', 'informasi bencana'),
    'insidental': rx('laporan khusus', 'gempa khusus', 'insidental', 'mimika', 'konflik', 'penerbangan', 'pesawat',
                     'kecelakaan', 'laporan gempa'),
    'paparan': rx('paparan', 'ppt', 'pptx', 'deck', 'slide', 'slides', 'presentasi', 'naskah', 'rakor', 'raker',
                  'sampul', 'cover', 'sambutan', 'pidato', 'disertasi', 'sespimti', 'bahan rapat', 'bahan rakor'),
    'kajian': rx('kajian', 'imrad', 'whitepaper', 'white paper', 'grand design', 'telaah', 'policy brief', 'blueprint',
                 'rekomendasi', 'kertas kerja', 'abstrak', 'ahp', 'indeks'),
    'surat_koordinasi': rx('surat', 'mou', 'undangan', 'nota dinas', 'pks', 'disposisi', r'perjanjian kerja ?sama',
                           'kop', 'formulir', 'susun wa', 'pesan wa', r'wa (untuk|ke|buat)', 'narahubung'),
    'sistem': rx('halaman', 'layar', 'fitur', 'tiket', 'worker', 'deploy', 'localhost', 'tombol', 'dashboard', 'dasbor',
                 'login', r'pop ?up', 'popup', 'navbar', 'menu', 'sidebar', 'website', 'situs', 'centurisk97', '/lapor',
                 '/bnpb', '/prediksi', '/siklus', '/operasi', 'dalops', 'marker', 'migrasi', 'd1', 'r2', 'endpoint',
                 'pwa', 'mobile', 'frontend', 'backend', 'database', 'api', 'toggle', 'theme'),
    'data': rx('olah', 'tarik data', 'excel', 'xlsx', 'csv', 'spreadsheet', 'dataset', 'dibi', 'scrape', 'scraping',
               'unduh data', 'statistik'),
    'bot_otomasi': rx('bot', 'whatsapp', 'otomatis', 'terjadwal', 'cron', 'baileys', 'mac mini', 'launchd'),
    'mesin_kerja': rx('claude', 'skill', 'hook', 'memory', 'memori', 'subagent', 'mcp', 'wrangler', 'github', 'branch',
                      'token', 'install', 'instal', 'disk', 'drive c', 'plugin', 'opus', 'sonnet', 'haiku',
                      'cloudflare', 'obsidian', 'laptop', 'komputer', 'generate ppt'),
}
# "api" di sini hanya cocok bila bukan "titik api", "api padam", dst.
API_BUKAN_SISTEM = re.compile(r'(titik|kebakaran|sumber|lidah|padam|asap|panas|pemadaman|bara) api|api (padam|muncul|menyala|aktif)')

KOREKSI = {
    'tampilan': rx('jelek', 'rata', 'tengah', 'warna', 'ikon', 'icon', 'font', 'ukuran', 'lebar', 'lebarin', 'kecilin',
                   'gedein', 'geser', 'posisi', 'spasi', 'numpuk', 'tumpuk', 'kepotong', 'terpotong', 'layout', 'rapih',
                   'rapihin', 'rapikan', 'header', 'judul', 'logo', 'tampilan', 'desain', 'bagusin'),
    'isi_angka': rx('salah', 'keliru', 'darimana', 'dari mana', 'asumsi', 'selisih', 'tidak sesuai', 'ga sesuai',
                    'gak sesuai', 'nggak sesuai', 'ngarang', 'kurang tepat', 'bukan itu', 'bukan ini', 'beda'),
    'kurangi': rx('hapus', 'hilangkan', 'buang', 'gausah', 'ga usah', 'gak usah', 'nggak usah', 'tidak usah', 'ga perlu',
                  'gak perlu', 'kurangi', 'jangan ada'),
    'diulang': rx('tadi kan', 'udah gw bilang', 'udah gue bilang', 'sudah saya bilang', 'udah dibilang', 'kan udah',
                  r'masih (aja|sama|jelek|salah|ada|belum|gitu|kepotong)', 'lagi-lagi', 'berulang', 'kok masih'),
}
UMUM = rx('kok', 'harusnya', 'seharusnya', 'perbaiki', 'benerin', 'betulin', 'revisi')
SAMAR = re.compile(r'(bagusin|jelek|rapihin|rapiin|benerin|perbaiki)')

UNIT = {
    'Kepala BNPB': rx('kepala bnpb', 'kaban', 'pak kepala', 'atasan'),
    'Penanganan Darurat (KPOD, Pusdalops)': rx('pusdalops', 'dalops', 'dirdalops', 'koordalops', 'penanganan darurat',
                                                'kpod', 'trc', 'piket'),
    'Logistik dan Peralatan': rx('logistik', 'logpal', 'gudang', 'inalogpal', 'peralatan'),
    'Rehabilitasi dan Rekonstruksi': rx('rehabilitasi', 'rekonstruksi', 'rehab', 'jitupasna', 'r3p', 'huntara', 'huntap',
                                        'rumah rusak'),
    'Pencegahan (Peringatan Dini, Kesiapsiagaan, Mitigasi)': rx('pencegahan', 'peringatan dini', 'kesiapsiagaan',
                                                                 'mitigasi', 'ews', 'destana'),
    'Sistem dan Strategi (risiko, InaRISK)': rx('sistem dan strategi', 'inarisk', 'irbi', 'ikd', 'krb', 'kajian risiko',
                                                'indeks risiko'),
    'Pusdatinkom': rx('pusdatin', 'pusdatinkom', 'humas', 'dibi'),
    'Sestama (biro)': rx('sestama', 'sekretaris utama', 'biro', 'keuangan', 'anggaran', 'pengadaan', 'kepegawaian'),
    'Inspektorat Utama': rx('inspektorat', 'irtama', 'audit bpk'),
    'Pusdiklat': rx('pusdiklat', 'diklat', 'pelatihan'),
}
LUAR = {
    'BPBD': rx('bpbd', 'pemda'),
    'BMKG': rx('bmkg'),
    'PVMBG / Badan Geologi': rx('pvmbg', 'badan geologi', 'magma'),
    'Kemenhut / KLHK': rx('kemenhut', 'klhk', 'kehutanan'),
    'TNI / Polri': rx('tni', 'polri', 'kogab', 'kodam', 'polda'),
    'Presiden / Istana': rx('presiden', 'istana', 'wantimpres', 'kantor staf presiden', 'ksp'),
    'Kampus': rx('kampus', 'perguruan tinggi', 'universitas', 'itb', 'ugm', 'unand'),
    'DPR': rx('dpr', 'komisi viii'),
}


def muat_prompt():
    baris = []
    for f in sorted(glob.glob(os.path.join(AKAR, '.claude/ilmu-agent/prompt/*.jsonl'))):
        with open(f, encoding='utf-8') as fh:
            for l in fh:
                try:
                    baris.append(json.loads(l))
                except ValueError:
                    pass
    bersih = [d for d in baris if not DERAU.match(d.get('prompt', ''))]
    for d in bersih:
        d['_t'] = dt.datetime.fromisoformat(d['t']).astimezone(WIB)
        d['_p'] = d['prompt'].lower()
    return baris, bersih


def skor(d, bobot):
    p = d['_p']
    s = collections.Counter()
    for k, r in JENIS.items():
        n = len(r.findall(p))
        if k == 'sistem' and 'api' in p:
            n -= len(API_BUKAN_SISTEM.findall(p))
        if n > 0:
            s[k] += n * bobot
    for b in d.get('berkas') or []:
        b = b.lower()
        if re.search(r'\.pptx?$', b):
            s['paparan'] += 2 * bobot
        if re.search(r'\.(xlsx|csv)$', b):
            s['data'] += bobot
        if b.startswith(('public/', 'src/', 'migrations/')):
            s['sistem'] += bobot
    if d.get('label'):
        s['sistem'] += 0.5 * bobot
    return s


def golong_sesi(bersih):
    ses = collections.defaultdict(list)
    for d in bersih:
        ses[d['sesi']].append(d)
    jenis = {}
    for sid, ds in ses.items():
        ds.sort(key=lambda d: d['t'])
        tot = collections.Counter()
        for i, d in enumerate(ds):
            tot.update(skor(d, 3 if i < 2 else 1))
        jenis[sid] = tot.most_common(1)[0][0] if tot else 'tanya_cepat'
    return ses, jenis


def koreksi(d):
    p = d['_p']
    jenis = [k for k, r in KOREKSI.items() if r.search(p)]
    if not jenis and UMUM.search(p):
        jenis = ['umum']
    pendek = re.sub(r'[^a-z ]', '', p).strip()
    samar = len(pendek) <= 40 and bool(SAMAR.search(pendek))
    return jenis, samar


def menit_aktif(ds):
    """Menit percakapan: jeda antarprompt dipotong 20 menit, ditambah 5 menit penutup."""
    m = 5.0
    for a, b in zip(ds, ds[1:]):
        m += min((b['_t'] - a['_t']).total_seconds() / 60, 20)
    return m


def jam_kantor(t):
    if t.weekday() >= 5:
        return False
    mulai = t.replace(hour=7, minute=30, second=0, microsecond=0)
    akhir = t.replace(hour=16 if t.weekday() < 4 else 16, minute=30 if t.weekday() == 4 else 0, second=0, microsecond=0)
    return mulai <= t <= akhir


# Kerja inti tim = identify problem lalu make a solution (pemilik, 11 Des 2026); paparan dan laporan = side quest.
KELOMPOK = [
    ('Cari dan rumuskan masalah', ['kajian', 'data']),
    ('Bangun solusi', ['sistem', 'bot_otomasi']),
    ('Side quest: paparan, laporan, surat', ['paparan', 'laporan_rutin', 'insidental', 'surat_koordinasi']),
    ('Lain-lain: tanya cepat, urus alat', ['tanya_cepat', 'mesin_kerja']),
]


def olah_prompt():
    semua, bersih = muat_prompt()
    ses, jenis = golong_sesi(bersih)
    per = collections.defaultdict(lambda: collections.Counter())
    menit = collections.defaultdict(float)
    prompt_per_sesi = collections.defaultdict(list)
    kor_sub = collections.Counter()
    for sid, ds in ses.items():
        j = jenis[sid]
        per[j]['sesi'] += 1
        per[j]['prompt'] += len(ds)
        prompt_per_sesi[j].append(len(ds))
        menit[j] += menit_aktif(ds)
        for d in ds:
            k, samar = koreksi(d)
            if k:
                per[j]['koreksi'] += 1
                for x in k:
                    kor_sub[x] += 1
            if samar:
                per[j]['samar'] += 1
            if not jam_kantor(d['_t']):
                per[j]['luar_jam'] += 1
    tabel = []
    for j, c in per.items():
        tabel.append({
            'jenis': j, 'sesi': c['sesi'], 'prompt': c['prompt'],
            'jam_aktif': round(menit[j] / 60, 1),
            'median_prompt_per_sesi': statistics.median(prompt_per_sesi[j]),
            'persen_koreksi': round(100 * c['koreksi'] / c['prompt'], 1),
            'persen_samar': round(100 * c['samar'] / c['prompt'], 1),
            'persen_luar_jam': round(100 * c['luar_jam'] / c['prompt'], 1),
        })
    tabel.sort(key=lambda r: -r['jam_aktif'])

    # beban paralel dan pindah konteks per hari
    hari_sesi = collections.defaultdict(set)
    hari_jenis = collections.defaultdict(set)
    for d in bersih:
        h = d['_t'].date().isoformat()
        hari_sesi[h].add(d['sesi'])
        hari_jenis[h].add(jenis[d['sesi']])
    sesi_hari = sorted(len(v) for v in hari_sesi.values())
    jenis_hari = sorted(len(v) for v in hari_jenis.values())

    jam = collections.Counter(d['_t'].hour for d in bersih)
    luar = sum(1 for d in bersih if not jam_kantor(d['_t']))
    akhir_pekan = sum(1 for d in bersih if d['_t'].weekday() >= 5)

    def hitung_sebut(kamus):
        out = []
        for nama, r in kamus.items():
            ps = [d for d in bersih if r.search(d['_p'])]
            out.append({'nama': nama, 'prompt': len(ps), 'sesi': len({d['sesi'] for d in ps})})
        return sorted(out, key=lambda r: -r['sesi'])

    total_kor = sum(r['prompt'] * r['persen_koreksi'] / 100 for r in tabel)
    jam_jenis = {r['jenis']: r['jam_aktif'] for r in tabel}
    jam_total = sum(jam_jenis.values())
    kelompok = []
    for nama, anggota in KELOMPOK:
        j = sum(jam_jenis.get(x, 0) for x in anggota)
        kelompok.append({'kelompok': nama, 'jenis': anggota, 'jam_aktif': round(j, 1),
                         'persen': round(100 * j / jam_total, 1)})
    total_samar = sum(1 for d in bersih if koreksi(d)[1])
    awal = min(d['_t'] for d in bersih)
    akhir = max(d['_t'] for d in bersih)
    return {
        'periode': [awal.date().isoformat(), akhir.date().isoformat()],
        'hari': (akhir.date() - awal.date()).days + 1,
        'baris_log': len(semua), 'prompt_pemilik': len(bersih), 'derau_dibuang': len(semua) - len(bersih),
        'sesi': len(ses),
        'per_jenis': tabel,
        'per_kelompok': kelompok,
        'koreksi_total': round(total_kor), 'koreksi_persen': round(100 * total_kor / len(bersih), 1),
        'koreksi_subjenis': dict(kor_sub.most_common()),
        'samar_total': total_samar,
        'sesi_per_hari': {'median': statistics.median(sesi_hari), 'p90': sesi_hari[int(0.9 * (len(sesi_hari) - 1))],
                          'maks': sesi_hari[-1]},
        'jenis_per_hari': {'median': statistics.median(jenis_hari), 'maks': jenis_hari[-1]},
        'persen_luar_jam_kantor': round(100 * luar / len(bersih), 1),
        'persen_akhir_pekan': round(100 * akhir_pekan / len(bersih), 1),
        'prompt_per_jam': {str(h): jam.get(h, 0) for h in range(24)},
        'unit_internal': hitung_sebut(UNIT),
        'pihak_luar': hitung_sebut(LUAR),
    }


# ---------------------------------------------------------------- keluaran repo
KATEGORI = {
    'harian': 'Laporan harian kejadian bencana', 'penanganan-karhutla': 'Laporan penanganan karhutla',
    'penanganan-kekeringan': 'Laporan penanganan lain', 'penanganan-gempa': 'Laporan penanganan lain',
    'mingguan': 'Laporan mingguan', 'bulanan': 'Laporan bulanan', 'paparan': 'Paparan pimpinan',
    'insidental': 'Laporan insidental', 'kajian': 'Kajian dan dokumen', 'kampus': 'Kemitraan dan MoU',
}
REVISI = re.compile(r'^Revisi (\d+)$', re.I)


def olah_keluaran():
    akar = os.path.join(AKAR, 'data/laporan-bnpb')
    rantai = {}
    for dirpath, dirnames, _ in os.walk(akar):
        for d in dirnames:
            m = REVISI.match(d)
            if m:
                rantai[dirpath] = max(rantai.get(dirpath, 0), int(m.group(1)))
    per = collections.defaultdict(list)
    for p, n in rantai.items():
        rel = os.path.relpath(p, akar).replace('\\', '/')
        kat = KATEGORI.get(rel.split('/')[0])
        if kat:
            per[kat].append((rel, n))
    # jumlah keluaran per kategori (tanpa melihat revisi)
    jumlah = collections.Counter()
    for kat_dir, kat in KATEGORI.items():
        base = os.path.join(akar, kat_dir)
        if not os.path.isdir(base):
            continue
        if kat_dir in ('harian', 'penanganan-karhutla', 'penanganan-kekeringan', 'penanganan-gempa'):
            jumlah[kat] += len(glob.glob(os.path.join(base, '*', '20*')))
        elif kat_dir == 'mingguan':
            jumlah[kat] += len([x for x in glob.glob(os.path.join(base, '*', '*')) if os.path.isdir(x)])
        else:
            jumlah[kat] += len([x for x in os.listdir(base) if os.path.isdir(os.path.join(base, x))])
    tabel = []
    for kat in sorted(set(KATEGORI.values())):
        xs = sorted((n for _, n in per.get(kat, [])), reverse=True)
        tabel.append({'kategori': kat, 'keluaran': jumlah.get(kat, 0), 'rantai_revisi': len(xs),
                      'total_revisi': sum(xs), 'median_revisi': statistics.median(xs) if xs else 0,
                      'maks_revisi': xs[0] if xs else 0})
    tabel.sort(key=lambda r: -r['total_revisi'])
    teratas = sorted(((rel, n) for v in per.values() for rel, n in v), key=lambda x: -x[1])[:10]
    # tanggal tiap paparan dari nama foldernya (YYYY-MM-DD atau DDMMYY di ujung)
    paparan = []
    base = os.path.join(akar, 'paparan')
    for x in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        m = re.search(r'(20\d\d-\d\d-\d\d)$', x) or re.search(r'(\d\d)(\d\d)(\d\d)$', x)
        if m:
            t = m.group(1) if m.lastindex == 1 else f'20{m.group(3)}-{m.group(2)}-{m.group(1)}'
            paparan.append(t)
    return {'per_kategori': tabel, 'rantai_terpanjang': [{'folder': r, 'revisi': n} for r, n in teratas],
            'rantai': {k: sorted((n for _, n in v), reverse=True) for k, v in per.items()},
            'tanggal_paparan': paparan,
            'catatan': 'Folder Revisi N wajib sejak 9 Nov 2026; laporan harian juga naik revisi saat data sore masuk.'}


# ---------------------------------------------------------------- paket rancangan
# Bukti tim turun ke unit pengguna: berkas OBSERVASI*.md, atau kalimat yang mencatat wawancara
# atau observasi yang dilakukan tim. Kutipan literatur ("wawancara warga menunjukkan ...") tidak dihitung.
OBSERVASI = re.compile(r'hasil wawancara|wawancara dengan (staf|pegawai|petugas|pejabat|bpbd|unit|direktorat|kepala)|'
                       r'catatan observasi|observasi (lapangan|langsung) (ke|di) |kunjungan (lapangan )?ke (unit|direktorat|deputi|bpbd)', re.I)
TANPA_OBSERVASI = re.compile(r'tidak mewawancarai|tanpa wawancara', re.I)


def olah_paket():
    akar = os.path.join(AKAR, 'data/kajian-bnpb')
    paket = sorted({os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(akar, '*', 'KEPUTUSAN-*.md'))})
    obs, ukur, riset = 0, 0, 0
    for d in paket:
        teks = ''
        for f in glob.glob(os.path.join(akar, d, '**', '*.md'), recursive=True):
            with open(f, encoding='utf-8', errors='ignore') as fh:
                teks += fh.read() + '\n'
        if os.path.exists(os.path.join(akar, d, 'RISET.md')):
            riset += 1
        ada_berkas = bool(glob.glob(os.path.join(akar, d, 'OBSERVASI*.md')))
        if ada_berkas or OBSERVASI.search(TANPA_OBSERVASI.sub('', teks)):
            obs += 1
        if re.search(r'^#+ .*ukuran berhasil', teks, re.I | re.M):
            ukur += 1
    return {'paket': len(paket), 'dengan_riset_meja': riset, 'dengan_observasi_unit': obs, 'dengan_bagian_ukuran_berhasil': ukur,
            'catatan': 'Bagian Ukuran berhasil bercampur: sebagian ukuran hasil bagi pengguna (akun instansi aktif, '
                       'balasan resmi atas kebutuhan), sebagian ukuran teknis (layar tidak beku, uji golden).'}


# ---------------------------------------------------------------- Drive tim
def olah_drive():
    if not os.path.isdir(DRIVE):
        return {'tersambung': False}
    out = {'tersambung': True, 'folder': {}}
    for d in sorted(os.listdir(DRIVE)):
        p = os.path.join(DRIVE, d)
        if os.path.isdir(p):
            isi = [x for x in os.listdir(p) if os.path.isdir(os.path.join(p, x))]
            out['folder'][d] = len(isi)
    pp = os.path.join(DRIVE, '2. PPT Pertemuan')
    if os.path.isdir(pp):
        tgl = []
        for x in os.listdir(pp):
            m = re.search(r'\((\d{2})(?:-\d{2})? (\d{2}) (\d{2})\)|(\d{2}) (\d{2}) (\d{2})$', x)
            if m:
                g = [v for v in m.groups() if v]
                tgl.append(f'20{g[2]}-{g[1]}-{g[0]}')
        out['ppt_pertemuan_terakhir'] = max(tgl) if tgl else None
    return out


# ---------------------------------------------------------------- git
def olah_git(mulai):
    try:
        keluar = subprocess.run(['git', 'log', f'--since={mulai}', '--name-only', '--format=@@%s'],
                                capture_output=True, text=True, encoding='utf-8', cwd=AKAR, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    otomatis = 0
    area = collections.Counter()
    for blok in keluar.split('@@')[1:]:
        baris = blok.strip().splitlines()
        if not baris:
            continue
        if baris[0].startswith('data:'):
            otomatis += 1
            continue
        berkas = baris[1:]
        tanda = set()
        for b in berkas:
            if b.startswith('.claude/ilmu-agent/'):
                continue  # log prompt dan jejak agent ikut ter-commit tiap kerja, bukan kerja mesin
            if b.startswith(('public/', 'src/', 'migrations/')):
                tanda.add('sistem (layar, Worker, D1)')
            elif b.startswith('data/laporan-bnpb/'):
                tanda.add('keluaran laporan dan paparan')
            elif b.startswith('data/kajian-bnpb/'):
                tanda.add('paket rancangan dan kajian')
            elif b.startswith('scripts/'):
                tanda.add('pipeline data')
            elif b.startswith(('.claude/', 'tests/', '.github/', 'AGENTS.md')):
                tanda.add('mesin kerja dan gerbang')
        for t in tanda:
            area[t] += 1
    manusia = keluar.count('@@') - otomatis
    return {'commit_otomatis_data': otomatis, 'commit_lain': manusia, 'commit_per_area': dict(area.most_common())}


def main():
    p = olah_prompt()
    k = olah_keluaran()
    d = olah_drive()
    if d.get('ppt_pertemuan_terakhir'):
        d['paparan_repo_sesudahnya'] = sum(1 for t in k['tanggal_paparan'] if t > d['ppt_pertemuan_terakhir'])
    hasil = {
        'dibuat': dt.datetime.now(WIB).isoformat(timespec='minutes'),
        'prompt': p,
        'keluaran': k,
        'drive': d,
        'git': olah_git(p['periode'][0]),
        'mesin': {'gerbang_agen': len(glob.glob(os.path.join(AKAR, 'tests/agen/*.test.mjs'))),
                  'paket_keputusan': len(glob.glob(os.path.join(AKAR, 'data/kajian-bnpb/*/KEPUTUSAN-*.md')))},
        'paket': olah_paket(),
    }
    with open(os.path.join(DI_SINI, 'hasil.json'), 'w', encoding='utf-8') as f:
        json.dump(hasil, f, ensure_ascii=False, indent=1)
    # suntik angka ke halaman: baris di antara penanda DATA diganti
    hal = os.path.join(DI_SINI, 'index.html')
    if os.path.exists(hal):
        with open(hal, encoding='utf-8') as f:
            isi = f.read()
        baru = re.sub(r'(/\*DATA\*/).*?(/\*AKHIR\*/)',
                      lambda m: m.group(1) + 'const D=' + json.dumps(hasil, ensure_ascii=False) + ';' + m.group(2),
                      isi, flags=re.S)
        with open(hal, 'w', encoding='utf-8') as f:
            f.write(baru)
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps({x: hasil[x] for x in ('drive', 'git', 'mesin')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
