"""Spek bahan paparan Kepala BNPB, KabineTalks Bakom RI bersama BMKG "Siaga Bersama Menghadapi Puncak Musim Hujan", rekaman 21 Desember 2026.

TOR Bakom meminta materi visual pendukung (peta level peringatan, alur peringatan dini sampai evakuasi, infografis OMC, data kejadian)
dan pembaruan angka sebelum rekaman. Pemilik: fokus angka BNPB; prakiraan dan peringatan hanya mengutip BMKG.
Pola paparan standar (sampul, daftar isi, pembatas bab, ringkasan Executive Summary, diagram HTML per slide, pesan layar penuh,
KRIS sebelum penutup). Angka diagram dihitung gambar/bangun_kabinetalks.py -> data/nt/angka_kabinetalks.json.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
G = json.loads((AKAR / 'data/nt/angka_kabinetalks.json').read_text(encoding='utf-8'))
JUDUL = 'Siaga Bersama Menghadapi Puncak Musim Hujan'

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['kabinetalks'] = {
    'judul': JUDUL, 'subjudul': 'KabineTalks Bakom RI bersama BMKG', 'judul_pendek': 'KabineTalks BNPB dan BMKG',
    'nama_berkas': 'Paparan Kepala BNPB KabineTalks BNPB dan BMKG {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABCDEFGH',
    'kata_kunci': ['BNPB', 'BMKG', 'KabineTalks', 'musim hujan', 'peringatan dini', 'OMC', 'Nataru'],
    'cakupan_sampul': 'masyarakat dan pemerintah daerah di seluruh Indonesia'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

lama = json.loads((AKAR / 'kredit.json').read_text(encoding='utf-8'))
KR_SAMPUL = 'Foto: BNPB, banjir Aceh Tamiang 6 Desember 2025, domain publik, Wikimedia Commons'
KR_TUTUP = 'Foto: BNPB, Kepala BNPB bersama Kepala BMKG meninjau sabo dam di Tapanuli Tengah, 17 November 2026'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
KR_KEPALA = 'Foto: Komunikasi Kebencanaan BNPB, Danung Arifin, Lanud Halim Perdanakusuma, 18 Oktober 2026'
GB = 'Grafis: BNPB'
kredit = {'foto/banjir-aceh-tamiang.jpg': KR_SAMPUL, 'foto/kristomei-tapteng.jpg': KR_TUTUP, 'foto/kris-rakor-jatim.jpg': KR_KRIS,
          'foto/g-kris.png': 'Grafis: BNPB, prinsip kerja KRIS', 'foto/g-pesan.png': 'Foto latar: ' + KR_KEPALA[6:]}
for n in ('ringkas', 'tahun', 'musim', 'peringatan', 'alur', 'nataru', 'omc', 'pulih'):
    kredit[f'foto/g-{n}.png'] = GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')


def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


BNPB = 'Badan Nasional Penanggulangan Bencana'
BMKG = 'Badan Meteorologi, Klimatologi, dan Geofisika'
PUS = [pus('dibi', BNPB, 'BNPB', 2026, 'Data dan Informasi Bencana Indonesia, ditarik 19 Desember 2026', 'https://dibi.bnpb.go.id/'),
       pus('laphar', BNPB, 'BNPB', 2026, 'Laporan Kejadian Bencana Harian Direktorat Koordinasi Pengendalian Operasi Darurat, 19 Desember 2026', 'https://bnpb.go.id/'),
       pus('bmkg', BMKG, 'BMKG', 2026, 'Laporan Meteorologi dan Klimatologi kepada Kepala BNPB, 19 Desember 2026', 'https://www.bmkg.go.id/cuaca/potensi-hujan-sepekan'),
       pus('pvmbg', 'Pusat Vulkanologi dan Mitigasi Bencana Geologi', 'PVMBG', 2026, 'Status gunung api, 19 Desember 2026 pukul 06.00 WIB', 'https://magma.esdm.go.id/'),
       pus('omc', BNPB, 'BNPB', 2026, 'Laporan Tim Pendampingan Operasi Modifikasi Cuaca Provinsi Aceh, 18 Desember 2026', 'https://bnpb.go.id/'),
       pus('logistik', BNPB, 'BNPB', 2026, 'Daftar Daerah Penerima Bantuan 2026 dan Buffer Stock Gudang Jatiasih, 29 November 2026', 'https://bnpb.go.id/'),
       pus('raker', BNPB, 'BNPB', 2026, 'Paparan Kepala BNPB pada Rapat Kerja Komisi VIII DPR RI, 3 Desember 2026', 'https://bnpb.go.id/'),
       pus('lilin', BNPB, 'BNPB', 2026, 'Paparan Kepala BNPB pada Rakor Lintas Sektoral Operasi Lilin-2026, 14 Desember 2026', 'https://bnpb.go.id/'),
       pus('tor', 'Badan Komunikasi Pemerintah Republik Indonesia', 'Bakom RI', 2026, 'Term of Reference KabineTalks BMKG bersama BNPB, Desember 2026', 'https://www.komdigi.go.id/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal, keyakinan='resmi'):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan, 'tanggal_data': tanggal}
    return '{{angka:%s}}' % kunci


S_DIBI = 'DIBI BNPB, 18 Desember 2026'
S_LAP = 'laporan harian BNPB, 19 Desember 2026'
S_BMKG = 'BMKG, 19 Desember 2026'
S_OMC = 'Tim OMC BNPB, 18 Desember 2026'
S_LOG = 'logistik BNPB, 29 November 2026'
t_kej = A('dibi.kej26', G['kej26'], 'kejadian', 'dibi', S_DIBI, '2026-12-18')
t_musim = A('dibi.musim', G['kej_musim'], 'kejadian', 'dibi', S_DIBI, '2026-12-18')
t_siaga = A('bmkg.siaga', G['n_siaga'], 'provinsi', 'bmkg', S_BMKG, '2026-12-19')
t_status = A('lap.status', G['n_status'], 'provinsi', 'laphar', S_LAP, '2026-12-19')
t_r1 = A('lalu.r1', G['r1'], 'kejadian per hari', 'dibi', 'DIBI BNPB, 23 Desember sampai 3 Januari, Nataru 2024/2025 dan 2025/2026', '2026-01-03')
t_r2 = A('lalu.r2', G['r2'], 'kejadian per hari', 'dibi', 'DIBI BNPB, 23 Desember sampai 3 Januari, Nataru 2024/2025 dan 2025/2026', '2026-01-03')
t_jam = A('posko.jam', 24, 'jam', 'lilin', 'BNPB, Rakor Operasi Lilin-2026, 14 Desember 2026', '2026-12-14')
t_sorti = A('omc.sorti', G['omc_sorti'], 'sorti', 'omc', S_OMC, '2026-12-18')

KET_PB = 'BNPB adalah Badan Nasional Penanggulangan Bencana. BPBD adalah Badan Penanggulangan Bencana Daerah.'
KET_DIBI = 'DIBI adalah Data dan Informasi Bencana Indonesia.'


def bebas(pesan, judul, sumber, ket, g, jenis_slide='panel'):
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': 'temuan' if '{{angka:' in judul else 'deskriptif', 'cut_off': False,
            'pesan': pesan, 'judul': judul, 'sumber': sumber, 'keterangan': ket,
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a):
    x = bebas(*a)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


slide = [
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8, 'subjudul': tema['kajian']['kabinetalks']['subjudul'],
     'foto': 'foto/banjir-aceh-tamiang.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)', 'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
     'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'},
    {'jenis': 'daftar-isi'},
    bebas('Ringkasan: enam pokok paparan dan langkah warga',
          'BMKG memberi peringatan dini; BNPB bersama BPBD {{sorot:menggerakkan kesiapsiagaan sampai pemulihan}}',
          'DIBI BNPB, 18 Des 2026; laporan harian BNPB, 19 Des 2026; BMKG, 19 Des 2026; Tim OMC, 18 Des 2026',
          'Nomor slide di kanan setiap pokok menunjuk rinciannya. Nataru adalah Natal dan Tahun Baru. OMC adalah Operasi Modifikasi Cuaca. DSP adalah Dana Siap Pakai. ' + KET_PB,
          'g-ringkas', 'navigasi'),
    tv('Kejadian bencana 2026',
          f'Sejak Januari 2026 terjadi {t_kej} kejadian bencana, dan {{{{sorot:separuhnya dipicu hujan dan angin}}}}',
          S_DIBI,
          'Rumah rusak menjumlahkan tiga tingkat kerusakan rumah. Hanya kejadian yang memenuhi ambang bencana DIBI. ' + KET_DIBI,
          'g-tahun', 'grafik'),
    bebas('Kejadian sejak awal musim hujan',
          f'Sejak 1 November terjadi {t_musim} kejadian akibat hujan dan angin, dengan {{{{sorot:jumlah terbanyak di Jawa Barat}}}}',
          S_DIBI + '; ' + S_LAP,
          'Kejadian akibat hujan dan angin mencakup sembilan jenis bencana hidrometeorologi basah dalam DIBI. Angka kejadian satu hari terakhir masih dalam pendataan BPBD. ' + KET_DIBI,
          'g-musim', 'tabel'),
    tv('Peta peringatan BMKG dan status keadaan darurat',
       f'BMKG memperingatkan hujan lebat di {t_siaga} provinsi menjelang Natal, saat {t_status} provinsi {{{{sorot:berstatus keadaan darurat}}}}',
       S_BMKG + '; ' + S_LAP + '; PVMBG, 19 Desember 2026',
       'Warna provinsi mengikuti peringatan BMKG untuk 18–21 Desember; BNPB tidak menyampaikan prakiraan sendiri. Garis tebal menandai provinsi yang menetapkan status keadaan '
       'darurat tingkat provinsi. Titik menandai kab/kota dengan kejadian 18 Desember pukul 07.00 sampai 19 Desember pukul 07.00 WIB. PVMBG adalah Pusat Vulkanologi dan Mitigasi Bencana Geologi.',
       'g-peringatan', 'peta'),
    bebas('Alur peringatan dini sampai warga bertindak',
          'Pusdalops BNPB dan BPBD meneruskan peringatan BMKG {{sorot:sampai ke keluarga di desa}}',
          S_BMKG + '; BNPB, Desember 2026',
          'Langkah warga mengikuti imbauan BMKG 19 Desember 2026 dan panduan kesiapsiagaan keluarga BNPB. Pusdalops adalah Pusat Pengendalian Operasi. ' + KET_PB,
          'g-alur', 'panel'),
    tv('Kesiapan menghadapi Natal dan Tahun Baru',
          f'BNPB menyiagakan posko {t_jam} jam karena memperkirakan {t_r1} sampai {t_r2} kejadian per hari {{{{sorot:selama libur Nataru}}}}',
          'DIBI BNPB, Nataru 2024/2025 dan 2025/2026; ' + S_LOG + '; TOR Bakom RI, Desember 2026',
          'Beban harian dihitung dari kejadian akibat hujan dan angin pada 23 Desember sampai 3 Januari dua Nataru terakhir. Stok cadangan hanya memuat barang '
          'berkondisi baik per 29 November 2026. Tagana adalah Taruna Siaga Bencana. BUMN adalah Badan Usaha Milik Negara. ' + KET_PB,
          'g-nataru', 'panel'),
    bebas('Operasi Modifikasi Cuaca',
          f'BNPB menerbangkan {t_sorti} sorti OMC di Aceh dan Sumatera Utara {{{{sorot:untuk mengurangi intensitas hujan}}}}',
          S_OMC + '; Tim OMC Sumatera Utara, 2 Desember 2026',
          'Angka pengurangan intensitas hujan membandingkan hujan sebelum dan selama operasi; hujan alami juga berubah selama periode itu. '
          'Angka Lanud Soewondo kumulatif sampai 9 Desember. ARG dan AWS adalah penakar hujan otomatis. TNI AU adalah TNI Angkatan Udara.',
          'g-omc', 'tabel'),
    tv('Pemulihan dan tata kelola Dana Siap Pakai',
          'BNPB melanjutkan pemulihan Sumatera dan {{sorot:menyalurkan Dana Siap Pakai dengan pengawasan ketat}}',
          'BNPB, Raker Komisi VIII DPR RI, 3 Desember 2026; TOR Bakom RI, Desember 2026',
          'Substansi perkara dan nama orang merupakan kewenangan penegak hukum dan tidak dibahas. KPK adalah Komisi Pemberantasan Korupsi. Puspom TNI adalah Pusat Polisi Militer TNI. '
          'Bappenas adalah Kementerian Perencanaan Pembangunan Nasional.',
          'g-pulih', 'panel'),
    {'jenis': 'bebas', 'tanpa_kepala_slide': True, 'pembatas': True, 'cut_off': False, 'pesan': 'Pesan untuk masyarakat',
     'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pesan.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]},
    {'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False,
     'pesan': 'KRIS: kekuatan ada pada pilinan pusat dan daerah',
     'judul': 'Kesiapsiagaan musim hujan bertumpu pada {{sorot:pilinan pusat dan daerah}}, seperti empat untai yang dipilin menjadi satu tali',
     'sumber': 'Prinsip kerja KRIS BNPB; BNPB, Desember 2026',
     'keterangan': 'KRIS adalah Kolaborasi, Responsif, Integratif, dan Sinkronisasi, cara kerja BNPB dalam setiap penanganan bencana. ' + KET_PB,
     'foto_sisi': {'foto': 'foto/kris-rakor-jatim.jpg', 'sisi': 'kanan', 'lebar': 0.33,
                   'keterangan': 'Rapat koordinasi lintas lembaga, Jawa Timur, 23 Oktober 2026', 'kredit': KR_KRIS},
     'susun': 'vertikal', 'tinggi': [0.5, 0.5], 'rasio': 1.0,
     'utama': [{'judul': 'Empat untai KRIS', 'ikon': 'lembaga', 'kolom_teks': {'mode': 'kartu', 'huruf_maks': 13, 'kolom': [
         {'judul': 'Kolaborasi', 'ikon': 'lembaga', 'isi': 'Semua lembaga dan warga bekerja untuk satu tujuan.'},
         {'judul': 'Responsif', 'ikon': 'peringatan', 'isi': 'Peringatan BMKG segera diikuti tindakan di daerah.'},
         {'judul': 'Integratif', 'ikon': 'satu-data', 'isi': 'Data pusat dan daerah berada dalam satu komando.'},
         {'judul': 'Sinkronisasi', 'ikon': 'kalender', 'isi': 'OMC berjalan bersama kesiapsiagaan daerah.'}]}},
         {'judul': 'Rope analogy: untai yang dipilin lebih kuat daripada untai yang lepas', 'ikon': 'ringkasan',
          'foto': [{'berkas': 'foto/g-kris.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]},
    {'jenis': 'penutup', 'foto': 'foto/kristomei-tapteng.jpg', 'kredit': KR_TUTUP,
     'laporan': JUDUL + ', bahan paparan Kepala BNPB dalam KabineTalks Bakom RI bersama BMKG'}]

(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')
spek = {'_catatan': 'Dibangun dari spek/bangun_spek.py.',
        'arah': 'TOR Bakom RI: materi visual pendukung KabineTalks BNPB dan BMKG, angka diperbarui sebelum rekaman 21 Desember 2026. '
                'Pemilik: fokus angka BNPB; prakiraan mengikuti BMKG.',
        'pesan_kunci': 'BMKG memberi peringatan dini; BNPB dan BPBD menggerakkan kesiapsiagaan sampai pemulihan, dan warga bertindak dari rumah.',
        'judul_dokumen': JUDUL, 'subjek_dokumen': 'Bahan paparan Kepala BNPB dalam KabineTalks Bakom RI bersama BMKG',
        'basi_boleh': {'lalu.*': 'kejadian pada dua Nataru lalu sebagai dasar perkiraan beban layanan'},
        'tanpa_alur': 'langkah warga tampil sebagai diagram alur di slide 9 dan ringkasan di slide 4',
        'format': 'kajian', 'kajian': 'kabinetalks', 'tanggal': '2026-12-21', 'cut_off': '19 Des 2026',
        'bagian': [{'judul': 'Kondisi Bencana 2026', 'label': 'Kondisi'},
                   {'judul': 'Peringatan Dini dan Kesiapsiagaan', 'label': 'Kesiapsiagaan'},
                   {'judul': 'Operasi Modifikasi Cuaca', 'label': 'OMC'},
                   {'judul': 'Pemulihan dan Tata Kelola', 'label': 'Pemulihan'}],
        'slide': slide}
_seri = {0: 'kondisi', 1: 'kondisi', 2: 'siaga', 3: 'omc', 4: 'pulih'}
_awal = [('Ringkasan', 1), ('Peta peringatan', 2), ('Operasi Modifikasi', 3), ('Pemulihan', 4)]
_bag = 1
for _x in slide:
    _p = _x.get('pesan') or ''
    for _pre, _k in _awal:
        if _p.startswith(_pre):
            _bag = _k
    if _x.get('jenis') not in ('sampul', 'daftar-isi', 'penutup') and not _x.get('seri'):
        _x['seri'] = _seri[_bag]
for _k in (4, 3, 2, 1):
    _ix = next(n for n, x in enumerate(spek['slide']) if (x.get('pesan') or '').startswith(dict((b, a) for a, b in _awal)[_k]))
    spek['slide'].insert(_ix, {'jenis': 'pembatas-seksi', 'bagian': _k})
(AKAR / 'spek' / 'kabinetalks-211226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(spek['slide']), 'halaman')
for n, x in enumerate(spek['slide'], 1):
    print(n, x['jenis'], (x.get('pesan') or '')[:50])
