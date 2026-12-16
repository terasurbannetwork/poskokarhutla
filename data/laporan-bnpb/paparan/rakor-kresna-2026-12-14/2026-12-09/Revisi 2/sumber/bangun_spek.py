"""Spek paparan Kepala BNPB, Rapat Koordinasi Tingkat Menteri/Kepala Lembaga tentang Kebijakan Ruang dan Ekosistem Spasial Nasional
(KRESNA), Kemenko Infrastruktur dan Pembangunan Kewilayahan, 14 Desember 2026.

Arah: laporan rapat persiapan 9 Des 2026 (Kemenko IPK); BNPB mengusulkan pemaparan pemanfaatan InaRISK dan Centurisk97 serta rencana
Satu Data Bencana. Sesi arah 9 Des 2026: semua usulan diterima (tanpa kelemahan InaRISK, tanpa angka biaya, posisi netral soal bentuk
kebijakan, tegas soal isi). Pola deck = standar paparan 301126 (turunan proyek Nataru Angkutan 071226).
Angka diagram dihitung gambar/bangun_gambar.py -> data/angka_gambar.json; judul memakai token dari berkas itu.
"""
import json
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
G = json.loads((AKAR / 'data/angka_gambar.json').read_text(encoding='utf-8'))

tema = json.loads((AKAR / 'tema.json').read_text(encoding='utf-8'))
tema['kajian'] = {k: v for k, v in tema['kajian'].items() if k in ('penerbit', 'terbit')}
tema['kajian']['terbit'] = 'Desember 2026'
tema['kajian']['kresna'] = {
    'judul': 'Risiko Bencana dalam Ekosistem Spasial Nasional',
    'subjudul': 'Rapat Koordinasi Tingkat Menteri/Kepala Lembaga tentang Kebijakan Ruang dan Ekosistem Spasial Nasional (KRESNA)',
    'judul_pendek': 'Risiko Bencana dalam KRESNA',
    'nama_berkas': 'Paparan Kepala BNPB Rakor KRESNA {DDMMYY}',
    'batas_halaman_isi': None, 'lampiran': 'ABCDEFGHIJKL',
    'kata_kunci': ['BNPB', 'KRESNA', 'Kebijakan Satu Peta', 'InaRISK', 'Centurisk97', 'Satu Data Bencana', 'tata ruang'],
    'cakupan_sampul': 'kementerian dan lembaga pengampu data spasial dan tata ruang'}
(AKAR / 'tema.json').write_text(json.dumps(tema, ensure_ascii=False, indent=1), encoding='utf-8')

KR_SAMPUL = 'Foto: Komunikasi Kebencanaan BNPB, Ratna Riadhini Darmawan, Medan, 16 November 2026'
KR_KRIS = 'Foto: BNPB, rapat koordinasi lintas lembaga di Jawa Timur, 23 Oktober 2026'
KR_TUTUP = 'Foto: Komunikasi Kebencanaan BNPB, Danung Arifin, Lanud Halim Perdanakusuma, 18 Oktober 2026'
GB = 'Grafis: BNPB'
kredit = {'foto/kepala-rakor-medan.jpg': KR_SAMPUL, 'foto/kris-rakor-jatim.jpg': KR_KRIS, 'foto/kepala-arahan.jpg': KR_TUTUP,
          'foto/g-kris.png': 'Grafis: BNPB, prinsip kerja KRIS', 'foto/g-pesan.png': 'Grafis: BNPB; foto banjir Aceh Tamiang, BNPB, domain publik'}
for n in ('ringkas', 'masalah', 'peran', 'inarisk', 'peta', 'dampak', 'lapor', 'prinsip', 'arus', 'satudata', 'opsi', 'usulan'):
    kredit[f'foto/g-{n}.png'] = GB
(AKAR / 'kredit.json').write_text(json.dumps(kredit, ensure_ascii=False, indent=1), encoding='utf-8')


def pus(id_, penulis, singkat, tahun, judul, url):
    return {'id': id_, 'type': 'dataset', 'author': [{'literal': penulis, 'singkatan': singkat}], 'issued': {'date-parts': [[tahun]]},
            'title': judul, 'URL': url, 'verifikasi': 'primer', 'note': ''}


BNPB = 'Badan Nasional Penanggulangan Bencana'
PUS = [pus('dibi', BNPB, 'BNPB', 2026, 'Data dan Informasi Bencana Indonesia, 23 November 2025 sampai 23 November 2026', 'https://dibi.bnpb.go.id/'),
       pus('inarisk', BNPB, 'BNPB', 2026, 'InaRISK: Indeks Risiko Bencana Indonesia 2025 dan penduduk di zona bahaya, ditarik 1 Desember 2026',
           'https://inarisk.bnpb.go.id/'),
       pus('centurisk', BNPB, 'BNPB', 2026, 'Centurisk97, sistem pemantauan dan respons bencana BNPB, 9 Desember 2026', 'https://centurisk97.id/'),
       pus('perban1', BNPB, 'BNPB', 2023, 'Peraturan BNPB Nomor 1 Tahun 2023 tentang Satu Data Bencana', 'https://jdih.bnpb.go.id/')]
(AKAR / 'pustaka.json').write_text(json.dumps(PUS, ensure_ascii=False, indent=1), encoding='utf-8')

ANGKA = {}


def A(kunci, nilai, satuan, pustaka, sumber, tanggal, keyakinan='resmi'):
    ANGKA[kunci] = {'nilai': nilai, 'satuan': satuan, 'pustaka': pustaka, 'sumber': sumber, 'keyakinan': keyakinan, 'tanggal_data': tanggal}
    return '{{angka:%s}}' % kunci


D = G['DIBI']
S_DIBI = 'DIBI BNPB, 23 Nov 2025 sampai 23 Nov 2026'
S_IR = 'InaRISK BNPB, IRBI 2025, ditarik 1 Des 2026'
S_C97 = 'Centurisk97 BNPB, 9 Des 2026'
t_kej = A('dibi.kejadian', D['kej'], 'kejadian', 'dibi', S_DIBI, '2026-11-23')
t_sek = A('dibi.sekolah', D['sekolah'], 'fasilitas pendidikan', 'dibi', S_DIBI, '2026-11-23')
t_jbt = A('dibi.jembatan', D['jembatan'], 'jembatan', 'dibi', S_DIBI, '2026-11-23')
t_kab = A('irbi.kab', G['N_KAB'], 'kabupaten/kota', 'inarisk', S_IR, '2026-12-01')
t_ben = A('c97.bencana', G['N_AKTIF'], 'jenis bencana', 'centurisk', S_C97, '2026-12-09')
t_kec = A('c97.kecamatan', G['N_KEC'], 'kecamatan', 'centurisk', S_C97, '2026-12-09')
t_pas = A('siklus.pasangan', G['PAS_DIBI'], 'persen', 'centurisk', 'Buku Besar Kejadian Centurisk97, pasangan DIBI dan logbook pada tahun irisan 2013 sampai 2026 kecuali 2022, 10 November 2026', '2026-11-10')

KET_PB = 'BNPB adalah Badan Nasional Penanggulangan Bencana. BPBD adalah Badan Penanggulangan Bencana Daerah.'
KET_KR = 'KRESNA adalah Kebijakan Ruang dan Ekosistem Spasial Nasional.'
KET_IR = 'IRBI adalah Indeks Risiko Bencana Indonesia. Zona bahaya InaRISK dihitung dari kajian risiko bencana BNPB.'


def bebas(pesan, judul, sumber, ket, g, jenis_slide='panel', bentuk='temuan'):
    bentuk = bentuk if '{{angka:' in judul else 'deskriptif'
    return {'jenis': 'bebas', 'jenis_slide': jenis_slide, 'judul_bentuk': bentuk, 'cut_off': False, 'pesan': pesan, 'judul': judul,
            'sumber': sumber, 'keterangan': ket,
            'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': f'foto/{g}.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]}


def tv(*a, **k):
    x = bebas(*a, **k)
    m = x.pop('modul')[0]
    x.update(jenis='temuan-visual', rasio=1.0, utama={'judul': '', 'tanpa_kepala': True, 'ikon': 'lembaga', 'foto': m['foto'], 'kolom_foto': 1})
    return x


slide = []
slide.append({'jenis': 'sampul', 'layout': 'putih', 'judul_penuh': True, 'skala_subjudul': 0.8,
              'subjudul': 'Rapat Koordinasi Tingkat Menteri/Kepala Lembaga tentang KRESNA, 14 Desember 2026',
              'foto': 'foto/kepala-rakor-medan.jpg', 'kredit': KR_SAMPUL, 'kota': 'Jakarta',
              'penyaji': {'nama': 'Letnan Jenderal TNI Kristomei Sianturi, S.Sos., M.Si. (Han)',
                          'jabatan': 'Kepala Badan Nasional Penanggulangan Bencana'},
              'tanpa_kepada': 'pola paparan standar 301126: tanpa pil Disampaikan kepada'})
slide.append({'jenis': 'daftar-isi'})
slide.append({
    'jenis': 'temuan-visual', 'jenis_slide': 'grafik', 'judul_bentuk': 'deskriptif', 'cut_off': False,
    'pesan': 'KRIS: kekuatan ada pada pilinan data lintas lembaga',
    'judul': 'Ekosistem spasial nasional bertumpu pada {{sorot:pilinan data lintas lembaga}}, seperti empat untai yang dipilin menjadi satu tali',
    'sumber': 'Prinsip kerja KRIS BNPB, 17 Nov 2026',
    'keterangan': 'KRIS adalah Kolaborasi, Responsif, Integratif, dan Sinkronisasi, cara kerja BNPB dalam setiap penanganan bencana. ' + KET_PB,
    'foto_sisi': {'foto': 'foto/kris-rakor-jatim.jpg', 'sisi': 'kanan', 'lebar': 0.33,
                  'keterangan': 'Rapat koordinasi lintas lembaga, Jawa Timur, 23 Oktober 2026', 'kredit': KR_KRIS},
    'susun': 'vertikal', 'tinggi': [0.45, 0.55], 'rasio': 1.0,
    'utama': [{'judul': 'Empat untai KRIS', 'ikon': 'lembaga', 'kolom_teks': {'mode': 'kartu', 'huruf_maks': 13, 'kolom': [
        {'judul': 'Kolaborasi', 'ikon': 'lembaga', 'isi': 'Satu rujukan data untuk semua K/L.'},
        {'judul': 'Responsif', 'ikon': 'peringatan', 'isi': 'Data siap saat keputusan diambil.'},
        {'judul': 'Integratif', 'ikon': 'satu-data', 'isi': 'Risiko dan ruang dalam satu peta.'},
        {'judul': 'Sinkronisasi', 'ikon': 'kalender', 'isi': 'Program selaras dengan zona bahaya.'}]}},
        {'judul': 'Rope analogy: untai yang dipilin lebih kuat daripada untai yang lepas', 'ikon': 'ringkasan',
         'foto': [{'berkas': 'foto/g-kris.png', 'utuh': True, 'keterangan': ''}], 'kolom_foto': 1}]})

# bab 1
slide.append(bebas('Ringkasan: risiko bencana sebagai lapisan rujukan KRESNA',
                   'Risiko bencana perlu menjadi {{sorot:lapisan rujukan}} dalam KRESNA, dan BNPB membawa dua sistem yang sudah berjalan',
                   'DIBI BNPB; InaRISK BNPB; Centurisk97 BNPB, 9 Des 2026',
                   'Nomor slide di kanan tiap temuan menunjuk rinciannya. ' + KET_KR + ' ' + KET_PB,
                   'g-ringkas', 'navigasi', 'deskriptif'))
slide.append(tv('Kerusakan dan keterpaparan',
                   f'Dalam setahun, {t_kej} kejadian bencana tercatat dan kerusakannya mencakup {t_sek} {{{{sorot:fasilitas pendidikan}}}} dan {t_jbt} {{{{sorot:jembatan}}}}',
                   'DIBI BNPB, Nov 2025 sampai Nov 2026; InaRISK BNPB, 1 Des 2026',
                   'Kerusakan dihitung dari kejadian yang memenuhi ambang bencana DIBI. Rumah rusak adalah jumlah seluruh tingkat kerusakan. ' + KET_IR,
                   'g-masalah', 'grafik'))

# bab 2
slide.append(bebas('Peran dua sistem dalam siklus bencana',
                   'InaRISK melayani perencanaan ruang sebelum bencana, sedangkan Centurisk97 {{sorot:melayani pantauan saat bencana}}',
                   'InaRISK BNPB; Centurisk97 BNPB, 9 Des 2026',
                   'RTRW adalah Rencana Tata Ruang Wilayah. KLHS adalah Kajian Lingkungan Hidup Strategis. Jitupasna adalah pengkajian kebutuhan pascabencana.',
                   'g-peran', 'panel', 'deskriptif'))
slide.append(tv('InaRISK',
                   f'InaRISK memetakan indeks risiko bencana untuk {t_kab} kab/kota sebagai {{{{sorot:dasar perencanaan ruang dan program}}}}',
                   'InaRISK BNPB, IRBI 2025; tangkapan layar 9 Des 2026',
                   KET_IR + ' Pembagian kelas risiko mengikuti metodologi IRBI 2024.',
                   'g-inarisk', 'grafik'))
slide.append(bebas('Centurisk97 satu peta',
                   f'Centurisk97 memantau {t_ben} jenis bencana di {t_kec} kecamatan dalam {{{{sorot:satu peta yang diperbarui otomatis}}}}',
                   'Centurisk97 BNPB, tangkapan layar 9 Des 2026; DIBI BNPB, Nov 2025 sampai Nov 2026',
                   'Grafik bulanan memakai DIBI 23 November 2025 sampai 23 November 2026, sehingga November di kedua ujung hanya sebagian bulan. Status resmi lembaga teknis tampil apa adanya dan terpisah dari prakiraan model. ' + KET_PB,
                   'g-peta', 'panel'))
slide.append(tv('Dari peringatan ke dampak per lokasi',
                   'Peringatan diterjemahkan menjadi {{sorot:penduduk dan fasilitas di area peringatan}}, sehingga BPBD tahu di mana harus bertindak',
                   'Centurisk97 BNPB, tangkapan layar 9 Des 2026',
                   'Angka di tangkapan layar Pantau Dalops berperiode 1 Januari sampai 9 Desember 2026. Prakiraan yang belum lulus uji terhadap kejadian nyata ditandai hipotesis. Dalops adalah Direktorat Pengendalian Operasi BNPB.',
                   'g-dampak', 'grafik', 'deskriptif'))
slide.append(tv('Laporan warga dan BPBD',
                   'Warga dan BPBD mengirim laporan {{sorot:berlokasi dan berfoto}} langsung ke sistem, lalu BPBD memverifikasinya sebelum menjadi data resmi',
                   'Centurisk97 BNPB, halaman Lapor, 9 Des 2026',
                   'Laporan warga baru menjadi kejadian resmi sesudah BPBD memeriksanya. Nomor telepon pelapor hanya terlihat oleh petugas.',
                   'g-lapor', 'panel', 'deskriptif'))

# bab 3
slide.append(tv('Empat prinsip KRESNA di sistem BNPB',
                   'Empat prinsip KRESNA {{sorot:sudah berjalan}} di sistem data kebencanaan BNPB dan berpijak pada Peraturan BNPB tentang Satu Data Bencana',
                   'Peraturan BNPB Nomor 1 Tahun 2023; Centurisk97 BNPB, 9 Des 2026',
                   KET_KR + ' Walidata adalah unit pengelola data dari produsen data.',
                   'g-prinsip', 'tabel', 'deskriptif'))
slide.append(bebas('Arus data lintas lembaga',
                   'BNPB menerima data dari kementerian dan lembaga, lalu {{sorot:mengembalikannya sebagai lapisan risiko}} bagi para pemakai data',
                   'BNPB, rancangan arus data Satu Data Bencana, Des 2026',
                   'SPLP adalah Sistem Penghubung Layanan Pemerintah. PVMBG adalah Pusat Vulkanologi dan Mitigasi Bencana Geologi. '
                   'BIG adalah Badan Informasi Geospasial. DIBI adalah Data dan Informasi Bencana Indonesia.',
                   'g-arus', 'panel', 'deskriptif'))
slide.append(tv('Rencana Satu Data Bencana',
                   f'Satu Data Bencana berawal dari {{{{sorot:satu nomor kejadian}}}} yang sudah memadankan {t_pas} persen arsip DIBI dengan logbook Pusdalops',
                   'Buku Besar Kejadian BNPB, data 10 Nov 2026',
                   'Logbook Pusdalops adalah catatan harian Pusat Pengendalian Operasi BNPB. GLIDE adalah nomor identitas kejadian bencana internasional. '
                   'Tahapan dijalankan bersama BPBD dan dibahas dalam Forum Satu Data Bencana.',
                   'g-satudata', 'grafik'))

# bab 4
slide.append(tv('Opsi kebijakan KRESNA',
                   'Apa pun bentuk kebijakan KRESNA, risiko bencana perlu menjadi {{sorot:komponen rujukan}} dalam perencanaan program',
                   'Rapat persiapan KRESNA, Kemenko IPK, 9 Des 2026; analisis BNPB',
                   'Kemenko IPK adalah Kementerian Koordinator Bidang Infrastruktur dan Pembangunan Kewilayahan. Ketiga opsi masih dalam pembahasan.',
                   'g-opsi', 'tabel', 'deskriptif'))
slide.append(bebas('Usulan tindak lanjut',
                   'BNPB mengusulkan {{sorot:lima tindak lanjut}} agar lapisan risiko bencana tersambung dengan rencana ruang dan program K/L',
                   'BNPB, usulan untuk Rakor KRESNA, Des 2026',
                   'Bappenas adalah Kementerian Perencanaan Pembangunan Nasional. ATR/BPN adalah Agraria dan Tata Ruang/Badan Pertanahan Nasional. '
                   'BPS adalah Badan Pusat Statistik.',
                   'g-usulan', 'panel', 'deskriptif'))
slide.append({'jenis': 'bebas', 'tanpa_kepala_slide': True, 'pembatas': True, 'cut_off': False, 'pesan': 'Penekanan',
              'modul': [{'x': 0, 'y': 0, 'w': 1, 'h': 1, 'foto': [{'berkas': 'foto/g-pesan.png', 'utuh': True, 'keterangan': 'Foto: BNPB, banjir Aceh Tamiang 6 Desember 2025'}], 'kolom_foto': 1}]})
slide.append({'jenis': 'penutup', 'foto': 'foto/kepala-arahan.jpg', 'kredit': KR_TUTUP,
              'laporan': 'Risiko bencana dalam ekosistem spasial nasional, paparan Kepala BNPB dalam Rapat Koordinasi Tingkat Menteri/Kepala Lembaga KRESNA'})

(AKAR / 'data' / 'angka.json').write_text(json.dumps({'angka': ANGKA}, ensure_ascii=False, indent=1), encoding='utf-8')

spek = {
    '_catatan': 'Dibangun dari spek/bangun_spek.py.',
    'arah': 'Sesi arah 9 Des 2026: semua usulan diterima; standar paparan 301126; nilai guna InaRISK dan Centurisk97 dalam KRESNA dan rencana Satu Data Bencana.',
    'pesan_kunci': 'Risiko bencana perlu menjadi lapisan rujukan dalam KRESNA; InaRISK, Centurisk97, dan Satu Data Bencana siap menjadi bagian ekosistem.',
    'judul_dokumen': 'Risiko Bencana dalam Ekosistem Spasial Nasional',
    'subjek_dokumen': 'Paparan Kepala BNPB dalam Rapat Koordinasi Tingkat Menteri/Kepala Lembaga tentang KRESNA',
    'tanpa_alur': 'usulan tindak lanjut ditampilkan sebagai tabel diagram (pola paparan 301126)',
    'format': 'kajian', 'kajian': 'kresna', 'tanggal': '2026-12-14', 'cut_off': '9 Des 2026',
    'bagian': [{'judul': 'Risiko dalam Ruang Pembangunan', 'label': 'Risiko'},
               {'judul': 'InaRISK dan Centurisk97', 'label': 'Sistem BNPB'},
               {'judul': 'Prinsip KRESNA dan Satu Data Bencana', 'label': 'Satu Data'},
               {'judul': 'Usulan kepada Forum', 'label': 'Usulan'}],
    'slide': slide}
_bag_seri = {0: 'kris', 1: 'risiko', 2: 'sistem', 3: 'satudata', 4: 'usulan'}
_awal = [('KRIS', 0), ('Ringkasan', 1), ('Peran dua sistem', 2), ('Empat prinsip', 3), ('Opsi kebijakan', 4)]
_bag = 1
for _x in slide:
    _p = _x.get('pesan') or ''
    for _pre, _k in _awal:
        if _p.startswith(_pre):
            _bag = _k
    if _x.get('jenis') not in ('sampul', 'daftar-isi', 'penutup') and not _x.get('seri'):
        _x['seri'] = _bag_seri[_bag]
_awal_bab = {1: 'Ringkasan', 2: 'Peran dua sistem', 3: 'Empat prinsip', 4: 'Opsi kebijakan'}
for _k in sorted(_awal_bab, reverse=True):
    _ix = next(n for n, x in enumerate(spek['slide']) if (x.get('pesan') or '').startswith(_awal_bab[_k]))
    spek['slide'].insert(_ix, {'jenis': 'pembatas-seksi', 'bagian': _k})
_kr = next(x for x in spek['slide'] if (x.get('pesan') or '').startswith('KRIS'))
spek['slide'].remove(_kr)
_kr['seri'] = 'kris'
_ip = next(n for n, x in enumerate(spek['slide']) if x['jenis'] == 'penutup')
spek['slide'].insert(_ip, _kr)
(AKAR / 'spek' / 'kresna-141226.json').write_text(json.dumps(spek, ensure_ascii=False, indent=1), encoding='utf-8')
print('spek ditulis,', len(spek['slide']), 'halaman')
for n, x in enumerate(spek['slide'], 1):
    print(n, x['jenis'], (x.get('pesan') or '')[:50])
