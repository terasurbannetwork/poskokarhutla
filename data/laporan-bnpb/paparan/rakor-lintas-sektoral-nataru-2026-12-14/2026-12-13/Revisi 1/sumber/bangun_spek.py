"""Spek paparan Kepala BNPB, Rakor Lintas Sektoral Operasi Lilin-2026 (Polri), 14 Desember 2026.

Batas TOR: paling banyak 8 slide dan 10 menit, dengan lima isi wajib (beban layanan, kesiapan, kerawanan, langkah dan dukungan Polri,
personel piket posko 24 jam). Karena itu deck ini tanpa daftar isi dan pembatas bab. Angka dari gambar/bangun_linsek.py.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
G = json.loads((AKAR / 'data/nt/angka_linsek.json').read_text(encoding='utf-8'))
JUDUL = 'Kebijakan BNPB Menghadapi Natal 2026 dan Tahun Baru 2027'

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['linsek'] = {
    'judul': JUDUL, 'subjudul': 'Rapat Koordinasi Lintas Sektoral Operasi Lilin-2026', 'judul_pendek': 'Kebijakan BNPB Menghadapi Nataru 2026/2027',
    'nama_berkas': 'Paparan Kepala BNPB Rakor Operasi Lilin {DDMMYY}', 'batas_halaman_isi': None, 'lampiran': 'ABC',
    'kata_kunci': ['BNPB', 'Operasi Lilin', 'Nataru', 'Natal', 'Tahun Baru', 'Polri', 'kesiapsiagaan'],
    'cakupan_sampul': 'Polri, kementerian, dan lembaga peserta Operasi Lilin-2026'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: Arifmuttaqin/Wikimedia Commons (CC BY-SA 4.0); Gereja Katedral Jakarta menjelang malam'
lama = json.loads((AKAR / 'kredit.json').read_text(encoding='utf-8'))
KR_SAMPUL = lama.get('foto/katedral-natal.jpg', KR_SAMPUL)
KR_TUTUP = lama['foto/kembang-api-bundaran-hi.jpg']
kredit = {'foto/katedral-natal.jpg': KR_SAMPUL, 'foto/kembang-api-bundaran-hi.jpg': KR_TUTUP}
for n in ('ringkas', 'beban', 'rawan', 'siap', 'dukung', 'piket'):
    kredit[f'foto/g-{n}.png'] = 'Grafis: BNPB'
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')


def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


BNPB = 'Badan Nasional Penanggulangan Bencana'
PUS = [pus('bmkg-pdch', 'Badan Meteorologi, Klimatologi, dan Geofisika', 'BMKG', 2026, 'Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026',
           'https://www.bmkg.go.id/peringatan-dini/curah-hujan/bulanan'),
       pus('laphar', BNPB, 'BNPB', 2026, 'Laporan Kejadian Bencana Harian, 13 Desember 2026', 'https://bnpb.go.id/'),
       pus('dibi', BNPB, 'BNPB', 2026, 'Data dan Informasi Bencana Indonesia', 'https://dibi.bnpb.go.id/'),
       pus('logistik', BNPB, 'BNPB', 2026, 'Daftar Daerah Penerima Bantuan 2026 dan Buffer Stock Gudang Jatiasih & UPT Sumbar, 29 November 2026', 'https://bnpb.go.id/'),
       pus('kemenhub', 'Kementerian Perhubungan', 'Kemenhub', 2026, 'Kesiapan penyelenggaraan angkutan Natal 2026 dan Tahun Baru 2027', 'https://www.dephub.go.id/'),
       pus('tor-polri', 'Kepolisian Negara Republik Indonesia', 'Polri', 2026, 'Kerangka Acuan Rapat Koordinasi Lintas Sektoral Operasi Lilin-2026', 'https://www.polri.go.id/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal, keyakinan='resmi'):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan, 'tanggal_data': tanggal}
    return '{{angka:%s}}' % kunci


S_DIBI = 'DIBI BNPB, 23 Desember sampai 3 Januari, Nataru 2024/2025 dan 2025/2026'
S_BMKG = 'BMKG, Peringatan Dini Curah Hujan Bulanan Desember 2026, diakses 30 November 2026'
S_LOG = 'BNPB, Daftar Daerah Penerima Bantuan 2026 dan Buffer Stock Gudang Jatiasih & UPT Sumbar, 29 November 2026'
t_r1 = A('lalu.r1', G['r1'], 'kejadian per hari', 'dibi', S_DIBI, '2026-01-03')
t_r2 = A('lalu.r2', G['r2'], 'kejadian per hari', 'dibi', S_DIBI, '2026-01-03')
t_awas = A('bmkg.awas', G['awas'], 'kabupaten/kota', 'bmkg-pdch', S_BMKG, '2026-11-30')
t_prov = A('log.prov', G['log_prov'], 'provinsi', 'logistik', S_LOG, '2026-11-29')
t_kab = A('log.kab', G['log_kab'], 'kabupaten/kota', 'logistik', S_LOG, '2026-11-29')

S_TOR = 'Polri, Kerangka Acuan Rakor Lintas Sektoral Operasi Lilin-2026, 11 Desember 2026'
t_jam = A('tor.jam', 24, 'jam', 'tor-polri', S_TOR, '2026-12-11')
t_hari = A('tor.hari', 12, 'hari', 'tor-polri', S_TOR, '2026-12-11')

KET_PB = 'BNPB adalah Badan Nasional Penanggulangan Bencana. BPBD adalah Badan Penanggulangan Bencana Daerah.'
KET_PD = 'Pusdalops adalah Pusat Pengendalian Operasi.'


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
    {'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8, 'subjudul': tema['kajian']['linsek']['subjudul'],
     'foto': 'foto/katedral-natal.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
     'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)', 'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
     'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'},
    bebas('Ringkasan: lima pokok paparan dan dukungan Polri',
          'BNPB menyiagakan logistik dan posko di seluruh daerah, {{sorot:didukung Polri di titik rawan Operasi Lilin}}',
          'DIBI BNPB; BMKG, Desember 2026; laporan harian BNPB, 13 Desember 2026; logistik BNPB, 29 November 2026',
          'Nomor slide di kanan setiap pokok menunjuk rinciannya. Nataru adalah Natal dan Tahun Baru. ' + KET_PB + ' ' + KET_PD, 'g-ringkas', 'navigasi'),
    bebas('Perkiraan beban layanan selama Operasi Lilin',
          f'BNPB memperkirakan {t_r1} sampai {t_r2} kejadian bencana per hari selama Operasi Lilin, {{{{sorot:terbanyak di Pulau Jawa}}}}',
          S_DIBI + '; BMKG, Desember 2026',
          'Hidrometeorologi basah adalah kelompok bencana yang dipicu hujan dan angin. Rentang harian dihitung dari kejadian pada tanggal yang sama, 23 Desember sampai 3 Januari, '
          'dan mengikuti perkembangan cuaca. DIBI adalah Data dan Informasi Bencana Indonesia.', 'g-beban', 'grafik'),
    tv('Peta kerawanan jalur perjalanan dan destinasi wisata',
       f'Jalur perjalanan dan destinasi wisata melintasi wilayah rawan, dengan {t_awas} kab/kota {{{{sorot:berlevel Awas hujan}}}} pada Desember',
       'BMKG, Desember 2026; laporan harian BNPB, 13 Desember 2026; PVMBG, 12 Desember 2026; DIBI BNPB; Kemenhub, Desember 2026',
       'Level BMKG diberikan per kecamatan; warna kab/kota mengikuti level tertingginya dan tidak sama dengan status darurat. BMKG memberi peringatan bulanan ini pada akhir November. '
       'Banjir belum surut termasuk yang berangsur surut. PVMBG adalah Pusat Vulkanologi dan Mitigasi Bencana Geologi.', 'g-rawan', 'peta'),
    bebas('Kesiapan personel, sarana prasarana, dan posko',
          f'BNPB memperkuat BPBD di {t_prov} provinsi dan {t_kab} kab/kota {{{{sorot:sebelum Operasi Lilin dimulai}}}}',
          'BNPB, Daftar Penerima Bantuan & Buffer Stock, 29 Nov 2026; laporan harian, 13 Des 2026',
          'Stok cadangan hanya memuat barang berkondisi baik per 29 November 2026; daftar petugas piket disampaikan terpisah ke Sekretariat Panitia. UPT adalah Unit Pelaksana Teknis. ' + KET_PB + ' ' + KET_PD, 'g-siap', 'panel'),
    bebas('Langkah antisipasi dan dukungan Polri',
          'BNPB membutuhkan dukungan Polri untuk {{sorot:membuka jalan dan mengawal bantuan}} saat bencana terjadi',
          'BNPB, usulan untuk Rakor Lintas Sektoral Operasi Lilin-2026, 14 Desember 2026',
          'Pos Terpadu adalah pos gabungan Polri dan instansi lain selama Operasi Lilin. Setiap instansi menjalankan langkah ini sesuai kewenangannya. Status gunung api mengikuti PVMBG. ' + KET_PB, 'g-dukung', 'tabel'),
    tv('Posko siaga dan personel piket 24 jam',
       f'Posko BNPB bersiaga {t_jam} jam selama {t_hari} hari operasi dan {{{{sorot:terhubung dengan Posko Operasi Lilin}}}}',
       'BNPB, Desember 2026; ' + S_TOR,
       KET_PD + ' ' + KET_PB, 'g-piket', 'panel'),
    {'jenis': 'penutup', 'foto': 'foto/kembang-api-bundaran-hi.jpg', 'kredit': KR_TUTUP,
     'laporan': JUDUL + ', paparan Kepala BNPB dalam Rakor Lintas Sektoral Operasi Lilin-2026'}]
assert len(slide) <= 8
for x in slide[1:-1]:
    x['seri'] = 'linsek'
(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')
spek = {'_catatan': 'Dibangun dari spek/bangun_spek.py.', 'arah': 'TOR Polri: paling banyak 8 slide, 10 menit, lima isi wajib.',
        'pesan_kunci': 'BNPB siap 24 jam selama Operasi Lilin dan membutuhkan dukungan Polri di titik rawan.',
        'judul_dokumen': JUDUL, 'subjek_dokumen': 'Paparan Kepala BNPB dalam Rakor Lintas Sektoral Operasi Lilin-2026',
        'basi_boleh': {'lalu.*': 'kejadian pada dua Nataru lalu sebagai dasar perkiraan beban layanan'},
        'tanpa_alur': 'TOR membatasi 8 slide; dukungan yang diminta tampil di slide 6 dan ringkasan di slide 2',
        'tanpa_navigasi': 'TOR membatasi 8 slide, sehingga deck tanpa daftar isi dan pembatas bab; penanda bagian tetap tampil di pita atas',
        'bagian': [{'judul': j, 'label': j, 'halaman_tetap': [n]} for n, j in enumerate(('Ringkasan', 'Beban Layanan', 'Kerawanan', 'Kesiapan', 'Dukungan Polri', 'Posko Siaga'), 2)],
        'format': 'kajian', 'kajian': 'linsek', 'tanggal': '2026-12-14', 'cut_off': '13 Des 2026', 'slide': slide}
(AKAR / 'spek/linsek-polri-141226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(slide), 'slide')
